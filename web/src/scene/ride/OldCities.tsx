import { useFrame } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import {
  BufferAttribute, BufferGeometry, CanvasTexture, Color, DoubleSide, Fog, Group, InstancedMesh, MathUtils, Matrix4, Mesh, MeshBasicMaterial,
  PlaneGeometry, Points, PointsMaterial, RepeatWrapping, SRGBColorSpace, Vector3, type Object3D,
} from 'three'
import { STOPS, stopAt } from '../../config/ride'
import { useOldFile } from './files'
import { Slide } from './Slide'
import { baseOf, between, tunnelAfter, way } from './way'

/*
 * The cities not rebuilt yet, all from one file, ride.glb. Goes away when the last of them has a street of its own.
 */
const SHORE = stopAt(6) + 26 // where the road, and the country, ends

type Place = [model: string, x: number, d: number, yaw?: number, size?: number]
/** Turned to face the road, and a little towards whoever is coming. */
const facing = (x: number) => (x > 0 ? -1.2 : 1.2)

/** What stands round each stop, d measured from where the auto halts. */
function places(): Place[][] {
  let seed = 11
  const random = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647 }
  const row = (models: string[], x: number, from: number, to: number, step: number, turn: boolean, size = 1): Place[] => {
    const out: Place[] = []
    for (let d = from; d < to; d += step * (0.85 + random() * 0.3)) {
      out.push([models[Math.floor(random() * models.length)], x + (random() - 0.5) * 1.4, d, turn ? facing(x) : random() * 6, size * (0.9 + random() * 0.25)])
    }
    return out
  }
  return [
    [ // Srinagar: the lake on the left, the town on the right
      ['shikara', -10.5, 20, 0.5], ['shikara', -17, 38, -0.7], ['shikara', -25, 15, 1.3], ['houseboat', -36, 58, 0.5], ['houseboat', -50, 40, 0.35], ['houseboat', -34, 92, 0.2],
      ...row(['chalet'], 13, -50, 100, 17, true), ...row(['pine'], 7.5, -56, 105, 9, false, 0.8), ...row(['pine', 'pine', 'chalet'], 24, -40, 108, 10, false, 1.3),
    ],
    [], // Delhi has a street of its own
    [ // Lucknow
      ['rumi', 0, 78], ['cow', -4.6, 17, 0.9], ['taxi', 1.9, 27],
      ...row(['haveli', 'haveli', 'shop_a'], -10.5, -52, 58, 10, true), ...row(['haveli', 'shop_a', 'shop_b'], 11, -52, 58, 10, true), ...row(['tree', 'haveli'], -14, 90, 112, 11, true), ...row(['tree', 'haveli'], 14, 90, 112, 11, true),
    ],
    [ // Kolkata: over the river
      ['howrah', 0, 82], ['taxi', 1.8, 14], ['taxi', 1.8, 44], ['bus', 1.9, 62], ['taxi', 1.8, 92], ['shikara', -22, 66, 1.4, 1.5], ['shikara', 26, 84, -1.2, 1.5],
      ...row(['shop_b', 'shop_a', 'haveli'], -10.5, -52, 20, 9, true), ...row(['shop_b', 'shop_a'], 11, -52, 20, 9, true), ...row(['palm', 'tree'], -17, -20, 26, 7, false), ...row(['palm', 'tree'], 17, -20, 26, 7, false),
    ],
    [ // Mumbai: the sea on the left, the local and the flats on the right
      ['gateway', -21, 92, 0.2, 1.1], ['taxi', 1.8, 23], ['taxi', 1.8, 64],
      ...row(['tetra'], -7.4, -36, 104, 8.6, false).map(([m, , d], i) => [m, -7.6, d, i % 2 ? 0 : 3.14] as Place), ...row(['lamp'], -4.7, -34, 104, 26, false).map(([m, , d]) => [m, -4.7, d, 3.14] as Place),
      ...row(['palm'], 6.4, -34, 104, 15, false), ...row(['flats', 'flats', 'shop_b'], 21, -34, 106, 13, true), ...row(['flats', 'tower'], -72, 90, 150, 14, true, 1.3), ...row(['flats', 'tower'], -52, 124, 150, 12, true, 1.3),
    ],
    [ // Bengaluru: nothing moves in the other lane
      ['vidhana', 30, 84, -0.35, 0.9],
      ...Array.from({ length: 15 }, (_, i) => [['carblue', 'carwhite', 'taxi', 'carwhite', 'bus', 'carblue'][i % 6], 1.8, -40 + i * 8.6 + (i % 6 === 4 ? 1.5 : 0)] as Place),
      ...row(['gulmohar', 'tree'], -8.5, -50, 106, 11, false), ...row(['gulmohar', 'tree'], 8.8, -50, 14, 11, false), ...row(['tower', 'tower', 'flats'], -24, -46, 108, 15, true), ...row(['tower', 'flats'], 25, -50, 14, 15, true),
    ],
    [ // Kanyakumari
      ['kanya', 2, 126, 0, 1.25], ['cow', 5.6, 13, 2.2],
      ...row(['palm'], -7, -52, 22, 7, false), ...row(['palm'], 7.5, -52, 22, 7, false), ...row(['hut', 'hut', 'palm'], -13, -50, 14, 10, true), ...row(['hut', 'palm'], 14, -50, 14, 10, true),
    ],
  ]
}

