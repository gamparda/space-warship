"""Things people live with, for the rooms where the crew sleeps: linings, beds, bedding, books, clothes, pictures. Used by room_captain, room_officers, room_crew1 and room_crew2.
Placing: R.M = at(x, y, z, yaw) and draw round the origin; yaw 90 turns local +z to world +x. R.M = I puts it back."""
from room_kit import *
import random
class Room(Room):
    """the kit's room, but parts get only as many sides as their size on the screen deserves; k: below 1 for rooms with a great many things"""
    k = 1.
    def n_(s, n, r): return max(5, min(n, round((7 + r * 260) * s.k)))
    def lathe(s, o, ax, prof, mat, tint=WHITE, n=24, sx=1., caps=(True, True)): super().lathe(o, ax, prof, mat, tint, s.n_(n, max(p[0] for p in prof)) if n > 8 else n, sx, caps)
    def cyl(s, a, b, r, mat, tint=WHITE, n=20, e=.003, r1=None):
        if r > .02 or r1: super().cyl(a, b, r, mat, tint, n, e, r1)
        else: super().pipe([a, b], r, mat, tint, s.n_(n, r))
    def pipe(s, pts, r, mat, tint=WHITE, n=14, bend=None, k=6, caps=True): super().pipe(pts, r, mat, tint, s.n_(n, r), bend, max(1, round(k * min(1, .45 + r * 20) * s.k)), caps)
    def box(s, c, d, mat, tint=WHITE, r=.004, rot=None, seg=2, skip=()): super().box(c, d, mat, tint, r if min(d) > (.018 if s.k > .8 else .029) and max(d) > .06 else 0, rot, seg if r > .015 and s.k > .8 else min(seg, 2) if r > .03 else 1, skip)
I = Matrix.Identity(4); PAPER = (1.05, 1.03, .96); BRASS = (1.25, .92, .42)
def at(x, y, z, yaw=0.): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Y')
def rx(a): return Matrix.Rotation(math.radians(a), 3, 'X')
def rz(a): return Matrix.Rotation(math.radians(a), 3, 'Z')
def ry(a): return Matrix.Rotation(math.radians(a), 3, 'Y')
def shade(t, k): return tuple(q * k for q in t)
class Put:                                               # with Put(R, x, y, z, yaw): nested placing
    def __init__(s, R, x, y, z, yaw=0.): s.R, s.T = R, at(x, y, z, yaw)
    def __enter__(s): s.old = s.R.M; s.R.M = s.old @ s.T
    def __exit__(s, *a): s.R.M = s.old
def screw(R, p, n, r=.006, tint=WHITE): p, n = V(p), V(n).normalized(); u = n.orthogonal().normalized(); w = n.cross(u); R.add([p + (u * math.cos(i * pi / 3) + w * math.sin(i * pi / 3)) * q + n * h for q, h in ((r, .0025),) for i in range(6)], [[0, 1, 2, 3, 4, 5]], 'steel', tint)
def skin(R, rings, mat, tint=WHITE, out=True, face=None):
    """open tube through closed rings; its outside (or inside) shows, or the side towards `face`"""
    n = len(rings[0]); vs = [V(p) for r in rings for p in r]; fs = []; s = 0
    for i in range(len(rings) - 1):
        c = sum((V(p) for p in rings[i]), V((0, 0, 0))) / n
        for j in range(n): f = [i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j]; fs.append(f); q = (vs[f[2]] - vs[f[0]]).cross(vs[f[3]] - vs[f[1]]); s += q.dot(V(face)) if face else q.dot((vs[f[0]] + vs[f[2]]) / 2 - c) * (1 if out else -1)
    R.add(vs, fs if s > 0 else [f[::-1] for f in fs], mat, tint)
def rr(w, h, r, z=0., n=5):                              # rounded rectangle round (0, h/2)
    return [(sx * (w / 2 - r) + r * math.cos(a), h / 2 + sy * (h / 2 - r) + r * math.sin(a), z) for sx, sy, a0 in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 1.5 * pi)) for a in (a0 + i * pi / 2 / n for i in range(n + 1))]
