"""The radar room of deck 5: a long dark hall of round screens."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deck5_kit import *
import deck5_kit as K
R = begin(51); RN = K.RN; A = R.A; X0, X1, Z1, H = -14.7, 14.7, 5.5, 2.9; W1, W2 = (.055, .075, .085), (.075, .105, .115); FRAME = (.05, .055, .06); COP = COPPER
B2 = [(.10, .90, W1), (.93, 1.02, BLUE), (1.05, 2.12, W2, 'cloth'), (2.15, H, W1)]
lining((X0, 0), (X1, 0), H, B2, [(-.5 - X0, .5 - X0, 0, 2.1)]); lining((X1, 0), (X1, Z1), H, B2); lining((X1, Z1), (X0, Z1), H, B2); lining((X0, Z1), (X0, 0), H, B2)
R.deck(X0, X1, 0, Z1, 0, 'rubber', tint=(1.5, 1.6, 1.7)); R.deck(X0, X1, 0, Z1, H, 'panel', up=False, tint=(.16, .18, .20)); cove([(X0, 0), (X1, 0), (X1, Z1), (X0, Z1)], (-.65, .65), (.5, .5, .5)); doorway((.16, .22, .27)); R.floor(X0, X1, 0, Z1)
ribs((-11.6, -8.4, -1.62, 1.62, 8.4, 11.6), 0, Z1, H, FRAME, .22, .12)
for a, b in ((-8.2, -1.8), (1.8, 8.2)): duct((a, H - .22, 2.7), (b, H - .22, 2.7), .52, .26, (.30, .33, .36), outs=3)
pipes(X0 + .1, X1 - .1, [(.20, 2.66, .045, 'paint', GREENP), (.32, 2.68, .03, 'paint', REDP), (.41, 2.69, .02, 'steel', COP), (.47, 2.69, .02, 'steel', WHITE)])
with at(0, 2.62, 4.7): R.box((0, 0, 0), (28.6, .012, .34), 'steel', (.4, .4, .4), .002); [R.box((0, .03, q * .17), (28.6, .07, .008), 'steel', (.4, .4, .4), .002) for q in (-1, 1)]; [cable([(-14.2, .02 + .012 * (k % 3), -.13 + k * .032), (14.2, .02 + .012 * (k % 3), -.13 + k * .032)], .011, RN.choice(((1.6, 1.6, 1.6), (2.5, 2.5, 2.5), (1, 3, 8), (7, 3, .6)))) for k in range(9)]
for x0, x1 in ((-13.9, -12.1), (-11.2, -8.9), (8.9, 11.2), (12.1, 13.9)): R.lamp((x0, H - .006, 2.2), (x1, H - .006, 2.2), (0, -1, 0), .09)
for x0, x1 in ((-7.6, -5.4), (-4.4, -2.2), (2.2, 4.4), (5.4, 7.6)): R.lamp((x0, H - .006, 1.35), (x1, H - .006, 1.35), (0, -1, 0), .035)
for a, b in ((X0 + .2, -8.7), (-8.1, -1.9), (1.9, 8.1), (8.7, X1 - .2)): redline((a, .125, .042), (b, .125, .042), (0, 0, 1)); redline((a, 2.135, Z1 - .034), (b, 2.135, Z1 - .034), (0, 0, -1))

# ---------------------------------------- a round screen: rings, bearings, echoes and the sweep are lit lines behind a dome of black glass
def scope(r, seed, tilt=None):
    q = random.Random(seed); R.lathe((0, 0, 0), (0, 0, 1), [(r * 1.16, -.05), (r * 1.18, 0), (r * 1.16, .035), (r * 1.10, .045), (r * 1.03, .030), (r, .006)], 'plastic', (.10, .11, .12), 64, caps=(True, False)); R.lathe((0, 0, 0), (0, 0, 1), [(r, .006), (r * .9, .009), (r * .6, .013), (r * .3, .015), (0, .0155)], 'ceramic', (.006, .016, .018), 64, caps=(False, False)); z = lambda k: .0165 - .0095 * k * k
    for k in (.25, .5, .75, .97): torus((0, 0, z(k)), (0, 0, 1), r * k, .0011 if k < .9 else .002, 'glow', n=56, m=4)
    for i in range(12): t = i * pi / 6; a, b = (.0, .97) if i % 3 == 0 else (.90, .97); R.pipe([(math.cos(t) * r * v, math.sin(t) * r * v, z(v)) for v in (a, (a + b) / 2, b)], .0008, 'glow', n=4, bend=.001, k=1)
    for i in range(72): t = i * pi / 36; R.box((math.cos(t) * r * 1.065, math.sin(t) * r * 1.065, .040), (.012 if i % 6 else .022, .0018, .001), 'plastic', (.8, .8, .78), 0, Matrix.Rotation(t, 3, 'Z'))
    t = q.uniform(0, 6.28); R.add([(0, 0, .019)] + [(math.cos(t + u) * r * .96, math.sin(t + u) * r * .96, z(.96) + .002) for u in (0, .035)], [[0, 1, 2]], 'glow')
    for i in range(q.randrange(6, 15)): u, v = q.uniform(0, 6.28), q.uniform(.2, .92); w = q.uniform(.004, .010); R.box((math.cos(u) * r * v, math.sin(u) * r * v, z(v)), (w * .5, w * 1.8, .003), 'glow', r=.001, seg=1, rot=Matrix.Rotation(u, 3, 'Z'))
    [bolt((math.cos(u) * r * 1.135, math.sin(u) * r * 1.135, .038), (0, 0, 1), .006) for u in [i * pi / 4 + .39 for i in range(8)]]; [R.lathe((math.cos(u) * r * 1.02, math.sin(u) * r * 1.02 - .10, .03), (0, 0, 1), [(.020, -.03), (.020, .004), (.016, .006), (.014, .026), (.012, .028)], 'plastic', (.35, .36, .36), 16) for u in (-2.2, -.94)]
def console(i):
    """a watch station; its operator looks towards -z"""
    w = 1.62; T = (.085, .10, .115); R.box((0, .36, .30), (w, .72, .58), 'paint', T, .012); R.box((0, .05, .56), (w - .06, .10, .06), 'rubber', r=.004); R.box((0, .735, .52), (w, .035, .62), 'plastic', (.16, .17, .18), .012, seg=3)
    for q in (-1, 1): s = [(0, .72), (.80, .72), (.80, .78), (.36, .92), (.16, 1.66), (.16, 1.92), (0, 1.92)]; P = [(q * w / 2 - .012 + e, y, z) for e in (0, .024) for z, y in s]; n = 7; F = [list(range(n)), list(range(n, 2 * n))[::-1]] + [[j, j + n, (j + 1) % n + n, (j + 1) % n] for j in range(n)]; R.add(P, F, 'paint', dim(T, 1.6), smooth=False); R.add(P, [f[::-1] for f in F], 'paint', dim(T, 1.6), smooth=False)
    a = math.degrees(math.atan2(.20, .74))
    with at(0, 1.29, .265, 0, -a):
        R.box((0, 0, -.02), (w - .03, .80, .035), 'paint', T, .004)
        with at(0, .01, .0): scope(.31, i)
        for q in (-1, 1):
            with at(q * .59, .20, 0): scr((0, 0, .012), (0, 0, 1), .30, .24, ('sys', 'log', 'pwr', 'tac')[(i + (q > 0)) % 4])
            with at(q * .59, -.09, -.002): knobs(.32, .20, 6, 4)
            with at(q * .59, -.30, -.002): knobs(.32, .10, 4, 1, .1)
    R.box((0, 1.79, .15), (w - .03, .24, .05), 'paint', T, .008); [R.box((-.62 + k * .138, 1.79, .178), (.10, .05, .006), 'glow' if (k * 7 + i) % 5 == 0 else 'red' if (k + i) % 11 == 0 else 'plastic', (.25, .27, .28), .002, seg=1) for k in range(10)]; R.box((0, 1.93, .22), (w, .03, .36), 'paint', dim(T, 1.6), .006); R.lamp((-.6, 1.912, .30), (.6, 1.912, .30), (0, -1, 0), .022, frame=False, on=False)
    with at(0, .885, .40, 0, 90 - 18): R.quad((-w / 2 + .02, -.18, 0), (w / 2 - .02, -.18, 0), (w / 2 - .02, .12, 0), (-w / 2 + .02, .12, 0), 'plastic', (.12, .13, .14)) if False else None
    with at(-.12, .752, .60): keyboard()
    with at(.36, .752, .62): R.lathe((0, 0, 0), (0, 1, 0), [(.06, 0), (.06, .02), (.045, .028), (.036, .030)], 'plastic', (.2, .21, .22), 28); R.lathe((0, .018, 0), (0, 1, 0), [(.034, .010), (.030, .024), (.018, .033), (0, .036)], 'ceramic', (.45, .06, .03), 22, caps=(False, False))
    f = i % 6
    with at(-.62, .752, .60, RN.uniform(-20, 20)): (headset, lambda: mug((.1, .2, .42)), lambda: paper(4), headset, clipboard, lambda: mug((.5, .2, .08)))[f]()
    with at(.64, .752, .56, RN.uniform(-30, 30)): (lambda: mug(WARM), headset, headset, lambda: paper(3, .15, .21), lambda: mug((.05, .25, .2)), pen)[f]()
    if f in (0, 3): 
        with at(.70, 1.945, .2, 20): book(.05, .22, .16, (.28, .06, .04))
    for q in (-.4, .4): cable([(q, 1.94, .08), (q + .02, 2.3, .06), (q, 2.62, .12), (q, 2.64, .62)], .012, bend=.12)
    blk(-w / 2, w / 2, 0, .84)
XS = [-7.3, -5.55, -3.8, 3.8, 5.55, 7.3]
for i, x in enumerate(XS):
    with at(x, 0, Z1 - .03, 180): console(i)
    with at(x + RN.uniform(-.1, .1), 0, Z1 - 1.32, 180 + RN.uniform(-28, 28)): chair((.05, .10, .16)); post(0, 0, .30)
# the watch officer's board on the end wall of the middle bay, behind the table
with at(0, 0, Z1 - .03, 180):
    R.box((0, 1.55, .05), (2.9, 1.5, .08), 'paint', (.03, .035, .04), .012); [R.box((q * 1.46, 1.55, .06), (.05, 1.6, .12), 'steel', (.5, .5, .5), .006) for q in (-1, 1)]
    with at(-.72, 1.58, .09): scope(.52, 40)
    scr((.72, 1.83, .11), (0, 0, 1), 1.16, .66, 'tac')
    with at(.72, 1.18, .092): knobs(1.16, .36, 14, 4)
    R.box((0, .40, .25), (2.9, .76, .46), 'paint', (.085, .10, .115), .012); [(R.box((-1.09 + k * .727, .40, .485), (.70, .66, .016), 'paint', (.12, .15, .17), .005), R.box((-1.09 + k * .727, .64, .50), (.14, .02, .02), 'steel', r=.005)) for k in range(4)]; blk(-1.45, 1.45, 0, .5)
    for x, f in ((-1.2, lambda: books(.5)), (.35, lambda: paper(5)), (.9, headset), (1.25, lambda: mug((.6, .1, .06)))):
        with at(x, .782, .26): f()
# the plot table: one great screen lying on its back, people standing round it
with at(0, 0, 2.85):
    R.lathe((0, 0, 0), (0, 1, 0), [(.55, 0), (.60, .01), (.60, .06), (.42, .10), (.36, .50), (.50, .72), (.98, .80), (1.02, .83), (1.02, .90), (.98, .925), (.93, .925)], 'paint', (.10, .12, .14), 72); torus((0, .87, 0), (0, 1, 0), 1.06, .018, 'steel', BRASS, 72, 10); [R.cyl((math.cos(t) * 1.0, .87, math.sin(t) * 1.0), (math.cos(t) * 1.06, .87, math.sin(t) * 1.06), .010, 'steel', BRASS, 10) for t in [k * pi / 6 for k in range(12)]]
    with at(0, .915, 0, 0, -90): scope(.80, 77)
    for k in range(6):
        t = k * pi / 3 + pi / 6
        with at(math.cos(t) * .86, .80, math.sin(t) * .86, 90 - math.degrees(t), 62): pass
        R.box((math.cos(t) * .54, .60, math.sin(t) * .54), (.10, .22, .02), 'steel', (.6, .6, .6), .004, Matrix.Rotation(pi / 2 - t, 3, 'Y'))
    post(0, 0, 1.06)
    for k, (t, f) in enumerate(((.5, lambda: mug(WARM)), (2.6, lambda: paper(3, .15, .21)), (4.0, headset), (5.2, pen))):
        with at(math.cos(t) * .80, .945 if k != 9 else .93, math.sin(t) * .80, t * 40): f()
R.lathe((0, H - .16, 2.85), (0, -1, 0), [(.9, -.16), (.92, 0), (.90, .03), (.84, .03), (.80, -.05), (0, -.06)], 'paint', FRAME, 64, caps=(False, False)); torus((0, H - .15, 2.85), (0, 1, 0), .86, .010, 'lamp', n=64, m=6)

# ---------------------------------------- left bay: transmitters. Racks in two rows and the copper wave guides that leave through the ceiling
for k in range(9):
    with at(-14.32 + k * .64, 0, Z1 - .03, 180): rack(.62, 2.1, .72, k)
for k in range(4):
    with at(-13.9 + k * .64, 0, .05): rack(.62, 2.1, .66, 20 + k)
def guide(P, a=.10, b=.055):
    """a square copper tube with flanges"""
    P = [V(p) for p in P]
    for p, q in zip(P, P[1:]):
        d = (q - p).normalized(); L = (q - p).length; s = (L - .001, a, b) if abs(d.x) > .5 else (a, L, b) if abs(d.y) > .5 else (a, b, L); R.box((p + q) / 2, s, 'steel', COP, .006); k = max(1, int(L / .8))
        for i in range(k + 1):
            c = p + d * min(max(L * i / k, .06), L - .06); f = (.018, a + .06, b + .06) if abs(d.x) > .5 else (a + .06, .018, b + .06) if abs(d.y) > .5 else (a + .06, b + .06, .018); R.box(c, f, 'steel', BRASS, .003)
            o = [V((0, 1, 0)), V((0, 0, 1))] if abs(d.x) > .5 else [V((1, 0, 0)), V((0, 0, 1))] if abs(d.y) > .5 else [V((1, 0, 0)), V((0, 1, 0))]; [bolt(c + d * .009 + o[0] * u * (a / 2 + .015) + o[1] * v * (b / 2 + .015), d, .005) for u in (-1, 1) for v in (-1, 1)]
    for p in P[1:-1]: R.box(p, (a + .012, a + .012, b + .012), 'steel', COP, .012)
for k in range(4): x = -13.6 + k * 1.28; z = Z1 - .50 - k * .02; guide([(x, 2.12, z), (x, 2.46 - k * .0, z), (x, 2.46, 3.4 - k * .22), (-9.0 - k * .22, 2.46, 3.4 - k * .22), (-9.0 - k * .22, H, 3.4 - k * .22)])
with at(-9.35, 0, .05):                                  # the sender itself: a klystron in its cage
    R.box((0, .22, .40), (1.1, .44, .74), 'paint', (.16, .20, .22), .012); [R.box((x, 1.18, z), (.04, 1.5, .04), 'steel', YEL if False else (.6, .6, .6), .005) for x in (-.52, .52) for z in (.06, .74)]; [R.box((0, 1.92, z), (1.08, .04, .04), 'steel', (.6, .6, .6), .005) for z in (.06, .74)]
    [R.cyl((-.5 + i * .05, .45, .745), (-.5 + i * .05, 1.92, .745), .0028, 'steel', n=5) for i in range(21)]; [R.cyl((-.52, .5 + i * .07, .749), (.52, .5 + i * .07, .749), .0028, 'steel', n=5) for i in range(20)]
    R.lathe((0, .44, .40), (0, 1, 0), [(.20, 0), (.22, .02), (.22, .10), (.12, .14), (.10, .26)] + [(r, .30 + j * .035 + h) for j in range(12) for r, h in ((.10, 0), (.19, .004), (.19, .012), (.10, .016))] + [(.10, .76), (.15, .80), (.15, .95), (.06, 1.0), (.05, 1.2), (.03, 1.22)], 'steel', COP, 40); torus((0, .98, .40), (0, 1, 0), .24, .012, 'glow', n=44, m=6); [cable([(q * .22, .47, .5), (q * .3, .8, .62), (q * .16, 1.28, .5)], .012, (9, 1.2, .5), bend=.12) for q in (-1, 1)]
    R.pipe([(.05, 1.6, .4), (.05, 2.2, .4), (.05, 2.66, .22)], .022, 'steel', COP, 14, .1); R.sign('stripes', (0, .40, .771), (0, 0, 1), w=1.08); blk(-.55, .55, 0, .78)
with at(-11.0, 0, .04): R.box((0, 1.3, .06), (.62, .84, .12), 'paint', (.42, .45, .46), .01); [R.lathe((-.18 + i * .18, 1.5, .12), (0, 0, 1), [(.07, 0), (.072, .012), (.064, .016), (.062, .010), (0, .010)], 'plastic', PALE, 26, caps=(False, False)) for i in range(3)]; [R.box((-.18 + i * .18 + .015, 1.515, .1315), (.003, .05, .002), 'plastic', (.6, .05, .02), 0, Matrix.Rotation(-.6 + i * .5, 3, 'Z')) for i in range(3)]; R.box((-.18, 1.14, .13), (.09, .20, .03), 'plastic', DARK, .006); R.box((-.18, 1.17, .17), (.03, .12, .05), 'plastic', (.6, .05, .02), .008); R.M = R.M @ Matrix.Translation((.12, 1.12, .12)); knobs(.26, .24, 4, 4)
with at(-10.35, 0, .02): extinguisher()
for q, x in ((1, -8.4), (-1, 8.4)):                      # heavy curtains keep the light of the end bays off the screens
    R.cyl((x, 2.52, .15), (x, 2.52, Z1 - .15), .016, 'steel', n=12)
    for s0, s1 in ((.18, 1.15), (3.9, 4.55)):
        n, m = 60, 8; k = (s1 - s0); G = [[(x + math.sin(i / n * 44) * (.045 + .02 * j / m), 2.50 - j / m * 2.44, s0 + k * i / n + math.sin(j / m * 3 + i) * .004) for i in range(n + 1)] for j in range(m + 1)]
        for off, fl in ((.006, 1), (-.006, -1)): R.add([(p[0] + off, p[1], p[2]) for r in G for p in r], [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i][::-fl] for j in range(m) for i in range(n)], 'cloth', (.035, .06, .13))
        [torus((x, 2.505, s0 + k * i / 9), (0, 0, 1), .022, .003, 'steel', n=14, m=5) for i in range(10)]

# ---------------------------------------- right bay: the bench where burnt out tubes are opened
def tube(r=.16):                                         # a screen tube lying on its side, neck to -x
    R.lathe((0, 0, 0), (-1, 0, 0), [(0, -.012), (r * .7, -.006), (r, .01), (r * 1.02, .04), (r * .85, .13), (r * .35, .26), (.022, .30), (.022, .46), (.028, .47), (.028, .50), (.01, .505)], 'ceramic', (.10, .16, .15), 36); torus((-.03, 0, 0), (1, 0, 0), r * 1.03, .006, 'steel', n=36, m=6); torus((-.27, 0, 0), (1, 0, 0), .05, .022, 'steel', COP, 24, 10)
with at(11.6, 0, Z1 - .03, 180):
    desk(2.9, .82, .88, (.26, .22, .17), 'plastic'); R.box((0, .888, .42), (1.5, .012, .6), 'rubber', (1.4, 3, 2.2), .004)
    with at(-.1, 1.06, .42, 20): tube(.15); [R.box((x, -.12, 0), (.03, .09, .22), 'paint', WOOD, .004) for x in (-.08, -.36)]
    with at(-1.05, .88, .30): R.box((0, .16, 0), (.40, .32, .34), 'paint', (.36, .39, .40), .012); R.box((-.09, .19, .171), (.20, .17, .006), 'ceramic', (.01, .03, .03), .004); [R.pipe([(-.18 + i * .012, .19 + .05 * math.sin(i * .75), .176) for i in range(16)], .0014, 'glow', n=4, bend=.001, k=1)]; R.M = R.M @ Matrix.Translation((.11, .16, .17)); knobs(.12, .26, 3, 5)
    with at(-.66, .88, .24): R.box((0, .075, 0), (.24, .15, .26), 'paint', (.12, .26, .30), .010); R.M = R.M @ Matrix.Translation((0, .08, .13)); knobs(.2, .11, 4, 2, .3)
    with at(.72, .894, .50, 15): R.box((0, .02, 0), (.12, .04, .14), 'steel', DARK, .006); R.pipe([(0, .04, 0), (0, .10, -.02), (0, .16, .06)], .006, 'steel', n=8); R.cyl((-.02, .10, -.02), (.05, .19, .10), .013, 'plastic', (.55, .12, .04), 14); cable([(-.03, .09, -.03), (-.12, .01, -.1), (-.2, .01, .1), (-.1, .01, .25)], .004, bend=.06)
    with at(1.1, .88, .22): desklamp(DARK)
    with at(.45, .894, .52): [R.cyl((RN.uniform(-.12, .12), .001, RN.uniform(-.1, .1)), (RN.uniform(-.12, .12), .012, RN.uniform(-.1, .1)), .004, RN.choice(('steel', 'plastic')), RN.choice((COP, REDP, WHITE)), 8) for _ in range(14)]
    with at(-.25, .894, .70, 80): driver(.12)
    with at(.0, .894, .72, 100): pliers()
    with at(0, 1.12, 0): toolboard(2.7, .86, (.34, .38, .40))
    R.lamp((-1.2, 2.12, .22), (1.2, 2.12, .22), (0, -1, 0), .05); [R.box((q * 1.1, 2.17, .11), (.03, .08, .26), 'steel', r=.004) for q in (-1, 1)]
with at(11.4, 0, Z1 - 1.32, 160): stool(); post(0, 0, .2)
with at(X1 - .03, 0, 3.6, -90):
    for y in shelf(2.6, 2.1, .52, 5):
        x = -1.1
        while x < 1.15:
            f = RN.random()
            with at(x, y, .27):
                if f < .4 and y < 1.7: R.M = R.M @ Matrix.Translation((.05, .17, 0)) @ Matrix.Rotation(-pi / 2, 4, 'Y'); tube(.13); x += .40
                elif f < .75: crate(.34, .24, .40, RN.choice(((.12, .16, .14), (.10, .14, .22), (.30, .22, .10)))); x += .40
                else: R.box((.02, .07, 0), (.24, .14, .30), 'cloth', (.36, .26, .16), .004); x += .32
with at(X1 - .03, 0, 1.25, -90): locker(.42, 1.95, .5, 4, (.10, .16, .24))
with at(9.6, 0, .03):
    desk(1.6, .6, .9, (.16, .18, .20))
    with at(-.45, .9, .28): R.box((0, .19, 0), (.26, .38, .30), 'plastic', DARK, .015); R.box((0, .30, .152), (.16, .05, .006), 'glow', r=.002); R.lathe((0, .012, .06), (0, 1, 0), [(.062, 0), (.066, .004), (.055, .12), (.058, .135), (.054, .135), (.05, .01)], 'ceramic', (.05, .04, .03), 24)
    for k in range(5):
        with at(-.15 + k * .10, .9, .22 + .06 * (k % 2), k * 50): mug(RN.choice((WARM, (.1, .2, .42), (.5, .15, .06))), False)
    with at(.5, .9, .3): paper(3)
    for y in (1.42, 1.80):
        R.box((0, y, .13), (1.5, .022, .24), 'paint', WOOD, .004)
        with at(-.70, y + .012, .13): books(1.4 if y > 1.5 else .8)
with at(13.0, 0, .05): R.box((0, 1.35, .02), (1.3, .9, .03), 'cloth', (.24, .16, .08), .004); [R.M.identity() if False else None for _ in ()]; [R.box((RN.uniform(-.5, .5), 1.35 + RN.uniform(-.32, .32), .037 + k * .0004), (RN.choice((.15, .21)), RN.choice((.10, .21, .28)), .001), 'cloth', RN.choice((PAPER, PAPER, (.9, .8, .3), (.4, .7, .9))), 0, Matrix.Rotation(RN.uniform(-.12, .12), 3, 'Z')) for k in range(13)]; [R.box((0, 1.35 + q * .455, .03), (1.34, .03, .05), 'steel', r=.003) for q in (-1, 1)]; R.sign('note2', (.42, 1.62, .046), (0, 0, 1))
with at(12.2, 0, .02): extinguisher()
# door side of the middle bay: a glass board with the plotted tracks, hooks, screens
for s in (-1, 1):
    with at(s * 4.9, 0, .04):
        R.box((0, 1.45, .05), (2.7, 1.2, .025), 'ceramic', (.010, .022, .026), .006); [R.box((0, 1.45 + q * .615, .05), (2.8, .035, .06), 'steel', (.6, .6, .6), .005) for q in (-1, 1)]; [R.box((q * 1.37, 1.45, .05), (.035, 1.2, .06), 'steel', (.6, .6, .6), .005) for q in (-1, 1)]
        [R.box((-1.2 + i * .3, 1.45, .064), (.0016, 1.1, .001), 'glow', r=0) for i in range(9)]; [R.box((0, 1.0 + i * .3, .064), (2.5, .0016, .001), 'glow', r=0) for i in range(4)]
        for k in range(4): x, y = RN.uniform(-1, .6), RN.uniform(1.05, 1.8); R.pipe([(x + j * .11, y + math.sin(j * .5 + k) * .06, .066) for j in range(6)], .0022, 'plastic', RN.choice(((.8, .35, .05), (.8, .8, .75), (.6, .1, .05))), 5, .001, 1); [R.box((x + j * .11, y + math.sin(j * .5 + k) * .06, .066), (.016, .016, .003), 'plastic', WHITE, 0) for j in range(6)]
        R.lamp((-1.3, 2.10, .12), (1.3, 2.10, .12), (0, -1, -.4), .02, frame=False, on=False); R.box((0, .80, .10), (2.7, .02, .10), 'steel', r=.004)
        for x in (-.8, -.6, .3): 
            with at(x, .811, .10, 90): pen(RN.choice(((.8, .35, .05), (.7, .7, .7), (.05, .1, .4))))
        with at(1.75, 1.0, .0): R.lathe((0, 0, .03), (0, 0, 1), [(.06, -.03), (.06, .01), (.05, .014)], 'plastic', DARK, 20); headset() if False else None
scr((-2.9, 1.62, .06), (0, 0, 1), .62, .42, 'log'); scr((2.9, 1.62, .06), (0, 0, 1), .62, .42, 'sys')
R.lathe((1.1, 2.55, .10), (0, -1, 0), [(.07, -.06), (.07, 0), (.055, .004)], 'paint', DARK, 22); R.lathe((1.1, 2.546, .10), (0, -1, 0), [(.048, 0), (.048, .05), (.036, .075), (0, .082)], 'red', n=20); A['beacons'].append([1.1, 2.45, .1]); R.box((-1.15, 2.42, .05), (.40, .12, .06), 'paint', DARK, .006); R.sign('alarm', (-1.15, 2.42, .081), (0, 0, 1), w=.36)
spots([('spot1', -10.5, 2.6, 1.3, 40), ('spot2', -4.5, 3.0, 1.2, 10), ('spot1', 5.0, 2.4, 1.3, 100), ('spot2', 11.0, 3.0, 1.2, 70)]); A['wish'] = ['레이더 조작실', '정숙', '고압: 송신 중 열지 말 것', '당직표']
A['views'] = [[(-.35, 1.66, .5), (.3, 1.15, 5.2)], [(-1.4, 1.66, 1.6), (-7.6, 1.1, 5.0)], [(1.5, 1.66, 2.0), (8.0, 1.2, 3.6)], [(-8.7, 1.66, 2.4), (-14.2, 1.3, 3.6)], [(8.8, 1.66, 2.2), (14.0, 1.1, 4.2)], [(-5.4, 1.45, 4.05), (-5.6, 1.15, 5.4)]]
bake(R, 'radar', out(), eyes(X0 + .4, X1 - .4, .4, 4.4, n=26))
