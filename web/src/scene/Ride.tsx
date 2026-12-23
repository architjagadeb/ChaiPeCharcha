import { createPortal, useFrame, useThree } from '@react-three/fiber'
import { useEffect, useMemo, useRef, useState } from 'react'
import { BackSide, Color, Fog, MathUtils, PerspectiveCamera, Scene, ShaderMaterial, Vector3, type Mesh } from 'three'
import { pace, STOPS, stopAt } from '../config/ride'
import { Cab, litBy } from './ride/Cab'
import { City } from './ride/City'
import { Snowfall } from './ride/Moving'
import { OldCities } from './ride/OldCities'
import { Slide } from './ride/Slide'
import { Tunnels } from './ride/Tunnel'
import { between, heightAt, PIECE, tunnelAfter, tunnelFrom, tunnelTo, way } from './ride/way'
export { fetchAhead, forget } from './ride/files'

/*
 * The auto ride. It has a scene of its own, drawn in the tapri's canvas in place of the street. The auto stands still at the
 * origin, facing -z, and the whole country slides past it. This file drives it and holds the camera and the sky; what is seen
 * is in ./ride.
 */
const EYE = new Vector3(0.29, 1.62, 0.02)
/** At a landmark the passenger leans in past the driver for a better look. */
const LEAN = new Vector3(0.1, 0.02, -0.52)
const TOP_SPEED = 21, PULL = 7, BRAKE = 6.5

const SKY_VERTEX = 'varying vec3 way; void main() { way = position; vec4 p = projectionMatrix * mat4(mat3(modelViewMatrix)) * vec4(position, 1.0); gl_Position = p.xyww; }'
const SKY_FRAGMENT = `varying vec3 way; uniform vec3 sky; uniform vec3 horizon; uniform vec3 glow; uniform vec3 sun; uniform float rain; uniform float time;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
void main() {
  vec3 w = normalize(way);
  vec3 c = mix(horizon, sky, smoothstep(0.0, 0.42, w.y));
  float near = max(0.0, dot(w, normalize(sun)));
  c = mix(c, glow, 0.75 * pow(near, 60.0) + 0.3 * pow(near, 7.0));
  c = mix(c, glow * 1.25, (1.0 - rain) * smoothstep(0.9985, 0.9991, near));
  if (rain > 0.0 && w.y > 0.0) {
    // Monsoon clouds, flat underneath and running in from the sea
    vec2 p = w.xz / (w.y + 0.16) * 1.1 + vec2(time * 0.018, 0.0);
    float d = 0.5 * noise(p) + 0.26 * noise(p * 2.2 + 5.0) + 0.14 * noise(p * 4.7 + 9.0) + 0.1 * noise(p * 9.6);
    float thick = smoothstep(0.3, 0.72, d);
    c = mix(c, mix(c * 1.35 + 0.02, c * 0.42, thick), rain * 0.85 * smoothstep(0.0, 0.16, w.y));
  }
  gl_FragColor = vec4(c, 1.0);
  #include <colorspace_fragment>
}`
const AIR = STOPS.map((s) => ({ sky: new Color(s.sky), horizon: new Color(s.horizon), glow: new Color(s.glow), sun: new Vector3(...s.sun), fog: s.fog, rain: s.city?.rain ? 1 : s.city?.wet ? 0.6 : 0 }))

