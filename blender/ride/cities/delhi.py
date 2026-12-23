"""Delhi at a smoggy sunrise: an old bazaar lane that opens on India Gate, over the mouth of an underpass. The auto halts at y 0."""
from kit import *; import kit
def use(set_): global S; S = set_; kit.use(set_)
START, END = -67, 50           # the tunnel ends and begins here
SHEET = ('delhi', 3692)
RAMP = (15, 55, 4.7)           # where the road starts and stops falling, and how far
def fall(y): t = min(1, max(0, (y - RAMP[0]) / (RAMP[1] - RAMP[0]))); return -RAMP[2] * t * t * (3 - 2 * t)
EXPOSURE, LOOK = 1.45, 'AgX - Punchy'
SKY = ((.60, .56, .55), .75)
SUN = (V((-.19, 1, .25)), 7.5, (1, .56, .27), .04)      # towards it, power, colour, size

# width, floors, wall, trim, shutters, shop, sign, upper floors, hanging sign, awning
OCH, PNK, TEAL, CRM, BRK, BLU, GRN = (.52, .33, .13), (.5, .25, .2), (.2, .36, .34), (.55, .47, .34), (.38, .16, .1), (.24, .34, .46), (.3, .38, .22)
W1, W2 = (.55, .5, .4), (.36, .3, .24)
G, B_, R_ = (.05, .2, .12), (.06, .18, .3), (.28, .07, .04)
LEFT_SIDE = [
    (5.4, 3, PNK, W1, G, 'shut', 0, 'bw', None, None), (5.2, 2, BLU, W1, R_, 'kirana', 3, 'wb', 3, ((.5, .1, .05), (.62, .55, .4))), (5.4, 3, GRN, W2, B_, 'shut', 9, 'jw', None, None),
    (5.2, 2, CRM, W2, G, 'shut', 7, 'wg', None, None), (4.4, 3, BRK, W1, B_, 'paper', 9, 'bw', None, (R_, (.6, .55, .42))), (5.6, 2, TEAL, W1, R_, 'shut', 4, 'w', 1, None), (4.6, 3, OCH, W2, G, 'kirana', 0, 'jw', None, None),
    (5.0, 2, PNK, W1, B_, 'shut', 5, 'bg', None, None), (5.4, 3, CRM, W2, G, 'saree', 2, 'wb', None, ((.5, .06, .12), (.62, .5, .2))), (4.6, 2, GRN, W1, R_, 'lights', 5, 'jw', 0, None), (5.6, 3, OCH, W1, B_, 'spice', 3, 'bw', None, ((.08, .22, .14), (.6, .56, .45))),
    (4.8, 3, BLU, W1, G, 'jewel', 8, 'jb', None, None), (5.4, 2, PNK, W1, G, 'paper', 9, 'bw', 2, ((.06, .18, .32), (.62, .58, .5))), (5.2, 3, CRM, W2, B_, 'saree', 2, 'jw', None, None), (5.4, 2, OCH, W1, G, 'kirana', 0, 'bw', 3, ((.5, .1, .05), (.62, .55, .4))),
    (5.4, 3, TEAL, W1, R_, 'kites', 6, 'bj', None, None), (5.0, 3, BRK, W1, G, 'spice', 3, 'jb', 0, None)]
RIGHT_SIDE = [
    (5.2, 2, TEAL, W1, G, 'shut', 7, 'bw', None, None), (5.4, 3, CRM, W2, R_, 'saree', 2, 'wb', None, ((.06, .18, .32), (.62, .58, .5))), (5.2, 2, BRK, W1, B_, 'shut', 4, 'jb', 1, None),
    (4.8, 3, OCH, W1, B_, 'shut', 5, 'wb', None, None), (5.4, 2, BLU, W1, R_, 'kirana', 3, 'wg', None, ((.08, .2, .34), (.6, .56, .45))), (4.6, 3, PNK, W2, G, 'shut', 9, 'jw', None, None), (5.4, 2, CRM, W1, B_, 'paper', 9, 'bw', 4, None),
    (5.0, 3, GRN, W1, G, 'shut', 7, 'wg', None, None), (5.2, 2, BRK, W1, B_, 'saree', 2, 'b', None, ((.4, .05, .25), (.65, .5, .2))), (5.0, 3, CRM, W2, R_, 'glasses', 4, 'jw', None, None), (4.8, 2, TEAL, W1, G, 'spice', 3, 'bg', 1, None),
    (5.4, 3, OCH, W1, B_, 'lights', 5, 'wj', None, None), (5.0, 2, PNK, W1, G, 'kirana', 0, 'b', None, ((.5, .3, .05), (.6, .56, .45))), (5.2, 3, BLU, W1, R_, 'jewel', 8, 'jw', 0, None), (5.4, 2, CRM, W2, G, 'glasses', 4, 'bw', None, None),
    (5.4, 3, BRK, W1, B_, 'sweet', 1, 'jb', 3, ((.5, .06, .04), (.7, .55, .2))), (5.0, 3, OCH, W1, G, 'kites', 6, 'bw', None, None)]
