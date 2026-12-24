"""Shared fittings of the four rooms with ammunition and prisoners in them: magazine, missiles, torpedoes, brig."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_kit import *
STEEL, COPPER, BRASS, YEL, RED, GRN, NAVY, OLIVE = WHITE, (.95, .50, .28), (1., .74, .36), (.80, .50, .03), (.52, .045, .025), (.10, .30, .17), (.055, .085, .13), (.17, .19, .11)
RY = lambda a: Matrix.Rotation(math.radians(a), 3, 'Y'); RX = lambda a: Matrix.Rotation(math.radians(a), 3, 'X'); RZ = lambda a: Matrix.Rotation(math.radians(a), 3, 'Z')
def at(x, y, z, yaw=0.): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Y')
def basis(ax):
    ax = V(ax).normalized(); u = ax.orthogonal().normalized() if abs(ax.y) < .9 else V((1, 0, 0)); return ax, u, ax.cross(u)
def bx(R, c, d, mat='paint', tint=GREY, r=.005, rot=None): R.box(c, d, mat, tint, r, rot, seg=1)
def screw(R, p, n, r=.008): p, n = V(p), V(n).normalized(); R.lathe(p, n, [(r, 0), (r, r * .45), (r * .7, r * .6)], 'steel', n=6)
def bolts(R, c, ax, rad, n, s=.012, off=0.):
    ax, u, w = basis(ax); [screw(R, V(c) + (u * math.cos(t) + w * math.sin(t)) * rad, ax, s) for t in (off + i * 2 * pi / n for i in range(n))]
def annulus(R, o, ax, outer, rin, z0, z1, mat, tint=WHITE, n=48):
    """a ring; outer: a radius, or a function of the angle's index"""
    ax, u, w = basis(ax); o = V(o); f = outer if callable(outer) else (lambda i: outer); g = rin if callable(rin) else (lambda i: rin); P = lambda r, i, h: o + ax * h + (u * math.cos(i * 2 * pi / n) + w * math.sin(i * 2 * pi / n)) * r
    vs = [P(q(i), i, h) for q, h in ((f, z0), (f, z1), (g, z1), (g, z0)) for i in range(n)]; fs = [[k * n + i, k * n + (i + 1) % n, (k + 1) % 4 * n + (i + 1) % n, (k + 1) % 4 * n + i] for k in range(4) for i in range(n)]
    if sum((vs[f_[0]] - o).dot((vs[f_[i]] - o).cross(vs[f_[i + 1]] - o)) for f_ in fs for i in (1, 2)) < 0: fs = [q[::-1] for q in fs]
    R.add(vs, fs, mat, tint)
def gear(R, o, ax, r, rin, z0, z1, teeth, mat='steel', tint=WHITE, d=.03): annulus(R, o, ax, lambda i: r if i % 4 in (1, 2) else r - d, rin, z0, z1, mat, tint, teeth * 4)
def wheel(R, c, ax, r=.15, tint=RED, tube=.012, spokes=4):
    ax, u, w = basis(ax); c = V(c); R.pipe([c + (u * math.cos(t) + w * math.sin(t)) * r for t in (i * pi / 14 for i in range(29))], tube, 'paint', tint, n=8, bend=.001, k=1); [R.cyl(c - ax * .03, c + (u * math.cos(t) + w * math.sin(t)) * r, tube * .7, 'paint', tint, n=8) for t in (i * 2 * pi / spokes for i in range(spokes))]; R.cyl(c - ax * .05, c + ax * .012, r * .2, 'steel', n=12)
