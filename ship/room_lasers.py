"""Point defence laser room, deck 5: three beam lines with their lenses.   blender -b --factory-startup --python room_lasers.py -- ../game/godot/models   (bash room_run.sh lasers DIR for photographs)"""
SEED = 13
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
# ------------------------------------------------------------------ point defence lasers: 23.4 x 11.4 m, white and clean, violet glass and copper
X0, X1, Z1, H = -11.7, 11.7, 11.4, 4.2; PALE, SOFT, GRAPH, COPPER, VIOLET = (.74, .76, .77), (.52, .56, .59), (.055, .06, .068), (.95, .50, .30), (.16, .07, .42)
lining((X0, 0), (X1, 0), H, SOFT, PALE, BLUE, [(-X0 - .7, -X0 + .7, 2.2)], 1.5, 0, .9); lining((X1, 0), (X1, Z1), H, SOFT, PALE, BLUE, (), 1.5, 0, .9); lining((X1, Z1), (X0, Z1), H, SOFT, PALE, BLUE, (), 1.5, 0, .9); lining((X0, Z1), (X0, 0), H, SOFT, PALE, BLUE, (), 1.5, 0, .9); door(tint=PALE)
R.deck(X0, X1, 0, Z1, -.01, 'rubber'); R.floor(X0, X1, 0, Z1); R.deck(X0, X1, 0, Z1, H, 'paint', up=False, tint=(.10, .11, .12))
for i in range(39):                                      # raised floor of 0.6 m tiles, a few with vents
    for j in range(19):
        x, z = X0 + .3 + i * .6, .3 + j * .6; R.box((x, -.004, z), (.594, .012, .594), 'plastic', vary((.36, .38, .40), .06), .002, seg=1)
        if (i * 7 + j * 5) % 23 == 0: [R.box((x, .0025, z - .22 + k * .055), (.46, .002, .022), 'rubber', r=0) for k in range(9)]
for i in range(16):                                      # ceiling of filter panels between rails
    for j in range(8): x, z = X0 + .73 + i * 1.4625, .71 + j * 1.425; R.box((x, H - .05, z), (1.40, .05, 1.36), 'plastic', vary((.60, .62, .63), .03), .006); [R.box((x, H - .077, z - .54 + k * .12), (1.24, .004, .05), 'plastic', (.32, .34, .35), 0) for k in range(10)] if (i + j) % 3 == 0 else None
# ------------------------------------------------------------------ three beam lines on granite tables, front to back
def post(x, z, y, top, h2=.0):                           # optic post on its foot
    R.box((x, y + .008, z), (.12, .016, .07), 'steel', (.25, .25, .27), .003); [R.cyl((x + q * .045, y + .016, z), (x + q * .045, y + .026, z), .008, 'steel', n=8) for q in (-1, 1)]; R.cyl((x, y + .016, z), (x, y + .10, z), .019, 'steel', (.12, .12, .14), n=16); R.cyl((x, y + .08, z), (x, top, z), .0125, 'steel', n=14); R.lathe((x + .019, y + .08, z), (1, 0, 0), [(.004, 0), (.010, .004), (.010, .018), (.004, .020)], 'plastic', BLACK, 10)
def lens(x, z, y, by, r=.09, glass=VIOLET, ax=(1, 0, 0)):  # ring mount with a real lens in it and three adjusting screws
    ax = V(ax); post(x, z, y, by - r - .012); o = V((x, by, z)); ring(o, ax, [(r, -.018), (r + .022, -.018), (r + .024, -.014), (r + .024, .014), (r + .022, .018), (r, .018)], 'steel', (.10, .10, .12), 40); ring(o, ax, [(r - .006, .010), (r + .001, .010), (r + .001, .016), (r - .006, .016)], 'steel', COPPER, 40)
    R.lathe(o, ax, [(0, -.014), (r * .5, -.0115), (r, -.004), (r, .004), (r * .5, .0115), (0, .014)], 'mirror', tuple(.35 + g for g in glass), 32, caps=(False, False)); s = V((0, 1, 0)).cross(ax)
    for t in (.7, 2.4, 4.7): d = V((0, 1, 0)) * math.sin(t) + s * math.cos(t); R.lathe(o + d * (r + .022), d, [(.006, 0), (.006, .014), (.013, .016), (.013, .032), (.011, .034)], 'steel', COPPER, 12)
