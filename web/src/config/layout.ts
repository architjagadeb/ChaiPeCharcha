import type { Vec3 } from './characters'

export type Mode = 'desktop' | 'portrait'

export interface Layout {
  camera: Vec3
  target: Vec3
  headScale: number
  counter: { z: number; width: number }
  /** Where the glass he pours into stands, as x and z: under the spout at the pour hold. On phone the stove is there, so just behind it. */
  pourGlass: [number, number]
}

export const LAYOUTS: Record<Mode, Layout> = {
  desktop: { camera: [0, 1.75, 4.8], target: [0, 1.05, -0.3], headScale: 1, counter: { z: -1.0, width: 1.9 }, pourGlass: [0.485, -1.072] },
  portrait: { camera: [0, 3.2, 5.2], target: [0, 0.8, -0.2], headScale: 0.9, counter: { z: -1.45, width: 1.2 }, pourGlass: [0.54, -1.575] },
}

export const modeFor = (aspect: number): Mode => (aspect < 1 ? 'portrait' : 'desktop')

const rad = Math.PI / 180
const PHONE_ASPECT = 390 / 844

/** Vertical field of view in degrees. Narrow screens widen it so both benches stay in frame. */
export function fovFor(aspect: number): number {
  if (modeFor(aspect) === 'desktop') {
    if (aspect >= 1.6) return 40
    return (2 * Math.atan((Math.tan(20 * rad) * 1.6) / aspect)) / rad
  }
  const fov = (2 * Math.atan((Math.tan(27 * rad) * PHONE_ASPECT) / aspect)) / rad
  return Math.max(54, fov)
}
