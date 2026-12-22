"""Builds the street behind the tapri. Edit SHOPS, TREES or the positions below, then run bake.py."""
import bpy, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import *; import mats as m

ROAD = (4.6, 9.2); FRONT = 10.7
row = lambda i: (0, i * 208, 1024, 208)
poster = lambda i: (i * 256, 1664, 256, 352)
WARM = (1., .56, .22); TUBE = (.82, .93, 1.)

# x centre, width, height, wall colour, shutter colour, sign row, open?, upstairs windows (0 dark, 1 lit, 2 curtain), awning
SHOPS = [
    (-15.4, 3.8, 6.7, (.32, .3, .2),  (.1, .16, .2),  4, 0, (1, 0), 1),
    (-11.5, 3.8, 3.75, (.42, .24, .16), (.16, .07, .05), 5, 0, (), 0),
    (-7.5, 4.0, 6.9, (.2, .33, .36), (.07, .13, .2), 0, 1, (2, 0), 0),
    (-3.5, 3.9, 4.1, (.5, .36, .16), (.1, .17, .13), 2, 0, (), 1),
    (.4, 3.8, 4.7, (.36, .3, .33), (.14, .14, .15), 7, 0, (), 0),
    (4.5, 4.2, 3.85, (.44, .2, .15), (.07, .15, .2), 1, 0, (), 0),
    (8.6, 3.9, 6.8, (.42, .38, .25), (.2, .1, .04), 3, 1, (0, 1), 0),
    (12.5, 3.8, 3.9, (.18, .27, .32), (.12, .14, .17), 6, 0, (), 1),
    (16.4, 3.9, 6.5, (.4, .27, .2), (.13, .08, .06), 4, 0, (1, 0), 0),
]

def shutter(S, x, w, z0, z1, y, mat):
    n = int((z1 - z0) / .075)
    def f(u, v): t = v * n; return (x - w / 2 + u * w, y - .022 * abs(math.sin(math.pi * t)), z0 + v * (z1 - z0))
    grid(S, mat, f, 1, n * 4, smooth=False); box(S, mat, (x, y - .02, z0 + .05), (w, .07, .1), .01)
    box(S, m.gloss((.35, .33, .3), .35, .9), (x, y - .06, z0 + .13), (.12, .04, .05), .01)

def drop(o): group['shops'].remove(o); bpy.data.objects.remove(o)
def goods(S, x, w, y, z0, clear=None):
    """Open shop: shelves of packets, jars, hanging sachets, sacks and a counter. Nothing hangs or stands in front of x = clear, where the shopkeeper is."""
    cols = [(.6, .05, .04), (.75, .45, .05), (.05, .25, .5), (.08, .35, .12), (.7, .65, .5), (.5, .1, .3), (.75, .3, .05), (.1, .4, .45)]
    for k in range(5):
        z = z0 + .55 + k * .42; box(S, m.wood((.28, .17, .09)), (x, y + 1.25, z), (w, .36, .03)); px = x - w / 2 + .06
        while px < x + w / 2 - .1:
            b = R.uniform(.09, .19); h = R.uniform(.15, .32); c = R.choice(cols)
            if R.random() < .3: cyl(S, m.gloss(c, .2), (px + b / 2, y + 1.14, z + .015), (px + b / 2, y + 1.14, z + h * .85), b * .42); cyl(S, m.gloss((.6, .06, .04), .3), (px + b / 2, y + 1.14, z + h * .85), (px + b / 2, y + 1.14, z + h), b * .4)
            else: box(S, m.gloss(c, .35), (px + b / 2, y + 1.13, z + h / 2 + .015), (b * .9, .16, h), .008, (0, 0, R.uniform(-.1, .1)))
            px += b
    for k in range(int(w / .17)):
        hx = x - w / 2 + .1 + k * .17; c = R.choice(cols)
        for j in range(R.randint(3, 6)): bit = box(S, m.gloss(c, .18, .2), (hx, y + .12 + R.uniform(-.01, .01), z0 + 2.28 - j * .125), (.1, .012, .11), 0, (R.uniform(-.2, .2), 0, R.uniform(-.25, .25))); clear and j > 1 and abs(hx - clear) < .45 and drop(bit)
    box(S, m.wood((.3, .16, .07)), (x + w * .12, y + .3, z0 + .45), (w * .72, .5, .9), .02); box(S, m.gloss((.2, .25, .25), .08), (x + w * .12, y + .3, z0 + .92), (w * .74, .54, .03), .005)
    for k in range(4 if clear else 6): cyl(S, m.gloss(cols[k % 8], .12), (x - w * .16 + k * .24, y + .28, z0 + .94), (x - w * .16 + k * .24, y + .28, z0 + 1.16), .085); cyl(S, m.gloss((.55, .05, .03), .3), (x - w * .16 + k * .24, y + .28, z0 + 1.16), (x - w * .16 + k * .24, y + .28, z0 + 1.2), .07)
    for k in range(3): sack(S, (x - w / 2 + .3 + k * .02, y - .28 + k * .5, z0 - .02 * k), .27)
