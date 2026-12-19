import { useCallback, useRef } from 'react'
import { MathUtils, Vector3, type AnimationAction, type Group, type Mesh, type MeshStandardMaterial, type Object3D, type SkinnedMesh } from 'three'
import { Steam } from './Steam'

/** Points on the kettle in the model file's bind pose. Measure again if the kettle is remodelled. */
const SPOUT_TIP = new Vector3(0.462, 0.627, 0.146)
const LID = new Vector3(0.501, 0.626, -0.003)

/** Times in the pour clip between which tea runs. The arm holds still from 0.93 to 1.27 s. */
const STREAM_FROM = 0.88
const STREAM_TO = 1.35

const COUNTER_Y = 0.96
const GLASS_HEIGHT = 0.1
const TEA_HEIGHT = 0.065
const TEA = '#9a5427'

const UP = new Vector3(0, 1, 0)
const noTap = () => null

/**
 * The glass under the spout, the chai stream and the kettle's steam, all in world space.
 * Call `update` after the mixer each frame so they stay with the hand.
 */
export function usePourFx(model: Object3D, spot: [number, number], reducedMotion: boolean) {
  const stream = useRef<Mesh>(null)
  const tea = useRef<Mesh>(null)
  const steam = useRef<Group>(null)
  const state = useRef({ flow: 0, level: 0, fade: 0 })
  const points = useRef({ tip: new Vector3(), rim: new Vector3(), along: new Vector3() })

  const update = useCallback((pour: AnimationAction | undefined, delta: number) => {
    const kettle = model.getObjectByName('SM_Prop_Kettle') as SkinnedMesh | undefined
    if (!kettle || !stream.current || !tea.current || !steam.current) return
    model.updateWorldMatrix(true, true)
    // The kettle follows one bone, so any vertex's skinning carries these points along.
    const onKettle = (bind: Vector3, out: Vector3) => kettle.applyBoneTransform(0, out.copy(bind)).applyMatrix4(kettle.matrixWorld)
    onKettle(LID, steam.current.position).y += 0.03

    const s = state.current
    const { tip, rim, along } = points.current
    const running = !reducedMotion && !!pour?.isRunning()
    const pouring = running && pour!.time >= STREAM_FROM && pour!.time < STREAM_TO
    s.flow = MathUtils.clamp(s.flow + (pouring ? delta : -delta) / 0.09, 0, 1)

    stream.current.visible = s.flow > 0
    if (s.flow > 0) {
      onKettle(SPOUT_TIP, tip)
      rim.set(spot[0], COUNTER_Y + GLASS_HEIGHT, spot[1])
      along.subVectors(tip, rim)
      const length = along.length()
      along.divideScalar(length)
      stream.current.quaternion.setFromUnitVectors(UP, along)
      // Grows out of the spout, and drains back toward the glass.
      stream.current.scale.y = length * s.flow
      stream.current.position.copy(rim).addScaledVector(along, pouring ? length * (1 - s.flow / 2) : (length * s.flow) / 2)
    }

    if (reducedMotion) s.level = s.fade = 0
    else if (pouring) {
      s.level = Math.min(1, s.level + delta / (STREAM_TO - STREAM_FROM))
      s.fade = 1
    } else if (!running) s.fade = Math.max(0, s.fade - delta / 0.9)
    if (s.fade === 0) s.level = 0
    tea.current.visible = s.level > 0
    tea.current.scale.y = Math.max(s.level, 0.001)
    tea.current.position.y = COUNTER_Y + 0.004 + (TEA_HEIGHT * s.level) / 2
    ;(tea.current.material as MeshStandardMaterial).opacity = s.fade
  }, [model, spot, reducedMotion])

  const nodes = (
    <>
      <mesh position={[spot[0], COUNTER_Y + GLASS_HEIGHT / 2, spot[1]]} raycast={noTap}>
        <cylinderGeometry args={[0.036, 0.028, GLASS_HEIGHT, 14, 1, true]} />
        <meshStandardMaterial color="#d9efff" transparent opacity={0.35} side={2} depthWrite={false} />
      </mesh>
      <mesh position={[spot[0], COUNTER_Y + 0.003, spot[1]]} raycast={noTap}>
        <cylinderGeometry args={[0.028, 0.028, 0.006, 14]} />
        <meshStandardMaterial color="#d9efff" transparent opacity={0.6} />
      </mesh>
      <mesh ref={tea} position-x={spot[0]} position-z={spot[1]} visible={false} raycast={noTap}>
        <cylinderGeometry args={[0.031, 0.027, TEA_HEIGHT, 14]} />
        <meshStandardMaterial color={TEA} emissive={TEA} emissiveIntensity={0.25} transparent />
      </mesh>
      {/* Unit length, a little thinner at the bottom */}
      <mesh ref={stream} visible={false} raycast={noTap}>
        <cylinderGeometry args={[0.011, 0.007, 1, 8]} />
        <meshStandardMaterial color={TEA} emissive={TEA} emissiveIntensity={0.4} roughness={0.3} />
      </mesh>
      <group ref={steam}>
        <Steam still={reducedMotion} />
      </group>
    </>
  )

  return { update, nodes }
}
