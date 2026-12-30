"""The scenes under the Delhi postcards: blender -b --factory-startup -P scenes_delhi.py -- 1984 out_folder [samples] [scale]
Same output as scenes.py. Nobody in them is a real person, nobody is shown hurt, and no place of worship is shown harmed."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scenes import *; import scenes, lucknow as lk
S = 'near'
KHAKI, YEL, NAVY = (.27, .2, .1), (.78, .5, .03), (.03, .04, .09)
@cached
def smoke(c, thick=.6, lit=0.):
    """Puffs that fade towards their edges."""
    M = bpy.data.materials.new('smoke'); M.use_nodes = True; t = M.node_tree; t.nodes.clear(); new = t.nodes.new; o, x, tr, d, w, p, k = (new(n) for n in ('ShaderNodeOutputMaterial', 'ShaderNodeMixShader', 'ShaderNodeBsdfTransparent', 'ShaderNodeBsdfDiffuse', 'ShaderNodeLayerWeight', 'ShaderNodeMath', 'ShaderNodeMath'))
    d.inputs[0].default_value = (*c, 1); p.operation = 'POWER'; p.inputs[1].default_value = 2.4; inv = new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; t.links.new(w.outputs['Facing'], inv.inputs[1]); t.links.new(inv.outputs[0], p.inputs[0]); k.operation = 'MULTIPLY'; k.inputs[1].default_value = thick; t.links.new(p.outputs[0], k.inputs[0])
    top = d.outputs[0]
    if lit: e, a = new('ShaderNodeEmission'), new('ShaderNodeAddShader'); e.inputs[0].default_value = (1, .3, .06, 1); e.inputs[1].default_value = lit; t.links.new(d.outputs[0], a.inputs[0]); t.links.new(e.outputs[0], a.inputs[1]); top = a.outputs[0]
    t.links.new(k.outputs[0], x.inputs[0]); t.links.new(tr.outputs[0], x.inputs[1]); t.links.new(top, x.inputs[2]); t.links.new(x.outputs[0], o.inputs[0]); return M
def plume(p, to, r0, r1, n, mat, seed, bend=1.4):
    r = random.Random(seed); a, b = V(p), V(to)
    n = int(n * 2.6)
    for k in range(n): t = k / max(1, n - 1); q = r0 + (r1 - r0) * t; c = V((a.x + (b.x - a.x) * t ** bend, a.y + (b.y - a.y) * t ** bend, a.z + (b.z - a.z) * t)); ball(S, mat, tuple(c + V([r.gauss(0, .62) * q for _ in range(3)])), q * r.uniform(.28, .85), (1.1, 1, .85), n=18)
def words(t, mat, size, M, bold=.012):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = t; cu.size = size; cu.extrude = .004; cu.offset = bold; cu.align_x = cu.align_y = 'CENTER'; cu.space_line = .85; o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); add(me, mat, S, M @ Matrix.Rotation(pi / 2, 4, 'X'))
def police(M, seed, lathi=True, helmet=False, arms=None, look=(0, 0, 0)):
    r = random.Random(seed); c = dark(KHAKI, r.uniform(.85, 1.1)); a = arms or [((-.29, .05, 1.12), (-.24, -.1, .9)), ((.29, .05, 1.12), (.25, -.08, .88))]
    person('police', M, r.choice(((.33, .18, .1), (.27, .14, .08), (.38, .22, .13))), c, dark(c, .9), a, hat=None if helmet else ('cap', (.09, .05, .04)), look=look, shoes=(.06, .03, .015)); box('people', m.gloss((.05, .025, .015), .4), (0, 0, .98), (.37, .31, .06), .02, M=M)
    if helmet: ball('people', m.gloss((.19, .15, .08), .4), (0, .0, 1.71), .155, (1, 1.1, .85), M, 14)
    if lathi: h = a[1][1]; cyl('people', m.wood((.42, .26, .12)), (h[0], h[1] - .02, .02 if h[2] < 1.1 else h[2] - .35), (h[0] + .03, h[1] - .06, h[2] + .32), .018, n=6, M=M)
def barricade(M, text=True):
    """The capital's yellow steel barricade."""
    Y = m.paint(YEL, .35, .5); K = m.gloss((.03, .03, .03), .5)
    for s in (-1, 1): [cyl(S, Y, (s * .95, q, .06), (s * .95, 0, 1.25), .028, n=7, M=M) for q in (-.32, .32)]; cyl(S, K, (s * .95, -.34, .07), (s * .95, .34, .07), .05, n=8, M=M)
    for z in (.32, 1.25): cyl(S, Y, (-.97, 0, z), (.97, 0, z), .028, n=7, M=M)
    for z, h in ((1.0, .38), (.52, .3)): box(S, Y, (0, 0, z), (1.86, .02, h), 0, M=M)
    if text: words('DELHI POLICE', m.paint((.45, .02, .02), .1), .235, M @ Matrix.Translation((0, -.018, 1.0)))
    for k in range(8): prism(S, K, [(-.86 + .22 * k, .39), (-.76 + .22 * k, .39), (-.68 + .22 * k, .65), (-.78 + .22 * k, .65)], -.016, -.011, 0, M)
def bricks_about(n, area, seed, big=1., mats=None):
    r = random.Random(seed); B = mats or [m.concrete(.2), m.plaster((.36, .13, .07)), m.plaster((.27, .1, .06))]
    for k in range(n): x, y = area(r); q = r.uniform(.6, 1.15) * big; box(S, B[k % len(B)], (x, y, .05 * q), (.22 * q, .11 * q, .075 * q * r.uniform(.6, 1.2)), .008, (r.uniform(-.3, .3), r.uniform(-.3, .3), r.uniform(0, 3.1)))

