"""Mumbai on a monsoon evening: Marine Drive, wet, with the sea and its tetrapods on the left and the curved flats of the thirties on the right,
a local running beside the road, and the Gateway of India lit over the mouth of an underpass. The auto halts at y 0; the sea lies SEA under it."""
from kit import *; import kit, lucknow as lk, kolkata as kk
from lucknow import lime, lin, revolve, breads, bay
from kolkata import kettle, lit_block
def use(set_): global S; S = set_; kk.use(set_); kit.use(set_)
START, END = -67, 50
SHEET = ('mumbai', 3692)
RAMP = (15, 55, 4.7)
def fall(y): t = min(1, max(0, (y - RAMP[0]) / (RAMP[1] - RAMP[0]))); return -RAMP[2] * t * t * (3 - 2 * t)
EXPOSURE, LOOK = 1.0, 'AgX - Medium High Contrast'
SKY = ((.34, .4, .56), .62)
SUN = (V((-.75, 1, .3)), .7, (1, .5, .26), .5)
FRONT, TOP, WALL, SEA = 6.15, 19.5, -8.9, -2.1
LAMP = (1, .74, .42)

# ---------------------------------------------------------------- materials: everything is wet
@cached
def wet_tar():
    """Dark and damp after rain. The puddles, whose reflections must move as one passes, are drawn by the website."""
    n = N('wet'); grit = n.noise(70, detail=4, lo=.3, hi=.7); col = n.mix(grit, (.028, .029, .033), (.06, .06, .064)); col = n.mix(n.math('MULTIPLY', n.noise(.3, detail=9), .5), col, (.075, .068, .06)); n.bump(grit, .25, .006); return n.done(col, .52)
@cached
def wet_flags(a, b, scale):
    n = N('wetflags'); br = n.new('ShaderNodeTexBrick'); br.offset = .5; n.set(br.inputs['Vector'], n.pos); br.inputs['Scale'].default_value = scale; br.inputs['Mortar Size'].default_value = .018; n.set(br.inputs['Color1'], a); n.set(br.inputs['Color2'], b); n.set(br.inputs['Mortar'], dark(b, .3))
    pool = n.noise(.6, detail=5, lo=.52, hi=.62); col = n.mix(n.math('MULTIPLY', n.noise(1.6, detail=12), .5), br.outputs[0], dark(a, .4)); col = n.mix(pool, col, dark(a, .3)); return n.done(col, n.ramp(pool, 0, 1, .5, .2))
@cached
def sea_():
    n = N('sea'); foam = n.math('MULTIPLY', n.noise(.22, (.5, 1.6, 1), detail=12, rough=.75, lo=.56, hi=.68), .55); col = n.mix(n.noise(.05, detail=6), (.03, .075, .09), (.05, .1, .105)); col = n.mix(foam, col, (.42, .45, .44)); n.bump(n.math('ADD', n.noise(.5, (1.5, .5, 1), detail=6), n.math('MULTIPLY', n.noise(4, (1.4, .6, 1), detail=4), .22)), .5, .22); return n.done(col, .3)
flags_ = lambda: wet_flags((.3, .25, .22), (.23, .2, .19), 2.2)
ston = lambda: stone((.36, .32, .27), (.29, .26, .23), .4)

# ---------------------------------------------------------------- small things
def umbrella(M, col, r=.62, h=2.12, set_=None, shaft=True, k=8):
    """Open, its middle over the handle, scalloped between the ribs."""
    s = set_ or S; C = m.gloss(col, .38); e = lambda u: 1 - .06 * abs(sin(u * pi * k)); grid(s, C, lambda u, v: (r * sin(v * 1.25) / sin(1.25) * (1 - (1 - e(u)) * v) * cos(2 * pi * u), r * sin(v * 1.25) / sin(1.25) * (1 - (1 - e(u)) * v) * sin(2 * pi * u), h - r * .62 * (1 - cos(v * 1.25)) / (1 - cos(1.25)) + .03 * v * abs(sin(u * pi * k))), k * 5, 7, M, thick=.008)
    if shaft: cyl(s, IRON(), M @ V((0, 0, h - r * 1.75)), M @ V((0, 0, h + .07)), .009, n=6); torus(s, m.wood((.25, .12, .05)), (0, .035, h - r * 1.75), .035, .012, (1, 0, 0), M, 10, 5)
def palm(x, y, h, seed, lean=.1):
    """A coconut palm leaning from the wind off the sea; all its leaves are one shape."""
    r = random.Random(seed); B = m.bark(); d = V((lean + r.uniform(-.03, .03), r.uniform(-.05, .05), 1)); P0 = lambda t: V((x, y, 0)) + d * h * t + V((lean * h * .5 * t * t, 0, 0)); tube(S, B, [P0(t / 8) for t in range(9)], .15, 8); [torus(S, B, P0(k / 16), .16, .025, n=9, k=4) for k in range(1, 16)]; cyl(S, B, P0(0) - V((0, 0, .1)), P0(.05), .27, .16, 9); c = P0(1); v, f = [], []
    for k in range(24):
        a = k * 2.4; e = r.uniform(-.45, 1.1); q = V((cos(a) * cos(e), sin(a) * cos(e), sin(e))); s = V((-sin(a), cos(a), 0)); P = lambda t: c + q * 2.5 * t + V((.55 * t * t, 0, -1.5 * t * t))
        for t in range(1, 14):
            for z in (-1, 1):
                a0 = P(t / 14); w = P(t / 14 + .045) - a0; tip = a0 + s * z * .62 * (1 - .8 * abs(t / 14 - .42)) + q * .3 - V((-.06, 0, .22)); n = len(v); v += [a0, a0.lerp(tip, .45) + w, tip, a0.lerp(tip, .45) - w * .5]; f.append((n, n + 1, n + 2, n + 3))
        for t in range(6): n = len(v); a0, b0 = P(t / 6), P((t + 1) / 6); v += [a0 - s * .025, b0 - s * .02, b0 + s * .02, a0 + s * .025]; f.append((n, n + 1, n + 2, n + 3))
    me = bpy.data.meshes.new('palm'); me.from_pydata(v, [], f); me.update(); add(me, m.gloss((.11, .22, .05), .5), S); [ball(S, m.gloss((.2, .22, .04), .5), c + V((.2 * cos(j * 1.6), .2 * sin(j * 1.6), -.2)), .13, n=7) for j in range(4)]
