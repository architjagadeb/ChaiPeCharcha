/** A line's recording is named after the line itself, so a line that is changed has no voice until it is recorded again. */
export function voiceId(line) {
  let h = 0xcbf29ce484222325n
  for (const byte of new TextEncoder().encode(line)) h = ((h ^ BigInt(byte)) * 0x100000001b3n) & 0xffffffffffffffffn
  return h.toString(36)
}
