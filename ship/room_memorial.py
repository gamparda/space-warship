"""Memorial, deck 5: the names of lost ships and crews, and an old black box.   blender -b --factory-startup --python room_memorial.py -- ../game/godot/models   (bash room_run.sh memorial DIR for photographs)"""
SEED = 14
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_kit import *
R = Room(SEED); RN = random.Random(SEED); A = R.A; I3 = Matrix.Identity(4)
BLUE, YEL, BRASS, OLIVE = (.045, .13, .36), (.66, .40, .03), (.92, .62, .24), (.15, .19, .14)
def at(x, y, z, yaw=0.): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Y')
def steel(c, d, **k): R.box(c, d, 'steel', **k)
def vary(t, k=.05): q = RN.uniform(1 - k, 1 + k); return tuple(v * q for v in t)
def solid(vs, fs, mat, tint=WHITE):                       # a closed skin, turned so that it faces outwards
    q = [[V(vs[k]) for k in f] for f in fs]; o = V(vs[0])
    if sum((f[0] - o).dot((f[i] - o).cross(f[i + 1] - o)) for f in q for i in range(1, len(f) - 1)) < 0: fs = [f[::-1] for f in fs]
    R.add(vs, fs, mat, tint)
def ring(o, ax, prof, mat, tint=WHITE, n=96, a0=0., a1=2 * pi):      # closed section (radius, along ax) carried round ax
    ax = V(ax).normalized(); u = V((1, 0, 0)) if abs(ax.x) < .9 else V((0, 0, 1)); u = (u - ax * u.dot(ax)).normalized(); w = ax.cross(u); full = abs(a1 - a0) > 2 * pi - 1e-4; N = n if full else n + 1; m = len(prof)
    vs = [V(o) + ax * h + (u * math.cos(t) + w * math.sin(t)) * r for t in (a0 + (a1 - a0) * i / n for i in range(N)) for r, h in prof]
    fs = [[i % N * m + j, i % N * m + (j + 1) % m, (i + 1) % N * m + (j + 1) % m, (i + 1) % N * m + j] for i in range(n) for j in range(m)]
    if not full: fs += [list(range(m))[::-1], [(N - 1) * m + j for j in range(m)]]
    solid(vs, fs, mat, tint)
def screw(p, n, r=.006): p, n = V(p), V(n).normalized(); R.cyl(p, p + n * .0035, r, 'steel', n=8, e=.001)
def bolt(p, n, r=.018, mat='steel', tint=WHITE):          # hexagon head on its washer
    p, n = V(p), V(n).normalized(); R.lathe(p, n, [(r * 1.5, 0), (r * 1.5, r * .18)], 'steel', n=12); R.lathe(p + n * r * .18, n, [(r, 0), (r, r * .62), (r * .8, r * .75)], mat, tint, n=6)
def bolts(o, ax, rad, n, r=.018, off=0.):
    ax = V(ax).normalized(); u = V((1, 0, 0)) if abs(ax.x) < .9 else V((0, 0, 1)); w = ax.cross(u)
    for i in range(n): t = off + i * 2 * pi / n; bolt(V(o) + (u * math.cos(t) + w * math.sin(t)) * rad, ax, r)
def hang(a, b, sag, r, tint=BLACK, mat='rubber', k=8, n=8): a, b = V(a), V(b); R.pipe([a + (b - a) * t - V((0, sag * 4 * t * (1 - t), 0)) for t in (i / k for i in range(k + 1))], r, mat, tint, n=n, bend=.05, k=2)
def scr(p, n, w, h, kind, up=(0, 1, 0)):                  # a display inside a turned group
    M = R.M; q = M.to_3x3(); p, n, up = M @ V(p), q @ V(n), q @ V(up); R.M = I3; R.screen(p, n, w, h, kind, up); R.M = M
def wheel(c, ax, r, tint=(.62, .06, .03), spokes=4):
    c, ax = V(c), V(ax).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); ring(c, ax, [(r + .012 * math.cos(t), .012 * math.sin(t)) for t in (i * pi / 4 for i in range(8))], 'paint', tint, 28)
    for i in range(spokes): t = i * 2 * pi / spokes; R.cyl(c, c + (u * math.cos(t) + w * math.sin(t)) * r, .008, 'paint', tint, n=8)
    R.cyl(c - ax * .06, c + ax * .02, .022, 'steel', n=14)
def chair(x, z, yaw, tint=(.10, .11, .12)):
    R.M = at(x, 0, z, yaw)
    for i in range(5): t = i * 2 * pi / 5; d = V((math.cos(t), 0, math.sin(t))); R.pipe([V((0, .10, 0)), d * .27 + V((0, .075, 0))], .018, 'steel', n=8); R.lathe(d * .28 + V((-.012, .032, 0)), (1, 0, 0), [(.028, 0), (.031, .004), (.031, .02), (.028, .024)], 'rubber', n=14)
    R.cyl((0, .08, 0), (0, .42, 0), .026, 'steel'); R.box((0, .455, 0), (.46, .08, .45), 'cloth', tint, .035, seg=3); R.box((0, .415, 0), (.36, .02, .34), 'plastic', BLACK, .005); R.box((0, .80, .235), (.42, .48, .065), 'cloth', tint, .030, rot=Matrix.Rotation(.14, 3, 'X'), seg=3); R.box((0, .55, .235), (.07, .26, .016), 'steel', r=.004)
    for q in (-1, 1): R.pipe([(q * .21, .43, .05), (q * .28, .45, .05), (q * .28, .64, .05)], .011, 'steel', n=8); R.box((q * .28, .655, .02), (.05, .026, .25), 'plastic', BLACK, .009)
    R.M = I3
def mug(c, tint):
    x, y, z = c; R.loft([[(x + math.cos(t) * r, y + h, z + math.sin(t) * r) for t in (i * pi / 10 for i in range(20))] for r, h in ((.036, 0), (.039, .003), (.041, .092), (.037, .093), (.034, .010))], 'ceramic', tint); R.pipe([(x + .038, y + .078, z), (x + .068, y + .074, z), (x + .066, y + .03, z), (x + .037, y + .024, z)], .005, 'ceramic', tint, n=8, bend=.018)
def papers(c, yaw, n=4, w=.21, d=.297):
    R.M = at(*c, yaw)
    for i in range(n): a = Matrix.Rotation(RN.uniform(-.10, .10), 3, 'Y'); R.box((RN.uniform(-.01, .01), .0008 + i * .0014, RN.uniform(-.01, .01)), (w, .0012, d), 'cloth', (1.1, 1.08, 1.0), 0, rot=a)
    for k in range(9): R.box((-.015 + RN.uniform(-.012, .012), .0014 * n + .0009, -.11 + k * .025), (w * RN.uniform(.45, .78), .0003, .004), 'plastic', (.10, .11, .14), 0)
    R.M = I3
