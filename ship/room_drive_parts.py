"""Machine-room parts shared by the coil, field, flywheel, decoy and black box rooms: linings, rings, flanges, gauges, desks, rails, things people leave."""
from room_kit import *
import random
COPPER, BRASS, YEL, RED, BLUE = (.95, .42, .20), (.92, .68, .30), (.80, .50, .03), (.55, .035, .02), (.06, .16, .34)
RN = random.Random(11)
_box, _cyl = Room.box, Room.cyl                          # small things need fewer faces
def _b(R, c, d, mat, tint=WHITE, r=.004, rot=None, seg=2, skip=()): _box(R, c, d, mat, tint, r if min(d) > .007 else 0, rot, 1 if max(d) < .16 or min(d) < .03 else seg, skip)
def _c(R, a, b, r, mat, tint=WHITE, n=20, e=.003, r1=None):
    if r < .013: a, b = V(a), V(b); R.lathe(a, b - a, [(r, 0), (r1 or r, (b - a).length)], mat, tint, min(n, 8))
    else: _cyl(R, a, b, r, mat, tint, n, e, r1)
Room.box, Room.cyl = _b, _c

def rotm(ax, up=(0, 1, 0)):                              # columns: along, up-ish, side
    a = V(ax).normalized(); u = V(up); u = (u - a * u.dot(a)); u = u.normalized() if u.length > 1e-4 else a.orthogonal().normalized(); return a, u, a.cross(u)
def frame(ax, up=(0, 1, 0)): a, u, w = rotm(ax, up); return Matrix((a, u, w)).transposed()
def solid(R, rings, mat, tint=WHITE, wrap=False):
    """closed sections joined up; skin always faces out. wrap: the last joins the first"""
    n, m = len(rings[0]), len(rings); vs = [V(p) for r in rings for p in r]; fs = [[i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j] for i in range(m if wrap else m - 1) for j in range(n)]
    if not wrap: fs += [list(range(n))[::-1], [(m - 1) * n + j for j in range(n)]]
    o = vs[0]; s = sum((vs[f[0]] - o).dot((vs[f[i]] - o).cross(vs[f[i + 1]] - o)) for f in fs for i in range(1, len(f) - 1)); R.add(vs, [f[::-1] for f in fs] if s < 0 else fs, mat, tint)
def ring(R, c, ax, prof, mat, tint=WHITE, a0=0., a1=360., n=64, up=(0, 1, 0)):
    """prof: closed outline of (radius, distance along ax), swept about ax"""
    c = V(c); a, u, w = rotm(ax, up); full = abs(a1 - a0) > 359.9; k = n if full else n + 1; T = [math.radians(a0 + (a1 - a0) * i / n) for i in range(k)]; solid(R, [[c + (u * math.cos(t) + w * math.sin(t)) * r + a * h for r, h in prof] for t in T], mat, tint, full)
def rr(r0, r1, h0, h1, e=.01): return [(r0 + e, h0), (r1 - e, h0), (r1, h0 + e), (r1, h1 - e), (r1 - e, h1), (r0 + e, h1), (r0, h1 - e), (r0, h0 + e)]
def tube(r, s, n=14): return [(r + math.cos(t) * s, math.sin(t) * s) for t in (i * 2 * pi / n for i in range(n))]
def bolts(R, c, ax, r, n, size=.012, h=.012, a0=0., mat='steel', tint=WHITE):
    c = V(c); a, u, w = rotm(ax)
    for i in range(n): t = math.radians(a0) + i * 2 * pi / n; p = c + (u * math.cos(t) + w * math.sin(t)) * r; R.lathe(p, a, [(size, 0), (size, h * .8), (size * .8, h)], mat, tint, 6); 
def flange(R, c, ax, r, t=.02, n=8, mat='steel', tint=WHITE): R.lathe(c, ax, [(r + .034, 0), (r + .038, .003), (r + .038, t - .003), (r + .034, t)], mat, tint, 28); bolts(R, V(c) + V(ax).normalized() * t, ax, r + .021, n, .008, .009)
def line(R, pts, r, mat='paint', tint=GREY, bend=None, clamps=0, fl=True, n=16):
    R.pipe(pts, r, mat, tint, n=n, bend=bend or r * 3.2)
    if fl:
        for p, q in ((pts[0], pts[1]), (pts[-1], pts[-2])): d = (V(q) - V(p)).normalized(); flange(R, V(p), d, r, .018, 6)
