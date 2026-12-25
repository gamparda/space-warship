"""The wash-down room of deck 3: in from the dirty side, under seven arches of spray, out on the clean side.   blender -b --factory-startup --python room_decon.py -- OUTDIR"""
SEED = 51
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
    for q in (-1, 1): bx(q * (w / 2 + .035), h / 2, -.08, .07, h, .30, 'steel', r=.006); bx(q * (w / 2 + .095), h / 2 + .035, .022, .05, h + .07, .046, 'paint', band, .003)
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
# ------------------------------------------------------------------ shell: wet tile, hazard yellow; one walks from the dirty side (west) under the sprays to the clean side (east)
X0, X1, Z1, H = -11.7, 11.7, 11.4, 3.0; HAZ, TILE, GRN, ORG, LIME = (.78, .52, .03), (.86, .90, .86), (.12, .34, .22), (.70, .22, .03), (.62, .70, .10)
def tiled(a, b, holes=()):
    R.wall(a, b, 0, 2.25, 'walltile', TILE, holes); R.wall(a, b, 2.25, H, 'paint', (.62, .66, .62)); a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); rot = Matrix((d, V((0, 1, 0)), n)).transposed(); S = [(0, L)] if not holes else [(0, holes[0][0] - .2), (holes[0][1] + .2, L)]
    for s0, s1 in S:
        c = a + d * (s0 + s1) / 2; w = s1 - s0; R.box(c + V((0, .06, 0)) + n * .015, (w, .12, .03), 'steel', r=.004, rot=rot); R.lamp(a + d * (s0 + .05) + V((0, .135, 0)) + n * .012, a + d * (s1 - .05) + V((0, .135, 0)) + n * .012, n, .018, 'red', False)
        R.box(c + V((0, 1.22, 0)) + n * .006, (w, .16, .012), 'paint', HAZ, .002, rot=rot, seg=1); m = int(w / .32); sk = V((.05, 0, 0))
        for i in range(m):                                # black slanted bars on the yellow
            x = s0 + (i + .5) * w / m; P = [a + d * (x + e) + V((0, y, 0)) + n * .0132 for e, y in ((-.11, 1.142), (.03, 1.142), (.11, 1.298), (-.03, 1.298))]; R.add(P, [[0, 1, 2, 3]] if (P[1] - P[0]).cross(P[2] - P[0]).dot(n) > 0 else [[3, 2, 1, 0]], 'paint', (.03, .03, .032), smooth=False)
        R.box(c + V((0, 2.25, 0)) + n * .012, (w, .05, .024), 'steel', r=.003, rot=rot, seg=1)
tiled((X0, 0), (X1, 0), [(-X0 - .5, -X0 + .5, 0, 2.1)]); tiled((X1, 0), (X1, Z1)); tiled((X1, Z1), (X0, Z1)); tiled((X0, Z1), (X0, 0))
R.deck(X0, X1, 0, Z1, 0, 'floortile', tint=(.72, .80, .76)); R.deck(X0, X1, 0, Z1, H, 'panel', up=False, tint=(.80, .84, .80)); R.floor(X0, X1, 0, Z1); doorway(tint=HAZ, band=(.05, .05, .05))
for x in (-9.3, -5.4, -1.8, 1.8, 5.4, 9.3):
    for z in (2.0, 9.6): bx(x, H - .035, z, 1.6, .07, .30, 'steel', r=.01, seg=2); R.lamp((x - .72, H - .072, z), (x + .72, H - .072, z), (0, -1, 0), .22)
for x in (-9.3, 9.3): bx(x, H - .035, 5.8, 1.6, .07, .30, 'steel', r=.01, seg=2); R.lamp((x - .72, H - .072, 5.8), (x + .72, H - .072, 5.8), (0, -1, 0), .22)
for x, z in ((-7.4, 3.6), (7.4, 3.6), (0, 2.0)): vent(x, z, H, .8, .8)
def hatch(x0, x1, z0, z1, along='x'):                     # hazard band painted on the floor
    R.quad((x0, .0018, z0), (x0, .0018, z1), (x1, .0018, z1), (x1, .0018, z0), 'paint', HAZ); L, w = (x1 - x0, z1 - z0) if along == 'x' else (z1 - z0, x1 - x0); n = int(L / (w * 1.9))
    for i in range(n):
        s = (i + .2) * L / n; k = L / n * .45; q = [(s, 0), (s + w * .6, w), (s + w * .6 + k, w), (s + k, 0)]; q = [(min(a, L), b) for a, b in q]; P = [(x0 + a, .0026, z0 + b) if along == 'x' else (x0 + b, .0026, z0 + a) for a, b in q]; R.add([V(p) for p in P], [[0, 1, 2, 3] if along == 'x' else [3, 2, 1, 0]], 'paint', (.03, .03, .032), smooth=False)

