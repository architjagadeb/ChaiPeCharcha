import { useFrame } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import { Color, Vector3, type Group, type MeshBasicMaterial, type PointLight } from 'three'
import { CHARACTERS, type Vec3 } from '../config/characters'
import { LAYOUTS, type Mode } from '../config/layout'
import { HEAD_ABOVE_SEAT, Kettle } from './Character'
import { Mat } from './Mat'
import { signTexture } from './textures'

const WOOD = '#7a4a2a'
const WOOD_DARK = '#4a2d1c'

function Box({ at, size, color, ry = 0 }: { at: Vec3; size: Vec3; color: string; ry?: number }) {
  return (
    <mesh position={at} rotation-y={ry} castShadow receiveShadow>
      <boxGeometry args={size} />
      <Mat color={color} />
    </mesh>
  )
}

function Sign({ at, size, lines, bg, fg, rz = 0 }: { at: Vec3; size: [number, number]; lines: string[]; bg: string; fg: string; rz?: number }) {
  const key = lines.join('|')
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const map = useMemo(() => signTexture(lines, bg, fg, 512, Math.round((512 * size[1]) / size[0])), [key, bg, fg, size[0], size[1]])
  useEffect(() => () => map.dispose(), [map])
  return (
    <mesh position={at} rotation-z={rz}>
      <planeGeometry args={size} />
      <meshStandardMaterial map={map} emissiveMap={map} emissive="#ffffff" emissiveIntensity={0.28} roughness={0.9} />
    </mesh>
  )
}

/** Seat planks between neighbouring seats, so both the straight and the bent layouts work. */
function Bench({ mode, side }: { mode: Mode; side: 'ruling' | 'opposition' }) {
  const seats = CHARACTERS.filter((c) => c.side === side).map((c) => {
    const [x, y, z] = c[mode].head
    return new Vector3(x, y - HEAD_ABOVE_SEAT - 0.08, z)
  })
  return (
    <>
      {seats.slice(1).map((to, i) => {
        const from = seats[i]
        const mid = from.clone().add(to).multiplyScalar(0.5)
        const dx = to.x - from.x
        const dz = to.z - from.z
        const run = Math.hypot(dx, dz)
        return (
          <group key={i} position={[mid.x, mid.y, mid.z]} rotation={[0, Math.atan2(dx, dz), 0]}>
            <mesh rotation-x={-Math.atan2(to.y - from.y, run)} castShadow receiveShadow>
              <boxGeometry args={[0.42, 0.08, from.distanceTo(to) + 0.34]} />
              <Mat color={WOOD} />
            </mesh>
          </group>
        )
      })}
      {seats.map((s, i) => (
        <Box key={i} at={[s.x, (s.y - 0.04) / 2, s.z]} size={[0.3, Math.max(s.y - 0.04, 0.02), 0.09]} color={WOOD_DARK} />
      ))}
    </>
  )
}

function Glass({ at }: { at: Vec3 }) {
  return (
    <group position={at}>
      <mesh position-y={0.065}>
        <cylinderGeometry args={[0.045, 0.035, 0.13, 14]} />
        <meshStandardMaterial color="#d9efff" transparent opacity={0.35} />
      </mesh>
      <mesh position-y={0.045}>
        <cylinderGeometry args={[0.038, 0.033, 0.08, 14]} />
        <Mat color="#b9783f" />
      </mesh>
    </group>
  )
}

function Kulhad({ at }: { at: Vec3 }) {
  return (
    <mesh position={[at[0], at[1] + 0.055, at[2]]} castShadow>
      <cylinderGeometry args={[0.05, 0.035, 0.11, 12, 1, true]} />
      <Mat color="#a4532f" side={2} />
    </mesh>
  )
}

function Jar({ at, fill }: { at: Vec3; fill: string }) {
  return (
    <group position={at}>
      <mesh position-y={0.11}>
        <cylinderGeometry args={[0.09, 0.09, 0.22, 16]} />
        <meshStandardMaterial color={fill} transparent opacity={0.75} roughness={0.2} />
      </mesh>
      <mesh position-y={0.24}>
        <cylinderGeometry args={[0.07, 0.07, 0.04, 16]} />
        <Mat color="#b3261e" />
      </mesh>
    </group>
  )
}

