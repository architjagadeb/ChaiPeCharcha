"""Lucknow on a golden evening: a bazaar of carved havelis, a gateway across it, and the Rumi Darwaza, which the auto drives through into the tunnel.
The auto halts at y 0; the gate's front stands at GATE and the tunnel begins inside it, at y 55."""
from kit import *; import kit, tonga
def use(set_): global S; S = set_; kit.use(set_); tonga.use(set_)
START, END = -67, 54
SHEET = ('lucknow', 3692)
def fall(y): return 0.
EXPOSURE, LOOK = .75, 'AgX - Medium High Contrast'
SKY = ((.50, .60, .82), .55)
SUN = (V((-.34, -.85, .5)), 6.2, (1, .69, .36), .03)
FRONT, TOP, GATE = 6.15, 19.5, 49.5

# ---------------------------------------------------------------- materials
@cached
def lime(c, age=.5):
    """Old lime plaster: soft patches, and dark streaks where the rain runs down."""
    n = N('lime'); col = n.mix(n.noise(.45, detail=12), c, tuple(q * k for q, k in zip(c, (.8, .7, .58)))); col = n.mix(n.math('MULTIPLY', n.noise(1.3, (3, 3, .1), lo=.5, hi=.78), age), col, dark(c, .22)); col = n.mix(n.math('MULTIPLY', n.noise(5, detail=12, lo=.55, hi=.75), age * .6), col, dark(c, .45)); n.bump(n.noise(9, detail=12), .35, .02); return n.done(col, .88)
@cached
def lakhauri():
    """The thin old bricks of Awadh, with plaster still on them in places."""
    n = N('lakh'); br = n.new('ShaderNodeTexBrick'); mp = n.new('ShaderNodeCombineXYZ'); sp = n.new('ShaderNodeSeparateXYZ'); n.set(sp.inputs[0], n.pos); n.set(mp.inputs[0], n.math('ADD', sp.outputs[0], sp.outputs[1])); n.set(mp.inputs[1], sp.outputs[2]); n.set(br.inputs['Vector'], mp.outputs[0])
    br.inputs['Scale'].default_value = 4.; br.inputs['Mortar Size'].default_value = .012; br.inputs['Row Height'].default_value = .2; n.set(br.inputs['Color1'], (.4, .16, .085)); n.set(br.inputs['Color2'], (.3, .11, .06)); n.set(br.inputs['Mortar'], (.4, .32, .22))
    left = n.noise(.55, detail=14, rough=.7, lo=.53, hi=.57); col = n.mix(left, br.outputs[0], (.56, .44, .27)); col = n.mix(n.math('MULTIPLY', n.noise(1.2, (3, 3, .12), lo=.5, hi=.76), .55), col, (.07, .045, .03)); n.bump(n.math('ADD', n.math('SUBTRACT', 1, br.outputs[1]), left), .4, .02); return n.done(col, .9)
@cached
def chikan(c):
    """Fine cloth with white needlework."""
    n = N('chikan'); v = n.new('ShaderNodeTexVoronoi'); n.set(v.inputs['Vector'], n.pos); v.inputs['Scale'].default_value = 17.; return n.done(n.mix(n.ramp(v.outputs[0], .34, .26), c, (.8, .78, .72)), .9)
def cobble(): return tiles((.36, .25, .17), (.28, .19, .13), 3.4, .88)

# ---------------------------------------------------------------- arches. A curve is a list of (x, z) from the left foot over the top to the right foot
def lin(a, b, n): return [a + (b - a) * k / n for k in range(n + 1)]
def arch(hw, spring, apex, n=20, base=0., nv=2, point=.18):
    """A pointed arch. n counts the steps of its curved part and is even."""
    out = [(-hw, base + (spring - base) * k / nv) for k in range(nv)]
    for k in range(n + 1): q = abs(cos(pi * k / n)); out.append((-hw * cos(pi * k / n), spring + (apex - spring) * ((1 - point) * max(0, 1 - q ** 2.6) ** .8 + point * (1 - q))))
    return out + [(hw, spring - (spring - base) * k / nv) for k in range(1, nv + 1)]
def cusped(hw, spring, apex, lobes=5, depth=.1, per=4, base=0., nv=2, point=.18):
    """The same with a scalloped edge."""
    n = lobes * per; c = arch(hw, spring, apex, n, base, nv, point); out = []
    for i, (x, z) in enumerate(c):
        k = i - nv
        if 0 <= k <= n: d = V((-x, spring - z)); L = d.length or 1; d *= depth * (1 - abs(sin(pi * k / per)) ** .6) / L; x, z = x + d.x, z + d.y
        out.append((x, z))
    return out
def frame(w, h, spring, n, base=0., nv=2):
    """A rectangle with as many points as an arch, so that a wall can be drawn between them."""
    c = [(-w / 2, base + (spring - base) * k / nv) for k in range(nv)]; q = []
    for k in range(n + 1): a = pi * k / n; t = min(w / 2 / max(abs(cos(a)), 1e-6), (h - spring) / max(sin(a), 1e-6)); q.append((-t * cos(a), spring + t * sin(a)))
    for s in (-1, 1): i = min(range(n + 1), key=lambda i: (q[i][0] - s * w / 2) ** 2 + (q[i][1] - h) ** 2); q[i] = (s * w / 2, h)
    return c + q + [(w / 2, spring - (spring - base) * k / nv) for k in range(1, nv + 1)]
def skin(mat, rows, eye=None, out=None, smooth=False, M=None):
    """A sheet through rows of points that shows its front to `eye`, or away from `out`."""
    bm = bmesh.new(); vs = [[bm.verts.new(p) for p in r] for r in rows]
    for a, b in zip(vs, vs[1:]):
        for i in range(len(a) - 1): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    global _k; me = bpy.data.meshes.new('skin'); bm.to_mesh(me); bm.free(); t = V(eye or out); s = sum((t - p.center).normalized().dot(p.normal) * p.area for p in me.polygons)
    if (s < 0) == bool(eye): me.flip_normals()
    return add(me, mat, S, M, smooth)
at_y = lambda c, y, x=0., z=0.: [(p[0] + x, y, p[1] + z) for p in c]
def loft(mat, A, ya, B, yb, x=0., z=0., eye=None, M=None, smooth=False): return skin(mat, [at_y(A, ya, x, z), at_y(B, yb, x, z)], eye or (x, min(ya, yb) - 40, z + 2), M=M, smooth=smooth)
def bay(mat, x, z, w, h, hw, spring, apex, y=0., d=.25, lobes=5, depth=.08, trim=None, back=None, M=None, per=3):
    """A piece of wall with an arched opening."""
    n = lobes * per if lobes else 14; C = cusped(hw, spring, apex, lobes, depth, per) if lobes else arch(hw, spring, apex, n); loft(mat, frame(w, h, spring, n), y, C, y, x, z, M=M); loft(mat, C, y, C, y + d, x, z, (x, y + d / 2, z + spring * .8), M)
    if trim: t = hw * .13; O = arch(hw + t, spring, apex + t * 1.3, n); Q = arch(hw + .02, spring, apex + .03, n); loft(trim, O, y - .05, Q, y - .05, x, z, M=M); skin(trim, [at_y(O, y - .05, x, z), at_y(O, y, x, z)], out=(x, y, z + spring * .8), M=M)
    if back: box(S, back, (x, y + d + .03, z + apex / 2), (2 * hw + .1, .05, apex + .05), 0, M=M)
def revolve(mat, prof, c, n=16, ribs=0, amp=0., M=None):
    prof = list(prof); return skin(mat, [[(c[0] + r * (1 + amp * cos(ribs * a)) * cos(a), c[1] + r * (1 + amp * cos(ribs * a)) * sin(a), c[2] + z) for a in [2 * pi * k / n for k in range(n + 1)]] for r, z in prof], out=(c[0], c[1], c[2] + sum(z for _, z in prof) / len(prof)), smooth=True, M=M)
