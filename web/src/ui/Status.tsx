import { useEffect, useState } from 'react'

const COUNTED = 'tapri-counted'
let request: Promise<number | null> | undefined

/** Adds this browser to the count once, then only reads it. Null when the count cannot be reached. */
async function loadVisitors(): Promise<number | null> {
  try {
    const known = localStorage.getItem(COUNTED)
    const reply = await fetch('/api/visits', { method: known ? 'GET' : 'POST' })
    if (!reply.ok) return null
    const { count } = await reply.json()
    if (!Number.isFinite(count) || count < 1) return null
    localStorage.setItem(COUNTED, '1')
    return count
  } catch {
    return null
  }
}

const now = () => new Date().toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })

/** The time, and how many people have visited. */
export function Status() {
  const [time, setTime] = useState(now)
  const [visitors, setVisitors] = useState<number | null>(null)
  useEffect(() => {
    const timer = window.setInterval(() => setTime(now()), 1000)
    return () => window.clearInterval(timer)
  }, [])
  useEffect(() => {
    let live = true
    request ??= loadVisitors()
    request.then((n) => { if (live) setVisitors(n) })
    return () => { live = false }
  }, [])
  return (
    <div className="status">
      <time>{time}</time>
      {visitors !== null && <p><i aria-hidden="true" /><b>{visitors.toLocaleString('en-IN')}</b> visited</p>}
    </div>
  )
}
