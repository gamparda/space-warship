"""The bridge of the cruiser: a half round of work places under a wide band of windows, the captain above them on a round dais, the plot between.   PLAN=_ca bash room_run.sh bridge_ca
Door at the origin, the bow towards +z; starboard is -x."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_bridge_parts import *
R = Room(63); A = R.A; X, D, H = 6.6, 10.6, 3.1; LO, HI, FR, LN = (.055, .085, .15), (.60, .62, .62), (.13, .16, .21), (.62, .30, .04); A['gain'] = 3.2; g = random.Random(9)
hull(R, [(-X, 0), (X, 0), (X, 7.4), (3.4, D), (-3.4, D), (-X, 7.4)], {1: [(4.9, 7.1)], 2: [(.25, 4.28)], 3: [(.2, 2.15), (2.35, 4.45), (4.65, 6.6)], 4: [(.25, 4.28)], 5: [(.3, 2.5)]}, H, LO, HI, FR, LN, 1.0, 2.38, 1.0, ceil=(.55, .57, .58), floor=(1.0, 1.15, 1.4))
A['floors'] += [[-X, X, 0, 7.4, 0, 0]] + [[-q, q, z, z + .4, 0, 0] for z, q in ((7.4 + i * .4, 6.6 - (i + 1) * .4) for i in range(8))]
frames(R, [(1.3, X), (4.2, X), (7.1, X)], H, FR); ceiling(R, H, 7.3, ((6.1, .06), (5.93, .04), (5.8, .025)), ((.62, .62, .56), (.10, .20, .42), (.50, .05, .03)), (3.3,), 5)
for q in (-1, 1):
    R.lamp((q * 1.3, H - .04, .5), (q * 1.3, H - .04, 2.6), (0, -1, 0), .12); R.lamp((q * 4.7, H - .04, 1.7), (q * 4.7, H - .04, 3.8), (0, -1, 0), .10); R.lamp((q * 4.7, H - .04, 4.6), (q * 4.7, H - .04, 6.6), (0, -1, 0), .10); R.lamp((q * 1.6, H - .04, 4.7), (q * 1.6, H - .04, 6.6), (0, -1, 0), .10); R.lamp((q * .4, H - .04, 8.6), (q * 2.6, H - .04, 8.6), (0, -1, 0), .09); vent(R, (q * 3.6, 2.72, .026), .8, .22); A['vents'].append([q * 3.6, 2.6, .06]); beacon(R, q * 2.6, H - .01, 3.4)
# the banner over the windows and two wide boards beside it
bx(R, (0, 2.76, D - .22), (5.2, .44, .12), 'paint', DARK, .014, Matrix.Rotation(-.22, 3, 'X')); scr(R, (0, 2.76, D - .30), (0, -.218, -.976), 2.2, .344, 'banner', (0, .976, -.218)); [scr(R, (q * 1.86, 2.76, D - .30), (0, -.218, -.976), .72, .36, k, (0, .976, -.218)) for q, k in ((-1, 'eye'), (1, 'tac'))]
# the captain; behind the chair a half wall of steel with a rail to hold on to
captain(R, 3.7, FR, 1.25, .17, (.10, .045, .03)); rail_ = [(1.55 * math.cos(t), .17, 3.7 + 1.55 * math.sin(t)) for t in [math.radians(a) for a in range(200, 341, 14)]]
R.pipe([V(p) + Y_ * .85 for p in rail_], .022, 'steel', n=12, bend=.1, k=2)
for p in rail_[::2]: q = V(p); R.pipe([V((q.x, 0, q.z)), q + Y_ * .85], .016, 'paint', FR, n=10); A['posts'].append([round(q.x, 3), round(q.z, 3), .04])
plot(R, 6.35, FR, .52, .84, .60)
# under the windows: helm in the middle, guns to starboard, sensors to port, one more on each side looking out over the quarter
station(R, 0, 9.55, 5, ('sys', 'pwr', 'tac'), True, LO, 0, 2.0); station(R, 2.25, 9.35, 6, ('tac', 'eye', 'log'), False, LO, 0, 1.8); station(R, -2.25, 9.35, 7, ('wpn', 'eye', 'sys'), False, LO, 0, 1.8)
for q, k in ((1, ('tac', 'log')), (-1, ('wpn', 'pwr'))):
    DP.desk(R, (q * 6.12, 0, 2.55), (-q, 0, 0), 2.1, (.10, .13, .19), 31 + q, .90, k[0]); R.block(*sorted((q * X, q * 5.76)), 1.45, 3.65); chair(R, q * 5.15, 2.6, 90 * q + g.uniform(-12, 12), (.08, .10, .15)); DP.desk(R, (q * 6.12, 0, 5.5), (-q, 0, 0), 1.9, (.10, .13, .19), 41 + q, .90, k[1]); R.block(*sorted((q * X, q * 5.76)), 4.5, 6.5); chair(R, q * 5.15, 5.45, 90 * q + g.uniform(-12, 12), (.08, .10, .15))
    bx(R, (q * 6.42, 1.92, 4.02), (.26, .62, .50), 'paint', FR, .012); [DP.gauge(R, (q * 6.28, 2.08 - j * .22, 3.90 + i * .22), (-q, 0, 0), .080, g.uniform(.2, .7)) for i in range(2) for j in range(2)]
    # a standing table with a chart of the ship lit from below, one on each side of the dais
    with Put(R, q * 3.15, 0, 4.9, 0): bx(R, (0, .44, 0), (.80, .80, 1.3), 'paint', LO, .02); bx(R, (0, .87, 0), (.92, .06, 1.42), 'paint', DARK, .016); [bx(R, (s * .405, .20 + j * .13, 0), (.012, .115, 1.18), 'paint', (.10, .14, .22), .003) for j in range(5) for s in (-1, 1)]; [bx(R, (s * .418, .20 + j * .13, t), (.02, .02, .16), 'steel', r=.004) for j in range(5) for s in (-1, 1) for t in (-.3, .3)]; scr(R, (0, .905, .08), (0, 1, 0), 1.10, .62, 'log' if q > 0 else 'sys', (q, 0, 0)); block(R, -.46, .46, -.71, .71); mug(R, -.30 * q, .905, -.60, (.62, .24, .05)); paper(R, .22 * q, .905, -.58, 20, 2)
# aft wall: racks behind the door on one side, lockers and the telephone on the other
for i in range(4): rack(R, -2.0 - i * .64, .42, 0, 2.05, .60, .76, 21 + i)
for i in range(4): x = 2.0 + i * .52; bx(R, (x, 1.0, .20), (.50, 1.9, .36), 'paint', (.12, .15, .22), .010); bx(R, (x, 1.02, .386), (.46, 1.80, .012), 'paint', (.15, .19, .27), .006); bx(R, (x + .16, 1.05, .40), (.02, .15, .022), 'steel', r=.004); bx(R, (x, 1.66, .393), (.16, .05, .003), 'plastic', IVORY, 0); [bx(R, (x, y, .3928), (.24, .010, .003), 'rubber', BLACK, 0) for y in (1.80, 1.77, .25, .22)]
R.block(1.74, 3.84, 0, .42); handset(R, 1.25, 1.45, .024); ext(R, 4.15, .16, (0, 1)); R.block(4.0, 4.3, 0, .28); ext(R, -4.75, .16, (0, 1)); R.block(-4.9, -4.6, 0, .28); headset(R, 6.0, .90, 3.5, 60); mug(R, 5.9, .92, 6.3)
E_ = [e for e in eyes(-X, X, D, H, 46) if abs(e[0]) < X - max(0, e[2] - 7.0)] + [(0, 1.38, 3.7), (.3, 1.3, 3.6), (-.3, 1.4, 3.8)] + [(x, 1.66, z) for x in (-4, -1.8, 1.8, 4) for z in (1.2, 3.0, 5.6, 7.6)]
A['views'] = [[[0, 1.47, 3.6], [0, 1.1, 10]], [[5.2, 1.75, .9], [-1.4, 1.0, 8.0]], [[-1.4, 1.66, 8.0], [1.2, 1.2, 0]], [[0, 1.66, .8], [0, 1.2, 7]]]
bake(R, 'bridge_ca', out(), E_)
