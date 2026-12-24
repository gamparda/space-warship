"""Hall under the main turret, deck 5: the great ring turns with the guns.   blender -b --factory-startup --python room_turret.py -- ../game/godot/models   (bash room_run.sh turret DIR for photographs)"""
SEED = 11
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
# ------------------------------------------------------------------ hall under the turret: 23.4 x 11.4 m
X0, X1, Z1, H = -11.7, 11.7, 11.4, 4.7; CZ = 6.1; GUN, HI, LO = (.20, .245, .215), (.50, .53, .47), (.12, .145, .13)
lining((X0, 0), (X1, 0), H, LO, HI, BLUE, [(-X0 - .7, -X0 + .7, 2.2)], 1.3, 3); lining((X1, 0), (X1, Z1), H, LO, HI, BLUE, (), 1.3, 3); lining((X1, Z1), (X0, Z1), H, LO, HI, BLUE, (), 1.3, 3); lining((X0, Z1), (X0, 0), H, LO, HI, BLUE, (), 1.3, 3)
R.deck(X0, X1, 0, Z1, 0, 'rubber'); R.deck(X0, X1, 0, Z1, H, 'paint', up=False, tint=(.09, .10, .10)); door(); R.floor(X0, X1, 0, Z1)
for x in (-9.4, -6.6, 6.6, 9.4):                         # deck beams above
    R.box((x, H - .16, Z1 / 2), (.03, .32, Z1), 'paint', DARK, .004); R.box((x, H - .325, Z1 / 2), (.22, .03, Z1), 'paint', DARK, .006); [bolt((x + q * .07, H - .34, z), (0, -1, 0), .014) for q in (-1, 1) for z in np.arange(.6, Z1, 1.3)]
# floor: worn plates and the swept circle painted in yellow and black
for i in range(72):
    t = i * 2 * pi / 72; a = Matrix.Rotation(-t, 3, 'Y'); R.box((math.cos(t) * 3.35, .0025, CZ + math.sin(t) * 3.35), (.13, .005, .285), 'paint', YEL if i % 2 else BLACK, 0, rot=a)
ring((0, 0, CZ), (0, 1, 0), [(3.05, -.01), (3.16, -.01), (3.16, .012), (3.05, .012)], 'steel', n=120); ring((0, 0, CZ), (0, 1, 0), [(2.72, -.01), (2.80, -.01), (2.80, .045), (2.72, .045)], 'steel', n=120)
for x0, x1 in ((X0 + .4, -7.5), (7.5, X1 - .4)):
    for z in (1.3, 9.9): R.box(((x0 + x1) / 2, .003, z), (x1 - x0, .006, .07), 'paint', YEL, 0)

# ------------------------------------------------------------------ fixed to the deck above: roller path, casing, drives
ring((0, 0, CZ), (0, 1, 0), [(4.62, 4.02), (4.98, 4.02), (4.98, 4.10), (4.80, 4.14), (4.80, H), (4.62, H)], 'paint', GUN, 144); bolts((0, 4.02, CZ), (0, -1, 0), 4.87, 60, .024)
for i in range(30):                                      # brackets that carry it
    t = i * 2 * pi / 30; r = Matrix.Rotation(-t, 3, 'Y'); d = V((math.cos(t), 0, math.sin(t))); R.box(V((0, 4.42, CZ)) + d * 4.90, (.20, .54, .030), 'paint', GUN, .005, rot=r)
