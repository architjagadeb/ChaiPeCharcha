import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { lazy, Suspense, useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { MathUtils, PerspectiveCamera, Vector3 } from 'three'
import { CHARACTERS } from '../config/characters'
import { MODELS } from '../config/models'
import { USE_AKHILESH_MODEL, USE_GADKARI_MODEL, USE_MAMATA_MODEL, USE_MODI_MODEL, USE_NIRMALA_MODEL, USE_RAHUL_MODEL, USE_RAVI_MODEL } from '../config/flags'
import { fovFor, LAYOUTS, modeFor, type Mode } from '../config/layout'
import { Character } from './Character'
import { FESTIVAL } from '../config/festivals'
import { LOOKS, type Look, type SceneId } from '../config/scenes'
import { Landscape } from './Landscape'
import { Dog } from './Dog'
import { Newspaper } from './Newspaper'
import { startLoading, useLate, useLoading } from './loading'
import { ModelBoundary } from './ModelBoundary'
import { SteamAmount } from './Steam'
import { StreetTaps } from './StreetTaps'
import { useStallMap, useStreetFiles, useTarp } from './streetFiles'
import { Tapri } from './Tapri'
import type { RideState } from '../ui/useRide'

// Fetched when someone gets into the auto
const Ride = lazy(() => import('./Ride'))
// Fetched on a festival only
const Festival = lazy(() => import('./Festival'))

/** Pixels to slide the view up on upright phones, so the video under the group does not cover the front two faces. */
function liftFor(mode: Mode, height: number, videoOn: boolean) {
  const videoTop = height - 322
  return mode === 'portrait' && videoOn ? Math.max(0, height * 0.66 - videoTop) : 0
}

interface View { target: Vector3; zoom: number }
/** Where the camera looks while the vegetable seller argues, and how much of the usual view is left: beside the slate, or above it on a phone. */
const SELLER_VIEW: Record<Mode, View> = {
  desktop: { target: new Vector3(-4.75, 1.2, -5.2), zoom: 0.5 },
  portrait: { target: new Vector3(-6.1, -0.35, -5.2), zoom: 0.55 },
}
/** The same while the auto's driver wakes up. Only an upright phone has to turn to see him. */
const AUTO_VIEW: Partial<Record<Mode, View>> = { portrait: { target: new Vector3(4.6, 0.6, -3.55), zoom: 0.68 } }

function CameraRig({ mode, reducedMotion, videoOn, view }: { mode: Mode; reducedMotion: boolean; videoOn: boolean; /** What to turn to, if anything. */ view: View | undefined }) {
  const camera = useThree((s) => s.camera) as PerspectiveCamera
  const aspect = useThree((s) => s.size.width / s.size.height)
  const target = useMemo(() => new Vector3(...LAYOUTS[mode].target), [mode])

  useLayoutEffect(() => {
    camera.position.set(...LAYOUTS[mode].camera)
    camera.fov = fovFor(aspect)
    camera.lookAt(target)
    camera.updateProjectionMatrix()
  }, [camera, mode, aspect, target])

  const lift = useRef(0), near = useRef(0), last = useRef(SELLER_VIEW[mode]), aim = useMemo(() => new Vector3(), [])
  useFrame(({ pointer, size }, delta) => {
    const want = liftFor(mode, size.height, videoOn)
    if (want || lift.current) {
      lift.current = reducedMotion || Math.abs(want - lift.current) < 0.5 ? want : MathUtils.damp(lift.current, want, 5, delta)
      if (lift.current) camera.setViewOffset(size.width, size.height, 0, lift.current, size.width, size.height)
      else camera.clearViewOffset()
    }
    // The camera only turns and zooms: the street is painted for this one spot
    const was = near.current, goal = view ? 1 : 0
    if (view) last.current = view // kept for the way back
    near.current = reducedMotion || Math.abs(goal - was) < 0.001 ? goal : MathUtils.damp(was, goal, 3.2, delta)
    if (near.current !== was) { camera.fov = fovFor(aspect) * MathUtils.lerp(1, last.current.zoom, near.current); camera.updateProjectionMatrix() }
    aim.lerpVectors(target, last.current.target, near.current)
    if (reducedMotion) return camera.lookAt(aim)
    const [x, y] = LAYOUTS[mode].camera
    camera.position.x = MathUtils.damp(camera.position.x, x + pointer.x * 0.16, 2.5, delta)
    camera.position.y = MathUtils.damp(camera.position.y, y + pointer.y * 0.08, 2.5, delta)
    camera.lookAt(aim)
  })
  return null
}

/** Loads a look's pictures without showing them, then says so. */
function Fetch({ mode, look, onLoaded }: { mode: Mode; look: Look; onLoaded: () => void }) {
  useStreetFiles(mode, look)
  useStallMap(mode, look)
  useTarp(mode, look)
  useEffect(onLoaded, [onLoaded])
  return null
}

/** Lays a still of the current view over the canvas and fades it out, so the next look appears gradually. */
function fadeFrom(canvas: HTMLCanvasElement) {
  const still = document.createElement('canvas')
  still.width = canvas.width
  still.height = canvas.height
  still.getContext('2d')?.drawImage(canvas, 0, 0)
  still.className = 'scene-fade'
  canvas.after(still)
  // Two frames, so the new look is drawn before the still starts to go
  requestAnimationFrame(() => requestAnimationFrame(() => {
    still.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 900, easing: 'ease-in-out', fill: 'forwards' }).finished.finally(() => still.remove())
  }))
}

