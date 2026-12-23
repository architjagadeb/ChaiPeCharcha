"""Kanyakumari at sunset, where the road stops at the sea: a fishing village and its boats on the left, shell shops on the right,
and ahead the memorial on its rock, the tall poet beside it, and the sun going down between them. The auto halts at y 0, for good."""
from kit import *; import kit, lucknow as lk, kolkata as kk, mumbai as mu
from mathutils import noise as mn
from lucknow import lime, lin, revolve, bay, chhatri
from kolkata import column
from mumbai import palm, umbrella, COUNTER, CRM, GRY, WHT, YEL, PNK, MNT
def use(set_): global S; S = set_; mu.use(set_); kit.use(set_)
START, END = -67, 6
SHEET = ('kanyakumari', 3692)
RAMP = (15, 55, 0)
EXPOSURE, LOOK = 1.0, 'AgX - Medium High Contrast'
SKY = ((.5, .38, .56), .5)
SUN = (V((-.66, 1, .33)), 6.5, (1, .5, .19), .03)
FRONT, TOP, SEA, EDGE = 6.15, 10.5, -2.1, 17.5
LAMP, AQUA, SKYB = (1, .76, .46), (.16, .44, .46), (.2, .36, .52)
flags_ = lambda: tiles((.42, .33, .27), (.33, .26, .22), 2.2, .8)
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))

# ---------------------------------------------------------------- stuffs
@cached
def sand():
    n = N('sand'); col = n.mix(n.noise(.3, detail=10), (.5, .34, .2), (.36, .24, .15)); col = n.mix(n.math('MULTIPLY', n.noise(30, detail=5), .4), col, (.62, .46, .3)); n.bump(n.math('ADD', n.noise(3.2, detail=6), n.math('MULTIPLY', n.noise(40), .2)), .6, .06); return n.done(col, .95)
@cached
def rock():
    n = N('rock'); col = n.mix(n.noise(.9, detail=12, lo=.35, hi=.7), (.12, .085, .07), (.27, .19, .145)); n.bump(n.noise(2.4, detail=14), .9, .12); return n.done(col, .8)
@cached
def water():
    n = N('water'); col = n.mix(n.noise(.03, detail=6), (.03, .075, .1), (.05, .1, .115)); foam = n.math('MULTIPLY', n.noise(.2, (.5, 1.6, 1), detail=12, rough=.75, lo=.6, hi=.72), .4); col = n.mix(foam, col, (.5, .42, .4)); n.bump(n.math('ADD', n.noise(.5, (.5, 1.5, 1), detail=6), n.math('MULTIPLY', n.noise(3, (.6, 1.4, 1), detail=4), .25)), .5, .25); return n.done(col, .32)
@cached
def clay():
    """Rows of Mangalore tiles, red gone brown."""
    n = N('clay'); sp = n.new('ShaderNodeSeparateXYZ'); n.set(sp.inputs[0], n.pos); wv = n.math('SINE', n.math('MULTIPLY', n.math('ADD', sp.outputs[0], sp.outputs[1]), 26)); col = n.mix(n.noise(1.6, detail=8), (.42, .13, .055), (.26, .085, .045)); col = n.mix(n.ramp(wv, -1, .2), dark(col if isinstance(col, tuple) else (.3, .09, .04), .4), col); n.bump(wv, .5, .05); return n.done(col, .85)