FRONT = 6.15; TOP = 20.5

def road():
    use('rest'); ys = [START - 2 + k * 4 for k in range(36)]
    for a, b in zip(ys, ys[1:]):
        if a >= 62: break
        grid(S, tar(), lambda u, v: (-3.64 + 7.28 * u, a + (b - a) * v, fall(a + (b - a) * v) + .02 * (1 - (2 * u - 1) ** 2)), 4, 2)
        if (a - START) % 8 == 2: grid(S, m.paint((.62, .6, .54), .62, .8), lambda u, v: (-.07 + .14 * u, a + 2.6 * v, fall(a + 2.6 * v) + .026), 1, 2)
        for s in (-1, 1): grid(S, m.paint((.62, .6, .54), .75, .8), lambda u, v: (s * 3.2 - .05 + .1 * u, a + (b - a) * v, fall(a + (b - a) * v) + .016), 1, 2)
    for k in range(8): box(S, m.paint((.66, .64, .58), .5, .8), (-3.0 + k * .86, 8.2, .024), (.46, 2.6, .006))    # a crossing just ahead of the halt
    for s in (-1, 1):
        for a, b in zip(ys, ys[1:]):
            if a < 13: grid(S, tiles((.36, .3, .25), (.27, .23, .2), 2.6, .85), lambda u, v: (s * (3.75 + 2.6 * u), a + (min(b, 15) - a) * v, .15), 2, 2)
        for k in range(int((15 - START) / 1.0)): box(S, m.paint((.6, .57, .5) if k % 2 else (.05, .05, .045), .7, .85), (s * 3.66, START + .5 + k, .08), (.2, .97, .17), .025)
def buildings():
    use('near')
    for side, L in ((-1, LEFT_SIDE), (1, RIGHT_SIDE)):
        y = TOP
        for i, (w, fl, wall, trim, sh, shop, sign, up, tall_, aw) in reversed(list(enumerate(L))):
            y -= w / 2
            with placed(at(side * FRONT, y, 0, LEFT if side < 0 else RIGHT)): building(w - .06, fl, wall, trim, sh, shop, sign, i * 3 + (side > 0) * 50 + 1, up, tall_ if tall_ is not None else None, (0, 1.6, 0, .9), aw)
            y -= w / 2
        # The last house shows its side to the lawns
        q = at(side * FRONT, TOP, 0, 0); P = m.plaster(L[-1][2]); h = 3.35 + 3.05 * L[-1][1]
        with placed(Matrix.Translation((side * (FRONT + 2.6), TOP + .02, 0)) @ Matrix.Rotation(pi, 4, 'Z')): [shuttered(x, z, .9, 1.6, L[-1][4], 0, .4, 0) for x in (-1.2, 1.2) for z in (4.3, 7.3)]; pic(sheet(), (0, -.03, 1.9), 1.5, 2.06, poster(2 if side < 0 else 3))
