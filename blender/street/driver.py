"""The auto's driver, awake: the sleeper from people.py with joints, so that he can sit up, pull the starter and drive off.
Also his pillow, the starter lever and the exhaust pipe. Writes web/public/street/driver.glb.
Run: blender -b --factory-startup -P driver.py            (bake and write)
     blender -b --factory-startup -P driver.py -- out.png (just look)
He is modelled half sitting, facing -y, with his hips at z 1. web/src/scene/WakingAuto.tsx moves him."""
import os, sys, math, json, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import *; import mats as m, street, people, traffic, bpy, numpy as np
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../web/public/street/driver.glb'))
S = 'driver'
BONES = [('hips', None, (0, 0, 1)), ('chest', 'hips', (0, 0, 1.12)), ('head', 'chest', (0, -.01, 1.47))]
for t, s in (('R', -1), ('L', 1)):
    BONES += [('upper' + t, 'chest', (s * .16, 0, 1.40)), ('fore' + t, 'upper' + t, (s * .23, -.07, 1.15)), ('hand' + t, 'fore' + t, (s * .21, -.27, 1.02)),
              ('thigh' + t, 'hips', (s * .085, 0, .99)), ('shin' + t, 'thigh' + t, (s * .1, -.29, .70)), ('foot' + t, 'shin' + t, (s * .1, -.29, .30))]
AT = {n: V(p) for n, _, p in BONES}; NAMES = [b[0] for b in BONES]

def follow(o, chain, soft=.05):
    """The object's points follow a chain of joints, easing from one to the next around each."""
    me = o.data; J, W = (me.attributes.new(q, 'FLOAT_COLOR', 'POINT') for q in ('joints', 'weights'))
    for i, v in enumerate(me.vertices):
        w = [1.]
        for k, b in enumerate(chain[1:], 1):
            into = AT[b] - AT[chain[k - 1]]; end = next((AT[c] for c in chain[k + 1:k + 2]), AT[b] + into); d = (into.normalized() + (end - AT[b]).normalized()).normalized()
            t = people.smooth(-soft, soft, (v.co - AT[b]).dot(d)); w = [x * (1 - t) for x in w] + [t]
        f = sorted(zip(w, (NAMES.index(b) for b in chain)), reverse=True)[:4]; f += [(0, 0)] * (4 - len(f)); J.data[i].color = [q[1] for q in f]; W.data[i].color = [q[0] for q in f]

def driver():
    people.S = S; T = (.27, .14, .08); K = people.skin(T); C = m.cloth((.42, .47, .52)); P = m.cloth((.12, .12, .15)); blob = people.blob
    start = lambda: len(group.setdefault(S, []))
    def tie(n0, *chain, soft=.05): [follow(o, chain, soft) for o in group[S][n0:]]
    n = start(); blob(C, [('l', [(0, 0, 1.0), (0, -.01, 1.14), (0, 0, 1.31)], [.125, .13, .125]), ('b', (0, -.03, 1.12), .12, (1.1, .95, 1.1)), ('l', [(-.15, 0, 1.385), (0, 0, 1.40), (.15, 0, 1.385)], [.066, .08, .066])], .013, 4, .6, None, .024); tie(n, 'hips', 'chest', soft=.09)
    n = start(); blob(P, [('b', (0, 0, .985), .13, (1.12, .95, .8))], .013, 4, .6, None, .012); tie(n, 'hips')
    for t, s in (('R', -1), ('L', 1)):
        a, e, w = (AT[k + t] for k in ('upper', 'fore', 'hand')); h, k, f = (AT[q + t] for q in ('thigh', 'shin', 'foot')); mid = e.lerp(w, .3)
        n = start(); blob(C, [('l', [tuple(a), tuple(e), tuple(mid)], [.064, .056, .054])], .012, 4, .7, None, .018); tie(n, 'chest', 'upper' + t, 'fore' + t)
        n = start(); blob(K, [('l', [tuple(e.lerp(w, .2)), tuple(w)], [.043, .031])], .009, 3, .7); tie(n, 'fore' + t)
        n = start(); people.hand(K, tuple(w), tuple(w + (w - e).normalized() * .15), None); tie(n, 'hand' + t)
        n = start(); blob(P, [('l', [tuple(h), tuple(k), tuple(f + V((0, 0, .03)))], [.098, .074, .054])], .013, 4, .7, None, .018); tie(n, 'hips', 'thigh' + t, 'shin' + t)
        n = start(); blob(K, [('l', [tuple(f + V((0, 0, .05))), tuple(f + V((0, 0, -.045)))], [.042, .038]), ('l', [tuple(f + V((0, .01, -.045))), tuple(f + V((0, -.1, -.05))), tuple(f + V((0, -.165, -.055)))], [.036, .037, .027])]
                              + [('b', tuple(f + V(((o - 2) * .0145, -.197 + .006 * abs(o - 1), -.055))), .0105) for o in range(5)], .008, 2, .7); tie(n, 'foot' + t)
    n = start(); blob(K, [('l', [(0, 0, 1.41), (0, -.012, 1.52)], [.054, .052])], .009, 2, .6); tie(n, 'chest', 'head', soft=.04)
    n = start(); people.head(people.turn((0, -.02, 1.605)), T, 1.1); tie(n, 'head')
    # The cloth that lay on his belly stays in his lap
    n = start(); G = people.check((.05, .12, .3), (.6, .56, .48), (300, 300)); people.uvs(people.strip(G, [(-.17, -.05, 1.07), (-.12, -.135, 1.075), (0, -.17, 1.08), (.12, -.135, 1.075)], .16, None, (0, .1, 1), .008), lambda c: (c.x, c.y + c.z)); tie(n, 'hips')

