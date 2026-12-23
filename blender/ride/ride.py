"""The auto ride from Kashmir to Kanyakumari: the auto seen from its back seat, one landmark a stop, and the things along the road.
Writes web/public/ride/ride.glb. The road itself, the sky and the sea are made on the web side (Ride.tsx).
Run: blender -b --factory-startup -P ride.py                      (bake and write)
     blender -b --factory-startup -P ride.py -- out_folder [name] (just look)
+Y is the way the auto goes (three.js -z), X is right, Z is up. Metres, though landmarks are smaller than life.
Each thing is lit once by a soft sky and a sun behind the viewer's left shoulder; the web side tints them for each city."""
import bpy, bmesh, math, os, random, sys, json, struct
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../street'))
from geo import *; import mats as m, street, traffic, people
OUT = os.path.join(HERE, '../../web/public/ride/ride.glb')
pi, sin, cos = math.pi, math.sin, math.cos
S = 'x'
def P(c, r=.8): return m.gloss(c, r)
def at(x=0, y=0, z=0, yaw=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z')
def lathe(mat, prof, c=(0, 0, 0), n=20, M=None):
    """Round solid from (radius, height) points."""
    grid(S, mat, lambda u, v: (c[0] + prof[min(len(prof) - 1, round(v * (len(prof) - 1)))][0] * cos(2 * pi * u), c[1] + prof[min(len(prof) - 1, round(v * (len(prof) - 1)))][0] * sin(2 * pi * u), c[2] + prof[min(len(prof) - 1, round(v * (len(prof) - 1)))][1]), n, len(prof) - 1, M)
def dome(mat, c, r, h, n=20, tip=.25, M=None): lathe(mat, [(r * cos(a) ** .8 if a < 1.5 else .02, h * sin(a)) for a in (0, .25, .5, .75, 1, 1.25, 1.4)] + [(.04 * r, h * 1.05), (.05 * r, h * (1.05 + tip * .5)), (.005, h * (1.05 + tip))], c, n, M)
def arch(mat, w, h, ow, oh, y0, y1, M=None, point=0., spring=.62):
    """A wall w by h with an arched way through it, ow wide and oh high; point > 0 makes a pointed arch."""
    r = ow / 2; z0 = oh * spring; top = [(r * cos(a), z0 + (oh - z0) * (sin(a) ** (1 - point * .3)) * (1 - point * .12 * abs(cos(a)))) for a in (pi * k / 14 for k in range(15))]
    # Two halves, so neither outline wraps round the opening
    left = [p for p in top if p[0] <= 1e-6]; right = [p for p in top if p[0] >= -1e-6]
    prism(S, mat, [(r, 0), (w / 2, 0), (w / 2, h), (0, h)] + right[::-1], y0, y1, M=M)
    prism(S, mat, [(-w / 2, 0), (-r, 0)] + left[::-1] + [(0, h), (-w / 2, h)], y0, y1, M=M)
def bar(mat, a, b, r=.2, M=None): cyl(S, mat, a, b, r, n=4, M=M)

# ---------------------------------------------------------------- the auto, from the back seat. The eye is at (.2, 0, 1.62).
def cab():
    G, Y, K, C = P((.02, .2, .07), .35), P((.75, .45, .03), .6), P((.02, .02, .022), .6), m.gloss((.6, .6, .6), .3, .6)
    R_, Au = P((.55, .03, .04), .6), P((.8, .5, .08), .5)
    box(S, K, (0, .7, .3), (1.36, 3.2, .06), .02)
    # Front: a rounded cowl with a painted band, a dash and the windscreen's frame
    grid(S, G, lambda u, v: (.68 * math.copysign(abs(cos(pi * u)) ** .6, cos(pi * u)), 1.92 + .3 * sin(pi * u) ** .7 * (1 - .25 * v), .3 + .78 * v), 24, 6, thick=.02)
    box(S, K, (0, 1.9, 1.07), (1.34, .3, .07), .03); box(S, Au, (0, 1.75, 1.03), (1.3, .02, .03), .005)
    for s in (-1, 1):
        tube(S, G, [(s * .66, 1.92, 1.05), (s * .665, 1.84, 1.6), (s * .62, 1.76, 2.04)], .032, 8)
        tube(S, K, [(s * .68, .62, .35), (s * .69, .62, 1.2), (s * .66, .62, 2.07)], .026, 8)
        box(S, G, (s * .68, -.05, .68), (.035, 1.35, .75), .012); tube(S, C, [(s * .67, .62, 1.12), (s * .68, -.75, 1.12)], .016, 8)
        # Rolled-up side curtain and its straps
        tube(S, R_, [(s * .68, 1.74, 2.05), (s * .69, .6, 2.05), (s * .68, -.8, 2.05)], .055, 10)
        for y in (.0, .6, 1.2): torus(S, Au, (s * .685, y, 2.05), .06, .009, (0, 1, 0), n=14, k=5)
        # Mirror outside
        tube(S, K, [(s * .66, 1.86, 1.35), (s * .88, 1.92, 1.42)], .01, 6); box(S, K, (s * .95, 1.92, 1.42), (.17, .03, .13), .014); box(S, C, (s * .95, 1.902, 1.42), (.145, .006, .105), .002)
    box(S, G, (0, 1.76, 2.06), (1.3, .06, .07), .02); prism(S, R_, [(.68 * k / 8, 2.06 + .16 * (1 - (k / 8) ** 2)) for k in range(8, -9, -1)] + [(-.68, 2.04), (.68, 2.04)], 1.775, 1.79)
    # Hood: the lining is quilted red cloth with gold buttons
    grid(S, R_, lambda u, v: (.68 * (2 * u - 1), -.9 + 2.68 * v, 2.07 + .13 * (1 - (2 * u - 1) ** 2) - .012 * abs(sin(6 * pi * u)) - .012 * abs(sin(9 * pi * v))), 48, 54)
    grid(S, Y, lambda u, v: (.7 * (2 * u - 1), -.9 + 2.72 * v, 2.12 + .14 * (1 - (2 * u - 1) ** 2)), 12, 8, thick=.015)
    for i in range(1, 6):
        for j in range(1, 9): x = .68 * (i / 3 - 1); ball(S, Au, (x, -.9 + 2.68 * j / 9, 2.063 + .13 * (1 - (x / .68) ** 2)), .011, n=8)
    # Fringe of tassels along the windscreen, and a marigold garland
    for k in range(27): x = -.6 + k * .0462; c = [(.8, .5, .05), (.6, .05, .05), (.05, .3, .12)][k % 3]; cyl(S, P(c), (x, 1.73, 2.03), (x, 1.73, 1.965), .006, .014, 6)
    for a, b in ((-.6, 0), (0, .6)):
        for k in range(20): t = k / 19; ball(S, P([(.9, .38, .02), (.95, .6, .04)][k % 2]), (a + (b - a) * t, 1.70 + .006 * (k % 2), 1.965 - .1 * (1 - (2 * t - 1) ** 2)), .02, n=8)
    # Rear-view mirror, a small speaker, and the fare meter on its stalk
    tube(S, K, [(0, 1.76, 2.04), (0, 1.7, 1.98)], .008, 6)
    box(S, K, (.13, 1.66, 1.2), (.17, .13, .2), .015); box(S, m.glow((.02, .1, .03), .2), (.13, 1.592, 1.235), (.13, .006, .06), .002); cyl(S, K, (.13, 1.7, 1.05), (.13, 1.7, 1.12), .02); box(S, Au, (.13, 1.592, 1.15), (.13, .006, .02), .002)
    cyl(S, K, (.45, 1.83, 1.1), (.45, 1.76, 1.17), .075, .085, 16); cyl(S, C, (.45, 1.757, 1.172), (.45, 1.75, 1.18), .05, .03, 14)
    # The driver's seat back, and the rail behind it
    box(S, R_, (-.2, .72, .74), (.62, .4, .12), .05, seg=4); box(S, K, (-.2, .72, .5), (.54, .34, .38), .03); tube(S, C, [(-.66, .5, .98), (.66, .5, .98)], .018, 8)
    # Taller than a real one, so the landmarks fit under the hood
    for o in group[S]:
        for v in o.data.vertices: v.co.z += .26 * people.smooth(1.3, 1.95, v.co.z)
def bars():
    """Handlebar, turned about its post at the origin."""
    K, C = P((.02, .02, .022), .5), m.gloss((.6, .6, .6), .3, .6)
    tube(S, K, [(-.33, -.1, -.02), (-.2, -.02, .02), (.2, -.02, .02), (.33, -.1, -.02)], .017, 8); cyl(S, K, (0, 0, 0), (0, .12, -.5), .03)
    for s in (-1, 1): tube(S, P((.05, .05, .05), .8), [(s * .24, -.045, .008), (s * .34, -.105, -.022)], .025, 8); tube(S, C, [(s * .2, .0, .0), (s * .33, -.04, -.03)], .006, 5)
def driver():
    """The driver from behind: khaki shirt, gamcha, grey at the temples. He sits at (-.2, .78) and leans to the bar at y 1.55. Nobody real."""
    T = (.3, .155, .085); K = people.skin(T); C = P((.42, .29, .12), .9); st = people.count(); M = at(-.2, .78, 0, pi)
    people.blob(C, [('b', (0, .02, .9), .17, (1.05, .85, .8)), ('l', [(0, 0, .95), (0, -.02, 1.12), (0, -.04, 1.27)], [.155, .16, .15]), ('l', [(-.16, -.05, 1.36), (0, -.05, 1.39), (.16, -.05, 1.36)], [.068, .078, .068]),
                    ('l', [(-.19, -.06, 1.35), (-.29, -.22, 1.17), (-.27, -.38, 1.12)], [.068, .058, .047]), ('l', [(.19, -.06, 1.35), (.29, -.22, 1.17), (.27, -.38, 1.12)], [.068, .058, .047])], .012, 4, .5, M, .02)
    for s in (-1, 1): people.blob(K, [('l', [(s * .27, -.38, 1.12), (s * .28, -.62, 1.13)], [.04, .032])], .01, 2, .6, M); people.hand(K, (s * .28, -.63, 1.13), (s * .27, -.76, 1.1), M)
    people.blob(P((.6, .1, .08), .95), [('l', [(-.12, -.06, 1.42), (-.06, .04, 1.45), (.06, .04, 1.45), (.12, -.06, 1.42)], [.035, .04, .04, .035]), ('l', [(.07, .06, 1.43), (.08, .13, 1.3), (.075, .135, 1.14)], [.035, .03, .034])], .01, 3, .5, M, .015)
    people.blob(K, [('l', [(0, -.05, 1.4), (0, -.06, 1.5)], [.055, .052])], .009, 2, .5, M); people.head(M @ people.turn((0, -.075, 1.585), 3, 0, 0), T, 1.12, col=(.05, .045, .04), front=False)
    group.setdefault(S, []).extend(group[people.S][st:]); del group[people.S][st:]
def charm():
    """Lemon and chillies on a thread, hung from the origin."""
    cyl(S, P((.02, .02, .02)), (0, 0, 0), (0, 0, -.2), .002, n=4)
    ball(S, P((.85, .7, .05), .4), (0, 0, -.2), .026, (1, 1, 1.15), n=14)
    for k in range(5): a = k * 1.26; tube(S, P((.05, .35, .04), .3), [(0, 0, -.1 - k * .014), (.022 * cos(a), .022 * sin(a), -.12 - k * .014), (.028 * cos(a), .028 * sin(a), -.165 - k * .014)], .005, 6)

# ---------------------------------------------------------------- landmarks: the road runs along x = 0
def india_gate():
    W, D = P((.72, .56, .36)), P((.56, .42, .26))
    arch(W, 17, 17.5, 7.6, 12.5, -2.6, 2.6)
    for z, w, d, h in ((17.8, 18.4, 6.4, .7), (18.9, 15, 5.2, 1.5), (20.2, 12.5, 4.4, 1.2), (21.1, 8, 3.2, .7)): box(S, W, (0, 0, z), (w, d, h), .08)
    box(S, D, (0, 0, 13.6), (17.5, 5.7, .4), .05); box(S, D, (0, 0, 15.9), (17.4, 5.6, .25), .04); lathe(W, [(1.6, 0), (1.9, .5), (1.4, .8), (.05, .9)], (0, 0, 21.4))
    for s in (-1, 1): box(S, D, (s * 6.15, 0, .7), (5.0, 6, 1.4), .1); box(S, D, (s * 6.15, -2.62, 7.2), (2.4, .14, 6), .04); box(S, D, (s * 6.15, -2.7, 10.6), (3, .3, .35), .04); box(S, D, (s * 3.95, 0, 7.75), (.45, 5.7, .3), .04)
def rumi():
    W, D, E = P((.78, .6, .38)), P((.52, .34, .2)), P((.86, .72, .5))
    arch(D, 15, 12, 7.4, 9.2, -.6, 1.4, point=1)
    # The great half dome over the gate, with its rays and flower buds
    def shell(u, v): a = pi * u; r = 5.0 + 3.2 * v; return (r * cos(a), -.7 - 2.6 * v ** 1.4, 5.7 + r * 1.12 * sin(a) + .16 * abs(sin(a * 13)) * v)
    grid(S, W, shell, 78, 8, thick=.18)
    for k in range(27): a = pi * k / 26; x, z = 8.35 * cos(a), 5.7 + 9.3 * sin(a); cyl(S, E, (x, -3.2, z), (x * 1.1, -3.3, 5.7 + 10.2 * sin(a)), .13, .05, 6); ball(S, E, (x * 1.12, -3.3, 5.7 + 10.45 * sin(a)), .27, (1, 1, 1.3), n=8)
    for s in (-1, 1):
        box(S, W, (s * 7.9, -1.6, 2.85), (2.2, 4, 5.7), .06)
        for z in (.9, 5.4): box(S, E, (s * 7.9, -1.6, z), (2.5, 4.3, .3), .04)
        box(S, D, (s * 7.9, -3.63, 3.1), (1, .1, 2.8), .02)
        for r, z0, z1 in ((1.7, 0, 7), (1.45, 7, 11), (1.2, 11, 14.2)): cyl(S, W, (s * 11, -.6, z0), (s * 11, -.6, z1), r, r * .95, 8); cyl(S, E, (s * 11, -.6, z1 - .2), (s * 11, -.6, z1 + .2), r * 1.2, n=8)
        for z in (3.4, 9, 12.6): box(S, D, (s * 11, -.6 - (1.62 if z < 7 else 1.36 if z < 11 else 1.12), z), (.7, .12, 1.7), .02)
        dome(E, (s * 11, -.6, 14.4), 1.25, 1.7, 14)
    box(S, W, (0, .8, 14.5), (5.6, 2.4, 4), .08)
    for k in range(6): a = k * pi / 3; cyl(S, W, (1.2 * cos(a), .8 + 1.2 * sin(a), 16.4), (1.2 * cos(a), .8 + 1.2 * sin(a), 18.6), .16, n=8)
    cyl(S, E, (0, .8, 18.5), (0, .8, 18.8), 1.75, n=12); dome(E, (0, .8, 18.8), 1.4, 1.9, 16)
def howrah():
    """A cantilever truss, driven through. Runs from y -50 to 50."""
    A, B = P((.34, .38, .42), .5), P((.24, .27, .31), .5); X = 6.6
    def top(y): a = abs(abs(y) - 25); return (7.6 + 15.4 * max(0, 1 - a / 25) ** 1.35) if abs(y) <= 25 else (2.2 + 20.8 * max(0, 1 - a / 25) ** 1.25)
    ys = [-50 + 5 * k for k in range(21)]
    for s in (-1, 1):
        x = s * X; box(S, B, (x, 0, .75), (.5, 100, .8), .05)
        for i, y in enumerate(ys):
            bar(A, (x, y, .8), (x, y, top(y)), .34 if abs(y) == 25 else .17)
            if i < 20:
                n = ys[i + 1]; bar(A, (x, y, top(y)), (x, n, top(n)), .3); up = (abs(y) >= 25) == (y < 0)
                if up: bar(B, (x, y, .9), (x, n, top(n)), .13)
                else: bar(B, (x, y, top(y)), (x, n, .9), .13)
                h = min(top(y), top(n)) / 2
                if h > 5: bar(B, (x, y, h), (x, n, h), .1)
        bar(A, (x * 1.0, -25, 0), (x * 1.0, -25, 24.5), .55); bar(A, (x, 25, 0), (x, 25, 24.5), .55)
        for k in range(50): box(S, B, (s * 5.7, -49 + 2 * k, .75), (.06, .06, 1), 0)
        box(S, B, (s * 5.7, 0, 1.25), (.09, 100, .08), 0)
    for y in ys:
        t = top(y)
        if t > 7.4: bar(A, (-X, y, t), (X, y, t), .2)
        if abs(y) == 25:
            for z in (9, 13.5, 18.5): bar(A, (-X, y, z), (X, y, z), .26); bar(B, (-X, y, z), (X, y, min(23.5, z + 4.6)), .14); bar(B, (X, y, z), (-X, y, min(23.5, z + 4.6)), .14)
def gateway():
    W, D = P((.7, .52, .3)), P((.45, .32, .18))
    arch(W, 9, 12, 5, 9.2, -2.4, 2.4, point=.6)
    for s in (-1, 1): arch(W, 5.4, 8.6, 2.2, 5.6, -2.2, 2.2, at(s * 7.1), .6)
    box(S, W, (0, 0, 12.3), (9.8, 5.4, .5), .06); box(S, W, (0, 0, 8.7), (20, 5, .4), .05); box(S, D, (0, 0, 10.4), (9.1, 4.95, .35), .04)
    for x in (-4.3, 4.3):
        for y in (-2.3, 2.3): cyl(S, W, (x, y, 0), (x, y, 14.6), .62, .55, 8); cyl(S, D, (x, y, 12.8), (x, y, 13.1), .8, n=8); dome(W, (x, y, 14.6), .62, .9, 10)
    lathe(W, [(2.5, 0), (2.4, .7), (1.7, 1.5), (.7, 2), (.03, 2.4)], (0, 0, 12.5))
def vidhana():
    """The long granite assembly: steps, columns, corner domes and one big dome. No emblem, as that one is protected by law."""
    W, D, E = P((.74, .7, .64)), P((.3, .28, .27)), P((.84, .8, .74))
    box(S, W, (0, 0, 5.5), (46, 11, 11), .1); box(S, W, (0, -3, 6.4), (15, 9, 12.8), .1)
    for z in (4.1, 7.5, 11.1): box(S, E, (0, 0, z), (46.8, 11.8, .35), .05)
    for x in [k * 1.9 for k in range(-12, 13)]:
        if abs(x) > 8:
            for z in (2.3, 5.8, 9.3): box(S, D, (x, -5.48, z), (.95, .1, 1.9), .02)
            cyl(S, E, (x + .95, -5.7, 0), (x + .95, -5.7, 11), .16, n=8)
    box(S, D, (0, -7.45, 6.2), (13, .12, 9.6), .02)
    for k in range(8): x = -6.3 + k * 1.8; cyl(S, E, (x, -8.3, 1.6), (x, -8.3, 11), .42, .36, 12); box(S, E, (x, -8.3, 11.1), (1.1, 1.1, .4), .04)
    box(S, E, (0, -7.6, 11.8), (15.6, 3, 1.2), .08)
    for k in range(8): box(S, E, (0, -9.4 - k * .55, 1.5 - k * .2), (14 + k * .5, .6, .2 + .0 * k), .01); box(S, W, (0, -9.4 - k * .55, .7 - k * .1), (14 + k * .5, .6, 1.4 - k * .2), 0)
    for x in (-21, 21): box(S, W, (x, -1, 6.5), (5.6, 12, 13), .1); dome(E, (x, -1, 13), 2.3, 2.8, 18)
    cyl(S, W, (0, -2, 12.8), (0, -2, 16.4), 4.2, n=24)
    for k in range(20): a = k * pi / 10; cyl(S, E, (4.4 * cos(a), -2 + 4.4 * sin(a), 12.8), (4.4 * cos(a), -2 + 4.4 * sin(a), 16.3), .2, n=6)
    cyl(S, E, (0, -2, 16.3), (0, -2, 16.7), 4.9, n=24); dome(E, (0, -2, 16.7), 4.1, 4.6, 28, .4)
def rock(mat, r, h, seed):
    q = random.Random(seed); ph = [q.uniform(0, 6) for _ in range(4)]
    grid(S, mat, lambda u, v: ((r * (1.06 - .16 * v ** 2) * (1 + .1 * sin(3 * 2 * pi * u + ph[0]) + .06 * sin(7 * 2 * pi * u + ph[1] + 3 * v)) if v < .95 else .01) * cos(2 * pi * u), (r * .8 * (1.06 - .16 * v ** 2) * (1 + .1 * sin(3 * 2 * pi * u + ph[0]) + .06 * sin(7 * 2 * pi * u + ph[1] + 3 * v)) if v < .95 else .01) * sin(2 * pi * u), h * min(1, v / .8) * (1 + .06 * sin(5 * 2 * pi * u + ph[2]))), 40, 10)
def kanya():
    """Two rocks in the sea: the poet's statue on one, the domed memorial on the other."""
    B, T, W = P((.3, .22, .18), .95), P((.58, .54, .48)), P((.62, .3, .2))
    st = len(group.setdefault(S, [])); rock(B, 9, 3, 3); shift(st, (9, 2, 0))
    X = 9; arch(T, 9, 7.6, 2.6, 5, -3, 3, at(X, 2, 3)); box(S, T, (X, 2, 10.8), (9.6, 6.8, .5), .06); box(S, T, (X, 2, 11.7), (5, 4.4, 1.4), .06)
    M = at(X, 2, 12.4)
    # The poet: a robed figure, one hand raised with three fingers
    grid(S, T, lambda u, v: ((1.75 - .55 * v + .25 * sin(pi * min(1, v * 1.2))) * (1 + .04 * sin(2 * pi * u * 11)) * cos(2 * pi * u), .72 * (1.75 - .55 * v + .25 * sin(pi * min(1, v * 1.2))) * (1 + .04 * sin(2 * pi * u * 11)) * sin(2 * pi * u), 9 * v), 44, 12, M)
    ball(S, T, (0, 0, 9.2), 1.55, (1.15, .75, .75), M, 20); cyl(S, T, (0, 0, 9.6), (0, 0, 10.8), .5, M=M); ball(S, T, (0, -.05, 11.4), .95, (.88, .95, 1.1), M, 20); ball(S, T, (0, .15, 12.45), .48, (1, 1, .9), M, 14); ball(S, T, (0, -.62, 10.75), .55, (.8, .6, 1.25), M, 14)
    tube(S, T, [(-1.5, 0, 9.4), (-2.3, -.4, 7.8), (-1.75, -1.15, 8.9)], .42, 10, M); ball(S, T, (-1.7, -1.2, 9.35), .4, (.8, .6, 1.1), M)
    for k in range(3): cyl(S, T, (-1.95 + .25 * k, -1.2, 9.6), (-2.02 + .32 * k, -1.2, 10.35), .1, .07, 6, M)
    tube(S, T, [(1.5, 0, 9.4), (2.1, -.3, 7.6), (1.3, -1.2, 6.9)], .42, 10, M); box(S, T, (.95, -1.4, 7), (1.2, .3, .7), .05, (0, .3, 0), M)
    st = len(group[S]); rock(B, 11, 2.4, 8); shift(st, (-13, 14, 0))
    box(S, W, (-13, 14, 4.6), (12, 7, 4.6), .1); box(S, T, (-13, 14, 7.1), (13, 8, .5), .06)
    for k in range(7): cyl(S, T, (-18.4 + k * 1.8, 10.2, 2.4), (-18.4 + k * 1.8, 10.2, 6.9), .26, n=8)
    cyl(S, W, (-13, 14, 7.2), (-13, 14, 9.2), 2.6, n=8); dome(W, (-13, 14, 9.2), 2.7, 4.2, 16, .4)
    for x in (-18, -8): dome(W, (x, 14, 7.3), 1.1, 1.8, 10)
def shift(st, d):
    for o in group[S][st:]: o.data.transform(Matrix.Translation(d))

# ---------------------------------------------------------------- along the road
def leafy(mat, c, r, n, seed, squash=.75):
    q = random.Random(seed); bm = bmesh.new()
    for k in range(n):
        a = k * 2.4; d = r * .62 * math.sqrt((k + .3) / n); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r * q.uniform(.42, .6), matrix=Matrix.Translation((c[0] + d * cos(a), c[1] + d * sin(a), c[2] + r * squash * q.uniform(-.35, .55))))
    for v in bm.verts: v.co += V((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-1, 1))) * r * .06
    add(from_bm(bm), mat, S)
