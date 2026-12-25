"""The operating theatre of deck 3: a wash room in front, four robot arms over the table behind it.   blender -b --factory-startup --python room_surgery.py -- OUTDIR"""
SEED = 41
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
# ------------------------------------------------------------------ shell: cold white and steel blue; a wash room in front, the theatre behind a window
X0, X1, Z1, H = -8.7, 8.7, 11.4, 3.0; ICE, COLD, STEELB, NAVY, GREEN = (.62, .72, .80), (.88, .91, .93), (.16, .27, .38), (.07, .12, .19), (.10, .36, .30); ro = ((.13, 1.10), (1.11, 2.20), (2.21, H)); tn = (ICE, COLD, COLD); TX, TZ = 0., 7.3
for a, b, h in (((X0, 0), (X1, 0), [(-X0 - .5, -X0 + .5, 2.1)]), ((X1, 0), (X1, Z1), ()), ((X1, Z1), (X0, Z1), ()), ((X0, Z1), (X0, 0), ())): lining(a, b, ro, tn, h, back=H, rail=(1.105, STEELB), pitch=1.45)
R.deck(X0, X1, 0, Z1, 0, 'plastic', tint=(.34, .42, .50)); R.deck(X0, X1, 0, Z1, H, 'panel', up=False); R.floor(X0, X1, 0, Z1); doorway(tint=COLD, band=STEELB)
ring((TX, .0015, TZ), (0, 1, 0), 2.35, .004, 'plastic', (.75, .82, .88), 72, 5); ring((TX, .0015, TZ), (0, 1, 0), 2.45, .004, 'plastic', STEELB, 72, 5)
for x in (-6.4, -2.6, 2.6, 6.4):
    R.lamp((x - .7, H - .006, 1.5), (x + .7, H - .006, 1.5), (0, -1, 0), .26)
    for z in (5.0, 9.6): R.lamp((x - .7, H - .006, z), (x + .7, H - .006, z), (0, -1, 0), .30)
for x, z in ((-4.4, 7.3), (4.4, 7.3), (0, 1.5)): vent(x, z, H, .8, .8)

# the partition: low wall, slim window frames, a wide gap in the middle
zp = 3.0
for a, b in ((X0 + .03, -.95), (.95, X1 - .03)):
    w = b - a; c = (a + b) / 2; bx(c, .52, zp, w, 1.04, .12, 'paint', ICE, .008); bx(c, .05, zp, w, .10, .15, 'steel'); bx(c, 1.06, zp, w, .04, .22, 'steel', r=.006, seg=2); bx(c, 2.26, zp, w, .07, .12, 'steel', r=.006); bx(c, 2.65, zp, w, .70, .10, 'paint', COLD, .006); n = 5
    for i in range(n + 1): bx(a + .03 + (w - .06) * i / n, 1.66, zp, .05, 1.16, .08, 'steel', r=.005)
    for i in range(n): x = a + .03 + (w - .06) * (i + .5) / n; [bx(x, y, zp, w / n - .06, .018, .035, 'rubber', WHITE, .002) for y in (1.09, 2.215)]
    R.lamp((a + .2, .118, zp + .077), (b - .2, .118, zp + .077), (0, 0, 1), .016, 'red', False); R.block(a, b, zp - .10, zp + .10)
for q in (-1, 1): bx(q * .95, H / 2, zp, .08, H, .18, 'steel', r=.008, seg=2); bx(q * .955, 1.3, zp + .092, .04, .9, .01, 'paint', STEELB, .002)
bx(0, 2.46, zp, 1.82, .10, .16, 'steel', r=.006); bx(0, 2.66, zp - .07, .90, .20, .06, 'plastic', DARK); bx(0, 2.66, zp - .102, .80, .10, .006, 'red', r=.001); R.lamp((-.8, 2.402, zp), (.8, 2.402, zp), (0, -1, 0), .03, 'glow', False)