def overhead():
    use('near')
    ps = [-66, -52, -36, -20, -4, 12]
    for i, y in enumerate(ps): s = 1 if i % 2 else -1; pole(s * 5.55, y, 7.6)
    for i, (a, b) in enumerate(zip(ps, ps[1:])):
        s = 1 if i % 2 else -1; wires((s * 5.5, a, 6.3), (-s * 5.5, b, 6.3), 7, .7, i); wires((s * 5.5, a, 6.6), (s * 5.9, b, 6.9), 6, .6, i + 20)
        for k in range(3): wires((-s * 5.5, b, 5.9), (R.uniform(-1, 1) * 6, b - R.uniform(3, 12), R.uniform(4.2, 5)), 1, .5, i * 5 + k + 40)
    for k, y in enumerate((-58, -44, -30, -17, -6.5, 4.5, 14)): bulbs((-6, y, 5.6), (6, y + R.uniform(-2, 2), 5.6), .75, 17, WARM if k % 2 else (1, .45, .16))
    for y in (-37, -11.5, 9.6): garland((-6, y, 4.95), (6, y, 4.95), .55, 80, r=.05)
def india_gate(y=99):
    """After the memorial by Lutyens: one great arch, stepped shoulders, a shallow bowl on top."""
    use('rest'); A, D = stone((.62, .43, .25), (.55, .37, .21), .7), stone((.42, .17, .1), (.36, .15, .09), .8); H, W, DP = 23.2, 22.6, 9.; ow, oh = 7.9, 18.2; r = ow / 2
    with placed(at(0, y, .5)):
        # Two piers and the arched way
        for s in (-1, 1): box(S, A, (s * (ow / 2 + (W - ow) / 4), 0, H / 2), ((W - ow) / 2, DP, H), .05)
        pts = [(-r, oh - r)] + [(-r * cos(pi * k / 20), oh - r + r * sin(pi * k / 20)) for k in range(1, 20)] + [(r, oh - r), (r, H), (-r, H)]; prism(S, A, pts, -DP / 2, DP / 2)
        for f in (-1, 1):   # the arch's own mouldings, on both faces
            Y = f * (DP / 2 + .12)
            for t, q in ((.45, r + .3), (.28, r + .95)):
                for k in range(20): a, b = pi * k / 20, pi * (k + 1) / 20; p0, p1 = V((q * cos(a), Y, oh - r + q * sin(a))), V((q * cos(b), Y, oh - r + q * sin(b))); box(S, A, tuple((p0 + p1) / 2), ((p1 - p0).length + .04, .3, t), 0, (0, -math.atan2((p1 - p0).z, (p1 - p0).x), 0))
            box(S, A, (0, f * (DP / 2 + .3), oh + .6), (1.1, .7, 1.7), .08)
            for s in (-1, 1):
                X = s * (ow / 2 + (W - ow) / 4); box(S, A, (X, Y, 8.4), (4.9, .22, 8.6), .03); box(S, A, (X, f * (DP / 2 + .2), 8.4), (4.2, .2, 7.9), .03); box(S, A, (X, f * (DP / 2 + .3), 16.4), (4.4, .3, 1.9), .06)
                for k in range(5): box(S, A, (X, f * (DP / 2 + .32), 4.9 + k * 1.75), (3.7, .08, .07), 0)
        for s in (-1, 1):   # small arches through the sides
            box(S, D, (s * (W / 2 + .03), 0, 4.8), (.08, 3.6, 9.2)); box(S, A, (s * (r + .1), 0, oh - r - .1), (.5, DP + .5, .5), .06); box(S, D, (s * (ow / 2 + (W - ow) / 4), 0, .9), ((W - ow) / 2 + .7, DP + .7, 1.8), .08)
        z = H
        for w, d, h, st in ((W + .5, DP + .5, .45, A), (W + 1.7, DP + 1.6, .55, A), (W + .7, DP + .7, .4, A), (W - .6, DP - .4, 3.4, A), (W + .4, DP + .5, .5, A), (W - 5, DP - 1.4, 1.5, A), (W - 8.6, DP - 2.6, 1.5, A), (W - 12, DP - 3.6, 1.1, A)): box(S, st, (0, 0, z + h / 2), (w, d, h), .06); z += h
        for k in range(27): box(S, A, (-(W + .7) / 2 + (W + .7) * (k + .5) / 27, -(DP + 1.0) / 2, H + .33), (.36, .5, .3), 0)     # dentils
        cyl(S, A, (0, 0, z), (0, 0, z + .7), 2.3, 2.6, 28); cyl(S, A, (0, 0, z + .7), (0, 0, z + 1.5), 1.6, 3.1, 28)
        T = bpy.data.curves.new('t', 'FONT'); T.body = 'INDIA'; T.size = 2.5; T.extrude = .06; T.align_x = 'CENTER'; T.space_character = 1.25; o = bpy.data.objects.new('t', T); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear()
        add(me, m.gloss((.16, .08, .045), .8), S, Matrix.Translation((0, -(DP - .4) / 2 - .05, H + 2.25)) @ Matrix.Rotation(pi / 2, 4, 'X'))
        for s in (-1, 1): [box(S, A, (s * 8.4, -(DP - .4) / 2 - .03, H + 2.1 + k * .75), (3.2, .1, .16), 0) for k in range(3)]
