import { useFrame } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import { AdditiveBlending, BufferAttribute, BufferGeometry, CanvasTexture, Color, DoubleSide, Euler, Group, InstancedMesh, MathUtils, Matrix4, Mesh, MeshBasicMaterial, Points, PointsMaterial, Quaternion, Vector3 } from 'three'
import { EXIT, stopAt, STOPS, type City, type Stop } from '../../config/ride'
import { useShape, useSharedMap } from './files'
import { fall, inside, way } from './way'

const { sin, cos, PI } = Math

/** A round soft blot, for shadows and for haze. */
let blot: CanvasTexture | undefined
export function softBlot() {
  if (blot) return blot
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = 128
  const g = canvas.getContext('2d')!, soft = g.createRadialGradient(64, 64, 0, 64, 64, 64)
  soft.addColorStop(0, '#ffffffff')
  soft.addColorStop(0.45, '#ffffff99')
  soft.addColorStop(1, '#ffffff00')
  g.fillStyle = soft
  g.fillRect(0, 0, 128, 128)
  return (blot = new CanvasTexture(canvas))
}

const LOOP = 236, SPEED = 6.8
export const SIZE = { erick: [1.7, 3.6], rick: [1.9, 3.4], car: [2.1, 4.8], cab: [2.1, 4.8], kaali: [2.1, 4.8], bus: [3.1, 9.8], tonga: [2, 5.6], tram: [2.5, 9.8], scooty: [0.7, 1.9] }
/** Headlamps, for cities in the dark: how far apart from the middle, how high, how far forward. The tonga has none. */
const LAMPS: Partial<Record<keyof typeof SIZE, [number, number, number]>> = { erick: [0.42, 0.85, 1.55], rick: [0.5, 0.72, 1.12], car: [0.6, 0.68, 2.15], cab: [0.6, 0.68, 2.15], kaali: [0.6, 0.68, 2.15], bus: [0.95, 1.0, 4.5], tram: [0, 1.08, 4.85] }
/** What is dark takes the evening's colour; lit lamps and windows keep their own. */
export function keepLamps(material: MeshBasicMaterial) {
  material.onBeforeCompile = (shader) => {
    shader.fragmentShader = shader.fragmentShader.replace('#include <map_fragment>', `vec4 lit = texture2D(map, vMapUv);
  diffuseColor = mix(diffuseColor * lit, lit, smoothstep(0.56, 0.74, max(lit.r, max(lit.g, lit.b))));`)
  }
  material.customProgramCacheKey = () => 'lamps'
}
/** The hips of the tonga's horse, as in blender/ride/tonga.py, and when each leg steps in a trot: the diagonal pairs together. */
const HIP = 1.08, LEGS = [[-0.15, 1.75, 0], [0.15, 1.75, PI], [-0.16, 0.62, PI], [0.16, 0.62, 0]]

