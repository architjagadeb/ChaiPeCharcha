"""Kolkata at blue dusk with the lamps on: old houses with green shutters, an arch of coloured bulbs, and the Strand, where the river opens on the left
and the Howrah Bridge stands lit over the mouth of an underpass. The auto halts at y 0. The river lies RIV under the road."""
from kit import *; import kit, boats, lucknow as lk
from lucknow import lime, lin, revolve, tawa, breads, chhatri
def use(set_): global S; S = set_; lk.use(set_); boats.use(set_); kit.use(set_)
START, END = -67, 50
SHEET = ('kolkata', 3692)
RAMP = (15, 55, 4.7)
def fall(y): t = min(1, max(0, (y - RAMP[0]) / (RAMP[1] - RAMP[0]))); return -RAMP[2] * t * t * (3 - 2 * t)
EXPOSURE, LOOK = 1.15, 'AgX - Medium High Contrast'
SKY = ((.09, .17, .54), .2)
SUN = (V((.22, 1, .16)), .3, (1, .4, .26), .3)
FRONT, TOP_L, TOP_R, SHORE, RIV = 6.15, 3.6, 19.5, -9.7, -1.3
LAMP = (1, .7, .38)

# ---------------------------------------------------------------- materials
@cached
def river():
    n = N('river'); col = n.mix(n.noise(.04, detail=6), (.02, .035, .06), (.035, .045, .06)); n.bump(n.math('ADD', n.noise(1.1, (.5, 1.7, 1), detail=5), n.math('MULTIPLY', n.noise(6, (.5, 1.5, 1), detail=4), .3)), .3, .06); return n.done(col, .09)
@cached
def steel(c, e, k):
    """The bridge's steel under its floodlights, brighter low down."""
    n = N('steel'); sp = n.new('ShaderNodeSeparateXYZ'); n.set(sp.inputs[0], n.pos); n.set(n.b.inputs['Emission Color'], n.mix(n.ramp(sp.outputs[2], 8, 52), c, e)); n.set(n.b.inputs['Emission Strength'], n.ramp(sp.outputs[2], 4, 60, k, k * .55)); return n.done((.2, .2, .22), .6)
@cached
def books(k):
    """Spines side by side."""
    n = N('books'); br = n.new('ShaderNodeTexBrick'); br.offset = .37; mp = n.new('ShaderNodeCombineXYZ'); sp = n.new('ShaderNodeSeparateXYZ'); n.set(sp.inputs[0], n.pos); n.set(mp.inputs[0], sp.outputs[2]); n.set(mp.inputs[1], n.math('ADD', sp.outputs[0], sp.outputs[1])); n.set(br.inputs['Vector'], mp.outputs[0])
    br.inputs['Scale'].default_value = 3.2; br.inputs['Row Height'].default_value = .13; br.inputs['Brick Width'].default_value = .8; br.inputs['Mortar Size'].default_value = .01; a, b = [((.5, .06, .04), (.62, .5, .3)), ((.06, .2, .4), (.7, .62, .45)), ((.65, .36, .05), (.1, .3, .18)), ((.35, .08, .2), (.68, .64, .55))][k % 4]
    n.set(br.inputs['Color1'], a); n.set(br.inputs['Color2'], b); n.set(br.inputs['Mortar'], (.02, .015, .01)); return n.done(br.outputs[0], .75)
def flags_(): return tiles((.34, .27, .22), (.27, .21, .18), 2.6, .8)

# ---------------------------------------------------------------- shops
COUNTER = lambda iw, c, y=.1: box(S, m.gloss(c, .3), (0, y, .5), (iw, .7, .96), .02)
def bhar(x, y, z, k=1.): cyl(S, m.gloss((.42, .16, .07), .85), (x, y, z), (x, y, z + .085 * k), .028 * k, .042 * k, 8)
def kettle(x, y, z, M=None):
    A = m.gloss((.5, .5, .48), .3, .9); revolve(A, [(.14, 0), (.17, .05), (.17, .13), (.1, .22), (.03, .25)], (x, y, z), 14, M=M); tube(S, A, [(x + .14, y, z + .08), (x + .24, y, z + .13), (x + .29, y, z + .22)], .02, 6, M); tube(S, IRON(), [(x - .12, y, z + .2), (x, y, z + .37), (x + .12, y, z + .2)], .011, 5, M)
def tea_shop(iw, seed):
    lamp_in(0, iw, 2.95, (1, .74, .42), 190); box(S, tiles((.12, .3, .27), (.1, .25, .23), 5., .35), (0, 1.86, 1.6), (iw, .03, 3.)); COUNTER(iw, (.05, .2, .15)); shelves(0, iw - .1, 1.7, 1.3, 4, seed, 1.2)
    for k in range(int((iw - 1.4) / .2)): [bhar(iw / 2 - .2 - k * .13, -.1 + .13 * j, .98) for j in range(3)]
    for x in (-iw / 2 + .45, -iw / 2 + 1.0): cyl(S, m.concrete(.2), (x, .1, .97), (x, .1, 1.1), .2, .17, 12); ball(S, m.glow((1, .3, .06), 6), (x, .1, 1.09), .1, (1, 1, .3)); kettle(x, .1, 1.13)
    for k in range(6): cyl(S, m.gloss((.6, .65, .62), .08), (iw / 2 - .3 - k * .24, .33, .98), (iw / 2 - .3 - k * .24, .33, 1.24), .085, n=10); ball(S, m.gloss([(.7, .4, .12), (.75, .6, .35), (.4, .18, .06)][k % 3], .7), (iw / 2 - .3 - k * .24, .33, 1.1), .08, n=8)
def mishti_shop(iw, seed):
    lamp_in(0, iw, 2.95, (.95, .96, 1), 210); box(S, tiles((.66, .66, .62), (.6, .6, .57), 5., .25), (0, 1.86, 1.6), (iw, .03, 3.)); box(S, m.gloss((.6, .05, .06), .25), (0, .1, .4), (iw, .7, .8), .02); St = m.gloss((.55, .55, .53), .2, .9); W = m.gloss((.78, .76, .7), .3)
    n = int(iw / .52)
    for j, (y, z) in enumerate(((-.08, .86), (.2, 1.2), (.48, 1.54))):
        for k in range(n):
            X = -iw / 2 + .3 + k * .52; kind = (k + j * 2 + seed) % 5; box(S, St, (X, y, z), (.48, .3, .03)); box(S, St, (X, y + .15, z - .17), (.48, .02, .34))
            for a in range(4):
                for b in range(3):
                    p = (X - .165 + a * .11, y - .1 + b * .095, z + .055)
                    if kind == 0: ball(S, W, p, .05, n=8)     # rosogolla
                    elif kind == 1: ball(S, m.gloss((.35, .09, .03), .2), p, .05, n=8)
                    elif kind == 2: prism(S, m.gloss((.72, .52, .25), .6), [(-.045, -.03), (.045, -.03), (.03, .03), (-.03, .03)], -.035, .035, 0, Matrix.Translation(p))     # sondesh
                    elif kind == 3: a % 2 or cyl(S, m.gloss((.42, .16, .07), .85), (p[0] + .05, p[1], z + .01), (p[0] + .05, p[1], z + .12), .06, .075, 10); a % 2 or cyl(S, m.gloss((.72, .55, .4), .5), (p[0] + .05, p[1], z + .1), (p[0] + .05, p[1], z + .112), .068, n=10)     # doi in clay
                    else: box(S, m.gloss((.62, .3, .05), .5), p, (.085, .07, .05))
    [ball(S, W, (iw * .32 + .1 * cos(q * 2.4) * math.sqrt(q) * .35, 1.3 + .1 * sin(q * 2.4) * math.sqrt(q) * .35, 2.1), .05, n=8) for q in range(9)]
def book_shop(iw, seed):
    lamp_in(0, iw, 2.95, (1, .84, .6), 200); r = random.Random(seed)
    for k in range(int(iw / .5)):
        X = -iw / 2 + .27 + k * .5
        for j in range(6): box(S, books(k * 3 + j + seed), (X, 1.3 - .1 * (j < 2), .32 + j * .45), (.47, .42, .42), 0, (0, 0, r.uniform(-.05, .05)))
        h = r.uniform(.5, 1.15); box(S, books(k + seed), (X, .2, .13 + h / 2), (.42, .34, h), 0, (0, 0, r.uniform(-.12, .12))); box(S, m.gloss(BRIGHT[(k * 3 + seed) % 8], .5), (X, .2, .15 + h), (.36, .27, .035), 0, (0, 0, r.uniform(-.4, .4)))
