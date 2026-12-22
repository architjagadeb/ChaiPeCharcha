import { useState } from 'react'

export const MAX_LINE = 70

// Placeholders. No audio yet, so the controls only change what is shown.
const TRACKS = [
  { title: 'Raat Ki Chai', artist: 'Placeholder FM' },
  { title: 'Kulhad Blues', artist: 'Placeholder FM' },
  { title: 'Adrak Wali Dhun', artist: 'Placeholder FM' },
]

interface Props {
  speech: { name: string; line: string } | null
  /** Show the tap hint until someone has been picked once. */
  showHint: boolean
}

const fit = (line: string) => (line.length > MAX_LINE ? `${line.slice(0, MAX_LINE - 1).trimEnd()}…` : line)

function Icon({ d, solid = false }: { d: string; solid?: boolean }) {
  return <svg viewBox="0 0 24 24" aria-hidden="true" className={solid ? 'solid' : undefined}><path d={d} /></svg>
}

export function Radio({ speech, showHint }: Props) {
  const [index, setIndex] = useState(0)
  const [playing, setPlaying] = useState(false)
  const track = TRACKS[index]
  const step = (by: number) => setIndex((i) => (i + by + TRACKS.length) % TRACKS.length)

  return (
    <div className="dock">
      <section className="radio" aria-label="Tapri radio" data-mode={speech ? 'talk' : 'music'} data-playing={playing}>
        {!speech && (
          <>
            <svg className="radio-disc" viewBox="0 0 48 48" aria-hidden="true">
              <circle cx="24" cy="24" r="24" fill="#17100c" />
              <g fill="none" stroke="#ffffff1c"><circle cx="24" cy="24" r="21.5" /><circle cx="24" cy="24" r="19" /><circle cx="24" cy="24" r="16.5" /></g>
              <circle cx="24" cy="24" r="14" fill="#d9822b" />
              <path d="M17 18h14l-2.4 13h-9.2z" fill="#7a3216" /><path d="M17.4 20h13.2l-.5 2.6H17.9z" fill="#f3d3a0" />
            </svg>
            <div className="radio-track">
              <strong>{track.title}</strong>
              <span>{showHint ? 'Tap anyone to talk' : track.artist}</span>
            </div>
            <button type="button" aria-label="Previous track" onClick={() => step(-1)}>
              <Icon d="M15 5l-7 7 7 7" />
            </button>
            <button type="button" className="radio-play" aria-label={playing ? 'Pause' : 'Play'} onClick={() => setPlaying((p) => !p)}>
              <Icon solid d={playing ? 'M7 5h4v14H7zM13 5h4v14h-4z' : 'M8 5l12 7-12 7z'} />
            </button>
            <button type="button" aria-label="Next track" onClick={() => step(1)}>
              <Icon d="M9 5l7 7-7 7" />
            </button>
          </>
        )}
        {/* Always mounted, so screen readers announce each new line. */}
        <div className="radio-talk" role="status">
          {speech && <><strong>{speech.name}</strong><span>{fit(speech.line)}</span></>}
        </div>
      </section>
      <p className="credit">
        made with <span role="img" aria-label="love">❤️</span> by{' '}
        <a href="https://architjagadeb.vercel.app/" target="_blank" rel="noopener">Archit</a>
      </p>
    </div>
  )
}