# ---------------------------------------------------------------- 1984
def taxi(M):
    """An old round-backed saloon in taxi colours, burnt out. Nose along x."""
    B, Yl, K, T = m.paint((.035, .032, .03), .95, .8), m.paint((.62, .36, .03), .8, .8), m.gloss((.008, .007, .007), .95), m.gloss((.015, .014, .013), .9)
    def shell(mat, st, e, nu=50, nv=30, lo=0., hi=1.):
        def f(u, v):
            x = st[0][0] + (st[-1][0] - st[0][0]) * u; i = next((i for i in range(len(st) - 1) if st[i + 1][0] <= x + 1e-6), len(st) - 2); a, b = st[i], st[i + 1]; t = min(1, max(0, (a[0] - x) / (a[0] - b[0]))); t = t * t * (3 - 2 * t) * .5 + t * .5; w, z0, z1 = (a[j] + (b[j] - a[j]) * t for j in (1, 2, 3)); q = pi * 2 * (lo + (hi - lo) * v); c, s = cos(q), sin(q)
            return (x, w * math.copysign(abs(c) ** e, c), (z0 + z1) / 2 + (z1 - z0) / 2 * math.copysign(abs(s) ** e, s))
        grid(S, mat, f, nu, nv, M)
    shell(B, [(2.12, .42, .48, .72), (2.04, .6, .38, .95), (1.6, .68, .32, 1.05), (.75, .74, .3, 1.1), (-1.0, .76, .3, 1.1), (-1.65, .7, .34, 1.06), (-2.05, .56, .42, .86), (-2.14, .4, .5, .7)], .55)
    shell(B, [(.92, .6, .95, 1.0), (.62, .66, .95, 1.3), (.35, .67, .95, 1.5), (-.4, .67, .95, 1.56), (-1.05, .65, .95, 1.46), (-1.5, .6, .95, 1.12), (-1.62, .5, .95, 1.0)], .6)
    shell(Yl, [(.42, .62, 1.38, 1.47), (.2, .655, 1.35, 1.545), (-.4, .665, 1.35, 1.585), (-1.0, .64, 1.33, 1.49), (-1.2, .57, 1.3, 1.38)], .6, lo=.02, hi=.48)
    ball(S, B, (1.35, 0, .98), .7, (1.05, .62, .32), M, 22)
    for s in (-1, 1):
        for x in (1.36, -1.3): ball(S, B, (x, s * .6, .62), .5, (1.12, .46, .84), M, 18); cyl(S, K, (x, s * .82, .33), (x, s * .6, .33), .36, n=22, M=M); torus(S, T, (x, s * .78, .3), .27, .075, (0, 1, 0), M, 22, 7); cyl(S, m.paint((.2, .18, .16), .9), (x, s * .83, .3), (x, s * .76, .3), .16, n=16, M=M)
        ball(S, m.gloss((.25, .22, .18), .5, .6), (1.98, s * .52, .82), .15, (.5, 1, 1), M, 14); ball(S, K, (2.03, s * .52, .82), .115, (.6, 1, 1), M, 12)
        for x, w, l in ((.18, .62, .12), (-.62, .74, -.1)): prism(S, K, [(x - w / 2, 1.08), (x + w / 2 + l * .6, 1.08), (x + w / 2 - .12 + min(0, l), 1.43), (x - w / 2 + .05 - min(0, l) * .6, 1.43)], s * .69 - .02, s * .69 + .02, 0, M)
    prism(S, K, [(-.5, 1.1), (.5, 1.1), (.44, 1.43), (-.44, 1.43)], -.03, .03, 0, M @ Matrix.Translation((.62, 0, .02)) @ Matrix.Rotation(-pi / 2, 4, 'Z') @ Matrix.Rotation(-.0, 4, 'X'))
    box(S, K, (2.08, 0, .72), (.06, .62, .3), .02, M=M); [box(S, m.gloss((.3, .28, .25), .5, .7), (2.12, 0, .62 + .06 * k), (.03, .6, .018), 0, M=M) for k in range(5)]; box(S, m.gloss((.3, .27, .23), .5, .7), (2.2, 0, .44), (.07, 1.35, .12), .03, (0, 0, .04), M)
    box(S, B, (.42, -1.12, .78), (.95, .05, .72), .03, (0, 0, .0), M @ Matrix.Translation((.5, -.55, 0)) @ Matrix.Rotation(-.9, 4, 'Z') @ Matrix.Translation((-.9, 1.1, 0)))
def quarter(w, floors, tone, seed, door='open'):
    """A small brick house in a resettlement colony. Faces -y."""
    r = random.Random(seed); P = m.plaster(tone) if seed % 3 else sr.bricks(); D = m.wood((.09, .13, .12) if seed % 2 else (.16, .07, .04)); K = m.gloss((.006, .005, .005), .95); H = 2.75 * floors + .25
    box(S, P, (0, 2.2, H / 2), (w, 4.4, H)); box(S, m.concrete(.17), (0, -.3, .1), (w, .6, .2), .02); box(S, m.concrete(.2), (0, 2.1, H + .04), (w + .16, 4.9, .1), .01); box(S, P, (0, .06, H + .4), (w, .12, .7))
    x = -w * .22 if seed % 2 else w * .22; box(S, K, (x, -.01, 1.25), (.95, .06, 2.1)); [box(S, D, (x + s * .52, -.05, 1.25), (.09, .1, 2.2)) for s in (-1, 1)]; box(S, D, (x, -.05, 2.35), (1.13, .1, .09))
    if door == 'open': box(S, D, (x + .42 * 1.0, -.45, 1.25), (.05, .85, 2.02), .01, (0, 0, .25))
    elif door == 'torn': box(S, D, (x + .2, -.42, .75), (.9, .05, 2.0), .01, (.5, .6, .2))
    else: box(S, D, (x, -.05, 1.25), (.94, .05, 2.05), .01)
    for f in range(floors):
        z = 1.5 + 2.75 * f; q = -x if f == 0 else 0; box(S, K, (q, -.01, z), (.85, .06, .95)); box(S, m.concrete(.24), (q, -.12, z + .58), (1.15, .3, .07)); [cyl(S, IRON(), (q - .36 + .12 * k, -.05, z - .48), (q - .36 + .12 * k, -.05, z + .48), .011, n=4) for k in range(7)]; f and box(S, D, (q + .55, -.25, z), (.05, .5, .95), .01, (0, 0, .5))
