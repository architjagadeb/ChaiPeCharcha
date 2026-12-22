/*
 * Makes the web copies of the characters: node scripts/shrink-models.mjs [name ...]
 * Reads model-originals/NAME.glb and writes public/models/NAME.glb and NAME_s.glb (half-size pictures, for phones).
 * No detail is removed: the same triangles and movements, packed with meshopt, and the pictures as WebP by Blender.
 */
import { execFileSync } from 'node:child_process'
import { mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { MeshoptEncoder } from 'meshoptimizer'

const BLENDER = process.env.BLENDER ?? '/Applications/Blender.app/Contents/MacOS/Blender'
const root = join(import.meta.dirname, '..')
const from = join(root, 'model-originals'), to = join(root, 'public/models')
const names = process.argv.length > 2 ? process.argv.slice(2) : readdirSync(from).filter((f) => f.endsWith('.glb')).map((f) => f.slice(0, -4))
await MeshoptEncoder.ready

const ARRAYS = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }
const WIDTH = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }
const EXT = 'KHR_meshopt_compression'

function open(name) {
  const file = readFileSync(join(from, `${name}.glb`))
  const length = file.readUInt32LE(12)
  const json = JSON.parse(file.toString('utf8', 20, 20 + length))
  const bin = file.subarray(28 + length)
  const view = (i) => { const v = json.bufferViews[i]; return bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength) }
  /** An accessor's numbers, tightly packed. */
  const numbers = (i) => {
    const a = json.accessors[i], T = ARRAYS[a.componentType], width = WIDTH[a.type], size = width * T.BYTES_PER_ELEMENT
    const bytes = view(a.bufferView), stride = json.bufferViews[a.bufferView].byteStride ?? size, tight = new Uint8Array(a.count * size)
    for (let k = 0; k < a.count; k++) { const at = (a.byteOffset ?? 0) + k * stride; tight.set(bytes.subarray(at, at + size), k * size) }
    return new T(tight.buffer)
  }
  return { json, view, numbers }
}