ONION = [(1, 0), (1.09, .14), (1.1, .3), (1., .5), (.78, .68), (.47, .83), (.19, .94), (.05, 1.02)]
def onion(mat, c, r, h, n=20, gold=True):
    revolve(mat, [(a * r, b * h) for a, b in ONION], c, n, n // 2, .035); G = m.gloss((.75, .5, .13), .25, .9) if gold else mat; z = c[2] + h; [ball(S, G, (c[0], c[1], z + r * q), r * k, n=6) for q, k in ((.06, .13), (.26, .09), (.42, .06))]; cyl(S, G, (c[0], c[1], z), (c[0], c[1], z + r * .8), r * .035, .004, 5)
def chhatri(x, y, z, r, mat, h=1.7, n=8, cusp=True):
    """A small open pavilion under a dome, r its radius."""
    cyl(S, mat, (x, y, z), (x, y, z + .16 * r), r * 1.16, r * 1.1, n); H = h * r
    for k in range(n):
        a = 2 * pi * (k + .5) / n; p = V((x + r * .92 * cos(a), y + r * .92 * sin(a), z + .16 * r)); cyl(S, mat, p, p + V((0, 0, H)), .085 * r, .07 * r, 6)
        b = 2 * pi * k / n + pi / n * 2; w = 2 * r * .92 * sin(pi / n); bay(mat, 0, 0, w, H * .42, w * .42, H * .05, H * .34, 0, .08 * r, 3, .05 * r, M=Matrix.Translation((x + r * .92 * cos(pi / n) * cos(b), y + r * .92 * cos(pi / n) * sin(b), z + .16 * r + H * .6)) @ Matrix.Rotation(b + pi / 2, 4, 'Z'), per=2)
    z += .16 * r + H; cyl(S, mat, (x, y, z - .05 * r), (x, y, z + .16 * r), r * 1.5, r * 1.12, n * 2); cyl(S, mat, (x, y, z + .14 * r), (x, y, z + .36 * r), r * .95, r * .9, n * 2); onion(mat, (x, y, z + .34 * r), r * .88, r * 1.15)
def petal(mat, x, y, z, w, h): arched(mat, x, z, w, h, y + .06, .8, .1, 6)
def fishes(mat, x, y, z, k):
    """The twin fish of Awadh's gateways, nose to nose under a small crown."""
    for s in (-1, 1):
        mid = lambda t: V((s * (.1 + .95 * sin(t * 1.9) * .8 + .12), .0 + .95 * (1 - t) - .28 * sin(t * pi)))
        w = lambda t: .17 * sin(pi * min(1, t * .93 + .06)) ** .65; L_, R_ = [], []
        for i in range(15): t = i / 14; p = mid(t); d = (mid(min(1, t + .02)) - mid(max(0, t - .02))).normalized(); q = V((-d.y, d.x)); L_.append(p + q * w(t)); R_.append(p - q * w(t))
        d = (mid(1) - mid(.96)).normalized(); q = V((-d.y, d.x)); e = mid(1); tail = [e + d * .3 + q * .27, e + d * .16, e + d * .3 - q * .27]; prism(S, mat, [(x + k * p.x, z + k * p.y) for p in L_ + tail + R_[::-1]], y - .1 * k, y, 0)
        p = mid(.12); ball(S, mat, (x + k * p.x, y - .1 * k, z + k * p.y), .045 * k, n=8); [ball(S, mat, (x + k * mid(t).x, y - .09 * k, z + k * mid(t).y), .1 * k, (1, .4, 1), n=8) for t in (.35, .52, .68)]
    revolve(mat, [(a * .16 * k, b * .3 * k) for a, b in ONION], (x, y - .04, z + .98 * k), 12)

# ---------------------------------------------------------------- shops
def rows_(iw, z0, n, step, f, y=1.7):
    M_ = m.wood((.24, .12, .055))
    for j in range(n):
        z = z0 + j * .4; box(S, M_, (0, y, z), (iw - .1, .3, .03))
        for k in range(int((iw - .2) / step)): f(-iw / 2 + .16 + k * step, y - .05, z + .015, j, k)
def kurta(c, x, y, z, k=1., turn_=0.):
    q = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn_, 4, 'Z'); C = chikan(c); grid(S, C, lambda u, v: ((.17 + .1 * v ** .7) * (2 * u - 1) * k, .03 * sin(u * 11 + x * 9) * v - .02, -1.12 * v * k), 8, 3, q)
    for s in (-1, 1): grid(S, C, lambda u, v: (s * (.15 + .3 * v) * k, -.02 + .05 * (u - .5), (-.02 - .5 * v - .17 * (1 - u) * (1 - .3 * v)) * k), 2, 3, q)
    tube(S, IRON(), [(-.16 * k, 0, 0), (0, 0, .07), (.16 * k, 0, 0)], .008, 4, q); box(S, m.cloth((.72, .7, .62)), (0, -.035, -.16 * k), (.05, .01, .26 * k), 0, M=q)
PASTEL = [(.72, .7, .64), (.62, .42, .42), (.42, .56, .56), (.7, .62, .36), (.5, .44, .62), (.45, .58, .4), (.72, .7, .64), (.66, .5, .34)]
def chikan_shop(iw, seed):
    lamp_in(0, iw, 2.95, (1, .9, .74), 150); n = int(iw / .56)
    for j, (y, z) in enumerate(((.05, 2.72), (.75, 2.9))): cyl(S, IRON(), (-iw / 2, y, z + .07), (iw / 2, y, z + .07), .012, n=5); [kurta(PASTEL[(k * 3 + j + seed) % 8], -iw / 2 + .34 + k * (iw - .4) / n, y, z, (1.12 if j == 0 else 1.) * (1, .86, 1.04, .93)[(k + seed) % 4], .16 * sin(k * 2.3 + seed)) for k in range(n)]
    rows_(iw, .55, 6, .42, lambda x, y, z, j, k: [box(S, chikan(PASTEL[(k + j * 3 + q) % 8]), (x + .05, y, z + .05 + q * .085), (.36, .26, .07)) for q in range(3)]); box(S, m.wood((.26, .13, .06)), (0, .75, .42), (iw, .7, .06)); [box(S, chikan(PASTEL[(k * 5 + q) % 8]), (-iw / 2 + .35 + k * .5, .7, .5 + q * .09), (.4, .34, .08)) for k in range(int((iw - .3) / .5)) for q in range(2 + k % 3)]
def attar_shop(iw, seed):
    r = random.Random(seed); lamp_in(0, iw, 2.95, (1, .82, .5), 190); G = m.gloss((.8, .55, .16), .2, 1.); cols = [(.55, .25, .03), (.5, .06, .1), (.08, .3, .2), (.6, .42, .06), (.2, .1, .4), (.65, .35, .3)]
    box(S, m.gloss((.2, .03, .08), .5), (0, 1.88, 1.6), (iw, .03, 3.)); box(S, m.wood((.24, .1, .045)), (0, .15, .52), (iw, .6, .98), .02); [torus(S, G, (x, -.17, .55), .2, .015, n=18, k=4) for x in lin(-iw * .38, iw * .38, 4)]
    def bottle(x, y, z, j=0, k=0): c = m.gloss(cols[r.randrange(6)], .06); h = r.uniform(.1, .2); q = r.uniform(.035, .055); cyl(S, c, (x, y, z), (x, y, z + h), q, q * .75, 6, caps=False); cyl(S, G, (x, y, z + h), (x, y, z + h + .075), q * .75, q * .2, 5)
    rows_(iw, .6, 6, .15, bottle); [bottle(-iw / 2 + .3 + k * .19, .1 + .16 * (k % 2), 1.01) for k in range(int((iw - .5) / .19))]
def deg(c, r, cloth=None, M=None):
    """A big round-bottomed copper pot."""
    C = m.gloss((.62, .27, .1), .28, 1.); revolve(C, [(a * r, b * r) for a, b in ((.3, 0), (.75, .1), (1, .5), (1.02, .85), (.86, 1.15), (.7, 1.28), (.72, 1.36), (.84, 1.42))], c, 18, M=M); ball(S, m.cloth(cloth) if cloth else m.gloss((.7, .6, .4), .4), (c[0], c[1], c[2] + 1.36 * r), .8 * r, (1, 1, .3), M, 12)
def tawa(x, y, z, r, M=None):
    """Kebabs on a wide iron pan over coals, breads stacked beside them."""
    K = m.gloss((.025, .022, .02), .4); cyl(S, K, (x, y, z), (x, y, z + .06), r * .82, r, 26, M); torus(S, K, (x, y, z + .065), r, .025, (0, 0, 1), M, 26, 6); cyl(S, m.gloss((.3, .14, .04), .1), (x, y, z + .06), (x, y, z + .064), r * .93, n=24, M=M); ball(S, m.glow((1, .28, .05), 7), (x, y, z - .08), r * .6, (1, 1, .2), M, 12)
    for k in range(int(30 * r / .5)): a = k * 2.4; b = r * .88 * math.sqrt((k + .5) / (30 * r / .5)); cyl(S, m.gloss((.2, .075, .025), .35), (x + b * cos(a), y + b * sin(a), z + .062), (x + b * cos(a), y + b * sin(a), z + .092), .056, .048, 9, M)
def breads(x, y, z, n, M=None):
    for k in range(n): cyl(S, m.gloss((.72, .33, .06) if k % 3 else (.66, .42, .16), .6), (x + .01 * (k % 3), y, z + k * .022), (x + .01 * (k % 3), y, z + k * .022 + .018), .155, .14, 14, M)