def pine():
    cyl(S, P((.2, .12, .07)), (0, 0, 0), (0, 0, 2), .18, .12, 6)
    for k in range(5):
        z = 1.2 + k * 1.35; r = 1.75 - k * .3
        grid(S, P((.05, .16, .1)), lambda u, v: ((r * (1 - v) + .03) * (1 + .13 * cos(9 * 2 * pi * u) * (1 - v)) * cos(2 * pi * u), (r * (1 - v) + .03) * (1 + .13 * cos(9 * 2 * pi * u) * (1 - v)) * sin(2 * pi * u), z + 2.1 * v), 27, 2)
        grid(S, P((.86, .9, .96)), lambda u, v: ((r * .72 * (1 - v) + .03) * (1 + .3 * cos(5 * 2 * pi * u + k) * (1 - v)) * cos(2 * pi * u), (r * .72 * (1 - v) + .03) * (1 + .3 * cos(5 * 2 * pi * u + k) * (1 - v)) * sin(2 * pi * u), z + .68 + 1.5 * v), 25, 2)
def tree(): tube(S, P((.2, .13, .08)), [(0, 0, 0), (.1, 0, 1.6), (-.05, .1, 3.2)], .19, 8); leafy(P((.09, .24, .05)), (0, 0, 4.4), 2.5, 12, 4)
def gulmohar(): tube(S, P((.24, .16, .1)), [(0, 0, 0), (-.1, 0, 1.5), (.1, .1, 3)], .2, 8); tube(S, P((.24, .16, .1)), [(-.05, 0, 2), (1, .2, 3.6)], .1, 6); leafy(P((.62, .09, .03)), (.1, 0, 4.2), 2.9, 13, 9, .5); leafy(P((.1, .25, .06)), (.1, 0, 3.7), 2.2, 6, 2, .5)
def palm():
    pts = [(.0, 0, 0), (.15, 0, 2), (.5, .1, 4.4), (1.05, .1, 6.8)]; tube(S, P((.3, .23, .16)), pts, .15, 8); c = pts[-1]
    for k in range(11):
        a = k * 2 * pi / 11 + .2; L = 2.7 + .4 * (k % 3); up = .75 - .35 * (k % 2)
        def leaf(u, v, a=a, L=L, up=up): t = u; w = .34 * sin(pi * min(1, .12 + t * .88)) * (2 * v - 1); r = L * t; z = up * 2 * t - 2.1 * t * t - abs(w) * .55; return (c[0] + r * cos(a) - w * sin(a), c[1] + r * sin(a) + w * cos(a), c[2] + z)
        grid(S, P((.12, .3, .06)), leaf, 7, 2, thick=.02)
    for k in range(4): ball(S, P((.25, .3, .06)), (c[0] + .22 * cos(k * 1.6), c[1] + .22 * sin(k * 1.6), c[2] - .18), .17, n=8)
