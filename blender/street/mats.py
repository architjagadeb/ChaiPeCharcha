"""Procedural materials for the street. All use world position, so parts can be joined freely."""
import bpy, os
HERE = os.path.dirname(os.path.abspath(__file__))
_cache = {}
WET = False   # set by street.build: rain on everything outdoors
INDOOR = ('skin', 'hair', 'check', 'glow', 'curtain', 'glass', 'clear')

class N:
    """Small helper to wire shader nodes."""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True
        s.t = s.m.node_tree; s.t.nodes.clear()
        s.out = s.t.nodes.new('ShaderNodeOutputMaterial'); s.b = s.t.nodes.new('ShaderNodeBsdfPrincipled')
        s.t.links.new(s.b.outputs[0], s.out.inputs[0])
        s.pos = s.t.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    def new(s, t, **k):
        n = s.t.nodes.new(t)
        for a, v in k.items(): setattr(n, a, v)
        return n
    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif isinstance(v, (tuple, list)) and sock.type == 'RGBA' and len(v) == 3: sock.default_value = (*v, 1)
        else: sock.default_value = v
    def scale(s, v):
        n = s.new('ShaderNodeVectorMath', operation='MULTIPLY'); s.set(n.inputs[0], s.pos); n.inputs[1].default_value = v; return n.outputs[0]
    def noise(s, scale=1, stretch=(1, 1, 1), detail=8, rough=.6, lo=.35, hi=.65):
        n = s.new('ShaderNodeTexNoise'); s.set(n.inputs['Vector'], s.scale(stretch)); n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
        return s.ramp(n.outputs[0], lo, hi)
    def ramp(s, v, lo, hi, a=0., b=1.):
        n = s.new('ShaderNodeMapRange'); s.set(n.inputs[0], v)
        for i, x in enumerate((lo, hi, a, b)): n.inputs[i + 1].default_value = x
        return n.outputs[0]
    def math(s, op, a, b=0.):
        n = s.new('ShaderNodeMath', operation=op); s.set(n.inputs[0], a); s.set(n.inputs[1], b); return n.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        n = s.new('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        s.set(n.inputs[0], f); s.set(n.inputs[6], a); s.set(n.inputs[7], b); return n.outputs[2]
    def z(s):
        n = s.new('ShaderNodeSeparateXYZ'); s.set(n.inputs[0], s.pos); return n.outputs[2]
    def bump(s, h, strength=.3, dist=.02):
        n = s.new('ShaderNodeBump'); n.inputs['Strength'].default_value = strength; n.inputs['Distance'].default_value = dist
        s.set(n.inputs['Height'], h); s.t.links.new(n.outputs[0], s.b.inputs['Normal'])
    def wet(s, color, rough):
        """Darker and shinier where rain reaches, most of all on top. The shops and the stall's inside stay dry."""
        p = s.new('ShaderNodeSeparateXYZ'); s.set(p.inputs[0], s.pos); g = s.new('ShaderNodeNewGeometry'); q = s.new('ShaderNodeSeparateXYZ'); s.set(q.inputs[0], g.outputs['Normal'])
        stall = s.math('MULTIPLY', s.math('MULTIPLY', s.ramp(s.math('ABSOLUTE', p.outputs[0]), 2.1, 1.7), s.ramp(p.outputs[1], .9, 1.3)), s.math('MULTIPLY', s.ramp(p.outputs[1], 2.7, 2.5), s.ramp(p.outputs[2], 3.0, 2.9)))
        out = s.math('MULTIPLY', s.math('SUBTRACT', 1, stall), s.ramp(p.outputs[1], 10.95, 10.6)); top = s.ramp(q.outputs[2], -.1, .7, .55, 1)
        w = s.math('MULTIPLY', s.math('MULTIPLY', out, top), s.noise(1.7, (1, 1, .4), lo=.2, hi=.6))
        return s.mix(s.math('MULTIPLY', w, .5), color, (0, 0, 0)), s.math('MULTIPLY', rough, s.math('SUBTRACT', 1, s.math('MULTIPLY', w, .68)))
    def done(s, color, rough=.8, metal=0.):
        if WET and not s.m.name.split('.')[0] in INDOOR + ('asphalt', 'dirt'): color, rough = s.wet(color, rough)
        s.set(s.b.inputs['Base Color'], color); s.set(s.b.inputs['Roughness'], rough); s.set(s.b.inputs['Metallic'], metal); return s.m

def cached(f):
    def w(*a):
        k = (f.__name__, *a)
        if k not in _cache: _cache[k] = f(*a)
        return _cache[k]
    return w
dark = lambda c, f: tuple(x * f for x in c)

@cached
def plaster(c):
    n = N('plaster'); fine = n.noise(9, detail=12)
    col = n.mix(n.noise(.9), c, dark(c, .62)); col = n.mix(n.math('MULTIPLY', fine, .35), col, dark(c, .45))
    streak = n.math('MULTIPLY', n.noise(2.2, (3.2, 3.2, .16), lo=.5, hi=.72), .75)
    col = n.mix(streak, col, (.045, .04, .035))
    grime = n.math('MULTIPLY', n.ramp(n.z(), 1.0, .1), n.noise(3, lo=.25, hi=.6)); col = n.mix(n.math('MULTIPLY', grime, .8), col, (.05, .038, .028))
    # Fallen plaster with brick showing
    br = n.new('ShaderNodeTexBrick'); mp = n.new('ShaderNodeCombineXYZ'); sp = n.new('ShaderNodeSeparateXYZ'); n.set(sp.inputs[0], n.pos)
    n.set(mp.inputs[0], n.math('ADD', sp.outputs[0], sp.outputs[1])); n.set(mp.inputs[1], sp.outputs[2]); n.set(br.inputs['Vector'], mp.outputs[0])
    br.inputs['Scale'].default_value = 4.4; n.set(br.inputs['Color1'], (.24, .07, .035)); n.set(br.inputs['Color2'], (.15, .05, .03)); n.set(br.inputs['Mortar'], (.2, .17, .14))
    bare = n.noise(.75, (1, 1, 1.3), detail=10, rough=.7, lo=.615, hi=.63)
    col = n.mix(bare, col, br.outputs[0])
    n.bump(n.math('SUBTRACT', n.math('MULTIPLY', fine, .25), bare), .6, .03)
    return n.done(col, .92)

@cached
def concrete(v=.22):
    n = N('concrete'); f = n.noise(12, detail=12); c = (v, v * .95, v * .87)
    col = n.mix(n.noise(1.3), c, dark(c, .5)); col = n.mix(n.math('MULTIPLY', n.noise(2, (3, 3, .2), lo=.5, hi=.75), .7), col, (.03, .028, .025))
    n.bump(f, .35, .015); return n.done(col, .9)

@cached
def paint(c, rust=.35, rough=.45):
    n = N('paint'); r = n.noise(3.5, detail=12, rough=.75, lo=.66 - rust * .22, hi=.72)
    col = n.mix(n.math('MULTIPLY', n.noise(1.2), .5), c, dark(c, .5)); col = n.mix(r, col, (.1, .035, .014))
    n.bump(r, .2, .004); return n.done(col, n.ramp(r, 0, 1, rough, .95), .1)

@cached
def gloss(c, rough=.25, metal=0.):
    n = N('gloss'); d = n.noise(5, detail=10, lo=.45, hi=.8)
    return n.done(n.mix(n.math('MULTIPLY', d, .4), c, dark(c, .35)), n.ramp(d, 0, 1, rough, .7), metal)

@cached
def cloth(c):
    n = N('cloth'); n.bump(n.noise(60), .3, .003); return n.done(n.mix(n.noise(3), c, dark(c, .55)), .95)

@cached
def wood(c):
    n = N('wood'); g = n.noise(6, (.5, 6, 6), detail=10); n.bump(g, .3, .005)
    return n.done(n.mix(g, c, dark(c, .35)), .8)

@cached
def asphalt():
    n = N('asphalt'); grit = n.noise(95, detail=4, lo=.3, hi=.7); big = n.noise(.5, detail=8)
    col = n.mix(grit, (.028, .028, .031), (.085, .083, .082)); col = n.mix(n.math('MULTIPLY', big, .55), col, (.09, .078, .062))
    v = n.new('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); w = n.new('ShaderNodeVectorMath', operation='ADD'); nn = n.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = 2.5
    n.set(nn.inputs[0], n.pos); n.set(w.inputs[0], n.pos); n.set(w.inputs[1], nn.outputs[1]); n.set(v.inputs['Vector'], w.outputs[0]); v.inputs['Scale'].default_value = .55
    crack = n.math('MULTIPLY', n.ramp(v.outputs[0], .012, .003), n.noise(.6, lo=.48, hi=.56)); col = n.mix(crack, col, (.008, .008, .008))
    wet = n.noise(.55, (.55, 1.6, 1), detail=5, lo=.47, hi=.53) if WET else n.noise(.55, (.55, 1.6, 1), detail=5, lo=.56, hi=.64)
    col = n.mix(n.math('MULTIPLY', wet, .55), col, (.012, .012, .014))
    n.bump(n.math('MULTIPLY', n.math('SUBTRACT', grit, n.math('MULTIPLY', crack, 3)), n.math('SUBTRACT', 1, wet)), .5, .008)
    if WET: col = n.mix(.45, col, (.006, .006, .008))
    return n.done(col, n.ramp(wet, 0, 1, .3, .025) if WET else n.ramp(wet, 0, 1, .82, .07))

@cached
def dirt():
    """Beaten earth and grit around the stall, with old paving showing through."""
    n = N('dirt'); grit = n.noise(60, detail=6, lo=.3, hi=.7); big = n.noise(.8, detail=10)
    earth = n.mix(big, (.17, .115, .072), (.085, .06, .042)); earth = n.mix(n.math('MULTIPLY', grit, .5), earth, (.045, .034, .026))
    br = n.new('ShaderNodeTexBrick'); n.set(br.inputs['Vector'], n.pos); br.inputs['Scale'].default_value = 1.6; br.inputs['Mortar Size'].default_value = .012
    n.set(br.inputs['Color1'], (.17, .15, .13)); n.set(br.inputs['Color2'], (.12, .105, .092)); n.set(br.inputs['Mortar'], (.03, .024, .02))
    pave = n.mix(n.math('MULTIPLY', n.noise(4, detail=12), .7), br.outputs[0], (.06, .046, .034))
    cover = n.noise(.62, detail=9, rough=.65, lo=.47, hi=.55)
    peb = n.new('ShaderNodeTexVoronoi'); n.set(peb.inputs['Vector'], n.pos); peb.inputs['Scale'].default_value = 17
    stone = n.math('MULTIPLY', n.ramp(peb.outputs[0], .2, .12), n.noise(2.4, lo=.55, hi=.62)); stone = n.math('MULTIPLY', stone, cover)
    col = n.mix(cover, pave, earth); col = n.mix(stone, col, (.2, .18, .155))
    h = n.math('ADD', n.math('MULTIPLY', grit, .3), n.math('ADD', stone, n.math('MULTIPLY', n.math('SUBTRACT', 1, br.outputs[1]), .6)))
    if WET:   # puddles gather in broad hollows; the rest is soaked
        pool = n.noise(.5, (.7, 1.3, 1), detail=4, rough=.55, lo=.515, hi=.545); n.bump(n.math('MULTIPLY', h, n.math('SUBTRACT', 1, pool)), .5, .012)
        col = n.mix(.62, col, (.012, .014, .018)); damp = n.noise(1.3, detail=6, lo=.35, hi=.65); return n.done(n.mix(n.math('MULTIPLY', pool, .75), col, (.012, .013, .015)), n.math('MULTIPLY', n.ramp(damp, 0, 1, .34, .17), n.math('SUBTRACT', 1, n.math('MULTIPLY', pool, .92))))
    n.bump(h, .6, .015); return n.done(col, .9)

@cached
def glow(c, strength):
    n = N('glow'); n.set(n.b.inputs['Emission Color'], c); n.b.inputs['Emission Strength'].default_value = strength; return n.done((0, 0, 0))

@cached
def curtain(c, strength):
    n = N('curtain'); s = n.new('ShaderNodeMath', operation='SINE'); sp = n.new('ShaderNodeSeparateXYZ'); n.set(sp.inputs[0], n.pos)
    n.set(s.inputs[0], n.math('MULTIPLY', sp.outputs[0], 46)); n.set(n.b.inputs['Emission Color'], n.mix(n.ramp(s.outputs[0], -1, 1), c, dark(c, .45)))
    n.b.inputs['Emission Strength'].default_value = strength; return n.done((0, 0, 0))

@cached
def glass():
    n = N('glass'); return n.done((.012, .016, .022), .06)

@cached
def sheet(lit=.0):
    """Shop signs and posters, read from art/signs.png through the 'src' UV map."""
    n = N('sheet'); im = n.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(HERE + '/art/signs.png', check_existing=True)
    uv = n.new('ShaderNodeUVMap', uv_map='src'); n.t.links.new(uv.outputs[0], im.inputs[0])
    d = n.math('MULTIPLY', n.noise(3, (1, 1, .4), detail=12, lo=.45, hi=.75), .55); col = n.mix(d, im.outputs[0], (.06, .05, .04))
    n.set(n.b.inputs['Emission Color'], col); n.b.inputs['Emission Strength'].default_value = lit; return n.done(col, .5)

@cached
def leaf():
    n = N('leaf'); r = n.new('ShaderNodeNewGeometry').outputs['Random Per Island']
    col = n.mix(r, (.028, .075, .018), (.1, .15, .035)); col = n.mix(n.ramp(r, .93, .95), col, (.2, .13, .03))
    n.b.inputs['Transmission Weight'].default_value = .0; n.b.inputs['Subsurface Weight'].default_value = 0; return n.done(col, .5)

@cached
def bark():
    n = N('bark'); g = n.noise(7, (3, 3, .5), detail=12); n.bump(g, .9, .04); return n.done(n.mix(g, (.035, .025, .018), (.15, .11, .08)), .95)
