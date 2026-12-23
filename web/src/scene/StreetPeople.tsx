import { useFrame } from '@react-three/fiber'
import { useMemo } from 'react'
import { Bone, Group, MathUtils, MeshBasicMaterial, Quaternion, Skeleton, SkinnedMesh, Vector3, type Mesh } from 'three'
import type { Vec3 } from '../config/characters'
import { seller } from '../config/debate'

/*
 * Moves the people of the street: the driver breathes, the seller sorts his vegetables, the shopkeeper and his
 * customers talk with their hands. The joints come from blender/street/people.py. Positions are in each
 * person's own frame: x to their left, y up, z ahead of them, in metres.
 */
interface Rig { name: string; at: Vec3; yaw: number; hip: Vec3; neck: Vec3; arms: [Vec3, Vec3, Vec3][] }

const { sin, PI } = Math
const smooth = MathUtils.smoothstep
/** 0, up to 1 between a and b, and back to 0, easing over `ease` seconds at each end. */
const during = (t: number, a: number, b: number, ease = 0.7) => smooth(t, a, a + ease) * (1 - smooth(t, b - ease, b))

/** An arm that reaches for a point, keeping its elbow bent the way it was modelled. */
class Arm {
  private shoulder: Vector3
  private wrist: Vector3
  private upperDir: Vector3
  private foreDir: Vector3
  private bend: Vector3
  private a: number
  private b: number
  private to = new Vector3()
  private elbow = new Vector3()
  private dir = new Vector3()
  private pole = new Vector3()

  constructor([s, e, w]: [Vec3, Vec3, Vec3], private upper: Bone, private fore: Bone) {
    this.shoulder = new Vector3(...s)
    const elbow = new Vector3(...e)
    this.wrist = new Vector3(...w)
    this.upperDir = elbow.clone().sub(this.shoulder)
    this.foreDir = this.wrist.clone().sub(elbow)
    this.a = this.upperDir.length()
    this.b = this.foreDir.length()
    this.upperDir.normalize()
    this.foreDir.normalize()
    const line = this.wrist.clone().sub(this.shoulder).normalize()
    this.bend = this.upperDir.clone().addScaledVector(line, -this.upperDir.dot(line)).normalize()
  }

  /** Moves the wrist this far from where it was modelled. */
  reach(x: number, y: number, z: number) {
    const { to, elbow, dir, pole, a, b, shoulder } = this
    to.set(x, y, z).add(this.wrist)
    dir.subVectors(to, shoulder)
    const d = MathUtils.clamp(dir.length(), Math.abs(a - b) + 0.02, (a + b) * 0.998)
    dir.normalize()
    to.copy(shoulder).addScaledVector(dir, d)
    const along = (a * a - b * b + d * d) / (2 * d)
    pole.copy(this.bend).addScaledVector(dir, -this.bend.dot(dir)).normalize()
    elbow.copy(shoulder).addScaledVector(dir, along).addScaledVector(pole, Math.sqrt(Math.max(0, a * a - along * along)))
    this.upper.quaternion.setFromUnitVectors(this.upperDir, dir.subVectors(elbow, shoulder).normalize())
    this.fore.quaternion.setFromUnitVectors(this.foreDir, dir.subVectors(to, elbow).normalize())
    this.fore.position.copy(elbow).sub(this.upper.parent!.userData.rest as Vector3)
  }
}

/** How far the seller has turned to you, and how much he is talking. */
let turned = 0, saying = 0

interface Person { torso: Bone; head: Bone; right: Arm; left: Arm; restY: number }

