"""Shell hoist room, deck 5: two endless hoists carry the main gun's shells through it.   blender -b --factory-startup --python room_shell_lift.py -- ../game/godot/models   (bash room_run.sh shell_lift DIR for photographs)"""
SEED = 12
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
# ------------------------------------------------------------------ shell hoist room: 17.4 x 11.4 m, oxide red and cream
X0, X1, Z1, H = -8.7, 8.7, 11.4, 4.6; RED, CREAM, IRON = (.27, .055, .030), (.70, .64, .50), (.12, .115, .11); HX, HZ = 0., 6.6
lining((X0, 0), (X1, 0), H, RED, CREAM, BLUE, [(-X0 - .7, -X0 + .7, 2.2)], 1.2, 4, 1.25); lining((X1, 0), (X1, Z1), H, RED, CREAM, BLUE, (), 1.2, 4, 1.25); lining((X1, Z1), (X0, Z1), H, RED, CREAM, BLUE, (), 1.2, 4, 1.25); lining((X0, Z1), (X0, 0), H, RED, CREAM, BLUE, (), 1.2, 4, 1.25); door(band=BLUE, tint=CREAM)
SX, SZ0, SZ1 = 1.95, 5.55, 7.65                          # the well both hoists run in
for x0, x1, z0, z1 in ((X0, X1, 0, SZ0), (X0, X1, SZ1, Z1), (X0, -SX, SZ0, SZ1), (SX, X1, SZ0, SZ1)): R.deck(x0, x1, z0, z1, 0, 'steel', tint=(.42, .41, .40)); R.deck(x0, x1, z0, z1, H, 'paint', up=False, tint=(.30, .27, .22))
R.floor(X0, X1, 0, Z1); R.block(-SX - .1, SX + .1, SZ0 - .1, SZ1 + .1)
# raised diamonds on the plates, only where one walks most
for i in range(34):
    for j in range(13):
        if abs(i - 16.5) > 5 and j > 6: continue
        x, z = -5.0 + i * .30, .45 + j * .36; R.box((x + (j % 2) * .15, .001, z), (.085, .006, .018), 'steel', (.6, .6, .6), 0, rot=Matrix.Rotation(.78 if (i + j) % 2 else -.78, 3, 'Y'))
for x in np.arange(X0 + 1.45, X1, 1.45): R.box((x, .001, SZ0 / 2), (.012, .003, SZ0), 'rubber', r=0)
# the well: lining downwards and upwards, dark at both ends
for y0, y1 in ((-2.6, 0), (H, H + 1.8)):
    for a, b in (((-SX, SZ0), (-SX, SZ1)), ((-SX, SZ1), (SX, SZ1)), ((SX, SZ1), (SX, SZ0)), ((SX, SZ0), (-SX, SZ0))): R.wall(b, a, y0, y1, 'paint', IRON); R.wall(a, b, y0, y1, 'paint', IRON)
R.deck(-SX, SX, SZ0, SZ1, -2.6, 'rubber'); R.deck(-SX, SX, SZ0, SZ1, H + 1.8, 'rubber', up=False)
for y in (.0, H):
    for z in (SZ0, SZ1): R.box((0, y, z), (SX * 2 + .3, .20, .16), 'paint', RED, .010); [bolt((x, y + (.1 if y == 0 else -.1), z), (0, 1 if y == 0 else -1, 0), .016) for x in np.arange(-1.9, 2, .38)]
    for x in (-SX, SX): R.box((x, y, HZ), (.16, .20, SZ1 - SZ0 + .1), 'paint', RED, .010)
