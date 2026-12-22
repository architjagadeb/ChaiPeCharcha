import { useFrame, type ThreeEvent } from '@react-three/fiber'
import { Suspense, useRef } from 'react'
import { MathUtils, type Group } from 'three'
import type { Character as CharacterData, Look } from '../config/characters'
import { LAYOUTS, type Mode } from '../config/layout'
import { Mat } from './Mat'
import { Arrived, useLate } from './loading'
import { ModelBoundary } from './ModelBoundary'
import type { ModelSpec } from '../config/models'
import { CharacterModel } from './CharacterModel'
import { ModiModel } from './ModiModel'

/** Head-centre height above the seat (or above the hips for the standing seller). */
export const HEAD_ABOVE_SEAT = 0.83
const HEAD_R = 0.29

/** Top of the placeholder's hair, so a model can stand just as tall, soles on the floor. */
export const crownOf = (data: CharacterData, mode: Mode) =>
  data[mode].head[1] + HEAD_R * 1.04 * data.look.headShape[1] * LAYOUTS[mode].headScale

function Hair({ look }: { look: Look }) {
  const c = look.hairColor
  // A cap of sphere tilted back so the hairline clears the face.
  const scalp = (cover: number, grow = 1.04) => (
    <mesh rotation-x={-0.55} castShadow>
      <sphereGeometry args={[HEAD_R * grow, 24, 16, 0, Math.PI * 2, 0, Math.PI * cover]} />
      <Mat color={c} />
    </mesh>
  )
  switch (look.hair) {
    case 'thin':
      return scalp(0.3, 1.015)
    case 'swept':
      return (
        <>
          {scalp(0.42)}
          <mesh position={[0.05, HEAD_R * 0.86, 0.12]} rotation-z={-0.25} scale={[1.5, 0.6, 1]} castShadow>
            <sphereGeometry args={[0.13, 16, 12]} />
            <Mat color={c} />
          </mesh>
        </>
      )
    case 'bob':
      return (
        <>
          {scalp(0.46, 1.08)}
          <mesh position={[0, -0.05, -0.08]} scale={[1.12, 0.95, 0.85]} castShadow>
            <sphereGeometry args={[HEAD_R, 20, 14]} />
            <Mat color={c} />
          </mesh>
        </>
      )
    case 'bun':
      return (
        <>
          {scalp(0.43)}
          <mesh position={[0, 0.04, -HEAD_R - 0.04]} castShadow>
            <sphereGeometry args={[0.13, 16, 12]} />
            <Mat color={c} />
          </mesh>
        </>
      )
    default:
      return scalp(0.4)
  }
}

