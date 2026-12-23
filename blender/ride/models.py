"""What every city shares: the auto's inside, the traffic, the birds and the tunnel between two cities. Writes web/public/ride/{auto,moving,tunnel}.glb
with their pictures. Run: blender -b --factory-startup -P models.py -- auto|moving|tunnel [--fast]      (bake and write)
                          blender -b --factory-startup -P models.py -- moving|tunnel out.png          (just look)
Traffic is modelled heading +y, one kind every 8 metres along x, and lit by a plain soft sky; the web side tints it for each city."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import kit, boats, tonga, citybake as bake, auto, numpy as np
def use(set_): global S; S = set_; kit.use(set_); boats.use(set_); tonga.use(set_)
KINDS = ['erick', 'rick', 'car', 'cab', 'bus', 'bird', 'wingL', 'wingR', 'boat', 'tonga', 'leg', 'tram', 'ferry', 'kaali', 'local', 'metro', 'scooty', 'vallam']; SMALL = ('bird', 'wingL', 'wingR'); HOME = {k: i * 8. for i, k in enumerate(KINDS)}; HOME |= dict(wingL=HOME['bird'] + 1, wingR=HOME['bird'] + 2)
RUB, IRN, CHR = (.02, .02, .022), (.05, .05, .055), (.6, .6, .6)

def wheel(x, y, r, w=.1, M=None):
    s = 1 if x > 0 else -1; torus(S, m.gloss(RUB, .85), (x, y, r), r * .74, r * .27, (1, 0, 0), M=M, n=28, k=10); cyl(S, m.gloss((.5, .5, .5), .35, .6), (x - s * w * .3, y, r), (x + s * w * .3, y, r), r * .5, n=20, M=M); cyl(S, m.gloss(IRN, .5), (x, y, r), (x + s * w * .42, y, r), r * .16, n=12, M=M)
def lamps(M, x, yb, yf, z, w=.2):
    for s in (-1, 1): box(S, m.glow((1, .05, .02), 2.2), (s * x, yb, z), (w, .04, .16), .015, M=M); box(S, m.glow((1, .93, .75), 4), (s * x, yf, z - .05), (w, .04, .15), .03, M=M)
def seated(M, shirt, wrap=None, tone=(.3, .16, .09)):
    """A small still figure for a seat."""
    people.S = S; K = people.skin(tone); B = people.blob; B(m.cloth(shirt), [('l', [(0, 0, .55), (0, 0, .95)], [.16, .15]), ('l', [(-.16, 0, 1.02), (.16, 0, 1.02)], [.065, .065])] + [('l', [(s * .19, 0, 1.0), (s * .25, -.12, .78), (s * .18, -.3, .72)], [.06, .055, .05]) for s in (-1, 1)], .02, 2, .5, M)
    B(m.cloth((.14, .14, .16)), [('l', [(s * .09, 0, .52), (s * .12, -.4, .52), (s * .12, -.42, .15)], [.09, .075, .055]) for s in (-1, 1)], .02, 2, .5, M); people.head(M @ people.turn((0, -.02, 1.22), 0, 0, 0), tone, 1.12, stache=None)
def erick():
    """An e-rickshaw: open sides, a flat roof on poles, a painted tub."""
    M = at(HOME['erick']); B, Rf, Se, C = m.paint((.03, .16, .42), .3, .35), m.paint((.6, .06, .04), .3), m.cloth((.5, .05, .06)), m.gloss(CHR, .25, .9)
    box(S, m.gloss(IRN, .6), (0, -.1, .38), (1.0, 2.5, .08), .02, M=M); box(S, B, (0, -1.28, .72), (1.02, .06, .66), .03, M=M); [box(S, B, (s * .5, -.75, .62), (.05, 1.1, .44), .02, M=M) for s in (-1, 1)]
    grid(S, B, lambda u, v: ((.24 + .22 * v) * (2 * u - 1), 1.3 - .28 * abs(2 * u - 1) ** 2 - .12 * v, .42 + .72 * v), 18, 8, M, thick=.03); grid(S, m.glass(), lambda u, v: (.46 * (2 * u - 1), 1.16 - .22 * abs(2 * u - 1) ** 2 - .1 * v, 1.16 + .58 * v), 14, 4, M)
    box(S, Rf, (0, -.12, 1.84), (1.14, 2.6, .09), .04, seg=3, M=M); box(S, m.gloss((.75, .6, .1), .4), (0, -1.44, 1.80), (1.1, .02, .13), .005, M=M)
    for y in (-1.25, -.3, .55): [tube(S, C, [(s * .5, y, .4), (s * .52, y, 1.82)], .018, 8, M) for s in (-1, 1)]
    for y in (-.95, .1): box(S, Se, (0, y, .66), (.94, .4, .13), .04, seg=3, M=M); box(S, Se, (0, y - (.2 if y < 0 else -.2), .92), (.94, .08, .4), .03, seg=3, M=M)
    for k in range(17): cyl(S, m.cloth([(.8, .5, .05), (.05, .3, .12), (.7, .7, .65)][k % 3]), M @ V((-.52 + k * .065, -1.44, 1.73)), M @ V((-.52 + k * .065, -1.44, 1.64)), .008, .02, 6)
    [wheel(s * .47, -.85, .26, M=M) for s in (-1, 1)]; wheel(.001, 1.12, .26, M=M); lamps(M, .4, -1.32, 1.27, .72, .14); box(S, m.gloss((.8, .75, .2), .5), (0, -1.315, .5), (.4, .01, .11), 0, M=M)
    seated(M @ at(0, .52, .12, pi), (.55, .5, .42)); seated(M @ at(-.2, -.95, .1, pi), (.6, .12, .2), tone=(.33, .18, .1)); seated(M @ at(.24, -.95, .1, pi), (.12, .25, .45))
def rick():
    with placed(at(HOME['rick'], 0, 0, pi / 2) @ Matrix.Rotation(pi, 4, 'Z')): street.rickshaw((0, 0, 0), 0)
    adopt('props'); M = at(HOME['rick']); lamps(M, .5, -1.38, 1.0, .72, .12); seated(M @ at(0, .45, .15, pi), (.5, .42, .2))
def saloon(name, body, taxi):
    """A small old saloon car."""
    M = at(HOME[name]); C, G, K, Ch = m.gloss(body, .16), m.glass(), m.gloss(RUB, .5), m.gloss(CHR, .15, .95); hw = lambda y: .76 - .05 * abs(y / 2) ** 3
    top = np.interp; ys = [-2.02, -1.95, -1.3, -.95, -.35, .35, .8, 1.0, 1.75, 1.98, 2.03]; zs = [.72, .9, .98, 1.36, 1.46, 1.44, 1.1, .98, .9, .74, .6]
    def skin(u, v):
        y = -2.02 + 4.05 * u; t = float(top(y, ys, zs)); a = v * pi; w = hw(y); up = sin(a) ** .45; x = w * math.copysign(abs(cos(a)) ** .42, cos(a)); z = .34 + (t - .34) * up; x *= 1 - .2 * max(0, (z - .95) / .5); return (x, y, z)
    grid(S, C, skin, 60, 30, M); box(S, K, (0, 0, .3), (1.4, 3.8, .14), .04, M=M)
    for s in (-1, 1):
        prism(S, G, [(-1.12, 1.0), (.68, 1.0), (.3, 1.36), (-.82, 1.38)], s * .665 - .012, s * .665 + .012, 0, M @ Matrix.Rotation(pi / 2, 4, 'Z') @ Matrix.Scale(-1, 4, (0, 1, 0))); box(S, C, (s * .672, -.2, 1.18), (.03, .07, .4), 0, M=M)
        [wheel(s * .72, y, .3, .16, M) for y in (-1.25, 1.25)]; box(S, Ch, (s * .765, 0, .66), (.012, 3.0, .025), .004, M=M); box(S, K, (s * .84, .72, 1.02), (.16, .06, .1), .02, M=M); box(S, Ch, (s * .765, -.38, .86), (.02, .13, .025), .005, M=M)
    box(S, G, (0, -1.13, 1.18), (1.12, .03, .34), .02, (-.75, 0, 0), M); box(S, G, (0, .60, 1.22), (1.14, .03, .36), .02, (.92, 0, 0), M)
    for y in (-2.05, 2.05): box(S, Ch, (0, y, .46), (1.42, .09, .1), .03, M=M)
    lamps(M, .54, -2.03, 2.04, .7, .22); box(S, m.gloss((.75, .73, .65), .5), (0, -2.045, .62), (.42, .015, .1), 0, M=M)
    if taxi: box(S, m.glow((1, .85, .5), 1.2), (0, -.1, 1.53), (.42, .16, .12), .03, M=M)
    seated(M @ at(-.32, .1, .12, pi), (.5, .48, .4)) if taxi else None
def bus():
    M = at(HOME['bus']); B, W_, G, K = m.paint((.5, .035, .03), .22, .35), m.paint((.68, .62, .5), .25, .4), m.glass(), m.gloss(RUB, .6)
    box(S, B, (0, 0, 1.15), (2.36, 8.8, 1.3), .1, seg=3, M=M); box(S, W_, (0, 0, 2.86), (2.3, 8.7, .42), .12, seg=3, M=M); box(S, K, (0, 0, 2.2), (2.2, 8.6, .95), .02, M=M); box(S, W_, (0, 0, 1.62), (2.39, 8.82, .1), .02, M=M)
    for s in (-1, 1):
        for k in range(7): box(S, G, (s * 1.12, -3.65 + k * 1.2, 2.2), (.04, 1.02, .8), .03, M=M); box(S, W_, (s * 1.13, -4.25 + k * 1.2, 2.2), (.07, .14, .95), .01, M=M); k % 2 or tube(S, IRON(), [(s * 1.15, -4.15 + k * 1.2, 2.05), (s * 1.15, -3.15 + k * 1.2, 2.05)], .014, 5, M)
        [wheel(s * 1.05, y, .47, .24, M) for y in (-2.7, 2.9)]; tube(S, m.gloss(CHR, .3, .9), [(s * .8, -4.44, .8), (s * .8, -4.5, 1.9), (s * .8, -4.44, 2.95)], .02, 6, M)
    box(S, G, (0, -4.4, 2.25), (1.7, .05, .75), .04, M=M); box(S, G, (0, 4.4, 2.15), (2.1, .05, 1.1), .04, M=M); box(S, m.gloss((.02, .02, .02), .4), (0, -4.39, 2.88), (1.5, .05, .26), .02, M=M); box(S, m.glow((1, .5, .08), 1.6), (0, -4.42, 2.88), (1.15, .01, .1), 0, M=M)
    lamps(M, .95, -4.42, 4.42, 1.0, .24); box(S, K, (0, -4.45, .55), (2.3, .12, .22), .04, M=M); box(S, m.gloss((.75, .73, .65), .5), (0, -4.46, .85), (.5, .015, .13), 0, M=M)
def tram():
    """A Calcutta tram: cream over blue, one round lamp in the middle, a lit board over the driver."""
    M = at(HOME['tram']); B, W_, K, Y = m.paint((.035, .16, .36), .25, .35), m.paint((.68, .62, .48), .2, .4), m.gloss(RUB, .6), m.gloss((.75, .5, .06), .4); L, H_ = m.glow((1, .74, .42), 2.2), 1.04
    out = lambda y, k=1.: H_ * k * (1 - .32 * max(0, (abs(y) - 3.7) / 1.0) ** 2); ys = [-4.7 + 9.4 * k / 40 for k in range(41)]
    ring = lambda u, z, k=1.: (lambda a: ((out(a[1], k) if a[0] > 0 else -out(a[1], k)) * min(1, abs(a[0])), a[1], z))(((1, -4.7 + 9.4 * u * 2) if u < .5 else (-1, 4.7 - 9.4 * (u - .5) * 2)))
    for mat, z0, z1, k in ((B, .42, 1.42, 1.), (Y, 1.42, 1.5, 1.015), (W_, 1.5, 1.66, 1.), (L, 1.66, 2.42, .97), (W_, 2.42, 2.86, 1.)): grid(S, mat, lambda u, v: ring(u, z0 + (z1 - z0) * v, k), 80, 2, M); [box(S, mat, (0, s * 4.7, (z0 + z1) / 2), (2 * out(4.7, k), .05, z1 - z0), M=M) for s in (-1, 1)]
    for s in (-1, 1): [box(S, W_, (s * out(y), y, 2.04), (.05, .1, .8), M=M) for y in [-4.1 + k * .82 for k in range(11)]]; [ball(S, m.cloth(BRIGHT[(k * 3) % 8]), (s * .8, -3.6 + k * 1.05 + .2 * s, 1.72), .2, (.7, 1, .9), M, 8) for k in range(7)]; [ball(S, people.skin((.3, .16, .09)), (s * .82, -3.6 + k * 1.05 + .2 * s, 1.98), .12, M=M, n=8) for k in range(7)]
    grid(S, W_, lambda u, v: (out(-4.8 + 9.6 * u) * 1.03 * (2 * v - 1), -4.8 + 9.6 * u, 2.86 + .26 * (1 - abs(2 * v - 1) ** 2.4)), 24, 10, M); box(S, W_, (0, 0, 3.16), (.8, 6.4, .16), .04, M=M)
    for s in (-1, 1): [box(S, W_, (x, s * 4.73, 2.04), (.07, .04, .8), M=M) for x in (-.68, -.24, .24, .68)]
    box(S, K, (0, 4.76, 2.66), (1.25, .06, .32), .01, M=M); box(S, m.glow((1, .62, .16), 3.2), (0, 4.8, 2.66), (1.1, .01, .2), M=M); torus(S, m.gloss(CHR, .15, .95), (0, 4.75, 1.08), .17, .03, (0, 1, 0), M, 20, 6); cyl(S, m.glow((1, .92, .75), 9), M @ V((0, 4.72, 1.08)), M @ V((0, 4.77, 1.08)), .155, n=18)
    box(S, K, (0, 0, .34), (1.7, 7.6, .3), .03, M=M); box(S, K, (0, 4.85, .5), (1.5, .2, .16), .04, M=M); [cyl(S, K, M @ V((s * .62, y, .33)), M @ V((s * .78, y, .33)), .33, n=18) for s in (-1, 1) for y in (-2.6, -1.4, 1.4, 2.6)]
    tube(S, K, [(0, .6, 3.2), (0, -3.4, 5.4)], .03, 6, M); box(S, K, (0, .5, 3.28), (.5, 1.0, .12), .02, M=M); seated(M @ at(0, 3.9, .75, pi), (.5, .42, .24))
def standing(M, shirt, tone=(.3, .16, .09)):
    people.S = S; K = people.skin(tone); B = people.blob; B(m.cloth(shirt), [('l', [(0, 0, .95), (0, 0, 1.3)], [.15, .15]), ('l', [(-.17, 0, 1.37), (.17, 0, 1.37)], [.065, .065]), ('l', [(.19, 0, 1.36), (.34, -.08, 1.62), (.3, -.1, 1.9)], [.055, .045, .04]), ('l', [(-.19, 0, 1.36), (-.25, -.04, 1.1), (-.22, -.14, .92)], [.055, .045, .04])], .055, 2, .5, M); B(m.cloth((.13, .13, .16)), [('l', [(s * .09, 0, .9), (s * .1, 0, .08)], [.095, .065]) for s in (-1, 1)], .055, 2, .5, M); ball(S, K, (0, -.02, 1.57), .115, (.9, 1, 1.12), M, 9); ball(S, m.cloth((.015, .012, .01)), (0, .015, 1.62), .115, (.95, 1, .95), M, 8)
def kaali():
    """The black and yellow taxi of Bombay: yellow above the windows' sill, black below, a rack on the roof."""
    saloon('kaali', (.022, .022, .024), True); M = at(HOME['kaali']); Y = m.gloss((.78, .5, .03), .16); K = m.gloss(IRN, .5); ys = [-.95, -.35, .35, .8]; zs = [1.375, 1.475, 1.455, 1.13]
    grid(S, Y, lambda u, v: ((lambda y: (.615 * (2 * u - 1), y, float(np.interp(y, ys, zs)) + .012 - .05 * abs(2 * u - 1) ** 4))(-.92 + 1.3 * v)), 12, 12, M)
    for s in (-1, 1): tube(S, Y, [(s * .69, -1.16, 1.0), (s * .66, -.84, 1.38), (s * .64, -.3, 1.43), (s * .65, .3, 1.4), (s * .69, .74, 1.0)], .04, 8, M); box(S, Y, (s * .69, -.2, 1.18), (.03, .09, .42), .01, M=M)
    tube(S, Y, [(-.62, .34, 1.4), (0, .36, 1.42), (.62, .34, 1.4)], .035, 8, M)
    for s in (-1, 1): [tube(S, K, [(s * .42, y, 1.45), (s * .42, y, 1.6)], .012, 5, M) for y in (-.7, -.3, .1)]; tube(S, K, [(s * .42, -.75, 1.6), (s * .42, .2, 1.6)], .014, 5, M)
    [tube(S, K, [(-.42, y, 1.6), (.42, y, 1.6)], .012, 5, M) for y in (-.7, -.45, -.2, .05)]; box(S, m.wood((.25, .12, .06)), (-.1, -.42, 1.7), (.5, .36, .18), .03, M=M); box(S, m.cloth((.1, .22, .42)), (.24, -.05, 1.68), (.28, .3, .14), .05, M=M)