# ------------------------------------------------------------------ the spray lane: seven arches over a grating, low walls beside it
LX0, LX1, LZ, LW = -5.6, 5.6, 6.0, 1.15
bx(0, -.045, LZ, LX1 - LX0, .06, LW * 2 - .1, 'rubber', BLACK, 0)
for z in (LZ - LW + .04, LZ + LW - .04): bx(0, .010, z, LX1 - LX0 + .1, .022, .05, 'steel')
for x in (LX0, LX1): bx(x, .010, LZ, .05, .022, LW * 2 - .03, 'steel')
for i in range(150): x = LX0 + (i + .5) * (LX1 - LX0) / 150; R.box((x, .009, LZ), (.012, .020, LW * 2 - .14), 'steel', r=0)
for z in [LZ - LW + .04 + (i + 1) * (LW * 2 - .08) / 9 for i in range(8)]: R.box((0, .0135, z), (LX1 - LX0, .012, .010), 'steel', r=0)
bx(0, .002, LZ, LX1 - LX0, .003, LW * 2 - .1, 'water', (.5, .6, .6), 0)
for z in (LZ - LW - .13, LZ + LW + .13):
    s = 1 if z > LZ else -1; bx(0, .45, z, LX1 - LX0, .90, .10, 'paint', TILE, .008); bx(0, .92, z, LX1 - LX0 + .02, .05, .15, 'steel', r=.01, seg=2); bx(0, .06, z, LX1 - LX0 + .01, .12, .13, 'steel'); bx(0, .62, z - s * .053, LX1 - LX0 - .1, .10, .006, 'paint', HAZ, .001); bx(0, .62, z + s * .053, LX1 - LX0 - .1, .10, .006, 'paint', HAZ, .001); R.block(LX0, LX1, z - .08, z + .08)
    R.cyl((LX0 + .1, 1.05, z), (LX1 - .1, 1.05, z), .019, 'steel', CHROME, 16); [R.cyl((LX0 + .15 + i * 1.09, .93, z), (LX0 + .15 + i * 1.09, 1.05, z), .012, 'steel', n=10) for i in range(11)]
AR = [LX0 + .55 + i * (LX1 - LX0 - 1.1) / 6 for i in range(7)]
for k, x in enumerate(AR):
    w = LW + .02; P = [(x, .03, LZ - w), (x, 2.42, LZ - w), (x, 2.42, LZ + w), (x, .03, LZ + w)]; R.pipe(P, .042, 'steel', CHROME, n=16, bend=.42, k=8); R.pipe([(x + .10, .03, LZ - w), (x + .10, 2.42, LZ - w), (x + .10, 2.42, LZ + w), (x + .10, .03, LZ + w)], .016, 'paint', (HAZ, GRN)[k % 2], n=10, bend=.42, k=6)
    for s in (-1, 1):
        turned((x, .02, LZ + s * w), [(.085, 0), (.085, .014), (.055, .018), (.055, .05)], 'steel', n=20)
        for y in (.45, .85, 1.25, 1.65):                  # nozzles aimed at whoever walks here
            p = V((x, y, LZ + s * w)); d = V((0, 0, -s)); R.lathe(p + d * .036, d, [(.020, 0), (.020, .02), (.012, .026), (.012, .045), (.022, .062), (.022, .072), (.012, .070), (0, .066)], 'steel', (1.2, .95, .45), 14); R.lathe(p, (0, 1, 0), [(.0425, -.035), (.050, -.030), (.050, .030), (.0425, .035)], 'steel', n=16); R.box(p + V((.05, 0, 0)), (.10, .018, .02), 'steel', r=.003) if y in (.45, 1.65) else None
    for z in (-.55, 0, .55): p = V((x, 2.42, LZ + z)); d = V((0, -1, 0)); R.lathe(p + d * .036, d, [(.020, 0), (.020, .02), (.012, .026), (.012, .05), (.045, .085), (.045, .095), (.030, .093), (0, .090)], 'steel', CHROME, 16)
    R.cyl((x, 2.44, LZ), (x, H, LZ), .012, 'steel', n=10); R.pipe([(x, 2.44, LZ - .75), (x, 2.72, LZ - .75), (x, 2.72, LZ - 1.55)], .024, 'steel', CHROME, n=12, bend=.08); turned((x, 2.58, LZ - .80), [(.030, 0), (.034, -.03), (.02, -.05)][::-1], 'steel', n=14, ax=(0, 0, 1))
    if k % 2 == 0: bx(x + .8 if k < 6 else x - .8, 2.60, LZ, .9, .06, .24, 'steel', r=.01, seg=2); xx = x + .8 if k < 6 else x - .8; R.lamp((xx - .40, 2.567, LZ), (xx + .40, 2.567, LZ), (0, -1, 0), .16); [R.cyl((xx + q * .3, 2.63, LZ), (xx + q * .3, H, LZ), .006, 'steel', n=6) for q in (-1, 1)]
rail_pipe((X0, 2.72, LZ - 1.58), (X1, 2.72, LZ - 1.58), .046, 'paint', GRN, (0, .28, 0), 1.8); rail_pipe((X0, 2.84, LZ - 1.75), (X1, 2.84, LZ - 1.75), .030, 'paint', HAZ, (0, .16, 0), 1.8); R.sign('pipe1', (-1.6, 2.72, LZ - 1.628), (0, 0, -1), w=.26); R.sign('pipe2', (3.0, 2.72, LZ - 1.628), (0, 0, -1), w=.26)
q_ = random.Random(3)
def thread(p, d, l, r0):                                  # one jet of water, seen as a thin bright thread that breaks up
    n = 7; P = [p + d * l * (i / n) - V((0, 1, 0)) * (l * i / n) ** 2 * .22 * (1 - abs(d.y)) for i in range(n + 1)]; R.pipe(P, r0, 'water', (1.3, 1.4, 1.4), n=5, bend=.001, k=1); c = P[-1]
    for i in range(3): e = V((q_.gauss(0, .025), -q_.uniform(.02, .16), q_.gauss(0, .025))); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=q_.uniform(.003, .006)); [setattr(v, 'co', v.co + c + e) for v in b.verts]; R.bm(b, 'water', (1.3, 1.4, 1.4))
