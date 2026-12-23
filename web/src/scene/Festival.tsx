import { useFrame } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import { BufferAttribute, BufferGeometry, CanvasTexture, Color, DoubleSide, Euler, type Group, IcosahedronGeometry, type InstancedMesh, LatheGeometry, Matrix4, MeshLambertMaterial, Object3D, Quaternion, SRGBColorSpace, Vector2, Vector3 } from 'three'
import type { Vec3 } from '../config/characters'
import type { Mode } from '../config/layout'
import type { Look } from '../config/scenes'

/*
 * What the tapri wears on Republic Day: pennants, balloons, marigolds and a rangoli in saffron, white and green.
 * Colours only, one to a piece, and never arranged as the flag. Fetched only on the day.
 */
const SAFFRON = '#ff7a12', WHITE = '#f6f1e6', GREEN = '#12813a', LEAF = '#2c6b25', ROPE = '#5b4a35'
const COLOURS = [SAFFRON, WHITE, GREEN]

/** Two bamboo poles at the roof's front corners, and the strings: from, to, sag. The outer ends are on the trees (blender/street/street.py). */
interface Hang { corner: Vec3; strings: [Vec3, Vec3, number][]; balloons: Vec3; swag: { half: number; y: number; z: number }; rangoli: { z: number; r: number } }
const hang = (x: number, y: number, z: number, rest: Omit<Hang, 'corner' | 'strings'>): Hang => ({
  corner: [x, y, z], ...rest,
  strings: [
    [[-x, y, z], [x, y, z], 0.2],
    [[-x, y, z], [-6.3, y + 0.35, -3], 0.4],
    [[x, y, z], [7.5, y + 0.5, -3.1], 0.45],
    [[-6.3, y + 0.62, -3], [7.5, y + 0.62, -3.1], 0.45],
  ],
})
const HANG: Record<Mode, Hang> = {
  desktop: hang(2.03, 3.52, -1.25, { balloons: [2.03, 2.3, -1.22], swag: { half: 0.95, y: 0.9, z: -0.71 }, rangoli: { z: 0.95, r: 0.86 } }),
  portrait: hang(1.53, 3.72, -1.65, { balloons: [1.53, 2.5, -1.62], swag: { half: 0.6, y: 0.9, z: -1.16 }, rangoli: { z: 0.8, r: 0.62 } }),
}

/** Gathers coloured triangles into one shape, so that all of them are drawn at once. */
class Heap {
  at: number[] = []; tint: number[] = []; loose: number[] = []
  /** `loose` says how freely each corner blows: nothing at the rope, 1 at a pennant's tip; above that, the string's own swing. */
  add(corners: Vector3[], colour: string, loose: number[] = []) {
    const c = new Color(colour)
    corners.forEach((p, i) => { this.at.push(p.x, p.y, p.z); this.tint.push(c.r, c.g, c.b); this.loose.push(loose[i * 2] ?? 0, loose[i * 2 + 1] ?? 0) })
  }
  shape(from: BufferGeometry, place: Matrix4, colour: string) {
    const flat = from.index ? from.toNonIndexed() : from, p = flat.getAttribute('position')
    this.add(Array.from({ length: p.count }, (_, i) => new Vector3().fromBufferAttribute(p, i).applyMatrix4(place)), colour)
  }
  done() {
    const g = new BufferGeometry()
    g.setAttribute('position', new BufferAttribute(new Float32Array(this.at), 3))
    g.setAttribute('color', new BufferAttribute(new Float32Array(this.tint), 3))
    g.setAttribute('loose', new BufferAttribute(new Float32Array(this.loose), 2))
    g.computeVertexNormals()
    return g
  }
}

/** Always the same scatter, so nothing jumps when the layout changes. */
function dice(seed: number) {
  return () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647 }
}

