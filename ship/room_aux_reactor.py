"""The spare reactor, deck 3 aft: older than the ship round it, cast iron, brass and rivets, started by hand.   bash room_run.sh aux_reactor"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from power_parts import *
R = Room(31); A = R.A; COST = spent(R) if os.environ.get('SPENT') else None; K = P(R, 11); X0, X1, Z1, H = -8.4, 8.4, 16.6, 4.4; RZ, PIT, DEEP = 9.0, 2.9, 1.3; IRON, OCHRE, UMBER = (.115, .105, .09), (.60, .36, .07), (.26, .20, .13); TEAK = (.30, .14, .05)
# ------------------------------------------------------------------ shell: glazed brick below, riveted plate above
for a, b, u in ((X0, X1, (0, RZ - PIT)), (X0, X1, (RZ + PIT, Z1)), (X0, -PIT, (RZ - PIT, RZ + PIT)), (PIT, X1, (RZ - PIT, RZ + PIT))): R.deck(a, b, *u, 0, 'floortile', tint=(1.05, .92, .78)); R.floor(a, b, *u)
R.deck(X0, X1, 0, Z1, H, 'paint', up=False, tint=UMBER); br = (.12, 1.5, 'walltile', (.62, .50, .30), .03); cap = (1.5, 1.6, 'paint', IRON, .05); pl = (1.62, H - .1, 'paint', (.62, .54, .38), .022); ft = (0, .12, 'paint', IRON, .04); W_ = [(X0, 0), (X1, 0), (X1, Z1), (X0, Z1)]
for i in range(4): K.lining(W_[i], W_[(i + 1) % 4], (ft, br, cap, pl), [(-X0 - .78, -X0 + .78, 0, 2.32)] if i == 0 else (), step=1.4)
K.door(1.4, 2.2, OCHRE, BLACK)
for i in range(4):                                       # rows of rivets on the plates
    a, b = V((W_[i][0], 0, W_[i][1])), V((W_[(i + 1) % 4][0], 0, W_[(i + 1) % 4][1])); d = (b - a).normalized(); n = V((-d.z, 0, d.x)); L = (b - a).length
    for y in (1.70, 3.0, 4.2): K.bx((a + b) / 2 + V((0, y, 0)) + n * .024, (L if abs(d.x) > .5 else .012, .09, L if abs(d.z) > .5 else .012), 'paint', (.50, .43, .30), .002); [R.lathe(a + d * (.12 + j * .21) + V((0, y, 0)) + n * .029, n, [(.016, 0), (.013, .007), (0, .010)], 'paint', (.50, .43, .30), 8) for j in range(int(L / .21)) if i or y > 2.5 or abs(.12 + j * .21 + X0) > .95]
for z in (2.6, 5.6, 12.4, 15.0): K.rib(X0, X1, z, H, .26, .16, IRON)
for x in (-4.2, 4.2): K.bx((x, H - .10, Z1 / 2), (.20, .20, Z1), 'paint', IRON, .012)
for x, z in [(x, z) for x in (-6.3, -2., 2., 6.3) for z in (1.3, 4.2, 14.0)] + [(x, z) for x in (-6.3, 6.3) for z in (7.4, 10.6)]:    # enamelled shades hanging on chains
    R.lathe((x, H - .72, z), (0, 1, 0), [(.30, 0), (.302, .006), (.24, .10), (.10, .18), (.07, .24), (0, .25)], 'paint', (.10, .17, .13), 30, caps=(False, True)); R.lathe((x, H - .712, z), (0, 1, 0), [(.285, 0), (.23, .095), (.09, .17), (0, .172)][::-1], 'ceramic', (1.1, 1.08, 1.), 30, caps=(False, False)); R.lathe((x, H - .70, z), (0, 1, 0), [(0, 0), (.13, .004), (.13, .03), (.05, .09)], 'lamp', n=20); R.cyl((x, H - .47, z), (x, H, z), .008, 'steel', n=8)
    A['lamps'].append([x - .12, H - .71, z, x + .12, H - .71, z, .12, 0, -1, 0])
# ------------------------------------------------------------------ the pit, and the old reactor standing in it
Q = [(-PIT, RZ - PIT), (PIT, RZ - PIT), (PIT, RZ + PIT), (-PIT, RZ + PIT)]
for i in range(4): R.wall(Q[(i + 1) % 4] if 0 else Q[i], Q[(i + 1) % 4], -DEEP, 0, 'stone', (.7, .66, .6)); a, b = V((Q[i][0], 0, Q[i][1])), V((Q[(i + 1) % 4][0], 0, Q[(i + 1) % 4][1])); d = (b - a).normalized(); n = V((d.z, 0, -d.x)); K.bx((a + b) / 2 + n * .06 + V((0, .008, 0)), (2 * PIT + .24 if abs(d.x) > .5 else .14, .03, 2 * PIT + .24 if abs(d.z) > .5 else .14), 'steel', r=.004); K.hazard((a + b) / 2 + n * .24 + V((0, .001, 0)), d, d.cross(V((0, 1, 0))) * -1 if d.cross(V((0, 1, 0))).cross(d).y > 0 else d.cross(V((0, 1, 0))), 2 * PIT + .3, .14)
R.deck(-PIT, PIT, RZ - PIT, RZ + PIT, -DEEP, 'stone', tint=(.45, .42, .38)); R.lathe((0, -DEEP, RZ), (0, 1, 0), [(2.1, 0), (2.1, .22), (2.0, .28), (0, .28)], 'stone', (.6, .56, .5), 48)
y0 = -DEEP + .28
for i in range(8): t = i * pi / 4 + pi / 8; c, s = math.cos(t), math.sin(t); K.bx((c * 1.62, y0 + .30, RZ + s * 1.62), (.34, .60, .16), 'paint', IRON, .015, Matrix.Rotation(-t, 3, 'Y')); K.bx((c * 1.72, y0 + .02, RZ + s * 1.72), (.5, .04, .4), 'paint', IRON, .006, Matrix.Rotation(-t, 3, 'Y')); [K.bolt((c * 1.88 - s * q, y0 + .04, RZ + s * 1.88 + c * q), (0, 1, 0), .028) for q in (-.13, .13)]
R.lathe((0, y0 + .35, RZ), (0, 1, 0), [(.6, 0), (1.1, .06), (1.42, .25), (1.5, .5), (1.5, 2.35), (1.46, 2.42)], 'paint', OCHRE, 64, caps=(True, False))
for y in (.75, 1.35, 1.95, 2.55): R.lathe((0, y0 + y, RZ), (0, 1, 0), [(1.495, -.06), (1.545, -.055), (1.545, .055), (1.495, .06)], 'paint', IRON, 64, caps=(False, False)); [R.lathe((1.545 * math.cos(t), y0 + y + q, RZ + 1.545 * math.sin(t)), (math.cos(t), 0, math.sin(t)), [(.018, 0), (.014, .010), (0, .014)], 'paint', IRON, 7) for t in (i * 2 * pi / 56 for i in range(56)) for q in (-.03, .03)]
R.lathe((0, y0 + 2.75, RZ), (0, 1, 0), [(1.46, 0), (1.80, .01), (1.82, .03), (1.82, .15), (1.80, .17), (1.80, .175), (1.82, .19), (1.82, .31), (1.80, .33), (1.38, .34), (1.30, .52), (1.05, .72), (.72, .84), (.5, .88), (.5, .98), (0, .98)], 'paint', (.52, .30, .055), 64)
for i in range(28): t = i * 2 * pi / 28; p = V((1.63 * math.cos(t), y0 + 3.08, RZ + 1.63 * math.sin(t))); R.cyl(p - V((0, .36, 0)), p + V((0, .15, 0)), .026, 'steel', (.6, .55, .5), n=8); R.lathe(p, (0, 1, 0), [(.052, 0), (.052, .06), (.045, .068), (.026, .07)], 'steel', (.7, .62, .55), 6)
TOP = y0 + 3.73                                          # rod drives: nine worm motors with brass columns
for i in range(9):
    t = i * pi / 4; r = 0 if i == 8 else .33; x, z = r * math.cos(t), RZ + r * math.sin(t); R.cyl((x, TOP - .06, z), (x, TOP + .62, z), .055, 'steel', BRASS, n=16); R.lathe((x, TOP + .16 + .1 * (i % 2), z), (0, 1, 0), [(.055, 0), (.085, .01), (.085, .07), (.055, .08)], 'steel', n=16, caps=(False, False)); R.lathe((x, TOP + .60, z), (0, 1, 0), [(.07, 0), (.078, .01), (.078, .17), (.05, .20), (0, .21)], 'paint', (.08, .16, .12) if i % 2 else RED, 18); R.pipe([(x, TOP + .78, z), (x * 1.5, TOP + .98, RZ + (z - RZ) * 1.5), (x * 3 + (.2 if i == 8 else 0), H - .08, RZ + (z - RZ) * 3)], .012, 'rubber', (3, 1.6, .8), n=8, bend=.12)
for i in range(8):                                       # thick peepholes: this is the light everybody comes to look at
    t = i * pi / 4; c, s = math.cos(t), math.sin(t); o = V((1.48 * c, y0 + 1.65, RZ + 1.48 * s)); n = V((c, 0, s)); R.lathe(o, n, [(.26, 0), (.26, .10), (.24, .115), (.155, .115), (.145, .05), (.145, .02)], 'steel', BRASS, 32, caps=(False, False)); R.lathe(o + n * .03, n, [(.15, 0), (.0001, .0005)], 'glow', n=28, caps=(False, False)); K.bolts(o + n * .115, n, .20, 8, .020)
    if i % 2: R.pipe([o + n * .13 + V((0, .28, 0)), o + n * .20 + V((0, .22, 0)), o + n * .20 - V((0, .2, 0))], .01, 'steel', n=8, bend=.04)
R.lamp((-2.6, -.5, RZ + PIT - .02), (2.6, -.5, RZ + PIT - .02), (0, 0, -1), .03, 'red', False); R.lamp((-PIT + .02, -.5, RZ - 2.6), (-PIT + .02, -.5, RZ + 2.6), (1, 0, 0), .03, 'red', False); R.lamp((PIT - .02, -.5, RZ - 2.6), (PIT - .02, -.5, RZ + 2.6), (-1, 0, 0), .03, 'red', False)
R.block(-1.85, 1.85, RZ - 1.85, RZ + 1.85); g = PIT + .32
K.railing([(-.75, RZ - g), (-g, RZ - g), (-g, RZ + g), (g, RZ + g), (g, RZ - g), (.75, RZ - g)], 1.05, 0, (.62, .42, .05)); [R.block(*q) for q in ((-g, -.75, RZ - g, RZ - g), (.75, g, RZ - g, RZ - g), (-g, -g, RZ - g, RZ + g), (g, g, RZ - g, RZ + g), (-g, g, RZ + g, RZ + g))]
K.grate(-.72, .72, RZ - g, RZ - 1.62, .0); R.floor(-.72, .72, RZ - g, RZ - 1.55); [K.railing([(q * .72, RZ - g + .05), (q * .72, RZ - 1.9)], 1.05, 0, (.62, .42, .05), 1., False) for q in (-1, 1)]; [K.bx((q * .66, -.10, RZ - 2.35), (.06, .14, 1.5), 'paint', IRON, .005) for q in (-1, 1)]
R.pipe([(2.6, .9, RZ - PIT + .10), (2.6, 1.0, RZ - PIT + .10), (2.6, 1.0, RZ - PIT + .35)], .016, 'steel', n=8, bend=.05); [R.cyl((2.2, -DEEP + .2 + i * .28, RZ - PIT + .10), (2.6, -DEEP + .2 + i * .28, RZ - PIT + .10), .014, 'steel', n=8) for i in range(5)]; [R.cyl((x, -DEEP, RZ - PIT + .10), (x, 1.0, RZ - PIT + .10), .018, 'steel', n=8) for x in (2.2, 2.6)]
# steam and water: four legs with lagging, out of the vessel and up over the gallery
lag = (.78, .74, .64)
def leg(q, zs, tint, y):                                 # q: side
    z = RZ + zs; K.run([(q * 1.45, y, z), (q * 2.45, y, z), (q * 2.45, 3.25, z), (q * 5.3, 3.25, z), (q * 5.3, 2.2, z)], .155, 'cloth' if tint is lag else 'paint', tint, fl=((0, .45), (1, .15), (1, .8), (3, .8)), n=22)
    if tint is lag: [R.lathe((q * (2.95 + k * .42), 3.25, z), (1, 0, 0), [(.155, -.012), (.163, -.010), (.163, .010), (.155, .012)], 'steel', BRASS, 20, caps=(False, False)) for k in range(5)]
leg(-1, -.9, lag, 1.0); leg(-1, .9, (.10, .30, .17), .3); leg(1, -.9, lag, 1.0); leg(1, .9, (.10, .30, .17), .3); [K.valve((q * 3.9, 3.25, RZ - .9), (1, 0, 0), .13, (0, -1, .35), RED, .19) for q in (-1, 1)]
# ------------------------------------------------------------------ west: the turbine and its dynamo on one bed
with K.put(-6.1, 0, RZ, 90):                             # local x runs along the ship's z
    K.bx((0, .16, 0), (5.6, .32, 1.6), 'stone', (.6, .56, .5), .03); K.bx((0, .38, 0), (5.3, .13, 1.3), 'paint', IRON, .015); [K.bolt((x, .445, z), (0, 1, 0), .03) for x in (-2.5, -1.7, -.4, .9, 1.7, 2.5) for z in (-.56, .56)]; ax = (1, 0, 0); c = lambda x: (x, 1.10, 0)
    R.lathe(c(-2.35), ax, [(.0, 0), (.22, .0), (.30, .03), (.34, .15), (.36, .28), (.52, .34), (.56, .40), (.56, .62), (.62, .66), (.70, 1.2), (.72, 1.45), (.60, 1.60), (.30, 1.66), (.22, 1.70), (.22, 1.86)], 'paint', (.08, .20, .15), 48); [R.lathe(c(x), ax, [(r, -.03), (r + .07, -.028), (r + .07, .028), (r, .03)], 'paint', (.07, .17, .13), 48, caps=(False, False)) for x, r in ((-1.95, .55), (-1.45, .65), (-.92, .71))]; K.bolts(c(-.89), ax, .745, 28, .016)
    for q in (-1, 1): K.bx((-1.4, 1.10, q * .66), (1.7, .07, .16), 'paint', (.07, .17, .13), .01); [K.bolt((-2.1 + i * .2, 1.135, q * .69), (0, 1, 0), .022) for i in range(8)]
    for x in (-2.15, -.7): K.bx((x, .66, 0), (.16, .5, .8), 'paint', (.07, .17, .13), .02)
    R.cyl(c(-.5), c(.05), .075, 'steel', n=20); R.lathe(c(-.27), ax, [(.075, -.08), (.21, -.075), (.21, -.012), (.21, .012), (.21, .075), (.075, .08)], 'steel', BRASS, 32); K.bolts(c(-.19), ax, .16, 8, .016)
    for i in range(3): t0 = -1.1 + i * 1.1; R.pipe([(-.27 + (i - 1) * .16, 1.10 + .30 * math.cos(t), .30 * math.sin(t)) for t in (k * pi / 8 - pi for k in range(17))], .008, 'paint', YEL, n=6, bend=.02, k=1)
    R.lathe(c(.06), ax, [(.15, 0), (.17, .1), (.40, .13), (.62, .16), (.64, .20), (.64, .26)], 'paint', OCHRE, 40); R.lathe(c(.32), ax, [(.60, 0), (.60, 1.5)], 'steel', COPPER, 40); [R.lathe(c(.34 + i * .072), ax, [(.60, 0), (.665, .004), (.665, .020), (.60, .024)], 'paint', IRON, 40, caps=(False, False)) for i in range(20)]; R.lathe(c(1.82), ax, [(.64, 0), (.64, .06), (.62, .10), (.40, .13), (.30, .15), (.30, .42), (.27, .46), (.10, .47)], 'paint', OCHRE, 40); K.bolts(c(1.885), ax, .56, 16, .018)
    R.lathe(c(2.02), ax, [(.302, 0), (.306, .003), (.306, .20), (.302, .203)], 'steel', COPPER, 48, caps=(False, False)); [K.bx((2.12, 1.10 + .35 * math.cos(t), .35 * math.sin(t)), (.10, .09, .07), 'steel', BRASS, .006, Matrix.Rotation(t, 3, 'X')) for t in (.6, -.6, 2.4, -2.4)]
    for x in (.55, 1.6): K.bx((x, .58, 0), (.14, .36, .9), 'paint', OCHRE, .02)
    K.bx((1.05, 1.86, 0), (.62, .24, .46), 'paint', IRON, .015); [K.insulator((.86 + i * .19, 1.98, 0), h=.20, r=.045, k=3) for i in range(3)]; [R.pipe([(.86 + i * .19, 2.19, 0), (.86 + i * .19, 2.9 + i * .1, 0), (.86 + i * .19, 2.9 + i * .1, -1.6)], .02, 'steel', COPPER, n=10, bend=.12) for i in range(3)]
    R.pipe([(-1.6, 1.7, -.0), (-1.6, 2.1, 0), (-.9, 2.25, .8)], .155, 'cloth', lag, n=20, bend=.3); R.lathe((-1.6, 1.68, 0), (0, 1, 0), [(.26, 0), (.26, .05), (.16, .06)], 'steel', n=24); K.bolts((-1.6, 1.73, 0), (0, 1, 0), .215, 8, .014)
    R.lathe((-2.42, 1.10, 0), (-1, 0, 0), [(.12, 0), (.12, .10), (.06, .12)], 'steel', BRASS, 20)
    for i in range(3): K.gauge((-1.9 + i * .3, 1.80 + .06 * (i == 1), .40), (0, .35, 1), .10, .3 + i * .2)
    R.pipe([(-1.9, 1.45, .42), (-1.9, 1.76, .39)], .010, 'steel', COPPER, n=8)
R.block(-6.95, -5.2, RZ - 2.85, RZ + 2.85)
# the starting crank: what one turns when everything else is dead
with K.put(-6.0, 0, RZ - 3.6, 0):
    K.bx((0, .45, 0), (.5, .9, .44), 'paint', RED, .02); K.bx((0, .92, 0), (.56, .05, .5), 'paint', IRON, .008); R.lathe((0, .66, .22), (0, 0, 1), [(.17, 0), (.17, .03), (.15, .045), (.05, .05)], 'steel', BRASS, 30); K.bolts((0, .66, .262), (0, 0, 1), .13, 6, .012); K.gauge((0, 1.10, .0), (0, .2, 1), .13, .08); R.cyl((0, .94, -.02), (0, 1.02, -.02), .03, 'steel', n=10); R.pipe([(0, .66, -.22), (0, .66, -.5), (0, .95, -.5), (0, .95, -.62)] if 0 else [(0, .55, -.22), (0, .55, .0)], .03, 'steel', n=10)
    with K.piece('Crank', (0, .66, .30), 'turns about z: starts the spare reactor by hand'): R.cyl((0, .66, .24), (0, .66, .40), .024, 'steel', n=12); K.bx((.15, .66, .38), (.36, .05, .022), 'steel', r=.008); R.lathe((.31, .66, .39), (0, 0, 1), [(.018, 0), (.026, .015), (.030, .07), (.024, .13), (0, .14)], 'paint', TEAK, 14)
R.block(-6.3, -5.7, RZ - 3.9, RZ - 3.2)
# ------------------------------------------------------------------ east: two condensers in their cradles, pumps beneath
with K.put(6.35, 0, RZ, -90):
    for y, x0 in ((1.05, 0), (2.25, .0)):
        R.lathe((-1.9 + x0, y, 0), (1, 0, 0), [(0, -.02), (.42, 0), (.52, .08), (.56, .25), (.56, 3.55), (.52, 3.72), (.42, 3.80), (0, 3.82)], 'paint', (.50, .44, .32), 44)
        for q in (.22, 3.58): R.lathe((-1.9 + q, y, 0), (1, 0, 0), [(.55, -.07), (.66, -.065), (.66, -.005), (.655, 0), (.66, .005), (.66, .065), (.55, .07)], 'paint', IRON, 44, caps=(False, False)); K.bolts((-1.9 + q + .066, y, 0), (1, 0, 0), .61, 20, .018); K.bolts((-1.9 + q - .066, y, 0), (-1, 0, 0), .61, 20, .018)
        for q in (.95, 1.9, 2.85): R.lathe((-1.9 + q, y, 0), (1, 0, 0), [(.558, -.03), (.57, -.028), (.57, .028), (.558, .03)], 'steel', BRASS, 44, caps=(False, False))
        K.bx((.3, y + .12, .555), (.34, .20, .02), 'steel', BRASS, .004); [K.gauge((-1.0 + i * .28, y + .32, .52), (0, .45, 1), .085, .45 + .15 * i) for i in range(2)]; R.pipe([(1.25, y - .3, .54), (1.25, y - .3, .62), (1.25, y + .3, .62), (1.25, y + .3, .54)], .012, 'steel', BRASS, n=8, bend=.03); R.cyl((1.25, y - .22, .62), (1.25, y + .22, .62), .018, 'water', (.5, 1., 1.), n=10)
    for x in (-1.15, 1.15): K.bx((x, 1.12, -.30), (.14, 2.24, .30), 'paint', IRON, .012); K.bx((x, .27, .08), (.16, .54, 1.1), 'paint', IRON, .015); K.bx((x, 1.65, 0), (.14, .24, .9), 'paint', IRON, .012); K.bx((x, .03, 0), (.34, .06, 1.4), 'paint', IRON, .008); [K.bolt((x + q, .06, z), (0, 1, 0), .024) for q in (-.12, .12) for z in (-.6, .6)]
    K.run([(-1.55, 2.78, 0), (-1.55, 3.1, 0), (-2.35, 3.1, 0), (-2.35, .5, 0), (-2.35, .5, .55)], .09, 'paint', (.10, .30, .17), fl=((1, .5), (2, .2), (2, .75)), n=16); K.valve((-2.35, 1.5, 0), (0, 1, 0), .09, (0, 0, 1), RED, .15); K.run([(1.6, .5, 0), (1.6, .30, 0), (2.5, .30, 0), (2.5, .30, .5)], .08, 'paint', BLUE, fl=((1, .6),), n=16)
    for x, z in ((-2.35, .95), (2.5, .9)):               # pumps
        K.bx((x, .06, z), (.9, .12, .56), 'stone', (.6, .56, .5), .012); R.lathe((x - .12, .42, z), (1, 0, 0), [(.10, -.16), (.23, -.12), (.25, 0), (.23, .10), (.10, .14)], 'paint', (.08, .20, .15), 28); R.cyl((x + .02, .42, z), (x + .15, .42, z), .03, 'steel', n=12); R.lathe((x + .14, .42, z), (1, 0, 0), [(.14, 0), (.17, .02), (.17, .30), (.14, .33), (.06, .34)], 'paint', OCHRE, 26); [K.bx((x + .30, .42 + .18 * math.cos(t), z + .18 * math.sin(t)), (.26, .03, .008), 'paint', OCHRE, .001, Matrix.Rotation(t, 3, 'X')) for t in (i * pi / 7 for i in range(14))]; [K.bx((x + q, .20, z), (.10, .18, .30), 'paint', IRON, .01) for q in (-.12, .30)]; K.bolts((x - .28, .42, z), (-1, 0, 0), .16, 8, .012)
R.block(5.65, 7.2, RZ - 3.0, RZ + 3.0)
# ------------------------------------------------------------------ north wall: the board. slate, brass dials, knife switches
with K.put(0, 0, Z1 - .40, 180):
    K.bx((0, 1.62, .03), (7.0, 1.9, .06), 'stone', (.28, .29, .31), .008); [K.bx((q * 3.52, 1.35, .02), (.09, 2.7, .12), 'paint', IRON, .010) for q in (-1, 1)]; K.bx((0, 2.62, .03), (7.12, .10, .16), 'paint', TEAK, .012); K.bx((0, .64, .16), (7.12, .06, .42), 'paint', TEAK, .012); [K.bx((x, .32, .05), (.10, .62, .20), 'paint', IRON, .010) for x in (-3.4, -1.15, 1.15, 3.4)]; [K.bolt((-3.4 + i * .97, y, .06), (0, 0, 1), .02) for i in range(8) for y in (.76, 2.5)]
    for i in range(9): x = -3.0 + i * .75; K.gauge((x, 2.22, .06), (0, 0, 1), .165 if i % 2 == 0 else .125, K.r.uniform(.15, .8))
    for i in range(7):                                   # knife switches: copper blades in jaws, a wooden handle
        x = -2.85 + i * .62; up = i not in (2, 5); K.bx((x, 1.42, .07), (.34, .62, .025), 'stone', (1.1, 1.1, 1.12), .006)
        for q in (-1, 0, 1): [K.bx((x + q * .09 + e * .012, y, .105), (.006, .08, .06), 'steel', COPPER, .001) for y in (1.63, 1.22) for e in (-1, 1)]
        with K.piece('Knife%d' % i, (x, 1.22, .115), 'swings about x by 75 degrees; %s' % ('closed' if up else 'open')):
            T = Matrix.Rotation(0 if up else 1.15, 3, 'X'); f = lambda y, z: V((0, 1.22, .115)) + T @ V((0, y, z)); [K.bx(f(.21, 0) + V((x + q * .09, 0, 0)), (.012, .46, .032), 'steel', COPPER, .001, T) for q in (-1, 0, 1)]; K.bx(f(.45, .01) + V((x, 0, 0)), (.24, .035, .04), 'plastic', BLACK, .005, T); R.cyl(f(.45, .03) + V((x, 0, 0)), f(.45, .17) + V((x, 0, 0)), .016, 'paint', TEAK, n=12, r1=.022)
        K.pilot((x, 1.86, .06), (0, 0, 1), 'red' if up else 'plastic', (.3, .02, .02), .020); K.bx((x, 1.04, .063), (.22, .055, .006), 'steel', BRASS, .001)
    for i in range(3): x = 1.75 + i * .58; K.wheel((x, 1.40, .17), (0, 0, 1), .19, (IRON, RED, IRON)[i], .11); R.lathe((x, 1.40, .06), (0, 0, 1), [(.24, 0), (.24, .008), (.22, .012), (0, .012)], 'steel', BRASS, 40)
    K.screen((2.32, 1.0, .10), (0, .2, 1), .62, .28, 'pwr'); K.clip(-.2, .672, .22, 70); K.mug(.35, .67, .20, (.12, .20, .30)); R.lathe((-1.6, .67, .20), (0, 1, 0), [(.075, 0), (.08, .01), (.08, .05), (.05, .10), (.05, .12), (.08, .16), (.085, .24), (.06, .30), (0, .31)], 'steel', BRASS, 24)
    for i in range(6): R.pipe([(-2.6 + i * 1.0, .66, .0), (-2.6 + i * 1.0, .3, -.1), (-2.6 + i * 1.0, .04, -.2), (-2.6 + i * 1.0, .04, .3)] if 0 else [(-2.6 + i, .76, .0), (-2.6 + i, .02, .0)], .025, 'steel', COPPER, n=10)
R.block(-3.6, 3.6, Z1 - .78, Z1)
with K.put(.9, 0, Z1 - 1.55, 25):                        # a stool, and the coat over it
    R.lathe((0, .60, 0), (0, 1, 0), [(.15, 0), (.17, .01), (.17, .035), (.15, .045), (0, .045)], 'paint', TEAK, 28); [R.pipe([(.12 * math.cos(t), .60, .12 * math.sin(t)), (.21 * math.cos(t), .0, .21 * math.sin(t))], .012, 'steel', n=9) for t in (.8, 2.37, 3.94, 5.5)]; R.pipe([(.18 * math.cos(t), .22, .18 * math.sin(t)) for t in (i * pi / 10 for i in range(21))], .008, 'steel', n=7, bend=.01, k=1)
# ------------------------------------------------------------------ by the door: a watchman's corner
with K.put(X0 + .06, 0, 2.6 - .95, 90):
    K.bx((0, .42, .42), (1.9, .06, .78), 'steel', r=.006); [K.bx((x, .20, z), (.05, .40, .05), 'steel', r=.004) for x in (-.9, .9) for z in (.1, .74)]; K.bx((0, .52, .42), (1.86, .14, .74), 'cloth', (.42, .40, .34), .05, seg=2); K.bx((-.70, .63, .42), (.38, .11, .56), 'cloth', (.85, .82, .74), .045, seg=3)
    L = [[(x, .60 + .02 * math.sin(x * 9 + j) + (0 if 0 < j < 10 else -.20), .42 + (j - 5) * .078) for x in (-.42 + i * .05 for i in range(27))] for j in range(11)]; R.loft(L, 'cloth', (.40, .10, .06), caps=(False, False), closed=False); R.loft([[(p[0], p[1] - .012, p[2]) for p in r] for r in L][::-1], 'cloth', (.40, .10, .06), caps=(False, False), closed=False)
    K.bx((0, 1.50, .10), (1.7, .03, .20), 'paint', TEAK, .004); [K.bx((-.7 + i * .045, 1.515 + .11, .10), (.036, .20 + .03 * (i % 3), .15), 'plastic', ((.35, .06, .04), (.08, .2, .15), OCHRE, CREAM)[i % 4], .003) for i in range(14)]; K.mug(.2, 1.516, .10, OCHRE, False); R.lathe((.5, 1.516, .10), (0, 1, 0), [(.05, 0), (.055, .005), (.055, .16), (.035, .20), (.035, .24), (0, .245)], 'steel', BRASS, 20)
R.block(X0, X0 + .9, .65, 2.65)
with K.put(5.6, 0, .06, 0):                              # bench with a vice, tools on their board
    K.bx((0, .86, .34), (2.8, .07, .66), 'paint', TEAK, .008); [K.bx((x, .42, z), (.08, .82, .08), 'paint', IRON, .006) for x in (-1.3, 1.3) for z in (.08, .60)]; K.bx((0, .22, .34), (2.6, .03, .56), 'paint', TEAK, .004); K.bx((0, 1.62, .015), (2.6, .9, .03), 'paint', (.10, .18, .14), .004)
    K.bx((-1.0, .92, .52), (.22, .06, .22), 'paint', BLUE, .010); [K.bx((-1.0, 1.02, z), (.18, .16, .05), 'paint', BLUE, .008) for z in (.50, .62)]; R.cyl((-1.0, .99, .56), (-1.0, .99, .80), .016, 'steel', n=12); R.cyl((-1.10, .99, .78), (-.90, .99, .78), .006, 'steel', n=8)
    for i in range(8):
        x = -1.1 + i * .30; L = .30 - .02 * i; R.cyl((x, 1.90, .03), (x, 1.90, .06), .006, 'steel', n=7)
        if i % 2: K.bx((x, 1.88 - L / 2, .04), (.026, L, .008), 'steel', r=.002); [R.lathe((x, 1.88 - q * L, .036), (0, 0, 1), [(.014, 0), (.028, .001), (.028, .009), (.014, .010), (.014, 0)], 'steel', n=8, caps=(False, False)) for q in (0, 1)]
        else: R.cyl((x, 1.88, .045), (x, 1.88 - L, .045), .014, 'paint', TEAK, n=10); K.bx((x, 1.88 - L, .045), (.13, .045, .04), 'steel', r=.006)
    K.toolbox(.5, .895, .36, 8, OCHRE); K.spanner(-.35, .896, .45, 25); [R.lathe((-.1 + i * .16, .235, .32), (0, 1, 0), [(.06, 0), (.065, .005), (.065, .17), (.06, .175), (0, .175)], 'steel' if i % 2 else 'paint', (BRASS, RED, WHITE, OCHRE)[i % 4], 20) for i in range(6)]; R.lamp((-1.2, 2.14, .16), (1.2, 2.14, .16), (0, -1, .1), .06); K.bx((0, 2.19, .10), (2.5, .05, .22), 'paint', (.10, .18, .14), .006)
R.block(4.2, 7.0, 0, .75); K.extinguisher(1.45, .15, .06); K.extinguisher(X1 - .06, .15, 4.6, -90)
for x, z in ((-2.6, .12), (7.2, Z1 - .12)): R.lathe((x, 3.35, z), (0, -1, 0), [(.07, -.06), (.07, 0), (.055, .004)], 'paint', DARK, 22); K.bx((x, 3.39, z + (-.05 if z < 1 else .05)), (.06, .06, .12), 'steel', r=.004); R.lathe((x, 3.346, z), (0, -1, 0), [(.048, 0), (.048, .05), (.036, .075), (0, .082)], 'red', n=18); A['beacons'].append([x, 3.26, z])
for a in ((X0 + .06, .06, .9, X0 + .06, .06, Z1 - .4, 1), (X1 - .06, .06, .9, X1 - .06, .06, Z1 - .4, -1)): R.lamp(a[:3], a[3:6], (a[6], 0, 0), .02, 'red', False)
# ------------------------------------------------------------------ overhead: mains, cables, drips
for x, r, m, t in ((-7.9, .10, 'cloth', lag), (-7.62, .06, 'paint', (.10, .30, .17)), (7.85, .12, 'cloth', lag), (7.55, .05, 'paint', RED), (7.42, .035, 'steel', COPPER)): K.run([(x, 3.75, .04), (x, 3.75, Z1 - .04)], r, m, t, fl=((0, .28), (0, .62)), clamp=((0, .1), (0, .45), (0, .8)), n=18); [K.bx((x, 4.0, z), (.03, .55, .03), 'steel', r=.003) for z in (3.4, 9.0, 13.6)]
K.tray((-3.2, 4.0, .1), (-3.2, 4.0, Z1 - .1), .4, 9, drop=.35); K.tray((3.2, 4.0, .1), (3.2, 4.0, Z1 - .1), .4, 9, drop=.35)
for q in (-1, 1): K.valve((q * 7.62 if q < 0 else 7.55, 3.75, 4.3), (0, 0, 1), .055, (-q, -.4, 0), RED if q > 0 else BRASS, .11)
for n_, x, z, w, t in (('spot1', -3.8, 4.0, 1.5, 30), ('spot2', 3.6, 5., 1.2, 80), ('spot1', 4.6, 12.6, 1.6, 10), ('spot2', -4.4, 13.4, 1.3, 200), ('spot1', .4, 3.6, 1.3, 100), ('spot2', 1.2, 14.0, 1.2, 60)): R.sign(n_, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .0018, t)
R.sign('pipe1', (-7.62, 3.69, 2.2), (0, -1, 0), (1, 0, 0), w=.28); R.sign('drip1', (3.4, 1.05, .031), (0, 0, 1), w=.4); R.sign('drip2', (-4.6, .9, .031), (0, 0, 1), w=.35)
A['wish'] = ['보조 원자로 1호', '수동 시동 크랭크', '1. 냉각 확인  2. 봉 올리기  3. 크랭크 30회', '구리 스위치 만지지 말 것', '제조 2141']
A['views'] = [[[-2.6, 1.75, 1.2], [.6, 1.5, 9]], [[-3.4, 1.65, 3.6], [.2, 1.2, 9]], [[-3.6, 1.65, 4.2], [-6.8, 1.0, 10]], [[3.8, 1.65, 4.6], [6.8, 1.4, 10]], [[-1.2, 1.65, 13.3], [.8, 1.4, 16.6]], [[3.2, 1.65, 4.6], [6.0, 1.0, 0]]]
if COST: print('SPENT', sum(COST.values()), COST.most_common(22))
bake(R, 'aux_reactor', os.path.abspath(sys.argv[sys.argv.index('--') + 1]), eyes(X0, X1, 0, Z1, H, avoid=[(-3.3, 3.3, 6.0, 12.2), (-7.1, -5, 5.6, 12), (5.4, 7.4, 5.8, 12.2)]) + [(0, 1.66, RZ - 2.4), (.4, .5, RZ - 2.4), (-2.5, 2.2, RZ - 2.6), (2.5, 2.2, RZ + 2.6)])
