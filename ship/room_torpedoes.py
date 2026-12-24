"""Torpedo workshop: one great torpedo opened up on its rails, others stowed behind, benches, the tool wall, two tube doors.   blender -b --factory-startup --python room_torpedoes.py -- ../game/godot/models"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_ord import *
R = Room(41); q = random.Random(8); X0, X1, Z1, H = -11.7, 11.7, 11.6, 4.4; A = R.A
LOW, WALL, TRIM, MACH, WOOD, TORP = (.09, .19, .14), (.74, .73, .62), (.70, .42, .05), (.20, .30, .25), (.36, .19, .08), (.10, .13, .15)
shell_(R, X0, X1, Z1, H, 1.4, 2.2, LOW, WALL, TRIM, 'paint', (.22, .235, .22), ribs=(-8.8, -4.4, 4.4, 8.8), rib=(.15, .24, .19), ctint=(.66, .66, .58), door=LOW); redline(R, X0, X1, Z1, H, 1.4); tick(R, 'walls')
def hull(x, y, z, r, prof, mat, tint, n=40, caps=(False, False)): R.lathe((x, y, z), (1, 0, 0), [(r * a, b) for a, b in prof], mat, tint, n, caps=caps)
def torpedo(x, y, z, r=.42, L=7.2, tint=TORP, nose=(.62, .20, .03), n=36, gap=None):
    """tail at x, nose towards +x. gap: (from, to) along it where the skin is off"""
    a, b = gap or (L * .5, L * .5); body = lambda s, e: hull(x, y, z, r, [(1, s), (1, e)], 'paint', tint, n)
    hull(x, y, z, r, [(.30, .42), (.42, .55), (.66, .95), (.86, 1.35), (.97, 1.75), (1, 2.0)], 'paint', tint, n, (True, False))
    if a > 2.0: body(2.0, a)
    if b < L - 1.25: body(b, L - 1.25)
    hull(x, y, z, r, [(1, L - 1.25), (1, L - 1.0), (.97, L - .7), (.88, L - .40), (.72, L - .17), (.50, L - .05), (.25, L - .01), (.004, L)], 'paint', nose, n)
    for s in (2.0, L * .46, L * .66, L - 1.25):
        if not a - .01 < s < b + .01 or gap is None: hull(x, y, z, r, [(1.0, s - .035), (1.012, s - .03), (1.012, s + .03), (1.0, s + .035)], 'steel', WHITE, n); bolts(R, (x + s, y, z), (1, 0, 0), r * 1.003, 0, .01)
    for s, c in ((L - 1.65, YEL), (L - 1.55, YEL)): hull(x, y, z, r, [(1.003, s), (1.003, s + .05)], 'paint', c, n)
    for k in range(4):          # fins with rudders, a ring, two screws turning against each other
        t = k * pi / 2; d = V((0, math.cos(t), math.sin(t))); s = V((1, 0, 0)).cross(d); rot = Matrix((V((1, 0, 0)), d, s)).transposed(); R.box(V((x + .86, y, z)) + d * r * .92, (.44, r * .62, .025), 'paint', tint, .006, rot, seg=1); R.box(V((x + .56, y, z)) + d * r * .92, (.13, r * .56, .018), 'paint', nose, .005, rot, seg=1)
    annulus(R, (x + .52, y, z), (1, 0, 0), r * 1.26, r * 1.20, 0, .46, 'paint', tint, n)
    for s, w, nb in ((.36, 1, 6), (.18, -1, 5)):
        R.lathe((x + s, y, z), (1, 0, 0), [(r * .22, -.07), (r * .27, -.05), (r * .29, .05), (r * .29, .08)], 'steel', BRASS, 20)
        for k in range(nb):
            t = k * 2 * pi / nb + s; P = []
            for j in range(6):
                u = j / 5; rr = r * (.25 + .85 * u); tw = w * (1.05 - .55 * u); ch = r * (.20 + .34 * math.sin(pi * min(1, u * .8 + .12))); d = V((0, math.cos(t + w * u * .35), math.sin(t + w * u * .35))); s_ = V((1, 0, 0)).cross(d); ax = V((1, 0, 0)) * math.sin(tw) + s_ * math.cos(tw); nr = ax.cross(d); o = V((x + s, y, z)) + d * rr; P.append([o - ax * ch / 2, o + nr * .012, o + ax * ch / 2, o - nr * .006])
            R.loft(P, 'steel', BRASS)
    R.lathe((x + .11, y, z), (-1, 0, 0), [(r * .22, 0), (r * .18, .08), (r * .06, .14), (.004, .15)], 'steel', BRASS, 20, caps=(False, False))
def saddle(x, y, z, r, w=.16, base=.0, tint=MACH):
    """cradle under a round body: two arms with rubber"""
    R.box((x, (base + y - r - .10) / 2, z), (w, y - r - .10 - base, r * 1.1), 'paint', tint, .010, seg=1); R.box((x, y - r - .06, z), (w, .09, r * 1.9), 'paint', tint, .010, seg=1)
    for e in (-1, 1): R.box((x, y - r * .80, z + e * r * .72), (w, r * .52, .06), 'paint', tint, .008, RX(e * 42), seg=1); R.box((x, y - r * .75, z + e * r * .69), (w - .02, r * .42, .035), 'rubber', WHITE, .008, RX(e * 42), seg=1)

# ---------------------------------------------------------------- the one on the table: on rails from the stowage to the tubes
TZ, TY, TR = 5.6, 1.30, .46; TX = -4.6; L = 8.2; g0, g1 = 3.0, 5.35
for e in (-1, 1): R.box((1.0, .035, TZ + e * .42), (21.0, .07, .09), 'steel', r=.006, seg=1); R.box((1.0, .008, TZ + e * .42), (21.0, .014, .22), 'paint', DARK, .003, seg=1)
for i in range(27): [R.box((-9.2 + i * .78, .02, TZ + e * .42 + f * .085), (.07, .025, .05), 'steel', r=.004, seg=1) for e in (-1, 1) for f in (-1, 1)]
R.piece = 'Torpedo'; A['pieces']['Torpedo'] = [TX + L / 2, 0, TZ]
torpedo(TX, TY, TZ, TR, L, gap=(g0, g1)); [hull(TX, TY, TZ, TR, [(1.0, s - .05 * e), (1.0, s), (.93, s), (.93, s - .05 * e)], 'steel', WHITE, 40) for s, e in ((g0 + .001, 1),)]
R.lathe((TX + g0 - .02, TY, TZ), (1, 0, 0), [(TR * .985, 0), (TR * .985, .03), (TR * .9, .032)], 'steel', WHITE, 40); R.lathe((TX + g1 + .02, TY, TZ), (-1, 0, 0), [(TR * .985, 0), (TR * .985, .03), (TR * .9, .032)], 'steel', WHITE, 40); bolts(R, (TX + g0 + .012, TY, TZ), (1, 0, 0), TR * .94, 20, .010); bolts(R, (TX + g1 - .012, TY, TZ), (-1, 0, 0), TR * .94, 20, .010)
for k in range(4): t = pi / 4 + k * pi / 2; R.box((TX + (g0 + g1) / 2, TY + math.sin(t) * TR * .88, TZ + math.cos(t) * TR * .88), (g1 - g0, .045, .045), 'steel', r=.004, rot=RX(45), seg=1)          # longerons
# inside: battery cells, the pressure bottle, motor with copper windings, boards, a loom
for i in range(4):
    x = TX + g0 + .13 + i * .165
    for j in range(3): R.box((x, TY - .20 + j * .19, TZ), (.145, .17, .42 if j == 1 else .36), 'plastic', (.62, .20, .03) if (i + j) % 4 else (.10, .30, .40), .008, seg=1); [R.cyl((x + e * .04, TY - .20 + j * .19 + .03, TZ - (.21 if j == 1 else .18)), (x + e * .04, TY - .20 + j * .19 + .03, TZ - (.225 if j == 1 else .195)), .011, 'steel', COPPER if e > 0 else WHITE, 8) for e in (-1, 1)]
R.lathe((TX + g0 + .84, TY, TZ), (1, 0, 0), [(.05, 0), (.16, .03), (.25, .10), (.27, .18), (.27, .42), (.25, .50), (.16, .57), (.05, .60)], 'steel', (.95, .93, .85), 28); [R.lathe((TX + g0 + .84 + s, TY, TZ), (1, 0, 0), [(.276, 0), (.276, .03)], 'paint', TRIM, 28, caps=(False, False)) for s in (.18, .39)]
MX = TX + g0 + 1.56; R.lathe((MX, TY, TZ), (1, 0, 0), [(.10, -.06), (.10, 0), (.30, .01), (.30, .06), (.27, .07)], 'steel', WHITE, 30); R.lathe((MX + .07, TY, TZ), (1, 0, 0), [(.27, 0), (.27, .36)], 'steel', (.6, .6, .6), 30, caps=(False, False)); [R.box((MX + .25, TY + math.sin(t) * .275, TZ + math.cos(t) * .275), (.36, .05, .03), 'steel', COPPER, .010, RX(-math.degrees(t)), seg=1) for t in (i * 2 * pi / 18 for i in range(18))]; R.lathe((MX + .43, TY, TZ), (1, 0, 0), [(.27, 0), (.30, .01), (.30, .06), (.10, .08), (.10, .16), (.05, .165), (.05, .40)], 'steel', WHITE, 30)
for i in range(5): R.box((TX + g0 + 1.99 + i * .055, TY + .26, TZ - .02), (.006, .20, .30), 'plastic', (.05, .25, .10), .001, seg=1); [R.box((TX + g0 + 1.997 + i * .055, TY + .20 + (j % 3) * .05, TZ - .12 + (j // 3) * .10), (.010, .03, .05), 'plastic', BLACK, .002, seg=1) for j in range(6)]
for i in range(7): t = 2.2 + i * .1; c = ((6, 1.6, .3), (1.2, 3, 7), WHITE, (8, 6, .8))[i % 4]; R.pipe([(TX + g0 + .02, TY + .33 - i * .006, TZ - .16 - i * .018), (TX + g0 + .8, TY + .32 + .02 * (i % 3), TZ - .17 - i * .018), (TX + g0 + 1.3, TY + .33 - .015 * (i % 2), TZ - .15 - i * .02), (TX + g0 + 1.95, TY + .30, TZ - .14 - i * .01)], .008, 'rubber', c, n=6, bend=.2)
for i in range(4): c = ((6, 1.6, .3), (1.2, 3, 7), WHITE, (8, 6, .8))[i]; R.pipe([(TX + g0 + .75 + i * .03, TY + .1, TZ - .25), (TX + g0 + .75 + i * .05, TY - .05, TZ - .46 - i * .02), (TX + g0 + .8 + i * .05, TY - .30, TZ - .55), (TX + g0 + .86 + i * .06, TY - .42 - i * .05, TZ - .56)], .007, 'rubber', c, n=6, bend=.15); R.cyl((TX + g0 + .86 + i * .06, TY - .42 - i * .05, TZ - .56), (TX + g0 + .87 + i * .06, TY - .47 - i * .05, TZ - .56), .012, 'plastic', DARK, 8)
R.box((TX + 6.2, TY + .02, TZ - TR - .004), (.40, .30, .02), 'paint', tuple(c * 1.3 for c in TORP), .01, seg=1); R.sign('id', (TX + 6.2, TY + .02, TZ - TR - .014), (0, 0, -1), w=.22); [screw(R, (TX + 6.2 + e * .17, TY + .02 + f * .12, TZ - TR - .014), (0, 0, -1), .010) for e in (-1, 1) for f in (-1, 1)]
R.piece = ''; A['moves']['Torpedo'] = 'rolls +x along the rails with its four cars, up to 2.4 m, when it is loaded'
for i, x in enumerate((TX + 1.9, TX + 2.75, TX + 5.75, TX + 6.8)):         # the four cars it lies on
    R.box((x, .22, TZ), (.62, .10, 1.10), 'paint', TRIM, .012); [R.lathe((x + e * .2, .135, TZ + f * .42 - .03), (0, 0, 1), [(.085, -.018), (.085, 0), (.065, .002), (.065, .06)], 'steel', n=18) for e in (-1, 1) for f in (-1, 1)]; saddle(x, TY, TZ, TR, .20, .27, TRIM); [screw(R, (x + e * .26, .27, TZ + f * .48), (0, 1, 0), .016) for e in (-1, 1) for f in (-1, 1)]
R.block(TX - .1, TX + L + .05, TZ - .58, TZ + .58); tick(R, 'torpedo')
# the skin that came off it, on trestles; drip pan; lamp on a stand
SX, SZ = -1.9, 8.15; P = []
for r_ in (TR, TR - .012): P.append([[(x, .78 + math.sin(t) * r_ * .9 - .10, SZ + math.cos(t) * r_) for t in (.18 + i * (pi - .36) / 16 for i in range(17))] for x in (SX - 1.1, SX + 1.1)])
for g, fl in ((P[0], False), (P[1], True)):
    vs = [p for r in g for p in r]; R.add(vs, [[i, i + 1, 18 + i, 17 + i][::-1 if fl else 1] for i in range(16)], 'paint', TORP if not fl else (.60, .58, .46)); f = [0, 1, 18]; e = (V(vs[1]) - V(vs[0])).cross(V(vs[18]) - V(vs[0])); print('SKIN', round(e.y, 4), fl)
for x in (SX - .75, SX + .75): R.box((x, .70, SZ), (.09, .09, 1.15), 'paint', WOOD, .008, seg=1); [R.box((x + f * .12, .34, SZ + e * .42), (.05, .74, .06), 'paint', WOOD, .006, RZ(f * 14) , seg=1) for e in (-1, 1) for f in (-1, 1)]; R.box((x, .30, SZ), (.05, .05, .84), 'paint', WOOD, .005, seg=1)
R.block(SX - 1.15, SX + 1.15, SZ - .58, SZ + .58); R.lathe((TX + g0 + 1.1, 0, TZ), (0, 1, 0), [(.30, 0), (.34, .06), (.35, .065), (.33, .065), (.29, .01), (.004, .01)], 'steel', (.55, .52, .48), 28); R.lathe((TX + g0 + 1.1, .012, TZ), (0, 1, 0), [(.29, 0), (.004, .001)], 'water', (.12, .08, .02), 24, caps=(False, False))
WX, WZ = -.2, 4.25; [R.pipe([(WX, .55, WZ), (WX + math.cos(t) * .42, .02, WZ + math.sin(t) * .42)], .014, 'paint', YEL, n=8) for t in (.4, 2.5, 4.6)]; R.cyl((WX, .5, WZ), (WX, 1.75, WZ), .016, 'steel', n=10); R.box((WX, 1.82, WZ), (.44, .28, .10), 'paint', YEL, .012, RX(18)); R.lamp((WX - .17, 1.80, WZ + .062), (WX + .17, 1.80, WZ + .062), (0, -.32, .95), .20); R.pipe([(WX, 1.72, WZ - .06), (WX - .05, .8, WZ - .06), (WX - .1, .015, WZ - .25), (WX - .9, .012, WZ - .9), (WX - 1.3, .012, WZ - 2.6), (WX - 2.4, .012, WZ - 3.9), (WX - 2.4, .4, WZ - 4.2)], .010, 'rubber', (6, 1.6, .3), n=7, bend=.3); A['posts'].append([WX, WZ, .42]); tick(R, 'around it')

# ---------------------------------------------------------------- stowage at the back: two high, three long ones in a row
for j, y in enumerate((.72, 1.92)):
    for i, x in enumerate((-10.6, -2.75 + .3, 4.6)):
        if (i, j) == (1, 1): continue
        torpedo(x, y, Z1 - .95, .40, 6.6, TORP if (i + j) % 2 else (.15, .18, .13), (.62, .20, .03) if j == 0 else (.10, .24, .34), 24)
for x in (-9.0, -7.0, -5.3, -.85, 1.15, 2.9, 6.2, 8.2, 9.9):
    z = Z1 - .95
    for e in (-1, 1): R.box((x, 1.35, z + e * .56), (.12, 2.7, .12), 'paint', MACH, .008, seg=1); R.box((x, .012, z + e * .56), (.24, .024, .24), 'steel', r=.003, seg=1); [screw(R, (x + a * .085, .024, z + e * .56 + b * .085), (0, 1, 0), .013) for a in (-1, 1) for b in (-1, 1)]
    for y in (.72, 1.92): saddle(x, y, z, .40, .12, y - .54); R.box((x, y - .52, z), (.12, .10, 1.1), 'paint', MACH, .008, seg=1); R.pipe([(x, y + math.sin(t) * .415, z + math.cos(t) * .415) for t in (i * pi / 8 for i in range(9))], .014, 'cloth', TRIM, n=6, bend=.03, k=1) if not (y > 1 and -1 < x < 3) else None
R.box((0, 2.72, Z1 - .95), (20.4, .05, 1.3), 'paint', MACH, .006, seg=1); [R.sign('stripes', (x, 2.72, Z1 - 1.60), (0, 0, -1)) for x in (-8, 0, 8)] if False else None; R.block(X0 + .7, X1 - .3, Z1 - 1.75, Z1)
for i, (x, w) in enumerate(((-7.8, .7), (-6.8, .5), (-1.6, .8), (.2, .6), (5.4, .7), (7.6, .9))): crate(R, (x, 2.745, Z1 - .95 + (i % 2) * .1), (w, .32 + (i % 3) * .06, .5), (i * 37) % 13 - 6, (OLIVE, (.33, .28, .18), MACH)[i % 3])
tick(R, 'stowage')
# ---------------------------------------------------------------- the tubes: two doors in the bow wall, in line with the rails
for k, z in enumerate((TZ, 2.75)):
    x = X1; y = TY; R.box((x - .12, y, z), (.20, 1.9, 1.9), 'paint', MACH, .03); bolts(R, (x - .22, y, z), (-1, 0, 0), .84, 20, .024); annulus(R, (x - .22, y, z), (-1, 0, 0), .72, .5, 0, .22, 'steel', n=44)
    nm = f'Tube{k + 1}'; R.piece = nm; A['pieces'][nm] = [x - .52, y, z + .86]; R.lathe((x - .44, y, z), (-1, 0, 0), [(.5, -.10), (.68, 0), (.69, .02), (.69, .12), (.66, .14), (.50, .15), (.44, .22), (.18, .26), (.18, .32)], 'paint', LOW if k else TRIM, 44); wheel(R, (x - .86, y, z), (-1, 0, 0), .34, RED if k == 0 else YEL, .018, 5)
    for i in range(10): t = i * 2 * pi / 10 + .3; d = V((0, math.sin(t), math.cos(t))); c = V((x - .60, y, z)); R.cyl(c + d * .24 - V((.07, 0, 0)), c + d * .64, .026, 'steel', n=10); R.box(c + d * .64 + V((.0, 0, 0)), (.08, .10, .08), 'steel', r=.008, rot=RX(-math.degrees(t)), seg=1)
    [R.box((x - .52, y + e * .22, z + .66), (.09, .12, .5), 'paint', LOW if k else TRIM, .012, seg=1) for e in (-1, 1)]; R.piece = ''; A['moves'][nm] = 'swings about y on its hinge at the +z side, 110 degrees'
    R.cyl((x - .52, y - .38, z + .88), (x - .52, y + .38, z + .88), .045, 'steel', n=14); [R.box((x - .36, y + e * .42, z + .88), (.40, .08, .12), 'paint', MACH, .01, seg=1) for e in (-1, 1)]
    R.box((x - .16, 2.62, z), (.16, .26, .8), 'plastic', DARK, .012); [R.cyl((x - .24, 2.62, z - .24 + i * .16), (x - .252, 2.62, z - .24 + i * .16), .042, m, t, 16) for i, (m, t) in enumerate((('glow', WHITE), ('plastic', BLACK), ('plastic', (.25, .15, .02)), ('red', WHITE) if k else ('plastic', BLACK)))]; R.sign(f'n{k + 1}', (x - .22, y + .78, z - .78), (-1, 0, 0), w=.18); gauge(R, (x - .23, y + .76, z + .70), (-1, 0, 0), .08)
    R.pipe([(x - .15, 2.0, z - .7), (x - .15, 2.0, z - 1.1), (x - .15, 4.38, z - 1.1)], .06, 'paint', GRN, n=14, bend=.16); valve(R, (x - .15, 3.1, z - 1.1), (-1, 0, 0), (0, 1, 0), .06, GRN, .16); R.block(x - 1.0, x, z - .98, z + .98)
R.box((X1 - 2.0, .50, 2.75), (1.4, .10, .9), 'paint', MACH, .012); [R.box((X1 - 2.0 + e * .6, .23, 2.75 + f * .36), (.10, .46, .10), 'paint', MACH, .006, seg=1) for e in (-1, 1) for f in (-1, 1)]; [R.cyl((X1 - 2.5 + i * .25, .60, 2.42), (X1 - 2.5 + i * .25, .60, 3.08), .04, 'steel', n=14) for i in range(5)]; R.block(X1 - 2.75, X1 - 1.0, 2.25, 3.25); tick(R, 'tubes')

# ---------------------------------------------------------------- benches along the door wall, tools in their painted places
def bench(x0, x1):
    c = (x0 + x1) / 2; w = x1 - x0; R.box((c, .90, .48), (w, .07, .82), 'paint', WOOD, .010); [R.box((c, .902, .075 + i * .163 + .08), (w - .02, .069, .006), 'paint', tuple(a * .5 for a in WOOD), 0) for i in range(1, 5)]; R.box((c, .89, .895), (w + .01, .09, .015), 'steel', r=.004, seg=1)
    for x in (x0 + .08, c, x1 - .08): [R.box((x, .43, z), (.08, .86, .08), 'paint', LOW, .006, seg=1) for z in (.14, .80)]; R.box((x, .10, .47), (.06, .06, .6), 'paint', LOW, .005, seg=1)
    R.box((c, .26, .47), (w - .1, .03, .68), 'steel', r=.005, seg=1); R.block(x0, x1, 0, .95)
bench(1.5, 6.3); bench(-6.4, -3.6)
def drawers(x, n=5, w=.62): R.box((x, .57, .47), (w, .56, .72), 'paint', RED, .010); [(R.box((x, .335 + i * .54 / n + .27 / n, .84), (w - .05, .54 / n - .012, .02), 'paint', tuple(c * 1.15 for c in RED), .005, seg=1), R.box((x, .335 + i * .54 / n + .40 / n, .858), (w * .6, .014, .022), 'steel', r=.004, seg=1)) for i in range(n)]
drawers(2.2); drawers(5.6, 4); drawers(-5.9, 5)
BD = 3.9; R.box((BD, 1.78, .045), (4.6, 1.15, .03), 'paint', (.50, .52, .46), .006, seg=1); [R.cyl((BD - 2.2 + i * .22, 1.28 + j * .2, .0605), (BD - 2.2 + i * .22, 1.28 + j * .2, .061), .005, 'plastic', BLACK, 6) for i in range(21) for j in range(6)]
M = R.M; UPR = Matrix.Rotation(pi / 2, 4, 'X')
for i in range(9): s = .16 + i * .028; R.M = M @ Matrix.Translation((BD - 2.1 + i * .14, 1.95 - s / 2 + .14, .066)) @ UPR; spanner(R, (0, 0, 0), 90, s)
R.M = M
for i in range(7): x = BD - .65 + i * .10; y = 2.12; R.lathe((x, y, .085), (0, -1, 0), [(.012, 0), (.016, .01), (.016, .09), (.010, .10)], 'plastic', (RED, YEL, (.08, .25, .45))[i % 3], 10); R.cyl((x, y - .10, .085), (x, y - .18 - i * .018, .085), .004, 'steel', n=6); R.box((x, y - .05, .068), (.045, .012, .03), 'steel', r=.002, seg=1)
for i, (w, h) in enumerate(((.13, .38), (.10, .34), (.16, .44))): x = BD + .35 + i * .30; R.cyl((x, 2.18 - h, .10), (x, 2.18, .10), .014, 'paint', WOOD, 10); R.box((x, 2.18, .10), (w, .05, .05), 'steel', r=.006, seg=1); R.box((x, 2.10, .075), (.06, .015, .05), 'steel', r=.002, seg=1)
for i in range(3): R.pipe([(BD + 1.35 + i * .33 + math.cos(a) * (.10 + .01 * i), 1.92 + math.sin(a) * .10, .075 + k * .006) for k, a in ((k, k * pi / 5) for k in range(28))], .009, 'rubber', (WHITE, (6, 1.6, .3), (1.2, 3, 7))[i], n=6, bend=.02, k=1); R.pipe([(BD + 1.35 + i * .33, 1.98, .06), (BD + 1.35 + i * .33, 1.98, .19), (BD + 1.35 + i * .33, 2.01, .20)], .008, 'steel', n=6, bend=.02)
for i in range(6): R.box((BD - 2.0 + i * .19, 1.40, .115), (.17, .11, .12), 'plastic', ((.08, .25, .45), RED, YEL)[i % 3], .010, seg=1); R.box((BD - 2.0 + i * .19, 1.457, .115), (.14, .004, .09), 'steel', (.6, .55, .5), 0)
# on the bench: a vice, a guidance head apart, books of work, a radio
VX = 5.9; R.lathe((VX, .935, .72), (0, 1, 0), [(.11, 0), (.11, .02), (.07, .03), (.07, .07)], 'paint', (.08, .22, .35), 20); R.box((VX, 1.06, .66), (.13, .12, .24), 'paint', (.08, .22, .35), .015); R.box((VX, 1.08, .84), (.13, .13, .06), 'paint', (.08, .22, .35), .012); [R.box((VX, 1.125, z), (.15, .05, .014), 'steel', r=.002, seg=1) for z in (.785, .806)]; R.cyl((VX, 1.02, .87), (VX, 1.02, 1.0), .014, 'steel', n=10); R.cyl((VX - .12, .98, .985), (VX + .10, 1.07, .985), .007, 'steel', n=8)
GX, GZ = 3.7, .52; [R.box((GX + e * .22, .97, GZ), (.05, .07, .34), 'paint', WOOD, .006, seg=1) for e in (-1, 1)]; R.lathe((GX - .32, 1.20, GZ), (1, 0, 0), [(.205, 0), (.205, .03), (.19, .032), (.19, .10), (.205, .102), (.205, .13), (.17, .135), (.17, .30)], 'steel', (.8, .8, .78), 30); R.lathe((GX - .02, 1.20, GZ), (1, 0, 0), [(.17, 0), (.185, .01), (.185, .04), (.16, .13), (.10, .20), (.03, .23), (.004, .232)], 'plastic', (.05, .05, .055), 30); [R.box((GX - .15, 1.20 + math.sin(t) * .185, GZ + math.cos(t) * .185), (.12, .05, .012), 'plastic', (.05, .25, .10), .002, RX(90 - math.degrees(t)), seg=1) for t in (i * pi / 4 for i in range(8))]; [R.pipe([(GX - .32, 1.18 + i * .02, GZ - .05 + i * .03), (GX - .45, 1.16 + i * .02, GZ - .04 + i * .03), (GX - .55, .96, GZ + i * .04), (GX - .75, .945, GZ + .1 + i * .03)], .006, 'rubber', ((6, 1.6, .3), (1.2, 3, 7), WHITE)[i], n=6, bend=.07) for i in range(3)]
R.box((2.9, 1.06, .32), (.42, .24, .26), 'paint', (.55, .56, .48), .012); R.screen((2.86, 1.08, .452), (0, 0, 1), .24, .15, 'pwr'); [R.cyl((3.04, 1.12 - i * .05, .45), (3.04, 1.12 - i * .05, .468), .013, 'plastic', BLACK, 10) for i in range(3)]; [spanner(R, (4.35 + i * .10, .936, .62 - i * .04), 60 + i * 17, .20 + i * .03) for i in range(3)]; mug(R, (4.95, .936, .36), (.62, .52, .20)); clipboard(R, (4.9, .938, .66), -14); R.box((2.2, .955, .60), (.34, .035, .28), 'cloth', (.62, .30, .12), .012, RY(12)); R.lathe((5.35, .936, .28), (0, 1, 0), [(.055, 0), (.055, .16), (.05, .17), (.02, .19), (.02, .21)], 'steel', (.75, .70, .60), 16)
# drill press on the other bench, grinder, magnifier lamp
DX = -4.3; R.box((DX, .955, .46), (.34, .04, .46), 'paint', MACH, .012); R.cyl((DX, .96, .28), (DX, 1.85, .28), .035, 'steel', n=16); R.box((DX, 1.72, .40), (.20, .28, .46), 'paint', MACH, .03); R.lathe((DX, 1.86, .30), (0, 1, 0), [(.13, 0), (.13, .08), (.11, .09)], 'paint', MACH, 24); R.cyl((DX, 1.58, .54), (DX, 1.40, .54), .025, 'steel', n=14); R.cyl((DX, 1.40, .54), (DX, 1.28, .54), .006, 'steel', n=8); R.box((DX, 1.12, .50), (.26, .03, .26), 'steel', r=.006); R.lathe((DX + .10, 1.66, .46), (1, 0, 0), [(.03, 0), (.03, .05)], 'steel', n=12); [R.cyl((DX + .14, 1.66, .46), (DX + .15, 1.66 + math.sin(t) * .17, .46 + math.cos(t) * .17), .007, 'steel', n=8) for t in (.5, 2.6, 4.7)]
R.box((-5.2, 1.04, .40), (.22, .18, .18), 'paint', MACH, .02); [R.lathe((-5.2 + e * .13, 1.05, .40), (e, 0, 0), [(.095, 0), (.095, .035), (.03, .036), (.03, .05)], 'stone', (1.6, 1.6, 1.6), 24) for e in (-1, 1)]; R.sign('drip2', (-5.1, 1.75, .028), (0, 0, 1), w=.36); [R.sign(f'note{i + 1}', (-4.75 + i * .16, 2.05 - i * .05, .030), (0, 0, 1), turn=(i - 1) * 6) for i in range(3)]; R.sign('note1', (2.6, 2.25, .062), (0, 0, 1), turn=4)
for x in (3.1, -4.6):
    R.pipe([(x - .75, .93, .10), (x - .75, 2.62, .10), (x - .75, 2.62, .5)], .014, 'steel', n=8, bend=.06) if False else None; R.box((x, 2.58, .42), (1.9, .06, .22), 'paint', LOW, .01); R.lamp((x - .85, 2.548, .42), (x + .85, 2.548, .42), (0, -1, 0), .15); [R.cyl((x + e * .8, 2.6, .42), (x + e * .8, 2.78, .03), .010, 'steel', n=8) for e in (-1, 1)]
for x, a in ((2.7, 0), (-5.0, 1)): R.lathe((x, 0, 1.25), (0, 1, 0), [(.19, 0), (.19, .02), (.05, .03), (.025, .035), (.025, .60)], 'paint', DARK, 20); R.lathe((x, .60, 1.25), (0, 1, 0), [(.16, 0), (.175, .01), (.175, .05), (.15, .065)], 'cloth', (.28, .09, .03) if a == 0 else (.10, .22, .16), 24); A['posts'].append([x, 1.25, .2])
extinguisher(R, (-1.4, .4, .026), (0, 0, 1)); extinguisher(R, (-1.7, .4, .026), (0, 0, 1)); cabinet(R, (-2.55, 1.45, .026), (0, 0, 1), .8, 1.2, .26, (.30, .40, .34), 4); R.cyl((-2.55, 2.05, .13), (-2.55, 4.35, .13), .025, 'steel', n=8); R.sign('alarm', (0, 2.70, .026), (0, 0, 1), w=.5); R.screen((7.7, 1.75, .06), (0, 0, 1), 1.2, .7, 'tac'); R.box((7.7, 1.75, .035), (1.28, .78, .03), 'plastic', DARK, .008)
# aprons on hooks, a locker, boxes, the welding bottles
for i, t in enumerate(((.20, .30, .25), (.36, .17, .06))): x = 6.75 + i * 2.05 if False else 8.8 + i * .5; R.pipe([(x, 1.78, .026), (x, 1.78, .09), (x, 1.82, .10)], .008, 'steel', n=6, bend=.02); R.loft([[(x + a * w, y, .085 + b * d) for a, b in ((-.5, -.5), (-.25, .1), (0, .5), (.25, .1), (.5, -.5), (0, -.4))] for y, w, d in ((1.80, .10, .05), (1.60, .26, .08), (1.30, .42, .09), (.95, .46, .10), (.72, .48, .11))][::-1], 'cloth', t)
for i, c in enumerate(((.45, .06, .03), (.10, .28, .42))): x = 10.2 + i * .36; R.lathe((x, .06, .40), (0, 1, 0), [(.14, 0), (.15, .02), (.15, 1.10), (.12, 1.24), (.05, 1.30), (.05, 1.36), (.035, 1.37), (.035, 1.46)], 'paint', c, 22); gauge(R, (x - .02, 1.48, .48), (0, 0, 1), .04); R.pipe([(x, 1.42, .48), (x, 1.2, .62), (x + .05, .7, .60), (x - .1, .12, .75), (x - .5, .02, .95), (x - .8, .015, .7)], .010, 'rubber', (6, 1., .4) if i == 0 else (1.2, 3, 7), n=7, bend=.15)
R.box((10.38, .04, .42), (.85, .05, .50), 'steel', r=.006, seg=1); R.block(9.6, 10.85, 0, .75)
for i in range(3): x = X0 + .32; z = 1.0 + i * .62; R.box((x, .98, z), (.55, 1.9, .60), 'paint', (.22, .34, .28), .010); R.box((x + .28, .98, z), (.014, 1.82, .55), 'paint', (.26, .40, .33), .005, seg=1); [R.box((x + .289, 1.68 - k * .035, z), (.004, .010, .30), 'rubber', BLACK, 0) for k in range(5)]; R.box((x + .30, 1.0, z + .20), (.025, .10, .02), 'steel', r=.004, seg=1); R.sign(f'n{i + 1}', (x + .2875, 1.82, z), (1, 0, 0), w=.06)
R.block(X0, X0 + .65, .65, 2.6); crate(R, (X0 + .45, 1.94, 1.3), (.42, .26, .5), 5, (.33, .28, .18)); [crate(R, c, d, y, t) for c, d, y, t in (((X0 + .55, 0, 3.5), (.7, .45, .8), 3, OLIVE), ((X0 + .52, .45, 3.45), (.55, .34, .6), -8, (.33, .28, .18)), ((X0 + .6, 0, 4.4), (.7, .5, .7), 11, (.33, .28, .18)))]; R.block(X0, X0 + 1.0, 3.05, 4.85)
R.screen((X0 + .06, 1.85, 6.2), (1, 0, 0), .9, .55, 'log'); cabinet(R, (X0 + .026, 1.35, 7.6), (1, 0, 0), .9, 1.3, .28, (.30, .40, .34), 8); cabinet(R, (X0 + .026, 1.45, 8.75), (1, 0, 0), .6, .8, .2, (.30, .40, .34), 9)
# two chain hoists on a beam over the work
R.box((0, 4.06, TZ), (22.8, .20, .03), 'paint', YEL, .004, seg=1); [R.box((0, y, TZ), (22.8, .025, .15), 'paint', YEL, .004, seg=1) for y in (3.97, 4.16)]; [R.box((x, 4.28, TZ), (.1, .22, .1), 'paint', YEL, .004, seg=1) for x in (-11, -8.8, -4.4, 0, 4.4, 8.8, 11)]
for k, (x, y) in enumerate(((-6.6, 2.35), (4.2, 2.75))):
    nm = f'Hoist{k + 1}'; R.piece = nm; A['pieces'][nm] = [x, 3.95, TZ]; [R.box((x, 3.92, TZ + e * .11), (.30, .26, .02), 'paint', DARK, .006, seg=1) for e in (-1, 1)]; R.box((x, 3.79, TZ), (.24, .05, .24), 'paint', DARK, .006, seg=1); R.lathe((x, 3.58, TZ - .16), (0, 0, 1), [(.10, 0), (.16, .02), (.17, .05), (.17, .24), (.14, .30), (.08, .32)], 'paint', TRIM, 26); R.sign('id', (x, 3.58, TZ - .162), (0, 0, -1), w=.12)
    for e, b in ((.09, y), (-.09, y - .15 if False else 1.9)):
        n = int((3.5 - b) / .036); [R.box((x + e, 3.48 - i * .036, TZ), (.022 if i % 2 else .008, .044, .008 if i % 2 else .022), 'steel', r=0) for i in range(n)]
    R.box((x + .09, y - .04, TZ), (.09, .14, .07), 'paint', TRIM, .014); R.pipe([(x + .09, y - .10, TZ), (x + .09, y - .16, TZ), (x + .13, y - .21, TZ), (x + .09, y - .26, TZ), (x + .05, y - .22, TZ)], .013, 'steel', n=8, bend=.025); R.piece = ''; A['moves'][nm] = 'runs along x on the beam'
for i, (r, t) in enumerate(((.075, GRN), (.05, TRIM), (.05, (.60, .60, .52)))): pline(R, (X0 + .1, 3.95, 1.5 + i * .25), (X1 - .1, 3.95, 1.5 + i * .25), r, t, clamp=(0, .42, 0), step=3.8)
tray(R, (X0 + .3, 3.98, 8.7), (X1 - .3, 3.98, 8.7), .36, 7, .40, 6); tick(R, 'things')
for z in (3.6, 7.3):
    for x in (-9.0, -5.4, -1.8, 1.8, 5.4, 9.0): R.box((x, 4.20, z), (1.86, .09, .52), 'paint', (.60, .60, .54), .012); R.lamp((x - .86, 4.143, z), (x + .86, 4.143, z), (0, -1, 0), .40); [R.cyl((x + k, 4.23, z), (x + k, H, z), .012, 'steel', n=6) for k in (-.7, .7)]
for x in (-7.5, -2.5, 2.5, 7.5): R.box((x, 3.35, Z1 - .10), (1.6, .10, .18), 'paint', LOW, .01); R.lamp((x - .7, 3.35, Z1 - .195), (x + .7, 3.35, Z1 - .195), (0, -.3, -1), .09)
beacon(R, 1.3, 3.55, .22); beacon(R, X1 - .22, 3.3, 4.2)
for z in (TZ - .95, TZ + .95): R.box((1.0, .0025, z), (21., .003, .08), 'paint', YEL, 0)
[R.sign(n, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .002, t) for n, x, z, w, t in (('spot1', -1.2, 4.4, 1.5, 20), ('spot2', .4, 7.2, 1.3, 80), ('spot1', 4.2, 1.9, 1.3, 150), ('spot2', -5.2, 1.9, 1.2, 10), ('spot1', -8.2, 7.8, 1.5, 200))]
A['wish'] = ['어뢰 정비실', '발사관 5 / 6', '탄두 분리 확인', '공구는 제자리에', '수리 중 · 전원 넣지 말 것', '보호 안경 착용']
A['views'] = [[(0, 1.66, .5), (-.6, 1.2, 6)], [(-3.6, 1.75, 3.0), (1.6, 1.0, 6.0)], [(-10.4, 1.8, 9.0), (4, 1.2, 4)], [(6.2, 1.7, 3.6), (11.7, 1.3, 4.6)], [(1.0, 1.66, 2.9), (4.4, 1.35, .1)], [(3.6, 1.7, 7.6), (-4, 1.4, 11.2)]]
go(R, 'torpedoes', X0, X1, Z1, H, [(-1.0, 1.3, 4.9), (-.8, 1.9, 5.6), (10.4, 1.3, 4.4)])
