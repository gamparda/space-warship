"""Simpler versions of every game mesh for when it is far away, with the measured error of each.
blender -b --factory-startup --python make_lods.py -- MODELDIR OUTDIR PART[,PART]
Each level is checked both ways against the original, so the engine can switch while the difference is under one pixel.
Hulls are cut into slices along the ship: slices out of sight are skipped, and only a slice with holes pays for holes."""
import json, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
SRC, OUT, WHAT = sys.argv[sys.argv.index('--') + 1:][:3]
SETS = {'turret': (['Base', 'House', 'Gun'], [.05, .12, .3, .7, 1.6, 4.]), 'battery': (['BBase', 'BHouse', 'BGun'], [.7, 1.8, 5., 14.]), 'tiles': ([f'Tile{k}' for k in range(8)], [2., 3.5, 5., 7., 9., 12., 16., 22.]),
        'bits': (['Guts0', 'Guts1', 'Guts2'], [.08, .2, .5, 1.2]), 'spine': (['Hull'], [.12, .3, .8, 2., 5.]), 'dagger': (['Dagger'], [.08, .2, .5, 1.3, 3.2]), 'longbow': (['Longbow'], [.25, .7, 1.8, 4.5, 11.]), 'quiver': (['Quiver'], [.4, 1.1, 2.8, 7., 17.]), 'kestrel': (['Kestrel'], [.02, .06, .2, .6]), 'sparrow': (['Sparrow'], [.06, .16, .4, 1., 2.4]), 'mule': (['Mule'], [.08, .2, .5, 1.3, 3.2]), 'ox': (['Ox'], [.12, .3, .8, 2., 5.]), 'aegis': (['Aegis'], [.09, .22, .55, 1.4, 3.5]), 'heron': (['Heron'], [.09, .22, .55, 1.4, 3.5]), 'wasp': (['Wasp'], [.07, .18, .45, 1.2, 3.]), 'magpie': (['Magpie'], [.07, .18, .45, 1.2, 3.]), 'badger': (['Badger'], [.09, .22, .55, 1.4, 3.5]), 'swift': (['Swift'], [.05, .13, .33, .85, 2.]), 'moth': (['Moth'], [.11, .28, .7, 1.8, 4.5]), 'rhino': (['Rhino'], [.12, .3, .8, 2., 5.]), 'jackal': (['Jackal'], [.1, .25, .6, 1.5, 3.8]), 'greyhound': (['Greyhound'], [.12, .3, .8, 2., 5.]), 'wolfhound': (['Wolfhound'], [.25, .6, 1.6, 4., 10.]), 'hermit': (['Hermit'], [.2, .5, 1.3, 3.3, 8.]), 'mammoth': (['Mammoth'], [.3, .8, 2.2, 5.5, 14.]), 'finch': (['Finch'], [.05, .12, .3, .8, 2.]), 'vulture': (['Vulture'], [.3, .8, 2., 5., 12.5]), 'cheetah': (['Cheetah'], [.45, 1.2, 3.1, 7.8, 19.]), 'crane': (['Crane'], [.2, .5, 1.3, 3.3, 8.]), 'tortoise': (['Tortoise'], [.35, .9, 2.4, 6., 15.]), 'mastiff': (['Mastiff'], [.5, 1.3, 3.4, 8.5, 21.]), 'hyena': (['Hyena'], [.45, 1.2, 3.1, 7.8, 19.]), 'boar': (['Boar'], [.08, .2, .5, 1.3, 3.2]), 'porcupine': (['Porcupine'], [.1, .26, .65, 1.7, 4.2]),
        'titan': (['Titan'], [2., 5., 12., 30., 80.])}
