"""Coolant store of deck 1 (18 x 18 m): six cold tanks standing in a pit, a bridge between them.   bash room_run.sh coolant DIR"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_pumps import *
R = Mach(31); A = R.A; X0, X1, D_, H, PD = -8.7, 8.7, 17.4, 4.6, 2.8; ICE, STEELB, DEEP, WHT, CY = (1.10, 1.16, 1.22), (.52, .60, .66), (.07, .13, .18), (.70, .76, .79), (.04, .34, .46)
dh = [(-X0 - .7, -X0 + .7, 0, 2.2)]; Z0, Z1 = 2.6, 15.6; T = [(.12, 1.0, DEEP, 'paint'), (1.10, 2.4, WHT, 'paint'), (2.41, H, WHT, 'panel')]
for a, b, h in (((X0, 0), (X1, 0), dh), ((X1, 0), (X1, D_), ()), ((X1, D_), (X0, D_), ()), ((X0, D_), (X0, 0), ())): R.lining(a, b, H, T, h, w=1.45, skirt=CY, rib=4.35, rt=DEEP)
R.door(tint=CY)
R.deck(X0, X1, 0, Z0, 0, 'rubber', tint=(2., 2.3, 2.5)); R.deck(X0, X1, Z1, D_, 0, 'rubber', tint=(2., 2.3, 2.5)); R.floor(X0, X1, 0, Z0); R.floor(X0, X1, Z1, D_); R.floor(-.9, .9, Z0 - .3, Z1 + .3)
R.deck(X0, X1, Z0, Z1, -PD, 'floortile', tint=(.8, 1., 1.1)); R.wall((X0, Z0), (X1, Z0), -PD, 0, 'walltile', (.7, .8, .86)); R.wall((X1, Z0), (X1, Z1), -PD, 0, 'walltile', (.7, .8, .86)); R.wall((X1, Z1), (X0, Z1), -PD, 0, 'walltile', (.7, .8, .86)); R.wall((X0, Z1), (X0, Z0), -PD, 0, 'walltile', (.7, .8, .86))
for z in (Z0, Z1): R.box((0, -.08, z), (X1 - X0, .17, .16), 'steel', r=.008)
R.ceiling(X0, X1, 0, D_, H, 2.9, DEEP)
def frost(o, ax, r, a, b, amt=.03, seed=0, n=44, tint=ICE):
    """rime on a round thing between a and b along it: thick in the middle, crumbling at the edges"""
    q = np.random.default_rng(seed); K = max(5, int((b - a) / .085)); ph = q.uniform(0, 6, 8); o, ax = V(o), V(ax).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); G = []
    for i in range(K + 1):
        v = i / K; row = []
        for j in range(n):
            t = j * 2 * pi / n; e = .5 + .5 * math.sin(t * 2 + ph[0]) * math.sin(t * 5 + ph[1]); edge = min(1., (v / (.10 + .16 * e)), (1 - v) / (.08 + .2 * (1 - e))); d = amt * (edge - .22) * (.65 + .3 * math.sin(t * 9 + v * 14 + ph[2]) * math.sin(v * 23 + t * 3 + ph[3])) + q.normal(0, amt * .07); row.append(o + ax * (a + (b - a) * v) + (u * math.cos(t) + w * math.sin(t)) * (r + max(-.012, d)))
        G.append(row)
    R.loft(G, 'cloth', tint, (False, False))
def icicles(c, along, L, k, seed=0, mx=.22):
    q = random.Random(seed); c, along = V(c), V(along).normalized()
    for i in range(k): l = q.uniform(.04, mx); p = c + along * q.uniform(-L / 2, L / 2); R.lathe(p, (q.uniform(-.03, .03), -1, q.uniform(-.03, .03)), [(l * .10 + .004, -.012), (l * .085 + .003, l * .2), (l * .05 + .002, l * .55), (.0015, l)], 'ceramic', (.85, 1.02, 1.12), 8)
# ---- tanks
TK = [(s_ * 4.7, z) for z in (5.1, 9.1, 13.1) for s_ in (-1, 1)]; rt = 1.72
for i, (x, z) in enumerate(TK):
    b = -PD + .55; R.lathe((x, b, z), Y, [(.3, -.22), (.95, -.16), (1.45, .05), (rt, .42), (rt, .60), (rt + .05, .61), (rt + .05, .70), (rt, .71), (rt, 2.9), (rt + .05, 2.91), (rt + .05, 3.0), (rt, 3.01), (rt, 4.95), (rt + .05, 4.96), (rt + .05, 5.05), (rt, 5.06), (rt, 5.35), (1.45, 5.75), (.95, 5.98), (.3, 6.06)], 'paint', STEELB if i != 3 else (.60, .58, .50), 72)
    for t in (pi / 4 + k * pi / 2 for k in range(4)): R.box((x + math.cos(t) * 1.45, -PD + .55, z + math.sin(t) * 1.45), (.20, 1.1, .20), 'paint', DEEP, .012); R.box((x + math.cos(t) * 1.45, -PD + .02, z + math.sin(t) * 1.45), (.42, .04, .42), 'steel', r=.004)
    frost((x, b, z), Y, rt, .75, 2.55 + .4 * (i % 3), .045, i, 90); frost((x, b, z), Y, rt, 3.05, 3.45 + .35 * (i % 2), .035, i + 20, 80); 
    s_ = -math.copysign(1, x); f = V((x + s_ * rt, 0, z))
    # manway facing the bridge, gauge glass, name plate
    R.lathe((x + s_ * (rt - .03), 1.25, z), (s_, 0, 0), [(.33, 0), (.33, .16), (.42, .165), (.42, .21), (.41, .215), (.41, .25), (.32, .27), (.10, .30), (.0, .305)], 'paint', STEELB, 40); R.bolts((x + s_ * (rt + .22), 1.25, z), (s_, 0, 0), .37, 16, .016, .02); R.pipe([(x + s_ * (rt + .28), 1.15, z - .12), (x + s_ * (rt + .36), 1.15, z - .12), (x + s_ * (rt + .36), 1.15, z + .12), (x + s_ * (rt + .28), 1.15, z + .12)], .012, 'steel', n=10, bend=.03)
    R.box((x + s_ * (rt + .015), 2.1, z), (.03, .28, .50), 'paint', WHT, .006); R.sign('n%d' % (i + 1), (x + s_ * (rt + .031), 2.12, z - .10), (s_, 0, 0), w=.22, tint=(.05, .3, .4)); R.sign('id', (x + s_ * (rt + .031), 2.10, z + .12), (s_, 0, 0), w=.2)
    a = .55; c = V((x + s_ * math.cos(a) * (rt + .10), 1.45, z + math.sin(a) * (rt + .10))); R.cyl(c - Y * .75, c + Y * .75, .028, 'steel', n=14); [R.cyl(c + Y * q, V((x, c.y + q, z)) + (V((c.x - x, 0, c.z - z)) * .94), .022, 'steel', n=10) for q in (-.65, .65)]; d = V((s_ * math.cos(a), 0, math.sin(a))); R.box(c + d * .030, (.028, 1.1, .006) if False else (.03, 1.12, .03), 'steel', r=.004); lv = (.8, .55, .7, .15, .9, .62)[i]; R.box(c + d * .046 - Y * (.55 - .55 * lv), (.016, 1.1 * lv, .016), 'glow', r=.002)
    R.gauge((x + s_ * (rt + .03), .55, z - .62), (s_, 0, -.35), .085, lv, False)
    # top: vent, relief valve, its way into the header
    R.lathe((x, 3.2, z), Y, [(.30, 0), (.30, .12), (.38, .125), (.38, .2), (.2, .21)], 'paint', STEELB, 36); R.bolts((x, 3.4, z), Y, .34, 12, .014); hx = s_ * -2.35; R.run([(x, 3.4, z), (x, 3.78, z), (hx, 3.78, z)], .09, WHT, fl=((1, .3),), ft=STEELB); frost((x + (hx - x) * .55, 3.78, z), (1 if hx > x else -1, 0, 0), .09, -.45, .45, .035, i + 40, 26); icicles((x + (hx - x) * .55, 3.68, z), X, .8, 14, i)
    # bottom: outlet to the pit main
    R.run([(x, b - .2, z), (x, -PD + .17, z), (hx * 1.0, -PD + .17, z)], .11, WHT, fl=((1, .5),)); R.valve(((x + s_ * 1.35), -PD + .42 - .25, z), X, Y, .11, CY, hand=.2); frost((x + s_ * .6, -PD + .17, z), X, .11, -.35, .4, .05, i + 60, 26); icicles((x, b + .02, z), X, 1.6, 10, i + 9, .16)
for s_ in (-1, 1):
    hx = s_ * 2.35; R.run([(hx, 3.78, .7), (hx, 3.78, 16.7)], .16, WHT, every=3.4, ft=STEELB); R.run([(hx, -PD + .17, 3.0), (hx, -PD + .17, 15.2)], .17, WHT, every=3.4, ft=STEELB)
    for z in (3.7, 7.1, 11.1, 14.6): R.box((hx, 3.53, z), (.5, .05, .08), 'paint', DEEP, .004); [R.cyl((hx + q * .22, 3.55, z), (hx + q * .22, H - .28, z), .012, 'steel', n=6) for q in (-1, 1)]
    for k, z in enumerate((3.0, 7.2, 11.2)): frost((hx, 3.78, z), Z, .16, -.2, 1.0 + .5 * k, .05, 80 + k + s_, 30); icicles((hx, 3.60, z + .5), Z, 1.3, 22, k * 3 + s_ + 90, .30)
    frost((hx, -PD + .17, 5.5), Z, .17, 0, 3.2, .06, 95 + s_, 30)
    R.run([(s_ * 8.45, .5, .4), (s_ * 8.45, .5, 16.9)], .05, CY, every=3.8); R.run([(s_ * 8.45, .72, .4), (s_ * 8.45, .72, 16.9)], .03, WHITE, 'steel', n=12)
# ---- bridge with its arms
def arm(x0, x1, z0, z1): R.grate(x0, x1, z0, z1, 0, .042, .038)
for i in range(10): arm(-.98, .98, Z0 + .08 + i * 1.284, Z0 + .08 + (i + 1) * 1.284 - .008)
for s_ in (-1, 1): R.box((s_ * .98, -.12, (Z0 + Z1) / 2), (.08, .24, Z1 - Z0 - .1), 'paint', CY, .006)
for z in (5.1, 9.1, 13.1):
    R.box((0, -.18, z), (1.9, .12, .12), 'paint', DEEP, .006); [R.box((s_ * .85, -PD / 2 - .1, z), (.14, PD - .2, .14), 'paint', DEEP, .010) for s_ in (-1, 1)]; [R.cyl((s_ * .85, -1.7, z), (0, -.22, z), .03, 'paint', DEEP, 10) for s_ in (-1, 1)]
    for s_ in (-1, 1): a, b = sorted((s_ * 1.03, s_ * 2.78)); arm(a, b, z - .62, z + .62); [R.box(((a + b) / 2, -.10, z + q * .64), (b - a, .20, .06), 'paint', CY, .005) for q in (-1, 1)]; R.floor(a - .3, b, z - .6, z + .6); [R.rail([(s_ * 1.03, 0, z + q * .64), (s_ * 2.72, 0, z + q * .64)], tint=CY) for q in (-1, 1)]
zs = [Z0 + .1, 5.1 - .64, 5.1 + .64, 9.1 - .64, 9.1 + .64, 13.1 - .64, 13.1 + .64, Z1 - .1]
for s_ in (-1, 1): [R.rail([(s_ * 1.0, 0, a), (s_ * 1.0, 0, b)], tint=CY) for a, b in zip(zs[::2], zs[1::2])]; [R.rail([(s_ * 1.0, 0, z), (s_ * 8.6, 0, z)], tint=CY) for z in (Z0 - .1, Z1 + .1)]
for z in (Z0, Z1): R.hazard((-8.4, z + (-.32 if z == Z0 else .32)), (8.4, z + (-.32 if z == Z0 else .32)))
for z in (3.6, 7.2, 11.2, 14.8): [R.lathe((s_ * .7, -.02, z + s_ * .2), Y, [(.24 + .1 * math.sin(z), 0), (.18, .026), (.0, .032)], 'ceramic', (.9, 1.05, 1.15), 18, sx=.6, caps=(False, True)) for s_ in (-1, 1)]
icicles((.98, -.24, 9), Z, 12, 46, 3, .26); icicles((-.98, -.24, 9), Z, 12, 46, 4, .26)
# pit: water under thin ice, blue light, a dropped ladder and a pump
R.quad((X0, -PD + .03, Z0), (X0, -PD + .03, Z1), (X1, -PD + .03, Z1), (X1, -PD + .03, Z0), 'water')
for s_ in (-1, 1): R.lamp((s_ * 8.62, -1.0, 3.2), (s_ * 8.62, -1.0, 15.), (-s_, 0, 0), .05, 'glow'); R.lamp((s_ * .75, -.30, 3.0), (s_ * .75, -.30, 15.2), (0, -1, 0), .05, 'glow', False)
R.lamp((-8.2, -.6, Z1 - .02), (8.2, -.6, Z1 - .02), (0, 0, -1), .05, 'glow', False)
q = random.Random(8); [R.lathe((q.uniform(-8, 8), -PD + .02, q.uniform(3, 15)), Y, [(q.uniform(.15, .5), 0), (.14, .05), (.0, .07)], 'ceramic', (.8, .98, 1.1), 9, sx=q.uniform(.6, 1.3), caps=(False, True)) for _ in range(34)]
[R.pipe([(8.45, -PD, 3.3 + k), (8.45, 1.0, 3.3 + k), (8.62, 1.0, 3.3 + k)], .02, 'steel', n=10, bend=.08) for k in (0, .42)]; [R.cyl((8.45, -PD + .3 * i + .2, 3.3), (8.45, -PD + .3 * i + .2, 3.72), .014, 'steel', n=8) for i in range(12)]
# ---- landing at the door: cold-weather gear, controls
R.cabinet(-6.9, .03, 0, .9, 2.1, .5, (.50, .56, .60), 2); R.cabinet(-5.95, .03, 0, .9, 2.1, .5, (.50, .56, .60), 1); R.cabinet(7.9, .03, 0, .9, 2.1, .5, (.50, .56, .60), 0)
R.box((-3.2, 1.80, .05), (3.0, .09, .03), 'steel', r=.005)
def parka(x, tint, seed, long=.86):
    q = random.Random(seed); G = []; n = 30; ph = q.uniform(0, 6)
    for j in range(15):
        v = j / 14; w = .10 + .20 * min(1, v * 4.5) ** .6 + .03 * v; d = .05 + .085 * min(1, v * 3); G.append([V((x + math.cos(t) * w * (1 + .035 * math.sin(t * 7 + ph + v * 3)), 1.70 - v * long, .17 + math.sin(t) * d * (1 + .10 * math.sin(t * 5 + v * 9)) + .012 * math.sin(v * 46))) for t in (-i * 2 * pi / n for i in range(n))])
    R.loft(G, 'cloth', tint)
    for s_ in (-1, 1): R.loft([[V((x + s_ * (.25 + .06 * v) + math.cos(t) * (.075 - .02 * v), 1.52 - v * .62, .17 + .03 * v + math.sin(t) * (.075 - .015 * v) + .006 * math.sin(v * 40))) for t in (-i * pi / 7 for i in range(14))] for v in (k / 9 for k in range(10))], 'cloth', tint); R.lathe((x + s_ * .31, .90, .20), (0, -1, 0), [(.055, -.02), (.062, 0), (.062, .045), (.05, .05)], 'cloth', (.10, .10, .11), 14)
    R.ring((x, 1.66, .20), (0, 1, .5), .105, .045, 'cloth', (.85, .80, .70), 22, 8); R.box((x, 1.26, .285), (.012, .72, .010), 'steel', r=.002); [R.box((x + s_ * .13, 1.08, .278), (.15, .14, .02), 'cloth', tuple(c * .8 for c in tint), .008) for s_ in (-1, 1)]; R.box((x + .11, 1.42, .272), (.14, .035, .012), 'paint', (.95, .95, .9), .002); R.pipe([(x, 1.80, .06), (x, 1.79, .13), (x, 1.83, .14)], .007, 'steel', n=8, bend=.015)
for i, t in enumerate(((.62, .22, .03), (.62, .22, .03), (.05, .20, .32), (.62, .22, .03))): parka(-4.3 + i * .72, t, i) if i != 1 else [R.pipe([(-3.58, 1.80, .06), (-3.58, 1.79, .13), (-3.58, 1.83, .14)], .007, 'steel', n=8, bend=.015)]
R.box((-3.2, 2.08, .20), (3.0, .025, .34), 'steel', r=.004); [R.box((x, 1.99, .14), (.02, .18, .2), 'steel', r=.003) for x in (-4.6, -3.2, -1.8)]
for i in range(4): x = -4.35 + i * .62; R.lathe((x, 2.093, .20), Y, [(.13, 0), (.135, .03), (.125, .10), (.08, .15), (.0, .165)], 'plastic', (WHT, YEL, WHT, CY)[i], 26, sx=1.15); R.box((x, 2.12, .325), (.19, .06, .035), 'ceramic', (.05, .09, .12), .015)
R.box((-3.3, .42, .36), (2.6, .04, .36), 'stone', (1.7, 1.1, .6), .008); [R.box((x, .20, .36), (.05, .40, .32), 'steel', r=.004) for x in (-4.4, -3.3, -2.2)]; R.block(-4.65, -1.75, 0, .55)
for i in range(3):
    for s_ in (-1, 1): x = -4.1 + i * .7 + s_ * .07; R.lathe((x, .0, .40), Y, [(.045, .02), (.055, .10), (.052, .30), (.060, .31), (.060, .33), (.048, .33), (.046, .2)], 'rubber', (1.8, 1.8, 1.9), 16); R.box((x, .045, .46), (.095, .09, .25), 'rubber', (1.8, 1.8, 1.9), .035, seg=3)
for s_ in (-1, 1): R.box((-2.55 + s_ * .11, .462, .36), (.12, .04, .20), 'cloth', (.05, .22, .32), .018, Matrix.Rotation(s_ * .25, 3, 'Y'), 3); R.box((-2.55 + s_ * .19, .462, .32), (.05, .035, .09), 'cloth', (.05, .22, .32), .015, Matrix.Rotation(s_ * .8, 3, 'Y'), 3)
R.mug((-3.0, .442, .38), (.75, .20, .10)); R.lathe((-3.2, .442, .34), Y, [(.045, 0), (.05, .01), (.05, .20), (.035, .24), (.036, .30), (.03, .31)], 'steel', n=24)
R.M = at(4.4, 0, .06); R.box((0, .55, .28), (2.6, 1.1, .5), 'paint', DEEP, .02); R.box((0, 1.12, .32), (2.7, .035, .62), 'steel', r=.008, rot=Matrix.Rotation(.12, 3, 'X')); [R.screen((q, 1.62, .10), Z, .74, .46, k) for q, k in ((-.85, 'sys'), (.0, 'log'), (.85, 'pwr'))]; [R.gauge((-1.1 + i * .22, 1.24, .30), (0, .5, 1), .075, (.8, .55, .7, .15, .9, .62)[i], False) for i in range(6)]
for i in range(6): R.box((.35 + i * .15, 1.145, .40), (.07, .02, .12), 'plastic', DARK, .005); R.box((.35 + i * .15, 1.165, .40 + (.025 if i == 3 else -.025)), (.045, .035, .035), 'plastic', YEL if i == 3 else CY, .006)
R.clip((-.35, 1.128, .46), 8); R.mug((-1.2, 1.12, .44), (.80, .84, .86)); R.M = Matrix.Identity(4); R.block(3.0, 5.8, 0, .7); R.extinguisher((1.7, 1., .05), Z)
# ---- far landing: the dump wheel that empties everything into space
R.M = at(0, 0, 17.36, 180); R.box((0, 1.25, .10), (2.3, 2.5, .20), 'paint', (.42, .045, .03), .02); [R.sign('stripes', (0, y, .201), Z, w=2.2) for y in (.10, 2.40)]; [R.hexb((a, b, .20), Z, .02, .02) for a in (-1.08, 1.08) for b in (.25, .9, 1.6, 2.25)]
R.lathe((0, 1.25, .2), Z, [(.34, 0), (.34, .05), (.24, .08), (.20, .30), (.12, .32), (.12, .40)], 'paint', IRON, 40); R.bolts((0, 1.25, .25), Z, .29, 12, .016); R.piece = 'Dump'; A['pieces']['Dump'] = [round(q, 3) for q in R.M @ V((0, 1.25, .46))]; R.wheel((0, 1.25, .46), Z, .46, YEL, 6); R.piece = ''; R.gauge((-.8, 1.75, .20), Z, .12, .7, False); R.gauge((.8, 1.75, .20), Z, .12, .4, False); R.sign('closed', (0, 2.12, .201), Z, w=.6); R.box((.80, 1.15, .23), (.22, .30, .06), 'paint', YEL, .012); R.cyl((.80, 1.15, .26), (.80, 1.15, .31), .055, 'red', WHITE, 24, .012); R.pipe([(-.80, .70, .22), (-.80, .70, .34), (-.80, 1.3, .34), (-.80, 1.3, .22)], .018, 'steel', n=12, bend=.05); R.M = Matrix.Identity(4); R.block(-1.2, 1.2, 16.95, 17.4)
for s_ in (-1, 1): R.run([(s_ * .95, 2.5, 17.1), (s_ * .95, 3.78, 17.1), (s_ * 2.35, 3.78, 17.1), (s_ * 2.35, 3.78, 16.6)], .14, WHT, fl=((0, .4),)); frost((s_ * .95, 2.75, 17.1), Y, .14, 0, .7, .04, 120 + s_, 28); R.drum(s_ * 7.9, 16.6, tint=(.05, .28, .40)); R.drum(s_ * 7.2, 16.8, tint=(.62, .66, .68))
for i in range(5): x = 3.4 + i * .42; R.lathe((x, 0, 17.05), Y, [(.13, 0), (.14, .01), (.14, 1.15), (.10, 1.30), (.04, 1.34), (.04, 1.40), (.075, 1.40), (.075, 1.54), (.05, 1.56)], 'paint', (CY, CY, WHT, CY, (.62, .5, .05))[i], 26)
[R.box((4.24, y, 16.90), (2.2, .05, .012), 'steel', r=.003) for y in (.45, 1.0)]; R.block(3.2, 5.3, 16.85, 17.4); R.toolbox((-4.2, 0, 16.6), 14, CY, False); R.coil((-3.2, 1.6, 17.3), -Z, .28, .022, 7, (.8, 5, 7)); R.cyl((-3.2, 1.6, 17.36), (-3.2, 1.6, 17.18), .11, 'paint', RED, 22)
for s_ in (-1, 1): [R.bay((s_ * 6.2, 3.95 - .1, a), (s_ * 6.2, 3.85, a + 1.7), w=.18) for a in (6.3 + .0, 10.3)]; R.bay((s_ * 4.2 - .9, 3.4, 1.4), (s_ * 4.2 + .9, 3.4, 1.4), w=.18); R.bay((s_ * 5.2 - .9, 3.4, 16.4), (s_ * 5.2 + .9, 3.4, 16.4), w=.18)
[R.bay((0, 3.85, z), (0, 3.85, z + 1.8), w=.18) for z in (3.4, 6.7, 10., 13.3)]; R.bay((-.8, 3.4, 1.3), (.8, 3.4, 1.3), w=.18); R.tray((1.35, 3.95, .4), (1.35, 3.95, 17.), .3, 7)
for a, b, n in (((-8.4, 2.7, .23), (-1., 2.7, .23), Z), ((1., 2.7, .23), (8.4, 2.7, .23), Z), ((X0 + .23, 1.3, 1), (X0 + .23, 1.3, 16.8), X), ((X1 - .23, 1.3, 1), (X1 - .23, 1.3, 16.8), -X)): R.lamp(a, b, n, .022, 'red', False)
R.beacon(-1.6, H - .32, 1.6); R.beacon(1.8, H - .32, 16.3); R.sign('deck', (2.2, 2.55, .03), Z, w=1.1); R.sign('pipe1', (2.35 - .165, 3.78, 5.4), -X, w=.4); [R.sign(n, (x, 0, z), Y, -Z, w, .0012, t) for n, x, z, w, t in (('spot2', -2.2, 1.6, 1.4, 20), ('spot1', 2.4, 1.6, 1.3, 90), ('spot2', -2.5, 16.4, 1.4, 150))]; R.sign('note2', (3.35, 1.95, .031), Z, turn=4); R.sign('note1', (-5.8, 1.6, .552), Z, turn=-3)
A['moves'] = [dict(piece='Dump', axis='z', deg=720, note='hold E: dumps the coolant, white fog fills the pit')]; A['wish'] = ['냉각수 탱크실', '냉각수 방출 · 함장 허가', '영하 80도 · 방한복 착용', '미끄럼 주의 · 결빙', '탱크 1~6']
A['views'] = [[[-.5, 1.65, 1.0], [.4, .5, 10]], [[0, 1.65, 6.6], [4.4, .7, 9.4]], [[2.2, 1.65, 9.1], [-1.4, -1.6, 13.2]], [[.4, 1.65, 13.4], [-.4, 1.3, 17.4]], [[-1.4, 1.65, 2.2], [-4.2, 1.1, .2]], [[6.6, 1.65, 1.8], [2.0, 1.2, .3]]]
g = np.random.default_rng(3); eyes = [(g.uniform(-.7, .7), h, g.uniform(2.8, 15.4)) for h in (.8, 1.66, 2.1) for _ in range(12)] + [(g.uniform(-8, 8), h, z) for h in (.8, 1.66, 2.1) for z in (1.5, 2.2, 16.0) for _ in range(8)] + [(s_ * 2.4, h, z + q) for s_ in (-1, 1) for h in (1.0, 1.7) for z in (5.1, 9.1, 13.1) for q in (-.4, .4)]
bake(R, 'coolant', os.path.abspath(sys.argv[sys.argv.index('--') + 1]), eyes)
