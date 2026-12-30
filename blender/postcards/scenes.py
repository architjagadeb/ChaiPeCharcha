"""The scenes under the Kashmir postcards, to be painted over by art/postcards/paint.py. Other cities have a file of their own and use `run`.
blender -b --factory-startup -P scenes.py -- 1947 out_folder [samples] [scale]
Saves for each shape of card a picture, <name>-<shape>.png, and its depth and normals, .exr. Reuses the auto ride's models."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); RIDE = os.path.join(HERE, '../ride'); sys.path[:0] = [RIDE, os.path.join(RIDE, 'cities')]
from kit import *; import kit, boats, srinagar as sr
from mathutils import noise as mn
from srinagar import field, lin, smooth, ridged, peak, snow
S = 'near'
SIZES = {'wide': (960, 787), 'tall': (760, 884), 'foot': (1800, 620)}
def sky(col, power, sun=None):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; b = t.nodes['Background']; b.inputs[1].default_value = power
    # Paler and warmer towards the horizon, as it is seen; painters start with this wash
    g, s, r = t.nodes.new('ShaderNodeTexCoord'), t.nodes.new('ShaderNodeSeparateXYZ'), t.nodes.new('ShaderNodeValToRGB'); t.links.new(g.outputs['Generated'], s.inputs[0]); t.links.new(s.outputs[2], r.inputs[0]); t.links.new(r.outputs[0], b.inputs[0])
    e = r.color_ramp.elements; e[0].position, e[0].color = col[0][0], (*col[0][1], 1); e[1].position, e[1].color = col[-1][0], (*col[-1][1], 1)
    for p, c in col[1:-1]: q = e.new(p); q.color = (*c, 1)
    if sun: to, power, c, size = sun; o, d = street.light('SUN', (0, 0, 9), power, c); d.angle = size; o.rotation_euler = (-V(to)).to_track_quat('-Z', 'Y').to_euler()
def look(p, to, angle, shift=(0, 0)):
    sc = bpy.context.scene; c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); sc.collection.objects.link(o); c.angle = math.radians(angle); c.clip_end = 3000; c.shift_x, c.shift_y = shift
    o.location = p; o.rotation_euler = (V(to) - V(p)).to_track_quat('-Z', 'Y').to_euler(); return o
def mountains(rows, seed=0):
    """Ranges across the view: how far, how high, how jagged, how blue."""
    for d, high, k, far, dip in rows:
        def f(u, v): x = (u - .5) * d * 2.6; e = v if v < .8 else 1 - (v - .8) * 3; return (x, d + v * high * 1.5, -2 + high * max(0, e) * (.3 + .72 * ridged(x + seed + d, v * high * 1.5, k, 8)) * (1 - dip * math.exp(-(x / d / .5) ** 2)))
        grid(S, peak(far), f, 220, 40)
@cached
def dust(a=(.42, .3, .17), b=(.27, .2, .1), g=(.2, .2, .08)):
    n = N('dust'); col = n.mix(n.noise(.35, detail=10, lo=.35, hi=.7), a, b); col = n.mix(n.noise(.12, (1, 2.5, 1), detail=12, lo=.52, hi=.66), col, g); col = n.mix(n.math('MULTIPLY', n.noise(9, detail=8, lo=.5, hi=.8), .5), col, dark(b, .5)); n.bump(n.noise(6, detail=12), .5, .04); return n.done(col, .95)
def ground(mat, f=lambda x, y: 0, w=60, y0=-14, y1=240): field(mat, [w * abs(t) ** 1.8 * (1 if t > 0 else -1) * (1 + 0) for t in lin(-1, 1, 70)], [y0 + (y1 - y0) * t ** 2 for t in lin(0, 1, 80)], f)

def hills(d, high, c, seed): grid(S, m.cloth(c), lambda u, v: ((u - .5) * d * 2.6, d + v * 40, -1 + high * sin(pi * min(1, v * 1.1) * .5) * (.45 + .8 * mn.noise(V((u * 9 + seed, v * 1.5, seed))) + .12 * mn.noise(V((u * 40, v * 5, seed))))), 160, 10)

def tree(col, x, y, z, h, w, seed):
    """A far tree or poplar: a ragged mass of leaves, darker below."""
    def f(u, v):
        a, b = 2 * pi * u, pi * v; n = 1 + .55 * mn.noise(V((cos(a) * 1.6 + seed, sin(a) * 1.6, v * 5 * (1 if w > .4 else 2)))) + .4 * mn.noise(V((cos(a) * 5 + seed, sin(a) * 5, v * 16))); q = sin(b) ** .75 * h * w * .5 * n; return (x + q * cos(a), y + q * sin(a), z + h * (.06 + .94 * (1 - cos(b)) / 2) + h * .03 * n)
    grid(S, m.cloth(col), f, 16, 18); cyl(S, m.bark(), (x, y, z - .5), (x, y, z + h * .3), h * .018, n=5)

# ---------------------------------------------------------------- 1947
def dakota(M, c=(.23, .235, .17)):
    """A DC-3: nose along x, left wing along y. Stands on its tail wheel."""
    A, D, G, T = m.gloss(c, .42, .35), m.gloss(dark(c, .45), .6), m.gloss((.02, .03, .035), .12), m.gloss((.015, .015, .015), .8)
    st = [(6.55, .04, -.2, .04), (6.4, .36, -.18, .34), (5.9, .72, -.1, .7), (5.1, .98, 0, 1.02), (4.2, 1.14, .1, 1.22), (3.2, 1.2, .12, 1.3), (1, 1.22, .1, 1.3), (-3, 1.22, .1, 1.3), (-5.5, 1.1, .16, 1.16), (-8, .8, .3, .86), (-10.5, .44, .46, .52), (-12.4, .16, .56, .24), (-12.9, .03, .6, .06)]
    def hull(u, v):
        x = 6.55 - 19.45 * (u ** 1.15); i = next(i for i in range(len(st) - 1) if st[i + 1][0] <= x + 1e-6); a, b = st[i], st[i + 1]; t = smooth(0, 1, (a[0] - x) / (a[0] - b[0])) * .5 + .5 * (a[0] - x) / (a[0] - b[0]); w, z, h = (a[j] + (b[j] - a[j]) * t for j in (1, 2, 3)); q = 2 * pi * v; return (x, w * cos(q), z + h * sin(q))
    grid(S, A, hull, 70, 36, M); ball(S, A, (4.35, 0, 1.02), .8, (1.35, 1.02, .62), M, 20)
    for s in (-1, 1):
        box(S, G, (4.95, s * .36, 1.1), (.5, .56, .34), .04, (0, .62, s * .25), M); box(S, G, (4.4, s * .74, 1.1), (.62, .1, .32), .03, (s * -.5, .05, 0), M)
        for k in range(7): x = 2.6 - k * 1.02; box(S, G, (x, s * 1.185, .52), (.46, .08, .34), .035, (s * -.32, 0, 0), M)
        # Wings: a straight middle, then tapering and rising
        prof = [(1, 0), (.7, .07), (.35, .125), (.1, .09), (0, 0), (.1, -.04), (.5, -.05), (1, 0)]
        def wing(u, v):
            y = .8 + 13.7 * v; t = max(0, (y - 4.2) / 10.3); ch = 4.4 - 2.9 * t if v < .985 else .9; lead = 2.0 - 1.5 * t; i = min(6, int(u * 7)); f = u * 7 - i; p = [prof[i][j] + (prof[i + 1][j] - prof[i][j]) * f for j in (0, 1)]; return (lead - p[0] * ch, s * y, -.82 + p[1] * ch * (1 - .35 * t) + .088 * max(0, y - 4.2))
        grid(S, A, wing, 28, 26, M)
        # Engine, propeller, wheel
        y = s * 2.85; cyl(S, A, (3.35, y, -.55), (2.2, y, -.55), .7, .74, 26, M); cyl(S, A, (2.2, y, -.55), (-1.1, y, -.62), .74, .2, 26, M); torus(S, D, (3.35, y, -.55), .6, .12, (1, 0, 0), M, 26, 8); cyl(S, T, (3.3, y, -.55), (3.1, y, -.55), .55, n=20, M=M)
        for k in range(9): a = k * 2 * pi / 9; cyl(S, D, (3.36, y + .2 * cos(a), -.55 + .2 * sin(a)), (3.36, y + .5 * cos(a), -.55 + .5 * sin(a)), .075, n=8, M=M)
        ball(S, D, (3.65, y, -.55), .19, (1.5, 1, 1), M, 14)
        for k in range(3): a = k * 2 * pi / 3 + .5 + s * .4; box(S, T, (3.68, y + .95 * cos(a), -.55 + .95 * sin(a)), (.05, .2, 1.65), .02, (-a + pi / 2, 0, 0), M); box(S, m.gloss((.7, .5, .05), .5), (3.68, y + 1.72 * cos(a), -.55 + 1.72 * sin(a)), (.055, .2, .14), .01, (-a + pi / 2, 0, 0), M)
        cyl(S, T, (1.55, y - .19, -2.35), (1.55, y + .19, -2.35), .6, n=26, M=M); cyl(S, A, (1.55, y - .2, -2.35), (1.55, y + .2, -2.35), .27, n=18, M=M); [tube(S, D, [(1.55, y + q, -2.35), (1.75, y + q, -1.3), (1.6, y + q, -.7)], .06, 7, M) for q in (-.3, .3)]; tube(S, D, [(1.55, y, -2.3), (.1, y, -.9)], .045, 6, M)
        def tail(u, v): t = v; ch = 2.5 - 1.2 * t; a = 2 * pi * u; return (-10.9 - .3 * t + .5 * ch * cos(a), s * (.15 + 3.9 * v), .62 + .09 * sin(a))
        grid(S, A, tail, 14, 8, M)
    fin = [(-8.2, .85), (-9.7, 1.5), (-10.9, 3.0), (-11.6, 3.5), (-12.5, 3.55), (-13.1, 3.1), (-13.25, 1.9), (-13.0, .7), (-12.4, .4)]
    prism(S, A, fin, -.08, .08, .05, M); box(S, D, (-12.05, 0, 1.95), (.04, .18, 2.9), 0, (0, .05, 0), M)
    cyl(S, T, (-11.2, -.09, -.35), (-11.2, .09, -.35), .22, n=16, M=M)
    # The cargo door, open, and its short ladder
    box(S, m.gloss((.012, .012, .012), .9), (-5.1, 1.1, .12), (1.7, .16, 1.65), .05, M=M); box(S, D, (-6.5, 1.35, .15), (.95, .06, 1.6), .03, (0, 0, .55), M)
    [tube(S, D, [(-5.1 + q, 1.15, -.7), (-4.9 + q, 2.05, -2.0)], .035, 6, M) for q in (-.28, .28)]; [cyl(S, D, (-5.36 + .04 * k, 1.27 + .17 * k, -.87 - .25 * k), (-4.8 + .04 * k, 1.27 + .17 * k, -.87 - .25 * k), .025, n=6, M=M) for k in range(5)]
def soldier(M, seed, stride=1):
    r = random.Random(seed); kh = [(.2, .165, .085), (.235, .19, .1), (.17, .15, .085)][seed % 3]; a = .16 * (1 if seed % 2 else -1) * stride
    person('soldier', M, (.36, .21, .12), kh, dark(kh, .85), [((-.25, -.08, 1.15), (-.12, -.22, 1.32)), ((.28, a, 1.12), (.27, a - .2, .92))], hat=('turban', [(.16, .14, .07), (.2, .17, .09), (.12, .13, .08)][seed % 3]) if seed % 5 else ('topi', (.13, .12, .07)), beard=seed % 3 == 0, look=(6, 0, r.uniform(-12, 12)))
    P = m.cloth((.13, .11, .06)); box('people', P, (0, .22, 1.22), (.34, .2, .4), .05, M=M); cyl('people', P, (-.2, .24, 1.5), (.2, .24, 1.5), .085, n=10, M=M); [box('people', P, (s * .11, -.14, 1.2), (.05, .05, .5), .01, M=M) for s in (-1, 1)]; box('people', P, (0, 0, .98), (.37, .31, .07), .02, M=M)
    W = m.wood((.14, .065, .025)); tube('people', W, [(-.2, -.2, 1.2), (-.24, .08, 1.72)], .028, 6, M); tube('people', m.gloss((.03, .03, .03), .4), [(-.24, .06, 1.7), (-.27, .24, 2.05)], .014, 6, M); box('people', W, (-.17, -.26, 1.1), (.05, .1, .22), .015, (.5, 0, 0), M)
def y1947():
    sky([(0, (.93, .72, .47)), (.1, (.86, .74, .58)), (.3, (.42, .57, .66)), (.75, (.16, .33, .5))], .75, ((-.75, -.42, .4), 4.6, (1, .78, .5), .03))
    bump = lambda x, y: .06 * mn.noise(V((x * .5, y * .5, 0))) + .5 * smooth(40, 90, y) * mn.noise(V((x * .04, y * .04, 2)))
    ground(dust(), bump, 260, -16, 420)
    mountains(((250, 62, .009, .28, .25), (430, 165, .0065, .5, .1)), 57)
    hills(150, 20, (.12, .125, .07), 9); hills(118, 9, (.16, .15, .07), 30)
    r = random.Random(8); use('rest')
    for k in range(170): x, y = r.uniform(-110, 130), r.uniform(74, 116); h = r.uniform(4, 11) * (1.25 if k % 9 == 0 else .8); tree((.05, .085, .035) if r.random() < .6 else (.36, .22, .04), x, y, 0, h * 1.15, .24 if r.random() < .6 else .8, k)
    for x, y in ((38, 74), (46, 78), (31, 80)): box(S, m.plaster((.5, .42, .3)), (x, y, 1.6), (6, 5, 3.4)); prism(S, m.wood((.2, .12, .07)), [(-3.6, 3.2), (3.6, 3.2), (0, 5)], y - 2.8, y + 2.8, 0, Matrix.Translation((x, 0, 0)))
    dakota(at(-2.6, 17.5, 2.66, pi - .62) @ Matrix.Rotation(math.radians(-10.5), 4, 'Y'))
    dakota(at(-30, 98, 37, pi - .3) @ Matrix.Rotation(.08, 4, 'Y') @ Matrix.Rotation(-.12, 4, 'X'))
    # Smoke beyond the trees: the raiders are close
    K = m.cloth((.05, .047, .05))
    for k in range(150): t = (k / 149) ** .8; q = 1.6 + 6.5 * t; ball(S, K, (49 + 34 * t ** 1.5 + r.gauss(0, .55) * q, 150, 4 + 52 * t ** .85 + r.gauss(0, .5) * q), q * r.uniform(.45, .8), (1.1, .8, .85), n=16)
    ball(S, m.glow((1, .32, .05), 9), (51, 148, 5), 3.4, (1.5, 1, .8))
    kit.FINE = .5
    for k, (x, y, yaw) in enumerate(((1.9, 13.2, .2), (1.7, 11.2, .25), (1.35, 9.2, .3), (.75, 7.3, .35), (-.1, 5.5, .4), (-1.2, 3.9, .45), (3.4, 10.4, .3), (2.9, 8.2, .3), (2.2, 6.1, .35), (1.3, 4.2, .4))): soldier(at(x, y, .02, yaw - .75), k + 1)
    soldier(at(6.2, 8.4, .02, 1.2), 10, 0)
    for x, y, h in ((6.9, 10.4, .5), (7.8, 10.2, .5), (7.3, 10.3, 1.02), (8.6, 10.6, .5)): box(S, m.wood((.24, .17, .08)), (x, y, h / 2 if h < 1 else .78), (.75, .5, .5), .02)
    return {'wide': look((.8, -8.6, 2.5), (.2, 12, 4.1), 52), 'tall': look((2.4, -10.5, 2.6), (1.6, 12, 4.7), 50)}

# ---------------------------------------------------------------- 1990
def no_snow():
    """The town of the ride is under snow. This clears its roofs and ledges."""
    sr.cap = sr.icicles = lambda *a, **k: None; sr.snow = lambda *a: m.wood((.16, .1, .06))
def home(w, seed, tone, lit=False, floors=2):
    """A house of the old town: brick and timber below, closed balconies above."""
    B, W, D = sr.bricks(), m.wood(tone), m.wood(sr.DK); keep, sr.building, glass = sr.building, lambda *a, **k: None, sr.lattice
    if not lit: sr.lattice = lambda *a: glass(*a[:5], 0)
    try: sr.house(w, floors, None, 0, seed, tone=tone)
    finally: sr.building, sr.lattice = keep, glass
    z = 3.35; d = 5.2; box(S, B, (-(w / 4 + .32), d / 2, z / 2), (w / 2 - .64, d, z)); box(S, B, (w / 4 + .32, d / 2, z / 2), (w / 2 - .64, d, z)); box(S, B, (0, d / 2, 2.95), (1.4, d, .8)); box(S, D, (0, .55, 1.3), (1.4, .1, 2.6))
    for s in (-1, 1): box(S, W, (s * (w / 2 - .09), -.035, z / 2), (.18, .14, z)); box(S, W, (s * .74, -.04, 1.3), (.18, .2, 2.62), .015); sr.lattice(s * (w / 4 + .36), 1.0, .95, 1.35, -.06, 0)
    box(S, W, (0, -.04, 2.68), (1.75, .24, .2), .015); box(S, W, (0, -.05, .14), (w + .06, .2, .24), .02); box(S, m.concrete(.14), (0, -.38, .12), (1.9, .7, .24), .03)
def footprint(x, y, prints):
    q = 0
    for px, py, a in prints:
        dx, dy = x - px, y - py
        if abs(dx) < .4 and abs(dy) < .4: u, v = dx * cos(a) + dy * sin(a), -dx * sin(a) + dy * cos(a); q = max(q, math.exp(-((u / .15) ** 4 + (v / .085) ** 4)))
    return q
def y1990():
    sky([(0, (.62, .5, .56)), (.07, (.5, .47, .62)), (.25, (.2, .27, .46)), (.8, (.06, .1, .24))], 1.0, ((-.55, -.8, .4), .85, (.72, .74, 1), .15))
    prints = []; x, y, a = 0, -.95, -1.45
    for k in range(27): a += .008; x += .44 * cos(a); y += .44 * sin(a); s = 1 if k % 2 else -1; prints.append((x - s * .13 * sin(a), y + s * .13 * cos(a), a))
    top = lambda x, y: .1 + .07 * mn.noise(V((x * .5, y * .5, 1))) + .02 * mn.noise(V((x * 2, y * 2, 4))) + .25 * smooth(-.6, .1, y) * smooth(1.0, 1.7, abs(x)) - .17 * footprint(x, y, prints)
    field(snow(), lin(-3.2, 7.5, 230), lin(-12, .1, 260), top); field(snow(), lin(-60, -3.2, 60), lin(-12, 60, 60), lambda x, y: .1 + .1 * mn.noise(V((x * .4, y * .4, 1)))); field(snow(), lin(7.5, 60, 60), lin(-12, 60, 60), lambda x, y: .1 + .1 * mn.noise(V((x * .4, y * .4, 1)))); field(snow(), lin(-3.3, 7.6, 8), lin(0, 60, 20), lambda x, y: .1)
    grid(S, snow(), lambda u, v: (-500 + 1000 * u, -12 + 520 * v, 0), 8, 8); mountains(((230, 85, .009, .45, .1), (420, 175, .006, .62, .1)), 12)
    home(7.2, 2, (.3, .17, .09), floors=1)
    # The door is chained and locked; one window has been broken
    D, G, K = m.wood((.27, .15, .08)), m.gloss((.65, .45, .13), .35, 1.), m.gloss((.08, .08, .085), .4, 1.)
    for s in (-1, 1): box(S, D, (s * .325, .06, 1.33), (.63, .07, 2.52), .012); [box(S, m.wood((.18, .1, .055)), (s * .325, .015, z), (.42, .03, h), .02) for z, h in ((.62, .8), (1.55, .75), (2.2, .4))]; torus(S, K, (s * .1, -.0, 1.3), .055, .012, (0, 1, 0), n=14, k=6)
    tube(S, K, [(-.12 + .24 * k / 8, -.04, 1.25 - .1 * sin(pi * k / 8)) for k in range(9)], .016, 6); box(S, G, (0, -.075, 1.06), (.16, .06, .14), .02); torus(S, K, (0, -.075, 1.15), .05, .012, (0, 1, 0), n=14, k=6)
    X = 7.2 / 4 + .36; box(S, m.gloss((.006, .007, .01), .9), (X - .1, -.13, 1.5), (.34, .02, .5), 0, (0, .5, 0)); box(S, m.gloss((.006, .007, .01), .9), (X + .12, -.13, 1.85), (.26, .02, .3), 0, (0, -.4, 0)); r = random.Random(3)
    for k in range(9): a = r.uniform(0, 6.28); box(S, m.gloss((.5, .62, .75), .08), (X + .3 * cos(a), -.14, 1.6 + .34 * sin(a)), (.05, .008, .17), 0, (0, a, 0))
    # What would not be carried further: a suitcase, burst open, and a child's shoe
    with placed(at(2.15, -1.75, .13, -.25)):
        C, L = m.gloss((.24, .07, .045), .5), m.gloss((.09, .045, .025), .5); box(S, C, (0, 0, .13), (.82, .54, .25), .035); box(S, C, (0, .37, .4), (.82, .2, .52), .035, (-.35, 0, 0)); [box(S, L, (q, 0, .13), (.06, .56, .27), .01) for q in (-.24, .24)]; tube(S, L, [(-.1, -.28, .14), (-.08, -.36, .15), (.08, -.36, .15), (.1, -.28, .14)], .016, 6)
        for k, c in enumerate(((.5, .4, .3), (.12, .2, .34), (.55, .12, .12))): box(S, m.cloth(c), (-.2 + .22 * k, -.02 * k, .28), (.32, .4, .08), .035, (.05, .1 * (k - 1), .2 * k))
        grid(S, m.cloth((.62, .52, .36)), lambda u, v: (.25 + .3 * u, -.2 - .5 * v, .29 - .26 * smooth(.05, .5, v) + .02 * sin(u * 14)), 12, 12); sr.cap(-.4, .4, .3, .45, .6, .05, 2.)
    for M, sd, t in ((at(-10.4, 6.5, 0, .2), 4, sr.RW), (at(11.6, 13, 0, -.3), 8, sr.WD), (at(-20, 15, 0, .3), 6, sr.WD)):
        with placed(M): home(6.4, sd, t, sd == 8, 1)
    sr.use('near'); sr.chinar(-5.1, -.3, 8.6, 11); use(S)
    for x, y, h, k in ((-13, 19, 12, 1), (17, 22, 14, 2), (6.5, 27, 10, 3), (-5, 26, 13, 4), (24, 26, 15, 5), (-25, 24, 13, 6)): sr.pine(x, y, 0, h, k)
    return {'wide': look((4.3, -15.4, 4.0), (.45, -.6, 3.75), 47), 'tall': look((3.6, -15.2, 3.9), (.1, -.6, 3.3), 42)}

# ---------------------------------------------------------------- 2024
def villager(M, seed, c, over, woman, stride=.0):
    """In a pheran, the long woollen cloak; women with a scarf over the hair, men in caps."""
    r = random.Random(seed); K = kit.FINE; arm = [((-.24, -.06, 1.12), (-.13, -.21, 1.05)), ((.24, -.06, 1.12), (.13, -.21, 1.05))]
    person('voter', M, (.42, .26, .17), c, (.12, .11, .1), arm, kurta=.3, hat=None if woman else (('topi', (.1, .08, .06)) if seed % 2 else ('topi', (.5, .44, .36))), beard=not woman and seed % 3 == 0, stache=not woman, look=(8, 0, r.uniform(-22, 22)), shawl=None if woman else (over if seed % 2 else None))
    C = m.cloth(over); people.skirt(m.cloth(c), (0, 0), [(1.3, .2, .16, 0), (1.0, .25, .21, 0), (.6, .29, .26, 0), (.3, .32, .29, 0)], M, .03, 8)
    if woman:
        people.blob(C, [('b', (0, .02, 1.61), .145, (.96, 1.02, 1.12)), ('l', [(-.16, .03, 1.4), (0, .07, 1.44), (.16, .03, 1.4)], [.09, .11, .09]), ('l', [(0, .12, 1.42), (0, .17, 1.2), (0, .19, .95)], [.15, .17, .15])], .013, 3, .5, M, .02); grid('people', m.cloth((.7, .5, .18)), lambda u, v: (.17 * (2 * u - 1), .215 + .17 * (1 - (2 * u - 1) ** 2) * .6, .86 + .035 * v), 8, 1, M)
def autumn(x, y, H, seed, n=15000, wide=.62):
    """A chinar in October."""
    keep = sr.snow; sr.snow = lambda *a: m.bark(); sr.use('near'); sr.chinar(x, y, H, seed); sr.snow = keep; r = random.Random(seed); g = [m.cloth(c) for c in ((.62, .16, .02), (.75, .3, .03), (.45, .08, .02), (.8, .44, .07), (.3, .13, .03))]
    puffs = [(V((x + r.gauss(0, 1) * H * wide * .42, y + r.gauss(0, 1) * H * .22, H * r.uniform(.5, 1.12))), H * r.uniform(.1, .2)) for _ in range(46)]
    for i, G in enumerate(g):
        bm = bmesh.new()
        for _ in range(n // 5):
            c, q = r.choice(puffs); d = V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * q * r.random() ** .35; d.z *= .7; a, b = V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))); b = (b - a * b.dot(a)).normalized(); k = r.uniform(.05, .11); p = c + d; bm.faces.new([bm.verts.new(p + v * k) for v in (a, b, -a, -b)])
        add(from_bm(bm), G, S)
def y2024():
    no_snow(); sky([(0, (.95, .8, .58)), (.12, (.8, .8, .74)), (.35, (.42, .6, .72)), (.8, (.14, .32, .56))], .72, ((-.7, -.55, .52), 4.8, (1, .8, .52), .03))
    ground(dust((.4, .27, .14), (.27, .18, .09), (.24, .2, .07)), lambda x, y: .05 * mn.noise(V((x * .6, y * .6, 0))), 130, -14, 240)
    mountains(((210, 66, .009, .3, .15), (400, 165, .0065, .52, .05)), 31); hills(130, 13, (.16, .15, .06), 5); r = random.Random(4)
    for k in range(120): x, y = r.uniform(-80, 90), r.uniform(46, 100); h = r.uniform(5, 12); tree(r.choice(((.5, .27, .03), (.6, .38, .05), (.12, .15, .04), (.4, .15, .03))), x, y, 0, h * 1.15, .24 if k % 4 else .8, k)
    # The school, with a deep veranda and a tin roof
    with placed(at(4.6, 8.2, 0, -.16)):
        W, P, T = m.plaster((.62, .55, .4)), m.wood((.12, .2, .22)), m.paint((.3, .07, .045), .5, .5); box(S, W, (0, 3, 1.75), (11.5, 5, 3.5)); box(S, m.plaster((.33, .1, .07)), (0, .47, .45), (11.52, .06, .9)); box(S, m.concrete(.2), (0, -.65, .12), (12, 2.4, .26), .03)
        box(S, m.gloss((.02, .017, .015), .9), (-2.4, .46, 1.35), (1.25, .08, 2.45)); [box(S, P, (-2.4 + s * .7, .42, 1.35), (.14, .12, 2.6), .01) for s in (-1, 1)]; box(S, P, (-2.4, .42, 2.64), (1.54, .12, .14), .01); box(S, P, (-3.55, .1, 1.3), (.06, .75, 2.4), .01, (0, 0, .3))
        for x in (.3, 2.5, 4.6, -4.8): box(S, m.gloss((.03, .05, .06), .15), (x, .47, 1.95), (1.15, .06, 1.3)); [box(S, P, (x + q, .42, 1.95), (.08, .1, 1.45), .01) for q in (-.6, 0, .6)]; [box(S, P, (x, .42, 1.95 + q), (1.3, .1, .08), .01) for q in (-.7, 0, .7)]; [cyl(S, P, (x - .5 + .2 * k, .4, 1.3), (x - .5 + .2 * k, .4, 2.6), .012, n=5) for k in range(6)]
        for k in range(6): x = -5.6 + k * 2.24; box(S, P, (x, -1.65, 1.5), (.14, .14, 2.75), .01); box(S, P, (x, -1.65, 2.6), (.6, .1, .1), .01)
        for a, b, c, d in ((-2.1, 2.75, .6, 3.75), (.5, 3.6, 3.2, 5.6), (5.9, 3.6, 3.2, 5.6)):
            grid(S, T, lambda u, v: (-6.3 + 12.6 * u, a + (c - a) * v, b + (d - b) * v + .035 * sin(u * 12.6 * 2 * pi / .32)), 300, 2, thick=.02)
        prism(S, W, [(.45, 3.5), (5.55, 3.5), (3.1, 5.45)], -5.75, 5.75, 0, Matrix.Rotation(pi / 2, 4, 'Z') @ Matrix.Scale(-1, 4, (0, 1, 0)))
        box(S, m.paint((.06, .14, .2), .2), (-1.0, -2.16, 3.0), (4.6, .06, .74), .01); cu = bpy.data.curves.new('t', 'FONT'); cu.body = 'POLLING STATION'; cu.size = .52; cu.extrude = .006; cu.align_x, cu.align_y = 'CENTER', 'CENTER'; cu.offset = .008; o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); add(me, m.paint((.8, .76, .64), .1), S, Matrix.Translation((-1.0, -2.2, 3.0)) @ Matrix.Rotation(pi / 2, 4, 'X'))
        kit.FINE = .5; person('guard', at(-.9, -1.1, .25, -.2), (.4, .25, .16), (.13, .15, .08), (.13, .15, .08), [((-.27, -.06, 1.14), (-.12, -.24, 1.06)), ((.27, -.06, 1.14), (.12, -.24, 1.2))], hat=('cap', (.1, .12, .07)), look=(4, 0, 10), shoes=(.02, .02, .02)); W_ = m.gloss((.03, .03, .03), .4); tube('people', W_, [at(-.9, -1.1, .25, -.2) @ V(p) for p in ((-.25, -.27, .9), (.2, -.27, 1.35))], .028, 6)
    # Coils of wire along the wall
    K = m.gloss((.35, .35, .34), .35, 1.); tube(S, K, [(7.4 + .13 * k * .5 + 0, 4.9 - .06 * k * .16 + .1 * sin(k), .42 + 0) if False else (6.4 + k * .035, 5.0 + .4 * cos(k * .55), .42 + .4 * sin(k * .55)) for k in range(230)], .012, 5)
    autumn(-6.0, 5.2, 10.5, 5); autumn(-15, 22, 12, 8, 8000); autumn(17, 26, 13, 9, 8000)
    bm = bmesh.new()                                    # fallen leaves
    for _ in range(1500): x, y = r.gauss(-3, 5.5), r.uniform(-10, 11); k, a = r.uniform(.06, .12), r.uniform(0, 6.28); bm.faces.new([bm.verts.new((x + k * cos(a + q), y + k * sin(a + q), .07 + r.uniform(0, .05))) for q in (0, pi / 2, pi, 3 * pi / 2)])
    add(from_bm(bm), m.cloth((.6, .22, .03)), S); kit.FINE = .55
    line = [((.12, .22, .26), (.5, .06, .06), 1), ((.2, .13, .08), (.42, .36, .27), 0), ((.3, .05, .08), (.62, .55, .42), 1), ((.17, .19, .12), (.3, .1, .06), 0), ((.1, .13, .25), (.62, .32, .06), 1), ((.27, .2, .12), (.2, .2, .22), 0), ((.34, .12, .05), (.1, .3, .3), 1), ((.13, .12, .13), (.45, .4, .3), 0), ((.08, .2, .15), (.6, .1, .2), 1), ((.24, .17, .1), (.4, .3, .2), 0)]
    for k, (c, o, w) in enumerate(line): t = k / 9; villager(at(-1.5 + 3.35 * t ** 1.1 - .5 * sin(pi * t), -3.3 + 8.9 * t, .03, pi - .32 + .25 * t + r.uniform(-.2, .2)), k + 1, c, o, w)
    villager(at(-3.1, -1.2, .03, pi + .9), 14, (.4, .27, .1), (.16, .2, .32), 1); villager(at(-3.9, -.7, .03, -.9), 15, (.16, .17, .2), (.4, .35, .28), 0)
    return {'wide': look((-1.1, -9.6, 2.15), (.6, 5, 2.95), 54), 'tall': look((-1.2, -10.8, 2.2), (-.2, 5, 3.2), 50)}

# ---------------------------------------------------------------- the lake, for the foot of the page
def lake():
    no_snow(); sky([(0, (.97, .84, .64)), (.1, (.8, .82, .76)), (.3, (.42, .62, .72)), (.9, (.2, .4, .58))], .8, ((-.85, -.3, .42), 4.4, (1, .8, .54), .03)); L = sr.LAKE
    grid(S, sr.water(), lambda u, v: (-260 + 520 * u, -20 + 330 * v, L), 4, 4); mountains(((300, 105, .0085, .34, .1), (480, 205, .006, .55, .05)), 77); hills(205, 24, (.13, .14, .07), 12); r = random.Random(6)
    for k in range(330): x, y = r.uniform(-240, 240), r.uniform(150, 190); h = r.uniform(7, 19); tree(r.choice(((.55, .3, .04), (.62, .4, .07), (.1, .15, .05), (.45, .14, .03), (.16, .19, .06))), x, y, L, h * (1.25 if k % 3 else .85), .22 if k % 3 else .85, k)
    sr.use('near'); sr.houseboat(-26, 42, 1.35, 0, 1); sr.houseboat(27, 52, 1.8, 1, 2); sr.houseboat(58, 82, 1.7, 2, 3); sr.houseboat(-68, 86, 1.45, 1, 4); use(S)
    boats.shikara(at(-7.5, 14.5, L, 1.25), (.6, .06, .05)); boats.shikara(at(9.5, 24, L, 1.95), (.1, .24, .45), (.62, .34, .05)); boats.shikara(at(-33, 27, L, 1.75), (.62, .32, .05))
    P, Q = m.gloss((.1, .2, .06), .45), m.gloss((.16, .27, .09), .45); F = [m.cloth(c) for c in ((.78, .22, .32), (.85, .4, .46), (.8, .3, .5))]
    for cx, cy, n in ((-9, 2.6, 26), (3, 1.6, 18), (12.5, 3.6, 30), (-17.5, 6.5, 26), (22, 9, 24)):
        for k in range(n):
            x, y, q = cx + r.gauss(0, 2.1), cy + r.gauss(0, .9), r.uniform(.22, .46); a0 = r.uniform(0, 6.28); grid(S, P if k % 2 else Q, lambda u, v: (x + q * v * cos(a0 + 5.9 * u), y + q * v * sin(a0 + 5.9 * u), L + .05 + .05 * v * v), 18, 3)
            if k % 4 == 0:
                G = F[k % 3]
                for ring, (tilt, l, c) in enumerate(((1.05, .34, 8), (.6, .32, 7), (.25, .27, 5))):
                    for j in range(c): b = 2 * pi * (j + ring * .5) / c; grid(S, G, lambda u, v: (lambda s_, z_, w_: (x + s_ * cos(b) - w_ * sin(b), y + s_ * sin(b) + w_ * cos(b), L + .1 + z_))(l * v * sin(tilt) + .02, l * v * cos(tilt) + .05 * sin(pi * v), (u - .5) * .2 * sin(pi * min(1, v * .93 + .05))), 4, 6)
    return {'foot': look((0, -7.5, 2.2), (0, 40, 4.6), 62)}

def run(scenes):
    a = sys.argv[sys.argv.index('--') + 1:]; name, out = a[:2]; n = int(a[2]) if len(a) > 2 else 48; k = float(a[3]) if len(a) > 3 else 1.; t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True); m._cache.clear(); group.clear(); people.RIG.clear(); R.seed(7); sc = bpy.context.scene
    cams = scenes[name](); finish(); street.cycles(n); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .5
    v = sc.view_layers[0]; v.use_pass_z = v.use_pass_normal = True; im = sc.render.image_settings; haze = [o for o in sc.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0].name.startswith('smoke')]; print('built', round(time.time() - t0), flush=True)
    for shape, cam in cams.items():
        sc.camera = cam; w, h = SIZES[shape]; sc.render.resolution_x, sc.render.resolution_y = int(w * k), int(h * k); sc.render.film_transparent = False
        im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; sc.render.filepath = f'{out}/{name}-{shape}.exr'
        for o in haze: o.hide_render = True          # smoke would leave specks in the depth and normals, and so in the painter's pencil lines
        bpy.ops.render.render(write_still=True)
        for o in haze: o.hide_render = False
        im.media_type = 'IMAGE'; im.file_format = 'PNG'; im.color_depth = '8'; haze and bpy.ops.render.render(); bpy.data.images['Render Result'].save_render(f'{out}/{name}-{shape}.png'); print(shape, round(time.time() - t0), flush=True)
if __name__ == '__main__': run({'1947': y1947, '1990': y1990, '2024': y2024, 'lake': lake})