def valve(R, c, ax, along, r=.05, tint=RED, w=.13):
    """body on a pipe that runs `along`; wheel out along ax"""
    c, ax, al = V(c), V(ax).normalized(), V(along).normalized(); R.lathe(c - al * r * 2.4, al, [(r * 1.7, 0), (r * 1.7, r * .5), (r * 1.15, r * .6), (r * 1.5, r * 2.4), (r * 1.15, r * 4.2), (r * 1.7, r * 4.3), (r * 1.7, r * 4.8)], 'paint', tint, 16); [bolts(R, c + al * q * r * 2.4, al * q, r * 1.42, 6, r * .16) for q in (-1, 1)]; R.lathe(c, ax, [(r * 1.0, r * .6), (r * .9, r * 2.0), (r * 1.2, r * 2.1), (r * 1.2, r * 2.5), (r * .35, r * 2.7), (r * .3, r * 4.4)], 'paint', tint, 14); wheel(R, c + ax * r * 4.3, ax, w, tint)
def gauge(R, c, n, r=.05):
    n = V(n).normalized(); c = V(c); ax, u, w = basis(n); R.lathe(c, n, [(r * .8, -.03), (r, -.025), (r, .012), (r * .92, .016), (r * .9, .008)], 'steel', n=20, caps=(True, False)); R.lathe(c + n * .0075, n, [(r * .9, -.001), (r * .9, 0)], 'cloth', (1.1, 1.1, 1.05), 20); a = 2.2; R.add([c + n * .009 + (u * math.cos(a + q) + w * math.sin(a + q)) * l for q, l in ((0, r * .75), (2.6, r * .15), (-2.6, r * .15))], [[0, 1, 2], [2, 1, 0]], 'plastic', RED)
def pline(R, a, b, r, tint=GREY, mat='paint', step=2.4, clamp=None):
    """straight pipe with flanges; clamp: direction to whatever carries it"""
    a, b = V(a), V(b); L = (b - a).length; d = (b - a) / L; R.cyl(a, b, r, mat, tint, 14); k = max(1, round(L / step))
    for i in range(k):
        c = a + d * L * (i + .5) / k; R.lathe(c - d * .03, d, [(r, 0), (r * 1.45, .002), (r * 1.45, .026), (r * 1.1, .028), (r * 1.1, .032), (r * 1.45, .034), (r * 1.45, .058), (r, .06)], 'steel' if mat == 'paint' else 'paint', WHITE if mat == 'paint' else GREY, 14, caps=(False, False))
        if clamp:
            q = V(clamp); e = c + d * min(.5, L / k * .4); ln = q.length; t = q / ln; s = d.cross(t); rot = Matrix((d, t, s)).transposed(); R.box(e + t * (ln * .5), (.035, ln, .025), 'steel', r=.002, rot=rot, seg=1); R.lathe(e - d * .018, d, [(r + .006, 0), (r + .006, .036)], 'steel', n=14)
def tray(R, a, b, w=.3, cables=5, hang=.35, seed=0):
    """ladder of cables under the ceiling"""
    q = random.Random(seed); a, b = V(a), V(b); L = (b - a).length; d = (b - a) / L; s = d.cross(V((0, 1, 0))); rot = Matrix((d, V((0, 1, 0)), s)).transposed()
    for k in (-1, 1): R.box((a + b) / 2 + s * k * w / 2, (L, .06, .012), 'steel', r=.002, rot=rot, seg=1)
    for i in range(int(L / .45) + 1): R.box(a + d * min(L - .02, .02 + i * .45) - V((0, .02, 0)), (.03, .012, w), 'steel', r=0, rot=rot)
    for i in range(int(L / 1.8) + 1): [R.cyl(a + d * min(L - .1, .1 + i * 1.8) + s * k * w * .52, a + d * min(L - .1, .1 + i * 1.8) + s * k * w * .52 + V((0, hang, 0)), .006, 'steel', n=6) for k in (-1, 1)]
    for i in range(cables):
        o = (i - (cables - 1) / 2) * w * .85 / cables; r = q.choice((.012, .016, .02)); t = q.choice((WHITE, WHITE, (6, 1.6, .3), (1.2, 3, 7))); P = [a + d * L * j / 8 + s * (o + (q.uniform(-.012, .012) if 0 < j < 8 else 0)) + V((0, r - .01, 0)) for j in range(9)]; R.pipe(P, r, 'rubber', t, n=7, bend=.2, k=2)
