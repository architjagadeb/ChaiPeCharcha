"""Srinagar on a snowy morning: carved wooden shops on the right, Dal Lake with its houseboats on the left, and a tunnel into the mountain ahead.
The auto halts at y 0. The lake lies LAKE under the road."""
from kit import *; import kit, boats
from mathutils import noise as mn
def use(set_): global S; S = set_; kit.use(set_); boats.use(set_)
START, END = -62, 50
SHEET = ('srinagar', 3692)
def fall(y): return 0.
EXPOSURE, LOOK = .8, 'AgX - Medium High Contrast'
SKY = ((.62, .74, .95), .62)
SUN = (V((-.62, .42, .42)), 4.2, (1, .8, .58), .04)
LAKE, SHORE, FRONT = -1.0, -6.3, 6.15

# ---------------------------------------------------------------- materials
def up(n): s = n.new('ShaderNodeSeparateXYZ'); g = n.new('ShaderNodeNewGeometry'); n.set(s.inputs[0], g.outputs['Normal']); return s.outputs[2]
@cached
def snow(dirt=0.):
    n = N('snow'); col = n.mix(n.noise(.7, detail=8), (.78, .81, .86), (.68, .73, .82)); col = n.mix(n.math('MULTIPLY', n.noise(3.5, detail=12, lo=.5, hi=.8), dirt), col, (.2, .17, .14)) if dirt else col
    n.bump(n.math('ADD', n.math('MULTIPLY', n.noise(2.2, detail=10), 1.), n.math('MULTIPLY', n.noise(30, detail=5), .12)), .55, .05); return n.done(col, .75)
@cached
def peak(far=0.):
    """Rock where it is steep, snow where it can lie, blue with distance."""
    n = N('peak'); rock = n.mix(n.noise(.12, (1, 1, .4), detail=14), (.16, .15, .16), (.07, .07, .085)); lies = n.math('ADD', up(n), n.math('MULTIPLY', n.math('SUBTRACT', n.noise(.1, detail=14, rough=.7, lo=.25, hi=.75), .5), .55))
    col = n.mix(n.ramp(lies, .62, .76), rock, (.8, .84, .92)); n.bump(n.noise(.35, detail=14, rough=.7), .7, .8); return n.done(n.mix(far, col, (.5, .62, .8)), .9)
@cached
def water():
    n = N('water'); col = n.mix(n.noise(.05, detail=6), (.018, .06, .075), (.03, .085, .09)); n.bump(n.math('ADD', n.noise(1.6, (.6, 1.6, 1), detail=5), n.math('MULTIPLY', n.noise(7, (.6, 1.5, 1), detail=4), .25)), .22, .05); return n.done(col, .07)
@cached
def bricks():
    """Thin old bricks between timber."""
    n = N('bricks'); br = n.new('ShaderNodeTexBrick'); mp = n.new('ShaderNodeCombineXYZ'); sp = n.new('ShaderNodeSeparateXYZ'); n.set(sp.inputs[0], n.pos); n.set(mp.inputs[0], n.math('ADD', sp.outputs[0], sp.outputs[1])); n.set(mp.inputs[1], sp.outputs[2]); n.set(br.inputs['Vector'], mp.outputs[0])
    br.inputs['Scale'].default_value = 3.6; br.inputs['Row Height'].default_value = .16; br.inputs['Mortar Size'].default_value = .014; n.set(br.inputs['Color1'], (.33, .125, .07)); n.set(br.inputs['Color2'], (.22, .08, .05)); n.set(br.inputs['Mortar'], (.3, .25, .2))
    col = n.mix(n.math('MULTIPLY', n.noise(1.2, detail=12), .55), br.outputs[0], (.1, .055, .04)); n.bump(n.math('SUBTRACT', 1, br.outputs[1]), .5, .012); return n.done(col, .9)
@cached
def slush():
    """The road after a night of snow: wet tar in the wheel tracks, packed snow between and beside."""
    n = N('slush'); sp = n.new('ShaderNodeSeparateXYZ'); n.set(sp.inputs[0], n.pos); a = n.math('ABSOLUTE', sp.outputs[0]); track = n.ramp(n.math('COSINE', n.math('MULTIPLY', n.math('SUBTRACT', a, 1.0), 2 * pi / 1.5)), -.75, .35)
    edge = n.ramp(a, 2.7, 3.5); w = n.math('ADD', n.math('SUBTRACT', 1, track), edge); w = n.math('ADD', n.math('MULTIPLY', w, .62), n.math('MULTIPLY', n.math('SUBTRACT', n.noise(.55, (1.6, .5, 1), detail=14, rough=.68, lo=.25, hi=.75), .5), 1.9)); w = n.ramp(w, .3, .8)
    tar_ = n.mix(n.noise(60, detail=4), (.03, .032, .036), (.07, .07, .075)); col = n.mix(w, tar_, n.mix(n.noise(4, detail=12), (.5, .52, .56), (.27, .26, .26))); n.bump(n.math('ADD', w, n.math('MULTIPLY', n.noise(8, detail=8), .4)), .5, .03); return n.done(col, n.ramp(w, 0, 1, .16, .8))

def field(mat, xs, ys, f, skip=None):
    """A sheet over the given lines of x and y, with cells left out."""
    bm = bmesh.new(); vs = [[bm.verts.new((x, y, f(x, y))) for y in ys] for x in xs]
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            if not (skip and skip((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2)): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); me = bpy.data.meshes.new('f'); bm.to_mesh(me); bm.free()
    if sum(p.normal.z * p.area for p in me.polygons) < 0: me.flip_normals()
    return add(me, mat, S, None, True)
