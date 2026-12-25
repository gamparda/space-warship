"""Another four: two that win without breaking anything, one that will not break, one that is gone before it matters.
SWIFT     90 m courier (Centauri)              a needle through a folding ring of its own
MOTH      280 m jamming ship (Earth yard)      four walls of aerials on an armoured spine
RHINO     320 m armoured cruiser (Titan)       a box in a second box, with six guns between them
JACKAL    230 m privateer (frontier)           half a frigate, a coil that was never meant for a ship, and arms to hold what it catches"""
import math
from mathutils import Matrix, Vector as V
from cruiser import face, fbox, frot, nozzle, radiator, rcs, hull, block, truss, tank, vls, sensors
from escorts import shell, turned, A8
from fleet2 import ob, lamps, patch


def swift(K, coll, root):
    g = 'S'
    shell(K, g, [(x, ob(w, h, .45)) for x, w, h in ((46, .5, .4), (34, 2.5, 1.9), (12, 4.5, 3.5), (-14, 5.1, 4.3), (-32, 4.4, 3.8))], mat='white', size=(2.6, 9), t=.2, gap=.14, alt=('armor', .3), skip=.02)
    K.box(g, 'glass', (22, 0, 3.2), (6, 2.8, .6), Matrix.Rotation(.075, 3, 'Y')); lamps(K, g, 16, -10, 4.7, .6, 2.2); lamps(K, g, 16, -10, -4.7, .6, 2.2)
    K.cyl(g, 'dark', (45, 0, 0), (52, 0, 0), .28, .08, 10); K.cyl(g, 'red', (51.8, 0, 0), (52.4, 0, 0), .22, .1, 8)
    # the ring: what the ship is for. It folds space gently because it is all ring and no ship
    K.tube(g, 'armor2', (-2, 0, 0), (-7, 0, 0), 17.4, 15.2, 48); K.tube(g, 'copper', (-2.8, 0, 0), (-6.2, 0, 0), 15.3, 14.5, 48); K.tube(g, 'accent', (-1.6, 0, 0), (-2.2, 0, 0), 17, 16, 48)
    for a in range(0, 360, 30): K.box(g, 'dark', face(a + 15, 17.5, -4.5), (5.6, 2.2, .8), frot(a + 15))
    for a in (45, 135, 225, 315): K.cyl(g, 'armor', face(a, 4, -1), face(a, 15.6, -4.5), .7, .45, 12); K.cyl(g, 'rubber', face(a, 4, -8), face(a, 15.4, -5.6), .3, .3, 8)
    # the mail
    turned(K, g, (0, 0, -6.2), [(13, .4, 'dark'), (12, 1.7, 'accent'), (9, 2.2, 'white'), (0, 2.2, 'accent'), (-1, 2.2, 'white'), (-7, 2.2, 'dark'), (-9, .8, None)], 24); [K.box(g, 'steel', (x, 0, -4), (1.2, 2, 1.8)) for x in (8, -4)]
    # two thin fins that glow, two small drives
    for a in (90, 270): radiator(K, g, a, 4.4, 21, -34, -15, sweep=11, n=5, taper=.5)
    for s in (1, -1):
        nozzle(K, g, -33, 2.5 * s, 0, 2.3, 6); tank(K, g, -31, -14, 6.4 * s, 0, 2., 'white'); a = 0 if s > 0 else 180; rcs(K, g, a, 2.4, 31, .28); rcs(K, g, a, 8.2, -26, .28)
        rcs(K, g, 90 * s, 1.9, 31, .28); rcs(K, g, 90 * s, 3.8, -12.4, .28)
    hull(K, g, A8, block(-35, -29, [5.2, 4.4] * 4, .8, .85), size=(2, 4), t=.2, mat='armor2')


