"""The magazine: shells in honeycomb racks over a red deck, charges in brass, a hoist, the lift to the guns, and the wheels that drown it all.   blender -b --factory-startup --python room_magazine.py -- ../game/godot/models"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_ord import *
R = Room(21); q = random.Random(3); X0, X1, Z1, H = -11.7, 11.7, 11.6, 4.4; A = R.A
FLOOR = (.36, .035, .022)
shell_(R, X0, X1, Z1, H, 1.4, 2.2, (.20, .21, .20), (.72, .70, .62), RED, 'paint', FLOOR, ribs=(-8.8, -4.4, 4.4, 8.8), rib=(.22, .23, .22), door=(.36, .05, .03), skip=[('Z', X1 - .98, X1 + .98, 2.75)]); redline(R, X0, X1, Z1, H, 1.4, [(-1.02, 1.02)]); tick(R, 'walls')
def shell(o, ax, r=.17, L=1.35, tint=OLIVE, band=YEL, n=16, full=True):
    """one round: copper driving bands, bourrelet, ogive and fuze"""
    o, ax = V(o), V(ax).normalized(); R.lathe(o, ax, [(r * .86, 0), (r * .93, .02), (r * .93, L * .11), (r * .985, L * .12)] + ([(r * .985, L * .52), (r, L * .53), (r, L * .57)] if full else [(r, L * .57)]) + [(r * (1 - .80 * t ** 1.9), L * (.57 + .36 * t)) for t in (.25, .5, .75, 1)], 'paint', tint, n)
    R.lathe(o + ax * L * .035, ax, [(r * .95, 0), (r * 1.03, .006), (r * 1.03, .03), (r * .97, .034), (r * 1.03, .038), (r * 1.03, .062), (r * .95, .068)], 'steel', COPPER, n, caps=(False, False)); R.lathe(o + ax * L * .40, ax, [(r * .992, 0), (r * .992, .05)], 'paint', band, n, caps=(False, False)); R.lathe(o + ax * L * .925, ax, [(r * .23, 0), (r * .21, .03), (r * .16, .034), (r * .13, L * .055), (r * .05, L * .075)], 'steel', BRASS, 10)
KIND = [(OLIVE, YEL), (OLIVE, YEL), ((.10, .11, .12), WHITE), ((.10, .11, .12), WHITE), ((.09, .20, .34), WHITE)]
def bay(x, z, k, nx=5, ny=4, empty=()):
    """rack of rounds lying with their noses to the aisle; z: noses' line, rack behind it (towards +z)"""
    p, y0, py = .47, .42, .52; w = nx * p; fr = (.30, .31, .30)
    for e in (-1, 1):
        for zz in (z + .18, z + 1.12): R.box((x + e * (w / 2 + .035), 1.24, zz), (.07, 2.48, .09), 'paint', fr, .006, seg=1); R.box((x + e * (w / 2 + .035), .01, zz), (.17, .02, .20), 'steel', r=.003, seg=1); [screw(R, (x + e * (w / 2 + .035) + i * .06, .02, zz + j * .075), (0, 1, 0), .011) for i in (-1, 1) for j in (-1, 1)]
        for y in (.3, 1.3, 2.3): R.box((x + e * (w / 2 + .035), y, z + .65), (.05, .06, .9), 'paint', fr, .004, seg=1)
    R.box((x, 2.50, z + .65), (w + .14, .05, 1.05), 'paint', fr, .006, seg=1); R.sign('stripes', (x, 2.50, z + .124), (0, 0, -1), w=.72)
    for j in range(ny):
        y = y0 + j * py
        for zz in (z + .18, z + 1.12): R.box((x, y - .235, zz), (w, .055, .07), 'paint', fr, .004, seg=1)
        for i in range(nx):
            c = x + (i - (nx - 1) / 2) * p
            for zz in (z + .18,): [R.box((c + e * .115, y - .165, zz), (.045, .13, .06), 'rubber', WHITE, .006, RZ(e * -38), seg=1) for e in (-1, 1)]
            if (i, j) in empty: continue
            t, b = KIND[k]; shell((c, y, z + 1.28), (0, 0, -1), n=12, full=False, tint=tuple(a * q.uniform(.9, 1.1) for a in t), band=b)
        R.cyl((x - w / 2 - .03, y + .06, z + .085), (x + w / 2 + .03, y + .06, z + .085), .014, 'paint', YEL, 8); [R.box((x + e * (w / 2 + .03), y + .06, z + .10), (.05, .07, .06), 'steel', r=.005, seg=1) for e in (-1, 1)]          # the bar that keeps them in when the ship rolls
        R.sign('id', (x - w / 2 - .035, y + .15, z + .135), (0, 0, -1), w=.06)
    R.block(x - w / 2 - .1, x + w / 2 + .1, z - .05, z + 1.35)