/** Comes the other way in the far lane, out of one tunnel and into the other. */
export function Traffic({ i, city, still }: { i: number; city: City; still: boolean }) {
  const map = useSharedMap('moving'), models = useShape('moving')
  const { rides, legs, material } = useMemo(() => {
    const material = new MeshBasicMaterial({ map, side: DoubleSide, toneMapped: false, color: city.tint })
    if (city.lamps) keepLamps(material)
    const rides = city.traffic.map(([kind]) => {
      const source = models.getObjectByName(kind) as Mesh, mesh = new Mesh(source.geometry, material)
      mesh.position.copy(source.position)
      mesh.scale.copy(source.scale)
      return mesh
    })
    const leg = models.getObjectByName('leg') as Mesh
    const legs = city.traffic.map(([kind]) => kind !== 'tonga' ? [] : LEGS.map(([x, y]) => {
      const hip = new Group(), mesh = new Mesh(leg.geometry, material)
      mesh.position.copy(leg.position).setY(leg.position.y - HIP)
      mesh.scale.copy(leg.scale)
      hip.position.set(x, HIP, -y)
      hip.add(mesh)
      return hip
    }))
    return { rides, legs, material }
  }, [models, map, city])
  useEffect(() => () => material.dispose(), [material])
  const group = useRef<Group>(null)
  useFrame(({ clock }) => {
    group.current!.children.forEach((g, k) => {
      const ahead = LOOP / 2 - ((city.traffic[k][1] + (still ? 0 : clock.elapsedTime * SPEED)) % LOOP)
      const y = fall(i, ahead)
      g.position.set(1.78, y + 0.02, -ahead)
      // It heads this way, so what falls away ahead of us is a climb for it
      g.rotation.set(Math.atan(fall(i, ahead + 1) - y), PI, 0)
      g.children[0].position.y = still ? 0 : 0.012 * sin(clock.elapsedTime * 11 + k * 2)
      if (!still) legs[k].forEach((hip, n) => { hip.rotation.x = 0.5 * sin(clock.elapsedTime * 11 + LEGS[n][2]) })
      g.visible = Math.abs(stopAt(i) + ahead - way.d) < 170
    })
    material.color.set(city.tint).multiplyScalar(1 - 0.3 * inside(way.d))
  })
  return (
    <group ref={group}>
      {rides.map((ride, k) => {
        const [w, l] = SIZE[city.traffic[k][0]]
        return (
          <group key={k}>
            <group><primitive object={ride} />{legs[k].map((hip) => <primitive key={hip.uuid} object={hip} />)}</group>
            <mesh rotation-x={-PI / 2} position-y={0.03} scale={[w * 1.25, l * 1.2, 1]}>
              <planeGeometry /><meshBasicMaterial map={softBlot()} color="#000000" transparent opacity={0.6} depthWrite={false} toneMapped={false} />
            </mesh>
            {city.lamps && <Headlamps at={LAMPS[city.traffic[k][0]]} />}
          </group>
        )
      })}
    </group>
  )
}

/** A glow round each lamp, and the light it throws on the road. */
function Headlamps({ at }: { at?: [number, number, number] }) {
  if (!at) return null
  const [x, y, z] = at
  return (
    <>
      {(x ? [-x, x] : [0]).map((side) => (
        <mesh key={side} position={[side, y, -z - 0.06]} rotation-y={PI} scale={x ? 0.95 : 1.5}>
          <planeGeometry /><meshBasicMaterial map={softBlot()} color="#ffe2ac" transparent opacity={0.85} blending={AdditiveBlending} depthWrite={false} toneMapped={false} fog={false} />
        </mesh>
      ))}
      <mesh rotation-x={-PI / 2} position={[0, 0.045, -z - 3.4]} scale={[3.2, 7.4, 1]}>
        <planeGeometry /><meshBasicMaterial map={softBlot()} color="#8a6a3a" transparent opacity={0.6} blending={AdditiveBlending} depthWrite={false} toneMapped={false} fog={false} />
      </mesh>
    </>
  )
}