def kebab_shop(iw, seed):
    lamp_in(0, iw, 2.95, (1, .75, .42), 170); box(S, tiles((.62, .58, .48), (.55, .5, .4), 5., .3), (0, 1.86, 1.6), (iw, .03, 3.)); box(S, m.gloss((.32, .05, .03), .3), (.25, .05, .48), (iw - .5, .75, .95), .02); tawa(-iw * .2, .0, .98, .5); [breads(iw * .12 + .36 * k, -.05, .97, 9 + 3 * (k % 2)) for k in range(int(iw * .35 / .36))]
    for k in range(9): X = iw * .16 + k * .09; cyl(S, IRON(), (X, .15, 1.3), (X, .75, 1.3), .006, n=4); cyl(S, m.gloss((.28, .09, .03), .4), (X, .25, 1.3), (X, .62, 1.3), .028, n=7)
    box(S, IRON(), (iw * .16 + .36, .45, 1.18), (.95, .5, .12), .01); box(S, m.glow((1, .25, .04), 6), (iw * .16 + .36, .45, 1.242), (.85, .4, .01)); [deg((-iw / 2 + .5 + k * .95, 1.4, .62), .4, (.6, .55, .45)) for k in range(int(iw / .95))]; box(S, m.concrete(.3), (0, 1.4, .3), (iw, .9, .62)); street.point((-iw * .2, -.3, 1.6), 25, (1, .5, .2), .1)
def biryani_shop(iw, seed):
    lamp_in(0, iw, 2.95, (1, .8, .5), 150); shelves(0, iw - .1, 1.7, 1.2, 4, seed, 1.4); box(S, m.concrete(.3), (0, .25, .2), (iw, 1.1, .36), .02); [deg((-iw / 2 + .62 + k * (iw - 1.2) / 2, .2, .38), .56, [(.6, .06, .04), (.65, .6, .5), (.05, .28, .16)][k]) for k in range(3)]; [ball(S, m.glow((1, .3, .06), 5), (-iw / 2 + .62 + k * (iw - 1.2) / 2, -.38, .3), .09) for k in range(3)]
def paan_shop(iw, seed):
    lamp_in(0, iw, 2.95, (1, .88, .62), 140); shelves(0, iw - .1, 1.7, .9, 5, seed); box(S, m.gloss((.5, .04, .03), .3), (0, .15, .5), (iw, .8, .98), .02); B = m.gloss((.75, .5, .13), .2, 1.); L = m.gloss((.07, .26, .05), .45)
    for k in range(int(iw / .5)):
        X = -iw / 2 + .32 + k * .5; cyl(S, B, (X, .02, 1.0), (X, .02, 1.05), .18, .22, 18)
        for j in range(16): a = j * 2.4; b = .045 * math.sqrt(j); ball(S, L, (X + b * cos(a), .02 + b * sin(a), 1.09 - b * .12), .075, (1, .8, .16), n=6)
    for k in range(int(iw / .2)): cyl(S, B, (-iw / 2 + .15 + k * .2, .42, 1.0), (-iw / 2 + .15 + k * .2, .42, 1.13), .06, .07, 10); ball(S, m.gloss(BRIGHT[(k * 3) % 8], .7), (-iw / 2 + .15 + k * .2, .42, 1.13), .055, (1, 1, .5), n=7)
    garland((-iw / 2, -.12, 2.72), (iw / 2, -.12, 2.72), .16, 46, r=.045)
def sherwani_shop(iw, seed):
    lamp_in(0, iw, 2.95, (1, .86, .6), 170); box(S, m.gloss((.16, .03, .07), .6), (0, 1.86, 1.6), (iw, .03, 3.)); cols = [(.68, .6, .42), (.4, .03, .06), (.05, .08, .2), (.03, .2, .13), (.62, .5, .2)]; G = m.gloss((.8, .55, .15), .25, 1.); n = int(iw / .95)
    for k in range(n):
        X = -iw / 2 + iw * (k + .5) / n; y = .45 + .25 * (k % 2); C = m.gloss(cols[(k + seed) % 5], .5); z = .28; cyl(S, m.wood((.2, .1, .05)), (X, y, .1), (X, y, z), .26, .24, 16); cyl(S, IRON(), (X, y, z), (X, y, z + .6), .03, n=6)
        revolve(C, [(.27, .35), (.24, .75), (.19, 1.0), (.2, 1.2), (.215, 1.35), (.12, 1.47), (.065, 1.5), (.06, 1.58)], (X, y, z), 16, 5, .03); [tube(S, C, [(X + s * .2, y, z + 1.36), (X + s * .27, y - .03, z + 1.1), (X + s * .22, y - .1, z + .82)], .055, 7) for s in (-1, 1)]; [ball(S, G, (X, y - .215 + .012 * abs(j - 3), z + .85 + j * .09), .015, n=6) for j in range(7)]
        T = m.cloth([(.5, .03, .06), (.66, .52, .2), (.6, .16, .05)][k % 3]); ball(S, m.gloss((.5, .4, .3), .6), (X, y, z + 1.68), .1, (.9, 1, 1.2), n=12); [torus(S, T, (X, y, z + 1.74 + .05 * j), .1 - .012 * j, .04, (.1 * (j - 1), 0, 1), n=14, k=6) for j in range(3)]; ball(S, G, (X, y - .13, z + 1.82), .025, n=6)

