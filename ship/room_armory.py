"""The armory of deck 3: rifles behind their bars, armour at the back, a bench in the middle.   blender -b --factory-startup --python room_armory.py -- OUTDIR"""
SEED = 21
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_kit import *
from contextlib import contextmanager
R = Room(SEED); RN = random.Random(SEED); A = R.A; A['views'] = []; A['wish'] = []; A['moves'] = []; U = RN.uniform
SEA_ = (.10, .30, .42); CHROME, RED, YEL, TEAL, PAPER = (1.25, 1.25, 1.25), (.55, .045, .025), (.80, .50, .03), (.05, .20, .21), (1.15, 1.13, 1.05)
@contextmanager
def at(x, y, z, yaw=0., pitch=0., roll=0.):              # everything inside is told in this place's own axes; its front is +z
    old = R.M.copy(); R.M = old @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Y') @ Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Z')
    try: yield
    finally: R.M = old
def bx(x, y, z, w, h, d, mat='paint', tint=WHITE, r=.005, seg=1): R.box((x, y, z), (w, h, d), mat, tint, r, seg=seg)
def screw(p, n, r=.007): p, n = V(p), V(n); R.cyl(p, p + n * .004, r, 'steel', n=8, e=.0012)
def turned(o, prof, mat, tint=WHITE, n=20, ax=(0, 1, 0), sx=1.): R.lathe(o, ax, prof, mat, tint, n, sx, (prof[0][0] > 1e-3, prof[-1][0] > 1e-3))
def ring(o, ax, rad, r, mat, tint=WHITE, n=28, k=8, a0=0., a1=360.):
    ax = V(ax).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); m = max(2, int(n * abs(a1 - a0) / 360)); T = [math.radians(a0 + (a1 - a0) * i / m) for i in range(m + 1)]; R.pipe([V(o) + (u * math.cos(t) + w * math.sin(t)) * rad for t in T], r, mat, tint, n=k, bend=.001, k=1)
def lining(a, b, rows, tints, holes=(), pitch=1.2, back=2.8, mat='paint', rail=None, scr=True):
    """wall of separate panels: rows (y0, y1); rail: (height, tint)"""
    a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); rot = Matrix((d, V((0, 1, 0)), n)).transposed(); k = max(1, round(L / pitch)); w = L / k; R.wall((a.x, a.z), (b.x, b.z), 0, back, 'rubber', BLACK, [(h[0], h[1], 0, h[2]) for h in holes])
    def cuts(p0, p1, y0, m=.07):
        S = [(p0, p1)]
        for h in holes:
            if y0 < h[2] + .07: S = [q for s_ in S for q in ((s_[0], min(s_[1], h[0] - m)), (max(s_[0], h[1] + m), s_[1])) if q[1] - q[0] > .04]
        return S
    for i in range(k):
        for (y0, y1), t in zip(rows, tints):
            for s0, s1 in cuts(i * w + .005, (i + 1) * w - .005, y0):
                R.box(a + d * (s0 + s1) / 2 + V((0, (y0 + y1) / 2, 0)) + n * .012, (s1 - s0, y1 - y0 - .010, .024), mat, tuple(q * U(.95, 1.04) for q in t), .006, rot=rot, seg=1)
                if scr and s1 - s0 > .4 and y1 - y0 > .4: [screw(a + d * x + V((0, y, 0)) + n * .024, n) for x in (s0 + .05, s1 - .05) for y in (y0 + .06, y1 - .06)]
    for s0, s1 in cuts(0, L, 0): R.box(a + d * (s0 + s1) / 2 + V((0, .05, 0)) + n * .012, (s1 - s0, .10, .026), 'steel', r=.003, rot=rot, seg=1); R.lamp(a + d * (s0 + .06) + V((0, .118, 0)) + n * .026, a + d * (s1 - .06) + V((0, .118, 0)) + n * .026, n, .016, 'red', False) if s1 - s0 > .5 else None
    if rail:
        for s0, s1 in cuts(0, L, rail[0]): R.box(a + d * (s0 + s1) / 2 + V((0, rail[0], 0)) + n * .018, (s1 - s0, .10, .03), 'paint', rail[1], .006, rot=rot, seg=1)