for i in range(48): t = i * 2 * pi / 48; d = V((math.cos(t), 0, math.sin(t))); R.lathe(V((0, 3.95, CZ)) + d * 4.52, d, [(.052, 0), (.060, .006), (.060, .11), (.052, .116)], 'steel', n=16)
# ------------------------------------------------------------------ what turns with the guns
R.piece = 'Turret'; A['pieces']['Turret'] = [0, 0, CZ]; A['moves'] = {'Turret': 'turns about y with the main guns; pinions Pinion0-3 the other way, 13.2 times as fast', 'HandCrank': 'turned by hand to free a stuck turret, about z'}
ring((0, 0, CZ), (0, 1, 0), [(4.00, 2.72), (4.30, 2.72), (4.30, 3.34), (4.56, 3.40), (4.56, 3.88), (4.18, 3.88), (4.12, 3.80), (4.12, 2.84), (4.00, 2.80)], 'paint', (.33, .37, .33), 160)
ring((0, 0, CZ), (0, 1, 0), [(4.30, 2.98), (4.335, 2.98), (4.335, 3.28), (4.30, 3.28)], 'steel', n=160)
for i in range(158): t = i * 2 * pi / 158; r = Matrix.Rotation(-t, 3, 'Y'); R.box((math.cos(t) * 4.375, 3.13, CZ + math.sin(t) * 4.375), (.10, .29, .088), 'steel', r=.010, rot=r, seg=1)       # the great toothed ring
bolts((0, 2.72, CZ), (0, -1, 0), 4.15, 48, .026)
for i in range(24):                                      # degrees on the rim, and grease that ran down
    t = i * pi / 12; r = Matrix.Rotation(-t, 3, 'Y'); d = V((math.cos(t), 0, math.sin(t))); R.box(V((0, 2.89, CZ)) + d * 4.301, (.004, .14 if i % 6 == 0 else .08, .012), 'paint', (.95, .92, .8), 0, rot=r)
    if i % 2: R.box(V((0, 2.80 + RN.uniform(-.02, .03), CZ)) + d * 4.3015, (.003, RN.uniform(.08, .16), RN.uniform(.02, .06)), 'rubber', BLACK, 0, rot=r)
for i in range(8):                                       # spokes from the ring down to the shell platform
    t = i * pi / 4 + pi / 8; d = V((math.cos(t), 0, math.sin(t))); s = V((-d.z, 0, d.x)); r = Matrix.Rotation(-t, 3, 'Y'); a, b = d * 4.06 + V((0, 2.80, CZ)), d * 2.40 + V((0, .34, CZ)); e = (b - a).normalized(); L = (b - a).length; n = e.cross(s); rot = Matrix((e, s, n)).transposed()
    R.box((a + b) / 2, (L, .16, .03), 'paint', GUN, .005, rot=rot); [R.box((a + b) / 2 + s * q * .08, (L, .025, .13), 'paint', GUN, .005, rot=rot) for q in (-1, 1)]
    for k in range(5): R.cyl((a + b) / 2 + e * (k - 2) * .48 + n * .014, (a + b) / 2 + e * (k - 2) * .48 + n * .020, .045, 'rubber', n=16)
    R.box(a - e * .06, (.34, .26, .05), 'steel', r=.008, rot=rot); [bolt(a - e * .06 + n * .025 * (1 if n.y > 0 else 1) + s * q * .08 + e * w, n, .016) for q in (-1, 1) for w in (-.10, .10)]; R.box(b + e * .02, (.22, .24, .05), 'steel', r=.008, rot=rot)
ring((0, 0, CZ), (0, 1, 0), [(1.12, .26), (2.62, .26), (2.66, .28), (2.66, .36), (2.62, .38), (1.12, .38)], 'steel', n=96); ring((0, 0, CZ), (0, 1, 0), [(1.14, .381), (2.55, .381), (2.55, .388), (1.14, .388)], 'rubber', n=96); ring((0, 0, CZ), (0, 1, 0), [(2.56, .27), (2.665, .27), (2.665, .345), (2.56, .345)], 'paint', YEL, 96)
for i in range(16): t = i * pi / 8; d = V((math.cos(t), 0, math.sin(t))); p = V((0, .15, CZ)) + d * 2.76; R.lathe(p - d * .05, d, [(.095, 0), (.105, .008), (.105, .09), (.095, .10)], 'steel', n=24); R.box(p - d * .10 + V((0, .06, 0)), (.05, .22, .12), 'paint', GUN, .008, rot=Matrix.Rotation(-t, 3, 'Y'))
# central trunk: shells climb inside, seen through slots
for a0 in (0, 1, 2, 3): ring((0, 0, CZ), (0, 1, 0), [(.92, .38), (1.00, .38), (1.00, H), (.92, H)], 'paint', (.33, .37, .33), 12, a0 * pi / 2 + .32, (a0 + 1) * pi / 2 - .32)
for y in (.44, 1.35, 2.35, 3.35, 4.3): ring((0, y, CZ), (0, 1, 0), [(.90, -.05), (1.07, -.05), (1.07, .05), (.90, .05)], 'steel', n=64); bolts((0, y + .05, CZ), (0, 1, 0), 1.035, 20, .011)
ring((0, 0, CZ), (0, 1, 0), [(1.071, 1.45), (1.076, 1.45), (1.076, 1.60), (1.071, 1.60)], 'paint', BLUE, 64)
R.cyl((0, .30, CZ), (0, H, CZ), .16, 'steel', n=28)
for i in range(6):
    for q in range(4): t = q * pi / 2; y = .55 + i * .80 + q * .2; p = V((math.cos(t) * .56, y, CZ + math.sin(t) * .56)); R.lathe(p, (0, 1, 0), [(.115, 0), (.135, .02), (.135, .10), (.128, .105), (.135, .115), (.135, .42), (.112, .53), (.065, .63), (.02, .67)], 'paint', (.16, .18, .13), 20); R.lathe(p + V((0, .105, 0)), (0, 1, 0), [(.137, -.022), (.137, .0)], 'steel', BRASS, 20, caps=(False, False)); ring(p, (0, 1, 0), [(.11, -.03), (.16, -.03), (.16, .0), (.11, .0)], 'steel', n=20); R.box(V((math.cos(t) * .28, y - .015, CZ + math.sin(t) * .28)), (.28, .03, .07), 'steel', r=.004, rot=Matrix.Rotation(-t, 3, 'Y'))
