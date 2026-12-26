"""Building blocks for rooms people live in, and their baked light. Coordinates are the game's: x to the bow, y up, z to starboard; metres.
Every face keeps two maps: metres along the surface for its material, and its own place on the light map. The vertex colour is the paint."""
import bpy, bmesh, math, json, os, sys, time, functools
import numpy as np
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
print = functools.partial(print, flush=True); pi = math.pi
ALB = dict(walltile=(.68, .67, .63), floortile=(.13, .127, .123), steel=(.5, .5, .49), paint=(.84, .84, .82), ceramic=(.78, .77, .75), plastic=(.82, .82, .81), rubber=(.045, .045, .046), stone=(.31, .30, .29), cloth=(.62, .62, .6), panel=(.62, .62, .6), sign=(.4, .35, .3), mirror=(.6, .6, .6), water=(.2, .22, .22), lamp=(.8,) * 3, red=(.3, .02, .01), glow=(.05, .3, .4))
ALB['void'] = (0, 0, 0); MATS = list(ALB);          # void: what lies behind the joints of the panels; black, and no light map is spent on it
PLAN = os.environ.get('PLAN', '')          # '_dd': the destroyer's own places, with signs of their own (plan_dd.py)
SIGNS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'room_signs%s.json' % PLAN)))
IVORY, DARK, ORANGE, GREY, BLACK, WHITE = (.80, .77, .68), (.075, .08, .088), (.62, .20, .035), (.30, .31, .32), (.035, .035, .037), (1, 1, 1)
B = lambda p: V((p[0], -p[2], p[1]))                       # game -> Blender