def clipboard(p, n, yaw=0):                              # hung on a wall
    p, n = V(p), V(n); rt = V((0, 1, 0)).cross(n); rot = Matrix((rt, V((0, 1, 0)), n)).transposed() @ Matrix.Rotation(math.radians(yaw), 3, 'Z'); R.box(p + n * .004, (.23, .32, .006), 'plastic', (.20, .11, .05), .002, rot); R.box(p + n * .009, (.20, .28, .003), 'cloth', (1.1, 1.08, 1.0), 0, rot); R.box(p + n * .014 + V((0, .145, 0)), (.10, .03, .012), 'steel', r=.003, rot=rot)
    for k in range(9): R.box(p + n * .0109 + V((0, .09 - k * .023, 0)) - rt * .01, (RN.uniform(.09, .16), .004, .0004), 'plastic', (.10, .11, .14), 0, rot)
def desk(x, z, yaw, w=1.8, tint=(.17, .19, .20), kinds=('sys', 'pwr'), seed=1):
    """a console: knee room, slanted board with keys and levers, displays above; its user sits at +z"""
    q = random.Random(seed); R.M = at(x, 0, z, yaw)
    for s in (-1, 1): R.box((s * (w / 2 - .06), .36, -.05), (.12, .72, .62), 'paint', tint, .012); R.box((s * (w / 2 - .06), .03, -.05), (.14, .06, .66), 'rubber', r=.01)
    R.box((0, .36, -.32), (w - .2, .70, .05), 'paint', tint, .006); R.box((0, .745, .04), (w, .05, .60), 'paint', tint, .014); R.box((0, .748, .345), (w - .01, .04, .03), 'rubber', r=.012); sl = Matrix.Rotation(math.radians(28), 3, 'X'); R.box((0, .855, -.20), (w, .05, .36), 'paint', tint, .012, rot=sl)
    n = sl @ V((0, 1, 0)); t = sl @ V((0, 0, 1)); o = V((0, .855, -.20)) + n * .026
    for i in range(int(w / .055) - 2):
        for j in range(4):
            if q.random() < .74: c = o + V((-w / 2 + .07 + i * .055, 0, 0)) + t * (-.12 + j * .055); g = q.random(); R.box(c + n * .005, (.038, .014, .034), 'glow' if g < .05 else 'red' if g < .08 else 'plastic', (YEL if g < .2 else (.55, .56, .55) if g < .75 else (.12, .13, .14)), .003, rot=sl)
    for i in range(3): c = o + V((-w / 2 + .16 + i * .10, 0, 0)) + t * .13; R.cyl(c, c + n * .05, .005, 'steel', n=8); R.lathe(c + n * .05, n, [(.006, 0), (.013, .006), (.013, .020), (.007, .026)], 'plastic', (.55, .06, .03) if i == 1 else BLACK, 12)
    for i in range(4): c = o + V((w / 2 - .12 - i * .075, 0, 0)) + t * .125; R.lathe(c, n, [(.022, 0), (.022, .004), (.017, .006), (.015, .022), (.012, .024)], 'plastic', BLACK, 18); R.box(c + n * .025 + t * -.007, (.003, .001, .014), 'plastic', WHITE, 0, rot=sl)
    m = len(kinds); sw = (w - .10) / m
    for i, k in enumerate(kinds): cx = -w / 2 + .05 + sw * (i + .5); R.box((cx, 1.02, -.36), (.06, .26, .04), 'steel', r=.004); scr((cx, 1.27, -.30), (0, .10, 1), sw - .10, (sw - .10) * .56, k)
    R.box((-.08, .775, .20), (.42, .018, .14), 'plastic', (.10, .105, .11), .005)
    for i in range(14):
        for j in range(4): R.box((-.08 - .185 + i * .0285, .787, .155 + j * .029), (.023, .009, .023), 'plastic', (.42, .43, .43), .002, seg=1)
    hang((-w / 2 + .3, .70, -.36), (-w / 2 + .1, .05, -.40), -.1, .012); hang((w / 2 - .3, .70, -.36), (w / 2 - .22, .03, -.42), -.08, .009, (.3, .05, .02))
    R.M = I3
def locker(x, z, yaw, w=.9, h=1.9, d=.5, tint=(.22, .25, .26), n=2, vents=True):
    R.M = at(x, 0, z, yaw); R.box((0, .04, 0), (w - .04, .08, d - .04), 'rubber', r=.004); R.box((0, .08 + (h - .08) / 2, 0), (w, h - .08, d), 'paint', vary(tint), .008); lw = w / n
    for i in range(n):
        c = -w / 2 + lw * (i + .5); R.box((c, .08 + (h - .08) / 2, d / 2 + .008), (lw - .014, h - .12, .018), 'paint', vary(tint, .08), .005); R.box((c + lw * .36, h * .55, d / 2 + .026), (.022, .13, .020), 'steel', r=.005)
        if vents:
            for k in range(5):
                for y in (h - .22, .30): R.box((c, y + k * .022, d / 2 + .018), (lw * .5, .006, .005), 'rubber', r=0)
        for y in (.3, h - .25): R.cyl((c - lw / 2 + .012, y - .04, d / 2 + .018), (c - lw / 2 + .012, y + .04, d / 2 + .018), .007, 'steel', n=8)
    R.M = I3
def extinguisher(x, z, y=.12):
    R.lathe((x, y, z), (0, 1, 0), [(.072, 0), (.076, .006), (.076, .42), (.06, .47), (.022, .50), (.022, .53)], 'paint', (.62, .05, .025), 24); R.box((x, y + .555, z), (.06, .05, .03), 'steel', r=.005); R.pipe([(x + .02, y + .54, z), (x + .09, y + .52, z), (x + .09, y + .18, z)], .009, 'rubber', n=8, bend=.05)
    for k in (.10, .36): ring((x, y + k, z), (0, 1, 0), [(.077, -.012), (.080, -.012), (.080, .012), (.077, .012)], 'steel', n=24)
def ladder(x, z, y0, y1, yaw, w=.42, off=.16):
    R.M = at(x, 0, z, yaw)
    for s in (-1, 1):
        R.box((s * w / 2, (y0 + y1) / 2, off), (.05, y1 - y0, .018), 'steel', r=.004)
        for y in (y0 + .2, (y0 + y1) / 2, y1 - .2): R.box((s * w / 2, y, off / 2), (.03, .05, off), 'steel', r=.003)
    for i in range(int((y1 - y0) / .3)): R.cyl((-w / 2, y0 + .2 + i * .3, off), (w / 2, y0 + .2 + i * .3, off), .013, 'steel', n=10)
    R.M = I3