def sack(S, c, r, col=(.42, .33, .2)):
    s = R.random() * 9
    def f(u, v):
        a = u * 2 * math.pi; k = r * (.82 + .22 * math.sin(min(v * 1.25, 1) * math.pi)) * (1 + .05 * math.sin(5 * a + s) + .03 * math.sin(11 * a)); k *= 1 if v < .9 else .92
        return (c[0] + k * math.cos(a), c[1] + k * math.sin(a), c[2] + v * r * 2.1)
    grid(S, m.cloth(col), f, 24, 12); ball(S, m.cloth(R.choice([(.6, .5, .3), (.5, .22, .06), (.62, .58, .5)])), (c[0], c[1], c[2] + r * 1.95), r * .86, (1, 1, .38))

def window(S, x, y, z, kind):
    w, h = 1.05, 1.25; fr = m.paint((.09, .16, .14), .3)
    box(S, [m.glass(), m.curtain((1, .62, .25), 2.2), m.curtain((.95, .4, .2), 1.4)][kind], (x, y + .1, z), (w, .02, h))
    for sx in (-w / 2, 0, w / 2): box(S, fr, (x + sx, y + .05, z), (.06, .08, h + .06), .008)
    for sz in (-h / 2, h * .22, h / 2): box(S, fr, (x, y + .05, z + sz), (w + .06, .08, .055), .008)
    for k in range(9): cyl(S, m.paint((.05, .05, .05), .5), (x - w / 2 + (k + .5) * w / 9, y - .03, z - h / 2), (x - w / 2 + (k + .5) * w / 9, y - .03, z + h / 2), .009, n=6)
    box(S, m.concrete(.26), (x, y - .16, z + h / 2 + .13), (w + .4, .5, .07), .01); box(S, m.concrete(.26), (x, y - .05, z - h / 2 - .07), (w + .2, .22, .07), .01)

def ac(S, x, y, z):
    box(S, m.gloss((.55, .54, .5), .4), (x, y - .2, z), (.8, .32, .55), .03); cyl(S, m.gloss((.03, .03, .03), .6), (x - .12, y - .365, z), (x - .12, y - .36, z), .21, n=24)
    for r in (.06, .11, .16, .21): torus(S, m.gloss((.5, .5, .48), .4), (x - .12, y - .375, z), r, .006, n=24, k=5)
    tube(S, m.gloss((.3, .3, .3), .5), [(x + .3, y - .1, z - .25), (x + .34, y - .04, z - .7), (x + .34, y - .03, z - 1.6)], .018)

def shop(i, x, w, h, wall, sh, sign, is_open, wins, awning):
    S = 'shops'; P = m.plaster(wall); y = FRONT; pw = .3; head = 2.62
    box(S, m.concrete(.2), (x, y - .1, .19), (w, .7, .16), .015)                       # step
    for s in (-1, 1): box(S, P, (x + s * (w / 2 - pw / 2), y + .2, head / 2), (pw, .5, head), .012)
    box(S, P, (x, y + .2, (head + h) / 2), (w, .5, h - head), .012)
    if len(wins) > 0:
        box(S, m.concrete(.24), (x, y - .15, 3.52), (w + .06, .55, .11), .012)
        for k, kind in enumerate(wins): window(S, x + (k - (len(wins) - 1) / 2) * 1.75, y - .05, 4.75, kind)
    box(S, m.concrete(.23), (x, y + .1, h + .04), (w + .14, .8, .12), .015); box(S, P, (x, y + .3, h + .32), (w, .14, .5), .01)
    iw = w - 2 * pw
    if is_open:
        for s in (-1, 1): box(S, m.plaster((.3, .42, .4)), (x + s * iw / 2, y + .9, 1.4), (.05, 1.5, 2.6))
        box(S, m.plaster((.3, .42, .4)), (x, y + 1.6, 1.4), (iw, .05, 2.6)); box(S, m.concrete(.2), (x, y + .9, 2.62), (iw, 1.5, .05)); box(S, m.concrete(.2), (x, y + .9, .24), (iw, 1.5, .05))
        goods(S, x, iw - .1, y, .27, -6.86 if x == -7.5 else None); cyl(S, m.glow(TUBE, 14), (x - .55, y + .5, 2.52), (x + .55, y + .5, 2.52), .018); area((x, y + .45, 2.45), (iw * .8, .5), 62, TUBE, (0, 0, 0))
    else: shutter(S, x, iw, .27, head, y + .06, m.paint(sh, .45))
    # Sign board on a frame, with a lamp over it
    sw = min(w - .25, 3.6); shh = sw * 208 / 1024
    box(S, m.paint((.06, .06, .06), .5), (x, y - .17, head + .3 + shh * .12), (sw + .07, .1, shh + .07), .008, (-.1, 0, 0)); panel(S, m.sheet(.0), (x, y - .235, head + .3 + shh * .12), sw, shh, row(sign), (-.1, 0, 0))
    if i % 2 == 0 or is_open:
        for s in (-.28, .28):
            lx = x + sw * s; tube(S, m.paint((.04, .04, .04), .3), [(lx, y - .1, head + .75), (lx, y - .5, head + .86), (lx, y - .62, head + .78)], .012); cyl(S, m.gloss((.04, .04, .04), .4), (lx, y - .62, head + .82), (lx, y - .57, head + .7), .03, .075)
            spot((lx, y - .62, head + .75), (x + sw * s * .8, y - .2, head + .25), 26, (1, .78, .5), 1.7)
    if awning:
        c = [(.05, .2, .32), (.4, .1, .05), (.12, .25, .12)][i % 3]; sag = lambda u, v: (x - w * .5 + u * w, y - .12 - v * 1.15, 2.6 - v * .42 - .09 * math.sin(math.pi * u) * v - .03 * math.sin(u * 19) * v)
        grid(S, m.cloth(c), sag, 40, 10, thick=.012); grid(S, m.cloth(c), lambda u, v: (x - w * .5 + u * w, y - 1.27 - .02 * math.sin(u * 60), sag(u, 1)[2] - v * .17 * (1 + .25 * math.sin(u * 31))), 60, 3, thick=.008)
        for s in (-1, 1): cyl(S, m.paint((.1, .1, .1), .6), (x + s * w * .48, y - 1.25, 2.17), (x + s * w * .48, y - .05, 1.75), .016)
    # Pipes, meter, wiring, posters, roof clutter
    tube(S, m.paint((.3, .28, .24), .3), [(x + w / 2 - .1, y - .1, h), (x + w / 2 - .1, y - .1, .3), (x + w / 2 - .1, y - .25, .2)], .045, 10)
    box(S, m.paint((.2, .22, .22), .4), (x - w / 2 + .16, y - .1, 1.75), (.22, .12, .3), .01); tube(S, m.gloss((.02, .02, .02), .6), [(x - w / 2 + .16, y - .08, 1.9), (x - w / 2 + .12, y - .07, 2.7), (x - w / 2 + .2, y - .07, h)], .01)
    if not is_open:
        for k in range(R.randint(1, 3)): panel(S, m.sheet(.0), (x + R.uniform(-iw * .4, iw * .4), y + .028, R.uniform(1.1, 1.9)), .42, .58, poster(R.randint(0, 3)), (0, R.uniform(-.06, .06), 0))
    if h < 5.5 and i % 2: tank(S, x + w * .22, y + 1.1, h + .1)
    if h > 5.5: ac(S, x + (.0 if len(wins) < 2 else 1.55 - .1), y - .05, 3.98)
    for k in range(4): cyl(S, m.paint((.12, .06, .03), .9), (x - w / 2 + .15 + k * .09, y + .3, h + .5), (x - w / 2 + .15 + k * .09 + R.uniform(-.08, .08), y + .3, h + R.uniform(.9, 1.25)), .011, n=5)
