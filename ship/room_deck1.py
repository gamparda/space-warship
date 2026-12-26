"""What the rooms of deck 1 share: linings, pipes, tools, suits. Used by room_hangar, room_airlock, room_suits, room_pods and room_wc1."""
import random
from room_kit import *
NAVY, SLATE, OFFW, YEL, RED, OLIVE, BRASS, TEAL, CREAM = (.035, .065, .20), (.13, .145, .165), (.62, .63, .62), (.80, .48, .03), (.52, .035, .02), (.16, .18, .09), (.55, .36, .12), (.04, .20, .22), (.80, .76, .66)
RN = random.Random(11); X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
def at(x, y, z, yaw=0., pitch=0., roll=0.): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Y') @ Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Z')
class put:                                               # with put(R, at(...)): whatever is built inside stands there
    def __init__(s, R, M): s.R, s.M = R, M
    def __enter__(s): s.o = s.R.M; s.R.M = s.o @ s.M
    def __exit__(s, *a): s.R.M = s.o
def frame(a, b): a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); return a, d, n, L, Matrix((d, Y, n)).transposed()
def bolt(R, p, n, r=.012, h=.009): p, n = V(p), V(n).normalized(); R.lathe(p, n, [(r * 1.5, 0), (r * 1.5, h * .3), (r, h * .3), (r, h), (r * .7, h * 1.15)], 'steel', n=6 if r > .009 else 8)
def dot(R, p, n, r=.007): p, n = V(p), V(n).normalized(); R.lathe(p, n, [(r, 0), (r * .85, .003), (0, .0034)], 'steel', n=8, caps=(False, False))
def panels(R, a, b, bands, holes=(), w=1.2, back='rubber', screws=True, t=.024, gap=.012, top=None):
    """bands: (from, to, paint, material); holes: (from, to, low, high) along the wall"""
    A, d, n, L, rot = frame(a, b); k = max(1, round(L / w)); p = L / k; hi = top or max(q[1] for q in bands); R.wall(a, b, min(q[0] for q in bands), hi, back, BLACK, holes)
    for i in range(k):
        for y0, y1, tint, mat in bands:
            seg = [(i * p + gap / 2, (i + 1) * p - gap / 2)]
            for h in holes:
                if y0 < h[3] - .01 and y1 > h[2] + .01: seg = [q for s_ in seg for q in ((s_[0], min(s_[1], h[0] - .06)), (max(s_[0], h[1] + .06), s_[1])) if q[1] - q[0] > .05]
            for h in holes:                                  # what a band has left above or below a window that reaches into it
                e0, e1 = max(i * p + gap / 2, h[0] - .06), min((i + 1) * p - gap / 2, h[1] + .06)
                for z0, z1 in ((h[3] + .06, y1), (y0, h[2] - .06)):
                    if h[2] > .3 and y0 < h[3] - .01 and y1 > h[2] + .01 and z1 - z0 > .08 and e1 - e0 > .08: R.box(A + d * (e0 + e1) / 2 + Y * (z0 + z1) / 2 + n * t / 2, (e1 - e0, z1 - z0 - gap, t), mat, tint, .006, rot)
            for s0, s1 in seg:
                f = RN.uniform(.93, 1.05); R.box(A + d * (s0 + s1) / 2 + Y * (y0 + y1) / 2 + n * t / 2, (s1 - s0, y1 - y0 - gap, t), mat, tuple(q * f for q in tint), .006, rot)
                if screws and y1 - y0 > .4 and s1 - s0 > .4: [dot(R, A + d * x + Y * y + n * t, n) for x in (s0 + .05, s1 - .05) for y in (y0 + .06, y1 - .06)]
def rail_strip(R, a, b, y, h, tint, mat='paint', holes=(), t=.022):
    A, d, n, L, rot = frame(a, b); seg = [(0, L)]
    for h_ in holes:
        if h_[2] < y < h_[3]: seg = [q for s_ in seg for q in ((s_[0], min(s_[1], h_[0] - .06)), (max(s_[0], h_[1] + .06), s_[1])) if q[1] - q[0] > .05]
    for s0, s1 in seg: R.box(A + d * (s0 + s1) / 2 + Y * y + n * t / 2, (s1 - s0, h, t), mat, tint, .004, rot)