R.lamp((-1.6, -1.2, SZ1 - .02), (1.6, -1.2, SZ1 - .02), (0, 0, -1), .06, on=False)
def shell(o, ax, tint=(.17, .20, .15), L=1.5, r=.19, band=YEL):       # a big one: base, driving bands, body, fuze
    o, ax = V(o), V(ax).normalized(); R.lathe(o, ax, [(r * .86, 0), (r, .02), (r, .13), (r * .96, .135), (r * .96, .16), (r, .165), (r, L * .56), (r * .95, L * .66), (r * .80, L * .78), (r * .56, L * .89), (r * .28, L * .965), (.02, L)], 'paint', tint, 32)
    for k in (.05, .175): R.lathe(o + ax * k, ax, [(r + .004, 0), (r + .007, .006), (r + .007, .024), (r + .004, .03)], 'steel', BRASS, 32, caps=(False, False))
    R.lathe(o + ax * L * .5, ax, [(r + .001, 0), (r + .001, .06)], 'paint', band, 32, caps=(False, False)); R.lathe(o + ax * L * .885, ax, [(r * .575, 0), (r * .30, L * .082), (.026, L * .118), (0, L * .124)], 'steel', BRASS, 24, caps=(False, False)); ring(o + ax * .001, -ax, [(r * .30, 0), (r * .42, 0), (r * .42, .008), (r * .30, .008)], 'steel', n=20)
# ------------------------------------------------------------------ two hoists side by side
A['moves'] = {'HoistUp': 'climbs 2.3 m and starts again: endless', 'HoistDown': 'sinks 2.3 m and starts again: endless', 'Grab': 'runs along x under the monorail, -6..6', 'Gate': 'slides up 1.1 m when a cradle stands level'}
for s, name in ((-1, 'HoistUp'), (1, 'HoistDown')):
    cx = s * .98
    for q in (-1, 1):                                    # guide rails, a channel each, with chains behind
        x = cx + q * .80; R.box((x, H / 2 - .4, HZ + .72), (.05, H + 4.2, .16), 'paint', IRON, .006); R.box((x - q * .05, H / 2 - .4, HZ + .72), (.06, H + 4.2, .02), 'steel', r=.003); R.box((x - q * .05, H / 2 - .4, HZ + .80), (.06, H + 4.2, .02), 'steel', r=.003); [bolt((x - q * .025, y, HZ + .72), (-q, 0, 0), .012) for y in np.arange(.2, H, .55)]
    R.piece = name; A['pieces'][name] = [cx, 0, HZ]
    for q in (-1, 1):
        x = cx + q * .67
        for i in range(74): y = -2.0 + i * .095; R.box((x, y, HZ + .72), (.012 if i % 2 else .030, .088, .046), 'steel', (.55, .5, .42), .010, seg=1); R.cyl((x - .024, y + .047, HZ + .72), (x + .024, y + .047, HZ + .72), .011, 'steel', n=8, e=.001)
    for i, y in enumerate((-1.55, .75, 3.05)):
        R.box((cx, y, HZ + .70), (1.36, .12, .06), 'paint', RED, .008); full = (i + (s > 0)) % 3 != 2
        for q in (-1, 1):                                # the cradle's forks, lined with rubber
            x = cx + q * .42; R.box((x, y + .02, HZ + .36), (.07, .10, .70), 'paint', RED, .008); ring((x - .05, y + .275, HZ + .22), (1, 0, 0), [(.198, 0), (.235, 0), (.235, .10), (.198, .10)], 'steel', (.5, .5, .5), 20, pi * .5 - 1.75, pi * .5 + 1.75) if False else None
            for t0 in (-1, 1): R.box((x, y + .13, HZ + .22 + t0 * .21), (.09, .22, .035), 'steel', r=.006, rot=Matrix.Rotation(t0 * .5, 3, 'X')); R.box((x, y + .125, HZ + .22 + t0 * .185), (.10, .18, .014), 'rubber', r=.004, rot=Matrix.Rotation(t0 * .5, 3, 'X'))
            R.lathe((x + q * .27 - .02, y, HZ + .72), (1, 0, 0), [(.05, 0), (.06, .006), (.06, .034), (.05, .04)], 'steel', n=20)
        if full: shell((cx - .74, y + .272, HZ + .22), (1, 0, 0), vary((.17, .20, .15), .06))
    R.piece = ''