def y1984():
    sky([(0, (.95, .36, .1)), (.12, (.55, .2, .1)), (.35, (.15, .085, .1)), (.9, (.03, .03, .06))], .5, ((-.5, -.7, .6), .55, (.5, .6, 1), .2)); use(S)
    ground(dust((.24, .18, .12), (.13, .1, .075), (.17, .14, .1)), lambda x, y: .05 * mn.noise(V((x * .7, y * .7, 0))), 60, -14, 120); r = random.Random(2)
    TN = ((.42, .3, .16), (.3, .36, .34), (.45, .36, .28), (.4, .22, .17), (.36, .34, .2))
    for s in (-1, 1):
        y = -7.
        for k in range(9):
            w = 4.2 + .4 * ((k * 2 + s) % 3)
            with placed(at(s * (3.6 + .25 * (k % 2)), y + w / 2, 0, LEFT if s < 0 else RIGHT)): quarter(w, 2 if (k * 5 + s) % 4 == 1 else 1, TN[(k * 2 + s) % 5], k * 2 + (s > 0), ('open', 'torn', 'open', 'shut')[(k + (s > 0)) % 4])
            y += w + .05
    # Fires beyond the roofs and at the end of the lane: only their light and smoke is seen
    for p, e in (((-9, 24, 5), 2600), ((10, 34, 6), 3200), ((1.5, 46, 3), 2600), ((-8.5, 9, 6.5), 700)): street.point(p, e, (1, .36, .08), 1.2)
    for a, b, n, sd in (((-9, 26, 3), (-4, 46, 27), 46, 1), ((9, 36, 3), (17, 58, 34), 52, 2), ((0, 62, 0), (3, 84, 38), 50, 3)): plume(a, b, 1.6, 7.5, n, smoke((.12, .07, .055), .62, .09), sd); plume(a, tuple(V(a).lerp(V(b), .22)), 1.1, 2.4, 16, smoke((.5, .18, .05), .7, 1.3), sd + 9)
    taxi(at(-1.05, 5.3, .0, -1.12)); plume((-1.0, 5.6, 1.3), (-.4, 7.5, 6.5), .16, .9, 26, smoke((.2, .17, .16), .3, .02), 5)
    # A charpai left in the lane, one leg broken, its bedding pulled off
    with placed(at(1.55, .75, 0, .5) @ Matrix.Rotation(.1, 4, 'Y')):
        W = m.wood((.3, .17, .08)); J = m.cloth((.52, .42, .26))
        for sx in (-.95, .95): [cyl(S, W, (sx, sy, 0), (sx, sy, .52), .045, .036, 9) for sy in (-.42, .42)]; cyl(S, W, (sx, -.42, .42), (sx, .42, .42), .03, n=7)
        for sy in (-.42, .42): cyl(S, W, (-.95, sy, .42), (.95, sy, .42), .03, n=7)
        for k in range(17): t = -.9 + k * .112; tube(S, J, [(t, -.42, .44), (t * .96, 0, .39), (t, .42, .44)], .013, 4)
        for k in range(8): t = -.36 + k * .103; tube(S, J, [(-.95, t, .445), (0, t, .385), (.95, t, .445)], .013, 4)
        grid(S, m.cloth((.5, .08, .06)), lambda u, v: (.15 + .75 * u, -.1 - .75 * v, .47 - .46 * smooth(.35, .85, v) + .03 * sin(u * 13 + v * 5)), 16, 16, thick=.01)
    # A turban's length of cloth, still on the washing line
    a, b = V((-3.4, 4.4, 4.15)), V((3.45, 3.6, 4.3)); tube(S, m.gloss((.4, .38, .33), .7), [a.lerp(b, k / 12) + V((0, 0, -.8 * (k / 12) * (1 - k / 12))) for k in range(13)], .012, 5); P = lambda t: a.lerp(b, t) + V((0, 0, -.8 * t * (1 - t)))
    grid(S, m.cloth((.07, .2, .62)), lambda u, v: tuple(P(.42 + .36 * u) + V((.05 * sin(v * 7 + u * 4), .1 * sin(u * 23) * (.3 + v) + .22 * v * v, -(1.35 - .4 * u + .1 * sin(u * 9)) * v))), 36, 18, thick=.008); grid(S, m.cloth((.62, .58, .5)), lambda u, v: tuple(P(.84 + .07 * u) + V((0, .05 * sin(u * 11) * v, -.62 * v))), 12, 6, thick=.008)
    for sx, sy in ((-2.6, 1.0), (2.5, 4.4)): cyl(S, m.gloss((.36, .2, .08), .3, .7), (sx, sy, 0), (sx, sy, .3), .15, .17, 14)
    torus(S, m.gloss((.015, .015, .015), .8), (-2.25, 1.9, .1), .26, .08, (.1, 0, 1), n=20, k=7); bricks_about(150, lambda r: (r.gauss(0, 1.5), r.uniform(-4.5, 16)), 3); kit.FINE = .5
    # At the mouth of the lane the constables look the other way
    for k, x in enumerate((-1.0, .15, 1.1, 2.15)): police(at(x + .55, 12.6 + .5 * (k % 2), .02, pi + (-.15, .1, -.05, .2)[k]), k + 1, k != 1, arms=[((-.3, .09, 1.14), (-.1, .19, 1.0)), ((.3, .09, 1.14), (.1, .19, 1.02))] if k == 1 else None)
    street.point((1.2, 1.6, 3.6), 130, (.75, .8, 1), .4); street.area((0, 20, 5.5), (5, 3), 900, (1, .5, .18), (math.radians(-60), 0, 0)); street.area((-1, -7, 6), (6, 4), 230, (.55, .62, 1), (math.radians(35), 0, 0)); street.point((3.0, 4.6, 2.2), 50, (1, .45, .15), .3)
    for s in (-1, 1): pole(s * 2.9, 11 + s * 2, 6.6)
    wires((-2.9, 9, 6), (2.9, 13, 6), 5, .5, 1); wires((2.9, 13, 6), (-2.6, 34, 6), 4, .7, 2); wires((-2.9, 9, 6), (-2.7, -6, 5.6), 4, .6, 3)
    return {'wide': look((.35, -6.2, 1.95), (.1, 6, 2.25), 54), 'tall': look((.45, -7.2, 1.95), (.1, 6, 2.55), 50)}