# how thrifty a room is with the sides of small things: 0 as drawn, 1 and 2 fewer; from room_lean.json, by the name of the script
LEAN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'room_lean.json'))).get(next((os.path.basename(a)[5:-3] for a in sys.argv if os.path.basename(a).startswith('room_') and a.endswith('.py')), ''), 0)
def _sides(n, r): return n if not LEAN or n <= 6 else max(6, min(n, round((7 + r * 200) if LEAN == 1 else (6 + r * 110))))
GAIN0 = .044
AUDIT = None
if os.environ.get('AUDIT'): import room_audit as AUDIT
class Room:
    def __init__(s, seed=1): s.v, s.f, s.m, s.c, s.u, s.p, s.sm = [], [], [], [], [], [], []; s.piece = ''; s.M = Matrix.Identity(4); s.A = dict(screens=[], lamps=[], floors=[], blocks=[], posts=[], beacons=[], vents=[], pieces={}); s.r = np.random.default_rng(seed); s.obj, s.who, s.sw, s.so, s.ends, s.no = [], [], [], [], [], 0
    def add(s, vs, fs, mat, tint=WHITE, uvs=None, jig=True, smooth=True):
        n = len(s.v); vs = [s.M @ V(p) for p in vs]; s.v += vs; off = s.r.random(2) * 3 if jig and mat not in ('walltile', 'floortile', 'panel', 'rubber') else (0, 0)
        fine = []; s.no += 1; w_ = AUDIT and AUDIT.line()
        for i, f in enumerate(fs):                       # corners that fall together are one; a face without area hangs Blender's normals
            g = [k for j, k in enumerate(f) if (vs[k] - vs[f[j - 1]]).length_squared > 1e-12]
            if len(g) == len(f) and len(set(f)) == len(f): fine.append((i, f))
            elif len(set(g)) == len(g) > 2 and not uvs: fine.append((i, g))
        for i, f in fine:
            s.obj.append(s.no); s.who.append(w_); s.f.append([n + k for k in f]); s.m.append(MATS.index(mat)); s.c.append(tint); s.p.append(s.piece); s.sm.append(smooth)
            if uvs: s.u.append(uvs[i]); continue
            P = [vs[k] for k in f]; nn = V((0, 0, 0))
            for a, b in zip(P, P[1:] + P[:1]): nn += a.cross(b)
            a = [abs(q) for q in nn]; s.u.append([((p.z, -p.y) if a[0] >= max(a) else (p.x, p.z) if a[1] >= max(a) else (p.x, -p.y)) for p in P]); s.u[-1] = [(q[0] + off[0], q[1] + off[1]) for q in s.u[-1]]
    def bm(s, bm, mat, tint, jig=True): bm.verts.index_update(); s.add([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], mat, tint, None, jig); bm.free()
    def box(s, c, d, mat, tint=WHITE, r=.004, rot=None, seg=2, skip=()):
        """centre, size; r rounds the edges; skip: sides left out, such as '-y'"""
        if LEAN:
            big, thin = max(d), min(d); seg = 1 if big < (.6, 1.6)[LEAN - 1] else seg
            if big < (.12, .30)[LEAN - 1] or thin < (.012, .022)[LEAN - 1]: r = 0
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1.); 
        for v in b.verts: v.co = V((v.co.x * d[0], v.co.y * d[1], v.co.z * d[2]))
        if r: bmesh.ops.bevel(b, geom=b.edges[:], offset=min(r, min(d) * .45), segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
        if skip:
            ax = {k: ('xyz'.index(k[1]), 1 if k[0] == '+' else -1) for k in skip}; b.normal_update(); bmesh.ops.delete(b, geom=[f for f in b.faces if any(f.normal[i] * g > .9 for i, g in ax.values())], context='FACES')
        T = Matrix.Translation(c) @ (rot.to_4x4() if rot else Matrix.Identity(4))
        for v in b.verts: v.co = T @ v.co
        if rot and rot.determinant() < 0: bmesh.ops.reverse_faces(b, faces=b.faces[:]); s.turned = getattr(s, 'turned', 0) + (max(d) > .3)          # a mirrored frame turns a box inside out
        s.bm(b, mat, tint)
    def loft(s, rings, mat, tint=WHITE, caps=(True, True), closed=True):
        n = len(rings[0]); vs = [p for r in rings for p in r]; fs = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(rings) - 1) for j in range(n if closed else n - 1)]
        if caps[0]: fs.append(list(range(n))[::-1])
        if caps[1]: fs.append([(len(rings) - 1) * n + j for j in range(n)])
        if all(caps) and closed:                         # whichever way the rings were given, the skin faces out
            o, q = V(vs[0]), [[V(vs[k]) for k in f] for f in fs]
            if sum((f[0] - o).dot((f[i] - o).cross(f[i + 1] - o)) for f in q for i in range(1, len(f) - 1)) < 0: fs = [f[::-1] for f in fs]
        s.add(vs, fs, mat, tint)
    def lathe(s, o, ax, prof, mat, tint=WHITE, n=24, sx=1., caps=(True, True)):
        """prof: (radius, distance along ax)"""
        n = _sides(n, max(p[0] for p in prof))
        ax = V(ax).normalized(); u = ax.orthogonal().normalized() if abs(ax.y) < .9 else V((1, 0, 0)); w = ax.cross(u); s.loft([[V(o) + ax * h + (u * math.cos(t) * sx + w * math.sin(t)) * r for t in (-i * 2 * pi / n for i in range(n))][::-1] for r, h in prof], mat, tint, caps)
    def cyl(s, a, b, r, mat, tint=WHITE, n=20, e=.003, r1=None):
        a, b = V(a), V(b); L = (b - a).length; r1 = r1 or r; e = min(e, r * .4, L * .4); s.end((b, b - a), (a, a - b), r, L)
        if LEAN and L < .012 and r < .013: s.lathe(a, b - a, [(r, 0), (r1 * .8, L)], mat, tint, 6, caps=(False, True)); return
        s.lathe(a, b - a, [(r - e, 0), (r, e), (r1, L - e), (r1 - e, L)], mat, tint, n)
    def end(s, a, b, r, L):
        for p, d in (a, b): s.ends.append((s.M @ p, (s.M.to_3x3() @ d).normalized(), r, L, s.no + 1, AUDIT and AUDIT.line(), s.piece))
    def pipe(s, pts, r, mat, tint=WHITE, n=14, bend=None, k=6, caps=True):
        """round bends of radius `bend` at the inner points"""
        n = _sides(n, r); k = k if not LEAN or r > .05 else max(1, k // (LEAN + 1))
        P = [V(p) for p in pts]; bend = bend or r * 3; Q = [P[0]]; s.end((P[-1], P[-1] - P[-2]), (P[0], P[0] - P[1]), r, sum((q - p).length for p, q in zip(P, P[1:])))
        for a, p, c in zip(P, P[1:], P[2:]):
            d0, d1 = (a - p), (c - p); q = min(bend, d0.length * .49, d1.length * .49); x, y = p + d0.normalized() * q, p + d1.normalized() * q; Q += [x * (1 - t) ** 2 + p * 2 * t * (1 - t) + y * t * t for t in (i / k for i in range(k + 1))]
        Q.append(P[-1]); R = []; d = (Q[1] - Q[0]).normalized(); u = d.orthogonal().normalized()
        for i, p in enumerate(Q):
            t = (Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]).normalized(); u = (u - t * u.dot(t)).normalized(); w = t.cross(u); R.append([p + (u * math.cos(a) + w * math.sin(a)) * r for a in (j * 2 * pi / n for j in range(n))])
        s.loft(R, mat, tint, (caps, caps))
    def quad(s, a, b, c, d, mat, tint=WHITE, uv=None): s.add([a, b, c, d], [[0, 1, 2, 3]], mat, tint, [uv] if uv else None, smooth=False)
    def wall(s, a, b, h0, h1, mat, tint=WHITE, holes=(), cut=1.2):
        """upright from a to b (x, z), seen from the left of a->b turned inwards; holes: (from, to, low, high) along it"""
        holes = [(p, q, max(l, h0), min(u, h1)) for p, q, l, u in holes if u > h0 + .001 and l < h1 - .001]   # a hole that ends outside this band must not stretch it
        a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; xs = sorted({0, L, *[q for h in holes for q in h[:2]], *[i * cut for i in range(1, int(L / cut) + 1) if i * cut < L - .05]}); ys = sorted({h0, h1, *[q for h in holes for q in h[2:]]})
        for x0, x1 in zip(xs, xs[1:]):
            for y0, y1 in zip(ys, ys[1:]):
                m = ((x0 + x1) / 2, (y0 + y1) / 2)
                if x1 - x0 > 1e-4 and not any(h[0] < m[0] < h[1] and h[2] < m[1] < h[3] for h in holes): s.quad(*[a + d * x + V((0, y, 0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], mat, tint)
    def deck(s, x0, x1, z0, z1, y, mat, up=True, tint=WHITE, cut=1.2):
        X, Z = [np.append(np.arange(a, b - .05, cut), b) for a, b in ((x0, x1), (z0, z1))]
        for a, b in zip(X, X[1:]):
            for c, d in zip(Z, Z[1:]): p = [(a, y, c), (a, y, d), (b, y, d), (b, y, c)]; s.quad(*(p if up else p[::-1]), mat, tint)
    def sign(s, name, c, n, up=(0, 1, 0), w=None, lift=.0015, turn=0., tint=WHITE):
        u0, v0, u1, v1, m, h = SIGNS[name]; k = (w or m) / m; n, up = V(n).normalized(), V(up); r = up.cross(n).normalized(); up = n.cross(r); a = math.radians(turn); r, up = r * math.cos(a) + up * math.sin(a), up * math.cos(a) - r * math.sin(a); c = V(c) + n * lift; r, up = r * m * k / 2, up * h * k / 2; s.quad(c - r - up, c + r - up, c + r + up, c - r + up, 'sign', tint, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
    def lamp(s, a, b, n, w=.07, mat='lamp', frame=True, on=True):
        """a strip of light behind its diffuser"""
        a, b, n = V(a), V(b), V(n).normalized(); d = (b - a).normalized(); t = d.cross(n).normalized(); rot = Matrix((d, n, t)).transposed(); c = (a + b) / 2; L = (b - a).length
        if frame:
            for q in (-1, 1): s.box(c + t * q * (w / 2 + .012) + n * .004, (L + .05, .03, .022), 'steel', r=.002, rot=rot)
            for q in (-1, 1): s.box(c + d * q * (L / 2 + .012) + n * .004, (.024, .03, w + .046), 'steel', r=.002, rot=rot)
        s.box(c, (L, .016, w), mat, r=.004, rot=rot)
        if mat == 'lamp' and on: q = s.M; s.A['lamps'].append([*[round(x, 3) for x in q @ (a + n * .012)], *[round(x, 3) for x in q @ (b + n * .012)], round(w / 2, 3), *[round(x, 3) for x in q.to_3x3() @ n]])
    def screen(s, p, n, w, h, kind, up=(0, 1, 0)):
        p, n, up = V(p), V(n).normalized(), V(up); r = up.cross(n).normalized(); u = n.cross(r); rot = Matrix((r, u, n)).transposed(); s.box(p - n * .02, (w + .07, h + .07, .05), 'plastic', BLACK, .008, rot); T = s.M.to_3x3(); s.sw.append(AUDIT and AUDIT.line()); s.so.append(s.no); s.A['screens'].append(dict(p=[round(q, 3) for q in s.M @ (p + n * .0065)], n=[round(q, 3) for q in T @ n], u=[round(q, 3) for q in T @ u], w=w, h=h, k=kind))          # the live picture goes where its housing went
    def floor(s, x0, x1, z0, z1, y=0.): s.A['floors'].append([x0, x1, z0, z1, y, y])
    def block(s, x0, x1, z0, z1, ease=0.): s.A['blocks'].append([round(q, 3) for q in (x0 + ease, x1 - ease, z0 + ease, z1 - ease)])


def bake(R, name, out, eyes, sharp=32., light=True):
    """One mesh for the light, then one per piece. Light map: red what the white lamps give, green the red ones, blue the screens."""
    import room_dress; R.M = Matrix.Identity(4); from room_spots import spots          # the places given by hand are not all: whoever stands behind a tank must see its back, and what is inside out is judged from where people walk
    walk = [(x, y + 1.62, z) for x, y, z in spots(name, dict(R.A, posts=R.A.get('posts', []))) if z > .1] if 'floors' in R.A and 'blocks' in R.A else []
    R.rule = len(R.f); room_dress.dress(R, name); from room_settle import settle; settle(R, name, list(eyes) + walk, MATS) if not os.environ.get('RAWSHAPE') else None
    if AUDIT:
        if os.environ.get('FACTS'): json.dump(R.A, open(os.path.join(os.environ['FACTS'], name + '.json'), 'w'))
        AUDIT.audit(R, name, eyes, MATS); return
    t0 = time.time(); bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(); sc = bpy.context.scene; me = bpy.data.meshes.new(name); me.from_pydata([B(p) for p in R.v], [], R.f); ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); nf = len(R.f); nl = np.array([len(f) for f in R.f])
    fl = me.uv_layers.new(name='UVMap'); fl.data.foreach_set('uv', np.array([[q[0], 1 - q[1]] for f in R.u for q in f], np.float32).ravel()); lm = me.uv_layers.new(name='Light')
    col = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); col.data.foreach_set('color', np.repeat(np.array([[*c, 1] for c in R.c], np.float32), nl, 0).ravel()); me.color_attributes.active_color = col
    names = sorted(set(R.p)); pid = me.attributes.new('piece', 'INT', 'FACE'); pid.data.foreach_set('value', np.array([names.index(p) for p in R.p], np.int32)); mid = np.array(R.m, np.int32)
    for m in MATS: me.materials.append(bpy.data.materials.new(m))
    me.polygons.foreach_set('material_index', mid); me.polygons.foreach_set('use_smooth', np.array(R.sm)); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    b = bmesh.new(); b.from_mesh(me); b.edges.ensure_lookup_table()
    for e in b.edges:
        if len(e.link_faces) != 2 or e.calc_face_angle(9.) > math.radians(sharp): e.smooth = False
    bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4]); b.to_mesh(me); b.free()
    w = ob.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 60; t = ob.modifiers.new('t', 'TRIANGULATE'); t.keep_custom_normals = True if hasattr(t, 'keep_custom_normals') else None
    for m in ('w', 't'): bpy.ops.object.modifier_apply(modifier=m)
    me = ob.data; n = len(me.polygons); mid = np.zeros(n, np.int32); me.polygons.foreach_get('material_index', mid); print('BUILT', n, 'tris %.0f s' % (time.time() - t0))
    R.A['gain'] = _gain(R); print('GAIN', R.A['gain'])
    if os.environ.get('FACTS'):                            # what the deck plan and the game need to know of the room, without baking it
        v = np.array([tuple(p) for p in R.v], np.float32); json.dump(dict(A=R.A, lo=v.min(0).tolist(), hi=v.max(0).tolist(), pieces=names, tris=n), open(os.path.join(os.environ['FACTS'], name + '.json'), 'w'))
    if os.environ.get('COUNT'): print('TURNED', name, getattr(R, 'turned', 0)); return
    if os.environ.get('LOOK'): return _look(R, ob, me)
    if light:
        eyes = list(eyes) + walk; R.walk = len(walk); _light(R, name, out, eyes, ob, me, names, mid, n, t0)
    n = len(me.polygons)
    for i in range(len(MATS)):
        mt = me.materials[i]; mt.use_nodes = True; mt.node_tree.nodes.clear(); s = mt.node_tree.nodes.new('ShaderNodeBsdfPrincipled'); mo = mt.node_tree.nodes.new('ShaderNodeOutputMaterial'); mt.node_tree.links.new(s.outputs[0], mo.inputs[0]); mt.name = MATS[i]
    pv = np.zeros(n, np.int32); me.attributes['piece'].data.foreach_get('value', pv); L = []
    for k, nm in enumerate(names):
        if nm.startswith('_'): continue
        q = ob.copy(); q.data = me.copy(); q.name = q.data.name = nm or name; sc.collection.objects.link(q); b = bmesh.new(); b.from_mesh(q.data); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in np.nonzero(pv != k)[0]], context='FACES'); o = B(R.A['pieces'].get(nm, (0, 0, 0))); 
        for v in b.verts: v.co -= o
        b.to_mesh(q.data); b.free(); q.location = o; L.append(q)
    bpy.data.objects.remove(ob); bpy.ops.object.select_all(action='DESELECT')
    for q in L: q.select_set(True); bpy.context.view_layer.objects.active = q; bpy.ops.object.material_slot_remove_unused()
    json.dump(R.A, open(os.path.join(out, f'interior_{name}.json'), 'w')); bpy.ops.export_scene.gltf(filepath=os.path.join(out, f'interior_{name}.glb'), export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_materials='EXPORT', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_texcoords=True, export_animations=False)
    print('DONE', name, [(q.name, len(q.data.polygons)) for q in L], '%.0f s' % (time.time() - t0))


