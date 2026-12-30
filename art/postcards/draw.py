"""Makes the pictures of the postcards and of the page they hang on, city by city: python3 draw.py [city/name ...]
Scenes come from blender/postcards, flowers and lettering are drawn here as SVG, and paint.py paints over both, stroke by stroke.
Saved as WebP in web/public/postcards/<city>. The renders are kept in render/, so a repaint is quick; delete them after changing a scene."""
import base64, math, os, random, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../..'); OUT = os.path.join(ROOT, 'web/public/postcards'); RENDER = os.path.join(HERE, 'render')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'; BLENDER = '/Applications/Blender.app/Contents'
INK, GOLD, RED, CREAM = '#12333a', '#c9983f', '#9c2027', '#f3e4c2'
MADDER, RUST, AMBER, ROSE = ('#7d141c', '#d3473f'), ('#8f2c14', '#e2743a'), ('#b4551a', '#f3b84f'), ('#b23c50', '#f2a9a6')
PLUM, IRIS, LEAF, MOSS, PALE = ('#46296a', '#a988cc'), ('#23407f', '#87a9e0'), ('#2f5a35', '#8fb068'), ('#1d4634', '#5d8f63'), ('#dcb98a', '#fdf1d6')
R = random.Random(4); DEFS = []
def grad(c, a=0):
    """Dark at the heart, light at the tip, and never quite the same twice."""
    i = f'g{len(DEFS)}'; k = lambda h, d: '#' + ''.join(f'{max(0, min(255, int(h[j:j + 2], 16) + d + R.randint(-9, 9))):02x}' for j in (1, 3, 5)); d = R.randint(-14, 14)
    DEFS.append(f'<linearGradient id="{i}" x1="{.5 + R.uniform(-.25, .25):.2f}" y1="1" x2=".5" y2="0"><stop offset=".08" stop-color="{k(c[0], d)}"/><stop offset=".85" stop-color="{k(c[1], d)}"/></linearGradient>'); return f'url(#{i})'
