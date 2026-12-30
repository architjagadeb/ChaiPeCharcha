"""Makes the pictures of the Kashmir postcards and of their papier-mache page: python3 draw.py [name ...]
Scenes come from blender/postcards/scenes.py, flowers and lettering are drawn here as SVG, and paint.py paints over both, stroke by stroke.
Saved as WebP in web/public/postcards. The renders are kept in render/, so a repaint is quick; delete them after changing a scene."""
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
def mark(*date):
    """A cancellation in worn black ink."""
    s = '<defs><path id="ring" d="M-31 0A31 31 0 0 1 31 0"/><filter id="ink" x="-20%" y="-20%" width="140%" height="140%"><feTurbulence type="fractalNoise" baseFrequency=".045" numOctaves="3" seed="4" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="2.4" result="d"/><feTurbulence type="fractalNoise" baseFrequency=".32" numOctaves="2" seed="8"/><feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -7 5"/><feComposite in="d" operator="in"/></filter></defs>'
    s += '<g filter="url(#ink)" transform="translate(54 52) rotate(-11)" fill="none" stroke="#1d1b22" stroke-width="2.7"><circle r="43"/><circle r="25" stroke-width="1.6"/>' + ''.join(f'<path d="M48 {y}q13 -7 26 0t26 0t26 0t26 0"/>' for y in (-24, -12, 0, 12, 24)) + '<g fill="#1d1b22" stroke="none" font-family="Courier New, Courier, monospace" font-weight="700" text-anchor="middle"><text font-size="13" letter-spacing="1.5"><textPath href="#ring" startOffset="50%">SRINAGAR</textPath></text>'
    return 220, 110, s + f'<text y="-2" font-size="13">{date[0]}</text><text y="12" font-size="13">{date[1]}</text></g></g>'
def letters(w, h, year, place, tone):
    y = h * .885; k = w / 960 if w > 800 else .9; text = lambda q, size, font, t, more='': f'<text x="{q:.0f}" y="{y:.0f}" font-size="{size * k:.0f}" font-family="{font}" {more} fill="#f7ebcd" stroke="{tone}" stroke-width="{size * k * .085:.1f}" paint-order="stroke" stroke-linejoin="round">{t}</text>'
    x, x2, a, b = (w * .068, w * .935, 'start', 'end') if int(year) < 2000 else (w * .935, w * .068, 'end', 'start'); big = text(x, 106, 'Rockwell, Georgia, serif', year, f'font-weight="700" letter-spacing="-1" text-anchor="{a}"')      # on the side with nobody in it
    return w, h, f'<g transform="translate({3 * k} {4 * k})" opacity=".5">' + big.replace('#f7ebcd', tone) + '</g>' + big + text(x2, 66, 'SignPainter, Brush Script MT, cursive', place, f'text-anchor="{b}"')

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
    data = chrome('data:image/png;base64,' + base64.b64encode(open(img, 'rb').read()).decode(), W, H, 'webp', q); assert data[8:12] == b'WEBP'; os.makedirs(OUT, exist_ok=True); open(f'{OUT}/{name}.webp', 'wb').write(data); print(name, (W, H), len(data) // 1024, 'KB', flush=True)
def scene(name, shape):
    if not os.path.exists(f'{RENDER}/{name}-{shape}.exr'): os.makedirs(RENDER, exist_ok=True); subprocess.run([f'{BLENDER}/MacOS/Blender', '-b', '--factory-startup', '-P', f'{ROOT}/blender/postcards/scenes.py', '--', name, RENDER, '48'], check=True, capture_output=True)
    return f'{RENDER}/{name}-{shape}.png', '--exr', f'{RENDER}/{name}-{shape}.exr'
CARDS = {'1947': ('Srinagar airfield', '#3a2413', ()), '1990': ('The Valley', '#1b2138', ('--snow',)), '2024': ('Voting day', '#4a2412', ())}
# Drawing, its size when painted, its size when saved, quality, how fine the brush
FLAT = {'border': (border, 2.4, 1.2, .74, 1.1), 'corner': (corner, 3, 1.7, .76, 1.5), 'kingfisher': (kingfisher, 3, 1.3, .8, 1.6), 'stamp': (stamp, 5, 1.8, .8, .7)}
MARKS = {'mark-1947': ('26 OCT', '1947'), 'mark-1990': ('JAN', '1990'), 'mark-2024': ('8 OCT', '2024')}
def save(name, seed):
    R.seed(seed); DEFS.clear()
    with tempfile.TemporaryDirectory() as t:
        a, b = f'{t}/a.png', f'{t}/b.png'
        if name[:4] in CARDS:
            place, tone, more = CARDS[name[:4]]; shape, W, H = ('tall', 760, 884) if name.endswith('tall') else ('wide', 960, 787); open(a, 'wb').write(chrome(svg(*letters(W, H, name[:4], place, tone)), W, H, 'png')); paint(*scene(name[:4], shape)[:1], b, *scene(name[:4], shape)[1:], '--letters', a, '--seed', seed, *more); write(name, b, W, H, .72)
        elif name == 'foot': src, *exr = scene('lake', 'foot'); paint(src, b, *exr, '--wash', '--seed', seed); write(name, b, 1360, 468, .45)
        elif name == 'paper': paint('1200x900', b, '--seed', seed); write(name, b, 1200, 900, .72)
        elif name in MARKS: w, h, s = mark(*MARKS[name]); open(b, 'wb').write(chrome(svg(w, h, s, 2), w * 2, h * 2, 'png')); write(name, b, w * 2, h * 2, .7)
        else: draw, k, k2, q, fine = FLAT[name]; w, h, s = draw(); open(a, 'wb').write(chrome(svg(w, h, s, k), round(w * k), round(h * k), 'png')); paint(a, b, '--flat', '--fine', fine, '--seed', seed); write(name, b, round(w * k2), round(h * k2), q)
NAMES = [*FLAT, *MARKS, 'paper', 'foot', *(c + s for c in CARDS for s in ('', '-tall'))]
if __name__ == '__main__':
    for n in sys.argv[1:] or NAMES: save(n, NAMES.index(n) + 1)
