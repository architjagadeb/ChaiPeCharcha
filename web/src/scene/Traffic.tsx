import { useFrame, useLoader } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import {
  BufferAttribute, BufferGeometry, CanvasTexture, Color, DoubleSide, MeshBasicMaterial, PlaneGeometry, ShaderMaterial, SRGBColorSpace, Vector3,
  type Group, type Mesh, type Object3D,
} from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import type { Mode } from '../config/layout'
import type { Look, SceneId } from '../config/scenes'
import { announce, rideAt, RIDES } from '../config/traffic'
import { Halo } from './Halo'
import { streetUrl } from './streetFiles'

/** The clock all traffic runs on. Checks can move it to look at one moment. */
const time = { shift: 0, frozen: null as number | null }
if (import.meta.env.DEV) Object.assign(window, { __traffic: time })
export const roadTime = (elapsed: number) => time.frozen ?? elapsed + time.shift

const LAMPS = [-9.3, 6.3]
/** How much street lamp falls on something at x, 0 to 1. */
export const lampAt = (x: number) => LAMPS.reduce((sum, l) => sum + Math.exp(-(((x - l) / 2.6) ** 2)), 0)

/** traffic.glb is lit by a plain soft sky, so each scene gives it its own light: the colour, and what the street lamps add. */
const LIGHT: Record<SceneId, { base: string; strength: number; lamp: number }> = {
  night: { base: '#bccdf2', strength: 0.42, lamp: 0.6 },
  rain: { base: '#c0d0e8', strength: 0.46, lamp: 0.4 },
  winter: { base: '#fff0dc', strength: 1.12, lamp: 0 },
}
const LAMP_COLOUR = new Color('#ffe0bd')
export function lightThing(material: MeshBasicMaterial, look: Look, x: number) {
  const { base, strength, lamp } = LIGHT[look.id]
  const add = lamp * lampAt(x)
  material.color.set(base).multiplyScalar(strength)
  material.color.r += LAMP_COLOUR.r * add
  material.color.g += LAMP_COLOUR.g * add
  material.color.b += LAMP_COLOUR.b * add
}

const prepared = new WeakMap<Object3D, Mesh>()
/** One model from traffic.glb, with its stored 8-bit sRGB colours made linear once. */
export function useThing(name: string) {
  const { scene } = useLoader(GLTFLoader, streetUrl('traffic.glb'))
  return useMemo(() => {
    const mesh = scene.getObjectByName(name) as Mesh
    if (!prepared.has(mesh)) {
      const stored = mesh.geometry.getAttribute('color')
      const linear = new Float32Array(stored.count * 3)
      const c = new Color()
      for (let i = 0; i < stored.count; i++) c.setRGB(stored.getX(i), stored.getY(i), stored.getZ(i), SRGBColorSpace).toArray(linear, i * 3)
      mesh.geometry.setAttribute('color', new BufferAttribute(linear, 3))
      mesh.material = new MeshBasicMaterial({ vertexColors: true, toneMapped: false, side: DoubleSide })
      mesh.raycast = () => {}
      prepared.set(mesh, mesh)
    }
    return { mesh, material: mesh.material as MeshBasicMaterial }
  }, [scene, name])
}

const FLAG = { width: 1.75, height: 1, across: 28, down: 8 }
function flagPicture() {
  const canvas = document.createElement('canvas')
  canvas.width = 1024
  canvas.height = 585
  const g = canvas.getContext('2d')!
  g.fillStyle = '#f07a12'
  g.fillRect(0, 0, 1024, 585)
  g.strokeStyle = '#ffd34d'
  g.lineWidth = 18
  g.strokeRect(22, 22, 980, 541)
  g.fillStyle = '#fff8e6'
  g.strokeStyle = '#5c1604'
  g.lineJoin = 'round'
  g.textAlign = 'center'
  g.textBaseline = 'middle'
  const line = (text: string, y: number, size: number, width: number) => {
    g.font = `900 ${size}px "Arial Black", Impact, "Roboto Black", sans-serif`
    const squeeze = Math.min(1, width / g.measureText(text).width)
    g.save()
    g.translate(512, y)
    g.scale(squeeze, 1)
    g.lineWidth = 22
    g.strokeText(text, 0, 0)
    g.fillText(text, 0, 0)
    g.restore()
  }
  line('KING OF', 178, 190, 700)
  line('MIRZAPUR', 400, 245, 920)
  const texture = new CanvasTexture(canvas)
  texture.colorSpace = SRGBColorSpace
  texture.anisotropy = 8
  return texture
}