def doorway(w=1., h=2.1, tint=IVORY, band=ORANGE):       # the way in, at the origin, with its leaf shut
    for q in (-1, 1): bx(q * (w / 2 + .035), h / 2, -.08, .07, h, .30, 'steel', r=.006); bx(q * (w / 2 + .13), 1.12, .03, .05, .7, .012, 'paint', band, .002)
    bx(0, h + .035, -.08, w + .14, .07, .30, 'steel', r=.006); bx(0, -.012, -.08, w, .03, .30, 'steel', r=.003); bx(0, h + .16, .035, .5, .11, .05, 'paint', DARK); bx(0, h + .16, .062, .36, .035, .006, 'glow', r=.001)
    R.piece = 'Slide'; A['pieces']['Slide'] = [0, 0, -.10]; A['moves'].append('Slide: x +%.2f m, opens for whoever comes near' % (w + .02)); bx(0, h / 2, -.10, w + .05, h - .012, .05, 'paint', tint, .008)
    for q in (-1, 1): bx(0, .16, -.10 + q * .027, w - .06, .24, .004, 'steel', r=.001); bx(0, 1.45, -.10 + q * .027, .34, .5, .006, 'steel', r=.002); bx(0, 1.45, -.10 + q * .029, .29, .45, .006, 'plastic', (.05, .07, .09), .002); bx(-w * .36, 1.05, -.10 + q * .036, .05, .22, .022, 'steel'); bx(0, .98, -.10 + q * .0262, w + .04, .10, .0015, 'paint', band, 0)
    R.piece = ''; R.floor(-w / 2, w / 2, -.4, .4)
    bx(w / 2 + .32, 1.15, .035, .13, .20, .03, 'plastic', DARK); bx(w / 2 + .32, 1.19, .052, .09, .07, .004, 'glow', r=.001); [bx(w / 2 + .32 + (i % 3 - 1) * .028, 1.125 - (i // 3) * .024, .052, .02, .016, .006, 'plastic', GREY, .002) for i in range(9)]
def vent(x, z, y, w=.6, d=.6):                           # in the ceiling, its slats
    for q in (-1, 1): bx(x + q * w / 2, y - .012, z, .03, .024, d + .03, 'steel', r=.003); bx(x, y - .012, z + q * d / 2, w, .024, .03, 'steel', r=.003)
    bx(x, y - .003, z, w, .004, d, 'rubber', BLACK, 0); [R.box((x, y - .014, z - d / 2 + (i + .5) * d / 12), (w - .03, .003, .034), 'steel', r=0, rot=Matrix.Rotation(.6, 3, 'X')) for i in range(12)]
def rail_pipe(a, b, r, mat, tint, off, clamps=1.4):      # a straight run with its clamps; off: towards what holds it
    a, b, off = V(a), V(b), V(off); R.cyl(a, b, r, mat, tint, 14); L = (b - a).length; d = (b - a) / L; n = max(2, int(L / clamps))
    for i in range(n): c = a + d * L * (i + .5) / n; R.lathe(c, d, [(r + .006, -.018), (r + .009, -.015), (r + .009, .015), (r + .006, .018)], 'steel', n=14); R.box(c + off * .5, tuple(.02 + abs(q) for q in off), 'steel', r=.002, seg=1)
def jbox(w=.24, h=.32, t=DARK, d=.09, led=True):         # against the wall behind it
    bx(0, 0, d / 2, w, h, d, 'paint', t, .01, 2); bx(0, 0, d + .004, w - .03, h - .03, .008, 'paint', t, .004); [screw((q * (w / 2 - .026), s * (h / 2 - .026), d + .008), (0, 0, 1), .006) for q in (-1, 1) for s in (-1, 1)]; R.sign('id', (0, h / 2 - .06, d + .008), (0, 0, 1), w=min(.14, w * .7))
    if led: [bx((i - 1) * .03, -h / 2 + .07, d + .010, .010, .010, .005, ('glow', 'red', 'glow')[i], r=.001) for i in range(3)]
def socket(n=2):
    bx(0, 0, .008, .075 * n + .02, .09, .016, 'plastic', (.9, .9, .88), .004)
    for i in range(n): x = (i - (n - 1) / 2) * .075; turned((x, 0, .0161), [(.026, 0), (.026, .002), (.022, -.004), (0, -.004)], 'plastic', (.75, .75, .73), 18, (0, 0, 1)); [R.cyl((x + q * .009, 0, .010), (x + q * .009, 0, .0135), .0025, 'rubber', BLACK, n=6, e=.0005) for q in (-1, 1)]
def cabinet(w, h, d, cols, rows, t, tf=None, base=.08, top=None, open_=None, handle='bar'):
    """back against z = 0; rows: heights from the bottom up"""
    tf = tf or t; bx(0, base / 2, d / 2 - .02, w - .06, base, d - .08, 'paint', DARK, .003); bx(0, base + (h - base) / 2, d / 2 - .01, w, h - base, d - .02, 'paint', t, .004); y = base + .006; H_ = h - base - .012; cw = w / cols; tot = sum(rows)
    for j, q in enumerate(rows):
        rh = H_ * q / tot
        for i in range(cols):
            x = -w / 2 + (i + .5) * cw; k = .16 if open_ == (i, j) else 0.; bx(x, y + rh / 2, d + k, cw - .008, rh - .008, .02, 'paint', tuple(c * U(.96, 1.03) for c in tf), .004)
            if k: bx(x, y + rh / 2 - .02, d + k / 2, cw - .04, rh - .06, k, 'steel', r=.002)
            hy = y + rh - .045 if rh < .5 else y + rh / 2; vert = rh >= .5; hx = x if not vert else x + (cw / 2 - .05) * (1 if i % 2 == 0 else -1); e = V((0, .07, 0)) if vert else V((min(.07, cw * .3), 0, 0)); c = V((hx, hy, d + k + .010)); f = V((0, 0, .028)); R.pipe([c - e, c - e + f, c + e + f, c + e], .005, 'steel', CHROME, n=8, bend=.010, k=3)
            if rh < .5: bx(x, y + rh - .085, d + k + .0115, .07, .024, .003, 'plastic', PAPER, .001)
        y += rh
    if top: bx(0, h + .016, d / 2 + .005, w + .02, .032, d + .035, top[0], top[1], .008, 2)
def bottle(o, h, r, t, cap=WHITE, label=True):
    turned(o, [(r * .9, 0), (r, .004), (r, h * .68), (r * .85, h * .76), (r * .36, h * .83), (r * .36, h * .87)], 'plastic', t, 18); o = V(o); R.cyl(o + V((0, h * .87, 0)), o + V((0, h, 0)), r * .45, 'plastic', cap, 14)
    if label: turned(o + V((0, h * .2, 0)), [(r + .0005, 0), (r + .0008, .001), (r + .0008, h * .34), (r + .0005, h * .34 + .001)], 'cloth', PAPER, 18)
def mug(o, t, yaw=0.):
    with at(*o, yaw): turned((0, 0, 0), [(.033, 0), (.036, .003), (.038, .092), (.0355, .093), (.033, .006), (0, .006)], 'ceramic', t, 22); R.lathe((0, .060, 0), (0, 1, 0), [(.0345, 0), (.034, .0005)], 'plastic', (.05, .025, .012), 18); R.pipe([(.036, .076, 0), (.064, .074, 0), (.062, .028, 0), (.036, .024, 0)], .005, 'ceramic', t, n=8, bend=.016, k=4)
def clipboard(o, yaw=0., pitch=0.):
    with at(*o, yaw, pitch): bx(0, .003, 0, .23, .005, .32, 'plastic', (.30, .16, .07), .002); bx(0, .0065, .008, .205, .002, .285, 'cloth', PAPER, 0); bx(0, .012, -.142, .10, .014, .035, 'steel', CHROME, .004); R.pipe([(.06, .011, -.06), (.085, .011, .08)], .0036, 'plastic', (.05, .12, .4), n=8)
def bin_(o, h, r, t, lid=None):
    turned(o, [(r * .82, 0), (r * .84, .004), (r, h), (r + .010, h + .004), (r + .010, h + .018), (r - .006, h + .018), (r * .80, .02), (0, .02)], 'plastic', t, 26)
    if lid: turned(V(o) + V((0, h + .018, 0)), [(r + .013, 0), (r + .013, .014), (r * .8, .045), (r * .2, .055), (0, .055)], 'plastic', lid, 26)
def caster(x, z, h=.10, yaw=0.):
    with at(x, 0, z, yaw): R.lathe((-.014, .038, 0), (1, 0, 0), [(.030, 0), (.038, .004), (.038, .024), (.030, .028)], 'rubber', WHITE, 16); [bx(q * .020, .055, 0, .005, .055, .034, 'steel') for q in (-1, 1)]; bx(0, .083, 0, .046, .008, .036, 'steel'); R.cyl((0, .085, 0), (0, h, 0), .010, 'steel', n=10)
def stool(x, z, t, h=.56, back=False, yaw=0.):
    with at(x, 0, z, yaw):
        for i in range(5): a = i * 2 * pi / 5; e = V((math.cos(a) * .25, .075, math.sin(a) * .25)); R.pipe([(math.cos(a) * .03, .125, math.sin(a) * .03), e], .016, 'steel', n=8); caster(e.x, e.z, .078, i * 50)
        R.cyl((0, .10, 0), (0, .30, 0), .030, 'plastic', DARK); R.cyl((0, .28, 0), (0, h - .03, 0), .017, 'steel', CHROME); turned((0, h - .035, 0), [(.12, 0), (.175, .008), (.188, .030), (.186, .055), (.16, .070), (.06, .074), (0, .074)], 'plastic', t, 30); R.pipe([(.04, h - .05, 0), (.17, h - .055, 0)], .006, 'steel', n=8)
        if back: R.pipe([(0, h - .03, -.10), (0, h - .02, -.22), (0, h + .28, -.24)], .014, 'steel', n=10, bend=.05); R.box((0, h + .32, -.215), (.36, .24, .05), 'plastic', t, .022, seg=3)
def curtain(a, b, h0, h1, t, gather=1., seed=0, rail=True):      # hangs from a to b (x, z), two skins
    a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); q = random.Random(seed); m, k = max(10, int(L * 34 * gather)), 7; ph = q.uniform(0, 6); fr = 2 * pi / (.13 / gather)
    def P(u, v, s): f = math.sin(u * L * fr + ph) * (.020 + .022 * v) + math.sin(u * L * 9 + ph * 2 + v) * .012 * v; return a + d * u * L + V((0, h1 + (h0 - h1) * v, 0)) + n * (f + s)
    for s, fl in ((.0025, 1), (-.0025, 0)): R.add([P(i / m, j / k, s) for j in range(k + 1) for i in range(m + 1)], [[j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i][::(-1 if fl else 1)] for j in range(k) for i in range(m)], 'cloth', t)
    for i in range(0, m + 1, 6): p = P(i / m, 0, 0); R.cyl(p, V((p.x, h1 + .035, p.z)), .003, 'steel', n=6, e=.0005)
def crumple(c, r, seed, t=PAPER, mat='cloth'):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=3, radius=r); q = random.Random(seed); D_ = [(V((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1))).normalized(), q.uniform(.55, .95)) for _ in range(14)]
    for v in b.verts: n = v.co.normalized(); v.co = V(c) + n * r * min(1., min(k / max(1e-3, n.dot(e)) for e, k in D_ if n.dot(e) > .05)) * .62
    R.bm(b, mat, t)