# ---------------------------------------------------------------- 2020
def burnt_shop(iw, seed):
    """What is left inside: black walls, bent shelves, ash."""
    r = random.Random(seed); K, C = m.gloss((.012, .011, .01), .95), m.paint((.09, .05, .035), .95, .9); box(S, K, (0, 1.98, 1.6), (iw, .04, 3.2)); [box(S, K, (s * iw / 2 * .985, 1.05, 1.6), (.04, 1.95, 3.2)) for s in (-1, 1)]; box(S, K, (0, 1.05, 3.08), (iw, 1.95, .05))
    for k in range(3): z = .9 + k * .65; box(S, C, (r.uniform(-.2, .2), 1.6, z), (iw * .85, .36, .03), 0, (0, r.uniform(-.2, .2), 0))
    for k in range(26): q = r.uniform(.12, .4); box(S, r.choice((K, C, m.concrete(.12))), (r.uniform(-iw, iw) * .46, r.uniform(-.5, 1.4), .14 + q * .2), (q * 1.6, q, q * .5), .01, (r.uniform(-.6, .6), r.uniform(-.6, .6), r.uniform(0, 3)))
    if seed % 2:     # the shutter, buckled by the heat
        grid(S, C, lambda u, v: (-iw / 2 + iw * u, -.06 + .16 * sin(u * 5 + seed) * v + .012 * (int(v * 34) % 2), 3.0 - (1.2 + .6 * sin(u * 3 + seed)) * v), 24, 34, thick=.008)
def soot(w, z0, high, seed):
    """Tongues of soot over an opening."""
    grid(S, m.plaster((.03, .027, .025)), lambda u, v: (w * (u - .5) * (1 + .12 * v), -.13 - .01 * v, z0 + v * high * (.35 + .5 * abs(mn.noise(V((u * 4, seed, 0)))) + .5 * abs(mn.noise(V((u * 11, seed, 4)))) + .25 * sin(pi * u))), 60, 8)