/** Printed cloth and boards: seen from local -z, a flag runs left to right from its pole backwards, so its picture is turned round. */
function usePrint(draw: () => CanvasTexture, flag: boolean) {
  const material = useMemo(() => {
    const map = draw()
    if (flag) { map.repeat.x = -1; map.offset.x = 1 }
    return new MeshBasicMaterial({ map, side: DoubleSide, toneMapped: false })
  }, [draw, flag])
  useEffect(() => () => { material.map?.dispose(); material.dispose() }, [material])
  return material
}

/** A cloth on a pole tied to the vehicle's near side. The pole is longer on phones, where the stall hides more of the road. */
function Flag({ at: [px, pz], base, wind = 1, material }: { at: [x: number, z: number]; base: number; wind?: number; material: MeshBasicMaterial }) {
  const geometry = useMemo(() => new PlaneGeometry(FLAG.width, FLAG.height, FLAG.across, FLAG.down).translate(-FLAG.width / 2, 0, 0), [])
  const rest = useMemo(() => (geometry.getAttribute('position').array as Float32Array).slice(), [geometry])
  useEffect(() => () => geometry.dispose(), [geometry])
  useFrame(({ clock }) => {
    const p = geometry.getAttribute('position')
    const t = roadTime(clock.elapsedTime) * wind
    for (let i = 0; i < p.count; i++) {
      const x = rest[i * 3], y = rest[i * 3 + 1], out = -x / FLAG.width
      p.setXYZ(i, x + 0.03 * out * Math.sin(t * 17), y - (0.07 / wind) * out * out + 0.03 * out * Math.sin(t * 13 + x * 4), 0.11 * out * Math.sin(t * 19 + x * 5.2 + y))
    }
    p.needsUpdate = true
  })
  const top = base + FLAG.height + 0.06
  return (
    // Everything here is driven to the left, so its near side is local -z
    <group position={[px, 0, pz]}>
      <mesh position-y={(1 + top) / 2} raycast={() => null}><cylinderGeometry args={[0.018, 0.024, top - 1, 8]} /><meshBasicMaterial color="#6d4a26" toneMapped={false} /></mesh>
      <mesh geometry={geometry} material={material} position={[-0.02, base + FLAG.height / 2, 0]} raycast={() => null} frustumCulled={false} />
    </group>
  )
}

const PUFFS = 26
const PUFF_VERTEX = `
attribute float seed; uniform float t; uniform float speed; uniform float from; uniform float scale; uniform float lift; varying float vAlpha;
void main() {
  float life = 1.5, born = floor((t - seed * life) / life) * life + seed * life, age = (t - born) / life;
  float x = from - speed * born + 1.7 - age * 0.9;
  vec3 at = vec3(x, 0.14 + age * lift * (0.6 + seed), (fract(seed * 7.3) - 0.5) * 1.3);
  vAlpha = born < 0.0 ? 0.0 : (1.0 - age) * smoothstep(0.0, 0.12, age);
  vec4 seen = modelViewMatrix * vec4(at, 1.0);
  gl_Position = projectionMatrix * seen; gl_PointSize = scale * (0.35 + 1.1 * age) / -seen.z;
}`
const PUFF_FRAGMENT = 'uniform vec3 color; uniform float power; varying float vAlpha; void main() { float d = length(gl_PointCoord - 0.5) * 2.0; gl_FragColor = vec4(color, power * vAlpha * pow(max(0.0, 1.0 - d), 1.5)); }'
const DUST: Record<SceneId, { color: string; power: number; lift: number }> = {
  night: { color: '#6d5a48', power: 0.3, lift: 0.5 },
  rain: { color: '#aebdd0', power: 0.42, lift: 0.85 },
  winter: { color: '#d8c8b4', power: 0.45, lift: 0.55 },
}