ZR = Z1 - 1.42
for i, (x, k, em) in enumerate(((-9.95, 0, ()), (-7.2, 1, ((4, 3),)), (-4.62 + .55, 2, ((0, 3), (1, 3), (2, 3))), (4.07, 3, ()), (7.2, 0, ((3, 3), (4, 3))), (9.95, 4, ((0, 3), (1, 3), (2, 3), (3, 3), (4, 3), (4, 2))))): bay(x, ZR, k, empty=em)

tick(R, 'racks')
# charges in their brass cans, two tiers along the port wall
def can(c, open_=False, h=.95, r=.155):
    R.lathe(c, (0, 1, 0), [(r * .96, 0), (r, .012), (r, .10), (r * 1.03, .105), (r * 1.03, .13), (r, .135), (r, h - .14), (r * 1.03, h - .135), (r * 1.03, h - .11), (r, h - .105), (r, h - .03), (r * .94, h - .012)], 'steel', tuple(a * q.uniform(.80, 1.) for a in BRASS), 12)
    x, y, z = c
    if open_: return
    R.lathe((x, y + h - .012, z), (0, 1, 0), [(r * .94, 0), (r * .9, .02), (r * .3, .026)], 'paint', RED, 12); R.pipe([(x - .07, y + h + .005, z), (x - .06, y + h + .055, z), (x + .06, y + h + .055, z), (x + .07, y + h + .005, z)], .008, 'steel', n=5, bend=.025, k=2)
def cans(x, z0, n, s):
    """s: way to the aisle"""
    L = n * .37; zc = z0 + L / 2
    for t, y in enumerate((.10, 1.42)):
        R.box((x, y - .025, zc), (.80, .05, L + .1), 'steel', r=.006, seg=1)
        for i in range(n):
            for c in (-1, 1):
                if (i * 3 + t * 5 + (c > 0) * 2 + int(z0)) % 13 == 4: continue
                can((x + c * .185, y, z0 + .185 + i * .37))
        for h in (.38, .72): R.box((x + s * .40, y + h, zc), (.012, .035, L), 'paint', YEL, .003, seg=1)
        R.box((x + s * .407, y + .06, zc), (.02, .12, L + .1), 'paint', (.30, .31, .30), .004, seg=1)
    for z in (z0 - .06, zc, z0 + L + .06): [R.box((x + e * .42, 1.35, z), (.05, 2.7, .05), 'paint', (.30, .31, .30), .005, seg=1) for e in (-1, 1)]
    R.box((x, 2.70, zc), (.9, .04, L + .18), 'paint', (.30, .31, .30), .005, seg=1); R.block(x - .48, x + .48, z0 - .1, z0 + L + .1)
