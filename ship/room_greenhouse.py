"""Greenhouse, deck 4: salad on lit shelves, tomatoes on strings, a bed of herbs with small trees, and a bench under the oldest one."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_more import *
R = Room(47); A = R.A; X0, X1, D, H = -11.7, 11.7, 11.4, 4.2; q = random.Random(8); LOW, HI, FR, WOODC, SOIL = (.16, .27, .18), (.80, .83, .76), (.13, .20, .15), (.38, .22, .10), (.060, .038, .024)
A['tone'] = dict(glow=(1., .42, .80, 1.))                  # the growing lamps are pink
shell(R, X0, X1, D, H, LOW, HI, FR, 'floortile', (3.0, 2.8, 2.4), (.86, .88, .84), (.50, .62, .30), 1.0, 2.1, ribs=3.8, w=1.9)
U = lambda a, b: q.uniform(a, b)
class Leaves:                                              # many leaves in one go: four triangles each, folded along the middle
    def __init__(s, tint, mat='plastic'): s.v, s.f, s.t, s.m = [], [], tint, mat
    def blade(s, p, d, l, w, drop=.3):
        p, d = V(p), V(d).normalized(); r = d.cross(Y); r = (r if r.length > .05 else V((1, 0, 0))).normalized(); up = r.cross(d); m = p + d * l * .52 + up * l * .06; n = len(s.v); s.v += [p, m - r * w + up * w * .35, m, m + r * w + up * w * .35, p + d * l - Y * l * drop]; s.f += [[n, n + 2, n + 1], [n, n + 3, n + 2], [n + 1, n + 2, n + 4], [n + 2, n + 3, n + 4]]
    def done(s): R.add(s.v, s.f, s.m, s.t) if s.f else None
def green(t, k=.25): f = U(1 - k, 1 + k); return (t[0] * f * U(.85, 1.15), t[1] * f, t[2] * f)
def lettuce(x, y, z, s, t):
    L = Leaves(green(t)); a0 = U(0, 6)
    for n, e, l in ((5, 1.15, .62), (6, .75, .88), (6, .32, 1.)):
        for i in range(n): a = a0 + i * 2 * pi / n + e * 3 + U(-.2, .2); L.blade((x, y, z), (math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)), s * l * U(.85, 1.1), s * l * .42, .10)
    L.done()
def ball(p, r, tint, n=8): R.lathe(V(p) - Y * r, Y, [(r * math.sin(t), r - r * math.cos(t)) for t in (0.05, .7, 1.35, 2.0, 2.6, 3.05)], 'ceramic', tint, n, caps=(False, False))
def stalk(P, r, tint=(.16, .30, .08), mat='plastic', n=5): R.pipe(P, r, mat, tint, n=n, bend=.02, k=1, caps=False)
KINDS = ((.10, .34, .05), (.20, .44, .08), (.26, .05, .08), (.07, .26, .07))
# ---------------------------------------------------------------- shelves of salad on the left, each with its own lamp
def shelves(xa, xb, z, k0):
    L = xb - xa; c = (xa + xb) / 2
    for x in np.linspace(xa, xb, 5):
        for s in (-1, 1): R.box((x, 1.42, z + s * .46), (.05, 2.84, .05), 'steel', (.9, .9, .9), .004, seg=1)
        R.box((x, 2.82, z), (.05, .05, .92), 'steel', r=.004, seg=1)
    for l, y in enumerate((.42, 1.18, 1.94)):
        R.box((c, y, z), (L, .05, .94), 'steel', (.8, .8, .8), .006, seg=1); R.box((c, y + .085, z), (L - .08, .12, .84), 'plastic', (.86, .88, .86), .010, seg=1); box0(R, (c, y + .1455, z), (L - .12, .003, .80), 'plastic', (.95, .97, .95)); R.pipe([(xa + .02, y + .09, z - .47), (xb - .02, y + .09, z - .47)], .014, 'plastic', (.05, .16, .42), n=8)
        n = int((L - .3) / .27); t = KINDS[(l + k0) % 4]; young = (l + k0) % 3 == 0
        for i in range(n):
            for s in (-1, 1):
                if q.random() < .04: continue
                lettuce(xa + .22 + i * .27, y + .148, z + s * .20 + U(-.01, .01), U(.19, .25) * (.62 if young and i > n * .5 else 1), KINDS[(l + k0 + (i // 9)) % 4])
        for s in (-1, 1): R.box((c, y + .70, z + s * .2), (L - .1, .025, .10), 'paint', WHITE, .004, seg=1); R.lamp((xa + .12, y + .682, z + s * .2), (xb - .12, y + .682, z + s * .2), (0, -1, 0), .06, 'glow', False)
        for i in range(5): R.box((xa + .8 + i * L / 5, y + .085, z + (.427)), (.13, .05, .004), 'cloth', CREAM, 0)
    R.box((xa - .10, .32, z), (.14, .6, .5), 'plastic', (.05, .16, .42), .02); R.pipe([(xa - .10, .6, z), (xa - .10, 2.05, z - .3), (xa + .03, 2.03, z - .47)], .018, 'plastic', (.05, .16, .42), n=8, bend=.08); R.block(xa - .2, xb + .05, z - .5, z + .5)
shelves(-10.9, -2.1, 2.7, 0); shelves(-10.9, -2.1, 5.5, 2)
# ---------------------------------------------------------------- tomatoes, beans and peppers on strings on the right
def vines(xa, xb, z, kind):
    L = xb - xa; c = (xa + xb) / 2
    for s in (-1, 1): R.box((c, .27, z + s * .36), (L, .46, .05), 'plastic', WOODC, .008); R.box((c, .505, z + s * .36), (L + .02, .02, .09), 'plastic', tuple(v * 1.2 for v in WOODC), .004, seg=1)
    for x in (xa, xb): R.box((x, .27, z), (.05, .46, .72), 'plastic', WOODC, .008); [R.box((x, 1.55, z + s * .30), (.045, 2.1, .045), 'steel', r=.004, seg=1) for s in (-1, 1)]
    n, m = 60, 6; R.add([(xa + L * i / n, .44 + .018 * math.sin(i * 1.3 + j) + U(-.008, .008), z - .33 + .66 * j / m) for i in range(n + 1) for j in range(m + 1)], [[i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j] for i in range(n) for j in range(m)], 'cloth', SOIL)
    for s in (-1, 1): R.cyl((xa, 2.56, z + s * .20), (xb, 2.56, z + s * .20), .012, 'steel', n=8); R.pipe([(xa, .475, z + s * .10), (xb, .475, z + s * .10)], .010, 'rubber', n=6)
    for i in range(int(L / .42)):
        for s in (-1, 1):
            x = xa + .25 + i * .42 + s * .05; P = [V((x + U(-.03, .03), .44 + j * .42, z + s * (.17 + .008 * j) + U(-.02, .02))) for j in range(5)] + [V((x, 2.42, z + s * .2))]; stalk(P, .009); R.cyl((x, .44, z + s * .2), (x, 2.56, z + s * .2), .0016, 'cloth', n=3, e=0); T = Leaves(green((.08, .27, .05)))
            for k in range(30):
                y = U(.65, 2.5); j = min(4, int((y - .44) / .42)); p = P[j].lerp(P[j + 1], (y - .44) / .42 - j); a = U(0, 2 * pi); d = V((math.cos(a), U(-.15, .4), math.sin(a) * .8)); T.blade(p, d, U(.16, .30), U(.045, .075), .35)
            T.done()
            for k in range(q.randint(3, 6)):
                y = U(.75, 2.0); j = min(4, int((y - .44) / .42)); p = P[j].lerp(P[j + 1], (y - .44) / .42 - j); a = U(0, 2 * pi); e = p + V((math.cos(a) * .07, -.04, math.sin(a) * .07))
                if kind == 'tomato': stalk([p, e], .003, n=3); ball(e - Y * .03, U(.026, .036), q.choice(((.80, .05, .015), (.75, .09, .02), (.85, .30, .03), (.30, .42, .06))))
                elif kind == 'pepper': R.lathe(e, -Y, [(.004, -.02), (.020, 0), (.026, .02), (.020, .06), (.012, .085), (0, .09)], 'ceramic', q.choice(((.80, .55, .02), (.75, .06, .02), (.10, .32, .04))), 7, caps=(False, False))
    R.lamp((xa + .2, 2.74, z), (xb - .2, 2.74, z), (0, -1, 0), .12, 'glow', False); R.box((c, 2.775, z), (L - .2, .05, .20), 'paint', WHITE, .006); R.block(xa - .03, xb + .03, z - .4, z + .4)
    for x in np.arange(xa + .8, xb, 2.4): [R.cyl((x, 2.8, z + s * .06), (x, H, z + s * .06), .004, 'steel', n=4, e=0) for s in (-1, 1)]
vines(2.1, 10.9, 2.7, 'tomato'); vines(2.1, 10.9, 5.5, 'pepper')
# ---------------------------------------------------------------- the bed along the back: herbs, flowers, three small trees
BZ = 8.75
for a, b in ((X0 + .06, -2.4), (2.4, X1 - .06)):
    L = b - a; R.box(((a + b) / 2, .25, BZ), (L, .5, .10), 'stone', (1.5, 1.45, 1.35), .02); R.box(((a + b) / 2, .52, BZ + .02), (L, .05, .22), 'plastic', WOODC, .010); e = b if a < 0 else a; R.box((e, .25, (BZ + D) / 2), (.10, .5, D - BZ), 'stone', (1.5, 1.45, 1.35), .02); R.box((e, .52, (BZ + D) / 2), (.22, .05, D - BZ), 'plastic', WOODC, .010)
    n, m = 70, 18; R.add([(a + L * i / n, .46 + .05 * math.sin(i * .5 + j * .3) * math.sin(j * .4) + U(-.012, .012), BZ + .04 + (D - .06 - BZ) * j / m) for i in range(n + 1) for j in range(m + 1)], [[i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j] for i in range(n) for j in range(m)], 'cloth', SOIL); R.block(a, b, BZ - .1, D)
def tree(x, y, z, h, seed, leaf_, fruit=None, count=800):
    g = random.Random(seed); T = [Leaves(green(leaf_)) for _ in range(4)]; tips = []
    def grow(p, d, l, r, n):
        P = [p]
        for i in range(3): d = (d + V((g.uniform(-.25, .25), .10, g.uniform(-.25, .25)))).normalized(); P.append(P[-1] + d * l / 3)
        R.pipe(P, r, 'cloth', (.17, .10, .055), n=9 if n > 2 else 5, bend=l * .08, k=2, caps=False)
        if n <= 1: tips.append((P[1], P[3])); return
        for i in range(3 if n > 2 else 4): a = g.uniform(0, 2) + i * 2.2; grow(P[3 if i < 2 else 2], (d * .55 + V((math.cos(a), g.uniform(.1, .5), math.sin(a))) * .8).normalized(), l * g.uniform(.58, .75), r * .58, n - 1)
    grow(V((x, y, z)), V((g.uniform(-.1, .1), 1, g.uniform(-.1, .1))), h * .45, h * .030, 4)
    for i in range(count):
        a, b = g.choice(tips); p = a.lerp(b, g.random()) + V((g.gauss(0, .05), g.gauss(0, .05), g.gauss(0, .05))) * h * .5; t = g.uniform(0, 6.3); p.y = min(p.y, H - .35); p.z = min(p.z, D - .15); T[i % 4].blade(p, (math.cos(t), g.uniform(-.4, .5), math.sin(t)), h * g.uniform(.05, .08), h * .021, .25)
    [t.done() for t in T]
    if fruit: [ball(g.choice(tips)[1] - Y * .05, fruit[0], fruit[1], 10) for _ in range(fruit[2])]
tree(-8.6, .45, 10.2, 2.6, 4, (.09, .25, .05), (.045, (.80, .32, .02), 16)); tree(-4.2, .45, 10.4, 2.2, 7, (.14, .32, .07), (.04, (.80, .65, .05), 12)); tree(6.6, .45, 10.3, 2.7, 9, (.07, .22, .05), (.045, (.62, .05, .03), 18))
def tuft(x, z, k):
    y = .47; T = Leaves(green(((.12, .32, .08), (.22, .36, .16), (.05, .20, .06), (.30, .40, .10))[k % 4]))
    if k % 4 == 1: [T.blade((x + U(-.05, .05), y, z + U(-.05, .05)), (U(-.35, .35), 1, U(-.35, .35)), U(.28, .52), .011, .05) for _ in range(16)]
    else:
        for i in range(24): a = U(0, 6.3); e = U(.1, 1.2); p = V((x, y, z)) + V((math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e))) * U(.07, .24); T.blade(p, (math.cos(a), U(0, .8), math.sin(a)), U(.08, .14), U(.026, .042), .2)
    T.done()
for a, b in ((X0 + .4, -2.8), (2.8, X1 - .4)):
    for i in range(int((b - a) / .34)):
        for j in range(3): x, z = a + i * .34 + U(-.05, .05), BZ + .34 + j * .42 + U(-.05, .05); tuft(x, z, (i // 4) + j) if j or q.random() < .35 else None
        x, z = a + i * .34 + .1, BZ + .25; T = Leaves(green((.10, .30, .07))); [T.blade((x, .47, z), (math.cos(t), .7, math.sin(t)), .12, .018, .3) for t in (k * 1.26 for k in range(5))]; T.done(); c = q.choice(((.85, .55, .04), (.75, .10, .28), (.85, .82, .75), (.35, .16, .60))); h_ = .47 + U(.14, .24); stalk([(x, .47, z), (x + .01, h_, z - .01)], .003, n=3); F_ = Leaves(c); [F_.blade((x + .01, h_, z - .01), (math.cos(t), .35, math.sin(t)), .060, .019, .1) for t in (k * .785 for k in range(8))]; F_.done(); ball((x + .01, h_ + .006, z - .01), .009, (.60, .35, .03), 6)
# ---------------------------------------------------------------- the place to sit: paving, the old tree in its tub, a bench round it, a bird bath
R.box((0, .012, 9.7), (4.5, .024, 3.2), 'stone', (1.6, 1.5, 1.35), .004); [box0(R, (-2.1 + i * .7, .0245, 9.7), (.012, .002, 3.18), 'rubber', BLACK) for i in range(1, 6)]; [box0(R, (0, .0245, 8.8 + i * .64), (4.48, .002, .012), 'rubber', BLACK) for i in range(4)]
R.lathe((0, .02, 10.2), Y, [(.58, 0), (.60, .02), (.68, .56), (.72, .58), (.72, .64), (.64, .64), (.62, .52)], 'ceramic', (.44, .19, .09), 44, caps=(True, False)); R.lathe((0, .53, 10.2), Y, [(.63, 0), (.3, .03), (0, .05)], 'cloth', SOIL, 30, caps=(False, False)); tree(0, .55, 10.2, 3.1, 21, (.10, .27, .05), None, 1500); A['posts'].append([0, 10.2, .75])
for s in (-1, 1):
    with put(R, at(s * 1.55, 0, 9.7, 0)): [R.box((-.15 + i * .10, .45, 0), (.085, .035, 1.7), 'plastic', tuple(v * U(.85, 1.15) for v in WOODC), .008) for i in range(4)]; [R.pipe([(-.18, .025, z), (-.16, .42, z), (.16, .42, z), (.18, .025, z)], .018, 'paint', FR, n=10, bend=.06) for z in (-.65, .65)]
    R.block(s * 1.55 - .22, s * 1.55 + .22, 8.85, 10.55)
mug(R, (-1.52, .468, 9.2), (.55, .62, .30)); R.box((1.55, .485, 9.35), (.17, .03, .24), 'cloth', (.12, .25, .35), .004, Matrix.Rotation(.3, 3, 'Y'))
# potting table, tools, cans, sacks, the climate board, tank with feed
table(R, -7.4, .62, 2.4, .7, .9, 'plastic', WOODC, FR); [R.lathe((-8.3 + i * .16, .90, .45), Y, [(.045, 0), (.062, .10), (.066, .10), (.066, .118), (.058, .118), (.054, .09), (0, .09)], 'ceramic', (.50, .22, .10), 14, caps=(True, False)) for i in range(6)]; [lettuce(-8.3 + i * .16, .99, .45, .05, KINDS[1]) for i in range(6)]
for i in range(5): R.lathe((-6.5, .9 + i * .022, .5), Y, [(.06, 0), (.082, .13), (.087, .13), (.087, .15), (.078, .15), (.07, .12)], 'ceramic', (.50, .22, .10), 18, caps=(True, False))
for i, a in enumerate((20, -15, 40)): p = V((-7.6 + i * .28, .905, .72)); u = V((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))); R.lathe(p, u, [(.012, 0), (.016, .02), (.013, .10), (.010, .12)], 'plastic', WOODC, 12); R.cyl(p + u * .12, p + u * .17, .005, 'steel', n=8); R.box(p + u * .22, (.10, .006, .05 if i != 1 else .02), 'steel', r=.002, rot=Matrix.Rotation(-math.radians(a), 3, 'Y'))
for x, z, t in ((-5.6, .55, (.10, .34, .30)), (1.65, 8.2, (.60, .42, .05))):
    R.lathe((x, 0, z), Y, [(.13, 0), (.14, .01), (.13, .26), (.10, .30), (.09, .30), (.115, .25)], 'paint', t, 26, caps=(True, False)); R.pipe([(x + .12, .06, z), (x + .26, .22, z), (x + .36, .36, z)], .016, 'paint', t, n=10, bend=.1); R.lathe((x + .35, .35, z), (.7, .6, 0), [(.018, 0), (.045, .06), (0, .066)], 'steel', BRASS, 16, caps=(False, False)); R.pipe([(x - .09, .29, z), (x - .16, .40, z), (x - .22, .22, z), (x - .13, .08, z)], .010, 'paint', t, n=8, bend=.07); A['posts'].append([x, z, .2])
for i, (x, z, a) in enumerate(((-9.6, .55, 8), (-9.55, .56, -12), (-10.4, .58, 4))): R.box((x, .10 + (.18 if i == 1 else 0), z), (.68, .18, .42), 'cloth', ((.62, .58, .45), (.45, .52, .38), (.62, .58, .45))[i], .075, Matrix.Rotation(math.radians(a), 3, 'Y'), 4)
R.block(-10.8, -9.2, .3, .8)
with put(R, at(4.6, 1.7, .03)): R.box((0, 0, .03), (1.7, .95, .06), 'plastic', DARK, .01); R.screen((-.32, 0, .062), Z, .95, .80, 'sys'); [gauge(R, (.52, .27 - i * .27, .062), Z, .085) for i in range(3)]
for i, t in enumerate(((.05, .16, .42), (.70, .72, .68), (.10, .34, .30))):
    x = 7.6 + i * .95; R.lathe((x, .10, .55), Y, [(.36, 0), (.40, .03), (.40, 1.35), (.34, 1.46), (.12, 1.52), (.12, 1.58), (0, 1.58)], 'plastic', t, 34); [R.lathe((x, y, .55), Y, [(.402, 0), (.408, .006), (.408, .03), (.402, .036)], 'steel', n=34, caps=(False, False)) for y in (.45, 1.1)]; R.box((x, .05, .55), (.7, .10, .7), 'paint', FR, .01); valve(R, (x, .32, .96), Z, .05); gauge(R, (x, .9, .955), Z, .05); A['posts'].append([x, .55, .42])
run(R, [(7.6, 1.68, .55), (7.6, 2.95, .55), (7.6, 2.95, .16), (11.4, 2.95, .16)], .035, (.05, .16, .42), 'plastic', 1.5, 10); run(R, [(X0 + .1, 3.15, 7.6), (X1 - .1, 3.15, 7.6)], .045, (.05, .16, .42), 'plastic', 2.2, 12)
for x in np.arange(-10, 10.5, 2.5): R.cyl((x, 3.15, 7.6), (x, 3.04, 7.6), .010, 'steel', n=8); R.lathe((x, 3.04, 7.6), -Y, [(.02, 0), (.03, .02), (.012, .04)], 'steel', BRASS, 12)
for x in (-9.6, 9.6): R.pipe([(x, .02, 7.35), (x + .8, .02, 7.2), (x + .3, .02, 7.7), (x - .7, .02, 7.4)], .014, 'plastic', (.10, .42, .20), n=8, bend=.2)
for x, z in ((-6, 7.1), (0, 4.2), (6, 7.1), (0, 1.8)): R.lathe((x, .001, z), Y, [(.09, 0), (.09, .004), (.07, .005), (.065, .001), (0, .001)], 'steel', n=20)
extinguisher(R, (-1.15, .5, .03), Z); jbox(R, (1.35, 1.6, .03), Z)
lights(R, [(x - .7, z, x + .7, z) for z in (1.2, 4.1, 7.3, 9.9) for x in (-8.6, -3., 3., 8.6)] + [(-.6, 9.2, .6, 9.2), (-.6, 3, .6, 3)], H, .16, .0, tint=HI)
A['mist'] = [[X0, X1, .1, 1.0, 7.0, D]]; A['gain'] = 1.7; A['wish'] = ['온실', '상추 / 바질 / 토마토 / 고추', '물 주는 시각', '밟지 마시오']
A['views'] = [[[0, 1.66, .5], [0, 1.3, 8]], [[-1.2, 1.6, 4.1], [-8, 1.2, 4.4]], [[1.3, 1.6, 4.1], [7, 1.3, 4.4]], [[-1.4, 1.62, 7.2], [2.0, 1.2, 10.6]], [[-9.5, 1.62, 7.3], [-3, 1.0, 10.2]], [[-6.2, 1.5, 1.75], [-8.2, .9, .4]], [[-3.0, 1.5, 3.6], [-4.0, 1.35, 2.7]]]
finish(R, 'greenhouse', [(-1.6, 1.6, .8, 8.4, 0, 12), (X0 + .5, X1 - .5, 3.4, 4.8, 0, 22), (X0 + .5, X1 - .5, 6.3, 8.2, 0, 22), (X0 + .5, X1 - .5, 1.1, 1.9, 0, 14), (-1.2, 1.2, 8.8, 9.4, 0, 6)], [(0, 1.6, -.05)])