def tank(S, x, y, z):
    for s in (-.4, .4): box(S, m.concrete(.25), (x + s, y, z + .2), (.14, .9, .5))
    M = m.gloss((.012, .012, .014), .42); cyl(S, M, (x, y, z + .45), (x, y, z + 1.45), .55, n=28); cyl(S, M, (x, y, z + 1.45), (x, y, z + 1.68), .55, .2, n=28); cyl(S, M, (x, y, z + 1.68), (x, y, z + 1.76), .2, n=20)
    for k in range(4): torus(S, M, (x, y, z + .55 + k * .27), .555, .022, (0, 0, 1), n=28, k=6)

def far_blocks():
    """Unlit buildings further back, to close the skyline."""
    for x, w, h, y in [(-24, 7, 9, 22), (-15, 6, 7.4, 26), (-4.6, 5, 5.9, 24), (1.8, 5, 6.4, 27), (6.8, 4, 8.3, 25), (13, 6, 7.2, 23), (22, 7, 9.5, 23), (-10, 4, 8.8, 28), (17, 4, 8, 28)]:
        box('shops', m.plaster((.2, .2, .22)), (x, y, h / 2), (w, 3, h))
        for a in range(int(w / 1.3)):
            for b in range(int(h / 2.2)):
                if h - 1.2 - b * 2 < 4: continue
                on = R.random() < .33; box('shops', m.curtain(R.choice([(1, .6, .25), (.75, .88, 1), (1, .75, .4)]), .35) if on else m.glass(), (x - w / 2 + .75 + a * 1.3, y - 1.51, h - 1.1 - b * 2), (.62, .02, .9))

def ground():
    S = 'road'; A = m.asphalt()
    grid(S, A, lambda u, v: (-19 + 38 * u, ROAD[0] + v * (ROAD[1] - ROAD[0]), .02 + .05 * math.sin(v * math.pi)), 1, 6)
    for k in range(12): box(S, m.paint((.5, .48, .42), .7, .8), (-17.6 + k * 3.2, 6.9, .0705), (1.5, .11, .003))
    box(S, m.concrete(.17), (0, FRONT - .75, .05), (38, 1.5, .12))
    for y in (ROAD[0] - .09, ROAD[1] + .09):
        for k in range(46): box('kerb', m.paint((.5, .47, .4) if k % 2 else (.055, .05, .045), .75, .85), (-18.9 + k * .84, y + R.uniform(-.012, .012), .075 + R.uniform(-.01, .01)), (.8, .17, .17), .02, (0, R.uniform(-.015, .015), R.uniform(-.015, .015)))
    D = m.dirt(); grid('ground', D, lambda u, v: (-5.6 + 11.2 * u, -4.6 + v * 9.02, 0), 1, 1)
    for s in (-1, 1): grid('road', D, lambda u, v: (s * 5.6 + (u * 13.4 if s > 0 else -13.4 * (1 - u)), -4.6 + v * 9.02, 0), 10, 8)