def moth(K, coll, root):
    g = 'S'
    # the ship: Earth plate, long and plain
    shell(K, g, [(x, ob(w, h, .5)) for x, w, h in ((104, 6, 5), (88, 13, 10), (40, 18, 14), (-58, 18, 14), (-86, 16, 12.5))], size=(6, 15), t=.5, alt=('armor2', .2), skip=.03)
    for x in (70, 34, -44, -70): K.box(g, 'armor2', (x, 0, 0), (4, 40 if abs(x) < 50 else 33, 10)); K.box(g, 'dark', (x + 3, 0, 0), (1.2, 37 if abs(x) < 50 else 30, 7))
    # four walls of aerials, set like wings; nothing on them is for flying
    for a in (32, 148, 212, 328):
        R = frot(a)
        for x in (-34, 28): K.cyl(g, 'armor2', face(a, 14, x), face(a, 24, x), 2.6, 1.8, 14)
        K.box(g, 'dark', face(a, 45, -3), (84, 2.2, 42), R); K.box(g, 'armor', face(a, 24.6, -3), (90, 4.6, 3.4), R); K.box(g, 'armor2', face(a, 66, -3), (86, 3.4, 2.4), R)
        for x in (-46, 40): K.box(g, 'armor2', face(a, 45, x), (2.6, 3.6, 43), R)
        for i in range(7):
            for j in range(4):                                                  # tiles, a few missing
                if K.rng.random() < .93: K.box(g, 'copper' if (i + j) % 3 else 'white', face(a, 30.4 + j * 9.8, -39 + i * 12), (10.6, 3.2, 8.6), R)
        for k in range(5): K.cyl(g, 'steel', face(a, 66.5, -38 + k * 17.5), face(a, 75 - 1.6 * abs(k - 2), -38 + k * 17.5), .5, .16, 8)
        K.box(g, 'accent', face(a, 66.4, 39), (3, 3.8, 2.8), R)
    # feelers
    for y, z, L in ((0, 0, 32), (4.6, 2.4, 22), (-4.6, 2.4, 22), (3, -3, 17), (-3, -3, 17)): K.cyl(g, 'dark', (102, y, z), (104 + L, y * 1.9, z * 1.9), .7, .2, 10); K.cyl(g, 'red' if not y else 'copper', (103 + L, y * 1.9, z * 1.9), (105 + L, y * 1.9, z * 1.9), .7, .4, 10)
    shell(K, g, [(62, ob(6, 2.6, .6, 13)), (56, ob(9, 4.4, .6, 15)), (32, ob(9.6, 4.8, .6, 15.6)), (22, ob(7, 3, .6, 14))], size=(3.4, 8), t=.35, alt=('accent', .06)); K.box(g, 'glass', (59.6, 0, 17.4), (1.4, 12, 2.2), Matrix.Rotation(-.6, 3, 'Y'))
    for s in (1, -1): lamps(K, g, 54, 34, 9.6 * s, 17)
    for x in (6, -16): K.cyl(g, 'armor2', (x, 0, 13), (x, 0, 19), 4, 3.4, 18); K.cyl(g, 'white', (x, 0, 19), (x, 0, 24), 5, 2, 24)
    hull(K, g, A8, block(-110, -82, [18, 16] * 4, 3, .88), size=(5, 13), t=.6, mat='armor2', alt=('armor', .3))
    for y, z in ((0, 8), (9, -5.5), (-9, -5.5)): nozzle(K, g, -110, y, z, 7.4, 15)
    for s in (1, -1): radiator(K, g, 90 * s, 17, 40, -108, -78, sweep=10, n=4, taper=.75); rcs(K, g, 0 if s > 0 else 180, 14, 84, 1.); rcs(K, g, 0 if s > 0 else 180, 18.4, -96, 1.); rcs(K, g, 90 * s, 11, 84, 1.); rcs(K, g, 90 * s, 14.4, -72, 1.); tank(K, g, -80, -52, 21 * s, 0, 5, 'white')


