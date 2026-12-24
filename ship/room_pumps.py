"""Cooling pump room of deck 3 (12 x 18 m), and the machine parts the engine, radiator and coolant rooms borrow from here (import runs nothing).
bash room_run.sh pumps DIR"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_kit import *
YEL, RED, IRON, BRASS, OIL = (.80, .50, .03), (.55, .05, .025), (.13, .13, .135), (.62, .42, .16), (.03, .026, .02)
at = lambda x, y, z, yaw=0.: Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Y')
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))


class Mach(Room):
    def __init__(s, seed): super().__init__(seed); s.q = random.Random(seed); s.A.update(moves=[], wish=[], views=[]); s.lit = 0
    def frame(s, n, up=Y): n = V(n).normalized(); r = V(up).cross(n).normalized(); return Matrix((r, n.cross(r), n)).transposed()
    def screen(s, p, n, w, h, kind, up=(0, 1, 0)):
        super().screen(p, n, w, h, kind, up); d = s.A['screens'][-1]; d['p'] = [round(q, 3) for q in s.M @ V(d['p'])]
        for k in 'nu': d[k] = [round(q, 3) for q in s.M.to_3x3() @ V(d[k])]
        if os.environ.get('LOOK'):                       # stands in for the live picture on photographs
            f = s.frame(n, up); p = V(p) + V(n).normalized() * .0068
            for i in range(5): s.box(p + f @ V((-w * .08 * (i % 3), h * (.36 - i * .17), 0)), (w * (.8 - .16 * (i % 3)), .006, .001), 'glow', r=0, rot=f)
    def hexb(s, p, n, r=.012, h=.009, mat='steel', tint=WHITE): p, n = V(p), V(n).normalized(); s.lathe(p, n, [(r * 1.5, 0), (r * 1.5, h * .25), (r, h * .3), (r, h * .9), (r * .85, h)], mat, tint, 6)
    def bolts(s, c, ax, rad, k, r=.012, h=.012, mat='steel'):
        ax = V(ax).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); [s.hexb(V(c) + (u * math.cos(t) + w * math.sin(t)) * rad, ax, r, h, mat) for t in (i * 2 * pi / k for i in range(k))]
    def flange(s, c, ax, r, mat='steel', tint=WHITE, k=None):
        c, ax = V(c), V(ax).normalized(); e = r + .045 + r * .16; w = .018 + r * .05; k = k or max(6, int(r * 34) // 2 * 2); s.lathe(c, ax, [(r, -w - .02), (r + .012, -w - .004), (e, -w), (e, -.003), (e - .006, -.002), (e - .006, .002), (e, .003), (e, w), (r + .012, w + .004), (r, w + .02)], mat, tint, 28, caps=(False, False))
        for q in (-1, 1): s.bolts(c + ax * w * q, ax * q, (r + e) / 2 + .004, k, .008 + r * .02, .010 + r * .02)
    def run(s, pts, r, tint=WHITE, mat='paint', fl=(), bend=None, n=22, every=0., ft=None):
        P = [V(p) for p in pts]; s.pipe(P, r, mat, tint, n, bend or r * 2.2, 7)
        for i, t in fl: s.flange(P[i].lerp(P[i + 1], t), P[i + 1] - P[i], r, 'paint' if ft else 'steel', ft or WHITE)
        if every:
            for a, b in zip(P, P[1:]):
                k = int((b - a).length / every); [s.flange(a.lerp(b, (j + .5) / k), b - a, r, 'paint' if ft else 'steel', ft or WHITE) for j in range(k)]
    def ring(s, c, ax, R_, r, mat, tint=WHITE, n=36, m=8): s.lathe(c, ax, [(R_ + r * math.cos(t), r * math.sin(t)) for t in (-pi + i * 2 * pi / m for i in range(m + 1))], mat, tint, n, caps=(False, False))
    def wheel(s, c, ax, R_=.16, tint=RED, sp=5):
        c, ax = V(c), V(ax).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); s.ring(c, ax, R_, R_ * .075 + .004, 'paint', tint, 32); s.cyl(c - ax * .03, c + ax * .025, R_ * .17, 'paint', tint, 14); s.hexb(c + ax * .025, ax, R_ * .08, .012)
        for i in range(sp): d = u * math.cos(i * 2 * pi / sp) + w * math.sin(i * 2 * pi / sp); s.cyl(c, c + d * R_ - ax * .0, R_ * .055 + .003, 'paint', tint, 8)
    def valve(s, c, along, up, r, tint=(.10, .22, .40), wt=RED, hand=None):
        c, a, u = V(c), V(along).normalized(), V(up).normalized(); L = r * 1.7 + .05; s.lathe(c, a, [(r, -L), (r * 1.05, -L * .8), (r * 1.45, -L * .35), (r * 1.5, 0), (r * 1.45, L * .35), (r * 1.05, L * .8), (r, L)], 'paint', tint, 26)
        for q in (-1, 1): s.flange(c + a * L * q, a, r)
        t = r * 1.3; s.lathe(c, u, [(r * .95, 0), (r * .95, t), (r * 1.25, t + .01), (r * 1.25, t + .035), (r * .7, t + .05), (r * .5, t + r), (r * .32, t + r + .02)], 'paint', tint, 22); s.bolts(c + u * (t + .035), u, r * 1.05, 6, .008 + r * .02)
        s.cyl(c + u * (t + r), c + u * (t + r * 2.1 + .12), r * .11 + .006, 'steel', n=10); s.wheel(c + u * (t + r * 1.9 + .06), u, hand or r * 1.15 + .05, wt)
    def gauge(s, c, n, r=.06, val=.6, stem=True):
        c, n = V(c), V(n).normalized(); f = s.frame(n); s.lathe(c, n, [(r * .9, 0), (r * 1.08, .006), (r * 1.08, .034), (r, .040), (r * .95, .038), (r * .95, .031)], 'steel', n=24, caps=(True, False)); s.lathe(c, n, [(r * .95, .030), (0.001, .031)], 'plastic', (1.1, 1.1, 1.08), 24, caps=(False, True))
        for i in range(11): t = math.radians(225 - 27 * i); s.box(c + f @ V((math.cos(t) * r * .8, math.sin(t) * r * .8, .0318)), (r * .16, r * .035, .001), 'paint', RED if i > 8 else BLACK, 0, f @ Matrix.Rotation(t, 3, 'Z'))
        t = math.radians(225 - 270 * val); s.box(c + f @ V((math.cos(t) * r * .3, math.sin(t) * r * .3, .034)), (r * .85, r * .05, .001), 'paint', BLACK, 0, f @ Matrix.Rotation(t, 3, 'Z')); s.cyl(c + n * .031, c + n * .037, r * .09, 'steel', n=10)
        if stem: s.cyl(c + n * .015 - f @ V((0, r, 0)), c + n * .015 - f @ V((0, r + .06, 0)), .008, 'steel', tint=BRASS, n=8)
    def rail(s, pts, h=1.05, step=1.2, tint=YEL, kick=True):
        P = [V(p) for p in pts]; up = Y * h; s.pipe([P[0] + Y * .02, P[0] + up, *[p + up for p in P[1:-1]], P[-1] + up, P[-1] + Y * .02], .021, 'paint', tint, 14, .08); s.pipe([p + Y * h * .52 for p in P], .015, 'paint', tint, 10, .05)
        for a, b in zip(P, P[1:]):
            L = (b - a).length; d = (b - a) / L; k = max(1, round(L / step))
            for i in range(k + 1): p = a + d * L * i / k; s.cyl(p, p + up, .018, 'paint', tint, 12); s.box(p + Y * .006, (.10, .012, .10), 'steel', r=.002); [s.hexb(p + Y * .012 + V((x, 0, z)), Y, .007) for x in (-.034, .034) for z in (-.034, .034)]
            if kick: f = Matrix((d, Y, d.cross(Y))).transposed(); s.box((a + b) / 2 + Y * .06, (L, .10, .005), 'paint', tint, .0015, f)
    def grate(s, x0, x1, z0, z1, y=0., p=.05, h=.035, tint=WHITE):
        """open steel deck: bearing bars across the short way"""
        w, d = x1 - x0, z1 - z0; c = V(((x0 + x1) / 2, y - h / 2, (z0 + z1) / 2)); lx = w > d
        for i in range(1, int((w if lx else d) / p)): s.box((x0 + i * p, c.y, c.z) if lx else (c.x, c.y, z0 + i * p), (.005, h, d) if lx else (w, h, .005), 'steel', tint, 0)
        for i in range(1, int((d if lx else w) / (p * 2))): s.box((c.x, y - .005, z0 + i * p * 2) if lx else (x0 + i * p * 2, y - .005, c.z), (w, .007, .006) if lx else (.006, .007, d), 'steel', tint, 0)
        for q in (-1, 1): s.box((c.x + q * w / 2, y - h * .5, c.z), (.012, h + .012, d), 'steel', tint, .002); s.box((c.x, y - h * .5, c.z + q * d / 2), (w, h + .012, .012), 'steel', tint, .002)
    def motor(s, o, ax, r, L, tint):
        o, a = V(o), V(ax).normalized(); s.cyl(o, o + a * L, r * .9, 'paint', tint, 28); u = a.orthogonal().normalized(); w = a.cross(u)
        for i in range(36): t = i * pi / 18; d = u * math.cos(t) + w * math.sin(t); s.box(o + a * L * .5 + d * r * .95, (L * .76, r * .16, .008), 'paint', tint, .001, Matrix((a, d, a.cross(d))).transposed())
        for x, k in ((.02, 1.04), (.86, 1.04)): s.lathe(o + a * L * x, a, [(r * .8, 0), (r * k, .01), (r * k, L * .09), (r * .8, L * .10)], 'paint', tint, 28)
        s.lathe(o + a * L, a, [(r * 1.02, -.02), (r * 1.02, .10), (r * .92, .14), (r * .3, .15)], 'paint', tint, 28); [s.box(o + a * (L + .151) + d * r * .55, (.004, r * .62, .012), 'rubber', BLACK, 0, Matrix((a, d, a.cross(d))).transposed()) for d in (u * math.cos(t) + w * math.sin(t) for t in (i * pi / 8 for i in range(16)))]
        b = o + a * L * .5 + Y * r * .98 if abs(a.y) < .5 else o + a * L * .6 + u * r; s.box(b, (.20, .13, .20), 'paint', tint, .012); s.hexb(b + Y * .066 + V((.07, 0, .07)), Y, .007); s.hexb(b + Y * .066 + V((-.07, 0, -.07)), Y, .007); return b
    def cable(s, a, b, r=.009, sag=.12, tint=WHITE, mat='rubber', n=8): a, b = V(a), V(b); s.pipe([a.lerp(b, t) - Y * sag * 4 * t * (1 - t) for t in (i / 9 for i in range(10))], r, mat, tint, n, r * 2, 1)
    def tray(s, a, b, w=.3, cables=7, up=Y):
        a, b = V(a), V(b); L = (b - a).length; d = (b - a) / L; f = Matrix((d, Y, d.cross(Y))).transposed(); c = (a + b) / 2; t = f @ Z
        for q in (-1, 1): s.box(c + t * q * w / 2, (L, .07, .006), 'steel', r=.001, rot=f)
        for i in range(int(L / .28) + 1): s.box(a + d * min(L, i * .28) - Y * .03, (.022, .008, w), 'steel', r=.001, rot=f)
        for i in range(cables): o = (i / max(1, cables - 1) - .5) * (w - .05); r = s.q.uniform(.007, .014); tn = s.q.choice((WHITE, WHITE, (12, 5, .6), (2, 5, 9), WHITE)); s.pipe([a + d * L * k / 6 + t * (o + s.q.uniform(-.008, .008)) + Y * (r - .024 + s.q.uniform(0, .006)) for k in range(7)], r, 'rubber', tn, 7, .02, 1)
        for i in range(max(2, int(L / 2.4))): p = a + d * L * (i + .5) / max(2, int(L / 2.4)); [s.cyl(p + t * q * (w / 2 + .01) - Y * .04, p + t * q * (w / 2 + .01) + Y * .32, .005, 'steel', n=6) for q in (-1, 1)]; s.box(p - Y * .045, (.04, .012, w + .06), 'steel', r=.001, rot=f)
    def cabinet(s, x, z, yaw, w=.8, h=2.0, d=.45, tint=GREY, kind=0):
        """stands on the floor, its back at local z=0"""
        K = s.M; s.M = K @ at(x, 0, z, yaw); s.box((0, .05, d / 2), (w - .04, .10, d - .05), 'paint', BLACK, .003); s.box((0, .10 + (h - .1) / 2, d / 2), (w, h - .1, d), 'paint', tint, .008); f = d + .010; k = 2 if w > .7 else 1
        for i in range(k):
            dw = w / k; cx = (i + .5) * dw - w / 2; s.box((cx, .10 + (h - .1) / 2, f - .001), (dw - .03, h - .16, .020), 'paint', tuple(q * 1.06 for q in tint), .004); hx = cx + (dw / 2 - .06) * (1 if i == 0 and k == 2 else -1 if k == 2 else 1); s.box((hx, h * .52, f + .016), (.028, .16, .014), 'steel', r=.005); s.cyl((hx, h * .52 + .11, f + .008), (hx, h * .52 + .11, f + .016), .012, 'steel', n=12)
            for q in range(7): s.box((cx, .22 + q * .032, f + .011), (dw * .62, .012, .008), 'rubber', BLACK, .002)
            for q in (.2, .5, .8): s.cyl((cx - (hx - cx) / abs(hx - cx) * (dw / 2 - .012), h * q, f + .008), (cx - (hx - cx) / abs(hx - cx) * (dw / 2 - .012), h * q + .07, f + .008), .008, 'steel', n=8)
            if kind == 1:
                for r_ in range(3):
                    for c_ in range(4): p = V((cx + (c_ - 1.5) * dw * .17, h * .66 + r_ * .10, f + .010)); s.box(p, (.036, .06, .012), 'plastic', DARK, .003); s.box(p + V((0, .012 if s.q.random() < .8 else -.012, .010)), (.014, .024, .014), 'plastic', s.q.choice((WHITE, RED, YEL)), .003)
            if kind == 2:
                for r_ in range(2): s.gauge((cx + (r_ - .5) * dw * .42, h * .80, f + .010), Z, dw * .15, s.q.uniform(.3, .75), False)
                for r_ in range(5): s.cyl((cx + (r_ - 2) * dw * .15, h * .66, f + .010), (cx + (r_ - 2) * dw * .15, h * .66, f + .026), .012, ['plastic', 'glow', 'plastic', 'red', 'plastic'][r_], [(.1, .5, .15), WHITE, YEL, WHITE, DARK][r_], n=14)
        s.sign('id', (0, h - .10, f + .009), Z, w=min(.18, w * .4)); s.M = K; r = math.radians(yaw); c = V((x + math.sin(r) * d / 2, 0, z + math.cos(r) * d / 2)); a = abs(math.cos(r)) > .7; s.block(c.x - (w if a else d) / 2, c.x + (w if a else d) / 2, c.z - (d if a else w) / 2, c.z + (d if a else w) / 2, .04)
    def mug(s, c, tint, tea=True):
        c = V(c); s.lathe(c, Y, [(.028, 0), (.036, .003), (.039, .088), (.040, .094), (.036, .094), (.034, .086), (.032, .012)], 'ceramic', tint, 22); s.pipe([c + V((.037, .078, 0)), c + V((.066, .076, 0)), c + V((.064, .026, 0)), c + V((.036, .022, 0))], .005, 'ceramic', tint, 8, .018)
        if tea: s.lathe(c + Y * .07, Y, [(.0345, 0), (.001, .0005)], 'plastic', (.10, .045, .015), 20, caps=(False, True))
    def clip(s, c, yaw=0., flat=True, tilt=90.):
        K = s.M; s.M = K @ Matrix.Translation(c) @ Matrix.Rotation(math.radians(yaw), 4, 'Y') @ Matrix.Rotation(math.radians(-90 if flat else 0), 4, 'X'); s.box((0, 0, .003), (.23, .32, .005), 'plastic', (.30, .17, .08), .002); [s.box((s.q.uniform(-.003, .003), -.012, .006 + i * .0012), (.205, .285, .001), 'plastic', (1.1, 1.1, 1.05), 0) for i in range(3)]; s.box((0, .145, .012), (.11, .03, .012), 'steel', r=.004)
        for i in range(12): s.box((-.02 + (i % 3) * -.006, .10 - i * .017, .0092), (.13 + .02 * (i % 4), .0035, .0004), 'paint', BLACK, 0)
        s.M = K
    def wrench(s, c, yaw=0., L=.3, tilt=0.):
        K = s.M; s.M = K @ at(*c, yaw) @ Matrix.Rotation(math.radians(tilt), 4, 'Z'); s.box((0, .007, 0), (L * .8, .010, L * .075), 'steel', r=.004); s.lathe((L * .42, .0, 0), Y, [(L * .035, .001), (L * .085, .001), (L * .085, .015), (L * .035, .015), (L * .035, .001)], 'steel', n=18, caps=(False, False)); [s.box((-L * .43, .007, q * L * .055), (L * .13, .014, L * .045), 'steel', r=.004, rot=Matrix.Rotation(q * .25, 3, 'Y')) for q in (-1, 1)]; s.M = K
    def toolbox(s, c, yaw=0., tint=RED, open_=True):
        K = s.M; s.M = K @ at(*c, yaw); w, h, d, t = .56, .20, .26, .006; s.box((0, t / 2, 0), (w, t, d), 'paint', tint, .002); [s.box((q * w / 2, h / 2, 0), (t, h, d), 'paint', tint, .002) for q in (-1, 1)]; [s.box((0, h / 2, q * d / 2), (w, h, t), 'paint', tint, .002) for q in (-1, 1)]; [s.box((q * .17, h * .85, d / 2 + .008), (.03, .05, .010), 'steel', r=.003) for q in (-1, 1)]
        if open_:
            f = Matrix.Rotation(math.radians(-105), 3, 'X'); s.box((0, h + .11, -d / 2 - .035), (w, .012, d), 'paint', tint, .004, f)
            for i in range(9): s.box((-.23 + i * .057, h - .035 + s.q.uniform(-.02, .012), s.q.uniform(-.04, .04)), (s.q.uniform(.012, .026), .016, .19), 'steel', r=.005, rot=Matrix.Rotation(s.q.uniform(-.2, .2), 3, 'Y')); s.cyl((-.23 + i * .057, h - .03, .02), (-.23 + i * .057, h - .015, .10), .014, 'plastic', s.q.choice((YEL, RED, (.1, .3, .6))), 10)
        else: s.box((0, h + .015, 0), (w + .01, .05, d + .01), 'paint', tint, .010)
        s.pipe([(-.10, h + .04, 0), (-.10, h + .09, 0), (.10, h + .09, 0), (.10, h + .04, 0)], .009, 'steel', n=10, bend=.03) if not open_ else None; s.M = K
    def drum(s, x, z, y=0., tint=(.10, .25, .42), r=.29, h=.88, lid=True):
        s.lathe((x, y, z), Y, [(r - .02, .0), (r, .004), (r, h * .30), (r + .012, h * .32), (r + .012, h * .345), (r, h * .365), (r, h * .63), (r + .012, h * .65), (r + .012, h * .675), (r, h * .695), (r, h - .012), (r + .006, h - .006), (r + .004, h), (r - .012, h), (r - .016, h - .014)], 'paint', tint, 32); s.cyl((x + r * .6, y + h - .016, z), (x + r * .6, y + h + .008, z), .028, 'steel', n=8); s.cyl((x - r * .6, y + h - .016, z), (x - r * .6, y + h + .002, z), .018, 'steel', n=8); s.A['posts'].append([round(x, 3), round(z, 3), r])
    def coil(s, c, ax, R_, r, turns, tint=WHITE, mat='rubber'):
        c, ax = V(c), V(ax).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); k = 16; s.pipe([c + (u * math.cos(i * 2 * pi / k) + w * math.sin(i * 2 * pi / k)) * (R_ - r * 1.6 * (i // (k * 3))) + ax * r * 2.1 * ((i / k) % 3) for i in range(int(turns * k))], r, mat, tint, 8, r, 1)
    def spring(s, a, b, R_, r, turns, tint=YEL, mat='paint'):
        a, b = V(a), V(b); ax = (b - a).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); k = 12; N = int(turns * k); s.pipe([a.lerp(b, i / N) + (u * math.cos(i * 2 * pi / k) + w * math.sin(i * 2 * pi / k)) * R_ for i in range(N + 1)], r, mat, tint, 8, r, 1)
    def bellows(s, c, ax, r, L, n=9, tint=WHITE, mat='steel'):
        P = [(r, -L / 2)]
        for i in range(n): a = -L / 2 + L * (i + .2) / n; P += [(r + .01, a), (r * 1.14 + .012, a + L * .25 / n), (r * 1.14 + .012, a + L * .4 / n), (r + .01, a + L * .7 / n)]
        s.lathe(c, ax, P + [(r, L / 2)], mat, tint, 28, caps=(False, False)); [s.flange(V(c) + V(ax).normalized() * q * L / 2, ax, r) for q in (-1, 1)]
    def piston(s, a, b, r, k=.55, tint=YEL, rod=.55):
        """barrel from a, rod out to b, eyes at both ends"""
        a, b = V(a), V(b); d = (b - a).normalized(); L = (b - a).length; m = a + d * L * k; s.lathe(a, d, [(r * .7, r * .8), (r, r), (r, L * k - r * .3), (r * 1.14, L * k - r * .25), (r * 1.14, L * k), (r * .7, L * k + r * .1)], 'paint', tint, 28); s.bolts(m, d, r * .9, 8, r * .09, r * .09); s.cyl(m, b - d * r * .5, r * rod, 'steel', n=24); u = d.cross(Y if abs(d.y) < .9 else X).normalized()
        for p in (a, b): s.cyl(p - u * r * .7, p + u * r * .7, r * .8, 'paint', IRON, 24); s.cyl(p - u * r * .95, p + u * r * .95, r * .35, 'steel', n=14)
        w = u.cross(d); [s.cyl(a + d * L * k * q + w * r * .9, a + d * L * k * q + w * r * 1.35, r * .16, 'steel', n=10) for q in (.2, .85)]; s.cyl(a + d * L * k * .2 + w * r * 1.25, a + d * L * k * .85 + w * r * 1.25, r * .09, 'steel', n=8); return m, w
    def gear(s, c, ax, R_, teeth, w, tint=IRON, hub=.2, spokes=6, mat='paint', rim=.16, turn=0., bore=True):
        c, a = V(c), V(ax).normalized(); u = a.orthogonal().normalized() if abs(a.z) < .9 else X; v = a.cross(u); m = 2 * R_ / (teeth + 2); P = []
        for i in range(teeth):
            for f, q in ((-.27, -1.2), (-.24, -.9), (-.17, .55), (-.12, 1.), (.12, 1.), (.17, .55), (.24, -.9), (.27, -1.2)): P.append(((i + f + turn) * 2 * pi / teeth, R_ - m + q * m))
        n = len(P); ri = R_ * (1 - rim) - m; O = lambda k, h, inner=False: [c + (u * math.cos(t) + v * math.sin(t)) * (ri if inner else r * k) + a * h for t, r in P]; e = min(.012, w * .1)
        s.loft([O(1, -w / 2, True), O(1 - e / R_, -w / 2), O(1, -w / 2 + e), O(1, w / 2 - e), O(1 - e / R_, w / 2), O(1, w / 2, True), O(1, -w / 2, True)], mat, tint, (False, False)); s.lathe(c, a, [(ri + .002, -w * .32), (ri - R_ * .03, -w * .30), (ri - R_ * .03, w * .30), (ri + .002, w * .32)][::-1] if False else [(ri + .002, w * .32), (ri - R_ * .03, w * .30), (ri - R_ * .03, -w * .30), (ri + .002, -w * .32)], mat, tint, 48, caps=(False, False))
        H = R_ * hub; s.lathe(c, a, [(H * .55, -w * .75), (H, -w * .72), (H, -w * .4), (H * 1.15, -w * .3), (H * 1.15, w * .3), (H, w * .4), (H, w * .72), (H * .55, w * .75)], mat, tint, 36); s.bolts(c + a * w * .74, a, H * .78, 10, H * .06, H * .06)
        for i in range(spokes):
            t = (i + .5) * 2 * pi / spokes; d = u * math.cos(t) + v * math.sin(t); f = Matrix((d, a.cross(d), a)).transposed(); L = ri - H; k = lambda x, b, h: [c + d * (H * .9 + x * (L + H * .1)) + a.cross(d) * y * b + a * z * h for y, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; s.loft([k(0, H * .42, w * .30), k(.12, H * .30, w * .26), k(.88, H * .24, w * .22), k(1., H * .40, w * .26)], mat, tint)
    def lining(s, a, b, h, tiers, holes=(), w=1.5, skirt=ORANGE, rib=0., rt=DARK, back=BLACK):
        """tiers: (from, to, tint, mat); plates with screws on a dark back, a coloured rail, ribs"""
        a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); f = Matrix((d, Y, n)).transposed(); k = max(1, round(L / w)); pw = L / k; s.wall((a.x, a.z), (b.x, b.z), 0, h, 'rubber', back, holes, 2.4)
        for i in range(k):
            for y0, y1, t, mat in tiers:
                seg = [(i * pw + .005, (i + 1) * pw - .005)]
                for q in holes:
                    if y0 < q[3] and y1 > q[2]: seg = [e for g in seg for e in ((g[0], min(g[1], q[0] - .09)), (max(g[0], q[1] + .09), g[1])) if e[1] - e[0] > .05]
                for g0, g1 in seg:
                    s.box(a + d * (g0 + g1) / 2 + Y * (y0 + y1) / 2 + n * .014, (g1 - g0, y1 - y0 - .010, .026), mat, tuple(q * s.q.uniform(.93, 1.05) for q in t), .006, f, 1)
                    if g1 - g0 > .4 and y1 - y0 > .4: [s.lathe(a + d * x + Y * y + n * .027, n, [(.009, 0), (.008, .004)], 'steel', n=7) for x in (g0 + .05, g1 - .05) for y in (y0 + .06, y1 - .06)]
        if skirt:
            seg = [(0, L)]
            for q in holes: seg = [e for g in seg for e in ((g[0], min(g[1], q[0] - .09)), (max(g[0], q[1] + .09), g[1])) if e[1] - e[0] > .05]
            for g0, g1 in seg: s.box(a + d * (g0 + g1) / 2 + Y * .06 + n * .016, (g1 - g0, .12, .028), 'steel', r=.003, rot=f); s.box(a + d * (g0 + g1) / 2 + Y * 1.05 + n * .020, (g1 - g0, .085, .034), 'paint', skirt, .005, f)
        if rib:
            for i in range(int(L / rib) + 1):
                x = min(L - .12, max(.12, i * L / int(L / rib)))
                if any(q[0] - .25 < x < q[1] + .25 for q in holes): continue
                s.box(a + d * x + Y * h / 2 + n * .10, (.10, h, .20), 'paint', rt, .010, f); s.box(a + d * x + Y * h / 2 + n * .205, (.24, h, .022), 'paint', rt, .006, f); [s.hexb(a + d * (x + q * .085) + Y * y + n * .216, n, .012) for q in (-1, 1) for y in [.25 + j * .55 for j in range(int(h / .55))]]
    def door(s, w=1.4, h=2.2, t=(-.30, .06), tint=YEL):
        for q in (-1, 1): s.box((q * (w / 2 + .05), h / 2, sum(t) / 2), (.10, h, t[1] - t[0]), 'steel', r=.008); s.box((q * (w / 2 + .05), h * .5, t[1] + .003), (.07, h * .9, .004), 'paint', tint, .001); [s.hexb((q * (w / 2 + .05), y, t[1] + .005), Z, .010) for y in (.15, .8, 1.45, 2.05)]
        s.box((0, h + .05, sum(t) / 2), (w + .2, .10, t[1] - t[0]), 'steel', r=.008); s.box((0, -.012, sum(t) / 2), (w, .03, t[1] - t[0]), 'steel', r=.003); s.floor(-w / 2, w / 2, -.5, .3)
        s.box((0, h / 2, -.31), (w + .02, h, .05), 'paint', GREY, .006) ; s.box((0, h * .45, -.283), (w, .10, .004), 'paint', tint, 0)      # its leaf, shut
    def extinguisher(s, p, n):
        p, n = V(p), V(n); c = p + n * .10; s.lathe(c - Y * .25, Y, [(.07, 0), (.075, .006), (.075, .40), (.06, .45), (.022, .48), (.022, .51)], 'paint', RED, 26); s.box(c + Y * .285, (.03, .05, .06), 'steel', r=.005); s.pipe([c + Y * .27, c + Y * .25 + n.cross(Y) * .09, c - Y * .1 + n.cross(Y) * .10], .009, 'rubber', WHITE, 8, .05); [s.box(p + n * .06 + Y * y, tuple(abs(q) for q in (n * .11 + n.cross(Y) * .165 + Y * .02)), 'steel', r=.004) for y in (-.12, .12)]
    def beacon(s, x, y, z, down=True):
        s.lathe((x, y, z), (0, -1, 0), [(.08, -.05), (.08, 0), (.06, .004)], 'paint', DARK, 24); s.lathe((x, y - .004, z), (0, -1, 0), [(.052, 0), (.052, .06), (.04, .085), (0, .092)], 'red', WHITE, 20); s.A['beacons'].append([x, round(y - .11, 3), z]); [s.pipe([V((x, y - .02, z)) + V((math.cos(t), 0, math.sin(t))) * .07, V((x, y - .11, z)) + V((math.cos(t), 0, math.sin(t))) * .068, V((x, y - .13, z))], .004, 'steel', n=6, bend=.03) for t in (0, pi / 2, pi, pi * 1.5)]
    def bay(s, a, b, n=(0, -1, 0), w=.18, on=True):
        """industrial lamp: housing, end caps, guard wires"""
        a, b, n = V(a), V(b), V(n).normalized(); d = (b - a).normalized(); t = d.cross(n); f = Matrix((d, n, t)).transposed(); L = (b - a).length; c = (a + b) / 2; s.box(c - n * .055, (L + .10, .10, w + .10), 'paint', GREY, .012, f); s.lamp(a, b, n, w, on=on)
        for i in range(int(L / .16) + 1): p = a + d * min(L, i * .16); s.pipe([p + t * (w / 2 + .03), p + t * (w / 2 + .02) + n * .05, p - t * (w / 2 + .02) + n * .05, p - t * (w / 2 + .03)], .003, 'steel', n=5, bend=.02, k=2)
        for q in (-.3, .3): s.cyl(c + d * L * q - n * .10, c + d * L * q - n * .34, .008, 'steel', n=6)
    def stool(s, x, z, tint=BLACK):
        s.cyl((x, .48, z), (x, .53, z), .17, 'rubber', WHITE, 26, .018); s.cyl((x, .06, z), (x, .48, z), .022, 'steel', n=14); s.ring((x, .22, z), Y, .15, .010, 'steel', n=26); [s.pipe([(x, .10, z), (x + math.cos(t) * .22, .055, z + math.sin(t) * .22)], .014, 'steel', n=8) for t in (i * 2 * pi / 5 for i in range(5))]; [s.cyl((x + math.cos(t) * .22, .0, z + math.sin(t) * .22), (x + math.cos(t) * .22, .06, z + math.sin(t) * .22), .020, 'rubber', WHITE, 10) for t in (i * 2 * pi / 5 for i in range(5))]; [s.cyl((x, .22, z), (x + math.cos(t) * .15, .22, z + math.sin(t) * .15), .007, 'steel', n=6) for t in (0, 2.1, 4.2)]
    def hazard(s, a, b, y=.002, w=.09):                  # striped line on the floor
        a, b = V((a[0], y, a[1])), V((b[0], y, b[1])); L = (b - a).length; d = (b - a) / L; k = max(1, round(L / 1.35))
        for i in range(k): s.sign('stripes', a + d * L * (i + .5) / k, Y, d.cross(Y) * -1, w=L / k, lift=.0005)
    def ceiling(s, x0, x1, z0, z1, y, step=3., tint=DARK, along='x', mat='panel'):
        s.deck(x0, x1, z0, z1, y, mat, up=False, tint=(.7, .7, .7)); n = int(((z1 - z0) if along == 'x' else (x1 - x0)) / step)
        for i in range(n + 1):
            p = (z0 if along == 'x' else x0) + i * ((z1 - z0) if along == 'x' else (x1 - x0)) / n; p = min(max(p, (z0 if along == 'x' else x0) + .12), (z1 if along == 'x' else x1) - .12)
            for dy, w, h in ((.0, .24, .022), (.12, .05, .24), (.24, .24, .022)): s.box(((x0 + x1) / 2, y - .02 - dy, p) if along == 'x' else (p, y - .02 - dy, (z0 + z1) / 2), (x1 - x0, h, w) if along == 'x' else (w, h, z1 - z0), 'paint', tint, .004)


def hoist(R, x, z0, z1, y, zc, drop, tint=YEL):
    """rail under the ceiling, trolley, chain and hook"""
    for dy, w, h in ((0, .16, .018), (.09, .016, .18), (.18, .16, .018)): R.box((x, y - dy, (z0 + z1) / 2), (w, h, z1 - z0), 'paint', tint, .003)
    c = V((x, y - .18, zc)); [R.cyl(c + V((q * .015, .035, k)), c + V((q * .06, .035, k)), .035, 'steel', n=18) for q in (-1, 1) for k in (-.12, .12)]; [R.box(c + V((q * .075, -.05, 0)), (.014, .24, .36), 'paint', tint, .004) for q in (-1, 1)]; R.box(c - Y * .26, (.24, .22, .44), 'paint', tint, .025); R.cyl(c - Y * .26 + Z * .22, c - Y * .26 + Z * .38, .085, 'paint', IRON, 22)
    n = int(drop / .038)
    for i in range(n): p = c - Y * (.38 + i * .038); d = X if i % 2 else Z; R.pipe([p + Y * .025 + d * .011, p + Y * .025 - d * .011, p - Y * .025 - d * .011, p - Y * .025 + d * .011, p + Y * .025 + d * .011], .0045, 'steel', n=5, bend=.010, k=2)
    p = c - Y * (.38 + n * .038 + .02); R.box(p - Y * .05, (.09, .12, .07), 'paint', tint, .014); R.pipe([p - Y * .10, p - Y * .19, p + V((.075, -.24, 0)), p + V((.10, -.32, 0)), p + V((.03, -.39, 0)), p + V((-.06, -.36, 0)), p + V((-.075, -.29, 0))], .016, 'steel', n=12, bend=.045); return p


if __name__ == '__main__':
    R = Mach(11); X0, X1, D_, H = -5.7, 5.7, 17.4, 4.4; A = R.A; COLD, HOT, MINT, TEAL = (.05, .20, .40), (.60, .17, .03), (.62, .72, .66), (.06, .19, .20)
    dh = [(0 - X0 - .7, 0 - X0 + .7, 0, 2.2)]; T = [(.12, 1.0, TEAL, 'paint'), (1.10, 2.5, MINT, 'paint'), (2.51, H, MINT, 'paint')]
    R.lining((X0, 0), (X1, 0), H, T, dh, skirt=COLD, rib=5.7); R.lining((X1, 0), (X1, D_), H, T, skirt=COLD, rib=2.9); R.lining((X1, D_), (X0, D_), H, T, skirt=COLD, rib=3.8); R.lining((X0, D_), (X0, 0), H, T, skirt=COLD, rib=2.9); R.door()
    # floor: rubber, and a drained trench under gratings down the middle
    TX0, TX1 = .45, 1.35; R.deck(X0, TX0, 0, D_, 0, 'rubber', tint=(2.2, 2.4, 2.3)); R.deck(TX1, X1, 0, D_, 0, 'rubber', tint=(2.2, 2.4, 2.3)); R.deck(TX0, TX1, 0, 1.2, 0, 'rubber', tint=(2.2, 2.4, 2.3)); R.deck(TX0, TX1, 16.8, D_, 0, 'rubber', tint=(2.2, 2.4, 2.3)); R.deck(TX0, TX1, 1.2, 16.8, -.55, 'steel', tint=(.4, .4, .4)); R.wall((TX0, 16.8), (TX0, 1.2), -.55, 0, 'paint', TEAL); R.wall((TX1, 1.2), (TX1, 16.8), -.55, 0, 'paint', TEAL)
    for i in range(12): R.grate(TX0 + .01, TX1 - .01, 1.2 + i * 1.3 + .005, 1.2 + (i + 1) * 1.3 - .005, .0, .034)
    for r, x, y, t in ((.11, .68, -.36, COLD), (.11, 1.02, -.36, HOT), (.03, 1.22, -.44, WHITE)): R.run([(x, y, 1.25), (x, y, 16.75)], r, t, 'paint' if r > .05 else 'steel', every=2.6 if r > .05 else 0)
    R.quad((TX0, -.52, 1.2), (TX0, -.52, 16.8), (TX1, -.52, 16.8), (TX1, -.52, 1.2), 'water')
    R.lamp((.86, -.10, 2.0), (.86, -.10, 6.0), (0, -1, 0), .03, 'glow', False); R.lamp((.86, -.10, 11), (.86, -.10, 15.0), (0, -1, 0), .03, 'glow', False)
    R.floor(X0, X1, 0, D_); R.ceiling(X0, X1, 0, D_, H, 2.9)
    # three pumps and one laid open
    def pump(z, n, open_=False):
        x = -2.35; R.box((x, .10, z), (3.3, .20, 1.5), 'stone', (1.2, 1.2, 1.2), .012); R.box((x, .235, z), (3.0, .07, 1.1), 'paint', IRON, .008); [(R.hexb((x + a, .27, z + b), Y, .022, .025), R.cyl((x + a, .27, z + b), (x + a, .33, z + b), .010, 'steel', n=8)) for a in (-1.4, -.5, .5, 1.4) for b in (-.48, .48)]
        [R.sign('stripes', (x + q * .83, .10, z + .751), Z, w=1.6) for q in (-1, 1)]; ax = z; y = .92; cx = x + .75; t = COLD if n % 2 else (.05, .26, .30)
        # volute: a horn that grows round the wheel and leaves upwards
        N = 40; ring = []
        for i in range(N + 1):
            a = -pi * .5 - .0 + i * 2 * pi / N; g = .10 + .13 * i / N; c = V((cx, y, z)) + V((0, math.sin(a), math.cos(a))) * (.36 + g * .45); o = V((0, math.sin(a), math.cos(a))); ring.append([c + (o * math.cos(k) + X * math.sin(k)) * g for k in (j * pi / 9 for j in range(18))])
        R.loft(ring, 'paint', t); R.lathe((cx - .17, y, z), X, [(.10, -.10), (.20, -.08), (.23, -.02), (.42, 0), (.44, .04), (.44, .30), (.42, .34)] + ([(.30, .34), (.29, .20), (.10, .19)] if open_ else [(.27, .36), (.22, .40), (.21, .46)]), 'paint', t, 40)
        R.bolts((cx + .17, y, z), X, .385, 12, .018, .02) if not open_ else [R.cyl((cx + .15, y + math.sin(a) * .385, z + math.cos(a) * .385), (cx + .24, y + math.sin(a) * .385, z + math.cos(a) * .385), .011, 'steel', n=8) for a in (i * pi / 6 for i in range(12))]
        [R.box((cx, .43, z + q * .28), (.36, .36, .06), 'paint', t, .010) for q in (-1, 1)]
        R.motor((x - .35, y, z), -X, .33, .95, (.60, .30, .05) if n != 2 else (.22, .30, .32)); [R.box((x - .8 + a, .42, z + b), (.16, .32, .08), 'paint', IRON, .008) for a in (-.3, .3) for b in (-.22, .22)]
        R.cyl((x - .36, y, z), (cx - .24, y, z), .05, 'steel', n=20); g = [(x - .28, cx - .32)]
        R.loft([[V((q, y + math.sin(a) * .20 if a >= 0 and a <= pi else .30, z + math.cos(a) * .20)) for a in [i * pi / 14 for i in range(15)] + [pi + .01, 2 * pi - .01]] for q in (g[0][0], g[0][1])], 'paint', YEL); [R.box(((g[0][0] + g[0][1]) / 2, y + .20 * math.sin(a), z + .203 * math.cos(a)), (.32, .008, .012), 'rubber', BLACK, 0, Matrix.Rotation(-a, 3, 'X')) for a in (.35, .6, .85, 2.3, 2.55, 2.8)]
        # suction from the trench, delivery to the main overhead
        if not open_: R.run([(cx + .28, y, z), (1.02 - .0, y, z), (1.02, -.25, z)], .15, HOT, fl=((0, .12), (1, .42))); R.valve((.20, y, z), X, -Z if n == 3 else Z, .15, HOT)
        else: R.flange((.45, y, z), X, .15); R.cyl((.40, y, z), (.44, y, z), .20, 'paint', RED, 26); R.run([(.45, y, z), (1.02, y, z), (1.02, -.25, z)], .15, HOT)
        e = V((cx, y + .36, z + .40)); R.run([(cx, y, z + .56), (cx, 3.55, z + .56)], .16, COLD, fl=((0, .22), (0, .93))); R.bellows((cx, 2.02, z + .56), Y, .16, .42, 8); R.valve((cx, 2.72, z + .56), Y, X, .16, COLD, hand=.24); R.gauge((cx + .17, 1.66, z + .56), X, .055, .1 if open_ else .62, False); R.gauge((cx - .1, y + .55, z + .02), V((.6, .3, 0)), .06, 0. if open_ else .55)
        R.box((x - .9, 1.55, z - .62), (.26, .34, .12), 'paint', GREY, .012); R.cyl((x - .9, .20, z - .62), (x - .9, 1.4, z - .62), .025, 'steel', n=12); [R.cyl((x - .9 + q * .07, 1.60, z - .68), (x - .9 + q * .07, 1.60, z - .71), .024, 'plastic', c, 16) for q, c in ((-1, (.05, .5, .12)), (1, RED))]; R.cable((x - .9, 1.40, z - .60), (x - .8, y + .38, z), .016, .15)
        R.block(x - 1.65, x + 1.65, z - .75, z + .75); R.sign('n%d' % (n + 1), (x - 1.3, .10, z - .752), -Z)
    for n, z in enumerate((3.2, 6.6, 10.0, 13.4)): pump(z, n, n == 2)
    R.run([(-1.6, 3.62, .6), (-1.6, 3.62, 17.2)], .24, COLD, every=3.3, ft=COLD); R.run([(-2.5, 3.72, .6), (-2.5, 3.72, 17.2)], .17, HOT, every=3.3, ft=HOT); R.run([(-3.1, 3.78, .5), (-3.1, 3.78, 17.3)], .07, (.10, .30, .17), every=0)
    for z in (1.2, 4.7, 8.3, 11.8, 15.4):
        R.box((-2.2, 3.40, z), (2.6, .08, .10), 'paint', DARK, .006); [R.cyl((q, 3.44, z), (q, H - .28, z), .014, 'steel', n=8) for q in (-3.4, -1.0)]
        for x, r in ((-1.6, .24), (-2.5, .17)): R.pipe([(x - r - .02, 3.44, z), (x - r - .015, 3.65, z), (x, 3.65 + r + .09, z), (x + r + .015, 3.65, z), (x + r + .02, 3.44, z)], .011, 'steel', n=6, bend=r)
    # what came out of the third pump
    bx, bz = -3.6, 8.32; [R.box((bx, .74, bz + q * .22), (1.5, .05, .20), 'stone', (1.6, 1.0, .5), .006) for q in (-1, 0, 1)]; [R.pipe([(bx + a, 0, bz + q * .30), (bx + a, .70, bz + q * .22)], .02, 'paint', YEL, 10) for a in (-.6, .6) for q in (-1, 1)]; [R.cyl((bx + a, .30, bz - .27), (bx + a, .30, bz + .27), .014, 'paint', YEL, 8) for a in (-.6, .6)]; R.block(bx - .75, bx + .75, bz - .32, bz + .32)
    c = V((bx + .30, .775, bz)); R.lathe(c, Y, [(.24, 0), (.245, .012), (.12, .02), (.06, .03), (.05, .12), (.02, .125)], 'steel', BRASS, 36)
    for i in range(7): a0 = i * 2 * pi / 7; P = [(c + V((math.cos(a0 + k * .16) * (.06 + k * .030), .02, math.sin(a0 + k * .16) * (.06 + k * .030)))) for k in range(7)]; R.loft([[p + Y * h + V((-math.sin(a0), 0, math.cos(a0))) * o for h, o in ((0, -.004), (0, .004), (.085 - k * .007, .004), (.085 - k * .007, -.004))] for k, p in enumerate(P)], 'steel', BRASS)
    R.ring((bx - .28, .785, bz + .1), Y, .15, .009, 'rubber', n=36); R.ring((bx - .24, .80, bz + .06), Y, .12, .007, 'rubber', (14, 4, .5), n=36); R.wrench((bx - .42, .766, bz - .18), 25, .36); R.wrench((bx - .1, .766, bz - .22), -12, .26); R.mug((bx - .64, .765, bz + .2), (.80, .70, .45)); [R.hexb((bx + .02 + R.q.uniform(-.08, .08), .766, bz - .05 + R.q.uniform(-.1, .1)), Y, .016, .02) for i in range(9)]
    R.lathe((-3.0, .40, 9.02), V((.0, .35, -1)), [(.15, 0), (.43, .01), (.44, .05), (.27, .07), (.21, .15), (.15, .15), (.15, 0)], 'paint', COLD, 40, caps=(False, False)); R.toolbox((-4.35, 0, 9.0), 70); R.box((-3.9, .0025, 9.1), (.9, .003, .5), 'cloth', (.35, .30, .26), .001, Matrix.Rotation(.2, 3, 'Y')); R.wrench((-3.8, .004, 9.05), 80, .42)
    # right side: heat exchangers on saddles, one above the other
    for y, t, zz in ((.95, HOT, 9.6), (2.25, COLD, 9.6)):
        r = .46; R.lathe((4.45, y, zz - 3.2), Z, [(.02, -.36), (.25, -.33), (.42, -.20), (r, 0), (r, .10), (r + .09, .105), (r + .09, .19), (r, .195), (r, 6.2), (r + .09, 6.205), (r + .09, 6.29), (r, 6.3), (.42, 6.5), (.25, 6.63), (.02, 6.66)], 'paint', (.60, .62, .60), 44); [R.bolts((4.45, y, zz - 3.2 + q), s_ * Z, r + .055, 20, .014, .02) for q, s_ in ((.19, 1), (.105, -1), (6.29, 1), (6.205, -1))]
        for q in (-2.2, 0, 2.2): R.box((4.45, (y - r) / 2 if y < 1 else y - r - .14, zz + q), (.86, max(.1, y - r) if y < 1 else .30, .16), 'paint', IRON, .008); R.lathe((4.45, y, zz + q - .04), Z, [(r + .001, 0), (r + .012, .001), (r + .012, .08), (r + .001, .081)], 'steel', n=44, caps=(False, False))
        for q in (-2.7, 2.7): R.run([(4.45 - r * .6, y, zz + q), (3.55, y, zz + q), (3.55, 3.5 if q < 0 else -.0, zz + q + (0 if y < 1 else .42 * (1 if q > 0 else -1)))], .10, t, fl=((0, .7),)); 
        R.gauge((4.45 - r - .02, y + .1, zz + .4), -X, .07, .5 if y > 1 else .8, False); R.sign('id', (4.45 - r - .005, y, zz - 1.1), -X, w=.34)
        for q in (-1.4, 1.5): R.cyl((4.45 - r - .0, y - .2, zz + q), (4.45 - r - .05, y - .24, zz + q), .03, 'steel', n=8)
    R.block(3.9, 5.7, 6.0, 13.2); R.run([(3.5, 3.62, 1.0), (3.5, 3.62, 16.6)], .13, COLD, every=3.2); R.run([(3.98, 3.72, 1.0), (3.98, 3.72, 16.6)], .10, HOT, every=3.2); [(R.box((3.75, 3.44, z), (1.1, .06, .08), 'paint', DARK, .005), [R.cyl((q, 3.46, z), (q, H - .27, z), .012, 'steel', n=6) for q in (3.25, 4.25)]) for z in (1.3, 4.6, 8.0, 11.4, 14.8)]
    # left wall: manifold with its row of wheels
    R.run([(-5.32, .75, 1.6), (-5.32, .75, 16.2)], .11, (.10, .30, .17), every=3.0); R.run([(-5.32, 1.75, 1.6), (-5.32, 1.75, 16.2)], .11, COLD, every=3.0)
    for i in range(6): z = 2.7 + i * 2.35; R.run([(-5.32, .75, z), (-5.32, 1.75, z)], .06, (.10, .30, .17)); R.valve((-5.32, 1.25, z), Y, X, .06, (.10, .30, .17), hand=.13); R.gauge((-5.18, 2.02, z), X, .055, R.q.uniform(.3, .8)); R.run([(-5.32, 1.75, z + .4), (-5.32, 3.0, z + .4), (-5.32, 3.6, z + .4), (-3.1, 3.78, z + .4)], .035, WHITE, 'steel', n=12); R.sign('id', (-5.665, 2.36, z), X, w=.2)
    # by the door: the desk, cabinets, what the watch keeps at hand
    R.cabinet(-4.9, .03, 0, .8, 2.1, .45, (.30, .36, .34), 1); R.cabinet(-4.05, .03, 0, .8, 2.1, .45, (.30, .36, .34), 2); R.cabinet(4.9, .03, 0, .8, 2.1, .45, (.30, .36, .34), 1)
    R.M = at(5.66, 0, 3.4, -90); R.box((0, .86, .34), (2.4, .05, .66), 'stone', (1.3, 1.3, 1.3), .008); [R.box((q, .42, .32), (.05, .84, .58), 'paint', TEAL, .006) for q in (-1.15, 0, 1.15)]; R.box((0, .42, .06), (2.3, .7, .02), 'paint', TEAL, .003); [(R.box((.58, .74 - k * .2, .62), (1.02, .18, .03), 'paint', (.30, .36, .34), .005), R.box((.58, .74 - k * .2, .645), (.2, .02, .02), 'steel', r=.004)) for k in range(3)]
    for q, k in ((-.72, 'pwr'), (.02, 'sys')): R.screen((q, 1.45, .10), Z, .66, .40, k)
    R.box((0, 1.98, .06), (2.2, .03, .12), 'paint', DARK, .004); R.lamp((-.9, 1.955, .09), (.9, 1.955, .09), (0, -1, .2), .03, frame=False, on=False); R.box((-.6, .895, .36), (.46, .022, .16), 'plastic', DARK, .006); [R.box((-.8 + i * .03, .909, .30 + j * .03), (.024, .008, .024), 'plastic', (.55, .55, .53), .003, seg=1) for i in range(14) for j in range(4)]; R.clip((.36, .886, .38), 12); R.mug((.80, .886, .30), (.10, .32, .42)); R.mug((.93, .886, .46), (.82, .80, .74), False); R.lathe((1.05, .886, .22), Y, [(.05, 0), (.055, .02), (.02, .03), (.015, .30), (.012, .31)], 'steel', n=18)
    R.M = Matrix.Identity(4); R.block(4.95, 5.7, 2.2, 4.6); R.stool(4.45, 3.1); R.A['posts'].append([4.45, 3.1, .18])
    for i in range(3): z = 5.0 + i * .22; R.pipe([(5.66, 1.75, z), (5.58, 1.74, z), (5.57, 1.79, z)], .006, 'steel', n=8, bend=.02); R.ring((5.58, 1.62, z), X, .085, .010, 'plastic', (YEL, RED, DARK)[i], 24); [R.cyl((5.555, 1.54, z + q * .075), (5.605, 1.54, z + q * .075), .034, 'plastic', DARK, 16) for q in (-1, 1)]      # ear muffs
    R.extinguisher((5.66, 1.0, 15.4), -X); R.sign('deck', (1.9, 2.75, .028), Z, w=1.2); R.sign('pipe1', (-1.36, 3.62, 2.4), X, Y, w=.4); R.sign('pipe2', (4.09, 3.72, 5.5), X, w=.3)
    # far end: tank, hoses, drums, spare gaskets
    R.lathe((-3.9, 0, 16.2), Y, [(.62, 0), (.66, .02), (.66, .10), (.60, .14), (.60, 2.2), (.55, 2.42), (.35, 2.55), (.10, 2.58), (.08, 2.7)], 'paint', (.60, .62, .60), 44); R.A['posts'].append([-3.9, 16.2, .66]); R.bolts((-3.9, .10, 16.2), Y, .63, 14, .014); R.box((-3.9, 1.2, 15.585), (.12, 1.5, .03), 'steel', r=.006); R.box((-3.9, 1.2, 15.566), (.05, 1.36, .008), 'glow', r=.002); R.run([(-3.9, 2.6, 16.2), (-3.9, 3.62, 16.2), (-1.84, 3.62, 16.2)], .08, COLD, fl=((0, .3),)); R.sign('id', (-3.9, 2.05, 15.6), -Z, w=.3)
    R.drum(3.0, 16.6); R.drum(3.65, 16.75, tint=(.62, .42, .05)); R.drum(3.3, 16.0, tint=(.10, .25, .42)); R.box((3.3, 1.1 - .2 + .04, 16.0), (.34, .06, .26), 'cloth', (.62, .3, .12), .02); R.coil((2.0, 1.55, 17.30), -Z, .30, .022, 8, (9, 3, .4)); R.cyl((2.0, 1.55, 17.37), (2.0, 1.55, 17.16), .12, 'paint', RED, 24); R.pipe([(2.29, 1.5, 17.2), (2.30, .7, 17.15), (2.42, .03, 16.9), (2.0, .024, 16.3), (1.75, .024, 16.7)], .022, 'rubber', (9, 3, .4), 8, .2)
    for i in range(7): z = 14.2 + i * .0; a = .45 + i * .13; R.ring((5.62 - i * .012, 2.4 - .0 * i - (.12 + (i % 4) * .03), 14.0 + (i % 4) * .42), X, .12 + (i % 4) * .03, .008, 'rubber', WHITE if i % 2 else (10, 3, .4), 30); R.cyl((5.68, 2.4, 14.0 + (i % 4) * .42), (5.52, 2.41, 14.0 + (i % 4) * .42), .012, 'steel', n=8)
    p = hoist(R, -3.75, .5, 17.0, 3.42, 9.1, .75); R.cable((-3.75, 3.0, 9.3), (-3.55, 1.35, 9.6), .010, .0); R.box((-3.55, 1.25, 9.6), (.07, .22, .05), 'plastic', YEL, .012); [R.cyl((-3.55, 1.31 - k * .05, 9.574), (-3.55, 1.31 - k * .05, 9.564), .012, 'plastic', c, 10) for k, c in enumerate((RED, DARK, DARK))]
    R.tray((2.35, 3.75, .4), (2.35, 3.75, 17.0), .34, 9); R.tray((-4.45, 2.72, .5), (-4.45, 2.72, 1.0), .3, 5); [R.cable((2.35, 3.7, z), (5.6 if z < 5 else 4.0, 3.0, z + .3), .012, .1) for z in (2.8, 3.6, 8.)]
    for x, z0, z1 in ((.55, 1.6, 3.0), (.55, 4.8, 6.2), (.55, 8.0, 9.4), (.55, 11.2, 12.6), (.55, 14.2, 15.6), (2.95, 2.0, 3.2), (2.95, 7.4, 8.6), (2.95, 13.4, 14.6), (-4.4, 5.6, 6.8), (-4.4, 11.4, 12.6)): R.bay((x, 3.36, z0), (x, 3.36, z1))
    for a, b, n in (((X0 + .23, 2.62, .6), (X0 + .23, 2.62, 16.8), X), ((X1 - .23, 2.62, .6), (X1 - .23, 2.62, 5.6), -X), ((X1 - .23, .16, 13.4), (X1 - .23, .16, 17.), -X)): R.lamp(a, b, n, .022, 'red', False)
    R.beacon(1.6, H - .3, 1.5); R.beacon(1.6, H - .3, 15.9); R.hazard((-.1, 1.6), (-.1, 15.0)); R.hazard((3.35, 5.8), (3.35, 13.4)); [R.sign(n, (x, 0, z), Y, -Z, w, .0012, t) for n, x, z, w, t in (('spot1', -2.0, 5.0, 1.5, 20), ('spot2', -3.4, 11.7, 1.3, 80), ('spot1', 2.3, 9.4, 1.4, 130), ('spot2', 2.2, 4.4, 1.2, 10), ('spot1', -1.1, 8.6, 1.3, 200))]; R.sign('note1', (4.62, 1.75, .505), Z, turn=4); R.sign('note3', (-3.86, 1.5, .505), Z, turn=-3)
    A['moves'] += [dict(piece=None, note='pumps 1, 2 and 4 shake by 2 mm at 25 Hz while they run; the main overhead by 1 mm'), dict(piece=None, note='red and green buttons on the posts beside each pump: E starts it again')]; A['wish'] = ['냉각 펌프실', '펌프 1~4', '정비 중 · 손대지 마시오 (3번 펌프)', '귀마개 착용', '고온 배관', '냉각수 →']
    A['views'] = [[[.9, 1.65, .7], [-.9, 1.3, 9]], [[2.6, 1.65, 11.6], [-3.4, .8, 8.6]], [[.3, 1.65, 8.6], [-3.4, .7, 8.6]], [[2.2, 1.65, 6.6], [5.2, 1.2, 2.6]], [[-.3, 1.65, 16.6], [2.2, 1.2, 4]], [[-4.6, 1.65, 1.4], [-4.9, 1.2, 9]]]
    g = np.random.default_rng(3); eyes = [(g.uniform(-.6, 3.2), h, g.uniform(.4, 16.9)) for h in (.6, 1.2, 1.66, 2.1) for _ in range(16)] + [(g.uniform(-4.9, -4.2), h, g.uniform(1, 15)) for h in (1.0, 1.66) for _ in range(10)] + [(-2.4, 1.66, z) for z in (4.9, 8.3, 11.7, 15.3)] + [(5.0, 1.66, 14.5), (5.0, 1.2, 5.4)]
    bake(R, 'pumps', os.path.abspath(sys.argv[sys.argv.index('--') + 1]), eyes)
