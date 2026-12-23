"""Bengaluru on a neon night just after a shower: glass offices on the right, the metro over the boulevard on the left, a jam that does not move,
and the Vidhana Soudha lit in gold beyond the underpass. The auto halts at y 0."""
from kit import *; import kit, lucknow as lk, kolkata as kk, mumbai as mu
from lucknow import lime, lin, revolve, bay, chhatri
from kolkata import column, lit_block
from mumbai import wet_tar, wet_flags, fall, RAMP, COUNTER, held_umbrella, CRM, GRY, WHT, YEL, PNK
def use(set_): global S; S = set_; mu.use(set_); kit.use(set_)
START, END = -67, 50
SHEET = ('bengaluru', 3692)
EXPOSURE, LOOK = 1.05, 'AgX - Medium High Contrast'
SKY = ((.13, .1, .32), .42)
SUN = (V((.3, 1, .7)), .12, (.55, .5, 1), .4)
FRONT, TOP, X4 = 6.15, 19.5, 4.05
LAMP, PINK, CYAN, VIO, ORG, LIME_ = (1, .8, .55), (1, .06, .38), (.03, .62, 1), (.4, .08, 1), (1, .3, .04), (.1, 1, .3)
flags_ = lambda: wet_flags((.26, .24, .24), (.2, .19, .2), 2.2)
steel = lambda: m.gloss((.55, .55, .54), .22, .9)

# ---------------------------------------------------------------- light
def neon(pts, col, r=.032, k=.85, M=None): tube(S, m.glow(col, k), [V(p) for p in pts], r, 6, M)
def loop(c, rx, rz, n=20, y=None): return [(c[0] + rx * cos(2 * pi * k / n), c[1], c[2] + rz * sin(2 * pi * k / n)) for k in range(n + 1)]
def cup(x, y, z, s, col=ORG):
    """A steel tumbler of filter coffee drawn in neon, with its steam."""
    neon([(x - .3 * s, y, z + .5 * s), (x - .22 * s, y, z), (x + .22 * s, y, z), (x + .3 * s, y, z + .5 * s), (x - .3 * s, y, z + .5 * s)], col); neon([(x - .45 * s, y, z - .08 * s), (x + .45 * s, y, z - .08 * s)], col); [neon([(x + q * s + .05 * s * sin(j * 1.3), y, z + (.62 + .09 * j) * s) for j in range(5)], (1, .75, .5), .02) for q in (-.14, .02, .18)]
def guitar(x, y, z, s, col=PINK): neon(loop((x, y, z), .26 * s, .24 * s), col); neon(loop((x, y, z + .4 * s), .19 * s, .18 * s), col); neon([(x, y, z + .55 * s), (x, y, z + 1.3 * s)], CYAN); neon([(x - .12 * s, y, z + 1.3 * s), (x + .12 * s, y, z + 1.3 * s)], CYAN)
def lamp(x, y, side=1, power=300):
    G = m.paint((.12, .12, .15), .2); cyl(S, G, (x, y, 0), (x, y, .7), .13, .09, 10); cyl(S, G, (x, y, .7), (x, y, 6.6), .065, .05, 9); tube(S, G, [(x, y, 6.5), (x + side * .4, y, 6.85), (x + side * 1.5, y, 6.9)], .035, 6); box(S, G, (x + side * 1.5, y, 6.88), (.7, .24, .1), .03); box(S, m.glow(LAMP, 12), (x + side * 1.5, y, 6.82), (.56, .18, .02)); street.point((x + side * 1.5, y, 6.6), power, LAMP, .15)

# ---------------------------------------------------------------- shops
def dosa(c, r, M=None, folded=False):
    G_ = m.gloss((.72, .4, .1), .5)
    if folded: cyl(S, G_, V(c) + V((-r, 0, r * .3)), V(c) + V((r, 0, r * .3)), r * .3, n=12, M=M)
    else: cyl(S, G_, c, V(c) + V((0, 0, .008)), r, n=26, M=M); cyl(S, m.gloss((.8, .55, .24), .5), V(c) + V((0, 0, .008)), V(c) + V((0, 0, .011)), r * .62, n=22, M=M); torus(S, m.gloss((.5, .22, .04), .5), V(c) + V((0, 0, .008)), r * .8, .006, n=26, k=4, M=M)
def griddle(x, y, z, w, M=None): K = m.gloss((.03, .028, .026), .3); box(S, K, (x, y, z), (w, .72, .05), .01, M=M); [dosa((x - w / 2 + .3 + k * .52, y, z + .03), .22, M) for k in range(int((w - .2) / .52))]; [ball(S, m.glow((.25, .45, 1), 4), (x - w / 2 + .3 + k * .5, y, z - .06), .12, (1, 1, .2), M, 8) for k in range(int(w / .5))]
def tumbler(x, y, z, M=None): cyl(S, steel(), (x, y, z), (x, y, z + .03), .062, .07, 12, M); cyl(S, steel(), (x, y, z + .01), (x, y, z + .11), .032, .042, 10, M); cyl(S, m.gloss((.32, .15, .06), .5), (x, y, z + .105), (x, y, z + .112), .038, n=10, M=M)
def plate(x, y, z, k=0, M=None):
    cyl(S, steel(), (x, y, z), (x, y, z + .012), .13, .145, 18, M); I = m.gloss((.75, .73, .67), .6)
    if k % 2: dosa((x, y, z + .02), .12, M, True)
    else: [ball(S, I, (x + q, y - .02, z + .035), .045, (1, 1, .5), M, 9) for q in (-.05, .05)]
    cyl(S, m.gloss((.6, .25, .05), .3), (x + .02, y + .07, z + .01), (x + .02, y + .07, z + .035), .035, n=10, M=M)
