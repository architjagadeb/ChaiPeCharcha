/* What the seller argues about, and his lines. Plain JavaScript, as api/_debate.js uses them too. */
/** Said instead of any joke when someone may be in distress. Tele-MANAS is the government's free helpline, day and night. */
export const HELP = 'Yeh baat mazaak se badi hai, aur aap akele nahi hain. Tele-MANAS ko 14416 pe kabhi bhi call kijiye, free hai. Kisi apne se bhi baat kijiye.'
const DISTRESS = /suicid|khud ?k[ui]shi|aa?tma ?hatya|kill(ing)? my ?self|end(ing)? my life|(want|wanna|going) (to )?die|don['’]?t want to live|(jee?ne|zinda rehne) (ka|ki) (mann?|dil|ichh?a)|(jeena|jina|zinda rehna) nahi+n? (chaht|hai)|nahi+n? (jeena|jina)|mar(na| jaa?na) chaht|marne ka (mann?|dil)|apni jaan (le|de)|self.?harm|आत्महत्या|खुदकुशी|जीने का मन|मरना चाहत|जीना नहीं/i
/** Whether a message speaks of ending one's life. Too many caught is better than one missed. */
export const needsHelp = (text) => DISTRESS.test(text)

export const TOPICS = [
  {
    id: 'muft', sides: { a: 'Muft yojana', b: 'Naukri' },
    his: {
      a: {
        open: 'Naukri ki line mein paanch saal lagte hain. Muft ration kal mil jaata hai. Batao, pet ko kya samjhaun?',
        replies: [
          'Dhaniya main bhi muft deta hoon. Usi se grahak wapas aata hai. Ise yojana kehte hain.',
          'Naukri ka form maine bhi bhara tha. Fees gayi, paper leak hua, ab tarazu pakda hoon.',
          'Bade seth ka karza maaf ho toh vikas. Meri bijli maaf ho toh revdi?',
          'Baat sahi hai aapki, par khaali pet tark hazam nahi hota.',
          'Chalo, aadha maan gaya. Naukri de do, muft ka thaila main khud lauta dunga.',
        ],
      },
      b: {
        open: 'Muft ka thaila do din chalta hai. Naukri ho toh main khud thaila khareed lun. Aap kya kehte ho?',
        replies: [
          'Muft dhaniya dene se mera ghar nahi chalta, sabzi bikne se chalta hai.',
          'Cooker muft mil gaya, par daal kaun laayega? Uske liye tankhwah chahiye.',
          'Chunav se pehle sab muft, chunav ke baad sab mehnga. Yeh offer toh main bhi chala sakta hoon.',
          'Baat mein dum hai. Par dum aloo ke liye bhi aloo khareedna padta hai.',
          'Theek hai, mushkil waqt mein madad honi chahiye. Par kaam ho toh mushkil waqt kam aaye.',
        ],
      },
    },
  },
  {
    id: 'sarkari', sides: { a: 'Sarkari', b: 'Private' },
    his: {
      a: {
        open: 'Sarkari naukri matlab pension, chhutti aur rishton ki line. Private mein kya hai, pizza party?',
        replies: [
          'Private wale bolte hain hum parivar hain. Phir ek email mein parivar se nikaal dete hain.',
          'Gaon tak sarkari bus hi jaati hai. Private wali highway se neeche nahi utarti.',
          'Haan, lunch lamba hota hai. Par aadmi zinda toh rehta hai.',
          'File dheere chalti hai, maana. Lauki bhi dheere pakti hai, par pakti hai.',
          'Chalo, kaam private jaisa aur chhutti sarkari jaisi. Isi pe haath milao.',
        ],
      },
      b: {
        open: 'Sarkari daftar mein form jama karne ka bhi form hota hai. Mera thela private hai, isliye khula hai.',
        replies: [
          'Main bolun lunch ke baad aana, toh grahak bagal wale thele pe chala jaata hai. Yahi private hai.',
          'Sada tamatar main shaam tak hata deta hoon. Sarkari mein usko promotion milta hai.',
          'Private mehnga hai, maana. Par phone toh uthata hai. Kabhi kabhi.',
          'Naukri pakki ho jaye toh kaam kachcha ho jaata hai.',
          'Aspatal aur school sarkari hi theek hain, yeh maan liya. Bas chalne wale hon.',
        ],
      },
    },
  },
  {
    id: 'neta', sides: { a: 'Ek neta', b: 'Gathbandhan' },
    his: {
      a: {
        open: 'Ek thela, ek maalik, ek daam. Gathbandhan mein toh har pahiya alag disha mein jaata hai.',
        replies: [
          'Das log khichdi banayein toh namak ya das baar padta hai, ya ek baar bhi nahi.',
          'Faisla jaldi hota hai. Galat bhi ho, toh kam se kam jaldi pata chalta hai.',
          'Gathbandhan mein subah shaadi, shaam ko talaq, raat ko naya rishta.',
          'Sawaal main bhi sunta hoon. Bas jawab apna hi deta hoon.',
          'Maan liya, poori mandi ek aadmi pe nahi chhodni chahiye. Do-chaar tarazu aur hon.',
        ],
      },
      b: {
        open: 'Ek hi sabzi roz khaoge? Gathbandhan mixed veg hai. Sab thoda thoda, kisi ki daadagiri nahi.',
        replies: [
          'Akela neta kehta hai sab main karunga. Galti ho jaye toh kehta hai, kisne ki?',
          'Chaar log honge toh ek toh poochega, bhai yeh kharcha kahan gaya?',
          'Haan, ladte hain. Mere ghar mein bhi ladte hain, roti phir bhi saath khaate hain.',
          'Tez chalna achha hai. Par galat mod pe brake lagane wala bhi chahiye.',
          'Theek hai, driver ek hi ho. Par peeche baithe log chup na rahein.',
        ],
      },
    },
  },
  {
    id: 'samajwad', sides: { a: 'Samajwad', b: 'Poonjiwad' },
    his: {
      a: {
        open: 'Bada vyapari poori mandi utha le, toh chhote thele pe kya bachega? Baant ke khao.',
        replies: [
          'Upar se tapkega, upar se tapkega. Tees saal se balti leke khada hoon.',
          'Seth ka ghaata desh ka ghaata. Mera ghaata meri kismat?',
          'Mehnat? Main subah chaar baje mandi jaata hoon. Ameer ab tak nahi hua.',
          'Sabko barabar tamatar nahi chahiye, maana. Par sabko tamatar mile toh sahi.',
          'Chalo, khoob kamao. Bas school aur dawai sabki pahunch mein ho. Deal?',
        ],
      },
      b: {
        open: 'Saare thele sarkar chalaye toh ek hi sabzi milegi: lauki. Woh bhi line mein lagke.',
        replies: [
          'Bagal wala thela na ho toh main tamatar do sau mein bechun. Competition hai, isliye tameez hai.',
          'Mehnat main karun, hisaab koi aur baante? Phir kal subah chaar baje uthega kaun?',
          'Barabar baantne ke liye pehle kuch ugana padta hai.',
          'Lalach buri cheez hai, sahi baat. Par subah ka alarm wahi bajata hai.',
          'Maan gaya, bada vyapari sabko nigal na jaye, iske liye niyam chahiye. Tarazu seedha rahe.',
        ],
      },
    },
  },
  {
    id: 'parivar', sides: { a: 'Parivar', b: 'Kabiliyat' },
    his: {
      a: {
        open: 'Mere pitaji bhi isi thele pe the. Mera interview kisi ne nahi liya. Phir neta ke bete ka kyun?',
        replies: [
          'Bachpan se mandi dekhi hai. Training ghar pe ho gayi, certificate maa ne de diya.',
          'Doctor ka beta doctor, hero ka beta hero. Dikkat sirf neta ke bete se?',
          'Naam jaana pehchana ho toh grahak ko bharosa rehta hai. Sada nikle toh wapas kar do.',
          'Vote toh janta hi deti hai. Hum bas poster pe surname bada rakhte hain.',
          'Achha, maan liya. Thela virasat mein milta hai, tamatar chhaantna seekhna padta hai.',
        ],
      },
      b: {
        open: 'Aam dekh ke lete ho, ya uske baap ka naam pooch ke? Neta bhi waise hi chuno.',
        replies: [
          'Gaadi chalane ko licence maangte ho. Desh gaadi se chhota hai kya?',
          'Jo poster chipkata hai, zindagi bhar wahi chipkata hai. Ticket ghar ke andar bant jaata hai.',
          'Surname se sabzi taazi nahi hoti. Maine koshish karke dekhi hai.',
          'Yeh bel har party mein lagi hai. Jad ek hi hai, lauki alag alag.',
          'Theek hai, kisi ka beta hona jurm nahi. Par line mein sabke saath lage.',
        ],
      },
    },
  },
  {
    id: 'vikas', sides: { a: 'Vikas', b: 'Paryavaran' },
    his: {
      a: {
        open: 'Sadak banegi tabhi tamatar taaza pahunchega. Ped se latak ke main mandi nahi jaata.',
        replies: [
          'Khud AC mein baith ke bolte ho factory mat lagao. AC kya khet mein ugta hai?',
          'Pul chahiye. Bas aisa ho jo udghatan ke baad bhi khada rahe.',
          'Ped kata, maana. Par kaagaz pe das lage hain. File mein poora jungle hai.',
          'Thoda dhuan toh vikas ka perfume hai. Khaansi free.',
          'Achha, sadak bhi bane, ped bhi bache. Thoda ghoom ke jaayegi, main bhi ghoom ke hi aata hoon.',
        ],
      },
      b: {
        open: 'Kheti mausam se chalti hai, bhaashan se nahi. Baarish hi na ho, toh flyover pe kya ugaoge?',
        replies: [
          'Tamatar achanak mehnga kyun hota hai? Mausam bigadta hai, meri niyat nahi.',
          'Ped kaat ke garmi, garmi mein AC, AC ke liye bijli, bijli ke liye phir ped. Waah, gol chakkar!',
          'Vikas itna hua ki ab saans lene ki bhi machine bikti hai.',
          'Naukri zaroori hai, sahi baat. Par mask pehen ke kitni der kaam karoge?',
          'Chalo, factory lagao. Bas uski naali nadi mein na khule. Itna toh karo.',
        ],
      },
    },
  },
]