def toolchest(x, z, yaw, tint=(.42, .04, .03)):
    R.M = at(x, 0, z, yaw); R.box((0, .53, 0), (.72, .76, .46), 'paint', tint, .012); [R.lathe((a * .28 - .015, .06, b * .17), (1, 0, 0), [(.05, 0), (.058, .006), (.058, .026), (.05, .032)], 'rubber', n=18) for a in (-1, 1) for b in (-1, 1)]; y = .19
    for h in (.20, .16, .12, .09, .09): R.box((0, y + h / 2, .236), (.68, h - .010, .014), 'paint', vary(tint, .1), .004); R.box((0, y + h - .025, .250), (.60, .012, .016), 'steel', r=.004); y += h
    R.box((0, .915, 0), (.74, .014, .48), 'rubber', r=.004)
    for i in range(6): t = -.28 + i * .085; R.box((t, .930, RN.uniform(-.03, .03)), (.016, .009, .17 + i * .012), 'steel', r=.003, rot=Matrix.Rotation(RN.uniform(-.12, .12), 3, 'Y')); ring((t, .9255, .10), (0, 1, 0), [(.008, 0), (.016, 0), (.016, .009), (.008, .009)], 'steel', n=12)
    R.lathe((.29, .922, -.12), (0, 1, 0), [(.035, 0), (.037, .004), (.037, .10), (.012, .13), (.006, .19), (.003, .20)], 'plastic', YEL, 16); R.box((.26, .935, .12), (.13, .025, .10), 'cloth', (.35, .12, .06), .012, rot=Matrix.Rotation(.5, 3, 'Y'), seg=3); R.M = I3
def crate(x, y, z, yaw, d=(.7, .42, .48), tint=OLIVE):
    R.M = at(x, y, z, yaw); w, h, l = d; R.box((0, h / 2, 0), (w, h - .012, l), 'paint', vary(tint, .1), .010); R.box((0, h * .76, 0), (w + .012, .014, l + .012), 'rubber', r=.003)
    for a in (-1, 1):
        for b in (-1, 1): R.box((a * (w / 2 - .02), h / 2, b * (l / 2 - .02)), (.055, h, .055), 'steel', r=.006)
        R.box((a * w * .24, h * .74, l / 2 + .012), (.05, .09, .018), 'steel', r=.004); R.pipe([(a * (w / 2 + .004), h * .48, -.07), (a * (w / 2 + .045), h * .46, -.07), (a * (w / 2 + .045), h * .46, .07), (a * (w / 2 + .004), h * .48, .07)], .008, 'steel', n=8, bend=.02)
    R.box((0, h * .36, l / 2 + .001), (w * .42, h * .30, .002), 'paint', (.75, .73, .66), 0); [R.box((-w * .02 * k, h * (.44 - .06 * k), l / 2 + .0026), (w * (.32 - .05 * k), .012, .001), 'plastic', BLACK, 0) for k in range(3)]; R.M = I3
def lining(a, b, h, lo, hi, band, holes=(), step=1.2, ribs=0, y1=.95):
    """dark panels below, light above, the deck's colour between; ribs: every so many panels a frame of the ship"""
    a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); rot = Matrix((d, V((0, 1, 0)), n)).transposed(); k = max(1, round(L / step)); w = L / k
    R.wall((a.x, a.z), (b.x, b.z), 0, h, 'rubber', BLACK, [(q[0], q[1], 0, q[2]) for q in holes])
    def cutout(p0, p1, y0):
        seg = [(p0, p1)]
        for q in holes:
            if y0 < q[2]: seg = [r for s in seg for r in ((s[0], min(s[1], q[0] - .07)), (max(s[0], q[1] + .07), s[1])) if r[1] - r[0] > .04]
        return seg
    for i in range(k):
        for y0, y2, t in ((.12, y1 - .06, lo), (y1 + .06, 2.30, hi), (2.33, h - .02, hi)):
            for s0, s1 in cutout(i * w + .006, (i + 1) * w - .006, y0):
                R.box(a + d * (s0 + s1) / 2 + V((0, (y0 + y2) / 2, 0)) + n * .015, (s1 - s0, y2 - y0 - .012, .030), 'paint', vary(t), .006, rot=rot)
                if s1 - s0 > .4: [screw(a + d * x + V((0, y, 0)) + n * .030, n, .008) for x in (s0 + .06, s1 - .06) for y in (y0 + .07, y2 - .07)]
    for s0, s1 in cutout(0, L, 0): R.box(a + d * (s0 + s1) / 2 + V((0, y1, 0)) + n * .017, (s1 - s0, .11, .026), 'paint', band, .004, rot=rot); R.box(a + d * (s0 + s1) / 2 + V((0, .06, 0)) + n * .012, (s1 - s0, .12, .024), 'steel', r=.003, rot=rot)
    if ribs:
        for i in range(0, k + 1, ribs):
            x = min(max(i * w, .10), L - .10)
            if any(q[0] - .25 < x < q[1] + .25 for q in holes): continue
            p = a + d * x; R.box(p + n * .10 + V((0, h / 2, 0)), (.035, h, .20), 'paint', DARK, .004, rot=rot); R.box(p + n * .205 + V((0, h / 2, 0)), (.18, h, .025), 'paint', DARK, .006, rot=rot); [bolt(p + n * .2175 + d * q * .06 + V((0, y, 0)), n, .012) for q in (-1, 1) for y in (.25, 1.3, 2.4, h - .3)]
def door(w=1.4, h=2.2, tint=IVORY, band=BLUE):
    """frame through the wall and the leaf that slides to +x"""
    for q in (-1, 1): R.box((q * (w / 2 + .035), h / 2, -.05), (.07, h, .30), 'steel', r=.006); R.box((q * (w / 2 + .11), h / 2, .055), (.08, h + .1, .05), 'paint', band, .008)
    R.box((0, h + .035, -.05), (w + .14, .07, .30), 'steel', r=.006); R.box((0, h + .11, .055), (w + .30, .08, .05), 'paint', band, .008); R.box((0, -.012, -.05), (w, .03, .34), 'steel', r=.003)
    R.piece = 'SlideDoor'; A['pieces']['SlideDoor'] = [0, 0, -.10]; R.box((0, h / 2, -.10), (w + .04, h - .012, .06), 'paint', tint, .008)
    for q in (-1, 1): z = -.10 + q * .031; R.box((0, .17, z), (w - .06, .26, .004), 'steel', r=.001); R.box((0, 1.48, z), (.38, .52, .008), 'steel', r=.002); R.box((0, 1.48, z + q * .003), (.32, .46, .008), 'plastic', (.05, .07, .09), .002); R.box((w * .36, 1.05, z + q * .012), (.05, .24, .024), 'steel', r=.006); R.box((0, .98, z), (w + .04, .11, .002), 'paint', band, 0)
    R.piece = ''; A['slides'] = [dict(piece='SlideDoor', axis='x', c=0, t=-.10, w=w)]; R.floor(-w / 2, w / 2, -.6, .4); R.box((w / 2 + .34, 1.25, .05), (.12, .20, .04), 'plastic', DARK, .008); R.box((w / 2 + .34, 1.29, .072), (.07, .07, .006), 'glow', r=.002); R.box((w / 2 + .34, 1.20, .073), (.05, .03, .008), 'plastic', (.6, .06, .03), .003)
