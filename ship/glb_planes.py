"""Finds surfaces that lie in one place in a finished room: pairs of triangles in the same plane (closer than GAP), facing the same way, that cover each other.   python glb_planes.py [--fix] [rooms...]   -> room, how many cm2, where, which way they look, materials
--fix: one of the two comes forward by a millimetre: what lies on top by its nature (a lit screen, a sign, cloth), else the smaller piece. Nothing else changes, so the light map still fits."""
import json, struct, sys, os, glob, collections
import numpy as np
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../game/godot/models'); GAP = .0006
def load(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5122: np.int16, 5120: np.int8}[a['componentType']]
        return np.frombuffer(B, t, c * a['count'], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
    T = []; W = []
    for nd in j['nodes']:
        if 'mesh' not in nd or any(k in nd for k in ('rotation', 'matrix', 'scale')): continue
        for k, q in enumerate(j['meshes'][nd['mesh']]['primitives']):
            v = acc(q['attributes']['POSITION']) + np.array(nd.get('translation', (0, 0, 0)), np.float32); f = acc(q['indices']).reshape(-1, 3); T.append(v[f]); W += [nd.get('name', '') + ':' + str(j['materials'][q['material']].get('name') if 'material' in q else k)] * len(f)
    return np.concatenate(T).astype(np.float64), np.array(W)
def area(P): return .5 * sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) if len(P) > 2 else 0.
def clip(P, Q):          # the common part of two triangles
    if area(Q) < 0: Q = Q[::-1]
    for i in range(3):
        a, b = Q[i], Q[(i + 1) % 3]; s = [(b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) for p in P]; O = []
        for k in range(len(P)):
            m = (k + 1) % len(P)
            if s[k] >= 0: O.append(P[k])
            if s[k] * s[m] < 0: t = s[k] / (s[k] - s[m]); O.append((P[k][0] + (P[m][0] - P[k][0]) * t, P[k][1] + (P[m][1] - P[k][1]) * t))
        P = O
        if len(P) < 3: return 0.
    return abs(area(P))
RANK = dict(glow=5, sign=4, weave=3, water=3, leather=2, card=2, void=-1); rank = lambda w: RANK.get(w.split(':')[1], 0)
def pairs(T, W, n, d):          # every two triangles in one place: a, b, cm2
    key = collections.defaultdict(list); nq = np.round(n * 200).astype(int); dq = np.floor(d / .002).astype(int); seen = set()
    for i in range(len(T)): key[(*nq[i], dq[i])].append(i)
    for k, A in key.items():
        A = A + key.get((k[0], k[1], k[2], k[3] + 1), [])
        if len(A) < 2: continue
        A = np.array(A); ax = int(np.argmax(np.abs(n[A[0]]))); o = [q for q in range(3) if q != ax]; P = T[A][:, :, o]; lo, hi = P.min(1), P.max(1); s = np.argsort(lo[:, 0]); A, P, lo, hi = A[s], P[s], lo[s], hi[s]
        for i in range(len(A)):
            e = np.searchsorted(lo[:, 0], hi[i, 0] - 1e-4); c = np.arange(i + 1, e); c = c[(lo[c, 1] < hi[i, 1] - 1e-4) & (hi[c, 1] > lo[i, 1] + 1e-4) & (np.abs(d[A[c]] - d[A[i]]) < GAP)]
            for m in c:
                a, b = int(min(A[i], A[m])), int(max(A[i], A[m]))
                if (a, b) in seen or n[a] @ n[b] < .9999: continue
                seen.add((a, b)); r = clip([tuple(x) for x in P[i]], [tuple(x) for x in P[m]]) * 1e4
                if r > .05: yield a, b, r
def ready(T, W): n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1); ok = np.where((L > 2e-5) & np.array([not w.endswith((':mark', ':note')) for w in W]))[0]; n = n[ok] / L[ok][:, None]; return ok, T[ok], W[ok], n, (n * T[ok][:, 0]).sum(1), L[ok]          # dirt and writing are painted over what is below, they do not fight
def scan(p, least=2.):
    T, W = load(p); ok, T, W, n, d, _ = ready(T, W); found = collections.defaultdict(float); at = {}
    for a, b, r in pairs(T, W, n, d): q = (tuple(np.round(T[a].mean(0) / .5).astype(int)), tuple(np.round(n[a], 1)), *sorted((W[a], W[b]))); found[q] += r; at[q] = T[a].mean(0)
    return sorted(((v, k, at[k]) for k, v in found.items() if v > least), key=lambda x: -x[0])
def fix(p):
    raw = bytearray(open(p, 'rb').read()); J = struct.unpack('<I', raw[12:16])[0]; j = json.loads(raw[20:20 + J]); base = 28 + J; moved = 0
    def where(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; return base + v.get('byteOffset', 0) + a.get('byteOffset', 0), a
    for turn in range(5):
        T, W = load(p); ref = []          # for every triangle: where its three points lie in the file
        for nd in j['nodes']:
            if 'mesh' not in nd or any(k in nd for k in ('rotation', 'matrix', 'scale')): continue
            for q in j['meshes'][nd['mesh']]['primitives']:
                o, a = where(q['attributes']['POSITION']); oi, ai = where(q['indices']); t = {5125: np.uint32, 5123: np.uint16}[ai['componentType']]; ref.append(np.frombuffer(bytes(raw[oi:oi + ai['count'] * np.dtype(t).itemsize]), t).astype(np.int64) * 12 + o)
        ref = np.concatenate(ref).reshape(-1, 3); ok, T, W, n, d, L = ready(T, W); ref = ref[ok]
        par = {}          # pieces: triangles of one plane that share points
        def root(x):
            while par.setdefault(x, x) != x: par[x] = par[par[x]]; x = par[x]
            return x
        for i in range(len(ref)): a = root(int(ref[i][0])); par[root(int(ref[i][1]))] = a; par[root(int(ref[i][2]))] = root(a)
        size = collections.defaultdict(float)
        for i in range(len(ref)): size[root(int(ref[i][0]))] += L[i]
        go = {}
        for a, b, r in pairs(T, W, n, d):
            if r < .3: continue
            ka, kb = (rank(W[a]), -size[root(int(ref[a][0]))], a), (rank(W[b]), -size[root(int(ref[b][0]))], b); x = a if ka > kb else b
            for v in ref[x]: go.setdefault(int(v), n[x])
        if not go: break
        for v, m in go.items(): raw[v:v + 12] = struct.pack('<3f', *(np.array(struct.unpack('<3f', raw[v:v + 12])) + m * .0011))
        moved += len(go); open(p, 'wb').write(raw)
    return moved
if __name__ == '__main__':
    F = '--fix' in sys.argv; sys.argv = [a for a in sys.argv if a != '--fix']
    for r in sys.argv[1:] or sorted(os.path.basename(f)[9:-4] for f in glob.glob(M + '/interior_*.glb')):
        if F: print('%-14s points moved %d' % (r, fix(M + '/interior_%s.glb' % r)), end='   ')
        L = scan(M + '/interior_%s.glb' % r); print('%-14s %3d places %7.0f cm2' % (r, len(L), sum(x[0] for x in L)))
        for v, k, a in L[:8 if len(sys.argv) < 2 else 40]: print('    %7.0f cm2 at %6.2f %5.2f %6.2f  facing %s  %s | %s' % (v, *a, tuple(float(x) for x in k[1]), k[2], k[3]))