def roll_shop(iw, seed):
    lamp_in(0, iw, 2.95, (1, .78, .5), 200); box(S, tiles((.62, .5, .2), (.55, .44, .18), 5., .3), (0, 1.86, 1.6), (iw, .03, 3.)); COUNTER(iw, (.55, .12, .03)); tawa(-iw * .2, .05, .99, .46); breads(iw * .1, .1, .98, 14); shelves(0, iw - .1, 1.7, 1.4, 3, seed)
    for j in range(5): [ball(S, m.gloss((.72, .56, .42), .5), (iw * .28 + a * .075, -.12 + b * .075, 1.0 + .05 * j), .036, (1, 1, 1.25), n=7) for a in range(5) for b in range(4)] if j % 2 == 0 and j < 3 else None
    [heap((iw * .02 + k * .2, -.14, .99), .07, c) for k, c in enumerate([(.5, .06, .12), (.1, .35, .06)])]
def fish_hotel(iw, seed):
    lamp_in(0, iw, 2.95, (.8, .95, 1), 190); box(S, tiles((.16, .36, .46), (.6, .62, .6), 4., .3), (0, 1.86, 1.6), (iw, .03, 3.)); box(S, m.concrete(.45), (0, .0, .72), (iw, .85, .12), .02); box(S, tiles((.5, .55, .55), (.42, .48, .5), 5.), (0, .1, .35), (iw - .1, .6, .7))
    for k in range(int(iw / .3)):      # hilsa, silver side by side on banana leaf
        X = -iw / 2 + .25 + k * .3; F_ = m.gloss((.6, .62, .64), .18, .7); ball(S, m.gloss((.08, .26, .05), .5), (X, -.05, .785), .3, (.45, 1.1, .03), n=8); ball(S, F_, (X, -.05, .84), .24, (.32, 1, .24), n=12); prism(S, F_, [(-.1, .0), (0, -.13), (.1, 0), (0, -.05)], -.015, .015, 0, Matrix.Translation((X, .26, .84)) @ Matrix.Rotation(-pi / 2, 4, 'X')); ball(S, m.gloss((.01, .01, .01), .1), (X + .05, -.23, .87), .018, n=6)
    for k in range(3): lk.deg((-iw * .3 + k * iw * .3, 1.35, .6), .3, [(.6, .3, .04), (.66, .62, .55), (.4, .1, .03)][k]); box(S, m.concrete(.3), (0, 1.35, .3), (iw, .7, .6))
def club(iw, seed):
    box(S, lime((.1, .26, .14)), (0, 1.86, 1.6), (iw, .03, 3.)); lamp_in(0, iw, 2.95, (1, .8, .5), 120); G = m.gloss((.8, .55, .15), .2, 1.)
    for k in range(int(iw / .5)): X = -iw / 2 + .35 + k * .5; box(S, m.wood((.25, .12, .05)), (X, 1.7, 1.9), (.44, .28, .03)); revolve(G, [(.09, 0), (.03, .04), (.025, .12), (.1, .2), (.12, .32)], (X, 1.68, 1.92), 10); box(S, m.gloss(BRIGHT[k % 8], .6), (X, 1.83, 2.6), (.34, .02, .24))
    for x in (-iw * .28, iw * .22): box(S, m.wood((.3, .15, .06)), (x, .9, .45), (1.1, .38, .06)); [box(S, m.wood((.3, .15, .06)), (x + q, .9, .22), (.06, .34, .42)) for q in (-.48, .48)]
def pharmacy(iw, seed):
    lamp_in(0, iw, 2.95, (.8, 1, .92), 220); box(S, m.gloss((.68, .7, .66), .3), (0, .15, .5), (iw, .6, .98), .02); box(S, m.gloss((.05, .35, .18), .3), (0, -.16, .85), (iw, .02, .14)); r = random.Random(seed)
    for j in range(6): z = .6 + j * .4; box(S, m.gloss((.6, .62, .58), .4), (0, 1.7, z), (iw - .1, .3, .03)); [box(S, m.gloss(r.choice([(.7, .7, .68), (.1, .35, .55), (.65, .3, .1), (.6, .08, .08), (.12, .4, .25)]), .4), (-iw / 2 + .16 + k * .15, 1.62, z + .11), (.12, .14, r.uniform(.12, .22))) for k in range(int((iw - .2) / .15))]
    P = m.glow((.1, 1, .4), 4); box(S, P, (iw / 2 - .35, -.3, 2.25), (.42, .05, .13)); box(S, P, (iw / 2 - .35, -.3, 2.25), (.13, .05, .42))

# ---------------------------------------------------------------- houses
CRM, OCH, RED, PNK, GRY, YEL, SEA = (.56, .47, .32), (.52, .33, .12), (.36, .1, .06), (.48, .25, .19), (.4, .39, .36), (.6, .43, .16), (.27, .38, .34)
W1, W2 = (.6, .55, .44), (.4, .33, .25); G, G2, B_, BR = (.03, .18, .1), (.06, .25, .2), (.05, .16, .28), (.2, .08, .04); AW = lambda a, b=(.62, .56, .45): (a, b)
def column(mat, x, y, z, h, r=.16):
    cyl(S, mat, (x, y, z), (x, y, z + h), r, r * .84, 12); box(S, mat, (x, y, z + .06), (r * 2.7, r * 2.7, .12)); torus(S, mat, (x, y, z + .16), r * 1.05, r * .22, n=12, k=5); cyl(S, mat, (x, y, z + h - .22), (x, y, z + h - .08), r * .9, r * 1.35, 12); box(S, mat, (x, y, z + h - .04), (r * 2.9, r * 2.9, .1))
def louvres(mat, x, y, z, w, h):
    n = int(h / .11); grid(S, mat, lambda u, v: (x + w * (u - .5), y - .04 * (round(v * 2 * n) % 2), z + h * (round(v * 2 * n) + round(v * 2 * n) % 2 * -.6) / (2 * n)), 1, 2 * n, smooth=False); [box(S, mat, (x + s * w / 2, y - .02, z + h / 2), (.06, .06, h)) for s in (-1, 1)]; [box(S, mat, (x, y - .02, z + q), (w, .06, .07)) for q in (0, h * .5, h)]