def chalet():
    W, F, D = P((.42, .27, .16)), P((.86, .9, .96)), P((.12, .09, .07))
    box(S, P((.5, .46, .42)), (0, 0, .6), (6, 5, 1.2), .05); box(S, W, (0, 0, 2.9), (5.6, 4.6, 3.6), .04)
    for z in (1.6, 2.2, 2.8, 3.4, 4.0): box(S, D, (0, -2.31, z), (5.6, .03, .04), 0)
    prism(S, P((.45, .12, .08)), [(-3.5, 4.4), (3.5, 4.4), (0, 7.2)], -3, 3); 
    for s in (-1, 1): box(S, F, (s * 1.72, 0, 5.98), (4.4, 6.3, .28), .1, (0, s * .675, 0))
    for x in (-1.6, 0, 1.6): box(S, P((.9, .68, .3)), (x, -2.34, 3), (.9, .08, 1.2), .02); box(S, D, (x, -2.4, 3), (.06, .06, 1.2), 0)
def bldg(seed, w, d, floors, wall, trim, shop=True, sheet=None):
    q = random.Random(seed); W, T, D = P(wall), P(trim), P((.07, .08, .1), .3); h = floors * 3.1
    box(S, W, (0, 0, h / 2), (w, d, h), .04); box(S, T, (0, 0, h + .3), (w + .3, d + .3, .6), .04)
    n = max(2, int(w / 1.9))
    for f in range(floors):
        z = f * 3.1 + 1.65
        if f == 0 and shop:
            for k in range(2): x = (k - .5) * w / 2; box(S, P(q.choice([(.1, .2, .3), (.3, .1, .06), (.14, .26, .16)])), (x, -d / 2 - .03, 1.2), (w / 2 - .4, .08, 2.3), .01); box(S, P(q.choice([(.7, .08, .06), (.8, .5, .05), (.06, .28, .5), (.1, .4, .2)])), (x, -d / 2 - .15, 2.75), (w / 2 - .2, .16, .65), .02); box(S, P(q.choice([(.6, .3, .06), (.1, .3, .35)])), (x, -d / 2 - .55, 2.32), (w / 2 - .3, 1, .06), .01, (.3, 0, 0))
            continue
        for k in range(n): x = (k + .5 - n / 2) * w / n; box(S, D, (x, -d / 2 - .02, z), (.95, .06, 1.35), .01); box(S, T, (x, -d / 2 - .06, z + .78), (1.2, .2, .1), .01)
        for y in range(int(d / 2.4)): yy = (y + .5) * 2.4 - d / 2; [box(S, D, (s * (w / 2 + .02), yy, z), (.06, .9, 1.3), .01) for s in (-1, 1)]
        if q.random() < .65: box(S, T, (0, -d / 2 - .45, z - .95), (w * .7, .9, .1), .01); box(S, T, (0, -d / 2 - .88, z - .5), (w * .7, .05, .06), 0); [box(S, T, (-w * .35 + j * w * .7 / 8, -d / 2 - .88, z - .75), (.04, .04, .5), 0) for j in range(9)]
    cyl(S, P((.03, .03, .035)), (w * .22, d * .1, h + .6), (w * .22, d * .1, h + 1.9), .6, .55, 12)