def lin(a, b, n): return [a + (b - a) * k / n for k in range(n + 1)]
def smooth(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def ridged(x, y, k, oct_=6): return mn.ridged_multi_fractal(V((x * k, y * k, 3.7)), 1., 2.1, oct_, 1., 2.) * .5
def cap(x0, x1, y0, y1, z, h=.16, seed=0., M=None, sag=.0):
    """Snow lying on something, rounded at its edges."""
    nu, nv = max(9, min(18, int((x1 - x0) / .22))), max(7, min(12, int((y1 - y0) / .22)))
    def f(u, v):
        e = min(1, 6 * min(u, 1 - u) * (x1 - x0) / max(.5, x1 - x0) * 1.2, 6 * min(v, 1 - v) * 1.2); return (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, z + h * (max(0, e) ** .5) * (1 + .35 * mn.noise(V((u * 5 + seed, v * 4, seed)))) - .01)
    return grid(S, snow(), f, nu, nv, M)
def icicles(x0, x1, y, z, seed, M=None):
    r = random.Random(seed); x = x0
    while x < x1:
        h = r.uniform(.08, .42) * (1 if r.random() < .8 else 1.5); cyl(S, m.gloss((.62, .76, .86), .05), (x, y, z), (x, y, z - h), .022, .002, 5, M, False); x += r.uniform(.07, .3)

# ---------------------------------------------------------------- the town, facing -y like all houses of the kit
WD, DK, RW = (.2, .1, .05), (.1, .05, .028), (.3, .15, .07)
def lattice(x, z, w, h, y, lit=0., col=DK):
    """A window with pinjrakari, the lattice of Kashmir."""
    W = m.wood(col); box(S, m.curtain((1, .58, .24), lit) if lit else m.glass(), (x, y + .02, z + h / 2), (w, .02, h)); t = .07
    for s in (-1, 1): box(S, W, (x + s * w / 2, y - .03, z + h / 2), (t, .12, h + t)); box(S, W, (x, y - .03, z + h / 2 + s * h / 2), (w + t, .12, t))
    box(S, W, (x, y - .02, z + h * .5), (.05, .08, h)); box(S, W, (x, y - .02, z + h * .62), (w, .08, .05)); n = 3; top = h * .38
    for s in (-1, 1):
        for k in range(n):
            q = w / 2 / n; X = x + s * w / 4 - w / 4 + q * (k + .5); torus(S, W, (X, y - .01, z + h * .62 + top / 2), min(q, top) * .42, .012, n=8, k=3)
            for j in (-1, 1): box(S, W, (X, y - .01, z + h * .62 + top / 2), (.014, .02, top), 0, (0, j * .5, 0))
def bay(x, w, z, seed, lit):
    """A dub: the closed wooden balcony that hangs over the street."""
    d, h = .95, 2.35; W, D = m.wood(RW), m.wood(DK); box(S, W, (x, -d / 2, z + .42), (w, d, .84), .015); box(S, W, (x, -d / 2, z + h), (w + .1, d + .1, .2), .01); box(S, D, (x, -d / 2, z - .04), (w + .14, d + .1, .1), .01)
    n = max(2, int(w / .8)); q = (w - .1) / n
    for k in range(n + 1): X = x - w / 2 + .05 + q * k; box(S, W, (X, -d + .05, z + h / 2), (.1, .1, h), .01); ball(S, D, (X, -d + .05, z - .16), .075, (1, 1, 1.5), n=8)
    for k in range(n): X = x - w / 2 + .05 + q * (k + .5); lattice(X, z + .92, q - .16, 1.2, -d + .06, lit if (k + seed) % 3 else 0); box(S, D, (X, -d - .012, z + .42), (q - .2, .03, .58), .01); torus(S, W, (X, -d - .03, z + .42), .16, .022, n=12, k=4); box(S, W, (X, -d - .03, z + .42), (.2, .02, .2), 0, (0, pi / 4, 0))
    for s in (-1, 1): box(S, m.glass(), (x + s * (w / 2 - .02), -d / 2, z + 1.55), (.02, d - .25, 1.15)); box(S, W, (x + s * w / 2, -d / 2, z + 1.55), (.05, .06, 1.2)); [prism(S, D, [(0, 0), (d * .92, 0), (d * .6, -.25), (.2, -.42), (0, -.8)], -.06, .06, 0, Matrix.Translation((x + s * (w / 2 - .14), 0, z - .08)) @ Matrix.Rotation(-pi / 2, 4, 'Z'))]
    prism(S, m.wood(DK), [(-d - .25, 0), (.05, 0), (.05, .5)], x - w / 2 - .15, x + w / 2 + .15, 0, Matrix.Translation((0, 0, z + h + .1)) @ Matrix.Rotation(pi / 2, 4, 'Z') @ Matrix.Scale(-1, 4, (0, 1, 0)))
    grid(S, snow(), lambda u, v: (x + (w / 2 + .17) * (2 * u - 1), -d - .3 + (d + .35) * v, z + h + .12 + .5 * v + .17 * min(1, 5 * v + .35, 8 * min(u, 1 - u) + .3) * (1 + .25 * mn.noise(V((u * 5, v * 2, seed))))), 14, 5); icicles(x - w / 2, x + w / 2, -d - .24, z + h + .12, seed)
def copper_shop(iw, seed):
    """Samovars and trays of beaten copper, and a stove with tea on it."""
    r = random.Random(seed); C, D = m.gloss((.72, .27, .1), .22, 1.), m.wood((.24, .13, .06)); box(S, D, (0, .25, .5), (iw * .92, .55, .95), .02); lamp_in(0, iw, 2.95, (1, .74, .42), 190); shelves(0, iw - .1, 1.75, 2.35, 2, seed)
    for j in range(3): box(S, D, (0, 1.6, .9 + j * .55), (iw, .4, .04))
    for k in range(int(iw / .45)):
        X = -iw / 2 + .3 + k * .45
        for j in range(3): samovar((X, 1.55, .93 + j * .55), .62 + .1 * r.random())
    for k in range(int(iw / .8)): samovar((-iw / 2 + .55 + k * .8, .2, .98), 1.05)
    for k in range(int(iw / .5)): torus(S, C, (-iw / 2 + .3 + k * .5, -.02, 2.65), .15, .02, n=16, k=4); cyl(S, C, (-iw / 2 + .3 + k * .5, 0, 2.65), (-iw / 2 + .3 + k * .5, .015, 2.65), .15, n=16)
def samovar(c, k, M=None):
    C = m.gloss((.72, .27, .1), .2, 1.); x, y, z = c; prof = [(.085, 0), (.07, .05), (.055, .09), (.12, .16), (.145, .25), (.13, .35), (.075, .42), (.07, .45), (.03, .5), (.02, .54)]
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]): cyl(S, C, (x, y, z + z0 * k), (x, y, z + z1 * k), r0 * k, r1 * k, 12, M, False)
    tube(S, C, [(x + .13 * k, y, z + .22 * k), (x + .2 * k, y, z + .27 * k), (x + .23 * k, y, z + .4 * k)], .016 * k, 5, M); tube(S, C, [(x - .13 * k, y, z + .34 * k), (x - .23 * k, y, z + .32 * k), (x - .2 * k, y, z + .18 * k), (x - .13 * k, y, z + .2 * k)], .011 * k, 4, M)
def pheran_shop(iw, seed):
    """Woollen cloaks on hangers, embroidered at the neck."""
    cols = [(.35, .05, .07), (.1, .16, .28), (.3, .24, .16), (.08, .2, .14), (.42, .3, .12), (.2, .1, .2)]; lamp_in(0, iw, 2.95, (1, .84, .6), 150); box(S, m.wood((.25, .14, .07)), (0, 1.5, 1.6), (iw, .05, 3))
    for j in range(2):
        for k in range(int(iw / .62)):
            X = -iw / 2 + .36 + k * .62; y = .02 + j * .8; c = cols[(k + j * 2 + seed) % 6]; q = 2.62 - .1 * j
            grid(S, m.cloth(c), lambda u, v: (X + (.12 + .17 * min(1, v * 3) + .03 * v) * (2 * u - 1), y + .04 * sin(u * 12 + k) * v, q - 1.55 * v - .16 * abs(2 * u - 1) ** 2 * (1 - v)), 12, 5, thick=.03); G = m.cloth((.8, .6, .25))
            for s in (-1, 1): box(S, G, (X + s * .045, y - .05, q - .3), (.025, .015, .5)); box(S, G, (X + s * .16, y - .05, q - 1.5), (.24, .015, .04))
