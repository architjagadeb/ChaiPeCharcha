"""What passes by or sits about on top of the baked street: the Alto. Writes web/public/street/traffic.glb.
Run: blender -b --factory-startup -P traffic.py            (bake and write)
     blender -b --factory-startup -P traffic.py -- out.png (just look: side, rear and front views)
Everything is lit once by a plain soft sky; the web side tints it for each scene."""
import bpy, os, sys, math, json, struct, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import *; import mats as m, street
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../web/public/street/traffic.glb'))

def curve(pts):
    """Smooth line through (x, value) points."""
    xs, ys = np.array(pts, float).T; d = np.gradient(ys, xs)
    def f(x):
        x = min(xs[-1], max(xs[0], x)); i = min(len(xs) - 2, int(np.searchsorted(xs, x, 'right')) - 1); h = xs[i + 1] - xs[i]; t = (x - xs[i]) / h
        return float((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h * d[i] + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h * d[i + 1])
    return f
sgnpow = lambda v, p: math.copysign(abs(v) ** p, v)

def alto():
    """Small hatchback heading +x, standing at the origin, 3.4 m long. The flag is added on the web side."""
    S = 'alto'; BLUE = (.13, .45, .70); P = m.gloss(BLUE, .3); K = m.gloss((.018, .018, .02), .6); C = m.gloss((.5, .5, .5), .25, .9); G = m.glass(); TR = m.gloss((.01, .011, .012), .5)
    top = curve([(-1.70, .98), (-1.64, 1.06), (-1.46, 1.38), (-1.34, 1.445), (-.7, 1.475), (0, 1.46), (.24, 1.41), (.84, 1.0), (1.2, .93), (1.52, .83), (1.70, .66)])
    wide = curve([(-1.70, .67), (-1.5, .725), (-.8, .745), (.6, .745), (1.3, .72), (1.55, .68), (1.70, .58)])
    lean = lambda z: 1 - .035 * ((z - .62) / .4) ** 2 if z < .92 else .98 - .2 * ((z - .92) / .54) ** 1.15
    def skin(x, a, s=1.):
        """Body point at length x, angle a round the section; s shrinks the section to close the ends."""
        t = top(x); b = .235 + .05 * max(0, abs(x) - 1.3) / .4; h = (t - b) / 2; z = b + h + h * sgnpow(math.sin(a), .3) * s
        return (x, wide(x) * lean(z) * sgnpow(math.cos(a), .3) * s, z)
    N1, N2 = 84, 72
    def shell(u, v):
        i = u * N1; a = 2 * math.pi * v
        if i < 5: s = [.02, .4, .75, .93, .985][int(i)]; p = skin(-1.70, a, s); return (p[0] - .035 * (1 - s ** 6), p[1], p[2])
        if i > N1 - 5: s = [.02, .4, .75, .93, .985][int(round(N1 - i))]; p = skin(1.70, a, s); return (p[0] + .05 * (1 - s ** 4), p[1], p[2])
        return skin(-1.70 + 3.4 * (i - 5) / (N1 - 10), a)
    grid(S, P, shell, N1, N2)
    side = lambda x, z: wide(x) * lean(z)
    def pane(mat, q, s, off=.006, n=12, k=.2):
        """Rounded patch on the side of the body. q: four (x, z) corners, from lower rear, the way round."""
        def f(u, v):
            a, b = 2 * u - 1, 2 * v - 1; a, b = a * math.sqrt(1 - k * b * b), b * math.sqrt(1 - k * a * a); u, v = (a + 1) / 2, (b + 1) / 2
            x, z = ((1 - u) * (1 - v) * q[0][j] + u * (1 - v) * q[1][j] + u * v * q[2][j] + (1 - u) * v * q[3][j] for j in (0, 1)); return (x, s * (side(x, z) + off), z)
        o = grid(S, mat, f, n, n)
        if (o.data.polygons[0].normal.y > 0) != (s > 0): o.data.flip_normals()
    def cross(mat, q, off, back, n=16):
        """Rounded patch across the car, on its sloping back or windscreen. q: (z low, half width low, z high, half width high)."""
        xs = np.linspace(-1.70, -1.30, 200) if back else np.linspace(1.0, .1, 200); zs = np.array([top(x) for x in xs])
        def f(u, v):
            a, b = 2 * u - 1, 2 * v - 1; a, b = a * math.sqrt(1 - .2 * b * b), b * math.sqrt(1 - .2 * a * a); z = q[0] + (q[2] - q[0]) * (b + 1) / 2; w = q[1] + (q[3] - q[1]) * (b + 1) / 2
            return (float(np.interp(z, zs, xs)) + (-off if back else off) , a * w, z + off * .7)
        o = grid(S, mat, f, n, n)
        if (o.data.polygons[0].normal.x < 0) != back: o.data.flip_normals()
    # Glass, each pane with a black rubber edge
    for s in (-1, 1):
        for q in ([(-1.12, .97), (-.3, .95), (-.3, 1.375), (-.98, 1.365)], [(-.2, .95), (.64, .95), (.24, 1.345), (-.2, 1.375)]):
            cx, cz = (sum(p[j] for p in q) / 4 for j in (0, 1)); pane(K, [(cx + (x - cx) * 1.05 + .0, cz + (z - cz) * 1.09) for x, z in q], s, .005); pane(G, q, s, .009)
        # Doors, handles, a rubbing strip, sill, arches and wheels
        for x in (-1.0, -.25, .72): pane(TR, [(x - .005, .33), (x + .005, .33), (x + .005, .93), (x - .005, .93)], s, .003, 6, 0)
        for x in (-.86, -.1): box(S, K, (x, s * (side(x, .85) + .012), .85), (.15, .025, .032), .01)
        pane(K, [(-1.3, .57), (1.25, .57), (1.25, .6), (-1.3, .6)], s, .012, 14, .02); pane(K, [(-.82, .25), (.82, .25), (.82, .31), (-.82, .31)], s, .006, 10, .02)
        for x in (-1.08, 1.13):
            y = s * (side(x, .5) + .004); cyl(S, K, (x, y - s * .3, .27), (x, y, .27), .275, n=36); y += s * .012
            torus(S, m.gloss((.022, .021, .02), .9), (x, y - s * .06, .255), .19, .06, n=36, k=12); cyl(S, m.gloss((.55, .56, .57), .4), (x, y - s * .12, .255), (x, y - s * .012, .255), .155, n=28); cyl(S, K, (x, y - s * .05, .255), (x, y - s * .0, .255), .045, n=16)
            for k in range(8): a = k * math.pi / 4; cyl(S, K, (x + .098 * math.cos(a), y - s * .06, .255 + .098 * math.sin(a)), (x + .098 * math.cos(a), y - s * .008, .255 + .098 * math.sin(a)), .021, n=8)
        # Wing mirrors: the flag's pole is tied to one
        box(S, K, (.56, s * (side(.56, .98) + .03), .985), (.05, .08, .04), .01); box(S, K, (.54, s * (side(.56, .98) + .11), 1.03), (.09, .17, .125), .03, seg=3)
        # Tall lamps at the back, clear above and red below, and the headlamps
        for z, h, c in ((.725, .22, (.36, .008, .01)), (.905, .135, (.7, .42, .42))): box(S, m.gloss(c, .12), (-1.695, s * .575, z), (.1, .175, h), .025, (0, 0, s * .1), seg=3)
        box(S, m.gloss((.8, .82, .82), .1), (1.665, s * .46, .665), (.12, .27, .14), .04, (0, -.2, -s * .22), seg=3); box(S, m.gloss((.75, .3, .04), .2), (1.625, s * .625, .66), (.12, .06, .12), .02, (0, -.2, -s * .4))
    cross(K, (1.02, .60, 1.40, .535), .006, True); cross(G, (1.045, .575, 1.375, .51), .012, True); cross(K, (1.0, .64, 1.40, .52), .004, False); cross(G, (1.025, .61, 1.375, .49), .01, False)
    # Seat backs and the driving mirror, faint behind the rear glass
    dim = m.gloss((.05, .05, .052), .9)
    for y in (-.27, .27): ball(S, dim, (-1.535, y, 1.14), .13, (.22, 1, .75), n=16)
    box(S, dim, (-1.475, 0, 1.32), (.02, .16, .035), .01)
    # Bumpers, grille, number plate, tailgate lock, wiper, exhaust
    for x, d in ((-1.72, -1), (1.7, 1)): box(S, K, (x, 0, .42), (.17, 1.36, .2), .06, seg=4)
    for s in (-1, 1): box(S, K, (-1.52, s * .705, .42), (.4, .05, .18), .02); box(S, K, (1.5, s * .69, .42), (.42, .05, .18), .02)
    box(S, K, (1.735, 0, .665), (.03, .56, .075), .01); box(S, m.gloss((.7, .7, .66), .5), (-1.813, 0, .43), (.012, .44, .1), .004); box(S, m.gloss((.7, .7, .66), .5), (1.79, 0, .42), (.012, .44, .1), .004)
    cyl(S, K, (-1.735, 0, .82), (-1.755, 0, .82), .02, n=16); tube(S, K, [(-1.665, .02, 1.035), (-1.66, .28, 1.09)], .009, 6); cyl(S, C, (-1.62, -.42, .24), (-1.84, -.42, .235), .024, n=12)
    tube(S, K, [(.3, .5, 1.36), (-.35, .52, 1.95)], .006, 5)   # radio aerial

def ground(): box('floor', m.concrete(.12), (0, 0, -.05), (30, 30, .1))
def light():
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.62, .72, .9, 1); b.inputs[1].default_value = .62
    for y in (-5, 5): street.area((0, y, 4.5), (6, 2), 330, (1, .9, .76), (math.radians(48 if y < 0 else -48), 0, 0))
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True); m._cache.clear(); group.clear(); ground(); light()
    sc = bpy.context.scene; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .6; return sc

