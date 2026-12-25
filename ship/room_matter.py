"""After a room has been baked: every thing gets the matter it is made of, traces of use are laid on its surfaces, and the wide rooms are cut into tiles, so that only what is in view is drawn.
python room_matter.py [NAMES...]   (works on game/godot/models/interior_*.glb; a file already done is left alone; its light map stays as it is)
The light of the traces comes from the surface below them: they are cut from its own triangles."""
import json, struct, sys, os, glob, zlib, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
H = os.path.dirname(os.path.abspath(__file__)); G = os.environ.get('MODELS') or os.path.join(H, '../game/godot/models'); from room_notes import NOTES, PLAIN
CT = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4); ATTR = ('POSITION', 'NORMAL', 'TEXCOORD_0', 'TEXCOORD_1', 'COLOR_0')
LOOPS = {'wc', 'wc1', 'wc2', 'wc5', 'wc_men', 'wc_women', 'laundry'}                             # here cloth is towels
CLEAN = {'medbay', 'surgery', 'lab', 'memorial', 'blackbox', 'servers', 'navcomp', 'dome', 'briefing', 'captain', 'ready', 'officers', 'warpfield', 'decoys', 'astronomy'}
NEAT = {'captain', 'ready', 'memorial', 'briefing', 'blackbox', 'surgery', 'medbay'}                    # nobody writes on these walls, and spills are wiped up
OILY = {'workshop', 'hangar', 'torpedoes', 'missiles', 'shell_lift', 'turret', 'radiator', 'pumps', 'flywheel', 'aux_reactor', 'engine_ctl', 'waste', 'magazine', 'cargo', 'stores', 'wc2'}
def read(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; return np.frombuffer(B, CT[a['componentType']], a['count'] * NC[a['type']], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], -1)
    N = []
    for n in j['nodes']:
        S = []
        for q in j['meshes'][n['mesh']]['primitives'] if 'mesh' in n else []:
            A = [acc(q['attributes'][k]) if k in q['attributes'] else None for k in ATTR]; c = len(A[0])
            for k, d in ((2, 2), (3, 2)): A[k] = np.zeros((c, d), np.float32) if A[k] is None else A[k]
            A[4] = np.full((c, 4), 65535, np.uint16) if A[4] is None else A[4]; S.append([j['materials'][q['material']]['name'], A, acc(q['indices']).astype(np.int64).reshape(-1, 3)])
        N.append([n, S])
    return j, N
def write(p, j, N):
    mats = []; out = []; views = []; accs = []; at = 0; meshes = []; nodes = []
    def put(a, t, kind, target, box=False):
        nonlocal at; b = a.tobytes(); b += b'\0' * (-len(b) % 4); views.append(dict(buffer=0, byteLength=a.nbytes, byteOffset=at, target=target)); q = dict(bufferView=len(views) - 1, componentType=t, count=len(a), type=kind); at += len(b); out.append(b)
        if t == 5123 and kind == 'VEC4': q['normalized'] = True
        if box: q['min'], q['max'] = [float(v) for v in a.min(0)], [float(v) for v in a.max(0)]
        accs.append(q); return len(accs) - 1
    for n, S in N:
        n = {k: v for k, v in n.items() if k != 'mesh'}; P = []
        for m, A, I in S:
            if not len(I): continue
            if m not in mats: mats.append(m)
            u, I = np.unique(I.ravel(), return_inverse=True); A = [a[u] for a in A]; I = I.astype(np.uint16 if len(u) < 65535 else np.uint32)
            P.append(dict(attributes={k: put(a.astype(np.uint16) if k == 'COLOR_0' else a.astype(np.float32), 5123 if k == 'COLOR_0' else 5126, 'VEC%d' % a.shape[1], 34962, k == 'POSITION') for k, a in zip(ATTR, A)}, indices=put(I.reshape(-1, 1), 5123 if I.dtype == np.uint16 else 5125, 'SCALAR', 34963), material=mats.index(m)))
        if P: meshes.append(dict(name=n['name'], primitives=P)); n['mesh'] = len(meshes) - 1
        nodes.append(n)
    B = b''.join(out); J = dict(asset=dict(version='2.0', generator='room_matter'), scene=0, scenes=[dict(name='Scene', nodes=j['scenes'][0]['nodes'][:0] + ROOTS(nodes))], nodes=nodes, materials=[dict(name=m, doubleSided=True, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.5)) for m in mats], meshes=meshes, accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(B))])
    s = json.dumps(J, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4); t = p + '.tmp'; open(t, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(s) + len(B)) + struct.pack('<II', len(s), 0x4E4F534A) + s + struct.pack('<II', len(B), 0x004E4942) + B); os.replace(t, p)