for k in (2, 3):                                          # two arches were left running
    x = AR[k]; R.piece = 'Water%d' % k; A['pieces'][R.piece] = [x, 0, LZ]; A['moves'].append('Water%d: jets of one arch, shown only while it sprays' % k)
    for z in (-.55, 0, .55):
        for i in range(9): a = i * 2 * pi / 9; thread(V((x + math.cos(a) * .030, 2.29, LZ + z + math.sin(a) * .030)), V((math.cos(a) * .10, -1, math.sin(a) * .10)).normalized(), q_.uniform(1.5, 2.2), .0016)
    for s in (-1, 1):
        for y in (.85, 1.25, 1.65):
            for i in range(5): thread(V((x, y, LZ + s * (LW - .10))), V(((i - 2) * .16, q_.uniform(.02, .12), -s)).normalized(), q_.uniform(.5, .85), .0014)
    R.piece = ''
for i in range(26):                                       # puddles and drops on the tiles by the way out
    x, z, r = U(LX0 - 1.2, LX1 + 1.8), LZ + RN.choice((-1, 1)) * U(1.4, 2.3), U(.02, .16); ph = U(0, 6); P = [V((x + math.cos(t) * r * (1 + .25 * math.sin(3 * t + ph)) * 1.4, .0022, z + math.sin(t) * r * (1 + .2 * math.sin(2 * t + ph)))) for t in (-j * 2 * pi / 18 for j in range(18))]; R.add(P, [list(range(18))], 'water', (.13, .15, .15), smooth=False)
hatch(LX0 - .75, LX0 - .45, LZ - 1.2, LZ + 1.2, 'z'); hatch(LX1 + .45, LX1 + .75, LZ - 1.2, LZ + 1.2, 'z')
# gates at both ends: a frame that measures, with its light
for x, c, t in ((LX0 - .25, 'red', HAZ), (LX1 + .25, 'glow', GRN)):
    for s in (-1, 1): bx(x, 1.18, LZ + s * 1.12, .24, 2.36, .20, 'paint', t, .02, 3); bx(x + (-.122 if x < 0 else .122), 1.2, LZ + s * 1.12, .006, 1.7, .10, 'plastic', DARK, .002); [bx(x, .5 + i * .28, LZ + s * 1.016, .12, .20, .012, 'steel', (.6, .62, .64), .004) for i in range(6)]; R.block(x - .14, x + .14, LZ + s * 1.12 - .12, LZ + s * 1.12 + .12)
    bx(x, 2.46, LZ, .24, .22, 2.44, 'paint', t, .02, 3); q = -1 if x < 0 else 1; bx(x + q * .123, 2.46, LZ, .006, .10, 1.2, c, r=.001); R.sign('alarm', (x + q * .124, 2.46, LZ + .88), (q, 0, 0), w=.34)
    p = V((x + q * .16, 1.42, LZ - 1.12)); bx(p.x, p.y, p.z, .08, .30, .22, 'plastic', DARK, .012, 2); bx(p.x + q * .042, p.y + .05, p.z, .004, .12, .16, 'glow', r=.001); [turned((p.x + q * .040, p.y - .08, p.z + (i - 1) * .06), [(.018, 0), (.018, .012), (.012, .016), (0, .016)], 'plastic', (RED, HAZ, GRN)[i], 14, (q, 0, 0)) for i in range(3)]

# ------------------------------------------------------------------ west, the dirty side: suits hung to drip, bins, drums
def suit(t, k):
    P = lambda y, w, d, c=0., e=.75: [(math.copysign(abs(math.sin(a)) ** e, math.sin(a)) * w, y + .006 * math.sin(a * 5 + y * 30 + k), c + math.copysign(abs(math.cos(a)) ** e, math.cos(a)) * d * (1 + .06 * math.sin(a * 4 + y * 16 + k))) for a in (i * pi / 14 for i in range(28))]
    R.loft([P(y, w, d) for y, w, d in ((-.92, .20, .12), (-.86, .235, .15), (-.70, .225, .14), (-.52, .235, .14), (-.34, .25, .145), (-.22, .235, .13), (-.15, .16, .10))], 'plastic', t); R.loft([P(y, w, d, .01, 1.) for y, w, d in ((-.18, .10, .09), (-.12, .13, .125), (.0, .145, .145), (.10, .13, .13), (.16, .07, .07), (.175, .02, .02))], 'plastic', t)
    R.box((0, .01, .135), (.20, .13, .035), 'plastic', DARK, .016, seg=3); R.box((0, .01, .150), (.17, .10, .018), 'mirror', (.5, .6, .6), .008); [R.lathe((q * .06, -.10, .12), (q * .3, -.2, 1), [(.03, 0), (.036, .01), (.036, .04), (.025, .045), (0, .045)], 'plastic', DARK, 16) for q in (-1, 1)]
    for q in (-1, 1):
        R.lathe((q * .21, -.24, 0), (q * .16, -1, .06), [(.07, -.04), (.078, .02), (.070, .18), (.074, .24), (.062, .40), (.060, .52)], 'plastic', t, 16); g = V((q * .30, -.80, .03)); R.box(g, (.07, .16, .055), 'rubber', (1.2, 1.3, 1.2), .022, seg=3); R.lathe((q * .115, -.86, 0), (q * .02, -1, 0), [(.10, 0), (.108, .10), (.095, .34), (.10, .40), (.085, .66)], 'plastic', t, 18); R.lathe((q * .128, -1.50, 0), (0, -1, 0), [(.092, -.10), (.096, 0), (.080, .10), (.075, .16)], 'rubber', (1.6, 1.4, .5), 18); R.box((q * .128, -1.68, .05), (.10, .09, .27), 'rubber', (1.6, 1.4, .5), .035, seg=3)
    bx(0, -.52, .152, .035, .66, .010, 'plastic', DARK, .002); bx(0, -.86, 0, .49, .05, .31, 'cloth', DARK, .02, 2); bx(-.13, -.38, .150, .10, .07, .006, 'plastic', PAPER, .001); R.pipe([(0, .17, 0), (0, .26, 0), (0, .30, -.04)], .006, 'steel', n=7, bend=.02)
