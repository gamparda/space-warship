"""The women's wash room of deck 4: a row of cabins, and opposite a long dressing table with bulbs round its mirror. Pale green tiles, blush paint, brass.
blender -b --factory-startup --python room_wc_women.py -- ../game/godot/models"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_fix import *
R = Room(41); A = R.A; X0, X1, Z1, H = -1.6, 10.1, 5.7, 2.7; TILE, BLUSH, PETAL, SAGE = (.70, .92, .80), (.90, .74, .66), (.62, .30, .24), (.24, .42, .33); CZ = 4.15
shell(R, X0, X1, 0, Z1, H, 'paint', BLUSH, 'stone', (2.1, 1.95, 1.8), 'panel', WHITE, leaf=(.80, .77, .68), cove=0)
# tiled to the breast, a brass rail on top
def dado(a, b, holes=()):
    a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); d = (b - a).normalized(); n = V((-d.z, 0, d.x)); a, b = a + n * .012, b + n * .012; R.wall((a.x, a.z), (b.x, b.z), .10, 1.30, 'walltile', TILE); L = (b - a).length; m = (a + b) / 2; rot = Matrix((d, V((0, 1, 0)), n)).transposed()
    R.box(m + V((0, 1.31, 0)) + n * .002, (L, .022, .030), 'steel', BRASS, .004, rot); R.box(m + V((0, .05, 0)) + n * .002, (L, .10, .026), 'stone', (.55, .75, .65), .006, rot)
dado((X0, 0), (-.56, 0)); dado((.56, 0), (X1, 0)); dado((X1, 0), (X1, Z1)); dado((X1, Z1), (X0, Z1)); dado((X0, Z1), (X0, 0))
for x in np.arange(X0 + 1.17, X1 - .3, 1.17): R.box((float(x), .0008, Z1 / 2), (.006, .003, Z1 - .02), 'steel', BRASS, 0)
for z in (1.2, 2.4, 3.6): R.box(((X0 + X1) / 2, .0008, z), (X1 - X0 - .02, .003, .006), 'steel', BRASS, 0)
for x in (.98, 4.95, 9.62): rib(R, x, 0, CZ + .1, H, (.10, .17, .14), both=False)
for a, b in ((.3, 2.3), (3.4, 5.4), (6.9, 8.9)): R.lamp((a, H - .006, 2.35), (b, H - .006, 2.35), (0, -1, 0), .22)
R.lamp((-1.25, H - .006, 4.9), (-.1, H - .006, 4.9), (0, -1, 0), .12); R.lamp((.5, H - .02, CZ - .10), (9.6, H - .02, CZ - .10), (0, -1, -.3), .02, 'red', False); R.lamp((X0 + .015, .14, .3), (X0 + .015, .14, 3.9), (1, 0, 0), .018, 'red', False)
for x, z in ((1.9, 1.35), (6.9, 3.4)): drain(R, x, z)
# ---- wash basins: a stone slab with four bowls
CX0, CX1, CH = 1.12, 4.80, .86; n = 3; W = (CX1 - CX0) / n; BX = [CX0 + W * (i + .5) for i in range(n)]
for i, x in enumerate(BX): bowl(R, x, CX0 + W * i, CX0 + W * (i + 1), .58, CH, 'stone', (2.3, 2.2, 2.1), .27, .185, .31, 'cross', BRASS)
R.box(((CX0 + CX1) / 2, CH - .042, .566), (CX1 - CX0, .08, .03), 'stone', (2.3, 2.2, 2.1), .010, seg=3); R.box(((CX0 + CX1) / 2, CH + .05, .020), (CX1 - CX0, .10, .018), 'stone', (2.3, 2.2, 2.1), .004)
for x in (CX0 + .012, CX1 - .012): R.box((x, CH - .042, .29), (.024, .08, .57), 'stone', (2.3, 2.2, 2.1), .004)
for x in (CX0 + .05, CX0 + W, CX0 + 2 * W, CX1 - .05): R.pipe([(x, 0, .50), (x, CH - .09, .50), (x, CH - .09, .03)], .016, 'steel', BRASS, n=14, bend=.05); R.lathe((x, 0, .50), (0, 1, 0), [(.034, 0), (.034, .004), (.018, .014)], 'steel', BRASS, 20)
R.pipe([(CX0 + .05, .30, .50), (CX1 - .05, .30, .50)], .012, 'steel', BRASS, n=12)
for k in range(9): x = CX0 + .35 + k * .36; hung(R, (x, .312, .505), (0, 0, 1), [(.95, .93, .88), (.70, .90, .78), (.88, .62, .54)][k % 3], .26, .24, k, .12, False) if k in (1, 4, 8) else None
for i in range(2): bottle(R, CX0 + W * (i + 1), CH, .15, .19, .034, (.88, .62, .54) if i else (.62, .82, .70), DARK, True)
R.lathe((CX0 + .14, CH, .15), (0, 1, 0), [(.045, 0), (.052, .01), (.055, .10), (.040, .16), (.034, .20), (.038, .215), (.034, .215), (.03, .20), (.03, .15), (0, .14)], 'ceramic', (.55, .75, .66), 26)
def sprig(o, h, seed, c=(.95, .60, .58)):
    q = random.Random(seed); o = V(o)
    for i in range(5):
        a = q.uniform(0, 6.28); t = o + V((math.cos(a) * .05, h * q.uniform(.75, 1.05), math.sin(a) * .05)); R.pipe([o, (o + t) / 2 + V((math.cos(a) * .012, .02, math.sin(a) * .012)), t], .0016, 'plastic', (.12, .30, .10), n=5, bend=.03, k=3)
        for k in range(6): b = a + k * pi / 3; d = V((math.cos(b), .35, math.sin(b))); s_ = V((-math.sin(b), 0, math.cos(b))); R.add([t, t + d * .014 + s_ * .009, t + d * .03 + V((0, .004, 0)), t + d * .014 - s_ * .009], [[0, 3, 2, 1], [0, 1, 2, 3]], 'cloth', c)
        R.lathe(t, (0, 1, 0), [(.006, 0), (.005, .004), (0, .006)], 'plastic', (.95, .75, .15), 10)
        for k in (.4, .65): p = o.lerp(t, k); b = q.uniform(0, 6.28); d = V((math.cos(b), .3, math.sin(b))); s_ = V((-math.sin(b), 0, math.cos(b))); R.add([p, p + d * .025 + s_ * .010, p + d * .055, p + d * .025 - s_ * .010], [[0, 3, 2, 1], [0, 1, 2, 3]], 'plastic', (.13, .36, .13))
sprig((CX0 + .14, CH + .16, .15), .26, 3)
def mirror(name, x0, x1, y0, y1):
    R.piece = name; R.quad((x0, y0, .040), (x1, y0, .040), (x1, y1, .040), (x0, y1, .040), 'mirror'); R.piece = ''; A['pieces'][name] = [0, 0, 0]; A.setdefault('mirrors', []).append([x0, x1, y0, y1, .040]); m = (x0 + x1) / 2; R.box((m, (y0 + y1) / 2, .018), (x1 - x0, y1 - y0, .035), 'plastic', DARK, 0)
    for y in (y0 - .008, y1 + .008): R.box((m, y, .026), (x1 - x0 + .034, .018, .048), 'steel', BRASS, .004)
    for x in (x0 - .008, x1 + .008): R.box((x, (y0 + y1) / 2, .026), (.018, y1 - y0 + .034, .048), 'steel', BRASS, .004)
mirror('Mirror', CX0, CX1, 1.06, 2.02); R.box(((CX0 + CX1) / 2, 2.12, .055), (CX1 - CX0, .10, .10), 'steel', BRASS, .006); R.lamp((CX0 + .05, 2.062, .068), (CX1 - .05, 2.062, .068), (0, -1, .35), .05, frame=False)
# ---- the dressing table
VX0, VX1, VH = 5.12, 9.46, .75; VC = (.88, .62, .52)
R.box(((VX0 + VX1) / 2, VH - .018, .24), (VX1 - VX0, .036, .47), 'stone', (2.3, 2.2, 2.1), .010, seg=3); R.box(((VX0 + VX1) / 2, VH - .085, .225), (VX1 - VX0 - .04, .10, .42), 'paint', SAGE, .006)
for i in range(4):
    x = VX0 + (VX1 - VX0) * (i + .5) / 4; R.box((x, VH - .085, .441), (.86, .080, .016), 'paint', tuple(q * 1.25 for q in SAGE), .005); R.lathe((x, VH - .085, .449), (0, 0, 1), [(.006, 0), (.006, .014), (.013, .018), (.013, .026), (0, .030)], 'steel', BRASS, 16)
    stool(R, x + (.10, -.12, .05, -.05)[i], .74 + (.0, .16, -.02, .05)[i], .46, .18, (.62, .28, .24) if i % 2 else (.30, .52, .42), 'steel', BRASS)
    R.pipe([(x + .30, VH - .14, .06), (x + .30, VH - .28, .10), (x + .27, VH - .12, .30)], .006, 'rubber', WHITE, n=8, bend=.06)
for x in (VX0 + .06, (VX0 + VX1) / 2, VX1 - .06):
    for z in (.05, .42): R.lathe((x, 0, z), (0, 1, 0), [(.013, 0), (.016, .03), (.024, VH - .14)], 'steel', BRASS, 16)
mirror('Mirror2', VX0 + .08, VX1 - .08, .92, 1.94)
def bulb(x, y): R.lathe((x, y, .052), (0, 0, 1), [(.020, 0), (.020, .010), (.016, .012)], 'steel', BRASS, 14); R.lathe((x, y, .062), (0, 0, 1), [(.012, 0), (.024, .010), (.029, .024), (.025, .040), (.012, .050), (0, .052)], 'lamp', n=14)
R.box(((VX0 + VX1) / 2, 2.0, .028), (VX1 - VX0, .085, .050), 'paint', SAGE, .008); [bulb(VX0 + .10 + (VX1 - VX0 - .20) * i / 16, 2.0) for i in range(17)]
for x in (VX0 + .025, VX1 - .025): R.box((x, 1.43, .028), (.075, 1.05, .050), 'paint', SAGE, .008); [bulb(x, 1.0 + i * .19) for i in range(5)]
A['lamps'].append([VX0 + .1, 2.0, .10, VX1 - .1, 2.0, .10, .03, 0, 0, 1])                       # the bulbs as one long lamp
# what is left lying there
y = VH; q = RN
def lipstick(x, z, c, yaw=0, up=True):
    if up: R.cyl((x, y, z), (x, y + .035, z), .0095, 'plastic', BLACK, n=14); R.cyl((x, y + .035, z), (x, y + .048, z), .0075, 'steel', BRASS, n=14); R.lathe((x, y + .048, z), (0, 1, 0), [(.006, 0), (.006, .012), (.004, .019), (0, .021)], 'plastic', c, 12)
    else: d = V((math.cos(yaw), 0, math.sin(yaw))); p = V((x, y + .0095, z)); R.cyl(p, p + d * .055, .0095, 'plastic', BLACK, n=14)
def compact(x, z, c, op=True):
    R.lathe((x, y, z), (0, 1, 0), [(.034, 0), (.037, .003), (.037, .010), (.033, .012), (.031, .009), (0, .009)], 'plastic', (.10, .09, .09), 26); R.lathe((x, y + .0092, z), (0, 1, 0), [(.027, 0), (.025, .0012), (0, .0008)], 'cloth', c, 22)
    if op: R.lathe((x, y + .046, z - .046), (0, .35, 1), [(.037, -.006), (.037, 0), (.034, .001), (0, .001)], 'plastic', (.10, .09, .09), 26); R.lathe((x, y + .046, z - .046), (0, .35, 1), [(.032, .0012), (0, .0014)], 'mirror', WHITE, 22, caps=(False, False))
def brushpot(x, z):
    bucket(R, x, y, z, .036, .10, 'ceramic', (.92, .86, .80), False, .004, 20)
    for i in range(6): a = i * 1.05; b = V((x + math.cos(a) * .020, y + .015, z + math.sin(a) * .020)); t = b + V((math.cos(a) * .022, .15 + .02 * (i % 3), math.sin(a) * .022)); R.cyl(b, t, .0035, 'plastic', [BLACK, (.62, .28, .24), WOOD][i % 3], n=8); d = (t - b).normalized(); R.lathe(t, d, [(.004, -.012), (.0045, 0), (.009, .018), (.007, .032), (0, .038)], 'cloth', (.45, .30, .24), 10)
def hairbrush(x, z, yaw):
    with put(R, x, y + .012, z, yaw): R.cyl((-.10, 0, 0), (0, 0, 0), .009, 'paint', WOOD, n=12, r1=.007); R.box((.055, 0, 0), (.12, .018, .06), 'paint', WOOD, .008, seg=3); R.box((.055, .011, 0), (.10, .006, .046), 'rubber', WHITE, .003); [R.cyl((.012 + i * .013, .013, -.018 + j * .012), (.012 + i * .013, .028, -.018 + j * .012), .0012, 'plastic', BLACK, n=4, e=.0003) for i in range(8) for j in range(4)]
xs = [VX0 + (VX1 - VX0) * (i + .5) / 4 for i in range(4)]
brushpot(xs[0] - .30, .14); compact(xs[0] - .06, .27, (.95, .62, .52)); [lipstick(xs[0] + .10 + k * .03, .17 + .012 * (k % 2), c) for k, c in enumerate(((.62, .05, .06), (.75, .22, .20), (.45, .08, .15)))]; lipstick(xs[0] + .18, .33, None, .6, False); crumple(R, (xs[0] + .02, y + .018, .38), .028, 4)
hairbrush(xs[1] - .1, .28, 25); bottle(R, xs[1] + .26, y, .14, .16, .03, (.80, .88, .95), BLACK); bottle(R, xs[1] + .34, y, .13, .12, .026, (.95, .80, .30), WHITE); mug(R, xs[1] - .33, y, .16, (.62, .28, .24), 40)
bucket(R, xs[2] - .3, y, .16, .055, .07, 'ceramic', (.70, .92, .80), False, .005, 26); [crumple(R, (xs[2] - .3 + RN.uniform(-.02, .02), y + .055 + k * .01, .16 + RN.uniform(-.02, .02)), .022, 30 + k, (1.2, 1.2, 1.2)) for k in range(6)]; compact(xs[2] + .05, .24, (.80, .45, .40), False)
bottle(R, xs[3] + .33, y, .15, .2, .035, (.55, .75, .66), BRASS, True); folded(R, (xs[3] - .25, y, .22), 9, (.95, .93, .88), .26, .18, 3); folded(R, (xs[3] - .25, y + .036, .22), 14, (.88, .62, .54), .24, .16, 2)
# a hair dryer in its holster on the wall between the mirrors and one lying about
def hairdryer(x, yy, z, yaw=0., pitch=0.):
    with put(R, x, yy, z, yaw): R.lathe((0, 0, -.09), (0, 0, 1), [(.028, 0), (.036, .006), (.040, .05), (.036, .10), (.024, .13), (.022, .19), (.019, .19), (.019, .15), (0, .14)], 'plastic', (.82, .50, .42), 24); R.pipe([(0, -.02, -.03), (0, -.15, -.055)], .014, 'plastic', (.82, .50, .42), n=14); R.pipe([(0, -.148, -.055), (0, -.22, -.06), (.05, -.30, -.09), (.10, -.18, -.11)], .0035, 'rubber', WHITE, n=8, bend=.05); [R.box((0, k * .012 - .012, -.0905), (.05 - abs(k - 1) * .012, .004, .002), 'plastic', BLACK, 0) for k in range(3)]
hairdryer(9.80, 1.30, .14); R.lathe((9.80, 1.30, .11), (0, 0, 1), [(.044, 0), (.046, .004), (.046, .03), (.043, .03)], 'steel', BRASS, 22, caps=(False, False)); R.box((9.80, 1.30, .05), (.03, .05, .10), 'steel', BRASS, .004); socket(R, (9.80, .98, 0.013), (0, 0, 1)); socket(R, (6.75, .84, .002), (0, 0, 1), 2)
# ---- cabins: panels on feet, open above and below
LAM, DOOR, P = (.92, .86, .78), (.36, .56, .46), 1.18; W0 = .62; NC = 8; TOP, BOT = 2.05, .13
for i in range(NC + 1):
    x = W0 + i * P; x = min(x, X1 - .012); R.box((x, (TOP + BOT) / 2, (CZ + Z1) / 2), (.026, TOP - BOT, Z1 - CZ - .03), 'paint', LAM, .004)
    for z in (CZ + .10, Z1 - .15): R.lathe((x, 0, z), (0, 1, 0), [(.032, 0), (.032, .006), (.014, .012), (.014, BOT - .01), (.020, BOT)], 'steel', BRASS, 18)
    R.block(x - .013, x + .013, CZ, Z1, -.0)
R.cyl((W0 - .02, TOP + .022, CZ), (X1, TOP + .022, CZ), .019, 'steel', BRASS, n=16)
bags = {1: 'coat', 4: 'bag', 6: 'towel'}
for i in range(NC):
    x0, x1 = W0 + i * P, min(W0 + (i + 1) * P, X1 - .012); a, b = x0 + .22, x1 - .30; xc = (x0 + x1) / 2
    for u, v in ((x0, a), (b, x1)): R.box(((u + v) / 2, (TOP + BOT) / 2, CZ), (v - u, TOP - BOT, .026), 'paint', LAM, .004); R.lathe((v - .05 if u == x0 else u + .05, 0, CZ), (0, 1, 0), [(.026, 0), (.026, .006), (.012, .012), (.012, BOT)], 'steel', BRASS, 16)
    cabin_leaf(R, 'Stall%d' % i, a, b, CZ, BOT + .02, TOP - .02, DOOR, 'n%d' % (i + 1) if i < 6 else None, 'busy' if i == 5 else 'free', BRASS); R.block(x0, a, CZ - .013, CZ + .013, .05); R.block(b, x1, CZ - .013, CZ + .013, .05); R.block(xc - .20, xc + .20, Z1 - .62, Z1, .08)
    toilet(R, xc, Z1 - .012, 180, i in (2, 6), (.80, .88, .82), 'stone', True, (.93, .90, .86), BRASS); roll(R, (x1 - .014, .74, Z1 - .62), (-1, 0, 0)); R.lamp((xc - .22, H - .006, 4.95), (xc + .22, H - .006, 4.95), (0, -1, 0), .12, on=i % 2 == 0)
    R.box((x0 + .125, .17, Z1 - .32), (.17, .33, .24), 'plastic', (.88, .84, .80), .018, seg=3); R.box((x0 + .125, .345, Z1 - .32), (.172, .03, .242), 'plastic', (.62, .30, .24), .010, seg=3)     # the small bin
    R.box((x1 - .04, 1.08, Z1 - .55), (.055, .20, .16), 'steel', BRASS, .006); R.box((x1 - .0685, 1.02, Z1 - .55), (.003, .02, .10), 'rubber', BLACK, 0)          # paper bags
    R.box((x0 + .07, 1.18, Z1 - .40), (.115, .014, .30), 'stone', (2.3, 2.2, 2.1), .004); R.pipe([(b + .15, 1.70, CZ + .014), (b + .15, 1.70, CZ + .05), (b + .15, 1.73, CZ + .06)], .006, 'steel', BRASS, n=8, bend=.012)
    if bags.get(i) == 'coat': hung(R, (x0 + .014, 1.72, 4.70), (1, 0, 0), (.36, .40, .46), .42, .85, 5)
    if bags.get(i) == 'towel': hung(R, (x0 + .014, 1.65, 4.70), (1, 0, 0), (.88, .62, .54), .34, .6, 6)
    if i % 3 == 0: bottle(R, x0 + .07, 1.187, Z1 - .33, .12, .025, (.62, .82, .70), WHITE); 
R.A['moves'].append('Stall0-7: doors turn about their hinge (y), outwards')
# ---- the corner by the door: tall mirror, folding baby table, pouf, plant
zc = 1.35; R.piece = 'Mirror3'; A['pieces']['Mirror3'] = [0, 0, 0]; R.quad((X0 + .042, .25, zc + .35), (X0 + .042, .25, zc - .35), (X0 + .042, 2.05, zc - .35), (X0 + .042, 2.05, zc + .35), 'mirror'); R.piece = ''; R.box((X0 + .02, 1.15, zc), (.04, 1.86, .76), 'steel', BRASS, .006)
with put(R, X0 + .012, 1.0, 2.75, 90): R.box((0, 0, .055), (.86, .52, .085), 'plastic', (.92, .90, .86), .02, seg=3); R.box((0, .02, .102), (.70, .36, .012), 'plastic', (.80, .82, .80), .006); R.box((0, -.20, .108), (.30, .035, .02), 'plastic', SAGE, .006); [R.cyl((q * .38, .245, .055), (q * .42, .245, .055), .022, 'steel', n=16) for q in (-1, 1)]; R.lathe((0, .06, .109), (0, 0, 1), [(.045, 0), (.045, .002), (0, .003)], 'plastic', SAGE, 22); R.box((0, -.04, .1095), (.075, .11, .003), 'plastic', SAGE, .001)
R.lathe((-.92, 0, 4.88), (0, 1, 0), [(.40, 0), (.42, .02), (.43, .10), (.44, .30), (.42, .38), (.34, .425), (.10, .43), (0, .42)], 'cloth', (.62, .28, .24), 40); R.lathe((-.92, .34, 4.88), (0, 1, 0), [(.440, -.006), (.446, 0), (.440, .006)], 'cloth', (.42, .18, .15), 40, caps=(False, False)); A['posts'].append([-.92, 4.88, .44]); hung(R, (-1.32, .445, 5.02), (-.7, 0, .7), (.95, .93, .88), .30, .32, 9, .1, False) if False else folded(R, (-.86, .428, 4.86), 24, (.95, .93, .88), .30, .22, 4)
R.box((-.62, .52, 4.72), (.24, .19, .10), 'cloth', (.30, .34, .30), .03, rot=Matrix.Rotation(.5, 3, 'Y'), seg=3); R.pipe([(-.70, .60, 4.76), (-.69, .74, 4.75), (-.56, .74, 4.68), (-.55, .60, 4.67)], .006, 'rubber', (2, 1.2, .7), n=8, bend=.05)
px, pz = -1.28, 4.05; bucket(R, px, 0, pz, .16, .34, 'ceramic', (.62, .80, .70), False, .014, 34); R.lathe((px, .30, pz), (0, 1, 0), [(.15, -.01), (.145, 0), (.08, .008), (0, .010)], 'rubber', (2.4, 1.6, 1.0), 26); A['posts'].append([px, pz, .17])
q = random.Random(8)
for i in range(22):                                        # sword leaves
    a = i * 2.39996; r = .02 + .075 * math.sqrt(i / 22); h = q.uniform(.45, .85); b = V((px + math.cos(a) * r, .30, pz + math.sin(a) * r)); o = V((math.cos(a), 0, math.sin(a))); s_ = V((-math.sin(a), 0, math.cos(a))); G = []
    for k in range(8): t = k / 7; w = .028 * (math.sin(pi * min(1, .25 + t * .75)) if t < 1 else 0) + .0004; c = b + V((0, h * t, 0)) + o * (.10 * t * t + .01 * math.sin(t * 9 + i)); G.append([c - s_ * w, c + o * -.006, c + s_ * w])
    vs = [p for r_ in G for p in r_]; fs = [[k * 3 + j, k * 3 + j + 1, k * 3 + j + 4, k * 3 + j + 3] for k in range(7) for j in range(2)]; R.add(vs, fs, 'plastic', (.10, .28, .13)); R.add([p - o * .002 for p in vs], [f[::-1] for f in fs], 'plastic', (.22, .40, .16))
# ---- east wall: dryers, paper, bin, clock-like alarm; signs
dryer(R, X1 - .012, 1.20, 1.75, -90, BRASS); dryer(R, X1 - .012, 1.20, 2.30, -90, BRASS); towels_box(R, X1 - .012, 1.32, 2.90, -90, BRASS); bin_(R, X1 - .22, 2.95, tint=BRASS); beacon(R, X1, 2.40, 1.2, (-1, 0, 0)); R.box((X1 - .03, 2.18, 2.3), (.06, .12, .40), 'paint', DARK, .006); R.sign('alarm', (X1 - .06, 2.18, 2.3), (-1, 0, 0), w=.36); R.sign('wash', (5.0 - .05, 1.55, .101), (0, 0, 1), w=.17); R.sign('note2', (1.6, 1.80, .041), (0, 0, 1), turn=-4); R.sign('note1', (W0 + 2 * P + .52, 1.55, CZ - .0135), (0, 0, -1), turn=3)
screen(R, (X1 - .055, 1.72, .75), (-1, 0, 0), .60, .36, 'log')
grille(R, (3.2, H - .002, 3.35), (0, -1, 0), .5, .5, up=(0, 0, 1)); grille(R, (8.1, H - .002, 3.35), (0, -1, 0), .5, .5, up=(0, 0, 1))
pipe_run(R, (X0, 2.55, .13), (X1, 2.55, .13), .032, tint=(.10, .30, .17), flanges=(.13, .47, .86), clamps=(.07, .2, .36, .52, .68, .92)); pipe_run(R, (X0, 2.57, .22), (X1, 2.57, .22), .020, 'steel', BRASS, (.3, .7), (.07, .2, .36, .52, .68, .92)); wheel(R, (2.0, 2.48, .26), (0, -.6, 1), .05); extinguisher(R, -1.15, .55, .012); socket(R, (-.95, 1.42, .012), (0, 0, 1), 1)
for n_, x, z, w, t in (('spot1', 1.8, 1.2, .8, 20), ('spot2', 4.2, 3.5, .8, 70), ('spot2', 8.2, 3.0, .9, 120)): R.sign(n_, (x, .0022, z), (0, 1, 0), (0, 0, -1), w, .0012, t)
R.block(CX0, CX1, 0, .58); R.block(VX0, VX1, 0, .47)
A['wish'] = ['여자 화장실 (문 옆)', '7', '8', '위생용품은 아래 서랍에 있습니다', '화장대 자리는 10분만']
A['views'] = [[[-1.1, 1.62, 2.6], [6, 1.0, 2.0]], [[9.3, 1.62, 3.3], [3, 1.0, 1.2]], [[7.3, 1.45, 2.3], [7.2, 1.05, 0]], [[3.0, 1.6, 1.9], [2.9, .95, 0]], [[3.35, 1.62, 4.22], [3.65, .5, 5.7]], [[1.5, 1.6, 2.2], [-1.6, .75, 4.2]]]
E_ = eyes([(X0 + .3, X1 - .3, .85, CZ - .2)], n=16) + eyes([(W0 + i * P + .25, W0 + (i + 1) * P - .25, CZ + .2, CZ + .8) for i in range(NC)], (.6, 1.3, 1.9), 2) + eyes([(X0 + .3, .4, 3.6, 5.3)], n=5) + [(0, 1.6, -.4)]
finish(R, 'wc_women', E_)