def bari(w, fl, wall, trim, sh, shop, sign, seed, up, side=None, aw=None, top=0):
    """An old Calcutta house: w windows with hoods, c a pillared veranda, b a long iron balcony, k a wooden gallery of louvres on brackets."""
    r = random.Random(seed); P, T = lime(wall, .9), lime(trim, .75); gh, fh, d = 3.35, 3.3, 5.; H = gh + fl * fh; W_ = m.paint(sh, .35)
    building(w, 0, wall, trim, sh, shop, sign, seed, awning=aw, side_sign=side, roof=False, crown=False)
    for f in range(fl):
        z = gh + f * fh; kind = up[f % len(up)]; back = 1.1 if kind == 'c' else 0; L = .62 if r.random() < .72 else 0; box(S, P, (0, (d + back) / 2, z + fh / 2), (w, d - back, fh)); f and box(S, T, (0, -.1, z + .04), (w + .06, .3, .16))
        for s in (-1, 1): X = s * (w / 2 - .13); [box(S, T, (X, -.04, z + .4 + k * .42), (.26, .12, .34), 0) for k in range(int(fh / .42) - 1)]; back and box(S, P, (X, .55, z + fh / 2), (.26, 1.1, fh))
        if kind == 'c':
            n = max(2, round(w / 1.7)); q = (w - .5) / n; box(S, P, (0, .55, z + fh - .22), (w, 1.1, .44)); box(S, m.concrete(.3), (0, .55, z + .06), (w, 1.1, .12)); railing(-w / 2 + .25, w / 2 - .25, .16, z + .1, .9, 1)
            [column(T, -w / 2 + .25 + q * k, .16, z + .12, fh - .52) for k in range(n + 1)]
            for k in range(n): X = -w / 2 + .25 + q * (k + .5); shuttered(X, z + .14, .95, 2.45, sh, 1.1, r.choice([.7, 1.7]), L if r.random() < .8 else 0, False); r.random() < .5 and louvres(W_, X, .16, z + 2.1, q - .3, .7)
            if L: ball(S, m.glow(LAMP, 9), (0, .55, z + fh - .62), .1); street.point((0, .5, z + fh - .8), 26, LAMP, .1)
        elif kind == 'k':
            n = max(3, round((w - .6) / .95)); q = (w - .6) / n; box(S, W_, (0, -.42, z + .1), (w - .5, .9, .14), .01); box(S, W_, (0, -.42, z + fh - .5), (w - .4, .96, .12), .01); box(S, m.curtain((1, .42, .1), .42 if L else .05), (0, -.55, z + 1.5), (w - .7, .02, 2.6)); [box(S, W_, (-w / 2 + .3 + (w - .6) * j / (3 * n), -.62, z + 1.95), (.045, .05, 1.6)) for j in range(3 * n + 1)]; [box(S, W_, (0, -.62, z + 1.2 + .5 * j), (w - .7, .05, .045)) for j in range(4)]; grid(S, m.paint((.3, .12, .07), .5), lambda u, v: ((w / 2 - .1) * (2 * u - 1), .0 - 1.05 * v, z + fh - .12 - .36 * v), 1, 1, thick=.04)
            for k in range(n): X = -w / 2 + .3 + q * (k + .5); louvres(W_, X, -.84, z + .2, q - .06, .95); r.random() < .62 and louvres(W_, X, -.84, z + 1.2, q - .06, 1.5)
            for k in range(4): prism(S, T, [(0, 0), (.8, 0), (.7, -.14), (.25, -.3), (0, -.75)], -.06, .06, 0, Matrix.Translation((-w / 2 + .45 + (w - .9) * k / 3, 0, z + .03)) @ Matrix.Rotation(-pi / 2, 4, 'Z')) if f else None
        elif kind == 'b': n = max(2, int(w / 1.75)); [shuttered((k - (n - 1) / 2) * (w / n), z + .22, .98, 2.4, sh, 0, r.choice([0, .9, 2.2]), L if r.random() < .7 else 0) for k in range(n)]; balcony(0, w - .5, z + .16, kind=1, plants=True, wash=r.random() < .5, seed=seed + f)
        else:
            n = max(2, int(w / 1.7)); q = (w - .4) / n
            for k in range(n):
                X = -w / 2 + .2 + q * (k + .5); a = (k + seed) % 2 if n == 3 else 0; shuttered(X, z + .7, .95, 1.8, sh, 0, r.choice([0, 0, .7, 1.9]), L if r.random() < .65 else 0, seed % 2 == 0); box(S, T, (X, -.16, z + 2.68), (1.35, .3, .09), .01); prism(S, T, [(-.62, 0), (.62, 0), (0, .3)], -.2, 0, 0, Matrix.Translation((X, 0, z + 2.72))) if (seed + k) % 2 == 0 else box(S, T, (X, -.1, z + 2.8), (1.1, .18, .1))
            if r.random() < .5: street.ac(S, r.uniform(-.3, .3) * w, -.05, z + .3)
    for o, h, dd in ((.14, .14, .3), (.0, .16, .5), (.12, .1, .62)): box(S, T, (0, -dd / 2 + .1, H + o + .02), (w + dd * .3, dd + .2, h), .01)
    [box(S, T, (-w / 2 + .15 + k * (w - .3) / int(w / .45), -.25, H - .1), (.13, .26, .2)) for k in range(int(w / .45) + 1)]; z = H + .2
    if top == 1:       # a pediment with the year nobody remembers
        prism(S, P, [(-w * .36, 0), (w * .36, 0), (w * .36, .55), (0, 1.5), (-w * .36, .55)], 0, .22, 0, Matrix.Translation((0, 0, z))); [box(S, T, (s * w * .18, -.04, z + 1.03), (math.hypot(w * .36, .95) + .1, .3, .12), 0, (0, s * math.atan2(.95, w * .36), 0)) for s in (-1, 1)]; torus(S, T, (0, -.03, z + .72), .27, .06, n=18, k=6)
    else:
        n = int(w / .3); box(S, T, (0, .06, z + .82), (w, .24, .12)); [cyl(S, T, (-w / 2 + .15 + k * (w - .3) / n, .06, z), (-w / 2 + .15 + k * (w - .3) / n, .06, z + .78), .07, .05, 6, caps=False) for k in range(n + 1)]
        for s in (-1, 1): box(S, T, (s * (w / 2 - .16), .06, z + .5), (.32, .32, 1.05), .01); revolve(T, [(.12, 0), (.2, .12), (.22, .26), (.1, .36), (.03, .5)], (s * (w / 2 - .16), .06, z + 1.0), 10)
    if seed % 3: tank(r.uniform(-.25, .25) * w, 2., H + .2)
    if seed % 2: X = r.uniform(-.3, .3) * w; tube(S, IRON(), [(X, 1.5, H), (X, 1.5, H + 2.6)], .02, 5); [tube(S, IRON(), [(X - .5 + .08 * k, 1.5, H + 2.1 + .13 * k), (X + .5 - .08 * k, 1.5, H + 2.1 + .13 * k)], .009, 4) for k in range(4)]
LEFTS = [(5.6, 2, OCH, W1, G, 'shut', 4, 1, 'wb', None, None, 0), (6.0, 2, RED, W1, G, book_shop, 2, 2, 'kw', 0, AW((.5, .3, .04)), 1), (5.4, 1, CRM, W1, G2, 'shut', 8, 3, 'c', None, None, 0), (6.2, 2, YEL, W1, G, mishti_shop, 1, 4, 'bw', 4, None, 1), (5.6, 2, PNK, W1, B_, 'shut', 9, 5, 'wk', None, None, 0),
         (5.8, 1, CRM, W2, BR, 'lights', 9, 6, 'b', None, None, 1), (5.8, 2, SEA, W1, G, 'saree', 3, 7, 'kc', None, AW((.5, .03, .05)), 0), (5.6, 2, RED, W1, G, book_shop, 2, 8, 'wb', 0, None, 0), (6.0, 1, OCH, W1, G2, 'shut', 7, 9, 'c', 3, None, 1), (5.6, 2, GRY, W1, G, fish_hotel, 6, 10, 'bk', None, AW((.05, .25, .4)), 0),
         (5.8, 2, CRM, W1, G, tea_shop, 0, 11, 'cw', 1, None, 1), (6.2, 2, YEL, W1, G, mishti_shop, 1, 12, 'kw', None, AW((.55, .04, .05)), 0)]
RIGHTS = [(5.8, 2, CRM, W1, G, 'shut', 6, 21, 'bw', None, None, 0), (5.6, 2, PNK, W1, G, 'glasses', 4, 22, 'wk', 2, None, 1), (6.0, 1, OCH, W1, G2, roll_shop, 5, 23, 'c', None, AW((.6, .2, .03)), 0), (5.6, 2, RED, W1, G, 'shut', 2, 24, 'kw', None, None, 0), (5.8, 2, SEA, W1, BR, pharmacy, 8, 25, 'wb', 2, None, 1),
          (6.0, 2, YEL, W1, G, book_shop, 2, 26, 'ck', 0, AW((.06, .28, .2)), 0), (5.6, 1, GRY, W1, B_, 'shut', 9, 27, 'b', None, None, 1), (5.8, 2, CRM, W1, G, 'saree', 3, 28, 'wc', 3, AW((.5, .03, .05)), 0), (5.6, 2, RED, W1, G, 'shut', 5, 29, 'bk', None, None, 0), (6.0, 1, PNK, W1, G, tea_shop, 0, 30, 'k', 1, None, 1),
          (5.8, 2, OCH, W1, G2, 'kirana', None, 31, 'cw', 4, AW(BR), 0), (5.8, 2, SEA, W1, G, 'shut', 4, 32, 'wb', None, None, 1), (6.0, 1, YEL, W1, G, roll_shop, 5, 33, 'c', None, AW((.55, .3, .03)), 1), (5.8, 2, RED, W1, G, club, 7, 34, 'kb', None, None, 0), (5.8, 2, CRM, W1, G, pharmacy, 8, 35, 'cw', 2, None, 1)]
def street_():
    use('near')
    for side, L_, y in ((-1, LEFTS, TOP_L), (1, RIGHTS, TOP_R)):
        for w, *rest in reversed(L_):
            y -= w / 2
            with placed(at(side * FRONT, y, 0, LEFT if side < 0 else RIGHT)): bari(w - .06, *rest)
            y -= w / 2
    use('rest'); r = random.Random(5)
    for s, top in ((-1, -6), (1, 12)):
        y = -64
        while y < top: w = r.uniform(7, 11); h = r.uniform(9, 15); box(S, lime(r.choice([CRM, OCH, PNK, GRY]), .8), (s * r.uniform(17, 21), y, h / 2), (9, w, h)); y += w + r.uniform(.5, 3)