def folded(c, yaw, t, w=.32, d=.24, n=4, h=.013):
    with at(*c, yaw):
        for i in range(n): o = U(-.004, .004); bx(o, h * (i + .5), -o, w - i * .004, h * .97, d - i * .003, 'cloth', t, h * .46, 2)
def grate(x0, x1, z0, z1):                               # drain channel let into the floor
    bx((x0 + x1) / 2, .001, (z0 + z1) / 2, x1 - x0, .004, z1 - z0, 'rubber', BLACK, 0); [bx((x0 + x1) / 2, .004, z, x1 - x0 + .03, .010, .018, 'steel', r=.002) for z in (z0, z1)]
    lx = x1 - x0; n = int(lx / .035); [bx(x0 + (i + .5) * lx / n, .0045, (z0 + z1) / 2, .010, .008, z1 - z0, 'steel', r=0) for i in range(n)]
def drain(x, z):
    R.lathe((x, 0, z), (0, 1, 0), [(.075, -.004), (.075, .0025), (.071, .0035), (.060, .0035)], 'steel', n=26); [R.box((x + math.cos(t) * .031, .003, z + math.sin(t) * .031), (.007, .0012, .05), 'rubber', BLACK, 0, rot=Matrix.Rotation(-t + pi / 2, 3, 'Y')) for t in [i * pi / 5 for i in range(10)]]
def extinguisher(): turned((0, 0, .09), [(.072, 0), (.076, .006), (.076, .42), (.06, .47), (.022, .50), (.022, .53)], 'paint', (.62, .05, .025), 26); bx(0, .555, .09, .03, .05, .06, 'steel'); R.pipe([(.03, .54, .09), (.10, .52, .09), (.10, .18, .09)], .009, 'rubber', WHITE, n=8, bend=.05); [bx(0, y, .05, .165, .02, .09, 'steel') for y in (.12, .38)]
def tap(o, h=.24, reach=.17, lever=True):
    with at(*o): turned((0, 0, 0), [(.030, 0), (.030, .004), (.020, .010), (.019, .05), (.0165, .054)], 'steel', CHROME, 22); R.pipe([(0, .05, 0), (0, h, 0), (0, h, reach), (0, h - .06, reach + .01)], .014, 'steel', CHROME, n=14, bend=.07, k=9); R.pipe([(.018, .035, 0), (.05, .045, 0), (.12, .06, .03)], .007, 'steel', CHROME, n=8, bend=.02) if lever else None