def local():
    """One coach of a Mumbai local with a driver's face, white and violet, its doors open and people in them. Coupled, it makes the whole train."""
    M = at(HOME['local']); W_, P_, K, G = m.paint((.58, .57, .54), .3, .45), m.paint((.17, .045, .27), .3, .4), m.gloss(RUB, .6), m.gloss((.5, .5, .5), .3, .8); L, In = m.glow((1, .84, .58), 1.5), m.glow((1, .8, .52), .85); H_, D = 1.52, (-4.5, 0, 4.5); r = random.Random(3)
    spans = [(-6.8, -5.2), (-3.8, -.7), (.7, 3.8), (5.2, 6.8)]
    for s in (-1, 1):
        for a, b in spans:
            for mat, z0, z1 in ((P_, .5, 1.12), (W_, 1.12, 1.42), (W_, 2.2, 2.62), (P_, 2.62, 2.84)): box(S, mat, (s * H_, (a + b) / 2, (z0 + z1) / 2), (.08, b - a, z1 - z0), M=M)
            box(S, L, (s * (H_ - .04), (a + b) / 2, 1.81), (.02, b - a, .8), M=M); n = max(1, round((b - a) / 1.03)); [box(S, W_, (s * H_, a + (b - a) * k / n, 1.81), (.09, .16, .8), M=M) for k in range(n + 1)]; [box(S, G, (s * (H_ + .02), (a + b) / 2, z), (.02, b - a, .025), M=M) for z in (1.6, 1.78, 1.96)]
            [ball(S, people.skin((.3, .16, .09)), (s * 1.44, a + (b - a) * (k + .5) / n, 1.66), .13, M=M, n=8) for k in range(n)]
        for y in D:
            box(S, In, (s * 1.0, y, 1.65), (.02, 1.5, 2.2), M=M); [box(S, W_, (s * 1.27, y + e * .72, 1.65), (.55, .05, 2.3), M=M) for e in (-1, 1)]; box(S, K, (s * 1.3, y, .54), (.5, 1.4, .08), M=M); box(S, P_, (s * H_, y, 2.74), (.08, 1.45, .24), M=M); cyl(S, G, M @ V((s * 1.5, y, .55)), M @ V((s * 1.5, y, 2.65)), .022, n=6)
            for q in (-.36, .32): standing(M @ at(s * 1.32, y + q, .56, s * pi / 2) @ Matrix.Scale(.98, 4), BRIGHT[r.randrange(8)] if r.random() < .6 else (.6, .58, .52))
    grid(S, W_, lambda u, v: (1.56 * (2 * u - 1), -6.8 + 13.6 * v, 2.84 + .42 * (1 - abs(2 * u - 1) ** 2.6)), 18, 2, M); [box(S, m.gloss((.4, .4, .4), .4, .5), (0, y, 3.3), (1.1, 1.5, .18), .04, M=M) for y in (-3.2, 3.2)]
    grid(S, W_, lambda u, v: (1.54 * (2 * u - 1), 6.8 + .28 * (1 - (2 * u - 1) ** 2), .5 + 2.6 * v), 14, 3, M); grid(S, P_, lambda u, v: (1.55 * (2 * u - 1), 6.81 + .28 * (1 - (2 * u - 1) ** 2), .5 + .62 * v), 14, 2, M); grid(S, m.gloss((.75, .5, .03), .4), lambda u, v: (1.55 * (2 * u - 1), 6.82 + .28 * (1 - (2 * u - 1) ** 2), 1.12 + .2 * v), 14, 2, M); [grid(S, m.glass(), lambda u, v: (s * .74 + .5 * (2 * u - 1), 6.84 + .28 * (1 - (s * .74 + .5 * (2 * u - 1)) ** 2 / 2.4), 1.65 + .75 * v), 6, 2, M) for s in (-1, 1)]
    box(S, K, (0, 7.04, 2.72), (1.6, .14, .34), .02, M=M); box(S, m.glow((1, .5, .08), 3), (0, 7.12, 2.72), (1.3, .01, .2), M=M); [cyl(S, m.glow((1, .94, .8), 9), M @ V((s * .95, 6.95, 1.42)), M @ V((s * .95, 7.0, 1.42)), .13, n=14) for s in (-1, 1)]; grid(S, W_, lambda u, v: (1.54 * (2 * u - 1), -6.8, .5 + 2.6 * v), 2, 2, M)
    box(S, K, (0, 0, .4), (2.3, 12.8, .24), M=M); box(S, K, (0, 7.05, .5), (2.4, .3, .2), .04, M=M); [cyl(S, K, M @ V((s * .68, y, .38)), M @ V((s * .84, y, .38)), .42, n=18) for s in (-1, 1) for y in (-5, -3.4, 3.4, 5)]
    tube(S, K, [(0, 1.2, 3.35), (0, .1, 4.3), (0, .9, 5.35)], .03, 5, M); box(S, K, (0, .9, 5.38), (1.3, .08, .05), M=M)