const FLOCK = 22
/** Pigeons peck about on the road until the auto comes, burst up in front of it, and circle the landmark. */
export function Birds({ i, gulls, ground, sky, tint }: { i: number; tint: string } & NonNullable<City['birds']>) {
  const map = useSharedMap('moving'), models = useShape('moving')
  const { meshes, rest, seeds } = useMemo(() => {
    // A gull is the same bird, near white and larger
    const material = new MeshBasicMaterial({ map, side: DoubleSide, toneMapped: false, color: gulls ? new Color(tint).multiplyScalar(2.7) : tint })
    const sources = ['bird', 'wingL', 'wingR'].map((n) => { const m = models.getObjectByName(n) as Mesh; m.updateMatrix(); return m })
    const meshes = sources.map((m) => { const all = new InstancedMesh(m.geometry, material, FLOCK); all.frustumCulled = false; return all })
    const seeds = Array.from({ length: FLOCK }, (_, k) => ({ a: k * 2.399, r: Math.sqrt((k + 0.5) / FLOCK), p: (k * 0.618) % 1 }))
    return { meshes, rest: sources.map((m) => m.matrix.clone()), seeds }
  }, [models, map, tint, gulls])
  const up = useRef(-1)
  const tmp = useMemo(() => ({ at: new Vector3(), on: new Vector3(), next: new Vector3(), q: new Quaternion(), e: new Euler(0, 0, 0, 'YXZ'), body: new Matrix4(), wing: new Matrix4(), one: new Vector3(1, 1, 1).multiplyScalar(gulls ? 1.7 : 1) }), [gulls])
  useFrame(({ clock }) => {
    const ahead = way.d - stopAt(i), t = clock.elapsedTime
    if (ahead < -45) up.current = -1
    else if (up.current < 0 && ahead > -14) up.current = t
    const { at, on, next, q, e, body, wing, one } = tmp
    const place = (s: (typeof seeds)[number], time: number, out: Vector3) => {
      const a = s.a + time * (0.42 + 0.1 * s.p)
      return out.set(sky[0] + (11 + 5 * s.r) * cos(a), sky[1] + 3 * s.p + 1.6 * sin(time * 0.6 + s.a), -sky[2] + (13 + 5 * s.r) * sin(a))
    }
    seeds.forEach((s, k) => {
      const since = up.current < 0 ? -1 : t - up.current - s.p * 0.7
      const x = ground[0] + 1.9 * s.r * cos(s.a), z = -ground[1] + 3.2 * s.r * sin(s.a)
      on.set(x + 0.1 * sin(t * 0.7 + s.a), fall(i, -z) + 0.09, z)
      let beat = 0, fold = 1
      if (since <= 0) { at.copy(on); e.set(0.5 * Math.max(0, sin(t * 3 + s.a * 5)) ** 4, s.a, 0) }
      else {
        const k2 = MathUtils.smootherstep(since, 0, 6.5)
        place(s, t, at)
        place(s, t + 0.1, next)
        e.set(-0.7 * (1 - k2), Math.atan2(-(next.x - at.x), -(next.z - at.z)), 0.35 * k2)
        at.lerp(on, 1 - k2)
        at.y += 5 * sin(PI * Math.min(1, since / 6.5)) * (1 - k2)
        // They glide now and then once they are up
        beat = sin(t * (gulls ? 11 : 26) + s.a * 9) * (since < 5 || sin(t * 0.8 + s.a) > -0.2 ? 0.95 : 0.12)
        fold = 0
      }
      body.compose(at, q.setFromEuler(e), one)
      meshes[0].setMatrixAt(k, wing.multiplyMatrices(body, rest[0]))
      for (const side of [1, 2]) {
        const s2 = side === 1 ? -1 : 1
        // Folded, a wing lies back along the body
        wing.makeRotationFromEuler(e.set(0, fold * s2 * -1.35, s2 * (beat + fold * 0.12))).premultiply(body)
        meshes[side].setMatrixAt(k, wing.multiply(rest[side]))
      }
    })
    meshes.forEach((m) => { m.instanceMatrix.needsUpdate = true })
  })
  return <>{meshes.map((m) => <primitive key={m.uuid} object={m} />)}</>
}

const PAPER = ['#d8322a', '#f4c22b', '#1d7f9c', '#e9e4d6', '#7a2a86', '#2f8f46', '#ef7a1a']
/** Paper kites that dart about over the roofs, each with a short tail. */
export function Kites({ still }: { still: boolean }) {
  const { shape, material } = useMemo(() => {
    const shape = new BufferGeometry()
    const [top, left, low, right] = [[0, 0.62], [-0.56, 0], [0, -0.7], [0.56, 0]]
    const flat = [top, left, low, top, low, right, [-0.05, -0.66], [-0.2, -0.95], [0.2, -0.95]].flatMap(([x, y]) => [x, y, 0.09 * Math.abs(x)])
    shape.setAttribute('position', new BufferAttribute(new Float32Array(flat), 3))
    // One half in the shade
    shape.setAttribute('color', new BufferAttribute(new Float32Array([1, 1, 1, 0.72, 0.72, 0.72, 0.4, 0.4, 0.4].flatMap((c) => [c, c, c])), 3))
    return { shape, material: PAPER.map((color) => new MeshBasicMaterial({ color, vertexColors: true, side: DoubleSide, toneMapped: false, fog: false })) }
  }, [])
  useEffect(() => () => { shape.dispose(); material.forEach((m) => m.dispose()) }, [shape, material])
  const group = useRef<Group>(null)
  useFrame(({ clock }) => {
    const t = still ? 0 : clock.elapsedTime
    group.current!.children.forEach((g, k) => {
      const p = k * 2.399, side = k % 2 ? 1 : -1, dive = sin(t * 0.37 + p) ** 9
      const x = side * (9 + (k * 5.3) % 22) + 3 * sin(t * 0.31 + p) + 1.2 * sin(t * 1.13 + p)
      const y = 19 + (k * 3.7) % 13 + 1.6 * sin(t * 0.43 + p * 2) - 4 * Math.abs(dive)
      g.position.set(x, y, -(14 + (k * 11.7) % 62))
      g.rotation.set(0.35 + 0.15 * sin(t * 0.9 + p), 0.25 * sin(t * 0.5 + p), 0.5 * sin(t * 0.7 + p) + 0.12 * sin(t * 5 + p) + 2.2 * dive)
    })
  })
  return <group ref={group}>{Array.from({ length: 11 }, (_, k) => <mesh key={k} geometry={shape} material={material[k % PAPER.length]} scale={1.15 + (k % 3) * 0.2} />)}</group>
}

