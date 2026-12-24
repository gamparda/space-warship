"""The dome of deck 5: a dark lounge under sixteen ribs, open to the stars. Brass, walnut and midnight blue."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deck5_kit import *
import deck5_kit as K
R = begin(52); RN = K.RN; A = R.A; X0, X1, Z1, H, ZC = -11.7, 11.7, 17.4, 3.2, 8.7; NAVY = (.045, .075, .17); WALN = (.22, .095, .038); RD, Y0, HD_ = 7.9, 3.62, 5.6
B2 = [(.10, .95, WALN), (.97, 1.03, BRASS, 'steel'), (1.05, 2.55, NAVY, 'cloth'), (2.57, 2.61, BRASS, 'steel'), (2.63, H, WALN)]
lining((X0, 0), (X1, 0), H, B2, [(-.5 - X0, .5 - X0, 0, 2.1)], 1.3); lining((X1, 0), (X1, Z1), H, B2, panel=1.3); lining((X1, Z1), (X0, Z1), H, B2, panel=1.3); lining((X0, Z1), (X0, 0), H, B2, panel=1.3)
R.deck(X0, X1, 0, Z1, 0, 'cloth', tint=(.10, .13, .25)); cove([(X0, 0), (X1, 0), (X1, Z1), (X0, Z1)], (-.65, .65), BRASS); doorway(WALN); R.floor(X0, X1, 0, Z1)
def pol(r, t, y=0): return V((math.cos(t) * r, y, ZC + math.sin(t) * r))
# ceiling with its round opening
N = 96; IN, OUT = [], []
for i in range(N):
    t = i * 2 * pi / N; c, s = math.cos(t), math.sin(t); k = min(abs(X1 / c) if abs(c) > 1e-6 else 99, abs(ZC / s) if abs(s) > 1e-6 else 99); IN.append(pol(RD, t, H)); OUT.append(pol(k, t, H))
for i in range(N):
    j = (i + 1) % N; m = 3; L0 = [IN[i].lerp(OUT[i], k / m) for k in range(m + 1)]; L1 = [IN[j].lerp(OUT[j], k / m) for k in range(m + 1)]
    for k in range(m): R.add([L0[k], L0[k + 1], L1[k + 1], L1[k]], [[0, 1, 2, 3]], 'paint', (.05, .065, .11), smooth=False)
for t in [q * pi / 2 + pi / 4 for q in range(4)]: c = V((X1 * math.copysign(1, math.cos(t)), H, ZC + ZC * math.copysign(1, math.sin(t)))); k = [v for v in OUT if abs(v.x - c.x) < 1.2 and abs(v.z - c.z) < 1.2]; a = max(k, key=lambda v: abs(v.x) - abs(v.z - ZC)); b = min(k, key=lambda v: abs(v.x) - abs(v.z - ZC)); f = [a, c, b]; R.add(f if (f[1] - f[0]).cross(f[2] - f[0]).y < 0 else f[::-1], [[0, 1, 2]], 'paint', (.05, .065, .11), smooth=False)
R.lathe((0, 0, ZC), (0, 1, 0), [(RD + .02, H - .06), (RD + .02, H - .10), (RD - .14, H - .10), (RD - .16, H - .06), (RD - .16, Y0), (RD - .10, Y0 + .06), (RD + .22, Y0 + .06)], 'steel', (.42, .46, .52), 96, caps=(False, False))
torus((0, H + .06, ZC), (0, 1, 0), RD - .19, .016, 'glow', n=96, m=6); torus((0, H + .30, ZC), (0, 1, 0), RD - .18, .022, 'steel', BRASS, 96, 8); [bolt(pol(RD - .16, i * pi / 32, H + .18), pol(RD, i * pi / 32) * -1 + V((0, 0, 2 * ZC)) - V((0, 0, ZC)) if False else V((-math.cos(i * pi / 32), 0, -math.sin(i * pi / 32))), .014, BRASS) for i in range(64)]
# the ribs: sixteen meridians, four rings, a crown with its hatch
PH = [k * 80 / 14 for k in range(15)]; DP = lambda t, a, o=0: pol((RD + .02 + o) * math.cos(a), t, Y0 + .05 + (HD_ + o) * math.sin(a))
for i in range(16):
    t = i * pi / 8; up = [V((math.cos(t) * math.cos(math.radians(a)), math.sin(math.radians(a)), math.sin(t) * math.cos(math.radians(a)))) for a in PH]
    beam([DP(t, math.radians(a)) for a in PH], up, .13 if i % 4 else .20, .26, 'paint', (.10, .125, .17)); beam([DP(t, math.radians(a), -.135) for a in PH], up, .045, .02, 'steel', BRASS)
    for a in (22, 42, 60): n = -V((math.cos(t) * math.cos(math.radians(a)), math.sin(math.radians(a)), math.sin(t) * math.cos(math.radians(a)))); [bolt(DP(t, math.radians(a + d), -.13) + V((-math.sin(t), 0, math.cos(t))) * q * .045, n, .012) for d in (-1.2, 1.2) for q in (-1, 1)]
    # storm leaf, laid down outside
    with at(*pol(RD + .25, t + pi / 16, Y0 + .02), -math.degrees(t + pi / 16) + 90, 62): R.box((0, .55, 0), (2.5, 1.1, .10), 'paint', (.20, .22, .26), .02); [R.box((q * .8, .5, -.07), (.10, 1.0, .06), 'steel', r=.01) for q in (-1, 0, 1)]
for a in (22, 42, 60):
    a = math.radians(a); torus((0, Y0 + .05 + HD_ * math.sin(a), ZC), (0, 1, 0), (RD + .02) * math.cos(a), 0, 'paint', (.10, .125, .17), 96, sq=(.10, .055))
a = math.radians(80); torus((0, Y0 + .05 + HD_ * math.sin(a), ZC), (0, 1, 0), RD * math.cos(a), 0, 'paint', (.10, .125, .17), 64, sq=(.16, .14)); torus((0, Y0 - .10 + HD_ * math.sin(a), ZC), (0, 1, 0), RD * math.cos(a) - .05, .018, 'glow', n=64, m=6)
# ceiling lamps in the corners stay low: this is a place for dark-adapted eyes
for x in (-9.9, 9.9):
    for z in (1.6, 5.4, 12.0, 15.8): R.lamp((x - .9, H - .006, z), (x + .9, H - .006, z), (0, -1, 0), .08)
for x in (-5.5, 5.5): R.lamp((x - 1, H - .006, .62), (x + 1, H - .006, .62), (0, -1, 0), .07); R.lamp((x - 1, H - .006, Z1 - .62), (x + 1, H - .006, Z1 - .62), (0, -1, 0), .07)
for a, b, n in (((X0 + .2, .125, .042), (-.8, .125, .042), (0, 0, 1)), ((.8, .125, .042), (X1 - .2, .125, .042), (0, 0, 1)), ((X0 + .042, .125, .2), (X0 + .042, .125, Z1 - .2), (1, 0, 0)), ((X1 - .042, .125, .2), (X1 - .042, .125, Z1 - .2), (-1, 0, 0)), ((X0 + .2, .125, Z1 - .042), (X1 - .2, .125, Z1 - .042), (0, 0, -1))): redline(a, b, n)
# posts under the ring
for i in range(8):
    t = i * pi / 4 + pi / 8; p = pol(RD + .16, t); R.lathe(p, (0, 1, 0), [(.20, 0), (.21, .02), (.21, .07), (.15, .11), (.125, .15), (.12, H - .32), (.15, H - .26), (.20, H - .20), (.22, H - .10), (.22, H)], 'paint', (.10, .125, .17), 28); [torus(p + V((0, y, 0)), (0, 1, 0), .128, .011, 'steel', BRASS, 28, 8) for y in (.20, 1.05, H - .36)]; post(p.x, p.z, .22)

# ---------------------------------------- the floor: a compass of brass let into the carpet, the great armillary sphere at its centre
R.lathe((0, 0, ZC), (0, 1, 0), [(6.15, .000), (6.15, .006), (5.75, .006), (5.75, .000)], 'paint', WALN, 96, caps=(False, False)) if False else torus((0, .003, ZC), (0, 1, 0), 5.95, 0, 'paint', WALN, 96, sq=(.20, .003))
for r in (5.72, 6.18, 3.1): torus((0, .003, ZC), (0, 1, 0), r, 0, 'steel', BRASS, 96, sq=(.012, .0045))
for i in range(72): t = i * pi / 36; L_ = .30 if i % 6 == 0 else .12; R.box(pol(6.14 - L_ / 2, t, .006), (L_, .003, .014), 'steel', BRASS, 0, Matrix.Rotation(-t, 3, 'Y'))
for i in range(16):
    t = i * pi / 8; L_ = (5.4, 3.95, 4.5, 3.95)[i % 4]; w = .28 if i % 2 == 0 else .13; b = pol(3.15, t, .004); s = V((-math.sin(t), 0, math.cos(t)))
    for q in (-1, 1): f = [b, b + s * w * q, pol(L_, t, .004)]; R.add(f if (f[1] - f[0]).cross(f[2] - f[0]).y > 0 else f[::-1], [[0, 1, 2]], 'steel', BRASS if q > 0 else (.55, .36, .16), smooth=False)
with at(0, 0, ZC):
    R.lathe((0, 0, 0), (0, 1, 0), [(1.5, 0), (1.5, .16), (1.46, .18), (1.15, .18), (1.15, .32), (1.11, .34), (.45, .34), (.30, .42), (.20, .56), (.17, .80), (.22, .92), (.12, .98), (.10, 1.10)], 'paint', WALN, 72); [torus((0, y, 0), (0, 1, 0), r, .010, 'steel', BRASS, 72, 8) for r, y in ((1.49, .17), (1.14, .33), (.215, .92), (.20, .56))]; torus((0, .10, 0), (0, 1, 0), 1.503, .008, 'glow', n=72, m=5); post(0, 0, 1.5)
    C0 = V((0, 2.05, 0)); [R.pipe([(math.cos(t) * .12, 1.0, math.sin(t) * .12), (math.cos(t) * .75, 1.15, math.sin(t) * .75), (math.cos(t) * 1.05, 1.62, math.sin(t) * 1.05), (math.cos(t) * 1.06, 2.05, math.sin(t) * 1.06)], .026, 'steel', BRASS, 14, .35, 10) for t in [k * pi / 2 + pi / 4 for k in range(4)]]
    torus(C0, (0, 1, 0), 1.06, 0, 'steel', BRASS, 96, sq=(.055, .012)); [R.box(C0 + V((math.cos(t) * 1.06, .0135, math.sin(t) * 1.06)), (.07 if i % 5 == 0 else .035, .001, .004), 'rubber', BLACK, 0, Matrix.Rotation(-t, 3, 'Y')) for i, t in enumerate(k * pi / 60 for k in range(120))]
    with piece('Sphere', C0, dict(kind='spin', axis=[.39, .92, 0], rpm=.4)):
        ax = V((.39, .92, 0)).normalized(); R.cyl(C0 - ax * 1.0, C0 + ax * 1.0, .010, 'steel', BRASS, 12); [R.lathe(C0 + ax * q * .95, ax * q, [(.03, 0), (.035, .02), (.012, .06), (0, .10)], 'steel', BRASS, 18) for q in (-1, 1)]
        for k in range(3): v = ax.orthogonal(); v.rotate(Matrix.Rotation(k * pi / 3, 3, ax)); torus(C0, v, .92, 0, 'steel', BRASS, 80, sq=(.010, .022))
        torus(C0, ax, .92, 0, 'steel', BRASS, 80, sq=(.012, .035)); [torus(C0 + ax * q * .366, ax, .844, 0, 'steel', BRASS, 72, sq=(.008, .014)) for q in (-1, 1)]; e = ax.copy(); e.rotate(Matrix.Rotation(math.radians(23), 3, 'Z')); torus(C0, e, .885, 0, 'steel', COPPER, 80, sq=(.008, .05))
        for r, s_, t, m, c in ((.30, .035, .4, 'ceramic', (.5, .22, .10)), (.42, .052, 2.1, 'ceramic', (.85, .70, .40)), (.55, .058, 4.0, 'ceramic', (.06, .20, .55)), (.70, .044, 5.3, 'ceramic', (.62, .16, .06))): u = e.orthogonal().normalized(); w = e.cross(u); d = u * math.cos(t) + w * math.sin(t); torus(C0, e, r, .0025, 'steel', BRASS, 56, 5); p = C0 + d * r; R.lathe(p, (0, 1, 0), [(math.cos(q) * s_, math.sin(q) * s_) for q in [(-1 + k / 6) * pi / 2 for k in range(13)]], m, c, 22)
        R.lathe(C0, (0, 1, 0), [(math.cos(q) * .13, math.sin(q) * .13) for q in [(-1 + k / 8) * pi / 2 for k in range(17)]], 'glow', n=32)

# ---------------------------------------- couches to lie on, heads out, faces to the sky
def couch(t):
    """head towards -z, feet towards +z"""
    prof = [(-.95, .92), (-.72, .74), (-.35, .52), (0, .42), (.35, .45), (.62, .43), (.95, .30)]
    beam([(0, y - .10, z) for z, y in prof], (0, 1, 0), .60, .05, 'paint', WALN); beam([(0, y - .035, z) for z, y in prof], (0, 1, 0), .56, .09, 'cloth', t)
    for (za, ya), (zb, yb) in zip(prof, prof[1:]): n = V((0, zb - za, -(yb - ya))).normalized(); a = math.atan2(-(yb - ya), zb - za); c = V((0, (ya + yb) / 2 + .015, (za + zb) / 2)) + n * .012; R.box(c, (.55, .07, math.hypot(zb - za, yb - ya) - .012), 'cloth', dim(t), .030, Matrix.Rotation(a, 3, 'X'), 3); [R.lathe(c + V((q, 0, 0)) + n * .034, n, [(.012, 0), (.008, .004), (0, .005)], 'steel', BRASS, 9, caps=(False, False)) for q in (-.14, .14)]
    R.box((0, .93, -.80), (.40, .09, .20), 'cloth', dim(t, 1.5), .042, Matrix.Rotation(.75, 3, 'X'), 3)
    for q in (-1, 1): R.pipe([(q * .26, .01, -.62), (q * .26, .40, -.28), (q * .26, .33, .30), (q * .26, .01, .62)], .017, 'steel', BRASS, 12, .10); R.pipe([(q * .26, .36, .22), (q * .345, .42, .22), (q * .345, .64, .08), (q * .345, .70, -.36), (q * .26, .60, -.46)], .012, 'steel', BRASS, 10, .06); R.box((q * .345, .69, -.13), (.055, .025, .36), 'paint', WALN, .010, Matrix.Rotation(.14, 3, 'X')); R.cyl((q * .26 - .03, .012, q * 0 + .62), (q * .26 + .03, .012, .62), .012, 'rubber', n=10)
    R.pipe([(-.26, .02, -.62), (.26, .02, -.62)], .012, 'steel', BRASS, 10); R.pipe([(-.26, .02, .62), (.26, .02, .62)], .012, 'steel', BRASS, 10)
for i in range(12):
    t = i * pi / 6 + pi / 12
    if i in (8, 9): continue                                # the way in from the door
    p = pol(4.45, t)
    with at(p.x, 0, p.z, -math.degrees(t) - 90 + RN.uniform(-6, 6)):
        couch((.34, .085, .035) if i % 3 else (.07, .11, .22)); post(0, -.45, .42); post(0, .45, .38)
        if i % 3 == 0: R.box((.02, .56, -.05), (.60, .03, .55), 'cloth', (.42, .36, .27), .014, Matrix.Rotation(.22, 3, 'X')); R.box((.31, .36, -.05), (.02, .42, .52), 'cloth', (.42, .36, .27), .009)
        if i % 4 == 1:
            with at(.1, .515, .2, 30): book(.03, .20, .14, (.05, .1, .2)) if False else R.box((0, .012, 0), (.15, .024, .21), 'cloth', (.28, .06, .04), .003)
    q = pol(4.7, t + pi / 12)
    if i not in (7, 9, 2):
        with at(q.x, 0, q.z, RN.uniform(0, 90)):
            R.lathe((0, 0, 0), (0, 1, 0), [(.17, 0), (.17, .008), (.03, .025), (.018, .06), (.018, .44), (.04, .47), (.22, .475), (.225, .485), (.22, .495)], 'paint', WALN, 32); torus((0, .485, 0), (0, 1, 0), .226, .005, 'steel', BRASS, 36, 6); post(0, 0, .22)
            with at(-.08, .496, .05): (lambda: mug((.1, .2, .45)), lambda: mug(WARM), lambda: R.box((0, .012, 0), (.14, .024, .20), 'cloth', (.06, .15, .10), .003))[i % 3]()
            if i % 2: R.lathe((.09, .496, -.06), (0, 1, 0), [(.035, 0), (.038, .004), (.038, .08), (.034, .082)], 'ceramic', (.35, .20, .08), 20); R.lathe((.09, .56, -.06), (0, 1, 0), [(.020, 0), (.012, .03), (0, .05)], 'glow', n=10)

# ---------------------------------------- twin glasses on pillars, between the posts
def binocular():
    R.lathe((0, 0, 0), (0, 1, 0), [(.26, 0), (.27, .015), (.24, .04), (.09, .09), (.065, .15), (.055, 1.02), (.085, 1.05), (.085, 1.10), (.045, 1.12), (.045, 1.20)], 'paint', (.10, .125, .17), 32); torus((0, 1.075, 0), (0, 1, 0), .088, .007, 'steel', BRASS, 28, 7); [bolt((math.cos(t) * .21, .046, math.sin(t) * .21), (0, 1, 0), .012, BRASS) for t in [k * pi / 3 for k in range(6)]]
    with at(0, 1.34, 0, 0, -32):
        R.box((0, -.09, 0), (.10, .10, .12), 'steel', BRASS, .012); [R.box((q * .16, -.02, 0), (.014, .20, .10), 'steel', BRASS, .005) for q in (-1, 1)]; R.box((0, -.11, 0), (.33, .016, .10), 'steel', BRASS, .005)
        for q in (-1, 1): R.lathe((q * .075, 0, -.34), (0, 0, 1), [(.018, .012), (.030, 0), (.034, .01), (.034, .05), (.026, .06), (.026, .12), (.045, .15), (.052, .18), (.052, .28), (.062, .42), (.070, .64), (.076, .645), (.076, .70), (.070, .70), (.066, .62)], 'paint', (.04, .055, .09), 30, caps=(True, False)); R.lathe((q * .075, 0, .27), (0, 0, 1), [(.067, 0), (.04, .012), (0, .016)], 'water', (.03, .05, .12), 26, caps=(False, False)); [torus((q * .075, 0, z), (0, 0, 1), r, .004, 'steel', BRASS, 28, 6) for z, r in ((-.17, .053), (-.05, .055), (.31, .077))]
        R.box((0, .0, -.02), (.06, .05, .22), 'paint', (.04, .055, .09), .01); R.cyl((0, .03, -.10), (0, .06, -.10), .018, 'steel', BRASS, 18); [R.pipe([(q * .165, -.02, -.02), (q * .23, -.02, -.02), (q * .25, -.05, -.20)], .010, 'steel', BRASS, 10, .03) for q in (-1, 1)]; [R.cyl((q * .247, -.045, -.17), (q * .252, -.053, -.27), .016, 'rubber', n=12) for q in (-1, 1)]
    post(0, 0, .28)
for i in (0, 1, 2, 3, 4, 7): 
    t = i * pi / 4; p = pol(7.25, t)
    with at(p.x, 0, p.z, 90 - math.degrees(t)): binocular()
# rail of brass outside the couches
for a0, a1 in ((-8, 32), (58, 122), (148, 188)):
    for y, r in ((.95, .022), (.55, .012)): torus((0, y, ZC), (0, 1, 0), 6.55, r, 'steel', BRASS, 40, 10, a0, a1) if False else R.pipe([pol(6.55, math.radians(a0 + (a1 - a0) * k / 24), y) for k in range(25)], r, 'steel', BRASS, 12, .001, 1)
    for k in range(5): p = pol(6.55, math.radians(a0 + (a1 - a0) * k / 4)); R.lathe(p, (0, 1, 0), [(.05, 0), (.05, .01), (.018, .03), (.016, .93)], 'steel', BRASS, 16); post(p.x, p.z, .06)

# ---------------------------------------- along the walls
with at(X0 + .03, 0, 3.4, 90):                             # an old upright piano, bolted to the deck
    R.box((0, .62, .20), (1.50, 1.24, .38), 'paint', WALN, .012); R.box((0, 1.255, .20), (1.56, .03, .44), 'paint', dim(WALN, .8), .008); R.box((0, .66, .50), (1.46, .05, .30), 'paint', WALN, .008); [R.box((q * .72, .68, .50), (.06, .14, .30), 'paint', WALN, .010) for q in (-1, 1)]; [R.lathe((q * .70, 0, .60), (0, 1, 0), [(.035, 0), (.03, .03), (.045, .3), (.03, .5), (.045, .635)], 'paint', WALN, 18) for q in (-1, 1)]
    [R.box((-.61 + i * .0239, .700, .53), (.0225, .022, .15), 'ceramic', (1, .98, .9), .002, seg=1) for i in range(52)]; [R.box((-.598 + i * .0239, .716, .50), (.012, .016, .095), 'plastic', BLACK, .002, seg=1) for i in range(51) if i % 7 not in (1, 4)]; R.box((0, .70, .42), (1.30, .004, .05), 'cloth', (.4, .03, .03), 0); R.box((0, .86, .40), (1.34, .20, .012), 'paint', dim(WALN, 1.2), .004, Matrix.Rotation(-.25, 3, 'X'))
    [R.box((q * .06, .06, .44), (.035, .012, .12), 'steel', BRASS, .004) for q in (-1, 0, 1)]; [R.box((q * .72, .02, .3), (.10, .04, .5), 'steel', r=.005) for q in (-1, 1)]; [(R.lathe((q * .5, 1.02, .39), (0, 0, 1), [(.03, 0), (.03, .008), (0, .012)], 'steel', BRASS, 16), R.pipe([(q * .5, 1.02, .40), (q * .5, .98, .48), (q * .5, 1.05, .50)], .006, 'steel', BRASS, 8, .02), R.lathe((q * .5, 1.05, .50), (0, 1, 0), [(.018, 0), (.02, .01), (.012, .015), (.012, .09), (0, .11)], 'glow', n=12)) for q in (-1, 1)]
    with at(-.12, .905, .435, 0, 72): paper(1)
    with at(.12, .905, .435, 0, 72): paper(1)
    with at(.5, 1.27, .2): mug((.5, .15, .06), False)
    with at(-.45, 1.27, .2, 0): R.box((0, .02, 0), (.26, .04, .20), 'cloth', (.28, .06, .04), .004); R.box((.01, .055, 0), (.24, .03, .18), 'cloth', (.05, .1, .2), .004)
    blk(-.78, .78, 0, .65)
    with at(0, 0, 1.0): R.box((0, .47, 0), (.72, .07, .32), 'cloth', (.34, .085, .035), .025, seg=3); R.box((0, .42, 0), (.70, .05, .30), 'paint', WALN, .006); [R.lathe((x, 0, z), (0, 1, 0), [(.018, 0), (.022, .1), (.026, .40)], 'paint', WALN, 12) for x in (-.31, .31) for z in (-.11, .11)]; blk(-.36, .36, -.16, .16)
def bookcase(w, h=2.45):
    R.box((0, h / 2, .012), (w, h, .024), 'paint', WALN, .004); [R.box((q * (w / 2 - .018), h / 2, .17), (.036, h, .34), 'paint', WALN, .006) for q in (-1, 1)]; R.box((0, h + .02, .18), (w + .06, .05, .40), 'paint', WALN, .010); R.box((0, .05, .17), (w - .07, .10, .30), 'paint', WALN, .004)
    for k in range(6):
        y = .11 + k * .385; R.box((0, y, .17), (w - .07, .026, .31), 'paint', WALN, .004); R.cyl((-w / 2 + .03, y + .07, .325), (w / 2 - .03, y + .07, .325), .005, 'steel', BRASS, 8)
        with at(-w / 2 + .05, y + .014, .15): books((w - .10) * RN.uniform(.7, 1), .31)
    blk(-w / 2, w / 2, 0, .36)
for z in (6.6, 8.7, 10.8):
    with at(X0 + .03, 0, z, 90): bookcase(1.9)
with at(X1 - .03, 0, 8.7, -90):                             # the tea counter
    R.box((0, .46, .92), (4.4, .92, .10), 'paint', WALN, .010); [R.box((-1.93 + k * .643, .48, .975), (.56, .66, .016), 'paint', dim(WALN, 1.3), .008) for k in range(7)]; R.box((0, .945, .86), (4.6, .05, .50), 'stone', (.10, .11, .13), .012, seg=3); [R.box((q * 2.15, .46, .62), (.10, .92, .60), 'paint', WALN, .008) for q in (-1, 1)]; R.pipe([(-2.1, .20, 1.10), (2.1, .20, 1.10)], .020, 'steel', BRASS, 14); [R.cyl((x, .20, .97), (x, .20, 1.10), .010, 'steel', BRASS, 10) for x in (-2, -.7, .7, 2)]; blk(-2.3, 2.3, .55, 1.12); blk(-2.2, 2.2, 0, .42)
    R.box((0, .42, .20), (4.4, .84, .38), 'paint', WALN, .010); R.box((0, .855, .21), (4.4, .03, .42), 'stone', (.10, .11, .13), .008); [R.box((-1.93 + k * .643, .42, .395), (.60, .74, .014), 'paint', dim(WALN, 1.2), .006) for k in range(7)]; [R.cyl((-1.93 + k * .643 - .05, .68, .415), (-1.93 + k * .643 + .05, .68, .415), .006, 'steel', BRASS, 8) for k in range(7)]
    for y in (1.40, 1.78, 2.16):
        R.box((0, y, .13), (4.0, .028, .25), 'paint', WALN, .005); R.lamp((-1.9, y - .02, .22), (1.9, y - .02, .22), (0, -1, 0), .014, frame=False, on=False); x = -1.88
        while x < 1.85:
            with at(x, y + .014, .13 + RN.uniform(-.03, .03), RN.uniform(0, 360)):
                f = RN.random(); h = RN.uniform(.12, .24); r = RN.uniform(.03, .05); c = RN.choice(((.05, .16, .08), (.35, .17, .04), (.03, .05, .12), (.55, .52, .45), (.30, .04, .03)))
                if f < .35: mug(RN.choice(((.1, .2, .45), WARM, (.5, .15, .06))), False)
                elif f < .7: R.lathe((0, 0, 0), (0, 1, 0), [(r * .95, 0), (r, .005), (r, h * .7), (r * .35, h * .85), (r * .35, h * 1.1), (r * .42, h * 1.1), (r * .42, h * 1.18)], 'ceramic', c, 18); R.lathe((0, h * .15, 0), (0, 1, 0), [(r * 1.012, 0), (r * 1.012, h * .35)], 'cloth', PAPER, 18, caps=(False, False))
                else: R.lathe((0, 0, 0), (0, 1, 0), [(r * 1.2, 0), (r * 1.25, .005), (r * 1.25, h * .7), (r * 1.3, h * .71), (r * 1.3, h * .8), (.012, h * .82), (.014, h * .92), (0, h * .94)], 'steel', BRASS if f > .85 else WHITE, 22)
            x += RN.uniform(.11, .19)
    with at(-1.3, .87, .22): R.lathe((0, 0, 0), (0, 1, 0), [(.11, 0), (.12, .01), (.10, .04), (.15, .10), (.165, .22), (.15, .36), (.09, .42), (.06, .44), (.06, .47), (.10, .475), (.10, .485), (.02, .50), (.015, .53), (0, .54)], 'steel', BRASS, 36); R.pipe([(0, .13, .14), (0, .13, .21), (0, .10, .22)], .010, 'steel', BRASS, 10, .02); R.box((0, .165, .19), (.05, .010, .010), 'steel', BRASS, .003); [R.pipe([(q * .15, .30, 0), (q * .21, .32, 0), (q * .21, .20, 0), (q * .16, .18, 0)], .008, 'steel', BRASS, 8, .03) for q in (-1, 1)]
    for k in range(3):
        with at(.4 + k * .75, .97, .86 + .05 * (k % 2), k * 70): R.lathe((0, 0, 0), (0, 1, 0), [(.03, 0), (.07, .008), (.075, .012), (.03, .008)], 'ceramic', n=24, caps=(True, False)); R.M = R.M @ Matrix.Translation((0, .009, 0)); mug((1, .98, .92))
    with at(-.6, .97, .86): R.lathe((0, 0, 0), (0, 1, 0), [(.07, 0), (.10, .03), (.13, .08), (.128, .08), (.09, .03), (0, .02)], 'ceramic', (.1, .2, .45), 30, caps=(True, False)); [R.lathe((math.cos(k * 2.4) * .05 * (k > 0), .06 + (k == 0) * .03, math.sin(k * 2.4) * .05), (.2, 1, .1), [(0, -.034), (.026, -.022), (.036, 0), (.028, .024), (.006, .030), (0, .026)], 'plastic', RN.choice(((.5, .04, .02), (.35, .4, .05), (.7, .3, .02))), 14) for k in range(5)]
for k in range(4):
    with at(X1 - 1.75, 0, 7.05 + k * 1.1, k * 40): stool((.34, .085, .035), .68); post(0, 0, .2)
with at(X1 - .03, 0, 3.2, -90):                             # models of the worlds she has seen, under small lamps
    R.box((0, .45, .24), (3.2, .90, .46), 'paint', WALN, .012); R.box((0, .915, .25), (3.3, .03, .52), 'paint', dim(WALN, .8), .008); blk(-1.65, 1.65, 0, .5)
    for k, (r, c, ring) in enumerate(((.13, (.06, .20, .5), 0), (.17, (.8, .55, .28), 1), (.10, (.6, .16, .06), 0), (.15, (.5, .62, .66), 0), (.12, (.75, .72, .62), 1))):
        x = -1.3 + k * .65; p = V((x, 1.06 + r, .25)); R.lathe((x, .93, .25), (0, 1, 0), [(.08, 0), (.08, .012), (.012, .03), (.010, .14)], 'steel', BRASS, 24); R.lathe(p, (.25, 1, 0), [(math.cos(q) * r, math.sin(q) * r) for q in [(-1 + j / 10) * pi / 2 for j in range(21)]], 'ceramic', c, 36); [torus(p, (.45, 1, .2), r * s, 0, 'ceramic', dim(c, 1.1), 48, sq=(r * .07, .001)) for s in (1.45, 1.62, 1.8)] if ring else None; [torus(p + V((.25, 1, 0)).normalized() * r * s, (.25, 1, 0), r * math.sqrt(1 - s * s) + .0006, .0015, 'steel', BRASS, 36, 4) for s in (-.5, 0, .5)]; R.box((x, .932, .44), (.12, .004, .05), 'steel', BRASS, .001)
    R.lamp((-1.5, 2.0, .16), (1.5, 2.0, .16), (0, -1, 0), .03, frame=False); R.box((0, 2.03, .10), (3.1, .04, .20), 'steel', BRASS, .006)
with at(X1 - .03, 0, 14.4, -90):                            # a star map of thin light
    R.box((0, 1.62, .03), (3.4, 1.7, .05), 'ceramic', (.008, .012, .03), .006); [R.box((0, 1.62 + q * .87, .035), (3.5, .05, .08), 'steel', BRASS, .008) for q in (-1, 1)]; [R.box((q * 1.72, 1.62, .035), (.05, 1.7, .08), 'steel', BRASS, .008) for q in (-1, 1)]; [torus((0, 1.62, .058), (0, 0, 1), r, .0015, 'glow', n=60, m=4) for r in (.25, .5, .75)]
    P = [V((RN.uniform(-1.6, 1.6), 1.62 + RN.uniform(-.78, .78), .057)) for _ in range(120)]; [R.box(p, (s, s, .003), 'glow', r=0, rot=Matrix.Rotation(.78, 3, 'Z')) for p in P for s in (RN.choice((.004, .006, .006, .012)),)]; 
    for g in range(7):
        c = RN.choice(P); Q = sorted(P, key=lambda p: (p - c).length)[:5]; [R.cyl(a, b, .0011, 'plastic', (.8, .7, .4), 4) for a, b in zip(Q, Q[1:])]
    R.box((0, .62, .10), (3.3, .05, .16), 'paint', WALN, .008)
for x in (-6.2, 6.2):                                       # benches by the far wall, plants beside them
    with at(x, 0, Z1 - .03, 180):
        R.box((0, .40, .32), (3.4, .13, .60), 'cloth', (.34, .085, .035), .05, seg=3); R.box((0, .70, .10), (3.4, .50, .13), 'cloth', (.34, .085, .035), .05, Matrix.Rotation(-.12, 3, 'X'), 3); R.box((0, .20, .30), (3.3, .28, .46), 'paint', WALN, .008); [R.box((-1.13 + k * 1.13, .475, .33), (1.10, .04, .56), 'cloth', dim((.36, .09, .04)), .018, seg=3) for k in range(3)]; [R.box((q * (1.2 - .1 * (q > 0)), .62, .26), (.40, .36, .12), 'cloth', c, .055, Matrix.Rotation(-.35, 3, 'X'), 3) for q, c in ((-1, (.07, .11, .22)), (1, (.42, .36, .27)))]; blk(-1.7, 1.7, 0, .62)
        R.box((0, 1.78, .03), (1.9, .95, .04), 'steel', BRASS, .008); R.box((0, 1.78, .046), (1.78, .83, .02), 'cloth', (.02, .03, .07), .002); [torus((-.35 + k * .35, 1.75 + .06 * (k % 2), .058), (0, 0, 1), .14 + .06 * (k == 1), .0, 'paint', c, 40, sq=(.03, .0015)) for k, c in enumerate(((.6, .3, .08), (.75, .6, .3), (.1, .25, .5)))]
def plant(h=1.0, n=20):
    R.lathe((0, 0, 0), (0, 1, 0), [(.20, 0), (.21, .008), (.26, .42), (.27, .44), (.25, .445), (.24, .40), (0, .39)], 'ceramic', (.07, .11, .2), 36, caps=(True, False)); R.lathe((0, .392, 0), (0, 1, 0), [(.24, 0), (.1, .02), (0, .02)], 'cloth', (.05, .03, .02), 18, caps=(False, False)); post(0, 0, .28)
    for k in range(n):
        t = k * 2.4; L_ = h * RN.uniform(.6, 1.1); d = V((math.cos(t), 0, math.sin(t))); s = V((-d.z, 0, d.x)); G = []
        for i in range(9): v = i / 8; c = V((0, .39, 0)) + d * (.05 + v * v * .42 * h) + V((0, L_ * v * (1.3 - .6 * v), 0)); w = .055 * h * math.sin(pi * min(1, .12 + v * .88)) ** .7 + .001; G += [c - s * w + V((0, .012, 0)), c, c + s * w + V((0, .012, 0))]
        F = [[i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3] for i in range(8) for j in range(2)]; R.add(G, F, 'plastic', dim((.05, .19, .06), RN.uniform(.7, 1.4))); R.add([p - V((0, .002, 0)) for p in G], [f[::-1] for f in F], 'plastic', (.04, .14, .05))
for x, z in ((-10.9, .8), (10.9, .8), (-10.9, 16.5), (10.9, 16.6), (-3.9, 16.9), (3.9, 16.9)):
    with at(x, 0, z): plant(RN.uniform(1.0, 1.4))
with at(X0 + .03, 0, 14.3, 90):                             # chart table with a globe of the home sky
    desk(2.2, .9, .78, WALN, 'paint', 'steel')
    with at(-.3, .782, .45): paper(5, .42, .59)
    with at(.35, .782, .55, 20): paper(2)
    with at(.95, .78, .25): desklamp(WALN)
    with at(-.75, .78, .4): R.lathe((0, 0, 0), (0, 1, 0), [(.12, 0), (.12, .015), (.02, .04), (.016, .10)], 'steel', BRASS, 28); R.lathe((0, .28, 0), (.4, 1, 0), [(math.cos(q) * .17, math.sin(q) * .17) for q in [(-1 + j / 10) * pi / 2 for j in range(21)]], 'ceramic', (.05, .09, .2), 36); torus((0, .28, 0), (0, 0, 1), .185, .007, 'steel', BRASS, 40, 7, -110, 80); torus((0, .28, 0), (.4, 1, 0), .171, .002, 'steel', BRASS, 40, 4)
    R.box((0, 1.65, .02), (2.0, 1.2, .03), 'cloth', (.24, .16, .08), .004); [R.box((RN.uniform(-.8, .8), 1.65 + RN.uniform(-.42, .42), .038 + k * .0004), (RN.choice((.18, .24, .3)), RN.choice((.13, .2, .28)), .001), 'cloth', RN.choice((PAPER, (.05, .08, .2), (.12, .06, .12), (.9, .8, .4))), 0, Matrix.Rotation(RN.uniform(-.1, .1), 3, 'Z')) for k in range(16)]
with at(X0 + 1.55, 0, 14.3, -90 + 200): chair((.34, .085, .035)); post(0, 0, .3)
with at(-1.7, 0, .03): extinguisher()
scr((2.3, 1.62, .06), (0, 0, 1), .8, .46, 'tac'); R.box((-1.15, 2.40, .06), (.40, .12, .06), 'paint', DARK, .006); R.sign('alarm', (-1.15, 2.40, .091), (0, 0, 1), w=.36); R.lathe((1.1, 2.50, .12), (0, -1, 0), [(.07, -.06), (.07, 0), (.055, .004)], 'paint', DARK, 22); R.lathe((1.1, 2.496, .12), (0, -1, 0), [(.048, 0), (.048, .05), (.036, .075), (0, .082)], 'red', n=20); A['beacons'].append([1.1, 2.4, .12])
A['open'] = [[0, Y0, ZC, RD, HD_]]; A['wish'] = ['관측 돔', '전투 중에는 덮개가 닫힙니다', '불빛을 낮춰 주세요', '별 이름판']
A['views'] = [[(.2, 1.66, .6), (0, 3.6, 9.5)], [(-6.0, 1.66, 2.6), (3.5, 1.9, 11.0)], [(-6.8, 1.66, 13.5), (-11.6, 1.1, 5.0)], [(6.3, 1.66, 5.0), (11.6, 1.2, 9.6)], [(0, 1.0, 13.2), (0, 8, 8.2)], [(6.0, 1.66, 11.6), (9.5, 1.0, 17.2)]]
bake(R, 'dome', out(), eyes(X0 + .6, X1 - .6, .6, Z1 - .8, n=30))