def pillow(): people.S = S; people.blob(m.cloth((.34, .3, .24)), [('b', (.8, .05, 1.1), .13, (1, 1.9, .55))], .013, 3, .6, None, .02)
def lever():
    """The starter, a rod turning about the origin with its grip up."""
    C, K = m.gloss((.55, .55, .55), .3, .8), m.gloss((.02, .02, .022), .5); cyl(S, C, (0, -.03, 0), (0, .03, 0), .034, n=16); tube(S, C, [(0, 0, 0), (0, 0, .15), (-.012, 0, .27)], .0125, 8); people.S = S
    tube(S, m.gloss((.5, .03, .02), .35), [(-.012, 0, .25), (-.018, 0, .37)], .021, 12); ball(S, m.gloss((.5, .03, .02), .35), (-.018, 0, .375), .024)
    box(S, K, (0, 0, -.035), (.11, .1, .05), .012)
def pipe():
    """The silencer under the tail, its mouth out behind."""
    C, K = m.gloss((.42, .4, .38), .45, .5), m.gloss((.01, .01, .01), .9); cyl(S, C, (.95, -.42, .3), (1.27, -.42, .3), .052, n=16); tube(S, C, [(1.25, -.42, .3), (1.38, -.42, .3), (1.47, -.42, .27)], .025, 10); ball(S, K, (1.468, -.42, .27), .021)

if __name__ == '__main__':
    look = '--' in sys.argv; traffic.BONES = BONES
    if look:
        out = sys.argv[-1]; sc = traffic.setup(); driver(); street.camera(); street.cycles(24); cam = sc.camera; cam.data.angle = math.radians(26); sc.render.resolution_x, sc.render.resolution_y = 620, 760
        for name, p in {'front': (.9, -2.9, 1.5), 'side': (3, -.3, 1.2)}.items():
            cam.location = p; cam.rotation_euler = (V((0, -.08, 1)) - V(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = out.replace('.png', f'_{name}.png'); bpy.ops.render.render(write_still=True)
    else:
        for name, build in dict(driver=driver, pillow=pillow, lever=lever, pipe=pipe).items():
            sc = traffic.setup(); build(); street.camera(); sc.camera.location = (.4, -6, 1.8); street.cycles(96); parts = group[S]; bpy.ops.object.select_all(action='DESELECT')
            for o in parts: o.select_set(True)
            bpy.context.view_layer.objects.active = parts[0]; len(parts) > 1 and bpy.ops.object.join(); o = bpy.context.object; me = o.data; J = W = None
            if name == 'driver':
                J, w = (np.array([d.color[:] for d in me.attributes[k].data]) for k in ('joints', 'weights')); W = np.round(w / w.sum(1, keepdims=True) * 255); W[np.arange(len(W)), W.argmax(1)] += 255 - W.sum(1); J, W = np.round(J).astype(np.uint8), W.astype(np.uint8)
            traffic.write(name, o, traffic.bake(o, sc), J, W)
        blob_, GL = traffic.blob, traffic.GL
        while len(blob_) % 4: blob_.append(0)
        GL['buffers'][0]['byteLength'] = len(blob_); j = json.dumps(GL, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
        open(OUT, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob_)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob_), 0x004E4942) + blob_); print('DRIVER wrote', os.path.getsize(OUT) // 1024, 'KB')