for x in (-.98 - .67, -.98 + .67, .98 - .67, .98 + .67):  # sprockets under the ceiling
    ring((x - .02, H - .35, HZ + .72), (1, 0, 0), [(.05, 0), (.19, 0), (.19, .04), (.05, .04)], 'steel', n=36); [R.box((x, H - .35 + math.sin(t) * .20, HZ + .72 + math.cos(t) * .20), (.03, .035, .03), 'steel', r=.004, rot=Matrix.Rotation(-t, 3, 'X'), seg=1) for t in [i * pi / 9 for i in range(18)]]
R.cyl((-1.9, H - .35, HZ + .72), (1.9, H - .35, HZ + .72), .045, 'steel', n=20); [R.box((x, H - .33, HZ + .72), (.10, .26, .22), 'paint', RED, .02) for x in (-1.86, 0, 1.86)]
# cage round the well, open in front where the trays come in
for x, z in ((-SX - .06, SZ0 - .06), (SX + .06, SZ0 - .06), (-SX - .06, SZ1 + .06), (SX + .06, SZ1 + .06), (0, SZ0 - .06)): R.box((x, H / 2, z), (.12, H, .12), 'paint', YEL, .010); R.box((x, .015, z), (.24, .03, .24), 'steel', r=.004)
def mesh(a, b, y0, y1, step=.075, r=.0035):
    a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; c = (a + b) / 2
    for y in (y0, y1): R.box(c + V((0, y, 0)), (abs(d.x) * L + .04, .04, abs(d.z) * L + .04), 'paint', YEL, .005)
    for i in range(1, int(L / step)): p = a + d * i * step; R.cyl(p + V((0, y0, 0)), p + V((0, y1, 0)), r, 'steel', n=5, e=0)
    for i in range(1, int((y1 - y0) / step)): y = y0 + i * step; R.cyl(a + V((0, y, 0)), b + V((0, y, 0)), r, 'steel', n=5, e=0)
mesh((-SX - .06, SZ0), (-SX - .06, SZ1), .12, 2.3); mesh((SX + .06, SZ0), (SX + .06, SZ1), .12, 2.3); mesh((-SX, SZ1 + .06), (SX, SZ1 + .06), .12, 2.3, .11); mesh((-SX, SZ0 - .06), (-.08, SZ0 - .06), 1.75, 3.1, .09); mesh((.08, SZ0 - .06), (SX, SZ0 - .06), 1.75, 3.1, .09)
R.piece = 'Gate'; A['pieces']['Gate'] = [.98, .2, SZ0 - .12]; [R.box((.98, y, SZ0 - .12), (1.78, .05, .035), 'paint', YEL, .008) for y in (.26, .62, .98)]; [R.box((x, .62, SZ0 - .12), (.05, .77, .036), 'paint', YEL, .008) for x in (.14, .7, 1.26, 1.82)]; R.piece = ''
for x in (-1.95, 0, 1.95): R.box((x, 2.55, SZ0 - .15), (.20, .30, .07), 'paint', IRON, .01) if x else None; [R.lathe((x, 2.63 - i * .13, SZ0 - .185), (0, 0, -1), [(.036, 0), (.036, .01), (.028, .024), (0, .03)], ('glow', 'red')[i], n=16) for i in range(2)] if x else None
# ------------------------------------------------------------------ transfer trays: rollers from the wells to the racks
def tray(x0, x1, z, y=.86):
    for q in (-1, 1): R.box(((x0 + x1) / 2, y - .06, z + q * .27), (x1 - x0, .13, .025), 'paint', RED, .005); R.box(((x0 + x1) / 2, y + .015, z + q * .285), (x1 - x0, .025, .05), 'steel', r=.004)
    for i in range(int((x1 - x0) / .13)):
        x = x0 + .07 + i * .13; [R.lathe((x, y - .02, z + q * .02), (0, 0, q), [(.030, 0), (.022, .02), (.036, .23)], 'steel', n=12) for q in (-1, 1)]
    for x in np.linspace(x0 + .2, x1 - .2, max(2, int((x1 - x0) / 1.2))):
        for q in (-1, 1): R.box((x, (y - .1) / 2, z + q * .25), (.07, y - .1, .05), 'paint', IRON, .006); R.box((x, .012, z + q * .25), (.16, .024, .12), 'steel', r=.003)
        R.box((x, .22, z), (.05, .05, .5), 'paint', IRON, .005)
    R.block(x0, x1, z - .3, z + .3)
