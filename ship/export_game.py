"""Bake the Blender models into game meshes (glTF).
blender -b --factory-startup --python export_game.py -- OUTDIR
One mesh per moving part, one material for everything. Corner colour carries what the shader needs:
R ambient occlusion, G bevel (edge wear), B random per plate, A material id."""
import math, os, random, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kit, turret, cruiser, escorts, fleet

OUT = sys.argv[sys.argv.index('--') + 1]
IDS = ['armor', 'armor2', 'accent', 'hull', 'white', 'steel', 'dark', 'copper', 'rubber', 'hazard', 'lamp', 'red', 'glass', 'rad0', 'rad1', 'rad2', 'drive', 'tank',
       't_armor', 't_armor2', 't_hull', 't_metal', 't_dark', 't_copper', 't_glow', 't_core', 't_lamp', 't_white']
for o in list(bpy.context.scene.objects): bpy.data.objects.remove(o)
M = cruiser.materials(); M['tank'] = M['white']
name2id = {}
for k, m in kit.make_materials().items(): name2id[m.name.split('.')[0]] = IDS.index(k)
for k, m in M.items(): name2id[m.name.split('.')[0]] = IDS.index('tank' if m.name.startswith('CRU_Tank') else k)
EDGE = bpy.data.materials.new('EDGE')
GAME = bpy.data.materials.new('SHIP')
dg = lambda: bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene


def attrs(me, mid):
    """edge / random / id colour, before AO."""
    n = len(me.loops); col = np.ones((n, 4), np.float32); col[:, 1] = 0
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    isl = np.zeros(len(bm.faces), np.float32); seen = [False] * len(bm.faces); R = random.Random(mid)
    for f in bm.faces:
        if seen[f.index]: continue
        r = R.random(); st = [f]; seen[f.index] = True
        while st:
            a = st.pop(); isl[a.index] = r
            for e in a.edges:
                for b in e.link_faces:
                    if not seen[b.index]: seen[b.index] = True; st.append(b)
    bm.free()
    tot = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', tot)
    mi = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi)
    col[:, 1] = np.repeat((mi == 1).astype(np.float32), tot); col[:, 2] = np.repeat(isl, tot); col[:, 3] = (mid + .5) / 32
    a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', col.ravel())


def part(name, objs, origin, coll, seg=1):
    """Join `objs` into one mesh in the frame `origin`."""
    out = []
    for o in objs:
        mid = name2id[o.data.materials[0].name.split('.')[0]]
        for m in o.modifiers:
            if m.type == 'BEVEL': m.segments = seg; m.material = 1
        if len(o.data.materials) < 2: o.data.materials.append(EDGE)
    bpy.context.view_layer.update(); d = dg()
    for o in objs:
        mid = name2id[o.data.materials[0].name.split('.')[0]]
        me = bpy.data.meshes.new_from_object(o.evaluated_get(d), preserve_all_data_layers=True, depsgraph=d)
        attrs(me, mid); me.transform(origin.inverted() @ o.matrix_world)
        me.materials.clear(); me.materials.append(GAME)
        me.polygons.foreach_set('material_index', np.zeros(len(me.polygons), np.int32))
        q = bpy.data.objects.new(name, me); coll.objects.link(q); q.matrix_world = origin; out.append(q)
    bpy.ops.object.select_all(action='DESELECT')
    for q in out: q.select_set(True)
    bpy.context.view_layer.objects.active = out[0]
    if len(out) > 1: bpy.ops.object.join()
    r = bpy.context.view_layer.objects.active; r.name = r.data.name = name
    t = r.modifiers.new('t', 'TRIANGULATE'); t.keep_custom_normals = True if hasattr(t, 'keep_custom_normals') else None
    bpy.ops.object.modifier_apply(modifier='t')
    return r


def bake_ao(objs, dist, others=()):
    """AO into R. Baked to a scratch attribute, then merged."""
    sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences
    try: p.compute_device_type = 'OPTIX'; p.get_devices(); sc.cycles.device = 'GPU'
    except Exception: pass
    sc.cycles.samples = 48; sc.world = sc.world or bpy.data.worlds.new('W'); sc.world.light_settings.distance = dist
    for o in objs:
        me = o.data; a = me.color_attributes.new('AO', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = a
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
        n = len(me.loops); x = np.zeros(n * 4, np.float32); y = np.zeros(n * 4, np.float32)
        me.color_attributes['AO'].data.foreach_get('color', x); me.color_attributes['Col'].data.foreach_get('color', y)
        y[0::4] = np.clip(x[0::4], 0, 1); me.color_attributes['Col'].data.foreach_set('color', y)
        me.color_attributes.remove(me.color_attributes['AO']); me.color_attributes.active_color = me.color_attributes['Col']
        print('PART', o.name, len(me.polygons), 'tris, mean AO %.2f' % float(y[0::4].mean()))


def save(path, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, path), export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
                              export_materials='PLACEHOLDER', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_texcoords=False, export_animations=False)


