"""The wash room of deck 5: navy tiles, brass, round mirrors, and one small round window, so that one sits among the stars."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deck5_kit import *
import deck5_kit as K
R = begin(55); RN = K.RN; A = R.A; X0, X1, Z1, H, CZ = -5.7, 5.7, 5.4, 2.5, 3.68; NAVY = (.10, .17, .34); CREAM = (1.0, .98, .93); LAM = (.13, .17, .25); DOOR = (.24, .105, .042); TH = .03
# shell: navy to the elbow, a brass line, cream above
WH = (Z1 - 1.0, Z1 - .28)                                # the window in the right hand wall, seen from the seat
WY = 1.28; WR = .27; WC = 4.62
for y0, y1, t in ((0, 1.2, NAVY), (1.2, H, CREAM)):
    R.wall((X0, 0), (X1, 0), y0, y1, 'walltile', t, [(-.5 - X0, .5 - X0, 0, 2.1)]); R.wall((X1, 0), (X1, Z1), y0, y1, 'walltile', t, [(WC - .4, WC + .4, WY - .4, WY + .4)]); R.wall((X1, Z1), (X0, Z1), y0, y1, 'walltile', t); R.wall((X0, Z1), (X0, 0), y0, y1, 'walltile', t)
for a, b, c, d in ((X0, 0, -.62, 0), (.62, 0, X1, 0), (X0, Z1, .9, Z1)): R.box(((a + c) / 2, 1.2, .006 if b == 0 else Z1 - .006), (c - a, .022, .016), 'steel', BRASS, .004)
R.box((X0 + .006, 1.2, Z1 / 2), (.016, .022, Z1), 'steel', BRASS, .004); R.box((X1 - .006, 1.2, CZ / 2), (.016, .022, CZ), 'steel', BRASS, .004)
R.deck(X0, X1, 0, Z1, 0, 'floortile', tint=(1.25, 1.35, 1.6)); R.deck(X0, X1, 0, Z1, H, 'panel', up=False); cove([(X0, 0), (X1, 0), (X1, Z1), (X0, Z1)], (-.62, .62), BRASS); doorway(CREAM); ribs((-2.9, .82), 0, Z1, H, (.05, .07, .11), .18)
for x0, x1, z in ((-5.2, -3.3, 2.3), (-2.4, -.4, 2.3), (1.5, 3.4, 1.9), (3.8, 5.3, 1.9)): R.lamp((x0, H - .006, z), (x1, H - .006, z), (0, -1, 0), .13)
for a, b, n in (((X0 + .1, .125, .042), (-3.05, .125, .042), (0, 0, 1)), ((-2.75, .125, .042), (-.75, .125, .042), (0, 0, 1)), ((1.0, .125, .042), (X1 - .1, .125, .042), (0, 0, 1)), ((X0 + .042, .125, .1), (X0 + .042, .125, Z1 - .1), (1, 0, 0)), ((1.0, 2.44, CZ - .024), (X1 - .05, 2.44, CZ - .024), (0, 0, -1))): redline(a, b, n)
pipes(X0 + .05, X1 - .05, [(.16, 2.36, .036, 'paint', GREENP), (.255, 2.375, .026, 'paint', REDP), (.33, 2.385, .014, 'steel', COPPER)], every=1.3)
for x, z in ((-3.0, 3.6), (2.0, 2.6)):
    R.lathe((x, 0, z), (0, 1, 0), [(.075, -.004), (.075, .0025), (.071, .0035), (.06, .0035)], 'steel', BRASS, 28); [R.box((x + math.cos(t) * .031, .003, z + math.sin(t) * .031), (.007, .0012, .05), 'rubber', BLACK, 0, rot=Matrix.Rotation(-t + pi / 2, 3, 'Y')) for t in [i * pi / 5 for i in range(10)]]

# ---------------------------------------- counter of dark wood along the back wall, bowls standing on it, a round mirror over each
BX = [-4.85, -3.72, -2.08, -.95 + .08]; CY = .80
with at(0, 0, Z1, 180):
    for x0, x1 in ((-.0 + .32, 5.55),):
        c, w = (x0 + x1) / 2, x1 - x0; R.box((c, CY - .03, .27), (w, .06, .54), 'paint', DOOR, .012, seg=3); [R.box((c, CY - .003, .06 + k * .095), (w - .01, .001, .002), 'rubber', BLACK, 0) for k in range(1, 5)]; R.box((c, CY + .04, .012), (w, .08, .024), 'paint', DOOR, .005); blk(x0, x1, 0, .54)
        for x in (x0 + .05, 1.52, 2.75 + .15, 4.28, x1 - .05): R.box((x, .38, .26), (.045, .74, .44), 'steel', BRASS, .006); R.box((x, .012, .26), (.08, .022, .48), 'steel', BRASS, .005)
        R.box((c, .20, .27), (w - .12, .022, .40), 'paint', DOOR, .005)
    for i, x in enumerate(-q for q in BX):
        with at(x, CY, .29):
            R.lathe((0, 0, 0), (0, 1, 0), [(.075, 0), (.10, .003), (.16, .055), (.198, .118), (.204, .134), (.199, .139), (.191, .134), (.180, .10), (.135, .045), (.07, .020), (.03, .016), (0, .016)], 'ceramic', n=52, caps=(True, False)); R.lathe((0, .016, 0), (0, 1, 0), [(.026, 0), (.028, .003), (.020, .005), (0, .0055)], 'steel', BRASS, 24, caps=(False, False))
            R.lathe((0, 0, -.225), (0, 1, 0), [(.028, 0), (.028, .005), (.018, .010), (.018, .06), (.0145, .065)], 'steel', BRASS, 26); R.pipe([(0, .06, -.225), (0, .30, -.225), (0, .30, -.06), (0, .24, -.055)], .0135, 'steel', BRASS, 18, .075, 10); R.lathe((0, .243, -.055), (0, -1, 0), [(.0135, 0), (.016, .003), (.016, .016), (.010, .018), (0, .014)], 'steel', BRASS, 18)
            for q in (-1, 1): R.lathe((q * .085, 0, -.215), (0, 1, 0), [(.022, 0), (.022, .004), (.012, .008), (.012, .035), (.016, .04), (.016, .052), (.012, .056)], 'steel', BRASS, 20); [R.cyl((q * .085, .046, -.215), (q * .085 + math.cos(t) * .034, .046, -.215 + math.sin(t) * .034), .0052, 'steel', BRASS, 8) for t in [k * pi / 2 + .5 for k in range(4)]]; R.cyl((q * .085, .056, -.215), (q * .085, .058, -.215), .009, 'ceramic', (.05, .15, .6) if q > 0 else (.7, .05, .03), 14)
            R.pipe([(0, -.06, 0), (0, -.32, 0), (0, -.32, -.285)], .018, 'steel', BRASS, 14, .05); R.lathe((0, -.28, 0), (0, 1, 0), [(.024, -.07), (.034, -.065), (.034, .03), (.028, .04), (.02, .045)], 'steel', BRASS, 22)
            for q in (-1, 1): R.pipe([(q * .085, -.06, -.215), (q * .085, -.24, -.23), (q * .11, -.30, -.28)], .005, 'steel', n=7, bend=.05)
        c = V((x, 1.52, .03)); R.piece = 'Mirror%d' % i; A['pieces'][R.piece] = [round(-x, 3), 1.52, round(Z1 - .03, 3)]; R.add([c + V((math.cos(t), math.sin(t), 0)) * .355 for t in (k * 2 * pi / 56 for k in range(56))], [list(range(56))], 'mirror', smooth=False); R.piece = ''
        torus((x, 1.52, .024), (0, 0, 1), .366, 0, 'steel', BRASS, 64, sq=(.016, .022)); torus((x, 1.52, .008), (0, 0, 1), .395, .009, 'lamp', WHITE, 64, 6); [bolt((x + math.cos(t) * .366, 1.52 + math.sin(t) * .366, .046), (0, 0, 1), .005, BRASS) for t in [k * pi / 6 for k in range(12)]]
        if i < 3: 
            with at((x + -BX[i + 1]) / 2 if i != 1 else x - .42, CY, .13): R.lathe((0, 0, 0), (0, 1, 0), [(.030, 0), (.034, .003), (.034, .105), (.030, .118), (.014, .126), (.014, .14)], 'plastic', ((.70, .32, .07), CREAM, (.10, .2, .4))[i], 22); R.cyl((0, .14, 0), (0, .158, 0), .017, 'plastic', DARK, 18); R.pipe([(0, .15, 0), (0, .19, 0), (0, .19, .045), (0, .182, .052)], .0045, 'steel', n=8, bend=.006)
    with at(2.9, CY, .30): folded((.95, .93, .88), .26, .20, 4); R.M = R.M @ Matrix.Translation((0, .048, 0)); folded(NAVY, .25, .19, 3)
    for x in (.9, 2.45, 3.3, 5.0):
        for k in range(4):
            with at(x + k * .10, .212 + .046, .27): R.lathe((0, 0, -.15), (0, 0, 1), [(.030, 0), (.043, .004), (.046, .016), (.046, .284), (.042, .296)] + [(r, h) for q in range(5) for r, h in ((.040 - q * .0075, .2985), (.036 - q * .0075, .2985), (.0345 - q * .0075, .295))] + [(.001, .297)], 'cloth', dim((.95, .93, .88) if (k + int(x)) % 3 else NAVY), 18)
    with at(4.62, .212, .27): R.box((0, .09, 0), (.36, .18, .28), 'cloth', (.36, .24, .12), .03); [R.box((0, .02 + k * .026, 0), (.368, .012, .288), 'cloth', (.26, .16, .07), .005) for k in range(7)]
# left wall: the sky over the ship's first harbour, brass studs on navy
SK = [(.5, .62), (.9, .88), (1.35, .78), (1.62, 1.02), (2.05, .92), (2.3, .55), (1.95, .40), (2.9, .95), (3.3, .70), (3.75, .86), (4.2, .60), (4.5, .92)]
with at(X0, 0, 0, 90):
    P = [V((-z, y + .02, .001)) for z, y in SK]
    for p in P: R.lathe(p, (0, 0, 1), [(.020, 0), (.020, .004), (.010, .010), (0, .011)], 'steel', BRASS, 14)
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 2), (7, 8), (8, 9), (9, 10), (9, 11)): d = (P[b] - P[a]).normalized() * .03; R.cyl(P[a] + d + V((0, 0, .002)), P[b] - d + V((0, 0, .002)), .0028, 'steel', BRASS, 6)
    for k in range(60): R.lathe((-RN.uniform(.15, 5.2), RN.uniform(.25, 1.14), 0), (0, 0, 1), [(.006, 0), (.004, .003), (0, .0035)], 'steel', BRASS, 7, caps=(False, False))
    R.box((-2.5, 1.78, .02), (1.8, .06, .04), 'paint', DOOR, .010)
    for k in range(5):
        z = -1.75 - k * .37; R.pipe([(z, 1.78, .04), (z, 1.775, .085), (z, 1.81, .095)], .006, 'steel', BRASS, 9, .014)
        if k in (0, 1, 3):
            t = ((.95, .93, .88), (.30, .42, .55), (.62, .30, .12))[k // 2 + (k == 1)]; n, m = 22, 12; ph = k * 1.7; G = [[(z + (i / n - .5) * .36 * (.05 + .95 * min(1, (j / m * 1.25) ** .62)), 1.775 - j / m * .7 * (1 + .03 * math.cos(i / n * 5 + ph)), .045 + math.cos((i / n - .5) * 21 + ph) * .02 * (.4 + j / m * .6) + .012 * math.cos((i / n - .5) * 9)) for i in range(n + 1)] for j in range(m + 1)]
            for off, fl in ((.007, 1), (0, -1)): R.add([(p[0], p[1], p[2] + off) for r in G for p in r], [[j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1][::fl] for j in range(m) for i in range(n)], 'cloth', t)

# ---------------------------------------- cabins; the wide one has the window
W = [.92, 2.18, 3.44, X1]
def D(w, z0, z1, y, n=40):
    P = []; m = z0 + (z1 - z0) * .42
    for i in range(n): t = i * 2 * pi / n; c, s = math.cos(t), math.sin(t); q = 2 / (2.4 if s > 0 else 4.); P.append((w * abs(c) ** q * (1 if c > 0 else -1), y, m + (z1 - m if s > 0 else m - z0) * abs(s) ** q * (1 if s > 0 else -1)))
    return P
def toilet(up):
    f = lambda L, m, t=WHITE, caps=(True, True): R.loft([D(*q)[::-1] for q in L], m, t, caps); SE = (.24, .105, .042)
    R.box((0, .55, .06), (.60, 1.10, .12), 'paint', LAM, .006); R.box((0, 1.112, .065), (.64, .03, .16), 'paint', DOOR, .006); R.M = R.M @ Matrix.Translation((0, 0, .12))
    f([(.09, 0, .13, .12), (.125, 0, .21, .14), (.150, 0, .33, .20), (.168, 0, .44, .28), (.180, 0, .515, .345), (.185, 0, .535, .385), (.185, 0, .537, .398), (.181, .004, .532, .405), (.150, .15, .500, .405), (.138, .165, .488, .400), (.130, .172, .478, .385), (.118, .178, .455, .34), (.092, .190, .405, .27), (.066, .205, .35, .215), (.045, .22, .31, .19)], 'ceramic'); f([(.099, .188, .417, .285), (.0985, .1885, .4165, .286)], 'water')
    f([(.184, .085, .538, .409), (.188, .083, .542, .414), (.188, .083, .542, .424), (.180, .09, .534, .430), (.130, .17, .475, .430), (.122, .178, .467, .424), (.122, .178, .467, .413)], 'paint', SE, (False, False)); [R.cyl((q * .075, .408, .055), (q * .075, .432, .055), .014, 'steel', BRASS, 14) for q in (-1, 1)]
    if up: R.loft([[(p[0], .455 + p[2] * .99, .018 + (.020 if k else 0) + p[2] * .06) for p in D(w, 0, .46, 0)] for k, w in ((0, .180), (0, .187), (1, .187), (1, .180))], 'paint', SE)
    else: f([(.182, .075, .54, .431), (.189, .072, .545, .436), (.189, .072, .545, .446), (.176, .085, .53, .454), (.10, .17, .45, .457)], 'paint', SE)
    R.box((0, .93, .004), (.22, .15, .012), 'steel', BRASS, .005); R.box((-.032, .93, .012), (.10, .095, .010), 'steel', BRASS, .004); R.box((.062, .93, .012), (.055, .095, .010), 'steel', BRASS, .004)
    R.lathe((-.26, 0, .10), (0, 1, 0), [(.045, 0), (.048, .004), (.044, .25), (.040, .255), (.014, .258)], 'steel', BRASS, 22); R.cyl((-.26, .25, .10), (-.26, .42, .10), .006, 'steel', n=8)
A['stalls'] = []
for i in range(3):
    x0, x1 = W[i], W[i + 1]; big = i == 2; xc = (x0 + x1) / 2; dw = .74; dc = xc if not big else x0 + .62; d0, d1 = dc - dw / 2, dc + dw / 2; tx = xc if not big else 4.62
    R.box((x0, H / 2, (CZ + Z1) / 2), (TH, H - .004, Z1 - CZ), 'paint', LAM, .003); R.block(x0, x0, CZ, Z1, .10)
    for a, b in ((x0, d0), (d1, x1)): R.box(((a + b) / 2, H / 2, CZ), (b - a - .004, H - .004, TH), 'paint', LAM, .003); R.block(a, b, CZ - .015, CZ + .015, .10)
    R.box((dc, (2.06 + H) / 2, CZ), (dw, H - 2.06, TH), 'paint', LAM, .003); [R.box((a, 1.03, CZ), (.016, 2.06, .042), 'steel', BRASS, .003) for a in (d0 + .006, d1 - .006)]; R.box((dc, 2.054, CZ), (dw, .016, .042), 'steel', BRASS, .003)
    R.lamp((xc - .42, H - .006, 4.5), (xc + .42, H - .006, 4.5), (0, -1, 0), .12 if not big else .07); R.sign('n%d' % (i + 1), (dc, 2.25, CZ - TH / 2), (0, 0, -1), w=.15, tint=BRASS)
    with at(tx, 0, Z1, 180): toilet(i == 0)
    R.block(tx - .2, tx + .2, Z1 - .62, Z1, .08); side = x0 + TH / 2
    with at(side, .74, 4.72 if not big else 4.2, 90):
        R.box((0, 0, .004), (.16, .06, .008), 'steel', BRASS, .003); R.pipe([(.07, 0, .006), (.07, 0, .065), (-.055, 0, .065)], .005, 'steel', BRASS, 8, .012); R.lathe((-.05, -.012, .065), (1, 0, 0), [(.020, .001), (.050, 0), (.052, .002), (.052, .098), (.050, .1), (.020, .099), (.020, .001)], 'cloth', (1.2, 1.2, 1.18), 26, caps=(False, False)); R.box((0, -.09, .117), (.1, .14, .001), 'cloth', (1.2, 1.2, 1.18), 0)
    with at(side, 1.62, 4.0, 90): R.cyl((0, 0, 0), (0, 0, .008), .018, 'steel', BRASS, 16); R.pipe([(0, 0, 0), (0, 0, .045), (0, .03, .055)], .005, 'steel', BRASS, 8, .012)
    R.piece = 'Stall%d' % i; A['pieces'][R.piece] = [round(d0 + .016, 3), 0, CZ]; lw = dw - .034; R.box((dc, 1.035, CZ), (lw, 2.02, .026), 'paint', DOOR, .003); hx = d1 - .085
    for y in (.30, 1.05, 1.80): R.cyl((d0 + .018, y - .04, CZ - .018), (d0 + .018, y + .04, CZ - .018), .009, 'steel', BRASS, 12)
    for q in (-1, 1): R.lathe((hx, 1.02, CZ + q * .013), (0, 0, q), [(.026, 0), (.026, .006), (.012, .009), (.010, .040)], 'steel', BRASS, 20); R.pipe([(hx, 1.02, CZ + q * .046), (hx - .115, 1.02, CZ + q * .046)], .0085, 'steel', BRASS, 12); [R.box((dc, y, CZ + q * .0135), (lw - .10, .012, .003), 'steel', BRASS, .001) for y in (.18, .95, 1.10, 1.90)]
    R.sign('free', (dc, 1.52, CZ - .013), (0, 0, -1), w=.11); R.piece = ''; A['stalls'].append([round(d0, 3), round(d1, 3), CZ, 0, round(tx, 3)]); A['moves'].append(dict(piece='Stall%d' % i, kind='swing', deg=99))
# the window: a steel plate in the wall, a deep reveal through the hull, the storm lid swung aside
with at(X1, WY, WC, -90):
    n = 64; sq = [];
    for k in range(n): t = k * 2 * pi / n; c, s = math.cos(t), math.sin(t); m = .41 / max(abs(c), abs(s)); sq.append((c * m, s * m, .004))
    ring = lambda r, z: [(math.cos(k * 2 * pi / n) * r, math.sin(k * 2 * pi / n) * r, z) for k in range(n)]
    R.loft([[(p[0], p[1], -.02) for p in sq], sq, ring(WR + .06, .004), ring(WR + .055, .022), ring(WR + .01, .022), ring(WR, .012), ring(WR, -.16), ring(WR - .03, -.17), ring(WR - .03, -.55), ring(WR + .05, -.62)], 'steel', (.75, .78, .84), (False, False))
    [bolt((math.cos(t) * (WR + .033), math.sin(t) * (WR + .033), .022), (0, 0, 1), .010, BRASS) for t in [k * pi / 8 for k in range(16)]]; torus((0, 0, -.17), (0, 0, 1), WR - .012, .008, 'rubber', WHITE, 56, 8); [bolt((x, y, .004), (0, 0, 1), .012) for x in (-.36, .36) for y in (-.36, 0, .36)]
    for q in (-1, 1): R.cyl((q * .10, .365, .028), (q * .10 + .07 * q, .365, .028), .014, 'steel', BRASS, 14)
    with at(0, .37, .03, 0, -38): R.lathe((0, .33, .0), (0, 0, 1), [(WR + .03, 0), (WR + .04, .005), (WR + .04, .022), (WR + .02, .03), (.10, .038), (0, .039)], 'paint', NAVY, 48); R.box((0, .02, .012), (.16, .08, .02), 'steel', BRASS, .005); [R.cyl((math.cos(t) * .2, .33 + math.sin(t) * .2, .03), (math.cos(t) * .2, .33 + math.sin(t) * .2, .043), .012, 'steel', BRASS, 12) for t in (.5, 1.57, 2.64, 3.7, 4.71, 5.7)]
    R.pipe([(-.22, .93, .30), (-.22, 1.17, .10)], .004, 'steel', n=6)
with at(X1, 0, WC - .75, -90): R.box((.0, .92, .07), (.42, .025, .14), 'paint', DOOR, .006); [R.box((q * .16, .87, .05), (.02, .09, .10), 'steel', BRASS, .004) for q in (-1, 1)]; R.M = R.M @ Matrix.Translation((-.08, .934, .07)); book(.03, .20, .11, (.05, .10, .20)); R.M = R.M @ Matrix.Translation((.17, 0, 0)); mug((.1, .2, .45), False)
R.floor(X0, X1, 0, CZ); R.floor(X0, X1, CZ - .3, Z1)          # up to the basins too, not only in the cabins

# ---------------------------------------- by the door: dryers, paper, bin, bench, screen, and a plant somebody waters
for x in (1.45, 1.95):
    with at(x, 1.18, 0): R.loft([[(sx * w, y, z) for sx, z in ((-1, 0), (-1, d - .02), (-.93, d - .004), (-.8, d), (.8, d), (.93, d - .004), (1, d - .02), (1, 0))] for y, w, d in ((-.16, .11, .10), (-.155, .125, .125), (0, .135, .16), (.12, .135, .165), (.155, .128, .15), (.165, .115, .12))], 'steel', BRASS); R.box((0, -.16, .085), (.15, .012, .045), 'rubber', BLACK, .003); R.cyl((0, .045, .16), (0, .045, .1665), .016, 'plastic', BLACK, 18); R.box((.07, .085, .1645), (.018, .006, .004), 'glow', r=0)
R.box((2.55, 1.30, .06), (.29, .36, .12), 'steel', BRASS, .010); R.sign('push', (2.55, 1.18, .12), (0, 0, 1)); R.box((2.55, 1.10, .06), (.2, .05, .03), 'cloth', (1.15, 1.12, 1.02), .004)
R.lathe((2.55, 0, .24), (0, 1, 0), [(.14, 0), (.15, .004), (.165, .55), (.17, .555), (.17, .575), (.155, .578), (.145, .55), (.13, .3), (0, .3)], 'steel', BRASS, 36, caps=(True, False)); [R.lathe((2.55 + RN.uniform(-.07, .07), .42 + k * .015, .24 + RN.uniform(-.07, .07)), (RN.random(), 1, RN.random()), [(.01, -.04), (.045, -.02), (.038, .0), (.048, .018), (.012, .04)], 'cloth', (1.15, 1.12, 1.02), 7) for k in range(6)]; post(2.55, .24, .17)
scr((3.95, 1.66, .045), (0, 0, 1), .9, .5, 'tac'); R.box((3.95, 2.12, .03), (.40, .12, .06), 'paint', DARK, .006); R.sign('alarm', (3.95, 2.12, .06), (0, 0, 1), w=.36); R.lathe((5.3, 2.26, .10), (0, -1, 0), [(.07, -.06), (.07, 0), (.055, .004)], 'paint', DARK, 22); R.lathe((5.3, 2.256, .10), (0, -1, 0), [(.048, 0), (.048, .05), (.036, .075), (0, .082)], 'red', n=20); A['beacons'].append([5.3, 2.16, .1])
with at(3.95, 0, .02): R.box((0, .43, .20), (1.5, .045, .36), 'paint', DOOR, .012); [R.box((q * .6, .21, .20), (.035, .40, .30), 'steel', BRASS, .005) for q in (-1, 1)]; blk(-.75, .75, 0, .38); R.M = R.M @ Matrix.Translation((.5, .4525, .2)); folded((.95, .93, .88), .28, .22, 4)
R.sign('wash', (-3.6, 1.62, 0), (0, 0, 1), w=.34)
with at(-1.35, 0, .30):
    R.lathe((0, 0, 0), (0, 1, 0), [(.15, 0), (.16, .006), (.20, .34), (.205, .36), (.19, .365), (.18, .33), (0, .32)], 'ceramic', NAVY, 36, caps=(True, False)); R.lathe((0, .322, 0), (0, 1, 0), [(.18, 0), (.1, .012), (0, .015)], 'cloth', (.06, .035, .02), 20, caps=(False, False)); post(0, 0, .2)
    for k in range(17):
        t = k * 2.4; L_ = .55 + .55 * RN.random(); d = V((math.cos(t), 0, math.sin(t))); s = V((-d.z, 0, d.x)); G = []
        for i in range(9): v = i / 8; c = V((0, .32, 0)) + d * (.04 + v * v * .30) + V((0, L_ * v * (1.25 - .55 * v), 0)); w = .038 * math.sin(pi * min(1, .12 + v * .88)) ** .7 + .001; G.append((c - s * w + V((0, .008, 0)), c, c + s * w + V((0, .008, 0))))
        P = [p for g in G for p in g]; F = [[i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3] for i in range(8) for j in range(2)]; R.add(P, F, 'plastic', dim((.05, .20, .06), RN.uniform(.7, 1.4))); R.add([p - V((0, .002, 0)) for p in P], [f[::-1] for f in F], 'plastic', (.04, .14, .05))
R.floor(-.5, .5, 0, .4); spots([('spot1', -2.0, 2.4, 1.0, 30), ('spot2', -4.1, 3.9, .9, 80), ('spot2', 2.2, 1.6, 1.0, 150)]); A['wish'] = ['5층 공용 화장실', '창 덮개: 전투 중 닫을 것', '별 보느라 오래 앉지 말 것 (뒷사람)']
A['views'] = [[(.3, 1.66, .6), (-4.2, .95, 5.2)], [(-5.1, 1.66, 3.9), (4.5, .9, 1.2)], [(-2.9, 1.6, 3.6), (-2.6, 1.15, 5.4)], [(4.35, 1.2, 4.2), (5.9, 1.27, 4.72)], [(3.7, 1.75, 3.85), (4.85, .55, 5.3)], [(-1.6, 1.6, 3.5), (-5.7, .95, 2.2)]]
bake(R, 'wc5', out(), eyes(X0 + .3, X1 - .3, .3, CZ - .3) + [(x, y, 4.2) for x in (1.5, 2.8, 4.0, 4.9) for y in (.6, 1.2, 1.7)])