def mirror45(x, z, y, by, yaw, r=.10):
    post(x, z, y, by - r); R.M = at(x, by, z, yaw); R.box((0, 0, -.03), (.25, .25, .022), 'steel', (.10, .10, .12), .005); R.lathe((0, 0, -.018), (0, 0, 1), [(r + .008, 0), (r + .008, .016), (r, .020)], 'steel', (.2, .2, .22), 36); R.lathe((0, 0, .0025), (0, 0, 1), [(r, 0), (r, .002)], 'mirror', (.9, .85, 1.), 36)
    for a, b in ((-1, -1), (1, 1), (-1, 1)): R.lathe((a * .10, b * .10, -.041), (0, 0, -1), [(.007, 0), (.007, .02), (.016, .022), (.016, .045), (.013, .048)], 'steel', COPPER, 14)
    R.M = I3
TX0, TX1, TY, BY = -8.6, 8.2, .92, 1.22
A['moves'] = {'Carriage0': 'lens carriage slides 0.4 m along x when the lasers aim', 'Carriage1': 'the same', 'Carriage2': 'the same, one of them stuck', 'Aim0': 'turns about y with the emitter outside', 'Aim1': 'turns about y with the emitter outside', 'Aim2': 'turns about y with the emitter outside'}
for k, z in enumerate((4.2, 6.7, 9.2)):
    for x0, x1 in ((TX0, -.24), (-.16, TX1)): R.box(((x0 + x1) / 2, TY - .13, z), (x1 - x0, .26, 1.10), 'stone', (.10, .105, .12), .008); R.box(((x0 + x1) / 2, TY + .001, z), (x1 - x0 - .06, .006, 1.02), 'steel', (.34, .35, .37), .001)
    for x in np.arange(TX0 + .1, TX1, .1):               # threaded holes, the row on each side
        for q in (-.44, -.34, .34, .44): R.cyl((x, TY + .004, z + q), (x, TY + .0048, z + q), .0045, 'rubber', n=6, e=0)
    for x in (-7.8, -4.4, -1.1, .9, 4.2, 7.4):           # isolating legs, air bellows on top
        R.box((x, .03, z), (.42, .06, .86), 'paint', GRAPH, .008); R.box((x, .30, z), (.26, .50, .70), 'paint', PALE, .02)
        for q in (-.24, .24): R.lathe((x, .55, z + q), (0, 1, 0), [(.10, 0), (.13, .015), (.10, .03), (.13, .045), (.10, .06), (.12, .075), (.12, .11)], 'rubber', n=24)
    R.box((-.2, .22, z), (15.6, .06, .06), 'paint', GRAPH, .008); R.block(TX0 - .1, TX1 + .1, z - .56, z + .56)
    # laser head: ribbed box with copper cooling plates, the glass rod seen through its open flank on the middle line
    hx = -7.35; R.box((hx, TY + .06, z), (2.1, .10, .62), 'steel', (.16, .16, .18), .008)
    for q in (-1, 1): R.box((hx + q * 1.0, BY + .04, z), (.10, .52, .60), 'paint', PALE, .018)
    if k != 1:
        R.box((hx, BY + .04, z), (1.92, .50, .56), 'paint', PALE, .025, seg=3); [R.box((hx - .84 + i * .07, BY + .30, z), (.020, .035, .44), 'steel', (.35, .36, .38), .002, seg=1) for i in range(25)]; R.box((hx + .1, BY + .10, z - .282), (.9, .20, .006), 'paint', BLUE, .002); R.box((hx - .62, BY + .10, z - .285), (.20, .13, .008), 'glow', r=.002); [R.lathe((hx + .72, BY + .14 - i * .06, z - .28), (0, 0, -1), [(.013, 0), (.013, .004), (.009, .012), (0, .014)], ('glow', 'glow', 'red')[i], n=12) for i in range(3)]
    else:                                                # opened for repair: rod, flash lamps, coolant
        R.box((hx, BY + .04, z + .27), (1.92, .50, .02), 'paint', PALE, .004); R.box((hx, TY + .125, z), (1.9, .03, .5), 'steel', COPPER, .004)
        R.cyl((hx - .82, BY + .02, z), (hx + .82, BY + .02, z), .052, 'mirror', (.62, .25, .85), 28)
        for a in range(6): t = a * pi / 3 + .5; c = V((0, math.sin(t) * .13, math.cos(t) * .13)); R.cyl(V((hx - .80, BY + .02, z)) + c, V((hx + .80, BY + .02, z)) + c, .018, 'lamp' if False else 'ceramic', (.85, .88, 1.), 12); [R.cyl(V((hx + s * .80, BY + .02, z)) + c, V((hx + s * .90, BY + .02, z)) + c, .024, 'steel', COPPER, 12) for s in (-1, 1)]
        for x in (-.75, -.25, .25, .75): ring((hx + x, BY + .02, z), (1, 0, 0), [(.155, -.02), (.19, -.02), (.19, .02), (.155, .02)], 'steel', COPPER, 36); R.box((hx + x, TY + .165, z), (.05, .09, .10), 'steel', COPPER, .004)
        R.M = at(hx + .1, TY - .63, z - .82, 0); R.box((0, .02, 0), (1.92, .022, .50), 'paint', PALE, .006, rot=Matrix.Rotation(-.25, 3, 'X')); R.M = I3
    for i in range(4): hang((hx - .75 + i * .50, BY + .10, z + .30), (hx - .75 + i * .50, .12, z + .62), -.10, .022, [(1, 3, 9), (9, 1.4, .8)][i % 2])
    # the tube the beam runs in, then optics in the open, then the tube to the turret outside
    R.lathe((-6.28, BY, z), (1, 0, 0), [(.12, 0), (.12, .03), (.07, .035), (.07, .62), (.12, .625), (.12, .655)], 'steel', (.55, .55, .58), 32); bolts((-6.25, BY, z), (1, 0, 0), .10, 8, .008)
    for i, (x, r) in enumerate(((-5.2, .11), (-4.72, .08), (-4.3, .08), (-3.1, .13), (-2.7, .13), (-1.9, .10), (.6, .14), (1.05, .14), (2.0, .10), (3.9, .15), (4.3, .15), (4.7, .12))): lens(x, z, TY + .004, BY, r, (VIOLET, (.10, .22, .45), (.40, .22, .10))[(i + k) % 3])
    for q in (-.10, .10): R.cyl((-3.9, TY + .035, z + q), (3.4, TY + .035, z + q), .014, 'steel', n=12) if False else None
    R.piece = 'Carriage%d' % k; cx = (-.95, -1.15, -.75)[k]; A['pieces'][R.piece] = [cx, TY, z]; R.box((cx, TY + .055, z), (.42, .035, .34), 'steel', COPPER, .006); [R.box((cx + a * .13, TY + .030, z + b * .12), (.07, .03, .05), 'steel', r=.004) for a in (-1, 1) for b in (-1, 1)]
    for x in (-.12, 0, .12): lens(cx + x, z, TY + .072, BY, .105, VIOLET)
    R.box((cx, TY + .10, z - .15), (.12, .055, .05), 'plastic', BLACK, .006); R.piece = ''
    for q in (-.12, .12): R.box((-.95, TY + .012, z + q), (1.5, .016, .022), 'steel', r=.002)
    R.cyl((-1.68, TY + .045, z + .19), (-.22, TY + .045, z + .19), .008, 'steel', n=10); R.box((-1.76, TY + .05, z + .19), (.14, .09, .09), 'paint', GRAPH, .008)
    # side arm: a splitter sends a little light to the measuring head
    mirror45(2.75, z, TY + .004, BY, 135, .10); lens(2.75, z - .30, TY + .004, BY, .055, (.10, .22, .45), (0, 0, 1)); R.box((2.75, BY, z - .46), (.13, .13, .10), 'paint', GRAPH, .010); R.cyl((2.75, TY, z - .46), (2.75, BY - .06, z - .46), .014, 'steel'); hang((2.75, BY - .03, z - .51), (3.3, TY - .10, z - .56), .06, .006)
    # cover over the last stretch, its lid of violet glass
    for q in (-1, 1): R.box((6.1, BY + .02, z + q * .30), (2.2, .56, .018), 'mirror', (.30, .16, .55), .003); [R.box((x, BY + .02, z + q * .30), (.035, .58, .035), 'steel', (.2, .2, .22), .004) for x in (5.0, 6.1, 7.2)]
    R.box((6.1, BY + .31, z), (2.26, .02, .64), 'paint', PALE, .006); R.lathe((5.3, BY, z), (1, 0, 0), [(.05, 0), (.15, .05), (.17, .10), (.17, 1.5), (.13, 1.56)], 'steel', (.6, .6, .63), 36); [ring((x, BY, z), (1, 0, 0), [(.17, -.012), (.21, -.012), (.21, .012), (.17, .012)], 'steel', COPPER, 36) for x in (5.6, 5.9, 6.2, 6.5)]
    R.lathe((6.86, BY, z), (1, 0, 0), [(.13, 0), (.13, 2.05)], 'paint', PALE, 32); [R.lathe((x, BY, z), (1, 0, 0), [(.13, 0), (.19, .003), (.19, .03), (.13, .033)], 'steel', n=32) for x in (7.6, 8.3)]; bolts((7.633, BY, z), (1, 0, 0), .165, 10, .009)
    # turning head and the riser to the hull above
    R.lathe((9.2, .0, z), (0, 1, 0), [(.42, 0), (.42, .05), (.30, .07), (.30, .72), (.38, .74), (.38, .82)], 'paint', GRAPH, 40); bolts((9.2, .05, z), (0, 1, 0), .37, 12, .014)
    R.piece = 'Aim%d' % k; A['pieces'][R.piece] = [9.2, BY, z]; R.lathe((9.2, .83, z), (0, 1, 0), [(.36, 0), (.36, .06), (.32, .08), (.32, .70), (.26, .80)], 'paint', PALE, 40); ring((9.2, .88, z), (0, 1, 0), [(.361, -.02), (.372, -.02), (.372, .02), (.361, .02)], 'steel', COPPER, 48); [R.box((9.2 + math.cos(t) * .325, 1.42, z + math.sin(t) * .325), (.02, .20, .10), 'steel', (.2, .2, .22), .004, rot=Matrix.Rotation(-t, 3, 'Y')) for t in (i * pi / 4 + pi / 8 for i in range(8))]; R.piece = ''
    R.lathe((9.2, 1.64, z), (0, 1, 0), [(.30, 0), (.30, .04), (.20, .05), (.20, H - 1.9), (.34, H - 1.88), (.34, H - 1.70)], 'paint', PALE, 36); [ring((9.2, y, z), (0, 1, 0), [(.20, -.03), (.225, -.03), (.225, .03), (.20, .03)], 'steel', COPPER, 36) for y in (2.1, 2.7, 3.3)]; ring((9.2, 2.42, z), (0, 1, 0), [(.201, -.05), (.206, -.05), (.206, .05), (.201, .05)], 'paint', YEL, 36); A['posts'].append([9.2, z, .48])
    # small things left on the table's edge
    R.box((3.4, TY + .02, z + .40), (.16, .035, .12), 'plastic', (.14, .30, .46), .008); R.box((-3.6 + k * .4, TY + .012, z - .40), (.20, .016, .14), 'cloth', (1.1, 1.1, 1.12), .006, rot=Matrix.Rotation(.3 * k, 3, 'Y')); [R.cyl((1.4 + i * .05, TY + .010, z - .42), (1.4 + i * .05 + .02, TY + .010, z - .28), .004, 'steel', n=6) for i in range(5)]