def rib(R, x, z, n, h, tint=DARK, w=.22, d=.16, y0=0.):
    """an upright frame of the hull against a wall that faces n"""
    n = V(n); t = Y.cross(n); rot = Matrix((t, Y, n)).transposed(); c = V((x, y0 + h / 2, z)); R.box(c + n * d / 2, (w * .34, h, d), 'paint', tint, .006, rot); R.box(c + n * (d - .012), (w, h, .024), 'paint', tint, .006, rot); R.box(c + n * .012, (w, h, .024), 'paint', tint, .006, rot)
    [bolt(R, c + n * d + t * q * w * .32 + Y * (y - h / 2), n, .010) for q in (-1, 1) for y in (.15, h * .33, h * .66, h - .15)]
def beam(R, a, b, tint=DARK, w=.22, d=.22):
    """a frame overhead: I shaped"""
    a, b = V(a), V(b); u = (b - a).normalized(); s_ = u.cross(Y).normalized(); rot = Matrix((u, Y, -s_)).transposed(); L = (b - a).length; c = (a + b) / 2; R.box(c, (L, d, w * .16), 'paint', tint, .006, rot)
    for q in (-1, 1): R.box(c + Y * q * d / 2, (L, .022, w), 'paint', tint, .006, rot)
    n = max(2, int(L / .9)); [bolt(R, a + u * L * (i + .5) / n + s_ * q * w * .33 - Y * (d / 2 + .011), -Y, .009) for i in range(n) for q in (-1, 1)]
def run(R, pts, r, tint=WHITE, mat='paint', hold=1.6, n=16, flange=0., up=None, bend=None):
    """a pipe with its clamps and flanges"""
    R.pipe(pts, r, mat, tint, n=n, bend=bend or r * 3.2)
    for a, b in zip(pts, pts[1:]):
        a, b = V(a), V(b); L = (b - a).length; u = (b - a) / max(L, 1e-6); m = int(L / hold)
        for i in range(m): p = a + u * (i + .5) * L / m; R.lathe(p - u * .014, u, [(r + .001, 0), (r + .007, .002), (r + .007, .026), (r + .001, .028)], 'steel', n=n, caps=(False, False)); up and R.box(p + V(up) * (r + .03), tuple(abs(q) for q in (u * .028 + V(up) * .07 + u.cross(V(up)) * .02)), 'steel', r=.002)
        if flange:
            for i in range(int(L / flange)):
                p = a + u * (i + .25) * L / int(L / flange); s_ = u.orthogonal().normalized(); w = u.cross(s_)
                for q in (-.013, .013): R.lathe(p + u * (q - .009), u, [(r, 0), (r * 1.55 + .01, .001), (r * 1.55 + .01, .017), (r, .018)], 'steel', n=n + 4, caps=(False, False))
                for j in range(6): t = j * pi / 3; R.cyl(p + (s_ * math.cos(t) + w * math.sin(t)) * (r * 1.28 + .006) - u * .036, p + (s_ * math.cos(t) + w * math.sin(t)) * (r * 1.28 + .006) + u * .036, .006, 'steel', n=6, e=.001)
def valve(R, p, n, r=.09, tint=RED, stem=.12):
    p, n = V(p), V(n).normalized(); u = n.orthogonal().normalized(); w = n.cross(u); R.lathe(p, n, [(.03, -.02), (.03, .03), (.020, .034), (.020, stem * .5), (.009, stem * .55), (.009, stem + .015)], 'steel', n=14); c = p + n * stem; R.pipe([c + (u * math.cos(t) + w * math.sin(t)) * r for t in (i * pi / 12 for i in range(25))], r * .11, 'paint', tint, n=8, bend=.002, k=1, caps=False); [R.pipe([c, c + (u * math.cos(t) + w * math.sin(t)) * r], r * .085, 'paint', tint, n=6) for t in (0, 2.094, 4.189)]