def darshini(iw, seed):
    """Eat standing up: a steel counter, dosas on the iron, tumblers in rows."""
    lamp_in(0, iw, 2.95, (1, .93, .8), 260); box(S, tiles((.62, .62, .58), (.55, .56, .53), 5., .25), (0, 1.86, 1.6), (iw, .03, 3.)); box(S, m.gloss((.05, .3, .15), .3), (0, 1.84, 2.62), (iw, .03, .5)); box(S, steel(), (0, .1, .5), (iw, .75, .96), .02); griddle(-iw * .22, .1, 1.02, iw * .46)
    [tumbler(iw * .1 + .16 * k, -.12 + .15 * j, .98) for k in range(int(iw * .38 / .16)) for j in range(3)]; cyl(S, steel(), (iw * .4, .35, .98), (iw * .4, .35, 1.6), .2, .2, 18); cyl(S, steel(), (iw * .4, .35, 1.6), (iw * .4, .35, 1.72), .21, .05, 18); shelves(0, iw - .1, 1.7, 1.3, 3, seed)
    for k in range(4): box(S, m.glow((1, .85, .55), .5), (-iw * .36 + k * iw * .24, 1.8, 2.62), (iw * .2, .02, .36)); [box(S, m.gloss((.3, .06, .02), .5), (-iw * .36 + k * iw * .24, 1.785, 2.74 - .08 * j), (iw * .15, .01, .025)) for j in range(4)]
def coffee(iw, seed):
    lamp_in(0, iw, 2.95, (1, .72, .4), 200); W = m.wood((.24, .11, .045)); box(S, W, (0, 1.86, 1.6), (iw, .04, 3.)); box(S, W, (0, .1, .5), (iw, .7, .96), .02); shelves(0, iw - .1, 1.7, 1.2, 4, seed, 1.2); [tumbler(-iw / 2 + .3 + k * .2, -.1, .98) for k in range(int(iw * .45 / .2))]
    for x in (iw * .18, iw * .34): cyl(S, m.gloss((.6, .36, .12), .2, 1.), (x, .15, .98), (x, .15, 1.6), .17, .17, 18); ball(S, m.gloss((.6, .36, .12), .2, 1.), (x, .15, 1.6), .17, (1, 1, .6), n=14); cyl(S, IRON(), (x, -.02, 1.12), (x, -.12, 1.12), .02, n=6)
    cup(-iw * .25, 1.8, 1.9, 1.1)
def phones(iw, seed):
    lamp_in(0, iw, 2.95, (.6, .85, 1), 220); box(S, m.gloss((.03, .05, .09), .3), (0, 1.86, 1.6), (iw, .03, 3.)); box(S, m.gloss((.12, .13, .15), .25), (0, .1, .5), (iw, .6, .96), .02); r = random.Random(seed); [box(S, m.glow((.55, .8, 1), .5), (-iw / 2 + (k + .5) * iw / 6, -.21, .62), (iw / 6 - .12, .012, .5)) for k in range(6)]; [box(S, m.gloss((.02, .02, .02), .2), (-iw / 2 + .2 + k * .21, -.225, .5 + .24 * (k % 2)), (.09, .012, .17), .01) for k in range(int((iw - .3) / .21))]
    for j in range(5):
        for k in range(int(iw / .24)): c = r.choice([(.05, .4, .8), (.7, .1, .3), (.1, .5, .25), (.8, .5, .15), (.35, .45, .8)]); box(S, m.gloss((.02, .02, .02), .2), (-iw / 2 + .16 + k * .24, 1.8, 1.25 + j * .34), (.15, .02, .28), .008); box(S, m.glow(c, .7), (-iw / 2 + .16 + k * .24, 1.785, 1.25 + j * .34), (.125, .005, .24))
def startup(iw, seed):
    """An open office seen from the street: desks, screens, bean bags."""
    lamp_in(0, iw, 2.95, (.85, .9, 1), 210); box(S, m.plaster((.36, .2, .5)), (0, 1.86, 1.6), (iw, .03, 3.)); neon([(-iw * .3, 1.8, 2.2), (-iw * .1, 1.8, 2.6), (iw * .1, 1.8, 2.3), (iw * .32, 1.8, 2.8)], LIME_); neon([(iw * .2, 1.8, 2.8), (iw * .32, 1.8, 2.8), (iw * .32, 1.8, 2.6)], LIME_)
    for k in range(int(iw / 1.3)):
        x = -iw / 2 + .75 + k * 1.3; box(S, m.gloss((.6, .58, .52), .3), (x, 1.0, .85), (1.1, .6, .04), .01); [cyl(S, IRON(), (x + s * .45, 1.0, .1), (x + s * .45, 1.0, .85), .02, n=5) for s in (-1, 1)]; box(S, m.gloss((.02, .02, .025), .3), (x, 1.15, 1.15), (.56, .03, .36), .01); box(S, m.glow([(.3, .6, 1), (.2, .9, .5), (.9, .5, 1)][k % 3], .8), (x, 1.13, 1.15), (.5, .01, .3)); ball(S, m.cloth([(.5, .05, .1), (.05, .3, .5), (.6, .4, .05)][k % 3]), (x, .35, .34), .3, (1, 1, .8), n=12)
def pub(iw, seed):
    lamp_in(0, iw, 2.95, (1, .3, .5), 150); box(S, m.wood((.12, .05, .03)), (0, 1.86, 1.6), (iw, .04, 3.)); box(S, m.wood((.2, .09, .04)), (0, .7, .55), (iw * .9, .5, 1.1), .02); guitar(-iw * .27, 1.78, 1.75, .95); shelves(iw * .15, iw * .6, 1.7, 1.35, 4, seed, 1.3); neon([(iw * .15 - iw * .3, 1.5, 2.9), (iw * .15 + iw * .3, 1.5, 2.9)], CYAN)
    for k in range(int(iw / 1.1)): x = -iw * .38 + k * 1.1; cyl(S, IRON(), (x, .2, .1), (x, .2, .72), .02, n=6); cyl(S, m.gloss((.4, .04, .06), .4), (x, .2, .72), (x, .2, .78), .17, n=14)
def books_(iw, seed): kk.book_shop(iw, seed)

def tower(w, d, h, r, rate=.5, wall=(.05, .06, .09)):
    box(S, lime(wall, .3), (0, 0, h / 2), (w, d, h)); G = [m.glow((1, .62, .28), .55), m.glow((1, .62, .28), .3), m.glow((.5, .72, 1), .4)]; n = int(w / 1.7)
    for j in range(int((h - 2) / 3.1)):
        for k in range(n):
            if r.random() < rate: box(S, G[r.randrange(3)], (-w / 2 + (k + .5) * w / n, -d / 2 - .03, 2.2 + j * 3.1), (.95, .05, 1.35))

