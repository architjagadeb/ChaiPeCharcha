import { useFrame } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import { AdditiveBlending, Color, DoubleSide, Group, InstancedMesh, MathUtils, Matrix4, Mesh, MeshBasicMaterial, PlaneGeometry, Quaternion, Vector3 } from 'three'
import { stopAt, type City } from '../../config/ride'
import { useShape, useSharedMap } from './files'
import { keepLamps, SIZE, softBlot } from './Moving'
import { fall, inside, way } from './way'

/*
 * Bengaluru's traffic: a queue facing our way that does not move. The auto squeezes past it on the left, and scooters
 * with deliveries go up the gap between.
 */
type Kind = keyof typeof TAILS
/** Brake lamps: how far from the middle, how high, how far behind. */
const TAILS = { car: [0.54, 0.7, 2.06], cab: [0.54, 0.7, 2.06], rick: [0.5, 0.72, 1.41], bus: [0.95, 1, 4.46], scooty: [0, 0.62, 0.84] } as const
const PAINTS = ['#ffffff', '#c4483c', '#5c7fc4', '#8d939c', '#4a4d55', '#e8d9b8']
const QUEUE: Kind[] = ['car', 'rick', 'cab', 'car', 'bus', 'car', 'rick', 'car', 'cab', 'car', 'rick', 'car', 'cab']
/** The queue stands from 62 m before the halt to the signal, and again from just past the zebra crossing down into the underpass. */
const STRETCHES = [[-63, 2.4], [11, 53]] as const
/** Whatever stands nearest ahead of the halt is low, so that the palace shows over it. */
const LOW = 24
const SCOOTERS = 3, GAP = 0.12, RUN = 114