/** Shop talk goes round in turns: the customer asks, the shopkeeper answers, her friend chips in. */
const TALK = 15
export type Act = (p: Person, t: number) => void
const ACTS: Record<string, Act> = {
  driver(p, t) {
    // In over two seconds, out over three, with a short rest
    const c = t % 5.4
    const breath = smooth(c, 0, 2) * (1 - smooth(c, 2.2, 4.9))
    p.torso.position.y = p.restY + breath * 0.036
    p.head.rotation.set(0, 0, -breath * 0.05)
  },
  seller(p, t) {
    turned += ((seller.debating ? 1 : 0) - turned) * 0.05
    if (turned > 0.01) {
      // Leaves his vegetables, looks up at you and argues with both hands
      saying += ((performance.now() - seller.spokeAt < 4200 ? 1 : 0) - saying) * 0.08
      const s = saying * turned, k = turned
      p.torso.rotation.set(0.1 * k + 0.03 * sin(t * 2.1) * s, -0.2 * k + 0.07 * sin(t * 1.3) * s, 0)
      p.head.rotation.set(-0.14 * k + 0.07 * sin(t * 5.1) * s, -0.38 * k + 0.08 * sin(t * 1.9) * s, 0.07 * sin(t * 2.7) * s)
      p.right.reach((-0.1 + 0.05 * sin(t * 3.7)) * s, 0.03 * k + (0.24 + 0.08 * sin(t * 5.3)) * s, (0.04 + 0.05 * sin(t * 2.6)) * s)
      p.left.reach((0.06 + 0.04 * sin(t * 3.1 + 1)) * s, 0.02 * k + (0.14 + 0.07 * sin(t * 4.4 + 2)) * s, 0.03 * s)
      return
    }
    // Picks a tomato up, looks it over, puts it back a little to the side, while the other hand tidies
    const c = t % 7
    const lift = during(c, 0.6, 4.2, 1.1)
    const look = during(c, 1.5, 3.6, 0.6)
    const aside = during(c, 3, 6.6, 1.2)
    p.torso.rotation.set(-0.05 * lift, 0.09 * sin(t * 0.55), 0)
    p.head.rotation.set(0.12 - 0.1 * look, -0.28 * lift + 0.16 * aside, 0)
    p.right.reach(0.04 * lift - 0.09 * aside, 0.2 * lift + 0.05 * during(c, 3.4, 5, 0.6), -0.09 * lift + 0.02 * look * sin(t * 5))
    const tidy = during(c, 4, 7, 0.6) + during(c, 0, 2.2, 0.6)
    p.left.reach(0.05 * sin(t * 2.3) * tidy, 0.03 + 0.035 * sin(t * 4.6) * tidy, -0.05 + 0.05 * sin(t * 2.3 + 1.2) * tidy)
  },
  shopkeeper(p, t) {
    const c = t % TALK
    const talk = during(c, 4.6, 9.6)
    p.torso.rotation.set(0.02 * sin(t * 0.9), 0.05 * sin(t * 0.5), 0)
    p.head.rotation.set(0.06 * sin(t * 4.2) * talk + 0.05 * during(c, 1, 4) * sin(t * 5), -0.12 + 0.2 * sin(t * 0.42), 0.05 * sin(t * 2.1) * talk)
    // Holds the packet up to show it; the free hand opens out as he names a price
    p.right.reach(0.03 * sin(t * 2.4) * talk, 0.05 + 0.09 * talk + 0.035 * sin(t * 4.1) * talk, -0.02)
    p.left.reach(0.07 * talk + 0.03 * sin(t * 3.2) * talk, 0.2 * talk + 0.05 * sin(t * 4.8) * talk, 0.02 * talk)
  },
  customer(p, t) {
    const c = t % TALK
    const talk = during(c, 0, 5)
    p.torso.rotation.set(0, 0.05 * sin(t * 0.6 + 1), 0.015 * sin(t * 0.8))
    p.head.rotation.set(0.05 * sin(t * 4.6) * talk, 0.1 * sin(t * 0.7) + 0.35 * during(c, 10.2, 14), 0.06 * sin(t * 2.6) * talk)
    // Points and turns her palm as she asks; otherwise the hand hovers over the counter
    p.right.reach(-0.07 * talk * sin(t * 2.9), 0.03 + 0.1 * talk + 0.06 * sin(t * 5.2) * talk, -0.05 - 0.04 * talk)
    p.left.reach(0, 0.012 * sin(t * 1.4), 0)
  },
  friend(p, t) {
    const c = t % TALK
    const talk = during(c, 9.6, 14.4, 0.9)
    p.torso.rotation.set(0, 0.04 * sin(t * 0.5), 0.02 * sin(t * 0.7))
    p.head.rotation.set(0.05 * sin(t * 4) * talk, -0.12 + 0.08 * sin(t * 0.6) - 0.3 * during(c, 8.6, 14.6), 0.05 * sin(t * 2.2) * talk)
    // Raises her free hand to the side
    p.right.reach((-0.15 + 0.05 * sin(t * 3.4)) * talk, (0.37 + 0.06 * sin(t * 4.9)) * talk, (0.17 + 0.03 * sin(t * 2)) * talk)
    p.left.reach(0, 0, 0)
  },
}

/** Turns the baked people into a jointed model. Runs once per loaded file. `more` adds to what they can do. */
export function jointed(source: Mesh, material: MeshBasicMaterial, more: Record<string, Act> = {}) {
  const rigs = source.userData.rig as Rig[]
  const root = new Group()
  const street = new Bone()
  root.add(street)
  const bones = [street]
  const people = rigs.map((r) => {
    const frame = new Group()
    frame.position.set(...r.at)
    frame.rotation.y = r.yaw
    root.add(frame)
    const rest = new Vector3(...r.hip)
    const joint = (at: Vec3, parent: Group | Bone) => {
      const bone = new Bone()
      bone.position.set(...at)
      if (parent !== frame) bone.position.sub(rest)
      parent.add(bone)
      bones.push(bone)
      return bone
    }
    const torso = joint(r.hip, frame)
    torso.userData.rest = rest
    const head = joint(r.neck, torso)
    // Always four arm joints, so the numbering stays the same for everyone
    const arms = [0, 1].map((i) => {
      const a = r.arms[i] ?? [r.hip, r.hip, r.hip]
      const upper = joint(a[0], torso)
      const fore = joint(a[1], torso)
      return r.arms[i] ? new Arm(a, upper, fore) : null
    })
    return { act: more[r.name] ?? ACTS[r.name], person: { torso, head, right: arms[0]!, left: arms[1]!, restY: rest.y } }
  })
  const mesh = new SkinnedMesh(source.geometry, material)
  mesh.position.copy(source.position)
  mesh.scale.copy(source.scale)
  mesh.frustumCulled = false
  mesh.raycast = () => {}
  root.add(mesh)
  root.updateMatrixWorld(true)
  mesh.bind(new Skeleton(bones))
  return { root, people }
}

export function StreetPeople({ rig, still }: { rig: ReturnType<typeof jointed>; still: boolean }) {
  const rest = useMemo(() => rig.root.getObjectsByProperty('isBone', true).map((b) => [b, b.position.clone(), new Quaternion()] as const), [rig])
  useFrame(({ clock }) => {
    if (still) rest.forEach(([b, p, q]) => { b.position.copy(p); b.quaternion.copy(q) })
    else rig.people.forEach(({ act, person }) => act(person, clock.elapsedTime + PI))
  })
  return <primitive object={rig.root} />
}