def y2020():
    sky([(0, (.72, .7, .67)), (.15, (.62, .63, .65)), (.5, (.42, .47, .54)), (.95, (.3, .36, .45))], 1.9, ((-.35, -.75, .7), 3.6, (1, .92, .8), .2)); use(S); r = random.Random(5)
    ground(dust((.17, .16, .15), (.11, .1, .095), (.2, .18, .16)), lambda x, y: .02 * mn.noise(V((x * .9, y * .9, 0))), 60, -14, 160); T = ((.5, .42, .28), (.33, .42, .38), (.52, .45, .36), (.44, .28, .22), (.36, .42, .47)); SH = ((.05, .2, .14), (.07, .17, .3), (.28, .08, .05))
    for s in (-1, 1):
        y = -8.
        for k in range(11):
            w = (5.2, 4.6, 5.6)[(k + (s > 0)) % 3]; fl = 1 + (k * 7 + (s > 0) * 2) % 3 % 2 + (k % 4 == 3); hit = (k * 5 + (s > 0)) % 7 != 3 and k < 8
            with placed(at(s * 5.1, y + w / 2, 0, LEFT if s < 0 else RIGHT)):
                building(w - .06, fl, T[(k * 2 + (s > 0)) % 5], (.45, .4, .33), SH[k % 3], burnt_shop if hit else 'shut_', None, k * 3 + (s > 0) * 40 + 1, 'wbg'[k % 3] + 'w', None, (0,))
                box(S, m.paint((.07, .06, .055) if hit else (.2, .3, .38), .8, .8), (0, -.12, 3.25), (w - .5, .08, .62), .01, (-.12, (r.uniform(-.09, .09) if hit else 0), 0))
                if hit: soot(w - .3, 3.45, 3.4 if fl > 1 else 2.6, k * 3.1 + s); soot(w - .7, 2.7, .9, k + 9.)
            y += w
    for i, y in enumerate((-3, 11, 26, 42)): pole((1 if i % 2 else -1) * 4.35, y, 7.4)
    for i, (a, b) in enumerate(((-3, 11), (11, 26), (26, 42))): s = 1 if i % 2 else -1; wires((s * -4.3, a, 6.3), (s * 4.3, b, 6.3), 5, .8, i); wires((s * -4.3, a, 6.0), (s * -4.6, b, 4.6), 3, 1.2, i + 7)
    # Charred handcart on its side wheels, a burnt scooter's frame, tyres
    C = m.wood((.035, .03, .027)); K = m.gloss((.012, .012, .012), .9); I = m.paint((.13, .08, .055), .95, .9)
    with placed(at(-1.45, 2.4, .02, .5) @ Matrix.Rotation(.2, 4, 'Y')):
        for k in range(6): k == 3 or box(S, C, (.1 * (k % 2), -.5 + k * .2, .82), (2.1 - .35 * (k == 5), .17, .045), .006, (0, .03 * (k - 2), .02 * k))
        for sx in (-.65, .65):
            for sy in (-.58, .58):
                if (sx, sy) != (.65, -.58): torus(S, I, (sx, sy, .34), .32, .02, n=28, k=6); [cyl(S, I, (sx, sy, .34), (sx + .31 * cos(q), sy, .34 + .31 * sin(q)), .008, n=4) for q in [j * pi / 4 for j in range(8)]]
            box(S, C, (sx, 0, .62), (.08, 1.05, .36), .01)
        for s in (-.9, .9): cyl(S, C, (s, .52, .8), (s * .96, .55, 2.1 if s < 0 else 1.5), .024, n=6)
        for s in (-.45, .45): cyl(S, C, (-1.0, s, .84), (-1.75, s, .9), .028, n=6)
    for x, y, z in ((1.9, 4.6, .09), (2.15, 4.9, .24), (-3.1, 7.5, .09), (2.6, 9.5, .09)): torus(S, K, (x, y, z), .27, .085, (.08, .05, 1), n=22, k=7)
    with placed(at(1.7, 1.0, .02, 2.3) @ Matrix.Rotation(1.25, 4, 'X')):
        for x in (-.62, .62): torus(S, I, (x, 0, .3), .2, .03, n=20, k=6); cyl(S, I, (x, -.05, .3), (x, .05, .3), .09, n=10)
        tube(S, I, [(.62, 0, .3), (.45, 0, 1.0), (.4, .28, 1.05)], .025, 6); tube(S, I, [(.45, 0, .85), (.25, 0, .3), (-.3, 0, .3), (-.62, 0, .3)], .03, 6); ball(S, I, (-.45, 0, .55), .3, (1.2, .55, .7), n=14); box(S, I, (.33, 0, .6), (.05, .42, .6), .02, (0, -.2, 0))
    grey = [m.concrete(.24), m.plaster((.4, .15, .08)), m.plaster((.3, .11, .07)), m.concrete(.1)]
    bricks_about(150, lambda r: (r.gauss(0, 2.0), r.uniform(-5, 24)), 8, 1.1, grey); [bricks_about(48, (lambda X, Y: lambda r: (X + r.gauss(0, .55), Y + r.gauss(0, .7)))(X, Y), k + 60, 1.1, grey) for k, (X, Y) in enumerate(((2.9, -2.2), (-2.9, .2), (.9, 6.5), (-2.4, 9), (2.6, 12.5), (-.6, 15)))]; bricks_about(330, lambda r: (r.choice((-1, 1)) * (4.1 + r.gauss(0, .45)), r.uniform(-6, 26)), 9, 1.4, grey)
    for k in range(90): x, y = r.gauss(0, 2.2), r.uniform(-5, 14); grid(S, m.gloss((.012, .012, .012), .95) if k % 3 else m.cloth((.5, .48, .43)), lambda u, v: (x + .3 * u * cos(k) - .2 * v * sin(k), y + .3 * u * sin(k) + .2 * v * cos(k), .035 + .03 * sin(u * 5 + k)), 3, 2, thick=.003)
    for a, b, n, d, sd in (((-6, 17, 7), (-1.5, 40, 24), 30, .2, 1), ((5.2, 20, 7), (9, 40, 24), 34, .22, 2), ((-1.0, 3.2, .9), (-.5, 5, 4.4), 10, .05, 3)): plume(a, b, .4, 2.6 if n > 20 else .7, n, smoke((.3, .29, .29), d), sd)
    for k in range(26): tree((.09, .11, .06), r.uniform(-30, 30), r.uniform(62, 80), 0, r.uniform(7, 12), .85, k)
    for x, w, h in ((-9, 9, 11), (1, 7, 8), (9, 8, 13)): box(S, m.plaster((.4, .4, .4)), (x, 58, h / 2), (w, 6, h)); [box(S, m.gloss((.06, .07, .08), .4), (x - w * .3 + q * w * .3, 54.9, 2.4 + 3 * j), (1.2, .1, 1.4)) for q in range(3) for j in range(int(h / 3))]
    # The police, a day late, far down the road
    kit.FINE = .42
    for k in range(4): barricade(at(-3.3 + 2.2 * k, 21.5 + .25 * (k % 2), 0, .06 * (k - 1.5)), True)
    for k in range(7): police(at(-3.2 + 1.05 * k, 23 + .4 * (k % 2), .02, .12 * (k - 3)), k + 3, k % 3 != 1, True)
    return {'wide': look((.75, -7.4, 2.35), (.0, 8, 2.5), 54), 'tall': look((.6, -8.2, 2.35), (0, 8, 2.9), 50)}

