import type { SceneId } from '../config/scenes'
import type { From } from './voices'

/*
 * The sound of the street, made in code so there is nothing to download or license. Steady sounds (rain, wind,
 * traffic, the kettle) are filtered noise; the rest (crickets, birds, drips, glasses, horns, thunder) are short
 * notes played now and then. Each scene is a mix of the two.
 */
type Bed = 'rain' | 'roof' | 'wind' | 'traffic' | 'kettle'
type Event = 'cricket' | 'bird' | 'drip' | 'glass' | 'horn' | 'thunder'

const BEDS: Record<Bed, { type: BiquadFilterType; hz: number; q: number; sway: number }> = {
  rain: { type: 'highpass', hz: 1400, q: 0.4, sway: 0.12 },
  roof: { type: 'bandpass', hz: 620, q: 0.8, sway: 0.25 },
  wind: { type: 'bandpass', hz: 320, q: 0.9, sway: 0.6 },
  traffic: { type: 'lowpass', hz: 170, q: 0.5, sway: 0.4 },
  kettle: { type: 'bandpass', hz: 3600, q: 1.6, sway: 0.35 },
}

/** Loudness of each steady sound, and the usual seconds between one short sound and the next. */
const MIXES: Record<SceneId, { beds: Partial<Record<Bed, number>>; events: Partial<Record<Event, number>> }> = {
  night: { beds: { traffic: 0.5, wind: 0.05, kettle: 0.018 }, events: { cricket: 1.1, glass: 7, horn: 26 } },
  rain: { beds: { rain: 0.11, roof: 0.2, traffic: 0.3, kettle: 0.015 }, events: { drip: 0.5, glass: 9, thunder: 24, horn: 38 } },
  winter: { beds: { wind: 0.13, traffic: 0.38, kettle: 0.028 }, events: { bird: 2.4, glass: 6, horn: 20 } },
}

const LOUD = 0.7
/** Under music, so the song stays in front. */
const QUIET = 0.22
/** Under a voice, as a share of what it was. */
const HUSHED = 0.4

