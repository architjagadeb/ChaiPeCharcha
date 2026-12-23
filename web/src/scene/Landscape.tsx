import { useFrame, useLoader } from '@react-three/fiber'
import { Suspense, useLayoutEffect, useMemo, useState } from 'react'
import { BufferAttribute, Color, DoubleSide, MeshBasicMaterial, ShaderMaterial, SRGBColorSpace, type Mesh, type Object3D, type Points } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import type { Vec3 } from '../config/characters'
import type { Mode } from '../config/layout'
import type { Look } from '../config/scenes'
import { Halo, type HaloProps } from './Halo'
import { Mist } from './Mist'
import { Arrived, downloading } from './loading'
import { ModelBoundary } from './ModelBoundary'
import { Rain } from './Rain'
import { PARTS, streetUrl, useStreetFiles } from './streetFiles'
import { jointed, StreetPeople } from './StreetPeople'
import { Traffic } from './Traffic'
import { PlainAuto, unpark, WakingAuto } from './WakingAuto'
import { addTube, Leaves, Moths, Scooter, Tube } from './StreetLife'

/*
 * The street behind the stall. It is modelled and lit in Blender (blender/street) and its light is
 * baked into the textures, so it needs no lights here. To change it, edit street.py and run bake.py.
 */
const MOON: Vec3 = [-9.4, 10.9, -40]

/**
 * Sets the loaded street up once. The scooter and people leave the file's own scene to be moved about, so this
 * must not run again when the layout changes or the street is shown afresh.
 */
function setUp(scene: Object3D) {
  const mesh = (name: string) => scene.getObjectByName(name) as Mesh
  const materials = Object.fromEntries(PARTS.map((name) => {
    const material = new MeshBasicMaterial({ toneMapped: false, side: DoubleSide })
    mesh(name).material = material
    return [name, material]
  })) as Record<(typeof PARTS)[number], MeshBasicMaterial>
  const tube = addTube(materials.shops)
  // In the order of a look's colours.bin; the leaves come last
  const tinted = ['foliage', 'scooter'].map((name) => {
    const { geometry } = mesh(name)
    const colour = geometry.getAttribute('color')
    // Stored as 8-bit sRGB to keep the dark tones smooth
    const linear = new Float32Array(colour.count * 3)
    const c = new Color()
    for (let i = 0; i < colour.count; i++) {
      c.setRGB(colour.getX(i), colour.getY(i), colour.getZ(i), SRGBColorSpace).toArray(linear, i * 3)
    }
    const shown = new BufferAttribute(linear, 3)
    geometry.setAttribute('color', shown)
    mesh(name).material = new MeshBasicMaterial({ vertexColors: true, toneMapped: false, side: DoubleSide })
    return { colour: shown, own: linear.slice() }
  })
  // These are drawn by their own components
  const leaves = scene.getObjectByName('leaves') as Points
  const people = mesh('people')
  leaves.visible = people.visible = false
  const parked = unpark(mesh('props'), people.geometry, people)
  return { materials, tube, tinted, leaves, parked, scooter: mesh('scooter'), people: jointed(people, materials.people) }
}
const ready = new WeakMap<Object3D, ReturnType<typeof setUp>>()
function prepare(scene: Object3D) {
  let parts = ready.get(scene)
  if (!parts) ready.set(scene, (parts = setUp(scene)))
  return parts
}

/** Puts a look's own colours on the bark, wires and scooter, or the file's own back. Returns the leaves' colours. */
function recolour(parts: ReturnType<typeof setUp>, colours: ArrayBuffer | undefined) {
  const bytes = colours && new Uint8Array(colours)
  let from = 0
  for (const { colour, own } of parts.tinted) {
    if (bytes) {
      const c = new Color()
      for (let i = 0; i < colour.count; i++) c.setRGB(bytes[from + i * 3] / 255, bytes[from + i * 3 + 1] / 255, bytes[from + i * 3 + 2] / 255, SRGBColorSpace).toArray(colour.array, i * 3)
    } else colour.array.set(own)
    colour.needsUpdate = true
    from += colour.count * 3
  }
  return bytes?.subarray(from)
}

interface Waking { waking: boolean; onWake: { going: () => void; gone: () => void } }

