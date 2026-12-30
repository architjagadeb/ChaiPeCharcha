import { useEffect, useRef, useState, type CSSProperties } from 'react'
import type { PostcardSet } from '../config/postcards'
import { layOut } from './postcardLayout'
import './postcards.css'

const still = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

/** Each city has a folder of its own, so a new one needs only data and art. */
const art = (stop: string, name: string) => `/postcards/${stop}/${name}.webp`
/** Upright screens have their own, taller picture. The same test as in postcards.css. */
const picture = (stop: string, id: string) => art(stop, window.matchMedia('(max-aspect-ratio: 21/20)').matches ? `${id}-tall` : id)
/** Every picture a stop's cards use, to fetch ahead. The paper is shared by all cities. */
export const pictures = (stop: string, set: PostcardSet) => ['/postcards/paper.webp',
  ...['foot', 'corner', 'bird', 'border', 'stamp'].map((name) => art(stop, name)),
  ...set.cards.flatMap((c) => [picture(stop, c.id), art(stop, `mark-${c.id}`)])]

/** Three postcards strung on a thread, one at a time, over the halted auto. */
export function Postcards({ stop, set, onClose }: { stop: string; set: PostcardSet; onClose: () => void }) {
  const [shown, setShown] = useState(0)
  const [landed, setLanded] = useState(0)
  const [open, setOpen] = useState<number | null>(null)
  const [read, setRead] = useState(0)
  const [skipped, setSkipped] = useState(false)
  const [closing, setClosing] = useState(false)
  const [size, setSize] = useState<{ w: number; h: number }>()
  const [tied, setTied] = useState(false) // the last length of thread
  const done = skipped || read === 3
  // The newest card has been read and put back, so the thread goes on by itself
  const goingOn = !skipped && open === null && shown > 0 && shown < 3 && read === shown

  const section = useRef<HTMLElement>(null)
  const page = useRef<HTMLDivElement>(null)
  const fronts = useRef<(HTMLButtonElement | null)[]>([])
  const backs = useRef<(HTMLElement | null)[]>([])
  // What to focus once the next render has taken `inert` off it
  const after = useRef<() => HTMLElement | null>(null)
  useEffect(() => { after.current?.()?.focus({ preventScroll: true }); after.current = null })

  useEffect(() => {
    const seen = new ResizeObserver(() => { const el = page.current; if (el) setSize({ w: el.clientWidth, h: el.clientHeight }) })     // it can fire once more as the page closes
    seen.observe(page.current!)
    return () => seen.disconnect()
  }, [])
  useEffect(() => {
    const timer = setTimeout(() => setShown((s) => Math.max(s, 1)), still() ? 500 : 2600)
    return () => clearTimeout(timer)
  }, [])
  // Not on onClose: it is new on every render, which would start the wait again
  useEffect(() => {
    if (!closing) return
    const timer = setTimeout(onClose, still() ? 150 : 700)
    return () => clearTimeout(timer)
  }, [closing])
  useEffect(() => {
    if (landed && !done && open === null) fronts.current[landed - 1]?.focus({ preventScroll: true })
  }, [landed])
  useEffect(() => {
    if (!goingOn) return
    const timer = setTimeout(() => setShown((s) => s + 1), still() ? 80 : 550)
    return () => clearTimeout(timer)
  }, [goingOn])
  // Not until the third card is out of its way, and then for good
  useEffect(() => { if (done && (skipped || open !== 2)) setTied(true) }, [done, skipped, open])

  const turn = (i: number) => {
    if (i >= landed) return
    after.current = () => backs.current[i]
    setOpen(i)
    setRead((r) => Math.max(r, i + 1))
  }
  const putBack = (i: number) => {
    // Its front is left alone if the next card is coming, which takes the focus when it lands
    after.current = () => (i === shown - 1 && shown < 3 && !skipped ? section.current : fronts.current[i])
    setOpen(null)
  }
  const skip = () => { setSkipped(true); setShown(3); setLanded(3); setOpen(null) }
  const close = () => setClosing(true)

  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (e.key !== 'Escape') return
      e.preventDefault()
      e.stopPropagation()
      if (open !== null) putBack(open)
      else if (!done) skip()
      else close()
    }
    window.addEventListener('keydown', key, true)
    return () => window.removeEventListener('keydown', key, true)
  })

  const hung = size && layOut(size.w, size.h)

  return (
    <section ref={section} className="cards" tabIndex={-1} aria-label={`${set.place}: ${set.line}`} data-stop={stop} style={{ '--border': `url(${art(stop, 'border')})` } as CSSProperties} data-open={open !== null} data-done={done} data-skipped={skipped} data-closing={closing}
      onClick={(e) => { if (open !== null && !(e.target as Element).closest('a, .cards-tools')) putBack(open) }}>
      <div className="cards-grey" />
      <div className="cards-page" ref={page}>
        <div className="cards-paper" aria-hidden="true" />
        <div className="cards-border" aria-hidden />
        <img className="cards-foot" src={art(stop, 'foot')} alt="" />
        {['tl', 'tr'].map((at) => <img key={at} className="cards-corner" data-at={at} src={art(stop, 'corner')} alt="" />)}
        <img className="cards-bird" src={art(stop, 'bird')} alt="" />
        <header className="cards-title"><h2>{set.place}</h2><p>{set.line}</p></header>
        {size && hung && (
          <>
            <svg className="cards-thread" width={size.w} height={size.h} aria-hidden="true">
              {hung.thread.map((d, i) => (
                <g key={i} data-drawn={i < shown || (i === 3 && tied)}>
                  <mask id={`thread-${i}`} maskUnits="userSpaceOnUse" x={-size.w} y={-size.h} width={size.w * 3} height={size.h * 3}><path className="cards-draw" d={d} pathLength={1} /></mask>
                  <g mask={`url(#thread-${i})`}><path className="yarn-shade" d={d} /><path className="yarn" d={d} /><path className="yarn-twist" d={d} /></g>
                </g>
              ))}
            </svg>
            <ol className="cards-list">
              {set.cards.map((card, i) => {
                const { x, y, tilt } = hung.cards[i]
                return (
                  <li key={card.id} className="card" data-in={i < shown} data-landed={i < landed} data-open={open === i} data-next={i === landed - 1 && read < landed} inert={!(i < shown)}
                    style={{ '--x': `${x}px`, '--y': `${y}px`, '--tilt': `${tilt}deg`, '--s': hung.open.scale, '--w': `${hung.open.w}px`, '--h': `${hung.open.h}px` } as CSSProperties}
                    onAnimationEnd={(e) => { if (e.animationName === 'card-drop') setLanded((n) => Math.max(n, i + 1)) }}>
                    <div className="card-turn">
                      <button ref={(el) => { fronts.current[i] = el }} type="button" className="card-front" aria-label={`${card.year}, ${card.title}. ${card.alt}. Turn over`} inert={open === i}
                        onClick={(e) => { if (open === null) { e.stopPropagation(); turn(i) } }}>
                        <img src={picture(stop, card.id)} alt="" draggable={false} />
                      </button>
                      <article ref={(el) => { backs.current[i] = el }} className="card-back" tabIndex={-1} aria-label={card.title} inert={open !== i}>
                        <div className="back-head" aria-hidden="true"><span>Post Card</span><img className="back-stamp" src={art(stop, 'stamp')} alt="" /><img className="back-mark" src={art(stop, `mark-${card.id}`)} alt="" /></div>
                        <header><p>{card.date}</p><h3>{card.title}</h3></header>
                        <p className="card-text">{card.text}</p>
                        <footer><strong>History, not parody.</strong> Sources: {card.sources.map((s, n) => <span key={s.url}>{n > 0 && ', '}<a href={s.url} target="_blank" rel="noreferrer">{s.name}</a></span>)}</footer>
                        {/* Its click bubbles to the section, which puts the card back */}
                        <button type="button" className="back-on sr-only">Go on</button>
                      </article>
                    </div>
                  </li>
                )
              })}
            </ol>
          </>
        )}
        {landed > 0 && read < landed && open === null && !done && <p className="cards-hint" aria-hidden="true">Tap the postcard to turn it over</p>}
        {open === 0 && read === 1 && !done && <p className="cards-hint" data-kind="on" aria-hidden="true">Tap anywhere to go on</p>}
        <div className="cards-tools">
          {!done && <button type="button" className="quiet" onClick={skip}>Skip animation</button>}
          {done && <button type="button" onClick={close}>Close</button>}
        </div>
      </div>
    </section>
  )
}
