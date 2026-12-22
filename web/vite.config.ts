import react from '@vitejs/plugin-react'
import { defineConfig, type Plugin } from 'vite'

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

/** Link previews need the picture's full address. Vercel gives the live site's when it builds; SITE_URL can set another. */
function siteAddress(): Plugin {
  const { SITE_URL, VERCEL_PROJECT_PRODUCTION_URL: vercel } = process.env
  const site = (SITE_URL ?? (vercel ? `https://${vercel}` : '')).replace(/\/$/, '')
  return { name: 'site-address', transformIndexHtml: { order: 'pre', handler: (html) => html.replaceAll('%SITE%', site) } }
}

export default defineConfig({
  plugins: [react(), localVisits(), siteAddress()],
  build: { chunkSizeWarningLimit: 1000 },
})