def walnut_shop(iw, seed):
    """Carved boxes, bowls and a screen of walnut wood."""
    r = random.Random(seed); lamp_in(0, iw, 2.95, (1, .8, .52), 170); W = lambda: m.gloss(r.choice([(.2, .09, .035), (.13, .055, .025), (.28, .14, .06)]), .35)
    for j in range(4):
        box(S, m.wood(DK), (0, 1.3 - j * .3, 2.15 - j * .45), (iw, .4, .04))
        for k in range(int(iw / .4)):
            X = -iw / 2 + .25 + k * .4; y, z = 1.3 - j * .3, 2.17 - j * .45; kind = r.random()
            if kind < .5: h = r.uniform(.1, .2); box(S, W(), (X, y, z + h / 2), (r.uniform(.2, .32), .24, h), .015); box(S, W(), (X, y, z + h), (.22, .26, .02))
            elif kind < .8: cyl(S, W(), (X, y, z), (X, y, z + .13), .07, .15, 14)
            else: ball(S, W(), (X, y, z + .12), .12, (1, .8, 1), n=10); ball(S, W(), (X, y - .1, z + .24), .06, n=8)
    for k in range(3): X = -iw * .3 + k * .75; box(S, m.wood(WD), (X, .0, .75), (.66, .05, 1.4), .02, (-.12, 0, .1 * (k - 1))); torus(S, m.wood(RW), (X, -.05, .9), .2, .03, (0, 1, .12), n=16, k=5); torus(S, m.wood(RW), (X, -.05, .9), .1, .025, (0, 1, .12), n=12, k=5)
def house(w, floors, shop, sign, seed, awning=None, side=None, tone=WD, shut=(.1, .16, .2)):
    r = random.Random(seed); gh, fh = 3.35, 2.75; H = gh + floors * fh; d = 5.2; B, W, D = bricks(), m.wood(tone), m.wood(DK)
    building(w, 0, tone, RW, shut, shop, sign, seed, awning=awning, side_sign=None, roof=False, crown=False); box(S, B, (0, d / 2, gh + floors * fh / 2), (w, d, floors * fh))
    for f in range(floors):
        z = gh + f * fh; box(S, W, (0, -.05, z + .08), (w + .06, .22, .2), .015); box(S, W, (0, -.035, z + fh - .3), (w, .14, .12)); [box(S, W, (s * (w / 2 - .09), -.035, z + fh / 2), (.18, .14, fh)) for s in (-1, 1)]
        for k in range(int(w / .32) if f else 0): box(S, D, (-w / 2 + .2 + k * .32, -.2, z + .0), (.1, .22, .1))
        L = .9 if r.random() < .75 else 0
        if (f + seed) % 2 == 0: bw = min(3.2, w - 1.5); bay(0, bw, z + .28, seed + f, L); [lattice(s * (w / 2 - .42), z + .85, .42, 1.3, -.06, L * (s > 0)) for s in (-1, 1) if w > bw + 1.3]
        else:
            n = max(2, int(w / 1.5))
            for k in range(n): X = (k - (n - 1) / 2) * (w / n); lattice(X, z + .72, .85, 1.45, -.06, L if r.random() < .6 else 0); [box(S, m.paint(shut, .4), (X + s * .72, -.09, z + 1.44), (.42, .045, 1.4), .01) for s in (-1, 1) if w / n > 1.9]
    if side is not None: X = w / 2 - .35; z = gh + 1.75; box(S, D, (X, -.72, z), (.08, 1.0, 2.7)); [pic(sheet(.2), (X + q * .045, -.72, z), .9, 2.62, tall(side), (0, 0, q * pi / 2)) for q in (-1, 1)]; cap(X - .06, X + .06, -1.22, -.2, z + 1.35, .1, seed)
    # A steep roof, its ridge along the street, under a hand of snow
    ov, rd, rh = .85, d / 2, 2.5 + .3 * (seed % 3); X = w / 2 + .12
    slope = lambda v: H - .28 + (rh + .28) * v
    for s in (-1, 1): prism(S, m.wood(tone), [(0, H - .05), (rd, H + rh - .1), (d, H - .05)], s * w / 2 - .05, s * w / 2 + .05, 0, Matrix.Rotation(pi / 2, 4, 'Z') @ Matrix.Scale(-1, 4, (0, 1, 0)))
    grid(S, D, lambda u, v: (X * (2 * u - 1), -ov + (rd + ov) * v, slope(v)), 2, 2, thick=.1); grid(S, D, lambda u, v: (X * (2 * u - 1), d + ov - (rd + ov) * v, slope(v)), 1, 1)
    lump = lambda u, v: .3 * min(1, 7 * v + .45, 14 * min(u, 1 - u) + .3) * (1 + .4 * mn.noise(V((u * w * .7 + seed, v * 3, seed * 1.7))))
    grid(S, snow(), lambda u, v: ((X + .04) * (2 * u - 1), -ov - .09 + (rd + ov + .1) * v, slope(v) + .04 + lump(u, v)), int(w * 3), 12); grid(S, snow(), lambda u, v: ((X + .04) * (2 * u - 1), -ov - .09, slope(0) - .04 + (.08 + lump(u, 0)) * v), int(w * 3), 1)
    grid(S, snow(), lambda u, v: (X * (2 * u - 1), d + ov - (rd + ov) * v, slope(v) + .3), 3, 3); icicles(-X, X, -ov - .05, H - .32, seed + 9)
    if seed % 3 != 1:   # an attic window
        z = H + .55; y = -.1; box(S, W, (0, y + .9, z + .55), (1.5, 1.8, 1.25)); lattice(0, z + .1, 1.0, .85, y - .02, .9); prism(S, W, [(-.95, z + 1.12), (.95, z + 1.12), (0, z + 1.85)], y - .1, y + 2.2, 0)
        for s in (-1, 1): grid(S, snow(), lambda u, v: (s * 1.08 * (1 - v), y - .22 + 2.4 * u, z + 1.18 + .8 * v + .13 * min(1, 6 * v + .4)), 6, 4)
    if seed % 2: x = w * .28; box(S, bricks(), (x, rd + .2, H + rh + .1), (.55, .55, 1.5)); cap(x - .32, x + .32, rd - .1, rd + .5, H + rh + .85, .18, seed)