def ROOTS(nodes): kids = {k for n in nodes for k in n.get('children', [])}; return [i for i in range(len(nodes)) if i not in kids]

# ------------------------------------------------------------------ what a thing is made of
def matter(s, m, A, I):                              # -> matter of every triangle
    out = np.full(len(I), m, object)
    if m not in ('paint', 'plastic', 'cloth'): return out
    c = A[4][I[:, 0], :3].astype(float) / 65535; R, Gr, Bl = c.T + 1e-6; a, b = R / Gr, Gr / Bl; brown = (a > 1.38) & (a < 2.55) & (b > 1.42) & (b < 2.9)
    hide = (a >= 2.2) & (a < 4.6) & (b > 1.3) & (b < 3.6) & (R < .36) & (R > .06)
    if m in ('paint', 'plastic'): out[brown & (R < .70) & (R > .045)] = 'wood'
    if m == 'plastic' and s in ('captain', 'lounge', 'ready', 'officers', 'dome', 'reactor_ctl', 'astronomy', 'briefing', 'archive', 'memorial'): out[hide] = 'leather'
    if m == 'cloth':
        out[:] = 'cloth' if s in LOOPS else 'weave'; card = (a > 1.33) & (a < 1.68) & (b > 1.5) & (b < 2.2) & (R > .30) & (R < .62); out[card] = 'card'; out[(brown & ~card & (R < .42)) | hide] = 'leather' if s != 'greenhouse' else 'weave'
        P = A[0][I]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ar = np.linalg.norm(n, axis=1) + 1e-12; low = (P[..., 1].max(1) < .04) & (np.abs(n[:, 1]) / ar > .9); 
        if ar[low].sum() / 2 > 1.5: out[low] = 'carpet'
    return out
def grain(A, I):                                     # the grain runs along the longer side of every board: turn the picture where it does not
    n = len(A[0]); e = np.concatenate([I[:, :2], I[:, 1:]]); _, L = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False); u = A[2].copy(); k = L.max() + 1
    lo = np.full((k, 2), 1e9); hi = -lo; np.minimum.at(lo, L, u); np.maximum.at(hi, L, u); d = hi - lo; t = (d[:, 1] > d[:, 0] * 1.05)[L]; w = u.copy(); w[t, 0], w[t, 1] = u[t, 1], -u[t, 0]
    own = np.random.default_rng(5).random((k, 2)).astype(np.float32)[L]; A[2] = (w + own * 1.2).astype(np.float32); return A          # every board from another place of the log

def edges(S):                                        # the narrow faces along the edges of boards and boxes: alpha of COLOR 0, where paint is worn first
    T = np.concatenate([A[0][I] for _, A, I in S]).astype(np.float64); d = np.linalg.norm(T - np.roll(T, -1, 1), axis=2); ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); l = d.max(1); alt = ar / (l + 1e-9); thin = (alt < .013) & (l > .06) & (alt > .0008); wide = alt > .028
    q = np.round(T * 5000).astype(np.int64); key = q[..., 0] * 73856093 ^ q[..., 1] * 19349663 ^ q[..., 2] * 83492791; a, b = key, np.roll(key, -1, 1); e = np.minimum(a, b) * 31 + np.maximum(a, b); W = np.unique(e[wide]); hit = thin & (np.isin(e, W) & (d > .8 * l[:, None])).any(1); o = 0; n = 0
    for s in S:
        c = len(s[2]); h = hit[o:o + c]; o += c
        if s[0] not in ('paint', 'plastic') or not h.any(): continue
        u, J = np.unique(s[2][h].ravel(), return_inverse=True); k = len(s[1][0]); s[1] = [np.concatenate([a, a[u]]) for a in s[1]]; s[1][4] = s[1][4].copy(); s[1][4][k:, 3] = 0; s[2] = s[2].copy(); s[2][h] = J.reshape(-1, 3) + k; n += int(h.sum())
    return n
