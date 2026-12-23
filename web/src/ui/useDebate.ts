import { useCallback, useEffect, useRef, useState } from 'react'
import { say } from '../audio/voices'
import { A_DAY, HELP, needsHelp, seller, TOPICS, TURNS, type Side, type TopicId } from '../config/debate'

export interface Said { by: 'you' | 'him'; text: string }

const KEPT = 'tapri-debates'
const today = () => new Date().toDateString()
/** AI debates started in this browser today. */
function usedToday(): number {
  try {
    const { day, n } = JSON.parse(localStorage.getItem(KEPT) ?? '{}')
    return day === today() ? Number(n) || 0 : 0
  } catch { return 0 }
}
function countOne() {
  try { localStorage.setItem(KEPT, JSON.stringify({ day: today(), n: usedToday() + 1 })) } catch { /* private window: the server still counts */ }
}

/** One debate at a time: what has been said, and his next line, from the AI or from the written ones. */
export function useDebate() {
  /** null until the server has said whether the AI is there. */
  const [ai, setAi] = useState<boolean | null>(null)
  const [topic, setTopic] = useState<{ id: TopicId; side: Side } | null>(null)
  const [said, setSaid] = useState<Said[]>([])
  const [thinking, setThinking] = useState(false)
  /** Something in this debate has gone to the AI, even if it no longer answers. */
  const [sent, setSent] = useState(false)
  const id = useRef<string>(undefined), round = useRef(0)

  // He says his written lines aloud. A sentence the AI put in front of one stays on the slate.
  const last = said.at(-1)
  useEffect(() => {
    if (!topic || last?.by !== 'him') return
    const line = Object.values(TOPICS.find((t) => t.id === topic.id)!.his).flatMap((h) => [h.open, ...h.replies]).find((l) => last.text.includes(l))
    if (line) return say(line, 'near')
  }, [topic, last])

  useEffect(() => {
    seller.debating = true
    return () => { seller.debating = false; round.current++ }
  }, [])

  const check = useCallback(async () => {
    if (usedToday() >= A_DAY) return setAi(false)
    try {
      const reply = await fetch('/api/debate', { signal: AbortSignal.timeout(6000) })
      setAi(reply.ok && (await reply.json()).ai === true)
    } catch { setAi(false) }
  }, [])
  useEffect(() => { void check() }, [check])

  const his = topic && TOPICS.find((t) => t.id === topic.id)!.his[topic.side === 'a' ? 'b' : 'a']
  const start = (topicId: TopicId, side: Side) => {
    round.current++
    id.current = undefined
    setTopic({ id: topicId, side })
    setSaid([{ by: 'him', text: TOPICS.find((t) => t.id === topicId)!.his[side === 'a' ? 'b' : 'a'].open }])
    seller.spokeAt = performance.now()
  }
  const turns = said.filter((s) => s.by === 'you').length

  const argue = async (text: string) => {
    if (!topic || !his || thinking || turns >= TURNS) return
    const now = round.current, began = performance.now()
    setSaid((all) => [...all, { by: 'you', text }])
    setThinking(true)
    // Answered here at once, and never sent on
    let line: string | null = needsHelp(text) ? HELP : null
    if (ai && !line) {
      setSent(true)
      try {
        const first = id.current === undefined
        const reply = await fetch('/api/debate', {
          method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: AbortSignal.timeout(28000),
          body: JSON.stringify(first ? { topic: topic.id, side: topic.side, text } : { id: id.current, text }),
        })
        if (reply.ok) {
          const answer = await reply.json()
          if (first) countOne()
          id.current = answer.id
          line = answer.reply
        } else setAi(false) // out of turns for today, or the server is not well
      } catch { setAi(false) }
    }
    if (now !== round.current) return
    // Nobody answers in no time at all
    await new Promise((r) => setTimeout(r, Math.max(0, 1100 - (performance.now() - began))))
    if (now !== round.current) return
    seller.spokeAt = performance.now()
    // Without the AI, a written line he has not said yet; the last one is kept for the end
    const written = turns >= TURNS - 1 ? his.replies[TURNS - 1] : his.replies.slice(0, -1).find((r) => !said.some((s) => s.text.includes(r))) ?? his.replies[turns]
    setSaid((all) => [...all, { by: 'him', text: line ?? written }])
    setThinking(false)
  }
  const reset = () => { round.current++; setTopic(null); setSaid([]); setThinking(false); setSent(false); setAi(null); void check() }

  return { ai, sent, topic, said, thinking, turns, over: turns >= TURNS && !thinking, start, argue, reset }
}