const DOWN = new Vector3(0, -1, 0)
function pennants({ strings, corner, balloons }: Hang) {
  const heap = new Heap(), roll = dice(7)
  const rod = (a: Vector3, b: Vector3, r: number, colour: string, loose = [0, 0]) => {
    const u = new Vector3().subVectors(b, a).normalize(), side = new Vector3().crossVectors(u, Math.abs(u.y) > 0.9 ? new Vector3(1, 0, 0) : DOWN).normalize().multiplyScalar(r), up = new Vector3().crossVectors(u, side)
    const ring = [side, up, side.clone().negate(), up.clone().negate()]
    ring.forEach((s, k) => {
      const n = ring[(k + 1) % 4], [p, q, r2, s2] = [a.clone().add(s), b.clone().add(s), b.clone().add(n), a.clone().add(n)], [i, j] = loose
      heap.add([p, q, r2, p, r2, s2], colour, [0, i, 0, j, 0, j, 0, i, 0, j, 0, i])
    })
  }
  for (const s of [-1, 1]) {
    const joint = (h: number) => new Vector3(s * corner[0], h, corner[2]), top = corner[1] + 0.06
    rod(joint(0), joint(top), 0.021, '#8a6a34')
    for (let h = 0.3; h < top; h += 0.36) rod(joint(h), joint(h + 0.018), 0.026, '#5d4420')
    rod(joint(balloons[1] - 0.02), joint(balloons[1] + 0.02), 0.029, WHITE) // the balloons' strings, wound round it
  }
  strings.forEach(([from, to, sag], k) => {
    const a = new Vector3(...from), b = new Vector3(...to), length = a.distanceTo(b)
    const at = (t: number) => { const p = a.clone().lerp(b, t); p.y -= sag * 4 * t * (1 - t); return p }
    const swing = (t: number) => 4 * t * (1 - t)
    const steps = Math.round(length * 5)
    for (let i = 0; i < steps; i++) rod(at(i / steps), at((i + 1) / steps), 0.006, ROPE, [swing(i / steps), swing((i + 1) / steps)])
    const count = Math.floor(length / 0.215)
    for (let i = 0; i < count; i++) {
      const t = (i + 0.5) / count, half = 0.08 / length, l = at(t - half), r = at(t + half), tall = 0.21 + roll() * 0.025
      const tip = at(t).addScaledVector(DOWN, tall); tip.x += (roll() - 0.5) * 0.03
      const colour = COLOURS[(i + k) % 3], w = swing(t)
      // In three rows, so that it can curl
      const row = (v: number) => [l.clone().lerp(tip, v), r.clone().lerp(tip, v)]
      const [l1, r1] = row(0.4), [l2, r2] = row(0.72), c1 = 0.25, c2 = 0.6
      heap.add([l, l1, r, r, l1, r1], colour, [0, w, c1, w, 0, w, 0, w, c1, w, c1, w])
      heap.add([l1, l2, r1, r1, l2, r2], colour, [c1, w, c2, w, c1, w, c1, w, c2, w, c2, w])
      heap.add([l2, tip, r2], colour, [c2, w, 1, w, c2, w])
    }
  })
  return heap.done()
}

const FLOWER = new IcosahedronGeometry(1, 1)
/** Marigolds in loops along the counter's front edge, and white flowers with a leaf where they meet. */
function swags({ swag: { half, y, z } }: Hang) {
  const heap = new Heap(), roll = dice(3), loops = half > 0.8 ? 5 : 3, m = new Matrix4()
  const flower = (x: number, h: number, size: number, colour: string, deep = 0) => heap.shape(FLOWER, m.compose(new Vector3(x, h, z + deep), new Quaternion().setFromEuler(new Euler(roll() * 6, roll() * 6, roll() * 6)), new Vector3(size, size * 0.78, size)), colour)
  const wide = (half * 2) / loops
  for (let k = 0; k < loops; k++) {
    const n = Math.round(wide / 0.03)
    for (let i = 0; i < n; i++) { const t = (i + 0.5) / n; flower(-half + (k + t) * wide, y - 0.1 * 4 * t * (1 - t), 0.017 + roll() * 0.004, i % 6 === 3 ? '#ffb321' : SAFFRON, 0.004 * roll()) }
  }
  for (let k = 0; k <= loops; k++) {
    const x = -half + k * wide
    for (const s of [-1, 1]) heap.shape(FLOWER, m.compose(new Vector3(x + s * 0.028, y - 0.02, z), new Quaternion().setFromEuler(new Euler(0, 0, s * 0.7)), new Vector3(0.03, 0.011, 0.006)), LEAF)
    for (let j = 0; j < 3; j++) flower(x, y - j * 0.036, 0.024 - j * 0.004, j === 1 ? SAFFRON : WHITE, 0.012)
  }
  return heap.done()
}

