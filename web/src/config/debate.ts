/**
 * The debate with the vegetable seller. You pick a topic and a side, he takes the other one.
 * All of it is parody written for this site. He mocks ideas, never real people, parties, faiths or communities.
 */
export type Side = 'a' | 'b'
export type TopicId = 'muft' | 'sarkari' | 'neta' | 'samajwad' | 'parivar' | 'vikas'

/** What he says for one side: his opening, then a reply to each argument, giving a little way at the last. */
interface Case { open: string; replies: [string, string, string, string, string] }
export interface Topic { id: TopicId; sides: Record<Side, string>; his: Record<Side, Case> }

/** Arguments in one debate, and the most letters in one. api/_debate.js holds the same numbers. */
export const TURNS = 5
export const MAX_LETTERS = 300
/** Debates a day in one browser that the AI answers. After that he uses the lines below. */
export const A_DAY = 3

/** The seller's part in a debate: on while one is open, and when he last began to speak, in performance.now() time. */
export const seller = { debating: false, spokeAt: -1e9 }

export const SELLER = {
  name: 'Sabziwala',
  title: 'बहस मंडी',
  invite: 'Mudda chuno, side chuno. Main ulta bolunga.',
  placeholder: 'Apni daleel likho',
  say: 'Bolo',
  thinking: 'Tol raha hoon...',
  verdict: 'Faisla',
  again: 'Ek aur bahas',
  ai: 'AI-generated parody. Your message goes to an AI service, don’t share personal details.',
  written: 'Parody. Jawab pehle se likhe hain, aapka message kahin nahi jaata.',
}

export { HELP, needsHelp, TOPICS } from './debateTopics.js'

export interface Prize { art: 'mirch' | 'lauki' | 'nimbu' | 'pyaaz' | 'aloo' | 'dhaniya'; name: string; verdict: string }
const PRIZES: Record<Prize['art'], Prize> = {
  mirch: { art: 'mirch', name: 'Ek hari mirch', verdict: 'Itna gussa? Tamatar bhi laal hoke dekh rahe the. Yeh lo, aur teekhe bano.' },
  lauki: { art: 'lauki', name: 'Ek lambi lauki', verdict: 'Bhaashan lamba tha, swaad dhoondhna pada. Bilkul lauki jaisa.' },
  nimbu: { art: 'nimbu', name: 'Aadha nimbu', verdict: 'Do shabd bole, dono khatte. Isme aadha nimbu hi banta hai.' },
  pyaaz: { art: 'pyaaz', name: 'Ek pyaaz', verdict: 'Itne sawaal pooche ki main ro diya. Pyaaz aapka hua.' },
  aloo: { art: 'aloo', name: 'Do aloo', verdict: 'Aap toh aloo nikle, har baat mein fit. Kisi bhi party mein chal jaoge.' },
  dhaniya: { art: 'dhaniya', name: 'Muft dhaniya', verdict: 'Na aap jeete, na main. Jeeta dhaniya, jo hamesha muft hai.' },
}

/** The prize goes by how somebody argued, not by what they stand for. */
export function prizeFor(said: string[]): Prize {
  const all = said.join(' '), average = all.length / Math.max(1, said.length)
  const letters = all.replace(/[^A-Za-z]/g, '')
  const shouting = letters.length > 20 && letters.replace(/[^A-Z]/g, '').length > letters.length * 0.6
  if (shouting || (all.match(/!/g)?.length ?? 0) >= 4) return PRIZES.mirch
  if ((all.match(/\?/g)?.length ?? 0) >= 3) return PRIZES.pyaaz
  if (average < 14) return PRIZES.nimbu
  if (average > 150) return PRIZES.lauki
  return all.length % 2 ? PRIZES.aloo : PRIZES.dhaniya
}

export const SHARE = { title: 'Chai Pe Charcha', text: (prize: Prize) => `Sabziwale se bahas ki. Inaam mein mila: ${prize.name}. Aap bhi try karo!` }
