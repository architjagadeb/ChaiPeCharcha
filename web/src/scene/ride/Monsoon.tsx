import { useFrame } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import {
  BufferAttribute, DoubleSide, HalfFloatType, InstancedBufferAttribute, InstancedBufferGeometry, MathUtils, Matrix4, Mesh, MeshBasicMaterial,
  PerspectiveCamera, Plane, PlaneGeometry, ShaderMaterial, Vector3, Vector4, WebGLRenderTarget, type Group, type Object3D, type WebGLRenderer,
} from 'three'
import { ENTRY, EXIT, stopAt, type City } from '../../config/ride'
import { useShape, useSharedMap } from './files'
import { keepLamps } from './Moving'
import { fall, way } from './way'

/*
 * Mumbai's rain: drops and splash rings, puddles that mirror the street, waves that break on the sea wall, and the local.
 * All of it moves on the graphics card, from random numbers and a clock.
 */
const NOISE = `
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
float cloud(vec2 p) { return 0.5 * noise(p) + 0.27 * noise(p * 2.1 + 7.0) + 0.15 * noise(p * 4.3 + 3.0) + 0.08 * noise(p * 8.9); }`

/** Many copies of one small quad, each with four random numbers. `flat` centres it; otherwise it stands on its end. */
function quads(count: number, flat: boolean) {
  const g = new InstancedBufferGeometry(), y = flat ? -1 : 0
  g.setAttribute('position', new BufferAttribute(new Float32Array([-1, y, 0, 1, y, 0, 1, 1, 0, -1, 1, 0]), 3))
  g.setIndex([0, 1, 2, 0, 2, 3])
  g.setAttribute('seed', new InstancedBufferAttribute(Float32Array.from({ length: count * 4 }, Math.random), 4))
  g.instanceCount = count
  return g
}

// Drops keep their place along the road, z counted from the halt, while the auto drives through them. None fall in the
// tunnels, in the auto, or under the flats on the right
const RANGE = `
attribute vec4 seed; uniform float time; uniform float ahead; uniform vec2 open;
float along(float s, float reach) { return ahead + 2.6 + mod(s * reach - ahead, reach); }
bool dry(float x, float y) { return y < open.x || y > open.y || (x > 6.0 && y < 19.6); }`
const DROP_VERTEX = `${RANGE} ${NOISE} varying float vAlong;
void main() {
  float speed = 8.5 + 3.0 * seed.w, fallen = seed.y + time * speed / 10.0, lap = floor(fallen);
  float y = along(seed.z, 30.0);
  vec3 at = vec3((hash(vec2(seed.x * 91.7, lap)) - 0.5) * 30.0, 9.0 - 10.0 * fract(fallen), -y);
  at.x += at.y * 0.12;
  float size = dry(at.x, y) ? 0.0 : 1.0;
  vec3 p = at; p.y += position.y * (0.3 + 0.25 * seed.w) * size;
  vec4 v = viewMatrix * modelMatrix * vec4(p + vec3(position.y * 0.036, 0.0, 0.0) * size, 1.0);
  v.x += position.x * size * (0.0018 + 0.001 * -v.z);
  vAlong = position.y; gl_Position = projectionMatrix * v;
}`
const DROP_FRAGMENT = 'varying float vAlong; void main() { gl_FragColor = vec4(0.78, 0.83, 0.92, 0.3 * smoothstep(1.0, 0.1, vAlong) * smoothstep(0.0, 0.1, vAlong)); }'
const RING_VERTEX = `${RANGE} ${NOISE} varying vec2 vAt; varying float vAge;
void main() {
  float beat = seed.y + time * (1.4 + 0.7 * seed.w), lap = floor(beat); vAge = fract(beat);
  float y = along(seed.z, 22.0), x = mix(-8.3, 6.0, hash(vec2(seed.x * 57.3, lap)));
  float size = dry(x, y) || y > 15.0 ? 0.0 : 0.03 + (0.08 + 0.07 * seed.w) * vAge;
  vAt = position.xy;
  gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(x + position.x * size, abs(x) > 3.75 ? 0.17 : 0.06, -y + position.y * size, 1.0);
}`
const RING_FRAGMENT = `varying vec2 vAt; varying float vAge;
void main() { gl_FragColor = vec4(0.8, 0.85, 0.95, 0.5 * (1.0 - vAge) * smoothstep(0.26, 0.0, abs(length(vAt) - 0.72))); }`
// Spray from a wave that hits the wall: burst.xyz are where along the wall, when it began, and how strong it is
const SPRAY_VERTEX = `attribute vec4 seed; uniform float time; uniform vec4 burst[3]; varying vec2 vAt; varying float vFade;
void main() {
  vec4 b = burst[int(mod(seed.w * 997.0, 3.0))];
  float t = time - b.y - 0.35 * seed.z * seed.z, side = seed.x - 0.5;
  vec3 at = vec3(-9.7 + (0.2 + 1.9 * seed.y) * t, -0.9 + (3.2 + 5.6 * seed.z) * b.z * (1.0 - 0.75 * abs(side)) * t - 4.4 * t * t, -(b.x + side * 5.0 + side * 2.2 * t));
  bool live = t > 0.0 && t < 2.2 && !(at.x > -8.5 && at.y < 0.1);
  vAt = position.xy; vFade = live ? smoothstep(0.0, 0.12, t) * (1.0 - smoothstep(0.7, 2.1, t)) : 0.0;
  vec4 v = viewMatrix * modelMatrix * vec4(at, 1.0);
  v.xy += position.xy * (live ? (seed.w < 0.3 ? 0.4 + 0.5 * t : 0.05 + 0.09 * seed.y) : 0.0);
  gl_Position = projectionMatrix * v;
}`
const SPRAY_FRAGMENT = 'varying vec2 vAt; varying float vFade; void main() { gl_FragColor = vec4(0.86, 0.9, 0.93, 0.42 * vFade * smoothstep(1.0, 0.1, length(vAt))); }'

