"""Missile loading: a turning drum of ten missiles, the arm that lays them into four breeches, cradles along the wall, a crank for when it jams.   blender -b --factory-startup --python room_missiles.py -- ../game/godot/models"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_ord import *
R = Room(31); q = random.Random(5); X0, X1, Z1, H = -8.7, 8.7, 17.4, 4.4; A = R.A
WALL, LOW, TRIM, MACH = (.64, .70, .72), (.13, .20, .23), (.72, .28, .04), (.60, .62, .60)
BX = (-5.4, -1.8, 1.8, 5.4); BY = 1.45
shell_(R, X0, X1, Z1, H, 1.4, 2.2, LOW, WALL, TRIM, 'floortile' if False else 'paint', (.15, .17, .18), ribs=(-6.6, -3.0, 3.0, 6.6), rib=(.30, .35, .37), ctint=(.55, .60, .62), door=LOW); redline(R, X0, X1, Z1, H, 1.4); tick(R, 'walls')
def missile(o, ax, L=3.1, r=.17, tint=(.80, .80, .77), band=TRIM, n=18, nose=(.12, .13, .14)):
    """tail at o, nose along ax; folded fins, bands, a cable duct, the nozzle"""
    a, u, w = basis(ax); o = V(o); R.lathe(o, a, [(r * .55, 0), (r * .62, .02), (r * .9, .05), (r, .09), (r, L * .30), (r * 1.012, L * .302), (r * 1.012, L * .315), (r, L * .317), (r, L * .74)], 'paint', tint, n, caps=(False, False))
    R.lathe(o, a, [(r * .55, 0), (r * .46, .002), (r * .22, .12)], 'steel', (.35, .33, .32), n, caps=(False, True)); R.lathe(o + a * L * .74, a, [(r, 0), (r, L * .04), (r * .94, L * .10), (r * .78, L * .165), (r * .52, L * .22), (r * .22, L * .252), (.004, L * .26)], 'paint', nose, n, caps=(False, False))
    for t, c in ((.40, band), (.425, band), (.70, YEL)): R.lathe(o + a * L * t, a, [(r * 1.004, 0), (r * 1.004, .035)], 'paint', c, n, caps=(False, False))
    for k in range(4):
        t = pi / 4 + k * pi / 2; d = u * math.cos(t) + w * math.sin(t); s = a.cross(d); rot = Matrix((d, a, s)).transposed()
        R.box(o + a * .36 + d * (r + .035), (.075, .46, .012), 'paint', (.25, .27, .28), .003, rot, seg=1); R.box(o + a * L * .56 + d * (r + .025), (.055, .62, .010), 'paint', (.25, .27, .28), .003, rot, seg=1); R.cyl(o + a * .16 + d * (r + .012), o + a * .56 + d * (r + .012), .013, 'steel', n=6)
    rot = Matrix((u, a, a.cross(u) * -1)).transposed(); rot = Matrix((u, a, u.cross(a))).transposed(); R.box(o + a * L * .42 + u * (r + .006), (.022, L * .5, .05), 'paint', tuple(c * .9 for c in tint), .004, rot, seg=1)

# ---------------------------------------------------------------- the drum
CX, CZ, RR, NM = 0., 8.2, 1.62, 10
annulus(R, (CX, 0, CZ), (0, 1, 0), 2.42, 2.12, 0, .10, 'paint', YEL, 72); [R.box((CX + math.sin(t) * 2.27, .1005, CZ + math.cos(t) * 2.27), (.13, .003, .30), 'paint', BLACK, 0, rot=RY(math.degrees(t))) for t in (i * 2 * pi / 36 for i in range(36))]
annulus(R, (CX, 0, CZ), (0, 1, 0), 2.08, 1.9, 0, .14, 'steel', n=64); bolts(R, (CX, .10, CZ), (0, 1, 0), 2.38, 24, .016, .1)
R.cyl((CX, 0, CZ), (CX, H, CZ), .30, 'paint', MACH, 32); [R.lathe((CX, y, CZ), (0, 1, 0), [(.30, 0), (.42, .01), (.42, .07), (.30, .08)], 'steel', n=32, caps=(False, False)) for y in (3.60, H - .10)]; bolts(R, (CX, H - .10, CZ), (0, -1, 0), .37, 12, .018)
annulus(R, (CX, H - .26, CZ), (0, 1, 0), .95, .30, 0, .12, 'paint', TRIM, 40)
R.piece = 'Carousel'; A['pieces']['Carousel'] = [CX, 0, CZ]
R.lathe((CX, .15, CZ), (0, 1, 0), [(2.0, 0), (2.02, .01), (2.02, .12), (2.0, .13), (.34, .13)], 'paint', MACH, 64, caps=(True, False)); gear(R, (CX, .165, CZ), (0, 1, 0), 2.10, 2.0, 0, .09, 90, d=.045)
for i in range(NM):
    t = i * 2 * pi / NM; d = V((math.sin(t), 0, math.cos(t))); p = V((CX, 0, CZ)) + d * RR; s = V((d.z, 0, -d.x)); rot = Matrix((s, V((0, 1, 0)), d)).transposed()
    R.lathe(p + V((0, .28, 0)), (0, 1, 0), [(.26, 0), (.26, .05), (.20, .06), (.20, .16), (.185, .165), (.185, .05)], 'steel', n=24, caps=(True, False))
    if i != 6: missile(p + V((0, .36, 0)), (0, 1, 0), nose=(.12, .13, .14) if i % 3 else (.60, .12, .04))
    for y in (1.25, 2.55):       # clamps round each one, on a spoke
        R.box(V((CX, y, CZ)) + d * ((RR - .28 + .3) / 2 + .02), (.10, .10, RR - .28 - .3 + .04), 'paint', MACH, .008, rot, seg=1); R.box(p - d * .235 + V((0, y, 0)), (.34, .15, .06), 'paint', TRIM, .010, rot, seg=1)
        for e in (-1, 1):
            C = [p + (s * e * math.sin(a) + d * -math.cos(a)) * .205 + V((0, y, 0)) for a in (.35, .8, 1.25, 1.7, 2.15 if i != 6 else 1.9)]; R.pipe(C, .020, 'steel', n=8, bend=.05, k=2); R.box(C[-1], (.05, .09, .05), 'rubber', WHITE, .010, rot, seg=1)
        R.cyl(p - d * .27 + s * .12 + V((0, y + .10, 0)), p - d * .27 - s * .12 + V((0, y + .10, 0)), .028, 'steel', n=10)
    R.sign(f'n{i % 6 + 1}', p + d * .262 + V((0, .30, 0)), d, w=.045); [screw(R, p + s * e * .32 + d * .1 + V((0, .28, 0)), (0, 1, 0), .016) for e in (-1, 1)]
for y in (1.25, 2.55): annulus(R, (CX, y - .06, CZ), (0, 1, 0), .56, .31, 0, .12, 'paint', MACH, 40); annulus(R, (CX, y - .03, CZ), (0, 1, 0), 1.33, 1.26, 0, .06, 'paint', MACH, 60)
for t in (.3, 2.4, 4.5): R.pipe([(CX + math.sin(t) * .40, .28, CZ + math.cos(t) * .40), (CX + math.sin(t) * .40, 3.5, CZ + math.cos(t) * .40)], .025, 'rubber', WHITE, n=8)
R.piece = ''; A['moves']['Carousel'] = 'turns about y by 36 degrees per missile'; tick(R, 'drum')
R.block(CX - 1.75, CX + 1.75, CZ - 1.75, CZ + 1.75); [R.block(CX - a, CX + a, CZ - b, CZ + b) for a, b in ((2.15, 1.05), (1.05, 2.15))]
# the pinion that turns it, and the crank for the day it sticks
PX, PZ = CX - 2.10 - .22, CZ; R.piece = 'Pinion'; A['pieces']['Pinion'] = [PX, .165, PZ]; gear(R, (PX, .165, PZ), (0, 1, 0), .24, .05, 0, .09, 12, d=.045); R.piece = ''; A['moves']['Pinion'] = 'turns about y, the other way, 7.5 times as fast'
R.box((PX - .28, .20, PZ), (1.05, .06, .62), 'paint', MACH, .008) if False else None
R.cyl((PX, 0, PZ), (PX, .5, PZ), .045, 'steel', n=14); R.box((PX - .10, .52, PZ), (.70, .10, .56), 'paint', (.10, .22, .30), .014); [R.box((PX - .40, .24, PZ + e * .24), (.08, .48, .08), 'paint', (.10, .22, .30), .008, seg=1) for e in (-1, 1)]
R.lathe((PX, .57, PZ), (0, 1, 0), [(.20, 0), (.20, .16), (.15, .20), (.15, .62), (.12, .66)], 'paint', (.10, .22, .30), 24); [R.box((PX + math.cos(a) * .155, .98, PZ + math.sin(a) * .155), (.03, .34, .008), 'paint', (.10, .22, .30), .002, RY(-math.degrees(a)), seg=1) for a in (i * pi / 8 for i in range(16))]; bolts(R, (PX, .73, PZ), (0, 1, 0), .175, 6, .012); R.box((PX - .19, 1.05, PZ), (.10, .16, .14), 'plastic', DARK, .008); R.pipe([(PX - .24, 1.05, PZ), (PX - .42, 1.02, PZ), (PX - .44, .5, PZ), (PX - .46, .02, PZ), (PX - 1.2, .02, PZ), (PX - 1.2, .02, PZ - 3.)], .018, 'rubber', WHITE, n=8, bend=.12)
R.piece = 'Crank'; A['pieces']['Crank'] = [PX - .38, .74, PZ + .46]; c = V((PX - .38, .74, PZ + .46)); wheel(R, c, (0, 0, 1), .22, RED, .014, 5); R.cyl(c + V((.17, .10, 0)), c + V((.17, .10, .14)), .018, 'plastic', BLACK, 12); R.piece = ''; A['moves']['Crank'] = 'turns about z; frees the drum by hand'
R.box((PX - .38, .70, PZ + .26), (.18, .26, .18), 'paint', (.10, .22, .30), .012); R.cyl((PX - .38, .74, PZ + .34), (PX - .38, .74, PZ + .44), .025, 'steel', n=12); R.sign('spot2', (PX - .38, .0, PZ + 1.0), (0, 1, 0), (0, 0, -1), .55, .002); R.block(PX - .72, PX + .28, PZ - .36, PZ + .55)

# ---------------------------------------------------------------- four breeches in the far wall
def breech(x, k, open_):
    z = Z1; R.box((x, BY, z - .10), (1.50, 1.50, .16), 'paint', MACH, .02); bolts(R, (x, BY, z - .18), (0, 0, -1), .66, 16, .020); annulus(R, (x, BY, z - .18), (0, 0, -1), .56, .30, 0, .20, 'steel', n=40); annulus(R, (x, BY, z - .38), (0, 0, -1), .50, .30, 0, .05, 'paint', TRIM, 40)
    R.lathe((x, BY, z - .16), (0, 0, -1), [(.30, 0), (.30, .26)], 'steel', (.4, .4, .4), 36, caps=(True, False)) if not open_ else None
    if open_:           # a look down the tube: the tail of the round already in it
        P = [[(x + .30 * math.cos(a), BY + .30 * math.sin(a), zz) for a in (-i * 2 * pi / 32 for i in range(32))] for zz in (z - .42, z + .9)]; P = [p for r in P for p in r]; f = [[i, (i + 1) % 32, 32 + (i + 1) % 32, 32 + i] for i in range(32)]; m = P[f[0][0]]; e = (V(P[f[0][1]]) - V(m)).cross(V(P[f[0][2]]) - V(m)); f = f if e.dot(V((x, BY, m[2])) - V(m)) > 0 else [g[::-1] for g in f]; R.add(P, f, 'steel', (.45, .45, .45))
        R.lathe((x, BY, z + .9), (0, 0, -1), [(.31, 0), (.31, .004)], 'paint', BLACK, 32); missile((x, BY, z + .1), (0, 0, 1), L=.95)
        for a in range(4): t = pi / 4 + a * pi / 2; R.box((x + math.cos(t) * .27, BY + math.sin(t) * .27, z + .25), (.05, .04, 1.2), 'steel', r=.004, rot=RZ(math.degrees(t)), seg=1)
    nm = f'Breech{k + 1}'; hx = x - .66; R.piece = nm; A['pieces'][nm] = [hx, BY, z - .46]; M = R.M
    if open_: R.M = M @ Matrix.Translation((hx, BY, z - .46)) @ Matrix.Rotation(math.radians(112), 4, 'Y') @ Matrix.Translation((-hx, -BY, -z + .46))
    zz = z - .44; R.lathe((x, BY, zz), (0, 0, -1), [(.29, -.10), (.30, -.09), (.30, 0), (.47, .002), (.48, .012), (.48, .09), (.46, .10), (.36, .105), (.34, .13), (.12, .15), (.12, .19)], 'paint', (.10, .22, .30), 40); annulus(R, (x, BY, zz), (0, 0, 1), .40, .36, 0, .012, 'rubber', n=36)
    wheel(R, (x, BY, zz - .26), (0, 0, -1), .24, TRIM, .015, 3); [R.cyl((x + math.cos(t) * .14, BY + math.sin(t) * .14, zz - .135), (x + math.cos(t) * .455, BY + math.sin(t) * .455, zz - .115), .02, 'steel', n=10) for t in (i * pi / 4 + .39 for i in range(8))]; [R.box((x + math.cos(t) * .44, BY + math.sin(t) * .44, zz - .11), (.09, .07, .05), 'steel', r=.006, rot=RZ(math.degrees(t)), seg=1) for t in (i * pi / 4 + .39 for i in range(8))]
    [R.box((x - .42, BY + e * .16, zz - .06), (.52, .09, .06), 'paint', (.10, .22, .30), .01, seg=1) for e in (-1, 1)]; R.M = M; R.piece = ''; A['moves'][nm] = 'swings about y on its left hinge, 112 degrees' + (' (drawn open; turn back to shut)' if open_ else '')
    R.cyl((hx, BY - .27, z - .46), (hx, BY + .27, z - .46), .035, 'steel', n=14); [R.box((hx, BY + e * .30, z - .32), (.10, .07, .34), 'paint', MACH, .008, seg=1) for e in (-1, 1)]
    R.sign(f'n{k + 1}', (x + .60, BY + .60, z - .18), (0, 0, -1), w=.14); R.box((x, BY + .98, z - .07), (.60, .20, .12), 'plastic', DARK, .01); [R.cyl((x - .2 + i * .13, BY + .98, z - .13), (x - .2 + i * .13, BY + .98, z - .142), .03, m, t, n=14) for i, (m, t) in enumerate((('glow', WHITE) if not open_ else ('plastic', BLACK), ('red', WHITE) if open_ else ('plastic', BLACK), ('plastic', (.25, .15, .02)), ('plastic', BLACK)))]
    R.pipe([(x + .34, BY + .75, z - .12), (x + .34, 3.2, z - .12), (x + .34, H - .02, z - .12)], .045, 'paint', TRIM, n=12); R.lathe((x + .34, BY + .75, z - .12), (0, 1, 0), [(.075, -.01), (.075, .03), (.045, .034)], 'steel', n=14); valve(R, (x + .34, 2.95, z - .12), (0, 0, -1), (0, 1, 0), .046, (.10, .22, .30), .11); gauge(R, (x - .40, BY + .62, z - .185), (0, 0, -1), .055)
    R.box((x, .35, z - .20), (1.2, .70, .34), 'paint', MACH, .012); [R.box((x + e * .3, .38, z - .378), (.5, .5, .012), 'paint', tuple(c * 1.1 for c in MACH), .005, seg=1) for e in (-1, 1)]; R.sign('stripes', (x, .66, z - .37), (0, 0, -1), w=1.05)
    # rails and tray that lead to it
    for e in (-1, 1): R.box((x + e * .20, 1.12, z - 1.75), (.05, .09, 2.3), 'steel', r=.005, seg=1)
    for s in (.75, 1.75, 2.75): R.box((x, 1.06, z - s), (.56, .05, .10), 'paint', MACH, .005, seg=1); R.cyl((x, 0, z - s), (x, 1.04, z - s), .05, 'paint', MACH, 14); R.lathe((x, 0, z - s), (0, 1, 0), [(.13, 0), (.13, .015), (.05, .02)], 'steel', n=16); bolts(R, (x, .015, z - s), (0, 1, 0), .10, 4, .012); [R.lathe((x + e * .09 - .0, 1.20, z - s), (0, 0, 1), [(.05, -.05), (.03, 0), (.05, .05)], 'rubber', n=12) for e in (-1.3, 1.3)]
    R.block(x - .78, x + .78, z - .75, z); R.block(x - .32, x + .32, z - 3.0, z - .7)
for k, x in enumerate(BX): breech(x, k, k == 2)
missile((BX[1], 1.335, Z1 - 3.55), (0, 0, 1), L=2.95); tick(R, 'breeches')
# the arm that takes one from the drum: a cross slide on two overhead rails
AZ = 12.3
for z in (AZ - .5, AZ + .5): R.box((0, 3.86, z), (X1 - X0 - .1, .20, .03), 'paint', YEL, .004, seg=1); [R.box((0, y, z), (X1 - X0 - .1, .025, .14), 'paint', YEL, .004, seg=1) for y in (3.77, 3.96)]; [R.box((x, 4.18, z), (.10, .42, .10), 'paint', YEL, .004, seg=1) for x in (-8, -6.6, -3, 0, 3, 6.6, 8)]
GX = BX[3]; R.piece = 'Arm'; A['pieces']['Arm'] = [GX, 3.7, AZ]
R.box((GX, 3.66, AZ), (.80, .12, 1.3), 'paint', TRIM, .015); [R.lathe((GX + e * .28, 3.81, z + s * .055), (0, 0, s), [(.055, -.03), (.055, 0), (.04, .004)], 'steel', n=16) for e in (-1, 1) for z in (AZ - .5, AZ + .5) for s in (-1, 1)]
R.cyl((GX, 3.6, AZ), (GX, 2.75, AZ), .11, 'paint', TRIM, 24); R.cyl((GX, 2.80, AZ), (GX, 2.35, AZ), .075, 'steel', n=20); R.lathe((GX, 2.80, AZ), (0, 1, 0), [(.11, 0), (.14, .01), (.14, .09), (.11, .10)], 'steel', n=24); R.box((GX, 2.27, AZ), (.24, .26, .26), 'paint', TRIM, .03); [R.lathe((GX + e * .12, 2.27, AZ), (e, 0, 0), [(.10, 0), (.10, .05), (.05, .06)], 'steel', n=20) for e in (-1, 1)]; R.box((GX, 2.08, AZ), (.16, .16, 1.9), 'paint', TRIM, .014)
for z in (AZ - .7, AZ + .7):
    R.box((GX, 1.96, z), (.40, .10, .14), 'steel', r=.01, seg=1)
    for e in (-1, 1): R.pipe([(GX + e * .16, 1.94, z), (GX + e * .25, 1.86, z), (GX + e * .245, 1.60, z), (GX + e * .13, 1.53, z)], .026, 'steel', n=8, bend=.06); R.box((GX + e * .19, 1.62, z), (.03, .12, .13), 'rubber', WHITE, .008, RZ(e * 25), seg=1); R.cyl((GX + e * .10, 2.04, z + .1), (GX + e * .24, 1.80, z + .1), .018, 'steel', n=8)
missile((GX, 1.75, AZ - 1.45), (0, 0, 1), L=2.95, nose=(.60, .12, .04)); R.pipe([(GX - .2, 3.6, AZ + .4), (GX - .34, 3.0, AZ + .35), (GX - .30, 2.5, AZ + .3), (GX - .06, 2.16, AZ + .3)], .022, 'rubber', WHITE, n=8, bend=.2); R.pipe([(GX - .25, 3.6, AZ + .3), (GX - .42, 2.95, AZ + .25), (GX - .34, 2.4, AZ + .2), (GX - .06, 2.12, AZ + .2)], .014, 'rubber', (6, 1.6, .3), n=8, bend=.2); R.piece = ''; A['moves']['Arm'] = 'runs along x between -5.4 and 5.4 with its missile'
R.block(GX - .4, GX + .4, AZ - 1.5, AZ + 1.6); tick(R, 'arm')

# ---------------------------------------------------------------- spares in cradles along the west wall, three high
for z0 in (2.9, 7.1):
    L = 3.6
    for z in (z0 + .5, z0 + L - .75):
        for x in (X0 + .16, X0 + 1.16): R.box((x, 1.2, z), (.09, 2.4, .11), 'paint', LOW, .006, seg=1); R.box((x, .01, z), (.2, .02, .24), 'steel', r=.003, seg=1); [screw(R, (x + i * .07, .02, z + j * .09), (0, 1, 0), .012) for i in (-1, 1) for j in (-1, 1)]
        for j in range(3):
            y = .38 + j * .74; R.box((X0 + .66, y - .22, z), (1.0, .07, .10), 'paint', LOW, .006, seg=1)
            for i in range(2):
                x = X0 + .42 + i * .48; [R.box((x + e * .115, y - .14, z), (.05, .13, .10), 'rubber', WHITE, .008, RZ(e * -38), seg=1) for e in (-1, 1)]
                if (i, j, z0) not in ((1, 2, 7.1), (0, 2, 7.1)): R.pipe([(x + math.cos(a) * .185, y + math.sin(a) * .185, z) for a in (i_ * pi / 6 for i_ in range(7))], .010, 'cloth', (.75, .30, .04), n=5, bend=.02, k=1)
    for j in range(3):
        for i in range(2):
            if (i, j, z0) not in ((1, 2, 7.1), (0, 2, 7.1)): missile((X0 + .42 + i * .48, .38 + j * .74, z0 + .15), (0, 0, 1), n=14, nose=(.12, .13, .14) if j else (.60, .12, .04))
    R.block(X0, X0 + 1.3, z0, z0 + L)
tick(R, 'spares')
# control desk by the door, slanted, with its screens
KX, KZ = 5.3, 3.9; R.M = at(KX, 0, KZ, 0)
R.box((0, .42, 0), (2.4, .84, .62), 'paint', LOW, .014); R.box((0, .90, -.06), (2.5, .05, .80), 'steel', r=.010, rot=RX(-8)); R.box((0, .06, -.02), (2.3, .12, .56), 'rubber', BLACK, .005, seg=1)
for i in range(3): R.box((-.8 + i * .8, .44, -.316), (.72, .60, .014), 'paint', tuple(c * 1.3 for c in LOW), .005, seg=1); R.box((-.8 + i * .8 + .28, .50, -.33), (.02, .10, .016), 'steel', r=.004, seg=1)
for i in range(3): x = -.8 + i * .8; R.box((x, 1.36, .26), (.76, .52, .07), 'plastic', DARK, .012); R.cyl((x, .9, .28), (x, 1.15, .28), .03, 'steel', n=12); R.screen((x, 1.37, .222), (0, 0, -1), .68, .42, ('sys', 'tac', 'log')[i])
for i in range(14): R.box((-.95 + (i % 7) * .07, .952 - (i // 7) * .010, -.18 - (i // 7) * .07), (.05, .018, .05), 'plastic', (RED, YEL, (.6, .6, .58))[i % 3 if i < 7 else 2], .005, RX(-8), seg=1)
R.lathe((.10, .935, -.16), (0, 1, -.14), [(.06, 0), (.06, .02), (.03, .03), (.018, .035), (.015, .14), (.03, .15), (.034, .18), (.02, .20)], 'plastic', BLACK, 18); R.box((.55, .945, -.17), (.42, .018, .15), 'plastic', DARK, .006, RX(-8), seg=1); [R.box((.38 + (i % 10) * .037, .958 - (i // 10) * .005, -.125 - (i // 10) * .038), (.031, .008, .031), 'plastic', (.55, .57, .56), .003, RX(-8), seg=1) for i in range(30)]
R.box((1.02, .955, -.14), (.14, .05, .14), 'paint', YEL, .008, RX(-8)); R.lathe((1.02, .98, -.143), (0, 1, -.14), [(.028, 0), (.028, .015), (.048, .02), (.045, .04), (.02, .046)], 'plastic', (.75, .03, .02), 20); mug(R, (-1.12, .925, .10), (.20, .36, .42)); clipboard(R, (-.20, .94, -.17), 10, -8); R.M = Matrix.Identity(4); R.block(KX - 1.28, KX + 1.28, KZ - .5, KZ + .4)
for x in (KX - .55, KX + .7):       # chairs
    R.M = at(x, 0, KZ - .98, 10 if x < KX else 205); R.lathe((0, .03, 0), (0, 1, 0), [(.04, 0), (.04, .12), (.025, .125), (.025, .42)], 'steel', n=14); [R.pipe([(0, .10, 0), (math.cos(a) * .28, .07, math.sin(a) * .28)], .018, 'plastic', DARK, n=8) for a in (i * 2 * pi / 5 for i in range(5))]; [R.lathe((math.cos(a) * .28 - .012, .03, math.sin(a) * .28), (1, 0, 0), [(.03, 0), (.03, .024)], 'rubber', n=12) for a in (i * 2 * pi / 5 for i in range(5))]; R.box((0, .47, 0), (.46, .08, .46), 'cloth', (.10, .20, .25), .035, seg=3); R.box((0, .82, -.23), (.42, .46, .07), 'cloth', (.10, .20, .25), .03, RX(-8), seg=3); R.box((0, .60, -.25), (.06, .34, .02), 'steel', r=.004, seg=1); R.M = Matrix.Identity(4); A['posts'].append([x, KZ - .98, .30])
# rail around the drum on the desk's side, gate towards the spares
rail(R, [(2.75, 6.0), (2.75, 10.4)], 1.0); rail(R, [(-1.1, 5.35), (2.0, 5.35)], 1.0); R.block(2.68, 2.82, 5.95, 10.45); R.block(-1.15, 2.05, 5.28, 5.42)
# east wall: hydraulic power unit and the cold gas bottles
UX, UZ = X1 - .75, 8.0; R.box((UX, .10, UZ), (1.2, .14, 2.3), 'paint', DARK, .01); R.box((UX + .1, .62, UZ - .35), (.9, .90, 1.4), 'paint', (.10, .22, .30), .02); R.box((UX + .1, 1.085, UZ - .35), (.94, .03, 1.44), 'paint', MACH, .006); [R.lathe((UX - .02, 1.10, z), (0, 1, 0), [(.16, 0), (.17, .02), (.17, .40), (.13, .46), (.05, .47)], 'paint', (.10, .22, .30), 22) for z in (UZ - .75, UZ - .25)]; [R.pipe([(UX + .1, 1.56, z), (UX + .1, 1.85, z), (X1 - .1, 1.85, z), (X1 - .1, 3.9, z)], .028, 'steel', n=10, bend=.09) for z in (UZ - .70, UZ - .20)]
gauge(R, (UX - .36, .85, UZ - .7), (-1, 0, 0), .06); gauge(R, (UX - .36, .85, UZ - .5), (-1, 0, 0), .06); R.lathe((UX - .355, .5, UZ - .1), (-1, 0, 0), [(.09, 0), (.09, .012), (.02, .014)], 'steel', n=20); R.sign('id', (UX - .352, .30, UZ - .6), (-1, 0, 0), w=.18); valve(R, (UX - .02, .62, UZ + .62), (-1, 0, 0), (0, 0, 1), .05, TRIM, .12); R.cyl((UX - .02, .62, UZ + .3), (UX - .02, .62, UZ + .98), .035, 'steel', n=12)
for i in range(6): z = 10.1 + i * .33; R.lathe((X1 - .26, .03, z), (0, 1, 0), [(.13, 0), (.14, .015), (.14, 1.30), (.11, 1.42), (.045, 1.47), (.045, 1.52)], 'paint', (.70, .72, .70) if i % 2 else (.20, .40, .50), 20); R.lathe((X1 - .26, 1.54, z), (0, 1, 0), [(.03, 0), (.03, .05), (.045, .055), (.045, .08), (.02, .085)], 'steel', BRASS, 12); R.pipe([(X1 - .22, 1.58, z), (X1 - .16, 1.58, z), (X1 - .13, 1.80, z), (X1 - .09, 1.86, z)], .009, 'steel', COPPER, n=6, bend=.04)
R.cyl((X1 - .08, 1.88, 9.95), (X1 - .08, 1.88, 11.95), .025, 'steel', COPPER, 12); [R.box((X1 - .33, y, 10.93), (.16, .05, 2.05), 'steel', r=.005, seg=1) for y in (.5, 1.1)] if False else [R.pipe([(X1 - .03, y, 9.93), (X1 - .42, y, 9.93), (X1 - .42, y, 11.93), (X1 - .03, y, 11.93)], .012, 'steel', n=6, bend=.02) for y in (.5, 1.1)]; R.block(X1 - 1.4, X1, 6.8, 9.2); R.block(X1 - .45, X1, 9.85, 12.0)
# work trolley beside the open breech, with what was being done there
TX, TZ = 3.55, 15.1; [R.box((TX, y, TZ), (.52, .03, .82), 'paint', RED, .010) for y in (.30, .86)]; [R.cyl((TX + e * .23, .10, TZ + f * .37), (TX + e * .23, .90, TZ + f * .37), .014, 'steel', n=8) for e in (-1, 1) for f in (-1, 1)]; [R.lathe((TX + e * .23 - .012, .05, TZ + f * .37), (1, 0, 0), [(.05, 0), (.05, .024)], 'rubber', n=14) for e in (-1, 1) for f in (-1, 1)]; spanner(R, (TX - .10, .875, TZ - .15), 80, .30); spanner(R, (TX + .02, .875, TZ - .12), 72, .22); R.box((TX + .10, .885, TZ + .20), (.26, .02, .30), 'cloth', (.62, .30, .12), .010, RY(18)); R.lathe((TX - .13, .875, TZ + .24), (0, 1, 0), [(.05, 0), (.05, .10), (.02, .13), (.008, .19)], 'plastic', YEL, 16); crate(R, (TX, .315, TZ), (.36, .22, .5), 4, OLIVE); R.block(TX - .3, TX + .3, TZ - .45, TZ + .45)
R.lathe((.15, 0, 15.3), (0, 1, 0), [(.17, 0), (.17, .02), (.05, .03), (.028, .035), (.028, .55)], 'paint', DARK, 20); R.lathe((.15, .55, 15.3), (0, 1, 0), [(.16, 0), (.17, .01), (.17, .05), (.15, .06)], 'cloth', (.30, .10, .03), 24); A['posts'].append([.15, 15.3, .2])
# overhead: cold pipes, cable ladders, ducts
for i, (r, t) in enumerate(((.07, (.62, .66, .66)), (.05, TRIM), (.05, (.10, .22, .30)), (.035, GRN))): pline(R, (X0 + 1.7 + i * .24, 4.02, .1), (X0 + 1.7 + i * .24, 4.02, Z1 - .1), r, t, clamp=(0, .36, 0), step=3.5)
tray(R, (X1 - 2.0, 3.98, .2), (X1 - 2.0, 3.98, Z1 - .2), .36, 7, .40, 4); tray(R, (X0 + .3, 4.02, 1.6), (X1 - .3, 4.02, 1.6), .28, 5, .36, 5)
cabinet(R, (2.0, 1.45, .026), (0, 0, 1), .8, 1.2, .26, (.34, .40, .42), 3); cabinet(R, (3.6, 1.45, .026), (0, 0, 1), .6, .9, .20, (.34, .40, .42), 5); [R.cyl((x, 2.0, .13), (x, 4.0, .13), .02, 'steel', n=8) for x in (1.8, 2.1, 3.6)]; [extinguisher(R, (-1.35 - i * .3, .4, .026), (0, 0, 1)) for i in range(2)]; R.sign('drip2', (-2.45, 1.75, .026), (0, 0, 1), w=.34); R.sign('alarm', (0, 2.70, .026), (0, 0, 1), w=.5)
for i in range(4): x = -4.0 - i * .42; R.pipe([(x, 1.72, .026), (x, 1.72, .09), (x, 1.76, .10)], .007, 'steel', n=6, bend=.02); R.lathe((x, 1.55, .15), (0, 1, 0), [(.125, 0), (.13, .01), (.128, .05), (.105, .11), (.06, .15), (.01, .165)], 'plastic', (YEL, YEL, (.7, .7, .68), TRIM)[i], 20) if i != 2 else None
R.block(1.55, 3.95, 0, .3)
for z in (2.4, 6.0, 10.2, 14.2):
    for x in (-6.0, -2.9, 2.9, 6.0):
        R.box((x, 4.20, z), (.52, .09, 1.86), 'paint', (.62, .66, .66), .012); R.lamp((x, 4.143, z - .86), (x, 4.143, z + .86), (0, -1, 0), .40); [R.cyl((x, 4.23, z + k), (x, H, z + k), .012, 'steel', n=6) for k in (-.7, .7)]
for i in range(2): R.lamp((-3.3 + i * 5.1, 3.2, Z1 - .06), (-1.9 + i * 5.1, 3.2, Z1 - .06), (0, -.5, -1), .16)
beacon(R, -.0, 3.4, Z1 - .2); beacon(R, 1.2, 3.55, .22); [R.box((x, .0025, 12.6), (.08, .003, 5.6), 'paint', YEL, 0) for x in (-3.6, 0, 3.6)]; [R.sign(n, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .002, t) for n, x, z, w, t in (('spot1', 1.2, 2.8, 1.4, 20), ('spot2', -4.4, 11.6, 1.2, 80), ('spot1', 6.6, 14.4, 1.4, 150))]
tick(R, 'things')
A['wish'] = ['미사일 장전실', '발사관 1 ~ 4', '회전 중 접근 금지', '수동 크랭크: 전원 끄고 돌릴 것', '안전핀 뽑았는지 확인', '4번 집게 고장, 수리 예정']
A['views'] = [[(0, 1.66, .5), (-.3, 1.7, 9)], [(-5.6, 1.7, 12.2), (3.4, 1.3, 15.8)], [(3.0, 1.66, 12.6), (.4, 1.4, 17.4)], [(-4.3, 1.6, 10.6), (-1.6, .9, 7.2)], [(6.9, 1.7, 1.2), (-3, 1.3, 9)], [(-3.6, 1.6, 13.2), (-8.4, 1.1, 4)]]
go(R, 'missiles', X0, X1, Z1, H, [(BX[2], 1.5, Z1 - .6), (0, 1.3, 11.2), (-2.3, 1.2, 10.3)])