def lawns():
    use('rest'); a, b, _ = RAMP; X = 4.05
    for s in (-1, 1):
        # Side roads over the underpass and the lawns behind them
        for k in range(8):
            y = 15 + k * 6; grid(S, tiles((.36, .3, .25), (.27, .23, .2), 2.6, .85), lambda u, v: (s * (X + .3 + 2.0 * u), y + 6 * v, .15), 1, 2)
        grid(S, grass(), lambda u, v: (s * (X + 2.3 + 60 * u ** 2), TOP + 90 * v, .12 + .5 * u ** 2), 8, 12)
        box(S, m.gloss((.035, .075, .02), .95), (s * (X + 2.9), TOP + 25, .5), (.8, 44, .75), .08)    # clipped hedge
        for k in range(10):   # wall of the ramp, with panels, a coping and a rail
            y0 = a - 1 + k * 4.2; y1 = y0 + 4.16; f0, f1 = fall(y0), fall(y1); prism(S, tiles((.5, .3, .18), (.44, .26, .15), 1.4) if k % 2 else m.concrete(.34), [(y0, f0 - .3), (y1, f1 - .3), (y1, .75), (y0, .75)], 0, .3, 0, Matrix.Translation((s * X if s > 0 else -X - .3, 0, 0)) @ Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))))
            box(S, m.concrete(.42), (s * (X + .15), (y0 + y1) / 2, .8), (.46, 4.2, .12), .02); [cyl(S, IRON(), (s * (X + .15), y0 + q, .85), (s * (X + .15), y0 + q, 1.5), .025, n=6) for q in (.2, 2.3)]; [box(S, IRON(), (s * (X + .15), (y0 + y1) / 2, z), (.05, 4.2, .05)) for z in (1.2, 1.5)]
    # The mouth: a striped beam over it, a sign on top
    y = END + 4.5; C = m.concrete(.36); box(S, C, (0, y + 2.5, .35), (2 * X + 1.4, 5.5, 1.3), .05); box(S, m.concrete(.3), (0, y + 24, .0), (2 * X + 1.4, 40, .5))
    for k in range(17): box(S, m.paint((.75, .52, .03) if k % 2 else (.03, .03, .03), .7, .7), (-X + .24 + k * .5, y - .28, .0), (.5, .06, .5), 0, (0, .5, 0))
    for s in (-1, 1): box(S, IRON(), (s * 2.2, y + .3, 1.6), (.14, .14, 1.4)); street.area((s * 2.6, y + 3, -.5), (.5, 3), 260, (1, .72, .4), (0, 0, 0))
    box(S, IRON(), (0, y + .12, 1.98), (5.5, .1, 1.66)); pic(sheet(.18, .2), (0, y + .05, 1.98), 5.4, 5.4 * 300 / 1024, (0, 3136, 1024, 300))
    for s in (-1, 1): box(S, C, (s * (X + .3), y + 1.0, -2.6), (.8, 2.4, 5.6))
    for x, y_, r_ in ((-7.6, 27, 1), (7.6, 27, -1), (-7.6, 47, 1), (7.6, 47, -1), (-7.6, 70, 1), (7.6, 70, -1)): street_lamp(x, y_, r_ * 1.7, 7.6, (1, .8, .5))
    grid(S, stone((.4, .3, .22), (.34, .25, .19), 1.2), lambda u, v: (-24 + 48 * u, 78 + 40 * v, .3), 6, 6); box(S, stone((.5, .36, .23), (.46, .32, .2), .4), (0, 99, .3), (31, 18, .5), .05); box(S, stone((.5, .36, .23), (.46, .32, .2), .4), (0, 99, .12), (34, 21, .5), .05)
