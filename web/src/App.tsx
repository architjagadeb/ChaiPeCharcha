import { lazy, Suspense, useCallback, useEffect, useRef, useState } from 'react'
import { CHARACTERS } from './config/characters'
import { DOG, LINES, OFFERS, pick, RALLY, VOICES } from './config/tapriTalk'
import { announce, onNoise } from './config/traffic'
import { savedScene, saveScene, type SceneId } from './config/scenes'
import { Akhbaar } from './ui/Akhbaar'
import { ErrorBoundary, Failure } from './ui/ErrorBoundary'
import { Radio } from './ui/Radio'
import { SceneSwitch } from './ui/SceneSwitch'
import { SoundButton } from './ui/SoundButton'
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
  const [speech, setSpeech] = useState<{ id: string; line: string; turn: number } | null>(null)
  // Voices and joke offers heard while nobody has been picked.
  const [chatter, setChatter] = useState<{ name: string; line: string } | null>(null)
  const [focusedId, setFocusedId] = useState<string | null>(null)
  const [videoOn, setVideoOn] = useState(false)
  // The dog answers on the radio, unless a song or a person has it
  const [pets, setPets] = useState(0)
  const lastBark = useRef<string>(undefined)
  const petDog = useCallback(() => {
    announce('dog')
    setPets((n) => n + 1)
    lastBark.current = pick(DOG.lines, lastBark.current)
    setSpeech(null)
    setChatter({ name: DOG.name, line: lastBark.current })
  }, [])
  const [reading, setReading] = useState(false)
  const [hasRead, setHasRead] = useState(false)
  const openPaper = useCallback(() => { setReading(true); setHasRead(true) }, [])
  const closePaper = useCallback(() => setReading(false), [])
  // The scene asked for, and the one on show: a new one takes a moment to load.
  const [scene, setScene] = useState<SceneId>(savedScene)
  const [shown, setShown] = useState(scene)
  const onScene = useCallback((id: SceneId) => { setScene(id); setShown(id); saveScene(id) }, [])
  const reducedMotion = useReducedMotion()

  const lastVoice = useRef<string>(undefined)
  const lastLine = useRef<Record<string, string>>({})
  const select = useCallback((id: string | null) => {
    if (id) setHasPicked(true)
    setChatter(null)
    setSpeech((prev) => {
      const who = CHARACTERS.find((c) => c.id === id)
      if (!who) return null
      const line = pick([who.line, ...(LINES[who.id] ?? [])], lastLine.current[who.id])
      return { id: who.id, line, turn: (prev?.turn ?? 0) + 1 }
    })
  }, [])
  const [hasPicked, setHasPicked] = useState(false)
  const onReady = useCallback(() => setReady(true), [])
  const onLost = useCallback(() => setLost(true), [])

  useEffect(() => {
    if (!speech) return
    const { id, line } = speech
    lastLine.current[id] = line
    const timer = window.setTimeout(() => setSpeech(null), replyMs(line))
    return () => window.clearTimeout(timer)
  }, [speech])

  // Someone at the tapri says something every so often. Not over a song, and not while the radio is being used.
  useEffect(() => {
    if (!ready || speech || videoOn) return
    if (chatter) {
      const timer = window.setTimeout(() => setChatter(null), replyMs(chatter.line) + 1000)
      return () => window.clearTimeout(timer)
    }
    const timer = window.setInterval(() => {
      if (document.hidden || document.querySelector('.akhbaar, .radio:hover, .radio:focus-within')) return
      const offer = Math.random() < 0.3
      const line = pick(offer ? OFFERS : VOICES, lastVoice.current)
      lastVoice.current = line
      setChatter({ name: offer ? 'Aaj ka offer' : 'Tapri pe charcha', line })
    }, 18000)
    return () => window.clearInterval(timer)
  }, [ready, speech, videoOn, chatter])

  // The rally van's promise, once it has come into view
  const busy = useRef(false)
  useEffect(() => { busy.current = Boolean(speech) || videoOn || reading }, [speech, videoOn, reading])
  const lastPromise = useRef<string>(undefined)
  useEffect(() => {
    let timer = 0
    const stop = onNoise((who) => {
      if (who !== 'van') return
      timer = window.setTimeout(() => {
        if (busy.current || document.hidden || document.querySelector('.radio:hover, .radio:focus-within')) return
        lastPromise.current = pick(RALLY.lines, lastPromise.current)
        setChatter({ name: RALLY.name, line: lastPromise.current })
      }, 4500)
    })
    return () => { stop(); window.clearTimeout(timer) }
  }, [])

  if (!webgl) return <Failure message="This experience needs WebGL 2. Try an up-to-date browser with hardware acceleration on." />
  if (lost) return <Failure message="The graphics context was lost. Reload to reopen the tapri." />

  const speaker = CHARACTERS.find((c) => c.id === speech?.id)

  return (
    <main data-scene={shown}>
      <h1 className="sr-only">Chai Pe Charcha, a parody chai tapri</h1>
      <ErrorBoundary>
        <Suspense fallback={null}>
          <Scene scene={scene} onScene={onScene} activeId={speech?.id ?? null} focusedId={focusedId} reducedMotion={reducedMotion}
            turn={speech?.turn ?? 0} videoOn={videoOn} onSelect={select} onPaper={openPaper} pets={pets} onPet={petDog} onReady={onReady} onContextLost={onLost} />
        </Suspense>

        {!ready && <div className="notice" role="status">Chai is brewing…</div>}

        {ready && (
          <>
            <Status />
            <p className="parody">Parody · jokes, not real quotes</p>
            <SceneSwitch scene={scene} loading={scene !== shown} onChange={setScene}>
              <SoundButton scene={shown} music={videoOn} />
            </SceneSwitch>
            <nav aria-label="People at the tapri">
              {CHARACTERS.map((c) => (
                <button key={c.id} type="button" onClick={() => select(c.id)}
                  onFocus={(e) => setFocusedId(e.target.matches(':focus-visible') ? c.id : null)}
                  onBlur={() => setFocusedId(null)}>
                  Talk to {c.name}
                </button>
              ))}
              <button type="button" onClick={petDog}>Pat the dog</button>
              <button type="button" onClick={openPaper}>Read the newspaper</button>
            </nav>
            <Radio speech={speaker && speech ? { name: speaker.name, line: speech.line } : null} chatter={videoOn ? null : chatter} hint={!hasPicked ? 'Tap anyone to talk' : !hasRead ? 'Akhbaar table pe rakha hai' : null} onScreen={setVideoOn} />
            {reading && <Akhbaar onClose={closePaper} />}
          </>
        )}
      </ErrorBoundary>
    </main>
  )
}