def metro():
    """One coach of the metro, silver and violet, with a driver's face."""
    M = at(HOME['metro']); W_, P_, K = m.gloss((.5, .51, .53), .25, .8), m.paint((.3, .05, .45), .15, .3), m.gloss(RUB, .5); L = m.glow((.92, .96, 1), 1.5); H_, R_ = 1.45, random.Random(5)
    for s in (-1, 1):
        for mat, z0, z1 in ((W_, .5, 1.3), (P_, 1.3, 1.55), (L, 1.55, 2.5), (P_, 2.5, 2.62), (W_, 2.62, 3.0)): box(S, mat, (s * (H_ - (.03 if mat is L else 0)), 0, (z0 + z1) / 2), (.08, 13.6, z1 - z0), M=M)
        for y in (-4.9, -1.65, 1.65, 4.9): box(S, W_, (s * (H_ + .01), y, 1.72), (.08, 1.5, 2.4), .02, M=M); [box(S, L, (s * (H_ + .055), y + e * .36, 2.0), (.01, .5, .95), M=M) for e in (-1, 1)]; box(S, K, (s * (H_ + .055), y, 1.72), (.012, .03, 2.3), M=M)
        for k in range(12): y = -6.3 + k * 1.14; box(S, m.cloth(BRIGHT[R_.randrange(8)]), (s * 1.38, y, 1.62), (.05, .36, .3), .05, M=M); ball(S, people.skin((.3, .16, .09)), (s * 1.38, y, 1.93), .12, (.5, 1, 1.1), M, 7)
    grid(S, W_, lambda u, v: (1.49 * (2 * u - 1), -6.8 + 13.6 * v, 3.0 + .36 * (1 - abs(2 * u - 1) ** 3)), 16, 2, M); [box(S, W_, (0, y, 3.42), (1.5, 2.4, .2), .06, M=M) for y in (-3.4, 3.4)]
    f = lambda a, z0, z1, e=0.: grid(S, a, lambda u, v: (1.49 * (2 * u - 1), 6.8 + e + (.75 - .5 * v * (z1 - z0) / 2.5 - .5 * (z0 - .5) / 2.5) * (1 - abs(2 * u - 1) ** 2.6), z0 + (z1 - z0) * v), 16, 3, M)
    f(P_, .5, 1.3); f(W_, 1.3, 1.6); f(K, 1.6, 2.7, .01); f(W_, 2.7, 3.2); box(S, m.glow((1, .5, .08), 3), (0, 7.32, 2.6), (1.1, .02, .16), M=M); [box(S, m.glow((1, .96, .86), 8), (s * .95, 7.32, 1.42), (.4, .05, .1), .02, M=M) for s in (-1, 1)]; box(S, W_, (0, -6.82, 1.8), (2.9, .04, 2.5), M=M); box(S, K, (0, 0, .4), (2.2, 12.8, .24), M=M)
