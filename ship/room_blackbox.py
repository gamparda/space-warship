"""Black box room, deck 1: bare armour, nothing on the walls, and one red box in the middle under its own light. Made to be found when the rest is gone.   See room_run.sh"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_drive_parts import *
R = Room(51); X0, X1, Z1, H = -8.5, 8.5, 11.2, 4.2; ST, ST2, SOOT, RUST = (1.05, 1.03, 1.0), (.86, .86, .87), (.06, .06, .065), (.26, .15, .10); UP = (0, 1, 0); C = V((0, 0, 5.9)); BR = (.66, .022, .010)
# ---- walls of thick cast slabs, each held by four great bolts
def slabs(a, b, holes=()):
    a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); rot = Matrix((d, V(UP), n)).transposed(); k = round(L / 2.1); w = L / k; R.wall((a.x, a.z), (b.x, b.z), 0, H, 'rubber', BLACK, holes, 2.4)
    for i in range(k):
        for y0, y1 in ((0, 2.55), (2.55, H)):
            segs = [(i * w, (i + 1) * w)]
            for h in holes: segs = [q for s in segs for q in ((s[0], min(s[1], h[0] - .12)), (max(s[0], h[1] + .12), s[1])) if q[1] - q[0] > .06] if y0 < h[3] else segs
            for s0, s1 in segs:
                t = RN.uniform(.88, 1.08); o = a + d * (s0 + s1) / 2 + V((0, (y0 + y1) / 2, 0)); R.box(o + n * .07, (s1 - s0 - .016, y1 - y0 - .016, .14), 'stone', tuple(q * t for q in ST), .022, rot)
                if s1 - s0 > .9:
                    for qx in (-1, 1):
                        for qy in (-1, 1): p = o + d * qx * ((s1 - s0) / 2 - .20) + V((0, qy * ((y1 - y0) / 2 - .20), 0)) + n * .139; R.lathe(p, n, [(.062, 0), (.062, .006), (.055, .008)], 'steel', n=28); R.lathe(p + n * .007, n, [(.036, 0), (.036, .022), (.030, .027)], 'steel', n=6)
    for h in (0,): R.box(a + d * L / 2 + n * .150 + V((0, .05, 0)), (L if not holes else .01, .10, .02), 'steel', (.6, .6, .6), .004, rot) if not holes else None
    if not holes: R.lamp(a + d * .4 + n * .163 + V((0, .05, 0)), a + d * (L - .4) + n * .163 + V((0, .05, 0)), n, .016, 'red', False)
slabs((X0, 0), (X1, 0), [(-X0 - .7, -X0 + .7, 0, 2.2)]); slabs((X1, 0), (X1, Z1)); slabs((X1, Z1), (X0, Z1)); slabs((X0, Z1), (X0, 0))
# ---- floor: slabs falling in rings toward the middle; ceiling of ribs
R.deck(X0, X1, 0, Z1, -.012, 'rubber', tint=BLACK, cut=2.4)
for i in range(8):
    for j in range(5):
        x, z = X0 + (i + .5) * 17 / 8, (j + .5) * Z1 / 5; t = RN.uniform(.80, .98); R.box((x, -.05, z), (17 / 8 - .012, .10, Z1 / 5 - .012), 'stone', (t, t, t), .008); [R.cyl((x + a * .9, -.002, z + b * .95), (x + a * .9, .002, z + b * .95), .02, 'steel', n=12, e=.001) for a in (-1, 1) for b in (-1, 1)]
for r, w, t in ((2.35, .06, BR), (2.55, .018, (.5, .5, .5))): ring(R, C, UP, rr(r - w, r, .0015, .004, .001), 'paint', t, n=96)
R.deck(X0, X1, 0, Z1, H, 'stone', up=False, tint=(.7, .7, .7), cut=2.4)
for i in range(9): x = X0 + .5 + i * 2.; solid(R, [[(x + a, y, z) for a, y in ((-.22, H), (-.10, H - .42), (.10, H - .42), (.22, H))] for z in (.14, Z1 - .14)], 'stone', (.92, .91, .9)); R.box((x, H - .43, Z1 / 2), (.16, .02, Z1 - .3), 'steel', (.7, .7, .7), .003)
for z in (2.9, 8.9): R.box((0, H - .20, z), (16.7, .30, .20), 'stone', (.9, .9, .9), .012)
# ---- door: twice as thick as any other, wheel and four dogs
for q in (-1, 1): R.box((q * .78, 1.10, -.05), (.16, 2.2, .62), 'steel', (.62, .62, .63), .014); [R.lathe((q * .79, y, .26), (0, 0, 1), [(.026, 0), (.026, .02), (.02, .024)], 'steel', n=6) for y in (.25, .75, 1.3, 1.85)]
R.box((0, 2.28, -.05), (1.72, .16, .62), 'steel', (.62, .62, .63), .014); R.box((0, -.012, -.05), (1.4, .024, .62), 'steel', r=.004); R.box((0, .012, .30), (1.4, .024, .16), 'steel', (.7, .7, .7), .01)
R.piece = 'Slide'; R.A['pieces']['Slide'] = [0, 0, -.2]; R.box((0, 1.10, -.2), (1.44, 2.18, .14), 'paint', (.33, .33, .335), .02); R.A['slides'] = [dict(piece='Slide', axis='x', c=0, t=-.2, w=1.4)]
for s in (-1, 1): z = -.2 + s * .072; ring(R, (0, 1.25, z + s * .06), (0, 0, s), tube(.17, .016, 10), 'steel', n=40); R.lathe((0, 1.25, z), (0, 0, s), [(.06, 0), (.06, .02), (.03, .03), (.03, .07), (.04, .075), (.035, .09)], 'steel', n=24); [R.cyl((0, 1.25, z + s * .06), (.17 * math.cos(t), 1.25 + .17 * math.sin(t), z + s * .06), .011, 'steel', n=10) for t in (.5, 1.547, 2.594, 3.641, 4.688, 5.735)]; [R.box((q * .45, y, z + s * .012), (.34, .05, .024), 'steel', r=.006) for q in (-1, 1) for y in (.35, 1.95)]; R.box((0, .62, z + s * .004), (1.0, .32, .008), 'paint', BR, .003)
R.piece = ''; R.floor(X0, X1, 0, Z1); R.floor(-.7, .7, -.5, .3)
# ---- plinth, dampers, cradle
P = lambda *a: C + V(a)
R.lathe(C, UP, [(1.28, 0), (1.30, .01), (1.30, .13), (1.27, .16), (1.06, .16), (1.05, .17), (1.05, .30), (1.02, .33), (0, .33)], 'stone', (1.15, 1.13, 1.1), 8, caps=(True, False)); ring(R, C + V((0, .16, 0)), UP, rr(1.09, 1.11, .001, .012, .002), 'red', n=8)
T = .66
for sx in (-1, 1):
    for sz in (-1, 1):
        a, b = P(sx * .74, .36, sz * .56), P(sx * .40, T + .02, sz * .27); d = (b - a).normalized(); L = (b - a).length; R.box(a + V((0, -.012, 0)), (.18, .03, .18), 'steel', r=.005); R.lathe(a, d, [(.02, 0), (.045, .03), (.045, L * .48), (.03, L * .5), (.019, L * .5), (.019, L)], 'steel', (.7, .7, .72), 20); pts = []
        u, w = rotm(d)[1:]
        for k in range(57): t = k / 56 * 7 * 2 * pi; pts.append(a + d * (.05 + (L - .10) * k / 56) + (u * math.cos(t) + w * math.sin(t)) * .066)
        R.pipe(pts, .010, 'paint', (.62, .42, .05), n=7, bend=.01, k=1); [R.lathe(o, d, [(.082, 0), (.082, .012), (.03, .014)], 'steel', n=22) for o in (a + d * .035, a + d * (L - .055))]; [R.cyl(a + V((x * .06, .002, z * .06)), a + V((x * .06, .016, z * .06)), .011, 'steel', n=6, e=.002) for x in (-1, 1) for z in (-1, 1)]
R.box(P(0, T, 0), (1.10, .05, .74), 'steel', (.62, .62, .64), .008); [R.box(P(0, T - .04, q * .27), (1.02, .06, .06), 'steel', r=.005) for q in (-1, 1)]
# ---- the box
BX, BY, BZ = .92, .54, .56; y0 = T + .055; yc = y0 + BY / 2; R.piece = 'Box'; R.A['pieces']['Box'] = [C.x, y0, C.z]; R.box(P(0, yc, 0), (BX, BY, BZ), 'paint', BR, .035, seg=4)
for x in (-.36, -.12, .12, .36): [R.box(P(x, yc, s * (BZ / 2 + .008)), (.035, BY - .10, .022), 'paint', BR, .006) for s in (-1, 1) if not (s < 0 and abs(x) < .2)]; R.box(P(x, y0 + BY + .008, 0), (.035, .022, BZ - .10), 'paint', BR, .006)
for sx in (-1, 1):
    for sy in (-1, 1):
        for sz in (-1, 1): R.box(P(sx * (BX / 2 - .035), yc + sy * (BY / 2 - .035), sz * (BZ / 2 - .035)), (.085, .085, .085), 'steel', (.66, .66, .68), .014); R.cyl(P(sx * (BX / 2 - .035), yc + sy * (BY / 2 - .035), sz * (BZ / 2 + .004)), P(sx * (BX / 2 - .035), yc + sy * (BY / 2 - .035), sz * (BZ / 2 + .016)), .013, 'steel', n=6, e=.002)
    R.pipe([P(sx * (BX / 2), yc + .06, -.12), P(sx * (BX / 2 + .06), yc + .06, -.12), P(sx * (BX / 2 + .06), yc + .06, .12), P(sx * (BX / 2), yc + .06, .12)], .013, 'steel', n=12, bend=.03); [R.lathe(P(sx * BX / 2, yc + .06, z), (sx, 0, 0), [(.028, -.004), (.028, .008), (.015, .012)], 'steel', n=16) for z in (-.12, .12)]
f = -BZ / 2
R.box(P(0, yc + .02, f - .006), (.36, .30, .022), 'steel', (.55, .55, .57), .006); R.box(P(0, yc + .02, f - .020), (.32, .26, .008), 'plastic', SOOT, .003); R.box(P(-.07, yc + .08, f - .026), (.13, .07, .006), 'glow', (.6, .6, .6), .002)
for i in range(6): R.box(P(-.115 + i * .020, yc + .015, f - .027), (.012, .018, .008), 'plastic', (.65, .64, .6), .002)
for i in range(3): R.lathe(P(.06 + i * .035, yc + .095, f - .023), (0, 0, -1), [(.009, 0), (.009, .004), (.006, .007)], 'red' if i == 0 else 'plastic', (.5, .5, .1), 12)
for i, y in enumerate((yc + .035, yc - .03)): R.lathe(P(.09, y, f - .023), (0, 0, -1), [(.026, 0), (.026, .010), (.020, .012), (.020, .004), (.006, .004), (.006, .014), (0, .014)], 'steel', BRASS, 20, caps=(True, False))
R.box(P(-.07, yc - .055, f - .026), (.13, .055, .010), 'steel', r=.003); R.box(P(-.07, yc - .055, f - .032), (.105, .012, .003), 'plastic', BLACK, 0); R.sign('id', tuple(P(0, y0 + .055, f)), (0, 0, -1), w=.20); [R.sign('stripes', tuple(P(q * .315, yc + .20, f)), (0, 0, -1), w=.22) for q in (-1, 1)]
R.lathe(P(.22, y0 + BY - .002, .0), UP, [(.05, 0), (.05, .02), (.034, .022), (.034, .09), (.026, .11), (0, .115)], 'red', WHITE, 20, caps=(True, False)); ring(R, P(.22, y0 + BY + .02, 0), UP, tube(.052, .005, 6), 'steel', n=20); [R.cyl(P(.22 + .046 * math.cos(t), y0 + BY + .015, .046 * math.sin(t)), P(.22 + .040 * math.cos(t), y0 + BY + .125, .040 * math.sin(t)), .003, 'steel', n=6) for t in (0, 1.57, 3.14, 4.71)]
R.cyl(P(-.40, y0 + BY + .045, -.15), P(-.40, y0 + BY + .045, .15), .036, 'steel', (.85, .85, .8), 20, .008) if False else R.cyl(P(-.24, y0 + BY + .05, -.17), P(-.24, y0 + BY + .05, .17), .034, 'steel', (.9, .9, .85), 24, .008); [R.box(P(-.24, y0 + BY + .03, z), (.10, .05, .024), 'steel', r=.004) for z in (-.10, .10)]
R.piece = ''
for z in (-1, 1): R.box(P(.0, y0 + .006, z * (BZ / 2 + .05)), (.9, .05, .03), 'steel', r=.004); [R.box(P(x, y0 + .05, z * (BZ / 2 + .032)), (.06, .12, .02), 'steel', r=.004) for x in (-.24, .24)]
for sx in (-1, 1): R.box(P(sx * .24, y0 + BY / 2, BZ / 2 + .022), (.045, BY + .04, .004), 'cloth', (.95, .55, .06), .001); 
# cables: from the back of the box down into a slot and away to the wall
for i in range(5):
    x = -.16 + i * .08; R.lathe(P(x, yc - .02, BZ / 2 + .008), (0, 0, 1), [(.026, 0), (.026, .02), (.019, .022), (.019, .06), (.013, .07)], 'steel', BRASS, 16); R.pipe([P(x, yc - .02, BZ / 2 + .06), P(x, yc - .03, BZ / 2 + .20 + i * .012), P(x * 1.1, .40, .62 + i * .01), P(x * 1.2, .345, .9), P(x * 1.2, .345, 1.02), P(x * 1.2, .05, 1.36), P(x * 1.2, .022, 1.6), P(x * 1.2, .022, 5.12)], .012, 'rubber', ((2.5, 2.5, 2.5), (9, .6, .3), (2.5, 2.5, 2.5), (8, 5, .5), (2.5, 2.5, 2.5))[i], n=9, bend=.09)
for z in (1.9, 2.8, 3.7, 4.6): R.box(P(0, .030, z), (.56, .016, .06), 'steel', r=.004); [R.cyl(P(q * .25, .034, z), P(q * .25, .044, z), .011, 'steel', n=6, e=.002) for q in (-1, 1)]
R.box((0, .16, Z1 - .20), (.60, .32, .10), 'steel', (.6, .6, .62), .01); R.A['posts'].append([C.x, C.z, 1.32]); [R.A['views'] for _ in ()]
# ---- someone comes here: a chair facing the box, a cup, a blanket's worth of nothing else
c0 = (-1.15, 0, 2.7); M0 = R.M; R.M = Matrix.Translation(c0) @ Matrix.Rotation(math.radians(-18), 4, 'Y')
for s in (-1, 1): R.pipe([(s * .21, .012, .24), (s * .20, .45, .02) , (s * .19, .88, -.20)], .012, 'steel', n=12, bend=.02); R.pipe([(s * .19, .012, -.24), (s * .18, .44, .18)], .012, 'steel', n=12, bend=.02); [R.lathe((s * .21, 0, .24), UP, [(.017, 0), (.017, .03)], 'rubber', n=12), R.lathe((s * .19, 0, -.24), UP, [(.017, 0), (.017, .03)], 'rubber', n=12)]
R.cyl((-.21, .16, .185), (.21, .16, .185), .008, 'steel', n=10); R.cyl((-.19, .16, -.155), (.19, .16, -.155), .008, 'steel', n=10); R.box((0, .455, .02), (.42, .022, .38), 'paint', (.16, .17, .17), .010); V_ = [[(x, .74 + y, -.150 - y * .42 - .03 * math.cos(x * 7)) for x in [k * .024 for k in range(-8, 9)]] for y in (-.09, .09)]
solid(R, [[V(V_[0][k]), V(V_[1][k]), V(V_[1][k]) + V((0, 0, -.012)), V(V_[0][k]) + V((0, 0, -.012))] for k in range(17)], 'paint', (.16, .17, .17)); R.box((.02, .478, .02), (.36, .024, .33), 'cloth', (.42, .20, .14), .011, seg=3); R.M = M0; R.A['posts'].append([-1.15, 2.7, .3])
mug(R, (-1.62, 0, 2.85), (.80, .78, .70), 2.4); clipboard(R, (-.72, 0, 2.55), 35, 6)
v = V((.98, .165, C.z - .72)); R.lathe(v, UP, [(.022, 0), (.028, .006), (.030, .05), (.017, .085), (.015, .11), (.018, .118), (.015, .118), (.012, .11), (0, .10)], 'mirror', (.5, .62, .6), 22, caps=(True, False))
R.pipe([v + V((0, .02, 0)), v + V((.01, .16, .01)), v + V((.035, .23, .02))], .0025, 'plastic', (.12, .28, .06), n=6, bend=.05, k=5); fl = v + V((.037, .235, .021))
for i in range(9): t = i * 2 * pi / 9; d = V((math.cos(t), .35, math.sin(t))).normalized(); s = V((-math.sin(t), 0, math.cos(t))); solid(R, [[fl + d * r + s * w * a + V((0, h, 0)) for a, h in ((-1, 0), (1, 0), (0, .002))] for r, w in ((.004, .003), (.016, .008), (.028, .007), (.036, .002))], 'cloth', (1.2, 1.15, 1.05))
R.lathe(fl, UP, [(.008, 0), (.008, .006), (0, .010)], 'cloth', (1.1, .65, .08), 12, caps=(True, False))
# ---- light: one ring over the box, the walls get what is left
ring(R, (0, H - .75, C.z), UP, rr(.98, 1.24, .0, .10, .02), 'paint', SOOT, n=64); [R.cyl((1.11 * math.cos(t), H - .66, C.z + 1.11 * math.sin(t)), (1.11 * math.cos(t), H, C.z + 1.11 * math.sin(t)), .012, 'steel', n=10) for t in (.785, 2.356, 3.927, 5.498)]
for i in range(8): t0, t1 = i * pi / 4 + .06, (i + 1) * pi / 4 - .06; R.lamp((1.10 * math.cos(t0), H - .756, C.z + 1.10 * math.sin(t0)), (1.10 * math.cos(t1), H - .756, C.z + 1.10 * math.sin(t1)), (0, -1, 0), .15)
for q in (-1, 1):
    for z in (1.6, 5.6, 9.6): x = q * (abs(X1) - .16); R.box((x, 3.42, z), (.06, .10, 1.5), 'paint', SOOT, .01); R.lamp((x - q * .035, 3.42, z - .68), (x - q * .035, 3.42, z + .68), (-q, 0, 0), .07)
for x in (-5.0, 5.0): R.box((x, 3.42, Z1 - .16), (1.9, .10, .06), 'paint', SOOT, .01); R.lamp((x - .88, 3.42, Z1 - .195), (x + .88, 3.42, Z1 - .195), (0, 0, -1), .07)
R.lamp((-.6, 2.44, .275), (.6, 2.44, .275), (0, -.3, 1), .05); R.sign('alarm', (1.5, 1.7, .144), (0, 0, 1), w=.42); extinguisher(R, (1.45, .55, .14), (0, 0, 1)); beacon(R, (0, H - .02, 1.35)) if False else beacon(R, (-1.5, H - .42, 1.6)) if False else beacon(R, (0.5, H - .02, 1.35))
for n_, x, z, w, t in (('spot1', 2.9, 3.1, 1.6, 30), ('spot2', -4.5, 7.6, 1.6, 80), ('spot2', .7, 2.2, 1.0, 10), ('spot1', 5.9, 8.5, 1.8, 190)): R.sign(n_, (x, 0, z), UP, (0, 0, -1), w, .0025, t)
R.A['moves'] = [dict(piece='Slide', axis=[1, 0, 0], how='heavy door, slow'), dict(piece='Box', how='can be taken out with the record')]
R.A['wish'] = ['블랙박스실', '비행 기록 장치: 열지 말 것', '충격 3000 G', '함장과 부함장만', '벽에 새긴 이름들']
R.A['views'] = [[[0, 1.66, .7], [0, 1.0, 5.9]], [[-6.6, 1.7, 1.4], [.8, 1.0, 6.4]], [[-.75, 1.55, 4.15], [.06, .92, 5.8]], [[5.5, 1.7, 9.6], [-1.2, 1.0, 4.2]], [[-1.9, 1.5, 1.6], [-.9, .3, 3.0]], [[1.7, 1.5, 7.9], [0, .7, 5.9]]]
bake(R, 'blackbox', OUT, eyes_of(X0 + .6, X1 - .6, .5, 4.3) + eyes_of(X0 + .6, X1 - .6, 7.5, Z1 - .6, 14) + eyes_of(X0 + .6, -1.7, 4.3, 7.5, 8) + eyes_of(1.7, X1 - .6, 4.3, 7.5, 8, 7))