AW = lambda a, b=(.62, .56, .46): (a, b)
HOUSES = [(5.6, 2, 'shut', 9, 1, None, 1, WD), (6.2, 2, 'kirana', 4, 2, AW((.1, .28, .2)), None, RW), (5.4, 1, pheran_shop, 6, 3, None, 2, WD), (6.4, 2, 'saree', 1, 4, AW((.12, .2, .36)), None, DK), (5.4, 2, 'shut', 7, 5, None, 4, RW),
          (6.0, 1, walnut_shop, 2, 6, None, None, WD), (5.6, 2, 'spice', 3, 7, AW((.42, .06, .28), (.66, .5, .2)), 3, DK), (6.2, 2, 'shut', 5, 8, None, None, WD), (5.6, 1, 'glasses', 8, 9, None, 1, RW), (6.4, 2, pheran_shop, 6, 10, AW((.46, .1, .06)), None, WD),
          (5.8, 2, 'saree', 1, 12, None, 2, RW), (6.4, 2, copper_shop, 0, 11, AW((.5, .1, .05), (.68, .56, .36)), 0, WD), (5.6, 1, 'spice', 4, 13, AW((.1, .28, .2)), None, DK)]
TOP = 17.5
def town():
    use('near'); y = TOP
    for w, fl, shop, sign, seed, aw, side, tone in reversed(HOUSES):
        y -= w / 2
        with placed(at(FRONT, y, 0, RIGHT)): house(w - .12, fl, shop, sign, seed, aw, side, tone)
        y -= w / 2
    r = random.Random(3)
    for k in range(9): yy = -58 + k * 8.6; pic(sheet(), (FRONT - .06, yy, 1.5), .5, .69, poster(k % 4), (0, 0, RIGHT))
    for k, yy in enumerate((-50, -34, -17, 2)): bulbs((-5.7, yy, 4.7), (5.4, yy + 2.5, 5.1), .7, 15, WARM)
    use('rest'); y = -58     # roofs behind
    while y < 24:
        w = r.uniform(7, 10); x = r.uniform(17, 23); h = r.uniform(6, 10); box(S, bricks(), (x, y, h / 2), (7, w, h)); [grid(S, snow(), lambda u, v: (x - s * 4.4 * (1 - v), y + (w / 2 + .4) * (2 * u - 1), h - .3 + 3.2 * v + .15 * mn.noise(V((u * 6, v * 4, y)))), 8, 5) for s in (1, -1)]; prism(S, m.wood(WD), [(x - 3.6, h), (x + 3.6, h), (x, h + 2.7)], y + w / 2 - .05, y + w / 2 + .02); y += w + r.uniform(1, 3)

# ---------------------------------------------------------------- road, promenade and lake
def road():
    use('rest'); ys = lin(START - 4, 56, 30)
    for a, b in zip(ys, ys[1:]): grid(S, slush(), lambda u, v: (-3.64 + 7.28 * u, a + (b - a) * v, .02 * (1 - (2 * u - 1) ** 2)), 6, 2)['boost'] = 1.7     # it fills the foreground
    n3 = lambda x, y, k=1.: mn.noise(V((x * k, y * k, 1.3)))
    use('near')
    for a, b in zip(ys, ys[1:]):
        if b > 54.2: continue
        # Snow ploughed to both sides
        field(snow(.35), lin(3.45, 4.35, 5), lin(a, b, 9), lambda x, y: -.03 + .19 * smooth(3.5, 4.2, x) + .32 * sin(pi * min(1, (x - 3.45) / .95)) * (1 + .7 * n3(x, y, 1.6)) * (.45 + .55 * smooth(-.15, .35, n3(7, y, .28))))
        field(snow(.35), lin(-4.3, -3.45, 5), lin(a, b, 9), lambda x, y: -.03 + .19 * smooth(3.5, 4.2, -x) + .3 * sin(pi * min(1, (-3.45 - x) / .95)) * (1 + .7 * n3(x, y, 1.6)) * (.4 + .6 * smooth(-.15, .35, n3(2, y, .28))))
        if a < 19: field(snow(.55), lin(4.2, 6.6, 6), lin(a, b, 6), lambda x, y: .15 + .035 * n3(x, y, 1.7))
        field(snow(.2), lin(SHORE - .1, -4.1, 6), lin(a, b, 6), lambda x, y: .14 + .06 * n3(x, y, 1.2))
    # Stone parapet over the lake, with posts, chains and snow on top; a gap at the steps
    St = stone((.36, .34, .32), (.28, .27, .26), .5); y = START - 2
    while y < 52:
        L = 3.4
        if not (2.4 < y + L / 2 < 9.6):
            box(S, St, (SHORE, y + L / 2, -.3), (.34, L, 1.5), .02); cap(SHORE - .2, SHORE + .2, y, y + L, .45, .13, y); box(S, St, (SHORE, y, .4), (.44, .44, .95), .03); cap(SHORE - .25, SHORE + .25, y - .25, y + .25, .87, .17, y)
        y += L
    for k in range(7): box(S, St, (SHORE - .1 - k * .36, 6, .06 - k * .2), (.4, 6.6, .24), .02); cap(SHORE - .3 - k * .36, SHORE + .1 - k * .36, 2.8, 9.2, .16 - k * .2, .07, k * 1.) if k < 5 else None
    for y in (-46, -26, -7, 30): street_lamp(-5.5, y, 1.5, 5.4, (1, .82, .56)); cap(-4.4, -3.6, y - .16, y + .16, 5.98, .1, y)
def lake():
    use('rest'); W = water()
    for x0, x1, k in ((-14, SHORE + .1, 9), (-30, -14, 5), (-60, -30, 3), (-240, -60, 2)):
        for a, b in zip(lin(-75, 190, k), lin(-75, 190, k)[1:]): grid(S, W, lambda u, v: (x0 + (x1 - x0) * u, a + (b - a) * v, LAKE), 2, 2)
    # Ice and snow along the shore, and loose floes
    field(snow(), lin(-9.6, SHORE, 8), lin(-70, 54, 110), lambda x, y: LAKE + .05 + .16 * smooth(-7.4, -6.3, x), lambda x, y: x < -7.0 - 1.5 * (mn.noise(V((y * .19, 4, 1))) + .35) - .5 * mn.noise(V((y * .9, 1, 1))) or 1.5 < y < 11)
    r = random.Random(5)
    for _ in range(70):
        x, y = r.uniform(-26, -8.8), r.uniform(-60, 60); R_ = r.uniform(.25, 1.3); ph = r.random() * 6
        if 1 < y < 13 and x > -13: continue
        prism(S, snow(), [(R_ * (1 + .25 * sin(3 * a + ph)) * cos(a), R_ * (.7 + .15 * sin(2 * a + ph)) * sin(a)) for a in [q * 2 * pi / 11 for q in range(11)]], 0, .07, 0, Matrix.Translation((x, y, LAKE + .055)) @ Matrix.Rotation(-pi / 2, 4, 'X') @ Matrix.Scale(-1, 4, (0, 1, 0)))
