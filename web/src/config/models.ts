/** A rigged character model: where it lives, which clips it plays, and how tall it is in its file. */
export interface ModelSpec {
  /** Path under `public/`, without the base URL. */
  path: string
  /** Looped clip. */
  idle: string
  /** Played once when the character speaks, then back to idle. */
  talk: string
  /** Height of the head in its file with the idle pose applied, feet at y = 0. Leave out hair that stands above the head. */
  height: number
  /** Height in its file of the underside of the thighs, where the bench goes. Ignore cloth that hangs lower. */
  seat: number
}

export const MODELS: Record<string, ModelSpec> = {
  // His cap top is at 1.297. The larger height scales him down so he sits on the baked bench
  akhilesh: { path: 'models/akhilesh.glb', idle: 'sit_idle', talk: 'sit_talk', height: 1.34, seat: 0.4 },
  // His head is at 1.281, 1.313 with the hair. The larger height scales him down so he sits on the baked bench
  rahul: { path: 'models/rahul.glb', idle: 'sit_idle', talk: 'sit_talk', height: 1.34, seat: 0.4 },
  // Her head is at 1.263, 1.286 with the hair. The larger height scales her down so she sits on the baked bench
  mamata: { path: 'models/mamata.glb', idle: 'sit_idle', talk: 'sit_talk', height: 1.34, seat: 0.4 },
  // Her head is at 1.272, 1.303 with the hair. The larger height scales her down so she sits on the baked bench
  nirmala: { path: 'models/nirmala.glb', idle: 'sit_idle', talk: 'sit_talk', height: 1.34, seat: 0.4 },
  // His head is at 1.238. The larger height scales him down so he sits on the baked bench
  gadkari: { path: 'models/gadkari.glb', idle: 'sit_idle', talk: 'sit_talk', height: 1.327, seat: 0.4 },
  // His head is at 1.298, 1.335 with the hair. The larger height scales him down so he sits on the baked bench
  ravi: { path: 'models/ravi.glb', idle: 'sit_idle', talk: 'sit_talk', height: 1.34, seat: 0.4 },
}
