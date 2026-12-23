import { useEffect, useRef, useState } from 'react'
import { DRIVER, END, SHARE, STOPS } from '../config/ride'
import type { RideState } from './useRide'

interface Props { ride: RideState; onNext: () => void; onSkip: () => void; onAgain: () => void; onLeave: () => void }

/** Everything on top of the auto ride: the line of stops, the story at each and the way out. Escape also ends the ride. */
export function RideCard({ ride: { view, to, here }, onNext, onSkip, onAgain, onLeave }: Props) {
  const dialog = useRef<HTMLDialogElement>(null)
  const [ended, setEnded] = useState(false)
  const [note, setNote] = useState('')
  useEffect(() => { dialog.current?.showModal(); dialog.current?.focus() }, [])

  const stop = STOPS[to]
  const last = to === STOPS.length - 1
  const share = async () => {
    const link = `${window.location.origin}/`
    try {
      if (navigator.share) await navigator.share({ ...SHARE, url: link })
      else { await navigator.clipboard.writeText(`${SHARE.text} ${link}`); setNote('Link copy ho gaya') }
    } catch (error) {
      if ((error as Error).name !== 'AbortError') setNote('Share nahi ho paya')
    }
  }
  const again = () => { setEnded(false); setNote(''); onAgain() }

  return (
    <dialog ref={dialog} className="ride" data-view={view} tabIndex={-1} aria-label="Auto ride, Kashmir se Kanyakumari" onClose={onLeave}>
      <ol className="ride-line" aria-label="Stops">
        {STOPS.map((s, i) => <li key={s.id} data-past={i < to || (i === to && here)} aria-current={i === to ? 'step' : undefined}><span>{s.name}</span></li>)}
      </ol>
      <button type="button" className="ride-exit" onClick={() => dialog.current?.close()}>Utar jao</button>

      <section className="ride-card" data-open={here || view === 'loading'}>
        <div role="status">
          {view === 'loading' ? <><h2>{DRIVER.name}</h2><p>{DRIVER.start}</p></>
            : ended ? <><h2>{END.title}</h2><p className="ride-fare">Kiraya: <strong>{END.fare}</strong></p><p>{END.bill}</p></>
              : here ? <><h2>{stop.name} <small>{stop.place}</small></h2><p>{stop.story}</p></>
                : <p>Agla stop: <strong>{stop.name}</strong></p>}
        </div>
        {view === 'loading' ? <div className="ride-wait" aria-hidden="true"><i /></div> : (
          <div className="ride-buttons">
            {ended ? <><button type="button" onClick={share}>Share karo</button><button type="button" className="quiet" onClick={again}>Phir se chalo</button></>
              : !here ? <button type="button" className="quiet" onClick={onSkip}>Seedha pahuncho</button>
                : <button type="button" onClick={last ? () => setEnded(true) : onNext}>{last ? 'Kiraya kitna hua?' : 'Aage chalo'}</button>}
            <span role="status">{note}</span>
          </div>
        )}
        <footer>Parody. Kahaniyan mazaak hain, kisi ka asli bayaan nahi.</footer>
      </section>
    </dialog>
  )
}