function picture(width: number, height: number, draw: (g: CanvasRenderingContext2D) => void) {
  const canvas = document.createElement('canvas')
  canvas.width = width
  canvas.height = height
  draw(canvas.getContext('2d')!)
  const texture = new CanvasTexture(canvas)
  texture.colorSpace = SRGBColorSpace
  texture.anisotropy = 8
  return texture
}
const asphalt = () => picture(256, 512, (g) => {
  g.fillStyle = '#5b5a5c'
  g.fillRect(0, 0, 256, 512)
  for (let i = 0; i < 5000; i++) { g.fillStyle = i % 2 ? '#ffffff0e' : '#00000014'; g.fillRect(Math.random() * 256, Math.random() * 512, 1.5, 2.5) }
  g.fillStyle = '#0000001f'
  for (const x of [40, 88, 150, 198]) g.fillRect(x, 0, 18, 512)
  g.fillStyle = '#e9e4d6'
  g.fillRect(124, 60, 8, 250)
  g.fillRect(8, 0, 5, 512)
  g.fillRect(243, 0, 5, 512)
})
const ripples = () => picture(256, 256, (g) => {
  g.fillStyle = '#c4c4c4'
  g.fillRect(0, 0, 256, 256)
  for (let i = 0; i < 260; i++) {
    const y = (i * 67) % 256, w = 14 + ((i * 31) % 50)
    g.fillStyle = i % 3 ? '#ffffff55' : '#8a8a8a55'
    g.fillRect((i * 151) % 256, y, w, 2)
  }
})
const flake = () => picture(32, 32, (g) => {
  const soft = g.createRadialGradient(16, 16, 0, 16, 16, 16)
  soft.addColorStop(0, '#ffffff')
  soft.addColorStop(1, '#ffffff00')
  g.fillStyle = soft
  g.fillRect(0, 0, 32, 32)
})
const HINDI = '"Kohinoor Devanagari", "Noto Sans Devanagari", "Nirmala UI", sans-serif'
const NAMES = ['श्रीनगर', 'दिल्ली', 'लखनऊ', 'कोलकाता', 'मुंबई', 'बेंगलुरु', 'कन्याकुमारी']

