import { useFrame } from '@react-three/fiber'
import { useRef, type ReactNode } from 'react'
import type { Group } from 'three'
import { LANE, way } from './way'

/** Moves the country past the auto, which stands still at the origin. A thing at d metres along the road stands at z = -d in here. */
export function Slide({ children }: { children: ReactNode }) {
  const group = useRef<Group>(null)
  useFrame(() => group.current!.position.set(LANE, -way.height, way.d))
  return <group ref={group}>{children}</group>
}