# ---------------------------------------------------------------- havelis
CRM, OCH, PNK, PIS, SKYB, LAK = (.6, .5, .33), (.56, .36, .14), (.52, .27, .19), (.36, .41, .24), (.33, .42, .46), None
W1, W2 = (.62, .56, .44), (.42, .3, .2); G, B_, R_, TK = (.05, .22, .14), (.05, .2, .3), (.3, .07, .04), (.24, .12, .05)
AW = lambda a, b=(.64, .57, .44): (a, b)
def haveli(w, fl, wall, trim, sh, shop, sign, seed, up, side=None, aw=None, top=0):
    r = random.Random(seed); P = lime(wall, .6) if wall else lakhauri(); T = lime(trim, .35); gh, fh, d = 3.35, 3.15, 5.; H = gh + fl * fh
    building(w, 0, wall or (.4, .2, .11), trim, sh, shop, sign, seed, awning=aw, side_sign=side, roof=False, crown=False)
    for f in range(fl):
        z = gh + f * fh; kind = up[f % len(up)]; back = 1.05 if kind == 'a' else 0; L = 1.1 if r.random() < .6 else 0; box(S, P, (0, (d + back) / 2, z + fh / 2), (w, d - back, fh))
        f and (box(S, T, (0, -.13, z + .06), (w + .08, .36, .14)), box(S, T, (0, -.07, z - .06), (w + .04, .2, .1)), [box(S, T, (-w / 2 + .15 + k * (w - .3) / int(w / .55), -.16, z - .06), (.09, .2, .13)) for k in range(int(w / .55) + 1)])
        for s in (-1, 1): X = s * (w / 2 - .11); box(S, T, (X, -.04, z + fh / 2), (.2, .14, fh - .1)); box(S, T, (X, -.06, z + fh - .4), (.27, .2, .12)); back and box(S, P, (X, .5, z + fh / 2), (.22, 1.1, fh))
        if kind == 'a':     # an open gallery of scalloped arches, with cane blinds
            n = max(2, round(w / 1.6)); bw = (w - .4) / n; box(S, P, (0, .5, z + fh - .08), (w, 1.1, .16)); box(S, m.concrete(.3), (0, .5, z + .1), (w, 1.1, .1)); railing(-w / 2 + .2, w / 2 - .2, .1, z + .14, .78, seed % 2, T)
            for k in range(n):
                X = -w / 2 + .2 + bw * (k + .5); bay(P, X, z + .1, bw, fh - .2, bw / 2 - .12, 1.55, 2.45, 0, .2, 5, .07, T); k and (cyl(S, T, (X - bw / 2, -.03, z + .32), (X - bw / 2, -.03, z + 1.62), .075, .06, 10), ball(S, T, (X - bw / 2, -.03, z + .3), .11, (1, 1, .8), n=10), ball(S, T, (X - bw / 2, -.03, z + 1.68), .1, (1, 1, .6), n=10))
                arched(m.curtain((1, .58, .24), L) if L and r.random() < .7 else m.wood(sh), X, z + .15, bw * .52, 2.1, 1.05, d=.03)
                if r.random() < .5: q = r.choice([.35, .7, 1.2]); C = weave((.52, .36, .15), (.38, .24, .09), 80.); grid(S, C, lambda u, v: (X + (bw / 2 - .16) * (2 * u - 1), .24, z + 2.4 - q * v), 1, 1, thick=.015); cyl(S, C, (X - bw / 2 + .16, .22, z + 2.4 - q), (X + bw / 2 - .16, .22, z + 2.4 - q), .06, n=9)
            if L: ball(S, m.glow((1, .62, .26), 9), (bw * .5 * (n % 2 == 0), .55, z + 2.25), .1); street.point((0, .5, z + 2.1), 18, (1, .6, .28), .1)
        elif kind == 'j':
            jw = min(2.6, w - 2.1)
            with placed(Matrix.Translation((0, 0, z + (.5 if f else .86))) @ Matrix.Diagonal((1, 1, 1 if f else .84, 1))): jharokha(0, jw, 0, sh, trim)     # over a shop it stays clear of the sign
            [shuttered(s * (w / 2 - .62), z + .8, .6, 1.75, sh, 0, r.choice([0, .7]), L * (s > 0)) for s in (-1, 1)]; [torus(S, T, (s * (w / 2 - .62), -.02, z + .42), .15, .035, n=16, k=5) for s in (-1, 1)]
        elif kind == 'b': n = max(2, int(w / 1.75)); [shuttered((k - (n - 1) / 2) * (w / n), z + .25, .95, 2.2, sh, 0, r.choice([0, .9, 2.2]), L if r.random() < .6 else 0) for k in range(n)]; balcony(0, w - .5, z + .16, kind=1, plants=True, wash=r.random() < .5, seed=seed + f)
        else:
            n = max(2, int(w / 1.6)); q = (w - .4) / n
            for k in range(n): X = -w / 2 + .2 + q * (k + .5); bay(T, X, z + .45, q - .12, 2.4, .56, 1.35, 1.98, -.04, .1, 5, .06); shuttered(X, z + .6, .88, 1.6, sh, .06, r.choice([0, 0, .6, 1.8]), L if r.random() < .6 else 0); ball(S, T, (X, -.06, z + 2.62), .1, (1.7, .4, .8), n=8)
    # The eave, the parapet, and what stands on the roof
    T2 = T if wall else lime(CRM, .5); grid(S, T2, lambda u, v: ((w / 2 + .1) * (2 * u - 1), .02 - .72 * v, H + .06 - .26 * v), 1, 1, thick=.06); [prism(S, T2, [(0, 0), (.55, -.16), (.5, -.26), (.12, -.42), (0, -.62)], -.05, .05, 0, Matrix.Translation((-w / 2 + .25 + k * (w - .5) / int(w / .75), 0, H - .03)) @ Matrix.Rotation(-pi / 2, 4, 'Z')) for k in range(int(w / .75) + 1)]
    box(S, P, (0, .12, H + .22), (w, .26, .4)); box(S, T, (0, .06, H + .44), (w + .04, .34, .08), .01); z = H + .47
    if top == 1: n = round(w / .62); [bay(P, -w / 2 + w * (k + .5) / n, z, w / n, .8, w / n * .34, .32, .62, .02, .16, 3, .04) for k in range(n)]; box(S, T, (0, .1, z + .84), (w + .04, .3, .08), .01)
    else: [petal(T, -w / 2 + w * (k + .5) / round(w / .36), 0, z, .31, .56) for k in range(round(w / .36))]
    if top == 2:
        C = arch(1.35, .35, 1.75, 16); prism(S, P, C, .0, .2, 0, Matrix.Translation((0, 0, z))); O, Q = arch(1.42, .35, 1.86, 16), arch(1.25, .35, 1.62, 16); loft(T, O, -.06, Q, -.06, 0, z); skin(T, [at_y(O, -.06, 0, z), at_y(O, .2, 0, z)], out=(0, 0, z + .4)); fishes(T, 0, -.02, z + .34, .68); ball(S, T, (0, .08, z + 1.98), .13, n=10)
    for s in (-1, 1): X = s * (w / 2 - .13); cyl(S, T, (X, .08, H), (X, .08, H + 1.35), .13, .11, 8); cyl(S, T, (X, .08, H + 1.35), (X, .08, H + 1.45), .2, .16, 8); onion(T, (X, .08, H + 1.45), .13, .28, 8, False)
    if top == 3: chhatri(-w * .22, 1.7, H + .4, .85, T)
    elif seed % 3 == 0: tank(w * .2, 2.2, H + .3)
LEFTS = [(5.6, 1, CRM, W1, G, 'shut', None, 1, 'w', None, None, 0), (6.0, 2, OCH, W1, B_, chikan_shop, 1, 2, 'aw', None, AW((.05, .24, .26)), 1), (5.4, 2, LAK, W1, G, 'shut', 7, 3, 'jw', 2, None, 0), (6.2, 1, PIS, W1, R_, 'paper', 7, 4, 'a', None, AW(R_), 2), (5.6, 2, PNK, W1, G, 'kites', 6, 5, 'wa', None, None, 0),
         (5.8, 1, CRM, W2, TK, attar_shop, 2, 6, 'b', 1, None, 3), (5.4, 2, LAK, W1, B_, 'shut', 4, 7, 'aw', None, None, 1), (5.6, 2, OCH, W1, G, 'saree', 8, 8, 'jb', None, AW((.42, .04, .1), (.66, .5, .2)), 0), (6.0, 1, SKYB, W1, G, 'kirana', None, 9, 'a', 4, None, 2), (5.4, 2, CRM, W1, G, 'shut', 5, 10, 'wj', None, None, 0),
         (5.8, 1, PNK, W1, B_, biryani_shop, 9, 12, 'j', 0, AW((.6, .3, .04)), 1), (5.6, 2, PIS, W1, TK, sherwani_shop, 4, 11, 'aw', None, None, 0), (6.2, 1, LAK, W1, G, chikan_shop, 1, 13, 'a', 2, None, 2), (5.8, 2, OCH, W1, G, kebab_shop, 0, 14, 'ja', None, AW((.05, .25, .15)), 3), (5.8, 1, CRM, W1, B_, attar_shop, 2, 15, 'b', 1, None, 1)]
RIGHTS = [(5.8, 2, PNK, W1, G, 'shut', 5, 21, 'wj', None, None, 0), (5.6, 1, CRM, W1, B_, 'saree', 8, 22, 'a', 3, AW((.42, .04, .1), (.66, .5, .2)), 2), (6.0, 2, LAK, W1, G, 'shut', 9, 23, 'ab', None, None, 1), (5.6, 2, OCH, W1, TK, attar_shop, 2, 24, 'ja', 1, None, 0), (5.8, 1, PIS, W1, R_, 'shut', 0, 25, 'w', None, None, 3),
          (6.0, 2, CRM, W1, G, sherwani_shop, 4, 26, 'aj', None, None, 2), (5.4, 1, SKYB, W1, B_, 'kites', 6, 27, 'b', None, AW((.06, .3, .4)), 0), (5.8, 2, OCH, W1, G, 'sweet', 5, 28, 'wa', 3, None, 1), (5.6, 2, LAK, W1, G, 'shut', 7, 29, 'jw', None, None, 0), (6.0, 1, PNK, W1, TK, 'kirana', None, 30, 'a', 4, AW(R_), 2),
          (5.6, 2, CRM, W1, B_, kebab_shop, 0, 31, 'bw', 0, None, 1), (5.8, 2, PIS, W1, G, 'paper', 7, 32, 'aw', None, AW((.3, .1, .04)), 0), (5.6, 1, OCH, W1, G, chikan_shop, 1, 33, 'j', None, None, 3), (6.0, 2, LAK, W1, G, paan_shop, 3, 34, 'aj', None, AW((.55, .07, .04)), 2), (5.8, 1, CRM, W1, G, sherwani_shop, 4, 35, 'a', 2, None, 1)]
def bazaar():
    use('near')
    for side, L in ((-1, LEFTS), (1, RIGHTS)):
        y = TOP
        for w, *rest in reversed(L):
            y -= w / 2
            with placed(at(side * FRONT, y, 0, LEFT if side < 0 else RIGHT)): haveli(w - .06, *rest)
            y -= w / 2
        # The last house shows its side to the plaza
        with placed(Matrix.Translation((side * (FRONT + 2.6), TOP + .02, 0)) @ Matrix.Rotation(pi, 4, 'Z')): [shuttered(x, z, .85, 1.6, G, 0, .4, 0) for x in (-1.2, 1.2) for z in (1.2, 4.2)]
    use('rest'); r = random.Random(5)
    for s in (-1, 1):      # roofs behind
        y = -64
        while y < 14: w = r.uniform(7, 11); h = r.uniform(8, 13); c = r.choice([CRM, OCH, PNK, PIS]); box(S, lime(c, .7), (s * r.uniform(17, 21), y, h / 2), (9, w, h)); r.random() < .35 and onion(lime(W1, .4), (s * 17, y, h), 1.6, 2.4); y += w + r.uniform(.5, 3)
