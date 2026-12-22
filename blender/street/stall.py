"""The chai stall, benches, table and lamp. Positions match web/src/config (layout.ts, characters.ts), so the characters fit.
Preview: blender -b --factory-startup -P stall.py -- out.png [portrait]"""
import bpy, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import *; import mats as m; from mats import N, cached, dark; import street; from street import point
S = 'stall'
L = {
    'desktop': dict(w=1.9, y=1.0, wall=2.2, post=1.85, board=(0, 0, 2048, 463, 2.3, .52, 2.62), menu=(0, 872, 1560, 300, .3), roof=3.12, seller=(1.5, .15), table=(-.95, 1.), bulb=(.62, 2.25),
                    seats=[[(1.43, .83, .48), (1.68, 0, .48), (1.85, -.95, .477)]], cam=((0, -6.6, 2.1), (0, .3, 1.2), 40), side=(1.25, 2.05, 2.02)),
    'portrait': dict(w=1.2, y=1.45, wall=2.6, post=1.35, board=(0, 470, 1500, 395, 1.9, .5, 2.88), menu=(0, 1180, 980, 300, .3), roof=3.3, seller=(1.9, .42), table=(-.8, .75), bulb=(.42, 2.45),
                     seats=[[(.8, .91, .523), (.86, -.15, .442), (.5, -1.55, .378)]], cam=((0, -6.7, 3.6), (0, .2, 1), 54), side=(.8, 2.05, 2.02)),
}

@cached
def boards(c, k=0):
    """Old painted planks, the paint worn through to wood."""
    n = N('boards'); sp = n.new('ShaderNodeSeparateXYZ'); n.set(sp.inputs[0], n.pos)
    wood = n.mix(n.noise(5, (7, 7, .6), detail=10), (.17, .1, .055), (.07, .04, .022))
    tone = n.mix(n.noise(1.1), c, dark(c, .55)); tone = n.mix(n.math('MULTIPLY', n.noise(9, (3, 3, .3), lo=.45, hi=.75), .5), tone, dark(c, .35))
    worn = n.noise(4.2, (2.6, 2.6, .5), detail=14, rough=.75, lo=.585, hi=.615); low = n.math('MULTIPLY', n.ramp(n.z(), .45, .05), n.noise(6, detail=12, lo=.4, hi=.55))
    worn = n.math('MAXIMUM', worn, low); col = n.mix(worn, tone, wood); col = n.mix(n.math('MULTIPLY', n.ramp(n.z(), .3, 0), .7), col, (.04, .03, .022))
    n.bump(n.math('SUBTRACT', n.math('MULTIPLY', n.noise(30, (4, 4, .3)), .3), worn), .5, .004); return n.done(col, n.ramp(worn, 0, 1, .5, .9))
@cached
def tin():
    n = N('tin'); r = n.noise(1.6, (1, .5, 1), detail=12, rough=.7, lo=.47, hi=.62)
    col = n.mix(n.noise(6), (.3, .3, .29), (.16, .16, .16)); col = n.mix(r, col, n.mix(n.noise(9, detail=12), (.2, .065, .02), (.075, .025, .012)))
    n.bump(n.noise(40), .15, .002); return n.done(col, n.ramp(r, 0, 1, .38, .92), .55)
@cached
def steel(): return m.gloss((.52, .51, .48), .24, .92)
@cached
def clear():
    n = N('clear'); n.b.inputs['Transmission Weight'].default_value = 1; n.b.inputs['IOR'].default_value = 1.12; return n.done((.93, .97, .95), .03)
@cached
def art():
    n = N('art'); im = n.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(m.HERE + '/art/stall_signs.png', check_existing=True); uv = n.new('ShaderNodeUVMap', uv_map='src'); n.t.links.new(uv.outputs[0], im.inputs[0])
    chip = n.noise(7, detail=14, rough=.8, lo=.665, hi=.68); col = n.mix(n.math('MULTIPLY', n.noise(2.5, (1, 1, .5), detail=12, lo=.42, hi=.8), .42), im.outputs[0], (.07, .05, .035)); col = n.mix(chip, col, (.12, .06, .035))
    n.bump(chip, .3, .003); n.set(n.b.inputs['Emission Color'], col); n.b.inputs['Emission Strength'].default_value = .12; return n.done(col, .42)