def poles():
    for x in (-12.9, -5.5, 2.45, 10.55):
        C = m.concrete(.27); y = 9.62; cyl('props', C, (x, y, 0), (x, y, 7.2), .13, .085, n=14)
        for z in (5.35, 6.0): box('props', m.paint((.12, .11, .1), .8), (x, y - .1, z), (1.15, .07, .07), .006)
        for z in (5.35, 6.0):
            for dx in (-.5, 0, .5): cyl('props', m.gloss((.4, .2, .12), .2), (x + dx, y - .1, z + .03), (x + dx, y - .1, z + .14), .035)
        box('props', m.paint((.14, .2, .17), .6), (x, y - .2, 1.75), (.36, .2, .5), .012)
        for k in range(5): torus('props', m.gloss((.012, .012, .012), .5), (x + R.uniform(-.05, .05), y - .17, 4.75 + R.uniform(-.1, .1)), R.uniform(.14, .24), .012, (R.uniform(-.2, .2), 1, 0), n=20, k=5)
    ps = (-20.3, -12.9, -5.5, 2.45, 10.55, 18.6)
    for a, b in zip(ps, ps[1:]):
        for z in (5.5, 6.15):
            for dx in (-.5, 0, .5):
                sag = R.uniform(.25, .75); tube('wires', m.gloss((.01, .01, .01), .6), [(a + dx + (b - a) * t, 9.5 + dx * .1, z - sag * 4 * t * (1 - t)) for t in [k / 14 for k in range(15)]], .011, 4)
        for k in range(3):   # service drops to the shops
            e = R.uniform(a, b); tube('wires', m.gloss((.01, .01, .01), .6), [(a + (e - a) * t, 9.5 + (FRONT - 9.6) * t, 5.3 - 1.4 * t - .5 * 4 * t * (1 - t)) for t in [j / 9 for j in range(10)]], .008, 4)
    for x in (-9.3, 6.3):   # sodium street lamps
        cyl('props', m.paint((.2, .21, .2), .5), (x, 9.45, 0), (x, 9.45, 5.6), .07, .05); tube('props', m.paint((.2, .21, .2), .5), [(x, 9.45, 5.6), (x, 9.2, 5.95), (x, 8.3, 6.1)], .035, 8)
        box('props', m.gloss((.2, .2, .2), .4), (x, 8.1, 6.08), (.22, .55, .1), .03); box('props', m.glow((.8, .78, .7), .25) if MODE == 'winter' else m.glow(WARM, 40), (x, 8.1, 6.02), (.15, .42, .02)); spot((x, 8.1, 5.98), (x, 7.6, 0), {'rain': 2900, 'winter': 0}.get(MODE, 4200), WARM, 2.7, .12)