function Street({ mode, look, still, ...wake }: { mode: Mode; look: Look; still: boolean } & Waking) {
  const { scene } = useLoader(GLTFLoader, streetUrl('street.glb'), undefined, downloading('street'))
  const { maps, colours } = useStreetFiles(mode, look)
  const parts = prepare(scene)
  useLayoutEffect(() => {
    PARTS.forEach((name, i) => {
      const material = parts.materials[name]
      if (!material.map) material.needsUpdate = true
      material.map = maps[i]
    })
    // Frees the graphics memory of a look that is no longer shown
    return () => maps.forEach((map) => map.dispose())
  }, [parts, maps])
  const [noDriver, setNoDriver] = useState(false)
  const plain = <PlainAuto parked={parts.parked} {...wake} />
  const [leafTint, setLeafTint] = useState<Uint8Array>()
  useLayoutEffect(() => setLeafTint(recolour(parts, colours)), [parts, colours])

  return (
    <>
      <primitive object={scene} />
      <StreetPeople rig={parts.people} still={still} />
      {noDriver ? plain : (
        <ModelBoundary name="Auto driver" onError={() => setNoDriver(true)}>
          <Suspense fallback={plain}><WakingAuto parked={parts.parked} mode={mode} look={look} still={still} {...wake} /></Suspense>
        </ModelBoundary>
      )}
      <Leaves points={parts.leaves} tint={leafTint} look={look} still={still} />
      <Tube tube={parts.tube} still={still || !look.lamps} />
      <Scooter model={parts.scooter} still={still} />
    </>
  )
}

const SKY_VERTEX = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }'
/** City-lit night sky with thin cloud, stars and a moon. Sizes are in metres on the sky plane. */
const SKY_FRAGMENT = `
varying vec2 vUv; uniform vec2 size; uniform vec2 moon; uniform float time; uniform float rain; uniform float mist;
float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float a = 0.5, s = 0.0; for (int i = 0; i < 5; i++) { s += a * noise(p); p = p * 2.03 + 7.1; a *= 0.5; } return s; }
void main() {
  vec2 p = vUv * size; float h = vUv.y;
  vec3 col = mix(vec3(0.16, 0.115, 0.12), vec3(0.035, 0.055, 0.125), smoothstep(0.08, 0.42, h));
  col = mix(col, vec3(0.012, 0.02, 0.055), smoothstep(0.35, 0.95, h));
  float cloud = smoothstep(0.45, 0.8, fbm(p * vec2(0.09, 0.24) + vec2(time * -0.006, 0.0)));
  vec2 cell = floor(p * 2.6), at = fract(p * 2.6) - 0.5; float r = hash(cell);
  float star = step(0.93, r) * smoothstep(0.07, 0.0, length(at - (vec2(hash(cell + 3.1), hash(cell + 8.7)) - 0.5) * 0.7)) * (0.25 + 0.75 * hash(cell + 1.7));
  col += star * vec3(0.8, 0.86, 1.0) * smoothstep(0.2, 0.5, h) * (1.0 - cloud);
  vec2 m = p - moon; float d = length(m);
  vec3 lit = vec3(0.95, 0.92, 0.82) * (0.62 + 0.45 * smoothstep(0.3, 0.62, fbm(m * 2.3 + 4.0))) * (1.0 - 0.25 * pow(min(d / 0.8, 1.0), 4.0));
  col += vec3(0.5, 0.56, 0.72) * (0.5 * exp(-d * 0.85) + 0.1 * exp(-d * 0.22)) * (0.75 + 0.5 * cloud);
  col = mix(col + cloud * vec3(0.03, 0.032, 0.045), lit, smoothstep(0.8, 0.77, d) * (1.0 - 0.45 * cloud));
  if (rain > 0.5) {   // low rain cloud, drifting, with the last light behind it and the city's glow below
    vec2 q = p * vec2(0.06, 0.16) + vec2(time * -0.02, time * 0.004);
    float low = fbm(q + 0.8 * fbm(q * 1.7 + 3.0));
    col = mix(vec3(0.37, 0.41, 0.48), vec3(0.2, 0.26, 0.36), smoothstep(0.1, 0.6, h));
    col = mix(col, vec3(0.1, 0.13, 0.19), smoothstep(0.32, 0.72, low) * 0.75) + vec3(0.09, 0.05, 0.02) * smoothstep(0.35, 0.08, h);
  }
  if (mist > 0.5) {   // white winter haze, with the sun a pale disc behind it
    float veil = fbm(p * vec2(0.05, 0.13) + vec2(time * 0.006, 0.0)); float s = length(p - moon);
    col = mix(vec3(0.85, 0.86, 0.86), vec3(0.67, 0.76, 0.86), smoothstep(0.12, 0.6, h)) + (veil - 0.5) * 0.08;
    col += vec3(0.24, 0.16, 0.04) * exp(-s * 0.2) + vec3(0.16, 0.12, 0.06) * exp(-s * 0.9);
    col = mix(col, vec3(1.0, 0.97, 0.88), smoothstep(1.02, 0.9, s) * 0.85);
  }
  gl_FragColor = vec4(col, 1.0);
}`
const SKY_SIZE: [number, number] = [150, 46]

