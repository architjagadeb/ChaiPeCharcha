"""The boats of Dal Lake. A shikara also glides about, so models.py uses it too. Boats lie along y, bow at +y, water at z 0."""
from kit import *; import kit
def use(set_): global S; S = set_; kit.use(set_)
def hull(mat, L, W, D, lift, M, sharp=2.2, inner=None):
    """An open boat: L long, W wide, sides D over the water, ends lifted."""
    w = lambda t: W / 2 * max(.03, 1 - abs(2 * t - 1) ** sharp); e = lambda t: lift * abs(2 * t - 1) ** 3
    grid(S, mat, lambda u, v: ((2 * v - 1) * w(u) * (1 - .25 * (abs(2 * v - 1) < .99)), L * (u - .5), e(u) + D * abs(2 * v - 1) ** 1.6 - .12), 26, 10, M, thick=.035)
    for s in (-1, 1): tube(S, inner or mat, [(s * w(k / 20), L * (k / 20 - .5), e(k / 20) + D - .1) for k in range(21)], .03, 5, M)
def shikara(M, cloth=(.6, .08, .05), trim=(.8, .5, .06), rower=False):
    W = m.wood((.42, .24, .1)); Y = m.gloss((.78, .5, .05), .4); C, T = m.cloth(cloth), m.cloth(trim); hull(W, 9.6, 1.5, .5, .75, M, 2.4, Y)
    box(S, W, (0, -.1, .16), (1.05, 5.4, .05), M=M); box(S, m.cloth((.55, .04, .1)), (0, .15, .34), (1.05, 1.9, .24), .07, M=M, seg=3); box(S, C, (0, -.82, .66), (1.05, .22, .62), .08, M=M, seg=3)
    for x in (-.36, 0, .36): ball(S, m.cloth(BRIGHT[int(x * 5) % 8]), (x, -.62, .62), .17, (1, .6, 1), M, 10)
    for y in (-1.25, 1.35): [cyl(S, Y, M @ V((s * .6, y, .25)), M @ V((s * .6, y, 1.72)), .025, n=7) for s in (-1, 1)]
    grid(S, C, lambda u, v: (.74 * (2 * u - 1), -1.45 + 3.0 * v, 1.98 - .3 * abs(2 * u - 1) ** 2 + .03 * sin(v * 9)), 12, 10, M, thick=.02)
    for s in (-1, 1): grid(S, T, lambda u, v: (s * .75, -1.45 + 3.0 * u, 1.69 - .2 * v * (.6 + .4 * abs(sin(u * 30)))), 40, 2, M, thick=.01)
    for y in (-1.46, 1.56): grid(S, T, lambda u, v: (.75 * (2 * u - 1), y, 1.99 - .3 * abs(2 * u - 1) ** 2 - .2 * v * (.6 + .4 * abs(sin(u * 16)))), 24, 2, M, thick=.01)
    # He sits at the stern with a heart-shaped paddle
    if rower:
        T_ = M @ at(0, -3.1, .1, pi); people.S = S; K = people.skin((.36, .2, .12)); B = people.blob; B(m.cloth((.2, .14, .1)), [('b', (0, -.05, .3), .3, (1.1, 1.1, .8)), ('l', [(0, 0, .4), (0, -.04, .92)], [.23, .17]), ('l', [(-.18, -.03, .95), (.18, -.03, .95)], [.09, .09]), ('l', [(-.22, -.04, .93), (-.34, -.2, .7), (-.3, -.42, .72)], [.09, .075, .06]), ('l', [(.22, -.04, .93), (.2, -.28, .8), (-.1, -.45, .92)], [.09, .075, .06])], .02, 3, .5, T_, .03)
        people.head(T_ @ people.turn((0, -.07, 1.2), 6, 0, 0), (.36, .2, .12), 1.12); B(m.cloth((.62, .58, .5)), [('b', (0, -.05, 1.3), .125, (1, 1.05, .6))], .014, 2, .5, T_); P = m.wood((.5, .3, .12)); tube(S, P, [(-.08, -.46, 1.1), (-.62, -.4, -.05)], .02, 6, T_); ball(S, P, (-.7, -.39, -.2), .16, (.6, .15, 1.1), T_, 10)