@cached
def tea(): return m.gloss((.36, .15, .045), .12)
@cached
def clay(): return m.gloss((.36, .13, .055), .85)
@cached
def grille():
    n = N('grille'); w = n.new('ShaderNodeTexChecker'); n.set(w.inputs[0], n.pos); w.inputs['Scale'].default_value = 230; n.set(w.inputs[1], (.3, .2, .09)); n.set(w.inputs[2], (.1, .06, .03)); return n.done(w.outputs[0], .9)

def sign(c, w, h, px, rot=(0, 0, 0)):
    o = panel(S, art(), c, w, h, px[:4], rot); uv = o.data.uv_layers['src'].uv
    for u in uv: u.vector = (u.vector[0] * 1024 / 2048, 1 - (1 - u.vector[1]) * 2016 / 1536)
    M = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4(); box(S, m.wood((.13, .07, .035)), (0, .016, 0), (w + .03, .028, h + .03), .006, M=M)
def lathe(mat, c, prof, n=22):
    """Turned shape from (radius, height) pairs."""
    k = len(prof) - 1
    def f(u, v): i = min(k - 1, int(v * k)); t = v * k - i; r = prof[i][0] * (1 - t) + prof[i + 1][0] * t; z = prof[i][1] * (1 - t) + prof[i + 1][1] * t; return (c[0] + r * math.cos(u * 6.28318), c[1] + r * math.sin(u * 6.28318), c[2] + z)
    o = grid(S, mat, f, n, k); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def tumbler(c, full=True):
    lathe(clear(), c, [(0, 0), (.034, 0), (.036, .012), (.045, .13), (.042, .13), (.033, .014), (0, .014)])
    if full: lathe(tea(), c, [(0, .015), (.032, .015), (.0385, .088), (0, .09)])
def kulhad(c, k=1.):
    lathe(clay(), c, [(0, 0), (.032 * k, 0), (.038 * k, .03 * k), (.036 * k, .05 * k), (.05 * k, .1 * k), (.052 * k, .11 * k), (.046 * k, .11 * k), (.034 * k, .05 * k), (0, .03 * k)])
def jar(c, kind, r=.09, h=.22, lid=(.5, .03, .02)):
    """Glass barni with biscuits, rusk, sweets or tea leaves."""
    lathe(clear(), c, [(0, 0), (r * .94, 0), (r, .012), (r, h * .84), (r * .78, h), (r * .74, h), (r * .95, h * .83), (r * .95, .016), (0, .014)], 28)
    lathe(m.gloss(lid, .3), (c[0], c[1], c[2] + h), [(r * .8, -.012), (r * .84, 0), (r * .84, .035), (r * .74, .045), (0, .047)], 28); q = r * .86
    if kind == 'biscuit':
        for a in range(5):
            for k in range(9): t = a * 1.256; d = q * .56; cyl(S, m.gloss((.5, .27, .09), .7), (c[0] + d * math.cos(t), c[1] + d * math.sin(t), c[2] + .02 + k * .0175), (c[0] + d * math.cos(t) + R.uniform(-.002, .002), c[1] + d * math.sin(t), c[2] + .034 + k * .0175), q * .42, n=10)
    elif kind == 'rusk':
        for k in range(9):
            for a in (-1, 0, 1): box(S, m.gloss((.56, .3, .11), .85), (c[0] + a * q * .56, c[1] + R.uniform(-.008, .008), c[2] + .026 + k * .018), (q * .5, q * 1.2, .014), .003, (0, 0, R.uniform(-.12, .12)))
    elif kind == 'sweets':
        cols = [(.6, .03, .03), (.75, .4, .02), (.05, .35, .1), (.65, .1, .3), (.7, .62, .1)]
        for k in range(110):
            a = R.random() * 6.28; d = q * R.random() ** .5 * .92; ball(S, m.gloss(R.choice(cols), .2), (c[0] + d * math.cos(a), c[1] + d * math.sin(a), c[2] + .024 + R.random() * h * .62), .0125, n=6)
    else: lathe(m.gloss(dict(tea=(.045, .02, .01), sugar=(.75, .73, .68), masala=(.4, .16, .03))[kind], .9), c, [(0, .016), (q, .016), (q, h * .62), (q * .5, h * .67), (0, h * .7)], 24)