const PUFFS = 12
/** Smoke curling up from a grill or a stove. */
export function Smoke({ list }: { list: NonNullable<City['smoke']> }) {
  const group = useRef<Group>(null)
  useFrame(({ clock }) => {
    group.current!.children.forEach((g, k) => {
      const [x, height, ahead, size = 1] = list[Math.floor(k / PUFFS)]
      const age = (clock.elapsedTime * 0.3 + (k % PUFFS) / PUFFS) % 1, p = k * 2.4
      g.position.set(x + 0.6 * age * age + 0.12 * sin(clock.elapsedTime * 0.8 + p + age * 4) * age, height + 2.3 * size * age, -ahead + 0.1 * size * sin(p))
      g.scale.setScalar(size * (0.28 + 1.25 * age))
      ;((g as Mesh).material as MeshBasicMaterial).opacity = (size < 1 ? 0.4 : 0.9) * Math.min(1, age * 8) * (1 - age) ** 0.85
    })
  })
  return (
    <group ref={group}>
      {Array.from({ length: list.length * PUFFS }, (_, k) => (
        <mesh key={k}><planeGeometry /><meshBasicMaterial map={softBlot()} color="#ffffff" transparent depthWrite={false} toneMapped={false} /></mesh>
      ))}
    </group>
  )
}

const LAKE_LOOP = 170
/** Shikaras, each paddled along its own line on the water, or ferries crossing the river: how far ahead each crosses, and where it begins. */
export function Boats({ water, list, tint, still, kind }: NonNullable<City['boats']> & { tint: string; still: boolean }) {
  const map = useSharedMap('moving'), source = useShape('moving').getObjectByName(kind ?? 'boat') as Mesh
  const material = useMemo(() => {
    const material = new MeshBasicMaterial({ map, side: DoubleSide, toneMapped: false, color: tint })
    if (kind === 'ferry') keepLamps(material)
    return material
  }, [map, tint, kind])
  useEffect(() => () => material.dispose(), [material])
  const group = useRef<Group>(null)
  useFrame(({ clock }) => {
    const t = still ? 0 : clock.elapsedTime
    group.current!.children.forEach((g, k) => {
      const [x, start, dir] = list[k]
      if (kind === 'vallam') { // riding the swell, out at sea or at anchor
        const lift = sin(t * 0.9 + k * 2)
        g.position.set(dir ? MathUtils.euclideanModulo(start + dir * 1.9 * t + 160, 210) - 160 : start + 0.6 * sin(t * 0.11 + k), water + 0.22 * lift, -x)
        g.rotation.set(0.07 * sin(t * 0.9 + k * 2 + 1.1), dir ? (-dir * PI) / 2 : 1 + k + 0.12 * sin(t * 0.13 + k), 0.09 * sin(t * 0.75 + k))
        return
      }
      if (kind) { // from bank to bank, across the view
        g.position.set(MathUtils.euclideanModulo(start + dir * 2.6 * t + 210, 255) - 210, water + 0.04 * sin(t * 0.9 + k), -x)
        g.rotation.set(0.006 * sin(t * 0.8 + k), (-dir * PI) / 2, 0.012 * sin(t * 0.7 + k * 2))
        return
      }
      // Each stroke of the paddle pushes it on a little
      const gone = 1.15 * t + 0.16 * sin(t * 1.5 + k)
      const ahead = MathUtils.euclideanModulo(start + dir * gone + 70, LAKE_LOOP) - 70
      g.position.set(x + 0.3 * sin(t * 0.12 + k), water + 0.02 * sin(t * 1.1 + k), -ahead)
      g.rotation.set(0.008 * sin(t * 1.5 + k), (dir > 0 ? 0 : PI) + 0.03 * sin(t * 0.2 + k), 0.018 * sin(t * 0.9 + k * 2))
    })
  })
  return (
    <group ref={group}>
      {list.map((_, k) => (
        <group key={k} scale={kind ? 1.6 : 1}>
          <mesh geometry={source.geometry} material={material} position={source.position} scale={source.scale} />
          <mesh rotation-x={-PI / 2} position-y={0.03} scale={kind === 'ferry' ? [5.5, 18, 1] : [2.6, 11, 1]}>
            <planeGeometry /><meshBasicMaterial map={softBlot()} color="#0b1c22" transparent opacity={0.6} depthWrite={false} toneMapped={false} />
          </mesh>
        </group>
      ))}
    </group>
  )
}