def sink(o, w=.5, d=.38, dp=.17):                        # steel trough sunk in a rim that lies on the top
    P = lambda k, y, e=3.4: [(o[0] + w / 2 * k * abs(math.cos(t)) ** (2 / e) * math.copysign(1, math.cos(t)), o[1] + y, o[2] + d / 2 * (k if k <= 1 else 1 + (k - 1) * w / d) * abs(math.sin(t)) ** (2 / e) * math.copysign(1, math.sin(t))) for t in (i * 2 * pi / 40 for i in range(40))]
    R.loft([P(1.08, .001), P(1.07, dp * .42), P(1.0, dp * .42), P(.985, dp * .40), P(.93, .02), P(.5, .010), P(.12, .008)][::-1], 'steel', caps=(True, True)); turned((o[0], o[1] + .008, o[2]), [(.032, 0), (.032, .003), (.02, .004), (0, .001)], 'steel', CHROME, 18)
def arm(pts, r, mat='paint', t=WHITE, rj=None):          # jointed arm: links between knuckles
    P = [V(p) for p in pts]; rj = rj or r * 1.6
    for a, b in zip(P, P[1:]): R.cyl(a, b, r, mat, t, 14)
    for p in P: turned(p - V((0, rj, 0)), [(rj * .7, 0), (rj, rj * .3), (rj, rj * 1.7), (rj * .7, rj * 2)], 'plastic', DARK, 16)
def eyes_in(x0, x1, z0, z1, n=70, hs=(.4, 1.1, 1.66, 1.66, 2.2)): return [(U(x0, x1), hs[i % len(hs)], U(z0, z1)) for i in range(n)]
# small things get few sides: nobody sees the difference, the game does
_box, _cyl, _pipe, _lathe = R.box, R.cyl, R.pipe, R.lathe
def _b(c, d, mat, tint=WHITE, r=.004, rot=None, seg=2, skip=()): m = sorted(d); return _box(c, d, mat, tint, 0 if m[0] < .009 or m[1] < .03 else r, rot, seg if m[0] > .03 else 1, skip)
def _few(r, n): return min(n, 5 if r < .004 else 6 if r < .008 else 8 if r < .014 else 10 if r < .022 else 14 if r < .05 else n)
def _c(a, b, r, mat, tint=WHITE, n=20, e=.003, r1=None): return _cyl(a, b, r, mat, tint, _few(max(r, r1 or 0), n), e, r1)
def _p(pts, r, mat, tint=WHITE, n=14, bend=None, k=6, caps=True): return _pipe(pts, r, mat, tint, _few(r, n), bend, min(k, 4), caps)
def _l(o, ax, prof, mat, tint=WHITE, n=24, sx=1., caps=(True, True)): m = max(q[0] for q in prof); return _lathe(o, ax, prof, mat, tint, min(n, 8 if m < .016 else 12 if m < .045 else 16 if m < .07 else n), sx, caps)
R.box, R.cyl, R.pipe, R.lathe = _b, _c, _p, _l
def hull(a, b, r0, r1, mat='plastic', t=WHITE, n=22):    # a limb of a machine, thick, rounded at both ends
    a, b = V(a), V(b); L = (b - a).length; R.lathe(a, (b - a) / L, [(r0 * .55, -r0 * .5), (r0 * .9, -r0 * .25), (r0, 0), (r0 * .97, L * .25), (r1, L * .8), (r1, L), (r1 * .9, L + r1 * .25), (r1 * .55, L + r1 * .5)], mat, t, n)
def joint(p, ax, r, l, t=WHITE, c=SEA_):
    p, ax = V(p), V(ax).normalized(); R.lathe(p - ax * l / 2, ax, [(r * .8, 0), (r, .012), (r, l * .4), (r * .94, l * .42), (r * .94, l * .58), (r, l * .6), (r, l - .012), (r * .8, l)], 'plastic', t, 26); [R.lathe(p + ax * s * l / 2, ax * s, [(r * .62, -.001), (r * .62, .008), (r * .5, .011), (0, .011)], 'plastic', c, 20) for s in (-1, 1)]
def drape(w, d, y, drop, t, seed=0, nx=30, nz=26):       # a sheet lying over something w by d, about the origin
    q = random.Random(seed); a, b = q.uniform(0, 6), q.uniform(0, 6)
    def P(i, j):
        s, u = (i / nx * 2 - 1) * (w / 2 + drop), (j / nz * 2 - 1) * (d / 2 + drop); ex, ez = max(0, abs(s) - w / 2), max(0, abs(u) - d / 2); e = min(drop, math.hypot(ex, ez)); k = e / drop; x = math.copysign(min(abs(s), w / 2) + ex * .10 + .022 * k * math.sin(u * 21 + a) * (ex > 0), s); z = math.copysign(min(abs(u), d / 2) + ez * .10 + .022 * k * math.sin(s * 19 + b) * (ez > 0), u)
        return V((x, y - e * .97 + .004 * math.sin(s * 14 + a) * math.sin(u * 11 + b) * (1 - k), z))
    for o, fl in ((.004, 0), (0, 1)): R.add([P(i, j) + V((0, o, 0)) for j in range(nz + 1) for i in range(nx + 1)], [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i][::(1 if fl else -1)] for j in range(nz) for i in range(nx)], 'cloth', t)
