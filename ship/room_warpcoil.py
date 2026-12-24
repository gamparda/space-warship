"""Warp coil hall, deck 1: three copper rings on one line, and in their throat a place where the room itself bends.   See room_run.sh"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_drive_parts import *
R = Room(31); X0, X1, Z1, H = -11.4, 11.4, 11.2, 4.5; NAVY, PALE, VIO, BONE = (.055, .06, .13), (.46, .46, .56), (.30, .12, .52), (.84, .82, .76); CY, CZ_, RR = 2.10, 6.3, 1.42; AX = (1, 0, 0)
PIT = (-6.6, 6.6, 5.2, 7.4, .55); shell(R, X0, X1, Z1, H, 1.4, 2.2, NAVY, PALE, VIO, frames=(-7.6, -2.6, 2.6, 7.6), fc=(.05, .05, .10), pits=[PIT], leaf=(.12, .12, .24), ceil=(.6, .6, .72))
XS = (-4.2, 0., 4.2)
def coil(x, big):
    c = V((x, CY, CZ_)); w = .46 if big else .36; r = RR * (1.12 if big else 1.)
    ring(R, c, AX, tube(r, .20, 20), 'steel', (.32, .33, .38), n=96)
    for i in range(36):                                  # flat copper wound round the core
        t = i * 10. + 2; ring(R, c, AX, [(r + math.cos(q) * .262, math.sin(q) * .262 * w / .36) for q in (k * pi / 9 for k in range(18))], 'steel', tuple(k * RN.uniform(.86, 1.08) for k in COPPER), t, t + 6.4, 3)
        ring(R, c, AX, [(r + math.cos(q) * .222, math.sin(q) * .222 * w / .36) for q in (k * pi / 6 for k in range(12))], 'plastic', (.10, .05, .03), t + 6.4, t + 10, 2)
    for i in range(12):                                  # white clamps hold it off the cage
        t = math.radians(i * 30 + 15); d = V((0, math.cos(t), math.sin(t))); u = V((0, -math.sin(t), math.cos(t))); f = Matrix((AX, d, V(AX).cross(d))).transposed(); o = c + d * r
        for s in (-1, 1): R.box(o + V((s * (w / 2 + .115), 0, 0)), (.05, .62, .12), 'ceramic', BONE, .014, f); R.lathe(o + V((s * (w / 2 + .14), 0, 0)), (s, 0, 0), [(.028, 0), (.028, .02), (.015, .022), (.015, .05)], 'steel', n=6)
        R.box(o + d * .29, (w + .28, .05, .12), 'ceramic', BONE, .014, f); R.box(o - d * .29, (w + .28, .05, .12), 'ceramic', BONE, .014, f)
    for s in (-1, 1): ring(R, c + V((s * (w / 2 + .17), 0, 0)), AX, rr(r + .24, r + .33, -.02, .02, .006), 'paint', VIO, n=96); bolts(R, c + V((s * (w / 2 + .19), 0, 0)), (s, 0, 0), r + .285, 24, .016, .018, 7.5)
    ring(R, c, AX, rr(r - .325, r - .305, -.012, .012, .003), 'glow', n=96); ring(R, c, AX, rr(r - .322, r - .30, -.05, .05, .006), 'steel', n=96)
    for q in (-1, 1):                                    # cradle: two cast feet standing in the pit
        solid(R, [[(x + k, y, CZ_ + q * z) for y, z in ((-.55, .62), (-.55, 1.02), (.30, 1.36), (.95, 1.62 if big else 1.50), (.95, 1.42 if big else 1.30), (.42, .96), (.10, .62))] for k in (-w / 2 - .20, w / 2 + .20)], 'paint', (.11, .115, .16)); R.box((x, -.50, CZ_ + q * .84), (w + .7, .10, .62), 'paint', (.11, .115, .16), .012); [R.lathe((x + k * (w / 2 + .27), -.45, CZ_ + q * (.84 + j * .22)), (0, 1, 0), [(.034, 0), (.034, .028), (.018, .03), (.018, .075)], 'steel', n=6) for k in (-1, 1) for j in (-1, 1)]
    # feed: ribbed insulators and copper bars up to the ceiling
    for q in (-1, 1):
        p = V((x + q * .15, CY + r + .30, CZ_)); top = H - .02; z = [(.05, 0)]; y = .02
        while p.y + y < top - .1: z += [(.05, y), (.10, y + .018), (.10, y + .026), (.05, y + .036)]; y += .052
        R.lathe(p, (0, 1, 0), z + [(.05, top - p.y)], 'ceramic', (.42, .16, .07), 24); R.lathe(p, (0, 1, 0), [(.075, -.03), (.08, 0), (.08, .02), (.05, .03)], 'steel', COPPER, 24)
for x in XS: coil(x, x == 0)
# ---- what is bent: a skin of mirror pinched through the rings, with threads of light on it
def prof(x): return .16 + .50 * math.exp(-((abs(x) - 2.1) / .95) ** 2) + .09 * math.cos(x * 9.0) * math.exp(-(x / 4.6) ** 2)
R.piece = 'Bend'; R.A['pieces']['Bend'] = [0, CY, CZ_]; n = 128; R.lathe((-5.6, CY, CZ_), AX, [(max(.012, prof(-5.6 + 11.2 * i / n) * (1 - abs(2 * i / n - 1) ** 6)), 11.2 * i / n) for i in range(n + 1)], 'mirror', (1, 1, 1), 48)
for k in range(5):
    P = []
    for i in range(91): x = -5.1 + 10.2 * i / 90; t = x * (1.1 + k * .13) + k * 1.257; r = prof(x) * (1 - abs(x / 5.6) ** 6) + .035 + .02 * math.sin(x * 5 + k); P.append((x, CY + math.cos(t) * r, CZ_ + math.sin(t) * r))
    R.pipe(P, .0055, 'glow', n=5, bend=.01, k=1)
R.piece = ''; R.A['moves'] = [dict(piece='Bend', about=[0, CY, CZ_], axis=[1, 0, 0], how='turns slowly, swells while folding space; meant for a refracting shader'), dict(piece='Crank', axis=[0, 0, 1], how='overload: turned 3 times'), dict(piece='Cover', axis=[1, 0, 0], how='glass lid over the overload switch, 0 to 100 degrees')]
# end horns that close the line
for s in (-1, 1):
    c = V((s * 6.05, CY, CZ_)); R.lathe(c, (s, 0, 0), [(.92, -.55), (.98, -.55), (.62, -.12), (.44, .10), (.40, .60), (.40, .75), (.30, .78), (0, .78)], 'steel', (.8, .8, .9), 64, caps=(False, False)); R.lathe(c, (s, 0, 0), [(.06, .20), (.30, .05), (.55, -.16), (.915, -.55)][::-1], 'steel', COPPER, 64, caps=(False, False)); ring(R, c + V((s * -.55, 0, 0)), AX, tube(.955, .035, 12), 'steel', n=72); bolts(R, c + V((s * .60, 0, 0)), (s, 0, 0), .345, 12, .018, .02) if False else flange(R, c + V((s * .30, 0, 0)), (s, 0, 0), .42, .03, 16)
    R.lathe(c + V((s * -.02, 0, 0)), (-s, 0, 0), [(.07, -.2), (.09, 0), (.05, .30), (.012, .52)], 'glow', n=20, caps=(False, False)); solid(R, [[(s * x, y, CZ_ + z) for x, z in ((6.0, -.34), (6.75, -.34), (6.75, .34), (6.0, .34))] for y in (-.0, CY - .36)], 'paint', (.11, .115, .16)); R.box((s * 6.38, .03, CZ_), (1.0, .06, .95), 'paint', (.08, .08, .12), .01)
    line(R, [(s * 6.84, CY, CZ_), (s * 8.4, CY, CZ_), (s * 8.4, CY, 9.9), (s * 8.4, 1.7, 9.9)], .10, 'steel', (.75, .76, .85), .3); [ring(R, (s * 8.4, CY, 7.2 + i * .3), (0, 0, 1), rr(.10, .125, -.02, .02, .004), 'steel', n=28) for i in range(8)]
R.block(-7.0, 7.0, 5.1, 7.5)
# ---- bars in the pit: the way the current takes
for i, z in enumerate((-.34, -.12, .10, .32)):
    R.box((0, -.32, CZ_ + z), (12.6, .16, .022), 'steel', COPPER, .003)
    for x in [-5.9 + k * 1.18 for k in range(11)]: R.box((x, -.45, CZ_ + z), (.10, .12, .06), 'ceramic', BONE, .008)
for x in (-6.2, -2.1, 2.1, 6.2): R.box((x, -.2, CZ_), (.05, .02, .9), 'plastic', (.5, .06, .03), .003)
rail(R, [(-7.1, 0, 7.75), (-7.1, 0, 4.9), (-1.6, 0, 4.9)], tint=(.62, .60, .72)); rail(R, [(7.1, 0, 7.75), (7.1, 0, 4.9), (1.6, 0, 4.9)], tint=(.62, .60, .72)); rail(R, [(-7.1, 0, 7.75), (7.1, 0, 7.75)], tint=(.62, .60, .72)); R.pipe([(-1.58, .9, 4.9), (-.7, .72, 4.9), (0, .67, 4.9), (.7, .72, 4.9), (1.58, .9, 4.9)], .012, 'plastic', YEL, n=8, bend=.4)
# ---- capacitor columns on the rear wall
for i in range(10):
    x = -10.2 + i * .98 if i < 5 else 10.2 - (i - 5) * .98; z = 10.55; R.box((x, .10, z), (.80, .20, .86), 'paint', (.05, .05, .10), .012); R.lathe((x, .20, z), (0, 1, 0), [(.33, 0), (.36, .02), (.36, 1.55), (.33, 1.60), (.20, 1.62), (.12, 1.64)], 'paint', PALE, 40); [ring(R, (x, y, z), (0, 1, 0), rr(.36, .378, -.03, .03, .004), 'steel', n=40) for y in (.42, 1.02, 1.62)]; R.lathe((x, 1.84, z), (0, 1, 0), [(.07, 0)] + [q for k in range(7) for q in ((.07, .03 + k * .05), (.125, .045 + k * .05), (.125, .053 + k * .05), (.07, .07 + k * .05))] + [(.06, .40), (.06, .46)], 'ceramic', (.42, .16, .07), 22); R.lathe((x, 2.28, z), (0, 1, 0), [(.10, 0), (.10, .03), (.04, .032), (.04, .09)], 'steel', COPPER, 18); R.box((x, 1.12, z - .372), (.16, .24, .012), 'plastic', (.75, .55, .05), .003); solid(R, [[(x + a, 1.12 + b, z - .379 - e) for a, b in ((.02, .09), (-.045, -.01), (-.005, -.01), (-.02, -.09), (.045, .02), (.005, .02))] for e in (0, .002)], 'plastic', BLACK); R.box((x, .72, z - .372), (.10, .035, .014), 'glow', r=0); R.box((x, 1.12, z - .366), (.20, .28, .006), 'steel', r=.001)
for s in (-1, 1): R.box((s * 8.24, 2.40, 10.55), (4.7, .10, .026), 'steel', COPPER, .004); R.box((s * 8.24, 2.40, 10.47), (4.7, .10, .026), 'steel', COPPER, .004); R.block(s * 8.24 - 2.4, s * 8.24 + 2.4, 10.1, Z1)
cabinet(R, (-3.4, 0, Z1 - .04), (0, 0, -1), 1.1, 2.1, .45, (.13, .13, .26), 0, 5); cabinet(R, (3.4, 0, Z1 - .04), (0, 0, -1), 1.1, 2.1, .45, (.13, .13, .26), 2, 6); R.block(-4.0, -2.8, 10.6, Z1); R.block(2.8, 4.0, 10.6, Z1)
R.screen((0, 2.0, Z1 - .09), (0, 0, -1), 2.4, 1.35, 'pwr'); R.box((0, 2.0, Z1 - .05), (2.7, 1.6, .04), 'paint', (.05, .05, .10), .01)
# ---- the overload: a post by itself under a glass lid
ox, oz = 0, 3.55; R.box((ox, .52, oz), (.62, 1.04, .46), 'paint', RED, .02); R.box((ox, .03, oz), (.80, .06, .62), 'paint', (.08, .08, .12), .01); R.box((ox, 1.05, oz), (.68, .04, .52), 'steel', r=.008); panel_screws(R, (ox, .5, oz - .23), .56, .84, (0, 0, -1), .04, .010); R.sign('stripes', (ox, .92, oz - .231), (0, 0, -1), w=.6); R.sign('stripes', (ox, .14, oz - .231), (0, 0, -1), w=.6)
ring(R, (ox - .14, 1.08, oz), (0, 1, 0), rr(.085, .105, -.01, .03, .004), 'steel', n=32); R.piece = 'Crank'; R.A['pieces']['Crank'] = [ox - .14, 1.09, oz]; R.cyl((ox - .14, 1.07, oz), (ox - .14, 1.17, oz), .03, 'steel', n=20); R.box((ox - .07, 1.165, oz), (.20, .018, .036), 'steel', r=.005); R.cyl((ox + .015, 1.17, oz), (ox + .015, 1.27, oz), .017, 'plastic', BLACK, 16); R.piece = ''
for k in range(3): R.lathe((ox + .20, 1.07, oz - .14 + k * .14), (0, 1, 0), [(.036, 0), (.036, .012), (.024, .014), (.022, .03), (0, .034)], 'red' if k == 0 else 'plastic', (.7, .5, .05), 18, caps=(True, False))
R.piece = 'Cover'; R.A['pieces']['Cover'] = [ox, 1.07, oz + .24]; r_ = Matrix.Rotation(1.15, 3, 'X'); o = V((ox, 1.08, oz + .24)); [R.box(o + V((q * .31, 0, 0)) + r_ @ V((0, .0, -.24)), (.016, .03, .48), 'steel', r=.003, rot=r_) for q in (-1, 1)]; [R.box(o + r_ @ V((0, 0, k)), (.63, .03, .016), 'steel', r=.003, rot=r_) for k in (-.008, -.472)]; R.box(o + r_ @ V((0, 0, -.24)), (.60, .006, .45), 'mirror', (.5, .5, .55), 0, r_); R.piece = ''; R.block(ox - .4, ox + .4, oz - .31, oz + .31)
R.sign('note1', (ox + .22, .72, oz - .2305), (0, 0, -1), turn=-6)
for x, kd, sd in ((-4.0, 'pwr', 7), (4.0, 'sys', 8)): at, m = desk(R, (x, 0, 3.3), (0, 0, -1), 2.2, (.13, .13, .26), sd, kind=kd); R.block(x - 1.15, x + 1.15, 2.95, 3.65); stool(R, (x + .25, 0, 2.35), (.3, .3, .34)); R.A['posts'].append([x + .25, 2.35, .2]); mug(R, tuple(m(.95 if x < 0 else -.95, .30)), (.28, .16, .42) if x < 0 else BONE, .4)
# ---- side walls: coolant and a rack of spare winding
overhead(R, X0 + .05, X1 - .05, .55, H - .52, H, ((.10, .22, .42), (.30, .12, .52), DARK), rs=(.07, .05, .03, .025))
for i, z in enumerate((2.2, 3.0, 3.8)): y = .75; R.lathe((X0 + .06, 1.3, z), (1, 0, 0), [(.06, 0), (.06, .10), (.30, .102), (.30, .115), (.10, .12)] + [(.10, .34), (.30, .345), (.30, .36), (.06, .362), (.06, .40)], 'plastic', (.10, .10, .12), 36); R.lathe((X0 + .06, 1.3, z), (1, 0, 0), [(.10, .122)] + [(.235 + (.012 if k % 2 else 0), .125 + k * .0135) for k in range(16)] + [(.10, .338)], 'steel', COPPER if i != 1 else (.8, .8, .85), 40)
R.box((X0 + .05, 1.3, 3.0), (.05, .16, 2.4), 'steel', r=.005); R.block(X0, X0 + .5, 1.8, 4.2); toolbox(R, (X0 + .45, 0, 4.9), 75, (.30, .12, .52)); wrench(R, (X0 + .95, .001, 4.7), 40, .36); R.A['posts'].append([X0 + .45, 4.9, .25])
for i, z in enumerate((2.0, 2.45, 2.9)): line(R, [(X1 - .16, 0, z), (X1 - .16, H, z)], .055, 'paint', ((.10, .22, .42), (.30, .12, .52), (.10, .22, .42))[i]); valve(R, (X1 - .16, 1.25, z), (0, 1, 0), (-1, 0, 0), .055, (.05, .2, .5)); gauge(R, (X1 - .245, 1.85, z), (-1, 0, 0), .06, .3 + i * .2); R.box((X1 - .2, 1.85, z), (.06, .03, .03), 'steel', r=.004); [R.box((X1 - .1, y, z), (.16, .03, .15), 'steel', r=.004) for y in (.5, 2.4, 3.6)]
R.block(X1 - .4, X1, 1.8, 3.1); cables(R, [(X1 - .10, .4, 4.2), (X1 - .10, .4, 6.4), (X1 - .10, 2.9, 6.4), (X1 - .10, 2.9, 9.8)], 9, .014); [R.box((X1 - .1, y, z), (.12, .03 if z != 5.2 else .12, .12 if z != 5.2 else .03), 'steel', r=.003) for y, z in ((1.2, 6.4), (2.2, 6.4), (.4, 5.2))]
for x in (-9.3, 9.3): R.box((x, .004, 6.2), (2.6, .008, 3.0), 'steel', (.42, .42, .5), .002); [R.cyl((x + q * 1.24, .007, 6.2 + k * 1.44), (x + q * 1.24, .011, 6.2 + k * 1.44), .012, 'steel', n=8) for q in (-1, 1) for k in (-1, 0, 1)]
extinguisher(R, (1.4, .55, .04), (0, 0, 1)); R.sign('stripes', (0, 2.42, .05), (0, 0, 1), w=1.5); R.sign('alarm', (-2.0, 2.2, .046), (0, 0, 1), w=.5); R.sign('id', (1.4, 1.65, .044), (0, 0, 1), w=.34)
for n_, x, z, w, t in (('spot1', -2.0, 2.6, 1.5, 30), ('spot2', 2.6, 1.6, 1.4, 80), ('spot1', -9.4, 9.3, 1.6, 190), ('spot2', 9.0, 3.9, 1.5, 20), ('spot1', 1.2, 9.1, 1.6, 110)): R.sign(n_, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .0095 if abs(x) > 8 else .0025, t)
beacon(R, (-5.1, H - .02, 1.6)); beacon(R, (5.1, H - .02, 9.4))
lights(R, [(x - 1.3, z, x + 1.3, z) for z in (2.4, 9.0) for x in (-9.5, -5.1, 0, 5.1, 9.5)] + [(x, 5.2, x, 7.4) for x in (-10.0, 10.0)], H, .26); [R.lamp((x - 1.1, -.42, 7.36), (x + 1.1, -.42, 7.36), (0, .3, -1), .06) for x in (-2.1, 2.1)]
R.A['wish'] = ['워프 코일실', '비상 과부하: 함장 명령으로만', '고전압', '코일 1 / 2 / 3', '공간 왜곡: 금속 물건 반입 금지', '냉각수']
R.A['views'] = [[[0, 1.7, .5], [0, 1.75, 6]], [[-8.6, 1.7, 2.0], [.5, 1.7, 6.6]], [[8.6, 1.8, 9.4], [0, 1.6, 6.0]], [[-1.2, 1.66, 2.3], [.3, 1.0, 3.7]], [[-1.9, 1.7, 4.3], [-4.9, 1.9, 6.5]], [[9.2, 1.7, 4.8], [11.4, 1.5, 2.2]]]
bake(R, 'warpcoil', OUT, eyes_of(X0 + .5, X1 - .5, .4, 4.7) + eyes_of(X0 + .5, X1 - .5, 7.9, 10, 16) + eyes_of(X0 + .5, -7.2, 4.8, 8, 5) + eyes_of(7.2, X1 - .5, 4.8, 8, 5, 7))