def gauge(R, p, n, r=.05):
    p, n = V(p), V(n).normalized(); R.lathe(p, n, [(r, 0), (r, .035), (r * .86, .038), (r * .84, .030), (0, .030)], 'steel', n=22, caps=(True, False)); R.lathe(p + n * .0305, n, [(r * .83, 0), (0, .0003)], 'plastic', (.9, .9, .86), 22, caps=(False, False)); u = Y if abs(n.y) < .8 else X; w = n.cross(u); a = RN.uniform(-1.9, 1.6); e = u * math.cos(a) + w * math.sin(a); s_ = n.cross(e); o = p + n * .032; R.add([o - s_ * .003, o + s_ * .003, o + e * r * .72], [[0, 1, 2]], 'paint', RED, smooth=False)
    for i in range(9): t = -2.2 + i * .55; e = u * math.cos(t) + w * math.sin(t); s_ = n.cross(e); o = p + n * .0318 + e * r * .62; R.add([o - s_ * .0015, o + s_ * .0015, o + s_ * .0015 + e * r * .14, o - s_ * .0015 + e * r * .14], [[0, 1, 2, 3]], 'plastic', BLACK, smooth=False)
def jbox(R, p, n, w=.28, h=.36, d=.12, tint=GREY, lights=3, glands=3):
    """junction box: lid, screws, lamps, cables going in from below"""
    p, n = V(p), V(n).normalized(); t = Y.cross(n); rot = Matrix((t, Y, n)).transposed(); R.box(p + n * d / 2, (w, h, d), 'paint', tint, .010, rot); R.box(p + n * (d + .005), (w - .03, h - .03, .012), 'paint', tint, .005, rot); [dot(R, p + n * (d + .011) + t * x * (w / 2 - .03) + Y * y * (h / 2 - .03), n) for x in (-1, 1) for y in (-1, 1)]
    for i in range(lights): c = p + n * (d + .010) + t * (i - (lights - 1) / 2) * .045 + Y * h * .28; R.lathe(c, n, [(.013, 0), (.013, .006), (.010, .008)], 'steel', n=12); R.lathe(c + n * .006, n, [(.009, 0), (.008, .006), (0, .009)], ('glow', 'red', 'glow')[i % 3], n=10, caps=(False, False))
    R.box(p + n * (d + .02) - Y * h * .12, (.018, .07, .03), 'plastic', BLACK, .004, rot)
    return [p + n * d * .5 + t * (i - (glands - 1) / 2) * .055 - Y * h / 2 for i in range(glands)]
def cable(R, a, b, sag=.15, r=.008, tint=WHITE, mat='rubber', n=8, k=12):
    a, b = V(a), V(b); R.pipe([a + (b - a) * t - Y * sag * 4 * t * (1 - t) for t in (i / k for i in range(k + 1))], r, mat, tint, n=n, bend=.02, k=2)
def coil(R, c, ax, r, tube, turns, tint=WHITE, mat='rubber', pitch=None, n=8):
    c, ax = V(c), V(ax).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); q = pitch or tube * 2.05; m = int(turns * 18); R.pipe([c + (u * math.cos(t) + w * math.sin(t)) * (r + .004 * math.sin(t * .37)) + ax * q * t / 2 / pi for t in (i * 2 * pi / 18 for i in range(m + 1))], tube, mat, tint, n=n, bend=.004, k=1)
def hazard(R, a, b, y, n=None, up=False):
    """the warning stripes along a line; on the floor unless n is given"""
    a, b = V((a[0], y, a[1])), V((b[0], y, b[1])); L = (b - a).length; u = (b - a) / L; k = max(1, round(L / 1.35))
    for i in range(k): R.sign('stripes', a + u * L * (i + .5) / k, n or (0, 1, 0), (0, 1, 0) if n else Y.cross(u), w=L / k * .999, lift=.002)
