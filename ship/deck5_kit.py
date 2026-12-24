"""Things the rooms of deck 5 share (room_dome, room_astronomy, room_radar, room_sensors, room_wc5). Objects are built where at() stands: the wall behind them at z = 0, the room towards +z."""
import random
from contextlib import contextmanager
from room_kit import *
R = None; RN = random.Random(5)
BLUE = (.035, .13, .34); BRASS = (1.25, .82, .36); COPPER = (1.15, .55, .33); WOOD = (.20, .085, .035); PALE = (.62, .65, .68); NIGHT = (.030, .042, .065); PAPER = (1.15, 1.12, 1.0); WARM = (.80, .77, .68); GREENP = (.10, .30, .17); REDP = (.50, .06, .035); YEL = (.80, .46, .03)


def begin(seed):
    global R, RN; R = Room(seed); RN = random.Random(seed); R.A.update(moves=[], views=[], wish=[]); return R
@contextmanager
def at(x=0, y=0, z=0, yaw=0., pitch=0., roll=0.):
    old = R.M; R.M = old @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Y') @ Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Z')
    try: yield
    finally: R.M = old
@contextmanager
def piece(name, pivot, move):
    old = R.piece; R.piece = name; R.A['pieces'][name] = [round(q, 3) for q in R.M @ V(pivot)]; R.A['moves'].append(dict(piece=name, **move))
    try: yield
    finally: R.piece = old
def blk(x0, x1, z0, z1, ease=0.):
    P = [R.M @ V((x, 0, z)) for x in (x0, x1) for z in (z0, z1)]; R.block(min(p.x for p in P), max(p.x for p in P), min(p.z for p in P), max(p.z for p in P), ease)
def post(x, z, r): p = R.M @ V((x, 0, z)); R.A['posts'].append([round(p.x, 3), round(p.z, 3), r])
def scr(p, n, w, h, kind, up=(0, 1, 0)):
    R.screen(p, n, w, h, kind, up); s = R.A['screens'][-1]; T = R.M.to_3x3(); s['p'] = [round(q, 3) for q in R.M @ V(s['p'])]; s['n'] = [round(q, 3) for q in T @ V(s['n'])]; s['u'] = [round(q, 3) for q in T @ V(s['u'])]
def dim(t, k=None): k = k or RN.uniform(.93, 1.05); return tuple(q * k for q in t)
def screw(p, n, r=.006): p, n = V(p), V(n); R.lathe(p, n, [(r, 0), (r, .0025), (r * .7, .0035)], 'steel', n=8, caps=(False, True))
def bolt(p, n, r=.014, t=WHITE): p, n = V(p), V(n).normalized(); R.lathe(p, n, [(r * 1.5, 0), (r * 1.5, .003), (r, .0035), (r, r), (r * .8, r * 1.15)], 'steel', t, 6, caps=(False, True))
def torus(o, ax, rad, r, mat, tint=WHITE, n=48, m=10, a0=0., a1=360., sq=None):
    """a ring, or a part of one; sq: (radial half, axial half) for a flat band instead of a round bar"""
    o, ax = V(o), V(ax).normalized(); u = ax.orthogonal().normalized() if abs(ax.y) < .9 else V((1, 0, 0)); w = ax.cross(u); G = []; full = a1 - a0 > 359.9
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n); d = u * math.cos(t) + w * math.sin(t); c = o + d * rad
        G.append([c + d * a + ax * b for a, b in ((sq[0], sq[1]), (-sq[0], sq[1]), (-sq[0], -sq[1]), (sq[0], -sq[1]))] if sq else [c + d * math.cos(a) * r + ax * math.sin(a) * r for a in (j * 2 * pi / m for j in range(m))])
    R.loft(G, mat, tint, (not full, not full))
def beam(P, up, w, h, mat, tint=WHITE, caps=(True, True)):
    """a bar with a rectangular section along the points; up: its high side at every point"""
    P = [V(p) for p in P]; G = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); q = V(up[i] if isinstance(up, list) else up); q = (q - t * q.dot(t)).normalized(); s = t.cross(q); G.append([p + s * w / 2 + q * h / 2, p - s * w / 2 + q * h / 2, p - s * w / 2 - q * h / 2, p + s * w / 2 - q * h / 2])
    vol = sum((G[0][0] - G[0][2]).cross(G[0][1] - G[0][3])[k] * (P[1] - P[0])[k] for k in range(3)); R.loft(G if vol < 0 else [g[::-1] for g in G], mat, tint, caps)