const BALLOON = new LatheGeometry([[0, -1.24], [0.1, -1.24], [0.045, -1.15], [0.2, -1.04], [0.62, -0.72], [0.9, -0.28], [1, 0.12], [0.93, 0.5], [0.7, 0.82], [0.36, 1.01], [0, 1.06]].map(([x, y]) => new Vector2(x, y)), 20)
/** Where each one floats above the knot they are tied to, and its size and colour. */
const BUNCH: [Vec3, number, string][] = [
  [[0, 0.62, 0.05], 0.125, SAFFRON], [[-0.17, 0.45, 0.02], 0.115, WHITE], [[0.18, 0.44, -0.02], 0.12, GREEN], [[0.03, 0.33, 0.12], 0.105, WHITE], [[-0.05, 0.83, -0.05], 0.105, GREEN],
]
function Balloons({ at, turn, still, look }: { at: Vec3; turn: number; still: boolean; look: Look }) {
  const bunch = useRef<Group>(null)
  useFrame(({ clock }) => {
    if (still || !bunch.current) return
    const t = clock.elapsedTime
    bunch.current.children.forEach((one, i) => { one.rotation.z = (Math.sin(t * 0.9 + i * 1.3 + turn) * 0.05 + Math.sin(t * 0.37 + turn) * 0.05) * look.wind; one.rotation.x = Math.cos(t * 0.7 + i * 2.1) * 0.04 * look.wind })
  })
  return (
    <group position={at} ref={bunch}>
      {BUNCH.map(([[x, y, z], size, colour], i) => {
        const lean = new Vector3(x * turn, y - size * 1.2, z), long = lean.length()
        return (
          <group key={i}>
            <mesh geometry={BALLOON} position={[x * turn, y, z]} rotation={[0, i, -x * turn * 0.9]} scale={size} raycast={() => null}>
              <meshPhysicalMaterial color={colour} roughness={0.32} clearcoat={0.6} clearcoatRoughness={0.2} />
            </mesh>
            <mesh position={lean.clone().multiplyScalar(0.5)} quaternion={new Quaternion().setFromUnitVectors(new Vector3(0, 1, 0), lean.clone().normalize())} raycast={() => null}>
              <cylinderGeometry args={[0.0022, 0.0022, long, 4]} />
              <meshLambertMaterial color="#cfc6b2" />
            </mesh>
          </group>
        )
      })}
    </group>
  )
}

/** Coloured powder on the paving round the tea table: petals in rings. */
function drawRangoli() {
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = 1024
  const g = canvas.getContext('2d')!, roll = dice(11)
  g.translate(512, 512)
  const petals = (n: number, from: number, to: number, wide: number, colour: string, turn = 0) => {
    for (let i = 0; i < n; i++) {
      g.save(); g.rotate(((i + turn) / n) * Math.PI * 2); g.beginPath(); g.moveTo(0, from)
      g.bezierCurveTo(wide, from + (to - from) * 0.35, wide * 0.7, to - (to - from) * 0.2, 0, to); g.bezierCurveTo(-wide * 0.7, to - (to - from) * 0.2, -wide, from + (to - from) * 0.35, 0, from)
      g.fillStyle = colour; g.fill(); g.restore()
    }
  }
  const dots = (n: number, r: number, size: number, colour: string) => { for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2; g.beginPath(); g.arc(Math.cos(a) * r, Math.sin(a) * r, size, 0, 7); g.fillStyle = colour; g.fill() } }
  const ring = (r: number, w: number, colour: string) => { g.beginPath(); g.arc(0, 0, r, 0, 7); g.lineWidth = w; g.strokeStyle = colour; g.stroke() }
  petals(24, 372, 492, 46, GREEN); petals(24, 392, 466, 24, WHITE)
  ring(366, 9, WHITE)
  petals(16, 232, 356, 56, SAFFRON); petals(16, 256, 330, 26, '#ffc14d')
  dots(16, 330, 11, WHITE); dots(24, 478, 9, WHITE)
  ring(224, 9, WHITE); petals(12, 90, 214, 44, GREEN, 0.5); petals(12, 110, 190, 20, WHITE, 0.5)
  // Powder is never even: grains missing inside, and a few spilt outside
  g.globalCompositeOperation = 'destination-out'
  for (let i = 0; i < 16000; i++) { g.globalAlpha = roll() * 0.55; g.fillRect((roll() - 0.5) * 1024, (roll() - 0.5) * 1024, 1 + roll() * 4, 1 + roll() * 4) }
  g.globalCompositeOperation = 'destination-over'
  for (let i = 0; i < 900; i++) { const a = roll() * 7, r = 200 + roll() * 306; g.globalAlpha = 0.5 * roll(); g.fillStyle = COLOURS[i % 3]; g.fillRect(Math.cos(a) * r, Math.sin(a) * r, 3, 3) }
  const texture = new CanvasTexture(canvas)
  texture.colorSpace = SRGBColorSpace
  texture.anisotropy = 8
  return texture
}