def boulder(c, r, seed, s=(1, 1, .7), k=.32, n=18, mat=None):
    o = V((seed * 3.7, seed * 1.3, seed * 7.1)); c = V(c)
    def f(u, v): d = V((sin(pi * v) * cos(2 * pi * u), sin(pi * v) * sin(2 * pi * u), cos(pi * v))); q = r * (1 + k * mn.noise(d * 1.4 + o) + k * .45 * mn.noise(d * 3.6 + o)); return c + V((d.x * q * s[0], d.y * q * s[1], d.z * q * s[2]))
    grid(S, mat or rock(), f, n, n * 2 // 3)
def ground(x, y):
    """The lie of the land: level as far as the railing, then beach, with a headland to the left where the village stands."""
    head = smooth(-15, -27, x) * (1 - smooth(74, 96, y)); z = .06 - (.45 + 2.9 * smooth(EDGE, 47, y)) * (y > EDGE) * (1 - head); return z - .5 * smooth(-9, -13, x) * (y <= EDGE) * 0 + .14 * mn.noise(V((x * .3, y * .3, 0))) * (y > EDGE or x < -9)

# ---------------------------------------------------------------- boats, nets, shells
def vallam(M, a=AQUA, b=(.62, .06, .04), L=7., w=1.75, seats=True, set_=None):
    """The painted plank boat of this coast, high at both ends. Its keel is at 0."""
    s = set_ or S; hw = lambda t: w / 2 * (1 - abs(t) ** 2.3) + .03; rim = lambda t: .82 + .62 * abs(t) ** 2.6; keel = lambda t: .62 * abs(t) ** 4
    def hull(v0, v1, out=0.):
        def f(u, v): t = 2 * u - 1; e = 2 * v - 1; q = v0 + (v1 - v0) * abs(e); return V(((hw(t) + out) * (1 if e > 0 else -1) * sin(q * pi / 2) ** .8, L / 2 * t, keel(t) + (rim(t) - keel(t)) * (1 - cos(q * pi / 2)) ** .9))
        return f
    grid(s, m.gloss(a, .4), hull(0, .86), 26, 14, M, thick=.03)
    for e in (-1, 1): grid(s, m.gloss(b, .35), lambda u, v: V((e * (hw(2 * u - 1) + .012) * sin((.84 + .16 * v) * pi / 2) ** .8, L / 2 * (2 * u - 1), keel(2 * u - 1) + (rim(2 * u - 1) - keel(2 * u - 1)) * (1 - cos((.84 + .16 * v) * pi / 2)) ** .9)), 26, 2, M, thick=.03); tube(s, m.gloss((.75, .68, .5), .5), [V((e * hw(t), L / 2 * t, rim(t))) for t in lin(-1, 1, 15)], .035, 5, M)
    if seats: W_ = m.wood((.33, .2, .1)); [box(s, W_, (0, y, .62), (2 * hw(2 * y / L) * .92, .24, .04), M=M) for y in (-L * .27, 0, L * .27)]; box(s, m.gloss((.08, .08, .09), .4), (0, -L * .46, 1.42), (.26, .34, .42), .06, M=M); tube(s, W_, [(.3, -L * .3, .72), (.36, L * .34, .9)], .03, 5, M)
def net(a, b, h, sag=.35, col=(.12, .3, .36)):
    """A fishing net hung out to dry between two posts."""
    a, b = V(a), V(b); C = m.gloss(col, .8); W_ = m.wood((.3, .19, .1)); p = lambda u, v: a.lerp(b, u) + V((0, 0, h - (h - .35) * v - sag * 4 * u * (1 - u) * (1 - .5 * v))) + V((.1 * sin(u * 9 + v * 3), .1 * cos(u * 7), 0)); [cyl(S, W_, q, q + V((0, 0, h + .15)), .045, n=6) for q in (a, b)]; n = max(8, int((b - a).length / .22))
    for k in range(n + 1): tube(S, C, [p(k / n, j / 5) for j in range(6)], .008, 3)
    for j in range(8): tube(S, C, [p(k / n, j / 7) for k in range(n + 1)], .008 if j else .02, 3)
    [ball(S, m.gloss((.75, .3, .05), .4), p((k + .5) / 7, 1), .06, (1, 1, .8), n=7) for k in range(7)]
def conch(c, s, col, a=0.): M = Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(1.2, 4, 'X'); revolve(m.gloss(col, .3), [(.01, 0), (.1 * s, .1 * s), (.2 * s, .3 * s), (.17 * s, .4 * s), (.12 * s, .44 * s), (.12 * s, .5 * s), (.06 * s, .54 * s), (.06 * s, .6 * s), (.0, .68 * s)], (0, 0, 0), 12, M=M); ball(S, m.gloss((.75, .4, .32), .25), (0, .14 * s, .22 * s), .11 * s, (.6, .8, 1.5), M, 8)
SHELL = [(.72, .6, .48), (.7, .45, .34), (.74, .7, .62), (.55, .36, .24), (.66, .5, .5)]
def shells(iw, seed):
    lamp_in(0, iw, 2.95, (1, .8, .52), 190); box(S, lime(MNT, .5), (0, 1.86, 1.6), (iw, .03, 3.)); r = random.Random(seed)
    for j in range(4):
        z = 1.05 + .42 * j; box(S, m.wood((.3, .18, .09)), (0, 1.62, z), (iw - .1, .42, .03)); [conch((x, 1.6, z + .1), r.uniform(.5, .7), SHELL[r.randrange(5)], r.uniform(-.8, .8)) for x in lin(-iw / 2 + .25, iw / 2 - .25, int(iw / .34))]
    COUNTER(iw, (.08, .34, .38)); [conch((x, -.05 + .2 * (k % 2), 1.06), r.uniform(.5, .95), SHELL[k % 5], r.uniform(-1, 1)) for k, x in enumerate(lin(-iw / 2 + .2, iw / 2 - .2, int(iw / .27)))]
    for k in range(int(iw / .3)): x = -iw / 2 + .2 + k * .3; [bead(m.gloss(SHELL[(k + j) % 5], .35), (x + .015 * sin(j), -.28, 2.6 - .085 * j), .034) for j in range(r.randint(7, 13))]
def pearls(iw, seed):
    lamp_in(0, iw, 2.95, (1, .86, .68), 220); box(S, m.cloth((.16, .03, .12)), (0, 1.86, 1.6), (iw, .03, 3.)); COUNTER(iw, (.2, .05, .18)); r = random.Random(seed)
    for k in range(int(iw / .32)):
        x = -iw / 2 + .22 + k * .32; c = [(.78, .74, .7), (.75, .55, .5), (.1, .35, .4), (.6, .06, .08), (.78, .74, .7)][k % 5]
        for z in (2.45, 1.75): [bead(m.gloss(c, .15), (x + .1 * sin(a), 1.78, z - .22 + .22 * cos(a)), .017) for a in lin(0, 2 * pi, 20)]
        box(S, m.cloth((.03, .03, .05)), (x, .0, 1.0), (.24, .4, .03)); [bead(m.gloss(c, .15), (x + .08 * sin(a), .0 + .13 * cos(a), 1.03), .015) for a in lin(0, 2 * pi, 16)]
def fish(iw, seed):
    lamp_in(0, iw, 2.95, (.95, .96, 1), 200); box(S, tiles((.5, .62, .66), (.45, .57, .6), 5., .25), (0, 1.86, 1.6), (iw, .03, 3.)); box(S, m.concrete(.4), (0, .1, .42), (iw, 1., .8), .02); box(S, m.gloss((.7, .74, .78), .2), (0, .05, .87), (iw - .1, .95, .09), .02, (.12, 0, 0)); r = random.Random(seed)
    for k in range(int(iw / .17)):
        x = -iw / 2 + .16 + k * .17; c = [(.5, .53, .58), (.62, .28, .22), (.32, .38, .46), (.6, .58, .5)][(k // 4) % 4]; F = m.gloss(c, .18, .5); q = Matrix.Translation((x, r.uniform(-.08, .06), .96)) @ Matrix.Rotation(r.uniform(-.12, .12), 4, 'Z'); ball(S, F, (0, 0, 0), .2, (.26, 1, .2), q, 10); prism(S, F, [(-.02, -.0), (.02, 0), (.075, .13), (-.075, .13)], -.008, .008, 0, q @ Matrix.Translation((0, .19, 0)) @ Matrix.Rotation(-pi / 2, 4, 'X'))
    [cyl(S, m.gloss(BRIGHT[(k * 3) % 8], .4), (-iw / 2 + .4 + k * .7, 1.3, .1), (-iw / 2 + .4 + k * .7, 1.3, .55), .24, .28, 14) for k in range(int(iw / .75))]
def hats(iw, seed):
    lamp_in(0, iw, 2.95, (1, .82, .58), 180); box(S, lime(YEL, .6), (0, 1.86, 1.6), (iw, .03, 3.)); COUNTER(iw, (.5, .2, .05)); r = random.Random(seed)
    def hat(c, a, col): M = Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'X'); revolve(m.cloth(col), [(.24, .03), (.23, .0), (.13, .02), (.115, .11), (.08, .145), (.0, .15)], (0, 0, 0), 16, M=M); torus(S, m.cloth((.5, .04, .04)), (0, 0, .04), .124, .012, (0, 0, 1), M, 16, 4)
    [hat((x, 1.72, 1.4 + .46 * j), pi / 2, [(.62, .48, .26), (.7, .66, .56), (.2, .3, .42), (.55, .2, .12)][(k + j) % 4]) for k, x in enumerate(lin(-iw / 2 + .32, iw / 2 - .32, int(iw / .52))) for j in range(4)]; [hat((x, .05, .99 + .06 * j), 0, [(.62, .48, .26), (.7, .66, .56)][k % 2]) for k, x in enumerate(lin(-iw / 2 + .35, iw / 2 - .35, int(iw / .55))) for j in range(4)]
def photos(iw, seed):
    lamp_in(0, iw, 2.95, (1, .86, .64), 170); box(S, lime((.3, .32, .36), .5), (0, 1.86, 1.6), (iw, .03, 3.)); COUNTER(iw, (.08, .08, .1))
    for k, x in enumerate(lin(-iw / 2 + .5, iw / 2 - .5, int(iw / .85))):
        for j in range(3): z = 1.35 + .56 * j; box(S, m.wood((.2, .1, .04)), (x, 1.82, z), (.74, .03, .48), .01); [box(S, m.glow(c, .55), (x, 1.8, z - .15 + q * .1), (.66, .01, .1)) for q, c in enumerate(((.05, .1, .16), (.7, .2, .06), (.8, .35, .1), (.35, .2, .4)))]; ball(S, m.glow((1, .75, .3), 1.2), (x + .18 * ((k + j) % 3 - 1), 1.8, z), .055, (1, .15, 1), n=10)
def coconuts(c, n, seed, spread=.5, cols=((.2, .34, .06), (.27, .4, .08), (.62, .3, .04))):
    r = random.Random(seed); c = V(c)
    for k in range(n):
        lay = 0 if k < n * .55 else 1 if k < n * .85 else 2; a = k * 2.4; q = spread * (1 - .33 * lay) * math.sqrt(r.random()); ball(S, m.gloss(cols[r.randrange(len(cols))], .35), c + V((q * 1.5 * cos(a), q * sin(a), .12 + .2 * lay)), .135, (.92, .92, 1.15), n=10)

# ---------------------------------------------------------------- shops on the right, village on the left
MARO, GREEN = ((.42, .05, .05), (.62, .56, .45)), ((.05, .28, .2), (.62, .56, .45)); BLUE = ((.05, .2, .4), (.62, .56, .45))
SHOPS = [(8.0, 1, AQUA, WHT, 'shut', 7, 'w', 4, None), (7.6, 1, PNK, WHT, hats, 9, 'b', None, MARO), (7.6, 2, YEL, WHT, mu.vada_shop, 4, 'wb', 2, None), (7.6, 1, SKYB, WHT, fish, 2, 'w', 0, BLUE), (7.6, 2, CRM, WHT, photos, 6, 'bw', None, None),
         (7.6, 1, (.5, .24, .16), WHT, 'saree', 7, 'b', 4, GREEN), (7.6, 1, MNT, WHT, kk.tea_shop, 3, 'w', 2, MARO), (7.6, 2, WHT, SKYB, pearls, 5, 'wb', None, None), (7.6, 1, YEL, WHT, 'kites', 8, 'b', 3, BLUE), (7.4, 1, AQUA, WHT, shells, 1, 'w', 1, MARO)]
def slab_roof(w, d, z, over=.5, h=1.5, y0=0.):
    """A tiled roof, its ridge along the front."""
    T_ = clay()
    for s in (-1, 1): grid(S, T_, lambda u, v: (-(w / 2 + over) + (w + 2 * over) * u, y0 + d / 2 + s * (d / 2 + over) * (1 - v), z - .12 + h * v + .025 * abs(sin(u * w * 7))), int(w * 9), 5, thick=.05)
    [prism(S, lime(CRM, .9), [(y0, z), (y0 + d, z), (y0 + d / 2, z + h * .97)], s * w / 2 - .1, s * w / 2 + .1, 0, Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))) for s in (-1, 1)]; cyl(S, T_, (-(w / 2 + over), y0 + d / 2, z + h), (w / 2 + over, y0 + d / 2, z + h), .1, n=8)
