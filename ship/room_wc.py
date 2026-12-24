"""The wash room of deck 3 and the passage from the corridor to it.   blender -b --factory-startup --python room_wc.py -- ../game/godot/models   (LM=1024 SPP=32 for a rough light map)"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_kit import *
R = Room(5); RN = random.Random(4); A = R.A; X0, X1, Z0, Z1, H = -8.1, 3.2, 9.4, 14.6, 2.6; PX0, PX1, PZ0, PZ1, PH = -10.5, -8.4, 2.48, 13.2, 2.5; DX = -9.442
F = [0, 0, 0]; steel = lambda *a, **k: R.box(*a[:2], 'steel', *a[2:], **k)
def at(x, y, z, yaw=0.): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Y')
def screw(p, n, r=.006): p, n = V(p), V(n); R.cyl(p, p + n * .0035, r, 'steel', n=10, e=.0012)

# ------------------------------------------------------------------ shell of the wash room
CZ = 13.0                                                # fronts of the cabins
R.wall((X0, Z0), (X1, Z0), 0, H, 'walltile'); R.wall((X1, Z0), (X1, Z1), 0, H, 'walltile'); R.wall((X1, Z1), (X0, Z1), 0, H, 'walltile'); R.wall((X0, Z1), (X0, Z0), 0, H, 'walltile', holes=[(Z1 - 12.5, Z1 - 11.5, 0, 2.1)])
R.deck(X0, X1, Z0, Z1, 0, 'floortile'); R.deck(X0, X1, Z0, Z1, H, 'panel', up=False)
for a, b in (((X0, Z0), (X1, Z0)), ((X1, Z0), (X1, CZ))):        # cove at the foot of the wall
    d = V((b[0] - a[0], 0, b[1] - a[1])); L = d.length; d /= L; n = V((-d.z, 0, d.x)); c = V((a[0], 0, a[1])) + d * L / 2; steel(c + n * .006 + V((0, .05, 0)), (abs(d.x) * L + .012, .10, abs(d.z) * L + .012), r=.003)
for z in ((Z0, 11.4), (12.6, CZ)): steel((X0 + .006, .05, sum(z) / 2), (.012, .10, z[1] - z[0]), r=.003)
for x in (-6.98, -.55): R.box((x, H - .07, (Z0 + CZ) / 2), (.20, .14, CZ - Z0), 'paint', DARK, .012); R.box((x, H / 2, Z0 + .05), (.20, H, .10), 'paint', DARK, .012); [screw((x + q * .07, y, Z0 + .10), (0, 0, 1), .009) for q in (-1, 1) for y in (.2, .8, 1.4, 2.0, 2.4)]; R.box((x, 1.5, Z0 + .1005), (.05, .7, .002), 'paint', ORANGE, 0)
for x0, x1 in ((-6.6, -4.3), (-3.4, -1.1), (.2, 2.4)): R.lamp((x0, H - .006, 11.35), (x1, H - .006, 11.35), (0, -1, 0), .16)
R.lamp((X0 + .3, .115, Z0 + .012), (-7.12, .115, Z0 + .012), (0, 0, 1), .018, 'red', False); R.lamp((-.42, .115, Z0 + .012), (X1 - .1, .115, Z0 + .012), (0, 0, 1), .018, 'red', False); R.lamp((X1 - .012, .115, Z0 + .1), (X1 - .012, .115, CZ - .05), (-1, 0, 0), .018, 'red', False)
for x, z in ((-5.2, 12.0), (-1.2, 12.0), (2.5, 13.9)):   # floor drains
    R.lathe((x, 0, z), (0, 1, 0), [(.075, -.004), (.075, .0025), (.071, .0035), (.060, .0035)], 'steel', n=28); [R.box((x + math.cos(t) * .031, .003, z + math.sin(t) * .031), (.007, .0012, .05), 'rubber', BLACK, 0, rot=Matrix.Rotation(-t + pi / 2, 3, 'Y')) for t in [i * pi / 5 for i in range(10)]]
R.lamp((-6.75, 2.545, CZ - .021), (-1.65, 2.545, CZ - .021), (0, 0, -1), .020, 'red', False)      # what is left when the power goes
for x, n in ((PX0 + .022, 1), (PX1 - .022, -1)): [R.lamp((x, .125, a), (x, .125, b), (n, 0, 0), .018, 'red', False) for a, b in ((3.0, 5.6), (6.6, 9.2), (10.0, 11.2))]
# pipes under the ceiling along the mirrors
for y, z, r, m, t in ((2.47, 9.56, .036, 'paint', (.10, .30, .17)), (2.485, 9.655, .026, 'paint', (.50, .09, .05)), (2.49, 9.73, .016, 'steel', WHITE)):
    R.cyl((-6.86, y, z), (-.67, y, z), r, m, t, 18)
    for x in (-6.0, -4.55, -3.1, -1.6): R.box((x, y + .02, z), (.03, .10, r * 2 + .014), 'steel', r=.003)
    for x in (-5.2, -2.4): R.lathe((x, y, z), (1, 0, 0), [(r, -.05), (r + .010, -.048), (r + .010, -.012), (r + .002, -.01), (r + .002, .01), (r + .010, .012), (r + .010, .048), (r, .05)], 'steel', n=18, caps=(False, False))
R.sign('pipe1', (-4.0, 2.47, 9.5975), (0, 0, 1), w=.2); R.sign('pipe2', (-3.72, 2.485, 9.682), (0, 0, 1), w=.17)

# ------------------------------------------------------------------ basins
CX0, CX1, CD, CH = -6.6, -.92, .56, .86; BX = [-5.89, -4.47, -3.05, -1.63]
def basin(xc, x0, x1):
    zc, a, b, n = Z0 + .30, .255, .175, 64; T = [i * 2 * pi / n for i in range(n)]
    def edge(t):                                         # from the oval out to the slab's rim, corners included
        c, s_ = math.cos(t), math.sin(t); hx = (x1 - xc) if c > 0 else (xc - x0); hz = (Z0 + CD - zc) if s_ > 0 else (zc - Z0); k = min(hx / max(abs(c), 1e-9), hz / max(abs(s_), 1e-9)); return (xc + c * k, CH, zc + s_ * k)
    ov = lambda k, y, dz=0.: [(xc + math.cos(t) * a * k, y, zc + dz + math.sin(t) * b * k) for t in T]; O = [edge(t) for t in T]
    for cx, cz in ((x0, Z0), (x1, Z0), (x1, Z0 + CD), (x0, Z0 + CD)): i = min(range(n), key=lambda j: (O[j][0] - cx) ** 2 + (O[j][2] - cz) ** 2); O[i] = (cx, CH, cz)
    R.loft([O[::-1], ov(1.03, CH)[::-1], ov(1.012, CH - .002)[::-1], ov(1., CH - .008)[::-1]], 'stone', caps=(False, False))
    R.loft([ov(k, y, dz) for k, y, dz in ((1., CH - .008, 0), (.985, CH - .03, 0), (.95, CH - .065, -.002), (.86, CH - .10, -.006), (.68, CH - .124, -.012), (.42, CH - .135, -.02), (.16, CH - .139, -.026))][::-1], 'ceramic', caps=(True, False))
    d = (xc, CH - .139, zc - .026); R.lathe(d, (0, 1, 0), [(.036, 0), (.036, .003), (.031, .0045), (.022, .003), (.0, .003)], 'steel', n=24); R.lathe((xc, CH - .134, zc - .026), (0, 1, 0), [(.0, .004), (.017, .004), (.019, .001), (.019, 0)][::-1], 'steel', n=20)
    fx, fz = xc, Z0 + .085                               # tap: a swan's neck with an eye in it
    R.lathe((fx, CH, fz), (0, 1, 0), [(.030, 0), (.030, .004), (.027, .008), (.019, .010), (.019, .05), (.0165, .054)], 'steel', n=28); R.pipe([(fx, CH + .05, fz), (fx, CH + .235, fz), (fx, CH + .235, fz + .155), (fx, CH + .175, fz + .165)], .0155, 'steel', n=18, bend=.075, k=12); R.lathe((fx, CH + .178, fz + .1645), (0, -1, .16), [(.0155, 0), (.018, .002), (.018, .02), (.015, .022), (.013, .018), (0, .018)], 'steel', n=20); R.cyl((fx, CH + .03, fz + .018), (fx, CH + .03, fz + .0215), .007, 'rubber', BLACK, n=14, e=.001)
    R.pipe([(xc, CH - .14, zc - .026), (xc, .56, zc - .026), (xc, .56, Z0 + .005)], .019, 'steel', n=16, bend=.05); R.lathe((xc, .60, zc - .026), (0, 1, 0), [(.026, -.075), (.036, -.07), (.036, .03), (.030, .04), (.021, .045)], 'steel', n=24); R.lathe((xc, .56, Z0 + .002), (0, 0, 1), [(.04, 0), (.04, .004), (.022, .012)], 'steel', n=24)
    for q in (-1, 1): R.pipe([(xc + q * .10, .52, Z0 + .012), (xc + q * .10, .52, Z0 + .06), (xc + q * .10, .70, Z0 + .06), (xc + q * .015, CH - .04, fz)], .005, 'steel', n=8, bend=.03); R.cyl((xc + q * .10, .52, Z0), (xc + q * .10, .52, Z0 + .03), .014, 'steel', n=14); R.box((xc + q * .10, .52, Z0 + .042), (.034, .012, .012), 'steel', r=.003)
B_ = [CX0, -5.18, -3.76, -2.34, CX1]
for i, x in enumerate(BX): basin(x, B_[i], B_[i + 1])
R.box(((CX0 + CX1) / 2, CH - .0575, Z0 + CD - .014), (CX1 - CX0, .112, .03), 'stone', r=.006); 
for x in (CX0 + .012, CX1 - .012): R.box((x, CH - .0575, Z0 + CD / 2), (.024, .112, CD), 'stone', r=.005)
R.box(((CX0 + CX1) / 2, CH + .045, Z0 + .008), (CX1 - CX0, .09, .016), 'stone', r=.003)
for x in (CX0 + .06, -5.18, -3.76, -2.34, CX1 - .06): R.box((x, .42, Z0 + .25), (.03, .80, .46), 'steel', r=.004)
for i, (a, b) in enumerate(zip([CX0 + .08, -5.16, -3.74, -2.32], [-5.20, -3.78, -2.36, CX1 - .08])):
    R.box(((a + b) / 2, .24, Z0 + .26), (b - a, .022, .40), 'steel', r=.004)
    for k in range(6 if i != 2 else 3):                  # rolled towels
        x = a + .12 + k * .105; z = Z0 + .27; y = .251 + .048; c = [WHITE, (.95, .93, .88), (.62, .30, .12)][RN.choice((0, 0, 1, 2))]; R.lathe((x, y, z - .15), (0, 0, 1), [(.030, 0), (.044, .004), (.048, .016), (.048, .284), (.044, .296), (.030, .30)], 'cloth', c, 20)
        R.lathe((x, y, z + .150), (0, 0, 1), [(.044, 0)] + [(r, h) for q in range(5) for r, h in ((.042 - q * .008, .0035), (.0375 - q * .008, .0035), (.036 - q * .008, .0005))] + [(.001, .003)], 'cloth', c, 20, caps=(False, True))
MX0, MX1, MY0, MY1 = CX0, CX1, 1.06, 2.02                # the mirror
A['mirror'] = [MX0, MX1, MY0, MY1, Z0 + .022]; R.piece = 'Mirror'; R.quad((MX0, MY0, Z0 + .022), (MX1, MY0, Z0 + .022), (MX1, MY1, Z0 + .022), (MX0, MY1, Z0 + .022), 'mirror'); R.piece = ''
for y in (MY0 - .008, MY1 + .008): steel(((MX0 + MX1) / 2, y, Z0 + .014), (MX1 - MX0 + .03, .018, .028), r=.002)
for x in (MX0 - .008, MX1 + .008): steel((x, (MY0 + MY1) / 2, Z0 + .014), (.018, MY1 - MY0 + .03, .028), r=.002)
R.box(((MX0 + MX1) / 2, MY1 + .10, Z0 + .05), (MX1 - MX0, .11, .10), 'steel', r=.006); R.lamp((MX0 + .06, MY1 + .042, Z0 + .062), (MX1 - .06, MY1 + .042, Z0 + .062), (0, -1, .35), .05, frame=False)
R.sign('note2', (-2.02, 1.42, Z0 + .023), (0, 0, 1), turn=4); R.sign('drink', (-3.76, 1.02, Z0 + .017), (0, 0, 1), w=.12) if False else None
for i, x in enumerate((-5.18, -3.76, -2.34)):            # soap, a cup, what people leave behind
    y = CH; z = Z0 + .12; R.lathe((x, y, z), (0, 1, 0), [(.030, 0), (.034, .003), (.034, .105), (.030, .118), (.014, .126), (.014, .14)], 'plastic', (.86, .84, .78) if i != 1 else (.75, .32, .07), 24); R.cyl((x, y + .14, z), (x, y + .158, z), .017, 'plastic', DARK, n=20); R.cyl((x, y + .158, z), (x, y + .185, z), .006, 'steel', n=12); R.pipe([(x, y + .185, z), (x, y + .190, z), (x, y + .190, z + .045), (x, y + .182, z + .052)], .0045, 'steel', n=10, bend=.006)
x, z = -1.12, Z0 + .13; R.loft([[(x + math.cos(t) * r, CH + h, z + math.sin(t) * r) for t in (-i * pi / 14 for i in range(28))][::-1] for r, h in ((.032, 0), (.035, .003), (.038, .095), (.0355, .096), (.033, .006))], 'ceramic', (.35, .55, .62)); R.pipe([(x + .036, CH + .08, z), (x + .066, CH + .078, z), (x + .064, CH + .03, z), (x + .035, CH + .025, z)], .0052, 'ceramic', (.35, .55, .62), n=10, bend=.018)
for q, c in ((.012, (.75, .10, .06)), (-.012, (.10, .35, .65))): a = V((x + q, CH + .012, z)); b = V((x + q * 2.6, CH + .175, z - .012 + q)); R.pipe([a, b], .0042, 'plastic', c, n=8); R.box(b - V((0, .012, 0)), (.010, .026, .012), 'plastic', WHITE, .002)
R.lathe((-4.12, CH + .001, Z0 + .16), (0, 1, 0), [(.052, 0), (.056, .003), (.058, .012), (.050, .007), (.0, .006)], 'ceramic', n=28); R.lathe((-4.12, CH + .008, Z0 + .16), (0, 1, 0), [(.022, 0), (.027, .005), (.025, .014), (.015, .018), (0, .0185)], 'plastic', (.60, .78, .55), 24, sx=1.35)
def folded(c, yaw, tint, w=.30, d=.20, n=4, h=.012):
    R.M = at(*c, yaw)
    for i in range(n): o = RN.uniform(-.004, .004); R.box((o, h * (i + .5), -o), (w - i * .004, h * .97, d - i * .003), 'cloth', tint, h * .46, seg=3)
    R.M = Matrix.Identity(4)
folded((-1.17, CH, Z0 + .36), 8, WHITE); folded((-1.17, CH + .048, Z0 + .36), 4, (.62, .30, .12), .28, .19, 3)

# ------------------------------------------------------------------ cabins
W = [-6.85, -5.55, -4.25, -2.95, -1.65, .85]; LAM, DOOR = (.66, .67, .66), (.055, .125, .145); TH = .030; CT = H
def D(w, z0, z1, y, x=0., n=44, e=2.4):                  # outline of a seat: round in front (towards -z), squarer at the wall
    P = []; m = z0 + (z1 - z0) * .42
    for i in range(n):
        t = i * 2 * pi / n; c, s_ = math.cos(t), math.sin(t); q = 2 / (e if s_ > 0 else 4.); P.append((x + w * abs(c) ** q * (1 if c > 0 else -1), y, m + (z1 - m if s_ > 0 else m - z0) * abs(s_) ** q * (1 if s_ > 0 else -1)))
    return P
def toilet(x, up):
    R.M = at(x, 0, Z1 - .12, 180)                        # local z runs from the wall into the cabin
    f = lambda L, m, t=WHITE, caps=(True, True): R.loft([D(*q)[::-1] for q in L], m, t, caps)
    R.box((0, .55, -.06), (.56, 1.10, .12), 'paint', LAM, .006); R.box((0, 1.108, -.055), (.58, .022, .14), 'stone', r=.005)      # the wall in front of the cistern
    f([(.09, 0, .13, .12), (.125, 0, .21, .14), (.150, 0, .33, .20), (.168, 0, .44, .28), (.180, 0, .515, .345), (.185, 0, .535, .385), (.185, 0, .537, .398), (.181, .004, .532, .405), (.150, .15, .500, .405), (.138, .165, .488, .400), (.130, .172, .478, .385), (.118, .178, .455, .34), (.092, .190, .405, .27), (.066, .205, .35, .215), (.045, .22, .31, .19)], 'ceramic')
    f([(.099, .188, .417, .285), (.0985, .1885, .4165, .286)], 'water')
    f([(.184, .085, .538, .409), (.188, .083, .542, .414), (.188, .083, .542, .424), (.180, .09, .534, .430), (.130, .17, .475, .430), (.122, .178, .467, .424), (.122, .178, .467, .413)], 'plastic', (.93, .92, .90), (False, False))
    for q in (-1, 1): R.cyl((q * .075, .408, .055), (q * .075, .432, .055), .014, 'steel', n=16)
    if up:
        L = [[(p[0], .455 + p[2] * .99, .018 + (.020 if k else 0) + p[2] * .06) for p in D(w, .0, .46, 0)] for k, w in ((0, .180), (0, .187), (1, .187), (1, .180))]; R.loft([[q for q in r] for r in L], 'plastic', (.93, .92, .90))
    else: f([(.182, .075, .54, .431), (.189, .072, .545, .436), (.189, .072, .545, .446), (.176, .085, .53, .454), (.10, .17, .45, .457)], 'plastic', (.93, .92, .90))
    R.box((0, .93, .004), (.22, .15, .012), 'steel', r=.005); R.box((-.032, .93, .012), (.10, .095, .010), 'steel', r=.004); R.box((.062, .93, .012), (.055, .095, .010), 'steel', r=.004)
    R.lathe((-.24, 0, .10), (0, 1, 0), [(.045, 0), (.048, .004), (.044, .25), (.040, .255), (.014, .258)], 'steel', n=24); R.cyl((-.24, .25, .10), (-.24, .40, .10), .006, 'steel', n=10); R.cyl((-.24, .40, .10), (-.24, .42, .10), .010, 'plastic', DARK, n=12)      # brush
    R.M = Matrix.Identity(4)
def roll(c, n, w=.10, r=.052, tail=.09):                 # paper on its holder
    c, n = V(c), V(n); s_ = n.cross(V((0, 1, 0))); R.box(c + n * .004, tuple(abs(q) for q in (n * .008 + s_ * .16 + V((0, .06, 0)))), 'steel', r=.003); R.pipe([c + s_ * .07 + n * .006, c + s_ * .07 + n * .065, c - s_ * .055 + n * .065], .005, 'steel', n=10, bend=.012); o = c + n * .065 - s_ * w / 2 - V((0, .012, 0))
    R.lathe(o, s_, [(.020, .001), (r - .002, 0), (r, .002), (r, w - .002), (r - .002, w), (.020, w - .001), (.020, .001)], 'cloth', (1.2, 1.2, 1.18), 30, caps=(False, False)); p = o + n * r; R.add([p, p + s_ * w, p + s_ * w - V((0, tail, 0)) + n * .004, p - V((0, tail * .96, 0)) + n * .004], [[0, 1, 2, 3], [3, 2, 1, 0]], 'cloth', (1.2, 1.2, 1.18))
A['stalls'] = []
for i in range(5):
    x0, x1 = W[i], W[i + 1]; big = i == 4; xc = (x0 + x1) / 2; dw = .92 if big else .74; dc = xc if not big else x0 + .75; tx = xc if not big else x1 - .55; d0, d1 = dc - dw / 2, dc + dw / 2
    for x in ([x0] if i else [x0, ]): R.box((x, CT / 2, (CZ + Z1) / 2), (TH, CT - .004, Z1 - CZ), 'paint', LAM, .003)
    for a, b in ((x0, d0), (d1, x1)): R.box(((a + b) / 2, CT / 2, CZ), (b - a - .004, CT - .004, TH), 'paint', LAM, .003); R.block(a, b, CZ - .015, CZ + .015, .10)
    R.box(((d0 + d1) / 2, (2.06 + CT) / 2, CZ), (d1 - d0, CT - 2.06, TH), 'paint', LAM, .003)
    for a in (d0 + .006, d1 - .006): steel((a, 1.03, CZ), (.016, 2.06, .042), r=.003)
    steel((dc, 2.054, CZ), (dw, .016, .042), r=.003); R.block(x0, x0, CZ, Z1, -.0 + .10); R.block(tx - .20, tx + .20, Z1 - .62, Z1, .08); steel(((x0 + x1) / 2, .05, Z1 - .006), (x1 - x0, .10, .012), r=.003)
    R.lamp((xc - (.45 if not big else .9), H - .006, 13.72), (xc + (.45 if not big else .9), H - .006, 13.72), (0, -1, 0), .15); toilet(tx, i in (1, 4)); side = x1 - TH / 2 if not big else x1 - .02; roll((side, .72, Z1 - .62), (-1, 0, 0)); roll((side, .72, Z1 - .82), (-1, 0, 0), tail=.0) if i in (0, 2, 3) else None
    R.sign('n%d' % (i + 1), (dc, 2.27, CZ - TH / 2), (0, 0, -1), w=.17, tint=(.05, .11, .13))
    R.cyl((side, 1.62, 13.35), (side - .008, 1.62, 13.35), .018, 'steel', n=18); R.pipe([(side, 1.62, 13.35), (side - .045, 1.62, 13.35), (side - .055, 1.65, 13.35)], .005, 'steel', n=10, bend=.012)       # hook
    R.box((x0 + .11, .20, Z1 - .30), (.15, .38, .22), 'steel', r=.012); R.box((x0 + .11, .394, Z1 - .30), (.152, .02, .222), 'plastic', DARK, .006)
    # the leaf, hinged at its left edge; drawn shut
    R.piece = 'Stall%d' % i; A['pieces'][R.piece] = [round(d0 + .016, 3), 0, CZ]; lw = dw - .034; lx = dc; R.box((lx, 1.035, CZ), (lw, 2.02, .026), 'paint', DOOR, .003)
    for y in (.0, 2.045): steel((lx, .028 if y == 0 else 2.04, CZ), (lw, .02, .030), r=.003)
    for y in (.30, 1.05, 1.80): R.cyl((d0 + .018, y - .04, CZ - .018), (d0 + .018, y + .04, CZ - .018), .009, 'steel', n=14)
    hx = d1 - .085
    for q in (-1, 1): R.lathe((hx, 1.02, CZ + q * .013), (0, 0, q), [(.026, 0), (.026, .006), (.012, .009), (.010, .040)], 'steel', n=22); R.pipe([(hx, 1.02, CZ + q * .046), (hx - .115, 1.02, CZ + q * .046)], .0085, 'steel', n=14); R.lathe((hx, 1.02, CZ + q * .040), (0, 0, q), [(.010, 0), (.011, .010), (.008, .014)], 'steel', n=16); R.box((hx, 1.135, CZ + q * .016), (.05, .05, .008), 'steel', r=.004)
    R.sign('busy' if i == 3 else 'free', (dc, 1.52, CZ - .013), (0, 0, -1), w=.11); steel((lx, .16, CZ - .0135), (lw - .06, .20, .003), r=.001)
    if i == 2: R.sign('note1', (dc + .06, 1.36, CZ - .0135), (0, 0, -1), turn=-5)
    if i == 0: R.sign('note3', (dc, 1.38, CZ + .0135), (0, 0, 1), turn=2)
    R.piece = ''; A['stalls'].append([round(d0, 3), round(d1, 3), CZ, int(i == 3), round(tx, 3)]); R.floor(x0 - .3 if i == 0 else x0 - .25, x1 + .25, CZ - .3, Z1)
x = W[-1]; R.box((x, CT / 2, (CZ + Z1) / 2), (TH, CT - .004, Z1 - CZ), 'paint', LAM, .003); R.block(x, x, CZ, Z1, .10); R.wall((W[0] - .001, CZ), (W[0], CZ), 0, .01, 'paint')
for q in (-1, 1): R.pipe([(W[4] + 1.95 + q * .36, .68, Z1 - .02), (W[4] + 1.95 + q * .36, .68, Z1 - .74), (W[4] + 1.95 + q * .36, .80, Z1 - .74), (W[4] + 1.95 + q * .36, .80, Z1 - .02)], .016, 'steel', n=16, bend=.055, k=10)      # rails in the wide cabin

# ------------------------------------------------------------------ the store beside the cabins: mop, bucket, spare paper
SX0, SX1 = W[-1] + .015, X1; R.box(((SX0 + SX1) / 2, 2.33, CZ), (SX1 - SX0, .54, .03), 'paint', LAM, .003); R.sign('store', ((SX0 + SX1) / 2, 2.33, CZ - .016), (0, 0, -1), w=.34); R.lamp((SX0 + .5, H - .006, 13.8), (SX1 - .5, H - .006, 13.8), (0, -1, 0), .15)
for y in (.62, 1.08, 1.54): steel(((SX0 + SX1) / 2 + .45, y, Z1 - .19), (1.30, .022, .36), r=.004)
for x in (SX0 + .83, SX1 - .04): steel((x, .80, Z1 - .03), (.03, 1.6, .03), r=.003); steel((x, .80, Z1 - .35), (.03, 1.6, .03), r=.003)
for k in range(9): x = SX0 + .96 + (k % 5) * .118; y = 1.095 + .05 + (k // 5) * .105; R.lathe((x, y - .05, Z1 - .18), (0, 1, 0), [(.020, 0), (.054, 0), (.056, .002), (.056, .098), (.054, .1), (.020, .1), (.020, 0)], 'cloth', (1.2, 1.2, 1.18), 28, caps=(False, False))
for k, c in enumerate(((.10, .35, .62), (.75, .42, .06), (.86, .85, .8), (.12, .42, .22))): x = SX0 + .98 + k * .14; R.lathe((x, .631, Z1 - .2), (0, 1, 0), [(.045, 0), (.05, .004), (.05, .17), (.042, .20), (.016, .225), (.016, .25), (.019, .25), (.019, .275), (.014, .28)], 'plastic', c, 24); R.box((x, .72, Z1 - .2 - .0505), (.06, .08, .002), 'cloth', WHITE, 0)
for k in range(3): folded((SX1 - .24, .631 + k * .05, Z1 - .19), RN.uniform(-3, 3), ((.95, .93, .88), (.62, .30, .12), WHITE)[k], .32, .24)
folded((SX0 + 1.1, 1.551, Z1 - .19), 3, (.62, .30, .12), .32, .24, 5); R.box((SX1 - .33, 1.551 + .11, Z1 - .2), (.36, .22, .26), 'plastic', (.62, .50, .34), .006)
bx, bz = SX0 + .40, 13.95; R.loft([[(bx + math.cos(t) * r * 1.15, h, bz + math.sin(t) * r) for t in (-i * pi / 16 for i in range(32))][::-1] for r, h in ((.12, .06), (.128, .064), (.155, .33), (.165, .335), (.165, .345), (.148, .345), (.122, .08))], 'plastic', (.82, .52, .05))
R.lathe((bx, .20, bz), (0, 1, 0), [(.136, 0), (.0, .001)], 'water', n=24, caps=(False, False)); [R.lathe((bx + a * .10, .03, bz + b * .08), (1, 0, 0), [(.028, -.01), (.030, -.007), (.030, .007), (.028, .01)], 'rubber', WHITE, 18) for a in (-1, 1) for b in (-1, 1)]; R.pipe([(bx - .185, .33, bz), (bx - .19, .50, bz), (bx + .19, .50, bz), (bx + .185, .33, bz)], .005, 'steel', n=8, bend=.10)
a, b = V((bx + .02, .24, bz)), V((bx - .23, 1.55, Z1 - .04)); R.cyl(a, b, .012, 'paint', (.10, .30, .50), n=14); d = (b - a).normalized()
for i in range(46): t = i * 2.39996; r = .012 + .055 * math.sqrt(i / 46); p = a + V((math.cos(t) * r * .4, .05, math.sin(t) * r * .4)); q = a + V((math.cos(t) * r * 1.5, -.10 - .03 * RN.random(), math.sin(t) * r)); R.pipe([p, (p + q) / 2 + V((math.cos(t) * .02, .01, math.sin(t) * .02)), q], .0055, 'cloth', (.75, .72, .64), n=5, bend=.03, k=2)
R.block(SX0 + .1, SX1, 13.68, Z1); R.floor(SX0 - .3, SX1, CZ - .3, Z1)
# a warning somebody forgot
wx, wz = .15, 11.75; R.M = at(wx, 0, wz, 24)
for q in (-1, 1): r3 = Matrix.Rotation(q * -.26, 3, 'X'); R.box((0, .295, q * .080), (.27, .60, .012), 'plastic', (.92, .60, .02), .005, rot=r3); R.box((0, .008, q * .158), (.27, .016, .022), 'rubber', WHITE, .004)
R.cyl((-.09, .582, 0), (.09, .582, 0), .012, 'plastic', (.92, .60, .02), n=14); n = V((0, math.sin(.26), math.cos(.26))); R.sign('slip', V((0, .30, .0795)) + n * .0065, n, w=.225); n = V((0, math.sin(.26), -math.cos(.26))); R.sign('slip', V((0, .30, -.0795)) + n * .0065, n, w=.225); R.M = Matrix.Identity(4); A['posts'].append([wx, wz, .16])

# ------------------------------------------------------------------ dryers, paper, alarm, screens, towels
for x in (.02, .52):
    R.M = at(x, 1.18, Z0); R.loft([[(sx * w, y, z) for sx, z in ((-1, 0), (-1, d - .02), (-.93, d - .004), (-.8, d), (.8, d), (.93, d - .004), (1, d - .02), (1, 0))][::-1] for y, w, d in ((-.16, .110, .10), (-.155, .125, .125), (0, .135, .160), (.12, .135, .165), (.155, .128, .15), (.165, .115, .12))], 'steel'); R.box((0, -.160, .085), (.15, .012, .045), 'rubber', BLACK, .003); R.cyl((0, .045, .160), (0, .045, .1665), .016, 'plastic', BLACK, n=20); R.box((.07, .085, .1645), (.018, .006, .004), 'glow', r=0); R.M = Matrix.Identity(4)
px = 1.08; steel((px, 1.30, Z0 + .06), (.29, .36, .12), r=.010); R.box((px, 1.128, Z0 + .062), (.20, .010, .05), 'rubber', BLACK, .002); R.add([(px - .10, 1.13, Z0 + .055), (px + .10, 1.13, Z0 + .055), (px + .10, 1.055, Z0 + .075), (px - .10, 1.06, Z0 + .072), (px, 1.045, Z0 + .085)], [[0, 1, 2, 4, 3], [3, 4, 2, 1, 0]], 'cloth', (1.15, 1.12, 1.02)); R.sign('push', (px, 1.18, Z0 + .12), (0, 0, 1))
R.loft([[(px + math.cos(t) * r, h, Z0 + .22 + math.sin(t) * r) for t in (-i * pi / 18 for i in range(36))][::-1] for r, h in ((.150, 0), (.155, .004), (.155, .60), (.160, .605), (.160, .625), (.152, .628), (.140, .61), (.136, .30))], 'steel'); A['posts'].append([px, Z0 + .22, .16])
def crumple(c, r, seed):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=3, radius=r); q = random.Random(seed); D_ = [(V((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1))).normalized(), q.uniform(.55, .95)) for _ in range(14)]
    for v in b.verts:
        n = v.co.normalized(); v.co = V(c) + n * r * min(1., min(k / max(1e-3, n.dot(e)) for e, k in D_ if n.dot(e) > .05)) * V((1, .72, 1)).length / 1.6
    R.bm(b, 'cloth', (1.15, 1.12, 1.02))
for i in range(7): crumple((px + RN.uniform(-.07, .07), .50 + .03 * (i % 3), Z0 + .22 + RN.uniform(-.07, .07)), .055, i)
crumple((px + .27, .030, Z0 + .52), .045, 20)
R.sign('wash', (-7.52, 1.52, Z0), (0, 0, 1), w=.36); R.screen((2.05, 1.58, Z0 + .045), (0, 0, 1), 1.10, .62, 'tac'); R.box((2.05, 2.16, Z0 + .03), (.40, .12, .06), 'paint', DARK, .006); R.sign('alarm', (2.05, 2.16, Z0 + .06), (0, 0, 1), w=.36)
R.lathe((2.9, 2.36, Z0 + .10), (0, -1, 0), [(.07, -.06), (.07, 0), (.055, .004)], 'paint', DARK, 24); R.lathe((2.9, 2.356, Z0 + .10), (0, -1, 0), [(.048, 0), (.048, .05), (.036, .075), (0, .082)], 'red', WHITE, 20); A['beacons'].append([2.9, 2.26, Z0 + .10])
# east wall: a bench, towels on hooks, a pump behind its hatch
ez = 11.15; R.box((X1 - .20, .43, ez), (.36, .035, 1.7), 'paint', (.35, .17, .07), .010); [steel((X1 - .20, .21, ez + q * .68), (.30, .42, .035), r=.004) for q in (-1, 1)]; R.block(X1 - .38, X1, ez - .85, ez + .85)
def hung(x, y, z, tint, w=.36, l=.72, sd=0):              # a towel on a hook of the east wall
    q = random.Random(sd); n, m = 26, 14; ph = q.uniform(0, 6); G = []
    for j in range(m + 1):
        v = j / m; sp = .05 + .95 * min(1, (v * 1.25) ** .62); r = []
        for i in range(n + 1): u = i / n - .5; f = math.cos(u * 21 + ph + v * .7) * .022 * (.5 + v * .6) + math.cos(u * 9 + ph) * .012; r.append((x - .035 - f * (1 if v > .03 else .2) - .010, y - v * l * (1 + .03 * math.cos(u * 5 + ph)) - abs(u) * .05 * (1 - v), z + u * w * sp))
        G.append(r)
    G2 = [[(p[0] + .007, p[1], p[2]) for p in r] for r in G]
    for g, fl in ((G, 1), (G2, 0)): R.add([p for r in g for p in r], [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i][::(-1 if fl else 1)] for j in range(m) for i in range(n)], 'cloth', tint)
steel((X1 - .008, 1.62, ez), (.016, .07, 1.60), r=.004)
for k, z in enumerate((ez - .62, ez - .21, ez + .21, ez + .62)):
    R.pipe([(X1 - .014, 1.615, z), (X1 - .055, 1.61, z), (X1 - .062, 1.65, z)], .006, 'steel', n=10, bend=.014)
    if k != 2: hung(X1 - .012, 1.63, z, ((.95, .93, .88), (.62, .30, .12), None, (.30, .42, .50))[k], sd=k)
folded((X1 - .21, .4475, ez + .50), 14, WHITE, .26, .30, 3)
R.box((X1 - .012, .70, 12.62), (.024, .90, .56), 'paint', IVORY, .006); [screw((X1 - .024, y, z), (-1, 0, 0), .009) for y in (.31, 1.09) for z in (12.41, 12.83)]; R.box((X1 - .03, .70, 12.40), (.014, .10, .022), 'steel', r=.004); R.sign('id', (X1 - .024, 1.03, 12.62), (-1, 0, 0), w=.24)
R.sign('drip1', (X1 - .0, .44, 12.62), (-1, 0, 0), lift=.012) if False else None
for n_, x, z, w, t in (('spot1', -6.0, 11.2, 1.1, 20), ('spot2', -3.2, 10.35, .9, 70), ('spot1', -1.2, 12.1, .8, 200), ('spot2', -7.2, 12.0, 1.0, 10), ('spot1', 2.3, 11.6, 1.2, 120), ('spot2', -5.0, 12.6, .9, 160)): R.sign(n_, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .0012, t)
for x, w in ((-5.86, .22), (-3.02, .26), (-1.6, .2)): R.sign('drip2', (x, .62, Z0), (0, 0, 1), w=w)
R.sign('drip1', (-5.2, 2.2 - .02, Z1), (0, 0, -1), w=.4)

# ------------------------------------------------------------------ door frames and the two sliding leaves
def surround(axis, c, z, w, h, t0, t1):
    """steel lining through a wall from t0 to t1; axis: the way the wall runs"""
    m, L = (t0 + t1) / 2, t1 - t0 + .05
    for q in (-1, 1): R.box((c + q * (w / 2 + .03), h / 2, m) if axis == 'x' else (m, h / 2, c + q * (w / 2 + .03)), (.06, h, L) if axis == 'x' else (L, h, .06), 'steel', r=.006)
    R.box((c, h + .03, m) if axis == 'x' else (m, h + .03, c), (w + .12, .06, L) if axis == 'x' else (L, .06, w + .12), 'steel', r=.006); R.box((c, -.012, m) if axis == 'x' else (m, -.012, c), (w, .03, L) if axis == 'x' else (L, .03, w), 'steel', r=.003)
def leaf(name, axis, c, t, w, h, tint, sign):
    """slides along the wall"""
    R.piece = name; A['pieces'][name] = [c, 0, t] if axis == 'x' else [t, 0, c]; P = (lambda a, y, b: (c + a, y, t + b)) if axis == 'x' else (lambda a, y, b: (t + b, y, c + a)); S_ = (lambda a, y, b: (a, y, b)) if axis == 'x' else (lambda a, y, b: (b, y, a))
    R.box(P(0, h / 2, 0), S_(w + .05, h - .012, .05), 'paint', tint, .008)
    for q in (-1, 1):
        n = V(S_(0, 0, q)); R.box(P(0, .16, q * .026), S_(w - .06, .24, .004), 'steel', r=.001); R.box(P(0, 1.42, q * .027), S_(.34, .52, .006), 'steel', r=.002); R.box(P(0, 1.42, q * .0285), S_(.29, .47, .006), 'plastic', (.05, .07, .09), .002); R.box(P(w * .36, 1.05, q * .036), S_(.05, .22, .022), 'steel', r=.006)
        R.box(P(0, .98, q * .0262), S_(w + .05, .10, .0015), 'paint', ORANGE, 0)
        if sign: R.sign(sign, P(-.0 , 1.86, q * .026), n, w=.42)
    R.piece = ''; A.setdefault('slides', []).append(dict(piece=name, axis=axis, c=c, t=t, w=w))
surround('z', 12.0, 0, 1.0, 2.1, PX1, X0); leaf('SlideB', 'z', 12.0, (PX1 + X0) / 2, 1.0, 2.1, IVORY, None); leaf('SlideA', 'x', DX, PZ0 + .10, 1.34, 2.12, IVORY, None)
R.floor(PX1 - .4, X0 + .5, 11.5, 12.5); R.floor(X0, X1, Z0, CZ); R.floor(DX - .66, DX + .66, 1.3, PZ0 + .5); R.block(CX0, CX1, Z0, Z0 + CD); R.block(PX1, X0, 11.0, 11.5, .10); R.block(PX1, X0, 12.5, 13.0, .10)

R.piece = '_corridor'; [R.lamp((DX + q * .665, .3, 1.75), (DX + q * .665, 1.95, 1.75), (-q, 0, .5), .09, frame=False, on=False) for q in (-1, 1)]; R.piece = ''      # its lamps shine on the shut door; not part of this room
# ------------------------------------------------------------------ the passage
def lining(a, b, tint_lo, tint_hi, holes=()):            # panels a hand's breadth apart, a rail between dark and light
    a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); rot = Matrix((d, V((0, 1, 0)), n)).transposed(); k = max(1, round(L / 1.2)); w = L / k
    R.wall((a.x, a.z), (b.x, b.z), 0, PH, 'rubber', BLACK, [(h[0], h[1], 0, h[2]) for h in holes])
    for i in range(k):
        for y0, y1, t in ((.10, .88, tint_lo), (1.00, 2.02, tint_hi), (2.05, PH, tint_hi)):
            p0, p1 = i * w + .006, (i + 1) * w - .006; seg = [(p0, p1)]
            for h in holes:
                if y0 < h[2]: seg = [q for s_ in seg for q in ((s_[0], min(s_[1], h[0] - .07)), (max(s_[0], h[1] + .07), s_[1])) if q[1] - q[0] > .04]
            for s0, s1 in seg:
                R.box(a + d * (s0 + s1) / 2 + V((0, (y0 + y1) / 2, 0)) + n * .012, (s1 - s0, y1 - y0 - .012, .024), 'paint', tuple(q * RN.uniform(.94, 1.04) for q in t), .006, rot=rot)
                if y1 - y0 > .5 and s1 - s0 > .4: [screw(a + d * x + V((0, y, 0)) + n * .024, n, .007) for x in (s0 + .05, s1 - .05) for y in (y0 + .06, y1 - .06)]
    for s0, s1 in ([(0, L)] if not holes else [(0, holes[0][0] - .07), (holes[0][1] + .07, L)]):
        if s1 - s0 > .1: R.box(a + d * (s0 + s1) / 2 + V((0, .94, 0)) + n * .014, (s1 - s0, .10, .020), 'paint', ORANGE, .004, rot=rot); R.box(a + d * (s0 + s1) / 2 + V((0, .05, 0)) + n * .010, (s1 - s0, .10, .020), 'steel', r=.003, rot=rot)
LO, HI = (.17, .18, .185), IVORY
lining((PX0, PZ1), (PX0, PZ0), LO, HI, [(PZ1 - 12.5, PZ1 - 11.5, 2.1)]); lining((PX1, PZ0), (PX1, PZ1), LO, HI, [(12.0 - PZ0 - .5, 12.0 - PZ0 + .5, 2.1)]); lining((PX0, PZ0), (PX1, PZ0), LO, HI, [(DX - PX0 - .69, DX - PX0 + .69, 2.14)]); lining((PX1, PZ1), (PX0, PZ1), LO, HI)
R.deck(PX0, PX1, PZ0, PZ1, 0, 'rubber'); R.deck(PX0, PX1, PZ0, PZ1, PH, 'panel', up=False); R.floor(PX0, PX1, PZ0 + .02, PZ1)
surround('x', DX, 0, 1.34, 2.12, PZ0 - .02, PZ0 + .17); surround('z', 12.0, 0, 1.0, 2.1, PX0 - .22, PX0 + .02); leaf('SlideC', 'z', 12.0, PX0 - .10, 1.0, 2.1, IVORY, None); R.floor(PX0 - .5, PX0 + .1, 11.5, 12.5)
R.pipe([(PX0 + .075, .94, PZ0 + .5), (PX0 + .075, .94, 11.2)], .019, 'steel', n=18); [R.pipe([(PX0 + .024, .90, z), (PX0 + .06, .90, z), (PX0 + .075, .925, z)], .008, 'steel', n=10, bend=.015) for z in (3.2, 5.0, 6.8, 8.6, 10.4)]
for z0, z1 in ((3.3, 5.1), (6.0, 7.8), (8.7, 10.5), (11.2, 12.8)): R.lamp((-9.1, PH - .006, z0), (-9.1, PH - .006, z1), (0, -1, 0), .14)
for x, r, m, t in ((-10.33, .055, 'paint', (.10, .30, .17)), (-10.19, .035, 'paint', (.50, .09, .05)), (-10.10, .022, 'steel', WHITE), (-10.03, .022, 'steel', WHITE), (-9.94, .030, 'paint', DARK)):
    R.cyl((x, 2.36, PZ0 + .024), (x, 2.36, PZ1 - .024), r, m, t, 18)
    for z in (4.6, 7.4, 10.2): R.lathe((x, 2.36, z), (0, 0, 1), [(r, -.05), (r + .010, -.048), (r + .010, -.012), (r + .002, -.01), (r + .002, .01), (r + .010, .012), (r + .010, .048), (r, .05)], 'steel', n=18, caps=(False, False))
for z in [3.0 + i * 1.05 for i in range(10)]: R.box((-10.14, 2.445, z), (.52, .02, .035), 'steel', r=.003); [R.box((x, 2.40, z), (.008, .10, .03), 'steel', r=.001) for x in (-10.40, -10.255, -9.89)]
for z in (6.05, 9.65): R.box((PX1 - .05, PH / 2, z), (.10, PH, .22), 'paint', DARK, .012); R.box((PX0 + .03, PH / 2, z), (.06, PH, .22), 'paint', DARK, .012); R.box((-9.45, PH - .04, z), (2.0, .08, .22), 'paint', DARK, .010); R.box((PX1 - .1005, 1.5, z), (.002, .8, .06), 'paint', ORANGE, 0)
vz = 7.4; R.lathe((-10.33 + .06, 2.30, vz + .25), (1, -.6, 0), [(.018, 0), (.018, .05), (.010, .055), (.010, .09)], 'steel', n=16); c = V((-10.33 + .06, 2.30, vz + .25)) + V((1, -.6, 0)).normalized() * .09; ax = V((1, -.6, 0)).normalized(); u = V((0, 0, 1)); w = ax.cross(u); R.pipe([c + (u * math.cos(t) + w * math.sin(t)) * .055 for t in (i * pi / 12 for i in range(25))], .007, 'paint', (.62, .06, .03), n=10, bend=.002, k=1); [R.pipe([c, c + (u * math.cos(t) + w * math.sin(t)) * .055], .005, 'paint', (.62, .06, .03), n=8) for t in (0, 2.09, 4.19)]
R.sign('pipe1', (-10.33, 2.36 - .055, 5.4), (0, -1, 0), (1, 0, 0), w=.24); R.sign('pipe2', (-10.19, 2.36 - .035, 6.6), (0, -1, 0), (1, 0, 0), w=.18)
R.sign('wc', (PX1 - .024, 1.60, 11.08), (-1, 0, 0)); R.sign('deck', (PX0 + .024, 1.62, 5.0), (1, 0, 0), w=1.35); R.sign('toward_wc', (PX1 - .024, 1.70, 4.3), (-1, 0, 0), w=.60); R.sign('toward_bridge', (PX0 + .024, 1.70, 9.0), (1, 0, 0), w=.60)
# flag sign over the door, a lit box
R.box((PX1 - .16, 2.26, 12.0), (.26, .16, .05), 'plastic', DARK, .006); R.box((PX1 - .16, 2.26, 12.0), (.22, .012, .056), 'glow', r=.002)
R.box((-9.45, 1.02, PZ1 - .06), (1.10, 2.04, .06), 'paint', (.20, .21, .22), .010); [R.sign('stripes', (-9.45, y, PZ1 - .09), (0, 0, -1), w=1.08) for y in (.12, 1.92)]; R.sign('closed', (-9.45, 1.45, PZ1 - .09), (0, 0, -1)); R.lathe((-9.45, .98, PZ1 - .09), (0, 0, -1), [(.05, 0), (.05, .01), (.018, .014), (.018, .06)], 'steel', n=22); c = V((-9.45, .98, PZ1 - .15)); R.pipe([c + V((math.cos(t), math.sin(t), 0)) * .15 for t in (i * pi / 16 for i in range(33))], .013, 'steel', n=12, bend=.002, k=1); [R.pipe([c, c + V((math.cos(t), math.sin(t), 0)) * .15], .009, 'steel', n=10) for t in (pi / 2, pi / 2 + 2.09, pi / 2 + 4.19)]
R.lathe((PX1 - .10, .52, 8.4), (0, 1, 0), [(.072, 0), (.076, .006), (.076, .42), (.06, .47), (.022, .50), (.022, .53)], 'paint', (.62, .05, .025), 28); R.box((PX1 - .10, 1.075, 8.4), (.03, .05, .06), 'steel', r=.005); R.pipe([(PX1 - .10, 1.06, 8.43), (PX1 - .10, 1.04, 8.50), (PX1 - .10, .70, 8.50)], .009, 'rubber', WHITE, n=10, bend=.05); [R.box((PX1 - .06, y, 8.4), (.09, .02, .165), 'steel', r=.004) for y in (.66, .90)]; A['posts'].append([PX1 - .10, 8.4, .0])
for n_, x, z, w, t in (('spot1', -9.4, 4.4, 1.3, 40), ('spot2', -9.2, 8.0, 1.2, 10), ('spot1', -9.0, 11.9, 1.3, 100)): R.sign(n_, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .0025, t)

A['tub'] = [[x, CH - .139, Z0 + .30 - .026, CH + .158, Z0 + .085 + .168] for x in BX]
rg = np.random.default_rng(2); eyes = [(rg.uniform(X0 + .3, X1 - .3), h, rg.uniform(Z0 + .62, CZ - .2)) for h in (.35, 1.0, 1.66, 1.66, 2.2) for _ in range(12)] + [((W[i] + W[i + 1]) / 2 + rg.uniform(-.45, .45), h, 13.2 + rg.uniform(0, .75)) for i in range(5) for h in (.5, 1.0, 1.7, 2.2)] + [(rg.uniform(PX0 + .25, PX1 - .25), h, rg.uniform(PZ0 + .25, PZ1 - .3)) for h in (.4, 1.2, 1.66, 2.2) for _ in range(9)] + [(1.7, 1.6, 13.3), (2.4, 1.2, 13.4), (-8.25, 1.6, 12.0), (-8.25, .6, 11.8), (DX, 1.6, 2.2), (DX, 1.6, 2.55)]
rg.shuffle(eyes); bake(R, 'wc', os.path.abspath(sys.argv[sys.argv.index('--') + 1]), eyes)
