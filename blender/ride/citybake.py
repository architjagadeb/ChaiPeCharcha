"""Bakes a city's light into pictures and writes web/public/ride/NAME.glb and its WebP pictures. models.py bakes the auto, the traffic and the tunnel with the same parts.
Run: blender -b --factory-startup -P citybake.py -- delhi [--fast]
The auto runs on rails, so only what can be seen from along its way is kept, and what it passes closest gets the most of the picture.
Same method as ../street/bake.py; the shapes are then packed by web/scripts/pack-ride.mjs."""
import sys, os, time, importlib, json, struct, subprocess, tempfile, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cities'))
from kit import *; import look, numpy as np
from mathutils.bvhtree import BVHTree
WEB = os.path.abspath(os.path.join(HERE, '../../web')); OUT = f'{WEB}/public/ride'; os.makedirs(OUT, exist_ok=True); STAGE = tempfile.mkdtemp()      # files wait here until all are done, so that a bake which stops halfway changes nothing
FAST = '--fast' in sys.argv; K = 4 if FAST else 1
SIDE = math.tan(math.radians(62)); CAMS, TREE = [], None
t0 = time.time(); log = lambda *a: print('BAKE', round(time.time() - t0), *a, flush=True)

def density(lo, hi):
    """How large each part gets on the picture, by the nearest the auto comes with the part still in view. lo and hi are the parts' corners."""
    best = np.full(len(lo), 1e9)
    for c in CAMS:
        p = np.clip(np.array(c), lo, hi); p[:, 1] = np.maximum(p[:, 1], np.minimum(hi[:, 1], c.y + np.abs(p[:, 0] - c.x) / SIDE)); d = np.linalg.norm(p - np.array(c), axis=1); best = np.where(hi[:, 1] > c.y, np.minimum(best, d), best)
    return 1 / np.maximum(best, 3.2)