def shop_a(): bldg(1, 7, 6, 2, (.62, .36, .2), (.7, .62, .5))
def shop_b(): bldg(5, 6, 6, 3, (.3, .45, .46), (.72, .68, .56))
def haveli():
    bldg(9, 8, 6, 2, (.68, .5, .3), (.8, .66, .45), False)
    for x in (-3.4, 3.4): 
        for k in range(4): a = k * pi / 2 + .78; cyl(S, P((.8, .66, .45)), (x + .5 * cos(a), -2.4 + .5 * sin(a), 6.7), (x + .5 * cos(a), -2.4 + .5 * sin(a), 7.8), .07, n=6)
        dome(P((.8, .66, .45)), (x, -2.4, 7.8), .85, .95, 12)
    for x in (-2.4, 0, 2.4): arch(P((.8, .66, .45)), 2.3, 3, 1.4, 2.4, -3.35, -3.1, at(x), 1)
def flats(): bldg(14, 9, 8, 7, (.66, .56, .46), (.8, .74, .64))
def tower():
    G, F = P((.14, .3, .4), .25), P((.6, .64, .66)); box(S, P((.05, .1, .14)), (0, 0, 14), (8.8, 8.8, 28), 0); box(S, F, (0, 0, 28.4), (7, 7, 1.6), .05); box(S, F, (0, -1, 1.6), (11, 11, 3.2), .05)
    for k in range(9): box(S, F, (0, 0, 4 + k * 3), (9.25, 9.25, .3), 0); [box(S, G, (sx * 4.44 + (1 - abs(sx)) * (j * 2.25 - 3.37), sy * 4.44 + (1 - abs(sy)) * (j * 2.25 - 3.37), 5.5 + k * 3), (.1 if sx else 1.98, .1 if sy else 1.98, 2.6), 0) for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)) for j in range(4) if k < 8]
    for k in range(5): 
        for s in (-1, 1): box(S, F, (-4.5 + k * 2.25, s * 4.55, 15.5), (.2, .16, 25), 0); box(S, F, (s * 4.55, -4.5 + k * 2.25, 15.5), (.16, .2, 25), 0)
