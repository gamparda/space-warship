"""Water store, deck 2: a lit open basin between tall tanks, its ripples on the ceiling; the quietest room aboard.   bash room_run.sh water"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_life_parts import *
R = Life(33); rn = R.rn; A = R.A; X0, X1, Z1, H = -8.6, 8.6, 17.4, 4.4; DEEP, SEA, FOAM, SAND = (.055, .13, .20), (.16, .34, .42), (.72, .80, .82), (.70, .58, .40)
A['wish'] = ['물 탱크실', '식수 / 정수 / 회수수', '수조에 들어가지 말 것', '1~6호 탱크', '수질 기록표']
def face(a, b, c, d, n, mat, tint=WHITE):
    a, b, c, d = map(V, (a, b, c, d)); R.quad(*((a, b, c, d) if (b - a).cross(d - a).dot(V(n)) > 0 else (d, c, b, a)), mat, tint)
R.around(X0, X1, Z1, H, [(.10, 1.18, DEEP), (1.3, 2.4, FOAM), (2.42, 3.4, FOAM), (3.42, H, SEA)], 1.4, 2.2, rail=PURPLE, step=1.45); R.door(1.4, 2.2)
BX, BZ0, BZ1, BD, RIM = 3.4, 5.4, 12.0, -.55, .72                                  # the basin
for a in ((X0, X1, 0, BZ0), (X0, X1, BZ1, Z1), (X0, -BX, BZ0, BZ1), (BX, X1, BZ0, BZ1)): R.deck(*a, 0, 'floortile', tint=(.62, .80, .88))
R.deck(X0, X1, 0, Z1, H, 'panel', up=False, tint=(.85, .95, 1.)); R.floor(X0, X1, 0, Z1)
R.deck(-BX, BX, BZ0, BZ1, BD, 'walltile', tint=(.45, .85, 1.0))
for a, b, n in (((-BX, BZ0), (BX, BZ0), (0, 0, 1)), ((BX, BZ0), (BX, BZ1), (-1, 0, 0)), ((BX, BZ1), (-BX, BZ1), (0, 0, -1)), ((-BX, BZ1), (-BX, BZ0), (1, 0, 0))): R.wall(a, b, BD, RIM, 'walltile', (.55, .88, 1.0))
RW = .34                                                                          # the rim, wide enough to sit on
for c, d in (((0, 0, BZ0 - RW / 2), (BX * 2 + RW * 2, 0, RW)), ((0, 0, BZ1 + RW / 2), (BX * 2 + RW * 2, 0, RW)), ((-BX - RW / 2, 0, (BZ0 + BZ1) / 2), (RW, 0, BZ1 - BZ0)), ((BX + RW / 2, 0, (BZ0 + BZ1) / 2), (RW, 0, BZ1 - BZ0))):
    R.box((c[0], (RIM - .04) / 2, c[2]), (d[0], RIM - .04, d[2]), 'walltile', (.30, .52, .66), .004); long = d[0] > d[2]; L = d[0] if long else d[2]; k = round(L / .8)
    for i in range(k): o = -L / 2 + L * (i + .5) / k; R.box((c[0] + (o if long else 0), RIM - .008, c[2] + (0 if long else o)), (L / k - .006, .06, RW + .07) if long else (RW + .07, .06, L / k - .006), 'stone', tuple(q * rn.uniform(.92, 1.05) for q in (1.3, 1.3, 1.25)), .014)
R.block(-BX - RW, BX + RW, BZ0 - RW, BZ1 + RW)
WY = .52; R.piece = 'Water'; A['pieces']['Water'] = [0, WY, 8.7]; R.deck(-BX + .002, BX - .002, BZ0 + .002, BZ1 - .002, WY, 'water', tint=(.55, .90, .95), cut=.6); R.piece = ''; A['glass'].append('Water'); A['moves'].append('Water: small waves; its light plays on the ceiling (caustics in the shader)')
for z in (BZ0 + .012, BZ1 - .012):
    for x in (-2.4, -.8, .8, 2.4): s = 1 if z < 8 else -1; R.lathe((x, .02, z), (0, 0, s), [(.13, 0), (.14, .01), (.12, .022), (.11, .016)], 'steel', n=28, caps=(True, False)); R.lathe((x, .02, z + s * .014), (0, 0, s), [(.112, 0), (0, .004)], 'glow', n=24, caps=(False, False))
for x in (-BX + .012, BX - .012): s = 1 if x < 0 else -1; [R.lamp((x, .24, z - .8), (x, .24, z + .8), (s, 0, 0), .05, 'glow') for z in (6.8, 8.7, 10.6)]
for x in (-1.7, 0, 1.7): R.grate(x - .4, x + .4, 8.3, 9.1, BD + .035, .05); [R.ring((x, BD + .05 + k * .05, 8.7), (0, 1, 0), .10 + k * .02, .008, 'steel') for k in range(3)]
R.piece = 'Bubbles'; A['pieces']['Bubbles'] = [0, 0, 8.7]
for k in range(150): q = rn.choice((-1.7, 0, 1.7)); R.ball((q + rn.gauss(0, .16), rn.uniform(BD + .1, WY - .02), 8.7 + rn.gauss(0, .16)), rn.choice((.006, .009, .014)), 'ceramic', (1.1, 1.2, 1.2), 1)
R.piece = ''; A['moves'].append('Bubbles: rise .4 m/s, start again at the bottom')
for z in (6.1, 11.3): R.ladder(BX - .10, z, BD, 1.45, (-1, 0, 0), .42)
R.box((-2.2, .13, BZ0 - RW - .2), (1.6, .26, .36), 'floortile', (.62, .80, .88), .01); R.block(-3., -1.4, BZ0 - RW - .38, BZ0 - RW)
R.piece = 'Duck'; dx, dz = 1.5, 7.3; A['pieces']['Duck'] = [dx, WY, dz]; R.ball((dx, WY + .028, dz), .055, 'plastic', (1.0, .62, .03), 3, (1.25, .75, .95)); R.ball((dx + .045, WY + .095, dz), .034, 'plastic', (1.0, .62, .03), 3); R.ball((dx + .083, WY + .090, dz), .014, 'plastic', (.95, .22, .02), 2, (1.2, .5, 1.2)); [R.ball((dx + .066, WY + .107, dz + q * .020), .006, 'plastic', BLACK, 1) for q in (-1, 1)]; R.loft([[(dx - .05 - k * .03, WY + .045 + k * .03 + math.sin(t) * .02 * (1.1 - k), dz + math.cos(t) * .026 * (1.1 - k)) for t in (i * 2 * pi / 10 for i in range(10))] for k in (0, .5, 1)], 'plastic', (1.0, .62, .03)); R.piece = ''; A['moves'].append('Duck: bobs and drifts on the water')

# ------------------------------------------------------------------ the tanks: three a side, each its own water
TK = [(s * 6.75, z) for s in (-1, 1) for z in (5.4, 9.0, 12.6)]
for i, (x, z) in enumerate(TK):
    s = 1 if x < 0 else -1; R.tank(x, z, 1.32, 2.75, (FOAM, FOAM, SEA, FOAM, SEA, (.40, .44, .40))[i], .55, legs=6, level=0 if s > 0 else pi); R.lathe((x, 1.9, z), (0, 1, 0), [(1.324, -.12), (1.326, -.118), (1.326, .118), (1.324, .12)], 'paint', (BLUE, BLUE, TEAL, BLUE, TEAL, (.25, .22, .10))[i], 44, caps=(False, False)); R.sign('n%d' % (i + 1), (x + s * 1.33, 2.42, z), (s, 0, 0), w=.34)
    c = V((x + s * 1.27, 1.02, z + .52)); n = V((s * .92, 0, .40)).normalized(); R.lathe(c - n * .05, n, [(.26, 0), (.26, .06), (.30, .062), (.30, .09), (.25, .10), (.10, .13), (0, .135)], 'steel', n=36, caps=(True, False)); u = V((0, 1, 0)); w = n.cross(u)
    for k in range(12): t = k * pi / 6; p = c + n * .04 + (u * math.cos(t) + w * math.sin(t)) * .278; R.cyl(p, p + n * .022, .012, 'steel', n=6, e=.002)
    R.gauge((x + s * 1.31, 1.62, z - .35), (s, 0, -.27), .075, at_=.35 + .1 * i); R.run([(x, 3.55, z), (x, 3.98, z), (x + s * 1.75, 3.98, z)], .075, 'paint', BLUE, 1.1); R.pipe([(x, .40, z), (x, .20, z), (x + s * 1.62, .20, z), (x + s * 1.62, .20, z + .9)], .07, 'paint', BLUE, 16, .16); R.valve((x + s * 1.62, .20, z + .5), (0, 1, 0), .13, RED, .22, .08); R.block(x + s * 1.3 if s > 0 else x + s * 1.74, x + s * 1.74 if s > 0 else x + s * 1.3, z - .1, z + .95)
for s in (-1, 1): R.run([(s * 5.0, 3.98, 3.2), (s * 5.0, 3.98, 16.6)], .12, 'paint', BLUE, 2.2, clamp=.2); R.run([(s * 8.35, 3.7, .6), (s * 8.35, 3.7, 16.9)], .06, 'steel', WHITE, 2.8); R.sign('pipe2', (s * 4.875, 3.98, 7.2), (-s, 0, 0), w=.4)
R.ladder(-5.22, 9.62, .1, 3.3, (1, 0, 0), .40)

# ------------------------------------------------------------------ pumps and filters behind the basin
for i, x in enumerate((-3.4, -1.15, 1.1)):
    R.box((x, .06, 15.8), (1.5, .12, .85), 'stone', (.7, .7, .7), .01); R.push(0, .12, 0); R.pump(x, 15.8, 0, 1.15, (BLUE, BLUE, TEAL)[i]); R.pop(); R.block(x - .75, x + .75, 15.35, 16.25); a = x + .37; R.run([(a, .95, 15.97), (a, 2.75, 15.97), (a, 2.75, 16.9)], .07, 'paint', BLUE, 1.2, .2); R.valve((a, 1.7, 15.97), (0, 0, -1), .13, RED, .12, .07)
R.run([(-4.6, 2.75, 16.9), (2.9, 2.75, 16.9), (2.9, 1.9, 16.9), (3.5, 1.9, 16.9)], .11, 'paint', BLUE, 1.9)
for i in range(4):                                                                # cartridge filters; one is open for cleaning
    x = 3.9 + i * .66; R.lathe((x, .30, 16.75), (0, 1, 0), [(.12, -.10), (.22, -.04), (.25, .05), (.25, 1.35)], 'steel', n=36, caps=(True, False)); R.cyl((x, 0, 16.75), (x, .22, 16.75), .09, 'paint', DARK, 14)
    if i != 2: R.lathe((x, 1.65, 16.75), (0, 1, 0), [(.25, 0), (.29, .001), (.29, .05), (.25, .06), (.22, .14), (.10, .20), (0, .205)], 'paint', SEA, 36, caps=(True, False)); R.gauge((x, 1.95, 16.60), (0, .3, -1), .05, at_=.5)
    else: R.lathe((x, 1.65, 16.75), (0, 1, 0), [(.25, 0), (.29, .001), (.29, .03), (.235, .032), (.235, -.3), (0, -.3)], 'steel', n=36, caps=(False, False)); R.lathe((x + .02, 1.40, 16.74), (.05, 1, 0), [(.14, 0), (.14, .55), (.05, .56), (.05, .60), (0, .60)], 'cloth', (.62, .56, .42), 30, caps=(True, False)); [R.lathe((x + .02 + .05 * k * .1, 1.42 + k * .05, 16.74), (.05, 1, 0), [(.142, 0), (.150, .012), (.142, .024)], 'cloth', (.55, .47, .32), 30, caps=(False, False)) for k in range(10)]
    for k in range(8): t = k * pi / 4 + .2; R.cyl((x + math.cos(t) * .272, 1.61, 16.75 + math.sin(t) * .272), (x + math.cos(t) * .272, 1.73 if i != 2 else 1.70, 16.75 + math.sin(t) * .272), .010, 'steel', n=6)
R.lathe((5.22, .0, 16.05), (0, 1, 0), [(.25, 0), (.29, .001), (.29, .05), (.25, .06), (.22, .14), (.10, .20), (0, .205)], 'paint', SEA, 36, caps=(True, False)); R.block(3.6, 6.2, 16.4, Z1); R.pipe([(3.5, .55, 16.75), (6.4, .55, 16.75), (6.4, .55, 17.36)], .06, 'steel', n=14)
R.box((7.3, .95, Z1 - .32), (1.5, 1.9, .60), 'paint', FOAM, .016); R.block(6.55, 8.05, Z1 - .64, Z1); [R.cyl((6.72 + k * .19, .40, Z1 - .66), (6.72 + k * .19, 1.40, Z1 - .66), .042, 'glow' if k != 4 else 'plastic', (.75, .62, 1.3) if k != 4 else DARK, 14) for k in range(7)]; [R.steel((7.3, y, Z1 - .66), (1.4, .08, .12), r=.01) for y in (.36, 1.44)]; R.sign('id', (7.3, 1.68, Z1 - .62), (0, 0, -1), w=.3)

# ------------------------------------------------------------------ where the water is tasted, and where people come to sit
R.cabinet(-4.6, 0, .36, 2.4, .90, .60, 0, SEA, 4); R.block(-5.8, -3.4, 0, .68); R.box((-4.6, .92, .36), (2.46, .045, .66), 'stone', (1.3, 1.3, 1.28), .010); R.loft([[(-5.1 + math.cos(t) * a, y, .38 + math.sin(t) * a * .75) for t in (i * 2 * pi / 32 for i in range(32))] for a, y in ((.25, .944), (.27, .950), (.24, .948), (.22, .88), (.10, .85), (0.01, .85))][::-1], 'steel', WHITE, (False, False)); R.pipe([(-5.1, .94, .14), (-5.1, 1.32, .14), (-5.1, 1.32, .36), (-5.1, 1.22, .36)], .014, 'steel', n=14, bend=.07); R.cyl((-5.02, .94, .14), (-5.02, 1.0, .14), .016, 'steel')
R.steel((-4.1, 1.03, .20), (.70, .014, .14)); [R.steel((-4.1 + q * .33, .985, .20), (.014, .08, .12)) for q in (-1, 1)]
for k in range(6): x = -4.38 + k * .11; R.tube(x, .95, 1.12, .20, .018, 'Vials', (.85, .97, 1.)); R.cyl((x, .953, .20), (x, .953 + .04 + .015 * k, .20), .0165, 'plastic', [(.35, .65, .85), (.35, .65, .85), (.40, .70, .82), (.5, .72, .7), (.6, .7, .45), (.62, .55, .25)][k], 14); R.cyl((x, 1.12, .20), (x, 1.14, .20), .020, 'plastic', DARK, 14)
R.clip(-3.72, .943, .42, 12); R.mug(-4.85 + .1, .943, .5, FOAM, False, 60); R.mug(-3.55, .943, .16, (.25, .42, .52)); R.bottle(-5.62, .943, .22, .26, .045, FOAM); R.bottle(-5.50, .943, .17, .20, .04, SEA, WHITE); R.screen((-4.6, 1.85, .06), (0, 0, 1), .9, .52, 'sys'); R.stool(-4.4, 1.05); A['posts'].append([-4.4, 1.05, .2]); R.lamp((-5.6, 1.45, .10), (-5.3, 1.45, .10), (0, -1, .4), .03, frame=False)
def deckchair(x, z, yaw, tint):
    R.push(x, 0, z, yaw); wood = (.42, .23, .10)
    for q in (-.29, .29): R.box((q, .33, 0), (.03, .045, 1.20), 'paint', wood, .006, rot=Matrix.Rotation(.42, 3, 'X')); R.box((q * .9, .30, .06), (.03, .045, .95), 'paint', wood, .006, rot=Matrix.Rotation(-.52, 3, 'X'))
    P = [(-.55, .60), (-.50, .57), (-.35, .40), (-.15, .27), (.05, .20), (.22, .19), (.38, .22), (.50, .20)]; G = [[(q * .265, y + .0 + abs(q) * .012, z_) for q in (-1, -.5, 0, .5, 1)] for z_, y in P]; F = [[i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5] for i in range(len(P) - 1) for j in range(4)]; vs = [p for g in G for p in g]; R.add(vs, F, 'cloth', tint); R.add([(a, b - .003, c) for a, b, c in vs], [f[::-1] for f in F], 'cloth', tint)
    for z_, y in ((-.55, .60), (.50, .20)): R.cyl((-.30, y, z_), (.30, y, z_), .016, 'paint', wood, 12)
    R.cyl((-.30, .02, -.42), (.30, .02, -.42), .014, 'paint', wood, 12); R.pop(); A['posts'].append([x, z, .36])
deckchair(-1.6, 13.45, 175, (.62, .22, .14)); deckchair(-.55, 13.5, 188, (.20, .42, .52)); R.crate(.2, 0, 13.6, .42, .34, .34, 8, SAND); R.mug(.14, .362, 13.56, (.85, .55, .30), yaw=30); R.box((.29, .372, 13.62), (.13, .022, .19), 'cloth', (.35, .08, .06), .003, rot=Matrix.Rotation(.4, 3, 'Y')); R.block(-.02, .42, 13.4, 13.8)
R.folded(-2.75, RIM + .022, BZ1 + .17, 8, (.75, .52, .32)); R.boots(-3.25, 0, BZ1 + .62, 200, (3., 4., 5.)); R.folded(2.4, RIM + .022, BZ0 - .17, 90, FOAM, .24, .22, 2)
R.crate(3.4, 0, .42, .7, .45, .5, 0, SEA); R.crate(3.42, .47, .42, .6, .36, .42, 4, FOAM); R.crate(4.25, 0, .42, .7, .45, .5, -3, SAND); R.block(3.0, 4.65, 0, .72); R.extinguisher(2.35, .024); [R.drum(5.4 + k * .66, .42, (BLUE, BLUE, FOAM)[k]) for k in range(3)]; R.block(5.08, 7.05, 0, .74)
R.steel((-7.2, 1.75, .035), (1.5, .07, .02)); [R.coverall(-7.7 + k * .52, 1.74, .05, 0, ((.10, .24, .34), (.10, .24, .34), (.75, .50, .04))[k], .8, k + 11) for k in range(3)]; R.boots(-7.7, 0, .22, 4, (3., 4., 5.)); R.boots(-7.15, 0, .24, -8, (7., 5., .6))
R.pipe([(4.9 + .30 * math.cos(t), 1.5 + .30 * math.sin(t), .10 + .012 * (t / 6.28)) for t in (i * 2 * pi / 14 for i in range(43))] + [(4.95, .62, .16)], .018, 'rubber', (1.2, 4., 6.), 9, .05, 1); R.lathe((4.9, 1.5, .024), (0, 0, 1), [(.22, 0), (.22, .16), (.26, .17), (.26, .18), (.05, .185)], 'paint', RED, 28)
for x in (-3.9, 0, 3.9): R.beam((x, H - .09, .02), (x, H - .09, Z1 - .02), .20, .18, DEEP)
for z in (2.2, 14.9): [R.lamp((x - 1.1, H - .006, z), (x + 1.1, H - .006, z), (0, -1, 0), .42) for x in (-6.2, -2., 2., 6.2)]
for z in (6.6, 10.8): [R.lamp((x - .9, H - .006, z), (x + .9, H - .006, z), (0, -1, 0), .30) for x in (-2., 2.)]
for x in (X0 + .034, X1 - .034): R.lamp((x, .14, .3), (x, .14, Z1 - .3), (1 if x < 0 else -1, 0, 0), .024, 'red', False)
for z, n in ((BZ0 - RW - .004, -1), (BZ1 + RW + .004, 1)): R.lamp((-3.5, .06, z), (3.5, .06, z), (0, 0, n), .024, 'red', False)
for a, b in ((X0 + .3, -1.), (1., X1 - .3)): R.lamp((a, .14, .034), (b, .14, .034), (0, 0, 1), .024, 'red', False)
R.lamp((X0 + .3, .14, Z1 - .034), (X1 - .3, .14, Z1 - .034), (0, 0, -1), .024, 'red', False)
R.beacon(-1.6, 3.0, .20); R.beacon(3.0, 4.2, 14.2); R.sign('slip', (1.3, 1.62, .024), (0, 0, 1), w=.30); R.sign('drip2', (2.0, .003, 4.3), (0, 1, 0), (0, 0, -1)); R.spots([('drip1', -2.2, 4.3, .5, 20), ('drip1', 5.2, 15.6, .6, 80), ('spot1', .3, 2.4, 1.2, 40), ('spot2', -4.6, 14.7, 1.1, 0), ('drip2', -1.9, 12.9, .4, 150)])
A['views'] = [[[0, 1.66, .5], [.2, 1.3, 9]], [[-4.6, 1.66, 13.9], [3, .7, 6.5]], [[3.9, 1.66, 3.2], [-6, 1.5, 11]], [[-2.6, 1.6, 2.4], [-5.6, 1.0, .1]], [[2.9, 1.6, 13.6], [-1.6, .9, 16.6]], [[-3.3, 1.5, 11.6], [2.5, .3, 6.4]]]
R.bake('water', (X0 + 3.4, X1 - 3.4, .9, Z1 - 1.6), 70)