function Sky({ still, look }: { still: boolean; look: Look }) {
  // Built here, not in JSX: there the uniforms would be copied and later changes would not reach the shader
  const material = useMemo(() => new ShaderMaterial({
    vertexShader: SKY_VERTEX, fragmentShader: SKY_FRAGMENT, depthWrite: false, toneMapped: false,
    uniforms: { size: { value: SKY_SIZE }, moon: { value: [MOON[0] + SKY_SIZE[0] / 2, MOON[1] + 6] }, time: { value: 0 }, rain: { value: 0 }, mist: { value: 0 } },
  }), [])
  useLayoutEffect(() => {
    material.uniforms.rain.value = look.rain ? 1 : 0
    material.uniforms.mist.value = look.mist ? 1 : 0
  }, [material, look])
  useFrame(({ clock }) => { if (!still) material.uniforms.time.value = clock.elapsedTime })
  return (
    <mesh position={[0, SKY_SIZE[1] / 2 - 6, MOON[2]]} material={material} renderOrder={-1}>
      <planeGeometry args={SKY_SIZE} />
    </mesh>
  )
}

/** Haze around the lamps that are modelled in the street. */
const HALOS: HaloProps[] = [
  { at: [-9.3, 6, -8.1], radius: 2.6, color: '#ffa24a', power: 0.75 },
  { at: [6.3, 6, -8.1], radius: 2.6, color: '#ffa24a', power: 0.75 },
  { at: [-2.88, 2.9, -1.55], radius: 0.75, color: '#bcd2ff', power: 0.6 },
  { at: [-5.7, 1.88, -5.1], radius: 0.6, color: '#ffc070', power: 0.6 },
]

function Halos({ haze }: { haze: number }) {
  return HALOS.map(({ at, radius, color, power }) => <Halo key={at.join()} at={at} radius={radius * haze} color={color} power={power} />)
}
/** Bare ground, shown while the street loads and if it cannot. */
function PlainGround() {
  return (
    <mesh rotation-x={-Math.PI / 2}>
      <circleGeometry args={[36, 40]} />
      <meshBasicMaterial color="#2b231f" />
    </mesh>
  )
}

export function Landscape({ mode, look, still, ...wake }: { mode: Mode; look: Look; still: boolean } & Waking) {
  const [failed, setFailed] = useState(false)
  return (
    <group>
      <Sky still={still} look={look} />
      {failed ? <PlainGround /> : (
        <ModelBoundary name="Street" part="street" onError={() => setFailed(true)}>
          <Suspense fallback={<PlainGround />}>
            <Street mode={mode} look={look} still={still} {...wake} />
            <Arrived part="street" />
            {look.lamps && !look.rain && <Moths still={still} />}
            {look.lamps && <Halos haze={look.haze} />}
          </Suspense>
        </ModelBoundary>
      )}
      {!failed && !still && (
        <ModelBoundary name="Traffic" onError={() => {}}>
          <Suspense fallback={null}><Traffic mode={mode} look={look} /></Suspense>
        </ModelBoundary>
      )}
      {look.mist && <Mist still={still} />}
      {look.rain && <Rain mode={mode} still={still} />}
      {/* The baked ground takes no light, so the characters' shadows are laid over it */}
      <mesh rotation-x={-Math.PI / 2} position-y={0.006} receiveShadow raycast={() => null}>
        <planeGeometry args={[12, 9]} />
        <shadowMaterial transparent opacity={0.5} />
      </mesh>
    </group>
  )
}