def houseboat(x, y, yaw, board, seed):
    """Carved cedar from end to end: a veranda at the bow, a row of windows, snow on the roof."""
    L, W, H = 21., 4.6, 2.75; M = at(x, y, LAKE, yaw); A, D, P = m.wood((.36, .19, .08)), m.wood((.17, .08, .035)), m.wood((.46, .27, .12)); vy = L / 2 - 3.2
    with placed(M):
        prism(S, D, [(-L / 2 - 2.4, .95), (-L / 2 - .5, -.2), (L / 2 + .8, -.2), (L / 2 + 3, 1.0), (L / 2 + .6, .72), (-L / 2, .72)], -W / 2 - .15, W / 2 + .15, .03, Matrix.Rotation(pi / 2, 4, 'Z')); z0 = .72
        box(S, A, (0, -1.6, z0 + H / 2), (W, L - 3.2, H)); box(S, m.curtain((1, .6, .26), .55), (0, vy + .02, z0 + 1.2), (1.5, .03, 2.1)); box(S, D, (0, vy + .03, z0 + 1.2), (.08, .06, 2.2))
        [box(S, m.curtain((1, .58, .24), .7), (q, -L / 2 - .02, z0 + 1.45), (.95, .03, 1.15)) for q in (-1.25, 1.25)]; [box(S, P, (q, -L / 2 - .05, z0 + 1.45), (.09, .08, 1.35)) for q in (-1.8, -1.25, -.7, .7, 1.25, 1.8)]; [box(S, P, (0, -L / 2 - .05, z0 + q), (W, .1, .12)) for q in (.12, .8, 2.12, H - .1)]; [torus(S, P, (q, -L / 2 - .05, z0 + .45), .18, .03, n=12, k=4) for q in (-1.7, -.6, .6, 1.7)]
        for s in (-1, 1):
            X = s * W / 2
            for k in range(8):
                Y = -L / 2 + 1.1 + k * 2.12; box(S, m.curtain((1, .58, .24), .8) if (k + seed) % 3 else m.glass(), (X + s * .01, Y, z0 + 1.45), (.03, 1.15, 1.15)); box(S, P, (X + s * .05, Y, z0 + 2.1), (.1, 1.4, .12)); box(S, P, (X + s * .05, Y, z0 + .83), (.12, 1.4, .1)); [box(S, P, (X + s * .05, Y + q, z0 + 1.45), (.08, .09, 1.3)) for q in (-.62, 0, .62)]; box(S, D, (X + s * .03, Y, z0 + .4), (.05, 1.3, .5)); torus(S, P, (X + s * .06, Y, z0 + .4), .15, .025, (1, 0, 0), n=10, k=3); box(S, P, (X + s * .05, Y + 1.06, z0 + H / 2), (.12, .16, H))
            box(S, P, (X, -.2, z0 + H - .12), (.16, L - .4, .16)); [box(S, P, (X + s * .02, -L / 2 + .2 + k * .42, z0 + H - .32), (.05, .22, .26), 0, (pi / 4, 0, 0)) for k in range(int(L / .42))]
        for x_ in (-W / 2 + .12, -.95, .95, W / 2 - .12): cyl(S, P, (x_, L / 2 - .15, z0), (x_, L / 2 - .15, z0 + H), .085, .07, 10); ball(S, P, (x_, L / 2 - .15, z0 + .35), .14, n=8); ball(S, P, (x_, L / 2 - .15, z0 + H - .3), .13, n=8)
        for a, b in ((-W / 2 + .12, -.95), (.95, W / 2 - .12), (-.95, .95)):
            for k in range(9): t = k / 8; z = z0 + H - .28 - .42 * abs(2 * t - 1) ** 2.4; box(S, P, (a + (b - a) * t, L / 2 - .15, z), ((b - a) / 7.6, .07, .16))
        for a, b in ((-W / 2 + .12, -.95), (.95, W / 2 - .12)): railing(a, b, L / 2 - .15, z0, .8, 1, P)
        [box(S, P, (s * (W / 2 - .06), L / 2 - 1.6, z0 + .8), (.07, 3, .07)) for s in (-1, 1)]; box(S, m.cloth((.45, .05, .06)), (0, vy + .5, z0 + .35), (3.6, .8, .4), .1); box(S, D, (0, -.1, z0 + H + .06), (W + .7, L + .5, .16), .02)
        cap(-W / 2 - .33, W / 2 + .33, -L / 2 - .3, L / 2 + .15, z0 + H + .14, .34, seed); icicles(-W / 2 - .3, W / 2 + .3, L / 2 + .15, z0 + H, seed); box(S, D, (0, L / 2 + .2, z0 + H + .55), (3.9, .08, .62)); pic(sheet(.2), (0, L / 2 + .25, z0 + H + .55), 3.8, .42 * 1.2, (256, 3436 + 85.3 * (seed % 3), 768, 85.3), (0, 0, pi)); cap(-1.95, 1.95, L / 2 + .12, L / 2 + .28, z0 + H + .86, .1, seed)
        for k in range(3): box(S, D, (.0, L / 2 + .9 + k * .32, .6 - k * .18), (1.3, .3, .07))
        cyl(S, m.gloss((.05, .05, .05), .6), (1.2, -5, z0 + H), (1.2, -5, z0 + H + 1.5), .09, n=8); street.point((0, L / 2 - 1.5, z0 + 2.3), 60, (1, .62, .3), .1)
def on_water():
    use('near'); boats.shikara(at(-9.9, 9.2, LAKE, -.18), (.55, .06, .05)); boats.shikara(at(-11.9, 4.4, LAKE, -.1), (.08, .22, .42)); boats.shikara(at(-9.7, -24, LAKE, .12), (.65, .32, .04), (.5, .05, .05))
    for x, y, z in ((-10, 9.3, 1.99), (-12, 4.5, 1.99), (-9.7, -24, 1.99)):
        with placed(at(x, y, LAKE, -.15 if y > 0 else .12)): cap(-.6, .6, -1.35, 1.45, 1.86, .15, y)
    use('rest'); houseboat(-24, -34, .1, 0, 1); houseboat(-23, -2, .25, 1, 2); houseboat(-21.5, 34, 2.55, 2, 3); houseboat(-34, 58, 2.45, 0, 4); houseboat(-37, 88, 2.5, 1, 5); houseboat(-46, 22, 2.7, 2, 6)
    W = m.wood((.3, .18, .09)); [cyl(S, W, (x, y, LAKE - .3), (x, y, .3), .07, n=6) for x, y in ((-8.6, 2.2), (-8.6, 10.6), (-18, 27), (-26, 47), (-20, 8), (-20.5, -46))]