R.M = at(3.9, TY + .004, 6.30, 12); R.box((0, .055, 0), (.30, .11, .20), 'plastic', (.75, .48, .05), .014); scr((0, .068, -.101), (0, 0, -1), .16, .08, 'pwr'); [R.lathe((.11, .085 - i * .035, -.10), (0, 0, -1), [(.012, 0), (.012, .010)], 'plastic', BLACK, 14) for i in range(2)]; R.pipe([(-.08, .11, 0), (-.08, .15, 0), (.08, .15, 0), (.08, .11, 0)], .008, 'rubber', n=8, bend=.02); R.M = I3
# ------------------------------------------------------------------ coolant wall on the left: manifolds, tanks, exchangers
for i, z in enumerate((2.0, 3.1)):
    R.lathe((-11.1, .12, z), (0, 1, 0), [(.30, 0), (.42, .06), (.42, 1.62), (.30, 1.72), (.10, 1.76), (.10, 1.84)], 'steel', (.70, .72, .75), 44); R.box((-11.1, .06, z), (.7, .12, .7), 'paint', GRAPH, .01); [ring((-11.1, y, z), (0, 1, 0), [(.421, -.02), (.432, -.02), (.432, .02), (.421, .02)], 'steel', n=44) for y in (.5, 1.4)]; R.box((-10.67, .95, z), (.02, .7, .05), 'mirror', (.35, .6, .9), .004); [R.box((-10.67, .95 + s * .37, z), (.05, .05, .07), 'steel', r=.006) for s in (-1, 1)]; R.pipe([(-11.1, 1.9, z), (-11.1, 2.55, z), (-11.45, 2.55, z)], .05, 'steel', COPPER, 18, bend=.12)
