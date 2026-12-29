"""Builds the node groups that only the bed uses: angle steel, the woven spring fabric, rows of holes, and the choice of finish. Imported by dorm_bed.py."""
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
    def __init__(self, g): self.g, self.n, self.gi, self.made = g, 0, None, {}; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.name = f'{self.n}'; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = int(v) if s.type == 'INT' else v
        else: self.L(v, s)
    def m(self, op, *a):
        if all(isinstance(v, (int, float)) for v in a) and op in ('ADD', 'MULTIPLY', 'SUBTRACT', 'DIVIDE'): return {'ADD': lambda x, y: x + y, 'MULTIPLY': lambda x, y: x * y, 'SUBTRACT': lambda x, y: x - y, 'DIVIDE': lambda x, y: x / y}[op](*a)
        return self.once(('m', op, *a), lambda: self.fill(self.N('ShaderNodeMath', operation=op), a))
    def once(self, key, make):   # the same sum is only worked out once
        key = tuple(v.as_pointer() if hasattr(v, 'as_pointer') else v for v in key)
        if key not in self.made: self.made[key] = make()
        return self.made[key]
    def fill(self, n, a): [self.put(v, n.inputs[i]) for i, v in enumerate(a)]; return n.outputs[0]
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
        return self.once(('xyz', a, b, c), lambda: self.fill(self.N('ShaderNodeCombineXYZ'), (a, b, c)))
    def sep(self, v): return self.once(('sep', v), lambda: self.fill(self.N('ShaderNodeSeparateXYZ'), (v,)).node.outputs[:3])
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
    def curve(self, v, vals):   # a smooth line through evenly spaced values, as v goes from 0 to 1
        return self.once(('curve', v, *vals), lambda: self.curve_(v, vals))
    def curve_(self, v, vals):
        n = self.N('ShaderNodeFloatCurve'); c = n.mapping; c.use_clip = False; p = c.curves[0].points; k = len(vals) - 1
        p[0].location = (0., vals[0]); p[1].location = (1., vals[-1])
        for i in range(1, k): p.new(i / k, vals[i])
        for q in p: q.handle_type = 'AUTO'
        c.update(); self.L(self.cl(v), n.inputs['Value']); return n.outputs[0]
    def vm(self, op, a, b=None, scale=None):
        n = self.N('ShaderNodeVectorMath', operation=op); self.put(a, n.inputs[0]); self.put(b, n.inputs[1]) if b is not None else None; self.put(scale, n.inputs['Scale']) if scale is not None else None
        return n.outputs['Value'] if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else n.outputs[0]
    def hold(self, geo, **vals):   # like keep, for vectors
        c = self.N('GeometryNodeCaptureAttribute'); [c.capture_items.new('VECTOR', k) for k in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[k]) for k, v in vals.items()]; return c.outputs[0], c.outputs
    def index(self): return self.once(('GeometryNodeInputIndex',), lambda: self.N('GeometryNodeInputIndex').outputs[0])
    def here(self): return self.once(('GeometryNodeInputPosition',), lambda: self.N('GeometryNodeInputPosition').outputs[0])
    def normal(self): return self.once(('GeometryNodeInputNormal',), lambda: self.N('GeometryNodeInputNormal').outputs[0])
    def flip(self, geo): n = self.N('GeometryNodeFlipFaces'); self.L(geo, n.inputs[0]); return n.outputs[0]
    def on_surface(self, geo, uv, value, at):   # the value of a surface at a place on its map
        n = self.N('GeometryNodeSampleUVSurface', data_type='FLOAT_VECTOR'); self.L(geo, n.inputs['Mesh']); self.L(value, n.inputs['Value']); self.L(uv, n.inputs['UV Map'] if 'UV Map' in n.inputs else n.inputs['Source UV Map']); self.L(at, n.inputs['Sample UV']); return n.outputs[0]



def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]


def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


def number_to_menu(q, value, names, target):   # chooses from a menu inside another group
    n = q.N('GeometryNodeIndexSwitch', data_type='MENU'); [n.index_switch_items.new() for _ in names[2:]]; q.L(value, n.inputs[0]); q.L(n.outputs[0], target)
    for i, name in enumerate(names): n.inputs[i + 1].default_value = name


