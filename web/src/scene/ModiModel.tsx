import { useFrame, useLoader } from '@react-three/fiber'
import { useEffect, useMemo, useRef, type RefObject } from 'react'
import { AnimationMixer, Quaternion, type AnimationClip, type Group, type Mesh } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

const URL = `${import.meta.env.BASE_URL}models/base_rigged.glb`
/** Height of the model in its file, feet at y = 0. */
const MODEL_HEIGHT = 1.6

interface Props {
  /** Where the soles go and how tall to make the model, in the parent's space. */
  feetY: number
  height: number
  /** The placeholder's animated groups, so its breathing, head sway and nod carry over. */
  torso: RefObject<Group | null>
  head: RefObject<Group | null>
  reducedMotion: boolean
}

/** Plays one clip on a loaded model, on a loop. Not playing leaves the model in its rest pose. */
function useLoopingClip(root: Group, clips: AnimationClip[], name: string, playing: boolean) {
  const mixer = useMemo(() => new AnimationMixer(root), [root])
  useEffect(() => {
    if (!playing) return
    const clip = clips.find((c) => c.name === name)
    if (clip) mixer.clipAction(clip).play()
    else console.warn(`Model has no "${name}" animation`)
    // Stopping puts the bones back as they were before the clip.
    return () => { mixer.stopAllAction() }
  }, [mixer, clips, name, playing])
  return mixer
}

export function ModiModel({ feetY, height, torso, head, reducedMotion }: Props) {
  const { scene, animations } = useLoader(GLTFLoader, URL)
  const mixer = useLoopingClip(scene, animations, 'wave', !reducedMotion)
  const body = useRef<Group>(null)
  const headBone = useMemo(() => scene.getObjectByName('Head'), [scene])
  const clipPose = useRef<Quaternion | null>(null)
  // A pose saved while the clip played must not overwrite the rest pose, or the reverse.
  useEffect(() => { clipPose.current = null }, [reducedMotion])
  const scale = height / MODEL_HEIGHT

  useEffect(() => {
    scene.traverse((o) => {
      if (!(o as Mesh).isMesh) return
      o.castShadow = o.receiveShadow = true
      o.frustumCulled = false // a skinned mesh's bounds do not follow its bones
    })
  }, [scene])

  useFrame((_, delta) => {
    // Undo last frame's nod first: the mixer only rewrites a bone when the clip changes it.
    if (headBone && clipPose.current) headBone.quaternion.copy(clipPose.current)
    mixer.update(delta)
    if (headBone && head.current) {
      clipPose.current ??= new Quaternion()
      clipPose.current.copy(headBone.quaternion)
      headBone.rotateX(head.current.rotation.x)
      headBone.rotateY(head.current.rotation.y)
      headBone.rotateZ(head.current.rotation.z)
    }
    if (body.current && torso.current) body.current.scale.y = scale * torso.current.scale.y
  })

  return (
    <group ref={body} position-y={feetY} scale={scale}>
      <primitive object={scene} />
    </group>
  )
}