# the loader's place on the platform
for t in (.35, pi + .35):
    d = V((math.cos(t), 0, math.sin(t))); p = V((0, .388, CZ)) + d * 1.85; yaw = math.degrees(-t) + 90; R.M = at(p.x, p.y, p.z, yaw); R.box((0, .22, 0), (.10, .44, .10), 'steel', r=.01); R.box((0, .47, 0), (.42, .07, .38), 'cloth', (.17, .13, .08), .03, seg=3); R.box((0, .80, .20), (.38, .44, .06), 'cloth', (.17, .13, .08), .028, seg=3); R.box((.42, .72, -.10), (.30, .20, .34), 'paint', GUN, .02); [R.cyl((.32 + i * .07, .82, -.10), (.32 + i * .07, .98, -.14), .008, 'steel', n=8) for i in range(4)]; [R.lathe((.32 + i * .07, .98, -.14), (0, 1, -.2), [(.008, 0), (.018, .01), (.018, .03), (.009, .04)], 'plastic', [(.6, .05, .03), YEL, BLACK, BLACK][i], 12) for i in range(4)]; R.box((.42, .73, .074), (.22, .10, .006), 'glow', r=.002); R.M = I3
for i in range(26): t = .9 + i * .058; p = V((math.cos(t) * 2.52, 0, CZ + math.sin(t) * 2.52)); [R.cyl(p + V((0, .38, 0)), p + V((0, 1.36, 0)), .014, 'paint', YEL, n=8) for _ in (0,) if i % 6 == 0]
for y in (.88, 1.36): R.pipe([(math.cos(.9 + i * .1) * 2.52, y, CZ + math.sin(.9 + i * .1) * 2.52) for i in range(15)], .018, 'paint', YEL, n=10, bend=.05, k=2)
# cables carried round with it
for i in range(10): t = i * .10 + 2.3; R.pipe([(math.cos(t) * 1.02, 4.2, CZ + math.sin(t) * 1.02), (math.cos(t) * 1.16, 3.9, CZ + math.sin(t) * 1.16), (math.cos(t) * 1.13, 2.2, CZ + math.sin(t) * 1.13), (math.cos(t) * 1.13, .40, CZ + math.sin(t) * 1.13)], .020 if i % 3 else .032, 'rubber', WHITE if i % 4 else (6, 1.2, .6), n=8, bend=.2)
R.piece = ''
A['posts'].append([0, CZ, 2.95])

