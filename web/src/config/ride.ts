/**
 * The auto ride from Kashmir to Kanyakumari. All of it is parody written for this site: no real quotes, and nothing
 * claimed about a real person.
 */
/** A city modelled in blender/ride/cities, with its light baked in. Distances are from where the auto halts, ahead being more. */
export interface City {
  /** Which of the auto's three pictures suits it. */
  light: 'day' | 'golden' | 'night'
  /** The road falls into an underpass: from, to, and how deep. Same numbers as RAMP in the city's Blender file. */
  ramp: [from: number, to: number, drop: number]
  /** Where the view turns while the auto stands: radians left and up, and how narrow it gets. */
  view: { yaw: number; pitch: number; fov: number }
  /** Tints the traffic, which is modelled in plain daylight. */
  tint: string
  wind: number
  /** Traffic coming the other way: what, and how far round its loop it starts. */
  traffic: [kind: 'erick' | 'rick' | 'car' | 'cab' | 'kaali' | 'bus' | 'tonga' | 'tram', at: number][]
  /** Pigeons, or gulls, sit here until the auto comes, then circle here. */
  birds?: { gulls?: boolean; ground: [x: number, ahead: number]; sky: [x: number, up: number, ahead: number] }
  /** After dark: headlamps shine, and lit windows are not tinted. */
  lamps?: boolean
  /** Shikaras, or ferries, gliding on the water: how far to the right, where along the road they start, and which way they go.
   *  Ferries and fishing boats cross from side to side: how far ahead, how far to the right they start, and which way, 0 being at anchor. */
  boats?: { water: number; kind?: 'ferry' | 'vallam'; list: [x: number, ahead: number, way: 1 | -1 | 0][] }
  snow?: boolean
  /** Rain, a wet road, a clouded sky, and waves that break on a sea wall on the left. */
  rain?: boolean
  /** An open sea ahead, at this height: its waves, and the sun on them. */
  sea?: number
  /** Clouds in a dry sky, 0 to 0.4. */
  clouds?: number
  /** The shower is over: puddles, and clouds. */
  wet?: boolean
  /** A queue facing our way that does not move, in place of traffic. */
  jam?: boolean
  /** A train coming the other way: how far right its line is and how high, and a new one every so many seconds. */
  train?: { kind: 'local' | 'metro'; track: [x: number, height: number]; every: number }
  kites?: boolean
  /** Smoke over a stove: how far to the right, how high, and how far ahead of the halt. */
  smoke?: [x: number, height: number, ahead: number, size?: number][]
  /** Drifting smoke or mist, 0 to 1. */
  haze: number
}
export interface Stop {
  id: string
  name: string
  place: string
  story: string
  /** The city's song: a label's or artist's own YouTube upload, and the second its best part starts at. */
  song: { id: string; from: number; title: string }
  /** The air at this stop. It changes inside the tunnels. */
  sky: string
  horizon: string
  fog: [near: number, far: number]
  /** Where the sun or its glow stands, and its colour. */
  sun: [x: number, y: number, z: number]
  glow: string
  city: City
}

