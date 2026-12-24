import { useFrame, useLoader } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import {
  Bone, BufferAttribute, BufferGeometry, Color, DoubleSide, Group, MathUtils, Matrix4, Mesh, MeshBasicMaterial, Quaternion, ShaderMaterial, Skeleton,
  SkinnedMesh, SRGBColorSpace, Vector3, type Object3D,
} from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import type { Vec3 } from '../config/characters'
import type { Mode } from '../config/layout'
import type { Look, SceneId } from '../config/scenes'
import { announce } from '../config/traffic'
import { streetUrl } from './streetFiles'

/*
 * The auto by the kerb wakes up: its driver starts, sits up, rubs his face, pulls the starter twice and drives off.
 * The auto and the sleeping driver are baked into the street, so their triangles are taken out of it here. The sleeper
 * is swapped for a jointed driver (blender/street/driver.py) lying the same way. Places below are in the auto's own
 * frame: it faces -x, y is up, and +z is the side we see.
 */
const AT: Vec3 = [4.55, 0, -3.55], YAW = -0.16
const inAuto = new Matrix4().makeRotationY(YAW).setPosition(...AT).invert()
const { sin, cos, PI } = Math
const deg = PI / 180

/** Splits a mesh's triangles into those that lie within the auto, and the others. */
function split(mesh: Mesh) {
  mesh.updateWorldMatrix(true, false)
  const toAuto = inAuto.clone().multiply(mesh.matrixWorld)
  const at = mesh.geometry.getAttribute('position'), index = mesh.geometry.getIndex()!
  const p = new Vector3()
  const inside = Array.from({ length: at.count }, (_, i) => {
    p.fromBufferAttribute(at, i).applyMatrix4(toAuto)
    return Math.abs(p.x - 0.05) < 1.5 && Math.abs(p.z) < 0.9 && p.y > -0.02 && p.y < 1.85
  })
  const auto: number[] = [], others: number[] = []
  for (let i = 0; i < index.count; i += 3) {
    const t = [index.getX(i), index.getX(i + 1), index.getX(i + 2)]
    ;(t.every((v) => inside[v]) ? auto : others).push(...t)
  }
  return { auto, others }
}

export interface Parked { body: Group; asleep: (on: boolean) => void }
/** Takes the auto out of the street's props so that it can move, and lets its sleeper be hidden. Must run once per loaded file. */
export function unpark(props: Mesh, people: BufferGeometry, peopleMesh: Mesh): Parked {
  const { auto, others } = split(props)
  const geometry = new BufferGeometry()
  for (const [name, attribute] of Object.entries(props.geometry.attributes)) geometry.setAttribute(name, attribute)
  geometry.setIndex(auto)
  props.geometry.setIndex(others)
  const mesh = new Mesh(geometry, props.material)
  mesh.position.copy(props.position)
  mesh.scale.copy(props.scale)
  mesh.frustumCulled = false
  mesh.raycast = () => {}
  const body = new Group()
  body.matrixAutoUpdate = false
  body.matrix.copy(inAuto)
  body.add(mesh)
  const who = split(peopleMesh)
  people.setIndex([...who.others, ...who.auto])
  return { body, asleep: (on) => people.setDrawRange(0, on ? Infinity : who.others.length) }
}