/** The sky and the fog: they blend from one old city to the next, and change over inside a tunnel. */
function Air({ still }: { still: boolean }) {
  const dome = useRef<Mesh>(null)
  const uniforms = useMemo(() => ({ sky: { value: new Color() }, horizon: { value: new Color() }, glow: { value: new Color() }, sun: { value: new Vector3() }, rain: { value: 0 }, time: { value: 0 } }), [])
  useFrame(({ scene, clock }) => {
    const { a, b, t } = between(way.d + 25)
    const on = between(way.d).a
    const mix = tunnelAfter(on) ? 0 : MathUtils.smoothstep(t, 0.3, 0.85)
    const from = tunnelAfter(on) ? AIR[litBy(way.d)] : AIR[a], into = tunnelAfter(on) ? from : AIR[b]
    uniforms.sky.value.lerpColors(from.sky, into.sky, mix)
    uniforms.horizon.value.lerpColors(from.horizon, into.horizon, mix)
    uniforms.glow.value.lerpColors(from.glow, into.glow, mix)
    uniforms.sun.value.lerpVectors(from.sun, into.sun, mix)
    uniforms.rain.value = MathUtils.lerp(from.rain, into.rain, mix)
    if (!still) uniforms.time.value = clock.elapsedTime
    const fog = scene.fog as Fog
    fog.color.copy(uniforms.horizon.value)
    fog.near = MathUtils.lerp(from.fog[0], into.fog[0], mix)
    fog.far = MathUtils.lerp(from.fog[1], into.fog[1], mix)
  })
  return (
    <mesh ref={dome} name="sky" frustumCulled={false} renderOrder={-1}>
      <sphereGeometry args={[1, 32, 24]} />
      <primitive object={useMemo(() => new ShaderMaterial({ vertexShader: SKY_VERTEX, fragmentShader: SKY_FRAGMENT, side: BackSide, depthWrite: false, toneMapped: false, fog: false, uniforms }), [uniforms])} attach="material" />
    </mesh>
  )
}

interface Props {
  to: number
  skips: number
  still: boolean
  onShown: () => void
  onArrived: (stop: number) => void
}

/** A city can be driven into once it is loaded, or once it is known that it will not load. */
const canEnter = (i: number) => !STOPS[i].city || way.ready.has(i) || way.failed.has(i)

