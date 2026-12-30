"""Paints a picture stroke by stroke, the way gouache goes on paper: broad washes, then smaller strokes that follow the shapes.
Run with Blender's Python, which has numpy and OpenImageIO: paint.py in.png out.png [--exr scene.exr] [--letters letters.png] [--snow] [--seed n] [--fine 1.0]
--flat: a drawing with a clear background, such as a flower. Only the drawing is painted, and the background stays clear.
--wash: a scene without its sky, for the foot of the page.
paint.py 1200x900 out.png makes a sheet of old paper."""
import argparse, math, os, sys
import numpy as np, OpenImageIO as oiio
def load(p):
    a = oiio.ImageBuf(p).get_pixels(oiio.FLOAT)
    if a.shape[2] == 4: a = np.dstack([a[..., :3] / np.maximum(a[..., 3:], 1e-3), a[..., 3]])     # it comes multiplied by its alpha
    return a
def layer(p, name):
    i = oiio.ImageInput.open(p); n = 0
    while i.seek_subimage(n, 0):
        if name in i.spec().channelnames[0]: return i.read_image(n, 0, 0, i.spec().nchannels, oiio.FLOAT)
        n += 1
def save(p, a):
    h, w, c = a.shape; a = np.clip(a, 0, 1); a = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]) if c == 4 else a; o = oiio.ImageOutput.create(p); o.open(p, oiio.ImageSpec(w, h, c, oiio.UINT8)); o.write_image(np.ascontiguousarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))); o.close()
def blur(a, s):
    """Gaussian, along both axes."""
    if s < .3: return a.copy()
    r = max(1, int(s * 2.6)); k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * s * s)); k /= k.sum(); a = a.astype(np.float32); flat = a.ndim == 2; a = a[..., None] if flat else a
    for ax in (0, 1):
        n = a.shape[ax]; L = n + 2 * r; F = np.fft.rfft(np.pad(a, [(r, r) if i == ax else (0, 0) for i in range(3)], 'edge'), axis=ax, n=L + 2 * r); K = np.fft.rfft(k, n=L + 2 * r); q = np.fft.irfft(F * K.reshape([-1 if i == ax else 1 for i in range(3)]), axis=ax, n=L + 2 * r); a = np.take(q, range(2 * r, 2 * r + n), axis=ax).astype(np.float32)
    return a[..., 0] if flat else a
def noise(h, w, s, g, sx=None):
    """Smooth noise about 0, roughly -1 to 1, with features s pixels across."""
    sx = sx or s; H, W = int(h / s) + 4, int(w / sx) + 4; q = g.standard_normal((H, W)); y, x = np.arange(h) / s, np.arange(w) / sx; yi, xi = y.astype(int), x.astype(int); fy, fx = y - yi, x - xi; fy, fx = (fy * fy * (3 - 2 * fy))[:, None], (fx * fx * (3 - 2 * fx))[None]
    a = q[yi][:, xi] * (1 - fx) + q[yi][:, xi + 1] * fx; b = q[yi + 1][:, xi] * (1 - fx) + q[yi + 1][:, xi + 1] * fx; return ((a * (1 - fy) + b * fy) * .8).astype(np.float32)
def fractal(h, w, s, g, n=4): return sum(noise(h, w, max(1.01, s / 2 ** i), g) * .55 ** i for i in range(n)) / 1.7
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
lum = lambda a: a[..., 0] * .3 + a[..., 1] * .59 + a[..., 2] * .11

