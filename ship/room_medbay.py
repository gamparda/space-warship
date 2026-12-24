"""The sick bay of deck 3: five beds, a scanner, medicines, and a desk that sees all of it.   blender -b --factory-startup --python room_medbay.py -- OUTDIR"""
SEED = 31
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
# ------------------------------------------------------------------ shell: light, mint and white, 17.4 x 11.4 m
X0, X1, Z1, H = -8.7, 8.7, 11.4, 2.8; MINT, CREAM, SEA, BLUE = (.52, .70, .62), (.88, .87, .82), (.13, .36, .33), (.16, .34, .50); ro = ((.13, 1.05), (1.06, 2.18), (2.19, H)); tn = (MINT, CREAM, CREAM)
lining((X0, 0), (X1, 0), ro, tn, [(-X0 - .5, -X0 + .5, 2.1)], back=H, rail=(1.05, SEA)); lining((X1, 0), (X1, Z1), ro, tn, back=H, rail=(1.05, SEA)); lining((X1, Z1), (X0, Z1), ro, tn, back=H, rail=(1.05, SEA)); lining((X0, Z1), (X0, 0), ro, tn, back=H, rail=(1.05, SEA))
R.deck(X0, X1, 0, Z1, 0, 'plastic', tint=(.44, .52, .52)); R.deck(X0, X1, 0, Z1, H, 'panel', up=False); R.floor(X0, X1, 0, Z1); doorway(tint=CREAM, band=SEA)
for z in (2.0, 5.6, 8.9):
    for x in (-6.4, -2.2, 2.2, 6.4): R.lamp((x - .75, H - .006, z), (x + .75, H - .006, z), (0, -1, 0), .30)
for x in (-4.35, 4.35): bx(x, H - .06, Z1 / 2, .22, .12, Z1, 'paint', (.60, .64, .62), .012, 2); [bx(x, H / 2, z, .22, H, .12, 'paint', (.60, .64, .62), .012, 2) for z in (.06, Z1 - .06)]
for x, z in ((0, 3.8), (-6.4, 7.2), (6.4, 7.2)): vent(x, z, H)
R.quad((-.45, .0015, .3), (-.45, .0015, 7.6), (-.35, .0015, 7.6), (-.35, .0015, .3), 'paint', SEA); R.quad((-.35, .0016, 3.0), (-.35, .0016, 3.1), (-6.0, .0016, 3.1), (-6.0, .0016, 3.0), 'paint', (.75, .42, .06))