# ------------------------------------------------------------------ shell: a small steel cell, 5.4 m square
X0, X1, Z1, H = -2.7, 2.7, 5.4, 2.6; OLV, GUN, AMB = (.20, .225, .135), (.085, .09, .095), (.72, .36, .04); ro = ((.13, 1.02), (1.03, 2.18), (2.19, H))
lining((X0, 0), (X1, 0), ro, (OLV, (.60, .60, .51), (.60, .60, .51)), [(-X0 - .5, -X0 + .5, 2.1)], back=H, rail=(1.03, AMB)); lining((X1, 0), (X1, Z1), ro, (OLV, (.54, .55, .46), (.60, .60, .51)), back=H); lining((X1, Z1), (X0, Z1), ro, (OLV, (.54, .55, .46), (.60, .60, .51)), back=H); lining((X0, Z1), (X0, 0), ro, (OLV, (.54, .55, .46), (.60, .60, .51)), back=H)
R.deck(X0, X1, 0, Z1, 0, 'rubber'); R.deck(X0, X1, 0, Z1, H, 'panel', up=False, tint=(.62, .63, .58)); R.floor(X0, X1, 0, Z1); doorway(tint=(.30, .33, .24), band=AMB)
for x in (-1.75, 1.75): R.lamp((x, H - .06, .7), (x, H - .06, 2.5), (0, -1, 0), .22); R.lamp((x, H - .06, 3.0), (x, H - .06, 4.8), (0, -1, 0), .22); bx(x, H - .03, 2.75,   .30, .06, 4.4, 'paint', DARK)
for z in (1.35, 4.15): bx(0, H - .05, z, X1 - X0, .10, .14, 'paint', DARK, .01)
rail_pipe((-.35, H - .16, .06), (-.35, H - .16, Z1 - .06), .03, 'paint', (.50, .09, .05), (0, .10, 0)); rail_pipe((-.24, H - .15, .06), (-.24, H - .15, Z1 - .06), .02, 'steel', WHITE, (0, .10, 0)); vent(.45, 2.75, H, .5, .5)
for x in (.0, -.12): turned((-.35, H - .19, 2.75 + x * 0), [(.030, 0), (.034, -.02), (.012, -.03), (.012, -.05), (.03, -.052), (.03, -.056), (0, -.056)][::-1], 'steel', n=16)

# ------------------------------------------------------------------ a rifle: butt down, muzzle up, its left side to +z
def rifle(k=0, sight=True, mag=True):
    m = 'plastic'; b = (.060, .062, .066); tan = (.33, .27, .17) if k % 3 == 1 else b
    bx(0, .175, 0, .036, .20, .10, m, tan, .012, 2); bx(0, .075, .004, .040, .018, .135, 'rubber', WHITE, .006); bx(0, .125, .038, .030, .10, .05, m, tan, .010); R.cyl((0, .26, -.012), (0, .36, -.012), .017, 'steel', (.35, .35, .36), 12)
    bx(0, .47, 0, .042, .24, .075, 'paint', GUN, .006); bx(0, .47, -.034, .046, .235, .020, 'paint', (.06, .062, .065), .003); [bx(0, .37 + i * .021, -.047, .021, .011, .008, 'paint', (.06, .062, .065), 0) for i in range(22)]
    R.loft([[(x, y, z) for x, y, z in ((-.015, .40 - s, .03 + s * 2.3), (.015, .40 - s, .03 + s * 2.3), (.015, .435 - s, .035 + s * 2.3), (-.015, .435 - s, .035 + s * 2.3))] for s in (0, .015, .042)], m, tan); R.pipe([(0, .442, .036), (0, .452, .072), (0, .50, .072), (0, .512, .036)], .0035, 'steel', (.4, .4, .4), n=6, bend=.012, k=3); bx(0, .472, .048, .006, .010, .026, 'steel', r=.002)
    if mag: R.loft([[(x, .535 + dy + s * .10, .035 + s) for x, dy in ((-.012, 0), (.012, 0), (.012, .058), (-.012, .058))] for s in (0, .06, .12, .165)], 'paint', (.10, .105, .10)); bx(0, .583, .204, .028, .062, .012, m, b, .003)
    bx(.0225, .50, -.012, .004, .085, .022, 'steel', (.5, .5, .5), .001); R.cyl((-.022, .435, .012), (-.027, .435, .012), .008, 'steel', n=10); bx(-.024, .56, 0, .006, .02, .03, 'steel', r=.002)
    bx(0, .725, -.004, .044, .27, .054, m, tan, .010); [bx(q * .0215, .64 + i * .036, -.004, .004, .020, .022, 'rubber', BLACK, 0) for q in (-1, 1) for i in range(6)]
    R.cyl((0, .85, -.008), (0, 1.02, -.008), .0095, 'paint', GUN, 12); R.cyl((0, .97, -.008), (0, 1.045, -.008), .0135, 'paint', (.05, .05, .052), 12); [bx(0, .985 + i * .014, -.008, .030, .005, .008, 'rubber', BLACK, 0) for i in range(4)]; bx(0, .845, -.040, .008, .022, .04, 'steel', (.3, .3, .3), .002)
    if sight: bx(0, .51, -.073, .030, .062, .044, m, b, .006); turned((0, .478, -.082), [(.018, 0), (.018, .066), (.014, .066), (.014, .060), (0, .060)], 'plastic', b, 16); R.cyl((.018, .51, -.08), (.028, .51, -.08), .008, m, b, 10)
def gunrack(n, n0, miss=()):                             # n places side by side from x = 0 on
    w = n * .165; bx(w / 2, .11, .21, w + .10, .22, .42, 'paint', OLV, .008); bx(w / 2, .226, .21, w + .04, .014, .38, 'rubber', WHITE, .003); bx(w / 2, 1.10, .045, w + .10, .16, .05, 'paint', OLV, .008); bx(w / 2, .70, .045, w + .10, .08, .05, 'paint', OLV, .006)
    for q in (-.03, w + .03): bx(q, .85, .06, .05, 1.70, .10, 'paint', OLV, .006); bx(q, .72, .24, .03, .06, .40, 'steel')
    bx(w / 2, 1.68, .13, w + .11, .05, .26, 'paint', OLV, .008); R.lamp((.05, 1.652, .20), (w - .05, 1.652, .20), (0, -1, 0), .03, 'lamp', False)
    for i in range(n):
        x = (i + .5) * .165
        for q in (-1, 1): bx(x + q * .035, 1.10, .115, .010, .06, .10, 'rubber', WHITE, .003); bx(x + q * .062, .25, .20, .008, .05, .20, 'steel', r=.002)
        bx(x, 1.145, .073, .05, .024, .003, 'plastic', AMB if i % 4 else PAPER, .001)
        if i in miss: R.pipe([(x, 1.10, .08), (x, 1.10, .16)], .004, 'steel', n=6); bx(x, 1.075, .165, .05, .07, .003, 'plastic', RED, .002); continue
        with at(x, .20, .165, U(-1.5, 1.5)): rifle(n0 + i, (n0 + i) % 4 != 2)
    R.piece = 'Bar%d' % n0; A['moves'].append('Bar%d: the lock bar of the rack swings up 90 degrees' % n0); R.cyl((-.05, .72, .335), (w + .05, .72, .335), .013, 'steel', CHROME, 14); bx(w + .055, .72, .335, .05, .07, .05, 'steel'); R.piece = ''
    x = w + .055; bx(x, .665, .365, .055, .06, .026, 'steel', (1.3, 1.0, .45), .006, 2); R.pipe([(x - .016, .69, .365), (x - .016, .735, .365), (x + .016, .735, .365), (x + .016, .69, .365)], .0045, 'steel', CHROME, n=8, bend=.014); turned((x, .662, .378), [(.008, 0), (.008, .002), (0, .002)], 'steel', n=12, ax=(0, 0, 1))