# ---------------------------------------------------------------- offices of glass, and what is left between them
def office(w, fl, shop, sign, seed, col, side=None, aw=None, led=None, trim=(.3, .32, .36)):
    r = random.Random(seed); gh, fh, d = 3.7, 3.5, 6.; H = gh + fl * fh; F = m.gloss(trim, .3, .7); G = m.gloss((.012, .02, .035), .05)
    building(w, 0, (.4, .4, .42), trim, (.12, .14, .17), shop, sign, seed, awning=aw, side_sign=side, roof=False, crown=False); box(S, m.gloss((.05, .06, .08), .2), (0, d / 2 + .02, gh + fl * fh / 2), (w, d, fl * fh)); n = max(4, round(w / 1.35)); pw = w / n
    for f in range(fl):
        z = gh + f * fh; box(S, F, (0, -.05, z + .22), (w, .14, .5), .01); mood = r.choice([(.22, .5, .85), (1, .6, .25), (1, .66, .34), (1, .5, .16)])
        for k in range(n):
            x = -w / 2 + (k + .5) * pw; on = r.random() < .62; box(S, m.glow(mood, r.choice([.07, .12, .2])) if on else G, (x, -.0, z + 1.98), (pw - .05, .03, 3.0))
            if on:
                dim = lambda q: tuple(c * q for c in mood); box(S, m.glow(dim(1), .75), (x, -.02, z + 3.2), (pw - .06, .012, .5)); box(S, m.glow(dim(.5), .07), (x, -.02, z + .95), (pw - .06, .012, .95))
                if f < 3:
                    K = m.gloss((.025, .022, .028), .8); [box(S, m.glow((1, .95, .85), 1.2), (x + q * pw, -.03, z + 3.18), (pw * .3, .012, .05)) for q in (-.22, .22)]; what = r.random()
                    if what < .3: [box(S, K, (x, -.032, z + 3.3 - .13 * q), (pw - .1, .012, .045)) for q in range(r.randint(6, 15))]
                    elif what < .75:
                        box(S, K, (x, -.03, z + 1.18), (pw * .8, .012, .05)); box(S, K, (x + pw * .2, -.032, z + 1.42), (.42, .012, .3), .02); box(S, m.glow((.5, .8, 1), .7), (x + pw * .2, -.04, z + 1.42), (.37, .006, .25))
                        if what < .58: X = x - pw * .16; ball(S, K, (X, -.035, z + 1.36), .23, (1, .12, 1.15), n=14); ball(S, K, (X + .02, -.035, z + 1.74), .115, (.9, .15, 1.15), n=12); box(S, K, (X, -.033, z + 1.62), (.09, .012, .14))
                    else: ball(S, m.gloss((.03, .07, .03), .8), (x, -.035, z + 1.15), .34, (.9, .12, 1.3), n=10); box(S, K, (x, -.033, z + .75), (.3, .012, .3), .03)
            box(S, F, (x + pw / 2, -.07, z + 1.98), (.07, .16, 3.05))
    for s in (-1, 1): box(S, F, (s * w / 2, -.08, gh + fl * fh / 2), (.16, .24, fl * fh)); neon([(s * (w / 2 - .02), -.24, gh + .4), (s * (w / 2 - .02), -.24, H)], col, .05, .9)
    neon([(-w / 2, -.26, H + .1), (w / 2, -.26, H + .1)], col, .05, .9); box(S, F, (0, .3, H + .3), (w + .2, 1., .5), .02); street.area((0, -.9, gh + .3), (w * .8, .3), 60, col, (0, 0, 0))
    if led is not None: z = gh + fh * 1.72; box(S, IRON(), (w * .12, -.32, z), (3.3, .2, 4.4), .03); pic(sheet(.12 if led == 0 else .45, .0), (w * .12, -.43, z), 3.05, 4.19, poster(led)); street.area((w * .12, -.8, z), (2.6, 3.6), 90, [(1, .8, .7), LIME_, (.8, .2, 1), ORG][led], (pi / 2, 0, 0))
def terrace(w, wall, trim, shop, sign, seed, col, side=None, aw=None):
    """An old two-floor house with a party on its roof."""
    building(w, 1, wall, trim, (.05, .2, .16), shop, sign, seed, 'b', side, (.4,), aw); H = 6.4; box(S, m.concrete(.3), (0, 2.4, H + .1), (w, 5, .2)); railing(-w / 2 + .1, w / 2 - .1, 0, H + .2)
    for a, b in ((-1, 1), (1, -1)): bulbs((a * w / 2, .2, H + 2.7), (b * w / 2, 3.8, H + 2.9), .35, 14, WARM)
    [cyl(S, IRON(), (s * w / 2 * .98, y, H), (s * w / 2 * .98, y, H + 2.9), .03, n=6) for s in (-1, 1) for y in (.2, 3.8)]; guitar(-w * .22, 3.7, H + .9, 1.3, col); box(S, lime(wall, .8), (0, 4.4, H + 1.4), (w, .3, 2.6))
    for k in range(4): x = -w * .36 + k * w * .24; ball(S, m.gloss((.03, .025, .03), .8), (x, .8, H + 1.62), .13, n=8); box(S, m.cloth(BRIGHT[(k * 3 + seed) % 8]), (x, .8, H + 1.1), (.42, .26, .72), .1)
RIGHTS = [lambda: office(8.5, 6, 'shut', 9, 61, VIO, 1), lambda: terrace(8.7, WHT, CRM, pub, 7, 62, PINK, 3), lambda: office(8.6, 5, startup, 6, 63, CYAN, None, None, 1), lambda: terrace(8.6, YEL, WHT, coffee, 1, 64, ORG, 0, ((.5, .16, .03), (.62, .56, .45))), lambda: office(8.6, 7, phones, 5, 65, PINK, 2),
          lambda: office(8.6, 6, books_, 4, 66, CYAN, None, None, 0), lambda: terrace(8.6, PNK, WHT, 'saree', 8, 67, VIO, 1, ((.05, .3, .28), (.62, .56, .45))), lambda: office(8.6, 5, startup, 6, 68, LIME_, 3, None, 3), lambda: terrace(9.0, CRM, WHT, darshini, 0, 69, ORG, 4, ((.05, .3, .13), (.66, .6, .46))), lambda: office(8.6, 6, coffee, 1, 70, VIO, 0, None, 2)]