def scooty():
    """A delivery rider, a box as big as himself behind him."""
    M = at(HOME['scooty']); B, K, Bx = m.gloss((.6, .62, .6), .2), m.gloss(RUB, .5), m.paint((.02, .42, .34), .1, .4); [wheel(.001, y, .25, .12, M) for y in (-.62, .62)]
    box(S, B, (0, -.42, .52), (.34, .72, .34), .1, seg=3, M=M); box(S, K, (0, -.3, .74), (.3, .72, .1), .04, M=M); box(S, B, (0, .12, .3), (.32, .5, .08), .03, M=M); box(S, B, (0, .46, .62), (.4, .1, .62), .05, (.25, 0, 0), M); tube(S, K, [(-.33, .36, 1.0), (0, .44, 1.02), (.33, .36, 1.0)], .02, 6, M); box(S, B, (0, .46, .98), (.26, .2, .18), .06, M=M); box(S, m.glow((1, .93, .75), 4), (0, .57, .98), (.14, .02, .1), M=M); box(S, m.glow((1, .05, .02), 2.2), (0, -.8, .62), (.2, .03, .08), M=M)
    box(S, Bx, (0, -.62, 1.14), (.5, .46, .52), .03, M=M); box(S, m.gloss((.7, .7, .66), .4), (0, -.856, 1.18), (.3, .01, .16), M=M); people.S = S; Q = M @ Matrix.Rotation(pi, 4, 'Z'); C = m.cloth((.02, .3, .26)); Kn = people.skin((.3, .16, .09))
    people.blob(C, [('l', [(0, .1, .86), (0, .04, 1.3)], [.15, .15]), ('l', [(-.16, .04, 1.34), (.16, .04, 1.34)], [.065, .065])] + [('l', [(s * .19, .03, 1.33), (s * .27, -.14, 1.12), (s * .3, -.34, 1.04)], [.055, .05, .04]) for s in (-1, 1)], .045, 2, .5, Q); people.blob(m.cloth((.12, .13, .18)), [('l', [(s * .08, .1, .84), (s * .15, -.26, .78), (s * .12, -.2, .36)], [.09, .075, .055]) for s in (-1, 1)], .045, 2, .5, Q)
    ball(S, m.gloss((.6, .05, .04), .12), (0, .02, 1.6), .15, (.95, 1.08, 1), Q, 12); box(S, m.gloss((.02, .02, .025), .08), (0, -.115, 1.59), (.2, .08, .1), .03, M=Q); cyl(S, Kn, Q @ V((0, .04, 1.38)), Q @ V((0, .03, 1.48)), .05, n=7)
