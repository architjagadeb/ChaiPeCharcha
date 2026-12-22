import type { Mode } from './layout'

export type SceneId = 'night' | 'rain'

/** One time of day. The street's own light is baked into pictures, so the lights here only fall on the characters. */
export interface Look {
  id: SceneId
  label: string
  /** Where this look's pictures live, under public/street. */
  folder: string
  /** True when the leaves and wires need their own colours, from colours.bin. Otherwise those in street.glb are used. */
  recolour: boolean
  sky: string
  fog: [near: number, far: number]
  ambient: [sky: string, ground: string, intensity: number]
  key: [color: string, intensity: number]
  fill: [color: string, intensity: number]
  /** Size of the glow round the lamps: damp air spreads it. */
  haze: number
  /** How far the leaves blow. */
  wind: number
  rain: boolean
}

export const LOOKS: Record<SceneId, Look> = {
  night: {
    id: 'night', label: 'Late night', folder: '', recolour: false, sky: '#0e1430', fog: [11, 38],
    ambient: ['#7f97d9', '#3b2418', 0.85], key: ['#ffd9ae', 1.5], fill: ['#5d7fe0', 0.9], haze: 1, wind: 1, rain: false,
  },
  rain: {
    id: 'rain', label: 'Rainy evening', folder: 'rain/', recolour: true, sky: '#3a4a60', fog: [11, 46],
    ambient: ['#9db4d6', '#2c2a2b', 1.15], key: ['#ffdcb8', 0.95], fill: ['#7d9fdc', 1.2], haze: 1.35, wind: 1.7, rain: true,
  },
}

const KEY = 'tapri-scene'
export function savedScene(): SceneId {
  try {
    const id = localStorage.getItem(KEY)
    return id && id in LOOKS ? (id as SceneId) : 'night'
  } catch {
    return 'night'
  }
}
export function saveScene(id: SceneId) {
  try { localStorage.setItem(KEY, id) } catch { /* private browsing: just not remembered */ }
}

/** The stall's roof, seen from above, and the edge the rain runs off. Matches blender/street/stall.py. */
export const ROOF: Record<Mode, { halfWidth: number; front: number; back: number; height: number }> = {
  desktop: { halfWidth: 2.05, front: -1.2, back: -2.4, height: 2.88 },
  portrait: { halfWidth: 1.55, front: -1.6, back: -2.8, height: 3.12 },
}

/** The tarpaulins over the benches when it rains, one each side: inner and outer edge, front edge, and the height of the low outer corner. */
export const TARP: Record<Mode, { inner: number; outer: number; front: number; low: number }> = {
  desktop: { inner: 0.6, outer: 2.8, front: 1.9, low: 2.8 },
  portrait: { inner: 0.34, outer: 1.42, front: 1.9, low: 3.72 },
}
