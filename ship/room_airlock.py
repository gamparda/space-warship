"""Airlock, deck 1: a ready room, a round-cornered double door, the chamber, and stars behind thick glass."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_deck1 import *
R = Room(27); A = R.A; X0, X1, D, H = -9., 9., 12., 3.5; ZI = 6.2; CX = 3.0; LOW, HI, FR, SPACE = (.10, .15, .17), (.74, .75, .73), (.13, .15, .17), (.006, .008, .012)
R.deck(X0, X1, 0, ZI, 0, 'floortile'); R.deck(X0, X1, 0, ZI, H, 'panel', up=False); R.floor(X0, X1, .02, ZI); R.floor(-.5, .5, -.4, .1); R.floor(-.8, .8, ZI - .1, ZI + .7); R.floor(-CX, CX, ZI + .6, D - .5)
BD = [(.12, .95, LOW, 'paint'), (1.05, 2.3, HI, 'paint'), (2.33, H, HI, 'paint')]
for a, b, h in (((X0, 0), (X1, 0), [(8.5, 9.5, 0, 2.1)]), ((X1, 0), (X1, ZI), []), ((X0, ZI), (X0, 0), []), ((X1, ZI), (CX + .7, ZI), [(.8, 4.4, .95, 2.45)]), ((-CX - .7, ZI), (X0, ZI), [(.9, 4.5, .95, 2.45)])): panels(R, a, b, BD, h, w=1.35); rail_strip(R, a, b, 1.0, .09, YEL, holes=h); rail_strip(R, a, b, .06, .12, WHITE, 'steel', holes=h)
surround(R, 'x', 0, -.22, .02, tint=LOW); leaf(R, 'SlideA', 'x', 0, -.10, 1.0, 2.1, HI, YEL)
def rr(w, h, r, n=8): return [(sx * (w / 2 - r) + r * math.cos(t), sy * (h / 2 - r) + r * math.sin(t)) for sx, sy, t0 in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 1.5 * pi)) for t in (t0 + i * pi / 2 / n for i in range(n + 1))]
def tube(secs, mat, tint=WHITE, smooth=True):
    """(outline, cx, cy, z) one after another; seen from inside when z grows and from outside when the outline grows at falling z"""
    n = len(secs[0][0]); vs = [(cx + x, cy + y, z) for o, cx, cy, z in secs for x, y in o]; R.add(vs, [[k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n] for k in range(len(secs) - 1) for i in range(n)], mat, tint, smooth=smooth)
def plate(o, cx, cy, z, face, mat, tint=WHITE): R.add([(cx + x, cy + y, z) for x, y in (o if face > 0 else o[::-1])], [list(range(len(o)))], mat, tint, smooth=False)
# ---------------------------------------------------------------- the bulkhead between ready room and chamber, 0.7 thick
def bulk(z, face, w0, h0, holes_w=1.6, hh=2.2, tint=FR):
    o, i = rr(w0, h0, .02), rr(holes_w, hh, .38); cy0, cy1 = h0 / 2, hh / 2 + .05; s = [(o, 0, cy0, z), (i, 0, cy1, z)]; tube(s if face > 0 else s[::-1], 'paint', tint, False)
def flip(secs): return secs[::-1]
bulk(ZI - .02, -1, 2 * CX + 1.42, H); bulk(ZI + .72, 1, 2 * CX, H)
hole = rr(1.6, 2.2, .38); tube([(hole, 0, 1.15, ZI - .03), (hole, 0, 1.15, ZI + .73)], 'steel')
for z, s in ((ZI - .02, -1), (ZI + .72, 1)):              # raised frame, seal, bolts, stripes
    a, b, c = rr(1.62, 2.22, .39), rr(1.70, 2.30, .43), rr(1.98, 2.58, .55); L = [(a, 0, 1.15, z), (a, 0, 1.15, z + s * .09), (b, 0, 1.15, z + s * .11), (c, 0, 1.15, z + s * .11), (c, 0, 1.15, z)]; tube(L if s > 0 else L, 'paint' , (.62, .40, .04)) if s > 0 else tube([(q[0][::-1], *q[1:]) for q in L], 'paint', (.62, .40, .04))
    for x, y in rr(1.84, 2.44, .49, 3): bolt(R, (x, 1.15 + y, z + s * .11), (0, 0, s), .015, .014)
R.box((0, .025, ZI + .35), (1.5, .05, .66), 'steel', r=.006); [R.box((0, .052, ZI + .1 + i * .10), (1.3, .006, .025), 'rubber', r=.001) for i in range(6)]
# inner door: a thick slab with a window and six dogs, standing open on its hinge against the wall
with put(R, at(-.86, 1.15, ZI - .15, -97)):
    with put(R, at(-.86, 0, 0)):
        o, i = rr(1.66, 2.26, .41), rr(1.56, 2.16, .36); tube([(i, 0, 0, .10), (o, 0, 0, .08), (o, 0, 0, -.06), (i, 0, 0, -.08)][::-1], 'paint', HI) if False else None; R.loft([[(x, y, z) for x, y in q] for q, z in ((i, -.08), (o, -.06), (o, .08), (i, .10))], 'paint', HI)
        for s in (-1, 1):
            z = .10 if s > 0 else -.08; R.lathe((0, .55, z), (0, 0, s), [(.24, -.02), (.24, .03), (.20, .04), (.175, .012), (0, .012)], 'steel', n=36); R.lathe((0, .55, z + s * .014), (0, 0, s), [(.174, 0), (0, .001)], 'plastic', (.03, .05, .06), 32, caps=(False, False)); [bolt(R, (math.cos(t) * .22, .55 + math.sin(t) * .22, z + s * .034), (0, 0, s), .009) for t in (j * pi / 5 for j in range(10))]; valve(R, (0, -.10, z), (0, 0, s), .19, RED, .12)
            for x, y in ((-.58, .7), (.58, .7), (-.58, -.1), (.58, -.1), (-.58, -.8), (.58, -.8)): R.box((x, y, z + s * .03), (.22, .09, .05), 'steel', r=.012); R.cyl((x * .85, y, z + s * .045), (0, -.10, z + s * .035), .011, 'steel', n=10)
        tube([(rr(1.60, 2.20, .38), 0, 0, .112), (rr(1.52, 2.12, .34), 0, 0, .112)], 'rubber') if False else None
for y in (.55, 1.75): R.cyl((-.93, y - .12, ZI - .16), (-.93, y + .12, ZI - .16), .040, 'steel'); R.box((-1.0, y, ZI - .09), (.18, .16, .12), 'steel', r=.012)
A['posts'] += [[-.95, ZI - .5, .14], [-1.02, ZI - 1.1, .14], [-1.10, ZI - 1.6, .14]]
# ---------------------------------------------------------------- the chamber: octagonal, ribbed, grated floor
z0, z1 = ZI + .72, D - .45; oc = [(CX, 0), (CX, 2.45), (CX - .95, 3.4), (-CX + .95, 3.4), (-CX, 2.45), (-CX, 0)]
for (xa, ya), (xb, yb) in zip(oc, oc[1:]): R.quad((xa, ya, z1), (xa, ya, z0), (xb, yb, z0), (xb, yb, z1), 'paint', (.55, .57, .57)) if False else R.add([(xa, ya, z0), (xa, ya, z1), (xb, yb, z1), (xb, yb, z0)], [[3, 2, 1, 0]] if True else [], 'paint', (.50, .53, .54), smooth=False)
R.deck(-CX, CX, z0, z1, -.10, 'rubber'); grating(R, -CX + .05, CX - .05, z0 + .02, z1 - .02, -.002, .05)
for z in (z0 + .12, z0 + 1.25, z0 + 2.4, z0 + 3.55, z1 - .12):
    for (xa, ya), (xb, yb) in zip(oc, oc[1:]):
        a, b = V((xa, ya, z)), V((xb, yb, z)); u = (b - a).normalized(); n = V((-u.y, u.x, 0)); R.box((a + b) / 2 + n * .06, ((b - a).length + .04, .12, .16), 'paint', FR, .010, Matrix((u, n, Z)).transposed()); [bolt(R, a + (b - a) * t + n * .12 + Z * q * .05, n, .009) for t in (.12, .5, .88) for q in (-1, 1)]
for i in range(4):                                        # padding between the ribs, nozzles, tether rail, hand holds
    zc = z0 + .69 + i * 1.145
    for s in (-1, 1):
        n = V((-s, 0, 0)); [R.box((s * (CX - .035), y, zc), (.07, h, .90), 'cloth', (.66, .65, .60), .032, seg=4) for y, h in ((.55, .78), (1.95, .72))]; [dot(R, (s * (CX - .071), y, zc + q * .30), n, .012) for y in (.55, 1.95) for q in (-1, 0, 1)]
        R.pipe([(s * (CX - .02), 1.28, zc - .38), (s * (CX - .13), 1.28, zc - .38), (s * (CX - .13), 1.28, zc + .38), (s * (CX - .02), 1.28, zc + .38)], .017, 'paint', YEL, n=12, bend=.05)
        c = V((s * (CX - .47), 2.93, zc)); m = V((-s, -1, 0)).normalized(); R.box(c + m * .03, (.62, .06, .74), 'steel', r=.010, rot=Matrix((Y.cross(Z) * 0 + V((m.y, -m.x, 0)), m, Z)).transposed()); [R.lathe(c + m * .06 + Z * q * .22, m, [(.05, 0), (.06, .01), (.05, .06), (.035, .06), (.03, .02), (0, .02)], 'paint', DARK, 20) for q in (-1, 1)]
    R.lamp((-.75, 3.385, zc), (.75, 3.385, zc), (0, -1, 0), .13)
for s in (-1, 1): R.lamp((s * (CX - .14), .10, z0 + .2), (s * (CX - .14), .10, z1 - .2), (-s, .2, 0), .020, 'red', False); run(R, [(s * 1.3, 3.27, z0), (s * 1.3, 3.27, z1)], .035, (WHITE, YEL)[s > 0], 'steel' if s < 0 else 'paint', 1.1)
R.cyl((-1.9, 2.32, z0), (-1.9, 2.32, z1), .014, 'steel')
for z, t in ((z0 + 1.6, YEL), (z0 + 1.75, YEL), (z0 + 2.9, RED)): R.pipe([(-1.9, 2.345, z), (-1.87, 2.31, z), (-1.9, 2.27, z), (-1.93, 2.31, z), (-1.9, 2.345, z)], .006, 'steel', n=6, bend=.01); coil(R, (-1.9, 2.10, z - .03), Z, .15, .010, 3.4, t, 'cloth')
for s in (-1, 1): R.block(s * CX - .12, s * CX + .12, z0, z1); 
with put(R, at(CX - .14, 0, z1 - .75)): R.box((-.02, 1.42, 0), (.12, .50, .36), 'paint', HI, .012); R.box((-.085, 1.52, 0), (.012, .20, .28), 'plastic', BLACK, .003); [R.box((-.093, 1.57 - j * .035, .02), (.003, .010, .20 - j * .03), 'glow', r=0) for j in range(4)]; [R.lathe((-.08, 1.30, z), -X, [(.032, 0), (.032, .012), (.026, .022), (0, .024)], 'plastic', c, 20) for z, c in ((-.08, (.05, .45, .12)), (.08, RED))]
# ---------------------------------------------------------------- outer door: two slabs that part, a great window in each, space behind
zo = z1; hw, hh = 2.3, 2.5
o, i = rr(2 * CX, 3.42, .02), rr(hw, hh, .5); tube([(o, 0, 1.71, zo), (i, 0, 1.33, zo)][::-1], 'paint', FR, False); a, b, c = rr(hw + .02, hh + .02, .5), rr(hw + .14, hh + .14, .55), rr(hw + .36, hh + .36, .66); tube([(q[::-1], 0, 1.33, z) for q, z in ((a, zo), (a, zo - .08), (b, zo - .10), (c, zo - .10), (c, zo))], 'paint', (.60, .05, .03)); [bolt(R, (x, 1.33 + y, zo - .10), -Z, .016, .016) for x, y in rr(hw + .25, hh + .25, .6, 3)]; tube([(rr(hw, hh, .5), 0, 1.33, zo - .02), (rr(hw, hh, .5), 0, 1.33, zo + .40)], 'steel')
for s in (-1, 1):
    x = s * hw / 4; R.box((x, .47, zo + .20), (hw / 2 - .01, .82, .16), 'paint', HI, .012); R.box((x, 2.36, zo + .20), (hw / 2 - .01, .46, .16), 'paint', HI, .012); [R.box((x + q * (hw / 4 - .11), 1.5, zo + .20), (.21, 1.28, .16), 'paint', HI, .012) for q in (-1, 1)]
    w = rr(hw / 2 - .40, 1.28, .10); tube([(rr(hw / 2 - .34, 1.34, .12)[::-1], x, 1.5, zo + .115), (rr(hw / 2 - .46, 1.22, .08)[::-1], x, 1.5, zo + .10), (rr(hw / 2 - .50, 1.18, .07)[::-1], x, 1.5, zo + .16)], 'steel'); [bolt(R, (x + p, 1.5 + y, zo + .105), -Z, .008) for p, y in rr(hw / 2 - .40, 1.28, .10, 1)]
    plate(rr(hw / 2 - .44, 1.24, .08), x, 1.5, zo + .22, -1, 'plastic', SPACE); R.box((s * .06, .95, zo + .10), (.05, .34, .05), 'steel', r=.012); R.sign('stripes', (x, .30, zo + .119), -Z, w=hw / 2 - .06); [R.box((s * .115, y, zo + .11), (.21, .07, .03), 'steel', r=.008) for y in (.62, 2.30)]
A['windows'] = [[[s * hw / 4, 1.5, zo + .22], [hw / 2 - .5, 1.18], [0, 0, -1]] for s in (-1, 1)]
R.lamp((-1.2, 2.86, zo - .06), (1.2, 2.86, zo - .06), (0, -.4, -1), .04, 'red', False); beacon(R, (-1.75, 2.75, zo - .02), -Z); beacon(R, (1.75, 2.75, zo - .02), -Z); hazard(R, (-1.3, zo - .30), (1.3, zo - .30), .004)
# ---------------------------------------------------------------- two long windows of the ready room, looking out past the chamber
for s in (-1, 1):
    x = s * (CX + .7 + (2.6 if s > 0 else 2.7)); wo, wi, wd = rr(3.9, 1.8, .36), rr(3.5, 1.4, .26), rr(3.36, 1.26, .20); f = lambda q: q[::-1]; tube([(f(wo), x, 1.70, ZI), (f(wo), x, 1.70, ZI - .06), (f(rr(3.6, 1.5, .29)), x, 1.70, ZI - .08), (f(wi), x, 1.70, ZI - .05)], 'paint', (.62, .40, .04)); tube([(wi, x, 1.70, ZI - .05), (wd, x, 1.70, ZI + .5)], 'steel'); plate(wd, x, 1.70, ZI + .46, -1, 'plastic', SPACE); [bolt(R, (x + p, 1.70 + y, ZI - .072), -Z, .013) for p, y in rr(3.75, 1.65, .33, 2)]; [bolt(R, (x + p, 1.7 + s_ * .825, ZI - .072), -Z, .013) for p in (-1.0, -.5, 0, .5, 1.0) for s_ in (-1, 1)]
    A['windows'].append([[x, 1.70, ZI + .46], [3.36, 1.26], [0, 0, -1]])
    for k in range(70):                                   # stars until the game puts the real sky there
        p, y, r = RN.uniform(-1.6, 1.6), RN.uniform(-.58, .58), RN.choice((.0016, .002, .002, .003, .0045)); R.add([(x + p - r, 1.7 + y, ZI + .455), (x + p, 1.7 + y - r, ZI + .455), (x + p + r, 1.7 + y, ZI + .455), (x + p, 1.7 + y + r, ZI + .455)], [[3, 2, 1, 0]], 'glow', smooth=False)
    R.pipe([(x - 1.6, .90, ZI - .02), (x - 1.6, .90, ZI - .16), (x + 1.6, .90, ZI - .16), (x + 1.6, .90, ZI - .02)], .021, 'steel', n=14, bend=.05)
for s in (-1, 1):
    for k in range(26): p, y, r = RN.uniform(-.30, .30), RN.uniform(-.54, .54), RN.choice((.0018, .0025, .004)); x = s * hw / 4 + p; R.add([(x - r, 1.5 + y, zo + .215), (x, 1.5 + y - r, zo + .215), (x + r, 1.5 + y, zo + .215), (x, 1.5 + y + r, zo + .215)], [[3, 2, 1, 0]], 'glow', smooth=False)
# ---------------------------------------------------------------- console right of the door: levers, gauges, screen
with put(R, at(2.35, 0, ZI - .30, 180)):
    R.loft([[(x, y, z) for y, z in ((0, -.26), (0, .22), (.80, .26), (.98, .06), (1.20, .0), (1.20, -.26))] for x in (-.62, .62)], 'paint', FR); R.box((0, .10, .235), (1.20, .16, .02), 'steel', r=.004); rot = Matrix.Rotation(.84, 3, 'X')
    n_ = V((0, .74, .67)); 
    for k in range(3): c = V((-.36 + k * .22, .90, .165)); R.box(c + n_ * .004, (.05, .15, .012), 'rubber', r=.002, rot=Matrix.Rotation(-.73, 3, 'X')) if False else R.lathe(c, n_, [(.045, 0), (.045, .012), (.03, .016)], 'steel', n=20); R.cyl(c, c + n_ * .13 + Y * .02 * (k - 1), .009, 'steel', n=10); R.lathe(c + n_ * .12 + Y * .02 * (k - 1), n_, [(.012, 0), (.022, .012), (.022, .03), (.012, .042)], 'plastic', (RED, YEL, (.05, .45, .12))[k], 16)
    for k in range(4): R.lathe(V((.18 + (k % 2) * .12, .85 + (k // 2) * .085, .21 - (k // 2) * .093)), n_, [(.026, 0), (.026, .008), (.02, .012), (.02, .018), (0, .02)], 'plastic', ((.05, .45, .12), RED, YEL, WHITE)[k], 16)
    [gauge(R, (-.40 + k * .27, 1.10, .035), Z, .055) for k in range(4)]
R.screen((2.35, 1.72, ZI - .055), -Z, .90, .52, 'pwr'); R.block(1.7, 3.0, ZI - .58, ZI); R.lamp((1.75, 2.12, ZI - .10), (2.95, 2.12, ZI - .10), (0, -1, -.3), .05)
with put(R, at(-2.45, 0, ZI - .03, 180)):                 # pressure cabinet left of it
    R.box((0, 1.25, .12), (1.10, 1.50, .24), 'paint', (.50, .53, .53), .014); [gauge(R, (-.36 + k * .24, 1.80, .24), Z, .085 if k < 3 else .06) for k in range(4)]; [valve(R, (-.36 + k * .24, 1.42, .24), Z, .075, (RED, (.05, .15, .55), YEL, RED)[k], .08) for k in range(4)]; [run(R, [(-.36 + k * .24, .50, .12), (-.36 + k * .24, .02, .12)], .028, (WHITE, (.08, .16, .40), YEL, WHITE)[k], 'steel' if k in (0, 3) else 'paint', .3) for k in range(4)]; [run(R, [(-.36 + k * .24, 2.0, .12), (-.36 + k * .24, H, .12)], .028, (WHITE, (.08, .16, .40), YEL, WHITE)[k], 'steel' if k in (0, 3) else 'paint', .6) for k in range(4)]; R.box((0, .98, .245), (.9, .34, .012), 'steel', r=.004); R.sign('pipe1', (-.22, 1.06, .254), Z); R.sign('pipe2', (.22, 1.06, .254), Z)
R.block(-3.05, -1.85, ZI - .32, ZI)
# ---------------------------------------------------------------- ready room: suits to the left, seats, tool wall and sledge to the right
for k in range(3):
    z = 1.25 + k * 1.25
    with put(R, at(X0, 0, z)): R.box((.03, 1.25, 0), (.05, 2.4, .95), 'steel', r=.006); R.box((.42, .03, 0), (.8, .06, .90), 'steel', r=.008); R.lamp((.36, 2.46, -.36), (.36, 2.46, .36), (.3, -1, 0), .05, on=k != 1); R.box((.20, 2.50, 0), (.40, .05, .95), 'paint', FR, .008); [R.box((.14, 1.48, q * .13), (.22, .035, .035), 'steel', r=.005) for q in (-1, 1)]; jbox(R, (.05, 1.75, .36), X, .18, .26, .08)
    if k != 1:
        with put(R, at(X0 + .50, .06, z)): suit(R, ((.86, .40, .08), 0, (.90, .88, .80))[k], ((.85, .83, .78), 0, NAVY)[k])
    else:
        with put(R, at(X0, 0, z)): cable(R, (.14, 1.35, .10), (.34, .30, .20), -.06, .014); cable(R, (.14, 1.2, .1), (.38, .10, -.22), -.08, .014)
R.block(X0, X0 + .95, .70, 4.25)
for k in range(5):                                        # fold-down seats on the front wall
    x = -7.6 + k * 1.0; R.box((x, .47, .30), (.46, .05, .42), 'cloth', (.10, .16, .20), .02, seg=3); R.box((x, .44, .28), (.42, .02, .40), 'steel', r=.004); R.box((x, .84, .06), (.46, .42, .06), 'cloth', (.10, .16, .20), .022, seg=3); [R.pipe([(x + q * .20, .20, .03), (x + q * .20, .43, .40)], .010, 'steel', n=8) for q in (-1, 1)]; [R.pipe([(x + q * .16, 1.02, .09), (x + q * .15, .70, .12), (x + q * .04, .52, .30)], .012, 'cloth', YEL, n=6, bend=.05) for q in (-1, 1)]
R.block(-7.9, -3.3, 0, .52); helmet(R, (-6.6, .497, .30), (.86, .40, .08), stripe=OFFW); folded(R, (-4.6, .497, .30), 5, NAVY, .32, .32, 5)
with put(R, at(4.6, 0, .024)):                            # tool wall: shadow board with tethered tools, thruster packs under it
    R.box((0, 1.60, .015), (4.6, 1.10, .02), 'panel', (.35, .42, .46), .004); [R.box((0, y, .03), (4.6, .03, .02), 'steel', r=.003) for y in (1.04, 2.16)]
    for k in range(12):
        x = -2.1 + k * .38; q = k % 4; R.pipe([(x, 2.05, .02), (x, 2.05, .07), (x, 2.08, .08)], .005, 'steel', n=6, bend=.01)
        if q == 0: R.cyl((x, 1.30, .06), (x, 2.0, .06), .016, 'rubber', (10, 4, .5), n=12); R.box((x, 1.98, .06), (.20, .07, .05), 'steel', r=.01)
        elif q == 1: R.box((x, 1.72, .07), (.09, .24, .08), 'plastic', YEL, .02); R.box((x, 1.52, .07), (.055, .20, .05), 'rubber', r=.015); R.lathe((x, 1.84, .07), Y, [(.035, 0), (.035, .08), (.018, .10), (.018, .16)], 'steel', n=16)
        elif q == 2: coil(R, (x, 1.80, .05), Z, .14, .010, 3.4, (RED, YEL, OFFW)[k // 4], 'cloth')
        else: R.box((x, 1.70, .05), (.022, .50, .016), 'steel', r=.004); R.lathe((x, 1.95, .042), Z, [(.05, 0), (.05, .016)], 'steel', n=6); R.lathe((x, 1.45, .042), Z, [(.038, 0), (.038, .016)], 'steel', n=6)
        cable(R, (x + .02, 2.05, .05), (x + .30, 1.12, .05), .10, .004, (14, 6, .6), k=8)
    for k in range(3):
        x = -1.5 + k * 1.5; R.box((x, .10, .26), (1.1, .05, .46), 'steel', r=.006); R.box((x, .52, .24), (.66, .74, .30), 'plastic', (.74, .73, .69), .05, seg=4); R.box((x, .55, .40), (.36, .40, .06), 'plastic', FR, .02); R.box((x, .66, .433), (.16, .05, .004), 'glow', r=0)
        for q in (-1, 1): R.box((x + q * .42, .60, .30), (.16, .16, .46), 'plastic', FR, .03); [R.lathe((x + q * .42, y, .54), Z, [(.02, 0), (.03, .04), (.026, .04), (.012, .005)], 'steel', n=14) for y in (.56, .64)]; [R.lathe((x + q * .34, y, .24), (q, 0, 0), [(.02, 0), (.032, .04), (.027, .04), (.012, .005)], 'steel', n=14) for y in (.25, .82)]
R.block(2.3, 6.9, 0, .60)
with put(R, at(7.6, 0, 3.2, 90)):                         # sledge with bottles and a crate strapped on
    for q in (-1, 1): R.pipe([(-1.05, .32, q * .30), (-.90, .05, q * .30), (.85, .05, q * .30), (1.05, .35, q * .30), (1.05, .95, q * .30)], .024, 'paint', YEL, n=12, bend=.12)
    [R.box((x, .10, 0), (.10, .04, .62), 'steel', r=.005) for x in (-.7, -.2, .3, .75)]; R.cyl((1.05, .95, -.30), (1.05, .95, .30), .022, 'rubber'); R.box((0, .14, 0), (1.7, .03, .58), 'steel', r=.004); crate(R, (-.42, .155, 0), (.72, .46, .52), OLIVE)
    for q in (-1, 1): R.lathe((.05, .30, q * .15), X, [(.08, 0), (.125, .03), (.125, .55), (.08, .65), (.03, .68), (.03, .74)], 'paint', (TEAL, OFFW)[q > 0], 24)
    [R.pipe([(x, .15, -.30), (x, .46, -.26), (x, .46, .26), (x, .15, .30)], .012, 'cloth', (.80, .42, .04), n=6, bend=.10) for x in (.25, .55)]
R.block(7.2, 8.0, 2.05, 4.35); extinguisher(R, (1.35, .55, .024), Z); R.sign('alarm', (0, 2.42, .024), Z); R.sign('alarm', (0, 2.70, ZI - .022), -Z, w=.7); R.screen((-1.7, 1.70, .045), Z, .8, .46, 'log')
for s in (-1, 1): R.lathe((s * .72, 2.95, ZI - .022), -Z, [(.08, 0), (.08, .05), (.065, .055)], 'steel', n=24); R.lathe((s * .72, 2.95, ZI - .07), -Z, [(.062, 0), (.05, .03), (0, .04)], 'red' if s < 0 else 'glow', n=20, caps=(False, False))
beacon(R, (0, 3.10, ZI - .02), -Z); hazard(R, (-1.6, ZI - .45), (1.6, ZI - .45), .001); hazard(R, (-1.6, ZI - .28), (1.6, ZI - .28), 2.62, -Z) if False else None
for z in (1.6, 4.4): beam(R, (X0, H - .14, z), (X1, H - .14, z), FR)
for z, r, t, m in ((.5, .12, (.45, .47, .48), 'paint'), (2.85, .05, (.08, .16, .40), 'paint'), (3.0, .03, WHITE, 'steel'), (3.1, .03, WHITE, 'steel'), (5.5, .07, YEL, 'paint')): run(R, [(X0 + .02, H - .36, z), (X1 - .02, H - .36, z)], r, t, m, 2., flange=0 if r > .1 else 3.4)
for x in (-7.2, -4.3, -1.4, 1.5, 4.4, 7.3):
    for z in (2.2, 3.8): R.lamp((x - 1.0, H - .16, z), (x + 1.0, H - .16, z), (0, -1, 0), .13, on=True); R.box((x, H - .08, z), (2.1, .14, .20), 'paint', (.5, .52, .52), .01)
for x, s in ((X0 + .03, 1), (X1 - .03, -1)): R.lamp((x, .16, .1), (x, .16, ZI - .1), (s, 0, 0), .018, 'red', False)
for n_, x, z, w, t in (('spot1', 0, 3.2, 1.4, 20), ('spot2', -3.4, 3., 1.1, 60), ('spot1', 4.4, 2.6, 1.2, 160), ('spot2', -6.4, 4.6, 1.2, 0)): R.sign(n_, (x, .0005, z), Y, -Z, w, .0010, t)
mug(R, (2.80, 1.20, ZI - .16), (.12, .20, .30)) if False else None
A['wish'] = ['감압 중 열지 마시오', '안쪽 문 / 바깥 문', '우주복 착용 확인', '산소 · 질소', '줄을 먼저 거시오']
A['views'] = [[[.7, 1.66, .8], [-.6, 1.4, 6.5]], [[-6.0, 1.66, 1.6], [2.6, 1.3, 6.2]], [[0, 1.62, ZI + .9], [0, 1.45, 12]], [[1.6, 1.62, 10.6], [-1.6, 1.2, 6.4]], [[2., 1.66, 4.6], [7.6, 1.1, .6]], [[-2.6, 1.66, 2.6], [-9, 1.2, 3.2]]]
finish(R, 'airlock', [(-7.9, 7.0, .8, 5.5, 0, 22), (-2.6, 2.6, ZI + .9, D - .7, 0, 12)], [(0, 1.6, -.05), (0, 1.4, ZI + .3)])