export function createAmbience() {
  const ctx = new AudioContext()
  const master = ctx.createGain()
  master.gain.value = 0
  const limiter = ctx.createDynamicsCompressor()
  master.connect(limiter).connect(ctx.destination)

  const noise = ctx.createBuffer(1, ctx.sampleRate * 6, ctx.sampleRate)
  const samples = noise.getChannelData(0)
  for (let i = 0; i < samples.length; i++) samples[i] = Math.random() * 2 - 1

  const beds = Object.fromEntries((Object.keys(BEDS) as Bed[]).map((name) => {
    const { type, hz, q, sway } = BEDS[name]
    const source = new AudioBufferSourceNode(ctx, { buffer: noise, loop: true, playbackRate: 0.85 + Math.random() * 0.3 })
    const filter = new BiquadFilterNode(ctx, { type, frequency: hz, Q: q })
    // A slow swell, so the noise never sounds like a machine
    const swell = new GainNode(ctx, { gain: 1 })
    const slow = new OscillatorNode(ctx, { frequency: 0.05 + Math.random() * 0.08 })
    slow.connect(new GainNode(ctx, { gain: sway })).connect(swell.gain)
    const level = new GainNode(ctx, { gain: 0 })
    source.connect(filter).connect(swell).connect(level).connect(master)
    source.start(0, Math.random() * 6)
    slow.start()
    return [name, level]
  })) as Record<Bed, GainNode>

  /** A note that starts at once and dies away. */
  function note(hz: number, at: number, length: number, volume: number, pan: number, type: OscillatorType = 'sine', slideTo = hz) {
    const osc = new OscillatorNode(ctx, { type, frequency: hz })
    osc.frequency.exponentialRampToValueAtTime(slideTo, at + length)
    const gain = new GainNode(ctx, { gain: 0 })
    gain.gain.setValueAtTime(0, at)
    gain.gain.linearRampToValueAtTime(volume, at + Math.min(0.012, length / 4))
    gain.gain.exponentialRampToValueAtTime(0.0001, at + length)
    osc.connect(gain).connect(new StereoPannerNode(ctx, { pan })).connect(master)
    osc.start(at)
    osc.stop(at + length + 0.02)
  }
  const between = (a: number, b: number) => a + Math.random() * (b - a)

  const EVENTS: Record<Event, (at: number) => void> = {
    cricket: (at) => {
      const hz = between(4100, 4700), pan = between(-0.9, 0.9), volume = between(0.006, 0.016)
      for (let i = 0; i < 4; i++) note(hz, at + i * 0.055, 0.045, volume, pan)
    },
    bird: (at) => {
      const hz = between(2300, 3600), pan = between(-0.9, 0.9), volume = between(0.012, 0.03)
      for (let i = 0, n = Math.ceil(between(1, 5)); i < n; i++) note(hz * between(0.9, 1.15), at + i * between(0.11, 0.17), 0.09, volume, pan, 'sine', hz * between(0.75, 1.35))
    },
    drip: (at) => { const hz = between(700, 1500); note(hz, at, 0.07, between(0.01, 0.035), between(-0.7, 0.7), 'sine', hz * 1.6) },
    glass: (at) => {
      const hz = between(2100, 2900), pan = between(-0.2, 0.3)
      for (let i = 0, n = Math.random() < 0.5 ? 2 : 1; i < n; i++) for (const [k, v] of [[1, 0.03], [2.32, 0.016], [4.25, 0.007]]) note(hz * k, at + i * 0.13, 0.35 / k, v, pan)
    },
    // A scooter or auto, far down the street
    horn: (at) => { const pan = between(-0.9, 0.9); for (let i = 0, n = Math.random() < 0.6 ? 2 : 1; i < n; i++) for (const hz of [415, 494]) note(hz, at + i * 0.24, 0.17, 0.011, pan, 'triangle') },
    thunder: (at) => {
      const length = between(3.5, 6)
      const source = new AudioBufferSourceNode(ctx, { buffer: noise, loop: true, playbackRate: 0.5 })
      const filter = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: 130 })
      filter.frequency.exponentialRampToValueAtTime(45, at + length)
      const gain = new GainNode(ctx, { gain: 0 })
      gain.gain.setValueAtTime(0, at)
      gain.gain.linearRampToValueAtTime(between(0.5, 0.9), at + 0.7)
      gain.gain.exponentialRampToValueAtTime(0.001, at + length)
      source.connect(filter).connect(gain).connect(master)
      source.start(at)
      source.stop(at + length)
    },
  }

  /** A small car tearing past from right to left, nearest halfway through. `beat` turns up a bass line of our own from inside it. */
  function pass(seconds: number) {
    const from = ctx.currentTime, mid = seconds / 2, STEPS = 96
    const over = (f: (t: number) => number) => Float32Array.from({ length: STEPS }, (_, i) => f((i / (STEPS - 1)) * seconds - mid))
    const near = (t: number) => 1 / (1 + (t / 0.55) ** 2)
    const pan = new StereoPannerNode(ctx)
    pan.pan.setValueCurveAtTime(over((t) => -Math.max(-0.95, Math.min(0.95, t * 1.1))), from, seconds)
    const out = new GainNode(ctx, { gain: 0 })
    out.gain.setValueCurveAtTime(over((t) => (0.05 + 0.95 * near(t)) * Math.min(1, (mid - Math.abs(t)) * 2)), from, seconds)
    pan.connect(out).connect(master)
    // Engine: higher coming, lower going
    const pitch = (t: number) => 1 - 0.13 * Math.tanh(t * 2.2)
    const muffle = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: 900 })
    muffle.connect(new GainNode(ctx, { gain: 0.16 })).connect(pan)
    for (const hz of [92, 138.6, 185]) {
      const osc = new OscillatorNode(ctx, { type: 'sawtooth' })
      osc.frequency.setValueCurveAtTime(over((t) => hz * pitch(t)), from, seconds)
      osc.connect(muffle)
      osc.start(from)
      osc.stop(from + seconds)
    }
    const tyres = new AudioBufferSourceNode(ctx, { buffer: noise, loop: true })
    tyres.connect(new BiquadFilterNode(ctx, { type: 'bandpass', frequency: 750, Q: 0.6 })).connect(new GainNode(ctx, { gain: 0.3 })).connect(pan)
    tyres.start(from)
    tyres.stop(from + seconds)
    const beat = () => {
      const loud = new GainNode(ctx, { gain: 0 })
      const lead = new GainNode(ctx, { gain: 1 })
      lead.gain.setValueCurveAtTime(over((t) => 0.35 + 0.65 * Math.exp(-((t / 1.6) ** 2))), from, seconds)
      loud.gain.setTargetAtTime(0.9, ctx.currentTime, 0.15)
      loud.connect(lead).connect(master)
      const step = 60 / 94 / 4
      const hit = (at: number, hz: number, to: number, length: number, volume: number, type: OscillatorType = 'sine') => {
        if (at < ctx.currentTime || at + length > from + seconds) return
        const osc = new OscillatorNode(ctx, { type, frequency: hz })
        osc.frequency.setValueAtTime(hz, at)
        osc.frequency.exponentialRampToValueAtTime(to, at + length * 0.6)
        const g = new GainNode(ctx, { gain: 0 })
        g.gain.setValueAtTime(volume, at)
        g.gain.exponentialRampToValueAtTime(0.001, at + length)
        osc.connect(g).connect(loud)
        osc.start(at)
        osc.stop(at + length)
      }
      const clap = (at: number) => {
        if (at < ctx.currentTime || at + 0.15 > from + seconds) return
        const source = new AudioBufferSourceNode(ctx, { buffer: noise })
        const g = new GainNode(ctx, { gain: 0 })
        g.gain.setValueAtTime(0.35, at)
        g.gain.exponentialRampToValueAtTime(0.001, at + 0.14)
        source.connect(new BiquadFilterNode(ctx, { type: 'bandpass', frequency: 1700, Q: 0.9 })).connect(g).connect(loud)
        source.start(at, Math.random() * 5, 0.15)
      }
      const bass: Record<number, number> = { 0: 49, 3: 49, 6: 58.3, 10: 49, 13: 43.7 }
      for (let i = 0; i * step < seconds; i++) {
        const at = from + i * step, k = i % 16
        if (bass[k]) { hit(at, bass[k] * 2.6, bass[k], 0.34, 0.75); hit(at, bass[k] * 4, bass[k] * 3.98, 0.2, 0.07, 'square') }
        if (k === 4 || k === 12) clap(at)
      }
    }
    return { beat }
  }

  /** A slow truck passing from right to left, its loudspeaker giving a speech with no words in it: a buzzing voice through moving vowels, a tin horn and an echo. */
  function rally(seconds: number) {
    speech = new GainNode(ctx, { gain: speaking === 'van' ? 0 : 1 })
    const from = ctx.currentTime + 0.05, mid = seconds / 2, STEPS = 96
    const over = (f: (t: number) => number) => Float32Array.from({ length: STEPS }, (_, i) => f((i / (STEPS - 1)) * seconds - mid))
    const pan = new StereoPannerNode(ctx)
    pan.pan.setValueCurveAtTime(over((t) => -Math.max(-0.8, Math.min(0.8, t * 0.22))), from, seconds)
    const out = new GainNode(ctx, { gain: 0 })
    out.gain.setValueCurveAtTime(over((t) => (0.12 + 0.88 / (1 + (t / 2.4) ** 2)) * Math.min(1, (mid - Math.abs(t)) / 1.5)), from, seconds)
    pan.connect(out).connect(master)

    const engine = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: 260 })
    engine.connect(new GainNode(ctx, { gain: 0.16 })).connect(pan)
    for (const hz of [38, 57.5]) {
      const osc = new OscillatorNode(ctx, { type: 'sawtooth', frequency: hz })
      osc.connect(engine)
      osc.start(from)
      osc.stop(from + seconds)
    }

    const horn = new BiquadFilterNode(ctx, { type: 'bandpass', frequency: 1150, Q: 0.7 })
    const crush = new WaveShaperNode(ctx, { curve: Float32Array.from({ length: 257 }, (_, i) => Math.tanh((i / 128 - 1) * 3)) })
    const level = new GainNode(ctx, { gain: 0.2 })
    crush.connect(horn).connect(level).connect(pan)
    const echo = new DelayNode(ctx, { delayTime: 0.23 })
    level.connect(echo).connect(new GainNode(ctx, { gain: 0.35 })).connect(pan)
    speech.connect(crush)
    const voice = new OscillatorNode(ctx, { type: 'sawtooth', frequency: 150 })
    const syllable = new GainNode(ctx, { gain: 0 })
    syllable.connect(speech)
    const vowels = [[700, 1150], [420, 1900], [330, 2200], [480, 900], [360, 800]]
    const formants = [0, 1].map((i) => {
      const f = new BiquadFilterNode(ctx, { type: 'bandpass', frequency: vowels[0][i], Q: 6 })
      voice.connect(f).connect(new GainNode(ctx, { gain: i ? 1.6 : 2.4 })).connect(syllable)
      return f
    })
    // Each phrase climbs, then falls on a long last syllable, and waits for applause
    for (let at = from + 0.3; at < from + seconds - 1.2; at += 0.45) {
      const count = Math.round(between(5, 9))
      for (let i = 0; i < count && at < from + seconds - 0.8; i++) {
        const last = i === count - 1, length = last ? 0.42 : between(0.12, 0.2)
        const hz = 140 + 55 * Math.sin((i / (count - 1)) * 2.6) + between(-8, 8)
        const vowel = vowels[Math.floor(Math.random() * vowels.length)]
        voice.frequency.setTargetAtTime(hz, at, 0.03)
        if (last) voice.frequency.setTargetAtTime(hz * 0.8, at + 0.15, 0.12)
        formants.forEach((f, k) => f.frequency.setTargetAtTime(vowel[k], at, 0.025))
        syllable.gain.setTargetAtTime(0.5, at, 0.012)
        syllable.gain.setTargetAtTime(0, at + length * 0.7, 0.025)
        at += length + 0.03
      }
    }
    voice.start(from)
    voice.stop(from + seconds)
  }

  /** Two short barks: a falling growl through a mouth that opens and shuts. */
  function bark() {
    for (const [wait, hz] of [[0, 430], [0.27, 390]]) {
      const at = ctx.currentTime + 0.02 + wait, length = 0.15
      const throat = new OscillatorNode(ctx, { type: 'sawtooth', frequency: hz })
      throat.frequency.setValueAtTime(hz * 0.75, at)
      throat.frequency.linearRampToValueAtTime(hz * 1.25, at + 0.03)
      throat.frequency.exponentialRampToValueAtTime(hz * 0.5, at + length)
      const breath = new AudioBufferSourceNode(ctx, { buffer: noise })
      const mouth = new BiquadFilterNode(ctx, { type: 'bandpass', frequency: 700, Q: 1.3 })
      mouth.frequency.setValueAtTime(600, at)
      mouth.frequency.linearRampToValueAtTime(1500, at + 0.04)
      mouth.frequency.exponentialRampToValueAtTime(500, at + length)
      const gain = new GainNode(ctx, { gain: 0 })
      gain.gain.setValueAtTime(0, at)
      gain.gain.linearRampToValueAtTime(0.34, at + 0.012)
      gain.gain.exponentialRampToValueAtTime(0.001, at + length)
      throat.connect(mouth)
      breath.connect(new GainNode(ctx, { gain: 0.35 })).connect(mouth)
      mouth.connect(gain).connect(new StereoPannerNode(ctx, { pan: -0.3 })).connect(master)
      throat.start(at)
      throat.stop(at + length)
      breath.start(at, Math.random() * 5, length)
    }
  }

  // The auto from its back seat: a two-stroke's putter, which quickens as it goes, and the wind
  const cabin = new GainNode(ctx, { gain: 0 })
  cabin.connect(master)
  const putter = new OscillatorNode(ctx, { type: 'sawtooth', frequency: 27 })
  const rattle = new OscillatorNode(ctx, { type: 'square', frequency: 54.6 })
  const box = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: 420, Q: 2.5 })
  putter.connect(new GainNode(ctx, { gain: 0.5 })).connect(box)
  rattle.connect(new GainNode(ctx, { gain: 0.16 })).connect(box)
  box.connect(cabin)
  const rush = new GainNode(ctx, { gain: 0 })
  const air = new AudioBufferSourceNode(ctx, { buffer: noise, loop: true })
  air.connect(new BiquadFilterNode(ctx, { type: 'bandpass', frequency: 520, Q: 0.5 })).connect(rush).connect(cabin)
  for (const source of [putter, rattle, air]) source.start()
  /** Speed from 0, standing, to 1. */
  function engine(speed: number) {
    const now = ctx.currentTime
    putter.frequency.setTargetAtTime(27 + 38 * speed, now, 0.12)
    rattle.frequency.setTargetAtTime(54.6 + 77 * speed, now, 0.12)
    box.frequency.setTargetAtTime(420 + 700 * speed, now, 0.15)
    rush.gain.setTargetAtTime(0.3 * speed, now, 0.2)
  }

  /** The starter lever: a ratchet and a few dud strokes, or, once it `catches`, the engine itself, revved and then idling. */
  function starter(catches: boolean) {
    const now = ctx.currentTime + 0.01
    for (let i = 0; i < 7; i++) {
      const click = new AudioBufferSourceNode(ctx, { buffer: noise })
      const gain = new GainNode(ctx, { gain: 0.22 })
      gain.gain.setValueAtTime(0.22, now + i * 0.026)
      gain.gain.exponentialRampToValueAtTime(0.001, now + i * 0.026 + 0.02)
      click.connect(new BiquadFilterNode(ctx, { type: 'bandpass', frequency: 1900 + i * 90, Q: 3 })).connect(gain).connect(new StereoPannerNode(ctx, { pan: 0.5 })).connect(master)
      click.start(now + i * 0.026, Math.random() * 5, 0.03)
    }
    if (!catches) for (const [wait, hz, volume] of [[0.16, 74, 0.3], [0.27, 62, 0.24], [0.42, 48, 0.17]]) note(hz * 1.5, now + wait, 0.1, volume, 0.45, 'sawtooth', hz * 0.7)
    else {
      engine(0.85)
      cabin.gain.setTargetAtTime(0.16, now + 0.1, 0.06)
      window.setTimeout(() => { if (!riding) engine(0.1) }, 420)
      window.setTimeout(() => { if (!riding) engine(0.6) }, 1250)
    }
  }

  /** The van's wordless speech, which stops while it says something real. */
  let speech: GainNode | undefined
  let speaking: From | null = null
  /** Plays a recorded line. Gives back a way to stop it. */
  async function say(sound: ArrayBuffer, from: From) {
    const buffer = await ctx.decodeAudioData(sound)
    if (!on || ctx.state !== 'running') return () => {}
    const now = ctx.currentTime + 0.05, length = buffer.duration
    const source = new AudioBufferSourceNode(ctx, { buffer })
    const out = new GainNode(ctx, { gain: from === 'van' ? 0.6 : 0.95 })
    const pan = new StereoPannerNode(ctx)
    out.connect(pan).connect(limiter)
    if (from === 'near') source.connect(out)
    else {
      // A small speaker has no bass and little treble; a loudspeaker on a van also crackles and echoes off the walls
      const van = from === 'van'
      const low = new BiquadFilterNode(ctx, { type: 'highpass', frequency: van ? 480 : 260 })
      const high = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: van ? 3000 : 4800 })
      source.connect(low)
      if (van) {
        low.connect(new WaveShaperNode(ctx, { curve: Float32Array.from({ length: 513 }, (_, i) => Math.tanh((i / 256 - 1) * 4)) })).connect(high)
        const echo = new DelayNode(ctx, { delayTime: 0.17 })
        high.connect(echo).connect(new GainNode(ctx, { gain: 0.3 })).connect(out)
        pan.pan.setValueAtTime(0.45, now)
        pan.pan.linearRampToValueAtTime(-0.3, now + length)
      } else low.connect(high)
      high.connect(out)
    }
    const mine = {}
    current = mine
    speaking = from
    if (from === 'van') speech?.gain.setTargetAtTime(0, ctx.currentTime, 0.04)
    settle()
    const over = () => {
      if (current !== mine) return
      current = speaking = null
      speech?.gain.setTargetAtTime(1, ctx.currentTime + 0.4, 0.1)
      settle()
    }
    source.onended = over
    source.start(now)
    return () => {
      if (current !== mine) return
      out.gain.setTargetAtTime(0, ctx.currentTime, 0.04)
      source.stop(ctx.currentTime + 0.2)
      over()
    }
  }
  let current: object | null = null

  let riding = false
  let scene: SceneId = 'night'
  let on = false
  let music = false
  const next = new Map<Event, number>()
  const wait = (usual: number) => usual * between(0.5, 1.6)

  // Short sounds are booked just ahead of time
  const timer = window.setInterval(() => {
    if (!on || riding || ctx.state !== 'running') return
    for (const [name, usual] of Object.entries(MIXES[scene].events) as [Event, number][]) {
      const due = next.get(name)
      if (due === undefined) next.set(name, ctx.currentTime + wait(usual))
      else if (due < ctx.currentTime + 0.3) {
        EVENTS[name](Math.max(due, ctx.currentTime + 0.01))
        next.set(name, ctx.currentTime + 0.3 + wait(usual))
      }
    }
  }, 200)

  function settle() {
    for (const name of Object.keys(beds) as Bed[]) beds[name].gain.setTargetAtTime(riding ? 0 : MIXES[scene].beds[name] ?? 0, ctx.currentTime, 0.5)
    cabin.gain.setTargetAtTime(riding ? 0.2 : 0, ctx.currentTime, 0.3)
    master.gain.setTargetAtTime(on ? (music ? QUIET : LOUD) * (speaking ? HUSHED : 1) : 0, ctx.currentTime, 0.35)
  }
  const wake = () => { if (on && !document.hidden) void ctx.resume(); else void ctx.suspend() }
  document.addEventListener('visibilitychange', wake)

  return {
    set(state: { on: boolean; scene: SceneId; music: boolean; riding: boolean }) {
      if (state.scene !== scene) next.clear()
      ;({ on, scene, music, riding } = state)
      settle()
      if (on) wake()
      else window.setTimeout(() => { if (!on) wake() }, 1500) // once it has faded out
    },
    pass, rally, bark, engine, starter, say,
    /** For checks: the context and the last node before the speakers. */
    ctx, output: limiter,
    close() {
      window.clearInterval(timer)
      document.removeEventListener('visibilitychange', wake)
      void ctx.close()
    },
  }
}
