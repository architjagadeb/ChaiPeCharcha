import { lazy, Suspense, useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { Analytics } from '@vercel/analytics/react'
import { CHARACTERS } from './config/characters'
import { DOG, LINES, OFFERS, pick, RALLY, VOICES } from './config/tapriTalk'
import { FESTIVAL } from './config/festivals'
import { DRIVER } from './config/ride'
import { announce, onNoise } from './config/traffic'
import { say } from './audio/voices'
import { savedScene, saveScene, type SceneId } from './config/scenes'
import { Akhbaar } from './ui/Akhbaar'
import { Debate } from './ui/Debate'
import { ErrorBoundary, Failure } from './ui/ErrorBoundary'
import { Loader } from './ui/Loader'
import { Radio } from './ui/Radio'
import { RideCard } from './ui/RideCard'
import { SceneSwitch } from './ui/SceneSwitch'
import { SoundButton } from './ui/SoundButton'
import { Status } from './ui/Status'
import { loadApi } from './ui/useRadio'
import { useRide } from './ui/useRide'
import { wantsSongs } from './ui/useRideSong'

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
  // A song is on. On phones its video is not shown.
  const [radioOn, setRadioOn] = useState(false)
  const onSong = useCallback((on: boolean, seen: boolean) => { setRadioOn(on); setVideoOn(seen) }, [])
  const [songOn, setSongOn] = useState(false)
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
  const [debating, setDebating] = useState(false)
  const [hasDebated, setHasDebated] = useState(false)
  const openDebate = useCallback(() => { setSpeech(null); setChatter(null); setDebating(true); setHasDebated(true) }, [])
  const closeDebate = useCallback(() => setDebating(false), [])
  const { ride, start, leave, next, skip, again, shown: rideShown, arrived, failed } = useRide()
  const riding = ride !== null
  const [hasRidden, setHasRidden] = useState(false)
  const autoButton = useRef<HTMLButtonElement>(null)
  // A tap wakes the driver, who gets the auto going. A second tap skips that.
  const [waking, setWaking] = useState<'waking' | 'going' | null>(null)
  const setOff = useCallback(() => { setWaking(null); setSpeech(null); setChatter(null); start() }, [start])
  const cameFrom = useRef<HTMLButtonElement>(null)
  const autoSign = useRef<HTMLButtonElement>(null)
  const takeAuto = useCallback(() => {
    if (waking) return setOff()
    cameFrom.current = [autoButton.current, autoSign.current].find((b) => b && b === document.activeElement) ?? null
    void import('./scene/Ride').then((m) => m.fetchAhead(), () => {})
    if (wantsSongs()) void loadApi().catch(() => {})
    setHasRidden(true)
    setSpeech(null)
    setChatter({ name: DRIVER.name, line: DRIVER.start })
    setWaking('waking')
  }, [waking, setOff])
  const onWake = useMemo(() => ({ going: () => setWaking('going'), gone: setOff }), [setOff])
  // Hidden during the ride, so the browser cannot give the focus back to it by itself
  useEffect(() => { if (riding) return () => { cameFrom.current?.focus({ preventScroll: true }) } }, [riding])
  const onRide = useMemo(() => ({ shown: rideShown, arrived, failed }), [rideShown, arrived, failed])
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
  const onReady = useCallback(() => { setReady(true); if (FESTIVAL) setChatter(FESTIVAL.greeting) }, [])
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
    if (!ready || speech || radioOn || riding || waking || debating) return
    if (chatter) {
      const timer = window.setTimeout(() => setChatter(null), replyMs(chatter.line) + 1000)
      return () => window.clearTimeout(timer)
    }
    const timer = window.setInterval(() => {
      if (document.hidden || document.querySelector('.akhbaar, .radio:hover, .radio:focus-within')) return
      const offer = Math.random() < 0.3
      const own = Math.random() < 0.6 ? FESTIVAL : undefined
      const line = pick(offer ? own?.offers ?? OFFERS : own?.voices ?? VOICES, lastVoice.current)
      lastVoice.current = line
      setChatter({ name: offer ? own?.offerName ?? 'Aaj ka offer' : 'Tapri pe charcha', line })
    }, 18000)
    return () => window.clearInterval(timer)
  }, [ready, speech, radioOn, chatter, riding, waking, debating])

  // Said aloud too, if the line has a voice and the street sound is on
  useEffect(() => {
    if (chatter && !radioOn) return say(chatter.line, chatter.name === RALLY.name ? 'van' : chatter.name === DRIVER.name ? 'near' : 'radio')
  }, [chatter, radioOn])

  useEffect(() => {
    if (speech) return say(speech.line, 'near')
  }, [speech])

  // The rally van's promise, once it has come into view
  const busy = useRef(false)
  useEffect(() => { busy.current = Boolean(speech) || radioOn || reading || riding || debating || waking !== null }, [speech, radioOn, reading, riding, debating, waking])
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
    <main data-scene={shown} data-riding={riding} data-debating={debating} data-waking={waking !== null}>
      <h1 className="sr-only">Chai Pe Charcha, a parody chai tapri</h1>
      <ErrorBoundary>
        <Suspense fallback={null}>
          <Scene scene={scene} onScene={onScene} activeId={speech?.id ?? null} focusedId={focusedId} reducedMotion={reducedMotion}
            turn={speech?.turn ?? 0} videoOn={videoOn} onSelect={select} onPaper={openPaper} pets={pets} onPet={petDog} onAuto={takeAuto} onSeller={openDebate} debating={debating} waking={waking !== null} onWake={onWake} ride={ride} onRide={onRide} onReady={onReady} onContextLost={onLost} />
        </Suspense>

        <Loader open={ready} />

        {ready && (
          <>
            <Status />
            <SceneSwitch scene={scene} loading={scene !== shown} onChange={setScene}>
              <SoundButton scene={shown} music={radioOn || songOn} riding={riding} />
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
              <button type="button" onClick={openDebate}>Debate with the vegetable seller</button>
              <button ref={autoButton} type="button" onClick={takeAuto}>Take an auto ride</button>
            </nav>
            <Radio speech={speaker && speech ? { name: speaker.name, line: speech.line } : null} chatter={radioOn ? null : chatter} hint={!hasPicked ? 'Tap anyone to talk' : !hasRead ? 'Akhbaar table pe rakha hai' : !hasDebated ? 'Sabziwale se bahas karke dekho' : !hasRidden ? 'Auto wale ko jagao, ghoomne chalo' : null} quiet={riding} onSong={onSong} />
            {reading && <Akhbaar onClose={closePaper} />}
            {/* On an upright phone the seller is out of the picture, to the left */}
            <button type="button" className="seller-sign" aria-label="Debate with the vegetable seller" onClick={openDebate}>
              <svg viewBox="0 0 12 12" aria-hidden="true"><path d="M8 2L3.5 6 8 10" /></svg><span lang="hi">बहस</span>
            </button>
            {/* And the auto is out of it to the right */}
            <button ref={autoSign} type="button" className="auto-sign" aria-label="Take an auto ride" onClick={takeAuto}>
              <span lang="hi">ऑटो</span><svg viewBox="0 0 12 12" aria-hidden="true"><path d="M4 2l4.5 4L4 10" /></svg>
            </button>
            {debating && <Debate onClose={closeDebate} />}
            <div className="ride-dusk" data-on={waking === 'going'} />
            {ride && <RideCard ride={ride} onNext={next} onSkip={skip} onAgain={again} onLeave={leave} onSound={setSongOn} />}
          </>
        )}
      </ErrorBoundary>
      <Analytics />
    </main>
  )
}