R.block(X0, -10.6, 1.5, 3.6)
for y, t, r in ((2.55, COPPER, .055), (2.75, COPPER, .055), (3.0, (.70, .72, .75), .035), (3.15, (.70, .72, .75), .035)):
    R.cyl((-11.45, y, .1), (-11.45, y, 11.3), r, 'steel', t, 20)
    for z in np.arange(.8, 11.3, 1.75): R.box((-11.56, y, z), (.22, .03, .05), 'steel', r=.003); ring((-11.45, y, z), (0, 0, 1), [(r, -.02), (r + .012, -.02), (r + .012, .02), (r, .02)], 'steel', n=20)
for k, z in enumerate((4.2, 6.7, 9.2)):                  # each line's cold plate cabinet with a flow gauge and two valves
    R.box((-11.2, .85, z), (.8, 1.7, 1.3), 'paint', PALE, .015); R.box((-10.795, .85, z), (.012, 1.56, 1.2), 'paint', SOFT, .004); [R.box((-10.785, .28 + i * .035, z), (.012, .012, .9), 'rubber', r=0) for i in range(12)]; [screw((-10.789, y, z + q * .56), (1, 0, 0), .008) for y in (.14, .8, 1.56) for q in (-1, 1)]; scr((-10.785, 1.36, z - .20), (1, 0, 0), .52, .28, ('pwr', 'sys', 'pwr')[k])
    for i in range(3): R.lathe((-10.788, 1.44 - i * .09, z + .28), (1, 0, 0), [(.018, 0), (.018, .006), (.013, .016), (0, .018)], ('glow', 'glow', 'red')[i], n=14)
    R.lathe((-10.788, .95, z + .32), (1, 0, 0), [(.075, 0), (.082, .008), (.082, .03), (.074, .035)], 'steel', n=30); R.cyl((-10.753, .95, z + .32), (-10.751, .95, z + .32), .072, 'paint', (.92, .92, .88), 28, e=.0005); R.box((-10.749, .97, z + .335), (.002, .06, .005), 'plastic', (.6, .04, .02), 0, rot=Matrix.Rotation(-.6, 3, 'X'))
    for q in (-.35, .35): R.pipe([(-11.45, 2.55 if q < 0 else 2.75, z + q), (-11.12, 2.55 if q < 0 else 2.75, z + q), (-11.12, 1.70, z + q)], .032, 'steel', COPPER, 16, bend=.10); R.lathe((-11.12, 2.06, z + q), (0, 1, 0), [(.034, -.08), (.06, -.07), (.06, .07), (.034, .08)], 'steel', COPPER, 20); R.cyl((-11.12, 2.06, z + q), (-10.98, 2.06, z + q), .014, 'steel'); wheel((-10.97, 2.06, z + q), (1, 0, 0), .07, (BLUE, (.62, .06, .03))[q > 0], 4)
    for i in range(3): hang((-10.80, .16 + i * .05, z - .3 + i * .3), (-8.9, .035 + i * .004, z - .3 + i * .15), .02, .024, [(1, 3, 9), (9, 1.4, .8), WHITE][i])
    R.block(X0, -10.7, z - .68, z + .68)
