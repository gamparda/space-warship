"""Showers and laundry, deck 4: the washing machines are everyone's; behind them two doors, women to the left, men to the right, each with lockers, basins, showers and three toilets."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_more import *
import room_fix as F, room_home as HM
R = Room(48); R.k = .65; A = R.A; X0, X1, D, H, WZ, SZ = -8.7, 8.7, 17., 2.9, 6.2, 15.05; q = random.Random(15); U = lambda a, b: q.uniform(a, b)
LOW, HI, FR, SEA, WOM, MEN, WOODC = (.42, .62, .62), (.86, .86, .80), (.14, .24, .28), (.10, .34, .40), (.62, .26, .20), (.08, .22, .40), (.42, .24, .11)
shell(R, X0, X1, D, H, LOW, HI, FR, 'floortile', (2.6, 2.7, 2.7), (.86, .88, .88), SEA, 1.0, 2.1, split=1.15, top=2.3, ribs=0, hmat='ceramic', lmat='ceramic')
def part(a, b, holes=(), h=H, t=.14, tint=WHITE, lift=0., mat='walltile', block=True, cap=None):
    """a wall that stands free, tiled on both sides"""
    a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)) * t / 2; rot = Matrix((d, Y, n.normalized())).transposed(); g = lambda p: (p.x, p.z)
    R.wall(g(a + n), g(b + n), lift, h, mat, tint, holes); R.wall(g(b - n), g(a - n), lift, h, mat, tint, [(L - y, L - x, l, u) for x, y, l, u in holes])
    for p in (a, b): R.box(p + Y * (h + lift) / 2, (.02, h - lift, t + .012), 'steel', r=.003, rot=rot, seg=1)
    if h < H - .05: R.box(a + d * L / 2 + Y * h, (L + .02, .025, t + .02), 'steel', cap or WHITE, .004, rot)
    cuts = [0] + [e for x in sorted(holes) for e in x[:2]] + [L]
    for s, e in zip(cuts[::2], cuts[1::2]):
        c = a + d * (s + e) / 2
        if not lift: R.box(c + Y * .05, (e - s, .10, t + .03), 'stone', (.9, .9, .9), .008, rot)
        if block: w = V((abs(d.x) * (e - s) / 2 + abs(n.x), 0, abs(d.z) * (e - s) / 2 + abs(n.z))); R.block(c.x - w.x, c.x + w.x, c.z - w.z, c.z + w.z)
    for x, y, l, u in holes:
        for s in (x, y): R.box(a + d * s + Y * u / 2, (.05, u, t + .06), 'paint', FR, .008, rot)
        R.box(a + d * (x + y) / 2 + Y * u, (y - x + .05, .06, t + .06), 'paint', FR, .008, rot)
DX = 6.2
part((X0, WZ), (X1, WZ), [(-DX - .5 - X0, (-DX + .5) - X0, 0, 2.1), (DX - .5 - X0, DX + .5 - X0, 0, 2.1)], tint=(.80, .95, .95)); part((0, WZ + .07), (0, D), tint=(.86, .95, .94))
# ---------------------------------------------------------------- the shared front: machines two high along the near wall
def machine(x, y, z, yaw, dry=False, open_=False, run_=False):
    with put(R, at(x, y, z, yaw)):
        w, h, d = .70, .90, .74; R.box((0, h / 2, -d / 2), (w - .01, h - .01, d), 'paint', (.90, .90, .88), .018); R.box((0, h - .085, .004), (w - .04, .13, .012), 'plastic', (.10, .11, .12), .004); R.screen((.02, h - .085, .0125), Z, .17, .07, 'sys')
        R.lathe((-.21, h - .085, .010), Z, [(.038, 0), (.036, .022), (0, .024)], 'steel', n=18); [box0(R, (.17 + i * .038, h - .085, .012), (.022, .022, .006), 'glow' if run_ and i == 0 else 'plastic', (.55, .56, .55)) for i in range(4)]
        c = V((0, .43, .0)); R.lathe(c, Z, [(.285, -.01), (.285, .012), (.262, .020), (.245, .012), (.245, -.02)], 'steel', n=36, caps=(False, False)); R.lathe(c - Z * .02, -Z, [(.245, 0), (.255, .06), (.255, .42), (.10, .45), (0, .45)], 'steel', (.6, .6, .62), 28, caps=(False, False))
        for k in range(3): a = k * 2.09 + (x % 1) * 4; R.box(c + V((math.cos(a) * .235, math.sin(a) * .235, -.24)), (.05, .05, .34), 'steel', r=.01, rot=Matrix.Rotation(a, 3, 'Z'), seg=1)
        if run_ or q.random() < .4: [R.box(c + V((U(-.09, .09), -.14 + U(0, .10), -.10 - i * .05)), (.24, .09, .17), 'cloth', q.choice(((.8, .8, .78), (.10, .25, .38), (.55, .16, .08), (.25, .36, .22))), .036, Matrix.Rotation(U(-.6, .6), 3, 'Z'), 3) for i in range(5)]
        if open_: m = at(-.27, 0, .01, -112) @ Matrix.Translation((.27, 0, 0))
        else: m = Matrix.Identity(4)
        with put(R, m): R.lathe(c + Z * .012, Z, [(.20, .010), (.225, 0), (.262, .004), (.262, .030), (.225, .040), (.20, .034)], 'steel', n=36, caps=(False, False)); R.lathe(c + Z * .03, -Z, [(.20, 0), (.17, .06), (.10, .10), (0, .11)], 'mirror', (.10, .13, .15), 28, caps=(False, False)); R.box(c + V((.235, 0, .052)), (.03, .13, .022), 'plastic', DARK, .006)
        R.box((0, .06, .002), (w - .06, .09, .008), 'plastic', (.70, .70, .68), .002)
for i in range(9):
    x = 1.55 + i * .755; machine(x, .10, .80, 0, False, i == 3, i in (0, 4, 5)); machine(x, 1.04, .80, 0, True, i == 6, i in (1, 7)); [R.pipe([(x + s * .1, 1.96, .18), (x + s * .1, 2.42, .18)], .012, 'rubber' if s > 0 else 'steel', n=8) for s in (-1, 1)]
R.box((4.57, .05, .42), (6.9, .10, .76), 'stone', (.9, .9, .9), .01); R.box((4.57, 1.02, .42), (6.86, .03, .70), 'steel', r=.004); R.block(1.1, 8.05, 0, .86); run(R, [(1.2, 2.42, .16), (8.5, 2.42, .16)], .035, (.10, .30, .55), 'paint', 1.2, 14); run(R, [(1.2, 2.55, .16), (8.5, 2.55, .16)], .035, (.60, .14, .06), 'paint', 1.2, 14)
# folding tables with linen, baskets on wheels
for x in (-2.2, 2.6):
    table(R, x, 3.4, 2.9, 1.0, .92, 'plastic', WOODC, FR)
    for i in range(7): t = q.choice(((.95, .94, .90), (.95, .94, .90), (.62, .80, .82), (.80, .52, .42), (.20, .32, .42))); folded(R, (x - 1.2 + i * .38, .92, 3.4 + U(-.22, .22)), U(-9, 9), t, .32, .25, q.randint(3, 9), .018)
def basket(x, z, yaw, full=True):
    with put(R, at(x, 0, z, yaw)):
        for s in (-1, 1):
            R.box((s * .34, .52, 0), (.02, .56, .50), 'cloth', (.86, .80, .66), .006); R.box((0, .52, s * .25), (.68, .56, .02), 'cloth', (.86, .80, .66), .006); [R.cyl((s * .35, .10, e * .26), (s * .35, .86, e * .26), .012, 'steel', n=8) for e in (-1, 1)]; [R.lathe((s * .33 - .012, .05, e * .24), X, [(.035, 0), (.05, .004), (.05, .02), (.035, .024)], 'rubber', n=14) for e in (-1, 1)]
        R.box((0, .25, 0), (.68, .02, .50), 'plastic', WOODC, .003); R.pipe([(-.35, .82, -.26), (.35, .82, -.26), (.35, .82, .26), (-.35, .82, .26), (-.35, .82, -.26)], .013, 'steel', n=8, bend=.03)
        if full: [R.box((U(-.18, .18), .66 + U(0, .16), U(-.10, .10)), (.34, .12, .24), 'cloth', q.choice(((.90, .90, .86), (.12, .26, .36), (.50, .18, .10), (.62, .80, .82))), .05, Matrix.Rotation(U(-.7, .7), 3, 'Y') @ Matrix.Rotation(U(-.4, .4), 3, 'Z'), 3) for _ in range(7)]
    A['posts'].append([x, z, .4])
basket(.2, 4.9, 15); basket(5.2, 2.0, -30); basket(-4.6, 2.3, 60, False)
# left: ironing, mending, soap shelves; right: the drying rail with uniforms
with put(R, at(-3.4, 0, 1.0, 0)):
    R.loft([[(x, .88 + e, z) for x, z in ((-.62, -.19), (.45, -.19), (.66, -.10), (.74, 0), (.66, .10), (.45, .19), (-.62, .19))] for e in (0, .035)], 'cloth', (.62, .80, .82)); [R.cyl((-.42 * s, .88, s * .10), (.42 * s, .02, s * .10), .014, 'steel', n=10) for s in (-1, 1)]; R.loft([[(-.42 + x * k, y, z * k) for x, z in ((-.11, -.05), (.04, -.055), (.13, 0), (.04, .055), (-.11, .05))] for y, k in ((.916, 1), (.945, .95), (.965, .6))], 'steel'); R.pipe([(-.50, .955, 0), (-.50, 1.02, 0), (-.36, 1.02, 0), (-.36, .955, 0)], .014, 'plastic', SEA, n=10, bend=.03)
R.block(-4.1, -2.6, .8, 1.2); jacket_ = [HM.jacket(R, (-5.0 + i * .30, 1.9, .10), (.1 * (i % 3 - 1), 0, 1), ((.10, .22, .30), (.55, .30, .06), (.62, .62, .58))[i % 3], seed=i) for i in range(5)]; R.cyl((-5.3, 1.94, .10), (-3.4, 1.94, .10), .012, 'steel', n=10)
for y in (.5, .95, 1.4, 1.85):
    R.box((-7.2, y, .22), (2.6, .03, .38), 'plastic', WOODC, .005); x = -8.4
    while x < -6.1:
        k = q.random()
        if k < .45: F.bottle(R, x, y + .015, .22, U(.2, .28), .045, q.choice(((.10, .34, .55), (.80, .80, .74), (.60, .20, .08), (.15, .42, .26)))); x += .12
        elif k < .75: R.box((x + .07, y + .13, .22), (.17, .23, .13), 'cloth', q.choice(((.10, .30, .52), (.70, .42, .05), (.75, .75, .72))), .004, seg=1); x += .21
        else: folded(R, (x + .13, y + .015, .22), 0, q.choice(((.95, .94, .90), (.62, .80, .82))), .27, .24, q.randint(3, 7), .02); x += .34
for x in (-8.5, -7.2, -5.9): R.box((x, 1.0, .22), (.03, 2.0, .38), 'paint', FR, .004)
R.block(-8.55, -5.85, .02, .42)
for z in (2.3, 4.3): R.pipe([(X1 - .9, 0, z), (X1 - .9, 1.95, z)], .02, 'steel', n=12)
R.cyl((X1 - .9, 1.95, 2.2), (X1 - .9, 1.95, 4.4), .016, 'steel', n=12); [HM.jacket(R, (X1 - .9, 1.91, 2.4 + i * .23), (1, 0, .12 * (i % 3 - 1)), ((.10, .22, .30), (.10, .22, .30), (.55, .30, .06), (.62, .62, .58))[i % 4], seed=20 + i) for i in range(9)]; R.block(X1 - 1.15, X1 - .6, 2.2, 4.4)
with put(R, at(X0 + .02, 0, 3.6, 90)):                     # a wide sink for things too dirty for the machines
    F.bowl(R, 0, -.8, .8, .62, .90, 'steel', (.85, .85, .86), .42, .21, .32); R.box((0, .44, .33), (1.5, .84, .50), 'paint', SEA, .012); [R.box((s * .38, .46, .59), (.70, .70, .02), 'paint', (.55, .72, .72), .006) for s in (-1, 1)]
R.block(X0, X0 + .68, 2.8, 4.4); F.bucket(R, X0 + .5, 0, 5.1); F.bench(R, -2.3, WZ - .42, 2.2, 0, WOODC); R.block(-3.4, -1.2, WZ - .62, WZ - .2)
# ---------------------------------------------------------------- the two wash sides, mirrored but not the same
def side(s, col, soft, tag):
    X = lambda x: s * x; pre = 'W' if s < 0 else 'M'; F.cabin_leaf(R, pre + 'Door', X(DX) - .49, X(DX) + .49, WZ, .01, 2.07, col, None, None); R.box((X(DX), 1.58, WZ - .0145), (.30, .30, .004), 'paint', soft, .001)
    part((X(4.2), 8.05), (X(8.0), 8.05), tint=soft) if s > 0 else part((X(8.0), 8.05), (X(4.2), 8.05), tint=soft)          # so that nobody looks in from the door
    for i in range(12):                                    # lockers along the outer wall
        z = 8.7 + i * .48; HM.locker(R, X(8.68), 0, z, -90 * s, .47, 1.9, .5, col, i + (0 if s < 0 else 40), 2)
    R.block(min(X(8.18), X(8.7)), max(X(8.18), X(8.7)), 8.44, 14.24)
    for z in (9.7, 12.6): F.bench(R, X(7.15), z, 2.3, 90, WOODC); R.block(X(7.15) - .2, X(7.15) + .2, z - 1.15, z + 1.15)
    F.folded(R, (X(7.15), .455, 9.1), 12, soft); HM.boots(R, (X(7.35), 0, 10.4), -90 * s); F.folded(R, (X(7.15), .455, 12.9), -20, (.95, .94, .90))
    with put(R, at(X(.075), 0, 10.4, 90 * s)):             # three basins under one long mirror
        w = 1.05
        for i in range(3): xc = (i - 1) * w; F.bowl(R, xc, xc - w / 2, xc + w / 2, .56, .86, 'stone', (2.3, 2.2, 2.1), .255, .175, .30, 'cross' if s < 0 else 'neck', BRASS if s < 0 else WHITE)
        R.box((0, .80, .555), (3 * w, .09, .03), 'stone', (2.3, 2.2, 2.1), .008); R.box((0, .40, .28), (3 * w - .1, .70, .46), 'plastic', WOODC if s < 0 else FR, .01); [R.box(((i - 1) * w + e * .25, .40, .52), (.48, .66, .02), 'plastic', tuple(v * U(.9, 1.1) for v in (WOODC if s < 0 else SEA)), .005) for i in range(3) for e in (-1, 1)]
        R.box((0, 1.55, .015), (3 * w, 1.0, .02), 'steel', BRASS if s < 0 else WHITE, .004); box0(R, (0, 1.55, .027), (3 * w - .05, .95, .004), 'mirror', (.92, .94, .94)); R.lamp((-1.4, 2.12, .10), (1.4, 2.12, .10), (0, -.6, 1), .06)
        for i in range(4): F.bottle(R, -1.35 + i * .9, .86, .12, .17, .032, soft, DARK, True)
        F.dryer(R, 1.95, 1.35, .0); F.dryer(R, 2.35, 1.35, .0); F.towels_box(R, -1.95, 1.4, 0)
    R.block(min(X(.07), X(.66)), max(X(.07), X(.66)), 8.8, 12.0); F.bin_(R, X(.35), 12.5 if s > 0 else 8.45)
    with put(R, at(X(.075), 0, 13.6, 90 * s)):             # towels on shelves
        [R.box((0, y, .20), (1.4, .03, .38), 'plastic', WOODC, .005) for y in (.35, .75, 1.15, 1.55)]; [R.box((e * .7, .85, .20), (.03, 1.7, .38), 'paint', FR, .004) for e in (-1, 1)]; [F.rolled(R, (-.58 + i * .145, y + .068, .36), (.95, .94, .90) if (i + j) % 5 else soft) for j, y in enumerate((.35, .75, 1.15)) for i in range(9)]
    R.block(min(X(.07), X(.48)), max(X(.07), X(.48)), 12.88, 14.32)
    # showers: five, and three toilets, along the back wall
    W = 1.04; edge = [.07 + i * W for i in range(6)] + [.07 + 5 * W + (i + 1) * (8.7 - .07 - 5 * W) / 3 for i in range(3)]
    for i in range(1, 8): part((X(edge[i]), SZ), (X(edge[i]), D - .01), (), 2.1, .05, soft, .0 if i <= 5 else .14, 'walltile' if i <= 5 else 'plastic')
    for i in range(5):
        a, b = sorted((X(edge[i]), X(edge[i + 1]))); c = (a + b) / 2; R.box((c, .03, SZ + .03), (b - a - .05, .06, .08), 'stone', (1.4, 1.4, 1.4), .012); F.drain(R, c, 16.2, .001); y = 2.12
        R.pipe([(c, 1.15, D - .045), (c, y, D - .045), (c, y + .10, D - .15), (c, y + .06, D - .38)], .011, 'steel', BRASS if s < 0 else WHITE, n=12, bend=.07); R.lathe((c, y + .05, D - .38), (0, -1, -.15), [(.014, 0), (.03, .02), (.095, .035), (.10, .045), (.095, .05), (0, .05)], 'steel', BRASS if s < 0 else WHITE, 28); R.box((c, 1.12, D - .045), (.24, .05, .05), 'steel', BRASS if s < 0 else WHITE, .012); [R.lathe((c + e * .12, 1.12, D - .045), (e, 0, 0), [(.024, 0), (.026, .03), (.02, .05), (0, .052)], 'steel', (1, .75, .7) if e < 0 else WHITE, 18) for e in (-1, 1)]
        R.box((c + .30, 1.25, D - .075), (.26, .012, .11), 'steel', r=.003); F.bottle(R, c + .24, 1.256, D - .08, .17, .028, soft); F.bottle(R, c + .34, 1.256, D - .08, .14, .026, (.15, .42, .36), WHITE)
        R.cyl((a + .03, 2.02, SZ + .02), (b - .03, 2.02, SZ + .02), .012, 'steel', n=10); g = (.92, .30, .95, .28, .9)[i] if s < 0 else (.3, .93, .28, .9, .9)[i]; HM.curtain(R, (a + .04, SZ + .02), (a + .04 + (b - a - .08) * g, SZ + .02), .12, 1.98, soft, n=9 if g > .5 else 6); R.lamp((c - .16, H - .006, 16.1), (c + .16, H - .006, 16.1), (0, -1, 0), .14)
        if g < .5: F.hung(R, (b - .03, 1.55, SZ + .7), (-1, 0, 0), (.95, .94, .90), .3, .6, i)
        else: R.block(a, b, SZ - .02, SZ + .06, .03)
    for i in range(3):
        a, b = sorted((X(edge[5 + i]), X(edge[6 + i]))); a += .025; b -= .025; c = (a + b) / 2; m = .2
        for u, v in ((a, a + m), (b - m, b)): R.box(((u + v) / 2, 1.12, SZ), (v - u, 1.96, .026), 'paint', col, .004); R.block(u, v, SZ - .02, SZ + .02)
        F.cabin_leaf(R, '%sStall%d' % (pre, i), a + m, b - m, SZ, .14, 2.08, col, 'n%d' % (i + 1), 'busy' if i == 1 and s > 0 else 'free', BRASS if s < 0 else WHITE); F.toilet(R, c, D - .03, 180, i == 0, soft, 'stone'); F.roll(R, (b - .005, .74, D - .65), (-1, 0, 0)); R.lamp((c - .2, H - .006, 16.1), (c + .2, H - .006, 16.1), (0, -1, 0), .12); R.block(c - .22, c + .22, D - .72, D)
    for x, z in ((3.6, 9.3), (3.6, 12.), (2.4, 14.4), (6.2, 14.4)): F.drain(R, X(x), z, .001)
    for z in (9.0, 11.2, 13.4): R.lamp((X(1.6), H - .006, z), (X(3.4), H - .006, z), (0, -1, 0), .18); R.lamp((X(5.6), H - .006, z), (X(7.4), H - .006, z), (0, -1, 0), .18)
    R.lamp((X(5.4), H - .006, 7.1), (X(7.), H - .006, 7.1), (0, -1, 0), .16)
    # middle: a slatted seat with hooks above, towels hanging to dry
    F.bench(R, X(3.9), 11.2, 2.6, 90, WOODC); R.block(X(3.9) - .2, X(3.9) + .2, 9.9, 12.5); [R.pipe([(X(3.9), 0, z), (X(3.9), 1.72, z)], .02, 'steel', n=12) for z in (9.95, 12.45)]; R.cyl((X(3.9), 1.72, 9.9), (X(3.9), 1.72, 12.5), .018, 'steel', n=12)
    for i in range(5): F.hung(R, (X(3.9) + .022, 1.66, 10.25 + i * .46), (1, 0, 0), (soft, (.95, .94, .90), (.62, .80, .82))[i % 3], .36, .72, i + 9) if i != 2 else None
    for x in (2.2, 5.6): R.box((X(x), .010, 14.5), (.9, .02, .55), 'cloth', soft, .008)
side(-1, WOM, (.92, .76, .66), 'w'); side(1, MEN, (.60, .74, .82), 'm')
for x in (-6, 0, 6): R.lamp((x - .9, H - .006, 2.2), (x + .9, H - .006, 2.2), (0, -1, 0), .20); R.lamp((x - .9, H - .006, 4.6), (x + .9, H - .006, 4.6), (0, -1, 0), .20)
extinguisher(R, (-.85, .5, .03), Z); jbox(R, (.86, 1.7, .03), Z, .18, .26, .1); [F.drain(R, x, 2.0, .001) for x in (-1, 4.6)]
A['wish'] = ['세탁실', '여자 샤워실', '남자 샤워실', '세제는 한 컵만', '건조 끝난 옷은 바로 꺼내기']
A['views'] = [[[0, 1.62, .5], [0, 1.1, 5]], [[-.6, 1.62, 4.4], [5.0, 1.0, .5]], [[-5.6, 1.62, 5.4], [-5.6, 1.1, .3]], [[-3.0, 1.62, 8.7], [-3.4, 1.0, 16]], [[-5.4, 1.62, 13.4], [-.3, 1.2, 9.8]], [[5.2, 1.62, 8.8], [6.6, .9, 15.5]], [[-3.7, 1.6, 14.0], [-3.7, 1.0, 17]]]
finish(R, 'laundry', [(X0 + .8, X1 - 1.3, 1.1, 5.4, 0, 24)] + [(min(s * 1., s * 7.9), max(s * 1., s * 7.9), a, b, 0, n) for s in (-1, 1) for a, b, n in ((6.5, 7.7, 5), (8.4, 14.8, 24), (15.3, 16.3, 14))], [(0, 1.6, -.05)])
