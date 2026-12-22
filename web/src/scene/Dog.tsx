import { useFrame, useLoader, useThree } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import { Bone, BufferAttribute, CatmullRomCurve3, Color, MathUtils, MeshStandardMaterial, Skeleton, SkinnedMesh, SRGBColorSpace, Vector3, type Group, type Mesh } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import type { Mode } from '../config/layout'
import { streetUrl } from './streetFiles'
import { roadTime } from './Traffic'

/** The way in from the left, ending where it sleeps, and which way it then faces (0 is to the right, a quarter turn is to the viewer). */
const WAY: Record<Mode | 'short', { path: [x: number, z: number][]; facing: number }> = {
  desktop: { path: [[-4.6, 2.5], [-2.6, 2.25], [-1.25, 2.05], [-0.66, 1.3]], facing: 0.95 },
  portrait: { path: [[-2.9, 2.7], [-2, 2.5], [-1.4, 2.35], [-1.06, 1.9]], facing: 1.3 },
  // A phone on its side: the radio covers the ground by the table, so it sleeps beside the bench
  short: { path: [[-5.4, 2.1], [-4.3, 1.9], [-3.2, 1.6], [-2.6, 1.15]], facing: 0.8 },
}
const SPEED = 0.75
/** Seconds: before it first turns up, turning round before it lies down, lying down or getting up, asleep, and away. */
const FIRST = 9, CIRCLE = 2.4, FOLD = 1.5, SLEEP = 75, AWAY = 24

interface Joint { name: string; parent: number; at: [number, number, number] }
const PAWS = { fore: [0.225, 0.028], hind: [-0.23, 0.028] } as const

function build(source: Mesh) {
  const geometry = source.geometry.clone()
  // The file stores small whole numbers; a skin needs real positions
  const p = source.geometry.getAttribute('position'), c = source.geometry.getAttribute('color')
  const at = new Float32Array(p.count * 3), tint = new Float32Array(p.count * 3)
  const color = new Color()
  for (let i = 0; i < p.count; i++) {
    at.set([p.getX(i) * source.scale.x + source.position.x, p.getY(i) * source.scale.x + source.position.y, p.getZ(i) * source.scale.x + source.position.z], i * 3)
    color.setRGB(c.getX(i), c.getY(i), c.getZ(i), SRGBColorSpace).toArray(tint, i * 3)
  }
  geometry.setAttribute('position', new BufferAttribute(at, 3))
  geometry.setAttribute('color', new BufferAttribute(tint, 3))
  geometry.computeVertexNormals()
  const joints = source.userData.bones as Joint[]
  const bones = joints.map(({ name }) => Object.assign(new Bone(), { name }))
  joints.forEach(({ parent, at: [x, y, z] }, i) => {
    const from = parent < 0 ? [0, 0, 0] : joints[parent].at
    bones[i].position.set(x - from[0], y - from[1], z - from[2])
    if (parent >= 0) bones[parent].add(bones[i])
  })
  const mesh = new SkinnedMesh(geometry, new MeshStandardMaterial({ vertexColors: true, roughness: 0.92, color: new Color(1.45, 1.4, 1.35) }))
  mesh.add(bones[0])
  mesh.bind(new Skeleton(bones))
  mesh.castShadow = mesh.receiveShadow = true
  mesh.frustumCulled = false
  mesh.raycast = () => {}
  const bone = Object.fromEntries(bones.map((b) => [b.name, b]))
  const spot = (name: string) => joints.find((j) => j.name === name)!.at
  /** A leg as three rods: their lengths and the angles they stand at, seen from the side. */
  const leg = (end: 'fore' | 'hind', side: 'L' | 'R') => {
    const names = ['Up', 'Low', 'Paw'].map((k) => end + k + side)
    const points = [...names.map((n) => spot(n).slice(0, 2)), PAWS[end]]
    return names.map((n, i) => {
      const dx = points[i + 1][0] - points[i][0], dy = points[i + 1][1] - points[i][1]
      const angle = Math.atan2(dy, dx)
      return { bone: bone[n], length: Math.hypot(dx, dy), rest: angle > 0 ? angle - 2 * Math.PI : angle }
    })
  }
  const legs = [leg('fore', 'L'), leg('fore', 'R'), leg('hind', 'L'), leg('hind', 'R')]
  return { mesh, bone, legs, body: spot('body'), shoulder: spot('foreUpL'), hip: spot('hindUpL'), neckRest: Math.atan2(spot('head')[1] - spot('neck')[1], spot('head')[0] - spot('neck')[0]) }
}