tray(-6.2, -.15, 4.95); tray(.15, 6.2, 4.95); shell((-4.6, 1.075, 4.95), (1, 0, 0)); shell((3.9, 1.075, 4.95), (1, 0, 0), (.30, .055, .03), band=(.8, .78, .7)); shell((1.6, 1.075, 4.95), (1, 0, 0))
R.box((-2.6, 1.20, 4.63), (.30, .40, .05), 'paint', IRON, .01); [R.lathe((-2.68 + i * .08, 1.28, 4.605), (0, 0, -1), [(.024, 0), (.024, .006), (.019, .01), (.018, .024), (0, .026)], 'plastic', c, 16) for i, c in enumerate(((.10, .45, .15), (.75, .45, .03), (.65, .04, .02)))]; R.box((-2.6, 1.13, 4.603), (.20, .06, .004), 'cloth', WHITE, 0); R.box((-2.6, .95, 4.66), (.05, .30, .03), 'steel', r=.004)
# ------------------------------------------------------------------ racks along the sides, three high, tilted by a finger's breadth
MISS = {(-1, 0, 4), (-1, 2, 2), (1, 1, 1), (1, 1, 2), (1, 2, 5), (-1, 1, 6)}
for s in (-1, 1):
    x0, x1 = sorted((s * 6.75, s * 8.35)); xm = (x0 + x1) / 2
    for z in np.arange(1.15, 11.0, 1.60): [R.box((x, 1.15, z), (.09, 2.3, .09), 'paint', IRON, .008) for x in (x0 + .22, x1 - .22)]; [R.box((x, .015, z), (.22, .03, .22), 'steel', r=.004) for x in (x0 + .22, x1 - .22)]; R.box((xm, 2.28, z), (1.3, .07, .07), 'paint', IRON, .006)
    for r in range(3):
        y = .34 + r * .66
        for x in (x0 + .22, x1 - .22): R.box((x, y - .09, 5.95), (.10, .07, 9.75), 'paint', RED, .006)
        for i in range(19):
            z = 1.40 + i * .505
            if z > 10.8: continue
            for x in (x0 + .22, x1 - .22): R.box((x, y - .035, z), (.09, .05, .34), 'rubber', (1.6, 1.5, 1.4), .012); [R.box((x, y + .06, z + q * .205), (.06, .20, .03), 'steel', r=.005) for q in (-1, 1)]
            if (s, r, i) in MISS: continue
            shell((s * 6.80 + s * RN.uniform(0, .04), y + .175, z), (s, 0, 0) if False else (s, 0, 0), vary((.17, .20, .15) if r < 2 else (.30, .055, .03), .08), 1.45, .185, YEL if r < 2 else (.8, .78, .7)) if False else shell((s * 8.30, y + .175, z), (-s, 0, 0), vary((.17, .20, .15) if r < 2 else (.30, .055, .03), .08), 1.45, .185, YEL if r < 2 else (.8, .78, .7))
            if (i + r) % 3 == 0: R.pipe([(s * 7.45, y + .16, z - .215), (s * 7.45, y + .365, z - .06), (s * 7.45, y + .365, z + .06), (s * 7.45, y + .16, z + .215)], .008, 'cloth', (.75, .34, .05), n=6, bend=.09)
    R.block(min(s * 6.75, s * 8.7), max(s * 6.75, s * 8.7), 1.0, 11.1)
# ------------------------------------------------------------------ monorail with its grab
R.box((0, 3.90, 3.6), (16.6, .24, .02), 'paint', YEL, .003); [R.box((0, y, 3.6), (16.6, .022, .15), 'paint', YEL, .004) for y in (3.785, 4.02)]
for x in (-7.4, -4.4, -1.5, 1.5, 4.4, 7.4): R.box((x, 4.31, 3.6), (.12, .58, .10), 'paint', IRON, .006); [bolt((x + a * .04, 4.034, 3.6 + b * .055), (0, 1, 0), .010) for a in (-1, 1) for b in (-1, 1)]
R.piece = 'Grab'; gx = -3.0; A['pieces']['Grab'] = [gx, 0, 3.6]
for a in (-1, 1):
    for b in (-1, 1): R.lathe((gx + a * .20, 3.835, 3.6 + b * .035), (0, 0, b), [(.055, 0), (.055, .03), (.066, .034), (.066, .042), (.03, .048)], 'steel', n=20)
    R.box((gx, 3.72, 3.6 + a * .10), (.62, .30, .020), 'paint', RED, .006)
