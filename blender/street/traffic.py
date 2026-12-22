"""What passes by or sits about on top of the baked street: the Alto and the dog. Writes web/public/street/traffic.glb.
Run: blender -b --factory-startup -P traffic.py            (bake and write)
     blender -b --factory-startup -P traffic.py -- out.png (just look: side, rear and front views)
The vehicles are lit once by a plain soft sky, and the web side tints them for each scene. The dog keeps its plain
colours and is lit on the web like the people beside it. `-- dog out.png` looks at the dog instead."""
import bpy, os, sys, math, json, struct, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import *; import mats as m, street, people
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../web/public/street/traffic.glb'))

def curve(pts):
    """Smooth line through (x, value) points."""
    xs, ys = np.array(pts, float).T; d = np.gradient(ys, xs)
    def f(x):
        x = min(xs[-1], max(xs[0], x)); i = min(len(xs) - 2, int(np.searchsorted(xs, x, 'right')) - 1); h = xs[i + 1] - xs[i]; t = (x - xs[i]) / h
        return float((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h * d[i] + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h * d[i + 1])
    return f
sgnpow = lambda v, p: math.copysign(abs(v) ** p, v)

def alto():
    """Small hatchback heading +x, standing at the origin, 3.4 m long. The flag is added on the web side."""
    S = 'alto'; BLUE = (.13, .45, .70); P = m.gloss(BLUE, .3); K = m.gloss((.018, .018, .02), .6); C = m.gloss((.5, .5, .5), .25, .9); G = m.glass(); TR = m.gloss((.01, .011, .012), .5)
    top = curve([(-1.70, .98), (-1.64, 1.06), (-1.46, 1.38), (-1.34, 1.445), (-.7, 1.475), (0, 1.46), (.24, 1.41), (.84, 1.0), (1.2, .93), (1.52, .83), (1.70, .66)])
    wide = curve([(-1.70, .67), (-1.5, .725), (-.8, .745), (.6, .745), (1.3, .72), (1.55, .68), (1.70, .58)])
    lean = lambda z: 1 - .035 * ((z - .62) / .4) ** 2 if z < .92 else .98 - .2 * ((z - .92) / .54) ** 1.15
    def skin(x, a, s=1.):
        """Body point at length x, angle a round the section; s shrinks the section to close the ends."""
        t = top(x); b = .235 + .05 * max(0, abs(x) - 1.3) / .4; h = (t - b) / 2; z = b + h + h * sgnpow(math.sin(a), .3) * s
        return (x, wide(x) * lean(z) * sgnpow(math.cos(a), .3) * s, z)
    N1, N2 = 84, 72
    def shell(u, v):
        i = u * N1; a = 2 * math.pi * v
        if i < 5: s = [.02, .4, .75, .93, .985][int(i)]; p = skin(-1.70, a, s); return (p[0] - .035 * (1 - s ** 6), p[1], p[2])
        if i > N1 - 5: s = [.02, .4, .75, .93, .985][int(round(N1 - i))]; p = skin(1.70, a, s); return (p[0] + .05 * (1 - s ** 4), p[1], p[2])
        return skin(-1.70 + 3.4 * (i - 5) / (N1 - 10), a)
    grid(S, P, shell, N1, N2)
    side = lambda x, z: wide(x) * lean(z)
    def pane(mat, q, s, off=.006, n=12, k=.2):
        """Rounded patch on the side of the body. q: four (x, z) corners, from lower rear, the way round."""
        def f(u, v):
            a, b = 2 * u - 1, 2 * v - 1; a, b = a * math.sqrt(1 - k * b * b), b * math.sqrt(1 - k * a * a); u, v = (a + 1) / 2, (b + 1) / 2
            x, z = ((1 - u) * (1 - v) * q[0][j] + u * (1 - v) * q[1][j] + u * v * q[2][j] + (1 - u) * v * q[3][j] for j in (0, 1)); return (x, s * (side(x, z) + off), z)
        o = grid(S, mat, f, n, n)
        if (o.data.polygons[0].normal.y > 0) != (s > 0): o.data.flip_normals()
    def cross(mat, q, off, back, n=16):
        """Rounded patch across the car, on its sloping back or windscreen. q: (z low, half width low, z high, half width high)."""
        xs = np.linspace(-1.70, -1.30, 200) if back else np.linspace(1.0, .1, 200); zs = np.array([top(x) for x in xs])
        def f(u, v):
            a, b = 2 * u - 1, 2 * v - 1; a, b = a * math.sqrt(1 - .2 * b * b), b * math.sqrt(1 - .2 * a * a); z = q[0] + (q[2] - q[0]) * (b + 1) / 2; w = q[1] + (q[3] - q[1]) * (b + 1) / 2
            return (float(np.interp(z, zs, xs)) + (-off if back else off) , a * w, z + off * .7)
        o = grid(S, mat, f, n, n)
        if (o.data.polygons[0].normal.x < 0) != back: o.data.flip_normals()
    # Glass, each pane with a black rubber edge
    for s in (-1, 1):
        for q in ([(-1.12, .97), (-.3, .95), (-.3, 1.375), (-.98, 1.365)], [(-.2, .95), (.64, .95), (.24, 1.345), (-.2, 1.375)]):
            cx, cz = (sum(p[j] for p in q) / 4 for j in (0, 1)); pane(K, [(cx + (x - cx) * 1.05 + .0, cz + (z - cz) * 1.09) for x, z in q], s, .005); pane(G, q, s, .009)
        # Doors, handles, a rubbing strip, sill, arches and wheels
        for x in (-1.0, -.25, .72): pane(TR, [(x - .005, .33), (x + .005, .33), (x + .005, .93), (x - .005, .93)], s, .003, 6, 0)
        for x in (-.86, -.1): box(S, K, (x, s * (side(x, .85) + .012), .85), (.15, .025, .032), .01)
        pane(K, [(-1.3, .57), (1.25, .57), (1.25, .6), (-1.3, .6)], s, .012, 14, .02); pane(K, [(-.82, .25), (.82, .25), (.82, .31), (-.82, .31)], s, .006, 10, .02)
        for x in (-1.08, 1.13):
            y = s * (side(x, .5) + .004); cyl(S, K, (x, y - s * .3, .27), (x, y, .27), .275, n=36); y += s * .012
            torus(S, m.gloss((.022, .021, .02), .9), (x, y - s * .06, .255), .19, .06, n=36, k=12); cyl(S, m.gloss((.55, .56, .57), .4), (x, y - s * .12, .255), (x, y - s * .012, .255), .155, n=28); cyl(S, K, (x, y - s * .05, .255), (x, y - s * .0, .255), .045, n=16)
            for k in range(8): a = k * math.pi / 4; cyl(S, K, (x + .098 * math.cos(a), y - s * .06, .255 + .098 * math.sin(a)), (x + .098 * math.cos(a), y - s * .008, .255 + .098 * math.sin(a)), .021, n=8)
        # Wing mirrors: the flag's pole is tied to one
        box(S, K, (.56, s * (side(.56, .98) + .03), .985), (.05, .08, .04), .01); box(S, K, (.54, s * (side(.56, .98) + .11), 1.03), (.09, .17, .125), .03, seg=3)
        # Tall lamps at the back, clear above and red below, and the headlamps
        for z, h, c in ((.725, .22, (.36, .008, .01)), (.905, .135, (.7, .42, .42))): box(S, m.gloss(c, .12), (-1.695, s * .575, z), (.1, .175, h), .025, (0, 0, s * .1), seg=3)
        box(S, m.gloss((.8, .82, .82), .1), (1.665, s * .46, .665), (.12, .27, .14), .04, (0, -.2, -s * .22), seg=3); box(S, m.gloss((.75, .3, .04), .2), (1.625, s * .625, .66), (.12, .06, .12), .02, (0, -.2, -s * .4))
    cross(K, (1.02, .60, 1.40, .535), .006, True); cross(G, (1.045, .575, 1.375, .51), .012, True); cross(K, (1.0, .64, 1.40, .52), .004, False); cross(G, (1.025, .61, 1.375, .49), .01, False)
    # Seat backs and the driving mirror, faint behind the rear glass
    dim = m.gloss((.05, .05, .052), .9)
    for y in (-.27, .27): ball(S, dim, (-1.535, y, 1.14), .13, (.22, 1, .75), n=16)
    box(S, dim, (-1.475, 0, 1.32), (.02, .16, .035), .01)
    # Bumpers, grille, number plate, tailgate lock, wiper, exhaust
    for x, d in ((-1.72, -1), (1.7, 1)): box(S, K, (x, 0, .42), (.17, 1.36, .2), .06, seg=4)
    for s in (-1, 1): box(S, K, (-1.52, s * .705, .42), (.4, .05, .18), .02); box(S, K, (1.5, s * .69, .42), (.42, .05, .18), .02)
    box(S, K, (1.735, 0, .665), (.03, .56, .075), .01); box(S, m.gloss((.7, .7, .66), .5), (-1.813, 0, .43), (.012, .44, .1), .004); box(S, m.gloss((.7, .7, .66), .5), (1.79, 0, .42), (.012, .44, .1), .004)
    cyl(S, K, (-1.735, 0, .82), (-1.755, 0, .82), .02, n=16); tube(S, K, [(-1.665, .02, 1.035), (-1.66, .28, 1.09)], .009, 6); cyl(S, C, (-1.62, -.42, .24), (-1.84, -.42, .235), .024, n=12)
    tube(S, K, [(.3, .5, 1.36), (-.35, .52, 1.95)], .006, 5)   # radio aerial

# The dog's joints, as it stands facing +x: name, the joint it hangs from, and where it is (x, y, z up)
BONES = [('body', None, (0, 0, .40)), ('neck', 'body', (.25, 0, .49)), ('head', 'neck', (.375, 0, .655)), ('eyes', 'head', (.44, 0, .69)), ('tail', 'body', (-.285, 0, .485)), ('tip', 'tail', (-.42, 0, .59))]
for tag, s in (('L', 1), ('R', -1)):
    BONES += [('foreUp' + tag, 'body', (.20, s * .065, .38)), ('foreLow' + tag, 'foreUp' + tag, (.17, s * .07, .24)), ('forePaw' + tag, 'foreLow' + tag, (.19, s * .07, .10)),
              ('hindUp' + tag, 'body', (-.21, s * .065, .42)), ('hindLow' + tag, 'hindUp' + tag, (-.15, s * .08, .26)), ('hindPaw' + tag, 'hindLow' + tag, (-.27, s * .075, .14))]
AT = {n: V(p) for n, _, p in BONES}
def dog():
    """Tan street dog. Returns the object, its colours, and which joints each point follows."""
    people.S = 'dog'; toe = {'fore': (.225, .028), 'hind': (-.23, .028)}; parts = [('b', (.17, 0, .42), .105, (1.15, .88, 1.12)), ('l', [(.12, 0, .42), (-.02, 0, .435), (-.2, 0, .445)], [.1, .082, .088]), ('b', (-.2, 0, .44), .092, (1.1, .95, 1)),
        ('l', [(.2, 0, .46), (.30, 0, .56), (.375, 0, .65)], [.09, .066, .056]), ('b', (.392, 0, .675), .068, (1.05, .95, .95)), ('l', [(.43, 0, .66), (.50, 0, .648), (.54, 0, .642)], [.045, .034, .026]),
        ('l', [(-.27, 0, .475), (-.36, 0, .53), (-.42, 0, .59), (-.445, 0, .67), (-.41, 0, .735), (-.355, 0, .745)], [.03, .024, .023, .022, .02, .012])]
    for t, s in (('L', 1), ('R', -1)):
        for k, r in (('fore', (.052, .033, .023, .022)), ('hind', (.074, .046, .022, .022))):
            p = [AT[k + j + t] for j in ('Up', 'Low', 'Paw')]; x, z = toe[k]; parts += [('l', [tuple(q) for q in p] + [(x, p[2].y, z)], r), ('b', (x + .018, p[2].y, .027), .028, (1.35, .95, .85))]
        # Ears, upright with the tips falling forward
        parts += [('l', [(.372, s * .038, .715), (.362, s * .056, .765), (.372, s * .064, .80)], [.026, .02, .009])]
    skin = people.blob(None, parts, .0085, 3, 2.2); n0 = len(skin.data.vertices)
    ball('dog', None, (.562, 0, .653), .0155, (.85, 1.15, .85)); [ball('dog', None, (.443, s * .038, .69), .0125) for s in (-1, 1)]
    bpy.ops.object.select_all(action='DESELECT')
    for o in group['dog']: o.select_set(True)
    bpy.context.view_layer.objects.active = skin; bpy.ops.object.join(); o = bpy.context.object; co = np.array([v.co[:] for v in o.data.vertices]); n = len(co); x, y, z = co.T; rng = np.random.default_rng(4)
    step = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))[:, None]; mix = lambda a, b, t: a * (1 - t) + np.array(b) * t
    nz = np.array([v.normal.z for v in o.data.vertices]); c = np.tile(np.array([.70, .47, .27]), (n, 1)); wob = .012 * np.sin(x * 61 + y * 47) + .01 * np.sin(z * 83 - x * 29)
    c = mix(c, (.50, .31, .17), step(.2, .95, nz) * step(.36, .5, z) * (step(.36, .3, x))); c = mix(c, (.88, .77, .62), step(.35, .9, -nz) * step(.2, .32, z)); c = mix(c, (.90, .82, .70), step(.24, .3, x + wob) * step(.55, .47, z + wob) * step(.3, .4, z))
    c = mix(c, (.90, .83, .72), step(.12, .075, z + wob)); c = mix(c, (.20, .14, .11), step(.475, .53, x + wob * .5)); c = mix(c, (.36, .23, .15), step(.745, .8, z) * step(.3, .33, x)); c = mix(c, (.90, .82, .70), step(.70, .74, z) * step(-.33, -.36, x))
    c *= 1 + rng.normal(0, .035, n)[:, None]; c[n0:] = (.035, .028, .028); col = np.column_stack([np.clip(np.round(c * 255), 0, 255), np.full(n, 255)]).astype(np.uint8)
    # Each point follows its nearest joints, blended where they meet
    names = [b[0] for b in BONES]; ends = {'body': [(.2, 0, .43), (-.22, 0, .44)], 'neck': [AT['neck'], AT['head']], 'head': [AT['head'], V((.54, 0, .642))], 'tail': [AT['tail'], AT['tip']], 'tip': [AT['tip'], V((-.445, 0, .67)), V((-.36, 0, .745))]}; girth = {'body': .1, 'neck': .06, 'head': .055, 'tail': .024, 'tip': .02}
    for t in 'LR':
        for k, r in (('fore', (.05, .032, .024)), ('hind', (.07, .044, .024))): u, l, p = (AT[k + j + t] for j in ('Up', 'Low', 'Paw')); ends |= {k + 'Up' + t: [u, l], k + 'Low' + t: [l, p], k + 'Paw' + t: [p, V((toe[k][0] + .03, p.y, .027))]}; girth |= dict(zip((k + 'Up' + t, k + 'Low' + t, k + 'Paw' + t), r))
    D = np.full((n, len(names)), 9.)
    for k, pts in ends.items():
        for a, b in zip(pts, pts[1:]):
            a, b = np.array(a), np.array(b); d = b - a; t = np.clip((co - a) @ d / (d @ d), 0, 1); D[:, names.index(k)] = np.minimum(D[:, names.index(k)], np.linalg.norm(co - a - t[:, None] * d, axis=1) / girth[k])
    for t, s in (('L', 1), ('R', -1)):   # a leg never pulls on the other side
        for j, k in enumerate(names):
            if k[-1] == t and k[:4] in ('fore', 'hind'): D[:, j] += 9 * (y * s < -.005)
    W = np.exp(-(D - D.min(1, keepdims=True)) * 5.5); W[D > D.min(1, keepdims=True) + .8] = 0; W[n0:] = 0; W[n0:, names.index('head')] = 1; eye = np.arange(n) >= n0; eye &= x < .5; W[eye] = 0; W[eye, names.index('eyes')] = 1
    J = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, J, 1); w /= w.sum(1, keepdims=True); w = np.round(w * 255); w[:, 0] += 255 - w.sum(1); return o, col, J.astype(np.uint8), w.astype(np.uint8)