def chowk_gate(y=-33):
    """A gateway across the bazaar. It frames the great gate far ahead."""
    use('near'); P, T = lime(OCH, .7), lime(W1, .4); hw, sp, ap, W_, H = 5.0, 3.9, 6.9, 6.7, 8.6; N_ = 9 * 5; C = cusped(hw, sp, ap, 9, .38, 5)
    with placed(at(0, y)):
        loft(P, frame(2 * W_, H, sp, N_), 0, C, 0); loft(P, C, 0, C, 2.4, eye=(0, 1.2, 3)); loft(P, frame(2 * W_, H, sp, N_), 2.4, C, 2.4, eye=(0, 40, 2))
        for o, q, yy in ((.35, .16, -.12), (.85, .12, -.08)): A, B = arch(hw + o + q, sp, ap + 1.15 * (o + q), N_), arch(hw + o, sp, ap + 1.15 * o, N_); loft(T, A, yy, B, yy); skin(T, [at_y(A, yy), at_y(A, 0)], out=(0, 0, 3)); skin(T, [at_y(B, yy), at_y(B, 0)], eye=(0, -.05, 3))
        for s in (-1, 1): fishes(T, s * 5.1, -.02, 6.55, .95); cyl(S, T, (s * 6.5, .1, 0), (s * 6.5, .1, H + .6), .3, .24, 8); [torus(S, T, (s * 6.5, .1, q), .3, .07, (0, 0, 1), n=12, k=5) for q in (1., 3.9, 6.4)]; chhatri(s * 6.1, 1.2, H + .4, .95, T)
        box(S, T, (0, 1.2, H + .1), (2 * W_ + .3, 2.9, .22), .03); grid(S, T, lambda u, v: ((W_ + .15) * (2 * u - 1), -.05 - .7 * v, H - .02 - .25 * v), 1, 1, thick=.06); [petal(T, -W_ + .25 + k * .42, -.1, H + .2, .36, .66) for k in range(32) if abs(-W_ + .25 + k * .42) < 5]; chhatri(0, 1.2, H + .2, 1.25, T); [box(S, m.wood(TK), (s * 5.35, 1.4, 1.9), (.12, 1.9, 3.8), .02) for s in (-1, 1)]
        street.point((0, 1.2, 5.4), 160, (1, .64, .3), .15); ball(S, m.glow((1, .7, .34), 14), (0, 1.2, 5.5), .16); tube(S, IRON(), [(0, 1.2, 5.6), (0, 1.2, 6.9)], .015, 5)

# ---------------------------------------------------------------- the Rumi Darwaza
def walk(c, step):
    """Points at even steps along a curve, with the way outwards."""
    out, left = [], step / 2
    for a, b in zip(c, c[1:]):
        a, b = V(a), V(b); d = b - a; L = d.length
        if L < 1e-6: continue
        while left < L: out.append((a + d * (left / L), V((-d.y, d.x)) / L)); left += step
        left -= L
    return out
def rumi():
    use('rest'); A, W, O, D = lime((.6, .45, .19), 1.), lime((.74, .66, .44), .7), lime((.6, .35, .11), .7), m.gloss((.02, .014, .01), .9); n = 9 * 6; nv = 4
    ring = lambda o: arch(o, 9.9 + (o - 7.4) * .16, 17.2 + (o - 7.4) * 1.2, n, 0, nv, .42); C0 = cusped(5.8, 9.4, 15.7, 9, .72, 6, 0, nv, .4); far = (0, -60, 6)
    with placed(at(0, GATE)):
        loft(W, C0, .25, ring(7.4), .1); loft(W, C0, .25, C0, .75, eye=(0, .5, 8))
        prof = [(7.4, .1), (7.44, -.22), (7.62, -.26), (7.68, .0), (8.1, .0), (8.13, -.34), (8.36, -.36), (8.42, .05), (10.6, .05)]
        for (a, ya), (b, yb) in zip(prof, prof[1:]): loft(A if a > 8.4 else W, ring(a), ya, ring(b), yb, eye=far)
        skin(A, [at_y(ring(10.6), .05), at_y(ring(10.6), 4.5)], out=(0, 2, 8)); loft(W, C0, .12, cusped(5.98, 9.45, 15.95, 9, .72, 6, 0, nv, .4), .08)
        # White scrolls and beads, leaves in two rows, and the stalks of buds along the top
        for k, (p, o) in enumerate(walk(arch(6.62, 9.65, 16.5, n, 0, nv, .42), .84)):
            if p.y < 8.6: ball(S, W, (p.x, .12, p.y), .2, (1.1, .5, 1.5), n=10); continue
            s = 1 if k % 2 else -1; q = p + o * .16 * s; torus(S, W, (q.x, .1, q.y), .24, .06, n=14, k=5); ball(S, W, (q.x, .08, q.y), .1, n=8); t = V((o.y, -o.x)); [ball(S, W, (e.x, .12, e.y), .14, (1, .6, 1), n=8) for e in (p + t * .4 - o * .2 * s, p + t * .2 + o * .42 * s)]
        ball(S, W, (0, .02, 16.5), .42, (.8, .4, 1.1), n=12); [ball(S, W, (.5 * cos(a), .06, 16.45 + .55 * sin(a)), .2, (.9, .4, .9), n=8) for a in [j * pi / 3 for j in range(6)]]; [ball(S, W, (p.x, .0, p.y), .13, (1, .7, 1), n=8) for p, o in walk(ring(7.9), .42)]
        lying = lambda p, o, y: Matrix.Translation((p.x, y, p.y)) @ Matrix.Rotation(math.atan2(o.x, o.y), 4, 'Y')
        for c, st, big in ((ring(8.95), .6, (.32, .3, .62)), (ring(9.95), .7, (.37, .4, .78))): [revolve(A, [(.45, -.55), (1, -.1), (.92, .35), (.5, .8), (.04, 1.1)], (0, 0, 0), 8, M=lying(p, o, .0) @ Matrix.Diagonal((*big, 1))) for p, o in walk(c, st)]
        for p, o in walk(ring(10.7), .82):
            if p.y > 11.2: q = lying(p, o, .5); cyl(S, A, (0, 0, -.1), (0, 0, .85), .13, .085, 6, q); cyl(S, A, (0, 0, .82), (0, 0, 1.15), .1, .27, 8, q); ball(S, A, (0, 0, 1.17), .17, (1, 1, .7), q, 6)
        for s in (-1, 1): cyl(S, W, (s * 5.95, .1, .5), (s * 5.95, .1, 8.7), .3, .27, 12); [ball(S, W, (s * 5.95, .1, z), r_, (1, 1, .8), n=12) for z, r_ in ((.5, .5), (8.75, .4), (9.25, .5))]
        # The deep niche: three walls and a half dome
        plan = [(-6.15, .7), (-4.9, 5.1), (4.9, 5.1), (6.15, .7)]; sp = 9.9
        for i, (a, b) in enumerate(zip(plan, plan[1:])):
            a, b = V(a), V(b); L = (b - a).length; F = Matrix.Translation(((a.x + b.x) / 2, (a.y + b.y) / 2, 0)) @ Matrix.Rotation(math.atan2(b.y - a.y, b.x - a.x), 4, 'Z')
            if i == 1:
                k_ = 9 * 5; c1, c2 = cusped(4.4, 3.1, 6.1, 9, .3, 5), arch(3.75, 2.5, 4.35, k_); loft(O, frame(L, 7, 3.1, k_), 0, c1, 0, M=F, eye=(0, -20, 3)); loft(O, c1, 0, c1, .22, M=F, eye=(0, .1, 3)); loft(W, c1, .22, c2, .22, M=F, eye=(0, -20, 3)); loft(O, c2, .22, c2, .45, M=F, eye=(0, .3, 2)); t1, t2 = arch(3.95, 2.52, 4.62, k_), arch(3.76, 2.5, 4.37, k_); loft(A, t1, .15, t2, .15, M=F, eye=(0, -20, 3)); [ball(S, W, (x, -.02, 5.95 - .25 * abs(x) / 3.6), .2, (1, .4, 1), F, 10) for x in (-3.7, 3.7)]
            else: bay(O, 0, 0, L, 7, 1.45, 3.1, 5.4, 0, .25, 7, .16, W, M=F); bay(W, 0, 0, 3.0, 5.5, .95, 2.3, 3.6, .24, .3, 0, 0, A, D, F)
            box(S, O, (0, -.05, 7.1), (L + .1, .3, .3), .04, M=F); [petal_(F, O, -L / 2 + .2 + q * .4) for q in range(int(L / .4))]; k = 6 if i == 1 else 3
            for q in range(k): X = -L / 2 + L * (q + .5) / k; bay(O, X, 7.25, L / k, 2.6, L / k * .37, 1.2, 2.1, 0, .16, 0, 0, None, O, F); (q % 2 == (1 if k == 3 else 0)) and arched_(F, D, X, 7.6, .5, 1.15)
            box(S, O, (0, -.08, 9.85), (L + .1, .4, .2), .04, M=F)
        pts = [tuple(V(a).lerp(V(b), k / 8)) for a, b in zip(plan, plan[1:]) for k in range(8)] + [plan[-1]]; rows = []
        for j in range(10): v = j / 9 * pi / 2; s = max(.001, cos(v)) ** .82; rows.append([(x * s * (1 - .012 * (i % 2)), .7 + (y - .7) * s, sp + 5.9 * sin(v)) for i, (x, y) in enumerate(pts)])
        skin(lime((.66, .38, .14), .8), rows, eye=(0, -1, 10)); box(S, A, (0, 2.8, 15.9), (9, 3.6, .3)); grid(S, cobble(), lambda u, v: (-6.2 + 12.4 * u, 5.4 * v, .012), 4, 2)
        # Two minarets, the pavilion on top
        for s in (-1, 1):
            X = s * 11.35; cyl(S, A, (X, .6, 0), (X, .6, 9.4), .82, .74, 8); cyl(S, A, (X, .6, 9.4), (X, .6, 15.6), .62, .5, 8); [cyl(S, A, (X, .6, z), (X, .6, z + .3), r_, r_ * .92, 8) for z, r_ in ((.2, 1.05), (3.3, .95), (6.4, .93), (9.3, .98), (12.2, .72))]; cyl(S, A, (X, .6, 15.5), (X, .6, 16.2), .5, 1.0, 8); chhatri(X, .6, 16.2, .8, A)
        box(S, A, (0, 1.6, 20.8), (3.2, 2.6, 1.), .05); chhatri(0, 1.6, 21.2, 1.35, A)
        for s in (-1, 1): wing_(s, A, D)