# ------------------------------------------------------------------ traces of use
class Hull:
    def __init__(s, S):
        P, I = [], []; s.src = []; o = 0
        for m, A, T in S: P.append(A[0]); I.append(T + o); s.src += [(m, A, o)]; o += len(A[0])
        s.P = np.concatenate(P); s.I = np.concatenate(I); s.m = np.concatenate([np.full(len(T), k) for k, (_, _, T) in enumerate(S)]); s.T = s.P[s.I].astype(np.float32); s.e1, s.e2 = s.T[:, 1] - s.T[:, 0], s.T[:, 2] - s.T[:, 0]; n = np.cross(s.e1, s.e2); s.ar = np.linalg.norm(n, axis=1) / 2; s.n = n / (2 * s.ar[:, None] + 1e-12)
        s.names = [m for m, _, _ in S]; s.A = [np.concatenate([A[k] for _, A, _ in S]) for k in range(5)]; nn = s.A[1][s.I[:, 0]]; s.n *= np.sign((s.n * nn).sum(1) + 1e-9)[:, None]; s.lo, s.hi = s.T.min(1), s.T.max(1)
    def top(s, c, n):                                # the upper edge of the panel at c
        k = ((s.lo[:, (0, 2)] - .001 <= c[[0, 2]]).all(1)) & (s.hi[:, (0, 2)] + .001 >= c[[0, 2]]).all(1) & (s.lo[:, 1] <= c[1]) & (s.hi[:, 1] >= c[1]) & (s.n @ n > .985); return s.hi[k, 1].max() if k.any() else c[1]
    def free(s, o, d, l, near=.004):                            # nothing within l of any of the points o along d
        a = np.minimum(o.min(0), (o + d * l).min(0)) - .01; b = np.maximum(o.max(0), (o + d * l).max(0)) + .01; k = np.where(((s.hi >= a) & (s.lo <= b)).all(1))[0]
        if not len(k): return True
        e1, e2, v0 = s.e1[k], s.e2[k], s.T[k, 0]; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-9; inv = 1 / np.where(ok, det, 1)
        for p in o:
            t = p - v0; u = (t * h).sum(1) * inv; q = np.cross(t, e1); v = (d * q).sum(1) * inv; w = (e2 * q).sum(1) * inv
            if (ok & (u >= -1e-4) & (v >= -1e-4) & (u + v <= 1.0001) & (w > near) & (w < l)).any(): return False
        return True
    def lay(s, c, n, up, w, h, uv, full=.93, lift=.0022, tint=(1, 1, 1)):  # a picture w by h on the surface at c -> vertices with the light of what lies below, or None
        r = np.cross(up, n); r /= np.linalg.norm(r); up = np.cross(n, r); R = np.abs(r) * w / 2 + np.abs(up) * h / 2 + np.abs(n) * .012; k = np.where(((s.hi >= c - R) & (s.lo <= c + R)).all(1) & (s.n @ n > .985))[0]; V = []; area = 0.
        if any(s.names[q] in ('sign', 'lamp', 'glow', 'red', 'mirror', 'water', 'void') for q in set(s.m[k])): return None
        if len(k) > 160: return None
        for t in k:
            i = s.I[t]; p = s.T[t] - c; Q = np.column_stack([p @ r / w + .5, .5 - p @ up / h, p @ n]); W = np.eye(3)
            if abs(Q[:, 2]).max() > .012: continue
            Q = [(Q[a, :2], W[a]) for a in range(3)]
            for ax, sg, lim in ((0, 1, 0), (0, -1, -1), (1, 1, 0), (1, -1, -1)):
                o = []; 
                for a in range(len(Q)):
                    (x, wx), (y, wy) = Q[a], Q[(a + 1) % len(Q)]; dx, dy = x[ax] * sg - lim, y[ax] * sg - lim
                    if dx >= 0: o.append((x, wx))
                    if (dx >= 0) != (dy >= 0): f = dx / (dx - dy); o.append((x + (y - x) * f, wx + (wy - wx) * f))
                Q = o
                if len(Q) < 3: break
            if len(Q) < 3: continue
            q = np.array([a for a, _ in Q]); W = np.array([b for _, b in Q]); x, y = q.T; area += abs((x * np.roll(y, -1) - y * np.roll(x, -1)).sum()) / 2
            pos = W @ s.P[i] + n * lift; l2 = W @ s.A[3][i]; V.append((pos, q, l2))
        if area < full: return None
        P = np.concatenate([v[0] for v in V]); q = np.concatenate([v[1] for v in V]); L = np.concatenate([v[2] for v in V]); I = []; o = 0
        for v in V: I += [(o, o + a, o + a + 1) for a in range(1, len(v[0]) - 1)]; o += len(v[0])
        u0, v0, u1, v1 = uv; U = np.column_stack([u0 + (u1 - u0) * q[:, 0], v0 + (v1 - v0) * q[:, 1]]); return P, np.tile(n, (len(P), 1)), U, L, np.tile((np.array((*tint, 1.)) * 65535).clip(0, 65535), (len(P), 1)), np.array(I)
