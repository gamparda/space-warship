"""The stair tower through all five decks, one piece.   blender -b --factory-startup --python room_stairs.py -- ../game/godot/models
Door of a deck at x = 0, z = 0, room to +z like every other room; deck 5 at y = 10 ... deck 1 at y = -10. From a landing the right flight goes up, the left one down."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_more import *
R = Room(77); A = R.A; W, D = 2.55, 5.6; HI, LO, FR = (.66, .67, .66), (.15, .165, .18), (.20, .21, .23); LINE = [(.05, .17, .36), (.09, .30, .12), (.62, .20, .035), (.42, .07, .22), (.10, .12, .45)]; Y0, Y1 = -10., 13.0; A['gain'] = 4.6; DK = (0, 1, 2, 3, 4)
if PLAN: DK = (2, 3); Y0, Y1 = -5., 2.95; HI, LO, FR = (.62, .68, .60), (.10, .15, .15), (.15, .20, .19); LINE[2:4] = (.05, .30, .29), (.62, .40, .035)          # the destroyer has two decks
if PLAN == '_ca': DK = (1, 2, 3); Y1 = 7.95; HI, LO, FR = (.58, .59, .59), (.075, .10, .155), (.13, .16, .21); LINE[1:4] = (.07, .19, .48), (.62, .30, .04), (.55, .075, .04)
if PLAN == '_sn': DK = (1, 2, 3); Y1 = 7.95; HI, LO, FR = (.40, .41, .36), (.085, .09, .08), (.12, .125, .11); LINE[1:4] = (.24, .33, .10), (.50, .07, .035), (.60, .42, .05)
if PLAN == '_cv': DK = (1, 2, 3); Y1 = 7.95; HI, LO, FR = (.54, .54, .50), (.13, .125, .11), (.17, .165, .15); LINE[1:4] = (.05, .34, .22), (.04, .24, .50), (.70, .36, .03)
if PLAN == '_st': DK = (1, 2, 3); Y1 = 7.95; HI, LO, FR = (.66, .65, .61), (.11, .13, .14), (.20, .21, .21); LINE[1:4] = (.36, .16, .30), (.03, .36, .38), (.72, .44, .03)
YS = [10 - 5 * i for i in DK][::-1]
L0, L1, S0, S1 = 1.25, 4.5, .28, 1.42; N = 13             # landings end at z = L0 and begin again at L1; flights run between, x from S0 to S1 on either side
# the shaft
for a, b in (((-W, 0), (W, 0)), ((W, 0), (W, D)), ((W, D), (-W, D)), ((-W, D), (-W, 0))):
    near = a[1] == b[1] == 0; hs = [(W - .6, W + .6, y, y + 2.1) for y in YS] if near else []; A_, d, n, L, rot = frame(a, b); R.wall(a, b, Y0, Y1, 'rubber', BLACK, hs, cut=99)
    for i in range(int((Y1 - Y0) / 1.25) + 1):
        y0 = Y0 + i * 1.25; y1 = min(Y1, y0 + 1.25) - .012
        if y1 - y0 < .1: continue
        k = 3 if L > 5.2 else 2
        for j in range(k):
            s0, s1 = j * L / k + .005, (j + 1) * L / k - .005; seg = [(s0, s1)]
            for h in hs:
                if y0 < h[3] + .1 and y1 > h[2]: seg = [q for s_ in seg for q in ((s_[0], min(s_[1], h[0] - .12)), (max(s_[0], h[1] + .12), s_[1])) if q[1] - q[0] > .05]
            for q0, q1 in seg:
                f = RN.uniform(.94, 1.05); o = [A_ + d * x + Y * y for x, y in ((q0, y0), (q1, y0), (q1, y1), (q0, y1))]; e = .012; m = [A_ + d * x + Y * y + n * .022 for x, y in ((q0 + e, y0 + e), (q1 - e, y0 + e), (q1 - e, y1 - e), (q0 + e, y1 - e))]; R.add(o + m, [[4, 5, 6, 7]] + [[g, (g + 1) % 4, 4 + (g + 1) % 4, 4 + g] for g in range(4)], 'paint', tuple(v * f for v in (HI if i % 4 else HI)), smooth=False)
R.deck(-W, W, 0, D, Y1, 'panel', up=False, tint=HI, cut=99)
for i, y in ((i, 10 - 5 * i) for i in DK):
    line = LINE[i]; last, first = i == DK[-1], i == DK[0]; P = dict(mat='steel', tint=(.55, .56, .58))
    # landing at the door, landing half way up
    for z0, z1, h, on in ((0, L0, y, True), (L1, D, y + 2.5, not first)):
        if not on: continue
        if h == Y0: R.deck(-W, W, 0, D, h, 'rubber', tint=(1.4, 1.4, 1.4), cut=99); continue
        R.box((0, h - .06, (z0 + z1) / 2), (2 * W, .12, z1 - z0), 'rubber', (1.4, 1.4, 1.4), .006); R.box((0, h - .13, z1 - .05 if z0 == 0 else z0 + .05), (2 * W, .22, .10), 'paint', FR, .006); hazard(R, (-W + .1, z1 - .085 if z0 == 0 else z0 + .085), (W - .1, z1 - .085 if z0 == 0 else z0 + .085), h + .001)
        for x in (-1.4, 0, 1.4): R.box((x, h - .17, (z0 + z1) / 2), (.08, .10, z1 - z0), 'paint', FR, 0)
    # flights: right side up from the door, left side up from half way back to the next door
    if not first:
        for s, za, zb, h in ((1, L0, L1, y), (-1, L1, L0, y + 2.5)):
            x = s * (S0 + S1) / 2; w = S1 - S0
            for k in range(N): t0, t1 = k / N, (k + 1) / N; zc = za + (zb - za) * (t0 + t1) / 2; yy = h + 2.5 * t1; dz = abs(zb - za) / N; R.box((x, yy - .018, zc), (w, .036, dz + .03), 'steel', (.60, .61, .63), 0); R.box((x, yy + .0008, zc - math.copysign(dz * .42, zb - za)), (w - .04, .0016, .035), 'paint', YEL, 0)
            for q in (S0 - .03, S1 + .03):
                a, b = V((s * q, h - .02, za)), V((s * q, h + 2.5 - .02, zb)); u = (b - a).normalized(); v = V((1, 0, 0)).cross(u); v = v if v.y > 0 else -v; g = [a - v * .12, a + v * .10, b + v * .10, b - v * .12]; e = V((.025, 0, 0)); R.add([p - e for p in g] + [p + e for p in g], [[0, 1, 2, 3], [7, 6, 5, 4], [1, 5, 6, 2], [0, 3, 7, 4]], 'paint', line, smooth=False)
            for q in (S0 - .03,) + ((S1 + .03,) if True else ()):       # rails with posts
                a, b = V((s * q, h, za)), V((s * q, h + 2.5, zb)); R.pipe([a + Y * 1.0, b + Y * 1.0], .021, 'paint', YEL, n=9); R.pipe([a + Y * .55, b + Y * .55], .013, 'paint', YEL, n=7)
                for k in range(4): p = a + (b - a) * k / 3; R.pipe([p, p + Y * 1.0], .017, 'paint', YEL, n=7)
            A['floors'].append([s * S0 if s > 0 else -S1, S1 if s > 0 else -S0, min(za, zb), max(za, zb), h, h + 2.5, 'z' if zb > za else '-z'])
    # rails of the landing: between the flights, and where there is no flight
    gaps = [(-S0, S0)] + ([(S0, W)] if first else [(S1, W)]) + ([(-W, -S0)] if last else [(-W, -S1)])
    for a, b in gaps: rails(R, [(a + .03, y, L0 - .02), (b - .03, y, L0 - .02)], every=1.4, kick=False); R.block(a, b, L0 - .06, L0 + .02); A['blocks'][-1] += [y - .4, y + .6]
    if not first:
        for a, b in ((-S0, S0), (S1, W), (-W, -S1)): rails(R, [(a + .03, y + 2.5, L1 + .02), (b - .03, y + 2.5, L1 + .02)], every=1.4, kick=False); R.block(a, b, L1 - .02, L1 + .06); A['blocks'][-1] += [y + 2.1, y + 3.1]
        A['floors'].append([-W, W, L1, D, y + 2.5, y + 2.5])
    A['floors'] += [[-W, W, 0, L0, y, y], [-.6, .6, -.6, .1, y, y]]
    # door, number, lamps
    with put(R, at(0, y, 0)): surround(R, 'x', 0, -.22, .02, 1.2, 2.1, line); leaf(R, 'Slide%d' % i, 'x', 0, -.10, 1.2, 2.1, HI, line)
    A['pieces']['Slide%d' % i] = [0, y, -.10]
    R.sign('num%d' % i, (1.75, y + 1.65, .024), Z, w=.66); R.sign('deck%d' % i, (-1.70, y + 2.32, .024), Z, w=1.5); 
    if not first: R.sign('num%d' % i, (0, y + 2.5 + 1.5, D - .024), -Z, w=.9)
    for a, b, n_ in (((-.75, y + 2.88, .30), (.75, y + 2.88, .30), (0, -.75, .65)),): R.box((0, y + 2.92, .16), (1.7, .06, .34), 'paint', FR, .008); R.lamp(a, b, n_, .10, frame=False)
    if not first: R.box((0, y + 4.75, D - .14), (1.7, .06, .30), 'paint', FR, .008); R.lamp((-.75, y + 4.71, D - .22), (.75, y + 4.71, D - .22), (0, -.75, -.65), .10, frame=False)
    R.lamp((-W + .04, y + .2, .3), (-W + .04, y + .2, 1.1), X, .016, 'red', False, on=False); R.lamp((W - .04, y + .2, .3), (W - .04, y + .2, 1.1), -X, .016, 'red', False, on=False)
    if i % 2 == 0: 
        with put(R, at(-1.75, y, .03)): extinguisher(R, (0, .55, 0), Z)
    A['beacons'].append([1.9, y + 2.6, .2])
for x, r, t in ((-W + .12, .06, (.10, .30, .17)), (-W + .27, .04, RED), (W - .14, .075, GREY), (W - .31, .03, (.10, .20, .42))): R.pipe([(x, Y0, D - .10), (x, Y1, D - .10)], r, 'paint', t, n=12, caps=False); [R.box((x, y, D - .03), (.04, .03, .08), 'steel', r=0) for y in range(int(Y0) + 1, int(Y1), 2)]
g = np.random.default_rng(5); E_ = [(g.uniform(-W + .3, W - .3), y + h, g.uniform(.2, L0)) for y in YS for h in (.5, 1.2, 1.7) for _ in range(6)] + [(g.uniform(-W + .3, W - .3), y + 2.5 + h, g.uniform(L1, D - .2)) for y in YS[:-1] for h in (.5, 1.2, 1.7) for _ in range(6)] + [(s * .85, y + 2.5 * t + (0 if s > 0 else 2.5) + 1.6, L0 + (L1 - L0) * (t if s > 0 else 1 - t)) for y in YS[:-1] for s in (-1, 1) for t in (.1, .35, .6, .85)]
A['views'] = [[[-1.6, 1.66, .5], [.9, -1.6, 5]], [[1.9, -.9, 5.2], [-1.2, .4, 0]], [[0, -3.3, .3], [.4, -2.6, 5]]] if PLAN else [[[-1.6, 1.66, .5], [1.2, 1.9, 4]], [[1.9, 4.1, 5.2], [-1.2, 5.4, 0]], [[0, -8.3, .3], [.4, -7.6, 5]]]
bake(R, 'stairs' + PLAN, os.path.abspath(sys.argv[sys.argv.index('--') + 1]), E_)
