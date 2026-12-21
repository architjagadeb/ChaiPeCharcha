import { useFrame, useLoader } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import { AnimationMixer, LoopOnce, type AnimationAction, type AnimationClip, type Group, type Mesh } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import type { ModelSpec } from '../config/models'

/** Seconds to blend between idle and talk. */
const FADE = 0.25

interface Props {
  spec: ModelSpec
  /** Where the soles go and how tall to make the model, in the parent's space. */
  feetY: number
  height: number
  /** The character is speaking. `turn` changes each time they are picked. */
  active: boolean
  turn: number
  reducedMotion: boolean
}

/**
 * Loops the idle clip, and plays the talk clip once each time the character speaks.
 * A pick during a talk is ignored. Reduced motion holds the first frame of idle.
 */
function useClips(root: Group, clips: AnimationClip[], spec: ModelSpec, active: boolean, turn: number, reducedMotion: boolean) {
  const mixer = useMemo(() => new AnimationMixer(root), [root])
  const actions = useRef<{ idle?: AnimationAction; talk?: AnimationAction }>({})
  const seenTurn = useRef<number | null>(null)

  useEffect(() => {
    const action = (name: string) => {
      const clip = clips.find((c) => c.name === name)
      if (!clip) console.warn(`Model has no "${name}" animation`)
      return clip && mixer.clipAction(clip)
    }
    const idle = action(spec.idle)
    const talk = action(spec.talk)
    actions.current = { idle, talk }
    talk?.setLoop(LoopOnce, 1)
    if (talk) talk.clampWhenFinished = true // hold the last frame while blending back
    idle?.reset().play()
    if (idle) idle.paused = reducedMotion
    mixer.update(0)

    const backToIdle = () => {
      if (idle && talk) talk.crossFadeTo(idle.reset().play(), FADE, false)
    }
    mixer.addEventListener('finished', backToIdle)
    return () => {
      mixer.removeEventListener('finished', backToIdle)
      mixer.stopAllAction()
    }
  }, [mixer, clips, spec, reducedMotion])

  useEffect(() => {
    if (!active || seenTurn.current === turn) return
    seenTurn.current = turn
    const { idle, talk } = actions.current
    const talking = talk?.isScheduled() && talk.enabled
    if (reducedMotion || !idle || !talk || talking) return
    idle.crossFadeTo(talk.reset().play(), FADE, false)
  }, [active, turn, reducedMotion])

  return mixer
}

export function CharacterModel({ spec, feetY, height, active, turn, reducedMotion }: Props) {
  const { scene, animations } = useLoader(GLTFLoader, `${import.meta.env.BASE_URL}${spec.path}`)
  const mixer = useClips(scene, animations, spec, active, turn, reducedMotion)
  const scale = height / spec.height

  useEffect(() => {
    scene.traverse((o) => {
      if (!(o as Mesh).isMesh) return
      const material = (o as Mesh).material
      const clear = !Array.isArray(material) && material.transparent // glasses lenses cast no shadow
      o.castShadow = !clear
      o.receiveShadow = true
      o.frustumCulled = false // a skinned mesh's bounds do not follow its bones
    })
  }, [scene])

  useFrame((_, delta) => mixer.update(delta))

  return (
    <group position-y={feetY} scale={scale}>
      <primitive object={scene} />
    </group>
  )
}
