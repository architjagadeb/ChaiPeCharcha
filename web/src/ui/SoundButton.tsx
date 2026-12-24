import { useEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { createAmbience } from '../audio/ambience'
import { setPlayer } from '../audio/voices'
import type { SceneId } from '../config/scenes'
import { pace } from '../config/ride'
import { onNoise, rideTime } from '../config/traffic'
import { tv } from './tv'
import { useCarSong } from './useCarSong'

const KEY = 'tapri-sound'
const saved = () => { try { return localStorage.getItem(KEY) === 'on' } catch { return false } }

/** Turns the street's sound on and off. Off until pressed; if it was on last time, it returns at the first tap or key. */
export function SoundButton({ scene, music, riding }: { scene: SceneId; music: boolean; riding: boolean }) {
  const [wanted, setWanted] = useState(saved)
  // Browsers allow sound only after the visitor has touched the page
  const [allowed, setAllowed] = useState(false)
  const ambience = useRef<ReturnType<typeof createAmbience> | null>(null)
  const on = wanted && allowed

  useEffect(() => {
    if (allowed) return
    const allow = () => setAllowed(true)
    window.addEventListener('pointerup', allow)
    window.addEventListener('keydown', allow)
    return () => { window.removeEventListener('pointerup', allow); window.removeEventListener('keydown', allow) }
  }, [allowed])
  useEffect(() => {
    if (on) ambience.current ??= createAmbience()
    ambience.current?.set({ on, scene, music, riding })
    if (!on || !riding) return
    const timer = window.setInterval(() => ambience.current?.engine(pace.now), 120)
    return () => window.clearInterval(timer)
  }, [on, scene, music, riding])
  useEffect(() => {
    if (!on) return
    setPlayer((sound, from) => ambience.current!.say(sound, from))
    return () => setPlayer(null)
  }, [on])
  useEffect(() => () => { ambience.current?.close(); ambience.current = null }, [])

  // The Alto brings its own music, unless the radio is on
  const song = useCarSong(on && !music && !riding)
  const { play } = song
  useEffect(() => {
    if (!on || riding) return
    return onNoise((who) => {
      if (who === 'dog') ambience.current?.bark()
      if (who === 'cough' || who === 'catch') ambience.current?.starter(who === 'catch')
      if (who === 'van') ambience.current?.rally(rideTime('van'))
      if (who !== 'alto') return
      const seconds = rideTime('alto')
      const car = ambience.current?.pass(seconds)
      if (!music) play(seconds, () => car?.beat())
    })
  }, [on, music, riding, play])

  const toggle = () => {
    setAllowed(true)
    setWanted(!wanted)
    try { localStorage.setItem(KEY, wanted ? 'off' : 'on') } catch { /* private browsing: just not remembered */ }
  }
  return (
    <>
    {createPortal(<div className="tv" data-on={tv(song.showing)} inert={tv(song.showing) !== 'true'}><div ref={song.screen} /></div>, document.body)}
    <button type="button" className="sound" aria-label="Street sound" title="Street sound" aria-pressed={wanted} onClick={toggle}>
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d={`M4 9.5v5h3.5L12 18.5V5.5L7.5 9.5z${wanted ? 'M15.5 9a4 4 0 0 1 0 6M18 6.5a8 8 0 0 1 0 11' : 'M16 9.5l5 5M21 9.5l-5 5'}`} /></svg>
    </button>
    </>
  )
}