/** Dust thrown up behind a car, or spray when it rains. */
function Dust({ look, lane }: { look: Look; lane: number }) {
  const geometry = useMemo(() => {
    const g = new BufferGeometry()
    g.setAttribute('position', new BufferAttribute(new Float32Array(PUFFS * 3), 3))
    g.setAttribute('seed', new BufferAttribute(Float32Array.from({ length: PUFFS }, (_, i) => i / PUFFS), 1))
    return g
  }, [])
  const material = useMemo(() => new ShaderMaterial({
    vertexShader: PUFF_VERTEX, fragmentShader: PUFF_FRAGMENT, transparent: true, depthWrite: false, toneMapped: false,
    uniforms: { t: { value: 0 }, speed: { value: RIDES.alto.speed }, from: { value: RIDES.alto.from }, scale: { value: 1 }, lift: { value: 1 }, color: { value: new Vector3() }, power: { value: 0 } },
  }), [])
  useEffect(() => () => { geometry.dispose(); material.dispose() }, [geometry, material])
  const points = useRef<Object3D>(null)
  useFrame(({ clock, size, viewport, camera }) => {
    const ride = rideAt(roadTime(clock.elapsedTime))
    if (!points.current) return
    points.current.visible = ride?.who === 'alto'
    if (!points.current.visible) return
    const { t, scale, lift, color, power } = material.uniforms
    const dust = DUST[look.id]
    const c = new Color(dust.color).convertLinearToSRGB()
    t.value = ride!.t
    scale.value = (size.height * viewport.dpr * camera.projectionMatrix.elements[5]) / 2
    lift.value = dust.lift
    color.value.set(c.r, c.g, c.b)
    power.value = dust.power
  })
  return <points ref={points} geometry={geometry} material={material} position-z={lane} visible={false} frustumCulled={false} raycast={() => null} />
}

const NEAR_LANE = -6.25

/** Tears past in the near lane, right to left, with its flag flying. */
function Alto({ mode, look }: { mode: Mode; look: Look }) {
  const { mesh, material } = useThing('alto')
  const group = useRef<Group>(null)
  const flag = usePrint(flagPicture, true)
  useFrame(({ clock }) => {
    const g = group.current
    if (!g) return
    const ride = rideAt(roadTime(clock.elapsedTime))
    g.visible = ride?.who === 'alto'
    if (!g.visible) return
    const { t } = ride!
    const x = RIDES.alto.from - t * RIDES.alto.speed
    g.position.set(x, 0.055 + Math.abs(Math.sin(t * 15)) * 0.014, NEAR_LANE)
    g.rotation.set(Math.sin(t * 5.1) * 0.012, Math.PI, Math.sin(t * 7.3) * 0.008)
    lightThing(material, look, x)
    // The cloth stays easier to read than the car
    lightThing(flag, look, x)
    if (look.lamps) flag.color.lerp(WHITE, 0.45)
  })
  return (
    <group ref={group} visible={false}>
      <primitive object={mesh} />
      <Flag at={[0.54, -0.86]} base={mode === 'portrait' ? 3.3 : 2.15} material={flag} />
      {look.lamps && [-0.46, 0.46].map((z) => <Halo key={z} at={[1.75, 0.67, z]} radius={0.5} color="#fff0c8" power={0.9} />)}
      {look.lamps && [-0.575, 0.575].map((z) => <Halo key={z} at={[-1.78, 0.73, z]} radius={0.32} color="#ff2a14" power={0.8} />)}
      {look.lamps && <group position={[3.6, 0.03, 0]} rotation-x={-Math.PI / 2} scale={[2.6, 1.1, 1]}><Halo at={[0, 0, 0]} radius={1} color="#ffe2a8" power={0.42} /></group>}
    </group>
  )
}
const WHITE = new Color('#ffffff')