def hut():
    box(S, P((.72, .5, .32)), (0, 0, 1.2), (4.4, 3.8, 2.4), .05); prism(S, P((.42, .3, .15), 1), [(-3, 2.1), (3, 2.1), (.25, 4.1), (-.25, 4.1)], -2.5, 2.5); box(S, P((.1, .25, .32)), (0, -1.92, 1), (.95, .08, 1.9), .02)
    for x in (-1.45, 1.45): box(S, P((.08, .06, .05)), (x, -1.92, 1.4), (.7, .06, .7), .01)
def lamp(): K = P((.2, .22, .23), .5); cyl(S, K, (0, 0, 0), (0, 0, 6.4), .09, .06, 8); tube(S, K, [(0, 0, 6.3), (-.3, 0, 6.8), (-1.6, 0, 6.95)], .045, 6); box(S, P((.9, .85, .7)), (-1.75, 0, 6.9), (.7, .24, .1), .03)
def milestone(): box(S, P((.88, .87, .82)), (0, 0, .4), (.66, .26, .8), .03); prism(S, P((.85, .55, .03)), [(-.33, .8)] + [(.33 * cos(a), .8 + .33 * sin(a)) for a in (pi * (1 - k / 12) for k in range(1, 12))] + [(.33, .8)], -.13, .13)
def car(body, taxi=False):
    K, G = P((.02, .02, .022)), P((.05, .08, .1), .2); C = P(body, .35)
    prism(S, C, [(-1.9, .35), (1.95, .35), (1.98, .75), (1.1, .92), (-1.75, .95), (-1.95, .8)], -.78, .78, .07, at(yaw=pi / 2)); prism(S, C, [(-1.55, .9), (.95, .9), (.35, 1.45), (-1.1, 1.47)], -.68, .68, .07, at(yaw=pi / 2))
    prism(S, G, [(-1.4, .97), (.76, .95), (.28, 1.38), (-1.02, 1.4)], -.7, .7, 0, at(yaw=pi / 2)); box(S, G, (0, -1.36, 1.17), (1.1, .06, .34), .02, (-.55, 0, 0))
    for s in (-1, 1):
        for y in (-1.2, 1.25): cyl(S, K, (s * .62, y, .31), (s * .82, y, .31), .31, n=16); cyl(S, P((.5, .5, .5)), (s * .815, y, .31), (s * .83, y, .31), .16, n=10)
        box(S, P((.7, .03, .02), .3), (s * .6, -1.93, .73), (.24, .06, .14), .02); box(S, P((.9, .88, .75), .3), (s * .56, 1.96, .66), (.24, .06, .14), .02)
    box(S, P((.8, .78, .7)), (0, -1.97, .52), (.5, .02, .12), 0); box(S, K, (0, -1.95, .38), (1.5, .1, .1), .02)
    if taxi: box(S, P((.9, .88, .8)), (0, .1, 1.55), (.45, .16, .14), .02); [box(S, P((.03, .06, .3)), (s * .795, -.2, .78), (.01, 3.1, .07), 0) for s in (-1, 1)]
