import react from '@vitejs/plugin-react'
import { defineConfig, loadEnv, type Plugin } from 'vite'
// @ts-expect-error plain JavaScript, shared with the live function
import { debate, groq } from './api/_debate.js'

/** Stands in for api/visits.js while developing. Counts in memory, so it starts again with the server. */
function localVisits(): Plugin {
  let count = 0
  return {
    name: 'local-visits',
    configureServer(server) {
      server.middlewares.use('/api/visits', (req, res) => {
        if (req.method === 'POST') count++
        res.setHeader('Content-Type', 'application/json')
        res.end(JSON.stringify({ count }))
      })
    },
  }
}

/** Stands in for api/debate.js, keeping things in memory. The AI answers only if .env.local has GROQ_API_KEY; `DEBATE=echo` tries the page without it. */
function localDebate(): Plugin {
  const kept = new Map<string, unknown>()
  const store = {
    add: async (k: string) => { const n = Number(kept.get(k) ?? 0) + 1; kept.set(k, n); return n },
    get: async (k: string) => kept.get(k) ?? null,
    set: async (k: string, v: unknown) => { kept.set(k, v) },
    drop: async (...keys: string[]) => { keys.forEach((k) => kept.delete(k)) },
  }
  return {
    name: 'local-debate',
    configureServer(server) {
      const env = loadEnv('development', process.cwd(), '')
      const echo = async (_: string, said: { content: string }[]) => { await new Promise((r) => setTimeout(r, 900)); return { answer: `Aapne bola ${said.at(-1)!.content.slice(0, 60)}.`, joke: 1 } }
      const ask = env.GROQ_API_KEY ? groq(env.GROQ_API_KEY) : env.DEBATE === 'echo' ? echo : null
      server.middlewares.use('/api/debate', async (req, res) => {
        let raw = ''
        for await (const part of req) raw += part
        const [status, answer] = await debate({ method: req.method, body: raw ? JSON.parse(raw) : undefined, network: 'here', salt: 'local' }, { store, ask }).catch(() => [502, {}])
        res.statusCode = status
        res.setHeader('Content-Type', 'application/json')
        res.end(JSON.stringify(answer))
      })
    },
  }
}

/** Link previews need the picture's full address. SITE_URL can set another. */
function siteAddress(): Plugin {
  const site = (process.env.SITE_URL ?? 'https://thechaipecharcha.vercel.app').replace(/\/$/, '')
  return { name: 'site-address', transformIndexHtml: { order: 'pre', handler: (html) => html.replaceAll('%SITE%', site) } }
}

export default defineConfig({
  plugins: [react(), localVisits(), localDebate(), siteAddress()],
  build: { chunkSizeWarningLimit: 1000 },
})