def clip(R, p, ax, r, wall): p = V(p); a = V(ax).normalized(); w = V(wall); R.box((p + w) / 2, tuple(abs(q) + .02 for q in (w - p)) if True else 0, 'steel', r=.002); ring(R, p, a, rr(r, r + .006, -.015, .015, .002), 'steel', n=18)
def wheel(R, c, ax, r=.09, tint=RED): c = V(c); a, u, w = rotm(ax); ring(R, c, a, tube(r, .009, 8), 'paint', tint, n=26); R.lathe(c, a, [(.018, -.012), (.02, 0), (.014, .012)], 'steel', n=14); [R.pipe([c, c + (u * math.cos(t) + w * math.sin(t)) * r], .006, 'paint', tint, n=8) for t in (0, 2.09, 4.19)]
def valve(R, c, ax, up, r=.05, tint=RED): c = V(c); a = V(ax).normalized(); up = V(up).normalized(); R.lathe(c - a * .12, a, [(r + .03, 0), (r + .03, .018), (r + .004, .02), (r + .02, .08), (r + .024, .12), (r + .02, .16), (r + .004, .22), (r + .03, .222), (r + .03, .24)], 'paint', (.12, .13, .14), 22); R.cyl(c, c + up * (r + .11), .017, 'steel', n=12); R.lathe(c + up * (r + .015), up, [(.034, 0), (.034, .02), (.02, .03)], 'steel', n=6); wheel(R, c + up * (r + .115), up, .085, tint)
def gauge(R, c, n, r=.055, at=.35, red=.78):
    c = V(c); a, u, w = rotm(n); w = -w; R.lathe(c, a, [(r * .9, -.03), (r, -.028), (r, .010), (r * .96, .014), (r * .88, .014), (r * .88, .006), (0, .006)], 'steel', n=30); R.lathe(c, a, [(r * .87, .006), (r * .87, .0075), (0, .0076)], 'plastic', (1.1, 1.1, 1.06), 30)
    for i in range(21):
        k = i / 20; t = math.radians(225 - 270 * k); d = w * math.cos(t) + u * math.sin(t); L = .22 if i % 5 == 0 else .12; R.box(c + a * .008 + d * r * (.80 - L / 2), (r * L, .001, r * .045), 'paint', (RED if k > red else BLACK), 0, frame(d, a))
    t = math.radians(225 - 270 * at); d = w * math.cos(t) + u * math.sin(t); R.box(c + a * .010 + d * r * .27, (r * .84, .0015, r * .05), 'paint', RED, 0, frame(d, a)); R.lathe(c + a * .008, a, [(r * .1, 0), (r * .1, .005), (r * .05, .007)], 'plastic', BLACK, 12)