export const STOPS: Stop[] = [
  {
    id: 'srinagar', name: 'Srinagar', place: 'Dal Lake',
    story: 'Dal Lake jam gayi, par bayaanbaazi garam hai. Neta photo kheench ke chale gaye, shikara wala wahin hai.',
    song: { id: 'vz2vQBtFbb8', from: 12, title: 'Bumbro Bumbro' },
    sky: '#7ea8d6', horizon: '#dfe4ec', fog: [90, 640], sun: [-0.62, 0.42, -0.42], glow: '#fff0d4',
    city: {
      light: 'day', ramp: [15, 55, 0], view: { yaw: 0.12, pitch: 0.06, fov: 52 }, tint: '#f1f3fb', wind: 0.4, haze: 0.28, snow: true,
      traffic: [['car', 20], ['rick', 90], ['bus', 165]],
      boats: { water: -1, list: [[-13.6, 26, 1], [-14.2, -30, -1], [-39, 40, -1]] },
    },
  },
  {
    id: 'delhi', name: 'Delhi', place: 'India Gate',
    story: 'Yahan do cheezein saaf nahi hoti: hawa aur neeyat. Committee bani thi, report smog mein kho gayi.',
    song: { id: 'sPkthMfeWMY', from: 130, title: 'Dilli-6' },
sky: '#b9a48f', horizon: '#e9bd92', fog: [45, 430], sun: [-0.19, 0.25, -1], glow: '#ffd9a0',
    city: {
      light: 'golden', ramp: [15, 55, 4.7], view: { yaw: -0.02, pitch: 0.085, fov: 50 }, tint: '#ffdcb8', wind: 0.5, haze: 0.5,
      traffic: [['erick', 0], ['bus', 62], ['rick', 104], ['car', 150], ['erick', 188]],
      birds: { ground: [0.9, 13], sky: [0, 17, 62] },
    },
  },
  {
    id: 'lucknow', name: 'Lucknow', place: 'Rumi Darwaza',
    story: 'Yahan taana bhi "aap" laga ke dete hain. Sarkar naam badalti rehti hai, gaddhe apni jagah pe kaayam hain.',
    song: { id: 'plUxChXs3w8', from: 63, title: 'Kajra Re' },
    sky: '#5f8fc4', horizon: '#f6cf9c', fog: [70, 520], sun: [-0.34, 0.5, 0.85], glow: '#ffe2a0',
    city: {
      light: 'golden', ramp: [15, 55, 0], view: { yaw: 0, pitch: 0.12, fov: 52 }, tint: '#ffdfb4', wind: 0.6, haze: 0.16, kites: true,
      traffic: [['tonga', 0], ['rick', 52], ['car', 98], ['tonga', 142], ['erick', 190]],
      birds: { ground: [0.6, 25], sky: [0, 21, 46] },
      smoke: [[-4.75, 1.15, 10.05], [-5.7, 1.2, 14.2]],
    },
  },
  {
    id: 'kolkata', name: 'Kolkata', place: 'Howrah Bridge',
    story: 'Do log mile toh adda, chaar mile toh michhil. Kaam kal hoga, aaj khela hai.',
    song: { id: 'SD4Z8dlZPd8', from: 42, title: 'Genda Phool' },
    sky: '#0f2460', horizon: '#5b4a80', fog: [110, 900], sun: [0.24, -0.1, -1], glow: '#f0784a',
    city: {
      light: 'night', ramp: [15, 55, 4.7], view: { yaw: 0.05, pitch: 0.1, fov: 52 }, tint: '#b3a39c', wind: 0.4, haze: 0.05, lamps: true,
      traffic: [['tram', 0], ['cab', 34], ['cab', 78], ['bus', 124], ['cab', 160], ['rick', 196]],
      birds: { ground: [-1.2, 11], sky: [-12, 20, 62] },
      boats: { water: -1.3, kind: 'ferry', list: [[74, -20, 1], [98, -105, 1], [84, -190, 1]] },
      smoke: [[-5.2, 1.4, 8.5, 0.4]],
    },
  },
  {
    id: 'mumbai', name: 'Mumbai', place: 'Marine Drive',
    story: 'Local mein seat milna mushkil, party badalna aasaan. Subah ek gut, shaam ko doosra, platform wahi.',
    song: { id: 'v394f7XxOzQ', from: 0, title: 'Vaat Majhi Baghtoy Rickshawala' },
    sky: '#3d4a60', horizon: '#9c8f94', fog: [70, 620], sun: [-0.75, 0.03, -0.9], glow: '#f0a06a',
    city: {
      light: 'night', ramp: [15, 55, 4.7], view: { yaw: 0, pitch: 0.08, fov: 52 }, tint: '#a39c9c', wind: 1.7,
      traffic: [['kaali', 8], ['kaali', 44], ['bus', 84], ['kaali', 122], ['car', 156], ['kaali', 200]],
      lamps: true, rain: true, train: { kind: 'local', track: [12.6, 4.67], every: 28 }, smoke: [[-5.4, 1.15, 9.5, 0.7]], haze: 0.35,
    },
  },
  {
    id: 'bengaluru', name: 'Bengaluru', place: 'Vidhana Soudha',
    story: 'Traffic itna slow hai ki MLA resort pahunche, usse pehle sarkar gir gayi.',
    song: { id: 'TnyWMhSqyjY', from: 72, title: 'Salaam Rocky Bhai' },
    sky: '#0e0f2c', horizon: '#46295e', fog: [110, 700], sun: [0.1, -0.3, -1], glow: '#c04a7c',
    city: {
      light: 'night', ramp: [15, 55, 4.7], view: { yaw: -0.02, pitch: 0.09, fov: 53 }, tint: '#a9a0b8', wind: 0.7,
      traffic: [], lamps: true, wet: true, jam: true, train: { kind: 'metro', track: [-8.25, 8.86], every: 24 },
      smoke: [[6.2, 1.4, 6.2, 0.7], [2.5, 0.3, -9, 0.5]], haze: 0.25,
    },
  },
  {
    id: 'kanyakumari', name: 'Kanyakumari', place: 'Teen samundar',
    story: 'Desh yahan khatam hota hai, vaade nahi. Teen samundar mil gaye, teen partiyan nahi mili.',
    song: { id: 'fRD_3vJagxk', from: 163, title: 'Vaathi Coming' },
    sky: '#4a4f92', horizon: '#f98f5c', fog: [130, 900], sun: [-0.03, 0.066, -1], glow: '#ffdc8a',
    city: {
      light: 'golden', ramp: [15, 55, 0], view: { yaw: 0, pitch: 0.08, fov: 52 }, tint: '#ffdcbc', wind: 1.4,
      traffic: [], sea: -2.1, clouds: 0.4,
      birds: { gulls: true, ground: [-1.5, 24], sky: [4, 11, 42] },
      boats: { water: -2.05, kind: 'vallam', list: [[104, -30, 1], [112, 20, -1], [108, -120, 1], [52, 9, 0], [60, -9, 0]] },
      smoke: [[6.4, 1.4, -11, 0.6]], haze: 0.2,
    },
  },
]

export const DRIVER = { name: 'Auto wale bhaiya', start: 'Kashmir se Kanyakumari? Baitho. Meter kharab hai.' }
export const END = {
  title: 'Aa gaya Kanyakumari!',
  fare: '₹15,00,000',
  bill: 'Khaate mein aate hi de dena. Chhutta nahi hai.',
}
export const SHARE = { title: 'Chai Pe Charcha', text: 'Auto se Kashmir se Kanyakumari ghoom aaya. Kiraya sirf 15 lakh.' }

/** Metres from one stop to the next, and where along the road the first one is. */
export const GAP = 170, FIRST = 62
export const stopAt = (i: number) => FIRST + i * GAP
/** Where a city's street begins and ends, from its halt. A tunnel joins it to the next. */
export const ENTRY = -67, EXIT = 55

/** How fast the auto is going, 0 to 1, for its sound. Written by the scene. */
export const pace = { now: 0 }
