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

function Icon({ d }: { d: string }) {
  return <svg viewBox="0 0 24 24" aria-hidden="true"><path d={d} /></svg>
}

export function Radio({ speech, showHint }: Props) {
  const [index, setIndex] = useState(0)
  const [playing, setPlaying] = useState(false)
  const track = TRACKS[index]
  const step = (by: number) => setIndex((i) => (i + by + TRACKS.length) % TRACKS.length)

  return (
    <section className="radio" aria-label="Tapri radio" data-mode={speech ? 'talk' : 'music'} data-playing={playing}>
      <div className="radio-grille" aria-hidden="true" />
      <div className="radio-glass">
        <div className="radio-dial" aria-hidden="true"><i /></div>
        {!speech && (
          <div className="radio-music">
            <div className="radio-track">
              <strong>{track.title}</strong>
              <span>{showHint ? 'Tap anyone to hear them' : track.artist}</span>
            </div>
            <button type="button" aria-label="Previous track" onClick={() => step(-1)}>
              <Icon d="M6 6h2v12H6zM20 6v12l-10-6z" />
            </button>
            <button type="button" aria-label={playing ? 'Pause' : 'Play'} onClick={() => setPlaying((p) => !p)}>
              <Icon d={playing ? 'M7 5h4v14H7zM13 5h4v14h-4z' : 'M8 5l12 7-12 7z'} />
            </button>
            <button type="button" aria-label="Next track" onClick={() => step(1)}>
              <Icon d="M16 6h2v12h-2zM4 6l10 6-10 6z" />
            </button>
          </div>
        )}
        {/* Always mounted, so screen readers announce each new line. */}
        <div className="radio-talk" role="status">
          {speech && <><strong>{speech.name}</strong><span>{fit(speech.line)}</span></>}
        </div>
      </div>
      <div className="radio-grille" aria-hidden="true" />
    </section>
  )
}
