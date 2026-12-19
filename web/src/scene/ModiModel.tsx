import { createPortal, useFrame, useLoader, useThree } from '@react-three/fiber'
import { useEffect, useMemo, useRef, type RefObject } from 'react'
import { AnimationMixer, LoopOnce, type AnimationAction, type AnimationClip, type Group, type Mesh } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { usePourFx } from './PourFx'

const URL = `${import.meta.env.BASE_URL}models/base_rigged.glb`
/** Height of the model in its file, feet at y = 0. */
const MODEL_HEIGHT = 1.6

/** Seconds to blend between idle and pour. */
const FADE = 0.25

interface Props {
  /** Where the soles go and how tall to make the model, in the parent's space. */
  feetY: number
  height: number
  /** The placeholder's animated torso, so its breathing carries over. */
  torso: RefObject<Group | null>
  /** His line is showing. `turn` changes each time he is picked. */
  active: boolean
  turn: number
  reducedMotion: boolean
  /** Where the glass he pours into stands, as world x and z. */
  pourGlass: [number, number]
}

/**
 * Loops idle, and pours once each time his line starts. A pick during a pour is ignored.
 * Reduced motion holds the first frame of idle.
 */
function useModiClips(root: Group, clips: AnimationClip[], active: boolean, turn: number, reducedMotion: boolean) {
  const mixer = useMemo(() => new AnimationMixer(root), [root])
  const actions = useRef<{ idle?: AnimationAction; pour?: AnimationAction }>({})
  const seenTurn = useRef<number | null>(null)

  useEffect(() => {
    const action = (name: string) => {
      const clip = clips.find((c) => c.name === name)
      if (!clip) console.warn(`Model has no "${name}" animation`)
      return clip && mixer.clipAction(clip)
    }
    const idle = action('idle')
    const pour = action('pour')
    actions.current = { idle, pour }
    pour?.setLoop(LoopOnce, 1)
    if (pour) pour.clampWhenFinished = true // hold the last frame while blending back
    idle?.reset().play()
    if (idle) idle.paused = reducedMotion
    mixer.update(0)

    const backToIdle = () => {
      if (idle && pour) pour.crossFadeTo(idle.reset().play(), FADE, false)
    }
    mixer.addEventListener('finished', backToIdle)
    return () => {
      mixer.removeEventListener('finished', backToIdle)
      mixer.stopAllAction()
    }
  }, [mixer, clips, reducedMotion])

  useEffect(() => {
    if (!active || seenTurn.current === turn) return
    seenTurn.current = turn
    const { idle, pour } = actions.current
    const pouring = pour?.isScheduled() && pour.enabled
    if (reducedMotion || !idle || !pour || pouring) return
    idle.crossFadeTo(pour.reset().play(), FADE, false)
  }, [active, turn, reducedMotion])

  return { mixer, actions }
}

export function ModiModel({ feetY, height, torso, active, turn, reducedMotion, pourGlass }: Props) {
  const { scene, animations } = useLoader(GLTFLoader, URL)
  const { mixer, actions } = useModiClips(scene, animations, active, turn, reducedMotion)
  const body = useRef<Group>(null)
  const scale = height / MODEL_HEIGHT
  const world = useThree((s) => s.scene)
  const fx = usePourFx(scene, pourGlass, reducedMotion)

  useEffect(() => {
    scene.traverse((o) => {
      if (!(o as Mesh).isMesh) return
      o.castShadow = o.receiveShadow = true
      o.frustumCulled = false // a skinned mesh's bounds do not follow its bones
    })
  }, [scene])

  useFrame((_, delta) => {
    mixer.update(delta)
    if (body.current && torso.current) body.current.scale.y = scale * torso.current.scale.y
    fx.update(actions.current.pour, delta)
  })

  return (
    <>
      <group ref={body} position-y={feetY} scale={scale}>
        <primitive object={scene} />
      </group>
      {/* Outside his tap target, so these never catch taps */}
      {createPortal(fx.nodes, world)}
    </>
  )
}