# ------------------------------------------------------------------ a bed with everything that belongs to it; its head at z = 0
def bed(k, used):
    for x in (-.40, .40):
        for z in (.35, 1.95): caster(x, z, .16, U(0, 90))
    bx(0, .20, 1.15, .86, .06, 1.86, 'steel', r=.01, seg=2); [R.cyl((0, .22, z), (0, .46, z), .055, 'plastic', GREY, 18) for z in (.70, 1.60)]; bx(0, .48, 1.15, .90, .05, 2.02, 'paint', CREAM, .012, 2); bx(0, .515, 1.15, .84, .03, 1.94, 'plastic', GREY, .008)
    P = lambda w, d, y, zc: [(w * math.copysign(abs(math.cos(t)) ** .22, math.cos(t)), y, zc + d * math.copysign(abs(math.sin(t)) ** .22, math.sin(t))) for t in (i * 2 * pi / 48 for i in range(48))]
    R.loft([P(.40, .95, .53, 1.15), P(.425, .98, .55, 1.15), P(.43, .985, .63, 1.15), P(.42, .975, .655, 1.15), P(.39, .945, .665, 1.15)], 'cloth', (.86, .92, .92))
    def pad(w, d, h, c, t):
        L = []
        for j in range(9): f = math.sin(j / 8 * pi) ** .45 if 0 < j < 8 else .25; L.append([(c[0] + w * f * math.copysign(abs(math.cos(a)) ** .5, math.cos(a)), c[1] + h * (j / 8 - .5), c[2] + d * f * math.copysign(abs(math.sin(a)) ** .5, math.sin(a))) for a in (i * pi / 16 for i in range(32))])
        R.loft(L, 'cloth', t)
    pad(.31, .19, .13, (0, .72, .42), WHITE)
    m, n = 26, 18; q = random.Random(k); z0 = 1.02 if used else .80      # the blanket, hanging over both sides, thrown back where someone got up
    def B_(u, v):
        x = (u - .5) * 1.26; z = z0 + v * (2.17 - z0); y = .695 + .008 * math.sin(x * 11 + v * 9 + k) + .006 * math.sin(z * 17 + x * 5); e = abs(x) - .435
        if e > 0: y -= e * .98 - .02 * math.sin(z * 19 + k) * e * 6; x = math.copysign(.440 + .02 * math.sin(z * 13 + k) * min(1, e * 5), x)
        if used and v < .30: y += .10 * math.sin((.30 - v) / .30 * pi) * (.6 + .4 * math.sin(x * 9 + 1)); z += .10 * (.3 - v) * math.sin(x * 7)
        return (x, y, z)
    c = ((.30, .50, .52), (.62, .34, .16), (.34, .42, .56))[k % 3]
    for s, fl in ((.007, 1), (0, 0)): R.add([V(B_(i / m, j / n)) + V((0, s, 0)) for j in range(n + 1) for i in range(m + 1)], [[j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i][::(-1 if fl else 1)] for j in range(n) for i in range(m)], 'cloth', c)
    if not used: R.pipe([(-.44, .70, z0 + .02), (.44, .70, z0 + .02)], .022, 'cloth', WHITE, n=10)
    for z, h in ((.10, 1.08), (2.20, .86)): R.box((0, h - .20, z), (.92, .36, .035), 'plastic', CREAM, .015, seg=2); R.box((0, h - .20, z + (.019 if z > 1 else -.019)), (.70, .22, .004), 'plastic', SEA, .002, seg=1); R.pipe([(-.41, .48, z), (-.41, h + .02, z), (.41, h + .02, z), (.41, .48, z)], .016, 'steel', CHROME, n=12, bend=.08)
    for sx in (-1, 1):                                    # side rails, one let down
        dy = -.26 if sx == 1 and used else 0; R.pipe([(sx * .485, .56 + dy, .55), (sx * .485, .90 + dy, .60), (sx * .485, .90 + dy, 1.40), (sx * .485, .56 + dy, 1.45)], .013, 'steel', CHROME, n=10, bend=.09); [R.cyl((sx * .485, .60 + dy, .72 + i * .14), (sx * .485, .895 + dy, .72 + i * .14), .007, 'steel', CHROME, 8) for i in range(5)]
    bx(.30, .80, 2.224, .20, .28, .006, 'plastic', GREY); bx(.30, .79, 2.229, .17, .22, .003, 'cloth', PAPER, 0)
def drip(yaw=0.):
    for i in range(5): a = i * 2 * pi / 5; e = (math.cos(a) * .24, .07, math.sin(a) * .24); R.pipe([(0, .11, 0), e], .012, 'steel', n=8); caster(e[0], e[2], .075, i * 40)
    R.cyl((0, .10, 0), (0, 1.95, 0), .012, 'steel', CHROME, 14); [R.pipe([(0, 1.93, 0), (q * .10, 1.97, 0), (q * .15, 1.93, 0), (q * .16, 1.95, 0)], .005, 'steel', CHROME, n=8, bend=.02) for q in (-1, 1)]
    P = lambda w, d, y: [(.15 + w * math.copysign(abs(math.cos(t)) ** .6, math.cos(t)), y, d * math.sin(t)) for t in (i * pi / 11 for i in range(22))]; R.loft([P(.02, .004, 1.92), P(.055, .012, 1.89), P(.062, .024, 1.82), P(.062, .030, 1.74), P(.045, .02, 1.69), P(.012, .008, 1.665)], 'plastic', (.93, .96, .95)); bx(.15, 1.79, .030, .07, .07, .004, 'cloth', PAPER, .001)
    R.cyl((.15, 1.60, 0), (.15, 1.665, 0), .010, 'plastic', (.9, .95, .95), 12); R.pipe([(.15, 1.60, 0), (.16, 1.25, .03), (.05, 1.02, .08), (.02, .98, .06)], .0028, 'plastic', (.9, .95, .95), n=6, bend=.10); bx(0, 1.06, .05, .12, .20, .10, 'plastic', CREAM, .012, 2); bx(0, 1.10, .101, .08, .05, .003, 'glow', r=.001); [bx((i - 1) * .03, 1.03, .101, .018, .014, .005, 'plastic', (SEA, GREY, RED)[i], .002) for i in range(3)]
