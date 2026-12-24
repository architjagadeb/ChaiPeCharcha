import { useCallback, useEffect, useRef, useState } from 'react'
import { STOPS } from '../config/ride'
import { patience } from './tv'
import { loadApi, type Player } from './useRadio'

const KEY = 'tapri-ride-song'
const ENDED = 0, PLAYING = 1
const LOUD = 70
/** Milliseconds: a song fading out or in, and the drive out of one city before the next one's song. */
const FADE = 700, BETWEEN = 1800
/** After this long without a sound, the browser is probably waiting for a tap on the video itself. */
const PATIENCE = 7000

/** Whether the visitor wants songs on the ride. */
export const wantsSongs = () => { try { return localStorage.getItem(KEY) !== 'off' } catch { return true } }

/** `off` while there is no video to show. */
export type SongState = 'off' | 'loading' | 'playing' | 'stuck'

/**
 * The song of the city the auto is heading for, from YouTube's own player. One player serves the whole ride. The video
 * is on screen whenever it plays, except on phones: see tv.ts. A song that cannot play is left out and the ride goes on.
 */
export function useRideSong(stop: number, onSound: (on: boolean) => void) {
  const screen = useRef<HTMLDivElement>(null)
  const player = useRef<Player | null>(null)
  const [ready, setReady] = useState(false)
  const [broken, setBroken] = useState(false)
  const [on, setOn] = useState(wantsSongs)
  const [state, setState] = useState<SongState>('off')
  const loaded = useRef(-1)
  const fading = useRef(0)

  const fade = useCallback((from: number, to: number, then?: () => void) => {
    window.clearInterval(fading.current)
    const began = performance.now()
    fading.current = window.setInterval(() => {
      const k = Math.min(1, (performance.now() - began) / FADE)
      player.current?.setVolume(Math.round(from + (to - from) * k))
      if (k < 1) return
      window.clearInterval(fading.current)
      then?.()
    }, 50)
  }, [])

  // Made once, the first time songs are wanted
  useEffect(() => {
    if (!on) return
    let gone = false
    if (!player.current) loadApi().then(({ Player }) => {
      if (gone || !screen.current || screen.current.firstChild) return
      const holder = document.createElement('div')
      screen.current.append(holder)
      const made = new Player(holder, {
        host: 'https://www.youtube-nocookie.com', width: '100%', height: '100%',
        playerVars: { playsinline: 1, rel: 0, origin: window.location.origin },
        events: {
          onReady: () => { player.current = made; setReady(true) },
          onStateChange: ({ data }: { data: number }) => {
            if (data === PLAYING) setState((s) => {
              if (s !== 'playing') fade(0, LOUD)
              return 'playing'
            })
            if (data === ENDED && loaded.current >= 0) made.seekTo(STOPS[loaded.current].song.from, true)
          },
          onError: () => setState('off'),
        },
      })
    }).catch(() => { if (!gone) setBroken(true) })
    return () => { gone = true }
  }, [on, fade])
  useEffect(() => () => { window.clearInterval(fading.current); player.current?.destroy(); player.current = null }, [])

  useEffect(() => {
    const p = player.current
    if (!ready || !p || !on) return
    const begin = () => {
      if (loaded.current === stop) return p.playVideo()
      loaded.current = stop
      const { id, from } = STOPS[stop].song
      setState('loading')
      p.setVolume(0)
      p.loadVideoById({ videoId: id, startSeconds: from })
    }
    if (loaded.current < 0 || loaded.current === stop) { begin(); return }
    // Out of the last city, with its song fading behind
    fade(LOUD, 0, () => { p.pauseVideo(); setState('off') })
    const timer = window.setTimeout(begin, BETWEEN)
    return () => window.clearTimeout(timer)
  }, [ready, on, stop, fade])

  useEffect(() => {
    if (state !== 'loading') return
    const timer = window.setTimeout(() => setState('stuck'), patience(PATIENCE))
    return () => window.clearTimeout(timer)
  }, [state])

  // Quiet while the page is out of sight
  useEffect(() => {
    if (!on || !ready) return
    const look = () => { if (document.hidden) player.current?.pauseVideo(); else if (state !== 'off') player.current?.playVideo() }
    document.addEventListener('visibilitychange', look)
    return () => document.removeEventListener('visibilitychange', look)
  }, [on, ready, state])

  useEffect(() => onSound(state === 'playing'), [state, onSound])
  useEffect(() => () => onSound(false), [onSound])

  const toggle = useCallback(() => {
    try { localStorage.setItem(KEY, on ? 'off' : 'on') } catch { /* private browsing: just not remembered */ }
    if (on) {
      window.clearInterval(fading.current)
      player.current?.pauseVideo()
      setState('off')
    } else if (loaded.current === stop) setState('loading')
    setOn(!on)
  }, [on, stop])

  return { screen, state, on, broken, toggle }
}