def rickshaw(loc, yaw):
    S = 'props'; M = Matrix.Translation(loc) @ Euler((0, 0, yaw)).to_matrix().to_4x4()
    G, Y, K, C = m.gloss((.015, .16, .05), .22), m.gloss((.62, .36, .02), .4), m.gloss((.015, .015, .016), .5), m.gloss((.6, .6, .6), .15, .95)
    # Rear tub, floor and front cowl
    prism(S, G, [(.18, .34), (.18, .84), (.3, .92), (1.2, .92), (1.33, .8), (1.33, .42), (1.22, .34)], -.64, .64, .045, M)
    box(S, K, (-.25, 0, .33), (1.3, 1.0, .06), .015, M=M)
    def cowl(u, v):
        a = (u - .5) * math.pi; wide = .27 + .26 * v ** .8; k = 1.22 - .34 * v ** 1.5; return (-.62 - (k - .62) * max(0, math.cos(a)) ** .55, wide * math.copysign(abs(math.sin(a)) ** .75, math.sin(a)), .36 + .68 * v)
    grid(S, G, cowl, 28, 12, M, thick=.02)
    grid(S, Y, lambda u, v: tuple(V(cowl(u, .60 + .07 * v)) + V((-.012, .012 * (2 * u - 1), 0))), 28, 2, M)
    grid(S, G, lambda u, v: (-1.27 + .62 * u, -.13 + .26 * v, .5 + .1 * math.sin(math.pi * u) + .02 * math.sin(math.pi * v)), 12, 6, M, thick=.015)
    # Canvas hood: roof, back and rear quarters
    def hood(u, v):
        a = (v - .5) * math.pi; side = math.copysign(abs(math.sin(a)) ** .35, math.sin(a)); x = -.72 + 2.06 * u; top = 1.68 + .07 * math.sin(math.pi * min(1, u * 1.1)) - .16 * max(0, u - .8) * 5 * max(0, u - .8) * 5
        return (x, .66 * side, top - .17 * (1 - max(0, math.cos(a)) ** .4) - .012 * abs(math.sin(u * math.pi * 4)))
    grid(S, Y, hood, 40, 26, M, thick=.018)
    grid(S, Y, lambda u, v: (1.33 + .05 * math.sin(math.pi * v) - .03 * v, .66 * (2 * u - 1), .86 + .68 * v), 12, 8, M, thick=.015)
    for s in (-1, 1):
        prism(S, Y, [(.86, .9), (1.35, .86), (1.34, 1.56), (.98, 1.58), (.9, 1.4)], s * .645, s * .66, 0, M)
        tube(S, K, [(-.7, s * .53, 1.0), (-.6, s * .6, 1.55)], .024, 8, M); tube(S, K, [(.22, s * .645, .9), (.24, s * .65, 1.56)], .02, 8, M); tube(S, C, [(.28, s * .655, 1.1), (.86, s * .655, 1.1)], .014, 8, M)
        box(S, Y, (.72, s * .648, .62), (1.02, .012, .07), .003, M=M); cyl(S, m.gloss((.5, .12, .01), .15), (-.98, s * .42, .84), (-1.03, s * .43, .84), .04, M=M)
        tube(S, K, [(-.7, s * .55, 1.12), (-.86, s * .74, 1.2)], .009, 5, M); box(S, C, (-.87, s * .77, 1.23), (.02, .12, .09), .012, M=M)
        torus(S, K, (.86, s * .56, .245), .175, .068, M=M); cyl(S, m.gloss((.5, .5, .48), .35, .5), (.86, s * .5, .245), (.86, s * .635, .245), .125, .11, 20, M); cyl(S, C, (.86, s * .62, .245), (.86, s * .65, .245), .045, M=M)
        def arch(u, v, s=s): a = math.pi * u; return (.86 + .285 * math.cos(a), s * (.5 + .155 * v), .3 + .285 * math.sin(a))
        grid(S, K, arch, 18, 2, M, thick=.012)
    torus(S, K, (-1.02, 0, .245), .175, .065, M=M); cyl(S, m.gloss((.5, .5, .48), .35, .5), (-1.02, -.05, .245), (-1.02, .05, .245), .12, n=20, M=M)
    for s in (-1, 1): tube(S, K, [(-1.02, s * .075, .245), (-.95, s * .075, .62)], .02, 6, M)
    # Windscreen, headlamp, seats, handlebar, plate
    grid(S, m.glass(), lambda u, v: (-.76 + .13 * v - .07 * math.sin(math.pi * u), .52 * (2 * u - 1), 1.03 + .52 * v), 12, 4, M); box(S, K, (-.72, 0, 1.03), (.05, 1.08, .04), .01, M=M); box(S, K, (-.6, 0, 1.56), (.05, 1.16, .05), .01, M=M); tube(S, K, [(-.79, .1, 1.06), (-.72, -.22, 1.42)], .008, 5, M)
    cyl(S, C, (-1.12, 0, .8), (-1.2, 0, .8), .105, n=24, M=M); ball(S, m.gloss((.6, .58, .5), .06), (-1.19, 0, .8), .093, (.4, 1, 1), M, 20)
    V_ = m.gloss((.16, .035, .02), .42)
    box(S, V_, (.78, 0, .98), (.56, 1.14, .15), .06, M=M, seg=4); box(S, V_, (1.16, 0, 1.24), (.14, 1.14, .5), .06, (0, .15, 0), M, 4); box(S, V_, (-.1, 0, .74), (.34, .62, .11), .045, M=M, seg=4); box(S, K, (-.08, 0, .52), (.3, .5, .34), .03, M=M)
    tube(S, K, [(-.66, -.33, 1.0), (-.72, -.1, 1.04), (-.72, .1, 1.04), (-.66, .33, 1.0)], .018, 8, M); tube(S, K, [(-.72, 0, 1.03), (-.86, 0, .6)], .025, 8, M)
    box(S, m.gloss((.75, .5, .03), .3), (-1.13, 0, .62), (.015, .34, .11), .004, (0, -.1, 0), M)

def bicycle(loc, yaw, lean=.12):
    S = 'props'; M = Matrix.Translation(loc) @ Euler((lean, 0, yaw)).to_matrix().to_4x4(); K, F, C = m.gloss((.015, .015, .015), .55), m.gloss((.02, .035, .06), .25), m.gloss((.55, .55, .55), .18, .95)
    for x in (-.55, .55):
        torus(S, K, (x, 0, .34), .325, .017, M=M, n=40, k=6); torus(S, C, (x, 0, .34), .305, .009, M=M, n=40, k=5); cyl(S, C, (x, -.05, .34), (x, .05, .34), .02, n=8, M=M)
        for k in range(16): a = k * math.pi / 8; cyl(S, C, (x, .02 * (-1) ** k, .34), (x + .3 * math.cos(a), 0, .34 + .3 * math.sin(a)), .0022, n=3, M=M)
        grid(S, F, lambda u, v: (x + .36 * math.cos(.2 + 2.4 * u), -.03 + .06 * v, .34 + .36 * math.sin(.2 + 2.4 * u)), 14, 2, M)
    P = dict(bb=(-.08, 0, .3), seat=(-.22, 0, .86), head=(.36, 0, .84), h2=(.39, 0, .7))
    for a, b in (('bb', 'seat'), ('seat', 'head'), ('bb', 'h2')): cyl(S, F, P[a], P[b], .016, n=8, M=M)
    for s in (-1, 1): cyl(S, F, (-.55, s * .05, .34), P['seat'], .009, n=6, M=M); cyl(S, F, (-.55, s * .05, .34), P['bb'], .01, n=6, M=M); cyl(S, F, (.55, s * .05, .34), P['h2'], .012, n=6, M=M)
    tube(S, C, [(.36, 0, .84), (.34, 0, 1.0), (.36, -.12, 1.03), (.24, -.27, 1.0), (.14, -.27, .99)], .011, 6, M); tube(S, C, [(.34, 0, 1.0), (.36, .12, 1.03), (.24, .27, 1.0), (.14, .27, .99)], .011, 6, M)
    ball(S, m.gloss((.07, .03, .015), .4), (-.26, 0, .95), .13, (1.1, .75, .32), M); cyl(S, C, (-.22, 0, .84), (-.25, 0, .93), .012, M=M); torus(S, C, (-.08, .03, .3), .09, .006, M=M, n=20, k=4)
    for k in range(5): cyl(S, C, (-.75 + k * .1, -.07, .74), (-.75 + k * .1, .07, .74), .005, n=4, M=M)

