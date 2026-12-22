import type { ReactNode } from 'react'
import { LOOKS, type SceneId } from '../config/scenes'

const ICONS: Record<SceneId, string> = {
  night: 'M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z',
  rain: 'M7 15a4 4 0 0 1-.4-8A5.5 5.5 0 0 1 17 6.5a4.2 4.2 0 0 1 .5 8.5M8 18l-1 3M12.5 17l-1 3M17 18l-1 3',
  winter: 'M12 3v2.5M4.5 6.5l1.8 1.8M19.5 6.5l-1.8 1.8M7 14a5 5 0 0 1 10 0M3 14h1M20 14h1M4 18h16M8 21.5h8',
}

interface Props { scene: SceneId; loading: boolean; onChange: (scene: SceneId) => void; children?: ReactNode }

/** Changes the time of day. `children` sit beside the buttons, in the same pill. */
export function SceneSwitch({ scene, loading, onChange, children }: Props) {
  return (
    <div className="scenes" aria-busy={loading}>
      <div role="group" aria-label="Time of day">
      {Object.values(LOOKS).map(({ id, label }) => (
        <button key={id} type="button" aria-label={label} title={label} aria-pressed={scene === id} onClick={() => onChange(id)}>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d={ICONS[id]} /></svg>
        </button>
      ))}
      </div>
      {children}
    </div>
  )
}