BEDS = [-6.9, -3.45, 0., 3.45, 6.9]
for k, x in enumerate(BEDS):
    with at(x, 0, Z1 - .03, 180):
        with at(0, 0, .05): bed(k, k in (1, 4))
        bx(0, 1.42, .045, 1.9, .20, .09, 'paint', CREAM, .012, 2); bx(0, 1.525, .05, 1.8, .012, .05, 'glow', r=.002); [turned((-.75 + i * .16, 1.42, .0901), [(.030, 0), (.030, .010), (.018, .014), (.016, .035), (0, .035)], 'steel', (CHROME, (.3, .9, .5), (.4, .7, 1.2), (1.2, 1.0, .3))[i % 4], 16, (0, 0, 1)) for i in range(4)]
        with at(.35, 1.42, .09): socket(3)
        with at(.78, 1.42, .09): bx(0, 0, .03, .09, .14, .06, 'plastic', GREY); R.pipe([(0, .02, .06), (0, -.10, .10), (.05, -.45, .09), (-.02, -.60, .05), (.03, -.18, .07)], .006, 'plastic', CREAM, n=7, bend=.09)
        R.pipe([(-.59, 1.42, .11), (-.59, 1.20, .16), (-.50, .95, .12), (-.42, .98, .30)], .006, 'plastic', (.35, .65, .42), n=7, bend=.10)
        R.lamp((-.55, 2.02, .10), (.55, 2.02, .10), (0, -.7, .7), .06, on=k % 2 == 0); bx(0, 2.03, .05, 1.2, .10, .10, 'paint', CREAM, .012, 2)
        arm([(-.62, 1.62, .04), (-.62, 1.62, .30)], .018, 'paint', CREAM)
        with at(-1.08, 0, .55, 20): drip()
        with at(.98, 0, .26): cabinet(.50, .74, .44, 1, [1, 2.2], CREAM, MINT, top=('plastic', (.80, .84, .82))); mug((-.12, .772, .22), ((.10, .32, .32), (.62, .30, .10), (.7, .7, .66))[k % 3], 70 * k); bottle((.10, .772, .16), .20, .032, (.80, .88, .90), BLUE) if k != 2 else crumple((.08, .80, .2), .05, 8)
        turned((.55, .001, .30), [(.10, 0), (.12, .004), (.14, .10), (.145, .10), (.12, .012), (0, .012)], 'plastic', (.62, .72, .72), 24) if k == 3 else None
    R.block(x - .50, x + .50, Z1 - 2.32, Z1, .04); R.block(x - 1.25, x - .72, Z1 - .55, Z1, .05); R.screen((x + .62, 1.72, Z1 - .34), (-.25, 0, -1), .46, .32, ('sys', 'log', 'sys', 'pwr', 'sys')[k]); A['posts'].append([x + 1.08, Z1 - .58, .20])
for k, x in enumerate((-5.18, -1.72, 1.72, 5.18)):       # rails and half drawn curtains between the beds
    R.pipe([(x, 2.36, Z1 - .04), (x, 2.36, Z1 - 2.75)], .014, 'steel', CHROME, n=12); [R.cyl((x, 2.36, z), (x, H, z), .006, 'steel', n=8) for z in (Z1 - .9, Z1 - 2.7)]; a = (1.0, 2.6, 1.3, 2.2)[k]; curtain((x, Z1 - .10), (x, Z1 - .10 - a), .30, 2.325, ((.95, 1.20, 1.12), (1.15, 1.25, 1.22))[k % 2], (1.25, .8, 1.1, .75)[k], k); R.block(x, x, Z1 - .1 - a, Z1, -.02)