/** The look on show. It follows `wanted` once that look has loaded, and stays as it is if it cannot load. */
function useLook(wanted: SceneId, mode: Mode, reducedMotion: boolean, onScene: (scene: SceneId) => void) {
  const get = useThree((s) => s.get)
  const [shown, setShown] = useState(wanted)
  const onLoaded = useCallback(() => {
    const { gl, scene, camera } = get()
    if (!reducedMotion) {
      gl.render(scene, camera) // the canvas can only be copied right after drawing
      fadeFrom(gl.domElement)
    }
    setShown(wanted)
    onScene(wanted)
  }, [get, reducedMotion, wanted, onScene])
  const loader = wanted === shown ? null : (
    <ModelBoundary key={wanted} name={LOOKS[wanted].label} onError={() => onScene(shown)}>
      <Suspense fallback={null}><Fetch mode={mode} look={LOOKS[wanted]} onLoaded={onLoaded} /></Suspense>
    </ModelBoundary>
  )
  return { look: LOOKS[shown], loader }
}

/** Development hook used by the screenshot and click checks. */
function DebugProbe({ mode }: { mode: Mode }) {
  const get = useThree((s) => s.get)
  useEffect(() => {
    if (!import.meta.env.DEV) return
    Object.assign(window, {
      __tapri: {
        heads: () => {
          const { camera, size } = get()
          return CHARACTERS.map((c) => {
            const p = new Vector3(...c[mode].head).project(camera)
            return { id: c.id, x: ((p.x + 1) / 2) * size.width, y: ((1 - p.y) / 2) * size.height }
          })
        },
        at: (point: [number, number, number]) => {
          const { camera, size } = get()
          const p = new Vector3(...point).project(camera)
          return { x: ((p.x + 1) / 2) * size.width, y: ((1 - p.y) / 2) * size.height }
        },
        info: () => {
          const { gl } = get()
          return { calls: gl.info.render.calls, triangles: gl.info.render.triangles, geometries: gl.info.memory.geometries, textures: gl.info.memory.textures, dpr: gl.getPixelRatio() }
        },
      },
    })
  }, [get, mode])
  return null
}

interface Props {
  activeId: string | null
  focusedId: string | null
  reducedMotion: boolean
  /** The time of day asked for. */
  scene: SceneId
  /** Called with the scene on show: once a new one has loaded, or the old one if it could not. */
  onScene: (scene: SceneId) => void
  /** The radio's video is showing. */
  videoOn: boolean
  /** Counts picks, so picking the same person again replays the reaction. */
  turn: number
  onSelect: (id: string | null) => void
  /** The newspaper on the table was tapped. */
  onPaper: () => void
  /** How often the dog has been patted, and what to call when it is. */
  pets: number
  onPet: () => void
  /** The auto was tapped; its driver is waking up; and how the ride in it is going, if there is one. */
  onAuto: () => void
  /** The vegetable seller was tapped, and he is arguing. */
  onSeller: () => void
  debating: boolean
  waking: boolean
  onWake: { going: () => void; gone: () => void }
  ride: RideState | null
  onRide: { shown: () => void; arrived: (stop: number) => void; failed: () => void }
  onReady: () => void
  onContextLost: () => void
}