def pine(x, y, z, h, seed, n=16):
    """A deodar: tiers of drooping boughs with snow on them."""
    r = random.Random(seed); T = 9 if n > 12 else 6; G, B = m.cloth((.03, .075, .045)), m.bark(); cyl(S, B, (x, y, z - .5), (x, y, z + h * .9), h * .022, h * .006, 7)
    for t in range(T):
        f = t / (T - 1); R_ = h * (.235 * (1 - f) ** .85 + .02); z0 = z + h * (.13 + .8 * f); dz = h * .15; ph = r.random() * 6; J = [r.uniform(.72, 1.12) if k % 2 else r.uniform(.5, .68) for k in range(n * 2)]
        cone = lambda k_, lift, inn: (lambda u, v: (lambda a, j: (x + R_ * v ** .9 * j * k_ * cos(a), y + R_ * v ** .9 * j * k_ * sin(a), z0 + dz * (1 - v) - dz * .28 * v * v * j + lift))(2 * pi * u + ph, J[round(u * n * 2) % (n * 2)] ** (v * inn)))
        grid(S, G, cone(1, 0, 1), n * 2, 3); grid(S, snow(), cone(.86, .022 * h * (1 - f) + .03, 1.25), n * 2, 3)

# ---------------------------------------------------------------- the hill, the tunnel mouth and the mountains
def hill(x, y):
    h = slope_(x, y); return max(h, 7.2 * smooth(56.2, 57.4, y) * smooth(12, 8.6, abs(x))) if y > 56 and abs(x) < 12 else h     # nothing hangs into the tunnel
def slope_(x, y):
    side = smooth(-27, -7, x); rise = 6.1 * smooth(47, 57.5, y) + 34 * smooth(56, 118, y) ** 1.15 + 9 * smooth(8, 40, x) * smooth(18, 60, y); n = ridged(x, y, .05) - .75
    return LAKE - 2.2 + (rise + 2.3 + n * 8.5 * smooth(54, 74, y) + .35 * mn.noise(V((x * .3, y * .3, 0))) * smooth(46, 56, y)) * side + (.9 * side if x > -7 else 0)
def mountain():
    use('rest'); xs = lin(-28, -7.3, 14) + lin(-4.0, 4.0, 4) + lin(7.3, 90, 46); ys = lin(18, 46, 8) + lin(47.5, 57.5, 9) + lin(59, 126, 44)
    ground = lambda x, y: max(hill(x, y), .1) if 6.6 < x else hill(x, y)
    field(peak(), xs, ys, ground, lambda x, y: (-7.4 < x < 7.4 and y < 57.4) or (y < 46.5 and x < 8) or (y < 47 and x < 7.2)); field(snow(), lin(4.2, 7.4, 6), lin(19, 54.1, 24), lambda x, y: .13 + .14 * sin(pi * (x - 4.2) / 3.2) + (ground(7.4, y) - .1) * smooth(5.2, 7.4, x))
    field(snow(), lin(-9, -4.2, 6), lin(48, 54.1, 9), lambda x, y: .1 + (hill(-7.5, y) + .5) * smooth(-5.2, -7.5, x) * smooth(49, 54, y))
    # The mouth: dressed stone, an arch of long blocks, a cornice with snow and the road sign
    use('near'); St, D = stone((.44, .41, .38), (.36, .34, .32), .5), stone((.3, .28, .27), (.25, .24, .23), .4); W, prof = 4.68, []
    prof = [(W, 0), (W, 3.)] + [(W * max(0, cos(a)) ** .7, 3. + 1.44 * sin(a)) for a in [k * pi / 20 for k in range(1, 10)]] + [(0, 4.44)]; prof += [(-a, b) for a, b in prof[-2::-1]]; X, Z = 7.6, 6.5
    prism(S, St, [(X, -.2), (X, Z), (-X, Z), (-X, -.2)] + prof[::-1], 54.2, 55.1)
    for a, b in zip(prof, prof[1:]):
        a, b = V((a[0], 54.12, a[1])), V((b[0], 54.12, b[1])); L = (b - a).length; k = max(1, round(L / .55)); n_ = V((-(b - a).z, 0, (b - a).x)).normalized() * -1
        for j in range(k): p, q = a.lerp(b, j / k), a.lerp(b, (j + 1) / k); c = (p + q) / 2; o = c + (n_ if (c + n_ * .1 - V((0, 54.12, 1.5))).length > (c - V((0, 54.12, 1.5))).length else -n_) * .3; box(S, D, tuple(o), ((q - p).length - .03, .3, .62), .02, (0, -math.atan2((q - p).z, (q - p).x), 0))
    box(S, D, (0, 54.3, Z + .12), (2 * X + .5, 1.6, .34), .03); cap(-X - .3, X + .3, 53.45, 55.4, Z + .28, .36, 2.); icicles(-X, X, 53.5, Z - .04, 4); [box(S, D, (s * (X - .3), 54.1, 3.2), (.8, .5, 6.4), .03) for s in (-1, 1)]
    box(S, IRON(), (0, 53.75, 5.55), (4.5, .1, 1.42)); pic(sheet(.18, .2), (0, 53.68, 5.55), 4.4, 4.4 * 300 / 1024, (0, 3136, 1024, 300)); [street.area((s * 2.6, 58, 4.1), (.5, 3), 170, (1, .74, .42), (0, 0, 0)) for s in (-1, 1)]
    box(S, m.concrete(.1), (0, 63, 6.), (9.6, 14, .3)); grid(S, slush(), lambda u, v: (-4.7 + 9.4 * u, 55 + 14 * v, -.03), 2, 2)
    # Mountains round the lake
    use('rest'); A = V((-1, 0))
    for r0, r1, a0, a1, high, k, far, seed in ((150, 215, -96, 24, 52, .011, .12, 0), (240, 330, -100, 40, 118, .0085, .34, 40)):
        def f(u, v):
            a = math.radians(a0 + (a1 - a0) * u); R_ = r0 + (r1 - r0) * v; x, y = R_ * sin(a), R_ * cos(a); e = sin(pi * min(1, v * 1.15) * .5) if v < .87 else 1 - (v - .87) * 2; return (x, y, LAKE - 1 + high * max(0, e) ** 1.25 * (.25 + .62 * ridged(x + seed, y, k, 8)))
        grid(S, peak(far), f, 150, 26)
    temple(-54, 90)