# ------------------------------------------------------------------ front: wash trough with three taps, gowns, shoes
with at(-5.0, 0, .03):
    bx(0, .78, .30, 3.0, .30, .56, 'steel', r=.03, seg=3); [bx(q * 1.2, .32, .24, .10, .64, .34, 'steel') for q in (-1, 1)]; bx(0, 1.18, .03, 3.0, .54, .02, 'steel'); bx(0, .932, .31, 2.8, .004, .42, 'rubber', (1.6, 1.7, 1.8), .001); [bx(0, .936, z, 2.84, .012, .02, 'steel') for z in (.09, .53)]; [bx(q * 1.41, .936, .31, .02, .012, .44, 'steel') for q in (-1, 1)]
    for i in (-1, 0, 1):
        with at(i * .95, 1.05, .04): turned((0, 0, 0), [(.035, 0), (.035, .02), (.02, .03)], 'steel', CHROME, 18, (0, 0, 1)); R.pipe([(0, 0, .02), (0, .0, .08), (0, .26, .10), (0, .26, .26), (0, .16, .28)], .013, 'steel', CHROME, n=12, bend=.05); R.pipe([(.03, .0, .03), (.10, .02, .12), (.10, .02, .30)], .008, 'steel', CHROME, n=8, bend=.03)
        turned((i * .95, .935, .31), [(.035, 0), (.035, .003), (.02, .004), (0, .002)], 'steel', CHROME, 18)
        with at(i * .95 + .40, 1.30, .04): bx(0, 0, .05, .10, .20, .09, 'plastic', COLD, .015, 2); bx(0, .03, .097, .05, .07, .003, 'plastic', (.65, .25, .08), .001); R.pipe([(0, -.10, .05), (0, -.12, .06), (0, -.12, .20)], .006, 'steel', CHROME, n=7, bend=.01)
        bx(i * .95, .06, .62, .16, .03, .12, 'rubber', WHITE, .008)
    R.box((0, 1.78, .03), (2.9, .56, .02), 'mirror', r=.003); R.lamp((-1.3, 2.11, .09), (1.3, 2.11, .09), (0, -.8, .6), .06); bx(0, 2.14, .06, 2.8, .07, .11, 'steel'); R.sign('wash', (1.72, 1.65, 0), (0, 0, 1), w=.28); R.sign('slip', (-1.72, 1.65, 0), (0, 0, 1), w=.24)
R.block(-6.55, -3.45, 0, .64); drain(-5.0, 1.05); drain(-4.0, 1.05); A['posts'].append([-4.05, .92, .20])
with at(4.6, 0, .03):
    cabinet(3.6, 2.10, .50, 6, [1], COLD, ICE) if False else None
    [bx(-1.8 + i * .72, 1.05, .24, .02, 2.1, .46, 'steel', r=.002) for i in range(6)]; [bx(0, y, .24, 3.6, .02, .46, 'steel', r=.002) for y in (.12, .52, .92, 1.32, 1.72, 2.1)]; bx(0, 1.1, .008, 3.6, 2.0, .01, 'paint', ICE, 0)
    for j, y in enumerate((.132, .532, .932, 1.332, 1.732)):
        for i in range(5):
            x = -1.44 + i * .72; k = RN.random()
            if k < .55: [folded((x + q * .17, y, .25), U(-3, 3), (GREEN, (.14, .36, .50), (.82, .88, .92))[(i + j) % 3], .29, .32, RN.randint(5, 12), .022) for q in (-1, 1)]
            elif k < .85:
                for q in (-1, 0, 1): bx(x + q * .21, y + .08, .26, .18, .16, .30, 'cloth', ((.75, .82, .86), (.20, .42, .60), (.62, .66, .30))[RN.randrange(3)], .003); bx(x + q * .21, y + .162, .28, .10, .003, .10, 'rubber', BLACK, 0)
            else: folded((x, y, .25), 4, COLD, .34, .32, 4, .022); crumple((x + .22, y + .05, .30), .06, i * 9 + j, GREEN)
R.block(2.75, 6.45, 0, .54)
with at(7.35, 0, .03): bin_((0, 0, .32), .60, .20, STEELB, COLD); bin_((.55, 0, .32), .60, .20, (.72, .56, .06), (.55, .08, .04)); R.sign('drip2', (.25, 1.6, 0), (0, 0, 1), w=.36)
R.block(7.1, 8.2, 0, .60)
with at(-7.8, 1.6, .026): jbox(.34, .5, (.55, .62, .68)); R.pipe([(0, .25, .05), (0, 1.38, .05)], .014, 'steel', n=10)
with at(1.55, .22, .02): extinguisher()
bx(-2.0, .24, 2.62, 1.5, .05, .34, 'plastic', STEELB, .02, 3); [bx(-2.0 + q * .6, .11, 2.62, .05, .22, .28, 'steel') for q in (-1, 1)]; R.block(-2.76, -1.24, 2.44, 2.8)
for i in range(3):                                        # clogs under the bench
    for q in (-1, 1): R.loft([[(-2.45 + i * .42 + q * .06 + math.sin(t) * a, y, 2.62 + c + math.cos(t) * b) for t in (k * pi / 8 for k in range(16))] for y, a, b, c in ((.002, .045, .125, 0), (.03, .047, .128, 0), (.055, .044, .10, -.03), (.085, .036, .06, -.06))], 'plastic', (COLD, GREEN, (.14, .36, .50))[i])