def taxi(): car((.85, .52, .02), True)
def carblue(): car((.08, .2, .4))
def carwhite(): car((.8, .8, .78))
def bus():
    R_, Y, G, K = P((.6, .06, .05), .4), P((.85, .6, .1), .4), P((.05, .08, .1), .2), P((.02, .02, .02))
    box(S, R_, (0, 0, 1.75), (2.4, 9, 2.7), .12); box(S, Y, (0, 0, 1.45), (2.44, 9.03, .22), .02); box(S, G, (0, -4.5, 2.35), (1.9, .08, .9), .04)
    for k in range(7):
        for s in (-1, 1): box(S, G, (s * 1.2, -3.6 + k * 1.2, 2.3), (.06, 1, .85), .03)
    for s in (-1, 1):
        for y in (-2.8, 2.9): cyl(S, K, (s * .9, y, .48), (s * 1.22, y, .48), .48, n=18)
        box(S, P((.8, .05, .02)), (s * .95, -4.52, 1.0), (.2, .06, .25), .02)
    box(S, Y, (0, -4.53, 3.0), (1.7, .05, .24), .01)
def cow():
    W, D = P((.78, .72, .62)), P((.3, .24, .2)); st = people.count()
    people.blob(W, [('l', [(0, -.65, 1.05), (0, .55, 1.08)], [.33, .3]), ('b', (0, .45, 1.32), .2, (.7, 1.1, 1)), ('l', [(0, .65, 1.12), (0, 1.02, 1.38)], [.2, .14]), ('l', [(0, 1.08, 1.42), (0, 1.38, 1.22)], [.14, .085])] + [('l', [(s * .17, y, .95), (s * .17, y + .03, .5), (s * .17, y, .06)], [.12, .06, .055]) for s in (-1, 1) for y in (-.72, .55)] + [('l', [(s * .1, 1.05, 1.46), (s * .3, 1.02, 1.42)], [.045, .03]) for s in (-1, 1)], .03, 3, .7)
    group[S] = group.get(S, []) + group[people.S][st:]; del group[people.S][st:]
    for s in (-1, 1): tube(S, D, [(s * .08, 1.04, 1.53), (s * .17, 1.02, 1.66), (s * .13, 1.05, 1.8)], .022, 6); ball(S, P((.02, .02, .02)), (s * .115, 1.2, 1.4), .022, n=8)
    tube(S, D, [(0, -.98, 1.18), (0, -1.08, .9), (.03, -1.05, .5)], .02, 6); ball(S, D, (.03, -1.05, .45), .05, (1, 1, 2), n=8)
