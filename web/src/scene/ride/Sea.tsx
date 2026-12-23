import { useFrame } from '@react-three/fiber'
import { useEffect, useMemo } from 'react'
import { Color, Mesh, PlaneGeometry, ShaderMaterial, Vector3 } from 'three'
import type { Stop } from '../../config/ride'

/*
 * The open sea at Kanyakumari. Its water is painted in with the city; this thin layer over it adds what moves: swell that
 * breaks on the beach, and the low sun's path of sparks.
 */
const VERTEX = `varying vec3 at; varying vec3 spot;
void main() { at = position; vec4 w = modelMatrix * vec4(position, 1.0); spot = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`
const FRAGMENT = `varying vec3 at; varying vec3 spot; uniform float time; uniform vec3 sun; uniform vec3 glow; uniform vec3 air;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
float cloud(vec2 p) { return 0.5 * noise(p) + 0.27 * noise(p * 2.1 + 7.0) + 0.15 * noise(p * 4.3 + 3.0) + 0.08 * noise(p * 8.9); }
void main() {
  float out_ = -at.z, far = length(spot - cameraPosition);
  vec3 v = normalize(spot - cameraPosition);
  // Small slopes on the water, coarser far away so that they do not flicker
  vec2 p = at.xz / (1.0 + far * 0.012);
  vec2 slope = vec2(cloud(p * vec2(0.7, 1.6) + vec2(time * 0.35, time * 0.5)), cloud(p * vec2(0.6, 1.9) + vec2(31.0 - time * 0.3, time * 0.62))) - 0.5;
  vec3 r = reflect(v, normalize(vec3(slope.x * 0.5, 1.0, slope.y * 0.55)));
  float hit = max(0.0, dot(r, normalize(sun)));
  float sparks = smoothstep(0.986, 0.998, hit), path = 0.4 * pow(hit, 40.0);
  // Swell comes in towards the beach, which begins about 34 m past the halt, and tears into foam as it nears
  float wander = 6.0 * cloud(at.xz * 0.045), roll = out_ * 0.42 + time * 0.95 + wander;
  float near = 1.0 - smoothstep(36.0, 105.0, out_), crest = pow(0.5 + 0.5 * sin(roll), 10.0);
  float torn = smoothstep(0.36, 0.68, cloud(vec2(at.x * 0.5, out_ * 0.8 + time * 0.8)));
  float edge = 36.4 + 1.7 * sin(time * 0.55 + 0.5 * wander) + 2.4 * cloud(at.xz * 0.2);
  float wash = (1.0 - smoothstep(edge - 1.2, edge + 1.6, out_)) * smoothstep(0.28, 0.6, cloud(at.xz * 1.2 + vec2(0.0, time * 0.4)));
  float foam = clamp(max(crest * torn * (0.12 + 0.75 * near), wash * 0.85), 0.0, 1.0) * (1.0 - smoothstep(130.0, 260.0, far));
  // Flat to the eye, far water takes the colour of the low sky
  float grazing = 0.55 * pow(1.0 - abs(v.y), 9.0);
  vec3 light = air * grazing + glow * (path + 1.5 * sparks) + vec3(1.0, 0.86, 0.78) * foam;
  float cover = clamp(grazing + path + sparks + foam, 0.0, 1.0);
  gl_FragColor = vec4(light / max(cover, 0.001), cover);
  #include <colorspace_fragment>
}`

export function Sea({ level, stop, still }: { level: number; stop: Stop; still: boolean }) {
  const mesh = useMemo(() => {
    const uniforms = { time: { value: 0 }, sun: { value: new Vector3(...stop.sun) }, glow: { value: new Color(stop.glow) }, air: { value: new Color(stop.horizon) } }
    const mesh = new Mesh(new PlaneGeometry(1400, 800).rotateX(-Math.PI / 2).translate(0, level + 0.12, -431), new ShaderMaterial({ vertexShader: VERTEX, fragmentShader: FRAGMENT, uniforms, transparent: true, depthWrite: false, toneMapped: false }))
    mesh.frustumCulled = false
    mesh.renderOrder = 1
    return mesh
  }, [level, stop])
  useEffect(() => () => { mesh.geometry.dispose(); mesh.material.dispose() }, [mesh])
  useFrame(({ clock }) => { if (!still) mesh.material.uniforms.time.value = clock.elapsedTime })
  return <primitive object={mesh} />
}