# ------------------------------------------------------------------ the table
with at(TX, 0, TZ):
    bx(0, .06, 0, .62, .12, 1.10, 'steel', r=.03, seg=3); bx(0, .125, 0, .5, .02, .95, 'plastic', NAVY, .008); [bx(0, .30 + i * .13, 0, .36 - i * .03, .15, .44 - i * .03, 'steel', r=.012, seg=2) for i in range(4)]; bx(0, .80, 0, .46, .07, 1.5, 'plastic', NAVY, .015, 2)
    for z, l, a in ((-.86, .30, -8), (-.38, .60, 0), (.22, .58, 0), (.80, .56, 5)):
        with at(0, .86, z, 0, a): bx(0, 0, 0, .52, .025, l, 'steel'); R.box((0, .048, 0), (.52, .07, l - .012), 'rubber', (1.3, 1.5, 1.7), .025, seg=3); [bx(q * .285, .0, 0, .010, .03, l - .06, 'steel', r=.003) for q in (-1, 1)]; [R.cyl((q * .255, 0, s * (l / 2 - .08)), (q * .29, 0, s * (l / 2 - .08)), .008, 'steel', n=8) for q in (-1, 1) for s in (-1, 1)]
    for q in (-1, 1):
        with at(q * .30, .885, -.52, q * 72): bx(0, 0, .30, .13, .018, .62, 'steel'); R.box((0, .032, .32), (.14, .045, .58), 'rubber', (1.3, 1.5, 1.7), .018, seg=3); bx(0, .058, .36, .16, .006, .035, 'cloth', STEELB, .002)
    ring((0, .945, -.88), (0, 1, 0), .085, .032, 'rubber', (1.3, 1.5, 1.7), 24, 10)
    with at(0, .978, .50): drape(.64, .84, .012, .34, GREEN, 5)
    with at(.31, .72, .05): bx(0, 0, .03, .05, .15, .09, 'plastic', DARK, .01, 2); R.pipe([(0, -.07, .03), (.05, -.35, .1), (.02, -.6, .15), (-.1, -.68, .2)], .005, 'rubber', WHITE, n=6, bend=.08)
R.block(TX - .33, TX + .33, TZ - 1.0, TZ + 1.10)
# ------------------------------------------------------------------ the machine: a ring on the ceiling, four arms folded over the table
R.lathe((TX, H + .001, TZ), (0, -1, 0), [(.95, 0), (.95, .05), (.90, .09), (.62, .10), (.58, .06), (.58, 0)], 'plastic', COLD, 64, caps=(False, False)); ring((TX, H - .098, TZ), (0, 1, 0), .76, .012, 'glow', n=60, k=6); [R.cyl((TX + math.cos(a) * .92, H - .08, TZ + math.sin(a) * .92), (TX + math.cos(a) * .92, H - .098, TZ + math.sin(a) * .92), .010, 'steel', n=8) for a in [i * pi / 12 for i in range(24)]]
TOOL = [V((TX - .16, 1.16, TZ - .22)), V((TX + .17, 1.18, TZ - .20)), V((TX + .30, 1.34, TZ + .22)), V((TX - .32, 1.42, TZ + .20))]
for k, (deg, tip) in enumerate(zip((215, 325, 35, 145), TOOL)):
    a = math.radians(deg); u = V((math.cos(a), 0, math.sin(a))); s = V((-u.z, 0, u.x)); P0 = V((TX, H - .10, TZ)) + u * .76; P1 = P0 + V((0, -.32, 0)); P2 = P1 + u * .46 + V((0, .02, 0)); P3 = P2 - V((0, .52 + .05 * (k % 3), 0)) + u * .10; top = tip + V((0, .46, 0)) + u * .20
    R.piece = 'Arm%d' % k; A['pieces'][R.piece] = [round(q, 3) for q in P0]; A['moves'].append('Arm%d: turns slowly about y, a few degrees, while the theatre is in use' % k)
    joint(P0 - V((0, .03, 0)), (0, 1, 0), .13, .10); hull(P0 - V((0, .08, 0)), P1, .085, .075, t=COLD); joint(P1, s, .105, .20, COLD, STEELB); hull(P1 + u * .06, P2 - u * .04, .080, .066, t=COLD); joint(P2, s, .092, .18, COLD, STEELB); hull(P2 - V((0, .06, 0)), P3 + V((0, .04, 0)), .066, .054, t=COLD); joint(P3, s, .078, .15, COLD, STEELB); hull(P3, top, .052, .042, t=COLD); joint(top, s, .058, .12, COLD, STEELB)
    d = (tip - top).normalized(); hull(top + d * .05, top + d * .20, .040, .030, t=(.20, .24, .28)); ring(top + d * .16, d, .034, .004, 'glow', n=20, k=5); R.cyl(top + d * .20, tip, .0045, 'steel', CHROME, 8)
    if k == 0: [R.pipe([tip, tip + d * .02 + s * q * .010, tip + d * .055 + s * q * .003], .0022, 'steel', CHROME, n=5, bend=.003) for q in (-1, 1)]
    elif k == 1: R.cyl(tip, tip + d * .03, .003, 'steel', (1.4, 1.1, .5), 6)
    elif k == 2: R.lathe(tip - d * .04, d, [(.012, 0), (.018, .006), (.018, .045), (.013, .048), (0, .044)], 'plastic', DARK, 16)
    else: R.pipe([tip, tip + d * .04, tip + d * .05 + s * .02], .004, 'steel', CHROME, n=6, bend=.01)
    R.pipe([P0 + s * .10 - V((0, .02, 0)), P1 + s * .15 + V((0, .1, 0)), P1 + u * .2 + s * .13 + V((0, .09, 0)), P2 + s * .13 + V((0, .06, 0)), P2 + s * .11 + u * .08 - V((0, .25, 0)), P3 + s * .10, top + s * .075], .0085, 'rubber', (1.4, 1.5, 1.6), n=8, bend=.10, k=5); R.piece = ''
