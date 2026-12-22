import { lazy, Suspense, useCallback, useEffect, useState } from 'react'
import { CHARACTERS } from './config/characters'
import { savedScene, saveScene, type SceneId } from './config/scenes'
import { ErrorBoundary, Failure } from './ui/ErrorBoundary'
import { Radio } from './ui/Radio'
import { SceneSwitch } from './ui/SceneSwitch'
import { Status } from './ui/Status'

// Three.js is split out so the loading screen paints first.
const Scene = lazy(() => import('./scene/Scene'))

/** Longer lines stay longer, always between 3 and 6 seconds. */
const replyMs = (line: string) => Math.min(6000, Math.max(3000, 2200 + line.length * 55))

function hasWebGL(): boolean {
  try {
    const gl = document.createElement('canvas').getContext('webgl2')
    gl?.getExtension('WEBGL_lose_context')?.loseContext()
    return Boolean(gl)
  } catch {
    return false
  }
}

function useReducedMotion(): boolean {
  const query = '(prefers-reduced-motion: reduce)'
  const [reduced, setReduced] = useState(() => window.matchMedia(query).matches)
  useEffect(() => {
    const media = window.matchMedia(query)
    const update = () => setReduced(media.matches)
    media.addEventListener('change', update)
    return () => media.removeEventListener('change', update)
  }, [])
  return reduced
}

export default function App() {
  const [webgl] = useState(hasWebGL)
  const [ready, setReady] = useState(false)
  const [lost, setLost] = useState(false)
  // `turn` restarts the timer when the same character is picked again.
  const [speech, setSpeech] = useState<{ id: string; turn: number } | null>(null)
  const [focusedId, setFocusedId] = useState<string | null>(null)
  const [videoOn, setVideoOn] = useState(false)
  // The scene asked for, and the one on show: a new one takes a moment to load.
  const [scene, setScene] = useState<SceneId>(savedScene)
  const [shown, setShown] = useState(scene)
  const onScene = useCallback((id: SceneId) => { setScene(id); setShown(id); saveScene(id) }, [])
  const reducedMotion = useReducedMotion()

  const select = useCallback((id: string | null) => {
    if (id) setHasPicked(true)
    setSpeech((prev) => (id ? { id, turn: (prev?.turn ?? 0) + 1 } : null))
  }, [])
  const [hasPicked, setHasPicked] = useState(false)
  const onReady = useCallback(() => setReady(true), [])
  const onLost = useCallback(() => setLost(true), [])

  useEffect(() => {
    if (!speech) return
    const line = CHARACTERS.find((c) => c.id === speech.id)?.line ?? ''
    const timer = window.setTimeout(() => setSpeech(null), replyMs(line))
    return () => window.clearTimeout(timer)
  }, [speech])

  if (!webgl) return <Failure message="This experience needs WebGL 2. Try an up-to-date browser with hardware acceleration on." />
  if (lost) return <Failure message="The graphics context was lost. Reload to reopen the tapri." />

  const speaker = CHARACTERS.find((c) => c.id === speech?.id)

  return (
    <main>
      <h1 className="sr-only">Chai Pe Charcha, a parody chai tapri</h1>
      <ErrorBoundary>
        <Suspense fallback={null}>
          <Scene scene={scene} onScene={onScene} activeId={speech?.id ?? null} focusedId={focusedId} reducedMotion={reducedMotion}
            turn={speech?.turn ?? 0} videoOn={videoOn} onSelect={select} onReady={onReady} onContextLost={onLost} />
        </Suspense>

        {!ready && <div className="notice" role="status">Chai is brewing…</div>}

        {ready && (
          <>
            <Status />
            <p className="parody">Parody · placeholder lines, not real quotes</p>
            <SceneSwitch scene={scene} loading={scene !== shown} onChange={setScene} />
            <nav aria-label="People at the tapri">
              {CHARACTERS.map((c) => (
                <button key={c.id} type="button" onClick={() => select(c.id)}
                  onFocus={(e) => setFocusedId(e.target.matches(':focus-visible') ? c.id : null)}
                  onBlur={() => setFocusedId(null)}>
                  Talk to {c.name}
                </button>
              ))}
            </nav>
            <Radio speech={speaker ?? null} showHint={!hasPicked} onScreen={setVideoOn} />
          </>
        )}
      </ErrorBoundary>
    </main>
  )
}
