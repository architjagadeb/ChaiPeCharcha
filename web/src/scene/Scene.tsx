import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { MathUtils, PerspectiveCamera, Vector3 } from 'three'
import { CHARACTERS } from '../config/characters'
import { MODELS } from '../config/models'
import { USE_AKHILESH_MODEL, USE_GADKARI_MODEL, USE_MAMATA_MODEL, USE_MODI_MODEL, USE_NIRMALA_MODEL, USE_RAHUL_MODEL, USE_RAVI_MODEL } from '../config/flags'
import { fovFor, LAYOUTS, modeFor, type Mode } from '../config/layout'
import { Character } from './Character'
import { Landscape } from './Landscape'
import { Tapri } from './Tapri'

/** Pixels to slide the view up on upright phones, so the video under the group does not cover the front two faces. */
function liftFor(mode: Mode, height: number, videoOn: boolean) {
  const videoTop = height - 304
  return mode === 'portrait' && videoOn ? Math.max(0, height * 0.66 - videoTop) : 0
}

function CameraRig({ mode, reducedMotion, videoOn }: { mode: Mode; reducedMotion: boolean; videoOn: boolean }) {
  const camera = useThree((s) => s.camera) as PerspectiveCamera
  const aspect = useThree((s) => s.size.width / s.size.height)
  const target = useMemo(() => new Vector3(...LAYOUTS[mode].target), [mode])

  useLayoutEffect(() => {
    camera.position.set(...LAYOUTS[mode].camera)
    camera.fov = fovFor(aspect)
    camera.lookAt(target)
    camera.updateProjectionMatrix()
  }, [camera, mode, aspect, target])

  const lift = useRef(0)
  useFrame(({ pointer, size }, delta) => {
    const want = liftFor(mode, size.height, videoOn)
    if (want || lift.current) {
      lift.current = reducedMotion || Math.abs(want - lift.current) < 0.5 ? want : MathUtils.damp(lift.current, want, 5, delta)
      if (lift.current) camera.setViewOffset(size.width, size.height, 0, lift.current, size.width, size.height)
      else camera.clearViewOffset()
    }
    if (reducedMotion) return
    const [x, y] = LAYOUTS[mode].camera
    camera.position.x = MathUtils.damp(camera.position.x, x + pointer.x * 0.16, 2.5, delta)
    camera.position.y = MathUtils.damp(camera.position.y, y + pointer.y * 0.08, 2.5, delta)
    camera.lookAt(target)
  })
  return null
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
  /** The radio's video is showing. */
  videoOn: boolean
  /** Counts picks, so picking the same person again replays the reaction. */
  turn: number
  onSelect: (id: string | null) => void
  onReady: () => void
  onContextLost: () => void
}

function World({ activeId, focusedId, reducedMotion, videoOn, turn, onSelect }: Omit<Props, 'onReady' | 'onContextLost'>) {
  const mode = useThree((s) => modeFor(s.size.width / s.size.height))
  const [modelFailed, setModelFailed] = useState(false)
  const modiModel = USE_MODI_MODEL && !modelFailed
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
    <>
      <CameraRig mode={mode} reducedMotion={reducedMotion} videoOn={videoOn} />
      <hemisphereLight args={['#7f97d9', '#3b2418', 0.85]} />
      <directionalLight position={[2.5, 5, 4]} color="#ffd9ae" intensity={1.5} castShadow
        shadow-mapSize={[1024, 1024]} shadow-camera-left={-4} shadow-camera-right={4}
        shadow-camera-top={4} shadow-camera-bottom={-4} shadow-bias={-0.0005} shadow-normalBias={0.02} />
      <directionalLight position={[-4, 3, -1]} color="#5d7fe0" intensity={0.9} />
      <Landscape mode={mode} still={reducedMotion} />
      <Tapri mode={mode} specs={specs} sellerBusy={activeId === 'modi'} hideKettle={modiModel} reducedMotion={reducedMotion} />
      {CHARACTERS.map((c, i) => (
        <Character key={c.id} data={c} index={i} mode={mode} active={activeId === c.id}
          turn={turn} focused={focusedId === c.id} reducedMotion={reducedMotion} onSelect={onSelect}
          useModel={modiModel} onModelError={() => setModelFailed(true)}
          spec={specs[c.id]} onSpecError={() => ({ rahul: setRahulFailed, mamata: setMamataFailed, nirmala: setNirmalaFailed, gadkari: setGadkariFailed, ravi: setRaviFailed }[c.id] ?? setAkhileshFailed)(true)} />
      ))}
      <DebugProbe mode={mode} />
    </>
  )
}

export default function Scene({ onReady, onContextLost, ...props }: Props) {
  return (
    <Canvas
      shadows="percentage"
      dpr={[1, 1.75]}
      camera={{ near: 0.1, far: 90 }}
      onPointerMissed={() => props.onSelect(null)}
      onCreated={({ gl }) => {
        gl.domElement.addEventListener('webglcontextlost', onContextLost)
        onReady()
      }}
    >
      <color attach="background" args={['#0e1430']} />
      <fog attach="fog" args={['#0e1430', 11, 38]} />
      <World {...props} />
    </Canvas>
  )
}