def ground(): box('floor', m.concrete(.12), (0, 0, -.05), (30, 30, .1))
def light():
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.62, .72, .9, 1); b.inputs[1].default_value = .62
    for y in (-5, 5): street.area((0, y, 4.5), (6, 2), 330, (1, .9, .76), (math.radians(48 if y < 0 else -48), 0, 0))
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True); m._cache.clear(); group.clear(); ground(); light()
    sc = bpy.context.scene; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .6; return sc

THINGS = {'alto': alto}
def look_dog(out):
    sc = setup(); o, col, _, _ = dog(); at = o.data.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', (np.where(col / 255. > .04, (col / 255. + .055) / 1.055, .04) ** 2.4).astype(np.float32).ravel()); o.data.shade_smooth()
    n = m.N('coat'); a = n.new('ShaderNodeVertexColor', layer_name='c'); o.data.materials.clear(); o.data.materials.append(n.done(a.outputs[0], .9)); street.camera(); street.cycles(24); cam = sc.camera; cam.data.angle = math.radians(22); sc.render.resolution_x, sc.render.resolution_y = 760, 620
    for name, p in {'side': (.1, -2.6, .75), 'front': (2.1, -1.6, .8)}.items():
        cam.location = p; cam.rotation_euler = (V((.05, 0, .4)) - V(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = out.replace('.png', f'_{name}.png'); bpy.ops.render.render(write_still=True)
def look(out):
    sc = setup(); alto(); street.camera(); street.cycles(24); cam = sc.camera; cam.data.angle = math.radians(24); sc.render.resolution_x, sc.render.resolution_y = 900, 560
    for name, p in {'side': (0, -10.5, 1.9), 'rear': (-9.5, -1.6, 1.5), 'front': (7.2, -7.0, 2.2)}.items():
        cam.location = p; cam.rotation_euler = (V((0, 0, .75)) - V(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = out.replace('.png', f'_{name}.png'); bpy.ops.render.render(write_still=True)

blob = bytearray(); GL = dict(asset=dict(version='2.0'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], buffers=[{}])
def acc(a, kind, ct, target, norm=False, **kw):
    while len(blob) % 4: blob.append(0)
    GL['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=target, **({'byteStride': a.strides[0]} if target == 34962 else {}))); blob.extend(a.tobytes())
    GL['accessors'].append(dict(bufferView=len(GL['bufferViews']) - 1, componentType=ct, count=len(a), type=kind, normalized=norm, **kw)); return len(GL['accessors']) - 1
def bake(o, sc):
    """Light into the vertices, as 8-bit sRGB, the way bake.py does the scooter."""
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; me = o.data
    at = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = at; sc.render.bake.target = 'VERTEX_COLORS'; sc.render.bake.view_from = 'ACTIVE_CAMERA'; bpy.ops.object.bake(type='COMBINED')
    n = len(me.vertices); c = np.empty(n * 4, np.float32); at.data.foreach_get('color', c); k = math.ceil(math.sqrt(n)); buf = np.ones(k * k * 4, np.float32); buf[:n * 4] = c
    im = bpy.data.images.new('vc', k, k, float_buffer=True); im.pixels.foreach_set(buf); s = sc.render.image_settings; s.file_format = 'PNG'; s.color_mode = 'RGBA'; tmp = bpy.app.tempdir + 'vc.png'; im.save_render(tmp, scene=sc)
    im = bpy.data.images.load(tmp); im.colorspace_settings.name = 'Non-Color'; d = np.empty(k * k * 4, np.float32); im.pixels.foreach_get(d); d = np.round(d[:n * 4].reshape(-1, 4) * 255).astype(np.uint8); d[:, 3] = 255; return d
def write(name, o, col, joints=None, weights=None):
    me = o.data; me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t)
    p = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', p); p = p.reshape(-1, 3)[:, [0, 2, 1]] * (1, 1, -1); lo, hi = p.min(0), p.max(0); half = float((hi - lo).max() / 2); mid = (lo + hi) / 2
    q = np.zeros((len(p), 4), np.int16); q[:, :3] = np.round((p - mid) / half * 32767); big = len(p) > 65535
    at = dict(POSITION=acc(q, 'VEC3', 5122, 34962, True, min=q[:, :3].min(0).tolist(), max=q[:, :3].max(0).tolist()), COLOR_0=acc(col, 'VEC4', 5121, 34962, True)); ind = acc(t.astype(np.uint32 if big else np.uint16), 'SCALAR', 5125 if big else 5123, 34963)
    extra = {}
    if joints is not None:
        at |= dict(JOINTS_0=acc(joints, 'VEC4', 5121, 34962), WEIGHTS_0=acc(weights, 'VEC4', 5121, 34962, True)); k = [b[0] for b in BONES]; extra = dict(extras=dict(bones=[dict(name=n, parent=k.index(p) if p else -1, at=[q[0], q[2], -q[1]]) for n, p, q in BONES]))
    GL['meshes'].append(dict(name=name, primitives=[dict(attributes=at, indices=ind)])); GL['nodes'].append(dict(name=name, mesh=len(GL['meshes']) - 1, translation=[float(x) for x in mid], scale=[half] * 3, **extra)); GL['scenes'][0]['nodes'].append(len(GL['nodes']) - 1); print('TRAFFIC', name, len(t) // 3, 'triangles', len(p), 'vertices', flush=True)

if __name__ == '__main__':
    if '--' in sys.argv and 'dog' in sys.argv: look_dog(sys.argv[-1])
    elif '--' in sys.argv: look(sys.argv[sys.argv.index('--') + 1])
    else:
        for name, build in THINGS.items():
            sc = setup(); build(); street.camera(); sc.camera.location = (0, -12, 2.5); street.cycles(128); parts = group[name]
            bpy.ops.object.select_all(action='DESELECT')
            for o in parts: o.select_set(True)
            bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); o = bpy.context.object; write(name, o, bake(o, sc))
        setup(); write('dog', *dog())
        while len(blob) % 4: blob.append(0)
        GL['buffers'][0]['byteLength'] = len(blob); j = json.dumps(GL, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
        open(OUT, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob); print('TRAFFIC wrote', os.path.getsize(OUT) // 1024, 'KB')