def brushes(g, n=26, L=128, W=40):
    """Marks of a flat bristle brush: solid where it lands, streaky and broken where the paint runs out."""
    out = []; v = np.linspace(-1, 1, W)[:, None]; u = np.linspace(0, 1, L)[None]
    for i in range(n):
        hair = noise(W, L, 2.1, g, 46) * .7 + noise(W, L, 1.2, g, 70) * .5; edge = 1 - step(.72, .98, np.abs(v) + .1 * noise(W, L, 6, g, 20) + .12 * step(.6, 1, u)); dry = g.uniform(.1, .95)
        start = step(0, .07, u + .035 * noise(W, L, 3, g, 400)); end = 1 - step(.78, 1, u + .13 * noise(W, L, 2.2, g, 400)); a = edge * start * end * np.clip(1.12 - dry * step(.25, 1, u) * (.62 + hair * .75), 0, 1); out.append((np.clip(a, 0, 1).astype(np.float32), (hair * (.5 + .5 * a)).astype(np.float32)))
    return out

def paint(img, g, alpha=None, normal=None, fine=1., layers=None, wild=1.):
    """Returns the painted picture, how thickly the paint lies, and how much of the paper it covers."""
    h, w = img.shape[:2]; B = brushes(g); canvas = np.zeros_like(img); high = np.zeros((h, w), np.float32); cover = np.zeros((h, w), np.float32)
    # Strokes run along edges; where there are none, they drift, mostly level
    l = blur(lum(img), 1.2); gy, gx = np.gradient(l)
    if normal is not None:
        for c in range(3): ny, nx = np.gradient(blur(normal[..., c], 1.)); gx, gy = gx + .12 * nx, gy + .12 * ny
    xx, yy, xy = blur(gx * gx, 5), blur(gy * gy, 5), blur(gx * gy, 5); ang = .5 * np.arctan2(2 * xy, xx - yy) + math.pi / 2; force = np.sqrt((xx - yy) ** 2 + 4 * xy * xy); sure = np.clip(force / (np.percentile(force, 80) + 1e-9), 0, 1)
    drift = .5 * noise(h, w, 120, g) + .16 * noise(h, w, 30, g); cs, sn = sure * np.cos(2 * ang) + (1 - sure) * np.cos(2 * drift), sure * np.sin(2 * ang) + (1 - sure) * np.sin(2 * drift); ang = .5 * np.arctan2(sn, cs)
    for R, gap, need, op in layers or ((36, .6, 0, .95), (19, .6, .1, .93), (10, .68, .1, .92), (5, .8, .11, .93), (2.6, .9, .12, .95), (1.6, 1., .15, .95)):
        R = R * fine; ref = blur(img, R * .42); s = R * gap * 1.5; ys, xs = np.meshgrid(np.arange(s / 2, h + s / 2, s), np.arange(s / 2, w + s / 2, s), indexing='ij'); P = np.stack([ys.ravel(), xs.ravel()], 1) + g.uniform(-.5, .5, (ys.size, 2)) * s
        P[:, 0] = P[:, 0].clip(0, h - 1); P[:, 1] = P[:, 1].clip(0, w - 1); I = P.astype(int); bad = np.sqrt(np.maximum(0, blur((canvas - ref) ** 2, R * .4)).sum(2)) if need else None
        if need: P = P[bad[I[:, 0], I[:, 1]] > need * g.uniform(.7, 1.3, len(P))]
        if alpha is not None: I = P.astype(int); P = P[alpha[I[:, 0], I[:, 1]] > .45]
        g.shuffle(P); tone = fractal(h, w, 60, g)
        for y, x in P:
            iy, ix = int(y), int(x); a = ang[iy, ix] + g.normal(0, .13 * wild); c = ref[iy, ix].copy(); ca, sa = math.cos(a), math.sin(a); n = [0, 0]
            # As long as the colour under it lasts
            for q, d in enumerate((-1, 1)):
                for k in range(1, 5):
                    yy_, xx_ = int(y + d * sa * R * k * .95), int(x + d * ca * R * k * .95)
                    if not (0 <= yy_ < h and 0 <= xx_ < w) or np.abs(ref[yy_, xx_] - c).sum() > .15 + .012 * R or (alpha is not None and alpha[yy_, xx_] < .5): break
                    n[q] = k
            L0, L1 = (n[0] + .75) * R * .95, (n[1] + .75) * R * .95; hw = R * g.uniform(.42, .7); q = g.normal(0, 1, 3); c = c * (1 + .06 * q[0] * wild) + np.array([.022, 0, -.026]) * q[1] * wild + .025 * tone[iy, ix]
            r = int(max(L0, L1) + hw) + 2; y0, y1, x0, x1 = max(0, iy - r), min(h, iy + r + 1), max(0, ix - r), min(w, ix + r + 1); Y, X = np.ogrid[y0:y1, x0:x1]; dy, dx = Y - y, X - x; u = dx * ca + dy * sa; v = -dx * sa + dy * ca; v = v - q[2] * .1 / R * u * u / 3
            if g.random() < .5: u = -u; L0, L1 = L1, L0
            t = (u + L0) / (L0 + L1); v = v / hw; ok = (t >= 0) & (t < 1) & (np.abs(v) < 1)
            if not ok.any(): continue
            A, H = B[g.integers(len(B))]; tt = (t[ok] * 127).astype(int); vv = ((v[ok] + 1) * 19.5).astype(int); m = A[vv, tt] * op; z = H[vv, tt]
            if alpha is not None: m = m * np.clip(alpha[y0:y1, x0:x1][ok] * 1.5 - .1, 0, 1)
            p = canvas[y0:y1, x0:x1]; p[ok] += (c * (1 + .05 * z[:, None]) - p[ok]) * m[:, None]; p = high[y0:y1, x0:x1]; p[ok] += (z * min(1.6, .6 + R * .05) + .25 - p[ok]) * m; p = cover[y0:y1, x0:x1]; p[ok] = np.maximum(p[ok], m)
    return canvas, high, cover