# ---------------------------------------------------------------- the arch of coloured bulbs
def light_arch(y=-34):
    use('near'); B = m.wood((.3, .2, .09)); C = [(1, .05, .02), (1, .4, .01), (.02, 1, .1), (.03, .18, 1), (1, .03, .4), (1, .7, .3)]; dot = lambda x, z, c, r_=.055: bead(m.glow(C[c % 6], 1.9), (x, -.06, z), r_)
    with placed(at(0, y)):
        for s in (-1, 1):
            for x in (4.0, 5.3): tube(S, B, [(s * x, 0, 0), (s * x, 0, 7.4)], .06, 6)
            [tube(S, B, [(s * 4.0, 0, z), (s * 5.3, 0, z + .7)], .03, 5) for z in (.6, 2.2, 3.8, 5.4)]
            for j in range(4):       # a flower on each stage of the posts
                z = 1.1 + j * 1.45; [dot(s * 4.65 + .5 * cos(a), z + .5 * sin(a), j) for a in [k * pi / 7 for k in range(14)]]; [dot(s * 4.65 + .27 * cos(a), z + .27 * sin(a), j + 1) for a in [k * pi / 4 for k in range(8)]]; dot(s * 4.65, z, 5, .09)
            [dot(s * x, .6 + k * .3, k // 4) for x in (4.0, 5.3) for k in range(23)]
        top = lambda x: 6.1 + 1.5 * (1 - (x / 5.3) ** 2); [tube(S, B, [(x, 0, top(x) + q) for x in lin(-5.3, 5.3, 16)], .05, 6) for q in (0, 1.7)]; [tube(S, B, [(x, 0, top(x)), (x, 0, top(x) + 1.7)], .03, 5) for x in lin(-5.3, 5.3, 8)]
        for q, c in ((-.12, 5), (1.8, 3)): [dot(x, top(x) + q, c + (k % 2) * (q > 0)) for k, x in enumerate(lin(-5.4, 5.4, 58))]
        for j, x in enumerate(lin(-3.9, 3.9, 4)):
            z = top(x) + .85; R_ = 1.25 if j == 2 else .72
            for i, (q, n) in enumerate(((.98, 26), (.72, 18), (.42, 10))): [dot(x + R_ * q * (1 + .12 * cos(6 * a)) * cos(a), z + R_ * q * (1 + .12 * cos(6 * a)) * sin(a), i * 2 + j) for a in [k * 2 * pi / n for k in range(n)]]
            dot(x, z, 1, .12)
        for s in (-1, 1): street.area((s * 2.5, -.6, 5.6), (4, .5), 60, (1, .5, .5), (-.5, 0, 0))

# ---------------------------------------------------------------- the Howrah Bridge
def howrah():
    """A cantilever: two high towers, arms to the banks, a shallow span hung between. K-braces in every panel. Smaller than life, and nearer."""
    use('rest'); GD, VI = (1, .4, .06), (.4, .16, 1); A, Bm = steel(GD, VI, .6), steel(GD, VI, .24); half, arm, H = 95., 45., 47.; bar = lambda a, b, r_, mat=A: cyl(S, mat, a, b, r_, r_, 4, caps=False)
    def chords(s):
        t = abs(s) / half
        if t <= 1: return 15.5 + (H - 15.5) * t ** 2.1, 7.5 * (1 - t ** 1.6)
        q = (abs(s) - half) / arm; return H - 39 * q ** .82, 0.
    st = [-half - arm + arm * k / 6 for k in range(6)] + [-half + 2 * half * k / 24 for k in range(24)] + [half + arm * k / 6 for k in range(7)]
    with placed(at(-24, 231, 7.2, math.atan2(-82, 172))):
        for y in (-7.5, 7.5):
            for a, b in zip(st, st[1:]):
                (t0, b0), (t1, b1) = chords(a), chords(b); bar((a, y, t0), (b, y, t1), .95); bar((a, y, b0), (b, y, b1), .75)
                hi, lo = (a, b) if abs(a) > abs(b) else (b, a); (th, bh), (tl, bl) = chords(hi), chords(lo); mid = (lo, y, (tl + bl) / 2); bar((hi, y, th), mid, .5); bar((hi, y, bh), mid, .5)     # the K
            for a in st: t0, b0 = chords(a); bar((a, y, b0), (a, y, t0), 1.25 if abs(abs(a) - half) < .1 else .55); b0 > .4 and bar((a, y, 0), (a, y, b0), .28)
        for k, a in enumerate(st): t0, b0 = chords(a); bar((a, -7.5, t0), (a, 7.5, t0), .5, Bm); k and (bar((a, -7.5, t0), (st[k - 1], 7.5, chords(st[k - 1])[0]), .3, Bm), bar((a, 7.5, t0), (st[k - 1], -7.5, chords(st[k - 1])[0]), .3, Bm))
        for s in (-1, 1):
            [bar((s * half, -7.5, z), (s * half, 7.5, z + 9), .45, Bm) for z in (9, 18, 27, 36)]; [bar((s * half, 7.5, z), (s * half, -7.5, z + 9), .45, Bm) for z in (9, 18, 27, 36)]
            [box(S, stone((.36, .3, .25), (.3, .25, .2), 1.2), (s * half, y, -5), (7, 6, 9), .3) for y in (-7.5, 7.5)]; [ball(S, m.glow((1, .15, .08), 14), (s * half, y, H + 1.4), .7, n=8) for y in (-7.5, 7.5)]
        box(S, m.concrete(.2), (0, 0, -.4), (2 * (half + arm) + 60, 21, 1.6)); box(S, m.glow((1, .5, .16), 1.3), (0, -10.6, -.2), (2 * (half + arm) + 50, .2, .7))
        for k in range(48): ball(S, m.glow((1, .74, .42), 16), (-160 + k * 320 / 47, -9.6, 3.4), .55, n=6)
        r = random.Random(3)
        for k in range(26): x = r.uniform(-130, 130); box(S, m.gloss([(.7, .45, .03), (.5, .06, .05), (.5, .5, .48)][k % 3], .4), (x, -8.7, 1.4), (r.choice([4, 4, 9]), 2, 1.9), .3); box(S, m.glow((1, .85, .6), 9), (x + 3, -9.8, 1.), (.5, .1, .5))
def lit_block(x, y, w, d, h, wall, r, rate=.55, z0=0.):
    """A far house with some of its windows lit."""
    box(S, lime(wall, .6), (x, y, z0 + h / 2), (w, d, h)); box(S, lime(W2, .5), (x, y, z0 + h + .3), (w + .8, d + .8, .6)); g = m.glow((1, .6, .24), 2.2); c = m.glow((.75, .9, 1), 1.8); sx = w * .09
    for j in range(max(1, int(h / 3.4))):
        for k in range(max(2, int(w / 3.2))):
            if r.random() < rate: box(S, g if r.random() < .8 else c, (x - w / 2 + (k + .5) * w / max(2, int(w / 3.2)), y - d / 2 - .06, z0 + 1.9 + j * 3.4), (1.2, .1, 1.6), 0)
def banks():
    use('rest'); r = random.Random(12); far = lambda x: 296 + .16 * (x + 150); near = lambda y: 34 + .52 * (y - 62)
    # Water, in patches, so that what is near gets more of the picture
    W = river(); ys = lin(TOP_L - 4, 62, 9)
    for x0, x1, n in ((-16, SHORE, 9), (-30, -16, 5), (-70, -30, 3), (-420, -70, 1)):
        for a, b in zip(lin(ys[0], 62, n), lin(ys[0], 62, n)[1:]): grid(S, W, lambda u, v: (x0 + (x1 - x0) * u, a + (b - a) * v, RIV), 2, 2)
    for a, b in ((62, 85), (85, 120), (120, 180), (180, 340)):
        for x0, x1 in ((-420, -150), (-150, -60), (-60, -20), (-20, 15), (15, 120)): grid(S, W, lambda u, v: (x0 + (x1 - x0) * u, a + (b - a) * v, RIV), 2, 2)
    # The far bank: Howrah, its station with the square towers, chimneys, ghats, palms
    grid(S, m.dirt(), lambda u, v: (-420 + 700 * u, far(-420 + 700 * u) + 160 * v, -1 + 3.4 * min(1, v * 9)), 12, 9); x = -400
    while x < 210: w = r.uniform(9, 24); h = r.uniform(6, 17) * (1.5 if r.random() < .12 else 1); -132 < x < -40 or lit_block(x + w / 2, far(x) + r.uniform(16, 30), w, 9, h, r.choice([CRM, OCH, PNK, GRY, RED]), r, .5, 2); x += w + r.uniform(-1, 5)
    BK = lime((.42, .13, .08), .3); fx = far(-86) + 20
    lit_block(-86, fx, 84, 12, 12, (.42, .13, .08), r, .95, 2)
    for k in range(6): X = -124 + k * 15.2; box(S, BK, (X, fx - 5, 13), (6.4, 6.4, 22)); box(S, lime(W1, .3), (X, fx - 5, 24.4), (7.4, 7.4, .8)); cyl(S, BK, (X, fx - 5, 24.8), (X, fx - 5, 28.6), 4.4, .4, 4); [box(S, m.glow((1, .66, .3), 2.6), (X, fx - 8.3, z), (1.5, .1, 2.4)) for z in (8, 14, 20)]
    for x_, h in ((-190, 44), (-236, 36), (128, 40)): cyl(S, BK, (x_, far(x_) + 45, 0), (x_, far(x_) + 45, h), 2.4, 1.5, 12); ball(S, m.glow((1, .12, .06), 12), (x_, far(x_) + 45, h + .8), .8, n=8)
    for k in range(70): X = -390 + k * 8.6; ball(S, m.glow(LAMP if k % 4 else (.8, .92, 1), 15), (X, far(X) + 3, 4.6), .5, n=6)
    # The near bank on the right, and the houses along it
    P = lime((.45, .36, .25), .9)
    with placed(at(60, 32, 0, -pi / 2)):      # houses on the far side of the square
        x = -26
        for w, h, c in ((11, 10, OCH), (9, 13, RED), (13, 9, CRM), (10, 14, PNK), (12, 10, YEL)): lit_block(x + w / 2, 5, w, 10, h, c, r, .7); x += w + .4
    grid(S, m.dirt(), lambda u, v: (near(62 + 200 * v) + (260) * u, 62 + 200 * v, .1), 4, 8); y = 74
    while y < 215: d = r.uniform(10, 17); w = r.uniform(12, 20); h = r.uniform(8, 16); lit_block(near(y) + 10 + w / 2, y + d / 2, w, d, h, r.choice([CRM, OCH, PNK, RED, YEL]), r, .7); y += d + r.uniform(0, 3)
    for k in range(16): y = 66 + k * 9; ball(S, m.glow(LAMP, 15), (near(y) + 1.5, y, 4.4), .3, n=8); cyl(S, IRON(), (near(y) + 1.5, y, 0), (near(y) + 1.5, y, 4.2), .1, n=5)
    for k in range(20): y0, y1 = 62 + k * 7, 69 + k * 7; prism(S, P, [(0, RIV - .5), (7.98, RIV - .5), (7.98, .9), (0, .9)], -.3, .3, 0, Matrix.Translation((near(y0), y0, 0)) @ Matrix.Rotation(math.atan2(y1 - y0, near(y1) - near(y0)), 4, 'Z'))
def gpo(x=52, y=70):
    """A white domed office of the old Company days, lit from below."""
    use('rest'); W = lime((.66, .64, .58), .35)
    with placed(at(x, y, .1, -.62)):
        box(S, W, (0, 6, 5), (34, 12, 10)); box(S, W, (0, 6, 10.4), (35.4, 13.4, .8)); [column(W, -15.6 + k * 2.4, -1.2, .8, 8.8, .5) for k in range(14)]; box(S, W, (0, -1.0, .4), (35, 3.2, .8)); box(S, W, (0, -1.0, 10.2), (35, 3.0, 1.2)); [box(S, m.glow((1, .72, .4), 1.6), (-14.4 + k * 2.4, -.05, 4.4), (1.1, .1, 4.2)) for k in range(13)]
        cyl(S, W, (0, 5, 10.6), (0, 5, 16.6), 5.6, 5.4, 20); [column(W, 5.9 * cos(a), 5 + 5.9 * sin(a), 11, 5, .34) for a in [k * pi / 8 for k in range(8, 17)]]; cyl(S, W, (0, 5, 16.4), (0, 5, 17.2), 6.6, 6.4, 20); revolve(W, [(5.6, 0), (5.5, 1.8), (4.8, 3.8), (3.3, 5.5), (1.3, 6.5), (.9, 6.6), (.9, 8.2), (.1, 9.4)], (0, 5, 17.2), 24)
        for k in range(5): street.area((-13 + k * 6.5, -6, .6), (3, .6), 420, (1, .74, .42), (pi / 2 + .5, 0, 0))
        street.area((0, -3.4, 11.5), (6, 1), 700, (.8, .85, 1), (pi / 2 + .5, 0, 0))

# ---------------------------------------------------------------- ground
def road():
    use('rest'); ys = [START - 2 + k * 4 for k in range(36)]; Rl = m.gloss((.5, .48, .45), .25, .9)
    for a, b in zip(ys, ys[1:]):
        if a >= 62: break
        z = lambda y: fall(y); f = lambda v: a + (b - a) * v
        grid(S, tar(), lambda u, v: (-3.64 + 7.28 * u, f(v), z(f(v)) + .02 * (1 - (2 * u - 1) ** 2)), 4, 2)
        if (a - START) % 8 == 2: grid(S, m.paint((.62, .6, .54), .62, .8), lambda u, v: (-.07 + .14 * u, a + 2.6 * v, z(a + 2.6 * v) + .034), 1, 2)
        grid(S, m.paint((.62, .6, .54), .75, .8), lambda u, v: (-3.25 + .1 * u, f(v), z(f(v)) + .016), 1, 2)
        grid(S, stone((.3, .27, .25), (.23, .21, .2), .3), lambda u, v: (.62 + 2.32 * u, f(v), z(f(v)) + .042), 2, 2)       # setts between the tram's rails
        for x in (1.06, 2.5): grid(S, Rl, lambda u, v: (x - .035 + .07 * u, f(v), z(f(v)) + .062), 1, 2); grid(S, m.gloss((.01, .01, .01), .8), lambda u, v: (x + .04 + .05 * u, f(v), z(f(v)) + .056), 1, 2)
    for k in range(8): box(S, m.paint((.5, .48, .44), .8, .85), (-3.0 + k * .86, 5.4, .046), (.4, 1.9, .006))
    for s in (-1, 1):
        for a, b in zip(ys, ys[1:]):
            if b > 14: grid(S, m.concrete(.24), lambda u, v: (s * (3.6 + .5 * u), a + (b - a) * v, fall(a + (b - a) * v) + .012), 1, 2)     # gutter
            if a < 13: grid(S, flags_(), lambda u, v: (s * (3.75 + 2.6 * u), a + (min(b, 15) - a) * v, .15), 2, 2)
        for k in range(82): box(S, m.paint((.6, .57, .5) if k % 2 else (.05, .05, .045), .7, .85), (s * 3.66, START + .5 + k, .08), (.2, .97, .17), .025)
def strand():
    """The promenade over the river on the left, the square on the right, the mouth of the underpass between."""
    use('rest'); a, b, _ = RAMP; X = 4.05; St = stone((.4, .33, .26), (.33, .27, .22), .4)
    ys = [TOP_L, 9.3] + lin(15, 62, 10)
    for y0, y1 in zip(ys, ys[1:]): x0 = -6.35 if y0 < 14 else -X - .3; grid(S, flags_(), lambda u, v: (x0 + (SHORE - x0) * u, y0 + (y1 - y0) * v, .15), 2, 2)
    for y0, y1 in zip(lin(15, 62, 8), lin(15, 62, 8)[1:]): [grid(S, flags_(), lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, .15), 2, 2) for x0, x1 in ((X + .3, 9), (9, 18), (18, 40))]; grid(S, grass((.05, .09, .03)), lambda u, v: (40 + 80 * u, y0 + (y1 - y0) * v, .12), 2, 1)
    use('near')
    for k in range(int((62 - TOP_L) / 2.6)):      # iron railing on a stone kerb, open at the steps
        y = TOP_L + 1.3 + k * 2.6
        if 13 < y < 21: continue
        box(S, St, (SHORE, y, .0), (.34, 2.6, .9), .02); box(S, St, (SHORE, y - 1.3, .75), (.3, .3, .8), .02); ball(S, St, (SHORE, y - 1.3, 1.24), .15, n=10)
        with placed(at(SHORE, y, 0, pi / 2)): railing(-1.15, 1.15, 0, .42, .68, 1)
    for k in range(9): box(S, St, (SHORE - .1 - k * .42, 17, .06 - k * .17), (.46, 8.2, .2), .02)
    use('rest')
    for x0, x1 in ((SHORE, -X - .6), (X + .6, 33)):
        n = int((x1 - x0) / 2.4)
        for k in range(n): x = x0 + (x1 - x0) * (k + .5) / n; w = (x1 - x0) / n; box(S, St, (x, 61.8, .3), (w, .34, .5)); box(S, St, (x - w / 2, 61.8, .8), (.34, .34, 1.1)); [box(S, IRON(), (x, 61.8, z), (w, .06, .06)) for z in (.75, 1.0, 1.25)]
    for s in (-1, 1):
        for k in range(10):   # wall of the ramp
            y0 = a - 1 + k * 4.2; y1 = y0 + 4.16; f0, f1 = fall(y0), fall(y1); prism(S, tiles((.12, .28, .32), (.1, .23, .28), 1.4, .4) if k % 2 else m.concrete(.36), [(y0, f0 - .3), (y1, f1 - .3), (y1, .55), (y0, .55)], 0, .3, 0, Matrix.Translation((s * X if s > 0 else -X - .3, 0, 0)) @ Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))))
            box(S, m.concrete(.42), (s * (X + .15), (y0 + y1) / 2, .6), (.46, 4.2, .12), .02); [cyl(S, IRON(), (s * (X + .15), y0 + q, .65), (s * (X + .15), y0 + q, 1.25), .025, n=6) for q in (.2, 2.3)]; [box(S, IRON(), (s * (X + .15), (y0 + y1) / 2, z), (.05, 4.2, .05)) for z in (.95, 1.25)]
        for k in range(4): street.area((s * (X - .1), 26 + k * 8, fall(26 + k * 8) + 2.6), (.3, 2.5), 34, (1, .72, .4), (0, s * .9, 0))
    y = END + 4.5; C = m.concrete(.36); box(S, C, (0, y + 2.5, .2), (2 * X + 1.4, 5.5, 1.1), .05); box(S, m.concrete(.3), (0, y + 24, -2.6), (2 * X + 1.4, 40, .5))
    for k in range(17): box(S, m.paint((.75, .52, .03) if k % 2 else (.03, .03, .03), .7, .7), (-X + .24 + k * .5, y - .28, -.1), (.5, .06, .46), 0, (0, .5, 0))
    for s in (-1, 1): box(S, IRON(), (s * 1.6, y + .3, 1.2), (.12, .12, 1.)); street.area((s * 2.6, y + 3, -.6), (.5, 3), 260, (1, .72, .4), (0, 0, 0)); box(S, C, (s * (X + .3), y + 1.0, -2.6), (.8, 2.4, 5.3))
    box(S, IRON(), (0, y + .12, 1.5), (4.1, .1, 1.24)); pic(sheet(.5, .2), (0, y + .05, 1.5), 4.0, 4.0 * 300 / 1024, (0, 3136, 1024, 300))