# ------------------------------------------------------------------ front: control desk, clean suits, lens cupboard, bench with a half ground mirror
desk(-5.6, 1.55, 180, 2.4, (.50, .52, .54), ('tac', 'pwr'), 21); desk(-3.0, 1.55, 180, 2.2, (.50, .52, .54), ('sys', 'log'), 22)
chair(-5.5, .62, 172, (.09, .08, .18)); chair(-3.3, .60, 205, (.09, .08, .18)); R.block(-6.9, -1.8, 1.1, 2.1); mug((-4.62, .772, 1.32), (.30, .36, .60)); papers((-2.15, .772, 1.32), 188, 3)
desk_x = 4.3
R.box((desk_x, .90, .50), (2.6, .05, .78), 'stone', (.60, .60, .62), .008); [R.box((desk_x + q * 1.22, .44, .50), (.06, .87, .70), 'paint', PALE, .006) for q in (-1, 0, 1)]; R.block(desk_x - 1.3, desk_x + 1.3, 0, .92)
for i in range(3): R.box((desk_x + .62, .18 + i * .25, .87), (1.12, .235, .02), 'paint', SOFT, .005); R.box((desk_x + .62, .24 + i * .25, .885), (.30, .015, .018), 'steel', r=.004)
R.lathe((desk_x - .55, .925, .48), (0, 1, 0), [(.20, 0), (.24, .01), (.24, .05), (.225, .052), (.12, .040), (0, .036)], 'mirror', (.85, .80, 1.), 48, caps=(True, False)); R.lathe((desk_x - .55, .925, .48), (0, 1, 0), [(.28, 0), (.28, .012), (.25, .014)], 'rubber', n=40)
R.M = at(desk_x + .15, .925, .40, 0); R.lathe((0, 0, 0), (0, 1, 0), [(.12, 0), (.12, .02), (.03, .03), (.018, .04)], 'paint', GRAPH, 26); R.pipe([(0, .03, 0), (-.05, .36, 0), (-.30, .52, .05), (-.44, .44, .07)], .010, 'steel', n=10, bend=.06); ring((-.52, .40, .08), (.3, 1, 0), [(.085, -.015), (.115, -.015), (.115, .015), (.085, .015)], 'paint', GRAPH, 36); R.lathe((-.52, .40, .08), (.3, 1, 0), [(0, -.008), (.086, 0), (0, .008)], 'mirror', (.6, .75, .9), 28, caps=(False, False)); R.M = I3     # lens lamp over the work
for i in range(5): R.lathe((desk_x + .50 + i * .15, .926, .25), (0, 1, 0), [(.035, 0), (.037, .004), (.037, .12), (.014, .15), (.014, .175), (.018, .176), (.018, .20)], 'plastic', ((.55, .30, .10), (.80, .82, .84), (.80, .82, .84), (.12, .30, .55), (.55, .30, .10))[i], 20)
R.box((desk_x + .75, .933, .62), (.34, .012, .24), 'cloth', (1.05, 1.05, 1.08), .005, rot=Matrix.Rotation(.2, 3, 'Y')); [R.lathe((desk_x + .66 + i * .10, .940, .60 + i * .03), (0, 1, 0), [(.036, 0), (.036, .008), (0, .014)], 'mirror', (.7, .5, .9), 24, caps=(True, False)) for i in range(3)]
def cupboard(x, w=1.5):                                  # glazed: spare lenses standing in their racks
    for q in (-1, 1): R.box((x + q * (w / 2 - .02), 1.05, .30), (.04, 2.0, .46), 'paint', PALE, .005)
    R.box((x, .05, .30), (w, .10, .46), 'paint', GRAPH, .005); R.box((x, 2.06, .30), (w, .04, .46), 'paint', PALE, .006); R.box((x, 1.05, .085), (w - .06, 1.96, .02), 'paint', GRAPH, .002)
    for r in range(5):
        y = .14 + r * .38; R.box((x, y, .30), (w - .08, .018, .42), 'steel', (.6, .6, .62), .002)
        n = 9 if r % 2 else 7
        for i in range(n):
            if RN.random() < .16: continue
            rr = .125 if n == 7 else .085; c = V((x - w / 2 + .14 + i * (w - .28) / (n - 1), y + .02 + rr + .015, .30)); ring(c, (1, 0, .35), [(rr, -.012), (rr + .012, -.012), (rr + .012, .012), (rr, .012)], 'steel', (.12, .12, .14), 28); R.lathe(c, (1, 0, .35), [(0, -.010), (rr, -.002), (rr, .002), (0, .010)], 'mirror', RN.choice(((.60, .35, .95), (.35, .60, .90), (.90, .60, .35))), 24, caps=(False, False)); R.box(c - V((0, rr + .010, 0)), (.04, .02, .12), 'plastic', BLACK, .003)
    for q in (-1, 1): R.box((x + q * w / 4, 1.05, .535), (.03, 1.90, .02), 'steel', r=.003) if False else None; R.box((x + q * .035, 1.05, .54), (.018, .28, .022), 'steel', r=.005)
    for q in (-1, 0, 1): R.box((x + q * (w / 2 - .03), 1.05, .528), (.045, 1.92, .02), 'paint', PALE, .004)
    for y in (.13, 2.0): R.box((x, y, .528), (w - .02, .05, .02), 'paint', PALE, .004)
    R.lamp((x - w / 2 + .1, 2.03, .46), (x + w / 2 - .1, 2.03, .46), (0, -1, -.3), .03, frame=False); R.block(x - w / 2, x + w / 2, 0, .56)
