"""The bridge of the destroyer: seven people within arm's reach of each other, windows across the bow, the captain's chair in the middle.   PLAN=_dd bash room_run.sh bridge_dd
Door at the origin, the bow towards +z; starboard is -x."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_command_parts import *
import room_drive_parts as DP
R = Room(61); A = R.A; X0, X1, D, H = -4.4, 4.4, 8.4, 2.56; LO, HI, FR, TEAL = (.085, .125, .125), (.36, .42, .40), (.12, .165, .16), (.05, .30, .29); A['gain'] = 2.7; A['glass'] = []; SILL, TOP = .94, 2.10
W = [(X0, 0), (X1, 0), (X1, 6.0), (2.5, D), (-2.5, D), (X0, 6.0)]; g = random.Random(4)
WIN = {1: [(4.1, 5.75)], 2: [(.16, 2.90)], 3: [(.16, 2.42), (2.58, 4.84)], 4: [(.16, 2.90)], 5: [(.25, 1.9)]}
R.add([(x, 0, z) for x, z in W], [[5, 4, 3, 2, 1, 0]], 'rubber', (1.25, 1.35, 1.35), smooth=False); R.add([(x, H, z) for x, z in W], [[0, 1, 2, 3, 4, 5]], 'panel', (.42, .47, .45), smooth=False)
A['floors'] += [[X0, X1, 0, 6.0, 0, 0], [-.5, .5, -.4, .1, 0, 0]] + [[-q, q, z, z + .4, 0, 0] for z, q in ((6.0 + i * .4, 4.4 - (i + 1) * .4 * 1.9 / 2.4) for i in range(6))]
def bx(c, d, m, t=WHITE, r=.004, rot=None): R.box(c, d, m, t, r, rot, 1)
# ------------------------------------------------------------------ walls and windows
for k in range(6):
    a, b = V((W[k][0], 0, W[k][1])), V((W[(k + 1) % 6][0], 0, W[(k + 1) % 6][1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); rot = Matrix((d, Y_ := V((0, 1, 0)), n)).transposed(); door = [(-X0 - .5, -X0 + .5, 0, 2.1)] if k == 0 else []; win = [(p, q, SILL, TOP) for p, q in WIN.get(k, [])]; P = lambda s, y, o=0.: a + d * s + Y_ * y + n * o
    R.wall(W[k], W[(k + 1) % 6], 0, H, 'rubber', BLACK, door + win, cut=2.4); c = max(1, round(L / 1.1)); w = L / c
    for i in range(c):
        for y0, y1, t in ((.12, SILL - .07, LO), (SILL, 2.13, HI), (2.16, H - .01, HI)):
            seg = [(i * w + .005, (i + 1) * w - .005)]
            for h in door + win:
                if y0 < h[3] + .05 and y1 > h[2] - .05: seg = [q for s_ in seg for q in ((s_[0], min(s_[1], h[0] - .09)), (max(s_[0], h[1] + .09), s_[1])) if q[1] - q[0] > .04]
            for s0, s1 in seg:
                bx(P((s0 + s1) / 2, (y0 + y1) / 2, .012), (s1 - s0, y1 - y0, .024), 'paint', tuple(q * g.uniform(.94, 1.05) for q in t), .005, rot)
                if s1 - s0 > .4 and y1 - y0 > .5: [screw(R, P(s, y, .024), n, .007) for s in (s0 + .05, s1 - .05) for y in (y0 + .05, y1 - .05)]
    for s0, s1 in ([(0, L)] if not door else [(0, door[0][0] - .09), (door[0][1] + .09, L)]): m = (s0 + s1) / 2; bx(P(m, SILL - .035, .016), (s1 - s0, .06, .03), 'paint', TEAL, .004, rot); bx(P(m, .06, .012), (s1 - s0, .115, .024), 'steel', r=.003, rot=rot); R.lamp(P(s0 + .15, .135, .032), P(s1 - .15, .135, .032), n, .018, 'red', False)
    for p, q, y0, y1 in win:                               # thick frame, deep reveal, a pane, bolts
        m, l, h = (p + q) / 2, q - p, y1 - y0
        for y in (y0, y1): bx(P(m, y, -.06), (l + .16, .09, .24), 'paint', FR, .010, rot); [R.lathe(P(p + .10 + i * (l - .2) / 5, y, .06), n, [(.014, 0), (.014, .008), (.009, .011)], 'steel', n=6) for i in range(6)]
        for s in (p, q): bx(P(s, (y0 + y1) / 2, -.06), (.09, h + .08, .24), 'paint', FR, .010, rot); [R.lathe(P(s, y0 + .2 + i * (h - .4) / 2, .06), n, [(.014, 0), (.014, .008), (.009, .011)], 'steel', n=6) for i in range(3)]
        bx(P(m, y0 + .055, -.05), (l - .09, .02, .20), 'rubber', (1.5, 1.5, 1.5), 0, rot); A['glass'].append([[round(v, 3) for v in P(s, y, -.10)] for s, y in ((p + .04, y0 + .04), (q - .04, y0 + .04), (q - .04, y1 - .04), (p + .04, y1 - .04))])
        with_ = rot @ V((0, 0, 1)); R.pipe([P(p + .12, y0 + .075, -.02), P(p + .12 + l * .42, y0 + .16, -.055)], .008, 'steel', n=8); bx(P(p + .12 + l * .42, y0 + .20, -.06), (.44, .018, .012), 'rubber', BLACK, 0, rot @ Matrix.Rotation(.16, 3, 'Z'))          # wiper
        A.setdefault('views', [])
# door
for q in (-1, 1): bx((q * .535, 1.05, -.03), (.07, 2.1, .16), 'steel', r=.006); bx((q * .62, 1.09, .02), (.10, 2.28, .05), 'paint', TEAL, .008)
bx((0, 2.135, -.03), (1.14, .07, .16), 'steel', r=.006); bx((0, 2.24, .02), (1.34, .12, .05), 'paint', TEAL, .008); bx((0, -.012, -.06), (1.0, .03, .16), 'steel', r=.003)
R.piece = 'Slide'; A['pieces']['Slide'] = [0, 0, -.06]; bx((0, 1.045, -.06), (1.05, 2.088, .05), 'paint', HI, .008)
for q in (-1, 1): bx((0, .15, -.06 + q * .026), (.92, .22, .004), 'steel', r=.001); bx((0, 1.50, -.06 + q * .027), (.32, .48, .006), 'steel', r=.002); bx((0, 1.50, -.06 + q * .0295), (.27, .43, .005), 'plastic', (.05, .07, .09), .002); bx((.36, 1.05, -.06 + q * .036), (.05, .22, .022), 'steel', r=.006); bx((0, .905, -.06 + q * .0262), (1.05, .06, .0015), 'paint', TEAL, 0)
R.piece = ''; bx((.78, 1.18, .035), (.10, .16, .025), 'plastic', DARK, .006); bx((.78, 1.21, .049), (.07, .045, .003), 'glow', r=0)
# ------------------------------------------------------------------ overhead: frames, pipes, trays, lamps
for z, x in ((1.0, 4.4), (2.95, 4.4), (5.0, 4.4)):
    bx((0, H - .09, z), (2 * x, .18, .13), 'paint', FR, .012); bx((0, H - .185, z), (2 * x, .02, .20), 'paint', FR, .004)
    for q in (-1, 1): bx((q * (x - .07), H / 2, z), (.14, H, .13), 'paint', FR, .012); bx((q * (x - .30), H - .30, z), (.42, .03, .10), 'paint', FR, .003, Matrix.Rotation(q * -.785, 3, 'Z')); [screw(R, (q * (x - .14), y, z), (-q, 0, 0), .010) for y in (.3, 1.2, 1.9)]
for q in (-1, 1):
    for x, r, t in ((3.95, .055, (.60, .62, .55)), (3.80, .035, (.10, .30, .17)), (3.70, .022, (.50, .05, .03))): R.pipe([(q * x, H - .25 - r, .0), (q * x, H - .25 - r, 5.5)], r, 'paint', t, n=12, caps=False); [bx((q * x, H - .24, z), (.03, .06, .03), 'steel', r=0) for z in (.5, 1.9, 4.0)]
    tray(R, (q * 1.95, H - .21, .1), (q * 1.95, H - .21, 5.8), .26, 8, 3 + q); R.lamp((q * .95, H - .04, .45), (q * .95, H - .04, 2.4), (0, -1, 0), .11); R.lamp((q * 2.9, H - .04, 3.3), (q * 2.9, H - .04, 4.7), (0, -1, 0), .09)
R.lamp((-.75, H - .04, 4.1), (.75, H - .04, 4.1), (0, -1, 0), .09); [R.lamp((q * 1.0, H - .04, 6.55), (q * 2.3, H - .04, 6.55), (0, -1, 0), .08) for q in (-1, 1)]; beacon(R, 0, H - .01, 1.9); vent(R, (-2.4, 2.30, .026), .7, .22); vent(R, (2.4, 2.30, .026), .7, .22)
A['vents'] += [[2.4, 2.3, .06], [-2.4, 2.3, .06]]
bx((0, 2.35, D - .20), (3.3, .32, .10), 'paint', DARK, .012, Matrix.Rotation(-.22, 3, 'X')); scr(R, (0, 2.35, D - .272), (0, -.218, -.976), 1.70, .266, 'banner', (0, .976, -.218))
for q, k in ((-1, 'eye'), (1, 'tac')): scr(R, (q * 1.26, 2.35, D - .272), (0, -.218, -.976), .50, .27, k, (0, .976, -.218))
# ------------------------------------------------------------------ the captain: a round step, the chair with its two arm consoles
CZ = 3.35; R.lathe((0, 0, CZ), (0, 1, 0), [(.98, 0), (.98, .095), (.955, .12)], 'steel', (.6, .62, .62), 48, caps=(False, False)); R.lathe((0, .12, CZ), (0, 1, 0), [(.955, 0), (0, .001)], 'rubber', (1.6, 1.6, 1.6), 48, caps=(False, False)); R.lathe((0, .055, CZ), (0, 1, 0), [(.983, -.012), (.983, .012)], 'glow', n=48, caps=(False, False)); A['step'] = [0, CZ, .96, .12]; A['chair'] = [0, .12, CZ]
with Put(R, 0, .12, CZ):
    R.lathe((0, 0, 0), (0, 1, 0), [(.30, 0), (.30, .02), (.12, .05), (.09, .10), (.09, .36), (.20, .40)], 'steel', (.5, .52, .54), 28); bx((0, .43, .02), (.60, .10, .58), 'plastic', DARK, .03); R.box((0, .505, .03), (.52, .09, .52), 'plastic', (.16, .10, .06), .035, seg=3)
    R.box((0, .94, -.29), (.54, .80, .12), 'plastic', DARK, .04, Matrix.Rotation(-.12, 3, 'X'), 3); [R.box((0, y, -.215 - (y - .6) * .12), (.46, .22, .07), 'plastic', (.16, .10, .06), .03, Matrix.Rotation(-.12, 3, 'X'), 3) for y in (.68, .92, 1.16)]
    for q in (-1, 1):
        bx((q * .37, .60, .02), (.13, .30, .50), 'paint', FR, .02); R.box((q * .37, .765, .02), (.15, .045, .54), 'plastic', (.10, .065, .04), .018, seg=3)
        with Put(R, q * .39, .80, .37, 0):
            r3 = Matrix.Rotation(.62, 3, 'X'); bx((0, -.02, 0), (.26, .03, .20), 'plastic', DARK, .008, r3); [R.box(r3 @ V(((i - 2) * .042, .002, -.055 + j * .045)) + V((0, -.012, 0)), (.030, .010, .030), 'glow' if (i + j * 2) % 7 == 0 else 'plastic', (.75, .74, .68) if (i + j) % 3 else (.62, .24, .03), .002, r3, 1) for i in range(5) for j in range(3)]
    R.pipe([(.37, .785, .20), (.37, .86, .20)], .012, 'steel', n=10); R.lathe((.37, .86, .20), (0, 1, 0), [(.018, 0), (.026, .015), (.020, .045), (0, .052)], 'plastic', (.62, .05, .03), 16)
A['posts'].append([0, CZ, .36]); bx((0, .002, CZ - 1.35), (.8, .004, .5), 'steel', r=0)
# ------------------------------------------------------------------ the plot, low enough to look over
A['holo'] = [0, .80, 5.12]; A['holo_k'] = .40; R.lathe((0, 0, 5.12), (0, 1, 0), [(.36, 0), (.36, .04), (.22, .10), (.20, .36), (.46, .50), (.62, .53), (.64, .56), (.60, .585), (.54, .575)], 'paint', FR, 44, caps=(True, False)); R.lathe((0, .57, 5.12), (0, 1, 0), [(.545, 0), (.50, .004)], 'glow', n=44, caps=(False, False)); R.lathe((0, .572, 5.12), (0, 1, 0), [(.50, 0), (0, .0005)], 'plastic', (.015, .03, .04), 44, caps=(False, False)); A['posts'].append([0, 5.12, .60])
for i in range(6): t = i * pi / 3 + .3; R.box((.625 * math.cos(t), .565, 5.12 + .625 * math.sin(t)), (.05, .03, .09), 'steel', r=.004, rot=Matrix.Rotation(-t, 3, 'Y'))
# ------------------------------------------------------------------ helm and guns, right under the window
def station(x, z, seed, kinds, stick):
    with Put(R, x, 0, z):
        w = 1.72; bx((0, .36, .12), (w, .60, .50), 'paint', LO, .014); bx((0, .06, .12), (w - .1, .12, .42), 'paint', DARK, .004); bx((0, .36, -.134), (w - .5, .44, .008), 'paint', tuple(q * 1.7 for q in LO), .004); r3 = Matrix.Rotation(-.22, 3, 'X'); bx((0, .715, .06), (w + .04, .045, .66), 'paint', DARK, .014, r3); q_ = random.Random(seed); T = lambda a, b, c=0.: V((0, .7375, .06)) + r3 @ V((a, .002 + c, b))
        for i, k in enumerate(kinds): m = (i - 1) * .55; bx(T(m, .16, .055), (.50, .10, .29), 'plastic', DARK, .010, r3); nn = r3 @ V((0, .88, -.475)); uu = r3 @ V((0, .475, .88)); R.box(T(m, .14, .165) - nn.normalized() * .075, (.47, .285, .09), 'plastic', DARK, .008, Matrix((r3 @ V((1, 0, 0)), uu.normalized(), nn.normalized())).transposed()); scr(R, T(m, .14, .165), nn, .42, .235, k, uu)
        for i in range(17):
            for j in range(2):
                if q_.random() < .8: R.box(T(-.44 - i * .043 if i < 8 else .44 + (i - 8) * .043, -.10 - j * .055, .010), (.030, .018, .034), 'glow' if q_.random() < .12 else 'plastic', q_.choice(((.75, .74, .68), (.75, .74, .68), (.12, .13, .14), (.62, .24, .03), (.10, .30, .5))), .003, r3, 1)
        if stick: R.lathe(T(0, -.13), r3 @ V((0, 1, 0)), [(.07, 0), (.06, .02), (.022, .035), (.018, .15), (.030, .16), (.030, .19), (0, .20)], 'plastic', DARK, 20); [R.pipe([T(q * .012, -.13, .17), T(q * .11, -.13, .17), T(q * .13, -.13, .23)], .014, 'plastic', DARK, n=10, bend=.03) for q in (-1, 1)]; [R.pipe([T(-.27 + q * .05, -.14), T(-.27 + q * .05, -.11, .13)], .008, 'steel', n=8) for q in (0, 1)]; [R.lathe(T(-.27 + q * .05, -.11, .13), (0, 1, 0), [(.018, 0), (.02, .03), (0, .036)], 'plastic', ((.62, .05, .03), (.8, .5, .03))[q], 14) for q in (0, 1)]
        else: [R.lathe(T(q * .16, -.12), r3 @ V((0, 1, 0)), [(.035, 0), (.030, .02), (.016, .03), (.014, .11), (.024, .12), (.024, .17), (0, .18)], 'plastic', DARK if q < 0 else (.40, .04, .03), 18) for q in (-1, 1)]; keyboard(R, *T(0, -.13, .004), 0)
        block(R, -w / 2, w / 2, -.26, .40); chair(R, 0, -.70, 0, (.10, .13, .13))
station(-1.18, 7.62, 5, ('wpn', 'eye', 'log'), False); station(1.18, 7.62, 9, ('sys', 'pwr', 'tac'), True)
mug(R, 1.86, .80, 7.40); headset(R, -1.92, .80, 7.36, 40)
# ------------------------------------------------------------------ along the sides: sensors and signals to port, guns and engines to starboard
for q, k0, sd in ((1, 'tac', 21), (-1, 'pwr', 34)):
    for z, k in ((1.98, k0), (3.98, 'log' if q > 0 else 'wpn')):
        DP.desk(R, (q * 3.98, 0, z), (-q, 0, 0), 1.72, (.13, .175, .17), sd + int(z), .86, k); R.block(*sorted((q * 4.4, q * 3.62)), z - .88, z + .88)
        chair(R, q * 3.02, z + .05, 90 * q + g.uniform(-14, 14), (.10, .13, .13), high=False)
    headset(R, q * 3.86, .93, 2.92, 60 * q)
    bx((q * 4.24, 1.80, 2.95), (.24, .50, .36), 'paint', FR, .012); [DP.gauge(R, (q * 4.115, 1.92 - j * .16, 2.86 + i * .17), (-q, 0, 0), .062, g.uniform(.2, .7)) for i in range(2) for j in range(2)]
# aft: a rack, lockers, telephone, what is needed in a hurry
rack(R, 1.62, .40, 0, 2.02, .60, .72, 11); rack(R, 2.24, .40, 0, 2.02, .60, .72, 12)
for i in range(3): x = -1.62 - i * .5; bx((x, 1.0, .20), (.48, 1.9, .36), 'paint', (.13, .19, .18), .010); bx((x, 1.02, .386), (.44, 1.80, .012), 'paint', (.15, .22, .21), .006); bx((x + .15, 1.05, .40), (.02, .15, .022), 'steel', r=.004); bx((x, 1.66, .393), (.16, .05, .003), 'plastic', IVORY, 0); [bx((x, y, .3928), (.24, .010, .003), 'rubber', BLACK, 0) for y in (1.80, 1.77, .25, .22)]
R.block(-2.90, -1.36, 0, .40); handset(R, -1.05, 1.45, .024); ext(R, -3.35, .16, (0, 1)); R.block(-3.5, -3.2, 0, .28); ext(R, 3.05, .16, (0, 1)); R.block(2.9, 3.2, 0, .28); mug(R, -1.8, 1.96, .22, (.62, .24, .05))
# the sighting scope that comes down from the ceiling behind the captain
with Put(R, -1.52, 0, 2.05, 0):
    R.cyl((0, 1.62, 0), (0, H, 0), .085, 'steel', (.6, .63, .65), n=28); R.lathe((0, H - .10, 0), (0, 1, 0), [(.16, 0), (.17, .02), (.17, .08), (.12, .10)], 'paint', FR, 28); R.lathe((0, 1.40, 0), (0, 1, 0), [(.10, 0), (.125, .02), (.125, .24), (.09, .27)], 'paint', FR, 28); R.lathe((0, 1.54, -.10), (0, 0, -1), [(.07, 0), (.07, .06), (.055, .07), (.055, .13), (.038, .13), (.034, .06)], 'rubber', (1.4, 1.4, 1.4), 22, caps=(True, False)); R.lathe((0, 1.54, -.165), (0, 0, -1), [(.036, 0), (0, .001)], 'glow', n=20, caps=(False, False))
    for q in (-1, 1): R.pipe([(q * .11, 1.50, 0), (q * .27, 1.50, 0), (q * .33, 1.40, -.02)], .016, 'steel', n=12, bend=.05); R.pipe([(q * .285, 1.47, -.005), (q * .34, 1.385, -.022)], .023, 'rubber', BLACK, n=12)
A['posts'].append([-1.52, 2.05, .16])
E_ = [e for e in eyes(X0, X1, D, H, 34) if abs(e[0]) < 4.4 - max(0, e[2] - 5.8) * .8] + [(0, 1.32, CZ), (0, 1.40, CZ + .1), (.3, 1.3, CZ), (-.3, 1.3, CZ)] + [(x, 1.66, z) for x in (-2.2, 0, 2.2) for z in (1.2, 2.6, 4.2, 6.3)]
A['views'] = [[[0, 1.42, CZ - .1], [0, 1.1, 8]], [[3.1, 1.7, .9], [-1.2, 1.0, 6.5]], [[-1.0, 1.66, 6.4], [.8, 1.2, 0]], [[0, 1.66, 1.0], [0, 1.2, 6]]]
bake(R, 'bridge_dd', out(), E_)
