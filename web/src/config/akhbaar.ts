import { festivalEdition } from './festivals'

/**
 * The tapri's newspaper: one front page a day, seven in all, then round again.
 * All of it is parody written for this site. No real quotes, and nothing claimed about a real person.
 */
export type Art = 'chair' | 'washer' | 'bridge' | 'mic' | 'ballot' | 'pump' | 'exam' | 'float' | 'steps'

export interface Edition {
  art: Art
  headline: string
  story: string
  briefs: [headline: string, line: string][]
  ad: [name: string, line: string]
}

export const PAPER = 'टपरी समाचार'

export const EDITIONS: Edition[] = [
  {
    art: 'chair',
    headline: 'Kursi ne istifa diya, kaha ab aur bojh nahi',
    story: 'Sansad ki ek purani kursi ne kal raat istifa de diya. Uska kehna hai ki bojh neta ka nahi, vaadon ka tha. Sabhi partiyon ne turant uska samarthan kiya, phir uske liye ladne lage.',
    briefs: [
      ['Pandrah lakh ka pata chala', 'Raaste mein hain. Traffic bahut hai.'],
      ['Khata-khat yojana atki', 'Khat aa gaya, khata khulna baaki hai.'],
      ['Cycle ko mila naya tyre', 'Hawa wahi purani hai.'],
      ['Breaking news tooti', 'Channel bola, humne hi todi thi.'],
    ],
    ad: ['Dal-Badal Travels', 'Subah is party, shaam us party. Return ticket free.'],
  },
  {
    art: 'washer',
    headline: 'Nayi washing machine, neta bhi dho deti hai',
    story: 'Kapde, parde aur purane daag, ek hi wash mein saaf. Powder ki zaroorat nahi, bas party badalni padti hai. Guarantee agle chunav tak.',
    briefs: [
      ['Parivarvaad ka sakht virodh', 'Pitaji, chacha aur bhatija saath aaye.'],
      ['Acche din ki nayi tareekh', 'Purani tareekh ka hi naya naam hai.'],
      ['Khela hobe, par kab?', 'Team taiyaar, referee Dilli se aana hai.'],
      ['Muft bijli ka bill aaya', 'Bill muft tha, bijli nahi aayi.'],
    ],
    ad: ['Chai Samman Yojana', 'Form bharo, line mein lago, chai khud bana lo.'],
  },
  {
    art: 'bridge',
    headline: 'Pul ka teesra udghaatan, pul abhi bhi aadha',
    story: 'Pehla udghaatan purani sarkar ne kiya, doosra nayi ne, teesra dono ne ek doosre ke khilaaf. Janta naav se jaa rahi hai. Naav ka udghaatan agle hafte hai.',
    briefs: [
      ['Sadak pe gaddha nahi mila', 'Kyunki sadak hi nahi mili.'],
      ['Har chauraha ab smart', 'Signal abhi bhi bewakoof hai.'],
      ['Ethanol se gaadi jhoomi', 'Driver bola, maine nahi, gaadi ne pi hai.'],
      ['Toll pe lambi line', 'Log wahin bas gaye, pata bhi badalwa liya.'],
    ],
    ad: ['Gaddha Tours', 'Chaand ki satah ka mazaa, apne hi mohalle mein.'],
  },
  {
    art: 'mic',
    headline: 'TV debate mein gyarah mehmaan, mudda gair-haazir',
    story: 'Do ghante ki behas mein sab bole, kisi ne suna nahi. Anchor ne sabko chup karaya, phir khud bolte rahe. Mudde ne baad mein bataya ki use bulaya hi nahi gaya tha.',
    briefs: [
      ['Press conference safal', 'Sawaal bhi unke, jawaab bhi unke.'],
      ['Opposition ka walkout', 'Canteen mein chai thandi ho rahi thi.'],
      ['WhatsApp exam ka result', 'Sab pass. Padha kisi ne nahi.'],
      ['Exit poll sahi nikla', 'Exit ka raasta sahi bataya tha.'],
    ],
    ad: ['Shanti Ear Plugs', 'Prime time special. Raat nau baje se asar.'],
  },
  {
    art: 'ballot',
    headline: 'Gathbandhan mein sab raazi, bas neta kaun, mat poochhiye',
    story: 'Baithak chhe ghante chali. Samose pe sehmati ban gayi, seat pe nahi. Agli baithak kahan hogi, yeh tay karne ke liye ek aur baithak hogi.',
    briefs: [
      ['Vidhayak resort se laute', 'Rang saaf, vafadaari dhundhli.'],
      ['Haar ki sameeksha shuru', 'Pichhli report ki photocopy mangwayi.'],
      ['Manifesto raddi mein mila', 'Raddi wala bola, har paanch saal aata hai.'],
      ['Ek desh, ek chunav', 'Ek chai, do biscuit pe bhi vichaar.'],
    ],
    ad: ['Raju Resort', 'MLA group discount. Phone counter pe jama karein.'],
  },
  {
    art: 'pump',
    headline: 'Petrol ne century maari, janta clean bowled',
    story: 'Petrol sau ke paar khel raha hai aur out hone ka naam nahi le raha. Doosre chhor pe tamatar jam gaya hai. Middle class pavilion mein baith ke GST bhar raha hai.',
    briefs: [
      ['Budget mein sabko kuch mila', 'Middle class ko dhanyavaad mila.'],
      ['Popcorn pe teen tarah ka GST', 'Khane ka, dekhne ka aur sochne ka.'],
      ['Rupaya gira nahi', 'Bas dollar thoda upar chala gaya.'],
      ['Berozgaar ko mila kaam', 'Form bharne ka. Har mahine.'],
    ],
    ad: ['Pakoda Startup', 'Funding nahi, tel mehnga, sapne bade.'],
  },
  {
    art: 'exam',
    headline: 'Is baar paper leak nahi hua, sab hairaan',
    story: 'Paper samay se pehle kisi ko nahi mila. Chhaatr ghabra gaye, coaching wale sadme mein hain. Ek committee pata karegi ki itni badi chook kaise hui.',
    briefs: [
      ['Degree dikhao andolan', 'Dono taraf se pehle aap, pehle aap.'],
      ['Jhadoo se safai abhiyan', 'Jhadoo dhoondhne ko committee bani.'],
      ['Shehar ka naam badla', 'Gaddhe wahi hain, pata naya hai.'],
      ['Nadi saaf ho gayi', 'File mein. Paani ka intezaar hai.'],
    ],
    ad: ['Sharma Kirana', 'Udhaar band hai. Neta ji ka bhi.'],
  },
]

/** Today's front page, by the visitor's own calendar. A festival has its own. */
export function todaysEdition(now = new Date()) {
  if (festivalEdition) return festivalEdition
  const day = Math.floor(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) / 86400000)
  return EDITIONS[day % EDITIONS.length]
}