cupboard(6.75); cupboard(8.35)
for i in range(4):                                       # white over-suits on hooks, goggles above
    x = 1.75 + i * .33; R.pipe([(x, 1.80, .035), (x, 1.78, .10), (x, 1.83, .12)], .007, 'steel', n=8, bend=.02)
    if i == 2: continue
    rs = []
    for y, w, d in ((1.76, .05, .03), (1.70, .15, .05), (1.55, .19, .07), (1.20, .17, .08), (.95, .20, .09), (.55, .19, .08), (.40, .18, .07)): rs.append([(x + math.cos(t) * w * (1 + .10 * math.sin(5 * t + i + y * 3)), y, .12 + math.sin(t) * d * (1 + .25 * math.sin(6 * t + i * 2 + y * 4))) for t in (a * pi / 14 for a in range(28))])
    R.loft(rs[::-1], 'cloth', (1.02, 1.03, 1.06))
for i in range(3): x = 1.85 + i * .30; R.box((x, 2.02, .06), (.19, .07, .05), 'plastic', (.12, .05, .20), .022, seg=3); R.pipe([(x - .09, 2.03, .05), (x - .06, 1.93, .10), (x + .06, 1.93, .10), (x + .09, 2.03, .05)], .006, 'rubber', n=8, bend=.05)
R.block(1.6, 2.95, 0, .3); locker(10.4, .32, 0, 1.6, 1.95, .5, PALE, 3); R.block(9.6, 11.2, 0, .6)
# back wall: power units with thick copper bars
for i in range(8):
    x = -7.6 + i * 1.95; R.box((x, 1.05, 11.05), (1.6, 2.1, .60), 'paint', PALE, .014); R.box((x, 1.05, 10.742), (1.50, 1.98, .014), 'paint', vary(SOFT), .005); [R.box((x - .32, .30 + j * .04, 10.733), (.7, .014, .010), 'rubber', r=0) for j in range(14)]; R.box((x + .42, 1.05, 10.725), (.03, .30, .022), 'steel', r=.006); [R.box((x - .55 + j * .13, 1.62, 10.733), (.085, .15, .02), 'plastic', GRAPH, .004) for j in range(6)]; [R.box((x - .55 + j * .13, 1.63 + (.03 if (i * 3 + j) % 7 else -.03), 10.715), (.035, .05, .03), 'plastic', (.72, .74, .74) if (i * 3 + j) % 7 else (.65, .06, .03), .004) for j in range(6)]; [R.lathe((x + .32 + j * .08, 1.66, 10.735), (0, 0, -1), [(.014, 0), (.014, .006), (0, .014)], 'glow' if (i + j) % 5 else 'red', n=12) for j in range(4)]
    for q in (-.3, 0, .3): R.box((x + q, 2.36, 11.12), (.05, .52, .012), 'steel', COPPER, .002)