cans(X0 + .52, .75, 8, 1); cans(X0 + .52, 4.65, 8, 1); cans(X1 - .52, 5.35, 8, -1)
tick(R, 'cans')
# big rounds on their bases, two islands in chains
def island(x, z, nx, nz, sk=()):
    p = .62; w, d = nx * p, nz * p; R.box((x, .06, z), (w + .12, .12, d + .12), 'paint', (.30, .31, .30), .012); R.sign('stripes', (x, .06, z - d / 2 - .06), (0, 0, -1), w=min(1.35, w)); R.sign('stripes', (x, .06, z + d / 2 + .06), (0, 0, 1), w=min(1.35, w))
    for i in range(nx):
        for j in range(nz):
            c = (x + (i - (nx - 1) / 2) * p, .12, z + (j - (nz - 1) / 2) * p); annulus(R, c, (0, 1, 0), .275, .235, 0, .07, 'steel', n=20)
            if (i, j) in sk: continue
            t, b = KIND[(i + j * 2) % 4 if nx > 3 else 2]; shell(c, (0, 1, 0), .225, 1.75, t, b, 20); R.pipe([(c[0] - .06, 1.835, c[2]), (c[0] - .05, 1.93, c[2]), (c[0] + .05, 1.93, c[2]), (c[0] + .06, 1.835, c[2])], .009, 'steel', n=6, bend=.03, k=3)
    for e in (-1, 1):
        for f in (-1, 1): R.cyl((x + e * w / 2, .12, z + f * d / 2), (x + e * w / 2, 1.12, z + f * d / 2), .024, 'paint', YEL, 10); R.lathe((x + e * w / 2, 1.12, z + f * d / 2), (0, 1, 0), [(.024, 0), (.034, .012), (.034, .035), (.012, .05)], 'paint', YEL, 10)
    for y in (.62, 1.08):
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): P = [(x + (a[0] + (b[0] - a[0]) * t) * w / 2, y - .10 * math.sin(pi * t) * (1 if y > 1 else .6), z + (a[1] + (b[1] - a[1]) * t) * d / 2) for t in (i / 6 for i in range(7))]; R.pipe(P, .009, 'steel', n=5, bend=.05, k=1)
    R.block(x - w / 2 - .06, x + w / 2 + .06, z - d / 2 - .06, z + d / 2 + .06)
island(-5.7, 4.0, 4, 2, ((3, 0),)); island(5.4, 4.0, 4, 2)

tick(R, 'islands')
# hoist on its beam
BZ = 7.6; R.box((0, 4.02, BZ), (X1 - X0 - .1, .22, .03), 'paint', YEL, .004, seg=1); [R.box((0, y, BZ), (X1 - X0 - .1, .025, .16), 'paint', YEL, .004, seg=1) for y in (3.92, 4.13)]; [R.box((x, 4.26, BZ), (.12, .26, .12), 'paint', YEL, .004, seg=1) for x in (-11, -8.8, -4.4, 0, 4.4, 8.8, 11)]; R.sign('stripes', (3.4, 4.02, BZ - .0155), (0, 0, -1)); R.sign('stripes', (-3.4, 4.02, BZ - .0155), (0, 0, -1))
HX = -1.55; R.piece = 'Hoist'; A['pieces']['Hoist'] = [HX, 3.92, BZ]
for e in (-1, 1): R.box((HX, 3.93, BZ + e * .12), (.46, .30, .022), 'paint', DARK, .006, seg=1); [R.lathe((HX + k * .15, 3.965, BZ + e * .108), (0, 0, -e), [(.05, 0), (.05, .035), (.036, .04)], 'steel', n=16) for k in (-1, 1)]; [screw(R, (HX + k * .15, 3.965, BZ + e * .131), (0, 0, e), .018) for k in (-1, 1)]
R.lathe((HX - .34, 3.62, BZ), (1, 0, 0), [(.10, 0), (.14, .02), (.14, .20), (.17, .21), (.17, .46), (.14, .47), (.14, .64), (.09, .68)], 'paint', YEL, 22); [R.box((HX - .24 + i * .035, 3.62, BZ), (.012, .30, .30), 'paint', YEL, .003, seg=1) for i in range(5)]; R.box((HX, 3.78, BZ), (.3, .06, .2), 'paint', DARK, .006, seg=1); R.sign('id', (HX + .02, 3.62, BZ - .171), (0, 0, -1), w=.14)
for e in (-.05, .05): R.cyl((HX + e, 2.42, BZ), (HX + e, 3.5, BZ), .009, 'steel', n=6)
R.box((HX, 2.36, BZ), (.17, .20, .10), 'paint', YEL, .02); R.pipe([(HX, 2.27, BZ), (HX, 2.20, BZ), (HX + .05, 2.14, BZ), (HX, 2.09, BZ), (HX - .045, 2.13, BZ)], .017, 'steel', n=8, bend=.03); R.box((HX, 2.03, BZ), (1.0, .06, .06), 'paint', DARK, .008, seg=1); R.pipe([(HX, 2.10, BZ), (HX, 2.03, BZ)], .02, 'steel', n=8)
for e in (-.38, .38):
    for f in (-1, 1): R.pipe([(HX + e, 2.02, BZ), (HX + e, 1.92, BZ + f * .20), (HX + e, 1.66, BZ + f * .205), (HX + e, 1.55, BZ + f * .09)], .016, 'steel', n=8, bend=.05); R.box((HX + e, 1.60, BZ + f * .13), (.07, .015, .10), 'rubber', WHITE, .004, RX(f * -42), seg=1)
