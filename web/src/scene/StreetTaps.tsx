import { useEffect } from 'react'
import type { Vec3 } from '../config/characters'

/** Where the auto and the vegetable cart stand. Matches blender/street/street.py. */
const PLACES: Record<'auto' | 'cart', { at: Vec3; yaw: number; size: Vec3 }> = {
  auto: { at: [4.6, 0.95, -3.55], yaw: -0.16, size: [3, 1.9, 1.6] },
  cart: { at: [-5.9, 1, -5.2], yaw: 0, size: [2.5, 2, 1.5] },
}

/** Unseen boxes over things baked into the street, so they can be tapped. */
export function StreetTaps({ onAuto, onSeller }: { onAuto: () => void; onSeller: () => void }) {
  useEffect(() => () => { document.body.style.cursor = '' }, [])
  return (['auto', 'cart'] as const).map((place) => (
    <mesh key={place} position={PLACES[place].at} rotation-y={PLACES[place].yaw} onClick={(e) => { e.stopPropagation(); document.body.style.cursor = ''; (place === 'auto' ? onAuto : onSeller)() }}
      onPointerOver={(e) => { e.stopPropagation(); document.body.style.cursor = 'pointer' }} onPointerOut={() => { document.body.style.cursor = '' }}>
      <boxGeometry args={PLACES[place].size} />
      <meshBasicMaterial transparent opacity={0} depthWrite={false} />
    </mesh>
  ))
}