/** How he holds himself. In his own frame: x to his left, which is our side, y up and z ahead, in metres and degrees. */
interface Pose {
  hips: Vec3; seat: number
  /** Chest: forward, turn to his left, and tip to his right. */
  chest: Vec3; head: Vec3
  handL: Vec3; handR: Vec3; elbowL: Vec3; elbowR: Vec3
  footL: Vec3; footR: Vec3; knee: Vec3; sole: number
}
const LYING: Pose = {
  hips: [0.01, 1, -0.06], seat: -58, chest: [-72, 0, 0], head: [0, 36, 0],
  handL: [0.06, 1.27, -0.24], handR: [-0.06, 1.3, -0.31], elbowL: [1, -0.5, 0], elbowR: [-1, -0.3, 0],
  footL: [0.19, 1.11, 0.66], footR: [0.01, 1.13, 0.68], knee: [0.15, 1, 0], sole: -84,
}
const STARTLED: Pose = {
  ...LYING, seat: -50, chest: [-42, 12, 0], head: [22, 52, 0],
  handL: [0.36, 1.42, 0.02], handR: [-0.3, 1.45, 0], footL: [0.2, 1.2, 0.52], footR: [0, 1.24, 0.5],
}
const RISING: Pose = {
  ...STARTLED, hips: [0, 0.95, 0], seat: -18, chest: [-12, 10, 0], head: [6, 30, 0],
  handL: [0.3, 0.95, 0.05], handR: [-0.3, 1.02, 0.2], footL: [0.17, 0.82, 0.5], footR: [-0.05, 0.86, 0.5], knee: [0.1, 1, 0.3], sole: -30,
}
const SITTING: Pose = {
  hips: [0, 0.87, 0.06], seat: 0, chest: [6, 0, 0], head: [4, 20, 0],
  handL: [0.17, 0.93, 0.36], handR: [-0.17, 0.93, 0.36], elbowL: [1, -0.6, -0.5], elbowR: [-1, -0.6, -0.5],
  footL: [0.14, 0.42, 0.45], footR: [-0.14, 0.42, 0.45], knee: [0, 1, 0.6], sole: 0,
}
const RUBBING: Pose = { ...SITTING, chest: [14, 0, 0], head: [16, 8, 0], handR: [-0.07, 1.4, 0.3], elbowR: [-1, -0.8, 0.3] }
const STARTER: Vec3 = [0.35, 0.4, 0.3]
const ROD = 0.44
const grip = (angle: number, more = 0.02): Vec3 => [STARTER[0], STARTER[1] + ROD * cos(angle * deg) + more, STARTER[2] + ROD * sin(angle * deg)]
/** The starter lies back by the seat, and is pulled up past upright. */
const DOWN = -66, UP = 8
const REACHING: Pose = { ...SITTING, hips: [0.03, 0.87, 0.05], chest: [30, 22, -30], head: [26, 26, -6], handL: grip(DOWN), elbowL: [0.7, 0.4, -1], handR: [-0.2, 0.98, 0.45] }
const PULLED: Pose = { ...REACHING, chest: [4, 4, -13], head: [10, 24, 0], handL: grip(UP), elbowL: [0.8, 0.1, -1] }
const DRIVING: Pose = { ...SITTING, chest: [15, 0, 0], head: [-8, 0, 0], handL: [0.3, 1.05, 0.52], handR: [-0.3, 1.05, 0.52] }

/** When he is in each pose, in seconds from the tap. He eases between them. */
const STORY: [at: number, pose: Pose][] = [
  [0, LYING], [0.22, STARTLED], [0.62, { ...STARTLED, head: [26, 66, 0] }], [1.0, RISING], [1.4, SITTING], [1.65, RUBBING], [1.85, { ...RUBBING, head: [14, 24, 6] }], [2.05, { ...RUBBING, head: [16, -8, -6] }],
  [2.5, REACHING], [2.62, REACHING], [2.82, PULLED], [2.95, PULLED], [3.2, REACHING], [3.3, REACHING], [3.48, PULLED], [3.72, PULLED],
  [4.15, { ...DRIVING, head: [0, 62, 0] }], [4.35, { ...DRIVING, head: [14, 64, 0] }], [4.55, { ...DRIVING, head: [0, 60, 0] }], [4.85, DRIVING], [9, DRIVING],
]
const LEVER: [at: number, angle: number][] = [[0, DOWN], [2.62, DOWN], [2.82, UP], [2.95, UP], [3.2, DOWN], [3.3, DOWN], [3.48, UP], [3.72, UP], [3.95, DOWN], [9, DOWN]]
const COUGH = 2.8, CATCH = 3.46, SET_OFF = 4.7, FADE = 5.05, GONE = 5.75
/** Metres he has driven. */
const driven = (t: number) => (t < SET_OFF ? 0 : 0.95 * (t - SET_OFF) ** 2)

const mix = <T extends number | Vec3>(a: T, b: T, k: number) => (typeof a === 'number' ? MathUtils.lerp(a, b as number, k) : (a as Vec3).map((v, i) => MathUtils.lerp(v, (b as Vec3)[i], k))) as T
function along<T>(keys: [number, T][], t: number) {
  const i = Math.max(0, keys.findIndex(([at]) => at > t) - 1)
  const [from, a] = keys[i], [to, b] = keys[i + 1]
  return { a, b, k: MathUtils.smoothstep(t, from, to) }
}
function poseAt(t: number): Pose {
  const { a, b, k } = along(STORY, t)
  return Object.fromEntries(Object.keys(a).map((name) => [name, mix(a[name as keyof Pose] as Vec3, b[name as keyof Pose] as Vec3, k)])) as unknown as Pose
}

