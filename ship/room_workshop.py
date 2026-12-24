"""The workshop of deck 2: benches, lathe, mill, printing cell, a welding bay and a pump on the table.   blender -b --factory-startup --python room_workshop.py -- OUTDIR   (made on room_kit.py; LOOK=... for photographs)"""
SEED = 21
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_kit import *
RN = random.Random(SEED); R = Room(SEED); A = R.A; I4 = Matrix.Identity(4); PLUM, YEL, RED, BLUE, GREEN, WOOD, CARD = (.36, .05, .17), (.68, .43, .04), (.52, .04, .02), (.05, .16, .36), (.09, .26, .16), (.42, .26, .12), (.55, .40, .24)

# ---- small words
def bx(x, y, z, w, h, d, mat='paint', tint=WHITE, r=.004, rot=None, seg=2): R.box((x, y, z), (w, h, d), mat, tint, r, rot, seg)
def yaw(a): return Matrix.Rotation(math.radians(a), 3, 'Y')
def put(x, y=0., z=0., a=0.): R.M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Y')
def home(): R.M = I4
def nest(f, x, y=0., z=0., a=0., *q, **k):                 # f drawn in a place of its own inside the present one
    o = R.M.copy(); R.M = o @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Y'); f(*q, **k); R.M = o
def blk(x0, x1, z0, z1):
    P = [R.M @ V((x, 0, z)) for x in (x0, x1) for z in (z0, z1)]; R.block(min(p.x for p in P), max(p.x for p in P), min(p.z for p in P), max(p.z for p in P))
def post(x, z, r): p = R.M @ V((x, 0, z)); A['posts'].append([round(p.x, 3), round(p.z, 3), r])
def scr(p, n, w, h, kind, up=(0, 1, 0)): M = R.M.copy(); q = M.to_3x3(); R.M = I4; R.screen(M @ V(p), q @ V(n), w, h, kind, q @ V(up)); R.M = M
def bolt(p, n, r=.012, h=.008): p, n = V(p), V(n).normalized(); R.lathe(p, n, [(r * 1.7, 0), (r * 1.7, h * .25), (r, h * .3), (r, h), (r * .8, h * 1.15)], 'steel', n=6)
def ring(c, ax, r0, r1, t, mat='steel', tint=WHITE, n=28): R.lathe(V(c) - V(ax).normalized() * t / 2, ax, [(r0, 0), (r1 - t * .1, 0), (r1, t * .1), (r1, t * .9), (r1 - t * .1, t), (r0, t), (r0, 0)], mat, tint, n, caps=(False, False))
def torus(c, ax, r, w, mat='rubber', tint=WHITE, n=28, m=10): R.lathe(c, ax, [(r + math.cos(t) * w, math.sin(t) * w) for t in (i * 2 * pi / m for i in range(m + 1))], mat, tint, n, caps=(False, False))
def wheel(c, r, w, ax=(1, 0, 0), hub=GREY):
    ax = V(ax); o = V(c) - ax * w / 2; R.lathe(o, ax, [(r * .55, 0), (r * .92, 0), (r, w * .12), (r, w * .88), (r * .92, w), (r * .55, w)], 'rubber', WHITE, 26); R.lathe(o, ax, [(r * .12, -.004), (r * .5, w * .1), (r * .56, w * .02), (r * .56, w * .98), (r * .5, w * .9), (r * .12, w + .004)], 'paint', hub, 22)
def castor(x, z, r=.05): R.cyl((x, r * 2.4, z), (x, r * 2.1, z), .03, 'steel', n=12); bx(x, r * 1.55, z, .008, r * 1.3, .05, 'steel', r=.001); wheel((x + .018, r, z), r, .026)
def rail(pts, r=.021, mat='paint', tint=YEL): R.pipe(pts, r, mat, tint, n=12, bend=.09)
def sagging(a, b, r, drop, mat='rubber', tint=WHITE, n=8, k=12): a, b = V(a), V(b); R.pipe([a + (b - a) * t - V((0, drop * 4 * t * (1 - t), 0)) for t in (i / k for i in range(k + 1))], r, mat, tint, n=n, bend=.002, k=1)
def flanges(a, b, r, step=1.6, n=18):
    a, b = V(a), V(b); L = (b - a).length; d = (b - a) / L; k = max(1, int(L / step))
    for i in range(k): p = a + d * (L * (i + .5) / k); R.lathe(p, d, [(r, -.05), (r * 1.35 + .008, -.048), (r * 1.35 + .008, -.012), (r + .002, -.01), (r + .002, .01), (r * 1.35 + .008, .012), (r * 1.35 + .008, .048), (r, .05)], 'steel', n=n, caps=(False, False)); u = d.orthogonal().normalized(); w = d.cross(u); [R.cyl(p + (u * math.cos(t) + w * math.sin(t)) * (r * 1.17 + .004) - d * .06, p + (u * math.cos(t) + w * math.sin(t)) * (r * 1.17 + .004) + d * .06, .006, 'steel', n=6) for t in (j * pi / 3 for j in range(6))] if r > .05 else None
def duct(a, b, w, h, tint=(.55, .56, .55)):               # sheet metal duct with joints, along x or z
    a, b = V(a), V(b); L = (b - a).length; d = (b - a) / L; ax = abs(d.x) > .5; k = max(1, round(L / 1.25)); S = lambda l, q, e: (l, q, e) if ax else (e, q, l)
    R.box((a + b) / 2, S(L, h, w), 'steel', tint, .006)
    for i in range(k + 1): R.box(a + d * L * i / k, S(.035, h + .05, w + .05), 'steel', tuple(q * .8 for q in tint), .004)
    for i in range(k):
        if i % 2: p = a + d * L * (i + .5) / k - V((0, h / 2 + .006, 0)); R.box(p, S(.62, .014, w * .7), 'paint', GREY, .003); [R.box(p + d * (j * .055) - V((0, .009, 0)), S(.012, .008, w * .6), 'steel', r=.001, rot=None) for j in range(-5, 6)]
def tray(a, b, w=.3, cables=6, hang=0.):                   # ladder of cables; hang: how far up it is held
    a, b = V(a), V(b); L = (b - a).length; d = (b - a) / L; s = d.cross(V((0, 1, 0))); ax = abs(d.x) > .5; S = lambda l, q, e: (l, q, e) if ax else (e, q, l)
    for q in (-1, 1): R.box((a + b) / 2 + s * q * w / 2, S(L, .06, .008), 'steel', r=.001)
    for i in range(int(L / .35) + 1): R.box(a + d * min(L, i * .35) - V((0, .024, 0)), S(.025, .012, w), 'steel', r=.001)
    for i in range(cables): o = s * (-w * .4 + w * .8 * i / max(1, cables - 1)); r = RN.choice((.009, .012, .016)); R.pipe([a + d * L * t / 5 + o + V((0, r - .016, 0)) + s * RN.uniform(-.008, .008) for t in range(6)], r, 'rubber', RN.choice((WHITE, (3, 3, 3), (7, 2, .6), (1.2, 3, 7), (8, 7, 1.5))), n=8, bend=.05, k=2)
    if hang:
        for i in range(max(2, int(L / 2) + 1)): p = a + d * (L * i / max(1, int(L / 2))); [R.cyl(p + s * q * w * .52 - V((0, .03, 0)), p + s * q * w * .52 + V((0, hang, 0)), .005, 'steel', n=6) for q in (-1, 1)]

# ---- the shell: panels on ribs, a plum band for deck 2, red strips for blackouts, floor, ceiling with beams, sliding door
def lining(a, b, lo, hi, H, holes=(), w0=1.2, band=PLUM, top=2.35):
    a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); rot = Matrix((d, V((0, 1, 0)), n)).transposed(); k = max(1, round(L / w0)); w = L / k
    R.wall((a.x, a.z), (b.x, b.z), 0, H, 'rubber', BLACK, [(h[0], h[1], 0, h[2]) for h in holes]); rows = [(.12, .98, lo), (1.10, top, hi)] + [(top + .03 + (H - top - .03) * i / m, top + (H - top - .03) * (i + 1) / m, hi) for m in [max(1, round((H - top) / 1.3))] for i in range(m)]
    for i in range(k):
        for y0, y1, t in rows:
            seg = [(i * w + .006, (i + 1) * w - .006)]
            for h in holes:
                if y0 < h[2]: seg = [q for s in seg for q in ((s[0], min(s[1], h[0] - .09)), (max(s[0], h[1] + .09), s[1])) if q[1] - q[0] > .04]
            for s0, s1 in seg:
                R.box(a + d * (s0 + s1) / 2 + V((0, (y0 + y1) / 2, 0)) + n * .014, (s1 - s0, y1 - y0 - .012, .028), 'paint', tuple(q * RN.uniform(.93, 1.05) for q in t), .007, rot=rot)
                if s1 - s0 > .4: [bolt(a + d * x + V((0, y, 0)) + n * .028, n, .007, .005) for x in (s0 + .06, s1 - .06) for y in (y0 + .07, y1 - .07)]
    E = [(0, L)] if not holes else [(0, holes[0][0] - .09), (holes[0][1] + .09, L)]
    for s0, s1 in E:
        if s1 - s0 > .1: m = a + d * (s0 + s1) / 2; R.box(m + V((0, 1.04, 0)) + n * .018, (s1 - s0, .10, .026), 'paint', band, .005, rot=rot); R.box(m + V((0, .06, 0)) + n * .012, (s1 - s0, .12, .024), 'steel', r=.003, rot=rot); R.lamp(a + d * (s0 + .15) + V((0, .15, 0)) + n * .022, a + d * (s1 - .15) + V((0, .15, 0)) + n * .022, n, .02, 'red', False)
