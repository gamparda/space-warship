"""Hangar, deck 1: the widest and highest room of the ship. A shuttle with its ramp down, two work drones, the great door."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_more import *
R = Room(45); A = R.A; X0, X1, D, H = -17.5, 17.5, 17.4, 9.6; q = random.Random(12); LOW, HI, FR = (.09, .11, .14), (.44, .45, .45), (.10, .115, .13); DX0, DX1, DH = -12.4, 2.4, 6.6
shell(R, X0, X1, D, H, LOW, HI, FR, 'rubber', (2.0, 2.0, 2.0), (.40, .42, .44), YEL, 1.4, 2.2, ribs=4.4, w=2.2, extra=dict(far=[(X1 - DX1, X1 - DX0, 0, DH)]))
# ---------------------------------------------------------------- the great door: six leaves one above another, wheels in side rails
for i in range(6):
    y = (i + .5) * DH / 6; R.box(((DX0 + DX1) / 2, y, D + .16), (DX1 - DX0, DH / 6 - .02, .16), 'paint', (.50, .51, .51), .02); [R.box((DX0 + .9 + j * 1.625, y, D + .07), (1.42, DH / 6 - .22, .05), 'paint', (.42, .43, .44), .02) for j in range(9)]; [R.box((x, y, D + .05), (.22, .26, .16), 'steel', r=.012) for x in (DX0 + .12, DX1 - .12)]
for i in range(10): x = DX0 + .74 + i * 1.48; R.sign('stripes', (x, .24, D + .040), -Z, w=1.47)
for x, s in ((DX0, -1), (DX1, 1)): R.box((x + s * .20, DH / 2 + .1, D - .12), (.42, DH + .6, .34), 'paint', YEL, .02); R.box((x - s * .02, DH / 2, D + .02), (.06, DH, .30), 'steel', r=.006); [bolt(R, (x + s * .20 + e * .13, y, D - .29), -Z, .022, .016) for e in (-1, 1) for y in np.arange(.4, DH, .8)]; R.lamp((x + s * .20, 1.0, D - .30), (x + s * .20, DH - .4, D - .30), -Z, .05, 'red', on=False)
R.box(((DX0 + DX1) / 2, DH + .25, D - .16), (DX1 - DX0 + .9, .52, .42), 'paint', YEL, .02); R.cyl((DX0 - .2, DH + .72, D - .28), (DX1 + .2, DH + .72, D - .28), .16, 'steel', n=26); [R.lathe((x, DH + .72, D - .28), X, [(.17, 0), (.30, .01), (.30, .10), (.17, .11)], 'steel', (.6, .6, .6), 30) for x in np.arange(DX0 + .6, DX1, 2.6)]; R.lathe((DX1 + .3, DH + .72, D - .28), X, [(.30, 0), (.34, .04), (.34, .8), (.26, .9)], 'paint', (.05, .15, .38), 32)
for x in (DX0 + 2, -5, DX1 - 2): R.lathe((x, DH + .02, D - .30), (0, -1, 0), [(.09, 0), (.09, .04), (.07, .05)], 'paint', DARK, 20); R.lathe((x, DH - .03, D - .30), (0, -1, 0), [(.065, 0), (.06, .08), (0, .10)], 'red', n=18)
# ---------------------------------------------------------------- the shuttle: nose to the door, ramp towards the entrance
SX, SY, SZ = -5.0, 1.15, 4.0; BODY, BELLY, ACC = (.80, .80, .77), (.10, .11, .13), (.72, .28, .02)
def sec(z, w, h, y, n=36, e=3.2): return [V((w * abs(math.cos(t)) ** (2 / e) * math.copysign(1, math.cos(t)), y + h * abs(math.sin(t)) ** (2 / e) * math.copysign(1, math.sin(t)), z)) for t in (-i * 2 * pi / n for i in range(n))]
with put(R, at(SX, SY, SZ)):
    S = [(0, 1.45, 1.22, 1.25), (.10, 1.52, 1.30, 1.25), (1.6, 1.62, 1.38, 1.27), (4.2, 1.64, 1.40, 1.27), (6.4, 1.58, 1.32, 1.20), (7.8, 1.42, 1.12, 1.05), (9.0, 1.12, .82, .82), (9.9, .74, .50, .62), (10.4, .36, .24, .52), (10.5, .10, .08, .50)]
    G = [sec(*s) for s in S]; vs = [p for g in G for p in g]; n = 36
    for i in range(len(G) - 1):
        for j in range(n): a = [i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j]; R.add([vs[k] for k in a[::-1]], [[0, 1, 2, 3]], 'paint', BELLY if 5 <= j <= 13 else ACC if j in (4, 14) else BODY, jig=False)
    # frame of the hatch, the inside, seats, ramp
    R.loft([sec(z, w, h, 1.25)[::-1] for z, w, h in ((0, 1.45, 1.22), (-.04, 1.40, 1.17), (0, 1.32, 1.09), (.3, 1.32, 1.09))], 'steel', WHITE, (False, False)); I_ = [sec(z, 1.32, 1.09, 1.25) for z in (.02, 2.2, 4.4, 5.6)]; vi = [p for g in I_ for p in g]; [R.add([vi[k] for k in (i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n)[::-1]], [[0, 1, 2, 3]], 'plastic', (.62, .64, .64), jig=False) for i in range(3) for j in range(n)]; R.add(I_[-1], [list(range(n))[::-1]], 'paint', (.45, .47, .48), smooth=False)
    R.box((0, .22, 2.8), (2.0, .05, 5.5), 'rubber', (1.6, 1.6, 1.6), .004); R.box((0, 1.15, 5.57), (.8, 1.8, .04), 'paint', ACC, .02); R.box((.28, 1.15, 5.54), (.03, .2, .03), 'steel', r=.005)
    for s in (-1, 1):
        R.lamp((s * .5, 2.27, .5), (s * .5, 2.27, 5.2), (0, -1, 0), .07); R.box((s * 1.02, .52, 2.9), (.44, .06, 4.6), 'paint', (.3, .32, .34), .01)
        for k in range(6): z = .95 + k * .76; R.box((s * 1.0, .60, z), (.46, .10, .56), 'cloth', (.05, .10, .24), .035, seg=3); R.box((s * 1.20, 1.02, z), (.10, .78, .54), 'cloth', (.05, .10, .24), .035, seg=3); R.box((s * 1.17, 1.50, z), (.11, .18, .30), 'cloth', (.05, .10, .24), .035, seg=3); [R.pipe([(s * 1.14, 1.42, z + e * .13), (s * 1.12, 1.0, z + e * .11), (s * .98, .67, z + e * .05)], .010, 'cloth', ACC, n=6, bend=.05) for e in (-1, 1)]
    with put(R, at(0, .16, -.02, 180, 24.5)):
        R.box((0, -.05, 1.45), (2.0, .10, 2.9), 'paint', BELLY, .02); R.box((0, .006, 1.45), (1.8, .012, 2.8), 'steel', (.7, .7, .7), .002); [R.box((0, .018, .12 + i * .2), (1.6, .018, .03), 'rubber', r=.002) for i in range(14)]
        for s in (-1, 1): R.box((s * .95, .012, 1.45), (.07, .014, 2.8), 'paint', YEL, .002)
    for s in (-1, 1): R.cyl((s * 1.12, 1.7, .08), (s * .98, -.38, -1.35), .030, 'steel', n=12); R.cyl((s * 1.12, 1.7, .08), (s * 1.06, .7, -.6), .05, 'paint', FR, n=14)
    # windows of the cockpit, panel joints, wings, engines, fins, gear
    def skin(z, t): k = next(i for i in range(len(S) - 1) if S[i][0] <= z <= S[i + 1][0]); u = (z - S[k][0]) / (S[k + 1][0] - S[k][0]); w, h, y = (S[k][i] + (S[k + 1][i] - S[k][i]) * u for i in (1, 2, 3)); e = 3.2; return V((w * abs(math.cos(t)) ** (2 / e) * math.copysign(1, math.cos(t)), y + h * abs(math.sin(t)) ** (2 / e) * math.copysign(1, math.sin(t)), z))
    c0 = V((0, 1.0, 7.5))
    for t0, t1, z0, z1 in ((.62, 1.08, 7.55, 8.75), (1.14, 2.0, 7.65, 8.9), (2.06, 2.52, 7.55, 8.75), (.16, .54, 7.2, 8.3), (2.60, 2.98, 7.2, 8.3)):
        g = [[skin(z0 + (z1 - z0) * v / 6, t0 + (t1 - t0) * u / 6) for u in range(7)] for v in range(7)]; off = lambda p, d: p + (p - c0).normalized() * d; f = [[i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j] for i in range(6) for j in range(6)]; W = [off(p, .012) for r in g for p in r]
        if (W[1] - W[0]).cross(W[7] - W[0]).dot(W[0] - c0) < 0: f = [a[::-1] for a in f]
        R.add(W, f, 'mirror', (.05, .07, .09)); rim = g[0] + [r[-1] for r in g[1:]] + g[-1][-2::-1] + [r[0] for r in g[-2:0:-1]]; R.pipe([off(p, .012) for p in rim + [rim[0]]], .022, 'rubber', n=6, bend=.03, k=1)
    for z in (1.6, 3.2, 4.8, 6.4): g = [skin(z, t * 2 * pi / 48) for t in range(49)]; R.pipe([p + (p - V((0, 1.2, z))).normalized() * .001 for p in g], .007, 'rubber', n=4, bend=.004, k=1)
    for s in (-1, 1):
        w0 = [(s * 1.5, .95, .5), (s * 1.5, 1.12, .5), (s * 1.5, 1.12, 5.4), (s * 1.5, .95, 5.4)]; w1 = [(s * 4.2, 1.10, .2), (s * 4.2, 1.17, .2), (s * 4.2, 1.17, 2.1), (s * 4.2, 1.10, 2.1)]; R.loft([w0, w1], 'paint', BODY); R.box((s * 4.22, 1.14, 1.15), (.08, .14, 2.1), 'paint', ACC, .03); R.box((s * 2.8, 1.02, .22), (2.3, .06, .42), 'paint', (.55, .56, .55), .02); R.lathe((s * 4.25, 1.14, 2.15), Z, [(.05, 0), (.04, .05), (0, .07)], 'red' if s < 0 else 'glow', n=14)
        o = V((s * 2.35, 1.42, .1)); R.lathe(o, Z, [(.44, 0), (.52, .05), (.54, .7), (.54, 2.6), (.46, 3.1), (.40, 3.16), (.36, 3.0)], 'paint', BODY, 40, caps=(False, False)); R.lathe(o, -Z, [(.45, -.10), (.47, .10), (.42, .52), (.40, .52), (.40, .1), (.18, -.2), (0, -.22)], 'steel', (.42, .40, .40), 40, caps=(False, False)); R.lathe(o + Z * 3.0, Z, [(.36, 0), (.12, -.1), (.12, .1), (.05, .22), (0, .23)], 'steel', (.35, .36, .38), 32, caps=(False, False)); [R.box(o + Z * 2.98 + V((math.cos(t) * .23, math.sin(t) * .23, 0)), (.24, .012, .10), 'steel', r=0, rot=Matrix.Rotation(t, 3, 'Z')) for t in (i * pi / 7 for i in range(14))]; [R.lathe(o + Z * z, Z, [(.541, 0), (.546, .004), (.546, .05), (.541, .054)], 'paint', ACC, 40, caps=(False, False)) for z in (.8, 2.4)]
        R.loft([[(s * 1.0, 2.4, .2), (s * 1.12, 2.4, .2), (s * 1.12, 2.4, 2.4), (s * 1.0, 2.4, 2.4)], [(s * 1.75, 3.9, -.3), (s * 1.80, 3.9, -.3), (s * 1.80, 3.9, .7), (s * 1.75, 3.9, .7)]], 'paint', ACC)
        for z in (1.6,): R.cyl((s * 1.35, .4, z), (s * 1.55, -.75, z), .075, 'steel', n=18); R.cyl((s * 1.35, .5, z), (s * 1.48, -.35, z), .11, 'paint', BODY, n=20); R.cyl((s * 1.2, .3, z + .9), (s * 1.52, -.55, z), .035, 'steel', n=12); [R.lathe((s * 1.55 + e * .19 - .09, -.80, z), X, [(.16, 0), (.33, .02), (.35, .05), (.35, .13), (.33, .16), (.16, .18)], 'rubber', (1.6, 1.6, 1.6), 34) for e in (-1, 1)]; R.cyl((s * 1.55 - .3, -.80, z), (s * 1.55 + .3, -.80, z), .06, 'steel', n=16)
    R.cyl((0, .3, 7.6), (0, -.8, 7.7), .07, 'steel', n=18); R.cyl((0, .4, 7.6), (0, -.3, 7.65), .10, 'paint', BODY, n=20); [R.lathe((e * .16 - .07, -.85, 7.7), X, [(.14, 0), (.28, .02), (.30, .05), (.30, .10), (.28, .13), (.14, .15)], 'rubber', (1.6, 1.6, 1.6), 30) for e in (-1, 1)]
    R.sign('n1', (1.35, 1.75, 3.3), X, w=.6); R.sign('n1', (-1.35, 1.75, 3.3), -X, w=.6)
R.block(SX - 1.7, SX + 1.7, SZ + .1 + 5.6, SZ + 10.4); [R.block(SX + s * 2.3 - .75, SX + s * 2.3 + .75, SZ + .3, SZ + 5.4) for s in (-1, 1)]; A['wish'] = ['격납고', '셔틀 1호', '문 열림: 진공', '드론 정비']
for a, b in (((SX - 4.8, 1.0), (SX - 4.8, 16.6)), ((SX + 4.8, 16.6), (SX + 4.8, 1.0)), ((SX - 4.8, 16.6), (SX + 4.8, 16.6))): hazard(R, a, b, .003)
R.box((SX, .0015, 15.7), (.12, .002, 2.4), 'paint', YEL, 0); [R.lathe((SX + a, .001, SZ + b), Y, [(.10, 0), (.10, .012), (.06, .014), (.05, .003), (0, .003)], 'steel', n=22) for a in (-3.8, 3.8) for b in (0, 5, 10)]
# hoses and stairs beside the shuttle
R.pipe([(SX + 2.35, 2.05, SZ + 1.4), (SX + 2.9, 2.6, SZ + 1.4), (SX + 3.9, .06, SZ + 2.4), (SX + 4.6, .05, SZ + 5.0), (4.2, .05, 10.5), (6.3, .6, 11.6)], .05, 'rubber', (1.6, 2.6, 5), n=12, bend=.5)
with put(R, at(6.6, 0, 11.6, -90)): R.box((0, .62, 0), (1.5, .9, .9), 'paint', YEL, .04, seg=3); R.box((0, 1.16, -.1), (1.2, .2, .6), 'paint', FR, .03); [R.lathe((a, .17, b - .05), Z, [(.10, 0), (.17, .01), (.17, .09), (.10, .10)], 'rubber', n=24) for a in (-.55, .55) for b in (-.4, .4)]; [gauge(R, (-.4 + i * .2, .85, .455), Z, .06) for i in range(3)]; valve(R, (.4, .7, .455), Z, .11)
R.block(6.1, 7.1, 10.8, 12.4)
# ---------------------------------------------------------------- two work drones: one racked, one opened on trestles
def drone(open_=False):
    R.loft([sec(z, w, h, 0, 26, 2.8) for z, w, h in ((-.9, .28, .20), (-.8, .42, .28), (-.2, .55, .34), (.5, .50, .30), (.85, .30, .2), (.92, .12, .10))], 'paint', (.72, .72, .68)); R.lathe((0, .02, .86), Z, [(.14, 0), (.14, .06), (.11, .08), (.10, .03), (0, .05)], 'steel', n=26); R.lathe((0, .02, .90), Z, [(.095, 0), (.05, .03), (0, .036)], 'mirror', (.05, .1, .16), 24, caps=(False, False))
    for s in (-1, 1):
        for z in (-.55, .4): a = V((s * .5, .05, z)); b = V((s * 1.15, .18, z)); R.cyl(a, b, .045, 'steel', n=14); R.lathe(b - Y * .14, Y, [(.30, 0), (.34, .02), (.34, .24), (.30, .27), (.27, .24), (.27, .03)], 'paint', ACC, 32, caps=(False, False)); R.lathe(b - Y * .08, Y, [(.09, 0), (.09, .14), (0, .18)], 'steel', n=18); [R.box(b + V((math.cos(t) * .17, 0, math.sin(t) * .17)), (.20, .010, .06), 'plastic', FR, .002, Matrix.Rotation(-t, 3, 'Y') @ Matrix.Rotation(.35, 3, 'X')) for t in (i * pi / 3 for i in range(6))]
        R.pipe([(s * .25, -.25, .5), (s * .32, -.55, .75), (s * .16, -.62, 1.10)], .032, 'paint', FR, n=10, bend=.08); [R.box((s * .16 + e * .035, -.63, 1.19), (.014, .05, .16), 'steel', r=.004, rot=Matrix.Rotation(e * .16, 3, 'Y')) for e in (-1, 1)]
    if open_: R.box((0, .36, -.15), (.6, .03, .6), 'rubber', r=.004); [R.box((-.2 + i * .1, .40, -.3 + j * .13), (.07, .05, .09), 'plastic', ((.03, .2, .09), (.05, .15, .4), GREY)[(i + j) % 3], .004) for i in range(5) for j in range(4)]; [R.pipe([(-.2 + i * .1, .42, -.2), (-.3 + i * .15, .62, 0), (.6, .3 + i * .06, .15)], .008, 'rubber', ((9, 1, .5), (1, 2, 8), (8, 6, .4))[i % 3], n=6, bend=.1) for i in range(5)]
with put(R, at(11.8, 1.45, 4.2, 210)): drone(True)
for z in (3.7, 4.75): R.pipe([(11.2, 0, z), (11.45, .98, z), (12.15, .98, z), (12.4, 0, z)], .03, 'paint', YEL, n=10, bend=.04); R.box((11.8, 1.03, z), (.8, .10, .12), 'plastic', (.4, .25, .13), .01)
A['posts'].append([11.8, 4.2, 1.0]); table(R, 14.6, 3.4, .9, 2.6, .92, 'steel', legs=FR); toolbox(R, (14.6, .92, 2.7), 90, RED, True); [spanner(R, (14.5 + .05 * j, .923, 3.6 + j * .16), 10 * j, .3 - j * .03) for j in range(4)]; R.box((14.6, 1.0, 4.35), (.5, .14, .4), 'paint', (.72, .72, .68), .05, seg=3)
for k, y in enumerate((1.25, 3.9)):
    R.box((X1 - 1.6, y - .72, 11.6), (3.0, .10, 3.2), 'paint', FR, .01)
    with put(R, at(X1 - 1.6, y, 11.6, -90)): drone()
for x in (X1 - .3, X1 - 3.0):
    for z in (10.1, 13.1): R.box((x, 2.9, z), (.16, 5.8, .16), 'paint', YEL, .012)
R.block(X1 - 3.2, X1, 9.9, 13.3); ladder(R, (X1 - 3.1, 0, 13.6), 5.4, (-1, 0, 0))
# the gallery round two walls, high up, with its control cabin
for a, b, c, d in ((X0, X1, .0, 1.5),):
    R.box(((a + b) / 2, 4.7, .85), (b - a, .14, 1.6), 'paint', FR, .01); R.box(((a + b) / 2, 4.78, .85), (b - a, .02, 1.56), 'steel', (.6, .6, .6), .002); rails(R, [(a + .1, 4.79, 1.6), (b - .1, 4.79, 1.6)], 1.08, 1.7)
    for x in np.arange(a + 1.5, b, 3.2):
        if abs(x) > 1.2: R.box((x, 4.0, .45), (.10, .12, 1.3), 'paint', FR, .008, Matrix.Rotation(.75, 3, 'X'))
with put(R, at(9.5, 4.79, .0)):
    R.box((0, 1.2, .72), (4.4, .08, 1.5), 'paint', HI, .01) if False else None; R.box((0, 2.45, .75), (4.6, .12, 1.6), 'paint', HI, .02); [R.box((x, 1.2, 1.46), (.10, 2.4, .10), 'paint', HI, .01) for x in (-2.2, -.75, .75, 2.2)]; R.box((0, .45, 1.46), (4.4, .9, .08), 'paint', HI, .01); [R.box((x, 1.65, 1.46), (1.36, 1.4, .02), 'mirror', (.05, .07, .08), 0) for x in (-1.475, 0, 1.475)]; R.lamp((-1.6, 2.36, .7), (1.6, 2.36, .7), (0, -1, 0), .10)
# stores against the near wall, floor clutter
for i, (x, z, y, t) in enumerate(((5.6, .7, 0, OLIVE), (6.7, .75, 0, OLIVE), (5.9, .7, .62, (.45, .06, .04)), (7.9, .7, 0, (.2, .21, .22)), (9.0, .7, 0, OLIVE))): crate(R, (x, y, z), (1.0, .62, .8), t, q.uniform(-4, 4))
R.block(5.0, 9.6, .2, 1.2); [bottle(R, (-9.4 - i * .3, 0, .35), .12, 1.5, (TEAL, (.3, .32, .33), RED)[i % 3]) for i in range(7)]; R.box((-10.3, .95, .16), (2.3, .05, .05), 'steel', r=.004); R.block(-11.5, -9.1, .1, .55)
[(R.lathe((x, 0, z), Y, [(.24, 0), (.24, .02), (.09, .03), (.025, .62), (0, .63)], 'plastic', (.85, .22, .02), 22), R.lathe((x, .28, z), Y, [(.066, 0), (.052, .13)], 'plastic', (.9, .9, .86), 22, caps=(False, False))) for x, z in ((SX - 2.0, 1.5), (SX + 2.0, 1.5), (1.6, 15.6), (-11.6, 15.6))]
extinguisher(R, (-1.4, .5, .03), Z); jbox(R, (1.7, 1.6, .03), Z, .5, .7, .18); coil(R, (3.6, .05, 1.0), Y, .34, .03, 5, (1.6, 2.6, 5))
with put(R, at(4.6, 1.75, .03)): R.box((0, 0, .03), (1.5, .9, .06), 'plastic', DARK, .01); R.screen((0, 0, .062), Z, 1.4, .8, 'tac')
# the travelling crane under the ceiling, ducts
for z in (2.6, 14.6): R.box((0, H - 1.0, z), (X1 - X0 - .1, .36, .14), 'paint', YEL, .01); R.box((0, H - .81, z), (X1 - X0 - .1, .04, .30), 'paint', YEL, .006)
R.box((6.4, H - 1.25, 8.6), (.40, .60, 12.4), 'paint', YEL, .02); R.box((6.4, H - 1.6, 9.0), (.8, .3, 1.0), 'paint', FR, .03); R.cyl((6.4, H - 1.7, 9.), (6.4, 4.6, 9.), .012, 'steel', n=8); R.box((6.4, 4.5, 9.), (.22, .34, .26), 'paint', YEL, .04); R.pipe([(6.4, 4.34, 9.), (6.4, 4.18, 9.), (6.54, 4.06, 9.), (6.4, 3.94, 9.), (6.27, 4.04, 9.)], .034, 'steel', n=12, bend=.1)
for z, r in ((5.2, .30), (12.6, .30)): run(R, [(X0 + .02, H - .5, z), (X1 - .02, H - .5, z)], r, (.46, .47, .48), 'paint', 2.6, 26)
lights(R, [(x - 1.3, z, x + 1.3, z) for z in (3.8, 8.7, 13.6) for x in (-14., -8.4, -2.8, 2.8, 8.4, 14.)], H, .42, .34, tint=FR); [R.lamp((x - .7, 4.55, 1.1), (x + .7, 4.55, 1.1), (0, -1, 0), .10) for x in (-14, -9, -4.2, 4.2, 10)]
A['views'] = [[[0, 1.66, .5], [-4, 1.7, 9]], [[SX, 1.66, .9], [SX, 1.7, 8]], [[2.0, 1.66, 15.6], [-6, 2.0, 8]], [[-14, 1.66, 3], [0, 2.2, 13]], [[8.8, 1.66, 7.4], [13, 1.4, 2.6]], [[4.5, 6.3, 1.3], [-5, 1.5, 10]], [[SX, 1.62 + 1.2, 5.0], [SX, 2.3, 10]]]
finish(R, 'hangar', [(X0 + .5, X1 - .5, 1.6, D - .6, 0, 40), (X0 + .5, X1 - .5, .4, 1.4, 4.8, 8), (SX - .4, SX + .4, SZ + .3, SZ + 5, 1.4, 4)], [(0, 1.6, -.05)])