export function Jam({ i, city, still }: { i: number; city: City; still: boolean }) {
  const map = useSharedMap('moving'), models = useShape('moving')
  const { group, rides, riders, glows, pools, materials, dispose } = useMemo(() => {
    const group = new Group(), tint = new Color(city.tint)
    const materials = PAINTS.map((paint) => {
      const material = new MeshBasicMaterial({ map, side: DoubleSide, toneMapped: false, color: tint.clone().multiply(new Color(paint)) })
      keepLamps(material)
      return { material, colour: material.color.clone() }
    })
    const shade = new MeshBasicMaterial({ map: softBlot(), color: '#000000', transparent: true, opacity: 0.6, depthWrite: false, toneMapped: false })
    const flat = new PlaneGeometry().rotateX(-Math.PI / 2), upright = new PlaneGeometry()
    const make = (kind: Kind, paint: number) => {
      const source = models.getObjectByName(kind) as Mesh, holder = new Group(), mesh = new Mesh(source.geometry, materials[paint].material)
      mesh.position.copy(source.position)
      mesh.scale.copy(source.scale)
      const [w, l] = SIZE[kind], shadow = new Mesh(flat, shade)
      shadow.position.y = 0.03
      shadow.scale.set(w * 1.25, 1, l * 1.2)
      holder.add(mesh, shadow)
      group.add(holder)
      return holder
    }
    const rides: { kind: Kind; at: number; x: number; holder: Group }[] = []
    let n = 0
    for (const [from, to] of STRETCHES) {
      for (let front = to; ; n++) {
        const pick = QUEUE[(n * 5 + 3) % QUEUE.length], kind = front > 0 && front < LOW && pick === 'bus' ? 'car' : pick, long = SIZE[kind][1] - 0.5
        if (front - long < from) break
        rides.push({ kind, at: front - long / 2, x: 1.8 + 0.14 * Math.sin(n * 2.3), holder: make(kind, kind === 'car' ? n % PAINTS.length : 0) })
        front -= long + 0.75 + 0.5 * Math.abs(Math.sin(n * 1.7))
      }
    }
    const riders = Array.from({ length: SCOOTERS }, () => make('scooty', 0))
    // All the brake lights in one go, and the red they throw on the wet road
    const light = (opacity: number) => new MeshBasicMaterial({ map: softBlot(), transparent: true, opacity, blending: AdditiveBlending, depthWrite: false, toneMapped: false, fog: false })
    const count = rides.length * 2 + SCOOTERS
    const glows = new InstancedMesh(upright, light(0.95), count), pools = new InstancedMesh(flat, light(0.5), rides.length)
    for (const m of [glows, pools]) { m.frustumCulled = false; group.add(m) }
    for (let k = 0; k < count; k++) glows.setColorAt(k, new Color('#ff2a14'))
    for (let k = 0; k < rides.length; k++) pools.setColorAt(k, new Color('#c01208'))
    const dispose = () => {
      materials.forEach((m) => m.material.dispose())
      for (const m of [glows, pools]) { (m.material as MeshBasicMaterial).dispose(); m.dispose() }
      shade.dispose(); flat.dispose(); upright.dispose()
    }
    return { group, rides, riders, glows, pools, materials, dispose }
  }, [map, models, city])
  useEffect(() => dispose, [dispose])
  const tmp = useRef({ m: new Matrix4(), p: new Vector3(), q: new Quaternion(), s: new Vector3(), c: new Color() })
  useFrame(({ clock }) => {
    const t = still ? 0 : clock.elapsedTime, { m, p, q, s, c } = tmp.current
    const place = (holder: Group, x: number, ahead: number) => {
      const y = fall(i, ahead)
      holder.position.set(x, y + 0.02, -ahead)
      holder.rotation.x = Math.atan(fall(i, ahead + 1) - y)
      holder.visible = Math.abs(stopAt(i) + ahead - way.d) < 150
    }
    rides.forEach(({ kind, at, x, holder }, k) => {
      // Now and then one creeps up half a metre, for all the good it does, and rolls back too slowly to notice
      const beat = (t / 17 + k * 0.381) % 1, creep = 0.42 * (MathUtils.smoothstep(beat, 0, 0.07) - MathUtils.smoothstep(beat, 0.07, 1))
      const ahead = at + creep, [w, h, back] = TAILS[kind]
      place(holder, x, ahead)
      holder.children[0].position.y = (models.getObjectByName(kind) as Mesh).position.y + (still ? 0 : 0.004 * Math.sin(t * 38 + k))
      // The brake is let go just before it moves
      const on = beat > 0.95 || beat < 0.06 ? 0.25 : 1, size = kind === 'bus' ? 0.95 : 0.75
      for (const side of [0, 1]) {
        glows.setMatrixAt(k * 2 + side, m.compose(p.set(x + (side ? w : -w), holder.position.y + h, -ahead + back), q.identity(), s.set(size, size, 1)))
        glows.setColorAt(k * 2 + side, c.set('#ff2a14').multiplyScalar(on))
      }
      pools.setMatrixAt(k, m.compose(p.set(x, holder.position.y + 0.05, -ahead + back + 0.9), q.setFromAxisAngle(p.clone().set(1, 0, 0), holder.rotation.x), s.set(2.8, 1, 3)))
      pools.setColorAt(k, c.set('#c01208').multiplyScalar(on))
    })
    riders.forEach((holder, k) => {
      const ahead = -62 + ((t * 5.4 + (k * RUN) / SCOOTERS + 9 * Math.sin(k * 2)) % RUN + RUN) % RUN
      place(holder, GAP + 0.07 * Math.sin(t * 0.9 + k * 2), ahead)
      holder.rotation.z = 0.05 * Math.cos(t * 0.9 + k * 2)
      const [, h, back] = TAILS.scooty
      glows.setMatrixAt(rides.length * 2 + k, m.compose(p.set(holder.position.x, holder.position.y + h, -ahead + back), q.identity(), s.set(0.5, 0.5, 1)))
    })
    for (const x of [glows, pools]) { x.instanceMatrix.needsUpdate = true; x.instanceColor!.needsUpdate = true }
    const dim = 1 - 0.3 * inside(way.d)
    materials.forEach(({ material, colour }) => material.color.copy(colour).multiplyScalar(dim))
  })
  return <primitive object={group} />
}
