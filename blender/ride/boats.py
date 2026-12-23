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