def vallam():
    """A fishing boat of Kanyakumari with two men and their nets."""
    import kanyakumari as kk; kk.S = S; M = at(HOME['vallam']); kk.vallam(M @ Matrix.Translation((0, 0, -.38)), (.05, .2, .42), (.65, .12, .05)); standing(M @ at(.1, -1.5, .1, pi), (.6, .56, .5), (.2, .1, .06)); standing(M @ at(-.1, 1.3, .1, pi - .3), (.6, .2, .05), (.22, .12, .07)); people.S = S
    ball(S, m.cloth((.12, .3, .36)), (0, 0, .32), .5, (1, 1.4, .5), M, 12); cyl(S, m.wood((.3, .18, .09)), M @ V((.42, -1.9, -.3)), M @ V((.3, -1.4, 2.6)), .025, n=5); grid(S, m.cloth((.62, .22, .03)), lambda u, v: (.02, -.35 + .62 * u, 1.75 + .42 * v + .04 * sin(u * 5)), 5, 2, M); cyl(S, m.wood((.3, .18, .09)), M @ V((0, .27, 0)), M @ V((0, .27, 2.3)), .025, n=5)
def horse_cart():
    M = at(HOME['tonga']); tonga.tonga(M, False); seated(M @ at(0, -.92, .72, pi), (.6, .56, .46)); seated(M @ at(-.24, -1.76, .72), (.55, .08, .2), tone=(.33, .18, .1)); seated(M @ at(.24, -1.76, .72), (.1, .3, .28))