function Head({ look }: { look: Look }) {
  return (
    <group scale={look.headShape}>
      <mesh castShadow>
        <sphereGeometry args={[HEAD_R, 32, 24]} />
        <Mat color={look.skin} />
      </mesh>
      {[-1, 1].map((s) => (
        <group key={s}>
          <mesh position={[s * HEAD_R, -0.01, 0]} scale={[0.5, 1, 0.8]}>
            <sphereGeometry args={[0.07, 12, 10]} />
            <Mat color={look.skin} />
          </mesh>
          <mesh position={[s * 0.1, 0.035, 0.255]} scale={[1, 1.15, 0.6]}>
            <sphereGeometry args={[0.058, 16, 12]} />
            <Mat color="#ffffff" />
          </mesh>
          <mesh position={[s * 0.095, 0.03, 0.292]}>
            <sphereGeometry args={[0.027, 10, 8]} />
            <Mat color="#241712" />
          </mesh>
          <mesh position={[s * 0.105, 0.125, 0.262]} rotation-z={-s * 0.1}>
            <boxGeometry args={[0.11, 0.024, 0.03]} />
            <Mat color={look.hairColor === '#f1efe9' ? '#d8d4cc' : look.hairColor} />
          </mesh>
          {look.glasses && (
            <mesh position={[s * 0.103, 0.035, 0.31]}>
              <torusGeometry args={[0.077, 0.008, 8, 24]} />
              <Mat color="#3a3a42" />
            </mesh>
          )}
        </group>
      ))}
      {look.glasses && (
        <mesh position={[0, 0.045, 0.315]}>
          <boxGeometry args={[0.055, 0.009, 0.009]} />
          <Mat color="#3a3a42" />
        </mesh>
      )}
      <mesh position={[0, -0.055, 0.29]} scale={[0.85, 1.2, 1]}>
        <sphereGeometry args={[0.052, 12, 10]} />
        <Mat color={look.skin} />
      </mesh>
      {look.beard === 'full' && (
        <mesh position={[0, -0.13, 0.09]} scale={[1.02, 0.85, 0.82]} castShadow>
          <sphereGeometry args={[0.23, 24, 16]} />
          <Mat color={look.hairColor} />
        </mesh>
      )}
      {look.beard === 'stubble' && (
        <mesh position={[0, -0.13, 0.09]} scale={[1, 0.8, 0.8]}>
          <sphereGeometry args={[0.225, 24, 16]} />
          <meshStandardMaterial color="#5b463a" transparent opacity={0.55} />
        </mesh>
      )}
      {look.moustache && (
        <mesh position={[0, -0.11, 0.285]} scale={[2.4, 0.6, 0.8]}>
          <sphereGeometry args={[0.038, 12, 8]} />
          <Mat color={look.hairColor} />
        </mesh>
      )}
      <mesh position={[0, -0.16, look.beard === 'full' ? 0.285 : 0.255]} scale={[1.9, 0.5, 0.5]}>
        <sphereGeometry args={[0.033, 12, 8]} />
        <Mat color="#8a3f37" />
      </mesh>
      <Hair look={look} />
      {look.cap && (
        <group position={[0, HEAD_R * 0.8, -0.02]} rotation-x={-0.12}>
          <mesh castShadow>
            <cylinderGeometry args={[0.2, 0.25, 0.14, 24]} />
            <Mat color={look.cap} />
          </mesh>
        </group>
      )}
    </group>
  )
}

interface ArmProps { side: 1 | -1; look: Look; refGroup?: React.Ref<Group>; children?: React.ReactNode; bare?: boolean }

/** `bare` keeps the joint and whatever it holds, without drawing the arm. */
function Arm({ side, look, refGroup, children, bare }: ArmProps) {
  return (
    <group ref={refGroup} position={[side * 0.23 * look.build, 0.44, 0]} rotation={[-0.45, 0, side * 0.16]}>
      {!bare && (
        <>
          <mesh position-y={-0.17} castShadow>
            <capsuleGeometry args={[0.062, 0.25, 4, 10]} />
            <Mat color={look.top} />
          </mesh>
          <mesh position-y={-0.36}>
            <sphereGeometry args={[0.063, 12, 10]} />
            <Mat color={look.skin} />
          </mesh>
        </>
      )}
      {children}
    </group>
  )
}

export function Kettle() {
  return (
    <group>
      <mesh castShadow>
        <sphereGeometry args={[0.13, 20, 14]} />
        <Mat color="#b9bec4" metalness={0.7} roughness={0.35} />
      </mesh>
      <mesh position-y={0.13}>
        <sphereGeometry args={[0.035, 10, 8]} />
        <Mat color="#2b2320" />
      </mesh>
      <mesh position={[0.15, 0.03, 0]} rotation-z={-0.9}>
        <cylinderGeometry args={[0.018, 0.032, 0.16, 10]} />
        <Mat color="#b9bec4" metalness={0.7} roughness={0.35} />
      </mesh>
      <mesh position-y={0.09}>
        <torusGeometry args={[0.1, 0.012, 8, 20, Math.PI]} />
        <Mat color="#2b2320" />
      </mesh>
    </group>
  )
}

interface Props {
  data: CharacterData
  index: number
  mode: Mode
  active: boolean
  turn: number
  focused: boolean
  reducedMotion: boolean
  onSelect: (id: string) => void
  /** Seller only: draw the rigged model, and report if it cannot load. */
  useModel: boolean
  onModelError: () => void
  /** Any other character: the rigged model to draw instead of the placeholder, if enabled. */
  spec?: ModelSpec
  onSpecError?: () => void
}