const LYING = { fore: [-2.72, -0.09, -0.02], hind: [-0.38, -2.97, 0] }
const smooth = (t: number) => MathUtils.smoothstep(t, 0, 1)
/** Paws swing with a trot: opposite corners together. */
const BEAT = [0, Math.PI, Math.PI, 0]

/** A street dog that wanders in, turns round once, and sleeps by the tea table. `pets` counts the taps. */
export function Dog({ mode, still, pets, onPet }: { mode: Mode; still: boolean; pets: number; onPet: () => void }) {
  const { scene } = useLoader(GLTFLoader, streetUrl('traffic.glb'))
  const rig = useMemo(() => build(scene.getObjectByName('dog') as Mesh), [scene])
  useEffect(() => () => { rig.mesh.geometry.dispose(); (rig.mesh.material as MeshStandardMaterial).dispose(); rig.mesh.skeleton.dispose(); document.body.style.cursor = '' }, [rig])
  const short = useThree((s) => mode === 'desktop' && s.size.height <= 500)
  const way = useMemo(() => {
    const { path, facing } = WAY[short ? 'short' : mode]
    const curve = new CatmullRomCurve3(path.map(([x, z]) => new Vector3(x, 0, z)))
    return { curve, walk: curve.getLength() / SPEED, facing: -facing }
  }, [mode, short])
  const group = useRef<Group>(null)
  const petted = useRef(-99)
  const lastPets = useRef(pets)
  const here = useMemo(() => ({ at: new Vector3(), ahead: new Vector3() }), [])

  useFrame(({ clock }) => {
    const g = group.current
    if (!g) return
    const now = clock.elapsedTime
    if (pets !== lastPets.current) { lastPets.current = pets; petted.current = now }
    const { curve, walk, facing } = way
    const round = walk * 2 + CIRCLE * 1.5 + FOLD * 2 + SLEEP + AWAY
    const t = still ? walk + CIRCLE + FOLD + 5 : (roadTime(now) - FIRST) % round
    const lieAt = walk + CIRCLE, upAt = lieAt + FOLD + SLEEP, goAt = upAt + FOLD + CIRCLE / 2
    g.visible = t >= 0 && t < goAt + walk
    if (!g.visible) return

    // Where it is and which way it faces
    curve.getTangentAt(1, here.ahead)
    const arrive = Math.atan2(-here.ahead.z, here.ahead.x)
    const home = facing + Math.PI * 2 * Math.round((arrive - facing) / (Math.PI * 2))
    let step = 0, yaw = home
    if (t < walk || t >= goAt) {
      const u = MathUtils.clamp(t < walk ? t / walk : 1 - (t - goAt) / walk, 0, 1)
      curve.getPointAt(u, here.at)
      curve.getTangentAt(u, here.ahead)
      yaw = Math.atan2(-here.ahead.z, here.ahead.x) + (t < walk ? 0 : Math.PI)
      step = 1
    } else {
      curve.getPointAt(1, here.at)
      if (t < lieAt) { const u = (t - walk) / CIRCLE; yaw = MathUtils.lerp(arrive, home + Math.PI * 2, smooth(u)); step = 0.6 * Math.min(1, u * 6, (1 - u) * 6) }
      else if (t > upAt + FOLD) { const u = (t - upAt - FOLD) / (CIRCLE / 2); yaw = MathUtils.lerp(home, arrive + Math.PI, smooth(u)); step = 0.6 * Math.min(1, u * 6, (1 - u) * 6) }
    }
    g.position.set(here.at.x, 0, here.at.z)
    g.rotation.y = yaw

    // How far it has lain down, and how awake a pat has made it
    const down = t < lieAt ? 0 : t < upAt ? smooth((t - lieAt) / FOLD) : 1 - smooth((t - upAt) / FOLD)
    const pat = still ? 0 : now - petted.current
    const awake = still ? 0 : smooth(pat / 0.35) * (1 - smooth((pat - 3.4) / 1))
    const asleep = smooth(down * 3 - 2) * (1 - awake)

    // Legs first; the body then rests on whichever paws are lowest
    const beat = now * 8.5
    const reach = rig.legs.map((rods, i) => {
      const lying = i < 2 ? LYING.fore : LYING.hind
      const swing = Math.sin(beat + BEAT[i]) * step, lift = Math.max(0, Math.cos(beat + BEAT[i])) * step
      const bend = i < 2 ? [0.4 * swing, 0.34 * swing - 0.75 * lift, 0.3 * swing - 0.9 * lift] : [0.36 * swing + 0.15 * lift, 0.36 * swing - 0.35 * lift, 0.36 * swing - 0.7 * lift]
      const angles = rods.map((r, k) => MathUtils.lerp(r.rest, lying[k], down) + bend[k] * (1 - down))
      return { angles, drop: rods.reduce((sum, r, k) => sum - r.length * Math.sin(angles[k]), 0) }
    })
    const front = Math.max(reach[0].drop, reach[1].drop) + 0.028, back = Math.max(reach[2].drop, reach[3].drop) + 0.028
    const { shoulder, hip, body, bone } = rig
    const pitch = Math.atan2((front - shoulder[1]) - (back - hip[1]), shoulder[0] - hip[0])
    const share = (body[0] - hip[0]) / (shoulder[0] - hip[0])
    bone.body.position.y = body[1] + MathUtils.lerp(back - hip[1], front - shoulder[1], share)
    bone.body.rotation.z = pitch
    const breath = 1 + 0.022 * Math.sin(now * 1.9) * down * (still ? 0 : 1)
    bone.body.scale.set(1, breath, breath)
    rig.legs.forEach((rods, i) => rods.forEach((r, k) => {
      const before = k ? reach[i].angles[k - 1] - rods[k - 1].rest : pitch
      r.bone.rotation.z = reach[i].angles[k] - r.rest - before
    }))

    // Head: up when it walks, on its paws asleep, up again with a tilt when patted
    const neck = MathUtils.lerp(MathUtils.lerp(0.72 + 0.05 * Math.sin(beat * 2) * step, -0.42, asleep), 0.95, awake * down)
    bone.neck.rotation.z = neck - rig.neckRest - pitch
    bone.neck.rotation.y = 0.55 * asleep
    bone.head.rotation.z = MathUtils.lerp(-0.1, -0.12, asleep) - (neck - rig.neckRest) + 0.12 * Math.max(0, Math.sin(pat * 16)) * (pat < 0.75 ? awake : 0)
    bone.head.rotation.x = 0.28 * awake * Math.sin(Math.min(pat, 3) * 1.5)
    bone.eyes.scale.y = 1 - 0.88 * asleep
    // Tail: up and swaying on its feet, flat on the ground lying down, thumping when patted
    const wag = Math.sin(now * (awake ? 17 : 6)) * (0.55 * awake + 0.16 * step * (1 - awake))
    bone.tail.rotation.set(0, wag + 1.15 * down * (1 - 0.6 * awake), 0.98 * down - pitch - 0.25 * awake * down)
    bone.tip.rotation.set(0, wag * 0.8 + 0.9 * down * (1 - 0.6 * awake), 0.95 * down)
  })

  return (
    <group ref={group}>
      <primitive object={rig.mesh} />
      {/* Unseen, and roomier than the dog so it is easy to tap */}
      <mesh position={[0.05, 0.24, 0]} onClick={(e) => { e.stopPropagation(); if (group.current?.visible) onPet() }}
        onPointerOver={(e) => { if (!group.current?.visible) return; e.stopPropagation(); document.body.style.cursor = 'pointer' }} onPointerOut={() => { document.body.style.cursor = '' }}>
        <boxGeometry args={[0.95, 0.5, 0.42]} />
        <meshBasicMaterial transparent opacity={0} depthWrite={false} />
      </mesh>
    </group>
  )
}