def cable(P, r=.006, tint=(1.6, 1.6, 1.6), n=8, bend=.05): R.pipe(P, r, 'rubber', tint, n=n, bend=bend, k=4)
def sag(a, b, drop, r=.006, tint=(1.6, 1.6, 1.6), k=12, n=7):
    a, b = V(a), V(b); R.pipe([a + (b - a) * t - V((0, drop * 4 * t * (1 - t), 0)) for t in (i / k for i in range(k + 1))], r, 'rubber', tint, n=n, bend=.001, k=1)

# ------------------------------------------------------------------ the shell
def lining(a, b, H, bands, holes=(), panel=1.2, mat='paint', back=True, bolts=True):
    """walls of loose panels before a dark backing. bands: (from, to, paint[, material]); holes: (from, to, low, high) along the wall"""
    a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); rot = Matrix((d, V((0, 1, 0)), n)).transposed(); k = max(1, round(L / panel)); w = L / k
    if back: R.wall((a.x, a.z), (b.x, b.z), 0, H, 'rubber', BLACK, holes)
    for q in bands:
        y0, y1, t = q[:3]; m = q[3] if len(q) > 3 else mat; thin = y1 - y0 < .2; step = [(0, L)] if thin else [(i * w + .006, (i + 1) * w - .006) for i in range(k)]
        for p0, p1 in step:
            todo = [(p0, p1, y0 + .006, y1 - .006)]
            for h in holes:
                g = .05; nx = []
                for x0, x1, v0, v1 in todo:
                    hx0, hx1, hy0, hy1 = h[0] - g, h[1] + g, h[2] - g, h[3] + g
                    if hx0 >= x1 or hx1 <= x0 or hy0 >= v1 or hy1 <= v0: nx.append((x0, x1, v0, v1)); continue
                    nx += [(x0, hx0, v0, v1), (hx1, x1, v0, v1), (max(x0, hx0), min(x1, hx1), v0, hy0), (max(x0, hx0), min(x1, hx1), hy1, v1)]
                todo = [q for q in nx if q[1] - q[0] > .02 and q[3] - q[2] > .015]
            for x0, x1, v0, v1 in todo:
                R.box(a + d * (x0 + x1) / 2 + V((0, (v0 + v1) / 2, 0)) + n * .012, (x1 - x0, v1 - v0, .024), m, dim(t) if not thin else t, .006, rot=rot, seg=1 if thin else 2, skip=('-z',) if not d.z and n.z > 0 else ())
                if bolts and v1 - v0 > .4 and x1 - x0 > .4: [screw(a + d * x + V((0, y, 0)) + n * .024, n, .007) for x in (x0 + .05, x1 - .05) for y in (v0 + .06, v1 - .06)]
def doorway(tint, stripe=BLUE, w=1.0, h=2.1, t0=-.30, t1=.03):
    """the way in, at x = 0 in the wall z = 0: lining, threshold and the sliding leaf"""
    m, L = (t0 + t1) / 2, t1 - t0 + .03
    for q in (-1, 1):
        R.box((q * (w / 2 + .03), h / 2, m), (.06, h, L), 'steel', r=.006); R.box((q * (w / 2 + .10), h / 2 + .04, t1 + .012), (.10, h + .08, .03), 'steel', r=.005); [bolt((q * (w / 2 + .10), y, t1 + .027), (0, 0, 1), .009) for y in (.15, .6, 1.05, 1.5, 1.95)]
    R.box((0, h + .03, m), (w + .12, .06, L), 'steel', r=.006); R.box((0, h + .08, t1 + .012), (w + .3, .10, .03), 'steel', r=.005); R.box((0, -.012, m), (w, .03, L), 'steel', r=.003); R.box((0, h + .22, t1 + .03), (.42, .10, .06), 'plastic', DARK, .008); R.box((0, h + .22, t1 + .062), (.34, .012, .006), 'glow', r=.001)
    with piece('Slide', (0, 0, -.15), dict(kind='slide', axis='x', c=0, t=-.15, w=w)):
        R.box((0, h / 2, -.15), (w + .05, h - .012, .05), 'paint', tint, .008)
        for q in (-1, 1):
            z = -.15 + q * .026; R.box((0, .16, z), (w - .06, .24, .004), 'steel', r=.001); R.box((0, 1.42, z), (.34, .52, .008), 'steel', r=.002); R.box((0, 1.42, z + q * .002), (.29, .47, .008), 'plastic', (.05, .07, .09), .002); R.box((w * .36, 1.05, z + q * .010), (.05, .22, .022), 'steel', r=.006); R.box((0, .98, z), (w + .05, .10, .002), 'paint', stripe, 0)
    with at(w / 2 + .32, 1.18, t1): R.box((0, 0, .012), (.10, .16, .024), 'plastic', DARK, .006); R.box((0, .03, .026), (.06, .05, .004), 'glow', r=.001); R.box((0, -.04, .026), (.05, .04, .006), 'steel', r=.002)
    R.floor(-w / 2, w / 2, t0 - .1, .5)