def pencil(shape, exr, img, g, k=1.):
    """Loose drawing lines, where the scene's depth and shapes break. They do not quite sit on the paint."""
    h, w = shape; e = np.zeros((h, w), np.float32)
    if exr:
        z, N = layer(exr, 'Depth')[..., 0], layer(exr, 'Normal'); z = 1 / np.clip(z, .5, 5000)
        d = np.abs(np.gradient(z)[0]) + np.abs(np.gradient(z)[1]); e = np.maximum(step(.03, .12, d / (z + 1e-6)), .7 * step(.9, 1.8, sum(np.abs(q).sum(2) for q in np.gradient(N))) * step(1 / 45, 1 / 22, z))
    gy, gx = np.gradient(blur(lum(img), .9)); e = np.maximum(e, .75 * step(.05, .13, np.hypot(gx, gy))); e = blur(e, .55); Y, X = np.mgrid[0:h, 0:w]; out = 0
    for q in range(2): dy, dx = (noise(h, w, 45, g) * 2.1 + q * .8, noise(h, w, 45, g) * 2.1 - q * .7); out = np.maximum(out, e[np.clip(Y + dy, 0, h - 1).astype(int), np.clip(X + dx, 0, w - 1).astype(int)] * (1 - .45 * q))
    return out * np.clip(.62 + .5 * fractal(h, w, 70, g) + .3 * noise(h, w, 1.3, g), 0, 1) * k
def paper(h, w, g, c=(.945, .895, .785)):
    fibre = fractal(h, w, 5, g, 3) * .5 + noise(h, w, 1.05, g) * .35; stain = fractal(h, w, 260, g, 5); return np.array(c, np.float32) * (1 + .022 * fibre[..., None]) - np.clip(stain - .1, 0, 1)[..., None] * np.array([.05, .085, .13]), fibre
def grade(a):
    """The colours of an old paintbox: cool shadows, warm lights, nothing quite black or white."""
    l = lum(a)[..., None]; a = l + (a - l) * 1.7; a = np.clip(a, 0, 1) ** .86; a = a + (1 - l) ** 2 * np.array([.018, .012, .05]) + l ** 2 * np.array([.035, .012, -.045]); a = .055 + a * .9; return np.clip(a + .42 * (a - .5) * (1 - np.abs(2 * a - 1)), 0, 1).astype(np.float32)