def garland(a, b, sag, n, seed=1):
    """Marigolds on a string."""
    r = random.Random(seed); A, B = V(a), V(b)
    for i in range(n):
        t = (i + .5) / n; p = A.lerp(B, t); p.z -= sag * 4 * t * (1 - t); c = (.8, .27, .01) if i % 7 else (.72, .5, .03); s = r.uniform(.021, .026)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=s)
        for v in bm.verts: v.co *= r.uniform(.8, 1.12)
        bmesh.ops.scale(bm, vec=(1, 1, .8), verts=bm.verts); add(from_bm(bm), m.cloth(c), S, Matrix.Translation(p))
def radio(c, small):
    x, y, z = c; W = m.wood((.3, .13, .045)); G = m.gloss((.62, .45, .16), .25, .9)
    box(S, W, (x, y, z), (.42, .15, .25), .028, seg=4); box(S, grille(), (x - .075, y - .077, z + .012), (.2, .006, .17), .004); box(S, G, (x - .075, y - .075, z + .012), (.212, .004, .182), .003)
    for k in range(5): box(S, W, (x - .145 + k * .035, y - .081, z + .012), (.005, .006, .17), .001)
    box(S, m.glow((1, .62, .22), 1.1), (x + .105, y - .077, z + .055), (.13, .005, .055)); box(S, G, (x + .105, y - .075, z + .055), (.145, .004, .07), .003); box(S, m.gloss((.4, .02, .01), .3), (x + .09, y - .081, z + .055), (.004, .004, .05))
    for k in range(9): box(S, m.gloss((.03, .02, .01), .5), (x + .05 + k * .0135, y - .0805, z + .066), (.002, .002, .012 if k % 2 else .02))
    for dx in (.062, .148): cyl(S, m.gloss((.05, .025, .012), .3), (x + dx, y - .075, z - .045), (x + dx, y - .1, z - .045), .026, .023, 20); cyl(S, G, (x + dx, y - .1, z - .045), (x + dx, y - .102, z - .045), .017, n=16)
    base, lean, ln = (.02, .08, .36) if small else (.15, .4, .52); p = V((x + base, y, z + .125)); d = V((math.sin(lean), 0, math.cos(lean)))
    for k in range(4): cyl(S, steel(), p + d * ln * k / 4, p + d * ln * (k + 1) / 4, .0085 - k * .0017, n=10)
    ball(S, steel(), p + d * ln, .012, n=10)
def bench(seats, side):
    W = m.wood((.27, .15, .075)); D = m.wood((.15, .08, .04)); pts = [V((side * x, y, z)) for x, y, z in seats]
    for a, b in zip(pts, pts[1:]):
        d = b - a; ln = d.length; u = d.normalized(); X = u.cross(V((0, 0, 1))).normalized(); Z = X.cross(u); M = Matrix.Translation((a + b) / 2) @ Matrix((X, u, Z)).transposed().to_4x4()
        for k, o in enumerate((-.143, 0, .143)): box(S, W, (o, R.uniform(-.012, .012), -.02 - .002 * k), (.136, ln + .34, .036), .007, (0, R.uniform(-.008, .008), 0), M)
        for e in (-.32, .32): box(S, D, (0, e * ln, -.055), (.38, .05, .035), .005, M=M)
        for s in (-1, 1): box(S, D, (s * .17, 0, -.075), (.025, ln + .1, .055), .004, M=M)
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, 2)] - pts[max(i - 1, 0)]).normalized(); X = V((-d.y, d.x, 0)).normalized()
        for s in (-1, 1): cyl(S, D, (p.x + X.x * s * .19, p.y + X.y * s * .19, 0), (p.x + X.x * s * .14, p.y + X.y * s * .14, p.z - .05), .026, .03, 8)
        cyl(S, D, (p.x - X.x * .17, p.y - X.y * .17, .14), (p.x + X.x * .17, p.y + X.y * .17, .14), .016, n=6)