def steel_angle():   # an L-shaped length of steel. The upright leg stands on X, outside at Y = 0, and the flange points along +Y
    g, I, S = group('Steel angle')
    for n, d in (('Length', 1.), ('Leg', .051), ('Flange', .038), ('Thickness', .004)): S(None, n, 'Float', d, .001, 20., 'DISTANCE')
    S(None, 'Mitre', 'Bool', False, tip='Cuts both ends at 45 degrees, to meet others at a corner'); S(None, 'Seed', 'Int', 1, 0, 100000); S(None, 'Edge wear', 'Float', .3, 0., 1., 'FACTOR'); S(None, 'Metal', 'Material'); menu = S(None, 'Detail', 'Menu')
    q = Nodes(g); gi = q.gi; add, mul, sub, div = q.add, q.mul, q.sub, q.div; q.choose('Detail', ('Hero', 'Standard', 'Background')); menu.default_value = 'Hero'; a, b, t = gi['Leg'], gi['Flange'], gi['Thickness']
    corners = [((0., 0.), .9), ((b, 0.), .22), ((b, t), .22), ((t, t), .9), ((t, a), .22), ((0., a), .22)]; ways = [(1, 0), (0, 1), (-1, 0), (0, 1), (-1, 0), (0, -1)]; ys, zs, es = [], [], []   # which way the outline leaves each corner
    for k, ((cy, cz), size) in enumerate(corners):
        i, o = ways[k - 1], ways[k]; r = mul(t, size)
        for f, g_, e in ((r, 0., 0.), (mul(r, .293), mul(r, .293), 1.), (0., r, 0.)): ys.append(add(cy, mul(f, -1. * i[0]), mul(g_, 1. * o[0]))); zs.append(add(cz, mul(f, -1. * i[1]), mul(g_, 1. * o[1]))); es.append(e if k != 3 else 0.)
        # flat ground either side keeps the rubbing at the corner
    cols = len(ys); rows = 6; gr = q.N('GeometryNodeMeshGrid'); gr.inputs[0].default_value = gr.inputs[1].default_value = 1.; gr.inputs[2].default_value = rows + 1; gr.inputs[3].default_value = cols + 1
    x, y, _ = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); i = q.m('ROUND', mul(add(x, .5), rows)); j = q.m('ROUND', mul(add(y, .5), cols)); c = q.m('MODULO', j, cols); py, pz, e = q.pick(c, *ys), q.pick(c, *zs), q.pick(c, *es); side = sub(mul(q.gt(i, rows / 2), 2.), 1.); depth = q.mn(i, sub(rows, i)); bevel = mul(t, .10)
    inside = q.pick(depth, 0., 1., 1., 1.); mid = mul(t, .5); shrink = q.pick(depth, 0., .965, 1., 1.); sy, sz = add(mid, mul(sub(py, mid), shrink)), add(mid, mul(sub(pz, mid), shrink)); half = sub(mul(gi['Length'], .5), add(mul(q.m('MULTIPLY', gi['Mitre'], 1.), sy), q.pick(depth, 0., 0., bevel, bevel)))
    along = q.sw(q.gt(q.ab(sub(i, rows / 2)), .5), 0., mul(half, side)); geo, C = q.keep(gr.outputs[0], dict(a=along, s=mul(j, .0085), e=add(mul(e, q.gt(depth, .5)), mul(q.m('COMPARE', depth, 1., .1), .6)), y=sy, z=sz, c=q.lt(depth, 1.5))); geo = q.move(geo, q.xyz(along, sy, sz)); fc = q.gt(q.on_face(C['c']), .7)
    geo = q.store(geo, 'UVMap', q.xyz(add(q.sw(fc, C['a'], C['y']), q.rnd(21, 0., 3.)), add(q.sw(fc, C['s'], C['z']), q.rnd(22, 0., 3.)), 0.), 'FLOAT2', 'CORNER'); geo = q.store(geo, 'wear', q.cl(mul(C['e'], gi['Edge wear'], 1.1))); md = q.N('GeometryNodeMergeByDistance'); md.inputs['Distance'].default_value = 1e-7; q.L(geo, md.inputs[0]); q.finish(q.flip(q.paint(md.outputs[0], 'Metal')), q.gt(gi['Thickness'], 0.), .9); return g