def ferry(M):
    """A river launch: a long low hull, benches under a roof, a wheelhouse on top, lamps lit."""
    B, W, R_, K = m.paint((.05, .2, .36), .3, .4), m.paint((.66, .65, .6), .25, .45), m.paint((.45, .06, .04), .3), IRON(); L = 15.
    w = lambda t: 1.85 * max(.04, 1 - max(0, (t - .7) / .3) ** 2.2 - .35 * max(0, (.12 - t) / .12) ** 2); e = lambda t: .55 * max(0, (t - .6) / .4) ** 2
    for s in (-1, 1): grid(S, B, lambda u, v: (s * w(u) * (.8 + .2 * v), L * (u - .5), -.25 + (1.05 + e(u)) * v), 30, 3, M, thick=.05); tube(S, R_, [(s * (w(k / 24) + .03), L * (k / 24 - .5), .8 + e(k / 24)) for k in range(25)], .07, 6, M)
    grid(S, m.wood((.3, .17, .08)), lambda u, v: ((2 * v - 1) * w(u) * .97, L * (u - .5), .5 + e(u) * .8), 24, 4, M); box(S, W, (0, -1.3, 2.75), (3.7, 9.6, .12), .04, M=M); box(S, B, (0, -1.3, 2.62), (3.76, 9.66, .16), .02, M=M)
    for s in (-1, 1):
        [cyl(S, W, M @ V((s * 1.72, -5.9 + k * 1.32, .5)), M @ V((s * 1.72, -5.9 + k * 1.32, 2.7)), .035, n=6) for k in range(8)]; [box(S, W, (s * 1.74, -1.3, z), (.05, 9.3, .06), M=M) for z in (1.05, 1.35)]; [torus(S, m.gloss((.75, .25, .04), .5), (s * 1.8, -4.6 + k * 2.64, 1.2), .24, .07, (1, 0, 0), M, 16, 6) for k in range(3)]
    for k in range(6): box(S, m.wood((.35, .2, .1)), (0, -5.2 + k * 1.45, .85), (2.9, .4, .08), .01, M=M)
    for k in range(4): box(S, m.glow((1, .78, .45), 6), (0, -5 + k * 2.4, 2.58), (1.3, .1, .05), M=M)
    box(S, W, (0, 1.6, 3.55), (2.1, 2.2, 1.5), .08, M=M, seg=3); box(S, m.glow((1, .7, .36), 1.4), (0, 1.62, 3.75), (2.14, 1.8, .6), .02, M=M); [box(S, W, (s * 1.08, 1.6 + q, 3.75), (.06, .1, .7), M=M) for s in (-1, 1) for q in (-.3, .3)]; box(S, B, (0, 1.6, 4.36), (2.5, 2.7, .1), .04, M=M)
    cyl(S, R_, M @ V((0, -2.6, 2.8)), M @ V((0, -2.75, 4.2)), .3, .26, 14); cyl(S, K, M @ V((0, -2.74, 4.0)), M @ V((0, -2.77, 4.3)), .28, .28, 14); cyl(S, K, M @ V((0, 1.6, 4.4)), M @ V((0, 1.6, 6.0)), .03, n=6); ball(S, m.glow((1, .95, .8), 9), (0, 1.6, 6.0), .1, M=M)
    for k in range(22): t = k / 21; ball(S, m.glow([(1, .3, .06), (1, .8, .4), (.1, .9, .3)][k % 3], 7), (0, 1.6 + 5.4 * t, 5.9 - 4.2 * t - .8 * sin(pi * t)), .07, M=M, n=6)