const SEA_VERTEX = 'varying vec3 at; varying float far; void main() { at = position; vec4 v = modelViewMatrix * vec4(position, 1.0); far = -v.z; gl_Position = projectionMatrix * v; }'
const SEA_FRAGMENT = `varying vec3 at; varying float far; uniform float time; ${NOISE}
void main() {
  // Crests roll in towards the wall, which is at x -9.4, and turn white as they near it
  float near = smoothstep(-46.0, -11.0, at.x), wander = 5.0 * cloud(at.xz * 0.06), roll = at.x * 0.62 - time * 1.15 + wander;
  float crest = pow(0.5 + 0.5 * sin(roll), 9.0), torn = smoothstep(0.38, 0.72, cloud(vec2(at.x * 0.9 - time * 0.7, at.z * 0.55)));
  float wash = smoothstep(-13.6, -10.2, at.x + 1.4 * sin(time * 0.9 + wander)) * smoothstep(0.3, 0.66, cloud(at.xz * 1.3 + vec2(-time * 0.5, 0.0)));
  float glint = smoothstep(0.66, 0.8, cloud(vec2(at.x * 1.6 - time * 1.2, at.z * 0.5))) * 0.35;
  gl_FragColor = vec4(0.78, 0.84, 0.86, (max(crest * torn * (0.2 + 0.75 * near), wash * 0.8) + glint * 0.5) * (1.0 - smoothstep(60.0, 170.0, far)));
}`

/** Falling rain, rings on the road, breaking waves. Their numbers are counted from where the auto halts. */
export function Rainfall({ i }: { i: number }) {
  const { layers, uniforms } = useMemo(() => {
    const uniforms = {
      time: { value: 0 }, ahead: { value: 0 }, open: { value: [ENTRY + 2, EXIT - 1] },
      burst: { value: Array.from({ length: 3 }, () => new Vector4(0, -9, 1, 0)) },
    }
    const layer = (geometry: InstancedBufferGeometry | PlaneGeometry, vertexShader: string, fragmentShader: string, order: number) => {
      const mesh = new Mesh(geometry, new ShaderMaterial({ vertexShader, fragmentShader, uniforms, transparent: true, depthWrite: false, side: DoubleSide, toneMapped: false }))
      mesh.frustumCulled = false
      mesh.renderOrder = order
      return mesh
    }
    const sea = new PlaneGeometry(110, 150).rotateX(-Math.PI / 2).translate(-64.6, -2.0, 5)
    return { uniforms, layers: [layer(sea, SEA_VERTEX, SEA_FRAGMENT, 1), layer(quads(240, true), SPRAY_VERTEX, SPRAY_FRAGMENT, 3), layer(quads(420, true), RING_VERTEX, RING_FRAGMENT, 3), layer(quads(2600, false), DROP_VERTEX, DROP_FRAGMENT, 4)] }
  }, [])
  useEffect(() => () => layers.forEach((m) => { m.geometry.dispose(); m.material.dispose() }), [layers])
  useFrame(({ clock }) => {
    const t = clock.elapsedTime, ahead = way.d - stopAt(i)
    uniforms.time.value = t
    uniforms.ahead.value = ahead
    uniforms.burst.value.forEach((b, k) => {
      if (t - b.y < 3 + k * 0.7) return
      // The next wave, where it will be seen
      b.set(Math.min(56, ahead + 8 + Math.random() * 26), t + 0.3 + Math.random() * 1.6, 0.75 + Math.random() * 0.45, 0)
    })
  })
  return layers.map((m) => <primitive key={m.uuid} object={m} />)
}

