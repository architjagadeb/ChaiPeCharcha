"""Parts for the cities of the auto ride: shop fronts, balconies, wares, street furniture and people.
The road runs along +y, the way the auto goes; x is right, z up. Shop fronts are modelled facing -y with the front at y 0 and
turned to the road by `placed`. Builds on the landing page's helpers in ../street."""
import bpy, math, os, sys, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../street'))
from geo import *; import mats as m, street, people; from mats import N, cached, dark
pi, sin, cos = math.pi, math.sin, math.cos

# A city has tens of thousands of parts. Blender re-reads the whole scene for every pipe and every name clash, so parts stay out of the scene
# until `finish`, get names of their own, and pipes are swept here instead of through a curve.
import geo; _n = 0
def add(me, mat, set_, M=None, smooth=False):
    global _n; _n += 1; o = bpy.data.objects.new(f'p{_n}', me)
    if M is not None:
        me.transform(M)
        if M.determinant() < 0: me.flip_normals()     # a mirrored part would be baked inside out
    if 'src' not in me.uv_layers: me.uv_layers.new(name='src')
    if mat: me.materials.append(mat)
    if smooth: me.shade_smooth()
    group.setdefault(set_, []).append(o); return o
def from_bm(bm, name='m'):
    global _n; _n += 1; me = bpy.data.meshes.new(f'm{_n}'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return me
def tube(set_, mat, pts, r, n=6, M=None):
    P = [V(p) for p in pts]; bm = bmesh.new(); rings = []; up = None
    for i, p in enumerate(P):
        d = ((P[min(i + 1, len(P) - 1)] - p).normalized() + (p - P[max(i - 1, 0)]).normalized()).normalized() if len(P) > 2 else (P[-1] - P[0]).normalized()
        up = d.orthogonal().normalized() if up is None else (up - d * up.dot(d)).normalized(); w = d.cross(up)
        rings.append([bm.verts.new(p + (up * cos(2 * pi * k / n) + w * sin(2 * pi * k / n)) * r) for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    if n > 4: bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    return add(from_bm(bm), mat, set_, M, True)
for _m in (geo, street, people): _m.add, _m.from_bm, _m.tube = add, from_bm, tube
FINE = 1.                       # people the auto only drives past need less detail than those by the halt
_blob = people.blob
def blob(mat, parts, vox=.014, soft=5, keep=.45, M=None, fold=0.): return _blob(mat, parts, vox, soft, keep * FINE, M, fold)
people.blob = blob
def finish():
    global _done; _done = True
    for obs in group.values():
        for o in obs: bpy.context.scene.collection.objects.link(o)
S = 'near'                      # the bake set new parts go to
SHEET = ('delhi', 3692)         # sign sheet and its height in pixels
def use(set_): global S; S = set_
def at(x=0, y=0, z=0, yaw=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z')
LEFT, RIGHT = pi / 2, -pi / 2   # yaw of a front on the left or right side of the road

@contextlib.contextmanager
def placed(M, only=None):
    """Everything made inside, lights too, is moved by M. Parts from the street's own builders are taken into this bake set."""
    before = set(bpy.data.objects); yield
    for o in [o for o in bpy.data.objects if o not in before]:
        if o.type == 'MESH': o.data.transform(M)
        elif o.type == 'LIGHT': bpy.context.view_layer.update(); o.matrix_world = M @ o.matrix_world
def adopt(*names):
    """Moves parts the street's builders made into the current set."""
    for n in names: group.setdefault(S, []).extend(group.pop(n, []))

# ---------------------------------------------------------------- materials
SPEC, OWN = .5, 0.       # how much painted signs shine, and how much of their colour is their own: a low sun that faces them would wash it out
@cached
def sheet(lit=0., dirt=.45):
    n = N('sheet'); im = n.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(f'{HERE}/art/{SHEET[0]}.png', check_existing=True)
    uv = n.new('ShaderNodeUVMap', uv_map='src'); n.t.links.new(uv.outputs[0], im.inputs[0])
    d = n.math('MULTIPLY', n.noise(3, (1, 1, .4), detail=12, lo=.45, hi=.75), dirt); col = n.mix(d, im.outputs[0], (.06, .05, .04))
    n.set(n.b.inputs['Emission Color'], col); n.b.inputs['Emission Strength'].default_value = max(lit, OWN); n.b.inputs['Specular IOR Level'].default_value = SPEC; return n.done(n.mix(OWN, col, (0, 0, 0)) if OWN else col, .5)
@cached
def tiles(a, b, scale=3., rough=.6):
    """Square tiles or pavers with grout."""
    n = N('tiles'); br = n.new('ShaderNodeTexBrick'); br.offset = .5; n.set(br.inputs['Vector'], n.pos); br.inputs['Scale'].default_value = scale; br.inputs['Mortar Size'].default_value = .018
    n.set(br.inputs['Color1'], a); n.set(br.inputs['Color2'], b); n.set(br.inputs['Mortar'], dark(b, .3)); col = n.mix(n.math('MULTIPLY', n.noise(1.6, detail=12), .6), br.outputs[0], dark(a, .35))
    n.bump(n.math('SUBTRACT', 1, br.outputs[1]), .4, .01); return n.done(col, rough)
@cached
def stone(a, b, course=.6):
    """Dressed stone in courses, stained by weather."""
    n = N('stone'); br = n.new('ShaderNodeTexBrick'); mp = n.new('ShaderNodeCombineXYZ'); sp = n.new('ShaderNodeSeparateXYZ'); n.set(sp.inputs[0], n.pos)
    n.set(mp.inputs[0], n.math('ADD', sp.outputs[0], sp.outputs[1])); n.set(mp.inputs[1], sp.outputs[2]); n.set(br.inputs['Vector'], mp.outputs[0]); br.inputs['Scale'].default_value = .25 / course * 2; br.inputs['Mortar Size'].default_value = .008
    n.set(br.inputs['Color1'], a); n.set(br.inputs['Color2'], b); n.set(br.inputs['Mortar'], dark(b, .55)); col = n.mix(n.math('MULTIPLY', n.noise(.35, detail=12), .5), br.outputs[0], dark(a, .6))
    col = n.mix(n.math('MULTIPLY', n.noise(1.1, (3, 3, .12), lo=.52, hi=.76), .6), col, dark(b, .3)); n.bump(n.math('SUBTRACT', 1, br.outputs[1]), .35, .02); return n.done(col, .85)
@cached
def grass(c=(.075, .11, .03)):
    n = N('grass'); col = n.mix(n.noise(.35, detail=12), c, (.13, .12, .045)); col = n.mix(n.math('MULTIPLY', n.noise(26, detail=6), .7), col, dark(c, .35)); n.bump(n.noise(40), .8, .03); return n.done(col, .95)
@cached
def tar():
    """A worn city road: patches, cracks, wheel tracks and oil along the lanes."""
    n = N('tar'); grit = n.noise(70, detail=4, lo=.3, hi=.7); col = n.mix(grit, (.062, .06, .06), (.125, .12, .115)); col = n.mix(n.math('MULTIPLY', n.noise(.28, detail=9), .5), col, (.14, .125, .105))
    sp = n.new('ShaderNodeSeparateXYZ'); n.set(sp.inputs[0], n.pos); track = n.math('COSINE', n.math('MULTIPLY', n.math('SUBTRACT', n.math('ABSOLUTE', sp.outputs[0]), 1.0), 2 * pi / 1.5)); col = n.mix(n.math('MULTIPLY', n.ramp(track, 0, 1), n.math('MULTIPLY', n.noise(.8, (1, .2, 1)), .5)), col, (.045, .043, .042))
    patch = n.noise(.5, (1.3, .5, 1), detail=2, lo=.63, hi=.64); col = n.mix(patch, col, (.04, .04, .042))
    v = n.new('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); w = n.new('ShaderNodeVectorMath', operation='ADD'); nn = n.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = 2.5
    n.set(nn.inputs[0], n.pos); n.set(w.inputs[0], n.pos); n.set(w.inputs[1], nn.outputs[1]); n.set(v.inputs['Vector'], w.outputs[0]); v.inputs['Scale'].default_value = .5
    crack = n.math('MULTIPLY', n.ramp(v.outputs[0], .014, .003), n.noise(.5, lo=.48, hi=.56)); col = n.mix(crack, col, (.012, .012, .012)); n.bump(grit, .3, .006); return n.done(col, n.ramp(patch, 0, 1, .85, .78))
@cached
def weave(a, b, k=60.):
    """Striped cloth."""
    n = N('weave'); sp = n.new('ShaderNodeSeparateXYZ'); n.set(sp.inputs[0], n.pos); w = n.math('GREATER_THAN', n.math('SINE', n.math('MULTIPLY', n.math('ADD', sp.outputs[0], sp.outputs[1]), k)), .1); return n.done(n.mix(n.math('MULTIPLY', n.noise(3), .5), n.mix(w, a, b), dark(a, .4)), .95)

def pic(mat, c, w, h, px, rot=(0, 0, 0), M=None):
    """A picture from the sign sheet, px as x, y, w, h."""
    x, y, pw, ph = px; bm = bmesh.new(); f = bm.faces.new([bm.verts.new(p) for p in ((-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2))]); uv = bm.loops.layers.uv.new('src')
    for l, t in zip(f.loops, ((x, y + ph), (x + pw, y + ph), (x + pw, y), (x, y))): l[uv].uv = (t[0] / 1024, 1 - t[1] / SHEET[1])
    me = bpy.data.meshes.new('pic'); bm.to_mesh(me); bm.free(); o = add(me, mat, S, (M or Matrix()) @ Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4()); o['boost'] = 3.; return o
row = lambda i: (0, i * 208, 1024, 208)
tall = lambda i: (i * 204.8, 2080, 204.8, 704)
poster = lambda i: (i * 256, 2784, 256, 352)

# ---------------------------------------------------------------- shop fronts, facing -y
WARM, TUBE = (1, .6, .28), (.82, .93, 1.)
BRIGHT = [(.6, .05, .04), (.75, .42, .04), (.05, .25, .5), (.08, .35, .12), (.7, .62, .45), (.5, .06, .28), (.75, .28, .04), (.06, .38, .42)]
IRON = lambda: m.paint((.05, .055, .06), .5)

def arched(mat, x, z, w, h, y=0., rise=.5, d=.05, n=10):
    """A flat panel with an arched head."""
    pts = [(x - w / 2, z), (x + w / 2, z)] + [(x + w / 2 * cos(pi * k / n), z + h - w * rise + w * rise * sin(pi * k / n)) for k in range(n + 1)]; return prism(S, mat, pts, y - d, y, 0)
def surround(mat, x, z, w, h, y=0., rise=.5, t=.12, d=.12, n=10):
    pts = [(x - w / 2 - t / 2, z), (x - w / 2 - t / 2, z + h - w * rise)] + [(x - (w / 2 + t / 2) * cos(pi * k / n), z + h - w * rise + (w * rise + t / 2) * sin(pi * k / n)) for k in range(1, n)] + [(x + w / 2 + t / 2, z + h - w * rise), (x + w / 2 + t / 2, z)]
    for a, b in zip(pts, pts[1:]):
        a, b = V((a[0], y - d / 2, a[1])), V((b[0], y - d / 2, b[1])); L = (b - a).length; box(S, mat, tuple((a + b) / 2), (L + .02, d, t), 0, (0, -math.atan2(b.z - a.z, b.x - a.x), 0))
def shuttered(x, z, w, h, col, y=0., open_=0., lit=0., arch=True):
    """A tall window with wooden shutters, open by an angle, and a lit or dark room behind."""
    top = h - (w * .5 if arch else 0); W = m.paint(col, .3)
    (arched if arch else lambda M, *a, **k: box(S, M, (x, y - .01, z + h / 2), (w, .03, h)))(m.curtain((1, .6, .26), lit) if lit else m.glass(), x, z, w, h, y, d=.02)
    surround(m.plaster((.6, .55, .45)), x, z, w, h, y, .5 if arch else .02)
    for s in (-1, 1):
        q = Matrix.Translation((x + s * w / 2, y - .06, z)) @ Matrix.Rotation(s * open_, 4, 'Z')
        box(S, W, (-s * w / 4, 0, top / 2), (w / 2 - .01, .035, top), 0, M=q)
        k_ = int(top / .12); grid(S, W, lambda u, v: (-s * w / 4 + (w / 2 - .12) * (u - .5), -.02 - .035 * (round(v * 2 * k_) % 2), .05 + (top - .1) * ((round(v * 2 * k_) + round(v * 2 * k_) % 2 * -.6) / (2 * k_))), 1, 2 * k_, q, smooth=False)
        for r in (.04, w / 2 - .05): box(S, W, (-s * r, -.026, top / 2), (.05, .02, top), 0, M=q)
    box(S, m.concrete(.3), (x, y - .1, z - .05), (w + .3, .24, .08), 0)
def railing(x0, x1, y, z, h=.95, kind=0, col=None):
    I = col or IRON(); n = max(2, int((x1 - x0) / .165)); box(S, I, ((x0 + x1) / 2, y, z + h), (x1 - x0, .05, .05)); box(S, I, ((x0 + x1) / 2, y, z + .08), (x1 - x0, .035, .035))
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n; cyl(S, I, (x, y, z + .08), (x, y, z + h), .011, n=3, caps=False)
        if kind and k < n: torus(S, I, (x + (x1 - x0) / n / 2, y, z + h * .55), .066, .009, n=8, k=3)
def balcony(x, w, z, d=.85, kind=0, plants=True, wash=0, seed=0):
    r = random.Random(seed); box(S, m.concrete(.26), (x, -d / 2, z - .07), (w, d, .14), .01); railing(x - w / 2, x + w / 2, -d + .04, z, kind=kind)
    for s in (-1, 1):
        box(S, IRON(), (x + s * w / 2, -d / 2, z + .95), (.05, d, .05))
        for k in range(1, 6): cyl(S, IRON(), (x + s * w / 2, -d * k / 6, z), (x + s * w / 2, -d * k / 6, z + .95), .011, n=3, caps=False)
        prism(S, m.concrete(.24), [(0, 0), (0, .4), (d * .8, .4)], 0, .1, 0, Matrix.Translation((x + s * (w / 2 - .25), 0, z - .54)) @ Matrix.Rotation(-pi / 2, 4, 'Z'))
    if plants:
        for k in range(r.randint(1, 3)):
            px = x + r.uniform(-w * .4, w * .4); cyl(S, m.gloss((.36, .13, .055), .85), (px, -d + .2, z), (px, -d + .2, z + .24), .09, .13, 10)
            for j in range(9): a = r.random() * 6.28; b = r.uniform(.1, .28); p = V((px, -d + .2, z + .24)); q = p + V((b * cos(a), b * sin(a) * .8, r.uniform(.12, .42))); tube(S, m.gloss((.05, .16, .03), .6), [p, (p + q) / 2 + V((0, 0, .1)), q], .017, 3)
    if wash:
        y = -d + .02; tube(S, m.gloss((.6, .6, .6), .5), [(x - w / 2, y, z + 1.75), (x, y, z + 1.68), (x + w / 2, y, z + 1.75)], .006, 4); px = x - w / 2 + .2
        while px < x + w / 2 - .4:
            b = r.uniform(.3, .62); h = r.uniform(.5, 1.05); c = r.choice(BRIGHT + [(.65, .64, .6)] * 3); s = r.random() * 9
            grid(S, m.cloth(c), lambda u, v: (px + b * u, y + .03 * sin(u * 9 + s) * v, z + 1.7 - h * v), 6, 3, thick=.008); px += b + r.uniform(.05, .2)
def jharokha(x, w, z, col, trim):
    """A carved bay window on brackets with a curved roof."""
    d = .8; C, T = m.wood(col), m.plaster(trim); box(S, C, (x, -d / 2, z + .3), (w, d, .7), .02); box(S, T, (x, -d / 2, z - .08), (w + .16, d + .08, .1), .01); box(S, T, (x, -d / 2, z + 2.02), (w + .2, d + .12, .12), .01)
    for k in range(4): X = x - w / 2 + .06 + (w - .12) * k / 3; box(S, C, (X, -d + .06, z + 1.32), (.09, .09, 1.35), .01); k < 3 and surround(C, X + (w - .12) / 6, z + .68, (w - .12) / 3 - .1, 1.25, -d + .1, t=.07, d=.06, n=8)
    for k in range(3): X = x - w / 2 + .06 + (w - .12) * (k + .5) / 3; box(S, C, (X, -d - .01, z + .3), ((w - .3) / 3, .03, .5), 0); torus(S, T, (X, -d - .03, z + .3), .15, .02, n=12, k=3)
    box(S, m.curtain((1, .55, .22), .9), (x, -.08, z + 1.3), (w - .1, .02, 1.3))
    grid(S, C, lambda u, v: (x + (w / 2 + .22) * (2 * u - 1), -d - .22 + (d + .2) * v, z + 2.08 + .55 * sin(pi * v * .5) * (1 - .55 * abs(2 * u - 1) ** 2.2)), 12, 5, thick=.05)
    for s in (-1, 0, 1): prism(S, T, [(0, 0), (d * .9, 0), (d * .75, -.18), (.3, -.32), (0, -.85)], -.06, .06, 0, Matrix.Translation((x + s * (w / 2 - .12), 0, z - .12)) @ Matrix.Rotation(-pi / 2, 4, 'Z'))

def bead(mat, c, r): bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r); return add(from_bm(bm), mat, S, Matrix.Translation(c), True)
def heap(c, r, col, mat=None): ball(S, mat or m.gloss(col, .8), c, r, (1, 1, .75), n=12)
def garland(a, b, sag, n, cols=((.9, .3, .02), (.95, .52, .03)), r=.035):
    a, b = V(a), V(b)
    for k in range(n): t = k / (n - 1); bead(m.cloth(cols[k % len(cols)]), a.lerp(b, t) + V((0, 0, -sag * 4 * t * (1 - t))), r)
def lamp_in(x, w, z=2.75, col=TUBE, power=90):
    power *= .5
    cyl(S, m.glow(col, 9), (x - .6, .5, z), (x + .6, .5, z), .02, n=8); street.area((x, .45, z - .06), (w * .8, .6), power, col, (0, 0, 0))
def shelves(x, w, y, z0, n, seed, big=1.):
    """Rows of packets and jars at the back of a shop."""
    r = random.Random(seed); mat = m.wood((.28, .17, .09))
    for k in range(n):
        z = z0 + k * .42; box(S, mat, (x, y, z), (w, .34, .03)); px = x - w / 2 + .05
        while px < x + w / 2 - .1:
            b = r.uniform(.1, .2) * big; h = r.uniform(.16, .33); c = r.choice(BRIGHT)
            if r.random() < .3: cyl(S, m.gloss(c, .25), (px + b / 2, y - .06, z + .015), (px + b / 2, y - .06, z + h), b * .42, n=7)
            else: box(S, m.gloss(c, .4), (px + b / 2, y - .06, z + h / 2 + .015), (b * .9, .16, h), 0, (0, 0, r.uniform(-.1, .1)))
            px += b
def tank(x, y, z):
    T = m.gloss((.012, .012, .014), .42); [box(S, m.concrete(.25), (x + s, y, z + .2), (.14, .9, .5)) for s in (-.4, .4)]; cyl(S, T, (x, y, z + .45), (x, y, z + 1.45), .55, n=16, caps=False); cyl(S, T, (x, y, z + 1.45), (x, y, z + 1.7), .55, .16, n=16)
    for k in range(4): torus(S, T, (x, y, z + .55 + k * .27), .555, .024, (0, 0, 1), n=16, k=3)
def sack(c, r_, col=(.5, .4, .25), top=True):
    q = R.random() * 9; f = lambda u, v: (lambda a, k: (c[0] + k * cos(a), c[1] + k * sin(a), c[2] + v * r_ * 2.1))(u * 2 * pi, r_ * (.82 + .22 * sin(min(v * 1.25, 1) * pi)) * (1 + .05 * sin(5 * u * 2 * pi + q)))
    grid(S, m.cloth(col), f, 14, 6); top and ball(S, m.cloth(R.choice([(.6, .5, .3), (.5, .22, .06), (.62, .58, .5)])), (c[0], c[1], c[2] + r_ * 1.95), r_ * .86, (1, 1, .38), n=12)
def saree_shop(x, w, seed):
    r = random.Random(seed); cols = [(.55, .02, .1), (.75, .35, .02), (.03, .3, .16), (.06, .12, .5), (.6, .05, .35), (.02, .35, .42), (.45, .03, .02), (.72, .55, .08), (.3, .05, .42)]
    for k in range(int(w / .36)):
        c = cols[(k * 4 + seed) % 9]; X = x - w / 2 + .2 + k * .36; s = r.random() * 6; L = r.uniform(1.5, 2.1); G = m.gloss((.75, .5, .12), .35, .8)
        grid(S, m.gloss(c, .55), lambda u, v: (X + .16 * (2 * u - 1) * (1 + .1 * v), -.02 + .035 * sin(u * 14 + s) * (.4 + v), 2.78 - L * v), 12, 2, thick=.006)
        for b in (0, 1): grid(S, G, lambda u, v: (X + .165 * (2 * u - 1) * 1.1, -.035 + .035 * sin(u * 14 + s) * 1.4, 2.78 - L * (.9 + .07 * b) - .05 * v), 12, 1, thick=.004)
    for j in range(6):
        for k in range(int(w / .42)): box(S, m.gloss(cols[(k * 5 + j * 2 + seed) % 9], .5), (x - w / 2 + .25 + k * .42, 1.35, .75 + j * .3), (.38, .4, .22), .03)
    box(S, m.cloth((.62, .6, .55)), (x, .75, .62), (w, 1.1, .12), .04)
    for k in range(7): grid(S, m.gloss(cols[(k * 2 + 1) % 9], .5), lambda u, v: (x - w * .42 + k * w * .14 + .3 * u, .25 + .8 * v, .7 + .05 * abs(sin(u * 8 + k)) + .03 * k % 3), 8, 6, thick=.01)
def sweet_shop(x, w, seed):
    r = random.Random(seed); St = m.gloss((.5, .5, .48), .25, .9); box(S, m.gloss((.55, .1, .06), .3), (x + .3, .05, .5), (w - .6, .7, 1.), .02); box(S, m.gloss((.03, .05, .05), .06), (x + .3, .05, 1.02), (w - .6, .72, .03))
    kinds = [((.75, .3, .02), 'ring'), ((.78, .68, .5), 'ball'), ((.4, .1, .03), 'ball'), ((.8, .55, .12), 'cube'), ((.72, .72, .66), 'cube'), ((.25, .4, .08), 'cube')]
    for lev, z in enumerate((1.05, 1.42, 1.79)):
        for k in range(int((w - .7) / .5)):
            X = x + .3 - (w - .7) / 2 + .25 + k * .5; y = -.05 + lev * .3; c, kind = kinds[(k + lev * 2) % 6]; box(S, St, (X, y, z), (.46, .32, .03)); box(S, St, (X, y + .16, z - .18), (.46, .02, .36))
            for a in range(4):
                for b in range(3):
                    for q in range(2 if a % 3 and b == 1 else 1):
                        p = (X - .16 + a * .107, y - .1 + b * .1, z + .05 + q * .06)
                        if kind == 'ring': torus(S, m.gloss(c, .15), p, .04, .013, (r.uniform(-.3, .3), .2, 1), n=9, k=4)
                        elif kind == 'ball': ball(S, m.gloss(c, .3), p, .046, n=8)
                        else: box(S, m.gloss(c, .4), p, (.085, .075, .05))
    # The big pan of jalebis frying at the front
    X = x - w / 2 + .1; cyl(S, m.concrete(.2), (X, -.35, .1), (X, -.35, .7), .36, .34, 16); cyl(S, m.gloss((.03, .03, .03), .5), (X, -.35, .72), (X, -.35, .84), .3, .46, 20); cyl(S, m.gloss((.5, .22, .02), .08), (X, -.35, .8), (X, -.35, .82), .42, n=20)
    for k in range(16): a = k * 2.4; b = .09 * math.sqrt(k); torus(S, m.gloss((.85, .33, .02), .2), (X + b * cos(a), -.35 + b * sin(a), .835), .052, .015, (0, 0, 1), n=10, k=4)
    ball(S, m.glow((1, .3, .05), 5), (X, -.6, .3), .1)
def light_shop(x, w, seed):
    r = random.Random(seed)
    for k in range(int(w / .4)):
        for j in range(3):
            X = x - w / 2 + .25 + k * .4; y = .1 + j * .45; z = r.uniform(1.75, 2.6); c = r.choice([(1, .62, .25), (1, .8, .5), (1, .35, .1), (.5, .8, 1), (1, .5, .3)]); tube(S, m.gloss((.02, .02, .02), .5), [(X, y, z), (X, y, 2.95)], .006, 4); kind = r.random()
            if kind < .45: ball(S, m.glow(c, 2.2), (X, y, z), r.uniform(.08, .15), n=12)
            elif kind < .8: cyl(S, m.glow(c, 1.9), (X, y, z - .12), (X, y, z + .1), .16, .06, 12); cyl(S, m.gloss((.6, .4, .1), .3, .9), (X, y, z + .1), (X, y, z + .14), .07, n=10)
            else:
                torus(S, m.gloss((.6, .4, .1), .3, .9), (X, y, z), .17, .014, (0, 0, 1), n=16, k=5)
                for a in range(7): ball(S, m.glow(c, 7), (X + .17 * cos(a * .9), y + .17 * sin(a * .9), z + .05), .028, n=6)
    street.area((x, .3, 1.7), (w * .8, .8), 60, (1, .68, .36), (0, 0, 0))
def spice_front(x, w, seed):
    cols = [(.65, .06, .015), (.75, .4, .02), (.35, .16, .05), (.3, .3, .06), (.6, .5, .3), (.18, .07, .03), (.7, .2, .03)]
    n = int((w - .2) / .56)
    for j in range(2):
        for k in range(n):
            X = x - w / 2 + .38 + k * .56 + .1 * j; y = -.45 + j * .5; z = .12 + j * .28; box(S, m.wood((.25, .15, .08)), (X, y, z / 2), (.5, .5, z)) if j else None
            sack((X, y, z), .24, (.5, .42, .28), False)
            ball(S, m.gloss(cols[(k + j * 3) % 7], .95), (X, y, z + .47), .22, (1, 1, .62), n=16)
    for k in range(9): tube(S, m.gloss((.5, .02, .01), .4), [(x - w / 2 + .2 + k * .16, -.05, 2.75), (x - w / 2 + .2 + k * .16, -.06, 2.1 - .1 * (k % 3))], .04, 6)
def kite_front(x, w, seed):
    r = random.Random(seed)
    for k in range(int(w / .42)):
        for j in range(5):
            c, e = r.sample(BRIGHT, 2); X = x - w / 2 + .25 + k * .42 + .1 * (j % 2); z = .85 + j * .43; y = .02 if j % 2 else .08; q = Matrix.Translation((X, y, z)) @ Matrix.Rotation(r.uniform(-.2, .2), 4, 'Y')
            prism(S, m.gloss(c, .6), [(0, -.24), (.21, 0), (0, .2), (-.21, 0)], -.004, .004, 0, q); prism(S, m.gloss(e, .6), [(0, -.24), (.1, -.11), (0, .02), (-.1, -.11)], -.01, -.005, 0, q); prism(S, m.gloss(e, .6), [(-.04, -.24), (.04, -.24), (.09, -.34), (-.09, -.34)], -.004, .004, 0, q)
    for k in range(6): X = x - w * .4 + k * .5; cyl(S, m.gloss(BRIGHT[k % 8], .35), (X, -.2, .28), (X, .1, .28), .12, n=14); cyl(S, m.wood((.4, .25, .1)), (X, -.32, .28), (X, .22, .28), .02, n=6)
@contextlib.contextmanager
def keep_random(seed):
    s = R.getstate(); R.seed(seed); yield; R.setstate(s)

def building(w, floors, wall, trim, shutters, ground, sign, seed, up='wwb', side_sign=None, lit=(0,), awning=None, gh=3.35, depth=5., roof=True, crown=True):
    """A narrow old-town house, w wide, standing at the origin and facing -y. `ground` names the shop; `up` says what each upper floor has:
    w shuttered windows, b a long balcony, j a jharokha, g a grille and an air conditioner."""
    r = random.Random(seed); P, T = m.plaster(wall), m.plaster(trim); fh = 3.05; H = gh + floors * fh; pw = .32; iw = w - 2 * pw
    for s in (-1, 1): box(S, P, (s * (w / 2 - pw / 2), .25, gh / 2), (pw, .5, gh)); box(S, T, (s * (w / 2 - pw / 2), -.03, .35), (pw + .05, .1, .7), .01)
    if floors: box(S, P, (0, depth / 2, gh + floors * fh / 2), (w, depth, floors * fh))
    box(S, m.concrete(.25), (0, -.25, .06), (w, .9, .14), .01)
    # Inside of the shop
    if ground != 'shut':
        ins = m.plaster((.34, .45, .42)); box(S, ins, (0, 2.0, 1.6), (iw, .05, 3.2)); [box(S, ins, (s * iw / 2, 1.05, 1.6), (.05, 1.95, 3.2)) for s in (-1, 1)]; box(S, m.concrete(.3), (0, 1.05, 3.12), (iw, 1.95, .05)); box(S, tiles((.3, .27, .23), (.2, .17, .15), 4.), (0, 1.05, .12), (iw, 1.95, .05))
    if callable(ground): ground(iw, seed)
    elif ground == 'kirana':
        shelves(0, iw - .1, 1.7, .5, 6, seed); lamp_in(0, iw); box(S, m.wood((.3, .16, .07)), (.3, .3, .5), (iw * .65, .5, .9), .01)
        for k in range(7): cyl(S, m.gloss(BRIGHT[(k + seed) % 8], .15), (-.35 + k * .22, .26, .96), (-.35 + k * .22, .26, 1.2), .085, n=12); cyl(S, m.gloss((.5, .05, .03), .3), (-.35 + k * .22, .26, 1.2), (-.35 + k * .22, .26, 1.24), .075, n=12)
        for k in range(int(iw / .2)):
            for j in range(r.randint(3, 7)): box(S, m.gloss(BRIGHT[(k * 3 + seed) % 8], .25, .2), (-iw / 2 + .12 + k * .2, .05 + r.uniform(-.01, .01), 2.85 - j * .13), (.13, .012, .115), 0, (r.uniform(-.2, .2), 0, r.uniform(-.25, .25)))
    elif ground == 'saree': saree_shop(0, iw, seed); lamp_in(0, iw, 2.95, (1, .86, .66), 130)
    elif ground == 'sweet': sweet_shop(0, iw, seed); lamp_in(0, iw, 2.9, (1, .8, .55), 130); shelves(0, iw - .1, 1.7, 1.4, 4, seed, 1.3)
    elif ground == 'lights': light_shop(0, iw, seed); shelves(0, iw - .1, 1.7, .4, 6, seed, 1.5); box(S, m.gloss((.12, .13, .15), .3), (0, .2, .45), (iw * .8, .5, .85), .02)
    elif ground == 'spice': spice_front(0, iw, seed); shelves(0, iw - .1, 1.7, .5, 6, seed, 1.2); lamp_in(0, iw, 2.9, (1, .84, .6), 110)
    elif ground == 'kites': kite_front(0, iw, seed); lamp_in(0, iw, 2.95)
    elif ground == 'jewel':
        box(S, m.gloss((.3, .02, .05), .5), (0, .9, 1.6), (iw, .04, 3.)); box(S, m.gloss((.02, .02, .02), .1), (0, .1, .5), (iw, .6, .9), .02)
        for j in range(4):
            for k in range(int(iw / .5)):
                X = -iw / 2 + .3 + k * .5; z = 1.15 + j * .45; ball(S, m.gloss((.05, .02, .03), .8), (X, .8, z), .14, (1, .5, 1.1), n=10); torus(S, m.gloss((.9, .6, .15), .15, 1.), (X, .72, z + .03), .1, .016, (0, 1, .2), n=14, k=5); ball(S, m.gloss((.8, .55, .15), .1, 1.), (X, .69, z - .08), .025, n=6)
        lamp_in(0, iw, 2.95, (1, .8, .45), 170)
    elif ground == 'glasses':
        box(S, m.gloss((.7, .72, .72), .4), (0, .8, 1.6), (iw, .04, 3.)); lamp_in(0, iw, 2.95, (.9, .96, 1), 120); box(S, m.gloss((.5, .52, .54), .2), (0, .1, .5), (iw, .55, .9), .02)
        for j in range(6):
            for k in range(int(iw / .3)):
                X = -iw / 2 + .2 + k * .3; z = 1.1 + j * .28; c = m.gloss(r.choice([(.02, .02, .02), (.35, .12, .03), (.5, .05, .05), (.05, .1, .4)]), .2)
                for s in (-1, 1): torus(S, c, (X + s * .05, .74, z), .04, .009, n=7, k=3)
    elif ground == 'paper':
        lamp_in(0, iw, 2.95)
        for k in range(int(iw / .36)):
            for j in range(7): c = r.choice([(.62, .55, .4), (.7, .68, .62), (.45, .06, .05), (.1, .2, .4), (.6, .45, .1)]); box(S, m.gloss(c, .8), (-iw / 2 + .2 + k * .36, .5, .28 + j * .3), (.32, .4, r.uniform(.2, .28)), 0, (0, 0, r.uniform(-.06, .06))); j % 2 or box(S, m.cloth((.6, .03, .03)), (-iw / 2 + .2 + k * .36, .29, .28 + j * .3), (.03, .02, .28))
    else: street.shutter(S, 0, iw, .13, gh - .55, .08, m.paint(shutters, .55))
    if ground == 'shut':
        for k in range(r.randint(1, 3)): pic(sheet(), (r.uniform(-iw * .36, iw * .36), .035, r.uniform(1.1, 1.8)), .5, .69, poster(r.randint(0, 3)), (0, r.uniform(-.07, .07), 0))
        box(S, P, (0, .25, gh - .27), (w, .5, .56))
    # Sign, with lamps on arms over it
    if sign is not None:
        sw = min(w - .1, 4.4); sh = sw * 208 / 1024; z = gh - .02; box(S, IRON(), (0, -.18, z), (sw + .08, .1, sh + .08), 0, (-.12, 0, 0)); pic(sheet(.12), (0, -.245, z), sw, sh, row(sign), (-.12, 0, 0))
        for s in (-.3, .3): tube(S, IRON(), [(sw * s, -.1, z + sh * .6), (sw * s, -.6, z + sh * .75), (sw * s, -.7, z + sh * .6)], .014, 5); cyl(S, IRON(), (sw * s, -.7, z + sh * .62), (sw * s, -.66, z + sh * .5), .035, .08, 8)
    if awning:
        a, b = awning; X = w / 2 - .1; C = weave(a, b, 14.); sag = lambda u, v: (X * (2 * u - 1), -.15 - 1.25 * v, 2.72 - .5 * v - .07 * sin(pi * u) * v)
        grid(S, C, sag, 24, 6, thick=.012); grid(S, C, lambda u, v: (X * (2 * u - 1), -1.41, sag(u, 1)[2] - .18 * v * (1 + .3 * abs(sin(u * 26)))), 60, 2, thick=.008)
        for s in (-1, 1): cyl(S, IRON(), (s * X, -1.38, 2.22), (s * X, -.1, 1.8), .014, n=5)
    # Upper floors
    for f in range(floors):
        z = gh + f * fh; kind = up[f % len(up)]; box(S, T, (0, -.06, z + .05), (w + .06, .2, .16), .01); L = lit[(f + seed) % len(lit)]
        n = max(1, int(w / 1.75))
        if kind == 'j': jharokha(0, min(2.5, w - .8), z + .55, (.22, .1, .045), trim); [shuttered(s * (w / 2 - .5), z + .75, .55, 1.7, shutters, 0, .0) for s in (-1, 1) if w > 4.6]
        else:
            low = .15 if kind == 'b' else .8; hh = 2.2 if kind == 'b' else 1.65
            for k in range(n): shuttered((k - (n - 1) / 2) * (w / n), z + low + .1, .95, hh, shutters, 0, r.choice([0, 0, .9, 2.2]), L if r.random() < .6 else 0, r.random() < .8 or kind == 'b')
            if kind == 'b': balcony(0, w - .3, z + .2, kind=seed % 2, wash=r.random() < .6, seed=seed + f)
            if kind == 'g': street.ac(S, r.uniform(-.5, .5) * w * .4, -.05, z + .45)
    z = H
    if crown: box(S, T, (0, -.1, z + .06), (w + .1, .4, .18), .01)
    for k in range(int(w / .3) if crown else 0): X = -w / 2 + .15 + k * .3; box(S, T, (X, .0, z + .5), (.09, .1, .7), 0)
    if crown: box(S, T, (0, .0, z + .9), (w, .16, .12), 0)
    if roof:
        if r.random() < .6: tank(r.uniform(-.25, .25) * w, 1.2, z)
        X = r.uniform(-.3, .3) * w; tube(S, IRON(), [(X, .5, z), (X, .5, z + 2.1)], .02, 5); [tube(S, IRON(), [(X - .5 + .08 * k, .5, z + 1.7 + .13 * k), (X + .5 - .08 * k, .5, z + 1.7 + .13 * k)], .009, 4) for k in range(4)]
    tube(S, m.paint((.32, .3, .26), .3), [(w / 2 - .1, -.08, H), (w / 2 - .1, -.08, .3), (w / 2 - .1, -.24, .2)], .05, 8); box(S, m.paint((.2, .22, .22), .4), (-w / 2 + .17, -.08, 1.9), (.24, .14, .34)); tube(S, m.gloss((.02, .02, .02), .6), [(-w / 2 + .17, -.07, 2), (-w / 2 + .12, -.07, 3), (-w / 2 + .2, -.07, H)], .012, 4)
    if side_sign is not None:
        z = gh + 2.0; X = w / 2 - .35; box(S, IRON(), (X, -.72, z), (.08, 1.02, 3.05)); [pic(sheet(.25), (X + s * .045, -.72, z), .95, 2.98, tall(side_sign), (0, 0, s * pi / 2)) for s in (-1, 1)]; [tube(S, IRON(), [(X, 0, z + q), (X, -.3, z + q)], .02, 5) for q in (-1.2, 1.2)]

# ---------------------------------------------------------------- along the road
def wires(a, b, n, sag, seed, r_=.013, set_=None):
    """A bundle of slack wires between two points."""
    r = random.Random(seed); a, b = V(a), V(b)
    for _ in range(n):
        p, q = (v + V((r.uniform(-.25, .25), r.uniform(-.25, .25), r.uniform(-.35, .35))) for v in (a, b)); s = sag * r.uniform(.6, 1.5); tube(set_ or S, m.gloss((.012, .012, .012), .6), [p.lerp(q, t) + V((0, 0, -s * 4 * t * (1 - t))) for t in [k / 10 for k in range(11)]], r_, 4)
def bulbs(a, b, sag, n, col=WARM, power=9):
    a, b = V(a), V(b); P = lambda t: a.lerp(b, t) + V((0, 0, -sag * 4 * t * (1 - t))); tube(S, m.gloss((.015, .015, .015), .6), [P(k / 14) for k in range(15)], .008, 4)
    for k in range(n): p = P((k + .5) / n); bead(m.glow(col, power), p - V((0, 0, .06)), .045)
def pole(x, y, h=7.4, side=1):
    C = m.concrete(.27); cyl(S, C, (x, y, 0), (x, y, h), .14, .09, 12)
    for z in (h - 1.9, h - 1.1, h - .3): box(S, IRON(), (x, y, z), (1.3, .08, .08)); [cyl(S, m.gloss((.4, .2, .12), .2), (x + d, y, z + .04), (x + d, y, z + .17), .04, n=8) for d in (-.55, 0, .55)]
    box(S, m.paint((.13, .2, .17), .6), (x, y - .22, 1.8), (.42, .26, .62), .01); box(S, m.paint((.2, .2, .2), .6), (x, y - .2, h - 2.6), (.55, .4, .8), .02)
    r = random.Random(int(y * 7)); [torus(S, m.gloss((.012, .012, .012), .5), (x + r.uniform(-.1, .1), y - .2, h - 1.6 + r.uniform(-.3, .3)), r.uniform(.2, .36), .014, (r.uniform(-.3, .3), 1, 0), n=16, k=4) for _ in range(7)]
def street_lamp(x, y, reach, h=7.2, on=None):
    G = m.paint((.09, .13, .11), .3); cyl(S, G, (x, y, 0), (x, y, .9), .14, .1, 12); cyl(S, G, (x, y, .9), (x, y, h), .075, .055, 10); tube(S, G, [(x, y, h), (x + reach * .25, y, h + .45), (x + reach, y, h + .5)], .04, 6)
    box(S, G, (x + reach, y, h + .46), (.75, .28, .13), .04); box(S, m.glow(on, 12) if on else m.gloss((.6, .58, .5), .2), (x + reach, y, h + .385), (.6, .2, .02))
def stool(p, h=.45, col=(.5, .05, .04)): cyl(S, m.gloss(col, .4), (p[0], p[1], p[2] + h), (p[0], p[1], p[2] + h + .03), .17, n=16); [cyl(S, m.gloss(col, .4), (p[0] + .13 * cos(a), p[1] + .13 * sin(a), p[2] + h), (p[0] + .18 * cos(a), p[1] + .18 * sin(a), p[2]), .018, n=5) for a in (.8, 2.4, 3.9, 5.5)]
def chair(M, col=(.45, .05, .04)):
    C = m.gloss(col, .4); box(S, C, (0, 0, .44), (.46, .44, .035), .015, M=M); grid(S, C, lambda u, v: (.23 * (2 * u - 1), .2 + .1 * v + .04 * (2 * u - 1) ** 2, .46 + .42 * v), 8, 5, M, thick=.02)
    for x in (-.2, .2): [tube(S, C, [(x, y, .44), (x * 1.12, y * 1.15, 0)], .02, 5, M) for y in (-.19, .19)]; tube(S, C, [(x * 1.1, .25, .68), (x * 1.15, -.16, .66), (x * 1.1, -.18, .44)], .017, 5, M)

# ---------------------------------------------------------------- people, all invented
def person(name, M, tone=(.3, .16, .09), top=(.6, .58, .52), legs=(.5, .48, .42), arms=None, kurta=0., seat=None, hat=None, hair=(.012, .009, .007), beard=False, stache=True, glasses=False, look=(4, 0, 0), vest=None, belly=0., shawl=None, shoes=(.05, .025, .012), wrap=None):
    """A man facing -y in his own frame. arms: right and left as (elbow, wrist). seat: height he sits at. kurta: how low his shirt falls.
    wrap: a lungi or dhoti's colour, worn in place of trousers."""
    people.S = 'people'; n0 = people.count(); K = people.skin(tone); C, L = m.cloth(top), m.cloth(legs); B = people.blob; lift = (seat - .86) if seat else 0; T = M @ Matrix.Translation((0, 0, lift)); s_ = (-1, 1)
    arms = arms or [((-.27, .02, 1.12), (-.25, -.1, .88)), ((.27, .02, 1.12), (.25, -.1, .88))]
    if seat:
        z = seat + .06; B(L, [('l', [(s * .1, .02, z), (s * .15, -.42, z + .01), (s * .14, -.4, .1)], [.1, .078, .06]) for s in s_], .014, 4, .45, M, .018)
        for s in s_: people.sandal((s * .14, -.4, .02), (s * .2, -1, 0), K, M, shoes)
    else:
        B(L, [('l', [(s * .09, .0, .88), (s * .105, -.01, .47), (s * .11, .02, .1)], [.1, .078, .062]) for s in s_], .014, 4, .4, M, .02)
        for s in s_: people.sandal((s * .115, .0, .02), (s * .2, -1, 0), K, M, shoes)
        if wrap: people.skirt(m.cloth(wrap), (0, 0), [(1.0, .165, .14, 0), (.8, .19, .17, 0), (.45, .2, .19, 0), (.2, .21, .2, 0)], M, .02, 7)
    B(C, [('b', (0, 0, .93), .165, (1.02, .84, .8)), ('l', [(0, 0, .95), (0, -.01 - belly, 1.12), (0, 0, 1.29)], [.15, .15 + belly, .15]), ('l', [(-.155, 0, 1.375), (0, 0, 1.4), (.155, 0, 1.375)], [.067, .078, .067])]
      + [('l', [(s * .185, 0, 1.36), a[0], tuple(V(a[0]).lerp(V(a[1]), .55))], [.066, .057, .05]) for s, a in zip(s_, arms)], .013, 4, .5, T, .024)
    if kurta and not seat: people.skirt(C, (0, 0), [(1.02, .17, .145, 0), (.88, .19, .165, 0), (kurta, .225, .2, 0)], M, .02, 6)
    if vest: B(m.cloth(vest), [('l', [(0, .005, 1.0), (0, -.012 - belly, 1.14), (0, .005, 1.3)], [.166, .168 + belly, .16]), ('l', [(-.12, .0, 1.375), (.12, .0, 1.375)], [.074, .074])], .013, 4, .5, T, .012)
    for a in arms: B(K, [('l', [tuple(V(a[0]).lerp(V(a[1]), .45)), a[1]], [.04, .03])], .01, 3, .5, T); people.hand(K, a[1], tuple(V(a[1]) + (V(a[1]) - V(a[0])).normalized() * .15), T)
    B(K, [('l', [(0, 0, 1.4), (0, -.015, 1.5)], [.054, .051])], .009, 2, .5, T); H = T @ people.turn((0, -.035, 1.595), *look)
    people.head(H, tone, 1.12, stache=hair if stache else None, glasses=glasses, brow=hair, col=hair, top=None if hat and hat[0] == 'turban' else 'hair', jowl=.12 if belly else 0.); n1 = people.count(); Q = H @ Matrix.Scale(1.12, 4)
    if beard: B(people.hair(hair), [('l', [(-.075, -.03, -.05), (-.045, -.085, -.095), (0, -.1, -.115), (.045, -.085, -.095), (.075, -.03, -.05)], [.02, .03, .036, .03, .02])], .007, 2, .5, Q)
    if hat:
        kind, c = hat; h = m.cloth(c)
        if kind == 'turban':
            B(h, [('b', (0, .015, .075), .112, (1, 1.05, .75))] + [('l', [(.112 * cos(a + k), .015 + .118 * sin(a + k), .055 + .032 * k + .02 * sin(a * 2 + k)) for a in [j * .7 for j in range(10)]], [.022] * 10) for k in range(3)], .008, 2, .5, Q)
        elif kind == 'cap': B(h, [('b', (0, .02, .085), .1, (.98, 1.05, .62))], .008, 2, .5, Q)
        elif kind == 'monkey': B(h, [('b', (0, .025, .045), .118, (.94, .98, 1.05)), ('l', [(-.09, .0, -.03), (0, .03, -.1), (.09, 0, -.03)], [.035, .045, .035])], .008, 2, .5, Q)
        elif kind == 'topi': cyl('people', h, Q @ V((0, .015, .075)), Q @ V((0, .015, .145)), .102 * 1.12, .092 * 1.12, 24)
    people.mark(n1, 'head')
    if shawl: B(m.cloth(shawl), [('l', [(-.2, -.02, 1.34), (-.1, .06, 1.42), (.1, .06, 1.42), (.2, -.02, 1.34)], [.07, .06, .06, .07]), ('l', [(.13, -.08, 1.4), (.1, -.17, 1.2), (.09, -.18, .95)], [.045, .05, .045]), ('l', [(-.13, -.08, 1.4), (-.1, -.17, 1.25), (-.09, -.18, 1.08)], [.045, .05, .045])], .012, 3, .5, T, .02)
    hip = .95 + lift if seat else .95
    people.rig(name, M, n0, (0, -.01, 1.47 + lift), [[(s * .185, 0, 1.36 + lift), tuple(V(a[0]) + V((0, 0, lift))), tuple(V(a[1]) + V((0, 0, lift)))] for s, a in zip(s_, arms)], hip)
    return T
def held(build):
    """Something a person made just before is holding in the right hand."""
    n = people.count(); build(); people.mark(n, 'held')
