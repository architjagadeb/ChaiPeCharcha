import { useLoader, useThree } from '@react-three/fiber'
import { useEffect, useMemo } from 'react'
import { ImageBitmapLoader, SRGBColorSpace, Texture, type BufferGeometry, type Mesh, type Object3D } from 'three'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { STOPS } from '../../config/ride'

const url = (file: string) => `${import.meta.env.BASE_URL}ride/${file}`
const withMeshopt = (loader: GLTFLoader) => { loader.setMeshoptDecoder(MeshoptDecoder) }
const asStored = (loader: ImageBitmapLoader) => { loader.setOptions({ imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }) }

/** Half-size pictures on small screens and on computers short of memory. Chosen once. */
let suffix: string | undefined
export function rideSuffix() {
  const memory = (navigator as { deviceMemory?: number }).deviceMemory ?? 8
  return (suffix ??= Math.min(window.innerWidth, window.innerHeight) < 600 || memory < 8 ? '_s' : '')
}

export const LIGHTS = ['day', 'golden', 'night'] as const
const PARTS = ['near', 'rest', 'people'] as const
const cityMaps = (id: string) => PARTS.map((p) => url(`${id}_${p}${rideSuffix()}.webp`))
const cabMaps = () => LIGHTS.map((l) => url(`auto_${l}${rideSuffix()}.webp`))
const SHAPES = ['auto', 'moving', 'tunnel'].map((f) => url(`${f}.glb`)), SHARED = () => ['moving', 'tunnel'].map((f) => url(`${f}${rideSuffix()}.webp`))

/** Pictures are unpacked off the main thread, so that a big one does not stop the ride. */
function usePictures(files: string[]) {
  const images = useLoader(ImageBitmapLoader, files, asStored)
  const anisotropy = useThree((s) => Math.min(8, s.gl.capabilities.getMaxAnisotropy()))
  const maps = useMemo(() => images.map((image) => Object.assign(new Texture(image), { flipY: false, colorSpace: SRGBColorSpace, anisotropy, needsUpdate: true })), [images, anisotropy])
  useEffect(() => () => maps.forEach((m) => m.dispose()), [maps])
  return maps
}
export const useShape = (name: 'auto' | 'moving' | 'tunnel') => useLoader(GLTFLoader, url(`${name}.glb`), withMeshopt).scene
export const useCabMaps = () => usePictures(cabMaps())
export const useSharedMap = (name: 'moving' | 'tunnel') => usePictures([url(`${name}${rideSuffix()}.webp`)])[0]

export function useCityFiles(id: string) {
  // Asked for together: waiting for one stops this function, and the other would only start after it
  useLoader.preload(ImageBitmapLoader, cityMaps(id), asStored)
  const { scene } = useLoader(GLTFLoader, url(`${id}.glb`), withMeshopt)
  return { scene, maps: usePictures(cityMaps(id)) }
}
/** Brings a city's files into the browser's cache only, so that a slow line has a whole stop's time for them. */
export function bringCloser(id: string) {
  for (const f of [url(`${id}.glb`), ...cityMaps(id)]) fetch(f, { priority: 'low' }).then((r) => r.blob()).catch(() => {}) // the city itself asks again
}
/** Lets a city go: its shapes leave the graphics memory, and a later visit reads it from the browser's cache. */
export function dropCity(id: string, scene?: Object3D) {
  scene?.traverse((o) => { ((o as Mesh).geometry as BufferGeometry | undefined)?.dispose() })
  useLoader.clear(GLTFLoader, url(`${id}.glb`))
  useLoader.clear(ImageBitmapLoader, cityMaps(id))
}

/** Starts the download while the driver is still waking up. */
export function fetchAhead() {
  SHAPES.forEach((f) => useLoader.preload(GLTFLoader, f, withMeshopt))
  useLoader.preload(ImageBitmapLoader, cabMaps(), asStored)
  SHARED().forEach((f) => useLoader.preload(ImageBitmapLoader, [f], asStored))
  useLoader.preload(GLTFLoader, url(`${STOPS[0].id}.glb`), withMeshopt)
  useLoader.preload(ImageBitmapLoader, cityMaps(STOPS[0].id), asStored)
}
/** Lets a ride whose files did not arrive try for them again. */
export function forget() {
  SHAPES.forEach((f) => useLoader.clear(GLTFLoader, f))
  useLoader.clear(ImageBitmapLoader, cabMaps())
  SHARED().forEach((f) => useLoader.clear(ImageBitmapLoader, [f]))
  STOPS.forEach((s) => dropCity(s.id))
}