def traces(s, S, floor=0., cell=None, stand=()):
    """marks and notes for one room (or one stretch of passage) -> two more surfaces"""
    Hq = Hull(S); r = np.random.default_rng(zlib.crc32((s + str(cell)).encode())); OUT = {'mark': [], 'note': []}; used = []
    wallish = np.isin(Hq.m, [k for k, m in enumerate(Hq.names) if m in ('paint', 'walltile', 'steel', 'plastic', 'wood')]); big = Hq.ar > .02; W = np.where((np.abs(Hq.n[:, 1]) < .05) & wallish & big)[0]
    F = np.where((Hq.n[:, 1] > .98) & (Hq.hi[:, 1] < floor + .03) & (Hq.lo[:, 1] > floor - .05) & big)[0]; C = np.where((Hq.n[:, 1] < -.98) & (Hq.lo[:, 1] > floor + 2.2) & big)[0]; TB = np.where((Hq.n[:, 1] > .98) & (Hq.lo[:, 1] > floor + .6) & (Hq.hi[:, 1] < floor + 1.15) & (Hq.ar > .01))[0]
    k = .15 if s in NEAT else .45 if s in CLEAN else 1.; fa = Hq.ar[F].sum(); wa = Hq.ar[W].sum(); mk = lambda row: (lambda i: (i / 8 + .002, row / 8 + .002, (i + 1) / 8 - .002, (row + 1) / 8 - .002))(int(r.integers(8)))
    if len(F) and s.startswith('deck'): fa = min(fa, 40)
    def spots(K, n, y=None, tries=14):
        if not len(K): return
        p = Hq.ar[K] / Hq.ar[K].sum()
        for _ in range(int(n * tries)):
            t = r.choice(K, p=p); a, b = r.random(2); a, b = (1 - a, 1 - b) if a + b > 1 else (a, b); c = Hq.T[t, 0] + Hq.e1[t] * a + Hq.e2[t] * b
            if len(stand): q = c + Hq.n[t] * .4; ok = ((stand[:, 0] < q[0]) & (stand[:, 1] > q[0]) & (stand[:, 2] < q[2]) & (stand[:, 3] > q[2])).any()
            if len(stand) and not ok: continue          # the back of a wall
            if y and not y[0] <= c[1] - floor <= y[1]:
                if np.abs(Hq.n[t, 1]) > .5: continue
                c = c.copy(); c[1] = floor + r.uniform(*y)          # the wall may reach there; if it does not, nothing is laid
            yield c, Hq.n[t].astype(float)
    def try_(kind, K, n, size, row=None, y=None, clear=.6, aspect=1., spin=None, full=.93, uv=None, apart=.0, tint=(1, 1, 1), tries=14):
        got = 0; n = int(n + r.random())
        for c, nn in spots(K, n, y, tries) if n > 0 else ():
            w = r.uniform(*size); h = w * aspect; flat_ = abs(nn[1]) > .5; a = r.uniform(0, 6.28) if spin is None else spin + r.normal(0, .05); up = np.array((np.cos(a), 0., np.sin(a))) if flat_ else np.array((0., 1., 0.)); rr = np.cross(up, nn)
            if any(np.linalg.norm(c - q) < (w + d) * .5 * (1. if kind == 'note' or z == 'note' else .55) for q, d, z in used): continue
            if row == 0: c = c.copy(); c[1] = Hq.top(c, nn) - h / 2 - .004          # water comes out of the joint above
            if row == 0 and not 1.2 < c[1] - floor < 3.4: continue
            o = np.array([c + rr * w * x + up * h * z for x in (-.42, 0, .42) for z in (-.42, 0, .42)]) + nn * .006
            if not Hq.free(o, nn, clear): continue
            if kind == 'note' and not Hq.free(np.array([c + rr * w * x + up * h * z for x in np.linspace(-.5, .5, 17) for z in np.linspace(-.5, .5, 13)]) + nn * .0021, nn, .06, 1e-5): continue          # nor over slots, slats and screw heads
            q = Hq.lay(c, nn, up, w, h, uv or mk(row), full, .0030 if kind == 'note' else .0022, tint)
            if q is None: continue
            OUT[kind].append(q); used.append((c, w, kind)); got += 1
            if got >= n: break
        return got
    deck = s.startswith('deck'); slot = None if deck else list(NOTES).index(s) * 4 if s in NOTES else None
    if slot is not None:                             # four things to read; the scrawl last, for it needs a bare wall
        for i, (size, y) in enumerate((((.30, .36), (1.30, 1.72)), ((.55, .80), (1.20, 2.0)), ((.26, .32), (1.25, 1.75)), ((.34, .42), (1.25, 1.65)))):
            if i == 1 and s in NEAT: continue
            x, y0 = (slot + i) % 8, (slot + i) // 8; uv = (x / 8 + .0005, y0 / 32 + .0005, (x + 1) / 8 - .0005, (y0 + 1) / 32 - .0005); near = W[np.linalg.norm(Hq.T[W, 0][:, (0, 2)] - np.array((0, 3.)), axis=1) < (9 if i != 1 else 30)]
            if not try_('note', near if len(near) else W, 1, size, y=y, clear=.75, full=.995, aspect=.5, uv=uv, tries=160): try_('note', W, 1, size, y=y, clear=.45, full=.995, aspect=.5, uv=uv, tries=160)
    try_('mark', F, min(26, fa / 9) * k, (.45, 1.1), 2, clear=1.3, full=.80); try_('mark', F, min(14, fa / 16) * k, (.40, .52), 5, clear=1.5, full=.80, spin=None)
    if s in OILY: try_('mark', F, min(16, fa / 14), (.3, 1.3), 4, clear=.9, full=.75)
    elif s not in NEAT: try_('mark', F, min(6, fa / 40) * k, (.25, .6), 1 if s in ('mess', 'galley', 'lounge', 'crew1', 'crew2', 'pantry') else 4, clear=1.2, full=.8, tint=(1, 1, 1))
    try_('mark', TB, 9 * k if not deck else 1, (.14, .26), 1, clear=.25)
    try_('mark', W, min(14, wa / 14) * k, (.5, 1.1), 3, (.25, 1.05), clear=.30, aspect=.8, full=.85); try_('mark', W, min(14, wa / 14) * (.6 + .4 * k), (.45, .8), 6, (.95, 1.5), clear=.5, full=.85)
    try_('mark', W, min(16, wa / 13) * k, (.5, 1.2), 0, (1.7, 2.5), clear=.25, aspect=.9, full=.85); try_('mark', C, min(7, fa / 30) * k, (.5, 1.3), 7, clear=.4, full=.8)
    R = []
    for kind, L in OUT.items():
        if not L: continue
        o = 0; I = []
        for q in L: I.append(q[5] + o); o += len(q[0])
        R.append([kind, [np.concatenate([q[a] for q in L]).astype(np.uint16 if a == 4 else np.float32) for a in range(5)], np.concatenate(I)])
    return R, {k: len(v) for k, v in OUT.items()}