def shell(x0, x1, z1, H, dw, dh, lo, hi, floor='rubber', ftint=WHITE, ceil=(.30, .31, .32), rib=3., ribt=DARK, band=PLUM, leaf=(.36, .37, .38)):
    lining((x0, 0), (x1, 0), lo, hi, H, [(-x0 - dw / 2, -x0 + dw / 2, dh)], band=band); lining((x1, 0), (x1, z1), lo, hi, H, band=band); lining((x1, z1), (x0, z1), lo, hi, H, band=band); lining((x0, z1), (x0, 0), lo, hi, H, band=band); R.deck(x0, x1, 0, z1, 0, floor, tint=ftint); R.deck(x0, x1, 0, z1, H, 'rubber', up=False, tint=(1.5, 1.5, 1.5)); R.floor(x0, x1, 0.02, z1); R.floor(-dw / 2 + .02, dw / 2 - .02, -.6, .5)
    nz = max(1, round(z1 / rib)); nx = max(1, round((x1 - x0) / rib))
    for i in range(nz + 1):                               # beams overhead with a post at either end
        z = min(max(z1 * i / nz, .11), z1 - .11)
        for y, h, w in ((H - .30, .03, .20), (H - .16, .26, .05), (H - .02, .03, .20)): bx((x0 + x1) / 2, y, z, x1 - x0, h, w, 'paint', ribt, .004)
        for q, x in ((1, x0 + .07), (-1, x1 - .07)):
            bx(x, H / 2, z, .14, H, .20, 'paint', ribt, .012); bx(x + q * .071, 1.55, z, .002, .7, .06, 'paint', band, 0); [bolt((x + q * .07, y, z + e * .07), (q, 0, 0), .010) for y in (.25, .9, 2.2, H - .5) for e in (-1, 1)]; R.add([(x, H - .31, z - .02), (x + q * .42, H - .31, z - .02), (x, H - .85, z - .02), (x, H - .31, z + .02), (x + q * .42, H - .31, z + .02), (x, H - .85, z + .02)], [[0, 1, 2], [5, 4, 3], [2, 1, 4, 5]] if q > 0 else [[2, 1, 0], [3, 4, 5], [5, 4, 1, 2]], 'paint', ribt, smooth=False)
        for x in [x0 + (x1 - x0) * j / nx for j in range(1, nx)]: [bolt((x + e * .06, H - .315, z + f * .06), (0, -1, 0), .010) for e in (-1, 1) for f in (-1, 1)]
    for i in range(nz):                                   # ceiling cassettes between the beams, some left open
        a, b = z1 * i / nz + .12, z1 * (i + 1) / nz - .12; m = max(1, round((x1 - x0) / 1.2)); w = (x1 - x0) / m
        for j in range(m):
            if RN.random() < .86: bx(x0 + w * (j + .5), H - .06, (a + b) / 2, w - .02, .03, b - a, 'panel', tuple(q * RN.uniform(2.3, 2.6) for q in ceil), .004)
    for q in (-1, 1): bx(q * (dw / 2 + .035), dh / 2, -.06, .07, dh, .34, 'steel', r=.006); bx(q * (dw / 2 + .16), dh / 2 + .05, .035, .16, dh + .1, .05, 'paint', band, .006); [bolt((q * (dw / 2 + .16), y, .06), (0, 0, 1), .010) for y in (.2, .8, 1.5, dh - .1)]
    bx(0, dh + .035, -.06, dw + .14, .07, .34, 'steel', r=.006); bx(0, dh + .14, .035, dw + .48, .15, .05, 'paint', band, .006); bx(0, -.012, -.06, dw, .03, .34, 'steel', r=.003); R.lamp((-dw / 2, dh + .14, .064), (dw / 2, dh + .14, .064), (0, 0, 1), .035, 'red', False)
    R.piece = 'Door'; A['pieces']['Door'] = [0, 0, -.12]; bx(0, dh / 2, -.12, dw + .05, dh - .012, .05, 'paint', leaf, .008); bx(0, 1.04, -.092, dw + .05, .12, .003, 'paint', band, 0); bx(0, .16, -.092, dw - .08, .24, .004, 'steel', r=.001); bx(0, 1.55, -.092, .34, .42, .008, 'steel', r=.003); bx(0, 1.55, -.088, .28, .36, .008, 'plastic', (.05, .07, .09), .002); bx(dw * .38, 1.0, -.080, .045, .24, .024, 'steel', r=.006); R.piece = ''; A.setdefault('slides', []).append(dict(piece='Door', axis='x', c=0, t=-.12, w=dw))
    x = dw / 2 + .42; bx(x, 1.25, .05, .13, .19, .05, 'plastic', DARK, .008); bx(x, 1.29, .077, .09, .06, .006, 'glow', r=.001); [R.cyl((x + q * .028, 1.20, .074), (x + q * .028, 1.20, .084), .014, 'plastic', c, n=14) for q, c in ((-1, GREEN), (1, RED))]; R.pipe([(x, 1.35, .045), (x, dh + .4, .045), (x + .3, dh + .4, .045), (x + .3, H - .3, .045)], .011, 'steel', n=8, bend=.05)
def striplight(x, y, z, L=1.5, along='x', on=True, w=.12, hang=0.):
    d = V((L / 2, 0, 0)) if along == 'x' else V((0, 0, L / 2)); c = V((x, y, z)); S = (L + .1, .06, w + .10) if along == 'x' else (w + .10, .06, L + .1); R.box(c + V((0, .045, 0)), S, 'paint', (.62, .62, .6), .012); R.lamp(c - d, c + d, (0, -1, 0), w, on=on)
    for q in (-.7, .7): R.cyl(c + d * q + V((0, .07, 0)), c + d * q + V((0, .07 + max(hang, .03), 0)), .006, 'steel', n=8)
def beacon(x, y, z, n):
    n = V(n); p = V((x, y, z)); R.lathe(p, n, [(.07, 0), (.07, .05), (.055, .055)], 'paint', DARK, 22); R.lathe(p + n * .052, n, [(.048, 0), (.048, .05), (.036, .075), (0, .082)], 'red', WHITE, 18); A['beacons'].append([round(q, 3) for q in (R.M @ (p + n * .14))])

# ---- things that turn up in every workshop and store
def cup(c, tint=(.35, .55, .62)):
    x, y, z = c; R.loft([[(x + math.cos(t) * r, y + h, z + math.sin(t) * r) for t in (i * pi / 10 for i in range(20))] for r, h in ((.032, 0), (.035, .003), (.038, .095), (.0355, .096), (.033, .006))], 'ceramic', tint); R.pipe([(x + .036, y + .08, z), (x + .064, y + .078, z), (x + .062, y + .03, z), (x + .035, y + .025, z)], .005, 'ceramic', tint, n=8, bend=.018)
def rag(c, tint=(.5, .12, .08), s=.16, sd=0):
    q = random.Random(sd); n = 9; p1, p2 = q.uniform(0, 6), q.uniform(0, 6); G = [(c[0] + (i / n - .5) * s * (1 + .25 * math.sin(j + p1)), c[1] + .004 + .022 * abs(math.sin(i * .9 + p1) * math.cos(j * .8 + p2)), c[2] + (j / n - .5) * s * (1 + .2 * math.sin(i + p2))) for j in range(n + 1) for i in range(n + 1)]; R.add(G, [[j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1] for j in range(n) for i in range(n)], 'cloth', tint)
def spanner(L=.2, r=.014):                                 # lies along x, flat on y
    bx(0, .004, 0, L - r * 2, .006, r * 1.0, 'steel', r=.002); ring((-L / 2, .004, 0), (0, 1, 0), r * .62, r * 1.05, .009, n=14)
    for q in (-1, 1): bx(L / 2 + r * .5, .004, q * r * .75, r * 1.9, .008, r * .55, 'steel', r=.002)
def driver(L=.22, tint=RED): R.lathe((-L / 2, .012, 0), (1, 0, 0), [(.006, 0), (.012, .006), (.011, L * .25), (.013, L * .40), (.007, L * .45)], 'plastic', tint, 10); R.cyl((-L * .06, .012, 0), (L / 2, .012, 0), .003, 'steel', n=6)
def hammer(L=.3): R.cyl((-L / 2, .014, 0), (L / 2 - .02, .014, 0), .012, 'paint', WOOD, n=10, r1=.009); R.lathe((L / 2 - .02, .016, -.055), (0, 0, 1), [(.012, 0), (.016, .004), (.016, .03), (.011, .036), (.011, .075), (.004, .11)], 'steel', n=12)
def pliers():
    for q in (-1, 1): R.pipe([(-.10, .008, q * .028), (-.04, .008, q * .022), (.01, .008, q * .004), (.05, .008, -q * .006)], .006, 'rubber', (14, 2, .6), n=8, bend=.03)
    R.cyl((.012, 0, 0), (.012, .016, 0), .010, 'steel', n=12); bx(.045, .008, 0, .055, .010, .018, 'steel', r=.003)
def toolpile(w, d, n, sd=0):
    q = random.Random(sd)
    for i in range(n): nest(q.choice((spanner, spanner, driver, hammer, pliers)), q.uniform(-w / 2, w / 2), .001 + i * .0004, q.uniform(-d / 2, d / 2), q.uniform(0, 360))
def drawers(w, h, d, rows, tint, legs=.08):                # steel cabinet, fronts at +z
    bx(0, legs + (h - legs) / 2, 0, w, h - legs, d, 'paint', tint, .008); bx(0, legs / 2, -.02, w - .06, legs, d - .08, 'paint', BLACK, .003); hs = [RN.choice((1, 1, 1.5, 2)) for _ in range(rows)]; k = (h - legs - .04) / sum(hs); y = h - .02
    for q in hs: f = q * k; bx(0, y - f / 2, d / 2 + .006, w - .03, f - .012, .018, 'paint', tuple(e * RN.uniform(.92, 1.08) for e in tint), .004); bx(0, y - .024, d / 2 + .020, w - .10, .014, .014, 'steel', r=.004); bx(-w * .32, y - f * .55, d / 2 + .0158, .07, min(.028, f * .3), .002, 'plastic', WHITE, 0); y -= f
def bench(w, d=.72, h=.90, top=WOOD, shelf=True):          # work side at +z
    bx(0, h - .025, 0, w, .05, d, 'paint', top, .006); bx(0, h - .025, d / 2 + .004, w, .052, .008, 'steel', r=.002)
    for x in (-w / 2 + .05, w / 2 - .05):
        for z in (-d / 2 + .05, d / 2 - .06): bx(x, (h - .05) / 2, z, .06, h - .05, .06, 'paint', GREY, .004); bx(x, .006, z, .11, .012, .11, 'steel', r=.003); bolt((x + .042, .012, z + .042), (0, 1, 0), .008)
        bx(x, h - .10, 0, .04, .08, d - .14, 'paint', GREY, .004)
    bx(0, h - .10, -d / 2 + .05, w - .1, .08, .04, 'paint', GREY, .004); bx(0, h - .10, d / 2 - .06, w - .1, .06, .03, 'paint', GREY, .004)
    if shelf: bx(0, .24, -.03, w - .10, .025, d - .16, 'steel', r=.004)
    blk(-w / 2, w / 2, -d / 2, d / 2)
def vise():                                                # on a bench top, jaws along x, screw at +z
    R.lathe((0, 0, 0), (0, 1, 0), [(.075, 0), (.078, .006), (.078, .02), (.05, .03), (.045, .055)], 'paint', BLUE, 24); [bolt((math.cos(t) * .062, .02, math.sin(t) * .062), (0, 1, 0), .007) for t in (0.8, 2.4, 3.9, 5.5)]; bx(0, .085, -.02, .085, .07, .20, 'paint', BLUE, .014); bx(0, .125, -.055, .15, .075, .05, 'paint', BLUE, .010); bx(0, .125, .05, .15, .075, .05, 'paint', BLUE, .010); [bx(0, .15, z, .152, .035, .010, 'steel', r=.002) for z in (-.026, .022)]; bx(0, .165, -.07, .08, .02, .07, 'steel', r=.004); R.cyl((0, .085, .08), (0, .085, .19), .012, 'steel', n=14); R.cyl((0, .085, .175), (0, .085, .20), .020, 'steel', n=16); R.cyl((-.10, .085, .187), (.09, .085, .187), .006, 'steel', n=8); [R.lathe((x, .085, .187), (1, 0, 0), [(.004, -.01), (.010, -.006), (.010, .006), (.004, .01)], 'steel', n=10) for x in (-.10, .09)]