def bird():
    """A pigeon in three pieces, so that its wings can beat about their roots."""
    M = at(HOME['bird'], 0, 1); g, d, n_ = m.gloss((.23, .25, .29), .6), m.gloss((.1, .11, .14), .6), m.gloss((.05, .16, .13), .3, .4); people.S = S
    people.blob(g, [('l', [(0, -.1, 0), (0, .03, .005)], [.045, .055])], .008, 3, .5, M); people.blob(n_, [('l', [(0, .06, .015), (0, .12, .04)], [.036, .03])], .007, 3, .5, M); grid(S, d, lambda u, v: ((.03 + .05 * v) * (2 * u - 1), -.12 - .11 * v, .0), 4, 2, M, thick=.006); cyl(S, d, M @ V((0, .145, .04)), M @ V((0, .175, .034)), .008, .002, 6)
def wing(side):
    M = at(HOME['wingL' if side < 0 else 'wingR'], 0, 1); g, d = m.gloss((.3, .32, .37), .6), m.gloss((.08, .09, .11), .6); chord = lambda v: .12 * (1 - v ** 2.4) + .02
    grid(S, g, lambda u, v: (side * .30 * v, .05 - .05 * v * v - chord(v) * u * .62, .0), 5, 8, M, thick=.006); grid(S, d, lambda u, v: (side * .30 * v, .05 - .05 * v * v - chord(v) * (.62 + .45 * u), -.002), 5, 8, M, thick=.004)