with at(X0 + .03, 0, 6.2, 90):
    R.cyl((-3.4, 2.20, .52), (3.4, 2.20, .52), .020, 'steel', CHROME, 16); [R.pipe([(x, 2.20, .52), (x, 2.20, 0)], .014, 'steel', n=10) for x in (-3.3, -1.1, 1.1, 3.3)]; [turned((x, 2.20, .0), [(.05, 0), (.05, .012), (.02, .016)], 'steel', n=16, ax=(0, 0, 1)) for x in (-3.3, -1.1, 1.1, 3.3)]
    for i in range(9):
        x = -3.0 + i * .75
        if i in (3, 6): R.pipe([(x - .2, 2.02, .52), (x, 2.12, .52), (x + .2, 2.02, .52), (x - .2, 2.02, .52)], .006, 'steel', n=6, bend=.02); R.pipe([(x, 2.12, .52), (x, 2.22, .52)], .004, 'steel', n=6); continue
        with at(x, 1.92, .52, U(-12, 12)): suit((HAZ, ORG, (.80, .82, .78), HAZ, LIME)[i % 5], i)
    grate(-3.3, 3.3, .36, .66)
R.block(X0, X0 + .85, 2.75, 9.65)
def drum(x, z, t, y=0., yaw=0., lid=True):
    with at(x, y, z, yaw): turned((0, 0, 0), [(.27, 0), (.285, .01), (.285, .28), (.297, .29), (.297, .31), (.285, .32), (.285, .56), (.297, .57), (.297, .59), (.285, .60), (.285, .85), (.297, .86), (.297, .88), (.28, .88), (.275, .865), (0, .865)], 'paint', t, 32); turned((.17, .865, 0), [(.035, 0), (.035, .016), (.025, .02), (0, .02)], 'steel', n=14); turned((-.18, .865, .05), [(.02, 0), (.02, .014), (0, .015)], 'steel', n=12); bx(0, .44, .283, .26, .22, .012, 'plastic', PAPER, .002); bx(0, .44, .290, .20, .16, .002, 'plastic', HAZ, 0); [R.box((math.sin(a) * .048, .44 + math.cos(a) * .048, .2915), (.036, .05, .001), 'plastic', (.03, .03, .03), 0, rot=Matrix.Rotation(-a, 3, 'Z')) for a in (pi / 3, pi, -pi / 3)]; turned((0, .44, .291), [(.012, 0), (.012, .001), (0, .001)], 'plastic', (.03, .03, .03), 10, (0, 0, 1))
def pallet(x, z, w, d): [bx(x, .115, z - d / 2 + (i + .5) * d / 6, w, .02, d / 6 - .03, 'plastic', DARK, .004) for i in range(6)]; [bx(x + q * (w / 2 - .06), .055, z, .09, .10, d, 'plastic', DARK, .006) for q in (-1, 0, 1)]
pallet(-10.0, 10.5, 2.0, 1.3)
for i, (x, z) in enumerate(((-10.62, 10.18), (-10.0, 10.2), (-9.38, 10.16), (-10.6, 10.82), (-9.98, 10.8), (-9.4, 10.8))): drum(x, z, (HAZ, HAZ, (.20, .24, .22), HAZ, ORG, HAZ)[i], .125, 180 + U(-25, 25))
drum(-8.55, 10.75, HAZ, 0, 160); R.block(-11.0, -9.0, 9.8, Z1); A['posts'].append([-8.55, 10.75, .32])
with at(-7.6, 0, .03):                                    # where one strips: bins for each kind, a bench, a curtain rail
    for i, t in enumerate((HAZ, ORG, (.80, .82, .78), GRN)): bx(i * .62, .42, .34, .54, .82, .56, 'plastic', t, .035, 3); bx(i * .62, .86, .34, .57, .07, .59, 'plastic', DARK, .02, 3); bx(i * .62, .89, .44, .30, .012, .12, 'rubber', BLACK, .003); bx(i * .62, .10, .635, .20, .02, .06, 'steel'); bx(i * .62, .55, .623, .26, .20, .005, 'plastic', PAPER, .001); bx(i * .62, .55, .627, .16, .10, .002, 'plastic', DARK, 0)
    crumple((1.24, .90, .46), .08, 4, HAZ, 'plastic'); R.sign('drip1', (.95, 1.72, 0), (0, 0, 1), w=.40); R.sign('slip', (-.1, 1.72, 0), (0, 0, 1), w=.30)