def stool(tint=BLACK): R.lathe((0, .58, 0), (0, 1, 0), [(.15, 0), (.17, .008), (.175, .03), (.165, .055), (.12, .064), (0, .066)], 'rubber', (2, 2, 2), 28); R.cyl((0, .1, 0), (0, .58, 0), .022, 'steel', n=14); torus((0, .22, 0), (0, 1, 0), .15, .009, 'steel'); [(R.pipe([(math.cos(t) * .02, .12, math.sin(t) * .02), (math.cos(t) * .22, .05, math.sin(t) * .22), (math.cos(t) * .25, .0, math.sin(t) * .25)], .014, 'steel', n=8, bend=.05), R.pipe([(0, .22, 0), (math.cos(t) * .15, .22, math.sin(t) * .15)], .006, 'steel', n=6)) for t in (i * 2 * pi / 5 for i in range(5))]; post(0, 0, .16)
def openbin(w, h, d, tint, fill=True):                     # parts bin with its low front at +z
    t = .006; bx(0, t / 2, 0, w, t, d, 'plastic', tint, .001); bx(0, h / 2, -d / 2 + t / 2, w, h, t, 'plastic', tint, .001); bx(0, h * .27, d / 2 - t / 2, w, h * .54, t, 'plastic', tint, .001); bx(0, h * .33, d / 2 + .001, w * .55, h * .24, .002, 'cloth', (1.1, 1.1, 1.05), 0)
    for q in (-1, 1): x = q * (w / 2 - t / 2); R.add([(x - t / 2, 0, -d / 2), (x - t / 2, 0, d / 2), (x - t / 2, h * .54, d / 2), (x - t / 2, h, d * .15), (x - t / 2, h, -d / 2), (x + t / 2, 0, -d / 2), (x + t / 2, 0, d / 2), (x + t / 2, h * .54, d / 2), (x + t / 2, h, d * .15), (x + t / 2, h, -d / 2)], [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5], [1, 6, 7, 2], [2, 7, 8, 3], [3, 8, 9, 4], [4, 9, 5, 0]], 'plastic', tint, smooth=False)
    if fill:
        bx(0, h * .2, 0, w - .014, h * .38, d - .02, 'rubber', WHITE, .002); m = RN.choice(('bolts', 'rings', 'rods', 'blocks'))
        for i in range(7):
            x, z = RN.uniform(-w * .34, w * .34), RN.uniform(-d * .3, d * .36); y = h * .42; s = min(w, d) * .11
            if m == 'bolts': a = V((x, y, z)); u = V((RN.uniform(-1, 1), RN.uniform(-.1, .3), RN.uniform(-1, 1))).normalized(); R.cyl(a, a + u * s * 3, s * .4, 'steel', n=7, e=.001); R.cyl(a - u * s * .7, a, s * .8, 'steel', n=6, e=.001)
            elif m == 'rings': ring((x, y + RN.random() * s * .5, z), (RN.uniform(-.5, .5), 1, RN.uniform(-.5, .5)), s * .6, s * 1.3, s * .6, RN.choice(('steel', 'rubber')), n=12)
            elif m == 'rods': R.cyl((x - s * 2, y + RN.random() * s, z), (x + s * 2, y + RN.random() * s, z + RN.uniform(-s, s)), s * .5, 'steel', (.9, .55, .3), n=8, e=.001)
            else: bx(x, y, z, s * 2.2, s * 1.4, s * 1.6, 'plastic', RN.choice((DARK, GREEN, BLUE, WHITE)), .002, rot=yaw(RN.uniform(0, 90)))
def carton(w, h, d, tint=CARD, tape=True):
    bx(0, h / 2, 0, w, h, d, 'paint', tuple(q * RN.uniform(.85, 1.12) for q in tint), .005); bx(0, h + .0006, 0, w * .98, .001, .002, 'rubber', WHITE, 0)
    if tape: bx(0, h + .001, 0, w + .002, .0015, .05, 'plastic', (.62, .52, .34), 0); bx(w / 2 + .0008, h - .06, 0, .0015, .12, .05, 'plastic', (.62, .52, .34), 0); bx(-w * .22, h * .55, d / 2 + .001, w * .3, h * .3, .0015, 'cloth', (1.15, 1.15, 1.1), 0); bx(-w * .22, h * .60, d / 2 + .002, w * .24, h * .06, .001, 'rubber', WHITE, 0)
def case(w, h, d, tint=GREEN):                             # ribbed transit case with latches
    y0 = h * .62; bx(0, y0 / 2, 0, w, y0, d, 'plastic', tint, .02, seg=3); bx(0, y0 + (h - y0) / 2 + .004, 0, w, h - y0, d, 'plastic', tint, .02, seg=3); bx(0, y0 + .002, 0, w + .012, .022, d + .012, 'steel', r=.003)
    for q in (-1, 1):
        for x in (-w * .3, 0, w * .3): bx(x, h * .3, q * (d / 2 + .004), .04, h * .46, .012, 'plastic', tint, .004)
        for x in (-w * .32, w * .32): bx(x, y0 + .004, q * (d / 2 + .012), .045, .07, .014, 'steel', r=.004)
        bx(q * (w / 2 + .004), h * .4, 0, .010, .09, .17, 'steel', r=.003); R.pipe([(q * (w / 2 + .008), h * .43, -.055), (q * (w / 2 + .03), h * .40, -.055), (q * (w / 2 + .03), h * .40, .055), (q * (w / 2 + .008), h * .43, .055)], .006, 'rubber', WHITE, n=8, bend=.012); [bx(q * (w / 2 - .02), y, e * (d / 2 - .02), .05, .05, .05, 'steel', r=.012) for y in (.022, h - .018) for e in (-1, 1)]
def drum(h=.88, r=.29, tint=BLUE, on=True): R.lathe((0, 0, 0), (0, 1, 0), [(r - .012, .012), (r - .012, 0), (r, 0), (r, .016), (r - .006, .022), (r - .006, h * .32), (r + .008, h * .335), (r + .008, h * .35), (r - .006, h * .365), (r - .006, h * .64), (r + .008, h * .655), (r + .008, h * .67), (r - .006, h * .685), (r - .006, h - .02), (r, h - .016), (r, h), (r - .012, h), (r - .014, h - .014), (0, h - .014)], 'paint', tint, 34); R.cyl((r * .6, h - .014, 0), (r * .6, h + .002, 0), .032, 'steel', n=16); R.cyl((-r * .62, h - .014, .03), (-r * .62, h - .002, .03), .018, 'steel', n=12); post(0, 0, r) if on else None
def bottle(h=1.4, r=.105, tint=(.35, .36, .38), cap=RED): R.lathe((0, 0, 0), (0, 1, 0), [(r * .9, 0), (r, .015), (r, h * .82), (r * .86, h * .89), (r * .45, h * .945), (.03, h * .955), (.03, h * .97)], 'paint', tint, 26); R.lathe((0, h * .80, 0), (0, 1, 0), [(r + .001, 0), (r + .001, .05)], 'paint', cap, 26, caps=(False, False)); R.cyl((0, h * .97, 0), (0, h, 0), .018, 'steel', n=12); ring((0, h + .012, 0), (0, 1, 0), .024, .036, .014, 'paint', cap, n=16); bx(0, h + .012, 0, .056, .007, .010, 'paint', cap, .001); R.cyl((0, h * .985, 0), (0, h * .985, .05), .010, 'steel', n=10)
def extinguisher(): R.lathe((0, .52, 0), (0, 1, 0), [(.068, 0), (.076, .006), (.076, .40), (.06, .45), (.022, .48), (.022, .51)], 'paint', RED, 26); bx(0, 1.05, 0, .03, .05, .06, 'steel', r=.005); bx(0, 1.08, .03, .018, .012, .12, 'plastic', BLACK, .004); R.pipe([(.02, 1.04, 0), (.085, 1.02, 0), (.09, .66, 0)], .009, 'rubber', WHITE, n=8, bend=.05); [bx(0, y, -.05, .165, .02, .09, 'steel', r=.004) for y in (.64, .88)]
def hosereel(tint=RED): R.lathe((0, 0, .02), (0, 0, 1), [(.05, 0), (.27, 0), (.27, .01), (.10, .02), (.10, .15), (.27, .16), (.27, .17), (.05, .17)], 'paint', tint, 34); [torus((0, 0, .055 + i * .032), (0, 0, 1), .13 + j * .032, .015, 'rubber', (2, 2, 2), 26, 7) for i in range(4) for j in range(3)]; bx(0, 0, .01, .16, .62, .02, 'paint', GREY, .004); R.cyl((0, 0, .0), (0, 0, .23), .02, 'steel', n=14)
def shelving(L, h, d, levels, post_t=BLUE, beam_t=(.62, .22, .03), bays=1, deck='steel'):       # along x, both sides open
    for i in range(bays + 1):
        x = -L / 2 + L * i / bays
        for z in (-d / 2 + .03, d / 2 - .03):
            bx(x, h / 2, z, .055, h, .055, 'paint', post_t, .004); bx(x, .005, z, .10, .010, .10, 'steel', r=.002); [bx(x, y, z + (.0282 if z > 0 else -.0282), .012, .03, .001, 'rubber', BLACK, 0) for y in [.15 + j * .15 for j in range(int(h / .15) - 1)]]
        for j in range(int(h / .7)): R.cyl((x, .15 + j * .7, -d / 2 + .04), (x, .15 + (j + 1) * .7 - .05, d / 2 - .04), .008, 'paint', post_t, n=6); 
    for y in levels:
        for i in range(bays):
            a, w = -L / 2 + L * (i + .5) / bays, L / bays - .05
            for z in (-d / 2 + .028, d / 2 - .028): bx(a, y - .04, z, w, .08, .035, 'paint', beam_t, .004); [bolt((a + q * (w / 2 - .03), y - .04, z + (.018 if z > 0 else -.018)), (0, 0, 1 if z > 0 else -1), .007) for q in (-1, 1)]
            bx(a, y - .006, 0, w, .012, d - .08, deck, WHITE if deck == 'steel' else (2, 2, 2), .002)
def pallet(w=1.2, d=.8, tint=WOOD):
    for z in (-d / 2 + .05, 0, d / 2 - .05): bx(0, .011, z, w, .022, .10, 'paint', tint, .003); [bx(x, .06, z, .10, .078, .10, 'paint', tuple(q * .85 for q in tint), .003) for x in (-w / 2 + .05, 0, w / 2 - .05)]
    for x in (-w / 2 + .05, 0, w / 2 - .05): bx(x, .110, 0, .10, .022, d, 'paint', tint, .003)
    n = 7; [bx(0, .132, -d / 2 + d * (i + .5) / n, w, .022, d / n - .025, 'paint', tuple(q * RN.uniform(.8, 1.15) for q in tint), .003) for i in range(n)]