def lamp():
    P = m.paint((.05, .075, .09), .6); x, y = -3.3, 1.6
    cyl(S, m.concrete(.24), (x, y, 0), (x, y, .16), .17, .13, 16); cyl(S, P, (x, y, .1), (x, y, .7), .05, .045, 14); cyl(S, P, (x, y, .7), (x, y, 2.7), .034, .027, 14); torus(S, P, (x, y, .7), .046, .01, (0, 0, 1), n=18, k=6)
    tube(S, P, [(x + .21 * (1 - math.cos(a)), y, 2.7 + .34 * math.sin(a)) for a in [k * math.pi / 14 for k in range(8)]] + [(x + .42, y, 3.02)], .021, 8)
    lathe(m.paint((.06, .1, .1), .4), (-2.88, y, 2.9), [(.03, .13), (.04, .1), (.12, .06), (.16, .015), (.15, .01), (.1, .05), (0, .07)], 26); ball(S, m.glow((.8, .82, .82), .3 if street.MODE == 'winter' else 9), (-2.88, y, 2.9), .07, (1, 1, 1.15), n=18)

def build(name):
    l = L[name]; phone = name == 'portrait'; w, cy, wall, post = l['w'], l['y'], l['wall'], l['post']; h = w / 2; front = cy - .21; TEAL = (.035, .19, .17); D = m.wood((.13, .068, .032)); rng = random.Random(3)
    # Counter: framed boards, a steel worktop and a kick plate
    k = round(w / .118)
    for i in range(k):
        b = w / k; box(S, boards(tuple(c * rng.uniform(.8, 1.15) for c in TEAL)), (-h + (i + .5) * b, front + .014, .45), (b - .006, .028, .86), .005)
    box(S, m.wood((.06, .035, .02)), (0, cy + .03, .45), (w - .03, .37, .88))
    for s in (-1, 1): box(S, D, (s * (h - .022), front - .012, .45), (.055, .035, .9), .008); box(S, boards(TEAL, 1), (s * (h - .01), cy, .45), (.022, .41, .86), .004)
    for z in (.875, .045): box(S, D, (0, front - .014, z), (w, .034, .07), .008)
    box(S, D, (0, cy, .925), (w + .1, .5, .036), .008); box(S, steel(), (0, cy, .951), (w + .12, .52, .018), .006); box(S, steel(), (0, cy - .257, .925), (w + .12, .006, .062), .002)
    for i in range(int(w / .16)): cyl(S, steel(), (-h + .1 + i * .16, cy - .26, .925), (-h + .1 + i * .16, cy - .265, .925), .008, n=8)
    mx, my, mw, mh, H = l['menu']; sign((0, front - .036, .55), w * .82, H, l['menu'])
    # Stove: blackened case, brass burner, iron pan stand
    sx, sy = h - (.14 if phone else .17), cy - .09; K = m.gloss((.02, .019, .018), .55, .3)
    box(S, K, (sx, sy, 1.0), (.34, .34, .068), .012); torus(S, m.gloss((.4, .22, .06), .4, .8), (sx, sy, 1.04), .062, .014, (0, 0, 1), n=26, k=8); torus(S, m.glow((1, .3, .06), 5), (sx, sy, 1.046), .083, .006, (0, 0, 1), n=26, k=5)
    for a in range(4): q = a * math.pi / 2 + .785; box(S, K, (sx + .1 * math.cos(q), sy + .1 * math.sin(q), 1.044), (.11, .012, .016), .003, (0, 0, q))
    torus(S, K, (sx, sy, 1.048), .15, .007, (0, 0, 1), n=30, k=6); cyl(S, steel(), (sx + .1, sy - .17, 1.0), (sx + .1, sy - .195, 1.0), .02, n=14); point((sx, sy, 1.09), 1.6, (1, .36, .08), .05)
    # Things on the counter
    T = .96; gx = .14 if phone else .305; gy = (cy - .24 + .13) if phone else 1.072
    for s in (-.06, .06): tumbler((gx + s, gy, T))
    jar((.14 - h, cy, T), 'biscuit', lid=(.5, .03, .02))
    if not phone: jar((.36 - h, cy + .04, T), 'rusk', lid=(.03, .12, .32))
    ky = cy - .24 + .07; box(S, steel(), (.23 - h, ky, T + .004), (.36, .13, .008), .003)
    for dx in (0, .11, .22): kulhad((.12 - h + dx, ky, T + .008))
    # Posts, back wall of old boards and tin, floor behind the counter
    for s in (-1, 1):
        cyl(S, D, (s * post, wall - .25, 0), (s * post, wall - .25, l['roof'] + .02), .05, .043, 10); cyl(S, D, (s * post, wall - .85, l['roof'] - .1), (s * post, wall + .1, l['roof'] - .02), .03, n=8); cyl(S, D, (s * post, wall - .25, 2.75), (s * (post - .3), wall - .25, l['roof'] - .03), .022, n=8)
    n = round(post * 2 / .17)
    for i in range(n):
        b = post * 2 / n; c = tuple(q * rng.uniform(.72, 1.2) for q in ((.085, .17, .2) if rng.random() > .12 else (.22, .13, .07))); box(S, boards(c), (-post + (i + .5) * b, wall + .03 + rng.uniform(-.006, .006), 1.4 + rng.uniform(-.015, .015)), (b - .007, .03, 2.8), .004)
    for z in (.5, 2.72): box(S, D, (0, wall + .005, z), (post * 2, .03, .07), .006)
    box(S, D, (0, wall + .08, 1.4), (post * 2, .02, 2.8)); sy_, st = l['seller']; box(S, m.concrete(.2), (0, sy_, st / 2), (.9, .55, st), .015)
    # Tin roof on purlins, with a scalloped cloth edge
    rz = l['roof']; ry = wall - .4; W2 = post + .2; slope = lambda y: rz + (y - ry) * .141
    grid(S, tin(), lambda u, v: (-W2 + 2 * W2 * u, ry - .58 + 1.16 * v, slope(ry - .58 + 1.16 * v) + .016 * math.sin(u * W2 * 2 * 6.283 / .085)), int(W2 * 2 / .085 * 8), 6, thick=.004)
    for y in (ry - .52, ry, ry + .5): box(S, D, (0, y, slope(y) - .045), (W2 * 2 - .04, .045, .05), .006)
    vh = .07 if phone else .15; ys = ry - .575; z0 = slope(ys) - .02
    for i, c in enumerate([(.5, .03, .02), (.68, .4, .04)]):
        q = round(W2 * 2 / .2)
        for j in range(i, q, 2):
            x0 = -W2 + j * W2 * 2 / q; bw = W2 * 2 / q; grid(S, m.cloth(c), lambda u, v: (x0 + u * bw, ys - .012 * math.sin((x0 + u * bw) * 9) * v, z0 - v * vh * (.72 + .28 * math.sin(math.pi * u))), 8, 5)
    # Signboard with marigolds, and two lamps' worth of small signs
    px = l['board']; bw, bh, bz = px[4:]; by = wall - .3; sign((0, by, bz), bw, bh, px)
    for s in (-1, 1): cyl(S, D, (s * bw * .42, by + .03, bz + bh / 2), (s * bw * .42, by + .03, rz - .06), .012, n=6)
    for s in (-1, 1): garland((s * bw / 2, by - .03, bz - bh / 2 + .01), (0, by - .03, bz - bh / 2 + .01), .07, round(bw * 12), 2 + s); garland((s * bw / 2, by - .03, bz + bh / 2), (s * bw / 2, by - .03, bz - bh / 2 - .17), 0, 15, 5 + s)
    dx, z1, z2 = l['side']; sign((-dx, wall - .035, z1), .56, .42, (1000, 1180, 460, 345), (0, -.05, 0)); sign((dx, wall - .035, z2), .56, .42, (1570, 872, 460, 345), (0, .06, 0))
    if not phone: sign((-.78, wall - .02, 1.98), .25, .36, (1510, 470, 270, 390), (0, .02, 0))
    # Shelf and what stands on it
    shy = wall - .08; box(S, D, (0, shy, 1.5), (post * 1.8, .22, .036), .006)
    for x in (-post * .75, -post * .25, post * .25, post * .75): tube(S, m.paint((.05, .05, .05), .7), [(x, shy - .08, 1.48), (x, shy + .09, 1.3)], .009, 6)
    f = .85 if phone else 1; kinds = ['masala', 'tea', 'sweets', 'biscuit', 'sugar', 'rusk']; lids = [(.5, .03, .02), (.04, .13, .3), (.5, .03, .02), (.62, .4, .04), (.04, .13, .3), (.5, .03, .02)]
    for i, x in enumerate([-1.3, -1.07, -.84] + ([.9, 1.08, 1.3] if phone else [.93, 1.16, 1.4])): jar((x * f, shy, 1.52), kinds[i], .088, .215, lids[i])
    for x, c in ((-1.52, 1790),) if not phone else (): box(S, m.gloss((.05, .2, .08), .35), (x, shy, 1.63), (.17, .13, .22), .008); sign((x, shy - .072, 1.63), .15, .16, (1790, 470, 250, 190))
    if not phone:
        for x, kz in ((-.58, 0), (-.47, 0), (-.525, 1)): kulhad((x, shy - .02, 1.52 + kz * .105), 1)
    radio((.45 if phone else .55, wall - .1, 1.645), phone)
    # Sachet strips and a lemon-chilli charm hanging at the corners
    for s in (-1, 1):
        for k in range(3):
            x = s * (post - .12 - k * .1); c = [(.55, .04, .03), (.06, .28, .1), (.7, .45, .03), (.08, .15, .45)][(k + (s > 0)) % 4]; tube(S, m.gloss((.3, .3, .3), .5), [(x, ry - .4, slope(ry - .4) - .06), (x, ry - .4, 2.82)], .002, 4)
            for j in range(3 + k % 2): box(S, m.gloss(c, .16, .25), (x, ry - .4, 2.77 - j * .095), (.075, .009, .09), .002, (rng.uniform(-.15, .15), 0, rng.uniform(-.3, .3)))
    cx = post - .02; yq = wall - .34; tube(S, m.gloss((.02, .02, .02), .5), [(cx, yq, 2.45), (cx, yq, 2.02)], .003, 4); ball(S, m.gloss((.72, .6, .06), .35), (cx, yq, 2.05), .03, (1, 1, 1.15), n=12)
    for k in range(6): a = k * 1.05; cyl(S, m.gloss((.05, .26, .03), .3), (cx, yq, 2.12 + k * .035), (cx + .07 * math.cos(a), yq + .04 * math.sin(a), 2.09 + k * .035), .009, .002, 7)
    # Bulb on a wire
    bx, bz_ = l['bulb']; yb = cy - .1; tube(S, m.gloss((.012, .012, .012), .5), [(bx, yb, bz_ + .13), (bx + .01, yb + .1, bz_ + .4), (bx, ry - .3, slope(ry - .3) - .07)], .005, 5); cyl(S, m.gloss((.03, .025, .02), .4), (bx, yb, bz_ + .06), (bx, yb, bz_ + .14), .022, .017, 12)
    ball(S, m.glow((1, .72, .36), 16), (bx, yb, bz_), .055, (1, 1, 1.2), n=20); point((bx, yb - .12, bz_ - .05), 34, (1, .64, .3), .06)
    for s in (-1, 1): bench(l['seats'][0], -s)
    ty, k = l['table']; tr = .34 * k; H = .62   # the top's height
    lathe(m.wood((.3, .16, .075)), (0, ty, 0), [(0, H - .038), (tr * .97, H - .038), (tr, H - .03), (tr, H - .008), (tr * .98, H), (0, H)], 40); cyl(S, D, (0, ty, .03), (0, ty, H - .04), .042, .034, 14); torus(S, D, (0, ty, H - .06), .09, .02, (0, 0, 1), n=20, k=6)
    for a in range(3): q = a * 2.094 + .5; box(S, D, (.13 * math.cos(q), ty + .13 * math.sin(q), .025), (.27, .05, .05), .01, (0, 0, q))
    tumbler((-.1 * k, ty - .05, H)); kulhad((.12 * k, ty + .04, H))
    if not phone: lamp()
    if street.MODE == 'rain': tarp(phone, rz, ry - .56)