def trident(x, y, power=70):
    """The city's own street light, three lamps on one post."""
    G_ = m.paint((.05, .12, .2), .2); cyl(S, G_, (x, y, 0), (x, y, .6), .17, .1, 10); cyl(S, G_, (x, y, .6), (x, y, 4.6), .065, .05, 10); [torus(S, G_, (x, y, z), .085, .03, n=10, k=5) for z in (.8, 2.4, 4.1)]; L_ = m.glow((1, .84, .6), 7)
    for s in (-1, 1): tube(S, G_, [(x, y, 4.1), (x + s * .3, y, 4.2), (x + s * .52, y, 4.5), (x + s * .52, y, 4.7)], .028, 6); cyl(S, L_, (x + s * .52, y, 4.7), (x + s * .52, y, 5.0), .1, .15, 10); cyl(S, G_, (x + s * .52, y, 5.0), (x + s * .52, y, 5.1), .19, .03, 10)
    cyl(S, L_, (x, y, 4.65), (x, y, 5.05), .11, .17, 10); cyl(S, G_, (x, y, 5.05), (x, y, 5.2), .21, .03, 10); street.point((x, y - .1, 4.45), power, (1, .74, .44), .25)

# ---------------------------------------------------------------- things and people
TREES = [(25, 33, 4.8, 5600, 3, 1.8), (36, 47, 4.8, 4800, 11, 1.9), (47, 40, 5, 4200, 5, 2.), (30, 58, 5, 3600, 23, 1.7), (72, 74, 5, 3000, 31, 2.4), (-13.5, -6, 4.6, 3600, 8, 1.6)]
def ghat():
    """A pillared pavilion at the water, where the steps go down."""
    use('rest'); W = lime((.6, .56, .47), .8)
    with placed(at(-22, 26, 0, .0)):
        box(S, stone((.36, .3, .25), (.3, .25, .2), .4), (0, 0, -.8), (7.4, 9.4, 2.), .04); [column(W, x, y, .2, 4.1, .27) for x in (-2.9, 0, 2.9) for y in (-3.9, 3.9)]; [column(W, x, y, .2, 4.1, .27) for x in (-2.9, 2.9) for y in (-1.3, 1.3)]
        box(S, W, (0, 0, 4.7), (6.8, 8.8, .7), .03); box(S, W, (0, 0, 5.1), (7.4, 9.4, .18), .03); prism(S, W, [(-3.6, 0), (3.6, 0), (0, 1.35)], -4.6, 4.6, 0, Matrix.Translation((0, 0, 5.18))); ball(S, m.glow(LAMP, 10), (0, 0, 3.7), .16); street.point((0, 0, 3.4), 170, LAMP, .2); box(S, W, (2.4, 0, .5), (.6, 5, .5), .03)
