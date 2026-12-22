import { useEffect, useMemo } from 'react'
import { CanvasTexture, DoubleSide, PlaneGeometry, SRGBColorSpace } from 'three'
import { PAPER, todaysEdition } from '../config/akhbaar'
import type { Mode } from '../config/layout'

/** The tea table's middle, half its width, and the height of its top. Matches blender/street/stall.py. */
const TABLE: Record<Mode, { z: number; radius: number }> = { desktop: { z: 0.95, radius: 0.34 }, portrait: { z: 0.8, radius: 0.255 } }
const TOP = 0.62
const WIDTH = 0.36, LYING = 0.15, BEND = 0.035, HANGING = 0.23

/** Today's front page as seen from a bench: the name and headline can be read, the rest is lines. */
function page() {
  const canvas = document.createElement('canvas')
  canvas.width = 720
  canvas.height = 820
  const g = canvas.getContext('2d')!
  g.fillStyle = '#e9dfc8'
  g.fillRect(0, 0, 720, 820)
  g.fillStyle = '#211a13'
  // The upper part lies on the table; the lower part hangs in view
  const lines = (x: number, y: number, w: number, n: number) => { g.globalAlpha = 0.55; for (let i = 0; i < n; i++) g.fillRect(x, y + i * 14, i === n - 1 ? w * 0.6 : w, 5); g.globalAlpha = 1 }
  g.textAlign = 'center'
  const fitted = (text: string, y: number, size: number, font: string) => {
    g.font = `700 ${size}px ${font}`
    g.font = `700 ${Math.min(size, (size * 640) / g.measureText(text).width)}px ${font}`
    g.fillText(text, 360, y)
  }
  lines(40, 40, 300, 16)
  lines(380, 40, 300, 16)
  g.fillRect(30, 352, 660, 6)
  fitted(PAPER, 470, 118, '"Kohinoor Devanagari", "Noto Sans Devanagari", "Nirmala UI", sans-serif')
  g.fillRect(30, 502, 660, 4)
  const words = todaysEdition().headline.split(' ')
  const half = Math.ceil(words.length / 2)
  fitted(words.slice(0, half).join(' '), 570, 66, 'Georgia, serif')
  fitted(words.slice(half).join(' '), 636, 66, 'Georgia, serif')
  lines(40, 668, 200, 10)
  lines(480, 668, 200, 10)
  g.globalAlpha = 0.75
  g.fillRect(262, 666, 196, 136)
  const texture = new CanvasTexture(canvas)
  texture.colorSpace = SRGBColorSpace
  texture.anisotropy = 8
  return texture
}

/** Folded over the front edge of the tea table. A tap opens it. */
export function Newspaper({ mode, onOpen }: { mode: Mode; onOpen: () => void }) {
  const { z, radius } = TABLE[mode]
  const size = mode === 'portrait' ? 0.86 : 1
  const texture = useMemo(page, [])
  const geometry = useMemo(() => {
    const length = LYING + BEND * (Math.PI / 2) + HANGING
    const plane = new PlaneGeometry(WIDTH, length, 10, 40)
    const p = plane.getAttribute('position')
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), s = length / 2 - p.getY(i)
      const arc = BEND * (Math.PI / 2)
      const wave = 0.004 * Math.sin(x * 21 + s * 9)
      if (s < LYING) p.setXYZ(i, x, 0.006 + Math.abs(wave), s - LYING)
      else if (s < LYING + arc) { const a = (s - LYING) / BEND; p.setXYZ(i, x, 0.006 + BEND * (Math.cos(a) - 1), BEND * Math.sin(a)) }
      else { const d = s - LYING - arc; p.setXYZ(i, x, 0.006 - BEND - d, BEND + wave * 2 + 0.05 * d) }
    }
    plane.computeVertexNormals()
    return plane
  }, [])
  useEffect(() => () => { texture.dispose(); geometry.dispose(); document.body.style.cursor = '' }, [texture, geometry])
  return (
    <group position={[0.02, TOP, z + radius - 0.02]} rotation-y={0.05} scale={size}>
      {[0, 1].map((under) => (
        <mesh key={under} geometry={geometry} position={[under * 0.009, under * -0.003, under * -0.004]} rotation-y={under * -0.03} castShadow={!under} receiveShadow raycast={() => null}>
          <meshStandardMaterial map={under ? null : texture} color={under ? '#d8ccb2' : '#ffffff'} roughness={0.95} side={DoubleSide} />
        </mesh>
      ))}
      {/* Unseen, and larger than the paper so it is easy to tap */}
      <mesh position={[0, -0.09, -0.02]} onClick={(e) => { e.stopPropagation(); onOpen() }}
        onPointerOver={(e) => { e.stopPropagation(); document.body.style.cursor = 'pointer' }} onPointerOut={() => { document.body.style.cursor = '' }}>
        <boxGeometry args={[0.46, 0.4, 0.36]} />
        <meshBasicMaterial transparent opacity={0} depthWrite={false} />
      </mesh>
    </group>
  )
}
