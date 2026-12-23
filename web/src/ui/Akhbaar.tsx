import { useEffect, useRef, type ReactNode } from 'react'
import { PAPER, todaysEdition, type Art } from '../config/akhbaar'

/** The lead story's picture: black shapes and newsprint dots. */
const ART: Record<Art, ReactNode> = {
  chair: <><path className="dots" d="M10 104h220v26H10z" /><path d="M88 16h64l6 52H82z" /><path className="paper" d="M97 25h46l3 34H94z" /><path d="M76 68h88v14H76zM80 82h9v42h-9zM151 82h9v42h-9zM62 54h16v8H62zM162 54h16v8h-16zM64 62h6v20h-6zM170 62h6v20h-6z" /><path className="paper" d="M106 34h28v5h-28zM112 45h16v5h-16z" /></>,
  washer: <><path className="dots" d="M10 108h220v22H10z" /><path d="M72 12h96v112H72z" /><path className="paper" d="M80 20h80v12H80z" /><circle className="paper" cx="120" cy="78" r="34" /><circle cx="120" cy="78" r="28" /><path className="dots light" d="M94 82q13-10 26 0t26 0a27 27 0 0 1-52 0z" /><path className="paper" d="M106 62l14 6 14-6 6 12-8 3v10h-24V77l-8-3z" /><circle cx="150" cy="26" r="4" /><path d="M86 23h26v6H86z" /></>,
  bridge: <><path className="dots" d="M6 100h228v30H6z" /><path d="M6 56h98l8 7-7 7H6zM22 70h12v44H22zM74 70h12v44H74zM214 56h20v14h-24zM218 70h10v44h-10z" /><path d="M6 52V34h3v18zM30 52V34h3v18zM54 52V34h3v18zM78 52V34h3v18zM6 34h92v3H6z" /><path d="M134 104h62l-10 16h-42zM163 74h3v28h-3zM168 78l20 20h-20z" /></>,
  mic: <><path className="dots" d="M14 18h212v84H14z" /><g><rect x="104" y="14" width="32" height="56" rx="16" /><path d="M94 48h6a20 20 0 0 0 40 0h6a26 26 0 0 1-23 26v32h20v8H97v-8h20V74a26 26 0 0 1-23-26z" /></g><path d="M34 40l34 10-34 10zM34 72l34 2-32 12zM206 40l-34 10 34 10zM206 72l-34 2 32 12z" /></>,
  ballot: <><path className="dots" d="M10 104h220v26H10z" /><path d="M66 62h108v60H66zM58 50h124v14H58z" /><path className="paper" d="M92 55h56v4H92z" /><path d="M98 10h44v45H98z" /><path className="paper" d="M102 14h36v41h-36z" /><path d="M108 30l8 9 16-18-4-4-12 13-4-4z" /><path className="paper" d="M84 80h72v4H84zM84 92h50v4H84z" /></>,
  pump: <><path className="dots" d="M10 108h220v22H10z" /><path d="M78 14h62v106H78zM72 116h74v8H72z" /><path className="paper" d="M86 22h46v30H86z" /><path d="M91 30h6v16h-6zM103 30h11v16h-11zM119 30h9v16h-9z" /><path className="paper" d="M106 34h5v8h-5zM121 34h5v8h-5z" /><path d="M140 62h12c8 0 10 5 10 12v22c0 9 12 9 12 0V54l-14-14 5-5 16 16v46c0 18-26 18-26 0V74c0-4-1-5-5-5h-10z" /></>,
  // A chair alone on a decorated trailer, and those who run after it
  float: <><path className="dots" d="M6 112h228v18H6z" /><path d="M24 84h118v20H24zM142 92h14v4h-14z" /><path className="paper" d="M30 88q8 10 16 0t16 0 16 0 16 0 16 0 16 0 10 0v3q-8 9-16 0t-16 0-16 0-16 0-16 0-16 0-10 0z" /><circle cx="46" cy="108" r="9" /><circle cx="118" cy="108" r="9" /><circle className="paper" cx="46" cy="108" r="3.5" /><circle className="paper" cx="118" cy="108" r="3.5" /><path d="M66 22h34l3 32H63zM58 54h50v8H58zM61 62h6v22h-6zM99 62h6v22h-6zM50 44h9v5h-9zM107 44h9v5h-9zM51 49h4v13h-4zM111 49h4v13h-4z" /><path className="paper" d="M71 28h24l2 20H69z" />{[[168, 0], [192, 5], [215, -2]].map(([x, y]) => <g key={x} transform={`translate(${x} ${70 + y})`}><circle cx="0" cy="0" r="6" /><path d="M-5 7h10l3 20-5 1 6 13-5 2-7-14-9 9-4-4 9-11zM-5 9l-13 4 1 5 13-4z" /></g>)}</>,
  // One line of footprints goes straight; the other cannot decide
  steps: <><path className="dots" d="M10 74h220v50H10z" />{Array.from({ length: 8 }, (_, i) => <g key={i}><path d={`M${22 + i * 24} ${i % 2 ? 26 : 40}q8-6 15 0v5q-7 4-15 0zM${40 + i * 24} ${i % 2 ? 26 : 40}h4v5h-4z`} /></g>)}<path d="M14 58h212v3H14z" />{[[20, 108, -48], [40, 88, -38], [66, 84, 40], [84, 104, 52], [108, 112, -30], [128, 94, -62], [140, 76, 20], [168, 84, 50], [184, 106, 60], [208, 112, -40]].map(([x, y, a]) => <g key={x} transform={`translate(${x} ${y}) rotate(${a})`}><path d="M-9 -3q8-6 15 0v5q-7 4-15 0zM9-3h4v5H9z" /></g>)}</>,
  exam: <><path className="dots" d="M10 108h220v22H10z" /><path d="M72 12h76l20 20v92H72z" /><path className="paper" d="M78 18h66v18h18v82H78z" /><path d="M86 46h66v4H86zM86 58h66v4H86zM86 70h48v4H86zM86 82h66v4H86zM86 28h34v6H86z" /><path d="M148 88h38v32h-38zM155 88v-8a12 12 0 0 1 24 0v8h-6v-8a6 6 0 0 0-12 0v8z" /><circle className="paper" cx="167" cy="102" r="5" /></>,
}