/** Builds the old cities once. */
function build(file: Object3D) {
  const made: { dispose(): void }[] = []
  const keep = <T extends { dispose(): void }>(thing: T) => { made.push(thing); return thing }
  const source = (name: string) => file.getObjectByName(name) as Mesh
  file.traverse((o) => {
    const g = (o as Mesh).geometry
    if (!g) return
    keep(g)
    // The file stores 8-bit sRGB; vertex colours are taken as linear
    if (g.userData.linear) return
    const stored = g.getAttribute('color'), linear = new Float32Array(stored.count * 3), c = new Color()
    for (let i = 0; i < stored.count; i++) c.setRGB(stored.getX(i), stored.getY(i), stored.getZ(i), SRGBColorSpace).toArray(linear, i * 3)
    g.setAttribute('color', new BufferAttribute(linear, 3))
    g.userData.linear = true
  })
  const basic = (o: ConstructorParameters<typeof MeshBasicMaterial>[0]) => keep(new MeshBasicMaterial({ toneMapped: false, ...o }))
  const outside = basic({ vertexColors: true, side: DoubleSide })
  const far = basic({ vertexColors: true, side: DoubleSide, fog: false })

  const near = new Group(), land = new Group()

  // Scenery, one set of copies per model and stop, so whole stops can be left out while they are far away
  const sets: { mesh: InstancedMesh; from: number; to: number }[] = []
  const move = new Matrix4(), turn = new Matrix4()
  places().forEach((all, i) => {
    if (STOPS[i].city) return
    // Nothing may stand in the way of a tunnel
    const list = all.filter(([, x, d]) => !(tunnelAfter(i) && d > 44 && Math.abs(x) < 8))
    const byModel = new Map<string, Place[]>()
    for (const p of list) byModel.set(p[0], [...(byModel.get(p[0]) ?? []), p])
    byModel.set('milestone', [['milestone', -4.7, -7, 0.25, 1.5]])
    for (const [name, all] of byModel) {
      const from = source(name)
      from.updateMatrix()
      const mesh = keep(new InstancedMesh(from.geometry, outside, all.length))
      all.forEach(([, x, d, yaw = 0, size = 1], k) => {
        move.makeTranslation(x, 0, -(stopAt(i) + d)).multiply(turn.makeRotationY(yaw)).scale(new Vector3(size, size, size)).multiply(from.matrix)
        mesh.setMatrixAt(k, move)
      })
      mesh.frustumCulled = false
      land.add(mesh)
      const reach = name === 'howrah' ? 60 : 30
      sets.push({ mesh, from: stopAt(i) + Math.min(...all.map((p) => p[2])) - reach, to: stopAt(i) + Math.max(...all.map((p) => p[2])) + reach })
    }
    const map = keep(picture(256, 256, (g) => {
      g.fillStyle = '#f2efe4'
      g.fillRect(0, 0, 256, 256)
      g.fillStyle = '#1d1a16'
      g.textAlign = 'center'
      g.font = `700 64px ${HINDI}`
      g.fillText(NAMES[i], 128, 112, 236)
      g.font = '700 58px system-ui, sans-serif'
      g.fillText('0 km', 128, 200)
    }))
    const face = new Mesh(keep(new PlaneGeometry(0.9, 0.9)), basic({ map }))
    face.position.set(-4.7 + 0.21 * Math.sin(0.25), 0.62, -(stopAt(i) - 7) + 0.21 * Math.cos(0.25))
    face.rotation.y = 0.25
    land.add(face)
  })

  // Ground, coloured along the way, up to the beach
  const start = -120, steps = 160
  const at = new Float32Array((steps + 1) * 6), colours = new Float32Array((steps + 1) * 6), index: number[] = []
  const c = new Color(), next = new Color()
  for (let i = 0; i <= steps; i++) {
    const d = start + ((SHORE + 14 - start) * i) / steps
    const { a, b, t } = between(d - 55)
    c.set(STOPS[a].ground).lerp(next.set(STOPS[b].ground), MathUtils.smoothstep(t, 0.4, 0.62))
    for (const s of [0, 1]) { at.set([s ? 260 : -260, 0, -d], i * 6 + s * 3); c.toArray(colours, i * 6 + s * 3) }
    if (i < steps) index.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2)
  }
  const strip = keep(new BufferGeometry())
  strip.setAttribute('position', new BufferAttribute(at, 3))
  strip.setAttribute('color', new BufferAttribute(colours, 3))
  strip.setIndex(index)
  land.add(new Mesh(strip, basic({ vertexColors: true })))

  const flat = (width: number, from: number, to: number, x: number, y: number, material: MeshBasicMaterial, tile: number) => {
    const g = keep(new PlaneGeometry(width, to - from).rotateX(-Math.PI / 2))
    const uv = g.getAttribute('uv')
    for (let i = 0; i < uv.count; i++) uv.setXY(i, tile ? (uv.getX(i) * width) / tile : uv.getX(i), (uv.getY(i) * (to - from)) / (tile || 9))
    const mesh = new Mesh(g, material)
    mesh.position.set(x, y, -(from + to) / 2)
    land.add(mesh)
  }
  const tarmac = keep(asphalt())
  tarmac.wrapS = tarmac.wrapT = RepeatWrapping
  const road = basic({ map: tarmac })
  flat(7, start, SHORE, 0, 0.16, road, 0)
  const pavement = basic({ color: '#a79f92' })
  for (const s of [-1, 1]) flat(1.6, stopAt(1) - 60, SHORE, s * 4.4, 0.13, pavement, 1)
  const waves = keep(ripples())
  waves.wrapS = waves.wrapT = RepeatWrapping
  const sea = (color: string) => basic({ color, map: waves })
  const river = stopAt(3)
  flat(250, stopAt(0) - 130, stopAt(0) + 100, -132, 0.08, sea('#86abc4'), 26)
  flat(520, river + 34, river + 132, 0, 0.08, sea('#8c8d78'), 26)
  flat(250, stopAt(4) - 34, stopAt(4) + 116, -133.5, 0.08, sea('#7f90a8'), 26)
  flat(700, SHORE + 8, SHORE + 420, 0, 0.09, sea('#b08a96'), 26)

  // Mountains stay on the horizon and sink behind it on the way south
  const hills = new Group()
  for (const [x, z, size, yaw] of [[-60, -300, 2.3, 0.1], [130, -330, 2.6, -0.25], [-250, -290, 2.4, 0.5]]) {
    const ridge = new Mesh(source('peak').geometry, far)
    source('peak').updateMatrix()
    ridge.matrixAutoUpdate = false
    ridge.matrix.makeTranslation(x, 0, z).multiply(turn.makeRotationY(yaw)).scale(new Vector3(size, size, size)).multiply(source('peak').matrix)
    hills.add(ridge)
  }
  near.add(hills)

  const train = new Mesh(source('train').geometry, outside)
  source('train').updateMatrix()
  train.matrixAutoUpdate = false
  train.frustumCulled = false
  land.add(train)

  const flakes = new Points(keep(new BufferGeometry()), keep(new PointsMaterial({ color: '#ffffff', size: 0.1, map: keep(flake()), transparent: true, depthWrite: false, toneMapped: false })))
  flakes.geometry.setAttribute('position', new BufferAttribute(Float32Array.from({ length: 420 * 3 }, () => Math.random()), 3))
  flakes.frustumCulled = false
  near.add(flakes)

  return { near, land, sets, outside, far, hills, waves, train, trainRest: source('train').matrix.clone(), flakes, dispose: () => made.forEach((m) => m.dispose()) }
}

