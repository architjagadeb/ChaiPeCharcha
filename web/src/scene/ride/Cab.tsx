import { useFrame } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import { CanvasTexture, Color, DoubleSide, Group, MathUtils, Mesh, MeshBasicMaterial, SRGBColorSpace } from 'three'
import { GAP, STOPS, stopAt } from '../../config/ride'
import { LIGHTS, useCabMaps, useShape } from './files'
import { inside, tunnelAfter, tunnelFrom, tunnelTo, way } from './way'

const PLAIN = new Color('#ffffff'), LAMP = new Color('#ffcf96')
/** The stop whose light falls into the auto at d. It changes half way down a tunnel, where it is dark. */
export function litBy(d: number) {
  const i = MathUtils.clamp(Math.floor((d - stopAt(0)) / GAP), 0, STOPS.length - 1)
  if (i === STOPS.length - 1) return i
  return d > (tunnelAfter(i) ? (tunnelFrom(i) + tunnelTo(i)) / 2 : stopAt(i) + GAP / 2) ? i + 1 : i
}

/** The auto round the passenger: cab, handlebar, driver, the lemon and chillies, and a meter that runs. */
export function Cab({ still, fare }: { still: boolean; fare: () => string }) {
  const maps = useCabMaps(), file = useShape('auto')
  const { auto, bars, driver, charm, material, meter, screen } = useMemo(() => {
    const auto = new Group(), material = new MeshBasicMaterial({ map: maps[0], side: DoubleSide, toneMapped: false, fog: false })
    const part = (name: string, x = 0, y = 0, z = 0) => {
      const source = file.getObjectByName(name) as Mesh, mesh = new Mesh(source.geometry, material), holder = new Group()
      mesh.position.copy(source.position)
      mesh.scale.copy(source.scale)
      mesh.frustumCulled = false
      holder.position.set(x, y, z)
      holder.add(mesh)
      auto.add(holder)
      return holder
    }
    part('cab')
    const screen = document.createElement('canvas')
    screen.width = 128
    screen.height = 56
    const meter = new CanvasTexture(screen)
    meter.colorSpace = SRGBColorSpace
    return { auto, material, meter, screen, bars: part('bars', -0.2, 1.12, -1.62), driver: part('driver'), charm: part('charm', 0.53, 2.2, -1.66) }
  }, [file, maps])
  useEffect(() => () => { material.dispose(); meter.dispose() }, [material, meter])

  // Every light's picture goes to the graphics card at the start, one a frame, so that none is sent half way down a tunnel
  const unsent = useRef<typeof maps>([])
  useEffect(() => { unsent.current = [...maps] }, [maps])
  const r = useRef({ last: '', before: 0, swing: 0, push: 0 })
  useFrame(({ clock, gl }, rawDelta) => {
    const next = unsent.current.shift()
    if (next) gl.initTexture(next)
    const s = r.current, delta = Math.min(rawDelta, 0.05), t = clock.elapsedTime
    const push = still ? 0 : (way.speed - s.before) / Math.max(delta, 0.001), fast = still ? 0 : way.speed / 21, idle = still ? 0 : 1
    s.before = way.speed
    s.push = MathUtils.damp(s.push, -push * 0.0018, 5, delta)
    // A three-wheeler shakes when it stands and bounces when it goes
    auto.position.y = 0.0016 * Math.sin(t * 74) * idle + 0.011 * fast * (Math.sin(t * 9.3) + 0.6 * Math.sin(t * 14.9))
    auto.rotation.set(way.pitch + s.push, 0, 0.0065 * fast * Math.sin(t * 5.7))
    bars.rotation.y = 0.05 * fast * Math.sin(t * 1.9)
    driver.rotation.z = 0.012 * fast * Math.sin(t * 4.6) + 0.004 * idle * Math.sin(t * 1.4)
    s.swing = MathUtils.damp(s.swing, push * 0.045, 4, delta)
    charm.rotation.set(-s.swing - way.pitch + 0.06 * fast * Math.sin(t * 6.1), 0, 0.03 * idle * Math.sin(t * 2.3) + 0.12 * fast * Math.sin(t * 4.3))

    // The lamps of a tunnel pass over, one pair every six metres
    const map = maps[LIGHTS.indexOf(STOPS[litBy(way.d)].city?.light ?? 'day')]
    if (material.map !== map) material.map = map
    const dark = inside(way.d), pulse = 0.5 + 0.5 * Math.cos(((way.d + way.waited - stopAt(0)) * Math.PI) / 3)
    material.color.lerpColors(PLAIN, LAMP, dark).multiplyScalar(1 - dark * (0.62 - 0.34 * pulse * pulse))

    const text = fare()
    if (text === s.last) return
    s.last = text
    const g = screen.getContext('2d')!
    g.fillStyle = '#07130a'
    g.fillRect(0, 0, 128, 56)
    g.fillStyle = '#ff5a36'
    g.font = '700 38px ui-monospace, Menlo, monospace'
    g.textAlign = 'right'
    g.fillText(text, 120, 42, 112)
    meter.needsUpdate = true
  })
  return (
    <primitive object={auto}>
      <mesh position={[0.13, 1.235, -1.5865]}><planeGeometry args={[0.13, 0.057]} /><meshBasicMaterial map={meter} toneMapped={false} fog={false} /></mesh>
    </primitive>
  )
}
