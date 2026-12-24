import { useCallback, useEffect, useRef, useState } from 'react'
import { CAR_SONG } from '../config/radio'
import { loadApi, type Player } from './useRadio'

const PLAYING = 1
/** If the song has not started by now the car is nearly here, so do without it. */
const PATIENCE = 3600
/** Seconds the song is heard: fading in, loudest as the car passes, fading out. The time before that is for loading. */
const HEARD = 6.6

/**
 * A few seconds of the car's song, from YouTube's own player. The video is on screen whenever it plays, except
 * on phones: see tv.ts. Nothing is loaded until `on`, and it falls silent at once when `on` ends.
 */
export function useCarSong(on: boolean) {
  const screen = useRef<HTMLDivElement>(null)
  const player = useRef<Player | null>(null)
  const making = useRef(false)
  const stopNow = useRef<() => void>(() => {})
  const [showing, setShowing] = useState(false)

  useEffect(() => {
    if (!on || making.current) return
    making.current = true
    loadApi().then(({ Player }) => {
      if (!screen.current) return
      const holder = document.createElement('div')
      screen.current.replaceChildren(holder)
      const made = new Player(holder, {
        host: 'https://www.youtube-nocookie.com', width: '100%', height: '100%', videoId: CAR_SONG.id,
        playerVars: { start: CAR_SONG.from, playsinline: 1, rel: 0, origin: window.location.origin },
        events: {
          onReady: () => {
            // Wait, silent, on the exact second. Seeking a video that has not been played yet would start it, hence the pause.
            made.setVolume(0)
            made.seekTo(CAR_SONG.from, true)
            made.pauseVideo()
            player.current = made
          },
          onError: () => { player.current = null; stopNow.current() },
        },
      })
    }).catch(() => { making.current = false })
  }, [on])
  useEffect(() => () => { stopNow.current(); player.current?.destroy(); player.current = null; making.current = false }, [])

  useEffect(() => {
    if (!on) return
    const hide = () => { if (document.hidden) stopNow.current() }
    document.addEventListener('visibilitychange', hide)
    return () => { document.removeEventListener('visibilitychange', hide); stopNow.current() }
  }, [on])

  /** Plays during a pass of `seconds`, loudest in the middle. Calls `onMissed` if the song did not start in time. */
  const play = useCallback((seconds: number, onMissed: () => void) => {
    const p = player.current
    if (!p) return onMissed()
    stopNow.current()
    setShowing(true)
    p.setVolume(0)
    p.seekTo(CAR_SONG.from, true)
    p.playVideo()
    const began = performance.now()
    let started = false
    let heard = false
    const timer = window.setInterval(() => {
      const gone = performance.now() - began
      const near = 1 - Math.abs(gone / 1000 - seconds / 2) / (HEARD / 2)
      if (near < 0 && gone > seconds * 500) return stopNow.current()
      started ||= p.getPlayerState() === PLAYING
      if (gone > PATIENCE && !started) { stopNow.current(); return onMissed() }
      if (near < 0 || !started) return
      if (!heard) {
        // It has been running silently while it loaded: back to the exact second
        heard = true
        p.seekTo(CAR_SONG.from, true)
      }
      p.setVolume(Math.round(100 * Math.min(1, near * 1.5) ** 1.4))
    }, 60)
    stopNow.current = () => {
      window.clearInterval(timer)
      stopNow.current = () => {}
      p.pauseVideo()
      setShowing(false)
    }
  }, [])
  return { screen, showing, play }
}
