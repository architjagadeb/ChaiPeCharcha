/*
 * The debate with the vegetable seller, as a Vercel function. Needs GROQ_API_KEY, and the Redis store that also counts
 * the visitors. Without either, the page uses its written lines.
 */
import { debate, groq } from './_debate.js'

const url = process.env.KV_REST_API_URL ?? process.env.UPSTASH_REDIS_REST_URL
const token = process.env.KV_REST_API_TOKEN ?? process.env.UPSTASH_REDIS_REST_TOKEN
const key = process.env.GROQ_API_KEY

async function redis(...commands) {
  const reply = await fetch(`${url}/multi-exec`, { method: 'POST', headers: { Authorization: `Bearer ${token}` }, body: JSON.stringify(commands), signal: AbortSignal.timeout(4000) })
  if (!reply.ok) throw new Error(`Store answered ${reply.status}`)
  return (await reply.json()).map((r) => { if (r.error) throw new Error('Store refused'); return r.result })
}
const store = url && token ? {
  add: async (k, seconds) => Number((await redis(['INCR', k], ['EXPIRE', k, seconds]))[0]),
  get: async (k) => { const [v] = await redis(['GET', k]); return v ? JSON.parse(v) : null },
  set: (k, value, seconds) => redis(['SET', k, JSON.stringify(value), 'EX', seconds]),
  drop: (...keys) => redis(['DEL', ...keys]),
} : null
const ask = key ? groq(key) : null

export const config = { maxDuration: 30 }

export default async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store')
  try {
    // Only this site's own page may use up its allowance
    const from = req.headers.origin
    if (req.method === 'POST' && (!from || new URL(from).host !== req.headers.host)) return res.status(403).json({ error: 'Not from here' })
    const network = req.headers['x-real-ip'] ?? 'unknown'
    const [status, answer] = await debate({ method: req.method, body: req.body, network, salt: token }, { store, ask })
    return res.status(status).json(answer)
  } catch {
    return res.status(502).json({ error: 'Unavailable' }) // never the reason: it could name the store
  }
}