THINGS = {'alto': alto}
def look(out):
    sc = setup(); alto(); street.camera(); street.cycles(24); cam = sc.camera; cam.data.angle = math.radians(24); sc.render.resolution_x, sc.render.resolution_y = 900, 560
    for name, p in {'side': (0, -10.5, 1.9), 'rear': (-9.5, -1.6, 1.5), 'front': (7.2, -7.0, 2.2)}.items():
        cam.location = p; cam.rotation_euler = (V((0, 0, .75)) - V(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = out.replace('.png', f'_{name}.png'); bpy.ops.render.render(write_still=True)

blob = bytearray(); GL = dict(asset=dict(version='2.0'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], buffers=[{}])
def acc(a, kind, ct, target, norm=False, **kw):
    while len(blob) % 4: blob.append(0)
    GL['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=target, **({'byteStride': a.strides[0]} if target == 34962 else {}))); blob.extend(a.tobytes())
    GL['accessors'].append(dict(bufferView=len(GL['bufferViews']) - 1, componentType=ct, count=len(a), type=kind, normalized=norm, **kw)); return len(GL['accessors']) - 1
def bake(o, sc):
    """Light into the vertices, as 8-bit sRGB, the way bake.py does the scooter."""
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; me = o.data
    at = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = at; sc.render.bake.target = 'VERTEX_COLORS'; sc.render.bake.view_from = 'ACTIVE_CAMERA'; bpy.ops.object.bake(type='COMBINED')
    n = len(me.vertices); c = np.empty(n * 4, np.float32); at.data.foreach_get('color', c); k = math.ceil(math.sqrt(n)); buf = np.ones(k * k * 4, np.float32); buf[:n * 4] = c
    im = bpy.data.images.new('vc', k, k, float_buffer=True); im.pixels.foreach_set(buf); s = sc.render.image_settings; s.file_format = 'PNG'; s.color_mode = 'RGBA'; tmp = bpy.app.tempdir + 'vc.png'; im.save_render(tmp, scene=sc)
    im = bpy.data.images.load(tmp); im.colorspace_settings.name = 'Non-Color'; d = np.empty(k * k * 4, np.float32); im.pixels.foreach_get(d); d = np.round(d[:n * 4].reshape(-1, 4) * 255).astype(np.uint8); d[:, 3] = 255; return d
def write(name, o, col):
    me = o.data; me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t)
    p = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', p); p = p.reshape(-1, 3)[:, [0, 2, 1]] * (1, 1, -1); lo, hi = p.min(0), p.max(0); half = float((hi - lo).max() / 2); mid = (lo + hi) / 2
    q = np.zeros((len(p), 4), np.int16); q[:, :3] = np.round((p - mid) / half * 32767); big = len(p) > 65535
    at = dict(POSITION=acc(q, 'VEC3', 5122, 34962, True, min=q[:, :3].min(0).tolist(), max=q[:, :3].max(0).tolist()), COLOR_0=acc(col, 'VEC4', 5121, 34962, True)); ind = acc(t.astype(np.uint32 if big else np.uint16), 'SCALAR', 5125 if big else 5123, 34963)
    GL['meshes'].append(dict(name=name, primitives=[dict(attributes=at, indices=ind)])); GL['nodes'].append(dict(name=name, mesh=len(GL['meshes']) - 1, translation=[float(x) for x in mid], scale=[half] * 3)); GL['scenes'][0]['nodes'].append(len(GL['nodes']) - 1); print('TRAFFIC', name, len(t) // 3, 'triangles', len(p), 'vertices', flush=True)

if __name__ == '__main__':
    if '--' in sys.argv: look(sys.argv[sys.argv.index('--') + 1])
    else:
        for name, build in THINGS.items():
            sc = setup(); build(); street.camera(); sc.camera.location = (0, -12, 2.5); street.cycles(128); parts = group[name]
            bpy.ops.object.select_all(action='DESELECT')
            for o in parts: o.select_set(True)
            bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); o = bpy.context.object; write(name, o, bake(o, sc))
        while len(blob) % 4: blob.append(0)
        GL['buffers'][0]['byteLength'] = len(blob); j = json.dumps(GL, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
        open(OUT, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob); print('TRAFFIC wrote', os.path.getsize(OUT) // 1024, 'KB')