R.box((gx, 3.52, 3.6), (.62, .20, .34), 'paint', RED, .02); R.lathe((gx + .31, 3.52, 3.6), (1, 0, 0), [(.12, 0), (.12, .24), (.09, .28)], 'paint', IRON, 26); R.lathe((gx - .30, 3.40, 3.6), (1, 0, 0), [(.10, 0), (.10, .60)], 'steel', n=24); [R.cyl((gx + q * .16, 3.38, 3.68), (gx + q * .16, 2.62, 3.68), .007, 'steel', n=8) for q in (-1, 1)]
R.box((gx, 2.57, 3.6), (1.0, .12, .18), 'paint', YEL, .015)
for q in (-1, 1):
    x = gx + q * .36
    for b in (-1, 1): R.pipe([(x, 2.55, 3.6 + b * .05), (x, 2.40, 3.6 + b * .25), (x, 2.15, 3.6 + b * .245), (x, 2.02, 3.6 + b * .10)], .020, 'steel', n=12, bend=.10); R.box((x, 2.20, 3.6 + b * .212), (.09, .18, .018), 'rubber', r=.006)
shell((gx - .72, 2.21, 3.6), (1, 0, 0)); R.pipe([(gx + .30, 3.45, 3.48), (gx + .42, 2.9, 3.40), (gx + .40, 1.55, 3.38)], .010, 'rubber', n=8, bend=.3); R.box((gx + .40, 1.44, 3.38), (.07, .24, .05), 'plastic', YEL, .012); [R.cyl((gx + .40, 1.52 - i * .055, 3.356), (gx + .40, 1.52 - i * .055, 3.348), .014, 'plastic', c, n=12) for i, c in enumerate((BLACK, BLACK, (.6, .05, .03)))]; R.piece = ''
# ------------------------------------------------------------------ hoist master's stand, charge lockers, hand cart
desk(-3.6, 9.3, 0, 2.0, (.20, .17, .14), ('pwr', 'sys'), 8); chair(-3.5, 10.1, 10, (.20, .09, .05)); R.block(-4.6, -2.6, 8.9, 9.7); mug((-2.85, .772, 9.5), (.62, .12, .07)); papers((-4.3, .772, 9.45), 14)
locker(2.9, 11.02, 180, 2.4, 2.1, .62, (.34, .075, .045), 4, False); R.block(1.7, 4.1, 10.7, Z1)
for i in range(4): c = 1.7 + .6 * (i + .5); R.lathe((2 * 2.9 - c, 1.15, 10.69), (0, 0, -1), [(.05, 0), (.05, .01), (.02, .014), (.02, .05)], 'steel', n=20); wheel((2 * 2.9 - c, 1.15, 10.63), (0, 0, -1), .10, IRON, 3)
def charge(x, y, z): R.lathe((x, y, z), (0, 1, 0), [(.12, 0), (.13, .006), (.13, .60), (.12, .606), (.12, .63), (.135, .634), (.135, .68), (.12, .69)], 'steel', BRASS, 28); ring((x, y + .3, z), (0, 1, 0), [(.1305, -.03), (.132, -.03), (.132, .03), (.1305, .03)], 'paint', (.62, .05, .03), 28); R.pipe([(x - .06, y + .69, z), (x - .06, y + .73, z), (x + .06, y + .73, z), (x + .06, y + .69, z)], .007, 'steel', n=8, bend=.02)
for i in range(5):
    for j in range(2): charge(4.75 + i * .29, 0, 10.90 - j * .30) if (i, j) != (4, 1) else None
