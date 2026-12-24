import { useEffect, useState } from 'react'
import { STATION } from '../config/radio'
import { patience, tv } from './tv'
import { useRadio } from './useRadio'

export const MAX_LINE = 70

interface Props {
  speech: { name: string; line: string } | null
  /** Something overheard. Shown the same way, but not read out by screen readers, as nobody asked for it. */
  chatter: { name: string; line: string } | null
  /** Something to try, shown while no song is on. */
  hint: string | null
  /** Pauses the song, as the radio is out of sight. */
  quiet: boolean
  /** Told when a song starts and stops, and whether its video shows, so the scene can make room for it. */
  onSong: (on: boolean, seen: boolean) => void
}

const fit = (line: string) => (line.length > MAX_LINE ? `${line.slice(0, MAX_LINE - 1).trimEnd()}…` : line)

function Icon({ d, solid = false }: { d: string; solid?: boolean }) {
  return <svg viewBox="0 0 24 24" aria-hidden="true" className={solid ? 'solid' : undefined}><path d={d} /></svg>
}

const clock = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`

export function Radio({ speech, chatter, hint, quiet, onSong }: Props) {
  const { screen, state, song, time, toggle, step } = useRadio()
  const on = state === 'playing' || state === 'loading'
  // A browser may refuse to start sound by itself; the video's own button always works.
  const [slow, setSlow] = useState(false)
  useEffect(() => {
    setSlow(false)
    if (state !== 'loading') return
    const timer = window.setTimeout(() => setSlow(true), patience(6000))
    return () => window.clearTimeout(timer)
  }, [state])
  const video = tv(on, slow)
  useEffect(() => onSong(on, video === 'true'), [on, video, onSong])
  useEffect(() => { if (quiet && state === 'playing') toggle() }, [quiet, state, toggle])

  const under = state === 'failed' ? 'Off air. Try again later'
    : state === 'loading' ? (slow ? 'Tap the video to start' : 'Tuning in…')
      : song && state !== 'off' ? song.artist
        : hint ?? 'Old songs, hot chai'

  return (
    <>
    <div className="tv" data-on={video} inert={video !== 'true'}><div ref={screen} /></div>
    <div className="dock">
      <section className="radio" aria-label="Tapri radio" data-mode={speech || chatter ? 'talk' : 'music'} data-playing={state === 'playing'}>
        {!speech && !chatter && (
          <>
            <svg className="radio-disc" viewBox="0 0 48 48" aria-hidden="true">
              <circle cx="24" cy="24" r="24" fill="#17100c" />
              <g fill="none" stroke="#ffffff1c"><circle cx="24" cy="24" r="21.5" /><circle cx="24" cy="24" r="19" /><circle cx="24" cy="24" r="16.5" /></g>
              <circle cx="24" cy="24" r="14" fill="#d9822b" />
              <path d="M17 18h14l-2.4 13h-9.2z" fill="#7a3216" /><path d="M17.4 20h13.2l-.5 2.6H17.9z" fill="#f3d3a0" />
            </svg>
            <div className="radio-track">
              <strong>{song?.title ?? STATION}</strong>
              <span>{under}</span>
              {song && time.of > 0 && (
                <div className="radio-time">
                  <i><b style={{ width: `${Math.min(100, (time.at / time.of) * 100)}%` }} /></i>
                  {clock(time.at)} / {clock(time.of)}
                </div>
              )}
            </div>
            <button type="button" aria-label="Previous song" onClick={() => step(-1)}>
              <Icon d="M15 5l-7 7 7 7" />
            </button>
            <button type="button" className="radio-play" aria-label={state === 'playing' ? 'Pause' : 'Play'} onClick={toggle}>
              <Icon solid d={state === 'playing' ? 'M7 5h4v14H7zM13 5h4v14h-4z' : 'M8 5l12 7-12 7z'} />
            </button>
            <button type="button" aria-label="Next song" onClick={() => step(1)}>
              <Icon d="M9 5l7 7-7 7" />
            </button>
          </>
        )}
        {/* Always mounted, so screen readers announce each new line. */}
        <div className="radio-talk" role="status">
          {speech && <><strong>{speech.name}</strong><span>{fit(speech.line)}</span></>}
        </div>
        {!speech && chatter && <div className="radio-talk"><strong>{chatter.name}</strong><span>{fit(chatter.line)}</span></div>}
      </section>
      <p className="credit">
        made with <span role="img" aria-label="love">❤️</span> by{' '}
        <a href="https://architjagadeb.vercel.app/" target="_blank" rel="noopener">Archit</a>
      </p>
    </div>
    </>
  )
}