def hole_row():   # round cutters along X, going through Z
    g, I, S = group('Hole row'); S(None, 'Holes', 'Int', 1, 1, 200); S(None, 'Spacing', 'Float', .05, 0., 5., 'DISTANCE'); S(None, 'Width', 'Float', .01, .001, 1., 'DISTANCE'); S(None, 'Depth', 'Float', .1, .001, 5., 'DISTANCE'); S(None, 'Middle', 'Bool', False, tip='Centres the row. Otherwise it starts here'); S(None, 'Material', 'Material')
    q = Nodes(g); gi = q.gi; line = q.N('GeometryNodeMeshLine'); q.L(gi['Holes'], line.inputs['Count']); at = q.mul(q.sub(q.index(), q.mul(q.sub(gi['Holes'], 1.), .5, gi['Middle'])), gi['Spacing']); pts = q.move(line.outputs[0], q.xyz(at, 0., 0.)); c = q.N('GeometryNodeMeshCylinder'); c.inputs['Vertices'].default_value = 28; q.L(q.mul(gi['Width'], .5), c.inputs['Radius']); q.L(gi['Depth'], c.inputs['Depth'])
    x, y, z = q.sep(q.here()); m = q.store(c.outputs[0], 'UVMap', q.xyz(z, q.add(x, y), 0.), 'FLOAT2', 'CORNER'); n = q.N('GeometryNodeInstanceOnPoints'); q.L(pts, n.inputs['Points']); q.L(m, n.inputs['Instance']); r = q.N('GeometryNodeRealizeInstances'); q.L(n.outputs[0], r.inputs[0]); q.L(q.paint(r.outputs[0], 'Material'), q.N('NodeGroupOutput').inputs[0]); return g