def nouka(M, lamp=True):
    """A country boat with a bamboo hood."""
    W = m.wood((.2, .1, .05)); boats.hull(W, 7.6, 1.5, .55, .7, M, 2.2); C = weave((.4, .27, .11), (.26, .17, .07), 60.); grid(S, C, lambda u, v: (.68 * cos(pi * u), -1.6 + 2.8 * v, .4 + 1.05 * sin(pi * u)), 12, 3, M, thick=.03); tube(S, W, [(.5, -3.3, 1.5), (.75, -4.4, -.2)], .035, 6, M)
    if lamp: p = M @ V((0, 1.3, .95)); ball(S, m.glow((1, .55, .18), 14), p, .07); street.point(p + V((0, 0, .02)), 9, (1, .56, .22), .05)
def rickshaw(M):
    """A hand-pulled rickshaw, resting on its shafts."""
    q = M @ Matrix.Translation((0, 0, .62)) @ Matrix.Rotation(-.2, 4, 'X') @ Matrix.Translation((0, 0, -.62)); K, Rd, W = m.gloss((.015, .015, .015), .5), m.gloss((.4, .02, .02), .35), m.wood((.2, .09, .04))
    for s in (-1, 1): torus(S, W, (s * .52, 0, .62), .58, .035, (1, 0, 0), M, 28, 6); [cyl(S, W, M @ V((s * .52, 0, .62)), M @ V((s * .52, .58 * cos(a), .62 + .58 * sin(a))), .014, n=4) for a in [k * pi / 6 for k in range(12)]]; tube(S, W, [(s * .36, .3, .75), (s * .36, -1.0, .8), (s * .3, -2.3, .95)], .025, 6, q)
    cyl(S, K, M @ V((-.56, 0, .62)), M @ V((.56, 0, .62)), .025, n=6); tube(S, W, [(-.3, -2.3, .95), (.3, -2.3, .95)], .022, 6, q); box(S, Rd, (0, .1, .95), (.8, .6, .2), .05, M=q, seg=3); box(S, Rd, (0, .4, 1.3), (.8, .12, .65), .05, M=q, seg=3); box(S, W, (0, .1, .78), (.88, .72, .1), .02, M=q); box(S, W, (0, -.45, .62), (.7, .3, .05), M=q)
    grid(S, K, lambda u, v: (.46 * (2 * v - 1), .62 - .85 * sin(u * pi * .62), 1.45 + .85 * sin(.25 + u * pi * .62) - .1 * abs(2 * v - 1) ** 3), 10, 6, q, thick=.02)
