/** A phone or tablet: worked by touch, with no mouse. A touch-screen laptop is not one. */
export const HANDHELD = window.matchMedia('(hover: none) and (pointer: coarse)').matches

/** Milliseconds without a sound before asking for a tap on the video. Sooner where the video is not in view to be tapped. */
export const patience = (ms: number) => (HANDHELD ? 4000 : ms)

/**
 * How a song's video is to be shown, for `data-on`. Computers show it whenever it plays. Phones only play it, `heard`,
 * and show it just while the browser wants a tap on the video itself before it will start.
 */
export const tv = (on: boolean, wantsTap = false) => (!on ? 'false' : HANDHELD && !wantsTap ? 'heard' : 'true')