def _light(R, name, out, eyes, ob, me, names, mid, n, t0):
    sc = bpy.context.scene
    # what nobody can ever see gets no light map, and is thrown away
    co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); vi = np.zeros(n * 3, np.int32); me.polygons.foreach_get('vertices', vi); vi = vi.reshape(-1, 3); P3 = co[vi]; ce = P3.mean(1); nn = np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0]); ar = np.linalg.norm(nn, axis=1); nn /= np.maximum(ar, 1e-12)[:, None]
    pv = np.zeros(n, np.int32); me.attributes['piece'].data.foreach_get('value', pv); loose = np.array([names[i] != '' and not names[i].startswith('c_') for i in range(len(names))])[pv]          # c_: a cell of the passages, which does not move
    bvh = BVHTree.FromPolygons(co.tolist(), vi[~loose & (mid != MATS.index('sign'))].tolist(), all_triangles=True); E = np.array([list(B(e)) for e in eyes], np.float32); seen = loose.copy()
    if os.environ.get('QUICK'): seen[:] = True; loose = seen          # a rough one to try things with
    for i in np.nonzero(~loose)[0]:
        d = E - ce[i]; fr = np.nonzero(d @ nn[i] > .001)[0]
        if len(fr) > 80: o = np.argsort((d[fr] ** 2).sum(1)); fr = np.concatenate([fr[o[:48]], fr[o[48::max(1, (len(o) - 48) // 32)]]])          # the nearest heads, and some of those further off
        pts = [ce[i]] + ([P3[i][k] * .9 + ce[i] * .1 for k in range(3)] if ar[i] > .004 else [])
        if ar[i] > .25: u_ = np.random.default_rng(int(i)).random((min(40, 6 + int(ar[i] * 5)), 2)); u_[u_.sum(1) > 1] = 1 - u_[u_.sum(1) > 1]; pts += [P3[i][0] + (P3[i][1] - P3[i][0]) * a_ + (P3[i][2] - P3[i][0]) * b_ for a_, b_ in u_]          # a great wall of which only a strip shows between panels
        for k in fr:
            for p in pts:
                q = V(p + nn[i] * .003); v = V(E[k]) - q; L = v.length
                if bvh.ray_cast(q, v / L, L)[0] is None: seen[i] = True; break
            if seen[i]: break
    flip = np.zeros(n, bool)          # a sheet that was put in with its face to the wall: nobody sees the front, somebody the back. It would be a hole: turned round
    for i in np.nonzero(~seen & (ar > .002))[0]:
        d = E - ce[i]; fr = np.nonzero(d @ nn[i] < -.05)[0]
        if len(fr) > 60: o = np.argsort((d[fr] ** 2).sum(1)); fr = np.concatenate([fr[o[:36]], fr[o[36::max(1, (len(o) - 36) // 24)]]])
        for k in fr:
            for p in [ce[i]] + ([P3[i][z] * .8 + ce[i] * .2 for z in range(3)] if ar[i] > .1 else []):
                q = V(p - nn[i] * .003); v = V(E[k]) - q; L = v.length
                if bvh.ray_cast(q, v / L, L)[0] is None: flip[i] = True; break
            if flip[i]: break
    both = np.zeros(n, bool); W_ = E[-R.walk:] if getattr(R, 'walk', 0) else E[:0]          # a sheet one can walk round: its back gets a face of its own
    for i in np.nonzero(seen & ~loose & (ar > .08))[0]:
        d = W_ - ce[i]; fr = np.nonzero(d @ nn[i] < -.1)[0]; fr = fr[np.argsort((d[fr] ** 2).sum(1))[:24]]
        g = np.random.default_rng(int(i)).random((min(30, 3 + int(ar[i] * 6)), 2)); g[g.sum(1) > 1] = 1 - g[g.sum(1) > 1]; pts = [ce[i]] + [P3[i][0] + (P3[i][1] - P3[i][0]) * a_ + (P3[i][2] - P3[i][0]) * b_ for a_, b_ in g]
        for k in fr:
            for p in pts:
                q = V(p - nn[i] * .003); v = V(W_[k]) - q; L = v.length
                if bvh.ray_cast(q, v / L, L)[0] is None: both[i] = True; break
            if both[i]: break
    print('BOTH SIDES', int(both.sum()), 'area %.2f' % (ar[both].sum() / 2))
    seen |= flip; nn[flip] *= -1; print('FLIPPED', int(flip.sum()), 'area %.2f' % (ar[flip].sum() / 2), 'at', [tuple(round(float(x), 1) for x in ce[i]) for i in np.nonzero(flip)[0][np.argsort(-ar[flip])][:6]])
    side = {}          # of a wall of which one half shows the other half stays too: a sliver between two panels is easily missed
    for i in np.nonzero(ar > .05)[0]:
        for k in range(3): side.setdefault(tuple(sorted(tuple(np.round(P3[i][q], 3)) for q in (k, (k + 1) % 3))), []).append(i)
    more = [q for L_ in side.values() for q in L_ if not seen[q] and any(seen[z] and nn[z] @ nn[q] > .999 for z in L_)]; seen[more] = True; print('HALVES', len(set(more)))
    cl = np.isin(mid, [MATS.index('cloth')]) & (ar < .02); fold = {}          # a fold of a curtain that no test sees is still part of the curtain: without it one looks through a slit
    for i in np.nonzero(cl)[0]:
        for k in range(3): fold.setdefault(tuple(sorted((int(vi[i][k]), int(vi[i][(k + 1) % 3])))), []).append(i)
    for _ in range(40):
        more = {q for L_ in fold.values() if any(seen[z] for z in L_) for q in L_ if not seen[q]}; seen[list(more)] = True
        if not more: break
    edge = {}          # and whatever touches a face that is seen and is turned to somebody: the test looks at a few points only, and a missing piece of a cone lets one look through an engine
    turned = np.concatenate([((nn[k:k + 4000] @ E.T) - (ce[k:k + 4000] * nn[k:k + 4000]).sum(1)[:, None]).max(1) > .01 for k in range(0, n, 4000)])
    for i in range(n):
        for k in range(3): edge.setdefault(tuple(sorted(tuple(np.round(P3[i][q], 3).tolist()) for q in (k, (k + 1) % 3))), []).append(i)
    more = {q for L_ in edge.values() if len(L_) > 1 and any(seen[z] for z in L_) for q in L_ if not seen[q] and turned[q]}; seen[list(more)] = True; print('NEXT TO', len(more))
    void = ~seen & (ar > .3) & ((E @ nn.T).max(0) - (ce * nn).sum(1) > .01); seen |= void; mid[void] = MATS.index('void'); me.polygons.foreach_set('material_index', mid); print('VOID', int(void.sum()))          # large faces turned to the room that no test sees may still show as a black line through a joint
    b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); lost = [b.faces[i] for i in np.nonzero(~seen)[0]]; [b.faces[i].normal_flip() for i in np.nonzero(flip)[0]]; new = [f for f in bmesh.ops.duplicate(b, geom=[b.faces[i] for i in np.nonzero(both)[0]])['geom'] if isinstance(f, bmesh.types.BMFace)]; [f.normal_flip() for f in new]; bmesh.ops.delete(b, geom=lost, context='FACES')
    b.to_mesh(me); b.free(); n = len(me.polygons); mid = np.zeros(n, np.int32); me.polygons.foreach_get('material_index', mid); print('SEEN', n, '%.0f s' % (time.time() - t0))
    void = mid == MATS.index('void'); uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers['Light'].data.foreach_set('uv', uv); me.polygons.foreach_set('hide', void)
    me.uv_layers.active = me.uv_layers['Light']; bpy.context.tool_settings.mesh_select_mode = (False, False, True); cl = mid == MATS.index('cloth')
    for k, deg in ((cl, 88), (~cl, 62)):                 # a sheet keeps one piece of the light map for all its folds: cut up fold by fold, slivers of it would have a light of their own
        if not (k & ~void).any(): continue
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT'); me.polygons.foreach_set('select', k & ~void); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(deg), island_margin=.0004, margin_method='FRACTION'); bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(shape_method='CONCAVE', margin=1.6 / int(os.environ.get('LM', 2048)), margin_method='FRACTION', rotate=True, scale=True); bpy.ops.object.mode_set(mode='OBJECT'); me.polygons.foreach_set('hide', np.zeros(n, bool)); print('PACKED %.0f s' % (time.time() - t0))
    N = int(os.environ.get('LM', 2048)); im = bpy.data.images.new('LM', N, N, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; EM = {}
    for i, m in enumerate(MATS):
        mt = me.materials[i]; mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); mo = nt.nodes.new('ShaderNodeOutputMaterial'); ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = im; nt.nodes.active = ti
        if m in ('lamp', 'red', 'glow'): s = nt.nodes.new('ShaderNodeEmission'); EM[m] = s
        else:
            s = nt.nodes.new('ShaderNodeBsdfDiffuse'); vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; mx = nt.nodes.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = ALB[m]; nt.links.new(vc.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[0], s.inputs[0])
        if m == 'sign':                                  # a sticker keeps no light from the wall under it
            lp = nt.nodes.new('ShaderNodeLightPath'); mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MAXIMUM'; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mi = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Shadow Ray'], mm.inputs[0]); nt.links.new(lp.outputs['Is Diffuse Ray'], mm.inputs[1]); nt.links.new(mm.outputs[0], mi.inputs[0]); nt.links.new(s.outputs[0], mi.inputs[1]); nt.links.new(tr.outputs[0], mi.inputs[2]); s = mi
        nt.links.new(s.outputs[0], mo.inputs[0])
    sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences
    try: p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; sc.cycles.device = 'GPU'
    except Exception as e: print('no GPU', e)
    sc.world = sc.world or bpy.data.worlds.new('W'); sc.world.use_nodes = True
    for q in sc.world.node_tree.nodes:
        if q.type == 'BACKGROUND': q.inputs[1].default_value = 0
    sc.cycles.max_bounces = sc.cycles.diffuse_bounces = 7; sc.cycles.sample_clamp_indirect = 8; bk = sc.render.bake; bk.use_pass_direct = bk.use_pass_indirect = True; bk.use_pass_color = False; buf = np.zeros(N * N * 4, np.float32); aux = {}; sc.cycles.samples = 1; sc.cycles.use_denoising = False
    for ty in ('POSITION', 'NORMAL'): bpy.ops.object.bake(type=ty, use_clear=True, margin=0, normal_space='OBJECT'); im.pixels.foreach_get(buf); aux[ty] = buf.reshape(N, N, 4)[::-1].copy()
    PO, NO, OK = aux['POSITION'][..., :3], aux['NORMAL'][..., :3] * 2 - 1, aux['NORMAL'][..., :3].sum(-1) > 0; print('light map filled %.0f%%' % (OK.mean() * 100)); sc.cycles.samples = int(os.environ.get('SPP', 1024)); sc.cycles.use_denoising = True
    _lost(me, n, N, PO, NO, OK)
    smooth = smoother(PO, NO, OK)
    def bleed(a):
        ok = OK.copy(); a = np.where(ok, a, 0)
        for _ in range(6):
            s_ = np.zeros_like(a); w_ = np.zeros_like(a)
            for sh in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)): k = np.roll(ok, sh, (0, 1)); s_ += np.roll(a, sh, (0, 1)) * k; w_ += k
            a = np.where(ok, a, s_ / np.maximum(w_, 1)); ok = ok | (w_ > 0)
        return a
    lay = np.zeros((N, N, 3), np.float32)
    for ch, k in enumerate(('lamp', 'red', 'glow')):
        for q, e in EM.items(): e.inputs['Strength'].default_value = {'lamp': 9. * R.A['gain'], 'red': 9., 'glow': 5.}[q] if q == k else 0.
        sc.cycles.samples = int(os.environ.get('SPP', 1024)) // (1 if k == 'lamp' else 3)          # the small lamps are soft and dim: fewer samples do
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, use_clear=True, margin=0); im.pixels.foreach_get(buf); lay[..., ch] = bleed(smooth(buf.reshape(N, N, 4)[::-1, :, 0])); print('LIGHT', k, 'mean %.3f p99 %.2f  %.0f s' % (lay[..., ch][OK].mean(), np.percentile(lay[..., ch][OK], 99), time.time() - t0))
    hi = [max(1e-3, min(float(np.percentile(lay[..., k][OK], 99.8)), 2.6 * float(np.percentile(lay[..., k][OK], 99)))) for k in range(3)]          # the few spots right beside a lamp may burn out: the walls need the steps more
    if os.environ.get('RAW'): np.save(os.path.join(os.environ['RAW'], name + '.npy'), lay.astype(np.float16))
    if not name.startswith('deck'): lay += (np.random.default_rng(1).random(lay.shape, np.float32) - .5) / 127 * np.sqrt(np.maximum(lay, 0) * np.array(hi, np.float32))          # half a step of noise: no bands in the dark
    R.A['scale'] = [round(h, 4) for h in hi]; o8 = np.ones((N, N, 4), np.float32); o8[..., :3] = np.sqrt(np.clip(lay / np.array(hi, np.float32), 0, 1)); img = bpy.data.images.new('LM8', N, N); img.colorspace_settings.name = 'Non-Color'; img.pixels.foreach_set(o8[::-1].ravel()); img.filepath_raw = os.path.join(out, f'../textures/interior_{name}.png'); img.file_format = 'PNG'; img.save()


def _lost(me, n, N, PO, NO, OK):
    """a strip or a rim narrower than one point of the light map has no light of its own, and would come out black: it takes that of the nearest place that faces the same way"""
    uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers['Light'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); vi = np.zeros(n * 3, np.int32); me.polygons.foreach_get('vertices', vi); P = co.reshape(-1, 3)[vi.reshape(-1, 3)]; c = P.mean(1); nn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-12)[:, None]
    m = uv.mean(1); x = np.clip((m[:, 0] * N).astype(int), 0, N - 1); y = np.clip(((1 - m[:, 1]) * N).astype(int), 0, N - 1); size = np.linalg.norm(P - c[:, None], axis=2).max(1); bad = np.ones(n, bool)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): yy, xx = np.clip(y + dy, 0, N - 1), np.clip(x + dx, 0, N - 1); bad &= ~(OK[yy, xx] & (np.linalg.norm(PO[yy, xx] - c, axis=1) < size + .03) & ((NO[yy, xx] * nn).sum(1) > .3))          # its own light, or that which ran over from a neighbour of the same surface, is next to it
    J = np.nonzero(bad)[0]
    if not len(J): return
    Y_, X_ = np.nonzero(OK); Y_, X_ = Y_[::3], X_[::3]; q = PO[Y_, X_]; w = NO[Y_, X_]; side = lambda v: np.abs(v).argmax(1) * 2 + (np.take_along_axis(v, np.abs(v).argmax(1)[:, None], 1)[:, 0] > 0); C = .06; key = lambda a, s: ((a[:, 0] + 400) * 20011 + (a[:, 1] + 400)) * 20011 * 7 + (a[:, 2] + 400) * 7 + s
    g = np.floor(q / C).astype(np.int64); K, first = np.unique(key(g, side(w)), return_index=True); g = np.floor(c[J] / C).astype(np.int64); s = side(nn[J]); best = np.full(len(J), np.inf); at_ = np.full(len(J), -1)
    for d in sorted(((i, j, k) for i in range(-4, 5) for j in range(-4, 5) for k in range(-4, 5)), key=lambda d: sum(v * v for v in d)):
        if best.max() <= (max(abs(v) for v in d) - 1) * C: break
        z = key(g + np.array(d), s); f = np.minimum(np.searchsorted(K, z), len(K) - 1); hit = K[f] == z; e = np.where(hit, np.linalg.norm(q[first[f]] - c[J], axis=1) + .08 * (1 - (w[first[f]] * nn[J]).sum(1)), np.inf); b = e < best; best[b] = e[b]; at_[b] = first[f][b]
    ok = at_ >= 0; uv[J[ok]] = np.stack([(X_[at_[ok]] + .5) / N, 1 - (Y_[at_[ok]] + .5) / N], 1)[:, None]; me.uv_layers['Light'].data.foreach_set('uv', uv.ravel().astype(np.float32)); print('NO LIGHT OF THEIR OWN %d faces, %d helped' % (len(J), ok.sum()))


def smoother(PO, NO, OK):
    """evens out the grain of the bake over neighbours that lie on the same surface; how far, depends on how much one point of the light map covers"""
    st_ = np.sqrt(((np.roll(PO, 1, 1) - PO) ** 2).sum(-1)); ok2 = OK & np.roll(OK, 1, 1) & (st_ < .3); t = float(np.median(st_[ok2])); print('a point of light covers %.1f cm' % (t * 100))
    I = np.flatnonzero(OK); N_ = OK.shape[1]; P_ = PO.reshape(-1, 3); M_ = NO.reshape(-1, 3); K_ = OK.ravel(); W = []          # only the points in use; the weights are the same for every light, so they are worked out once
    for st, sg in ((1, .03), (2, .06)) if t < .02 else ((1, t * 1.6), (2, t * 3.0), (1, t * 1.6)):
        w_ = np.ones(len(I), np.float32); L = []
        for dy in (-st, 0, st):
            for dx in (-st, 0, st):
                if not (dx or dy): continue
                J = ((I // N_ - dy) % OK.shape[0]) * N_ + (I % N_ - dx) % N_; w = (np.exp(-((P_[J] - P_[I]) ** 2).sum(-1) / (sg * sg) * 2) * ((M_[J] * M_[I]).sum(-1) > .9) * K_[J]).astype(np.float32); w_ += w; L.append((dy, dx, w))
        W.append((L, w_))
    def smooth(a):
        f = a.astype(np.float32).ravel().copy()
        for L, w_ in W:
            s_ = f[I].copy()
            for dy, dx, w in L: s_ += f[((I // N_ - dy) % OK.shape[0]) * N_ + (I % N_ - dx) % N_] * w
            f[I] = s_ / w_
        return f.reshape(a.shape)
    return smooth


MOODY = {'radar', 'dome', 'memorial', 'servers', 'blackbox', 'engine_ctl', 'warpcoil'}
def _gain(R):
    """how much stronger the lamps of a wide or high room burn than those of the wash room, which has .044 m2 of lamp for each m2 of floor; rooms meant to be dark get little of it"""
    me = next((os.path.basename(q)[5:-3] for q in sys.argv if os.path.basename(q).startswith('room_')), ''); g = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'room_gain.json'); trim = json.load(open(g)).get(me, 1.) if os.path.exists(g) else 1.          # measured on photographs by room_light.py
    if 'gain' in R.A: return round(R.A['gain'] * trim, 2)
    k = MATS.index('lamp'); a = 0.
    for f, m in zip(R.f, R.m):
        if m == k: n = V((0, 0, 0)); P = [R.v[i] for i in f]; [n.__iadd__((q - P[0]).cross(r - P[0])) for q, r in zip(P[1:], P[2:])]; a += n.length / 4          # half of a strip looks into its housing
    f = sum((q[1] - q[0]) * (q[3] - q[2]) for q in R.A['floors']) or 1.
    print('RATIO %.4f' % (a / f)); return round(trim * min(1.3 if me in MOODY else 5., max(1., GAIN0 / max(a / f, 1e-4))), 2)

def _look(R, ob, me):
    """Photographs instead of a bake: LOOK=C:/dir/name renders every view in R.A['views'] ([eye], [target]) to name_0.png ..., nothing is exported."""
    T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../game/godot/textures/room'); SZ = dict(walltile=1.2, floortile=1.2, steel=.6, paint=1.2, ceramic=.6, plastic=.3, rubber=.48, stone=.6, cloth=.12, panel=1.2); sc = bpy.context.scene
    for i, m in enumerate(MATS):
        mt = me.materials[i]; mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); mo = nt.nodes.new('ShaderNodeOutputMaterial'); L = nt.links.new
        if m in ('lamp', 'red', 'glow'): e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = R.A.get('tone', {}).get(m) or dict(lamp=(1, .92, .8, 1), red=(1, .06, .03, 1), glow=(.3, .74, 1, 1))[m]; e.inputs[1].default_value = dict(lamp=14 * R.A['gain'], red=2, glow=4)[m]; L(e.outputs[0], mo.inputs[0]); continue
        b = nt.nodes.new('ShaderNodeBsdfPrincipled'); L(b.outputs[0], mo.inputs[0]); b.inputs['Metallic'].default_value = float(m in ('steel', 'mirror')); b.inputs['Roughness'].default_value = .03 if m in ('mirror', 'water') else .5
        if m in ('mirror', 'water', 'void'): continue
        t = nt.nodes.new('ShaderNodeTexImage'); uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; mx = nt.nodes.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; L(t.outputs[0], mx.inputs[0]); L(vc.outputs[0], mx.inputs[1]); L(mx.outputs[0], b.inputs['Base Color'])
        if m == 'sign': t.image = bpy.data.images.load(os.path.join(T, 'signs%s.png' % PLAN)); L(uv.outputs[0], t.inputs[0]); L(t.outputs[1], b.inputs['Alpha']); continue
        sv = nt.nodes.new('ShaderNodeVectorMath'); sv.operation = 'SCALE'; sv.inputs[3].default_value = 1 / SZ[m]; L(uv.outputs[0], sv.inputs[0]); L(sv.outputs[0], t.inputs[0]); t.image = bpy.data.images.load(os.path.join(T, m + '_c.png')); q = nt.nodes.new('ShaderNodeTexImage'); q.image = bpy.data.images.load(os.path.join(T, m + '_n.png')); q.image.colorspace_settings.name = 'Non-Color'; q.image.alpha_mode = 'CHANNEL_PACKED'; L(sv.outputs[0], q.inputs[0]); x = nt.nodes.new('ShaderNodeSeparateColor'); L(q.outputs[0], x.inputs[0]); L(x.outputs[2], b.inputs['Roughness'])
    sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences
    try: p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; sc.cycles.device = 'GPU'
    except Exception as e: print('no GPU', e)
    sc.cycles.samples = int(os.environ.get('SPP', 48)); sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.view_settings.view_transform = 'AgX'; c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); sc.camera = o; c.angle = math.radians(82); c.clip_start = .04
    for i, (e, t) in enumerate(R.A.get('views', [])): e, t = B(e), B(t); o.location = e; o.rotation_euler = (t - e).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.environ['LOOK'] + f'_{i}.png'; bpy.ops.render.render(write_still=True)
    print('LOOKED', len(R.A.get('views', [])))