def tunnel():
    """Twelve metres of tunnel, made to be repeated. x 0 is the middle of the road; the mouth is a separate part."""
    use('tunnel'); L = 12; W, H = 4.7, 4.45; C, T = m.concrete(.46), tiles((.52, .48, .38), (.44, .40, .31), 2.6, .3); r = random.Random(4)
    prof = [(W, 0), (W, 3.0)] + [(W * cos(a) ** .7 if a < 1.55 else 0, 3.0 + (H - 3.0) * sin(a)) for a in [k * pi / 20 for k in range(1, 11)]]; prof += [(-x, z) for x, z in prof[-2::-1]]
    grid(S, C, lambda u, v: (prof[round(u * (len(prof) - 1))][0], L * v, prof[round(u * (len(prof) - 1))][1]), len(prof) - 1, 6); grid(S, tar(), lambda u, v: (-3.64 + 7.28 * u, L * v, .02 * (1 - (2 * u - 1) ** 2)), 4, 6)
    for k in range(2): grid(S, m.paint((.62, .6, .54), .5, .8), lambda u, v: (-.07 + .14 * u, 1.7 + k * 6 + 2.6 * v, .027), 1, 1)
    for s in (-1, 1):
        box(S, C, (s * 4.2, L / 2, .1), (1.12, L, .24), 0); grid(S, m.paint((.62, .6, .54), .6, .8), lambda u, v: (s * 3.35 - .05 + .1 * u, L * v, .022), 1, 2)
        box(S, T, (s * (W - .03), L / 2, 1.5), (.05, L, 2.3), 0); box(S, m.paint((.62, .42, .03), .4), (s * (W - .06), L / 2, .42), (.06, L, .16), 0); box(S, m.concrete(.25), (s * (W - .07), L / 2, 2.72), (.12, L, .12), 0)
        # A painted wall: suns, kites, hills, birds and waves in old poster colours
        P = lambda c: m.paint(c, .3, .7); X = s * (W - .062); fc = at(X, 0, 0, -s * pi / 2) if s > 0 else at(X, 0, 0, pi / 2); y0 = lambda y: (-y if s > 0 else y)
        def shape_(c, pts, d=.0): prism(S, P(c), [(p[0], p[1]) for p in pts], -.006 - d, -.002 - d, 0, fc)
        for k in range(4):
            c0 = y0(1.5 + 3 * k); col = [(.55, .1, .06), (.05, .26, .32), (.62, .4, .06), (.1, .22, .12)][(k + (s > 0) * 2) % 4]; shape_(col, [(c0 - 1.42, .62), (c0 + 1.42, .62), (c0 + 1.42, 2.55), (c0 - 1.42, 2.55)])
            kind = (k + (s > 0)) % 4; cr = (.72, .62, .42); rd = (.7, .2, .06); yl = (.78, .5, .06)
            if kind == 0:   # sun over hills
                shape_(yl, [(c0 + .55 * cos(a), 1.55 + .55 * sin(a)) for a in [j * pi / 12 for j in range(24)]], .006); [shape_(yl, [(c0 + .62 * cos(a - .07), 1.55 + .62 * sin(a - .07)), (c0 + .9 * cos(a), 1.55 + .9 * sin(a)), (c0 + .62 * cos(a + .07), 1.55 + .62 * sin(a + .07))], .006) for a in [j * pi / 8 for j in range(16)]]; shape_((.06, .2, .16), [(c0 - 1.42, .62), (c0 + 1.42, .62), (c0 + 1.42, 1.0), (c0 + .8, 1.4), (c0 + .1, .95), (c0 - .6, 1.5), (c0 - 1.42, .95)], .012)
            elif kind == 1:   # kites
                for dx, z, q, c in ((-.7, 1.9, .36, yl), (.1, 1.35, .44, cr), (.85, 1.95, .32, rd)): shape_(c, [(c0 + dx, z - q), (c0 + dx + q * .8, z), (c0 + dx, z + q), (c0 + dx - q * .8, z)], .006); shape_((.08, .08, .1), [(c0 + dx, z - q), (c0 + dx + q * .4, z - q * .5), (c0 + dx, z), (c0 + dx - q * .4, z - q * .5)], .012)
            elif kind == 2:   # waves
                for j, c in enumerate((cr, (.05, .3, .45), rd)): shape_(c, [(c0 - 1.42, .62)] + [(c0 + 1.42, .62)] + [(c0 + 1.42 - 2.84 * i / 24, 1.95 - j * .42 + .13 * sin(i * 1.1 + j)) for i in range(25)], .006 * (j + 1))
            else:   # a kolam of dots and rings
                for a in range(8): q = a * pi / 4; shape_([cr, yl][a % 2], [(c0 + .55 * cos(q) + .22 * cos(t), 1.58 + .55 * sin(q) + .22 * sin(t)) for t in [i * pi / 8 for i in range(16)]], .006); shape_(rd, [(c0 + .86 * cos(q + .39) + .07 * cos(t), 1.58 + .86 * sin(q + .39) + .07 * sin(t)) for t in [i * pi / 5 for i in range(10)]], .006)
                shape_(rd, [(c0 + .24 * cos(t), 1.58 + .24 * sin(t)) for t in [i * pi / 8 for i in range(16)]], .012)
        for y in (3, 9):   # lamps high on the walls
            box(S, IRON(), (s * 4.2, y, 3.62), (.16, 1.5, .1), .01, (0, s * .6, 0)); box(S, m.glow((1, .74, .42), 60), (s * 4.14, y, 3.56), (.1, 1.35, .02), 0, (0, s * .6, 0))
        tube(S, m.gloss((.03, .03, .03), .6), [(s * 4.58, L * k / 8, 3.06 - .03 * (k % 2)) for k in range(9)], .03, 6); tube(S, m.paint((.3, .3, .28), .4), [(s * 4.5, 0, 3.24), (s * 4.5, L, 3.24)], .05, 8)
def build(which):
    kit.SHEET = ('delhi', 3692)
    if which == 'tunnel': return tunnel()
    for k, f in dict(erick=erick, rick=rick, car=lambda: saloon('car', (.62, .62, .6), False), cab=lambda: saloon('cab', (.75, .42, .015), True), bus=bus, bird=bird, wingL=lambda: wing(-1), wingR=lambda: wing(1), boat=lambda: boats.shikara(at(HOME['boat']), rower=True), tonga=horse_cart, leg=lambda: tonga.leg(at(HOME['leg'])), tram=tram, ferry=lambda: boats.ferry(at(HOME['ferry'])), kaali=kaali, local=local, metro=metro, scooty=scooty, vallam=vallam).items(): use(k); f()