def clear():
    for o in list(sc.objects): bpy.data.objects.remove(o)


what = os.environ.get('PART', 'all')
if what in ('all', 'turret'):
    c = turret.build(); bpy.context.view_layer.update(); out = bpy.data.collections.new('OUT'); sc.collection.children.link(out)
    G = {n: bpy.data.objects['TUR_' + n] for n in ('Root', 'Yaw', 'Pitch', 'Gun_L')}
    ch = lambda e: [o for o in c.objects if o.parent == e and o.type == 'MESH']
    P = [part('Base', ch(G['Root']), G['Root'].matrix_world.copy(), out), part('House', ch(G['Yaw']), G['Yaw'].matrix_world.copy(), out),
         part('Gun', ch(G['Gun_L']), G['Gun_L'].matrix_world.copy(), out)]
    for o in list(c.objects): bpy.data.objects.remove(o)
    bake_ao(P, 2.5)
    save('turret.glb', P); clear()
if what in ('all', 'ship'):
    turret.build(); c = kit.reset_collection('SPINE'); root = kit.empty('R', c, (0, 0, 0))
    K = kit.Kit(c, M, 22); K.s = 4; cruiser.spine(K, c, root); K.finish({'S': root}, 'CRU', bevel=.14)
    out = bpy.data.collections.new('OUT2'); sc.collection.children.link(out)
    P = [part('Hull', [o for o in c.objects if o.type == 'MESH'], Matrix.Identity(4), out)]
    for n in ('SPINE', 'SHIP_Turret'):
        for o in list(bpy.data.collections[n].objects): bpy.data.objects.remove(o)
    bake_ao(P, 9); save('spine.glb', P); clear()
if what in ('all', 'bits'):
    # what a 5 m cell looks like inside, and what flies off it
    c = kit.reset_collection('BITS'); out = bpy.data.collections.new('OUT3'); sc.collection.children.link(out); P = []
    def make(name, f, seed, bevel=.05):
        root = kit.empty(name + '_r', c, (0, 0, 0)); K = kit.Kit(c, M, seed); f(K, K.rng); K.finish({'S': root}, name, bevel)
        P.append(part(name, [o for o in c.objects if o.parent == root], Matrix.Identity(4), out))
    def guts(K, R):
        h, g = 2.42, 'S'
        for a in (-h, h):
            for b in (-h, h):
                K.box(g, 'armor2', (0, a, b), (5, .34, .34)); K.box(g, 'armor2', (a, 0, b), (.34, 5, .34)); K.box(g, 'armor2', (a, b, 0), (.34, .34, 5))
        for z in (-1.0, 1.35): K.box(g, 'hull', (0, 0, z), (4.7, 4.7, .16))
        for i in range(9):
            ax = R.randrange(3); p = [R.uniform(-2, 2) for _ in range(3)]; a, b = list(p), list(p); a[ax], b[ax] = -2.45, 2.45
            r = R.choice((.09, .13, .2, .3)); m = R.choice(('dark', 'steel', 'copper', 'rubber', 'dark')); K.cyl(g, m, a, b, r, None, 12)
            for t in (-1.6, 0, 1.6): q = list(p); q[ax] = t; e = list(q); e[ax] += .16; K.cyl(g, 'steel', q, e, r * 1.35, None, 12)
        for _ in range(6): K.box(g, R.choice(('dark', 'armor2', 'accent', 'hull')), [R.uniform(-1.7, 1.7) for _ in range(3)], [R.uniform(.5, 1.7) for _ in range(3)])
        for s in (-1, 1): K.loft(g, 'dark', [[(-2.4, -2.4, 2.3 * s), (-2.1, -2.4, 2.3 * s), (-2.1, -2.2, 2.3 * s)], [(2.1, 2.4, 2.3 * s), (2.4, 2.4, 2.3 * s), (2.4, 2.2, 2.3 * s)]])
    for i in range(3): make(f'Guts{i}', guts, 3 + i)
    def plate(K, R):
        pts = [(math.cos(t) * R.uniform(1.4, 3), math.sin(t) * R.uniform(1.1, 2.6)) for t in (i * math.pi / 4 for i in range(8))]; b = R.uniform(.05, .14)
        K.loft('S', R.choice(('armor', 'armor2')), [[(x, y, x * x * b + z) for x, y in pts] for z in (-.25, .25)])
        for y in (-.7, .7): K.box('S', 'hull', (0, y, -.4), (3, .22, .4))
    def beam(K, R):
        for y in (-.5, .5): K.box('S', 'dark', (0, y, 0), (5.5, .18, 1))
        K.box('S', 'armor2', (0, 0, 0), (5.2, .9, .16)); K.cyl('S', 'copper', (-3, .2, .4), (2.2, .1, .5), .16, None, 10)
    def junk(K, R):
        for _ in range(5): K.box('S', R.choice(('dark', 'hull', 'steel', 'accent')), [R.uniform(-.8, .8) for _ in range(3)], [R.uniform(.5, 1.8) for _ in range(3)], Matrix.Rotation(R.uniform(0, 3), 3, 'X'))
        K.pipe('S', 'rubber', [(-1.8, 0, 0), (0, 1, .6), (1.5, .6, 1.6), (2.4, -.6, 1.2)], .12)
    make('Bit0', plate, 5); make('Bit1', plate, 9); make('Bit2', beam, 7); make('Bit3', junk, 8)
    for o in list(c.objects): bpy.data.objects.remove(o)
    for o in P:
        for q in P: q.hide_render = q is not o
        bake_ao([o], 2)
    save('bits.glb', P)
