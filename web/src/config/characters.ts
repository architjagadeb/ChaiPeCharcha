export type Vec3 = [number, number, number]
export type Side = 'seller' | 'ruling' | 'opposition'
export type Hair = 'short' | 'bob' | 'swept' | 'bun' | 'thin'

export interface Look {
  skin: string
  hair: Hair
  hairColor: string
  top: string
  legs: string
  /** Width and depth of the torso, 1 = average. */
  build: number
  headShape: Vec3
  beard?: 'full' | 'stubble'
  moustache?: boolean
  glasses?: boolean
  jacket?: string
  drape?: { color: string; border: string }
  cap?: string
}

export interface Seat {
  /** Head centre. Everything else is measured down from it. */
  head: Vec3
}

export interface Character {
  id: string
  name: string
  side: Side
  /** Placeholder copy, not a quote. */
  line: string
  look: Look
  desktop: Seat
  portrait: Seat
}

// Order is the keyboard order: seller, then each bench from back to front.
export const CHARACTERS: Character[] = [
  {
    id: 'modi',
    name: 'Narendra Modi',
    side: 'seller',
    line: 'Friends, ye lo aapki chai',
    look: {
      skin: '#d89c73', hair: 'short', hairColor: '#f1efe9', top: '#f0e6d2', legs: '#e8e0d0',
      build: 1.08, headShape: [1, 1.02, 0.97], beard: 'full', moustache: true, glasses: true, jacket: '#c9661f',
    },
    desktop: { head: [0, 1.78, -1.5] },
    portrait: { head: [0, 2.05, -1.9] },
  },
  {
    id: 'ravi',
    name: 'Ravi Kishan',
    side: 'ruling',
    line: 'Ek kadak chai idhar bhi!',
    look: {
      skin: '#c98d62', hair: 'swept', hairColor: '#17120f', top: '#d9a21b', legs: '#efe7d8',
      build: 1, headShape: [0.96, 1.05, 0.96], moustache: true,
    },
    desktop: { head: [-1.35, 1.28, -0.95] },
    portrait: { head: [-0.72, 1.45, -1.15] },
  },
  {
    id: 'nirmala',
    name: 'Nirmala Sitharaman',
    side: 'ruling',
    line: 'Chai ka hisaab likh lijiye.',
    look: {
      skin: '#c7906a', hair: 'bob', hairColor: '#a9a5a0', top: '#6d2f52', legs: '#7b3a5f',
      build: 0.9, headShape: [0.95, 1, 0.95], glasses: true, drape: { color: '#8c4a6e', border: '#e0b45a' },
    },
    desktop: { head: [-1.68, 1.28, 0] },
    portrait: { head: [-0.86, 1.18, 0.15] },
  },
  {
    id: 'gadkari',
    name: 'Nitin Gadkari',
    side: 'ruling',
    line: 'Sadak wali chai, sabse badhiya.',
    look: {
      skin: '#d29a70', hair: 'thin', hairColor: '#77716b', top: '#cfd8e6', legs: '#e9e4da',
      build: 1.28, headShape: [1.1, 0.98, 1], glasses: true, moustache: true,
    },
    desktop: { head: [-1.85, 1.28, 0.95] },
    portrait: { head: [-0.5, 0.98, 1.55] },
  },
  {
    id: 'akhilesh',
    name: 'Akhilesh Yadav',
    side: 'opposition',
    line: 'Ek chai aur, garam wali.',
    look: {
      skin: '#c68a60', hair: 'short', hairColor: '#1b1512', top: '#f2eee4', legs: '#f2eee4',
      build: 1.02, headShape: [1, 1, 0.97], moustache: true, jacket: '#2b2b33', cap: '#c3262b',
    },
    desktop: { head: [1.35, 1.28, -0.95] },
    portrait: { head: [0.72, 1.45, -1.15] },
  },
  {
    id: 'mamata',
    name: 'Mamata Banerjee',
    side: 'opposition',
    line: 'Chai ke saath muri bhi chahiye.',
    look: {
      skin: '#cf9570', hair: 'bun', hairColor: '#2a2320', top: '#f4f1ea', legs: '#f4f1ea',
      build: 0.95, headShape: [1.02, 0.97, 0.97], glasses: true, drape: { color: '#fbf9f4', border: '#2456b8' },
    },
    desktop: { head: [1.68, 1.28, 0] },
    portrait: { head: [0.86, 1.18, 0.15] },
  },
  {
    id: 'rahul',
    name: 'Rahul Gandhi',
    side: 'opposition',
    line: 'Bhaiya, adrak thoda zyada.',
    look: {
      skin: '#d6a078', hair: 'swept', hairColor: '#2e241e', top: '#fafafa', legs: '#3d4c66',
      build: 1.05, headShape: [0.98, 1.04, 0.97], beard: 'stubble',
    },
    desktop: { head: [1.85, 1.28, 0.95] },
    portrait: { head: [0.5, 0.98, 1.55] },
  },
]