# ---------------------------------------------------------------- 2026
def yantra(M):
    """Jantar Mantar's great sundial: a stair to nowhere between two quarter circles."""
    P, L, K = m.plaster((.47, .125, .075)), m.plaster((.66, .54, .42)), m.gloss((.05, .018, .014), .9)
    for s in (-1, 1):                                   # the two walls of the stair, pierced by arches
        prism(S, P, [(-15, 0), (15, 0), (15, 19.6), (13.6, 19.6)], s * 1.55 - .45, s * 1.55 + .45, 0, M); prism(S, L, [(-15, .02), (-14.6, .02), (15, 19.95), (13.5, 19.95)], s * 1.55 - .5, s * 1.55 + .5, 0, M)
        with placed(M):
          for x, z, h in ((1.0, 2.2, 3.4), (4.6, 2.4, 5.2), (8.2, 2.6, 6.6), (11.8, 2.8, 8.2), (8.2, 10.6, 2.8), (11.8, 12.4, 3.4)): arched(K, x, z, 1.7, h, -2.03 if s < 0 else 2.03, .55, .06, 12) if s < 0 else None
    prism(S, L, [q for k in range(46) for q in ((-14.4 + k * .64, .1 + k * .425), (-14.4 + (k + 1) * .64, .1 + k * .425))] + [(15, 0), (-14.4, 0)], -1.1, 1.1, 0, M)
    box(S, P, (14.2, 0, 20.0), (3.2, 4.2, .5), .04, M=M); [cyl(S, P, (14.2 + a, b, 20.2), (14.2 + a, b, 21.9), .16, .13, 8, M) for a in (-.95, .95) for b in (-.95, .95)]; box(S, P, (14.2, 0, 22.0), (2.8, 2.8, .22), .03, M=M); ball(S, P, (14.2, 0, 22.0), 1.15, (1, 1, .85), M, 20)
    for s in (-1, 1):                                   # the quadrants that catch the shadow
        for x0, x1 in ((1.0, 4.4),):
            grid(S, L, lambda u, v: (x0 + (x1 - x0) * v, s * (2.0 + 9.4 * sin(1.55 * u)), 10.6 - 9.4 * cos(1.55 * u)), 40, 2, M, thick=.12)
            for x in (x0, x1): grid(S, P, lambda u, v: (x, s * (2.0 + (9.4 + 1.3 * v) * sin(1.55 * u)), 10.6 - (9.4 + 1.3 * v) * cos(1.55 * u)), 40, 2, M, thick=.1)
            grid(S, P, lambda u, v: (x0 + (x1 - x0) * v, s * (2.0 + 10.7 * sin(1.55 * u)), 10.6 - 10.7 * cos(1.55 * u)), 40, 2, M, thick=.1)
        for k in range(3): y = s * (6.4 + k * 2.6); h = (3.2, 5.4, 9.2)[k]; box(S, P, (2.7, y, h / 2), (3.0, .7, h), M=M)
def student(M, seed, girl, arm=0, board=None):
    r = random.Random(seed); C = r.choice(((.6, .57, .5), (.1, .2, .42), (.5, .07, .06), (.62, .4, .06), (.08, .28, .2), (.4, .42, .46), (.55, .22, .3), (.13, .13, .16), (.35, .5, .6))); J = r.choice((NAVY, (.09, .1, .14), (.2, .17, .13), (.05, .05, .055)))
    down, up, two = ((-.27, .0, 1.12), (-.24, -.14, .9)), ((.3, -.05, 1.52), (.27, -.08, 1.84)), [((-.28, -.13, 1.33), (-.13, -.24, 1.62)), ((.28, -.13, 1.33), (.13, -.24, 1.62))]
    a = two if board else [down, up] if arm else [down, ((.27, 0, 1.12), (.24, -.14, .9))]
    tone = r.choice(((.42, .26, .16), (.33, .18, .1), (.27, .14, .08), (.48, .31, .2)))
    if girl:
        person('student', M, tone, C, J, a, kurta=.62, stache=False, look=(4, 0, r.uniform(-14, 14))); people.blob(people.hair((.014, .01, .008)), [('b', (0, .035, 1.665), .115, (.95, .95, 1.0)), ('l', [(0, .08, 1.62), (0, .115, 1.42), (0, .12, 1.18)], [.085, .075, .045])], .011, 3, .5, M); r.random() < .6 and people.blob(m.cloth(r.choice(((.65, .1, .1), (.7, .5, .1), (.1, .4, .4)))), [('l', [(-.17, .02, 1.38), (0, -.12, 1.3), (.17, .02, 1.38)], [.045, .055, .045])], .012, 2, .5, M)
    else: person('student', M, tone, C, J, a, stache=r.random() < .35, beard=r.random() < .3, glasses=r.random() < .4, look=(4, 0, r.uniform(-14, 14)))
    if seed % 2: B = m.cloth(r.choice(((.06, .09, .2), (.4, .06, .05), (.06, .06, .065)))); box('people', B, (0, .22, 1.2), (.32, .18, .44), .06, M=M); [box('people', B, (s * .11, -.14, 1.24), (.045, .04, .36), .01, M=M) for s in (-1, 1)]
    if board:
        t, c = board; Q = M @ Matrix.Translation((0, -.28, 1.92)) @ Matrix.Rotation(r.uniform(-.09, .09), 4, 'Y'); box(S, m.gloss(c, .9), (0, 0, .1), (1.0, .02, .7), .004, M=Q); words(t, m.gloss((.6, .02, .02) if sum(c) > 1.2 else (.85, .82, .74), .8), .225 if '\n' in t else .27, Q @ Matrix.Translation((0, -.015, .1)), .011); cyl(S, m.wood((.4, .26, .13)), (0, .02, -.5), (0, .02, .1), .014, n=5, M=Q)