def redline(a, b, n): R.lamp(a, b, n, .020, 'red', False)
def beacon(x, y, z): R.lathe((x, y + .06, z), (0, -1, 0), [(.085, -.08), (.085, 0), (.065, .005)], 'paint', DARK, 20); R.lathe((x, y + .054, z), (0, -1, 0), [(.058, 0), (.058, .06), (.044, .09), (0, .098)], 'red', n=18); A['beacons'].append([round(x, 3), round(y - .05, 3), round(z, 3)])
def eyes_in(x0, x1, z0, z1, hs=(.5, 1.2, 1.66, 1.66, 2.2), n=16, seed=3): g = np.random.default_rng(seed); return [(g.uniform(x0, x1), h, g.uniform(z0, z1)) for h in hs for _ in range(n)]
# ------------------------------------------------------------------ memorial: 11.4 x 11.4 m, black stone, oak, brass, warm light from low down
X0, X1, Z1, H = -5.7, 5.7, 11.4, 3.7; OAK, OAK2, STONE, PALEST = (.30, .155, .065), (.20, .098, .040), (.050, .052, .058), (.42, .40, .37)
R.deck(X0, X1, 0, Z1, -.012, 'rubber'); R.floor(X0, X1, 0, Z1)
for a, b, hs in (((X0, 0), (X1, 0), [(-X0 - .5, -X0 + .5, 0, 2.1)]), ((X1, 0), (X1, Z1), []), ((X1, Z1), (X0, Z1), []), ((X0, Z1), (X0, 0), [])): R.wall(a, b, 0, H, 'rubber', BLACK, hs)
door(1.0, 2.1, OAK2, (.10, .10, .11))
for i in range(12):                                      # floor: honed slabs, a brass strip round the middle field
    for j in range(12):
        x, z = X0 + .475 + i * .95, .475 + j * .95; inner = 2 <= i <= 9 and 2 <= j <= 9; R.box((x, -.004, z), (.946, .014, .946), 'stone', vary((.115, .115, .12) if inner else (.055, .057, .062), .10), .0015, seg=1)
for x in (-3.80, 3.80): R.box((x, .0035, 5.70), (.022, .003, 7.62), 'steel', BRASS, 0)
for z in (1.90, 9.50): R.box((0, .0035, z), (7.62, .003, .022), 'steel', BRASS, 0)
# ceiling: dark coffers of oak with slots of light round the edge
R.deck(X0, X1, 0, Z1, H, 'rubber', up=False, tint=BLACK)
for x in np.linspace(X0 + .5, X1 - .5, 7): R.box((x, H - .16, Z1 / 2), (.09, .32, Z1), 'paint', vary(OAK2), .006)
for z in np.linspace(.5, Z1 - .5, 7): R.box((0, H - .13, z), (X1 - X0, .24, .07), 'paint', vary(OAK2), .006)
for i in range(6):
    for j in range(6): x, z = X0 + .5 + (i + .5) * 1.7333, .5 + (j + .5) * 1.7333; R.box((x, H - .03, z), (1.62, .03, 1.64), 'cloth', (.06, .058, .055), .004)
# ------------------------------------------------------------------ side walls of oak slats above a stone base
def slats(a, b, holes=()):
    a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); rot = Matrix((d, V((0, 1, 0)), n)).transposed(); k = int(L / .085)
    for i in range(k):
        s = (i + .5) * L / k
        if any(q[0] - .13 < s < q[1] + .13 for q in holes): continue
        R.box(a + d * s + n * .035 + V((0, 1.96, 0)), (.052, 2.98, .034), 'paint', vary(OAK, .16), .004, rot=rot, seg=1)
    seg = [(0, L)]
    for q in holes: seg = [(0, q[0] - .15), (q[1] + .15, L)]
    for s0, s1 in seg:
        R.box(a + d * (s0 + s1) / 2 + n * .011 + V((0, 1.96, 0)), (s1 - s0, 3.0, .012), 'cloth', (.035, .032, .03), 0, rot=rot); m = max(1, round((s1 - s0) / 1.4)); w = (s1 - s0) / m
        for i in range(m): R.box(a + d * (s0 + (i + .5) * w) + n * .035 + V((0, .23, 0)), (w - .004, .44, .07), 'stone', vary(STONE, .1), .004, rot=rot)
        R.box(a + d * (s0 + s1) / 2 + n * .045 + V((0, .458, 0)), (s1 - s0, .012, .09), 'steel', BRASS, .002, rot=rot)
slats((X0, 0), (X1, 0), [(-X0 - .5, -X0 + .5)]); slats((X1, 0), (X1, Z1)); slats((X0, Z1), (X0, 0))
# ------------------------------------------------------------------ far wall: slabs of black stone with the names, in columns of brass
for i in range(7):
    x = -4.86 + i * 1.62; R.box((x, 1.62, Z1 - .09), (1.60, 3.18, .10), 'stone', vary((.030, .031, .036), .06), .006); [R.lathe((x + a * .72, 1.62 + b * 1.50, Z1 - .14), (0, 0, -1), [(.022, 0), (.022, .006), (.012, .012), (0, .013)], 'steel', BRASS, 18) for a in (-1, 1) for b in (-1, 1)]
def plate(x, y, z, w, h, new=False, n=(0, 0, -1), dim=0):
    """a small brass plate, an engraved line of name and a thinner one of rank"""
    t = vary(BRASS, .12) if not new else (1.1, .82, .42); t = tuple(q * (1 - dim) for q in t); a = RN.random(); R.box((x, y, z), (w, h, .005), 'steel', t, .001, seg=1); q = z - .0029; u = x + w / 2 - .02
    for j, (hh, ww) in enumerate(((.011, .55), (.005, .8), (.005, .42))):
        yy = y + h * .24 - j * h * .27; p = 0
        while p < ww * (w - .04): c = RN.uniform(.006, .016) if j == 0 else RN.uniform(.004, .012); R.quad(*((u - p - (1 - i_) * c, yy + (j_ - .5) * hh, q + .0004) for i_, j_ in ((0, 0), (1, 0), (1, 1), (0, 1))), 'rubber'); p += c + (.004 if RN.random() < .8 else .012)