def tetrapod(p, r_, seed):
    r = random.Random(seed); C = m.concrete(.17 + .07 * (seed % 3)); Q = Matrix.Translation(p) @ Matrix.Rotation(r.uniform(0, 6), 4, 'Z') @ Matrix.Rotation(r.uniform(-.5, .5), 4, 'X')
    for d in ((0, 0, 1), (.94, 0, -.33), (-.47, .82, -.33), (-.47, -.82, -.33)): d = V(d); cyl(S, C, Q @ (d * .05), Q @ (d * r_), r_ * .4, r_ * .25, 9)
def lamp(x, y, side=1, power=420):
    """The tall lamps that make the Queen's necklace."""
    G = m.paint((.3, .32, .33), .2); cyl(S, G, (x, y, 0), (x, y, .8), .15, .1, 10); cyl(S, G, (x, y, .8), (x, y, 7.6), .075, .05, 9); tube(S, G, [(x, y, 7.5), (x + side * .5, y, 7.95), (x + side * 1.7, y, 8.05)], .04, 6); box(S, G, (x + side * 1.7, y, 8.02), (.8, .26, .12), .04); box(S, m.glow(LAMP, 12), (x + side * 1.7, y, 7.95), (.64, .2, .02)); street.point((x + side * 1.7, y, 7.7), power, LAMP, .16)