def cabinet(R, c, n, w, h, d, tint=GREY, seed=0, leds=True):
    """switch box standing or hanging against a wall; c: middle of its back, n: way out"""
    c, n = V(c), V(n).normalized(); up = V((0, 1, 0)); s = up.cross(n); rot = Matrix((s, up, n)).transposed(); q = random.Random(seed); R.box(c + n * d / 2, (w, h, d), 'paint', tint, .008, rot, seg=2); R.box(c + n * (d + .006), (w - .05, h - .05, .012), 'paint', tuple(x * 1.12 for x in tint), .004, rot, seg=1); f = c + n * (d + .012); P = lambda a, b, e=0.: f + s * a + up * b + n * e
    for y in (-.32, .32): R.cyl(P(-w / 2 + .012, y * h - .04, -.004), P(-w / 2 + .012, y * h + .04, -.004), .009, 'steel', n=8)
    R.box(P(w / 2 - .06, 0, .008), (.022, .10, .016), 'steel', r=.004, rot=rot, seg=1); [screw(R, P(x * (w / 2 - .05), y * (h / 2 - .05)), n, .006) for x in (-1, 1) for y in (-1, 1)]
    if h > .7: [R.box(P(0, -h / 2 + .12 + i * .022, .001), (w * .5, .006, .004), 'rubber', BLACK, 0, rot) for i in range(6)]
    if leds:
        for i in range(3): R.cyl(P(-w * .28 + i * .06, h * .34), P(-w * .28 + i * .06, h * .34, .01), .010, 'red' if i == q.randrange(3) else 'glow' if i == 1 else 'plastic', (.1, .5, .2), n=10); R.cyl(P(-w * .28 + i * .06, h * .24), P(-w * .28 + i * .06, h * .24, .018), .012, 'plastic', BLACK, n=10)
    R.sign('id', P(0, h * .42 if h > .6 else h * .1), n, w=min(.2, w * .5))
def ladder(R, p, n, h, w=.42):
    p, n = V(p), V(n).normalized(); s = V((0, 1, 0)).cross(n)
    for k in (-1, 1): R.cyl(p + s * k * w / 2 + n * .14, p + s * k * w / 2 + n * .14 + V((0, h, 0)), .02, 'paint', YEL, 10); [R.cyl(p + s * k * w / 2 + V((0, y, 0)), p + s * k * w / 2 + n * .14 + V((0, y, 0)), .014, 'paint', YEL, 8) for y in (.4, h * .5, h - .3)]
    for i in range(int(h / .3)): R.cyl(p - s * w / 2 + n * .14 + V((0, .2 + i * .3, 0)), p + s * w / 2 + n * .14 + V((0, .2 + i * .3, 0)), .013, 'steel', n=8)
def rail(R, pts, h=1.0, tint=YEL, step=1.4):
    """guard rail through floor points (x, z)"""
    for y in (h, h * .52): R.pipe([(x, y, z) for x, z in pts], .02 if y == h else .014, 'paint', tint, n=10, bend=.08)
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b); k = max(1, round(L / step))
        for i in range(k + (b == pts[-1])): x, z = a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k; R.cyl((x, 0, z), (x, h, z), .02, 'paint', tint, 10); R.lathe((x, 0, z), (0, 1, 0), [(.055, 0), (.055, .008), (.022, .012)], 'steel', n=10)
def extinguisher(R, p, n, tint=(.62, .05, .025)):
    p, n = V(p), V(n).normalized(); s = V((0, 1, 0)).cross(n); c = p + n * .1; R.lathe(c, (0, 1, 0), [(.072, 0), (.076, .006), (.076, .42), (.06, .47), (.022, .50), (.022, .53)], 'paint', tint, 20); R.box(c + V((0, .55, 0)), (.05, .045, .05), 'steel', r=.005, seg=1); R.pipe([c + V((0, .54, 0)) + s * .02, c + V((0, .54, 0)) + s * .1, c + V((0, .18, 0)) + s * .1], .009, 'rubber', WHITE, n=8, bend=.05); [R.lathe(c + V((0, y, 0)), (0, 1, 0), [(.079, 0), (.079, .022)], 'steel', n=20) for y in (.13, .36)]; R.box(p + n * .012 + V((0, .28, 0)), (.03 + .09 * abs(s.x), .5, .03 + .09 * abs(s.z)), 'steel', r=.003, seg=1)