for i in range(7):                                       # each slab a ship or a year; the last one mostly empty
    x = -4.86 + i * 1.62; R.box((x, 2.78, Z1 - .1425), (1.10, .10, .005), 'steel', BRASS, .001); p = 0
    while p < .82: c = RN.uniform(.018, .036); R.box((x + .42 - p - c / 2, 2.78, Z1 - .1455), (c, .048, .001), 'rubber', r=0); p += c + (.010 if RN.random() < .8 else .034)
    R.box((x, 2.70, Z1 - .1405), (1.36, .006, .003), 'steel', BRASS, 0); full = 16 if i > 1 else (16, 4)[i == 0] if i == 0 else 16
    for r in range(16):
        for c in range(4):
            if i == 0 and r * 4 + c > 14: continue      # the newest slab: room is left
            if RN.random() < .012: continue
            plate(x + .51 - c * .34, 2.60 - r * .118, Z1 - .1425, .315, .092, i == 0, dim=RN.uniform(0, .22))
# what ran down the years below: shelf of stone with candles, letters, things left
R.box((0, .46, Z1 - .36), (11.2, .07, .56), 'stone', (.075, .076, .082), .006); R.box((0, .21, Z1 - .30), (11.2, .43, .34), 'stone', STONE, .004); R.box((0, .497, Z1 - .635), (11.2, .010, .012), 'steel', BRASS, .001)
R.block(X0, X1, Z1 - .68, Z1)
def candle(x, y, z, h=.09, r=.034, on=True):
    R.lathe((x, y, z), (0, 1, 0), [(r + .010, 0), (r + .014, .003), (r + .013, h * .8), (r + .009, h * .8), (r + .009, .006), (0, .005)], 'mirror', RN.choice(((.75, .30, .14), (.75, .55, .30), (.50, .14, .10))), 24, caps=(True, False)); R.lathe((x, y + .006, z), (0, 1, 0), [(r + .006, 0), (r + .006, h * .45), (r * .4, h * .42), (0, h * .42)], 'ceramic', (.95, .88, .72), 20); R.cyl((x, y + h * .42, z), (x, y + h * .56, z), .002, 'rubber', n=6)
    if on: R.lathe((x, y + h * .53, z), (0, 1, 0), [(.001, 0), (.0065, .007), (.0055, .014), (.001, .030)], 'glow', (3., 1.5, .5), 10)
for x in (-4.9, -4.72, -4.55, -4.80, -3.1, -1.3, -1.12, -.2, .9, 1.05, 2.6, 3.9, 4.05, 4.22): candle(x, .496, Z1 - .42 + RN.uniform(-.10, .10), RN.uniform(.07, .13), on=RN.random() < .8)
def flower(x, y, z, t, h=.24, lean=0.):                  # folded from cloth, since none grow out here
    top = V((x + math.cos(lean * 9) * .05, y + h, z - .02 - abs(math.sin(lean * 9)) * .05)); R.pipe([(x, y, z), (x, y + h * .5, z), top], .0028, 'plastic', (.05, .16, .05), n=6, bend=.06)
    for k in range(3):
        for i in range(6 - k): a = i * 2 * pi / (6 - k) + k * .5; d = V((math.cos(a), .35 + k * .55, math.sin(a))).normalized(); s = V((-math.sin(a), 0, math.cos(a))); L = .036 - k * .006; q = [top, top + d * L * .5 + s * .013, top + d * L + V((0, -.003, 0)) + s * .004, top + d * L + V((0, -.003, 0)) - s * .004, top + d * L * .5 - s * .013]; m = d.cross(s) * .0012; vs = [p + m for p in q] + [p - m for p in q]; solid(vs, [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[j, j + 5, (j + 1) % 5 + 5, (j + 1) % 5] for j in range(5)], 'cloth', vary(t, .12))
    R.lathe(top, (0, 1, 0), [(.005, 0), (.007, .004), (.003, .010)], 'cloth', (.8, .55, .10), 10)
def vase(x, y, z, t, col, n=7, r=.05):
    R.lathe((x, y, z), (0, 1, 0), [(r * .7, 0), (r, .03), (r * 1.05, .09), (r * .55, .15), (r * .7, .175), (r * .6, .172), (r * .45, .15), (0, .13)], 'ceramic', t, 28, caps=(True, False))
    for i in range(n): a = i * 2 * pi / n; flower(x + math.cos(a) * r * .3, y + .15, z + math.sin(a) * r * .3, col, RN.uniform(.16, .28), i * .7)
vase(-2.35, .496, Z1 - .42, (.70, .72, .74), (.95, .93, .88)); vase(2.0, .496, Z1 - .40, (.10, .16, .26), (.72, .10, .08), 6); vase(4.75, .496, Z1 - .42, (.45, .32, .18), (.95, .75, .25), 5); flower(-3.6, .52, Z1 - .5, (.95, .93, .88), .02); 
def frame(x, y, z, w=.13, h=.17, tilt=.22, yaw=0., t=OAK2):   # a photograph leaning back: a head and shoulders, nothing more to be seen
    R.M = at(x, y, z, 180 + yaw) @ Matrix.Rotation(-tilt, 4, 'X'); R.box((0, h / 2, 0), (w, h, .014), 'paint', t, .003); R.box((0, h / 2, .0078), (w - .024, h - .024, .001), 'cloth', vary((.62, .56, .46), .12), 0)
    R.lathe((0, h * .60, .0085), (0, 0, 1), [(w * .15, 0), (w * .15, .0006)], 'cloth', (.20, .15, .11), 20); s = [(w * .33 * math.cos(a), h * .16 + h * .22 * math.sin(a), .0085) for a in (i * pi / 12 for i in range(13))]; solid(s + [(p[0], p[1], .0092) for p in s], [list(range(13))[::-1], list(range(13, 26))] + [[i, (i + 1) % 13, (i + 1) % 13 + 13, i + 13] for i in range(13)], 'cloth', RN.choice(((.09, .12, .18), (.20, .10, .06), (.12, .13, .12)))); R.M = I3