CARROM = (5.02, 7.9)
def things():
    use('near'); St = m.gloss((.55, .55, .53), .22, .9); W = m.wood((.25, .12, .05))
    # The tea stall over the river, by the halt
    with placed(at(-5.2, 9.3, .15, LEFT + .16)):
        box(S, m.gloss((.04, .2, .16), .35), (0, 0, .47), (2.3, .8, .88), .02); pic(sheet(.08, .2), (0, -.407, .52), 2.1, .427, row(0)); box(S, St, (0, 0, .93), (2.4, .9, .05), .01)
        for x in (-.75, -.25): cyl(S, m.concrete(.2), (x, .05, .95), (x, .05, 1.06), .19, .16, 12); ball(S, m.glow((1, .3, .06), 7), (x, .05, 1.05), .1, (1, 1, .3)); kettle(x, .05, 1.09)
        for k in range(9): [bhar(.12 + k * .105, -.3 + .11 * j, .955) for j in range(3)]
        for k in range(5): cyl(S, m.gloss((.6, .65, .62), .08), (.2 + k * .2, .22, .955), (.2 + k * .2, .22, 1.2), .08, n=10); ball(S, m.gloss([(.7, .4, .12), (.75, .6, .35), (.4, .18, .06)][k % 3], .7), (.2 + k * .2, .22, 1.07), .075, n=8)
        for sx in (-1.12, 1.12): [cyl(S, W, (sx, sy, .9), (sx, sy, 2.4), .025, n=6) for sy in (-.4, .4)]
        T = weave((.5, .06, .04), (.66, .6, .46), 14.); grid(S, T, lambda u, v: (-1.34 + 2.68 * u, -.85 + 1.45 * v, 2.36 + .32 * v), 20, 6, thick=.015); grid(S, T, lambda u, v: (-1.34 + 2.68 * u, -.86, 2.36 - .18 * v * (1 + .35 * abs(sin(u * 24)))), 60, 2, thick=.01)
        ball(S, m.glow((1, .7, .36), 26), (.1, -.1, 2.12), .055); tube(S, IRON(), [(.1, -.1, 2.15), (.1, -.1, 2.5)], .006, 4); street.point((.1, -.25, 2.0), 75, (1, .64, .3), .05)
    with placed(at(-4.35, 5.2, .15, .25)):
        P, Y = m.paint((.66, .64, .58), .5, .7), m.paint((.75, .48, .03), .4, .6); arched(P, 0, 0, .74, 1.12, .1, .5, .24, 16); arched(Y, 0, .74, .742, .381, .102, .5, .244, 16); box(S, m.concrete(.3), (0, 0, .03), (.95, .42, .1), .02); pic(sheet(.04, .3), (0, -.144, .42), .62, .62, (0, 3436, 256, 256))
    bench = lambda x, y, yaw, L_=1.6: [box(S, W, (0, 0, .44), (L_, .34, .06), .01, M=at(x, y, .15, yaw)), *[box(S, W, (q * L_ * .4, 0, .22), (.07, .3, .42), 0, M=at(x, y, .15, yaw)) for q in (-1, 1)]]
    bench(-6.6, 12.4, LEFT + .25); bench(-4.75, 13.0, RIGHT + .1, 1.4)
    # Carrom under a hanging lamp
    x, y = CARROM
    with placed(at(x, y, .15, .12)):
        box(S, m.wood((.55, .36, .16)), (0, 0, .86), (.8, .8, .03)); [box(S, W, (s * .42, 0, .88), (.06, .9, .08), .01) for s in (-1, 1)]; [box(S, W, (0, s * .42, .88), (.9, .06, .08), .01) for s in (-1, 1)]; [tube(S, W, [(a * .3, b * .3, .84), (a * .4, b * .4, 0)], .025, 5) for a in (-1, 1) for b in (-1, 1)]
        [cyl(S, m.gloss((.01, .01, .01), .6), (a * .35, b * .35, .876), (a * .35, b * .35, .879), .04, n=12) for a in (-1, 1) for b in (-1, 1)]; torus(S, m.gloss((.4, .03, .03), .5), (0, 0, .877), .1, .004, n=20, k=3)
        r = random.Random(4); [cyl(S, m.gloss((.02, .015, .01) if k % 2 else (.72, .6, .4), .3), (q := (.09 + .2 * r.random()) * cos(k * 2.4), p := (.09 + .2 * r.random()) * sin(k * 2.4), .876), (q, p, .89), .022, n=10) for k in range(13)]; cyl(S, m.gloss((.5, .02, .02), .3), (0, 0, .876), (0, 0, .89), .022, n=10); cyl(S, m.gloss((.7, .68, .6), .2), (.02, -.3, .876), (.02, -.3, .892), .03, n=12)
        cyl(S, m.gloss((.05, .25, .15), .4), (0, 0, 2.05), (0, 0, 2.25), .3, .05, 18, caps=False); ball(S, m.glow((1, .78, .45), 26), (0, 0, 2.08), .06); tube(S, IRON(), [(0, 0, 2.2), (0, 0, 3.3), (.9, 0, 3.6)], .008, 4); street.point((0, 0, 1.98), 95, (1, .72, .4), .06)
    for p in ((x - .05, y - .85, .15), (x + .05, y + .85, .15)): stool(p, .5, (.28, .13, .05))
    # The notice: today there is a match, work is tomorrow
    with placed(at(4.42, 11.4, .15, RIGHT + 1.15)): [tube(S, W, [(s * .55, 0, 1.5), (s * .62, -.12, 0)], .022, 5) for s in (-1, 1)]; tube(S, W, [(0, .02, 1.4), (0, .5, 0)], .02, 5); box(S, W, (0, 0, 1.18), (1.4, .03, .5)); pic(sheet(.35, .1), (0, -.02, 1.18), 1.36, .453, (256, 3436, 768, 256))
    # Books on the pavement, and other things along it
    for s, y, n in ((-1, -46, 4), (1, -31.5, 4), (-1, -23.5, 4)):
        with placed(at(s * 5.1, y, .15, LEFT if s < 0 else RIGHT)):
            box(S, W, (0, 0, .45), (n * .55, .7, .05)); [box(S, books(k + j), (-n * .275 + .27 + k * .55, .1 * j - .05, .48 + .15 + .16 * j), (.5, .3, .3), 0, (0, 0, .06 * (k % 3 - 1))) for k in range(n) for j in range(3)]; [box(S, books(k + 2), (-n * .275 + .27 + k * .55, .1, .22), (.5, .4, .38)) for k in range(n)]
    with placed(at(4.6, 1.2, .16, pi / 2)): street.bicycle((0, 0, 0), 0, .1)
    rickshaw(at(-4.5, -8.6, .15, .1)); rickshaw(at(4.6, -21.5, .15, .25))
    adopt('props')
    for k, y in enumerate((-52, -16, -2.5)): s = 1 if k % 2 else -1; [sack((s * (5.45 - .1 * j), y + j * .55, .15), .27) for j in range(3)]
    for k, y in enumerate((-57, -45, -24, -13, -2)): bulbs((-6, y, 5.6), (6, y + 1, 5.6), .7, 17, WARM if k % 2 else (.3, .6, 1))
    for k, y in enumerate((-60, -47, -21, -8, 13.6)): s = -1 if k % 2 else 1; pole(s * 5.55, y, 7.4) if y < 10 else None; tube(S, IRON(), [(s * (5.5 if y < 10 else 6.2), y, 6.1), (1.78, y, 5.75)], .02, 5); 0 < k < 4 and wires((s * 5.5, y, 6.4), (-s * 5.6, y - 12, 6.6), 6, .6, k)
    for a, b in zip((-67, -47, -21, -8), (-47, -21, -8, 13.6)): tube(S, m.gloss((.02, .02, .02), .5), [(1.78, a + (b - a) * t / 6, 5.7 - .12 * sin(pi * t / 6)) for t in range(7)], .014, 4)     # the tram's wire
    tube(S, m.gloss((.02, .02, .02), .5), [(1.78, y, 5.7 + fall(y)) for y in lin(13.6, 46, 9)] + [(1.78, 54.6, .3)], .014, 4); tube(S, IRON(), [(-5.9, 31, 4.3), (1.78, 32, 5.7 + fall(32)), (5.9, 33, 4.3)], .012, 4)
    for x, y in ((-5.9, 17.4), (-5.9, 31), (5.4, 21.5), (5.9, 33)): trident(x, y, 340 if y < 25 else 260)
    for y in (-53, -41, -25, -13, 1.5): s = 1 if y in (-53, -25, 1.5) else -1; street_lamp(s * 4.35, y, -s * 1.5, 6.6, (1, .76, .44)); street.point((s * 2.85, y, 6.5), 420, LAMP, .15)
    nouka(at(-12.6, 11.6, RIV, .12)); nouka(at(-14.6, 15.8, RIV, -.1)); use('rest'); [trident(x, y, 260) for x, y in ((-8.6, 45), (9, 47), (17, 56), (17, 30))]; nouka(at(-23, 39, RIV, .5)); nouka(at(-31, 62, RIV, -.3))
    # Phuchka: a basket of shells on a cane stand, a red pot, a lamp
    with placed(at(6.6, 23.5, .15, RIGHT + .35)):
        C = weave((.5, .33, .13), (.3, .19, .07), 40.); cyl(S, C, (0, 0, 0), (0, 0, .4), .3, .16, 16); cyl(S, C, (0, 0, .4), (0, 0, .82), .16, .34, 16); cyl(S, C, (0, 0, .82), (0, 0, .95), .55, .6, 20); [ball(S, m.gloss((.66, .4, .13), .5), (.42 * math.sqrt(q / 60) * cos(q * 2.4), .42 * math.sqrt(q / 60) * sin(q * 2.4), .99 + .2 * (1 - q / 60)), .045, n=7) for q in range(60)]
        cyl(S, m.gloss((.5, .05, .04), .5), (.36, -.1, .95), (.36, -.1, 1.15), .13, .16, 12); tube(S, IRON(), [(-.4, .3, 0), (-.4, .3, 2.1), (-.1, .1, 2.15)], .015, 5); ball(S, m.glow((1, .74, .4), 22), (-.1, .1, 2.05), .06); street.point((-.1, 0, 1.95), 120, (1, .7, .38), .06)
    # A jetty for the ferry
    box(S, m.paint((.08, .16, .22), .5), (-15.5, 41, RIV + .35), (6, 11, .7), .05); box(S, W, (-11, 41, -.4), (5, 1.6, .12), 0, (0, -.16, 0)); [cyl(S, IRON(), (-15.5 + sx * 2.6, 41 + sy * 4.8, RIV), (-15.5 + sx * 2.6, 41 + sy * 4.8, 2.2), .07, n=6) for sx in (-1, 1) for sy in (-1, 1)]; box(S, m.paint((.3, .1, .07), .6), (-15.5, 41, 2.25), (6.4, 11, .12)); street.point((-15.5, 39, 1.9), 60, (.85, .95, 1), .2); box(S, m.glow((.85, .95, 1), 8), (-15.5, 39, 2.14), (1.2, .06, .05))
