import { useFrame, useLoader } from '@react-three/fiber'
import { Suspense, useEffect, useMemo, useRef, useState } from 'react'
import { DoubleSide, type Mesh, type PointLight } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import type { Vec3 } from '../config/characters'
import { LAYOUTS, type Mode } from '../config/layout'
import type { Look } from '../config/scenes'
import { Kettle } from './Character'
import { Halo } from './Halo'
import { Arrived } from './loading'
import { ModelBoundary } from './ModelBoundary'
import { PlainStall, type Specs } from './PlainStall'
import { Steam } from './Steam'
import { streetUrl, useStallMap, useTarp } from './streetFiles'

/*
 * The stall, benches and table are modelled and lit in Blender (blender/street/stall.py), one version per
 * layout, with their light baked in like the street's. To change them, edit stall.py and run
 * bake.py -- --stall desktop (and portrait). The lights below are only for the characters.
 */
function BakedStall({ mode, look }: { mode: Mode; look: Look }) {
  const { scene } = useLoader(GLTFLoader, streetUrl(`stall_${mode}.glb`))
  const map = useStallMap(mode, look)
  useEffect(() => () => map.dispose(), [map])
  const mesh = useMemo(() => {
    const mesh = scene.getObjectByName('stall') as Mesh
    mesh.geometry.computeVertexNormals() // the shadow lookup needs them
    return mesh
  }, [scene])
  return (
    <group position={mesh.position} scale={mesh.scale}>
      <mesh geometry={mesh.geometry} raycast={() => null}>
        <meshBasicMaterial map={map} toneMapped={false} side={DoubleSide} />
      </mesh>
      {/* Baked light cannot be shaded, so the characters' shadows are laid over it */}
      <mesh geometry={mesh.geometry} receiveShadow raycast={() => null}>
        <shadowMaterial transparent opacity={0.4} depthWrite={false} polygonOffset polygonOffsetFactor={-1} polygonOffsetUnits={-1} />
      </mesh>
    </group>
  )
}

function Tarp({ mode, look }: { mode: Mode; look: Look }) {
  const tarp = useTarp(mode, look)
  useEffect(() => () => tarp?.map.dispose(), [tarp?.map])
  if (!tarp) return null
  const { mesh, map } = tarp
  return (
    <mesh geometry={mesh.geometry} position={mesh.position} scale={mesh.scale} raycast={() => null}>
      <meshBasicMaterial map={map} toneMapped={false} side={DoubleSide} />
    </mesh>
  )
}

/** The hanging bulb's light and glow. The bulb itself is part of the stall. */
function BulbLight({ at, still }: { at: Vec3; still: boolean }) {
  const light = useRef<PointLight>(null)
  useFrame(({ clock }) => {
    const t = clock.elapsedTime
    if (light.current) light.current.intensity = still ? 7 : 7 + Math.sin(t * 13) * Math.sin(t * 3.1) * 0.6
  })
  return (
    <group position={at}>
      <pointLight ref={light} position-z={0.15} color="#ffb45e" intensity={7} distance={9} decay={1.6} />
      <Halo at={[0, 0, 0.08]} radius={0.5} color="#ffb860" power={0.55} />
    </group>
  )
}

export function Tapri({ mode, look, specs, sellerBusy, hideKettle, reducedMotion }: { mode: Mode; look: Look; specs: Specs; sellerBusy: boolean; hideKettle: boolean; reducedMotion: boolean }) {
  const [failed, setFailed] = useState(false)
  const { counter } = LAYOUTS[mode]
  const phone = mode === 'portrait'
  const stoveX = counter.width / 2 - (phone ? 0.14 : 0.17)
  const stoveZ = counter.z + 0.09
  const plain = <PlainStall mode={mode} specs={specs} />
  return (
    <group>
      {failed ? plain : (
        <ModelBoundary name="Stall" part="stall" onError={() => setFailed(true)}>
          <Suspense fallback={plain}>
            <BakedStall key={mode} mode={mode} look={look} />
            <Tarp mode={mode} look={look} />
            <Arrived part="stall" />
          </Suspense>
        </ModelBoundary>
      )}

      <pointLight position={[stoveX, 1.1, stoveZ + 0.04]} color="#ff6a1a" intensity={0.35} distance={0.75} />
      {!sellerBusy && !hideKettle && <group position={[stoveX, 1.18, stoveZ]}><Kettle /></group>}
      {/* The model's kettle carries its own steam */}
      {!hideKettle && <Steam at={[stoveX + 0.19, 1.3, stoveZ]} still={reducedMotion} />}
      {!phone && look.lamps && <pointLight position={[-2.88, 2.8, -1.5]} color="#8fb0ff" intensity={6} distance={6} />}
      <BulbLight at={[phone ? 0.42 : 0.62, phone ? 2.45 : 2.25, counter.z + 0.1]} still={reducedMotion} />
    </group>
  )
}
