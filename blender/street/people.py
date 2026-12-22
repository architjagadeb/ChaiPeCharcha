"""The people of the street: a driver asleep in the auto, a shopkeeper with two customers, a vegetable seller. No likeness of anyone real.
Close-ups: blender -b --factory-startup -P people.py -- outdir"""
import bpy, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import *; import mats as m; from mats import N, cached, dark
S = 'people'

@cached
def skin(c):
    n = N('skin'); n.b.inputs['Subsurface Weight'].default_value = .08; n.b.inputs['Subsurface Radius'].default_value = (.02, .008, .004)
    n.bump(n.noise(45), .08, .002); return n.done(n.mix(n.noise(6), c, dark(c, .72)), .52)
@cached
def hair(c=(.012, .009, .007)): n = N('hair'); n.bump(n.noise(22, (6, 6, .6)), .5, .006); n.b.inputs['Specular IOR Level'].default_value = .04; return n.done(n.mix(n.noise(12), c, dark(c, .5)), .7)
@cached
def check(a, b, k):
    """Woven checks, along the strip's own UVs."""
    n = N('check'); uv = n.new('ShaderNodeUVMap', uv_map='src'); sp = n.new('ShaderNodeSeparateXYZ'); n.t.links.new(uv.outputs[0], sp.inputs[0])
    st = lambda i, f: n.math('GREATER_THAN', n.math('SINE', n.math('MULTIPLY', sp.outputs[i], f), 0), .15)
    w = n.math('MULTIPLY', n.math('ADD', st(0, k[0]), st(1, k[1])), .5); n.bump(n.noise(60), .3, .003); return n.done(n.mix(w, a, b), .95)

# --- Joints. The web scene (StreetPeople.tsx) moves these; every vertex says which ones it follows.
RIG = []   # one per person: name, place, yaw and joint positions in the person's own frame
def count(): return len(group.setdefault(S, []))
def mark(start, tag):
    for o in group[S][start:]: o['tag'] = tag
def smooth(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def rig(name, M, start, neck, arms, hip=.95):
    """Joint numbers: 0 is the street, then for each person torso, head, right upper arm and forearm, left upper arm and forearm."""
    base = 1 + 6 * len(RIG); inv = M.inverted(); arms = [[V(p) for p in a] for a in arms]
    RIG.append(dict(name=name, at=list(M.translation), yaw=M.to_euler().z, hip=[0, 0, hip], neck=list(neck), arms=[[list(p) for p in a] for a in arms]))
    def near(p, a, b): d = b - a; t = min(1, max(0, (p - a).dot(d) / d.length_squared)); return (p - a - d * t).length, t
    def follow(p, tag):
        if name == 'driver':   # lying down: his front rises, and his arms ride on it
            if tag == 'head': return [(base + 1, 1)]
            w = smooth(1.04, 1.2, p.z) * smooth(.0, .16, p.x) * smooth(.56, .4, p.x) if p.x > 0 else 0; return [(base, w), (0, 1 - w)]
        body = smooth(hip - .1, hip + .25, p.z)
        if tag == 'head': h = smooth(neck[2] - .3, neck[2] - .02, p.z); return [(base + 1, h), (base, (1 - h) * body), (0, (1 - h) * (1 - body))]
        if tag == 'held': return [(base + 3, 1)]
        if tag != 'cloth':
            for k, (a, e, w) in enumerate(arms):
                tip = w + (w - e).normalized() * .22; du, t = near(p, a, e); df, u = near(p, e, w); dh, _ = near(p, w, tip)
                if min(du - .078, df - .066, dh - .085) > 0: continue
                along = min(df, dh) < du; far = (p - e).length * (1 if along else -1); f = smooth(-.05, .05, far); up = 1 if along and t > .6 else smooth(.1, .6, t)
                return [(base + 3 + 2 * k, up * f), (base + 2 + 2 * k, up * (1 - f)), (base, (1 - up) * body), (0, (1 - up) * (1 - body))]
        return [(base, body), (0, 1 - body)]
    for o in group[S][start:]:
        me = o.data; J, W = (me.attributes.new(q, 'FLOAT_COLOR', 'POINT') for q in ('joints', 'weights')); tag = o.get('tag')
        for i, v in enumerate(me.vertices):
            f = follow(inv @ v.co, tag); f += [(0, 0)] * (4 - len(f)); J.data[i].color = [q[0] for q in f]; W.data[i].color = [q[1] for q in f]

def blob(mat, parts, vox=.014, soft=5, keep=.45, M=None, fold=0.):
    """One smooth skin over balls ('b', centre, radius, scale) and limbs ('l', points, radii)."""
    bm = bmesh.new()
    def ell(c, r, s=(1, 1, 1)): bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*s, 1)))
    for p in parts:
        if p[0] == 'b': ell(*p[1:])
        else:
            for a, b, r, q in zip(p[1], p[1][1:], p[2], p[2][1:]):
                a, b = V(a), V(b); k = max(2, int((b - a).length / (min(r, q) * .16)))
                for i in range(k + 1): t = i / k; bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r + (q - r) * t, matrix=Matrix.Translation(a.lerp(b, t)))
    me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('b', me); bpy.context.scene.collection.objects.link(o)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox; q = o.modifiers.new('s', 'SMOOTH'); q.iterations = soft; q.factor = .5
    if fold: t = bpy.data.textures.new('f', 'CLOUDS'); t.noise_scale = .11; t.noise_depth = 2; d = o.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = fold; d.texture_coords = 'LOCAL'
    d = o.modifiers.new('c', 'DECIMATE'); d.ratio = keep * .24; out = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); out.materials.clear(); return add(out, mat, S, M, True)