def grating(R, x0, x1, z0, z1, y, p=.045, tint=GREY, h=.03):
    """bars to walk on, with dark under them"""
    for i in range(int((x1 - x0) / p) + 1): R.box((x0 + i * p, y - h / 2, (z0 + z1) / 2), (.006, h, z1 - z0), 'steel', tint, 0)
    for i in range(int((z1 - z0) / .30) + 1): R.box(((x0 + x1) / 2, y - h * .3, z0 + i * (z1 - z0) / int((z1 - z0) / .30)), (x1 - x0, h * .5, .008), 'steel', tint, 0)
    for z in (z0, z1): R.box(((x0 + x1) / 2, y - h / 2, z), (x1 - x0 + .02, h + .01, .02), 'steel', r=.002)
def rails(R, pts, h=1.08, every=1.3, tint=YEL, kick=True):
    """guard rail with knee rail and kick plate"""
    P = [V(p) for p in pts]; R.pipe([p + Y * h for p in P], .021, 'paint', tint, n=12, bend=.05); R.pipe([p + Y * h * .54 for p in P], .015, 'paint', tint, n=10, bend=.05)
    for i, (a, b) in enumerate(zip(P, P[1:])):
        L = (b - a).length; k = max(1, round(L / every))
        for j in range(k + (i == len(P) - 2)): p = a + (b - a) * j / k; R.cyl(p, p + Y * h, .020, 'paint', tint, n=12); R.box(p + Y * .006, (.09, .012, .09), 'steel', r=.003); [bolt(R, p + V((x, .012, z)), Y, .006, .006) for x in (-.032, .032) for z in (-.032, .032)]
        if kick: u = (b - a) / L; s_ = u.cross(Y).normalized(); v_ = s_.cross(u); R.box((a + b) / 2 + v_ * .06, (L, .10, .006), 'paint', tint, .001, Matrix((u, v_, -s_)).transposed())
def ladder(R, a, h, n, w=.42, tint=YEL):
    a, n = V(a), V(n); t = Y.cross(n)
    for q in (-1, 1): R.box(a + t * q * w / 2 + Y * h / 2 + n * .15, tuple(abs(c) for c in (t * .02 + Y * h + n * .055)), 'paint', tint, .004); [R.box(a + t * q * w / 2 + Y * y + n * .07, tuple(abs(c) for c in (t * .015 + Y * .04 + n * .14)), 'steel', r=.003) for y in (.3, h * .5, h - .3)]
    for i in range(int(h / .28)): R.cyl(a - t * w / 2 + Y * (.2 + i * .28) + n * .15, a + t * w / 2 + Y * (.2 + i * .28) + n * .15, .012, 'steel', n=10)
def extinguisher(R, p, n):
    p, n = V(p), V(n); c = p + n * .10; R.lathe(c, Y, [(.072, 0), (.076, .006), (.076, .42), (.06, .47), (.022, .50), (.022, .53)], 'paint', RED, 24); R.box(c + Y * .555, (.04, .05, .04), 'steel', r=.006); t = Y.cross(n); R.pipe([c + Y * .55 + t * .02, c + Y * .54 + t * .09, c + Y * .20 + t * .095], .009, 'rubber', n=8, bend=.05); R.box(c + Y * .60, tuple(abs(q) for q in (t * .02 + n * .12 + Y * .012)), 'paint', RED, .004)
    gauge(R, c + Y * .555 + n * .02, n, .018); [R.lathe(c + Y * y, Y, [(.0765, 0), (.080, .001), (.080, .022), (.0765, .023)], 'steel', n=24, caps=(False, False)) for y in (.12, .36)]; R.box(p + n * .012 + Y * .25, tuple(abs(q) for q in (t * .10 + Y * .40 + n * .024)), 'steel', r=.004); R.box(c + n * .0755 + Y * .26, tuple(abs(q) for q in (t * .07 + Y * .11 + n * .004)), 'cloth', CREAM, .001)
