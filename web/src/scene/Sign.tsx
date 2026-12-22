import { useEffect, useMemo } from 'react'
import type { Vec3 } from '../config/characters'
import { signTexture } from './textures'

/** `glow` is how much the sign shows without light on it. */
export function Sign({ at, size, lines, bg, fg, rz = 0, glow = 0.28 }: { at: Vec3; size: [number, number]; lines: string[]; bg: string; fg: string; rz?: number; glow?: number }) {
  const key = lines.join('|')
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const map = useMemo(() => signTexture(lines, bg, fg, 512, Math.round((512 * size[1]) / size[0])), [key, bg, fg, size[0], size[1]])
  useEffect(() => () => map.dispose(), [map])
  return (
    <mesh position={at} rotation-z={rz}>
      <planeGeometry args={size} />
      <meshStandardMaterial map={map} emissiveMap={map} emissive="#ffffff" emissiveIntensity={glow} roughness={0.9} />
    </mesh>
  )
}