# two lights on their own arms
def surgeon_lamp(foot, elbow, c, aim, rr):
    foot, elbow, c = V(foot), V(elbow), V(c); d = (V(aim) - c).normalized(); turned(foot, [(.10, 0), (.11, -.02), (.05, -.05)][::1], 'plastic', COLD, 24) if False else R.cyl(foot, foot - V((0, .06, 0)), .10, 'plastic', COLD, 24); R.cyl(foot, V((foot.x, elbow.y, foot.z)), .030, 'steel', CHROME, 16); q = V((foot.x, elbow.y, foot.z)); joint(q, (0, 1, 0), .055, .12, COLD); hull(q, elbow, .036, .030, t=COLD); joint(elbow, (0, 1, 0), .046, .11, COLD); up = c - d * .20; hull(elbow, up, .028, .024, t=COLD); joint(up, (0, 1, 0), .036, .08, COLD)
    R.cyl(up, c - d * .05, .02, 'steel', n=12); R.lathe(c, d, [(.05, -.085), (rr * .5, -.07), (rr * .92, -.035), (rr, -.005), (rr, .012), (rr * .96, .022), (rr * .94, .014), (0, .014)], 'plastic', COLD, 44); u = d.orthogonal().normalized(); v = d.cross(u)
    for r_, n in ((0, 1), (rr * .36, 6), (rr * .72, 12)):
        for i in range(n): p = c + (u * math.cos(i * 2 * pi / n) + v * math.sin(i * 2 * pi / n)) * r_; R.lathe(p, d, [(rr * .145, .014), (rr * .15, .022), (rr * .13, .024)], 'steel', CHROME, 16, caps=(False, False)); R.lathe(p, d, [(rr * .13, .018), (rr * .13, .0195), (0, .0195)], 'lamp', n=14)
    ring(c - d * .01, d, rr + .045, .011, 'plastic', DARK, 40, 8); [R.cyl(c + e * rr * .97, c + e * (rr + .045), .008, 'steel', n=8) for e in (u, -u, v, -v)]; R.cyl(c + d * .01, c + d * .09, .017, 'plastic', DARK, 14); R.lamp(c + d * .03 - u * rr * .6, c + d * .03 + u * rr * .6, d, .05, 'lamp', False)
surgeon_lamp((-1.45, H, TZ - .3), (-1.05, 2.42, TZ - .75), (-.62, 2.16, TZ - .58), (0, .95, TZ - .1), .33); surgeon_lamp((1.45, H, TZ + .2), (1.10, 2.38, TZ + .72), (.66, 2.14, TZ + .62), (0, .95, TZ), .27)
# screens held from the ceiling
for q, z in ((-1, 8.9), (1, 8.9)):
    p = V((q * 1.55, 1.92, z)); d = (V((q * -.2, 1.6, 6.0)) - p).normalized(); R.cyl((p.x + q * .2, H, z + .1), (p.x + q * .2, 2.36, z + .1), .028, 'steel', CHROME, 14); hull((p.x + q * .2, 2.36, z + .1), p + V((0, .30, .05)), .032, .026, t=COLD); R.cyl(p + V((0, .30, .05)), p + V((0, 0, .05)), .018, 'steel'); R.screen(p, d, .86, .52, 'sys' if q < 0 else 'eye')

# ------------------------------------------------------------------ around the table
def tray(w, d, h, cloth=GREEN):
    [caster(x * (w / 2 - .04), z * (d / 2 - .04), .10, U(0, 90)) for x in (-1, 1) for z in (-1, 1)]; [R.cyl((x * (w / 2 - .04), .09, z * (d / 2 - .04)), (x * (w / 2 - .04), h, z * (d / 2 - .04)), .012, 'steel', CHROME, 12) for x in (-1, 1) for z in (-1, 1)]; bx(0, .24, 0, w - .06, .015, d - .06, 'steel'); bx(0, h, 0, w, .018, d, 'steel', r=.004); [bx(0, h + .015, q * d / 2, w, .03, .008, 'steel') for q in (-1, 1)]; bx(0, h + .012, 0, w - .05, .006, d - .05, 'cloth', cloth, .002)
