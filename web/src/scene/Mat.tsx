import type { Side } from 'three'

interface Props { color: string; roughness?: number; metalness?: number; side?: Side }

export function Mat({ roughness = 0.85, metalness = 0, ...rest }: Props) {
  return <meshStandardMaterial roughness={roughness} metalness={metalness} {...rest} />
}