export function Character({ data, index, mode, active, turn, focused, reducedMotion, onSelect, useModel, onModelError, spec, onSpecError }: Props) {
  const { look } = data
  const layout = LAYOUTS[mode]
  const [x, y, z] = data[mode].head
  const seller = data.side === 'seller'
  const seatY = y - HEAD_ABOVE_SEAT
  const wanted = (seller && useModel) || (!seller && !!spec)
  // The drawn figure stands in when the model fails, or is still on its way when the scene opens
  const late = useLate(data.id)
  const model = wanted && !late
  const crown = crownOf(data, mode)

  const toCamera = Math.atan2(layout.camera[0] - x, layout.camera[2] - z)
  // Seated characters face across the V, turned enough that the face still reads.
  const idleYaw = seller ? 0 : x < 0 ? 0.62 : -0.62

  const root = useRef<Group>(null)
  const torso = useRef<Group>(null)
  const head = useRef<Group>(null)
  const rightArm = useRef<Group>(null)
  const kettle = useRef<Group>(null)
  const stream = useRef<Group>(null)
  const activeSince = useRef<number | null>(null)
  const seenTurn = useRef(turn)

  useFrame(({ clock }, delta) => {
    if (!root.current || !torso.current || !head.current) return
    const now = clock.elapsedTime
    if (!active || seenTurn.current !== turn) activeSince.current = null
    seenTurn.current = turn
    if (active) activeSince.current ??= now
    const since = activeSince.current === null ? 0 : now - activeSince.current

    const damp = (from: number, to: number, speed = 7) =>
      reducedMotion ? to : MathUtils.damp(from, to, speed, delta)

    root.current.rotation.y = damp(root.current.rotation.y, active ? toCamera : idleYaw)
    const hop = active && !reducedMotion && !seller && since < 0.45 ? Math.sin((since / 0.45) * Math.PI) * 0.08 : 0
    root.current.position.y = seatY + hop

    const t = reducedMotion ? 0 : now + index * 1.7
    torso.current.scale.y = 1 + Math.sin(t * 1.8) * 0.012
    head.current.rotation.z = Math.sin(t * 0.7) * 0.035
    head.current.rotation.y = active ? 0 : Math.sin(t * 0.43) * 0.16
    head.current.rotation.x = active && !reducedMotion && since < 1.2 ? Math.sin(since * 11) * 0.09 : 0

    if (seller && rightArm.current) {
      rightArm.current.rotation.x = damp(rightArm.current.rotation.x, active ? -1.5 : -0.45, 6)
      // Held level while the arm lifts, then tipped toward the glass.
      if (kettle.current) {
        kettle.current.visible = active
        kettle.current.rotation.set(-rightArm.current.rotation.x, 0, active && since > 0.5 ? -0.55 : 0)
      }
      if (stream.current) stream.current.visible = active && since > 0.7 && since < 2.6
    }
  })

  const select = (e: ThreeEvent<MouseEvent>) => {
    e.stopPropagation()
    onSelect(data.id)
  }

  return (
    <group
      position={[x, seatY, z]}
      ref={root}
      rotation-y={idleYaw}
      onClick={select}
      onPointerOver={(e) => { e.stopPropagation(); document.body.style.cursor = 'pointer' }}
      onPointerOut={() => { document.body.style.cursor = '' }}
    >
      {/* Invisible, but still raycast: a forgiving tap target around the head and chest. */}
      <mesh position-y={0.62} visible={false}>
        <boxGeometry args={[0.62, 0.9, 0.55]} />
      </mesh>

      <group ref={torso}>
        {!model && (
          <>
            <mesh position-y={0.27} scale={[look.build, 1, look.build * 0.85]} castShadow receiveShadow>
              <cylinderGeometry args={[0.17, 0.23, 0.54, 20]} />
              <Mat color={look.top} />
            </mesh>
            <mesh position-y={0.52} scale={[look.build, 0.55, look.build * 0.85]}>
              <sphereGeometry args={[0.17, 20, 12]} />
              <Mat color={look.top} />
            </mesh>
            {look.jacket && (
              <mesh position-y={0.28} scale={[look.build, 1, look.build * 0.85]}>
                <cylinderGeometry args={[0.185, 0.245, 0.46, 20, 1, true, 0.42, Math.PI * 2 - 0.84]} />
                <Mat color={look.jacket} side={2} />
              </mesh>
            )}
            {look.drape && (
              <group position={[0, 0.3, 0.02]} rotation-z={-0.62} scale={[look.build, 1, look.build]}>
                <mesh>
                  <cylinderGeometry args={[0.235, 0.235, 0.17, 24, 1, true]} />
                  <Mat color={look.drape.color} side={2} />
                </mesh>
                {[-0.09, 0.09].map((dy) => (
                  <mesh key={dy} position-y={dy} rotation-x={Math.PI / 2}>
                    <torusGeometry args={[0.237, 0.014, 6, 32]} />
                    <Mat color={look.drape!.border} />
                  </mesh>
                ))}
              </group>
            )}
          </>
        )}
        <Arm side={-1} look={look} bare={model} />
        <Arm side={1} look={look} refGroup={rightArm} bare={model}>
          {seller && !model && (
            <group ref={kettle} position={[0.02, -0.44, 0]} visible={false}>
              <group position-x={-0.14}>
                <Kettle />
                <group ref={stream} position={[0.24, -0.14, 0]}>
                  <mesh rotation-z={0.25}>
                    <cylinderGeometry args={[0.012, 0.012, 0.3, 8]} />
                    <meshBasicMaterial color="#c98a4b" />
                  </mesh>
                </group>
              </group>
            </group>
          )}
        </Arm>
        <group ref={head} position-y={HEAD_ABOVE_SEAT} scale={layout.headScale}>
          {!model && <Head look={look} />}
        </group>
      </group>

      {!wanted && <Arrived part={data.id} />}
      {wanted && !seller && spec && (
        <ModelBoundary name={data.name} part={data.id} onError={() => onSpecError?.()}>
          <Suspense fallback={null}>
            <CharacterModel id={data.id} spec={spec} feetY={-seatY} height={crown} active={active} turn={turn} reducedMotion={reducedMotion} />
            <Arrived part={data.id} />
          </Suspense>
        </ModelBoundary>
      )}
      {wanted && seller && (
        <ModelBoundary part={data.id} onError={onModelError}>
          <Suspense fallback={null}>
            <ModiModel feetY={-seatY} height={crown} torso={torso} active={active} turn={turn} reducedMotion={reducedMotion} pourGlass={layout.pourGlass} />
            <Arrived part={data.id} />
          </Suspense>
        </ModelBoundary>
      )}

      {!model && [-1, 1].map((s) =>
        seller ? (
          <mesh key={s} position={[s * 0.1, -seatY / 2, 0]} castShadow>
            <cylinderGeometry args={[0.085, 0.07, seatY, 10]} />
            <Mat color={look.legs} />
          </mesh>
        ) : (
          <group key={s} position={[s * 0.11, 0.04, 0]}>
            <mesh position-z={0.17} rotation-x={Math.PI / 2} castShadow>
              <capsuleGeometry args={[0.085, 0.24, 4, 10]} />
              <Mat color={look.legs} />
            </mesh>
            <mesh position={[0, -seatY / 2, 0.33]}>
              <cylinderGeometry args={[0.065, 0.055, seatY, 10]} />
              <Mat color={look.legs} />
            </mesh>
            <mesh position={[0, -seatY, 0.37]}>
              <boxGeometry args={[0.11, 0.07, 0.19]} />
              <Mat color="#3b2a20" />
            </mesh>
          </group>
        ),
      )}

      {focused && (
        <mesh position-y={HEAD_ABOVE_SEAT} rotation-y={-idleYaw}>
          <torusGeometry args={[0.39, 0.012, 8, 48]} />
          <meshBasicMaterial color="#ffd166" />
        </mesh>
      )}
    </group>
  )
}