const PUDDLE_VERTEX = `varying vec4 seen; varying vec3 at; varying float far; uniform mat4 mirror;
void main() { at = position; seen = mirror * modelMatrix * vec4(position, 1.0); vec4 v = modelViewMatrix * vec4(position, 1.0); far = length(v.xyz); gl_Position = projectionMatrix * v; }`
const PUDDLE_FRAGMENT = `varying vec4 seen; varying vec3 at; varying float far; uniform sampler2D map; uniform float time; uniform float live; ${NOISE}
void main() {
  vec2 p = at.xz;
  float pool = smoothstep(0.53, 0.6, cloud(p * vec2(0.62, 0.36) + 11.0)), grain = noise(p * 26.0) - 0.5;
  // Rain keeps the water trembling; on wet tar between the puddles the mirror is smeared towards the eye
  vec2 shake = live * vec2(noise(p * 24.0 + time * 4.1) - 0.5, noise(p * 24.0 - time * 3.7) - 0.5) * 0.007;
  vec2 uv = seen.xy / seen.w + shake * mix(2.0, 1.0, pool) + grain * (1.0 - pool) * vec2(0.012, 0.05);
  vec3 c = vec3(0.0);
  for (int k = 0; k < 6; k++) c += texture2D(map, uv + vec2(0.0, (float(k) - 2.5) * mix(0.026, 0.0016, pool))).rgb;
  float graze = clamp(1.0 - 1.62 / max(far, 1.7), 0.0, 1.0);
  float a = mix(0.1 + 0.34 * graze * graze, 0.42 + 0.46 * graze, pool);
  a *= (1.0 - smoothstep(12.0, 24.0, -at.z)) * (1.0 - smoothstep(56.0, 65.0, at.z)) * smoothstep(3.62, 3.4, abs(at.x)) * (1.0 - smoothstep(55.0, 95.0, far));
  gl_FragColor = vec4(c / 6.0, a);
  #include <colorspace_fragment>
}`
const MIRRORED = 1
/** The wet road: the street is drawn a second time, upside down and small, and shows in the puddles. */
export function Puddles({ i, still }: { i: number; still: boolean }) {
  const mesh = useMemo(() => {
    const target = new WebGLRenderTarget(900, 480, { type: HalfFloatType })
    const uniforms = { map: { value: target.texture }, mirror: { value: new Matrix4() }, time: { value: 0 }, live: { value: still ? 0 : 1 } }
    const material = new ShaderMaterial({ vertexShader: PUDDLE_VERTEX, fragmentShader: PUDDLE_FRAGMENT, uniforms, transparent: true, depthWrite: false, toneMapped: false })
    // Follows the road, which starts to fall at the underpass
    const g = new PlaneGeometry(7.28, 92, 8, 92).rotateX(-Math.PI / 2).translate(0, 0, 21), at = g.getAttribute('position')
    for (let k = 0; k < at.count; k++) at.setY(k, fall(i, -at.getZ(k)) + 0.055)
    const mesh = new Mesh(g, material)
    mesh.renderOrder = 1
    mesh.frustumCulled = false
    const eye = new PerspectiveCamera(), plane = new Plane(), up = new Vector3(0, 1, 0), on = new Vector3(), clip = new Vector4(), q = new Vector4(), flip = new Matrix4()
    eye.layers.set(MIRRORED)
    eye.matrixAutoUpdate = eye.matrixWorldAutoUpdate = false
    const half = new Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1)
    mesh.onBeforeRender = (gl: WebGLRenderer, scene, camera) => {
      if (way.d - stopAt(i) > 22 || !(camera as PerspectiveCamera).isPerspectiveCamera) return
      const from = camera as PerspectiveCamera
      // Everything slides without turning, so the road's mirror is always level
      on.setFromMatrixPosition(mesh.matrixWorld)
      on.y += 0.03
      plane.setFromNormalAndCoplanarPoint(up, on)
      // Seen from under the road, upside down
      flip.makeScale(1, -1, 1).setPosition(0, 2 * on.y, 0)
      eye.matrixWorld.multiplyMatrices(flip, from.matrixWorld)
      eye.matrixWorldInverse.copy(eye.matrixWorld).invert()
      eye.projectionMatrix.copy(from.projectionMatrix)
      // What is under the road is cut off
      plane.applyMatrix4(eye.matrixWorldInverse)
      clip.set(plane.normal.x, plane.normal.y, plane.normal.z, plane.constant)
      const p = eye.projectionMatrix, e = p.elements
      q.set((Math.sign(clip.x) + e[8]) / e[0], (Math.sign(clip.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14])
      clip.multiplyScalar(2 / clip.dot(q))
      e[2] = clip.x; e[6] = clip.y; e[10] = clip.z + 1; e[14] = clip.w
      // Turned over once more, so that front faces stay front faces
      for (const k of [1, 5, 9, 13]) e[k] *= -1
      eye.projectionMatrixInverse.copy(p).invert()
      uniforms.mirror.value.copy(half).multiply(p).multiply(eye.matrixWorldInverse)
      const was = gl.getRenderTarget(), auto = scene.matrixWorldAutoUpdate
      scene.matrixWorldAutoUpdate = false
      gl.setRenderTarget(target)
      gl.clear()
      gl.render(scene, eye)
      gl.setRenderTarget(was)
      scene.matrixWorldAutoUpdate = auto
    }
    return Object.assign(mesh, { target, uniforms })
  }, [i, still])
  useEffect(() => () => { mesh.target.dispose(); mesh.geometry.dispose(); mesh.material.dispose() }, [mesh])
  const looked = useRef(0)
  useFrame(({ clock, scene }) => {
    mesh.uniforms.time.value = still ? 0 : clock.elapsedTime
    mesh.visible = way.d - stopAt(i) < 22
    if (looked.current++ > 4) return
    // The street and the sky are in the mirror; the auto, the rain and the puddles themselves are not
    const show = (o: Object3D) => { o.layers.enable(MIRRORED); o.children.forEach(show) }
    mesh.parent!.children.forEach((o) => { if (!((o as Mesh).material instanceof ShaderMaterial)) show(o) })
    const sky = scene.getObjectByName('sky')
    if (sky) show(sky)
  })
  return <primitive object={mesh} />
}

