"""The sensor workshop of deck 5: the great dish taken off its mount, half its petals out, under a yellow crane. Cold white, safety yellow, and a corner of blue foam that swallows every echo."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deck5_kit import *
import deck5_kit as K
R = begin(54); RN = K.RN; A = R.A; X0, X1, Z1, H = -8.7, 8.7, 11.4, 4.5; W1, W2 = (.70, .73, .74), (.36, .41, .44); FO = (.035, .10, .34)
B2 = [(.10, 1.0, W2), (1.02, 1.10, YEL), (1.12, 2.9, W1), (2.93, H, W1)]
lining((X0, 0), (X1, 0), H, B2, [(-.7 - X0, .7 - X0, 0, 2.2)]); lining((X1, 0), (X1, Z1), H, B2); lining((X1, Z1), (X0, Z1), H, B2); lining((X0, Z1), (X0, 0), H, B2)
R.deck(X0, X1, 0, Z1, 0, 'rubber', tint=(5.5, 6.2, 6.6)); R.deck(X0, X1, 0, Z1, H, 'panel', up=False, tint=(.6, .62, .64)); cove([(X0, 0), (X1, 0), (X1, Z1), (X0, Z1)], (-.85, .85)); doorway((.45, .50, .53), YEL, 1.4, 2.2); R.floor(X0, X1, 0, Z1); ribs((-5.8, -2.9, 2.9, 5.8), 0, Z1, H, (.20, .23, .25), .22, .13)
pipes(X0 + .1, X1 - .1, [(.24, 4.22, .045, 'paint', GREENP), (.36, 4.24, .03, 'paint', REDP), (.45, 4.25, .018, 'steel', COPPER)]); duct((X0 + .5, 4.12, 10.7), (X1 - .5, 4.12, 10.7), .6, .4, outs=5)
for x in (-7.2, -4.35, 0, 4.35, 7.2):
    for z in (1.7, 5.0, 8.3): R.lamp((x - .9, H - .006, z), (x + .9, H - .006, z), (0, -1, 0), .17)
for a, b, n in (((X0 + .2, .125, .042), (-1, .125, .042), (0, 0, 1)), ((1, .125, .042), (X1 - .2, .125, .042), (0, 0, 1)), ((X0 + .042, .125, .2), (X0 + .042, .125, 7.2), (1, 0, 0)), ((X1 - .042, .125, .2), (X1 - .042, .125, Z1 - .2), (-1, 0, 0)), ((-4, .125, Z1 - .042), (X1 - .2, .125, Z1 - .042), (0, 0, -1)), ((-3.6, 3.93, 1.0), (-3.6, 3.93, 10.4), (0, -1, 0)), ((3.6, 3.93, 1.0), (3.6, 3.93, 10.4), (0, -1, 0))): redline(a, b, n)

# ---------------------------------------- the dish: r^2 / 4f, twelve petals, two of them out
RR, FL = 2.05, 1.55; dz = lambda r: r * r / (4 * FL)
def petal(a0, a1, r0=.42, r1=RR):
    n, m = 10, 5; g = .006; F_, B_ = [], []
    for i in range(n + 1):
        r = r0 + (r1 - r0) * i / n
        for j in range(m + 1): t = a0 + g / r + (a1 - a0 - 2 * g / r) * j / m; F_.append(V((math.cos(t) * r, math.sin(t) * r, dz(r)))); B_.append(F_[-1] - V((0, 0, .028)))
    q = [[i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1] for i in range(n) for j in range(m)]; R.add(F_, q, 'paint', dim((.86, .87, .85))); R.add(B_, [f[::-1] for f in q], 'steel', (.72, .74, .76))
    rim = [j for j in range(m + 1)] + [i * (m + 1) + m for i in range(1, n + 1)] + [n * (m + 1) + j for j in range(m - 1, -1, -1)] + [i * (m + 1) for i in range(n - 1, 0, -1)]; k = len(rim); R.add([F_[i] for i in rim] + [B_[i] for i in rim], [[i, i + k, (i + 1) % k + k, (i + 1) % k] for i in range(k)], 'steel', (.6, .6, .6)); R.add([F_[i] for i in rim] + [B_[i] for i in rim], [[i, (i + 1) % k, (i + 1) % k + k, i + k] for i in range(k)], 'steel', (.6, .6, .6))
    am = (a0 + a1) / 2; [beam([V((math.cos(t) * r, math.sin(t) * r, dz(r) - .07)) for r in [r0 + .06 + (r1 - r0 - .12) * i / 6 for i in range(7)]], (0, 0, 1), .018, .085, 'steel', (.6, .62, .64)) for t in (am - .16, am + .16)]
    for r in (.8, 1.35, 1.9): beam([V((math.cos(t) * r, math.sin(t) * r, dz(r) - .065)) for t in [a0 + .03 + (a1 - a0 - .06) * i / 5 for i in range(6)]], (0, 0, 1), .016, .07, 'steel', (.6, .62, .64))
    [screw((math.cos(t) * r, math.sin(t) * r, dz(r) + .0005), (-math.cos(t) * r / (2 * FL), -math.sin(t) * r / (2 * FL), 1), .009) for r in (.55, 1.0, 1.5, 1.95) for t in (a0 + .05, a1 - .05)]
DC = V((0, 2.05, 6.6))
with at(DC.x, DC.y, DC.z, 180, -24):                          # looks at the door, a little up
    for k in range(12):
        if k not in (3, 4): petal(k * pi / 6, (k + 1) * pi / 6)
    torus((0, 0, dz(.42) - .03), (0, 0, 1), .42, 0, 'steel', (.7, .7, .7), 56, sq=(.05, .035)); [bolt((math.cos(t) * .42, math.sin(t) * .42, dz(.42) + .005), (0, 0, 1), .012) for t in [j * pi / 12 for j in range(24)]]
    R.lathe((0, 0, -.42), (0, 0, 1), [(.30, 0), (.32, .02), (.32, .30), (.38, .34), (.38, .42), (.34, .43), (.16, .43), (.15, .30)], 'paint', (.30, .34, .37), 48, caps=(True, False)); R.lathe((0, 0, -.1), (0, 0, 1), [(.15, 0), (0, .001)], 'rubber', BLACK, 30, caps=(False, False)); [cable([(math.cos(t) * .05, math.sin(t) * .05, -.1), (math.cos(t) * .09, math.sin(t) * .09, .14), (math.cos(t) * .24, math.sin(t) * .24 - .06, .22)], .007, c, bend=.05) for t, c in ((3.9, (9, 1.2, .5)), (4.5, (1, 3, 9)), (5.1, (8, 6, .6)), (5.6, (1.6, 1.6, 1.6)))]
    for k in range(12): t = k * pi / 6; beam([V((math.cos(t) * r, math.sin(t) * r, dz(r) - .13 - .16 * (1 - r / RR))) for r in (.34, .8, 1.3, 1.75, 2.0)], (0, 0, 1), .035, .06, 'paint', YEL); [R.cyl((math.cos(t) * r, math.sin(t) * r, dz(r) - .13 - .16 * (1 - r / RR)), (math.cos(t) * r, math.sin(t) * r, dz(r) - .03), .010, 'steel', n=8) for r in (.8, 1.3, 1.75, 2.0)]
    for r in (.95, 1.55, 2.0): torus((0, 0, dz(r) - .13 - .16 * (1 - r / RR)), (0, 0, 1), r, .016, 'paint', YEL, 72, 8)
    for k in range(3): t = k * 2 * pi / 3 + pi / 2 + pi / 3; R.cyl((math.cos(t) * 1.3, math.sin(t) * 1.3, dz(1.3)), (math.cos(t) * .12, math.sin(t) * .12, FL - .04), .018, 'steel', (.8, .8, .8), 14); R.box((math.cos(t) * 1.3, math.sin(t) * 1.3, dz(1.3) + .015), (.09, .09, .03), 'steel', r=.006, rot=Matrix.Rotation(t, 3, 'Z'))
    torus((0, 0, FL - .04), (0, 0, 1), .14, .016, 'steel', n=36, m=8); [R.cyl((math.cos(t) * .14, math.sin(t) * .14, FL - .04), (math.cos(t) * .14, math.sin(t) * .14, FL + .05), .006, 'steel', n=8) for t in (0, 2.1, 4.2)]
# its cradle
with at(DC.x, 0, DC.z + .28):
    for q in (-1, 1): R.box((q * .95, .09, .1), (.16, .16, 2.6), 'paint', YEL, .010); beam([(q * .95, .17, -.55), (q * .52, 1.88, .05)], (0, 0, 1), .10, .14, 'paint', YEL); beam([(q * .95, .17, 1.05), (q * .52, 1.88, .12)], (0, 0, 1), .10, .14, 'paint', YEL); R.box((q * .74, .95, .27), (.08, .08, 1.0), 'paint', YEL, .008); R.lathe((q * .60, 1.92, .08), (-q, 0, 0), [(.17, 0), (.17, .14), (.12, .15), (.12, .30)], 'steel', n=36); [(R.cyl((q * .95 - .04, .05, z), (q * .95 + .04, .05, z), .05, 'rubber', n=20)) for z in (-1.12, 1.32)]; R.sign('stripes', (q * .95 + q * .081, .09, .1), (q, 0, 0), w=1.2)
    R.box((0, .09, 1.2), (1.8, .14, .14), 'paint', YEL, .010); R.box((0, .09, -1.0), (1.8, .14, .14), 'paint', YEL, .010); torus((.92, 1.92, .08), (1, 0, 0), .20, .014, 'steel', n=40, m=8); [R.cyl((.92, 1.92, .08), (.92, 1.92 + math.sin(t) * .2, .08 + math.cos(t) * .2), .008, 'steel', n=8) for t in (.4, 2.5, 4.6)]; R.cyl((.72, 1.92, .08), (.93, 1.92, .08), .02, 'steel', n=12); blk(-1.05, 1.05, -1.2, 1.45)
# the crane that lifts petals: rails, bridge, hoist, a petal in the slings
for q in (-1, 1): R.box((q * 3.6, 4.06, 5.7), (.12, .22, 10.6), 'paint', YEL, .008); R.box((q * 3.6, 3.945, 5.7), (.20, .02, 10.6), 'paint', YEL, .003); [R.box((q * 3.6, 4.32, z), (.18, .34, .12), 'steel', DARK, .008) for z in (.8, 3.2, 5.6, 8.0, 10.4)]
with piece('Crane', (0, 4.0, 3.0), dict(kind='slide', axis='z', lo=1.2, hi=9.6)):
    [R.box((0, 3.80, 3.0 + q * .16), (7.3, .20, .09), 'paint', YEL, .008) for q in (-1, 1)]; [(R.box((q * 3.6, 3.80, 3.0), (.26, .20, .66), 'paint', DARK, .012), [R.cyl((q * 3.6 - .05, 3.915, 3.0 + z), (q * 3.6 + .05, 3.915, 3.0 + z), .055, 'steel', n=22) for z in (-.24, .24)]) for q in (-1, 1)]; R.sign('stripes', (-1.2, 3.80, 3.0 - .206), (0, 0, -1), w=1.8); R.sign('stripes', (1.9, 3.80, 3.0 - .206), (0, 0, -1), w=1.8)
    R.box((2.35, 3.64, 3.0), (.52, .30, .30), 'paint', (.12, .14, .15), .02); R.cyl((2.05, 3.64, 3.0), (2.62, 3.64, 3.0), .13, 'steel', (.6, .6, .6), 32); R.cyl((2.35, 3.5, 3.0), (2.35, 2.98, 3.0), .008, 'steel', n=8); R.box((2.35, 2.92, 3.0), (.10, .16, .08), 'paint', YEL, .014); torus((2.35, 2.79, 3.0), (0, 0, 1), .045, .013, 'steel', n=22, m=8, a0=-60, a1=210)
    [sag((2.35, 2.75, 3.0), (2.35 + x, 2.30, 3.0 + z), -.0, .006) for x, z in ((-.42, 0), (.42, 0))]; cable([(2.6, 3.6, 3.1), (2.75, 2.6, 3.1), (2.75, 1.45, 3.1)], .009, bend=.1); R.box((2.75, 1.33, 3.1), (.07, .26, .05), 'plastic', YEL, .012); [R.cyl((2.75, y, 3.07), (2.75, y, 3.06), .014, 'plastic', c, 14) for y, c in ((1.41, (.5, .5, .5)), (1.35, (.1, .1, .1)), (1.27, (.7, .04, .02)))]
    with at(2.35, .82, 3.35, 180, 0): pass
    with at(2.35, .52, 3.0, 180, 4): petal(pi / 2 - pi / 12, pi / 2 + pi / 12); [torus((q * .43, 1.80, dz(1.85) - .02), (1, 0, 0), .035, .008, 'steel', n=20, m=6) for q in (-1, 1)]
post(2.35, 3.0, .5)
with at(-5.2, 0, .06, 0): 
    with at(0, -.36, .52, 0, -13): petal(pi / 2 - pi / 12, pi / 2 + pi / 12); 
    [R.box((q * .30, .03, .42), (.12, .06, .5), 'paint', WOOD, .008) for q in (-1, 1)]; blk(-.6, .6, 0, .72)
# mats, and what was taken off, laid out in order
with at(-2.35, 0, 3.5, 6):
    R.box((0, .006, 0), (1.9, .012, 1.4), 'rubber', (.6, 2.2, 5), .004); post(0, 0, .75)
    R.lathe((-.55, .012, -.25), (0, 1, 0), [(.20, 0), (.21, .01), (.21, .05), (.16, .06), (.12, .22), (.10, .36), (.12, .37), (.12, .39), (.085, .39), (.08, .1)], 'steel', COPPER, 40, caps=(True, False)); R.lathe((0, .012, -.3), (0, 1, 0), [(.16, 0), (.17, .01), (.17, .06), (.13, .07), (.13, .055), (.09, .055), (.09, .02), (0, .02)], 'steel', n=40, caps=(True, False)); torus((.45, .035, -.3), (0, 1, 0), .15, .022, 'steel', n=40, m=10); [R.lathe((.45 + math.cos(t) * .15, .035, -.3 + math.sin(t) * .15), (0, 1, 0), [(0, -.026), (.018, -.018), (.026, 0), (.018, .018), (0, .026)], 'steel', n=12) for t in [k * pi / 7 for k in range(14)]]
    [bolt((-.7 + k * .08, .012, .15), (0, 1, 0), .016) for k in range(12)]; [bolt((-.7 + k * .08, .012, .26), (0, 1, 0), .012, BRASS) for k in range(12)]
    with at(.6, .012, .35, 20, 90): wrench(.34)
    with at(.38, .012, .42, 5, 90): driver(.16)
    with at(-.2, .012, .5, 80, 90): pliers()
    with at(.75, .012, -.05): paper(3, .30, .42)

# ---------------------------------------- the quiet corner: foam pyramids on three sides, a horn on a mast before them
def foam(w, h, s=.22, t=.32):
    n, m = round(w / s), round(h / s); a, b = w / n, h / m
    for i in range(n):
        for j in range(m): x, y = i * a, j * b; k = RN.uniform(.85, 1.1); R.add([(x, y, 0), (x + a, y, 0), (x + a, y + b, 0), (x, y + b, 0), (x + a / 2, y + b / 2, t * RN.uniform(.96, 1.02))], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], 'cloth', dim(FO, k), smooth=False)
FX, FZ = X0 + 4.2, 7.6
with at(X0 + .03, .12, Z1 - .03, 90): foam(Z1 - FZ, 3.6)
with at(FX, .12, Z1 - .03, 180): foam(4.2, 3.6)
R.box(((X0 + FX) / 2, .05, (FZ + Z1) / 2), (4.2, .10, Z1 - FZ), 'paint', (.10, .11, .12), .006); [R.box((X0 + .8 + k * .66, .104, (FZ + Z1) / 2 - .2), (.62, .012, 3.0), 'rubber', (1.2, 1.5, 2), .003) for k in range(5)]
R.box((FX + .04, 1.95, 10.25), (.08, 3.9, 2.3), 'paint', W2, .008); R.block(FX, FX + .08, 9.1, Z1)
with at(FX - .001, .12, 9.12, -90): foam(2.2, 3.6)
R.box((FX + .04, 1.95, 9.09), (.14, 3.9, .06), 'paint', YEL, .008); R.box(((X0 + FX) / 2, 3.86, FZ), (4.3, .16, .12), 'paint', YEL, .010); R.sign('stripes', (X0 + 2.1, 3.86, FZ - .061), (0, 0, -1), w=2.0); R.box((X0 + .10, 1.9, FZ), (.14, 3.8, .12), 'paint', YEL, .010); blk(X0, X0 + .38, FZ, Z1); blk(X0, FX, Z1 - .38, Z1)
with at(X0 + 2.0, .1, 9.4):
    [beam([(0, .62, 0), (math.cos(t) * .42, .02, math.sin(t) * .42)], (0, 1, 0), .035, .035, 'plastic', (.75, .75, .72)) for t in (.5, 2.6, 4.7)]; R.cyl((0, .5, 0), (0, 1.45, 0), .028, 'plastic', (.75, .75, .72), 20); torus((0, .9, 0), (0, 1, 0), .034, .010, 'plastic', YEL, 24, 7); post(0, 0, .42)
    with at(0, 1.55, 0, 30): P = lambda z, w, h: [(-w, -h, z), (w, -h, z), (w, h, z), (-w, h, z)]; R.loft([P(-.22, .035, .022), P(-.05, .035, .022), P(.24, .15, .11), P(.24, .145, .105), P(-.04, .03, .018)], 'steel', COPPER, (True, False)); R.box((0, 0, -.16), (.11, .085, .014), 'steel', BRASS, .003); R.cyl((0, .022, -.18), (0, .06, -.18), .010, 'steel', BRASS, 12); cable([(0, .06, -.18), (0, .14, -.24), (.02, -.4, -.12), (.03, -1.42, -.1), (.6, -1.43, -.9)], .007, bend=.1)
# ---------------------------------------- phased array: a frame of square tiles, some drawn out
with at(1.2, 0, Z1 - .03, 180):
    R.box((0, 1.65, .16), (2.6, 2.6, .30), 'paint', (.16, .18, .20), .012); [R.box((q * 1.34, 1.6, .22), (.09, 3.2, .44), 'paint', YEL, .010) for q in (-1, 1)]; blk(-1.4, 1.4, 0, .7)
    for i in range(6):
        for j in range(6):
            x, y = -1.05 + i * .42, .60 + j * .42; o = .30 if (i, j) in ((1, 1), (4, 2)) else 0
            if (i, j) in ((3, 1), (3, 2), (0, 4)): R.box((x, y, .311), (.40, .40, .004), 'rubber', BLACK, 0); [R.cyl((x + u, y + v, .312), (x + u, y + v, .335), .010, 'steel', BRASS, 10) for u in (-.12, 0, .12) for v in (-.1, .1)]; continue
            R.box((x, y, .33 + o), (.405, .405, .05), 'paint', dim((.74, .75, .72)), .006); [R.box((x - .135 + a * .09, y - .135 + b * .09, .3565 + o), (.066, .066, .004), 'steel', COPPER if (a + b) % 2 else BRASS, .001, seg=1) for a in range(4) for b in range(4)]
            if o: [R.box((x + q * .19, y, .32 + o / 2), (.012, .05, o + .02), 'steel', r=.002) for q in (-1, 1)]; [cable([(x + u, y - .1, .31), (x + u, y - .16, .31 + o / 2), (x + u, y - .1, .31 + o)], .005, c, bend=.06) for u, c in ((-.05, (9, 1.2, .5)), (.03, (1, 3, 9)))]
# ---------------------------------------- right wall: the long bench with its instruments, tool wall above
def scopebox(k=0):
    R.box((0, .15, 0), (.38, .30, .32), 'paint', (.50, .53, .53) if k % 2 else (.13, .16, .19), .012); scr((-.08, .17, .165), (0, 0, 1), .18, .15, 'sys'); [R.box((x, .006, 0), (.03, .012, .28), 'rubber', r=.003) for x in (-.15, .15)]
    with at(.12, .17, .161): knobs(.11, .23, 3, 5)
    [R.lathe((-.15 + i * .06, .045, .16), (0, 0, 1), [(.011, 0), (.011, .014), (.007, .014), (.006, .004)], 'steel', BRASS, 12) for i in range(4)]
with at(X1 - .03, 0, 6.6, -90):
    for x in (-2.1, 0, 2.1):
        with at(x, 0, 0): desk(2.08, .82, .90, (.62, .64, .62)); R.box((0, .905, .44), (1.8, .008, .62), 'rubber', (.6, 2.2, 5), .003)
    with at(0, 1.25, 0): toolboard(5.8, .95, (.50, .53, .55))
    [R.lamp((-2.7 + k * 1.9, 2.36, .26), (-1.1 + k * 1.9, 2.36, .26), (0, -1, 0), .06) for k in range(3)]; R.box((0, 2.40, .14), (6.0, .05, .30), 'steel', r=.008)
    R.box((0, .95, .06), (6.0, .10, .06), 'steel', (.6, .6, .6), .006); [R.box((-2.8 + k * .4, .95, .092), (.07, .07, .006), 'plastic', DARK, .003) for k in range(15)]
    for i, x in enumerate((-2.6, -2.15, .2, 2.5)):
        with at(x, .91, .30, RN.uniform(-6, 6)): scopebox(i)
    with at(-1.2, .91, .46):                               # gyro in its gimbals, opened
        R.lathe((0, 0, 0), (0, 1, 0), [(.15, 0), (.16, .01), (.16, .04), (.05, .05), (.03, .09)], 'steel', DARK, 32); torus((0, .27, 0), (0, 0, 1), .18, 0, 'steel', (.8, .8, .8), 48, sq=(.010, .016)); torus((0, .27, 0), (1, 0, .3), .155, 0, 'steel', BRASS, 48, sq=(.009, .014)); R.lathe((0, .27, 0), (.3, .9, 0), [(.02, -.10), (.03, -.05), (.10, -.03), (.115, -.025), (.115, .025), (.10, .03), (.03, .05), (.02, .10)], 'steel', COPPER, 40)
    with at(1.15, .91, .45, 14): R.box((0, .012, 0), (.42, .02, .30), 'paint', (.02, .16, .07), .002); [R.box((RN.uniform(-.18, .18), .03, RN.uniform(-.12, .12)), (RN.uniform(.015, .06), .014, RN.uniform(.015, .04)), 'plastic', RN.choice((BLACK, BLACK, (.5, .5, .5), (.6, .3, .05))), .001, seg=1) for _ in range(34)]; [R.box((-.19 + k * .012, .024, .142), (.006, .003, .016), 'steel', BRASS, 0) for k in range(32)]
    with at(1.55, .91, .28): desklamp(YEL)
    with at(-.45, .91, .60, 10): paper(5)
    with at(-.75, .91, .68): mug((.6, .4, .03))
    with at(.75, .912, .66, 70): wrench(.2) if False else pen()
    with at(1.9, .91, .62): crate(.22, .10, .16, (.5, .3, .03))
    with at(-1.7, .915, .66): headset()
for z in (5.2, 7.9):
    with at(X1 - 1.35, 0, z, RN.uniform(0, 90)): stool((.10, .13, .16), .66); post(0, 0, .2)
with at(X1 - .03, 0, 1.9, -90):
    for y in shelf(2.9, 2.6, .6, 6):
        x = -1.3
        while x < 1.3:
            f = RN.random()
            with at(x + .08, y, .30):
                if f < .45: crate(.34, .26, .44, RN.choice(((.12, .16, .19), (.55, .33, .03), (.10, .14, .22))))
                elif f < .65: R.lathe((0, .13, .1), (0, 0, -1), [(.13, 0), (.13, .012), (.05, .014), (.05, .20), (.13, .202), (.13, .214)], 'plastic', DARK, 28); R.lathe((0, .13, .085), (0, 0, -1), [(.05, 0), (.11, .001), (.11, .185), (.05, .186)], 'rubber', RN.choice(((9, 1.2, .5), (1, 3, 9), (1.6, 1.6, 1.6), (8, 6, .6))), 26)
                elif f < .85: R.lathe((0, .0, 0), (0, 1, 0), [(.13, 0), (.13, .03), (.10, .05), (.14, .20), (.02, .11), (0, .11)], 'steel', RN.choice((WHITE, COPPER)), 30, caps=(True, False))
                else: R.box((0, .08, 0), (.28, .16, .34), 'cloth', (.36, .26, .16), .004)
            x += .40
# left wall: racks, lockers, spare domes
for k in range(4):
    with at(X0 + .03, 0, 4.0 + k * .66, 90): rack(.62, 2.1, .7, 60 + k, (.20, .23, .25))
with at(X0 + .03, 0, 1.75, 90):
    R.box((0, .28, .65), (2.6, .10, 1.3), 'paint', YEL, .010); [R.box((x, .12, z), (.12, .24, .12), 'paint', YEL, .008) for x in (-1.15, 1.15) for z in (.1, 1.2)]; blk(-1.3, 1.3, 0, 1.3)
    for x, r in ((-.62, .56), (.62, .50)): R.lathe((x, .33, .65), (0, 1, 0), [(r, 0), (r + .02, .01), (r + .02, .05), (r, .06)] + [(r * math.cos(k * pi / 20), .10 + r * 1.15 * math.sin(k * pi / 20)) for k in range(11)], 'ceramic', (.82, .83, .80), 52); [bolt((x + math.cos(t) * (r + .02), .36, .65 + math.sin(t) * (r + .02)), (math.cos(t), 0, math.sin(t)), .009) for t in [k * pi / 8 for k in range(16)]]
    R.box((0, 2.05, .16), (2.4, .03, .30), 'steel', r=.005); [cyl_ for cyl_ in ()]; [torus((-.95 + k * .38, 1.72, .10 + .02 * (k % 2)), (0, 0, 1), .14, .022, 'rubber', c, 34, 9) for k, c in enumerate(((1.6, 1.6, 1.6), (9, 1.2, .5), (1.6, 1.6, 1.6), (1, 3, 9), (8, 6, .6), (1.6, 1.6, 1.6)))]; [R.cyl((-.95 + k * .38, 1.84, 0), (-.95 + k * .38, 1.84, .16), .010, 'steel', n=10) for k in range(6)]
    for x in (-.9, -.45, .1, .6): 
        with at(x, 2.065, .16): crate(.36, .22, .26, RN.choice(((.12, .16, .19), (.55, .33, .03))))
# far right: test stand with a spinning radar bar under a cage, cylinders of dry gas
with at(5.4, 0, Z1 - .03, 180):
    desk(2.6, .8, .90, (.62, .64, .62)); [R.box((q, 1.75, .06), (.5, .3, .10), 'steel', r=.006) for q in (-.6, .55)]; scr((-.6, 1.75, .14), (0, 0, 1), .95, .55, 'tac'); scr((.55, 1.75, .14), (0, 0, 1), .95, .55, 'sys')
    with at(-.55, .90, .42): R.lathe((0, 0, 0), (0, 1, 0), [(.20, 0), (.20, .03), (.09, .05), (.07, .16)], 'paint', (.13, .16, .19), 32)
    with piece('Bar', (-.55, 1.06, .42), dict(kind='spin', axis=[0, 1, 0], rpm=24)): R.lathe((-.55, 1.06, .42), (0, 1, 0), [(.05, 0), (.05, .05)], 'steel', n=20); R.box((-.55, 1.15, .42), (.80, .11, .07), 'paint', (.82, .83, .80), .018, Matrix.Rotation(.5, 3, 'Y'), 3)
    with at(.45, .90, .34): scopebox(1)
    with at(.95, .90, .40): paper(3)
    with at(1.1, .9, .62): mug((.1, .2, .45), False)
for k in range(3):
    p = (7.35 + k * .32, 0, Z1 - .28); R.lathe(p, (0, 1, 0), [(.125, 0), (.13, .01), (.13, 1.20), (.10, 1.30), (.05, 1.34), (.05, 1.40), (.07, 1.40), (.07, 1.50), (.02, 1.52)], 'paint', ((.10, .30, .17), (.35, .37, .38), (.10, .30, .17))[k], 28); R.cyl((p[0], 1.46, p[2]), (p[0], 1.46, p[2] - .11), .014, 'steel', BRASS, 12); post(p[0], p[2], .14)
[R.box((7.67, y, Z1 - .28), (1.0, .05, .30), 'steel', r=.004) for y in (.4, 1.05)]
# by the door
with at(-2.35, 0, .03): R.box((0, 1.65, .02), (1.5, .95, .03), 'cloth', (.24, .16, .08), .004); [R.box((RN.uniform(-.58, .58), 1.65 + RN.uniform(-.34, .34), .037 + k * .0004), (RN.choice((.15, .21, .3)), RN.choice((.10, .21, .28)), .001), 'cloth', RN.choice((PAPER, PAPER, (.9, .8, .3), (.35, .55, .8))), 0, Matrix.Rotation(RN.uniform(-.1, .1), 3, 'Z')) for k in range(14)]; R.sign('note3', (.4, 1.92, .046), (0, 0, 1))
with at(3.9, 0, .03): locker(.45, 2.0, .5, 5, (.45, .50, .53))
with at(-1.35, 0, .03): extinguisher()
scr((1.95, 1.66, .06), (0, 0, 1), .80, .46, 'log'); R.box((-1.35, 2.42, .05), (.40, .12, .06), 'paint', DARK, .006); R.sign('alarm', (-1.35, 2.42, .081), (0, 0, 1), w=.36); R.lathe((1.3, 2.6, .12), (0, -1, 0), [(.07, -.06), (.07, 0), (.055, .004)], 'paint', DARK, 22); R.lathe((1.3, 2.596, .12), (0, -1, 0), [(.048, 0), (.048, .05), (.036, .075), (0, .082)], 'red', n=20); A['beacons'].append([1.3, 2.5, .12])
with at(3.75, 0, 6.3, -78):                                 # tool trolley
    R.box((0, .45, 0), (.72, .72, .44), 'paint', (.55, .05, .03), .014); [(R.box((0, .20 + k * .125, .228), (.66, .112, .014), 'paint', (.62, .07, .04), .004), R.box((0, .235 + k * .125, .242), (.56, .014, .016), 'steel', r=.004)) for k in range(5)]; R.box((0, .835, 0), (.76, .05, .48), 'rubber', WHITE, .012); [(R.cyl((x - .02, .045, z), (x + .02, .045, z), .045, 'rubber', n=18)) for x in (-.29, .29) for z in (-.16, .16)]; R.pipe([(.36, .75, -.16), (.45, .80, -.16), (.45, .80, .16), (.36, .75, .16)], .012, 'steel', n=10, bend=.04); post(0, 0, .42)
    with at(-.2, .862, .02, 20, 90): wrench(.28)
    with at(-.05, .862, .05, -15, 90): hammer()
    with at(.2, .862, -.02, 40, 90): driver()
spots([('spot1', -4.4, 5.6, 1.5, 40), ('spot2', 3.8, 8.8, 1.3, 10), ('spot1', 5.8, 3.9, 1.3, 120)]); A['wish'] = ['센서 정비실', '무반향실: 폼에 손대지 말 것', '크레인 아래 서지 말 것', '정전기 주의']
A['views'] = [[(-.4, 1.66, .5), (.3, 1.9, 7.0)], [(5.0, 1.66, 2.2), (-3.5, 1.6, 7.6)], [(-3.4, 1.66, 5.6), (-7.2, 1.5, 10.8)], [(3.2, 1.66, 9.0), (8.6, 1.2, 5.0)], [(-3.0, 1.66, 9.2), (3.2, 1.5, 10.6)], [(-3.6, 1.66, 6.3), (-8.4, 1.1, 2.2)]]
bake(R, 'sensors', out(), eyes(X0 + .5, X1 - .6, .5, Z1 - .6, (.4, 1.1, 1.66, 2.6), n=24))