# ---------------------------------------------------------------- shops
COUNTER = lambda iw, c, y=.1: box(S, m.gloss(c, .3), (0, y, .5), (iw, .7, .96), .02)
def pav(x, y, z, n=1, M=None): [box(S, m.gloss((.66, .36, .12), .55), (x + .1 * (k % 4), y + .1 * (k // 4 % 3), z + .055 + .085 * (k // 12)), (.096, .096, .08), .025, M=M, seg=2) for k in range(n)]
def karahi(x, y, z, r, M=None):
    K = m.gloss((.03, .028, .025), .35, .6); revolve(K, [(r * .5, 0), (r * .85, .08), (r, .2), (r * 1.06, .21)], (x, y, z), 20, M=M); cyl(S, m.gloss((.45, .22, .04), .06), (x, y, z + .13), (x, y, z + .135), r * .88, n=20, M=M); [ball(S, m.gloss((.72, .4, .08), .6), (x + r * .62 * math.sqrt(k / 9) * cos(k * 2.4), y + r * .62 * math.sqrt(k / 9) * sin(k * 2.4), z + .15), .055, M=M, n=8) for k in range(9)]; ball(S, m.glow((.25, .45, 1), 5), (x, y, z - .04), r * .5, (1, 1, .16), M, 10)
def vada_shop(iw, seed):
    lamp_in(0, iw, 2.95, (1, .82, .55), 200); box(S, tiles((.62, .5, .16), (.56, .44, .14), 5., .3), (0, 1.86, 1.6), (iw, .03, 3.)); COUNTER(iw, (.55, .07, .03)); karahi(-iw * .24, .1, .99, .4); [pav(iw * .02 + .45 * j, -.12, .98, 24) for j in range(int(iw * .4 / .45))]; [heap((iw * .02 + k * .24, .3, .99), .09, c) for k, c in enumerate([(.55, .07, .02), (.1, .35, .06), (.5, .3, .1)])]; shelves(0, iw - .1, 1.7, 1.4, 3, seed)
def bhel_shop(iw, seed):
    lamp_in(0, iw, 2.95, (1, .86, .62), 190); box(S, tiles((.2, .4, .26), (.62, .6, .5), 4., .3), (0, 1.86, 1.6), (iw, .03, 3.)); COUNTER(iw, (.06, .3, .14)); St = m.gloss((.55, .55, .53), .2, .9)
    for k in range(int(iw / .5)): X = -iw / 2 + .32 + k * .5; revolve(St, [(.14, 0), (.2, .1), (.22, .12)], (X, 0, .98), 14); heap((X, 0, 1.08), .185, [(.72, .6, .4), (.7, .42, .08), (.5, .05, .04), (.12, .35, .07), (.75, .7, .6), (.6, .35, .1)][(k + seed) % 6])
    [box(S, m.gloss((.74, .56, .22), .4), (-iw / 2 + .25 + k * .3, .1, 2.35 - .24 * (k % 3)), (.22, .1, .2), .03) for k in range(int((iw - .3) / .3))]; shelves(0, iw - .1, 1.7, 1.4, 4, seed)
def cafe(iw, seed):
    """An Irani cafe: mirrors, bentwood chairs, marble tables, jars of biscuits."""
    lamp_in(0, iw, 2.95, (1, .8, .52), 200); W = m.wood((.2, .08, .035)); box(S, lime((.52, .55, .42), .3), (0, 1.86, 1.6), (iw, .03, 3.)); box(S, W, (0, 1.82, .6), (iw, .05, 1.2)); [box(S, m.gloss((.3, .33, .34), .06, .9), (X, 1.82, 1.95), (.8, .03, 1.1)) for X in lin(-iw / 2 + .7, iw / 2 - .7, 3)]
    box(S, tiles((.6, .57, .5), (.1, .1, .1), 4., .2), (0, .8, .135), (iw, 2., .03))
    for X in lin(-iw / 2 + .8, iw / 2 - 1.9, 2):
        cyl(S, m.gloss((.62, .6, .56), .15), (X, .5, .78), (X, .5, .82), .36, n=20); cyl(S, IRON(), (X, .5, .1), (X, .5, .78), .035, n=6); [(cyl(S, W, (X + s * .55, .55, .5), (X + s * .55, .55, .54), .2, n=14), torus(S, W, (X + s * .72, .55, .82), .19, .018, (1, 0, 0), n=16, k=5), [cyl(S, W, (X + s * .55 + .14 * a, .55 + .14 * b, .5), (X + s * .55 + .17 * a, .55 + .17 * b, .12), .016, n=5) for a in (-1, 1) for b in (-1, 1)]) for s in (-1, 1)]; [cyl(S, m.gloss((.62, .6, .55), .2), (X + .12 * s, .45, .82), (X + .12 * s, .45, .89), .035, .042, 9) for s in (-1, 1)]
    box(S, W, (iw / 2 - .55, .1, .55), (1.0, .6, 1.05), .02); [(cyl(S, m.gloss((.6, .62, .58), .08), (iw / 2 - .95 + k * .27, .05, 1.08), (iw / 2 - .95 + k * .27, .05, 1.34), .11, n=12), cyl(S, m.gloss((.5, .05, .03), .3), (iw / 2 - .95 + k * .27, .05, 1.34), (iw / 2 - .95 + k * .27, .05, 1.38), .1, n=12), ball(S, m.gloss((.62, .36, .12), .7), (iw / 2 - .95 + k * .27, .05, 1.17), .095, n=8)) for k in range(4)]
def brolly_shop(iw, seed):
    lamp_in(0, iw, 2.95, (.85, .95, 1), 210); box(S, m.plaster((.3, .4, .42)), (0, 1.86, 1.6), (iw, .03, 3.)); COUNTER(iw, (.08, .14, .2))
    for k in range(int(iw / .75)): umbrella(Matrix.Translation((-iw / 2 + .6 + k * .75, .12, 1.36 + .1 * (k % 2))) @ Matrix.Rotation(pi / 2 - .25, 4, 'X') @ Matrix.Translation((0, 0, -1.72)), BRIGHT[(k * 3 + seed) % 8], .38, 1.9)
    for k in range(int(iw / .16)): cyl(S, m.gloss(BRIGHT[(k * 5 + seed) % 8], .4), (-iw / 2 + .14 + k * .16, 1.6, 1.2), (-iw / 2 + .14 + k * .16, 1.6, 2.05), .012, .035, 6)
def paper_shop(iw, seed): kk.book_shop(iw, seed)

# ---------------------------------------------------------------- flats of the thirties
CRM, OCH, PNK, MNT, YEL, GRY, WHT = (.6, .53, .4), (.55, .36, .16), (.52, .29, .24), (.33, .46, .4), (.6, .46, .2), (.42, .42, .41), (.62, .6, .55); BLU, GRN, BRN, MAR = (.05, .16, .28), (.04, .2, .13), (.18, .08, .04), (.32, .05, .05)
def pill(w, d, p=.42):
    """Half of a long oval, the plan of a balcony: from one end of the wall, out, and back."""
    return [(math.copysign(abs(cos(a)) ** p, -cos(a)) * w / 2, -d * abs(sin(a)) ** p) for a in [pi * k / 22 for k in range(23)]]
def round_balcony(x, z, w, d, wall, trim, r, wash=False):
    O = pill(w, d); L = len(O) - 1; q = lambda u: O[min(L, max(0, round(u * L)))]; W_, T = lime(wall, .9), lime(trim, .8)
    grid(S, W_, lambda u, v: (x + q(u)[0], q(u)[1], z - .12 + 1.02 * v), L, 2, thick=.1, smooth=True); grid(S, T, lambda u, v: (x + q(u)[0] * v, q(u)[1] * v, z - .1), L, 2); grid(S, T, lambda u, v: (x + q(u)[0] * v, q(u)[1] * v, z + .02), L, 2)
    for h, k in ((-.12, .05), (.32, .022), (.5, .022), (.68, .022), (.92, .05)): tube(S, T, [(x + a * 1.012, b * 1.012, z + h) for a, b in O], k, 5)
    if wash: [box(S, m.cloth(BRIGHT[(k * 3 + int(z * 7)) % 8]), (x - w * .32 + k * .42, -d * .55, z + 1.75), (.36, .02, .62), 0, (0, 0, .1 * (k % 3 - 1))) for k in range(int(w * .6 / .42))]; tube(S, IRON(), [(x - w * .4, -d * .55, z + 2.08), (x + w * .4, -d * .55, z + 2.08)], .006, 3)
def window(x, z, w, h, trim, lit, r, y=0.):
    T = m.paint((.6, .58, .52), .3); box(S, m.curtain([(1, .6, .26), (1, .72, .42), (.75, .9, 1)][r.randrange(3)], lit) if lit else m.glass(), (x, y - .015, z + h / 2), (w, .02, h)); [box(S, T, (x + s * w / 2, y - .04, z + h / 2), (.07, .1, h + .07)) for s in (-1, 1)]; [box(S, T, (x, y - .04, z + q), (w, .1, .07)) for q in (0, h * .7, h)]; n = max(1, round(w / .55)); [box(S, T, (x - w / 2 + w * k / n, y - .035, z + h / 2), (.035, .07, h)) for k in range(1, n)]
    if r.random() < .3: box(S, m.cloth([(.4, .1, .08), (.15, .25, .4), (.5, .4, .2)][r.randrange(3)]), (x - w * .28, y - .03, z + h * .5), (w * .4, .02, h * .92))
def flats(w, fl, wall, trim, sh, shop, sign, seed, plan, side=None, aw=None, tarp=False):
    """plan: r one round balcony and long windows, d two round balconies either side of a finned stair, l long balconies all the way."""
    r = random.Random(seed); P, T = lime(wall, 1.), lime(trim, .9); gh, fh, d = 3.35, 3.15, 5.; H = gh + fl * fh; f_ = 1 if seed % 2 else -1; L = lambda: .42 if r.random() < .62 else 0
    building(w, 0, wall, trim, sh, shop, sign, seed, awning=aw, side_sign=side, roof=False, crown=False); box(S, P, (0, d / 2, gh + fl * fh / 2), (w, d, fl * fh))
    brow = lambda x, z, q: (box(S, T, (x, -.28, z), (q, .58, .09), .04, seg=3))
    for f in range(fl):
        z = gh + f * fh; box(S, T, (0, -.03, z + .02), (w + .02, .14, .2), .01)
        if plan == 'l':
            round_balcony(0, z + .16, w - .3, 1.05, wall, trim, r, r.random() < .5); n = int(w / 2.1); [window((k - (n - 1) / 2) * w / n, z + .25, 1.5, 2.2, trim, L(), r) for k in range(n)]; brow(0, z + 2.72, w - .1)
        elif plan == 'd':
            for s in (-1, 1): X = s * w * .315; round_balcony(X, z + .16, w * .34, 1.1, wall, trim, r, r.random() < .4); window(X, z + .2, w * .24, 2.25, trim, L(), r); brow(X, z + 2.72, w * .35)
        else:
            X = f_ * w * .27; round_balcony(X, z + .16, w * .42, 1.15, wall, trim, r, r.random() < .4); window(X, z + .2, w * .3, 2.25, trim, L(), r); brow(X, z + 2.72, w * .43); X = -f_ * w * .24; window(X, z + .95, w * .42, 1.45, trim, L(), r); brow(X, z + 2.56, w * .48); [box(S, T, (X, -.05, z + q), (w * .46, .06, .07)) for q in (.35, .55, .75)]
            if r.random() < .5: street.ac(S, X, -.05, z + .1)
    if plan == 'd':       # the stair, glazed, between fins that run up past the roof
        box(S, P, (0, -.2, gh + (fl * fh + 1.6) / 2), (w * .26, .5, fl * fh + 1.6)); [box(S, T, (q * w * .07, -.55, gh + (fl * fh + 2.6) / 2), (.16, .5, fl * fh + 2.6), .04, seg=2) for q in (-1, 0, 1)]; [box(S, m.curtain((1, .7, .36), .45), (s * w * .035, -.46, gh + fl * fh / 2 + .2), (w * .045, .02, fl * fh - 1.0)) for s in (-1, 1)]
    for o, h, q in ((0, .3, w), (.3, .22, w * .7), (.52, .22, w * .42)): box(S, P if o else T, (0, .1, H + .12 + o + h / 2), (q + .12, .35, h), .02)
    box(S, T, (0, .1, H + .12), (w + .3, .62, .12), .04, seg=2)
    if seed % 3 == 0: cyl(S, IRON(), (0, .1, H + .8), (0, .1, H + 3.2), .03, n=6)
    if seed % 2: tank(w * .25, 2.4, H + .1)
    if tarp: C = m.gloss((.03, .14, .42), .3); grid(S, C, lambda u, v: (w * (u - .5) * .8 + .6, -.35 + 4 * v, H + .95 + .9 * sin(pi * min(1, v * 1.2)) * .5 - .5 * max(0, .15 - v) * 5 + .06 * sin(u * 17)), 24, 8, thick=.015)
FLATS = [(8.4, 4, CRM, WHT, GRN, 'shut', 7, 41, 'l', None, None), (8.8, 3, PNK, WHT, BLU, 'saree', 4, 42, 'd', 2, (MAR, (.62, .56, .45))), (8.0, 4, MNT, WHT, GRN, 'shut', 9, 43, 'r', None, None), (8.8, 3, YEL, WHT, BRN, bhel_shop, 2, 44, 'd', 1, ((.05, .28, .15), (.62, .56, .45))), (8.4, 4, WHT, CRM, BLU, paper_shop, 8, 45, 'r', 4, None),
         (8.8, 3, OCH, WHT, GRN, 'shut', 6, 46, 'l', None, None, True), (8.4, 4, CRM, WHT, BRN, cafe, 3, 47, 'd', 0, None), (8.4, 3, MNT, WHT, BLU, brolly_shop, 5, 48, 'r', 3, ((.05, .2, .4), (.62, .56, .45))), (9.0, 4, PNK, WHT, GRN, vada_shop, 1, 49, 'd', 1, ((.6, .4, .03), (.5, .06, .03))), (8.6, 3, YEL, WHT, BLU, bhel_shop, 9, 50, 'l', 2, None)]
def street_():
    use('near'); y = TOP
    for w, *rest in reversed(FLATS):
        y -= w / 2
        with placed(at(FRONT, y, 0, RIGHT)): flats(w - .08, *rest)
        y -= w / 2
    use('rest'); r = random.Random(5); y = -64
    while y < 6: w = r.uniform(9, 13); h = r.uniform(15, 27); box(S, lime(r.choice([CRM, OCH, PNK, GRY]), .9), (r.uniform(25, 28), y, h / 2), (9, w, h)); y += w + r.uniform(.5, 3)

# ---------------------------------------------------------------- the Gateway of India
def gateway(x=-15, y=97, yaw=-.16):
    """Four domed turrets round one tall arch, a hall on either side."""
    use('rest'); A, B = stone((.38, .25, .12), (.29, .185, .09), .7), lime((.34, .22, .11), .7); jali = m.curtain((1, .52, .16), .8); D = 5.
    with placed(at(x, y, .5, yaw)):
        box(S, stone((.36, .3, .24), (.3, .25, .2), .5), (0, 0, -.3), (46, 20, .9), .05); [box(S, stone((.36, .3, .24), (.3, .25, .2), .5), (0, -10.4 - k * .45, .0 - k * .16), (46 - k, .5, .5)) for k in range(4)]
        for s in (-1, 1):
            Q = Matrix.Rotation(0 if s < 0 else pi, 4, 'Z'); bay(A, 0, 0, 15.6, 17.4, 3.5, 7.6, 11.4, -D, D, 0, trim=B, M=Q, per=3)
            for e in (-1, 1):       # small doors beside the arch, a carved window over each
                bay(B, e * 5.7, 0, 2.6, 6.4, .85, 2.6, 4.1, -D - .12, .3, 0, back=jali, M=Q)
                bay(B, e * 5.7, 7.6, 2.6, 5.0, .85, 2.2, 3.6, -D - .12, .3, 0, back=jali, M=Q)
                bay(A, e * 13.2, 0, 10.6, 12.2, 1.75, 4.2, 6.6, -3.6, 3.6, 0, trim=B, M=Q); [bay(B, e * 13.2 + q, 0, 2.2, 6.2, .7, 2.6, 3.9, -3.72, .3, 0, back=jali, M=Q) for q in (-3.7, 3.7)]
            for o, h, k in ((13.2, .35, .35), (15.6, .3, .5), (17.3, .5, .9)): box(S, B, (0, -D - k / 2, o), (15.8 + k, k, h), .03, M=Q)
            for k in range(20): box(S, B, (-7.4 + k * .78, -D - .45, 16.75), (.26, .8, .55), .03, M=Q)
            for e in (-1, 1): box(S, B, (e * 13.2, -3.95, 12.2), (11, .8, .45), .03, M=Q); [box(S, B, (e * 13.2 - 5 + k * .77, -3.85, 11.75), (.22, .5, .4), M=Q) for k in range(14)]; [box(S, A, (e * 13.2 - 5 + k * .9, -3.9, 12.75), (.5, .3, .6), .03, M=Q) for k in range(12)]
            [box(S, A, (-7.4 + k * .82, -D - .55, 18.0), (.46, .3, .7), .03, M=Q) for k in range(19)]
        for e in (-1, 1): box(S, A, (e * 7.9, 0, 8.7), (.5, 2 * D, 17.4)); box(S, A, (e * 18.4, 0, 6.1), (.3, 7.2, 12.2)); box(S, B, (e * 13.2, 0, 12.3), (10.6, 7.4, .3))
        box(S, B, (0, 0, 17.4), (15.6, 10, .4)); revolve(B, [(4.4, 0), (4.3, .9), (3.4, 2.1), (1.8, 2.9), (.1, 3.2)], (0, 0, 17.5), 24)
        for a in (-1, 1):
            for b in (-1, 1):       # the turrets
                c = (a * 7.5, b * 4.9); cyl(S, A, (*c, 0), (*c, 18.4), 1.25, 1.12, 8); [cyl(S, B, (*c, z), (*c, z + .35), 1.45, 1.4, 8) for z in (6.2, 12.9, 15.4)]; cyl(S, B, (*c, 18.4), (*c, 18.8), 1.6, 1.5, 8)
                cyl(S, jali, (*c, 18.8), (*c, 21.2), .82, .82, 8); [cyl(S, B, (c[0] + 1.02 * cos(q), c[1] + 1.02 * sin(q), 18.8), (c[0] + 1.02 * cos(q), c[1] + 1.02 * sin(q), 21.2), .15, n=6) for q in [k * pi / 4 for k in range(8)]]; cyl(S, B, (*c, 21.2), (*c, 21.6), 1.6, 1.4, 8); revolve(B, [(1.25, 0), (1.3, .5), (1.05, 1.2), (.55, 1.75), (.16, 2.05), (.1, 2.7), (.02, 3.1)], (*c, 21.6), 16)
        for k in range(7): street.area((-15 + k * 5, -9.4, .7), (2.6, .5), 480, (1, .5, .16), (pi / 2 + .42, 0, 0))
        street.area((0, -1, .8), (4, 7), 420, (1, .62, .26), (pi, 0, 0)); [street.area((s * 7.4, -7, 16.9 + 1.2), (3, .5), 90, (1, .56, .22), (pi / 2 + .5, 0, 0)) for s in (-1, 1)]

# ---------------------------------------------------------------- the bay, the far shore, the railway
BAY = [(16, 176), (-20, 205), (-62, 214), (-104, 206), (-142, 184), (-176, 150), (-205, 108), (-226, 60), (-240, 10)]
def shore(t):
    k = min(len(BAY) - 2, int(t * (len(BAY) - 1))); f = t * (len(BAY) - 1) - k; a, b = V((*BAY[k], 0)), V((*BAY[k + 1], 0)); return a.lerp(b, f), (b - a).normalized()
def sea():
    use('rest'); W = sea_()
    for x0, x1, n in ((-24, -9.4, 14), (-60, -24, 7), (-160, -60, 4), (-420, -160, 2)):
        for a, b in zip(lin(-80, 66, n), lin(-80, 66, n)[1:]): grid(S, W, lambda u, v: (x0 + (x1 - x0) * u, a + (b - a) * v, SEA), 2, 2)
    for a, b in ((66, 95), (95, 140), (140, 230), (230, 420)):
        for x0, x1 in ((-420, -160), (-160, -80), (-80, -36), (-36, 20)): grid(S, W, lambda u, v: (x0 + (x1 - x0) * u, a + (b - a) * v, SEA), 2, 2)
    r = random.Random(21)
    for k in range(92): y = -66 + k * 1.42; q = k % 3; tetrapod((-10.7 - q * 1.15 + r.uniform(-.2, .2), y, SEA + .85 - q * .42), 1.15, k)
    # The far side of the bay, its lamps like beads on a string
    for k in range(92): p, d = shore(k / 91); ball(S, m.glow((1, .76, .42), 16), p + V((0, 0, 5.2)), .62, n=6)
    for k in range(60): (a, d), (b, _) = shore(k / 60), shore((k + 1) / 60); box(S, m.concrete(.2), (a + b) / 2 + V((0, 0, SEA / 2 + .3)), ((b - a).length + .4, 1.4, 3.4), 0, (0, 0, math.atan2(d.y, d.x)))
    t = .0
    while t < .985:
        w = r.uniform(11, 20); p, d = shore(min(1, t + .01)); n = V((d.y, -d.x, 0)); n = n if n.dot(p - V((-60, 60, 0))) > 0 else -n; h = r.uniform(9, 20) * (2.3 if r.random() < .3 and t > .22 else 1); c = p + n * r.uniform(9, 14)
        with placed(Matrix.Translation(c) @ Matrix.Rotation(math.atan2(-n.x, n.y) , 4, 'Z')): lit_block(0, 0, w, 10, h, dark(r.choice([CRM, PNK, YEL, GRY, WHT]), .42), r, .55)
        if r.random() < .45: h2 = r.uniform(26, 58) if t > .22 else 16; c2 = c + n * 22; box(S, lime((.12, .135, .17), .5), c2 + V((0, 0, h2 / 2)), (r.uniform(9, 14), 9, h2)); q = m.glow((1, .7, .4), 1.5); [box(S, q, c2 - n * 5.4 + V((d.x * u, d.y * u, z)), (1.6, 1.6, 1.5)) for z in [6 + 5 * j for j in range(int(h2 / 5) - 1)] for u in (-3, 0, 3) if r.random() < .4]; h2 > 40 and ball(S, m.glow((1, .1, .05), 12), c2 + V((0, 0, h2 + 1)), .6, n=6)
        t += w / 560
    for k in range(3): grid(S, m.dirt(), lambda u, v: (-20 + 260 * u, 190 + 40 * k + 40 * v, -.2), 4, 1)
def plaza():
    """The stone square round the Gateway, standing in the sea."""
    use('rest'); P = wet_flags((.34, .28, .23), (.26, .22, .19), 1.1); E = ston()
    for x0, x1 in ((-44, -26), (-26, -9), (-9, 9), (9, 44), (44, 120)):
        for y0, y1 in ((62, 78), (78, 96), (96, 124)): grid(S, P, lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, .12), 2, 2)
    grid(S, m.dirt(), lambda u, v: (9 + 200 * u, 124 + 90 * v, .1), 3, 3); box(S, E, (-44.2, 93, -1), (.6, 62, 2.6)); box(S, E, (-17, 124.2, -1), (54, .6, 2.6)); box(S, E, (-26, 61.8, -1), (36, .6, 2.6))
    for k in range(16): box(S, E, (-43 + k * 2.2, 62.2, .5), (.4, .4, .8), .04); box(S, IRON(), (-42 + k * 2.2, 62.2, .72), (2.2, .05, .05))
    for x, y in ((-37, 80), (8, 82), (16, 70), (-30, 66), (6, 104)): lamp(x, y, 1 if x < 0 else -1, 700)
DECK = 4.3
def rails():
    """The local's line on an old stone viaduct beside the road, high enough to be seen over the stalls."""
    use('rest'); X, W_ = 12.6, 4.6; A, B = stone((.3, .27, .23), (.23, .21, .19), .45), lime((.36, .32, .26), .9); Rl, G = m.gloss((.42, .4, .38), .3, .9), m.paint((.3, .32, .33), .4)
    for k in range(26):
        y = 15 + k * 7.6; near = y < 100
        with placed(at(X - W_ / 2, y + 3.8, 0, RIGHT)): bay(A, 0, 0, 7.6, DECK, 2.7, 1.5, 3.7, 0, W_ if near else .6, 0, trim=B if near else None)
        box(S, B, (X - W_ / 2 - .1, y + 3.8, DECK + .1), (.35, 7.6, .24)); box(S, A, (X - W_ / 2 + .05, y + 3.8, DECK + .42), (.22, 7.6, .5)); box(S, m.dirt(), (X, y + 3.8, DECK + .12), (W_ - .3, 7.6, .2)); near and box(S, m.concrete(.1), (X + W_ / 2, y + 3.8, DECK / 2), (.2, 7.6, DECK))
        if k % 3 == 1: cyl(S, G, (X + 2, y, DECK), (X + 2, y, DECK + 6.4), .12, .09, 8); tube(S, G, [(X + 2, y, DECK + 6.), (X, y, DECK + 5.6)], .045, 5)
    box(S, A, (X, 14.9, DECK / 2), (W_, .2, DECK)); [box(S, Rl, (X + s * .75, (a + b) / 2, DECK + .3), (.08, b - a, .14)) for s in (-1, 1) for a, b in ((15, 60), (60, 212))]; tube(S, IRON(), [(X, y, DECK + 5.5) for y in (15, 60, 110, 212)], .02, 4)
    for y0, y1 in zip(lin(TOP, 62, 6), lin(TOP, 62, 6)[1:]): box(S, ston(), (9.7, (y0 + y1) / 2, .5), (.28, y1 - y0, 1.0), .02); [box(S, IRON(), (9.7, y0 + .3 + k * .42, 1.35), (.03, .03, .8)) for k in range(int((y1 - y0) / .42))]; box(S, IRON(), (9.7, (y0 + y1) / 2, 1.72), (.05, y1 - y0, .05))
    r = random.Random(8); y = 14
    while y < 120: d = r.uniform(12, 18); lit = placed(at(33 + r.uniform(0, 4), y + d / 2, 0, -pi / 2)); y += d + 1; lit.__enter__(); lit_block(0, 0, d, 10, r.uniform(13, 30), dark(r.choice([CRM, PNK, YEL, GRY, WHT]), .5), r, .6); lit.__exit__(None, None, None)

# ---------------------------------------------------------------- road, promenade, underpass
def road():
    use('rest'); ys = [START - 2 + k * 4 for k in range(36)]; wp = lambda k: m.paint((.6, .58, .53), k, .35)
    for a, b in zip(ys, ys[1:]):
        if a >= 62: break
        z = fall; f = lambda v: a + (b - a) * v
        grid(S, wet_tar(), lambda u, v: (-3.64 + 7.28 * u, f(v), z(f(v)) + .02 * (1 - (2 * u - 1) ** 2)), 4, 2)
        if (a - START) % 8 == 2: grid(S, wp(.6), lambda u, v: (-.07 + .14 * u, a + 2.6 * v, z(a + 2.6 * v) + .034), 1, 2)
        grid(S, wp(.6), lambda u, v: (-3.25 + .1 * u, f(v), z(f(v)) + .02), 1, 2); grid(S, m.paint((.62, .42, .05), .6, .4), lambda u, v: (3.15 + .1 * u, f(v), z(f(v)) + .02), 1, 2)
        for s in (-1, 1):
            if b > 14: grid(S, m.concrete(.2), lambda u, v: (s * (3.6 + .5 * u), f(v), z(f(v)) + .012), 1, 2)
    for k in range(8): box(S, wp(.7), (-3.0 + k * .86, 5.4, .034), (.44, 1.9, .006))
    for a, b in zip(ys, ys[1:]):
        if a < 13: grid(S, flags_(), lambda u, v: (3.75 + 2.6 * u, a + (min(b, 15) - a) * v, .15), 2, 2); [grid(S, flags_(), lambda u, v: (x0 + (x1 - x0) * u, a + (min(b, 15) - a) * v, .15), 2, 2) for x0, x1 in ((-6.3, -3.75), (WALL + .35, -6.3))]
    for s in (-1, 1):
        for k in range(82): box(S, m.paint((.6, .57, .5) if k % 2 else (.05, .05, .045), .7, .4), (s * 3.66, START + .5 + k, .08), (.2, .97, .17), .025)
def drive():
    """The sea wall that everyone sits on, and round the ramp to the underpass."""
    use('near'); E, C = ston(), m.concrete(.34)
    for k in range(43): y = START + 1.5 + k * 3; box(S, C, (WALL, y, .36), (.95, 2.98, .46), .05, seg=2); box(S, E, (WALL - .1, y, -.9), (.8, 3, 2.1), 0)
    use('rest'); a, b, _ = RAMP; X = 4.05; ys = lin(15, 62, 10)
    for y0, y1 in zip(ys, ys[1:]): [grid(S, flags_(), lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, .15), 2, 2) for x0, x1 in ((WALL + .35, -X - .3), (X + .3, 9.6))]
    use('near')
    for s in (-1, 1):
        for k in range(10):
            y0 = a - 1 + k * 4.2; y1 = y0 + 4.16; f0, f1 = fall(y0), fall(y1); prism(S, tiles((.1, .3, .4), (.62, .6, .54), 1.2, .3) if k % 2 else lime((.42, .4, .37), 1.), [(y0, f0 - .3), (y1, f1 - .3), (y1, .55), (y0, .55)], 0, .3, 0, Matrix.Translation((s * X if s > 0 else -X - .3, 0, 0)) @ Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))))
            box(S, C, (s * (X + .15), (y0 + y1) / 2, .6), (.46, 4.2, .12), .02); [cyl(S, IRON(), (s * (X + .15), y0 + q, .65), (s * (X + .15), y0 + q, 1.2), .025, n=6) for q in (.2, 2.3)]; [box(S, IRON(), (s * (X + .15), (y0 + y1) / 2, z), (.05, 4.2, .05)) for z in (.92, 1.2)]
        for k in range(4): street.area((s * (X - .1), 26 + k * 8, fall(26 + k * 8) + 2.6), (.3, 2.5), 34, (1, .74, .44), (0, s * .9, 0))
    y = END + 4.5; box(S, C, (0, y + 2.5, .2), (2 * X + 1.4, 5.5, 1.1), .05); box(S, C, (0, y + 24, -2.6), (2 * X + 1.4, 40, .5))
    for k in range(17): box(S, m.paint((.75, .52, .03) if k % 2 else (.03, .03, .03), .7, .5), (-X + .24 + k * .5, y - .28, -.1), (.5, .06, .46), 0, (0, .5, 0))
    for s in (-1, 1): box(S, IRON(), (s * 1.6, y + .3, 1.2), (.12, .12, 1.)); street.area((s * 2.6, y + 3, -.6), (.5, 3), 260, (1, .74, .44), (0, 0, 0)); box(S, C, (s * (X + .3), y + 1.0, -2.6), (.8, 2.4, 5.3))
    box(S, IRON(), (0, y + .12, 1.5), (4.1, .1, 1.24)); pic(sheet(.5, .2), (0, y + .05, 1.5), 4.0, 4.0 * 300 / 1024, (0, 3136, 1024, 300))