const LIGHT = STOPS.map((s) => new Color(s.light))

export function OldCities({ still }: { still: boolean }) {
  const file = useOldFile()
  const world = useMemo(() => build(file.scene), [file])
  useEffect(() => () => world.dispose(), [world])
  const holder = useRef<Group>(null)
  useFrame(({ clock, scene }, rawDelta) => {
    const delta = Math.min(rawDelta, 0.05), t = clock.elapsedTime, { land, sets, outside, far, hills, waves, train, trainRest, flakes } = world
    const { a, b, t: k } = between(way.d + 25)
    // Not to be seen from inside a new city, only through the far end of its tunnel
    const here = way.d < stopAt(0) + 70 ? 0 : way.d > stopAt(1) + 75 ? 2 : -1
    holder.current!.visible = here >= 0
    if (here < 0) return
    // A hand's breadth under the tunnel floors, so that the old road does not show through them
    land.position.y = baseOf(here) - 0.2
    outside.color.lerpColors(LIGHT[a], LIGHT[b], MathUtils.smoothstep(k, 0.3, 0.85))
    const fog = scene.fog as Fog
    for (const s of sets) s.mesh.visible = s.to > way.d && s.from < way.d + fog.far
    const north = 1 - MathUtils.smoothstep(way.d, stopAt(0) + 25, stopAt(0) + 105)
    hills.visible = north > 0
    hills.position.y = -80 * (1 - north)
    far.color.copy(fog.color).lerp(outside.color, 0.8)
    if (!still) waves.offset.set(Math.sin(t * 0.25) * 0.05, t * 0.022)
    const trainAt = stopAt(4) - 70 + ((still ? 130 : t * 15) % 240)
    train.visible = Math.abs(way.d - stopAt(4)) < 200
    train.matrix.makeTranslation(10.5, 0, -trainAt).multiply(trainRest)

    flakes.visible = way.d < stopAt(0) + 54 && !still
    if (!flakes.visible) return
    ;(flakes.material as PointsMaterial).opacity = 0.9 * north
    const p = flakes.geometry.getAttribute('position') as BufferAttribute
    for (let i = 0; i < p.count; i++) {
      let x = p.getX(i), y = p.getY(i) - delta * (0.9 + (i % 7) * 0.08), z = p.getZ(i) + way.speed * delta
      if (y < 0 || y > 9 || z > 0 || z < -26 || Math.abs(x) > 16) {
        const recycled = y > 9 || z < -26 || Math.abs(x) > 16 || i % 2
        x = (Math.random() - 0.5) * 32; y = recycled ? Math.random() * 9 : 9; z = -2.3 - Math.random() * 23.7
      }
      // None inside the auto
      if (z > -4) z = -26
      p.setXYZ(i, x + Math.sin(t + i) * delta * 0.3, y, z)
    }
    p.needsUpdate = true
  })
  return (
    <group ref={holder}>
      <primitive object={world.near} />
      <Slide><primitive object={world.land} /></Slide>
    </group>
  )
}