def y2026():
    sky([(0, (.95, .9, .8)), (.12, (.82, .84, .82)), (.4, (.45, .62, .76)), (.9, (.2, .4, .62))], .95, ((-.62, -.6, .85), 5.0, (1, .92, .76), .02)); use(S); r = random.Random(12)
    ground(dust((.36, .29, .2), (.27, .22, .16), (.3, .25, .18)), lambda x, y: .02 * mn.noise(V((x * .8, y * .8, 0))), 90, -14, 200)
    for k in range(60): x = r.uniform(-75, 75); tree(r.choice(((.07, .12, .03), (.1, .15, .045), (.055, .1, .035))), x, r.uniform(50, 75), -1, r.uniform(9, 15), .85, k)
    for x, w, h in ((-38, 13, 27), (-21, 10, 34), (30, 15, 30), (47, 12, 22)): box(S, m.plaster((.45, .46, .47)), (x, 88, h / 2), (w, 10, h)); [box(S, m.gloss((.12, .17, .22), .2), (x, 82.9, 2.6 + 3.1 * j), (w * .92, .1, 1.5)) for j in range(int(h / 3.1) - 1)]
    yantra(at(2.5, 31, 0, .16))
    # Neem shade and tarpaulin over weeks of sitting in
    for x, y, h, sd in ((-13, 20, 9, 3), (17, 19, 8.5, 4)):
        with placed(at(x, y, 0)): street.tree(sd, 0, 0, h, 5200, sd)
    P = m.paint((.3, .3, .3), .4)
    for q in (-1, 1): [cyl(S, P, (-7.2 + 3.1 * q, y, 0), (-7.2 + 3.1 * q, y, 3.1), .04, n=7) for y in (12.5, 17)]
    grid(S, m.cloth((.06, .16, .42)), lambda u, v: (-10.6 + 6.8 * u, 12 + 5.5 * v, 3.15 - .35 * sin(pi * u) * sin(pi * v) + .3 * v), 20, 12, thick=.012)
    kit.FINE = .42; W, Y = (.72, .69, .6), (.7, .5, .08); says = {2: ('JUSTICE\nFOR NEET', W), 7: ('WHO SOLD\nTHE PAPER?', W), 10: ('RESIGN', (.5, .03, .03)), 14: ('OUR\nFUTURE', Y), 18: ('NO MORE\nLEAKS', W), 23: ('NTA\nFAILED', W), 26: ('RESIGN', (.5, .03, .03)), 31: ('ANSWER US', Y)}
    n = 0
    for row, (y, cnt, x0, x1) in enumerate(((2.5, 9, -4.2, 4.6), (3.7, 10, -5.0, 5.6), (5.1, 11, -6.2, 6.8), (6.8, 12, -7.4, 8.4))):
        for k in range(cnt): n += 1; x = x0 + (x1 - x0) * (k + .5 * (row % 2)) / (cnt - .5) + r.uniform(-.2, .2); student(at(x, y + r.uniform(-.3, .3), 0, r.uniform(-.3, .3)), n + 40, r.random() < .45, r.random() < .42, says.get(n))
    kit.FINE = .22
    for k in range(34): student(at(r.uniform(-10, 11), r.uniform(8.4, 14), 0, r.uniform(-.4, .4)), k + 100, r.random() < .45, r.random() < .5, None)
    for k in range(6): barricade(at(-5.4 + 2.12 * k, .9 + .12 * (k % 2), 0, .05 * ((k % 3) - 1)))
    kit.FINE = .5
    for k, (x, y, yaw) in enumerate(((-2.75, -.6, pi + .25), (2.55, -.3, pi - .3))): police(at(x, y, 0, yaw), k + 5, True, True, [((-.3, .02, 1.14), (-.2, -.24, 1.0)), ((.32, -.04, 1.2), (.3, -.26, 1.34))])
    for a, b, q, k, sd in (((4.6, 4.2, .2), (12, 9.5, 5.2), 1.7, 34, 1), ((-6.4, 5.4, .2), (-13, 10, 3.6), 1.4, 24, 2), ((1.3, 1.6, .1), (3.4, 2.6, 1.0), .5, 14, 3)): plume(a, b, .3, q, k, smoke((.86, .84, .78), .2, 0), sd)
    return {'wide': look((-.2, -5.4, 3.15), (.9, 12, 4.3), 60), 'tall': look((-.1, -6.2, 3.15), (1.6, 12, 5.0), 56)}