def tools(w, d, y, seed):
    q = random.Random(seed); n = int(w / .036)
    for i in range(n):
        x = -w / 2 + (i + .5) * w / n; k = q.randrange(5); z = q.uniform(-.01, .01); l = q.uniform(.13, .19)
        if k < 2: R.pipe([(x - .006, y, z + l / 2), (x, y + .002, z), (x + .002, y, z - l / 2)], .0024, 'steel', CHROME, n=5); R.pipe([(x + .010, y, z + l / 2), (x + .001, y + .004, z), (x - .001, y, z - l / 2)], .0024, 'steel', CHROME, n=5); ring((x - .011, y, z + l / 2 + .011), (0, 1, 0), .011, .0022, 'steel', CHROME, 14, 5); ring((x + .015, y, z + l / 2 + .011), (0, 1, 0), .011, .0022, 'steel', CHROME, 14, 5)
        elif k == 2: bx(x, y, z + .03, .009, .004, .11, 'steel', CHROME); bx(x, y, z - .045, .007, .001, .045, 'steel', (1.4, 1.4, 1.4))
        elif k == 3: R.pipe([(x - .004, y, z - l / 2), (x - .006, y + .003, z), (x, y, z + l / 2), (x + .006, y + .003, z), (x + .004, y, z - l / 2)], .0028, 'steel', CHROME, n=5)
        else: R.cyl((x, y + .002, z - .03), (x, y + .002, z + .08), .006, 'plastic', ((.14, .36, .50), (.65, .25, .08))[i % 2], 8); R.cyl((x, y + .002, z - .09), (x, y + .002, z - .03), .0018, 'steel', CHROME, 5)
with at(1.25, 0, 6.55, 80): tray(1.0, .52, .92); tools(.88, .4, .940, 1); turned((-.36, .938, -.17), [(.05, 0), (.075, .05), (.077, .05), (.052, 0)][:3], 'steel', CHROME, 24)
R.block(.98, 1.52, 6.05, 7.05, .02)
with at(-1.30, 0, 8.3, 100): tray(.9, .50, .90, (.14, .36, .50)); tools(.5, .4, .92, 7); [turned((.24, .918, -.10 + i * .17), [(.045, 0), (.06, .045), (.062, .047), (.056, .045), (.04, .006), (0, .006)], 'steel', CHROME, 24) for i in range(2)]; crumple((.24, .945, .07), .035, 3, COLD); crumple((.38, .945, .12), .03, 6, COLD)
R.block(-1.56, -1.04, 7.85, 8.75, .02)
with at(.55, 0, 5.75, 0):                                 # the machine that breathes for them, at the head
    pass
with at(-1.15, 0, 5.55, 35):
    [caster(x, z, .12, 30) for x in (-.28, .28) for z in (-.24, .24)]; bx(0, .45, 0, .64, .68, .56, 'plastic', COLD, .025, 3); [bx(0, .24 + i * .19, .285, .54, .17, .02, 'plastic', ICE, .006) for i in range(3)]; [bx(0, .28 + i * .19, .30, .18, .016, .014, 'steel') for i in range(3)]; bx(0, .82, .04, .70, .04, .62, 'steel', r=.01, seg=2); bx(0, 1.14, -.14, .60, .60, .26, 'plastic', COLD, .025, 3); R.screen((-.02, 1.60, -.02), (0, .1, 1), .44, .30, 'sys'); R.cyl((0, 1.40, -.12), (0, 1.55, -.08), .02, 'steel')
    for i in range(3): turned((-.20 + i * .10, 1.02, -.008), [(.020, 0), (.020, .02), (.015, .026), (0, .026)], 'plastic', ((.3, .7, .4), (.16, .34, .7), (.75, .7, .1))[i], 14, (0, 0, 1)); R.cyl((-.20 + i * .10, 1.10, .0), (-.20 + i * .10, 1.36, .0), .013, 'plastic', (.88, .94, .96), 12)
    for i in range(2): turned((.12 + i * .11, 1.04, .03), [(.03, 0), (.045, .01), (.045, .13), (.03, .15), (.02, .17), (0, .17)], 'plastic', ((.60, .20, .55), (.80, .60, .08))[i], 20)
    turned((.40, .55, .10), [(.07, 0), (.075, .01), (.075, .22), (.06, .24)], 'plastic', (.72, .84, .82), 24)
    for q in (0, 1):                                      # ribbed hoses
        L = [V((.36, .82, .05 + q * .10)), V((.55, 1.02, .15 + q * .10)), V((.62, 1.05, .60 + q * .05)), V((.44, 1.0, 1.05))]; P = [L[0] * (1 - t) ** 3 + L[1] * 3 * t * (1 - t) ** 2 + L[2] * 3 * t * t * (1 - t) + L[3] * t ** 3 for t in (i / 36 for i in range(37))]; R.pipe(P, .012, 'plastic', (.62, .76, .84), n=8, bend=.001, k=1); [R.lathe(p, b - a, [(.0125, -.003), (.0155, 0), (.0125, .003)], 'plastic', (.62, .76, .84), 8) for a, p, b in zip(P, P[1:], P[2:])]
    [turned((-.18 + i * .20, .16, -.42), [(.06, 0), (.065, .01), (.065, .62), (.045, .70), (.02, .73), (.02, .78)], 'paint', ((.10, .40, .20), (.16, .34, .7), COLD)[i], 20) for i in range(3)]; bx(0, .13, -.42, .62, .04, .20, 'steel'); bx(0, .60, -.35, .62, .03, .03, 'steel')