def strip(mat, pts, w, M=None, side=(1, 0, 0), wave=.006, k=6):
    """A band of cloth along pts, w wide across `side` (one for all points, or one each)."""
    P = [V(p) for p in pts]; n = (len(P) - 1) * 5
    def at(L, t): t = min(t * (len(L) - 1), len(L) - 1.0001); i = int(t); f = t - i; f = f * f * (3 - 2 * f) * .35 + f * .65; return L[i].lerp(L[i + 1], f)
    Q = [V(side)] * len(P) if not hasattr(side[0], '__len__') else [V(s) for s in side]
    o = grid(S, mat, lambda u, v: at(P, u) + at(Q, u).normalized() * w * (v - .5) + V((0, wave * math.sin(v * 17 + u * 5), 0)), n * 3 // 5, k, M, thick=.005)
    o['tag'] = 'cloth'; return o
def uvs(o, f):
    l = o.data.uv_layers['src'].uv
    for p in o.data.polygons:
        for i in p.loop_indices: l[i].vector = f(o.data.vertices[o.data.loops[i].vertex_index].co)

def head(M, tone, k=1.1, shut=False, stache=(.012, .009, .007), top='hair', glasses=False, jowl=0., brow=(.012, .009, .007), col=(.012, .009, .007), front=True):
    """Head centred on the origin, looking along -y."""
    M = M @ Matrix.Scale(k, 4); K = skin(tone); j = jowl; n0 = count()
    blob(K, [('b', (0, .012, .02), .1, (.88, 1.02, 1.05)), ('b', (0, -.03, -.045), .075, (.88 + j, .92 + j * .4, .95)), ('b', (0, -.06, -.092), .034, (1.2 + j, .9, .75)), ('b', (0, -.1, -.012), .017, (.95, 1, 1.9)), ('b', (0, -.113, -.034), .0165, (1.25, 1, .85)), ('b', (0, -.088, .032), .03, (2, .5, .5))]
         + [('b', (s * .045, -.066, -.03), .034, (1 + j, .8, .9)) for s in (-1, 1)] + [('b', (s * .09, .012, -.012), .025, (.45, .8, 1.25)) for s in (-1, 1)] + ([('b', (0, -.03, -.105), .055, (1.25, .9, .7))] if j else []), .0062, 4, .5, M)
    if front:
        for s in (-1, 1):
            e = (s * .036, -.083, .008)
            if shut: tube(S, m.gloss((.02, .012, .01), .6), [(e[0] + d, -.0985 + abs(d) * .3, .002 - .005 * (1 - (d / .018) ** 2)) for d in (-.018, -.009, 0, .009, .018)], .0022, 5, M); ball(S, K, e, .0165, (1.1, .8, .75), M, 12)
            else:
                ball(S, m.gloss((.72, .7, .66), .2), e, .0155, (1.15, .85, .7), M, 14); ball(S, m.gloss((.02, .01, .006), .1), (e[0], -.0945, .006), .0072, (1, .5, 1), M, 10); tube(S, K, [(e[0] + d, -.0965 + abs(d) * .35, .0155 - 14 * d * d) for d in (-.018, -.008, 0, .008, .018)], .004, 5, M)
            tube(S, hair(brow), [(s * .016, -.103, .031), (s * .036, -.1, .039), (s * .06, -.084, .031)], .0052, 6, M)
            if stache: blob(hair(stache), [('l', [(s * .003, -.112, -.053), (s * .024, -.107, -.057), (s * .044, -.092, -.066)], [.0085, .0085, .004])], .0045, 2, .6, M)
        tube(S, m.gloss(tuple(a * b for a, b in zip(tone, (.75, .5, .45))), .5), [(-.022, -.097, -.071), (0, -.105, -.073), (.022, -.097, -.071)], .0055, 6, M)
        if glasses:
            for s in (-1, 1): torus(S, m.gloss((.02, .015, .01), .3), (s * .036, -.108, .006), .023, .0025, M=M, n=20, k=5); tube(S, m.gloss((.02, .015, .01), .3), [(s * .059, -.105, .008), (s * .088, -.01, .012)], .002, 4, M)
            tube(S, m.gloss((.02, .015, .01), .3), [(-.013, -.109, .008), (0, -.114, .011), (.013, -.109, .008)], .002, 4, M)
    H = hair(col)
    if top == 'hair': blob(H, [('b', (0, .03, .045), .101, (.94, .98, .98)), ('b', (.012, -.05, .085), .04, (1.7, 1, .8)), ('b', (0, .062, -.01), .078, (1.06, .65, 1))] + [('b', (s * .08, .0, .03), .02, (.6, 1, 1.5)) for s in (-1, 1)], .007, 2, .5, M)
    if top == 'bald':
        for s in (-1, 1): blob(H, [('l', [(s * .087, -.02, .022), (s * .092, .04, .012), (s * .07, .088, 0), (0, .108, -.008)], [.012, .024, .026, .026])], .007, 2, .5, M)
    mark(n0, 'head')
def hand(K, at, to, M, k=1.):
    """A relaxed hand at `at`, fingers toward `to`."""
    a, d = V(at), (V(to) - V(at)).normalized(); x = d.cross(V((0, 0, 1))); x = x.normalized() if x.length > .1 else V((1, 0, 0))
    blob(K, [('l', [a, a + d * .055 * k], [.03 * k, .034 * k])] + [('l', [a + d * .06 * k + x * o * .017 * k, a + d * .105 * k + x * o * .02 * k + V((0, 0, -.004)), a + d * (.138 - .008 * abs(o)) * k + x * o * .019 * k + V((0, 0, -.022))], [.011 * k, .0105 * k, .008 * k]) for o in (-1.5, -.5, .5, 1.5)]
         + [('l', [a + d * .02 * k + x * .03 * k, a + d * .075 * k + x * .052 * k], [.013 * k, .009 * k])], .0065, 2, .55, M)
def place(x, y, z, yaw): return Matrix.Translation((x, y, z)) @ Euler((0, 0, math.radians(yaw))).to_matrix().to_4x4()
def turn(p, rx=0, ry=0, rz=0): return Matrix.Translation(p) @ Euler([math.radians(a) for a in (rx, ry, rz)]).to_matrix().to_4x4()
def skirt(mat, c, rings, M, pleat=.012, n=9, thick=.006):
    """Cloth tube through rings (z, half width, half depth, y shift), pleats growing downward."""
    def f(u, v):
        t = v * (len(rings) - 1); i = min(int(t), len(rings) - 2); t -= i; a, b = rings[i], rings[i + 1]; z, w, d, y = (p + (q - p) * t for p, q in zip(a, b)); g = u * 6.28318
        k = 1 + pleat * v * (math.sin(g * n + 1.3 * v) + .6 * math.sin(g * (n * 2 + 1) + 2)) / max(w, .1); return (c[0] + w * k * math.cos(g), c[1] + y + d * k * math.sin(g), z)
    o = grid(S, mat, f, 60, 9, M, thick=thick); o['tag'] = 'cloth'; return o
def sandal(p, d, K, M, mat=(.05, .025, .012)):
    q = Matrix.Translation(p) @ V((0, -1, 0)).rotation_difference(V(d)).to_matrix().to_4x4(); box(S, m.gloss(mat, .7), (0, -.05, -.004), (.09, .25, .022), .01, M=M @ q)
    blob(K, [('l', [(0, .035, .035), (0, -.06, .032), (0, -.14, .022)], [.034, .037, .026])], .009, 2, .5, M @ q); tube(S, m.gloss(mat, .7), [(-.042, -.04, .01), (-.03, -.07, .062), (.03, -.07, .062), (.042, -.04, .01)], .009, 6, M @ q)

def seller(M):
    """Young vegetable seller leaning over his cart, a gamcha round his neck."""
    n0 = count(); T = (.3, .155, .085); K = skin(T); C = m.cloth((.62, .44, .16)); W = m.cloth((.56, .54, .48))
    blob(W, [('l', [(s * .1, .02, .86), (s * .115, -.02 - .04 * s, .47), (s * .115, .02 - .05 * s, .11)], [.1, .078, .062]) for s in (-1, 1)], .014, 4, .4, M, .02)
    for s in (-1, 1): sandal((s * .115, .02 - .05 * s, .02), (s * .15, -1, 0), K, M)
    blob(C, [('b', (0, 0, .92), .165, (1, .8, .9)), ('l', [(0, -.01, .95), (0, -.07, 1.14), (0, -.14, 1.29)], [.15, .15, .15]), ('l', [(-.155, -.17, 1.375), (0, -.165, 1.4), (.155, -.17, 1.375)], [.066, .075, .066]),
             ('l', [(-.185, -.18, 1.36), (-.27, -.3, 1.17), (-.2, -.47, 1.07)], [.066, .057, .047]), ('l', [(.185, -.18, 1.36), (.27, -.33, 1.16), (.16, -.53, 1.06)], [.066, .057, .047])], .013, 4, .5, M, .028)
    skirt(C, (0, 0), [(1.0, .165, .135, -.015), (.85, .185, .155, 0), (.68, .205, .18, .012), (.52, .235, .2, .015)], M, .016, 6)
    hand(K, (-.2, -.47, 1.065), (-.13, -.62, 1.0), M); hand(K, (.16, -.53, 1.055), (.08, -.67, 1.0), M)
    blob(K, [('l', [(0, -.18, 1.4), (0, -.215, 1.5)], [.054, .05])], .009, 2, .5, M); head(M @ turn((0, -.245, 1.585), 9, 0, -14), T, 1.12)
    G = check((.62, .035, .025), (.62, .56, .48), (330, 330)); Y = 0
    pts = [(-.105, -.375, .98), (-.115, -.345, 1.12), (-.12, -.31, 1.28), (-.105, -.25, 1.44), (-.06, -.13, 1.5), (0, -.09, 1.505), (.06, -.13, 1.5), (.105, -.25, 1.44), (.115, -.325, 1.28), (.105, -.37, 1.1), (.1, -.4, .93)]
    side = [(1, .1, 0)] * 3 + [(1, .5, .3), (.5, 1, .5), (0, 1, .35), (-.5, 1, .5), (-1, .5, -.3)] + [(-1, .1, 0)] * 3
    side = [tuple(-c for c in q) if q[0] < 0 else q for q in side]; side = side[:3] + [(.9, .3, .5), (.5, .6, .8), (0, .7, .8), (-.5, .6, .8), (-.9, .3, .5)] + [(-1, .1, 0)] * 3
    uvs(strip(G, pts, .13, M, side), lambda c: (c.x + c.y * .4, c.z))
    n1 = count(); ball(S, m.gloss((.5, .03, .015), .3), (-.145, -.6, .985), .04, (1, 1, .9), M, 14); mark(n1, 'held')   # a tomato in his right hand
    rig('seller', M, n0, (0, -.2, 1.47), [[(-.185, -.18, 1.36), (-.27, -.3, 1.17), (-.2, -.47, 1.065)], [(.185, -.18, 1.36), (.27, -.33, 1.16), (.16, -.53, 1.055)]])

def shopkeeper(M):
    """Old, stout and moustached, handing a packet over the counter."""
    n0 = count(); T = (.34, .18, .105); K = skin(T); C = m.cloth((.6, .59, .54)); GR = (.42, .41, .39)
    blob(m.cloth((.1, .1, .12)), [('l', [(s * .12, .03, .85), (s * .13, .02, .1)], [.13, .085]) for s in (-1, 1)], .016, 4, .4, M)
    blob(C, [('b', (0, -.05, 1.06), .235, (1.12, 1, .95)), ('b', (0, .0, .92), .21, (1.12, .92, .8)), ('b', (0, -.01, 1.25), .185, (1.15, .85, .9)), ('l', [(-.17, .01, 1.37), (0, .01, 1.39), (.17, .01, 1.37)], [.082, .09, .082]),
             ('l', [(-.215, .0, 1.35), (-.3, -.07, 1.17)], [.085, .078]), ('l', [(.215, 0, 1.35), (.33, -.04, 1.18)], [.085, .078])], .014, 4, .5, M, .022)
    for k in range(4): ball(S, m.gloss((.1, .08, .06), .4), (0, [-.19, -.25, -.293, -.285][k], [1.31, 1.21, 1.1, .99][k]), .009, M=M, n=8)
    blob(K, [('l', [(-.3, -.07, 1.17), (-.3, -.17, 1.09), (-.22, -.4, 1.25)], [.055, .05, .036])], .01, 3, .5, M); blob(K, [('l', [(.33, -.04, 1.18), (.38, -.12, 1.04), (.32, -.33, .985)], [.055, .05, .036])], .01, 3, .5, M)
    hand(K, (-.22, -.4, 1.25), (-.19, -.58, 1.28), M, 1.08); hand(K, (.32, -.33, .985), (.27, -.5, .97), M, 1.08); n1 = count(); box(S, m.gloss((.65, .08, .04), .25), (-.19, -.54, 1.35), (.15, .06, .2), .012, (.1, .1, .15), M); box(S, m.gloss((.7, .55, .1), .3), (-.19, -.572, 1.355), (.1, .006, .08), .002, (.1, .1, .15), M); mark(n1, 'held')
    blob(K, [('l', [(0, -.005, 1.4), (0, -.03, 1.5)], [.075, .07])], .009, 2, .5, M); head(M @ turn((0, -.045, 1.585), 4, 0, 0), T, 1.2, stache=GR, top='bald', glasses=True, jowl=.2, brow=GR, col=GR)
    blob(C, [('l', [(s * .02, -.13, 1.41), (s * .075, -.06, 1.46), (s * .06, .05, 1.47)], [.016, .02, .02]) for s in (-1, 1)], .009, 2, .5, M)
    rig('shopkeeper', M, n0, (0, -.03, 1.47), [[(-.215, 0, 1.35), (-.3, -.17, 1.09), (-.22, -.4, 1.25)], [(.215, 0, 1.35), (.38, -.12, 1.04), (.32, -.33, .985)]])

def woman(M, saree, border, blouse, tone, bun=True, bag=False, reach=False):
    """Seen from behind: saree with the pallu over the left shoulder, bun or plait."""
    n0 = count(); K = skin(tone); C = m.cloth(saree); B = m.cloth(border); G = m.gloss((.65, .42, .1), .25, .9)
    rings = [(1.06, .128, .108, .0), (1.0, .142, .122, .004), (.86, .195, .175, .015), (.7, .2, .18, .012), (.4, .195, .175, 0), (.03, .235, .215, 0)]
    skirt(C, (0, 0), rings, M, .02, 11); skirt(B, (0, 0), [(.115, .232, .211, 0), (.02, .242, .222, 0)], M, .02, 11)
    for s in (-1, 1): sandal((s * .09, -.06, .0), (s * .1, -1, 0), K, M)
    blob(K, [('b', (0, 0, 1.08), .118, (1.02, .84, 1.2)), ('l', [(0, 0, 1.36), (0, -.012, 1.47)], [.05, .046])], .011, 3, .5, M)
    blob(m.cloth(blouse), [('b', (0, -.005, 1.215), .135, (1.08, .84, 1.0)), ('b', (0, 0, 1.14), .122, (1.05, .85, .6)), ('l', [(-.135, .0, 1.325), (0, .008, 1.32), (.135, .0, 1.325)], [.056, .07, .056])] + [('l', [(s * .15, 0, 1.32), (s * .205, -.01, 1.2)], [.055, .05]) for s in (-1, 1)], .012, 3, .5, M, .012)
    down, out = [(.045, .04, .029), 0], 0
    L = [(.205, -.01, 1.2), (.24, -.0, 1.05), (.19, -.2, .97)] if bag else [(.205, -.01, 1.2), (.235, -.02, 1.04), (.13, -.23, 1.05)]; Rr = [(-.205, -.01, 1.2), (-.26, -.15, 1.08), (-.2, -.4, 1.16)] if reach else [(-.205, -.01, 1.2), (-.235, .0, .98), (-.22, -.06, .77)]
    for P in (L, Rr):
        blob(K, [('l', P, [.043, .037, .026])], .009, 3, .5, M); e, w = V(P[1]), V(P[2]); d = (w - e).normalized(); hand(K, w, w + d, M, .88)
        for k in range(5): q = w - d * (.02 + k * .012); torus(S, G if k % 2 else m.gloss((.5, .03, .05), .2), q, .033, .004, d, M, 16, 5)
    # Pallu: across the back from the right hip, up over the left shoulder and hanging behind
    strip(C, [(-.13, -.09, 1.02), (-.05, -.15, 1.13), (.05, -.15, 1.28), (.1, -.06, 1.41), (.1, .06, 1.4), (.085, .135, 1.27), (.07, .165, 1.1), (.07, .2, .92), (.075, .232, .72), (.08, .238, .52)], .25, M, [(.5, 0, .8), (.6, 0, .8), (.8, 0, .6), (1, .1, .15), (1, .1, .05)] + [(1, 0, .06)] * 5, .013, 10)
    strip(B, [(.08, .242, .54), (.083, .245, .44)], .26, M, (1, 0, .04), .013, 10); strip(B, [(-.018, .062, 1.395), (-.035, .14, 1.265), (-.05, .17, 1.1), (-.05, .205, .92), (-.045, .237, .72), (-.04, .243, .47)], .026, M, (1, 0, 0), .004, 2)
    n1 = count(); head(M @ turn((0, -.02, 1.565), 0, 0, 12 if bun else -10), tone, 1.05, stache=None, top=None); Q = M @ turn((0, -.02, 1.565), 0, 0, 12 if bun else -10) @ Matrix.Scale(1.05, 4); H = hair()
    blob(H, [('b', (0, .022, .04), .106, (.93, .98, .96)), ('b', (0, .055, -.015), .083, (1.05, .72, 1))], .007, 3, .5, Q)
    if bun:
        blob(H, [('b', (0, .135, -.005), .056, (1.1, .8, 1))], .007, 2, .5, Q)
        for k in range(22): a = k * .2856; ball(S, m.cloth((.72, .7, .6)), (.062 * math.cos(a), .125 + .008 * math.sin(k * 3), -.005 + .058 * math.sin(a)), .0125, M=Q, n=6)
    else:
        for k in range(15): t = k / 14; ball(S, H, ((-1) ** k * .011 - .03 * t, .112 + .06 * min(1, t * 2.2) + .012 * t, -.05 - t * .5), .031 - .012 * t, (1.05, .8, 1.15), Q, 10)
        ball(S, m.cloth((.6, .04, .04)), (-.03, .186, -.565), .02, M=Q, n=8)
    mark(n1, 'head')
    if bag:
        J = m.cloth((.5, .33, .12)); blob(J, [('b', (.215, -.24, .62), .13, (1.1, .6, 1.15)), ('b', (.215, -.24, .53), .12, (1.15, .7, .7))], .014, 3, .5, M, .02)
        for s in (-1, 1): tube(S, J, [(.215 + s * .07, -.24, .74), (.2 + s * .02, -.24, .93), (.2, -.24, .95)], .008, 6, M)
    rig('customer' if reach else 'friend', M, n0, (0, -.01, 1.45), [[(-.15, 0, 1.32), *Rr[1:]], [(.15, 0, 1.32), *L[1:]]])

def sleeper(M):
    """The auto's driver, stretched from the back seat to the handlebar, fast asleep. M is the auto's own frame."""
    n0 = count(); T = (.27, .14, .08); K = skin(T); C = m.cloth((.42, .47, .52)); P = m.cloth((.12, .12, .15))
    blob(C, [('l', [(.52, .06, 1.17), (.3, .03, 1.11), (.1, .0, 1.03)], [.125, .13, .125]), ('b', (.26, .02, 1.14), .12, (1.2, 1.1, .95)), ('l', [(.55, -.13, 1.2), (.56, .06, 1.2), (.55, .25, 1.19)], [.066, .08, .066]),
             ('l', [(.54, -.15, 1.19), (.38, -.27, 1.13)], [.064, .056]), ('l', [(.54, .26, 1.19), (.36, .31, 1.2)], [.064, .056])], .013, 4, .5, M, .026)
    blob(K, [('l', [(.38, -.27, 1.13), (.3, -.3, 1.11), (.22, -.1, 1.25)], [.047, .043, .031])], .009, 3, .5, M); hand(K, (.22, -.1, 1.25), (.19, .04, 1.245), M)
    blob(K, [('l', [(.36, .31, 1.2), (.28, .3, 1.2), (.3, .1, 1.27)], [.045, .042, .031])], .009, 3, .5, M); hand(K, (.3, .1, 1.27), (.31, -.03, 1.27), M)
    blob(P, [('b', (.03, -.01, 1.0), .135, (1.1, 1.15, .85)), ('l', [(.0, -.09, 1.0), (-.33, -.17, 1.17), (-.62, -.2, 1.115)], [.098, .074, .054]), ('l', [(.0, .08, 1.0), (-.34, .03, 1.13), (-.64, -.02, 1.13)], [.098, .074, .054])], .013, 4, .5, M, .02)
    for a, t in (((-.62, -.2, 1.115), (-.03, -.06, 1)), ((-.64, -.02, 1.13), (-.05, .1, 1))):   # bare soles over the handlebar
        a, t = V(a), V(t).normalized(); blob(K, [('l', [a, a + V((-.045, 0, .0))], [.042, .038]), ('l', [a + V((-.045, 0, -.01)), a + V((-.05, 0, 0)) + t * .1, a + V((-.045, 0, 0)) + t * .165], [.036, .037, .027])] + [('b', a + V((-.045, (o - 2) * .0145, 0)) + t * (.197 - .006 * abs(o - 1)), .0105) for o in range(5)], .008, 2, .55, M)
    blob(K, [('l', [(.57, .05, 1.2), (.67, .05, 1.235)], [.054, .052])], .009, 2, .5, M)
    q = Matrix((V((0, -1, 0)), V((.42, 0, -.9)), V((.9, 0, .42)))).transposed().to_4x4()   # crown toward the back rest, face to the roof
    head(M @ Matrix.Translation((.76, .04, 1.265)) @ q @ Euler((0, 0, math.radians(38))).to_matrix().to_4x4(), T, 1.1, shut=True)
    G = check((.05, .12, .3), (.6, .56, .48), (300, 300)); blob(m.cloth((.34, .3, .24)), [('b', (.8, .05, 1.1), .13, (1, 1.9, .55))], .013, 3, .5, M, .02)
    uvs(strip(G, [(.13, -.16, 1.02), (.14, -.12, 1.15), (.15, 0, 1.185), (.15, .12, 1.15)], .16, M, (1, 0, .3), .008), lambda c: (c.x, c.y + c.z)); rig('driver', M, n0, (.64, .05, 1.2), [], 0)

AUTO = ((4.55, 3.55, 0), -.16)
def build():
    RIG.clear()
    seller(place(-6.62, 5.12, .03, 58)); shopkeeper(place(-6.86, 11.5, .27, -16))
    woman(place(-7.86, 10.12, .115, 184), (.5, .03, .09), (.68, .42, .05), (.05, .2, .12), (.3, .16, .09), True, True)
    woman(place(-7.24, 10.1, .115, 160), (.03, .22, .3), (.7, .25, .05), (.45, .1, .04), (.36, .2, .12), False, False, True)
    sleeper(Matrix.Translation(AUTO[0]) @ Euler((0, 0, AUTO[1])).to_matrix().to_4x4())

if __name__ == '__main__':
    import street; out = sys.argv[sys.argv.index('--') + 1]; street.build(proxy=False); 
    if S not in group: build()
    o = street.camera(); street.cycles(24); sc = bpy.context.scene; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .6
    for name, p, t, f, wh in [('all', (0, -6.6, 2.1), (-5.6, 6, 1.4), 24, (1200, 700)), ('seller', (-4.9, 2.2, 1.7), (-6.4, 5.2, 1.15), 32, (700, 700)), ('shop', (-5.0, 5.2, 1.9), (-7.2, 11, 1.35), 26, (900, 700)), ('auto', (2.9, .6, 1.7), (4.45, 3.5, 1.15), 34, (900, 700))]:
        o.location = p; o.data.angle = math.radians(f); o.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_x, sc.render.resolution_y = wh; sc.render.filepath = f'{out}/pp_{name}.png'; bpy.ops.render.render(write_still=True)
