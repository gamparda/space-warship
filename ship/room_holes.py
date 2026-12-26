"""Where does one look into things or out of the room? Faces that nobody was thought to see are thrown away before baking (room_kit._light); this stands on every spot one can walk to and looks round.
blender -b --factory-startup --python room_holes.py -- NAMES...      prints the share of looks that meet the back of something, and where"""
import sys, os, json, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, struct
from mathutils.bvhtree import BVHTree
from room_spots import spots
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../game/godot/models'); THIN = ('cloth', 'mark', 'note', 'sign', 'water', 'leaf', 'plant', 'paper', 'glass')
def load(n):
    raw = open(f'{M}/interior_{n}.glb', 'rb').read(); J = struct.unpack('<I', raw[12:16])[0]; j = json.loads(raw[20:20 + J]); base = 28 + J; V = []; F = []; W = []; k = 0
    def acc(i):
        a = j['accessors'][i]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a['componentType']]; c = {'SCALAR': 1, 'VEC3': 3}[a['type']]; return np.frombuffer(raw, t, a['count'] * c, base + j['bufferViews'][a['bufferView']].get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
    for nd in j['nodes']:
        if 'mesh' not in nd: continue
        for q in j['meshes'][nd['mesh']]['primitives']:
            v = acc(q['attributes']['POSITION']) + np.array(nd.get('translation', (0, 0, 0)), np.float32); f = acc(q['indices']).reshape(-1, 3).astype(int); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2])]; V.append(v); F.append(f + k); W += [(nd['name'], j['materials'][q['material']]['name'])] * len(f); k += len(v)
    return np.concatenate(V), np.concatenate(F), W
N = 400; D = [(math.cos(i * 2.399963) * math.sqrt(1 - u * u), u, math.sin(i * 2.399963) * math.sqrt(1 - u * u)) for i in range(N) for u in (1 - 2 * (i + .5) / N,)]
for n in sys.argv[sys.argv.index('--') + 1:]:
    V, F, W = load(n); bvh = BVHTree.FromPolygons(V.tolist(), F.tolist(), all_triangles=True); T = V[F]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); bad = collections.defaultdict(lambda: [0, None, None]); tot = 0; S = [p for p in spots(n, json.load(open(f'{M}/interior_{n}.json', encoding='utf8'))) if p[2] > .1]; void = 0; out = collections.Counter(); K = [tuple(sorted(tuple(q) for q in t)) for t in np.round(T, 3).tolist()]; twin = collections.Counter(K)          # a sheet with a face on either side is no hole, whichever of the two the ray names
    for p in S:
        for h in (1.62,):
            o = (p[0], p[1] + h, p[2])
            for d in D:
                r = bvh.ray_cast(o, d, 60.); tot += 1
                if r[0] is None: void += 1; out[(round(p[0] + d[0] * 6), round(1.6 + d[1] * 6), round(p[2] + d[2] * 6))] += 1; continue
                i = r[2]
                if nn[i][0] * d[0] + nn[i][1] * d[1] + nn[i][2] * d[2] > 0 and W[i][1] not in THIN and r[3] > .25 and twin[K[i]] < 2:
                    k = (round(r[0][0]), round(r[0][2])); b = bad[k]; b[0] += 1
                    if b[1] is None or r[3] < b[2]: b[1] = (*[round(v, 2) for v in o], *[round(v, 2) for v in r[0]], W[i][1]); b[2] = r[3]
    s = sum(b[0] for b in bad.values()); print('HOLES %-12s %4d spots  back %.3f%%  void %.3f%%  %s %s' % (n, len(S), 100. * s / max(tot, 1), 100. * void / max(tot, 1), [(b[0], b[1]) for b in sorted(bad.values(), key=lambda b: -b[0])[:5]], out.most_common(3) if void > tot * .003 else ''), flush=True)