/** Today's front page, opened from the table. Escape, the button or a tap outside puts it back. */
export function Akhbaar({ onClose }: { onClose: () => void }) {
  const dialog = useRef<HTMLDialogElement>(null)
  // Focus goes to the page itself, not the button, so it is read from the top
  useEffect(() => { dialog.current?.showModal(); dialog.current?.focus() }, [])
  const { art, headline, story, briefs, ad } = todaysEdition()
  const date = new Date().toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })
  return (
    <dialog ref={dialog} className="akhbaar" tabIndex={-1} aria-labelledby="akhbaar-lead" onClose={onClose}
      onClick={(e) => { if (e.target === e.currentTarget) e.currentTarget.close() }}>
      <article>
        <button type="button" className="akhbaar-close" aria-label="Put the newspaper back" onClick={() => dialog.current?.close()}>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" /></svg>
        </button>
        <header>
          <p className="akhbaar-name" lang="hi">{PAPER}</p>
          <p className="akhbaar-date"><span>{date}</span><span>Daam: ek cutting chai</span></p>
        </header>
        <section className="akhbaar-lead">
          <h2 id="akhbaar-lead">{headline}</h2>
          <svg viewBox="0 0 240 134" aria-hidden="true">
            <defs><pattern id="newsdots" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="2" cy="2" r="1.15" /></pattern></defs>
            {ART[art]}
          </svg>
          <p>{story}</p>
        </section>
        <ul>
          {briefs.map(([title, line]) => <li key={title}><h3>{title}</h3><p>{line}</p></li>)}
        </ul>
        <aside><small>Vigyapan</small><strong>{ad[0]}</strong><span>{ad[1]}</span></aside>
        <footer>Parody. Sab khabrein jhoothi hain, chai asli hai.</footer>
      </article>
    </dialog>
  )
}