def bottle(R, p, r=.115, h=1.35, tint=TEAL, valve_=True):
    p = V(p); R.lathe(p, Y, [(r * .8, 0), (r, .02), (r, h - r * 1.1), (r * .92, h - r * .65), (r * .62, h - r * .2), (r * .30, h), (r * .30, h + .03)], 'paint', tint, 26); R.lathe(p + Y * (h - r * 1.5), Y, [(r + .001, 0), (r + .001, .07)], 'paint', (.8, .8, .76), 26, caps=(False, False))
    if valve_: R.box(p + Y * (h + .06), (.045, .07, .045), 'steel', r=.008); R.lathe(p + Y * (h + .095), Y, [(.008, 0), (.008, .02), (.028, .021), (.028, .036), (.02, .04)], 'paint', RED, 12); R.cyl(p + Y * (h + .055) + X * .02, p + Y * (h + .055) + X * .055, .012, 'steel', n=10)
def crate(R, p, s=(.8, .5, .6), tint=OLIVE, yaw=0., lid=True):
    """transport box with corners, latches and handles"""
    with put(R, at(*p, yaw)):
        w, h, d = s; R.box((0, h / 2, 0), (w - .02, h - .02, d - .02), 'plastic', tint, .012)
        for x in (-1, 1):
            for z in (-1, 1): R.box((x * (w / 2 - .02), h / 2, z * (d / 2 - .02)), (.055, h, .055), 'plastic', tuple(q * .55 for q in tint), .010)
        for y in (.03, h - .03, h - .11): R.box((0, y, 0), (w, .035, d), 'plastic', tuple(q * .75 for q in tint), .008)
        for z in (-1, 1): [R.box((x * w * .28, h - .085, z * (d / 2 + .006)), (.05, .09, .016), 'steel', r=.004) for x in (-1, 1)]; [R.box((x * w * .12, h * .45, z * (d / 2 - .004)), (.012, h * .5, .014), 'plastic', tuple(q * .7 for q in tint), .003) for x in (-1, 0, 1)]
        for x in (-1, 1): R.pipe([(x * (w / 2 - .01), h * .6, -.07), (x * (w / 2 + .03), h * .6, -.07), (x * (w / 2 + .03), h * .6, .07), (x * (w / 2 - .01), h * .6, .07)], .008, 'rubber', n=8, bend=.02)
        R.box((-w * .22, h * .32, d / 2 - .004), (.18, .12, .010), 'cloth', CREAM, .001)
def toolbox(R, p, yaw=0., tint=RED, open_=False):
    with put(R, at(*p, yaw)):
        R.box((0, .10, 0), (.48, .20, .22), 'paint', tint, .008)
        if open_:
            with put(R, at(0, .20, -.11, 0, -70)): R.box((0, .03, .11), (.48, .05, .22), 'paint', tint, .008)
            R.box((0, .195, .0), (.45, .012, .19), 'rubber', BLACK, .002)
            for i in range(6): x = -.18 + i * .07; R.cyl((x, .21, -.07), (x, .21, .02), .006, 'steel', n=8); R.cyl((x, .21, .02), (x, .21, .085), .012, 'plastic', (RED, YEL, NAVY)[i % 3], n=10)
        else: R.box((0, .222, 0), (.48, .045, .22), 'paint', tint, .012); R.pipe([(-.10, .24, 0), (-.10, .29, 0), (.10, .29, 0), (.10, .24, 0)], .009, 'steel', n=10, bend=.025); [R.box((x, .19, .113), (.04, .07, .012), 'steel', r=.003) for x in (-.15, .15)]
def spanner(R, p, yaw=0., L=.24): 
    with put(R, at(*p, yaw)): R.box((0, .006, 0), (L, .010, .022), 'steel', r=.003); R.lathe((L / 2, .001, 0), Y, [(.024, 0), (.024, .010)], 'steel', n=6); R.lathe((-L / 2, .001, 0), Y, [(.020, 0), (.020, .010)], 'steel', n=8)
