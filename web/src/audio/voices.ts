import files from './voiceFiles.json'
import { voiceId } from './voiceId.js'

/*
 * The recorded voices of the tapri's invented people. Whoever shows a line asks for it to be said; it is heard only
 * while the street sound is on. Of the politicians, only those in CLIPS are heard.
 * New or changed lines: scripts/spoken.mjs, then scripts/make-voices.mjs.
 */
/** Where the voice comes from: the radio's speaker, the rally van's loudspeaker, or someone standing there. */
export type From = 'radio' | 'van' | 'near'
type Player = (sound: ArrayBuffer, from: From) => Promise<() => void>

const recorded = new Set<string>(files)
/** Recordings added by hand, by the line they go with. Not .m4a, so scripts/make-voices.mjs leaves them alone. */
const CLIPS: Record<string, string> = { 'Friends, ye lo aapki chai': 'modi-chai.mp3' }
let player: Player | null = null
let stopLast = () => {}

/** Given by the street sound while it is on. */
export function setPlayer(next: Player | null) {
  if (!next) stopLast()
  player = next
}

/** Says a line, if it has a voice and sound is on. Gives back a way to cut it short. */
export function say(line: string, from: From): () => void {
  stopLast()
  const id = voiceId(line)
  const file = CLIPS[line] ?? (recorded.has(id) ? `${id}.m4a` : null)
  if (!player || !file) return () => {}
  const play = player, late = new AbortController()
  let end = () => {}
  const stop = () => { late.abort(); end() }
  stopLast = stop
  // Heard late, a line would run on after its words have gone
  const timer = window.setTimeout(() => late.abort(), 2500)
  void (async () => {
    try {
      const reply = await fetch(`/voices/${file}`, { signal: late.signal })
      if (!reply.ok) return
      const sound = await reply.arrayBuffer()
      if (late.signal.aborted) return
      const cut = await play(sound, from)
      if (late.signal.aborted) cut()
      else end = cut
    } catch { /* no voice this time; the words are on the page */ } finally { window.clearTimeout(timer) }
  })()
  return stop
}
