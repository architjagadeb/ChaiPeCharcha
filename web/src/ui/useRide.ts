import { useCallback, useMemo, useState } from 'react'
import { STOPS } from '../config/ride'

/** `loading` until the scenery is in, `plain` if it could not load: then the stories show without it. */
export type RideView = 'loading' | 'shown' | 'plain'
export interface RideState {
  view: RideView
  /** The stop the auto is going to or standing at. */
  to: number
  /** Standing at it. */
  here: boolean
  /** Goes up each time the rest of the way is to be skipped. */
  skips: number
}

/** Where the auto ride has got to. Null while nobody is on it. */
export function useRide() {
  const [ride, setRide] = useState<RideState | null>(null)
  const change = useCallback((f: (r: RideState) => RideState) => setRide((r) => r && f(r)), [])
  const actions = useMemo(() => ({
    start: () => setRide({ view: 'loading', to: 0, here: false, skips: 0 }),
    leave: () => setRide(null),
    again: () => change((r) => ({ ...r, to: 0, here: r.view === 'plain', skips: r.skips })),
    next: () => change((r) => (r.here ? { ...r, to: Math.min(STOPS.length - 1, r.to + 1), here: r.view === 'plain' } : r)), // two taps at once do not pass a city by
    skip: () => change((r) => ({ ...r, skips: r.skips + 1 })),
    arrived: (stop: number) => change((r) => (r.to === stop ? { ...r, here: true } : r)),
    shown: () => change((r) => ({ ...r, view: 'shown' })),
    failed: () => change((r) => ({ ...r, view: 'plain', here: true })),
  }), [change])
  return { ride, ...actions }
}
