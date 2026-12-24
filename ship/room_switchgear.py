"""Switchgear room, deck 3: three streets of man-high breakers in light grey, copper bars overhead behind glass-fibre cages, red rubber underfoot.   bash room_run.sh switchgear"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from power_parts import *
R = Room(41); A = R.A; COST = spent(R) if os.environ.get('SPENT') else None; K = P(R, 13); X0, X1, Z1, H = -8.4, 8.4, 10.8, 3.9; PALE, MID, MAT, NAVY = (.62, .66, .68), (.40, .45, .49), (3.4, .55, .35), (.06, .10, .17)
# ------------------------------------------------------------------ shell: white panels with a navy skirt, plates on the floor over the cable cellar
R.deck(X0, X1, 0, Z1, 0, 'paint', tint=(.27, .29, .31)); R.deck(X0, X1, 0, Z1, H, 'paint', up=False, tint=(.34, .37, .40)); R.floor(X0, X1, 0, Z1)
ft, lo, st, up = (0, .10, 'steel', WHITE, .02), (.10, 1.12, 'paint', NAVY, .024), (1.13, 1.20, 'paint', YEL, .026), (1.21, H - .02, 'paint', (.72, .74, .73), .024); W_ = [(X0, 0), (X1, 0), (X1, Z1), (X0, Z1)]
for i in range(4): K.lining(W_[i], W_[(i + 1) % 4], (ft, lo, st, up), [(-X0 - .78, -X0 + .78, 0, 2.32)] if i == 0 else ())
K.door(1.4, 2.2, PALE, YEL)
for i in range(15): R.quad((X0 + i * 1.2 - .004, .0012, Z1), (X0 + i * 1.2 + .004, .0012, Z1), (X0 + i * 1.2 + .004, .0012, 0), (X0 + i * 1.2 - .004, .0012, 0), 'plastic', BLACK)
for i in range(1, 9): R.quad((X0, .0013, i * 1.2 + .004), (X1, .0013, i * 1.2 + .004), (X1, .0013, i * 1.2 - .004), (X0, .0013, i * 1.2 - .004), 'plastic', BLACK)
for x in (-5.6, 0, 5.6): K.bx((x, H - .10, Z1 / 2), (.20, .20, Z1), 'paint', MID, .012)
for z in (1.5, 4.6, 7.65, 9.9):
    for x in (-7.0, -4.2, -1.4, 1.4, 4.2, 7.0): R.lamp((x - .75, H - .24, z), (x + .75, H - .24, z), (0, -1, 0), .20); [R.cyl((x + q, H - .2, z), (x + q, H, z), .006, 'steel', n=6) for q in (-.6, .6)]
# ------------------------------------------------------------------ the breakers. one unit: 1.18 wide, 2.25 high, a lever as long as an arm
N = [0]
def breaker(state, w=1.18, h=2.25, d=.95):
    n = N[0]; N[0] += 1; K.bx((0, .06, -d / 2), (w - .01, .12, d - .06), 'paint', DARK, .004); K.bx((0, .12 + (h - .12) / 2, -d / 2 - .02), (w - .006, h - .12, d - .04), 'paint', MID, .008)
    K.bx((0, .60, -.004), (w - .04, .90, .034), 'paint', PALE, .008); K.bx((0, 1.95, -.004), (w - .04, .52, .034), 'paint', PALE, .008); [K.bolt((x, y, .013), (0, 0, 1), .011) for x in (-w / 2 + .06, w / 2 - .06) for y in (.20, 1.00, 1.74, 2.16)]
    [K.bx((0, .26 + j * .028, .014), (w * .62, .013, .010), 'paint', (.3, .33, .36), .002, Matrix.Rotation(.5, 3, 'X')) for j in range(8)]; R.sign('stripes', (0, .93, .0145), (0, 0, 1), w=w - .10)
    # the well of the breaker: arc chutes and fingers of copper behind the lever
    y0, y1 = 1.07, 1.67; K.bx((0, (y0 + y1) / 2, -.016), (w - .05, y1 - y0, .012), 'plastic', (.05, .06, .07), 0); [K.bx((q * (w / 2 - .03), (y0 + y1) / 2, .01), (.02, y1 - y0, .06), 'steel', r=.003) for q in (-1, 1)]
    for q in (-1, 0, 1):
        x = -.18 + q * .21; K.bx((x, 1.52, .03), (.15, .26, .085), 'ceramic', (.62, .28, .16), .008); [K.bx((x, 1.42 + j * .030, .074), (.12, .010, .008), 'plastic', BLACK, 0) for j in range(7)]; [K.bx((x + e * .022, 1.25, .02), (.014, .22, .035), 'steel', COPPER, .002) for e in (-1, 0, 1)]; K.bx((x, 1.12, .015), (.13, .055, .04), 'steel', COPPER, .004); [K.bolt((x + e * .04, 1.12, .035), (0, 0, 1), .010) for e in (-1, 1)]
    a = {'on': -.62, 'off': .62, 'trip': 0.}[state]; px, py = .38, 1.36; T = Matrix.Rotation(a, 3, 'X')
    R.lathe((px, py, -.01), (0, 0, 1), [(.15, 0), (.15, .03), (.13, .045), (0, .046)], 'steel', n=30); K.bolts((px, py, .035), (0, 0, 1), .115, 6, .010); [K.bx((px + q * .045, py, .06), (.016, .16, .07), 'steel', r=.004) for q in (-1, 1)]
    with K.piece('Lever%02d' % n, (px, py, .075), 'swings about x from +0.62 (off, down) to -0.62 (on, up) rad; now %s' % state):
        f = lambda q: V((px, py, .075)) + Matrix.Rotation(a - .15 if state == 'on' else a, 3, 'X') @ V((0, 0, q)); R.cyl(f(-.02), f(.42), .017, 'steel', n=12); R.cyl(f(.40), f(.60), .026, 'plastic', RED if state != 'off' else (.05, .22, .09), n=16, e=.008); R.lathe(f(.39), f(.5) - f(.39), [(.020, 0), (.036, .003), (.036, .014), (.020, .017)], 'steel', n=16, caps=(False, False)); R.cyl((px - .05, py, .075), (px + .05, py, .075), .022, 'steel', n=14)
    # its instruments
    for i in range(3): K.gauge((-.38 + i * .20, 2.02, .013), (0, 0, 1), .078, {'on': .5 + .1 * i, 'off': 0., 'trip': .02}[state] + K.r.uniform(0, .06), (.35, .38, .4))
    K.bx((.34, 2.02, .016), (.30, .20, .010), 'plastic', (.09, .10, .12), .003); [K.pilot((.25 + i * .09, 2.05, .021), (0, 0, 1), m, c, .017) for i, (m, c) in enumerate((('glow' if state == 'on' else 'plastic', (.1, .15, .2)), ('red' if state == 'trip' else 'plastic', (.25, .03, .02)), ('plastic', (.4, .3, .03))))]; [R.lathe((.25 + i * .09, 1.965, .021), (0, 0, 1), [(.014, 0), (.014, .010), (.011, .014), (0, .015)], 'plastic', c, 12) for i, c in enumerate(((.05, .3, .1), RED, BLACK))]
    K.bx((-.2, 1.83, .0145), (.44, .055, .004), 'plastic', CREAM, 0); K.bx((-.2, 1.83, .0172), (.30, .012, .001), 'plastic', BLACK, 0); K.bx((-.44, .66, .018), (.05, .18, .016), 'steel', r=.004); R.pipe([(-.44, .72, .02), (-.44, .72, .06), (-.44, .60, .06), (-.44, .60, .02)], .008, 'steel', n=8, bend=.015, k=3)
    # on top: three insulators to the bars
    for q in (-1, 0, 1): z = -.20 - (q + 1) * .27; x = q * .22; K.insulator((x, h, z), h=.22, r=.052, k=4); K.bx((x, h + .245, z), (.09, .012, .09), 'steel', COPPER, .003); K.bx((x, h + .45, z), (.07, .42, .010), 'steel', COPPER, .002)
def bars(L, h=2.25):                                     # along the row, over the tops
    for q in (-1, 0, 1):
        z = -.20 - (q + 1) * .27; [K.bx((0, h + .60 + e * .075, z + .012 * (1 if q < 1 else -1)), (L, .06, .012), 'steel', COPPER, .003) for e in (-.5, .5)]; K.bx((L / 2 - .3 - (q + 1) * .15, h + .60, z), (.05, .16, .04), 'paint', (RED, YEL, BLUE)[q + 1], .003); K.bx((-L / 2 + .3 + (q + 1) * .15, h + .60, z), (.05, .16, .04), 'paint', (RED, YEL, BLUE)[q + 1], .003)
def row(x, z, yaw, states, w=1.2):
    with K.put(x, 0, z, yaw):
        n = len(states)
        for i, s_ in enumerate(states):
            with K.put((i - (n - 1) / 2) * w, 0, 0): breaker(s_)
        bars(n * w + .1); L = n * w; [K.bx((q * (L / 2 + .012), 1.13, -.48), (.024, 2.26, .98), 'paint', NAVY, .006) for q in (-1, 1)]
        K.bx((0, .006, .52), (L + .1, .012, .86), 'rubber', MAT, .003); [K.bx((-L / 2 + .02 + j * .06, .0135, .52), (.022, .004, .82), 'rubber', MAT, 0) for j in range(int(L / .06))]; K.bx((0, .0128, .97), (L + .1, .004, .04), 'paint', YEL, 0)
row(-3.8, 3.35 + .98, 180 + 0, ('on', 'on', 'trip', 'on', 'on')) if 0 else None
row(-4.3, 4.05, 180, ('on', 'on', 'trip', 'on', 'on')); row(-4.3, 6.05 - .01, 0, ('on', 'off', 'on', 'on', 'on')); row(4.3, 4.05, 180, ('on', 'on', 'on', 'off', 'on')); row(4.3, 6.04, 0, ('on', 'on', 'on', 'on', 'trip'))
for q in (-1, 1): R.block(q * 4.3 - 3.05, q * 4.3 + 3.05, 4.05, 6.04)
for q in (-1, 1):                                        # end cages: mesh on a frame over the bars
    x0, x1 = q * 4.3 - 3.02, q * 4.3 + 3.02
    for z in (4.07, 6.02):
        for y in (2.62, 3.22): K.bx((q * 4.3, y, z), (6.04, .03, .03), 'paint', YEL, .004)
        for i in range(6): K.bx((x0 + i * 6.04 / 5, 2.76, z), (.03, .98, .03), 'paint', YEL, .004)
        for i in range(61): R.cyl((x0 + .05 + i * .099, 2.62, z), (x0 + .05 + i * .099, 3.22, z), .0025, 'steel', n=4, e=0)
        for i in range(5): R.cyl((x0, 2.72 + i * .1, z), (x1, 2.72 + i * .1, z), .0025, 'steel', n=4, e=0)
# ------------------------------------------------------------------ the far wall: the incoming mains, a breaker that has been pulled out on its truck
with K.put(0, 0, Z1 - .98, 180):
    for i in range(12):
        x = (i - 5.5) * 1.2
        if i in (5, 6): continue
        with K.put(x, 0, 0): K.cabinet(1.18, 2.35, .95, PALE if i % 2 else (.58, .62, .65), 2, True, DARK, 3); [K.gauge((q * .16, 1.86, .006), (0, 0, 1), .075, .5 + .1 * q, (.35, .38, .4)) for q in (-1, 1)]; R.sign('stripes', (0, .60, .0065), (0, 0, 1), w=1.0)
    for q in (-1, 1): K.bx((q * 1.19, 1.2, -.48), (.03, 2.35, .95), 'paint', NAVY, .004)
    K.bx((0, 2.32, -.48), (2.36, .06, .95), 'paint', NAVY, .004); K.bx((0, 1.17, -.92), (2.34, 2.3, .03), 'plastic', (.05, .06, .075), .004); K.bx((0, 2.44, -.02), (2.36, .20, .05), 'paint', RED, .008); R.lamp((-1.0, 2.285, -.45), (1.0, 2.285, -.45), (0, -1, 0), .05, on=False); [K.bx((q * .62, .03, -.35), (.05, .05, 2.1), 'steel', r=.004) for q in (-1, 1)]
    for r_, y in enumerate((1.75, .85)):
        for q in (-1, 0, 1): K.insulator((q * .48, y, -.90), (0, 0, 1), .34, .10, 5, (.36, .12, .06)); R.lathe((q * .48, y, -.56), (0, 0, 1), [(.05, 0), (.065, .01), (.065, .16), (.05, .20), (0, .21)], 'steel', COPPER, 20)
R.block(-7.2, -1.2, Z1 - .98, Z1); R.block(1.2, 7.2, Z1 - .98, Z1); R.block(-1.2, 1.2, Z1 - .9, Z1)
with K.piece('Truck', (0, 0, 8.35), 'rolls 1.05 m along +z into the bay'):
    with K.put(0, 0, 8.35, 180):
        K.bx((0, .20, -.1), (1.34, .07, 1.0), 'paint', YEL, .010); [(R.cyl((q * .62 - .03, .09, z), (q * .62 + .03, .09, z), .075, 'steel', n=20), K.bx((q * .62, .15, z), (.09, .06, .10), 'steel', r=.004)) for q in (-1, 1) for z in (-.48, .28)]; K.bx((0, 1.15, .28), (1.40, 1.85, .05), 'paint', PALE, .010); [K.bx((q * .62, 1.12, -.02), (.05, 1.80, .55), 'paint', MID, .006) for q in (-1, 1)]
        for q in (-1, 0, 1):
            x = q * .42; K.bx((x, 1.30, -.10), (.27, 1.30, .32), 'ceramic', (.62, .28, .16), .020); [K.bx((x, 1.02 + j * .06, -.265), (.22, .018, .02), 'plastic', BLACK, 0) for j in range(11)]
            for y in (1.75, .85): K.insulator((x, y, -.26), (0, 0, -1), .22, .07, 4); R.lathe((x, y, -.48), (0, 0, -1), [(.05, 0), (.055, .01), (.055, .10), (.075, .11), (.075, .20), (.05, .21)], 'steel', COPPER, 18); [K.bx((x + .066 * math.cos(t), y + .066 * math.sin(t), -.66), (.03, .012, .12), 'steel', COPPER, .002, Matrix.Rotation(t, 3, 'Z')) for t in (i * pi / 4 for i in range(8))]
        [R.pipe([(q * .5, 1.1, .305), (q * .5, 1.1, .39), (q * .5, 1.55, .39), (q * .5, 1.55, .305)], .014, 'steel', n=10, bend=.04) for q in (-1, 1)]; [K.gauge((-.2 + i * .2, 1.85, .305), (0, 0, 1), .07, 0, (.35, .38, .4)) for i in range(3)]; R.sign('stripes', (0, .42, .3065), (0, 0, 1), w=1.3); K.bx((0, 1.30, .3065), (.42, .30, .003), 'plastic', CREAM, 0); [K.bx(((j % 2) * .02 - .02, 1.40 - j * .035, .309), (.30, .005, .001), 'plastic', BLACK, 0) for j in range(6)]; K.wheel((0, .74, .36), (0, 0, 1), .13, RED, .06)
R.block(-.72, .72, 7.95, 9.0)
with K.put(1.55, 0, 8.4, 30): K.toolbox(0, 0, 0, 0, NAVY); K.spanner(.4, 0, .2, 60); K.spanner(.5, 0, .05, 20, .2)
with K.put(-1.45, 0, 7.75, -20):                         # what is burnt: a set of contacts on a cloth, a new one in its box
    K.bx((0, .006, 0), (.7, .010, .5), 'cloth', (.75, .72, .62), .003); [K.insulator((-.2 + i * .17, .055, -.12), (0, 0, 1), .22, .05, 4, ((.12, .06, .04) if i == 1 else (.30, .10, .05))) for i in range(3)]; [K.bx((q * .2, .10, .55), (.012, .20, .30), 'cloth', (.62, .46, .28), .002) for q in (-1, 1)]; [K.bx((0, .10, .55 + q * .15), (.41, .20, .012), 'cloth', (.62, .46, .28), .002) for q in (-1, 1)]; K.bx((0, .06, .55), (.38, .1, .28), 'cloth', (1.1, 1.05, .95), .03)
R.A['posts'].append([-1.45, 7.85, .35]); A['posts'].append([1.6, 8.4, .3])
# ------------------------------------------------------------------ side walls: the rescue hook, gloves, stick, first aid; cable risers and a desk
with K.put(X0 + .03, 0, 2.6, 90):
    K.bx((0, 1.55, .012), (2.4, 1.3, .024), 'paint', (.80, .52, .04), .006); [K.bx((q * 1.19, 1.55, .02), (.03, 1.32, .04), 'steel', r=.003) for q in (-1, 1)]
    R.cyl((-.95, .95, .07), (-.95, 2.02, .07), .017, 'plastic', (.75, .30, .03), n=14); R.pipe([(-.95, 2.0, .07), (-.95, 2.10, .07), (-.82, 2.22, .07), (-.66, 2.12, .07), (-.70, 1.98, .07)], .012, 'steel', n=12, bend=.09, k=6); [K.bx((-.95, y, .045), (.06, .03, .05), 'steel', r=.004) for y in (1.2, 1.8)]; [R.lathe((-.95, 1.15 + i * .10, .07), (0, 1, 0), [(.017, -.004), (.035, 0), (.017, .004)], 'plastic', BLACK, 16, caps=(False, False)) for i in range(3)]
    for i, x in enumerate((-.45, -.22)):                 # gauntlets drying on pegs
        R.cyl((x, 1.95, .02), (x, 1.95, .10), .007, 'steel', n=8); R.loft([[(x + w * math.cos(t), y, .075 + d_ * math.sin(t)) for t in (j * pi / 10 for j in range(20))] for y, w, d_ in ((1.94, .075, .04), (1.80, .068, .038), (1.62, .052, .034), (1.55, .056, .032), (1.46, .054, .026))], 'plastic', (.66, .16, .03)); [R.cyl((x - .040 + j * .026, 1.47, .075), (x - .046 + j * .030, 1.36 + .012 * abs(j - 1.6), .08), .0135, 'plastic', (.66, .16, .03), n=9) for j in range(4)]; R.cyl((x + .05, 1.56, .078), (x + .088, 1.47, .085), .014, 'plastic', (.66, .16, .03), n=9)
    K.bx((.42, 1.75, .09), (.44, .34, .14), 'paint', (1.0, 1.0, .97), .014); K.bx((.42, 1.75, .162), (.20, .06, .003), 'paint', (.03, .35, .12), 0); K.bx((.42, 1.75, .1625), (.06, .20, .003), 'paint', (.03, .35, .12), 0); K.bx((.42, 1.28, .03), (.5, .4, .004), 'cloth', (1.15, 1.13, 1.05), 0); [K.bx((.42 + (j % 3) * .015 - .02, 1.42 - j * .033, .033), (.38, .006, .0006), 'plastic', BLACK if j else RED, 0) for j in range(9)]
    [R.cyl((.95, 1.0 + i * .035, .05), (.95, 1.0 + i * .035, .05), .01, 'steel') for i in ()]; R.pipe([(.88 + .07 * math.cos(t), 1.62 + .16 * math.sin(t), .05 + t * .003) for t in (i * pi / 8 for i in range(56))], .010, 'rubber', (1, 3, 1.4), n=7, bend=.01, k=1); [K.bx((.86 + i * .07, 1.36, .06), (.03, .14, .04), 'steel', COPPER, .005) for i in range(2)]
with K.put(X1 - .03, 0, 2.5, -90):                       # logbook desk with the plan of the board above it
    K.bx((0, .98, .30), (1.5, .04, .56), 'paint', PALE, .008, Matrix.Rotation(.12, 3, 'X')); K.bx((0, .48, .24), (1.4, .94, .42), 'paint', NAVY, .010); [K.bx((-.35 + i * .7, .48, .455), (.66, .84, .016), 'paint', MID, .005) for i in range(2)]; K.bx((-.3, 1.03, .28), (.46, .012, .32), 'cloth', (1.2, 1.2, 1.12), .002, Matrix.Rotation(.12, 3, 'X')); [K.bx((-.41 + (j // 9) * .22, 1.0375 - ((j % 9) - 4) * .0036, .28 + ((j % 9) - 4) * .030), (.17, .001, .003), 'plastic', BLACK, 0, Matrix.Rotation(.12, 3, 'X')) for j in range(18)]; K.mug(.45, 1.02, .2, NAVY); R.cyl((-.02, 1.034, .22), (.12, 1.030, .30), .004, 'plastic', RED, n=8)
    K.screen((0, 1.72, .05), (0, 0, 1), 1.3, .72, 'pwr'); R.lamp((-.6, 2.2, .14), (.6, 2.2, .14), (0, -1, 0), .05, on=False); K.bx((0, 2.23, .09), (1.3, .04, .18), 'paint', NAVY, .006)
R.block(X1 - .62, X1, 1.7, 3.3)
for q in (-1, 1):                                        # risers: bundles from the cellar up the wall and over to the bars
    for g in range(3):
        z = 5.0 + g * 1.35; x = q * (-X0 - .03)
        K.bx((x - q * .02, 1.95, z), (.03, 3.9, .62), 'steel', (.6, .63, .66), .003); [K.bx((x - q * .06, .3 + j * .55, z), (.05, .035, .66), 'steel', r=.004) for j in range(7)]
        for i in range(7): c = K.r.choice((WHITE, WHITE, (9, 1.2, .6), (12, 7, .8), (1.2, 2.6, 7))); r = K.r.choice((.024, .03, .036)); zz = z - .25 + i * .083; R.pipe([(x - q * .11, -.02, zz), (x - q * .11, 1.8, zz + K.r.uniform(-.008, .008)), (x - q * .11, 3.42 + .02 * i, zz), (x - q * .8, 3.42 + .02 * i, zz), (x - q * .8, 3.42 + .02 * i, 5.0)][:4 if g else 4], r, 'rubber', c, n=10, bend=.14, k=5)
    K.tray((q * 7.62, 3.36, 4.2), (q * 7.62, 3.36, 8.4), .5, 8, drop=.5)
for q in (-1, 1): K.tray((q * .55, 3.42, .2), (q * .55, 3.42, Z1 - .2), .5, 12, drop=.4)
K.extinguisher(-1.6, .15, .03); K.extinguisher(X1 - .04, .15, 4.0, -90); R.sign('alarm', (2.0, 1.9, .026), (0, 0, 1), w=.42); R.sign('id', (1.25, 1.62, .026), (0, 0, 1), w=.24)
with K.put(4.6, 0, .03, 0):                              # spare fuses, each as big as a bottle, in a rack by the door
    [K.bx((q * 1.3, 1.1, .16), (.04, 2.2, .30), 'steel', r=.004) for q in (-1, 1)]
    for j in range(4):
        y = .25 + j * .55; K.bx((0, y, .16), (2.6, .03, .32), 'steel', r=.004); K.bx((0, y + .05, .315), (2.6, .06, .008), 'paint', YEL, 0)
        for i in range(13):
            if K.r.random() < .15: continue
            x = -1.16 + i * .19; R.lathe((x, y + .016, .15), (0, 1, 0), [(.055, 0), (.055, .05), (.05, .052), (.05, .24), (.055, .242), (.055, .29), (.02, .295), (.02, .32)], 'ceramic', ((1.05, 1.03, .96), (.62, .28, .16), (.45, .58, .55))[j % 3], 18); [R.lathe((x, y + h_, .15), (0, 1, 0), [(.0555, 0), (.058, .002), (.058, .046), (.0555, .048)], 'steel', COPPER, 18, caps=(False, False)) for h_ in (.017, .259)]
R.block(3.25, 5.95, 0, .36)
with K.put(-4.6, 0, .03, 0): [K.cabinet(.9, 2.05, .02, MID, 1, False) for _ in ()]; [(K.bx(((i - 1.5) * .92, 1.05, .22), (.90, 1.9, .42), 'paint', MID, .010), K.bx(((i - 1.5) * .92, 1.05, .436), (.84, 1.82, .016), 'paint', PALE, .006), K.bx(((i - 1.5) * .92 + .34, 1.05, .452), (.03, .16, .018), 'steel', r=.004), [K.keys(((i - 1.5) * .92 - .33, 1.35 + j * .16, .4455), (1, 0, 0), (0, 1, 0), 14, 3, .034, ((.12, .13, .15), (.12, .13, .15), CREAM), .10) for j in range(3)], [K.bx(((i - 1.5) * .92, .30 + j * .03, .446), (.5, .012, .008), 'paint', (.3, .33, .36), 0) for j in range(8)]) for i in range(4)]
R.block(-6.5, -2.7, 0, .48)
for a in ((X0 + .04, .05, .6, X0 + .04, .05, Z1 - 1.2, 1), (X1 - .04, .05, .6, X1 - .04, .05, Z1 - 1.2, -1)): R.lamp(a[:3], a[3:6], (a[6], 0, 0), .02, 'red', False)
for q in (-1, 1):
    for z, n in ((4.03, -1), (6.06, 1)): R.lamp((q * 4.3 - 2.9, 2.6, z), (q * 4.3 + 2.9, 2.6, z), (0, 0, n), .015, 'red', False)
for x, z in ((-2.3, .10), (2.6, .10)): R.lathe((x, 2.95, z), (0, -1, 0), [(.07, -.06), (.07, 0), (.055, .004)], 'paint', DARK, 22); K.bx((x, 2.99, .045), (.06, .06, .11), 'steel', r=.004); R.lathe((x, 2.946, z), (0, -1, 0), [(.048, 0), (.048, .05), (.036, .075), (0, .082)], 'red', n=18); A['beacons'].append([x, 2.86, z])
for n_, x, z, w, t in (('spot2', .9, 7.2, 1.3, 30), ('spot1', -1.0, 2.4, 1.4, 80), ('spot2', 6, 1.6, 1.2, 10), ('spot1', -.3, 5.2, 1.2, 200)): R.sign(n_, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .0022, t)
A['wish'] = ['배전반실', '고압 위험', '차단기 01-20 번호판', '투입 / 차단', '작업 중 투입 금지', '감전 구조 순서', '예비 퓨즈 400A']
A['views'] = [[[0, 1.7, .7], [-1.2, 1.4, 8]], [[-7.2, 1.65, 2.0], [-1, 1.35, 4.4]], [[-2.4, 1.6, 2.75], [-3.2, 1.35, 4.05]], [[2.6, 1.7, 6.6], [-.8, 1.0, 9.6]], [[-3.6, 1.65, 3.4], [-8.4, 1.4, 2.5]], [[1.8, 1.65, 2.9], [5.4, 1.1, .2]]]
if COST: print('SPENT', sum(COST.values()), COST.most_common(22))
bake(R, 'switchgear', os.path.abspath(sys.argv[sys.argv.index('--') + 1]), eyes(X0, X1, 0, Z1, H, avoid=[(q * 4.3 - 3.2, q * 4.3 + 3.2, 3.9, 6.2) for q in (-1, 1)] + [(X0, X1, 9.7, Z1), (-.9, .9, 7.8, 9.2)]))
