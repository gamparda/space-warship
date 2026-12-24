"""The men's wash room of deck 4: urinals, cabins of dark wood, one long steel trough to wash and shave at. Slate tiles, bare steel, warm light.
blender -b --factory-startup --python room_wc_men.py -- ../game/godot/models"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_fix import *
R = Room(42); A = R.A; X0, X1, Z1, H = -1.6, 10.1, 5.7, 2.7; SLATE, PLASTER, OAK, NAVY = (.34, .42, .50), (.74, .74, .70), (.40, .22, .10), (.06, .10, .17); CZ = 4.12
shell(R, X0, X1, 0, Z1, H, 'walltile', SLATE, 'floortile', (1.5, 1.5, 1.45), 'panel', WHITE, leaf=(.78, .76, .68))
for a, b in (((X0, 0), (X1, 0)), ((X1, 0), (X1, Z1)), ((X1, Z1), (X0, Z1)), ((X0, Z1), (X0, 0))):      # painted above the tiles
    a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); d = (b - a).normalized(); n = V((-d.z, 0, d.x)); L = (b - a).length; m = (a + b) / 2; rot = Matrix((d, V((0, 1, 0)), n)).transposed(); R.box(m + V((0, 2.42, 0)) + n * .008, (L, .56, .016), 'paint', PLASTER, .003, rot); R.box(m + V((0, 2.13, 0)) + n * .012, (L, .035, .024), 'steel', r=.004, rot=rot)
for x in (.86, 7.02, 9.9 - .02): rib(R, x, 0, Z1 if x < 1 else CZ + .1, H, NAVY, both=False)
for a, b in ((-.9, .6), (1.6, 3.8), (4.8, 6.8), (7.6, 9.4)): R.lamp((a, H - .006, 2.35), (b, H - .006, 2.35), (0, -1, 0), .20)
R.lamp((3.95, H - .02, CZ - .10), (9.6, H - .02, CZ - .10), (0, -1, -.3), .02, 'red', False); R.lamp((-1.4, 1.52, Z1 - .02), (3.5, 1.52, Z1 - .02), (0, 0, -1), .018, 'red', False); R.lamp((X0 + .015, .14, .3), (X0 + .015, .14, 5.2), (1, 0, 0), .018, 'red', False)
# ---- the trough
TX0, TX1, TH, TD = 1.30, 6.60, .88, .56; tm = (TX0 + TX1) / 2; TL = TX1 - TX0
S_ = [(.02, TH), (.055, TH), (.060, TH - .006), (.075, TH - .13), (.13, TH - .20), (.28, TH - .225), (.42, TH - .20), (.485, TH - .12), (.500, TH - .006), (.505, TH), (.55, TH), (.558, TH - .006), (.558, TH - .055), (.548, TH - .055), (.540, TH - .02), (.510, TH - .03), (.495, TH - .14), (.43, TH - .215), (.28, TH - .240), (.12, TH - .215), (.02, TH - .15)]
R.loft([[(x, y, z) for z, y in S_] for x in (TX0, TX0 + TL * .25, tm, TX0 + TL * .75, TX1)], 'steel', caps=(True, True)) if False else R.loft([[(x, y, z) for z, y in S_] for x in (TX0, TX0 + TL / 3, TX1 - TL / 3, TX1)], 'steel', caps=(False, False))
for x, q in ((TX0, -1), (TX1, 1)): R.box((x + q * .004, TH - .115, .29), (.012, .25, .545), 'steel', r=.004)
for x in (TX0 + .3, tm - .75, tm + .75, TX1 - .3):
    R.pipe([(x, 0, .46), (x, TH - .26, .46), (x, TH - .26, .02)], .020, 'steel', n=14, bend=.05); R.lathe((x, 0, .46), (0, 1, 0), [(.040, 0), (.040, .005), (.024, .012)], 'steel', n=20); [screw(R, (x + math.cos(t) * .031, .005, .46 + math.sin(t) * .031), (0, 1, 0), .005) for t in (.8, 2.4, 3.9, 5.5)]; R.box((x, TH - .15, .30), (.03, .10, .44), 'steel', r=.004)
for x in (tm - 1.4, tm + 1.4): R.lathe((x, TH - .222, .28), (0, 1, 0), [(.050, 0), (.050, .003), (.044, .005), (.034, .003), (0, .003)], 'steel', n=26); [R.cyl((x + math.cos(t) * .022, TH - .2188, .28 + math.sin(t) * .022), (x + math.cos(t) * .022, TH - .2182, .28 + math.sin(t) * .022), .005, 'rubber', BLACK, n=8, e=.0001) for t in [i * pi / 3 for i in range(6)]]; R.pipe([(x, TH - .24, .28), (x, .42, .28), (x, .42, .004)], .028, 'steel', n=16, bend=.07); R.lathe((x, .56, .28), (0, 1, 0), [(.034, -.08), (.048, -.075), (.048, .04), (.040, .05), (.030, .055)], 'steel', n=24)
TAPS = [TX0 + TL * (i + .5) / 5 for i in range(5)]
for i, x in enumerate(TAPS):                                # wall taps with long levers, a pedal under each
    R.lathe((x, 1.10, 0), (0, 0, 1), [(.034, 0), (.034, .006), (.022, .010), (.022, .06), (.026, .064), (.026, .10), (.018, .108), (0, .110)], 'steel', n=24); R.pipe([(x, 1.10, .08), (x, 1.115, .15), (x, 1.115, .24), (x, 1.045, .255)], .013, 'steel', n=14, bend=.05, k=8); R.lathe((x, 1.052, .2535), (0, -1, .05), [(.013, 0), (.0165, .002), (.0165, .018), (.013, .021), (.011, .016), (0, .016)], 'steel', n=18)
    R.pipe([(x, 1.125, .082), (x, 1.16, .085), (x + .02, 1.19, .17)], .006, 'steel', n=10, bend=.02); R.cyl((x + .02, 1.19, .165), (x + .022, 1.193, .20), .009, 'plastic', (.75, .1, .06) if i % 2 else (.1, .3, .7), n=12)
    R.box((x, .012, .50), (.12, .024, .10), 'steel', r=.004); R.box((x, .055, .54), (.09, .012, .16), 'rubber', WHITE, .004, rot=Matrix.Rotation(.28, 3, 'X')); R.pipe([(x + .08, .02, .47), (x + .08, .02, .06), (x + .08, 1.02, .02)], .007, 'steel', n=8, bend=.05)
    if i: R.box((x - TL / 10, 1.21, .035), (.09, .012, .07), 'steel', r=.003)
    A.setdefault('tub', []).append([round(x, 3), TH - .215, .262, 1.03, .256])
# mirror, light and the shelf under it with what shaving takes
MY0, MY1 = 1.32, 2.0; R.piece = 'Mirror'; R.quad((TX0, MY0, .030), (TX1, MY0, .030), (TX1, MY1, .030), (TX0, MY1, .030), 'mirror'); R.piece = ''; A['pieces']['Mirror'] = [0, 0, 0]; A['mirror'] = [TX0, TX1, MY0, MY1, .030]; R.box((tm, (MY0 + MY1) / 2, .014), (TL, MY1 - MY0, .026), 'plastic', DARK, 0)
for x in np.linspace(TX0 + .05, TX1 - .05, 9):
    for y in (MY0 + .012, MY1 - .012): R.box((float(x), y, .032), (.03, .024, .008), 'steel', r=.002)
R.box((tm, 1.285, .065), (TL, .010, .11), 'steel', r=.003); R.box((tm, 1.299, .119), (TL, .020, .003), 'steel', r=.001); [R.box((x, 1.262, .05), (.012, .045, .08), 'steel', r=.002) for x in np.linspace(TX0 + .2, TX1 - .2, 6)]
R.box((tm, 2.075, .055), (TL, .09, .10), 'paint', NAVY, .006); R.lamp((TX0 + .05, 2.024, .068), (TX1 - .05, 2.024, .068), (0, -1, .35), .05, frame=False)
SY = 1.290
def razor(x, z, yaw):
    with put(R, x, SY + .007, z, yaw): R.lathe((-.05, 0, 0), (1, 0, 0), [(.004, 0), (.0065, .01), (.005, .05), (.0045, .09)], 'steel', n=12); R.box((.047, 0, 0), (.012, .010, .042), 'steel', r=.003); R.box((.054, 0, 0), (.003, .004, .040), 'steel', r=0)
def shavebrush(x, z): R.lathe((x, SY, z), (0, 1, 0), [(.017, 0), (.018, .004), (.013, .016), (.012, .030), (.015, .042), (.012, .046)], 'ceramic', (.10, .09, .08), 18); R.lathe((x, SY + .044, z), (0, 1, 0), [(.010, 0), (.015, .018), (.018, .036), (.012, .046), (0, .048)], 'cloth', (.62, .50, .36), 16)
def tube(x, z, yaw, c):
    with put(R, x, SY + .012, z, yaw): R.loft([[(k, math.sin(t) * b, math.cos(t) * a) for t in (i * 2 * pi / 16 for i in range(16))] for k, a, b in ((-.07, .022, .0015), (-.05, .020, .006), (.0, .016, .011), (.045, .014, .012), (.05, .008, .008))], 'plastic', c); R.cyl((.05, 0, 0), (.066, 0, 0), .009, 'plastic', WHITE, n=14)
def glassb(x, z, c, h=.12): R.box((x, SY + h * .4, z), (.055, h * .8, .032), 'ceramic', c, .008, seg=3); R.cyl((x, SY + h * .8, z), (x, SY + h, z), .012, 'plastic', BLACK, n=14)
razor(1.62, .075, 12); shavebrush(1.76, .06); mug(R, 1.90, SY, .062, (.70, .66, .58), 30); tube(2.55, .06, 5, (.12, .40, .30)); glassb(2.72, .06, (.10, .22, .42)); razor(3.15, .07, -8); bottle(R, 3.32, SY, .06, .17, .026, (.85, .85, .82), (.6, .1, .06)); shavebrush(4.32, .065); R.lathe((4.45, SY, .062), (0, 1, 0), [(.036, 0), (.042, .004), (.045, .025), (.041, .025), (.036, .008), (0, .010)], 'ceramic', (.75, .74, .70), 26); glassb(5.05, .06, (.45, .28, .08), .14); tube(5.35, .065, -10, WHITE); mug(R, 6.2, SY, .062, (.15, .25, .36), 80)
for k, c in enumerate(((.75, .12, .08), (.12, .35, .65))): p0 = V((1.90 + k * .012 - .006, SY + .012, .062)); p1 = p0 + V((.03 - .055 * k, .165, -.018)); R.pipe([p0, p1], .0042, 'plastic', c, n=8); R.box(p1, (.010, .026, .012), 'plastic', WHITE, .002)
for x in (tm - TL / 5, tm + TL / 5): bottle(R, x, TH, .30, .0, .03) if False else R.box((x, 1.02, .05), (.11, .16, .095), 'plastic', (.86, .86, .84), .014, seg=3); R.box((x, .945, .075), (.07, .020, .06), 'plastic', DARK, .006); R.box((x, 1.045, .0985), (.03, .05, .002), 'plastic', (.75, .32, .07), 0)
folded(R, (1.55, TH, .53), 0, WHITE) if False else hung(R, (TX0 - .02, .80, .45), (-1, 0, 0), (.95, .93, .88), .30, .42, 3, .2); hung(R, (.94, 1.62, 0.002), (0, 0, 1), (.22, .30, .42), .30, .62, 6)
# ---- urinals
UN, UP, UX = 5, .86, -.98; UZ = Z1
def loop(w, y0, y1, zt, zb, n=44, e=2.5): return [(w * abs(math.cos(t)) ** (2 / e) * math.copysign(1, math.cos(t)), (y0 + y1) / 2 + (y1 - y0) / 2 * abs(math.sin(t)) ** (2 / e) * math.copysign(1, math.sin(t)), zt + (zb - zt) * (1 - abs(math.sin(t)) ** (2 / e) * math.copysign(1, math.sin(t))) / 2) for t in (i * 2 * pi / n for i in range(n))]
def urinal(x, number):
    with put(R, x, 0, UZ - .03, 180):
        R.loft([loop(.165, .56, 1.20, .0, .0), loop(.178, .545, 1.205, .03, .10), loop(.182, .535, 1.205, .09, .24), loop(.180, .53, 1.20, .13, .325), loop(.172, .54, 1.192, .142, .342), loop(.158, .555, 1.178, .140, .338), loop(.150, .57, 1.168, .122, .310), loop(.142, .585, 1.155, .085, .235), loop(.125, .60, 1.13, .050, .15), loop(.090, .615, 1.08, .036, .10), loop(.040, .70, 1.0, .030, .055)], 'ceramic', caps=(False, True))
        R.lathe((0, .635, .115), (0, 1, .55), [(.032, 0), (.032, .004), (.026, .007), (.018, .004), (0, .004)], 'steel', n=22); [R.box((dx, .640 + dz * .5, .117 + dz), (.004, .004, .004), 'rubber', BLACK, 0) for dx in (-.008, .008) for dz in (-.006, .006)]
        R.cyl((0, 1.12, .035), (0, 1.12, .062), .014, 'steel', n=16); R.box((0, 1.38, .004), (.12, .16, .012), 'steel', r=.005); R.box((0, 1.405, .0112), (.035, .022, .003), 'plastic', BLACK, .001); R.cyl((0, 1.345, .010), (0, 1.345, .016), .017, 'steel', n=18)
        R.pipe([(0, .55, .10), (0, .44, .10), (0, .44, .0)], .022, 'steel', n=14, bend=.05); R.lathe((0, .44, .002), (0, 0, 1), [(.045, 0), (.045, .004), (.026, .012)], 'steel', n=22); [R.cyl((q * .10, .53, .02), (q * .10, .50, .02), .008, 'steel', n=10) for q in (-1, 1)]
        if number % 2: R.lathe((.02, .640, .16), (0, 1, .3), [(.028, 0), (.030, .004), (.028, .012), (0, .014)], 'plastic', (.30, .55, .75), 18)
R.box((UX + UP * (UN - 1) / 2, .90, UZ - .018), (UP * UN + .06, 1.76, .024), 'steel', r=.004)
for i in range(UN):
    x = UX + UP * i; urinal(x, i); R.block(x - .18, x + .18, UZ - .36, UZ, .06)
    if i < UN - 1:
        with put(R, x + UP / 2, 0, UZ - .03, 180): R.box((0, 1.05, .24), (.022, .92, .44), 'paint', OAK, .010, seg=3); [R.box((0, y, .015), (.05, .05, .03), 'steel', r=.004) for y in (.70, 1.40)]; [R.box((q * .013, 1.05, .24), (.003, .80, .33), 'paint', NAVY, .001) for q in (-1, 1)]
    paper(R, (x, 1.66, UZ), (0, 0, -1), .16, .21, (1.05, 1.02, .92) if i % 2 else (.80, .95, 1.05), RN.uniform(-1.5, 1.5), 7) if i != 3 else None
R.box((UX + UP * (UN - 1) / 2, .006, UZ - .33), (UP * UN + .1, .014, .62), 'floortile', (.8, .85, .9), .004); [drain(R, UX + UP * k, UZ - .30, .0135, .05) for k in (.5, 2.5)]
A['posts'] += []
# ---- cabins
LAM, P, W0, NC, TOP, BOT = OAK, 1.18, 3.92, 5, 2.08, .13
for i in range(NC + 1):
    x = min(W0 + i * P, X1 - .013); R.box((x, (TOP + BOT) / 2, (CZ + Z1) / 2), (.028, TOP - BOT, Z1 - CZ - .02), 'paint', LAM, .004); R.box((x, BOT + .10, (CZ + Z1) / 2), (.032, .18, Z1 - CZ - .06), 'steel', r=.002)
    for z in (CZ + .10, Z1 - .15): R.lathe((x, 0, z), (0, 1, 0), [(.034, 0), (.034, .006), (.015, .012), (.015, BOT - .01), (.021, BOT)], 'steel', n=18)
    R.block(x - .014, x + .014, CZ, Z1)
R.box((W0 + NC * P / 2, TOP + .025, CZ), (NC * P + .03, .05, .045), 'steel', r=.006)
for i in range(NC):
    x0, x1 = W0 + i * P, min(W0 + (i + 1) * P, X1 - .013); a, b, xc = x0 + .20, x1 - .30, (x0 + x1) / 2
    for u, v in ((x0, a), (b, x1)): R.box(((u + v) / 2, (TOP + BOT) / 2, CZ), (v - u, TOP - BOT, .028), 'paint', LAM, .004); R.lathe((v - .05 if u == x0 else u + .05, 0, CZ), (0, 1, 0), [(.026, 0), (.026, .006), (.012, .012), (.012, BOT)], 'steel', n=16)
    cabin_leaf(R, 'Stall%d' % i, a, b, CZ, BOT + .02, TOP - .03, (.115, .19, .27), 'n%d' % (i + 1), 'busy' if i == 1 else 'free'); R.block(x0, a, CZ - .014, CZ + .014, .05); R.block(b, x1, CZ - .014, CZ + .014, .05); R.block(xc - .20, xc + .20, Z1 - .62, Z1, .08)
    toilet(R, xc, Z1 - .012, 180, i in (0, 2, 4), (.50, .54, .56), 'steel'); roll(R, (x1 - .016, .74, Z1 - .62), (-1, 0, 0), tail=.09 if i != 2 else 0.); R.lathe((x1 - .06, .0, Z1 - .30), (0, 1, 0), [(.018, 0), (.045, .004), (.050, .02), (.012, .024), (.010, .26), (.016, .265)], 'plastic', DARK, 18); [R.lathe((x1 - .06, .03 + k * .102, Z1 - .30), (0, 1, 0), [(.020, 0), (.047, 0), (.049, .002), (.049, .098), (.047, .1), (.020, .1)], 'cloth', (1.2, 1.2, 1.18), 22, caps=(False, False)) for k in range(1 + i % 2)]
    R.lamp((xc - .22, H - .006, 4.95), (xc + .22, H - .006, 4.95), (0, -1, 0), .13); R.pipe([(b + .15, 1.70, CZ + .015), (b + .15, 1.70, CZ + .05), (b + .15, 1.73, CZ + .06)], .006, 'steel', n=8, bend=.012)
    if i == 3: hung(R, (x0 + .016, 1.72, 4.7), (1, 0, 0), (.45, .28, .10), .44, .9, 8)
    if i == 0: paper(R, (x0 + .0145, 1.35, 5.0), (1, 0, 0), .15, .21, (1.1, 1.08, .98), 2, 9); R.box((x0 + .16, .012, 5.3), (.21, .012, .28), 'cloth', (.7, .25, .12), .003, rot=Matrix.Rotation(.4, 3, 'Y')); R.box((x0 + .16, .0195, 5.3), (.20, .004, .27), 'cloth', (1.1, 1.05, .95), .001, rot=Matrix.Rotation(.46, 3, 'Y'))
R.A['moves'].append('Stall0-4: doors turn about their hinge (y), outwards')
# ---- the far end: bench, boots, kit bag, scales, dryers; the near end: hooks and lockers for wash bags
bench(R, 9.72, 2.75, 1.5, 90, OAK); R.block(9.54, 9.90, 2.0, 3.5)
def boot(x, y, z, yaw, lean=0.):
    with put(R, x, y, z, yaw):
        el = lambda cx, cy, a, b, n=22: [(cx + a * math.cos(t), cy, b * math.sin(t)) for t in (i * 2 * pi / n for i in range(n))]
        R.loft([el(.035, 0, .140, .048), el(.035, .022, .143, .050), el(.035, .028, .138, .047)], 'rubber', WHITE); R.loft([el(.030, .028, .134, .045), el(.026, .06, .126, .045), el(.006, .095, .098, .044), el(-.030, .13, .066, .043), el(-.042, .18, .058, .044), el(-.044, .25, .062, .048), el(-.044, .285, .064, .050), el(-.044, .285, .054, .041), el(-.044, .20, .048, .036)], 'plastic', (.055, .048, .042), caps=(True, True))
        for k in range(5): R.pipe([(.052 - k * .017 - .03, .105 + k * .032, -.026), (.060 - k * .017 - .02, .112 + k * .034, 0), (.052 - k * .017 - .03, .105 + k * .032, .026)], .0028, 'cloth', (.5, .45, .35), n=6, bend=.02, k=3)
boot(9.62, 0, 2.35, 200); boot(9.70, 0, 2.22, 188)
R.loft([[(9.72 + k, .60 + math.sin(t) * .13 * s, 3.12 + math.cos(t) * .15 * s) for t in (i * 2 * pi / 22 for i in range(22))] for k, s in ((-.001, .0),)] if False else [[(9.72 + math.cos(t) * .135 * s, .585 + math.sin(t) * .13 * s, 3.12 + k) for t in (i * 2 * pi / 24 for i in range(24))] for k, s in ((-.27, .80), (-.26, .95), (-.20, 1.0), (.0, 1.03), (.20, 1.0), (.26, .95), (.27, .80))], 'cloth', (.18, .24, .17)); [R.pipe([(9.60, .60, 3.12 + q), (9.60, .73, 3.12 + q), (9.72, .84, 3.12 + q * .5), (9.84, .73, 3.12 + q), (9.84, .60, 3.12 + q)], .010, 'cloth', (.08, .09, .07), n=8, bend=.08) for q in (-.13, .13)]; R.pipe([(9.72, .722, 2.88), (9.72, .725, 3.36)], .004, 'steel', n=6)
folded(R, (9.72, .45, 2.45), 80, (.22, .30, .42), .28, .20, 4)
dryer(R, 7.45, 1.22, 0, 0); dryer(R, 7.95, 1.22, 0, 0); towels_box(R, 8.5, 1.32, 0, 0); bin_(R, 8.5, .24, seed=50); crumple(R, (8.82, .03, .55), .045, 60)
R.box((9.35, .045, .42), (.36, .05, .36), 'paint', (.80, .80, .76), .012); R.box((9.35, .072, .42), (.30, .004, .30), 'rubber', WHITE, .001); R.box((9.35, .076, .30), (.12, .006, .045), 'plastic', BLACK, .002); R.box((9.35, .0795, .30), (.07, .001, .022), 'glow', r=0)       # scales
screen(R, (X1 - .055, 1.66, 1.25), (-1, 0, 0), .95, .56, 'log'); beacon(R, X1, 2.42, .45, (-1, 0, 0)); R.box((X1 - .045, 2.24, 1.25), (.06, .12, .40), 'paint', DARK, .006); R.sign('alarm', (X1 - .075, 2.24, 1.25), (-1, 0, 0), w=.36); R.sign('wash', (.42 + .3, 1.50, .001), (0, 0, 1), w=.0) if False else R.sign('wash', (7.70, 1.72, .001), (0, 0, 1), w=.27); R.sign('note2', (6.35, 1.8, .031), (0, 0, 1), turn=5); R.sign('note1', (W0 + 2 * P + .55, 1.52, CZ - .0145), (0, 0, -1), turn=-5)
LX = X0 + .20
for i in range(4):                                         # wash bags in pigeonholes
    for j in range(6): z = 1.0 + i * .36; y = .72 + j * .26; pass
R.box((LX - .19, 1.38, 1.60), (.02, 1.56, 1.54), 'paint', OAK, .003)
for i in range(5): R.box((LX - .02, 1.38, .84 + i * .38), (.34, 1.56, .020), 'paint', OAK, .004)
for j in range(7): R.box((LX - .02, .61 + j * .257, 1.60), (.34, .018, 1.54), 'paint', OAK, .003)
COL = [(.10, .22, .32), (.45, .16, .08), (.16, .20, .12), (.40, .36, .28), (.12, .12, .13), (.50, .36, .10)]
for i in range(4):
    for j in range(6):
        c = (LX - .02, .62 + j * .257, 1.03 + i * .38); k = RN.random(); R.box((X0 + .3535, .612 + j * .257, 1.03 + i * .38), (.003, .014, .10), 'steel', r=0)
        if k < .45: R.box((c[0] + RN.uniform(-.02, .03), c[1] + .065, c[2]), (.15, .13, .24), 'cloth', COL[(i * 3 + j) % 6], .035, seg=3, rot=Matrix.Rotation(RN.uniform(-.12, .12), 3, 'Y')); R.pipe([(c[0] + .02, c[1] + .131, c[2] - .10), (c[0] + .02, c[1] + .134, c[2] + .10)], .004, 'steel', n=6)
        elif k < .70: folded(R, (c[0] + .01, c[1], c[2]), 90 + RN.uniform(-5, 5), [WHITE, (.22, .30, .42), (.95, .93, .88)][(i + j) % 3], .27, .22, RN.randint(3, 7))
        elif k < .85: bottle(R, c[0] + .05, c[1], c[2] - .07, .18, .03, COL[(i + j) % 6]); bottle(R, c[0] + .02, c[1], c[2] + .03, .15, .026, (.8, .8, .78), BLACK)
R.box((LX - .02, .30, 1.60), (.34, .58, 1.54), 'paint', NAVY, .006); [(R.box((X0 + .354, .32, .84 + .77 * (i + .5)), (.012, .50, .74), 'paint', OAK, .005), R.box((X0 + .366, .50, .84 + .77 * (i + .5)), (.016, .018, .16), 'steel', r=.004)) for i in range(2)]; R.block(X0, X0 + .35, .82, 2.38)
for z in (2.75, 3.05, 3.35, 3.65): R.pipe([(X0 + .002, 1.62, z), (X0 + .055, 1.61, z), (X0 + .062, 1.65, z)], .006, 'steel', n=10, bend=.014)
R.box((X0 + .010, 1.625, 3.2), (.018, .08, 1.15), 'paint', OAK, .004); hung(R, (X0 + .02, 1.63, 2.75), (1, 0, 0), (.40, .26, .10), .42, .95, 11, hook=False); hung(R, (X0 + .02, 1.63, 3.35), (1, 0, 0), (.20, .26, .20), .40, .88, 12, hook=False)
extinguisher(R, X0 + .002, .50, 4.25, 90); jbox(R, (X0, 1.55, 4.7), (1, 0, 0)); socket(R, (6.86, 1.2, 0), (0, 0, 1), 2)
grille(R, (2.7, H - .002, 3.4), (0, -1, 0), .6, .35, up=(0, 0, 1)); grille(R, (8.4, H - .002, 3.4), (0, -1, 0), .6, .35, up=(0, 0, 1))
for z, y, r, m, t in ((.13, 2.54, .040, 'paint', (.10, .30, .17)), (.23, 2.56, .026, 'paint', (.50, .09, .05)), (.31, 2.57, .016, 'steel', WHITE)): pipe_run(R, (X0, y, z), (X1, y, z), r, m, t, (.25, .62), (.08, .24, .40, .55, .70, .86))
pipe_run(R, (-1.5, 2.45, Z1 - .07), (3.7, 2.45, Z1 - .07), .034, tint=(.10, .30, .17), flanges=(.4,), clamps=(.1, .35, .6, .85)); [R.pipe([(UX + UP * k, 2.43, Z1 - .07), (UX + UP * k, 1.46, Z1 - .045)], .011, 'steel', n=10) for k in range(UN)]; wheel(R, (3.3, 2.38, Z1 - .13), (0, -.5, -1), .055)
R.sign('pipe1', (4.0, 2.54, .1705), (0, 0, 1), w=.2); R.sign('pipe2', (4.4, 2.56, .2565), (0, 0, 1), w=.17)
for x, z in ((3.9, 1.5), (7.6, 3.2)): drain(R, x, z)
for n_, x, z, w, t in (('spot1', 2.6, 1.2, .9, 20), ('spot2', .8, 4.6, .9, 70), ('spot1', 5.4, 3.2, .9, 200), ('spot2', 8.2, 2.0, 1., 120)): R.sign(n_, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .0012, t)
R.block(TX0, TX1, 0, TD)
A['wish'] = ['남자 화장실 (문 옆)', '거울 앞 물기는 닦고 나갑니다', '면도날은 여기에', '한 발 더 가까이']
A['views'] = [[[-.6, 1.62, 1.2], [6, .95, 3.2]], [[9.3, 1.62, 3.4], [2.5, .95, 1.4]], [[.9, 1.6, 3.2], [.7, .95, 5.7]], [[3.95, 1.62, 1.6], [3.6, 1.05, 0]], [[1.6, 1.62, 3.6], [-1.6, 1.1, 1.8]], [[4.35, 1.62, 4.2], [4.6, .45, 5.7]]]
E_ = eyes([(X0 + .5, X1 - .5, .8, CZ - .2)], n=16) + eyes([(W0 + i * P + .25, W0 + (i + 1) * P - .25, CZ + .2, CZ + .8) for i in range(NC)], (.6, 1.3, 1.9), 2) + eyes([(X0 + .3, 3.6, 3.6, 4.9)], n=6) + [(0, 1.6, -.4)]
finish(R, 'wc_men', E_)
