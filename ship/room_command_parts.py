"""Furniture and fittings shared by the command rooms (ready, briefing, navcomp, comms, servers). A local frame stands on the floor: +z is the front, y up."""
import os, random
from room_kit import *
LOOK = bool(os.environ.get('LOOK')); LEATHER, WOOD, WOOD2, NAVY, BRASS = (.50, .185, .07), (.30, .135, .055), (.19, .08, .034), (.035, .055, .10), (1.35, .95, .45)
def at(x, y, z, yaw=0.): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Y')
class Put:
    """with Put(R, x, y, z, yaw): things stand in that frame"""
    def __init__(s, R, x, y, z, yaw=0.): s.R, s.T = R, at(x, y, z, yaw)
    def __enter__(s): s.old = s.R.M; s.R.M = s.old @ s.T
    def __exit__(s, *a): s.R.M = s.old
def block(R, x0, x1, z0, z1):                            # in the local frame, turned by quarter turns
    P = [R.M @ V((x, 0, z)) for x in (x0, x1) for z in (z0, z1)]; R.block(min(p.x for p in P), max(p.x for p in P), min(p.z for p in P), max(p.z for p in P))
def post(R, x, z, r): p = R.M @ V((x, 0, z)); R.A['posts'].append([round(p.x, 3), round(p.z, 3), r])
def screw(R, p, n, r=.006): p, n = V(p), V(n); R.cyl(p, p + n * .003, r, 'steel', n=8, e=.001)
def cable(R, a, b, sag=.1, r=.005, tint=BLACK, mat='rubber', k=9, n=7): a, b = V(a), V(b); R.pipe([a.lerp(b, i / k) - V((0, sag * 4 * (i / k) * (1 - i / k), 0)) for i in range(k + 1)], r, mat, tint, n=n, bend=.002, k=1)
def rotto(n, up=(0, 1, 0)): n = V(n).normalized(); r = V(up).cross(n).normalized(); u = n.cross(r); return Matrix((r, u, n)).transposed()
def line(R, pts, n, w=.004, mat='glow', tint=WHITE):       # a drawn line lying on a face
    n = V(n).normalized()
    for a, b in zip(pts, pts[1:]): a, b = V(a), V(b); s_ = (b - a).normalized().cross(n) * w / 2; R.quad(a - s_, b - s_, b + s_, a + s_, mat, tint)
def scr(R, p, n, w, h, kind, up=(0, 1, 0), seed=0):
    """a live screen; lights the room with its own glow, and in photographs shows a drawn picture"""
    T = R.M; q = T @ V(p); m = T.to_3x3() @ V(n); u = T.to_3x3() @ V(up); R.M = Matrix.Identity(4); R.screen(q, m, w, h, kind, u); m = m.normalized(); r = u.cross(m).normalized(); u = m.cross(r); P = lambda a, b, k=.0056: q + r * a * w / 2 + u * b * h / 2 + m * k
    if not LOOK: R.quad(P(-.98, -.98), P(.98, -.98), P(.98, .98), P(-.98, .98), 'glow')
    else:
        R.quad(P(-.98, -.98), P(.98, -.98), P(.98, .98), P(-.98, .98), 'plastic', (.012, .06, .09)); g = random.Random(seed + int(q.x * 97 + q.z * 31)); L = lambda pts, t=.003: line(R, [P(a, b, .0061) for a, b in pts], m, t)
        L([(-.94, .8), (.94, .8)], .002); L([(-.9, .88), (-.4, .88)], h * .035)
        if kind in ('tac', 'eye'):
            for k in (.25, .5, .72): L([(math.cos(t) * k * h / w, math.sin(t) * k - .08) for t in (i * pi / 20 for i in range(41))], .0022)
            L([(-.72 * h / w, -.08), (.72 * h / w, -.08)], .0015); L([(0, -.8), (0, .64)], .0015)
        elif kind == 'log': [L([(-.9, .68 - i * .13), (-.9 + g.uniform(.5, 1.7), .68 - i * .13)], h * .028) for i in range(12)]
        else:
            for i in range(7): y = .62 - i * .21; L([(-.9, y), (-.55, y)], h * .025); L([(-.45, y), (-.45 + g.uniform(.2, 1.3), y)], h * .05)
    R.M = T
