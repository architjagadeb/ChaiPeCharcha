"""The scenes under the Lucknow postcards: blender -b --factory-startup -P scenes_lucknow.py -- 1995 out_folder [samples] [scale]
Same output as scenes.py. Nobody in them is a real person, and nobody is shown hurt."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scenes_delhi import *; import scenes_delhi as dl
S = 'near'
GREEN, CRIMSON = (.03, .22, .08), (.5, .02, .025)
sheetlike = lambda c=(.72, .69, .6): m.gloss(c, .85)
def paper(x, y, yaw, r, w=.21, h=.3, c=(.72, .69, .6), z=.02):
    """A loose sheet, one corner lifted."""
    k = r.uniform(.01, .07); M = at(x, y, z, yaw); grid(S, sheetlike(c), lambda u, v: ((u - .5) * w, (v - .5) * h, k * (u * v) ** 2 + .004 * sin(u * 9)), 6, 6, M, thick=.002)
    if w > .2: [box(S, m.gloss((.12, .12, .16), .9), (-.01, -.1 + .03 * j, .008), (w * (.7 if j % 3 else .45), .006, .002), 0, M=M) for j in range(7)]

# ---------------------------------------------------------------- 1995
def rioter(M, seed, pose):
    r = random.Random(seed); c = r.choice(((.62, .6, .54), (.55, .52, .44), (.6, .58, .53), (.3, .34, .4), (.45, .3, .16), (.25, .1, .08))); up = r.uniform(1.75, 1.95)
    a = {'fist': [((-.3, .05, 1.52), (-.27, -.1, up)), ((.28, .05, 1.12), (.25, -.12, .92))], 'both': [((-.33, -.02, 1.5), (-.25, -.16, up)), ((.33, -.02, 1.5), (.26, -.18, up - .08))], 'push': [((-.29, -.14, 1.26), (-.18, -.4, 1.36)), ((.29, -.14, 1.26), (.18, -.4, 1.4))], 'stick': [((-.32, .05, 1.48), (-.3, -.1, 1.8)), ((.28, .02, 1.12), (.25, -.12, .92))], 'flag': [((-.3, -.05, 1.4), (-.26, -.2, 1.62)), ((.28, .02, 1.12), (.25, -.12, .92))]}[pose]
    person('man', M, r.choice(((.33, .18, .1), (.27, .14, .08), (.38, .22, .13))), c, r.choice((dark(c, .85), (.55, .52, .46), (.08, .08, .1))), a, kurta=r.choice((.4, .5, 0)), hat=r.choice((None, None, ('cap', CRIMSON), ('turban', (.5, .46, .38)))), look=(r.uniform(-16, -4), 0, r.uniform(-14, 14)))
    h = a[0][1]; W = m.wood((.42, .26, .12))
    if pose == 'stick': t = r.uniform(-.35, .35); cyl('people', W, (h[0] - .1 * t, h[1] - .03, h[2] - .35), (h[0] + t, h[1] - .12, h[2] + 1.05), .018, n=6, M=M)
    if pose == 'flag':
        cyl('people', W, (h[0], h[1], .7), (h[0] - .06, h[1] - .1, 3.25), .016, n=6, M=M); w = r.uniform(0, 6)
        for c_, z in ((CRIMSON, 2.93), (GREEN, 2.6)): grid('people', m.cloth(c_), lambda u, v: (h[0] - .05 + 1.0 * u, h[1] - .1 + .1 * sin(u * 7 + w) * u, z + .33 * v - .16 * u * u), 14, 4, M, thick=.006)
def y1995():
    sky([(0, (.32, .2, .2)), (.1, (.13, .12, .2)), (.35, (.045, .06, .14)), (.9, (.015, .022, .06))], .75, ((-.6, .3, .7), .55, (.5, .62, 1), .1)); use(S); lk.use('near')
    ground(dust((.3, .22, .14), (.17, .12, .08), (.1, .13, .05)), lambda x, y: .03 * mn.noise(V((x * .7, y * .7, 0))), 60, -14, 120)
    W, T, K, G = lk.lime((.66, .62, .5), .9), lk.lime((.52, .3, .16), .6), m.gloss((.012, .012, .014), .9), (.05, .16, .11)
    # The guest house: a verandah of arches, closed shutters above, a porch in the middle
    Y = 15.
    box(S, W, (0, Y + 5.6, 4.3), (25, 6, 8.6)); box(S, W, (0, Y + 1.3, .2), (25.6, 3.4, .4)); box(S, m.concrete(.2), (0, Y + 1.3, 4.2), (25.6, 3.3, .3))
    for k in range(10):
        x = -11.25 + 2.5 * k
        lk.bay(W, x, .4, 2.5, 3.7, .92, 1.9, 2.95, Y, .45, 7, .1, T); box(S, K, (x, Y + 2.55, 1.6), (1.15, .1, 2.4)) if k % 3 else shuttered(x, .6, 1.3, 2.3, G, Y + 2.55, 0)
        lit = k == 6; shuttered(x, 5.15, 1.25, 2.35, G, Y + 2.56, 1.0 if lit else 0., 4.5 if lit else 0.); surround(T, x, 5.15, 1.25, 2.35, Y + 2.5, .5, .1, .1)
    for z in (4.42, 8.7): box(S, T, (0, Y + (-.05 if z < 5 else 2.4), z), (25.8, .35, .22), .03)
    for k in range(66): cyl(S, W, (-12.6 + k * .388, Y + .05, 4.4), (-12.6 + k * .388, Y + .05, 5.2), .07, .05, 6)
    box(S, W, (0, Y + .05, 5.24), (25.6, .24, .13)); box(S, W, (0, Y + 2.6, 9.15), (25.4, .22, .8)); [ball(S, W, (-12.5 + 2.5 * k, Y + 2.6, 9.7), .2, n=10) for k in range(11)]
    for s in (-1, 1): [cyl(S, W, (s * 2.6, Y - q, 0), (s * 2.6, Y - q, 3.9), .3, .24, 14) for q in (.4, 3.2)]
    box(S, W, (0, Y - 1.7, 4.15), (6.4, 4, .55), .04); box(S, T, (0, Y - 3.74, 4.15), (6.2, .06, .1))
    box(S, m.paint((.05, .13, .09), .3), (0, Y - 3.85, 4.95), (4.9, .1, .95), .02); words('STATE GUEST HOUSE\nLUCKNOW', m.gloss((.85, .82, .7), .6), .42, at(0, Y - 3.92, 4.95))
    # The gate, thrown open, one leaf off its hinge
    I = m.paint((.03, .04, .04), .5)
    for s in (-1, 1):
        box(S, W, (s * 3.75, 1.6, 1.35), (.75, .75, 2.7), .03); box(S, T, (s * 3.75, 1.6, 2.78), (.95, .95, .16), .03); ball(S, W, (s * 3.75, 1.6, 3.1), .26, n=14); box(S, W, (s * 9, 1.7, .8), (9.8, .3, 1.6)); box(S, T, (s * 9, 1.7, 1.65), (9.8, .42, .12))
        M = at(s * 3.35, 1.7, .1, s * -1.25 if s > 0 else 1.0) @ (Matrix.Rotation(-.16, 4, 'Y') if s < 0 else Matrix.Identity(4)); [tube(S, I, [(-s * .1, 0, z), (-s * 2.9, 0, z)], .03, 6, M) for z in (.15, 1.2, 2.0)]
        for k in range(15): X = -s * (.1 + .2 * k); tube(S, I, [(X, 0, .1), (X, 0, 2.2 + .25 * sin(k / 14 * pi))], .016, 5, M)
    r = random.Random(5); poses = ('fist', 'stick', 'both', 'fist', 'flag', 'stick', 'fist', 'both'); kit.FINE = .42
    for k, (x, y, p) in enumerate(((-2.0, 1.9, 'fist'), (-.75, 2.5, 'stick'), (.75, 2.1, 'flag'), (2.1, 2.7, 'both'), (-2.7, 3.9, 'flag'), (.1, 3.8, 'fist'), (1.5, 4.0, 'stick'))): rioter(at(x, y, .02, pi + r.uniform(-.3, .3)), k + 1, p)
    kit.FINE = .22
    for k in range(38): y = r.uniform(5, 13.2); x = r.uniform(-1, 1) * (3 + y * .42); rioter(at(x, y, .02, pi - x * .05 + r.uniform(-.35, .35)), k + 20, poses[k % 8])
    for k, x in enumerate((-1.0, -.2, .7, 1.5, -6.3, -5.6, 6.1, 6.9)): rioter(at(x, Y - .3 + (.5 if abs(x) < 3 else -1.3), .02, pi), k + 80, 'push')
    # The power is cut: a line hangs loose from its pole
    pole(-5.3, 5.6, 7.6); tube(S, IRON(), [(-5.1, 5.6, 7.1), (-4.6, 5.5, 5.2), (-4.75, 5.3, 3.4), (-4.4, 5.0, 2.3), (-4.0, 4.9, 2.1)], .022, 6); wires((-5.3, 5.6, 7), (-18, 4, 7), 3, .5, 2)
    lk.palm(-10.5, 11, 9.5, 2); lk.palm(11.2, 9.5, 8.6, 5); [tree((.02, .05, .025), x, y, -.3, h, .95, k) for k, (x, y, h) in enumerate(((-17, 22, 12), (18, 24, 13), (-24, 32, 15), (25, 34, 15), (4, 38, 14)))]
    # Headlamps from the road behind, lamps in the crowd, one lit room
    street.spot((-1.5, -9, 2.2), (-.5, 14, 2.4), 2900, (1, .78, .46), math.radians(64), .35); street.spot((5.5, -8, 1.6), (4, 14, 4), 1200, (1, .8, .5), math.radians(48), .3)
    street.point((3.75, Y + 1.5, 6.2), 150, (1, .55, .2), .2); street.area((0, 8, 12), (18, 9), 420, (.38, .52, 1), (0, 0, 0)); [street.point((x, y, 2.6), 60, (1, .55, .2), .15) for x, y in ((-3.6, 8.5), (3.4, 10.5))]
    bricks_about(60, lambda r: (r.gauss(0, 2.2), r.uniform(-4, 4)), 3); [paper(r.gauss(0, 1.6), r.uniform(-3.5, 1), r.uniform(0, 6), r) for _ in range(9)]
    return {'wide': look((.3, -5.6, 2.75), (.35, 12, 3.35), 54), 'tall': look((.6, -7.4, 2.8), (.7, 12, 3.9), 50)}

# ---------------------------------------------------------------- 2010
def motorbike(M):
    """Two men on a motorcycle, seen from behind. Rides along +y."""
    K, C, B = m.gloss((.015, .015, .015), .7), m.gloss((.5, .5, .48), .25, .9), m.gloss((.02, .02, .03), .25)
    for y in (-.62, .68): torus(S, K, (0, y, .31), .27, .055, (1, 0, 0), M, 24, 8); cyl(S, C, (-.05, y, .31), (.05, y, .31), .1, n=12, M=M)
    ball(S, B, (0, .22, .83), .21, (.75, 1.35, .75), M, 16); box(S, K, (0, -.3, .8), (.27, .85, .1), .04, M=M); box(S, C, (0, .05, .42), (.24, .4, .3), .05, M=M); tube(S, C, [(.17, .1, .32), (.19, -.5, .33), (.2, -.85, .4)], .045, 8, M); tube(S, C, [(0, .68, .32), (0, .48, .98)], .035, 7, M); tube(S, C, [(-.36, .35, 1.03), (0, .45, 1.02), (.36, .35, 1.03)], .016, 6, M)
    box(S, B, (0, -.74, .68), (.2, .2, .1), .03, M=M); ball(S, m.glow((1, .06, .03), 7), (0, -.86, .72), .065, (1.3, .6, .8), M, 10); box(S, m.gloss((.6, .58, .5), .6), (0, -.86, .52), (.26, .02, .14), 0, M=M)
    F = M @ Matrix.Rotation(pi, 4, 'Z'); ride = [((-.3, -.12, 1.14), (-.28, -.4, 1.0)), ((.3, -.12, 1.14), (.28, -.4, 1.0))]
    person('rider', F @ at(0, .02, 0), (.3, .16, .09), (.06, .07, .1), (.05, .05, .06), ride, seat=.86, hat=('monkey', (.05, .05, .055))); person('rider', F @ at(0, .46, 0), (.3, .16, .09), (.2, .09, .05), (.07, .07, .08), [((-.29, .0, 1.12), (-.2, -.2, .98)), ((.29, .0, 1.12), (.2, -.2, .98))], seat=.9, hat=('monkey', (.1, .07, .05)))
def ambulance(M):
    """A government ambulance that never ran: flat tyres, weeds, dust. Nose along -y."""
    W, K, G, Rd = m.paint((.62, .6, .53), .75, .7), m.gloss((.015, .015, .015), .85), m.gloss((.05, .065, .07), .35), m.paint((.5, .03, .03), .5, .6)
    prism(S, W, [(-2.35, .42), (2.1, .42), (2.1, 2.2), (-1.25, 2.2), (-1.8, 1.3), (-2.3, 1.12)], -.85, .85, .06, M @ Matrix.Rotation(pi / 2, 4, 'Z'))
    prism(S, G, [(-.7, 1.36), (.7, 1.36), (.6, 2.02), (-.6, 2.02)], -.02, .02, 0, M @ Matrix.Translation((0, -1.56, .0)) @ Matrix.Rotation(-.0, 4, 'X') @ Matrix.Translation((0, 0, 0)) @ Matrix.Rotation(-.55, 4, 'X') @ Matrix.Translation((0, .92, -.1)))
    for s in (-1, 1):
        box(S, Rd, (s * .862, .2, 1.12), (.02, 4.2, .16), 0, M=M); [box(S, G, (s * .862, y, 1.68), (.02, w, .5), .01, M=M) for y, w in ((-.95, .5), (-.1, .9), (1.2, 1.1))]
        [cyl(S, K, (s * .62, y, .27), (s * .88, y, .27), .3, n=18, M=M @ Matrix.Scale(.86, 4, (0, 0, 1))) for y in (-1.5, 1.35)]; cyl(S, m.gloss((.75, .7, .55), .2), (s * .58, -2.34, .88), (s * .58, -2.4, .88), .12, n=14, M=M)
        words('AMBULANCE', Rd, .3, M @ Matrix.Translation((s * .875, .5, .78)) @ Matrix.Rotation(s * pi / 2, 4, 'Z'))
    box(S, K, (0, -2.4, .5), (1.6, .1, .16), .03, M=M); box(S, m.gloss((.25, .02, .02), .4), (0, -.7, 2.29), (.9, .22, .16), .04, M=M); words('AMBULANCE', Rd, .2, M @ Matrix.Translation((0, -2.36, 1.02)))
def y2010():
    sky([(0, (1, .76, .5)), (.09, (.93, .76, .6)), (.3, (.6, .67, .7)), (.9, (.3, .43, .55))], .85, ((.32, -.85, .3), 3.8, (1, .7, .42), .05)); use(S); lk.use('near'); r = random.Random(4)
    ground(dust((.4, .31, .19), (.26, .2, .12), (.14, .2, .06)), lambda x, y: .06 * mn.noise(V((x * .6, y * .6, 0))) * smooth(2.7, 3.6, abs(x)) - .02, 60, -14, 160)
    grid(S, tar(), lambda u, v: (-2.7 + 5.4 * u, -12 + 130 * v, .015 + .02 * (1 - (2 * u - 1) ** 2)), 6, 60); [box(S, m.paint((.62, .6, .54), .6, .8), (0, y, .038), (.1, 1.5, .004)) for y in range(4, 90, 5)]
    # Left: the health centre behind its wall, locked. Right: a park wall under neem trees
    P, Q = m.plaster((.55, .5, .36)), m.plaster((.3, .42, .38))
    with placed(at(-5.6, 13.5, 0, LEFT)):
        box(S, P, (0, 3, 2.1), (15, 6, 4.2)); box(S, Q, (0, -.04, .5), (15.1, .1, 1.0)); box(S, m.concrete(.25), (0, 2.4, 4.3), (15.6, 7.4, .22)); [shuttered(x, 1.2, 1.2, 1.7, (.1, .2, .16), -.03, 0, 0, False) for x in (-5.8, -3.6, 3.8, 6)]
        box(S, m.gloss((.2, .22, .22), .5, .7), (0, -.05, 1.35), (2.4, .08, 2.6)); [box(S, m.gloss((.3, .32, .32), .45, .7), (0, -.1, .15 + .13 * k), (2.4, .03, .05)) for k in range(19)]; box(S, m.gloss((.5, .38, .1), .3, .9), (0, -.16, .3), (.14, .08, .17), .02)
        box(S, m.paint((.75, .72, .62), .4), (0, -.14, 3.35), (6.4, .1, 1.0), .02); words('HEALTH CENTRE', m.gloss(CRIMSON, .6), .6, at(0, -.21, 3.35))
    ambulance(at(-3.85, 6.7, 0, .16)); [prism(S, m.gloss((.08, .15, .03), .8), [(0, 0), (.03, 0), (.09 + r.uniform(-.1, .1), r.uniform(.25, .55))], 0, .006, 0, at(-3.8 + r.uniform(-1.1, 1.2), 6.6 + r.uniform(-2.7, 2.4), 0, r.uniform(0, 6))) for _ in range(120)]
    C = m.wood((.42, .28, .15))
    for x, y, z, yaw in ((-2.45, 4.3, 0, .2), (-2.95, 4.75, 0, -.1), (-2.65, 4.5, .4, .35), (-1.8, 4.75, 0, 1.0)): M = at(x, y, z, yaw); box(S, C, (0, 0, .2), (.55, .42, .4), .01, M=M); words('GOVT SUPPLY', m.gloss((.05, .12, .3), .8), .075, M @ Matrix.Translation((0, -.213, .24))); box(S, m.gloss((.5, .42, .28), .5), (0, 0, .402), (.55, .07, .004), 0, M=M)
    box(S, lk.lakhauri(), (4.3, 24, .75), (.3, 66, 1.5)); box(S, m.concrete(.3), (4.3, 24, 1.55), (.46, 66, .12)); [box(S, m.concrete(.3), (4.3, y, .9), (.5, .5, 1.9), .03) for y in range(-6, 58, 8)]
    use('rest'); [street.tree(k, x, y, h, n, sd) for k, (x, y, h, n, sd) in enumerate(((6.4, 5.5, 6.2, 3600, 3), (6.8, 17, 7, 3000, 11), (6.2, 30, 7, 2200, 5), (-5.2, 27, 6.5, 2600, 7), (-5.4, 40, 7, 2000, 9)))]; use(S)
    [tree((.12, .16, .09), x, y, -.3, h, .9, k) for k, (x, y, h) in enumerate(((-9, 58, 11), (9, 54, 11), (-15, 72, 14), (14, 74, 14), (-4.5, 86, 12), (5, 92, 12)))]
    for k, y in enumerate((14, 30, 46)): pole(3.6, y, 7.2)
    wires((3.6, 14, 6.8), (3.6, 30, 6.8), 4, .5, 1); wires((3.6, 30, 6.8), (3.6, 46, 6.8), 4, .5, 2); wires((3.6, 14, 6.8), (3.4, -6, 6.6), 4, .6, 3)
    kit.FINE = .5; motorbike(at(.75, 9.6, .04, -.05) @ Matrix.Rotation(.05, 4, 'Y')); plume((.6, 8.5, .35), (.1, 6.4, .6), .08, .3, 10, smoke((.7, .68, .64), .2, 0), 4)
    # What the doctor was carrying: a stick, spectacles, one shoe, a stethoscope, files. And the money it was about
    K, St = m.gloss((.012, .013, .016), .3), m.gloss((.65, .65, .63), .2, .9)
    p = [(-.75, .1), (-.35, .5), (.2, .55), (.5, .2), (.35, -.2), (-.05, -.3), (-.3, -.05), (-.1, .22), (.3, .1), (.75, -.25), (1.05, -.2)]; pts = [V((*p[max(0, i - 1)], 0)) * ((1 - t) ** 2 / 2) + V((*p[i], 0)) * (.5 + t - t * t) + V((*p[min(len(p) - 1, i + 1)], 0)) * (t * t / 2) for i in range(len(p)) for t in (0, .25, .5, .75)]
    M = at(-.1, 1.0, .07, .1) @ Matrix.Scale(.74, 4); tube(S, K, pts, .024, 8, M); cyl(S, St, (1.08, -.2, -.02), (1.08, -.2, .05), .1, .085, 20, M); cyl(S, K, (1.08, -.2, .05), (1.08, -.2, .06), .075, n=20, M=M); [tube(S, St, [(-.75, .1, 0), (-.95, .1 + s * .16, .02), (-1.2, .1 + s * .17, .03), (-1.32, .1 + s * .07, .03)], .015, 7, M) for s in (-1, 1)]
    with placed(at(1.45, 1.35, .04, .5)):
        [torus(S, K, (s * .085, 0, .055), .062, .008, (0, 1, .25), n=20, k=6) for s in (-1, 1)]; [tube(S, K, [(s * .148, 0, .07), (s * .155, .22, .01)], .006, 5) for s in (-1, 1)]; tube(S, K, [(-.025, 0, .07), (.025, 0, .07)], .006, 5)
    cyl(S, m.wood((.25, .1, .04)), (-1.75, 1.0, .06), (-.65, 2.25, .06), .022, .018, 8); torus(S, m.wood((.25, .1, .04)), (-1.79, .87, .06), .1, .022, (0, 0, 1), n=18, k=7)
    with placed(at(1.7, 2.7, .04, 2.2)): blob(m.gloss((.5, .5, .48), .7), [('l', [(0, .1, .06), (0, -.1, .05)], [.062, .058]), ('b', (0, .12, .1), .055, (1, 1, 1))], .01, 3, .5); box(S, m.gloss((.7, .7, .66), .8), (0, 0, .015), (.115, .34, .035), .015)
    F = [m.cloth((.45, .3, .13)), m.cloth((.4, .06, .05))]
    for k, (x, y, yaw) in enumerate(((-.9, 2.3, .5), (1.0, 2.3, -.4), (-1.3, .35, 1.2))): [box(S, F[k % 2], (0, 0, .015 + .03 * j), (.27, .37, .008), 0, (0, -.25 * j, 0), at(x, y, .04, yaw)) for j in (0, 1)]
    for k in range(46): t = r.random(); y = -1.6 + 9 * t ** 1.4; paper(r.gauss(.1, .85 + .06 * y), y, r.uniform(0, 6.3), r, z=.045 + .004 * (k % 5))
    for k in range(34): y = r.uniform(-1.2, 6); c = ((.46, .3, .36), (.4, .42, .28))[k % 2]; paper(r.gauss(.4, 1.), y, r.uniform(0, 6.3), r, .16, .073, c, .06 + .003 * (k % 4))
    for k in range(13): M = Matrix.Translation((r.uniform(-1.2, 1.9), r.uniform(4, 11), r.uniform(.4, 1.9))) @ Matrix.Rotation(r.uniform(-1, 1), 4, 'X') @ Matrix.Rotation(r.uniform(-1, 1), 4, 'Y'); w, h, c = ((.21, .3, (.75, .72, .63)), (.17, .08, (.46, .3, .36)))[k % 2]; grid(S, sheetlike(c), lambda u, v: ((u - .5) * w, (v - .5) * h, .04 * sin(u * 4 + k)), 6, 4, M, thick=.002)
    for y, d in ((17, .1), (25, .16), (35, .22), (48, .3), (64, .34)): grid(S, smoke((1, .86, .68), d, .12), lambda u, v: (-90 + 180 * u, y, -1 + 60 * v), 2, 2)       # morning mist, in veils
    return {'wide': look((.1, -2.9, 1.75), (-.2, 8, .95), 58), 'tall': look((.15, -3.7, 1.95), (-.15, 8, 1.3), 52)}

# ---------------------------------------------------------------- 2020
def bundle(x, y, z, r, k=1.):
    """Case papers tied in red cloth."""
    w, d, h = .42 * k * r.uniform(.9, 1.1), .32 * k, r.uniform(.13, .24) * k; M = at(x, y, z, r.uniform(-.2, .2)); c = r.choice(((.42, .03, .03), (.42, .03, .03), (.34, .05, .03), (.5, .36, .16)))
    box(S, sheetlike((.6, .52, .36)), (0, 0, h / 2), (w * .97, d * .97, h * .8), .01, M=M); box(S, m.cloth(c), (0, 0, h * .9), (w, d, h * .22), .02, M=M); box(S, m.cloth(c), (0, 0, h * .08), (w, d, h * .16), .015, M=M); [box(S, m.cloth(dark(c, .6)), (q * w * .5, 0, h / 2), (.02, d * 1.02, h * 1.02), 0, M=M) for q in (-.4, .4)]; return h
def y2020():
    sky([(0, (.95, .86, .7)), (.3, (.75, .8, .85)), (.9, (.4, .55, .75))], 1.1, ((-.8, -.28, .46), 17, (1, .78, .48), .012)); use(S); lk.use('near'); r = random.Random(3)
    W, D, PL, FL = m.wood((.27, .12, .045)), m.wood((.15, .06, .025)), m.plaster((.5, .53, .4)), tiles((.45, .4, .3), (.16, .1, .07), 1.6, .4); X, Y, H = 5.6, 12.6, 5.6
    grid(S, FL, lambda u, v: (-X + 2 * X * u, -5 + (Y + 5) * v, 0), 4, 4); box(S, PL, (0, Y + .1, H / 2), (2 * X, .2, H)); box(S, PL, (X + .1, 4, H / 2), (.2, 18, H)); box(S, m.plaster((.6, .58, .48)), (0, 4, H + .1), (2 * X + .4, 18, .2))
    [box(S, D, (x, 4, H - .14), (.22, 18, .28)) for x in (-2.8, 0, 2.8)]
    # Tall windows on the left let the sun in
    wy = (-1.6, 2.0, 5.6, 9.2); edges = [-5] + [q for y in wy for q in (y - .75, y + .75)] + [Y]
    for a, b in zip(edges[::2], edges[1::2]): box(S, PL, (-X - .15, (a + b) / 2, H / 2), (.3, b - a, H))
    for y in wy:
        box(S, PL, (-X - .15, y, .65), (.3, 1.5, 1.3)); box(S, PL, (-X - .15, y, H - .4), (.3, 1.5, .8)); [box(S, D, (-X - .08, y + q, 3.05), (.09, .06, 3.5)) for q in (-.72, 0, .72)]; [box(S, D, (-X - .08, y, z), (.09, 1.5, .06)) for z in (1.32, 2.4, 3.6, 4.78)]
    for s, a, b in ((1, -5, Y),): box(S, W, (s * X - .04, (a + b) / 2, .62), (.08, b - a, 1.24)); box(S, D, (s * X - .07, (a + b) / 2, 1.27), (.14, b - a, .09)); [box(S, D, (s * X - .1, y, .62), (.06, .09, 1.2)) for y in lin(a, b, 14)]
    box(S, W, (0, Y - .05, 1.55), (2 * X, .1, 3.1)); box(S, D, (0, Y - .1, 3.14), (2 * X, .2, .12)); [box(S, D, (x, Y - .12, 1.55), (.1, .08, 3.0)) for x in lin(-X, X, 12)]
    # The judge's bench, three high chairs, nobody
    box(S, W, (0, 10.9, .25), (8.4, 3.2, .5)); box(S, W, (0, 9.7, 1.12), (6.8, .16, 1.3), .02); box(S, D, (0, 9.8, 1.8), (7.1, .75, .1), .02); [box(S, D, (-2.72 + 1.36 * k, 9.6, 1.1), (1.05, .05, .85), .02) for k in range(5)]; [box(S, W, (-2.72 + 1.36 * k, 9.58, 1.1), (.85, .05, .65), .02) for k in range(5)]
    for x, k in ((0, 1.16), ): box(S, D, (x, 11.3, 2.05), (1.0 * k, .14, 1.75 * k), .06); box(S, m.gloss((.3, .02, .025), .5), (x, 11.2, 2.0), (.76 * k, .1, 1.35 * k), .06); [ball(S, D, (x + s * .5 * k, 11.3, 3.1), .08, n=10) for s in (-1, 1)]
    words('SPECIAL COURT', m.gloss((.75, .55, .2), .35, .7), .42, at(0, Y - .22, 3.72)); cyl(S, D, (0, Y - .02, 4.62), (0, Y - .12, 4.62), .4, n=30); cyl(S, sheetlike((.8, .77, .68)), (0, Y - .1, 4.62), (0, Y - .14, 4.62), .34, n=30); [box(S, D, (L / 2 * sin(a), Y - .16, 4.62 + L / 2 * cos(a)), (.03, .01, L), 0, (0, a, 0)) for a, L in ((.35, .2), (0., .28))]
    for x in (-2.9, -2.3, 2.2, 2.8):
        z = 1.85
        while z < 2.6 + .3 * (abs(x) > 2.5): z += bundle(x, 9.8, z, r, 1.05)
    # The dock: a rail, and thirty-two chairs for thirty-two accused
    for row in range(4):
        for k in range(8):
            x = -3.35 + .87 * k + (.5 if k > 3 else 0); y = 4.0 + 1.12 * row; M = at(x, y, 0, pi + r.uniform(-.1, .1)); [cyl(S, W, (sx * .2, sy * .19, 0), (sx * .2, sy * .19 * 1.02, .45 if sy < 0 else .98), .02, n=6, M=M) for sx in (-1, 1) for sy in (-1, 1)]; box(S, m.cloth((.42, .33, .18)), (0, 0, .46), (.44, .43, .04), .01, M=M); [box(S, W, (0, .2, z), (.42, .025, .09), .01, M=M) for z in (.68, .9)]
    for s in (-1, 1):       # case papers of twenty-eight years along both walls
        for k in range(15):
            for c in range(2):
                x = s * (X - .4 - .5 * c); y = 1.2 + k * .55; z, top = 0, (1.9 - .75 * c) * r.uniform(.55, 1.1)
                while z < top: z += bundle(x, y, z, r, 1.08)
    # In front: the evidence table, and on it one old brick with a label
    T = m.wood((.3, .14, .055)); box(S, T, (.1, 1.0, .84), (2.9, 1.15, .07), .015); box(S, D, (.1, .48, .74), (2.7, .04, .16)); [box(S, D, (.1 + sx * 1.32, 1.0 + sy * .46, .4), (.09, .09, .8), .01) for sx in (-1, 1) for sy in (-1, 1)]
    B = lk.lakhauri(); M = at(-.3, .98, .875, .28); box(S, m.cloth((.7, .67, .58)), (.02, 0, .006), (.86, .55, .012), .004, M=M)
    P5 = lambda q: (1 if q > 0 else -1) * abs(q) ** .16
    def brick(u, v): a, b = 2 * pi * u, pi * (v - .5); x, y, z = .29 * P5(cos(a)) * abs(cos(b)) ** .16, .15 * P5(sin(a)) * abs(cos(b)) ** .16, .095 * P5(sin(b)); q = 1 + .06 * mn.noise(V((x * 14, y * 14, z * 14 + 3))); x = min(x, .2 + .5 * y + .06 * mn.noise(V((y * 22, z * 22, 1)))); return (x * q, y * q, .1 + z * q)      # one end broken off
    grid(S, m.plaster((.42, .13, .06)), brick, 96, 60, M); box(S, m.concrete(.42), (-.08, .02, .197), (.26, .2, .014), .006, (0, 0, .1), M); [box(S, m.plaster((.36, .12, .065)), (r.uniform(-.38, .38), r.uniform(-.24, .24), .02), (.035, .028, .02), .004, (0, 0, r.uniform(0, 3)), M) for _ in range(16)]
    tube(S, m.cloth((.5, .04, .03)), [(.1, -.1, .16), (.2, -.17, .09), (.3, -.22, .03)], .006, 5, M); Q = M @ at(.42, -.24, .03, -.2) @ Matrix.Rotation(-.62, 4, 'X'); box(S, sheetlike((.78, .66, .4)), (0, 0, .06), (.34, .008, .15), .003, M=Q); words('EVIDENCE', m.gloss((.08, .05, .1), .8), .062, Q @ Matrix.Translation((0, -.008, .06)), .003)
    bundle(-1.08, 1.2, .875, r, 1.0); bundle(-1.06, 1.2, 1.07, r, .92); bundle(1.22, 1.2, .875, r, 1.1); [paper(.75 + .1 * k, .75 + .05 * k, .3 * k, r, z=.885 + .004 * k) for k in range(3)]
    for y in (3.2, 7.2):    # ceiling fans, still
        cyl(S, D, (0, y, 4.35), (0, y, H), .025, n=6); cyl(S, m.gloss((.5, .47, .4), .4), (0, y, 4.25), (0, y, 4.42), .16, n=16); [box(S, m.gloss((.5, .47, .4), .5), (.68 * cos(a), y + .68 * sin(a), 4.32), (1.05, .15, .015), 0, (0, 0, a)) for a in (.4, .4 + 2 * pi / 3, .4 + 4 * pi / 3)]
    street.area((0, 3.5, 5.3), (8, 9), 95, (.8, .88, 1), (0, 0, 0)); street.area((0, -4.4, 3.2), (7, 3), 45, (.9, .92, 1), (math.radians(78), 0, 0)); street.point((0, 8.4, 4.4), 90, (1, .75, .45), .5); [street.area((-X + .25, y, 3.1), (1.4, 3.3), 60, (1, .86, .62), (0, math.radians(-90), 0)) for y in wy]
    return {'wide': look((.2, -2.3, 2.3), (.1, 8, .95), 60), 'tall': look((.2, -2.9, 2.3), (.1, 8, 1.45), 56)}

# ---------------------------------------------------------------- the Rumi Darwaza and the Bara Imambara, for the foot of the page
def rumi():
    sky([(0, (1, .8, .58)), (.1, (.95, .8, .66)), (.3, (.66, .72, .76)), (.9, (.34, .5, .64))], .8, ((-.55, -.7, .5), 4.6, (1, .76, .48), .03)); use(S); lk.use('near'); r = random.Random(6)
    ground(lk.grass(), lambda x, y: -.05 + .15 * mn.noise(V((x * .15, y * .15, 0))), 400, -20, 400); A, T, K = lk.lime((.66, .54, .32), .7), lk.lime((.72, .64, .46), .5), m.gloss((.035, .025, .018), .9)
    with placed(at(-3, 22)): lk.rumi()
    lk.use('near'); use(S)
    with placed(at(66, 92, 0, -.32)):       # the Imambara: three tiers of arches, a parapet of petals, little domes
        for z, h, n, d in ((0, 8, 21, 0), (8.2, 5, 27, 1.2), (13.4, 3.4, 33, 2.4)):
            L_ = 74 - d * 4; box(S, A, (0, 6 + d, z + h / 2), (L_, 10, h)); [lk.bay(A, -L_ / 2 + L_ * (k + .5) / n, z, L_ / n, h, L_ / n * .34, h * .45, h * .76, d, .6, 5, .12, T, K) for k in range(n)]; box(S, T, (0, .7 + d, z + h + .1), (L_ + .8, 1.8, .35), .04); [lk.petal(T, -L_ / 2 + L_ * (k + .5) / 60, d + .2, z + h + .2, .95, 1.0) for k in range(60)]
        for k in range(9): x = -30 + 7.5 * k; lk.chhatri(x, 4, 17.8, 1.35, T, 2.2)
        for s in (-1, 1): cyl(S, A, (s * 37, 1, 0), (s * 37, 1, 20), 2.2, 1.7, 10); lk.chhatri(s * 37, 1, 20, 1.9, T, 2.4)
    with placed(at(-20, 6)): lk.skyline()
    lk.use('near'); use(S)
    # Lawns, clipped hedges and roses before them, and a road for the tongas
    grid(S, dust((.55, .42, .27), (.42, .31, .19), (.4, .34, .2)), lambda u, v: (-150 + 300 * u, 33 + 9 * v, .12), 40, 4); grid(S, dust((.55, .42, .27), (.42, .31, .19), (.4, .34, .2)), lambda u, v: (-3 + (2 * u - 1) * (3.2 + 1.5 * (1 - v)), -8 + 42 * v, .13), 4, 20)
    H, FL = m.gloss((.05, .12, .03), .95), [m.gloss(c, .8) for c in ((.75, .12, .2), (.8, .35, .4), (.78, .72, .6), (.75, .4, .05))]
    for s in (-1, 1):
        for y in (3, 11, 19, 27):
            box(S, H, (-3 + s * 24, y, .4), (36, 1.0, .95), .2)
            for k in range(70): x = -3 + s * r.uniform(6, 41); ball(S, FL[(k + int(y)) % 4], (x, y - .55 + r.uniform(-.3, .3), r.uniform(.45, 1.05)), r.uniform(.12, .24), (1, 1, .8), n=6)
        [ball(S, H, (-3 + s * 6.3, y, .9), 1.0, (1, 1, 1.15), n=14) for y in (3, 11, 19, 27)]
    for x, y, h, k in ((-31, 30, 12, 2), (-22, 45, 11, 5), (27, 42, 12.5, 7), (36, 28, 12, 9), (-52, 40, 13, 3), (54, 47, 12, 4), (15, 53, 9, 8)): lk.palm(x, y, h, k)
    [tree(((.1, .17, .06), (.14, .2, .06), (.2, .21, .07))[k % 3], x, y, -.4, h, 1.0, k) for k, (x, y, h) in enumerate([(r.choice((-1, 1)) * r.uniform(38, 130), r.uniform(56, 130), r.uniform(8, 13)) for _ in range(60)])]
    lk.tonga.tonga(at(-15, 36, .13, -pi / 2)); lk.tonga.tonga(at(12, 38, .13, pi / 2)); kit.FINE = .25; [villager(at(x, y, .12, yaw), k, c, (.5, .1, .12), k % 2 == 0) for k, (x, y, yaw, c) in enumerate(((-4.2, 16, 2.6, (.7, .68, .6)), (-3.1, 16.4, 3.0, (.3, .45, .5)), (-1.4, 25, .2, (.7, .66, .5)), (4, 35, 1.4, (.6, .3, .3)), (-9, 37, -1.3, (.7, .7, .64))))]
    return {'foot': look((-1, -14, 4.6), (1.5, 60, 11.5), 62)}

if __name__ == '__main__': run({'1995': y1995, '2010': y2010, '2020': y2020, 'rumi': rumi})