def cables(R, path, k, r=.012, tints=None, spread=None, tie=1.1):
    """a tied bundle"""
    P = [V(p) for p in path]; tints = tints or [BLACK, (.09, .09, .1), (.5, .22, .03), BLACK, (.05, .12, .3)]; q = int(math.ceil(math.sqrt(k)))
    for i in range(k): o = V(((i % q - (q - 1) / 2), (i // q - (q - 1) / 2), (i % q - (q - 1) / 2))) * r * 1.95; R.pipe([p + V((o.x, o.y, o.z * .3 if abs((P[-1] - P[0]).z) > 1 else o.z)) + V((RN.uniform(-1, 1), RN.uniform(-1, 1), RN.uniform(-1, 1))) * r * .5 for p in P], r, 'rubber', tuple(c * 12 for c in tints[i % len(tints)]) if max(tints[i % len(tints)]) < .06 else tuple(c * 4 for c in tints[i % len(tints)]), n=8, bend=r * 7, k=5)
def panel_screws(R, c, w, h, n, ins=.035, r=.006):
    a, u, s = rotm(n); c = V(c)
    for q in (-1, 1):
        for p in (-1, 1): R.cyl(c + s * q * (w / 2 - ins) + u * p * (h / 2 - ins), c + s * q * (w / 2 - ins) + u * p * (h / 2 - ins) + a * .004, r, 'steel', n=8, e=.001)
def cabinet(R, c, n, w, h, d, tint=GREY, kind=0, seed=0):
    """standing against a wall; c: middle of its foot at the wall; n: where it looks. kind 0 breakers, 1 vents, 2 meters"""
    q = random.Random(seed); c = V(c); a, u, s = rotm(n); r3 = Matrix((s, u, a)).transposed(); at = lambda x, y, z: c + s * x + u * y + a * z; b = lambda x, y, z, dx, dy, dz, m='paint', t=tint, r=.004: R.box(at(x, y, z), (dx, dy, dz), m, t, r, r3)
    b(0, .05, d / 2 - .02, w - .04, .10, d - .06, 'paint', DARK); b(0, h / 2 + .05, d / 2, w, h - .10, d, r=.012); b(0, h / 2 + .06, d + .008, w - .05, h - .18, .018, r=.006); [R.cyl(at(-w / 2 + .03, y, d + .012), at(-w / 2 + .03, y + .09, d + .012), .010, 'steel', n=12) for y in (h * .2, h * .5, h * .8)]; b(w / 2 - .07, h * .52, d + .028, .03, .16, .022, 'steel', WHITE, .006); R.cyl(at(w / 2 - .07, h * .46, d + .038), at(w / 2 - .07, h * .46, d + .046), .009, 'steel', n=12)
    top = h - .16
    if kind == 0:
        for j in range(4):
            y = top - .14 - j * .17
            for i in range(int((w - .26) / .075)): x = -w / 2 + .11 + i * .075; b(x, y, d + .024, .058, .11, .016, 'plastic', DARK, .003); up = q.random() > .12; b(x, y + (.016 if up else -.016), d + .038, .016, .034, .022, 'plastic', (.7, .7, .66) if up else (.75, .2, .03), .003)
            b(-.03, y - .078, d + .02, w - .22, .018, .003, 'plastic', (.85, .84, .78), 0)
    if kind == 1:
        for j in range(16): b(-.02, top - .06 - j * .032, d + .022, w - .24, .008, .016, 'paint', tuple(k * .7 for k in tint), .002)
        for j in range(3): b(-.1 + j * .1, h * .38, d + .022, .05, .05, .012, 'plastic', DARK, .004); R.cyl(at(-.1 + j * .1, h * .38, d + .026), at(-.1 + j * .1, h * .38, d + .036), .015, 'plastic' if j else 'glow', ((.1, .5, .15), (.1, .5, .15), (.7, .05, .03))[j], n=14)
    if kind == 2:
        for j in range(2):
            for i in range(max(1, int((w - .2) / .17))): gauge(R, at(-w / 2 + .16 + i * .17, top - .12 - j * .17, d + .03), a, .062, q.uniform(.2, .7))
        for i in range(int((w - .24) / .09)): x = -w / 2 + .14 + i * .09; R.lathe(at(x, h * .56, d + .017), a, [(.028, 0), (.028, .006), (.019, .008), (.017, .03), (.012, .032)], 'plastic', DARK, 16); b(x, h * .56 + .012, d + .049, .003, .014, .003, 'plastic', WHITE, 0)
    return at, b
def desk(R, c, n, w=1.6, tint=GREY, seed=0, top=.92, kind='sys'):
    """a control desk seen from side n; c: middle of its foot"""
    q = random.Random(seed); c = V(c); a, u, s = rotm(n); r3 = Matrix((s, u, a)).transposed(); at = lambda x, y, z: c + s * x + u * y + a * z; sl = Matrix.Rotation(-.30, 3, 'X') if True else 0; r4 = r3 @ Matrix.Rotation(.32, 3, 'X')
    R.box(at(0, .06, 0), (w - .1, .12, .46), 'paint', DARK, .006, r3); R.box(at(0, .45, -.02), (w, .70, .56), 'paint', tint, .014, r3); R.box(at(0, .45, .264), (w - .1, .58, .012), 'paint', tuple(k * .8 for k in tint), .004, r3); panel_screws(R, at(0, .45, .27), w - .1, .58, a); pc = at(0, top - .03, .02); R.box(pc, (w + .04, .05, .70), 'paint', DARK, .014, r4); m = lambda x, z, y=0.: pc + r4 @ V((x, .027 + y, z))
    k = int((w - .2) / .05)
    for j in range(3):
        for i in range(k):
            if q.random() < .80: t = q.choice(((.75, .74, .68), (.75, .74, .68), (.12, .13, .14), (.62, .24, .03), (.1, .3, .5))); R.box(m(-w / 2 + .12 + i * .05, .05 + j * .055, .007), (.034, .016, .034), 'glow' if q.random() < .08 else 'plastic', t, .004, r4)
    for i in range(int(w / .24)): x = -w / 2 + .16 + i * .24; R.box(m(x, .262, .003), (.10, .010, .07), 'plastic', BLACK, .003, r4); R.box(m(x, .262 + q.uniform(-.02, .02), .02), (.03, .035, .014), 'plastic', (.7, .7, .66), .004, r4)
    e = m(0, -.20, 0); R.box(at(0, top + .10, -.30), (w - .06, .20, .10), 'paint', DARK, .01, r3)
    for i in range(max(1, int(w / .85))): x = (i - (max(1, int(w / .85)) - 1) / 2) * .82; f = (a + u * .25).normalized(); R.screen(at(x, top + .40, -.26), tuple(f), .70, .40, kind if i == 0 else 'log', tuple((u - f * u.dot(f)).normalized())); R.cyl(at(x, top + .05, -.31), at(x, top + .3, -.31), .022, 'steel', n=14)
    return at, m
def rail(R, pts, h=1.05, tint=YEL, closed=False, gap=1.15, toe=True):
    P = [V(p) for p in pts]; P = P + [P[0]] if closed else P
    for y in (h, h * .52): 
        for a, b in zip(P, P[1:]): R.cyl(a + V((0, y, 0)), b + V((0, y, 0)), .021 if y == h else .014, 'paint', tint, 14)
    for a, b in zip(P, P[1:]):
        L = (b - a).length; k = max(1, round(L / gap)); d = (b - a) / L
        for i in range(k + 1):
            if i == k and b is not P[-1]: continue
            p = a + d * L * i / k; R.cyl(p, p + V((0, h, 0)), .019, 'paint', tint, 14); R.lathe(p, (0, 1, 0), [(.05, 0), (.05, .007), (.024, .009)], 'steel', n=16); bolts(R, p + V((0, .007, 0)), (0, 1, 0), .038, 4, .006, .006); R.lathe(p + V((0, h, 0)), (0, 1, 0), [(.022, -.02), (.025, 0), (.016, .022), (0, .026)], 'paint', tint, 12, caps=(True, False))
        if toe: R.box((a + b) / 2 + V((0, .06, 0)), (L, .10, .006), 'paint', tint, .001, frame(d))
def grate(R, x0, x1, z0, z1, y, tint=(.20, .21, .22), p=.05):
    for k in range(int((x1 - x0) / p) + 1): x = min(x1, x0 + k * p); R.quad((x, y, z0), (x, y, z1), (x, y - .03, z1), (x, y - .03, z0), 'steel', tint); R.quad((x + .005, y - .03, z0), (x + .005, y - .03, z1), (x + .005, y, z1), (x + .005, y, z0), 'steel', tint); R.quad((x, y, z0), (x, y, z1), (x + .005, y, z1), (x + .005, y, z0), 'steel', tint)
    for k in range(int((z1 - z0) / (p * 3)) + 1): z = min(z1, z0 + k * p * 3); R.box(((x0 + x1) / 2, y - .008, z), (x1 - x0, .012, .006), 'steel', tint, 0)
    for z in (z0, z1): R.box(((x0 + x1) / 2, y - .025, z), (x1 - x0, .05, .012), 'steel', tint, .002)
    for x in (x0, x1): R.box((x, y - .025, (z0 + z1) / 2), (.012, .05, z1 - z0), 'steel', tint, .002)
def mug(R, c, tint=(.35, .55, .62), a=0.): x, y, z = c; R.loft([[(x + math.cos(t) * r, y + h, z + math.sin(t) * r) for t in (i * pi / 12 for i in range(24))] for r, h in ((.036, 0), (.040, .004), (.041, .092), (.0375, .092), (.035, .012))], 'ceramic', tint); R.lathe((x, y + .07, z), (0, 1, 0), [(.037, 0), (0, .0005)], 'water', (.3, .12, .04), 20, caps=(False, False)); d = V((math.cos(a), 0, math.sin(a))); o = V(c); R.pipe([o + d * .038 + V((0, .078, 0)), o + d * .07 + V((0, .075, 0)), o + d * .068 + V((0, .03, 0)), o + d * .038 + V((0, .022, 0))], .0055, 'ceramic', tint, n=8, bend=.02)
def clipboard(R, c, yaw=0., n=4):
    M0 = R.M; R.M = M0 @ Matrix.Translation(c) @ Matrix.Rotation(math.radians(yaw), 4, 'Y'); R.box((0, .003, 0), (.23, .005, .32), 'plastic', (.35, .2, .09), .002)
    for i in range(n): R.box((RN.uniform(-.003, .003), .0065 + i * .0008, .008), (.205, .0006, .285), 'cloth', (1.15, 1.13, 1.08), 0)
    for i in range(9): R.box((-.01 - (i % 3) * .008, .0105, -.09 + i * .024), (.16 - (i % 3) * .016, .0004, .004), 'plastic', (.2, .22, .3), 0)
    R.box((0, .013, -.145), (.10, .010, .022), 'steel', r=.003); R.pipe([(-.05, .018, -.15), (.05, .018, -.15)], .003, 'steel', n=8); R.cyl((.08, .014, -.06), (.095, .014, .08), .004, 'plastic', (.05, .12, .4), 8); R.M = M0
def toolbox(R, c, yaw=0., tint=RED, open=True):
    M0 = R.M; R.M = M0 @ Matrix.Translation(c) @ Matrix.Rotation(math.radians(yaw), 4, 'Y'); w, d, h = .46, .22, .20
    for q in (-1, 1): R.box((0, h / 2, q * d / 2), (w, h, .006), 'paint', tint, .002); R.box((q * w / 2, h / 2, 0), (.006, h, d), 'paint', tint, .002)
    R.box((0, .006, 0), (w, .008, d), 'paint', tint, .002); R.box((0, h + .055, -d / 2 - .055), (w, .008, d), 'paint', tint, .003, Matrix.Rotation(-1.15, 3, 'X')); R.pipe([(-.10, h + .06, -d / 2 - .09), (-.10, h + .06, -d / 2 - .13), (.10, h + .06, -d / 2 - .13), (.10, h + .06, -d / 2 - .09)], .008, 'steel', n=8, bend=.02); R.box((0, h - .05, 0), (w - .02, .004, d - .02), 'steel', r=0)
    for i, (l, r) in enumerate(((.26, .009), (.22, .007), (.3, .010), (.19, .008), (.25, .006))): z = -.08 + i * .037; x = RN.uniform(-.05, .05); R.cyl((x - l / 2, h - .038, z), (x + l * .1, h - .038, z), r, 'steel', n=8); R.cyl((x + l * .1, h - .038, z), (x + l / 2, h - .038, z), r * 1.5, 'plastic', ((.7, .1, .03), (.75, .5, .03), (.05, .2, .5), (.1, .1, .1), (.1, .4, .15))[i], 10)
    R.M = M0
def wrench(R, c, yaw=0., L=.28): 
    M0 = R.M; R.M = M0 @ Matrix.Translation(c) @ Matrix.Rotation(math.radians(yaw), 4, 'Y'); R.box((0, .006, 0), (L, .008, .022), 'steel', r=.003); ring(R, (L / 2 + .016, .006, 0), (0, 1, 0), rr(.012, .026, -.006, .006, .002), 'steel', n=20); ring(R, (-L / 2 - .018, .006, 0), (0, 1, 0), rr(.013, .030, -.006, .006, .002), 'steel', a0=-60, a1=240, n=20, up=(-1, 0, 0)); R.M = M0
def stool(R, c, tint=(.12, .12, .13), h=.62):
    x, y, z = c; R.lathe((x, y + h, z), (0, 1, 0), [(.15, 0), (.175, .01), (.18, .035), (.165, .055), (0, .062)], 'rubber', (3, 2.2, 1.6), 30, caps=(True, False)); R.lathe((x, y + h - .02, z), (0, 1, 0), [(.12, 0), (.13, .004), (.13, .02)], 'steel', n=24); R.cyl((x, y + .1, z), (x, y + h - .02, z), .022, 'steel', n=16); R.cyl((x, y + .1, z), (x, y + .33, z), .034, 'paint', tint, 16)
    for i in range(5): t = i * 2 * pi / 5 + .3; d = V((math.cos(t), 0, math.sin(t))); p = V((x, y, z)); R.pipe([p + V((0, .11, 0)), p + d * .12 + V((0, .10, 0)), p + d * .24 + V((0, .06, 0))], .016, 'paint', tint, n=10, bend=.06); R.lathe(p + d * .24 + V((0, .028, 0)) - V((-d.z, 0, d.x)) * .012, (-d.z, 0, d.x), [(.024, 0), (.028, .003), (.028, .021), (.024, .024)], 'rubber', WHITE, 14)
    ring(R, (x, y + .24, z), (0, 1, 0), tube(.17, .009, 8), 'steel', n=30); [R.cyl((x, y + .24, z), (x + .17 * math.cos(t), y + .24, z + .17 * math.sin(t)), .007, 'steel', n=8) for t in (0, 2.09, 4.19)]
def extinguisher(R, c, n):
    c = V(c); a = V(n); o = c + a * .10; R.lathe(o, (0, 1, 0), [(.072, 0), (.076, .006), (.076, .42), (.06, .47), (.022, .50), (.022, .53)], 'paint', (.62, .05, .025), 26); R.box(o + V((0, .555, 0)), (.03, .05, .05), 'steel', r=.005); s = a.cross(V((0, 1, 0))); R.pipe([o + V((0, .54, 0)), o + s * .09 + V((0, .53, 0)), o + s * .09 + V((0, .16, 0))], .009, 'rubber', (2, 2, 2), n=8, bend=.05); R.box(o + V((0, .28, 0)) + a * .076, (.07, .12, .07), 'cloth', (1.1, 1.05, .9), .02)
    for y in (.14, .38): ring(R, o + V((0, y, 0)), (0, 1, 0), rr(.076, .080, -.012, .012, .002), 'steel', n=24); R.box(c + a * .012 + V((0, y, 0)), (.06, .03, .06), 'steel', r=.003)
def beacon(R, p):
    x, y, z = p; R.lathe((x, y, z), (0, -1, 0), [(.075, 0), (.075, .05), (.060, .055)], 'paint', DARK, 24); R.lathe((x, y - .052, z), (0, -1, 0), [(.050, 0), (.050, .05), (.038, .078), (0, .086)], 'red', WHITE, 20); [R.cyl((x + .062 * math.cos(t), y - .05, z + .062 * math.sin(t)), (x + .062 * math.cos(t), y - .14, z + .062 * math.sin(t)), .004, 'steel', n=6) for t in [i * pi / 3 for i in range(6)]]; ring(R, (x, y - .14, z), (0, 1, 0), tube(.062, .004, 6), 'steel', n=20); R.A['beacons'].append([x, y - .15, z])
def lining(R, a, b, H, lo, hi, acc, holes=(), w0=1.2, mat='paint', split=1.0, screws=True, strip=True, skip=None):
    """panels a hand's breadth apart round the room; holes: (from, to, high) along the wall"""
    a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); rot = Matrix((d, V((0, 1, 0)), n)).transposed(); k = max(1, round(L / w0)); w = L / k
    R.wall((a.x, a.z), (b.x, b.z), 0, H, 'rubber', BLACK, [(h[0], h[1], 0, h[2]) for h in holes], cut=2.4); up = split + 1.55
    for i in range(k):
        for y0, y1, t in ((.12, split - .06, lo), (split + .06, min(up, H - .06), hi), (up + .03, H - .02, hi)):
            if y1 - y0 < .1: continue
            seg = [(i * w + .007, (i + 1) * w - .007)]
            for h in holes:
                if y0 < h[2] + .09: seg = [q for s in seg for q in ((s[0], min(s[1], h[0] - .1)), (max(s[0], h[1] + .1), s[1])) if q[1] - q[0] > .05]
            for s0, s1 in seg:
                m = a + d * (s0 + s1) / 2; R.box(m + V((0, (y0 + y1) / 2, 0)) + n * .014, (s1 - s0, y1 - y0 - .012, .028), mat, tuple(q * RN.uniform(.93, 1.05) for q in t), .007, rot)
                if screws and s1 - s0 > .4: [R.cyl(a + d * x + V((0, y, 0)) + n * .028, a + d * x + V((0, y, 0)) + n * .032, .0075, 'steel', n=8, e=.001) for x in (s0 + .06, s1 - .06) for y in (y0 + .07, y1 - .07)]
    cuts = [0, *[q for h in holes for q in (h[0] - .1, h[1] + .1)], L]
    for s0, s1 in zip(cuts[::2], cuts[1::2]):
        if s1 - s0 < .1: continue
        m = a + d * (s0 + s1) / 2; R.box(m + V((0, split, 0)) + n * .018, (s1 - s0, .10, .026), 'paint', acc, .005, rot); R.box(m + V((0, .06, 0)) + n * .012, (s1 - s0, .12, .024), 'steel', r=.004, rot=rot)
        if strip and s1 - s0 > .6: R.lamp(a + d * (s0 + .2) + V((0, .135, 0)) + n * .030, a + d * (s1 - .2) + V((0, .135, 0)) + n * .030, n, .018, 'red', False)
def shell(R, X0, X1, Z1, H, dw, dh, lo, hi, acc, floor='rubber', ftint=WHITE, ceil=True, frames=(), fc=DARK, holes=(), pits=(), leaf=IVORY, split=1.0, **k):
    """walls, floor with pits (x0, x1, z0, z1, depth) and the door in the wall z = 0"""
    lining(R, (X0, 0), (X1, 0), H, lo, hi, acc, [(-X0 - dw / 2, -X0 + dw / 2, dh)], split=split, **k); lining(R, (X1, 0), (X1, Z1), H, lo, hi, acc, split=split, **k); lining(R, (X1, Z1), (X0, Z1), H, lo, hi, acc, split=split, **k); lining(R, (X0, Z1), (X0, 0), H, lo, hi, acc, split=split, **k)
    xs = sorted({X0, X1, *[p for q in pits for p in q[:2]]}); zs = sorted({0, Z1, *[p for q in pits for p in q[2:4]]})
    for a, b in zip(xs, xs[1:]):
        for c, e in zip(zs, zs[1:]):
            if not any(q[0] < (a + b) / 2 < q[1] and q[2] < (c + e) / 2 < q[3] for q in pits): R.deck(a, b, c, e, 0, floor, tint=ftint, cut=2.4)
    for x0, x1, z0, z1, dp in pits:
        R.deck(x0, x1, z0, z1, -dp, 'paint', tint=(.12, .125, .13)); R.wall((x0, z0), (x1, z0), -dp, 0, 'paint', (.2, .21, .22)); R.wall((x1, z0), (x1, z1), -dp, 0, 'paint', (.2, .21, .22)); R.wall((x1, z1), (x0, z1), -dp, 0, 'paint', (.2, .21, .22)); R.wall((x0, z1), (x0, z0), -dp, 0, 'paint', (.2, .21, .22))
        for z in (z0, z1): R.box(((x0 + x1) / 2, .004, z), (x1 - x0 + .1, .012, .10), 'steel', r=.002)
        for x in (x0, x1): R.box((x, .004, (z0 + z1) / 2), (.10, .012, z1 - z0 + .1), 'steel', r=.002)
    if ceil: R.deck(X0, X1, 0, Z1, H, 'panel', up=False, cut=2.4, tint=ceil if isinstance(ceil, tuple) else WHITE)
    for x in frames:
        R.box((x, H - .14, Z1 / 2), (.24, .28, Z1), 'paint', fc, .014); R.box((x, H - .285, Z1 / 2), (.34, .025, Z1), 'paint', fc, .006)
        for z, s in ((.09, 1), (Z1 - .09, -1)):
            lo_ = dh + .10 if s > 0 and abs(x) < dw / 2 + .2 else 0          # above the door it ends on the lintel
            R.box((x, (H + lo_) / 2, z), (.24, H - lo_, .18), 'paint', fc, .014); lo_ or R.box((x, 1.55, z + s * .0905), (.06, .9, .002), 'paint', acc, 0); R.box((x, H - .5, z + s * .30), (.03, .5, .5), 'paint', fc, .003, Matrix.Rotation(s * pi / 4, 3, 'X')); [R.cyl((x + q * .085, y, z + s * .09), (x + q * .085, y, z + s * .10), .012, 'steel', n=6, e=.002) for q in (-1, 1) for y in (.25, .7, 1.2, 1.9, 2.5, 3.1, 3.7) if lo_ < y < H - .4]
    for q in (-1, 1): R.box((q * (dw / 2 + .04), dh / 2, -.12), (.08, dh, .40), 'steel', r=.008)
    R.box((0, dh + .04, -.12), (dw + .16, .08, .40), 'steel', r=.008); R.box((0, -.008, -.12), (dw, .024, .40), 'steel', r=.003); [R.cyl((q * (dw / 2 + .04), y, .08), (q * (dw / 2 + .04), y, .088), .012, 'steel', n=6, e=.002) for q in (-1, 1) for y in (.2, .7, 1.2, 1.7, 2.05)]
    R.piece = 'Slide'; R.A['pieces']['Slide'] = [0, 0, -.16]; R.box((0, dh / 2, -.16), (dw + .05, dh - .012, .06), 'paint', leaf, .008)
    for s in (-1, 1): z = -.16 + s * .031; R.box((0, .17, z), (dw - .08, .26, .005), 'steel', r=.001); R.box((0, 1.02, z), (dw + .04, .10, .002), 'paint', acc, 0); R.box((0, 1.5, z), (.36, .50, .008), 'steel', r=.002); R.box((0, 1.5, z + s * .003), (.30, .44, .008), 'plastic', (.05, .07, .09), .002); R.box((dw * .36, 1.15, z + s * .012), (.05, .24, .022), 'steel', r=.006)
    R.piece = ''; R.A['slides'] = [dict(piece='Slide', axis='x', c=0, t=-.16, w=dw)]; R.floor(X0, X1, 0, Z1); R.floor(-dw / 2, dw / 2, -.5, .3)
def overhead(R, X0, X1, z, y, H, tints=((.10, .30, .17), (.50, .09, .05), DARK), step=1.9, rs=(.055, .04, .03, .02), axis='x'):
    """pipes and a cable tray along the ceiling"""
    o = 0; P = (lambda t, h, s: (t, h, z + s)) if axis == 'x' else (lambda t, h, s: (z + s, h, t)); ax = (1, 0, 0) if axis == 'x' else (0, 0, 1); S = (lambda a, b, c: (a, b, c)) if axis == 'x' else (lambda a, b, c: (c, b, a))
    for i, r in enumerate(rs):
        o += r; t = tints[i] if i < len(tints) else WHITE; R.cyl(P(X0, y, o), P(X1, y, o), r, 'paint' if i < len(tints) else 'steel', t, 18); x = X0 + 1.1 + i * .3
        while x < X1 - .5: R.lathe(P(x, y, o), ax, [(r, -.05), (r + .011, -.048), (r + .011, -.012), (r + .002, -.01), (r + .002, .01), (r + .011, .012), (r + .011, .048), (r, .05)], 'steel', n=18, caps=(False, False)); x += 3.1
        o += r + .035
    w = o; x = X0 + .6
    while x < X1 - .2: R.box(P(x, y + .085, w / 2), S(.04, .022, w + .30), 'steel', r=.003); [R.cyl(P(x, y + .08, q), P(x, H, q), .006, 'steel', n=6) for q in (-.03, w + .12)]; x += step
    for q in (w + .02, w + .30): R.box(P((X0 + X1) / 2, y + .06, q), S(X1 - X0, .06, .006), 'steel', r=.001)
    for i in range(9): r = RN.choice((.009, .012, .015)); s = w + .05 + i * .028; R.pipe([P(X0 + (X1 - X0) * k / 9, y + .05 + r + RN.uniform(0, .012), s + RN.uniform(-.006, .006)) for k in range(10)], r, 'rubber', RN.choice(((2, 2, 2), (2.5, 2.5, 2.6), (9, 3.5, .8), (1, 3, 7))), n=7, bend=.2, k=2)
def lights(R, L, H, w=.13, d=.05):
    for x0, z0, x1, z1 in L: a, b = V((x0, H - d, z0)), V((x1, H - d, z1)); m = (a + b) / 2; R.box(m + V((0, .022, 0)), (abs(x1 - x0) + w + .06, .04, abs(z1 - z0) + w + .06) if x1 == x0 or z1 == z0 else (.1, .04, .1), 'paint', GREY, .006); R.lamp(a, b, (0, -1, 0), w)
def eyes_of(x0, x1, z0, z1, n=22, seed=3): g = np.random.default_rng(seed); return [(g.uniform(x0, x1), h, g.uniform(z0, z1)) for h in (.5, 1.2, 1.66, 2.3) for _ in range(n)]
OUT = os.path.abspath(sys.argv[sys.argv.index('--') + 1]) if '--' in sys.argv else '.'