def ribs(xs, z0, z1, H, tint=DARK, w=.20, d=.10, walls=True):
    """frames of the ship across the room"""
    for x in xs:
        R.box((x, H - .07, (z0 + z1) / 2), (w, .14, z1 - z0), 'paint', tint, .012)
        for z, s in ((z0, 1), (z1, -1)) if walls else (): R.box((x, H / 2, z + s * d / 2), (w, H, d), 'paint', tint, .012); [bolt((x + q * w * .32, y, z + s * d), (0, 0, s), .009) for q in (-1, 1) for y in (.2, .8, 1.4, 2.0, H - .35)]; R.box((x, 1.5, z + s * (d + .0005)), (.05, .7, .002), 'paint', BLUE, 0)
def cove(P, holes=(), tint=WHITE):
    for (ax, az), (bx, bz) in zip(P, P[1:] + P[:1]):
        a, b = V((ax, 0, az)), V((bx, 0, bz)); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); rot = Matrix((d, V((0, 1, 0)), n)).transposed()
        for s0, s1 in ([(0, L)] if not (holes and az == bz == 0) else [(0, holes[0] - ax), (holes[1] - ax, L)]): R.box(a + d * (s0 + s1) / 2 + n * .030 + V((0, .05, 0)), (s1 - s0, .10, .014), 'steel', tint, .003, rot=rot)
def redline(a, b, n): R.lamp(a, b, n, .018, 'red', False)
def pipes(a, b, L, axis='x', every=1.6, hang=.10):
    """runs from a to b along the ceiling. L: (sideways, height, radius, material, paint)"""
    for o, y, r, m, t in L:
        p, q = (V((a, y, o)), V((b, y, o))) if axis == 'x' else (V((o, y, a)), V((o, y, b))); d = (q - p).normalized(); R.cyl(p, q, r, m, t, 16); n = max(1, int((q - p).length / every))
        for i in range(n):
            c = p + (q - p) * (i + .5) / n; R.box(c + V((0, hang / 2, 0)), (.03, hang, r * 2 + .014) if axis == 'x' else (r * 2 + .014, hang, .03), 'steel', r=.003)
            if i % 2: c += d * .4; R.lathe(c, d, [(r, -.05), (r + .010, -.048), (r + .010, -.012), (r + .002, -.01), (r + .002, .01), (r + .010, .012), (r + .010, .048), (r, .05)], 'steel', n=16, caps=(False, False))
def duct(a, b, w, h, tint=(.8, .82, .84), axis='x', outs=0):
    a, b = V(a), V(b); L = (b - a).length; c = (a + b) / 2; R.box(c, (L, h, w) if axis == 'x' else (w, h, L), 'steel', tint, .01); k = max(2, round(L / 1.25)); d = (b - a) / L
    for i in range(k + 1): R.box(a + d * (L * min(max(i / k, .012), .988)), (.03, h + .05, w + .05) if axis == 'x' else (w + .05, h + .05, .03), 'steel', dim(tint, .8), .003)
    for i in range(outs):
        p = a + d * L * (i + .5) / outs
        with at(p.x, p.y - h / 2, p.z, 0 if axis == 'x' else 90, 90): vent(.42, .16)
