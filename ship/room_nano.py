"""Nano rebuilding, deck 2: silver dust runs like water in a long basin and grows a new hull plate, under four working arms."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_more import *
R = Room(43); A = R.A; X0, X1, D, H = -11.7, 11.7, 11.4, 4.4; q = random.Random(5); LOW, HI, FR, TRIM = (.20, .22, .26), (.78, .79, .80), (.34, .36, .40), (.75, .30, .02)
shell(R, X0, X1, D, H, LOW, HI, FR, 'floortile', (3.6, 3.7, 3.9), (1.1, 1.12, 1.15), TRIM, 1.4, 2.2, ribs=3.8)
# ---------------------------------------------------------------- the basin
BX, BZ0, BZ1, BH = 6.2, 3.6, 7.8, .86
for z, s in ((BZ0, -1), (BZ1, 1)):
    R.box((0, BH / 2, z), (BX * 2, BH, .22), 'ceramic', (1.02, 1.03, 1.05), .02); R.box((0, BH + .02, z), (BX * 2 + .12, .06, .34), 'steel', r=.012); R.lamp((-BX + .3, .14, z + s * .13), (BX - .3, .14, z + s * .13), (0, -.3, s), .03, 'glow', False)
    for i in range(9): R.box((-BX + .7 + i * 1.35, BH * .52, z + s * .118), (1.22, .52, .02), 'paint', HI, .006); [dot(R, (-BX + .7 + i * 1.35 + a * .56, BH * .52 + b * .21, z + s * .128), (0, 0, s)) for a in (-1, 1) for b in (-1, 1)]
for x in (-BX, BX): R.box((x, BH / 2, (BZ0 + BZ1) / 2), (.22, BH, BZ1 - BZ0), 'ceramic', (1.02, 1.03, 1.05), .02); R.box((x, BH + .02, (BZ0 + BZ1) / 2), (.34, .06, BZ1 - BZ0 + .1), 'steel', r=.012)
R.block(-BX - .15, BX + .15, BZ0 - .15, BZ1 + .15)
def h(x, z):                                               # the dust: ripples running to the plate, heaped round it
    d = math.hypot(x * .75, (z - 5.7) * 1.3); return .60 + .022 * math.sin(x * 5.1 + math.sin(z * 2.3) * 1.2) + .016 * math.sin(z * 7. + x * 1.7) + .26 * math.exp(-(d / 1.25) ** 2) + .05 * math.exp(-((d - 1.9) / .3) ** 2)
n, m = 96, 34; xs = [-BX + .11 + (2 * BX - .22) * i / n for i in range(n + 1)]; zs = [BZ0 + .11 + (BZ1 - BZ0 - .22) * j / m for j in range(m + 1)]
R.add([(x, h(x, z), z) for x in xs for z in zs], [[i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j] for i in range(n) for j in range(m)], 'mirror', (.80, .82, .86))
for i in range(260): a = q.uniform(0, 2 * pi); r = 1.0 + abs(q.gauss(0, .5)); x, z = math.cos(a) * r * 1.25, 5.7 + math.sin(a) * r * .8; s = q.uniform(.012, .04); box0(R, (x, h(x, z) + s * .3 + (q.random() ** 3) * .5 * max(0, 1.6 - r), z), (s, s, s), 'mirror', (.8, .82, .86))
# the plate that grows: solid below, a lattice above, single grains at the edge
for i in range(27):
    for j in range(17):
        x, y = -1.3 + i * .1, .70 + j * .1; e = 1.25 + .28 * math.sin(i * .55) + .16 * math.sin(i * 1.7 + 1) - (y - .7) * .98 - abs(x) * .10
        if e > .32: R.box((x, y, 5.7 + .10 * (x / 1.3) ** 2), (.0985, .0985, .13), 'steel', (.55, .57, .60) if (i + j) % 7 else (.42, .44, .47), 0)
        elif e > .05: R.box((x, y, 5.7 + .10 * (x / 1.3) ** 2), (.080, .080, .09), 'mirror', (.8, .82, .86), 0)
        elif e > -.12 and q.random() < .6: box0(R, (x + q.uniform(-.03, .03), y, 5.7 + q.uniform(-.05, .05)), (.04, .04, .04), 'glow' if q.random() < .5 else 'mirror')
for s in (-1, 1): R.box((s * 1.55, 1.35, 5.75), (.10, 1.7, .16), 'paint', TRIM, .012); R.box((s * 1.44, 1.0, 5.75), (.14, .10, .10), 'steel', r=.01); R.box((s * 1.44, 1.7, 5.75), (.14, .10, .10), 'steel', r=.01)
# ---------------------------------------------------------------- four arms on a rail over it
R.box((0, H - .42, 5.7), (13.2, .22, .34), 'paint', HI, .012); [R.box((x, H - .20, 5.7), (.30, .40, .5), 'paint', FR, .012) for x in (-6, -2, 2, 6)]; R.box((0, H - .545, 5.7), (13.2, .03, .10), 'steel', r=.003)
def seg(a, b, r0, r1, tint): a, b = V(a), V(b); u = b - a; R.lathe(a, u, [(r0 * .8, -.02), (r0, .02), (r0, u.length * .18), (r1 * .8, u.length * .3), (r1 * .8, u.length * .78), (r1, u.length * .86), (r1, u.length - .02), (r1 * .8, u.length + .02)], 'plastic', tint, 26)
def knuckle(p, ax, r, tint=TRIM): p, ax = V(p), V(ax).normalized(); R.lathe(p - ax * r * 1.1, ax, [(r * .7, 0), (r, .02), (r, r * 2.2 - .02), (r * .7, r * 2.2)], 'plastic', FR, 28); [R.lathe(p + ax * s * r * 1.1, ax * s, [(r * .72, 0), (r * .66, .02), (0, .024)], 'plastic', tint, 24) for s in (-1, 1)]
for k, (x, tx, ty, tz) in enumerate(((-3.6, -1.15, 1.75, 5.35), (-1.2, -.35, 2.0, 6.1), (1.5, .55, 1.72, 5.3), (4.1, 3.2, 1.25, 6.2))):
    nm = f'Arm{k}'; R.piece = nm; A['pieces'][nm] = [x, H - .6, 5.7]; A.setdefault('moves', []).append(dict(piece=nm, slide='x', by=.6, what='rebuilding arm'))
    R.box((x, H - .60, 5.7), (.5, .16, .44), 'paint', FR, .02); a = V((x, H - .80, 5.7)); R.lathe((x, H - .68, 5.7), (0, -1, 0), [(.20, 0), (.20, .06), (.15, .10), (.15, .16)], 'plastic', HI, 30); e = V((x + (.75 if tx < x else -.75) * .8, 2.75, 5.7 + (tz - 5.7) * 1.6)); w = V((tx, ty + .42, tz)); s = Z if k % 2 else Z
    seg(a, e, .125, .10, HI); knuckle(a, s, .14); seg(e, w, .10, .07, HI); knuckle(e, s, .12); knuckle(w, s, .075); t = V((tx, ty, 5.7 + (tz - 5.7) * .55)); R.lathe(w, t - w, [(.055, 0), (.055, .14), (.035, .17), (.030, .28), (.010, .34)], 'steel', n=22); u = (t - w).normalized(); R.lathe(w + u * .30, u, [(.012, 0), (.007, .10), (.001, .16)], 'glow', n=10)
    R.pipe([a + X * .12, (a + e) / 2 + X * .22 + Y * .1, e + X * .13, (e + w) / 2 + X * .15 + Y * .12, w + X * .06], .014, 'rubber', (9, 3.6, .3), n=8, bend=.2); R.piece = ''
# ---------------------------------------------------------------- dust in glass columns along the back, with pipes to the basin
for i in range(6):
    x = -8.6 + i * 1.5 + (7.2 if i > 2 else 0) * .62; z = 10.3; f = (.8, .62, .9, .35, .75, .5)[i]
    R.lathe((x, 0, z), Y, [(.46, 0), (.48, .02), (.48, .34), (.42, .40), (.36, .42)], 'paint', FR, 36); R.lathe((x, .40, z), Y, [(.34, 0), (.34, 2.3 * f), (.24, 2.3 * f + .05), (0, 2.3 * f + .12)], 'mirror', (.72, .74, .78), 32, caps=(False, False)); R.lathe((x, .40, z), Y, [(.40, 0), (.40, .05), (.36, .06)], 'steel', n=36, caps=(False, False))
    for t in range(4): a = t * pi / 2 + .785; R.cyl((x + math.cos(a) * .41, .4, z + math.sin(a) * .41), (x + math.cos(a) * .41, 2.92, z + math.sin(a) * .41), .016, 'steel', n=10)
    for y in (1.2, 2.05): R.lathe((x, y, z), Y, [(.395, 0), (.425, .004), (.425, .036), (.395, .04)], 'steel', n=36, caps=(False, False))
    R.lathe((x, 2.88, z), Y, [(.44, 0), (.46, .02), (.46, .16), (.30, .28), (.10, .34), (.10, .42)], 'paint', HI, 36); R.pipe([(x, 3.28, z), (x, 3.72, z), (x, 3.72, 9.4)], .075, 'steel', n=16, bend=.2); screen_on(R, (x, .22, z - .49), (0, 0, -1), .22, .12, 'sys'); A['posts'].append([x, z, .5]); R.lamp((x + .39, .5, z - .16), (x + .39, 2.8, z - .16), (-1, 0, -.4), .018, 'glow', False)
run(R, [(-9.2, 3.72, 9.4), (9.2, 3.72, 9.4)], .11, WHITE, 'steel', 2, 18, 3.); [run(R, [(x, 3.72, 9.4), (x, 3.72, 8.5), (x, 1.05, 8.05), (x, .98, 7.7)], .075, WHITE, 'steel', 1.4, 16, bend=.25) for x in (-4.8, 4.8)]
# control desk with the sequence board: which part of the ship is rebuilt first
with put(R, at(-3.2, 0, 1.9, 0)):
    R.loft([[(-1.3, 0, -.25), (-1.3, 0, .35), (-1.3, .95, .42), (-1.3, 1.06, .02), (-1.3, .92, -.32)], [(1.3, 0, -.25), (1.3, 0, .35), (1.3, .95, .42), (1.3, 1.06, .02), (1.3, .92, -.32)]], 'paint', HI); R.box((0, .06, 0), (2.62, .12, .6), 'rubber', r=.006); n_ = V((0, .37, -.13)).normalized()
    for i in range(3): R.screen(V((-.85 + i * .85, 1.0, -.16)) + V((0, .93, -.38)) * .012, (0, .93, -.38), .72, .26, ('sys', 'tac', 'log')[i], (0, .38, .93))
    for i in range(22): p = V((-1.2 + i * .114, .985, .19)); box0(R, p, (.05, .02, .05), ('plastic', 'plastic', 'glow', 'red')[q.choice((0, 0, 1, 1, 2, 3))], (TRIM, FR, GREY)[i % 3])
R.block(-4.5, -1.9, 1.5, 2.4); mug(R, (-2.15, .965, 2.24), TRIM); stool(R, -3.6, 1.15); 
with put(R, at(4.2, 1.72, .03)):
    R.box((0, 0, .03), (3.4, 1.15, .06), 'plastic', DARK, .01); R.screen((0, 0, .062), Z, 3.25, 1.02, 'tac')
# sample plates on a trolley, tweezers, a bucket of dead dust
table(R, 7.9, 2.0, 1.6, .8, .92, 'steel'); [R.box((7.35 + i * .27, .93 + .11, 1.95), (.02, .22, .24), 'steel', (.7 - i * .09,) * 3, .003, Matrix.Rotation(.25, 3, 'Z')) for i in range(5)]; [R.pipe([(7.4 + i * .1, .926, 2.22), (7.5 + i * .1, .934, 2.24), (7.62 + i * .1, .926, 2.23)], .003, 'steel', n=6) for i in range(2)]; R.lathe((8.4, .92, 2.05), Y, [(.10, 0), (.13, .20), (.135, .21), (.125, .21), (.115, .13), (0, .15)], 'plastic', TRIM, 26, caps=(True, False)); R.lathe((8.4, 1.045, 2.05), Y, [(.118, 0), (.06, .03), (0, .045)], 'rubber', (2, 2, 2), 22, caps=(False, False))
for x in (-10.9, -10.0): R.box((x, 1.0, .33), (.86, 2.0, .60), 'paint', HI, .012); R.box((x, 1.0, .64), (.80, 1.9, .02), 'paint', LOW, .006); R.box((x + .30, 1.05, .66), (.03, .24, .03), 'steel', r=.006); [R.box((x, 1.6 + i * .05, .652), (.42, .014, .008), 'rubber', r=0) for i in range(4)]
R.block(-11.4, -9.5, 0, .7); extinguisher(R, (1.3, .5, .03), Z); jbox(R, (-1.6, 1.6, .03), Z); hazard(R, (-BX - .3, BZ0 - .45), (BX + .3, BZ0 - .45), .003); hazard(R, (BX + .3, BZ1 + .45), (-BX - .3, BZ1 + .45), .003)
lights(R, [(x - .9, z, x + .9, z) for z in (1.6, 3.7, 7.7, 9.9) for x in (-8.6, -3.4, 3.4, 8.6)] , H, .26, .0, tint=HI)
A['wish'] = ['나노 재건실', '분말 흡입 금지: 마스크 착용', '재건 순서', '수조에 손 넣지 말 것']
A['views'] = [[[0, 1.66, .5], [0, 1.0, 6]], [[-7.6, 1.7, 3.0], [1, 1.0, 5.9]], [[1.9, 1.75, 3.0], [-.3, 1.35, 5.7]], [[7.4, 1.66, 8.6], [-3, 1.1, 7.5]], [[-3.2, 1.62, .9], [-2.6, .9, 5]], [[9.8, 1.66, 4.4], [6.8, .9, 1.2]]]
finish(R, 'nano', [(X0 + .4, X1 - .4, 1.0, 3.2, 0, 20), (X0 + .4, X1 - .4, 8.2, 9.6, 0, 16), (X0 + .4, -BX - .5, 3, 9, 0, 6), (BX + .5, X1 - .4, 3, 9, 0, 6)], [(0, 1.6, -.05)])
