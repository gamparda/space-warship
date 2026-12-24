"""What the rooms of the living deck share: shell, furniture, tableware. Used by room_mess, room_galley, room_pantry, room_lounge, room_gym."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_kit import *
def at(x, y, z, yaw=0.): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Y')
def rot(deg, ax='Y'): return Matrix.Rotation(math.radians(deg), 3, ax)
WOOD, WOOD2, LEATHER, CREAM = (.36, .19, .085), (.24, .12, .055), (.20, .075, .035), (.80, .75, .62)
I4 = Matrix.Identity(4)

class Life(Room):
    def __init__(s, seed): super().__init__(seed); s.q = random.Random(seed); s.A['moves'] = []; s.A['wish'] = []; s.A['views'] = []
    # ---- small helpers
    def put(s, x, y, z, yaw=0.): s.M = at(x, y, z, yaw); return s
    def off(s): s.M = I4.copy()
    def b(s, c, d, mat, tint=WHITE, r=.004, rot=None): s.box(c, d, mat, tint, r, rot, 1)
    def st(s, c, d, r=.003, rot=None): s.box(c, d, 'steel', WHITE, r, rot, 1)
    def screw(s, p, n, r=.007): p, n = V(p), V(n); u = n.orthogonal().normalized(); w = n.cross(u); s.add([p + n * .0022 + (u * math.cos(t) + w * math.sin(t)) * r for t in (i * pi / 3 for i in range(6))], [list(range(6))], 'steel', smooth=False)
    def solid(s, x0, x1, z0, z1): s.block(min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1))
    # ---- the shell
    def shell(s, x0, x1, D, H, lo, hi, line, lomat='paint', himat='paint', floor='floortile', ftint=WHITE, rib=4.8, ribt=DARK, dw=1., dh=2.1, rail=.94, ceil=WHITE, leaf=None, skip=()):
        s.X0, s.X1, s.D, s.H = x0, x1, D, H; s.deck(x0, x1, 0, D, 0, floor, tint=ftint); s.deck(x0, x1, 0, D, H, 'panel', up=False, tint=ceil)
        for a, b, hole in (((x0, 0), (x1, 0), (-x0 - dw / 2, -x0 + dw / 2)), ((x1, 0), (x1, D), None), ((x1, D), (x0, D), None), ((x0, D), (x0, 0), None)):
            s.wall(a, b, 0, H, 'rubber', BLACK, [(hole[0], hole[1], 0, dh)] if hole else [])
            a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); R3 = Matrix((d, V((0, 1, 0)), n)).transposed(); k = round(L / 1.2); w = L / k
            for i in range(k):
                for y0, y1, m, t in ((.12, rail - .06, lomat, lo), (rail + .06, 2.2, himat, hi), (2.23, H, himat, hi)):
                    seg = [(i * w + .005, (i + 1) * w - .005)]
                    if hole and y0 < dh: seg = [q for g in seg for q in ((g[0], min(g[1], hole[0] - .07)), (max(g[0], hole[1] + .07), g[1])) if q[1] - q[0] > .04]
                    for g0, g1 in seg:
                        s.b(a + d * (g0 + g1) / 2 + V((0, (y0 + y1) / 2, 0)) + n * .012, (g1 - g0, y1 - y0 - .01, .024), m, tuple(c * s.q.uniform(.94, 1.04) for c in t), .005, R3)
                        if m == 'paint' and g1 - g0 > .5: [s.screw(a + d * x + V((0, y, 0)) + n * .024, n) for x in (g0 + .05, g1 - .05) for y in (y0 + .06, y1 - .06)]
            for g0, g1 in ([(0, L)] if not hole else [(0, hole[0] - .07), (hole[1] + .07, L)]):
                m = a + d * (g0 + g1) / 2; s.b(m + V((0, rail, 0)) + n * .014, (g1 - g0, .10, .022), 'paint', line, .004, R3); s.b(m + V((0, .055, 0)) + n * .012, (g1 - g0, .11, .024), 'steel', WHITE, .003, R3); s.lamp(a + d * (g0 + .15) + V((0, .128, 0)) + n * .024, a + d * (g1 - .15) + V((0, .128, 0)) + n * .024, n, .016, 'red', False)
        k = max(1, round((x1 - x0) / rib)); s.ribs = [x0 + (x1 - x0) * i / k for i in range(1, k)]
        for x in s.ribs:
            if abs(x) > dw / 2 + .2: s.box((x, H / 2, .07), (.24, H, .14), 'paint', ribt, .014); s.b((x, 1.5, .1405), (.06, .7, .002), 'paint', line, 0); [s.screw((x + q * .09, y, .14), (0, 0, 1), .011) for q in (-1, 1) for y in (.25, .95, 1.65, 2.35)]
            s.box((x, H / 2, D - .07), (.24, H, .14), 'paint', ribt, .014); s.b((x, 1.5, D - .1405), (.06, .7, .002), 'paint', line, 0); s.box((x, H - .10, D / 2), (.24, .20, D), 'paint', ribt, .014); [s.screw((x + q * .09, H - .20, z), (0, -1, 0), .011) for q in (-1, 1) for z in [.6 + i * 1.4 for i in range(int(D / 1.4))]]
        for q in (-1, 1): s.st((q * (dw / 2 + .03), dh / 2, -.02), (.06, dh, .16), .006)          # the door
        s.st((0, dh + .03, -.02), (dw + .12, .06, .16), .006); s.st((0, -.010, -.04), (dw, .024, .2)); s.piece = 'Slide'; s.A['pieces']['Slide'] = [0, 0, -.07]; t = leaf or hi
        s.b((0, dh / 2, -.07), (dw + .05, dh - .012, .05), 'paint', t, .008)
        for q in (-1, 1): s.st((0, .16, -.07 + q * .026), (dw - .06, .24, .004), .001); s.st((0, 1.45, -.07 + q * .027), (.34, .5, .006), .002); s.b((0, 1.45, -.07 + q * .0285), (.29, .45, .006), 'plastic', (.05, .07, .09), .002); s.st((dw * .36, 1.05, -.07 + q * .036), (.05, .22, .022), .006); s.b((0, .98, -.07 + q * .0262), (dw + .05, .10, .0015), 'paint', line, 0)
        s.piece = ''; s.A['moves'].append(dict(piece='Slide', how='slide', axis='x', by=dw + .02, when='near')); s.floor(x0, x1, 0, D); s.floor(-dw / 2, dw / 2, -.6, .3)
        s.b((-dw / 2 - .28, 1.18, .035), (.11, .17, .03), 'plastic', DARK, .008); s.b((-dw / 2 - .28, 1.21, .051), (.07, .05, .003), 'glow', r=0); [s.b((-dw / 2 - .28 + q * .022, 1.145, .052), (.018, .018, .006), 'plastic', (.6, .6, .58), .002) for q in (-1, 0, 1)]
    def duct(s, a, b, w=.5, h=.34, tint=None):              # along x or z
        a, b = V(a), V(b); L = (b - a).length; ax = abs((b - a).x) > .1; m = (a + b) / 2; f = (lambda l, w_: (l, h, w_) if ax else (w_, h, l)); s.box(m, f(L, w), 'steel' if not tint else 'paint', tint or WHITE, .006, None, 1)
        for i in range(int(L / 1.5) + 1): p = a + (b - a) * min(1, (i * 1.5 + .3) / L); q = f(.03, w + .05); s.st(p, (q[0], h + .05, q[2]), .002)
        for i in range(int(L / 3)):
            p = a + (b - a) * ((i + .5) * 3 / L) - V((0, h / 2, 0)); [s.st(p + (V((k * .045, -.012, 0)) if ax else V((0, -.012, k * .045))), (.006, .03, w * .6) if ax else (w * .6, .03, .006), .001, rot(25, 'Z' if ax else 'X')) for k in range(-4, 5)]
    def run(s, a, b, r, mat='paint', tint=WHITE, clips=1.6):   # a pipe hung from the ceiling
        a, b = V(a), V(b); s.cyl(a, b, r, mat, tint, 14); L = (b - a).length; d = (b - a) / L
        for i in range(int(L / clips)): p = a + d * (i + .5) * clips; s.lathe(p - d * .02, d, [(r, 0), (r + .008, .002), (r + .008, .038), (r, .04)], 'steel', n=12, caps=(False, False)); s.st(p + V((0, (s.H - p.y) / 2, 0)), (.012, s.H - p.y, .012), .001)
    def tray_run(s, a, b, w=.3, n=6):                       # cable ladder with its cables
        a, b = V(a), V(b); L = (b - a).length; ax = abs((b - a).x) > .1; o = V((0, 0, 1)) if ax else V((1, 0, 0)); m = (a + b) / 2
        for q in (-1, 1): s.st(m + o * q * w / 2, (L, .05, .012) if ax else (.012, .05, L), .002)
        for i in range(int(L / .6)): s.st(a + (b - a) * ((i + .5) * .6 / L) - V((0, .015, 0)), (.03, .01, w) if ax else (w, .01, .03), .001)
        for i in range(n): u = o * ((i + .5) / n - .5) * (w - .05); s.pipe([a + u + (b - a) * t + V((0, .008 + s.q.uniform(0, .012), 0)) + o * s.q.uniform(-.008, .008) for t in (0, .2, .4, .6, .8, 1)], s.q.uniform(.007, .013), 'rubber', [(1, 1, 1), (1, 1, 1), (.9, .3, .1), (.2, .5, .9)][s.q.randrange(4)], 7, .3, 2)
    def vent(s, c, n, w=.6, h=.3):
        c, n = V(c), V(n); u = V((0, 1, 0)); r = u.cross(n); R3 = Matrix((r, u, n)).transposed(); s.b(c + n * .003, (w, h, .006), 'rubber', BLACK, 0, R3); [s.st(c + u * q * h / 2 + n * .01, (w + .04, .025, .02), .003, R3) for q in (-1, 1)]; [s.st(c + r * q * w / 2 + n * .01, (.025, h, .02), .003, R3) for q in (-1, 1)]; k = int(h / .032); [s.st(c + u * (h * ((i + .5) / k - .5)) + n * .012, (w, .022, .003), 0, R3 @ rot(35, 'X')) for i in range(k)]
    def socket(s, c, n): c, n = V(c), V(n); r = V((0, 1, 0)).cross(n); R3 = Matrix((r, V((0, 1, 0)), n)).transposed(); s.b(c + n * .006, (.15, .085, .014), 'plastic', CREAM, .005, R3); [s.lathe(c + r * q * .036 + n * .0125, n, [(.022, .0015), (.020, .0025), (.018, .0008), (.001, .0008)], 'rubber', n=12) for q in (-1, 1)]
    def plugged(s, c, n, to): c, n = V(c), V(n); s.socket(c, n); s.b(c + n * .03 + V((0, 0, 0)), (.04, .04, .04), 'plastic', DARK, .008); s.pipe([c + n * .05, c + n * .09, V((c.x, .03, c.z)) + n * .1, V(to)], .005, 'rubber', WHITE, 6, .05, 3)
    def intercom(s, c, n): c, n = V(c), V(n); r = V((0, 1, 0)).cross(n); R3 = Matrix((r, V((0, 1, 0)), n)).transposed(); s.b(c + n * .025, (.20, .28, .05), 'paint', GREY, .01, R3); [s.b(c + V((0, .03 + i * .014, 0)) + n * .051, (.11, .005, .002), 'rubber', BLACK, 0, R3) for i in range(6)]; s.b(c + V((0, -.03, 0)) + n * .052, (.05, .03, .004), 'red', r=0, rot=R3); s.lathe(c + V((0, -.09, 0)) + n * .05, n, [(.018, 0), (.018, .01), (.014, .013)], 'plastic', (.6, .05, .03), 12)
    def extinguisher(s, x, z, n): c = V((x, 0, z)) + V(n) * .10; s.lathe(c + V((0, .5, 0)), (0, 1, 0), [(.072, 0), (.076, .006), (.076, .42), (.06, .47), (.022, .50), (.022, .53)], 'paint', (.62, .05, .025), 20); s.st(c + V((0, 1.055, 0)), (.03, .05, .06), .005); s.pipe([c + V((.02, 1.04, 0)), c + V((.09, 1.03, .02)), c + V((.09, .70, .02))], .009, 'rubber', WHITE, 8, .05); [s.st(c - V(n) * .04 + V((0, y, 0)), (.165 if abs(V(n).z) > .5 else .1, .02, .1 if abs(V(n).z) > .5 else .165), .003) for y in (.62, .88)]; s.A['posts'].append([round(c.x, 3), round(c.z, 3), .05])
    def beacon(s, x, y, z): s.lathe((x, y, z), (0, -1, 0), [(.07, -.06), (.07, 0), (.055, .004)], 'paint', DARK, 18); s.lathe((x, y - .004, z), (0, -1, 0), [(.048, 0), (.048, .05), (.036, .075), (0.002, .082)], 'red', WHITE, 16); s.A['beacons'].append([x, y - .1, z])
    # ---- things on tables
    def cup(s, p, tint=(.8, .78, .7), full=True, handle=True):
        p = V(p); s.lathe(p, (0, 1, 0), [(.030, 0), (.034, .003), (.038, .088), (.0355, .089), (.032, .030)], 'ceramic', tint, 12)
        if full: s.lathe(p, (0, 1, 0), [(.034, .070), (.001, .071)], 'plastic', (.10, .045, .02), 12, caps=(False, True))
        if handle: a = s.q.uniform(0, 6.28); u = V((math.cos(a), 0, math.sin(a))); s.pipe([p + u * .036 + V((0, .074, 0)), p + u * .064 + V((0, .072, 0)), p + u * .062 + V((0, .028, 0)), p + u * .034 + V((0, .023, 0))], .0052, 'ceramic', tint, 5, .018, 2)
    def bottle(s, p, tint, h=.22, r=.034, cap=(.8, .8, .78)): s.lathe(p, (0, 1, 0), [(r * .92, 0), (r, .005), (r, h * .62), (r * .85, h * .72), (r * .4, h * .86), (r * .4, h * .92)], 'plastic', tint, 9); s.lathe(V(p) + V((0, h * .92, 0)), (0, 1, 0), [(r * .46, 0), (r * .46, h * .08)], 'plastic', cap, 8); s.lathe(V(p) + V((0, h * .22, 0)), (0, 1, 0), [(r + .0006, 0), (r + .0015, h * .30)], 'cloth', CREAM, 9, caps=(False, False))
    def bowl(s, p, r=.07, h=.05, tint=WHITE, fill=None, mat='ceramic'):
        s.lathe(p, (0, 1, 0), [(r * .5, 0), (r * .55, .004), (r * .88, h * .6), (r, h), (r * .95, h), (r * .82, h * .6), (r * .45, .012)], mat, tint, 14)
        if fill: s.lathe(p, (0, 1, 0), [(r * .90, h * .78), (r * .6, h * .92), (r * .2, h * .97), (.001, h * .97)], 'cloth' if fill[1] else 'plastic', fill[0], 12, caps=(False, True))
    def plate(s, p, r=.12, tint=WHITE): s.lathe(p, (0, 1, 0), [(r * .55, 0), (r * .6, .003), (r * .98, .016), (r, .018), (r * .96, .019), (r * .6, .007)], 'ceramic', tint, 22)
    def heap(s, p, r, h, tint, n=14, sz=.012, mat='cloth'):   # food, laundry, whatever lies in a heap
        for i in range(n): t = i * 2.4; q = r * math.sqrt((i + .5) / n); z = sz * s.q.uniform(.7, 1.3); s.b(V(p) + V((math.cos(t) * q, h * (1 - (q / r) ** 2) + z * .3, math.sin(t) * q)), (z * 1.6, z, z * 1.2), mat, tuple(c * s.q.uniform(.7, 1.2) for c in tint), 0 if z < .02 else z * .3, rot(s.q.uniform(0, 180)) @ rot(s.q.uniform(-30, 30), 'X'))
    def meal(s, eaten=False):                                # a steel tray of five wells, at the origin of s.M
        q = s.q; s.st((0, .004, 0), (.42, .006, .31), .002); W = [(-.105, .065, .18, .15), (.095, .065, .18, .15), (-.14, -.08, .11, .11), (0, -.08, .13, .11), (.14, -.08, .11, .11)]
        for sx in (-1, 1): s.st((sx * .206, .012, 0), (.010, .022, .31), .004)
        for sz in (-1, 1): s.st((0, .012, sz * .151), (.42, .022, .010), .004)
        s.st((0, .010, -.018), (.40, .014, .008), .003); s.st((-.005, .010, .065), (.008, .014, .16), .003); [s.st((x, .010, -.08), (.008, .014, .12), .003) for x in (-.075, .075)]
        if eaten: s.heap((-.1, .008, .06), .04, .004, (.8, .8, .75), 5, .007); s.heap((0, .008, -.08), .03, .003, (.5, .08, .03), 4, .007)
        else:
            s.loft([[(-.10 + math.cos(t) * a, .008 + h, .065 + math.sin(t) * a * .8) for t in (i * pi / 6 for i in range(12))] for a, h in ((.074, 0), (.070, .018), (.05, .032), (.02, .038))], 'cloth', (.95, .94, .88)); s.lathe((.095, .008, .065), (0, 1, 0), [(.058, 0), (.066, .03), (.062, .03), (.058, .022), (.001, .022)], 'plastic', q.choice(((.40, .15, .04), (.45, .06, .02), (.52, .42, .2))), 12); s.heap((-.14, .010, -.08), .042, .012, (.58, .07, .03), 12, .014); s.heap((0, .010, -.08), .045, .012, (.10, .28, .06), 14, .012); s.heap((.14, .010, -.08), .042, .014, (.38, .19, .08), 9, .018)
        s.M = s.M @ at(.245, 0, 0); [s.cyl((x, .004, -.10), (x + .004, .004, .12), .0028, 'steel', n=6, r1=.0016) for x in (0, .010)]; s.st((.032, .003, .03), (.010, .003, .15), .001); s.lathe((.032, .003, -.065), (0, 1, 0), [(.018, 0), (.020, .003), (.012, .001)], 'steel', n=12, sx=1.)
    def crate(s, c, d, tint, yaw=0., open=True):            # stacking crate; c: middle of its foot
        M = s.M.copy(); s.M = M @ at(*c, yaw); x, h, z = d; t = .012
        s.b((0, .01, 0), (x - .02, .015, z - .02), 'plastic', tint, 0)
        for q in (-1, 1):
            for k, L, o in ((0, x, z), (1, z, x)):
                f = (lambda a, y, b_: (a, y, b_)) if not k else (lambda a, y, b_: (b_, y, a)); p = q * (o / 2 - t / 2)
                s.b(f(0, .05, p), f(L, .10, t), 'plastic', tint, .003); s.b(f(0, h - .025, p), f(L, .05, t * 1.8), 'plastic', tint, .004); [s.b(f(L * (i / 6 - .5), h / 2 + .02, p), f(.022, h - .10, t * .8), 'plastic', tint, 0) for i in range(1, 6)]
            [s.b((q * (x / 2 - .012), h / 2, w * (z / 2 - .012)), (.024, h, .024), 'plastic', tint, .005) for w in (-1, 1)]
        s.M = M
    def carton(s, c, d, yaw=0., tint=(.50, .36, .21)): M = s.M.copy(); s.M = M @ at(*c, yaw); x, h, z = d; s.b((0, h / 2, 0), d, 'cloth', tint, .004); s.b((0, h + .0006, 0), (x, .001, .05), 'plastic', (.62, .50, .32), 0); [s.b((q * (x / 2 + .0005), h - .05, 0), (.001, .1, .05), 'plastic', (.62, .50, .32), 0) for q in (-1, 1)]; s.b((x * .2, h * .55, -z / 2 - .0006), (x * .35, h * .3, .001), 'cloth', WHITE, 0); s.M = M
    def can(s, p, r=.05, h=.12, tint=(.6, .1, .05)): s.lathe(p, (0, 1, 0), [(r * .96, 0), (r, .003), (r, h - .003), (r * .92, h - .004), (.002, h - .004)], 'steel', n=11); s.lathe(V(p) + V((0, .010, 0)), (0, 1, 0), [(r + .0008, 0), (r + .0008, h - .02)], 'paint', tint, 11, caps=(False, False))
    def sack(s, c, d, tint, yaw=0.):
        M = s.M.copy(); s.M = M @ at(*c, yaw); x, h, z = d; f = s.q.uniform(0, 6); L = []
        for i in range(9): v = i / 8; k = math.sin(pi * min(1, max(.0, .12 + v * .8))) ** .4; L.append([((v - .5) * x, h * .5 + math.sin(t) * h * .5 * k * (1 + .06 * math.sin(3 * t + f + v * 5)) - (1 - k) * h * .15, math.cos(t) * z * .5 * (.75 + .25 * k) * (1 + .04 * math.sin(4 * t + f))) for t in (j * 2 * pi / 16 for j in range(16))])
        s.loft(L, 'cloth', tint); [s.b((q * x * .5, h * .42, 0), (.03, .012, z * .75), 'cloth', tint, .003) for q in (-1, 1)]; s.b((0, h * .97, 0), (x * .4, .004, z * .4), 'cloth', tuple(c * .45 for c in tint), 0); s.M = M
    def book(s, c, d, tint, yaw=0.): M = s.M.copy(); s.M = M @ at(*c, yaw); x, h, z = d; s.b((0, h / 2, 0), (x - .006, h - .005, z - .006), 'cloth', CREAM, 0); [s.b((0, y, 0), (x, .003, z), 'plastic', tint, 0) for y in (.0015, h - .0015)]; s.b((-x / 2 + .001, h / 2, 0), (.003, h, z), 'plastic', tint, 0); s.M = M
    def towel(s, x, y, z, dx, dz, w=.34, l=.6, tint=WHITE, sd=0): # over a rail; (dx, dz): the side it faces
        q = random.Random(sd); n = 14; ph = q.uniform(0, 6); o = V((dx, 0, dz)); u = V((dz, 0, -dx)); G = []
        for j in range(17):
            v = j / 16 * 2 - 1; r = []; e = max(0, abs(v) - .06) / .94 * l * (1 if v > 0 else .7); a = max(-1, min(1, v / .06)) * pi / 2
            for i in range(n + 1): t = i / n - .5; f = math.sin(t * 20 + ph) * .006 * min(1, e * 4); r.append(V((x, y, z)) + u * t * w + o * (math.sin(a) * .022 + f) + V((0, math.cos(a) * .022 - e, 0)))
            G.append(r)
        vs = [p for r in G for p in r]; fs = [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(16) for i in range(n)]; s.add(vs, [f[::-1] for f in fs], 'cloth', tint); s.add([p - o * (.004 if k // (n + 1) > 8 else -.004) - V((0, .004, 0)) for k, p in enumerate(vs)], fs, 'cloth', tint)
    def bin_(s, x, z, tint, h=.72): s.b((x, h / 2, z), (.42, h, .42), 'plastic', tint, .02); s.b((x, h + .02, z), (.44, .05, .44), 'plastic', DARK, .015); s.b((x, h + .046, z), (.24, .004, .15), 'rubber', BLACK, 0); s.solid(x - .21, x + .21, z - .21, z + .21)
    def wheel(s, p, r=.04): p = V(p); s.cyl(p - V((.013, 0, 0)), p + V((.013, 0, 0)), r, 'rubber', WHITE, 14, .006); s.cyl(p - V((.016, 0, 0)), p + V((.016, 0, 0)), r * .4, 'steel', n=10); s.st(p + V((0, r * .9, 0)), (.045, .012, .05), .002); [s.st(p + V((q * .02, r * .45, 0)), (.004, r, .03), 0) for q in (-1, 1)]
    def done(s, name, n=130):
        g = np.random.default_rng(3); E = []
        while len(E) < n:
            x, z = g.uniform(s.X0 + .3, s.X1 - .3), g.uniform(.3, s.D - .3)
            if not any(b[0] - .1 < x < b[1] + .1 and b[2] - .1 < z < b[3] + .1 for b in s.A['blocks']): E.append((x, [.4, 1.1, 1.66, 1.66, 2.2][len(E) % 5], z))
        bake(s, name, sys.argv[sys.argv.index('--') + 1], E + [(0, 1.6, -.4)])