def vent(w, h, tint=(.8, .8, .8), mat='steel'):
    for q in (-1, 1): R.box((q * w / 2, 0, .008), (.022, h + .022, .016), mat, tint, .003, seg=1); R.box((0, q * h / 2, .008), (w, .022, .016), mat, tint, .003, seg=1)
    n = max(3, int(h / .022)); [R.box((0, -h / 2 + h * (i + .5) / n, .006), (w - .01, .003, .014), mat, tint, 0, Matrix.Rotation(.6, 3, 'X')) for i in range(n)]; R.quad((-w / 2, -h / 2, .001), (w / 2, -h / 2, .001), (w / 2, h / 2, .001), (-w / 2, h / 2, .001), 'rubber', BLACK)

# ------------------------------------------------------------------ furniture and what lies about
def chair(tint=(.10, .13, .17), arms=True, y=.47):
    """swivels; whoever sits looks towards -z"""
    for i in range(5):
        t = i * 2 * pi / 5 + .3; c = V((math.cos(t), 0, math.sin(t))); beam([c * .03 + V((0, .115, 0)), c * .17 + V((0, .105, 0)), c * .29 + V((0, .075, 0))], (0, 1, 0), .045, .03, 'steel', (.5, .5, .5)); s = c.cross(V((0, 1, 0))); p = c * .285 + V((0, .028, 0)); [R.cyl(p + s * q * .008, p + s * q * .024, .028, 'rubber', WHITE, 14) for q in (-1, 1)]; R.cyl(p, p + V((0, .05, 0)), .009, 'steel', n=8)
    R.cyl((0, .09, 0), (0, .28, 0), .034, 'plastic', DARK, 16); R.cyl((0, .28, 0), (0, y - .04, 0), .020, 'steel', n=14); R.box((0, y - .035, 0), (.26, .035, .26), 'steel', (.45, .45, .45), .008); R.box((0, y + .015, 0), (.49, .085, .47), 'cloth', tint, .035, seg=3); R.box((.17, y - .05, .02), (.14, .010, .016), 'plastic', DARK, .003)
    beam([(0, y - .02, .16), (0, y + .02, .29), (0, y + .20, .295), (0, y + .34, .30)], [(0, 1, 0), (0, .7, .7), (0, 0, 1), (0, 0, 1)], .07, .018, 'steel', (.5, .5, .5)); r = Matrix.Rotation(.14, 3, 'X'); R.box((0, y + .38, .265), (.44, .54, .075), 'cloth', tint, .034, r, 3); R.box((0, y + .22, .235), (.36, .17, .05), 'cloth', dim(tint, .85), .024, r, 3)
    for q in (-1, 1) if arms else (): R.pipe([(q * .20, y - .03, .02), (q * .275, y - .03, .02), (q * .275, y + .20, .02)], .012, 'steel', (.5, .5, .5), 10, .04); R.box((q * .275, y + .21, .0), (.065, .026, .26), 'plastic', DARK, .012, seg=3)
def stool(tint=DARK, h=.62):
    R.cyl((0, h, 0), (0, h + .055, 0), .175, 'cloth', tint, 28, .02); R.cyl((0, h - .015, 0), (0, h, 0), .16, 'steel', n=24); torus((0, .22, 0), (0, 1, 0), .175, .009, 'steel', n=32, m=8)
    for i in range(4): t = i * pi / 2 + pi / 4; c = V((math.cos(t), 0, math.sin(t))); R.cyl(c * .12 + V((0, h - .01, 0)), c * .215 + V((0, .012, 0)), .012, 'steel', n=10); R.cyl(c * .217, c * .215 + V((0, .02, 0)), .016, 'rubber', n=10)
def mug(tint=(.35, .55, .62), full=True):
    R.lathe((0, 0, 0), (0, 1, 0), [(.034, 0), (.037, .003), (.040, .092), (.0385, .094), (.0365, .090), (.0335, .008), (0, .008)], 'ceramic', tint, 24, caps=(True, False)); R.pipe([(.038, .078, 0), (.066, .076, 0), (.064, .03, 0), (.036, .024, 0)], .0052, 'ceramic', tint, 8, .018, 4)
    if full: R.lathe((0, .074, 0), (0, 1, 0), [(.0362, 0), (0, .0004)], 'water', (.12, .05, .02), 20, caps=(False, False))