def mug(R, p, tint=(.75, .72, .62)):
    x, y, z = p; R.lathe(p, Y, [(.032, 0), (.036, .003), (.039, .090), (.036, .092), (.034, .01), (0, .008)], 'ceramic', tint, 22, caps=(True, False)); R.pipe([(x + .037, y + .075, z), (x + .064, y + .073, z), (x + .062, y + .028, z), (x + .035, y + .024, z)], .005, 'ceramic', tint, n=8, bend=.018); R.lathe((x, y + .07, z), Y, [(.0365, 0), (0, .001)], 'water', (.3, .15, .06), 18, caps=(False, False))
def folded(R, c, yaw, tint, w=.34, d=.26, n=4, h=.014):
    with put(R, at(*c, yaw)): [R.box((RN.uniform(-.004, .004), h * (i + .5), RN.uniform(-.004, .004)), (w - i * .004, h * .97, d - i * .003), 'cloth', tint, h * .46, seg=3) for i in range(n)]
def surround(R, axis, c, t0, t1, w=1.0, h=2.1, tint=NAVY):
    """steel lining of a door hole and a painted frame round it; t0..t1: through the wall"""
    m, L = (t0 + t1) / 2, abs(t1 - t0) + .05; S = (lambda a, y, b: (a, y, b)) if axis == 'x' else (lambda a, y, b: (b, y, a)); P = lambda a, y, b: V(S(c + a, y, b))
    for q in (-1, 1): R.box(P(q * (w / 2 + .03), h / 2, m), S(.06, h, L), 'steel', r=.006); R.box(P(q * (w / 2 + .11), h / 2 + .05, t1 + .02), S(.12, h + .16, .05), 'paint', tint, .008); [bolt(R, P(q * (w / 2 + .11), y, t1 + (.045 if t1 >= t0 else -.045)), S(0, 0, 1 if t1 >= t0 else -1), .010) for y in (.15, .75, 1.35, 1.95)]
    R.box(P(0, h + .03, m), S(w + .12, .06, L), 'steel', r=.006); R.box(P(0, h + .11, t1 + .02), S(w + .34, .12, .05), 'paint', tint, .008); R.box(P(0, -.012, m), S(w, .03, L), 'steel', r=.003)
def leaf(R, name, axis, c, t, w, h, tint, band=NAVY, window=True):
    """the entrance's sliding leaf, drawn shut"""
    R.piece = name; R.A['pieces'][name] = [c, 0, t] if axis == 'x' else [t, 0, c]; S = (lambda a, y, b: (a, y, b)) if axis == 'x' else (lambda a, y, b: (b, y, a)); P = lambda a, y, b: V(S(c + a, y, t + b)); R.box(P(0, h / 2, 0), S(w + .05, h - .012, .05), 'paint', tint, .008)
    for q in (-1, 1):
        R.box(P(0, .16, q * .026), S(w - .06, .24, .004), 'steel', r=.001); R.box(P(0, .98, q * .0262), S(w + .05, .10, .0015), 'paint', band, 0); R.box(P(w * .36, 1.05, q * .036), S(.05, .22, .022), 'steel', r=.006)
        if window: R.box(P(0, 1.42, q * .027), S(.34, .52, .006), 'steel', r=.002); R.box(P(0, 1.42, q * .0285), S(.29, .47, .006), 'plastic', (.05, .07, .09), .002)
    R.piece = ''; R.A.setdefault('moves', []).append(dict(piece=name, slide=axis, by=w + .02, what='entrance door'))
def beacon(R, p, n=(0, -1, 0)):
    p, n = V(p), V(n); R.lathe(p, n, [(.07, -.02), (.07, .03), (.055, .034)], 'paint', DARK, 22); R.lathe(p + n * .034, n, [(.048, 0), (.048, .05), (.036, .075), (0, .082)], 'red', n=18, caps=(False, False)); [R.pipe([p + n * .03 + e * .06, p + n * .12 + e * .058, p + n * .125], .004, 'steel', n=6, bend=.03) for e in ((X, Z, -X, -Z) if abs(n.y) > .5 else (Y, -Y, Y.cross(n), -Y.cross(n)))]; R.A['beacons'].append([round(q, 3) for q in p + n * .12])
