"""Things shared by the rooms that keep the ship alive (oxygen, water, waste, lab, wash room of deck 2): machinery, vessels, benches, belongings. Built on room_kit.py."""
from room_kit import *
import random
PURPLE, STEEL2, RUST, OLIVE, TEAL, YEL, RED, GREEN, BLUE = (.30, .055, .17), (.7, .7, .7), (.30, .13, .055), (.20, .22, .12), (.07, .20, .20), (.78, .50, .03), (.55, .05, .03), (.10, .34, .17), (.08, .20, .42)
SKIN = (.62, .50, .34); PAPER = (1.15, 1.13, 1.05); LEATHER = (.10, .055, .03)


PROF = {}
def glassy():
    """Photographs only: what is made of 'water' lets the eye through, as glass and water will in the game."""
    def h(*a):
        for m in bpy.data.materials:
            if not m.name.startswith('water') or m.get('glassy'): continue
            m['glassy'] = 1; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; o = nt.nodes.new('ShaderNodeOutputMaterial'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); g = nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .03; w = nt.nodes.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .22; v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; x = nt.nodes.new('ShaderNodeMixShader'); L(v.outputs[0], t.inputs[0]); L(w.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(g.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0])
    if os.environ.get('LOOK'): bpy.app.handlers.render_pre.append(h)