def paper(n=3, w=.21, h=.297, print_=True):
    for i in range(n):
        with at(RN.uniform(-.02, .02), .0006 + i * .0008, RN.uniform(-.02, .02), RN.uniform(-14, 14)):
            R.box((0, 0, 0), (w, .0006, h), 'cloth', PAPER, 0)
            if print_ and i == n - 1: [R.quad((-w * .4, .0009, -h * .4 + k * .017), (-w * .4, .0009, -h * .4 + k * .017 + .005), (-w * .4 + w * RN.uniform(.35, .8), .0009, -h * .4 + k * .017 + .005), (-w * .4 + w * .1 + w * RN.uniform(.25, .7), .0009, -h * .4 + k * .017), 'plastic', (.12, .12, .14)) for k in range(14)]
def clipboard(): R.box((0, .003, 0), (.23, .005, .32), 'paint', WOOD, .002); R.M = R.M @ Matrix.Translation((0, .006, .005)); paper(2, .20, .28); R.box((0, .005, -.145), (.10, .010, .03), 'steel', r=.003)
def pen(t=(.05, .10, .4)): R.cyl((0, .0045, -.065), (0, .0045, .055), .0045, 'plastic', t, 8); R.lathe((0, .0045, .055), (0, 0, 1), [(.0045, 0), (.001, .014)], 'steel', n=8)
def book(w=.03, h=.23, d=.16, t=(.3, .1, .05)): R.box((0, h / 2, 0), (w, h, d), 'cloth', t, .003, seg=1); R.box((0, h / 2, -.004), (w - .006, h - .008, d + .0), 'cloth', PAPER, 0) if False else None; R.box((0, h * .78, d / 2 + .0005), (w * .9, .012, .001), 'paint', BRASS, 0); R.box((0, h * .22, d / 2 + .0005), (w * .9, .006, .001), 'paint', BRASS, 0)
def books(w, hmax=.27):
    x = 0
    while x < w - .05:
        b = RN.uniform(.018, .05); lean = RN.random() < .07
        if RN.random() < .08: x += RN.uniform(.03, .10); continue
        with at(x + b / 2 + (.03 if lean else 0), 0, RN.uniform(-.008, .008), 0, 0, 9 if lean else 0): book(b, RN.uniform(.19, hmax), RN.uniform(.14, .18), RN.choice(((.28, .06, .04), (.05, .10, .20), (.07, .16, .10), (.32, .22, .10), (.12, .12, .13), (.45, .40, .30), (.20, .07, .14))))
        x += b + .002 + (.05 if lean else 0)
def keyboard(cols=15, rows=5, tint=(.16, .17, .18)):
    p = .0185; w, d = cols * p + .03, rows * p + .03; R.box((0, .009, 0), (w, .016, d), 'plastic', tint, .005)
    for j in range(rows):
        i = 0
        while i < cols: k = 5 if j == rows - 1 and i == 4 else 1; R.box(((i + k / 2) * p - cols * p / 2, .0195, (j + .5) * p - rows * p / 2), (p * k - .003, .008, p - .003), 'plastic', dim(tint, 2.6) if (i + j) % 7 else (.10, .28, .42), .0015, seg=1, skip=('-y',)); i += k
def knobs(w, h, nx, ny, lit=.25):
    """a field of switches lying in x, y and pointing to +z"""
    for i in range(nx):
        for j in range(ny):
            x, y = (i + .5) / nx * w - w / 2, (j + .5) / ny * h - h / 2; q = RN.random(); s = min(w / nx, h / ny)
            if q < lit: R.box((x, y, .004), (s * .55, s * .38, .008), RN.choice(('glow', 'glow', 'red')), r=.0015, seg=1)
            elif q < .5: R.lathe((x, y, 0), (0, 0, 1), [(s * .34, 0), (s * .34, .004), (s * .26, .005), (s * .23, .020), (s * .20, .022)], 'plastic', RN.choice((DARK, (.5, .5, .5), (.55, .12, .05))), 14); R.box((x, y + s * .13, .0225), (.002, s * .16, .001), 'plastic', WHITE, 0)
            elif q < .75: R.lathe((x, y, 0), (0, 0, 1), [(.008, 0), (.008, .004), (.005, .006)], 'steel', n=8); u = RN.choice((-1, 1)) * .4; R.cyl((x, y, .005), (x, y + .018 * u, .024), .0028, 'steel', n=6, r1=.004)
            else: R.box((x, y, .005), (s * .6, s * .6, .010), 'plastic', RN.choice(((.5, .5, .48), (.5, .5, .48), (.12, .3, .14), (.6, .35, .05))), .002, seg=1)
            if s > .035: R.box((x, y - s * .42, .0006), (s * .5, .003, .0008), 'plastic', (.75, .75, .72), 0)