# Rain only: a sheet over each bench, open down the middle. Edges match TARP in web/src/config/scenes.ts.
TARP = {False: dict(inner=.6, outer=2.8, front=-1.9, high=3.14, low=2.8), True: dict(inner=.34, outer=1.42, front=-1.9, high=3.98, low=3.72)}
@cached
def plastic():
    """Blue tarpaulin: woven, creased where it was folded, and letting a little light through."""
    n = N('plastic'); fade = n.noise(1.3, detail=8); col = n.mix(fade, (.016, .1, .32), (.03, .17, .42)); col = n.mix(n.math('MULTIPLY', n.noise(4, detail=12, lo=.55, hi=.75), .5), col, (.07, .075, .07))
    p = n.new('ShaderNodeSeparateXYZ'); n.set(p.inputs[0], n.pos); fold = 0
    for k in (0, 1): s = n.math('ABSOLUTE', n.math('SUBTRACT', n.math('FRACT', n.math('DIVIDE', p.outputs[k], .52)), .5)); fold = n.math('MAXIMUM', fold, n.ramp(s, .03, 0))
    n.bump(n.math('ADD', n.math('MULTIPLY', fold, .8), n.noise(7, detail=6)), .45, .012); m_ = n.done(n.mix(n.math('MULTIPLY', fold, .25), col, (.2, .32, .5)), .34)
    t = n.new('ShaderNodeBsdfTranslucent'); n.set(t.inputs[0], (.05, .24, .6)); x = n.new('ShaderNodeMixShader'); x.inputs[0].default_value = .38; n.t.links.new(n.b.outputs[0], x.inputs[1]); n.t.links.new(t.outputs[0], x.inputs[2]); n.t.links.new(x.outputs[0], n.out.inputs[0]); return m_