# ------------------------------------------------------------------ four drives with their pinions
for k, t in enumerate((.42, pi - .42, pi + .42, -.42)):
    d = V((math.cos(t), 0, math.sin(t))); p = V((0, 0, CZ)) + d * 4.83; yaw = math.degrees(-t); R.piece = 'Pinion%d' % k; A['pieces'][R.piece] = [round(p.x, 3), 3.13, round(p.z, 3)]; R.cyl(p + V((0, 2.96, 0)), p + V((0, 3.30, 0)), .305, 'steel', n=36)
    for i in range(12): a = i * pi / 6; R.box(p + V((math.cos(a) * .335, 3.13, math.sin(a) * .335)), (.10, .30, .085), 'steel', r=.010, rot=Matrix.Rotation(-a, 3, 'Y'), seg=1)
    R.piece = ''; R.cyl(p + V((0, 3.30, 0)), p + V((0, 4.02, 0)), .10, 'steel', n=24); q = p + d * .02; R.lathe(q + V((0, 2.95, 0)), (0, -1, 0), [(.34, 0), (.34, .05), (.27, .07), (.27, .20), (.30, .21), (.30, .27), (.25, .28), (.25, .78), (.23, .82), (.10, .84)], 'paint', GUN, 36); bolts(q + V((0, 2.90, 0)), (0, -1, 0), .305, 12, .014)
    for i in range(20): a = i * pi / 10; R.box(q + V((math.cos(a) * .262, 2.42, math.sin(a) * .262)), (.03, .42, .010), 'paint', GUN, 0, rot=Matrix.Rotation(-a, 3, 'Y'))      # cooling fins
    R.box(q + d * .30 + V((0, 2.50, 0)), (.16, .24, .20), 'paint', GUN, .012, rot=Matrix.Rotation(-t, 3, 'Y')); hang(q + d * .32 + V((0, 2.38, 0)), q + d * .55 + V((0, 4.4, 0)), .35, .022); R.box(q + d * .48 + V((0, 3.6, 0)), (.05, 2.1, .26), 'paint', DARK, .006, rot=Matrix.Rotation(-t, 3, 'Y')); R.box(q + d * .30 + V((0, 2.99, 0)), (.44, .05, .30), 'paint', DARK, .006, rot=Matrix.Rotation(-t, 3, 'Y'))
    ring(q + V((0, 2.30, 0)), (0, 1, 0), [(.268, -.03), (.272, -.03), (.272, .03), (.268, .03)], 'paint', YEL if k else (.6, .05, .03), 36)
# the one with a hand crank, for when the power is gone: a shaft comes down from the first drive to a gear box one can reach
gx, gz = 6.55, 9.75; R.box((gx, .55, gz), (.50, 1.10, .46), 'paint', GUN, .03, seg=3); R.box((gx, .03, gz), (.66, .06, .62), 'steel', r=.006); [bolt((gx + a * .28, .06, gz + b * .26), (0, 1, 0), .02) for a in (-1, 1) for b in (-1, 1)]; R.lathe((gx, 1.08, gz), (0, 1, 0), [(.16, 0), (.16, .04), (.09, .06), (.09, .14), (.05, .16)], 'steel', n=28); p = V((math.cos(.42) * 4.83, 2.3, CZ + math.sin(.42) * 4.83)); a = V((gx, 1.2, gz)); b = p + V((.25, .1, .2)); R.cyl(a, b, .032, 'steel', n=16); [R.lathe(a + (b - a) * k, b - a, [(.05, -.05), (.065, -.04), (.065, .04), (.05, .05)], 'steel', n=18) for k in (.06, .5, .92)]
R.lathe((gx, .78, gz - .23), (0, 0, -1), [(.13, 0), (.13, .03), (.07, .04), (.07, .10)], 'steel', n=28); R.piece = 'HandCrank'; A['pieces']['HandCrank'] = [gx, .78, gz - .36]; R.cyl((gx, .78, gz - .30), (gx, .78, gz - .42), .035, 'steel'); R.box((gx, .97, gz - .39), (.06, .44, .028), 'steel', r=.010); R.box((gx, .59, gz - .39), (.06, .44, .028), 'steel', r=.010)
for q in (-1, 1): y = .78 + q * .37; R.cyl((gx, y, gz - .40), (gx, y, gz - .64), .018, 'steel', n=14); R.lathe((gx, y, gz - .45), (0, 0, -1), [(.020, 0), (.029, .01), (.031, .09), (.027, .18), (.018, .19)], 'plastic', (.6, .05, .03), 18)
R.piece = ''; R.box((gx, 1.00, gz - .232), (.30, .10, .004), 'paint', YEL, 0); R.block(gx - .3, gx + .3, gz - .3, gz + .3)
A['wish'] = ['주포 1번 포탑 하부실', '회전 반경 안 출입 금지', '수동 선회 · 동력 차단 뒤 사용', '선회 기어 윤활 주기 200시간', '포탄 적재 중']

