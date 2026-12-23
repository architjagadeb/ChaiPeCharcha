"""The auto from its back seat: cab, handlebar, driver and the lemon-and-chilli charm. Eye at about (.29, 0, 1.62), looking along +y.
Parts hang together in one picture, and are baked three times: day, golden and night.
Run: blender -b --factory-startup -P auto.py -- out.png [golden]     (just look)
     blender -b --factory-startup -P models.py -- auto               (bake and write)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import kit
def use(set_): global S; S = set_; kit.use(set_)
PIVOT = dict(cab=(0, 0, 0), bars=(-.2, 1.62, 1.12), driver=(0, 0, 0), charm=(.53, 1.66, 2.2))
LIGHTS = dict(day=((.62, .74, .95), 1.0, (-.5, .6, .75), 3.2, (1, .93, .82)), golden=((.62, .52, .46), .62, (-.25, 1, .34), 5.5, (1, .6, .3)), night=((.10, .13, .26), .5, (.5, .8, .6), .35, (.6, .7, 1)))
RED, GRN, YEL, GOLD, BLK = (.42, .015, .03), (.015, .15, .055), (.66, .38, .02), (.72, .45, .08), (.018, .018, .02)
def lift(z): return .26 * people.smooth(1.3, 1.95, z)      # taller than a real one, so the landmarks fit under the hood

def cab():
    use('cab'); G, K, C = m.paint(GRN, .28, .32), m.gloss(BLK, .5), m.gloss((.6, .6, .6), .22, .9); R_, Au, Y = m.cloth(RED), m.gloss(GOLD, .3, .85), m.cloth(YEL); Rex = m.gloss((.10, .012, .016), .42); wood = m.gloss((.10, .04, .015), .28)
    box(S, tiles((.05, .05, .05), (.035, .035, .035), 9, .8), (0, .7, .3), (1.36, 3.2, .06), .02)
    # The front: a painted cowl seen from inside, ribs, a padded dash with a wooden shelf and brass edging
    grid(S, G, lambda u, v: (.68 * math.copysign(abs(cos(pi * u)) ** .6, cos(pi * u)), 1.92 + .3 * sin(pi * u) ** .7 * (1 - .25 * v), .3 + .78 * v), 48, 10, thick=.02)
    for s in (-.42, 0, .42): tube(S, G, [(s, 2.15, .35), (s, 2.12, .7), (s, 2.06, 1.04)], .014, 6)
    grid(S, Rex, lambda u, v: (.665 * (2 * u - 1), 1.735 + .3 * v, 1.075 + .045 * sin(pi * min(1, v * 1.25)) + .004 * abs(sin(u * pi * 14))), 84, 12, thick=.03); tube(S, Au, [(-.66, 1.728, 1.062), (.66, 1.728, 1.062)], .009, 8)
    box(S, wood, (0, 1.76, .985), (1.32, .05, .13), .012); tube(S, Au, [(-.66, 1.732, .92), (.66, 1.732, .92)], .007, 8)
    for k in range(24): ball(S, Au, (-.62 + k * .054, 1.733, 1.036), .0055, n=6)
    pic(sheet(0, .25), (-.44, 1.731, .985), .34, .087, (400, 180, 624, 160)); pic(sheet(0, .25), (.47, 1.731, .985), .34, .087, (400, 340, 624, 160))
    # Things on the dash: a brass bell, a steel tumbler of chai, a folded paper, a plastic flower pot, a small fan
    ball(S, Au, (.40, 1.80, 1.155), .036, (1, 1, .9), n=16); cyl(S, Au, (.40, 1.80, 1.118), (.40, 1.80, 1.135), .044, .036, 18)
    cyl(S, m.gloss((.55, .55, .53), .18, .95), (.29, 1.83, 1.12), (.29, 1.83, 1.21), .026, .034, 18); cyl(S, m.gloss((.32, .15, .05), .2), (.29, 1.83, 1.19), (.29, 1.83, 1.2), .031, n=16)
    box(S, m.gloss((.6, .58, .5), .9), (-.06, 1.86, 1.128), (.25, .13, .014), .004, (0, 0, .2)); box(S, m.gloss((.1, .1, .1), .9), (-.06, 1.86, 1.1355), (.2, .02, .002), 0, (0, 0, .2))
    cyl(S, m.gloss((.6, .18, .05), .5), (.57, 1.86, 1.115), (.57, 1.86, 1.18), .03, .04, 14)
    for k in range(11): a = k * 2.4; r = .012 + .005 * k; q = V((.57 + r * cos(a), 1.86 + r * sin(a), 1.24 + .02 * (k % 3))); tube(S, m.gloss((.03, .2, .04), .5), [(.57, 1.86, 1.17), q], .003, 4); ball(S, m.cloth([(.75, .05, .12), (.85, .5, .04), (.7, .65, .6)][k % 3]), q, .017, (1, 1, .7), n=8)
    # Fare meter, with its flag, and the horn-shaped speaker
    box(S, K, (.13, 1.66, 1.2), (.17, .13, .2), .018, seg=3); box(S, Au, (.13, 1.594, 1.235), (.15, .004, .078), .002); box(S, m.gloss((.01, .02, .012), .15), (.13, 1.591, 1.235), (.135, .004, .063), .001); cyl(S, K, (.13, 1.7, 1.05), (.13, 1.7, 1.12), .02)
    [cyl(S, m.gloss(c, .3), (.09 + .04 * k, 1.592, 1.15), (.09 + .04 * k, 1.588, 1.15), .009, n=10) for k, c in enumerate([(.6, .04, .03), (.7, .5, .05), (.05, .4, .1)])]; box(S, m.gloss((.6, .05, .03), .35), (.225, 1.655, 1.25), (.012, .05, .09), .004)
    # Windscreen frame, its rubber, a wiper, and a painted visor along the top
    for s in (-1, 1):
        tube(S, G, [(s * .66, 1.92, 1.05), (s * .665, 1.84, 1.6), (s * .62, 1.76, 2.04)], .034, 12); tube(S, K, [(s * .632, 1.91, 1.1), (s * .636, 1.835, 1.6), (s * .59, 1.765, 2.0)], .011, 6)
        tube(S, K, [(s * .68, .62, .35), (s * .69, .62, 1.2), (s * .66, .62, 2.07)], .024, 10); box(S, G, (s * .68, -.05, .68), (.035, 1.35, .75), .012); tube(S, C, [(s * .67, .62, 1.12), (s * .68, -.75, 1.12)], .016, 10)
        # Rolled side curtain, its straps, buckles
        tube(S, m.cloth((.3, .16, .03)), [(s * .68, 1.74 - .2 * k, 2.05 + .006 * sin(k * 2.3)) for k in range(13)], .056, 14)
        for y in (.0, .6, 1.2): torus(S, K, (s * .682, y, 2.05), .058, .010, (0, 1, 0), n=20, k=6); box(S, Au, (s * .632, y, 2.02), (.012, .034, .03), .004)
        # Mirror outside
        tube(S, K, [(s * .66, 1.86, 1.35), (s * .78, 1.9, 1.40), (s * .88, 1.92, 1.42)], .01, 8); box(S, K, (s * .95, 1.92, 1.42), (.18, .035, .14), .03, seg=4); box(S, m.gloss((.7, .75, .8), .05, 1.), (s * .95, 1.900, 1.42), (.15, .006, .11), .02, seg=3)
        for k in range(9): ball(S, m.gloss([(.6, .05, .1), (.8, .55, .1), (.05, .3, .5)][k % 3], .3), (s * (.655 - .003 * k), 1.80 - .012 * k, 1.62 + .038 * k), .012, n=8)     # beads round the post
    tube(S, K, [(-.55, 1.88, 1.12), (-.3, 1.865, 1.2), (.1, 1.855, 1.23)], .006, 6); box(S, K, (-.08, 1.85, 1.235), (.4, .008, .014), .002, (0, -.12, 0))
    box(S, G, (0, 1.76, 2.06), (1.3, .06, .07), .02); pic(sheet(0, .2), (0, 1.722, 2.065), .82, .144, (0, 0, 1024, 180), (.1, 0, 0))
    pic(sheet(0, .3), (-.47, 1.80, 1.86), .15, .077, (0, 500, 512, 260), (.18, 0, 0)); pic(sheet(0, .3), (-.52, 1.83, 1.62), .15, .077, (512, 500, 512, 260), (.18, 0, 0))
    # Hood: quilted cloth pulled in by gold buttons, with piping and bows across it
    W, D = 6, 9
    def lining(u, v):
        a, b = u * W, v * D; pull = min(1., math.hypot((a - round(a)) / .5, (b - round(b)) / .5)); x = .68 * (2 * u - 1); return (x, -.9 + 2.63 * v, 2.052 + .13 * (1 - (2 * u - 1) ** 2) + .022 * (1 - pull) ** 1.4)
    grid(S, R_, lining, 72, 108, thick=.008)
    for i in range(1, W):
        for j in range(1, D): p = lining(i / W, j / D); ball(S, Au, (p[0], p[1], p[2] - .009), .0125, (1, 1, .6), n=10)
    for i in range(-D, W + D + 1):   # stitched diamonds between the buttons
        for d in (-1, 1):
            pts = [(i + d * t, t) for t in [k / 4 for k in range(D * 4 + 1)] if 0 <= i + d * t <= W]
            if len(pts) > 2: tube(S, m.cloth((.62, .4, .1)), [V(lining(a / W, b / D)) - V((0, 0, .008)) for a, b in pts], .0022, 4)
    for y in (.62,): tube(S, C, [(.67 * (2 * k / 12 - 1), y, 2.035 + .13 * (1 - (2 * k / 12 - 1) ** 2)) for k in range(13)], .014, 8)
    grid(S, Y, lambda u, v: (.7 * (2 * u - 1), -.9 + 2.72 * v, 2.12 + .14 * (1 - (2 * u - 1) ** 2)), 16, 8, thick=.015)
    # Tassels along the visor and a marigold string
    for k in range(37):
        x = -.6 + k * .0333; c = m.cloth([(.8, .48, .05), (.55, .03, .06), (.04, .28, .12)][k % 3]); ball(S, Au, (x, 1.70, 1.984), .007, n=6); cyl(S, c, (x, 1.70, 1.982), (x, 1.70, 1.93), .005, .012, 8)
    for a, b in ((-.6, 0), (0, .6)):
        for k in range(26): t = k / 25; q = (a + (b - a) * t, 1.69 + .007 * (k % 2), 1.945 - .1 * (1 - (2 * t - 1) ** 2)); ball(S, m.cloth([(.85, .3, .01), (.92, .55, .03)][k % 2]), q, .021, n=10); k % 2 or ball(S, m.cloth((.95, .45, .02)), (q[0], q[1] - .012, q[2]), .012, n=8)
    # The mirror with a small photo-less frame of gold, a rail and the driver's seat
    tube(S, K, [(.0, 1.74, 2.0), (.0, 1.69, 1.90)], .007, 6); box(S, K, (0, 1.68, 1.80), (.25, .03, .085), .03, seg=4); box(S, m.gloss((.75, .8, .85), .04, 1.), (0, 1.663, 1.80), (.225, .006, .063), .02, seg=3)
    box(S, Rex, (-.2, .72, .74), (.62, .4, .14), .06, seg=5); box(S, K, (-.2, .72, .5), (.54, .34, .38), .03); tube(S, C, [(-.66, .5, .98), (.66, .5, .98)], .018, 12); grid(S, Rex, lambda u, v: (-.2 + .3 * (2 * u - 1), .56 - .05 * sin(pi * v), .8 + .3 * v), 20, 8, thick=.05)
def bars():
    use('bars'); K, C, Rb = m.gloss(BLK, .45), m.gloss((.6, .6, .6), .2, .95), m.gloss((.03, .03, .03), .85); M = Matrix.Translation(PIVOT['bars'])
    tube(S, K, [(-.33, -.1, -.02), (-.2, -.02, .02), (-.1, .0, .03), (.1, .0, .03), (.2, -.02, .02), (.33, -.1, -.02)], .017, 12, M); cyl(S, K, (0, 0, 0), (0, .12, -.5), .03, M=M); box(S, K, (0, .02, .035), (.24, .1, .06), .025, seg=4, M=M)
    cyl(S, C, (0, -.005, .062), (0, .0, .07), .042, n=22, M=M); cyl(S, m.gloss((.6, .6, .56), .4), (0, -.006, .0665), (0, -.002, .0735), .036, n=22, M=M); box(S, m.gloss((.6, .03, .02), .4), (.008, -.004, .0755), (.028, .003, .002), 0, (0, 0, .7), M)
    for s in (-1, 1):
        tube(S, Rb, [(s * .24, -.045, .008), (s * .34, -.105, -.022)], .026, 12, M); [torus(S, Rb, V((s * .24, -.045, .008)).lerp(V((s * .34, -.105, -.022)), k / 7), .0265, .003, (s * .1, -.06, -.03), n=14, k=4, M=M) for k in range(8)]
        tube(S, C, [(s * .2, .0, .0), (s * .27, -.0, -.012), (s * .34, -.045, -.03)], .006, 6, M); tube(S, K, [(s * .16, 0, .02), (s * .14, .12, .0), (s * .05, .2, -.12)], .006, 6, M)
def driver():
    """The driver from behind, the one who sleeps by the tapri: grey-blue shirt, checked gamcha. He sits at (-.2, .78)."""
    people.S = 'driver'; T = (.27, .14, .08); K = people.skin(T); C = m.cloth((.42, .47, .52)); M = at(-.2, .78, 0, pi); B = people.blob
    B(C, [('b', (0, .02, .9), .17, (1.05, .85, .8)), ('l', [(0, 0, .95), (0, -.02, 1.12), (0, -.04, 1.27)], [.155, .158, .148]), ('l', [(-.16, -.05, 1.36), (0, -.05, 1.39), (.16, -.05, 1.36)], [.068, .078, .068])]
      + [('l', [(s * .19, -.06, 1.35), (s * .29, -.22, 1.17), (s * .27, -.36, 1.12)], [.069, .06, .054]) for s in (-1, 1)], .0095, 4, .5, M, .026)
    for s in (-1, 1):
        B(K, [('l', [(s * .275, -.34, 1.125), (s * .28, -.62, 1.13)], [.042, .031])], .008, 3, .6, M); people.hand(K, (s * .28, -.63, 1.13), (s * .27, -.76, 1.1), M)
        torus('driver', C, M @ V((s * .272, -.355, 1.122)), .05, .009, (0, 1, 0), n=20, k=6)     # rolled cuffs
    cyl('driver', m.gloss((.6, .45, .1), .25, .9), M @ V((.279, -.56, 1.129)), M @ V((.28, -.585, 1.129)), .036, n=18)      # a watch strap
    # Collar, yoke seam and the gamcha over his shoulder
    tube('driver', C, [M @ V((.085 * sin(a), -.045 + .07 * cos(a), 1.452 + .012 * cos(a))) for a in [k * .35 - 2.1 for k in range(13)]], .017, 8)
    G = people.check((.05, .12, .3), (.6, .56, .48), (300, 300)); people.uvs(people.strip(G, [(-.12, -.17, 1.2), (-.115, -.13, 1.36), (-.09, -.03, 1.455), (-.02, .04, 1.475), (.06, .05, 1.465), (.105, .105, 1.38), (.115, .15, 1.24), (.11, .165, 1.1)], .10, M, (0, .3, 1), .010), lambda c: (c.x + c.y, c.z + c.y * .4))
    B(K, [('l', [(0, -.05, 1.4), (0, -.06, 1.5)], [.055, .052])], .008, 3, .5, M); people.head(M @ people.turn((0, -.075, 1.585), 3, 0, 0), T, 1.12, front=False)
def charm():
    """Lemon and chillies on a thread, with a bead and a tassel."""
    use('charm'); M = Matrix.Translation(PIVOT['charm']); cyl(S, m.gloss((.02, .02, .02), .8), (0, 0, 0), (0, 0, -.23), .002, n=5, M=M); ball(S, m.gloss((.8, .62, .04), .35), (0, 0, -.2), .026, (1, 1, 1.15), M=M, n=20); ball(S, m.gloss((.02, .02, .025), .3), (0, 0, -.095), .01, n=12, M=M)
    for k in range(7): a = k * .95; tube(S, m.gloss((.04, .3, .03) if k != 3 else (.5, .03, .02), .22), [(0, 0, -.11 - k * .010), (.022 * cos(a), .022 * sin(a), -.125 - k * .010), (.031 * cos(a), .031 * sin(a), -.170 - k * .010)], .0048, 7, M)
    for k in range(9): a = k * .7; tube(S, m.cloth((.5, .03, .05)), [(0, 0, -.228), (.006 * cos(a), .006 * sin(a), -.25), (.010 * cos(a), .010 * sin(a), -.285)], .0022, 4, M)
def build():
    kit.SHEET = ('cab', 1024); cab(); bars(); driver(); charm()
    for o in group['cab']:
        co = [0.] * (3 * len(o.data.vertices)); o.data.vertices.foreach_get('co', co)
        for i in range(2, len(co), 3): co[i] += lift(co[i])
        o.data.vertices.foreach_set('co', co)
def light(kind):
    sc = bpy.context.scene; sky, k, to, power, col = LIGHTS[kind]; b = sc.world.node_tree.nodes['Background']; b.inputs[0].default_value = (*sky, 1); b.inputs[1].default_value = k
    for o in [o for o in bpy.data.objects if o.name.startswith('cablight')]: bpy.data.objects.remove(o)
    o, d = street.light('SUN', (0, 0, 9), power, col); o.name = 'cablight'; d.angle = .06; o.rotation_euler = (-V(to)).to_track_quat('-Z', 'Y').to_euler()
    if kind == 'night':     # a small bulb in the hood, and the lights of the street coming in from ahead and both sides
        for p, q, c, w in (((.0, .95, 2.18), (.1, .1), (1, .62, .3), 5), ((0, 3.2, 1.9), (2.4, 1), (1, .55, .75), 26), ((-1.7, .9, 1.6), (.8, 1.6), (.35, .6, 1), 22), ((1.7, .9, 1.6), (.8, 1.6), (1, .6, .3), 22)):
            o, d = street.light('AREA', p, w, c); o.name = 'cablight_a'; d.size = max(q); o.rotation_euler = (V((0, .9, 1.5)) - V(p)).to_track_quat('-Z', 'Y').to_euler()
def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); m._cache.clear(); group.clear(); people.RIG.clear(); R.seed(7); w = bpy.data.worlds.new('w'); sc = bpy.context.scene; sc.world = w; w.use_nodes = True
    build(); finish(); box_ = add(geo_plane(), m.gloss((.2, .19, .18), .9), 'ground'); bpy.context.scene.collection.objects.link(box_); sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = 1.1; return sc
def geo_plane(): bm = bmesh.new(); bm.faces.new([bm.verts.new((x, y, 0)) for x, y in ((-30, -30), (30, -30), (30, 30), (-30, 30))]); return from_bm(bm)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; sc = scene(); street.camera(); cam = sc.camera; street.cycles(40); cam.data.clip_start = .02; cam.location = (.29, -.02, 1.62); cam.rotation_euler = (pi / 2 + .015, 0, .045); cam.data.angle = math.radians(88); sc.render.resolution_x, sc.render.resolution_y = 1100, 600
    for k in a[1:] or ['golden']: light(k); sc.render.filepath = a[0].replace('.png', f'_{k}.png'); bpy.ops.render.render(write_still=True)
