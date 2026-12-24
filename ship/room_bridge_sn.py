"""The bridge of the sniper: long, low and dark, built round one thing, the great sight that comes down the middle to the gunner's eye. Slits for windows; whoever steers sits beside it.   PLAN=_sn bash room_run.sh bridge_sn"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_bridge_parts import *
R = Room(64); A = R.A; X, D, H = 5.4, 12.0, 2.86; LO, HI, FR, LN = (.055, .06, .055), (.20, .21, .185), (.10, .105, .095), (.50, .07, .035); A['gain'] = 5.0; g = random.Random(12)
hull(R, [(-X, 0), (X, 0), (X, 9.0), (2.2, D), (-2.2, D), (-X, 9.0)], {1: [(7.0, 8.8)], 2: [(.25, 2.1), (2.3, 4.13)], 3: [(.2, 4.2)], 4: [(.25, 2.1), (2.3, 4.13)], 5: [(.2, 2.0)]}, H, LO, HI, FR, LN, 1.22, 1.92, 1.05, ceil=(.20, .21, .19), floor=(1.1, 1.05, .95), wiper=False)
A['floors'] += [[-X, X, 0, 9.0, 0, 0]] + [[-q, q, z, z + .4, 0, 0] for z, q in ((9.0 + i * .4, 5.4 - (i + 1) * .4 * 3.2 / 3.0) for i in range(7))]
frames(R, [(1.6, X), (4.4, X), (6.7, X), (8.9, X)], H, FR); ceiling(R, H, 8.9, ((4.9, .07), (4.72, .045), (4.58, .03)), ((.30, .30, .26), (.36, .22, .05), (.42, .05, .03)), (3.6,), 8)
for q in (-1, 1):
    for z0, z1 in ((.4, 1.4), (2.2, 4.0), (5.0, 6.4), (7.2, 8.6)): R.lamp((q * 2.6, H - .04, z0), (q * 2.6, H - .04, z1), (0, -1, 0), .055)
    vent(R, (q * 3.4, 2.44, .026), .7, .20); A['vents'].append([q * 3.4, 2.4, .06]); beacon(R, q * 1.7, H - .01, 1.0)
# ------------------------------------------------------------------ the sight: a tube as thick as a man along the ceiling, bent down to the eye
T0, GY = 5.55, 2.36; R.lathe((0, GY, 11.8), (0, 0, -1), [(.34, 0), (.34, .5), (.30, .52), (.30, 1.6), (.36, 1.62), (.36, 1.9), (.27, 1.94), (.27, 3.5), (.33, 3.52), (.33, 3.75), (.24, 3.8), (.24, 5.9), (.30, 5.92), (.30, 6.28), (.22, 6.32)], 'paint', (.15, .16, .14), 48, caps=(True, True))
for z in (10.2, 8.6, 7.0): DP.ring(R, (0, GY, z), (0, 0, 1), DP.rr(.345, .40, -.05, .05, .008), 'steel', (.5, .5, .48), n=44); [R.cyl((q * .30, GY + .24, z), (q * .42, H, z), .022, 'steel', n=10) for q in (-1, 1)]
for i in range(18): t = i * 2 * pi / 18; R.cyl((.31 * math.cos(t), GY + .31 * math.sin(t), 5.70), (.31 * math.cos(t), GY + .31 * math.sin(t), 5.86), .012, 'steel', n=8)
R.pipe([(0, GY, 5.66), (0, GY - .04, 5.46), (0, 2.12, 5.24), (0, 1.99, 5.13)], .105, 'paint', (.15, .16, .14), n=28, bend=.10)          # folded up, so that the slits are free
UP = Put(R, 0, .46, .10); UP.__enter__(); R.lathe((0, 1.56, 5.06), V((0, -.52, -.36)), [(.12, 0), (.15, .02), (.15, .13), (.11, .15)], 'steel', (.45, .45, .42), 28)
for q in (-1, 1):
    e = V((q * .045, 1.462, 4.955)); n = V((0, -.10, -1)).normalized(); R.lathe(e, n, [(.040, 0), (.040, .05), (.034, .055), (.034, .10), (.046, .13), (.030, .13), (.022, .06)], 'rubber', (1.3, 1.3, 1.3), 22, caps=(True, False)); R.lathe(e + n * .052, n, [(.024, 0), (0, .001)], 'glow', n=18, caps=(False, False))
    R.pipe([(q * .13, 1.60, 5.08), (q * .30, 1.58, 5.04), (q * .33, 1.42, 4.96)], .015, 'steel', n=12, bend=.05); R.pipe([(q * .325, 1.50, 4.99), (q * .335, 1.38, 4.945)], .022, 'rubber', BLACK, n=12); R.lathe((q * .15, 1.66, 5.10), (q, 0, 0), [(.05, 0), (.055, .01), (.055, .035), (.02, .04)], 'steel', DP.BRASS, 26)
UP.__exit__()
for q in (-1, 1): scr(R, (q * .64, 2.08, 5.30), (0, -.15, -1), .40, .24, 'eye' if q < 0 else 'wpn', (0, 1, -.15)); R.pipe([(q * .64, 2.20, 5.35), (q * .64, 2.42, 5.50), (q * .25, GY, 5.80)], .018, 'steel', n=10, bend=.08)
# the one who shoots is the captain: the chair stands at the eyepiece
captain(R, 4.35, FR, 1.05, .12, (.07, .075, .055)); plot(R, 7.35, FR, .44, .70, .52)
# to starboard the helm, to port range and wind of space; before them the slits
station(R, 1.35, 10.75, 5, ('sys', 'tac'), True, LO, 0, 1.5, (.07, .075, .06)); station(R, -1.35, 10.75, 6, ('eye', 'log'), False, LO, 0, 1.5, (.07, .075, .06))
for q, L in ((1, (('pwr', 1.9), ('sys', 4.2), ('tac', 6.5))), (-1, (('wpn', 1.9), ('eye', 4.2), ('log', 6.5)))):
    for i, (k, z) in enumerate(L): DP.desk(R, (q * 4.95, 0, z + 1.0), (-q, 0, 0), 1.86, (.085, .09, .078), 51 + i * 3 + q, .88, k); R.block(*sorted((q * X, q * 4.60)), z + .04, z + 1.96); chair(R, q * 3.98, z + 1.0, 90 * q + g.uniform(-14, 14), (.07, .075, .06), high=False)
    # firing tables on the wall between the desks: rows of small dials
    for z in (4.05, 6.35): bx(R, (q * 5.28, 1.80, z), (.18, .74, .22), 'paint', FR, .008); [DP.gauge(R, (q * 5.185, 2.06 - j * .19, z), (-q, 0, 0), .070, g.uniform(.15, .75)) for j in range(4)]
# the board of shots: what was hit and from how far, drawn by hand on dark glass
bx(R, (0, 2.42, .05), (3.0, .34, .04), 'plastic', (.03, .04, .04), .006); [line(R, [(-1.35 + i * .30, 2.33, .072), (-1.35 + i * .30, 2.52, .072)], (0, 0, 1), .006, 'glow') for i in range(4)]; line(R, [(-1.42, 2.34, .072), (-.38, 2.50, .072)], (0, 0, 1), .006, 'glow'); [line(R, [(.1 + i * .30, 2.33, .072), (.1 + i * .30, 2.52, .072)], (0, 0, 1), .006, 'glow') for i in range(3)]
for i in range(3): rack(R, -1.7 - i * .64, .42, 0, 2.05, .60, .76, 61 + i)
for i in range(3): x = 1.55 + i * .52; bx(R, (x, 1.0, .20), (.50, 1.9, .36), 'paint', (.10, .105, .09), .010); bx(R, (x, 1.02, .386), (.46, 1.80, .012), 'paint', (.13, .135, .115), .006); bx(R, (x + .16, 1.05, .40), (.02, .15, .022), 'steel', r=.004); bx(R, (x, 1.66, .393), (.16, .05, .003), 'plastic', IVORY, 0)
R.block(1.29, 2.85, 0, .42); handset(R, 1.0, 1.45, .024); ext(R, 3.15, .16, (0, 1)); R.block(3.0, 3.3, 0, .28); mug(R, 1.7, 1.955, .2, (.5, .5, .46)); headset(R, 4.75, .88, 3.9, 50); books(R, 2.15, 1.955, .16, .30, 4)
E_ = [e for e in eyes(-X, X, D, H, 46) if abs(e[0]) < X - max(0, e[2] - 8.6) * 1.05] + [(0, 1.32, 4.35), (.3, 1.3, 4.3), (-.3, 1.4, 4.4)] + [(x, 1.66, z) for x in (-3.2, -1.4, 1.4, 3.2) for z in (1.2, 3.0, 5.8, 8.4)]
A['views'] = [[[0, 1.42, 4.2], [0, 1.15, 10]], [[3.9, 1.72, .9], [-1.2, 1.1, 8.0]], [[-2.0, 1.66, 8.6], [1.0, 1.3, 2]], [[0, 1.66, .8], [0, 1.4, 7]]]
bake(R, 'bridge_sn', out(), E_)