def street_():
    use('near'); y = TOP; W_ = [8.5, 8.7, 8.6, 8.6, 8.6, 8.6, 8.6, 8.6, 9.0, 8.6]
    for w, f in reversed(list(zip(W_, RIGHTS))):
        y -= w / 2
        with placed(at(FRONT, y, 0, RIGHT)): f()
        y -= w / 2
    # Low shops on the far side of the boulevard, under the metro
    use('rest'); kinds = [('sweet', 2), ('kites', 5), (books_, 4), ('lights', 5), (coffee, 1), ('kirana', 9), (phones, 5), ('saree', 3)]
    for k, (g, s) in enumerate(kinds):
        with placed(at(-15.6, -56 + k * 9.6, 0, LEFT)): building(8.8, 1, [CRM, PNK, GRY, YEL][k % 4], WHT, (.05, .2, .16), g, s, 80 + k, 'w', None, (.4,), None if k % 2 else ((.05, .2, .4), (.62, .56, .45)))
    r = random.Random(4); y = -62
    while y < 40: w = r.uniform(9, 14); lit = placed(at(-26 - r.uniform(0, 4), y + w / 2, 0, pi / 2)); lit.__enter__(); tower(w, 9, r.uniform(15, 34), r); lit.__exit__(None, None, None); y += w + 1