# ------------------------------------------------------------------ west: fire control desks; east: ready shells; back: hydraulics
desk(-10.2, 3.6, 90, 2.2, (.15, .18, .17), ('tac', 'sys'), 4); desk(-10.2, 6.4, 90, 2.2, (.15, .18, .17), ('pwr', 'log'), 5); chair(-9.35, 3.7, 97); chair(-9.25, 6.1, 60); R.block(X0, -9.8, 2.4, 7.6); mug((-9.98, .772, 4.3), (.60, .55, .42)); papers((-9.98, .772, 2.9), 80); papers((-9.97, .772, 5.5), 97, 3)
R.box((-11.55, 3.0, 5.0), (.10, 1.5, 3.2), 'paint', DARK, .02); scr((-11.48, 3.0, 5.0), (1, 0, 0), 2.7, 1.2, 'tac')
locker(-11.3, 9.0, 90, 1.5, 1.95, .55, (.17, .20, .18), 3); R.block(X0, -11.0, 8.2, 9.8); toolchest(-10.9, 10.7, 90); R.block(X0, -10.6, 10.3, 11.1)
def shell(o, ax, tint=(.16, .18, .13), k=1.):
    R.lathe(o, ax, [(q * k, h * k) for q, h in ((.115, 0), (.135, .02), (.135, .12), (.128, .125), (.128, .15), (.135, .155), (.135, .60), (.118, .78), (.070, .95), (.028, 1.03), (.0, 1.04))], 'paint', tint, 26); o, ax = V(o), V(ax).normalized(); R.lathe(o + ax * .122 * k, ax, [(.139 * k, 0), (.139 * k, .03 * k)], 'steel', BRASS, 26, caps=(False, False)); R.lathe(o + ax * .56 * k, ax, [(.1362 * k, 0), (.1362 * k, .045 * k)], 'paint', YEL, 26, caps=(False, False)); R.lathe(o + ax * .952 * k, ax, [(.071 * k, 0), (.028 * k, .080 * k), (0, .092 * k)], 'steel', BRASS, 20, caps=(False, False))
for r in range(3):                                       # rack of shells standing in their cups
    for i in range(16):
        x, z = 10.05 + r * .42, 2.05 + i * .42
        if (r, i) in ((0, 4), (0, 5), (1, 4), (0, 12)): ring((x, .30, z), (0, 1, 0), [(.12, 0), (.165, 0), (.165, .06), (.12, .06)], 'steel', n=22); continue
        ring((x, .30, z), (0, 1, 0), [(.12, 0), (.165, 0), (.165, .06), (.12, .06)], 'steel', n=22); shell((x, .30, z), (0, 1, 0), vary((.16, .18, .13), .1))
R.box((10.47, .15, 5.2), (1.34, .30, 6.9), 'paint', GUN, .012); R.box((10.47, .303, 5.2), (1.28, .008, 6.84), 'rubber', r=0)
for z in (1.78, 5.2, 8.62): [R.box((x, .85, z), (.05, 1.4, .05), 'paint', YEL, .006) for x in (9.83, 11.1)]
for y in (.78, 1.16): R.box((9.83, y, 5.2), (.03, .045, 6.8), 'paint', YEL, .006); R.box((11.12, y, 5.2), (.03, .045, 6.8), 'paint', YEL, .006)
for i in range(17): R.box((10.47, .78, 1.84 + i * .42), (1.26, .02, .028), 'steel', r=.003)
R.block(9.75, X1, 1.7, 8.7)
crate(10.9, 0, 9.4, 4); crate(10.85, .42, 9.42, -7, (.6, .32, .42), (.30, .27, .16)); crate(10.1, 0, 10.6, 90, (.8, .5, .5)); crate(11.05, 0, 10.55, 87); R.block(9.7, X1, 9.0, 11.0)
for i, x in enumerate((-4.6, -4.0, -3.4, -2.8, -2.2)):   # pressure bottles along the back wall
    R.lathe((x, .24, 10.95), (0, 1, 0), [(.10, 0), (.21, .05), (.22, .10), (.22, 1.55), (.20, 1.65), (.09, 1.73), (.05, 1.74), (.05, 1.84)], 'paint', vary((.10, .20, .16)), 28); [ring((x, y, 10.95), (0, 1, 0), [(.221, -.025), (.228, -.025), (.228, .025), (.221, .025)], 'steel', n=28) for y in (.55, 1.45)]; R.lathe((x, 1.50, 10.95), (0, 1, 0), [(.2212, 0), (.2212, .06)], 'paint', YEL, 28, caps=(False, False)); wheel((x, 2.02, 10.75), (0, 0, -1), .055); R.pipe([(x, 2.06, 10.95), (x, 2.30, 10.95)], .022, 'steel', n=10); R.cyl((x, 2.02, 10.93), (x, 2.02, 10.78), .03, 'steel', n=14)