R.block(4.55, 6.1, 10.4, Z1)
R.M = at(4.4, 0, 2.2, 28); R.box((0, .30, 0), (1.5, .05, .62), 'paint', YEL, .012); [R.lathe((a * .55, .125, b * .24 - .025), (0, 0, 1), [(.10, 0), (.122, .008), (.122, .042), (.10, .05)], 'rubber', n=26) for a in (-1, 1) for b in (-1, 1)]; [R.box((a * .55, .20, b * .24), (.06, .16, .08), 'steel', r=.006) for a in (-1, 1) for b in (-1, 1)]; R.pipe([(-.72, .32, -.26), (-.84, .98, -.26), (-.84, .98, .26), (-.72, .32, .26)], .017, 'steel', n=12, bend=.10); [charge(-.42 + i * .28, .325, -.13 + (i % 2) * .27) for i in range(4)]; R.box((.52, .37, .12), (.26, .09, .20), 'cloth', (.45, .40, .30), .03, seg=3); R.M = I3; A['posts'].append([4.4, 2.2, .62])
# hand crank for a jammed hoist
R.box((-2.55, 1.0, 7.0), (.36, .60, .50), 'paint', IRON, .03, seg=3); R.box((-2.55, .35, 7.0), (.22, .70, .30), 'paint', IRON, .01); R.box((-2.55, .02, 7.0), (.5, .04, .6), 'steel', r=.004); wheel((-2.80, 1.02, 7.0), (-1, 0, 0), .24, YEL, 5); R.cyl((-2.80, 1.02 + .24, 7.0), (-2.96, 1.02 + .24, 7.0), .016, 'plastic', (.6, .05, .03), n=14); R.cyl((-2.37, 1.1, 7.0), (-SX + .1, 1.1, 7.0), .035, 'steel'); R.block(-2.9, -2.3, 6.7, 7.3)
# ------------------------------------------------------------------ pipes, sprinklers, trays, small things
for z, r, t in ((1.0, .055, (.55, .05, .03)), (9.9, .055, (.55, .05, .03))):
    R.cyl((X0 + .04, 4.25, z), (X1 - .04, 4.25, z), r, 'paint', t, 18)
    for x in np.arange(-7.8, 8, 1.95): R.box((x, 4.42, z), (.03, .36, .13), 'steel', r=.003); R.cyl((x + .7, 4.20, z), (x + .7, 4.09, z), .014, 'steel', n=10); R.lathe((x + .7, 4.09, z), (0, -1, 0), [(.012, 0), (.03, .02), (.032, .024), (.006, .026)], 'steel', n=14)
for q in (-.15, .15): R.box((0, 4.22, 1.7 + q), (17.2, .07, .012), 'steel', r=.002)
for x in np.arange(X0 + .2, X1, .5): R.box((x, 4.19, 1.7), (.03, .01, .30), 'steel', r=.001)
for k in range(6): R.pipe([(x, 4.215 + (k % 2) * .012, 1.59 + k * .043 + RN.uniform(-.006, .006)) for x in np.linspace(X0 + .05, X1 - .05, 9)], .015, 'rubber', [WHITE, (3, 3, 3), (7, 1, .6)][k % 3], n=7, bend=.1, k=1)
hang((-2.5, 4.2, 1.7), (-2.55, 3.4, .1), .1, .02); extinguisher(1.75, .20); extinguisher(-2.3, 11.15); beacon(-1.7, 3.1, .16); beacon(0, 3.55, SZ0 - .22); clipboard((-2.4, 1.6, .034), (0, 0, 1), -4); clipboard((-2.75, 1.58, .034), (0, 0, 1), 3); R.sign('stripes', (0, 2.42, .062), (0, 0, 1)); R.sign('alarm', (-1.7, 2.80, .05), (0, 0, 1), w=.4); [R.sign('stripes', (s * .98, 1.68, SZ0 - .13), (0, 0, -1), w=1.6) for s in (-1, 1)]; R.sign('note1', (-2.3, 1.45, SZ0 - .13), (0, 0, -1)) if False else None; R.sign('id', (-2.55, 1.15, 6.749), (0, 0, -1), w=.24)
for i, x in enumerate((3.0, 3.35, 3.7)): R.pipe([(x, 1.72, .034), (x, 1.70, .10), (x, 1.75, .11)], .007, 'steel', n=8, bend=.02); ring((x, 1.60, .10), (0, 0, 1), [(.10, -.03), (.13, -.03), (.13, .03), (.10, .03)], 'plastic', (YEL, (.62, .2, .04), YEL)[i], 24, .35, pi - .35 + pi * .0) ; [R.lathe((x + q * .115, 1.60, .07), (0, 0, 1), [(.05, 0), (.055, .01), (.055, .05), (.045, .06)], 'plastic', BLACK, 18) for q in (-1, 1)]       # ear defenders on their hooks
for n_, x, z, w, t in (('spot1', -3, 2.2, 1.6, 20), ('spot2', 3.0, 8.6, 1.4, 70), ('spot1', 5.2, 6.7, 1.5, 200), ('spot2', -5.0, 7.6, 1.6, 10), ('spot1', .6, 3.4, 1.8, 120)): R.sign(n_, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .004, t)
for x0, x1, z in ((-6.4, 6.4, 4.45), (-6.4, 6.4, 8.05)):
    for i in range(int((x1 - x0) / .32)): R.box((x0 + .16 + i * .32, .002, z), (.16, .005, .10), 'paint', YEL, 0, rot=Matrix.Rotation(.6, 3, 'Y'))
