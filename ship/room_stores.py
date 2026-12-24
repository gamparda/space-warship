"""Spare parts store, deck 2: tall racks, narrow alleys, every part in its bin."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_more import *
R = Room(41); A = R.A; X0, X1, D, H = -8.7, 8.7, 11.4, 4.3; q = random.Random(4); BLUE, GRN, LOW, HI, FR = (.05, .15, .38), (.10, .26, .16), (.34, .20, .05), (.60, .58, .50), (.10, .10, .10)
shell(R, X0, X1, D, H, LOW, HI, FR, 'rubber', (1.6, 1.5, 1.3), band=(.75, .40, .03), dw=1.4, dh=2.2, ribs=0)
BT = [(.05, .16, .42), (.62, .05, .03), (.75, .42, .03), (.10, .30, .15), (.22, .23, .24)]
def things(x, y, z, kind, f):
    """one bay's worth on a shelf 1.1 wide; f: side it is picked from"""
    if kind == 0: t = BT[q.randrange(5)]; [bin_open(R, (x - .40 + i * .27, y, z + f * .04), (.24, .17, .36), t, (('steel', WHITE), ('rubber', BLACK), ('steel', BRASS), None)[q.randrange(4)], f) for i in range(4)]; [(box0(R, (x - .40 + i * .27, y + .19 + .075, z + f * .02), (.24, .15, .30), 'plastic', t), box0(R, (x - .40 + i * .27, y + .255, z + f * .172), (.14, .05, .002), 'cloth', CREAM)) for i in range(4) if q.random() < .55]
    elif kind == 1:                                        # cartons
        p = -.5
        while p < .36:
            w, h, d = q.uniform(.18, .34), q.uniform(.16, .42), q.uniform(.28, .40); s = q.uniform(.85, 1.1); R.box((x + p + w / 2, y + h / 2, z), (w - .01, h, d), 'cloth', (.50 * s, .34 * s, .19 * s), 0); box0(R, (x + p + w / 2, y + h / 2, z), (.045, h + .002, d + .002), 'plastic', (.60, .50, .32)); box0(R, (x + p + w * .4, y + h * .6, z + f * d / 2), (w * .5, .07, .004), 'cloth', CREAM); p += w + .01
    elif kind == 2:                                        # filters
        for i in range(4): R.lathe((x - .40 + i * .27, y, z), Y, [(.10, 0), (.115, .01), (.115, .04), (.10, .045), (.10, .30), (.115, .34), (.09, .35)], 'plastic', (.75, .74, .68), 11); [R.lathe((x - .40 + i * .27, y + .07 + j * .055, z), Y, [(.101, 0), (.106, .008), (.101, .016)], 'paint', (.72, .45, .04), 10, caps=(False, False)) for j in range(3)]
    elif kind == 3:                                        # coils of hose and wire
        for i in range(3): (lambda n_, t: [R.lathe((x - .34 + i * .34, y + .005 + j * .03, z), Y, [(.100, .015), (.115, 0), (.130, .015), (.115, .03)], 'rubber', t, 14, caps=(False, False)) for j in range(n_)])(q.randint(3, 6), [(9, 3.6, .3), (2, 2, 2.2), (1, 2.6, 6)][q.randrange(3)])
    elif kind == 4:                                        # wheels, flanges, rings leaning in a row
        for i in range(6): r = q.uniform(.12, .19); ax = V((1, .12, 0)); R.lathe((x - .46 + i * .17, y + r, z), ax, [(r * .45, 0), (r, 0), (r, .035), (r * .8, .045), (r * .45, .045)], 'steel', (WHITE, BRASS, (.6, .6, .62))[i % 3], 22); R.lathe((x - .459 + i * .17, y + r, z), ax, [(r * .45, -.012), (r * .3, -.012), (r * .3, .06), (r * .45, .06)], 'steel', n=16)
    elif kind == 5:
        for a, t in ((-.26, OLIVE), (.26, (.20, .21, .22))): R.box((x + a, y + .17, z), (.45, .33, .39), 'plastic', t, .012, seg=1); box0(R, (x + a, y + .27, z), (.47, .03, .41), 'plastic', tuple(c * .7 for c in t)); [box0(R, (x + a + k * .13, y + .27, z + f * .21), (.04, .08, .012), 'steel') for k in (-1, 1)]; box0(R, (x + a, y + .12, z + f * .197), (.16, .10, .004), 'cloth', CREAM)
    elif kind == 6:                                        # tubes lying
        for j in range(3):
            for i in range(5 - j): R.cyl((x - .5, y + .05 + j * .082, z - .19 + (i + j / 2) * .096), (x + .5, y + .05 + j * .082, z - .19 + (i + j / 2) * .096), .045, 'steel', (WHITE, (.8, .45, .28))[(i + j) % 2], n=12)
    else:                                                 # circuit cards in slots
        box0(R, (x, y + .01, z), (1.0, .02, .36), 'plastic', DARK); [(box0(R, (x - .47 + i * .06, y + .15, z), (.004, .24, .32), 'plastic', (.03, .20, .09)), box0(R, (x - .47 + i * .06, y + .28, z), (.018, .022, .32), 'plastic', (.75, .75, .7))) for i in range(16) if q.random() < .82]
