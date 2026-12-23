import type { Edition } from './akhbaar'

/**
 * Days on which the tapri dresses up. Everything here goes away by itself afterwards.
 * All of it is parody written for this site: about politicians as a kind and the system, never the flag, the forces or
 * the Constitution. Lines for the radio stay under 70 characters.
 */
export interface Festival {
  /** Said once, when the tapri opens. */
  greeting: { name: string; line: string }
  offerName: string
  offers: string[]
  voices: string[]
  /** The front page for each day, as month-day. */
  editions: Record<string, Edition>
}

const EVE: Edition = {
  art: 'steps',
  headline: 'Parade ki rehearsal poori, neta ji seedha chalna bhool gaye',
  story: 'Do din se abhyas chal raha hai. Band aur ghode ek taal mein hain. Neta ji har modh pe party badal lete hain, isliye unhe line ke bahar khada kiya gaya hai.',
  briefs: [
    ['Voter Diwas ki taiyaari', 'Voter ko phool milenge. Sadak baad mein.'],
    ['Sadak raaton raat bani', 'Sirf utni, jitni camera mein aati hai.'],
    ['Bhashan ka bhi rehearsal', 'Do ghante chala. Mike ne aaram maanga.'],
    ['School mein laddu pahunche', 'Ginti mein do kam. Jaanch committee kha rahi hai.'],
  ],
  ad: ['Jhanki Tent House', 'Vikas kiraye pe. Subah lagao, shaam ko utaaro.'],
}
const DAY: Edition = {
  art: 'float',
  headline: 'Parade mein kursi ki jhanki, sab neta peeche daude',
  story: 'Is baar sabse lambi jhanki kursi ki thi. Trailer pe akeli kursi, aur peeche sabhi partiyon ke neta paidal. Janta ne taali bajayi, phir pata chala yeh jhanki nahi, roz ka nazaara hai.',
  briefs: [
    ['Samvidhan ki copy mili', 'Daftar mein. Cover chamakta hai, panne khule hi nahi.'],
    ['VIP pass ki lambi line', 'Aam aadmi ne chhat se dekha. Zyada saaf dikha.'],
    ['Vikas ki jhanki late', 'Raaste mein gaddha tha.'],
    ['Neta ji ne li shapath', 'Kal se samay pe aayenge. Kal chhutti hai.'],
  ],
  ad: ['Tapri Laddu Bhandar', 'Sabko ek ek laddu. Barabari yahin se shuru.'],
}

const REPUBLIC: Festival = {
  greeting: { name: 'Gantantra Diwas', line: 'Aaj janta ka din hai. Chai garam, laddu taiyaar!' },
  offerName: '26 January offer',
  offers: [
    'Laddu sabko barabar. Isi ko gantantra kehte hain.',
    'Bhashan chhota rakhne wale neta ko 26% off.',
    'Samvidhan ki prastavana sunao, chai free. Neta log bhi try karein.',
    'Kursi chhodo, kulhad pao. Abhi tak koi nahi aaya.',
    'VIP pass yahan nahi chalta. Line mein lagiye.',
    'Apni jhanki khud nikaalo, biscuit free.',
  ],
  voices: [
    'Janta maalik hai. Bas saal mein ek din yaad aata hai.',
    'Parade mein sab line mein chalte hain. Sansad mein kab?',
    'Samvidhan sabne uthaya. Padha kisne?',
    'Road ka naam Kartavya Path hai. Neta ji gaadi se nikal gaye.',
    'Jhanki mein school chamka. Gaon wala ab bhi band hai.',
    'Ek din deshbhakti, baaki din signal todna.',
  ],
  editions: { '01-24': EVE, '01-25': EVE, '01-26': DAY, '01-27': DAY },
}
const FESTIVALS = [REPUBLIC]

/** Today in India as month-day, wherever the visitor is. `?festival=republic` or `?festival=01-24` tries a day out. */
function day(now = new Date()): string {
  const asked = new URLSearchParams(window.location.search).get('festival')
  if (asked) return asked === 'republic' ? '01-26' : asked
  return new Date(now.getTime() + 5.5 * 3600_000).toISOString().slice(5, 10)
}
const today = day()

/** The festival on today, if there is one. Settled when the page opens. */
export const FESTIVAL = FESTIVALS.find((f) => today in f.editions)
export const festivalEdition = FESTIVAL?.editions[today]