A['posts'].append([-1.2, 5.45, .50])
stool(.35, 5.75, NAVY, .55, yaw=20); A['posts'].append([.35, 5.75, .22])

# ------------------------------------------------------------------ west: where the surgeon sits and drives the arms
with at(-6.4, 0, 6.6, 90):
    bx(0, .10, 0, 1.0, .20, .75, 'plastic', NAVY, .04, 3); bx(0, .55, -.22, .62, .80, .30, 'plastic', COLD, .05, 4); R.box((0, 1.16, -.06), (.74, .52, .46), 'plastic', COLD, .10, seg=4, rot=Matrix.Rotation(.30, 3, 'X')); bx(0, .78, .22, .98, .07, .34, 'plastic', NAVY, .03, 3); [bx(q * .46, .50, .04, .06, .60, .50, 'plastic', COLD, .02, 2) for q in (-1, 1)]
    with at(0, 1.18, .17, 0, 17): bx(0, 0, 0, .34, .17, .04, 'rubber', WHITE, .02, 3); [turned((q * .062, 0, .021), [(.036, 0), (.038, .02), (.030, .024), (.028, .004), (0, .004)], 'rubber', (1.5, 1.6, 1.7), 24, (0, 0, 1)) for q in (-1, 1)]; [turned((q * .062, 0, .022), [(.027, .004), (0, .004)], 'glow', n=18, ax=(0, 0, 1)) for q in (-1, 1)]
    for q in (-1, 1): arm([(q * .20, .90, .12), (q * .27, 1.00, .22), (q * .16, .93, .32)], .011, 'steel', CHROME, .017); [ring((q * .16 + e * .014, .93, .335), (0, 1, 0), .012, .004, 'plastic', DARK, 14, 6) for e in (-1, 1)]
    [R.box((-.30 + i * .15, .235, .22), (.11, .03, .18), 'rubber', (1.5, 1.6, 1.7), .008, rot=Matrix.Rotation(.22, 3, 'X')) for i in range(5)]; bx(0, 1.43, -.13, .40, .012, .02, 'glow', r=.002); R.pipe([(-.3, .10, -.36), (-.4, .02, -.7), (-.2, .02, -1.4), (0, .08, -2.1)], .02, 'rubber', WHITE, n=10, bend=.2)
R.block(-6.85, -5.95, 6.08, 7.12); stool(-5.45, 6.6, NAVY, .52, True, -90); A['posts'].append([-5.45, 6.6, .24]); R.screen((X0 + .06, 1.85, 6.6), (1, 0, 0), 1.5, .85, 'eye')
with at(X0 + .03, 0, 9.5, 90):
    cabinet(3.0, .92, .58, 5, [1, 1, 1], COLD, ICE, top=('steel', WHITE), open_=(3, 2)); R.screen((-.9, 1.75, .06), (0, 0, 1), .9, .56, 'log'); clipboard((-.4, .952, .33), 10); mug((.95, .952, .20), (.14, .36, .50), 60)
    bx(.45, 1.14, .30, .62, .38, .44, 'steel', r=.02, seg=2); turned((.37, 1.14, .521), [(.15, 0), (.16, .015), (.15, .03), (.05, .04), (0, .04)], 'steel', CHROME, 34, (0, 0, 1)); [R.box((.37 + math.cos(a) * .06, 1.14 + math.sin(a) * .06, .575), (.12, .018, .018), 'plastic', DARK, .005, rot=Matrix.Rotation(a, 3, 'Z')) for a in (.5, .5 + 2.09, .5 + 4.19)]; turned((.37, 1.14, .555), [(.03, 0), (.03, .03), (0, .034)], 'steel', n=16, ax=(0, 0, 1)); bx(.66, 1.20, .523, .12, .08, .006, 'glow', r=.002); [bx(.63 + i * .03, 1.10, .523, .018, .018, .008, 'plastic', (GREEN, GREY, RED)[i]) for i in range(3)]