def at(x, y, s, rot=0, k=1, fx=1): return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({k * fx:.3f} {k:.3f})">{s}</g>'
def pth(d, fill='none', stroke='none', w=0, extra=''): return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w:.2f}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def rect(x, y, w, h, fill, extra=''): return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" {extra}/>'
def circ(x, y, r, fill, extra=''): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" {extra}/>'
j = lambda v, k=.1: v * R.uniform(1 - k, 1 + k)
def brushed(p, w, c=GOLD):
    """A line from a loaded brush: thick where it presses, thin where it lifts."""
    L, N = [], []
    for i, (x, y) in enumerate(p):
        a, b = p[max(0, i - 1)], p[min(len(p) - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; q = math.hypot(dx, dy) or 1; t = i / (len(p) - 1); h = w * (.25 + .75 * math.sin(math.pi * min(1, t * .85 + .12))) * R.uniform(.75, 1.2) / 2; L.append((x - dy / q * h, y + dx / q * h)); N.append((x + dy / q * h, y - dx / q * h))
    return pth('M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in L + N[::-1]) + 'Z', c)
def bez(a, b, c, n=9): return [tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * b[i] + t * t * c[i] for i in (0, 1)) for t in [k / n for k in range(n + 1)]]

# ---------------------------------------------------------------- flowers and leaves
def petal(l, w, c, veins=True, line=True, notch=0.):
    l, a, b = j(l, .09), j(w, .16), j(w, .16); t = R.uniform(-.12, .12) * w; d = f'M0 0C{a:.1f} {-l * .22:.1f} {a * 1.2:.1f} {-l * .82:.1f} {t + a * .16:.1f} {-l:.1f}L{t:.1f} {-l * (1 - notch):.1f}L{t - b * .16:.1f} {-l:.1f}C{-b * 1.2:.1f} {-l * .82:.1f} {-b:.1f} {-l * .22:.1f} 0 0Z'; s = pth(d, grad(c))
    if veins: s += ''.join(brushed(bez((0, -l * .12), (q * w * .5, -l * .45), (q * w * .42 + t * .5, -l * R.uniform(.62, .82))), w * .07, v) for q, v in ((-1, c[0]), (0, c[0]), (1, '#fff1d8')))
    if line: s += brushed(bez((0, 0), (-b * 1.32, -l * .6), (t, -l)), w * .13) + brushed(bez((0, 0), (a * 1.32, -l * .6), (t, -l)), w * .09)
    return s
def chinar(r, c=RUST):
    """The five-fingered leaf of the Kashmir valley's plane trees."""
    lobes, pts, tips = [(-126, .5), (-82, .84), (-40, .98), (0, 1.1), (42, .95), (86, .8), (127, .5)], [], []
    for i, (a, l) in enumerate(lobes):
        a, l = a + R.uniform(-5, 5), l * R.uniform(.92, 1.06)
        def p(da, k): q = math.radians(a + da * R.uniform(.8, 1.2)); return math.sin(q) * r * k, -math.cos(q) * r * k
        pts += [p(-15, l * .6), p(-14, l * .79), p(-7, l * .8), p(0, l), p(7, l * .8), p(14, l * .77), p(15, l * .6)]; tips.append(p(0, l * .86))
        if i < 6: q = math.radians((a + lobes[i + 1][0]) / 2); k = R.uniform(.32, .4); pts.append((math.sin(q) * r * k, -math.cos(q) * r * k))
    s = brushed(bez((0, r * .1), (r * .1, r * .5), (-r * .08, r * .85)), r * .07, MOSS[0]) + pth('M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + 'Z', grad(c), GOLD, r * .022)
    for x, y in tips[1:6]: s += pth(f'M0 {r * .05:.1f}L{x * .95:.1f} {y * .95:.1f}L{x * .3 + y * .13:.1f} {y * .3 - x * .13:.1f}Z', c[0], extra='opacity=".35"')
    for x, y in tips:
        s += brushed(bez((0, r * .08), (x * .4, y * .55), (x, y)), r * .035)
        for t in (.45, .65): s += ''.join(brushed([(x * t, y * t), (x * (t + .14) + q * y * .11, y * (t + .14) - q * x * .11)], r * .018) for q in (-1, 1))
    return s
def rose(r, c=ROSE, core=AMBER, n=7):
    turn = R.uniform(0, 60); s = ''.join(at(0, 0, petal(r, r * .42, c, notch=.09), 360 / n * k + turn + R.uniform(-5, 5)) for k in range(n)) + ''.join(at(0, 0, petal(r * .6, r * .27, (c[1], '#fbe9d0'), False), 360 / n * (k + .5) + turn) for k in range(n))
    return s + circ(0, 0, r * .2, grad(core)) + ''.join(brushed([(math.cos(k) * r * .12, math.sin(k) * r * .12), (math.cos(k) * r * .33, math.sin(k) * r * .33)], r * .03) + circ(math.cos(k) * r * .35, math.sin(k) * r * .35, r * .035, MADDER[0]) for k in [q * .63 + R.uniform(-.1, .1) for q in range(10)])
def iris(r, c=IRIS):
    s = brushed(bez((0, 0), (R.uniform(-.2, .2) * r, r), (0, r * 2.1)), r * .13, MOSS[1]) + at(0, r * 1.8, petal(r * 1.6, r * .15, LEAF), 15) + at(0, r * 1.9, petal(r * 1.35, r * .14, MOSS), -20)
    for a in (116, -120, 178): s += at(0, 0, petal(r * .98, r * .4, c) + brushed([(0, -r * .1), (0, -r * .5)], r * .12, AMBER[1]) + ''.join(brushed([(q * r * .05, -r * .5), (q * r * .16, -r * .74)], r * .025, c[0]) for q in (-1, 0, 1)), a)
    for a in (-34, 34, 0): s += at(0, 0, petal(r * 1.05, r * .37, (c[0], '#c6d3ee') if a else c), a)
    return s
def crocus(r):
    """Saffron: a purple cup with three red threads."""
    s = ''.join(at(0, r * 1.15, petal(r * 1.5, r * .06, LEAF, False, False), a) for a in (-24, -12, 14, 27)) + brushed([(0, 0), (0, r * 1.1)], r * .15, '#d9cbe6')
    for a in (-40, 40, -20, 20, 0): s += at(0, r * .1, petal(r, r * .3, PLUM), a)
    return s + ''.join(at(0, -r * .3, brushed(bez((0, 0), (a * .3, -r * .4), (a * .6, -r * .78)), r * .1, '#cf3222'), a) for a in (-16, 0, 16))
def almond(l, c=MADDER):
    """The badam, or paisley."""
    d = f'M0 0C{l*.52} {-l*.06} {l*.5} {-l*.66} {l*.05} {-l*.86}C{-l*.12} {-l*.96} {-l*.3} {-l*.92} {-l*.3} {-l*.78}C{-l*.12} {-l*.8} {-l*.08} {-l*.68} {-l*.22} {-l*.52}C{-l*.42} {-l*.28} {-l*.34} {-l*.02} 0 0Z'
    return pth(d, grad(c), GOLD, l * .03) + at(0, -l * .05, pth(d, 'none', PALE[1], l * .022, f'stroke-dasharray=".1 {l * .055}"'), 0, .82) + at(l * .03, -l * .3, rose(l * .19, AMBER, MADDER, 6)) + ''.join(at(l * x, -l * y, petal(l * .13, l * .035, MOSS, False), a) for x, y, a in ((.1, .52, 20), (-.03, .56, -20), (-.08, .68, -40), (.12, .12, 150), (-.1, .14, 200)))
def sprig(l, bend=0., n=6, berries=True):
    s = brushed(bez((0, 0), (bend * l, -l * .5), (0, -l)), l * .016)
    for k in range(n):
        t = (k + .8) / (n + .5); x = 2 * t * (1 - t) * bend * l; y = -l * t
        for q in (-1, 1):
            s += at(x, y, petal(l * .25 * (1.2 - t * .5), l * .07, LEAF if R.random() < .55 else MOSS), q * R.uniform(48, 66))
            if berries and R.random() < .4: a = R.uniform(25, 40) * q; s += at(x, y, brushed([(0, 0), (0, -l * .17)], l * .008) + circ(0, -l * .18, l * .024, grad(MADDER)), a)
    return s + at(0, -l, petal(l * .13, l * .045, LEAF))

# ---------------------------------------------------------------- the page. Each returns width, height and the drawing
EDGE = 480
def border():
    """Nine-slice: corners of 60, and edges with one repeat of 480."""
    def edge():
        s = rect(0, 0, EDGE, 60, INK) + rect(0, 0, EDGE, 60, grad(('#0d2a30', '#1d4a4c'))); vine = [(x, 30 + 11 * math.sin(x / EDGE * 8 * math.pi + math.pi / 2)) for x in range(0, EDGE + 1, 6)]; s += brushed(vine[:41], 2.6) + brushed(vine[40:], 2.6)
        for k in range(8):
            x = 30 + 60 * k; y = 30 + 11 * math.sin(x / EDGE * 8 * math.pi + math.pi / 2)
            for q in (-1, 1): s += at(x + q * 15, y + R.uniform(-5, 5), petal(17, 5.5, LEAF if R.random() < .5 else MOSS, False), q * R.uniform(50, 125)); s += circ(x + q * 24, 30 + R.choice((-1, 1)) * 14, 2.6, ROSE[1])
            s += at(x, 30 + (y - 30) * .4, (lambda c: rose(R.uniform(16, 19), *c))(((MADDER, AMBER, 7), (AMBER, MADDER, 6), (ROSE, AMBER, 7), (IRIS, AMBER, 6))[(k * 3 + R.randint(0, 1)) % 4]))
        for y, w in ((1.8, 3.4), (6, 1.1), (54, 1.1), (58.3, 3.2)): s += brushed([(x, y + R.uniform(-.35, .35)) for x in range(0, EDGE + 1, 20)][:13], w) + brushed([(x, y + R.uniform(-.35, .35)) for x in range(230, EDGE + 1, 10)], w) + rect(0, y - w * .3, EDGE, w * .6, GOLD)
        return s
    W = EDGE + 120; s = ''.join(f'<g transform="{t}">{edge()}</g>' for t in ('translate(60 0)', f'translate({W} 60) rotate(90)', f'translate({W - 60} {W}) rotate(180)', f'translate(0 {W - 60}) rotate(270)'))
    for x, y in ((0, 0), (W - 60, 0), (W - 60, W - 60), (0, W - 60)): s += rect(x, y, 60, 60, grad(MADDER)) + rect(x + 2, y + 2, 56, 56, 'none', f'stroke="{GOLD}" stroke-width="3.4"') + at(x + 30, y + 30, rose(23, IRIS, AMBER, 8))
    return W, W, s
def corner():
    s = ''.join(at(x, y, sprig(l, b, n), a) for x, y, l, a, b, n in ((56, 56, 226, 99, .17, 7), (56, 56, 226, 171, -.17, 7), (70, 70, 176, 124, .1, 5), (70, 70, 172, 146, -.1, 5)))
    s += at(202, 50, iris(40), 64) + at(50, 202, iris(39, PLUM), 27) + at(252, 118, chinar(42, AMBER), 108) + at(116, 252, chinar(43, MADDER), 168) + at(152, 152, almond(94), 147) + at(206, 176, crocus(25), 124) + at(172, 214, crocus(23), 152)
    return 330, 330, s + at(88, 90, chinar(86), 135) + at(154, 60, rose(29)) + at(60, 154, rose(30, AMBER, MADDER, 6)) + at(36, 36, rose(35, MADDER, AMBER, 8))
def kingfisher():
    B, N, O = ('#0d4f86', '#45b8dc'), ('#0a2f56', '#1f7fb4'), ('#a8440f', '#f2a24a')
    s = brushed(bez((6, 266), (120, 224), (304, 216), 14), 15, '#4a2f20') + brushed(bez((10, 262), (120, 220), (300, 213), 14), 4, '#93694a') + at(66, 252, chinar(35, AMBER), -28) + at(258, 226, chinar(42), 40) + at(26, 268, rose(17))
    s += ''.join(at(182 + k * 5, 212, petal(70 - k * 5, 8, N, False, False), 160 - k * 8) for k in range(4)) + pth('M150 234l-3 13M152 236l5 10M167 231l-2 14M169 232l6 10', 'none', '#c4502a', 4.5)
    s += pth('M112 100C84 134 88 200 140 232C174 248 200 232 196 200C192 158 172 118 150 96Z', grad(O))                                                   # breast
    for _ in range(150):
        t, u = R.random(), R.random(); x, y = 104 + 78 * u + 14 * t, 118 + 108 * t; s += at(x, y, brushed([(0, 0), (R.uniform(-2, 2), 10)], 2.2, R.choice(('#c4621f', '#f6bd70', '#dd8433', '#8f3a10'))), -28 + 14 * t) if (x - 146) ** 2 / 50 ** 2 + (y - 168) ** 2 / 64 ** 2 < 1 else ''
    s += pth('M138 92C182 110 220 172 212 232C182 228 144 190 134 142Z', grad(N))                                                                        # folded wing, feather by feather
    for row in range(7):
        for k in range(5): u = k / 4; s += at(143 + row * 9 + u * (24 - row), 118 + row * 15 - u * 18 + k * 2, petal(25 + row * 2.4, 6.4, B if (row + k) % 3 else N, False, False) + brushed([(0, -3), (0, -21 - row * 2)], 1.1, '#9fe3f0'), 156 + R.uniform(-6, 6))
    s += pth('M86 96C80 58 114 34 146 48C174 60 178 98 156 114C132 126 96 122 86 96Z', grad(B)) + ''.join(at(156 + k * 5, 104 + k * 17, petal(24, 7, ('#1f9ccc', '#a6f0f6'), False, False), 162) for k in range(5))
    for _ in range(64): a, q = R.uniform(-2.9, .3), R.uniform(8, 36); s += at(126 + q * math.cos(a) * 1.05, 80 + q * math.sin(a) * .95, brushed([(-3, 0), (3, .5)], 2, R.choice(('#8be3ef', '#0b4a7c', '#5fd0e6'))), math.degrees(a) + 90)
    s += pth('M93 73C66 80 38 88 8 99C42 101 70 101 94 98Z', grad(('#15171c', '#454a55'))) + pth('M94 92C64 96 40 98 14 99.500C44 104 74 104 95 99Z', '#a8401d') + brushed(bez((90, 78), (50, 88), (14, 98)), 1.8, '#8b93a3')
    s += pth('M96 100C112 94 136 98 148 108C134 126 108 124 96 100Z', PALE[1]) + pth('M95 90C106 78 126 82 144 95C126 100 108 100 95 90Z', grad(O)) + pth('M144 92C156 92 162 100 160 110C150 110 144 104 144 92Z', PALE[1])
    return 310, 300, s + circ(110, 75, 8.6, '#0a3a63') + circ(110, 75, 6.8, '#0b0b0e') + circ(107.4, 72.4, 2.2, '#fff') + brushed(bez((103, 80), (110, 84), (117, 79)), 1.2, '#7fb6cc')
def stamp():
    """No country's stamp: a chinar leaf before the mountains, with perforated edges."""
    holes = ''.join(circ(x, y, 3.6, '#000') for k in range(0, 13) for x, y in ((k * 10, 0), (k * 10, 150))) + ''.join(circ(x, k * 10, 3.6, '#000') for k in range(0, 16) for x in (0, 120)); s = f'<mask id="perf"><rect width="120" height="150" fill="#fff"/>{holes}</mask><g mask="url(#perf)">' + rect(0, 0, 120, 150, '#f4ead2') + rect(11, 11, 98, 128, grad(('#2f6f7c', '#c9d9c2')))
    s += pth('M11 98L30 64L42 82L62 46L84 84L94 70L109 96V139H11Z', '#5d8495') + pth('M62 46L84 84L76 80L68 86L60 72L50 78L42 82ZM30 64L42 82L34 78L24 84L20 82Z', '#f8f3e4') + pth('M11 108Q60 94 109 106V139H11Z', MOSS[1]) + at(60, 92, chinar(39, RUST), 6)
    return 120, 150, s + rect(11, 11, 98, 128, 'none', f'stroke="{RED}" stroke-width="2.6"') + rect(15, 15, 90, 120, 'none', f'stroke="{CREAM}" stroke-width="1"') + '</g>'
def mark(place, *date):
    """A cancellation in worn black ink."""
    s = '<defs><path id="ring" d="M-31 0A31 31 0 0 1 31 0"/><filter id="ink" x="-20%" y="-20%" width="140%" height="140%"><feTurbulence type="fractalNoise" baseFrequency=".045" numOctaves="3" seed="4" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="2.4" result="d"/><feTurbulence type="fractalNoise" baseFrequency=".32" numOctaves="2" seed="8"/><feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -7 5"/><feComposite in="d" operator="in"/></filter></defs>'
    s += '<g filter="url(#ink)" transform="translate(54 52) rotate(-11)" fill="none" stroke="#1d1b22" stroke-width="2.7"><circle r="43"/><circle r="25" stroke-width="1.6"/>' + ''.join(f'<path d="M48 {y}q13 -7 26 0t26 0t26 0t26 0"/>' for y in (-24, -12, 0, 12, 24)) + '<g fill="#1d1b22" stroke="none" font-family="Courier New, Courier, monospace" font-weight="700" text-anchor="middle"><text font-size="13" letter-spacing="1.5"><textPath href="#ring" startOffset="50%">' + place + '</textPath></text>'
    return 220, 110, s + f'<text y="-2" font-size="13">{date[0]}</text><text y="12" font-size="13">{date[1]}</text></g></g>'
def letters(w, h, year, place, tone):
    y = h * .885; k = w / 960 if w > 800 else .9; text = lambda q, size, font, t, more='': f'<text x="{q:.0f}" y="{y:.0f}" font-size="{size * k:.0f}" font-family="{font}" {more} fill="#f7ebcd" stroke="{tone}" stroke-width="{size * k * .085:.1f}" paint-order="stroke" stroke-linejoin="round">{t}</text>'
    x, x2, a, b = (w * .068, w * .935, 'start', 'end') if int(year) < 2000 else (w * .935, w * .068, 'end', 'start'); big = text(x, 106, 'Rockwell, Georgia, serif', year, f'font-weight="700" letter-spacing="-1" text-anchor="{a}"')      # on the side with nobody in it
    return w, h, f'<g transform="translate({3 * k} {4 * k})" opacity=".5">' + big.replace('#f7ebcd', tone) + '</g>' + big + text(x2, 66, 'SignPainter, Brush Script MT, cursive', place, f'text-anchor="{b}"')

# ---------------------------------------------------------------- Delhi: tiles, kites, marigolds, neem and a pigeon
COBALT, MILK, HALDI, GERUA, NEEM = ('#163a86', '#5f8fd6'), ('#dfe4e2', '#fbf8ec'), ('#c9780c', '#ffd24a'), ('#a8330f', '#f08a35'), ('#33691f', '#a5c34c')
def tile(k):
    """One hand-painted tile, 60 across, in blue on white."""
    s = rect(1, 1, 58, 58, grad(MILK)) + ''.join(at(x, y, circ(0, 0, 13, 'none', f'stroke="{COBALT[0]}" stroke-width="2.2"') + circ(0, 0, 7.5, grad(COBALT)), 0) for x, y in ((0, 0), (60, 0), (0, 60), (60, 60)))
    if k % 2: s += ''.join(at(30, 30, petal(21, 6.5, COBALT, False), a + R.uniform(-4, 4)) for a in range(0, 360, 45)) + circ(30, 30, 5.6, grad(HALDI)) + ''.join(circ(30 + 13 * math.cos(q), 30 + 13 * math.sin(q), 1.7, GERUA[0]) for q in [math.pi / 4 * i + .39 for i in range(8)])
    else: s += ''.join(at(30, 30, petal(23, 10, c, False), a + R.uniform(-3, 3)) for a, c in ((0, COBALT), (90, COBALT), (180, COBALT), (270, COBALT), (45, NEEM), (135, NEEM), (225, NEEM), (315, NEEM))) + at(30, 30, rose(9, GERUA, HALDI, 6))
    return f'<svg x="0" y="0" width="60" height="60" viewBox="0 0 60 60">{s}</svg>'
def tiles():
    """Nine-slice, as the border of Kashmir: corners of 60, and edges with one repeat of 480."""
    edge = lambda: rect(0, 0, EDGE, 60, '#8c8a80') + ''.join(at(60 * k, 0, tile(k)) for k in range(8)) + ''.join(rect(0, y, EDGE, w, c) for y, w, c in ((0, 4.6, GERUA[0]), (4.6, 1.6, HALDI[1]), (55.4, 4.6, GERUA[0]), (53.8, 1.6, HALDI[1])))
    W = EDGE + 120; s = ''.join(f'<g transform="{t}">{edge()}</g>' for t in ('translate(60 0)', f'translate({W} 60) rotate(90)', f'translate({W - 60} {W}) rotate(180)', f'translate(0 {W - 60}) rotate(270)'))
    for x, y in ((0, 0), (W - 60, 0), (W - 60, W - 60), (0, W - 60)): s += rect(x, y, 60, 60, grad(GERUA)) + rect(x + 3, y + 3, 54, 54, 'none', f'stroke="{HALDI[1]}" stroke-width="3"') + at(x + 30, y + 30, rose(22, MILK, HALDI, 8))
    return W, W, s
def marigold(r):
    """Genda: ring upon ring of short frilled petals."""
    c = R.choice((HALDI, GERUA, HALDI)); return circ(0, 0, r * .8, c[0]) + ''.join(at(0, 0, petal(r * q, r * .3, c, False, False, .08), 360 / n * k + R.uniform(-9, 9)) for q, n in ((1, 13), (.76, 11), (.52, 8), (.3, 5)) for k in range(n))
def neem(l, bend=0., n=8):
    """A drooping frond of curved, toothed leaflets."""
    s = brushed(bez((0, 0), (bend * l, -l * .5), (0, -l)), l * .02, NEEM[0])
    for k in range(n):
        t = (k + .7) / n; x = 2 * t * (1 - t) * bend * l; y = -l * t
        for q in (-1, 1):
            L = l * .3 * (1.15 - t * .4); w = L * .17; e = [(w * math.sin(math.pi * i / 8) * (1 if i % 2 else .8) * (1 + .3 * q) , -L * i / 8) for i in range(9)] + [(-w * math.sin(math.pi * i / 8) * (1 if i % 2 else .8), -L * i / 8) for i in range(8, -1, -1)]
            s += at(x, y, pth('M' + 'L'.join(f'{a + q * L * .16 * (b / L) ** 2:.1f} {b:.1f}' for a, b in e) + 'Z', grad(NEEM if R.random() < .7 else MOSS)) + brushed([(0, 0), (q * L * .05, -L * .5), (q * L * .14, -L * .9)], w * .22, '#dfe59a'), q * R.uniform(52, 72))
    return s
def kite(r, a, b, tail=True):
    """A patang of tissue paper, with its bamboo bow and spine."""
    d = f'M0 {-r}L{r * .96} 0L0 {r}L{-r * .96} 0Z'; s = pth(f'M{-r * .2} {r * .98}L{r * .2} {r * .98}L{r * .34} {r * 1.42}L{r * .1} {r * 1.3}L0 {r * 1.46}L{-r * .1} {r * 1.3}L{-r * .34} {r * 1.42}Z', grad(b)) + pth(d, grad(a)) + pth(f'M0 {-r}L{r * .48} {-r * .5}L0 0L{-r * .48} {-r * .5}Z', grad(b)) + pth(f'M0 {r}L{r * .4} {r * .58}L0 {r * .2}L{-r * .4} {r * .58}Z', grad(b), extra='opacity=".85"') + circ(0, -r * .5, r * .16, grad(a))
    s += pth(f'M{-r * .96} 0Q0 {-r * 1.15} {r * .96} 0', 'none', '#8a5a26', r * .045) + pth(f'M0 {-r}V{r}', 'none', '#8a5a26', r * .05) + pth(d, 'none', '#f8ecc9', r * .025)
    return s
def garland(a, c, b, r=8.5):
    p = bez(a, c, b, 200); out, last = '', None
    for q in p:
        if last is None or math.hypot(q[0] - last[0], q[1] - last[1]) > r * 1.25: out += at(*q, marigold(r * R.uniform(.9, 1.12)), R.uniform(0, 90)); last = q
    return out
def patang():
    """The corner: kites aloft on their strings, over neem and marigolds."""
    S = '#7b5b39'; s = ''.join(at(x, y, neem(l, b, n), a) for x, y, l, a, b, n in ((54, 54, 214, 101, .15, 9), (54, 54, 214, 169, -.15, 9), (60, 60, 176, 122, .1, 8), (60, 60, 172, 149, -.1, 8)))
    s += brushed(bez((60, 60), (150, 80), (262, 168), 20), 2.6, S) + brushed(bez((60, 60), (80, 150), (150, 262), 20), 2.6, S) + garland((46, 22), (150, 98), (268, 26)) + garland((22, 46), (98, 150), (26, 268))
    s += at(236, 112, kite(43, COBALT, HALDI), 118) + at(112, 238, kite(44, MADDER, MILK), 152) + at(182, 182, kite(56, GERUA, IRIS), 136)
    return 330, 330, s + ''.join(at(x, y, marigold(r), 0) for x, y, r in ((78, 82, 25), (126, 52, 20), (52, 128, 20), (100, 116, 17), (118, 92, 15), (42, 42, 32), (268, 28, 15), (28, 268, 15)))
def pigeon():
    """The capital's real resident, on an electric wire, beside a kite that lost."""
    G, D, L_ = ('#5a6577', '#aab5c4'), ('#333b4a', '#6d788a'), ('#8f9bab', '#d8dfe6'); wire = lambda dy, w: brushed(bez((2, 238 + dy), (150, 268 + dy), (308, 232 + dy), 24), w, '#23222a')
    s = wire(0, 7) + wire(17, 4) + brushed(bez((236, 247), (252, 262), (246, 276)), 2, '#7b5b39') + at(262, 262, kite(30, MADDER, HALDI), 24)
    s += ''.join(at(206 + k * 3, 190, petal(84 - k * 3, 11, D if k % 2 else G, False, False) + brushed([(0, -66), (0, -80 + k * 3)], 9, '#20242e'), 136 - k * 7) for k in range(5))                                      # tail
    s += pth('M142 232l-4 16M144 236l-14 12M145 236l8 12M170 232l-2 14M170 234l-13 10M171 234l10 10', 'none', '#c8475a', 5)
    s += pth('M96 104C70 150 84 214 142 236C186 248 226 222 228 194C226 156 184 122 146 96Z', grad(G))
    for _ in range(170):
        x, y = R.uniform(84, 200), R.uniform(118, 236); s += at(x, y, brushed([(0, 0), (R.uniform(-2, 2), 10)], 2.6, R.choice(('#c1cad6', '#77839a', '#929eb0', '#566176'))), R.uniform(-20, 10)) if ((x - 146) / 60) ** 2 + ((y - 176) / 58) ** 2 < .95 else ''
    s += pth('M140 122C186 124 232 162 238 204C204 216 158 202 138 172Z', grad(L_))                                                                                                        # wing, with its two dark bars
    for row in range(6):
        for k in range(6): u = k / 5; s += at(146 + row * 13 + u * 5, 128 + row * 8 + u * (40 - row * 4), petal(28 + row * 2, 8, D if row in (3, 5) else L_ if (row + k) % 3 else G, False, False) + brushed([(0, -4), (0, -24)], 1, '#eef2f5' if row not in (3, 5) else '#8792a4'), 128 + R.uniform(-6, 6))
    s += pth('M88 118C78 82 84 48 112 42C142 38 156 62 152 88C152 110 158 118 150 136C128 152 100 146 88 118Z', grad(D))
    for _ in range(190):                                                                                                                                                                       # the neck shines green and violet
        x, y = R.uniform(84, 156), R.uniform(88, 146); t = (y - 88) / 58
        if abs(x - 120) < 30 + t * 6: s += at(x, y, brushed([(0, -4), (0, 6)], 3.4, R.choice(('#1f8a72', '#3fc09a', '#176a6a') if t < .5 + R.uniform(-.15, .15) else ('#7a3f94', '#a86cc0', '#5a2f7c'))), R.uniform(-25, 25))
    for _ in range(60): a, q = R.uniform(0, 6.28), R.uniform(0, 27); s += at(116 + q * math.cos(a), 68 + q * math.sin(a) * .85, brushed([(-4, 0), (4, 1)], 2.4, R.choice(('#6f7c92', '#4a5568', '#8e9ab0'))), math.degrees(a) + 90)
    s += pth('M88 70C74 72 62 78 56 86C68 90 82 88 92 84Z', grad(('#23242b', '#5a5c66'))) + pth('M92 66C84 62 76 66 76 73C82 77 90 76 94 72Z', MILK[1])
    return 310, 300, s + circ(107, 65, 9, '#e9e2d2') + circ(107, 65, 7.4, '#e2571b') + circ(107, 65, 3.9, '#0c0b0d') + circ(105, 62.8, 1.7, '#fff')
def stamp_delhi():
    """No country's stamp: a kite over the old city's rooftops, with perforated edges."""
    holes = ''.join(circ(x, y, 3.6, '#000') for k in range(0, 13) for x, y in ((k * 10, 0), (k * 10, 150))) + ''.join(circ(x, k * 10, 3.6, '#000') for k in range(0, 16) for x in (0, 120)); s = f'<mask id="perf"><rect width="120" height="150" fill="#fff"/>{holes}</mask><g mask="url(#perf)">' + rect(0, 0, 120, 150, '#f4ead2') + rect(11, 11, 98, 128, grad(('#f0b45a', '#5b9aa8')))
    dome = lambda x, y, r: pth(f'M{x - r} {y}C{x - r * 1.35} {y - r * .9} {x - r * .3} {y - r * 1.3} {x} {y - r * 1.9}C{x + r * .3} {y - r * 1.3} {x + r * 1.35} {y - r * .9} {x + r} {y}Z', '#8a4a35')
    s += dome(60, 104, 13) + dome(38, 107, 9) + dome(82, 107, 9) + rect(27, 104, 66, 12, '#8a4a35') + rect(19, 74, 4, 44, '#8a4a35') + rect(97, 74, 4, 44, '#8a4a35') + pth('M11 116H30V109H46V118H63V111H84V120H109V139H11Z', '#5a2c22') + rect(34, 103, 7, 7, '#2a1713') + rect(69, 105, 8, 7, '#2a1713')
    return 120, 150, s + brushed(bez((66, 56), (74, 88), (56, 112), 14), 1.3, '#f8ecc9') + at(62, 42, kite(20, MADDER, HALDI), 18) + rect(11, 11, 98, 128, 'none', f'stroke="{COBALT[0]}" stroke-width="2.6"') + rect(15, 15, 90, 120, 'none', f'stroke="{CREAM}" stroke-width="1"') + '</g>'

# ---------------------------------------------------------------- Lucknow: chikan needlework, jasmine, roses and a sarus crane
MINT, THREAD, GULAB, BELA, PATTI = ('#6fa295', '#98c3b5'), '#fffdf3', ('#a52c50', '#ef9aa8'), ('#d8d6c0', '#fffef6'), ('#27573a', '#7da765')
def stitch(p, w=2.2, dash=7, c=THREAD):
    """A line of thread, stitch by stitch, with a little shadow under it."""
    d = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in p); return pth(d, 'none', '#3d6f66', w * 1.1, f'stroke-dasharray="{dash} {dash * .42:.1f}" transform="translate(1.1 1.5)" opacity=".5"') + pth(d, 'none', c, w, f'stroke-dasharray="{dash} {dash * .42:.1f}"')
def satin(l, w, c=THREAD, shade='#c9dcd0'):
    """A petal filled with threads laid side by side."""
    e = lambda t: w * math.sin(math.pi * min(1, t * .92 + .06)) ** .8; s = pth('M' + 'L'.join(f'{q * e(t):.1f} {-l * t:.1f}' for q, ts in ((1, range(11)), (-1, range(10, -1, -1))) for t in [k / 10 for k in ts]) + 'Z', shade, '#4d7d72', .7)
    n = max(5, int(l / 2.3)); return s + ''.join(brushed([(-e(t) * .95, -l * t + 1.2), (0, -l * t - .8), (e(t) * .95, -l * t + 1.2)], 1.9, c) for t in [(k + .5) / n for k in range(n)])
def butti(r, n=6):
    """The little flower of chikan work: satin petals round a ring of French knots."""
    t = R.uniform(0, 60); return ''.join(at(0, 0, satin(r, r * .24), 360 / n * k + t) for k in range(n)) + circ(0, 0, r * .2, MINT[0]) + ''.join(circ(r * .24 * math.cos(a), r * .24 * math.sin(a), r * .085, THREAD) for a in [k * 1.047 for k in range(6)]) + circ(0, 0, r * .09, THREAD)
def weave_(w, h, c, n=1.):
    return rect(0, 0, w, h, grad(c)) + ''.join(brushed([(x, 0), (x + R.uniform(-.6, .6), h / 2), (x, h)], .7, '#ffffff22') for x in range(2, int(w), 5)) + ''.join(brushed([(0, y), (w / 2, y + R.uniform(-.5, .5)), (w, y)], .7, '#1f4a4418') for y in range(2, int(h), 5))
def chikan():
    """Nine-slice, as the border of Kashmir: corners of 60, and edges with one repeat of 480."""
    def edge():
        s = weave_(EDGE, 60, MINT); y = lambda x: 30 + 10 * math.sin(x / EDGE * 8 * math.pi + math.pi / 2); s += stitch([(x, y(x)) for x in range(0, EDGE + 1, 5)], 2.4, 6)
        for k in range(8):
            x = 30 + 60 * k; q = 1 if y(x) > 30 else -1; s += at(x, 30 - q * 5, butti(15.5, 5 + k % 2)) + ''.join(at(x + d * 22, y(x + d * 22), satin(14, 3.6), d * 38 + (180 if q < 0 else 0) + R.uniform(-8, 8)) for d in (-1, 1)) + ''.join(circ(x + 30 + d, 30 + 13 * (1 if k % 2 else -1), 1.9, THREAD) for d in (-6, 0, 6))
        s += stitch([(x, 51.5) for x in range(0, EDGE + 1, 8)], 1.5, 4) + stitch([(x, 8.5) for x in range(0, EDGE + 1, 8)], 1.5, 4)
        for x in range(0, EDGE, 20): s += pth(f'M{x} 0V2Q{x + 10} 11 {x + 20} 2V0Z', '#f6f2e2', '#c8b98f', .8)      # the scalloped hem
        return s + rect(0, 57.4, EDGE, 2.6, GOLD)
    W = EDGE + 120; s = ''.join(f'<g transform="{t}">{edge()}</g>' for t in ('translate(60 0)', f'translate({W} 60) rotate(90)', f'translate({W - 60} {W}) rotate(180)', f'translate(0 {W - 60}) rotate(270)'))
    for x, y in ((0, 0), (W - 60, 0), (W - 60, W - 60), (0, W - 60)): s += at(x, y, weave_(60, 60, ('#a65568', '#cf8793'))) + rect(x + 3, y + 3, 54, 54, 'none', f'stroke="{GOLD}" stroke-width="2.6"') + at(x + 30, y + 30, butti(22, 8))
    return W, W, s
def bela(r):
    """Jasmine, as sold in strings outside the bazaar."""
    return circ(0, 0, r * .5, '#bcc7a0') + ''.join(at(0, 0, petal(r * q, r * .34, BELA, False, False) + brushed([(0, -r * .15), (0, -r * q * .7)], r * .07, '#b9bd98'), 360 / n * k + o + R.uniform(-5, 5)) for q, n, o in ((1, 8, 0), (.7, 6, 20)) for k in range(n)) + circ(0, 0, r * .15, grad(('#c9a83c', '#f1dc86')))
def bud(l): return at(0, 0, petal(l, l * .22, BELA, False, False)) + at(0, 0, petal(l * .42, l * .2, PATTI, False, False)) + brushed([(0, 0), (0, l * .3)], l * .09, PATTI[0])
def gulab(r):
    """A full Awadh rose, whorl inside whorl."""
    s = ''.join(at(0, 0, petal(r * 1.35, r * .24, PATTI), a) for a in (20, 140, 255))
    for q, n, w in ((1, 7, .52), (.8, 6, .45), (.6, 5, .36), (.4, 4, .26)): o = R.uniform(0, 80); s += ''.join(at(0, 0, petal(r * q, r * w, GULAB, False, False) + brushed(bez((-r * w * .7, -r * q * .7), (0, -r * q * 1.08), (r * w * .7, -r * q * .7)), r * .06, '#ffd9d6'), 360 / n * k + o) for k in range(n))
    return s + circ(0, 0, r * .16, GULAB[0]) + brushed([(r * .13 * math.cos(a), r * .13 * math.sin(a)) for a in [k * .7 for k in range(8)]], r * .05, '#ffd9d6')
def dupatta():
    """The corner: the end of an embroidered dupatta, under jasmine and roses."""
    sc = lambda a, b, n: ''.join(f'Q{a[0] + (b[0] - a[0]) * (k + .5) / n + 9:.1f} {a[1] + (b[1] - a[1]) * (k + .5) / n + 9:.1f} {a[0] + (b[0] - a[0]) * (k + 1) / n:.1f} {a[1] + (b[1] - a[1]) * (k + 1) / n:.1f}' for k in range(n)); d = 'M14 14L246 14' + sc((246, 14), (14, 246), 15) + 'Z'
    s = pth(d, '#5b4a33', extra='opacity=".28" transform="translate(4 6)"') + pth(d, grad(('#c57e8b', '#e6b4b6')), '#f8f0de', 2.6) + stitch([(222, 22), (22, 222)], 2.4, 7) + stitch([(206, 22), (22, 206)], 1.6, 4)
    s += ''.join(at(x, y, butti(r, 6)) for x, y, r in ((150, 46, 15), (118, 78, 16), (82, 114, 16), (48, 150, 15), (168, 26, 9), (26, 168, 9)))
    s += ''.join(at(x, y, sprig(l, b, n, False), a) for x, y, l, a, b, n in ((60, 60, 232, 101, .16, 8), (60, 60, 232, 169, -.16, 8), (66, 66, 190, 124, .1, 6), (66, 66, 188, 147, -.1, 6)))
    for a, b, c in (((30, 24), (150, 74), (290, 34)), ((24, 30), (74, 150), (34, 290))): s += ''.join(at(*q, bela(R.uniform(9.5, 12))) for q in bez(a, b, c, 15))
    s += ''.join(at(x, y, bud(24), a) for x, y, a in ((214, 122, 100), (122, 214, 170), (196, 164, 128), (164, 196, 142), (270, 70, 95), (70, 270, 175)))
    s += at(172, 104, gulab(27)) + at(104, 172, gulab(28)) + at(156, 156, gulab(23)) + ''.join(at(x, y, bela(r)) for x, y, r in ((206, 78, 21), (78, 206, 21), (138, 132, 20), (236, 104, 16), (104, 236, 16), (188, 142, 15), (142, 188, 15)))
    return 330, 330, s + at(74, 74, gulab(44)) + at(128, 48, bela(24)) + at(48, 128, bela(24)) + at(36, 36, gulab(27))
def sarus():
    """The state bird, tall as a man, among the reeds."""
    G, D, H, LEG = ('#75808c', '#c3ccd2'), ('#3e4854', '#7b8894'), ('#8f1a16', '#dd4a32'), '#c9716a'
    s = ''.join(at(x, 292, brushed(bez((0, 0), (R.uniform(-8, 8), -l * .6), (R.uniform(-22, 22), -l), 10), 5.5, R.choice(('#5d8f45', '#89a850', '#3f6b38')))) for x, l in [(R.uniform(60, 285), R.uniform(38, 105)) for _ in range(30)])
    s += pth('M176 206L170 246L178 288M198 206L204 244L196 288', 'none', LEG, 6.5) + pth('M178 288l-20 4M178 288l12 5M196 288l-14 5M196 288l18 4', 'none', LEG, 4) + circ(170.5, 246, 5, '#a8544f') + circ(203.5, 244, 5, '#a8544f')
    s += ''.join(at(226 + k * 3, 160 + k * 5, petal(74 - k * 4, 11, D if k % 2 else G, False, False) + brushed([(0, -6), (0, -60 + k * 4)], 1.4, '#e6ebee'), 146 - k * 9) for k in range(6))
    s += pth('M118 154C130 122 180 124 222 144C256 160 262 186 226 204C184 222 128 206 118 152Z', grad(G))
    neck = bez((132, 156), (84, 128), (106, 78), 14) + bez((106, 78), (118, 52), (98, 40), 10)[1:]; s += pth('M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in neck), 'none', '#aab4bb', 21) + pth('M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in neck[13:]), 'none', '#c0342a', 19)
    for x, y in neck[:15]: s += ''.join(at(x + R.uniform(-9, 9), y + R.uniform(-7, 7), brushed([(0, 0), (R.uniform(-2, 2), 10)], 2.6, R.choice(('#dfe5e8', '#8d99a3', '#c5ced4'))), 0) for _ in range(6))
    for x, y in neck[14:]: s += ''.join(at(x + R.uniform(-8, 8), y + R.uniform(-5, 5), brushed([(0, 0), (R.uniform(-2, 2), 7)], 2.4, R.choice(('#e2573a', '#97201a', '#c93a2a'))), 0) for _ in range(5))
    for row in range(7):
        for k in range(8): u = k / 7; s += at(130 + row * 14 + u * 8, 128 + row * 5 + u * (54 - row * 3), petal(30 + row * 2.5, 8.5, D if row == 6 or (row * 3 + k) % 7 == 0 else G, False, False) + brushed([(0, -4), (0, -25)], 1, '#eef2f4'), 112 + R.uniform(-6, 6))
    s += pth('M112 36C108 18 84 18 78 32C74 46 90 56 104 52C112 50 114 44 112 36Z', grad(H)) + pth('M84 24C92 16 106 18 110 28C102 24 92 24 84 24Z', '#c7cbb4') + pth('M82 32C62 36 42 44 26 53C44 54 66 50 86 45Z', grad(('#5b6250', '#a5aa8c'))) + brushed(bez((82, 41), (56, 45), (28, 53)), 1.6, '#3b4034')
    return 310, 300, s + circ(93, 33, 5, '#f0a020') + circ(93, 33, 2.8, '#0c0b0d') + circ(91.8, 31.8, 1.1, '#fff')
def stamp_lucknow():
    """No country's stamp: the great gateway at sunrise, with perforated edges."""
    holes = ''.join(circ(x, y, 3.6, '#000') for k in range(0, 13) for x, y in ((k * 10, 0), (k * 10, 150))) + ''.join(circ(x, k * 10, 3.6, '#000') for k in range(0, 16) for x in (0, 120)); s = f'<mask id="perf"><rect width="120" height="150" fill="#fff"/>{holes}</mask><g mask="url(#perf)">' + rect(0, 0, 120, 150, '#f4ead2') + rect(11, 11, 98, 128, grad(('#f2c08a', '#c6808e'))) + circ(84, 44, 12, '#f9e3a8')
    s += rect(11, 92, 98, 34, '#8b5a34') + ''.join(pth(f'M{x} 126V108Q{x + 4} 100 {x + 8} 108V126Z', '#4a2a1c') for x in (14, 25, 87, 98)) + pth('M28 126V84C28 62 44 48 60 34C76 48 92 62 92 84V126Z', '#b98242') + pth('M36 126V86C36 70 48 58 60 48C72 58 84 70 84 86V126Z', '#f1dfb4') + pth('M43 126V90C43 78 51 69 60 61C69 69 77 78 77 90V126Z', '#7a4326') + pth('M52 126V108Q60 96 68 108V126Z', '#f2c08a')
    s += ''.join(brushed([(60 + q * 32 * math.sin(t), 84 - 44 * math.cos(t) - 1), (60 + q * 37 * math.sin(t), 84 - 51 * math.cos(t) - 1)], 2.2, '#8b5a34') for q in (-1, 1) for t in [k * .22 for k in range(7)]) + rect(56, 25, 8, 10, '#b98242') + circ(60, 24, 5, '#b98242') + rect(11, 126, 98, 13, '#5c7a45')
    return 120, 150, s + rect(11, 11, 98, 128, 'none', f'stroke="{GULAB[0]}" stroke-width="2.6"') + rect(15, 15, 90, 120, 'none', f'stroke="{CREAM}" stroke-width="1"') + '</g>'

# ---------------------------------------------------------------- from drawing to painting
def chrome(img, W, H, kind, q=.8):
    """Any picture to PNG or WebP."""
    with tempfile.TemporaryDirectory() as t:
        open(f'{t}/p.html', 'w').write('<!doctype html><body><script>const i = new Image(); i.onload = () => { const c = document.createElement("canvas"); c.width = %d; c.height = %d; const x = c.getContext("2d"); x.imageSmoothingQuality = "high"; x.drawImage(i, 0, 0, %d, %d); document.body.textContent = "#" + c.toDataURL("image/%s", %s).split(",")[1] + "#" }; i.src = "%s"</script>' % (W, H, W, H, kind, q, img))
        dom = subprocess.run([CHROME, '--headless=new', '--disable-gpu', f'--user-data-dir={t}/u', '--virtual-time-budget=20000', '--dump-dom', f'file://{t}/p.html'], check=True, capture_output=True, text=True).stdout
    return base64.b64decode(dom.split('#')[-2])
def svg(w, h, s, k=1): return 'data:image/svg+xml;base64,' + base64.b64encode(f'<svg xmlns="http://www.w3.org/2000/svg" width="{round(w * k)}" height="{round(h * k)}" viewBox="0 0 {w} {h}"><defs>{"".join(DEFS)}</defs>{s}</svg>'.encode()).decode()
def paint(*a): subprocess.run([f'{BLENDER}/Resources/5.3/python/bin/python3.13', f'{HERE}/paint.py', *map(str, a)], check=True)
def write(name, img, W, H, q):
    data = chrome('data:image/png;base64,' + base64.b64encode(open(img, 'rb').read()).decode(), W, H, 'webp', q); assert data[8:12] == b'WEBP'; os.makedirs(os.path.dirname(f'{OUT}/{name}'), exist_ok=True); open(f'{OUT}/{name}.webp', 'wb').write(data); print(name, (W, H), len(data) // 1024, 'KB', flush=True)
def scene(city, name, shape):
    f = f'{RENDER}/{city}/{name}-{shape}'
    if not os.path.exists(f'{f}.exr'): os.makedirs(os.path.dirname(f), exist_ok=True); subprocess.run([f'{BLENDER}/MacOS/Blender', '-b', '--factory-startup', '-P', f'{ROOT}/blender/postcards/{CITIES[city]["scenes"]}', '--', name, os.path.dirname(f), '48'], check=True, capture_output=True)
    return f'{f}.png', '--exr', f'{f}.exr'
# art: each drawing, its size when painted, its size when saved, quality, how fine the brush. cards: place, tone, more for the painter
CITIES = {
    'srinagar': dict(scenes='scenes.py', foot='lake', art={'border': (border, 2.4, 1.2, .74, 1.1), 'corner': (corner, 3, 1.7, .76, 1.5), 'bird': (kingfisher, 3, 1.3, .8, 1.6), 'stamp': (stamp, 5, 1.8, .8, .7)},
        marks={'1947': ('26 OCT', '1947'), '1990': ('JAN', '1990'), '2024': ('8 OCT', '2024')}, cards={'1947': ('Srinagar airfield', '#3a2413', ()), '1990': ('The Valley', '#1b2138', ('--snow',)), '2024': ('Voting day', '#4a2412', ())}),
    'delhi': dict(scenes='scenes_delhi.py', foot='roofs', art={'border': (tiles, 2.4, 1.2, .74, .9), 'corner': (patang, 3, 1.7, .76, 1.4), 'bird': (pigeon, 3, 1.3, .8, 1.5), 'stamp': (stamp_delhi, 5, 1.8, .8, .7)},
        marks={'1984': ('NOV', '1984'), '2020': ('FEB', '2020'), '2026': ('25 JUL', '2026')}, cards={'1984': ('East Delhi', '#2a1210', ()), '2020': ('North East Delhi', '#1d1f25', ()), '2026': ('Jantar Mantar', '#4a1a12', ())}),
    'lucknow': dict(scenes='scenes_lucknow.py', foot='rumi', art={'border': (chikan, 2.4, 1.2, .74, .8), 'corner': (dupatta, 3, 1.7, .76, 1.3), 'bird': (sarus, 3, 1.3, .8, 1.5), 'stamp': (stamp_lucknow, 5, 1.8, .8, .7)},
        marks={'1995': ('2 JUN', '1995'), '2010': ('27 OCT', '2010'), '2020': ('30 SEP', '2020')}, cards={'1995': ('State Guest House', '#161a30', ()), '2010': ('Morning walk', '#3a2a1c', ()), '2020': ('Special court', '#2c160c', ())}),
}
def names(city): c = CITIES[city]; return [*c['art'], *(f'mark-{y}' for y in c['marks']), 'paper', 'foot', *(y + s for y in c['cards'] for s in ('', '-tall'))]
def save(path):
    """`paper` is shared by all cities, so it has no folder."""
    city, name = path.split('/') if '/' in path else ('srinagar', path); c = CITIES[city]; seed = names(city).index(name) + 1; R.seed(seed); DEFS.clear()
    with tempfile.TemporaryDirectory() as t:
        a, b = f'{t}/a.png', f'{t}/b.png'; year = name[:4]
        if year in c['cards']:
            place, tone, more = c['cards'][year]; shape, W, H = ('tall', 760, 884) if name.endswith('tall') else ('wide', 960, 787); src, *exr = scene(city, year, shape); open(a, 'wb').write(chrome(svg(*letters(W, H, year, place, tone)), W, H, 'png')); paint(src, b, *exr, '--letters', a, '--seed', seed, *more); write(path, b, W, H, .72)
        elif name == 'foot': src, *exr = scene(city, c['foot'], 'foot'); paint(src, b, *exr, '--wash', '--seed', seed); write(path, b, 1360, 468, .45)
        elif name == 'paper': paint('1200x900', b, '--seed', seed); write(path, b, 1200, 900, .72)
        elif name.startswith('mark-'): w, h, s = mark(city.upper(), *c['marks'][name[5:]]); open(b, 'wb').write(chrome(svg(w, h, s, 2), w * 2, h * 2, 'png')); write(path, b, w * 2, h * 2, .7)
        else: draw, k, k2, q, fine = c['art'][name]; w, h, s = draw(); open(a, 'wb').write(chrome(svg(w, h, s, k), round(w * k), round(h * k), 'png')); paint(a, b, '--flat', '--fine', fine, '--seed', seed); write(path, b, round(w * k2), round(h * k2), q)
if __name__ == '__main__':
    for n in sys.argv[1:] or ['paper', *(f'{c}/{n}' for c in CITIES for n in names(c) if n != 'paper')]: save(n)