def wave(R, p, n, w, h, seed, up=(0, 1, 0), rows=1):         # an instrument whose trace never changes much: drawn, not live
    p, n = V(p), V(n).normalized(); M_ = rotto(n, up); r, u = M_.col[0], M_.col[1]; R.box(p - n * .015, (w + .05, h + .05, .05), 'plastic', DARK, .006, M_); R.quad(*[p + r * a * w / 2 + u * b * h / 2 + n * .0104 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'plastic', (.01, .05, .055)); g = random.Random(seed)
    for i in range(1, 8): line(R, [p + r * w * (i / 8 - .5) - u * h * .48 + n * .0108, p + r * w * (i / 8 - .5) + u * h * .48 + n * .0108], n, .0012, 'plastic', (.05, .22, .22))
    for q in range(rows):
        f, f2, ph = g.uniform(8, 30), g.uniform(40, 90), g.uniform(0, 6); y0 = (q + .5) / rows - .5; line(R, [p + r * w * (t - .5) * .97 + u * h * (y0 + .36 / rows * math.sin(t * f + ph) * math.sin(t * f2) * math.exp(-((t - .5) / .33) ** 2)) + n * .0113 for t in (i / 90 for i in range(91))], n, .0028)
def shell(R, X0, X1, D, H, lo, hi, rail, floor='rubber', floor_t=WHITE, split=.92, dw=1.0, dh=2.1, ceil='panel', step=1.2, wallmat='paint', plain=()):
    """floor, ceiling and four lined walls with the door in the wall z = 0"""
    R.deck(X0, X1, 0, D, 0, floor, tint=floor_t); R.deck(X0, X1, 0, D, H, ceil, up=False); g = random.Random(3)
    for k, (a, b) in enumerate((((X0, 0), (X1, 0)), ((X1, 0), (X1, D)), ((X1, D), (X0, D)), ((X0, D), (X0, 0)))):
        hole = [(-X0 - dw / 2, -X0 + dw / 2, dh)] if k == 0 else []; a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); rot = Matrix((d, V((0, 1, 0)), n)).transposed(); c = max(1, round(L / step)); w = L / c; R.wall((a.x, a.z), (b.x, b.z), 0, H, 'rubber', BLACK, [(h[0], h[1], 0, h[2]) for h in hole])
        for i in range(c):
            for y0, y1, t in ((.12, split, lo), (split + .07, 2.06, hi), (2.09, H - .01, hi)):
                if y1 - y0 < .06: continue
                seg = [(i * w + .005, (i + 1) * w - .005)]
                for h in hole:
                    if y0 < h[2] + .06: seg = [q for s_ in seg for q in ((s_[0], min(s_[1], h[0] - .07)), (max(s_[0], h[1] + .07), s_[1])) if q[1] - q[0] > .05]
                for s0, s1 in seg:
                    R.box(a + d * (s0 + s1) / 2 + V((0, (y0 + y1) / 2, 0)) + n * .012, (s1 - s0, y1 - y0, .024), wallmat, tuple(q * g.uniform(.94, 1.05) for q in t), .005, rot, 1)
                    if y1 - y0 > .5 and s1 - s0 > .4: [screw(R, a + d * x + V((0, y, 0)) + n * .024, n, .007) for x in (s0 + .045, s1 - .045) for y in (y0 + .05, y1 - .05)]
        for s0, s1 in ([(0, L)] if not hole else [(0, hole[0][0] - .07), (hole[0][1] + .07, L)]):
            m = a + d * (s0 + s1) / 2; R.box(m + V((0, split + .035, 0)) + n * .016, (s1 - s0, .06, .028), 'paint' if rail != BRASS else 'steel', rail, .004, rot, 1); R.box(m + V((0, .06, 0)) + n * .012, (s1 - s0, .115, .024), 'steel', r=.003, rot=rot, seg=1)
    for q in (-1, 1): R.box((q * (dw / 2 + .035), dh / 2, -.03), (.07, dh, .16), 'steel', r=.006)
    R.box((0, dh + .035, -.03), (dw + .14, .07, .16), 'steel', r=.006); R.box((0, -.012, -.06), (dw, .03, .16), 'steel', r=.003); R.floor(X0, X1, 0, D); R.floor(-dw / 2, dw / 2, -.4, .1)
    R.box((0, (dh + .08 + H) / 2, .012), (dw + .13, H - dh - .10, .024), wallmat, hi, .005, seg=1)
    R.piece = 'Door'; R.A['pieces']['Door'] = [0, 0, -.06]; R.box((0, dh / 2, -.06), (dw + .05, dh - .012, .05), 'paint', hi, .008)
    for q in (-1, 1): R.box((0, .15, -.06 + q * .026), (dw - .08, .22, .004), 'steel', r=.001); R.box((0, 1.45, -.06 + q * .027), (.32, .48, .006), 'steel', r=.002); R.box((0, 1.45, -.06 + q * .0295), (.27, .43, .005), 'plastic', (.05, .07, .09), .002); R.box((dw * .36, 1.05, -.06 + q * .036), (.05, .22, .022), 'steel', r=.006); R.box((0, split + .035, -.06 + q * .0262), (dw + .05, .06, .0015), 'paint', rail if rail != BRASS else ORANGE, 0)
    R.piece = ''; R.A.setdefault('slides', []).append(dict(piece='Door', axis='x', c=0, t=-.06, w=dw)); R.A.setdefault('moves', []).append('Door: 옆으로 미끄러짐')
    R.box((dw / 2 + .22, 1.18, .035), (.10, .16, .025), 'plastic', DARK, .006); R.box((dw / 2 + .22, 1.21, .049), (.07, .045, .003), 'glow', r=0); [R.box((dw / 2 + .195 + (i % 3) * .025, 1.165 - (i // 3) * .022, .049), (.017, .014, .005), 'plastic', (.5, .5, .5), .002, seg=1) for i in range(9)]
def reds(R, X0, X1, D, dw=1.0, y=.135):                      # what is left when the power goes
    for a, b, n in (((X0 + .2, y, .034), (-dw / 2 - .25, y, .034), (0, 0, 1)), ((dw / 2 + .25, y, .034), (X1 - .2, y, .034), (0, 0, 1)), ((X1 - .034, y, .2), (X1 - .034, y, D - .2), (-1, 0, 0)), ((X0 + .034, y, .2), (X0 + .034, y, D - .2), (1, 0, 0))): R.lamp(a, b, n, .018, 'red', False)
def beacon(R, x, y, z): R.lathe((x, y, z), (0, -1, 0), [(.07, -.06), (.07, 0), (.055, .004)], 'paint', DARK, 22); R.lathe((x, y - .004, z), (0, -1, 0), [(.048, 0), (.048, .05), (.036, .075), (0, .082)], 'red', WHITE, 18); R.A['beacons'].append([x, y - .1, z])
def rib(R, x, D, H, tint=DARK, w=.18, stripe=ORANGE):        # a frame of the ship crossing the room
    R.box((x, H - .06, D / 2), (w, .12, D), 'paint', tint, .012)
    for z, q in ((.05, 1), (D - .05, -1)): R.box((x, H / 2, z), (w, H, .10), 'paint', tint, .012); R.box((x, 1.5, z + q * .0505), (.045, .6, .002), 'paint', stripe, 0); [screw(R, (x + s * w * .36, y, z + q * .05), (0, 0, q), .009) for s in (-1, 1) for y in (.3, .9, 2.0, H - .25)]
def vent(R, c, w, h, n=(0, 0, 1), tint=GREY, k=9):
    M_ = rotto(n); r, u, n = M_.col[0].copy(), M_.col[1].copy(), M_.col[2].copy(); c = V(c); [R.box(c + u * q * (h / 2) + n * .008, (w + .03, .022, .02), 'steel', r=.003, rot=M_, seg=1) for q in (-1, 1)]; [R.box(c + r * q * (w / 2) + n * .008, (.022, h, .02), 'steel', r=.003, rot=M_, seg=1) for q in (-1, 1)]; R.quad(*[c + r * a * w / 2 + u * b * h / 2 + n * .001 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'rubber', (.3, .3, .3))
    for i in range(k): R.box(c + u * h * ((i + .5) / k - .5) + n * .008, (w - .02, h / k * .75, .003), 'paint', tint, 0, M_ @ Matrix.Rotation(-.6, 3, 'X'))
def chair(R, x, z, yaw, tint=LEATHER, mat='plastic', arms=True, high=True, y=0., swivel=True):
    """sits facing +z of its own frame"""
    with Put(R, x, y, z, yaw):
        if swivel:
            for i in range(5):
                t = i * 2 * pi / 5 + .3; d = V((math.cos(t), 0, math.sin(t))); R.loft([[d * r + V((0, h, 0)) + d.cross(V((0, 1, 0))) * a * w + V((0, b * th, 0)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, h, w, th in ((.03, .085, .028, .022), (.30, .072, .017, .012))], 'steel'); c = d * .285
                R.cyl(c + V((0, .075, 0)), c + V((0, .045, 0)), .008, 'steel', n=8); s_ = d.cross(V((0, 1, 0))); [R.cyl(c + V((0, .027, 0)) + s_ * q * .007, c + V((0, .027, 0)) + s_ * q * .024, .026, 'rubber', WHITE, n=12) for q in (-1, 1)]
            R.cyl((0, .07, 0), (0, .26, 0), .026, 'plastic', DARK, n=16); R.cyl((0, .24, 0), (0, .40, 0), .016, 'steel', n=14); R.box((0, .405, 0), (.24, .035, .26), 'steel', r=.008); R.pipe([(.10, .40, .02), (.27, .395, .04), (.29, .39, .05)], .006, 'steel', n=8)
        else:
            for a in (-1, 1): R.pipe([(a * .21, .405, .19), (a * .23, 0.01, .21)], .012, 'steel', n=10); R.pipe([(a * .21, .405, -.19), (a * .23, .01, -.23)], .012, 'steel', n=10)
        sup = lambda y_, a, b, dz=0, e=5.: [(a * abs(math.cos(t)) ** (2 / e) * math.copysign(1, math.cos(t)), y_, dz + b * abs(math.sin(t)) ** (2 / e) * math.copysign(1, math.sin(t))) for t in (i * 2 * pi / 28 for i in range(28))]
        R.loft([sup(.415, .20, .19), sup(.425, .235, .225), sup(.465, .245, .235), sup(.490, .235, .225), sup(.500, .19, .18), sup(.494, .08, .08)], mat, tint)
        th = .75 if high else .45; B_ = []
        for k in range(9):
            v = k / 8; w = (.205 + .03 * math.sin(v * pi)) * (1 - .22 * max(0, v - .65) / .35); yy = .53 + th * v * .97; zz = -.225 - .10 * v + .035 * math.sin(v * pi); e = 1 if 0 < k < 8 else .72; B_.append([(w * e * abs(math.cos(t)) ** .4 * math.copysign(1, math.cos(t)), yy, zz + (.042 if e == 1 else .025) * abs(math.sin(t)) ** .6 * math.copysign(1, math.sin(t))) for t in (i * 2 * pi / 24 for i in range(24))])
        R.loft(B_, mat, tint); R.pipe([(0, .41, -.10), (0, .43, -.29), (0, .72, -.335)], .017, 'steel', n=12, bend=.05)
        for yy in ((.75, 1.0) if high else (.75,)): R.box((0, yy, -.215 - (yy - .53) * .13), (.36, .006, .012), 'rubber', WHITE, .002, seg=1)
        if arms:
            for a in (-1, 1): R.pipe([(a * .17, .415, 0), (a * .285, .42, 0), (a * .285, .655, -.02)], .011, 'steel', n=10, bend=.04); R.box((a * .285, .668, .01), (.055, .028, .27), 'rubber', (1.4, 1.4, 1.4), .011)
        post(R, 0, 0, .24)
def keyboard(R, x, y, z, yaw=0, tint=DARK, k=.30):
    with Put(R, x, y, z, yaw):
        R.box((0, .008, 0), (k + .02, .016, .13), 'plastic', tint, .005, seg=1); n = int(k / .020)
        for j in range(5):
            for i in range(n):
                if j == 4 and 3 < i < n - 4: continue
                R.box((-k / 2 + (i + .5) * k / n, .019, -.047 + j * .022), (.0165, .007, .0175), 'plastic', (.16, .17, .18) if (i + j) % 11 else ORANGE, .002, seg=1)
        R.box((0, .019, -.047 + 4 * .022), (.11, .007, .0175), 'plastic', (.16, .17, .18), .002, seg=1)
def monitor(R, x, y, z, yaw, w=.55, h=.32, kind='sys', seed=0):
    with Put(R, x, y, z, yaw): R.lathe((0, 0, -.06), (0, 1, 0), [(.10, 0), (.10, .008), (.095, .011), (.02, .013)], 'steel', n=26); R.cyl((0, .01, -.075), (0, h * .5 + .09, -.075), .014, 'steel', n=12); R.box((0, h / 2 + .09, -.055), (.10, .10, .03), 'plastic', DARK, .006); scr(R, (0, h / 2 + .10, 0), (0, 0, 1), w, h, kind, seed=seed); cable(R, (.03, h / 2 + .05, -.05), (.07, .01, -.12), .02, .004)
def mug(R, x, y, z, tint=(.35, .55, .62), full=True):
    R.loft([[(x + math.cos(t) * r, y + h, z + math.sin(t) * r) for t in (i * pi / 12 for i in range(24))] for r, h in ((.032, 0), (.036, .003), (.039, .09), (.0365, .091), (.034, .01))], 'ceramic', tint); R.pipe([(x + .037, y + .077, z), (x + .066, y + .074, z), (x + .063, y + .03, z), (x + .036, y + .025, z)], .005, 'ceramic', tint, n=8, bend=.018)
    if full: R.lathe((x, y + .07, z), (0, 1, 0), [(.0358, 0), (.0, .0004)], 'plastic', (.035, .016, .007), 20, caps=(False, False))
def books(R, x, y, z, w, seed=0, lean=True, h=(.19, .27)):    # a row standing on a shelf, backs to +z
    g = random.Random(seed); a = x
    while a < x + w - .05:
        t, hh, d = g.uniform(.018, .05), g.uniform(*h), g.uniform(.14, .19); c = g.choice(((.30, .05, .03), (.04, .10, .16), (.05, .14, .09), (.38, .28, .14), (.10, .09, .09), (.42, .38, .30), (.22, .12, .05))); R.box((a + t / 2, y + hh / 2, z - d / 2), (t - .001, hh, d), 'cloth' if g.random() < .5 else 'plastic', c, .003, seg=1); R.box((a + t / 2, y + hh * .8, z + .0004), (t * .7, .012, .0012), 'steel', BRASS, 0); a += t
        if g.random() < .06: a += .05
def paper(R, x, y, z, yaw=0, n=1, w=.21, d=.297, tint=(1.15, 1.13, 1.05)):
    g = random.Random(int(x * 991 + z * 77))
    for i in range(n):
        with Put(R, x, y + .0006 + i * .0011, z, yaw + (g.uniform(-4, 4) if i else 0)):
            R.box((0, 0, 0), (w, .001, d), 'cloth', tint, 0)
            if i == n - 1: [R.box((-w * .06 + q * .002, .0007, -d * .38 + j * d * .06), (w * (.72 if j % 5 else .4), .0003, .0022), 'plastic', (.12, .12, .13), 0) for j in range(12) for q in (0,)]
def pen(R, x, y, z, yaw=30, tint=NAVY):
    with Put(R, x, y + .005, z, yaw): R.cyl((-.065, 0, 0), (.055, 0, 0), .0045, 'plastic', tint, n=8); R.cyl((.055, 0, 0), (.068, 0, 0), .0045, 'steel', n=8, r1=.001)
def folder(R, x, y, z, yaw=0, tint=(.30, .05, .03), t=.012):
    with Put(R, x, y + t / 2, z, yaw): R.box((0, 0, 0), (.24, t, .32), 'plastic', tint, .002, seg=1); R.box((.004, 0, .003), (.235, t * .7, .318), 'cloth', (1.1, 1.08, 1.0), 0); R.box((0, t / 2 + .0006, -.07), (.13, .001, .06), 'cloth', WHITE, 0)
def headset(R, x, y, z, yaw=0, tint=DARK, lying=True):
    with Put(R, x, y, z, yaw):
        if lying: R.M = R.M @ Matrix.Translation((0, .035, 0)) @ Matrix.Rotation(-pi / 2 + .12, 4, 'X')
        R.pipe([(math.cos(t) * .078, math.sin(t) * .095, 0) for t in (i * pi / 14 for i in range(15))], .006, 'steel', n=8, bend=.004, k=1); R.pipe([(math.cos(t) * .080, math.sin(t) * .100 + .004, 0) for t in (.7 + i * 1.74 / 8 for i in range(9))], .013, 'rubber', WHITE, n=8, bend=.004, k=1)
        for q in (-1, 1): R.lathe((q * .092, -.012, 0), (-q, 0, 0), [(.026, 0), (.034, .004), (.036, .018)], 'plastic', tint, 20); R.lathe((q * .074, -.012, 0), (-q, 0, 0), [(.034, 0), (.037, .008), (.030, .019), (.018, .012)], 'rubber', (1.5, 1.4, 1.3), 20)
        R.pipe([(.092, -.02, .01), (.088, -.075, .055), (.04, -.09, .085)], .003, 'steel', n=6, bend=.03); R.lathe((.04, -.09, .085), (-1, 0, .2), [(.008, 0), (.009, .004), (.009, .018), (.005, .022)], 'rubber', WHITE, 10)
def ext(R, x, z, n=(-1, 0)):                                  # extinguisher on a bracket; n: away from the wall
    R.lathe((x, .52, z), (0, 1, 0), [(.066, 0), (.070, .006), (.070, .40), (.055, .45), (.02, .475), (.02, .50)], 'paint', (.60, .05, .025), 22); R.box((x, 1.045, z), (.03, .045, .055), 'steel', r=.005); R.box((x, 1.08, z + .02), (.02, .012, .11), 'steel', r=.003); R.pipe([(x, 1.03, z + .03), (x, 1.01, z + .09), (x, .68, z + .09)], .008, 'rubber', WHITE, n=8, bend=.05)
    [R.box((x - n[0] * .035, y, z - n[1] * .035), (.10 if n[0] else .155, .02, .10 if n[1] else .155), 'steel', r=.004, seg=1) for y in (.64, .88)]
def handset(R, x, y, z):                                   # ship's telephone, on a wall facing +z
    R.box((x, y, z + .03), (.14, .24, .06), 'plastic', DARK, .010); R.box((x - .03, y, z + .075), (.045, .20, .03), 'plastic', (.55, .06, .03), .012); [R.box((x - .03, y + q * .085, z + .068), (.05, .05, .04), 'plastic', (.55, .06, .03), .010) for q in (-1, 1)]; [R.cyl((x + .03 + (i % 3 - 1) * .016, y + .05 - (i // 3) * .018, z + .06), (x + .03 + (i % 3 - 1) * .016, y + .05 - (i // 3) * .018, z + .064), .006, 'plastic', IVORY, n=10, e=.001) for i in range(12)]; R.pipe([(x - .03 + math.cos(t * 1.9) * .009, y - .11 - t * .0065, z + .06 + math.sin(t * 1.9) * .009) for t in range(26)], .0026, 'rubber', WHITE, n=5, bend=.003, k=1)
def unit(R, x, y, z, w, h, kind, g, tint=(.05, .052, .057)):    # one drawer of a rack, front at z facing +z
    R.box((x, y + h / 2, z - .012), (w, h - .003, .022), 'paint', tint, .0025, seg=1)
    for q in (-1, 1): R.box((x + q * (w / 2 - .012), y + h / 2, z + .002), (.018, h - .008, .006), 'steel', r=.001, seg=1); screw(R, (x + q * (w / 2 - .012), y + h / 2, z + .005), (0, 0, 1), .0045)
    iw = w - .07
    if kind == 'disk':
        n = 8 if h < .06 else 12; rr = 1 if h < .06 else 2
        for j in range(rr):
            for i in range(n): cx = x - iw / 2 + (i + .5) * iw / n; cy = y + (j + .5) * h / rr; R.box((cx, cy, z + .004), (iw / n - .004, h / rr - .008, .010), 'plastic', (.10, .105, .11), .0015, seg=1); R.box((cx - iw / n * .3, cy + h / rr * .28, z + .0095), (.004, .003, .001), 'glow', r=0); R.box((cx + iw / n * .1, cy - h / rr * .1, z + .010), (iw / n * .45, .004, .004), 'steel', r=0)
    elif kind == 'vent':
        n = int(iw / .012); [R.box((x - iw / 2 + (i + .5) * iw / n, y + h / 2, z + .0005), (.006, h - .02, .002), 'rubber', BLACK, 0) for i in range(n)]; [R.pipe([(x + q * iw * .44, y + h * .2, z), (x + q * iw * .44, y + h * .2, z + .025), (x + q * iw * .44, y + h * .8, z + .025), (x + q * iw * .44, y + h * .8, z)], .003, 'steel', n=6, bend=.006, k=2) for q in (-1, 1)]
    elif kind == 'patch':
        n = 16
        for i in range(n):
            cx = x - iw / 2 + (i + .5) * iw / n; R.box((cx, y + h / 2, z + .001), (.013, .011, .004), 'rubber', BLACK, 0)
            if g.random() < .62: c = g.choice(((.05, .25, .55), (.65, .40, .03), (.55, .06, .03), (.5, .5, .5))); dx = g.uniform(-.05, .05); R.pipe([(cx, y + h / 2, z), (cx, y + h / 2, z + .035), (cx + dx, y - g.uniform(.03, .09), z + .05), (cx + dx + g.uniform(-.09, .09), y + g.uniform(-.17, -.10), z + .012)], .0026, 'rubber', tuple(q * 9 for q in c), n=5, bend=.02, k=2)
    elif kind == 'panel':
        R.box((x - iw * .28, y + h / 2, z + .001), (iw * .32, h * .55, .004), 'glow' if g.random() < .3 else 'plastic', (.02, .10, .10), 0); [R.cyl((x + iw * (.0 + i * .09), y + h / 2, z), (x + iw * (.0 + i * .09), y + h / 2, z + .014), .008, 'plastic', (.6, .6, .58), n=10, e=.001) for i in range(3)]; [R.box((x + iw * (.30 + i * .05), y + h * .5, z + .002), (.007, .012, .006), 'plastic', ORANGE if i % 2 else IVORY, 0) for i in range(4)]
    else: R.box((x + iw * .25, y + h / 2, z + .0005), (iw * .3, .006, .002), 'glow', r=0) if g.random() < .5 else None
def rack(R, x, z, yaw=0, H=2.08, w=.60, d=.90, seed=0, tint=(.035, .037, .042), back=True, y=0., open_=None):
    """a full cabinet, front at local +z"""
    g = random.Random(seed)
    with Put(R, x, y, z, yaw):
        for a in (-1, 1): R.box((a * (w / 2 - .009), H / 2, 0), (.018, H, d), 'paint', tint, .004, seg=1); R.box((a * (w / 2 - .035), H / 2, d / 2 - .02), (.035, H - .06, .02), 'steel', (.5, .5, .5), .002, seg=1)
        for yy in (.035, H - .02): R.box((0, yy, 0), (w - .03, .07 if yy < 1 else .04, d - .004), 'paint', tint, .004, seg=1)
        yy = .08; k = ['disk', 'disk', 'vent', 'vent', 'plain', 'patch', 'panel', 'disk']
        while yy < H - .10:
            h = g.choice((.0445, .089, .089, .133)); h = min(h, H - .045 - yy); t = g.choice(k) if h > .03 else 'plain'
            if open_ and open_[0] < yy < open_[1]: yy += h; continue
            unit(R, 0, yy, d / 2 - .03, w - .06, h, 'patch' if t == 'patch' and h < .1 else 'vent' if t == 'patch' else t, g); yy += h
        R.box((0, H / 2, d / 2 - .19), (w - .05, H - .1, .003), 'rubber', BLACK, 0)
        if back: R.box((0, H / 2, -d / 2 + .012), (w - .04, H - .10, .012), 'paint', tint, .003, seg=1); [R.box((0, .25 + i * .062, -d / 2 + .004), (w - .16, .012, .004), 'rubber', BLACK, 0) for i in range(26)]; R.box((w * .36, H * .5, -d / 2 + .000), (.03, .14, .014), 'steel', r=.004, seg=1)
        block(R, -w / 2, w / 2, -d / 2, d / 2)
def tray(R, a, b, w=.30, n=9, seed=0, hang=.12):             # a ladder of cables under the ceiling, along x or z
    a, b = V(a), V(b); d = (b - a).normalized(); s_ = d.cross(V((0, 1, 0))); L = (b - a).length; rot = Matrix((d, V((0, 1, 0)), d.cross(V((0, 1, 0))))).transposed(); g = random.Random(seed)
    for q in (-1, 1): R.box((a + b) / 2 + s_ * q * w / 2 + V((0, .02, 0)), (L, .05, .006), 'steel', r=0, rot=rot)
    for i in range(int(L / .3) + 1): R.box(a + d * min(L - .01, i * .3 + .01), (.025, .008, w), 'steel', r=0, rot=rot)
    for i in range(int(L / 1.5) + 1): p = a + d * min(L - .02, i * 1.5 + .02); [R.cyl(p + s_ * q * w / 2, p + s_ * q * w / 2 + V((0, hang, 0)), .004, 'steel', n=6) for q in (-1, 1)]
    for i in range(n):
        r = g.uniform(.006, .014); o = (i + .5) / n - .5; R.pipe([a + d * L * t + s_ * (o * w * .86 + g.uniform(-.012, .012)) + V((0, .006 + r + g.uniform(0, .008), 0)) for t in (k / 6 for k in range(7))], r, 'rubber', g.choice(((1, 1, 1), (1.5, 1.5, 1.5), (1, 1, 1), (.6, 2.6, 6), (8, 2.4, .5))), n=7, bend=.05, k=2)
def duct(R, a, b, r=.12, tint=(.6, .6, .6)):
    a, b = V(a), V(b); L = (b - a).length; d = (b - a) / L; n = int(L / .9) + 1; R.lathe(a, d, [q for i in range(n) for q in ((r, L * i / n), (r, L * (i + .97) / n), (r + .012, L * (i + .975) / n), (r + .012, L * (i + .995) / n))] + [(r, L)], 'steel', tint, 24)
def crease(R, x0, x1, z0, z1, y, tint, amp=.018, seed=0, drop=0., mat='cloth', n=40, m=26, edge=.05):
    """bedding: a soft sheet lying at y, hanging `drop` over the side z1"""
    g = random.Random(seed); W = [(g.uniform(4, 13), g.uniform(4, 13), g.uniform(0, 6), g.uniform(.3, 1)) for _ in range(6)]; Q = []
    for j in range(m + 1):
        r_ = []; s_ = (z1 - z0 + drop) * j / m
        for i in range(n + 1):
            u = i / n; x = x0 + (x1 - x0) * u; z = z0 + min(s_, z1 - z0); h = sum(math.sin(a * x + b * s_ + p) ** 3 * k for a, b, p, k in W) / 3 * amp; h = max(h, -amp * .25); f = min(1, min(u, 1 - u) * (x1 - x0) / edge, s_ / edge if drop else min(s_, z1 - z0 - s_) / edge); yy = y - (1 - math.sqrt(max(0, 1 - (1 - f) ** 2))) * edge * .5 + h * f; o = s_ - (z1 - z0)
            if o > 0: yy = y - .02 - o; z = z1 + .012 + abs(h) * .8
            r_.append((x, yy, z))
        Q.append(r_)
    R.add([p for r_ in Q for p in r_], [[j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1] for j in range(m) for i in range(n)], mat, tint)
def pillow(R, x, y, z, w=.48, d=.32, t=.11, yaw=0, tint=WHITE, tilt=0.):
    with Put(R, x, y, z, yaw):
        R.M = R.M @ Matrix.Rotation(tilt, 4, 'X'); n, m = 20, 14
        for s_ in (1, -1):
            G = [[((i / n - .5) * w * (1 - .06 * abs(math.sin(pi * j / m))), t / 2 + s_ * t / 2 * (math.sin(pi * i / n) * math.sin(pi * j / m)) ** .42 + s_ * .004 * math.sin(i * 1.7 + j), (j / m - .5) * d * (1 - .06 * abs(math.sin(pi * i / n)))) for i in range(n + 1)] for j in range(m + 1)]; R.add([p for r in G for p in r], [[j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1][::s_] for j in range(m) for i in range(n)], 'cloth', tint)
def eyes(X0, X1, D, H=2.5, n=16, seed=2): g = np.random.default_rng(seed); return [(float(g.uniform(X0 + .35, X1 - .35)), h, float(g.uniform(.35, D - .35))) for h in (.4, 1.1, 1.66, 1.66, H - .4) for _ in range(n)] + [(0, 1.6, .25), (0, 1.6, -.02)]
def out(): bpy.context.scene.view_settings.exposure = float(os.environ.get('EXPO', 1.3)); return os.path.abspath(sys.argv[sys.argv.index('--') + 1])