def crate(R, c, d, yaw=0, tint=OLIVE, seed=0):
    R.M = R.M @ at(*c, yaw); x, y, z = d; R.box((0, y * .44, 0), (x, y * .86, z), 'plastic', tint, .010, seg=2); R.box((0, y * .93, 0), (x + .012, y * .13, z + .012), 'plastic', tuple(q * .85 for q in tint), .012, seg=2)
    for q in (-1, 1): R.box((q * x * .3, y * .84, -z / 2 - .012), (.04, .09, .014), 'steel', r=.003, seg=1); [R.box((q * x * .33, y * .44, k * (z / 2 + .004)), (.03, y * .84, .012), 'plastic', tuple(e * .8 for e in tint), .003, seg=1) for k in (-1, 1)]; R.pipe([(q * (x / 2 + .002), y * .6, -.07), (q * (x / 2 + .03), y * .6, -.06), (q * (x / 2 + .03), y * .6, .06), (q * (x / 2 + .002), y * .6, .07)], .007, 'rubber', WHITE, n=6, bend=.02)
    R.sign('id', (0, y * .5, -z / 2), (0, 0, -1), w=min(.18, x * .4)); R.M = Matrix.Identity(4)
def mug(R, c, tint=(.35, .55, .62)):
    x, y, z = c; R.lathe(c, (0, 1, 0), [(.032, 0), (.035, .003), (.038, .092), (.0355, .093), (.033, .02), (.0, .02)], 'ceramic', tint, 20, caps=(True, False)); R.pipe([(x + .036, y + .08, z), (x + .066, y + .078, z), (x + .064, y + .03, z), (x + .035, y + .025, z)], .005, 'ceramic', tint, n=7, bend=.018); R.lathe((x, y + .07, z), (0, 1, 0), [(.036, 0), (0, .001)], 'plastic', (.05, .025, .01), 16, caps=(False, False))
def clipboard(R, c, yaw=0, tilt=0):
    M = R.M; R.M = M @ at(*c, yaw) @ RX(tilt).to_4x4(); R.box((0, .003, 0), (.23, .006, .32), 'plastic', (.30, .19, .10), .002, seg=1); [R.box((.002 * i, .0075 + i * .0012, .012), (.205, .001, .285), 'cloth', (1.2, 1.2, 1.15), 0) for i in range(3)]; R.box((0, .013, -.14), (.09, .012, .03), 'steel', r=.003, seg=1); [R.box((-.02 + (i % 3) * .012, .0106, -.08 + i * .026), (.13 - (i % 3) * .024, .0004, .003), 'plastic', DARK, 0) for i in range(8)]; R.M = M
def spanner(R, c, yaw=0, L=.24, tint=WHITE):
    M = R.M; R.M = M @ at(*c, yaw); R.box((0, .005, 0), (L * .8, .009, L * .085), 'steel', tint, .003, seg=1); [annulus(R, (q * L * .45, .001, 0), (0, 1, 0), L * .095, L * .055, 0, .010, 'steel', tint, 12) for q in (-1, 1)]; R.M = M