def cottage(w, wall, door, seed, d=5.):
    """A fisherman's house, bright and low, with a veranda under tiles."""
    r = random.Random(seed); W_, T = lime(tuple(min(.85, c * 1.35) for c in wall), .5), lime((.75, .72, .66), .5); ball(S, m.glow(LAMP, 9), (w * .05, -.8, 2.12), .06, n=8); street.point((w * .05, -.85, 2.0), 34, (1, .68, .36), .06); box(S, W_, (0, d / 2, 1.45), (w, d, 2.9)); box(S, T, (0, -.02, .25), (w + .06, .1, .5)); slab_roof(w, d, 2.9); D = m.paint(door, .4); box(S, D, (-w * .12, -.03, 1.2), (.95, .06, 2.1), .01); box(S, T, (-w * .12, -.02, 2.32), (1.2, .06, .14))
    for x in (-w * .36, w * .22): box(S, T, (x, -.02, 1.55), (1.15, .05, 1.2)); box(S, m.glow((1, .62, .26), .5) if r.random() < .75 else m.glass(), (x, -.05, 1.55), (.95, .03, 1.)); [box(S, D, (x + q, -.07, 1.55), (.035, .03, 1.)) for q in (-.45, -.15, .15, .45)]
    grid(S, clay(), lambda u, v: (-w / 2 + w * u, -1.5 * (1 - v), 2.15 + .5 * v + .02 * abs(sin(u * w * 7))), int(w * 9), 3, thick=.05); [cyl(S, m.wood((.3, .18, .1)), (x, -1.4, .1), (x, -1.4, 2.2), .05, n=7) for x in lin(-w / 2 + .15, w / 2 - .15, 4)]; box(S, m.concrete(.35), (0, -.8, .12), (w, 1.7, .24), .02)
    [box(S, m.cloth(BRIGHT[r.randrange(8)]), (-w * .4 + .5 * k, -1.42, 1.72), (.4, .02, r.uniform(.5, .75))) for k in range(3)]; tube(S, IRON(), [(-w / 2 + .15, -1.42, 2.06), (w / 2 - .15, -1.42, 2.02)], .008, 3)