def headset():
    """lies on its side"""
    torus((0, .04, 0), (0, 1, 0), .082, .006, 'plastic', DARK, 24, 8, 0, 180); [(R.cyl((q * .083, .04, -.005), (q * .058, .04, -.005), .038, 'plastic', (.18, .19, .20), 20, .006), R.cyl((q * .060, .04, -.005), (q * .046, .04, -.005), .036, 'cloth', DARK, 20, .006)) for q in (-1, 1)]; R.pipe([(.075, .03, -.02), (.09, .02, -.09), (.03, .015, -.13)], .003, 'plastic', DARK, 6, .04); R.cyl((.035, .015, -.127), (.018, .015, -.135), .007, 'rubber', n=10); cable([(-.075, .03, .02), (-.10, .006, .08), (-.02, .005, .16), (.12, .005, .12)], .0025, bend=.05)
def rack(w=.6, h=2.0, d=.7, seed=0, tint=(.10, .11, .12), door=False):
    """a cabinet of plug-in units"""
    q = random.Random(seed); R.box((0, h / 2, (d - .03) / 2), (w, h, d - .03), 'paint', tint, .008); R.box((0, .05, d - .02), (w - .02, .09, .03), 'rubber', r=.003)
    for s in (-1, 1): R.box((s * (w / 2 - .02), h / 2, d - .012), (.035, h - .02, .03), 'paint', dim(tint, 1.5), .004)
    y = .13; iw = w - .09
    while y < h - .16:
        k = q.choice((1, 1, 2, 2, 3, 4)); u = k * .0445
        if y + u > h - .06: break
        c = y + u / 2; z = d - .012; t = q.choice(((.16, .17, .18), (.16, .17, .18), (.42, .43, .42), (.06, .07, .08))); R.box((0, c, z), (iw, u - .004, .02), 'paint', t, .003, seg=1); [screw((s * (iw / 2 - .012), c, z + .010), (0, 0, 1), .005) for s in (-1, 1)]; f = q.random()
        if k > 1 and f < .4:
            for s in (-1, 1): R.pipe([(s * (iw / 2 - .035), c - u * .3, z + .009), (s * (iw / 2 - .035), c - u * .3, z + .035), (s * (iw / 2 - .035), c + u * .3, z + .035), (s * (iw / 2 - .035), c + u * .3, z + .009)], .004, 'steel', n=6, bend=.01, k=2)
            [R.box((-.13 + i * .02, c, z + .0105), (.007, u * .6, .001), 'rubber', BLACK, 0) for i in range(14)]
        elif k > 2:
            with at(0, c, z + .010): knobs(iw * .7, u * .8, 6, k - 1)
        elif f < .75: [R.box((-iw * .36 + i * .021, c, z + .011), (.013, min(.012, u * .4), .003), 'glow' if q.random() < .22 else 'red' if q.random() < .05 else 'plastic', (.3, .32, .33), 0) for i in range(12)]; R.box((iw * .30, c, z + .012), (.06, u * .45, .005), 'plastic', BLACK, .001, seg=1)
        else: [R.lathe((-iw * .36 + i * .042, c, z + .01), (0, 0, 1), [(.011, 0), (.011, .006), (.006, .007), (.006, .003)], 'steel', n=6, caps=(False, False)) for i in range(9)]
        y += u
    blk(-w / 2, w / 2, 0, d)
def desk(w, d=.72, y=.75, top=(.30, .31, .32), mat='plastic', legs='steel'):
    R.box((0, y - .016, d / 2), (w, .032, d), mat, top, .008, seg=3)
    for s in (-1, 1): R.box((s * (w / 2 - .05), y / 2 - .016, d / 2), (.04, y - .034, d - .10), legs, (.55, .55, .56), .006); R.box((s * (w / 2 - .05), .012, d / 2), (.07, .024, d - .04), legs, (.5, .5, .5), .006)
    R.box((0, y - .20, .05), (w - .14, .30, .02), legs, (.5, .5, .5), .004); blk(-w / 2, w / 2, 0, d)
