import { useEffect, useRef, useState, type FormEvent, type ReactNode } from 'react'
import { MAX_LETTERS, prizeFor, SELLER, SHARE, TOPICS, TURNS, type Prize } from '../config/debate'
import { useDebate } from './useDebate'

/** The prizes, drawn in chalk. */
const ART: Record<Prize['art'], ReactNode> = {
  mirch: <><path d="M22 20c10-6 20 0 22 12 2 14 10 24 26 28-22 6-44-4-50-22-2-7-2-14 2-18z" /><path className="leaf" d="M22 20c-2-6-6-10-12-11M16 20c4-4 12-5 16-1" /></>,
  lauki: <><path d="M30 14c9-2 13 5 12 14-1 10 14 12 22 22 9 12 2 26-14 26-20 0-27-16-27-32 0-14-3-27 7-30z" /><path className="leaf" d="M32 14c-1-5 2-9 7-10M30 34c0 12 3 24 14 30" /></>,
  nimbu: <><circle cx="42" cy="42" r="27" /><circle cx="42" cy="42" r="21" /><path className="leaf" d="M42 42V21M42 42l18-10M42 42l18 10M42 42v21M42 42L24 52M42 42L24 32" /></>,
  pyaaz: <><path d="M42 18c4 10 27 14 27 33 0 14-13 21-27 21s-27-7-27-21c0-19 23-23 27-33z" /><path className="leaf" d="M42 18V6M42 18c3-5 6-8 10-9M42 22c-12 14-14 34-6 49M42 22c12 14 14 34 6 49" /></>,
  aloo: <><path d="M14 40c0-14 12-20 24-17s18 12 14 24-16 16-26 12-12-10-12-19z" /><path d="M50 58c4-10 16-12 22-4s2 18-8 19-17-6-14-15z" /><path className="leaf" d="M26 36h1M36 44h1M26 50h1M60 62h1" /></>,
  dhaniya: <><path className="leaf" d="M42 76V40M42 56L26 42M42 56l16-14M36 76l6-14 6 14" /><path d="M42 40c-8-3-10-10-6-15 1-6 11-6 12 0 4 5 2 12-6 15zM26 42c-7 1-12-3-12-9 1-5 8-6 11-2 4 2 4 8 1 11zM58 42c7 1 12-3 12-9-1-5-8-6-11-2-4 2-4 8-1 11z" /></>,
}

/** The seller's slate: topics like a price list, then the argument. The street stays in view beside it. */
export function Debate({ onClose }: { onClose: () => void }) {
  const dialog = useRef<HTMLDialogElement>(null), box = useRef<HTMLTextAreaElement>(null), list = useRef<HTMLOListElement>(null)
  const { ai, sent, topic, said, thinking, turns, over, start, argue, reset } = useDebate()
  const [text, setText] = useState('')
  const [note, setNote] = useState('')
  useEffect(() => { dialog.current?.showModal(); dialog.current?.focus() }, [])
  // Above the keyboard on a phone, which covers the page without making it smaller
  useEffect(() => {
    const seen = window.visualViewport
    if (!seen) return
    const fit = () => dialog.current?.style.setProperty('--keys', `${Math.max(0, Math.round(window.innerHeight - seen.height - seen.offsetTop))}px`)
    seen.addEventListener('resize', fit)
    seen.addEventListener('scroll', fit)
    return () => { seen.removeEventListener('resize', fit); seen.removeEventListener('scroll', fit) }
  }, [])
  useEffect(() => { list.current?.scrollTo({ top: list.current.scrollHeight }) }, [said, thinking, over])

  const chosen = topic && TOPICS.find((t) => t.id === topic.id)!
  const prize = over ? prizeFor(said.filter((s) => s.by === 'you').map((s) => s.text)) : null
  const send = (e?: FormEvent) => {
    e?.preventDefault()
    const line = text.replace(/\s+/g, ' ').trim()
    if (!line || thinking) return
    setText('')
    void argue(line)
    box.current?.focus()
  }
  const share = async (won: Prize) => {
    const link = `${window.location.origin}/`
    try {
      if (navigator.share) await navigator.share({ title: SHARE.title, text: SHARE.text(won), url: link })
      else { await navigator.clipboard.writeText(`${SHARE.text(won)} ${link}`); setNote('Link copy ho gaya') }
    } catch (error) {
      if ((error as Error).name !== 'AbortError') setNote('Share nahi ho paya')
    }
  }
  const again = () => { setText(''); setNote(''); reset(); dialog.current?.focus() }

  return (
    <dialog ref={dialog} className="debate" tabIndex={-1} aria-labelledby="debate-title" onClose={onClose}
      onClick={(e) => { if (e.target === e.currentTarget && !topic) e.currentTarget.close() }}>
      <div className="slate">
        <header>
          <h2 id="debate-title" lang="hi">{SELLER.title}</h2>
          {chosen && <p><strong>{chosen.sides[topic.side]}</strong> vs {chosen.sides[topic.side === 'a' ? 'b' : 'a']}</p>}
          <button type="button" className="debate-close" aria-label="Leave the debate" onClick={() => dialog.current?.close()}>
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" /></svg>
          </button>
        </header>

        {!chosen ? (
          <>
            <p className="debate-invite">{SELLER.invite}</p>
            <ul className="debate-topics">
              {TOPICS.map((t) => (
                <li key={t.id}>
                  <button type="button" onClick={() => start(t.id, 'a')}>{t.sides.a}</button>
                  <span aria-hidden="true">ya</span>
                  <button type="button" onClick={() => start(t.id, 'b')}>{t.sides.b}</button>
                </li>
              ))}
            </ul>
          </>
        ) : (
          <>
            <ol ref={list} className="debate-said" role="log" aria-label="The debate" tabIndex={0}>
              {said.map((s, i) => <li key={i} data-by={s.by}><span className="sr-only">{s.by === 'you' ? 'You: ' : `${SELLER.name}: `}</span>{s.text}</li>)}
              {thinking && <li data-by="him" className="debate-wait">{SELLER.thinking}</li>}
              {prize && (
                <li className="debate-prize">
                  <svg viewBox="0 0 84 84" aria-hidden="true">{ART[prize.art]}</svg>
                  <div><h3>{SELLER.verdict}: {prize.name}</h3><p>{prize.verdict}</p></div>
                </li>
              )}
            </ol>
            {prize ? (
              <div className="debate-end">
                <button type="button" onClick={() => share(prize)}>Share karo</button>
                <button type="button" className="quiet" onClick={again}>{SELLER.again}</button>
                <span role="status">{note}</span>
              </div>
            ) : (
              <form onSubmit={send}>
                <textarea ref={box} autoFocus rows={2} value={text} maxLength={MAX_LETTERS} placeholder={SELLER.placeholder} aria-label={SELLER.placeholder}
                  onChange={(e) => setText(e.target.value)}
                  onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) send(e) }} />
                <button type="submit" disabled={thinking || !text.trim() || ai === null}>{SELLER.say}</button>
                <small>Daleel {Math.min(TURNS, turns + (thinking ? 0 : 1))} / {TURNS}<span>{text.length > MAX_LETTERS - 60 ? `${MAX_LETTERS - text.length} akshar bache` : ''}</span></small>
              </form>
            )}
          </>
        )}
        <footer>{ai === false && !sent ? SELLER.written : SELLER.ai}</footer>
      </div>
    </dialog>
  )
}