class Life(Room):
    def __init__(s, seed=1): super().__init__(seed); s.rn = random.Random(seed); s.A.update(moves=[], glass=[], wish=[], views=[]); s.stack = []
    def push(s, x, y, z, yaw=0.): s.stack.append(s.M.copy()); s.M = s.M @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Y')
    def pop(s): s.M = s.stack.pop()
    def steel(s, c, d, tint=WHITE, r=.003, **k): s.box(c, d, 'steel', tint, r, **k)
    def box(s, c, d, mat, tint=WHITE, r=.004, rot=None, seg=None, skip=()):
        super().box(c, d, mat, tint, r if max(d) > .035 else 0, rot, seg or (2 if r >= .012 and max(d) > .5 else 1), skip)      # small edges need one cut only
    def add(s, vs, fs, *a, **k):
        super().add(vs, fs, *a, **k)
        if os.environ.get('PROF'):
            f = sys._getframe(1)
            while 'room_life_parts' in f.f_code.co_filename or 'room_kit' in f.f_code.co_filename: f = f.f_back
            PROF[f.f_lineno] = PROF.get(f.f_lineno, 0) + sum(len(q) - 2 for q in fs)
    def screw(s, p, n, r=.007, tint=WHITE): p, n = V(p), V(n).normalized(); s.lathe(p, n, [(r, 0), (r * .85, r * .6)], 'steel', tint, 6, caps=(False, True))
    def ball(s, c, r, mat, tint=WHITE, sub=2, sq=(1, 1, 1)):
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=r)
        for v in b.verts: v.co = V(c) + V((v.co.x * sq[0], v.co.y * sq[1], v.co.z * sq[2]))
        s.bm(b, mat, tint)
    def crumple(s, c, r, seed, tint=PAPER, mat='cloth', sq=(1, .8, 1)):
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=3, radius=r); q = random.Random(seed); D = [(V((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1))).normalized(), q.uniform(.55, .95)) for _ in range(14)]
        for v in b.verts:
            n = v.co.normalized(); k = min(1., min(k / max(1e-3, n.dot(e)) for e, k in D if n.dot(e) > .05)); v.co = V(c) + V((n.x * sq[0], n.y * sq[1], n.z * sq[2])) * r * k
        s.bm(b, mat, tint)
    # ---------------------------------------------------------------- the room itself
    def lining(s, a, b, h, rows, holes=(), rail=ORANGE, mat='paint', back=BLACK, step=1.2, foot=True, screws=True):
        """panels on a dark wall. rows: (from, to, tint); holes: (from, to, top) along the wall; rail: the stripe between the first two rows"""
        a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); rot = Matrix((d, V((0, 1, 0)), n)).transposed(); k = max(1, round(L / step)); w = L / k
        s.wall((a.x, a.z), (b.x, b.z), 0, h, 'rubber', back, [(q[0], q[1], 0, q[2]) for q in holes])
        cut = lambda p0, p1, y: functools.reduce(lambda S, q: [t for u in S for t in ((u[0], min(u[1], q[0] - .07)), (max(u[0], q[1] + .07), u[1])) if t[1] - t[0] > .04] if y < q[2] + .05 else S, holes, [(p0, p1)])
        for i in range(k):
            for y0, y1, t in rows:
                for s0, s1 in cut(i * w + .006, (i + 1) * w - .006, y0):
                    s.box(a + d * (s0 + s1) / 2 + V((0, (y0 + y1) / 2, 0)) + n * .012, (s1 - s0, y1 - y0 - .012, .024), mat, tuple(q * s.rn.uniform(.93, 1.05) for q in t), .006, rot=rot)
                    if screws and y1 - y0 > .5 and s1 - s0 > .4: [s.screw(a + d * x + V((0, y, 0)) + n * .024, n) for x in (s0 + .05, s1 - .05) for y in (y0 + .06, y1 - .06)]
        for s0, s1 in cut(0, L, 0):
            if rail: s.box(a + d * (s0 + s1) / 2 + V((0, (rows[0][1] + rows[1][0]) / 2, 0)) + n * .014, (s1 - s0, rows[1][0] - rows[0][1] - .02, .020), 'paint', rail, .004, rot=rot)
            if foot: s.box(a + d * (s0 + s1) / 2 + V((0, .05, 0)) + n * .010, (s1 - s0, .10, .020), 'steel', r=.003, rot=rot)
    def around(s, x0, x1, z1, h, rows, dw, dh, **k):
        """all four walls, the door in the first at x = 0"""
        s.lining((x0, 0), (x1, 0), h, rows, [(-x0 - dw / 2, -x0 + dw / 2, dh)], **k); s.lining((x1, 0), (x1, z1), h, rows, **k); s.lining((x1, z1), (x0, z1), h, rows, **k); s.lining((x0, z1), (x0, 0), h, rows, **k)
    def door(s, w, h, tint=IVORY, stripe=PURPLE):
        t0, t1 = -.30, .03; m, L = (t0 + t1) / 2, t1 - t0 + .04
        for q in (-1, 1): s.steel((q * (w / 2 + .03), h / 2, m), (.06, h, L), r=.006); s.box((q * (w / 2 + .075), h / 2, .034), (.03, h, .02), 'paint', stripe, .003)
        s.steel((0, h + .03, m), (w + .12, .06, L), r=.006); s.steel((0, -.012, m), (w, .03, L)); s.box((0, h + .12, .05), (.34, .10, .08), 'plastic', DARK, .008); s.box((0, h + .12, .092), (.28, .05, .008), 'red', r=.002)
        s.piece = 'Slide'; s.A['pieces']['Slide'] = [0, 0, -.17]; s.box((0, h / 2, -.17), (w + .05, h - .012, .05), 'paint', tint, .008)
        for q in (-1, 1): z = -.17 + q * .026; s.steel((0, .16, z), (w - .06, .24, .004), r=.001); s.steel((0, 1.42, z), (.34, .52, .006), r=.002); s.box((0, 1.42, z + q * .002), (.29, .47, .006), 'plastic', (.05, .07, .09), .002); s.steel((w * .38, 1.05, z + q * .011), (.05, .22, .022), r=.006); s.box((0, .98, z), (w + .05, .10, .0015), 'paint', stripe, 0)
        s.piece = ''; s.A['slides'] = [dict(piece='Slide', axis='x', c=0, t=-.17, w=w)]; s.A['moves'].append('Slide: x by its width when somebody comes near'); s.floor(-w / 2, w / 2, -.6, .4)
        s.box((w / 2 + .32, 1.12, .036), (.10, .16, .028), 'plastic', DARK, .008); s.box((w / 2 + .32, 1.15, .051), (.05, .035, .004), 'glow', r=0); s.box((w / 2 + .32, 1.085, .052), (.035, .035, .006), 'plastic', RED, .004)
    def beam(s, a, b, w=.2, h=.16, tint=DARK): a, b = V(a), V(b); d = b - a; s.box((a + b) / 2, (abs(d.x) + (w if abs(d.x) < .01 else 0), h, abs(d.z) + (w if abs(d.z) < .01 else 0)), 'paint', tint, .012)
    def post(s, x, z, h, w=.22, d=.22, tint=DARK, mark=PURPLE):
        s.box((x, h / 2, z), (w, h, d), 'paint', tint, .012); s.steel((x, .03, z), (w + .10, .06, d + .10), r=.004); [s.screw((x + a * (w / 2 + .025), .06, z + b * (d / 2 + .025)), (0, 1, 0), .013) for a in (-1, 1) for b in (-1, 1)]
        for y in (1.35, 1.62): s.box((x, y, z), (w + .004, .10, d + .004), 'paint', mark, .012)
        s.block(x - w / 2, x + w / 2, z - d / 2, z + d / 2)
    def beacon(s, x, y, z): s.lathe((x, y, z), (0, -1, 0), [(.07, -.05), (.07, 0), (.055, .004)], 'paint', DARK, 24); s.lathe((x, y - .004, z), (0, -1, 0), [(.048, 0), (.048, .05), (.036, .075), (0, .082)], 'red', WHITE, 20); s.A['beacons'].append([x, y - .1, z])
    def spots(s, L, y=.0025):
        for n, x, z, w, t in L: s.sign(n, (x, y, z), (0, 1, 0), (0, 0, -1), w, .0008, t)
    # ---------------------------------------------------------------- pipes and machines
    def ring(s, c, ax, R_, r, mat, tint=WHITE, n=26, k=9):
        ax = V(ax).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); G = []
        for i in range(n + 1): t = i * 2 * pi / n; e = u * math.cos(t) + w * math.sin(t); G.append([V(c) + e * (R_ + r * math.cos(a)) + ax * r * math.sin(a) for a in (j * 2 * pi / k for j in range(k))])
        s.loft(G, mat, tint, (False, False))
    def valve(s, c, ax, r=.10, tint=RED, stem=.10, body=.0):
        """a hand wheel standing off the pipe at c along ax"""
        c, ax = V(c), V(ax).normalized(); o = c + ax * (body + stem); s.lathe(c, ax, [(.030, 0), (.030, body + .01), (.018, body + .02), (.018, body + stem * .6), (.008, body + stem * .62), (.008, body + stem + .012)], 'steel', n=14); u = ax.orthogonal().normalized(); w = ax.cross(u); s.ring(o, ax, r, .010, 'paint', tint, 24, 8); s.lathe(o - ax * .012, ax, [(.018, 0), (.020, .003), (.020, .020), (.012, .024)], 'paint', tint, 14); [s.cyl(o, o + (u * math.cos(t) + w * math.sin(t)) * r, .007, 'paint', tint, n=8, e=.001) for t in (i * 2 * pi / 5 for i in range(5))]
    def gauge(s, c, n, r=.05, up=(0, 1, 0), at_=.3):
        c, n = V(c), V(n).normalized(); u = V(up); q = u.cross(n).normalized(); u = n.cross(q); s.lathe(c, n, [(r * .3, 0), (r * .3, .012), (r, .014), (r * 1.05, .020), (r * 1.05, .044), (r * .92, .046), (r * .9, .038)], 'steel', n=26, caps=(True, False)); s.lathe(c + n * .037, n, [(r * .92, 0), (0, .001)], 'ceramic', n=26, caps=(False, False))
        e = lambda t: u * math.cos(t) + q * math.sin(t)
        for i in range(9): t = (i / 8 - .5) * 4.4; d = e(t); s.box(c + n * .0385 + d * r * .76, (r * .045, r * .18, .001), 'rubber', BLACK if i < 7 else (9., .8, .4), 0, rot=Matrix((n.cross(d) * -1, d, n)).transposed())
        d = e((at_ - .5) * 4.4); s.box(c + n * .0405 + d * r * .26, (r * .05, r * .85, .0012), 'paint', RED, 0, rot=Matrix((d.cross(n), d, n)).transposed()); s.cyl(c + n * .038, c + n * .043, r * .09, 'rubber', BLACK, n=10, e=.001)
    def flange(s, c, ax, r, mat='steel', tint=WHITE, n=8, w=.022):
        c, ax = V(c), V(ax).normalized(); f = r * 1.35 + .018; s.lathe(c, ax, [(r, -w), (f, -w), (f, -.002), (f - .004, -.0015), (f - .004, .0015), (f, .002), (f, w), (r, w)], mat, tint, 26, caps=(False, False)); u = ax.orthogonal().normalized(); v = ax.cross(u)
        for i in range(n): t = (i + .5) * 2 * pi / n; p = c + (u * math.cos(t) + v * math.sin(t)) * (r + f) / 2 * 1.02; s.cyl(p - ax * (w + .009), p + ax * (w + .009), min(.010, (f - r) * .32), 'steel', n=6, e=.001)
    def run(s, pts, r, mat='paint', tint=GREY, every=2.4, bend=None, n=18, clamp=None):
        """a pipe with bolted joints along its straights"""
        P = [V(p) for p in pts]; s.pipe(P, r, mat, tint, n, bend or r * 3, 7)
        for a, b in zip(P, P[1:]):
            d = b - a; L = d.length; k = int(L / every)
            for i in range(k): s.flange(a + d * (i + .5) / k, d, r, mat, tint)
            if clamp and abs(d.y) < .01: [s.steel(a + d * (i + 1) / (k + 2) + V((0, .5 * clamp, 0)), (.03 if abs(d.x) > abs(d.z) else r * 2 + .03, clamp + r, .03 if abs(d.z) > abs(d.x) else r * 2 + .03)) for i in range(k + 1)]
    def cable(s, a, b, sag=.15, r=.008, tint=WHITE, k=10, mat='rubber'):
        a, b = V(a), V(b); s.pipe([a + (b - a) * t - V((0, sag * 4 * t * (1 - t), 0)) for t in (i / k for i in range(k + 1))], r, mat, tint, 7, .02, 1)
    def tray(s, a, b, w=.30, cables=6):
        a, b = V(a), V(b); d = (b - a).normalized(); q = d.cross(V((0, 1, 0))); L = (b - a).length; rot = Matrix((d, V((0, 1, 0)), q)).transposed()
        for e in (-1, 1): s.steel((a + b) / 2 + q * e * w / 2, (L, .05, .006), r=.001, rot=rot)
        for i in range(int(L / .35)): s.steel(a + d * (i + .5) * .35 - V((0, .018, 0)), (.02, .008, w), r=0, rot=rot)
        for i in range(cables): o = q * (-w / 2 + .035 + i * (w - .07) / max(1, cables - 1)); r = s.rn.choice((.008, .011, .015)); t = s.rn.choice((WHITE, WHITE, (6., 1.2, .4), (1., 3., 8.), (7., 6.5, 5.))); s.pipe([a + o + V((0, r - .012, 0)) + d * L * j / 6 + q * s.rn.uniform(-.006, .006) for j in range(7)], r, 'rubber', t, 7, .1, 1)
    def pump(s, x, z, yaw=0., k=1., tint=BLUE):
        """motor and volute on a bedplate, its shaft along local x"""
        s.push(x, 0, z, yaw); s.M = s.M @ Matrix.Scale(k, 4); s.box((0, .05, 0), (1.10, .10, .46), 'paint', DARK, .012); [s.screw((a * .50, .10, b * .18), (0, 1, 0), .016) for a in (-1, 1) for b in (-1, 1)]; s.cyl((-.46, .34, 0), (.10, .34, 0), .155, 'paint', tint, 32, .01)
        for i in range(26): t = i * 2 * pi / 26; s.box((-.18, .34 + math.sin(t) * .170, math.cos(t) * .170), (.46, .006, .034), 'paint', tint, 0, rot=Matrix.Rotation(-t, 3, 'X'))
        s.lathe((-.46, .34, 0), (-1, 0, 0), [(.165, -.02), (.172, 0), (.172, .10), (.150, .13), (.04, .135)], 'paint', tint, 30); [s.box((-.597, .34 + q * .022, 0), (.004, .010, .20), 'rubber', BLACK, 0) for q in range(-4, 5)]; s.box((-.18, .54, 0), (.17, .08, .13), 'paint', tint, .012); s.pipe([(-.18, .555, .06), (-.18, .555, .16), (-.18, .10, .26), (-.18, .02, .30)], .011, 'rubber', WHITE, 8, .06)
        for q in (-.38, .02): s.box((q, .16, 0), (.06, .14, .28), 'paint', tint, .008)
        s.cyl((.10, .34, 0), (.24, .34, 0), .035, 'steel', n=18); s.ring((.17, .34, 0), (1, 0, 0), .05, .012, 'steel'); s.box((.17, .43, 0), (.12, .012, .16), 'paint', YEL, .003); s.lathe((.24, .34, 0), (1, 0, 0), [(.09, 0), (.18, .02), (.205, .06), (.205, .11), (.18, .15), (.10, .165)], 'paint', tint, 34); s.box((.32, .18, 0), (.10, .18, .20), 'paint', tint, .01); s.cyl((.32, .34, .15), (.32, .72, .15), .06, 'paint', tint, 20); s.flange((.32, .72, .15), (0, 1, 0), .06, 'paint', tint); s.cyl((.40, .34, 0), (.54, .34, 0), .07, 'paint', tint, 22); s.flange((.54, .34, 0), (1, 0, 0), .07, 'paint', tint); s.gauge((.32, .62, .21), (0, 0, 1), .04, at_=.6); s.pop()
    def tank(s, x, z, r, h, tint=WHITE, y=.35, mat='paint', legs=4, level=0., belt=GREY):
        """upright vessel with domed ends; level: angle of its sight glass"""
        s.lathe((x, y, z), (0, 1, 0), [(r * .25, -.18), (r * .6, -.13), (r * .88, -.04), (r, .06), (r, h - .06), (r * .88, h + .06), (r * .6, h + .15), (r * .2, h + .19), (0, h + .19)], mat, tint, 44, caps=(True, False))
        for q in (.10, h * .36, h * .68, h - .10): s.lathe((x, y + q, z), (0, 1, 0), [(r, -.03), (r + .012, -.028), (r + .012, .028), (r, .03)], 'steel', belt, 44, caps=(False, False))
        for i in range(legs): t = (i + .5) * 2 * pi / legs; p = V((x + math.cos(t) * r * .82, 0, z + math.sin(t) * r * .82)); s.box(p + V((0, (y + .1) / 2, 0)), (.09, y + .1, .09), 'paint', DARK, .008); s.steel(p + V((0, .012, 0)), (.20, .024, .20)); [s.screw(p + V((a * .075, .024, b * .075)), (0, 1, 0), .010) for a in (-1, 1) for b in (-1, 1)]
        u = V((math.cos(level), 0, math.sin(level))); p = V((x, 0, z)) + u * (r + .05); s.cyl(p + V((0, y + .25, 0)), p + V((0, y + h - .25, 0)), .011, 'glow', n=10); [s.box(p + V((0, y + q, 0)) - u * .02, (.05, .04, .05), 'steel', r=.004) for q in (.22, h - .22)]
        w = V((-u.z, 0, u.x)); [s.box(p + w * .035 + V((0, y + .3 + i * (h - .6) / 10, 0)) - u * .03, (.012, .004, .012), 'plastic', BLACK, 0) for i in range(11)]
        s.flange((x, y + h + .24, z), (0, 1, 0), r * .16); s.cyl((x, y + h + .10, z), (x, y + h + .24, z), r * .16, 'steel'); s.A['posts'].append([round(x, 3), round(z, 3), round(r + .04, 3)])
    def ladder(s, x, z, y0, y1, n=(0, 0, 1), w=.40):
        n = V(n); q = V((n.z, 0, -n.x)); [s.cyl(V((x, y0, z)) + q * e * w / 2, V((x, y1, z)) + q * e * w / 2, .018, 'steel', n=12) for e in (-1, 1)]; k = int((y1 - y0) / .28); [s.cyl(V((x, y0 + (i + .7) * .28, z)) - q * w / 2, V((x, y0 + (i + .7) * .28, z)) + q * w / 2, .012, 'steel', n=8) for i in range(k)]; [s.steel(V((x, y, z)) + q * e * w / 2 - n * .06, (.03 + abs(n.x) * .09, .03, .03 + abs(n.z) * .09)) for e in (-1, 1) for y in (y0 + .3, y1 - .3)]
    def grate(s, x0, x1, z0, z1, y, bar=.045, tint=(.8, .8, .8)):
        w, d = x1 - x0, z1 - z0; A_ = w >= d; n = int((d if A_ else w) / bar); m = int((w if A_ else d) / .30)
        for i in range(n + 1): t = i / n; s.box(((x0 + x1) / 2, y - .015, z0 + .003 + (d - .006) * t) if A_ else (x0 + .003 + (w - .006) * t, y - .015, (z0 + z1) / 2), (w, .03, .005) if A_ else (.005, .03, d), 'steel', tint, 0)
        for i in range(m + 1): t = i / m; s.box((x0 + .004 + (w - .008) * t, y - .013, (z0 + z1) / 2) if A_ else ((x0 + x1) / 2, y - .013, z0 + .004 + (d - .008) * t), (.007, .022, d) if A_ else (w, .022, .007), 'steel', tint, 0)
    def rail(s, pts, y=0., h=1.05, tint=YEL, toe=True):
        P = [V((p[0], y, p[1])) for p in pts]
        for k in (h, h * .55): s.pipe([p + V((0, k, 0)) for p in P], .021 if k == h else .015, 'paint', tint, 12, .06)
        for a, b in zip(P, P[1:]):
            d = b - a; m = max(1, round(d.length / 1.3))
            for i in range(m + 1): p = a + d * i / m; s.cyl(p, p + V((0, h, 0)), .018, 'paint', tint, 12); s.steel(p + V((0, .006, 0)), (.09, .012, .09), r=.002)
            if toe: s.box((a + b) / 2 + V((0, .06, 0)), (abs(d.x) + .006, .10, abs(d.z) + .006), 'paint', tint, .001)
    # ---------------------------------------------------------------- furniture and belongings; all stand at (x, y, z), turned by yaw, their front to local +z
    def cabinet(s, x, y, z, w, h, d, yaw=0., tint=IVORY, cols=2, rows=1, drawers=False, foot=.08):
        s.push(x, y, z, yaw); s.box((0, foot + (h - foot) / 2, 0), (w, h - foot, d), 'paint', tuple(q * .72 for q in tint), .004); s.box((0, foot / 2, -.02), (w - .06, foot, d - .08), 'rubber', WHITE, 0); cw, ch = w / cols, (h - foot) / rows
        for i in range(cols):
            for j in range(rows):
                c = V((-w / 2 + cw * (i + .5), foot + ch * (j + .5), d / 2 + .009)); s.box(c, (cw - .008, ch - .008, .018), 'paint', tuple(q * s.rn.uniform(.95, 1.04) for q in tint), .004)
                if drawers: s.pipe([c + V((-.06, ch * .22, .009)), c + V((-.06, ch * .22, .034)), c + V((.06, ch * .22, .034)), c + V((.06, ch * .22, .009))], .005, 'steel', n=8, bend=.01); s.box(c + V((0, -ch * .12, .010)), (.09, .03, .002), 'cloth', PAPER, 0)
                else: e = 1 if i % 2 == 0 else -1; q = c + V((e * (cw / 2 - .05), 0, .009)); s.pipe([q - V((0, .07, 0)), q + V((0, -.07, .028)), q + V((0, .07, .028)), q + V((0, .07, 0))], .006, 'steel', n=8, bend=.012); [s.cyl(c + V((-e * (cw / 2 - .004), t - .03, .010)), c + V((-e * (cw / 2 - .004), t + .03, .010)), .006, 'steel', n=8) for t in (-ch * .36, ch * .36)]
        s.pop()
    def stool(s, x, z, h=.62, tint=LEATHER):
        s.lathe((x, h, z), (0, 1, 0), [(.15, -.05), (.17, -.045), (.178, -.02), (.170, 0), (.12, .008), (0, .010)], 'plastic', tint, 28, caps=(True, False)); s.cyl((x, .07, z), (x, h - .05, z), .022, 'steel', n=14); s.ring((x, .24, z), (0, 1, 0), .15, .009, 'steel')
        for i in range(5): t = i * 2 * pi / 5 + .3; e = V((math.cos(t), 0, math.sin(t))); s.pipe([V((x, .10, z)), V((x, .10, z)) + e * .10, V((x, .055, z)) + e * .24], .014, 'steel', n=8, bend=.04); s.ball(V((x, .028, z)) + e * .24, .028, 'rubber', WHITE, 2)
        [s.cyl(V((x, .24, z)), V((x, .24, z)) + V((math.cos(t), 0, math.sin(t))) * .15, .006, 'steel', n=6) for t in (0, 2.09, 4.19)]
    def mug(s, x, y, z, tint=WHITE, full=True, yaw=0.):
        s.push(x, y, z, yaw); s.lathe((0, 0, 0), (0, 1, 0), [(.034, 0), (.038, .004), (.040, .092), (.0375, .094), (.035, .088), (.034, .072 if full else .01), (0, .072 if full else .009)], 'ceramic', tint, 24, caps=(True, False)); s.pipe([(.038, .078, 0), (.068, .076, 0), (.066, .026, 0), (.037, .022, 0)], .0055, 'ceramic', tint, 8, .018)
        if full: s.lathe((0, .0725, 0), (0, 1, 0), [(.0345, 0), (0, .0003)], 'ceramic', (.10, .05, .025), 20, caps=(False, False))
        s.pop()
    def bottle(s, x, y, z, h=.26, r=.045, tint=WHITE, cap=DARK, label=True, yaw=0.):
        s.push(x, y, z, yaw); s.lathe((0, 0, 0), (0, 1, 0), [(r * .9, 0), (r, .004), (r, h * .62), (r * .84, h * .72), (r * .34, h * .82), (r * .34, h * .9)], 'plastic', tint, 20); s.cyl((0, h * .9, 0), (0, h, 0), r * .42, 'plastic', cap, 16)
        if label: s.lathe((0, h * .16, 0), (0, 1, 0), [(r + .0006, 0), (r + .0006, h * .34)], 'cloth', PAPER, 20, caps=(False, False)); s.lathe((0, h * .38, 0), (0, 1, 0), [(r + .0012, 0), (r + .0012, h * .05)], 'paint', PURPLE, 20, caps=(False, False))
        s.pop()
    def clip(s, x, y, z, yaw=0., n=6):
        """a clipboard lying down, its paper written on"""
        s.push(x, y, z, yaw); s.box((0, .003, 0), (.23, .006, .32), 'plastic', (.18, .10, .05), .002); s.box((.003, .0075, .008), (.205, .003, .285), 'cloth', PAPER, 0); s.steel((0, .013, -.145), (.10, .012, .03), r=.004); [s.box((-.02 + s.rn.uniform(-.012, .012), .0093, -.09 + i * .035), (.13 + s.rn.uniform(-.03, .03), .0004, .004), 'rubber', WHITE, 0) for i in range(n)]; s.cyl((.07, .013, -.05), (.10, .013, .08), .004, 'plastic', BLUE, 8); s.pop()
    def glove(s, x, y, z, yaw=0., tint=(.55, .38, .10)):
        s.push(x, y, z, yaw); s.loft([[(px + math.cos(t) * a, .004 + max(0, math.sin(t)) * b + min(0, math.sin(t)) * .004, pz) for t in (-i * pi / 9 for i in range(18))] for pz, a, b, px in ((-.13, .052, .034, 0), (-.05, .046, .022, 0), (0, .044, .026, 0), (.04, .048, .028, 0), (.075, .044, .018, 0))], 'rubber', tuple(q * 18 for q in tint))
        for i in range(4): px = -.033 + i * .022; s.pipe([(px, .014, .06), (px * 1.15, .016, .10), (px * 1.3, .010, .135 + (.012 if i in (1, 2) else 0))], .0105, 'rubber', tuple(q * 18 for q in tint), 9, .03)
        s.pipe([(.036, .014, -.01), (.066, .014, .025), (.078, .010, .06)], .0115, 'rubber', tuple(q * 18 for q in tint), 9, .03); s.pop()
    def boots(s, x, y, z, yaw=0., tint=(1., 1., 1.), gap=.13):
        s.push(x, y, z, yaw)
        for e in (-1, 1):
            c = e * gap / 2; el = lambda yy, a, b, zz=0.: [(c + math.cos(t) * a, yy, zz + math.sin(t) * b) for t in (-i * pi / 11 for i in range(22))]
            s.loft([el(0, .050, .142, .055), el(.022, .052, .146, .055), el(.028, .048, .140, .055), el(.06, .046, .125, .045), el(.10, .044, .085, .010), el(.15, .046, .062, -.02), el(.30, .054, .066, -.022), el(.305, .050, .062, -.022), el(.27, .047, .058, -.022)], 'rubber', tint); s.lathe((c, .02, .055), (0, 1, 0), [(.0525, 0), (.0525, .006)], 'rubber', (8., 5., .5), 8, caps=(False, False)) if False else None
            s.pipe([(c - .02, .295, -.082), (c - .02, .335, -.088), (c + .02, .335, -.088), (c + .02, .295, -.082)], .004, 'cloth', DARK, 6, .015)
        s.pop()
    def folded(s, x, y, z, yaw, tint, w=.30, d=.20, n=4, h=.012):
        s.push(x, y, z, yaw)
        for i in range(n): o = s.rn.uniform(-.004, .004); s.box((o, h * (i + .5), -o), (w - i * .004, h * .97, d - i * .003), 'cloth', tint, h * .46, seg=3)
        s.pop()
    def crate(s, x, y, z, w=.6, h=.4, d=.4, yaw=0., tint=GREY, lid=True):
        s.push(x, y, z, yaw); s.box((0, h / 2, 0), (w, h, d), 'plastic', tint, .02); n = max(3, int(w / .14)); [s.box((-w / 2 + w * (i + .5) / n, h * .45, e * d / 2), (.022, h * .72, .022), 'plastic', tint, .005) for i in range(n) for e in (-1, 1)]; [s.box((e * w / 2, h * .62, 0), (.03, .05, d * .4), 'plastic', DARK, .01) for e in (-1, 1)]; [s.box((e * (w / 2 - .02), h / 2, q * (d / 2 - .02)), (.055, h + .01, .055), 'steel', r=.008) for e in (-1, 1) for q in (-1, 1)]
        if lid: s.box((0, h + .008, 0), (w + .01, .034, d + .01), 'plastic', tuple(q * .8 for q in tint), .01); [s.steel((q * w * .3, h - .02, d / 2 + .014), (.04, .07, .014)) for q in (-1, 1)]
        s.box((w * .16, h * .55, d / 2 + .012), (.13, .09, .002), 'cloth', PAPER, 0); s.pop()
    def drum(s, x, z, tint=BLUE, y=0., r=.29, h=.88, top=True):
        s.lathe((x, y, z), (0, 1, 0), [(r - .012, .012), (r, 0), (r + .008, .008), (r, .02), (r, h * .32), (r + .014, h * .335), (r, h * .35), (r, h * .65), (r + .014, h * .665), (r, h * .68), (r, h - .02), (r + .008, h - .008), (r, h), (r - .012, h - .014)], 'paint', tint, 36, caps=(True, top))
        if top: s.cyl((x + r * .55, y + h - .014, z), (x + r * .55, y + h + .008, z), .032, 'steel', n=8); s.cyl((x - r * .6, y + h - .014, z), (x - r * .6, y + h + .004, z), .016, 'steel', n=8)
    def gas(s, x, y, z, tint=WHITE, cap=GREEN, h=1.35, r=.11):
        s.lathe((x, y, z), (0, 1, 0), [(r * .96, 0), (r, .01), (r, h * .78)], 'paint', tint, 26, caps=(True, False)); s.lathe((x, y + h * .78, z), (0, 1, 0), [(r, 0), (r * .92, h * .05), (r * .65, h * .10), (r * .30, h * .13), (r * .28, h * .15)], 'paint', cap, 26, caps=(False, True)); s.cyl((x, y + h * .93, z), (x, y + h, z), .016, 'steel', n=12); s.ring((x, y + h + .004, z), (0, 1, 0), .028, .007, 'paint', cap, 14, 7); s.cyl((x, y + h * .96, z), (x, y + h * .96, z + .05), .011, 'steel', n=10)
    def extinguisher(s, x, z, n=(0, 0, 1), y=.40):
        n = V(n); c = V((x, y, z)) + n * .10; s.lathe(c, (0, 1, 0), [(.072, 0), (.076, .006), (.076, .42), (.06, .47), (.022, .50), (.022, .53)], 'paint', (.62, .05, .025), 28); s.steel(c + V((0, .555, 0)), (.04, .05, .05), r=.005); q = V((n.z, 0, -n.x)); s.pipe([c + V((0, .54, 0)) + q * .03, c + V((0, .52, 0)) + q * .10, c + V((0, .18, 0)) + q * .10], .009, 'rubber', WHITE, n=10, bend=.05); [s.steel(c + V((0, k, 0)) - n * .045, (.165 if abs(n.z) > .5 else .09, .02, .165 if abs(n.x) > .5 else .09), r=.004) for k in (.14, .38)]; s.box(c + n * .0765 + V((0, .25, 0)), (.07 if abs(n.z) > .5 else .003, .10, .07 if abs(n.x) > .5 else .003), 'cloth', PAPER, 0)
    def coverall(s, x, y, z, yaw=0., tint=(.45, .16, .05), dirt=.7, seed=0, l=1.45):
        """overalls on a hook at (x, y, z), hanging from their collar, wall behind (local -z)"""
        s.push(x, y, z, yaw); q = random.Random(seed); ph = q.uniform(0, 6); n = 30; dk = tuple(c * dirt for c in tint)
        def rings(L, ox=0.): return [[(ox + px + math.cos(t) * a * (1 + .05 * math.sin(t * 5 + ph + yy * 3)), yy, .085 + math.sin(t) * b * (1 + .22 * math.sin(t * 7 + ph + yy * 5))) for t in (i * 2 * pi / n for i in range(n))] for yy, a, b, px in L]
        s.pipe([(0, .03, 0), (0, .02, .06), (0, .06, .075)], .006, 'steel', n=8, bend=.015); s.loft(rings([(-.01, .05, .03, 0), (-.04, .09, .045, 0), (-.09, .19, .055, 0), (-.16, .225, .062, 0), (-.40, .20, .068, 0), (-.58, .185, .060, 0), (-.72, .20, .066, 0), (-.80, .195, .06, 0)]), 'cloth', tint)
        for e in (-1, 1): s.loft(rings([(-.76, .105, .056, 0), (-.95, .100, .052, .005 * e), (-1.15, .092, .048, .012 * e), (-1.32, .090, .046, .014 * e), (-l, .088, .048, .016 * e)], e * .096), 'cloth', dk if e > 0 else tint); s.loft([[(e * (.20 + .055 * k) + math.cos(t) * a, -.12 - k * .62, .09 + math.sin(t) * b * (1 + .2 * math.sin(3 * t + ph))) for t in (i * 2 * pi / 18 for i in range(18))] for k, a, b in ((0, .060, .050), (.2, .060, .048), (.5, .052, .042), (.8, .050, .038), (.95, .046, .036), (1., .050, .040))], 'cloth', tint); s.box((e * .10, -.30, .158), (.10, .11, .006), 'cloth', dk, .003); s.box((e * .096, -.93, .152), (.13, .17, .006), 'cloth', dk, .003)
        s.box((0, -.42, .158), (.014, .66, .006), 'steel', r=.001); s.box((0, -.60, .152), (.37, .035, .022), 'cloth', DARK, .006); s.box((-.10, -.215, .160), (.08, .022, .003), 'cloth', PAPER, 0); [s.box((e * .255, -.62, .092), (.112, .035, .10), 'cloth', (1.4, 1.4, 1.25), .01) for e in (-1, 1)]; s.pop()
    def tube(s, x, y0, y1, z, r, name, tint=(.86, .95, .96)):
        """a pipe of clear glass, a piece of its own"""
        old = s.piece; s.piece = name; s.A['pieces'].setdefault(name, [x, y0, z]); s.lathe((x, y0, z), (0, 1, 0), [(r, 0), (r, y1 - y0)], 'water', tint, 40, caps=(False, False)); s.piece = old
        if name not in s.A['glass']: s.A['glass'].append(name)
    def pane(s, c, d, name, tint=(.90, .96, .97)):
        old = s.piece; s.piece = name; s.A['pieces'].setdefault(name, [round(q, 3) for q in c]); s.box(c, d, 'water', tint, 0); s.piece = old
        if name not in s.A['glass']: s.A['glass'].append(name)
    def bake(s, slug, box, n=70, more=()):
        """box: x0, x1, z0, z1, highest eye"""
        g = np.random.default_rng(3); eyes = [(g.uniform(box[0], box[1]), h, g.uniform(box[2], box[3])) for h in (.4, 1.1, 1.66, 1.66, 2.3) for _ in range(n // 5)] + list(more); glassy(); PROF and print('BUILT lines', sorted(((v, k) for k, v in PROF.items()), reverse=True)[:14]); bake(s, slug, sys.argv[sys.argv.index('--') + 1] if os.path.isabs(sys.argv[sys.argv.index('--') + 1]) else os.path.abspath(sys.argv[sys.argv.index('--') + 1]), eyes)
def plant(R, x, y, z, k, seed, pots=((.62, .28, .16), (.84, .87, .83), (.25, .38, .42))):
    q = random.Random(seed); R.lathe((x, y, z), (0, 1, 0), [(.055 * k, 0), (.075 * k, .11 * k), (.082 * k, .112 * k), (.082 * k, .13 * k), (.072 * k, .13 * k), (.070 * k, .115 * k), (0, .115 * k)], 'ceramic', q.choice(pots), 26, caps=(True, False)); R.lathe((x, y + .116 * k, z), (0, 1, 0), [(.071 * k, 0), (0, .004)], 'rubber', (1.6, 1.1, .7), 20, caps=(False, False))
    for i in range(int(16 * k)):
        t = q.uniform(0, 6.28); L = q.uniform(.16, .34) * k; lean = q.uniform(.25, 1.0); u = V((math.cos(t), 0, math.sin(t))); w = V((-u.z, 0, u.x)); G = []; o = V((x, y + .11 * k, z))
        for j in range(7): f = j / 6; p = o + u * L * lean * f + V((0, L * (1.25 * f - .75 * lean * f * f), 0)); b = .024 * k * math.sin(pi * min(1, f * .92 + .08)) + .001; G += [p - w * b + V((0, b * .4, 0)), p, p + w * b + V((0, b * .4, 0))]
        c = (.08 + .08 * q.random(), .30 + .16 * q.random(), .06); F = [[j * 3 + a, j * 3 + a + 1, j * 3 + a + 4, j * 3 + a + 3] for j in range(6) for a in (0, 1)]; R.add(G, F, 'cloth', c); R.add([g - V((0, .001, 0)) for g in G], [f[::-1] for f in F], 'cloth', tuple(e * .8 for e in c))