R.block(-7.95, -5.4, 0, .68)
with at(-3.4, 0, .28): bx(0, .44, 0, 2.0, .05, .38, 'plastic', TILE, .02, 3); [(bx(q * .8, .21, 0, .05, .42, .32, 'steel'), bx(q * .8, .01, 0, .10, .02, .36, 'steel')) for q in (-1, 1)]; folded((.6, .466, 0), 8, HAZ, .34, .28, 4, .02); [R.loft([[(-.55 + q * .07 + math.sin(t) * a, y, .02 + c + math.cos(t) * b) for t in (k * pi / 9 for k in range(18))] for y, a, b, c in ((0, .05, .14, 0), (.03, .052, .142, 0), (.07, .047, .115, -.02), (.12, .045, .075, -.055), (.34, .055, .072, -.06), (.36, .058, .075, -.06))], 'rubber', (1.7, 1.5, .5)) for q in (-1, 1)]
R.block(-4.42, -2.38, .05, .50)
with at(-10.2, 0, .03): cabinet(2.2, 2.0, .50, 4, [1], HAZ, (.80, .82, .78), base=.10); [bx(-.825 + i * .55, 1.7, .513, .14, .07, .004, 'plastic', PAPER, .001) for i in range(4)]; [[bx(-.825 + i * .55, .5 + j * .03, .512, .30, .010, .004, 'rubber', BLACK) for j in range(5)] for i in range(4)]; bx(-.4, 2.12, .25, .5, .22, .36, 'plastic', DARK, .02, 2); bx(.5, 2.10, .25, .4, .18, .30, 'cloth', (.62, .50, .34), .004)
R.block(X0, -9.05, 0, .56)

# ------------------------------------------------------------------ north: tanks with the washing liquid and their pump, single showers beside them
def flange(p, ax, r):
    p, ax = V(p), V(ax).normalized(); R.lathe(p - ax * .012, ax, [(r, 0), (r * 1.75, .001), (r * 1.75, .023), (r, .024)], 'steel', n=20); u = ax.orthogonal().normalized(); v = ax.cross(u); [R.cyl(p + (u * math.cos(a) + v * math.sin(a)) * r * 1.42 - ax * .022, p + (u * math.cos(a) + v * math.sin(a)) * r * 1.42 + ax * .022, r * .16 + .002, 'steel', CHROME, 6) for a in [i * pi / 3 for i in range(6)]]
def wheel(p, ax, r, t):
    p, ax = V(p), V(ax).normalized(); R.cyl(p, p + ax * .09, .010, 'steel', n=10); c = p + ax * .08; ring(c, ax, r, .009, 'paint', t, 28, 8); u = ax.orthogonal().normalized(); v = ax.cross(u); [R.cyl(c, c + (u * math.cos(a) + v * math.sin(a)) * r, .006, 'paint', t, 8) for a in [i * 2 * pi / 5 for i in range(5)]]; R.cyl(c - ax * .012, c + ax * .014, .02, 'steel', n=12)
for i, (x, t) in enumerate(((3.6, GRN), (5.1, (.80, .84, .80)), (6.6, HAZ))):
    z = Z1 - .78; [R.cyl((x + math.cos(a) * .46, 0, z + math.sin(a) * .46), (x + math.cos(a) * .46, .45, z + math.sin(a) * .46), .032, 'steel', n=12) for a in [pi / 4 + j * pi / 2 for j in range(4)]]; turned((x, .30, z), [(.06, 0), (.30, .05), (.52, .16), (.60, .30), (.60, 1.60), (.54, 1.76), (.34, 1.88), (.10, 1.93)], 'plastic' if i != 1 else 'steel', t, 44); [ring((x, y, z), (0, 1, 0), .605, .012, 'steel', n=44, k=6) for y in (.72, 1.30, 1.84)]
    turned((x, 2.22, z), [(.16, 0), (.16, .03), (.13, .05), (.05, .06)], 'steel', n=26); R.pipe([(x, 2.26, z), (x, 2.60, z), (x, 2.60, Z1 - .08)], .030, 'steel', CHROME, n=12, bend=.10); flange((x, 2.40, z), (0, 1, 0), .030)
    R.cyl((x + .30, .75, z - .555), (x + .30, 1.75, z - .555), .012, 'plastic', (.85, .95, .95), 10); R.cyl((x + .30, .76, z - .555), (x + .30, 1.15 + i * .2, z - .555), .0125, 'plastic', (.10, .50, .40), 10); [bx(x + .30, y, z - .54, .05, .03, .05, 'steel') for y in (.75, 1.75)]; [bx(x + .345, .80 + j * .09, z - .555, .02 if j % 2 else .035, .004, .003, 'plastic', DARK) for j in range(11)]
    R.pipe([(x, .33, z), (x, .18, z), (x, .18, z - .86)], .035, 'steel', CHROME, n=14, bend=.08); flange((x, .18, z - .66), (0, 0, 1), .035); wheel((x, .22, z - .76), (0, 1, 0), .075, RED); bx(x - .16, 1.25, z - .595, .22, .16, .008, 'plastic', PAPER, .002); bx(x - .16, 1.25, z - .600, .16, .08, .002, 'plastic', (GRN, STEEL_, ORG)[i] if False else (GRN, DARK, ORG)[i], 0)
