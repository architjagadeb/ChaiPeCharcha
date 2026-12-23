/** Who drives past the tapri and when. One list for all of them, so no two are ever on the road together. */
export type Vehicle = 'scooter' | 'alto' | 'van'

/** Metres a second, and how far off to the side a ride starts and ends. The Alto starts far away, so it is heard coming and its song has time to load. */
export const RIDES: Record<Vehicle, { speed: number; from: number }> = {
  scooter: { speed: 5.6, from: 19 },
  alto: { speed: 9.72, from: 47.7 },
  van: { speed: 2.9, from: 20 },
}
export const rideTime = (v: Vehicle) => (RIDES[v].from * 2) / RIDES[v].speed

/** Seconds into the round at which each ride starts, in order. The scooter alternates direction. */
const ROUND = 150
const TIMES: [at: number, who: Vehicle, right: boolean][] = [
  [5, 'scooter', true], [16, 'alto', false], [28, 'scooter', false], [48, 'scooter', true], [68, 'scooter', false],
  [75.5, 'van', false], [91, 'alto', false], [106, 'scooter', true], [124, 'scooter', false],
]

/** The ride under way at a moment, if any: `t` is the seconds since it started, `key` is different for every ride. */
export function rideAt(seconds: number) {
  const round = Math.floor(seconds / ROUND)
  const now = seconds - round * ROUND
  const i = TIMES.findIndex(([at, who]) => now >= at && now < at + rideTime(who))
  if (i < 0) return null
  const [at, who, right] = TIMES[i]
  return { who, right, t: now - at, key: round * TIMES.length + i }
}

/** Told when a ride starts, the dog barks or the parked auto coughs and starts, so sound outside the 3D scene can join in. Not told of rides joined midway. */
export type Noise = Vehicle | 'dog' | 'cough' | 'catch'
const listeners = new Set<(who: Noise) => void>()
export const announce = (who: Noise) => listeners.forEach((f) => f(who))
export function onNoise(listener: (who: Noise) => void) {
  listeners.add(listener)
  return () => { listeners.delete(listener) }
}