interface Joint { name: string; parent: number; at: Vec3 }
/** The shade under the hood is deeper than the soft sky these were lit by. */
const DEEPEN = 1.8
/** Vertex colours are stored as 8-bit sRGB and made linear here, as in Traffic.tsx. */
function linear(mesh: Mesh) {
  const stored = mesh.geometry.getAttribute('color'), c = new Color(), out = new Float32Array(stored.count * 3)
  for (let i = 0; i < stored.count; i++) c.setRGB(stored.getX(i), stored.getY(i), stored.getZ(i), SRGBColorSpace).toArray(out, i * 3)
  return new BufferAttribute(out.map((v) => v ** DEEPEN), 3)
}
/** The light on him, matched by eye to the sleeper in each scene's picture. */
const SHADE: Record<SceneId, Vec3> = { night: [0.8, 0.56, 0.42], rain: [0.6, 0.56, 0.56], winter: [1.9, 1.6, 1.4] }

function build(scene: Object3D) {
  const material = new MeshBasicMaterial({ vertexColors: true, toneMapped: false, side: DoubleSide })
  const plain = (name: string) => {
    const from = scene.getObjectByName(name) as Mesh
    const geometry = from.geometry.clone()
    geometry.setAttribute('color', linear(from))
    const mesh = new Mesh(geometry, material)
    mesh.position.copy(from.position)
    mesh.scale.copy(from.scale)
    mesh.raycast = () => {}
    return mesh
  }
  const pillow = plain('pillow'), pipe = plain('pipe'), rod = plain('lever')
  const lever = new Group().add(rod)
  lever.scale.setScalar(ROD / 0.36)
  lever.position.set(-STARTER[2], STARTER[1], STARTER[0])

  const source = scene.getObjectByName('driver') as Mesh
  const geometry = source.geometry.clone()
  const p = source.geometry.getAttribute('position'), at = new Float32Array(p.count * 3)
  for (let i = 0; i < p.count; i++) at.set([p.getX(i) * source.scale.x + source.position.x, p.getY(i) * source.scale.x + source.position.y, p.getZ(i) * source.scale.x + source.position.z], i * 3)
  geometry.setAttribute('position', new BufferAttribute(at, 3))
  geometry.setAttribute('color', linear(source))
  const joints = source.userData.bones as Joint[]
  const bones = joints.map(({ name }) => Object.assign(new Bone(), { name }))
  // Bones are placed one by one in his own frame, so none hangs from another
  const root = new Group()
  joints.forEach(({ at: spot }, i) => { bones[i].position.set(...spot); root.add(bones[i]) })
  const skin = new SkinnedMesh(geometry, material)
  skin.frustumCulled = false
  skin.raycast = () => {}
  root.add(skin)
  root.updateMatrixWorld(true)
  skin.bind(new Skeleton(bones))
  root.rotation.y = -PI / 2
  const bone = Object.fromEntries(bones.map((b) => [b.name, b]))
  const rest = Object.fromEntries(joints.map((j) => [j.name, new Vector3(...j.at)]))

  const turn = (name: string, [x, y, z]: Vec3) => bone[name].quaternion.setFromAxisAngle(Z, z * deg).multiply(q.setFromAxisAngle(X, x * deg)).multiply(q.setFromAxisAngle(Y, y * deg))
  /** Puts a joint where its parent carries it. */
  const carry = (name: string, parent: string) => bone[name].position.subVectors(rest[name], rest[parent]).applyQuaternion(bone[parent].quaternion).add(bone[parent].position)
  /** Turns a two-part limb so that its end is at `to`, bending toward `pole`. */
  const limb = (parent: string, upper: string, lower: string, end: string, to: Vec3, pole: Vec3) => {
    const start = carry(upper, parent), a = rest[upper].distanceTo(rest[lower]), b = rest[lower].distanceTo(rest[end])
    dir.set(...to).sub(start)
    const d = MathUtils.clamp(dir.length(), Math.abs(a - b) + 0.02, (a + b) * 0.995)
    dir.normalize()
    const way = (a * a - b * b + d * d) / (2 * d)
    side.set(...pole)
    side.addScaledVector(dir, -side.dot(dir)).normalize()
    const joint = bone[lower].position.copy(start).addScaledVector(dir, way).addScaledVector(side, Math.sqrt(Math.max(0, a * a - way * way)))
    bone[end].position.copy(start).addScaledVector(dir, d)
    aim(upper, bone[parent].quaternion, rest[lower], rest[upper], joint, start)
    aim(lower, bone[upper].quaternion, rest[end], rest[lower], bone[end].position, joint)
  }
  /** Turns a bone the least it takes from its parent's direction to point from one place to another. */
  const aim = (name: string, parent: Quaternion, restTo: Vector3, restFrom: Vector3, to: Vector3, from: Vector3) => {
    was.subVectors(restTo, restFrom).normalize().applyQuaternion(parent)
    now.subVectors(to, from).normalize()
    bone[name].quaternion.setFromUnitVectors(was, now).multiply(parent)
  }
  const hold = (pose: Pose) => {
    bone.hips.position.set(...pose.hips)
    turn('hips', [pose.seat, 0, 0])
    carry('chest', 'hips')
    turn('chest', pose.chest)
    carry('head', 'chest')
    turn('head', pose.head).premultiply(bone.chest.quaternion)
    for (const s of ['L', 'R'] as const) {
      limb('chest', `upper${s}`, `fore${s}`, `hand${s}`, pose[`hand${s}`], pose[`elbow${s}`])
      bone[`hand${s}`].quaternion.copy(bone[`fore${s}`].quaternion)
      limb('hips', `thigh${s}`, `shin${s}`, `foot${s}`, pose[`foot${s}`], pose.knee)
      turn(`foot${s}`, [pose.sole, 0, 0])
    }
  }
  return {
    root, pillow, pipe, lever, material, hold,
    dispose: () => { for (const m of [pillow, pipe, rod, skin]) m.geometry.dispose(); material.dispose(); skin.skeleton.dispose() },
  }
}
const X = new Vector3(1, 0, 0), Y = new Vector3(0, 1, 0), Z = new Vector3(0, 0, 1)
const q = new Quaternion(), dir = new Vector3(), side = new Vector3(), was = new Vector3(), now = new Vector3()