for x, yw in ((-4.35, 8), (-3.3, -10), (-1.75, 5), (.35, -6), (1.45, 12), (3.2, -4), (3.55, 9)): frame(x, .496, Z1 - .34, RN.uniform(.12, .17), RN.uniform(.16, .21), yaw=yw, t=RN.choice((OAK2, (.03, .03, .03), BRASS)))
# a folded flag, a cap, a helmet, a wrench, a toy, letters
R.M = at(-.75, .496, Z1 - .42, 12); R.box((0, .03, 0), (.34, .06, .20), 'cloth', (.05, .10, .26), .022, seg=3); R.box((0, .031, .02), (.344, .012, .165), 'cloth', (.80, .78, .72), .004); R.box((.06, .061, 0), (.10, .003, .10), 'cloth', (.75, .55, .15), .001); R.M = I3
R.lathe((2.95, .496, Z1 - .47), (0, 1, 0), [(.115, 0), (.125, .02), (.125, .055), (.135, .075), (.12, .095), (.05, .108), (0, .110)], 'cloth', (.045, .06, .11), 32); R.box((2.95, .512, Z1 - .60), (.16, .008, .08), 'plastic', BLACK, .003, rot=Matrix.Rotation(-.2, 3, 'X')); R.lathe((2.95, .545, Z1 - .598), (0, 0, -1), [(.02, 0), (.02, .004), (.012, .008)], 'steel', BRASS, 16)
R.box((.62, .506, Z1 - .50), (.24, .012, .028), 'steel', (.45, .45, .45), .005, rot=Matrix.Rotation(.5, 3, 'Y')); ring((.735, .500, Z1 - .565), (0, 1, 0), [(.013, 0), (.027, 0), (.027, .013), (.013, .013)], 'steel', (.45, .45, .45), 16)
for x, a in ((-3.95, .2), (-3.88, -.3), (1.72, .5), (4.45, -.2), (-.05, .15)): R.box((x, .4985, Z1 - .52), (.16, .003, .11), 'cloth', (1.0, .95, .82), 0, rot=Matrix.Rotation(a, 3, 'Y')); R.box((x, .5003, Z1 - .52), (.03, .001, .03), 'cloth', (.5, .06, .05), 0, rot=Matrix.Rotation(a + .7, 3, 'Y'))
R.box((3.75, .530, Z1 - .53), (.10, .022, .045), 'paint', (.55, .10, .06), .006); R.box((3.73, .546, Z1 - .53), (.045, .016, .036), 'paint', (.7, .7, .68), .004); [R.lathe((3.75 + a * .033, .508, Z1 - .53 + b * .024), (0, 0, b), [(.012, 0), (.012, .006)], 'rubber', n=14) for a in (-1, 1) for b in (-1, 1)]    # a child's toy car

# ------------------------------------------------------------------ in the middle: the black box of an older ship, on its plinth
PZ = 6.35; R.box((0, .045, PZ), (1.90, .09, 1.50), 'stone', (.060, .062, .068), .008); R.box((0, .45, PZ), (1.06, .74, .72), 'stone', (.034, .035, .040), .006); R.box((0, .845, PZ), (1.16, .05, .82), 'stone', (.075, .076, .082), .006); R.box((0, .80, PZ), (1.075, .014, .735), 'steel', BRASS, .002); R.block(-.95, .95, PZ - .75, PZ + .75)
SCAR = (.42, .060, .025); y = .87
R.piece = 'BlackBox'; A['pieces']['BlackBox'] = [0, .87, PZ]; A['moves'] = {'BlackBox': 'stands still; its small lamp breathes while the old record plays'}
R.box((0, y + .15, PZ), (.62, .24, .34), 'paint', SCAR, .018, seg=3); R.box((0, y + .15, PZ), (.634, .018, .354), 'steel', (.22, .20, .19), .004); [R.box((q * .24, y + .15, PZ), (.034, .262, .362), 'steel', (.24, .22, .21), .005) for q in (-1, 1)]; [R.box((q * .22, y + .015, PZ), (.08, .03, .30), 'rubber', r=.006) for q in (-1, 1)]
for q in (-1, 1): R.pipe([(q * .312, y + .22, PZ - .07), (q * .37, y + .22, PZ - .07), (q * .37, y + .22, PZ + .07), (q * .312, y + .22, PZ + .07)], .010, 'steel', (.3, .28, .27), n=10, bend=.025)
[bolt((a * .24, y + .15 + b * .09, PZ - .181), (0, 0, -1), .009) for a in (-1, 1) for b in (-1, 1)]; R.lathe((.13, y + .185, PZ - .170), (0, 0, -1), [(.052, 0), (.052, .012), (.040, .014), (.040, .006), (0, .006)], 'steel', (.25, .23, .22), 28, caps=(True, False)); R.lathe((-.12, y + .19, PZ - .170), (0, 0, -1), [(.012, 0), (.012, .005), (.007, .010), (0, .011)], 'glow', (2.2, .9, .3), 14); R.box((-.05, y + .09, PZ - .1715), (.24, .05, .003), 'steel', (.5, .48, .45), .001); [R.box((-.05 + RN.uniform(-.01, .01), y + .103 - i * .013, PZ - .1735), (.18 - i * .03, .005, .001), 'rubber', r=0) for i in range(3)]
for i in range(26):                                      # burnt and scraped: soot in thin flakes, bare metal at the corner
    a, b = RN.uniform(-.28, .28), RN.uniform(-.13, .13); R.box((a, y + .2705, PZ + b), (RN.uniform(.01, .07), .0008, RN.uniform(.006, .03)), 'rubber' if i % 3 else 'steel', BLACK if i % 3 else (.5, .48, .46), 0, rot=Matrix.Rotation(RN.uniform(0, 3), 3, 'Y'))
R.pipe([(.31, y + .10, PZ + .10), (.38, y + .08, PZ + .12), (.40, y + .012, PZ + .16), (.47, y + .010, PZ + .20)], .008, 'rubber', n=8, bend=.03); [R.pipe([(.47, y + .010, PZ + .20), (.50 + i * .008, y + .012 + i * .004, PZ + .19 + i * .014)], .0022, 'steel', COPPERT, n=6) for i, COPPERT in enumerate(((.95, .5, .3),) * 4)]; R.piece = ''
for a in (-1, 1):                                        # four brass posts and thin glass round it
    for b in (-1, 1): R.box((a * .53, y + .26, PZ + b * .36), (.018, .52, .018), 'steel', BRASS, .002)
    R.box((0, y + .515, PZ + a * .36), (1.07, .014, .016), 'steel', BRASS, .002); R.box((a * .53, y + .515, PZ), (.016, .014, .72), 'steel', BRASS, .002)
