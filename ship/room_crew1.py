"""Crew quarters 1 on deck 4: twelve stacks of three bunks, a table by the door, and everything thirty-six people could not leave at home.   blender -b --factory-startup --python room_crew1.py -- ../game/godot/models"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_home import *
R = Room(11); R.k = .62; RN = random.Random(8); A = R.A; X0, X1, Z1, H = -8.7, 8.7, 11.5, 3.2
OLIVE, KHAKI, GREEN, MUST = (.17, .19, .115), (.62, .58, .44), (.07, .30, .15), (.60, .38, .06); BLANKETS = ((.20, .24, .13), (.20, .24, .13), (.20, .24, .13), (.16, .20, .24), (.36, .14, .07), (.42, .33, .16))
shell(R, X0, X1, Z1, H, [(.10, 1.05, OLIVE, 'paint', .024), (1.07, 1.15, GREEN, 'paint', .030), (1.17, 2.25, KHAKI, 'paint', .024), (2.27, H, KHAKI, 'paint', .024), (0, .09, WHITE, 'steel', .022)], 'rubber', (1.5, 1.45, 1.3), door=KHAKI)
emergency(R, X0, X1, Z1)
for x in (-4.3, 4.3): R.box((x, H - .10, Z1 / 2), (.22, .20, Z1 - .06), 'paint', DARK, .014)
for z in (3.6, 8.6): R.box((0, H - .07, z), (X1 - X0 - .06, .14, .20), 'paint', DARK, .012)
AI = [(-5.35, 'l'), (5.35, 'r')]                         # the two long aisles
for x in (-5.35, -3.25, 3.25, 5.35):
    for z0, z1 in ((4.3, 6.9), (8.2 + .75, 11.2)): R.lamp((x if abs(x) > 4 else x, H - .006, z0), (x, H - .006, z1), (0, -1, 0), .12, on=abs(x) > 4)
for x in (-6., -2., 2., 6.): R.lamp((x - .9, H - .006, 1.7), (x + .9, H - .006, 1.7), (0, -1, 0), .14)
pipes(R, (-.75, H - .26, .1), (-.75, H - .26, Z1 - .1), [(0, 0, .055, 'paint', (.10, .30, .17)), (.13, .01, .035, 'paint', (.50, .09, .05)), (.22, .02, .022, 'steel', WHITE)]); pipes(R, (.70, H - .24, .1), (.70, H - .24, Z1 - .1), [(0, 0, .13, 'steel', WHITE), (-.22, .05, .03, 'paint', DARK)])
for z in (2.6, 6.2, 9.8): vent(R, (.70, H - .372, z), (0, -1, 0), .22, .30)
for x in (-8.3, 8.3): beacon(R, x, 2.75, .28)

# ------------------------------------------------------------------ one stack: head at -x, open side +z
BL, BW, LV = 2.0, .84, (.34, 1.22, 2.10); GLOW = [0]
def stack(x, z, yaw, seed):
    rn = random.Random(seed)
    with Put(R, x, 0, z, yaw):
        for a in (-1, 1):
            for b in (-1, 1): R.box((a * (BL / 2 + .03), 1.36, b * (BW / 2 + .02)), (.05, 2.72, .05), 'paint', DARK, .006, seg=1); R.box((a * (BL / 2 + .03), .006, b * (BW / 2 + .02)), (.11, .012, .11), 'steel', r=.003, seg=1); [screw(R, (a * (BL / 2 + .03) + q * .04, .012, b * (BW / 2 + .02) + .04), (0, 1, 0), .008) for q in (-1, 1)]
            R.box((a * (BL / 2 + .03), 2.70, 0), (.04, .04, BW), 'paint', DARK, .005, seg=1)
        for k, y in enumerate(LV):
            s = seed * 5 + k; left = rn.random(); R.box((0, y - .02, 0), (BL + .02, .035, BW), 'steel', r=.004, seg=1)
            for b in (-1, 1): R.box((0, y + .015, b * (BW / 2 + .018)), (BL + .012, .13, .028), 'paint', KHAKI, .008); [screw(R, (a * (BL / 2 - .03), y + .015, b * (BW / 2 + .032)), (0, 0, b), .008) for a in (-1, 1)]
            R.box((-BL / 2 - .028, y + .34, 0), (.022, .52, BW - .02), 'paint', shade(OLIVE, 1.1), .008, seg=1)
            bedding(R, BL - .02, BW - .03, y, cover=rn.choice(BLANKETS), mess=0. if left < .35 else rn.uniform(.25, .7) if left < .8 else 1., th=.11, seed=s, sleeper=.40 < left < .47, n=(18, 13))
            # what everybody has: lamp, shelf, net, card, a guard rail above
            R.box((-BL / 2 - .005, y + .52, .22), (.04, .055, .20), 'plastic', BLACK, .008, seg=1); on = rn.random() < .4; R.box((-BL / 2 + .017, y + .512, .22), (.006, .022, .15), 'lamp' if on else 'plastic', PAPER, 0)
            R.box((BL / 2 + .032, y + .05, BW / 2 + .046), (.09, .055, .003), 'cloth', PAPER, 0); R.box((BL / 2 + .032, y + .055, BW / 2 + .048), (.06, .008, .001), 'plastic', BLACK, 0)
            if k: R.pipe([(-.55, y + .03, BW / 2 + .02), (-.55, y + .27, BW / 2 + .02), (.25, y + .27, BW / 2 + .02), (.25, y + .03, BW / 2 + .02)], .011, 'steel', n=8, bend=.05, k=3)
            for i in range(rn.randint(1, 4)): picture(R, (-BL / 2 - .016, y + .30 + .12 * (i // 2) + rn.uniform(-.02, .02), -.30 + .22 * (i % 2) + rn.uniform(-.03, .03)), (1, 0, 0), .12, .085, s * 11 + i, rn.uniform(-9, 9))
            R.box((.35, y + .60, -BW / 2 - .0), (.72, .016, .15), 'steel', r=.003, seg=1); R.box((.35, y + .625, -BW / 2 + .072), (.72, .035, .004), 'steel', r=0)
            it = rn.random()
            if it < .45:
                with Put(R, 0, 0, -BW / 2 + .062): books(R, .02, .02 + rn.uniform(.15, .45), y + .608, s, (.13, .18), .11, 1., False)
            if it > .3: mug(R, (.62, y + .608, -BW / 2), rn.choice(((.7, .2, .06), (.12, .3, .45), (.8, .78, .7), (.1, .35, .2))), .8, 70)
            if it > .6: R.lathe((.50, y + .608, -BW / 2), (0, 1, 0), [(.028, 0), (.03, .004), (.03, .13), (.013, .15), (.013, .17), (.016, .17), (.016, .19), (0, .19)], 'plastic', rn.choice(((.1, .2, .4), (.7, .7, .65), (.5, .1, .05))), 14)
            if left > .5: hung(R, (BL / 2 + .055, y + .42, .05), (1, 0, 0), rn.choice(((.95, .93, .88), (.62, .30, .12), (.30, .42, .50), (.35, .45, .28))), .30, .55, s)
            if rn.random() < .35: tablet(R, (rn.uniform(-.1, .3), y + .15, .18), rn.uniform(-40, 40), rn.random() < .6)
            if rn.random() < .3: R.pipe([(-.55, y + .15, -.1), (-.62, y + .20, .12), (-.40, y + .15, .17)], .006, 'rubber', WHITE, n=6, bend=.04, k=3); [R.lathe((-.55 + q * .15, y + .16, -.1 + q * .27), (0, 1, 0), [(.038, 0), (.04, .01), (.034, .03), (0, .034)], 'plastic', BLACK, 14) for q in (0, 1)]
        # ladder on the open side, kit boxes and boots under the lowest bed
        for q in (.62, .92): R.cyl((q, .02, BW / 2 + .065), (q, 2.45, BW / 2 + .065), .014, 'steel', n=10)
        for y in (.30, .60, .90, 1.20, 1.50, 1.80, 2.10): R.cyl((.62, y, BW / 2 + .065), (.92, y, BW / 2 + .065), .012, 'steel', n=8); R.box((.77, y + .010, BW / 2 + .065), (.24, .008, .030), 'rubber', WHITE, 0)
        for i, xx in enumerate((-.68, -.02)): R.box((xx, .155, .10), (.60, .27, .62), 'paint', shade(OLIVE, 1.25), .012); R.box((xx, .17, .413), (.10, .03, .010), 'steel', r=.004); R.box((xx, .245, .412), (.20, .035, .003), 'cloth', PAPER, 0)
        if rn.random() < .8: boots(R, (.52, 0, .28), rn.uniform(-15, 15), h=rn.choice((.16, .24)), seed=seed)
    M_ = at(x, 0, z, yaw); p = [M_ @ V((a * (BL / 2 + .06), 0, b * (BW / 2 + .05))) for a in (-1, 1) for b in (-1, 1)]; R.block(min(q.x for q in p), max(q.x for q in p), min(q.z for q in p), max(q.z for q in p))
ZS = [4.75, 7.35, 9.95]; n = 0
for i, z in enumerate(ZS):
    for x, yaw in ((X0 + .06 + BL / 2 + .03, 0), (-1.33, 180), (1.33, 0), (X1 - .09 - BL / 2, 180)):
        zz = z + (.0 if yaw == 0 else .0); stack(x, zz, yaw, 100 + n); n += 1
    # lockers in the gaps, two to a bed; the middle ones back to back
    for sx in (-1, 1):
        for k in range(2): locker(R, sx * (8.66), 0, z - .93 - k * .46 + .23 - (0 if sx < 0 else 0), 90 if sx < 0 else -90, .44, 1.95, .50, OLIVE if (i + k) % 3 else shade(OLIVE, 1.3), n * 3 + k, doors=2); R.block(*sorted((sx * 8.66, sx * 8.12)), z - 1.62, z - .68)
        folded(R, (sx * 8.40, 1.952, z - 1.0), 8 * sx, RN.choice(BLANKETS), .36, .30, 5, .022, i); R.box((sx * 8.40, 2.06, z - 1.42), (.34, .22, .36), 'cloth', RN.choice(((.22, .20, .12), (.12, .14, .18))), .06, seg=3)

# ------------------------------------------------------------------ before the bunks: table, benches, board, shoes, somebody's guitar
def bench(x, z, L): R.box((x, .44, z), (L, .035, .30), 'paint', (.36, .20, .09), .008); [R.pipe([(x + q * (L / 2 - .2), .0, z - .12), (x + q * (L / 2 - .2), .425, z - .10), (x + q * (L / 2 - .2), .425, z + .10), (x + q * (L / 2 - .2), .0, z + .12)], .014, 'steel', n=8, bend=.03, k=3) for q in (-1, 1)]; R.block(x - L / 2, x + L / 2, z - .15, z + .15, .05)
for tx in (-4.9, 4.7):
    R.box((tx, .74, 1.75), (2.6, .035, .85), 'paint', (.34, .30, .22), .010); R.box((tx, .74, 1.75), (2.612, .022, .862), 'steel', r=.004); [R.box((tx + q * 1.0, .37, 1.75), (.06, .73, .55), 'steel', r=.006) for q in (-1, 1)]; [R.box((tx + q * 1.0, .012, 1.75), (.10, .022, .75), 'steel', r=.004) for q in (-1, 1)]; R.block(tx - 1.3, tx + 1.3, 1.33, 2.17); bench(tx, 1.02, 2.3); bench(tx, 2.48, 2.3)
tx = -4.9                                                # a hand of cards nobody finished
def card(x, y, z, yaw, red, up=True):
    with Put(R, x, y, z, yaw): R.box((0, .0006, 0), (.063, .0011, .089), 'plastic', PAPER if up else (.45, .06, .04), 0); t = (.62, .04, .03) if red else BLACK; [R.box((px, .0014, pz), (.010, .0004, .012), 'plastic', t if up else PAPER, 0, rot=ry(45)) for px, pz in ((-.022, -.033), (.022, .033), (0, 0), (0, -.022), (0, .022))]
for i in range(4):
    a = [(-.75, -.24), (.72, -.22), (.65, .26), (-.70, .25)][i]
    for k in range(4 if i != 2 else 5): card(tx + a[0] + k * .026, .758 + k * .0012, 1.75 + a[1] + abs(k - 2) * .004, (k - 2) * -7 + (180 if i > 1 else 0), (k + i) % 2, i == 2)
for k in range(12): card(tx + .02 + RN.uniform(-.006, .006), .758 + k * .0012, 1.75, RN.uniform(-5, 5), 0, False)
for k in range(5): card(tx + .16 + k * .07, .758, 1.75 + RN.uniform(-.02, .02), RN.uniform(-9, 9), k % 2)
for q in range(3):
    for k in range(3 + q): R.lathe((tx - .35 + q * .06, .758 + k * .0042, 1.80 + (q % 2) * .05), (0, 1, 0), [(.018, 0), (.0195, .0006), (.0195, .0034), (.018, .004)], 'plastic', ((.6, .08, .04), (.08, .2, .5), MUST)[q], 16)
mug(R, (tx - .95, .758, 1.62), (.75, .72, .64)); mug(R, (tx + .98, .758, 1.86), (.10, .30, .16), 1., 200); R.lathe((tx + .38, .758, 2.02), (0, 1, 0), [(.07, 0), (.10, .03), (.118, .055), (.114, .056), (.095, .032), (.0, .008)], 'steel', n=26); [R.lathe((tx + .38 + math.cos(k * 2.4) * .045, .785 + .012 * (k % 2), 2.02 + math.sin(k * 2.4) * .045), (0, 1, 0), [(0, -.022), (.018, -.016), (.025, 0), (.018, .016), (0, .022)], 'plastic', ((.65, .14, .04), (.75, .45, .06), (.35, .45, .08))[k % 3], 12) for k in range(7)]
tx = 4.7                                                 # letters, a half built model, tools
papers(R, (tx - .6, .758, 1.72), 6, 3); tablet(R, (tx - .15, .758, 1.60), 12); mug(R, (tx - .95, .758, 1.98), (.12, .28, .42), 1., 120); R.lathe((tx + .5, .758, 1.74), (0, 1, 0), [(.10, 0), (.105, .004), (.10, .012), (.02, .016), (.012, .02), (.010, .10)], 'paint', (.30, .16, .07), 26)
R.loft([[(tx + .5 + X, .885 + math.sin(t) * r * .62, 1.74 + math.cos(t) * r) for t in (i * pi / 8 for i in range(16))] for X, r in ((-.24, .030), (-.235, .044), (-.10, .052), (.05, .046), (.17, .026), (.25, .006))], 'plastic', (.55, .57, .60)); [R.box((tx + .38, .885, 1.74 + q * .085), (.14, .010, .10), 'plastic', (.50, .52, .55), .003, rot=ry(q * 18)) for q in (-1, 1)]; R.box((tx + .42, .935, 1.74), (.07, .035, .03), 'plastic', (.42, .44, .48), .006)
for k in range(8): R.box((tx + .20 + RN.uniform(0, .5), .762, 1.98 + RN.uniform(0, .13)), (RN.uniform(.02, .06), .006, RN.uniform(.01, .03)), 'plastic', (.55, .57, .60), .001, rot=ry(RN.uniform(0, 180)), seg=1)
R.lathe((tx + .92, .758, 1.62), (0, 1, 0), [(.022, 0), (.024, .003), (.024, .04), (.012, .048), (.012, .062), (0, .062)], 'plastic', (.5, .07, .04), 14); R.pipe([(tx + .78, .763, 1.80), (tx + .95, .766, 1.88)], .004, 'plastic', MUST, n=6)
# notice board on the near wall, left of the door
bx = -2.6; R.box((bx, 1.62, .034), (2.2, 1.0, .022), 'cloth', (.42, .28, .15), .004); [R.box((bx, 1.62 + q * .51, .042), (2.26, .035, .034), 'paint', (.30, .17, .08), .006) for q in (-1, 1)]; [R.box((bx + q * 1.115, 1.62, .042), (.035, 1.05, .034), 'paint', (.30, .17, .08), .006) for q in (-1, 1)]
for k in range(22):
    x, y = bx - .92 + (k % 7) * .30 + RN.uniform(-.05, .05), 1.28 + (k // 7) * .25 + RN.uniform(-.03, .03); z = .047 + k * .0008
    if k % 5 == 1 or k % 3 == 2: picture(R, (x, y, z), (0, 0, 1), .17, .12, 900 + k, RN.uniform(-8, 8), tape=False)
    else: t = RN.choice((PAPER, PAPER, (.95, .82, .40), (.60, .80, .85), (.95, .62, .50))); w, h = RN.choice(((.15, .21), (.10, .10), (.21, .15))); q = rz(RN.uniform(-6, 6)); R.box((x, y, z), (w, h, .0008), 'cloth', t, 0, rot=q); [R.box(V((x, y, z + .0009)) + q @ V((-w * .05 * (j % 3), h * .32 - j * h * .11, 0)), (w * (.72 - .1 * (j % 3)), .005, .0004), 'plastic', (.12, .12, .14), 0, rot=q) for j in range(6)]
    R.lathe((x, y + .05, z + .001), (0, 0, 1), [(.006, 0), (.0075, .005), (.004, .009), (0, .010)], 'plastic', RN.choice(((.7, .08, .05), (.1, .25, .6), MUST)), 10)
# clock and duty screen to the right of the door
R.lathe((1.35, 2.42, .03), (0, 0, 1), [(.17, 0), (.175, .006), (.175, .04), (.160, .046), (.158, .034), (0, .034)], 'plastic', DARK, 40); R.lathe((1.35, 2.42, .065), (0, 0, 1), [(.156, 0), (0, .0005)], 'plastic', PAPER, 40, caps=(False, False)); [R.box((1.35 + math.sin(k * pi / 6) * .135, 2.42 + math.cos(k * pi / 6) * .135, .0665), (.006 if k % 3 else .010, .024, .001), 'plastic', BLACK, 0, rot=rz(-k * 30)) for k in range(12)]; [R.box((1.35 + math.sin(a) * l * .42, 2.42 + math.cos(a) * l * .42, .068 + i * .001), (w, l, .001), 'plastic', t, 0, rot=rz(-math.degrees(a))) for i, (a, l, w, t) in enumerate(((5.1, .085, .009, BLACK), (1.9, .125, .006, BLACK), (3.6, .13, .002, (.7, .06, .04))))]
R.screen((2.55, 1.62, .062), (0, 0, 1), 1.05, .60, 'log'); R.box((2.55, 1.20, .035), (.5, .07, .02), 'plastic', DARK, .004)
# shoe rack by the door, bags, guitar
for y in (.10, .36, .62): R.box((6.9, y, .22), (2.2, .018, .34), 'steel', r=.004)
for x in (5.8, 6.9, 8.0): [R.box((x, .42, z), (.025, .84, .025), 'steel', r=.003, seg=1) for z in (.07, .37)]
for k in range(17):
    if k not in (4, 11): boots(R, (5.98 + (k % 6) * .34, (.11, .37, .63)[k // 6], .20), RN.uniform(-6, 6), RN.choice(((1.5, 1.5, 1.5), (.30, .16, .08), (.15, .18, .22), (.7, .68, .6))), RN.choice((.14, .17, .20)), k)
R.block(5.75, 8.05, .04, .40)
for k, z in enumerate((5.3, 5.6, 5.9, 6.2)): pass
for k in range(7): x = -8.2 + k * .40; jacket(R, (x, 2.02, .10), (1, 0, 0) if k % 2 else (.96, 0, .28), (.13, .15, .095) if k != 4 else (.40, .20, .06), GREEN, k)
R.cyl((-8.45, 2.06, .10), (-5.5, 2.06, .10), .012, 'steel', n=10); [R.pipe([(x, 2.18, .03), (x, 2.18, .10), (x, 2.06, .10)], .008, 'steel', n=8, bend=.03, k=3) for x in (-8.4, -7., -5.55)]
for x, z, t, yaw in ((-7.9, .42, (.20, .19, .12), 8), (-6.9, .46, (.10, .14, .20), -14), (-6.1, .40, (.30, .12, .06), 5)):
    with Put(R, x, 0, z, yaw): R.loft([[(X, .17 + math.sin(t_) * r * .95, math.cos(t_) * r) for t_ in (i * pi / 9 for i in range(18))] for X, r in ((-.33, .10), (-.32, .145), (-.26, .165), (0, .172), (.26, .165), (.32, .145), (.33, .10))], 'cloth', t); [R.pipe([(q * .15, .10, .17), (q * .15, .33, .10), (q * .11, .42, 0), (q * .15, .33, -.10), (q * .15, .10, -.17)], .009, 'cloth', DARK, n=6, bend=.07, k=3) for q in (-1, 1)]; R.box((0, .345, 0), (.5, .008, .014), 'steel', r=.002, seg=1)
gx, gz = 3.05, .30; T_ = Matrix.Translation((gx, .02, gz)) @ Matrix.Rotation(math.radians(-13), 4, 'X') @ Matrix.Rotation(math.radians(6), 4, 'Z'); R.M = T_
def body(z): return [(.5 * w * math.copysign(1, s), y, z) for s, P in ((1, ((0, 0), (.20, .012), (.32, .06), (.375, .15), (.35, .24), (.255, .30), (.265, .38), (.285, .43), (.24, .485), (.12, .505), (0, .51))), (-1, ((.12, .505), (.24, .485), (.285, .43), (.265, .38), (.255, .30), (.35, .24), (.375, .15), (.32, .06), (.20, .012)))) for w, y in P]
R.loft([body(-.05), body(.045)], 'paint', (.42, .20, .07)); R.loft([body(.0455), body(.049)], 'paint', (.72, .47, .20)); R.lathe((0, .325, .0492), (0, 0, 1), [(.056, 0), (.056, .001), (.046, .0012)], 'plastic', (.25, .11, .05), 26, caps=(False, False)); R.lathe((0, .325, .0494), (0, 0, 1), [(.046, 0), (0, .0002)], 'plastic', BLACK, 24, caps=(False, False)); R.box((0, .70, .045), (.054, .50, .022), 'paint', (.20, .09, .045), .008); R.box((0, .62, .057), (.052, .46, .005), 'paint', (.07, .045, .035), .001); [R.box((0, .85 - .40 * (1 - .92 ** k), .0602), (.052, .0025, .0015), 'steel', BRASS, 0) for k in range(1, 15)]; R.box((0, 1.0, .035), (.075, .17, .016), 'paint', (.20, .09, .045), .008, rot=rx(-10)); R.box((0, .15, .053), (.15, .022, .010), 'paint', (.10, .05, .03), .003)
for q in range(6): x = -.020 + q * .008; R.cyl((x, .15, .061), (x * .9, .92, .063), .0006 + .0002 * (5 - q), 'steel', n=5); R.cyl((math.copysign(.036, q - 2.5), .95 + (q % 3) * .045, .035), (math.copysign(.062, q - 2.5), .95 + (q % 3) * .045, .035), .006, 'steel', n=8)
R.M = I
# far wall: pictures from every harbour, a string of little flags
for k in range(26): x = -3.6 + (k % 9) * .92 + RN.uniform(-.1, .1); picture(R, (x, 1.38 + (k // 9) * .31 + RN.uniform(-.03, .03), Z1 - .025), (0, 0, -1), RN.uniform(.24, .36), .22, 400 + k, RN.uniform(-5, 5), frame=(.25, .14, .06) if k % 4 == 0 else None)
def sag(u): return V((-4.1 + 8.2 * u, 2.72 - .26 * math.sin(u * 3 * pi) ** 2, Z1 - .10))
R.pipe([sag(i / 30) for i in range(31)], .003, 'cloth', PAPER, n=5, bend=.01, k=1)
for k in range(27): p = sag((k + .5) / 27); R.add([p + V((.09, 0, 0)), p - V((.09, 0, 0)), p + V((0, -.20, -.02))], [[0, 1, 2], [2, 1, 0]], 'cloth', ((.6, .1, .06), MUST, GREEN, (.10, .22, .42), PAPER)[k % 5])
R.sign('drip2', (4.4, 2.0, Z1 - .024), (0, 0, -1), w=.5); [R.sign(s, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .0025, t) for s, x, z, w, t in (('spot1', -5.3, 6, 1.4, 20), ('spot2', 5.2, 9, 1.2, 80), ('spot1', 0, 2.6, 1.6, 130), ('spot2', -3.3, 8.6, 1.2, 10))]
R.pipe([(-6.0, 3.0 - .12, .5), (-6.0, 2.88, 3.9)], .003, 'cloth', PAPER, n=5); [hung(R, (-6.0, 2.875, .9 + k * .48), (1, 0, 0), t, .36, .5, 60 + k, False) for k, t in enumerate(((.95, .93, .88), (.20, .24, .13), (.50, .16, .08), (.95, .93, .88), (.2, .3, .4)))]        # the washing
A['wish'] = ['승무원 침실 1', '당직 교대표 · 갑/을/병', '소등 22:00 · 조용히', '사물함은 잠글 것']; A['views'] = [[[0, 1.66, .5], [-4.5, 1.1, 8]], [[5.3, 1.66, 3.2], [5.6, 1.1, 11]], [[-5.3, 1.66, 8.6], [-8., .9, 5.]], [[-7.6, 1.5, 3.1], [-3.2, .9, .2]], [[1.2, 1.6, 3.3], [6.6, .6, .3]], [[3.6, 1.66, 11.], [-3., 1.7, 11.4]]]
bake(R, 'crew1', os.path.abspath(sys.argv[sys.argv.index('--') + 1]), eyes_in(X0, X1, 0, Z1, 90) + [(x, h, z) for x in (-5.35, -3.2, 3.2, 5.35) for z in (3.4, 6, 8.6, 11.) for h in (.9, 1.66)])