function Steam({ at, still }: { at: Vec3; still: boolean }) {
  const group = useRef<Group>(null)
  useFrame(({ clock }) => {
    group.current?.children.forEach((puff, i) => {
      const t = still ? i / 5 : (clock.elapsedTime * 0.35 + i / 5) % 1
      puff.position.set(Math.sin(t * 7 + i) * 0.05, t * 0.55, 0)
      puff.scale.setScalar(Math.sin(t * Math.PI) * (0.6 + t))
    })
  })
  return (
    <group ref={group} position={at}>
      {[0, 1, 2, 3, 4].map((i) => (
        <mesh key={i}>
          <sphereGeometry args={[0.05, 8, 6]} />
          <meshBasicMaterial color="#e8ecf5" transparent opacity={0.22} depthWrite={false} />
        </mesh>
      ))}
    </group>
  )
}

function Bulb({ at, still }: { at: Vec3; still: boolean }) {
  const light = useRef<PointLight>(null)
  useFrame(({ clock }) => {
    const t = clock.elapsedTime
    if (light.current) light.current.intensity = still ? 7 : 7 + Math.sin(t * 13) * Math.sin(t * 3.1) * 0.6
  })
  return (
    <group position={at}>
      <mesh position-y={0.2}>
        <cylinderGeometry args={[0.006, 0.006, 0.36, 6]} />
        <Mat color="#1c1c1c" />
      </mesh>
      <mesh>
        <sphereGeometry args={[0.07, 16, 12]} />
        <meshBasicMaterial color="#ffe3a3" />
      </mesh>
      <pointLight ref={light} position-z={0.15} color="#ffb45e" intensity={7} distance={9} decay={1.6} />
    </group>
  )
}

const DIAL_IDLE = new Color('#b8914f')
const DIAL_LIT = new Color('#fff1bd')

/** The shelf radio. Its dial lamp pulses while someone is speaking. */
function ShelfRadio({ at, speaking, still }: { at: Vec3; speaking: boolean; still: boolean }) {
  const dial = useRef<MeshBasicMaterial>(null)
  const glow = useRef<PointLight>(null)
  useFrame(({ clock }) => {
    const level = !speaking ? 0 : still ? 1 : 0.65 + Math.sin(clock.elapsedTime * 7) * 0.35
    dial.current?.color.lerpColors(DIAL_IDLE, DIAL_LIT, level)
    if (glow.current) glow.current.intensity = level * 0.9
  })
  return (
    <group position={at}>
      <Box at={[0, 0, 0]} size={[0.42, 0.25, 0.14]} color="#8a5a35" />
      <mesh position={[-0.08, 0, 0.075]}>
        <circleGeometry args={[0.085, 20]} />
        <Mat color="#2a211c" />
      </mesh>
      <mesh position={[0.11, 0.04, 0.075]}>
        <planeGeometry args={[0.13, 0.05]} />
        <meshBasicMaterial ref={dial} color={DIAL_IDLE} />
      </mesh>
      <pointLight ref={glow} position={[0.11, 0.04, 0.2]} color="#ffbe55" intensity={0} distance={1} />
    </group>
  )
}

