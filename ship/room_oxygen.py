"""Oxygen plant, deck 2: eight clear columns in which water is split and the breath of the crew rises.   bash room_run.sh oxygen"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_life_parts import *
R = Life(21); rn = R.rn; A = R.A; X0, X1, Z1, H = -8.6, 8.6, 11.4, 4.2; MINT, PALE, LEAF = (.46, .62, .55), (.84, .87, .83), (.11, .30, .10)
A['wish'] = ['산소 발생실', '화기 엄금', '산소 1~8호 기둥', '정비 중 개방 금지']
R.around(X0, X1, Z1, H, [(.10, .88, MINT), (1.0, 2.15, PALE), (2.17, 3.2, PALE), (3.22, H, (.62, .68, .65))], 1.4, 2.2, rail=PURPLE); R.door(1.4, 2.2)
R.deck(X0, X1, 0, Z1, 0, 'rubber', tint=(1.7, 1.9, 1.8)); R.deck(X0, X1, 0, Z1, H, 'panel', up=False); R.floor(X0, X1, 0, Z1)
for x in (-5.75, 0, 5.75): R.beam((x, H - .10, .02), (x, H - .10, Z1 - .02), .24, .20, (.16, .20, .19))
for x in (-5.75, 5.75):
    for z in (.13, Z1 - .13): R.post(x, z, H, .24, .24, (.16, .20, .19))
for x in (-4.3, -1.5, 1.5, 4.3):
    for z in (1.3, 9.4): R.lamp((x - 1.0, H - .006, z), (x + 1.0, H - .006, z), (0, -1, 0), .42)
for a, b, n in (((X0 + .3, .13, .034), (-1.0, .13, .034), (0, 0, 1)), ((1.0, .13, .034), (X1 - .3, .13, .034), (0, 0, 1)), ((X0 + .034, .13, .3), (X0 + .034, .13, Z1 - .3), (1, 0, 0)), ((X1 - .034, .13, .3), (X1 - .034, .13, Z1 - .3), (-1, 0, 0))): R.lamp(a, b, n, .02, 'red', False)

# ------------------------------------------------------------------ the columns, on an oval plinth with a drain round it
PX, PZ, PR, PQ = 0, 5.7, 4.75, 2.05; E = lambda k, y, n=72: [(PX + math.cos(t) * PR * k ** .5 * k ** .5, y, PZ + math.sin(t) * PQ * (k + (k - 1) * .9)) for t in (-i * 2 * pi / n for i in range(n))]
R.loft([E(1.06, 0), E(1.06, .10), E(1.052, .11), E(1.0, .11), E(1.0, .30), E(.992, .312), E(.90, .312)], 'paint', (.60, .66, .63)); R.loft([E(1.001, .14), E(1.003, .142), E(1.003, .20), E(1.001, .202)], 'paint', PURPLE, (False, False))
for i in range(22): t = i * 2 * pi / 22; R.screw((PX + math.cos(t) * PR * .95, .312, PZ + math.sin(t) * PQ * .905), (0, 1, 0), .012)
COL = [(PX + math.cos(t) * 3.55, PZ + math.sin(t) * 1.15) for t in (i * 2 * pi / 8 + pi / 8 for i in range(8))]; CR = .36; Y0, Y1 = .62, 3.05
for i, (x, z) in enumerate(COL):
    alg = i in (2, 5); R.lathe((x, .312, z), (0, 1, 0), [(CR + .13, 0), (CR + .13, .03), (CR + .10, .05), (CR + .06, .06), (CR + .06, .26), (CR + .09, .27), (CR + .09, .31), (CR + .005, .312), (CR - .03, .30), (0, .30)], 'steel', n=44, caps=(True, False)); R.lathe((x, Y1, z), (0, 1, 0), [(0, .0), (CR - .02, 0), (CR + .09, .002), (CR + .09, .05), (CR + .06, .06), (CR + .05, .22), (CR * .6, .33), (.09, .38), (.09, .46)], 'steel', n=44, caps=(False, True))
    for k in range(10):
        t = k * 2 * pi / 10; e = V((math.cos(t), 0, math.sin(t))); R.cyl(V((x, .58, z)) + e * (CR + .07), V((x, .655, z)) + e * (CR + .07), .011, 'steel', n=6); R.cyl(V((x, Y1 - .02, z)) + e * (CR + .07), V((x, Y1 + .07, z)) + e * (CR + .07), .011, 'steel', n=6)
        if k % 5 == 0: R.cyl(V((x, .62, z)) + e * (CR + .055), V((x, Y1, z)) + e * (CR + .055), .014, 'steel', n=12)
    for y in (1.35, 2.25): R.lathe((x, y, z), (0, 1, 0), [(CR + .003, -.028), (CR + .028, -.026), (CR + .028, .026), (CR + .003, .028)], 'steel', n=40, caps=(False, False))
    for k in range(5): R.ring((x, .66 + k * .012, z), (0, 1, 0), .10 + k * .045, .006, 'rubber', WHITE, 24, 5)            # the sieve the gas comes through
    for k in range(4 if not alg else 6):                                       # electrodes, or trays of algae
        t = k * pi / 2 + .4
        if alg: y = .95 + k * .36; R.lathe((x, y, z), (0, 1, 0), [(.05, 0), (CR - .05, .004), (CR - .05, .022), (.05, .03)], 'paint', LEAF, 30, caps=(False, False)); [R.crumple((x + math.cos(u) * .20, y + .045, z + math.sin(u) * .20), rn.uniform(.06, .10), k * 9 + j, (.10 + .1 * rn.random(), .36 + .15 * rn.random(), .07), 'cloth', (1.2, .6, 1.2)) for j, u in enumerate(rn.uniform(0, .5) + q * 1.05 for q in range(6))]
        else: p = V((x + math.cos(t) * .15, 0, z + math.sin(t) * .15)); R.box(p + V((0, 1.72, 0)), (.10, 2.0, .010), 'steel', (.9, .75, .5) if k % 2 else WHITE, .002, rot=Matrix.Rotation(-t, 3, 'Y'))
    R.cyl((x, .66, z), (x, Y1 - .02, z), .035 if not alg else .024, 'glow', n=16)
    R.piece = 'Bubbles%d' % i; A['pieces'][R.piece] = [x, 0, z]
    for k in range(46 if not alg else 16): t = rn.uniform(0, 6.28); d = CR * rn.uniform(.45, .90); R.ball((x + math.cos(t) * d, rn.uniform(.70, Y1 - .05), z + math.sin(t) * d), rn.choice((.008, .012, .012, .018, .027)), 'ceramic', (1.1, 1.2, 1.2), 2, (1.12, .86, 1.12))
    R.piece = ''; R.tube(x, .625, Y1, z, CR, 'Glass%d' % i, (.80, .95, .94) if not alg else (.80, .97, .78))
    e = V((x - PX, 0, (z - PZ) * 2.4)).normalized(); R.box(V((x, .50, z)) + e * (CR + .075), (.11, .07, .11), 'plastic', DARK, .01); R.gauge(V((x, .47, z)) + e * (CR + .10), e, .048, at_=.35 + .07 * i); R.sign('n%d' % (i + 1), V((x, Y1 + .14, z)) + e * (CR + .057), e, w=.12) if i < 6 else None
    R.pipe([(x, Y1 + .44, z), (x, 3.78, z), (x * .82, 3.78, PZ)], .045, 'paint', GREEN, 16, .14); R.flange((x, Y1 + .50, z), (0, 1, 0), .045); A['posts'].append([round(x, 2), round(z, 2), CR + .14])
A['moves'].append('Bubbles0-7: rise .5 m/s and start again at y .7 (each its own speed); Glass0-7: clear')
R.block(PX - PR * .92, PX + PR * .92, PZ - PQ * .75, PZ + PQ * .75); R.run([(-7.9, 3.78, PZ), (7.9, 3.78, PZ)], .11, 'paint', GREEN, 2.2, clamp=.2); R.run([(7.9, 3.78, PZ), (8.2, 3.78, PZ), (8.2, 2.5, PZ), (8.58, 2.5, PZ)], .11, 'paint', GREEN, 1.0, .2); R.valve((8.2, 3.0, PZ), (-1, 0, 0), .16, GREEN, .12, .12); R.sign('pipe1', (4.6, 3.67, PZ), (0, -1, 0), (0, 0, 1), w=.3)
R.lathe((0, .312, PZ), (0, 1, 0), [(.42, 0), (.42, .04), (.36, .05), (.36, 1.0), (.40, 1.02), (.40, 1.08), (.30, 1.14), (.12, 1.17), (.12, 1.30)], 'paint', PALE, 40); R.run([(0, 1.45, PZ), (0, 3.67, PZ)], .10, 'steel', WHITE, 1.0); R.valve((0, 1.75, PZ - .10), (0, 0, -1), .17, RED, .10, .05); [R.gauge((q * .2, 1.02, PZ - .33), (q * .5, .15, -1), .06, at_=.6) for q in (-1, 0, 1)]
for i, (x, z) in enumerate(COL): R.pipe([(x, .42, z), (x * .6, .40, PZ + (z - PZ) * .6), (x * .1, .42, PZ + (z - PZ) * .15)], .034, 'steel', n=14, bend=.1)

# ------------------------------------------------------------------ electrolysers: stacks of plates pressed together, along the west wall
for n, z in enumerate((3.1, 6.1, 9.1)):
    x = X0 + .75; R.box((x, .10, z), (.96, .20, 2.2), 'paint', DARK, .012); R.block(x - .5, x + .5, z - 1.1, z + 1.1); [R.box((x, .82, z + q * 1.0), (.90, 1.24, .09), 'paint', PALE, .014) for q in (-1, 1)]
    for k in range(34): w = .035; R.box((x, .82, z - .925 + k * .056), (.76 + (.05 if k % 2 else 0), 1.02, .026 if k % 2 else .034), 'steel' if k % 2 else 'plastic', (.9, .9, .9) if k % 2 else (.10, .16, .15), .004); k % 6 == 1 and R.box((x + .42, 1.28, z - .925 + k * .056), (.05, .05, .02), 'glow', r=.004)
    for a in (-1, 1):
        for y in (.36, .82, 1.28): R.cyl((x + a * .43, y, z - 1.12), (x + a * .43, y, z + 1.12), .020, 'steel', n=12); [R.cyl((x + a * .43, y, z + q * 1.05), (x + a * .43, y, z + q * 1.10), .036, 'steel', n=6) for q in (-1, 1)]
    for q, t in ((-.22, GREEN), (.22, BLUE)): R.pipe([(x + q, 1.32, z + .98), (x + q, 1.32, z + 1.18), (x + q, 2.35, z + 1.18), (X0 + .36 + q * .4, 2.6, z + 1.18)], .04, 'paint', t, 16, .10); R.flange((x + q, 1.7, z + 1.18), (0, 1, 0), .04, 'paint', t)
    for q in (-.3, 0, .3): R.cable((x + q * .5, 1.45, z - .98), (X0 + .3, 2.72, z - .6 + q), .20, .017, (7., 1.2, .4) if q else WHITE)
    R.box((X0 + .10, 1.75, z - .3), (.16, .62, .50), 'paint', MINT, .012); [R.box((X0 + .185, 1.92, z - .45 + k * .10), (.012, .03, .03), 'glow' if k != 2 else 'red', r=.003) for k in range(4)]; [R.lathe((X0 + .18, 1.66, z - .42 + k * .12), (1, 0, 0), [(.026, 0), (.028, .012), (.020, .03)], 'plastic', DARK, 16) for k in range(3)]
for y, r, t in ((2.62, .055, GREEN), (2.80, .055, BLUE), (2.95, .03, GREY)): R.run([(X0 + .16, y, .5), (X0 + .16, y, Z1 - .3)], r, 'paint', t, 2.6)
R.tray((X0 + .5, 3.35, .3), (X0 + .5, 3.35, Z1 - .3), .36, 8); [R.steel((X0 + .28, 3.33, z), (.54, .03, .04)) for z in (1, 3, 5, 7, 9, 10.8)]

# ------------------------------------------------------------------ bottles in their racks, east wall
for n, z in enumerate((2.4, 4.0, 7.4, 9.0)):
    x = X1 - .32; [R.steel((x - .02, y, z), (.44, .05, 1.36), r=.004) for y in (.06, .62, 1.12)]; [R.steel((x + e * .19, .62, z + q * .68), (.04, 1.24, .04), r=.004) for e in (-1, 1) for q in (-1, 1)]
    for k in range(5):
        if (n, k) in ((1, 3), (3, 0)): continue
        R.gas(x, .085, z - .52 + k * .26, PALE, (GREEN, GREEN, (.65, .65, .62), BLUE)[n])
        if k in (1, 3): R.pipe([(x, 1.38, z - .52 + k * .26), (x, 1.62, z - .52 + k * .26), (X1 - .05, 1.62, z - .52 + k * .26)], .007, 'steel', (.95, .62, .35), 8, .05)
    R.cyl((X1 - .06, 1.62, z - .66), (X1 - .06, 1.62, z + .66), .022, 'steel', n=14); R.gauge((X1 - .10, 1.62, z + .56), (-1, 0, 0), .06, at_=.7); R.cable((x - .23, .95, z - .66), (x - .23, .95, z + .66), .09, .006, (5., 5., 5.)); R.block(x - .26, X1, z - .70, z + .70)

# ------------------------------------------------------------------ blowers and filters at the back, the air going out through the wall
for x in (-3.6, 3.6):
    R.box((x, 1.05, Z1 - .52), (2.3, 1.9, .96), 'paint', PALE, .02); R.block(x - 1.15, x + 1.15, Z1 - 1.0, Z1)
    for q in (-.56, .56):
        c = V((x + q, 1.25, Z1 - 1.0)); R.ring(c, (0, 0, 1), .44, .025, 'steel', WHITE, 40); R.lathe(c + V((0, 0, .10)), (0, 0, -1), [(.43, 0), (.43, .002)], 'rubber', WHITE, 36); R.piece = 'Fan%s%d' % ('W' if x < 0 else 'E', q > 0); A['pieces'][R.piece] = [round(c.x, 3), c.y, round(c.z + .05, 3)]
        for k in range(7): t = k * 2 * pi / 7; u = V((math.cos(t), math.sin(t), 0)); v = V((-u.y, u.x, 0)); g = [c + u * r + v * (w * e) + V((0, 0, .05 + e * .035)) for r, w in ((.09, .05), (.26, .10), (.40, .13)) for e in (-1, 1)]; R.add(g, [[0, 1, 3, 2], [2, 3, 5, 4]], 'steel')
        R.lathe(c + V((0, 0, .08)), (0, 0, -1), [(.10, 0), (.10, .05), (.06, .075), (0, .08)], 'paint', DARK, 24); R.piece = ''
        for k in range(1, 5): R.ring(c - V((0, 0, .02)), (0, 0, 1), .10 * k, .004, 'steel', WHITE, 36, 5)
        [R.cyl(c - V((0, 0, .022)), c - V((0, 0, .022)) + V((math.cos(t), math.sin(t), 0)) * .44, .005, 'steel', n=6) for t in (k * pi / 4 for k in range(8))]
    R.box((x, .36, Z1 - 1.005), (2.0, .34, .016), 'paint', MINT, .004); [R.box((x, .26 + k * .035, Z1 - 1.018), (1.8, .010, .014), 'steel', r=.002) for k in range(7)]; R.run([(x, 2.0, Z1 - .52), (x, 3.0, Z1 - .52), (x, 3.0, Z1 - .02)], .24, 'steel', WHITE, 2., .3, 26); R.spots([('spot1', x - .3, Z1 - 1.4, .9, 30)])
    [R.screw((x + a * 1.08, y, Z1 - 1.0), (0, 0, -1), .012) for a in (-1, 1) for y in (.2, .62, 1.05, 1.5, 1.9)]
A['moves'].append('FanW0 FanW1 FanE0 FanE1: turn about z, 6 rev/s; stop when the oxygen plant is out')
R.screen((0, 1.75, Z1 - .05), (0, 0, -1), 1.5, .84, 'sys'); R.box((0, .46, Z1 - .42), (2.1, .92, .74), 'paint', MINT, .016); R.push(0, .94, Z1 - .52); R.box((0, .06, 0), (2.1, .05, .60), 'paint', DARK, .012, rot=Matrix.Rotation(-.22, 3, 'X'))
for i in range(30): a, b = i % 10, i // 10; R.box((-.62 + a * .075, .092 + (b - 1) * .018, -.08 + b * .075), (.05, .016, .045), 'glow' if i in (4, 17) else 'red' if i == 8 else 'plastic', (WHITE, IVORY, GREEN)[i % 3], .005)
for k in range(4): x = .30 + k * .16; R.box((x, .10, .0), (.018, .012, .24), 'rubber', BLACK, 0, rot=Matrix.Rotation(-.22, 3, 'X')); R.box((x, .112 + k * .005, -.06 + k * .03), (.05, .035, .03), 'plastic', RED if k == 3 else IVORY, .006)
R.pop(); R.block(-1.05, 1.05, Z1 - .82, Z1); R.mug(-.88, 1.045, Z1 - .33, (.62, .74, .60)); R.clip(.86, 1.0, Z1 - .42, 20) if False else None; R.stool(-.5, Z1 - 1.35); A['posts'].append([-.5, Z1 - 1.35, .2])

# ------------------------------------------------------------------ what the people here keep: seedlings, a mat, a jacket
R.box((-2.9, .74, .34), (2.6, .04, .54), 'paint', (.38, .22, .10), .008); [R.steel((-2.9 + q * 1.2, .37, .34), (.05, .74, .46)) for q in (-1, 1)]; R.block(-4.2, -1.6, 0, .62); R.steel((-2.9, .25, .34), (2.35, .02, .44))
def plant(x, z, k, seed, y=.76):
    q = random.Random(seed); R.lathe((x, y, z), (0, 1, 0), [(.055 * k, 0), (.075 * k, .11 * k), (.082 * k, .112 * k), (.082 * k, .13 * k), (.072 * k, .13 * k), (.070 * k, .115 * k), (0, .115 * k)], 'ceramic', q.choice(((.62, .28, .16), PALE, (.25, .38, .42))), 26, caps=(True, False)); R.lathe((x, y + .116 * k, z), (0, 1, 0), [(.071 * k, 0), (0, .004)], 'rubber', (1.6, 1.1, .7), 20, caps=(False, False))
    for i in range(int(16 * k)):
        t = q.uniform(0, 6.28); L = q.uniform(.16, .34) * k; lean = q.uniform(.25, 1.0); u = V((math.cos(t), 0, math.sin(t))); w = V((-u.z, 0, u.x)); G = []; o = V((x, y + .11 * k, z))
        for j in range(7): f = j / 6; p = o + u * L * lean * f + V((0, L * (1.25 * f - .75 * lean * f * f), 0)); b = .024 * k * math.sin(pi * min(1, f * .92 + .08)) + .001; G += [p - w * b + V((0, b * .4, 0)), p, p + w * b + V((0, b * .4, 0))]
        c = (.08 + .08 * q.random(), .30 + .16 * q.random(), .06); F = [[j * 3 + a, j * 3 + a + 1, j * 3 + a + 4, j * 3 + a + 3] for j in range(6) for a in (0, 1)]; R.add(G, F, 'cloth', c); R.add([g - V((0, .001, 0)) for g in G], [f[::-1] for f in F], 'cloth', tuple(e * .8 for e in c))
for i, x in enumerate((-3.95, -3.62, -3.25, -2.8, -2.42)): plant(x, .30 + .06 * (i % 2), (1.1, .8, 1.25, .9, 1.05)[i], i)
R.bottle(-2.1, .76, .30, .24, .045, (.30, .55, .42), WHITE); R.mug(-1.86, .76, .44, (.85, .78, .60), yaw=40); R.clip(-2.12, .76, .50, 75); R.box((-2.9, 1.30, .05), (2.5, .05, .05), 'steel', r=.006); R.lamp((-4.0, 1.272, .10), (-1.8, 1.272, .10), (0, -1, .5), .035, frame=False); [R.crate(-3.7 + k * .72, .26, .34, .56, .30, .36, 0, (MINT, PALE, (.62, .50, .34))[k]) for k in range(3)]
R.steel((2.2, 1.72, .035), (1.1, .07, .02)); [R.pipe([(2.2 + q, 1.715, .04), (2.2 + q, 1.71, .09), (2.2 + q, 1.75, .10)], .006, 'steel', n=8, bend=.014) for q in (-.45, -.15, .15, .45)]; R.coverall(1.75, 1.71, .05, 0, (.62, .68, .64), .85, 3); R.coverall(2.65, 1.71, .05, 0, (.30, .055, .17), .8, 5); R.boots(1.75, .0, .22, 8, (4., 5., 4.4)); R.extinguisher(3.5, .024); R.extinguisher(1.12, .024) if False else None
R.box((4.7, 1.45, .06), (.62, .80, .10), 'paint', RED, .012); [R.box((4.7, 1.45, .115), (.52, .70, .008), 'plastic', (.10, .11, .12), .002)]; [R.lathe((4.58 + k * .24, 1.5, .12), (0, 0, 1), [(.075, 0), (.085, .02), (.05, .07), (.03, .09)], 'rubber', (6., 5.6, 4.6), 22) for k in range(2)]; R.sign('alarm', (4.7, 1.93, .024), (0, 0, 1), w=.36)
R.beacon(-1.3, 2.75, .20); R.beacon(X1 - .3, 3.7, PZ + 1.2); R.sign('id', (3.6, 1.75, Z1 - 1.0), (0, 0, -1), w=.26); R.sign('id', (-3.6, 1.75, Z1 - 1.0), (0, 0, -1), w=.26); R.sign('stripes', (0, .06, PZ - PQ * 1.115), (0, 0, -1), w=1.4)
R.spots([('spot1', -5.8, 2.4, 1.2, 40), ('spot2', 5.9, 3.0, 1.1, 10), ('spot1', .4, 1.9, 1.3, 100), ('spot2', -5.9, 8.4, 1.2, 200), ('spot2', 1.2, 9.2, 1.0, 70)])
A['views'] = [[[0, 1.66, .55], [0, 1.7, 6]], [[-6.6, 1.66, 1.4], [1, 1.4, 7]], [[6.7, 1.66, 10.2], [-3, 1.5, 3.6]], [[-1.2, 1.6, 2.6], [-3.4, .9, .2]], [[-5.6, 1.6, 4.6], [-8.2, 1.0, 6.6]], [[.4, 1.6, 8.6], [-.6, 1.2, 11.4]]]
R.bake('oxygen', (X0 + 1.4, X1 - .8, .8, Z1 - 1.2), 70)