shell((HX - .72, 1.72, BZ), (1, 0, 0), tint=OLIVE, band=YEL)
R.pipe([(HX + .3, 3.55, BZ), (HX + .42, 3.3, BZ - .02), (HX + .40, 1.75, BZ - .28), (HX + .42, 1.45, BZ - .30)], .010, 'rubber', WHITE, n=6, bend=.2); R.box((HX + .42, 1.34, BZ - .30), (.06, .24, .05), 'plastic', YEL, .012); [R.cyl((HX + .42, 1.40 - i * .05, BZ - .325), (HX + .42, 1.40 - i * .05, BZ - .333), .012, 'plastic', c, n=8) for i, c in enumerate((GRN, DARK, RED))]; R.piece = ''; A['moves']['Hoist'] = 'runs along x between -9 and 9 on the beam; hangs still'

# lift to the guns
LZ = Z1; W2 = .82
for e in (-1, 1): R.box((e * (W2 + .08), 1.38, LZ - .05), (.16, 2.76, .30), 'paint', YEL, .012); [R.box((e * (W2 + .08), .15 + i * .3, LZ - .2015), (.16, .10, .003), 'paint', BLACK, 0) for i in range(9)]; R.box((e * (W2 - .03), 1.35, LZ + .15), (.05, 2.7, .08), 'steel', r=.005, seg=1)
R.box((0, 2.83, LZ - .05), (W2 * 2 + .32, .18, .30), 'paint', YEL, .012); R.box((0, 2.85, LZ - .215), (.9, .10, .05), 'plastic', DARK, .008); R.box((-.2, 2.85, LZ - .243), (.34, .05, .008), 'red', r=0); R.box((.24, 2.85, LZ - .243), (.28, .05, .008), 'glow', r=0)
D = 1.75; hol = (.11, .115, .12)      # shaft behind the opening
R.wall((-W2, LZ + D), (-W2, LZ), 0, 4.3, 'paint', hol); R.wall((W2, LZ), (W2, LZ + D), 0, 4.3, 'paint', hol); R.wall((W2, LZ + D), (-W2, LZ + D), 0, 4.3, 'paint', hol); R.deck(-W2, W2, LZ, LZ + D, 0, 'paint', True, hol); R.lamp((-.3, 2.5, LZ + D - .02), (.3, 2.5, LZ + D - .02), (0, 0, -1), .07)
for x in (-.55, .55): R.cyl((x, 0, LZ + D - .14), (x, 4.2, LZ + D - .14), .045, 'steel', n=12); [bx(R, (x, y, LZ + D - .06), (.16, .05, .12), 'steel', WHITE) for y in (.6, 1.8, 3.)]
for i in range(26): R.box((0, .12 + i * .14, LZ + D - .05), (.10, .05, .05), 'steel', r=.004, seg=1)
R.piece = 'Lift'; A['pieces']['Lift'] = [0, 0, LZ + .9]; R.box((0, .52, LZ + .85), (1.46, .07, 1.3), 'paint', YEL, .008); R.sign('stripes', (0, .52, LZ + .2), (0, 0, -1), w=1.05); [R.box((e * .69, .72, LZ + .85), (.06, .36, 1.3), 'paint', DARK, .008) for e in (-1, 1)]; [R.cyl((-.62, .585, LZ + z), (.62, .585, LZ + z), .03, 'steel', n=12) for z in (.35, .6, .85, 1.1, 1.35)]
for x in (-.36, .0): shell((x, .79, LZ + 1.46), (0, 0, -1), tint=KIND[2][0], band=WHITE)
[R.box((x, .66, LZ + z), (.06, .10, .08), 'rubber', WHITE, .008, seg=1) for x in (-.55, -.18, .18) for z in (.45, 1.2)]; R.piece = ''; A['moves']['Lift'] = 'rises 4 m into the shaft with its rounds, comes back empty'
for i in range(9): R.cyl((-.72, .10, LZ - .55 - i * .13), (.72, .10, LZ - .55 - i * .13), .035, 'steel', n=12)      # roller table in front of it
for e in (-1, 1): R.box((e * .76, .09, LZ - 1.06), (.06, .18, 1.42), 'paint', YEL, .006, seg=1)
R.block(-.82, .82, LZ - 1.78, LZ + .1)
cabinet(R, (1.55, 1.35, LZ - .026), (0, 0, -1), .50, .72, .16, (.30, .31, .30), 4); R.pipe([(1.55, 1.71, LZ - .10), (1.55, 3.3, LZ - .10), (.6, 3.3, LZ - .10), (.6, 2.92, LZ - .10)], .016, 'steel', n=8, bend=.08); R.screen((-1.62, 1.55, LZ - .06), (0, 0, -1), .52, .34, 'log')
R.pipe([(-1.62, 1.75, LZ - .06), (-1.62, 3.4, LZ - .06), (-.6, 3.4, LZ - .06), (-.6, 2.92, LZ - .06)], .012, 'rubber', WHITE, n=8, bend=.08)
# rails in the deck for the shell cart, and the cart
for x in (-.42, .42): R.box((x, .006, 6.0), (.06, .014, 7.6), 'steel', r=.003, seg=1)
for z in [2.4 + i * .6 for i in range(13)]: [screw(R, (x + e * .055, .001, z), (0, 1, 0), .010) for x in (-.42, .42) for e in (-1, 1)]
R.piece = 'Cart'; A['pieces']['Cart'] = [0, 0, 4.2]; R.box((0, .30, 4.2), (.86, .08, 1.5), 'paint', (.10, .20, .33), .012); [R.lathe((x + (.03 if x > 0 else -.03) * -1, .115, z), (1 if x < 0 else -1, 0, 0), [(.115, -.035), (.115, -.02), (.095, -.018), (.095, .03), (.03, .034)], 'steel', n=20) for x in (-.42, .42) for z in (3.72, 4.68)]; [R.box((e * .33, .20, z), (.10, .14, .12), 'paint', (.10, .20, .33), .006, seg=1) for e in (-1, 1) for z in (3.72, 4.68)]
for z in (3.85, 4.55): [R.box((e * .13, .40, z), (.05, .15, .08), 'rubber', WHITE, .008, RZ(e * -38), seg=1) for e in (-1, 1)]; R.box((0, .35, z), (.5, .03, .09), 'steel', r=.004, seg=1)
shell((0, .525, 4.88), (0, 0, -1), tint=OLIVE, band=YEL); [R.lathe((0, .525, z), (0, 0, 1), [(.176, 0), (.176, .04)], 'cloth', (.75, .35, .05), 18, caps=(False, False)) for z in (4.12, 4.62)]
R.pipe([(-.33, .33, 4.94), (-.33, 1.02, 5.18), (.33, 1.02, 5.18), (.33, .33, 4.94)], .018, 'steel', n=10, bend=.08); R.pipe([(-.16, 1.02, 5.18), (.16, 1.02, 5.18)], .024, 'rubber', WHITE, n=10); R.piece = ''; A['moves']['Cart'] = 'on its rails between z 3 and 8.6'; R.block(-.5, .5, 3.4, 5.25)