def join(parts, new, weigh=True):
    """One shape from many, made directly: Blender's own join takes minutes for this many. `parts` maps a name to its objects."""
    obs = [(i, o) for i, l in enumerate(parts.values()) for o in l]; mats, co, lv, ls, mi, sm, uv, pt, dn, jw = {}, [], [], [], [], [], [], [], [], ([], []); base = 0; get = lambda c, a, n, t: (lambda x: (c.foreach_get(a, x), x)[1])(np.empty(n, t))
    for i, o in obs:
        me = o.data; V_, L_, P_ = len(me.vertices), len(me.loops), len(me.polygons); co.append(get(me.vertices, 'co', V_ * 3, np.float32).reshape(-1, 3)); lv.append(get(me.loops, 'vertex_index', L_, np.int32) + base); ls.append(get(me.polygons, 'loop_total', P_, np.int32))
        slot = np.array([mats.setdefault(x.name, (len(mats), x))[0] for x in me.materials] or [0]); mi.append(slot[np.minimum(get(me.polygons, 'material_index', P_, np.int32), len(slot) - 1)]); sm.append(get(me.polygons, 'use_smooth', P_, bool))
        uv.append(get(me.uv_layers['src'].uv, 'vector', L_ * 2, np.float32) if 'src' in me.uv_layers else np.zeros(L_ * 2, np.float32)); pt.append(np.full(V_, i, np.int32)); base += V_
        for k, q in enumerate(('joints', 'weights')): jw[k].append(get(me.attributes[q].data, 'color', V_ * 4, np.float32) if q in me.attributes else np.tile(np.float32([k, 0, 0, 0]), V_))
    n = [len(c) for c in co]; boost = np.repeat([o.get('boost', 1.) for _, o in obs], n).astype(np.float32)     # what has writing on it gets more
    if weigh: dn = np.repeat(density(np.array([c.min(0) for c in co]), np.array([c.max(0) for c in co])), n).astype(np.float32) * boost
    me = bpy.data.meshes.new(new); lt = np.concatenate(ls); lv = np.concatenate(lv); me.vertices.add(base); me.vertices.foreach_set('co', np.concatenate(co).ravel()); me.loops.add(len(lv)); me.loops.foreach_set('vertex_index', lv); me.polygons.add(len(lt)); me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(lt)[:-1]]).astype(np.int32))
    for _, x in sorted(mats.values(), key=lambda q: q[0]): me.materials.append(x)
    me.polygons.foreach_set('material_index', np.concatenate(mi).astype(np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.concatenate(sm)); me.uv_layers.new(name='src').uv.foreach_set('vector', np.concatenate(uv))
    me.attributes.new('part', 'INT', 'POINT').data.foreach_set('value', np.concatenate(pt))
    me.attributes.new('boost', 'FLOAT', 'POINT').data.foreach_set('value', boost)
    if weigh: me.attributes.new('dens', 'FLOAT', 'POINT').data.foreach_set('value', dn)
    for k, q in enumerate(('joints', 'weights')): me.attributes.new(q, 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.concatenate(jw[k]))
    bpy.data.batch_remove([o for _, o in obs]); o = bpy.data.objects.new(new, me); bpy.context.scene.collection.objects.link(o); return o
def tree(obs):
    global TREE; V_, F_ = [], []
    for o in obs: b = len(V_); V_ += [v.co for v in o.data.vertices]; F_ += [[b + i for i in p.vertices] for p in o.data.polygons]
    TREE = BVHTree.FromPolygons(V_, F_)
def seen(o):
    """Faces the auto's passenger can see at some point of the way."""
    me = o.data; n = len(me.polygons); c, no = np.empty(n * 3), np.empty(n * 3); me.polygons.foreach_get('center', c); me.polygons.foreach_get('normal', no); c, no = c.reshape(-1, 3), no.reshape(-1, 3); area = np.empty(n); me.polygons.foreach_get('area', area)
    ok = np.zeros(n, bool); polys = me.polygons; vs = [v.co.copy() for v in me.vertices]
    for k in CAMS:
        d = c - np.array(k); face = (-d * no).sum(1) > 0; ahead = (np.abs(d[:, 0]) - 2.5 < (d[:, 1] + 3) * SIDE) & (d[:, 1] > -3) & (np.abs(d[:, 2]) - 2 < np.maximum(d[:, 1] + 3, 2) * .95); big = area > .5
        ok |= big & face & ahead
        for i in np.nonzero(face & ahead & ~ok)[0]:
            p = polys[int(i)]; q = p.center
            pts = [q, *(q.lerp(vs[j], .9) for j in p.vertices[:4])]
            if area[i] > .06 and len(p.vertices) == 4: a, b, c_, d_ = (vs[j] for j in p.vertices); st = min(8, 3 + int(area[i] * 3)); pts += [a.lerp(b, u).lerp(d_.lerp(c_, u), v) for u in np.linspace(.06, .94, st) for v in np.linspace(.06, .94, st)]     # a wall may show only through a gap
            for t in pts:
                e = t - k; L = e.length; hit = TREE.ray_cast(k, e / L)
                if hit[0] is None or hit[3] > L - 2e-3: ok[i] = True; break
    return ok
QUALITY = 80
def save(img, path, half=False):
    sc = bpy.context.scene; st = sc.render.image_settings; st.file_format = 'WEBP'; st.color_mode = 'RGB'; st.quality = QUALITY
    if not half: return img.save_render(path, scene=sc)
    w, h = img.size; p = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(p); p = p.reshape(h, w, 4); p = (p[::2, ::2] + p[1::2, ::2] + p[::2, 1::2] + p[1::2, 1::2]) / 4
    t = bpy.data.images.new('half', w // 2, h // 2, float_buffer=True); t.pixels.foreach_set(p.ravel()); t.save_render(path, scene=sc); bpy.data.images.remove(t)
def select(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def unwrap(o, ok):
    """Unwraps the kept faces on a copy of the shape in which each part is swollen by its density, so that the picture is shared out to match."""
    me = o.data; select(o); n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); dens = np.empty(n, np.float32); me.attributes['dens'].data.foreach_get('value', dens)
    me.vertices.foreach_set('co', (co.reshape(-1, 3) * dens[:, None] * 8).ravel()); me.uv_layers.new(name='bake'); me.uv_layers.active = me.uv_layers['bake']; me.uv_layers['bake'].uv.foreach_set('vector', np.full(len(me.loops) * 2, -2., np.float32)); me.update()
    me.polygons.foreach_set('select', ok); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); me.update()
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=0, correct_aspect=True); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(shape_method='AABB', rotate=True, margin_method='FRACTION', margin=.0005); bpy.ops.object.mode_set(mode='OBJECT')
    me.vertices.foreach_set('co', co); me.update()

def ready(samples=80):
    sc = bpy.context.scene; b = sc.render.bake; b.view_from = 'ACTIVE_CAMERA'; b.margin = 5; b.use_clear = True; street.cycles(16 if FAST else samples); sc.cycles.use_auto_tile = False      # tiles go through files on disk, and writing those can crash Blender
