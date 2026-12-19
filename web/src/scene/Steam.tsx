import { useFrame } from '@react-three/fiber'
import { useRef } from 'react'
import type { Group } from 'three'
import type { Vec3 } from '../config/characters'

export function Steam({ at, still }: { at?: Vec3; still: boolean }) {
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
        <mesh key={i} raycast={() => null}>
          <sphereGeometry args={[0.05, 8, 6]} />
          <meshBasicMaterial color="#e8ecf5" transparent opacity={0.22} depthWrite={false} />
        </mesh>
      ))}
    </group>
  )
}