with at(X0 + .03, 0, 3.95, 90): gunrack(13, 0, (4, 9))
A['pieces']['Bar0'] = [X0 + .365, .72, 3.95]; R.block(X0, X0 + .45, 1.70, 4.05)
with at(X1 - .03, 0, 1.10, -90): gunrack(9, 20, (6,))
A['pieces']['Bar20'] = [X1 - .365, .72, 1.10]; R.block(X1 - .45, X1, 1.0, 2.72)

# ------------------------------------------------------------------ helmets, armour and boxes at the back
def helmet(t):
    S_ = [(0, .128, .108), (.03, .138, .118), (.09, .134, .112), (.14, .108, .09), (.17, .066, .055), (.18, .02, .018)]; R.loft([[(math.sin(t_) * b, y - (.035 * max(0, math.cos(t_)) if y < .05 else 0) + (.03 * max(0, math.cos(t_)) if y < .01 else 0), math.cos(t_) * a) for t_ in (i * pi / 14 for i in range(28))] for y, a, b in S_], 'plastic', t)
    bx(0, .10, .122, .05, .045, .03, 'plastic', DARK, .006); [bx(q * .113, .055, 0, .014, .03, .13, 'plastic', DARK, .004) for q in (-1, 1)]; R.pipe([(-.10, .0, .05), (-.07, -.012, .11), (.07, -.012, .11), (.10, .0, .05)], .006, 'cloth', DARK, n=6, bend=.03)
def vest(t):                                             # hangs on its hook, top at 0
    P = lambda y, w, d, c=0.: [(math.copysign(abs(math.sin(a)) ** .7, math.sin(a)) * w, y, c + math.copysign(abs(math.cos(a)) ** .8, math.cos(a)) * d) for a in (i * pi / 13 for i in range(26))]
    R.loft([P(y, w, d) for y, w, d in ((-.60, .20, .09), (-.58, .225, .11), (-.35, .235, .12), (-.20, .225, .115), (-.10, .17, .09), (-.07, .15, .07))], 'cloth', t); [R.pipe([(q * .11, -.09, .08), (q * .10, .0, .05), (q * .09, .0, -.02), (q * .10, -.09, -.07)], .024, 'cloth', t, n=8, bend=.05) for q in (-1, 1)]
    for i in range(3): bx((i - 1) * .125, -.44, .145, .105, .15, .055, 'cloth', tuple(c * .85 for c in t), .012, 2); bx((i - 1) * .125, -.385, .175, .09, .05, .012, 'cloth', tuple(c * .7 for c in t), .004)
    bx(0, -.24, .125, .30, .10, .02, 'cloth', tuple(c * .8 for c in t), .005); bx(-.07, -.23, .138, .10, .035, .004, 'cloth', AMB, .001); R.pipe([(.12, -.18, .13), (.17, -.12, .11), (.13, -.02, .05)], .005, 'rubber', WHITE, n=6, bend=.03); bx(.12, -.21, .142, .045, .09, .022, 'plastic', DARK, .004)
with at(0, 0, Z1 - .026, 180):
    w = 3.5; [bx(-w / 2 + i * w / 5, 1.05, .22, .022, 2.10, .44, 'paint', OLV, .003) for i in range(6)]; [bx(0, y, .22, w, .022, .44, 'paint', OLV, .003) for y in (.10, .46, 1.60, 2.09)]; bx(0, .05, .20, w, .10, .38, 'paint', DARK)
    bx(0, 1.06, .008, w, 2.0, .012, 'paint', (.17, .19, .115), 0)
    for i in range(5):
        x = -w / 2 + (i + .5) * w / 5; R.pipe([(x, 1.58, .22), (x, 1.53, .22), (x, 1.515, .25)], .006, 'steel', n=8, bend=.02)
        if i != 3:
            with at(x, 1.50, .23, U(-6, 6)): vest(((.15, .165, .10), (.10, .105, .11))[i % 2])
        else: R.pipe([(x - .18, 1.44, .22), (x, 1.52, .22), (x + .18, 1.44, .22), (x - .18, 1.44, .22)], .006, 'steel', n=6, bend=.02)
        if i != 1:
            with at(x + .02, 1.635, .24, U(-25, 25)): helmet(((.15, .165, .10), (.13, .135, .14))[i % 2])
        else: folded((x, 1.612, .22), 5, (.15, .165, .10), .34, .26, 6)
        with at(x + U(-.05, .05), .112, .24, U(-6, 6)):
            for q in (-1, 1):                            # boots
                R.loft([[(q * .085 + math.sin(t) * a, y, c + math.cos(t) * b) for t in (k * pi / 9 for k in range(18))] for y, a, b, c in ((0, .048, .14, 0), (.03, .05, .142, 0), (.07, .045, .115, -.02), (.11, .043, .075, -.055), (.24, .047, .065, -.06), (.27, .046, .064, -.06))], 'rubber', (1.7, 1.6, 1.4)); [R.pipe([(q * .085 - .025, .10 + j * .032, .03 - j * .012), (q * .085 + .025, .105 + j * .032, .03 - j * .012)], .0035, 'cloth', GREY, n=5) for j in range(4)]
        bx(x, 1.545, .445, .16, .05, .004, 'plastic', PAPER, .001); [R.cyl((x + q * .02, 1.545, .4455), (x + q * .02, 1.545, .449), .003, 'steel', n=6, e=.0005) for q in (-3, 3)]
