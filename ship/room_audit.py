"""Looks for what flickers or hangs in the air, before anything is baked: AUDIT=1 with any room_*.py. Called by room_kit.bake; names the line of the script.
PLANE two surfaces in one place   COVER a sign or screen partly behind something   EDGE a sign or screen that reaches over the end of its wall   END a pipe that ends in the air   POKE something that only just breaks through the floor   BACK a thing of which one sees the inside: turned inside out or left open"""
import math, os, sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__))
def line():                                              # who asked for this piece: the innermost lines outside the kit
    f = sys._getframe(2); L = []
    while f:
        n = os.path.basename(f.f_code.co_filename)
        if n.endswith('.py') and n not in ('room_kit.py', 'room_audit.py') and f.f_code.co_name not in ('_b', '_c', '_p', '_l'): L.append('%s:%d' % (n[:-3].replace('room_', ''), f.f_lineno))
        f = f.f_back
    out = [q for i, q in enumerate(L) if q not in L[:i]]; return '<'.join(out[:4])
def clip(P, Q):                                          # what two convex outlines share
    s = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1])); Q = Q if s > 0 else Q[::-1]
    for a, b in zip(Q, Q[1:] + Q[:1]):
        I = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]); o = []
        for p, q in zip(P, P[1:] + P[:1]):
            i, j = I(p), I(q)
            if i >= 0: o.append(p)
            if i * j < 0: t = i / (i - j); o.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        P = o
        if len(P) < 3: return []
    return P