def monitor(w, h, kind='sys', tilt=-6):
    """stands on what is under it"""
    R.box((0, .008, 0), (w * .45, .016, .20), 'plastic', DARK, .006); R.box((0, .09, -.03), (.06, .16, .03), 'plastic', DARK, .008)
    with at(0, .13 + h / 2, 0, 0, tilt): scr((0, 0, .02), (0, 0, 1), w, h, kind); R.box((0, 0, -.045), (w * .6, h * .6, .05), 'plastic', DARK, .015)
def desklamp(tint=DARK, on=False):
    R.cyl((0, 0, 0), (0, .02, 0), .075, 'steel', tint, 28, .006); R.pipe([(0, .02, 0), (0, .06, 0), (-.05, .32, -.02), (.12, .46, .06)], .008, 'steel', BRASS if tint == WOOD else (.7, .7, .7), 10, .02); R.lathe((.12, .47, .06), (.35, -1, .15), [(.018, -.03), (.022, 0), (.07, .09), (.068, .09), (.02, .004)], 'paint', tint, 24, caps=(True, False)); c = V((.12, .47, .06)) + V((.35, -1, .15)).normalized() * .05; R.lathe(c, (.35, -1, .15), [(0, -.02), (.022, -.008), (.026, .008), (.016, .024), (0, .03)], 'lamp', n=12)
def drawers(w, h, d, nx, ny, tint=(.30, .33, .36), front=(.45, .48, .50)):
    R.box((0, h / 2, d / 2 - .005), (w, h, d - .01), 'paint', tint, .005)
    for i in range(nx):
        for j in range(ny): x, y = -w / 2 + w * (i + .5) / nx, h * (j + .5) / ny; o = .06 if RN.random() < .05 else 0; R.box((x, y, d - .004 + o / 2), (w / nx - .008, h / ny - .008, .014 + o), 'paint', dim(front), .003, seg=1); R.box((x, y + h / ny * .12, d + .004 + o), (min(.05, w / nx * .4), h / ny * .22, .003), 'cloth', PAPER, 0); R.box((x, y - h / ny * .2, d + .012 + o), (min(.07, w / nx * .5), .008, .018), 'steel', r=.002, seg=1)
def shelf(w, h, d, n, tint=(.55, .56, .57)):
    for x in (-w / 2, w / 2):
        for z in (.02, d - .02): R.box((x, h / 2, z), (.03, h, .03), 'steel', tint, .003)
    for k in range(n): R.box((0, .10 + k * (h - .14) / (n - 1), d / 2), (w - .02, .024, d), 'steel', tint, .004)
    blk(-w / 2, w / 2, 0, d); return [.112 + k * (h - .14) / (n - 1) for k in range(n)]
def crate(w, h, d, tint=(.12, .16, .14), lid=True):
    R.box((0, h / 2, 0), (w, h, d), 'plastic', tint, .012); R.box((0, h * .74, 0), (w + .012, .022, d + .012), 'plastic', dim(tint, .7), .004)
    for x in (-1, 1): R.box((x * w * .3, h * .74, d / 2 + .012), (.05, .07, .014), 'steel', r=.003); [R.box((x * (w / 2 - .02), y, d / 2 - .02), (.052, .05, .052), 'rubber', WHITE, .010) for y in (.02, h - .02)]
    R.box((0, h * .4, d / 2 + .0015), (w * .3, h * .2, .003), 'cloth', PAPER, 0); R.pipe([(-.07, h * .56, d / 2), (-.07, h * .56, d / 2 + .03), (.07, h * .56, d / 2 + .03), (.07, h * .56, d / 2)], .006, 'steel', n=8, bend=.012, k=3)
def locker(w=.4, h=1.9, d=.48, n=3, tint=(.13, .19, .26)):
    for i in range(n):
        x = (i - (n - 1) / 2) * w; R.box((x, h / 2 + .05, d / 2), (w - .003, h - .05, d), 'paint', dim(tint, .8), .004); R.box((x, h / 2 + .05, d + .006), (w - .014, h - .07, .016), 'paint', dim(tint), .004); [R.box((x, h - .18 - k * .022, d + .0145), (w * .5, .006, .001), 'rubber', BLACK, 0) for k in range(5)]; R.box((x + w * .34, h * .55, d + .022), (.022, .12, .018), 'steel', r=.004); R.box((x, h - .33, d + .015), (.09, .035, .002), 'cloth', PAPER, 0)
    R.box((0, .03, d / 2), (w * n, .06, d - .04), 'rubber', r=.003); blk(-w * n / 2, w * n / 2, 0, d)