/** Falling snow round the auto, none of it inside. It stays with the auto, so it is not part of the sliding country. */
export function Snowfall() {
  const flakes = useMemo(() => {
    const points = new Points(new BufferGeometry(), new PointsMaterial({ color: '#ffffff', size: 0.1, map: softBlot(), transparent: true, opacity: 0.9, depthWrite: false, toneMapped: false }))
    points.geometry.setAttribute('position', new BufferAttribute(Float32Array.from({ length: 700 * 3 }, () => Math.random()), 3))
    points.frustumCulled = false
    return points
  }, [])
  useEffect(() => () => { flakes.geometry.dispose(); flakes.material.dispose() }, [flakes])
  useFrame(({ clock }, rawDelta) => {
    const delta = Math.min(rawDelta, 0.05), t = clock.elapsedTime
    const i = STOPS.findIndex((s, k) => s.city.snow && !way.failed.has(k) && way.d < stopAt(k) + EXIT - 3 && way.d > stopAt(k) - 70)
    flakes.visible = i >= 0
    if (i < 0) return
    // Not in the tunnel ahead
    const end = Math.max(-30, way.d - stopAt(i) - EXIT)
    const p = flakes.geometry.getAttribute('position') as BufferAttribute
    for (let k = 0; k < p.count; k++) {
      let x = p.getX(k), y = p.getY(k) - delta * (0.9 + (k % 7) * 0.08), z = p.getZ(k) + way.speed * delta
      if (y < 0 || z > -2.3 || z < end || Math.abs(x) > 17) {
        const anywhere = y >= 0 || k % 2
        x = (Math.random() - 0.5) * 34; y = anywhere ? Math.random() * 10 : 10; z = -2.3 + Math.random() * (end + 2.3)
      }
      p.setXYZ(k, x + sin(t + k) * delta * 0.3, y, z)
    }
    p.needsUpdate = true
  })
  return <primitive object={flakes} />
}

/** Sheets of smoke or mist that drift across the road ahead. */
export function Haze({ stop, city }: { stop: Stop; city: City }) {
  const group = useRef<Group>(null)
  useFrame(({ clock }) => {
    const t = clock.elapsedTime
    group.current!.children.forEach((m, k) => {
      const x = ((t * (0.5 + 0.12 * k) + k * 17) % 70) - 35
      m.position.set(x, 3 + (k % 3) * 1.4, -28 - k * 11)
      ;((m as Mesh).material as MeshBasicMaterial).opacity = city.haze * 0.55 * (1 - Math.abs(x) / 35)
    })
  })
  return (
    <group ref={group}>
      {Array.from({ length: 6 }, (_, k) => (
        <mesh key={k} scale={[44, 13, 1]}><planeGeometry /><meshBasicMaterial map={softBlot()} color={stop.horizon} transparent depthWrite={false} toneMapped={false} fog={false} /></mesh>
      ))}
    </group>
  )
}
