import { CanvasTexture, SRGBColorSpace } from 'three'

/** Original signage drawn at runtime, so the greybox ships no image files. */
export function signTexture(lines: string[], bg: string, fg: string, w: number, h: number): CanvasTexture {
  const canvas = document.createElement('canvas')
  canvas.width = w
  canvas.height = h
  const ctx = canvas.getContext('2d')
  if (ctx) {
    ctx.fillStyle = bg
    ctx.fillRect(0, 0, w, h)
    ctx.strokeStyle = fg
    ctx.lineWidth = 10
    ctx.strokeRect(14, 14, w - 28, h - 28)
    ctx.fillStyle = fg
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
    const row = (h - 60) / lines.length
    lines.forEach((line, i) => {
      let size = Math.floor(row * 0.7)
      const font = () => `800 ${size}px "Avenir Next", "Kohinoor Devanagari", system-ui, sans-serif`
      ctx.font = font()
      const width = ctx.measureText(line).width
      if (width > w - 90) {
        size = Math.floor((size * (w - 90)) / width)
        ctx.font = font()
      }
      ctx.fillText(line, w / 2, 30 + row * (i + 0.5))
    })
  }
  const texture = new CanvasTexture(canvas)
  texture.colorSpace = SRGBColorSpace
  texture.anisotropy = 4
  return texture
}