def spring_fabric(got):   # long wires held apart by hooked links, and hung from the frame on coil springs
    g, I, S = group('Spring fabric')
    for n, d in (('Length', 1.98), ('Width', .87)): S(None, n, 'Float', d, .1, 10., 'DISTANCE', 'Between the holes in the frame')
    S(None, 'Long wires', 'Int', 16, 2, 100); S(None, 'Cross rows', 'Int', 10, 1, 200); S(None, 'Side springs', 'Int', 2, 1, 100, tip='Down each side'); S(None, 'Side spacing', 'Float', .74, 0., 5., 'DISTANCE'); S(None, 'Spring length', 'Float', .060, .03, .3, 'DISTANCE'); S(None, 'Spring width', 'Float', .016, .008, .1, 'DISTANCE'); S(None, 'Wire width', 'Float', .0025, .001, .01, 'DISTANCE'); S(None, 'Sag', 'Float', 0., -.05, .2, 'DISTANCE'); S(None, 'Seed', 'Int', 1, 0, 100000); S(None, 'Edge wear', 'Float', .3, 0., 1., 'FACTOR'); S(None, 'Metal', 'Material'); menu = S(None, 'Detail', 'Menu')
    q = Nodes(g); gi = q.gi; add, mul, sub, div = q.add, q.mul, q.sub, q.div; LV = ('Hero', 'Standard', 'Background'); lvl = q.choose('Detail', LV); menu.default_value = 'Hero'; w, Ls, nw, nr = gi['Wire width'], gi['Spring length'], gi['Long wires'], gi['Cross rows']; hx, hy = mul(gi['Length'], .5), mul(gi['Width'], .5)
    def part(name, level=None, **k):
        n = q.N('GeometryNodeGroup'); n.node_tree = got[name]; number_to_menu(q, level if level is not None else lvl, LV, n.inputs['Detail']); q.L(gi['Metal'], n.inputs['Metal']); q.L(gi['Edge wear'], n.inputs['Edge wear']); [q.put(v, n.inputs[a.replace('_', ' ')]) if not isinstance(v, str) else setattr(n.inputs[a.replace('_', ' ')], 'default_value', v) for a, v in k.items()]; return n.outputs[0]
    bar = dict(Unevenness=0., Hammer_marks=0., Pitting=0., Section='Round', Bar_width=w); light = q.mx(lvl, 1.)   # thin wire needs no more than Standard
    def put(count, pos, shape, turn=(0., 0., 0.)):
        line = q.N('GeometryNodeMeshLine'); q.L(q.mx(count, 1.), line.inputs['Count']); n = q.N('GeometryNodeInstanceOnPoints'); q.L(q.move(line.outputs[0], pos), n.inputs['Points']); q.L(shape, n.inputs['Instance']); e = q.N('FunctionNodeEulerToRotation'); q.put(turn if all(isinstance(v, float) for v in turn) else q.xyz(*turn), e.inputs[0]); q.L(e.outputs[0], n.inputs['Rotation']); return n.outputs[0]
    k = q.index(); ring = mul(w, 5.); reach = sub(add(hx, mul(w, 2.)), Ls); line_y = sub(add(hy, mul(w, 2.)), Ls); gap = div(mul(line_y, 2.), sub(nw, 1.)); wy = lambda i: sub(mul(i, gap), line_y); end = sub(reach, ring); halfw = mul(ring, .5)   # `reach` is where a spring's hook holds the ring on the end of a wire
    parts = [put(nw, q.xyz(0., wy(k), 0.), part('Metal bar', light, Shape='Straight', Length=mul(end, 2.), **bar))]
    pair, one = q.m('FLOOR', div(k, 2.)), sub(mul(q.m('MODULO', k, 2.), 2.), 1.); H = math.pi / 2
    parts.append(put(mul(nw, 2.), q.xyz(mul(sub(reach, halfw), one), wy(pair), 0.), part('Metal bar', light, Shape='Ring', Length=ring, Height=ring, **bar), (H, 0., 0.)))
    coil = part('Coil spring', Length=Ls, Width=gi['Spring width'], Wire_width=w, Coils=9, Hook_opening=.12); mid = sub(add(hx, mul(w, .5)), mul(Ls, .5)); midy = sub(add(hy, mul(w, .5)), mul(Ls, .5)); ns = gi['Side springs']
    parts.append(put(mul(nw, 2.), q.xyz(mul(mid, one), wy(pair), 0.), coil, (0., 0., mul(sub(1., one), H)))); parts.append(put(mul(ns, 2.), q.xyz(mul(sub(pair, mul(sub(ns, 1.), .5)), gi['Side spacing']), mul(midy, one), 0.), coil, (0., 0., mul(one, H))))
    gaps = sub(nw, 1.); row, col = q.m('FLOOR', div(k, gaps)), q.m('MODULO', k, gaps); step = div(mul(end, 1.9), nr); wide = mul(w, 2.15); tall = add(gap, mul(w, 2.)); jig = mul(sub(q.m('MODULO', col, 2.), .5), w, 3.2)
    parts.append(put(mul(gaps, nr), q.xyz(add(mul(sub(row, mul(sub(nr, 1.), .5)), step), jig), add(wy(col), mul(gap, .5)), 0.), part('Metal bar', light, Shape='S-hook', Length=wide, Height=tall, **bar), (0., -H, -H)))
    j = join(q, *parts); r = q.N('GeometryNodeRealizeInstances'); q.L(j, r.inputs[0]); x, y, z = q.sep(q.here()); u, v = q.cl(q.ab(div(x, hx))), q.cl(q.ab(div(y, hy))); drop = mul(gi['Sag'], sub(1., mul(u, u)), sub(1., mul(v, v)), -1.); q.L(q.move(r.outputs[0], q.xyz(x, y, add(z, drop))), q.N('NodeGroupOutput').inputs[0]); return g


def finish(mats, woods, steels):   # swaps the first oak and the first steel for the chosen ones
    g, I, S = group('Bed finish'); S(None, 'Wood', 'Int', 0, 0, len(woods) - 1); S(None, 'Steel', 'Int', 0, 0, len(steels) - 1); q = Nodes(g); geo = q.gi['Geometry']; jobs = []
    for sock, names in (('Wood', woods), ('Wood', [w + ' end grain' for w in woods]), ('Steel', steels)): s = q.N('GeometryNodeMaterialSelection'); s.inputs[0].default_value = mats[names[0]]; n = q.N('GeometryNodeIndexSwitch', data_type='MATERIAL'); [n.index_switch_items.new() for _ in names[2:]]; q.L(q.gi[sock], n.inputs[0]); [setattr(n.inputs[i + 1], 'default_value', mats[m]) for i, m in enumerate(names)]; jobs.append((s.outputs[0], n.outputs[0]))
    for sel, mat in jobs: n = q.N('GeometryNodeSetMaterial'); q.L(geo, n.inputs['Geometry']); q.L(sel, n.inputs['Selection']); q.L(mat, n.inputs['Material']); geo = n.outputs[0]
    q.L(geo, q.N('NodeGroupOutput').inputs[0]); return g


def build(got, mats, woods, steels): return [steel_angle(), hole_row(), spring_fabric(got), finish(mats, woods, steels)]