# ---------------------------------------------------------------- the metro
MX, DECK = -10.2, 8.4
def metro():
    C, D = m.concrete(.36), m.concrete(.28)
    for k in range(18):
        y = -60 + k * 15; use('near' if y < 40 else 'rest')
        cyl(S, C, (MX, y, 0), (MX, y, 6.2), .82, .78, 20); box(S, C, (MX, y, .5), (2.3, 2.3, 1.0), .1); prism(S, C, [(-.8, 5.4), (.8, 5.4), (3.2, 6.9), (3.2, 7.5), (-3.2, 7.5), (-3.2, 6.9)], -1.0, 1.0, .05, Matrix.Translation((MX, y, 0)))
        prism(S, D, [(-1.7, 7.5), (1.7, 7.5), (3.9, DECK), (3.9, DECK + .3), (-3.9, DECK + .3), (-3.9, DECK)], 0, 15, 0, Matrix.Translation((MX, y, 0))); [box(S, C, (MX + s * 3.95, y + 7.5, DECK + h / 2), (.2, 15, h)) for s, h in ((-1, 1.1), (1, .45))]; box(S, m.glow(VIO, .9), (MX + 4.06, y + 7.5, DECK + .1), (.04, 14.9, .09))
        [box(S, m.gloss((.4, .4, .4), .3, .9), (MX + t + s * .75, y + 7.5, DECK + .42), (.08, 15, .14)) for s in (-1, 1) for t in (-1.95, 1.95)]
        if y < 62: c = (PINK, VIO, CYAN)[k % 3]; street.area((MX + 1.9, y - .3, .3), (1.2, 1.2), 170, c, (pi, -.35, 0)); torus(S, m.glow(c, .9), (MX, y, 1.15), .9, .03, (0, 0, 1), n=26, k=5); k % 2 or pic(sheet(.12, .3), (MX + .4, y - .84, 2.7), 1.0, 1.375, poster((k // 2) % 4), (0, 0, .4))
    for k in range(12): y = -52 + k * 9.4; box(S, m.glow((1, .86, .66), 6), (MX, y, 7.44), (.9, .3, .04)); street.area((MX, y, 7.3), (1.2, .6), 150, (1, .82, .6), (0, 0, 0))

# ---------------------------------------------------------------- the Vidhana Soudha
def soudha(x=11, y=122, yaw=.05):
    """Granite, in the manner of the old temples: a porch of tall columns, long galleries, and a dome at the middle and at each end."""
    use('rest'); A, B = lime((.5, .4, .27), .35), lime((.56, .46, .32), .25); L, L2 = m.curtain((1, .56, .18), .7), m.curtain((1, .42, .1), .13); Dk = lime((.2, .14, .09), .4); eave = lambda c, w, d, z, k=1.: (box(S, B, (c[0], c[1], z), (w + 1.8 * k, d + 1.8 * k, .3), .1), box(S, B, (c[0], c[1], z + .32), (w + 1.0 * k, d + 1.0 * k, .35), .05))
    def dome(cx, cy, z, r_, h, n=12):
        cyl(S, B, (cx, cy, z), (cx, cy, z + .3 * r_), r_ * 1.2, r_ * 1.16, 24); cyl(S, L, (cx, cy, z + .3 * r_), (cx, cy, z + .3 * r_ + h), r_ * .84, n=20); [column(A, cx + r_ * cos(a), cy + r_ * sin(a), z + .3 * r_, h, r_ * .09) for a in [2 * pi * (k + .5) / n for k in range(n)]]; z += .3 * r_ + h
        revolve(B, [(r_ * 1.02, 0), (r_ * 1.42, .08 * r_), (r_ * 1.45, .16 * r_), (r_ * 1.1, .3 * r_), (r_ * 1.08, .42 * r_)], (cx, cy, z), 30); revolve(A, [(r_ * a, r_ * b) for a, b in ((1.0, .4), (1.12, .55), (1.13, .75), (1.02, 1.0), (.8, 1.25), (.55, 1.42), (.42, 1.5), (.5, 1.56), (.5, 1.66), (.3, 1.74))], (cx, cy, z), 32, 16, .03); G_ = m.gloss((.8, .52, .14), .25, .9); z += 1.72 * r_; cyl(S, A, (cx, cy, z), (cx, cy, z + .34 * r_), r_ * .26, r_ * .22, 12); [ball(S, G_, (cx, cy, z + r_ * q), r_ * k, (1, 1, .8), n=10) for q, k in ((.44, .2), (.68, .13), (.84, .08))]; cyl(S, G_, (cx, cy, z), (cx, cy, z + 1.2 * r_), r_ * .03, .01, 6)
    with placed(at(x, y, .1, yaw)):
        box(S, A, (0, 5, 1.2), (96, 26, 2.4)); box(S, B, (0, 5, 2.45), (97, 27, .3))
        for s in (-1, 1):
            c = s * 27; box(S, A, (c, 6, 9.6), (28, 15, 14.4)); box(S, Dk, (c, -1.56, 9.4), (27, .1, 13.4)); [box(S, L, (c - 13 + k * 2.0 + 1, -1.66, 4.5 + f * 4.6), (.95, .1, 2.5)) for k in range(13) for f in range(3)]
            for f in range(3):
                z = 2.6 + f * 4.6; [column(A, c - 13 + k * 2.0, -2.9, z, 4.1, .24) for k in range(14)]; box(S, B, (c, -2.4, z + 4.3), (28.4, 2.4, .5)); box(S, B, (c, -3.2, z + 4.42), (28.8, 1.6, .16)); box(S, B, (c, -2.95, z + .5), (27.6, .16, .1)); [box(S, A, (c - 12 + k * 2., -1.7, z + 2.), (.5, .3, 4.1)) for k in range(13)]
            box(S, B, (c, -2.7, 17.3), (28.6, .4, .9)); [box(S, B, (c - 13 + k * 1.3, -2.7, 18.), (.5, .4, .6), .1) for k in range(21)]
            e = s * 44.5; box(S, A, (e, 4, 9.8), (9.5, 18, 14.8)); [bay(B, e + q, 0, 2.9, 4.3, 1.0, 2.4, 3.7, -5.3, .3, 0, back=L, M=Matrix.Translation((0, 0, 2.6 + f * 4.6))) for q in (-3., 0, 3.) for f in range(3)]; [eave((e, 4), 9.5, 18, z, .8) for z in (12.0, 17.1)]; [chhatri(e + a * 3.9, 4 + b * 8, 17.8, .8, B, 1.5) for a in (-1, 1) for b in (-1,)]; dome(e, 2, 17.7, 2.7, 2.3, 10); street.area((e, -10, .8), (7, 1), 1600, (1, .56, .16), (pi / 2 + .5, 0, 0))
            for k in range(3): street.area((c - 9 + k * 9, -8, .7), (6, .6), 1150, (1, .56, .16), (pi / 2 + .55, 0, 0))
        box(S, A, (0, 5, 10.8), (25, 20, 17)); box(S, Dk, (0, -5.1, 9.6), (24, .1, 13.6)); [box(S, L, (-10.36 + k * 2.075, -5.2, 4.9 + j * 4.3), (1.0, .1, 3.0)) for k in range(11) for j in range(3)]
        for k in range(14): box(S, B, (0, -17.6 + k * .62, .25 + k * .17), (27 - k * .1, 9 - k * .3, .34))
        box(S, B, (0, -8.6, 2.6), (26, 7.4, .5)); [column(A, -11.4 + k * 2.075, -11.4, 2.8, 13., .62) for k in range(12)]; box(S, B, (0, -8.6, 16.5), (26.4, 7.6, 1.5)); box(S, B, (0, -8.9, 17.5), (28.4, 9.4, .4), .1); box(S, A, (0, -8.4, 18.4), (25, 6.8, 1.5)); [box(S, B, (-12 + k * 1.2, -11.9, 19.4), (.55, .35, .7), .1) for k in range(21)]; bay(B, 0, 18.2, 7, 4.2, 1.8, 1.8, 3.2, -12.1, .5, 0, back=L)
        [chhatri(a * 11, b * 7 - 1, 19.2, 1.2, B, 1.6) for a in (-1, 1) for b in (-1, 1)]; eave((0, 5), 25, 20, 19.4); box(S, A, (0, 5, 21.4), (17, 14, 3.6)); eave((0, 5), 17, 14, 23.2, .8); [chhatri(a * 7, 5 + b * 5.6, 23.6, 1.0, B, 1.5) for a in (-1, 1) for b in (-1, 1)]; dome(0, 5, 23.6, 5.4, 4.2, 16)
        for k in range(5): street.area((-10 + k * 5, -19.6, .8), (3.4, .8), 1500, (1, .56, .16), (pi / 2 + .45, 0, 0))
        street.area((0, -9.6, 3.0), (22, .8), 260, (1, .6, .24), (pi, 0, 0)); [street.area((a * 5, -4, 20.), (4, .8), 900, (1, .55, .2), (pi / 2 + .75, 0, 0)) for a in (-1, 1)]; [street.area((a * 5.5, -2.6, 24.6), (3, .6), 700, (1, .5, .1), (pi / 2 + .8, 0, 0)) for a in (-1, 1)]; [street.area((a * 8.5, -4.5, 31), (2, 2), 650, (1, .5, .1), (V((-a * 8.5, 9.5, 5))).to_track_quat('-Z', 'Y').to_euler()) for a in (-1, 1)]
def gardens():
    use('rest'); Gr = m.gloss((.035, .1, .03), .7)
    for x0, x1 in ((-120, -60), (-60, -20), (-20, 14), (14, 60), (60, 130)):
        for y0, y1 in ((62, 74), (74, 96), (96, 150)): grid(S, wet_flags((.24, .23, .23), (.2, .19, .2), 1.1) if y0 < 74 else Gr, lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, .1), 2, 2)
    grid(S, wet_flags((.3, .27, .24), (.24, .22, .2), 1.1), lambda u, v: (4 + 14 * u, 74 + 30 * v, .16), 2, 2)
    for x0, x1 in ((9.6, 30), (30, 90)): [grid(S, Gr, lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, .12), 2, 2) for y0, y1 in ((15, 38), (38, 62))]
    for k in range(44): box(S, m.gloss((.04, .13, .035), .7), (-60 + k * 3.2, 75, .5), (3., .9, .8), .2)
    for k in range(9): lamp(-34 + k * 11, 78, 1, 380)
    for k in range(6):      # a fountain on either side of the walk
        a = k * pi / 3; [tube(S, m.glow((.5, .7, 1), .5), [(c + 1.6 * sin(a) * t, 88 + 1.6 * cos(a) * t, 2.6 * 4 * t * (1 - t) + .3) for t in lin(0, 1, 7)], .05, 4) for c in (0, 22)]
    [torus(S, mu.ston(), (c, 88, .4), 2.8, .3, n=28, k=6) for c in (0, 22)]; r = random.Random(9)
    for x, y, h, c in ((40, 28, 38, CYAN), (54, 46, 52, PINK), (42, 66, 30, VIO), (74, 70, 46, LIME_), (-34, 60, 34, CYAN), (-48, 84, 48, VIO), (92, 110, 58, CYAN), (-86, 130, 60, PINK), (-66, 118, 36, ORG)):
        w = r.uniform(11, 16); a = -pi / 2 if x > 0 else pi / 2
        with placed(at(x, y, 0, a * .55)): tower(w, 11, h, r, .55); [neon([(s * w / 2, -5.6, 1), (s * w / 2, -5.6, h + .5)], c, .16, 1.) for s in (-1, 1)]; neon([(-w / 2, -5.6, h + .8), (w / 2, -5.6, h + .8)], c, .16, 1.)

# ---------------------------------------------------------------- road, boulevard, underpass
def road():
    use('rest'); ys = [START - 2 + k * 4 for k in range(36)]; wp = lambda k: m.paint((.6, .58, .53), k, .35)
    for a, b in zip(ys, ys[1:]):
        if a >= 62: break
        z = fall; f = lambda v: a + (b - a) * v; grid(S, wet_tar(), lambda u, v: (-3.64 + 7.28 * u, f(v), z(f(v)) + .02 * (1 - (2 * u - 1) ** 2)), 4, 2)
        if (a - START) % 8 == 2: grid(S, wp(.6), lambda u, v: (-.07 + .14 * u, a + 2.6 * v, z(a + 2.6 * v) + .034), 1, 2)
        grid(S, wp(.6), lambda u, v: (-3.25 + .1 * u, f(v), z(f(v)) + .02), 1, 2); grid(S, m.paint((.62, .42, .05), .6, .4), lambda u, v: (3.15 + .1 * u, f(v), z(f(v)) + .02), 1, 2)
        for s in (-1, 1):
            if b > 14: grid(S, m.concrete(.2), lambda u, v: (s * (3.6 + .5 * u), f(v), z(f(v)) + .012), 1, 2)
    for k in range(8): box(S, wp(.7), (-3.0 + k * .86, 5.4, .034), (.44, 1.9, .006))
    box(S, wp(.7), (1.75, 3.5, .034), (3.3, .3, .006)); Gr = m.gloss((.04, .11, .03), .7)
    for a, b in zip(ys, ys[1:]):
        if a < 13:
            e = min(b, 15); grid(S, flags_(), lambda u, v: (3.75 + 2.6 * u, a + (e - a) * v, .15), 2, 2); grid(S, flags_(), lambda u, v: (-6.7 + 2.95 * u, a + (e - a) * v, .15), 2, 2)
        if a < 60: grid(S, Gr, lambda u, v: (-13 + 6.3 * u, a + (min(b, 62) - a) * v, .14), 2, 2); grid(S, flags_(), lambda u, v: (-16 + 3 * u, a + (min(b, 62) - a) * v, .15), 2, 2); [box(S, m.concrete(.34), (x, a + 2, .22), (.2, 4, .3), .03) for x in (-6.75, -13)]
    for s in (-1, 1): [box(S, m.paint((.6, .57, .5) if k % 2 else (.05, .05, .045), .7, .4), (s * 3.66, START + .5 + k, .08), (.2, .97, .17), .025) for k in range(82)]
def underpass():
    use('rest'); C = m.concrete(.34); a = RAMP[0]
    for y0, y1 in zip(lin(15, 62, 10), lin(15, 62, 10)[1:]): [grid(S, flags_(), lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, .15), 2, 2) for x0, x1 in ((-6.7, -X4 - .3), (X4 + .3, 9.6))]
    use('near')
    for s in (-1, 1):
        for k in range(10):
            y0 = a - 1 + k * 4.2; y1 = y0 + 4.16; f0, f1 = fall(y0), fall(y1); prism(S, lime([(.3, .1, .4), (.07, .26, .36), (.42, .2, .06)][k % 3], .8) if k % 2 else lime((.4, .39, .38), 1.), [(y0, f0 - .3), (y1, f1 - .3), (y1, .55), (y0, .55)], 0, .3, 0, Matrix.Translation((s * X4 if s > 0 else -X4 - .3, 0, 0)) @ Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))))
            box(S, C, (s * (X4 + .15), (y0 + y1) / 2, .6), (.46, 4.2, .12), .02); [cyl(S, IRON(), (s * (X4 + .15), y0 + q, .65), (s * (X4 + .15), y0 + q, 1.2), .025, n=6) for q in (.2, 2.3)]; [box(S, IRON(), (s * (X4 + .15), (y0 + y1) / 2, z), (.05, 4.2, .05)) for z in (.92, 1.2)]; neon([(s * (X4 - .03), y0, min(.4, f0 + 3.4)), (s * (X4 - .03), y1, min(.4, f1 + 3.4))], (CYAN, PINK)[s > 0], .03)
        for k in range(5): y = 22 + k * 7; street.area((s * (X4 - .15), y, fall(y) + 2.6), (.3, 4), 60, (CYAN, PINK)[s > 0], (0, s * 1.1, 0))
    y = END + 4.5; box(S, C, (0, y + 2.5, .2), (2 * X4 + 1.4, 5.5, 1.1), .05); box(S, C, (0, y + 24, -2.6), (2 * X4 + 1.4, 40, .5)); [box(S, m.paint((.75, .52, .03) if k % 2 else (.03, .03, .03), .7, .5), (-X4 + .24 + k * .5, y - .28, -.1), (.5, .06, .46), 0, (0, .5, 0)) for k in range(17)]
    for s in (-1, 1): box(S, IRON(), (s * 1.6, y + .3, 1.2), (.12, .12, 1.)); street.area((s * 2.6, y + 3, -.6), (.5, 3), 260, (1, .74, .44), (0, 0, 0)); box(S, C, (s * (X4 + .3), y + 1.0, -2.6), (.8, 2.4, 5.3))
    box(S, IRON(), (0, y + .12, 1.5), (4.1, .1, 1.24)); pic(sheet(.5, .2), (0, y + .05, 1.5), 4.0, 4.0 * 300 / 1024, (0, 3136, 1024, 300))

