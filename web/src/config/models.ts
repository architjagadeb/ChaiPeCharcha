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
}

export const MODELS: Record<string, ModelSpec> = {
  akhilesh: { path: 'models/akhilesh.glb', idle: 'sit_idle', talk: 'sit_talk', height: 1.32 },
  rahul: { path: 'models/rahul.glb', idle: 'sit_idle', talk: 'sit_talk', height: 1.32 },
  mamata: { path: 'models/mamata.glb', idle: 'sit_idle', talk: 'sit_talk', height: 1.31 },
  nirmala: { path: 'models/nirmala.glb', idle: 'sit_idle', talk: 'sit_talk', height: 1.31 },
  gadkari: { path: 'models/gadkari.glb', idle: 'sit_idle', talk: 'sit_talk', height: 1.34 },
  // 1.38 to the top of his quiff
  ravi: { path: 'models/ravi.glb', idle: 'sit_idle', talk: 'sit_talk', height: 1.325 },
}