R.block(2.95, 7.25, Z1 - 1.72, Z1)
R.cyl((3.3, .18, Z1 - 1.64), (8.3, .18, Z1 - 1.64), .045, 'steel', CHROME, 18); [flange((x, .18, Z1 - 1.64), (1, 0, 0), .045) for x in (4.35, 5.85, 7.35)]
with at(8.55, 0, Z1 - 1.40, 0):                           # the pump
    bx(.1, .06, 0, 1.1, .12, .5, 'steel', r=.01); R.cyl((-.02, .34, 0), (.52, .34, 0), .15, 'paint', GRN, 32); [R.lathe((.0 + i * .05, .34, 0), (1, 0, 0), [(.15, 0), (.172, .003), (.172, .012), (.15, .015)], 'paint', GRN, 32) for i in range(10)]; turned((.53, .34, 0), [(.155, 0), (.155, .07), (.12, .09), (0, .09)], 'paint', DARK, 28, (1, 0, 0)); R.cyl((-.12, .34, 0), (0, .34, 0), .05, 'steel', n=16); turned((-.36, .34, 0), [(.12, 0), (.18, .03), (.18, .17), (.12, .22), (.06, .24)], 'paint', (.20, .34, .44), 32, (1, 0, 0)); R.pipe([(-.27, .45, 0), (-.27, 2.72, 0), (-.27, 2.72, -4.0 + .02)], .046, 'paint', GRN, n=16, bend=.14); flange((-.27, .72, 0), (0, 1, 0), .046); wheel((-.27, 1.18, -.04), (0, 0, -1), .10, RED); turned((-.27, 1.18, 0), [(.05, -.09), (.07, -.05), (.07, .05), (.05, .09)], 'steel', n=20); flange((-.27, 1.28, 0), (0, 1, 0), .046); flange((-.27, 1.08, 0), (0, 1, 0), .046)
    R.cyl((-.27, 1.55, -.04), (-.27, 1.55, -.10), .012, 'steel', n=10); turned((-.27, 1.55, -.10), [(.055, 0), (.055, -.03), (.048, -.032), (.046, -.026), (0, -.026)], 'steel', CHROME, 26, (0, 0, 1)); turned((-.27, 1.55, -.10), [(.045, -.0265), (.045, -.027), (0, -.027)], 'plastic', PAPER, 22, (0, 0, 1)); R.box((-.255, 1.565, -.129), (.045, .004, .002), 'plastic', RED, 0, rot=Matrix.Rotation(.8, 3, 'Z')); bx(.22, .56, 0, .18, .12, .14, 'paint', DARK, .01, 2); R.pipe([(.22, .56, .07), (.22, .52, .4), (.22, .9, 1.3), (.22, 1.3, 1.36)], .013, 'rubber', WHITE, n=8, bend=.15)
R.block(8.0, 9.35, Z1 - 1.75, Z1 - 1.05)
with at(9.0, 1.55, Z1 - .02, 180): jbox(.7, .9, (.55, .60, .56), .16); bx(-.12, .16, .175, .26, .16, .006, 'glow', r=.002); [turned((.16, .22 - i * .10, .168), [(.022, 0), (.022, .016), (.016, .02), (0, .02)], 'plastic', (GRN, RED, HAZ, GREY)[i], 14, (0, 0, 1)) for i in range(4)]; bx(-.12, -.10, .175, .10, .18, .014, 'plastic', HAZ, .004); R.cyl((-.12, -.06, .18), (-.12, -.14, .215), .014, 'plastic', RED, 12)
for i in range(4):                                        # showers for one person: partitions, curtains, soap
    x = -6.6 + i * 1.5; z = Z1 - .02
    for xx in ((x - .75, x + .75) if i == 3 else (x - .75,)): bx(xx, 1.10, z - .65, .05, 2.05, 1.30, 'plastic', TILE, .010, 2); bx(xx, 1.08, z - 1.31, .06, 2.16, .05, 'steel', r=.008, seg=2); R.block(xx - .03, xx + .03, z - 1.34, z)
    R.cyl((x - .72, 2.12, z - 1.31), (x + .72, 2.12, z - 1.31), .013, 'steel', CHROME, 12); g = (.45, 1.2, .5, .8)[i]; curtain((x + .70, z - 1.31), (x + .70 - g, z - 1.31), .18, 2.09, ((1.1, 1.0, .45), (1.05, 1.15, 1.1))[i % 2], (1.5, .8, 1.5, 1.1)[i], 20 + i)
    with at(x, 0, z, 180): R.pipe([(0, .95, .03), (0, 2.10, .03), (0, 2.18, .16), (0, 2.12, .30)], .012, 'steel', CHROME, n=10, bend=.06); R.lathe((0, 2.12, .30), (0, -1, .25), [(.018, 0), (.10, .03), (.105, .042), (.095, .046), (0, .044)], 'steel', CHROME, 26); turned((0, 1.05, .0), [(.085, 0), (.085, .008), (.03, .014), (.03, .06), (.022, .066), (0, .066)], 'steel', CHROME, 26, (0, 0, 1)); R.pipe([(0, 1.05, .055), (.03, .97, .075)], .008, 'steel', CHROME, n=8); bx(.30, 1.25, .06, .26, .012, .10, 'steel'); bottle((.24, 1.257, .06), .17, .03, (GRN, HAZ, ORG, (.8, .84, .8))[i]); bx(.35, 1.27, .06, .07, .025, .05, 'plastic', (.85, .80, .55), .010, 3); R.pipe([(-.38, 1.0, .02), (-.38, 1.0, .07), (-.38, 1.42, .07), (-.38, 1.42, .02)], .013, 'steel', CHROME, n=10, bend=.03)
    drain(x, z - .62); bx(x, .02, z - 1.31, 1.44, .04, .07, 'steel', r=.010, seg=2)