def temple(x, y):
    """The old stone temple on its hill over the lake."""
    z = 0
    hx = lambda a, b: 21 * math.exp(-(((a - x) / 17) ** 2 + ((b - y - 6) / 20) ** 2)) * (.86 + .22 * ridged(a, b, .05))
    z = LAKE - 1.2 + hx(x, y + 5) - .6; flat = lambda a, b: smooth(12.5, 8., math.hypot(a - x, b - y - 5)); field(peak(), lin(x - 42, x + 40, 42), lin(y - 34, y + 46, 40), lambda a, b: (LAKE - 1.2 + hx(a, b)) * (1 - flat(a, b)) + (z + .35) * flat(a, b)); A = stone((.4, .36, .31), (.32, .29, .25), .7)
    with placed(at(x, y + 5, z) @ Matrix.Rotation(.3, 4, 'Z')):
        for w, h, b in ((9.6, 2.4, 0), (8, 1.3, 2.4)): box(S, A, (0, 0, b + h / 2), (w, w, h), .06); cap(-w / 2, w / 2, -w / 2, w / 2, b + h - .02, .12, w)
        box(S, A, (0, 0, 5.4), (5.6, 5.6, 3.6), .06); [box(S, A, (sx * 1.9, sy * 1.9, 5.4), (2.4, 2.4, 3.9), .06) for sx in (-1, 1) for sy in (-1, 1)]; box(S, A, (0, 0, 7.35), (6.9, 6.9, .4), .05); cap(-3.4, 3.4, -3.4, 3.4, 7.53, .1, 5.)
        q = [(2.75 * cos(t) ** .8, 7.5 + 3.4 * sin(t)) for t in [k * pi / 20 for k in range(10)]]
        for (r0, z0), (r1, z1) in zip(q, q[1:]): cyl(S, A, (0, 0, z0), (0, 0, z1), r0, r1, 20)
        ball(S, snow(), (.25, .3, 9.0), 2.1, (1, 1, .95), n=16); cyl(S, A, (0, 0, 10.7), (0, 0, 11.4), .55, .35, 12); cyl(S, m.gloss((.8, .55, .1), .2, 1.), (0, 0, 11.4), (0, 0, 13.2), .16, .02, 8)
        for s in (-1, 1): box(S, m.gloss((.03, .025, .02), .8), (0, s * 2.83, 5.1), (1.1, .1, 2.3)); box(S, m.gloss((.03, .025, .02), .8), (s * 2.83, 0, 5.1), (.1, 1.1, 2.3))
        for k in range(9): box(S, A, (0, -6.3 - k * .42, 2.2 - k * .27), (2.4, .45, .3))
def chinar(x, y, H, seed):
    """A chinar in winter: a stout trunk and thinning boughs, each with a line of snow on top."""
    r = random.Random(seed); B = m.bark(); W = snow()
    def grow(p, d, L, rad, lev):
        n = 4 if lev < 3 else 2; pts = [p.copy()]
        for i in range(n): d = (d + V((r.uniform(-.2, .2), r.uniform(-.2, .2), r.uniform(-.02, .16)))).normalized(); pts.append(pts[-1] + d * L / n)
        for i in range(n):
            a, b = rad * (1 - .4 * i / n), rad * (1 - .4 * (i + 1) / n); cyl(S, B, pts[i], pts[i + 1], a, b, (10, 7, 5, 4, 3)[lev], caps=False)
            if 0 < lev < 4 and abs(d.z) < .93: up_ = V((0, 0, a * .62)); cyl(S, W, pts[i] + up_, pts[i + 1] + up_ * (b / a), a * .72, b * .72, 4, caps=False)
        if lev < 4:
            for c in range((4, 3, 3, 3)[lev]):
                t = pts[-1] if c < 2 else pts[r.randint(max(1, n - 2), n)]; a = r.uniform(0, 6.28); grow(t, (d * .75 + V((cos(a) * .8, sin(a) * .8, r.uniform(.05, .45)))).normalized(), L * r.uniform(.6, .8), rad * (.6 if lev else .55), lev + 1)
    grow(V((x, y, -.1)), V((r.uniform(-.06, .06), 0, 1)), H * .34, H * .035, 0)
def trees():
    use('near')
    for k, (x, y, h) in enumerate(((7.8, 21.5, 8.5), (9.6, 26, 11), (6.9, 30.5, 7), (8.6, 35.5, 10), (7.4, 41, 8), (10.8, 44, 12))): pine(x, y, max(.1, hill(x, y)) if y > 40 else .3, h, k)
    use('rest'); r = random.Random(12)
    for k in range(84):
        x, y = r.uniform(11, 60), r.uniform(24, 108)
        if k % 4 == 0: x, y = r.uniform(-16, 11), r.uniform(68, 104)
        pine(x, y, max(.1, hill(x, y)) - .3, r.uniform(6, 13), 100 + k, 7)
    use('near')
    for x, y, H, seed in ((-5.3, -37, 8.5, 3), (-5.4, 35, 8, 11), (-5.5, 45, 8, 23)): chinar(x, y, H, seed)