const SMOKE_VERTEX = `
attribute float born; attribute float seed; uniform float t; uniform float scale; varying float vAlpha;
void main() {
  float age = (t - born) / 1.7;
  float out_ = 1.0 - exp(-age * 3.0);
  vec3 at = position + vec3(0.6 * out_ + 0.1 * age, 0.05 + age * (0.3 + 0.45 * seed), (fract(seed * 7.3) - 0.5) * 0.5 * out_);
  vAlpha = age < 0.0 || age > 1.0 ? 0.0 : (1.0 - age) * smoothstep(0.0, 0.015, age);
  vec4 seen = modelViewMatrix * vec4(at, 1.0);
  gl_Position = projectionMatrix * seen; gl_PointSize = scale * (0.2 + 0.9 * sqrt(max(age, 0.0))) / -seen.z;
}`
const SMOKE_FRAGMENT = 'uniform vec3 color; uniform float power; varying float vAlpha; void main() { float d = length(gl_PointCoord - 0.5) * 2.0; gl_FragColor = vec4(color, power * vAlpha * pow(max(0.0, 1.0 - d), 1.3)); }'
const SMOKE: Record<SceneId, [color: string, power: number]> = { night: ['#a39d98', 0.5], rain: ['#98a1ab', 0.45], winter: ['#6f7072', 0.6] }
/** When each puff leaves the pipe: a cough at the first pull, a cloud as the engine catches, then a steady trail. */
const PUFFS = [
  ...Array.from({ length: 5 }, (_, i) => COUGH + i * 0.03), ...Array.from({ length: 30 }, (_, i) => CATCH + 0.75 * (i / 30) ** 1.6), ...Array.from({ length: 34 }, (_, i) => CATCH + 0.4 + i * 0.055),
]
function smoke() {
  const geometry = new BufferGeometry()
  geometry.setAttribute('position', new BufferAttribute(Float32Array.from(PUFFS.flatMap((t) => [1.47 - driven(t), 0.27, 0.42])), 3))
  geometry.setAttribute('born', new BufferAttribute(Float32Array.from(PUFFS), 1))
  geometry.setAttribute('seed', new BufferAttribute(Float32Array.from(PUFFS, (_, i) => (i * 0.618) % 1), 1))
  const material = new ShaderMaterial({
    vertexShader: SMOKE_VERTEX, fragmentShader: SMOKE_FRAGMENT, transparent: true, depthWrite: false, toneMapped: false,
    uniforms: { t: { value: 0 }, scale: { value: 1 }, color: { value: new Vector3() }, power: { value: 0 } },
  })
  return { geometry, material }
}

/** Development: holds the story at one moment, to look at it. */
const debug = { at: null as number | null }
if (import.meta.env.DEV) Object.assign(window, { __auto: debug })

