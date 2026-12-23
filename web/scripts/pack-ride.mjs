/*
 * Packs a GLB written by blender/ride with meshopt: node scripts/pack-ride.mjs raw.glb packed.glb
 * The numbers are already small whole ones, so nothing is lost: triangles are only put in an order that packs better.
 */
import { readFileSync, writeFileSync } from 'node:fs'
import { MeshoptEncoder } from 'meshoptimizer'

const [from, to] = process.argv.slice(2)
await MeshoptEncoder.ready
const EXT = 'KHR_meshopt_compression'
const file = readFileSync(from)
const length = file.readUInt32LE(12)
const json = JSON.parse(file.toString('utf8', 20, 20 + length))
const bin = file.subarray(28 + length)
const bytes = (view) => Uint8Array.from(bin.subarray(view.byteOffset, view.byteOffset + view.byteLength))

const chunks = [], views = []
let size = 0, unpacked = 0
function push(data, count, stride, mode, target) {
  const packed = MeshoptEncoder.encodeGltfBuffer(data, count, stride, mode, 1)
  views.push({
    buffer: 1, byteOffset: unpacked, byteLength: count * stride, target, ...(mode === 'ATTRIBUTES' && { byteStride: stride }),
    extensions: { [EXT]: { buffer: 0, byteOffset: size, byteLength: packed.length, byteStride: stride, count, mode } },
  })
  const pad = -packed.length & 3
  chunks.push(packed, new Uint8Array(pad))
  size += packed.length + pad
  unpacked += count * stride + (-(count * stride) & 3)
  return views.length - 1
}
for (const { primitives: [p] } of json.meshes) {
  let remap = null, used = 0
  if (p.indices !== undefined) {
    const a = json.accessors[p.indices]
    const index = new Uint32Array(bytes(json.bufferViews[a.bufferView]).buffer)
    ;[remap, used] = MeshoptEncoder.reorderMesh(index, true, true)
    const wide = used > 65535
    const data = wide ? index : Uint16Array.from(index)
    a.bufferView = push(new Uint8Array(data.buffer), index.length, wide ? 4 : 2, 'TRIANGLES', 34963)
    a.componentType = wide ? 5125 : 5123
  }
  for (const i of Object.values(p.attributes)) {
    const a = json.accessors[i], view = json.bufferViews[a.bufferView], old = bytes(view), stride = view.byteStride
    let data = old
    if (remap) {
      data = new Uint8Array(used * stride)
      for (let v = 0; v < remap.length; v++) if (remap[v] !== 0xffffffff) data.set(old.subarray(v * stride, (v + 1) * stride), remap[v] * stride)
      a.count = used
    }
    a.bufferView = push(data, a.count, stride, 'ATTRIBUTES', 34962)
  }
}
json.bufferViews = views
json.buffers = [{ byteLength: size }, { byteLength: unpacked, extensions: { [EXT]: { fallback: true } } }]
json.extensionsUsed = [...(json.extensionsUsed ?? []), EXT]
json.extensionsRequired = [...(json.extensionsRequired ?? []), EXT]
let text = Buffer.from(JSON.stringify(json))
text = Buffer.concat([text, Buffer.alloc(-text.length & 3, 0x20)])
const head = Buffer.alloc(20), mid = Buffer.alloc(8)
head.writeUInt32LE(0x46546c67, 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + text.length + size, 8); head.writeUInt32LE(text.length, 12); head.writeUInt32LE(0x4e4f534a, 16)
mid.writeUInt32LE(size, 0); mid.writeUInt32LE(0x004e4942, 4)
writeFileSync(to, Buffer.concat([head, text, mid, ...chunks]))