# ---------------------------------------------------------------- things and people
@cached
def petals():
    n = N('petals'); r = n.new('ShaderNodeNewGeometry').outputs['Random Per Island']; col = n.mix(r, (.62, .13, .32), (.75, .34, .5)); return n.done(col, .5)
TREES = [(-7.6, -52, 4.4, 5200, 3, 1.3, 1), (-7.7, -37, 4.4, 5200, 12, 1.3, 0), (-7.6, -22, 4.4, 5600, 7, 1.3, 1), (-7.7, 18.5, 4.4, 6200, 5, 1.35, 1), (11, 25, 4.6, 5400, 8, 1.5, 0), (13, 42, 4.8, 5000, 23, 1.7, 1), (-7.6, 36, 4.4, 4600, 14, 1.4, 0), (32, 72, 5, 4200, 31, 2.1, 1), (-16, 74, 5, 3600, 19, 2., 0)]
def things():
    use('near'); W, St = m.wood((.3, .16, .07)), steel()
    # The flower stall: baskets, strings of jasmine, garlands for whoever wins
    with placed(at(-5.55, 9.4, .15, LEFT + .2)):
        box(S, W, (0, .1, .42), (2.3, .9, .08), .01); [box(S, W, (s * 1.05, .1 + q * .38, .2), (.07, .07, .42)) for s in (-1, 1) for q in (-1, 1)]; [cyl(S, W, (s * 1.12, .5, 0), (s * 1.12, .5, 2.35), .03, n=7) for s in (-1, 1)]; cyl(S, W, (-1.2, .5, 2.2), (1.2, .5, 2.2), .025, n=7); r = random.Random(6)
        for k, c in enumerate([(.85, .32, .02), (.9, .55, .03), (.72, .7, .64), (.6, .03, .08), (.8, .2, .4)]):
            x = -.92 + k * .46; cyl(S, m.cloth((.36, .22, .09)), (x, -.05, .46), (x, -.05, .58), .17, .22, 16); [bead(m.cloth(tuple(min(1, q * r.uniform(.8, 1.2)) for q in c)), (x + .17 * math.sqrt(j / 46) * cos(j * 2.4), -.05 + .17 * math.sqrt(j / 46) * sin(j * 2.4), .6 + .09 * (1 - j / 46)), .036) for j in range(46)]
        for k in range(9): x = -1.0 + k * .25; c = [((.9, .3, .02), (.95, .52, .03)), ((.75, .73, .66), (.75, .73, .66)), ((.62, .03, .07), (.75, .73, .66))][k % 3]; garland((x - .08, .47, 2.18), (x + .08, .47, 2.18), 1.0 - .12 * (k % 2), 34, c, .03)
        ball(S, m.glow(LAMP, 24), (0, .15, 2.0), .05); street.point((0, 0, 1.9), 85, (1, .78, .5), .06); grid(S, m.gloss((.05, .28, .16), .4), lambda u, v: (-1.4 + 2.8 * u, -.7 + 1.6 * v, 2.36 + .22 * v - .1 * sin(pi * u)), 16, 5, thick=.012); box(S, IRON(), (0, -.72, 2.5), (2.3, .04, .5)); pic(sheet(.3, .1), (0, -.75, 2.5), 2.24, 2.24 * 208 / 1024, row(3))
    with placed(at(-4.35, 5.2, .15, .25)):
        P, Y = m.paint((.66, .64, .58), .5, .4), m.paint((.75, .48, .03), .4, .35); arched(P, 0, 0, .74, 1.12, .1, .5, .24, 16); arched(Y, 0, .74, .742, .381, .102, .5, .244, 16); box(S, m.concrete(.3), (0, 0, .03), (.95, .42, .1), .02); pic(sheet(.12, .2), (0, -.144, .42), .62, .62, (0, 3436, 256, 256))
    # Standing tables outside the darshini
    for k, (x, y) in enumerate(((4.85, 7.6), (4.75, 10.4), (4.95, 13.1))):
        cyl(S, St, (x, y, .15), (x, y, .19), .26, n=18); cyl(S, St, (x, y, .19), (x, y, 1.2), .035, n=8); cyl(S, St, (x, y, 1.2), (x, y, 1.235), .4, n=24); plate(x - .14, y - .1, 1.235, k); plate(x + .12, y + .14, 1.235, k + 1); tumbler(x + .2, y - .16, 1.235); tumbler(x - .18, y + .2, 1.235)
    with placed(at(4.42, 15.6, .15, RIGHT + 1.1)): [tube(S, IRON(), [(s * .6, .02, 1.65), (s * .6, .02, 0)], .035, 6) for s in (-1, 1)]; box(S, m.paint((.72, .5, .04), .3), (0, 0, 1.3), (1.66, .05, .6), .01); pic(sheet(.4, .1), (0, -.03, 1.3), 1.62, .54, (256, 3436, 768, 256))
    # A bench on the boulevard, and beds of flowers along it
    with placed(at(-6.0, 13.6, .15, LEFT - .25)): [box(S, W, (0, -.12 + .13 * k, .46), (1.7, .1, .04), .01) for k in range(4)]; [box(S, W, (0, .36, .62 + .13 * k), (1.7, .03, .1), .01) for k in range(3)]; [box(S, IRON(), (s * .7, .1, .23), (.06, .46, .44), .01) for s in (-1, 1)]
    for k in range(38):
        y = START + 2 + k * 2.1
        if 7.4 < y < 11.6: continue
        [ball(S, m.gloss((.04, .13, .035), .7), (-7.1 + .1 * sin(k * 3.1), y + q * .7, .3), .42, (.8, 1, .8), n=9) for q in (0, 1, 2)]; c = [(.75, .08, .3), (.8, .5, .04), (.6, .55, .75)][k % 3]; [bead(m.cloth(c), (-7.05 + .3 * cos(j * 2.4 + k), y + j * .16, .62 + .06 * sin(j * 1.9)), .05) for j in range(12)]
    for y in (-60, -44, -28, -13, -2.5): lamp(-4.35, y, 1)
    for y in (19, 32, 46): lamp(-5.0, y, 1, 330)
    # The signal at the crossing: red, as always
    G = m.paint((.06, .06, .07), .2); cyl(S, G, (4.05, 7.0, 0), (4.05, 7.0, 4.6), .07, .06, 10); tube(S, G, [(4.05, 7.0, 4.5), (3.4, 7.0, 4.75), (1.9, 7.0, 4.8)], .045, 6); box(S, G, (1.9, 7.0, 4.3), (.36, .24, .98), .03); [cyl(S, m.glow(c, k), (1.9, 6.87, 4.62 - .31 * j), (1.9, 6.84, 4.62 - .31 * j), .115, n=16) for j, (c, k) in enumerate((((1, .02, .01), 1.6), ((1, .5, .02), .06), ((.05, 1, .2), .06)))]; street.point((1.9, 6.6, 4.6), 26, (1, .05, .03), .1)
    adopt('props')
    for y in (-54, -37, -19): bulbs((6.1, y, 6.0), (-6.4, y + 2, 7.2), .7, 20, WARM)
    use('near'); wires((6.1, -62, 7.2), (6.1, 19, 7.4), 3, .5, 5)
