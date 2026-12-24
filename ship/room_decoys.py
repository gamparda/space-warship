"""Decoy projection, deck 1: small ghosts of our own ship stand in the dark over a ring of projectors."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_more import *
R = Room(44); A = R.A; X0, X1, D, H = -11.7, 11.7, 11.4, 4.2; q = random.Random(6); LOW, HI, FR, TRIM = (.030, .035, .06), (.075, .085, .13), (.05, .05, .07), (.30, .10, .42); CZ = 6.1
shell(R, X0, X1, D, H, LOW, HI, FR, 'rubber', (1.0, 1.0, 1.3), (.14, .15, .20), TRIM, 1.0, 2.1, ribs=3.8, hmat='cloth')
def ghost(c, s, yaw, r=.0045, detail=True):
    """our ship drawn in lines of light: ribs and stringers"""
    with put(R, at(*c, yaw, 0, 0)):
        S = [(-1., .10, .07), (-.96, .17, .11), (-.7, .20, .13), (-.35, .17, .12), (0, .19, .11), (.3, .15, .09), (.62, .10, .06), (.88, .05, .03), (1., .008, .006)]; P = lambda x, w, h: [V((x * s, a * h * s, b * w * s)) for a, b in ((.25, 1), (1, .42), (1, -.42), (.25, -1), (-.55, -.8), (-1, -.25), (-1, .25), (-.55, .8))]; G = [P(*t) for t in S]
        for g in G[:-1]: R.pipe(g + [g[0]], r, 'glow', n=4, bend=.001, k=1, caps=False)
        for j in range(8): R.pipe([g[j] for g in G], r, 'glow', n=4, bend=.004, k=1, caps=False)
        if detail:
            for x, y, w in ((-.55, .14, .05), (-.15, .13, .045), (.25, .10, .04)): R.pipe([V((x * s + math.cos(t) * w * s, y * s, math.sin(t) * w * s)) for t in (i * pi / 4 for i in range(9))], r, 'glow', n=4, bend=.002, k=1, caps=False); [R.cyl(V((x * s, (y + .01) * s, a * .02 * s)), V(((x + .17) * s, (y + .02) * s, a * .02 * s)), r, 'glow', n=4, e=0) for a in (-1, 1)]
            for a in (-1, 1): R.pipe([V((-.8 * s, 0, a * .18 * s)), V((-.95 * s, .02 * s, a * .38 * s)), V((-.72 * s, .02 * s, a * .40 * s)), V((-.45 * s, 0, a * .19 * s))], r, 'glow', n=4, bend=.004, k=1, caps=False); R.box(V((-.55 * s, .20 * s, 0)), (.16 * s, .10 * s, .07 * s), 'glow', r=0) if False else None
# the pit: a stepped ring with the great ghost over it
for r0, r1, y in ((2.6, 3.1, .16), (2.1, 2.6, .32)): R.lathe((0, 0, CZ), Y, [(r1, 0), (r1 + .02, .01), (r1 + .02, y - .02), (r1, y), (r0, y)], 'paint', (.10, .10, .13), 72, caps=(False, False)); R.lathe((0, y - .05, CZ), Y, [(r1 + .022, 0), (r1 + .022, .02)], 'glow', n=72, caps=(False, False))
R.lathe((0, .32, CZ), Y, [(2.1, 0), (2.1, .04), (1.98, .05), (1.96, .0), (1.9, -.20), (0, -.24)], 'steel', (.35, .35, .40), 72, caps=(False, False))
for k in range(3): R.lathe((0, .10 + k * .004, CZ), Y, [(.5 + k * .55, 0), (.5 + k * .55, .022), (.53 + k * .55, .022), (.53 + k * .55, 0)], 'glow', n=60, caps=(False, False))
A['posts'].append([0, CZ, 3.1])
R.piece = 'Ghost'; A['pieces']['Ghost'] = [0, 1.95, CZ]; A.setdefault('moves', []).append(dict(piece='Ghost', turn='y', what='the great ghost turns slowly and flickers when a decoy is out')); ghost((0, 1.95, CZ), 1.75, 24, .006); R.piece = ''
for i in range(12):                                        # projectors round it, each throwing a thin line to the ghost
    t = i * pi / 6 + .26; p = V((math.cos(t) * 2.85, .16, CZ + math.sin(t) * 2.85)); u = (V((0, 1.95, CZ)) - p); u.y = 0; u.normalize(); R.lathe(p, Y, [(.13, 0), (.14, .015), (.12, .10), (.05, .12), (.05, .26)], 'paint', FR, 22); o = p + Y * .40; d = (V((0, 1.9, CZ)) - o).normalized()
    R.box(p + Y * .34, (.07, .20, .07), 'steel', r=.01); R.lathe(o - d * .16, d, [(.05, 0), (.085, .02), (.085, .22), (.10, .24), (.10, .30), (.082, .30), (.070, .25)], 'paint', (.22, .23, .27), 24, caps=(True, False)); R.lathe(o + d * .10, d, [(.072, 0), (.04, .02), (0, .026)], 'glow', n=20, caps=(False, False)); R.pipe([p + Y * .05 - u * .13, p - u * .5 + Y * -.14, p - u * .9 + Y * -.15], .012, 'rubber', n=8, bend=.1); [R.lathe(o - d * (.05 - j * .05), d, [(.086, 0), (.094, .004), (.094, .014), (.086, .018)], 'steel', n=22, caps=(False, False)) for j in range(3)]
# small ghosts in their niches: every shape that can be thrown out
for s, x in ((1, X0 + .55), (-1, X1 - .55)):
    for k in range(3):
        z = 2.0 + k * 3.55; R.box((x, .45, z), (.9, .90, 1.9), 'paint', (.10, .10, .14), .02); R.box((x, .915, z), (.94, .035, 1.94), 'steel', (.4, .4, .45), .006); R.lathe((x, .93, z), Y, [(.28, 0), (.28, .03), (.22, .035), (.20, .01), (0, .008)], 'paint', FR, 36, caps=(False, False)); R.lathe((x, .942, z), Y, [(.19, 0), (.16, .012), (0, .016)], 'glow', n=30, caps=(False, False)); ghost((x, 1.52, z), .62, 90 + s * 14 + k * 9, .0032, k != 1)
        for a in (-1, 1): R.box((x - s * .36, 1.75, z + a * .85), (.10, 1.65, .06), 'paint', FR, .008)
        R.box((x - s * .36, 2.60, z), (.12, .08, 1.8), 'paint', FR, .008); R.lamp((x - s * .30, 2.555, z - .7), (x - s * .30, 2.555, z + .7), (s * .2, -1, 0), .02, 'glow', False); R.block(x - .48, x + .48, z - .97, z + .97); screen_on(R, (x + s * .458, .62, z), (s, 0, 0), .5, .26, 'sys'); [R.lathe((x + s * .45, .34, z - .5 + i * .14), (s, 0, 0), [(.022, 0), (.022, .016), (.012, .02)], 'steel', n=14) for i in range(8)]
# the operator's place, with the panel that tells which decoy is out
def desk(x, z, yaw, w=2.2):
    with put(R, at(x, 0, z, yaw)):
        R.loft([[(e * w / 2, y, d) for y, d in ((0, -.28), (0, .30), (.72, .36), (.80, .42), (.86, .40), (1.08, -.10), (1.08, -.28))] for e in (-1, 1)], 'paint', (.12, .12, .16)); n_ = V((0, .5, .22)).normalized(); [R.screen(V((-w / 2 + .38 + i * .72, .975, .15)) + V((0, .92, .40)) * .012, (0, .92, .40), .60, .34, ('tac', 'sys', 'log')[i % 3], (0, .40, -.92)) for i in range(int(w / .7))]
        for i in range(int(w / .09)): box0(R, (-w / 2 + .08 + i * .09, .855, .385), (.04, .016, .03), ('plastic', 'glow', 'red')[q.choice((0, 0, 0, 1, 1, 2))], TRIM)
desk(-2.6, 1.15, 0); desk(2.9, 1.15, 0); R.block(-3.7, -1.5, .8, 1.6); R.block(1.8, 4.0, .8, 1.6); stool(R, -2.6, 2.1); stool(R, 3.2, 2.0); mug(R, (3.8, 1.08, .95), TRIM); [R.box((-3.5 + i * .012, 1.085 + i * .004, .97), (.21, .003, .28), 'cloth', (.9, .88, .82), 0, Matrix.Rotation(.12 * i, 3, 'Y')) for i in range(4)]
# drive cabinets along the back, big cooling hoses
for i in range(9):
    x = -6.4 + i * 1.6; R.box((x, 1.05, D - .42), (1.46, 2.1, .72), 'paint', (.13, .13, .17), .014); [R.box((x + e * .355, 1.05, D - .785), (.68, 2.0, .02), 'paint', (.17, .17, .22), .006) for e in (-1, 1)]; [R.box((x + e * .06, 1.1, D - .81), (.025, .30, .03), 'steel', r=.006) for e in (-1, 1)]
    for e in (-1, 1): [box0(R, (x + e * .355, 1.72 - j * .045, D - .797), (.46, .016, .006), 'rubber', BLACK) for j in range(7)]; [box0(R, (x + e * .355 - .2 + j * .05, 1.86, D - .797), (.018, .018, .006), 'glow' if q.random() < .6 else 'red' if q.random() < .15 else 'plastic', (.2, .2, .2)) for j in range(9)]
    R.pipe([(x - .3, 2.1, D - .4), (x - .3, 2.6, D - .4), (x - .3, 2.9, D - .15)], .055, 'rubber', (5, 1.5, 7), n=14, bend=.2); R.pipe([(x + .3, 2.1, D - .4), (x + .3, 3.1, D - .4)], .03, 'steel', n=12)
R.block(-7.2, 7.2, D - .8, D); run(R, [(-7.5, 3.1, D - .4), (7.5, 3.1, D - .4)], .05, WHITE, 'steel', 1.6, 14, 3.2)
# a pierced screen round the pit shows where not to stand; tools by an opened projector
hazard(R, (-3.2, 2.72), (3.2, 2.72), .003); toolbox(R, (3.6, 0, 8.2), 40, TRIM, True); [spanner(R, (3.0 + j * .12, .004, 8.75), 70 + 12 * j, .24 - j * .04) for j in range(3)]; A['posts'].append([3.6, 8.2, .3]); coil(R, (-4.0, .02, 8.7), Y, .22, .012, 5, (5, 1.5, 7)); extinguisher(R, (-1.2, .5, .03), Z); jbox(R, (1.35, 1.6, .03), Z)
lights(R, [(x - .6, z, x + .6, z) for z in (1.5, 10.0) for x in (-7.5, -2.8, 2.8, 7.5)] + [(x - .5, 6, x + .5, 6) for x in (-7.4, 7.4)], H, .14, .16, tint=FR)
A['gain'] = 1.5; A['wish'] = ['허상 투사실', '투사 중 원 안에 들어가지 말 것', '구축함 / 순양함 / 저격함', '예비 투사기']
A['views'] = [[[0, 1.66, .5], [0, 1.6, 6]], [[-6.6, 1.66, 3.4], [.5, 1.6, 6.4]], [[-8.6, 1.6, 5.5], [-11.2, 1.45, 5.55]], [[5.0, 1.66, 9.2], [-2, 1.5, 4.4]], [[2.6, 1.66, 2.5], [3.0, .9, .9]], [[4.6, 1.2, 7.6], [2.0, .8, 7.6]]]
finish(R, 'decoys', [(-10.4, 10.4, 1.8, 2.8, 0, 18), (-10.4, -3.4, 3, 10, 0, 14), (3.4, 10.4, 3, 10, 0, 14), (-6, 6, 9.4, 10.4, 0, 12)], [(0, 1.6, -.05)])
