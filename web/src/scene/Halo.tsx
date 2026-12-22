import { useMemo } from 'react'
import { AdditiveBlending, Color, DoubleSide } from 'three'
import type { Vec3 } from '../config/characters'

const VERTEX = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }'
const FRAGMENT = 'varying vec2 vUv; uniform vec3 color; uniform float power; void main() { float d = length(vUv - 0.5) * 2.0; gl_FragColor = vec4(color, power * pow(max(0.0, 1.0 - d), 2.6)); }'

export interface HaloProps { at: Vec3; radius: number; color: string; power: number }

/** Soft glow added over what is behind it. */
export function Halo({ at, radius, color, power }: HaloProps) {
  const uniforms = useMemo(() => ({ color: { value: new Color(color).convertLinearToSRGB() }, power: { value: power } }), [color, power])
  return (
    <mesh position={at} raycast={() => null}>
      <planeGeometry args={[radius * 2, radius * 2]} />
      <shaderMaterial vertexShader={VERTEX} fragmentShader={FRAGMENT} uniforms={uniforms} transparent depthWrite={false} blending={AdditiveBlending} side={DoubleSide} toneMapped={false} />
    </mesh>
  )
}