def rack(x0, x1, z, d=.96, h=3.5, two=True, left=0):
    n = round((x1 - x0) / 1.16); p = (x1 - x0) / n; Lv = [.10, .72, 1.32, 1.92, 2.52, 3.10]
    for i in range(n + 1):
        x = x0 + i * p
        for s in (-1, 1): R.box((x, h / 2, z + s * (d / 2 - .025)), (.05, h, .05), 'paint', BLUE, .004, seg=1); R.box((x, .006, z + s * (d / 2 - .03)), (.12, .012, .11), 'steel', r=0); [box0(R, (x + .0255, y, z + s * (d / 2 - .025)), (.002, .03, .014), 'rubber', BLACK) for y in (.4, 1.0, 1.6, 2.2, 2.8)]
        for a, b in zip((.2, 1.2, 2.2), (1.2, 2.2, 3.2)): s = 1 if int(a) % 2 else -1; R.cyl((x, a, z - s * (d / 2 - .04)), (x, b, z + s * (d / 2 - .04)), .011, 'paint', BLUE, n=6, e=0)
    for y in Lv:
        for s in (-1, 1): R.box(((x0 + x1) / 2, y - .035, z + s * (d / 2 - .02)), (x1 - x0, .065, .03), 'paint', (.72, .34, .03), 0)
        R.box(((x0 + x1) / 2, y - .008, z), (x1 - x0, .012, d - .06), 'steel', (.75, .75, .76), 0)
        for i in range(n):
            for f in ((-1, 1) if two else (1,)):
                if q.random() < .90: things(x0 + (i + .5) * p, y, z + (f * d / 4 if two else 0), q.choices(range(8), (6, 6, 2, 1.2, 1.2, 2.2, 1.3, 1.5))[0], f)
                if q.random() < .35: box0(R, (x0 + (i + .3) * p, y - .035, z + f * (d / 2 - .003)), (.12, .045, .003), 'cloth', CREAM)
    R.block(x0 - .03, x1 + .03, z - d / 2, z + d / 2)
rack(-8.5, -2.0, 3.1); rack(-.4, 6.9, 3.1); rack(-7.0, 1.2, 5.55); rack(2.8, 8.5, 5.55); rack(-8.5, -3.6, 8.0); rack(-2.0, 6.9, 8.0)
rack(-8.4, 8.4, D - .55, .60, two=False)
for i, (x, z) in enumerate(((-1.94, 3.1), (-.46, 3.1), (1.26, 5.55), (2.74, 5.55), (-3.54, 8.), (-2.06, 8.))): s = 1 if i % 2 == 0 else -1; R.box((x + s * .035, 2.2, z), (.02, .34, .34), 'paint', (.75, .40, .03), .004); R.sign('n%d' % (i + 1), (x + s * .046, 2.2, z), (s, 0, 0), w=.26)
# storekeeper's counter by the door
table(R, 3.4, 1.05, 2.4, .7, 1.0, 'plastic', (.34, .20, .10), FR); R.A['blocks']; screen_on(R, (3.0, 1.34, .95), (-.5, .15, .7), .46, .28, 'log'); R.cyl((3.03, 1.0, .92), (3.03, 1.2, .90), .02, 'steel'); R.box((3.05, 1.008, 1.12), (.40, .018, .14), 'plastic', DARK, .005); mug(R, (3.9, 1.0, 1.15), RED)
for i in range(5): R.box((4.2, 1.004 + i * .004, 1.0), (.21, .003, .29), 'cloth', (.92, .90, .84), 0, Matrix.Rotation(.1 * i - .2, 3, 'Y'))
R.box((3.6, 1.04, .9), (.24, .08, .18), 'paint', GRN, .01); R.cyl((3.6, 1.08, .9), (3.6, 1.12, .9), .03, 'steel'); stool(R, 3.3, .42) if False else None
for i in range(6): R.box((2.3 + i * .36, 1.75, .13), (.32, .42, .20), 'paint', (.30, .32, .33), .008); R.box((2.3 + i * .36, 1.75, .235), (.10, .02, .02), 'steel', r=.004); R.box((2.3 + i * .36, 1.86, .232), (.14, .05, .003), 'cloth', CREAM, 0)
# rolling ladder in the second alley
def steps(x, z, yaw):
    with put(R, at(x, 0, z, yaw)):
        for i in range(8): R.box((-.75 + i * .2, .26 * (i + 1), 0), (.22, .03, .56), 'steel', (.8, .8, .8), .004); R.box((-.85 + i * .2, .26 * (i + 1), 0), (.02, .035, .56), 'paint', YEL, .003)
        for s in (-1, 1): R.pipe([(-.95, .10, s * .30), (.72, 2.12, s * .30), (.98, 2.12, s * .30)], .022, 'paint', YEL, n=10, bend=.05); R.pipe([(-.9, .16, s * .31), (-.9, .95, s * .31), (.70, 3.0, s * .31), (.98, 3.0, s * .31), (.98, .12, s * .31)], .018, 'paint', YEL, n=10, bend=.08); R.cyl((-.9, .12, s * .31), (.98, .12, s * .31), .018, 'paint', YEL, n=10)
        for a in (-.86, .94):
            for s in (-1, 1): R.lathe((a, .065, s * .31 - .018), Z, [(.05, 0), (.062, .006), (.062, .03), (.05, .036)], 'rubber', n=16)