def area(P): return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))) / 2
def audit(R, name, eyes, MATS):
    F = R.f; W = R.who; T = BVHTree.FromPolygons(R.v, F); E = [V(e) for e in eyes]; out = []; N = []
    for f in F:
        n = V((0, 0, 0)); p0 = R.v[f[0]]
        for a, b in zip(f[1:], f[2:]): n += (R.v[a] - p0).cross(R.v[b] - p0)
        N.append((n.normalized() if n.length > 1e-12 else None, n.length / 2))
    def seen(p, n, skip=()):
        q = p + n * .004; L = sorted((e for e in E if (e - q).dot(n) > .01), key=lambda e: (e - q).length_squared)
        for e in L[:24] + L[24::max(1, len(L) // 16)]:
            d = e - q; h = T.ray_cast(q, d.normalized(), d.length)
            if h[0] is None or MATS[R.m[h[2]]] == 'void': return True
        return False
    G = {}; sg = MATS.index('sign')
    for i, (n, a) in enumerate(N):
        if n is None or a < 2e-4: continue
        d = n.dot(R.v[F[i][0]]); k = (round(n.x, 2), round(n.y, 2), round(n.z, 2)); r = round(d / .0004)
        for z in (r, r + 1): G.setdefault((k, z), []).append(i)
    done = set()
    for (k, z), L in G.items():
        if len(L) < 2: continue
        n = V(k).normalized(); u = n.orthogonal().normalized(); w = n.cross(u); P = {i: [(R.v[v].dot(u), R.v[v].dot(w)) for v in F[i]] for i in L}; X = {i: (min(p[0] for p in P[i]), max(p[0] for p in P[i]), min(p[1] for p in P[i]), max(p[1] for p in P[i])) for i in L}; L = sorted(L, key=lambda i: X[i][0]); act = []
        for i in L:
            act = [j for j in act if X[j][1] > X[i][0] + .001]
            for j in act:
                if R.obj[i] == R.obj[j] or R.p[i] != R.p[j] or X[j][3] < X[i][2] + .001 or X[i][3] < X[j][2] + .001: continue
                key = tuple(sorted((R.obj[i], R.obj[j])))
                if key in done or abs(N[i][0].dot(R.v[F[i][0]]) - N[j][0].dot(R.v[F[j][0]])) > .00035: continue
                same = R.m[i] == R.m[j] and all(abs(a - b) < .02 for a, b in zip(R.c[i], R.c[j]))
                c = clip(P[i], P[j]); a = area(c) if c else 0
                if a < (.004 if same else .0004): continue
                m = (sum(p[0] for p in c) / len(c), sum(p[1] for p in c) / len(c)); q = u * m[0] + w * m[1] + n * N[i][0].dot(R.v[F[i][0]])
                if not seen(q, n): continue
                done.add(key); out.append(('same' if same else 'PLANE', a, q, '%s/%s' % (MATS[R.m[i]], MATS[R.m[j]]), W[i] + '  |  ' + W[j]))
            act.append(i)
    def card(c, r, u, n, own, what, who):                # r, u: half sides
        hid = far = 0; tot = 0; by = ''
        for a in (-.94, -.5, 0, .5, .94):
            for b in (-.9, 0, .9):
                p = c + r * a + u * b; tot += 1; h = T.ray_cast(p + n * .0015, n, .16)
                while h[0] is not None and R.obj[h[2]] == own: h = T.ray_cast(h[0] + n * .0005, n, .1)
                if h[0] is not None: hid += 1; by = W[h[2]]
                o = p + n * .001; h = T.ray_cast(o, -n, .06)
                while h[0] is not None and R.obj[h[2]] == own and what[0:2] == 'si': o = h[0] - n * .0005; h = T.ray_cast(o, -n, .06)
                far += h[0] is None or (h[0] - p).length > .02
        if 0 < hid: out.append(('COVER', hid / tot, c, what, who + '  behind  ' + by))
        if 0 < far: out.append(('EDGE', far / tot, c, what, who))
    for i, f in enumerate(F):
        if R.m[i] == sg and len(f) == 4 and N[i][1] > 4e-4 and not R.p[i]: a, b, c, d = (R.v[k] for k in f); card((a + c) / 2, (b - a) / 2, (d - a) / 2, N[i][0], R.obj[i], 'sign %dx%d cm' % ((b - a).length * 100, (d - a).length * 100), W[i])
    for s, who, o in zip(R.A['screens'], R.sw, R.so): n, u = V(s['n']), V(s['u']); card(V(s['p']) , u.cross(n).normalized() * s['w'] / 2, u * s['h'] / 2, n, o, 'screen ' + s['k'], who)
    for p, d, r, L, o, who, pc in R.ends:
        if r < .012 or L < max(.35, r * 5) or pc: continue
        ok = False; u = d.orthogonal().normalized(); w = d.cross(u)
        for q in [p] + [p + (u * math.cos(t) + w * math.sin(t)) * r * .9 for t in (0, 1.57, 3.14, 4.71)]:
            for x in (d, -d):
                b = q - x * .001; h = T.ray_cast(b, x, .05)
                while h[0] is not None and R.obj[h[2]] == o: b = h[0] + x * .0005; h = T.ray_cast(b, x, .05)
                ok = ok or (h[0] is not None)
        if not ok:                                       # another pipe or a clamp that takes hold from the side
            for h in T.find_nearest_range(p, r + .02): ok = ok or R.obj[h[2]] != o
        if not ok and seen(p + d * .002, d): out.append(('END', r, p, 'pipe %.0f cm long' % (L * 100), who))
    B = {}
    for i, f in enumerate(F):
        q = B.setdefault(R.obj[i], [9e9, -9e9, V((0, 0, 0)), 0, W[i], R.m[i]])
        for k in f: y = R.v[k].y; q[0] = min(q[0], y); q[1] = max(q[1], y); q[2] += R.v[k]; q[3] += 1
    for q in B.values():
        c = q[2] / q[3]
        for fl in R.A['floors']:
            if fl[0] < c.x < fl[1] and fl[2] < c.z < fl[3] and fl[4] == fl[5] and .003 < q[1] - fl[4] < .05 and q[0] - fl[4] < -.03 and q[1] - q[0] > .05: out.append(('POKE', q[1] - fl[4], c, MATS[q[5]], q[4])); break
    from room_settle import behind; hit = behind(R, eyes, T, N, MATS)
    for o, (f, b, p, i) in hit.items():
        if b > 2 and b > .8 * (f + b): out.append(('BACK', b / (f + b), p, MATS[R.m[i]] + ' %d rays' % (f + b), W[i]))
    seen_ = {}
    for k, a, p, what, who in sorted(out, key=lambda q: (q[0], -q[1])): seen_.setdefault((k, what, who), []).append((a, p))
    for (k, what, who), L in seen_.items(): print('AUDIT %s %s x%d %.4f at (%.2f %.2f %.2f) %s :: %s' % (name, k, len(L), L[0][0], *L[0][1], what, who))
    print('AUDITED', name, len(out))
