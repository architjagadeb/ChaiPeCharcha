import { useFrame, useLoader, useThree } from '@react-three/fiber'
import { Suspense, useMemo, useState } from 'react'
import { BufferAttribute, Color, DoubleSide, MeshBasicMaterial, SRGBColorSpace, TextureLoader, type Mesh, type Object3D, type Points } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import type { Vec3 } from '../config/characters'
import type { Mode } from '../config/layout'
import { Halo, type HaloProps } from './Halo'
import { ModelBoundary } from './ModelBoundary'
import { jointed, StreetPeople } from './StreetPeople'
import { addTube, Leaves, Moths, Scooter, Tube } from './StreetLife'

/*
 * The street behind the stall. It is modelled and lit in Blender (blender/street) and its light is
 * baked into the textures, so it needs no lights here. To change it, edit street.py and run bake.py.
 */
// The paving carries the stall's shadows, so it has one picture per layout.
const PARTS = ['ground', 'road', 'shops', 'props', 'people'] as const
const url = (file: string) => `${import.meta.env.BASE_URL}street/${file}`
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
  for (const name of ['foliage', 'scooter']) {
    const { geometry } = mesh(name)
    const colour = geometry.getAttribute('color')
    // Stored as 8-bit sRGB to keep the dark tones smooth
    const linear = new Float32Array(colour.count * 3)
    const c = new Color()
    for (let i = 0; i < colour.count; i++) {
      c.setRGB(colour.getX(i), colour.getY(i), colour.getZ(i), SRGBColorSpace).toArray(linear, i * 3)
    }
    geometry.setAttribute('color', new BufferAttribute(linear, 3))
    mesh(name).material = new MeshBasicMaterial({ vertexColors: true, toneMapped: false, side: DoubleSide })
  }
  // These are drawn by their own components
  const leaves = scene.getObjectByName('leaves') as Points
  const people = mesh('people')
  leaves.visible = people.visible = false
  return { materials, tube, leaves, scooter: mesh('scooter'), people: jointed(people, materials.people) }
}
const ready = new WeakMap<Object3D, ReturnType<typeof setUp>>()
function prepare(scene: Object3D) {
  let parts = ready.get(scene)
  if (!parts) ready.set(scene, (parts = setUp(scene)))
  return parts
}

function Street({ mode, still }: { mode: Mode; still: boolean }) {
  // Half-size textures on small screens, to spare phone memory. Chosen once.
  const small = useThree((s) => Math.min(s.size.width, s.size.height)) < 600
  const suffix = useMemo(() => (small ? '_s' : ''), []) // eslint-disable-line react-hooks/exhaustive-deps
  const { scene } = useLoader(GLTFLoader, url('street.glb'))
  const maps = useLoader(TextureLoader, PARTS.map((p) => url(`${p === 'ground' ? `ground_${mode}` : p}${suffix}.webp`)))
  const anisotropy = useThree((s) => Math.min(8, s.gl.capabilities.getMaxAnisotropy()))

  const parts = prepare(scene)
  useMemo(() => {
    PARTS.forEach((name, i) => {
      Object.assign(maps[i], { flipY: false, colorSpace: SRGBColorSpace, anisotropy, needsUpdate: true })
      parts.materials[name].map = maps[i]
      parts.materials[name].needsUpdate = true
    })
  }, [parts, maps, anisotropy])

  return (
    <>
      <primitive object={scene} />
      <StreetPeople rig={parts.people} still={still} />
      <Leaves points={parts.leaves} still={still} />
      <Tube tube={parts.tube} still={still} />
      <Scooter model={parts.scooter} still={still} />
    </>
  )
}

const SKY_VERTEX = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }'
/** City-lit night sky with thin cloud, stars and a moon. Sizes are in metres on the sky plane. */
const SKY_FRAGMENT = `
varying vec2 vUv; uniform vec2 size; uniform vec2 moon; uniform float time;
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
  gl_FragColor = vec4(col, 1.0);
}`
const SKY_SIZE: [number, number] = [150, 46]

function Sky({ still }: { still: boolean }) {
  const uniforms = useMemo(() => ({ size: { value: SKY_SIZE }, moon: { value: [MOON[0] + SKY_SIZE[0] / 2, MOON[1] + 6] }, time: { value: 0 } }), [])
  useFrame(({ clock }) => { if (!still) uniforms.time.value = clock.elapsedTime })
  return (
    <mesh position={[0, SKY_SIZE[1] / 2 - 6, MOON[2]]} renderOrder={-1}>
      <planeGeometry args={SKY_SIZE} />
      <shaderMaterial vertexShader={SKY_VERTEX} fragmentShader={SKY_FRAGMENT} uniforms={uniforms} depthWrite={false} toneMapped={false} />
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

function Halos() {
  return HALOS.map(({ at, radius, color, power }) => <Halo key={at.join()} at={at} radius={radius} color={color} power={power} />)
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

export function Landscape({ mode, still }: { mode: Mode; still: boolean }) {
  const [failed, setFailed] = useState(false)
  return (
    <group>
      <Sky still={still} />
      {failed ? <PlainGround /> : (
        <ModelBoundary name="Street" onError={() => setFailed(true)}>
          <Suspense fallback={<PlainGround />}>
            <Street mode={mode} still={still} />
            <Moths still={still} />
            <Halos />
          </Suspense>
        </ModelBoundary>
      )}
      {/* The baked ground takes no light, so the characters' shadows are laid over it */}
      <mesh rotation-x={-Math.PI / 2} position-y={0.006} receiveShadow raycast={() => null}>
        <planeGeometry args={[12, 9]} />
        <shadowMaterial transparent opacity={0.5} />
      </mesh>
    </group>
  )
}