def chain(a, b, s=.03, r=.0045, tint=WHITE):
    a, b = V(a), V(b); L = (b - a).length; d = (b - a) / L; u = d.orthogonal().normalized(); w = d.cross(u); n = max(1, int(L / (s * 1.35)))
    for i in range(n): c = a + d * L * (i + .5) / n; e = u if i % 2 else w; P = [c + d * s * p + e * s * .42 * q for p, q in ((-.75, 0), (-.55, .8), (0, 1), (.55, .8), (.75, 0), (.55, -.8), (0, -1), (-.55, -.8), (-.75, 0))]; R.pipe(P, r, 'steel', tint, n=5, bend=.002, k=1, caps=False)
def hook(c, s=.12): x, y, z = c; R.cyl((x, y, z), (x, y - s * .5, z), s * .16, 'steel', n=12); R.pipe([(x, y - s * .45, z), (x, y - s * .9, z), (x + s * .42, y - s * 1.35, z), (x, y - s * 1.8, z), (x - s * .45, y - s * 1.4, z), (x - s * .42, y - s * 1.2, z)], s * .11, 'paint', YEL, n=10, bend=s * .4)
def helmet(tint=YEL): R.loft([[(math.cos(t) * r * 1.18, y, math.sin(t) * r) for t in (i * pi / 14 for i in range(28))] for r, y in ((.135, 0), (.138, .006), (.118, .012), (.115, .05), (.100, .09), (.07, .118), (.03, .13))], 'plastic', tint); bx(0, .12, 0, .22, .02, .022, 'plastic', tint, .008)
def board(w, h):                                           # notes and drawings pinned to a wall, faces +z
    bx(0, 0, .012, w, h, .02, 'paint', WOOD, .003); [bx(0, q * h / 2, .015, w + .03, .025, .035, 'steel', r=.004) for q in (-1, 1)]; [bx(q * w / 2, 0, .015, .025, h + .03, .035, 'steel', r=.004) for q in (-1, 1)]
    for i in range(int(w * h * 9)): x, y = RN.uniform(-w / 2 + .14, w / 2 - .14), RN.uniform(-h / 2 + .15, h / 2 - .15); a = RN.uniform(-5, 5); q = Matrix.Rotation(math.radians(a), 3, 'Z'); s = RN.choice(((.21, .29), (.21, .29), (.09, .09), (.15, .10))); bx(x, y, .0225 + i * .0004, s[0], s[1], .0006, 'cloth', RN.choice(((1.2, 1.2, 1.15), (1.2, 1.2, 1.15), (1.2, 1.0, .35), (.7, 1., 1.2))), 0, rot=q); [bx(x - .01, y + s[1] * (.35 - .13 * j), .0231 + i * .0004, s[0] * RN.uniform(.4, .8), .006, .0004, 'rubber', WHITE, 0, rot=q) for j in range(6)] if s[1] > .2 else None; R.cyl((x, y + s[1] * .42, .022), (x, y + s[1] * .42, .034), .006, 'plastic', RED, n=8)
