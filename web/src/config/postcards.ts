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
}
