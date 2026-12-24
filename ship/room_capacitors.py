"""Capacitor room, deck 3: black and white, four towers of capacitors in a dry well, blue light crawling over them, one catwalk between.   bash room_run.sh capacitors"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from power_parts import *
R = Room(51); A = R.A; COST = spent(R) if os.environ.get('SPENT') else None; K = P(R, 17); X0, X1, Z1, H, DEEP = -8.4, 8.4, 10.8, 4.5, 1.6; INK, BONE, STEELB = (.045, .05, .06), (.86, .87, .85), (.20, .25, .31); ZA, ZB, CW = 2.2, 9.5, .95
# ------------------------------------------------------------------ shell. the well takes the room from ZA to ZB; walks along the door wall, the far wall and between
for z0, z1 in ((0, ZA), (ZB, Z1)): R.deck(X0, X1, z0, z1, 0, 'rubber', tint=(2.2, 2.4, 2.7)); R.floor(X0, X1, z0, z1)
R.deck(X0, X1, ZA, ZB, -DEEP, 'ceramic', tint=(.10, .12, .15)); R.deck(X0, X1, 0, Z1, H, 'paint', up=False, tint=(.10, .115, .14)); W_ = [(X0, 0), (X1, 0), (X1, Z1), (X0, Z1)]
R.wall((X0, ZA), (X1, ZA), -DEEP, 0, 'ceramic', (.14, .17, .21)); R.wall((X1, ZB), (X0, ZB), -DEEP, 0, 'ceramic', (.14, .17, .21)); R.wall((X1, ZA), (X1, ZB), -DEEP, 0, 'ceramic', (.14, .17, .21)); R.wall((X0, ZB), (X0, ZA), -DEEP, 0, 'ceramic', (.14, .17, .21))
for i in range(4): K.lining(W_[i], W_[(i + 1) % 4], ((0, .12, 'steel', WHITE, .02), (.12, 1.3, 'ceramic', STEELB, .03), (1.31, 1.37, 'steel', WHITE, .034), (1.38, 2.9, 'ceramic', BONE, .03), (2.91, H - .02, 'panel', (.30, .34, .40), .02)), [(-X0 - .78, -X0 + .78, 0, 2.32)] if i == 0 else (), step=1.4)
K.door(1.4, 2.2, STEELB, YEL)
for z in (ZA, ZB): s_ = 1 if z == ZA else -1; K.bx((0, .006, z - s_ * .05), (X1 - X0, .03, .12), 'steel', r=.004); K.hazard((0, .001, z - s_ * .22), (1, 0, 0), (0, 0, -1), X1 - X0 - .1, .14)
K.railing([(X0 + .1, ZA - .06), (-CW - .02, ZA - .06)], 1.05, 0, BONE); K.railing([(CW + .02, ZA - .06), (X1 - .1, ZA - .06)], 1.05, 0, BONE); K.railing([(X0 + .1, ZB + .06), (-CW - .02, ZB + .06)], 1.05, 0, BONE); K.railing([(CW + .02, ZB + .06), (X1 - .1, ZB + .06)], 1.05, 0, BONE)
for a in ((X0, -CW, ZA - .06), (CW, X1, ZA - .06), (X0, -CW, ZB + .06), (CW, X1, ZB + .06)): R.block(a[0], a[1], a[2], a[2])
K.grate(-CW, CW, ZA, ZB, 0.); R.floor(-CW, CW, ZA, ZB); [R.block(q * CW, q * CW, ZA, ZB) for q in (-1, 1)]; [K.railing([(q * (CW - .03), ZA), (q * (CW - .03), ZB)], 1.05, 0, BONE, 1.2) for q in (-1, 1)]; [K.bx((q * (CW - .06), -.13, (ZA + ZB) / 2), (.08, .20, ZB - ZA), 'paint', STEELB, .008) for q in (-1, 1)]
for z in (ZA + 1.2, (ZA + ZB) / 2, ZB - 1.2): K.bx((0, -.18, z), (2 * CW - .1, .10, .08), 'paint', STEELB, .006); [(R.cyl((q * .8, -DEEP, z), (q * .8, -.2, z), .05, 'steel', n=14), R.lathe((q * .8, -DEEP, z), (0, 1, 0), [(.13, 0), (.13, .02), (.05, .03)], 'steel', n=18)) for q in (-1, 1)]
for z in (1.05, 10.1):
    for x in (-6.8, -4.1, -1.35, 1.35, 4.1, 6.8): R.lamp((x - .95, H - .16, z), (x + .95, H - .16, z), (0, -1, 0), .22); K.bx((x, H - .08, z), (2.0, .13, .12), 'paint', INK, .006)
for q in (-1, 1): R.lamp((q * .55, H - .16, 3.0), (q * .55, H - .16, 8.7), (0, -1, 0), .12); K.bx((q * .55, H - .08, 5.85), (.10, .13, 5.8), 'paint', INK, .006)
for z in (3.6, 5.85, 8.1): K.bx((0, H - .17, z), (X1 - X0, .30, .20), 'paint', STEELB, .012)
for q in (-1, 1): R.lamp((q * 8.36, -.9, ZA + .3), (q * 8.36, -.9, ZB - .3), (-q, 0, 0), .10, 'glow'); R.lamp((q * 8.36, .06, .4), (q * 8.36, .06, 2.0), (-q, 0, 0), .02, 'red', False)
R.lamp((X0 + .5, -.25, ZA + .012), (-1.2, -.25, ZA + .012), (0, 0, 1), .025, 'red', False); R.lamp((1.2, -.25, ZA + .012), (X1 - .5, -.25, ZA + .012), (0, 0, 1), .025, 'red', False); R.lamp((X0 + .4, 2.86, .045), (-1.0, 2.86, .045), (0, 0, 1), .02, 'red', False); R.lamp((1.0, 2.86, .045), (X1 - .4, 2.86, .045), (0, 0, 1), .02, 'red', False); R.lamp((X1 - .4, 2.86, Z1 - .045), (X0 + .4, 2.86, Z1 - .045), (0, 0, -1), .02, 'red', False)
# ------------------------------------------------------------------ a tower: four storeys of cans on frames of glass fibre, rings against the corona
def arc(a, b, n=11, amp=.09, r=.007, fork=True):
    a, b = V(a), V(b); d = b - a; L = d.length; u = d.orthogonal().normalized(); w = d.normalized().cross(u); p = [a + d * i / n + (u * K.r.uniform(-1, 1) + w * K.r.uniform(-1, 1)) * L * amp * (0 < i < n) for i in range(n + 1)]
    R.pipe(p, r, 'glow', WHITE, n=5, bend=.001, k=1)
    if fork: i = K.r.randrange(3, n - 3); arc(p[i], p[i] + (b - p[i]) * .5 + (u * K.r.uniform(-1, 1) + w * K.r.uniform(-1, 1)) * L * .25, 6, .12, r * .6, False)
def ring(c, r, t, n=40):
    c = V(c); R.loft([[c + V((math.cos(a), 0, math.sin(a))) * (r + t * math.cos(b)) + V((0, t * math.sin(b), 0)) for b in (-j * pi / 7 for j in range(14))] for a in (i * 2 * pi / n for i in range(n + 1))], 'steel', (1.0, 1.02, 1.05), caps=(False, False))
W2, D2 = 1.25, .72; FL = [-.55, .55, 1.65, 2.75]
def tower(dead=False):
    for x in (-W2, W2):
        for z in (-D2, D2): R.lathe((x, -DEEP, z), (0, 1, 0), [(.20, 0), (.20, .05), (.12, .07)], 'steel', n=20); K.insulator((x, -DEEP + .06, z), h=.80, r=.13, k=7, tint=(.36, .13, .07))
    for l, y in enumerate(FL):
        for z in (-D2, D2): K.bx((0, y - .10, z), (2 * W2 + .30, .12, .09), 'paint', (.62, .50, .18), .010)
        for x in (-W2, 0, W2): K.bx((x, y - .11, 0), (.09, .10, 2 * D2), 'paint', (.62, .50, .18), .010)
        if l < 3: [K.insulator((x, y - .04, z), h=.98, r=.07, k=8, tint=(.36, .13, .07), n=14) for x in (-W2, W2) for z in (-D2, D2)]
        for i in range(4):                               # cans: enamelled boxes with two bushings each
            for z in (-.36, .36):
                x = -.82 + i * .547; burnt = dead and l == 1 and i == 1 and z > 0; c = (.10, .08, .07) if burnt else BONE; K.bx((x, y + .27, z), (.40, .58, .46), 'ceramic', c, .022); K.bx((x, y - .03, z), (.44, .03, .50), 'steel', r=.004)
                for q in (-1, 1): K.bx((x + q * .205, y + .28, z), (.014, .44, .05), 'ceramic', c, .003); K.insulator((x + q * .11, y + .56, z), h=.15, r=.042, k=2, tint=(.36, .13, .07), n=10)
                f = 1 if z > 0 else -1; K.bx((x, y + .36, z + f * .2315), (.22, .12, .003), 'plastic', YEL if not burnt else (.2, .1, .03), 0); K.bx((x, y + .385, z + f * .2335), (.15, .014, .001), 'plastic', BLACK, 0); K.bx((x, y + .345, z + f * .2335), (.11, .010, .001), 'plastic', BLACK, 0); K.pilot((x, y + .12, z + f * .23), (0, 0, f), 'plastic' if burnt else 'red' if (i + l) % 7 == 0 else 'glow', (.1, .02, .02), .013)
        for z in (-.36, .36): K.bx((0, y + .735, z), (2.2, .012, .06), 'steel', COPPER, .002); [K.bx((-.82 + i * .547 + q * .11, y + .725, z), (.05, .03, .05), 'steel', COPPER, .003) for i in range(4) for q in (-1, 1)]
        if l < 3: s_ = 1 if l % 2 else -1; R.pipe([(s_ * 1.08, y + .735, .36), (s_ * 1.52, y + .735, .36), (s_ * 1.52, y + 1.05, .36), (s_ * 1.08, y + 1.02, .36)], .022, 'steel', COPPER, n=10, bend=.10)
    Y = FL[3] + .86; [ring((q * .75, Y, 0), .36, .055) for q in (-1, 1)]; [R.cyl((q * .75, Y - .13, 0), (q * .75, Y + .22, 0), .03, 'steel', n=12) for q in (-1, 1)]; [K.bx((q * .75, Y, 0), (.72, .02, .03), 'steel', r=.003) for q in (-1, 1)]; [K.insulator((q * .75, Y + .20, 0), h=.50, r=.09, k=6, tint=(.36, .13, .07)) for q in (-1, 1)]
    for y in (FL[0] - .1, FL[3] - .1): R.pipe([(-W2 - .28, y, -D2 - .2), (W2 + .28, y, -D2 - .2), (W2 + .28, y, D2 + .2), (-W2 - .28, y, D2 + .2), (-W2 - .28, y, -D2 - .2)], .05, 'steel', (1.0, 1.02, 1.05), n=14, bend=.22, k=8)
TW = [(-3.0, 4.0), (-3.0, 7.7), (3.0, 4.0), (3.0, 7.7), (-6.6, 5.85), (6.6, 5.85)]
for i, (x, z) in enumerate(TW):
    with K.put(x, 0, z, 90 if i > 3 else 0): tower(i == 0)
    R.block(x - 1.6, x + 1.6, z - 1.0, z + 1.0) if i < 4 else R.block(x - 1.0, x + 1.0, z - 1.6, z + 1.6)
arc((-1.95, FL[2] + .74, 4.36), (-1.95, FL[2] + .78, 7.34), 16, .05, .009); arc((-2.25, FL[3] + .86, 4.35), (-2.25, FL[3] + .86, 7.35), 15, .06, .008); arc((1.95, FL[1] + .74, 4.36), (2.1, FL[1] + .74, 7.34), 15, .06, .009); arc((3.75, FL[3] + .9, 4.3), (6.6, FL[3] + .86, 5.2), 14, .06, .007); arc((-3.75, FL[3] + .9, 7.4), (-6.6, FL[3] + .86, 6.6), 14, .06, .007); arc((-4.5, FL[0] - .1, 4.6), (-5.6, -DEEP + .02, 4.9), 9, .10, .008); arc((4.5, FL[0] - .1, 7.0), (5.3, -DEEP + .02, 6.4), 9, .10, .008)
for q in (-1, 1):                                        # tubes that gather the charge under the beams
    for z in (4.0, 7.7): R.cyl((q * 1.9, H - .36 if 0 else 4.33, z), (q * 4.1, 4.33, z), .05, 'steel', COPPER, n=16)
    R.pipe([(q * 3.0, 4.33, 4.0), (q * 3.0, 4.33, 7.7)], .05, 'steel', COPPER, n=16); R.pipe([(q * 3.0, 4.33, 5.85), (q * 8.38, 4.33, 5.85)], .05, 'steel', COPPER, n=16)
# ------------------------------------------------------------------ along the door wall: control desk behind glass posts, discharge rods, suits
with K.put(-4.6, 0, .05, 0):
    [K.cabinet(1.1, 2.2, .02, STEELB, 1, False) for _ in ()]
    for i in range(3):
        x = -1.2 + i * 1.2; K.bx((x, 1.05, .24), (1.17, 2.1, .46), 'ceramic', BONE, .016); K.bx((x, .55, .474), (1.06, .86, .014), 'ceramic', STEELB, .006); K.bx((x, 1.52, .474), (1.06, .92, .014), 'plastic', INK, .006); [K.gauge((x - .33 + j * .33, 1.76, .481), (0, 0, 1), .115, (.92, .88, .1, .94, .9, .93, .9, .3, .91)[i * 3 + j], (.8, .82, .85)) for j in range(3)]; K.toggles((x - .36, 1.42, .481), (1, 0, 0), (0, 1, 0), 10, .08); [K.pilot((x - .36 + j * .08, 1.52, .481), (0, 0, 1), 'glow' if j != 4 + i else 'red', WHITE, .012) for j in range(10)]; K.bx((x, 1.20, .484), (.86, .10, .004), 'plastic', (.10, .12, .15), 0); K.keys((x - .40, 1.165, .485), (1, 0, 0), (0, 1, 0), 22, 2, .036, (BONE, STEELB), .15); [K.bx((x, .26 + j * .03, .482), (.7, .012, .008), 'plastic', INK, 0) for j in range(8)]; R.sign('stripes', (x, .90, .4815), (0, 0, 1), w=.95)
R.block(-6.45, -2.75, 0, .56)
with K.put(3.3, 0, .05, 0):                              # discharge rods: one touches a tower with these before touching it with a hand
    K.bx((0, 1.55, .012), (2.2, 1.5, .024), 'plastic', INK, .006); [K.bx((0, y, .05), (2.1, .05, .07), 'steel', r=.005) for y in (1.12, 2.02)]
    for i in range(4): x = -.8 + i * .32; R.cyl((x, .86, .085), (x, 2.20, .085), .018, 'plastic', YEL, n=14); R.cyl((x, .80, .085), (x, 1.15, .085), .023, 'rubber', WHITE, n=14); R.lathe((x, 1.22, .085), (0, 1, 0), [(.018, 0), (.055, .006), (.055, .014), (.018, .02)], 'plastic', RED, 20, caps=(False, False)); R.pipe([(x, 2.18, .085), (x, 2.30, .085), (x + .08, 2.36, .085), (x + .13, 2.28, .085), (x + .10, 2.2, .085)], .011, 'steel', COPPER, n=10, bend=.05); R.pipe([(x, 2.14, .10), (x + .06, 1.7, .16), (x + .10, .9, .17), (x + .02, .35, .15), (x + .12, .06, .12)], .007, 'steel', COPPER, n=7, bend=.2)
    K.bx((-.1, .05, .12), (2.2, .012, .05), 'steel', COPPER, .002); K.bx((.72, 1.62, .03), (.52, .74, .004), 'cloth', (1.15, 1.15, 1.1), 0); [K.bx((.72 + (j % 3) * .02 - .02, 1.90 - j * .045, .033), (.38, .009 if j == 0 else .006, .001), 'plastic', RED if j == 0 else BLACK, 0) for j in range(12)]
R.block(2.2, 4.4, 0, .28)
with K.put(6.6, 0, .05, 0):                              # hoods and coats of the people who go in
    K.bx((0, 1.98, .15), (2.0, .04, .30), 'ceramic', BONE, .008); K.bx((0, 1.74, .015), (2.0, .08, .03), 'ceramic', STEELB, .006)
    for i in range(3):
        x = -.62 + i * .62; R.lathe((x, 2.0, .15), (0, 1, 0), [(.13, 0), (.135, .01), (.135, .10), (.12, .20), (.07, .26), (0, .275)], 'plastic', (YEL, BONE, YEL)[i], 26); K.bx((x, 2.09, .275), (.20, .10, .02), 'plastic', (.03, .05, .07), .006); R.cyl((x, 1.74, .03), (x, 1.74, .11), .008, 'steel', n=8)
        L = [[(x + math.cos(t) * w * (1 + .05 * math.sin(7 * t + y * 9 + i)), y, .15 + math.sin(t) * d * (1 + .16 * math.sin(9 * t + y * 4 + i))) for t in (j * pi / 18 for j in range(36))] for y, w, d in ((1.72, .03, .02), (1.69, .10, .05), (1.64, .20, .075), (1.45, .22, .10), (1.1, .24, .11), (.8, .26, .12), (.72, .265, .115))]; R.loft(L, 'cloth', (.62, .64, .66)); [R.pipe([(x + q * .19, 1.60, .15), (x + q * .25, 1.3, .17), (x + q * .24, .98, .19)], .046, 'cloth', (.62, .64, .66), n=10, bend=.1) for q in (-1, 1)]; [K.bx((x, .92 + k_ * .5, .266 - .012 * k_), (.40, .04, .004), 'cloth', YEL, 0) for k_ in (0, 1)]
        [R.loft([[(x + e * .065 + sx * math.cos(t), y, zc + sz * math.sin(t)) for t in (j * pi / 10 for j in range(20))] for y, sx, sz, zc in ((0, .045, .13, .24), (.03, .048, .135, .24), (.07, .043, .11, .23), (.12, .040, .055, .17), (.30, .045, .055, .165), (.302, .030, .04, .165))], 'rubber', (2.5, 2.6, 3)) for e in (-1, 1)]
R.block(5.5, 7.7, 0, .42)
# ------------------------------------------------------------------ far wall: chargers, a repair in progress, a crane on its rail
with K.put(0, 0, Z1 - .05, 180):
    for i in range(6):
        x = (-6.6, -5.2, -3.8, 3.8, 5.2, 6.6)[i]
        with K.put(x, 0, .52): K.cabinet(1.36, 2.3, .5, BONE if i % 2 else (.70, .73, .75), 1, True, INK, 6); K.bx((0, 1.55, .008), (1.0, .5, .010), 'plastic', INK, .003); K.gauge((-.28, 1.55, .013), (0, 0, 1), .15, .9 - .1 * i, (.8, .82, .85)); [R.lamp((.0 + j * .07, 1.38, .016), (.0 + j * .07, 1.38 + .32 * K.r.uniform(.4, 1), .016), (0, 0, 1), .025, 'glow', False, False) for j in range(6)]; R.sign('stripes', (0, .72, .0075), (0, 0, 1), w=1.2)
        [R.pipe([(x + q * .3, 2.3, .28), (x + q * .3, 3.4 + .1 * q, .28), (x + q * .3, 3.4 + .1 * q, .06)], .035, 'rubber', (1.4, 2.4, 5) if q < 0 else (8, 1.2, .6), n=12, bend=.12) for q in (-1, 1)]
    K.bx((0, .88, .34), (3.6, .05, .64), 'steel', r=.006); [K.bx((x, .43, z), (.06, .86, .06), 'steel', r=.004) for x in (-1.7, 1.7) for z in (.08, .60)]; K.bx((0, .24, .34), (3.4, .03, .56), 'steel', r=.004)
    K.bx((-.8, 1.10, .34), (.40, .36, .46), 'ceramic', BONE, .02); [K.insulator((-.8 + q * .11, 1.27, .34), h=.15, r=.042, k=2, tint=(.36, .13, .07), n=10) for q in (-1, 1)]                       # a can cut open, its winding beside it
    R.lathe((-.1, 1.05, .34), (1, 0, 0), [(.05, 0), (.14, .001), (.14, .40), (.05, .401)], 'steel', (.9, .92, .95), 32); [R.lathe((-.1003, 1.05, .34), (-1, 0, 0), [(.055 + i * .014, 0), (.060 + i * .014, .0012)], 'plastic', INK, 28, caps=(False, False)) for i in range(6)]; K.toolbox(.85, .906, .34, 12, YEL); K.spanner(1.35, .906, .4, 70); K.mug(-1.4, .906, .30, STEELB); K.clip(1.5, .906, .28, 80)
    [K.bx((-1.2 + i * .52, .255 + .17, .34), (.40, .32, .46), 'ceramic' if i % 2 else 'cloth', BONE if i % 2 else (.62, .46, .28), .012) for i in range(5)]; R.lamp((-1.5, 1.86, .16), (1.5, 1.86, .16), (0, -1, .1), .07); K.bx((0, 1.92, .11), (3.2, .06, .24), 'ceramic', STEELB, .008); K.screen((0, 2.45, .05), (0, 0, 1), 1.5, .84, 'pwr')
R.block(-7.4, -3.0, Z1 - .62, Z1); R.block(3.0, 7.4, Z1 - .62, Z1); R.block(-1.85, 1.85, Z1 - .75, Z1)
with K.piece('Hoist', (1.55, 4.0, 6), 'runs along z between 2.6 and 9.2'):
    K.bx((1.45, 4.08, 5.85), (.22, .16, .34), 'paint', YEL, .012); R.cyl((1.45, 3.98, 5.72), (1.45, 3.98, 5.98), .07, 'steel', n=18); [R.cyl((1.45 + q * .03, 2.95, 5.85), (1.45 + q * .03, 3.98, 5.85), .005, 'steel', n=6) for q in (-1, 1)]; K.bx((1.45, 2.90, 5.85), (.10, .14, .07), 'paint', YEL, .010); R.pipe([(1.45, 2.84, 5.85), (1.45, 2.76, 5.85), (1.51, 2.70, 5.85), (1.47, 2.63, 5.85), (1.40, 2.68, 5.85)], .014, 'steel', n=10, bend=.05)
K.bx((1.45, 4.22, (ZA + ZB) / 2), (.12, .14, ZB - ZA + .6), 'steel', r=.006)
K.extinguisher(1.4, .15, .05); K.extinguisher(-1.5, .15, .05); R.sign('alarm', (-1.65, 1.95, .035), (0, 0, 1), w=.42); R.sign('id', (1.3, 1.6, .034), (0, 0, 1), w=.24)
for x in (-1.9, 1.9): R.lathe((x, 2.75, .13), (0, -1, 0), [(.07, -.06), (.07, 0), (.055, .004)], 'paint', DARK, 22); K.bx((x, 2.79, .06), (.06, .06, .12), 'steel', r=.004); R.lathe((x, 2.746, .13), (0, -1, 0), [(.048, 0), (.048, .05), (.036, .075), (0, .082)], 'red', n=18); A['beacons'].append([x, 2.66, .13])
for z, y in ((.35, 4.0), (10.45, 4.0)): K.tray((X0 + .1, y, z), (X1 - .1, y, z), .45, 10, drop=.45)
for n_, x, z, w, t in (('spot2', -2, 1.4, 1.2, 30), ('spot1', 4.4, 1.3, 1.3, 80), ('spot2', 2.6, 9.9, .8, 10)): R.sign(n_, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .0022, t)
A['wish'] = ['축전기실', '방전 확인 후 접근', '접지봉 먼저', '충전 중 통로 출입 금지', '축전기 묶음 A-F', '잔류 전압']
A['views'] = [[[0, 1.72, .5], [0, 1.25, 8]], [[-7.4, 1.8, 1.0], [-1.6, 1.1, 6]], [[.3, 1.65, 5.6], [-3.2, 1.35, 4.4]], [[4.6, 1.65, 1.75], [3.4, 1.45, 0]], [[-1.6, 1.65, 1.8], [-5.2, 1.3, 0]], [[1.7, 1.65, 9.75], [-1.4, 1.1, 10.8]]]
if COST: print('SPENT', sum(COST.values()), COST.most_common(22))
bake(R, 'capacitors', os.path.abspath(sys.argv[sys.argv.index('--') + 1]), eyes(X0, X1, 0, Z1, H, avoid=[(x - 1.8, x + 1.8, z - 1.8, z + 1.8) for x, z in TW] + [(X0, X1, 0, .5), (X0, X1, 10.1, Z1)]))
