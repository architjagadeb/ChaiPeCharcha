import { useFrame, useThree } from '@react-three/fiber'
import { Suspense, useEffect, useMemo, useRef, useState } from 'react'
import { DoubleSide, Mesh, MeshBasicMaterial, SkinnedMesh, type Group, type Points } from 'three'
import { ENTRY, EXIT, STOPS, stopAt } from '../../config/ride'
import { LOOKS, type Look } from '../../config/scenes'
import { ModelBoundary } from '../ModelBoundary'
import { Leaves } from '../StreetLife'
import { jointed, StreetPeople } from '../StreetPeople'
import { Birds, Boats, Haze, Kites, Smoke, Traffic } from './Moving'
import { Jam } from './Jam'
import { Puddles, Rainfall, Train } from './Monsoon'
import { Sea } from './Sea'
import { bringCloser, dropCity, useCityFiles } from './files'
import { RIDE_ACTS } from './people'
import { baseOf, way } from './way'

function Street({ i, still }: { i: number; still: boolean }) {
  const stop = STOPS[i], city = stop.city
  const { scene, maps } = useCityFiles(stop.id)
  const { solid, rig, leaves, materials } = useMemo(() => {
    const materials = maps.map((map) => new MeshBasicMaterial({ map, side: DoubleSide, toneMapped: false }))
    const part = (name: string) => scene.getObjectByName(name) as Mesh
    const solid = ['near', 'rest'].map((name, k) => {
      const mesh = new Mesh(part(name).geometry, materials[k])
      mesh.position.copy(part(name).position)
      mesh.scale.copy(part(name).scale)
      mesh.frustumCulled = false
      return mesh
    })
    return { solid, materials, rig: jointed(part('people'), materials[2], RIDE_ACTS), leaves: scene.getObjectByName('leaves') as Points | undefined }
  }, [scene, maps])
  const look = useMemo<Look>(() => ({ ...LOOKS.winter, sky: stop.horizon, fog: stop.fog, wind: city.wind, mist: true }), [stop, city])

  // Handed to the graphics card one a frame, while the auto stands or is in a tunnel, and only then shown
  const gl = useThree((s) => s.gl), camera = useThree((s) => s.camera), whole = useThree((s) => s.scene)
  const holder = useRef<Group>(null), sent = useRef(0)
  useEffect(() => {
    sent.current = 0
    return () => { way.ready.delete(i); materials.forEach((m) => m.dispose()); rig.root.traverse((o) => { if (o instanceof SkinnedMesh) o.skeleton.dispose() }) }
  }, [i, materials, rig])
  useEffect(() => () => dropCity(stop.id, scene), [stop, scene])
  useFrame(() => {
    const n = sent.current
    if (n < maps.length) { gl.initTexture(maps[n]); sent.current++ }
    else if (n === maps.length) { holder.current!.visible = true; gl.compile(holder.current!, camera, whole); sent.current++ }
    else if (n === maps.length + 1) { way.ready.add(i); sent.current++; if (STOPS[i + 1]) bringCloser(STOPS[i + 1].id) }
    const ahead = way.d - stopAt(i)
    // Drawn once out of sight before it is needed, so that its shapes are on the card too
    holder.current!.visible = n === maps.length || n === maps.length + 1 || (n > maps.length && ahead > ENTRY - 75 && ahead < EXIT + 12)
  })
  return (
    <group ref={holder} position={[0, baseOf(i), -stopAt(i)]} visible={false}>
      {solid.map((mesh) => <primitive key={mesh.uuid} object={mesh} />)}
      <StreetPeople rig={rig} still={still} />
      {leaves && <Leaves points={leaves} look={look} still={still} size={leaves.userData.leaf as number} />}
      {!still && <Haze stop={stop} city={city} />}
      {!still && city.birds && <Birds i={i} {...city.birds} tint={city.tint} />}
      {city.boats && <Boats {...city.boats} tint={city.tint} still={still} />}
      {city.kites && <Kites still={still} />}
      {!still && city.smoke && <Smoke list={city.smoke} />}
      <Traffic i={i} city={city} still={still} />
      {city.jam && <Jam i={i} city={city} still={still} />}
      {city.train && <Train {...city.train} tint={city.tint} still={still} />}
      {(city.rain || city.wet) && <Puddles i={i} still={still || !city.rain} />}
      {city.rain && !still && <Rainfall i={i} />}
      {city.sea !== undefined && <Sea level={city.sea} stop={stop} still={still} />}
    </group>
  )
}

/** Seconds the auto drives on in a tunnel for a city that is not there yet. A download can hang without ever failing. */
const PATIENCE = 20

/** One city. If its files do not arrive, or not in time, the ride goes on through a longer tunnel. */
export function City({ i, still }: { i: number; still: boolean }) {
  const [late, setLate] = useState(false), waited = useRef(0)
  useEffect(() => () => { way.failed.delete(i) }, [i])
  useFrame((_, delta) => {
    if (late || !way.waiting || way.ready.has(i) || way.failed.has(i)) return
    waited.current += Math.min(delta, 0.25)
    if (waited.current > PATIENCE) { way.failed.add(i); dropCity(STOPS[i].id); setLate(true) }
  })
  if (late) return null // for good: a street that came now would stand in the tunnel
  return (
    <ModelBoundary name={STOPS[i].name} onError={() => { way.failed.add(i); dropCity(STOPS[i].id) }}>
      <Suspense fallback={null}><Street i={i} still={still} /></Suspense>
    </ModelBoundary>
  )
}
