"""Fittings shared by the living-deck rooms (laundry, greenhouse, wash rooms, archive). Everything stands in the game's coordinates of room_kit; put R.M first to turn a piece."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_kit import *
I4 = Matrix.Identity(4); BRASS = (1.35, 1.08, .66); GREEN = (.10, .34, .19); WARM = (.86, .80, .70); WOOD = (.36, .19, .085); SIGNDIR = {}
RN = random.Random(11)
def at(x, y, z, yaw=0.): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Y')
class put:
    """with put(R, x, y, z, yaw): local z points away from the wall behind"""
    def __init__(s, R, x, y, z, yaw=0.): s.R, s.m = R, at(x, y, z, yaw)
    def __enter__(s): s.o = s.R.M; s.R.M = s.o @ s.m; return s.R
    def __exit__(s, *a): s.R.M = s.o
def screen(R, p, n, w, h, kind, up=(0, 1, 0)):              # the kit's, but it follows R.M
    m = R.M; R.M = I4; q = m.to_3x3(); R.screen(m @ V(p), q @ V(n), w, h, kind, q @ V(up)); R.M = m
def screw(R, p, n, r=.006): p, n = V(p), V(n); R.cyl(p, p + n * .0035, r, 'steel', n=8, e=.0012)
def eyes(areas, hs=(.35, 1., 1.66, 2.2), n=14, seed=2):
    g = np.random.default_rng(seed); E = [(g.uniform(a, b), h, g.uniform(c, d)) for a, b, c, d in areas for h in hs for _ in range(n)]; g.shuffle(E); return [tuple(map(float, e)) for e in E]
def check(R, E):
    """faces that people can only see from behind: they would come out black, or vanish"""
    if not os.environ.get('LOOK'): return
    vs = [tuple(p) for p in R.v]; ts, own = [], []
    for i, f in enumerate(R.f): ts += [(f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1)]; own += [i] * (len(f) - 2)
    P = np.array(vs)[np.array(ts)]; c = P.mean(1); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); a = np.linalg.norm(n, axis=1); n /= np.maximum(a, 1e-12)[:, None]; bv = BVHTree.FromPolygons(vs, ts, all_triangles=True); big = np.nonzero(a > 9e-4)[0]; big = np.random.default_rng(0).permutation(big)[:9000]; EA = np.array(E); bad = {}; tot = 0
    for i in big:
        fr = False; bk = 0
        for k in np.random.default_rng(int(i)).permutation(len(EA))[:140]:
            d = EA[k] - c[i]; s = float(d @ n[i]); L = float(np.linalg.norm(d)); q = V(c[i]) + V(n[i]) * (.0005 if s > 0 else -.0005)
            if abs(s) / L < .05 or (s < 0 and bk > 1): continue
            if bv.ray_cast(q, V(d) / L, L)[0] is None:
                if s > 0: fr = True; break
                bk += 1
        if not fr and bk > 1: key = MATS[R.m[own[i]]]; bad.setdefault(key, []).append((round(float(a[i]), 4), [round(float(x), 2) for x in c[i]])); tot += 1
    print('BUILT-CHECK behind-only faces', tot, 'of', len(big), {k: (len(v), sorted(v, reverse=True)[:5]) for k, v in bad.items()})
def finish(R, name, E):
    on = len(R.A['lamps']); print('BUILT lamps', on); assert on <= 24, on
    check(R, E); bake(R, name, sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '../game/godot/models', E)

# ------------------------------------------------------------------ the shell
def shell(R, x0, x1, z0, z1, h, wall='walltile', wt=WHITE, floor='floortile', ft=WHITE, ceil='panel', ct=WHITE, dw=1.0, dh=2.1, leaf=IVORY, stripe=GREEN, cove=.10, holes=()):
    R.wall((x0, z0), (x1, z0), 0, h, wall, wt, holes=[(-dw / 2 - x0, dw / 2 - x0, 0, dh)]); R.wall((x1, z0), (x1, z1), 0, h, wall, wt); R.wall((x1, z1), (x0, z1), 0, h, wall, wt); R.wall((x0, z1), (x0, z0), 0, h, wall, wt)
    R.deck(x0, x1, z0, z1, 0, floor, tint=ft); R.deck(x0, x1, z0, z1, h, ceil, up=False, tint=ct)
    if cove:
        for a, b, c, d in ((x0, -dw / 2 - .06, z0 + .006, 0), (dw / 2 + .06, x1, z0 + .006, 0), (x0, x1, z1 - .006, 0)): R.box(((a + b) / 2, cove / 2, c), (b - a, cove, .012), 'steel', r=.003)
        for x in (x0 + .006, x1 - .006): R.box((x, cove / 2, (z0 + z1) / 2), (.012, cove, z1 - z0), 'steel', r=.003)
    for q in (-1, 1): R.box((q * (dw / 2 + .03), dh / 2, z0 - .10), (.06, dh, .30), 'steel', r=.006)
    R.box((0, dh + .03, z0 - .10), (dw + .12, .06, .30), 'steel', r=.006); R.box((0, -.012, z0 - .10), (dw, .03, .30), 'steel', r=.003); [R.box((0, .004, z0 - .20 + k * .05), (dw - .04, .004, .012), 'rubber', BLACK, .001) for k in range(5)]
    R.piece = 'Slide'; R.A['pieces']['Slide'] = [0, 0, z0 - .13]; z = z0 - .13; R.box((0, dh / 2, z), (dw + .05, dh - .012, .05), 'paint', leaf, .008)
    for q in (-1, 1):
        R.box((0, .16, z + q * .026), (dw - .06, .24, .004), 'steel', r=.001); R.box((0, 1.42, z + q * .027), (.34, .52, .006), 'steel', r=.002); R.box((0, 1.42, z + q * .0285), (.29, .47, .006), 'plastic', (.05, .07, .09), .002); R.box((dw * .36, 1.05, z + q * .036), (.05, .22, .022), 'steel', r=.006); R.box((0, .98, z + q * .0262), (dw + .05, .10, .0015), 'paint', stripe, 0)
    R.piece = ''; R.A['slides'] = [dict(piece='Slide', axis='x', c=0, t=z, w=dw)]; R.A.setdefault('moves', []).append('Slide: opens sideways along x by its width')
    R.floor(x0, x1, z0, z1); R.floor(-dw / 2 - .16, dw / 2 + .16, z0 - .6, z0 + .5)
    R.box((dw / 2 + .22, 1.12, z0 + .012), (.09, .14, .024), 'plastic', DARK, .005); R.box((dw / 2 + .22, 1.14, z0 + .026), (.05, .035, .004), 'glow', r=0); R.box((dw / 2 + .22, 1.085, z0 + .026), (.034, .03, .008), 'steel', r=.003)
def rib(R, x, z0, z1, h, tint=DARK, d=.12, w=.20, both=True, stripe=GREEN):
    R.box((x, h - d / 2, (z0 + z1) / 2), (w, d, z1 - z0), 'paint', tint, .012)
    for z, n in ((z0 + .05, 1), (z1 - .05, -1))[:2 if both else 1]:
        R.box((x, h / 2, z), (w, h, .10), 'paint', tint, .012); R.box((x, 1.5, z + n * .0505), (.05, .7, .002), 'paint', stripe, 0); [screw(R, (x + q * .07, y, z + n * .05), (0, 0, n), .009) for q in (-1, 1) for y in (.2, .9, 1.9, h - .3)]
def drain(R, x, z, y=0., r=.075):
    k = r / .075; R.lathe((x, y, z), (0, 1, 0), [(r, -.004), (r, .0025), (r * .95, .0035), (r * .8, .0035)], 'steel', n=26); R.lathe((x, y, z), (0, 1, 0), [(r * .8, .0030), (r * .79, .0032)], 'steel', n=26); [R.box((x + math.cos(t) * .031 * k, y + .0042, z + math.sin(t) * .031 * k), (.007 * k, .0012, .05 * k), 'rubber', BLACK, 0, rot=Matrix.Rotation(-t + pi / 2, 3, 'Y')) for t in [i * pi / 5 for i in range(10)]]
def pipe_run(R, a, b, r, mat='paint', tint=WHITE, flanges=(), clamps=(), wall=(0, 1, 0)):
    """straight pipe with flanges and clamps at given fractions; wall: where it hangs from"""
    a, b, w = V(a), V(b), V(wall); R.cyl(a, b, r, mat, tint, 18); d = (b - a).normalized()
    for t in flanges: R.lathe(a.lerp(b, t), d, [(r, -.05), (r + .010, -.048), (r + .010, -.012), (r + .002, -.01), (r + .002, .01), (r + .010, .012), (r + .010, .048), (r, .05)], 'steel', n=18, caps=(False, False))
    for t in clamps: c = a.lerp(b, t); s = d.cross(w); R.box(c + w * (r * .5 + .012), tuple(abs(q) for q in (d * .03 + w * (r + .04) + s * (r * 2 + .014))), 'steel', r=.003); [screw(R, c + w * (r + .02) + s * q * (r + .012), -w, .005) for q in (-1, 1)]
def wheel(R, c, ax, r=.06, tint=(.62, .06, .03)):
    c, ax = V(c), V(ax).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); P = lambda t: c + (u * math.cos(t) + w * math.sin(t)) * r; R.pipe([P(i * pi / 12) for i in range(25)], r * .12, 'paint', tint, n=10, bend=.002, k=1); [R.pipe([c, P(t)], r * .09, 'paint', tint, n=8) for t in (0, 2.09, 4.19)]; R.lathe(c - ax * .05, ax, [(r * .15, 0), (r * .15, .05), (r * .22, .052), (r * .22, .062)], 'steel', n=14)
def beacon(R, x, y, z, n=(0, 0, 1)):
    n = V(n); c = V((x, y, z)) + n * .10; R.lathe(c, (0, -1, 0), [(.07, -.06), (.07, 0), (.055, .004)], 'paint', DARK, 24); R.lathe(c - V((0, .004, 0)), (0, -1, 0), [(.048, 0), (.048, .05), (.036, .075), (0, .082)], 'red', WHITE, 20); R.box(c - n * .055 + V((0, .03, 0)), tuple(abs(q) for q in (n * .10 + V((0, .05, 0)) + n.cross(V((0, 1, 0))) * .06)), 'paint', DARK, .004); q = R.M @ (c - V((0, .10, 0))); R.A['beacons'].append([round(k, 3) for k in q])
def extinguisher(R, x, y, z, yaw=0.):
    with put(R, x, y, z, yaw): R.lathe((0, 0, .10), (0, 1, 0), [(.072, 0), (.076, .006), (.076, .42), (.06, .47), (.022, .50), (.022, .53)], 'paint', (.62, .05, .025), 26); R.box((0, .555, .10), (.03, .05, .06), 'steel', r=.005); R.pipe([(0, .54, .13), (.03, .52, .17), (.07, .18, .15)], .009, 'rubber', WHITE, n=10, bend=.05); [R.box((0, k, .012 + .04), (.165, .02, .10), 'steel', r=.004) for k in (.14, .38)]; R.box((0, .25, .1775), (.08, .12, .002), 'cloth', (1, .98, .9), 0)
def grille(R, c, n, w=.5, h=.25, tint=WHITE, slats=9, up=(0, 1, 0)):
    c, n, up = V(c), V(n).normalized(), V(up); r = up.cross(n); rot = Matrix((r, up, n)).transposed(); R.box(c + n * .003, (w, h, .006), 'plastic', BLACK, 0, rot)
    for q in (-1, 1): R.box(c + up * q * (h / 2) + n * .008, (w + .03, .025, .016), 'paint', tint, .003, rot); R.box(c + r * q * (w / 2) + n * .008, (.025, h + .03, .016), 'paint', tint, .003, rot); [screw(R, c + up * q * h / 2 + r * k * (w / 2 - .02) + n * .016, n, .005) for k in (-1, 1)]
    for i in range(slats): R.box(c + up * ((i + .5) / slats - .5) * (h - .03) + n * .010, (w - .02, .014, .003), 'paint', tint, 0, rot @ Matrix.Rotation(.6, 3, 'X'))
def socket(R, c, n, k=2, tint=WHITE):
    c, n = V(c), V(n); r = V((0, 1, 0)).cross(n); rot = Matrix((r, V((0, 1, 0)), n)).transposed(); R.box(c + n * .006, (.08 * k, .085, .012), 'plastic', tint, .004, rot)
    for i in range(k): q = c + r * ((i + .5) - k / 2) * .08 + n * .0125; R.cyl(q - n * .001, q + n * .0008, .022, 'plastic', tint, n=16, e=.0005); [R.box(q + r * s * .009 + n * .001, (.005, .005, .001), 'plastic', BLACK, 0, rot) for s in (-1, 1)]
def jbox(R, c, n, w=.2, h=.28, d=.10, tint=(.55, .57, .56), cables=2, top=.6):
    c, n = V(c), V(n); r = V((0, 1, 0)).cross(n); rot = Matrix((r, V((0, 1, 0)), n)).transposed(); R.box(c + n * d / 2, (w, h, d), 'paint', tint, .008, rot); R.box(c + n * (d + .003), (w - .03, h - .03, .008), 'paint', tint, .004, rot); R.cyl(c + r * w * .36 + n * d, c + r * w * .36 + n * (d + .014), .010, 'steel', n=12); R.box(c + n * (d + .0075) + V((0, h * .22, 0)), (w * .5, .03, .001), 'paint', (.9, .55, .04), 0, rot)
    for i in range(cables): q = c + r * ((i + .5) / cables - .5) * w * .7 + n * .03; R.cyl(q + V((0, h / 2, 0)), q + V((0, h / 2 + .025, 0)), .012, 'plastic', DARK, n=10); R.pipe([q + V((0, h / 2 + .02, 0)), q + V((0, h / 2 + top, 0))], .007, 'rubber', WHITE, n=8)

# ------------------------------------------------------------------ cloth, paper, bottles
def folded(R, c, yaw=0., tint=WHITE, w=.30, d=.20, n=4, h=.012, turn=None):
    with put(R, *c, yaw):
        for i in range(n): o = RN.uniform(-.004, .004); R.box((o, h * (i + .5), -o), (w - i * .003, h * .97, d - i * .003), 'cloth', tint, h * .46, seg=2)
def rolled(R, c, tint=WHITE, l=.30, r=.048):               # c: middle of the front end, lying along z backwards
    x, y, z = c; R.lathe((x, y, z - l), (0, 0, 1), [(r * .62, 0), (r * .92, .004), (r, .016), (r, l - .016), (r * .92, l - .004), (r * .88, l)], 'cloth', tint, 18, caps=(True, False)); R.lathe((x, y, z), (0, 0, 1), [(r * .92, 0)] + [(r * k, h) for q in range(4) for k, h in ((.86 - q * .2, .0035), (.76 - q * .2, .0035), (.72 - q * .2, .0005))] + [(.001, .003)], 'cloth', tint, 18, caps=(False, False))
def hung(R, c, n, tint, w=.36, l=.72, seed=0, gather=.62, hook=True):
    """a towel or a garment on a hook; c the hook, n away from the wall"""
    c, n = V(c), V(n); s_ = n.cross(V((0, 1, 0))); q = random.Random(seed); N, M = 24, 12; ph = q.uniform(0, 6); G = []
    for j in range(M + 1):
        v = j / M; sp = .05 + .95 * min(1, (v * 1.25) ** gather); G.append([c + n * (.045 + (math.cos((i / N - .5) * 21 + ph + v * .7) * .022 * (.5 + v * .6) + math.cos((i / N - .5) * 9 + ph) * .012) * (1 if v > .03 else .2)) - V((0, v * l * (1 + .03 * math.cos((i / N - .5) * 5 + ph)) + abs(i / N - .5) * .05 * (1 - v), 0)) + s_ * (i / N - .5) * w * sp for i in range(N + 1)])
    for off, fl in ((.004, 0), (-.004, 1)):
        vs = [p + n * off for r in G for p in r]; fs = [[j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i][::(-1 if fl else 1)] for j in range(M) for i in range(N)]
        a, b, d = (vs[k] for k in fs[N * 6][:3]); nn = (b - a).cross(d - a); want = n if not fl else -n
        R.add(vs, fs if nn.dot(want) > 0 else [f[::-1] for f in fs], 'cloth', tint)
    if hook: R.pipe([c + V((0, -.015, 0)), c + n * .05 + V((0, -.02, 0)), c + n * .058 + V((0, .02, 0))], .006, 'steel', n=8, bend=.014); R.cyl(c + V((0, -.012, 0)), c + n * .006 + V((0, -.012, 0)), .018, 'steel', n=14)
def bottle(R, x, y, z, h=.22, r=.034, tint=WHITE, cap=DARK, pump=False, label=(1, 1, .96)):
    R.lathe((x, y, z), (0, 1, 0), [(r * .88, 0), (r, .004), (r, h * .68), (r * .84, h * .80), (r * .34, h * .88), (r * .34, h * .92)], 'plastic', tint, 18); R.cyl((x, y + h * .915, z), (x, y + h, z), r * .44, 'plastic', cap, n=14)
    if pump: R.cyl((x, y + h, z), (x, y + h + .025, z), .005, 'steel', n=8); R.pipe([(x, y + h + .022, z), (x, y + h + .03, z), (x, y + h + .03, z + .045), (x, y + h + .02, z + .052)], .0045, 'steel', n=8, bend=.006)
    if label: a = RN.uniform(-.5, .5); g = [[(x + math.sin(a + t) * r * 1.012, y + k, z + math.cos(a + t) * r * 1.012) for t in (-.75, -.25, .25, .75)] for k in (h * .18, h * .55)]; R.add(g[0] + g[1], [[i, i + 1, i + 5, i + 4] for i in range(3)], 'cloth', label)
def paper(R, c, n, w=.21, h=.297, tint=(1.15, 1.12, 1.05), turn=0., lines=8, up=(0, 1, 0), ink=(.2, .22, .26)):
    c, n, up = V(c), V(n).normalized(), V(up); r = up.cross(n).normalized(); a = math.radians(turn); r, up = r * math.cos(a) + up * math.sin(a), up * math.cos(a) - r * math.sin(a); c = c + n * .0015; Q = lambda x, y, X, Y, k=0.: [c + n * k + r * a_ + up * b_ for a_, b_ in ((x, y), (X, y), (X, Y), (x, Y))]
    R.quad(*Q(-w / 2, -h / 2, w / 2, h / 2), 'cloth', tint)
    for i in range(lines): y = h / 2 - h * .16 - i * h * .75 / max(1, lines); R.quad(*Q(-w * .4, y - h * .012, -w * .4 + w * .8 * RN.uniform(.5, 1), y + h * .012, .0006), 'plastic', ink)
    if lines: R.quad(*Q(-w * .4, h * .39, w * .1, h * .44, .0006), 'plastic', ink)
def roll(R, c, n, w=.10, r=.052, tail=.09):
    c, n = V(c), V(n); s_ = n.cross(V((0, 1, 0))); R.box(c + n * .004, tuple(abs(q) for q in (n * .008 + s_ * .16 + V((0, .06, 0)))), 'steel', r=.003); R.pipe([c + s_ * .07 + n * .006, c + s_ * .07 + n * .065, c - s_ * .055 + n * .065], .005, 'steel', n=10, bend=.012); o = c + n * .065 - s_ * w / 2 - V((0, .012, 0)); R.lathe(o, s_, [(.020, .001), (r - .002, 0), (r, .002), (r, w - .002), (r - .002, w), (.020, w - .001), (.020, .001)], 'cloth', (1.2, 1.2, 1.18), 26, caps=(False, False))
    if tail: p = o + n * r; R.add([p, p + s_ * w, p + s_ * w - V((0, tail, 0)) + n * .004, p - V((0, tail * .96, 0)) + n * .004], [[0, 1, 2, 3], [3, 2, 1, 0]], 'cloth', (1.2, 1.2, 1.18))
def crumple(R, c, r, seed, tint=(1.15, 1.12, 1.02), mat='cloth', sub=2):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=r); q = random.Random(seed); D_ = [(V((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1))).normalized(), q.uniform(.55, .95)) for _ in range(14)]
    for v in b.verts: n = v.co.normalized(); v.co = V(c) + n * r * min(1., min(k / max(1e-3, n.dot(e)) for e, k in D_ if n.dot(e) > .05)) * V((1, .72, 1)).length / 1.6
    R.bm(b, mat, tint)
def bucket(R, x, y, z, r=.13, h=.28, mat='plastic', tint=(.82, .52, .05), handle=True, t=.006, n=30):
    """an open vessel"""
    R.lathe((x, y, z), (0, 1, 0), [(r * .82, 0), (r * .86, .004), (r, h - .012), (r + .010, h - .008), (r + .010, h), (r - t, h), (r * .84 - t, .01), (0, .01)], mat, tint, n)
    if handle: R.pipe([(x - r - .008, y + h - .02, z), (x - r - .008, y + h * 1.45, z), (x + r + .008, y + h * 1.45, z), (x + r + .008, y + h - .02, z)], .004, 'steel', n=8, bend=r * .9)
def mug(R, x, y, z, tint=(.35, .55, .62), yaw=0.):
    with put(R, x, y, z, yaw): R.lathe((0, 0, 0), (0, 1, 0), [(.032, 0), (.035, .003), (.038, .095), (.0355, .096), (.033, .008), (0, .007)], 'ceramic', tint, 22); R.pipe([(.036, .08, 0), (.066, .078, 0), (.064, .03, 0), (.035, .025, 0)], .0052, 'ceramic', tint, n=10, bend=.018)
def bench(R, x, z, l, yaw=0., tint=WOOD, d=.36, h=.45, slats=4, legs='steel'):
    with put(R, x, 0, z, yaw):
        w = d / slats
        for i in range(slats): R.box((0, h - .015, -d / 2 + (i + .5) * w), (l, .03, w - .012), 'paint', tint, .008); [screw(R, (q * (l / 2 - .12), h, -d / 2 + (i + .5) * w), (0, 1, 0), .006) for q in (-1, 1)]
        for q in (-1, 1): R.pipe([(q * (l / 2 - .12), 0, -d / 2 + .04), (q * (l / 2 - .12), h - .045, -d / 2 + .04), (q * (l / 2 - .12), h - .045, d / 2 - .04), (q * (l / 2 - .12), 0, d / 2 - .04)], .015, legs, n=12, bend=.03); [R.cyl((q * (l / 2 - .12), 0, k * (d / 2 - .04)), (q * (l / 2 - .12), .008, k * (d / 2 - .04)), .028, 'rubber', WHITE, n=14) for k in (-1, 1)]
        R.box((0, h - .05, 0), (l - .26, .025, .04), legs, r=.004)
def stool(R, x, z, h=.45, r=.17, tint=(.55, .22, .18), base='steel', bt=WHITE):
    R.lathe((x, 0, z), (0, 1, 0), [(r * 1.0, 0), (r * 1.02, .006), (r * .9, .014), (.034, .034), (.022, .05), (.022, h - .09), (.06, h - .08), (.06, h - .07)], base, bt, 26); R.lathe((x, h - .075, z), (0, 1, 0), [(r * .92, 0), (r, .012), (r * 1.01, .045), (r * .94, .066), (r * .5, .076), (0, .078)], 'cloth', tint, 28); R.lathe((x, h - .078, z), (0, 1, 0), [(r * .95, 0), (r * 1.015, .004), (r * 1.015, .012), (r * .95, .014)], base, bt, 28); R.A['posts'].append([round(q, 3) for q in ((R.M @ V((x, 0, z))).x, (R.M @ V((x, 0, z))).z)] + [r])

# ------------------------------------------------------------------ wash rooms
def _D(w, z0, z1, y, x=0., n=40, e=2.4):
    P = []; m = z0 + (z1 - z0) * .42
    for i in range(n): t = i * 2 * pi / n; c, s_ = math.cos(t), math.sin(t); q = 2 / (e if s_ > 0 else 4.); P.append((x + w * abs(c) ** q * (1 if c > 0 else -1), y, m + (z1 - m if s_ > 0 else m - z0) * abs(s_) ** q * (1 if s_ > 0 else -1)))
    return P
def toilet(R, x, z, yaw, up=False, lam=(.66, .67, .66), top='stone', brush=True, seat=(.93, .92, .90), metal=WHITE):
    """x, z: the wall behind; yaw turns local z into the cabin (180: towards -z)"""
    with put(R, x, 0, z, yaw), put(R, 0, 0, .12):
        f = lambda L, m, t=WHITE, caps=(True, True): R.loft([_D(*q)[::-1] for q in L], m, t, caps)
        R.box((0, .55, -.06), (.56, 1.10, .12), 'paint', lam, .006); R.box((0, 1.108, -.055), (.58, .022, .14), top, r=.005)
        f([(.09, 0, .13, .12), (.125, 0, .21, .14), (.150, 0, .33, .20), (.168, 0, .44, .28), (.180, 0, .515, .345), (.185, 0, .535, .385), (.185, 0, .537, .398), (.181, .004, .532, .405), (.150, .15, .500, .405), (.138, .165, .488, .400), (.130, .172, .478, .385), (.118, .178, .455, .34), (.092, .190, .405, .27), (.066, .205, .35, .215), (.045, .22, .31, .19)], 'ceramic'); f([(.099, .188, .417, .285), (.0985, .1885, .4165, .286)], 'water')
        f([(.184, .085, .538, .409), (.188, .083, .542, .414), (.188, .083, .542, .424), (.180, .09, .534, .430), (.130, .17, .475, .430), (.122, .178, .467, .424), (.122, .178, .467, .413)], 'plastic', seat, (False, False)); [R.cyl((q * .075, .408, .055), (q * .075, .432, .055), .014, 'steel', metal, n=14) for q in (-1, 1)]
        if up: R.loft([[(p[0], .455 + p[2] * .99, .018 + (.020 if k else 0) + p[2] * .06) for p in _D(w, .0, .46, 0)] for k, w in ((0, .180), (0, .187), (1, .187), (1, .180))], 'plastic', seat)
        else: f([(.182, .075, .54, .431), (.189, .072, .545, .436), (.189, .072, .545, .446), (.176, .085, .53, .454), (.10, .17, .45, .457)], 'plastic', seat)
        R.box((0, .93, .004), (.22, .15, .012), 'steel', metal, .005); R.box((-.032, .93, .012), (.10, .095, .010), 'steel', metal, .004); R.box((.062, .93, .012), (.055, .095, .010), 'steel', metal, .004)
        if brush: R.lathe((-.27, 0, .10), (0, 1, 0), [(.045, 0), (.048, .004), (.044, .25), (.040, .255), (.014, .258)], 'steel', metal, 20); R.cyl((-.27, .25, .10), (-.27, .42, .10), .006, 'steel', metal, n=10)
def bowl(R, xc, x0, x1, d, ch, mat='stone', tint=WHITE, a=.255, b=.175, zc=.30, tap='neck', metal=WHITE, n=56, trap=True):
    """a slab from x0 to x1, depth d along z from 0, with an oval basin let in; the tap stands behind it"""
    T = [i * 2 * pi / n for i in range(n)]
    def edge(t): c, s_ = math.cos(t), math.sin(t); hx = (x1 - xc) if c > 0 else (xc - x0); hz = (d - zc) if s_ > 0 else zc; k = min(hx / max(abs(c), 1e-9), hz / max(abs(s_), 1e-9)); return (xc + c * k, ch, zc + s_ * k)
    ov = lambda k, y, dz=0.: [(xc + math.cos(t) * a * k, y, zc + dz + math.sin(t) * b * k) for t in T]; O = [edge(t) for t in T]
    for cx, cz in ((x0, 0), (x1, 0), (x1, d), (x0, d)): i = min(range(n), key=lambda j: (O[j][0] - cx) ** 2 + (O[j][2] - cz) ** 2); O[i] = (cx, ch, cz)
    R.loft([O[::-1], ov(1.03, ch)[::-1], ov(1.012, ch - .002)[::-1], ov(1., ch - .008)[::-1]], mat, tint, caps=(False, False)); R.loft([ov(k, y, dz) for k, y, dz in ((1., ch - .008, 0), (.985, ch - .03, 0), (.95, ch - .065, -.002), (.86, ch - .10, -.006), (.68, ch - .124, -.012), (.42, ch - .135, -.02), (.16, ch - .139, -.026))][::-1], 'ceramic', caps=(True, False))
    zd = zc - .026; R.lathe((xc, ch - .139, zd), (0, 1, 0), [(.036, 0), (.036, .003), (.031, .0045), (.022, .003), (0, .003)], 'steel', metal, 22); R.lathe((xc, ch - .134, zd), (0, 1, 0), [(.019, 0), (.019, .001), (.017, .004), (0, .004)], 'steel', metal, 18); faucet(R, xc, ch, .085, tap, metal)
    if trap: R.pipe([(xc, ch - .14, zd), (xc, .56, zd), (xc, .56, .005)], .019, 'steel', metal, n=14, bend=.05); R.lathe((xc, .60, zd), (0, 1, 0), [(.026, -.075), (.036, -.07), (.036, .03), (.030, .04), (.021, .045)], 'steel', metal, 22); R.lathe((xc, .56, .002), (0, 0, 1), [(.04, 0), (.04, .004), (.022, .012)], 'steel', metal, 22); [(R.pipe([(xc + q * .10, .52, .012), (xc + q * .10, .52, .06), (xc + q * .10, .70, .06), (xc + q * .015, ch - .04, .085)], .005, 'steel', n=8, bend=.03), R.cyl((xc + q * .10, .52, 0), (xc + q * .10, .52, .03), .014, 'steel', n=12)) for q in (-1, 1)]
    w = R.M @ V((xc, ch - .139, zd)); t = R.M @ V((xc, ch + .158, .085 + .168)); R.A.setdefault('tub', []).append([round(q, 3) for q in (w.x, w.y, w.z, t.y, t.z)])
def faucet(R, x, y, z, kind='neck', metal=WHITE):
    if kind == 'neck': R.lathe((x, y, z), (0, 1, 0), [(.030, 0), (.030, .004), (.027, .008), (.019, .010), (.019, .05), (.0165, .054)], 'steel', metal, 24); R.pipe([(x, y + .05, z), (x, y + .235, z), (x, y + .235, z + .155), (x, y + .175, z + .165)], .0155, 'steel', metal, n=16, bend=.075, k=10); R.lathe((x, y + .178, z + .1645), (0, -1, .16), [(.0155, 0), (.018, .002), (.018, .02), (.015, .022), (.013, .018), (0, .018)], 'steel', metal, 18); R.cyl((x, y + .03, z + .018), (x, y + .03, z + .0215), .007, 'rubber', BLACK, n=12, e=.001)
    else:                                                # two cross handles and a low spout
        R.lathe((x, y, z), (0, 1, 0), [(.028, 0), (.028, .005), (.020, .010), (.018, .06), (.021, .07), (.015, .082), (0, .085)], 'steel', metal, 22); R.pipe([(x, y + .045, z), (x, y + .085, z + .06), (x, y + .075, z + .155), (x, y + .045, z + .165)], .013, 'steel', metal, n=14, bend=.05)
        for q in (-1, 1):
            X = x + q * .10; R.lathe((X, y, z), (0, 1, 0), [(.026, 0), (.026, .005), (.016, .010), (.014, .045), (.017, .05), (.017, .062), (0, .066)], 'steel', metal, 20); [R.pipe([(X, y + .055, z), (X + math.cos(t) * .034, y + .055, z + math.sin(t) * .034)], .0055, 'steel', metal, n=8) for t in [k * pi / 2 + .5 for k in range(4)]]; R.cyl((X, y + .066, z), (X, y + .068, z), .009, 'ceramic', (.75, .1, .06) if q < 0 else (.1, .3, .7), n=12, e=.0005)
def cabin_leaf(R, name, x0, x1, z, y0, y1, tint, n=None, sgn='free', metal=WHITE, out=-1):
    """a door hinged at x0, drawn shut; out: the side people come from"""
    c, w = (x0 + x1) / 2, x1 - x0 - .012; R.piece = name; R.A['pieces'][name] = [round(x0, 3), 0, z]; R.box((c, (y0 + y1) / 2, z), (w, y1 - y0, .026), 'paint', tint, .004)
    for y in (y0 + .25, (y0 + y1) / 2, y1 - .25): R.cyl((x0 + .004, y - .04, z + out * .018), (x0 + .004, y + .04, z + out * .018), .009, 'steel', metal, n=12); R.box((x0 + .035, y, z + out * .0135), (.05, .06, .003), 'steel', metal, .001)
    hx = x1 - .07
    for q in (-1, 1): R.lathe((hx, 1.02, z + q * .013), (0, 0, q), [(.024, 0), (.024, .006), (.011, .009), (.010, .034), (.018, .040), (.018, .052), (.012, .056)], 'steel', metal, 20); R.box((hx, 1.12, z + q * .0155), (.045, .045, .006), 'steel', metal, .003)
    R.box((c, y0 + .10, z + out * .0135), (w - .06, .16, .003), 'steel', metal, .001)
    if sgn: R.sign(sgn, (hx, 1.17, z + out * .013), (0, 0, out), w=.07)
    if n: R.sign(n, (c, y1 - .16, z + out * .013), (0, 0, out), w=.12, tint=(1.6, 1.6, 1.5))
    R.piece = ''; R.A.setdefault('stalls', []).append([round(x0, 3), round(x1, 3), z, int(sgn == 'busy'), round(c, 3)])
def dryer(R, x, y, z, yaw=0., metal=WHITE):
    with put(R, x, y, z, yaw): R.loft([[(sx * w, k, q) for sx, q in ((-1, 0), (-1, d - .02), (-.93, d - .004), (-.8, d), (.8, d), (.93, d - .004), (1, d - .02), (1, 0))] for k, w, d in ((-.16, .110, .10), (-.155, .125, .125), (0, .135, .160), (.12, .135, .165), (.155, .128, .15), (.165, .115, .12))], 'steel', metal); R.box((0, -.160, .085), (.15, .012, .045), 'rubber', BLACK, .003); R.cyl((0, .045, .160), (0, .045, .1665), .016, 'plastic', BLACK, n=18); R.box((.07, .085, .1645), (.018, .006, .004), 'glow', r=0)
def towels_box(R, x, y, z, yaw=0., metal=WHITE):
    with put(R, x, y, z, yaw): R.box((0, 0, .06), (.29, .36, .12), 'steel', metal, .010); R.box((0, -.172, .062), (.20, .010, .05), 'rubber', BLACK, .002); R.add([(-.10, -.17, .055), (.10, -.17, .055), (.10, -.245, .075), (-.10, -.24, .072), (0, -.255, .085)], [[0, 1, 2, 4, 3], [3, 4, 2, 1, 0]], 'cloth', (1.15, 1.12, 1.02)); R.sign('push', (0, -.12, .12), (0, 0, 1))
def bin_(R, x, z, r=.155, h=.62, tint=WHITE, mat='steel', full=6, seed=0):
    bucket(R, x, 0, z, r, h, mat, tint, False, n=32); [crumple(R, (x + RN.uniform(-.06, .06), h - .11 + .03 * (i % 3), z + RN.uniform(-.06, .06)), .055, i + seed) for i in range(full)]; p = R.M @ V((x, 0, z)); R.A['posts'].append([round(p.x, 3), round(p.z, 3), r])