def rhino(K, coll, root):
    g = 'S'
    hull(K, g, A8, [(118, [22, 20] * 4), (108, [27, 24] * 4), (-92, [27, 24] * 4), (-104, [24, 21] * 4)], size=(9, 18), t=.8, gap=.5, mat='armor2', alt=('dark', .2))
    # the second box: slabs that stand off from the first, so that what gets through one has burst before the next
    for a in A8:
        n = 5
        for i in range(n):
            x = 84 - i * 40; w = 25 if a % 90 else 27; K.box(g, 'armor', face(a, 34.5, x), (36.5, w, 3.4), frot(a)); K.box(g, 'hazard' if (i + int(a // 45)) % 9 == 4 else 'armor2', face(a, 36.6, x), (30, w * .7, 1.1), frot(a))
            for e in (-15, 15): K.cyl(g, 'steel', face(a, 25, x + e), face(a, 33, x + e), 1.8, 1.8, 10)
            for e in (-1, 1): K.box(g, 'steel', face(a, 36.8, x + 16.4 * e), (1., w * .8, 1.2), frot(a))
    # a blunt head of three plates
    for x, w, h, m in ((136, 14, 11, 'armor'), (128, 22, 18, 'armor2'), (119, 30, 25, 'armor')):
        q, q0 = ob(w, h, .6), ob(w - 5, h - 4, .6); K.loft(g, 'hull', [[(x - 5, *p) for p in q], [(x + 1, *p) for p in q], [(x + 5, *p) for p in q0]])
        for j in range(8):
            k = (j + 1) % 8; K.plates(g, (V((x + 5.2, *q0[j])), V((x + 1.2, *q[j])), V((x + 1.2, *q[k])), V((x + 5.2, *q0[k]))), V((x - 40, 0, 0)), m, .9, .4, (6, 10), bolts=0, extras=0, cut=.2, alt=('armor2', .2))
    K.box(g, 'accent', (141.6, 0, 0), (1.4, 17, 4))
    # pedestals of the six guns, in the gaps
    for u in (1, -1):
        for x in (64, -56): K.box(g, 'armor2', (x, 0, 38 * u), (28, 25, 6)); K.cyl(g, 'dark', (x, 0, 41 * u), (x, 0, 42.4 * u), 10.6, 10.2, 32)
        K.box(g, 'armor2', (4, 38 * u, 0), (28, 6, 25)); K.cyl(g, 'dark', (4, 41 * u, 0), (4, 42.4 * u, 0), 10.6, 10.2, 32)
    # the bridge looks out of a slit
    K.box(g, 'armor2', (24, 0, 39), (30, 22, 9)); shell(K, g, [(40, ob(8, 3.6, .7, 45)), (34, ob(11, 6, .7, 46)), (12, ob(11, 6, .7, 46)), (4, ob(8, 4, .7, 45))], size=(4, 8), t=.7, alt=('armor2', .3)); K.box(g, 'glass', (38.4, 0, 47.4), (1.2, 15, 1.4), Matrix.Rotation(-.5, 3, 'Y')); sensors(K, g, 90, 51, 10, 11)
    for s in (1, -1): lamps(K, g, 34, 14, 11 * s, 46.6)
    hull(K, g, A8, block(-140, -102, [29, 27] * 4, 4, .9), size=(6, 16), t=.8, mat='armor2', alt=('armor', .35), skip=.05)
    for y in (13, -13):
        for z in (11, -11): nozzle(K, g, -140, y, z, 9.6, 18); K.tube(g, 'hazard' if y * z > 0 else 'armor', (-134, y, z), (-138, y, z), 11.6, 9.8, 28)
    for s in (1, -1):
        a = 0 if s > 0 else 180; radiator(K, g, a, 30, 56, -138, -106, sweep=2, n=6, taper=.98); rcs(K, g, a, 26, 112, 1.3); rcs(K, g, a, 28, -97, 1.3); rcs(K, g, 90 * s, 23, 112, 1.3); rcs(K, g, 90 * s, 28, -121, 1.3)
        for u in (1, -1): tank(K, g, -136, -104, 24 * s, 25 * u, 6.6, 'white' if u > 0 else 'armor2')
    for a in (22.5, 157.5, 202.5, 337.5): K.pipe(g, 'copper', [face(a, 31, 100), face(a, 31, -96)], 1.4, 8, 1)


def jackal(K, coll, root):
    g = 'S'; R = K.rng
    # half a frigate, cut down its length and closed with whatever was lying about
    P = lambda k, y=8.: [(y + 14 * k, 8 * k), (y + 7 * k, 14 * k), (y - 9 * k, 14 * k), (y - 10 * k, 5 * k), (y - 10 * k, -6 * k), (y - 9 * k, -13 * k), (y + 7 * k, -13 * k), (y + 14 * k, -7 * k)]
    shell(K, g, [(74, P(.45)), (60, P(.8)), (24, P(1.)), (-46, P(1.)), (-62, P(.86))], size=(5, 12), t=.45, alt=('hazard', .06), skip=.05); [patch(K, g, 180, 2.4, x, 19, 14, m) for x, m in ((44, 'accent'), (22, 'armor2'), (1, 'white'), (-20, 'hazard'), (-41, 'armor2'))]
    # the coil: cut out of some power station, strapped to the other side
    K.cyl(g, 'dark', (72, -18, 0), (-34, -18, 0), 3.4, None, 20)
    for i in range(9):
        x = 62 - i * 11; r = 10.4 - abs(i - 5) * .5; K.tube(g, 'copper', (x - 3, -18, 0), (x + 3, -18, 0), r, r - 4, 32); K.tube(g, 'armor2', (x + 3, -18, 0), (x + 4.4, -18, 0), r + .8, r - 4.4, 32); K.box(g, 'steel', (x, -9.4, 0), (3, 9, 3)); K.box(g, 'rubber', (x, -18, r + .6), (3, 2.4, 1.6))
    K.tube(g, 'white', (72, -18, 0), (80, -18, 0), 6, 3.2, 24); K.cyl(g, 'glass', (76, -18, 0), (81, -18, 0), 2.8, 2.2, 20); K.pipe(g, 'rubber', [(-40, -18, 0), (-46, -12, 6), (-48, 0, 8)], 1.6, 10, 2); K.pipe(g, 'copper', [(-40, -20, -3), (-48, -12, -8), (-50, 0, -8)], 1.3, 10, 2)
    # arms: two on its own side, one under the coil
    for y0, z0, s in ((16, 11, 1), (17, -11, 1), (-18, -13, -1)):
        a, b, c = V((52, y0, z0)), V((82, y0 + 11 * s, z0 * 1.7)), V((108, y0 + 5 * s, z0 * 1.25)); K.cyl(g, 'armor2', a, b, 2.4, 1.9, 14); K.cyl(g, 'hazard', b, c, 1.9, 1.2, 14); K.cyl(g, 'dark', b - V((2.4, 0, 0)), b + V((2.4, 0, 0)), 3.1, 3.1, 16); K.cyl(g, 'steel', a + V((-6, 1.5 * s, 0)), a.lerp(b, .55), 1., .8, 10)
        for u in (-1, 1): K.cyl(g, 'steel', c, c + V((8, -4 * s, 4.4 * u)), 1., .3, 10)
        K.box(g, 'armor2', a, (10, 7, 7))
    # bridge, where the frigate had it
    shell(K, g, [(20, ob(6, 2.8, .6, 15.4, 8)), (14, ob(8, 4.6, .6, 17, 8)), (-8, ob(8.4, 5, .6, 17, 8)), (-16, ob(6, 3, .6, 15.6, 8))], size=(3, 7), t=.35, alt=('accent', .1)); K.box(g, 'glass', (17.4, 8, 19.4), (1.3, 11, 2), Matrix.Rotation(-.55, 3, 'Y')); lamps(K, g, 12, -8, 16.4, 18); lamps(K, g, 12, -8, -.4, 18)
    K.cyl(g, 'dark', (-10, 10, 21), (-12, 10, 34), .6, .2, 8); K.box(g, 'copper', (-11, 10, 29), (.5, 9, .6)); K.cyl(g, 'white', (-4, 5, 21), (-4, 5, 25), 2.6, 2.2, 18)
    # engine room, one great drive that came off a freighter and two that did not
    hull(K, g, A8, [(p[0], [v * 1. for v in p[1]]) for p in block(-86, -54, [15, 14] * 4, 2.6, .9)], size=(4, 11), t=.5, mat='armor2', alt=('hazard', .08), skip=.08)
    turned(K, g, (0, 12, 0), [(-62, 6, 'dark'), (-68, 13, 'hazard'), (-73, 13, 'armor'), (-92, 13.6, 'armor2'), (-98, 11, 'dark'), (-100, 8, None)], 30); nozzle(K, g, -99, 12, 0, 11, 17)
    for z, m in ((9, 'accent'), (-9, 'white')): turned(K, g, (0, -14, z), [(-58, 3, 'dark'), (-62, 7, m), (-70, 7, 'armor2'), (-88, 7.4, 'dark'), (-91, 5, None)], 24); nozzle(K, g, -90, -14, z, 6, 11)
    radiator(K, g, 62, 17, 46, -84, -52, sweep=10, n=4, taper=.7); radiator(K, g, 118, 17, 38, -80, -54, sweep=4, n=3, taper=.8); radiator(K, g, 270, 16, 40, -84, -54, sweep=8, n=4, taper=.8)
    tank(K, g, -48, -14, 10, -18, 6, 'white'); tank(K, g, -46, -20, -2, -18, 4.6, 'accent'); K.cyl(g, 'dark', (10, 8, -12), (10, 8, -15), 8, 7.6, 28); K.cyl(g, 'dark', (40, 8, 12), (40, 8, 13.6), 7, 6.6, 28)
    for a, y, z, x in ((0, 20, 0, 58), (180, -26, 0, 14), (90, 7, 11.6, 58), (270, 7, -10.6, 58), (0, 26, 0, -78), (180, -21.6, 0, -76), (90, 4, 15, -58), (270, 4, -15, -58)): K.box(g, 'armor2', (x, y, z), (5, 4.4, 4.4)); K.box(g, 'dark', (x, y + (1.6 if a == 0 else -1.6 if a == 180 else 0), z + (1.6 if a == 90 else -1.6 if a == 270 else 0)), (3.4, 2.8, 2.8))


#         name       build    cell  grid          bevel ao detail
FLEET3 = [('Swift', swift, 2.5, (44, 16, 20), .035, 3.5, 1.5), ('Moth', moth, 6., (50, 26, 20), .1, 9, 3.4), ('Rhino', rhino, 7., (46, 20, 18), .12, 11, 4.), ('Jackal', jackal, 5., (48, 22, 24), .08, 7, 3.)]