tick(R, 'machines')
# water: the ring main, nozzles over the racks, two big flood wheels by the door
for z, r in ((3.3, .055), (9.3, .055)):
    pline(R, (X0 + .05, 3.85, z), (X1 - .05, 3.85, z), r, RED, clamp=(0, .52, 0), step=3.9)
    for i in range(9):
        x = -10.2 + i * 2.55; R.cyl((x, 3.85, z), (x, 3.62, z), .02, 'paint', RED, 8); R.lathe((x, 3.63, z), (0, -1, 0), [(.03, 0), (.03, .03), (.012, .035), (.012, .075), (.045, .078), (.045, .084)], 'steel', BRASS, 10)
pline(R, (X0 + .15, 3.62, .5), (X0 + .15, 3.62, Z1 - .3), .075, RED, clamp=(-.12, 0, 0), step=3.5)
for k, x in enumerate((-2.9, -2.1)): R.pipe([(x, .03, .28), (x, 3.62, .28), (x - .4, 3.62, .28)] if k == 0 else [(x, .03, .28), (x, 3.62, .28), (x - .2, 3.62, .28)], .07, 'paint', RED, n=14, bend=.16); R.lathe((x, 0, .28), (0, 1, 0), [(.14, 0), (.14, .025), (.08, .03)], 'steel', n=16); bolts(R, (x, .025, .28), (0, 1, 0), .11, 6, .012); valve(R, (x, 1.25, .28), (0, 0, 1), (0, 1, 0), .072, RED, .23); gauge(R, (x, 1.85, .37), (0, 0, 1), .06); [R.box((x, y, .15), (.05, .05, .26), 'steel', r=.004, seg=1) for y in (.6, 2.4, 3.2)]
pline(R, (-2.3, 3.62, .28), (X0 + .1, 3.62, .28), .07, RED, clamp=(0, 0, -.25)); R.sign('drip1', (-2.5, .75, .028), (0, 0, 1), w=.5); R.block(-3.15, -1.85, 0, .72)
for i in range(3): extinguisher(R, (1.55 + i * .28, .35, .026), (0, 0, 1))
tick(R, 'water')
# guard's desk: what goes out is written down
DX = 3.3; R.box((DX, .95, .42), (1.35, .035, .62), 'steel', r=.006); [R.box((DX + e * .60, .47, .42), (.05, .94, .56), 'paint', (.20, .21, .20), .006, seg=1) for e in (-1, 1)]; R.box((DX + .30, .78, .42), (.5, .28, .54), 'paint', (.20, .21, .20), .008, seg=1); [R.box((DX + .30, y, .70), (.46, .12, .02), 'paint', (.30, .31, .30), .005, seg=1) for y in (.71, .85)]; [R.box((DX + .30, y, .72), (.12, .015, .02), 'steel', r=.003, seg=1) for y in (.74, .88)]; R.box((DX, .12, .42), (1.2, .03, .5), 'steel', r=.004, seg=1)
clipboard(R, (DX - .28, .968, .45), 8); mug(R, (DX + .42, .968, .30), (.55, .12, .06)); R.screen((DX, 1.62, .08), (0, 0, 1), .80, .48, 'sys'); [R.cyl((DX + .08, .968, .52), (DX + .22, .975, .55), .004, 'plastic', NAVY, n=6)]; R.block(DX - .7, DX + .7, 0, .75)
R.lathe((DX - .55, .968, .25), (0, 1, 0), [(.07, 0), (.07, .012), (.015, .018), (.012, .32)], 'steel', n=14); R.lathe((DX - .52, 1.26, .27), (.35, -1, .25), [(.025, 0), (.035, .03), (.09, .10), (.085, .10)], 'paint', GRN, 18); R.lathe((DX - .495, 1.19, .29), (.35, -1, .25), [(.07, .028), (.07, .034)], 'lamp', n=14)
for i, t in enumerate(((1, 2.0, .3), (6, 1.5, .4), None)):             # hearing protection on hooks
    x = 4.95 + i * .32; R.pipe([(x, 1.70, .026), (x, 1.70, .09), (x, 1.735, .10)], .006, 'steel', n=6, bend=.02)
    if t: R.pipe([(x - .085, 1.50, .085), (x - .085, 1.62, .085), (x, 1.705, .085), (x + .085, 1.62, .085), (x + .085, 1.50, .085)], .009, 'rubber', WHITE, n=7, bend=.09); [R.lathe((x + e * .085, 1.50, .085), (e, 0, 0), [(.045, -.03), (.05, -.02), (.05, .015), (.03, .025)], 'plastic', (.62, .05, .03) if i else YEL, 16) for e in (-1, 1)]