interface Props {
  parked: Parked
  mode: Mode
  look: Look
  still: boolean
  waking: boolean
  /** `going` as he pulls away, so the picture can darken, and `gone` when the ride should begin. */
  onWake: { going: () => void; gone: () => void }
}

export function WakingAuto({ parked, mode, look, still, waking, onWake }: Props) {
  const { scene } = useLoader(GLTFLoader, streetUrl('driver.glb'))
  const man = useMemo(() => build(scene), [scene])
  const fumes = useMemo(smoke, [])
  useEffect(() => () => man.dispose(), [man])
  useEffect(() => () => { fumes.geometry.dispose(); fumes.material.dispose() }, [fumes])
  const moving = useRef<Group>(null)
  const cloud = useRef<Object3D>(null)
  const time = useRef(0)
  // An upright phone has to turn to the auto first, so he sleeps on until it is in the picture
  const lead = mode === 'portrait' ? 0.9 : 0

  useEffect(() => {
    man.material.color.setRGB(...SHADE[look.id])
    const [color, power] = SMOKE[look.id]
    const c = new Color(color).convertLinearToSRGB()
    fumes.material.uniforms.color.value.set(c.r, c.g, c.b)
    fumes.material.uniforms.power.value = power
  }, [man, fumes, look])
  useEffect(() => {
    man.lever.rotation.z = DOWN * deg
    if (!waking) return
    if (still) return onWake.gone()
    time.current = -lead
    parked.asleep(false)
    man.root.visible = man.pillow.visible = true
    return () => {
      parked.asleep(true)
      man.root.visible = man.pillow.visible = false
      man.lever.rotation.z = DOWN * deg
      moving.current?.position.set(0, 0, 0)
      moving.current?.rotation.set(0, 0, 0)
      if (cloud.current) cloud.current.visible = false
    }
  }, [waking, still, lead, man, parked, onWake])

  useFrame(({ size, viewport, camera }, delta) => {
    const g = moving.current
    if (!waking || still || !g || !cloud.current) return
    const before = time.current
    const t = (time.current = debug.at ?? before + Math.min(delta, 0.05))
    const passed = (moment: number) => before < moment && t >= moment
    if (passed(COUGH)) announce('cough')
    if (passed(CATCH)) announce('catch')
    if (passed(FADE)) onWake.going()
    if (passed(GONE)) return onWake.gone()

    man.hold(poseAt(t))
    const { a, b, k } = along(LEVER, t)
    man.lever.rotation.z = MathUtils.lerp(a, b, k) * deg
    // The auto rocks as he jumps up and as he pulls, then shakes with its engine
    const knock = (from: number, size_: number) => (t < from ? 0 : size_ * Math.exp(-(t - from) * 5) * sin((t - from) * 26))
    const running = t < CATCH ? 0 : 0.35 + 0.65 * Math.exp(-(t - CATCH) * 2.2)
    g.rotation.x = knock(0.05, 0.022) + knock(1.25, 0.012) + knock(COUGH, 0.016) + knock(CATCH, 0.02) + running * 0.004 * sin(t * 71)
    g.rotation.z = -running * 0.003 * sin(t * 83) - (t > SET_OFF ? 0.018 * Math.exp(-(t - SET_OFF) * 2) * Math.min(1, (t - SET_OFF) * 8) : 0)
    g.position.set(-driven(t), running * 0.004 * Math.abs(sin(t * 63)), 0)
    cloud.current.visible = t > COUGH
    fumes.material.uniforms.t.value = t
    fumes.material.uniforms.scale.value = (size.height * viewport.dpr * camera.projectionMatrix.elements[5]) / 2
  })

  return (
    <group position={AT} rotation-y={YAW}>
      <group ref={moving}>
        <primitive object={parked.body} />
        <primitive object={man.pipe} />
        <primitive object={man.lever} />
        <primitive object={man.pillow} visible={false} />
        <primitive object={man.root} visible={false} />
      </group>
      <points ref={cloud} geometry={fumes.geometry} material={fumes.material} visible={false} frustumCulled={false} raycast={() => null} />
    </group>
  )
}

/** Stands in while the driver is not loaded: the auto just stands there, and a tap starts the ride at once. */
export function PlainAuto({ parked, waking, onWake }: Pick<Props, 'parked' | 'waking' | 'onWake'>) {
  useEffect(() => { if (waking) onWake.gone() }, [waking, onWake])
  return <group position={AT} rotation-y={YAW}><primitive object={parked.body} /></group>
}
