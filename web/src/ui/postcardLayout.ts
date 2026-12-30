/** Where the postcards hang on their page and how the thread runs between them, in pixels from the page's top left. */
export interface Hung { x: number; y: number; tilt: number }
export interface Layout {
  cards: Hung[]
  /** A card's size when it is open for reading, and how much smaller it hangs. */
  open: { w: number; h: number; scale: number }
  /** Four lengths of thread: in from the left, between the cards, and out to the right. */
  thread: string[]
}

export function layOut(w: number, h: number): Layout {
  const tall = w < h * 1.05
  const cards: Hung[] = tall
    ? [{ x: 0.3, y: 0.27, tilt: -9 }, { x: 0.69, y: 0.485, tilt: 6 }, { x: 0.31, y: 0.7, tilt: -5 }]
    : [{ x: 0.2, y: 0.36, tilt: -13 }, { x: 0.5, y: 0.62, tilt: 6 }, { x: 0.8, y: 0.36, tilt: -8 }]
  for (const c of cards) { c.x *= w; c.y *= h }
  // Taller on an upright screen, for the text; the pictures are cropped to fit
  const shape = tall ? 0.86 : 1.22
  const ow = tall ? Math.min(w - 20, (h - 90) * shape, 420) : Math.min(w * 0.7, (h - 24) * shape, 560)
  const rest = tall ? Math.min(w * 0.43, h * 0.225 * shape) : Math.min(w * 0.25, h * 0.4 * shape)
  const open = { w: ow, h: ow / shape, scale: rest / ow }

  /** A point on a hanging card: -1 to 1 across and down. */
  const on = (i: number, u: number, v: number) => {
    const { x, y, tilt } = cards[i], a = (tilt * Math.PI) / 180, px = (u * rest) / 2, py = (v * rest) / shape / 2
    return [x + px * Math.cos(a) - py * Math.sin(a), y + px * Math.sin(a) + py * Math.cos(a)] as const
  }
  const curve = (...p: (readonly [number, number])[]) => `M${p[0].map(Math.round)} C${p.slice(1).map((q) => q.map(Math.round).join(' ')).join(' ')}`
  const off = Math.max(w * 0.03, 14)
  if (tall) {
    const a = on(0, -0.9, 0), b = on(0, 0.3, 0.9), c = on(1, -0.9, 0.1), d = on(1, 0.1, 0.9), e = on(2, 0.9, 0), f = on(2, 0.5, 0.9)
    return { cards, open, thread: [
      curve([-off, h * 0.36], [w * 0.02, h * 0.3], [a[0] - w * 0.08, a[1] + 4], a),
      curve(b, [b[0] + 4, b[1] + h * 0.07], [c[0] - w * 0.16, c[1] + h * 0.02], c),
      curve(d, [d[0] + 6, d[1] + h * 0.08], [e[0] + w * 0.2, e[1] + h * 0.02], e),
      curve(f, [f[0] + w * 0.06, f[1] + h * 0.06], [w * 0.86, h * 0.8], [w + off, h * 0.77]),
    ] }
  }
  const a = on(0, -0.9, -0.1), b = on(0, 0.25, 0.9), c = on(1, -0.9, 0.2), d = on(1, 0.9, 0.05), e = on(2, -0.9, 0), f = on(2, 0.9, -0.3)
  return { cards, open, thread: [
    curve([-off, h * 0.56], [0, h * 0.44], [a[0] - w * 0.05, a[1]], a),
    curve(b, [b[0] + w * 0.05, b[1] + h * 0.12], [c[0] - w * 0.13, c[1] + h * 0.02], c),
    curve(d, [d[0] + w * 0.11, d[1] - h * 0.02], [e[0] - w * 0.07, e[1] + h * 0.03], e),
    curve(f, [f[0] + w * 0.06, f[1] + h * 0.01], [w * 0.98, h * 0.42], [w + off, h * 0.58]),
  ] }
}
