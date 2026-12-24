"""The computing hall of navigation: walls of ivory cabinets that count the stars, and a brass sphere to believe them by.   blender -b --factory-startup --python room_navcomp.py -- ../game/godot/models"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_command_parts import *
R = Room(61); A = R.A; X0, X1, D, H = -11.7, 11.7, 11.4, 3.6; CREAM, TAN, RUST, PETROL = (.70, .66, .54), (.42, .36, .26), (.50, .17, .045), (.04, .13, .14); G = random.Random(77)
shell(R, X0, X1, D, H, PETROL, CREAM, RUST, 'floortile', (.80, .74, .62), step=1.3); reds(R, X0, X1, D); beacon(R, 1.1, H - .1, .2); beacon(R, -8, H - .1, D - .9)
for x in (-7.2, 7.2): rib(R, x, D, H, (.16, .15, .12), .22, RUST)
# --- cabinets, 1.2 wide and 2.3 high; the kinds repeat but never the lights
def cab(x, z, yaw, kind, s_, w=1.2, h=2.3, d=.72):
    g = random.Random(s_)
    with Put(R, x, 0, z, yaw):
        R.box((0, h / 2 + .04, d / 2), (w - .008, h - .08, d - .02), 'paint', CREAM, .012); R.box((0, .04, d / 2 - .02), (w - .06, .08, d - .08), 'rubber', BLACK, .003); f = d - .008; R.box((0, h - .10, f), (w - .05, .12, .018), 'paint', RUST if kind != 'mem' else PETROL, .005); R.box((-w * .30, h - .10, f + .0105), (.26, .05, .004), 'steel', r=.001, seg=1); block(R, -w / 2, w / 2, 0, d)
        if kind == 'reel':
            R.box((0, 1.48, f), (w - .10, 1.20, .016), 'steel', (.36, .37, .37), .004); R.box((0, .45, f), (w - .10, .74, .018), 'paint', TAN, .006); R.box((0, .76, f + .014), (.30, .02, .02), 'steel', r=.004, seg=1)
            for q in (-1, 1):
                c = (q * .27, 1.74, f + .008); R.lathe(c, (0, 0, 1), [(.225, .030), (.23, .031), (.23, .036), (.05, .038)], 'plastic', (.55, .56, .55), 36, caps=(True, False)); R.lathe(c, (0, 0, 1), [(.15 + q * .04 * g.uniform(-1, 1), 0), (.15, .028)], 'plastic', (.07, .03, .02), 32); R.lathe(c, (0, 0, 1), [(.05, .02), (.05, .055), (.035, .06)], 'plastic', RUST, 20); [R.box((c[0] + math.cos(t) * .135, c[1] + math.sin(t) * .135, c[2] + .0385), (.12, .045, .002), 'rubber', BLACK, 0, Matrix.Rotation(t, 3, 'Z')) for t in (g.uniform(0, 2) + k * 2 * pi / 3 for k in range(3))]
            for q in (-1, 1): R.box((q * .27, 1.18, f + .010), (.15, .50, .014), 'rubber', BLACK, .003, seg=1); line(R, [(q * .27 - .05, 1.42, f + .019), (q * .27 - .05, 1.04, f + .019), (q * .27, .98, f + .019), (q * .27 + .05, 1.04, f + .019), (q * .27 + .05, 1.42, f + .019)], (0, 0, 1), .008, 'plastic', (.12, .05, .03))
            R.box((0, 1.20, f + .022), (.20, .22, .03), 'steel', (.6, .6, .58), .006); [R.box((-.12 + k * .06, .93, f + .012), (.04, .03, .012), 'glow' if g.random() < .3 else 'plastic', IVORY, .002, seg=1) for k in range(5)]
        elif kind == 'lights':
            R.box((0, 1.60, f), (w - .12, .92, .016), 'plastic', (.03, .035, .04), .004)
            for j in range(12):
                for i in range(20):
                    lit = g.random() < .34; R.quad(*[(-.49 + i * .0516 + a, 1.21 + j * .071 + b, f + .0095) for a, b in ((-.013, -.010), (.013, -.010), (.013, .010), (-.013, .010))], 'glow' if lit else 'plastic', WHITE if lit else (.20, .15, .06))
            R.box((0, 1.02, f + .05), (w - .10, .05, .16), 'paint', TAN, .008); [R.box((-.50 + k * .067, 1.052, f + .055 + (.012 if k % 3 else -.012)), (.022, .018, .045), 'plastic', (IVORY, RUST, IVORY, PETROL)[k % 4], .004, Matrix.Rotation(.3 if g.random() < .5 else -.3, 3, 'X'), 1) for k in range(16)]; R.box((0, .50, f), (w - .10, .80, .018), 'paint', TAN, .006); vent(R, (0, .48, f + .009), .86, .5, tint=TAN, k=11)
        elif kind == 'plug':
            R.box((0, 1.45, f), (w - .12, 1.16, .016), 'plastic', (.10, .075, .045), .004); vs, fs = [], []
            for j in range(20):
                for i in range(20): k = len(vs); cx, cy = -.49 + i * .0516, .94 + j * .0535; vs += [(cx + math.cos(t) * .009, cy + math.sin(t) * .009, f + .0088) for t in (q * pi / 3 for q in range(6))]; fs.append(list(range(k, k + 6)))
            R.add(vs, fs, 'steel', BRASS)
            for k in range(17): a, b = [(-.49 + g.randrange(20) * .0516, .94 + g.randrange(4, 20) * .0535) for _ in (0, 1)]; c = g.choice(((.6, .05, .03), (.75, .55, .06), (.05, .22, .45), (.06, .35, .2), (.7, .68, .6))); R.pipe([(a[0], a[1], f + .008), (a[0], a[1], f + .05), ((a[0] + b[0]) / 2, min(a[1], b[1]) - g.uniform(.05, .22), f + .07 + .02 * (k % 3)), (b[0], b[1], f + .05), (b[0], b[1], f + .008)], .0055, 'rubber', tuple(q * 9 for q in c), n=6, bend=.05, k=4)
            R.box((0, .46, f), (w - .10, .74, .018), 'paint', TAN, .006); [R.box((q * .28, .46, f + .012), (.48, .62, .008), 'paint', CREAM, .004) for q in (-1, 1)]; [R.cyl((q * .06, .60, f + .02), (q * .06, .60, f + .035), .014, 'steel', n=12) for q in (-1, 1)]
        elif kind == 'mem':
            for j in range(8):
                for i in range(3):
                    cx, cy = -.36 + i * .36, .26 + j * .236; R.box((cx, cy, f + .004), (.345, .222, .022), 'paint', TAN if (i + j) % 5 else CREAM, .005, seg=1); R.box((cx, cy + .03, f + .022), (.12, .022, .016), 'steel', r=.005, seg=1); R.box((cx - .10, cy - .05, f + .0165), (.09, .035, .002), 'cloth', IVORY, 0); g.random() < .5 and R.box((cx + .12, cy - .05, f + .017), (.018, .010, .003), 'glow' if g.random() < .85 else 'red', r=0)
        else:                                              # dials, a live screen and a shelf of keys
            scr(R, (0, 1.72, f + .035), (0, 0, 1), .92, .54, kind, seed=s_); R.box((0, 1.17, f), (w - .12, .40, .016), 'steel', (.36, .37, .37), .003)
            for k in range(4): x_ = -.39 + k * .26; R.lathe((x_, 1.23, f + .006), (0, 0, 1), [(.095, 0), (.10, .005), (.10, .022), (.088, .026), (.085, .018), (0, .018)], 'plastic', DARK, 28); R.lathe((x_, 1.23, f + .0245), (0, 0, 1), [(.084, 0), (0, .0005)], 'plastic', (.82, .78, .62), 28, caps=(False, False)); [R.box((x_ + math.sin(t) * .07, 1.23 + math.cos(t) * .07, f + .0258), (.002, .014, .001), 'plastic', BLACK, 0, Matrix.Rotation(-t, 3, 'Z')) for t in (-2 + q * .4 for q in range(11))]; t = g.uniform(-1.9, 1.9); line(R, [(x_, 1.23, f + .0265), (x_ + math.sin(t) * .068, 1.23 + math.cos(t) * .068, f + .0265)], (0, 0, 1), .004, 'plastic', (.6, .05, .02))
            R.box((0, .90, f + .13), (w - .04, .045, .32), 'paint', TAN, .010); keyboard(R, 0, .923, f + .16, 0, (.35, .31, .23), .42); R.box((0, .46, f), (w - .10, .74, .018), 'paint', TAN, .006); vent(R, (0, .42, f + .009), .8, .4, tint=TAN, k=9); block(R, -w / 2, w / 2, d, d + .28)
far = ['reel', 'lights', 'mem', 'plug', 'reel', 'lights', 'sys', 'tac', 'log', 'reel', 'mem', 'plug', 'lights', 'reel', 'mem', 'lights', 'plug', 'reel']
for i, k in enumerate(far): cab(-10.2 + i * 1.2, D, 180, k, 200 + i)
for i, k in enumerate(('mem', 'reel', 'plug', 'lights', 'reel', 'mem')): cab(X0, 2.0 + i * 1.2, 90, k, 230 + i); cab(X1, 2.0 + i * 1.2, -90, ('lights', 'mem', 'reel', 'log', 'plug', 'reel')[i], 250 + i)
for x0, x1, s_ in ((-10.8, -7.35, 1), (-7.05, 7.05, 2), (7.35, 10.8, 3)):       # above the cabinets: a frieze of long lit panels
    n = max(1, round((x1 - x0) / 2.35)); w = (x1 - x0) / n
    for i in range(n): x = x0 + (i + .5) * w; R.box((x, 2.82, D - .16), (w - .06, .72, .26), 'paint', (.16, .15, .12), .010); wave(R, (x, 2.82, D - .30), (0, 0, -1), w - .22, .50, 300 + s_ * 10 + i, rows=2)
# rolling ladder on a rail before the far wall
R.cyl((-7.0, 2.42, D - .82), (7.0, 2.42, D - .82), .018, 'steel', BRASS, n=14); [R.box((x, 2.40, D - .77), (.04, .07, .10), 'steel', BRASS, .006) for x in (-6.8, -4.6, -2.4, 0, 2.4, 4.6, 6.8)]
R.piece = 'Ladder'; A['pieces']['Ladder'] = [-4.1, 0, D - 1.1]; A['moves'].append('Ladder: 레일을 따라 x로 밀림 (-6.6..6.6)')
for q in (-1, 1): R.box((-4.1 + q * .22, 1.24, D - 1.07), (.035, 2.44, .07), 'paint', WOOD, .008, Matrix.Rotation(.20, 3, 'X')); R.lathe((-4.1 + q * .22 - .012, .05, D - 1.32), (1, 0, 0), [(.044, 0), (.05, .004), (.05, .02), (.044, .024)], 'rubber', WHITE, 18); R.pipe([(-4.1 + q * .22, 2.38, D - .84), (-4.1 + q * .22, 2.45, D - .82)], .012, 'steel', n=8)
[R.box((-4.1, .28 + i * .27, D - 1.265 + i * .0547), (.42, .025, .09), 'paint', WOOD, .006) for i in range(8)]; R.piece = ''
# --- in the middle: the brass sphere of the sky, turning in its cradle
C = V((0, 0, 5.2)); R.lathe(C, (0, 1, 0), [(1.25, 0), (1.27, .015), (1.27, .12), (1.20, .15), (.70, .16), (.66, .22), (.30, .28), (.22, .40), (.20, .62), (.28, .70), (.28, .76), (.10, .80)], 'paint', PETROL, 56); [R.lathe(C + V((0, y, 0)), (0, 1, 0), [(r, 0), (r + .012, .004), (r + .012, .016), (r, .02)], 'steel', BRASS, 56) for r, y in ((1.262, .05), (.66, .20), (.275, .72))]; S = C + V((0, 1.62, 0)); A['posts'].append([C.x, C.z, 1.3])
def hoop(r, w, t, M_, mat='steel', tint=BRASS, n=64): P = [[S + M_ @ V((math.cos(a) * (r + dr), dy, math.sin(a) * (r + dr))) for a in (i * 2 * pi / n for i in range(n))] for dr, dy in ((0, -w), (t, -w), (t, w), (0, w), (0, -w))]; R.loft(P, mat, tint, (False, False))
rx, rz = lambda a: Matrix.Rotation(a, 3, 'X'), lambda a: Matrix.Rotation(a, 3, 'Z')
[R.pipe([C + V((q * .16, .74, 0)), C + V((q * .55, .86, 0)), C + V((q * .93, 1.25, 0)), C + V((q * .98, 1.62, 0))], .030, 'steel', BRASS, n=12, bend=.22) for q in (-1, 1)]; hoop(.95, .035, .035, Matrix.Identity(3))
[R.box(S + V((math.cos(t) * .967, .0365, math.sin(t) * .967)), (.022 if i % 6 else .034, .002, .003), 'plastic', BLACK, 0, Matrix.Rotation(-t, 3, 'Y')) for i, t in enumerate(k * pi / 36 for k in range(72))]
R.piece = 'Sphere'; A['pieces']['Sphere'] = list(S); A['moves'].append('Sphere: 기울어진 축(0.40, 0.92, 0)으로 천천히 돎'); T = rz(-.41); hoop(.90, .016, .016, T @ rx(pi / 2)); hoop(.88, .016, .016, T @ Matrix.Rotation(pi / 2, 3, 'Y') @ rx(pi / 2)); hoop(.86, .020, .014, T); [hoop(math.sqrt(.86 ** 2 - y * y), .008, .008, Matrix.Identity(3)) if False else None for y in (.4,)]; hoop(.84, .035, .010, T @ rx(.41), tint=(.6, .62, .6)); R.cyl(S + T @ V((0, -.93, 0)), S + T @ V((0, .93, 0)), .010, 'steel', BRASS, n=10)
R.lathe(S - T @ V((0, .15, 0)), T @ V((0, 1, 0)), [(0, 0)] + [(.15 * math.sin(i * pi / 14), .15 - .15 * math.cos(i * pi / 14)) for i in range(1, 14)] + [(0, .30)], 'glow', n=28, caps=(False, False))
for i in range(60): t, p = G.uniform(0, 2 * pi), math.acos(G.uniform(-.95, .95)); v = V((math.sin(p) * math.cos(t), math.cos(p), math.sin(p) * math.sin(t))) * G.uniform(.45, .80); r = G.uniform(.008, .020); R.lathe(S + v - V((0, r, 0)), (0, 1, 0), [(0, 0), (r * .8, r * .4), (r, r), (r * .8, r * 1.6), (0, 2 * r)], 'glow' if i % 3 == 0 else 'steel', BRASS if i % 3 else WHITE, 8, caps=(False, False)); i % 3 == 1 and R.cyl(S + v, S + v.normalized() * .86, .0018, 'steel', BRASS, n=5, e=.0003)
for i, r in enumerate((.26, .37, .50)): hoop(r, .003, .004, T @ rx(.1 * i - .1)); a = i * 2.1; v = S + (T @ rx(.1 * i - .1)) @ V((math.cos(a) * r, 0, math.sin(a) * r)); q = .018 + .008 * i; R.lathe(v - V((0, q, 0)), (0, 1, 0), [(0, 0), (q * .75, q * .35), (q, q), (q * .75, q * 1.65), (0, 2 * q)], 'plastic', ((.5, .2, .06), (.08, .25, .35), (.55, .45, .25))[i], 14, caps=(False, False))
R.piece = ''
# three desks round it, and the one with the emergency jump
def desk(x, z, yaw, s_, warp=False):
    with Put(R, x, 0, z, yaw):
        for q in (-1, 1): R.box((q * .92, .37, 0), (.40, .72, .78), 'paint', CREAM, .012); [R.box((q * .92, .20 + j * .22, -.394), (.34, .20, .014), 'paint', TAN, .005, seg=1) for j in range(3)]; [R.box((q * .92, .24 + j * .22, -.405), (.10, .018, .016), 'steel', r=.004, seg=1) for j in range(3)]
        R.box((0, .745, 0), (2.34, .04, .86), 'paint', TAN, .010); R.box((0, .745, -.434), (2.34, .044, .010), 'rubber', WHITE, .004); R.box((0, .45, .36), (1.46, .56, .03), 'paint', PETROL, .004); block(R, -1.17, 1.17, -.43, .43); R.loft([[(-1.12, y, z_), (1.12, y, z_), (1.12, y, .40), (-1.12, y, .40)] for y, z_ in ((.765, .06), (.80, .055), (1.05, .20), (1.09, .24))], 'paint', CREAM); n = V((0, .5, -.86)); u = V((0, .86, .5)); T_ = rotto(n, u); p = lambda a, b, k=.004: V((a, .925, .127)) + V((-a * 2, 0, 0)) * 0 + u * b + n * k
        if not warp:
            [scr(R, p(a, 0, .012), n, .56, .20, k, u) for a, k in ((-.62, 'sys'), (.62, 'log'))]; [R.box(p(-.24 + i * .08, .05, .006), (.05, .03, .014), 'plastic', (IVORY, RUST, IVORY, PETROL, IVORY, IVORY, RUST)[i], .003, T_, 1) for i in range(7)]; [R.lathe(p(-.24 + i * .12, -.05, 0), n, [(.032, 0), (.032, .004), (.022, .006), (.020, .028), (.016, .030)], 'plastic', DARK, 18) for i in range(5)]
        else:
            R.box(p(0, 0, .002), (.62, .24, .010), 'paint', (.65, .42, .04), .003, T_); [R.box(p(-.29 + i * .083, .108, .0078), (.035, .018, .001), 'rubber', BLACK, 0, T_) for i in range(8)]; [R.box(p(-.29 + i * .083, -.108, .0078), (.035, .018, .001), 'rubber', BLACK, 0, T_) for i in range(8)]; R.box(p(0, 0, .010), (.10, .17, .010), 'rubber', BLACK, .003, T_); R.pipe([p(-.05, -.04, .012), p(-.05, .02, .12), p(.05, .02, .12), p(.05, -.04, .012)], .010, 'steel', n=10, bend=.02); R.cyl(p(-.055, .02, .12), p(.055, .02, .12), .018, 'plastic', (.6, .04, .02), n=16); [R.box(p(-.20 + k * .40, .03, .010), (.12, .08, .008), 'glow', r=0, rot=T_) for k in (0, 1)]; [scr(R, p(a, 0, .012), n, .52, .20, k, u) for a, k in ((-.70, 'tac'), (.70, 'pwr'))]
        keyboard(R, .0, .766, -.20, 180, (.35, .31, .23), .42); paper(R, -.52, .766, -.20, 188, 3); pen(R, -.36, .766, -.22, 70); mug(R, .60, .766, -.18, (RUST, (.6, .58, .5), PETROL)[s_ % 3]); s_ % 2 and folder(R, .85, .766, -.20, 170, RUST)
desk(-4.6, 5.2, 90, 0); desk(4.6, 5.2, -90, 1); desk(0, 1.95 + .1, 0, 2, True)
chair(R, -5.45, 5.1, 74, (.38, .13, .04)); chair(R, 5.5, 5.4, -110, (.38, .13, .04)); chair(R, .55, 1.25, -18, (.38, .13, .04), high=False)
# card punch and a printer that has poured its answer on the floor; bins of cards; a trolley of reels
with Put(R, -8.6, 0, 3.4, 90):
    R.box((0, .50, 0), (1.3, 1.0, .74), 'paint', CREAM, .020); R.box((0, 1.04, -.10), (1.26, .12, .50), 'paint', TAN, .02); R.box((0, 1.02, .30), (.86, .03, .05), 'rubber', BLACK, .004); [R.box((-.48 + i * .07, 1.108, .08), (.045, .016, .03), 'plastic', (IVORY, RUST, PETROL)[i % 3], .003, seg=1) for i in range(5)]; block(R, -.65, .65, -.37, .37); L = [(1.03, .31), (1.06, .36), (1.02, .42), (.7, .44), (.3, .47)]
    for i in range(9): L += [(.03 + i * .010, .92 if i % 2 == 0 else .46), (.035 + i * .010, .94 if i % 2 == 0 else .44)]
    R.loft([[(-.40, y, z), (.40, y, z), (.40, y + .0012, z + .0005), (-.40, y + .0012, z + .0005)] for y, z in L[:5] + [(.115, .50)]], 'cloth', (1.1, 1.1, 1.0), (False, False)); [R.box((G.uniform(-.012, .012), .006 + i * .010, .68), (.80, .008, .46), 'cloth', (1.1, 1.1, 1.0) if i % 2 else (.80, .95, .80), .002, Matrix.Rotation(G.uniform(-.03, .03), 3, 'Y'), 1) for i in range(11)]
with Put(R, 8.9, 0, 3.2, -90):
    for y in (.16, .60, 1.04): R.box((0, y, 0), (1.3, .02, .50), 'steel', (.5, .5, .48), .003); [R.box((0, y + .035, q * .25), (1.3, .06, .008), 'steel', r=.002, seg=1) for q in (-1, 1)]
    [R.cyl((a * .64, .10, b * .24), (a * .64, 1.16, b * .24), .014, 'steel', n=10) for a in (-1, 1) for b in (-1, 1)]; [R.lathe((a * .60, .05, b * .22 - .014), (0, 0, 1), [(.044, 0), (.05, .004), (.05, .024), (.044, .028)], 'rubber', WHITE, 16) for a in (-1, 1) for b in (-1, 1)]
    for y, m in ((.17, 14), (.61, 10)): [R.lathe((-.58 + i * .078, y + .17, 0), (1, 0, 0), [(.155, 0), (.16, .003), (.16, .024), (.155, .027)], 'plastic', ((.45, .16, .05), (.55, .54, .48), PETROL)[(i * 7 + m) % 3], 28) for i in range(m)]
    [R.box((-.42 + i * .24, 1.05 + .06, .0), (.20, .11, .40), 'cloth', (.62, .50, .30), .004) for i in range(4)]; block(R, -.68, .68, -.27, .27)
for x, z in ((-2.0, 9.6), (3.4, 9.3)): R.lathe((x, 0, z), (0, 1, 0), [(.15, 0), (.17, .01), (.20, .46), (.205, .47), (.195, .47), (.165, .02)], 'paint', PETROL, 28); [paper(R, x + G.uniform(-.06, .06), .30 + i * .035, z + G.uniform(-.06, .06), G.uniform(0, 180), 1, .16, .2) for i in range(5)]; A['posts'].append([x, z, .2])
# near wall: slide rule as long as a man, star charts, clocks, shelves
def chart(x, w, s_):
    g = random.Random(s_); R.box((x, 1.72, .034), (w, 1.1, .02), 'paint', WOOD2, .005); R.box((x, 1.72, .0455), (w - .08, 1.02, .003), 'plastic', (.03, .06, .10), 0); [line(R, [(x + math.cos(t) * r, 1.72 + math.sin(t) * r, .0475) for t in (k * pi / 20 for k in range(41))], (0, 0, 1), .0018, 'plastic', (.5, .45, .3)) for r in (.15, .3, .45)]; P = [(x + g.uniform(-.45, .45) * w, 1.72 + g.uniform(-.45, .45), .0478) for _ in range(46)]
    for a, b, c in P: r = g.uniform(.003, .010); R.quad((a - r, b, c), (a, b - r, c), (a + r, b, c), (a, b + r, c), 'plastic', (1, .95, .8))
    Q = sorted(P[:9]); line(R, Q[:5], (0, 0, 1), .002, 'plastic', (.6, .5, .3)); line(R, Q[5:], (0, 0, 1), .002, 'plastic', (.7, .2, .05))
chart(-3.0, 2.0, 1); chart(-5.4, 2.0, 2); chart(3.4, 1.8, 3)
R.box((6.0, 1.80, .06), (2.0, .26, .04), 'plastic', (.80, .74, .54), .004); R.box((6.2, 1.80, .084), (2.0, .09, .012), 'plastic', (.86, .80, .60), .002); [R.box((5.05 + 1.9 * math.log10(1 + i * .09), 1.86, .0815), (.003, .05 if i % 10 == 0 else .026, .001), 'plastic', BLACK, 0) for i in range(100)]; [R.box((5.25 + 1.9 * math.log10(1 + i * .09), 1.815, .0905), (.003, .03 if i % 10 == 0 else .018, .001), 'plastic', BLACK, 0) for i in range(100)]; R.box((5.9, 1.80, .098), (.12, .30, .008), 'steel', BRASS, .004)
with Put(R, -9.4, 0, 0, 0):
    [R.box((q * 1.3, 1.05, .19), (.035, 2.1, .34), 'paint', WOOD2, .005) for q in (-1, 0, 1)]; [R.box((0, y, .19), (2.6, .03, .34), 'paint', WOOD, .005) for y in (.10, .50, .90, 1.30, 1.70, 2.09)]; [books(R, x, y + .016, .31, 1.24, i * 9 + j, h=(.22, .33)) for i, x in enumerate((-1.28, .02)) for j, y in enumerate((.10, .50, .90, 1.30, 1.70))]; block(R, -1.32, 1.32, 0, .38)
handset(R, 1.05, 1.45, .024); ext(R, 1.5, .13, (0, 1)); vent(R, (-2, 2.8, .026), 1.0, .3); vent(R, (4, 2.8, .026), 1.0, .3)
R.M = at(9.4, 0, 0, 0); scr(R, (0, 1.65, .06), (0, 0, 1), 1.5, .85, 'tac'); R.M = Matrix.Identity(4)
with Put(R, 9.4, 0, .45, 0): R.box((0, .43, 0), (1.9, .05, .46), 'plastic', (.38, .13, .04), .02, seg=3); [R.box((q * .8, .2, 0), (.05, .40, .40), 'steel', (.4, .4, .4), .006) for q in (-1, 1)]; crease(R, -.8, -.1, -.2, .2, .475, (.12, .2, .2), .02, 3, 0, n=18, m=12); block(R, -.95, .95, -.24, .24)
for x in (-9.4, -4.8, 0, 4.8, 9.4):
    for z in (1.4, 3.4, 7.4, 9.4):
        if x == 0 and z in (3.4, 7.4): R.lamp((-.9, H - .006, z), (.9, H - .006, z), (0, -1, 0), .16)
        else: R.lamp((x - 1.1, H - .006, z), (x + 1.1, H - .006, z), (0, -1, 0), .16)
for x in (-10.9, 10.9): duct(R, (x, 3.3, .1), (x, 3.3, 11.3), .17, (.75, .7, .6))
A['views'] = [[(0, 1.66, .4), (0, 1.5, 6.0)], [(-6.6, 1.7, 1.6), (3.0, 1.3, 10.5)], [(2.4, 1.6, 8.6), (-5.2, 1.4, 11.3)], [(6.6, 1.65, 8.4), (11.6, 1.2, 4.2)], [(1.5, 1.65, 7.6), (-.2, 1.2, 2.0)], [(-5.6, 1.6, 6.8), (-11.0, .9, 2.4)]]
A['wish'] = ['항법 계산실', '비상 워프 계산', '손대지 말 것']; bake(R, 'navcomp', out(), eyes(X0, X1, D, H, 24))
