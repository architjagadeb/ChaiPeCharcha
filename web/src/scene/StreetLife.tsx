import { useFrame } from '@react-three/fiber'
import { useLayoutEffect, useMemo, useRef } from 'react'
import {
  BufferAttribute, BufferGeometry, Color, DoubleSide, InstancedBufferAttribute, InstancedBufferGeometry, ShaderMaterial, Vector2, Vector4,
  type Group, type InterleavedBufferAttribute, type Mesh, type MeshBasicMaterial, type Object3D, type Points,
} from 'three'
import type { Vec3 } from '../config/characters'
import type { Look } from '../config/scenes'
import { Halo } from './Halo'

/* The parts of the street that move. Everything here holds still when the visitor prefers reduced motion. */

const LEAF_VERTEX = `
attribute vec3 centre; attribute vec4 turn; attribute vec4 tint; uniform float time; uniform float wind; varying vec3 vColor; varying float vDepth;
vec3 rotate(vec4 q, vec3 v) { return v + 2.0 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
void main() {
  vec4 at = modelMatrix * vec4(centre, 1.0);
  float seed = fract(sin(dot(centre.xy, vec2(127.1, 311.7))) * 437.5);
  // Slow gusts cross the street from left to right; leaves higher up move more
  float gust = 0.35 + 0.65 * smoothstep(-0.2, 1.0, sin(time * 0.42 - at.x * 0.22) + 0.45 * sin(time * 0.97 - at.x * 0.5 + at.z));
  float reach = wind * gust * smoothstep(1.2, 5.0, at.y);
  at.x += reach * (0.06 * sin(time * 1.25 + at.y * 1.1 + at.z) + 0.018 * sin(time * 3.7 + seed * 6.3));
  at.y += reach * 0.02 * sin(time * 2.6 + seed * 6.3);
  float a = reach * 0.45 * sin(time * (3.0 + 2.5 * seed) + seed * 40.0);
  vec3 p = position; p.yz = mat2(cos(a), sin(a), -sin(a), cos(a)) * p.yz;
  at.xyz += rotate(normalize(turn), p) * tint.a * 0.2;
  vColor = tint.rgb * (1.0 + 0.1 * a);
  vec4 seen = viewMatrix * at; vDepth = -seen.z;
  gl_Position = projectionMatrix * seen;
}`
const LEAF_FRAGMENT = 'varying vec3 vColor; varying float vDepth; uniform vec4 mist; uniform vec2 reach; void main() { gl_FragColor = vec4(mix(vColor, mist.rgb, mist.a * smoothstep(reach.x, reach.y, vDepth)), 1.0); }'

/** One leaf shape drawn at every point stored in the street file. */
export function Leaves({ points, tint, look, still }: { points: Points; tint?: Uint8Array; look: Look; still: boolean }) {
  const { geometry, material, own } = useMemo(() => {
    const geometry = new InstancedBufferGeometry()
    geometry.setAttribute('position', new BufferAttribute(new Float32Array([-1.15, 0, 0, 0, -0.5, 0.12, 1.25, 0, -0.1, 0, 0.5, 0.12]), 3))
    geometry.setIndex([0, 1, 2, 0, 2, 3])
    const copy = (from: string, to: string, size: number) => {
      const a = points.geometry.getAttribute(from) as BufferAttribute | InterleavedBufferAttribute
      const out = new Float32Array(a.count * size)
      for (let i = 0; i < a.count; i++) for (let k = 0; k < size; k++) out[i * size + k] = a.getComponent(i, k)
      geometry.setAttribute(to, new InstancedBufferAttribute(out, size))
    }
    copy('position', 'centre', 3)
    copy('_turn', 'turn', 4)
    copy('color', 'tint', 4)
    geometry.instanceCount = points.geometry.getAttribute('position').count
    const material = new ShaderMaterial({ vertexShader: LEAF_VERTEX, fragmentShader: LEAF_FRAGMENT, side: DoubleSide, uniforms: { time: { value: 0 }, wind: { value: 1 }, mist: { value: new Vector4() }, reach: { value: new Vector2() } } })
    return { geometry, material, own: (geometry.getAttribute('tint').array as Float32Array).slice() }
  }, [points])
  useLayoutEffect(() => {
    const { wind, mist, reach } = material.uniforms
    const c = new Color(look.sky).convertLinearToSRGB()
    wind.value = look.wind
    mist.value.set(c.r, c.g, c.b, look.mist ? 1 : 0)
    reach.value.set(...look.fog)
  }, [material, look])
  // `tint` holds three bytes a leaf; the fourth number is its size and stays
  useLayoutEffect(() => {
    const shown = geometry.getAttribute('tint') as InstancedBufferAttribute
    shown.array.set(own)
    if (tint) for (let i = 0; i < shown.count; i++) shown.setXYZ(i, tint[i * 3] / 255, tint[i * 3 + 1] / 255, tint[i * 3 + 2] / 255)
    shown.needsUpdate = true
  }, [geometry, own, tint])
  useFrame(({ clock }) => { if (!still) material.uniforms.time.value = clock.elapsedTime })
  return <mesh geometry={geometry} material={material} position={points.position} scale={points.scale} frustumCulled={false} raycast={() => null} />
}

