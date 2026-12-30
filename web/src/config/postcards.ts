/**
 * Postcards shown when the auto halts at a stop, by the stop's id. Unlike the rest of the site these are history, not
 * parody: every sentence needs a source, and blame goes to governments, parties and armed groups, never to a community.
 */
export interface Postcard {
  id: string
  year: string
  /** On the postmark and under the year. */
  date: string
  title: string
  /** What the picture shows, for screen readers. */
  alt: string
  /** The back. About 60 words fit on a small phone. */
  text: string
  sources: { name: string; url: string }[]
}
export interface PostcardSet { place: string; line: string; cards: [Postcard, Postcard, Postcard] }

export const POSTCARDS: Record<string, PostcardSet | undefined> = {
  srinagar: {
    place: 'Jammu & Kashmir', line: 'Three dates that made it what it is',
    cards: [
      {
        id: '1947', year: '1947', date: '26 October 1947', title: 'A signature under gunfire',
        alt: 'Two Dakota aircraft over an airfield below snowy mountains, with soldiers walking out',
        text: 'Pakistan sent armed raiders to take Kashmir by force. Maharaja Hari Singh, who had stalled on joining either country, signed with India to get an army. India promised the people a vote and went to the UN. Pakistan never withdrew. India never held the vote. Kashmir was cut in two, and Kashmiris were never asked.',
        sources: [
          { name: 'Instrument of Accession', url: 'https://en.wikipedia.org/wiki/Instrument_of_Accession_(Jammu_and_Kashmir)' },
          { name: 'UN Resolution 47', url: 'https://en.wikisource.org/wiki/United_Nations_Security_Council_Resolution_47' },
        ],
      },
      {
        id: '1990', year: '1990', date: 'January 1990', title: 'Everyone failed them',
        alt: 'A locked wooden house in falling snow, with footprints leading away from its door',
        text: 'First, the 1987 election: widely held to be rigged for the National Conference and Congress. Then guns, backed by Pakistan. Militants murdered Kashmiri Pandits, and some 100,000 fled. Delhi and Srinagar did not protect them. On 21 January the CRPF fired on protesters at Gawkadal: 21 dead by the official count, 50 or more by others.',
        sources: [
          { name: '1987 election', url: 'https://en.wikipedia.org/wiki/1987_Jammu_and_Kashmir_Legislative_Assembly_election' },
          { name: 'Pandit exodus', url: 'https://en.wikipedia.org/wiki/Exodus_of_Kashmiri_Hindus' },
          { name: 'Gawkadal', url: 'https://en.wikipedia.org/wiki/1990_Gawkadal_massacre' },
        ],
      },
      {
        id: '2024', year: '2024', date: '8 October 2024', title: 'A vote, but half a government',
        alt: 'A queue of voters in pherans and shawls outside a polling station under a chinar tree',
        text: 'The first assembly election in ten years. The National Conference won 42 of 90 seats, the BJP 29, and Omar Abdullah became Chief Minister. But Delhi had made the state a Union Territory in 2019, so the police answer to its Lieutenant Governor, not to him. Delhi promised statehood back. By December 2026 it had not even named a date.',
        sources: [
          { name: '2024 assembly', url: 'https://en.wikipedia.org/wiki/13th_Jammu_and_Kashmir_Assembly' },
          { name: 'Reorganisation Act', url: 'https://en.wikisource.org/wiki/Jammu_and_Kashmir_Reorganisation_Act,_2019' },
          { name: 'Statehood, Dec 2026', url: 'https://theshillongtimes.com/2026/12/06/restoration-of-jk-statehood-under-consideration-says-union-minister/' },
        ],
      },
    ],
  },
  delhi: {
    place: 'Delhi', line: 'Three times the capital failed its own people',
    cards: [
      {
        id: '1984', year: '1984', date: 'November 1984', title: 'The state looked away',
        alt: 'A burnt taxi and an empty cot in a lane lit by fire, a blue turban cloth on a washing line, and constables with their backs turned',
        text: 'Two of Indira Gandhi’s Sikh bodyguards killed her. Mobs, some led by Congress men, then murdered 2,733 Sikhs in Delhi by the official count. Police stood by, and some helped. Rajiv Gandhi said the earth shakes when a mighty tree falls. Of 587 police cases, about 27 ended in conviction. By 2014, not one police officer had been convicted.',
        sources: [
          { name: 'Human Rights Watch', url: 'https://www.hrw.org/news/2014/10/29/india-no-justice-1984-anti-sikh-bloodshed' },
          { name: 'Where the cases stand', url: 'https://www.tribuneindia.com/news/delhi/1984-anti-sikh-riots-40-years-on-major-highlights-and-where-cases-stand' },
        ],
      },
      {
        id: '2020', year: '2020', date: 'February 2020', title: '97 of 116 cases collapsed',
        alt: 'A street of burnt shops strewn with bricks, a charred handcart, and police behind barricades far down the road',
        text: 'BJP leader Kapil Mishra gave police three days to clear a protest. Riots began within hours: 53 dead, about two-thirds Muslim. The police, who answer to the Centre, were slow to act. By September 2025, 97 of 116 verdicts were acquittals; judges found signs of faked evidence. Tahir Hussain, then an AAP councillor, was convicted of murder. Mishra, who denies blame, is a Delhi minister.',
        sources: [
          { name: '2020 riots', url: 'https://en.wikipedia.org/wiki/2020_Delhi_riots' },
          { name: 'Court findings', url: 'https://m.thewire.in/article/communalism/2020-delhi-riots-courts-cite-fabricated-evidence-rebuke-police-in-cases-of-acquittals' },
          { name: 'Hussain', url: 'https://www.livelaw.in/news-updates/delhi-riots-tahir-hussain-life-imprisonment-ankit-sharma-murder-case-543789' },
          { name: 'Mishra', url: 'https://en.wikipedia.org/wiki/Kapil_Mishra' },
        ],
      },
      {
        id: '2026', year: '2026', date: '25 July 2026', title: 'The minister had to go',
        alt: 'Students with placards behind yellow police barricades, below the red sundial of Jantar Mantar, with tear gas drifting in',
        text: 'NEET, the Modi government’s medical entrance exam, leaked and was cancelled for over 22 lakh students. Newspapers counted at least 12 suicides before the retest. Students camped at Jantar Mantar for weeks. When they marched on Parliament, police used batons and tear gas; people on both sides were hurt. Five days later, Education Minister Dharmendra Pradhan resigned.',
        sources: [
          { name: 'Exam cancelled', url: 'https://www.greaterkashmir.com/education/neet-ug-2026-cancelled-after-paper-leak-allegations-11828699' },
          { name: 'Suicides', url: 'https://www.etvbharat.com/en/state/neet-ug-2026-re-exam-aspirant-dies-by-suicide-in-hyderabad-enn26062102007' },
          { name: 'March', url: 'https://en.wikipedia.org/wiki/Sansad_Chalo_march' },
          { name: 'Resignation', url: 'https://gulfnews.com/world/asia/india/neet-row-india-education-minister-dharmendra-pradhan-resigns-amid-cjp-protests-1.500619809' },
        ],
      },
    ],
  },
  lucknow: {
    place: 'Lucknow', line: 'Three times power got away with it',
    cards: [
      {
        id: '1995', year: '1995', date: '2 June 1995', title: 'They came for Mayawati',
        alt: 'A crowd with sticks and red and green flags pushes through the gates of a dark guest house, where one upstairs window is lit',
        text: 'Mayawati’s BSP pulled out of Mulayam Singh Yadav’s government. Samajwadi Party men stormed the state guest house where she was meeting her MLAs. She locked herself in a room as they hurled abuse and beat on the door. His government was sacked; the next day she was Chief Minister. In 2019 the parties joined hands, and her case against him was reportedly dropped.',
        sources: [
          { name: 'The attack', url: 'https://mangalorean.com/how-june-2-changed-the-political-landscape-of-uttar-pradesh' },
          { name: 'Case dropped', url: 'https://www.india.com/news/india/1995-guest-house-scandal-at-akhileshs-request-mayawati-withdraws-case-against-mulayam-3835171/' },
        ],
      },
      {
        id: '2010', year: '2010', date: '27 October 2010', title: 'Two doctors shot dead',
        alt: 'A misty morning road strewn with files, banknotes, spectacles and a stethoscope, a rusting ambulance, and two men riding away on a motorcycle',
        text: 'Under Mayawati’s government, over Rs 5,500 crore of health money went unaccounted for. Lucknow’s medical chief, Vinod Arya, was shot dead; months later, so was his successor, B.P. Singh. Their deputy, a suspect, died in jail; the CBI called it suicide. One gunman got life in 2024. Her minister Babu Singh Kushwaha, arrested in 2012, is now a Samajwadi MP. His case is still in court.',
        sources: [
          { name: 'The money', url: 'https://www.theweek.in/news/india/2024/07/03/nrhm-corruption-case-life-imprisonment-for-prime-accused-for-killing-2-chief-medical-officers.html' },
          { name: 'Verdict', url: 'https://www.tribuneindia.com/news/india/cbi-court-sentences-man-to-life-imprisonment-for-killing-2-cmos-in-lucknow-636414' },
          { name: 'Arrest', url: 'https://www.dnaindia.com/india/report-nrhm-scam-cbi-arrests-bs-kushwaha-ram-prasad-jaiswal-1657990' },
          { name: 'Case today', url: 'https://bharatsamachartv.in/prayagraj-sp-mp-babu-singh-kushwaha-challenges-nrhm-scam-case-in-allahabad-high-court-seeks-quashing-of-charge-sheet/' },
        ],
      },
      {
        id: '2020', year: '2020', date: '30 September 2020', title: '32 accused, nobody guilty',
        alt: 'An empty courtroom with rows of empty chairs, walls of old case files, and one broken brick labelled evidence on the table',
        text: 'In 1992 a mob tore down the Babri Masjid in Ayodhya. BJP Chief Minister Kalyan Singh had promised the Supreme Court it would be safe. An official inquiry found the demolition was planned. The Supreme Court called it an “egregious violation of the rule of law”. After 28 years, a Lucknow court found no proof of a conspiracy and acquitted all 32 surviving accused, L.K. Advani among them.',
        sources: [
          { name: 'Verdict', url: 'https://gulfnews.com/world/asia/india/all-acquitted-in-babri-masjid-demolition-case-1.1601444652860' },
          { name: 'Inquiry', url: 'https://en.wikipedia.org/wiki/Demolition_of_the_Babri_Masjid' },
          { name: 'Promise', url: 'https://en.wikipedia.org/wiki/Kalyan_Singh' },
        ],
      },
    ],
  },
}