def ring(c, rx, rz, n=18, sq=2.3): return [(c[0] + rx * abs(math.cos(t)) ** (2 / sq) * math.copysign(1, math.cos(t)), c[1], c[2] + rz * abs(math.sin(t)) ** (2 / sq) * math.copysign(1, math.sin(t))) for t in (-i * 2 * pi / n for i in range(n))][::-1]
def limb(R, pts, mat, tint, folds=(), k=5, n=18):
    L = []
    for a, b in zip(pts, pts[1:]):
        for i in range(k): q = [p + (r - p) * i / k for p, r in zip(a, b)]; f = sum(math.exp(-((q[1] - y) / w) ** 2) * math.sin((q[1] - y) * 150) for y, w in folds) * .006; L.append(ring(q[:3], q[3] + f, q[4] + f, n))
    L.append(ring(pts[-1][:3], *pts[-1][3:], n)); R.loft([r[::-1] for r in L], mat, tint)
def helmet(R, c=(0, 0, 0), shell=(.90, .88, .82), visor=(.42, .20, .04), stripe=None):
    """faces +x, neck at c"""
    x, y, z = c; R.lathe(c, Y, [(.115, 0), (.128, .006), (.128, .034), (.115, .042)], 'steel', n=30); R.loft([ring((x - .004 - .006 * k, y + .19 + k * .172, z), a, b, 26, 2.1) for k, a, b in ((-.92, .11, .112), (-.6, .142, .142), (-.2, .162, .158), (.2, .166, .160), (.5, .152, .148), (.74, .120, .116), (.9, .078, .076), (.98, .036, .035))], 'plastic', shell); g = []
    for i in range(11): e = -.62 + i * .118; r = []; [r.append((x - .004 + (.168 + .008 * q) * math.cos(e) * math.cos(a), y + .205 + .165 * math.sin(e), z - (.168 + .008 * q) * math.cos(e) * math.sin(a))) for a, q in ((a, max(0, 1 - (abs(a) / 1.18) ** 4) ** .5 * max(0, 1 - (abs(e + .03) / .66) ** 4) ** .5) for a in ((j / 16 - .5) * 2.25 for j in range(17)))]; g.append(r)
    R.add([p for r in g for p in r], [[i * 17 + j, i * 17 + j + 1, (i + 1) * 17 + j + 1, (i + 1) * 17 + j] for i in range(10) for j in range(16)], 'ceramic', visor); E_ = [g[0][j] for j in range(17)] + [g[i][16] for i in range(1, 11)] + [g[10][j] for j in range(15, -1, -1)] + [g[i][0] for i in range(9, -1, -1)]; R.pipe(E_, .006, 'rubber', n=6, bend=.01, k=1)
    for q in (-1, 1): R.lathe((x - .02, y + .19, z + q * .148), (0, 0, q), [(.042, 0), (.044, .006), (.038, .022), (.018, .026)], 'plastic', GREY, 18); R.box((x + .03, y + .32, z + q * .118), (.06, .026, .03), 'plastic', DARK, .006); R.box((x + .061, y + .32, z + q * .118), (.003, .016, .02), 'glow', r=0)
    if stripe: R.box((x - .01, y + .357, z), (.20, .008, .035), 'paint', stripe, .003)