def petal_(F, mat, x): prism(S, mat, [(x - .15, 6.62), (x + .15, 6.62), (x + .16, 6.8), (x, 6.98), (x - .16, 6.8)], -.09, 0, 0, F)
def arched_(F, mat, x, z, w, h): prism(S, mat, [(x - w / 2, z), (x + w / 2, z)] + [(x + w / 2 * cos(pi * k / 8), z + h - w / 2 + w / 2 * sin(pi * k / 8)) for k in range(9)], .13, .16, 0, F)
def wing_(s, A, D):
    """Two storeys of arches, and over them a screen one can see the sky through."""
    x0, x1, y = 12.1, 29.6, 2.2; L = x1 - x0; X = lambda k, n: s * (x0 + L * (k + .5) / n); T = lime((.68, .5, .27), .5)
    for k in range(6): bay(A, X(k, 6), 0, L / 6, 3.3, .85, 1.3, 2.2, y, .5, 5, .1, None, D); bay(A, X(k, 6), 3.45, L / 6, 3.7, 1.0, 1.7, 2.9, y, .7, 7, .1, T, D)
    for z, d, h in ((3.38, .3, .18), (7.2, .75, .22), (10.05, .35, .16), (11.15, .4, .14)): box(S, T, (s * (x0 + x1) / 2, y - d / 2 + .3, z), (L, d + .6, h), .02)
    for k in range(13): bay(A, X(k, 13), 7.35, L / 13, 2.6, L / 13 * .33, 1.35, 2.05, y + .15, .4, 0, 0, T)
    for k in range(24): bay(A, X(k, 24), 10.15, L / 24, .92, L / 24 * .28, .4, .68, y + .15, .3, 0, 0)
    for k in range(42): petal(T, X(k, 42), y + .05, 11.2, .34, .5)
    cx, cy, r = s * 32.2, y + 1.6, 3.0; F = 2 * r * sin(pi / 8); ap = r * cos(pi / 8)
    for lev, (z, h) in enumerate(((0, 3.4), (3.5, 3.7), (7.3, 3.7))):
        for k in range(8): a = 2 * pi * k / 8 - pi / 2; bay(A, 0, z, F, h, .62, h * .42, h * .72, 0, .4, 5, .08, T, D, Matrix.Translation((cx + ap * cos(a), cy + ap * sin(a), 0)) @ Matrix.Rotation(a + pi / 2, 4, 'Z')) if sin(a) < .3 else None
        cyl(S, T, (cx, cy, z + h - .05), (cx, cy, z + h + .16), r * 1.13, r * 1.08, 8)
    cyl(S, A, (cx, cy, 11.1), (cx, cy, 11.8), r * 1.02, r * 1.02, 8); [petal(T, cx + r * 1.0 * cos(a), cy + r * sin(a) - .05, 11.75, .5, .6) for a in [2 * pi * k / 22 for k in range(22)]]
def skyline():
    use('rest'); W, B, T = lime((.6, .5, .34), .5), stone((.42, .2, .12), (.36, .16, .1), .5), lime((.6, .45, .27), .5)
    with placed(at(52, 118)):      # a mosque: three domes and two tall minarets
        box(S, W, (0, 0, 7), (34, 14, 14)); [bay(W, x, 0, 6, 13, 2., 6, 10, -7.1, .8, 7, .3, T, m.gloss((.05, .03, .02), .9)) for x in (-13, -6.5, 0, 6.5, 13)]; [petal(W, -16.6 + k * 1.14, -7, 14, 1., 1.3) for k in range(30)]
        for x, r_ in ((-10, 4), (0, 5.4), (10, 4)): cyl(S, W, (x, 0, 14), (x, 0, 16.5), r_ * .95, r_ * .95, 20); onion(W, (x, 0, 16.5), r_, r_ * 1.5, 28)
        for x in (-19, 19): cyl(S, W, (x, -4, 0), (x, -4, 33), 1.9, 1.3, 10); [cyl(S, W, (x, -4, z), (x, -4, z + .7), 2.4, 2.1, 10) for z in (12, 22, 32)]; chhatri(x, -4, 33, 1.5, W)
    with placed(at(-47, 122)):     # the brick clock tower
        box(S, B, (0, 0, 14), (7, 7, 28)); [box(S, T, (0, 0, z), (7.8, 7.8, .7), .1) for z in (7, 15, 22, 28)]; [bay(B, 0, z, 7, 6, 1.3, 2.6, 4.4, -3.55, .6, 0, 0, T, m.gloss((.04, .025, .02), .9)) for z in (.5, 8, 15.5)]; cyl(S, m.gloss((.75, .72, .62), .5), (0, -3.5, 25), (0, -3.7, 25), 2.2, n=28); torus(S, T, (0, -3.7, 25), 2.3, .2, n=28, k=6)
        for a, L in ((.6, 1.7), (-1.9, 1.2)): box(S, IRON(), (L / 2 * sin(a), -3.75, 25 + L / 2 * cos(a)), (.16, .05, L), 0, (0, a, 0))
        box(S, B, (0, 0, 31), (5, 5, 6)); cyl(S, B, (0, 0, 34), (0, 0, 42), 3.6, .3, 4); [cyl(S, T, (sx * 3.3, sy * 3.3, 28), (sx * 3.3, sy * 3.3, 32), .4, .1, 6) for sx in (-1, 1) for sy in (-1, 1)]; ball(S, m.gloss((.75, .5, .13), .3, .9), (0, 0, 42.3), .6)
def palm(x, y, h, seed):
    r = random.Random(seed); B = m.bark(); L = m.gloss((.07, .13, .03), .7); q = V((x, y, 0)); lean = V((r.uniform(-.05, .05), r.uniform(-.05, .05), 1)); cyl(S, B, q, q + lean * h, .24, .17, 9); [torus(S, B, q + lean * h * k / 14, .22 - .004 * k, .035, (0, 0, 1), n=9, k=4) for k in range(14)]; c = q + lean * h
    for k in range(30):
        a = k * 2.4; e = r.uniform(-.35, 1.1); d = V((cos(a) * cos(e), sin(a) * cos(e), sin(e))); s = V((-sin(a), cos(a), 0)); P = lambda t: c + d * 2.9 * t + V((0, 0, -1.7 * t * t)); tube(S, L, [P(t / 5) for t in range(6)], .022, 3)
        for t in range(2, 13):
            for z in (-1, 1): t0 = P(t / 13); prism_leaf(L, t0, t0 + s * z * .55 * (1 - .5 * abs(t / 13 - .5)) + d * .28 - V((0, 0, .16)), .035)
def prism_leaf(mat, a, b, w):
    d = (b - a).cross(V((0, 0, 1))).normalized() * w; me = bpy.data.meshes.new('l'); me.from_pydata([a, a.lerp(b, .5) + d, b, a.lerp(b, .5) - d], [], [(0, 1, 2, 3)]); me.update(); me.polygons[0].normal.z < 0 and me.flip_normals(); add(me, mat, S)