crate(R, (6.2, 0, .55), (.8, .42, .5), 4); crate(R, (6.22, .42, .53), (.62, .30, .42), -7, (.33, .28, .18)); crate(R, (7.1, 0, .6), (.6, .55, .55), 12, (.33, .28, .18)); R.block(5.7, 7.5, .2, .95)
# empty cans waiting to go back, one tipped over
for i in range(5): can((9.9 + (i % 3) * .36, 0, 1.0 + (i // 3) * .36), i % 2 == 0)
R.block(9.7, 10.85, .8, 1.6); M = R.M; R.M = Matrix.Translation((9.3, .16, 2.15)) @ Matrix.Rotation(math.radians(70), 4, 'Y') @ Matrix.Rotation(pi / 2, 4, 'X'); can((0, 0, 0), True); R.M = M
cabinet(R, (8.0, 1.5, .026), (0, 0, 1), .8, 1.1, .25, (.30, .31, .30), 7); cabinet(R, (X1 - .026, 1.4, 3.7), (-1, 0, 0), .7, 1.0, .22, (.30, .31, .30), 9); R.lathe((X1 - .15, 2.7, 3.7), (0, 1, 0), [(.03, -.8), (.03, 1.6)], 'steel', n=8)
tray(R, (X0 + .3, 3.98, 1.9), (X1 - .3, 3.98, 1.9), .34, 6, .40, 1); tray(R, (X0 + 1.4, 3.98, .6), (X0 + 1.4, 3.98, Z1 - .5), .26, 4, .40, 2)
tick(R, 'things')
# two rounds under inspection, with what the inspector left
IX, IZ = 4.6, 7.9; R.box((IX, .16, IZ), (1.7, .06, 1.7), 'paint', (.10, .20, .33), .01)
for e in (-1, 1):
    for f in (-1, 1): R.lathe((IX + e * .7, .13, IZ + f * .7), (0, -1, 0), [(.05, 0), (.05, .03), (.03, .04)], 'steel', n=12); R.lathe((IX + e * .7 - .02, .065, IZ + f * .7), (1, 0, 0), [(.05, 0), (.062, .005), (.062, .035), (.05, .04)], 'rubber', WHITE, 14)
for x in (-.42, .42):
    for z in (-.45, .45): R.box((IX + x, .25, IZ + z), (.46, .12, .08), 'paint', DARK, .008, seg=1); [R.box((IX + x + e * .13, .37, IZ + z), (.05, .15, .08), 'rubber', WHITE, .008, RZ(e * -38), seg=1) for e in (-1, 1)]
shell((IX - .42, .49, IZ + .70), (0, 0, -1), tint=OLIVE, band=YEL); shell((IX + .42, .49, IZ + .70), (0, 0, -1), tint=KIND[2][0], band=WHITE); R.block(IX - .9, IX + .9, IZ - .9, IZ + .9)
R.box((IX - 1.25, .16, IZ - .3), (.30, .22, .55), 'paint', RED, .012); R.pipe([(IX - 1.25, .27, IZ - .5), (IX - 1.25, .37, IZ - .46), (IX - 1.25, .37, IZ - .14), (IX - 1.25, .27, IZ - .1)], .012, 'steel', n=8, bend=.03); R.box((IX - 1.25, .275, IZ - .3), (.27, .012, .50), 'steel', r=.003, seg=1); spanner(R, (IX - 1.0, 0, IZ - .75), 35, .34); spanner(R, (IX - .95, 0, IZ - .55), 62, .24); clipboard(R, (IX - .0, .195, IZ - .62), -12); R.box((IX + 1.15, .04, IZ - .2), (.34, .03, .26), 'cloth', (.42, .20, .10), .012, RY(24))
# lamps in cages, over the aisles
for z in (2.6, 6.2, 9.0):
    for x in (-9.2, -5.6, -2.0, 2.0, 5.6, 9.2):
        if z == 9.0 and abs(x) in (9.2,): x = math.copysign(8.2, x)
        R.box((x, 4.18, z), (1.86, .10, .52), 'paint', (.62, .62, .58), .012); R.lamp((x - .86, 4.118, z), (x + .86, 4.118, z), (0, -1, 0), .40); [R.pipe([(x + k, 4.13, z - .26), (x + k, 4.05, z - .22), (x + k, 4.05, z + .22), (x + k, 4.13, z + .26)], .005, 'steel', n=4, bend=.03, k=1) for k in (-.6, -.2, .2, .6)]; [R.cyl((x + k, 4.22, z), (x + k, H, z), .012, 'steel', n=6) for k in (-.6, .6)]
for x in (-6.2, 6.2): beacon(R, x, 3.9, .22 if x < 0 else .22)
R.sign('alarm', (0, 2.70, .026), (0, 0, 1), w=.5); [R.sign(n, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .002, t) for n, x, z, w, t in (('spot1', -2.4, 1.3, 1.2, 20), ('spot2', 3.3, 6.6, 1.3, 80), ('spot1', 8.2, 7.4, 1.4, 140), ('spot2', -8.5, 7.9, 1.3, 30))]
for z in (3.05, 5.0): [R.box((x, .0025, z), (3.0, .003, .07), 'paint', YEL, 0) for x in (-5.7, 5.4)]
for x in (-1.05, 1.05): R.box((x, .0025, 5.6), (.07, .003, 7.6), 'paint', YEL, 0)
A['wish'] = ['탄약고 · 화기 엄금', '침수 밸브 1 / 2', '포탄 승강기 · 손대지 말 것', '고폭탄 / 철갑탄 / 연습탄', '반출 기록: 서명할 것', '빈 약통 반납']
A['views'] = [[(0, 1.66, .5), (-1.2, 1.35, 11)], [(-10.2, 1.7, 9.2), (3, 1.2, 4)], [(1.4, 1.6, 7.0), (-.3, 1.2, 12)], [(-.2, 1.5, 2.5), (-4.2, 1.3, .1)], [(8.4, 1.66, 2.6), (-3, 1.3, 11)], [(1.3, 1.6, 2.6), (7, .9, .2)]]
tick(R, 'lamps'); go(R, 'magazine', X0, X1, Z1, H, [(0, 1.2, LZ - .3), (0, 1.8, LZ - .5), (.4, .9, LZ - .2)])
