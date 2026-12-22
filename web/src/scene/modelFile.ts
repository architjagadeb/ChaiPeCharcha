import { useLoader } from '@react-three/fiber'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { downloading } from './loading'
import { useSuffix } from './streetFiles'

/** A character's packed file, made by scripts/shrink-models.mjs. Small screens get the copy with half-size pictures. */
export function useModel(path: string, part: string) {
  const url = `${import.meta.env.BASE_URL}${path.replace('.glb', `${useSuffix()}.glb`)}`
  return useLoader(GLTFLoader, url, (loader) => { loader.setMeshoptDecoder(MeshoptDecoder) }, downloading(part))
}
