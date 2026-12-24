"""The mess on deck 4: long tables, a counter with the day's food, trays that slide when the ship is hit."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_life import *
R = Life(11); q = R.q; X0, X1, D, H = -8.5, 14.5, 11.4, 3.3; TEAL = (.10, .27, .26)
R.shell(X0, X1, D, H, TEAL, CREAM, (.72, .34, .06), floor='floortile', ftint=(1.9, 1.75, 1.55), ribt=(.17, .20, .20), rib=4.7)
for z in (3.1, 7.0, 10.0 - .2):
    for i in range(5): c = X0 + 23 / 5 * (i + .5); R.lamp((c - 1.5, H - .02, z), (c + 1.5, H - .02, z), (0, -1, 0), .2)
R.duct((X0 + .1, H - .42, 1.0), (X1 - .1, H - .42, 1.0)); R.tray_run((X0 + .1, H - .36, 1.65), (X1 - .1, H - .36, 1.65)); [R.run((X0 + .05, H - .30, z), (X1 - .05, H - .30, z), r, 'paint', t) for z, r, t in ((5.0, .045, (.10, .30, .17)), (5.15, .03, (.50, .09, .05)), (8.6, .035, (.55, .55, .52)))]
def table(cx, cz, n=4):
    """fixed table with stools on arms"""
    L = n * .62 + .2; R.put(cx, 0, cz); R.box((0, .735, 0), (L, .035, .84), 'plastic', (.86, .80, .66), .016, None, 2); R.b((0, .712, 0), (L - .06, .016, .78), 'steel'); R.st((0, .10, 0), (L - .5, .06, .10), .01)
    for x in (-L / 2 + .45, L / 2 - .45):
        R.st((x, .40, 0), (.10, .62, .16), .012); R.st((x, .012, 0), (.26, .024, .36), .005); [R.screw((x + a * .10, .024, b * .15), (0, 1, 0), .012) for a in (-1, 1) for b in (-1, 1)]
    for i in range(n):
        for k in (-1, 1):
            x = (i - (n - 1) / 2) * .62; a = q.choice((0, 0, 0, .10, -.08)); R.pipe([(x, .13, k * .04), (x, .13, k * .62), (x + a, .13, k * (.66 + abs(a))), (x + a, .43, k * (.66 + abs(a)))], .022, 'steel', n=7, bend=.08, k=3); R.lathe((x + a, .42, k * (.66 + abs(a))), (0, 1, 0), [(.10, 0), (.155, .006), (.165, .02), (.165, .036), (.15, .054), (.10, .062), (.002, .062)], 'plastic', (.62, .22, .04) if (i + (k > 0)) % 5 else TEAL, 14)
    R.box((0, .775, 0), (.26, .045, .13), 'steel', WHITE, .006, None, 1); [R.bottle((x, .797, z), t, h, .02, c) for x, z, t, h, c in ((-.09, .02, (.50, .05, .02), .16, (.1, .1, .1)), (-.04, -.02, (.10, .04, .02), .17, (.6, .05, .03)), (.0, .03, (.7, .55, .1), .15, (.6, .5, .1)))]; R.cyl((.075, .797, 0), (.075, .90, 0), .032, 'steel', n=16); [R.cyl((.075 + math.cos(t) * .018, .82, math.sin(t) * .018), (.075 + math.cos(t) * .03, 1.0 + .01 * (i % 3), math.sin(t) * .03), .0026, 'steel', n=5) for i, t in enumerate([j * .9 for j in range(7)])]
    R.off(); R.solid(cx - L / 2, cx + L / 2, cz - .42, cz + .42); R.solid(cx - L / 2, cx + L / 2, cz - .80, cz + .80)
T = [(x, z) for z in (3.25, 5.75) for x in (3.2, 6.7, 10.2)] + [(-5.4, 4.2)]
for x, z in T: table(x, z, 5 if x > 0 else 4)
for i, (x, z) in enumerate(T):                               # who has eaten here
    n = 5 if x > 0 else 4
    for j in range(n):
        for k in (-1, 1):
            u = q.random(); px = x + (j - (n - 1) / 2) * .62 - .05; pz = z + k * .235
            if u < .34: R.piece = 'Tray%d' % len([m for m in R.A['moves'] if 'Tray' in m['piece']]); R.A['pieces'][R.piece] = [round(px, 3), .7525, round(pz, 3)]; R.A['moves'].append(dict(piece=R.piece, how='fall', when='hit')); R.put(px, .7525, pz, (0 if k > 0 else 180) + q.uniform(-7, 7)); R.meal(u < .10); R.off(); R.piece = ''; R.cup((px - .20 * k, .7525, pz - k * .19), q.choice((WHITE, (.35, .55, .62), (.62, .30, .12))))
            elif u < .46: R.cup((px + .1, .7525, pz), q.choice((WHITE, (.35, .55, .62), (.8, .6, .2))), u < .4)
            elif u < .52: R.book((px + .06, .7525, pz), (.15, .02, .21), q.choice(((.08, .2, .4), (.5, .1, .06))), q.uniform(-30, 30)); R.cup((px - .1, .7525, pz + .05))
# the counter along the far wall
CX0, CX1, CZ0 = 1.0, 11.8, D - 1.55; R.b(((CX0 + CX1) / 2, .45, CZ0 + .40), (CX1 - CX0, .86, .72), 'paint', TEAL, .01); R.box(((CX0 + CX1) / 2, .90, CZ0 + .40), (CX1 - CX0 + .06, .04, .84), 'steel', WHITE, .01, None, 2); R.b(((CX0 + CX1) / 2, .05, CZ0 + .42), (CX1 - CX0 - .02, .10, .70), 'rubber', WHITE, 0)
for x in np.arange(CX0 + .6, CX1, 1.2): R.st((x, .47, CZ0 + .036), (.012, .74, .012), .002); R.b((x + .6 if x + .6 < CX1 else x, .5, CZ0 + .035), (.9, .55, .012), 'paint', (.72, .34, .06) if int(x / 1.2) % 3 == 1 else CREAM, .004)
for z in (-.10, -.18, -.26): R.cyl((CX0 + .05, .84, CZ0 + z), (CX1 - .05, .84, CZ0 + z), .014, 'steel', n=12)
for x in np.arange(CX0 + .2, CX1, 1.5): R.st((x, .818, CZ0 - .13), (.03, .016, .34), .003); R.st((x, .74, CZ0 + .02), (.03, .17, .03), .003)
FOOD = [((.95, .94, .88), 40, .02), ((.58, .07, .03), 60, .03), ((.10, .28, .06), 60, .026), ((.38, .19, .08), 46, .034), ((.75, .45, .08), 50, .028), ((.55, .30, .10), 40, .036), ((.70, .62, .30), 60, .02), ((.45, .06, .02), 0, 0)]
for i in range(8):
    x = CX0 + 1.5 + i * 1.0; z = CZ0 + .42
    R.b((x, .921, z), (.60, .004, .46), 'rubber', BLACK, 0); [R.st((x + a * .29, .925, z), (.05, .014, .50), .004) for a in (-1, 1)]; [R.st((x, .925, z + a * .225), (.60, .014, .05), .004) for a in (-1, 1)]
    t, n, sz = FOOD[i]; R.b((x, .924, z), (.52, .006, .40), 'plastic', t, .002)
    if n: [R.b((x + q.uniform(-.24, .24), .935 + q.uniform(0, .02), z + q.uniform(-.18, .18)), (sz * 1.7, sz, sz * 1.3), 'cloth' if i in (0, 6) else 'plastic', tuple(c * q.uniform(.7, 1.15) for c in t), sz * .3, rot(q.uniform(0, 180)) @ rot(q.uniform(-25, 25), 'X')) for _ in range(n)]
    h = V((x + .12, .955, z - .02)); R.lathe(h, (.2, 1, -.1), [(.03, 0), (.042, .02), (.039, .02), (.02, .006)], 'steel', n=16); R.pipe([h + V((.03, .01, 0)), h + V((.12, .10, .14)), h + V((.16, .14, .27))], .006, 'steel', n=8)
    if i == 3: R.b((x, .99, z + .3), (.12, .003, .16), 'cloth', WHITE, 0, rot(-60, 'X'))
# hood over it: warm lamps, and the frame of the guard
R.box(((CX0 + CX1) / 2, 1.52, CZ0 + .32), (CX1 - CX0 - 1.2, .05, .50), 'steel', WHITE, .01, None, 2); R.lamp((CX0 + .9, 1.49, CZ0 + .36), (CX1 - .9, 1.49, CZ0 + .36), (0, -1, 0), .10)
for x in np.arange(CX0 + .7, CX1 - .4, 1.92): R.pipe([(x, .92, CZ0 + .72), (x, 1.50, CZ0 + .72), (x, 1.50, CZ0 + .34)], .016, 'steel', n=12, bend=.06); R.pipe([(x, 1.50, CZ0 + .10), (x, 1.36, CZ0 + .02), (x, 1.16, CZ0 + .02)], .009, 'steel', n=8, bend=.04)
R.b(((CX0 + CX1) / 2, 1.16, CZ0 + .02), (CX1 - CX0 - 1.3, .012, .008), 'ceramic', (.35, .6, .55), .002)      # the edge of its glass
R.solid(CX0, CX1, CZ0 - .28, D)
# behind it: pass-through to the galley, shelves of bowls
R.b((7.6, 1.62, D - .03), (3.2, 1.0, .05), 'rubber', BLACK, 0); [R.st((x, 1.62, D - .06), (.05, 1.08, .10), .004) for x in (6.0, 9.2)]; [R.st((7.6, y, D - .06), (3.25, .05, .10), .004) for y in (1.1, 2.14)]; [R.st((7.6, 1.62 + .06 + i * .055, D - .055), (3.12, .046, .014), .003) for i in range(8)]; R.st((7.6, 1.10, D - .17), (3.2, .03, .30), .006)
for x0 in (2.4, 9.65):
    for y in (1.35, 1.75): R.st((x0 + 1.0, y, D - .19), (2.2, .025, .32), .004); [R.st((x0 + 1. + a * .9, y - .07, D - .14), (.025, .12, .2), .003) for a in (-1, 1)]; [[R.bowl((x0 + .1 + k * .19, y + .014 + j * .022, D - .19), .075, .05, WHITE if k % 3 else (.35, .55, .62)) for j in range(3 + (k * 7) % 3)] for k in range(10) if q.random() < .85]
for x, j in ((CX0 + .28, 14), (CX0 + .28, 0)):
    for i in range(j): R.st((x + q.uniform(-.004, .004), .925 + i * .012, CZ0 + .40 + q.uniform(-.004, .004)), (.42, .008, .31), .002)
for i in range(4): R.cyl((CX1 - .45 + (i % 2) * .16, .92, CZ0 + .3 + (i // 2) * .18), (CX1 - .45 + (i % 2) * .16, 1.05, CZ0 + .3 + (i // 2) * .18), .06, 'steel', n=16); [R.cyl((CX1 - .45 + (i % 2) * .16 + math.cos(t) * .03, .95, CZ0 + .3 + (i // 2) * .18 + math.sin(t) * .03), (CX1 - .45 + (i % 2) * .16 + math.cos(t) * .045, 1.13, CZ0 + .3 + (i // 2) * .18 + math.sin(t) * .045), .003, 'steel', n=5) for t in range(6)]
# coffee, tea and water beside the door
bx = -6.6; R.b((bx, .44, .42), (2.9, .84, .60), 'paint', CREAM, .008); R.box((bx, .88, .42), (2.96, .04, .68), 'stone', WHITE, .008, None, 2); R.solid(bx - 1.48, bx + 1.48, 0, .76); [R.b((bx - .96 + i * .96, .45, .726), (.90, .74, .014), 'paint', TEAL, .005) for i in range(3)]; [R.st((bx - .96 + i * .96, .74, .742), (.24, .018, .022), .004) for i in range(3)]
for k, x in enumerate((bx - 1.05, bx - .45)):
    R.box((x, 1.18, .40), (.46, .56, .46), 'steel', WHITE, .02, None, 2); R.b((x, 1.34, .634), (.36, .16, .010), 'plastic', BLACK, .004); R.b((x - .06, 1.35, .640), (.16, .08, .002), 'glow', r=0); [R.lathe((x + .09 + j * .04, 1.35, .638), (0, 0, 1), [(.012, 0), (.012, .008), (.009, .010)], 'steel', n=10) for j in range(3)]; R.b((x, 1.06, .60), (.30, .20, .08), 'rubber', BLACK, .004); [R.lathe((x + a * .06, 1.17, .66), (0, -1, 0), [(.014, 0), (.014, .04), (.008, .045)], 'steel', n=10) for a in (-1, 1)]; R.st((x, .915, .68), (.30, .025, .14), .004); R.cup((x + .06, .928, .67), WHITE, k == 0)
R.lathe((bx + .15, .90, .40), (0, 1, 0), [(.15, 0), (.16, .01), (.16, .40), (.14, .43), (.03, .46), (.03, .49)], 'steel', n=26); R.cyl((bx + .15, .97, .56), (bx + .15, .97, .62), .012, 'steel', n=10); R.st((bx + .15, 1.0, .61), (.012, .05, .012), .002)
for i in range(4):
    for j in range(5): R.lathe((bx + .52 + i * .085, .901 + j * .028, .36), (0, 1, 0), [(.028, 0), (.037, .085), (.035, .085)], 'cloth', WHITE, 12)
for i in range(6): R.cup((bx + .98 + (i % 3) * .10, .90, .32 + (i // 3) * .12), [(.62, .30, .12), WHITE, (.35, .55, .62)][i % 3], False)
R.plugged((bx - .75, 1.15 + .4, .03), (0, 0, 1), (bx - .75, 1.0, .12))
# drinks fridge, tray return, bins
fx = X0 + .45
for i, z in enumerate((7.4, 8.4)):
    R.b((fx, 1.0, z), (.74, 2.0, .94), 'paint', (.12, .13, .14), .012); R.b((fx + .372, 1.04, z), (.008, 1.6, .80), 'rubber', BLACK, 0); R.lamp((fx + .378, 1.86, z - .38), (fx + .378, 1.86, z + .38), (1, -.5, 0), .03, frame=False)
    for y in (.40, .78, 1.16, 1.54): R.st((fx + .42, y, z), (.12, .012, .80), .002); [R.bottle((fx + .43, y + .006, z - .34 + k * .085), [(.62, .10, .03), (.10, .35, .15), (.75, .5, .06), (.7, .72, .72)][(int(y * 10) + k // 3) % 4], .20 if y < 1.5 else .15, .030) for k in range(9) if q.random() < .86]
    [R.st((fx + .49, 1.04, z + a * .43), (.05, 1.70, .05), .006) for a in (-1, 1)]; [R.st((fx + .49, y, z), (.05, .05, .90), .006) for y in (.20, 1.90)]; R.pipe([(fx + .515, .8, z + .36), (fx + .56, .8, z + .36), (fx + .56, 1.3, z + .36), (fx + .515, 1.3, z + .36)], .011, 'steel', n=10, bend=.03); R.b((fx + .51, 1.94, z), (.01, .06, .7), 'glow', r=0)
R.solid(X0, fx + .55, 6.9, 8.9)
tx = X1 - .55                                               # rack for used trays, on wheels
for z in (3.2, 4.0):
    [R.st((tx + a * .24, .90, z + b_ * .30), (.03, 1.64, .03), .004) for a in (-1, 1) for b_ in (-1, 1)]; [R.st((tx, y, z), (.50, .025, .62), .004) for y in (.10, 1.71)]; [R.wheel((tx + a * .24, .045, z + b_ * .28)) for a in (-1, 1) for b_ in (-1, 1)]
    for i in range(12):
        y = .22 + i * .12; [R.st((tx, y, z + a * .29), (.48, .012, .025), .002) for a in (-1, 1)]
        if q.random() < .7: R.put(tx, y + .008, z, 90 + q.uniform(-3, 3)); (R.meal(True) if i in (8, 10) else R.st((0, .006, 0), (.5, .012, .36), .004)); R.off()
R.solid(tx - .28, X1, 2.85, 4.35); [R.bin_(X1 - .35, z, t) for z, t in ((5.2, (.10, .30, .16)), (5.75, (.45, .30, .05)), (6.3, (.16, .20, .26)))]
# signs of life on the walls
R.screen((-2.3, 1.95, D - .06), (0, 0, -1), 2.0, 1.12, 'log'); R.screen((X1 - .06, 2.2, 8.0), (-1, 0, 0), 1.5, .84, 'tac'); R.sign('alarm', (X1 - .025, 2.75, 8.0), (-1, 0, 0)); R.sign('wash', (-3.6, 1.55, .025), (0, 0, 1), w=.36); R.sign('deck', (4.5, 2.45, .025), (0, 0, 1), w=1.5); None
R.b((3.4, 1.60, .035), (1.7, .95, .03), 'cloth', (.42, .27, .14), .004); [R.b((3.4 + a * .87, 1.6, .04), (.04, 1.03, .045), 'paint', WOOD2, .006) for a in (-1, 1)]; [R.b((3.4, 1.6 + a * .495, .04), (1.78, .04, .045), 'paint', WOOD2, .006) for a in (-1, 1)]
for i in range(17): x, y = 3.4 - .72 + (i % 6) * .28 + q.uniform(-.04, .04), 1.95 - (i // 6) * .30 + q.uniform(-.04, .04); a = q.uniform(-9, 9); n = q.choice(('note1', 'note2', 'note3', None, None)); (R.sign(n, (x, y, .052), (0, 0, 1), turn=a, w=.15) if n else (R.b((x, y, .052), (.17, .13, .002), 'cloth', WHITE, 0, rot(a, 'Z')), R.b((x, y + .008, .0535), (.15, .095, .001), 'plastic', tuple(q.uniform(.08, .5) for _ in range(3)), 0, rot(a, 'Z')))); R.lathe((x, y + .05, .053), (0, 0, 1), [(.006, 0), (.006, .006), (.003, .009)], 'plastic', (.7, .1, .05), 8)
R.extinguisher(1.35, .03, (0, 0, 1)); R.intercom((1.9, 1.5, .025), (0, 0, 1)); R.beacon(.0, 2.62, .16); [R.vent((x, 2.75, D - .024), (0, 0, -1), .9, .34) for x in (-6, 9.5)]; [R.socket((x, .35, .025), (0, 0, 1)) for x in (2.2, 7, 11)]
for x, z, s_, w, t in ((0, 1.2, 'spot1', 1.4, 10), (5, 4.5, 'spot2', 1.0, 80), (8.5, 7.6, 'spot1', 1.4, 30), (-3, 7, 'spot2', 1.2, 0), (2.4, 8.8, 'spot1', 1.1, 200), (12.6, 6.6, 'spot2', 1.1, 130)): R.sign(s_, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .0012, t)
# potted green in the corner, a child of the greenhouse
for px, pz in ((X0 + .5, 1.6), (X0 + .55, 10.6)):
    R.lathe((px, 0, pz), (0, 1, 0), [(.17, 0), (.18, .01), (.24, .42), (.25, .43), (.22, .43), (.21, .38), (.002, .38)], 'ceramic', (.55, .25, .12), 22); R.solid(px - .25, px + .25, pz - .25, pz + .25)
    for i in range(26):
        a = i * 2.4; l = .35 + .5 * q.random(); up = .5 + .6 * (1 - i / 26); o = V((px, .38, pz)); d = V((math.cos(a), 0, math.sin(a))); P = [o + d * l * t * .8 + V((0, up * (t * 1.7 - t * t * 1.0), 0)) for t in (0, .3, .6, .8, 1)]; w = d.cross(V((0, 1, 0))); W = (.004, .02, .05, .035, .002); vs = [p + w * k * e for p, k in zip(P, W) for e in (-1, 1)]; fs = [[j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2] for j in range(4)]; g = (.07 + .05 * q.random(), .24 + .1 * q.random(), .05); R.add(vs, fs, 'plastic', g); R.add([v - V((0, .0015, 0)) for v in vs], [f[::-1] for f in fs], 'plastic', g)
R.b((-2.2, .735, 8.0), (.9, .03, .9), 'plastic', (.86, .80, .66), .014); R.lathe((-2.2, 0, 8.0), (0, 1, 0), [(.26, 0), (.26, .012), (.05, .03), (.045, .72)], 'steel', n=20); R.solid(-2.65, -1.75, 7.55, 8.45); [R.put(-2.2 + dx, .75, 8.0 + dz, a) and (R.b((0, .001, 0), (.063, .0012, .088), 'cloth', WHITE, 0), R.b((0, .0018, 0), (.05, .0004, .07), 'plastic', (.5, .07, .05) if i % 2 else (.07, .12, .3), 0)) for i, (dx, dz, a) in enumerate([(q.uniform(-.3, .3), q.uniform(-.3, .3), q.uniform(0, 180)) for _ in range(16)])]; R.off()
for a in (20, 140, 260):
    c = V((-2.2 + math.cos(math.radians(a)) * .85, 0, 8.0 - math.sin(math.radians(a)) * .85)); R.put(c.x, 0, c.z, a + 90 + q.uniform(-15, 15)); R.b((0, .45, 0), (.42, .035, .42), 'plastic', TEAL, .014); R.b((0, .74, .20), (.42, .28, .025), 'plastic', TEAL, .010, rot(8, 'X')); [R.pipe([(e * .19, .0, -.19), (e * .18, .435, -.17), (e * .18, .435, .19), (e * .18, .86, .215)], .012, 'steel', n=9, bend=.04) for e in (-1, 1)]; [R.cyl((e * .19, 0, .20), (e * .18, .43, .16), .012, 'steel', n=9) for e in (-1, 1)]; R.off(); R.A['posts'].append([round(c.x, 2), round(c.z, 2), .22])
R.cup((-2.5, .75, 7.75)); R.cup((-1.9, .75, 8.25), (.62, .30, .12))
for z in (6.55,):
    for x in np.arange(-6.2, -1.2, 1.25): [R.b((x + a * .6, .62, z), (.05, 1.24, .34), 'paint', WOOD, .006) for a in (-1, 1)]; [R.b((x, y, z), (1.18, .03, .33), 'paint', WOOD, .004) for y in (.10, .50, .88, 1.22)]; R.b((x, .62, z), (1.18, 1.2, .012), 'paint', WOOD2, 0)
    for x in np.arange(-6.2, -1.2, 1.25):
        for y in (.116, .516, .896):
            for sd in (-1, 1):
                u = -.52
                while u < .3 + q.random() * .3: w = q.uniform(.018, .045); h = q.uniform(.18, .27) if y < .8 else q.uniform(.16, .26); c = q.choice(((.08, .18, .35), (.45, .09, .05), (.12, .28, .14), (.55, .42, .2), (.2, .2, .22), CREAM)); R.b((x + u + w / 2, y + h / 2, z + sd * .085), (w - .002, h, .13), 'cloth', c, 0); u += w
R.solid(-6.85, -.55, 6.36, 6.74)
R.A['wish'] += ['오늘의 식단', '식판 반납', '잔반 · 재활용 · 일반', '경보 때 식탁을 붙잡으시오']
R.A['views'] = [[(-.2, 1.66, .6), (6.5, 1.0, 8)], [(12.9, 1.66, 9.0), (0, .9, 4)], [(5.4, 1.62, 8.6), (6.9, .95, 11.2)], [(4.2, 1.45, 4.3), (3.0, .75, 3.2)], [(-4.6, 1.6, 2.4), (-7.0, .95, .2)], [(-4.2, 1.6, 6.2), (-8.3, 1.0, 9)]]
R.done('mess')
