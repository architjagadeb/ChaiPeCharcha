"""Bakes the street's lighting and writes web/public/street/. Run: blender -b --factory-startup -P bake.py
Add `-- --trees` to redo only the trees, wires and scooter (about a minute), `-- --people` for those and the people, or `-- --fast` for a rough trial.
`-- --stall desktop` (or portrait) bakes that layout's stall, and the paving with the stall's shadows on it."""
import bpy, os, sys, math, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import street, stall; from geo import group
from mathutils import Vector as V
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../web/public/street')); os.makedirs(OUT, exist_ok=True)
FAST = '--fast' in sys.argv; PEOPLE = '--people' in sys.argv; TREES = PEOPLE or '--trees' in sys.argv; STALL = sys.argv[sys.argv.index('--stall') + 1] if '--stall' in sys.argv else ''
SIZES = {'ground': (4096, 3298), 'road': (4096, 2048), 'shops': (4096, 4096), 'props': (4096, 4096), 'people': (2048, 2048)}
if STALL: SIZES = {'ground': SIZES['ground'], 'stall': (4096, 4096)}
else: del SIZES['ground']   # the paving is baked with each stall; only its shape is exported here
SAMPLES = 24 if FAST else 96
t0 = time.time(); log = lambda *a: print('BAKE', round(time.time() - t0), *a, flush=True)
street.build(proxy=not STALL); STALL and stall.build(STALL); street.camera(STALL == 'portrait'); street.cycles(SAMPLES); sc = bpy.context.scene
sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .6
# Every place the web camera can be: both layouts, with their pointer drift
CAMS = [V((x, y, z)) for y, z in ((-6.6, 2.1), (-6.7, 3.6)) for x in (-.2, .2) for z in (z - .1, z + .1) if not STALL or (y == -6.7) == (STALL == 'portrait')]

def join(names, new):
    obs = [o for n in names for o in group.get(n, [])]; bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = o.data.name = new; return o
def seen(o):
    """Faces that some camera position can see from the front."""
    me = o.data; n = len(me.polygons); c = np.empty(n * 3); no = np.empty(n * 3); me.polygons.foreach_get('center', c); me.polygons.foreach_get('normal', no); c = c.reshape(-1, 3); no = no.reshape(-1, 3)
    ok = np.zeros(n, bool)
    for k in CAMS: ok |= ((np.array(k) - c) * no).sum(1) > 0
    return ok & (np.abs(c[:, 0]) < (c[:, 1] + 6.7) * .9 + 2.5)
def may_show(o):
    """Faces of the parts that move, which can turn into view, unless they point well away."""
    me = o.data; j, w = (np.array([d.color[:] for d in me.attributes[k].data]) for k in ('joints', 'weights')); mv = ((j > 0) & ((j.astype(int) - 1) % 6 > 0) & (w > .3)).any(1)
    return np.array([mv[p.vertices[0]] and any((k - p.center).normalized().dot(p.normal) > -.4 for k in CAMS[:1]) for p in me.polygons])
def uncovered(o, ok):
    """Of those faces, the ones not hidden behind the rest of the object. Large ones stay: they may show through gaps."""
    from mathutils.bvhtree import BVHTree
    me = o.data; tree = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
    def clear(p):
        c = p.center; pts = [c] + [c.lerp(me.vertices[i].co, t) for i in p.vertices for t in (.5, .95)]
        for k in CAMS:
            for q in pts:
                d = q - k; hit = tree.ray_cast(k, d.normalized())
                if hit[0] is None or hit[3] > d.length - 6e-4: return True
        return False
    return np.array([bool(a) and (p.area > .15 or clear(p)) for a, p in zip(ok, me.polygons)])