R.box((0, .50, PZ - .366), (.62, .24, .008), 'steel', BRASS, .002); [R.box((RN.uniform(-.02, .02), .575 - i * .034, PZ - .3709), (.48 - (i == 4) * .22, .012 if i else .026, .001), 'rubber', r=0) for i in range(5)]
R.lamp((-.42, .795, PZ - .378), (.42, .795, PZ - .378), (0, -1, -.3), .012, frame=False)
# reading stand before it: a slanted screen on one leg, for the old record
R.lathe((0, 0, 4.75), (0, 1, 0), [(.20, 0), (.20, .02), (.05, .035), (.032, .06), (.032, .96)], 'steel', (.10, .10, .11), 36); q = Matrix.Rotation(-.55, 3, 'X'); R.box((0, 1.03, 4.78), (.62, .045, .40), 'paint', OAK2, .012, rot=q); n = q @ V((0, 1, 0)); R.screen(V((0, 1.03, 4.78)) + n * .026, n, .48, .27, 'log'); R.box(V((0, 1.03, 4.78)) + n * .024 + q @ V((0, 0, -.17)), (.62, .03, .02), 'steel', BRASS, .004, rot=q); A['posts'].append([0, 4.75, .30])
# ------------------------------------------------------------------ benches, worn where people sit
for s in (-1, 1):
    for k, z in enumerate((4.3, 7.9)):
        x = s * 2.75; R.box((x, .20, z), (.36, .40, 1.5), 'stone', STONE, .006)
        for i in range(6): R.box((x - .20 + i * .08, .435, z), (.070, .045, 2.1), 'paint', vary(OAK, .10), .008)
        R.block(x - .26, x + .26, z - 1.06, z + 1.06)
R.M = at(-2.72, .458, 4.75, 80); R.box((0, .012, 0), (.21, .022, .15), 'plastic', (.16, .035, .03), .004); R.box((0, .012, .003), (.204, .016, .150), 'cloth', (.95, .90, .78), .001); R.pipe([(.02, .024, -.07), (.02, .025, .09), (.03, .0, .10)], .0015, 'cloth', (.7, .5, .1), n=5, bend=.01); R.M = I3       # book of the names
rs = []                                                  # someone's jacket over the bench end
for i in range(15):
    t = i / 14; y0, x0 = (.468 + .004 * math.sin(i), 2.52 + t * .75) if t < .62 else (.468 - (t - .62) * 1.0, 3.01 + .03 * math.sin(i)); rs.append([(x0, y0 + .008 + .008 * math.sin(j * 1.3 + i * .8), 8.42 + j * .042 - .014 * math.sin(i * .9)) for j in range(13)])
vs = [p for r in rs for p in r]; off = [(p[0] + (.014 if i >= 9 * 13 else 0), p[1] + .013, p[2]) for i, p in enumerate(vs)]; N = 13; M_ = 15; fs = []
for i in range(M_ - 1):
    for j in range(N - 1): a = i * N + j; fs += [[a, a + 1, a + N + 1, a + N], [a + len(vs), a + N + len(vs), a + N + 1 + len(vs), a + 1 + len(vs)]]
E = [(j, j + 1) for j in range(N - 1)] + [((M_ - 1) * N + j + 1, (M_ - 1) * N + j) for j in range(N - 1)] + [((i + 1) * N, i * N) for i in range(M_ - 1)] + [(i * N + N - 1, (i + 1) * N + N - 1) for i in range(M_ - 1)]; fs += [[b, a, a + len(vs), b + len(vs)] for a, b in E]; solid(vs + off, fs, 'cloth', (.07, .09, .14))
# ------------------------------------------------------------------ along the sides: niches with the lost ships, small, on brass stems
def ship_model(c, L, kind, yaw):
    R.M = at(*c, yaw); q = L; t = [(.30, .31, .33), (.24, .27, .30), (.36, .34, .30)][kind % 3]; w = (.10, .14, .08)[kind % 3]
    prof = ((-.5, .55, .7), (-.42, .9, .9), (-.15, 1., 1.), (.1, .9, .85), (.32, .55, .55), (.5, .10, .16)); R.loft([[(q * u, q * w * b * .55 * sy, q * w * a * sz) for sy, sz in ((-1, -.5), (-.4, -1), (.4, -1), (1, -.5), (1, .5), (.4, 1), (-.4, 1), (-1, .5))] for u, a, b in prof], 'steel', t)
    for i in range(4): R.box((q * (-.30 + i * .12), q * w * .60, 0), (q * .08, q * w * .30, q * w * (.7 - i * .1)), 'steel', vary(t), .001, seg=1)
    for i in range(3 + kind % 2): x = q * (.02 + i * .11) - q * .14; R.box((x, q * w * .66, q * w * .5), (q * .035, q * .018, q * .03), 'steel', t, .0006, seg=1); [R.cyl((x, q * w * .66, q * w * .5 + e), (x + q * .07, q * w * .69, q * w * .5 + e), q * .003, 'steel', n=6) for e in (-.003, .003)]
    for a in (-1, 1): R.box((-q * .30, 0, a * q * w * 1.15), (q * .26, q * .014, q * w * .7), 'steel', t, .001, seg=1); [R.lathe((-q * .49, b * q * w * .22, a * q * w * .36), (-1, 0, 0), [(q * w * .20, 0), (q * w * .26, q * .04), (q * w * .22, q * .038), (0, q * .01)], 'steel', (.2, .2, .2), 16, caps=(True, False)) for b in (-1, 1)]
    if kind % 4 == 1: R.box((q * .18, q * w * .2, q * w * .55), (q * .10, q * w * .5, q * w * .5), 'rubber', r=.001, rot=Matrix.Rotation(.5, 3, 'Y'))
    R.cyl((0, -.13, 0), (0, -q * w * .5, 0), .003, 'steel', BRASS, 8); R.lathe((0, -.135, 0), (0, 1, 0), [(.035, 0), (.035, .006), (.006, .012)], 'steel', BRASS, 20); R.M = I3
for s in (-1, 1):
    for k, z in enumerate((2.3, 4.35, 6.4, 8.45)):
        x = s * (abs(X1) - .055); w, y0, y1 = 1.30, 1.12, 1.92
        R.box((x - s * .045, (y0 + y1) / 2, z), (.03, y1 - y0, w), 'cloth', (.10, .09, .08), .001)
        for yy, hh in ((y0 - .02, .045), (y1 + .02, .045)): R.box((x - s * .16, yy, z), (.32, hh, w + .10), 'paint', OAK2, .005)
        for q in (-1, 1): R.box((x - s * .16, (y0 + y1) / 2, z + q * (w / 2 + .025)), (.32, y1 - y0, .045), 'paint', OAK2, .005)
        ship_model((x - s * .17, 1.12 + .135 + .10, z), (.95, .80, 1.05, .70)[(k + (s > 0) * 2) % 4], k + (s > 0) * 3, 90 + s * 8); R.box((x - s * .3235, y0 - .02, z), (.004, .030, .44), 'steel', BRASS, .001); [R.box((x - s * .3262, y0 - .02, z + .17 - i * .035), (.001, .012, RN.uniform(.014, .030)), 'rubber', r=0) for i in range(10)]
        R.lamp((x - s * .28, y1 - .010, z - w / 2 + .05), (x - s * .28, y1 - .010, z + w / 2 - .05), (s * .5, -1, 0), .030, frame=False)
        R.block(min(x, x - s * .40), max(x, x - s * .40), z - .72, z + .72)
