"""Builds the Ash bed node group: a low heap of ash with bits of charcoal in it. Imported by the other scripts."""
import bpy, math

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi = g, 0, None; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = v
        else: self.L(v, s)
    def m(self, op, *a):
        n = self.N('ShaderNodeMath', operation=op)
        for i, v in enumerate(a): self.put(v, n.inputs[i])
        return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        n = self.N('ShaderNodeCombineXYZ'); [self.put(v, n.inputs[i]) for i, v in enumerate((a, b, c))]; return n.outputs[0]
    def sep(self, v): n = self.N('ShaderNodeSeparateXYZ'); self.L(v, n.inputs[0]); return n.outputs[:3]
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])


def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def build():
    g, I, S = group('Ash bed')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .7, .05, 10, 'DISTANCE'); S(p, 'Width', 'Float', .66, .05, 10, 'DISTANCE'); S(p, 'Height', 'Float', .035, .002, 1, 'DISTANCE', 'How high the middle is heaped')
    p = I.new_panel('Shape'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different heap for each number'); S(p, 'Uneven edge', 'Float', .5, 0, 1, 'FACTOR', 'How far the outline wanders from an oval'); S(p, 'Lumps', 'Float', .5, 0, 1, 'FACTOR', 'Soft mounds and dips'); S(p, 'Hollow', 'Float', 0., 0, 1, 'FACTOR', 'Sinks the middle, as if raked out or rained on')
    p = I.new_panel('Charcoal'); S(p, 'Bits', 'Float', .5, 0, 1, 'FACTOR', 'How many pieces of charcoal. None at Background'); S(p, 'Bit size', 'Float', .016, .003, .1, 'DISTANCE', 'The biggest ones')
    p = I.new_panel('Edge'); S(p, 'Soot', 'Float', .8, 0, 1, 'FACTOR', 'Blackens the outer part'); S(p, 'Fade', 'Float', .5, .02, 1, 'FACTOR', 'How much of the edge thins out and lets the ground show')
    p = I.new_panel('Materials'); S(p, 'Ash', 'Material'); S(p, 'Charcoal', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, cl, pick, ease, noise = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.pick, q.ease, q.noise
    lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); mid = pick(lvl, 1., 1., 0.); hx, hy = mul(gi['Length'], .5), mul(gi['Width'], .5); mean = mul(add(gi['Length'], gi['Width']), .5)
    def surface(u, v):   # u, v inside a circle of radius 1. Gives the place on top of the heap
        r = m('SQRT', add(mul(u, u), mul(v, v))); a, b = div(u, mx(r, 1e-5)), div(v, mx(r, 1e-5)); out = sub(1., mul(gi['Uneven edge'], add(.13, mul(noise((a, b, 0.), 1.3, 3., 3.), .15)))); x, y = mul(u, out, hx), mul(v, out, hy); rel = (div(x, mean), div(y, mean), 0.)
        foot = div(r, sub(1., mul(gi['Fade'], .55))); heap = q.pw(sub(1., mul(foot, foot)), 1.3); dip = mul(gi['Hollow'], q.gauss(mul(r, 1.9)), .85); lumps = mul(add(mul(noise(rel, 4.5, 3., 11.), .55), mul(noise(rel, 13., 3., 17.), .22)), gi['Lumps'])
        z = mul(gi['Height'], add(heap, mul(heap, lumps), mul(heap, dip, -1.))); fine = mul(add(mul(noise((x, y, 0.), 70., 4., 23.), .0011), mul(noise((x, y, 0.), 260., 3., 29.), .0004)), ease(sub(1., r), 0., .2), mid); return x, y, add(mx(z, 0.), fine, .0012), r, rel
    cu = q.N('GeometryNodeMeshCube'); cu.inputs[0].default_value = (2., 2., 1.); n = pick(lvl, cl(m('ROUND', mul(mean, 560.)), 80., 400.), 34., 9.); q.L(n, cu.inputs[1]); q.L(n, cu.inputs[2]); cu.inputs[3].default_value = 2
    px, py, pz = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); ln = mx(m('SQRT', add(mul(px, px), mul(py, py))), 1e-6); k = div(mx(q.ab(px), q.ab(py)), ln); geo, C = q.keep(cu.outputs[0], dict(u=mul(px, k), v=mul(py, k), top=q.gt(pz, 0.)))
    x, y, z, r, rel = surface(C['u'], C['v']); geo, E = q.keep(geo, dict(r=r, top=C['top'], w=noise(rel, 7., 4., 37.))); geo = q.move(geo, q.xyz(x, y, q.sw(C['top'], mul(mul(mean, -.02), add(.4, mul(sub(1., r), .6))), z)))
    edge = add(E['r'], mul(E['w'], .10)); fade = mx(ease(edge, sub(1., gi['Fade']), 1.), q.lt(E['top'], .5)); soot = mul(gi['Soot'], ease(add(edge, mul(E['w'], .22)), .30, .72))
    pos = q.sep(q.N('GeometryNodeInputPosition').outputs[0])
    def finishing(geo, vals):
        geo = q.store(geo, 'UVMap', q.xyz(pos[0], pos[1], 0.), 'FLOAT2', 'CORNER')
        for name, v in vals.items(): geo = q.store(geo, name, v)
        return geo
    zero = mul(E['r'], 0.); geo = q.paint(finishing(geo, dict(fade=fade, soot=soot, cavity=zero)), 'Ash')
    # charcoal: the same number of pieces at Hero and Standard, in the same places
    ix = q.N('GeometryNodeInputIndex').outputs[0]
    def each(i, a, b):   # a random number for each piece
        n = q.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value, f[1].default_value = a, b; q.L(ix, n.inputs['ID']); q.L(add(mul(gi['Seed'], 31.), i), n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    rr, an = mul(m('SQRT', each(1., 0., 1.)), .82), each(2., 0., 6.2832); bx, by, bz, _, _ = surface(mul(rr, m('COSINE', an)), mul(rr, m('SINE', an))); pts = q.N('GeometryNodePoints'); q.L(m('ROUND', mul(gi['Bits'], 420., mid)), pts.inputs['Count']); q.L(q.xyz(bx, by, bz), pts.inputs['Position'])
    bit = q.N('GeometryNodeMeshCube'); bit.inputs[0].default_value = (1., .62, .5); [q.L(pick(lvl, 9., 2., 2.), bit.inputs[i]) for i in (1, 2, 3)]; inst = q.N('GeometryNodeInstanceOnPoints'); q.L(pts.outputs[0], inst.inputs['Points']); q.L(bit.outputs[0], inst.inputs['Instance'])
    eu = q.N('FunctionNodeEulerToRotation'); q.L(q.xyz(each(3., -.5, .5), each(4., -.5, .5), each(5., 0., 6.2832)), eu.inputs[0]); q.L(eu.outputs[0], inst.inputs['Rotation']); sz = mul(gi['Bit size'], add(.13, mul(q.pw(each(6., 0., 1.), 4.), .84))); q.L(q.xyz(sz, mul(sz, each(7., .6, 1.2)), mul(sz, each(8., .6, 1.2))), inst.inputs['Scale'])
    inst2 = q.keep(inst.outputs[0], dict(s=sz), 'INSTANCE') if False else None; real = q.N('GeometryNodeRealizeInstances'); q.L(inst.outputs[0], real.inputs[0]); s = gi['Bit size']; at = tuple(div(c, s) for c in pos)
    bits = q.move(real.outputs[0], q.xyz(*(add(c, mul(noise(at, 2.2, 2., 41. + i * 7), s, .10)) for i, c in enumerate(pos)))); crack = ease(noise(at, (3., 7., 7.), 2., 71.), .15, .6); bits = q.paint(finishing(bits, dict(fade=mul(pos[0], 0.), soot=mul(pos[0], 0.), cavity=crack)), 'Charcoal')
    j = q.N('GeometryNodeJoinGeometry'); q.L(bits, j.inputs[0]); q.L(geo, j.inputs[0]); q.finish(j.outputs[0], q.gt(mid, -1.), .8); menu.default_value = 'Hero'; return g
