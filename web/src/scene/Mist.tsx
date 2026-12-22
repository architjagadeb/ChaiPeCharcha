import { useFrame } from '@react-three/fiber'
import { useEffect, useMemo } from 'react'
import { Color, PlaneGeometry, ShaderMaterial } from 'three'

/*
 * Ground mist for the winter morning: a few tall sheets across the street, each a slowly drifting cloud that is
 * thickest near the ground. The one in front of the benches is faint, so faces stay clear.
 */
const VERTEX = `
varying vec3 vAt; void main() { vec4 p = modelMatrix * vec4(position, 1.0); vAt = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }`
const FRAGMENT = `
varying vec3 vAt; uniform float time; uniform float power; uniform float top; uniform vec3 color; uniform vec3 sun;
float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float a = 0.5, s = 0.0; for (int i = 0; i < 4; i++) { s += a * noise(p); p = p * 2.03 + 7.1; a *= 0.5; } return s; }
void main() {
  vec2 p = vAt.xy * vec2(0.16, 0.42) + vec2(time * 0.022 + vAt.z * 3.1, vAt.z);
  float cloud = smoothstep(0.22, 0.75, fbm(p + 0.6 * fbm(p * 1.8 - time * 0.015)));
  float low = smoothstep(0.0, 0.35, vAt.y) * pow(1.0 - clamp(vAt.y / top, 0.0, 1.0), 1.4);
  gl_FragColor = vec4(mix(color, sun, smoothstep(2.0, -12.0, vAt.x) * 0.6), power * low * (0.35 + 0.65 * cloud));
}`

const SHEETS = [
  { z: -10.2, top: 6.5, power: 0.5 },
  { z: -7.2, top: 5, power: 0.42 },
  { z: -4.4, top: 3.6, power: 0.4 },
  { z: 2.9, top: 0.9, power: 0.22 },
]

export function Mist({ still }: { still: boolean }) {
  const { geometry, sheets } = useMemo(() => ({
    geometry: new PlaneGeometry(40, 8),
    sheets: SHEETS.map(({ z, top, power }) => ({
      z,
      material: new ShaderMaterial({
        vertexShader: VERTEX, fragmentShader: FRAGMENT, transparent: true, depthWrite: false, toneMapped: false,
        uniforms: { time: { value: 0 }, power: { value: power }, top: { value: top }, color: { value: new Color('#dbe2e8').convertLinearToSRGB() }, sun: { value: new Color('#ffe6c4').convertLinearToSRGB() } },
      }),
    })),
  }), [])
  useEffect(() => () => { geometry.dispose(); sheets.forEach(({ material }) => material.dispose()) }, [geometry, sheets])
  useFrame(({ clock }) => { if (!still) sheets.forEach(({ material }) => { material.uniforms.time.value = clock.elapsedTime }) })
  return sheets.map(({ z, material }) => <mesh key={z} geometry={geometry} material={material} position={[0, 4, z]} raycast={() => null} renderOrder={1} />)
}