TREES = [(-9.8, 29, 4.6, 6000, 3, 1.55), (10.2, 32, 4.6, 6000, 11, 1.6), (-11.5, 44, 4.8, 5000, 5, 1.8), (12, 48, 4.8, 5000, 23, 1.8), (-15, 60, 5, 4200, 31, 2.1), (15.5, 63, 5, 4200, 8, 2.1), (-21, 38, 5, 3400, 14, 2.1), (21, 41, 5, 3400, 19, 2.1), (-22, 80, 5, 3000, 41, 2.6), (22.5, 82, 5, 3000, 43, 2.6), (-33, 98, 5, 2600, 51, 3), (33, 100, 5, 2600, 53, 3), (-24, 118, 5, 2400, 57, 3.2), (23, 120, 5, 2400, 59, 3.2), (-46, 84, 5, 2200, 61, 3), (47, 86, 5, 2200, 67, 3)]
def things():
    use('near'); W = m.wood((.2, .11, .05))
    # The chaat cart, by the halt on the left
    with placed(at(-4.95, 11.2, .15, LEFT)):
        T = weave((.6, .05, .04), (.66, .6, .48), 16.); St = m.gloss((.55, .55, .53), .22, .9)
        box(S, m.gloss((.5, .06, .04), .35), (0, 0, .62), (1.9, .85, .55), .02); box(S, m.gloss((.75, .5, .06), .4), (0, -.435, .62), (1.7, .01, .4)); pic(sheet(0, .2), (0, -.443, .62), 1.66, .337, row(0)); box(S, St, (0, 0, .92), (2.0, .95, .05), .01)
        for sx in (-.6, .6):
            for sy in (-.48, .48): torus(S, m.gloss((.02, .02, .02), .7), (sx, sy, .3), .27, .025, n=24, k=6); [cyl(S, IRON(), (sx, sy, .3), (sx + .26 * cos(q), sy, .3 + .26 * sin(q)), .008, n=4) for q in (0, 1.05, 2.1, 3.14, 4.2, 5.2)]
        for sx in (-.92, .92): [cyl(S, W, (sx, sy, .9), (sx, sy, 2.3), .022, n=6) for sy in (-.42, .42)]
        grid(S, T, lambda u, v: (-1.12 + 2.24 * u, -.72 + 1.3 * v, 2.3 + .28 * sin(pi * v) - .03 * sin(pi * u)), 20, 10, thick=.015); grid(S, T, lambda u, v: (-1.12 + 2.24 * u, -.73, 2.3 - .17 * v * (1 + .35 * abs(sin(u * 22)))), 60, 2, thick=.01)
        for k in range(60): a = k * 2.4; b = .055 * math.sqrt(k); ball(S, m.gloss((.72, .45, .12), .6), (-.55 + b * cos(a), .02 + b * sin(a) * .8, .99 + max(0, .3 - b) * .9), .045, (1, 1, .85), n=8)       # golgappe
        for k, c in enumerate([(.05, .2, .03), (.4, .06, .02), (.65, .62, .52)]): cyl(S, St, (.05 + k * .3, .1, .94), (.05 + k * .3, .1, 1.18), .125, .14, 16); cyl(S, m.gloss(c, .15), (.05 + k * .3, .1, 1.15), (.05 + k * .3, .1, 1.165), .13, n=16)
        for k in range(7): heap((.05 + k * .13, -.26, .97), .06, BRIGHT[k % 8]);
        ball(S, m.glow((1, .72, .4), 20), (0, -.1, 2.12), .045); tube(S, IRON(), [(0, -.1, 2.15), (0, -.1, 2.5)], .006, 4); street.point((0, -.1, 2.02), 55, (1, .68, .36), .05)
    with placed(at(-4.4, -19, .16, -pi / 2)): street.bicycle((0, 0, 0), 0, .1)
    with placed(at(4.5, -34, .16, pi / 2)): street.bicycle((0, 0, 0), 0, .1)
    with placed(at(4.75, -12, .0, -pi / 2)): street.rickshaw((0, 0, 0), 0)
    adopt('props'); milestone(-4.25, 5.6, .25)
    # Tables and stools of the tea corner, sacks and crates
    for p in ((5.1, 6.2, .15), (4.7, 7.3, .15), (-4.6, 14.6, .15), (-5.2, 15.4, .15)): stool(p)
    chair(at(4.75, 13.4, .15, RIGHT + .25)); [chair(at(5.0, y, .15, RIGHT), (.06, .2, .4)) for y in (15.1,)]
    for k, y in enumerate((-40, -26.4, -8, 1.6)):
        s = 1 if k % 2 else -1
        for j in range(3): sack((s * (5.45 - .1 * j), y + j * .55, .15), .27)
        for j in range(4): box(S, m.gloss(BRIGHT[(k + j) % 4], .5), (s * 5.5, y - .7, .3 + j * .3), (.42, .6, .27), .01)
    for k in range(5): cyl(S, m.gloss((.36, .13, .06), .8), (5.6 - .02 * k, -1.8 + k * .42, .15), (5.6 - .02 * k, -1.8 + k * .42, .52), .1, .17, 14)