def suit(R, tint=(.90, .88, .80), band=NAVY, head=True, legs=True):
    """a pressure suit hanging in its frame: faces +x, soles at 0, 1.95 high with its helmet"""
    P_ = (.27, .28, .30); s = 1.06; limb(R, [(-.005, 1.52, 0, .085, .095), (-.01, 1.46, 0, .125, .195), (-.01, 1.33, 0, .160, .220), (0, 1.17, 0, .150, .195), (0, 1.04, 0, .145, .185), (-.005, .92, 0, .150, .200), (-.005, .85, 0, .125, .18)], 'cloth', tint, ((1.10, .06), (.92, .04))); R.box((.150, 1.32, 0), (.06, .20, .28), 'plastic', P_, .018, seg=3); R.box((.184, 1.31, .06), (.014, .085, .10), 'plastic', BLACK, .005); R.box((.1915, 1.33, .06), (.002, .012, .06), 'glow', r=0); [R.lathe((.18, 1.25 + i * .05, -.07), X, [(.014, 0), (.014, .012), (.008, .014), (.008, .03)], 'steel', n=12) for i in range(3)]
    R.box((-.225, 1.26, 0), (.19, .56, .38), 'plastic', (.72, .71, .67), .035, seg=3); [R.pipe([(-.18, 1.50, q * .12), (-.05, 1.565, q * .15), (.08, 1.50, q * .12), (.15, 1.38, q * .11)], .015, 'rubber', n=10, bend=.06) for q in (-1, 1)]; R.box((0, 1.0, 0), (.305, .06, .405), 'rubber', r=.016, seg=3); R.box((.155, 1.0, 0), (.014, .055, .075), 'steel', r=.005)
    if head: helmet(R, (-.005, 1.535, 0), stripe=band)
    else: R.lathe((-.005, 1.52, 0), Y, [(.115, 0), (.130, .006), (.130, .034), (.118, .042), (.108, .040), (.100, -.02), (0, -.05)], 'steel', n=30, caps=(False, False))
    for q in (-1, 1):
        limb(R, [(-.005, .93, q * .09, .115, .095), (0, .78, q * .105, .108, .098), (.006, .60, q * .11, .090, .085), (.012, .49, q * .112, .076, .074), (.0, .38, q * .113, .078, .076), (-.006, .26, q * .114, .072, .070), (-.004, .16, q * .115, .060, .060)], 'cloth', tint, ((.49, .06), (.24, .05), (.78, .05))); R.box((.080, .49, q * .112), (.05, .16, .13), 'plastic', P_, .018, seg=3); R.lathe((-.004, .23, q * .114), Y, [(.074, 0), (.080, .004), (.080, .026), (.074, .03)], 'steel', n=20); limb(R, [(-.004, .235, q * .115, .072, .070), (-.004, .12, q * .115, .066, .062), (0, .08, q * .116, .082, .060)], 'rubber', (2.2, 2.2, 2.2), k=2)
        R.loft([ring((.045, y, q * .118), a, b, 22, 2.8) for y, a, b in ((0, .155, .060), (.024, .160, .064), (.034, .155, .060), (.075, .132, .055), (.115, .085, .05))], 'rubber', (2.0, 2.0, 2.0)); limb(R, [(-.01, 1.475, q * .19, .070, .058), (-.01, 1.43, q * .245, .080, .066), (-.012, 1.30, q * .275, .068, .063), (-.004, 1.12, q * .292, .060, .056), (.022, 1.0, q * .296, .056, .052), (.05, .88, q * .292, .048, .046)], 'cloth', tint, ((1.12, .06), (.92, .04), (1.36, .05)))
        R.box((-.012, 1.36, q * .345), (.09, .07, .006), 'paint', band, .002); R.lathe((.048, .905, q * .292), (-.25, 1, 0), [(.050, -.014), (.056, -.010), (.056, .010), (.050, .014)], 'steel', n=18); limb(R, [(.050, .895, q * .292, .048, .044), (.062, .845, q * .290, .046, .038), (.075, .79, q * .287, .050, .026)], 'rubber', (2.0, 2.0, 2.0), k=2, n=14)
        for k in range(4): x = .046 + k * .021; R.pipe([(x, .80, q * .288), (x + .006, .745, q * .285), (x + .004, .70, q * .262)], .0115, 'rubber', (2.0, 2.0, 2.0), n=7, bend=.03, k=3)
def finish(R, slug, eyes, extra=(), seed=2):
    """eyes: (x0, x1, z0, z1, floor, how many) boxes a head can be in"""
    import sys; g = np.random.default_rng(seed); E_ = [(g.uniform(a, b), y + h, g.uniform(c, d)) for a, b, c, d, y, k in eyes for h in (.4, 1.1, 1.66, 2.2) for _ in range(k)] + list(extra); g.shuffle(E_); bake(R, slug, os.path.abspath(sys.argv[sys.argv.index('--') + 1]), E_)
