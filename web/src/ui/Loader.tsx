import { useLoading } from '../scene/loading'

const STEPS = ['Patti daal rahe hain…', 'Adrak koot rahe hain…', 'Doodh ubal raha hai…', 'Chai chhan rahi hai…']

/** A kulhad that fills with chai while the tapri loads. It fades away once `open`. */
export function Loader({ open }: { open: boolean }) {
  const { progress } = useLoading()
  const part = open ? 1 : progress
  const percent = Math.round(part * 100)
  return (
    <div className="loader" data-open={open} aria-hidden={open}>
      <svg viewBox="0 0 120 150" aria-hidden="true">
        <defs><clipPath id="kulhad"><path d="M22 52h76l-11 82a8 8 0 0 1-8 7H41a8 8 0 0 1-8-7z" /></clipPath></defs>
        <g className="loader-steam"><path d="M46 40c-8-9 8-14 0-26" /><path d="M60 36c-8-9 8-14 0-26" /><path d="M74 40c-8-9 8-14 0-26" /></g>
        <g clipPath="url(#kulhad)">
          <rect x="20" y="50" width="80" height="94" fill="#4a1f0f" />
          <g className="loader-chai" style={{ transform: `translateY(${(1 - part) * 84}px)` }}>
            <path d="M-40 62q10-5 20 0t20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0V170H-40z" fill="#c98a4b" />
          </g>
          <path d="M22 52h76l-2 13H24z" fill="#f3d3a0" opacity="0.18" />
        </g>
        <path d="M22 52h76l-11 82a8 8 0 0 1-8 7H41a8 8 0 0 1-8-7z" fill="none" stroke="#b5592c" strokeWidth="6" strokeLinejoin="round" />
      </svg>
      <p className="loader-name">Chai Pe Charcha</p>
      <div className="loader-bar" role="progressbar" aria-label="Loading the tapri" aria-valuemin={0} aria-valuemax={100} aria-valuenow={percent}>
        <i style={{ transform: `scaleX(${part})` }} />
      </div>
      <p className="loader-step">{STEPS[Math.min(STEPS.length - 1, Math.floor(part * STEPS.length))]}</p>
    </div>
  )
}