/** The open grocery shop on the left, whose tube light is on its way out. */
const TUBE_SHOP = { x: [-9.2, -5.8], y: [0.25, 2.6], z: -10.72 }

/** Dims what the tube lights, inside that shop only. Returns the brightness to drive. */
export function addTube(material: MeshBasicMaterial) {
  const tube = { value: 1 }
  material.onBeforeCompile = (shader) => {
    shader.uniforms.tube = tube
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vStreet;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvStreet = (modelMatrix * vec4(transformed, 1.0)).xyz;')
    const { x, y, z } = TUBE_SHOP
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vStreet; uniform float tube;')
      .replace('#include <map_fragment>', `#include <map_fragment>
        if (vStreet.x > ${x[0].toFixed(2)} && vStreet.x < ${x[1].toFixed(2)} && vStreet.y > ${y[0].toFixed(2)} && vStreet.y < ${y[1].toFixed(2)} && vStreet.z < ${z.toFixed(2)}) diffuseColor.rgb *= tube;`)
  }
  return tube
}

/** Mostly steady, with a short stutter now and then. Kept shallow and under three dips a second. */
export function Tube({ tube, still }: { tube: { value: number }; still: boolean }) {
  useFrame(({ clock }, delta) => {
    const t = clock.elapsedTime % 9.5
    const dip = !still && ((t > 5 && t < 5.09) || (t > 5.5 && t < 5.68) || (t > 6.2 && t < 6.28))
    tube.value += ((dip ? 0.5 : 1) - tube.value) * Math.min(1, delta * 30)
  })
  return null
}

const LAMPS = [-9.3, 6.3]
const RIDE = { from: 19, speed: 5.6, first: 5, gap: 11 }

/** Rides past every so often: left to right in the far lane, then back in the near lane. */
export function Scooter({ model, still }: { model: Object3D; still: boolean }) {
  const group = useRef<Group>(null)
  const material = (model as Mesh).material as MeshBasicMaterial
  useFrame(({ clock }) => {
    const g = group.current
    if (!g) return
    const ride = (RIDE.from * 2) / RIDE.speed
    const since = clock.elapsedTime - RIDE.first
    const turn = Math.floor(since / (ride + RIDE.gap))
    const t = since - turn * (ride + RIDE.gap)
    g.visible = !still && since > 0 && t < ride
    if (!g.visible) return
    const right = turn % 2 === 0
    const x = (right ? 1 : -1) * (t * RIDE.speed - RIDE.from)
    g.position.set(x, 0.055 + Math.abs(Math.sin(t * 9)) * 0.008, right ? -7.9 : -6.25)
    g.rotation.set(Math.sin(t * 1.3) * 0.02, right ? 0 : Math.PI, 0)
    // Brighter under the street lamps
    const lamp = LAMPS.reduce((sum, l) => sum + Math.exp(-(((x - l) / 2.6) ** 2)), 0)
    material.color.setScalar(0.55 + 0.6 * lamp)
  })
  return (
    <group ref={group} visible={false}>
      <primitive object={model} />
      <Halo at={[0.6, 1, 0]} radius={0.55} color="#fff0c8" power={0.9} />
      <Halo at={[-1.02, 0.68, 0]} radius={0.22} color="#ff2a14" power={0.8} />
      {/* Headlamp on the road */}
      <group position={[2.5, 0.03, 0]} rotation-x={-Math.PI / 2} scale={[1.9, 0.75, 1]}>
        <Halo at={[0, 0, 0]} radius={1} color="#ffe2a8" power={0.38} />
      </group>
    </group>
  )
}

const LAMP: Vec3 = [-2.88, 2.9, -1.6]
const MOTHS = 9
export function Moths({ still }: { still: boolean }) {
  const geometry = useMemo(() => new BufferGeometry().setAttribute('position', new BufferAttribute(new Float32Array(MOTHS * 3), 3)), [])
  const color = useMemo(() => new Color('#f3ecd8'), [])
  useFrame(({ clock }) => {
    if (still) return
    const p = geometry.getAttribute('position')
    for (let i = 0; i < MOTHS; i++) {
      const t = clock.elapsedTime * (1.1 + (i % 4) * 0.28) + i * 2.4
      const r = 0.17 + 0.13 * Math.sin(t * 0.73 + i)
      p.setXYZ(i, LAMP[0] + r * Math.cos(t * 2.1), LAMP[1] + 0.15 * Math.sin(t * 1.7 + i * 1.9), LAMP[2] + r * Math.sin(t * 2.1 + 0.4 * Math.sin(t * 3)))
    }
    p.needsUpdate = true
  })
  if (still) return null
  return <points geometry={geometry} frustumCulled={false} raycast={() => null}><pointsMaterial color={color} size={0.022} transparent opacity={0.85} toneMapped={false} /></points>
}