R.sign('wash', (-.55, 1.62, Z1 - .001), (0, 0, -1), w=.32); bin_((.1, 0, Z1 - .35), .62, .22, HAZ, DARK); A['posts'].append([.1, Z1 - .35, .25]); R.sign('drip2', (1.0, 1.7, Z1 - .001), (0, 0, -1), w=.42)
with at(2.0, 0, Z1 - .02, 180): R.lathe((0, 1.5, .10), (0, 0, 1), [(.10, -.07), (.24, -.06), (.24, -.04), (.10, -.03), (.10, .05), (.24, .06), (.24, .08), (.10, .09)], 'paint', RED, 34); [ring((0, 1.5, .065 + (j % 3) * .032), (0, 0, 1), .125 + (j // 3) * .032, .015, 'rubber', (1.5, 1.6, 1.4), 34, 7) for j in range(9)]; R.pipe([(.20, 1.45, .10), (.24, 1.1, .12), (.22, .7, .12), (.12, .55, .12), (.02, .7, .12), (.0, 1.0, .12)], .014, 'rubber', (1.5, 1.6, 1.4), n=9, bend=.10); turned((0, 1.0, .12), [(.016, 0), (.018, .08), (.012, .10), (.012, .20), (.018, .24), (0, .24)], 'steel', (1.2, .95, .45), 14)

# ------------------------------------------------------------------ east, the clean side: check bench, warm air, fresh clothes
with at(X1 - .03, 0, 5.8, -90):
    cabinet(3.2, .92, .60, 5, [1, 2], (.78, .82, .78), TILE, top=('steel', WHITE)); R.screen((-.85, 1.45, .10), (0, 0, 1), .72, .46, 'tac'); R.screen((0, 1.45, .10), (0, 0, 1), .72, .46, 'sys'); clipboard((.55, .952, .35), 8); mug((1.42, .952, .30), HAZ, 30); [bottle((1.05 + i * .09, .952, .16), .15 + i * .02, .032, (GRN, (.8, .84, .8), ORG)[i]) for i in range(3)]
    for i in range(3):                                    # hand held counters on their chargers
        with at(-1.25 + i * .30, .952, .30, U(-8, 8)): bx(0, .02, 0, .16, .04, .24, 'plastic', DARK, .01, 2); bx(0, .085, -.01, .11, .09, .20, 'plastic', HAZ, .014, 3); bx(0, .131, .03, .07, .004, .05, 'glow', r=.001); R.pipe([(0, .13, -.09), (0, .175, -.08), (0, .175, .02), (0, .13, .0)], .010, 'plastic', DARK, n=8, bend=.02); R.cyl((.075, .07, -.08), (.075, .07, .09), .017, 'steel', CHROME, 14); R.pipe([(.075, .07, -.08), (.075, .08, -.12), (.02, .10, -.11)], .004, 'rubber', WHITE, n=6, bend=.02)
    R.sign('note2', (.62, 1.55, .0), (0, 0, 1), turn=3); R.sign('note1', (.80, 1.48, .0), (0, 0, 1), turn=-5)
R.block(X1 - .66, X1, 4.15, 7.45); stool(X1 - 1.15, 5.9, GRN, .55, True, 90); A['posts'].append([X1 - 1.15, 5.9, .24])
with at(X1 - .03, 0, 9.55, -90):
    [bx(-1.5 + i * .75, 1.05, .24, .02, 2.1, .46, 'steel', r=.002) for i in range(5)]; [bx(0, y, .24, 3.0, .02, .46, 'steel', r=.002) for y in (.12, .60, 1.08, 1.56, 2.1)]
    for j, y in enumerate((.132, .612, 1.092, 1.572)):
        for i in range(4):
            x = -1.125 + i * .75
            if (i * 3 + j * 5) % 7 < 5: [folded((x + q * .17, y, .25), U(-4, 4), ((.80, .84, .82), (.20, .34, .44), GRN)[(i + j) % 3], .30, .32, RN.randint(4, 11), .024) for q in (-1, 1)]
            else: bx(x, y + .13, .25, .56, .26, .36, 'plastic', (.62, .66, .62), .02, 2); bx(x, y + .14, .435, .16, .06, .006, 'plastic', PAPER, .001)
R.block(X1 - .52, X1, 8.0, 11.1)
for i in range(3):                                        # warm air posts
    x = 7.6 + i * 1.0
    with at(x, 0, .03): bx(0, 1.15, .13, .46, 1.9, .24, 'plastic', TILE, .03, 3); bx(0, .10, .11, .40, .2, .18, 'steel'); [bx(0, .45 + j * .10, .252, .32, .035, .008, 'rubber', BLACK, .002) for j in range(13)]; [R.box((0, .455 + j * .10, .258), (.32, .004, .02), 'steel', r=0, rot=Matrix.Rotation(.5, 3, 'X')) for j in range(13)]; bx(0, 1.93, .254, .20, .06, .005, ('glow', 'red', 'glow')[i], r=.001); R.pipe([(0, 2.08, .13), (0, 2.55, .13)], .07, 'steel', n=20)
rail_pipe((7.55, 2.62, .16), (X1, 2.62, .16), .10, 'steel', WHITE, (0, .37, 0), 1.0); R.pipe([(7.56, 2.62, .16), (7.2, 2.62, .16), (7.2, H, .16)], .10, 'steel', WHITE, n=20, bend=.20, caps=False); R.block(7.3, 9.9, 0, .32); R.sign('drip2', (6.6, 1.72, .001), (0, 0, 1), w=.38)
with at(4.6, 0, .03):                                     # basins and the eye wash
    for q in (-1, 1): turned((q * .42, .80, .30), [(.05, 0), (.20, .05), (.235, .13), (.24, .15), (.225, .15), (.18, .06), (0, .04)], 'steel', CHROME, 36); R.cyl((q * .42, 0, .30), (q * .42, .82, .30), .032, 'steel', n=16); turned((q * .42, 0, .30), [(.09, 0), (.09, .012), (.04, .02)], 'steel', n=20); [R.pipe([(q * .42 + e * .20, .90, .30), (q * .42 + e * .12, 1.02, .30), (q * .42 + e * .06, 1.0, .30)], .010, 'steel', CHROME, n=8, bend=.03) for e in (-1, 1)]; [turned((q * .42 + e * .055, .99, .30), [(.022, 0), (.028, .02), (.020, .035), (0, .036)], 'plastic', HAZ, 14) for e in (-1, 1)]; bx(q * .42 + .30, .90, .30, .14, .10, .012, 'paint', HAZ, .004)
    R.sign('wash', (0, 1.72, 0), (0, 0, 1), w=.36); R.pipe([(-.42, .5, .27), (-.42, .5, .04), (.42, .5, .04), (.42, .5, .27)], .016, 'steel', CHROME, n=10, bend=.05)
R.block(3.9, 5.35, 0, .58)
with at(1.75, .22, .02): extinguisher()
with at(2.6, 1.5, .01): jbox(.34, .46, (.55, .60, .56)); R.pipe([(0, .23, .05), (0, 1.48, .05)], .014, 'steel', n=10)
with at(-1.35, 1.5, .01): bx(0, 0, .04, .42, .60, .08, 'plastic', HAZ, .02, 2); turned((0, .10, .081), [(.13, 0), (.135, .012), (.12, .018), (.118, .008), (0, .008)], 'steel', CHROME, 34, (0, 0, 1)); turned((0, .10, .0895), [(.117, 0), (.117, .001), (0, .001)], 'plastic', PAPER, 30, (0, 0, 1)); [R.box((math.sin(a) * .10, .10 + math.cos(a) * .10, .0915), (.004, .018, .001), 'plastic', DARK if a < .9 else RED, 0, rot=Matrix.Rotation(-a, 3, 'Z')) for a in [-2.0 + i * .33 for i in range(13)]]; R.box((-.035, .135, .093), (.006, .10, .002), 'plastic', RED, 0, rot=Matrix.Rotation(.8, 3, 'Z')); bx(0, -.16, .083, .26, .08, .006, 'glow', r=.001)      # the dose dial
for x0, x1 in ((X0 + .9, X0 + 2.0),): hatch(x0, x0 + .14, 2.7, 9.7, 'z')
grate(6.7, 8.2, 5.85, 6.10); grate(-8.2, -6.9, 5.85, 6.10); [drain(x, 2.9) for x in (-6.0, 0, 6.0)]
with at(-2.0, 0, 3.35, 25): bx(0, .02, 0, .30, .03, .26, 'plastic', HAZ, .01); [R.box((0, .32, q * .085), (.29, .62, .012), 'plastic', HAZ, .006, rot=Matrix.Rotation(-q * .20, 3, 'X')) for q in (-1, 1)]; [bx(0, .34, 0, .001, .001, .001, 'plastic', DARK, 0)]
R.sign('slip', (-2.0 + math.sin(math.radians(25)) * .096, .34, 3.35 + math.cos(math.radians(25)) * .096), (math.sin(math.radians(25)), .20, math.cos(math.radians(25))), w=.22, lift=.006)
A['posts'].append([-2.0, 3.35, .2])
with at(1.2, 0, 3.1, -20):                                # mop bucket
    bx(0, .22, 0, .34, .28, .44, 'plastic', HAZ, .03, 3); [caster(x, z, .09, 20) for x in (-.13, .13) for z in (-.17, .17)]; bx(0, .362, .02, .28, .004, .36, 'water', (.4, .5, .45), 0); bx(0, .42, -.13, .30, .14, .14, 'plastic', DARK, .015, 2); R.pipe([(.05, .30, .05), (.10, 1.42, -.30)], .012, 'steel', CHROME, n=10); [R.pipe([(.05, .42, .05), (.05 + math.cos(a) * .06, .38, .05 + math.sin(a) * .06), (.05 + math.cos(a) * .08, .30, .05 + math.sin(a) * .08)], .008, 'cloth', (.75, .74, .68), n=5, bend=.02) for a in [i * .52 for i in range(12)]]
A['posts'].append([1.2, 3.1, .28])
for x in (-6.4, 6.4):
    for z in (LZ - 1.9, LZ + 1.9): pass
R.sign('spot1', (-7.2, 0, 7.9), (0, 1, 0), (0, 0, -1), 1.3, .003, 40); R.sign('spot2', (-6.6, 0, 3.6), (0, 1, 0), (0, 0, -1), 1.1, .003, 100); R.sign('spot2', (7.0, 0, 8.4), (0, 1, 0), (0, 0, -1), 1.0, .003, 10)
for x, z in ((X0 + .5, 1.0), (X1 - .5, 1.0)): turned((x, H - .001, z), [(0, -.13), (.03, -.125), (.05, -.10), (.05, -.05), (.07, -.05), (.07, 0)], 'red', n=18); A['beacons'].append([x, H - .15, z])
A['wish'] += ['오염 구역 →  청정 구역', '방호복을 벗기 전에 30초 세척', '방사능 측정 후 통과', '세척액 A / B / 중화제', '눈 세척']
A['views'] = [[(-.3, 1.62, .5), (-.1, 1.1, 6)], [(LX0 - 1.6, 1.62, LZ - .2), (4, 1.15, LZ)], [(-6.4, 1.62, 3.2), (-11.7, 1.1, 7.6)], [(1.6, 1.62, 8.2), (6.2, 1.1, 11.4)], [(-.9, 1.62, 8.0), (-6.0, 1.0, 11.4)], [(6.6, 1.62, 7.9), (10.5, 1.1, 2.5)]]
bake(R, 'decon', sys.argv[sys.argv.index('--') + 1], eyes_in(X0 + 1.1, X1 - .8, .7, Z1 - 1.8, 150))