def street_():
    use('near'); y = TOP
    for k, (w, fl, wall, trim, shop, sign, up, side, aw) in reversed(list(enumerate(SHOPS))):
        y -= w / 2
        with placed(at(FRONT, y, 0, RIGHT)): building(w - .1, fl, wall, trim, (.05, .22, .3), shop, sign, 90 + k, up, side, (.5, 0), aw)
        y -= w / 2
    use('rest'); cols = [AQUA, PNK, YEL, SKYB, WHT, (.5, .24, .16), MNT]
    for k in range(9):
        with placed(at(-14.4 - .8 * (k % 2), -60 + k * 8.4, .0, LEFT + .06 * (k % 3 - 1))): cottage(5.6 + .5 * (k % 3), cols[k % 7], [(.05, .2, .36), (.36, .06, .05), (.06, .26, .16)][k % 3], k)
    for k, (x, y, a) in enumerate(((-23, 30, .8), (-25, 40, .7), (-30, 34, .8), (-24.5, 51, .5), (-32, 47, .7), (-38, 40, .8), (-33, 60, .4), (-41, 55, .5), (-27, 66, .3), (-45, 70, .3))):
        with placed(at(x, y, ground(x, y) - .05, LEFT - a)): cottage(5.6 + .5 * (k % 3), cols[(k * 3 + 1) % 7], [(.05, .2, .36), (.36, .06, .05), (.06, .26, .16)][k % 3], k + 20)
def church(x=-30, y=78, yaw=.5):
    """White, with many spires, as fishermen here build them."""
    use('rest'); W_ = lime((.66, .62, .55), .4); T = lime((.6, .5, .36), .4); L = m.glow((1, .6, .24), .7)
    def spire(cx, cy, z, r_, h): cyl(S, W_, (cx, cy, z), (cx, cy, z + h * .16), r_ * 1.05, n=8); cyl(S, W_, (cx, cy, z + h * .16), (cx, cy, z + h), r_, .04, 8); G_ = m.gloss((.75, .5, .15), .3, .9); box(S, G_, (cx, cy, z + h + .5), (.12, .12, 1.1)); box(S, G_, (cx, cy, z + h + .65), (.6, .12, .12))
    with placed(at(x, y, .0, yaw)):
        box(S, W_, (0, 10, 5.5), (11, 20, 11)); prism(S, clay(), [(-6, 10.8), (6, 10.8), (0, 15.6)], .4, 20); prism(S, W_, [(-5.6, 10.9), (5.6, 10.9), (0, 16.2)], -.3, .5)
        for s in (-1, 1): box(S, W_, (s * 6.4, .6, 8), (3.2, 3.2, 16)); [bay(W_, s * 6.4, z, 3.0, 4.4, .55, 2.6, 3.7, -1.1, .3, 0, trim=T, back=L if z > 9 else m.glass()) for z in (1.2, 6., 11.)]; spire(s * 6.4, .6, 16, 1.7, 7); [spire(s * 6.4 + a * 1.4, .6 + b * 1.4, 16, .32, 2.4) for a in (-1, 1) for b in (-1, 1)]
        box(S, W_, (0, .4, 10), (4, 3.4, 20)); spire(0, .4, 20, 2.1, 9.5); [spire(a * 1.8, .4 + b * 1.5, 20, .36, 3) for a in (-1, 1) for b in (-1, 1)]; bay(W_, 0, .1, 3.8, 6.4, 1.1, 3.4, 5.2, -1.5, .5, 0, trim=T, back=L); bay(W_, 0, 7.2, 3.8, 5, 1.0, 2.6, 4.2, -1.5, .3, 0, trim=T, back=L); bay(W_, 0, 13.4, 3.8, 5.4, .9, 2.8, 4.4, -1.5, .3, 0, trim=T, back=L); [bay(W_, s * 3.4, 1, 2.6, 7, .7, 4, 5.4, -.35, .3, 0, trim=T, back=L) for s in (-1, 1)]
        for q in (-5, 0, 5): street.area((q, -7, .5), (2, .6), 260, (1, .55, .2), (pi / 2 + .55, 0, 0))

# ---------------------------------------------------------------- what stands in the sea
def memorial(x=-23, y=156):
    """The rock where a monk sat for three days, and the hall built on it."""
    use('rest'); A, B, D = lime((.42, .24, .17), .3), lime((.56, .4, .28), .25), lime((.3, .17, .12), .3)
    for k, (dx, dy, r_, s) in enumerate(((0, 0, 19, (1.35, .8, .3)), (-14, -5, 9, (1.2, .8, .42)), (13, -6, 10, (1.2, .7, .34)), (3, -11, 7, (1.3, .7, .4)), (24, 0, 6, (1.2, .8, .3)), (-24, -2, 5, (1.2, .8, .35)))): boulder((x + dx, y + dy, SEA + .4), r_, k + 5, s, .3, 26)
    with placed(at(x, y, SEA + 5.2, 0)):
        box(S, B, (0, 0, .3), (42, 17, 1.4), .1); [box(S, B, (0, -8.6 - .5 * k, .2 - .3 * k), (9 - .0 * k, .6, .5)) for k in range(6)]; [box(S, B, (-20.4 + k * 1.36, -8.3, 1.5), (.3, .3, 1.0)) for k in range(31)]; box(S, B, (0, -8.3, 2.05), (42, .4, .2)); z = 1.
        box(S, A, (3, 1, z + 3.1), (17, 10, 6.2)); [column(B, -5 + k * 2.0, -4.9, z, 5.6, .34) for k in range(9)]; box(S, B, (3, -.2, z + 6.2), (19.4, 13, .7), .1); box(S, A, (3, .2, z + 7.0), (17, 10.6, 1.)); [box(S, m.glow((1, .55, .2), .7), (-4 + k * 2., -4.05, z + 2.6), (.9, .06, 3.2)) for k in range(8)]
        def tower(cx, cy, z0, r_, h):
            cyl(S, A, (cx, cy, z0), (cx, cy, z0 + h), r_, n=8); [column(B, cx + r_ * cos(a), cy + r_ * sin(a), z0, h, r_ * .1) for a in [pi / 8 + k * pi / 4 for k in range(8)]]; [box(S, m.glow((1, .55, .2), .6), (cx + r_ * .95 * cos(a), cy + r_ * .95 * sin(a), z0 + h * .45), (r_ * .06, r_ * .4, h * .55), 0, (0, 0, a)) for a in [-pi / 2 + k * pi / 4 for k in (-1, 0, 1)]]; cyl(S, B, (cx, cy, z0 + h), (cx, cy, z0 + h + .1 * r_), r_ * 1.3, r_ * 1.2, 16)
            revolve(D, [(r_ * a, r_ * b) for a, b in ((1.05, .1), (1.1, .4), (1.03, .85), (.84, 1.3), (.55, 1.72), (.24, 2.05), (.1, 2.2))], (cx, cy, z0 + h), 24, 8, .05); G_ = m.gloss((.8, .5, .14), .25, .9); [ball(S, G_, (cx, cy, z0 + h + r_ * q), r_ * k, n=8) for q, k in ((2.26, .13), (2.46, .08))]; cyl(S, G_, (cx, cy, z0 + h + 2.4 * r_), (cx, cy, z0 + h + 2.85 * r_), r_ * .03, .01, 5)
        tower(5, 1, z + 7.4, 3.5, 3.4); [tower(5 + a * 5.8, 1 + b * 3.6, z + 7.4, 1.05, 1.7) for a in (-1, 1) for b in (-1, 1)]; box(S, A, (-12.5, 0, z + 2.), (7, 7, 4)); box(S, B, (-12.5, 0, z + 4.1), (8.2, 8.2, .5), .1); [column(B, -15.6 + k * 2.07, -4., z, 3.7, .24) for k in range(4)]; tower(-12.5, 0, z + 4.3, 1.8, 1.5)
        for k in range(4): street.area((-12 + k * 8, -9.6, 1.6), (3, .6), 420, (1, .5, .16), (pi / 2 + .55, 0, 0))
