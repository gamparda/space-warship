"""The last touch before a room is baked (room_kit.bake calls it): what is inside out is turned, pipes that stop short of a wall go on to it, two surfaces in one plane are parted, signs lie flat and whole. room_audit.py tells what is left."""
import math
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
from room_audit import clip, area
BARE = ('sign', 'lamp', 'red', 'glow', 'void', 'mirror', 'water'); GAP = .0008
def normals(R):
    N = []
    for f in R.f:
        n = V((0, 0, 0)); p0 = R.v[f[0]]
        for a, b in zip(f[1:], f[2:]): n += (R.v[a] - p0).cross(R.v[b] - p0)
        N.append((n.normalized() if n.length > 1e-12 else None, n.length / 2))
    return N
def behind(R, eyes, T, N, MATS):
    """of every thing: how often it shows its front, how often its back, where and which face -> {thing: [front, back, place, face]}"""
    F = R.f; bare = {MATS.index(q) for q in BARE}; O = {}; hit = {}
    def inside(e):                                       # a head within a cupboard sees only insides
        k = 0
        for d in ((1, .1, .2), (-1, .1, -.2), (.1, 1, .2), (.1, -1, .1), (.2, .1, 1), (-.1, .2, -1)):
            h = T.ray_cast(e, V(d).normalized(), 60); k += h[0] is not None and N[h[2]][0] is not None and N[h[2]][0].dot(V(d)) > 0
        return k > 2
    E = [e for e in map(V, eyes) if not inside(e)]
    for i in range(len(F)): O.setdefault(R.obj[i], []).append(i)
    for o, L in O.items():                               # looked at from the nearest heads, and from a few further off
        if R.m[L[0]] in bare or R.p[L[0]].startswith('_'): continue
        L = [i for i in L if N[i][0] is not None and N[i][1] > 2e-5]; H = None
        for i in L[::max(1, len(L) // 14)][:14]:
            c = sum((R.v[k] for k in F[i]), V((0, 0, 0))) / len(F[i]); H = H or sorted(E, key=lambda e: (e - c).length_squared)
            for e in H[:5] + H[5::max(1, len(H) // 5)][:4]:
                d = c - e; h = T.ray_cast(e, d.normalized(), d.length + .02)
                if h[0] is None or N[h[2]][0] is None or R.m[h[2]] in bare: continue
                b = N[h[2]][0].dot(d) > 0; q = hit.setdefault(R.obj[h[2]], [0, 0, h[0], h[2]]); q[b] += 1
                if b and q[1] == 1: q[2], q[3] = h[0], h[2]
    return {o: q for o, q in hit.items() if len(O[o]) > 1}
def turn(R, eyes, MATS):
    N = normals(R); T = BVHTree.FromPolygons(R.v, R.f); L = {o for o, (f, b, _, _) in behind(R, eyes, T, N, MATS).items() if b > 2 and b > .8 * (f + b)}
    for i, o in enumerate(R.obj):
        if o in L: R.f[i] = R.f[i][::-1]; R.u[i] = R.u[i][::-1]
    return len(L)
def leaves(R):
    """a leaf or a sheet drawn from both sides: its two faces lie in one place, so the second gets corners of its own a hair further back"""
    D = {}; n = 0
    for i, f in enumerate(R.f): D.setdefault((R.obj[i], frozenset(tuple(round(q, 5) for q in R.v[k]) for k in f)), []).append(i)
    N = normals(R)
    for L in D.values():
        for i in L[1:]:
            if N[i][0] is None or N[L[0]][0] is None or N[i][0].dot(N[L[0]][0]) > -.9: continue
            b = len(R.v); R.v.extend(V(R.v[k]) + N[i][0] * GAP for k in R.f[i]); R.f[i] = type(R.f[i])(range(b, b + len(R.f[i]))); n += 1
    return n
STOCK = ('workshop', 'gym', 'archive', 'lasers', 'sensors', 'gun_sn')          # bars, barbells and scrolls: their ends are ends
def reach(R, far=.8):
    """long pipes only: a bar or a handle may well end in the air. One that finds no wall gets a blind flange"""
    shut = []; T = BVHTree.FromPolygons(R.v, R.f); n = 0; VS = {}
    for i, f in enumerate(R.f): VS.setdefault(R.obj[i], set()).update(f)
    for p, d, r, L, o, who, pc in R.ends:
        if r < .012 or L < 2.2 or pc or o not in VS: continue
        u = d.orthogonal().normalized(); w = d.cross(u); held = False
        for q in [p] + [p + (u * math.cos(t) + w * math.sin(t)) * r * .9 for t in (0, 1.57, 3.14, 4.71)]:
            for x in (d, -d):
                b = q - x * .001; h = T.ray_cast(b, x, .05)
                while h[0] is not None and R.obj[h[2]] == o: b = h[0] + x * .0005; h = T.ray_cast(b, x, .05)
                held = held or h[0] is not None
        if held or any(R.obj[h[2]] != o for h in T.find_nearest_range(p, r + .02)): continue
        h = T.ray_cast(p + d * .004, d, far)
        while h[0] is not None and R.obj[h[2]] == o: h = T.ray_cast(h[0] + d * .001, d, far)
        if h[0] is None or abs(h[1].dot(d)) < .5:
            if r >= .024: shut.append((p, d, r, o))
            continue
        l = (h[0] - p).length + .006; M = [k for k in VS[o] if (R.v[k] - p).dot(d) > -.006 and (R.v[k] - p - d * (R.v[k] - p).dot(d)).length < r * 1.3]
        for k in M: R.v[k] = R.v[k] + d * l
        n += bool(M)
    K, W0 = R.M, R.piece; R.M = Matrix.Identity(4)
    for p, d, r, o in shut:                              # the plate that closes it, with its bolts, in the metal of the pipe
        i = R.obj.index(o); R.piece = R.p[i]; t = min(.03, r * .5); q = r * 1.45 + .006
        R.lathe(p - d * t, d, [(r * .9, 0), (q - .002, 0), (q, .002), (q, t * .92), (q, t * .95), (q, t * 1.9), (q - .002, t * 1.9 + .002), (0, t * 1.9 + .002)], 'steel', n=20, caps=(False, False)); u = d.orthogonal().normalized(); w = d.cross(u)
        for k in range(6): a = k * math.pi / 3; c = p + (u * math.cos(a) + w * math.sin(a)) * (r + q) / 2; R.lathe(c + d * (t * .9 + .002), d, [(r * .13 + .002, 0), (r * .13 + .002, r * .12 + .002)], 'steel', n=6, caps=(False, True))
    R.M, R.piece = K, W0
    return n, len(shut)
def part(R, MATS):
    """of two faces in one plane the smaller one comes a hair forward"""
    tot = 0
    for _ in range(5):
        N = normals(R); F = R.f; G = {}; todo = {}
        for i, (n, a) in enumerate(N):
            if n is None or a < 1e-4 or MATS[R.m[i]] == 'sign': continue
            d = n.dot(R.v[F[i][0]]); k = (round(n.x, 2), round(n.y, 2), round(n.z, 2)); z = round(d / .0004); G.setdefault((k, z), []).append(i); G.setdefault((k, z + 1), []).append(i)
        for (k, _z), L in G.items():
            if len(L) < 2: continue
            n = V(k).normalized(); u = n.orthogonal().normalized(); w = n.cross(u); P = {i: [(R.v[v].dot(u), R.v[v].dot(w)) for v in F[i]] for i in L}; X = {i: (min(p[0] for p in P[i]), max(p[0] for p in P[i]), min(p[1] for p in P[i]), max(p[1] for p in P[i])) for i in L}; act = []
            for i in sorted(L, key=lambda i: X[i][0]):
                act = [j for j in act if X[j][1] > X[i][0] + .001]
                for j in act:
                    if R.obj[i] == R.obj[j] or R.p[i] != R.p[j] or X[j][3] < X[i][2] + .001 or X[i][3] < X[j][2] + .001: continue
                    if abs(N[i][0].dot(R.v[F[i][0]]) - N[j][0].dot(R.v[F[j][0]])) > .0005: continue
                    c = clip(P[i], P[j])
                    if not c or area(c) < 1e-4: continue
                    s, _ = sorted((i, j), key=lambda q: (round(N[q][1], 4), -R.obj[q])); todo[s] = N[s][0]
                act.append(i)
        if not todo: break
        tot += len(todo); push = {}
        for i, n in todo.items():
            for k in F[i]: push.setdefault(k, []).append(n)
        for k, L in push.items():                        # a corner that belongs to several such faces goes out along each once
            D = []
            for n in L:
                if all(abs(n.dot(m)) < .9 for m in D): D.append(n)
            R.v[k] = R.v[k] + sum((n * GAP for n in D), V((0, 0, 0)))
    return tot
def seat(R, MATS):
    """a sign stands on one flat surface with nothing across it; where it does not, it moves to the nearest place where it does"""
    sg = MATS.index('sign'); S = [i for i in range(len(R.f)) if R.m[i] == sg and len(R.f[i]) == 4 and not R.p[i].startswith('door')]; K = [i for i in range(len(R.f)) if R.m[i] != sg]
    if not S or not K: return 0, 0
    T = BVHTree.FromPolygons(R.v, [R.f[i] for i in K]); Q = {}; moved = left = 0
    for i in S: a, b, c, d = (R.v[k] for k in R.f[i]); Q[i] = [(a + c) / 2, (b - a) / 2, (d - a) / 2]
    mi_ = MATS.index('mirror') if 'mirror' in MATS else -1; rule_ = False
    def flat(c, r, u, n):                                # how far back it is, or None
        E = []
        for a in (0, -.98, .98, -.5, .5, -.75, .75, -.25, .25):
            for b in (0, -.95, .95, -.5, .5):
                o = c + r * a + u * b; g = T.ray_cast(o + n * .002, n, .3)
                if g[0] is not None and g[1].dot(n) > 0: return None          # within a rib or a frame
                h = T.ray_cast(o + n * .05, -n, .12)
                if h[0] is None or abs(h[1].dot(n)) < .99: return None
                if rule_ and R.m[K[h[2]]] == mi_: return None          # a notice does not go on a looking glass
                E.append(h[3] - .05)
        lo = min(E); return lo if sum(e > lo + .0013 for e in E) <= 5 else None          # it may well cross the joint of two panels
    for j, q in enumerate(R.A['screens']): n = V(q['n']); x = V(q['u']); Q[-1 - j] = [V(q['p']), x.cross(n) * q['w'] / 2, x * q['h'] / 2]          # nor may it cover a screen
    def clash(i, c, r, u, n, m=.008):
        for j, (c2, r2, u2) in Q.items():
            e = c2 - c
            if j != i and abs(e.dot(n)) < .03 and abs(e.dot(r.normalized())) < r.length + abs(r2.dot(r.normalized())) + abs(u2.dot(r.normalized())) + m and abs(e.dot(u.normalized())) < u.length + abs(r2.dot(u.normalized())) + abs(u2.dot(u.normalized())) + m: return True
        return False
    def wrap(i, c, r, u, n):                             # on a round thing, or a skewed one: laid on like paint
        P = []; A, B = 12, 6
        for b in range(B + 1):
            for a in range(A + 1):
                h = T.ray_cast(c + r * (2 * a / A - 1) + u * (2 * b / B - 1) + n * .30, -n, .60)
                if h[0] is None or abs(h[1].dot(n)) < .2: return False
                P.append(h[0] + (h[1] if h[1].dot(n) > 0 else -h[1]) * .002)
        for b in range(B + 1):
            for a in range(A):
                e = P[b * (A + 1) + a + 1] - P[b * (A + 1) + a]
                if abs(e.dot(n)) > e.length * .95 + .001: return False
        k = len(R.v); R.v.extend(P); U = [V(q) for q in R.u[i]]; at = lambda a, b: tuple((U[0] * (1 - a / A) + U[1] * (a / A)) * (1 - b / B) + (U[3] * (1 - a / A) + U[2] * (a / A)) * (b / B)); W_ = A + 1
        for b in range(B):
            for a in range(A):
                f = [k + b * W_ + a, k + b * W_ + a + 1, k + (b + 1) * W_ + a + 1, k + (b + 1) * W_ + a]; t = [at(a, b), at(a + 1, b), at(a + 1, b + 1), at(a, b + 1)]
                if a == b == 0: R.f[i], R.u[i] = f, t; continue
                R.f.append(f); R.u.append(t); [L.append(L[i]) for L in (R.m, R.c, R.p, R.sm, R.obj, R.who)]
        return True
    for i, (c, r, u) in list(Q.items()):
        if i < 0: continue
        n = r.cross(u).normalized()
        if r.length * u.length < 1e-6: continue
        rule_ = i >= R.rule
        def put(c, r, u):
            Q[i] = [c, r, u]
            for k, p in zip(R.f[i], (c - r - u, c + r - u, c + r + u, c - r + u)): R.v[k] = p
        e = flat(c, r, u, n)
        rule = r.length > .2 and u.length > .05 and clash(i, c, r, u, n, -.012)
        if e is not None and not rule:
            if not .0011 < e < .0045: put(c - n * (e - .0015), r, u); moved += 1
            continue
        if abs(n.y) > .9: continue                       # stains and marks on the floor may well run under things
        bad = 0
        for a in (-.94, -.5, 0, .5, .94):
            for b in (-.9, 0, .9):
                p = c + r * a + u * b; h = T.ray_cast(p + n * .0015, n, .16); g = T.ray_cast(p + n * .001, -n, .06); bad += h[0] is not None or g[0] is None or (g[0] - p).length > .02
        if rule_: h = T.ray_cast(c + n * .05, -n, .12); bad = 15 if h[0] is not None and R.m[K[h[2]]] == mi_ else bad
        if not bad and not rule: continue
        lim = .9 if r.length > .28 else .45 if r.length > .1 else .16; st = .025; m = int(lim / st); x, y = r.normalized(), u.normalized(); done = False
        for k in (1., .8, .62):
            for a, b in sorted(((a, b) for a in range(-m, m + 1) for b in range(-m, m + 1) if a * a + b * b <= m * m), key=lambda q: q[0] ** 2 + q[1] ** 2 * 1.5):
                q = c + x * a * st + y * b * st; e = flat(q, r * k, u * k, n)
                if e is None or clash(i, q, r * k, u * k, n): continue
                put(q - n * (e - .0015), r * k, u * k); done = True; break
            if done: break
        if not done and i >= R.rule: put(c, r * 0, u * 0); done = True          # one of the notices put up by rule: not at all, then
        done = done or wrap(i, c, r, u, n)
        moved += done; left += not done
        if not done: print('AUDIT ? STAYS (%.2f %.2f %.2f) %.0fx%.0f cm, bad %d of 15: %s' % (*c, r.length * 200, u.length * 200, bad, R.who[i]))
    return moved, left
def lintel(R, MATS):
    """over some doors the panels of the wall were left out as far as the ceiling, and the black backing shows: a plate of its own closes the gap"""
    if any(p.startswith('c_') for p in R.p) or not R.A.get('views') and not R.A['floors']: return 0
    N = len(R.f); H = max((v.y for v in R.v), default=0); T = BVHTree.FromPolygons(R.v, R.f); rub = MATS.index('rubber'); Z = V((0, 0, -1))
    def at(x, y):                                        # what one sees there from half a step into the room: None for the bare backing
        h = T.ray_cast(V((x, y, .45)), Z, .75)
        if h[0] is None or h[0].z < -.06: return None
        i = h[2]; return None if R.m[i] == rub and max(R.c[i]) < 1.2 and h[0].z < .012 else (i, h[0].z)
    n = 0; ys = [2.3 + .05 * k for k in range(int((min(H, 6.) - 2.33) / .05))]; bare = []
    for y in ys:
        xs = [x * .04 for x in range(-26, 27)]; m = [at(x, y) is None for x in xs]; k = 26
        if sum(m[24:29]) < 3: continue
        a = b = k
        while a > 0 and (m[a - 1] or a > 1 and m[a - 2]): a -= 1
        while b < 52 and (m[b + 1] or b < 51 and m[b + 2]): b += 1
        if a > 0 and b < 52 and b - a > 14: bare.append((y, xs[a] - .02, xs[b] + .02, at(xs[a - 1], y)))          # panels on both sides, none here
    runs = []
    for q in bare:
        if runs and q[0] - runs[-1][-1][0] < .16 and abs(q[1] - runs[-1][-1][1]) < .09 and abs(q[2] - runs[-1][-1][2]) < .09: runs[-1].append(q)
        else: runs.append([q])
    for L in runs:
        if L[-1][0] - L[0][0] < .2: continue
        y0, y1 = L[0][0] - .02, min(L[-1][0] + .03, H - .012); x0, x1 = max(q[1] for q in L), min(q[2] for q in L); G = [q[3] for q in L if q[3]]; i, z = G[len(G) // 2]; q = R.M; R.M = Matrix.Identity(4)
        h = T.ray_cast(V(((x0 + x1) / 2, y1 - .05, .05)), V((0, 1, 0)), .4); y1 = h[0].y - .012 if h[0] is not None and L[-1] is bare[-1] else y1          # on to the ceiling
        if MATS[R.m[i]] in ('lamp', 'red', 'glow', 'sign', 'mirror'): continue
        d = max(.008, min(.03, z)); p = R.piece; R.piece = ''; R.box(((x0 + x1) / 2, (y0 + y1) / 2, d / 2), (x1 - x0 - .02, y1 - y0 - .01, d), MATS[R.m[i]], R.c[i], .004); R.piece = p; R.M = q; n += 1; print('LINTEL x %.2f..%.2f y %.2f..%.2f %s' % (x0, x1, y0, y1, MATS[R.m[i]]))
    return n
def settle(R, name, eyes, MATS):
    lintel(R, MATS)
    a = turn(R, eyes, MATS); l = leaves(R); b, s = (0, 0) if name in STOCK else reach(R); c = part(R, MATS); d, e = seat(R, MATS)
    print('SETTLED %s: %d turned, %d leaves, %d pipes to the wall, %d closed, %d faces parted, %d signs moved, %d left' % (name, a, l, b, s, c, d, e))
