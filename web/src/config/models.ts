/** A rigged character model: where it lives, which clips it plays, and how tall it is in its file. */
export interface ModelSpec {
  /** Path under `public/`, without the base URL. */
  path: string
  /** Looped clip. */
  idle: string
  /** Played once when the character speaks, then back to idle. */
  talk: string
  /** Height of the model in its file with the idle pose applied, feet at y = 0. */
  height: number
}

export const MODELS: Record<string, ModelSpec> = {
  akhilesh: { path: 'models/akhilesh.glb', idle: 'sit_idle', talk: 'sit_talk', height: 1.32 },
  rahul: { path: 'models/rahul.glb', idle: 'sit_idle', talk: 'sit_talk', height: 1.31 },
  mamata: { path: 'models/mamata.glb', idle: 'sit_idle', talk: 'sit_talk', height: 1.32 },
  nirmala: { path: 'models/nirmala.glb', idle: 'sit_idle', talk: 'sit_talk', height: 1.31 },
}