def folk():
    M = lambda x, y, yaw, z=.15: at(x, y, z, yaw); fair, mid, deep = (.35, .19, .11), (.29, .155, .09), (.23, .12, .07); talk = [((-.27, -.1, 1.14), (-.14, -.36, 1.2)), ((.27, 0, 1.12), (.27, -.1, .88))]; eat = [((-.27, -.12, 1.14), (-.1, -.34, 1.34)), ((.27, -.08, 1.14), (.16, -.36, 1.12))]
    # She ties the garlands; her customer wants one that suits both sides
    person('vendor', M(-6.45, 9.75, LEFT + .2), deep, (.5, .05, .22), (.05, .25, .3), [((-.27, -.12, 1.14), (-.1, -.36, 1.1)), ((.27, -.12, 1.14), (.1, -.36, 1.08))], stache=False, wrap=(.05, .3, .28), shawl=(.05, .34, .3))
    people.S = 'people'; people.woman(M(-4.75, 8.7, RIGHT + pi + pi + .1), (.42, .08, .4), (.7, .5, .12), (.1, .3, .3), fair, True, True, True)
    # The man bound for the resort, his case packed
    q = M(-4.7, 11.4, .35); person('talker', q, fair, (.66, .65, .62), (.64, .63, .6), talk, kurta=.45, belly=.07, glasses=True, shawl=(.6, .42, .1)); box('people', m.gloss((.35, .04, .06), .3), (.52, .02, .42), (.42, .26, .66), .05, M=q); [cyl('people', m.gloss((.5, .5, .5), .2, .9), q @ V((.52 + s * .13, .08, .72)), q @ V((.52 + s * .13, .08, 1.02)), .011, n=6) for s in (-1, 1)]; box('people', IRON(), (.52, .08, 1.03), (.32, .03, .03), .01, M=q)
    # Working from the jam
    q = at(-6.0, 13.6, .15, LEFT - .25); person('reader', q, mid, (.12, .13, .18), (.12, .16, .28), [((-.28, -.1, 1.12), (-.12, -.36, 1.02)), ((.28, -.1, 1.12), (.12, -.36, 1.02))], seat=.48, glasses=True, stache=False, beard=True); T = q; box('people', m.gloss((.5, .5, .52), .25, .8), (0, -.3, .7), (.36, .26, .02), .006, M=T); box('people', m.gloss((.3, .3, .32), .25, .8), (0, -.46, .83), (.36, .018, .25), .006, (.3, 0, 0), M=T); box('people', m.glow((.45, .75, 1), 1.4), (0, -.445, .83), (.33, .006, .22), 0, (.3, 0, 0), M=T); street.point(q @ V((0, -.36, .95)), 5, (.5, .75, 1), .1)
    # At the standing tables
    person('talker', M(4.75, 8.35, pi - .1), fair, (.1, .3, .5), (.14, .14, .17), eat); person('idler', M(5.55, 7.7, RIGHT), mid, (.6, .3, .05), (.13, .13, .16), eat, stache=False); person('aapA', M(4.65, 11.15, pi), deep, (.55, .08, .12), (.16, .15, .15), talk, glasses=True); person('aapB', M(4.8, 9.6, .1), fair, (.62, .6, .55), (.14, .16, .22), eat, stache=False, beard=True)
    person('vendor', M(6.1, 6.9, RIGHT), mid, (.62, .6, .55), (.2, .18, .16), [((-.27, -.1, 1.14), (-.16, -.4, 1.12)), ((.27, -.08, 1.14), (.18, -.36, 1.1))], belly=.04)
    # The constable, one hand up, in front of a jam that had stopped anyway
    q = at(3.35, 8.6, .03, .3); person('striker', q, mid, (.66, .66, .64), (.3, .22, .11), [((-.33, -.12, 1.46), (-.3, -.26, 1.8)), ((.27, .02, 1.12), (.25, -.1, .88))], hat=('cap', (.3, .22, .11)))
