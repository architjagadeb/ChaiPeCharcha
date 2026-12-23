import { useCallback, useEffect, useRef, useState } from 'react'
import { describe, PLAYLIST } from '../config/radio'

/* YouTube's own player, driven by our buttons. Nothing is loaded from YouTube until someone presses one. */
export interface Player {
  playVideo(): void
  pauseVideo(): void
  loadVideoById(video: { videoId: string; startSeconds: number }): void
  nextVideo(): void
  previousVideo(): void
  setLoop(on: boolean): void
  seekTo(seconds: number, allowSeekAhead: boolean): void
  setVolume(percent: number): void
  getCurrentTime(): number
  getPlayerState(): number
  getDuration(): number
  getVideoData(): { video_id: string; title: string; author: string }
  destroy(): void
}
interface Api { Player: new (el: HTMLElement, options: object) => Player }
declare global { interface Window { YT?: Api; onYouTubeIframeAPIReady?: () => void } }

let api: Promise<Api> | undefined
export function loadApi() {
  api ??= new Promise<Api>((resolve, reject) => {
    window.onYouTubeIframeAPIReady = () => resolve(window.YT!)
    const script = document.createElement('script')
    script.src = 'https://www.youtube.com/iframe_api'
    script.onerror = () => { script.remove(); api = undefined; reject(new Error('YouTube did not load')) }
    document.head.append(script)
  })
  return api
}

const PLAYING = 1, PAUSED = 2
/** Songs in a row that would not play before giving up. */
const MAX_FAILS = 5

export type RadioState = 'off' | 'loading' | 'playing' | 'paused' | 'failed'

export function useRadio() {
  /** The element that holds the video. */
  const screen = useRef<HTMLDivElement>(null)
  const player = useRef<Player | null>(null)
  const starting = useRef(false)
  const fails = useRef(0)
  const [state, setState] = useState<RadioState>('off')
  const [song, setSong] = useState<{ title: string; artist: string } | null>(null)
  const [time, setTime] = useState({ at: 0, of: 0 })

  const start = useCallback(async () => {
    if (starting.current) return
    starting.current = true
    setState('loading')
    try {
      const { Player } = await loadApi()
      if (!screen.current) return
      const holder = document.createElement('div')
      screen.current.replaceChildren(holder)
      const made = new Player(holder, {
        host: 'https://www.youtube-nocookie.com', width: '100%', height: '100%',
        playerVars: { listType: 'playlist', list: PLAYLIST, playsinline: 1, rel: 0, origin: window.location.origin },
        events: {
          onReady: () => { player.current = made; made.setLoop(true); made.playVideo() },
          onStateChange: ({ data }: { data: number }) => {
            const { video_id, title, author } = made.getVideoData()
            if (video_id) setSong(describe(video_id, title, author))
            if (data === PLAYING) { fails.current = 0; setState('playing') }
            if (data === PAUSED) setState('paused')
          },
          onError: () => {
            if (++fails.current < MAX_FAILS) made.nextVideo()
            else { made.pauseVideo(); setState('failed') }
          },
        },
      })
    } catch {
      setState('failed')
    } finally {
      if (!player.current) starting.current = false
    }
  }, [])

  useEffect(() => () => { player.current?.destroy(); player.current = null; starting.current = false }, [])

  useEffect(() => {
    if (state !== 'playing') return
    const timer = window.setInterval(() => {
      const p = player.current
      if (p) setTime({ at: p.getCurrentTime(), of: p.getDuration() })
    }, 500)
    return () => window.clearInterval(timer)
  }, [state])

  const toggle = useCallback(() => {
    const p = player.current
    if (!p) return void start()
    if (state === 'playing') p.pauseVideo()
    else { fails.current = 0; setState('loading'); p.playVideo() }
  }, [start, state])

  const step = useCallback((by: 1 | -1) => {
    const p = player.current
    if (!p) return void start()
    fails.current = 0
    setState('loading')
    if (by > 0) p.nextVideo()
    else p.previousVideo()
  }, [start])

  return { screen, state, song, time, toggle, step }
}