# ---------------------------------------------------------------- ground
def road():
    use('rest'); ys = [START - 2 + k * 4 for k in range(24)]
    for a, b in zip(ys, ys[1:]):
        b = min(b, 20); grid(S, tar(), lambda u, v: (-3.64 + 7.28 * u, a + (b - a) * v, .02 * (1 - (2 * u - 1) ** 2)), 4, 2)
        if (a - START) % 8 == 2: grid(S, m.paint((.62, .6, .54), .62, .8), lambda u, v: (-.07 + .14 * u, a + 2.6 * v, .026), 1, 2)
        for s in (-1, 1): grid(S, m.paint((.62, .6, .54), .75, .8), lambda u, v: (s * 3.2 - .05 + .1 * u, a + (b - a) * v, .016), 1, 2)
    for s in (-1, 1):
        for a, b in zip(ys, ys[1:]): grid(S, tiles((.42, .33, .24), (.34, .26, .19), 2.6, .85), lambda u, v: (s * (3.75 + 2.6 * u), a + (min(b, 20.2) - a) * v, .15), 2, 2)
        for k in range(87): box(S, m.paint((.6, .57, .5) if k % 2 else (.05, .05, .045), .7, .85), (s * 3.66, START + .5 + k, .08), (.2, .97, .17), .025)
    # The plaza is paved with small setts, the road through it a little darker
    for k in range(8): y = 20 + k * 3.7; grid(S, tiles((.27, .19, .14), (.21, .15, .11), 3.4, .88), lambda u, v: (-3.64 + 7.28 * u, y + 3.7 * v, .015), 3, 2); [grid(S, stone((.55, .42, .27), (.48, .36, .22), .6), lambda u, v: (s * 3.75 - .13 + .26 * u, y + 3.7 * v, .03), 1, 2) for s in (-1, 1)]
    for s in (-1, 1): grid(S, cobble(), lambda u, v: (s * (3.88 + 42 * u ** 1.6), 20 + 32 * v, .02), 10, 9); grid(S, grass(), lambda u, v: (s * (13 + 90 * u ** 1.5), 52 + 100 * v, -.05), 6, 6)
    use('near'); r = random.Random(8)     # the pothole nobody has renamed yet
    for x, y, k in ((-.05, 9.7, .62), (2.5, 4.4, .36), (-3., 15.6, .42), (.3, -21.5, .45)):
        rim = [(k * (1 + .22 * mnoise(a, k)) * cos(a), 1.35 * k * (1 + .22 * mnoise(a, k)) * sin(a)) for a in [2 * pi * j / 26 for j in range(27)]]
        skin(m.concrete(.16), [[(x + p * 1.22, y + q * 1.22, .024) for p, q in rim], [(x + p, y + q, .03) for p, q in rim]], eye=(x, y, 9)); skin(m.gloss((.045, .035, .028), .95), [[(x + p, y + q, .03) for p, q in rim], [(x + p * .82, y + q * .82, .026) for p, q in rim]], eye=(x, y, 9)); skin(m.gloss((.075, .06, .045), .32), [[(x + p * .82, y + q * .82, .026) for p, q in rim], [(x + p * .01, y + q * .01, .026) for p, q in rim]], eye=(x, y, 9))
        for j in range(int(26 * k)): a = r.random() * 6.28; b = k * r.uniform(1.0, 1.7); ball(S, m.concrete(.2), (x + b * cos(a), y + 1.3 * b * sin(a), .03), r.uniform(.02, .055), (1, 1, .6), n=6)
    with placed(at(-.05, 10.95, .0, .06)):
        W = m.wood((.34, .2, .1)); [tube(S, W, [(s * .5, -.02, 1.8), (s * .54, -.26, 0)], .022, 5) for s in (-1, 1)]; [tube(S, W, [(s * .5, .02, 1.58), (s * .52, .42, 0)], .02, 5) for s in (-1, 1)]; box(S, W, (0, 0, 1.36), (1.24, .03, .44)); pic(sheet(.05, .15), (0, -.02, 1.36), 1.2, .4, (256, 3436, 768, 256)); garland((-.52, -.03, 1.78), (.52, -.03, 1.78), .13, 30, r=.032); [box(S, m.gloss((.42, .16, .09), .9), (s * .56, -.1, .06), (.22, .11, .09), .01, (0, 0, .4 * s)) for s in (-1, 1)]
def mnoise(a, k): return sin(a * 3 + k * 40) * .5 + sin(a * 5 + k * 70) * .35 + sin(a * 8) * .2

# ---------------------------------------------------------------- things and people
TREES = [(-19.5, 31, 4.6, 5600, 3, 1.75), (20, 33, 4.6, 5600, 11, 1.8), (-29, 40, 4.8, 4200, 5, 1.9), (31, 42, 4.8, 4200, 23, 1.9), (-41, 60, 5, 3000, 31, 2.6), (43, 62, 5, 3000, 8, 2.6), (-24, 78, 5, 3000, 14, 2.8), (25, 80, 5, 3000, 19, 2.8), (-60, 84, 5, 2400, 41, 3.2), (68, 88, 5, 2400, 43, 3.2)]
def lamp_post(x, y):
    G = m.paint((.05, .1, .08), .3); cyl(S, G, (x, y, 0), (x, y, .5), .2, .13, 8); cyl(S, G, (x, y, .5), (x, y, 3.9), .065, .05, 8); [torus(S, G, (x, y, z), .08, .03, (0, 0, 1), n=10, k=5) for z in (.9, 2.4, 3.6)]
    for s in (-1, 1): tube(S, G, [(x, y, 3.5), (x + s * .25, y, 3.75), (x + s * .5, y, 3.6), (x + s * .52, y, 3.75)], .025, 5); ball(S, m.glow((1, .72, .4), 3.2), (x + s * .52, y, 3.95), .17, n=12)
    ball(S, m.glow((1, .72, .4), 3.2), (x, y, 4.12), .2, n=12)
def things():
    use('near'); W = m.wood((.2, .11, .05)); St = m.gloss((.55, .55, .53), .22, .9)
    # The kebab stall by the halt
    with placed(at(-5.0, 10.6, .15, LEFT + .12)):
        box(S, m.gloss((.05, .2, .13), .35), (0, 0, .47), (2.3, .85, .88), .02); pic(sheet(.05, .2), (0, -.432, .52), 2.1, .427, row(0)); box(S, St, (0, 0, .93), (2.4, .95, .05), .01); tawa(-.52, .0, .97, .5); breads(.28, -.12, .96, 14); breads(.62, -.1, .96, 9); deg((.86, .2, .96), .2)
        for sx in (-1.1, 1.1): [cyl(S, W, (sx, sy, .9), (sx, sy, 2.45), .025, n=6) for sy in (-.42, .42)]
        T = weave((.05, .28, .16), (.66, .58, .42), 16.); grid(S, T, lambda u, v: (-1.32 + 2.64 * u, -.78 + 1.4 * v, 2.42 + .3 * sin(pi * v)), 20, 10, thick=.015); grid(S, T, lambda u, v: (-1.32 + 2.64 * u, -.79, 2.42 - .18 * v * (1 + .35 * abs(sin(u * 24)))), 60, 2, thick=.01)
        for k in range(8): X = .05 + k * .1; cyl(S, St, (X, .1, 1.3), (X, .5, 1.3), .006, n=4); cyl(S, m.gloss((.3, .1, .03), .4), (X, .16, 1.3), (X, .44, 1.3), .026, n=7)
        ball(S, m.glow((1, .7, .36), 20), (0, -.1, 2.25), .05); street.point((0, -.25, 2.1), 60, (1, .62, .3), .05)
    with placed(at(-4.45, 4.9, .15, .25)):
        P, Y = m.paint((.66, .64, .58), .5, .7), m.paint((.75, .48, .03), .4, .6); arched(P, 0, 0, .74, 1.12, .1, .5, .24, 16); arched(Y, 0, .74, .742, .381, .102, .5, .244, 16); box(S, m.concrete(.3), (0, 0, .03), (.95, .42, .1), .02); pic(sheet(0, .3), (0, -.144, .42), .62, .62, (0, 3436, 256, 256))
    # A carved bench with a hookah, for whoever insists on waiting
    with placed(at(5.1, 12.6, .15, RIGHT)):
        Q = m.wood((.3, .12, .05)); box(S, Q, (0, .1, .42), (1.7, .6, .07), .015); [cyl(S, Q, (sx * .76, sy, 0), (sx * .76, sy, .42), .045, .035, 8) for sx in (-1, 1) for sy in (-.12, .32)]; [bay(Q, -.56 + k * .56, .46, .56, .55, .2, .2, .42, .36, .04, 3, .03) for k in range(3)]; box(S, Q, (0, .38, 1.04), (1.75, .07, .07), .02)
    for p in ((-4.5, 13.2, .15), (-4.3, 8.2, .15), (4.6, -9.4, .15), (4.8, -8.4, .15)): stool(p, col=(.3, .13, .05))
    with placed(at(4.65, 1.2, .16, pi / 2)): street.bicycle((0, 0, 0), 0, .1)
    with placed(at(-4.5, -17, .16, -pi / 2)): street.bicycle((0, 0, 0), 0, .1)
    with placed(at(4.75, -25, .0, -pi / 2)): street.rickshaw((0, 0, 0), 0)
    adopt('props')
    for k, y in enumerate((-46, -14.5, -3)): s = 1 if k % 2 else -1; [sack((s * (5.45 - .1 * j), y + j * .55, .15), .27) for j in range(3)]
    for k, y in enumerate((-56, -45, -24, -12, -1, 9.5, 18)): bulbs((-6, y, 5.3), (6, y + 1, 5.3), .65, 17, WARM if k % 2 else (1, .5, .2))
    for y in (-50, -18, 5.5): garland((-6, y, 4.7), (6, y, 4.7), .5, 80, r=.05)
    for k, y in enumerate((-52, -20, -7)): s = 1 if k % 2 else -1; pole(s * 5.55, y, 7.4); wires((s * 5.5, y, 6.2), (-s * 5.6, y + 14, 6.4), 4, .6, k); r = random.Random(k); q = Matrix.Translation((s * 1.4, y + 6, 5.75)) @ Matrix.Rotation(.5, 4, 'Y'); prism(S, m.gloss(BRIGHT[k * 3 % 8], .6), [(0, -.34), (.3, 0), (0, .28), (-.3, 0)], -.004, .004, 0, q)
    use('rest')
    for s in (-1, 1):
        for k in range(8): y = 22.5 + k * 3.4; P = lime((.6, .46, .28), .5); cyl(S, P, (s * 4.3, y, 0), (s * 4.3, y, .75), .13, .1, 8); ball(S, P, (s * 4.3, y, .82), .13, n=8); k < 7 and tube(S, IRON(), [(s * 4.3, y + 3.4 * t / 6, .7 - .9 * t / 6 * (1 - t / 6)) for t in range(7)], .016, 4)
        [lamp_post(s * 5.6, y) for y in (25, 38)]; box(S, m.gloss((.045, .09, .025), .95), (s * 14, 27, .4), (13, 1.1, .75), .1); [ball(S, m.gloss(c, .9), (s * (8.2 + k * .55), 26.3, .5 + .1 * (k % 2)), .2, n=6) for k, c in enumerate([(.7, .25, .03), (.6, .05, .12), (.75, .5, .05)] * 7)]
    palm(-15.8, 45, 10.5, 2); palm(16.6, 46, 9, 5); palm(37, 47, 12, 7); tonga.tonga(at(-8.6, 30.5, .02, -.5)); tonga.tonga(at(9.4, 40, .02, 2.6))
