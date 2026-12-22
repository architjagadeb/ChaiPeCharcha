import { useLoader, useThree } from '@react-three/fiber'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { FileLoader, SRGBColorSpace, TextureLoader, type Mesh, type Texture } from 'three'
import type { Mode } from '../config/layout'
import type { Look } from '../config/scenes'

// The paving carries the stall's shadows, so it has one picture per layout.
export const PARTS = ['ground', 'road', 'shops', 'props', 'people'] as const
export const streetUrl = (file: string) => `${import.meta.env.BASE_URL}street/${file}`

/** Half-size pictures on small screens, to spare phone memory. Chosen once, so turning a phone does not load both. */
let small: boolean | undefined
export function useSuffix() {
  const side = useThree((s) => Math.min(s.size.width, s.size.height))
  small ??= side < 600
  return small ? '_s' : ''
}

function useSetUp(maps: Texture[]) {
  const anisotropy = useThree((s) => Math.min(8, s.gl.capabilities.getMaxAnisotropy()))
  for (const map of maps) {
    if (map.flipY) Object.assign(map, { flipY: false, colorSpace: SRGBColorSpace, anisotropy, needsUpdate: true })
  }
  return maps
}

/** The street's pictures for a look, and its leaf and wire colours if it has its own. */
export function useStreetFiles(mode: Mode, look: Look) {
  const suffix = useSuffix()
  const maps = useSetUp(useLoader(TextureLoader, PARTS.map((p) => streetUrl(`${look.folder}${p === 'ground' ? `ground_${mode}` : p}${suffix}.webp`))))
  const [colours] = useLoader(FileLoader, look.recolour ? [streetUrl(`${look.folder}colours.bin`)] : [], (l) => { l.setResponseType('arraybuffer') })
  return { maps, colours: colours as ArrayBuffer | undefined }
}

export function useStallMap(mode: Mode, look: Look) {
  const suffix = useSuffix()
  return useSetUp(useLoader(TextureLoader, [streetUrl(`${look.folder}stall_${mode}${suffix}.webp`)]))[0]
}

/** The tarpaulins over the benches, which only the rainy evening has. */
export function useTarp(mode: Mode, look: Look) {
  const suffix = useSuffix()
  const file = streetUrl(`${look.folder}tarp_${mode}`)
  const [gltf] = useLoader(GLTFLoader, look.rain ? [`${file}.glb`] : [])
  const [map] = useSetUp(useLoader(TextureLoader, look.rain ? [`${file}${suffix}.webp`] : []))
  return gltf && map ? { mesh: gltf.scene.getObjectByName('tarp') as Mesh, map } : null
}
