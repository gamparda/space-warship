"""Where the great gun of the sniper lies open: the last thirty metres of barrel with its coils, the breech, the tray with the next shot.   PLAN=_sn bash room_run.sh gun_sn
The room is on the port side: the bow is towards -x."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_drive_parts import *
R = Room(67); A = R.A; X, Z1, H = 17.0, 15.0, 4.5; Z0, Z2, DEEP, GZ, GY = 5.0, 11.4, 2.3, 8.2, .75; LO, HI, FR, ACC = (.085, .09, .08), (.40, .41, .37), (.12, .125, .11), (.50, .07, .035); Yv = V((0, 1, 0)); Xv = V((1, 0, 0)); A['gain'] = 5.2; PX = 12.2
shell(R, -X, X, Z1, H, 1.4, 2.1, LO, HI, ACC, 'steel', (.36, .37, .36), ceil=(.26, .27, .25), frames=(-13, -8.5, -4, 4, 8.5, 13), fc=FR, pits=((-X, PX, Z0, Z2, DEEP),), leaf=HI); C = lambda x: V((x, GY, GZ))
# ------------------------------------------------------------------ the barrel: a skin, and a coil every 1.7 m
R.lathe(C(-X + .01), Xv, [(1.22, 0), (1.22, 20.6)], 'paint', (.20, .21, .19), 72, caps=(False, False))
for i in range(12):
    x = -16.1 + i * 1.7; ring(R, C(x), Xv, rr(1.20, 1.78, -.36, .36, .05), 'paint', (.13, .14, .13) if i % 3 else (.38, .05, .03), n=60); [ring(R, C(x + q * .24), Xv, rr(1.76, 1.85, -.05, .05, .012), 'steel', COPPER, n=60) for q in (-1, 1)]; ring(R, C(x), Xv, rr(1.775, 1.79, -.025, .025, .002), 'glow', n=60)
    for k in range(8): t = k * pi / 4 + pi / 8; d = V((0, math.cos(t), math.sin(t))); R.box(C(x) + d * 1.86, (.34, .16, .30), 'paint', (.20, .21, .19), .02, Matrix((Xv, d, Xv.cross(d))).transposed()); R.cyl(C(x) + d * 1.93, C(x) + d * 1.99, .035, 'steel', n=8)
    if i < 11: [R.pipe([C(x + .36) + V((0, 1.40 * math.cos(t), 1.40 * math.sin(t))), C(x + 1.34) + V((0, 1.40 * math.cos(t), 1.40 * math.sin(t)))], .045, 'paint', c, n=10) for t, c in ((.5, (.10, .20, .42)), (-.5, (.50, .09, .05)), (.72, (.10, .20, .42)), (-.72, (.50, .09, .05)))]
    # the cradle under every second coil
    if i % 2 == 0:
        for q in (-1, 1): R.box((x, -DEEP + .55, GZ + q * 1.5), (.7, 1.1, .5), 'paint', FR, .02); R.box((x, -.95, GZ + q * 1.62), (.6, .7, .30), 'paint', FR, .02, Matrix.Rotation(q * .5, 3, 'X'))
        R.box((x, -DEEP + .12, GZ), (.9, .24, 4.2), 'paint', FR, .02)
    # power to each coil: three flexible leads from a box on the wall behind
    for k in range(3): R.pipe([(x - .2 + k * .2, 1.5, Z1 - .5), (x - .2 + k * .2, 3.35, Z1 - 1.3), (x - .2 + k * .2, 3.45, Z2 + .3), (x - .2 + k * .2, 2.62, GZ + .9)], .042, 'rubber', ((4., .8, .4), (1.2, 1.2, 1.2), (1.2, 1.2, 1.2))[k], n=9, bend=.5, k=5)
    R.box((x, 1.05, Z1 - .32), (1.25, 1.9, .55), 'paint', (.15, .155, .14), .016); gauge(R, (x - .32, 1.62, Z1 - .60), (0, 0, -1), .085, .2 + (i * 37 % 50) / 100); gauge(R, (x + .02, 1.62, Z1 - .60), (0, 0, -1), .085, .2 + (i * 53 % 50) / 100); R.box((x + .40, 1.62, Z1 - .605), (.14, .10, .02), 'glow', r=.004); [R.box((x - .42 + j * .12, 1.18, Z1 - .605), (.08, .16, .03), 'plastic', DARK if j % 3 else (.62, .05, .03), .006) for j in range(8)]
R.block(-X, 3.4, Z1 - .75, Z1)
# ------------------------------------------------------------------ the breech: a heavy ring with interrupted threads, its block swung aside on a hinge
R.lathe(C(3.6), Xv, [(1.22, 0), (1.95, .05), (2.06, .16), (2.06, 1.9), (1.95, 2.0), (1.10, 2.0), (1.02, 1.9), (.98, .6), (.60, .5), (.60, .1)], 'paint', (.24, .25, .23), 84, caps=(False, False)); bolts(R, C(5.6), Xv, 1.72, 24, .05, .05); ring(R, C(5.62), Xv, rr(1.12, 1.24, -.02, .03, .01), 'steel', BRASS, n=72); R.lathe(C(4.2), Xv, [(.60, 0), (0, .001)], 'glow', n=36, caps=(False, False))
for k in range(6):
    for j in range(5): ring(R, C(4.6 + j * .2), Xv, rr(.93, 1.03, -.05, .05, .012), 'steel', (.55, .56, .55), a0=k * 60, a1=k * 60 + 30, n=8)
Zv = V((0, 0, -1)); B = V((6.98, GY, 5.72)); R.cyl((5.72, GY - 1.3, 5.92), (5.72, GY + 1.3, 5.92), .12, 'steel', n=26); [R.box((5.46, GY + k * 1.05, 6.12), (.46, .28, .80), 'paint', (.24, .25, .23), .03) for k in (-1, 1)]; [R.box((6.10, GY + k * .72, 5.72), (.86, .22, .30), 'paint', (.24, .25, .23), .03) for k in (-1, 1)]
R.lathe(B, Zv, [(1.0, -.45), (1.0, .0), (1.2, .02), (1.2, .26), (1.05, .34), (.34, .36), (.34, .46)], 'paint', (.24, .25, .23), 64); [ring(R, B + V((0, 0, .40 - j * .10)), Zv, rr(.98, 1.04, -.03, .03, .008), 'steel', (.55, .56, .55), a0=k * 60, a1=k * 60 + 30, n=8) for k in range(6) for j in range(4)]; bolts(R, B + Zv * .34, Zv, .86, 12, .045, .05); wheel(R, B + Zv * .50, Zv, .36, RED)
# ------------------------------------------------------------------ the tray, the shot on it, the rammer that slides
for q in (-1, 1): R.box((8.6, GY - .62, GZ + q * .42), (5.6, .14, .12), 'steel', (.5, .5, .48), .01); [R.box((6.4 + i * 1.45, -.85, GZ + q * .42), (.16, 2.9 - .5, .16), 'paint', FR, .01) for i in range(4)]
for i in range(9): R.cyl((6.2 + i * .6, GY - .60, GZ - .42), (6.2 + i * .6, GY - .60, GZ + .42), .06, 'steel', (.6, .6, .58), n=16)
R.lathe((6.6, GY - .22, GZ), Xv, [(0, 0), (.06, .06), (.16, .42), (.26, .95), (.31, 1.4), (.32, 2.5), (.29, 2.62), (0, 2.63)], 'steel', (.42, .44, .47), 48); [ring(R, (x, GY - .22, GZ), Xv, rr(.31, .345, -.04, .04, .008), 'steel', COPPER, n=44) for x in (8.15, 8.75)]; R.lathe((7.7, GY - .22, GZ), Xv, [(.302, 0), (.317, .16)], 'paint', (.62, .05, .03), 44, caps=(False, False))
R.piece = 'Rammer'; A['pieces']['Rammer'] = [10.5, GY - .22, GZ]; R.box((10.5, GY - .24, GZ), (.5, .56, .98), 'paint', YEL, .03); R.cyl((9.75, GY - .22, GZ), (10.3, GY - .22, GZ), .12, 'steel', n=24); R.lathe((9.72, GY - .22, GZ), Xv, [(.24, 0), (.26, .02), (.26, .10), (.12, .13)], 'rubber', (1.2, 1.2, 1.2), 30); [R.cyl((10.5 + s * .15, GY - .53, GZ + q * .42), (10.5 + s * .15, GY - .53, GZ + q * .50), .07, 'steel', n=16) for s in (-1, 1) for q in (-1, 1)]; R.piece = ''
R.cyl((10.75, GY - .22, GZ), (12.1, GY - .22, GZ), .075, 'steel', (.6, .6, .58), n=18); R.box((12.0, -.6, GZ), (.35, 2.9, 1.2), 'paint', FR, .02)
# the next shots stand in a rack at the aft end, under a crane that travels the length of the tray
for i in range(6): z = 5.9 + i * .92; R.lathe((16.35, .10, z), Yv, [(.30, 0), (.32, .03), (.32, 1.30), (.26, 1.80), (.16, 2.32), (.06, 2.66), (0, 2.70)], 'steel', (.42, .44, .47), 36); ring(R, (16.35, .55, z), Yv, rr(.31, .34, -.04, .04, .008), 'steel', COPPER, n=36); R.lathe((16.35, 1.10, z), Yv, [(.322, 0), (.322, .12)], 'paint', (.62, .05, .03), 36, caps=(False, False)); R.box((16.72, 1.0, z), (.10, .10, .80), 'steel', r=.01)
R.box((16.35, .05, 8.2), (1.0, .10, 5.7), 'paint', FR, .012); [R.box((16.0, y, 8.2), (.05, .06, 5.6), 'paint', YEL, .006) for y in (.75, 1.65)]; [R.box((16.0, .85, 5.45 + i * 1.84), (.06, 1.7, .06), 'paint', YEL, .006) for i in range(4)]; R.block(15.85, X, 5.2, 11.2)
for z in (GZ - 1.9, GZ + 1.9): R.box((10.6, 4.12, z), (12.6, .20, .16), 'paint', YEL, .01); [R.box((x, 4.36, z), (.14, .30, .14), 'paint', FR, .006) for x in (4.6, 8.6, 12.6, 16.5)]
R.piece = 'Crane'; A['pieces']['Crane'] = [13.6, 4.0, GZ]; R.box((13.6, 3.98, GZ), (.50, .18, 4.1), 'paint', (.62, .30, .04), .014); R.box((13.6, 3.76, GZ + .5), (.62, .34, .62), 'paint', FR, .02); R.cyl((13.6, 2.5, GZ + .5), (13.6, 3.6, GZ + .5), .012, 'steel', n=8); R.box((13.6, 2.42, GZ + .5), (.18, .22, .12), 'paint', YEL, .02); R.pipe([(13.6, 2.32, GZ + .5), (13.6, 2.16, GZ + .5), (13.68, 2.08, GZ + .5), (13.76, 2.16, GZ + .5)], .022, 'steel', n=10, bend=.05); R.piece = ''
# ------------------------------------------------------------------ rails round the pit, a gangway across the barrel, lines
rail(R, [(-X + .05, 0, Z0 - .15), (PX + .15, 0, Z0 - .15), (PX + .15, 0, Z2 + .15), (-X + .05, 0, Z2 + .15)]); R.block(-X, PX + .2, Z0 - .2, Z2 + .2)
R.box((-2.4, .0012, Z0 - .45), (29.2, .002, .10), 'paint', YEL, 0); R.box((-2.4, .0012, Z2 + .45), (29.2, .002, .10), 'paint', YEL, 0); R.box((PX + .45, .0012, GZ), (.10, .002, 7.2), 'paint', YEL, 0)
# ------------------------------------------------------------------ in front: the firing desk, benches, what is needed to look after a barrel
for x, k in ((-6.2, 'pwr'), (-3.2, 'wpn')): desk(R, (x, 0, 3.55), (0, 0, -1), 2.4, (.13, .135, .12), 5 + int(x), .92, k); R.block(x - 1.25, x + 1.25, 3.15, 3.95); stool(R, (x, 0, 2.55)); A['posts'].append([x, 2.55, .20])
for i in range(6): cabinet(R, (-15.6 + i * 1.1, 0, .03), (0, 0, 1), 1.05, 2.3, .48, (.15, .155, .14), i % 3, 60 + i)
R.block(-16.2, -9.5, 0, .55)
for x in (4.2, 7.4, 10.6): R.box((x, .44, .50), (2.6, .82, .80), 'paint', (.16, .165, .15), .014); R.box((x, .88, .50), (2.75, .06, .90), 'steel', (.6, .6, .58), .008); [R.box((x - .85 + j * .85, .55, .905), (.74, .20, .012), 'paint', (.22, .225, .205), .004) for j in range(3)]; [R.box((x - .85 + j * .85, .55, .92), (.20, .02, .02), 'steel', r=.004) for j in range(3)]; R.block(x - 1.4, x + 1.4, 0, .97)
toolbox(R, (3.7, .91, .5), 8); toolbox(R, (12.9, 0, 3.2), 40); wrench(R, (7.1, .915, .55), 25, .4); wrench(R, (7.6, .915, .45), -15, .3); mug(R, (10.0, .91, .62)); clipboard(R, (11.2, .915, .6), 14)
for i in range(3): R.lathe((9.9 + i * .34, .91, .30), Yv, [(.13, 0), (.13, .05), (.05, .06), (.05, .22), (.13, .23), (.13, .28)], 'steel', COPPER, 26)          # reels of wire for the coils
R.lathe((14.6, 0, 1.3), Yv, [(.7, 0), (.7, .06), (.34, .08), (.34, .92), (.7, .94), (.7, 1.0)], 'paint', (.30, .16, .05), 44); [ring(R, (14.6, .14 + j * .083, 1.3), Yv, tube(.40, .042, 8), 'rubber', (4., .8, .4), n=36) for j in range(10)]; A['posts'].append([14.6, 1.3, .74])
for i in range(3): R.pipe([(2.2 + i * .25, 2.05, .10), (2.2 + i * .25, .35, .16)], .03, 'steel', n=12); R.lathe((2.2 + i * .25, .35, .16), -Yv, [(.03, 0), (.085, .05), (.085, .22), (0, .24)], 'steel' if i else 'rubber', BRASS if i else (1.2, 1.2, 1.2), 22)          # brushes
overhead(R, -X + .2, X - .2, .5, 3.4, H, tints=((.36, .22, .05), (.42, .05, .03), (.32, .32, .28)), axis='x'); [extinguisher(R, (x, .55, .03), (0, 0, 1)) for x in (-1.2, 1.4)]
lights(R, [(x - 1.1, z, x + 1.1, z) for x in (-15, -10.6, -6.2, -1.8, 2.0, 6.2, 10.8, 15) for z in (2.4,)] + [(x - 1.1, 12.6, x + 1.1, 12.6) for x in (-15, -10.6, -6.2, -1.8, 2.0, 6.2, 10.8, 15)] + [(x, 6.6, x, 9.6) for x in (-13.6, -7.4, -1.2)], H, .13)
for x in (-14, -5, 4, 11): R.lamp((x - 1.0, -.7, Z0 + .03), (x + 1.0, -.7, Z0 + .03), (0, 0, 1), .05); R.lamp((x - 1.0, -1.4, Z2 - .03), (x + 1.0, -1.4, Z2 - .03), (0, 0, -1), .03, 'red', False)
[beacon(R, (x, H - .02, 3.6)) for x in (-11, 0, 11)]; A['vents'] += [[-8, 2.8, 8.2], [2, 2.8, 8.2], [5.9, 2.0, 7.4]]
E_ = eyes_of(-X + .5, X - .8, .7, Z0 - .4, 60, 3) + eyes_of(-X + .5, X - 1.4, Z2 + .4, Z1 - .9, 40, 4) + eyes_of(PX + .5, 15.6, Z0, Z2, 20, 5) + [(0, 1.6, .1), (0, 1.6, 1.2)]
A['views'] = [[[2.8, 1.66, 2.2], [-9, .9, 8.6]], [[14.4, 1.66, 3.4], [5.0, .8, 8.6]], [[13.6, 1.66, 12.8], [4.5, .7, 8.0]], [[-14.6, 1.66, 13.0], [-2, .7, 7.6]]]
bake(R, 'gun_sn', OUT, E_)