def cart(loc, yaw):
    """Vegetable handcart under a small bulb."""
    S = 'props'; M = Matrix.Translation(loc) @ Euler((0, 0, yaw)).to_matrix().to_4x4(); W = m.wood((.2, .11, .05))
    for k in range(6): box(S, W, (0, -.42 + k * .168, .78), (1.75, .155, .035), .004, M=M)
    for s in (-1, 1): box(S, W, (0, s * .5, .84), (1.8, .03, .12), .004, M=M); box(S, W, (s * .89, 0, .84), (.03, 1.0, .12), .004, M=M)
    for sx in (-.55, .55):
        for sy in (-.5, .5):
            torus(S, m.gloss((.02, .02, .02), .6), (sx, sy, .29), .27, .017, M=M, n=32, k=6)
            for k in range(6): a = k * math.pi / 3; cyl(S, m.paint((.2, .05, .03), .5), (sx, sy, .29), (sx + .26 * math.cos(a), sy, .29 + .26 * math.sin(a)), .007, n=4, M=M)
        cyl(S, m.paint((.1, .1, .1), .6), (sx, -.5, .29), (sx, .5, .29), .015, M=M); box(S, W, (sx, 0, .55), (.06, .8, .45), .005, M=M)
    heaps = [((-.6, -.2), (.62, .22, .02), .042), ((-.2, -.2), (.5, .03, .015), .038), ((.2, -.2), (.1, .3, .04), .03), ((.62, -.2), (.55, .42, .06), .045), ((-.55, .24), (.12, .02, .1), .045), ((-.1, .24), (.45, .33, .18), .04), ((.4, .24), (.08, .25, .03), .05)]
    for (hx, hy), c, r in heaps:
        for k in range(46): a = R.random() * 6.28; d = R.random() ** .6 * .19; ball(S, m.gloss(c, .35), (hx + d * math.cos(a), hy + d * math.sin(a), .81 + r + max(0, .17 - d) * R.uniform(.6, 1)), r * R.uniform(.85, 1.1), (1, 1, .92), M, 8)
    for s in (-.66, .66): cyl(S, W, (s, .46, .8), (s, .46, 2.33), .02, n=8, M=M); cyl(S, W, (s, -.46, .8), (s, -.46, 2.23), .02, n=8, M=M)
    grid(S, m.cloth((.5, .34, .05)), lambda u, v: (-.98 + 1.96 * u, -.62 + 1.2 * v, 2.24 + .12 * v - .09 * math.sin(math.pi * u) * math.sin(math.pi * v) + .012 * math.sin(u * 40)), 30, 14, M, thick=.008)
    ball(S, m.glow((1, .7, .35), 22), (-.25, -.1, 1.86), .035, M=M); tube(S, m.gloss((.01, .01, .01), .5), [(-.25, -.1, 1.89), (-.25, -.1, 2.2)], .005, 4, M); q = M @ V((-.25, -.1, 1.78)); point(tuple(q), 26, (1, .66, .32), .04)