def scene(which):
    bpy.ops.wm.read_factory_settings(use_empty=True); m._cache.clear(); group.clear(); people.RIG.clear(); R.seed(7); street.MODE = 'night'; w = bpy.data.worlds.new('w'); sc = bpy.context.scene; sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; build(which); finish(); sc.view_settings.view_transform = 'AgX'
    if which == 'tunnel': b.inputs[0].default_value = (1, .8, .6, 1); b.inputs[1].default_value = .05; sc.view_settings.exposure = .8
    else:
        b.inputs[0].default_value = (.85, .9, 1, 1); b.inputs[1].default_value = .85; o, d = street.light('SUN', (0, 0, 9), 1.6, (1, .95, .86)); d.angle = .4; o.rotation_euler = (.5, .25, 0); sc.view_settings.exposure = .5
        g = add(auto.geo_plane(), m.gloss((.12, .12, .12), .9), 'ground'); g.data.transform(Matrix.Scale(6, 4)); sc.collection.objects.link(g)
    return sc
def copies():
    """More tunnel at both ends, for the light only."""
    src = list(group['tunnel'])
    for y in (-12, 12):
        for o in src: c = o.copy(); c.location.y = y; bpy.context.scene.collection.objects.link(c)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]
    if len(a) > 1 and a[1].endswith('.png'):
        sc = scene(which); street.camera(); cam = sc.camera; street.cycles(32); cam.data.angle = math.radians(70 if which == 'tunnel' else 40); sc.render.resolution_x, sc.render.resolution_y = (900, 520) if which == 'tunnel' else (1600, 520)
        if which == 'tunnel': copies(); cam.location = (-1.16, -8, 1.62); cam.rotation_euler = (pi / 2, 0, 0)
        else: p = V((14, -11, 3)); cam.location = p; cam.rotation_euler = (V((16, 0, .9)) - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(105)
        sc.render.filepath = a[1]; bpy.ops.render.render(write_still=True); sys.exit()
    if which == 'auto':
        sc = auto.scene(); street.camera(); sc.camera.location = (.29, -.02, 1.62); bake.ready(96)
        cams = [V((x, y, 1.62 + z)) for x, y, z in ((.29, -.02, 0), (.24, -.02, .02), (.34, -.02, .02), (.34, .24, .01), (.39, .5, .02))]; parts = list(auto.PIVOT); o = bake.join({k: group.pop(k) for k in parts}, 'auto', False); me = o.data
        n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); me.attributes.new('dens', 'FLOAT', 'POINT').data.foreach_set('value', (1 / np.maximum(np.minimum(np.linalg.norm(co - np.float32(cams[0]), axis=1), np.linalg.norm(co - np.float32(cams[-1]), axis=1) * 1.2), .55)).astype(np.float32))
        # Kept if any eye sees it, looking any way but back. Parts that swing do not hide what is behind them
        c = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('center', c); no = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('normal', no); c, no = c.reshape(-1, 3), no.reshape(-1, 3); ok = np.zeros(len(me.polygons), bool)
        for k in cams: ok |= ((np.array(k) - c) * no).sum(1) > -.002
        ok &= c[:, 1] > -.25; pt = np.empty(n, np.int32); me.attributes['part'].data.foreach_get('value', pt); first = np.array([p.vertices[0] for p in me.polygons]); solid = pt[first] == 0; bake.TREE = bake.BVHTree.FromPolygons([v.co for v in me.vertices], [list(p.vertices) for p, q in zip(me.polygons, solid) if q]); bake.CAMS[:] = cams; ok &= bake.seen(o); bst = np.empty(n, np.float32); me.attributes['boost'].data.foreach_get('value', bst); d_ = np.empty(n, np.float32); me.attributes['dens'].data.foreach_get('value', d_); me.attributes['dens'].data.foreach_set('value', d_ * bst); bake.log('keeps', int(ok.sum()), 'of', len(ok)); bake.unwrap(o, ok)
        for kind in auto.LIGHTS: auto.light(kind); bake.pictures(bake.light_picture(o, 2048), f'auto_{kind}')
        for i, k in enumerate(parts): bake.shape(k, o, ok, i, auto.PIVOT[k])
    else:
        sc = scene(which); street.camera(); sc.camera.location = (-1.16, -4, 1.62) if which == 'tunnel' else (20, -20, 4); bake.ready(96)
        if which == 'tunnel': copies()
        parts = {k: group.pop(k) for k in (['tunnel'] if which == 'tunnel' else KINDS)}; o = bake.join(parts, which, False); n = len(o.data.vertices); o.data.attributes.new('dens', 'FLOAT', 'POINT').data.foreach_set('value', np.ones(n, np.float32) * .15); ok = np.ones(len(o.data.polygons), bool)
        if which == 'moving':     # birds are small but come close; what is under a car is never seen
            pt = np.empty(n, np.int32); o.data.attributes['part'].data.foreach_get('value', pt); o.data.attributes['dens'].data.foreach_set('value', np.where((pt >= 5) & (pt < 8), .4, np.where((pt == KINDS.index('local')) | (pt == KINDS.index('metro')), .085, .15)).astype(np.float32)); no = np.empty(len(ok) * 3); o.data.polygons.foreach_get('normal', no); ce = np.empty(len(ok) * 3); o.data.polygons.foreach_get('center', ce); pf = pt[[p.vertices[0] for p in o.data.polygons]]; ok = (pf >= 5) | (no.reshape(-1, 3)[:, 2] > -.9) | (ce.reshape(-1, 3)[:, 2] > 1.5)
        bake.unwrap(o, ok); bake.pictures(bake.light_picture(o, 2048), which)
        for i, k in enumerate(parts): bake.shape(k, o, ok, i, (HOME[k], 0, 1 if k in SMALL else 0) if which == 'moving' else (0, 0, 0))
    bake.finish_file(which)
