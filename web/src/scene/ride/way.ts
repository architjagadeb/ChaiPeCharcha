import { MathUtils } from 'three'
import { ENTRY, EXIT, GAP, STOPS, stopAt } from '../../config/ride'

/** The auto keeps left, so the road's middle is this far to its right. */
export const LANE = 1.45
/** One piece of tunnel, which is repeated. */
export const PIECE = 12

/** Where the auto is. Written by the ride once a frame, read by everything along the road. */
export const way = {
  d: 0, speed: 0, height: 0, pitch: 0,
  /** Waiting in a tunnel for the next city to arrive: how far it has seemed to go. */
  waiting: false, waited: 0,
  /** 0 on the road, 1 when the view has turned to the landmark. */
  focus: 0,
  /** Cities that can be shown, and those that would not load. */
  ready: new Set<number>(), failed: new Set<number>(),
}

/** The two stops d is between, and how far from one to the other. */
export function between(d: number) {
  const k = MathUtils.clamp((d - stopAt(0)) / GAP, 0, STOPS.length - 1)
  const a = Math.min(STOPS.length - 2, Math.floor(k))
  return { a, b: a + 1, t: k - a }
}

/** Every new city has a tunnel on both sides: its light is painted in, and the tunnel hides the change to the next one's. */
export const tunnelAfter = (i: number) => i >= 0 && i < STOPS.length - 1 && !!(STOPS[i].city || STOPS[i + 1].city)
export const tunnelFrom = (i: number) => stopAt(i) + EXIT
export const tunnelTo = (i: number) => stopAt(i + 1) + ENTRY

/** Each underpass leaves the road lower, and the next city begins at that height. */
const bases = STOPS.map((_, i) => -STOPS.slice(0, i).reduce((sum, s) => sum + (s.city?.ramp[2] ?? 0), 0))
export const baseOf = (i: number) => bases[i]
export function fall(i: number, ahead: number) {
  const ramp = STOPS[i].city?.ramp
  return ramp ? -ramp[2] * MathUtils.smoothstep(ahead, ramp[0], ramp[1]) : 0
}
export function heightAt(d: number) {
  const i = MathUtils.clamp(Math.floor((d - stopAt(0) - ENTRY) / GAP), 0, STOPS.length - 1)
  return bases[i] + fall(i, d - stopAt(i))
}

/** How deep in a tunnel d is: 0 outside, 1 a few metres in. */
export function inside(d: number) {
  if (way.failed.has(MathUtils.clamp(Math.floor((d - stopAt(0) - ENTRY) / GAP), 0, STOPS.length - 1))) return 1
  const i = Math.floor((d - stopAt(0)) / GAP)
  if (!tunnelAfter(i)) return 0
  return MathUtils.smoothstep(d, tunnelFrom(i) - 3, tunnelFrom(i) + 9) * (1 - MathUtils.smoothstep(d, tunnelTo(i) - 9, tunnelTo(i) + 3))
}

if (import.meta.env.DEV) Object.assign(window, { __ride: way })