SLICE = {'Hull': (5, 60.), 'Dagger': (4, 48.), 'Longbow': (6, 120.), 'Quiver': (8, 190.), 'Sparrow': (3, 38.), 'Mule': (3, 52.), 'Ox': (5, 66.), 'Aegis': (4, 48.), 'Heron': (4, 72.), 'Wasp': (4, 41.), 'Magpie': (3, 45.), 'Badger': (4, 52.), 'Boar': (4, 45.), 'Porcupine': (5, 54.), 'Swift': (3, 32.), 'Moth': (5, 53.), 'Rhino': (5, 61.), 'Jackal': (4, 59.), 'Greyhound': (5, 60.), 'Wolfhound': (6, 108.), 'Hermit': (6, 88.), 'Mammoth': (8, 116.), 'Finch': (4, 16.), 'Vulture': (8, 118.), 'Cheetah': (9, 170.), 'Crane': (7, 96.), 'Tortoise': (8, 126.), 'Mastiff': (10, 170.), 'Hyena': (9, 164.), 'Titan': (10, 802.)}


def islands(n, F):
    p = np.arange(n)
    while True:                                   # smallest label wins, spread over the triangles
        m = p[F].min(1); q = p.copy()
        for k in range(3): np.minimum.at(q, F[:, k], m)
        q = q[q]
        if (q == p).all(): return p
        p = q


def mesh(P, F, C):
    me = bpy.data.meshes.new('m'); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel()); me.loops.add(len(F) * 3); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32))
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F), dtype=np.int32) * 3); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); me.update(calc_edges=True); a.data.foreach_set('color', C.reshape(-1).astype(np.float32)); return me


def arrays(me):
    P = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); F = np.zeros(len(me.polygons) * 3, np.int32); me.polygons.foreach_get('vertices', F)
    C = np.zeros(len(me.loops) * 4, np.float32); me.color_attributes['Col'].data.foreach_get('color', C); return P.reshape(-1, 3), F.reshape(-1, 3), C.reshape(-1, 3, 4)


def tree(P, F): return BVHTree.FromPolygons([tuple(p) for p in P.tolist()], F.tolist(), epsilon=0.)
def far(T, X):
    r = 0.
    for x in X.tolist():
        h = T.find_nearest(x)
        r = max(r, h[3] if h[3] is not None else 1e9)
    return r


def thin(P, F, C, ratio):
    o = bpy.data.objects.new('o', mesh(P, F, C)); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True
    d = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(d), preserve_all_data_layers=True, depsgraph=d); r = arrays(me); x = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(x); bpy.data.meshes.remove(me); return r


def corners(P, F, C, angle=38.):
    """split back into corners with normals: soft inside, hard across real edges"""
    me = mesh(P, F, C); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.set_sharp_from_angle(angle=np.radians(angle)); N = np.zeros(len(F) * 9, np.float32); me.corner_normals.foreach_get('vector', N); bpy.data.meshes.remove(me); return P[F].reshape(-1, 3), N.reshape(-1, 3), C.reshape(-1, 4)


def pack(p, n, c):
    q = np.concatenate([np.round(p, 5), np.round(n, 3), np.round(c * 255) / 255], 1).astype(np.float32); u, i = np.unique(q, axis=0, return_inverse=True); return u, i.reshape(-1).astype(np.int32)