function pack({ json, view, numbers }, picture) {
  const out = structuredClone(json)
  const chunks = [], views = []
  let size = 0, unpacked = 0
  const push = (bytes) => { const at = size; chunks.push(bytes); size += bytes.length; const pad = -size & 3; if (pad) { chunks.push(new Uint8Array(pad)); size += pad } return at }
  const packed = (bytes, count, stride, mode, filter, target) => {
    const data = MeshoptEncoder.encodeGltfBuffer(bytes, count, stride, mode, 1)
    const byteLength = count * stride
    views.push({
      buffer: 1, byteOffset: unpacked, byteLength, ...(target && { target }), ...(target === 34962 && { byteStride: stride }),
      extensions: { [EXT]: { buffer: 0, byteOffset: push(data), byteLength: data.length, byteStride: stride, count, mode, ...(filter && { filter }) } },
    })
    unpacked += byteLength + (-byteLength & 3)
    return views.length - 1
  }
  const done = new Set()
  const set = (i, change) => { done.add(i); const a = out.accessors[i]; delete a.byteOffset; Object.assign(a, change) }
  const asBytes = (a) => new Uint8Array(a.buffer, a.byteOffset, a.byteLength)

  for (const mesh of json.meshes) for (const p of mesh.primitives) {
    if (p.targets || done.has(p.indices) || Object.values(p.attributes).some((i) => done.has(i))) throw new Error('Shared or morphing geometry is not handled')
    const index = Uint32Array.from(numbers(p.indices))
    // Same triangles in an order that packs better; `remap` says where each corner moved
    const [remap, used] = MeshoptEncoder.reorderMesh(index, true, true)
    const wide = used > 65535
    set(p.indices, { bufferView: packed(asBytes(wide ? index : Uint16Array.from(index)), index.length, wide ? 4 : 2, 'TRIANGLES', undefined, 34963), componentType: wide ? 5125 : 5123 })
    for (const [kind, i] of Object.entries(p.attributes)) {
      const a = json.accessors[i], width = WIDTH[a.type], old = numbers(i)
      const moved = new old.constructor(used * width)
      for (let v = 0; v < remap.length; v++) if (remap[v] !== 0xffffffff) for (let k = 0; k < width; k++) moved[remap[v] * width + k] = old[v * width + k]
      if (kind === 'POSITION') {
        const bytes = MeshoptEncoder.encodeFilterExp(moved, used, 12, 16, 'SharedComponent')
        const min = [1e9, 1e9, 1e9], max = [-1e9, -1e9, -1e9]
        moved.forEach((n, k) => { min[k % 3] = Math.min(min[k % 3], n); max[k % 3] = Math.max(max[k % 3], n) })
        set(i, { bufferView: packed(bytes, used, 12, 'ATTRIBUTES', 'EXPONENTIAL', 34962), count: used, min, max })
      } else if (kind === 'NORMAL') {
        const four = new Float32Array(used * 4)
        for (let v = 0; v < used; v++) { const [x, y, z] = moved.subarray(v * 3, v * 3 + 3), l = Math.hypot(x, y, z) || 1; four.set([x / l, y / l, z / l, 0], v * 4) }
        set(i, { bufferView: packed(MeshoptEncoder.encodeFilterOct(four, used, 8, 12), used, 8, 'ATTRIBUTES', 'OCTAHEDRAL', 34962), count: used, componentType: 5122, normalized: true, min: undefined, max: undefined })
      } else {
        // Rows must be a multiple of four bytes
        const size = width * old.BYTES_PER_ELEMENT, stride = (size + 3) & ~3, bytes = new Uint8Array(used * stride), raw = asBytes(moved)
        for (let v = 0; v < used; v++) bytes.set(raw.subarray(v * size, (v + 1) * size), v * stride)
        set(i, { bufferView: packed(bytes, used, stride, 'ATTRIBUTES', undefined, 34962), count: used })
      }
    }
  }
  for (const clip of json.animations ?? []) clip.samplers.forEach((s, k) => {
    const turns = clip.channels.some((c) => c.sampler === k && c.target.path === 'rotation')
    for (const i of [s.input, s.output]) {
      if (done.has(i)) continue
      const a = json.accessors[i], data = numbers(i)
      if (i === s.output && turns && a.componentType === 5126) set(i, { bufferView: packed(MeshoptEncoder.encodeFilterQuat(data, a.count, 8, 16), a.count, 8, 'ATTRIBUTES', 'QUATERNION'), componentType: 5122, normalized: true, min: undefined, max: undefined })
      else {
        const stride = WIDTH[a.type] * data.BYTES_PER_ELEMENT
        if (stride % 4) { views.push({ buffer: 0, byteOffset: push(asBytes(data)), byteLength: data.byteLength }); set(i, { bufferView: views.length - 1 }) }
        else set(i, { bufferView: packed(asBytes(data), a.count, stride, 'ATTRIBUTES') })
      }
    }
  })
  // Whatever is left, such as where the bones rest, goes in as it was
  json.accessors.forEach((a, i) => {
    if (done.has(i)) return
    const data = asBytes(numbers(i))
    views.push({ buffer: 0, byteOffset: push(data), byteLength: data.length })
    set(i, { bufferView: views.length - 1 })
  })
  json.images.forEach((image, i) => {
    const smaller = picture(image.name), old = view(image.bufferView)
    // A few pictures, such as the hair, are already smaller than their WebP
    const data = smaller.length < old.length ? smaller : old
    views.push({ buffer: 0, byteOffset: push(data), byteLength: data.length })
    out.images[i] = { name: image.name, mimeType: data === old ? image.mimeType : 'image/webp', bufferView: views.length - 1 }
  })
  out.textures = json.textures.map(({ source, ...t }) => (out.images[source].mimeType === 'image/webp' ? { ...t, extensions: { EXT_texture_webp: { source } } } : { ...t, source }))
  const extra = [EXT, 'EXT_texture_webp', 'KHR_mesh_quantization']
  out.extensionsUsed = [...new Set([...(json.extensionsUsed ?? []), ...extra])]
  out.extensionsRequired = [...new Set([...(json.extensionsRequired ?? []), ...extra])]
  out.bufferViews = views
  out.buffers = [{ byteLength: size }, { byteLength: unpacked, extensions: { [EXT]: { fallback: true } } }]
  let text = Buffer.from(JSON.stringify(out))
  text = Buffer.concat([text, Buffer.alloc(-text.length & 3, ' ')])
  const head = Buffer.alloc(20), mid = Buffer.alloc(8)
  head.write('glTF'); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + text.length + size, 8); head.writeUInt32LE(text.length, 12); head.write('JSON', 16)
  mid.writeUInt32LE(size, 0); mid.write('BIN\0', 4)
  return Buffer.concat([head, text, mid, ...chunks])
}

const work = mkdtempSync(join(tmpdir(), 'shrink-'))
try {
  const before = join(work, 'before'), after = join(work, 'after')
  mkdirSync(before); mkdirSync(after)
  const models = names.map((name) => ({ name, ...open(name) }))
  for (const { name, json, view } of models) for (const image of json.images) writeFileSync(join(before, `${name}.${image.name}.${image.mimeType === 'image/png' ? 'png' : 'jpg'}`), view(image.bufferView))
  const log = execFileSync(BLENDER, ['-b', '--factory-startup', '--python-exit-code', '1', '-P', join(import.meta.dirname, 'shrink_pictures.py'), '--', before, after], { encoding: 'utf8' })
  if (process.env.VERBOSE) console.log(log.split('\n').filter((l) => l.startsWith('PICTURE')).join('\n'))
  const kb = (file) => Math.round(statSync(file).size / 1024)
  for (const model of models) {
    for (const suffix of ['', '_s']) writeFileSync(join(to, `${model.name}${suffix}.glb`), pack(model, (image) => readFileSync(join(after, `${model.name}.${image}${suffix}.webp`))))
    console.log(model.name, kb(join(from, `${model.name}.glb`)), '->', kb(join(to, `${model.name}.glb`)), 'KB, phones', kb(join(to, `${model.name}_s.glb`)), 'KB')
  }
} finally { rmSync(work, { recursive: true, force: true }) }