def shell_(R, x0, x1, z1, H, dw, dh, lo, hi, trim, floor, ftint=WHITE, pitch=1.5, y1=1.0, ceil='paint', ctint=IVORY, ribs=(), rib=DARK, skip=(), door=None, seed=1):
    """walls of the room with a door in the wall z=0: dark panels below, light ones above, a rail between; ribs: x of the frames"""
    q = random.Random(seed); T = .30; back = (.03, .03, .032)
    for a, b, holes in (((x0, 0), (x1, 0), [(-dw / 2 - x0, dw / 2 - x0, dh)]), ((x1, 0), (x1, z1), []), ((x1, z1), (x0, z1), []), ((x0, z1), (x0, 0), [])):
        A_, B_ = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (B_ - A_).length; d = (B_ - A_) / L; n = V((-d.z, 0, d.x)); rot = Matrix((d, V((0, 1, 0)), n)).transposed(); k = round(L / pitch); w = L / k;         side = 'zxZX'[[(a, b) == e for e in (((x0, 0), (x1, 0)), ((x1, 0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, 0)))].index(True)]; hh = [(h[0] - .07, h[1] + .07, h[2]) for h in holes] + [(s[1], s[2], s[3]) for s in skip if s[0] == side]; R.wall(a, b, 0, H, 'paint', back, [(h[0], h[1], 0, h[2]) for h in holes] + [(s[1], s[2], 0, s[3]) for s in skip if s[0] == side], cut=3.); ym = (y1 + .1 + H) / 2
        for i in range(k):
            for lay, (e0, e1, t) in enumerate(((.12, y1 - .012, lo), (y1 + .10, ym - .006, hi), (ym + .006, H, hi))):
                seg = [(i * w + .006, (i + 1) * w - .006)]
                for h in hh:
                    if e0 < h[2]: seg = [r for s in seg for r in ((s[0], min(s[1], h[0])), (max(s[0], h[1]), s[1])) if r[1] - r[0] > .05]
                for s0, s1 in seg:
                    j = q.uniform(.93, 1.05); R.box(A_ + d * (s0 + s1) / 2 + V((0, (e0 + e1) / 2, 0)) + n * .012, (s1 - s0, e1 - e0, .026), 'paint', tuple(c * j for c in t), .006, rot, seg=1)
                    if lay < 2 and s1 - s0 > .4: [screw(R, A_ + d * x + V((0, y, 0)) + n * .025, n, .009) for x in (s0 + .06, s1 - .06) for y in (e0 + .06, e1 - .06)]
        cuts = [0] + [c for h in sorted(hh) for c in h[:2]] + [L]
        for s0, s1 in zip(cuts[::2], cuts[1::2]):
            if s1 - s0 > .06: R.box(A_ + d * (s0 + s1) / 2 + V((0, y1 + .044, 0)) + n * .018, (s1 - s0, .09, .03), 'paint', trim, .005, rot, seg=1); R.box(A_ + d * (s0 + s1) / 2 + V((0, .058, 0)) + n * .014, (s1 - s0, .116, .028), 'steel', r=.004, rot=rot, seg=1)
    R.deck(x0, x1, 0, z1, 0, floor, True, ftint, 3.); R.deck(x0, x1, 0, z1, H, ceil, False, ctint, 3.)
    for x in ribs:
        R.box((x, H - .11, z1 / 2), (.16, .22, z1), 'paint', rib, .01, seg=1); R.box((x, H - .225, z1 / 2), (.26, .02, z1), 'paint', rib, .004, seg=1)
        for z, s in ((0, 1), (z1, -1)):
            if z == 0 and abs(x) < dw / 2 + .25: continue
            R.box((x, H / 2, z + s * .09), (.2, H, .16), 'paint', rib, .012, seg=1); R.box((x, H - .42, z + s * .30), (.03, .42, .38), 'paint', rib, .004, seg=1); R.box((x, 1.5, z + s * .1712), (.06, .8, .003), 'paint', trim, 0); [screw(R, (x + e * .07, y, z + s * .17), (0, 0, s), .012) for e in (-1, 1) for y in (.2, .9, 2.1, H - .5)]
    for e in (-1, 1): R.box((e * (dw / 2 + .035), dh / 2, -T / 2 + .03), (.07, dh, T + .06), 'steel', r=.006, seg=1); bx(R, (e * (dw / 2 + .10), dh / 2, .045), (.10, dh + .1, .05), 'paint', YEL if dw > 1.2 else trim); [R.box((e * (dw / 2 + .10), .12 + i * .24, .0712), (.10, .07, .002), 'paint', BLACK, 0, rot=RZ(0)) for i in range(int(dh / .24)) if dw > 1.2]
    R.box((0, dh + .035, -T / 2 + .03), (dw + .14, .07, T + .06), 'steel', r=.006, seg=1); R.box((0, -.012, -T / 2), (dw, .03, T), 'steel', r=.003, seg=1); bx(R, (0, dh + .12, .045), (dw + .30, .10, .05), 'paint', YEL if dw > 1.2 else trim); R.box((0, dh + .30, .05), (.5, .10, .07), 'plastic', DARK, .008); R.box((0, dh + .30, .088), (.44, .05, .01), 'red', r=.002, seg=1)
    # the leaf, sliding in the wall, drawn shut
    R.piece = 'Door'; R.A['pieces']['Door'] = [0, 0, -.15]; t = door or lo; R.box((0, dh / 2, -.15), (dw + .05, dh - .012, .07), 'paint', t, .008)
    for s in (-1, 1):
        z = -.15 + s * .037; R.box((0, dh * .62, z), (dw * .62, dh * .30, .012), 'paint', tuple(c * 1.25 for c in t), .008, seg=2); R.box((0, dh * .22, z), (dw * .8, dh * .24, .010), 'steel', r=.004, seg=1); R.sign('stripes', (0, dh * .40, z), (0, 0, s), w=dw); bx(R, (dw * .38, dh * .5, z + s * .012), (.045, .30, .03), 'steel', WHITE); [screw(R, (e * dw * .28, y * dh, z + s * .006), (0, 0, s), .012) for e in (-1, 1) for y in (.49, .75)]
    R.piece = ''; R.A.setdefault('slides', []).append(dict(piece='Door', axis='x', c=0, t=-.15, w=dw)); R.A['moves'] = {'Door': f'slides +x by {dw + .02:.2f} m'}
    R.floor(x0, x1, 0, z1); R.floor(-dw / 2 + .02, dw / 2 - .02, -.8, .4); R.A['size'] = [x0, x1, 0, z1, H]