def light_picture(o, size):
    """Bakes everything the light does to the object into a new picture."""
    select(o); img = bpy.data.images.new(o.name, size // K, size // K, float_buffer=True)
    for mt in {s.material for s in o.material_slots}: nd = mt.node_tree.nodes; t = nd.get('BAKE') or nd.new('ShaderNodeTexImage'); t.name = 'BAKE'; t.image = img; nd.active = t
    bpy.context.scene.render.bake.target = 'IMAGE_TEXTURES'; bpy.ops.object.bake(type='COMBINED'); log(o.name, 'baked'); return img
def pictures(img, name, big=True):
    if big: save(img, f'{STAGE}/{name}.webp')
    save(img, f'{STAGE}/{name}_s.webp', True)
def vertex_bake(o):
    select(o); me = o.data; at_ = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = at_; sc = bpy.context.scene; sc.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='COMBINED')
    n = len(me.vertices); c = np.empty(n * 4, np.float32); at_.data.foreach_get('color', c); q = math.ceil(math.sqrt(n)); buf = np.ones(q * q * 4, np.float32); buf[:n * 4] = c
    im = bpy.data.images.new('vc', q, q, float_buffer=True); im.pixels.foreach_set(buf); s = sc.render.image_settings; s.file_format = 'PNG'; s.color_mode = 'RGBA'; tmp = bpy.app.tempdir + 'vc.png'; im.save_render(tmp, scene=sc)
    im = bpy.data.images.load(tmp); im.colorspace_settings.name = 'Non-Color'; d = np.empty(q * q * 4, np.float32); im.pixels.foreach_get(d); d = np.round(d[:n * 4].reshape(-1, 4) * 255).astype(np.uint8); d[:, 3] = 255; return d

