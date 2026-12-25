"""The operations room: a round table that draws the stars in the air, and a place for everyone who has to decide.   blender -b --factory-startup --python room_briefing.py -- ../game/godot/models"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_command_parts import *
R = Room(31); A = R.A; X0, X1, D, H = -8., 8., 11.4, 3.2; SLATE, PALE, GOLD = (.045, .07, .11), (.42, .46, .50), (.62, .42, .14); C = V((0, 0, 5.9)); G = random.Random(8)
shell(R, X0, X1, D, H, SLATE, PALE, GOLD, 'cloth', (.13, .16, .21), dh=2.1); reds(R, X0, X1, D)
for x in (-5.35, 5.35): rib(R, x, D, H, (.05, .055, .07), .2, GOLD)
beacon(R, 1.1, 3.1, .2); beacon(R, -5.0, 3.1, D - .2)
ring = lambda r, y, n=48, c=C: [(c.x + math.cos(t) * r, y, c.z + math.sin(t) * r) for t in (i * 2 * pi / n for i in range(n))]
def annulus(r0, r1, y0, y1, mat, tint, n=48, c=C):         # a solid ring
    P = [ring(r, y, n, c) for r, y in ((r0, y0), (r1, y0), (r1, y1), (r0, y1), (r0, y0))]; R.loft([p[::-1] for p in P][::-1], mat, tint, (False, False))
# floor: a dark inlay with a brass compass round the table
annulus(3.55, 3.62, .001, .006, 'steel', BRASS); annulus(1.0, 3.55, .001, .004, 'cloth', (.045, .06, .09)); [R.box((C.x + math.cos(t) * 3.35, .006, C.z + math.sin(t) * 3.35), (.26 if i % 4 == 0 else .12, .004, .025), 'steel', BRASS, 0, Matrix.Rotation(-t, 3, 'Y')) for i, t in enumerate(k * pi / 16 for k in range(32))]
# --- the table
R.loft([ring(r, y)[::-1] for r, y in ((.95, .0), (1.0, .02), (1.0, .10), (.86, .14), (.80, .20), (.80, .60), (.95, .68), (1.55, .74), (1.60, .755), (1.60, .80), (1.585, .815), (1.40, .815), (1.385, .80), (1.385, .76))], 'plastic', (.10, .105, .115), (True, False)); R.loft([ring(1.386, .758)[::-1], ring(1.20, .757)[::-1]], 'steel', (.35, .36, .38), (False, False)); R.loft([ring(1.20, .757)[::-1], ring(1.19, .764)[::-1], ring(.3, .764)[::-1]], 'ceramic', (.02, .03, .04), (False, False)); R.loft([ring(.3, .764)[::-1], ring(.29, .790)[::-1], ring(.20, .800)[::-1]], 'steel', (.5, .5, .5), (False, False)); R.lathe((C.x, .798, C.z), (0, 1, 0), [(.20, 0), (.19, .006), (0, .02)], 'glow', n=36, caps=(False, False))
annulus(1.555, 1.575, .8155, .818, 'steel', BRASS)
for i in range(48):
    t = (i + .5) * 2 * pi / 48; q = Matrix.Rotation(-t, 3, 'Y'); p = lambda r, y: (C.x + math.cos(t) * r, y, C.z + math.sin(t) * r); R.box(p(1.29, .760), (.12, .006, .015), 'glow' if i % 4 == 0 else 'steel', (.6, .6, .6), .001, q, 1); R.box(p(.825, .40), (.04, .36, .035), 'steel', (.35, .36, .4), .004, q, 1)
for i in range(10):                                        # places: small slates, papers, cups
    t = i * 2 * pi / 10 + pi / 10; yaw = math.degrees(-t) + 90; p = lambda r, y, o=0.: (C.x + math.cos(t) * r - math.sin(t) * o, y, C.z + math.sin(t) * r + math.cos(t) * o)
    R.box(p(1.49, .819), (.012, .006, .20), 'steel', BRASS, .002, Matrix.Rotation(-t, 3, 'Y'), 1); [R.cyl(p(1.49, .815, -.16 - k * .035), p(1.49, .823, -.16 - k * .035), .011, 'plastic', (ORANGE, IVORY, (.1, .35, .3))[k], n=12, e=.002) for k in range(3)]; c = p(2.12 + G.uniform(-.05, .28), 0, G.uniform(-.06, .06)); chair(R, c[0], c[2], math.degrees(math.atan2(C.x - c[0], C.z - c[2])) + G.uniform(-28, 28), (.10, .13, .19), high=i == 2 or i == 7)
    if i % 3 == 0: mug(R, *p(1.50, .816, .33), ((.7, .68, .6), (.12, .2, .3), (.5, .2, .08))[i // 3 % 3])
    if i % 2: folder(R, *p(1.47, .816, .28), yaw, ((.38, .28, .14), NAVY, (.30, .05, .03))[i % 3], .010)
# above it: the ship's way through the stars. Rods of light too thin to see make the points hang in the air
R.piece = 'Holo'; A['pieces']['Holo'] = [C.x, .8, C.z]; S_ = [(G.uniform(.1, 1.12), G.uniform(0, 2 * pi), G.uniform(.18, 1.02)) for _ in range(90)]; P_ = [V((C.x + math.cos(a) * r, .8 + y, C.z + math.sin(a) * r)) for r, a, y in S_]
for i, p in enumerate(P_): r = .005 + .010 * G.random() ** 3; R.lathe(p - V((0, r, 0)), (0, 1, 0), [(0, 0), (r * .8, r * .45), (r, r), (r * .8, r * 1.55), (0, 2 * r)], 'glow', n=8, caps=(False, False))
for i in range(0, 90, 6): R.cyl((P_[i].x, .775, P_[i].z), P_[i], .0008, 'glow', n=4, e=.0002)
W = sorted(P_[:9], key=lambda p: p.x)
for a, b in zip(W, W[1:]): [R.cyl(a.lerp(b, k / 14), a.lerp(b, (k + .55) / 14), .0025, 'glow', n=5, e=.0005) for k in range(14)]
for r, y in ((1.12, .80 + .02), (.80, .80 + .02), (.48, .80 + .02), (.26, 1.42)): R.pipe([*ring(r, y, 48), ring(r, y, 48)[0]], .0016, 'glow', n=4, bend=.002, k=1)
R.lathe((C.x, 1.32, C.z), (0, 1, 0), [(0, 0)] + [(.10 * math.sin(i * pi / 12), .10 - .10 * math.cos(i * pi / 12)) for i in range(1, 12)] + [(0, .20)], 'glow', n=22, caps=(False, False)); R.piece = ''; A['moves'].append('Holo: 탁자 가운데 세로축으로 천천히 돎'); A['posts'].append([C.x, C.z, 1.6])
# the eye over the table, and a ring of lamps
annulus(1.75, 2.05, H - .16, H - .02, 'paint', (.05, .055, .07)); [R.lamp((C.x + math.cos(t - .19) * 1.90, H - .165, C.z + math.sin(t - .19) * 1.90), (C.x + math.cos(t + .19) * 1.90, H - .165, C.z + math.sin(t + .19) * 1.90), (0, -1, 0), .12, frame=False) for t in (i * pi / 4 for i in range(8))]; annulus(1.60, 1.62, H - .19, H - .02, 'steel', BRASS)
R.lathe((C.x, H, C.z), (0, -1, 0), [(.42, 0), (.42, .10), (.36, .14), (.22, .18), (.20, .34), (.16, .36), (.10, .35), (.07, .30)], 'plastic', (.10, .105, .115), 36); R.lathe((C.x, H - .305, C.z), (0, -1, 0), [(.07, 0), (.05, .02), (0, .028)], 'glow', n=20, caps=(False, False)); [R.cyl((C.x + math.cos(t) * .30, H - .14, C.z + math.sin(t) * .30), (C.x + math.cos(t) * .27, H - .20, C.z + math.sin(t) * .27), .035, 'steel', n=16) for t in (i * pi / 3 for i in range(6))]
for i in range(4): t = i * pi / 2 + .4; cable(R, (C.x + math.cos(t) * .4, H - .05, C.z + math.sin(t) * .4), (C.x + math.cos(t) * 1.62, H - .05, C.z + math.sin(t) * 1.62), .06, .010)
for x in (-6.7, 6.7): [R.lamp((x, H - .006, a), (x, H - .006, b), (0, -1, 0), .16) for a, b in ((.9, 3.5), (4.4, 7.0), (7.9, 10.5))]
for a, b in ((-4.6, -1.6), (1.6, 4.6)): [R.lamp((a, H - .006, z), (b, H - .006, z), (0, -1, 0), .12) for z in (1.3, 10.2)]
# --- the far wall: one great picture in three parts, a step and a lectern before it
R.box((0, .09, D - .75), (7.6, .18, 1.5), 'paint', SLATE, .01); R.box((0, .184, D - .75), (7.5, .012, 1.44), 'rubber', WHITE, .003); R.box((0, .165, D - 1.503), (7.6, .03, .012), 'steel', BRASS, .003); A['floors'].append([-3.8, 3.8, D - 1.5, D, .19, .19]); R.lamp((-3.6, .10, D - 1.507), (3.6, .10, D - 1.507), (0, 0, -1), .02, 'glow', False)
R.M = at(0, 0, D, 180); R.box((0, 1.86, .05), (7.7, 1.86, .07), 'paint', DARK, .012); [scr(R, (x, 1.86, .115), (0, 0, 1), 2.42, 1.62, k, seed=i) for i, (x, k) in enumerate(((-2.52, 'sys'), (0, 'tac'), (2.52, 'eye')))]; R.box((0, 2.88, .10), (7.7, .10, .20), 'steel', r=.01); [R.cyl((x, 2.83, .14), (x, 2.78, .16), .035, 'plastic', DARK, n=16) for x in (-3, -1, 1, 3)]
with Put(R, 2.6, .19, 1.15, 0):
    R.loft([[(a * w, y, z + b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d, z in ((0, .26, .20, 0), (.05, .26, .20, 0), (.07, .17, .12, 0), (.95, .21, .15, 0), (1.0, .29, .22, 0))], 'paint', WOOD); R.box((0, 1.04, 0), (.64, .03, .48), 'paint', WOOD2, .006, Matrix.Rotation(-.22, 3, 'X')); paper(R, -.08, 1.058, -.0, 0, 1) if False else None; R.box((0, 1.058, .0), (.21, .002, .29), 'cloth', (1.1, 1.08, 1.0), 0, Matrix.Rotation(-.22, 3, 'X')); R.pipe([(.24, 1.02, .16), (.24, 1.22, .15), (.10, 1.33, -.02)], .004, 'steel', n=8, bend=.06); R.lathe((.10, 1.33, -.02), (-.5, .2, -.6), [(.012, 0), (.014, .01), (.014, .04), (.008, .05)], 'rubber', WHITE, 14); R.cyl((0, .62, .125), (0, .62, .135), .075, 'steel', BRASS, n=30); block(R, -.3, .3, -.24, .24)
R.M = Matrix.Identity(4)
# --- west: benches in two tiers for those who listen; east: sideboard, chart drawers, status boards
R.box((-7.2, .15, 5.7), (1.5, .30, 6.0), 'paint', SLATE, .012); R.box((-7.2, .302, 5.7), (1.46, .01, 5.96), 'cloth', (.13, .16, .21), .002); R.box((-6.455, .28, 5.7), (.012, .03, 6.0), 'steel', BRASS, .003); A['floors'].append([-7.95, -6.45, 2.7, 8.7, .31, .31])
R.box((-6.32, .08, 2.98), (.26, .16, .5), 'paint', SLATE, .008); A['floors'].append([-6.46, -6.18, 2.73, 3.23, .16, .16])
for k in range(8):
    z = 3.55 + k * .62
    with Put(R, -7.45, .31, z, 90):
        [R.box((q * .27, .28, .0), (.035, .56, .40), 'steel', (.4, .4, .42), .008) for q in (-1, 1)]; R.box((0, .44, .06), (.50, .09, .44), 'plastic', (.10, .13, .19), .03, seg=3) if k not in (2, 5) else R.box((0, .62, -.09), (.50, .42, .09), 'plastic', (.10, .13, .19), .03, Matrix.Rotation(-.1, 3, 'X'), 3); R.box((0, .80, -.20), (.50, .62, .08), 'plastic', (.10, .13, .19), .03, Matrix.Rotation(-.16, 3, 'X'), 3); R.box((.27, .58, .03), (.05, .03, .34), 'rubber', WHITE, .010); R.cyl((0, 1.0, -.182), (0, 1.0, -.176), .018, 'steel', BRASS, n=14)
        if k in (1, 6): folder(R, .02, .487, .06, 12)
R.block(-7.95, -7.1, 3.2, 8.2)
R.block(-3.85, 3.85, 11.15, 11.4)          # not nose to glass with the big screens
R.M = at(X0, 0, 5.7, 90); [R.box((x, 1.75, .045), (1.5, .85, .035), 'cloth', (.10, .15, .22), .012) for x in (-2.4, -.8, .8, 2.4)]
for i in range(4):                                         # emblems of the ships sailed with
    x = -2.4 + i * 1.6; R.lathe((x, 1.80, .062), (0, 0, 1), [(.21, 0), (.22, .006), (.20, .014), (.185, .008), (0, .008)], 'steel', BRASS, 36); k = 3 + i; R.add([(x + math.sin(t) * r, 1.80 + math.cos(t) * r, .078) for t, r in ((j * pi / k, .15 if j % 2 == 0 else .06) for j in range(2 * k))] + [(x, 1.80, .088)], [[(j + 1) % (2 * k), j, 2 * k] for j in range(2 * k)], 'paint', ((.5, .08, .04), (.08, .2, .35), (.5, .35, .08), (.08, .25, .15))[i]); R.box((x, 1.47, .066), (.30, .05, .006), 'steel', BRASS, .002)
R.M = at(X1, 0, 3.2, -90)
R.box((0, .43, .29), (3.0, .82, .54), 'paint', WOOD, .008); R.box((0, .855, .295), (3.06, .035, .58), 'stone', r=.006)
for i in range(6): x = -1.25 + i * .5; R.box((x, .45, .566), (.47, .72, .016), 'paint', WOOD2, .005); R.cyl((x + (.18 if i % 2 == 0 else -.18), .60, .58), (x + (.18 if i % 2 == 0 else -.18), .74, .58), .006, 'steel', BRASS, n=8)
R.box((-1.0, 1.06, .28), (.36, .38, .36), 'steel', r=.02); R.box((-1.0, 1.10, .465), (.26, .10, .012), 'plastic', BLACK, .004); R.box((-1.0, 1.125, .472), (.12, .03, .002), 'glow', r=0); R.box((-1.0, .905, .47), (.24, .025, .14), 'rubber', WHITE, .004); [R.cyl((-1.0 + q * .05, 1.03, .49), (-1.0 + q * .05, .995, .49), .010, 'steel', n=10) for q in (-1, 1)]; [mug(R, -.62 + (i % 4) * .095, .873, .20 + (i // 4) * .11, ((.7, .68, .6), (.12, .2, .3))[i % 2], False) for i in range(8)]; mug(R, -1.0, .918, .48, (.7, .68, .6))
R.lathe((.15, .873, .26), (0, 1, 0), [(.07, 0), (.075, .01), (.07, .20), (.045, .25), (.03, .26), (.034, .29)], 'steel', n=28); R.lathe((.55, .873, .30), (0, 1, 0), [(.07, 0), (.10, .015), (.14, .05), (.137, .052), (.095, .02), (0, .015)], 'ceramic', (.6, .6, .55), 30); [R.lathe((.55 + a, .90 + (.045 if i == 4 else 0), .30 + b), (0, 1, 0), [(.006, .002), (.03, .012), (.037, .035), (.03, .06), (.008, .064)], 'plastic', ((.55, .08, .04), (.45, .42, .06), (.55, .08, .04), (.5, .3, .05), (.50, .12, .05))[i], 16) for i, (a, b) in enumerate(((-.045, -.03), (.045, -.03), (-.04, .045), (.045, .045), (0, .0)))]
paper(R, 1.05, .873, .30, 12, 4); folder(R, 1.3, .873, .28, -8, NAVY, .02); block(R, -1.53, 1.53, 0, .6); [scr(R, (x, 1.78, .06), (0, 0, 1), 1.2, .70, k) for x, k in ((-.75, 'pwr'), (.75, 'log'))]
R.M = at(X1, 0, 7.6, -90)                                  # flat drawers of charts, one left open; models of the enemy above
R.box((0, .46, .38), (2.0, .90, .72), 'paint', (.16, .18, .21), .008)
for i in range(16):
    x = -.5 + (i // 8) * 1.0; y = .10 + (i % 8) * .103; o = .28 if i == 13 else 0; R.box((x, y + .005, .748 + o), (.96, .096, .018), 'paint', (.20, .23, .27), .003, seg=1); R.box((x, y + .02, .760 + o), (.16, .02, .012), 'steel', BRASS, .004, seg=1); R.box((x - .32, y + .012, .7585 + o), (.14, .035, .002), 'cloth', IVORY, 0)
    if o: R.box((x, y - .03, .748 + o / 2), (.92, .012, o), 'steel', r=0); [R.box((x + G.uniform(-.02, .02), y - .02 + k * .002, .748 + o / 2 - .02), (.86, .0012, o * .9), 'cloth', (1.0, .95, .8), 0) for k in range(4)]
R.box((0, .925, .38), (2.04, .03, .76), 'paint', WOOD, .006); block(R, -1.02, 1.02, 0, .78)
for i, (x, L) in enumerate(((-.7, .42), (0, .56), (.68, .34))): R.box((x, .95, .38), (L * .7, .02, .10), 'paint', WOOD2, .004); R.cyl((x, .955, .38), (x, 1.06, .38), .004, 'steel', BRASS, n=8); R.loft([[(x + L * u, 1.09 + math.cos(t) * r * .7 * L, .38 + math.sin(t) * r * L) for t in (j * pi / 5 for j in range(10))] for u, r in ((-.5, .06), (-.42, .10), (-.1, .11 + .03 * i), (.2, .06), (.45, .03), (.5, .006))], 'paint', ((.45, .08, .05), (.32, .33, .36), (.12, .25, .4))[i]); [R.box((x - L * .15, 1.09, .38 + q * L * .14), (L * .3, .006, L * .16), 'paint', (.2, .2, .22), .002, seg=1) for q in (-1, 1)]
scr(R, (0, 1.80, .06), (0, 0, 1), 1.7, .85, 'tac'); R.M = Matrix.Identity(4)
R.box((-3.2, 1.65, .035), (3.4, 1.0, .02), 'plastic', (.85, .86, .86), .005); R.box((-3.2, 1.14, .06), (3.4, .02, .07), 'steel', r=.004); [pen(R, -4.1 + i * .2, 1.15, .065, 5, (NAVY, (.5, .04, .03), (.04, .25, .12), BLACK)[i % 4]) for i in range(7)]          # a board someone wrote on
def squig(x, y, w, s_): g = random.Random(s_); line(R, [(x + w * k / 24, y + g.uniform(-.012, .016), .0465) for k in range(25)], (0, 0, 1), .004, 'plastic', NAVY)
for i in range(5): squig(-4.7, 2.0 - i * .10, G.uniform(.5, 1.1), i)
line(R, [(-3.1 + math.cos(t) * .28, 1.65 + math.sin(t) * .20, .0465) for t in (k * pi / 16 for k in range(33))], (0, 0, 1), .005, 'plastic', NAVY); line(R, [(-3.6, 1.35, .0466), (-3.2, 1.62, .0466), (-2.5, 1.80, .0466), (-1.9, 1.95, .0466)], (0, 0, 1), .007, 'plastic', (.55, .04, .03)); [line(R, [(-2.02, 2.0, .0466), (-1.88, 1.96, .0466), (-1.98, 1.86, .0466)], (0, 0, 1), .007, 'plastic', (.55, .04, .03))]
for x in (2.2, 3.9): R.box((x, 1.72, .04), (1.45, .9, .03), 'cloth', (.10, .15, .22), .010); vent(R, (x, 2.7, .026), .8, .26)
handset(R, .98, 1.5, .024) if False else handset(R, 1.12, 1.5, .024); ext(R, 1.35, .13, (0, 1)); tray(R, (-7.75, 2.86, .3), (-7.75, 2.86, 11.1), .24, 8, 3); duct(R, (7.7, 2.86, .1), (7.7, 2.86, 11.3), .13)
A['views'] = [[(0, 1.66, .5), (0, 1.05, 6.5)], [(3.6, 1.66, 2.0), (-2.5, .9, 7.6)], [(-3.2, 1.7, 9.2), (3.5, .9, 3.5)], [(1.9, 1.5, 3.6), (-.2, 1.1, 6.2)], [(4.3, 1.6, 5.4), (8.0, 1.0, 5.2)], [(-3.8, 1.6, 7.8), (-8.0, 1.0, 4.2)]]
A['wish'] = ['작전 회의실', '회의 중']; bake(R, 'briefing', out(), eyes(X0, X1, D, H, 22))