R.block(-1.80, 1.80, Z1 - .52, Z1)
def ammo(t=OLV, open_=False):
    bx(0, .085, 0, .15, .17, .28, 'paint', t, .006); bx(0, .18, 0, .158, .022, .288, 'paint', t, .005); R.pipe([(0, .19, -.06), (0, .215, -.055), (0, .215, .055), (0, .19, .06)], .006, 'steel', n=8, bend=.015); bx(0, .13, .147, .04, .07, .012, 'steel', r=.003); bx(.0765, .09, 0, .002, .05, .16, 'paint', AMB, 0); [bx(q * .076, .05, 0, .004, .012, .24, 'paint', tuple(c * .8 for c in t), .001) for q in (-1, 1)]
for x, z, y, a in ((2.30, 3.15, 0, 90), (2.30, 3.33, 0, 88), (2.32, 3.51, 0, 91), (2.30, 3.24, .20, 86), (2.31, 3.43, .20, 92), (2.30, 3.33, .40, 80), (2.32, 3.72, 0, 95), (-2.36, 1.42, 0, 4), (-2.37, 1.42, .20, -7)):
    with at(x, y + .003, z, a): ammo(OLV if y < .3 else (.24, .20, .11))
R.block(2.05, X1, 3.02, 3.85)
with at(2.32, 0, 4.45): cabinet(.70, 1.25, .001 + .0, 1, [1], OLV) if False else None
with at(X1 - .03, 0, 4.35, -90): cabinet(.80, 1.30, .50, 2, [1.6, 1, 1, 1, 1, 1], (.20, .215, .17), (.23, .245, .19), top=('steel', WHITE), open_=(0, 4)); [bx(-.2 + i * .035, 1.045, .60, .018, .05, .08, 'paint', GUN, .003) for i in range(6)]; bottle((.22, 1.335, .2), .20, .035, (.12, .30, .16)); bottle((.12, 1.335, .16), .15, .028, (.7, .55, .1)); mug((-.12, 1.335, .25), (.10, .12, .10), 40)
R.block(X1 - .58, X1, 3.92, 4.80)

# ------------------------------------------------------------------ the bench in the middle, one rifle in pieces on its cloth
bxz = 2.75
for x in (-.70, .70):
    for z in (-.30, .30): bx(x, .43, bxz + z, .06, .86, .06, 'paint', DARK, .006); bx(x, .012, bxz + z, .11, .012, .11, 'steel'); [screw((x + a * .04, .018, bxz + z + b * .04), (0, 1, 0)) for a in (-1, 1) for b in (-1, 1)]
bx(0, .885, bxz, 1.60, .05, .80, 'steel', r=.008, seg=2); bx(0, .22, bxz, 1.42, .025, .62, 'paint', DARK); [bx(0, .82, bxz + q * .33, 1.36, .07, .02, 'paint', DARK) for q in (-1, 1)]; R.block(-.80, .80, bxz - .40, bxz + .40); y = .911
bx(-.10, y + .002, bxz, 1.0, .004, .56, 'cloth', (.10, .13, .10), .001)
with at(-.52, y + .045, bxz - .10, 0, 0, -90):
    with at(0, 0, 0, 90): bx(0, .47, 0, .042, .24, .075, 'paint', GUN, .006); bx(0, .47, -.034, .046, .235, .02, 'paint', GUN, .003); [bx(0, .37 + i * .021, -.047, .021, .011, .008, 'paint', GUN, .001) for i in range(11)]; bx(0, .17, 0, .036, .20, .10, 'plastic', (.33, .27, .17), .012, 2); R.cyl((0, .26, -.012), (0, .36, -.012), .017, 'steel', n=12)
