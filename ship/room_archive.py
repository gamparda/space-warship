"""Archive, deck 4: drawers up to the ceiling with the records of every star visited, a ladder on a rail, a lit map table."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_more import *
R = Room(46); A = R.A; X0, X1, D, H = -11.7, 11.7, 11.4, 4.2; q = random.Random(3); WOODC, DK, LOW, HI, FR = (.34, .16, .065), (.16, .075, .032), (.05, .12, .09), (.62, .56, .44), (.09, .07, .05)
shell(R, X0, X1, D, H, LOW, HI, FR, 'floortile', (1.7, 1.25, .95), (.66, .60, .50), BRASS, 1.0, 2.1, ribs=0)
vary = lambda c, a=.12: tuple(v * q.uniform(1 - a, 1 + a) for v in c)
def bank(x0, x1, z, f, y1=3.72, d=.62, ends=True):
    """a wall of card drawers facing f along z"""
    n = round((x1 - x0) / .30); p = (x1 - x0) / n; m = 15; h = (y1 - .32) / m; R.box(((x0 + x1) / 2, y1 / 2, z - f * .02), (x1 - x0, y1, d - .04), 'plastic', DK, .008, seg=1); R.box(((x0 + x1) / 2, .10, z + f * .02), (x1 - x0 + .02, .20, d), 'plastic', DK, .008, seg=1); R.box(((x0 + x1) / 2, y1 + .05, z + f * .02), (x1 - x0 + .10, .10, d + .10), 'plastic', WOODC, .014)
    for i in range(n):
        if i % 6 == 0: R.box((x0 + i * p, y1 / 2, z + f * (d / 2 - .015)), (.05, y1 - .06, .05), 'plastic', WOODC, .006, seg=1)
        for j in range(m):
            o = q.choice((.12, .2, .3)) if q.random() < .012 and 3 < j < 11 else 0; c = V((x0 + (i + .5) * p, .24 + (j + .5) * h, z + f * (d / 2 - .025 + o))); R.box(c, (p - .022, h - .018, .03), 'plastic', vary(WOODC), 0); box0(R, c + V((0, h * .16, f * .0165)), (.11, .05, .003), 'steel', BRASS); box0(R, c + V((0, h * .16, f * .0185)), (.092, .034, .001), 'cloth', CREAM); R.lathe(c + V((0, -h * .22, f * .015)), (0, 0, f), [(.008, 0), (.016, .012), (.012, .02)], 'steel', BRASS, 6, caps=(False, True))
            if o: R.box(c + V((0, 0, -f * (o / 2 + .01))), (p - .05, h - .07, o), 'plastic', DK, 0); [box0(R, c + V((0, h * .02, -f * (.03 + k * .02))), (p - .07, h - .05 - .01 * (k % 3), .003), 'cloth', (.86, .80, .66)) for k in range(int(o / .02))]
    R.block(x0 - .03, x1 + .03, z - d / 2, z + d / 2)
bank(X0 + .1, -1.3, D - .34, -1); bank(1.3, X1 - .1, D - .34, -1); bank(-9.6, -2.6, 6.9, 1); bank(-9.6, -2.6, 6.26, -1); bank(2.6, 9.6, 6.9, 1); bank(2.6, 9.6, 6.26, -1)
# niche at the end of the middle walk: a globe of the home world
R.box((0, 1.95, D - .10), (2.5, 3.9, .12), 'plastic', DK, .01); R.box((0, 3.86, D - .3), (2.7, .14, .6), 'plastic', WOODC, .014); R.lathe((0, 0, D - .95), Y, [(.42, 0), (.44, .03), (.40, .10), (.10, .16), (.07, .60), (.11, .64), (.11, .70)], 'plastic', WOODC, 36)
def land(p):                                               # hills of a few waves: above nought is land
    x, y, z = p; return .9 * math.sin(2.3 * x + 1.1) * math.sin(2.9 * z + .4) + .55 * math.sin(4.7 * y + 3.1 * x) + .35 * math.sin(7.3 * z - 5.1 * y + 2) + .22 * math.sin(13 * x + 9 * y) + .16 * math.sin(21 * z + 17 * x) - .30
GN, GM = 120, 60; GC = V((0, 1.20, D - .95)); GP = [V((math.sin(b) * math.cos(a), math.cos(b), math.sin(b) * math.sin(a))) for b in (math.pi * k / GM for k in range(GM + 1)) for a in (2 * math.pi * i / GN for i in range(GN))]; KIND = {}
for k in range(GM):
    for i in range(GN):
        f = [k * GN + i, k * GN + (i + 1) % GN, (k + 1) * GN + (i + 1) % GN, (k + 1) * GN + i]; c = sum((GP[n] for n in f), V((0, 0, 0))) / 4; h = land(c); t = (.80, .80, .76) if abs(c.y) > .93 else (.10, .24, .40) if h < -.12 else (.15, .33, .48) if h < 0 else (.62, .54, .30) if h < .10 else (.36, .38, .15) if h < .45 else (.42, .28, .13); KIND.setdefault(t, []).append(f)
for t, F_ in KIND.items(): R.add([GC + p * .46 for p in GP], F_, 'ceramic', t, jig=False)
R.pipe([V((0, 1.20, D - .95)) + V((math.sin(t) * .50 * .92, math.cos(t) * .50, math.sin(t) * .2)) for t in (i * pi / 14 for i in range(15))], .014, 'steel', BRASS, n=10, bend=.03, k=1); R.lathe((0, 1.18, D - .95), Y, [(.49, 0), (.56, .0), (.56, .03), (.49, .03), (.49, 0)], 'steel', BRASS, 48, caps=(False, False)); A['posts'].append([0, D - .95, .6]); R.lamp((-.9, 3.76, D - .4), (.9, 3.76, D - .4), (0, -1, -.3), .06)
# ladders on brass rails
def climb(x, z, f, yaw=0):
    R.cyl((x - 3.4, 3.42, z), (x + 3.4, 3.42, z), .018, 'steel', BRASS, n=12); [R.cyl((x + k * 1.7, 3.42, z), (x + k * 1.7, 3.42, z - f * .16), .010, 'steel', BRASS, n=8) for k in (-2, -1, 0, 1, 2)]; a, b = V((x, .05, z + f * .75)), V((x, 3.46, z))
    for s in (-1, 1): R.box((a + b) / 2 + X * s * .22, (.035, (b - a).length, .07), 'plastic', WOODC, .006, Matrix.Rotation(-math.atan2(.75 * f, 3.41), 3, 'X')); R.lathe(a + X * (s * .22 - .015), X, [(.03, 0), (.045, .004), (.045, .026), (.03, .03)], 'rubber', n=16); R.box(b + X * s * .22 + Y * .01, (.03, .10, .06), 'steel', BRASS, .006)
    for i in range(11): p = a + (b - a) * (i + 1) / 12.; R.box(p, (.42, .025, .085), 'plastic', DK, .006, seg=1)
    A['posts'].append([x, z + f * .5, .3])
climb(-6.4, D - .80, -1); climb(6.0, 5.8, -1); climb(5.4, 7.36, 1)
# the reading place: long map table with a lit top, lamps with green shades, charts and books lying open
R.box((0, .80, 3.1), (4.8, .10, 1.5), 'plastic', WOODC, .02); R.box((0, .853, 3.1), (4.4, .012, 1.16), 'ceramic', (.75, .82, .85), .003); R.lamp((-2.0, .862, 3.1), (2.0, .862, 3.1), Y, .85, 'glow', False); [R.box((x, .38, z), (.12, .76, .12), 'plastic', DK, .012) for x in (-2.2, 2.2) for z in (2.5, 3.7)]; R.box((0, .20, 3.1), (4.4, .06, .08), 'plastic', DK, .01); R.block(-2.45, 2.45, 2.3, 3.9)
for x, z, w, d, a in ((-1.2, 3.0, 1.1, .75, .12), (.5, 3.2, 1.3, .8, -.08), (1.7, 2.9, .6, .5, .3)):
    R.box((x, .872, z), (w, .002, d), 'cloth', (.80, .73, .56), 0, Matrix.Rotation(a, 3, 'Y')); rot = Matrix.Rotation(a, 3, 'Y')
    for i in range(16): p = V((x, .8745, z)) + rot @ V((q.uniform(-.42, .42) * w, 0, q.uniform(-.4, .4) * d)); r = q.uniform(.006, .02); R.lathe(p, Y, [(r, 0), (0, .0005)], 'plastic', (.5, .1, .03) if i % 4 == 0 else (.03, .08, .2), 10, caps=(False, False))
    for i in range(3): t = [(.10 + .08 * i) * d * V((math.cos(k * pi / 14), 0, math.sin(k * pi / 14))) for k in range(29)]; R.pipe([V((x, .8742, z)) + rot @ (p * 1.4) for p in t], .0014, 'plastic', (.03, .08, .2), n=4, bend=.004, k=1)
for x in (-2.0, 2.0): R.lathe((x, .85, 2.62), Y, [(.09, 0), (.09, .012), (.02, .03), (.012, .05), (.012, .36)], 'steel', BRASS, 26); R.lathe((x, 1.18, 2.66), Y, [(.03, .10), (.10, .08), (.15, 0), (.145, 0), (.09, .07), (.02, .09)], 'ceramic', (.03, .26, .12), 30, caps=(False, False)); R.lamp((x - .06, 1.20, 2.66), (x + .06, 1.20, 2.66), (0, -1, 0), .08, frame=False)
def book(x, y, z, a, t, th=.04, w=.17, d=.24): rot = Matrix.Rotation(a, 3, 'Y'); R.box((x, y + th / 2, z), (w, th, d), 'cloth', t, .003, rot, seg=1); R.box(V((x, y + th / 2, z)) + rot @ V((.006, 0, 0)), (w - .006, th - .010, d - .012), 'cloth', (.88, .83, .72), 0, rot)
for i, t in enumerate(((.35, .04, .03), (.05, .12, .26), (.10, .22, .10), (.40, .25, .06))): book(-.15 + q.uniform(-.01, .01), .874 + i * .042, 3.52, .2 * i, t)
for s in (-1, 1): R.box((-1.9 + s * .10, .884, 3.35), (.19, .012, .27), 'cloth', (.90, .86, .76), .005, Matrix.Rotation(s * .07, 3, 'Z')); [box0(R, (-1.9 + s * .10, .8925 + abs(s) * .0, 3.25 + i * .022), (.14 - .02 * (i % 3 == 2), .0006, .004), 'plastic', (.1, .1, .1)) for i in range(9)]
def chair(x, z, a):
    with put(R, at(x, 0, z, a)):
        R.box((0, .46, 0), (.46, .06, .46), 'cloth', (.05, .20, .12), .022, seg=3); [R.cyl((e * .19, 0, g * .19), (e * .18, .44, g * .18), .018, 'plastic', DK, n=10) for e in (-1, 1) for g in (-1, 1)]; R.box((0, .78, -.22), (.44, .52, .05), 'cloth', (.05, .20, .12), .022, Matrix.Rotation(-.12, 3, 'X'), 3); [R.cyl((e * .21, .42, -.20), (e * .21, 1.06, -.27), .017, 'plastic', WOODC, n=10) for e in (-1, 1)]; [R.pipe([(e * .24, .66, -.2), (e * .25, .68, .16), (e * .22, .46, .18)], .016, 'plastic', WOODC, n=10, bend=.06) for e in (-1, 1)]
    A['posts'].append([x, z, .28])
chair(-1.3, 1.9, 8); chair(.9, 1.8, -14); chair(-.4, 4.4, 186); chair(1.5, 4.5, 160)
# front wall: keeper's desk, index cabinet, framed charts, a clock that keeps home time, tubes with rolled charts
table(R, -6.0, 1.3, 2.0, .8, .78, 'plastic', WOODC, DK, shelf=False); screen_on(R, (-6.3, 1.12, 1.15), (.25, .1, 1), .46, .30, 'log'); R.cyl((-6.3, .78, 1.12), (-6.3, .98, 1.12), .02, 'steel'); mug(R, (-5.4, .78, 1.45), (.10, .25, .16)); [book(-5.35, .78 + i * .045, 1.1, .1 * i, ((.3, .05, .03), (.06, .12, .25))[i % 2]) for i in range(3)]; chair(-6.1, .55, 0) if False else chair(-6.0, 2.15, 184)
for i, (x, w, h) in enumerate(((-9.6, 1.3, .9), (-7.9, .9, 1.2), (-3.4, 1.5, 1.0), (4.0, 1.5, 1.0), (6.4, 1.2, 1.2), (8.6, 1.6, .9))):
    R.box((x, 1.85, .045), (w, h, .04), 'plastic', WOODC if i % 2 else DK, .010); R.box((x, 1.85, .066), (w - .10, h - .10, .004), 'cloth', (.82, .76, .60) if i % 3 else (.02, .035, .08), 0)
    for k in range(30): r = q.uniform(.003, .013); R.lathe((x + q.gauss(0, w * .17), 1.85 + q.gauss(0, h * .17), .0685), Z, [(r, 0), (0, .0008)], 'plastic' if i % 3 else 'paint', (.25, .10, .03) if i % 3 else (.95, .9, .75), 8, caps=(False, False))
    [R.pipe([(x + math.cos(t) * r * w, 1.85 + math.sin(t) * r * h * .8, .069) for t in (j * pi / 16 for j in range(33))], .0013, 'plastic', (.30, .16, .06), n=4, bend=.004, k=1) for r in (.16, .28, .40)]
R.lathe((1.7, 2.35, .03), Z, [(.20, 0), (.21, .01), (.21, .05), (.185, .06), (.18, .045), (0, .045)], 'steel', BRASS, 40); R.lathe((1.7, 2.35, .0755), Z, [(.178, 0), (0, .001)], 'plastic', (.92, .88, .78), 36, caps=(False, False)); [R.box((1.7 + math.sin(t) * .15, 2.35 + math.cos(t) * .15, .0775), (.006, .03, .001), 'plastic', BLACK, 0, Matrix.Rotation(-t, 3, 'Z')) for t in (i * pi / 6 for i in range(12))]; [R.box((1.7 + math.sin(t) * l / 2, 2.35 + math.cos(t) * l / 2, .079), (.008, l, .001), 'plastic', BLACK, 0, Matrix.Rotation(-t, 3, 'Z')) for t, l in ((.9, .13), (4.2, .09))]
R.lathe((10.6, 0, 1.0), Y, [(.26, 0), (.27, .01), (.30, .70), (.31, .71), (.29, .71), (.25, .03), (0, .03)], 'steel', BRASS, 32, caps=(True, False)); A['posts'].append([10.6, 1.0, .32]); [R.cyl((10.6 + math.cos(a) * r, .04, 1.0 + math.sin(a) * r), (10.6 + math.cos(a) * r * 1.9, q.uniform(.9, 1.25), 1.0 + math.sin(a) * r * 1.9), .028, 'cloth', vary((.85, .79, .64), .1), n=14) for a, r in ((i * 2.4, .03 + .13 * math.sqrt(i / 11)) for i in range(11))]
R.box((8.4, .45, .42), (2.4, .90, .72), 'plastic', DK, .012); R.box((8.4, .925, .42), (2.5, .05, .78), 'plastic', WOODC, .012); [(R.box((8.4, .14 + j * .145, .79), (2.3, .13, .025), 'plastic', vary(WOODC), .004, seg=1), [R.box((8.4 + e * .7, .14 + j * .145, .812), (.14, .02, .02), 'steel', BRASS, .004) for e in (-1, 1)]) for j in range(5)]; R.block(7.1, 9.7, .05, .85)
R.box((0, .006, 4.7), (1.7, .012, 9.0), 'cloth', (.10, .03, .02), .004); [R.box((e * .76, .0125, 4.7), (.05, .002, 8.9), 'cloth', (.55, .36, .12), 0) for e in (-1, 1)]
extinguisher(R, (-1.2, .5, .03), Z)
for z in (1.7, 4.9, 8.75): beam(R, (X0, H - .14, z), (X1, H - .14, z), FR, .20, .20)
lights(R, [(x - .7, z, x + .7, z) for z in (3.2, 8.7) for x in (-8.2, -4., 0, 4., 8.2)] + [(x - .7, 1.1, x + .7, 1.1) for x in (-6, 6)], H, .15, .30, tint=(.30, .20, .09))
A['wish'] = ['기록 보관실', '가나다순 / 성도 번호순', '꺼낸 카드는 그 자리에', '고향 시각']; A['views'] = [[[0, 1.66, .5], [0, 1.3, 7]], [[-1.6, 1.66, 9.0], [-8, 1.7, 9.4]], [[3.4, 1.66, 4.6], [-1.5, .9, 2.8]], [[-1.0, 1.66, 5.4], [7, 1.6, 6.2]], [[-3.6, 1.66, 3.6], [-7.4, 1.3, .3]], [[0, 1.6, 8.6], [0, 1.2, 11]]]
finish(R, 'archive', [(X0 + .5, X1 - .5, 1.6, 5.6, 0, 26), (X0 + .5, X1 - .5, 7.6, 10.2, 0, 22), (-2.2, 2.2, 5.5, 9.8, 0, 8), (X0 + .5, -10, 5, 9, 0, 4), (10, X1 - .5, 5, 9, 0, 4)], [(0, 1.6, -.05)])
