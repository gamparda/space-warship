"""The brig: six cells shut by bars of light, a steel toilet in each, the guard's desk, and what people left who had nothing to do.   blender -b --factory-startup --python room_brig.py -- ../game/godot/models"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_ord import *
R = Room(51); q = random.Random(11); X0, X1, Z1, H = -5.7, 5.7, 17.4, 3.2; A = R.A
LOW, WALL, TRIM, CELL, PAD = (.17, .19, .22), (.62, .64, .66), (.08, .25, .38), (.56, .60, .56), (.33, .37, .33)
FX, CZ0, CW = 2.0, 4.8, 4.05; ZS = [CZ0 + i * CW for i in range(4)]
shell_(R, X0, X1, Z1, H, 1.0, 2.1, LOW, WALL, TRIM, 'floortile', (1.25, 1.27, 1.3), y1=1.05, ctint=(.60, .62, .63), door=(.10, .16, .22)); redline(R, X0, X1, Z1, H, 1.0); tick(R, 'walls')
def toilet(x, z, s, up):
    """one piece of steel with a basin on top, back against the wall x, s: way into the cell"""
    R.M = at(x, 0, z, 90 if s > 0 else -90); D = lambda w, z0, z1, y, n=28: [(w * abs(math.cos(t)) ** .85 * (1 if math.cos(t) > 0 else -1), y, z0 + (z1 - z0) * (.45 + (.55 if math.sin(t) > 0 else .45) * math.sin(t))) for t in (-i * 2 * pi / n for i in range(n))]
    R.box((0, .50, .13), (.46, 1.0, .26), 'steel', r=.014, seg=2); R.box((0, .985, .20), (.50, .05, .42), 'steel', r=.014, seg=2)
    R.loft([D(*a) for a in ((.13, .24, .50, 0), (.13, .24, .52, .10), (.16, .24, .62, .30), (.19, .24, .70, .385), (.195, .24, .71, .40), (.19, .245, .705, .412), (.14, .30, .655, .412), (.13, .31, .645, .40), (.10, .34, .60, .30), (.05, .40, .52, .23))], 'steel', WHITE, (True, True)); R.loft([D(.098, .342, .598, .295), D(.097, .343, .597, .2965)], 'water', WHITE)
    R.lathe((0, .985, .22), (0, 1, 0), [(.15, .026), (.145, .030), (.13, .027), (.10, -.0), (.03, -.02)], 'steel', (.7, .7, .7), 24, caps=(False, True)) if False else R.lathe((0, 1.01, .23), (0, 1, 0), [(.155, 0), (.150, .006), (.140, .006), (.135, .001)], 'steel', n=26, caps=(False, False)); R.lathe((0, 1.0105, .23), (0, 1, 0), [(.137, 0), (.02, .0012)], 'steel', (.32, .33, .34), 26, caps=(False, False)); R.pipe([(0, 1.01, .07), (0, 1.11, .07), (0, 1.13, .12), (0, 1.09, .17)], .011, 'steel', n=8, bend=.03); [R.lathe((e * .12, 1.01, .07), (0, 1, 0), [(.018, 0), (.018, .014), (.014, .018)], 'steel', n=12) for e in (-1, 1)]
    R.lathe((.12, .80, .26), (0, 0, 1), [(.026, 0), (.026, .008), (.018, .012), (.018, .02)], 'steel', n=16); [screw(R, (e * .19, y, .26), (0, 0, 1), .008) for e in (-1, 1) for y in (.55, .92)]; R.box((-.08, .66, .262), (.16, .13, .004), 'plastic', BLACK, .001, seg=1); R.lathe((-.08 - .05, .66, .31), (1, 0, 0), [(.016, 0), (.05, .001), (.05, .10), (.016, .101)], 'cloth', (1.2, 1.2, 1.15), 20); R.M = Matrix.Identity(4)
def bunk(x, z0, z1, s, k):
    """steel bunk on the back wall: mattress, blanket, pillow; made or slept in by k"""
    w = .80; zc = (z0 + z1) / 2; L = z1 - z0; c = x + s * w / 2; R.box((c, .40, zc), (w, .06, L), 'paint', PAD, .010, seg=2); R.box((x + s * (w - .015), .425, zc), (.03, .11, L), 'steel', r=.006, seg=1)
    for z in (z0 + .25, zc, z1 - .25): R.box((c - s * .02, .20, z), (w * .8, .34, .05), 'paint', PAD, .006, seg=1); [screw(R, (x + s * w * .74, .3, z - .026), (0, 0, -1), .012)]
    R.box((c, .485, zc), (w - .06, .11, L - .06), 'cloth', (.42, .48, .55), .04, seg=3)
    for i in range(1, 7): R.box((c, .541, z0 + i * L / 7), (w - .12, .003, .008), 'cloth', (.25, .29, .34), 0)
    R.box((c, .575, z0 + .28), (.56, .11, .34), 'cloth', (1.1, 1.1, 1.05), .05, RY(-7 if k % 2 else 4), seg=3)
    b = ((.38, .16, .06), (.16, .20, .26), (.20, .24, .15))[k % 3]; n, m = 22, 18; za, zb = (z0 + .62, z1 - .02) if k in (0, 3) else (z0 + .95, z1 - .15)
    if k == 4: R.box((c, .585, z1 - .32), (.55, .10, .36), 'cloth', b, .035, seg=3); R.box((c, .650, z1 - .32), (.50, .03, .30), 'cloth', (1.1, 1.1, 1.05), .012, seg=2); return
    pq = random.Random(k); ph = [pq.uniform(0, 6) for _ in range(4)]; amp = .008 if k in (0, 3) else .022; G = []
    for j in range(m + 1):
        v = j / m; row = []
        for i in range(n + 1): u = i / n; y = .552 + amp * (1.3 + math.sin(u * 9 + v * 5 + ph[0]) + .7 * math.sin(v * 17 - u * 6 + ph[1])); a = u * .95; X = min(a, w - .035) if a < w - .03 else w - .015 + .012 * math.sin(v * 21 + ph[2]) + .008; y -= max(0, a - w + .03) * 1.6; row.append((x + s * (X + .01), y + (.03 * (1 - min(1, v * 9))), za + (zb - za) * v + .03 * math.sin(u * 4 + ph[3]) * (1 - v)))
        G.append(row)
    f = [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(m) for i in range(n)]; P = [p for r in G for p in r]; e = (V(P[f[0][1]]) - V(P[f[0][0]])).cross(V(P[f[0][3]]) - V(P[f[0][0]])); R.add(P, f if e.y > 0 else [g[::-1] for g in f], 'cloth', b)
    R.loft([[(x + s * (.03 + (w - .04) * i / 10), .565 + amp * 2 + a, za + d) for i in range(11)] for a, d in ((0, -.02), (.028, 0), (.028, .16), (.0, .18))], 'cloth', tuple(c * 1.5 for c in b), (False, False), False) if False else None
# ---------------------------------------------------------------- cells
OP = 1.9                              # width of the opening that the light shuts
for k in range(6):
    s0 = -1 if k % 2 == 0 else 1; i = k // 2; z0, z1 = ZS[i], ZS[i + 1]; xf, xb = s0 * FX, s0 * (abs(X0) - .03); s = -s0; zc = (z0 + z1) / 2; o0, o1 = z1 - .30 - OP, z1 - .30
    # front: a frame of steel, the solid part with its hatch
    P = lambda a, b, za, zb, mat='paint', t=CELL, r=.010, d=.16, x=xf: R.box((x, (a + b) / 2, (za + zb) / 2), (d, b - a, zb - za), mat, t, r, seg=1)
    P(0, H, z0 + .06, o0 - .10); P(2.42, H, o0 - .10, z1 - .06); P(0, 2.42, o1 + .10, z1 - .06); P(0, .10, o0 - .1, o1 + .1, t=(.30, .32, .33), d=.20)
    for z in (o0 - .05, o1 + .05): P(0, 2.42, z - .05, z + .05, t=TRIM, r=.012, d=.26)
    P(2.30, 2.44, o0 - .1, o1 + .1, t=TRIM, r=.012, d=.26)
    P(0, H, z0 - .06, z0 + .06, t=CELL, d=.20) if True else None
    # the light: thin rods from sill to lintel, each in its two eyes
    nm = f'Beams{k + 1}'; off = k == 3
    for j in range(13):
        z = o0 + .08 + j * (OP - .16) / 12; R.lathe((xf, .10, z), (0, 1, 0), [(.032, 0), (.032, .012), (.022, .02), (.018, .014)], 'steel', n=12); R.lathe((xf, 2.30, z), (0, -1, 0), [(.032, 0), (.032, .012), (.022, .02), (.018, .014)], 'steel', n=12)
        if not off: R.piece = nm; A['pieces'][nm] = [xf, 1.2, (o0 + o1) / 2]; R.cyl((xf, .115, z), (xf, 2.285, z), .0065, 'glow', n=6); R.piece = ''
    if not off: A['moves'][nm] = 'the bars of light of this cell: hide it (and its block) to open'; A.setdefault('gates', []).append(dict(piece=nm, x=xf, z=[o0, o1]))
    if not off: R.block(xf - .08, xf + .08, o0, o1)
    R.block(xf - .10, xf + .10, z0 - .06, o0); R.block(xf - .10, xf + .10, o1, z1)
    fz = (z0 + .06 + o0 - .1) / 2; xo = xf + s * .08          # way out to the passage
    R.box((xo + s * .010, 1.10, fz), (.024, .20, .52), 'steel', r=.006, seg=1); R.box((xo + s * .026, 1.10, fz), (.012, .15, .44), 'paint', TRIM, .005, seg=1); R.cyl((xo + s * .03, 1.03, fz - .2), (xo + s * .03, 1.03, fz + .2), .008, 'steel', n=8); R.box((xo + s * .038, 1.13, fz + .13), (.018, .03, .07), 'steel', r=.005, seg=1); R.box((xo + s * .05, 1.00, fz), (.11, .015, .52), 'steel', r=.004, seg=1)
    R.sign(f'n{k + 1}', (xo, 1.98, fz), (s, 0, 0), w=.34); R.sign('busy' if not off else 'free', (xo, 1.72, fz), (s, 0, 0), w=.20); R.box((xo + s * .012, 1.42, fz + .22), (.03, .22, .13), 'plastic', DARK, .008, seg=1); [R.box((xo + s * .029, 1.38 - a * .03, fz + .19 + b * .03), (.006, .02, .02), 'plastic', (.55, .57, .56), .002, seg=1) for a in range(3) for b in range(3)]; R.box((xo + s * .029, 1.475, fz + .22), (.005, .025, .08), 'red' if not off else 'glow', r=0)
    [screw(R, (xo, y, z), (s, 0, 0), .012) for y in (.25, 1.5, 2.75) for z in (z0 + .14, o0 - .18)]; [R.box((xo + s * .002, .62 - a * .03, fz), (.006, .010, .40), 'rubber', BLACK, 0) for a in range(7)]
    # walls between, padded boards on them, floor of its own
    if i < 3: R.box(((xf + xb) / 2, H / 2, z0), (abs(xb - xf), H, .12), 'paint', CELL, .004, seg=1); R.block(min(xf, xb), max(xf, xb), z0 - .07, z0 + .07)
    for zz, n in ((z0 + .062, 1), (z1 - .062 if i < 2 else Z1 - .03, -1)):
        for a in range(3): xx = xf + s0 * (.16 + (a + .5) * (abs(xb - xf) - .2) / 3); [R.box((xx, y, zz + n * .008), ((abs(xb - xf) - .2) / 3 - .012, h, .018), 'paint', t, .006, seg=1) for y, h, t in ((.62, 1.0, PAD), (1.72, 1.16, CELL), (2.75, .86, CELL))]; [screw(R, (xx + e * .45, y, zz + n * .017), (0, 0, n), .010) for e in (-1, 1) for y in (.20, 1.05, 1.22, 2.22)]
    R.quad((min(xf, xb), .003, z0 + .06), (min(xf, xb), .003, z1 - .06), (max(xf, xb), .003, z1 - .06), (max(xf, xb), .003, z0 + .06), 'stone', (.80, .84, .82)); R.lathe((xf + s0 * 1.75, .004, zc + .3), (0, 1, 0), [(.075, 0), (.075, .003), (.06, .0035)], 'steel', n=20); [R.box((xf + s0 * 1.75, .0085, zc + .3 + a * .02), (.09, .002, .007), 'rubber', BLACK, 0) for a in (-2, -1, 0, 1, 2)]
    # what is in it
    bunk(xb, z0 + .12, z0 + 2.17, s, k); R.block(min(xb, xb + s * .82), max(xb, xb + s * .82), z0, z0 + 2.2); toilet(xb, z1 - .62, s, 0); R.block(min(xb, xb + s * .72), max(xb, xb + s * .72), z1 - .88, z1 - .36)
    R.box((xb + s * .012, 1.62, z1 - .62), (.018, .46, .36), 'steel', (1.2, 1.2, 1.2), .008, seg=1); [screw(R, (xb + s * .021, 1.62 + a * .20, z1 - .62 + b * .15), (s, 0, 0), .009) for a in (-1, 1) for b in (-1, 1)]         # polished steel for a mirror
    R.box((xf + s0 * .9, .72, z0 + .062 + .20), (.62, .035, .38), 'paint', PAD, .010); [R.box((xf + s0 * .9 + e * .24, .60, z0 + .062 + .14), (.03, .22, .26), 'paint', PAD, .004, seg=1) for e in (-1, 1)]; R.lathe((xf + s0 * .9, 0, z0 + .72), (0, 1, 0), [(.12, 0), (.12, .015), (.035, .02), (.035, .40), (.16, .41), (.165, .425), (.16, .44)], 'paint', PAD, 22); A['posts'].append([xf + s0 * .9, z0 + .72, .17]); R.block(min(xf + s0 * .58, xf + s0 * 1.22), max(xf + s0 * .58, xf + s0 * 1.22), z0, z0 + .46)
    # lamp behind steel, vent, an eye in the corner
    lx = xf + s0 * 1.8; R.box((lx, H - .035, zc + .1), (.42, .07, 1.36), 'paint', (.55, .57, .57), .012); R.lamp((lx, H - .078, zc - .5), (lx, H - .078, zc + .7), (0, -1, 0), .30); [R.cyl((lx - .19, H - .095, zc + .1 + a * .2), (lx + .19, H - .095, zc + .1 + a * .2), .006, 'steel', n=6) for a in range(-3, 4)]; R.box((xf + s0 * .8, H - .012, zc), (.36, .02, .36), 'steel', r=.004, seg=1); [R.box((xf + s0 * .8, H - .024, zc - .14 + a * .035), (.30, .006, .012), 'rubber', BLACK, 0) for a in range(9)]
    R.lathe((xb + s * .16, H - .001, z0 + .22), (0, -1, 0), [(.075, 0), (.075, .02), (.062, .025), (.055, .055), (.03, .08), (.004, .088)], 'plastic', BLACK, 20); R.cyl((xb + s * .12, H - .03, z0 + .28), (xb + s * .10, H - .03, z0 + .30), .006, 'red', n=8); R.lamp((xb + s * .02, .36, z0 + .2), (xb + s * .02, .36, z0 + 2.1), (s, 0, 0), .012, 'red', False) if False else None
tick(R, 'cells')
def tally(x, y, z, n, count, seed):
    """days scratched into a side wall; n: way out along z"""
    w = random.Random(seed)
    for i in range(count):
        g, r = divmod(i, 5); cx = x + (g % 6) * .14; cy = y - (g // 6) * .13; a = w.uniform(-6, 6)
        R.box((cx + (r * .02 if r < 4 else .03), cy + w.uniform(-.004, .004), z + n * .0015), (.0035, .075 if r < 4 else .105, .003), 'steel', (1.4, 1.4, 1.4), 0, RZ(a if r < 4 else 62))
tally(-4.6, 1.55, ZS[0] + .080, 1, 43, 1); tally(3.0, 1.60, ZS[1] + .080, 1, 17, 2); tally(-4.4, 1.35, ZS[2] + .080, 1, 88, 3)
# things on the tables: tray of food, a book, cards laid out, a paper bird
def tray_(x, y, z, yaw):
    R.M = at(x, y, z, yaw); R.box((0, .008, 0), (.40, .014, .28), 'plastic', (.40, .48, .46), .006, seg=2); [R.box((a, .018, b), (c, .008, d), 'plastic', t, .004, seg=1) for a, b, c, d, t in ((-.09, -.05, .17, .13, (.45, .22, .06)), (.10, -.05, .13, .13, (.60, .55, .38)), (-.09, .08, .17, .08, (.16, .28, .08)))]; R.lathe((.11, .015, .07), (0, 1, 0), [(.028, 0), (.034, .08), (.031, .08), (.026, .01), (.004, .01)], 'plastic', (.62, .64, .62), 18); R.box((.0, .020, .07), (.018, .004, .15), 'plastic', (.7, .7, .68), .002, RY(12), seg=1); R.M = Matrix.Identity(4)
def book(x, y, z, yaw, t): R.M = at(x, y, z, yaw); R.box((0, .014, 0), (.135, .024, .195), 'cloth', (1.15, 1.1, .95), .002, seg=1); [R.box((-.003, a, 0), (.145, .003, .205), 'plastic', t, .001, seg=1) for a in (.0015, .0275)]; R.box((-.074, .0145, 0), (.004, .028, .205), 'plastic', t, .001, seg=1); R.M = Matrix.Identity(4)
tx = FX + .9; tray_(-tx, .738, ZS[0] + .26, 4); book(tx + .1, .738, ZS[0] + .27, 14, (.40, .06, .04)); book(tx + .08, .768, ZS[0] + .26, -9, (.06, .16, .28)); [R.box((-tx - .22 + (i % 6) * .085, .7395 + i * .0003, ZS[1] + .17 + (i // 6) * .12), (.058, .0006, .088), 'plastic', (.85, .85, .82) if i % 4 else (.50, .06, .05), 0, RY(q.uniform(-7, 7))) for i in range(17)]
mug(R, (tx - .2, .738, ZS[1] + .2), (.60, .62, .60)); bx_ = (-tx, .745, ZS[2] + .24); R.add([V(bx_) + V(p) for p in ((0, 0, -.09), (.075, .05, .0), (0, .012, .10), (-.075, .05, .0), (0, .035, -.02), (0, .06, .13))], [[0, 1, 4], [4, 1, 2], [0, 4, 3], [4, 2, 3], [0, 2, 1], [0, 3, 2], [2, 5, 4], [2, 4, 5]], 'cloth', (1.2, 1.2, 1.15), smooth=False) ; tray_(tx, .738, ZS[2] + .26, -6)
R.box((-3.4, .012, ZS[1] + 2.5), (.10, .022, .26), 'plastic', (.55, .35, .10), .008, RY(20)); R.box((-3.25, .012, ZS[1] + 2.42), (.10, .022, .26), 'plastic', (.55, .35, .10), .008, RY(5)); R.lathe((3.1, .11, ZS[2] + 2.3), (0, 1, 0), [(.004, -.1), (.05, -.09), (.09, -.05), (.105, 0), (.09, .05), (.05, .09), (.004, .1)], 'rubber', (9, 3, 1), 20)
for i in range(3): R.sign(f'note{i + 1}', (X1 - .032, 1.35 + i * .09, ZS[0] + .5 + i * .22), (-1, 0, 0), turn=(-5, 3, -2)[i])
# the open cell is being cleaned: bucket, mop, its mattress on edge
BX_, BZ_ = 2.75, ZS[2] - .85; R.lathe((BX_, 0, BZ_), (0, 1, 0), [(.12, 0), (.13, .01), (.155, .28), (.162, .285), (.15, .285), (.125, .02), (.004, .02)], 'plastic', (.70, .48, .04), 26, caps=(True, False)); R.lathe((BX_, .19, BZ_), (0, 1, 0), [(.142, 0), (.004, .001)], 'water', n=22, caps=(False, False)); R.pipe([(BX_ - .155, .27, BZ_), (BX_ - .16, .34, BZ_ + .08), (BX_, .40, BZ_ + .14), (BX_ + .16, .34, BZ_ + .08), (BX_ + .155, .27, BZ_)], .005, 'steel', n=6, bend=.06); A['posts'].append([BX_, BZ_, .18])
R.cyl((BX_ + .28, .05, BZ_ + .1), (BX_ + .52, 1.42, BZ_ + .74), .012, 'paint', (.45, .28, .12), 10); [R.pipe([(BX_ + .28, .07, BZ_ + .1), (BX_ + .28 + math.cos(a) * .06, .05, BZ_ + .1 + math.sin(a) * .06), (BX_ + .28 + math.cos(a) * .15, .012, BZ_ + .1 + math.sin(a) * .15)], .010, 'cloth', (.85, .85, .80), n=5, bend=.03) for a in (i * 2 * pi / 14 for i in range(14))]; R.sign('slip', (0, 0, 0), (0, 1, 0)) if False else None
# ---------------------------------------------------------------- the guard's place
GX, GZ = -3.75, 2.2; R.M = at(GX, 0, GZ, 90); R.box((0, .985, 0), (2.3, .04, .75), 'stone', (.45, .55, .62), .010); R.box((0, .48, .28), (2.2, .95, .06), 'paint', TRIM, .010); [R.box((e * 1.08, .48, 0), (.05, .95, .66), 'paint', TRIM, .010) for e in (-1, 1)]; R.box((0, 1.10, .33), (2.3, .22, .05), 'paint', LOW, .010); R.box((0, 1.225, .31), (2.36, .03, .16), 'stone', (.45, .55, .62), .008); [R.box((-.72 + a * .72, .50, .316), (.66, .72, .014), 'paint', tuple(c * 1.3 for c in TRIM), .006, seg=1) for a in range(3)]
R.box((.75, .70, -.02), (.55, .50, .60), 'paint', LOW, .008); [(R.box((.75, .55 + a * .16, -.33), (.50, .145, .018), 'paint', tuple(c * 1.3 for c in LOW), .005, seg=1), R.box((.75, .58 + a * .16, -.345), (.16, .012, .02), 'steel', r=.004, seg=1)) for a in range(3)]
for a, kd in ((-.65, 'eye'), (.02, 'eye'), (.69, 'log')): R.box((a, 1.36, .20), (.64, .42, .05), 'plastic', DARK, .010, RX(6)); R.screen((a, 1.36, .170), V((0, .10, -1)), .58, .35, kd); R.cyl((a, 1.0, .22), (a, 1.2, .22), .02, 'steel', n=10); R.box((a, 1.01, .22), (.22, .012, .16), 'steel', r=.004, seg=1)
R.box((-.1, 1.013, -.14), (.42, .016, .14), 'plastic', DARK, .005, seg=1); [R.box((-.275 + (i % 11) * .035, 1.023, -.10 - (i // 11) * .037), (.030, .007, .031), 'plastic', (.55, .57, .58), .003, seg=1) for i in range(33)]; mug(R, (.42, 1.005, -.12), (.10, .25, .40)); clipboard(R, (-.70, 1.006, -.15), 8); book(.80, 1.006, -.18, 80, (.10, .14, .18)); [R.cyl((-.53, 1.012, -.05), (-.50, 1.012, -.20), .004, 'plastic', NAVY, 6)]
R.box((1.0, 1.05, -.12), (.14, .09, .18), 'plastic', DARK, .01); R.pipe([(1.0, 1.10, -.18), (1.0, 1.125, -.12), (1.0, 1.10, -.05)], .02, 'plastic', BLACK, n=8, bend=.03); R.M = Matrix.Identity(4); R.block(GX - .42, GX + .42, GZ - 1.18, GZ + 1.18)
R.M = at(GX - .95, 0, GZ + .1, 100); R.lathe((0, .03, 0), (0, 1, 0), [(.04, 0), (.04, .12), (.025, .125), (.025, .44)], 'steel', n=14); [(R.pipe([(0, .10, 0), (math.cos(a) * .28, .07, math.sin(a) * .28)], .018, 'plastic', DARK, n=8), R.lathe((math.cos(a) * .28 - .012, .03, math.sin(a) * .28), (1, 0, 0), [(.03, 0), (.03, .024)], 'rubber', n=12)) for a in (i * 2 * pi / 5 for i in range(5))]; R.box((0, .49, 0), (.48, .09, .48), 'cloth', (.12, .18, .24), .035, seg=3); R.box((0, .86, -.24), (.44, .50, .08), 'cloth', (.12, .18, .24), .032, RX(-8), seg=3); R.box((0, .62, -.26), (.06, .36, .02), 'steel', r=.004, seg=1); R.M = Matrix.Identity(4); A['posts'].append([GX - .95, GZ + .1, .3])
# keys, cuffs, batons behind the guard; pigeonholes for what was in their pockets, on the other side
R.box((X0 + .05, 1.75, 1.1), (.05, .50, .80), 'paint', LOW, .008); 
for i in range(6): z = .82 + i * .11; R.cyl((X0 + .07, 1.90, z), (X0 + .11, 1.91, z), .005, 'steel', n=6); (annulus(R, (X0 + .098, 1.875, z), (1, 0, 0), .024, .020, 0, .003, 'steel', n=16), R.box((X0 + .10, 1.82, z), (.004, .07, .012), 'steel', BRASS, .001, seg=1), R.box((X0 + .10, 1.79, z + .008), (.004, .018, .012), 'steel', BRASS, 0)) if i != 3 else None
for i in range(3): z = .86 + i * .24; R.cyl((X0 + .07, 1.68, z), (X0 + .13, 1.69, z), .006, 'steel', n=6); [annulus(R, (X0 + .10, 1.635 - e * .10, z + e * .02), (1, 0, 0), .040, .032, 0, .010, 'steel', n=20) for e in (0, 1)]; R.cyl((X0 + .105, 1.60, z), (X0 + .105, 1.575, z + .02), .005, 'steel', n=6)
for i in range(2): z = 1.75 + i * .14; R.lathe((X0 + .08, 1.30, z), (0, 1, 0), [(.016, 0), (.018, .01), (.018, .16), (.024, .165), (.024, .175), (.014, .18), (.014, .62), (.010, .63)], 'rubber', WHITE, 14); R.box((X0 + .05, 1.62, z), (.05, .02, .05), 'steel', r=.003, seg=1)
SX, SZ = X1 - .24, 2.3; R.box((SX, 1.05, SZ), (.42, 1.9, 2.5), 'paint', LOW, .010)
for i in range(5):
    for j in range(4):
        y, z = .36 + j * .45, SZ - .98 + i * .49; op = (i, j) == (2, 2); f = SX - .212
        if op: R.box((f + .02, y, z), (.05, .40, .44), 'paint', BLACK, 0); R.box((f - .20, y, z + .22), (.40, .41, .015), 'paint', TRIM, .005, seg=1); R.box((f - .04, y - .15, z), (.10, .10, .22), 'cloth', (.40, .20, .08), .02, seg=2); continue
        R.box((f, y, z), (.016, .42, .46), 'paint', tuple(c * q.uniform(1.0, 1.25) for c in TRIM), .006, seg=1); R.box((f - .012, y, z + .16), (.018, .06, .03), 'steel', r=.004, seg=1); R.sign('n%d' % ((i + j * 5) % 6 + 1), (f - .008, y + .12, z - .12), (-1, 0, 0), w=.07); R.box((f - .010, y + .02, z - .05), (.003, .05, .14), 'plastic', (.75, .75, .7), 0)
R.block(X1 - .46, X1, 1.0, 3.6); R.box((SX, 2.09, SZ - .6), (.34, .16, .5), 'cloth', (.42, .30, .16), .04, RY(5), seg=2); crate(R, (SX, 2.0, SZ + .5), (.32, .22, .5), 0, (.33, .28, .18))
# bench with rings for waiting
R.box((1.9, .45, .32), (1.7, .05, .42), 'steel', r=.010); [R.box((1.9 + e * .7, .21, .30), (.06, .42, .34), 'paint', LOW, .006, seg=1) for e in (-1, 1)]; [annulus(R, (1.4 + i * .5, .70, .045), (0, 0, 1), .045, .032, .01, .022, 'steel', n=18) for i in range(3)]; [R.box((1.4 + i * .5, .745, .04), (.05, .04, .04), 'steel', r=.005, seg=1) for i in range(3)]; R.block(1.0, 2.78, 0, .56)
extinguisher(R, (-1.1, .4, .026), (0, 0, 1)); R.sign('drip1', (-1.75, 1.75, .028), (0, 0, 1), w=.4); R.sign('alarm', (0, 2.62, .026), (0, 0, 1), w=.4); cabinet(R, (-2.9, 1.6, .026), (0, 0, 1), .7, .9, .2, (.35, .38, .41), 6); R.cyl((-2.9, 2.05, .12), (-2.9, H, .12), .02, 'steel', n=8)
# end of the passage: the board of rules, a camera, a dry riser
R.screen((0, 1.70, Z1 - .06), (0, 0, -1), 1.5, .85, 'sys'); R.box((0, 1.70, Z1 - .04), (1.60, .95, .03), 'plastic', DARK, .008, seg=1); R.lamp((-.8, 2.72, Z1 - .05), (.8, 2.72, Z1 - .05), (0, -.6, -1), .10); R.pipe([(1.45, .02, Z1 - .14), (1.45, H - .02, Z1 - .14)], .05, 'paint', RED, n=14); valve(R, (1.45, 1.15, Z1 - .14), (0, 0, -1), (0, 1, 0), .05, RED, .12)
R.box((-1.2, H - .10, 4.4), (.08, .20, .08), 'paint', DARK, .01) if False else None; R.box((0, H - .16, 4.6), (.10, .10, .22), 'plastic', DARK, .012, RX(-22)); R.cyl((0, H - .19, 4.71), (0, H - .20, 4.735), .032, 'plastic', BLACK, 16); R.cyl((0, H, 4.58), (0, H - .12, 4.58), .02, 'steel', n=10); R.cyl((.03, H - .15, 4.71), (.03, H - .155, 4.72), .006, 'red', n=8)
# passage: ceiling, a line on the floor nobody inside may cross, pipes in the open
for z in (6.8, 10.9, 14.9): R.box((0, H - .035, z), (.40, .07, 1.9), 'paint', (.55, .57, .57), .012); R.lamp((0, H - .078, z - .86), (0, H - .078, z + .86), (0, -1, 0), .28)
for x in (-3.6, 0, 3.4): R.box((x, H - .035, 2.3), (1.9, .07, .40), 'paint', (.55, .57, .57), .012); R.lamp((x - .86, H - .078, 2.3), (x + .86, H - .078, 2.3), (0, -1, 0), .28)
for e in (-1, 1): R.box((e * 1.35, .0025, 11.0), (.07, .003, 12.2), 'paint', YEL, 0); pline(R, (e * 1.45, H - .20, 4.9), (e * 1.45, H - .20, Z1 - .1), .045, (TRIM, (.55, .57, .57))[e > 0], clamp=(0, .19, 0), step=3.0); pline(R, (e * 1.25, H - .17, 4.9), (e * 1.25, H - .17, Z1 - .1), .028, GRN if e > 0 else (.55, .57, .57), clamp=(0, .16, 0), step=3.0)
beacon(R, 0, H - .01, 8.8); beacon(R, .9, H - .01, .4)
for e in (-1, 1): [R.lamp((e * (FX - .115), .05, ZS[i] + .15), (e * (FX - .115), .05, ZS[i + 1] - .15), (-e, 0, 0), .014, 'red', False) for i in range(3)]
[R.sign(n, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .0045, t) for n, x, z, w, t in (('spot2', 0, 5.6, 1.1, 20), ('spot1', .3, 12.6, 1.1, 80), ('spot2', -3.4, ZS[1] + 3.2, .8, 150), ('spot1', 3.5, ZS[1] + 2.9, 1.0, 40))]
R.floor(-FX, FX, 0, Z1) if False else None; tick(R, 'guard and passage')
A['wish'] = ['구금실', '빛줄기에 손대지 말 것', '1 ~ 6번 칸', '소지품 보관함', '면회 10분', '수칙: 벽을 보고 선다', '배식구']
A['views'] = [[(0, 1.66, .5), (0, 1.3, 14)], [(.6, 1.6, 7.0), (-4.8, 1.0, 6.9)], [(-3.0, 1.55, 11.9), (3.5, 1.1, 10.6)], [(3.4, 1.7, 4.2), (-5.6, 1.0, 1.4)], [(-3.2, 1.6, 8.2), (-5.6, .6, 7.6)], [(-1.6, 1.7, 3.9), (5.6, 1.0, 1.6)]]
go(R, 'brig', X0, X1, Z1, H, [(-3.6, 1.2, 7.4), (3.6, 1.2, 7.4), (-3.6, 1.2, 11.5), (3.4, 1.2, 11.5), (-3.6, 1.2, 15.5), (3.6, 1.2, 15.5)])