def tarp(phone, rz, back):
    T = 'tarp'; t = TARP[phone]; inn, out, y1, hi, lo = (t[k] for k in ('inner', 'outer', 'front', 'high', 'low')); B = m.wood((.3, .2, .08)); rope = m.gloss((.55, .5, .4), .8); r0 = rz - .03; r1 = r0 - .07; pole = out + .05; bar = hi + .06
    for s in (-1, 1):
        def at(u, v):   # u: inner to outer edge, v: stall to front. It sags between its corners and pulls tight at them
            x = inn + (out - inn) * u; y = back + (y1 - back) * v; edge = 4 * u * (1 - u); far = 4 * v * (1 - v); z = (r0 + (r1 - r0) * u) * (1 - v) + (hi + (lo - hi) * u) * v
            return (s * (x - .07 * far * (u - .5) * 2), y + .06 * edge * (1 if v > .5 else 0) * (2 * v - 1), z - .09 * edge * far - .035 * (edge + far) * .5 + .012 * math.sin(u * 23 + v * 5 + s) * far + .01 * math.sin(v * 31 + u * 7) * edge)
        grid(T, plastic(), at, 40, 48).data.flip_normals();   # we see it from below
        hem = [at(0, k / 30) for k in range(31)] + [at(k / 24, 1) for k in range(1, 25)] + [at(1, 1 - k / 30) for k in range(1, 31)]; tube(T, m.gloss((.012, .06, .2), .4), hem, .011, 5)
        cyl(T, B, (s * pole, y1 - .03, 0), (s * pole, y1 - .03, bar + .12), .034, .028, 10)
        for z in [.45 + .5 * k for k in range(int((bar - .3) / .5))]: torus(T, B, (s * pole, y1 - .03, z), .031, .007, (0, 0, 1), n=14, k=6)
        for u, end in ((1, (s * pole, y1 - .03, lo + .05)), (0, (s * (inn - .02), y1 - .03, bar - .02)), (.5, (s * (inn + out) / 2, y1 - .03, bar - .02))): a = V(at(u, 1)); tube(T, rope, [tuple(a), tuple(a.lerp(V(end), .5)), end], .006, 5); torus(T, rope, tuple(V(at(u, .985))), .02, .005, (0, 0, 1), n=12, k=5)
        for z in (lo + .05, bar): torus(T, rope, (s * pole, y1 - .03, z), .036, .011, (0, 0, 1), n=14, k=6)
        for u in (0, .5, 1): a = V(at(u, 0)); tube(T, rope, [tuple(a), (a.x, a.y + .1, rz - .02)], .006, 5)
    cyl(T, B, (-pole - .15, y1 - .03, bar), (pole + .15, y1 - .03, bar), .026, .022, 10)

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; name = 'portrait' if 'portrait' in a else 'desktop'; street.MODE = next((k for k in ('rain', 'winter') if k in a), 'night'); street.build(proxy=False); build(name); street.camera(name == 'portrait'); street.cycles(32); sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = (560, 1210) if name == 'portrait' else (1280, 800); sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .6; sc.render.filepath = a[0]; bpy.ops.render.render(write_still=True)