for j, y in enumerate((2.45, 2.55, 2.65)): R.box((-.8, y, 11.12 - .018 * (j + 1)), (15.4, .06, .012), 'steel', COPPER, .002); [R.lathe((x, y, 11.36), (0, 0, -1), [(.035, 0), (.05, .02), (.035, .05), (.05, .08), (.035, .11), (.03, .19 + .018 * j)], 'ceramic', (.34, .14, .07), 18) for x in np.arange(-8.2, 7, 2.15)]
R.block(-8.5, 7.0, 10.7, Z1)
for z in (2.95, 5.45, 7.95):                             # walkway stripes between the lines, and wires overhead
    for q in (-.52, .52): R.box((-.2, .0025, z + q), (17.0, .003, .05), 'paint', YEL, 0)
for x in (-7.4, 2.75):
    for q in (-.16, .16): R.box((x + q, 3.70, Z1 / 2), (.012, .07, Z1 - .1), 'steel', r=.002)
    for z in np.arange(.3, Z1, .45): R.box((x, 3.67, z), (.32, .01, .03), 'steel', r=.001)
    for z in (2, 5.5, 9): [R.cyl((x + q, 3.7, z), (x + q, H, z), .007, 'steel', n=6) for q in (-.16, .16)]
    for k in range(6): R.pipe([(x - .12 + k * .047 + RN.uniform(-.006, .006), 3.695 + (k % 2) * .012, z) for z in np.linspace(.05, Z1 - .05, 9)], .015, 'rubber', [(6, 6, 6), (1, 3, 8), (8, 3, .6)][k % 3], n=7, bend=.1, k=1)
    for z in (4.2, 6.7, 9.2): hang((x, 3.68, z + .3), (x + .3, BY + .28 if x < 0 else 2.6, z + .22), .1, .014) if x < 0 else None