# ------------------------------------------------------------------ the scanner on the left: a ring one slides into
sx, sz = -6.55, 4.6
with at(sx, 0, sz):
    P = [(.43, -.42), (.47, -.46), (.70, -.47), (.98, -.44), (1.06, -.36), (1.08, -.10), (1.08, .10), (1.06, .36), (.98, .44), (.70, .47), (.47, .46), (.43, .42), (.41, .30), (.41, -.30), (.43, -.42)]
    R.lathe((0, 1.12, 0), (0, 0, 1), P, 'plastic', CREAM, 64, caps=(False, False)); bx(0, .16, 0, 1.75, .32, .78, 'plastic', CREAM, .03, 3); bx(0, .05, 0, 1.85, .10, .86, 'plastic', GREY, .01)
    for q in (-1, 1): ring((0, 1.12, q * .463), (0, 0, 1), .60, .012, 'glow', n=48, k=6); ring((0, 1.12, q * .455), (0, 0, 1), .86, .010, 'plastic', SEA, n=48, k=6)
    for q in (-1, 1): bx(q * .80, 1.55, .455, .14, .20, .03, 'plastic', DARK, .006); [bx(q * .80 + (i % 2 - .5) * .05, 1.60 - (i // 2) * .045, .473, .03, .028, .006, 'plastic', (SEA, GREY, YEL, RED, GREY, GREY)[i], .003) for i in range(6)]
    bx(0, .42, 1.60, .52, .84, 1.5, 'plastic', CREAM, .04, 3); bx(0, .90, 1.05, .46, .06, 2.7, 'plastic', GREY, .012, 2); R.loft([[(w * math.copysign(abs(math.cos(t)) ** .3, math.cos(t)), y, 1.05 + d * math.copysign(abs(math.sin(t)) ** .3, math.sin(t))) for t in (i * pi / 20 for i in range(40))] for y, w, d in ((.93, .21, 1.30), (.95, .23, 1.32), (.985, .23, 1.32), (.998, .21, 1.30))], 'plastic', SEA); R.box((0, 1.03, -.02), (.26, .06, .20), 'cloth', WHITE, .025, seg=3)
    folded((0, 1.0, 1.75), 4, (.62, .34, .16), .38, .30, 5); [R.pipe([(q * .30, .02, .9), (q * .60, .02, .75), (q * .75, .06, .45)], .014, 'rubber', WHITE, n=8, bend=.12) for q in (-1, 1)]
R.cyl((sx + 1.15, H, sz + .06), (sx + 1.15, 1.75, sz + .06), .022, 'steel', CHROME, 14); R.block(sx - .98, sx + .98, sz - .48, sz + .48); R.block(sx - .28, sx + .28, sz + .4, sz + 2.40); R.screen((sx + 1.15, 1.75, sz + .10), (0, 0, 1), .50, .22, 'sys')
with at(X0 + .03, 0, 2.05, 90): cabinet(1.8, .90, .60, 3, [1, 1.4], CREAM, MINT, top=('plastic', (.80, .84, .82))); [bx(-.45 + i * .02, .94, .40, .30 if i < 1 else .001, .02, .14, 'plastic', DARK, .004) for i in range(1)]; [bx(-.57 + (i % 10) * .026, .953, .36 + (i // 10) * .026, .020, .008, .020, 'plastic', (.8, .8, .78), .003) for i in range(40)]; mug((.62, .932, .34), (.10, .32, .32), 20); clipboard((.25, .932, .34), 12); bx(.72, 1.0, .12, .10, .14, .10, 'plastic', DARK)
R.screen((X0 + .30, 1.36, 2.35), (1, 0, 0), .62, .42, 'eye'); R.screen((X0 + .30, 1.36, 1.65), (1, 0, 0), .62, .42, 'sys'); [R.cyl((X0 + .26, .93, z), (X0 + .26, 1.18, z), .018, 'steel', n=12) for z in (1.65, 2.35)]; R.block(X0, X0 + .66, 1.1, 3.0); stool(X0 + 1.15, 2.0, SEA, .50, True, 90); A['posts'].append([X0 + 1.15, 2.0, .24])

# ------------------------------------------------------------------ the desk in the middle, open towards the beds
def desk(w, d, h=1.10):
    bx(0, h / 2, 0, w, h - .06, .06, 'paint', CREAM, .008); bx(0, .06, .02, w, .12, .05, 'steel'); bx(0, h - .005, .05, w + .04, .045, .30, 'stone', r=.012, seg=2); bx(0, .74, -d / 2 + .02, w, .035, d, 'plastic', (.80, .84, .82), .008, 2); [bx(q * (w / 2 - .015), .37, -d / 2 + .02, .03, .74, d - .02, 'paint', CREAM) for q in (-1, 1)]; bx(0, .60, .034, w - .1, .10, .008, 'paint', SEA, .002); R.lamp((-w / 2 + .1, h - .040, .16), (w / 2 - .1, h - .040, .16), (0, -1, 0), .03, 'glow', False)
with at(1.35, 0, 4.55, 180): desk(3.0, .75)
with at(-.13, 0, 5.35, -90): desk(1.5, .70)
R.block(-.20, 2.90, 4.40, 5.30); R.block(-.25, .55, 4.4, 6.15)
for x, k in ((.95, 'log'), (1.60, 'sys'), (2.35, 'tac')): R.screen((x, 1.04, 4.86), (0, .10, 1), .50, .32, k); R.pipe([(x, .76, 4.80), (x, .92, 4.80)], .016, 'steel', n=10); bx(x, .763, 4.82, .20, .012, .14, 'plastic', DARK)
with at(1.55, .758, 5.13): bx(0, .010, 0, .44, .018, .15, 'plastic', DARK, .005); [bx(-.19 + (i % 15) * .027, .022, -.045 + (i // 15) * .030, .022, .008, .024, 'plastic', (.72, .73, .72), .003) for i in range(60)]
turned((1.98, .758, 5.13), [(.028, 0), (.03, .004), (.028, .02), (.012, .03), (0, .031)], 'plastic', DARK, 18, sx=.7); mug((2.70, .758, 5.05), (.62, .30, .10), 130); clipboard((.62, .758, 5.72), 60); clipboard((.30, 1.121, 4.52), -12); [bx(2.60 + U(-.01, .01), .765 + i * .012, 4.92, .21, .010, .29, 'plastic', ((.10, .32, .32), (.62, .30, .10), (.3, .4, .55), CREAM)[i % 4], .002) for i in range(6)]
turned((-.12, 1.121, 5.9), [(.06, 0), (.075, .01), (.085, .10), (.078, .10), (.07, .02), (0, .02)], 'ceramic', (.75, .78, .72), 26)
for i in range(16):                                      # somebody keeps a plant
    a = i * 2.4; l = .16 + .02 * (i % 5); f = V((math.cos(a), 0, math.sin(a))); o = V((-.12, 1.21, 5.9)); s_ = V((-f.z, 0, f.x)); L = [o + f * (l * t * (.5 + .05 * (i % 4))) + V((0, l * (1.5 * t - .9 * t * t * (.6 + .08 * (i % 5))), 0)) for t in (0, .25, .5, .75, 1)]; w = (.004, .013, .017, .012, .001); R.add([q for p, k in zip(L, w) for q in (p - s_ * k, p + s_ * k)], [[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in range(4)] + [[2 * j + 2, 2 * j + 3, 2 * j + 1, 2 * j] for j in range(4)], 'plastic', (.10, .32, .08))
stool(1.35, 5.75, SEA, .50, True, 170); stool(2.45, 5.9, SEA, .50, True, 200); A['posts'] += [[1.35, 5.75, .24], [2.45, 5.9, .24]]

# ------------------------------------------------------------------ east: medicine, hand basins, a trolley for the worst minutes
with at(X1 - .03, 0, 4.4, -90):
    cabinet(3.6, .90, .55, 6, [1, 2.2], CREAM, MINT, top=('stone', (1.3, 1.35, 1.3))); bx(0, 1.50, .008, 3.6, .02, .02, 'steel'); y0 = 1.48
    for i in range(7): bx(-1.8 + i * .6, 1.92, .16, .02, .88, .32, 'paint', CREAM, .003)
    for y in (1.49, 1.78, 2.07, 2.35): bx(0, y, .16, 3.6, .018, .32, 'paint', CREAM, .003); bx(0, y + .020, .325, 3.6, .022, .006, 'steel', r=.001)
    for y in (1.499, 1.789, 2.079):
        for i in range(6):
            x = -1.72 + i * .6
            while x < -1.8 + (i + 1) * .6 - .07:
                q = RN.random(); s = U(.05, .085)
                if q < .5: bottle((x + s / 2, y, .20), U(.11, .20), s / 2 - .004, ((.75, .30, .05), (.88, .88, .85), (.12, .30, .20), (.45, .14, .05), (.80, .84, .90))[RN.randrange(5)], (WHITE, SEA, RED)[RN.randrange(3)])
                elif q < .86: bx(x + s / 2, y + U(.05, .08), .18, s - .006, .13, .15, 'cloth', ((.85, .87, .86), (.20, .42, .48), (.80, .55, .20), (.65, .75, .72))[RN.randrange(4)], .002)
                x += s + .008
    R.lamp((-1.7, 1.47, .22), (1.7, 1.47, .22), (0, -1, 0), .04); sink((1.1, .933, .29), .50, .34) if False else None
    for x in (.85, 1.45): turned((x, .932, .30), [(.10, 0), (.13, .004), (.20, .11), (.205, .13), (.198, .132), (.12, .018), (0, .014)], 'ceramic', WHITE, 36); tap((x, .932, .07), .30, .20)
    with at(-1.35, .932, .28, 8): bx(0, .10, 0, .26, .20, .24, 'plastic', DARK, .01, 2); [bx(-.08 + i * .08, .205, 0, .05, .006, .16, 'plastic', GREY, .002) for i in range(3)]; bx(0, .13, .121, .16, .06, .003, 'glow', r=.001)
    for i in range(3): bx(-.75 + i * .17, .99, .16, .13, .11, .24, 'cloth', ((.20, .42, .60), (.55, .25, .50), (.80, .84, .90))[i], .003); crumple((-.75 + i * .17, 1.05, .18), .035, 40 + i, (.35, .55, .70))
    clipboard((-.28, .932, .32), -10); turned((.35, .932, .26), [(.045, 0), (.05, .003), (.05, .10), (.046, .10), (.045, .008), (0, .008)], 'steel', CHROME, 22); [R.pipe([(.35 + U(-.02, .02), .945, .26 + U(-.02, .02)), (.35 + U(-.06, .06), 1.10, .26 + U(-.04, .04))], .0035, 'steel', CHROME, n=6) for _ in range(6)]
    R.sign('wash', (1.95, 1.65, .0), (0, 0, 1), w=.30); [turned((1.15, 1.25, .001), [(.05, 0), (.05, .02), (.03, .024)], 'steel', n=18, ax=(0, 0, 1))]
R.block(X1 - .60, X1, 2.6, 6.2)
with at(6.6, 0, 6.4, 205):                               # the red trolley
    [caster(x, z, .14, U(0, 90)) for x in (-.26, .26) for z in (.06, .44)]
    with at(0, .10, 0): cabinet(.62, .88, .50, 1, [1.6, 1, 1, 1, .8], (.50, .06, .035), (.60, .07, .04), base=.04, top=('plastic', (.86, .88, .86)))
    R.pipe([(-.32, .80, .02), (-.42, .82, .02), (-.42, .82, .48), (-.32, .80, .48)], .012, 'steel', CHROME, n=10, bend=.05); bx(-.08, 1.11, .24, .34, .18, .28, 'plastic', (.80, .82, .80), .02, 3); bx(-.12, 1.14, .382, .18, .10, .004, 'glow', r=.002); turned((.04, 1.13, .381), [(.022, 0), (.022, .012), (.018, .016), (0, .016)], 'plastic', (.75, .42, .06), 16, (0, 0, 1))
    for q in (0, 1): bx(-.17 + q * .17, 1.225, .22, .11, .035, .09, 'plastic', DARK, .012, 2); R.pipe([(-.21 + q * .17, 1.24, .22), (-.21 + q * .17, 1.275, .22), (-.13 + q * .17, 1.275, .22), (-.13 + q * .17, 1.24, .22)], .010, 'plastic', (.75, .42, .06), n=8, bend=.02); R.pipe([(-.12 + q * .17, 1.225, .20), (.06 + q * .05, 1.24, .10), (.14, 1.10, .06), (.12, 1.03, .10)], .005, 'rubber', WHITE, n=6, bend=.05)
    turned((.40, .22, .25), [(.055, 0), (.06, .005), (.06, .50), (.045, .56), (.018, .59), (.018, .63)], 'paint', (.12, .40, .20), 22); [ring((.40, y, .25), (0, 1, 0), .064, .005, 'steel', n=22, k=6) for y in (.38, .62)]; R.pipe([(.40, .85, .25), (.42, .90, .30), (.30, 1.0, .42), (.22, 1.02, .40)], .005, 'plastic', (.9, .95, .9), n=6, bend=.06)
A['posts'].append([6.6 - .1, 6.4 - .22, .36])
# reception: weighing, chairs, first aid by the door
with at(-2.6, 0, .03):
    for i in range(3): R.box((i * .56, .44, .34), (.50, .06, .46), 'plastic', SEA, .025, seg=3); R.box((i * .56, .70, .085), (.50, .42, .05), 'plastic', SEA, .022, seg=3, rot=Matrix.Rotation(-.12, 3, 'X')); [R.pipe([(i * .56 + q * .235, .40, .5), (i * .56 + q * .235, .62, .52), (i * .56 + q * .235, .62, .12)], .012, 'steel', CHROME, n=8, bend=.04) for q in (-1, 1)]
    bx(.56, .36, .32, 1.7, .05, .07, 'steel'); [bx(x, .18, .32, .06, .36, .06, 'steel') for x in (-.05, 1.17)]; [bx(x, .012, .32, .08, .022, .50, 'steel') for x in (-.05, 1.17)]; folded((1.12, .472, .34), 20, (.34, .42, .56), .30, .24, 3)
R.block(-2.9, -1.18, 0, .62)
with at(2.3, 0, .03):
    cabinet(1.2, .90, .45, 2, [1, 1, 1], CREAM, MINT, top=('plastic', (.80, .84, .82))); bx(-.3, 1.03, .22, .30, .20, .20, 'plastic', (.10, .40, .24), .02, 3); [bx(-.3, 1.03, .322, w, h, .003, 'plastic', WHITE, 0) for w, h in ((.12, .035), (.035, .12))]; R.pipe([(-.36, 1.13, .22), (-.36, 1.16, .22), (-.24, 1.16, .22), (-.24, 1.13, .22)], .008, 'plastic', DARK, n=8, bend=.02); bottle((.12, .932, .20), .19, .034, (.85, .88, .86), BLUE); bottle((.21, .932, .24), .16, .03, (.75, .30, .05)); bin_((.95, 0, .25), .55, .18, (.70, .60, .10), (.62, .10, .05))
R.block(1.7, 2.92, 0, .52); A['posts'].append([3.25, .28, .20]); R.screen((2.3, 1.75, .07), (0, 0, 1), .95, .54, 'sys')
with at(5.6, 0, .60, -25):                               # wheeled chair
    for q in (-1, 1): ring((q * .30, .30, 0), (1, 0, 0), .29, .014, 'rubber', WHITE, 36); ring((q * .325, .30, 0), (1, 0, 0), .26, .007, 'steel', CHROME, 36, 6); [R.cyl((q * .30, .30, 0), (q * .30, .30 + math.sin(a) * .28, math.cos(a) * .28), .003, 'steel', CHROME, 5, .0005) for a in [i * pi / 7 for i in range(14)]]; R.cyl((q * .24, .30, 0), (q * .33, .30, 0), .025, 'steel', n=14); caster(q * .22, .42, .14, 10); R.pipe([(q * .235, .98, -.24), (q * .235, .92, -.12), (q * .235, .50, -.12), (q * .235, .48, .30), (q * .235, .14, .42), (q * .16, .11, .52)], .012, 'steel', CHROME, n=10, bend=.05); R.pipe([(q * .235, .66, -.12), (q * .235, .68, .20), (q * .235, .48, .24)], .012, 'steel', CHROME, n=10, bend=.05); bx(q * .235, .70, .05, .05, .03, .28, 'plastic', DARK, .010, 2); bx(q * .13, .11, .50, .17, .012, .14, 'plastic', DARK, .004); R.cyl((q * .235, .98, -.24), (q * .235, .97, -.13), .017, 'rubber', WHITE, 12)
    R.box((0, .50, .08), (.44, .05, .42), 'cloth', BLUE, .02, seg=3); R.box((0, .76, -.12), (.44, .42, .04), 'cloth', BLUE, .018, seg=3)
A['posts'].append([5.6, .60, .38])
with at(7.35, 0, .03): cabinet(1.9, 2.05, .50, 4, [1], CREAM, MINT, base=.08); [bx(-.71 + i * .475, 1.75, .513, .12, .06, .004, 'plastic', PAPER, .001) for i in range(4)]; [bx(-.6 + i * .55, 2.16, .24, .42, .20, .34, 'cloth', ((.62, .50, .34), (.80, .82, .80), (.62, .50, .34))[i], .005) for i in range(3)]
R.block(6.4, 8.32, 0, .56)
with at(-5.0, 1.55, .026): jbox(.34, .46, (.60, .66, .64)); R.pipe([(0, .23, .05), (0, 1.2, .05)], .014, 'steel', n=10)
with at(-4.0, .22, .02): extinguisher()
rail_pipe((X0 + .03, 2.52, .14), (X1 - .03, 2.52, .14), .032, 'paint', (.12, .40, .20), (0, 0, -.12), 2.2); rail_pipe((X0 + .03, 2.62, .11), (X1 - .03, 2.62, .11), .020, 'steel', CHROME, (0, 0, -.09), 2.2); R.sign('pipe1', (-3.0, 2.52, .173), (0, 0, 1), w=.22); R.sign('note2', (-.95, 1.45, .026), (0, 0, 1), turn=3); R.sign('note3', (4.1, 1.45, 4.3), (0, 0, 1)) if False else None
R.sign('spot2', (-2.0, 0, 7.6), (0, 1, 0), (0, 0, -1), 1.0, .003, 40); R.sign('spot1', (3.6, 0, 2.3), (0, 1, 0), (0, 0, -1), 1.1, .003, 100); crumple((3.1, .028, .75), .04, 3)
turned((X0 + .4, H - .001, .4), [(0, -.13), (.03, -.125), (.05, -.10), (.05, -.05), (.07, -.05), (.07, 0)], 'red', n=18); A['beacons'].append([X0 + .4, H - .15, .4]); A['wish'] += ['의무실', '환자 상태판 1-5', '약품 반출 시 서명', '금속 물질 반입 금지']
A['views'] = [[(-.4, 1.62, .5), (.4, 1.05, 8)], [(-2.2, 1.62, 6.6), (-7.2, 1.0, 3.6)], [(3.9, 1.62, 7.0), (9, 1.0, 4.2)], [(1.7, 1.62, 8.0), (-1.4, .8, 11.2)], [(2.0, 1.62, 6.6), (.9, .9, 4.4)], [(-3.0, 1.62, 6.8), (6.5, 1.0, 0)]]
bake(R, 'medbay', sys.argv[sys.argv.index('--') + 1], eyes_in(X0 + .4, X1 - .4, .4, Z1 - .4, 130))