def save(img, path, half=False):
    st = sc.render.image_settings; st.file_format = 'WEBP'; st.color_mode = 'RGB'; st.quality = 82
    if not half: return img.save_render(path, scene=sc)
    w, h = img.size; p = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(p); p = p.reshape(h, w, 4)[:h // 2 * 2, :w // 2 * 2]
    p = (p[::2, ::2] + p[1::2, ::2] + p[::2, 1::2] + p[1::2, 1::2]) / 4; t = bpy.data.images.new('half', w // 2, h // 2, float_buffer=True); t.pixels.foreach_set(p.ravel()); t.save_render(path, scene=sc); bpy.data.images.remove(t)
if STALL: obs = {'ground': join(['ground'], 'ground'), 'stall': join(['stall'], 'stall')}
else: obs = {'ground': join(['ground'], 'ground'), 'road': join(['road', 'kerb'], 'road'), 'shops': join(['shops'], 'shops'), 'props': join(['props'], 'props'), 'people': join(['people'], 'people'), 'foliage': join(['bark', 'wires'], 'foliage')}; leaves = join(['leaves'], 'leaves')
log('built'); sc.render.bake.view_from = 'ACTIVE_CAMERA'; sc.render.bake.margin = 6; sc.render.bake.use_clear = True
vis = {}
def plan_uv(o):
    me = o.data; me.uv_layers.new(name='bake')
    for p in me.polygons:
        for l in p.loop_indices: v = me.vertices[me.loops[l].vertex_index].co; me.uv_layers['bake'].uv[l].vector = ((v.x + 5.6) / 11.2, (v.y + 4.6) / 9.02)
if not STALL and not TREES: plan_uv(obs['ground']); vis['ground'] = seen(obs['ground'])
for name, (w, h) in ({k: v for k, v in SIZES.items() if not TREES or (PEOPLE and k == 'people')}).items():
    o = obs[name]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; me = o.data
    me.uv_layers.new(name='bake'); me.uv_layers.active = me.uv_layers['bake']; ok = vis[name] = uncovered(o, seen(o)) if name == 'stall' else seen(o)   # moving arms uncover what is behind them
    if name == 'people': ok |= may_show(o)
    me.uv_layers['bake'].uv.foreach_set('vector', np.full(len(me.loops) * 2, -2., np.float32))
    if name == 'ground': me.uv_layers.remove(me.uv_layers['bake']); plan_uv(o); me.uv_layers.active = me.uv_layers['bake']
    else:
        me.polygons.foreach_set('select', ok); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=0, correct_aspect=True)
        bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(shape_method='AABB', rotate=True, margin_method='FRACTION', margin=.0006); bpy.ops.object.mode_set(mode='OBJECT')
    log(name, 'unwrapped', int(ok.sum()), 'of', len(ok), 'faces')
    k = 4 if FAST else 1; img = bpy.data.images.new(name, w // k, h // k, float_buffer=True)
    for mt in {s.material for s in o.material_slots}:
        nd = mt.node_tree.nodes; t = nd.get('BAKE') or nd.new('ShaderNodeTexImage'); t.name = 'BAKE'; t.image = img; nd.active = t
    bpy.ops.object.bake(type='COMBINED'); log(name, 'baked')
    if name == 'people':   # parts buried in a sleeve or a grip bake black, but can show when an arm moves: give them a dim version of their own colour
        get = lambda im: (lambda a: (im.pixels.foreach_get(a), a.reshape(-1, 4))[1])(np.empty(w // k * (h // k) * 4, np.float32)); lit = get(img)
        plain = bpy.data.images.new('plain', w // k, h // k, float_buffer=True)
        for mt in {s.material for s in o.material_slots}: mt.node_tree.nodes['BAKE'].image = plain
        sc.cycles.samples = 4; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}); sc.cycles.samples = SAMPLES
        lit[:, :3] += np.clip(1 - lit[:, :3].max(1, keepdims=True) / .003, 0, 1) * get(plain)[:, :3] * .1; img.pixels.foreach_set(lit.ravel()); img.update()
    f = f'{OUT}/{name}_{STALL}' if STALL else f'{OUT}/{name}'; save(img, f + '.webp'); save(img, f + '_s.webp', True); bpy.data.images.remove(img)
# Leaves, bark, wires and the scooter keep their light per vertex
def vertex_bake(o):
    """Bakes light into the vertices and returns it as 8-bit sRGB."""
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; me = o.data
    at = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = at; sc.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='COMBINED')
    n = len(me.vertices); c = np.empty(n * 4, np.float32); at.data.foreach_get('color', c); side = math.ceil(math.sqrt(n)); buf = np.ones(side * side * 4, np.float32); buf[:n * 4] = c
    im = bpy.data.images.new('vc', side, side, float_buffer=True); im.pixels.foreach_set(buf); s = sc.render.image_settings; s.file_format = 'PNG'; s.color_mode = 'RGBA'; tmp = bpy.app.tempdir + o.name + '.png'; im.save_render(tmp, scene=sc)
    im2 = bpy.data.images.load(tmp); im2.colorspace_settings.name = 'Non-Color'; d = np.empty(side * side * 4, np.float32); im2.pixels.foreach_get(d)
    d = np.round(d[:n * 4].reshape(-1, 4) * 255).astype(np.uint8); d[:, 3] = 255; log(o.name, 'baked'); return d
if STALL: del obs['ground']
else:
    colours = {'foliage': vertex_bake(obs['foliage'])}; leaf_col = vertex_bake(leaves)
    street.scooter(); obs['scooter'] = sco = join(['scooter'], 'scooter'); sco.location = (0, 6.9, .06)   # on the road, with soft light from both sides
    for y in (3.4, 10.2): street.area((0, y, 3.2), (3, 1), 60, (1, .72, .45), (math.radians(50 if y < 6 else -50), 0, 0))
    colours['scooter'] = vertex_bake(sco)

# A small GLB written by hand: 16-bit positions and UVs, 8-bit colours (kept in sRGB, the web side decodes them)
import json, struct
old = open(f'{OUT}/street.glb', 'rb').read() if TREES else b''
blob = bytearray(); G = dict(asset=dict(version='2.0'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[])
def acc(a, kind, ct, target, norm=False, **kw):
    while len(blob) % 4: blob.append(0)
    G['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=target, **({'byteStride': a.strides[0]} if target == 34962 else {}))); blob.extend(a.tobytes())
    G['accessors'].append(dict(bufferView=len(G['bufferViews']) - 1, componentType=ct, count=len(a), type=kind, normalized=norm, **kw)); return len(G['accessors']) - 1
def node(name, attrs, mid, half, extras=None, **prim):
    G['meshes'].append(dict(name=name, primitives=[dict(attributes=attrs, **prim)])); G['nodes'].append(dict(name=name, mesh=len(G['meshes']) - 1, translation=[float(x) for x in mid], scale=[float(half)] * 3, **({'extras': extras} if extras else {}))); G['scenes'][0]['nodes'].append(len(G['nodes']) - 1)
def quantise(P_):
    lo = P_.min(0); half = max((P_.max(0) - lo).max() / 2, 1e-6); mid = (P_.max(0) + lo) / 2; q = np.zeros((len(P_), 4), np.int16); q[:, :3] = np.round((P_ - mid) / half * 32767)
    return acc(q, 'VEC3', 5122, 34962, True, min=q[:, :3].min(0).tolist(), max=q[:, :3].max(0).tolist()), mid, half
KEPT = ('ground', 'road', 'shops', 'props') + (() if PEOPLE else ('people',))
if TREES:   # keep the parts that were not baked again
    n = struct.unpack('<I', old[12:16])[0]; J = json.loads(old[20:20 + n]); data = old[28 + n:]
    def keep(i):
        a = dict(J['accessors'][i]); v = dict(J['bufferViews'][a['bufferView']]); raw = data[v['byteOffset']:v['byteOffset'] + v['byteLength']]
        while len(blob) % 4: blob.append(0)
        v['byteOffset'] = len(blob); blob.extend(raw); G['bufferViews'].append(v); a['bufferView'] = len(G['bufferViews']) - 1; G['accessors'].append(a); return len(G['accessors']) - 1
    for nd in J['nodes']:
        if nd['name'] in KEPT: p = J['meshes'][nd['mesh']]['primitives'][0]; node(nd['name'], {k: keep(v) for k, v in p['attributes'].items()}, nd['translation'], nd['scale'][0], nd.get('extras'), indices=keep(p['indices']))
for name, o in obs.items():
    if TREES and name in KEPT: continue
    me = o.data; me.calc_loop_triangles(); T = len(me.loop_triangles); tv = np.empty(T * 3, np.int32); tl = tv.copy(); tp = np.empty(T, np.int32)
    me.loop_triangles.foreach_get('vertices', tv); me.loop_triangles.foreach_get('loops', tl); me.loop_triangles.foreach_get('polygon_index', tp)
    if name in vis: k = np.repeat(vis[name][tp], 3); tv = tv[k]; tl = tl[k]
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[:, [0, 2, 1]] * (1, 1, -1)
    uv = None
    if name in SIZES or name == 'ground': uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['bake'].uv.foreach_get('vector', uv); uv = np.round(np.clip(uv.reshape(-1, 2) * (1, -1) + (0, 1), 0, 1) * 65535).astype(np.uint16)
    key = np.column_stack([tv, uv[tl]]) if uv is not None else tv[:, None]; uq, ix = np.unique(key, axis=0, return_inverse=True); pos, mid, half = quantise(co[uq[:, 0]]); at_ = dict(POSITION=pos)
    if uv is not None: at_['TEXCOORD_0'] = acc(uq[:, 1:].astype(np.uint16), 'VEC2', 5123, 34962, True)
    else: at_['COLOR_0'] = acc(colours[name][uq[:, 0]], 'VEC4', 5121, 34962, True)
    big = len(uq) > 65535; ind = acc(ix.ravel().astype(np.uint32 if big else np.uint16), 'SCALAR', 5125 if big else 5123, 34963)
    extras = None
    if name == 'people':
        j, w = (np.array([d.color[:] for d in me.attributes[k].data])[uq[:, 0]] for k in ('joints', 'weights')); w = np.round(w / w.sum(1, keepdims=True) * 255); w[np.arange(len(w)), w.argmax(1)] += 255 - w.sum(1)
        at_['JOINTS_0'] = acc(np.round(j).astype(np.uint8), 'VEC4', 5121, 34962); at_['WEIGHTS_0'] = acc(w.astype(np.uint8), 'VEC4', 5121, 34962, True)
        flip = lambda p: [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]; extras = dict(rig=[dict(name=r['name'], at=flip(r['at']), yaw=round(r['yaw'], 4), hip=flip(r['hip']), neck=flip(r['neck']), arms=[[flip(p) for p in a] for a in r['arms']]) for r in street.people.RIG])
    node(name, at_, mid, half, extras, indices=ind)
    log(name, len(ix.ravel()) // 3, 'triangles', len(uq), 'vertices')
if not STALL:
    # Leaves are one shape drawn many times: a centre, a turn, a size (in the colour's fourth byte) and a colour each
    v = np.empty(len(leaves.data.vertices) * 3, np.float32); leaves.data.vertices.foreach_get('co', v); v = (v.reshape(-1, 3)[:, [0, 2, 1]] * (1, 1, -1)).reshape(-1, 4, 3)
    size = np.linalg.norm(v[:, 3] - v[:, 1], axis=1, keepdims=True); Y = (v[:, 3] - v[:, 1]) / size; D = (v[:, 2] - v[:, 0]) / size; W = np.cross(D, Y); X = (2.4 * D + .1 * W) / 5.77; Z = (2.4 * W - .1 * D) / 5.77
    from mathutils import Matrix
    quat = np.array([(lambda q: (q.x, q.y, q.z, q.w))(Matrix(m_.tolist()).to_quaternion()) for m_ in np.stack([X, Y, Z], axis=2)])
    pos, mid, half = quantise((v[:, 1] + v[:, 3]) / 2 - .12 * size * Z); lc = np.round(leaf_col.reshape(-1, 4, 4).mean(1)).astype(np.uint8); lc[:, 3] = np.clip(np.round(size[:, 0] / .2 * 255), 0, 255)
    node('leaves', dict(POSITION=pos, COLOR_0=acc(lc, 'VEC4', 5121, 34962, True), _TURN=acc(np.round(quat * 127).astype(np.int8), 'VEC4', 5120, 34962, True)), mid, half, mode=0); log(len(size), 'leaves')
while len(blob) % 4: blob.append(0)
G['buffers'] = [dict(byteLength=len(blob))]; j = json.dumps(G, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
open(f'{OUT}/stall_{STALL}.glb' if STALL else f'{OUT}/street.glb', 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)
log('done', {f: os.path.getsize(f'{OUT}/{f}') // 1024 for f in sorted(os.listdir(OUT))})