R.cyl((-.42, y + .015, bxz + .10), (.08, y + .015, bxz + .12), .010, 'paint', GUN, 14); R.cyl((.0, y + .015, bxz + .117), (.09, y + .015, bxz + .12), .014, 'paint', DARK, 14); R.cyl((-.40, y + .013, bxz + .20), (-.25, y + .013, bxz + .205), .012, 'steel', n=14); ring((0, 0, 0), (0, 1, 0), .01, .001, 'steel') if False else None
P_ = [(-.18 + i * .0016, y + .012 + math.sin(i * .9) * .008, bxz + .205 + math.cos(i * .9) * .008) for i in range(90)]; R.pipe(P_, .0012, 'steel', CHROME, n=4, bend=.0005, k=1)      # its spring
with at(.22, y + .03, bxz + .16, 30, 0, 90): bx(0, 0, 0, .044, .27, .054, 'plastic', (.33, .27, .17), .010)
for i, (x, z) in enumerate(((.12, -.02), (.16, .03), (.20, -.05), (.10, .05), (.24, .02))): R.cyl((x, y + .004, bxz + z), (x, y + .012 + i * .002, bxz + z), .005, 'steel', n=8)
with at(.33, y + .013, bxz - .16, 20, 90): R.loft([[(x, dy + s * .10, s) for x, dy in ((-.012, 0), (.012, 0), (.012, .058), (-.012, .058))] for s in (0, .06, .12, .165)], 'paint', (.10, .105, .10))
bottle((.60, y, bxz - .24), .13, .024, (.62, .42, .06), RED); bottle((.67, y, bxz - .20), .11, .022, (.15, .15, .16), WHITE); folded((.60, y, bxz + .05), 12, (.55, .20, .06), .20, .16, 3); crumple((.42, y + .03, bxz + .20), .05, 4, (.5, .48, .42))
R.cyl((-.62, y + .006, bxz + .32), (.15, y + .006, bxz + .345), .003, 'steel', CHROME, 8); R.cyl((-.66, y + .008, bxz + .319), (-.60, y + .007, bxz + .321), .010, 'plastic', RED, 10); turned((.16, y + .006, bxz + .3452), [(.009, 0), (.011, .01), (.011, .045), (.004, .055), (0, .056)], 'cloth', (.5, .4, .2), 12, (1, 0, .03))
for i, t in enumerate((RED, AMB, RED)): R.cyl((-.70 + i * .035, y + .012, bxz - .32), (-.70 + i * .035, y + .012, bxz - .22), .011, 'plastic', t, 12); R.cyl((-.70 + i * .035, y + .012, bxz - .22), (-.70 + i * .035, y + .012, bxz - .12), .0035, 'steel', CHROME, 8)
clipboard((-.62, y, bxz + .16), 78); mug((.70, y, bxz + .28), (.62, .30, .10), 200)
with at(.58, .235, bxz + .02, 8): ammo()
with at(.38, .235, bxz - .05, -4): ammo((.24, .20, .11))
with at(-.35, .233, bxz, 90): bx(0, .10, 0, .26, .20, .52, 'plastic', (.09, .10, .10), .014, 2); bx(0, .205, 0, .27, .02, .53, 'plastic', (.11, .12, .12), .008); [bx(.138, .19, q * .16, .012, .05, .05, 'steel') for q in (-1, 1)]; R.pipe([(.13, .12, -.06), (.17, .12, -.06), (.17, .12, .06), (.13, .12, .06)], .008, 'plastic', DARK, n=8, bend=.015)
arm([(.72, .91, bxz - .36), (.70, 1.25, bxz - .34), (.35, 1.50, bxz - .14)], .010, 'paint', DARK, .016); turned((.35, 1.50, bxz - .14), [(.03, .02), (.035, 0), (.085, -.055), (.082, -.058), (.03, -.02), (0, -.02)], 'paint', AMB, 24); R.lathe((.35, 1.447, bxz - .14), (0, -1, 0), [(.065, 0), (.065, .003)], 'lamp', n=20)
stool(-.10, 3.55, (.10, .105, .11), .60, yaw=30); R.sign('spot1', (.1, 0, 2.0), (0, 1, 0), (0, 0, -1), 1.0, .002, 30); R.sign('spot2', (-1.3, 0, 4.4), (0, 1, 0), (0, 0, -1), .9, .002, 80); R.sign('spot2', (1.2, 0, 1.0), (0, 1, 0), (0, 0, -1), .8, .002, 150)

# ------------------------------------------------------------------ by the door: the book of who took what, keys, alarm
with at(1.55, 0, .026): bx(0, 1.05, .16, .62, .03, .30, 'steel', r=.006); [R.pipe([(q * .24, .82, .01), (q * .24, 1.03, .26)], .008, 'steel', n=8) for q in (-1, 1)]; clipboard((-.12, 1.067, .17), 6); bx(.17, 1.09, .14, .13, .05, .10, 'plastic', DARK, .01, 2); bx(.17, 1.117, .14, .06, .004, .05, 'glow', r=.001)
R.screen((1.55, 1.62, .06), (0, 0, 1), .62, .40, 'log'); R.sign('note3', (1.99, 1.66, .026), (0, 0, 1), turn=3); R.sign('note1', (1.99, 1.52, .026), (0, 0, 1), turn=-4)
with at(-1.35, 1.52, .026):                              # key box, open
    bx(0, 0, .01, .46, .52, .02, 'paint', DARK); [bx(q * .225, 0, .045, .012, .52, .09, 'paint', OLV, .002) for q in (-1, 1)]; [bx(0, q * .255, .045, .46, .012, .09, 'paint', OLV, .002) for q in (-1, 1)]
    for j in range(4):
        for i in range(6):
            x, y_ = -.175 + i * .07, .18 - j * .12; R.pipe([(x, y_, .02), (x, y_, .045), (x, y_ + .01, .05)], .0025, 'steel', CHROME, n=6, bend=.006)
            if RN.random() < .78: ring((x, y_ - .012, .040), (0, 0, 1), .011, .0015, 'steel', CHROME, 14, 5); bx(x + U(-.003, .003), y_ - .045, .040, .016, .042, .003, 'steel', (1.2, 1.0, .6), .001); bx(x, y_ - .035, .046, .022, .03, .003, 'plastic', (AMB, RED, (.1, .3, .5))[RN.randrange(3)], .001)
    with at(-.232, 0, .09, -105): bx(.23, 0, .005, .46, .52, .014, 'paint', OLV); bx(.43, 0, .02, .02, .08, .02, 'steel')
with at(-2.25, 1.55, .026): jbox(.26, .40, DARK)
R.pipe([(-2.25, 1.75, .07), (-2.25, H - .02, .07)], .012, 'steel', n=10); R.pipe([(-2.18, 1.75, .06), (-2.18, 2.3, .06), (-.24, 2.3, .06), (-.24, H - .15, .06)], .008, 'rubber', WHITE, n=8, bend=.06)
with at(-2.30, .22, .02): extinguisher()
bx(0 + .95, 2.36, .05, .40, .12, .06, 'paint', DARK); R.sign('alarm', (.95, 2.36, .081), (0, 0, 1), w=.36); turned((X1 - .35, H - .001, .35), [(.07, 0), (.07, -.05), (.05, -.052), (.05, -.10), (.03, -.125), (0, -.13)][::-1], 'red', n=18); A['beacons'].append([X1 - .35, H - .15, .35])
A['posts'].append([-.10, 3.55, .22]); A['wish'] += ['무기고 · 승인된 승무원만', '반출 대장에 이름과 시각을 적을 것', '장전 금지 구역', '열쇠는 제자리에']
A['views'] = [[(-.2, 1.62, .35), (-.3, 1.0, 4.5)], [(1.6, 1.62, 4.6), (-2.2, .9, 1.9)], [(-1.7, 1.6, .7), (2.3, .9, 3.4)], [(-.15, 1.62, 1.95), (0, .85, 2.9)], [(-.6, 1.5, 3.5), (-2.6, .85, 2.9)], [(-.6, 1.62, 4.5), (.3, 1.3, 0)]]
bake(R, 'armory', sys.argv[sys.argv.index('--') + 1], eyes_in(-2.1, 2.0, .3, 4.7, 80))