# ---------------------------------------------------------------- things and people
TREES = [(28, 74, 5, 3600, 31, 1.8), (40, 82, 5, 3200, 5, 2.)]
def things():
    use('near'); St, W = m.gloss((.55, .55, .53), .22, .9), m.wood((.25, .12, .05))
    # Corn roasted on coals, under a big umbrella, by the sea wall
    with placed(at(-5.5, 9.2, .15, LEFT + .2)):
        T = m.paint((.05, .25, .42), .4); box(S, T, (0, 0, .62), (1.5, .75, .4), .02); [torus(S, m.gloss((.02, .02, .022), .8), (s * .5, -.42, .34), .3, .035, (0, 1, 0), n=22, k=6) for s in (-1, 1)]; [cyl(S, St, (s * .5, -.42, .34), (s * .5 + .28 * cos(a), -.42, .34 + .28 * sin(a)), .008, n=4) for s in (-1, 1) for a in [k * pi / 4 for k in range(8)]]; [box(S, W, (.62 * s, .25, .22), (.06, .06, .42)) for s in (-1, 1)]
        cyl(S, m.gloss((.05, .045, .04), .6), (-.35, 0, .82), (-.35, 0, .95), .2, .27, 16); [ball(S, m.glow((1, .24, .03), 8) if k % 3 else m.gloss((.02, .02, .02), .9), (-.35 + .19 * math.sqrt(k / 24) * cos(k * 2.4), .19 * math.sqrt(k / 24) * sin(k * 2.4), .95), .042, n=6) for k in range(24)]; street.point((-.35, 0, 1.12), 14, (1, .34, .08), .12)
        cob = lambda p, a, burnt=False, z=0.: (cyl(S, m.gloss((.75, .5, .1) if not burnt else (.42, .22, .05), .5), V(p), V(p) + V((.2 * cos(a), .2 * sin(a), z)), .034, .02, 8), cyl(S, m.gloss((.16, .32, .06), .6), V(p) - V((.1 * cos(a), .1 * sin(a), z / 2)), V(p) + V((.05 * cos(a), .05 * sin(a), 0)), .018, .04, 7))
        [cob((-.42 + .08 * k, -.1, 1.0), 1.4 + .1 * k, True) for k in range(3)]; [cob((.12 + .11 * (k % 5), -.24 + .02 * (k // 5), .86 + .07 * (k // 5)), 1.5 + .06 * (k % 3)) for k in range(15)]; [ball(S, m.gloss((.72, .68, .06), .5), (.62, .1 + .1 * k, .87), .04, n=7) for k in range(3)]
        umbrella(Matrix.Translation((.05, .1, -.02)), (.55, .05, .04), 1.35, 2.55, k=8, shaft=False); cyl(S, W, (.05, .3, .5), (.05, .1, 2.6), .025, n=6); ball(S, m.glow(LAMP, 22), (.05, 0, 1.98), .05); street.point((.05, -.1, 1.9), 60, (1, .7, .38), .06)
    with placed(at(-4.35, 5.2, .15, .25)):
        P, Y = m.paint((.66, .64, .58), .5, .4), m.paint((.75, .48, .03), .4, .35); arched(P, 0, 0, .74, 1.12, .1, .5, .24, 16); arched(Y, 0, .74, .742, .381, .102, .5, .244, 16); box(S, m.concrete(.3), (0, 0, .03), (.95, .42, .1), .02); pic(sheet(.04, .3), (0, -.144, .42), .62, .62, (0, 3436, 256, 256))
    # A vadapav stall under blue plastic
    with placed(at(5.35, 10.8, .15, RIGHT - .12)):
        box(S, m.gloss((.6, .42, .05), .35), (0, 0, .47), (2.1, .75, .88), .02); pic(sheet(.1, .2), (0, -.382, .52), 1.9, .386, row(1)); box(S, St, (0, 0, .93), (2.2, .85, .04), .01); karahi(-.65, .02, .96, .3); [pav(.0 + .44 * j, -.18, .95, 24) for j in range(2)]; [ball(S, m.gloss((.72, .4, .08), .6), (-.16 + .1 * (k % 3), .22 + .09 * (k // 3), 1.0), .055, n=8) for k in range(6)]; heap((.98, -.2, .96), .075, (.55, .06, .02)); heap((.98, .05, .96), .075, (.1, .34, .05))
        for sx in (-1.02, 1.02): [cyl(S, W, (sx, sy, .9), (sx, sy, 2.45), .025, n=6) for sy in (-.35, .4)]
        grid(S, m.gloss((.03, .16, .5), .22), lambda u, v: (-1.35 + 2.7 * u, -.95 + 1.6 * v, 2.4 + .3 * v - .16 * sin(pi * u) * sin(pi * v) + .02 * sin(u * 31) * (1 - v)), 30, 10, thick=.012); ball(S, m.glow(LAMP, 26), (0, -.15, 2.08), .055); street.point((0, -.25, 1.98), 80, (1, .72, .4), .05)
    with placed(at(4.42, 14.6, .15, RIGHT + 1.1)): [tube(S, IRON(), [(s * .6, .02, 1.65), (s * .6, .02, 0)], .035, 6) for s in (-1, 1)]; box(S, m.paint((.72, .5, .04), .3), (0, 0, 1.3), (1.66, .05, .6), .01); pic(sheet(.3, .1), (0, -.03, 1.3), 1.62, .54, (256, 3436, 768, 256))
    for y in (-60, -44, -28, -13, -2.5): lamp(-4.35, y, 1)
    for y in (19, 32, 46): lamp(-5.2, y, -1, 520)
    [palm(x, y, h, k, l) for k, (x, y, h, l) in enumerate([(4.75, -57, 7.2, -.08), (4.75, -40, 6.6, -.06), (4.8, -23.5, 7.4, -.08), (4.8, -7, 6.8, -.07)])]; use('rest'); [palm(x, y, h, k + 9, l) for k, (x, y, h, l) in enumerate([(7.4, 57, 5.6, -.05), (-32, 72, 7.4, .1), (-38, 88, 7, .1), (9, 92, 7.4, .06)])]; use('near')
    adopt('props')
    for y in (-51, -33, -15.5): bulbs((6.1, y, 5.4), (-4.3, y + 2, 7.2), .7, 16, WARM)
    use('near')
    for k, y in enumerate((-48, -20)): 
        with placed(at(4.9, y, .15, RIGHT)): street.bicycle((0, 0, 0), pi / 2, .1)
def held_umbrella(M, hand, col, r=.62): n = people.count(); umbrella(M @ Matrix.Translation((hand[0], hand[1], hand[2] - 1.03)), col, r, 2.12, 'people'); people.mark(n, 'held')
def folk():
    M = lambda x, y, yaw, z=.15: at(x, y, z, yaw); fair, mid, deep = (.35, .19, .11), (.29, .155, .09), (.23, .12, .07); up = [((-.29, -.1, 1.12), (-.2, -.3, 1.3)), ((.27, -.02, 1.12), (.22, -.14, .92))]; talk = [((-.27, -.1, 1.14), (-.14, -.36, 1.2)), ((.27, 0, 1.12), (.27, -.1, .88))]
    person('vendor', M(-6.35, 9.4, LEFT + .2), deep, (.5, .46, .36), (.2, .2, .24), [((-.27, -.1, 1.14), (-.16, -.4, 1.12)), ((.27, -.08, 1.14), (.16, -.38, 1.08))], wrap=(.12, .22, .4))
    # Two under one umbrella, looking for the sun
    people.S = 'people'; people.woman(M(-6.55, 13.6, pi - .5), (.08, .32, .42), (.7, .5, .12), (.6, .3, .08), fair, False, True); q = M(-7.15, 13.8, pi - .3); person('idler', q, mid, (.55, .12, .06), (.12, .13, .18), up); held_umbrella(q, (-.2, -.3, 1.3), (.62, .42, .04), .8)
    # The dabbawala, a crate of lunches on his head
    q = M(4.4, 7.7, RIGHT + 1.15); person('porter', q, mid, (.62, .6, .54), (.6, .57, .5), [((-.32, -.04, 1.5), (-.24, -.05, 1.84)), ((.27, .02, 1.12), (.25, -.1, .88))], hat=('topi', (.66, .64, .58)), kurta=.55); n = people.count(); W = m.wood((.36, .2, .09)); box('people', W, (0, 0, 1.9), (1.25, .5, .04), .01, M=q); [box('people', W, (0, s * .25, 1.97), (1.25, .025, .12), M=q) for s in (-1, 1)]; [box('people', W, (s * .62, 0, 1.97), (.025, .5, .12), M=q) for s in (-1, 1)]
    for k in range(10): c = (-.48 + .24 * (k % 5), -.11 + .22 * (k // 5)); T = m.gloss(BRIGHT[(k * 3) % 8], .3) if k % 3 == 0 else m.gloss((.6, .6, .58), .2, .85); cyl('people', T, q @ V((*c, 1.92)), q @ V((*c, 2.2)), .098, n=14); torus('people', m.gloss((.4, .4, .4), .25, .9), (*c, 2.06), .1, .008, (0, 0, 1), q, 14, 4)
    people.mark(n, 'head')
    person('vendor', M(6.05, 10.7, RIGHT - .12), mid, (.1, .2, .4), (.2, .18, .16), [((-.27, -.1, 1.14), (-.2, -.36, 1.14)), ((.27, -.08, 1.14), (.18, -.36, 1.1))], belly=.04)
    q = M(4.55, 10.0, LEFT - .15); person('talker', q, fair, (.62, .6, .55), (.14, .14, .18), talk, glasses=True); q = M(4.6, 11.9, LEFT + .3); person('idler', q, deep, (.5, .08, .08), (.15, .16, .2), up); held_umbrella(q, (-.2, -.3, 1.3), (.02, .02, .025), .66)
def crowd():
    M = lambda x, y, yaw, z=.15: at(x, y, z, yaw); up = [((-.29, -.1, 1.12), (-.2, -.3, 1.3)), ((.27, -.02, 1.12), (.22, -.14, .92))]; step = [((-.27, .06, 1.12), (-.24, -.12, .92)), ((.27, -.04, 1.12), (.24, -.2, .98))]; fair, mid = (.34, .19, .11), (.27, .145, .085)
    for x, y, yaw, top, legs, c in ((4.5, -18, RIGHT + pi - .5, (.55, .5, .4), (.14, .14, .17), (.02, .02, .025)), (-4.5, -24, .4, (.12, .25, .4), (.15, .14, .15), (.5, .04, .05)), (4.55, -45, -.3, (.5, .3, .08), (.13, .13, .15), (.04, .3, .2)), (-6.4, 24, 2.6, (.3, .34, .4), (.14, .14, .16), (.05, .2, .5))): q = M(x, y, yaw); person('idler', q, mid, top, legs, up); held_umbrella(q, (-.2, -.3, 1.3), c)
    # On the wall, backs to the road or not, soaked and happy
    person('sitter', at(WALL + .25, -7.5, .06, LEFT), fair, (.55, .14, .08), (.12, .14, .2), [((-.28, -.12, 1.12), (-.16, -.34, 1.2)), ((.28, -.1, 1.1), (.18, -.33, .98))], seat=.6); person('talker', at(WALL + .25, -8.5, .06, LEFT + .5), mid, (.1, .35, .3), (.2, .18, .16), [((-.27, -.1, 1.14), (-.14, -.36, 1.2)), ((.27, 0, 1.12), (.27, -.1, .88))], seat=.6)
    q = M(-7.6, -31, LEFT + .1); person('idler', q, fair, (.62, .56, .3), (.14, .14, .18), up); held_umbrella(q, (-.2, -.3, 1.3), (.7, .32, .04), .75); person('aapB', M(-7.9, -30.1, LEFT - .3), mid, (.2, .3, .5), (.16, .15, .15), step)
    person('sitter', at(WALL + .25, 18.5, .06, LEFT), mid, (.6, .55, .45), (.2, .12, .1), seat=.6)
    people.S = 'people'; people.woman(M(4.5, -28, RIGHT + pi + .3), (.08, .34, .16), (.7, .45, .08), (.55, .08, .1), mid, True, False, False); people.woman(M(-4.5, -39, .3), (.55, .1, .3), (.7, .55, .15), (.1, .08, .25), fair, False, True)
    person('reader', M(5.6, -13.2, RIGHT + .1), fair, (.6, .58, .52), (.35, .3, .24), [((-.3, -.12, 1.12), (-.12, -.36, 1.13)), ((.3, -.12, 1.12), (.12, -.36, 1.13))], glasses=True, hair=(.4, .39, .37)); n = people.count(); box('people', m.cloth((.6, .58, .52)), (0, -.4, 1.18), (.5, .02, .34), 0, (.4, 0, 0), M(5.6, -13.2, RIGHT + .1)); people.mark(n, 'held')
def build():
    kit.SHEET = SHEET; road(); street_(); gateway(); sea(); plaza(); rails(); drive(); things()
    for k, (x, y, h, n, seed, big) in enumerate(TREES):
        with placed(at(x, y, .0) @ Matrix.Scale(big, 4)): street.tree(k, 0, 0, h, int(n * .62), seed)
    kit.FINE = .48; folk(); kit.FINE = .24; crowd()