R.block(X0, X0 + .64, 7.95, 11.05)
# east: cold store for blood, glass jars, spare trolleys
with at(X1 - .03, 0, 9.2, -90):
    for i in range(3):
        x = -.95 + i * .95; bx(x, 1.0, .34, .92, 2.0, .66, 'plastic', COLD, .02, 2); bx(x, 1.12, .676, .78, 1.50, .012, 'steel', r=.004); bx(x, 1.12, .681, .70, 1.42, .012, 'plastic', (.05, .07, .09), .003); bx(x, 1.93, .674, .30, .06, .006, 'glow', r=.001); R.pipe([(x + .33, .85, .69), (x + .33, .85, .74), (x + .33, 1.45, .74), (x + .33, 1.45, .69)], .010, 'steel', CHROME, n=10, bend=.02); [bx(x, .10 + j * .03, .676, .70, .012, .006, 'rubber', BLACK) for j in range(5)]
        for j in range(4):
            bx(x - .03, .60 + j * .33, .690, .60, .012, .006, 'steel')
            for k in range(6 if i < 2 else 0): bx(x - .28 + k * .10, .68 + j * .33, .690, .075, .12, .008, 'plastic', (.32, .02, .02) if (k + j) % 5 else (.62, .48, .16), .003); bx(x - .28 + k * .10, .69 + j * .33, .6955, .045, .045, .002, 'cloth', PAPER, 0)
R.block(X1 - .76, X1, 7.75, 10.62)
with at(X1 - .03, 0, 5.4, -90):
    cabinet(2.6, .92, .55, 4, [1, 2], COLD, ICE, top=('steel', WHITE)); bx(0, 1.62, .17, 2.6, .02, .32, 'steel'); bx(0, 1.95, .17, 2.6, .02, .32, 'steel'); [bx(q * 1.29, 1.80, .17, .02, .42, .32, 'steel') for q in (-1, 0, 1)]; [bottle((-1.2 + i * .105, 1.63 + (i % 2) * 0, .18 + (i % 3) * .03), U(.13, .24), .037, ((.62, .30, .06), COLD, (.10, .30, .44), (.70, .80, .84))[i % 4], (STEELB, WHITE, RED)[i % 3]) for i in range(23) if i not in (8, 11, 15)]; [bx(-1.0 + i * .42, 2.03, .17, .36, .14, .26, 'cloth', ((.75, .82, .86), (.20, .42, .60), (.84, .88, .88))[i % 3], .003) for i in range(6) if i != 3]
    with at(-.7, .952, .30): bx(0, .02, 0, .5, .04, .36, 'steel', r=.006); tools(.42, .3, .046, 12)
    with at(.5, .952, .28, -10): bx(0, .15, 0, .34, .30, .30, 'plastic', COLD, .03, 3); bx(0, .18, .152, .24, .14, .004, 'glow', r=.002); [turned((-.09 + i * .06, .06, .15), [(.014, 0), (.014, .012), (0, .013)], 'plastic', (GREEN, STEELB, YEL, RED)[i], 12, (0, 0, 1)) for i in range(4)]
    bin_((1.62, 0, .30), .62, .20, (.72, .56, .06), (.55, .08, .04)); R.sign('note3', (1.55, 1.5, 0), (0, 0, 1), turn=3)
