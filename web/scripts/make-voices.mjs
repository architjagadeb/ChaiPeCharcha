/*
 * Records the lines of the tapri's invented people: node --env-file=.env.local scripts/make-voices.mjs
 * Needs SARVAM_API_KEY, and macOS for afconvert. Lines already recorded are left alone, so a changed line costs only
 * itself; recordings of lines that are gone are removed. The politicians have no voice and never should.
 */
import { execFileSync } from 'node:child_process'
import { existsSync, mkdirSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { SPOKEN } from './spoken.mjs'
import { voiceId } from '../src/audio/voiceId.js'
import { TOPICS } from '../src/config/debateTopics.js'

globalThis.window = { location: { search: '?festival=republic' } } // festivals.ts looks at the address
const { OFFERS, RALLY, VOICES } = await import('../src/config/tapriTalk.ts')
const { FESTIVAL } = await import('../src/config/festivals.ts')
const { DRIVER } = await import('../src/config/ride.ts')

const CAST = {
  driver: { speaker: 'mohit', pace: 1, lines: [DRIVER.start] },
  van: { speaker: 'varun', pace: 1.05, lines: RALLY.lines },
  offer: { speaker: 'priya', pace: 1, lines: [...OFFERS, FESTIVAL.greeting.line, ...FESTIVAL.offers] },
  talk: { speaker: 'ratan', pace: 0.95, lines: [...VOICES, ...FESTIVAL.voices] },
  seller: { speaker: 'gokul', pace: 0.95, lines: TOPICS.flatMap(({ his }) => [his.a, his.b].flatMap((c) => [c.open, ...c.replies])) },
}
const jobs = Object.values(CAST).flatMap(({ lines, ...voice }) => lines.map((line) => ({ line, ...voice, id: voiceId(line) })))
const silent = jobs.filter((j) => !SPOKEN[j.line]), unused = Object.keys(SPOKEN).filter((l) => !jobs.some((j) => j.line === l))
if (silent.length || unused.length) { console.error('Not in spoken.mjs:', silent.map((j) => j.line), 'No longer said:', unused); process.exit(1) }
if (new Set(jobs.map((j) => j.id)).size !== jobs.length) throw new Error('Two lines share an id')

const out = new URL('../public/voices/', import.meta.url).pathname, tmp = mkdtempSync(join(tmpdir(), 'voices-'))
mkdirSync(out, { recursive: true })
const only = process.argv.slice(2) // ids to record again
const todo = jobs.filter((j) => only.includes(j.id) || !existsSync(`${out}${j.id}.m4a`))
console.log(`${jobs.length} lines, ${todo.length} to record, ${todo.reduce((n, j) => n + SPOKEN[j.line].length, 0)} letters`)

/** Cuts the silence off both ends and brings every voice to the same loudness. Takes and gives 16-bit mono WAV. */
function tidy(wav) {
  let at = 12, rate = 24000, pcm
  while (at < wav.length - 8) {
    const name = wav.toString('latin1', at, at + 4), size = wav.readUInt32LE(at + 4)
    if (name === 'fmt ') rate = wav.readUInt32LE(at + 12)
    if (name === 'data') { pcm = wav.subarray(at + 8, Math.min(wav.length, at + 8 + size)); break }
    at += 8 + size + (size % 2)
  }
  const s = Float32Array.from({ length: pcm.length >> 1 }, (_, i) => pcm.readInt16LE(i * 2) / 32768)
  const loud = (i) => Math.abs(s[i]) > 0.012
  let a = 0, b = s.length - 1
  while (a < b && !loud(a)) a++
  while (b > a && !loud(b)) b--
  const cut = s.subarray(Math.max(0, a - rate * 0.04), Math.min(s.length, b + rate * 0.12))
  let sum = 0, n = 0, peak = 0
  for (const v of cut) { if (Math.abs(v) > 0.02) { sum += v * v; n++ } peak = Math.max(peak, Math.abs(v)) }
  const gain = Math.min(0.13 / Math.sqrt(sum / n), 0.95 / peak)
  const data = Buffer.alloc(44 + cut.length * 2)
  data.write('RIFF', 0); data.writeUInt32LE(36 + cut.length * 2, 4); data.write('WAVEfmt ', 8); data.writeUInt32LE(16, 16); data.writeUInt16LE(1, 20); data.writeUInt16LE(1, 22)
  data.writeUInt32LE(rate, 24); data.writeUInt32LE(rate * 2, 28); data.writeUInt16LE(2, 32); data.writeUInt16LE(16, 34); data.write('data', 36); data.writeUInt32LE(cut.length * 2, 40)
  cut.forEach((v, i) => data.writeInt16LE(Math.round(v * gain * 32767), 44 + i * 2))
  return data
}

let failed = 0
async function record({ line, speaker, pace, id }) {
  for (let turn = 1; turn <= 4; turn++) {
    const r = await fetch('https://api.sarvam.ai/text-to-speech', {
      method: 'POST', headers: { 'api-subscription-key': process.env.SARVAM_API_KEY ?? '', 'Content-Type': 'application/json' }, signal: AbortSignal.timeout(40000),
      body: JSON.stringify({ text: SPOKEN[line], target_language_code: 'hi-IN', model: 'bulbul:v3', speaker, pace, speech_sample_rate: 24000, output_audio_codec: 'wav' }),
    }).catch(() => null)
    if (r?.ok) {
      const wav = join(tmp, `${id}.wav`)
      writeFileSync(wav, tidy(Buffer.from((await r.json()).audios[0], 'base64')))
      return void execFileSync('afconvert', ['-f', 'm4af', '-d', 'aac', '-b', '48000', wav, `${out}${id}.m4a`])
    }
    if (r && r.status !== 429 && r.status < 500) { console.error(r.status, (await r.text()).slice(0, 200)); break }
    await new Promise((ok) => setTimeout(ok, 4000 * turn))
  }
  failed++
  console.error('Not recorded:', line)
}
const queue = [...todo]
await Promise.all(Array.from({ length: 5 }, async () => { for (let j; (j = queue.shift());) await record(j) }))
rmSync(tmp, { recursive: true })

const ids = new Set(jobs.map((j) => j.id))
for (const f of readdirSync(out)) if (f.endsWith('.m4a') && !ids.has(f.slice(0, -4))) rmSync(out + f)
const have = jobs.filter((j) => existsSync(`${out}${j.id}.m4a`))
writeFileSync(new URL('../src/audio/voiceFiles.json', import.meta.url), `${JSON.stringify(have.map((j) => j.id).sort())}\n`)
console.log(`${have.length} of ${jobs.length} lines have a voice${failed ? `, ${failed} failed` : ''}`)