def redline(R, x0, x1, z1, H, dw, gaps=()):
    """what is left when the power goes: a thin red line at the foot of the walls"""
    for a, b in ((x0 + .2, -dw / 2 - .3), (dw / 2 + .3, x1 - .2)): R.lamp((a, .14, .034), (b, .14, .034), (0, 0, 1), .018, 'red', False)
    e = [x0 + .2, *[c for g in sorted(gaps) for c in g], x1 - .2]; [R.lamp((a, .14, z1 - .034), (b, .14, z1 - .034), (0, 0, -1), .018, 'red', False) for a, b in zip(e[::2], e[1::2])]; R.lamp((x0 + .034, .14, .3), (x0 + .034, .14, z1 - .3), (1, 0, 0), .018, 'red', False); R.lamp((x1 - .034, .14, .3), (x1 - .034, .14, z1 - .3), (-1, 0, 0), .018, 'red', False)
def beacon(R, x, y, z): R.lathe((x, y, z), (0, -1, 0), [(.075, -.05), (.075, 0), (.06, .004)], 'paint', DARK, 18); R.lathe((x, y, z), (0, -1, 0), [(.05, 0), (.05, .05), (.036, .08), (0, .088)], 'red', n=16); R.A['beacons'].append([x, y - .1, z])
TICK = [0, '']
def tick(R, name):
    """how heavy each part of the room is"""
    n = sum(len(f) - 2 for f in R.f); print('BUILT part %-10s %6d' % (name, n - TICK[0])); TICK[0] = n
def go(R, slug, x0, x1, z1, H, extra=(), seed=2):
    q = random.Random(seed); eyes = [(q.uniform(x0 + .4, x1 - .4), h, q.uniform(.4, z1 - .4)) for h in (.5, 1.2, 1.66, 1.66, 2.3) for _ in range(20)] + [(0, 1.6, -.4)] + list(extra); q.shuffle(eyes); n = sum(1 for _ in R.A['lamps']); print('LAMPS', n); assert n <= 24, n; bake(R, slug, os.path.abspath(sys.argv[sys.argv.index('--') + 1]), eyes)