R.cyl((-4.8, 2.30, 10.95), (2.7, 2.30, 10.95), .040, 'paint', (.46, .30, .05), 18); R.box((-3.4, .12, 10.95), (3.0, .22, .50), 'paint', DARK, .01); R.block(-4.95, -1.9, 10.65, Z1)
for i, x in enumerate((-.8, .7, 2.2)):                   # pumps
    R.box((x, .12, 10.6), (1.1, .16, .8), 'paint', DARK, .012); R.lathe((x - .42, .50, 10.6), (1, 0, 0), [(.20, 0), (.24, .02), (.24, .42), (.20, .44), (.10, .46), (.10, .54), (.21, .56), (.23, .60), (.23, .76), (.16, .82)], 'paint', (.10, .20, .16) if i != 1 else (.16, .20, .26), 32); [R.box((x - .20, .50 + math.sin(t) * .25, 10.6 + math.cos(t) * .25), (.36, .008, .03), 'paint', (.10, .20, .16), 0, rot=Matrix.Rotation(-t, 3, 'X')) for t in [k * pi / 8 for k in range(16)]]; R.pipe([(x + .25, .70, 10.6), (x + .25, 1.1, 10.6), (x + .25, 1.1, 10.95), (x + .25, 2.30, 10.95)], .036, 'steel', n=14, bend=.12); R.lathe((x + .25, 1.55, 10.95), (0, 1, 0), [(.036, -.06), (.07, -.055), (.07, .055), (.036, .06)], 'steel', n=20); R.lathe((x + .25, 1.80, 10.90), (0, 0, -1), [(.05, 0), (.06, .01), (.06, .04), (.052, .045)], 'steel', n=24); R.cyl((x + .25, 1.80, 10.855), (x + .25, 1.80, 10.852), .05, 'paint', (.9, .9, .85), 22, e=.0005); R.box((x + .25 + .012, 1.812, 10.850), (.034, .004, .002), 'plastic', (.6, .04, .02), 0, rot=Matrix.Rotation(.8 + i * .5, 3, 'Z')); R.block(x - .6, x + .6, 10.2, Z1)
locker(4.6, 11.02, 180, 1.8, 2.0, .6, (.16, .19, .18), 3); R.block(3.7, 5.5, 10.7, Z1)
# pipes, trays, cables under the deck
for y, z, r, m, t in ((4.25, .55, .06, 'paint', (.46, .30, .05)), (4.20, .75, .035, 'paint', (.50, .06, .04)), (4.24, .90, .025, 'steel', WHITE), (4.24, 11.0, .05, 'paint', (.10, .30, .17))):
    R.cyl((X0 + .05, y, z), (X1 - .05, y, z), r, m, t, 16)
    for x in np.arange(-10.8, 11, 2.4): R.box((x, y + .13, z), (.04, .34, r * 2 + .03), 'steel', r=.004); ring((x + .6, y, z), (1, 0, 0), [(r, -.05), (r + .012, -.048), (r + .012, .048), (r, .05)], 'steel', n=16)
for x in (-7.9, 7.9):                                    # cable trays fore and aft
    for q in (-.17, .17): R.box((x + q, 4.12, Z1 / 2), (.012, .08, Z1 - .1), 'steel', r=.002)
    for z in np.arange(.3, Z1, .45): R.box((x, 4.085, z), (.34, .01, .03), 'steel', r=.001)
    for k in range(7): R.pipe([(x - .13 + k * .043 + RN.uniform(-.006, .006), 4.112 + (k % 2) * .012, z) for z in np.linspace(.05, Z1 - .05, 9)], .015, 'rubber', [WHITE, (2, 2, 2), (7, 1, .6), (1, 3, 7)][k % 4], n=7, bend=.1, k=1)