blob = bytearray(); G = dict(asset=dict(version='2.0'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[])
def acc(a, kind, ct, target, norm=False, **kw):
    while len(blob) % 4: blob.append(0)
    G['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=target, **({'byteStride': a.strides[0]} if target == 34962 else {}))); blob.extend(a.tobytes()); G['accessors'].append(dict(bufferView=len(G['bufferViews']) - 1, componentType=ct, count=len(a), type=kind, normalized=norm, **kw)); return len(G['accessors']) - 1
def node(name, attrs, mid, half, extras=None, **prim): G['meshes'].append(dict(name=name, primitives=[dict(attributes=attrs, **prim)])); G['nodes'].append(dict(name=name, mesh=len(G['meshes']) - 1, translation=[float(x) for x in mid], scale=[float(half)] * 3, **({'extras': extras} if extras else {}))); G['scenes'][0]['nodes'].append(len(G['nodes']) - 1)
def quantise(P_, step=1): lo = P_.min(0); half = max((P_.max(0) - lo).max() / 2, 1e-6); mid = (P_.max(0) + lo) / 2; q = np.zeros((len(P_), 4), np.int16); q[:, :3] = np.round((P_ - mid) / half * 32767 / step).clip(-(32767 // step), 32767 // step) * step; return acc(q, 'VEC3', 5122, 34962, True, min=q[:, :3].min(0).tolist(), max=q[:, :3].max(0).tolist()), mid, half
def shape(name, o, keep, part=None, pivot=(0, 0, 0), rig=False, coarse=False):
    """Writes the kept faces of an object, or of one part of it, seen from its pivot."""
    me = o.data; me.calc_loop_triangles(); T = len(me.loop_triangles); tv, tl, tp = np.empty(T * 3, np.int32), np.empty(T * 3, np.int32), np.empty(T, np.int32); me.loop_triangles.foreach_get('vertices', tv); me.loop_triangles.foreach_get('loops', tl); me.loop_triangles.foreach_get('polygon_index', tp)
    k = np.repeat(keep[tp], 3)
    if part is not None: a = np.empty(len(me.vertices), np.int32); me.attributes['part'].data.foreach_get('value', a); k &= a[tv] == part
    tv, tl = tv[k], tl[k]; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = (co.reshape(-1, 3) - np.float32(pivot))[:, [0, 2, 1]] * (1, 1, -1)
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['bake'].uv.foreach_get('vector', uv); uv = np.round(np.clip(uv.reshape(-1, 2) * (1, -1) + (0, 1), 0, 1) * 65535).astype(np.uint16) & (0xFFF8 if coarse else 0xFFFF)     # finer than the picture needs, and packs worse
    uq, ix = np.unique(np.column_stack([tv, uv[tl]]), axis=0, return_inverse=True); used = co[uq[:, 0]]; pos, mid, half = quantise(used, 2 if name == 'near' else 1); at_ = dict(POSITION=pos, TEXCOORD_0=acc(uq[:, 1:].astype(np.uint16), 'VEC2', 5123, 34962, True)); extras = None
    if rig:
        j, w = (np.array([d.color[:] for d in me.attributes[q].data])[uq[:, 0]] for q in ('joints', 'weights')); w = np.round(w / w.sum(1, keepdims=True) * 255); w[np.arange(len(w)), w.argmax(1)] += 255 - w.sum(1); at_ |= dict(JOINTS_0=acc(np.round(j).astype(np.uint8), 'VEC4', 5121, 34962), WEIGHTS_0=acc(w.astype(np.uint8), 'VEC4', 5121, 34962, True))
        flip = lambda p: [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]; extras = dict(rig=[dict(name=r['name'], at=flip(r['at']), yaw=round(r['yaw'], 4), hip=flip(r['hip']), neck=flip(r['neck']), arms=[[flip(p) for p in a] for a in r['arms']]) for r in people.RIG])
    node(name, at_, mid, half, extras, indices=acc(ix.ravel().astype(np.uint32), 'SCALAR', 5125, 34963)); log(name, len(ix.ravel()) // 3, 'triangles', len(uq), 'vertices')
def leaf_points(leaves):
    """One shape drawn many times: a centre, a turn, a size (in the colour's fourth byte) and a colour each."""
    col = vertex_bake(leaves); v = np.empty(len(leaves.data.vertices) * 3, np.float32); leaves.data.vertices.foreach_get('co', v); v = (v.reshape(-1, 3)[:, [0, 2, 1]] * (1, 1, -1)).reshape(-1, 4, 3)
    size = np.linalg.norm(v[:, 3] - v[:, 1], axis=1, keepdims=True); Y = (v[:, 3] - v[:, 1]) / size; D = (v[:, 2] - v[:, 0]) / size; W = np.cross(D, Y); X = (2.4 * D + .1 * W) / 5.77; Z = (2.4 * W - .1 * D) / 5.77; big = float(size.max())
    quat = np.array([(lambda q: (q.x, q.y, q.z, q.w))(Matrix(m_.tolist()).to_quaternion()) for m_ in np.stack([X, Y, Z], axis=2)]); pos, mid, half = quantise((v[:, 1] + v[:, 3]) / 2 - .12 * size * Z, 16); lc = np.round(col.reshape(-1, 4, 4).mean(1)).astype(np.uint8); lc[:, 3] = np.round(size[:, 0] / big * 255)
    node('leaves', dict(POSITION=pos, COLOR_0=acc(lc, 'VEC4', 5121, 34962, True), _TURN=acc(np.round(quat * 127).astype(np.int8), 'VEC4', 5120, 34962, True)), mid, half, dict(leaf=round(big, 4)), mode=0); log(len(size), 'leaves')
def finish_file(name):
    while len(blob) % 4: blob.append(0)
    G['buffers'] = [dict(byteLength=len(blob))]; j = json.dumps(G, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); raw = f'{tempfile.mkdtemp()}/{name}.glb'
    open(raw, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob); log('raw', os.path.getsize(raw) // 1024, 'KB')
    subprocess.run(['node', f'{WEB}/scripts/pack-ride.mjs', raw, f'{STAGE}/{name}.glb'], check=True); [shutil.move(f'{STAGE}/{f}', f'{OUT}/{f}') for f in os.listdir(STAGE)]; log('done', {f: os.path.getsize(f'{OUT}/{f}') // 1024 for f in sorted(os.listdir(OUT)) if f.startswith(name)})

if __name__ == '__main__':
    NAME = sys.argv[sys.argv.index('--') + 1]; QUALITY = 66; city = importlib.import_module(NAME); sc = look.world(city); log('built'); fall = getattr(city, 'fall', lambda y: 0.); CAMS += [V((-1.16, y, 1.62 + fall(y))) for y in np.arange(city.START + .5, city.END + 1, 3.5)]
    street.camera(); sc.camera.location = (-1.16, -8, 1.62); ready()
    obs = {k: join({n: group.pop(n, []) for n in v}, k) for k, v in dict(near=['near'], rest=['rest', 'bark'], people=['people']).items()}; leaves = join(dict(leaves=group.pop('leaves')), 'leaves', False) if group.get('leaves') else None; log('joined')
    tree([obs['near'], obs['rest']]); log('tree')      # people move, so they hide nothing
    for k, o in obs.items():
        ok = seen(o); log(k, 'keeps', int(ok.sum()), 'of', len(ok)); me = o.data
        if k == 'people' and len(ok):   # arms and heads turn, so keep the skin round what shows
            lt = np.empty(len(ok), np.int32); me.polygons.foreach_get('loop_total', lt); face = np.repeat(np.arange(len(ok)), lt); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi)
            for _ in range(6): near = np.zeros(len(me.vertices), bool); near[vi[ok[face]]] = True; ok = np.bincount(face, near[vi], len(ok)) > 0
        unwrap(o, ok); log(k, 'unwrapped'); pictures(light_picture(o, dict(near=4096, rest=4096, people=2048)[k]), f'{NAME}_{k}'); shape(k, o, ok, rig=k == 'people', coarse=True)
    if leaves: leaf_points(leaves)
    finish_file(NAME)