def levels(name, P0, N0, C0, F0, errs, whole=None):
    """P0..F0: the untouched mesh. Returns vertex table and [(error, indices)]"""
    tab = [np.concatenate([P0, N0, C0], 1).astype(np.float32)]; L = [(0., F0.reshape(-1).astype(np.int32))]; at = len(P0)
    key = np.round(P0 / max(1e-4, np.ptp(P0, 0).max() * 2e-7)).astype(np.int64); _, fi, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); P = P0[fi].astype(np.float32); F = inv[F0]; C = C0[F0]
    ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F = F[ok]; C = C[ok]; T0 = tree(P, F); lab = islands(len(P), F)
    lo = np.full((len(P), 3), 1e9); hi = -lo
    for a in range(3): np.minimum.at(lo[:, a], lab, P[:, a]); np.maximum.at(hi[:, a], lab, P[:, a])
    size = np.where(hi[:, 0] > -1e8, np.linalg.norm(hi - lo, axis=1), 0)[lab]; last = len(F); R = np.random.default_rng(1); probe = P if len(P) < 30000 else P[R.choice(len(P), 30000, False)]
    for e in errs:
        keep = size[F[:, 0]] > e * .8; f = F[keep]; c = C[keep]
        if len(f) < 8: break
        if len(F0) < 200: break
        us, iv = np.unique(f, return_inverse=True); p = P[us]; f = iv.reshape(-1, 3); a, b, best = 0., 1., (p, f, c)
        for step in range(7):
            r = (a + b) / 2; q = thin(p, f, c, r)
            if len(q[1]) < 4: a = r; continue
            t = tree(q[0], q[1]); cen = q[0][q[1]].mean(1); cen = cen if len(cen) < 8000 else cen[R.choice(len(cen), 8000, False)]
            bad = max(far(t, probe), far(T0, cen)) > e
            if bad: a = r
            else: b = r; best = q
        if len(best[1]) > last * (.85 if name.startswith('Tile') else .7): continue
        real = max(far(tree(best[0], best[1]), probe), far(T0, best[0][best[1]].mean(1)))
        if real > e * 1.6: continue
        v, i = pack(*corners(*best)); tab.append(v); L.append((max(real, e * .5), i + at)); at += len(v); last = len(best[1])
    print('LOD', name, len(F0), '->', ['%d@%.2f' % (len(i) // 3, e) for e, i in L[1:]], flush=True); return np.concatenate(tab), L


for w in WHAT.split(','):
    names, errs = SETS[w]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{SRC}/{w}.glb', merge_vertices=False)
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
        n = o.name.split('.')[0].removesuffix('_001')
        if n not in names: continue
        me = o.data; a = me.color_attributes[0]; nv = len(me.vertices); P = np.zeros(nv * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); F = np.zeros(len(me.polygons) * 3, np.int32); me.polygons.foreach_get('vertices', F)
        N = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3); C = np.zeros((nv if a.domain == 'POINT' else len(me.loops)) * 4, np.float32); a.data.foreach_get('color', C); C = C.reshape(-1, 4); C = C[F] if a.domain == 'POINT' else C
        x, i = pack(P[F], N, C); i = i.reshape(-1, 3); k, step = SLICE.get(n, (1, 1e9)); cx = x[:, 0][i].mean(1); s = np.clip(np.floor(cx / step + k / 2), 0, k - 1) if k > 1 else np.zeros(len(i))
        jobs = [(n if k == 1 else f'{n}_{j}', s == j) for j in range(k)]
        if k > 1:                                 # and each slice again in eight, used once it has been hit
            m = x[:, :3][i].mean(1); half = (cx / step + k / 2) % 1 >= .5; e = half * 4 + (m[:, 1] > 0) * 2 + (m[:, 2] > 0); jobs += [(f'{n}_{j}s{q}', (s == j) & (e == q)) for j in range(k) for q in range(8)]
        for m, pick in jobs:
            f = i[pick]
            if not len(f): continue
            us, iv = np.unique(f, return_inverse=True); y = x[us]; tab, L = levels(m, y[:, :3], y[:, 3:6], y[:, 6:], iv.reshape(-1, 3), errs)
            tab = np.concatenate([tab[:, [0]], tab[:, [2]], -tab[:, [1]], tab[:, [3]], tab[:, [5]], -tab[:, [4]], tab[:, 6:]], 1).astype(np.float32)          # Godot axes
            with open(f'{OUT}/{m}.lod', 'wb') as h:
                np.array([len(tab), len(L)], np.int32).tofile(h); tab.tofile(h)
                for e_, q_ in L: np.array([e_], np.float32).tofile(h); np.array([len(q_)], np.int32).tofile(h); q_.astype(np.int32).tofile(h)
print('LODS DONE', WHAT)