const PURPLE = '#4b1a7a', YELLOW = '#ffd23f'
/** The party's symbol, a chair, in a box w wide and 1.35 w tall. */
function chair(g: CanvasRenderingContext2D, x: number, y: number, w: number) {
  const h = w * 1.35, bar = w * 0.21
  g.fillRect(x, y, bar, h)
  g.fillRect(x + w - bar, y + h * 0.52, bar, h * 0.48)
  g.fillRect(x, y + h * 0.52, w, bar)
  g.fillRect(x, y, w * 0.42, bar * 0.8)
  g.fillRect(x, y + h * 0.24, w * 0.42, bar * 0.8)
}
function print(width: number, height: number, draw: (g: CanvasRenderingContext2D) => void) {
  const canvas = document.createElement('canvas')
  canvas.width = width
  canvas.height = height
  const g = canvas.getContext('2d')!
  g.textAlign = 'center'
  g.textBaseline = 'middle'
  draw(g)
  const texture = new CanvasTexture(canvas)
  texture.colorSpace = SRGBColorSpace
  texture.anisotropy = 8
  return texture
}
const HINDI = '"Kohinoor Devanagari", "Noto Sans Devanagari", "Nirmala UI", sans-serif'
const partyFlag = () => print(1024, 585, (g) => {
  g.fillStyle = YELLOW
  g.fillRect(0, 0, 1024, 585)
  g.fillStyle = PURPLE
  g.fillRect(0, 0, 1024, 70)
  g.fillRect(0, 515, 1024, 70)
  chair(g, 377, 110, 270)
})
const partyBanner = () => print(1536, 256, (g) => {
  g.fillStyle = YELLOW
  g.fillRect(0, 0, 1536, 256)
  g.fillStyle = PURPLE
  g.fillRect(10, 10, 1516, 236)
  g.fillStyle = YELLOW
  chair(g, 62, 38, 132)
  chair(g, 1342, 38, 132)
  g.font = `800 132px ${HINDI}`
  g.fillText('कुर्सी बचाओ पार्टी', 768, 98, 1060)
  g.fillStyle = '#ffffff'
  g.font = `700 62px ${HINDI}`
  g.fillText('आपका वोट, हमारी सीट', 768, 200, 1000)
})

/** The Kursi Bachao Party's campaign truck, in no hurry at all. */
function Van({ mode, look }: { mode: Mode; look: Look }) {
  const { mesh, material } = useThing('van')
  const group = useRef<Group>(null)
  const flag = usePrint(partyFlag, true)
  const banner = usePrint(partyBanner, false)
  useFrame(({ clock }) => {
    const g = group.current
    if (!g) return
    const ride = rideAt(roadTime(clock.elapsedTime))
    g.visible = ride?.who === 'van'
    if (!g.visible) return
    const { t } = ride!
    const x = RIDES.van.from - t * RIDES.van.speed
    g.position.set(x, 0.055 + Math.abs(Math.sin(t * 6)) * 0.01, NEAR_LANE)
    g.rotation.set(Math.sin(t * 2.3) * 0.012, Math.PI, Math.sin(t * 3.1) * 0.006)
    for (const m of [material, flag, banner]) lightThing(m, look, x)
    if (look.lamps) for (const m of [flag, banner]) m.color.lerp(WHITE, 0.35)
  })
  return (
    <group ref={group} visible={false}>
      <primitive object={mesh} />
      <Flag at={[-1.88, -0.74]} base={mode === 'portrait' ? 3.3 : 2.25} wind={0.4} material={flag} />
      {/* The name goes above the throne, clear of the cart and the auto */}
      <mesh position={[-0.63, 2.43, -0.7]} rotation-y={Math.PI} material={banner} raycast={() => null}><planeGeometry args={[2.7, 0.45]} /></mesh>
      {look.lamps && [-0.5, 0.5].map((z) => <Halo key={z} at={[1.98, 0.7, z]} radius={0.45} color="#fff0c8" power={0.85} />)}
      {look.lamps && [-0.6, 0.6].map((z) => <Halo key={z} at={[-2.02, 0.54, z]} radius={0.28} color="#ff2a14" power={0.7} />)}
    </group>
  )
}

/** Says when each ride starts. */
function Announcer() {
  const last = useRef<number | null>(null)
  useFrame(({ clock }) => {
    const ride = rideAt(roadTime(clock.elapsedTime))
    if (!ride || ride.key === last.current) return
    last.current = ride.key
    if (ride.t < 0.5) announce(ride.who)
  })
  return null
}

export function Traffic({ mode, look }: { mode: Mode; look: Look }) {
  return (
    <>
      <Announcer />
      <Alto mode={mode} look={look} />
      <Van mode={mode} look={look} />
      <Dust look={look} lane={NEAR_LANE} />
    </>
  )
}