if what in ('all', 'escorts', 'fleet'):
    # the destroyer and the sniper, and which cells of the damage grid their hulls fill
    DET = {'Dagger': 2.2, 'Longbow': 7, 'Quiver': 14, 'Kestrel': .4, **{q[0]: q[6] for q in fleet.FLEET}}
    for name, f, cell, n, bevel, ao in ([] if what == 'fleet' else [('Dagger', escorts.dagger, 3., (62, 44, 20), .07, 5), ('Longbow', escorts.longbow, 10., (71, 23, 25), .22, 20), ('Quiver', escorts.quiver, 20., (77, 22, 32), .45, 45), ('Kestrel', escorts.kestrel, 0, None, .012, 1.)]) + ([] if what == 'escorts' else [q[:6] for q in fleet.FLEET]):
        if os.environ.get('ONLY') and name not in os.environ['ONLY'].split(','): continue
        c = kit.reset_collection('ESC'); root = kit.empty('R', c, (0, 0, 0)); K = kit.Kit(c, M, 31); K.s = DET[name]; f(K, c, root); K.finish({'S': root}, 'ESC', bevel=bevel)
        out = bpy.data.collections.new('OUT_' + name); sc.collection.children.link(out); P = [part(name, [o for o in c.objects if o.type == 'MESH'], Matrix.Identity(4), out)]
        for o in list(c.objects): bpy.data.objects.remove(o)
        if cell:
            me = P[0].data; X = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', X); X = X.reshape(-1, 3); F = np.zeros(len(me.polygons) * 3, np.int32); me.polygons.foreach_get('vertices', F); T = X[F.reshape(-1, 3)]
            S = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; rg = np.random.default_rng(3); k = rg.choice(len(T), 3000000, p=S / S.sum()); u, v = rg.random((2, len(k), 1)); w = u + v > 1; u, v = np.where(w, 1 - u, u), np.where(w, 1 - v, v)
            q = np.floor((T[k, 0] + (T[k, 1] - T[k, 0]) * u + (T[k, 2] - T[k, 0]) * v) / cell + np.array(n) / 2).astype(int); print('BOUNDS', name, X.min(0), X.max(0), 'outside', int(((q < 0) | (q >= n)).any(1).sum())); q = np.clip(q, 0, np.array(n) - 1)
            area = np.zeros(n); np.add.at(area, tuple(q.T), S.sum() / len(k)); np.savez_compressed(os.path.join(os.environ.get('CELLS', OUT), name.lower() + '_cells.npz'), area=area.astype(np.float32))
        bake_ao(P, ao); save(name.lower() + '.glb', P); clear()
print('EXPORT DONE', what)