candle(5.42, 1.123, 2.75, .08); frame(-5.40, 1.123, 6.95, .11, .14, yaw=-90 + 180, tilt=.2); flower(-5.44, 1.14, 4.75, (.72, .10, .08), .02)
# ship's bell in the corner by the door: struck once for every name added
bx, bz = 3.9, 1.05
for q in (-1, 1): R.box((bx + q * .34, .75, bz), (.07, 1.5, .07), 'paint', OAK2, .008); R.box((bx + q * .34, .03, bz), (.09, .06, .50), 'paint', OAK2, .008); R.pipe([(bx + q * .34, .10, bz - .2), (bx + q * .34, .42, bz)], .014, 'paint', OAK2, n=8)
R.box((bx, 1.50, bz), (.86, .08, .09), 'paint', OAK2, .010); R.piece = 'Bell'; A['pieces']['Bell'] = [bx, 1.44, bz]; A['moves']['Bell'] = 'swings about x a little when struck'
R.lathe((bx, 1.40, bz), (0, -1, 0), [(.02, -.06), (.02, 0), (.075, .01), (.105, .05), (.118, .14), (.135, .24), (.175, .32), (.185, .335), (.178, .338), (.125, .25), (.105, .14), (.06, .04), (0, .03)], 'steel', BRASS, 48, caps=(True, False)); [ring((bx, 1.40 - yy, bz), (0, 1, 0), [(rr, -.004), (rr + .004, -.003), (rr + .004, .003), (rr, .004)], 'steel', BRASS, 48) for yy, rr in ((.08, .110), (.20, .127), (.30, .166))]; R.cyl((bx, 1.35, bz), (bx, 1.08, bz), .006, 'steel', n=8); R.lathe((bx, 1.09, bz), (0, -1, 0), [(.01, -.02), (.028, 0), (.028, .02), (.01, .04)], 'steel', (.3, .3, .3), 18); R.piece = ''
R.pipe([(bx, 1.06, bz), (bx + .01, .95, bz + .005), (bx, .84, bz)], .008, 'cloth', (.85, .80, .66), n=8); R.lathe((bx, .84, bz), (0, -1, 0), [(.008, 0), (.018, .012), (.018, .03), (.010, .04), (.016, .10), (0, .10)], 'cloth', (.85, .80, .66), 14); A['posts'].append([bx, bz, .46])
# low table with candles to take, by the door; a box of tissues, matches
R.box((-3.4, .74, .42), (1.5, .04, .44), 'paint', OAK, .008); [R.box((-3.4 + q * .66, .36, .42), (.05, .72, .36), 'paint', OAK2, .006) for q in (-1, 1)]; R.box((-3.4, .22, .42), (1.30, .025, .36), 'paint', OAK2, .005); R.block(-4.2, -2.6, 0, .68)
for i in range(6):
    for j in range(2): candle(-3.98 + i * .11, .76, .34 + j * .11, .075, .032, False) if (i, j) not in ((3, 1), (5, 1), (5, 0)) else None
R.box((-3.02, .805, .40), (.23, .09, .12), 'cloth', (.32, .36, .40), .006); R.box((-3.02, .862, .40), (.10, .05, .012), 'cloth', (1.05, 1.05, 1.05), .005, rot=Matrix.Rotation(.25, 3, 'X') @ Matrix.Rotation(.12, 3, 'Z'), seg=3); R.box((-2.80, .768, .50), (.06, .016, .04), 'cloth', (.5, .08, .05), .002); [R.box((-3.75 + i * .30, .27 + .02 * i, .42), (.24, .07 + .04 * i, .26), 'cloth', vary((.28, .20, .13)), .006) for i in range(4)]
R.sign('stripes', (0, 2.27, .062), (0, 0, 1), w=.9, tint=(.25, .25, .25)) if False else None; extinguisher(1.02, .20, .10); beacon(-1.0, 2.65, .12); clipboard((-2.45, 1.45, .056), (0, 0, 1), 1)
# deck cloth worn on the way to the wall: soft marks only
for n_, x, z, w, t in (('spot2', .7, 3.2, 1.0, 20), ('spot1', -1.7, 9.9, 1.2, 90)): R.sign(n_, (x, .0032, z), (0, 1, 0), (0, 0, -1), w, .001, t)
A['wish'] = ['추모실', '우리를 여기까지 데려온 사람들', '초계함 새벽별 · 승무원 38명', '순양함 한강 · 승무원 214명', '구축함 백령 · 승무원 96명', '재생: 마지막 기록', '초를 켜고 가십시오', '이름 하나에 종 한 번']
# ------------------------------------------------------------------ light: grazing the names, under the shelf, round the ceiling
for x in (-3.8, 0, 3.8): R.lamp((x - 1.75, H - .36, Z1 - .62), (x + 1.75, H - .36, Z1 - .62), (0, -1, .75), .10)
for s in (-1, 1):
    for z0, z1 in ((.9, 5.4), (6.0, 10.4)): R.lamp((s * 5.50, H - .36, z0), (s * 5.50, H - .36, z1), (s * .5, -1, 0), .055)
R.lamp((-5.3, .405, Z1 - .60), (5.3, .405, Z1 - .60), (0, -1, 0), .030, frame=False)
for s in (-1, 1): R.lamp((s * 1.5, H - .34, 3.6), (s * 1.5, H - .34, 5.6), (0, -1, 0), .07)
R.lamp((-4.0, 2.30, .10), (-2.8, 2.30, .10), (0, -1, .3), .035); R.lamp((-.7, H - .34, PZ - .2), (.7, H - .34, PZ - .2), (0, -1, 0), .09)
for a, b, n in (((X0 + .3, .14, .075), (-.85, .14, .075), (0, 0, 1)), ((.85, .14, .075), (X1 - .3, .14, .075), (0, 0, 1)), ((X0 + .075, .14, .4), (X0 + .075, .14, Z1 - .8), (1, 0, 0)), ((X1 - .075, .14, .4), (X1 - .075, .14, Z1 - .8), (-1, 0, 0)), ((-5.3, .10, Z1 - .475), (5.3, .10, Z1 - .475), (0, 0, -1))): redline(a, b, n)
A['views'] = [[(-.9, 1.66, .8), (.25, 1.35, 8)], [(-1.2, 1.6, 8.9), (-3.9, 1.15, 11.2)], [(1.25, 1.66, 4.7), (-.1, .95, 6.5)], [(-3.6, 1.66, 5.4), (-5.7, 1.45, 7.6)], [(-.6, 1.66, 4.0), (4.6, .9, .8)], [(4.3, 1.66, 9.9), (-3.4, 1.0, 1.6)]]
bake(R, 'memorial', os.path.abspath(sys.argv[sys.argv.index('--') + 1]), eyes_in(-5, 5, .9, 9.9, seed=7))
