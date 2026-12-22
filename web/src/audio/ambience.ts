import type { SceneId } from '../config/scenes'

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

  let scene: SceneId = 'night'
  let on = false
  let music = false
  const next = new Map<Event, number>()
  const wait = (usual: number) => usual * between(0.5, 1.6)

  // Short sounds are booked just ahead of time
  const timer = window.setInterval(() => {
    if (!on || ctx.state !== 'running') return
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
    for (const name of Object.keys(beds) as Bed[]) beds[name].gain.setTargetAtTime(MIXES[scene].beds[name] ?? 0, ctx.currentTime, 0.5)
    master.gain.setTargetAtTime(on ? (music ? QUIET : LOUD) : 0, ctx.currentTime, 0.35)
  }
  const wake = () => { if (on && !document.hidden) void ctx.resume(); else void ctx.suspend() }
  document.addEventListener('visibilitychange', wake)

  return {
    set(state: { on: boolean; scene: SceneId; music: boolean }) {
      if (state.scene !== scene) next.clear()
      ;({ on, scene, music } = state)
      settle()
      if (on) wake()
      else window.setTimeout(() => { if (!on) wake() }, 1500) // once it has faded out
    },
    /** For checks: the context and the last node before the speakers. */
    ctx, output: limiter,
    close() {
      window.clearInterval(timer)
      document.removeEventListener('visibilitychange', wake)
      void ctx.close()
    },
  }
}