def main():
    p = argparse.ArgumentParser(); p.add_argument('src'); p.add_argument('out'); p.add_argument('--exr'); p.add_argument('--letters'); p.add_argument('--snow', action='store_true'); p.add_argument('--flat', action='store_true'); p.add_argument('--wash', action='store_true'); p.add_argument('--seed', type=int, default=1); p.add_argument('--fine', type=float, default=1.); p.add_argument('--margin', type=float, default=.032); o = p.parse_args()
    g = np.random.default_rng(o.seed); 
    if not os.path.exists(o.src): w, h = map(int, o.src.split('x')); a, f = paper(h, w, g, (.965, .92, .81)); save(o.out, a * (1 + .012 * noise(h, w, 2.2, g, 7) + .024 * f)[..., None]); return
    src = load(o.src); alpha = src[..., 3] if src.shape[2] == 4 and o.flat else None; img = src[..., :3].astype(np.float32); h, w = img.shape[:2]
    if alpha is not None:       # let the colours run on past the edge, so that no stroke picks up the emptiness
        m = alpha[..., None]; far = blur(img * m, 6) / np.maximum(blur(m, 6), 1e-3); img = np.where(m > .6, img, far); painted, high, cover = paint(img, g, alpha, None, o.fine, ((9, .6, 0, 1), (5, .62, .04, .95), (2.6, .8, .045, .95), (1.5, 1., .06, .96)), .8)
        gy, gx = np.gradient(blur(high, .7)); painted = painted * (1 + .16 * (gx + gy) + .05 * noise(h, w, 1.2, g) + .06 * fractal(h, w, 30, g))[..., None]; a = np.clip(blur(cover, .5) * 1.12, 0, 1) * step(.12, .5, alpha); save(o.out, np.dstack([painted, a])); return
    img = grade(img); normal = layer(o.exr, 'Normal') if o.exr else None
    if o.wash:                  # thin colour on the page itself: it fades out below the peaks' own edge, and pales with distance
        z = layer(o.exr, 'Depth')[..., 0]; land = blur((z < 5000).astype(np.float32), 1.2); painted, high, cover = paint(img, g, land, normal, o.fine); line = pencil((h, w), o.exr, img, g); sheet, fibre = paper(h, w, g); far = step(60, 420, np.where(z < 5000, z, 420))
        gy, gx = np.gradient(blur(high, .8)); painted = painted * (1 + np.clip(.1 * (gx + gy), -.08, .08))[..., None] * (1 - .05 * np.clip(-fibre, 0, 2))[..., None]; painted = painted * (1 - np.array([.62, .6, .55]) * (line * .55)[..., None]); a = step(.25, .8, land + .16 * fractal(h, w, 26, g)) * np.clip(cover * 1.1, 0, 1) * (1 - .3 * far) * np.clip(1 - .12 * np.clip(fibre, 0, 2) - .16 * np.clip(fractal(h, w, 120, g), 0, 1), 0, 1); save(o.out, np.dstack([painted, np.maximum(a, line * .5 * (land > .02))])); return
    painted, high, cover = paint(img, g, None, normal, o.fine); line = pencil((h, w), o.exr, img, g)
    if o.snow:                  # flicked from a stiff brush
        for _ in range(int(w * h / 1500)):
            y, x, r = g.uniform(0, h), g.uniform(0, w), g.choice([1.1, 1.6, 2.3, 3.4], p=[.4, .33, .2, .07]) * o.fine; q = int(r + 3); y0, y1, x0, x1 = max(0, int(y) - q), min(h, int(y) + q), max(0, int(x) - q), min(w, int(x) + q)
            if y1 <= y0 or x1 <= x0: continue
            Y, X = np.ogrid[y0:y1, x0:x1]; t = np.arctan2(Y - y, X - x); m = (1 - step(r - .7, r + .5, np.hypot(Y - y, (X - x) * g.uniform(.85, 1.2)) + .13 * r * np.sin(t * 2 + g.uniform(0, 6))))[..., None] * g.uniform(.6, .95); painted[y0:y1, x0:x1] += (np.array([.93, .945, .95]) - painted[y0:y1, x0:x1]) * m; high[y0:y1, x0:x1] += m[..., 0] * .5
    if o.letters:               # brushed on last, over a darker ghost of themselves
        t = load(o.letters); t = t[..., :4]; Y, X = np.mgrid[0:h, 0:w]; dy, dx = noise(h, w, 26, g) * 1.7, noise(h, w, 26, g) * 1.7; t = t[np.clip(Y + dy, 0, h - 1).astype(int), np.clip(X + dx, 0, w - 1).astype(int)]; hair = noise(h, w, 1.7, g, 34) * .5 + noise(h, w, 9, g) * .3; m = np.clip(t[..., 3] * (1.02 + .3 * np.minimum(0, hair)), 0, 1)[..., None]; painted += (t[..., :3] * (1 + .07 * hair[..., None]) - painted) * m; high += m[..., 0] * (.35 + .4 * hair); line *= 1 - m[..., 0]
    sheet, fibre = paper(h, w, g)
    # Pigment gathers in the hollows of the paper, and thins on its ridges
    thin = np.clip(1 - .15 * np.clip(fibre, 0, 2) - .1 * np.clip(fractal(h, w, 90, g), 0, 1), 0, 1); painted = painted * (1 - .05 * np.clip(-fibre, 0, 2)[..., None]); gy, gx = np.gradient(blur(high, .8)); painted = painted * (1 + np.clip(.13 * (gx + gy), -.1, .1))[..., None]
    # An uneven edge of bare paper
    Y, X = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(X, w - 1 - X), np.minimum(Y, h - 1 - Y)) - o.margin * w; e = e + noise(h, w, 70, g) * 2.6 + np.where(np.minimum(X, w - X) < np.minimum(Y, h - Y), noise(h, w, 13, g, 60), noise(h, w, 60, g, 13)) * 1.7 + noise(h, w, 2.2, g) * .5; inside = step(-.9, 1.1, e)
    out = sheet + (painted - sheet) * (inside * thin * np.clip(cover * 1.15, 0, 1))[..., None]; out = out * (1 - np.array([.62, .6, .55]) * (line * .62 * step(-9, -2, e))[..., None])
    # Seventy years in a drawer: yellowed, rubbed at the corners, creased once
    out = out * np.array([1., .985, .945]); edge = np.minimum(np.minimum(X, w - 1 - X), np.minimum(Y, h - 1 - Y)); corner = np.minimum(np.hypot(np.minimum(X, w - X), np.minimum(Y, h - Y)), 999); out = out * (1 - (.13 * np.exp(-edge / 10.) * (1 + .7 * fractal(h, w, 60, g)))[..., None] * np.array([.6, .9, 1.3]))
    s = [(0, 0), (w, 0), (0, h), (w, h)][o.seed % 4]; d = np.abs((X - s[0]) * (1 if s[0] == 0 else -1) + (Y - s[1]) * (1 if s[1] == 0 else -1) * 1.2 - w * .13 + noise(h, w, 40, g) * 1.5); out = out + (np.exp(-(d / 1.1) ** 2) * .3 * (.6 + .6 * noise(h, w, 5, g)))[..., None] * (np.array([.93, .88, .78]) - out) - (np.exp(-((d - 2.5) / 2) ** 2) * .035)[..., None]
    rub = step(.62, .95, .45 * fractal(h, w, 7, g) + 1.05 * np.exp(-corner / 15.) + .5 * np.exp(-edge / 3.5)); out = out + (rub * .7)[..., None] * (np.array([.93, .885, .79]) - out); save(o.out, out)
if __name__ == '__main__': main()