steps(-4.6, 4.33, 0); R.block(-5.6, -3.6, 4.0, 4.66)
# hand trolley with today's order, a loose crate, dropped nuts
with put(R, at(1.7, 0, 1.75, 18)): R.box((0, .20, 0), (1.1, .04, .62), 'paint', BLUE, .008); R.pipe([(-.54, .2, -.28), (-.62, 1.0, -.28), (-.62, 1.0, .28), (-.54, .2, .28)], .016, 'steel', n=10, bend=.06); [R.lathe((a, .085, s * .25 - .02), Z, [(.07, 0), (.085, .008), (.085, .032), (.07, .04)], 'rubber', n=18) for a in (-.42, .42) for s in (-1, 1)]; crate(R, (.2, .22, 0), (.56, .36, .5), OLIVE); R.box((-.28, .32, .05), (.30, .20, .34), 'cloth', (.50, .34, .19), .004)
A['posts'].append([1.7, 1.75, .6]); crate(R, (-7.9, 0, 1.0), (.8, .5, .6), (.45, .06, .04), 6); crate(R, (-7.9, .5, 1.0), (.8, .5, .6), OLIVE, -4); crate(R, (-6.9, 0, .9), (.8, .5, .6), (.20, .21, .22), 3); R.block(-8.4, -6.4, .5, 1.4)
for i in range(14): p = (-2.8 + q.gauss(0, .2), .001, 4.4 + q.gauss(0, .15)); R.lathe(p, Y, [(.014, 0), (.014, .010), (.007, .010)], 'steel', n=6)
for a in ((X0 + .2, 1.95), (X0 + .2, 4.32), (X0 + .2, 6.8), (X0 + .2, 9.4)): R.box((0, .0012, a[1] + .34), (X1 - X0 - .8, .002, .045), 'paint', YEL, 0)
extinguisher(R, (-1.3, .5, .03), Z); g = jbox(R, (-2.2, 1.6, .03), Z); [run(R, [(V(p).x, V(p).y, .09), (V(p).x, .12, .09)], .011, WHITE, 'steel', 2, 8) for p in g]
for z, r, t, m in ((1.2, .09, (.42, .43, .44), 'paint'), (1.42, .035, (.10, .30, .17), 'paint'), (9.4, .06, (.50, .09, .05), 'paint')): run(R, [(X0 + .02, H - .16, z), (X1 - .02, H - .16, z)], r, t, m, 2.2, flange=4.)
for x in (-5.5, 0, 5.5): run(R, [(x, H - .16, 9.4), (x, H - .38, 9.4)], .018, WHITE, 'steel', 9, 10); R.lathe((x, H - .38, 9.4), (0, -1, 0), [(.012, 0), (.03, .03), (.032, .034), (.0, .036)], 'steel', BRASS, 14)
lights(R, [(x - .8, z, x + .8, z) for z in (1.9, 4.32, 6.78, 9.35) for x in (-6.4, -2.1, 2.1, 6.4)], H, .13, .10)
R.sign('store', (1.6, 1.62, .03), Z, w=.4)
A['wish'] = ['부품 창고', 'A열 전기 / B열 배관 / C열 구동 / D열 여과', '꺼낸 것은 장부에', '3칸 이상은 사다리 사용']
A['views'] = [[[0, 1.66, .5], [1.5, 1.2, 6]], [[-7.6, 1.66, 4.33], [4, 1.4, 4.4]], [[-1.2, 1.66, 5.0], [-1.2, 1.2, 0]], [[8.0, 1.66, 6.8], [0, 1.5, 6.9]], [[2.0, 1.66, 4.4], [2.0, 1.4, 9]], [[5.8, 1.66, 2.2], [3.0, .9, .6]]]
finish(R, 'stores', [(-8.3, 8.3, 1.6, 2.4, 0, 14), (-8.3, 8.3, 3.8, 4.9, 0, 14), (-8.3, 8.3, 6.2, 7.3, 0, 14), (-8.3, 8.3, 8.7, 10.3, 0, 14), (-1.8, -.6, 2, 9, 0, 5)], [(0, 1.6, -.05)])
