/**
 * What people say at the tapri. All of it is parody written for this site: none of it is a real quote.
 * Keep each line under 70 characters so it fits the radio.
 */

/** Extra lines for the seated customers, by character id. The seller keeps the one line in characters.ts. */
export const LINES: Record<string, string[]> = {
  ravi: [
    'Samosa chhota, bill bada. Sansad mein uthaunga!',
    'Film ho ya party, entry solid honi chahiye.',
    'Script upar se aati hai, main bas dialogue bolta hoon.',
    'Zindagi thandi, chai garam. Phir bhi full ghamand!',
  ],
  nirmala: [
    'Meethi chai pe 18% GST, pheeki pe 5%. Simple hai.',
    'Cheeni mehngi hai? Main toh pheeki peeti hoon.',
    'Middle class ke liye chai ki khushboo tax free hai.',
    'Chai thandi nahi hai, global mandi hai.',
  ],
  gadkari: [
    'Biscuit uthaya? Pehle toll dijiye.',
    'Is chai mein bhi 20% ethanol mila dein?',
    'Woh gaddha nahi hai, ulta speed breaker hai.',
    'Sach bol deta hoon, isliye kone mein baitha hoon.',
  ],
  akhilesh: [
    'Cycle puncture hai, par Lucknow door nahi.',
    'Tapri humne banayi, feeta koi aur kaat gaya.',
    'Bulldozer aaye, usse pehle chai pila do.',
    'Gathbandhan chai jaisa hai, thanda hote hi khatam.',
  ],
  mamata: [
    'Khela hobe! Par pehle cha hobe.',
    'Dilli ne paisa roka hai, chai udhaar likho.',
    'Governor sahab ki chai bhi pending rakho.',
    'Dilli se chai nahi aati, sirf jaanch aati hai.',
  ],
  rahul: [
    'Nafrat ke bazaar mein chai ki dukaan!',
    'Chai aayegi khata-khat, khata-khat!',
    'Meri chai chori hui hai. Slide dikhata hoon.',
    'Main haara nahi hoon, bas chai thodi late hai.',
  ],
}

/** Said by nobody in particular while the tapri is quiet. */
export const VOICES = [
  'Pandrah lakh aaye? Nahi? Toh chai udhaar.',
  'Acche din aa rahe hain. Bas traffic mein phase hain.',
  'Press conference? Pehle sawaal toh approve karao.',
  'Party badli, saare daag gayab. Kya washing machine hai!',
  'Chai pe bhi chanda? Electoral bond chalega?',
  'MLA resort mein hain, matlab sarkar khatre mein hai.',
  'Petrol sau paar, chai dus pe. Asli vikas yahin hai.',
  'Paper leak, chhat leak. Bas naukri leak nahi hoti.',
  'Degree dikhao, chai pao. Naukri ka toh pata nahi.',
  'Notebandi mein line, chai pe bhi line. Aadat hai.',
  'Naya pul gir gaya. Mera biscuit zyada tika.',
  'Neta ji paanch saal baad dikhe. Chunav hai kya?',
  'TV debate mein sab the, bas mudda nahi tha.',
  'Vote dharm pe, rona petrol pe. Waah re hum!',
  'Dono party lad rahi hain. Shaadi mein saath nachti hain.',
]

/** The tapri's joke offers. Not real discounts. */
export const OFFERS = [
  'Dal-badlu ko 50% off. Har baar.',
  'Udhaar? 15 lakh aate hi chuka dena.',
  'Manifesto offer: free chai. Chunav ke baad bhool jao.',
  'ED wale pehle bill dein, phir raid.',
  'Freebie mat bolo, ise Chai Samman Yojana bolo.',
  'Sarkari naukri lagi? Chai free. Aaj tak koi nahi aaya.',
  'Vikas dikhao, ek kulhad free pao.',
]

/** A random entry that is not the one shown last. */
export function pick<T>(from: readonly T[], last?: T): T {
  const rest = from.length > 1 ? from.filter((x) => x !== last) : from
  return rest[Math.floor(Math.random() * rest.length)]
}

/** The dog's side of it, when patted. */
export const DOG = { name: 'Dharampal', lines: ['Bhow! Biscuit hai kya?', 'Sone do yaar, night duty thi.', 'Bhow bhow! Rusk bhi chalega.', 'Haan haan, thoda kaan ke peeche.'] }

/** What the rally van's loudspeaker promises. The party is made up, and its candidate is a chair. */
export const RALLY = {
  name: 'Kursi Bachao Party',
  lines: [
    'Bijli free, paani free, bas sawaal mat poochna!',
    'Paanch saal baad phir milenge!',
    'Na left, na right. Humein bas kursi dikhti hai!',
    'Vaade wahi purane, bas poster naya hai!',
    'Har ghar naukri. Shuruaat hamare ghar se!',
    'Ghotala hua hi nahi. Jaanch humne khud ki hai!',
    'Aapka vote, hamari seat. Barabar ka batwara!',
    'Jo bhi jeete, hum usi ke saath the!',
  ],
}
