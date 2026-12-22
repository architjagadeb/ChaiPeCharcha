"""Mesh helpers. X is right, Y is away from the customer (three.js -z), Z is up."""
import bpy, bmesh, math, random
from mathutils import Vector as V, Matrix, Euler
R = random.Random(7)
group = {}   # bake set name -> objects

def add(me, mat, set_, M=None, smooth=False):
    o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o)
    if M is not None: me.transform(M)
    if 'src' not in me.uv_layers: me.uv_layers.new(name='src')
    if mat: me.materials.append(mat)
    if smooth: me.shade_smooth()
    group.setdefault(set_, []).append(o); return o
def from_bm(bm, name='m'):
    me = bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return me
def box(set_, mat, c, s, bevel=0., rot=(0, 0, 0), M=None, seg=2):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=s, verts=bm.verts)
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(s) * .48), segments=seg, affect='EDGES', profile=.5)
    m = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4()
    return add(from_bm(bm), mat, set_, (M or Matrix()) @ m)
def cyl(set_, mat, a, b, r, r2=None, n=12, M=None, caps=True):
    a, b = V(a), V(b); d = b - a; bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=d.length)
    m = Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    o = add(from_bm(bm), mat, set_, (M or Matrix()) @ m, smooth=False)
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    return o
def tube(set_, mat, pts, r, n=6, M=None):
    """A bent pipe or wire through pts."""
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = max(0, n // 2 - 1)
    s = cu.splines.new('POLY'); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o); me.materials.clear(); return add(me, mat, set_, M, True)
def torus(set_, mat, c, R_, r, axis=(0, 1, 0), M=None, n=28, k=10):
    bm = bmesh.new(); rings = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rings.append([bm.verts.new(((R_ + r * math.cos(b)) * math.cos(a), (R_ + r * math.cos(b)) * math.sin(a), r * math.sin(b))) for b in (2 * math.pi * j / k for j in range(k))])
    for i in range(n):
        for j in range(k): bm.faces.new((rings[i][j], rings[(i + 1) % n][j], rings[(i + 1) % n][(j + 1) % k], rings[i][(j + 1) % k]))
    m = Matrix.Translation(c) @ V(axis).to_track_quat('Z', 'Y').to_matrix().to_4x4(); return add(from_bm(bm), mat, set_, (M or Matrix()) @ m, True)
def ball(set_, mat, c, r, s=(1, 1, 1), M=None, n=12):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=max(6, n // 2), radius=r); bmesh.ops.scale(bm, vec=s, verts=bm.verts)
    return add(from_bm(bm), mat, set_, (M or Matrix()) @ Matrix.Translation(c), True)
def grid(set_, mat, f, nu, nv, M=None, smooth=True, thick=0):
    """Surface from f(u, v) -> point, u and v in 0..1."""
    bm = bmesh.new(); vs = [[bm.verts.new(f(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    if thick: bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=thick)
    me = from_bm(bm)
    if not thick:   # an open sheet: turn its front to the customer
        n = V((0, 0, 0))
        for p in me.polygons: n += p.normal * p.area
        if n.dot(V((0, -.8, .6))) < 0: me.flip_normals()
    return add(me, mat, set_, M, smooth)
def prism(set_, mat, pts, y0, y1, bevel=0., M=None, seg=3):
    """Side profile (x, z) pulled along y."""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y0, z)) for x, z in pts]); r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, y1 - y0, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)])
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=seg, affect='EDGES', profile=.5, clamp_overlap=True)
    return add(from_bm(bm), mat, set_, M, False)
def panel(set_, mat, c, w, h, px, rot=(0, 0, 0), M=None):
    """Flat picture facing the customer. px is x, y, w, h in the signs sheet."""
    x, y, pw, ph = px; bm = bmesh.new(); q = [bm.verts.new(p) for p in ((-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2))]
    f = bm.faces.new(q); uv = bm.loops.layers.uv.new('src')
    for l, t in zip(f.loops, ((x, y + ph), (x + pw, y + ph), (x + pw, y), (x, y))): l[uv].uv = (t[0] / 1024, 1 - t[1] / 2016)
    me = bpy.data.meshes.new('panel'); bm.to_mesh(me); bm.free()
    return add(me, mat, set_, (M or Matrix()) @ Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4())
