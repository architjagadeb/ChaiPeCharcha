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

export default defineConfig({
  plugins: [react(), localVisits()],
  build: { chunkSizeWarningLimit: 1000 },
})