def scooter():
    """Scooter and helmeted rider heading +x, standing at the origin. Drives through in the web scene."""
    S = 'scooter'; B, K, C = m.gloss((.32, .03, .03), .25), m.gloss((.015, .015, .016), .55), m.gloss((.55, .55, .55), .2, .9); SH, TR, SK = m.cloth((.16, .27, .42)), m.cloth((.06, .06, .075)), m.gloss((.27, .14, .085), .6)
    def limb(mat, pts, rs):
        for p, q, a, b in zip(pts, pts[1:], rs, rs[1:]): cyl(S, mat, p, q, a, b, 12); ball(S, mat, q, b, n=12)
        ball(S, mat, pts[0], rs[0], n=12)
    for x in (-.62, .62): torus(S, K, (x, 0, .235), .175, .06, n=28, k=10); cyl(S, C, (x, -.045, .235), (x, .045, .235), .12, n=20)
    def tail(u, v): a = 2 * math.pi * v; w = .06 + .16 * math.sin(math.pi * min(1, .12 + u * .88)) ** .7; return (-.98 + 1.0 * u, w * math.cos(a), .56 + .1 * (1 - u) + (.17 + .04 * u) * math.sin(a))
    grid(S, B, tail, 16, 18, thick=.008); box(S, K, (.12, 0, .3), (.55, .34, .07), .02)
    grid(S, B, lambda u, v: (.4 - .1 * math.cos((u - .5) * 3) + .12 * (1 - v) + .05, .23 * (2 * u - 1) * (.75 + .3 * math.sin(math.pi * v)), .3 + .66 * v), 14, 12, thick=.02)
    grid(S, B, lambda u, v: (.62 + .27 * math.cos(.3 + 2.2 * u), (.075 + .02 * math.sin(math.pi * u)) * (2 * v - 1), .25 + .27 * math.sin(.3 + 2.2 * u)), 14, 4, thick=.012)
    box(S, K, (-.38, 0, .8), (.78, .27, .1), .045, seg=4); ball(S, B, (.42, 0, 1.0), .13, (.85, 1.1, .8), n=16); ball(S, m.glow((1, .93, .75), 9), (.53, 0, 1.0), .06, (.5, 1, 1)); box(S, m.glow((1, .03, .01), 4), (-.98, 0, .68), (.03, .13, .05), .01)
    for s in (-1, 1):
        cyl(S, K, (.62, s * .07, .24), (.44, s * .05, .85), .02, n=8); tube(S, K, [(.42, s * .08, 1.03), (.38, s * .3, 1.06)], .018, 8); tube(S, C, [(.4, s * .22, 1.06), (.42, s * .3, 1.24)], .006, 5); box(S, K, (.42, s * .31, 1.27), (.02, .11, .07), .01)
        limb(TR, [(-.28, s * .1, .9), (.16, s * .17, .86), (.17, s * .15, .42)], [.095, .078, .05]); box(S, K, (.23, s * .15, .37), (.27, .09, .08), .03)
        limb(SH, [(-.24, s * .2, 1.36), (-.1, s * .29, 1.13)], [.07, .055]); limb(SK, [(-.1, s * .29, 1.13), (.34, s * .27, 1.08)], [.045, .036])
    cyl(S, C, (-.55, -.17, .3), (-.98, -.17, .36), .035, .045, 12)
    grid(S, SH, lambda u, v: (-.3 + .05 * v + (.135 - .02 * v + .03 * math.sin(v * 3)) * math.cos(u * 6.283), (.155 + .065 * math.sin(math.pi * min(1, .15 + v * .6))) * math.sin(u * 6.283), .84 + .62 * v), 18, 12, thick=.01)
    ball(S, SH, (-.245, 0, 1.43), .15, (.9, 1.4, .55), n=16); cyl(S, SK, (-.24, 0, 1.45), (-.22, 0, 1.58), .055); ball(S, SK, (-.17, 0, 1.63), .1, (1, .85, 1.15), n=14)
    ball(S, m.gloss((.62, .6, .55), .18), (-.2, 0, 1.69), .15, (1.05, .92, .98), n=20); grid(S, m.glass(), lambda u, v: (-.2 + .165 * math.cos(1.9 * (u - .5)) * (1 - .1 * v), .145 * math.sin(1.9 * (u - .5)), 1.6 + .11 * v), 10, 4, thick=.006)