function Drive({ to, skips, still, onShown, onArrived }: Props) {
  useEffect(() => () => { pace.now = 0 }, [])
  const camera = useThree((s) => s.camera) as PerspectiveCamera
  const size = useThree((s) => s.size)
  const wide = useRef(56)
  useEffect(() => {
    camera.aspect = size.width / size.height
    wide.current = MathUtils.clamp(MathUtils.mapLinear(camera.aspect, 0.46, 1.6, 74, 56), 56, 74)
  }, [camera, size])

  // The page on top takes the pointer, so it is followed from the window
  const look = useRef({ x: 0, y: 0 })
  useEffect(() => {
    const follow = (e: PointerEvent) => { look.current = { x: (e.clientX / window.innerWidth) * 2 - 1, y: (e.clientY / window.innerHeight) * 2 - 1 } }
    window.addEventListener('pointermove', follow)
    return () => window.removeEventListener('pointermove', follow)
  }, [])

  // Two cities at most are in memory: on the way the one left behind and the one ahead, at a halt this one and the next
  const [halted, setHalted] = useState(-1)
  const cities = (halted === to ? [to, to + 1] : [to - 1, to]).filter((i) => STOPS[i]?.city)

  const run = useRef({ to: -1, skips, told: -1, drawn: 0, yaw: 0, pitch: 0, jump: false })
  useMemo(() => Object.assign(way, { d: stopAt(0) - 58, speed: 0, waiting: false, waited: 0, focus: 0 }), [])
  useFrame((_, rawDelta) => {
    const r = run.current, delta = Math.min(rawDelta, 0.05)
    if (to !== r.to) {
      if (to < r.to) { way.d = stopAt(to) - 58; way.speed = 0 } // starting over
      r.to = to
      r.told = -1
    }
    const goal = stopAt(to)
    if (still || skips !== r.skips) { r.skips = skips; r.jump = true }
    // Too early for the next city: go on through its tunnel, which has no end until it is there
    const hold = tunnelAfter(to - 1) ? tunnelTo(to - 1) - 1.5 * PIECE : goal
    const wait = !canEnter(to)
    if (r.jump && way.d < (wait ? hold : goal)) { way.d = wait ? hold : goal; way.speed = 0 }
    if (!wait || way.d >= goal) r.jump = false
    const left = goal - way.d
    way.speed = left < 0.02 ? 0 : Math.max(0.25, Math.min(TOP_SPEED, way.speed + PULL * delta, Math.sqrt(2 * BRAKE * left)))
    const waiting = wait && to > 0 && way.d >= hold - 0.01
    if (waiting) way.waited += way.speed * delta
    else {
      // The city is there: its light appears at the far end, not right ahead
      if (way.waiting) { way.d = Math.max(tunnelFrom(to - 1) + 6, way.d - 2 * PIECE); way.waited = 0 }
      if (!(wait && to === 0)) way.d = Math.min(wait ? hold : goal, way.d + way.speed * delta)
    }
    way.waiting = waiting
    pace.now = way.speed / TOP_SPEED
    if (way.d >= goal - 0.02 && r.told !== to) { r.told = to; setHalted(to); onArrived(to) }
    way.height = heightAt(way.d)
    const lost = way.failed.has(to)
    way.pitch = lost ? 0 : Math.atan2(heightAt(way.d + 1.2) - heightAt(way.d - 0.6), 1.8)
    way.focus = still ? 0 : MathUtils.damp(way.focus, r.told === to && !lost ? 1 : 0, r.told === to ? 0.9 : 2.2, delta)
  }, -1)

  useFrame(({ gl, scene, clock }, rawDelta) => {
    const r = run.current, delta = Math.min(rawDelta, 0.05), t = clock.elapsedTime
    const view = STOPS[to].city?.view ?? { yaw: 0.045, pitch: 0.015, fov: wide.current }
    r.yaw = MathUtils.damp(r.yaw, still ? 0 : -look.current.x * 0.22, 3, delta)
    r.pitch = MathUtils.damp(r.pitch, still ? 0 : -look.current.y * 0.06, 3, delta)
    const f = MathUtils.smoothstep(way.focus, 0, 1), fast = still ? 0 : way.speed / TOP_SPEED
    const bounce = 0.45 * 0.011 * fast * (Math.sin(t * 9.3) + 0.6 * Math.sin(t * 14.9))
const lean = STOPS[to].city ? f : 0, x = EYE.x + LEAN.x * lean, y = EYE.y + LEAN.y * lean + bounce, z = EYE.z + LEAN.z * lean
    camera.position.set(x, y * Math.cos(way.pitch) - z * Math.sin(way.pitch), z * Math.cos(way.pitch) + y * Math.sin(way.pitch))
    camera.rotation.set(way.pitch + MathUtils.lerp(0.015, view.pitch, f) + r.pitch, MathUtils.lerp(0.045, view.yaw, f) + r.yaw, 0, 'YXZ')
    // A narrow window keeps more of its width
    const fov = MathUtils.lerp(wide.current, Math.min(wide.current, view.fov * (wide.current / 56)), f)
    if (Math.abs(camera.fov - fov) > 0.001 || r.drawn === 0) { camera.fov = fov; camera.updateProjectionMatrix() }
    gl.render(scene, camera)
    if (r.drawn < 3 && canEnter(0) && ++r.drawn === 3) onShown()
  }, 1) // a number above 0 takes the drawing over from the street

  const fare = () => (to === STOPS.length - 1 && halted === to ? '15L' : String(Math.round(30 + way.d * 1.7)))
  return (
    <>
      <Air still={still} />
      <Cab still={still} fare={fare} />
      {!still && <Snowfall />}
      <OldCities still={still} />
      <Slide>
        <Tunnels />
        {cities.map((i) => <City key={i} i={i} still={still} />)}
      </Slide>
    </>
  )
}

export default function Ride(props: Props) {
  const [holder, camera] = useMemo(() => {
    const scene = new Scene()
    scene.fog = new Fog('#ffffff', 30, 160)
    return [scene, new PerspectiveCamera(60, 1, 0.05, 900)] as const
  }, [])
  return createPortal(<Drive {...props} />, holder, { camera })
}