# ---------------------------------------------------------------- the rooftops of the old city, for the foot of the page
def roofs():
    sky([(0, (1, .78, .46)), (.1, (.92, .74, .5)), (.3, (.55, .64, .68)), (.9, (.24, .42, .58))], .75, ((-.8, -.35, .4), 4.6, (1, .74, .42), .03)); use(S); r = random.Random(9)
    ground(dust(), lambda x, y: -9, 400, -10, 400); T = ((.55, .4, .2), (.52, .3, .24), (.3, .42, .4), (.58, .5, .38), (.44, .2, .13), (.32, .4, .5), (.42, .46, .32)); G = ((.05, .2, .13), (.07, .18, .3), (.28, .08, .05))
    for row, (y, z, w0, cnt) in enumerate(((13, -4.4, 5.4, 9), (20, -3.8, 6, 11), (29, -3.2, 6.5, 14), (40, -2.4, 7, 18), (54, -1.6, 8, 22))):
        x = -w0 * cnt / 2 + r.uniform(-2, 2)
        for k in range(cnt):
            w = w0 * r.uniform(.8, 1.15); h = z + r.uniform(-1.1, 1.1) + (1.6 if k % 5 == 2 else 0); c = T[(k * 3 + row) % 7]; P = m.plaster(c); d = 6
            box(S, P, (x + w / 2, y + d / 2, (h - 9) / 2), (w - .1, d, h + 9)); [box(S, m.plaster(dark(c, .9)), (x + w / 2, y + q, h + .42), (w - .1, .14, .85)) for q in (.1, d - .1)]; [box(S, P, (x + (.1 if s < 0 else w - .2), y + d / 2, h + .42), (.14, d, .85)) for s in (-1, 1)]
            for j in range(max(1, int(w / 1.9))):
                for f in range(2): (shuttered if row < 3 else lambda X, Z, a, b, cc, yy: box(S, m.gloss((.05, .06, .07), .4), (X, yy, Z + b / 2), (a, .06, b)))(x + (j + .6) * 1.9, h - 2.6 - 3 * f, .95, 1.6, G[(k + row) % 3], y - .02)
            q = r.random()
            if q < .5: tank(x + w * r.uniform(.25, .75), y + 3, h)
            elif q < .72: box(S, m.plaster(T[(k + 2) % 7]), (x + w * .5, y + 3.6, h + 1.2), (w * .45, 2.4, 2.4)); box(S, m.gloss((.05, .06, .06), .4), (x + w * .5, y + 2.36, h + 1.05), (.8, .05, 1.8))
            if r.random() < .5 and row < 4: X = x + w * r.uniform(.2, .8); tube(S, IRON(), [(X, y + 1, h), (X, y + 1, h + 2.5)], .03, 5); [tube(S, IRON(), [(X - .7 + .1 * i, y + 1, h + 1.9 + .16 * i), (X + .7 - .1 * i, y + 1, h + 1.9 + .16 * i)], .016, 4) for i in range(4)]
            if row < 3 and r.random() < .55:                    # the day's washing
                a, b = V((x + .4, y + .8, h + 1.9)), V((x + w - .4, y + 1.0, h + 1.9)); tube(S, IRON(), [a, a.lerp(b, .5) - V((0, 0, .15)), b], .01, 4); [cyl(S, IRON(), (e.x, e.y, h), (e.x, e.y, h + 1.95), .03, n=5) for e in (a, b)]
                for i in range(int(w / .9)): t = (i + .4) / (w / .9); C = r.choice(((.65, .1, .08), (.75, .55, .1), (.7, .68, .6), (.1, .3, .5), (.6, .25, .4))); L_ = r.uniform(.7, 1.2); p = a.lerp(b, t); grid(S, m.cloth(C), lambda u, v: (p.x + .6 * u, p.y + .06 * sin(u * 8 + i) * v, p.z - .1 - L_ * v), 6, 4, thick=.01)
            x += w
    for k in range(14): a = V((r.uniform(-28, 28), r.uniform(14, 30), r.uniform(-1.5, .5))); wires(a, a + V((r.uniform(8, 16) * r.choice((-1, 1)), r.uniform(1, 8), r.uniform(-.6, .8))), 2, .5, k, .02)
    # Jama Masjid over them all: three striped domes and two minarets
    R_, W_ = m.plaster((.46, .15, .09)), m.plaster((.74, .69, .6))
    for k in range(120): w, h = r.uniform(5, 11), r.uniform(3, 12); X, Y = r.uniform(-120, 130), r.uniform(74, 190); box(S, m.plaster(dark(T[k % 7], .9)), (X, Y, h / 2 - 6), (w, 7, h + 4)) if abs(X - 15) > 21 or Y > 105 else None
    for k in range(40): tree((.12, .15, .06), r.uniform(-110, 120), r.uniform(72, 84), -7, r.uniform(6, 10), .9, k)
    with placed(at(15, 88, -2.4) @ Matrix.Scale(.62, 4)):
        box(S, R_, (0, 5, 5), (46, 10, 14)); box(S, W_, (0, -.1, 11.6), (46.4, .5, .5)); box(S, R_, (0, -1, 7.5), (13, 3, 19)); arched(m.gloss((.12, .05, .04), .9), 0, 0, 8, 14.5, -2.55, .6, .1, 16); surround(W_, 0, 0, 8, 14.5, -2.6, .6, .5, .2, 16); [cyl(S, R_, (s * 6.5, -2, 0), (s * 6.5, -2, 21), .6, .5, 10) for s in (-1, 1)]; [ball(S, W_, (s * 6.5, -2, 21.4), .8, n=10) for s in (-1, 1)]
        for x in (-19, -15, -11, 11, 15, 19): arched(m.gloss((.14, .06, .045), .9), x, 0, 2.7, 8.4, -.05, .6, .1, 12); surround(W_, x, 0, 2.7, 8.4, -.08, .6, .22, .12, 12)
        for x, q, h in ((0, 6.4, 13.5), (-13.8, 5.0, 10.6), (13.8, 5.0, 10.6)): z = 12 if x else 16; cyl(S, W_, (x, 7, z - 1), (x, 7, z + 2.2), q * .92, n=28); lk.onion(W_, (x, 7, z + 2), q, h, 28); [tube(S, m.gloss((.05, .045, .045), .6), [(x + (a * q + .04) * cos(t), 7 + (a * q + .04) * sin(t), z + 2 + b * h) for a, b in lk.ONION[:-1]], .11, 5) for t in [j * pi / 7 for j in range(14)]]
        for s in (-1, 1):
            X = s * 25.5; cyl(S, R_, (X, 1, -6), (X, 1, 31), 2.1, 1.55, 14); [box(S, W_, (X + 1.95 * (1 - .0055 * 14) * cos(t), 1 + 1.95 * sin(t), 13), (.22, .22, 34)) for t in [j * pi / 4 + .39 for j in range(8)]]
            for z in (9, 20, 31): cyl(S, R_, (X, 1, z), (X, 1, z + .9), 2.3, 2.75, 14); torus(S, W_, (X, 1, z + .95), 2.7, .14, (0, 0, 1), n=18, k=5)
            lk.use('near'); lk.chhatri(X, 1, 31.8, 1.75, W_, 1.8, 8, False); use(S)
    for k, (x, y, z, q, c, d) in enumerate(((-13, 17, 5.2, 1.0, (.7, .08, .06), (.8, .6, .1)), (-5, 24, 8.5, 1.15, (.08, .35, .45), (.75, .72, .62)), (4, 15, 3.8, .75, (.8, .5, .05), (.5, .05, .2)), (-21, 30, 9.5, 1.3, (.35, .1, .4), (.8, .6, .1)))):      # kites
        M = Matrix.Translation((x, y, z)) @ Matrix.Rotation((-.35, .3, .5, -.2)[k], 4, 'Y') @ Matrix.Scale(q, 4); prism(S, m.gloss(c, .7), [(0, -.62), (.62, 0), (0, .55), (-.62, 0)], -.01, .01, 0, M); prism(S, m.gloss(d, .7), [(0, -.62), (.3, -.3), (0, 0), (-.3, -.3)], -.025, -.012, 0, M); prism(S, m.gloss(d, .7), [(-.12, -.6), (.12, -.6), (.2, -.86), (-.2, -.86)], -.02, .0, 0, M); tube(S, m.gloss((.6, .57, .5), .7), [(x, y, z), (x * .6 + 3, y - 2, z * .45), (x * .4 + 6, y + 1, -2.5)], .012, 4)
    return {'foot': look((0, -9, 3.4), (1.5, 40, 4.4), 62)}

if __name__ == '__main__': run({'1984': y1984, '2020': y2020, '2026': y2026, 'roofs': roofs})