DHOTI = (.62, .59, .52)
def folk():
    M = lambda x, y, yaw, z=.15: at(x, y, z, yaw); fair, mid, deep = (.35, .19, .11), (.29, .155, .09), (.23, .12, .07); sip = [((-.28, -.12, 1.12), (-.16, -.34, 1.2)), ((.28, -.1, 1.1), (.18, -.33, .98))]; talk = [((-.27, -.1, 1.14), (-.14, -.36, 1.2)), ((.27, 0, 1.12), (.27, -.1, .88))]
    person('vendor', M(-5.95, 9.4, LEFT + .16), mid, (.55, .5, .38), (.3, .28, .25), [((-.27, -.1, 1.14), (-.2, -.36, 1.14)), ((.27, -.08, 1.14), (.18, -.36, 1.1))], wrap=(.1, .2, .35), belly=.03)
    # Two friends at it since five o'clock
    person('talker', M(-6.6, 12.1, LEFT + .5), fair, (.6, .57, .48), (.6, .58, .52), talk, seat=.5, glasses=True, hair=(.42, .41, .39), kurta=.0, vest=(.18, .13, .07)); person('sitter', M(-6.65, 12.85, LEFT - .1), mid, (.12, .22, .3), (.14, .13, .14), sip, seat=.5, glasses=True); person('talker', M(-4.75, 13.0, RIGHT + .35), fair, (.5, .12, .06), (.58, .55, .48), talk, seat=.5, belly=.05, hat=('cap', (.4, .3, .18)))
    people.S = 'people'; people.woman(M(-4.25, 10.4, RIGHT + .5), (.72, .68, .58), (.6, .02, .03), (.55, .03, .05), fair, True, False, True)
    x, y = CARROM; reach = [((-.27, -.12, 1.14), (-.14, -.38, 1.02)), ((.27, -.1, 1.1), (.2, -.32, 1.02))]
    person('striker', M(x - .05, y - .85, pi), mid, (.05, .25, .5), (.13, .13, .15), reach, seat=.52); person('sitter', M(x + .05, y + .85, 0.), deep, (.6, .3, .04), (.2, .17, .13), reach, seat=.52, stache=False)
    person('talker', M(x + .85, y + .25, RIGHT + .1), fair, (.58, .56, .5), (.55, .52, .46), talk, kurta=.42, glasses=True, vest=(.08, .16, .12)); person('idler', M(x - .8, y + .55, LEFT + .25), deep, (.5, .05, .08), (.16, .16, .2), [((-.27, .02, 1.12), (-.22, -.16, .95)), ((.27, .02, 1.12), (.22, -.16, .95))])
def crowd():
    M = lambda x, y, yaw, z=.15: at(x, y, z, yaw); step = [((-.27, .06, 1.12), (-.24, -.12, .92)), ((.27, -.04, 1.12), (.24, -.2, .98))]; fair, mid = (.34, .19, .11), (.27, .145, .085)
    person('reader', M(5.35, -5, RIGHT + .2), fair, (.58, .56, .5), DHOTI, [((-.3, -.12, 1.12), (-.12, -.36, 1.13)), ((.3, -.12, 1.12), (.12, -.36, 1.13))], glasses=True, wrap=DHOTI, hair=(.4, .39, .37)); n = people.count(); box('people', m.gloss((.6, .2, .05), .7), (0, -.4, 1.18), (.26, .03, .2), 0, (.5, 0, 0), M(5.35, -5, RIGHT + .2)); people.mark(n, 'held')
    person('idler', M(-4.6, -12.4, .3), mid, (.14, .3, .22), (.15, .14, .15), step); person('porter', M(4.55, -24.6, RIGHT + 1.2), (.24, .13, .075), (.5, .45, .35), (.4, .38, .33), [((-.3, -.04, 1.5), (-.16, -.03, 1.78)), ((.27, .02, 1.12), (.25, -.1, .88))], wrap=(.3, .08, .08)); n = people.count(); [box('people', books(k), (0, 0, 1.83 + .17 * k), (.55, .4, .16), 0, (0, 0, .12 * k), M(4.55, -24.6, RIGHT + 1.2)) for k in range(3)]; people.mark(n, 'head')
    person('talker', M(-4.4, -22, LEFT + 2.6), fair, (.55, .4, .1), (.16, .15, .2), step, glasses=True); person('idler', M(-4.3, -44.4, LEFT + 2.8), mid, (.5, .08, .06), (.5, .47, .42), step, kurta=.4); people.S = 'people'; people.woman(M(4.4, -15, RIGHT + pi), (.68, .63, .5), (.05, .25, .15), (.05, .3, .2), fair, False, True); people.woman(M(-4.4, -29.5, pi), (.55, .06, .1), (.75, .5, .1), (.1, .05, .2), mid, True, True)
    person('vendor', M(7.15, 23.7, RIGHT + .35), mid, (.62, .3, .06), (.2, .2, .24), [((-.27, -.1, 1.14), (-.16, -.38, 1.12)), ((.27, -.08, 1.14), (.16, -.38, 1.1))], wrap=(.12, .3, .2)); people.S = 'people'; people.woman(M(5.75, 22.9, LEFT + .5), (.75, .4, .05), (.5, .04, .1), (.45, .05, .15), fair, False, True, True)
    person('idler', M(-8.8, 24, LEFT + .5), mid, (.3, .34, .4), (.14, .14, .16), step); people.S = 'people'; people.woman(M(-8.7, 25, LEFT - .3), (.1, .3, .45), (.7, .55, .2), (.5, .1, .1), fair, False, False)
def build():
    kit.SHEET = SHEET; road(); street_(); light_arch(); howrah(); banks(); gpo(); strand(); ghat(); things()
    for k, (x, y, h, n, seed, big) in enumerate(TREES):
        with placed(at(x, y, .0) @ Matrix.Scale(big, 4)): street.tree(k, 0, 0, h, int(n * .62), seed)
    kit.FINE = .48; folk(); kit.FINE = .24; crowd()