def cut(name, S, step=8.):                           # tiles about 6 m wide: [name, surfaces]
    P = np.concatenate([A[0][:, (0, 2)] for _, A, _ in S]); lo, hi = P.min(0), P.max(0); n = np.maximum(1, np.round((hi - lo) / step)).astype(int)
    if n.prod() < 2: return [[name, S]]
    T = {}
    for m, A, I in S:
        c = A[0][I][:, :, (0, 2)].mean(1); g = np.clip(((c - lo) / (hi - lo + 1e-6) * n).astype(int), 0, n - 1); k = g[:, 0] * 100 + g[:, 1]
        for q in np.unique(k): T.setdefault(int(q), []).append([m, A, I[k == q]])
    return [['Tile%d' % i, T[q]] for i, q in enumerate(sorted(T))]
def one(p):
    s = os.path.basename(p)[9:-4]; j, N = read(p); f = p[:-4] + '.json'; stand = np.array([q[:4] for q in json.load(open(f, encoding='utf8')).get('floors', [])] if os.path.exists(f) and not s.startswith('deck') else [], float)
    if j['asset'].get('generator') == 'room_matter': return s + ' is done already'
    out = []; was = 0; said = {}; made = {}; worn = 0
    for n, S in N:
        new = {}
        for m, A, I in S:
            was += len(I); q = matter(s, m, A, I); ar = np.linalg.norm(np.cross(A[0][I[:, 1]] - A[0][I[:, 0]], A[0][I[:, 2]] - A[0][I[:, 0]]), axis=1) / 2
            for x in dict.fromkeys(q):
                J = I[q == x]; B = list(A); made[x] = made.get(x, 0) + ar[q == x].sum() * (x != m)
                if x == 'wood': u, J2 = np.unique(J.ravel(), return_inverse=True); B = [a[u] for a in A]; J = J2.reshape(-1, 3); B = grain(B, J)
                new.setdefault(x, []).append([x, B, J])
        S = []
        for x, L in new.items():                     # one surface for every matter
            o = 0; I = []
            for _, A, J in L: I.append(J + o); o += len(A[0])
            S.append([x, [np.concatenate([A[a] for _, A, _ in L]) for a in range(5)], np.concatenate(I)])
        if S: worn += edges(S)
        main = n['name'].split('.')[0] == s; way = s.startswith('deck') and n['name'].startswith('c_')
        if S and (main or way):
            y = 0. if main else float(np.quantile(np.concatenate([A[0][:, 1] for _, A, _ in S]), .02)); X, c = traces(s, S, 0. if main or abs(y) < .3 else y, n['name'] if way else None, stand); S += X
            for a in c: said[a] = said.get(a, 0) + c[a]
        if main and S:
            for i, (nm, Q) in enumerate(cut(n['name'], S)): out.append([dict(n, name=nm), Q])
        else: out.append([n, S])
    write(p, j, out); return '%-12s %3d pieces, %s, %d edges, %s' % (s, len(out), said, worn, ' '.join('%s %.0f m2' % q for q in made.items() if q[1] > .5))
if __name__ == '__main__':
    L = [os.path.join(G, 'interior_%s.glb' % n) for n in sys.argv[1:]] or [p for p in sorted(glob.glob(os.path.join(G, 'interior_*.glb'))) if os.path.basename(p)[9:-4] in {r['slug'] for r in json.load(open(os.path.join(H, 'deck_plan.json'), encoding='utf8'))['rooms']} | {'deck%d' % i for i in range(5)}]
    with ProcessPoolExecutor(int(os.environ.get('JOBS', 5))) as ex: [print(q, flush=True) for q in ex.map(one, L)]
