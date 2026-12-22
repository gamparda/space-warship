"""8 km ship -> game meshes, instance table, 80 m occupancy.
blender -b --factory-startup --python export_titan.py -- OUTDIR DATADIR     (PART=titan|battery|tiles)"""
import json, math, os, sys
what = os.environ.get('PART', 'titan'); os.environ['PART'] = 'none'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector as V
from export_game import IDS, name2id, attrs, part, bake_ao, save, clear, OUT, GAME, kit, sc
import titan
DATA = sys.argv[sys.argv.index('--') + 2]
TM = titan.materials()
alias = {'steel': 't_metal', 'metal': 't_metal', 'dark': 't_dark', 'copper': 't_copper', 'rubber': 't_dark', 'glow': 't_glow', 'core': 't_core', 'lamp': 't_lamp', 'white': 't_white', 'armor': 't_armor', 'armor2': 't_armor2', 'hull': 't_hull'}
for k, m in TM.items(): name2id[m.name.split('.')[0]] = IDS.index(alias[k])
CELL, N = 80., (102, 29, 29)
Q = lambda v: [round(float(v.x), 3), round(float(v.z), 3), round(float(-v.y), 3)]      # Godot axes

if what == 'battery':
    c = kit.reset_collection('BAT'); out = bpy.data.collections.new('O'); sc.collection.children.link(out); K = kit.Kit(c, TM, 4); K.s = 12
    rt = {g: kit.empty(g, c, (0, 0, 0)) for g in ('BBase', 'BHouse', 'BGun')}
    for a, b, r0, r1, m in ((-8, 6, 70, 66, 't'), (6, 12, 58, 58, 'd')): K.cyl('BBase', 'armor2' if m == 't' else 'dark', (0, 0, a), (0, 0, b), r0, r1, 48)
    for i in range(24): a = i * math.pi / 12; K.box('BBase', 'armor', (64 * math.cos(a), 64 * math.sin(a), 7), (9, 11, 5), Matrix.Rotation(a, 3, 'Z'))
    prof = [(-78, 38, 22), (-58, 52, 46), (16, 52, 46), (60, 36, 26)]; R = [[(x, -w, 13), (x, w, 13), (x, w * .78, h), (x, -w * .78, h)] for x, w, h in prof]
    K.loft('BHouse', 'hull', R)
    for r0, r1 in zip(R, R[1:]):
        for j in range(4): k = (j + 1) % 4; K.plates('BHouse', (r0[j], r1[j], r1[k], r0[k]), (sum(p[0] for p in r0 + r1) / 8, 0, 26), 'armor', 2.4, 1.0, (11, 34), skip=.1, bolts=0, extras=0, alt=('armor2', .25))
    for y in (-30, 30): K.box('BHouse', 'armor2', (-34, y, 48), (26, 12, 9), taper=(.8, .7)); K.box('BHouse', 'lamp', (-20.8, y, 48), (.5, 7, 2), fine=True)
    for y in (-14, 0, 14): K.cyl('BHouse', 'metal', (-30, y, 45), (-30, y, 45 + 16 + y * .3), .8, .3, 8)
    K.box('BGun', 'hull', (6, 0, 0), (44, 74, 20))
    for y in (-27, -9, 9, 27):
        K.box('BGun', 'armor', (42, y, 0), (34, 15, 17), taper=(.9, .8))
        for s in (1, -1):
            K.box('BGun', 'dark', (104, y, 4.0 * s), (150, 7.5, 3.2)); K.box('BGun', 'glow', (110, y, 1.9 * s), (130, 2.2, .5), fine=True)
        for i in range(8): K.box('BGun', 'armor2' if i % 2 else 'metal', (62 + i * 16, y, 0), (4.4, 10.5, 12.5))
        K.box('BGun', 'armor', (180, y, 0), (9, 11.5, 13.5))
    K.finish(rt, 'BAT', bevel=.35)
    P = [part(g, [o for o in c.objects if o.parent == rt[g] and o.type == 'MESH'], Matrix.Identity(4), out) for g in rt]
    for o in list(c.objects): bpy.data.objects.remove(o)
    for o in P:
        for q in P: q.hide_render = q is not o
        bake_ao([o], 25)
    save('battery.glb', P)