def poet(x=13, y=148):
    """The poet of the Kural in stone on his plinth, three fingers raised for the three parts of his book."""
    use('rest'); A, B = lime((.4, .31, .25), .45), lime((.5, .39, .3), .3)
    for k, (dx, dy, r_, s) in enumerate(((0, 0, 13, (1.25, .85, .34)), (-10, -4, 6, (1.2, .8, .4)), (10, -5, 7, (1.2, .8, .32)), (1, -9, 5, (1.4, .8, .4)))): boulder((x + dx, y + dy, SEA + .3), r_, k + 15, s, .3, 24)
    with placed(at(x, y, SEA + 4.0, .06)):
        for k, (w, h) in enumerate(((17, 1.6), (15, 1.4), (13, 5.6), (11.4, 1.0), (10, 3.4))): z = sum(q[1] for q in ((17, 1.6), (15, 1.4), (13, 5.6), (11.4, 1.0), (10, 3.4))[:k]); box(S, B if k % 2 else A, (0, 0, z + h / 2), (w, w * .8, h), .08); box(S, B, (0, 0, z + h), (w + .7, w * .8 + .7, .32), .08)
        [column(B, -5.8 + k * 1.93, -5.35, 3.0, 5.2, .34) for k in range(7)]; bay(B, 0, 3.0, 3.6, 5.3, 1.1, 3.0, 4.6, -5.6, .4, 0, back=m.glow((1, .55, .2), .6)); [ball(S, B, (-4.2 + k * 1.4, -4.1, 11.1), .55, (1, .6, 1), n=8) for k in range(7)]
        people.S = S; M = Matrix.Translation((0, 0, 13.1)) @ Matrix.Scale(15.2, 4); St = lime((.44, .34, .27), .3); D = lime((.38, .29, .23), .35)
        # The robe falls to his feet, a cloth over the left shoulder
        people.blob(St, [('l', [(-.09, 0, .1), (-.1, -.01, .55), (-.06, 0, .95)], [.115, .12, .15]), ('l', [(.1, .02, .1), (.11, .0, .55), (.06, 0, .95)], [.115, .12, .15]), ('b', (0, -.02, .5), .16, (1.15, .8, 2.6)), ('l', [(0, 0, .95), (-.02, 0, 1.15), (0, .0, 1.36)], [.165, .16, .155]), ('l', [(-.17, 0, 1.42), (.17, 0, 1.42)], [.075, .075]), ('b', (0, -.04, 1.05), .15, (1, .85, .8))], .03, 5, .6, M)
        people.blob(St, [('l', [(-.2, 0, 1.42), (-.3, -.06, 1.18), (-.2, -.26, 1.36)], [.07, .06, .045]), ('l', [(-.2, -.26, 1.36), (-.18, -.29, 1.5)], [.042, .035]), ('l', [(.2, 0, 1.42), (.29, -.03, 1.14), (.12, -.22, 1.1)], [.07, .06, .045])], .024, 4, .6, M)
        [cyl(S, St, M @ V((-.205 + .025 * k, -.29, 1.5)), M @ V((-.215 + .035 * k, -.295, 1.62)), .17, .13, 7) for k in range(3)]; box(S, D, (.1, -.24, 1.16), (.3, .06, .12), 0, (.35, 0, .25), M)
        people.blob(D, [('b', (0, -.01, 1.66), .112, (.95, 1.05, 1.18)), ('l', [(0, 0, 1.46), (0, 0, 1.58)], [.065, .062]), ('b', (0, .02, 1.83), .062, (1, 1, .9)), ('l', [(0, -.075, 1.58), (0, -.1, 1.45), (0, -.09, 1.34)], [.07, .062, .025]), ('b', (0, -.125, 1.665), .022, (.8, 1, 1.5))], .018, 3, .6, M)
        grid(S, D, lambda u, v: M @ V((.17 - .32 * v + .05 * u, -.165 - .03 * sin(pi * v) + (.02 if v < .1 else 0), 1.46 - .55 * v - .13 * u + .02 * sin(9 * u))), 8, 14, thick=.25); [torus(S, D, V((0, 0, z)), .175 + .01 * k, .012, (0, 0, 1), M, 20, 5) for k, z in enumerate((.98, .95, .92))]; [tube(S, D, [M @ V((-.12 + .05 * k, -.16 - .01 * (k % 2), .9)), M @ V((-.13 + .055 * k, -.17, .5)), M @ V((-.14 + .058 * k, -.14, .06))], .1, 5) for k in range(6)]; box(S, B, (0, 0, .03), (.52, .44, .07), 0, M=M)
        for q in (-6, 0, 6): street.area((q, -12, .6), (3, .8), 700, (1, .5, .16), (pi / 2 + .6, 0, 0))
def bridge():
    """The glass footbridge from rock to rock, hung from two white arches."""
    use('rest'); W_ = m.paint((.62, .6, .56), .1, .4); a, b = V((-3, 153, 4.4)), V((5.5, 150, 4.4))
    for s in (-1, 1):
        o = V((0, s * 1.6, 0)); arc = lambda t: a.lerp(b, t) + o + V((0, 0, 4 * 3.6 * t * (1 - t))); tube(S, W_, [arc(t) for t in lin(0, 1, 13)], .22, 7); [cyl(S, W_, arc(t), a.lerp(b, t) + o, .05, n=4) for t in lin(.08, .92, 10)]
    mid = (a + b) / 2; box(S, W_, mid, ((b - a).length + 3, 3.4, .35), 0, (0, 0, math.atan2(b.y - a.y, b.x - a.x))); [box(S, m.concrete(.4), p + V((0, 0, -3)), (1.4, 3.6, 6), .1) for p in (a, b)]