def crowd():
    M = lambda x, y, yaw, z=.15: at(x, y, z, yaw); step = [((-.27, .06, 1.12), (-.24, -.12, .92)), ((.27, -.04, 1.12), (.24, -.2, .98))]; phone = [((-.28, -.12, 1.12), (-.1, -.32, 1.24)), ((.27, .0, 1.12), (.25, -.1, .88))]; fair, mid = (.34, .19, .11), (.27, .145, .085); w = [(4.6, -9, RIGHT + pi, (.12, .4, .4)), (-4.7, -17, .3, (.5, .1, .1)), (4.6, -24, -.2, (.6, .45, .1)), (4.7, -33, pi, (.15, .15, .2)), (-4.8, -34, pi, (.5, .5, .46)), (4.6, -47, -.4, (.35, .1, .4)), (-4.7, -48, .2, (.1, .3, .16)), (5.0, 17.8, 2.7, (.5, .16, .05))]
    for k, (x, y, yaw, c) in enumerate(w):
        q = M(x, y, yaw); person('idler' if k % 2 else 'talker', q, fair if k % 3 else mid, c, (.13, .13, .17), phone if k % 2 else step, stache=k % 2 == 0, beard=k % 3 == 1)
        if k % 2: n = people.count(); box('people', m.glow((.6, .8, 1), 1.2), (-.1, -.4, 1.32), (.075, .012, .15), .004, (.5, 0, 0), M=q); people.mark(n, 'held')
    people.S = 'people'; people.woman(M(4.65, -15.6, RIGHT + pi - .3), (.55, .28, .05), (.5, .04, .1), (.06, .2, .3), fair, True, True); people.woman(M(-4.6, -26, .2), (.1, .16, .45), (.7, .5, .15), (.5, .1, .2), mid, False, True)
def build():
    kit.SHEET = SHEET; road(); street_(); metro(); soudha(); gardens(); underpass(); things()
    for k, (x, y, h, n, seed, big, pink) in enumerate(TREES):
        with placed(at(x, y, .1) @ Matrix.Scale(big, 4)): street.tree(k, 0, 0, h, int(n * .62), seed)
        if pink: o = group['leaves'][-1]; o.data.materials.clear(); o.data.materials.append(petals())
    kit.FINE = .48; folk(); kit.FINE = .24; crowd()