# ---------------------------------------------------------------- by the halt
def things():
    use('near'); W = m.wood((.2, .11, .05))
    # The kahwa seller's stall at the top of the steps
    with placed(at(-5.0, 12.1, .15, LEFT + .35)):
        T = weave((.5, .06, .05), (.66, .58, .42), 16.); box(S, m.wood(RW), (0, 0, .5), (1.9, .75, .9), .02); [torus(S, m.wood(DK), (x, -.39, .52), .2, .03, n=16, k=5) for x in (-.6, 0, .6)]; box(S, m.wood(DK), (0, 0, .97), (2.05, .9, .06), .01); pic(sheet(.1, .2), (0, -.6, 2.18), 1.95, .396, row(0), (-.1, 0, 0))
        for sx in (-.95, .95): [cyl(S, W, (sx, sy, 0), (sx, sy, 2.4), .03, n=6) for sy in (-.45, .5)]
        grid(S, T, lambda u, v: (-1.2 + 2.4 * u, -.75 + 1.55 * v, 2.42 + .3 * sin(pi * v)), 16, 8, thick=.015); cap(-1.15, 1.15, -.55, .65, 2.62, .16, 3.); samovar((-.5, .0, 1.0), 1.7); samovar((.1, .12, 1.0), 1.25); ball(S, m.glow((1, .35, .06), 9), (-.5, -.02, 1.06), .05)
        for k in range(8): X = .4 + (k % 4) * .13; y = -.22 + (k // 4) * .15; cyl(S, m.gloss((.7, .4, .06), .08), (X, y, 1.0), (X, y, 1.09), .035, .042, 10)
        for k, c in enumerate(((.55, .16, .02), (.3, .16, .07), (.6, .5, .32))): cyl(S, m.gloss((.6, .27, .1), .3, 1.), (.45 + k * .2, .2, 1.0), (.45 + k * .2, .2, 1.1), .085, n=12); ball(S, m.gloss(c, .8), (.45 + k * .2, .2, 1.1), .08, (1, 1, .5), n=8)
        ball(S, m.glow((1, .72, .4), 20), (0, -.1, 2.25), .045); street.point((0, -.15, 2.1), 60, (1, .66, .34), .05)
    # Milestone, sledges, firewood, a snowman in a karakul cap, and lanterns along the promenade
    with placed(at(-4.55, 4.6, .15, .25)):
        P, Y = m.paint((.66, .64, .58), .5, .7), m.paint((.75, .48, .03), .4, .6); arched(P, 0, 0, .74, 1.12, .1, .5, .24, 16); arched(Y, 0, .74, .742, .381, .102, .5, .244, 16); pic(sheet(0, .3), (0, -.144, .42), .62, .62, (0, 3436, 256, 256)); cap(-.3, .3, -.16, .12, 1.06, .16, 1.); cap(-.6, .6, -.35, .3, -.02, .16, 2.)
    with placed(at(4.75, 9.6, .15, RIGHT - .35)):
        for z, q in ((.36, .42), (.98, .31), (1.44, .22)): ball(S, snow(), (0, 0, z), q, n=18)
        C = m.gloss((.02, .02, .02), .7); [ball(S, C, p, .028, n=6) for p in ((-.08, -.2, 1.5), (.08, -.2, 1.5), (0, -.31, 1.05), (0, -.32, .9))]; cyl(S, m.gloss((.8, .28, .03), .6), (0, -.2, 1.44), (0, -.42, 1.42), .035, .004, 8); K = m.cloth((.09, .07, .06)); ball(S, K, (0, .02, 1.62), .19, (1.15, .8, .62), n=14)
        torus(S, m.cloth((.6, .06, .05)), (0, 0, 1.24), .23, .055, (0, .1, 1), n=16, k=8); box(S, m.cloth((.6, .06, .05)), (.12, -.28, 1.0), (.11, .04, .42), .015, (-.15, 0, 0)); [tube(S, W, [(s * .26, 0, 1.05), (s * .6, -.05, 1.3), (s * .72, -.08, 1.28)], .016, 5) for s in (-1, 1)]
    for y, s in ((-5.5, 1), (-43, 1)):
        with placed(at(4.9, y, .16, .3)): [box(S, m.wood(RW), (0, k * .17, .3), (.62, .13, .03)) for k in range(6)]; [tube(S, W, [(x, -.25, .02), (x, 1.0, .02), (x, 1.25, .22)], .025, 6) for x in (-.27, .27)]; [box(S, W, (x, k, .15), (.03, .05, .28)) for x in (-.27, .27) for k in (.05, .8)]
    for y in (-28, 14.6):
        for j in range(5):
            for k in range(7 - j): cyl(S, m.wood((.3, .18, .09)), (5.2, y + k * .2 + j * .1, .26 + j * .17), (5.85, y + k * .2 + j * .1, .26 + j * .17), .095, n=8)
    for p in ((-4.55, 9.3, .15), (4.75, -.6, .15), (4.9, .5, .15)): stool(p, col=(.3, .16, .07))
    with placed(at(4.7, -14, .02, -pi / 2)): street.bicycle((0, 0, 0), 0, .1)
def folk():
    M = lambda x, y, yaw, z=.15: at(x, y, z, yaw); wool = dict(kurta=.42); cold = (.42, .25, .15)
    person('vendor', M(-5.62, 12.5, LEFT + .35), cold, (.2, .13, .09), (.12, .11, .1), [((-.27, -.1, 1.14), (-.2, -.36, 1.14)), ((.27, -.08, 1.14), (.18, -.36, 1.1))], hat=('topi', (.12, .1, .09)), beard=True, shawl=(.45, .38, .28), **wool)
    person('talker', M(-4.1, 10.9, pi + .5), (.45, .27, .17), (.28, .05, .07), (.12, .12, .14), [((-.27, -.1, 1.14), (-.14, -.36, 1.2)), ((.27, .0, 1.12), (.27, -.1, .88))], hat=('monkey', (.5, .42, .3)), **wool)
    # Drinks his kahwa on a stool; the shopkeeper across the road; the woman going home with her shawl
    person('sitter', M(-4.55, 9.3, LEFT + .5), (.4, .24, .15), (.1, .15, .24), (.14, .13, .13), [((-.28, -.12, 1.12), (-.16, -.34, 1.2)), ((.28, -.1, 1.1), (.18, -.33, .98))], seat=.48, hat=('topi', (.32, .28, .24)), shawl=(.36, .1, .08), beard=True, hair=(.4, .39, .37))
    person('sitter', M(4.75, -.6, RIGHT + .3), cold, (.32, .26, .18), (.15, .14, .13), [((-.28, -.12, 1.12), (-.16, -.34, 1.2)), ((.28, -.1, 1.1), (.18, -.33, .98))], seat=.48, hat=('monkey', (.14, .2, .16)), shawl=(.2, .14, .1))
    person('talker', M(4.6, .75, RIGHT + 1.9), (.44, .27, .17), (.08, .17, .13), (.3, .27, .22), [((-.27, -.1, 1.14), (-.16, -.36, 1.18)), ((.28, -.06, 1.14), (.3, -.3, 1.06))], hat=('topi', (.1, .09, .08)), beard=True, **wool)
def crowd():
    M = lambda x, y, yaw, z=.15: at(x, y, z, yaw); step = [((-.27, .06, 1.12), (-.24, -.12, .92)), ((.27, -.04, 1.12), (.24, -.2, .98))]; wool = dict(kurta=.42)
    person('idler', M(4.6, -11, .3), (.43, .26, .16), (.33, .07, .08), (.13, .12, .12), step, hat=('monkey', (.1, .12, .18)), **wool); person('porter', M(4.6, -21, RIGHT + 1.3), (.38, .22, .13), (.24, .2, .14), (.2, .18, .15), [((-.3, -.04, 1.5), (-.16, -.03, 1.78)), ((.27, .02, 1.12), (.25, -.1, .88))], hat=('topi', (.3, .27, .22)), **wool)
    n = people.count(); [cyl('people', m.wood((.3, .18, .09)), M(4.6, -21, RIGHT + 1.3) @ V((-.5, -.06 + .13 * (k % 3), 1.84 + .12 * (k // 3))), M(4.6, -21, RIGHT + 1.3) @ V((.5, -.06 + .13 * (k % 3), 1.84 + .12 * (k // 3))), .065, n=7) for k in range(6)]; people.mark(n, 'head')
    person('talker', M(4.5, -30.5, RIGHT - .4), (.42, .25, .16), (.12, .16, .28), (.14, .13, .14), None, hat=('topi', (.14, .12, .1)), **wool); person('idler', M(4.7, -31.8, RIGHT + 2.2), (.45, .28, .18), (.34, .27, .16), (.2, .18, .16), step, hat=('monkey', (.42, .07, .06)), **wool); person('idler', M(-4.9, -15, LEFT - .5), (.42, .25, .16), (.16, .12, .1), (.12, .12, .12), step, hat=('monkey', (.45, .38, .26)), shawl=(.4, .3, .18), **wool)
    people.S = 'people'; people.woman(M(4.45, -46, pi), (.3, .06, .16), (.7, .5, .2), (.12, .05, .08), (.43, .26, .17), False, True)
def build():
    kit.SHEET = SHEET; road(); town(); lake(); on_water(); mountain(); trees(); things(); kit.FINE = .48; folk(); kit.FINE = .24; crowd()