hang((-7.9, 4.08, 5.0), (-11.4, 3.7, 5.0), .25, .025); hang((-7.9, 4.08, 4.7), (-11.4, 3.72, 4.7), .32, .018)
extinguisher(1.75, .20); extinguisher(-11.5, 1.2); beacon(-1.6, 3.0, .16); beacon(8.5, 3.6, 11.1); ladder(9.0, Z1, .1, H, 180); R.box((9.0, H - .01, Z1 - .45), (.80, .03, .80), 'paint', YEL, .01)
R.sign('stripes', (0, 2.42, .062), (0, 0, 1)); R.sign('alarm', (-1.6, 2.72, .05), (0, 0, 1)); R.sign('id', (gx, .62, gz - .232), (0, 0, -1), w=.26); R.sign('stripes', (4.6, 2.06, 10.71), (0, 0, -1)); clipboard((2.35, 1.5, .034), (0, 0, 1), 4); R.sign('note2', (-11.48, 2.2, 6.9), (1, 0, 0), turn=5)
for n_, x, z, w, t in (('spot1', -6, 2.2, 1.6, 20), ('spot2', 6.4, 8.6, 1.4, 70), ('spot1', 5.2, 1.7, 1.5, 200), ('spot2', -7.6, 9.6, 1.6, 10), ('spot1', 1.2, 10.0, 1.8, 120), ('spot2', -3.6, 9.9, 1.3, 160)): R.sign(n_, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .003, t)
R.box((3.0, .012, 1.05), (.30, .024, .22), 'cloth', (.32, .13, .06), .010, rot=Matrix.Rotation(.6, 3, 'Y'), seg=3); R.lathe((3.35, .0, .75), (0, 1, 0), [(.07, 0), (.075, .004), (.075, .16), (.03, .20), (.03, .23)], 'plastic', YEL, 20); R.pipe([(3.35, .22, .75), (3.40, .30, .78), (3.55, .36, .86)], .006, 'steel', n=8)
# ------------------------------------------------------------------ light
for x in (-9.0, 9.0):
    for z0, z1 in ((1.2, 3.6), (4.8, 7.2), (8.2, 10.4)): R.lamp((x, 4.02, z0), (x, 4.02, z1), (0, -1, 0), .20)
for x0, x1 in ((-6.0, -3.6), (3.6, 6.0)):
    for z in (.95, 10.75): R.lamp((x0, 3.9, z), (x1, 3.9, z), (0, -1, .1 if z < 5 else -.1), .16); [R.cyl((x, 3.92, z), (x, H, z), .008, 'steel', n=6) for x in (x0 + .2, x1 - .2)]
for k in range(8): t = k * pi / 4; d = V((math.cos(t), 0, math.sin(t))); s = V((-d.z, 0, d.x)); c = V((0, 4.45, CZ)) + d * 2.7; R.lamp(c - s * .7, c + s * .7, (0, -1, 0), .16)
for a, b, n in (((X0 + .3, .15, .04), (-1.1, .15, .04), (0, 0, 1)), ((1.1, .15, .04), (X1 - .3, .15, .04), (0, 0, 1)), ((X0 + .04, .15, .4), (X0 + .04, .15, Z1 - .4), (1, 0, 0)), ((X1 - .04, .15, .4), (X1 - .04, .15, Z1 - .4), (-1, 0, 0)), ((X0 + .3, .15, Z1 - .04), (X1 - .3, .15, Z1 - .04), (0, 0, -1))): redline(a, b, n)
A['views'] = [[(-7.4, 1.66, .9), (2.5, 2.0, 7.5)], [(5.9, 1.66, 10.4), (-1, 2.2, 4.5)], [(-7.6, 1.66, 8.6), (-11, 1.3, 3.4)], [(7.6, 1.66, 3.0), (10.8, .9, 6.6)], [(5.9, 1.5, 8.5), (6.8, .8, 10)], [(-3.2, 1.66, 8.9), (.6, 1.1, 11)]]
bake(R, 'turret', os.path.abspath(sys.argv[sys.argv.index('--') + 1]), eyes_in(X0 + .8, X1 - 2.2, .5, Z1 - 1.2))