def sea():
    use('rest'); W_ = water()
    for y0, y1, xs in ((28, 60, (-60, -20, 10, 60, 160)), (60, 110, (-120, -50, 0, 60, 180)), (110, 180, (-220, -90, 0, 90, 260)), (180, 300, (-420, -160, 0, 160, 420)), (300, 900, (-900, -300, 0, 300, 900))): [grid(S, W_, lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, SEA), 2, 2) for x0, x1 in zip(xs, xs[1:])]
    for x0, x1 in ((60, 200), (200, 600)): grid(S, W_, lambda u, v: (x0 + (x1 - x0) * u, -70 + 98 * v, SEA), 2, 2)
    memorial(); poet(); bridge(); r = random.Random(8)
    for k in range(30):         # rocks where the three seas break, more of them away from the middle
        x, y = r.choice((r.uniform(-24, -9), r.uniform(15, 40))), r.uniform(37, 62); q = r.uniform(.7, 2.3); boulder((x, y, SEA + .1 + q * .1), q, k + 30, (1.25, .9, .75), .4, 14)
    for k, (x, y, q) in enumerate(((-13, 36, 1.8), (15, 35, 1.7), (18, 38, 2.4), (23, 36, 1.8), (-10, 46, 1.9), (13, 48, 1.7), (28, 42, 2.8), (2, 74, 1.6), (-5.5, 82, 2.2), (7, 90, 1.8))): boulder((x, y, max(SEA, ground(x, y)) + .2), q, k + 70, (1.2, .9, .8), .36, 18)
    use('rest'); W_, Rd = m.paint((.62, .6, .55), .2, .4), m.paint((.5, .05, .04), .2, .4)      # a lighthouse away to the right
    boulder((62, 128, SEA), 15, 91, (1.6, .9, .3), .3, 20); [cyl(S, (W_, Rd)[k % 2], (62, 128, 1 + k * 3.6), (62, 128, 4.6 + k * 3.6), 2.3 - .16 * k, 2.14 - .16 * k, 18) for k in range(7)]; cyl(S, m.glow((1, .8, .45), 6), (62, 128, 26.2), (62, 128, 28.4), 1., n=12); cyl(S, Rd, (62, 128, 28.4), (62, 128, 30), 1.4, .1, 12); cyl(S, W_, (62, 128, 25.8), (62, 128, 26.2), 1.9, n=16)

# ---------------------------------------------------------------- road, promenade, beach
def road():
    use('rest'); ys = [START - 2 + k * 4 for k in range(21)] + [15.2]; wp = lambda k: m.paint((.6, .58, .53), k, .35)
    for a, b in zip(ys, ys[1:]):
        f = lambda v: a + (b - a) * v; grid(S, tar(), lambda u, v: (-3.64 + 7.28 * u, f(v), .02 * (1 - (2 * u - 1) ** 2)), 4, 2)
        if (a - START) % 8 == 2 and a < 2: grid(S, wp(.6), lambda u, v: (-.07 + .14 * u, a + 2.6 * v, .034), 1, 2)
        for x, c in ((-3.25, wp(.6)), (3.15, m.paint((.62, .42, .05), .6, .4))): grid(S, c, lambda u, v: (x + .1 * u, f(v), .02), 1, 2)
        for x0, x1 in ((3.75, 6.35), (-6.7, -3.75)): grid(S, flags_(), lambda u, v: (x0 + (x1 - x0) * u, f(v), .15), 2, 2)
        grid(S, sand(), lambda u, v: (-20 + 13.3 * u, f(v), .1 + .05 * mn.noise(V((-20 + 13.3 * u, f(v), 0)))), 12, 5)
    for k in range(8): box(S, wp(.7), (-3.0 + k * .86, 5.4, .034), (.44, 1.9, .006))
    box(S, wp(.8), (0, 12.2, .034), (7., .34, .006))
    for s in (-1, 1): [box(S, m.paint((.6, .57, .5) if k % 2 else (.05, .05, .045), .7, .4), (s * 3.66, START + .5 + k, .08), (.2, .97, .17), .025) for k in range(82)]
    grid(S, flags_(), lambda u, v: (-20 + 50 * u, 14.6 + (EDGE - 14.6) * v, .152), 6, 2); grid(S, sand(), lambda u, v: (6.3 + 34 * u, 10.4 + 4.3 * v, .12), 4, 2); box(S, m.concrete(.34), (5, EDGE + .1, -.25), (50, .3, .82), .03)
    # The railing where everyone stands, open in the middle for the steps
    use('near'); P = lime((.6, .5, .4), .8); I = m.paint((.55, .53, .5), .3, .4)
    for x in [-19 + 2.4 * k for k in range(20)]:
        if -1.6 < x < 3.2: continue
        box(S, P, (x, EDGE - .1, .55), (.34, .34, .86), .03); ball(S, P, (x, EDGE - .1, 1.06), .16, n=10)
        if not -4 < x < -1.5 and x < 26: [cyl(S, I, (x, EDGE - .1, z), (x + 2.4, EDGE - .1, z), .03, n=6) for z in (.45, .8)]
    [box(S, m.concrete(.36), (.8, EDGE + .5 + .42 * k, -.02 - .17 * k), (4.4, .46, .2), .02) for k in range(6)]
    use('rest'); cells = [(-60, -26), (-26, -8), (-8, 10), (10, 40), (40, 70)]
    for x0, x1 in cells:
        for y0, y1 in ((EDGE + .1, 32), (32, 62), (62, 100)):
            if y0 > 60 and x0 > -20 or x0 >= 40 and y0 > 40: continue
            grid(S, sand(), lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, ground(x0 + (x1 - x0) * u, max(EDGE + .05, y0 + (y1 - y0) * v))), 22, 14)
    grid(S, sand(), lambda u, v: (-60 + 41 * u, START - 2 + (EDGE + 71) * v, .04), 4, 4); grid(S, grass((.1, .11, .04)), lambda u, v: (11 + 50 * u, START - 2 + 82 * v, .05), 4, 4)

