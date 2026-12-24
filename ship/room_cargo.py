"""Hold, deck 2: freight containers stacked into a small maze, under a travelling crane."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_more import *
R = Room(42); A = R.A; X0, X1, D, H = -11.7, 11.7, 17.4, 6.2; q = random.Random(9); LOW, HI, FR = (.10, .13, .14), (.40, .42, .41), (.09, .10, .11)
shell(R, X0, X1, D, H, LOW, HI, FR, 'rubber', (1.5, 1.5, 1.45), band=YEL, dw=1.4, dh=2.2, ribs=3.5)
COL = [(.42, .07, .03), (.04, .13, .30), (.08, .25, .20), (.58, .30, .03), (.34, .35, .35), (.16, .18, .08)]
def container(x, y, z, L=4.8, yaw=0., tint=None, open_=False, no='n1'):
    """2.4 wide and high; long along local x, doors at +x"""
    t = tint or COL[q.randrange(6)]; W, HC = 2.4, 2.4; dk = tuple(c * .6 for c in t)
    with put(R, at(x, y, z, yaw)):
        for a in (-1, 1):
            for b in (-1, 1): R.box((a * (L / 2 - .07), HC / 2, b * (W / 2 - .07)), (.14, HC, .14), 'paint', dk, .008, seg=1); [R.box((a * (L / 2 - .08), h, b * (W / 2 - .08)), (.178, .12, .178), 'steel', (.6, .6, .6), .008, seg=1) for h in (.06, HC - .06)]; [box0(R, (a * (L / 2 - .08), h, b * (W / 2 + .010)), (.07, .045, .003), 'rubber', BLACK) for h in (.06, HC - .06)]
        for b in (-1, 1): [R.box((0, h, b * (W / 2 - .05)), (L - .2, .11, .09), 'paint', dk, .006, seg=1) for h in (.07, HC - .06)]
        def corr(a, b, n_, y0=.12, y1=HC - .11):           # corrugated sheet from a to b (x, z), ribs towards n_
            a, b, n_ = V((a[0], 0, a[1])), V((b[0], 0, b[1])), V(n_); L_ = (b - a).length; d = (b - a) / L_; k = int(L_ / .28); s = L_ / k; P = []
            for i in range(k): P += [(i * s, 0), (i * s + s * .32, 0), (i * s + s * .5, .036), (i * s + s * .82, .036)]
            P.append((L_, 0)); vs = [a + d * u + n_ * (v - .05) + Y * h for h in (y0, y1) for u, v in P]; m = len(P); fs = [[i, i + 1, m + i + 1, m + i] for i in range(m - 1)]
            if (d.cross(Y)).dot(n_) < 0: fs = [f[::-1] for f in fs]
            R.add(vs, fs, 'paint', t, smooth=False)
            if open_: R.add([v - n_ * .004 for v in vs], [f[::-1] for f in fs], 'paint', (.45, .45, .43), smooth=False)
        corr((-L / 2 + .14, W / 2), (L / 2 - .14, W / 2), (0, 0, 1)); corr((L / 2 - .14, -W / 2), (-L / 2 + .14, -W / 2), (0, 0, -1)); corr((-L / 2, -W / 2 + .14), (-L / 2, W / 2 - .14), (-1, 0, 0))
        R.box((0, HC - .06, 0), (L - .2, .05, W - .16), 'paint', t, .004); R.box((0, .10, 0), (L - .2, .05, W - .16), 'plastic', (.30, .19, .10), .004); [R.box((L / 2 - .05, h, 0), (.10, .12, W - .2), 'paint', dk, .006, seg=1) for h in (.06, HC - .06)]
        for b in (-1, 1):                                 # doors with their locking bars
            with put(R, at(L / 2 - .03, 0, b * (W / 2 - .13), (b * 118 if open_ else 0))):
                c = -b * .53; R.box((0, HC / 2, c), (.05, HC - .26, 1.05), 'paint', t, .006); [R.box((.028, HC * k, c), (.012, .20, .92), 'paint', dk, .004, seg=1) for k in (.22, .5, .78)]
                for k in (-.26, .22): R.cyl((.055, .16, c + k), (.055, HC - .16, c + k), .014, 'steel', n=8); [R.box((.045, h, c + k), (.035, .05, .06), 'steel', r=.004, seg=1) for h in (.3, .9, 1.5, 2.1)]; R.box((.075, 1.02, c + k + .10), (.012, .03, .24), 'steel', r=.003, seg=1)
        for b in (-1, 1): R.box((-L * .30, 1.72, b * (W / 2 + .001)), (.72, .40, .012), 'paint', CREAM, .002, seg=1); R.sign(no, (-L * .30 - .18, 1.72, b * (W / 2 + .008)), (0, 0, b), w=.26); [box0(R, (-L * .30 + .14, 1.81 - i * .06, b * (W / 2 + .008)), (.28 - .05 * (i % 2), .018, .001), 'plastic', BLACK) for i in range(4)]
        if open_:
            for i in range(3): crate(R, (-1.5 + i * .95, .13, -.55), (.85, .55, .7), (OLIVE, (.20, .21, .22), OLIVE)[i]); i < 2 and crate(R, (-1.5 + i * .95, .68, -.55), (.85, .5, .7), (.45, .06, .04), 4)
            for i in range(3): [R.box((-1.6 + i * .62, .30 + j * .33, .62), (.58, .32, .5), 'cloth', (.50, .34, .19), .006) for j in range(3 - i)]
            R.lamp((-1.2, HC - .13, 0), (.8, HC - .13, 0), (0, -1, 0), .07)
    r = yaw % 180 > 45; w, d = (W, L) if r else (L, W)
    if y < .5 and not open_: R.block(x - w / 2, x + w / 2, z - d / 2, z + d / 2)
    elif y < .5: R.block(x - w / 2, x + w / 2, z - d / 2, z - .15); R.block(x - w / 2, x + w / 2, z + 1.0, z + d / 2); R.block(x - w / 2, x - w / 2 + .3, z - d / 2, z + d / 2); R.block(x - w / 2, x - .1, z + .3, z + 1.)
for i, (x, z, yaw, up, op) in enumerate(((-8.9, 3.4, 0, 1, 0), (-3.4, 4.7, 90, 1, 0), (-8.9, 7.4, 0, 0, 1), (-9.6, 13.2, 90, 1, 0), (-5.6, 11.4, 0, 1, 0), (-5.0, 15.6, 0, 0, 0), (.9, 10.0, 90, 1, 0), (1.4, 15.6, 0, 1, 0), (4.8, 4.2, 0, 0, 0), (5.4, 8.6, 0, 1, 0), (9.6, 12.8, 90, 1, 0), (6.2, 12.6, 90, 0, 0))):
    container(x, 0, z, yaw=yaw, tint=COL[(i * 5 + 1) % 6], open_=bool(op), no='n%d' % (i % 6 + 1))
    if up: container(x + q.uniform(-.03, .03), 2.42, z + q.uniform(-.03, .03), yaw=yaw + (180 if i % 2 else 0), tint=COL[(i * 7 + 3) % 6], no='n%d' % ((i + 3) % 6 + 1))
for x in (-8.9, -5.6, 5.4):                               # lashings over the stacks
    z = {-8.9: 3.4, -5.6: 11.4, 5.4: 8.6}[x]
    for s in (-1, 1): R.pipe([(x + s * 1.3, .05, z - 1.45), (x + s * 1.3, 2.4, z - 1.235), (x + s * 1.3, 4.85, z - 1.21)], .012, 'steel', n=8, bend=.05); R.box((x + s * 1.3, .9, z - 1.37), (.05, .34, .05), 'paint', YEL, .01); R.box((x + s * 1.3, .012, z - 1.45), (.14, .024, .14), 'steel', r=.004)
for x in np.arange(-10.8, 11, 2.4):                       # lashing rings in the floor
    for z in (1.7, 9.6, 14.1): R.lathe((x, .0005, z), Y, [(.07, 0), (.07, .004), (.05, .005), (.045, .001), (0, .001)], 'steel', n=16, caps=(False, False)); R.pipe([(x + .035 * math.cos(t), .006, z + .035 * math.sin(t)) for t in (i * pi / 6 for i in range(13))], .006, 'steel', n=6, bend=.005, k=1)
# the crane: rails, bridge, trolley, hook with a spreader
for z in (.35, D - .35): R.box((0, H - .62, z), (X1 - X0 - .1, .30, .10), 'paint', YEL, .008); R.box((0, H - .45, z), (X1 - X0 - .1, .04, .22), 'paint', YEL, .006); [R.box((x, H - .30, z), (.16, .30, .20), 'paint', FR, .01) for x in np.arange(-10.5, 11, 3.5)]
R.piece = 'Crane'; A['pieces']['Crane'] = [3.2, 0, 0]
for s in (-1, 1): R.box((3.2 + s * .55, H - .80, D / 2), (.14, .44, D - .8), 'paint', YEL, .010); [bolt(R, (3.2 + s * .625, H - .80 + k * .15, z), (s, 0, 0), .014) for z in np.arange(1.2, D - 1, 1.5) for k in (-1, 1)]
for z in (.35, D - .35): R.box((3.2, H - .72, z), (1.7, .26, .22), 'paint', YEL, .02); [R.cyl((3.2 + s * .62, H - .52, z - .07), (3.2 + s * .62, H - .52, z + .07), .10, 'steel', n=20) for s in (-1, 1)]
R.box((3.2, H - .50, 5.4), (1.5, .20, 1.1), 'paint', FR, .02); R.cyl((2.75, H - .36, 5.4), (3.65, H - .36, 5.4), .15, 'steel', n=28); R.lathe((3.65, H - .36, 5.4), X, [(.13, 0), (.15, .02), (.15, .34), (.12, .40)], 'paint', (.05, .15, .38), 26)
for s in (-1, 1): R.cyl((3.2 + s * .12, H - .40, 5.4), (3.2 + s * .12, 4.02, 5.4), .009, 'steel', n=8)
R.box((3.2, 3.92, 5.4), (.36, .30, .20), 'paint', YEL, .03); R.pipe([(3.2, 3.80, 5.4), (3.2, 3.62, 5.4), (3.33, 3.52, 5.4), (3.2, 3.40, 5.4), (3.06, 3.50, 5.4)], .032, 'steel', n=12, bend=.10); R.piece = ''; A.setdefault('moves', []).append(dict(piece='Crane', slide='x', by=9., what='travelling crane'))
cable(R, (3.9, H - .75, 6.2), (3.9, 1.5, 6.6), 0, .012, (9, 7, .4)); R.box((3.9, 1.32, 6.6), (.09, .34, .07), 'plastic', YEL, .015); [R.lathe((3.9, 1.24 + i * .055, 6.564), -Z, [(.014, 0), (.014, .008), (.010, .012)], 'plastic', (RED, BLACK, BLACK, GREY)[i % 4], 12) for i in range(4)]
# fork truck by the entrance
with put(R, at(-1.0 + 4.5, 0, 1.75, 0)):
    T = (.72, .36, .03); R.box((0, .55, 0), (1.5, .50, .98), 'paint', T, .06, seg=3); R.box((-.62, .92, 0), (.55, .62, .94), 'paint', FR, .10, seg=3); R.box((-.10, .86, 0), (.44, .14, .50), 'cloth', BLACK, .04, seg=3); R.box((-.33, 1.14, 0), (.12, .50, .46), 'cloth', BLACK, .04, seg=3)
    for s in (-1, 1): R.pipe([(-.80, 1.15, s * .43), (-.72, 2.12, s * .43), (.40, 2.12, s * .43), (.66, .75, s * .43)], .028, 'paint', FR, n=10, bend=.12); [R.lathe((a, .24, s * .52 - .09 * (s > 0) - .09 * (s < 0) + .0), Z, [(.12, 0), (.23, .01), (.24, .03), (.24, .15), (.23, .17), (.12, .18)], 'rubber', (1.6, 1.6, 1.6), 26) for a in (-.5, .56)]; R.box((.92, 1.35, s * .30), (.09, 2.5, .07), 'paint', FR, .008); R.box((1.52, .07, s * .26), (1.1, .035, .11), 'steel', r=.008); R.box((1.0, .32, s * .26), (.035, .54, .11), 'steel', r=.006); R.lathe((.78, 1.0, s * .36), X, [(.05, 0), (.06, .03), (.055, .05)], 'plastic', (.9, .9, .85), 16)
    for i in range(6): R.box((-.55 + i * .16, 2.13, 0), (.03, .025, .86), 'paint', FR, .003)
    for h in (.35, 1.1, 2.55): R.box((.92, h, 0), (.06, .09, .60), 'paint', FR, .006)
    R.pipe([(.36, .80, 0), (.24, 1.12, 0)], .018, 'steel', n=8); R.pipe([(.24 + .06 * math.sin(t), 1.12 + .02 * math.sin(t), .15 * math.cos(t)) for t in (i * pi / 9 for i in range(19))], .012, 'plastic', BLACK, n=8, bend=.02, k=1); R.lathe((-.2, 2.15, .3), Y, [(.05, 0), (.045, .07), (0, .09)], 'red', n=16)
R.block(2.6, 5.1, 1.2, 2.35)
# pallets, a strap, a dropped tarpaulin, the desk of the loadmaster
for i in range(4): [R.box((-10.6, .025 + i * .145, .75 + k * .24), (1.2, .022, .12), 'plastic', (.42, .27, .14), 0) for k in range(5)]; [R.box((-10.6 + a * .5, .09 + i * .145, 1.23), (.10, .10, 1.1), 'plastic', (.38, .24, .12), 0) for a in (-1, 0, 1)]
R.block(-11.3, -9.9, .6, 1.9); table(R, -5.2, .55, 1.5, .7, .92, 'steel', legs=FR); screen_on(R, (-5.5, 1.28, .42), (.1, .1, 1), .5, .3, 'tac'); R.cyl((-5.5, .92, .38), (-5.5, 1.13, .39), .02, 'steel'); mug(R, (-4.75, .92, .7), (.05, .15, .38)); coil(R, (-5.0, .945, .5), Y, .08, .012, 3, (9, 3, .3)); extinguisher(R, (-1.4, .5, .03), Z); jbox(R, (-2.4, 1.6, .03), Z, .4, .5)
for a, b in (((-1.7, 2.3), (-1.7, 13.5)), ((-6.2, 9.3), (8.0, 9.9)) if False else ((3.2, 10.4), (3.2, 13.9)), ((-11, 9.35), (-1.2, 9.35))): hazard(R, a, b, .003)
for z, r, t in ((2.6, .11, (.42, .43, .44)), (12.0, .11, (.42, .43, .44)), (9.0, .05, (.50, .09, .05))): run(R, [(X0 + .02, H - .28, z), (X1 - .02, H - .28, z)], r, t, 'paint', 2.4, flange=4.)
lights(R, [(x - .9, z, x + .9, z) for z in (1.8, 5.2, 8.8, 12.3, 15.8) for x in (-8.6, -3., 3., 8.6)], H, .24, .06)
[R.lamp((x - .5, 2.55, .06), (x + .5, 2.55, .06), (0, -.5, 1), .06) for x in (-5.2, 2.4)]
A['wish'] = ['화물실', '낙하물 주의', '최대 2단', '적재 목록', '냉동 / 식량 / 부품 / 의약품']
A['views'] = [[[0, 1.66, .5], [-1.4, 1.5, 9]], [[-1.4, 1.66, 8.8], [-7, 1.2, 8.2]], [[-5.9, 1.62, 7.4], [-10, 1.0, 7.3]], [[3.2, 1.66, 13.6], [3.3, 2.4, 4]], [[-1.6, 1.66, 13.3], [2.4, 1.8, 4]], [[1.2, 1.66, 3.4], [4.2, .9, 1.4]]]
finish(R, 'cargo', [(-11.3, 11.3, .6, 2.0, 0, 14), (-2.0, -.6, 2, 14, 0, 14), (2.4, 4.0, 2.5, 14, 0, 14), (-11, -1, 8.8, 10, 0, 10), (-8, 8, 13, 14.2, 0, 10), (-9.5, -6.6, 7.2, 7.7, .1, 4), (8.4, 11, 2, 10, 0, 6)], [(0, 1.6, -.05), (-6, 3.5, 7), (4, 4.6, 12), (0, 4.6, 6)])