def shikara():
    W, R_, Y = P((.36, .2, .1)), P((.68, .08, .08)), P((.85, .55, .1))
    grid(S, W, lambda u, v: ((.95 * sin(pi * min(1, .06 + u * .88)) ** .6) * (2 * v - 1), -4 + 8 * u, .1 + .42 * abs(2 * v - 1) ** 3 + .75 * abs(2 * u - 1) ** 4), 24, 8, thick=.06)
    for s in (-1, 1):
        for y in (-1.3, .4, 2.0): cyl(S, Y, (s * .7, y, .4), (s * .7, y, 2.1), .04, n=6)
        for k in range(12): box(S, [R_, Y][k % 2], (s * .82, -1.4 + k * .315, 1.98), (.03, .3, .32), .01)
    grid(S, R_, lambda u, v: (.95 * (2 * u - 1), -1.6 + 3.9 * v, 2.1 + .5 * (1 - abs(2 * u - 1) ** 1.6)), 10, 4, thick=.04)
    box(S, R_, (0, .4, .5), (1.2, 2.6, .25), .08); box(S, Y, (0, 1.7, .8), (1.2, .2, .6), .08)
def houseboat():
    W, D, T = P((.45, .27, .14)), P((.1, .07, .05)), P((.62, .42, .24)); prism(S, D, [(-9, .1), (9, .1), (10, 1), (-10, 1)], -2.4, 2.4); box(S, W, (0, 0, 2.5), (17, 4.2, 3), .05); box(S, T, (0, 0, 4.15), (18.4, 5.2, .3), .05)
    for k in range(9): box(S, D, (-7.2 + k * 1.8, -2.12, 2.6), (1, .08, 1.5), .02); arch(T, 1.8, 3.1, 1.4, 2.6, -2.5, -2.4, at(-7.2 + k * 1.8, 0, 1))
    prism(S, P((.4, .1, .08)), [(-6, 4.3), (6, 4.3), (4.5, 5.6), (-4.5, 5.6)], -1.8, 1.8)
def peak():
    """A snowy ridge, 1 unit = 1 metre, for the far horizon."""
    q = random.Random(5); hs = [q.uniform(.45, 1) for _ in range(9)]
    def f(u, v):
        x = (u - .5) * 120; p = u * 8; i = min(7, int(p)); t = p - i; h = hs[i] * (1 - t) + hs[i + 1] * t; h = h * 34 * (1 - abs(2 * u - 1) ** 3) * (1 - .35 * abs(sin(p * pi)))
        return (x + 1.6 * sin(v * 21 + u * 60), -22 * (1 - v) + 1.4 * sin(u * 90) * sin(pi * v), h * (v ** 1.25) + 1.1 * sin(u * 130 + v * 9) * sin(pi * v))
    st = len(group.setdefault(S, [])); grid(S, None, f, 96, 14); me = group[S][st].data; me.materials.append(P((.2, .25, .33))); me.materials.append(P((.88, .92, .98)))
    for p in me.polygons: p.material_index = int(p.center.z > 13 + 5 * sin(p.center.x * .7) + 2 * sin(p.center.x * 2.1))
