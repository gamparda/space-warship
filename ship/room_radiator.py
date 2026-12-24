"""Radiator drive of deck 3 (18 x 18 m): the great wheel that runs the radiators out through the hull.   bash room_run.sh radiator DIR"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_pumps import *
R = Mach(21); A = R.A; X0, X1, D_, H = -8.7, 8.7, 17.4, 4.6; OX, IRN, GRN, GREASE = (.33, .075, .035), (.10, .105, .11), (.13, .20, .15), (.30, .20, .06)
PX0, PX1, PZ0, PZ1, PD = -3.8, 3.8, 3.9, 13.3, 2.6
dh = [(-X0 - .7, -X0 + .7, 0, 2.2)]; T = [(.12, 1.0, OX, 'paint'), (1.10, 2.35, (.50, .47, .40), 'paint'), (2.36, 3.5, (.50, .47, .40), 'paint'), (3.51, H, (.36, .35, .32), 'paint')]
for a, b, h in (((X0, 0), (X1, 0), dh), ((X1, 0), (X1, D_), ()), ((X1, D_), (X0, D_), ()), ((X0, D_), (X0, 0), ())): R.lining(a, b, H, T, h, w=1.75, skirt=YEL, rib=4.35, rt=IRN)
R.door(tint=YEL); ck = (1.5, 1.5, 1.5)
for a in ((X0, X1, 0, PZ0), (X0, X1, PZ1, D_), (X0, PX0, PZ0, PZ1), (PX1, X1, PZ0, PZ1)): R.deck(*a, 0, 'rubber', tint=ck); R.floor(*a)
R.deck(PX0, PX1, PZ0, PZ1, -PD, 'steel', tint=(.35, .33, .30))
for a, b in (((PX0, PZ0), (PX1, PZ0)), ((PX1, PZ0), (PX1, PZ1)), ((PX1, PZ1), (PX0, PZ1)), ((PX0, PZ1), (PX0, PZ0))): R.wall(a, b, -PD, 0, 'paint', (.22, .22, .21))
for x in (PX0, PX1): R.box((x, -.06, (PZ0 + PZ1) / 2), (.16, .13, PZ1 - PZ0 + .16), 'steel', r=.008); [R.box((x - math.copysign(.05, x), -PD / 2, z), (.10, PD, .16), 'paint', IRN, .008) for z in (5., 7., 9., 11., 12.6)]
for z in (PZ0, PZ1): R.box((0, -.06, z), (PX1 - PX0, .13, .16), 'steel', r=.008)
g = .11; R.rail([(PX0 - g, 0, PZ0 - g), (PX1 + g, 0, PZ0 - g), (PX1 + g, 0, PZ1 + g), (PX0 - g, 0, PZ1 + g), (PX0 - g, 0, PZ0 - g)])
for a in ((PX0, PX1, PZ0, PZ0), (PX0, PX1, PZ1, PZ1), (PX0, PX0, PZ0, PZ1), (PX1, PX1, PZ0, PZ1)): R.block(a[0] - .1, a[1] + .1, a[2] - .1, a[3] + .1)
for (a, b) in (((X0 + .3, 3.45), (X1 - .3, 3.45)), ((PX0 - .6, 4.3), (PX0 - .6, 13)), ((PX1 + .6, 4.3), (PX1 + .6, 13))): R.hazard(a, b)
R.ceiling(X0, X1, 0, D_, H, 2.9, IRN)
# ---- the great wheel, its pinion, and the rack that lifts the panel
def phase(d, teeth, half=0.): u = X.orthogonal().normalized(); v = X.cross(u); return math.atan2(V(d).dot(v), V(d).dot(u)) / (2 * pi / teeth) + half
C = V((0, 1.05, 8.6)); T1, R1 = 48, 3.2; m = 2 * R1 / (T1 + 2); p1 = m * T1 / 2; T2 = 14; R2 = m * (T2 + 2) / 2; p2 = m * T2 / 2; C2 = C - Z * (p1 + p2) * .94 + Y * (p1 + p2) * .341
d12 = (C2 - C).normalized(); R.piece = 'Wheel'; A['pieces']['Wheel'] = list(C); R.gear(C, X, R1, T1, .46, IRN, .16, 6, turn=phase(d12, T1)); [R.box(C + V((s_ * .231, math.sin(t) * R1 * .885, math.cos(t) * R1 * .885)), (.004, .10, .34), 'paint', YEL, 0, Matrix.Rotation(-t + pi / 2 + pi / 2, 3, 'X')) for s_ in (-1, 1) for t in (i * pi / 6 for i in range(12))]
pin = C + (Y * math.sin(.75) + Z * math.cos(.75)) * 1.75; R.cyl(pin - X * .62, pin + X * .62, .13, 'steel', n=26); R.lathe(pin - X * .30, X, [(.13, 0), (.24, .02), (.24, .58), (.13, .60)], 'paint', IRN, 28)
R.piece = 'Pinion'; A['pieces']['Pinion'] = [round(q, 3) for q in C2]; R.gear(C2, X, R2, T2, .56, (.20, .20, .205), .42, 4, 'steel', .30, phase(-d12, T2, .5)); R.piece = ''
# shafts on their bearings
def block_(c, r, foot, tint=GRN):
    c = V(c); R.lathe(c - X * .20, X, [(r * 1.02, 0), (r * 1.7, .01), (r * 1.9, .05), (r * 1.9, .35), (r * 1.7, .39), (r * 1.02, .40)], 'paint', tint, 32); h = c.y - foot; R.box((c.x, foot + h / 2 - r * .2, c.z), (.36, h - r * .5, r * 3.0), 'paint', tint, .02); R.box((c.x, foot + .05, c.z), (.60, .10, r * 4.6), 'paint', tint, .012); [R.hexb((c.x + a, foot + .10, c.z + b * r * 2.), Y, .028, .035) for a in (-.22, .22) for b in (-1, 1)]; [R.hexb(c + V((a, r * 1.86, b * r * .8)), Y, .024, .05) for a in (-.1, .1) for b in (-1, 1)]; R.cyl(c + Y * r * 1.85, c + Y * (r * 1.85 + .10), .016, 'steel', tint=BRASS, n=10)
R.cyl(C - X * 2.3, C + X * 6.6, .25, 'steel', n=34); block_(C - X * 1.45, .25, -PD); block_(C + X * 1.45, .25, -PD); block_(C + X * 4.65, .25, 0); block_(C + X * 6.75, .25, 0); R.lathe(C - X * 2.3, -X, [(.25, 0), (.25, .02), (.10, .03)], 'steel', n=30)
R.lathe(C + X * 3.0, X, [(.25, 0), (.46, .01), (.46, .11), (.30, .12), (.30, .16), (.46, .17), (.46, .27), (.25, .28)], 'paint', RED, 36); R.bolts(C + X * 3.28, X, .38, 12, .022, .03)
R.cyl(C2 - X * .3, C2 - X * 5.1, .13, 'steel', n=26); bx = C2 - X * 1.2; block_((bx.x, C2.y, C2.z), .13, C2.y - .62); R.box((bx.x, (C2.y - .62 - PD) / 2, C2.z), (.44, C2.y - .62 + PD, .34), 'paint', GRN, .02)
# gearbox and motor on the left deck, as heavy as a car
gx = -5.35; R.box((gx, .12, C2.z), (1.5, .24, 1.7), 'stone', (1.1, 1.1, 1.1), .015); gy = C2.y; R.box((gx, .24 + (gy + .45 - .24) / 2, C2.z), (1.0, gy + .21, 1.25), 'paint', GRN, .06, seg=3); [R.box((gx, .3 + i * .28, C2.z + s_ * .635), (.90, .05, .05), 'paint', GRN, .012) for i in range(int((gy) / .28)) for s_ in (-1, 1)]
R.box((gx, gy, C2.z), (1.10, .05, 1.36), 'paint', GRN, .010); [R.hexb((gx + s_ * .52, gy + .025, C2.z + b), Y, .018, .025) for s_ in (-1, 1) for b in (-.55, -.3, 0, .3, .55)]; R.lathe((gx + .5, gy, C2.z), X, [(.13, .10), (.26, .09), (.30, .0)][::-1], 'paint', GRN, 30, caps=(False, False)); R.gauge((gx + .2, .9, C2.z + .625), Z, .07, .7, False); R.cyl((gx - .2, .55, C2.z + .62), (gx - .2, .55, C2.z + .66), .05, 'steel', n=6)
R.M = at(gx - .5, 0, C2.z); R.motor((0, .95, 0), -X, .46, 1.35, OX); [R.box((-.75 + a, .29, b), (.22, .58, .10), 'paint', IRN, .01) for a in (-.4, .4) for b in (-.34, .34)]; R.M = Matrix.Identity(4); R.box((gx - 1.25, .06, C2.z), (1.4, .12, 1.0), 'stone', (1.1, 1.1, 1.1), .012); R.block(gx - 2.1, gx + .75, C2.z - .85, C2.z + .85)
R.run([(gx + .1, gy + .45, C2.z - .3), (gx + .1, 3.85, C2.z - .3), (X0 + .3, 3.85, C2.z - .3)], .05, (.45, .28, .06), fl=((0, .5),))
# rack and radiator panel: up through a slot in the ceiling, down into the pit
rz = C.z + p1; pit = pi * m; R.piece = 'Panel'; A['pieces']['Panel'] = [0, 0, round(rz + .5, 3)]; n = int((H + PD) / pit)
R.box((0, (H - PD) / 2, rz + m * 1.2 + .10), (.50, H + PD, .20), 'paint', IRN, .006)
k0 = int((C.y + PD) / pit)
for i in range(-k0, n - k0):
    y = C.y + (i + .5) * pit
    if y > H - .12: continue
    w = [(-m * 1.0, .115), (m * .2, .27), (m * 1.25, .42)]; f = lambda x: [(x, y - w[2][1] * pit * .85, rz + w[2][0]), (x, y - w[1][1] * pit * .9, rz + w[1][0]), (x, y - w[0][1] * pit, rz + w[0][0]), (x, y + w[0][1] * pit, rz + w[0][0]), (x, y + w[1][1] * pit * .9, rz + w[1][0]), (x, y + w[2][1] * pit * .85, rz + w[2][0])]; R.loft([f(-.23), f(.23)], 'steel', (.8, .8, .8))
pz = rz + .62; [R.box((x, (H - PD) / 2, pz), (.10, H + PD, .26), 'paint', IRN, .01) for x in (-3.2, 3.2)]; R.box((0, (H - PD) / 2, pz + .02), (6.3, H + PD, .05), 'paint', (.06, .06, .065), .002)
for i in range(45): R.box((-3.08 + i * .14, (H - PD) / 2, pz - .06), (.012, H + PD, .13), 'steel', (.45, .42, .40), 0)
for i in range(6): y = -2. + i * 1.15; R.cyl((-3.15, y, pz - .13), (3.15, y, pz - .13), .035, 'steel', (.7, .45, .3), 14); R.box((0, y + .5, pz - .02), (6.2, .10, .16), 'paint', IRN, .006)
R.piece = ''; [R.box((x, H - .16, pz - .02), (.6, .30, .7), 'paint', YEL, .012) for x in (-3.45, 3.45)]; R.box((0, H - .10, pz - .36), (6.4, .20, .06), 'paint', IRN, .006); R.sign('stripes', (0, H - .10, pz - .392), -Z, w=2.6); [(R.box((x, (H - PD) / 2, pz), (.22, H + PD, .42), 'paint', GRN, .012), [R.cyl((x - math.copysign(.02, x), y, pz - .30), (x - math.copysign(.02, x) + .001, y, pz - .22), .10, 'steel', n=20) for y in (.6, 2.0, 3.4)]) for x in (-3.45, 3.45)]
# rams: four, from the pit floor to a crosshead on the wheel's pin
for s_ in (-1, 1): a = V((s_ * .48, -PD + .35, 11.0)); R.piston(a, pin + X * s_ * .48, .19, .56, OX if s_ < 0 else OX); R.box((s_ * .48, -PD + .12, 11.0), (.42, .24, .7), 'paint', IRN, .02); [R.hexb((s_ * .48 + q, -PD + .24, 11.0 + k), Y, .022, .03) for q in (-.15, .15) for k in (-.28, .28)]; R.run([a + V((s_ * .18, .7, .15)), (s_ * 1.0, -1.7, 11.5), (s_ * 2.2, -1.75, 12.2), (s_ * 3.6, -1.75, 12.2), (s_ * 3.6, .05, 12.2)], .028, WHITE, 'rubber', n=12)
# second wheel on the same shaft, over on the right, locks the panel: smaller, open and close to the hand
C3 = C + X * 5.7; R.piece = 'Lock'; A['pieces']['Lock'] = [round(q, 3) for q in C3]; R.gear(C3, X, 1.0, 26, .22, (.42, .30, .12), .34, 5, 'steel', .16); R.piece = ''; m3 = 2. / 28; C4 = C3 + (Y * .58 + Z * .8146) * (m3 * 13 + m3 * 6.5); R.piece = 'LockPinion'; A['pieces']['LockPinion'] = [round(q, 3) for q in C4]; R.gear(C4, X, m3 * 7.5, 13, .26, (.42, .30, .12), .5, 4, 'steel', .3, phase(C3 - C4, 13, .5)); R.piece = ''
R.cyl(C4 - X * .5, C4 + X * .9, .06, 'steel', n=18); R.box((C4.x - .42, C4.y / 2 + .04, C4.z), (.14, C4.y + .2, .24), 'paint', GRN, .012); R.box((C4.x + .5, C4.y / 2 + .04, C4.z), (.14, C4.y + .2, .24), 'paint', GRN, .012); R.wheel(C4 + X * .95, X, .30, RED, 5); R.block(C3.x - 1.2, C3.x + 1.25, 7.5, 10.1)
R.rail([(4.95, 0, 7.3), (6.9, 0, 7.3)]); R.rail([(4.95, 0, 10.45), (6.6, 0, 10.45)])
R.sign('closed', (5.9, .82, 7.27), -Z, w=.46)
# the jam: a bar somebody drove between the teeth, a chain hoist holding the wheel
q = C + d12 * (p1 + .05); R.wrench(V((0, q.y + .30, q.z - .08)), 90, .85, 28); R.box(q + V((.18, .16, .06)), (.12, .07, .5), 'stone', (1.7, 1., .5), .01, Matrix.Rotation(.6, 3, 'X')); p = hoist(R, 0, .4, 11.6, 4.27, 6.5, .05)
# hydraulic power pack on the right near the door
R.M = at(6.4, 0, 1.5); R.box((0, .42, 0), (2.4, .66, 1.0), 'paint', GRN, .02); [R.box((q, .05, 0), (.14, .10, 1.0), 'paint', IRN, .004) for q in (-1, 0, 1)]; R.box((0, .76, 0), (2.5, .03, 1.1), 'steel', r=.005)
for i in range(4): R.lathe((-.95 + i * .32, .78, -.22), Y, [(.06, 0), (.12, .03), (.125, .06), (.125, .95), (.10, 1.06), (.04, 1.11), (.04, 1.18), (.055, 1.19), (.055, 1.24), (.02, 1.25)], 'paint', (.50, .08, .04), 28); R.gauge((-.95 + i * .32, 1.62 + .28, -.13), Z, .045, .3 + .15 * i, False); R.pipe([(-.95 + i * .32, .80, -.08), (-.95 + i * .32, .80, .12), (-.95 + i * .32, .77, .12)], .018, 'steel', n=10, bend=.03)
R.motor((.35, 1.02, .1), X, .20, .5, OX); R.box((.6, .84, .1), (.5, .10, .3), 'paint', IRN, .006); R.box((.12, 1.02, .1), (.26, .24, .24), 'steel', r=.02); R.run([(.12, .9, .22), (.12, .80, .36), (-1.1, .80, .36)], .022, WHITE, 'steel', n=12); R.box((.75, .92, -.32), (.7, .26, .24), 'paint', IRN, .010)
for i in range(5): x = .47 + i * .14; R.box((x, 1.06, -.32), (.07, .06, .12), 'steel', r=.006); R.pipe([(x, 1.08, -.32), (x, 1.20, -.28), (x, 1.32, -.20)], .010, 'steel', n=8); R.cyl((x, 1.31, -.205), (x, 1.36, -.17), .020, 'plastic', RED if i == 2 else BLACK, 14, .008); R.cable((x, .84, -.19), (1.24, .55, .55 - i * .05), .013, .10)
R.gauge((-.2, .50, .505), Z, .07, .55, False); R.box((.6, .45, .51), (.10, .34, .02), 'steel', r=.004); R.box((.6, .45, .523), (.04, .27, .004), 'glow', r=0); R.M = Matrix.Identity(4); R.block(5.1, 7.65, .9, 2.1)
R.run([(7.6, .6, 1.5), (8.35, .6, 1.5), (8.35, .6, 4.0), (8.35, 3.3, 4.0), (8.35, 3.3, 16.8)], .045, OX, every=3.); R.run([(7.6, .4, 1.3), (8.5, .4, 1.3), (8.5, .4, 4.3), (8.5, 3.45, 4.3), (8.5, 3.45, 16.8)], .03, WHITE, 'steel', n=14)
# left near the door: control stand with one honest lever, cabinets, a bench
R.cabinet(-7.9, .03, 0, .9, 2.1, .5, (.34, .32, .27), 1); R.cabinet(-6.95, .03, 0, .9, 2.1, .5, (.34, .32, .27), 1); R.cabinet(-6.0, .03, 0, .9, 2.1, .5, (.34, .32, .27), 2)
R.M = at(-1.9, 0, 3.2, 180); R.box((0, .50, 0), (1.25, 1.0, .46), 'paint', GRN, .02); R.box((0, 1.03, .04), (1.3, .04, .56), 'steel', r=.008, rot=Matrix.Rotation(.18, 3, 'X')); R.screen((-.32, 1.30, -.10), (0, .25, 1), .50, .32, 'sys')
for i in range(8): R.cyl((-.52 + i * .075, 1.035 - .015, .20), (-.52 + i * .075, 1.05 - .012, .204), .020, 'plastic', (RED, YEL, (.05, .45, .1), DARK)[i % 4], 14)
R.box((.38, 1.06, .06), (.24, .05, .34), 'paint', YEL, .008); R.box((.38, 1.087, .06), (.03, .004, .28), 'rubber', BLACK, 0); R.M = R.M; R.piece = 'Lever'; A['pieces']['Lever'] = [round(q, 3) for q in R.M @ V((.38, 1.03, .06))]; R.cyl((.38, 1.03, .06), (.38, 1.44, -.06), .016, 'steel', n=14); R.lathe((.38, 1.42, -.055), (0, .96, -.28), [(.018, 0), (.032, .02), (.036, .06), (.026, .095), (.0, .105)], 'plastic', RED, 22); R.piece = ''; R.clip((-.5, 1.058, .15), 10); R.gauge((.10, 1.16, -.06), (0, .3, 1), .075, .82, False); R.gauge((.10, 1.33, -.09), (0, .3, 1), .06, .2, False); R.M = Matrix.Identity(4); R.block(-2.55, -1.25, 2.95, 3.45)
# spare pinion, drums of grease, bench with its vice
sx, sz = 5.6, 15.4; R.gear((sx, .86, sz), (0, .25, 1), .78, 20, .30, (.22, .21, .2), .36, 5, 'steel', .2, .3); [R.box((sx + q * .5, .10, sz + .1), (.16, .20, 1.1), 'stone', (1.7, 1.05, .5), .01) for q in (-1, 1)]; R.box((sx, .25, sz + .42), (1.4, .10, .14), 'stone', (1.7, 1.05, .5), .008); R.block(sx - .8, sx + .8, sz - .3, sz + .7)
for i, (x, z, t) in enumerate(((7.9, 16.6, GREASE), (7.25, 16.75, GREASE), (7.9, 15.95, (.12, .12, .13)))): R.drum(x, z, tint=t)
R.lathe((6.75, 0, 16.7), Y, [(.13, 0), (.15, .005), (.165, .34), (.17, .35), (.155, .35), (.14, .30)], 'steel', n=28); R.lathe((6.75, .26, 16.7), Y, [(.152, 0), (.08, .035), (.02, .06), (0, .06)], 'plastic', (.50, .28, .03), 20, caps=(False, True)); R.pipe([(6.75, .28, 16.7), (6.84, .52, 16.62)], .014, 'stone', (1.7, 1, .5), 8)
R.M = at(-8.6, 0, 9.0, 90); R.box((0, .88, .38), (3.2, .07, .72), 'stone', (1.5, .95, .5), .008); [R.box((q, .42, z), (.08, .84, .08), 'paint', GRN, .006) for q in (-1.5, 0, 1.5) for z in (.1, .66)]; R.box((0, .22, .38), (3.1, .03, .62), 'steel', r=.004); R.box((-1.15, .98, .60), (.22, .14, .18), 'paint', (.10, .22, .35), .02); [R.box((-1.15, 1.09, .60 + q), (.20, .10, .035), 'steel', r=.006) for q in (.0, .13)]; R.cyl((-1.15, 1.02, .60), (-1.15, 1.02, .98), .018, 'steel', n=12); R.cyl((-1.29, 1.02, .95), (-1.01, 1.02, .95), .009, 'steel', n=8)
R.toolbox((.95, .916, .36), 6); R.gear((-.2, .955, .34), Y, .20, 18, .07, WHITE, .4, 4, 'steel', .25); R.wrench((.35, .918, .55), 15, .40); R.wrench((.2, .918, .22), -8, .30); R.mug((1.35, .916, .6), (.55, .10, .05)); R.box((-.65, .93, .45), (.34, .03, .26), 'cloth', (.42, .22, .14), .014, Matrix.Rotation(.3, 3, 'Y')); R.toolbox((-.8, .235, .38), 0, YEL, False); R.box((.6, .37, .38), (.6, .26, .4), 'stone', (1.6, 1.1, .6), .006); R.box((0, 1.85, .05), (3.1, 1.0, .02), 'steel', (.55, .55, .52), .004)
for i in range(11): R.wrench((-1.35 + i * .165, 1.92, .068), 0, .20 + i * .028, 90) if False else R.box((-1.35 + i * .165, 1.95 - i * .008, .070), (.022, .20 + i * .028, .010), 'steel', r=.004); R.lathe((-1.35 + i * .165, 2.05 + i * .007, .064), Z, [(.012, 0), (.03 + i * .001, .0), (.03 + i * .001, .012), (.012, .012), (.012, 0)], 'steel', n=14, caps=(False, False)); R.cyl((-1.35 + i * .165, 2.05 + i * .007, .05), (-1.35 + i * .165, 2.05 + i * .007, .09), .005, 'steel', n=6)
for i in range(4): x = .62 + i * .22; R.cyl((x, 1.62, .08), (x, 1.98, .08), .014, 'stone', (1.6, 1., .5), 10); R.box((x, 2.0, .09), (.13, .055, .055), 'steel', r=.008)
R.lamp((-1.4, 2.42, .30), (1.4, 2.42, .30), (0, -1, 0), .06); R.box((0, 2.46, .28), (3.1, .05, .16), 'paint', GRN, .008); [R.box((q, 2.44, .15), (.03, .03, .3), 'steel', r=.004) for q in (-1.3, 1.3)]; R.M = Matrix.Identity(4); R.block(-8.7, -7.9, 7.3, 10.7); R.stool(-7.45, 8.5); A['posts'].append([-7.45, 8.5, .18])
# back wall: a row of short rams that work the fin locks
for i in range(5):
    x = -6.9 + i * 1.15 if i < 3 else 1.6 + (i - 3) * 1.5; R.piston((x, .35, 17.0), (x, 3.1, 17.0), .13, .52, OX); R.box((x, .17, 17.02), (.46, .34, .56), 'paint', IRN, .015); R.box((x, 3.28, 17.05), (.40, .30, .5), 'paint', GRN, .02); R.gauge((x + .30, 1.6, 17.35), -Z, .06, R.q.uniform(.3, .8), False); R.sign('n%d' % (i + 1), (x, .17, 16.735), -Z, w=.15); R.cable((x + .13, .6, 17.0), (x + .55, 1.2, 17.3), .016, .06)
R.block(-7.2, -4.3, 16.7, 17.4); R.block(1.3, 3.5, 16.7, 17.4)
R.tray((-4.6, 3.95, .5), (-4.6, 3.95, 16.9), .34, 9); R.tray((4.45, 3.95, .5), (4.45, 3.95, 16.9), .34, 8); R.extinguisher((-8.66, 1.0, 12.4), X); R.extinguisher((2.4, 1.0, .05), Z); R.coil((-8.62, 1.7, 13.9), X, .30, .022, 7, (9, 3, .4)); R.cyl((-8.66, 1.7, 13.9), (-8.5, 1.7, 13.9), .12, 'paint', RED, 22)
for x in (-6.3, 6.3): R.bay((x, 3.75, 3.6), (x, 3.75, 5.4), w=.2); R.bay((x, 3.75, 11.6), (x, 3.75, 13.4), w=.2)
for x in (-2.6, 2.6): R.bay((x, 3.75, 1.2), (x, 3.75, 2.8), w=.2); R.bay((x, 3.75, 6.6), (x, 3.75, 8.4), w=.2); R.bay((x, 3.75, 15.0), (x, 3.75, 16.6), w=.2)
for x in (-1, 1): R.bay((x * 3.72, -1.2, 5.6), (x * 3.72, -1.2, 7.4), (-x, 0, 0), .12); R.bay((x * 3.72, -1.2, 9.6), (x * 3.72, -1.2, 11.2), (-x, 0, 0), .12)
for a, b, n in (((X0 + .23, 2.55, .8), (X0 + .23, 2.55, 7.), X), ((X0 + .23, 2.75, 11.), (X0 + .23, 2.75, 16.8), X), ((X1 - .23, 2.55, 2.6), (X1 - .23, 2.55, 16.8), -X), ((PX0 + .11, -2.2, 4.2), (PX0 + .11, -2.2, 13.), X), ((PX1 - .11, -2.2, 4.2), (PX1 - .11, -2.2, 13.), -X)): R.lamp(a, b, n, .024, 'red', False)
R.beacon(-1.6, H - .32, 1.4); R.beacon(4.2, H - .32, 14.4); [R.sign(n, (x, 0, z), Y, -Z, w, .0012, t) for n, x, z, w, t in (('spot1', -6.0, 7.4, 1.6, 20), ('spot2', -5.2, 11.2, 1.5, 70), ('spot1', 4.8, 13.2, 1.7, 120), ('spot2', .6, 2.4, 1.5, 10), ('spot1', 6.8, 15.8, 1.4, 200))]; [R.sign('drip1', (x, .92, 17.36), -Z, w=.5) for x in (-3.0, 5.2)]
R.sign('deck', (-3.4, 2.9, .03), Z, w=1.35); R.sign('note1', (-6.72, 1.62, .552), Z, turn=3); R.sign('note3', (-1.6, 1.0, 2.968), -Z)
A['moves'] = [dict(piece='Wheel', axis='x', deg=8, note='turns with the panel, jerks and stops at the jam'), dict(piece='Pinion', axis='x', deg=-8 * T1 / T2), dict(piece='Panel', axis='y', metres=8 * pi / 180 * p1, note='rises as the wheel turns'), dict(piece='Lock', axis='x', deg=8), dict(piece='LockPinion', axis='x', deg=-16), dict(piece='Lever', axis='x', deg=-45, note='E: free the jammed radiator')]
A['wish'] = ['방열판 구동실', '손 넣지 마시오', '끼임 주의', '유압 210 bar', '전개 / 수납', '최대 하중 4 t']; A['views'] = [[[-3.6, 1.65, 1.0], [.6, 1.1, 8.6]], [[5.0, 1.65, 4.6], [-.6, .6, 9.6]], [[-4.6, 1.65, 13.6], [1.0, .9, 7.0]], [[4.4, 1.65, 11.2], [6.2, 1.2, 8.4]], [[-5.6, 1.65, 11.4], [-8.6, 1.2, 8.4]], [[3.6, 1.65, 3.0], [6.6, .9, 1.3]]]
g = np.random.default_rng(3); eyes = [(g.uniform(*x), h, g.uniform(*z)) for x, z in (((-8, 8), (2.2, 3.6)), ((-7.4, -4.2), (4, 13)), ((4.2, 8), (4.2, 7)), ((4.2, 8), (10.6, 14)), ((-7, 5), (13.7, 16.2)), ((-4, 4), (.4, 2.6))) for h in (.8, 1.66, 2.1) for _ in range(7)]
bake(R, 'radiator', os.path.abspath(sys.argv[sys.argv.index('--') + 1]), eyes)