elif what == 'tiles':
    out = bpy.data.collections.new('O'); sc.collection.children.link(out); P = []
    slot = ['t_armor2', 't_hull', 't_metal', 't_lamp', 't_armor']
    for k, me in enumerate(titan.tiles(TM)):
        n = len(me.loops); col = np.ones((n, 4), np.float32); col[:, 1] = 0
        tot = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', tot); mi = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi)
        R = np.random.default_rng(k); col[:, 2] = np.repeat(np.repeat(R.random(len(mi) // 5 + 1), 5)[:len(mi)], tot); col[:, 3] = np.repeat(np.array([(IDS.index(s) + .5) / 32 for s in slot])[mi], tot)
        me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', col.ravel()); me.materials.clear(); me.materials.append(GAME); me.polygons.foreach_set('material_index', mi * 0)
        o = bpy.data.objects.new(f'Tile{k}', me); out.objects.link(o); P.append(o)
    for o in P:
        for q in P: q.hide_render = q is not o
        bake_ao([o], 30)
    save('tiles.glb', P)
else:
    bat = []; titan.battery = lambda K, p, nrm, L=190: bat.append((V(p), V(nrm).normalized()))
    coll, n = titan.build(); bpy.context.view_layer.update()
    det = bpy.data.collections['TITAN_Machinery']; inst, pd, pts = [], [], []
    for o in det.objects:
        if o.name.startswith('TIT_g'):
            m = o.matrix_world; k = int(o.data.name.split('_')[2][0]); inst.append([k] + Q(m.col[0].xyz) + Q(m.col[2].xyz) + Q(-m.col[1].xyz) + Q(m.translation)); pts.append((m.translation + m.col[2].xyz.normalized() * 10, 5000.))
        elif o.name.startswith('TIT_PD'): m = o.matrix_world; pd.append((m.translation.copy(), m.col[2].xyz.normalized()))
    np.array(inst, np.float32).tofile(os.path.join(OUT, 'titan_tiles.bin'))
    out = bpy.data.collections.new('O'); sc.collection.children.link(out)
    H = part('Titan', [o for o in coll.objects if o.type == 'MESH'], Matrix.Identity(4), out)
    for cn in ('TITAN', 'TITAN_Machinery'):
        for o in list(bpy.data.collections[cn].objects): bpy.data.objects.remove(o)
    # occupancy: surface area per 80 m cell
    me = H.data; v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); t = np.zeros(len(me.polygons) * 3, np.int32); me.polygons.foreach_get('vertices', t); T = v[t.reshape(-1, 3)]
    ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; R = np.random.default_rng(1); cnt = np.maximum(1, (ar / 250).astype(int)); idx = np.repeat(np.arange(len(ar)), cnt); a, b = R.random(len(idx)), R.random(len(idx)); f = a + b > 1; a[f], b[f] = 1 - a[f], 1 - b[f]
    X = T[idx, 0] + (T[idx, 1] - T[idx, 0]) * a[:, None] + (T[idx, 2] - T[idx, 0]) * b[:, None]; w = (ar / cnt)[idx]
    X = np.vstack([X, [p for p, _ in pts]]); w = np.concatenate([w, [q for _, q in pts]])
    c = np.floor(X / CELL + np.array(N) / 2).astype(int); ok = ((c >= 0) & (c < np.array(N))).all(1); area = np.zeros(N); np.add.at(area, tuple(c[ok].T), w[ok])
    np.savez_compressed(os.path.join(DATA, 'titan_cells.npz'), area=area)
    json.dump({'battery': [[*p, *q] for p, q in bat], 'pd': [[*p, *q] for p, q in pd]}, open(os.path.join(DATA, 'titan_mounts.json'), 'w'))
    print('INFO tiles', len(inst), 'batteries', len(bat), 'pd', len(pd), 'cells>400', int((area > 400).sum()), 'bounds', v.min(0), v.max(0))
    bake_ao([H], 260); save('titan.glb', [H])
print('EXPORT DONE', what)