def train():
    """Three coaches of a local, 36 m long, on the ground."""
    for k in range(3):
        y = (k - 1) * 12.2; box(S, P((.55, .56, .55)), (0, y, 1.9), (2.6, 11.8, 2.7), .12); box(S, P((.32, .1, .34)), (0, y, 1.25), (2.64, 11.7, .75), .02); box(S, P((.75, .73, .68)), (0, y, 3.3), (2.3, 11.6, .2), .06)
        for j in range(9):
            for s in (-1, 1): box(S, P((.05, .06, .08)), (s * 1.31, y - 4.8 + j * 1.2, 2.25), (.05, .85 if j % 4 else 1, .75 if j % 4 != 1 else 1.9), .02)
        for yy in (-4, 4): box(S, P((.03, .03, .03)), (0, y + yy, .35), (2, 2.4, .6), .05)
def tetra(): 
    q = random.Random(2); C = P((.45, .44, .42), .95)
    for k in range(9):
        c = V((q.uniform(-.8, .8), -4.4 + k * 1.1, .35 + q.uniform(-.1, .25))); M = Matrix.Translation(c) @ Euler([q.uniform(0, 3) for _ in range(3)]).to_matrix().to_4x4()
        for d in ((0, 0, 1), (.94, 0, -.33), (-.47, .82, -.33), (-.47, -.82, -.33)): cyl(S, C, (0, 0, 0), V(d) * .95, .3, .2, 6, M)
def barricade(): 
    for k in range(6): box(S, P([(.85, .65, .04), (.05, .05, .06)][k % 2]), (-.75 + k * .3, 0, .85), (.3, .05, .5), 0)
    for s in (-1, 1): tube(S, P((.3, .3, .3)), [(s * .8, -.3, 0), (s * .8, 0, 1.15), (s * .8, .3, 0)], .025, 6)

THINGS = dict(cab=cab, bars=bars, driver=driver, charm=charm, india_gate=india_gate, rumi=rumi, howrah=howrah, gateway=gateway, vidhana=vidhana, kanya=kanya,
              pine=pine, tree=tree, gulmohar=gulmohar, palm=palm, chalet=chalet, shop_a=shop_a, shop_b=shop_b, haveli=haveli, flats=flats, tower=tower, hut=hut, lamp=lamp, milestone=milestone,
              taxi=taxi, carblue=carblue, carwhite=carwhite, bus=bus, cow=cow, shikara=shikara, houseboat=houseboat, peak=peak, train=train, tetra=tetra, barricade=barricade)
INSIDE = ('cab', 'bars', 'driver', 'charm')

def setup(name, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True); m._cache.clear(); group.clear(); people.RIG.clear(); sc = bpy.context.scene
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.74, .82, 1, 1); b.inputs[1].default_value = 1.15 if name in INSIDE else .72
    if name not in INSIDE: box('floor', m.concrete(.3), (0, 0, -.06), (400, 400, .1))
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 1.6 if name in INSIDE else 2.6; l.color = (1, .93, .82); l.angle = .05; o = bpy.data.objects.new('sun', l); sc.collection.objects.link(o); o.rotation_euler = (V((0, 0, 0)) - V((-.55, -.7, .8))).to_track_quat('-Z', 'Y').to_euler()
    sc.view_settings.view_transform = 'Standard'; street.camera(); street.cycles(samples); THINGS[name](); return sc
def joined(name):
    """One mesh, cut along its sharp edges so that each side keeps its own light."""
    bpy.ops.object.select_all(action='DESELECT'); parts = group[S]
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1: bpy.ops.object.join()
    o = bpy.context.object
    if name not in INSIDE and name not in ('flats', 'howrah', 'peak', 'tower'):   # big flat sides need points of their own, or they take the dark of their hidden corners
        bm = bmesh.new(); bm.from_mesh(o.data); longest = max(1.1, max(o.dimensions) / 16)
        for _ in range(4):
            long = [x for x in bm.edges if x.calc_length() > longest]
            if long: bmesh.ops.subdivide_edges(bm, edges=long, cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(o.data); bm.free()
    e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(38); bpy.ops.object.modifier_apply(modifier='e'); return o
VIEWS = {n: ((.2, -.02, 1.62), (.02, 2, 1.5), 62) for n in ('cab', 'driver', 'bars')}
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else None
    if a:
        for name in a[1:] or THINGS:
            sc = setup(name, 16); lo = V([min((o.matrix_world @ v.co)[i] for o in group[S] for v in o.data.vertices) for i in range(3)]); hi = V([max((o.matrix_world @ v.co)[i] for o in group[S] for v in o.data.vertices) for i in range(3)]); c = (lo + hi) / 2; d = (hi - lo).length
            if name == 'cab': n0 = len(group[S]); driver(); bars(); shift(n0 + 0, (0, 0, 0)); [o.data.transform(Matrix.Translation((-.2, 1.62, 1.12))) for o in group[S][-6:]]
            p, t, f = VIEWS.get(name, (c + V((-.45, -1, .35)).normalized() * d * 1.5, c, 42)); cam = sc.camera; cam.location = p; cam.data.angle = math.radians(f); cam.data.clip_start = .02; cam.data.clip_end = 900; cam.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler()
            sc.render.resolution_x, sc.render.resolution_y = (800, 520) if name == 'cab' else (420, 320); sc.render.filepath = f'{a[0]}/{name}.png'; bpy.ops.render.render(write_still=True)
    else:
        for name in THINGS:
            sc = setup(name, 64); o = joined(name); sc.camera.location = (.2, -.02, 1.62) if name in INSIDE else (-3, -40, 5); traffic.write(name, o, traffic.bake(o, sc))
        blob, GL = traffic.blob, traffic.GL
        while len(blob) % 4: blob.append(0)
        GL['buffers'][0]['byteLength'] = len(blob); j = json.dumps(GL, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
        open(OUT, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob); print('RIDE wrote', os.path.getsize(OUT) // 1024, 'KB')