def milestone(x, y, yaw):
    with placed(at(x, y, .15, yaw)):
        W, Y = m.paint((.66, .64, .58), .5, .7), m.paint((.75, .48, .03), .4, .6); arched(W, 0, 0, .74, 1.12, .1, .5, .24, 16); arched(Y, 0, .74, .742, .381, .102, .5, .244, 16); box(S, m.concrete(.3), (0, 0, .03), (.95, .42, .1), .02); pic(sheet(0, .3), (0, -.144, .42), .62, .62, (0, 3436, 256, 256))
def folk():
    M = lambda x, y, yaw, z=.15: at(x, y, z, yaw)
    person('vendor', M(-5.7, 11.0, LEFT), (.3, .155, .085), (.6, .32, .06), (.12, .12, .15), [((-.27, -.1, 1.14), (-.2, -.36, 1.14)), ((.27, -.08, 1.14), (.18, -.36, 1.1))], hat=('topi', (.66, .65, .6)), vest=(.35, .05, .04))
    woman_ = people.woman; people.S = 'people'; woman_(M(-4.02, 10.5, RIGHT), (.55, .05, .12), (.7, .45, .08), (.06, .22, .14), (.33, .18, .1), True, False, True)
    person('talker', M(-4.0, 11.9, RIGHT - .3), (.36, .2, .115), (.09, .2, .4), (.16, .15, .14), [((-.27, -.1, 1.14), (-.14, -.36, 1.2)), ((.27, .0, 1.12), (.27, -.1, .88))], hat=('cap', (.35, .05, .04)), shawl=(.4, .06, .05))
    # The man with the newspaper, right of the halt
    N0 = M(4.75, 13.4, RIGHT + .25); person('reader', N0, (.35, .19, .11), (.62, .6, .54), (.56, .54, .48), [((-.3, -.12, 1.12), (-.23, -.36, 1.13)), ((.3, -.12, 1.12), (.23, -.36, 1.13))], seat=.46, glasses=True, hair=(.38, .37, .35), vest=(.2, .15, .09), look=(14, 0, 0))
    def paper():
        T = N0 @ Matrix.Translation((0, 0, -.4))
        for s in (-1, 1): grid('people', m.gloss((.66, .64, .56), .9), lambda u, v: (s * .36 * u, -.46 + .1 * u ** 1.5, .98 + .48 * v), 6, 6, T, thick=.004); [box('people', m.gloss((.12, .12, .12), .9), (s * .19, -.462 + .1 * (.52) ** 1.5 - .006, 1.02 + .045 * k), (.27, .003, .014 if k != 8 else .04), 0, (0, 0, s * .2), T) for k in range(9)]
    n = people.count(); paper(); held_tag(n)
    person('sitter', M(5.1, 6.2, RIGHT + .5), (.27, .14, .08), (.3, .36, .2), (.14, .13, .13), [((-.28, -.12, 1.12), (-.16, -.34, 1.2)), ((.28, -.1, 1.1), (.18, -.33, .98))], seat=.48, hat=('monkey', (.2, .08, .06)), shawl=(.32, .27, .2))
    person('talker', M(4.45, 7.7, RIGHT + 2.6), (.32, .17, .1), (.55, .5, .4), (.5, .46, .38), [((-.27, -.1, 1.14), (-.16, -.36, 1.18)), ((.28, -.06, 1.14), (.3, -.3, 1.06))], kurta=.55, hat=('turban', (.62, .2, .03)), beard=True, vest=(.1, .12, .16))
    # Along the lane
    person('sitter', M(-5.6, -4.8, LEFT), (.34, .18, .1), (.6, .58, .5), (.5, .48, .42), seat=.5, hat=('cap', (.5, .48, .42)), beard=True, hair=(.4, .39, .37)); use('near'); box(S, m.wood((.3, .18, .09)), (-5.6, -4.8, .4), (.5, .9, .08), .01); [box(S, m.wood((.3, .18, .09)), (-5.6, -4.8 + q, .27), (.4, .07, .24)) for q in (-.35, .35)]
    person('porter', M(4.55, -22.5, RIGHT + 1.2), (.24, .125, .07), (.5, .06, .04), (.45, .42, .36), [((-.3, -.04, 1.5), (-.16, -.03, 1.78)), ((.27, .02, 1.12), (.25, -.1, .88))], wrap=(.5, .48, .4))
    n = people.count(); [box('people', m.wood((.5, .34, .18)), (0, .0, 1.83 + .3 * k), (.62, .46, .28), .01, (0, 0, .06 * k), M(4.55, -22.5, RIGHT + 1.2)) for k in range(2)]; mark_head(n)
    people.S = 'people'; woman_(M(-4.5, -29, LEFT + pi), (.05, .25, .3), (.7, .3, .05), (.45, .08, .1), (.34, .19, .11), False, True)
