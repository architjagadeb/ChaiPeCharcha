/*
 * Visitor count, as a Vercel function. POST adds one visitor, GET only reads; both return { count }.
 * Needs a Redis store connected to the Vercel project (Storage > Upstash for Redis), which sets these variables.
 */
const url = process.env.KV_REST_API_URL ?? process.env.UPSTASH_REDIS_REST_URL
const token = process.env.KV_REST_API_TOKEN ?? process.env.UPSTASH_REDIS_REST_TOKEN

export default async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store')
  if (req.method !== 'GET' && req.method !== 'POST') return res.status(405).end()
  if (!url || !token) return res.status(503).json({ error: 'No store connected' })
  try {
    const reply = await fetch(`${url}/${req.method === 'POST' ? 'incr' : 'get'}/visitors`, { headers: { Authorization: `Bearer ${token}` } })
    if (!reply.ok) throw new Error(`Store answered ${reply.status}`)
    const { result } = await reply.json()
    return res.status(200).json({ count: Number(result ?? 0) })
  } catch {
    return res.status(502).json({ error: 'Store unavailable' })
  }
}
