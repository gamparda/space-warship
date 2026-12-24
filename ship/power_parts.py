"""Parts the ship's power rooms share: linings, doors, cabinets, gauges, valves, busbars, cables. Local frames: an object stands at the origin and faces +z; put() turns and places it."""
import sys, os, math, random
from contextlib import contextmanager
from room_kit import *
BRASS, COPPER, RUST, RED, YEL, BLUE, CREAM, SAGE = (.95, .66, .26), (1.0, .50, .30), (.30, .13, .06), (.55, .045, .025), (.80, .50, .03), (.09, .22, .42), (.80, .76, .64), (.42, .52, .43)


class P:
    def __init__(s, R, seed=1): s.R, s.r = R, random.Random(seed)
    @contextmanager
    def put(s, x, y, z, yaw=0.):
        o = s.R.M.copy(); s.R.M = o @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Y')
        try: yield
        finally: s.R.M = o
    @contextmanager
    def piece(s, name, at, note):
        """a part that moves: `at` its pivot in the room, note: what it does"""
        s.R.piece = name; s.R.A['pieces'][name] = [round(q, 3) for q in s.R.M @ V(at)]; s.R.A.setdefault('moves', []).append(dict(piece=name, how=note))
        try: yield
        finally: s.R.piece = ''
    def bx(s, c, d, mat='paint', tint=WHITE, r=.004, rot=None, seg=1):
        if min(d) < .009 or max(d) < .032: r = 0          # too small for its edges to be seen
        s.R.box(c, d, mat, tint, r, rot, seg)
    def bolt(s, p, n, r=.008): p, n = V(p), V(n).normalized(); s.R.lathe(p, n, [(r, 0), (r * .92, r * .65), (0, r * .66)], 'steel', n=6, caps=(False, False))
    def bolts(s, c, n, R_, k, r=.009, a0=0.):
        """a ring of bolts"""
        c, n = V(c), V(n).normalized(); u = n.orthogonal().normalized(); w = n.cross(u)
        for i in range(k): t = a0 + i * 2 * pi / k; s.bolt(c + (u * math.cos(t) + w * math.sin(t)) * R_, n, r)
    def screen(s, p, n, w, h, kind):
        M = s.R.M; p, n = M @ V(p), (M.to_3x3() @ V(n)).normalized(); up = M.to_3x3() @ V((0, 1, 0)); up = (up - n * up.dot(n)).normalized(); s.R.M = Matrix.Identity(4); s.R.screen(p, n, w, h, kind, up); s.R.M = M
        r = up.cross(n); q = [p - r * w / 2 - up * h / 2, p + r * w / 2 - up * h / 2, p + r * w / 2 + up * h / 2, p - r * w / 2 + up * h / 2]; s.R.M = Matrix.Identity(4); s.R.quad(*[k + n * .0055 for k in q], 'plastic', (.02, .05, .065)); s.R.M = M
    # ---------------------------------------------------------------- the shell
    def lining(s, a, b, bands, holes=(), step=1.2, back=BLACK, gap=.012, H=None, bolts=True):
        """panels between a and b (x, z), seen from inside; bands: (y0, y1, material, tint, thickness); holes: (from, to, low, high)"""
        R = s.R; a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); rot = Matrix((d, V((0, 1, 0)), n)).transposed(); k = max(1, round(L / step)); w = L / k
        R.wall((a.x, a.z), (b.x, b.z), 0, H or max(q[1] for q in bands), 'rubber', back, holes)
        for y0, y1, mat, t, th in bands:
            for i in range(k):
                seg = [(i * w + gap / 2, (i + 1) * w - gap / 2)]; ys = (y0 + gap / 2, y1 - gap / 2)
                for h in holes:
                    if ys[0] < h[3] + .06 and ys[1] > h[2] - .06: seg = [q for g in seg for q in ((g[0], min(g[1], h[0] - .06)), (max(g[0], h[1] + .06), g[1])) if q[1] - q[0] > .05]
                for x0, x1 in seg:
                    s.bx(a + d * (x0 + x1) / 2 + V((0, sum(ys) / 2, 0)) + n * th / 2, (x1 - x0, ys[1] - ys[0], th), mat, tuple(q * s.r.uniform(.93, 1.05) for q in t), .005, rot)
                    if bolts and mat != 'steel' and ys[1] - ys[0] > .4 and x1 - x0 > .3: [s.bolt(a + d * x + V((0, y, 0)) + n * th, n, .008) for x in (x0 + .05, x1 - .05) for y in (ys[0] + .06, ys[1] - .06)]
    def door(s, w=1.0, h=2.1, tint=IVORY, stripe=ORANGE):
        """the entrance in the wall z = 0, its sliding leaf shut"""
        R = s.R
        for q in (-1, 1): s.bx((q * (w / 2 + .04), h / 2, .02), (.08, h, .18), 'steel', r=.008); [s.bolt((q * (w / 2 + .04), y, .11), (0, 0, 1), .009) for y in (.2, .7, 1.2, 1.7, h - .15)]
        s.bx((0, h + .05, .02), (w + .16, .10, .18), 'steel', r=.008); s.bx((0, -.012, 0), (w, .03, .3), 'steel', r=.003); s.bx((0, h + .17, .055), (.34, .09, .06), 'plastic', DARK, .008); s.bx((0, h + .17, .087), (.28, .045, .008), 'red', r=.002)
        with s.piece('Door', (0, 0, -.06), 'slides %.2f m along +x' % (w + .02)):
            s.bx((0, h / 2, -.06), (w + .05, h - .012, .05), 'paint', tint, .008)
            for q in (-1, 1): s.bx((0, .16, -.06 + q * .026), (w - .06, .24, .004), 'steel', r=.001); s.bx((0, .98, -.06 + q * .0262), (w + .05, .10, .002), 'paint', stripe, 0); s.bx((w * .36, 1.05, -.06 + q * .036), (.05, .22, .022), 'steel', r=.006); s.bx((0, 1.5, -.06 + q * .027), (.30, .40, .006), 'plastic', (.05, .07, .09), .002); [s.bolt((x, y, -.06 + q * .027), (0, 0, q), .009) for x in (-w * .43, w * .43) for y in (.34, 1.2, h - .1)]
        s.bx((w / 2 + .22, 1.22, .05), (.11, .20, .04), 'plastic', DARK, .008); s.bx((w / 2 + .22, 1.26, .071), (.07, .05, .004), 'glow', r=0); [s.bx((w / 2 + .20 + i * .02, 1.185 - j * .022, .073), (.014, .014, .007), 'plastic', WHITE, .002) for i in range(3) for j in range(3)]
        R.floor(-w / 2, w / 2, -.6, .4)
    def rib(s, x0, x1, z, h, w=.22, d=.10, tint=DARK, stripe=None):
        """a frame of the hull across the room"""
        for x, q in ((x0 + d / 2, 1), (x1 - d / 2, -1)):
            s.bx((x, h / 2, z), (d, h, w), 'paint', tint, .012)
            for y in [.25 + i * .5 for i in range(int(h / .5))]: [s.bolt((x + q * d / 2, y, z + g * w * .34), (q, 0, 0), .011) for g in (-1, 1)]
            if stripe: s.bx((x + q * d / 2, 1.45, z), (.003, .8, .06), 'paint', stripe, 0)
        s.bx(((x0 + x1) / 2, h - .08, z), (x1 - x0, .16, w), 'paint', tint, .012)
        for x, q in ((x0, 1), (x1, -1)): p = V((x + q * d, h - .16, z)); s.R.loft([[p + V((0, .02, k)), p + V((q * .28, .02, k)), p + V((0, -.28, k))] for k in (-.05, .05)], 'paint', tint)
    # ---------------------------------------------------------------- pipes, cables
    def flange(s, p, ax, r, w=.028, k=8):
        p, ax = V(p), V(ax).normalized(); R = s.R
        for q in (-1, 1): R.lathe(p + ax * q * (w * .55), ax * q, [(r, -.004), (r * 1.5 + .012, -.002), (r * 1.5 + .015, .002), (r * 1.5 + .015, w * .5 - .003), (r * 1.5 + .012, w * .5), (r, w * .5)], 'steel', n=20, caps=(False, False)); s.bolts(p + ax * q * (w * 1.05), ax * q, r * 1.28 + .006, k, max(.006, r * .14))
    def run(s, pts, r, mat='paint', tint=WHITE, fl=(), n=16, clamp=(), bend=None):
        """a pipe with flanges (distance fractions on straight pieces: (piece, 0..1)) """
        s.R.pipe(pts, r, mat, tint, n=n, bend=bend or r * 2.6, k=7)
        for i, t in fl: a, b = V(pts[i]), V(pts[i + 1]); s.flange(a.lerp(b, t), b - a, r)
        for i, t in clamp: a, b = V(pts[i]), V(pts[i + 1]); d = (b - a).normalized(); s.R.lathe(a.lerp(b, t) - d * .015, d, [(r, 0), (r + .008, .001), (r + .008, .029), (r, .03)], 'steel', n=16, caps=(False, False))
    def wheel(s, c, ax, r=.11, tint=RED, stem=.1):
        c, ax = V(c), V(ax).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); R = s.R; R.cyl(c - ax * stem, c + ax * .012, r * .09 + .004, 'steel', n=10); R.pipe([c + (u * math.cos(t) + w * math.sin(t)) * r for t in (i * pi / 14 for i in range(29))], r * .09, 'paint', tint, n=7, bend=.001, k=1)
        for i in range(5): t = i * 2 * pi / 5; R.pipe([c, c + (u * math.cos(t) + w * math.sin(t)) * r], r * .06, 'paint', tint, n=7)
        R.lathe(c - ax * .012, ax, [(r * .2, 0), (r * .24, .004), (r * .24, .02), (r * .12, .026), (0, .027)], 'paint', tint, 14)
    def valve(s, p, ax, r, side=(0, 1, 0), tint=RED, w=.11):
        p, ax, sd = V(p), V(ax).normalized(), V(side).normalized(); R = s.R; L = r * 2.4; R.lathe(p - ax * L, ax, [(r, 0), (r * 1.25, r * .3), (r * 1.6, L), (r * 1.25, 2 * L - r * .3), (r, 2 * L)], 'paint', (.16, .18, .19), 20, caps=(False, False)); [s.flange(p + ax * q * L, ax, r) for q in (-1, 1)]
        R.lathe(p, sd, [(r * 1.2, 0), (r * 1.2, r * 1.5), (r * 1.6, r * 1.52), (r * 1.6, r * 1.8), (r * .8, r * 1.9), (r * .45, r * 2.6), (r * .45, r * 3)], 'paint', (.16, .18, .19), 18); s.bolts(p + sd * r * 1.8, sd, r * 1.35, 6, r * .15); s.wheel(p + sd * (r * 3 + .10), sd, w, tint)
    def gauge(s, c, n, r=.06, v=.4, tint=BRASS):
        """a dial: v 0..1"""
        c, n = V(c), V(n).normalized(); up = V((0, 1, 0)); up = (up - n * up.dot(n)).normalized(); rt = up.cross(n); R = s.R; R.lathe(c, n, [(r * .9, 0), (r, .004), (r, r * .42), (r * .94, r * .48), (r * .87, r * .48), (r * .86, r * .36)], 'steel', tint, 28, caps=(True, False)); R.lathe(c + n * r * .345, n, [(r * .87, 0), (.0001, .0002)], 'plastic', (1.05, 1.03, .96), 24, caps=(False, False))
        for i in range(11): t = math.radians(225 - 27 * i); d = rt * math.cos(t) + up * math.sin(t); k = .10 if i % 5 == 0 else .06; q = d.cross(n); m = c + n * r * .355 + d * r * (.80 - k); R.quad(*[m + d * a * r * k + q * b * r * .016 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))][::-1], 'plastic', RED if i > 8 else BLACK)
        t = math.radians(225 - 270 * v); d = rt * math.cos(t) + up * math.sin(t); q = d.cross(n); m = c + n * r * .40; R.add([m - d * r * .18 + q * r * .05, m - d * r * .18 - q * r * .05, m + d * r * .7], [[0, 1, 2], [2, 1, 0]], 'plastic', (.5, .03, .02)); R.cyl(m - n * .004, m + n * .003, r * .08, 'steel', n=10)
    def cable(s, a, b, r=.012, sag=.12, tint=WHITE, k=10, mat='rubber'):
        a, b = V(a), V(b); s.R.pipe([a.lerp(b, i / k) - V((0, sag * 4 * (i / k) * (1 - i / k), 0)) for i in range(k + 1)], r, mat, tint, n=8, bend=.02, k=2)
    def tray(s, a, b, w=.4, n=9, tint=None, drop=0.):
        """a ladder tray with its cables; a, b along x or z"""
        a, b = V(a), V(b); d = (b - a).normalized(); L = (b - a).length; t = V((-d.z, 0, d.x)); R = s.R; al = lambda l, h, c: (l, h, c) if abs(d.x) > .5 else (c, h, l)
        for q in (-1, 1): s.bx((a + b) / 2 + t * q * w / 2, al(L, .07, .012), 'steel', r=.003)
        for i in range(int(L / .3) + 1): s.bx(a + d * min(L - .02, i * .3 + .02) - V((0, .022, 0)), al(.022, .014, w), 'steel', r=.002)
        for i in range(max(2, int(L / 1.5))): p = a + d * (L * (i + .5) / max(2, int(L / 1.5))); [R.cyl(p + t * q * (w / 2 + .012) - V((0, .03, 0)), p + t * q * (w / 2 + .012) + V((0, .03 + drop, 0)), .006, 'steel', n=8) for q in (-1, 1)] if drop else None
        for i in range(n):
            r = s.r.choice((.009, .012, .016)); x = -w / 2 + .03 + (w - .06) * (i + .5) / n; c = s.r.choice((WHITE, WHITE, (3, 1.6, .8), (12, 4, 1), (2, 3, 5), (9, 8, 6))); K = 7; R.pipe([a + d * L * j / K + t * (x + s.r.uniform(-.012, .012) * (0 < j < K)) + V((0, r - .014 + s.r.uniform(0, .008), 0)) for j in range(K + 1)], r, 'rubber', c, n=7, bend=.15, k=2)
    # ---------------------------------------------------------------- things
    def cabinet(s, w, h, d, tint, door=1, vents=True, plinth=DARK, lamps=3, handle=True, lab=True):
        """front at z = 0, body behind; origin at floor, middle of the front"""
        R = s.R; s.bx((0, .05, -d / 2), (w - .02, .10, d - .04), 'paint', plinth, .004); s.bx((0, .10 + (h - .10) / 2, -d / 2 - .012), (w - .006, h - .10, d - .024), 'paint', tint, .008)
        for i in range(door):
            dw = w / door; x = -w / 2 + dw * (i + .5); s.bx((x, .10 + (h - .10) / 2, -.006), (dw - .022, h - .14, .022), 'paint', tuple(q * 1.06 for q in tint), .005)
            if handle: hx = x + dw * .36 * (1 if i % 2 == 0 else -1); s.bx((hx, h * .52, .008), (.035, .16, .012), 'steel', r=.004); R.pipe([(hx, h * .52 + .055, .012), (hx, h * .52 + .055, .04), (hx, h * .52 - .055, .04), (hx, h * .52 - .055, .012)], .006, 'steel', n=8, bend=.012, k=3)
            for y in (.3, h - .2): [R.cyl((x - dw * .5 * (1 if i % 2 == 0 else -1) + .012 * (1 if i % 2 == 0 else -1), y - .035, .012), (x - dw * .5 * (1 if i % 2 == 0 else -1) + .012 * (1 if i % 2 == 0 else -1), y + .035, .012), .007, 'steel', n=8)]
            if vents: [s.bx((x, .24 + j * .022, .006), (dw * .6, .010, .006), 'paint', tuple(q * .5 for q in tint), .002, Matrix.Rotation(.5, 3, 'X')) for j in range(8)]
            if lab: s.bx((x, h - .16, .0065), (min(.2, dw * .5), .045, .004), 'plastic', IVORY, .001); s.bx((x, h - .16, .009), (min(.2, dw * .5) * .7, .010, .001), 'plastic', BLACK, 0)
        for j in range(lamps): s.pilot((-w / 2 + .10 + j * .06, h - .28, .005), (0, 0, 1), ('glow', 'red', 'plastic')[j % 3], (.10, .5, .14))
    def pilot(s, p, n, mat='glow', tint=WHITE, r=.012): p, n = V(p), V(n).normalized(); s.R.lathe(p, n, [(r * 1.4, 0), (r * 1.4, .004), (r * 1.1, .006)], 'steel', n=14); s.R.lathe(p + n * .005, n, [(r, 0), (r, r * .7), (r * .6, r * 1.2), (0, r * 1.35)], mat, tint, 12)
    def keys(s, o, u, v, nu, nv, p=.022, tints=(IVORY,), lit=.08):
        """a field of square buttons from corner o along u and v"""
        o, u, v = V(o), V(u).normalized(), V(v).normalized(); n = u.cross(v); rot = Matrix((u, v, n)).transposed()
        for i in range(nu):
            for j in range(nv): q = s.r.random(); s.bx(o + u * (i + .5) * p + v * (j + .5) * p + n * .004, (p * .8, p * .8, .010), *(('glow', WHITE) if q < lit else ('red', WHITE) if q < lit * 1.4 else ('plastic', s.r.choice(tints))), .002, rot)
    def toggles(s, o, u, v, k, p=.04):
        o, u, v = V(o), V(u).normalized(), V(v).normalized(); n = u.cross(v)
        for i in range(k): c = o + u * i * p; s.R.lathe(c, n, [(.010, 0), (.010, .003), (.007, .006), (.007, .010)], 'steel', n=10); d = (n + v * (.5 if s.r.random() < .75 else -.5)).normalized(); s.R.cyl(c + n * .008, c + n * .008 + d * .024, .0028, 'steel', n=7, r1=.0042)
    def mug(s, x, y, z, tint, full=True):
        R = s.R; R.loft([[(x + math.cos(t) * r, y + h, z + math.sin(t) * r) for t in (-i * pi / 12 for i in range(24))][::-1] for r, h in ((.034, 0), (.038, .003), (.040, .092), (.0375, .093), (.035, .008))], 'ceramic', tint); R.pipe([(x + .038, y + .076, z), (x + .066, y + .074, z), (x + .064, y + .03, z), (x + .037, y + .026, z)], .005, 'ceramic', tint, n=8, bend=.018, k=4)
        if full: R.lathe((x, y + .070, z), (0, 1, 0), [(.0365, 0), (.0001, .0002)], 'water', (.25, .13, .05), 20, caps=(False, False))
    def clip(s, x, y, z, yaw=0., tint=(.35, .20, .09)):
        with s.put(x, y, z, yaw): s.bx((0, .003, 0), (.23, .005, .32), 'plastic', tint, .001); [s.bx((s.r.uniform(-.004, .004), .0065 + i * .0009, .006), (.205, .0008, .285), 'cloth', (1.2, 1.2, 1.16), 0) for i in range(4)]; s.bx((0, .013, -.145), (.10, .012, .03), 'steel', r=.003); [s.bx((-.02 + .01 * (i % 2), .0102, -.09 + i * .022), (.13 - .03 * (i % 3), .0004, .003), 'plastic', BLACK, 0) for i in range(9)]
    def chair(s, x, z, yaw, tint, y=0.):
        """a watch chair on a post, bolted down"""
        R = s.R
        with s.put(x, y, z, yaw):
            R.lathe((0, 0, 0), (0, 1, 0), [(.24, 0), (.24, .012), (.21, .022), (.06, .05), (.045, .06), (.045, .36), (.07, .37), (.07, .40)], 'steel', n=28); s.bolts((0, .017, 0), (0, 1, 0), .20, 6, .011); f = lambda y0, w, d, k: [(sx * w * abs(math.cos(t)) ** .5 * (1 if math.cos(t) > 0 else -1), y0, d * abs(math.sin(t)) ** .5 * (1 if math.sin(t) > 0 else -1)) for sx in (1,) for t in (i * 2 * pi / 28 for i in range(28))]
            R.loft([f(.40, .20, .19, 0), f(.405, .22, .21, 0), f(.43, .225, .215, 0), f(.475, .235, .225, 0), f(.50, .225, .215, 0), f(.508, .19, .18, 0)], 'cloth', tint); s.bx((0, .395, 0), (.36, .02, .34), 'plastic', BLACK, .006)
            b = [[(q[0] * k, .62 + q[2] * 1.25 * k + .10, -.225 - .05 * (q[2] + .2) + o - .05 * math.cos(q[0] * 5)) for q in f(0, .215, .205, 0)] for k, o in ((.92, -.035), (1., -.02), (1.02, 0), (1., .028), (.90, .042))]; R.loft(b, 'cloth', tint); [R.pipe([(q * .08, .40, -.12), (q * .08, .41, -.29), (q * .08, .75, -.315)], .012, 'steel', n=10, bend=.05) for q in (-1, 1)]
            for q in (-1, 1): R.pipe([(q * .21, .42, .02), (q * .265, .43, .02), (q * .265, .64, .02)], .011, 'steel', n=9, bend=.03); s.bx((q * .265, .65, .02), (.055, .03, .26), 'rubber', WHITE, .010, seg=2)
    def extinguisher(s, x, y, z, yaw=0.):
        R = s.R
        with s.put(x, y, z, yaw): R.lathe((0, 0, .09), (0, 1, 0), [(.07, 0), (.074, .006), (.074, .40), (.058, .45), (.022, .48), (.022, .51)], 'paint', RED, 26); s.bx((0, .525, .09), (.03, .045, .06), 'steel', r=.005); R.pipe([(0, .52, .115), (0, .50, .175), (.02, .10, .175)], .009, 'rubber', WHITE, n=8, bend=.05); [s.bx((0, q, .045), (.165, .02, .09), 'steel', r=.003) for q in (.12, .36)]; s.bx((0, .27, .1635), (.08, .10, .002), 'cloth', (1.1, 1.05, .9), 0)
    def cage(s, x, y, z, n=(0, -1, 0), mat='lamp', r=.055):
        """a bulkhead lamp behind wire"""
        n = V(n); o = V((x, y, z)); R = s.R; R.lathe(o, n, [(r * 1.5, 0), (r * 1.5, .02), (r * 1.2, .03)], 'steel', n=20); R.lathe(o + n * .028, n, [(r, 0), (r, .05), (r * .75, .085), (0, .10)], mat, WHITE, 16); u = n.orthogonal().normalized(); w = n.cross(u)
        for i in range(3): d = u * math.cos(i * pi / 3) + w * math.sin(i * pi / 3); R.pipe([o + d * r * 1.3 + n * .02, o + d * r * 1.3 + n * .09, o + d * r * .5 + n * .145, o - d * r * .5 + n * .145, o - d * r * 1.3 + n * .09, o - d * r * 1.3 + n * .02], .003, 'steel', n=6, bend=.02, k=2)
        R.pipe([o + (u * math.cos(t) + w * math.sin(t)) * r * 1.33 + n * .07 for t in (i * pi / 10 for i in range(21))], .003, 'steel', n=6, bend=.001, k=1)
    def railing(s, pts, h=1.05, y=0., tint=YEL, step=1.1, toe=True):
        R = s.R; Q = [V((p[0], y, p[1])) for p in pts]; [R.pipe([p + V((0, k, 0)) for p in Q], .019 if k == h else .014, 'paint', tint, n=10, bend=.05, k=4) for k in (h, h * .52)]
        for a, b in zip(Q, Q[1:]):
            L = (b - a).length; d = (b - a) / L; k = max(1, round(L / step))
            for i in range(k + 1): p = a + d * L * i / k; R.cyl(p, p + V((0, h, 0)), .017, 'paint', tint, n=10); R.lathe(p, (0, 1, 0), [(.045, 0), (.045, .008), (.02, .012)], 'steel', n=12)
            if toe: s.bx((a + b) / 2 + V((0, .06, 0)), (L, .10, .006), 'steel', r=.001, rot=Matrix((d, V((0, 1, 0)), d.cross(V((0, 1, 0))))).transposed())
    def grate(s, x0, x1, z0, z1, y, frame=True):
        """walkway of upright bars with cross rods"""
        n = int((x1 - x0) / .045)
        for i in range(n + 1): s.bx((x0 + (x1 - x0) * i / n, y - .015, (z0 + z1) / 2), (.005, .03, z1 - z0), 'steel', r=0)
        for i in range(int((z1 - z0) / .15) + 1): s.bx(((x0 + x1) / 2, y - .006, min(z1 - .01, z0 + .01 + i * .15)), (x1 - x0, .007, .007), 'steel', r=0)
        if frame: [s.bx(((x0 + x1) / 2, y - .018, z), (x1 - x0, .04, .02), 'steel', r=.002) for z in (z0, z1)]; [s.bx((x, y - .018, (z0 + z1) / 2), (.02, .04, z1 - z0), 'steel', r=.002) for x in (x0, x1)]
    def insulator(s, p, ax=(0, 1, 0), h=.3, r=.05, k=5, tint=(.30, .10, .05), n=22):
        prof = [(r * .55, 0)]; q = h / k
        for i in range(k): prof += [(r * .55, i * q + q * .12), (r, i * q + q * .30), (r * .97, i * q + q * .42), (r * .55, i * q + q * .75)]
        s.R.lathe(p, ax, prof + [(r * .55, h)], 'ceramic', tint, n); e = V(ax).normalized(); s.R.cyl(V(p) - e * .012, V(p) + e * .012, r * .7, 'steel', n=max(7, int(n * .7)), e=.003 if n > 12 else 0); s.R.cyl(V(p) + e * (h - .012), V(p) + e * (h + .012), r * .7, 'steel', n=max(7, int(n * .7)), e=.003 if n > 12 else 0)
    def hazard(s, c, u, v, L, w=.08, t=.0012):
        """slanting black and yellow band: centre, along u, width along v"""
        c, u, v = V(c), V(u).normalized(), V(v).normalized(); n = u.cross(v); a = c - u * L / 2 - v * w / 2 + n * t; s.R.quad(a, a + u * L, a + u * L + v * w, a + v * w, 'paint', YEL); k = int(L / (w * 1.1))
        for i in range(k): q = a + u * (i * L / k) + n * .0008; g = L / k * .5; e = min(L - i * L / k, g + w * .5); s.R.quad(q, q + u * g, q + u * min(g + w * .5, L - i * L / k) + v * w, q + u * min(w * .5, L - i * L / k) + v * w, 'paint', BLACK)
    def toolbox(s, x, y, z, yaw=0., tint=RED):
        R = s.R
        with s.put(x, y, z, yaw):
            s.bx((0, .012, 0), (.42, .02, .20), 'paint', tint, .003); [s.bx((0, .075, q * .098), (.42, .13, .006), 'paint', tint, .002) for q in (-1, 1)]; [s.bx((q * .207, .075, 0), (.006, .13, .20), 'paint', tint, .002) for q in (-1, 1)]; [R.pipe([(q * .20, .14, 0), (q * .20, .23, 0)], .006, 'steel', n=8) for q in (-1, 1)]; R.cyl((-.21, .235, 0), (.21, .235, 0), .012, 'plastic', BLACK, n=12)
            for i, c in enumerate((YEL, RED, BLACK, BLUE)): R.cyl((-.15 + i * .02, .05, -.06 + i * .035), (.0 + i * .02, .055, -.06 + i * .035), .012, 'plastic', c, n=8); R.cyl((0 + i * .02, .055, -.06 + i * .035), (.13 + i * .015, .06, -.06 + i * .035), .004, 'steel', n=8)
    def spanner(s, x, y, z, yaw, L=.28):
        with s.put(x, y, z, yaw): s.bx((0, .005, 0), (L, .009, .022), 'steel', r=.003); [s.R.lathe((q * L / 2, 0, 0), (0, 1, 0), [(.013, .0), (.024, .0005), (.024, .0095), (.013, .010), (.013, .0)], 'steel', n=8, caps=(False, False)) for q in (-1, 1)]


def spent(R):
    """which lines of a room cost the most triangles"""
    import traceback, collections; C_ = collections.Counter(); f = R.add
    def add(vs, fs, *a, **k):
        fr = [q for q in traceback.extract_stack() if os.path.basename(q.filename).startswith(('room_', 'power_')) and 'kit' not in q.filename]; C_[tuple('%s:%d' % (os.path.basename(q.filename)[:9], q.lineno) for q in fr[-3:])] += sum(len(q) - 2 for q in fs); return f(vs, fs, *a, **k)
    R.add = add; return C_


def eyes(x0, x1, z0, z1, h, seed=3, n=14, avoid=()):
    """places to look from, at several heights, outside the solid things"""
    r = np.random.default_rng(seed); E = []
    for y in (.35, 1.0, 1.66, 1.66, 2.2, h - .5):
        k = 0
        while k < n:
            x, z = r.uniform(x0 + .3, x1 - .3), r.uniform(z0 + .3, z1 - .3)
            if any(a[0] < x < a[1] and a[2] < z < a[3] for a in avoid): continue
            E.append((x, y, z)); k += 1
    r.shuffle(E); return E