export function Tapri({ mode, sellerBusy, speaking, reducedMotion }: { mode: Mode; sellerBusy: boolean; speaking: boolean; reducedMotion: boolean }) {
  const { counter } = LAYOUTS[mode]
  const phone = mode === 'portrait'
  const half = counter.width / 2
  const front = counter.z + 0.24
  const wallZ = phone ? -2.6 : -2.2
  const sellerZ = phone ? -1.9 : -1.5
  const sellerStep = (phone ? 2.05 : 1.78) - HEAD_ABOVE_SEAT - 0.8
  const postX = phone ? 1.35 : 1.85
  const stoveX = phone ? -0.42 : -0.66

  return (
    <group>
      <mesh rotation-x={-Math.PI / 2} receiveShadow>
        <circleGeometry args={[14, 48]} />
        <Mat color="#3a3335" roughness={1} />
      </mesh>

      <Bench mode={mode} side="ruling" />
      <Bench mode={mode} side="opposition" />

      {/* Step behind the counter */}
      <Box at={[0, sellerStep / 2, sellerZ]} size={[0.9, sellerStep, 0.55]} color={WOOD_DARK} />

      <Box at={[0, 0.45, counter.z]} size={[counter.width, 0.9, 0.42]} color="#1f6f6a" />
      <Box at={[0, 0.93, counter.z]} size={[counter.width + 0.12, 0.06, 0.52]} color={WOOD} />
      <Sign at={[0, 0.55, front - 0.02]} size={[counter.width * 0.82, 0.3]} lines={['चाय ₹10  •  बिस्कुट ₹5']} bg="#f3d9a4" fg="#7a1f16" />

      {/* Stove and kettle */}
      <Box at={[stoveX, 1.0, counter.z]} size={[0.34, 0.08, 0.34]} color="#26262b" />
      <mesh position={[stoveX, 1.05, counter.z]} rotation-x={-Math.PI / 2}>
        <ringGeometry args={[0.07, 0.12, 24]} />
        <meshBasicMaterial color="#ff7a1a" />
      </mesh>
      <pointLight position={[stoveX, 1.12, counter.z + 0.18]} color="#ff6a1a" intensity={0.8} distance={1.6} />
      {!sellerBusy && <group position={[stoveX, 1.18, counter.z]}><Kettle /></group>}
      <Steam at={[stoveX + 0.19, 1.3, counter.z]} still={reducedMotion} />

      <Glass at={[0.2, 0.96, front - 0.08]} />
      <Glass at={[0.33, 0.96, front - 0.14]} />
      <Jar at={[half - 0.14, 0.96, counter.z]} fill="#e0a84b" />
      {!phone && <Jar at={[half - 0.36, 0.96, counter.z - 0.04]} fill="#d98c5f" />}
      {[0, 0.11, 0.22].map((dx) => <Kulhad key={dx} at={[half - 0.34 + dx, 0.96, front - 0.07]} />)}

      {/* Stall */}
      <Box at={[0, 1.4, wallZ - 0.08]} size={[postX * 2, 2.8, 0.1]} color="#2f4a5c" />
      {[-postX, postX].map((x) => (
        <Box key={x} at={[x, 1.55, wallZ + 0.25]} size={[0.09, 3.1, 0.09]} color={WOOD_DARK} />
      ))}
      <mesh position={[0, phone ? 3.3 : 3.12, wallZ + 0.4]} rotation-x={0.14} castShadow>
        <boxGeometry args={[postX * 2 + 0.4, 0.07, 1.1]} />
        <Mat color="#8c3b2e" />
      </mesh>
      <Sign
        at={[0, phone ? 2.88 : 2.62, wallZ + 0.3]}
        size={phone ? [1.9, 0.5] : [2.3, 0.52]}
        lines={['CHAI PE CHARCHA']} bg="#b5271f" fg="#ffe7ae"
      />
      <Box at={[0, 1.5, wallZ + 0.08]} size={[postX * 1.8, 0.05, 0.22]} color={WOOD} />
      {[-1.25, -1.0, -0.75, 0.75, 1.0, 1.25].map((x, i) => (
        <Jar key={x} at={[x * (phone ? 0.85 : 1), 1.525, wallZ + 0.08]} fill={['#c9772f', '#7f9f4a', '#d8c27a'][i % 3]} />
      ))}
      <Sign at={[phone ? -0.8 : -1.25, 2.05, wallZ]} size={[0.56, 0.42]} lines={['आज नकद', 'कल उधार']} bg="#e8dcc0" fg="#24405c" rz={0.05} />
      <Sign at={[phone ? 0.8 : 1.25, 2.02, wallZ]} size={[0.56, 0.42]} lines={['अदरक', 'इलायची']} bg="#f0b93a" fg="#5a1d12" rz={-0.06} />

      <ShelfRadio at={[phone ? 0.45 : 0.55, 1.65, wallZ + 0.1]} speaking={speaking} still={reducedMotion} />

      {!phone && (
        <group position={[-3.3, 0, -1.6]}>
          <Box at={[0, 1.5, 0]} size={[0.08, 3, 0.08]} color="#252a36" />
          <Box at={[0.22, 2.98, 0]} size={[0.5, 0.06, 0.1]} color="#252a36" />
          <mesh position={[0.42, 2.9, 0]}>
            <sphereGeometry args={[0.09, 12, 10]} />
            <meshBasicMaterial color="#cfe0ff" />
          </mesh>
          <pointLight position={[0.42, 2.8, 0.1]} color="#8fb0ff" intensity={6} distance={6} />
        </group>
      )}

      {/* The customer's table and glass, set back so the radio display does not cover them */}
      <group position={[0, 0, phone ? 0.8 : 0.95]} scale={phone ? [0.75, 1, 0.75] : 1}>
        <mesh position-y={0.42} castShadow receiveShadow>
          <cylinderGeometry args={[0.34, 0.34, 0.06, 28]} />
          <Mat color={WOOD} />
        </mesh>
        <Box at={[0, 0.2, 0]} size={[0.1, 0.4, 0.1]} color={WOOD_DARK} />
        <Glass at={[-0.1, 0.45, 0.05]} />
        <Kulhad at={[0.12, 0.45, -0.04]} />
      </group>

      <Bulb at={[phone ? 0.42 : 0.62, phone ? 2.45 : 2.25, counter.z + 0.1]} still={reducedMotion} />
    </group>
  )
}