def console(w=1.2, tint=(.20, .21, .23), kind='sys', keys=30):     # sloped desk, operator at +z
    for x in (-w / 2 + .02, w / 2 - .02): R.add([(x + e, y, z) for e in (-.02, .02) for y, z in ((0, -.30), (0, .16), (.70, .22), (.80, .34), (.86, .34), (1.02, -.10), (1.02, -.30))], [[0, 1, 2, 3, 4, 5, 6], [13, 12, 11, 10, 9, 8, 7]] + [[i, i + 7, (i + 1) % 7 + 7, (i + 1) % 7] for i in range(7)], 'paint', tint, smooth=False)
    bx(0, .40, .10, w - .06, .72, .03, 'paint', tint, .004); bx(0, .5, -.29, w - .05, 1.0, .02, 'paint', tint, .003); q = Matrix.Rotation(math.atan2(.16, .44), 3, 'X'); n = V((0, math.cos(math.atan2(.16, .44)), math.sin(math.atan2(.16, .44)))); bx(0, .930, .12, w - .05, .03, .47, 'steel', (.6, .6, .6), .004, rot=q); bx(0, 1.0, -.2, w - .05, .035, .22, 'paint', tint, .004); s = V((0, .930, .12)) + n * .016; u = V((0, -n.z, n.y))
    for i in range(keys): p = s + V((-w * .40 + (i % 10) * w * .055, 0, 0)) + u * (.02 + .045 * (i // 10)); R.box(p + n * .004, (w * .042, .008, .032), 'plastic', RN.choice((WHITE, WHITE, DARK, (.8, .35, .05))), .003, rot=q)
    for i in range(5): p = s + V((w * .24 + (i % 3) * .07, 0, 0)) + u * (.04 + .08 * (i // 3)); R.cyl(p, p + n * .02, .016, 'plastic', BLACK, n=14); R.box(p + n * .021, (.004, .002, .026), 'plastic', WHITE, 0, rot=q)
    for i in range(8): p = s + V((-w * .40 + i * .05, 0, 0)) - u * .06; R.cyl(p, p + n * .006, .008, RN.choice(('glow', 'glow', 'red', 'plastic')), GREEN, n=10)
    bx(0, 1.16, -.25, .06, .30, .04, 'steel', r=.006); scr((0, 1.38, -.20), (0, -.05, 1), w * .78, .42, kind); blk(-w / 2, w / 2, -.31, .35)
def eyelist(x0, x1, z0, z1, H, n=90):
    g = random.Random(3); E = []
    while len(E) < n:
        x, z = g.uniform(x0 + .3, x1 - .3), g.uniform(z0 + .3, z1 - .3)
        if any(b[0] - .15 < x < b[1] + .15 and b[2] - .15 < z < b[3] + .15 for b in A['blocks']) or any(math.hypot(x - p[0], z - p[1]) < p[2] + .15 for p in A['posts']): continue
        E.append((x, g.choice((.5, 1.1, 1.66, 1.66, 1.66, 2.2)), z))
    return E
def done(slug, eyes): print('PARTS', len(A['lamps']), 'lamps', len(A['blocks']), 'blocks'); assert len(A['lamps']) <= 24; bake(R, slug, os.path.abspath(sys.argv[sys.argv.index('--') + 1]), eyes)
# ==================================================================== the workshop: 18 x 11 m, 4.4 high
X0, X1, Z1, H = -9., 9., 11., 4.4; LO, HI = (.13, .19, .17), (.50, .56, .50); shell(X0, X1, Z1, H, 1.4, 2.2, LO, HI, ftint=(1.6, 1.6, 1.6)); MACH = (.30, .40, .38)
for x in (-6.6, -2.2, 2.2, 6.6):
    for z in (1.7, 5.3, 8.9): striplight(x, H - .55, z, 2.0, 'x', hang=.2)
for a, b in (((-1.0, .02), (1.0, 6.9)),):                # trodden way marked on the floor
    for x in (a[0], b[0]): bx(x, .001, 3.6, .08, .002, 6.4, 'paint', YEL, 0)
    for z in (6.8,): bx(0, .001, z, 2.08, .002, .08, 'paint', YEL, 0)
# --- overhead: duct with fume arm, crane beam, pipes, trays
duct((X0 + .2, H - .75, 9.9), (4.5, H - .75, 9.9), .5, .36); tray((X0 + .2, 3.35, .35), (X1 - .2, 3.35, .35), .34, 8, .75)
for z, r, m, t in ((10.55, .05, 'paint', (.10, .30, .17)), (10.42, .03, 'paint', RED), (10.32, .02, 'steel', WHITE), (10.25, .02, 'steel', WHITE)): R.cyl((X0 + .1, 3.0, z), (X1 - .1, 3.0, z), r, m, t, 16); flanges((X0 + .1, 3.0, z), (X1 - .1, 3.0, z), r, 2.6)
for x in (-7.5, -4.5, -1.5, 1.5, 4.5, 7.5): bx(x, 2.92, 10.45, .04, .03, .50, 'steel', r=.004); bx(x, 2.96, 10.7, .04, .20, .04, 'steel', r=.004)
CR = 3.45                                                # crane beam across the room on two runways
for x in (X0 + .35, X1 - .35): bx(x, CR + .20, Z1 / 2, .14, .03, Z1 - .4, 'paint', YEL, .004); bx(x, CR + .10, Z1 / 2, .03, .20, Z1 - .4, 'paint', YEL, .003); bx(x, CR, Z1 / 2, .14, .03, Z1 - .4, 'paint', YEL, .004)
R.piece = 'Crane'; A['pieces']['Crane'] = [0, 0, 6.0]
for y, h, w in ((CR + .22, .03, .16), (CR + .10, .22, .03), (CR - .02, .03, .16)): bx(0, y, 6.0, 17.0, h, w, 'paint', YEL, .004)
for q in (-1, 1): bx(q * 8.5, CR + .28, 6., .25, .12, .5, 'paint', DARK, .01); [wheel((q * 8.65, CR + .27, 6. + e * .17), .055, .05) for e in (-1, 1)]
bx(1.6, CR - .16, 6.0, .42, .20, .28, 'paint', YEL, .02); R.lathe((1.81, CR - .16, 6.), (1, 0, 0), [(.10, 0), (.11, .01), (.11, .24), (.09, .26), (0, .262)], 'paint', DARK, 24); [ring((1.86 + i * .03, CR - .16, 6.), (1, 0, 0), .10, .125, .008, 'paint', DARK, 24) for i in range(6)]; bx(1.32, CR - .15, 6., .16, .26, .2, 'paint', DARK, .01); [wheel((1.6 + e * .14, CR - .03, 6. + q * .06), .035, .02, (0, 0, 1)) for e in (-1, 1) for q in (-1, 1)]
for q in (-.03, .03): chain((1.6 + q, CR - .26, 6.), (1.6 + q, 1.98, 6.), .034)
bx(1.6, 1.93, 6., .12, .12, .06, 'paint', YEL, .012); hook((1.6, 1.88, 6.), .13); R.pipe([(1.35, CR - .28, 6.05), (1.05, 2.6, 6.12), (1.05, 1.5, 6.15)], .010, 'rubber', WHITE, n=8, bend=.2); bx(1.05, 1.38, 6.15, .06, .20, .05, 'plastic', YEL, .01); [R.cyl((1.05, 1.45 - i * .05, 6.175), (1.05, 1.45 - i * .05, 6.185), .014, 'plastic', c, n=12) for i, c in enumerate((RED, BLACK, BLACK))]; R.piece = ''
A.setdefault('moves', []).append(dict(piece='Crane', axis='z', note='runs along the room, z 1..10'))
# --- the piece everybody is working on: a coolant pump on the assembly table under the crane
def pump():
    R.lathe((-.62, .42, 0), (1, 0, 0), [(.12, 0), (.24, .01), (.26, .03), (.26, .09), (.20, .11), (.20, .36), (.26, .38), (.26, .44), (.22, .46)], 'paint', (.10, .26, .42), 40); [bolt((-.50, .42 + math.cos(t) * .232, math.sin(t) * .232), (1, 0, 0), .013) for t in (i * pi / 6 for i in range(12))]
    P = [((.16 + .11 * i / 26), i * 2 * pi / 26) for i in range(27)]                     # volute
    R.loft([[(.02 + math.cos(a) * r * .55, .42 + math.cos(t) * (.20 + math.sin(a) * r * .55), math.sin(t) * (.20 + math.sin(a) * r * .55)) for a in (j * pi / 7 for j in range(14))] for r, t in P], 'paint', (.10, .26, .42)); R.lathe((-.12, .42, 0), (1, 0, 0), [(.22, 0), (.22, .20), (.12, .24), (.12, .36), (.17, .37), (.17, .40), (.10, .402), (.10, .2)], 'paint', (.10, .26, .42), 36); [bolt((.27, .42 + math.cos(t) * .145, math.sin(t) * .145), (1, 0, 0), .011) for t in (i * pi / 4 for i in range(8))]
    for i in range(9): t = i * 2 * pi / 9; c, s = math.cos(t), math.sin(t); R.add([(.10, .42 + c * .03 - s * .005, s * .03 + c * .005), (.24, .42 + c * .04, s * .04), (.20, .42 + math.cos(t + .7) * .098, math.sin(t + .7) * .098), (.08, .42 + math.cos(t + .6) * .098, math.sin(t + .6) * .098)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'steel')
    R.cyl((-.9, .42, 0), (.26, .42, 0), .035, 'steel', n=20); ring((-.80, .42, 0), (1, 0, 0), .036, .085, .05); ring((-.72, .42, 0), (1, 0, 0), .036, .07, .03, 'steel', (1, .7, .3))
    for x in (-.45, .0): bx(x, .10, 0, .10, .20, .46, 'paint', DARK, .01)
    bx(-.22, .03, 0, .72, .06, .52, 'paint', DARK, .01)
put(1.6, 0, 6.0); bx(0, .86, 0, 2.6, .08, 1.3, 'steel', (.55, .55, .55), .006)
for x in (-1.15, 1.15):
    for z in (-.5, .5): bx(x, .41, z, .12, .82, .12, 'paint', MACH, .008); bx(x, .01, z, .22, .02, .22, 'steel', r=.004); [bolt((x + e * .08, .02, z + f * .08), (0, 1, 0), .01) for e in (-1, 1) for f in (-1, 1)]
    bx(x, .24, 0, .08, .08, .9, 'paint', MACH, .006)
bx(0, .24, 0, 2.2, .08, .08, 'paint', MACH, .006); blk(-1.3, 1.3, -.65, .65)
for i in range(6): bx(-1.0 + i * .4, .9002, 0, .022, .0006, 1.28, 'rubber', BLACK, 0)       # T slots
nest(pump, -.1, .90, .02, 0); nest(toolpile, .75, .902, .35, 0, .6, .35, 11, 3); nest(rag, 0, 0, 0, 0, (-.9, .902, .45), (.5, .12, .08), .2, 2); nest(cup, 0, 0, 0, 0, (1.12, .90, -.5)); [nest(ring, 0, 0, 0, 0, (.62 + i * .14, .915, -.42 + (i % 2) * .08), (0, 1, 0), .02 + .006 * i, .045 + .006 * i, .024) for i in range(4)]; nest(R.sign, 0, 0, 0, 0, 'spot1', (-.3, .9005, .3), (0, 1, 0), (0, 0, -1), .5); nest(R.lathe, 0, 0, 0, 0, (.95, .90, -.1), (0, 1, 0), [(.10, 0), (.13, .05), (.125, .05), (.095, .006), (0, .006)], 'steel', WHITE, 26); [bolt((.95 + RN.uniform(-.06, .06), .908, -.1 + RN.uniform(-.06, .06)), (RN.uniform(-1, 1), RN.uniform(0, 1), RN.uniform(-1, 1)), .009, .02) for _ in range(9)]
home(); [nest(stool, x, 0, z) for x, z in ((.5, 7.15), (3.3, 6.4))]
# work lamp on an arm over the table
put(2.75, .90, 5.5); R.lathe((0, 0, 0), (0, 1, 0), [(.06, 0), (.06, .02), (.02, .03)], 'paint', RED, 20); R.pipe([(0, .02, 0), (.08, .42, 0), (-.35, .72, .10)], .010, 'paint', RED, n=10, bend=.02); R.lathe((-.35, .74, .10), (-.25, -1, .15), [(.02, -.03), (.035, 0), (.085, .09), (.088, .10), (.078, .10), (.03, .01)], 'paint', RED, 24); R.lathe((-.372, .655, .113), (-.25, -1, .15), [(.0, .0), (.07, .0)], 'lamp', n=20, caps=(False, False)); home()

# --- right wall: twelve metres of bench, pegboards, vises, grinder, drill
for i, z in enumerate((2.5, 5.0, 7.5)): put(X1 - .42, 0, z, -90); bench(2.4); home()
def peg(w, h):
    bx(0, 0, .02, w, h, .012, 'panel', (1.0, 1.15, 1.05), .002); [bx(0, q * h / 2, .02, w + .03, .03, .03, 'steel', r=.004) for q in (-1, 1)]; [bx(q * w / 2, 0, .02, .03, h, .03, 'steel', r=.004) for q in (-1, 1)]
    def hang(f, x, y, a, *q):
        o = R.M.copy(); R.M = o @ Matrix.Translation((x, y, .034)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Rotation(math.radians(90), 4, 'X'); f(*q); R.M = o; R.cyl((x, y + .02, .02), (x, y + .02, .055), .003, 'steel', n=6)
    x = -w / 2 + .10
    for i in range(9): hang(spanner, x, h * .22 - i * .006, -90, .14 + i * .022, .009 + i * .0016); x += .062
    x += .03
    for i in range(6): hang(driver, x, h * .24, -90, .16 + (i % 3) * .05, (RED, YEL, BLUE)[i % 3]); x += .05
    x += .06
    for i in range(3): hang(hammer, x, h * .16, 90, .26 + i * .04); x += .13
    for i in range(3): hang(pliers, x, h * .22, 90); x += .09
    x = -w / 2 + .2
    for i in range(3): c = (x, -h * .22, .034); R.pipe([V(c) + V((-.14, .02, 0)), V(c) + V((-.14, .08, 0)), V(c) + V((.12, .08, 0)), V(c) + V((.12, .0, 0))], .006, 'steel', n=8, bend=.02); bx(c[0] - .01, c[1] + .012, c[2], .26, .014, .002, 'steel', r=0); bx(c[0] + .15, c[1] + .03, c[2], .035, .10, .025, 'plastic', RED, .008, rot=Matrix.Rotation(-.3, 3, 'Z')); x += .42
    for i in range(4): torus((x, -h * .2, .05), (0, 0, 1), .07 + i * .004, .010, 'rubber', ((3, 3, 3), (12, 3, 1), (2, 5, 10), (10, 8, 2))[i], 26, 8); torus((x + .006, -h * .2, .066), (0, 0, 1), .072, .010, 'rubber', ((3, 3, 3), (12, 3, 1), (2, 5, 10), (10, 8, 2))[i], 26, 8); x += .22
for z in (2.5, 5.0, 7.5): put(X1 - .04, 1.70, z, -90); peg(2.3, .95); home(); R.lamp((X1 - .34, 2.36, z - 1.0), (X1 - .34, 2.36, z + 1.0), (-.25, -1, 0), .06); bx(X1 - .33, 2.39, z, .16, .04, 2.1, 'paint', LO, .008); [bx(X1 - .16, 2.40, z + q * .8, .30, .02, .02, 'steel', r=.003) for q in (-1, 1)]
def grinder():
    bx(0, .03, 0, .16, .06, .16, 'paint', DARK, .01); R.lathe((-.13, .15, 0), (1, 0, 0), [(.05, 0), (.08, .02), (.085, .05), (.085, .21), (.08, .24), (.05, .26)], 'paint', MACH, 28)
    for q in (-1, 1): R.cyl((q * .13, .15, 0), (q * .25, .15, 0), .012, 'steel', n=10); R.lathe((q * .185, .15, 0), (q, 0, 0), [(.02, 0), (.09, 0), (.09, .03), (.02, .03)], 'stone', ((.9, .75, .6), (.6, .7, .8))[q > 0], 30); R.lathe((q * .17, .15, 0), (q, 0, 0), [(.105, 0), (.108, .003), (.108, .058), (.105, .061), (.095, .061), (.095, 0)], 'paint', DARK, 28, caps=(False, False)) if q > 0 else None; bx(q * .20, .13, .115, .06, .008, .05, 'steel', r=.002); bx(q * .20, .27, .09, .08, .06, .003, 'plastic', (.5, .6, .62), .001, rot=Matrix.Rotation(-.5, 3, 'X'))
    [R.cyl((-.02 + i * .03, .04, .08), (-.02 + i * .03, .04, .09), .009, 'plastic', c, n=10) for i, c in enumerate((GREEN, RED))]
def drill():
    bx(0, .02, 0, .30, .04, .42, 'paint', MACH, .012); R.cyl((0, .04, -.13), (0, .86, -.13), .035, 'steel', n=22); bx(0, .34, .03, .28, .03, .28, 'steel', r=.006); bx(0, .33, -.13, .10, .09, .10, 'paint', MACH, .012); bx(0, .80, .02, .20, .24, .44, 'paint', MACH, .03, seg=3); bx(0, .93, -.02, .24, .09, .48, 'paint', YEL, .025, seg=3); R.lathe((0, .68, .10), (0, -1, 0), [(.035, 0), (.035, .07), (.022, .08), (.024, .13), (.012, .15), (.005, .152), (.005, .26), (.001, .27)], 'steel', n=18); R.lathe((.0, .70, -.20), (0, 1, 0), [(.06, 0), (.07, .01), (.07, .16), (.06, .17)], 'paint', DARK, 20)
    for t in (0.3, 2.4, 4.5): a = V((.10, .78, .10)); b = a + V((.05, math.cos(t) * .16, math.sin(t) * .16)); R.cyl(a, b, .006, 'steel', n=8); R.lathe(b, (b - a), [(.008, -.01), (.014, 0), (.012, .02), (0, .024)], 'plastic', BLACK, 12)
    bx(0, .37, .05, .10, .05, .06, 'steel', r=.004); [R.cyl((RN.uniform(-.1, .1), .356, RN.uniform(-.05, .14)), (RN.uniform(-.1, .1), .36, RN.uniform(-.05, .14)), .0015, 'steel', n=5) for _ in range(26)]
def scope(): R.pipe([(0, 0, 0), (0, .3, 0), (.12, .36, .05)], .012, 'steel', n=10, bend=.05); R.lathe((.12, .40, .05), (0, -1, .1), [(.03, 0), (.035, .01), (.035, .12), (.05, .14), (.05, .16)], 'plastic', WHITE, 20); [R.cyl((.12 + q * .03, .40, .06), (.12 + q * .03, .50, .11), .016, 'plastic', BLACK, n=14) for q in (-1, 1)]
def meter(): bx(0, .09, 0, .28, .18, .22, 'plastic', (.6, .58, .5), .012); bx(-.05, .11, .112, .14, .09, .004, 'glow', r=.001); [R.cyl((.07 + (i % 2) * .045, .13 - (i // 2) * .045, .11), (.07 + (i % 2) * .045, .13 - (i // 2) * .045, .125), .013, 'plastic', BLACK, n=12) for i in range(6)]; R.pipe([(.08, .02, .115), (.10, .03, .2), (.2, .005, .3), (.34, .005, .22)], .004, 'rubber', (12, 1, .5), n=6, bend=.05); R.pipe([(.12, .02, .115), (.14, .03, .18), (.24, .005, .36), (.38, .005, .3)], .004, 'rubber', WHITE, n=6, bend=.05)
BX = X1 - .42; TOP = .90
for f, z, a, dx, *q in ((vise, 1.75, -90, -.17), (grinder, 3.3, -90, 0), (vise, 4.4, -90, -.17), (drill, 6.75, -90, .05), (meter, 5.8, -80, .12), (scope, 5.2, -90, .05), (vise, 8.3, -90, -.17), (meter, 7.7, -100, .14)): put(BX + dx, TOP, z, a); f(); home()
for z, n, s in ((2.5, 7, 1), (4.95, 6, 5), (7.5, 8, 9)): put(BX - .08, TOP + .001, z, -90); toolpile(.7, .4, n, s); home()
for z in (2.0, 5.5, 8.0): put(BX + .02, .25, z, -90); case(.6, .30, .36, RN.choice((GREEN, DARK, (.30, .30, .26)))); home(); put(BX, .25, z + .62, -90); openbin(.28, .2, .34, RN.choice((BLUE, RED, YEL))); home()
for i in range(8): put(X1 - .20, TOP, 1.42 + i * .13 if i < 3 else 5.95 + i * .0 + (i - 3) * .125, -90); openbin(.12, .09, .18, (BLUE, RED, YEL, GREEN)[i % 4]); home()
put(X1 - .38, 0, 9.55, -90); drawers(1.1, 1.5, .62, 9, RED); case(.5, .26, .32, DARK) if False else None; home(); blk(X1 - .7, X1 - .05, 9.0, 10.1); put(X1 - .4, 1.5, 9.5, -90); helmet(); home(); put(X1 - .4, 1.5, 9.85, -80); case(.34, .22, .26, (.30, .30, .26)); home()

# --- far wall: lathe, milling machine, printing cell
def lathe_():
    for x in (-.95, .95): bx(x, .36, 0, .52, .72, .56, 'paint', MACH, .02, seg=3); bx(x, .02, 0, .60, .04, .64, 'paint', DARK, .006); bx(x, .40, .285, .36, .42, .012, 'paint', tuple(q * .9 for q in MACH), .006); [bolt((x + e * .15, .40 + f * .18, .291), (0, 0, 1), .007) for e in (-1, 1) for f in (-1, 1)]
    bx(0, .66, 0, 1.4, .05, .62, 'steel', (.6, .6, .6), .01); bx(0, .69, .30, 1.4, .06, .02, 'steel', (.6, .6, .6), .004); [bx(0, .84, z, 2.5, .10, .07, 'steel', r=.008) for z in (-.09, .09)]; bx(0, .78, 0, 2.5, .10, .28, 'paint', MACH, .01)
    bx(-.95, 1.08, 0, .55, .46, .50, 'paint', MACH, .03, seg=3); [R.cyl((-1.10 + i * .13, 1.18 - (i % 2) * .12, .25), (-1.10 + i * .13, 1.18 - (i % 2) * .12, .28), .03, 'steel', n=18) for i in range(3)]; [bx(-1.10 + i * .13, 1.18 - (i % 2) * .12 + .03, .29, .012, .08, .012, 'plastic', BLACK, .004) for i in range(3)]; bx(-.95, .96, .256, .30, .06, .008, 'steel', r=.002); bx(-.78, 1.24, .252, .10, .06, .006, 'glow', r=.001)
    R.lathe((-.675, 1.10, 0), (1, 0, 0), [(.05, 0), (.12, .005), (.125, .015), (.125, .085), (.115, .095), (.04, .095)], 'steel', n=34); [R.box(V((-.57, 1.10 + math.cos(t) * .065, math.sin(t) * .065)), (.05, .06, .03), 'steel', r=.004, rot=Matrix.Rotation(t, 3, 'X')) for t in (0, 2.094, 4.188)]; R.lathe((-.60, 1.10, 0), (1, 0, 0), [(.036, 0), (.036, .30), (.028, .305), (.028, .52), (.033, .525), (.033, .70), (.012, .72)], 'steel', (1, .74, .42), 26)
    bx(.0, .91, 0, .34, .05, .40, 'steel', r=.008); bx(.0, .97, .02, .16, .07, .30, 'paint', MACH, .008); bx(-.02, 1.03, .06, .09, .06, .09, 'steel', r=.005); bx(-.04, 1.075, .0, .016, .014, .14, 'steel', r=.001); [R.cyl((-.02 + e * .025, 1.06, .06 + f * .025), (-.02 + e * .025, 1.09, .06 + f * .025), .006, 'steel', n=6) for e in (-1, 1) for f in (-1, 1)]; bx(.0, .80, .27, .36, .20, .06, 'paint', MACH, .012); ring((-.08, .80, .34), (0, 0, 1), .07, .082, .014, 'steel'); bx(-.08, .80, .33, .15, .012, .012, 'steel', r=.002); R.cyl((-.02, .82, .33), (-.02, .82, .38), .009, 'plastic', BLACK, n=10); ring((.02, .97, .20), (0, 0, 1), .035, .045, .012, 'steel')
    bx(.85, .95, 0, .30, .14, .24, 'paint', MACH, .012); R.cyl((.66, 1.10, 0), (1.05, 1.10, 0), .055, 'paint', MACH, n=24, e=.01); R.cyl((.55, 1.10, 0), (.66, 1.10, 0), .025, 'steel', n=18); R.lathe((.55, 1.10, 0), (-1, 0, 0), [(.022, 0), (.0, .06)], 'steel', n=16); ring((1.08, 1.10, 0), (1, 0, 0), .065, .078, .014, 'steel'); [bx(1.08, 1.10, 0, .010, .14, .012, 'steel', r=.002, rot=Matrix.Rotation(t, 3, 'X')) for t in (0, pi / 2)]
    R.pipe([(.12, .98, -.12), (.14, 1.35, -.14), (.02, 1.36, -.06), (-.08, 1.20, -.02)], .008, 'rubber', (10, 4, 1), n=8, bend=.08); bx(0, 1.15, -.31, 2.3, .75, .012, 'steel', (.65, .65, .65), .003)
    for i in range(70): x, z = RN.uniform(-.55, .4), RN.uniform(-.22, .24); a = RN.uniform(0, 6); R.pipe([(x, .688, z), (x + math.cos(a) * .012, .697, z + math.sin(a) * .012), (x + math.cos(a + 1) * .02, .688, z + math.sin(a + 1) * .02)], .0018, 'steel', (1, .8, .5), n=4, bend=.006, k=1)
    blk(-1.3, 1.3, -.33, .36)
def mill():
    t = (.62, .64, .60); bx(0, .1, 0, 2.3, .2, 1.5, 'paint', DARK, .01); [bx(x, 1.22, 0, .10, 2.04, 1.5, 'paint', t, .015) for x in (-1.10, 1.10)]; bx(0, 1.22, -.70, 2.2, 2.04, .10, 'paint', t, .01); bx(0, 2.20, 0, 2.3, .12, 1.5, 'paint', t, .015); bx(0, .42, .70, 2.2, .46, .10, 'paint', t, .012); bx(0, 1.98, .70, 2.2, .34, .10, 'paint', t, .012); bx(.92, 1.24, .70, .40, 1.2, .10, 'paint', t, .012)
    bx(-.95, 1.24, .74, .30, 1.18, .05, 'paint', (.10, .26, .24), .01); bx(-.70, 1.24, .73, .24, 1.18, .03, 'steel', r=.004); bx(-.56, 1.24, .77, .03, .5, .03, 'steel', r=.008)      # its door pushed open
    bx(.0, .70, 0, 1.9, .10, 1.2, 'steel', (.7, .7, .7), .01); bx(-.1, .80, -.05, 1.1, .10, .5, 'steel', r=.006); [bx(-.1, .851, -.05 + (i - 1.5) * .11, 1.1, .002, .018, 'rubber', BLACK, 0) for i in range(4)]; bx(-.15, 1.55, -.42, .5, .9, .5, 'paint', MACH, .02); bx(-.15, 1.45, -.12, .26, .5, .22, 'paint', MACH, .02); R.lathe((-.15, 1.22, -.08), (0, -1, 0), [(.075, 0), (.08, .02), (.05, .08), (.034, .085), (.034, .14), (.011, .145), (.011, .23), (.009, .232)], 'steel', n=24); bx(-.12, .90, -.05, .34, .10, .22, 'steel', (.9, .92, .95), .003); ring((-.12, .952, -.05), (0, 1, 0), .03, .07, .012, 'steel', (.9, .92, .95)); [bx(-.12 + q * .20, .89, -.05, .05, .07, .10, 'steel', r=.005) for q in (-1, 1)]
    for q in (-1, 1): R.pipe([(-.15 + q * .12, 1.3, -.05), (-.15 + q * .13, 1.12, 0), (-.15 + q * .03, 1.0, -.04)], .009, 'rubber', (1.5, 3, 9), n=8, bend=.06)
    R.lamp((-.9, 2.08, -.4), (.7, 2.08, -.4), (0, -1, .3), .05, on=False); bx(.92, 1.42, .78, .34, .62, .06, 'paint', DARK, .012); scr((.92, 1.56, .82), (0, 0, 1), .26, .20, 'sys'); [bx(.81 + (i % 5) * .055, 1.38 - (i // 5) * .05, .813, .04, .034, .008, 'plastic', RN.choice((WHITE, WHITE, (.8, .35, .05))), .003) for i in range(15)]; R.lathe((.82, 1.19, .81), (0, 0, 1), [(.022, 0), (.022, .012), (.03, .014), (.03, .028), (.02, .032)], 'plastic', RED, 18); [R.lathe((.6, 2.26 + i * .07, .3), (0, 1, 0), [(.03, 0), (.03, .068)], ('plastic', 'glow', 'red')[i] if i else 'plastic', GREEN, 16) for i in range(3)]; nest(R.sign, 0, 0, 0, 0, 'stripes', (.1, .42, .751), (0, 0, 1), w=1.5); blk(-1.15, 1.15, -.75, .8)
def printer():                                            # powder printing cell, half way through a bracket
    t = (.22, .23, .25); bx(0, .45, 0, 1.5, .9, 1.1, 'paint', t, .015); [bx(x, 1.55, z, .08, 1.3, .08, 'paint', t, .008) for x in (-.71, .71) for z in (-.51, .51)]; bx(0, 2.24, 0, 1.5, .12, 1.1, 'paint', t, .015); bx(0, 1.55, -.52, 1.4, 1.3, .04, 'paint', (.5, .5, .48), .004); bx(0, .91, 0, 1.3, .03, .9, 'steel', r=.004); bx(0, .925, 0, .9, .02, .7, 'stone', (1.4, 1.4, 1.4), .003)
    for i in range(9): s = .24 - i * .012; bx(-.12, .94 + i * .014, .02, s * 1.7, .013, s, 'steel', (.95, .97, 1), .003); bx(.16, .94 + i * .014, .02, .10, .013, .30 - i * .018, 'steel', (.95, .97, 1), .003)
    for z in (-.42, .42): R.cyl((-.68, 1.75, z), (.68, 1.75, z), .018, 'steel', n=14)
    bx(.0, 1.75, 0, .10, .10, .9, 'paint', DARK, .01); bx(0, 1.66, .02, .18, .22, .16, 'paint', YEL, .015); R.lathe((0, 1.55, .02), (0, -1, 0), [(.05, 0), (.03, .06), (.01, .08)], 'steel', n=18); R.cyl((0, 1.47, .02), (0, 1.066, .02), .003, 'glow', n=6); R.lathe((0, 1.066, .02), (0, 1, 0), [(.02, 0), (.012, .01), (0, .014)], 'glow', n=12); R.lamp((-.6, 2.17, .3), (.6, 2.17, .3), (0, -1, -.3), .05, on=False)
    [ring((-.3 + i * .06, 1.86 + .0 * i, -.2), (1, 0, .3), .03, .045, .03, 'rubber', n=12) for i in range(9)]; bx(.5, .55, .556, .34, .3, .012, 'paint', DARK, .006); scr((-.3, .62, .562), (0, 0, 1), .42, .26, 'pwr'); [R.cyl((.42 + (i % 3) * .08, .62 - (i // 3) * .09, .56), (.42 + (i % 3) * .08, .62 - (i // 3) * .09, .575), .02, RN.choice(('plastic', 'glow')), DARK, n=12) for i in range(6)]; [nest(bottle, .55 - i * .0, 0, -.8 + 0 * i) for i in ()]; blk(-.75, .75, -.55, .57)
put(-3.1, 0, 10.35, 180); lathe_(); home(); put(1.0, 0, 9.95, 180); mill(); home(); put(4.0, 0, 10.2, 180); printer(); home()
bx(-3.1, .02, 9.5, 2.4, .03, .55, 'rubber', (1.2, 1.2, 1.2), .008); [bx(-4.2 + i * .1, .037, 9.5, .012, .006, .5, 'rubber', (.8, .8, .8), .001) for i in range(23)]
put(5.7, 0, 10.55, 180); drawers(.9, 1.1, .6, 7, (.42, .43, .40)); home(); blk(5.25, 6.15, 10.2, 10.95); put(5.7, 1.1, 10.6, 180); [nest(R.lathe, -.3 + i * .15, 0, 0, 0, (0, 0, 0), (0, 1, 0), [(.012 + .003 * i, 0), (.02 + .003 * i, .01), (.02 + .003 * i, .05), (.008, .06), (.006, .14), (.001, .15)], 'steel', WHITE, 14) for i in range(5)]; home()
put(7.0, 0, 10.6, 180); [nest(bx, -.45 + i * .3, 0, 0, 0, 0, .95, 0, .285, 1.9, .46, 'paint', (.28, .34, .33), .008) for i in range(4)]; [(nest(bx, -.45 + i * .3, 0, .235, 0, 0, .98, 0, .26, 1.78, .012, 'paint', (.30, .37, .35), .005), nest(bx, -.36 + i * .3, 0, .246, 0, 0, 1.0, 0, .02, .10, .02, 'steel', WHITE, .005), [nest(bx, -.45 + i * .3, 1.55 + j * .045, .243, 0, 0, 0, 0, .14, .008, .004, 'rubber', BLACK, 0) for j in range(4)]) for i in range(4)]; home(); blk(6.4, 7.6, 10.35, 10.95); put(6.8, 1.9, 10.6); helmet(WHITE); home()

# --- left: the welding bay behind its curtain
WX, WZ = -6.6, 7.4
for x0, x1, z0, z1 in ((-4.3, -4.3, 5.2, 9.3), (-8.8, -5.9, 5.0, 5.0)):
    R.cyl((x0, 2.35, z0), (x1, 2.35, z1), .02, 'steel', n=12); L = math.hypot(x1 - x0, z1 - z0); n = int(L / .27); [R.cyl((x0, 0, z0), (x0, 2.4, z0), .025, 'paint', DARK, n=12), R.cyl((x1, 0, z1), (x1, 2.4, z1), .025, 'paint', DARK, n=12)]
    for i in range(n):                                    # overlapping strips of dark red film
        u = (i + .5) / n; x, z = x0 + (x1 - x0) * u, z0 + (z1 - z0) * u; al = abs(x1 - x0) > .1; o = .012 * (-1) ** i; P = [((x + (j / 6 - .5) * .32, y, z + o + .012 * math.cos(j * 1.05) + .02 * math.sin(y * 2 + i)) if al else (x + o + .012 * math.cos(j * 1.05) + .02 * math.sin(y * 2 + i), y, z + (j / 6 - .5) * .32)) for y in (2.33, 1.6, .9, .14) for j in range(7)]; R.add(P, [[k * 7 + j, k * 7 + j + 1, k * 7 + j + 8, k * 7 + j + 7] for k in range(3) for j in range(6)] + [[k * 7 + j + 7, k * 7 + j + 8, k * 7 + j + 1, k * 7 + j] for k in range(3) for j in range(6)], 'ceramic', (.42, .045, .015)); [ring((x + (e * .12 if al else o), 2.35, z + (o if al else e * .12)), (1, 0, 0) if al else (0, 0, 1), .022, .028, .008, n=12) for e in (-1, 1)]
blk(-4.36, -4.24, 5.2, 9.3); blk(-8.9, -5.9, 4.94, 5.06)
bx(WX, .80, WZ, 1.7, .05, 1.1, 'steel', (.42, .42, .42), .005); [bx(WX + e * .75, .39, WZ + f * .46, .09, .78, .09, 'paint', DARK, .006) for e in (-1, 1) for f in (-1, 1)]; [R.cyl((WX - .75 + i * .15, .8245, WZ - .45 + j * .15), (WX - .75 + i * .15, .8262, WZ - .45 + j * .15), .012, 'rubber', BLACK, n=8, e=.0002) for i in range(11) for j in range(7)]; blk(WX - .85, WX + .85, WZ - .55, WZ + .55)
bx(WX - .1, .84, WZ, .9, .03, .5, 'steel', (.5, .47, .45), .004); [bx(WX - .1 + e * .3, .97, WZ, .02, .24, .44, 'steel', (.5, .47, .45), .003) for e in (-1, 0, 1)]; R.cyl((WX - .5, 1.02, WZ), (WX + .3, 1.02, WZ), .07, 'steel', (.55, .5, .47), n=24)
for e in (-1, 0, 1): [R.lathe((WX - .1 + e * .3 - .016, .858, WZ - .2 + i * .018), (0, 1, .3), [(.007, 0), (.006, .004), (0, .006)], 'steel', (.8, .6, .4), 6) for i in range(23)]
def arm(p, reach=1.):                                      # welding robot; torch ends at p (local)
    R.lathe((0, 0, 0), (0, 1, 0), [(.26, 0), (.26, .03), (.20, .05), (.19, .30), (.21, .32), (.21, .40), (.17, .44)], 'paint', YEL, 34); [bolt((math.cos(t) * .23, .03, math.sin(t) * .23), (0, 1, 0), .014) for t in (i * pi / 4 for i in range(8))]; S, p = V((0, .62, 0)), V(p); f = V((p.x, 0, p.z)).normalized(); s = f.cross(V((0, 1, 0))); El = S + V((0, .95, 0)) - f * .18; Wr = p + V((0, .42, 0)) - f * .20
    R.box(S - V((0, .10, 0)), (.26, .26, .26), 'paint', YEL, .04, seg=3); 
    def bone(a, b, r0, r1, off): a, b = a + s * off, b + s * off; d = (b - a).normalized(); u = d.cross(s); R.loft([[c + u * math.cos(t) * r + s * math.sin(t) * r * .7 for t in (i * 2 * pi / 18 for i in range(18))] for c, r in ((a, r0 * .8), (a + d * .05, r0), (a.lerp(b, .5), (r0 + r1) * .43), (b - d * .05, r1), (b, r1 * .8))], 'paint', YEL)
    bone(S, El, .13, .10, .13); bone(El, Wr, .10, .06, 0.)
    for c, r, w in ((S, .15, .40), (El, .115, .34), (Wr, .062, .16)): R.lathe(c - s * w / 2, s, [(r * .8, 0), (r, .02), (r, w - .02), (r * .8, w)], 'paint', DARK, 28); [bolt(c - s * (w / 2 - .012) + (f * math.cos(t) + V((0, 1, 0)) * math.sin(t)) * r * .55, -s, .009) for t in (i * pi / 3 for i in range(6))]
    d = (p - Wr).normalized(); R.lathe(Wr, d, [(.04, .04), (.045, .06), (.045, .14), (.028, .16), (.028, .28), (.018, .30), (.016, (p - Wr).length - .03), (.006, (p - Wr).length - .028)], 'steel', n=18); R.pipe([S - f * .2 + V((0, .1, 0)), El - f * .22 + V((0, .1, 0)), El + V((0, .26, 0)), Wr + V((0, .22, 0)), Wr + d * .15 + s * .05], .020, 'rubber', WHITE, n=10, bend=.22)
put(WX - 1.5, 0, WZ + .1); arm((1.45, .97, -.1)); post(0, 0, .27); home(); SPK = V((WX - .05, .955, WZ))
R.piece = 'Sparks'; A['pieces']['Sparks'] = [round(q, 3) for q in SPK]; R.lathe(SPK - V((0, .01, 0)), (0, 1, 0), [(0, 0), (.014, .008), (.012, .022), (0, .034)], 'lamp', n=12)
for i in range(60): t, e, l = RN.uniform(0, 2 * pi), RN.uniform(-.1, 1.1), RN.uniform(.08, .42); v = V((math.cos(t) * math.cos(e), math.sin(e), math.sin(t) * math.cos(e))); a = SPK + v * l; R.cyl(a, a + v * RN.uniform(.012, .05) - V((0, .01, 0)), .0011, 'lamp', n=4, e=.0002)
R.piece = ''; A['moves'].append(dict(piece='Sparks', axis='flicker', note='only while the arm welds')); A['lamps'].append([round(SPK.x - .02, 3), .97, round(SPK.z, 3), round(SPK.x + .02, 3), .97, round(SPK.z, 3), .02, 0, 1, 0]) if False else None
R.lathe((WX, 2.05, WZ - .1), (0, -1, 0), [(.12, -.2), (.13, -.1), (.36, .12), (.37, .14), (.355, .14), (.12, -.09)], 'steel', (.6, .6, .6), 34); R.pipe([(WX, 2.2, WZ - .1), (WX, 2.9, WZ - .1), (WX - .3, 3.45, 9.2), (WX - .3, H - .75, 9.7)], .12, 'steel', (.62, .62, .62), n=20, bend=.35); [ring((WX, 2.3 + i * .05, WZ - .1), (0, 1, 0), .115, .132, .02, 'rubber', n=20) for i in range(9)]
put(-8.55, 0, 9.6, 90); [nest(bottle, -.26 + i * .26, 0, 0, 0, 1.45, .11, t, c) for i, (t, c) in enumerate((((.30, .32, .35), GREEN), ((.42, .30, .10), RED), ((.12, .20, .32), WHITE)))]; [bx(0, y, .02, .9, .03, .28, 'steel', r=.004) for y in (.5, 1.05)] if False else None; [chain((-.42, y, .13), (.42, y, .13), .03) for y in (.62, 1.08)]; bx(0, .85, -.17, .95, 1.1, .03, 'paint', DARK, .005); blk(-.45, .45, -.2, .16); home()
put(-8.4, 0, 6.1, 90); bx(0, .42, 0, .46, .62, .62, 'paint', RED, .02); bx(0, .5, .315, .38, .36, .01, 'paint', DARK, .004); [R.cyl((-.10 + i * .10, .58, .32), (-.10 + i * .10, .58, .345), .025, 'plastic', BLACK, n=16) for i in range(3)]; bx(0, .68, .322, .2, .05, .004, 'glow', r=.001); [castor(e * .18, f * .24) for e in (-1, 1) for f in (-1, 1)]; R.pipe([(-.12, .30, .32), (-.12, .28, .5), (-.05, .02, .8), (.5, .02, 1.0), (.9, .02, .7), (1.2, .3, .5)], .014, 'rubber', WHITE, n=8, bend=.18); R.pipe([(.12, .30, .32), (.12, .28, .46), (.2, .02, .7), (.8, .02, 1.25), (1.3, .02, 1.2)], .014, 'rubber', (10, 1.5, .5), n=8, bend=.18); rail([(-.2, .72, -.28), (-.2, .92, -.30), (.2, .92, -.30), (.2, .72, -.28)], .012, 'steel', WHITE); blk(-.24, .24, -.32, .33); home()
put(-8.93, 1.65, 7.6, 90); [R.cyl((e * .25, 0, 0), (e * .25, 0, .07), .008, 'steel', n=8) for e in (-1, 1)]
for e in (-1, 1): nest(bx, e * .25, -.14, .10, 0, 0, 0, 0, .24, .34, .10, 'plastic', DARK, .04, None, 4); nest(bx, e * .25, -.10, .153, 0, 0, 0, 0, .13, .10, .012, 'ceramic', (.03, .05, .04), .004)
home(); beacon(X0 + .15, 3.3, 5.4, (1, 0, 0)); put(X0 + .16, 0, 4.45, 90); extinguisher(); home()

# --- left of the door: stock of bars, tubes and sheets
def stock():
    for x in (-1.5, 0, 1.5):
        bx(x, 1.25, -.22, .10, 2.5, .10, 'paint', DARK, .006); bx(x, .03, .05, .12, .06, .7, 'paint', DARK, .006)
        for y in (.45, .85, 1.25, 1.65, 2.05): bx(x, y, .08, .07, .06, .52, 'paint', YEL, .006); bx(x, y + .06, .33, .07, .08, .025, 'paint', YEL, .005)
    for y, r, m, t, n in ((.48, .045, 'steel', (.6, .55, .5), 5), (.88, .03, 'steel', WHITE, 7), (1.28, .022, 'steel', (1, .6, .32), 9), (1.68, .035, 'steel', (.85, .88, .92), 6), (2.08, .025, 'paint', (.12, .2, .3), 8)):
        for i in range(n):
            z, L = -.13 + i * (.42 / n), RN.uniform(3.2, 3.8); a, b = V((-1.9 + RN.uniform(0, .25), y + r + (r * 1.6 if i % 3 == 2 else 0), z)), V((L - 1.9, y + r + (r * 1.6 if i % 3 == 2 else 0), z)); R.cyl(a, b, r, m, t, n=14)
            if i % 2: R.lathe(b + V((.0005, 0, 0)), (1, 0, 0), [(0, 0), (r * .8, 0)], 'rubber', BLACK, 14, caps=(False, False)); R.lathe(a - V((.0005, 0, 0)), (-1, 0, 0), [(0, 0), (r * .8, 0)], 'rubber', BLACK, 14, caps=(False, False))
    blk(-1.95, 1.95, -.28, .36)
put(-5.0, 0, .55); stock(); home()
for i in range(7): bx(-7.9 + i * .035, .95, .55 + i * .02, .012, 1.8, 1.0, 'steel', tuple(q * RN.uniform(.6, 1) for q in ((.9, .7, .5), WHITE)[i % 2]), .002, rot=Matrix.Rotation(.10, 3, 'Z'))
blk(-8.2, -7.5, .1, 1.2); bx(-7.75, .05, .6, .9, .10, 1.1, 'paint', DARK, .006)
put(-3.0 + .0, 0, 2.6, 0); home()
# saw horses with a hull panel being beaten straight
put(-5.4, 0, 3.1, 6); [([R.pipe([(x + e * .20, 0, z), (x + e * .05, .74, z)], .02, 'paint', YEL, n=8) for e in (-1, 1) for z in (-.38, .38)], bx(x, .76, 0, .10, .06, .95, 'paint', WOOD, .006)) for x in (-.7, .7)]
n = 22; G = [(-1.15 + 2.3 * i / n, .795 + .035 * math.exp(-((i / n - .6) ** 2 + (j / n - .45) ** 2) * 60) - .02 * math.exp(-((i / n - .3) ** 2 + (j / n - .6) ** 2) * 90), -.55 + 1.1 * j / n) for j in range(n + 1) for i in range(n + 1)]; R.add(G, [[j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1] for j in range(n) for i in range(n)], 'steel', (.8, .82, .85)); bx(0, .785, 0, 2.3, .006, 1.1, 'steel', (.5, .5, .5), .001); [R.cyl((-1.08 + i * .24, .793, z), (-1.08 + i * .24, .799, z), .012, 'steel', n=8) for i in range(10) for z in (-.5, .5)]; nest(hammer, .5, .85, .2, 40); nest(rag, 0, 0, 0, 0, (-.7, .797, .3), (.2, .3, .4), .22, 4); blk(-1.15, 1.15, -.55, .55); home()
# --- right of the door: board, parts trolley, bins
put(3.0, 1.75, .03); board(1.5, 1.0); home(); R.sign('note1', (1.75, 1.62, .05), (0, 0, 1), turn=5); scr((4.9, 1.85, .07), (0, 0, 1), 1.1, .62, 'log'); put(6.6, 0, .30); drawers(1.0, 1.35, .5, 8, BLUE); home(); blk(6.1, 7.1, .04, .58); put(7.9, 0, .32)
shelving(1.3, 2.0, .45, (.12, .52, .92, 1.32, 1.72), GREY, YEL); [nest(openbin, -.5 + i * .2, y, .02, 0, .18, .15, .36, (BLUE, RED, YEL, GREEN)[(i + int(y * 10)) % 4]) for y in (.12, .52, .92, 1.32) for i in range(6)]; [nest(carton, -.35 + i * .5, 1.72, 0, RN.uniform(-6, 6), .4, .24, .3) for i in range(2)]; blk(-.68, .68, -.25, .25); home()
put(3.6, 0, 2.6, 25); [bx(0, y, 0, .9, .03, .55, 'steel', r=.006) for y in (.22, .55, .86)]; [bx(e * .43, .5, f * .25, .03, .80, .03, 'paint', RED, .004) for e in (-1, 1) for f in (-1, 1)]; [castor(e * .4, f * .22, .06) for e in (-1, 1) for f in (-1, 1)]; rail([(.44, .86, -.22), (.56, .98, -.22), (.56, .98, .22), (.44, .86, .22)], .013, 'steel', WHITE); nest(toolpile, 0, .876, 0, 0, .6, .35, 9, 12); nest(case, -.1, .565, 0, 0, .5, .24, .34, DARK); nest(openbin, -.2, .235, 0, 0, .3, .2, .4, YEL); nest(drum, .22, .235, 0, 0, .24, .10, RED, False); blk(-.45, .45, -.28, .28); home()
for n_, x, z, w, t in (('spot1', -2.8, 8.6, 1.4, 20), ('spot2', 4.6, 7.6, 1.2, 80), ('spot1', -6.4, 6.2, 1.5, 200), ('spot2', 1.6, 7.5, 1.0, 10), ('spot1', 6.9, 3.4, 1.2, 130), ('spot2', -2.9, 9.0, .9, 160)): R.sign(n_, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .0022, t)
for i in range(60): bolt((RN.uniform(-4, 8), .001, RN.uniform(6.9, 9.2)), (0, 1, 0), RN.choice((.005, .008)), .006) if i < 9 else R.pipe([(q := V((RN.gauss(-3.1, .7), .003, RN.gauss(9.6, .25)))), q + V((.015, .006, .01)), q + V((.02, 0, .025))], .0018, 'steel', (1, .8, .5), n=4, bend=.005, k=1)
beacon(X1 - .15, 3.35, 5.5, (-1, 0, 0)); put(X1 - .1, 1.6, .9, -90); hosereel((.12, .3, .5)); home()
A['wish'] = ['공작실', '용접 중 직접 보지 말 것', '보안경 착용', '공구는 제자리에', '수리 대기', '수리 완료', '크레인 허용 2 t']
A['views'] = [[(-.3, 1.66, .5), (2.2, 1.1, 8)], [(.2, 1.66, 8.4), (8.5, 1.2, 4.2)], [(-5.1, 1.62, 5.15), (-7.0, .95, 7.9)], [(3.4, 1.6, 7.5), (.8, .95, 5.4)], [(-1.2, 1.6, 7.6), (-2.4, 1.0, 10.6)], [(8.0, 1.75, 1.2), (-6, 1.0, 6.5)]]
done('workshop', eyelist(X0, X1, 0, Z1, H) + [(WX, 1.66, WZ + 1.1), (WX - .9, 1.5, WZ - 1.2), (-5.0, 1.6, 8.5)])