def grid(R, f, nu, nv, mat, tint=WHITE, up=(0, 1, 0)):
    nu, nv = max(2, round(nu * R.k)), max(2, round(nv * R.k))    # surface f(u, v), u and v from 0 to 1, that faces `up` on the whole
    P = [V(f(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]; F_ = [[j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i] for j in range(nv) for i in range(nu)]; s = sum((P[a[2]] - P[a[0]]).cross(P[a[3]] - P[a[1]]).dot(V(up)) for a in F_)
    R.add(P, F_ if s > 0 else [q[::-1] for q in F_], mat, tint)

# ------------------------------------------------------------------ the room itself
def lining(R, a, b, H, bands, holes=(), w=1.2, screws=True, seed=0):
    """panels on a dark wall from a to b (x, z; the room to the left of a->b as in Room.wall); bands: (y0, y1, tint, material, thickness); holes: (from, to, low, high) along it"""
    rn = random.Random(seed); a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); rot = Matrix((d, V((0, 1, 0)), n)).transposed(); k = max(1, round(L / w)); w = L / k; R.wall((a.x, a.z), (b.x, b.z), 0, H, 'rubber', BLACK, holes)
    for y0, y1, t, m, th in bands:
        for i in range(k if y1 - y0 > .2 else max(1, k // 2)):
            ww = w if y1 - y0 > .2 else L / max(1, k // 2); seg = [(i * ww + .005, (i + 1) * ww - .005)]
            for h in holes:
                if y0 < h[3] + .05 and y1 > h[2] - .05: seg = [q for s in seg for q in ((s[0], min(s[1], h[0] - .07)), (max(s[0], h[1] + .07), s[1])) if q[1] - q[0] > .04]
            for s0, s1 in seg:
                R.box(a + d * (s0 + s1) / 2 + V((0, (y0 + y1) / 2, 0)) + n * th / 2, (s1 - s0, y1 - y0 - .01, th), m, shade(t, rn.uniform(.93, 1.05)), min(.006, th * .4), rot=rot, seg=1)
                if screws and y1 - y0 > .5 and s1 - s0 > .4: [screw(R, a + d * x + V((0, y, 0)) + n * th, n, .007) for x in (s0 + .05, s1 - .05) for y in (y0 + .06, y1 - .06)]
def shell(R, X0, X1, Z1, H, bands, floor, ftint=WHITE, door=None, extra={}, w=1.2, screws=True):
    """walls, floor, ceiling and the entrance at x = 0 in the wall z = 0; extra: more holes per wall 'near', 'right', 'far', 'left'"""
    dw = .5; lining(R, (X0, 0), (X1, 0), H, bands, [(-X0 - dw, -X0 + dw, 0, 2.1), *extra.get('near', [])], w, screws, 1); lining(R, (X1, 0), (X1, Z1), H, bands, extra.get('right', []), w, screws, 2); lining(R, (X1, Z1), (X0, Z1), H, bands, extra.get('far', []), w, screws, 3); lining(R, (X0, Z1), (X0, 0), H, bands, extra.get('left', []), w, screws, 4)
    R.box((0, (2.16 + H) / 2, .008), (1.13, H - 2.17, .016), bands[-2][3], bands[-2][2], .004)
    if floor: R.deck(X0, X1, 0, Z1, 0, floor, tint=ftint)
    R.deck(X0, X1, 0, Z1, H, 'panel', up=False); R.floor(X0, X1, 0, Z1); R.floor(-.5, .5, -.6, .2)
    for q in (-1, 1): R.box((q * .53, 1.05, -.06), (.06, 2.1, .30), 'steel', r=.006)
    R.box((0, 2.13, -.06), (1.12, .06, .30), 'steel', r=.006); R.box((0, -.012, -.06), (1., .03, .30), 'steel', r=.003)
    if door:                                             # the leaf slides along the wall
        R.piece = 'Door'; R.A['pieces']['Door'] = [0, 0, -.06]; R.A.setdefault('moves', []).append(dict(piece='Door', slide=[1.02, 0, 0])); R.box((0, 1.045, -.06), (1.05, 2.09, .05), 'paint', door, .008)
        for q in (-1, 1): R.box((0, .16, -.06 + q * .026), (.94, .24, .004), 'steel', r=.001); R.box((0, 1.42, -.06 + q * .027), (.34, .52, .006), 'steel', r=.002); R.box((0, 1.42, -.06 + q * .0285), (.29, .47, .006), 'plastic', (.05, .07, .09), .002); R.box((.36, 1.05, -.06 + q * .036), (.05, .22, .022), 'steel', r=.006)
        R.piece = ''
def emergency(R, X0, X1, Z1, y=.125, off=.03, near=True):  # a red line low round the room
    for a, b, n in (((X0 + .3, y, Z1 - off), (X1 - .3, y, Z1 - off), (0, 0, -1)), ((X0 + off, y, .3), (X0 + off, y, Z1 - .3), (1, 0, 0)), ((X1 - off, y, .3), (X1 - off, y, Z1 - .3), (-1, 0, 0))) + ((((X0 + .3, y, off), (-.65, y, off), (0, 0, 1)), ((.65, y, off), (X1 - .3, y, off), (0, 0, 1))) if near else ()): R.lamp(a, b, n, .016, 'red', False)
def beacon(R, x, y, z): R.lathe((x, y, z), (0, -1, 0), [(.07, -.05), (.07, 0), (.055, .004)], 'paint', DARK, 20); R.lathe((x, y - .004, z), (0, -1, 0), [(.048, 0), (.048, .05), (.036, .075), (0, .082)], 'red', WHITE, 18); R.A['beacons'].append([x, y - .1, z])
def pipes(R, a, b, L):                                   # L: (sideways, down, radius, material, tint); with clamps and couplings
    a, b = V(a), V(b); d = (b - a).normalized(); s = V((0, 1, 0)).cross(d); n = int((b - a).length / 1.7)
    for o, y, r, m, t in L:
        q = s * o + V((0, y, 0)); R.cyl(a + q, b + q, r, m, t, 14)
        for i in range(n + 1): p = a + q + d * (.4 + i * 1.7); R.lathe(p, d, [(r, -.05), (r + .010, -.048), (r + .010, -.012), (r + .002, -.01), (r + .002, .01), (r + .010, .012), (r + .010, .048), (r, .05)], 'steel', n=14, caps=(False, False)) if i % 2 else R.box(p, tuple(abs(k) for k in d * .03 + s * (r * 2 + .016) + V((0, r * 2 + .05, 0))), 'steel', r=.003)
def vent(R, c, n, w=.6, h=.3):
    c, n = V(c), V(n); u = V((0, 1, 0)) if abs(n.y) < .5 else V((0, 0, 1)); s = u.cross(n); rot = Matrix((s, u, n)).transposed(); R.box(c + n * .006, (w, h, .012), 'steel', r=.004, rot=rot); R.box(c + n * .0125, (w - .05, h - .05, .002), 'rubber', BLACK, 0, rot=rot)
    for i in range(int((h - .06) / .028)): R.box(c + n * .016 + u * (-h / 2 + .045 + i * .028), (w - .05, .018, .003), 'steel', r=0, rot=rot @ rx(35))
    for a in (-1, 1): [screw(R, c + n * .012 + s * a * (w / 2 - .013) + u * b * (h / 2 - .013), n, .006) for b in (-1, 1)]
def planks(R, x0, x1, z0, z1, y, tint, w=.14, L=1.8, seed=1, along='x'):
    """a floor of boards; the paint of each is a little different"""
    rn = random.Random(seed); A0, A1, B0, B1 = (x0, x1, z0, z1) if along == 'x' else (z0, z1, x0, x1); n = max(1, round((B1 - B0) / w)); w = (B1 - B0) / n
    for i in range(n):
        p = A0 - rn.random() * L
        while p < A1:
            a, b = max(p, A0), min(p + L, A1); p += L
            if b - a < .03: continue
            q0, q1, e = B0 + i * w + .001, B0 + (i + 1) * w - .001, .004; T = lambda u, v, h: (u, h, v) if along == 'x' else (v, h, u); P = [T(u, v, h) for o, h in ((.0008, y - .006), (e, y)) for u, v in ((a + o, q0 + o), (b - o, q0 + o), (b - o, q1 - o), (a + o, q1 - o))]; F_ = [[4, 5, 6, 7]] + [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)]
            R.add(P, [f[::-1] for f in F_] if along == 'x' else F_, 'paint', shade(tint, rn.uniform(.72, 1.22)), smooth=False)
def wood(R, c, d, tint, n=5, axis='y', face='z', seed=0, r=.004):
    """a board built of strips with their own grain colour; axis: the way the strips run"""
    rn = random.Random(seed + int(abs(c[0] * 77 + c[1] * 31 + c[2] * 53))); i = [k for k in 'xyz' if k not in (axis, face)][0]; i = 'xyz'.index(i); s = list(d); s[i] = d[i] / n
    for k in range(n): p = list(c); p[i] += (k - (n - 1) / 2) * s[i]; q = list(s); q[i] -= .0015; R.box(p, q, 'paint', shade(tint, rn.uniform(.75, 1.2)), 0)

# ------------------------------------------------------------------ cloth and bedding
def pillow(R, c, d=(.36, .11, .56), tint=(1.1, 1.09, 1.05), rot=None, seed=0):
    rn = random.Random(seed); rot = rot or ry(0); ph = rn.uniform(0, 6); rings = []
    N = 20 if R.k > .8 else 12; K = 6 if R.k > .8 else 4
    for i in range(2 * K + 1):
        t = -1 + i / K; k = max(.02, (1 - abs(t) ** 3.2)) ** .5; e = max(.02, (1 - abs(t) ** 2.4)) ** .8; r = []
        for j in range(N): a = j * 2 * pi / N; ca, sa = math.cos(a), math.sin(a); x = d[0] / 2 * (.86 + .14 * k) * abs(ca) ** .55 * math.copysign(1, ca) * min(1, k * 2.4); y = d[1] / 2 * e * (abs(sa) ** 1.1) * math.copysign(1, sa) * (1 + .10 * math.sin(t * 5 + ph + ca * 3)); r.append(V(c) + rot @ V((x, y, t * d[2] / 2)))
        rings.append(r)
    R.loft(rings, 'cloth', tint)
def bedding(R, L=1.95, W=.82, y=0., sheet=(1.0, .99, .95), cover=(.3, .4, .5), mess=.3, th=.13, seed=0, sleeper=False, pil=True, n=(26, 16)):
    """mattress, pillow and blanket; the head is at -x; y: underside. mess 0: made for inspection, 1: just left"""
    rn = random.Random(seed); R.box((0, y + th / 2, 0), (L, th, W), 'cloth', sheet, .035, seg=3); t = y + th; p = [rn.uniform(0, 6) for _ in range(6)]; x0 = -L / 2 + (.50 if mess < .75 else .80); twist = (mess - .3) * .22 if mess > .3 else 0
    def f(u, v):
        x = x0 + (L / 2 + .012 - x0) * u; s = (v - .5) * 2; a = (W / 2 + .11) * s; over = max(0, abs(a) - W / 2 - .006); z = math.copysign(min(abs(a), W / 2 + .012 + over * .12), s); h = t + .014 - over * 1.15
        h += (.003 + .020 * mess) * (math.sin(x * 9 + z * 6 + p[0]) * .5 + math.sin(z * 17 - x * 4 + p[1]) * .35 + math.sin(x * 23 + z * 13 + p[2]) * .22 + .6) * (1 if over < .02 else .3)
        if mess > .75: z += (1 - u) ** 2 * .16 * (1 - v); h += (1 - u) ** 6 * .07
        if sleeper: h += (.17 * math.exp(-((z - .03) / .17) ** 2) * (1 - .35 * u) + .05 * math.exp(-((x - .1) / .16) ** 2) * math.exp(-((z + .1) / .15) ** 2)) * (1 - .6 * max(0, u - .93) / .07)
        return x + twist * z * (1 - u), h, z
    grid(R, f, *n, 'cloth', cover)
    if mess < .75: R.box((x0 + .05, t + .022, 0), (.18, .018, W + .012), 'cloth', sheet, .008, seg=2)       # the sheet turned back over it
    if pil: pillow(R, (-L / 2 + .23, t + .045, rn.uniform(-.04, .04) * mess), (.34, .11, min(.62, W - .14)), sheet, ry(rn.uniform(-14, 14) * mess), seed)
    if sleeper: R.lathe((-L / 2 + .24, t + .125, .02), (0, 1, 0), [(.03, -.095), (.075, -.07), (.092, 0), (.080, .055), (.04, .085), (0, .092)], 'cloth', rn.choice(((.05, .035, .025), (.12, .07, .035), (.03, .03, .032))), 18, sx=1.15)
def folded(R, c, yaw=0., tint=WHITE, w=.30, d=.22, n=4, h=.012, seed=0):
    rn = random.Random(seed)
    with Put(R, *c, yaw):
        for i in range(n): o = rn.uniform(-.004, .004); R.box((o, h * (i + .5), -o), (w - i * .004, h * .97, d - i * .003), 'cloth', tint, h * .46, seg=2)
def curtain(R, a, b, y0, y1, tint, n=9, amp=.028, seed=0, two=True):
    """hangs between a and b (x, z) in n folds"""
    a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); d = b - a; s = V((-d.z, 0, d.x)).normalized(); ph = random.Random(seed).uniform(0, 6); f = lambda u, v, o=0.: a + d * u + s * (math.sin(u * n * 2 * pi + math.sin(v * 2.2 + ph) * .35) * amp * (.65 + .5 * v) + o) + V((0, y1 + (y0 - y1) * v + .006 * math.sin(u * 23 + ph) * v, 0)); grid(R, f, n * 8, 7, 'cloth', tint, s)
    if two: grid(R, lambda u, v: f(u, v, -.004), n * 8, 7, 'cloth', tint, -s)
def rings(R, a, b, y, n):                                # rail and hooks for it
    R.cyl((a[0], y + .03, a[1]), (b[0], y + .03, b[1]), .009, 'steel', n=10); [R.box((a[0] + (b[0] - a[0]) * (i + .25) / n, y + .012, a[1] + (b[1] - a[1]) * (i + .25) / n), (.006, .045, .006), 'plastic', WHITE, 0) for i in range(n)]
def hung(R, c, n, tint, w=.36, l=.72, seed=0, hook=True):
    """towel on a hook of the wall whose normal is n"""
    c, n = V(c), V(n); s = V((0, 1, 0)).cross(n); q = random.Random(seed); ph = q.uniform(0, 6)
    def f(u, v): u -= .5; k = .05 + .95 * min(1, (v * 1.25) ** .62); g = (math.cos(u * 21 + ph + v * .7) * .022 * (.5 + v * .6) + math.cos(u * 9 + ph) * .012) * (1 if v > .03 else .2); return c + n * (.045 + g) + s * u * w * k - V((0, v * l * (1 + .03 * math.cos(u * 5 + ph)) + abs(u) * .05 * (1 - v), 0))
    grid(R, f, 18, 9, 'cloth', tint, n)
    if hook: R.pipe([c, c + n * .045 - V((0, .004, 0)), c + n * .052 + V((0, .035, 0))], .005, 'steel', n=8, bend=.012, k=3)
def jacket(R, c, n, tint, trim=ORANGE, seed=0, long=.72):
    """uniform coat on a hanger; c: the hook; n: the way its front faces"""
    c, n = V(c), V(n); s = V((0, 1, 0)).cross(n); ph = random.Random(seed).uniform(0, 6); R.pipe([c + V((0, .03, 0)), c + V((0, -.03, 0)) + s * .012, c - V((0, .07, 0))], .0035, 'steel', n=6, bend=.02, k=3); c = c - V((0, .08, 0)); rg = []; NJ = 24 if R.k > .8 else 14
    for v, w, d in ((0, .055, .04), (.02, .10, .055), (.045, .19, .06), (.08, .225, .068), (.2, .215, .078), (.4, .205, .082), (.62, .215, .088), (1., .232, .095)): rg.append([c + s * math.cos(t) * w * (1 + .02 * math.sin(v * 9 + ph)) + n * math.sin(t) * d * (1 + .13 * math.cos(t * 7 + ph) * v) - V((0, v * long, 0)) for t in (i * 2 * pi / NJ for i in range(NJ))])
    R.loft(rg, 'cloth', tint)
    for q in (-1, 1):
        R.loft([[c + s * (q * x + math.cos(t) * r) + n * (math.sin(t) * r * .9 + z) - V((0, y, 0)) for t in (i * pi / 6 for i in range(12))] for x, y, r, z in ((.19, .05, .045, 0), (.225, .09, .056, 0), (.245, .25, .052, .006), (.25, .42, .047, .018), (.247, .58, .040, .03))], 'cloth', tint); p = c + s * q * .247 + n * .03 - V((0, .565, 0)); R.lathe(p, (0, -1, 0), [(.0415, 0), (.043, .003), (.043, .012), (.0415, .015)], 'cloth', trim, 12)
        R.box(c + s * q * .155 + n * .005 - V((0, .032, 0)), tuple(abs(k) for k in s * .09 + n * .045 + V((0, .012, 0))), 'cloth', trim, .004)
    for i in range(4): p = c + n * (.080 + i * .004) - V((0, .16 + i * .11, 0)); R.lathe(p, n, [(.009, 0), (.009, .003), (.006, .005)], 'steel', BRASS, 10)
def boots(R, c, yaw=0., tint=(1.5, 1.5, 1.5), h=.24, seed=0):
    rn = random.Random(seed); NB = 16 if R.k > .8 else 9
    for q in (-1, 1):
        with Put(R, c[0], c[1], c[2], yaw):
            with Put(R, q * .065, 0, rn.uniform(-.03, .03), rn.uniform(-9, 9)):
                el = lambda y, a, b, z: [(math.cos(t) * a, y, z + math.sin(t) * b) for t in (i * 2 * pi / NB for i in range(NB))]; R.loft([el(0, .044, .135, .03), el(.018, .047, .139, .03), el(.026, .043, .133, .03)], 'rubber', WHITE); R.loft([el(.026, .043, .13, .03), el(.055, .042, .12, .026), el(.085, .040, .088, -.004), el(.12, .042, .062, -.03), el(h, .045, .058, -.036), el(h + .004, .040, .052, -.036), el(h - .05, .034, .046, -.036)], 'cloth' if tint[0] < 1 else 'rubber', tint); [R.cyl((-.024, .072 + i * .027, .078 - i * .030 if i < 2 else .028), (.024, .072 + i * .027, .078 - i * .030 if i < 2 else .028), .0026, 'cloth', PAPER, n=5) for i in range(5 if R.k > .8 else 0)]

# ------------------------------------------------------------------ small things
def books(R, x0, x1, y, seed=0, h=(.17, .26), d=.17, full=.9, lean=True):
    """on a shelf along x; spines face +z at z = 0"""
    rn = random.Random(seed); C_ = ((.30, .06, .04), (.05, .10, .20), (.06, .17, .11), (.45, .33, .12), (.55, .52, .45), (.10, .09, .09), (.30, .14, .06), (.12, .22, .28)); x = x0; end = x0 + (x1 - x0) * full
    while x < end:
        w = rn.uniform(.014, .042); H_ = rn.uniform(*h); t = rn.choice(C_); dd = d * rn.uniform(.8, 1)
        if x + w > x1: break
        R.box((x + w / 2, y + H_ / 2, -dd / 2 - .008), (w - .001, H_, dd), 'cloth' if rn.random() < .35 else 'plastic', t, 0); [R.quad(*[(x + w / 2 + a * w * .4, y + H_ * k + b * .003, -.0066) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'paint', BRASS if rn.random() < .5 else PAPER) for k in ((.8, .72) if rn.random() < .6 else (.6,))]; x += w
    if lean and x + .1 < x1: R.box((x + .045, y + .105, -.09), (.022, .21, .15), 'plastic', rn.choice(C_), .003, rot=rz(16), seg=1)
def picture(R, c, n, w=.13, h=.09, seed=0, turn=0., frame=None, tape=True):
    """a photograph: border, sky, land, a sun, perhaps people; frame: colour of a wooden frame"""
    rn = random.Random(seed); c, n = V(c), V(n).normalized(); u = V((0, 1, 0)) if abs(n.y) < .9 else V((0, 0, -1)); s = u.cross(n); a = math.radians(turn); s, u = s * math.cos(a) + u * math.sin(a), u * math.cos(a) - s * math.sin(a); Q = lambda x0, y0, x1, y1, z, t, m='plastic': R.quad(*[c + s * x * w + u * y * h + n * z for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], m, t); o = .001
    if frame:
        rot = Matrix((s, u, n)).transposed(); R.box(c + n * .006, (w * 1.06, h * 1.06, .012), 'paint', shade(frame, .5), .002, rot=rot, seg=1); [R.box(c + s * k * (w / 2 + .012) + n * .010, (.024, h + .048, .020), 'paint', frame, .004, rot=rot) for k in (-1, 1)]; [R.box(c + u * k * (h / 2 + .012) + n * .010, (w, .024, .020), 'paint', frame, .004, rot=rot) for k in (-1, 1)]; o = .0125
    Q(-.5, -.5, .5, .5, o, PAPER, 'cloth'); z = o + .0008; hz = rn.uniform(-.2, .05); sky = rn.choice(((.25, .48, .75), (.75, .36, .14), (.03, .05, .12), (.45, .62, .72), (.62, .42, .40))); land = rn.choice(((.10, .24, .07), (.45, .33, .17), (.05, .20, .28), (.28, .28, .30), (.30, .10, .05))); Q(-.45, hz, .45, .43, z, sky); Q(-.45, -.43, .45, hz, z, land)
    P = [(-.45, hz), (-.45, hz + rn.uniform(.02, .2))] + [(-.45 + i * .18, hz + rn.uniform(.02, .24)) for i in range(1, 5)] + [(.45, hz + rn.uniform(.02, .2)), (.45, hz)]; R.add([c + s * x * w + u * y * h + n * (z + .0004) for x, y in P], [[0, 7, k + 1, k] if k else [0, 7, 6] for k in range(6, 7)] + [[0, k + 1, k] for k in range(1, 6)], 'plastic', shade(land, .55), smooth=False)
    k = min(w, h) * .07; R.lathe(c + s * w * rn.uniform(-.3, .3) + u * h * .28 + n * z, n, [(k, 0), (k, .0007), (0, .0008)], 'plastic', (1.1, 1., .75), 7)
    if rn.random() < .6:
        for i in range(rn.randint(1, 4)): x = rn.uniform(-.3, .3); t = rn.choice(((.55, .10, .06), (.75, .72, .62), (.08, .14, .3), (.62, .34, .06))); e = h * .33; Q(x - .035, -.43, x + .035, -.43 + e / h, z + .0009 + i * .0001, t); p = c + s * x * w + u * (-.43 * h + e + h * .035) + n * (z + .001); R.lathe(p, n, [(h * .045, 0), (h * .045, .0006), (0, .0007)], 'plastic', rn.choice(((.55, .34, .22), (.20, .11, .07), (.70, .47, .34))), 6)
    if tape and not frame: Q(-.12, .44, .12, .56, z + .0012, (.75, .70, .48))
def mug(R, c, tint=(.8, .3, .1), s=1., yaw=0.):
    x, y, z = c; R.lathe(c, (0, 1, 0), [(.032 * s, 0), (.036 * s, .003), (.039 * s, .09 * s), (.0365 * s, .092 * s), (.0335 * s, .012)], 'ceramic', tint, 20, caps=(True, False)); R.lathe((x, y + .06 * s, z), (0, 1, 0), [(.0355 * s, 0), (0, .0005)], 'water', (.6, .3, .12), 18, caps=(False, False)); a = math.radians(yaw); d = V((math.cos(a), 0, math.sin(a))); o = V(c); R.pipe([o + d * .037 * s + V((0, .075 * s, 0)), o + d * .066 * s + V((0, .073 * s, 0)), o + d * .064 * s + V((0, .03 * s, 0)), o + d * .036 * s + V((0, .025 * s, 0))], .005 * s, 'ceramic', tint, n=8, bend=.018, k=3)
def papers(R, c, n=5, seed=0, w=.21, h=.297):
    rn = random.Random(seed)
    for i in range(n):
        with Put(R, c[0] + rn.uniform(-.03, .03), c[1] + .001 + i * .0012, c[2] + rn.uniform(-.03, .03), rn.uniform(-16, 16)): R.quad((-w / 2, 0, h / 2), (w / 2, 0, h / 2), (w / 2, 0, -h / 2), (-w / 2, 0, -h / 2), 'cloth', PAPER); [R.quad((-w * .38, .0006, -h * .36 + k * h * .075 + .003), (-w * .38 + w * rn.uniform(.4, .76), .0006, -h * .36 + k * h * .075 + .003), (-w * .38 + w * .5, .0006, -h * .36 + k * h * .075), (-w * .38, .0006, -h * .36 + k * h * .075), 'plastic', (.10, .10, .12)) for k in range(9 if i == n - 1 else 0)]
def tablet(R, c, yaw=0., lit=True, tilt=0., w=.25, h=.17):
    with Put(R, *c, yaw):
        q = rx(-tilt); R.box(q @ V((0, .006, 0)), (w, .010, h), 'plastic', BLACK, .004, rot=q); R.box(q @ V((0, .0112, 0)), (w - .024, .001, h - .024), 'plastic', (.03, .07, .10), 0, rot=q)
        if lit:
            for i in range(6): R.box(q @ V((-w * .34 + (i % 3) * w * .20 + w * .05, .0121, -h * .25 + (i // 3) * h * .3)), (w * (.10 + .05 * (i % 2)), .0008, .006 if i % 3 else .022), 'glow', r=0, rot=q)
def desklamp(R, c, yaw=0., tint=(.05, .12, .10), on=True):
    with Put(R, *c, yaw):
        R.lathe((0, 0, 0), (0, 1, 0), [(.07, 0), (.075, .004), (.072, .016), (.02, .022), (.012, .03)], 'steel', BRASS, 26); R.pipe([(0, .02, 0), (0, .22, -.01), (0, .40, .05), (0, .40, .14)], .007, 'steel', BRASS, n=10, bend=.08); a = V((0, -.92, .39)).normalized(); p = V((0, .405, .13)); R.lathe(p, a, [(.018, -.02), (.024, 0), (.045, .03), (.078, .10), (.080, .103)], 'paint', tint, 26, caps=(True, False)); R.lathe(p, a, [(.074, .100), (.042, .034), (.02, .01)], 'paint', PAPER, 26, caps=(False, False)); R.lathe(p, a, [(.014, .02), (.028, .05), (.026, .072), (.012, .084)], 'lamp' if on else 'plastic', WHITE, 14)
def chair(R, x, z, yaw=0., tint=(.06, .09, .12), frame=WHITE, wheels=True):
    with Put(R, x, 0, z, yaw):                           # faces +z
        R.box((0, .47, 0), (.46, .075, .44), 'cloth', tint, .03, seg=3); R.box((0, .43, 0), (.42, .02, .40), 'plastic', BLACK, .008); q = rx(-9); R.box((0, .80, -.235), (.43, .46, .06), 'cloth', tint, .028, rot=q, seg=3); R.box((0, .80, -.268), (.40, .43, .02), 'plastic', BLACK, .008, rot=q); R.pipe([(0, .42, -.12), (0, .43, -.27), (0, .75, -.285)], .016, 'steel', frame, n=10, bend=.06)
        for s in (-1, 1): R.pipe([(s * .20, .44, .02), (s * .27, .44, .02), (s * .27, .66, .02)], .010, 'steel', frame, n=8, bend=.04); R.box((s * .27, .672, .0), (.045, .024, .26), 'plastic', BLACK, .010)
        if wheels:
            R.cyl((0, .10, 0), (0, .42, 0), .024, 'steel', frame, n=16); R.cyl((0, .10, 0), (0, .28, 0), .034, 'plastic', BLACK, n=16)
            for i in range(5): a = i * 2 * pi / 5; d = V((math.cos(a), 0, math.sin(a))); R.pipe([V((0, .11, 0)), d * .27 + V((0, .075, 0))], .016, 'steel', frame, n=8); R.lathe(d * .28 + V((-d.z * .022, .032, d.x * .022)), V((d.z, 0, -d.x)), [(.026, 0), (.031, .005), (.031, .039), (.026, .044)], 'rubber', WHITE, 14)
        else: [R.pipe([(a * .19, .43, b * .18), (a * .21, .0, b * .20)], .012, 'steel', frame, n=10) for a in (-1, 1) for b in (-1, 1)]
def locker(R, x, y, z, yaw=0., w=.45, h=1.9, d=.5, tint=(.2, .25, .3), seed=0, doors=1, tag=True):
    """back against z = 0, door to +z"""
    rn = random.Random(seed)
    with Put(R, x, y, z, yaw):
        R.box((0, h / 2, d / 2), (w, h, d), 'paint', shade(tint, .8), .006, seg=1); hh = h / doors
        for k in range(doors):
            c = (k + .5) * hh; R.box((0, c, d + .008), (w - .014, hh - .014, .018), 'paint', shade(tint, rn.uniform(.93, 1.07)), .005); [R.box((0, c + hh * .36 + i * .022, d + .0175), (w * .5, .009, .002), 'rubber', BLACK, 0) for i in range(5 if hh > .5 else 2)]; R.box((w * .34, c, d + .020), (.028, .12 if hh > .5 else .07, .008), 'steel', r=.003); R.pipe([(w * .34, c + .03, d + .022), (w * .34, c + .03, d + .042), (w * .34, c - .03, d + .042), (w * .34, c - .03, d + .022)], .004, 'steel', n=6, bend=.008, k=2)
            [R.cyl((-w / 2 + .004, c + q * hh * .36 - .03, d + .012), (-w / 2 + .004, c + q * hh * .36 + .03, d + .012), .006, 'steel', n=8) for q in (-1, 1)]
            if tag: R.box((-w * .12, c + hh * .24, d + .0178), (w * .36, .035, .002), 'cloth', PAPER, 0); R.box((-w * .12, c + hh * .24, d + .0190), (w * .24, .008, .0008), 'plastic', BLACK, 0)
            if rn.random() < .5 and hh > .8: picture(R, (rn.uniform(-.08, .04), c + hh * .06, d + .0175), (0, 0, 1), .10, .075, seed * 7 + k, rn.uniform(-6, 6))
def plant(R, c, s=1., seed=0, pot=(.55, .25, .12), n=16):
    rn = random.Random(seed); x, y, z = c; R.lathe(c, (0, 1, 0), [(.075 * s, 0), (.08 * s, .004), (.105 * s, .15 * s), (.112 * s, .152 * s), (.112 * s, .175 * s), (.100 * s, .175 * s), (.096 * s, .15 * s)], 'ceramic', pot, 24, caps=(True, False)); R.lathe((x, y + .15 * s, z), (0, 1, 0), [(.098 * s, 0), (0, .008)], 'cloth', (.07, .045, .03), 18, caps=(False, False))
    for i in range(n):
        a = i * 2.4 + rn.uniform(-.3, .3); l = s * rn.uniform(.25, .55); o = rn.uniform(.35, 1.1); d = V((math.cos(a), 0, math.sin(a))); w = s * rn.uniform(.03, .055); t = shade((.07, .22, .06), rn.uniform(.6, 1.5)); q = V((-d.z, 0, d.x)); b = V(c) + V((0, .155 * s, 0)); C2 = lambda v: b + d * (l * o * v ** 1.3) + V((0, l * (1.35 * v - (.35 + o * .5) * v * v), 0))
        grid(R, lambda u, v: C2(v) + q * (u - .5) * 2 * w * (max(0, v - .12) ** .5 * (1 - v) ** .6 * 1.6 + .04) + V((0, abs(u - .5) * w * .6, 0)), 4, 8, 'plastic', t)
def toilet(R, back=(.66, .67, .66), up=False):
    """at the origin, wall at z = 0, bowl towards +z"""
    def D(w, z0, z1, y, x=0., n=36, e=2.4):
        P = []; m = z0 + (z1 - z0) * .42
        for i in range(n): t = i * 2 * pi / n; c, s_ = math.cos(t), math.sin(t); q = 2 / (e if s_ > 0 else 4.); P.append((x + w * abs(c) ** q * (1 if c > 0 else -1), y, m + (z1 - m if s_ > 0 else m - z0) * abs(s_) ** q * (1 if s_ > 0 else -1)))
        return P
    f = lambda L, m, t=WHITE, caps=(True, True): R.loft([D(*q)[::-1] for q in L], m, t, caps); W_ = (.93, .92, .90); R.box((0, .55, .06), (.56, 1.10, .12), 'paint', back, .006); R.box((0, 1.108, .065), (.58, .022, .14), 'stone', r=.005)
    with Put(R, 0, 0, .12):
        f([(.09, 0, .13, .12), (.125, 0, .21, .14), (.150, 0, .33, .20), (.168, 0, .44, .28), (.180, 0, .515, .345), (.185, 0, .535, .385), (.185, 0, .537, .398), (.181, .004, .532, .405), (.150, .15, .500, .405), (.138, .165, .488, .400), (.130, .172, .478, .385), (.118, .178, .455, .34), (.092, .190, .405, .27), (.066, .205, .35, .215), (.045, .22, .31, .19)], 'ceramic'); f([(.099, .188, .417, .285), (.0985, .1885, .4165, .286)], 'water'); f([(.184, .085, .538, .409), (.188, .083, .542, .414), (.188, .083, .542, .424), (.180, .09, .534, .430), (.130, .17, .475, .430), (.122, .178, .467, .424), (.122, .178, .467, .413)], 'plastic', W_, (False, False))
        if up: R.loft([[(p[0], .455 + p[2] * .99, .018 + (.020 if k else 0) + p[2] * .06) for p in D(w, .0, .46, 0)] for k, w in ((0, .180), (0, .187), (1, .187), (1, .180))], 'plastic', W_)
        else: f([(.182, .075, .54, .431), (.189, .072, .545, .436), (.189, .072, .545, .446), (.176, .085, .53, .454), (.10, .17, .45, .457)], 'plastic', W_)
        R.box((0, .93, .004), (.22, .15, .012), 'steel', r=.005); R.box((-.032, .93, .012), (.10, .095, .010), 'steel', r=.004); R.box((.062, .93, .012), (.055, .095, .010), 'steel', r=.004); R.lathe((-.24, 0, .10), (0, 1, 0), [(.045, 0), (.048, .004), (.044, .25), (.040, .255), (.014, .258)], 'steel', n=20); R.cyl((-.24, .25, .10), (-.24, .40, .10), .006, 'steel', n=8); R.cyl((-.24, .40, .10), (-.24, .42, .10), .010, 'plastic', DARK, n=10)
def basin(R, w=1.2, d=.5, y=.86, stone=WHITE, tap=WHITE):
    """counter from the wall z = 0 with one oval basin and its tap, centred on x = 0"""
    a, b, n, zc = .25, .165, 56, d * .54; T = [i * 2 * pi / n for i in range(n)]
    def edge(t): c, s = math.cos(t), math.sin(t); k = min(w / 2 / max(abs(c), 1e-9), (d - zc if s > 0 else zc) / max(abs(s), 1e-9)); return V((c * k, y, zc + s * k))
    O = [edge(t) for t in T]; ov = lambda k, h, dz=0.: [V((math.cos(t) * a * k, h, zc + dz + math.sin(t) * b * k)) for t in T]
    for c in ((-w / 2, 0), (w / 2, 0), (w / 2, d), (-w / 2, d)): O[min(range(n), key=lambda j: (O[j].x - c[0]) ** 2 + (O[j].z - c[1]) ** 2)] = V((c[0], y, c[1]))
    skin(R, [O, ov(1.03, y), ov(1.012, y - .002), ov(1., y - .008)], 'stone', stone, face=(0, 1, 0)); skin(R, [ov(k, y - h, dz) for k, h, dz in ((1., .008, 0), (.985, .03, 0), (.95, .065, -.002), (.86, .10, -.006), (.68, .124, -.012), (.42, .135, -.02), (.16, .139, -.026), (.01, .139, -.026))], 'ceramic', face=(0, 1, 0)); R.lathe((0, y - .139, zc - .026), (0, 1, 0), [(.036, 0), (.036, .003), (.031, .0045), (.022, .003), (0, .003)], 'steel', tap, 20)
    R.box((0, y - .0575, d - .014), (w, .112, .03), 'stone', stone, .006); [R.box((q * (w / 2 - .012), y - .0575, d / 2), (.024, .112, d), 'stone', stone, .005) for q in (-1, 1)]; R.box((0, y + .045, .008), (w, .09, .016), 'stone', stone, .003); R.lathe((0, y, .06), (0, 1, 0), [(.030, 0), (.030, .004), (.027, .008), (.019, .010), (.019, .05), (.0165, .054)], 'steel', tap, 24); R.pipe([(0, y + .05, .06), (0, y + .235, .06), (0, y + .235, .215), (0, y + .175, .225)], .0145, 'steel', tap, n=14, bend=.075, k=10); R.pipe([(0, y + .03, .06), (.05, y + .035, .06), (.075, y + .06, .06)], .006, 'steel', tap, n=8)
    R.pipe([(0, y - .14, zc - .026), (0, y - .30, zc - .026), (0, y - .30, .005)], .019, 'steel', tap, n=14, bend=.05); R.lathe((0, y - .26, zc - .026), (0, 1, 0), [(.026, -.075), (.036, -.07), (.036, .03), (.030, .04), (.021, .045)], 'steel', tap, 20)
def eyes_in(X0, X1, Z0, Z1, n=60, seed=2): rg = random.Random(seed); return [(rg.uniform(X0 + .3, X1 - .3), h, rg.uniform(Z0 + .3, Z1 - .3)) for h in (.4, 1.1, 1.66, 1.66, 2.3) for _ in range(n // 5)]