def folk():
    M = lambda x, y, yaw, z=.15: at(x, y, z, yaw); fair, mid = (.36, .2, .115), (.3, .16, .09)
    person('vendor', M(-5.75, 10.9, LEFT + .12), mid, (.6, .56, .46), (.3, .28, .25), [((-.27, -.1, 1.14), (-.2, -.36, 1.14)), ((.27, -.08, 1.14), (.18, -.36, 1.1))], hat=('topi', (.66, .64, .58)), beard=True, belly=.03, vest=(.3, .1, .05))
    # "Pehle aap": two gentlemen at a door, neither of whom will go in first
    bow = [((-.27, -.12, 1.14), (-.42, -.36, 1.04)), ((.26, -.08, 1.12), (.08, -.2, 1.16))]
    person('aapA', M(4.45, 8.2, RIGHT + 2.45), fair, (.66, .6, .46), (.62, .6, .54), bow, kurta=.36, hat=('topi', (.1, .08, .07)), beard=True, hair=(.42, .41, .39), look=(8, 0, 0)); person('aapB', M(4.6, 9.75, RIGHT - .6), (.33, .18, .1), (.08, .13, .24), (.62, .6, .54), bow, kurta=.36, hat=('topi', (.35, .04, .05)), look=(8, 0, 0), belly=.04)
    person('sitter', M(-4.3, 8.2, LEFT + .9), (.28, .15, .085), (.25, .34, .3), (.16, .15, .15), [((-.28, -.12, 1.12), (-.16, -.34, 1.2)), ((.28, -.1, 1.1), (.18, -.33, .98))], seat=.48); person('sitter', M(5.1, 12.9, RIGHT), fair, (.62, .58, .48), (.6, .57, .5), [((-.28, -.12, 1.12), (-.16, -.34, 1.2)), ((.28, -.1, 1.1), (.18, -.33, .98))], seat=.48, hat=('cap', (.6, .58, .52)), beard=True, hair=(.45, .44, .42), vest=(.16, .06, .08), glasses=True)
    people.S = 'people'; people.woman(M(-4.05, 12.3, RIGHT + .3), (.62, .56, .46), (.45, .08, .2), (.4, .06, .16), (.35, .2, .115), True, False, True)
def crowd():
    M = lambda x, y, yaw, z=.15: at(x, y, z, yaw); step = [((-.27, .06, 1.12), (-.24, -.12, .92)), ((.27, -.04, 1.12), (.24, -.2, .98))]; talk = [((-.27, -.1, 1.14), (-.14, -.36, 1.2)), ((.27, 0, 1.12), (.27, -.1, .88))]
    person('talker', M(4.6, -9.4, RIGHT + .4), (.3, .16, .09), (.4, .1, .08), (.16, .15, .16), [((-.28, -.12, 1.12), (-.16, -.34, 1.2)), ((.28, -.1, 1.1), (.18, -.33, .98))], seat=.48); person('sitter', M(4.8, -8.4, RIGHT + 1.), (.36, .2, .12), (.6, .57, .48), (.55, .52, .45), [((-.28, -.12, 1.12), (-.16, -.34, 1.2)), ((.28, -.1, 1.1), (.18, -.33, .98))], seat=.48, hat=('cap', (.58, .56, .5)), beard=True)
    person('idler', M(-4.6, -6.4, .3), (.33, .18, .1), (.14, .28, .3), (.5, .47, .4), step, kurta=.42); person('porter', M(-4.55, -27, LEFT - 1.2), (.25, .13, .075), (.45, .2, .05), (.4, .38, .33), [((-.3, -.04, 1.5), (-.16, -.03, 1.78)), ((.27, .02, 1.12), (.25, -.1, .88))], wrap=(.45, .42, .36)); n = people.count(); [box('people', m.cloth(BRIGHT[k * 2]), (0, 0, 1.84 + .16 * k), (.6, .42, .15), .04, (0, 0, .1 * k), M(-4.55, -27, LEFT - 1.2)) for k in range(3)]; people.mark(n, 'head')
    person('talker', M(4.5, -39, RIGHT - .4), (.32, .17, .1), (.62, .58, .48), (.6, .57, .5), talk, kurta=.4, hat=('topi', (.62, .6, .54))); person('idler', M(4.6, -40.3, RIGHT + 2.3), (.35, .2, .11), (.3, .06, .1), (.15, .14, .15), step); people.S = 'people'; people.woman(M(-4.5, -45, pi), (.05, .28, .24), (.72, .5, .1), (.4, .05, .14), (.34, .19, .11), False, True); people.woman(M(4.5, -17, .2), (.6, .5, .5), (.5, .1, .3), (.35, .05, .2), (.36, .2, .12), True, True)
    # The balloon seller in the plaza
    Q = M(5.0, 21.6, RIGHT + .5, .02); person('idler', Q, (.26, .14, .08), (.55, .4, .12), (.2, .18, .16), [((-.27, -.1, 1.14), (-.2, -.34, 1.24)), ((.27, .02, 1.12), (.25, -.1, .88))]); n = people.count(); r = random.Random(4); h = V((-.2, -.36, 1.28))
    for k in range(17): p = V((-.2 + r.uniform(-.55, .55), -.36 + r.uniform(-.5, .5), 2.65 + r.uniform(-.5, .55))); ball('people', m.gloss(BRIGHT[k % 8], .12), p, .19, (1, 1, 1.18), Q, 12); tube('people', m.gloss((.6, .6, .6), .6), [h, p - V((0, 0, .2))], .003, 3, Q)
    people.mark(n, 'held')
def build():
    kit.SHEET = SHEET; road(); bazaar(); chowk_gate(); rumi(); skyline(); things()
    for k, (x, y, h, n, seed, big) in enumerate(TREES):
        with placed(at(x, y, .0) @ Matrix.Scale(big, 4)): street.tree(k, 0, 0, h, int(n * .62), seed)
    kit.FINE = .48; folk(); kit.FINE = .24; crowd()