function World({ scene, onScene, activeId, focusedId, reducedMotion, videoOn, turn, onSelect, onPaper, pets, onPet, onAuto, onSeller, debating, waking, onWake }: Omit<Props, 'onReady' | 'onContextLost' | 'ride' | 'onRide'>) {
  const mode = useThree((s) => modeFor(s.size.width / s.size.height))
  const { look, loader } = useLook(scene, mode, reducedMotion, onScene)
  const [modelFailed, setModelFailed] = useState(false)
  const modiModel = USE_MODI_MODEL && !modelFailed
  const modiLate = useLate('modi')
  const [akhileshFailed, setAkhileshFailed] = useState(false)
  const [rahulFailed, setRahulFailed] = useState(false)
  const [mamataFailed, setMamataFailed] = useState(false)
  const [nirmalaFailed, setNirmalaFailed] = useState(false)
  const [gadkariFailed, setGadkariFailed] = useState(false)
  const [raviFailed, setRaviFailed] = useState(false)
  const specs: Record<string, typeof MODELS[string] | undefined> = {
    akhilesh: USE_AKHILESH_MODEL && !akhileshFailed ? MODELS.akhilesh : undefined,
    rahul: USE_RAHUL_MODEL && !rahulFailed ? MODELS.rahul : undefined,
    mamata: USE_MAMATA_MODEL && !mamataFailed ? MODELS.mamata : undefined,
    nirmala: USE_NIRMALA_MODEL && !nirmalaFailed ? MODELS.nirmala : undefined,
    gadkari: USE_GADKARI_MODEL && !gadkariFailed ? MODELS.gadkari : undefined,
    ravi: USE_RAVI_MODEL && !raviFailed ? MODELS.ravi : undefined,
  }
  return (
    <SteamAmount value={look.steam}>
      <CameraRig mode={mode} reducedMotion={reducedMotion} videoOn={videoOn} view={debating ? SELLER_VIEW[mode] : waking ? AUTO_VIEW[mode] : undefined} />
      {loader}
      <color attach="background" args={[look.sky]} />
      <fog attach="fog" args={[look.sky, ...look.fog]} />
      <hemisphereLight args={look.ambient} />
      <directionalLight position={look.keyFrom} color={look.key[0]} intensity={look.key[1]} castShadow
        shadow-mapSize={[1024, 1024]} shadow-camera-left={-4} shadow-camera-right={4}
        shadow-camera-top={4} shadow-camera-bottom={-4} shadow-bias={-0.0005} shadow-normalBias={0.02} />
      <directionalLight position={[-4, 3, -1]} color={look.fill[0]} intensity={look.fill[1]} />
      <Landscape mode={mode} look={look} still={reducedMotion} waking={waking} onWake={onWake} />
      <Tapri mode={mode} look={look} specs={specs} sellerBusy={activeId === 'modi'} hideKettle={modiModel && !modiLate} reducedMotion={reducedMotion} />
      {CHARACTERS.map((c, i) => (
        <Character key={c.id} data={c} index={i} mode={mode} active={activeId === c.id}
          turn={turn} focused={focusedId === c.id} reducedMotion={reducedMotion} onSelect={onSelect}
          useModel={modiModel} onModelError={() => setModelFailed(true)}
          spec={specs[c.id]} onSpecError={() => ({ rahul: setRahulFailed, mamata: setMamataFailed, nirmala: setNirmalaFailed, gadkari: setGadkariFailed, ravi: setRaviFailed }[c.id] ?? setAkhileshFailed)(true)} />
      ))}
      <ModelBoundary name="Dog" onError={() => {}}>
        <Suspense fallback={null}><Dog mode={mode} still={reducedMotion} pets={pets} onPet={onPet} /></Suspense>
      </ModelBoundary>
      <Newspaper mode={mode} onOpen={onPaper} />
      {FESTIVAL && (
        <ModelBoundary name="Festival" onError={() => {}}>
          <Suspense fallback={null}><Festival mode={mode} look={look} still={reducedMotion} /></Suspense>
        </ModelBoundary>
      )}
      <StreetTaps onAuto={onAuto} onSeller={onSeller} />
      <DebugProbe mode={mode} />
    </SteamAmount>
  )
}

/** Opens the scene once everything is in it. The first drawing of so much takes a moment, so that happens behind the loading screen. */
function Opening({ onReady }: { onReady: () => void }) {
  const { done } = useLoading()
  const clock = useThree((s) => s.clock)
  const drawn = useRef(0)
  useEffect(startLoading, [])
  useFrame(() => {
    if (!done || drawn.current > 3 || ++drawn.current < 3) return
    drawn.current = 4
    clock.elapsedTime = 0 // the dog and the traffic start their rounds now
    onReady()
  })
  return null
}

export default function Scene({ onReady, onContextLost, ride, onRide, ...props }: Props) {
  return (
    <Canvas
      shadows="percentage"
      dpr={[1, 1.75]}
      camera={{ near: 0.1, far: 90 }}
      onPointerMissed={() => props.onSelect(null)}
      onCreated={({ gl }) => {
        gl.domElement.addEventListener('webglcontextlost', onContextLost)
      }}
    >
      <World {...props} />
      <Opening onReady={onReady} />
      {ride && ride.view !== 'plain' && (
        <ModelBoundary name="Auto ride" onError={() => { void import('./Ride').then((m) => m.forget(), () => {}); onRide.failed() }}>
          <Suspense fallback={null}>
            <Ride to={ride.to} skips={ride.skips} still={props.reducedMotion} onShown={onRide.shown} onArrived={onRide.arrived} />
          </Suspense>
        </ModelBoundary>
      )}
    </Canvas>
  )
}
