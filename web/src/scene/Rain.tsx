import { useFrame, useThree } from '@react-three/fiber'
import { useEffect, useMemo } from 'react'
import { BufferAttribute, DoubleSide, InstancedBufferAttribute, InstancedBufferGeometry, ShaderMaterial, Vector4 } from 'three'
import type { Mode } from '../config/layout'
import { ROOF, TARP } from '../config/scenes'

/*
 * Falling rain, rings where it lands, and drips off the roof and tarpaulins. All three are drawn on the graphics card
 * from a list of random numbers. No rain
 * falls under the roof or the tarpaulins over the benches.
 */
const DRY = `
uniform vec4 roof; uniform vec4 tarp; uniform float time;
float hash(float n) { return fract(sin(n) * 43758.5453); }
bool dry(vec3 p) {
  float x = abs(p.x);
  return (x < roof.x + 0.1 && p.z > roof.z - 0.1 && p.z < roof.y + 0.1) || (x > tarp.x - 0.06 && x < tarp.y + 0.1 && p.z >= roof.y && p.z < tarp.z + 0.1);
}`

const DROP_VERTEX = `
attribute vec4 seed; varying float vAlong; varying vec3 vTint; ${DRY}
void main() {
  float speed = 7.5 + 3.0 * seed.w, fall = seed.y + time * speed / 8.0, lap = floor(fall);
  vec3 at = vec3((hash(seed.x * 91.7 + lap) - 0.5) * 22.0, (1.0 - fract(fall)) * 8.0, mix(-9.6, 5.0, seed.z));
  at.x += (at.y - 4.0) * 0.07;
  float size = dry(at) ? 0.0 : 1.0, depth = distance(at, cameraPosition);
  vec3 p = at; p.y += position.y * (0.26 + 0.2 * seed.w) * size; p.x += position.y * 0.02 * size + position.x * size * (0.0022 + 0.0011 * depth);
  vAlong = position.y;
  // Lit by the street lamps as it passes them
  float warm = exp(-0.35 * dot(at.xz - vec2(-9.3, -8.1), at.xz - vec2(-9.3, -8.1))) + exp(-0.35 * dot(at.xz - vec2(6.3, -8.1), at.xz - vec2(6.3, -8.1)));
  float white = exp(-1.4 * dot(at.xz - vec2(-2.88, -1.6), at.xz - vec2(-2.88, -1.6))) * step(at.y, 2.9);
  vTint = vec3(0.68, 0.77, 0.9) + warm * vec3(0.5, 0.2, -0.1) + white * 0.4;
  gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.0);
}`
const DROP_FRAGMENT = 'varying float vAlong; varying vec3 vTint; void main() { gl_FragColor = vec4(vTint, 0.4 * smoothstep(1.0, 0.1, vAlong) * smoothstep(0.0, 0.1, vAlong)); }'

const RING_VERTEX = `
attribute vec4 seed; varying vec2 vAt; varying float vAge; ${DRY}
void main() {
  float beat = seed.y + time * (1.3 + 0.7 * seed.w), lap = floor(beat); vAge = fract(beat);
  vec3 at = vec3((hash(seed.x * 57.3 + lap * 1.7) - 0.5) * 15.0, 0.0, mix(-8.8, 4.4, hash(seed.z * 71.9 + lap * 2.3)));
  at.y = at.z < -4.5 ? 0.09 : 0.012;
  float size = dry(at) || (at.z < -4.3 && at.z > -4.8) ? 0.0 : 0.03 + (0.07 + 0.06 * seed.w) * vAge;
  vAt = position.xy; at.xz += position.xy * size;
  gl_Position = projectionMatrix * viewMatrix * vec4(at, 1.0);
}`
const RING_FRAGMENT = `varying vec2 vAt; varying float vAge;
void main() { float d = length(vAt); gl_FragColor = vec4(0.72, 0.8, 0.92, 0.6 * (1.0 - vAge) * smoothstep(0.24, 0.0, abs(d - 0.75))); }`

const DRIP_VERTEX = `
attribute vec4 seed; varying float vAlong; ${DRY}
void main() {
  float beat = seed.y + time * (0.55 + 0.5 * seed.w), t = fract(beat) * 1.5;
  // Most of the water runs to the tarpaulins' outer edges; some falls from the roof between them
  bool gap = seed.z < 0.2;
  float y = (gap ? roof.w : tarp.w + 0.05) - 4.9 * t * t;
  vec3 at = gap ? vec3((seed.x * 2.0 - 1.0) * tarp.x, y, roof.y + 0.04)
    : vec3(sign(seed.x - 0.5) * (tarp.y - 0.02), y, mix(tarp.z, roof.y, pow(fract(seed.x * 2.0), 1.6)));
  float size = y < 0.0 ? 0.0 : 1.0; vAlong = position.y;
  at.y += position.y * (0.03 + 0.16 * t) * size; at.x += position.x * 0.006 * size;
  gl_Position = projectionMatrix * viewMatrix * vec4(at, 1.0);
}`
const DRIP_FRAGMENT = 'varying float vAlong; void main() { gl_FragColor = vec4(0.95, 0.88, 0.78, 0.5 * smoothstep(1.0, 0.2, vAlong)); }'

/** Many copies of one small quad, each with four random numbers. `flat` centres it for rings; otherwise it stands on its end. */
function quads(count: number, flat: boolean) {
  const g = new InstancedBufferGeometry()
  const y = flat ? -1 : 0
  g.setAttribute('position', new BufferAttribute(new Float32Array([-1, y, 0, 1, y, 0, 1, 1, 0, -1, 1, 0]), 3))
  g.setIndex([0, 1, 2, 0, 2, 3])
  g.setAttribute('seed', new InstancedBufferAttribute(Float32Array.from({ length: count * 4 }, Math.random), 4))
  g.instanceCount = count
  return g
}

export function Rain({ mode, still }: { mode: Mode; still: boolean }) {
  const small = useThree((s) => Math.min(s.size.width, s.size.height)) < 600
  const roof = ROOF[mode]
  const tarp = TARP[mode]
  const layers = useMemo(() => {
    const uniforms = { time: { value: 0 }, roof: { value: new Vector4(roof.halfWidth, roof.front, roof.back, roof.height) }, tarp: { value: new Vector4(tarp.inner, tarp.outer, tarp.front, tarp.low) } }
    const layer = (count: number, flat: boolean, vertexShader: string, fragmentShader: string) => ({
      geometry: quads(count, flat),
      material: new ShaderMaterial({ vertexShader, fragmentShader, uniforms, transparent: true, depthWrite: false, side: DoubleSide, toneMapped: false }),
    })
    return [
      layer(small ? 1100 : 2600, false, DROP_VERTEX, DROP_FRAGMENT),
      layer(small ? 200 : 420, true, RING_VERTEX, RING_FRAGMENT),
      layer(small ? 24 : 44, false, DRIP_VERTEX, DRIP_FRAGMENT),
    ]
  }, [small, roof, tarp])
  useEffect(() => () => layers.forEach(({ geometry, material }) => { geometry.dispose(); material.dispose() }), [layers])
  // The layers share one clock
  useFrame(({ clock }) => { layers.forEach(({ material }) => { material.uniforms.time.value = clock.elapsedTime }) })
  if (still) return null
  return layers.map(({ geometry, material }, i) => <mesh key={i} geometry={geometry} material={material} frustumCulled={false} raycast={() => null} renderOrder={2} />)
}
