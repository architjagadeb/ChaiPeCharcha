import { useEffect } from 'react'

/** Unseen boxes over things baked into the street, so they can be tapped. The place matches blender/street/street.py. */
export function StreetTaps({ onAuto }: { onAuto: () => void }) {
  useEffect(() => () => { document.body.style.cursor = '' }, [])
  return (
    <mesh position={[4.6, 0.95, -3.55]} rotation-y={-0.16} onClick={(e) => { e.stopPropagation(); document.body.style.cursor = ''; onAuto() }}
      onPointerOver={(e) => { e.stopPropagation(); document.body.style.cursor = 'pointer' }} onPointerOut={() => { document.body.style.cursor = '' }}>
      <boxGeometry args={[3, 1.9, 1.6]} />
      <meshBasicMaterial transparent opacity={0} depthWrite={false} />
    </mesh>
  )
}