def clutter():
    for x, y, r in [(-4.9, 9.9, .3), (-4.35, 9.95, .27), (3.1, 10.0, .28)]: sack('props', (x, y, .11), r)
    for k, (x, z) in enumerate([(6.2, .11), (6.75, .11), (6.45, .45)]):
        for s in range(3): box('props', m.gloss((.5, .06, .03) if k % 2 else (.05, .14, .4), .4), (x, 9.95, z + .06 + s * .1), (.48, .36, .055), .006)
        for dx in (-.22, .22): box('props', m.gloss((.4, .05, .03) if k % 2 else (.04, .12, .34), .4), (x + dx, 9.78, z + .16), (.03, .03, .3), .004)
    for k in range(34): box('props', m.concrete(.2) if k % 3 else m.paint((.25, .08, .04), .1, .9), (-6.9 + R.uniform(-.55, .55), 4.0 + R.uniform(-.2, .3), .04 + .07 * (k // 14)), (.2, .1, .065), .006, (R.uniform(-.1, .1), R.uniform(-.1, .1), R.uniform(0, 3)))
    for k in range(5): cyl('props', m.gloss((.36, .13, .06), .8), (3.2 + k * .5 - 9.5, 10.45, .27), (3.2 + k * .5 - 9.5, 10.45, .27 + .2), .1, .14, 14)

# x, y, height, leaves
TREES = [(-6.3, 3.0, 5.6, 9500, 3), (7.5, 3.1, 5.6, 9000, 11), (-10.9, 9.8, 7.0, 5000, 5), (13.6, 9.8, 5.4, 4000, 23), (-14.4, 9.8, 5.2, 4000, 31)]
def tree(k, x, y, H, leaves, seed):
    r = random.Random(seed); tips = []
    def grow(p, d, L, rad, lev):
        pts = [p.copy()]; q = p.copy()
        for i in range(5): d = (d + V((r.uniform(-.16, .16), r.uniform(-.16, .16), r.uniform(-.03, .12)))).normalized(); q = q + d * L / 5; pts.append(q.copy())
        for i in range(0, 5, 1 + (lev > 1)):   # the thinnest twigs are hidden by leaves, so they are not drawn
            if lev < 4: j = min(5, i + 1 + (lev > 1)); cyl('bark', m.bark(), pts[i], pts[j] + (pts[j] - pts[i]) * .04, rad * (1 - i * .09), rad * (1 - j * .09), n=(11, 8, 5, 3)[lev], caps=False)
        if lev >= 2: tips.extend(pts[2:])
        if lev < 4:
            for c in range(3 if lev else 4):
                a = r.uniform(0, 6.28); t = r.uniform(.45, .95) if lev else r.uniform(.8, 1.); up = r.uniform(.35, .9); s = pts[int(t * 5)]
                grow(s, (d * .5 + V((math.cos(a) * .85, math.sin(a) * .85, up * .75))).normalized(), L * r.uniform(.55, .72), rad * .58, lev + 1)
    grow(V((x, y, -.05)), V((r.uniform(-.08, .08), 0, 1)), H * .42, .17, 0)
    bm = bmesh.new()
    for i in range(leaves):
        c = r.choice(tips) + V((r.gauss(0, .2), r.gauss(0, .2), r.gauss(0, .15))); s = r.uniform(.075, .135); e = Euler((r.uniform(-.9, .9), r.uniform(-.9, .9), r.uniform(0, 6.28))).to_matrix()
        q = [bm.verts.new(c + e @ V(p) * s) for p in ((-1.15, 0, 0), (0, -.5, .12), (1.25, 0, -.1), (0, .5, .12))]; bm.faces.new(q)
    me = bpy.data.meshes.new('leaves'); bm.to_mesh(me); bm.free(); add(me, m.leaf(), 'leaves')

def light(kind, loc, power, col):
    d = bpy.data.lights.new('l', kind); d.energy = power; d.color = col; o = bpy.data.objects.new('l', d); o.location = loc; bpy.context.scene.collection.objects.link(o); return o, d
def area(loc, size, power, col, rot): o, d = light('AREA', loc, power, col); d.shape = 'RECTANGLE'; d.size, d.size_y = size; o.rotation_euler = rot
def spot(loc, to, power, col, angle, size=.03): o, d = light('SPOT', loc, power, col); d.spot_size = angle; d.spot_blend = .8; d.shadow_soft_size = size; o.rotation_euler = (V(to) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
def point(loc, power, col, size): o, d = light('POINT', loc, power, col); d.shadow_soft_size = size

MODE = 'night'   # or 'rain' or 'winter'
def lights():
    if MODE == 'winter': return morning()
    rain = MODE == 'rain'; w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.13, .22, .4, 1) if rain else (.09, .15, .36, 1); b.inputs[1].default_value = .8 if rain else .11
    o, d = light('SUN', (0, 0, 9), .05 if rain else .16, (.5, .64, 1)); d.angle = 1.2 if rain else .05; o.rotation_euler = (math.radians(50), math.radians(18), math.radians(30))
    spot((-2.88, 1.6, 2.8), (-3.0, 1.4, 0), 210, (.72, .84, 1), 2.7, .09)              # the lamp beside the stall
    point((.62, .75, 2.25), 42 if rain else 95, (1, .62, .28), .07); point((0, -1.2, 2.5 if rain else 2.9), 14 if rain else 60, (1, .7, .42), .5)   # stall bulb and its spill
def morning():
    """Low, pale winter sun from the left, along the street, and a wide white sky."""
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.5, .66, .95, 1); b.inputs[1].default_value = .52
    o, d = light('SUN', (0, 0, 9), 7.5, (1, .73, .47)); d.angle = .06; o.rotation_euler = V((1, .5, -.4)).to_track_quat('-Z', 'Y').to_euler()
    point((.62, .75, 2.25), 40, (1, .62, .28), .07)   # the stall's bulb is still on
def stall_proxy():
    """Stands in for the web scene's stall so it casts shade here. Never exported."""
    for c, s in [((0, 2.45, 1.65), (3.5, .06, 2.5)), ((0, 1.9, 3.15), (3.9, 1.1, .07))]:
        o = box('proxy', m.concrete(.1), c, s); o.visible_camera = False

def build(proxy=True):
    global people; import people
    bpy.ops.wm.read_factory_settings(use_empty=True); m._cache.clear(); group.clear(); m.WET = MODE == 'rain'
    for i, s in enumerate(SHOPS): shop(i, *s)
    far_blocks(); ground(); poles(); rickshaw((4.55, 3.55, 0), -.16); bicycle((-4.55, 10.35, .11), .12, -.2); cart((-5.45, 5.25, .02), .06); clutter()
    for k, t in enumerate(TREES): tree(k, *t)
    people.build()
    lights(); proxy and stall_proxy()
def camera(phone=False):
    sc = bpy.context.scene; c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); sc.collection.objects.link(o); sc.camera = o; c.sensor_fit = 'VERTICAL'
    p, t, f = ((0, -6.7, 3.6), (0, .2, 1), 54) if phone else ((0, -6.6, 2.1), (0, .3, 1.2), 40)
    o.location = p; c.angle = math.radians(f); o.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 200; return o
def cycles(samples):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    sc.cycles.device = 'GPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.cycles.sample_clamp_indirect = 3; sc.cycles.caustics_reflective = False
if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--') + 1]; build(); camera('phone' in sys.argv); cycles(24); sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = (640, 1384) if 'phone' in sys.argv else (1280, 800); sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .6
    sc.render.filepath = out; bpy.ops.render.render(write_still=True)
    print('TRIS', {k: sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in v) for k, v in group.items()})
