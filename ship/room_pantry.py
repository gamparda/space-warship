"""The food store: dry goods in front, and behind a wall of insulation the freezer, white with frost."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_life import *
R = Life(13); q = R.q; X0, X1, D, H = -5.2, 11.8, 11.4, 3.2; BLUE, YEL, ICE = (.12, .24, .36), (.68, .46, .03), (.90, .95, 1.)
R.shell(X0, X1, D, H, BLUE, (.74, .78, .80), YEL, floor='floortile', ftint=(1.5, 1.6, 1.7), ribt=(.30, .33, .36), rib=4.25)
ZP = 5.9                                                    # the insulated wall, its door hole 1.5 .. 3.5
for x in (-3.0, .8, 4.8, 9.0): R.lamp((x - 1.1, H - .02, 1.75), (x + 1.1, H - .02, 1.75), (0, -1, 0), .18); R.lamp((x - 1.1, H - .02, 4.35), (x + 1.1, H - .02, 4.35), (0, -1, 0), .18); R.lamp((x - 1.1, H - .02, 7.4), (x + 1.1, H - .02, 7.4), (0, -1, 0), .16); R.lamp((x - 1.1, H - .02, 9.9), (x + 1.1, H - .02, 9.9), (0, -1, 0), .16)
R.tray_run((X0 + .1, H - .34, .6), (X1 - .1, H - .34, .6)); [R.run((X0 + .05, H - .3, z), (X1 - .05, H - .3, z), r, m, t) for z, r, m, t in ((3.0, .055, 'cloth', (.85, .85, .82)), (3.15, .035, 'cloth', (.80, .82, .85)), (3.26, .018, 'steel', WHITE))]
for a, b in ((X0, 1.5), (3.5, X1)):
    k = round((b - a) / 1.15); w = (b - a) / k
    for i in range(k):
        R.b((a + w * (i + .5), H / 2, ZP), (w - .008, H, .20), 'paint', (.80, .83, .85), .006)
        for s in (-1, 1): R.st((a + w * (i + .5), .16, ZP + s * .103), (w - .01, .30, .004), .001); [R.b((a + w * (i + .5), y, ZP + s * .104), (w * .8, .012, .006), 'paint', (.62, .66, .69), .002) for y in (.8, 1.4, 2.0, 2.6)]
R.b((2.5, H - .35, ZP), (2.0, .70, .20), 'paint', (.80, .83, .85), .006); [R.st((x, 1.25, ZP), (.08, 2.5, .26), .006) for x in (1.5, 3.5)]; R.st((2.5, 2.5, ZP), (2.08, .08, .26), .006); R.b((2.5, 2.62, ZP - .11), (1.9, .10, .012), 'paint', YEL, .002)
R.solid(X0, 1.52, ZP - .13, ZP + .13); R.solid(3.48, X1, ZP - .13, ZP + .13)
R.piece = 'Cold'; R.A['pieces']['Cold'] = [3.62, 0, ZP - .22]; R.box((4.62, 1.24, ZP - .20), (2.0, 2.44, .12), 'paint', (.86, .88, .90), .02, None, 2); R.st((4.62, 1.24, ZP - .262), (1.86, .28, .006), .001); R.b((4.62, 1.24, ZP - .138), (1.92, 2.36, .012), 'rubber', WHITE, .004); R.box((3.80, 1.15, ZP - .31), (.07, .46, .05), 'steel', WHITE, .015, None, 2); [R.st((3.80, y, ZP - .28), (.05, .05, .07), .006) for y in (.98, 1.32)]; R.b((5.0, 1.8, ZP - .264), (.6, .3, .004), 'paint', YEL, 0); R.piece = ''; R.A['moves'].append(dict(piece='Cold', how='slide', axis='x', by=-2.0, when='use'))
R.cyl((1.3, 2.58, ZP - .20), (5.8, 2.58, ZP - .20), .022, 'steel', n=14); [R.st((x, 2.52, ZP - .20), (.10, .18, .05), .008) for x in (3.9, 5.3)]; R.solid(3.6, 5.65, ZP - .36, ZP)
for i in range(9):                                          # hanging strips, some pushed aside
    x = 1.62 + i * .22; sw = (0, 0, .02, .10, .16, .12, .03, 0, 0)[i]; G = [[(x + e * .105 + sw * v * .5, 2.46 - v * 2.40, ZP + .02 * (i % 2) + sw * v * v * 1.6 + .012 * (1 - e * e)) for e in (-1, 0, 1)] for v in (j / 8 for j in range(9))]; vs = [p for r in G for p in r]; fs = [[j * 3 + k, j * 3 + k + 1, j * 3 + k + 4, j * 3 + k + 3] for j in range(8) for k in range(2)]
    if i in (3, 4, 5): continue
    R.add(vs, fs, 'plastic', (.52, .66, .72)); R.add([V(p) - V((0, 0, .004)) for p in vs], [f[::-1] for f in fs], 'plastic', (.52, .66, .72))
R.b((1.12, 1.45, ZP - .12), (.30, .40, .05), 'plastic', DARK, .01); R.b((1.12, 1.55, ZP - .147), (.22, .10, .004), 'glow', r=0); [R.lathe((1.03 + i * .06, 1.38, ZP - .144), (0, 0, -1), [(.017, 0), (.016, .009), (.002, .010)], 'plastic', c, 12) for i, c in enumerate(((.1, .5, .15), (.6, .05, .03), YEL, (.6, .6, .6)))]; R.pipe([(1.12, 1.65, ZP - .12), (1.12, 2.95, ZP - .12)], .012, 'steel', n=8)
def rack(x0, x1, z, dep, levels, cold=False):
    """wire shelves on posts"""
    n = max(1, round((x1 - x0) / 1.5)); w = (x1 - x0) / n
    for i in range(n + 1):
        for a in (-1, 1): R.cyl((x0 + w * i, .02, z + a * dep / 2), (x0 + w * i, levels[-1] + .35, z + a * dep / 2), .015, 'steel', n=8); R.st((x0 + w * i, .010, z + a * dep / 2), (.06, .02, .06), .003)
    for y in levels:
        for a in (-1, 1): R.cyl((x0, y, z + a * dep / 2), (x1, y, z + a * dep / 2), .006, 'steel', n=6); R.cyl((x0, y - .035, z + a * dep / 2), (x1, y - .035, z + a * dep / 2), .004, 'steel', n=5)
        for i in range(int((x1 - x0) / .09)): R.st((x0 + .03 + i * .09, y + .003, z), (.005, .005, dep), 0)
        if cold:
            m = int((x1 - x0) / .055)
            for a in (-1, 1): R.loft([[(x0 + (x1 - x0) * i / m, y + .002 + r * math.sin(t), z + a * dep / 2 + r * math.cos(t)) for t in (k * pi / 3 for k in range(6))] for i, r in ((i, q.uniform(.010, .021)) for i in range(m + 1))], 'cloth', ICE)
            for i in range(int((x1 - x0) * 5)): x = q.uniform(x0, x1); l = q.uniform(.02, .11); R.cyl((x, y - .008, z - dep / 2), (x, y - .01 - l, z - dep / 2), q.uniform(.004, .009), 'ceramic', ICE, 5, 0, .001)
    R.solid(x0 - .03, x1 + .03, z - dep / 2 - .03, z + dep / 2 + .03)
def snow(x, y, z, w, d, h): # a crust of frost lying on something
    n = 8; G = [[(x + (i / n - .5) * w, y + h * (max(0, 1 - abs(i / n * 2 - 1) ** 3) * max(0, 1 - abs(j / n * 2 - 1) ** 3)) * q.uniform(.55, 1.2), z + (j / n - .5) * d) for i in range(n + 1)] for j in range(n + 1)]; vs = [p for r in G for p in r]; R.add(vs, [[j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1] for j in range(n) for i in range(n)], 'cloth', ICE)
TINS = ((.55, .07, .03), (.12, .30, .12), (.70, .45, .05), (.10, .20, .42), (.75, .70, .58), (.45, .20, .06))
def fill(x0, x1, z, dep, y, top, kind):
    x = x0 + .05
    while x < x1 - .25:
        k = kind[q.randrange(len(kind))]
        if k == 'tin':
            r = q.choice((.043, .052, .075)); h = r * 2.3; t = q.choice(TINS); n = q.randint(2, 5)
            for i in range(n):
                for j in range(max(1, int(dep / (2 * r + .01)))):
                    for l in range(q.randint(1, max(1, min(3, int((top - y) / h)))) if j == 0 else 1): R.can((x + r + i * (2 * r + .004), y + .006 + l * h, z - dep / 2 + r + .01 + j * (2 * r + .006)), r, h, t) if x + 2 * r + i * 2 * r < x1 else None
            x += n * (2 * r + .004) + .03
        elif k == 'box': w = q.uniform(.26, .42); h = q.uniform(.16, min(.34, top - y - .04)); R.carton((x + w / 2, y + .006, z), (w, h, dep * .85), q.uniform(-3, 3), q.choice(((.50, .36, .21), (.46, .33, .20), (.60, .52, .40)))) if x + w < x1 else None; x += w + .03
        elif k == 'sack': w = .55; [R.sack((x + w / 2, y + .006 + i * .13, z), (w, .15, dep * .92), q.choice(((.74, .66, .50), (.80, .78, .72))), q.uniform(-4, 4)) for i in range(q.randint(1, max(1, min(3, int((top - y) / .16)))))] if x + w < x1 else None; x += w + .04
        elif k == 'jar': r = .05; n = 4; t = q.choice(((.60, .10, .04), (.35, .42, .10), (.68, .42, .06))); [(R.lathe((x + r + i * .108, y + .006, z - dep / 2 + .07 + j * .11), (0, 1, 0), [(.045, 0), (r, .008), (r, .12), (.036, .145)], 'ceramic', t, 9), R.cyl((x + r + i * .108, y + .15, z - dep / 2 + .07 + j * .11), (x + r + i * .108, y + .172, z - dep / 2 + .07 + j * .11), .040, 'steel', n=9)) for i in range(n) for j in range(2) if x + i * .108 + .1 < x1]; x += n * .108 + .03
        elif k == 'crate': w = .52; (R.crate((x + w / 2, y + .006, z), (w, .24, dep * .9), q.choice((BLUE, (.12, .35, .16), (.55, .16, .05)))), R.heap((x + w / 2, y + .12, z), .19, .08, q.choice(((.62, .30, .10), (.80, .12, .06), (.40, .52, .12), (.75, .55, .1))), 20, .062, 'plastic')) if x + w < x1 else None; x += w + .04
        elif k == 'ice':
            w = q.uniform(.30, .48); h = q.uniform(.14, .26)
            if x + w < x1: t = q.choice(((.50, .42, .34), (.35, .45, .55), (.62, .64, .66))); R.carton((x + w / 2, y + .006, z), (w, h, dep * .85), q.uniform(-3, 3), t); snow(x + w / 2, y + h + .004, z, w * .98, dep * .84, .022)
            x += w + .03
        elif k == 'fish': [R.loft([[(x + .06 + i * .085 + math.cos(t) * .028 * s, y + .035 + (i % 2) * .022 + math.sin(t) * .024 * s, z - dep * .42 + v * dep * .84) for t in (m * pi / 4 for m in range(8))] for v, s in ((0, .12), (.10, .7), (.35, 1.1), (.7, .6), (.86, .22), (.9, .5), (1, .9))], 'ceramic', (.42, .52, .60)) for i in range(5) if x + i * .085 + .1 < x1]; snow(x + .23, y + .055, z, .40, dep * .6, .02) if x + .45 < x1 else None; x += .48
# dry side
L = (.16, .66, 1.16, 1.66, 2.10)
for x0, x1, z, d, kinds in ((3.0, 11.3, .42, .52, 'tjb'), (4.4, 10.0, 2.85, .56, 'bct'), (-4.8, -1.1, .42, .52, 'jtb')):
    rack(x0, x1, z, d, L); m = dict(t='tin', j='jar', b='box', c='crate')
    for i, y in enumerate(L): n = max(1, round((x1 - x0) / 1.5)); [fill(x0 + (x1 - x0) * j / n + .03, x0 + (x1 - x0) * (j + 1) / n - .02, z, d, y, y + .46 if i < 4 else y + .3, ['sack', 'box'] if i == 0 else [m[c] for c in kinds]) for j in range(n)]
for i, x in enumerate(np.arange(3.6, 11.2, 1.5)): [R.b((x, y - .02, .42 + .275), (.14, .045, .003), 'plastic', CREAM if (i + int(y * 9)) % 3 else YEL, 0) for y in L[1:]]
def pallet(x, z, yaw=0): R.put(x, 0, z, yaw); [R.b((0, .125, (i - 3) * .165), (1.2, .022, .10), 'cloth', WOOD, 0) for i in range(7)]; [R.b((a * .55, .066, 0), (.10, .095, 1.1), 'cloth', WOOD2, 0) for a in (-1, 0, 1)]; [R.b((a * .55, .010, 0), (.12, .018, 1.1), 'cloth', WOOD, 0) for a in (-1, 0, 1)]; R.off(); R.solid(x - .63, x + .63, z - .60, z + .60)
pallet(-4.2, 2.8); [R.sack((-4.2 + (.30 if i % 2 else -.30), .136 + (i // 4) * .15, 2.8 + (.27 if i % 4 > 1 else -.27)), (.58, .17, .50), (.78, .72, .58) if i % 5 else (.70, .56, .36), q.uniform(-4, 4)) for i in range(18)]
pallet(-4.2, 4.6); [R.carton((-4.2 + (i % 3 - 1) * .39, .137 + (i // 6) * .30, 4.6 + (.27 if i % 6 > 2 else -.27)), (.38, .296, .52), q.uniform(-1.5, 1.5)) for i in range(16)]
pallet(10.9, 4.75, 90); [R.lathe((10.9 + a * .28, .137, 4.75 + b * .28), (0, 1, 0), [(.23, 0), (.26, .02), (.27, .25), (.26, .50), (.24, .56), (.24, .58), (.20, .58), (.20, .565), (.002, .565)], 'plastic', t, 24) for a, b, t in ((-1, -1, BLUE), (1, -1, BLUE), (-1, 1, YEL), (1, 1, BLUE))]
# scale, desk of the storekeeper, hand truck, ladder
R.b((-1.9, .74, 5.35), (1.5, .04, .70), 'plastic', (.70, .68, .60), .008); [R.st((-1.9 + a * .70, .36, 5.35 + b * .3), (.04, .72, .04), .004) for a in (-1, 1) for b in (-1, 1)]; R.solid(-2.65, -1.15, 5.0, 5.8); R.screen((-1.9, 1.34, ZP - .125), (0, 0, -1), .9, .5, 'log'); R.book((-2.2, .76, 5.3), (.30, .03, .22), (.08, .2, .4), 8); R.b((-1.55, .765, 5.28), (.22, .010, .30), 'plastic', DARK, .003, rot(-14)); R.b((-1.55, .772, 5.29), (.19, .002, .26), 'cloth', WHITE, 0, rot(-14)); R.cyl((-1.47, .778, 5.2), (-1.5, .778, 5.33), .004, 'plastic', BLACK, n=6); R.cup((-1.35, .76, 5.55), (.8, .6, .2)); R.pipe([(-2.5, .76, 5.6), (-2.5, 1.10, 5.6), (-2.35, 1.22, 5.45)], .009, 'steel', n=8, bend=.05); R.lathe((-2.35, 1.22, 5.45), (.3, -1, -.3), [(.02, -.03), (.07, .06), (.066, .06), (.018, -.02)], 'paint', YEL, 16)
[R.sign(n, (-2.6 + i * .30, 1.75 + .06 * (i % 2), ZP - .102), (0, 0, -1), w=.17, turn=q.uniform(-8, 8)) for i, n in enumerate(('note1', 'note3', 'n2', 'note2', 'n4'))]
R.st((.35, .05, 5.35), (.60, .07, .60), .01); R.st((.35, .092, 5.35), (.56, .012, .56), .004); R.cyl((.35, .06, 5.66), (.35, 1.05, 5.66), .022, 'steel', n=12); R.b((.35, 1.12, 5.64), (.26, .16, .06), 'plastic', DARK, .01, rot(10, 'X')); R.b((.35, 1.13, 5.605), (.17, .06, .006), 'glow', r=0, rot=rot(10, 'X')); R.sack((.35, .10, 5.33), (.50, .20, .42), (.78, .72, .58), 12); R.solid(.03, .68, 5.03, 5.8)
hx, hz = 2.25, .32; [R.pipe([(hx + a * .19, .14, hz), (hx + a * .19, 1.15, hz - .12), (hx + a * .19, 1.28, hz - .02)], .015, 'paint', (.62, .20, .035), 8, .06) for a in (-1, 1)]; [R.cyl((hx - .19, y, hz - .12 * y / 1.15 + .01), (hx + .19, y, hz - .12 * y / 1.15 + .01), .010, 'paint', (.62, .20, .035), 8) for y in (.3, .6, .9, 1.12)]; R.st((hx, .02, hz + .14), (.42, .010, .24), .002); [R.cyl((hx + a * .23, .11, hz - .05), (hx + a * .29, .11, hz - .05), .11, 'rubber', n=20) for a in (-1, 1)]; R.solid(hx - .3, hx + .3, 0, hz + .27)
lx = 7.4; [R.cyl((lx + a * .22, .02, 3.62), (lx + a * .20, 2.4, 3.18), .018, 'steel', n=8) for a in (-1, 1)]; [R.st((lx, .3 * i, 3.62 - .44 * .3 * i / 2.4), (.42, .022, .07), .003) for i in range(1, 8)]; R.solid(lx - .25, lx + .25, 3.1, 3.7)
# freezer
C = (.22, .74, 1.26, 1.78)
for x0, x1, z, d in ((-4.7, 11.2, D - .50, .60), (4.6, 10.4, 8.35, .60), (-4.7, .8, 6.55, .55)):
    rack(x0, x1, z, d, C, True); n = round((x1 - x0) / 1.5)
    for i, y in enumerate(C): [fill(x0 + (x1 - x0) * j / n + .03, x0 + (x1 - x0) * (j + 1) / n - .02, z, d, y, y + .46, ['ice', 'ice', 'fish'] if i in (1, 2) else ['ice']) for j in range(n)]
for x in (-2.6, 7.4):                                       # evaporators under the ceiling, bearded with ice
    R.box((x, 2.78, 8.9 if x < 0 else 9.55), (2.2, .44, .50), 'paint', (.80, .83, .85), .012, None, 1); z = (8.9 if x < 0 else 9.55) - .255
    for k in (-1, 0, 1):
        R.lathe((x + k * .70, 2.78, z), (0, 0, -1), [(.20, 0), (.20, .02), (.185, .022), (.18, .004)], 'steel', n=24, caps=(False, False)); R.cyl((x + k * .70, 2.78, z + .004), (x + k * .70, 2.78, z - .002), .18, 'rubber', BLACK, n=24); R.cyl((x + k * .70, 2.78, z), (x + k * .70, 2.78, z - .03), .04, 'plastic', DARK, n=12); [R.b((x + k * .70 + math.cos(t) * .10, 2.78 + math.sin(t) * .10, z - .012), (.14, .05, .003), 'plastic', DARK, 0, rot(math.degrees(t), 'Z') @ rot(25, 'X')) for t in (j * 2 * pi / 5 for j in range(5))]; [R.pipe([(x + k * .70 + math.cos(t) * r, 2.78 + math.sin(t) * r, z - .028) for t in (j * pi / 8 for j in range(17))], .0022, 'steel', n=4) for r in (.05, .10, .15, .19)]
    for i in range(48): u = x + q.uniform(-1.05, 1.05); w = q.choice((z + .01, z + .49, z + .25)); l = q.uniform(.03, .26); R.cyl((u, 2.565, w), (u, 2.56 - l, w), q.uniform(.006, .017), 'ceramic', ICE, 6, 0, .001)
    snow(x, 3.002, z + .25, 2.1, .48, .05); R.pipe([(x + 1.1, 2.7, z + .3), (x + 1.4, 2.7, z + .3), (x + 1.4, H, z + .3)], .022, 'cloth', ICE, 8, .08)
for i in range(60):                                         # frost climbing in the corners and along the joints
    s = q.random(); a = q.uniform(.05, .17); x, z = (q.uniform(X0 + .1, X1 - .1), D - .16) if s < .6 else (X0 + .08 if s < .8 else X1 - .08, q.uniform(6.3, D - .2)); snow(x, .001, z, a * 3.4, a * 2.0, a * .28)
for i in range(26): x = q.uniform(X0 + .2, X1 - .2); [snow(x + q.uniform(-.2, .2), .0012, 7.35 + q.uniform(-.3, .3), q.uniform(.15, .5), q.uniform(.10, .3), .006) for _ in range(1)]
for i in range(6): R.lathe((-3.9 + i * .85, 2.38, 7.65), (0, 1, 0), [(.012, 0), (.012, .05)], 'steel', n=8); R.pipe([(-3.9 + i * .85, 2.42, 7.65), (-3.9 + i * .85, 2.22, 7.65), (-3.87 + i * .85, 2.17, 7.65), (-3.83 + i * .85, 2.21, 7.65)], .007, 'steel', n=6, bend=.02)
R.cyl((-4.4, 2.42, 7.65), (.8, 2.42, 7.65), .022, 'steel', n=12); [R.cyl((x, 2.42, 7.65), (x, H, 7.65), .012, 'steel', n=8) for x in (-4.2, -1.8, .6)]
for i in (0, 2, 3):                                         # sides of meat, wrapped
    x = -3.86 + i * .85; f = q.uniform(0, 6); R.loft([[(x + math.cos(t) * a * (1 + .08 * math.sin(3 * t + f)), y, 7.65 + math.sin(t) * a * .62 * (1 + .1 * math.cos(2 * t + f))) for t in (j * pi / 8 for j in range(16))] for y, a in ((2.20, .02), (2.12, .06), (1.95, .12), (1.65, .19), (1.35, .20), (1.10, .15), (1.0, .06), (.99, .01))], 'cloth', (.70, .42, .36)); [R.pipe([(x + math.cos(t) * a * 1.05, y, 7.65 + math.sin(t) * a * .67) for t in (j * pi / 6 for j in range(13))], .004, 'cloth', CREAM, 5) for y, a in ((1.9, .135), (1.65, .20), (1.4, .21), (1.2, .18))]; R.A['posts'].append([round(x, 2), 7.65, .20])
[(R.b((1.15 + i * .24, 1.80, ZP + .13), (.03, .05, .06), 'steel', WHITE, .002)) for i in (0, 1)] if False else None
for i, t in enumerate(((.62, .30, .05), (.62, .30, .05))):  # cold coats by the freezer door, dry side
    x = 1.15 - .0 - i * .0; break
for i in range(3): x = 6.5 + i * .55; z = ZP - .20; R.st((x, 1.86, ZP - .13), (.03, .05, .07), .003); R.loft([[(x + math.cos(t) * a, y, z + .02 + math.sin(t) * b) for t in (j * pi / 9 for j in range(18))] for y, a, b in ((1.86, .05, .03), (1.80, .10, .05), (1.72, .22, .07), (1.4, .23, .085), (1.0, .25, .09), (.98, .24, .08))], 'cloth', ((.62, .30, .05), (.10, .20, .34), (.62, .30, .05))[i]); [R.loft([[(x + e * (.20 + v * .05) + math.cos(t) * .055, 1.70 - v * .62, z + math.sin(t) * .055) for t in (j * pi / 5 for j in range(10))] for v in (0, .1, .5, .97, 1)], 'cloth', ((.62, .30, .05), (.10, .20, .34), (.62, .30, .05))[i]) for e in (-1, 1)]; R.b((x, 1.38, z - .068), (.012, .70, .006), 'steel', WHITE, .001); [R.b((x + e * .12, 1.2, z - .066), (.13, .14, .008), 'cloth', DARK, .003) for e in (-1, 1)]
R.solid(6.2, 7.9, ZP - .32, ZP)
R.sign('store', (-.95, 1.6, .025), (0, 0, 1), w=.42); R.sign('slip', (1.15, .98, ZP - .102), (0, 0, -1), w=.26); R.sign('stripes', (2.5, .0015, ZP - .3), (0, 1, 0), (0, 0, -1), 1.9); R.extinguisher(1.3, .03, (0, 0, 1)); R.intercom((1.65, 1.5, .025), (0, 0, 1)); R.beacon(0, 2.62, .16); R.beacon(2.5, 2.9, ZP + .3); R.vent((X0 + .024, 2.6, 3.4), (1, 0, 0), .9, .34)
for x, z, s_, w, t in ((0, 1.6, 'spot1', 1.3, 10), (5, 4.2, 'spot2', 1.1, 80), (2.5, 7.2, 'spot1', 1.5, 30), (8.5, 1.7, 'spot2', 1.2, 0)): R.sign(s_, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .0014, t)
R.A['wish'] += ['냉동고 -25℃', '문을 꼭 닫을 것', '먼저 들어온 것 먼저', '안에서 여는 손잡이']
R.A['views'] = [[(-.1, 1.66, .8), (4.5, 1.1, 5)], [(2.4, 1.66, 4.0), (2.2, 1.2, 9)], [(1.9, 1.62, 9.0), (8, 1.25, 10.6)], [(1.6, 1.6, 9.3), (-3.6, 1.5, 7.2)], [(3.4, 1.6, 1.75), (6.4, 1.1, .3)], [(.6, 1.6, 2.6), (-3.8, .8, 4.8)]]
R.done('pantry')
