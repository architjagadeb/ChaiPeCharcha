/** The public YouTube playlist the radio plays, in its own order. Songs added there show up here by themselves. */
export const PLAYLIST = 'PLTsuk4pHz5tM'
export const STATION = 'Chai Pe Charcha Radio'

/** Tidy names for known songs. Any other song uses its YouTube title and channel. */
const SONGS: Record<string, [title: string, artist: string]> = {
  EjOrKketwTo: ['Ek Garam Chai Ki Pyali', 'Anu Malik'],
  lfJKW2lmQTQ: ['Rimjhim Gire Sawan', 'Kishore Kumar'],
  '1K6IjRZym7E': ['Yeh Shaam Mastani', 'Kishore Kumar'],
  ydgapb13HEE: ['Pyar Hua Iqrar Hua', 'Lata Mangeshkar, Manna Dey'],
  htMvfOfixuM: ['Ek Ladki Ko Dekha', 'Kumar Sanu'],
  zVIkOrnsbG0: ['Zindagi Ek Safar', 'Kishore Kumar'],
  CcrXejLuQ9M: ['Chala Jata Hoon', 'Kishore Kumar'],
  'dWqb-WqbGh8': ['O Sanam', 'Lucky Ali'],
  mt9xg0mmt28: ['Tum Se Hi', 'Mohit Chauhan'],
}

export function describe(id: string, title: string, channel: string) {
  const known = SONGS[id]
  if (known) return { title: known[0], artist: known[1] }
  return { title: title.split('|')[0].replace(/^(full |official )?(video|song|audio)\s*:/i, '').trim() || STATION, artist: channel }
}

/** The song the Alto plays as it tears past: the official upload, and the second to start from. */
export const CAR_SONG = { id: '_ijaEtNzZgw', from: 36 }