function Rangoli({ z, r }: { z: number; r: number }) {
  const map = useMemo(drawRangoli, [])
  useEffect(() => () => map.dispose(), [map])
  return (
    // Under the characters' shadows, which lie at .006
    <mesh rotation-x={-Math.PI / 2} position={[0, 0.004, z]} raycast={() => null}>
      <planeGeometry args={[r * 2, r * 2]} />
      <meshLambertMaterial map={map} transparent opacity={0.9} depthWrite={false} polygonOffset polygonOffsetFactor={-2} polygonOffsetUnits={-2} />
    </mesh>
  )
}

const PETALS = 46
/** Marigold petals drifting down over the tapri. */
function Petals({ wind }: { wind: number }) {
  const mesh = useRef<InstancedMesh>(null)
  const own = useMemo(() => { const roll = dice(5); return Array.from({ length: PETALS }, () => [roll() * 9 - 4.5, roll() * 6.4 - 3.4, roll(), 0.26 + roll() * 0.16, roll() * 6.3]) }, [])
  const one = useMemo(() => new Object3D(), [])
  useEffect(() => { own.forEach((_, i) => mesh.current?.setColorAt(i, new Color(i % 4 === 0 ? WHITE : i % 4 === 2 ? '#ffb321' : SAFFRON))); if (mesh.current?.instanceColor) mesh.current.instanceColor.needsUpdate = true }, [own])
  useFrame(({ clock }) => {
    if (!mesh.current) return
    const t = clock.elapsedTime
    own.forEach(([x, z, start, speed, turn], i) => {
      const fall = (start + (t * speed) / 5.2) % 1
      one.position.set(x + Math.sin(t * 0.8 + turn) * 0.22 * wind, 5.2 * (1 - fall), z + Math.cos(t * 0.6 + turn) * 0.14)
      one.rotation.set(t * 1.7 + turn, t * 1.1 + turn, Math.sin(t + turn))
      one.scale.setScalar(Math.min(1, (1 - fall) * 14)) // gone just as it lands
      one.updateMatrix()
      mesh.current!.setMatrixAt(i, one.matrix)
    })
    mesh.current.instanceMatrix.needsUpdate = true
  })
  return (
    <instancedMesh ref={mesh} args={[undefined, undefined, PETALS]} frustumCulled={false} raycast={() => null}>
      <circleGeometry args={[0.021, 5]} />
      <meshLambertMaterial side={DoubleSide} />
    </instancedMesh>
  )
}

/** Cloth that blows: the `loose` attribute says how much, and `time` moves it. */
function cloth() {
  const wind = { time: { value: 0 }, wind: { value: 0 } }
  const material = new MeshLambertMaterial({ vertexColors: true, side: DoubleSide })
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, wind)
    shader.vertexShader = `attribute vec2 loose; uniform float time; uniform float wind;\n${shader.vertexShader}`.replace('#include <begin_vertex>', `#include <begin_vertex>
      float gust = 0.6 + 0.4 * sin(time * 0.5 + position.x * 0.4);
      transformed.z += wind * (loose.y * 0.07 * sin(time * 0.9 + position.x * 0.5) + loose.x * gust * 0.075 * sin(time * 3.1 + position.x * 4.0 + position.y * 5.0));
      transformed.x += wind * loose.x * gust * 0.03 * sin(time * 2.3 + position.x * 2.6);`)
  }
  return { material, wind }
}

export default function Festival({ mode, look, still }: { mode: Mode; look: Look; still: boolean }) {
  const place = HANG[mode], [x, y, z] = place.balloons
  const flags = useMemo(() => pennants(place), [place]), flowers = useMemo(() => swags(place), [place])
  const { material, wind } = useMemo(cloth, [])
  useEffect(() => () => { flags.dispose(); flowers.dispose() }, [flags, flowers])
  useEffect(() => () => material.dispose(), [material])
  useFrame(({ clock }) => { wind.wind.value = still ? 0 : look.wind; wind.time.value = clock.elapsedTime })
  return (
    <group>
      <mesh geometry={flags} material={material} raycast={() => null} />
      <mesh geometry={flowers} raycast={() => null}><meshLambertMaterial vertexColors /></mesh>
      {[-1, 1].map((s) => <Balloons key={s} at={[s * x, y, z]} turn={s} still={still} look={look} />)}
      {/* Rain would wash the powder away, and keep the petals down */}
      {!look.rain && <Rangoli {...place.rangoli} />}
      {!look.rain && !still && <Petals wind={look.wind} />}
    </group>
  )
}