R.block(X1 - .60, X1, 4.05, 6.75); A['posts'].append([X1 - .33, 3.78, .23])
with at(5.6, 0, 7.0, 15): tray(1.1, .55, .90, COLD); folded((-.3, .92, 0), 5, GREEN, .34, .30, 8, .02); folded((.12, .92, .02), -4, (.14, .36, .50), .32, .28, 5, .02); bx(.42, .97, 0, .18, .10, .26, 'cloth', (.75, .82, .86), .003); bx(-.1, .31, 0, .6, .12, .36, 'steel', r=.008)
R.block(5.0, 6.2, 6.65, 7.35, .05)
with at(3.1, 0, 10.75, 180):                              # heart and lung machine
    [caster(x, z, .12, 10) for x in (-.6, .6) for z in (-.25, .25)]; bx(0, .32, 0, 1.4, .38, .62, 'plastic', NAVY, .03, 3)
    for i in range(4): x = -.51 + i * .34; bx(x, .66, .02, .32, .28, .54, 'plastic', COLD, .02, 3); turned((x, .80, .06), [(.13, 0), (.13, .035), (.12, .045), (.10, .045), (.095, .02), (0, .02)], 'plastic', (.72, .80, .84), 30); R.box((x, .835, .06), (.17, .03, .035), 'steel', CHROME, .008, rot=Matrix.Rotation(i * .9 + .3, 3, 'Y')); [R.cyl((x + math.cos(i * .9 + .3) * q * .085, .82, .06 - math.sin(i * .9 + .3) * q * .085), (x + math.cos(i * .9 + .3) * q * .085, .85, .06 - math.sin(i * .9 + .3) * q * .085), .014, 'steel', CHROME, 12) for q in (-1, 1)]; ring((x, .825, .06), (0, 1, 0), .105, .008, 'plastic', ((.50, .04, .03), (.24, .06, .10))[i % 2], 26, 6, 200, 520); bx(x, .64, .292, .20, .08, .006, 'glow', r=.001); turned((x + .11, .56, .29), [(.018, 0), (.018, .018), (0, .02)], 'plastic', DARK, 12, (0, 0, 1))
    [R.cyl((q * .66, .5, -.24), (q * .66, 1.75, -.24), .014, 'steel', CHROME, 12) for q in (-1, 1)]; R.cyl((-.70, 1.62, -.24), (.70, 1.62, -.24), .012, 'steel', CHROME, 12); R.screen((.30, 1.42, -.17), (0, .05, 1), .46, .30, 'sys'); turned((-.30, 1.05, -.22), [(.03, 0), (.085, .06), (.085, .26), (.075, .28), (0, .28)], 'plastic', (.62, .72, .76), 28); R.pipe([(-.30, 1.06, -.22), (-.34, .95, .0), (-.51, .85, .16)], .009, 'plastic', (.50, .04, .03), n=8, bend=.08); R.pipe([(-.26, 1.33, -.2), (-.1, 1.45, -.05), (.1, 1.0, .1), (.17, .85, .16)], .009, 'plastic', (.24, .05, .08), n=8, bend=.12)
R.block(2.35, 3.85, 10.4, 11.12)
with at(-3.3, 0, Z1 - .03, 180): [(bx(i * 1.05, 1.70, .05, .95, .66, .09, 'steel', r=.008, seg=2), bx(i * 1.05, 1.70, .097, .87, .58, .006, 'glow', r=.001)) for i in range(2)]; [R.box((.0 + (i // 2) * 1.05 + (i % 2 - .5) * .42, 1.72, .102), (.34, .44, .003), 'plastic', (.05, .07, .10), 0) for i in range(4)]; [R.box((.0 + (i // 2) * 1.05 + (i % 2 - .5) * .42, 1.60 + j * .048, .1045), (.20 - abs(j - 2.5) * .02, .013, .001), 'plastic', (.42, .52, .60), 0) for i in range(4) for j in range(6)]; [R.box((.0 + (i // 2) * 1.05 + (i % 2 - .5) * .42, 1.72, .1047), (.022, .36, .001), 'plastic', (.55, .66, .74), 0) for i in range(4)]
with at(6.4, 1.5, Z1 - .03, 180): jbox(.5, .7, (.55, .62, .68)); [bx(-.16 + i * .08, .02, .102, .05, .09, .01, 'plastic', DARK, .003) for i in range(5)]
for y, r, t in ((2.62, .034, (.10, .40, .20)), (2.74, .026, (.16, .34, .62)), (2.84, .026, CHROME)): rail_pipe((X0 + .03, y, Z1 - .11), (X1 - .03, y, Z1 - .11), r, 'steel' if r < .03 and t == CHROME else 'paint', t, (0, 0, .08), 2.4)
R.sign('pipe2', (-1.0, 2.62, Z1 - .148), (0, 0, -1), w=.24); R.sign('pipe1', (1.4, 2.62, Z1 - .148), (0, 0, -1), w=.24)
R.sign('spot2', (3.0, 0, 5.0), (0, 1, 0), (0, 0, -1), .9, .003, 70); R.sign('spot1', (-3.6, 0, 8.7), (0, 1, 0), (0, 0, -1), 1.0, .003, 20); crumple((1.0, .03, 7.9), .04, 5, COLD)
turned((X1 - .4, H - .001, 3.5), [(0, -.13), (.03, -.125), (.05, -.10), (.05, -.05), (.07, -.05), (.07, 0)], 'red', n=18); A['beacons'].append([X1 - .4, H - .15, 3.5]); A['wish'] += ['수술 중 · 들어오지 마시오', '손을 씻고 들어갈 것', '혈액 보관 4도', '로봇 팔 반경 안에 서지 말 것']
A['views'] = [[(-.3, 1.62, 3.3), (.1, 1.35, 8)], [(2.6, 1.62, 8.9), (-.6, 1.35, 6.6)], [(-.5, 1.62, .6), (-5.6, 1.1, 1.6)], [(-3.2, 1.62, 4.6), (-8, 1.0, 7.6)], [(3.3, 1.62, 7.7), (8.6, 1.0, 7.2)], [(.5, 1.70, 8.5), (0, .95, 7.0)]]
bake(R, 'surgery', sys.argv[sys.argv.index('--') + 1], eyes_in(X0 + .4, X1 - .4, .7, Z1 - .5, 130))
