"""What every room gets last: its rules on a free piece of wall near the entrance, and the grille of the crawl way if one ends here. Called by room_kit.bake."""
import json, math, os
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); Y = V((0, 1, 0))
CRAWL = [('servers', 'magazine'), ('captain', 'armory'), ('greenhouse', 'aux_reactor'), ('stores', 'switchgear'), ('shell_lift', 'laundry'), ('torpedoes', 'warpfield'), ('radar', 'mess'), ('capacitors', 'waste')]
def dress(R, name):
    p = os.path.join(HERE, 'room_rules.json'); n = json.load(open(p)).get(name, 0) if os.path.exists(p) else 0; crawl = any(name in q for q in CRAWL)
    if name == 'wc' or not (n or crawl): return
    A = R.A; f = max(A['floors'], key=lambda q: (q[1] - q[0]) * (q[3] - q[2])); X0, X1, Z1 = min(q[0] for q in A['floors']), max(q[1] for q in A['floors']), max(q[3] for q in A['floors']); T = BVHTree.FromPolygons(R.v, R.f); got = []
    WALLS = [('near', V((X0, 0, 0)), V((1, 0, 0)), X1 - X0, V((0, 0, 1))), ('left', V((X0, 0, 0)), V((0, 0, 1)), Z1, V((1, 0, 0))), ('right', V((X1, 0, 0)), V((0, 0, 1)), Z1, V((-1, 0, 0))), ('far', V((X0, 0, Z1)), V((1, 0, 0)), X1 - X0, V((0, 0, -1)))]
    def free(q, r=.3): return any(b[0] < q.x < b[1] and b[2] < q.z < b[3] for b in A['floors']) and not any(b[0] - r < q.x < b[1] + r and b[2] - r < q.z < b[3] + r for b in A['blocks']) and not any(math.hypot(q.x - o[0], q.z - o[1]) < o[2] + r for o in A['posts'])
    def spots(w, h, ys, need_floor):
        L = []
        for side, o, d, l, n_ in WALLS:
            k = int((l - w) / .12)
            for i in range(max(0, k)):
                c0 = o + d * (w / 2 + i * .12)
                if side == 'near' and abs(c0.x) - w / 2 < .82: continue          # the door and its frame
                for y in ys:
                    if any((g - c0 - Y * y).length < s for g, s in got): continue
                    c = c0 + Y * y; hit = T.ray_cast(c + n_ * .75, -n_, .80)
                    if hit[0] is None or hit[1].dot(n_) ** 2 < .99: continue
                    e = hit[3]
                    if e < .30: continue
                    ok = True
                    for a in (-.5, -.25, 0, .25, .5):
                        for b in (-.5, 0, .5):
                            g = T.ray_cast(c + n_ * .75 + d * a * w + Y * b * h, -n_, .80)
                            if g[0] is None or abs(g[3] - e) > .003: ok = False; break
                        if not ok: break
                    if not ok: continue
                    s = c + n_ * (.75 - e); q = s + n_ * .55
                    if need_floor and not (free(V((q.x, 0, q.z))) and free(V((s + n_ * .95).to_tuple()) * 1)): continue
                    v = V((0, 1.6, min(1.6, Z1 * .4))) - s; g = T.ray_cast(s + v.normalized() * .05, v.normalized(), v.length - .1); L.append(((s - V((0, 1.6, .8))).length + abs(y - 1.65) * 1.5 + (g[0] is not None) * 4, s, n_))
        return min(L, key=lambda q: q[0]) if L else None
    from room_kit import SIGNS, DARK, GREY, BLACK
    if crawl:
        b = spots(.98, .96, (.56,), True) or spots(.98, .96, (.56, .7), False)
        if b is None: print('NOHATCH', name)
        else:
            _, s, n_ = b; t = Y.cross(n_); rot = Matrix((t, Y, n_)).transposed(); got.append((s, 1.1)); R.piece = ''; Q = lambda x, y, z: s + t * x + Y * y + n_ * z
            R.quad(Q(-.40, -.40, .002), Q(.40, -.40, .002), Q(.40, .40, .002), Q(-.40, .40, .002), 'rubber', (.3, .3, .3))
            for a in (-1, 1): R.box(Q(a * .43, 0, .022), (.07, .94, .044), 'paint', (.62, .40, .05), .006, rot); R.box(Q(0, a * .43, .022), (.80, .07, .044), 'paint', (.62, .40, .05), .006, rot)
            for i in range(9): R.box(Q(0, -.34 + i * .085, .020), (.80, .050, .006), 'steel', (.8, .8, .8), .0, rot @ Matrix.Rotation(.6, 3, 'X'))
            for a in (-1, 1):
                for c in (-1, 1): R.lathe(Q(a * .43, c * .43, .044), n_, [(.016, 0), (.016, .006), (.011, .012)], 'steel', n=6)
            R.box(Q(.30, 0, .060), (.03, .16, .03), 'steel', r=.006, rot=rot); A['hatch'] = [round(q, 3) for q in (*s, *n_)]; c = Q(0, .60, .0)
            g = T.ray_cast(c + n_ * .5, -n_, .6)
            if g[0] is not None: R.sign('crawl', g[0], n_, w=.60); got.append((g[0], .5))
            print('HATCH', name, A['hatch'])
    m = 0
    for i in range(n):
        k = 'w_%s_%d' % (name, i); w, h = SIGNS[k][4], SIGNS[k][5]; b = spots(w, h, (1.65, 1.85, 1.45, 2.05, 2.25), False)
        if b: R.piece = ''; R.sign(k, b[1], b[2], lift=.003); got.append((b[1], w * .75 + .12)); m += 1
    print('RULES', name, m, 'of', n)