A['wish'] = ['주포탄 승강기', '손 넣지 마시오 · 움직이는 사슬', '적재 하중 2.4 t', '화기 엄금', '장약 보관 · 밀폐 유지', '승강기 수동 회전', '철갑탄', '고폭탄']
# ------------------------------------------------------------------ light
for x in (-5.2, 5.2):
    for z in (1.9, 6.2, 9.0): R.lamp((x - 1.1, 4.05, z), (x + 1.1, 4.05, z), (0, -1, 0), .20); [R.cyl((x + q, 4.06, z), (x + q, H, z), .008, 'steel', n=6) for q in (-.8, .8)]
for z in (1.9, 9.0): R.lamp((-1.1, 4.05, z), (1.1, 4.05, z), (0, -1, 0), .20); [R.cyl((q, 4.06, z), (q, H, z), .008, 'steel', n=6) for q in (-.8, .8)]
for s in (-1, 1): R.lamp((s * 1.86, .5, SZ1 - .08), (s * 1.86, 4.1, SZ1 - .08), (-s, 0, -.6), .06); R.lamp((s * 6.62, 2.44, 1.4), (s * 6.62, 2.44, 10.6), (s * .7, -1, 0), .05)
for a, b, n in (((X0 + .3, .16, .04), (-1.1, .16, .04), (0, 0, 1)), ((1.1, .16, .04), (X1 - .3, .16, .04), (0, 0, 1)), ((X0 + .3, .16, Z1 - .04), (X1 - .3, .16, Z1 - .04), (0, 0, -1)), ((-6.55, 2.36, 1.2), (-6.55, 2.36, 10.8), (1, 0, 0)), ((6.55, 2.36, 1.2), (6.55, 2.36, 10.8), (-1, 0, 0))): redline(a, b, n)
A['views'] = [[(-4.6, 1.66, 1.0), (1.5, 1.7, 7.0)], [(5.9, 1.66, 3.0), (-1.5, 1.6, 6.5)], [(-1.0, 1.66, 2.8), (.6, 1.2, 6.6)], [(-5.4, 1.66, 3.2), (-8, 1.0, 8)], [(-5.6, 1.66, 7.6), (2.5, 1.0, 10.6)], [(5.6, 1.66, 9.6), (-2, 1.6, 5)]]
bake(R, 'shell_lift', os.path.abspath(sys.argv[sys.argv.index('--') + 1]), eyes_in(X0 + 2.2, X1 - 2.2, .5, 4.4) + eyes_in(X0 + 2.2, X1 - 2.2, 8.0, Z1 - 1.0, n=10, seed=4) + eyes_in(-6, -3, 5.5, 8, n=5, seed=5) + eyes_in(3, 6, 5.5, 8, n=5, seed=6))