# ---------------------------------------------------------------- things and people
TREES = [(24, 6, 4.8, 3000, 5, 1.6), (-24, 22, 4.6, 3000, 12, 1.5)]
def things():
    use('near'); W, St = m.wood((.3, .17, .08)), m.gloss((.55, .55, .53), .22, .9)
    # Coconuts, by the cartload
    with placed(at(-5.5, 8.9, .15, LEFT + .25)):
        T = m.paint((.05, .3, .2), .35); box(S, T, (0, 0, .62), (1.9, .95, .4), .02); pic(sheet(.05, .2), (0, -.48, .62), 1.84, .374, row(0)); [torus(S, m.gloss((.02, .02, .022), .8), (s * .6, -.5, .34), .3, .035, (0, 1, 0), n=22, k=6) for s in (-1, 1)]; [cyl(S, St, (s * .6, -.5, .34), (s * .6 + .28 * cos(a), -.5, .34 + .28 * sin(a)), .008, n=4) for s in (-1, 1) for a in [k * pi / 4 for k in range(8)]]
        coconuts((-.12, .02, .82), 46, 3, .44); [(ball(S, m.gloss((.24, .38, .07), .35), (.66 + .02 * k, -.28 + .24 * k, .95), .125, (.92, .92, 1.1), n=10), cyl(S, m.gloss((.78, .74, .62), .5), (.66 + .02 * k, -.28 + .24 * k, 1.04), (.66 + .02 * k, -.28 + .24 * k, 1.09), .07, .055, 10), cyl(S, m.gloss((.8, .1, .1), .4), (.68, -.28 + .24 * k, 1.07), (.72, -.3 + .24 * k, 1.27), .008, n=5)) for k in range(3)]
        umbrella(Matrix.Translation((0, .15, .1)), (.62, .22, .03), 1.45, 2.6, k=8, shaft=False); cyl(S, W, (0, .4, .6), (0, .15, 2.72), .028, n=7); ball(S, m.glow(LAMP, 16), (0, 0, 2.02), .05); street.point((0, -.1, 1.95), 40, (1, .74, .42), .06)
    coconuts((-6.6, 7.0, .15), 26, 8, .5); coconuts((-6.9, 11.2, .12), 16, 9, .4)
    with placed(at(-4.35, 5.2, .15, .25)):
        P, Y = m.paint((.66, .64, .58), .5, .4), m.paint((.75, .48, .03), .4, .35); arched(P, 0, 0, .74, 1.12, .1, .5, .24, 16); arched(Y, 0, .74, .742, .381, .102, .5, .244, 16); box(S, m.concrete(.3), (0, 0, .03), (.95, .42, .1), .02); pic(sheet(.04, .3), (0, -.144, .42), .62, .62, (0, 3436, 256, 256))
    # The end of the road, in writing
    with placed(at(4.15, 14.8, .15, -.16)): [cyl(S, IRON(), (s * 1.3, .05, 0), (s * 1.3, .05, 2.0), .04, n=7) for s in (-1, 1)]; box(S, IRON(), (0, .02, 1.5), (3.3, .05, 1.02)); pic(sheet(.18, .15), (0, -.02, 1.5), 3.2, 3.2 * 300 / 1024, (0, 3136, 1024, 300))
    with placed(at(-4.75, 15.9, .15, .22)): [tube(S, IRON(), [(s * .6, .02, 1.65), (s * .6, .02, 0)], .035, 6) for s in (-1, 1)]; box(S, m.paint((.72, .5, .04), .3), (0, 0, 1.3), (1.66, .05, .6), .01); pic(sheet(.12, .1), (0, -.03, 1.3), 1.62, .54, (256, 3436, 768, 256))
    # Two autos with nowhere further to go
    for y, a in ((-12.5, .05), (-33, -.04)):
        with placed(at(2.55, y, 0, a)): street.rickshaw((0, 0, 0), 0)
    # Boats on the sand, nets hung up behind them
    for k, (x, y, a, c, d) in enumerate(((-9.6, 14.6, .5, AQUA, (.62, .06, .04)), (-9.4, -4, .16, (.62, .4, .04), (.05, .2, .42)), (-9.5, -17, -.12, (.5, .07, .05), (.62, .55, .4)), (-9.3, -36, .1, SKYB, (.65, .42, .05)), (-9.6, -52, -.1, (.1, .36, .2), (.62, .06, .04)))): vallam(at(x, y, .1, a) @ Matrix.Rotation(.1 * (1 if k % 2 else -1), 4, 'Y'), c, d)
    use('rest'); [vallam(at(x, y, ground(x, y) + .02, a) @ Matrix.Rotation(.09, 4, 'Y'), c, d) for x, y, a, c, d in ((-13.5, 23, .7, (.62, .4, .04), (.05, .2, .42)), (-10, 27, .5, (.5, .07, .05), (.62, .55, .4)), (-16.5, 29, .8, SKYB, (.62, .06, .04)), (-5.5, 25.5, .3, (.1, .36, .2), (.65, .42, .05)))]
    use('near'); net((-8.1, 17.0, .1), (-12.6, 15.4, .1), 2.1); net((-11.4, -8.5, .1), (-11.2, -13.6, .1), 2.1, col=(.4, .16, .1)); net((-11.2, -24, .1), (-11.4, -30, .1), 2.1); net((-11.4, -42, .1), (-11.2, -47, .1), 2.1, col=(.14, .3, .16))
    [palm(x, y, h, k, l) for k, (x, y, h, l) in enumerate([(-7.6, -59, 7.2, .08), (-7.7, -44, 6.8, .1), (-7.6, -28, 7.4, .08), (-7.7, -10.5, 7., .1), (-8.6, 4.6, 7.6, .06), (12.5, 13.4, 7.4, -.08)])]; use('rest'); [palm(x, y, h, k + 9, l) for k, (x, y, h, l) in enumerate([(-19, 26, 7.5, .1), (-21, 38, 8, .12), (-19.5, 47, 7, .1), (-29, 28, 8, .1), (-36, 52, 8.4, .1), (-24, 60, 7.6, .12), (18, 9, 7.6, -.1), (25, 13, 8, -.1), (-13, -26, 8, .1), (-19, -48, 8.4, .1), (-20, 4, 8.2, .1)])]
    use('near')
    for y in (-52, -36, -20, -4): mu.lamp(-4.35, y, 1, 170)
    for x in (-13.4, 10.2): mu.lamp(x, EDGE - .8, 1 if x < 0 else -1, 170)
    adopt('props')
    for y in (-46, -26, -8): bulbs((6.1, y, 5.6), (-4.4, y + 2, 7.), .7, 18, WARM)
    use('near')
    for y in (-44, -14):
        with placed(at(4.9, y, .15, RIGHT)): street.bicycle((0, 0, 0), pi / 2, .1)