def extinguisher(tint=(.62, .05, .025)):
    R.lathe((0, 0, .10), (0, 1, 0), [(.072, 0), (.076, .006), (.076, .42), (.06, .47), (.022, .50), (.022, .53)], 'paint', tint, 26); R.box((0, .555, .10), (.03, .05, .06), 'steel', r=.005); R.pipe([(0, .54, .13), (0, .52, .20), (0, .18, .20)], .009, 'rubber', WHITE, n=8, bend=.05); [R.box((0, y, .06), (.165, .02, .09), 'steel', r=.004) for y in (.14, .38)]; R.box((0, .28, .1765), (.08, .12, .002), 'cloth', PAPER, 0)
def wrench(L=.22): R.box((0, 0, .004), (.016, L, .006), 'steel', r=.002, seg=1); [torus((0, q * L / 2, .004), (0, 0, 1), .015, .005, 'steel', n=14, m=6, a0=0 if q < 0 else -60, a1=360 if q < 0 else 240) for q in (-1, 1)]
def driver(L=.12, t=(.6, .1, .04)): R.lathe((0, 0, .012), (0, 1, 0), [(.010, 0), (.013, .01), (.011, .05), (.013, .085), (.008, .095)], 'plastic', t, 10); R.cyl((0, 0, .012), (0, -L, .012), .003, 'steel', n=8, e=.001)
def pliers(t=(.05, .16, .4)): [R.pipe([(q * .028, -.09, .008), (q * .024, -.03, .008), (0, .012, .008), (-q * .006, .05, .008)], .0055, 'plastic' if q else 'steel', t, 8, .03, 3) for q in (-1, 1)]; R.cyl((0, .010, 0), (0, .010, .016), .010, 'steel', n=12); R.box((0, .048, .008), (.016, .05, .010), 'steel', r=.003, seg=1)
def hammer(): R.cyl((0, -.14, .012), (0, .11, .012), .011, 'paint', WOOD, 10); R.box((0, .12, .012), (.10, .028, .028), 'steel', r=.006)
def toolboard(w=1.6, h=.8, tint=(.55, .57, .58)):
    R.box((0, h / 2, .008), (w, h, .016), 'panel', tint, .003); [R.box((q * w / 2, h / 2, .012), (.024, h + .03, .024), 'steel', r=.003) for q in (-1, 1)]
    x = -w / 2 + .10; k = 0
    while x < w / 2 - .08:
        with at(x, h * .72, .018):
            for y in (.05,): R.cyl((0, y, 0), (0, y, .035), .003, 'steel', n=6)
            (lambda: wrench(.14 + .012 * (k % 9)), lambda: driver(.07 + .012 * (k % 6), RN.choice(((.6, .1, .04), (.7, .5, .03), (.05, .25, .5)))), pliers, hammer, lambda: driver(.10))[k % 5]()
        with at(x, h * .28, .018):
            R.cyl((0, .05, 0), (0, .05, .035), .003, 'steel', n=6); (lambda: wrench(.26 - .012 * (k % 9)), lambda: torus((0, -.02, .012), (0, 0, 1), .055, .010, 'rubber', RN.choice(((1.6, 1.6, 1.6), (9, 1.5, .6), (.8, 2.5, 7))), 22, 7), hammer, lambda: driver(.14, (.05, .25, .5)), pliers)[k % 5]()
        x += .098; k += 1
def folded(tint, w=.30, d=.20, n=4, h=.012):
    for i in range(n): o = RN.uniform(-.004, .004); R.box((o, h * (i + .5), -o), (w - i * .004, h * .97, d - i * .003), 'cloth', tint, h * .46, seg=2)
def spots(L):
    for n_, x, z, w, t in L: R.sign(n_, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .0022, t)
def eyes(x0, x1, z0, z1, hs=(.4, 1.1, 1.66, 2.3), n=16, seed=2):
    g = np.random.default_rng(seed); L = [(g.uniform(x0, x1), h, g.uniform(z0, z1)) for h in hs for _ in range(n)]; g.shuffle(L); return L
def out(): return os.path.abspath(sys.argv[sys.argv.index('--') + 1])
