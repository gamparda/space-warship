"""Crew quarters 2 on deck 4: capsule berths for the three watches, two high; somebody is always asleep here, so it is quiet and cool.   blender -b --factory-startup --python room_crew2.py -- ../game/godot/models"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_home import *
R = Room(41); R.k = .7; RN = random.Random(12); A = R.A; X0, X1, Z1, H = -8.7, 8.7, 11.5, 2.95
SHELL, TEAL, CORAL, MUST, SLATE = (.86, .90, .90), (.035, .27, .29), (.62, .17, .09), (.66, .42, .07), (.13, .17, .19); WATCH = (TEAL, CORAL, MUST)
shell(R, X0, X1, Z1, H, [(.12, 1.05, SLATE, 'paint', .024), (1.07, 1.13, TEAL, 'paint', .032), (1.15, H, SHELL, 'paint', .022), (0, .11, WHITE, 'steel', .024)], 'rubber', (1.9, 2.1, 2.2), door=TEAL); emergency(R, X0 + 2.2, X1 - 2.2, Z1); beacon(R, 1.25, 2.72, .3)
for x in (-4.35, 4.35):
    for a, b in ((3.0, 5.2), (5.9, 8.1), (8.8, 11.0)): R.lamp((x, H - .006, a), (x, H - .006, b), (0, -1, 0), .11)
for x in (-6.4, -2.4, 2.4, 6.4): R.lamp((x - .8, H - .006, 1.65), (x + .8, H - .006, 1.65), (0, -1, 0), .13)
for x in (-5.5, 5.5): pipes(R, (x, H - .13, .1), (x, H - .13, Z1 - .1), [(0, 0, .085, 'steel', WHITE), (.17, .04, .03, 'paint', TEAL), (.25, .05, .022, 'paint', (.50, .09, .05))]); [vent(R, (x - (.9 if x < 0 else -.9), H - .001, z), (0, -1, 0), .30, .45) for z in (2.6, 5.55, 8.45)]

# ------------------------------------------------------------------ one berth: its mouth in z = 0, the bed behind it
PW, PH, D = 1.16, 1.12, 2.12; OW, OH, OR = 1.0, .90, .20
def berth(k, yb, seed, watch, state, piece=None):
    """state: open, half, shut"""
    rn = random.Random(seed); col = WATCH[watch]; up = lambda P, dy, z=0.: [(p[0], p[1] + dy, p[2] + z) for p in P]; hole = up(rr(OW, OH, OR, 0, 4), yb + .12); cy = yb + .12 + OH / 2; ym = yb + PH / 2; out = []
    for p in hole: dx, dy = p[0], p[1] - cy; q = min(PW / 2 / max(abs(dx), 1e-6), ((yb + PH - cy) if dy > 0 else cy - yb) / max(abs(dy), 1e-6)); out.append([dx * q, cy + dy * q, 0.])
    for c in ((-PW / 2, yb), (PW / 2, yb), (PW / 2, yb + PH), (-PW / 2, yb + PH)): out[min(range(len(out)), key=lambda i: (out[i][0] - c[0]) ** 2 + (out[i][1] - c[1]) ** 2)] = [*c, 0.]
    sc = lambda k, z: [(p[0] * k, cy + (p[1] - cy) * k, z) for p in hole]
    skin(R, [out, sc(1.045, 0), sc(1.035, .022), sc(1.0, .026), sc(.985, .012)], 'plastic', SHELL, face=(0, 0, 1)); skin(R, [sc(.985, .012), sc(.972, -.012)], 'glow', col, out=False); skin(R, [sc(.972, -.012), sc(.965, -.05), sc(.965, -D)], 'plastic', shade(SHELL, .95), out=False)
    R.add([V(p) for p in sc(.965, -D)], [list(range(len(hole)))], 'cloth', col, smooth=False)
    R.box((-PW / 2 + .004, ym, .004), (.008, PH, .010), 'rubber', BLACK, 0); R.box((0, yb + .004, .004), (PW, .008, .010), 'rubber', BLACK, 0); y = yb + .135       # joints
    R.box((.30, yb + .068, .004), (.22, .045, .008), 'plastic', col, 0); R.box((-.36, yb + .068, .004), (.12, .034, .006), 'cloth', PAPER, 0); R.box((-.36, yb + .068, .0075), (.08, .007, .001), 'plastic', BLACK, 0); R.box((.0, yb + .068, .004), (.05, .012, .006), 'glow' if state == 'open' else 'red', WHITE, 0)
    if state != 'shut':
        with Put(R, 0, 0, -D / 2 + .02, -90): bedding(R, D - .10, .84, y, (1.02, 1.02, .98), (shade(SLATE, 1.6), col, (.36, .44, .46))[rn.randint(0, 2)], rn.choice((0., .3, .5, .9)), .10, seed, sleeper=state == 'half', n=(20, 13))
        R.box((0, cy + OH * .4825 - .010, -D + .50), (.44, .016, .06), 'lamp' if state == 'open' else 'plastic', WHITE, 0); s = rn.choice((-1, 1)); X = s * OW * .4825
        R.box((X - s * .055, cy + .17, -D + .55), (.11, .016, .72), 'plastic', shade(SHELL, .8), 0); R.box((X - s * .107, cy + .19, -D + .55), (.006, .04, .72), 'steel', r=0); it = rn.random()        # shelf
        with Put(R, X - s * .02, cy + .178, -D + .55, -90 * s): books(R, -.32, .30, 0, seed, (.11, .17), .075, .35 + it * .5, False)
        if it > .4: mug(R, (X - s * .055, cy + .178, -D + .86), rn.choice((col, (.8, .78, .7))), .75)
        q = -X; R.box((q + s * .010, cy + .10, -D + .85), (.018, .24, .38), 'plastic', BLACK, .004); R.box((q + s * .020, cy + .10, -D + .85), (.002, .20, .34), 'plastic', (.03, .08, .11), 0)     # the screen by the bed
        for i in range(4): R.box((q + s * .0215, cy + .16 - i * .04, -D + .80 + rn.uniform(-.05, .05)), (.001, .008, rn.uniform(.08, .20)), 'glow', col if i else WHITE, 0)
        [picture(R, (q + s * .002, cy + rn.uniform(-.04, .20), -D + 1.25 + i * .20), (s, 0, 0), .13, .095, seed * 3 + i, rn.uniform(-8, 8)) for i in range(rn.randint(1, 3))]
        R.box((X - s * .008, cy + .02, -.42), (.014, .16, .12), 'plastic', DARK, 0); [R.box((X - s * .016, cy + .06 - i * .035, -.42), (.003, .014, .06), 'glow' if i == 0 else 'plastic', WHITE, 0) for i in range(3)]
    if state != 'open':                                  # shutter of slats, right down or halfway
        lo = -.965 * OH / 2 if state == 'shut' else .06; hi = .965 * OH / 2; n = 13 if state == 'shut' else 6
        if piece: R.piece = piece; T = R.M @ V((0, cy, -.05)); A['pieces'][piece] = list(T); A['moves'].append(dict(piece=piece, slide=[0, .80, 0]))
        for i in range(n):
            a, b = cy + lo + (hi - lo) * i / n, cy + lo + (hi - lo) * (i + 1) / n; f = lambda y_: OW * .4825 - max(0, OR * .95 - math.sqrt(max(0, (OR * .95) ** 2 - max(0, abs(y_ - cy) - (OH * .4825 - OR * .95)) ** 2))) ; w0, w1 = f(a), f(b); R.add([(-w0, a, -.058), (w0, a, -.058), (w0 * .5 + w1 * .5, (a + b) / 2, -.044), (-w0 * .5 - w1 * .5, (a + b) / 2, -.044), (w1, b - .004, -.056), (-w1, b - .004, -.056)], [[0, 1, 2, 3], [3, 2, 4, 5]], 'plastic', shade(col, 1.15) if i == n // 2 else shade(SHELL, .82), smooth=False)
        R.box((0, cy + lo + .03, -.040), (.26, .022, .018), 'steel', r=.004); R.piece = ''
def column(seed, watch, pieces=False):                   # two berths, a drawer below, a duct above, a ladder at the side
    rn = random.Random(seed); st = [rn.choices(('open', 'half', 'shut'), (5, 1, 3))[0] for _ in (0, 1)]
    if pieces: st[0] = 'shut'
    for q in (-1, 1): R.box((q * .285, .165, -.03), (.555, .30, .06), 'paint', SLATE, .006); R.box((q * .285, .235, .004), (.16, .026, .012), 'steel', r=0); R.box((q * .285, .14, .002), (.10, .035, .004), 'cloth', PAPER, 0)
    berth(0, .32, seed * 2, watch, st[0], 'Shutter%d' % seed if pieces else None); berth(1, 1.44, seed * 2 + 1, watch, st[1]); R.box((0, (2.56 + H) / 2, -.02), (PW - .006, H - 2.57, .04), 'paint', SHELL, .006); R.box((0, 2.60, .003), (PW, .05, .012), 'plastic', WATCH[watch], 0); [R.box((0, 2.70 + i * .03, .001), (.7, .014, .004), 'rubber', BLACK, 0) for i in range(4)]
    for s in (-1, 1): R.pipe([(PW / 2 + s * .0, 1.50, .012), (PW / 2, 1.50, .075), (PW / 2, 2.30, .075), (PW / 2, 2.30, .012)], .013, 'steel', n=8, bend=.03, k=3) if s > 0 else None
    for y in (.42, .76, 1.10, 1.42): R.box((PW / 2, y, .075), (.15, .022, .10), 'steel', r=.004); R.box((PW / 2, y + .0125, .080), (.13, .003, .075), 'rubber', WHITE, 0); R.box((PW / 2, y - .04, .02), (.05, .06, .04), 'steel', r=0)
    if rn.random() < .65:                                # slippers
        for q in (0, 1):
            with Put(R, -.22 + q * .11, 0, .22 + rn.uniform(-.03, .03), rn.uniform(-12, 12)): c = rn.choice((WATCH[watch], SLATE, (.5, .48, .42))) if q == 0 else c; R.box((0, .011, 0), (.095, .020, .26), 'rubber', WHITE, .008); R.loft([[(math.cos(t) * .047, .02 + math.sin(t) * h, z) for t in (i * pi / 6 for i in range(7))] for h, z in ((.055, .0), (.050, .06), (.022, .125))], 'cloth', c)
    if st[1] == 'open' and rn.random() < .5: hung(R, (.40, 1.50, .012), (0, 0, 1), rn.choice((WATCH[watch], (.92, .92, .88), (.36, .44, .46))), .30, .50, seed)
ROWS = [(X0 + D + .06, 90, [2.45 + i * 1.18 for i in range(8)]), (X1 - D - .06, -90, [2.45 + i * 1.18 for i in range(8)]), (-D - .03, -90, [4.55 + i * 1.18 for i in range(5)]), (D + .03, 90, [4.55 + i * 1.18 for i in range(5)])]; n = 0
for r, (x, yaw, ZS) in enumerate(ROWS):
    for i, z in enumerate(ZS):
        with Put(R, x, 0, z, yaw): column(200 + n, (i * 3 // len(ZS)), (r, i) in ((0, 1), (1, 2), (2, 1), (3, 3)))
        n += 1
    a, b = ZS[0] - .6, ZS[-1] + .6; R.block(*((X0, x + .08) if r == 0 else (x - .08, X1) if r == 1 else (x - .08, 0) if r == 2 else (0, x + .08)), a, b)
    if r < 2: R.box(((X0 + x) / 2 if r == 0 else (X1 + x) / 2, H / 2, a - .01), (D + .06, H - .01, .05), 'paint', SHELL, .008); R.box(((X0 + x) / 2 if r == 0 else (X1 + x) / 2, H / 2, b + .01), (D + .06, H - .01, .05), 'paint', SHELL, .008)
za, zb = 3.94, 9.88
for z in (za, zb): R.box((0, H / 2, z), (2 * D + .08, H - .01, .06), 'paint', SHELL, .010)
R.block(-D, D, za - .1, zb + .04, .04)
# the end of the middle block faces the door: the watch board
z = za - .032; R.screen((0, 1.72, z - .032), (0, 0, -1), 1.55, .87, 'log')
for i, c in enumerate(WATCH):
    x = -1.62 if i == 0 else (1.62 if i == 1 else None)
    if x: R.box((x, 1.72, z - .008), (.92, .87, .016), 'plastic', c, .006); [(R.box((x - .26 + (k % 3) * .26, 1.98 - (k // 3) * .21, z - .019), (.21, .15, .006), 'cloth', PAPER, 0), [R.box((x - .28 + (k % 3) * .26, 2.01 - (k // 3) * .21 - j * .03, z - .0228), (.12 - .03 * (j % 2), .008, .001), 'plastic', BLACK, 0) for j in range(3)]) for k in range(12) if k not in (5, 10)]
R.box((0, 2.50, z - .006), (4.0, .10, .012), 'plastic', TEAL, .003); R.lamp((-1.9, 2.43, z - .03), (1.9, 2.43, z - .03), (0, -1, -.4), .03); [R.box((-1.2 + i * 1.2, 2.62, z - .006), (1.14, .06, .012), 'plastic', c, .002) for i, c in enumerate(WATCH)]
wood(R, (0, .44, z - .24), (3.6, .045, .42), (.50, .35, .20), 6, 'x', 'y'); [R.box((q * 1.5, .21, z - .24), (.05, .42, .36), 'steel', r=.006) for q in (-1, 0, 1)]; R.block(-1.8, 1.8, z - .46, z); [boots(R, (-1.4 + k * .42, 0, z - .22), 180 + RN.uniform(-8, 8), RN.choice(((1.5, 1.5, 1.5), (.16, .20, .22), (.30, .16, .08))), RN.choice((.15, .22)), k) for k in range(8) if k not in (3, 6)]; folded(R, (1.3, .465, z - .24), 8, CORAL, .34, .28, 4, .02); pillow(R, (-1.35, .53, z - .22), (.36, .12, .44), (.36, .44, .46), ry(80), 3)
for x, w in ((-.9, 2.6), (1.4, .6)): pass
for k in range(7): picture(R, (-1.6 + k * .53, 1.5 + (k % 2) * .30, zb + .032), (0, 0, 1), .42, .30, 520 + k, RN.uniform(-3, 3), frame=SLATE if k % 2 else None)

# ------------------------------------------------------------------ before the berths: tables, lockers, tea
def table(x, z):
    R.lathe((x, 0, z), (0, 1, 0), [(.27, 0), (.275, .006), (.25, .02), (.05, .035), (.035, .06), (.035, .68), (.09, .715)], 'steel', n=30); R.lathe((x, .715, z), (0, 1, 0), [(.50, 0), (.515, .008), (.515, .024), (.505, .032), (0, .0325)], 'plastic', SHELL, 40); A['posts'].append([x, z, .5])
    for i in range(4):
        a = i * pi / 2 + .5 + RN.uniform(-.2, .2); X, Z = x + math.cos(a) * .82, z + math.sin(a) * .82; R.lathe((X, 0, Z), (0, 1, 0), [(.16, 0), (.165, .005), (.15, .014), (.025, .025), (.022, .40), (.08, .425)], 'steel', n=22); R.lathe((X, .425, Z), (0, 1, 0), [(.165, 0), (.18, .015), (.18, .045), (.165, .06), (0, .064)], 'cloth', WATCH[i % 3], 26); A['posts'].append([X, Z, .17])
table(-5.0, 1.75); table(4.6, 1.85); y = .748
mug(R, (-5.2, y, 1.65), CORAL, 1., 40); mug(R, (-4.75, y, 1.95), (.85, .84, .8), 1., 200); tablet(R, (-5.0, y, 2.02), 160); papers(R, (-4.8, y, 1.55), 3, 4, .15, .21); R.lathe((-5.25, y, 1.95), (0, 1, 0), [(.05, 0), (.085, .02), (.095, .045), (.09, .045), (.05, .012), (0, .010)], 'ceramic', TEAL, 24)
mug(R, (4.35, y, 1.75), MUST, 1., 100); [R.box((4.65 + (k % 4) * .055, y + .008, 1.75 + (k // 4) * .055), (.05, .014, .05), 'ceramic', ((.88, .87, .82), SLATE)[(k * 7 % 3) == 0], 0) for k in range(14)]; R.box((4.55, y + .02, 2.12), (.26, .04, .12), 'paint', (.42, .27, .14), .006, rot=ry(20)); R.sign('note2', (4.95, y + .001, 2.05), (0, 1, 0), (0, 0, -1), .10, .002, 20)
for i in range(9):                                       # lockers left of the door, in the colours of the watches
    x = X0 + .30 + i * .47
    if x < -4.4: locker(R, x, 0, .03, 0, .455, 2.02, .48, shade(SHELL, .8) if i % 3 else WATCH[(i // 3) % 3], 60 + i, 2)
R.block(X0, -4.2, 0, .54); [folded(R, (X0 + .5 + k * .9, 2.022, .28), RN.uniform(-8, 8), (SLATE, CORAL, (.36, .44, .46), TEAL)[k], .36, .3, 5, .024) for k in range(4)]
for k in range(6): jacket(R, (-3.75 + k * .42, 1.98, .07), (RN.uniform(-.2, .2), 0, 1), (.06, .10, .12) if k != 3 else CORAL, WATCH[k % 3], k, .70)
R.box((-2.7, 1.99, .035), (2.7, .10, .022), 'paint', (.50, .35, .20), .005); [R.pipe([(-3.75 + k * .42, 1.99, .045), (-3.75 + k * .42, 1.985, .085), (-3.75 + k * .42, 2.02, .09)], .006, 'steel', n=8, bend=.012, k=2) for k in range(6)]
# tea counter to the right of the door
cx = 3.0; R.box((cx, .44, .30), (2.6, .86, .54), 'paint', SLATE, .008); [R.box((cx - .98 + i * .65, .47, .575), (.63, .74, .018), 'paint', SHELL if i % 2 else shade(SHELL, .9), .004) for i in range(4)]; [R.box((cx - .98 + i * .65 + .22, .74, .590), (.10, .018, .014), 'steel', r=0) for i in range(4)]; R.box((cx, .885, .30), (2.66, .035, .58), 'stone', r=.006); R.block(cx - 1.33, cx + 1.33, 0, .6)
R.box((cx - .85, 1.11, .28), (.42, .42, .36), 'plastic', DARK, .02); R.box((cx - .85, 1.05, .463), (.30, .22, .01), 'rubber', BLACK, 0); [R.cyl((cx - .92 + q * .14, 1.13, .47), (cx - .92 + q * .14, 1.08, .47), .012, 'steel', n=10) for q in (0, 1)]; R.box((cx - .85, .925, .50), (.32, .03, .12), 'steel', r=.004); R.box((cx - .85, 1.25, .462), (.20, .06, .004), 'glow', TEAL, 0); mug(R, (cx - .92, .941, .49), (.85, .84, .8))
for k in range(11): mug(R, (cx - .35 + (k % 4) * .105, .903, .16 + (k // 4) * .11), (WATCH + ((.85, .84, .8),))[(k * 5) % 4], .95, RN.uniform(0, 360))
[R.lathe((cx + .25 + k * .15, .903, .16), (0, 1, 0), [(.05, 0), (.055, .005), (.055, .15), (.048, .16), (.048, .185), (.03, .195), (0, .196)], 'ceramic', (TEAL, (.85, .84, .8), MUST)[k], 22) for k in range(3)]; R.lathe((cx + .95, .903, .28), (0, 1, 0), [(.08, 0), (.13, .04), (.15, .075), (.145, .076), (.12, .04), (0, .012)], 'steel', n=28); [R.lathe((cx + .95 + math.cos(k * 2.4) * .06, .955 + .02 * (k % 2), .28 + math.sin(k * 2.4) * .06), (0, 1, 0), [(0, -.03), (.024, -.02), (.033, 0), (.024, .02), (0, .028)], 'plastic', ((.62, .10, .03), (.70, .40, .05), (.30, .42, .07))[k % 3], 12) for k in range(6)]
for yy in (1.55, 1.95): R.box((cx + .3, yy, .15), (1.7, .025, .24), 'paint', (.50, .35, .20), .005); [R.box((cx + .3 + q * .7, yy - .05, .12), (.02, .09, .18), 'steel', r=0) for q in (-1, 1)]
with Put(R, cx + .3, 0, .24): books(R, -.8, .1, 1.563, 4, (.16, .26), .17, .9)
plant(R, (cx + .75, 1.563, .15), .6, 3, SHELL, 12); plant(R, (cx - .2, 1.963, .15), .5, 6, TEAL, 10); [R.box((cx + .25 + k * .24, 2.03, .15), (.20, .13, .18), 'cloth', (SLATE, MUST, (.5, .48, .42))[k], .012) for k in range(3)]
R.sign('drink', (cx - .85, 1.37, .05), (0, 0, 1)); picture(R, (5.4, 1.65, .026), (0, 0, 1), .95, .65, 611, frame=(.50, .35, .20)); [picture(R, (6.3 + (k % 2) * .5, 1.45 + (k // 2) * .42, .026), (0, 0, 1), .36, .28, 620 + k, RN.uniform(-4, 4)) for k in range(4)]; plant(R, (8.1, 0, .6), 1.5, 5, SLATE, 20); A['posts'].append([8.1, .6, .2])
# benches down the aisles, a laundry cart
for x in (-4.35, 4.35):
    R.box((x, .43, 6.7), (.42, .06, 2.2), 'cloth', SLATE, .022); R.box((x, .385, 6.7), (.38, .03, 2.1), 'steel', r=.004); [R.pipe([(x - .16, 0, 6.7 + q * .85), (x - .16, .37, 6.7 + q * .85), (x + .16, .37, 6.7 + q * .85), (x + .16, 0, 6.7 + q * .85)], .015, 'steel', n=9, bend=.04, k=3) for q in (-1, 1)]; R.block(x - .21, x + .21, 5.6, 7.8)
folded(R, (-4.35, .46, 6.2), 12, CORAL, .32, .27, 4, .022); tablet(R, (-4.33, .462, 7.1), 70); folded(R, (4.37, .46, 7.3), -20, (.92, .92, .88), .34, .27, 6, .02); boots(R, (4.0, 0, 6.3), 80, (1.5, 1.5, 1.5), .22, 3)
R.box((3.3, .10, 10.8), (.9, .03, .55), 'steel', r=.004); [R.pipe([(3.3 + q * .43, .10, 10.55), (3.3 + q * .43, .95, 10.55), (3.3 + q * .43, .95, 11.05), (3.3 + q * .43, .10, 11.05)], .012, 'steel', n=8, bend=.04, k=3) for q in (-1, 1)]; [R.lathe((3.3 + q * .38, .035, z_), (1, 0, 0), [(.034, -.012), (.036, 0), (.034, .012)], 'rubber', n=14) for q in (-1, 1) for z_ in (10.58, 11.02)]; skin(R, [[(3.3 + p[0], y_, 10.8 + p[1] - .25) for p in rr(w, .5, .06, 0, 3)] for y_, w in ((.12, .74), (.5, .80), (.86, .84))], 'cloth', TEAL); [R.box((3.3 + RN.uniform(-.2, .2), .78 + k * .025, 10.8 + RN.uniform(-.08, .08)), (.45, .10, .30), 'cloth', ((.92, .92, .88), CORAL, (.36, .44, .46), (.92, .92, .88))[k], .035, rot=ry(RN.uniform(-40, 40)) @ rz(RN.uniform(-14, 14)), seg=2) for k in range(4)]; R.block(2.85, 3.75, 10.5, 11.1)
for s, x in ((-1, -4.35), (1, 4.35)): R.quad(*[(x + a, .0025, z_) for a, z_ in ((-.04, 11.2), (.04, 11.2), (.04, 2.9), (-.04, 2.9))], 'plastic', TEAL); picture(R, (x, 1.75, Z1 - .024), (0, 0, -1), 1.5, .85, 640 + s, frame=SLATE)
[R.sign(s, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .003, t) for s, x, z, w, t in (('spot1', 0, 1.9, 1.5, 30), ('spot2', -4.9, 8.6, 1.1, 90), ('spot2', 4.8, 4.2, 1.1, 10))]
A['wish'] = ['승무원 침실 2', '갑조 / 을조 / 병조', '교대 근무자 취침 중 · 조용히', '01–52']; A['views'] = [[[0, 1.66, .4], [-2.2, 1.2, 8]], [[-4.35, 1.66, 3.0], [-4.6, 1.15, 11]], [[-4.6, 1.5, 5.6], [-6.8, 1.2, 4.6]], [[5.6, 1.66, 3.3], [2.2, .9, .2]], [[4.2, 1.6, 10.9], [6.6, 1.1, 5.5]], [[1.6, 1.6, 3.0], [-6.2, .9, .5]]]
bake(R, 'crew2', os.path.abspath(sys.argv[sys.argv.index('--') + 1]), eyes_in(-6.4, -2.4, .3, 11.2, 50) + eyes_in(2.4, 6.4, .3, 11.2, 50, 3) + eyes_in(-6, 6, .7, 3.3, 30, 4))