extinguisher(1.32, .20); beacon(-1.5, 2.9, .13); beacon(9.2, 2.9, 11.2); R.sign('stripes', (0, 2.42, .062), (0, 0, 1)); R.sign('alarm', (-1.5, 2.66, .05), (0, 0, 1), w=.36); R.sign('note1', (desk_x - .2, 1.55, .034), (0, 0, 1), turn=-5); R.sign('note3', (desk_x + .05, 1.62, .034), (0, 0, 1), turn=4); clipboard((desk_x + .55, 1.55, .034), (0, 0, 1), 2); [R.sign('stripes', (6.1, BY - .20, z - .3105), (0, 0, -1), w=1.35) for z in (4.2, 6.7, 9.2)]; [R.sign('id', (-7.25, BY + .10, z - .2865), (0, 0, -1), w=.3) for z in (4.2, 9.2)]
for n_, x, z, w, t in (('spot1', -9.6, 5.4, 1.3, 20), ('spot2', -9.7, 8.4, 1.1, 70)): R.sign(n_, (x, .002, z), (0, 1, 0), (0, 0, -1), w, .002, t)
R.M = at(-6.4, 0, 5.55, 24); toolx = 0; R.box((0, .06, 0), (.46, .10, .26), 'plastic', (.55, .09, .04), .015); R.box((0, .125, -.02), (.40, .02, .18), 'steel', (.3, .3, .3), .003); [R.cyl((-.16 + i * .06, .145, -.08), (-.15 + i * .055, .145, .06), .007, 'steel', n=8) for i in range(6)]; R.M = I3       # tool tray set down beside the open laser
A['wish'] = ['요격 레이저 1호 · 2호 · 3호', '보안경 없이 들어가지 마시오', '렌즈에 손대지 마시오', '광로 정렬 중', '고전압', '냉각수 공급 / 회수', '2호기 광축 틀어짐 · 수리 대기']
# ------------------------------------------------------------------ light
for z in (2.7, 5.45, 7.95, 10.3):
    for x in (-8.0, -3.0, 2.0, 7.0): R.lamp((x - 1.3, H - .09, z), (x + 1.3, H - .09, z), (0, -1, 0), .24)
R.lamp((desk_x - 1.1, 2.0, .10), (desk_x + 1.1, 2.0, .10), (0, -.8, .5), .06)
for a, b, n in (((X0 + .3, .16, .04), (-1.1, .16, .04), (0, 0, 1)), ((1.1, .16, .04), (X1 - .3, .16, .04), (0, 0, 1)), ((X1 - .04, .16, .4), (X1 - .04, .16, Z1 - .4), (-1, 0, 0)), ((X0 + .05, 2.38, .4), (X0 + .05, 2.38, Z1 - .4), (1, 0, 0)), ((-8.4, 2.14, 10.74), (6.8, 2.14, 10.74), (0, 0, -1))): redline(a, b, n)
A['views'] = [[(-1.4, 1.66, .7), (5, 1.2, 8)], [(4.6, 1.66, 5.45), (-6, 1.0, 5.9)], [(-3.9, 1.5, 5.5), (-.6, 1.15, 6.7)], [(-5.4, 1.66, 5.4), (-7.6, 1.15, 6.75)], [(-9.6, 1.66, 10.2), (-11, 1.3, 4)], [(2.6, 1.66, 2.6), (6.4, 1.1, .3)]]
bake(R, 'lasers', os.path.abspath(sys.argv[sys.argv.index('--') + 1]), eyes_in(-8, 8, 2.3, 3.4) + eyes_in(-8, 8, 4.9, 6.0, n=8, seed=4) + eyes_in(-8, 8, 7.4, 8.5, n=8, seed=5) + eyes_in(-10.4, -9, 2, 10, n=4, seed=6))