const COACH = 14.1, COACHES = 6, LINE = 330
/** The local runs beside the road, behind the flats and out along the bay. */
export function Local({ track, every, tint, still }: NonNullable<City['local']> & { tint: string; still: boolean }) {
  const map = useSharedMap('moving'), source = useShape('moving').getObjectByName('local') as Mesh
  const { train, material } = useMemo(() => {
    const material = new MeshBasicMaterial({ map, side: DoubleSide, toneMapped: false, color: tint })
    keepLamps(material)
    const train = Array.from({ length: COACHES }, (_, k) => {
      const mesh = new Mesh(source.geometry, material)
      mesh.position.copy(source.position).setZ(source.position.z + k * COACH)
      mesh.scale.copy(source.scale)
      return mesh
    })
    return { train, material }
  }, [map, source, tint])
  useEffect(() => () => material.dispose(), [material])
  const group = useRef<Group>(null)
  useFrame(({ clock }) => {
    const ahead = still ? 46 : 210 - MathUtils.euclideanModulo(clock.elapsedTime * (LINE / every), LINE)
    group.current!.position.set(track[0], track[1], -ahead)
  })
  // It comes towards the halt, its driver's face first
  return <group ref={group} rotation-y={Math.PI}>{train.map((m) => <primitive key={m.uuid} object={m} />)}</group>
}
