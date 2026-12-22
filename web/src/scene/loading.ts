import { useEffect, useSyncExternalStore } from 'react'
import { CHARACTERS } from '../config/characters'

/*
 * What the loading screen waits for: the street, the stall and everyone at it. A part has arrived once it is in the
 * scene, or once its stand-in is because it could not load. If nothing new arrives for LIMIT the scene opens anyway,
 * so a slow connection gets the whole tapri and a stuck file holds nobody up.
 */
const LIMIT = 20_000
/** Each part's share of the bar: about how many MB its model is. Servers that compress on the way do not say the real size. */
const SHARE = new Map<string, number>([['street', 3.2], ['stall', 0.3], ...CHARACTERS.map((c) => [c.id, 1] as [string, number])])
const TOTAL = [...SHARE.values()].reduce((a, b) => a + b)

const got = new Map<string, number>()
let state = { progress: 0, done: false, late: false }
let timer = 0
const listeners = new Set<() => void>()
const subscribe = (f: () => void) => { listeners.add(f); return () => { listeners.delete(f) } }
function update(change: Partial<typeof state>) {
  state = { ...state, ...change }
  listeners.forEach((f) => f())
}

/** Starts the wait again, each time something arrives. */
function waitOn() {
  window.clearTimeout(timer)
  if (!state.done) timer = window.setTimeout(() => update({ done: true, late: true }), LIMIT)
}

function reach(part: string, share: number) {
  if (share <= (got.get(part) ?? 0)) return
  got.set(part, share)
  let sum = 0
  for (const [name, weight] of SHARE) sum += weight * (got.get(name) ?? 0)
  update({ progress: sum / TOTAL, done: state.done || [...SHARE.keys()].every((name) => got.get(name) === 1) })
}

/** The part is in the scene, or never will be. */
export function arrived(part: string) {
  reach(part, 1)
  waitOn()
}
/** For a loader's progress events. Downloaded is not yet in the scene, so this stops a little short. */
export const downloading = (part: string) => ({ loaded }: ProgressEvent) => {
  reach(part, 0.9 * Math.min(1, loaded / 1e6 / SHARE.get(part)!))
  waitOn()
}

export function startLoading() {
  if (!timer) waitOn()
}

export const useLoading = () => useSyncExternalStore(subscribe, () => state)
/** True for a part still on its way after the scene has opened without it. */
export const useLate = (part: string) => useSyncExternalStore(subscribe, () => state.late && got.get(part) !== 1)

/** Put beside a part inside its Suspense: it mounts when the part does. */
export function Arrived({ part }: { part: string }) {
  useEffect(() => arrived(part), [part])
  return null
}