def folk():
    M = lambda x, y, yaw, z=.15: at(x, y, z, yaw); fair, mid, deep = (.35, .19, .11), (.26, .135, .08), (.2, .1, .06); talk = [((-.27, -.1, 1.14), (-.14, -.36, 1.2)), ((.27, 0, 1.12), (.27, -.1, .88))]; rest = [((-.27, .0, 1.12), (-.25, -.12, .88)), ((.27, .0, 1.12), (.25, -.12, .88))]
    # He opens a coconut with one stroke
    q = M(-6.55, 8.95, LEFT + .25); person('striker', q, deep, (.55, .5, .4), (.2, .2, .24), [((-.33, -.1, 1.4), (-.3, -.32, 1.66)), ((.27, -.12, 1.14), (.1, -.42, 1.12))], wrap=(.62, .6, .54)); n = people.count(); box('people', m.gloss((.5, .5, .52), .25, .9), (-.3, -.5, 1.72), (.02, .34, .1), .004, (.35, 0, 0), q); people.mark(n, 'held')
    people.S = 'people'; people.woman(M(-4.7, 8.2, RIGHT + pi + .1), (.62, .3, .04), (.5, .04, .1), (.1, .3, .3), fair, True, True, True)
    # The net is mended every evening, whoever wins
    q = M(-6.2, 13.2, LEFT + .3); person('reader', q, deep, (.16, .3, .42), (.2, .2, .22), [((-.28, -.12, 1.12), (-.12, -.4, 1.0)), ((.28, -.12, 1.12), (.12, -.4, 1.06))], seat=.46, wrap=(.1, .26, .36), beard=True, hair=(.3, .29, .28)); box('people', m.wood((.3, .17, .08)), (0, .05, .22), (.5, .42, .44), .02, M=q); C = m.gloss((.12, .3, .36), .8); g = lambda u, v: q @ V((-.55 + 1.1 * u, -.3 - .5 * v, .82 - .74 * v ** .8 + .05 * sin(u * 8)))
    [tube('people', C, [g(k / 12, j / 6) for j in range(7)], .006, 3) for k in range(13)]; [tube('people', C, [g(k / 12, j / 7) for k in range(13)], .006, 3) for j in range(8)]; [ball('people', m.gloss((.75, .3, .05), .4), g(k / 6, 1), .045, n=6) for k in range(7)]
    # At the railing, for the only thing that ends on time
    person('idler', M(7.0, 16.6, pi + .1), mid, (.6, .1, .08), (.13, .13, .17), rest); people.woman(M(7.8, 16.7, pi + .3), (.05, .32, .42), (.7, .5, .12), (.5, .1, .2), fair, False, True)
    person('talker', M(-3.6, 16.3, pi + .2), fair, (.62, .6, .54), (.6, .57, .5), talk, kurta=.5); q = M(-2.7, 16.6, pi - .1); person('idler', q, mid, (.12, .3, .5), (.13, .14, .2), [((-.29, -.1, 1.14), (-.12, -.36, 1.5)), ((.29, -.1, 1.14), (.12, -.36, 1.5))], stache=False); n = people.count(); box('people', m.gloss((.02, .02, .02), .3), (0, -.42, 1.56), (.17, .012, .085), .004, M=q); box('people', m.glow((1, .55, .25), .9), (0, -.412, 1.56), (.155, .004, .07), M=q); people.mark(n, 'held')
    # Shell seller, and one who listens for promises
    person('vendor', M(5.7, 9.7, RIGHT + .5), mid, (.55, .3, .08), (.2, .18, .16), [((-.27, -.1, 1.14), (-.16, -.4, 1.12)), ((.27, -.08, 1.14), (.18, -.36, 1.1))], wrap=(.6, .58, .52)); q = M(4.7, 8.2, pi - 1.0); person('idler', q, fair, (.1, .32, .24), (.14, .14, .18), [((-.3, -.06, 1.24), (-.17, -.06, 1.56)), ((.27, 0, 1.12), (.25, -.1, .88))], glasses=True); n = people.count(); s0 = S; use('people'); K = q @ Matrix.Translation((-.17, -.06, 1.58)); revolve(m.gloss(SHELL[2], .3), [(.01, 0), (.06, .06), (.09, .14), (.05, .2), (0, .28)], (0, 0, -.1), 12, M=K); use(s0); people.mark(n, 'held')
def crowd():
    M = lambda x, y, yaw, z=.15: at(x, y, z, yaw); step = [((-.27, .06, 1.12), (-.24, -.12, .92)), ((.27, -.04, 1.12), (.24, -.2, .98))]; rest = [((-.27, .0, 1.12), (-.25, -.12, .88)), ((.27, .0, 1.12), (.25, -.12, .88))]; mid, deep = (.27, .145, .085), (.2, .1, .06); w = [(4.6, -7, RIGHT + pi, (.55, .3, .06)), (-4.8, -15, .3, (.1, .3, .4)), (4.6, -22, -.2, (.5, .08, .08)), (4.7, -34, pi, (.15, .3, .2)), (-4.8, -31, pi, (.6, .56, .5)), (4.6, -48, -.4, (.12, .2, .42)), (-4.7, -47, .2, (.5, .16, .05))]
    for k, (x, y, yaw, c) in enumerate(w): person('idler' if k % 2 else 'talker', M(x, y, yaw), deep if k % 3 else mid, c, (.2, .2, .22), step, stache=k % 2 == 0, beard=k % 3 == 1, wrap=[(.6, .58, .52), None, (.1, .24, .34)][k % 3])
    people.S = 'people'; people.woman(M(4.65, -14.6, RIGHT + pi - .3), (.5, .05, .22), (.7, .5, .15), (.06, .2, .3), mid, True, True); people.woman(M(-4.7, -23, .2), (.1, .36, .2), (.6, .1, .1), (.5, .4, .1), deep, True, True)
def build():
    kit.SHEET = SHEET; kit.SPEC, kit.OWN = .06, .62; road(); street_(); church(); sea(); things()
    for k, (x, y, h, n, seed, big) in enumerate(TREES):
        with placed(at(x, y, .1) @ Matrix.Scale(big, 4)): street.tree(k, 0, 0, h, int(n * .62), seed)
    kit.FINE = .48; folk(); kit.FINE = .24; crowd()