def crowd():
    M = lambda x, y, yaw, z=.15: at(x, y, z, yaw); step = [((-.27, .06, 1.12), (-.24, -.12, .92)), ((.27, -.04, 1.12), (.24, -.2, .98))]
    person('idler', M(-4.7, -13.5, .4), (.33, .18, .1), (.12, .25, .3), (.13, .12, .12), step, hat=('monkey', (.12, .14, .2)), shawl=(.42, .36, .26))
    person('talker', M(4.5, -6.2, RIGHT - .5), (.3, .16, .09), (.45, .1, .06), (.16, .16, .2), [((-.27, -.1, 1.14), (-.14, -.36, 1.2)), ((.27, 0, 1.12), (.27, -.1, .88))], vest=(.12, .14, .1)); person('idler', M(4.7, -7.4, RIGHT + 2.3), (.36, .2, .12), (.6, .57, .48), (.55, .52, .45), kurta=.5, hat=('cap', (.6, .58, .52)), beard=True, hair=(.3, .29, .28))
    person('idler', M(4.4, -43, pi - .3), (.28, .15, .085), (.2, .3, .16), (.2, .17, .13), step, hat=('monkey', (.4, .06, .05))); person('vendor', M(-5.7, -36.5, LEFT), (.3, .16, .09), (.55, .5, .42), (.3, .28, .25), [((-.27, -.1, 1.14), (-.2, -.36, 1.14)), ((.27, -.08, 1.14), (.18, -.36, 1.1))], vest=(.3, .06, .05), hat=('turban', (.6, .08, .05)))
    people.S = 'people'; people.woman(M(4.4, -14.8, RIGHT + pi + .3), (.6, .3, .03), (.5, .05, .05), (.4, .05, .15), (.32, .18, .1), False, True)
def held_tag(n): people.mark(n, 'held')
def mark_head(n): people.mark(n, 'head')
def build():
    kit.SHEET = SHEET; road(); buildings(); overhead(); india_gate(); lawns(); things()
    for k, (x, y, h, n, seed, big) in enumerate(TREES):
        with placed(at(x, y, .1) @ Matrix.Scale(big, 4)): street.tree(k, 0, 0, h, int(n * .62), seed)
    kit.FINE = .48; folk(); kit.FINE = .24; crowd()
