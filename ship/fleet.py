"""Six more ships. +X = bow, 1 unit = 1 m. Each yard has its own look: the Earth yard builds in angled plate, Titan in boxes with everything hanging outside, Centaurus long and thin with wide radiators.
SPARROW 110 m patrol boat (Earth)      a wedge with one gun on its back and a drive on each hip
MULE    150 m salvage tug (Titan)      four big drives on outriggers, a claw in front, a crane on its back
OX      280 m freighter (Titan)        a spine with containers on four sides
AEGIS   200 m frigate (Earth)          stands behind its own shield; missiles and point defence for everybody else
HERON   240 m survey ship (Centaurus)  a dish on a stalk and wings that radiate
WASP    160 m interceptor (Centaurus)  a gun, four drives in an X and nothing between"""
import math
from mathutils import Matrix, Vector as V
from cruiser import face, fbox, frot, nozzle, radiator, rcs, ports, hull, block, circ, truss, tank, vls, sensors
from escorts import shell, turned, A8

ob = lambda w, h, c=.55, z=0.: [(w, z - h * c), (w, z + h * c), (w * c, z + h), (-w * c, z + h), (-w, z + h * c), (-w, z - h * c), (-w * c, z - h), (w * c, z - h)]


def windows(K, g, x0, x1, y, z, step=2.6):
    n = int(abs(x1 - x0) / step)
    for i in range(n):
        for s in (1, -1):
            if K.rng.random() < .75: K.box(g, 'lamp', (x0 - i * step, y * s, z), (1., .3, .45))


def sparrow(K, coll, root):
    g = 'S'
    st = [(54, 2.4, 1.3), (44, 5., 2.6), (24, 8.4, 4.6), (2, 10.4, 6.), (-22, 10.8, 6.6), (-36, 9.4, 6.)]
    shell(K, g, [(x, ob(w, h, .42)) for x, w, h in st], size=(3., 8), alt=('armor2', .2), skip=.04)
    K.cyl(g, 'dark', (50, 0, -.4), (59, 0, -.4), .42, .2, 10)
    for s in (1, -1):                                                            # cheeks: a second plate over the bow, with the number of the yard
        K.loft(g, 'armor', [[(40, 4.2 * s, -1.6), (40, 6.4 * s, -.6), (40, 6.2 * s, 1.4), (40, 3.6 * s, 2.8)], [(14, 8.6 * s, -3.), (14, 11.6 * s, -1.), (14, 11.2 * s, 2.4), (14, 7.6 * s, 5.4)]])
        K.box(g, 'accent', (20, 10.6 * s, .7), (2.2, 1.6, 4.2))
    fbox(K, g, 'armor2', 90, 5.2, 8, 0, .4, (15, 12.5, 1.6))                     # the ring of the gun
    shell(K, g, [(-3, ob(3.4, 1.4, .6, 6.6)), (-9, ob(5.6, 3.2, .6, 7.6)), (-22, ob(6., 3.6, .6, 7.8)), (-30, ob(4.6, 2.2, .6, 7.2))], size=(2.4, 6), t=.28)
    K.box(g, 'glass', (-6., 0, 9.6), (.9, 6.6, 1.2), Matrix.Rotation(-.55, 3, 'Y')); windows(K, g, -11, -24, 5.9, 8.2)
    K.cyl(g, 'dark', (-20, 0, 11), (-22, 0, 19), .34, .12, 8); K.box(g, 'armor2', (-21, 0, 15.6), (.5, 5, .5)); K.cyl(g, 'red', (-22, 0, 19), (-22, 0, 19.5), .3, None, 8)
    for s in (1, -1):                                                            # the hips: a drive each, on a thick wing
        shell(K, g, [(-8, [(9 * s, -3.2), (17 * s, -2.2), (17 * s, 2.2), (9 * s, 3.2)]), (-32, [(9 * s, -4.2), (18 * s, -3.2), (18 * s, 3.2), (9 * s, 4.2)])], size=(3, 7))
        turned(K, g, (0, 22 * s, 0), [(2, 1.2, 'armor2'), (-2, 4.2, 'armor'), (-12, 6.2, 'accent'), (-14, 6.2, 'armor'), (-30, 6.4, 'armor2'), (-36, 5.6, 'dark'), (-38, 4, None)], 24)
        K.tube(g, 'steel', (.6, 22 * s, 0), (-2, 22 * s, 0), 4.7, 3.4, 24)
        nozzle(K, g, -37, 22 * s, 0, 5.6, 11); radiator(K, g, 62 if s > 0 else 118, 12, 27, -36, -16, sweep=9, n=4, taper=.6)
        rcs(K, g, 0 if s > 0 else 180, 28.4, -22, .42); rcs(K, g, 0 if s > 0 else 180, 7., 36, .4)
        K.box(g, 'red' if s > 0 else 'lamp', (-6, 26.8 * s, 0), (1.2, .6, .6))
    for u in (1, -1): rcs(K, g, 90 * u, 2.6 if u > 0 else 3., 44, .4); rcs(K, g, 90 * u, 6.2, -33, .4)
    shell(K, g, [(-36, ob(8.4, 5.4)), (-44, ob(8.8, 5.8)), (-47, ob(7.2, 4.8))], mat='armor2', size=(2.4, 7)); nozzle(K, g, -47, 0, 0, 3.4, 7)
    K.box(g, 'dark', (6, 0, -6.4), (26, 5, 1.6)); [K.cyl(g, 'white', (12 - i * 8, 0, -8.2), (6.4 - i * 8, 0, -8.2), 1.9, None, 18) for i in range(3)]


def mule(K, coll, root):
    g = 'S'
    hull(K, g, A8, block(-34, 24, [15, 13.2] * 4, 3, .9), size=(5, 11), t=.5, gap=.35, skip=.12, alt=('hazard', .06))
    for a in (45, 135, 225, 315): tank(K, g, -30, 18, *face(a, 21, 0)[1:], 6.4, 'white' if a < 180 else 'armor2')
    for x in (-24, -6, 12):
        K.tube(g, 'dark', (x - 1, 0, 0), (x + 1, 0, 0), 28, 25.6, 32)
        for a in range(0, 360, 30): K.box(g, 'steel', face(a, 28, x), (3, 2.4, .8), frot(a))
    # the claw: four jointed arms round the winch, open
    K.tube(g, 'accent', (24, 0, 0), (30, 0, 0), 16, 9, 32); K.cyl(g, 'dark', (22, 0, 0), (33, 0, 0), 7, 5.4, 24); K.cyl(g, 'copper', (33, 0, 0), (38, 0, 0), 3, 1.2, 16)
    for a in (45, 135, 225, 315):
        p = [face(a, 14, 29), face(a, 27, 44), face(a, 28, 58), face(a, 17, 72)]
        for i, r in ((0, 2.4), (1, 2.), (2, 1.5)):
            K.cyl(g, 'hazard' if i == 1 else 'armor2', p[i], p[i + 1], r, r * .8, 10); K.cyl(g, 'dark', p[i] - V(face(a + 90, 2.6, 0)), p[i] + V(face(a + 90, 2.6, 0)), 1.7, None, 14)
        K.box(g, 'steel', face(a, 14.5, 74), (6, 5, 1.6), frot(a)); K.pipe(g, 'rubber', [face(a, 17, 29, 1.6), face(a, 30, 43, 1.6), face(a, 31, 57, 1.6)], .45, 8, 2)
    # bridge: a cabin on a mast, looking over the claw
    K.box(g, 'armor2', (10, 0, 21), (10, 7, 16)); shell(K, g, [(20, ob(6.4, 3.4, .7, 31)), (15, ob(8, 4.8, .7, 31.4)), (-2, ob(8, 4.8, .7, 31.4)), (-6, ob(6, 3.6, .7, 31))], size=(3, 6), t=.3, alt=('hazard', .1))
    K.box(g, 'glass', (19.4, 0, 32), (1.4, 10, 3)); windows(K, g, 12, -2, 8.2, 32)
    # crane along the back
    K.cyl(g, 'dark', (-18, 0, 14), (-18, 0, 27), 4, 3.4, 20); truss_ = [(-18, 0, 29), (-60, 0, 33)]
    for y, z in ((2, -2), (-2, -2), (0, 2)): K.cyl(g, 'hazard', (-14, y, 29 + z), (-62, y * .6, 33 + z * .6), .6, .45, 8)
    for i in range(10): f = i / 9; K.box(g, 'accent', (-16 - 44 * f, 0, 29.2 + 4 * f), (.6, 4 - 1.4 * f, 4 - 1.4 * f))
    K.cyl(g, 'dark', (-60, 0, 32), (-60, 0, 20), .2, None, 6); K.box(g, 'steel', (-60, 0, 18.6), (2.4, 2.4, 2.8))
    # drives, on outriggers wide enough to swing round
    for a in (0, 90, 180, 270):
        if a != 90: K.box(g, 'armor2', face(a, 24, -44), (12, 5, 22), frot(a))
        else: K.box(g, 'armor2', face(a, 15, -48), (12, 5, 6), frot(a))
    for s in (1, -1):
        for z in (16, -16):
            c = (0, 27 * s, z); K.cyl(g, 'armor2', (-38, 12 * s, z * .5), (-42, 24 * s, z * .92), 3.4, 2.8, 14)
            turned(K, g, c, [(-28, 3, 'dark'), (-31, 7, 'armor2'), (-36, 9, 'hazard'), (-39, 9, 'armor'), (-50, 9.4, 'armor2'), (-54, 8, 'dark'), (-56, 5, None)], 28); nozzle(K, g, -55, 27 * s, z, 8.6, 15); K.tube(g, 'dark', (-44, 27 * s, z), (-47, 27 * s, z), 11.4, 9.6, 28)
        rcs(K, g, 0 if s > 0 else 180, 16.5, 18, .7); radiator(K, g, 0 if s > 0 else 180, 27, 46, -26, 4, sweep=0, n=4, taper=.9)
    hull(K, g, A8, block(-58, -34, [12, 11] * 4, 2, .9), size=(4, 10), mat='armor2'); [rcs(K, g, a, 13 if a == 270 else 16, 20, .7) for a in (270,)]; rcs(K, g, 270, 12, -52, .7); rcs(K, g, 90, 12, -54, .7)
    fbox(K, g, 'armor2', 270, 13.6, -8, 0, .6, (16, 14, 2.4))


def ox(K, coll, root):
    g = 'S'; R = K.rng
    truss(K, g, -96, 86, 7, 14, 1.1)
    for a in A8[::2]: K.pipe(g, 'copper' if a % 180 else 'rubber', [face(a, 8.6, 84), face(a, 8.6, -94)], .9, 8, 1)
    for i in range(6):                                                           # six rows of containers, four stacks round the spine
        x = 68 - i * 29.4
        K.tube(g, 'armor2', (x + 14, 0, 0), (x + 15.6, 0, 0), 25, 20, 8, phase=math.pi / 8)
        for a in (0, 90, 180, 270):
            for t in (-6.4, 6.4):
                for d in (15, 26.4):
                    if R.random() < .07: continue
                    m = R.choice(('accent', 'accent', 'white', 'armor2', 'armor', 'hazard', 'armor2', 'dark')); K.box(g, m, face(a, d, x, t), (26.4, 12, 10.6), frot(a))
                    for j in range(7): K.box(g, 'dark', face(a, d + 5.4, x - 11 + j * 3.7, t), (.7, 11.4, .35), frot(a))
                    for e in (-13.3, 13.3): K.box(g, 'steel', face(a, d, x + e, t), (.4, 12.4, 11), frot(a))
        for a in (45, 135, 225, 315): K.cyl(g, 'dark', face(a, 10, x + 14.8), face(a, 32, x + 14.8), 1.2, .8, 8)
    # the head: bridge block with a wide window
    hull(K, g, A8, [(86, [24, 21] * 4), (92, [27, 24] * 4), (112, [26, 23] * 4), (126, [18, 16] * 4)], size=(6, 14), t=.6, gap=.4, alt=('armor2', .3))
    K.box(g, 'glass', (120.6, 0, 11.5), (6, 22, 5), Matrix.Rotation(.75, 3, 'Y')); ports(K, g, 0, 27.4, 92, 112, (-8, -4, 4, 8), 3.4, .7); ports(K, g, 180, 27.4, 92, 112, (-8, -4, 4, 8), 3.4, .7)
    turned(K, g, (0, 0, -9), [(136, .1, 'dark'), (134, 6, 'white'), (131, 9, 'armor2'), (124, 9.4, 'dark'), (120, 6, None)], 28)
    fbox(K, g, 'accent', 90, 26, 102, 0, .9, (4, 28, 1.4)); sensors(K, g, 90, 25, 96, 16)
    # the stern: round tanks and two big slow drives
    for a in (45, 135, 225, 315): tank(K, g, -122, -94, *face(a, 25, 0)[1:], 11, 'white')
    hull(K, g, A8, block(-140, -118, [31, 28] * 4, 3, .9), size=(6, 15), t=.7, gap=.45, alt=('armor2', .3), skip=.1)
    for s in (1, -1):
        nozzle(K, g, -140, 15 * s, 0, 13.6, 22); radiator(K, g, 0 if s > 0 else 180, 33, 66, -138, -104, sweep=8, n=5, taper=.85); rcs(K, g, 0 if s > 0 else 180, 27.5, 106, 1.2); rcs(K, g, 0 if s > 0 else 180, 31, -124, 1.2)
        for u in (1, -1): nozzle(K, g, -140, 0, 18 * u, 5.4, 12)
    for u in (1, -1): rcs(K, g, 90 * u, 27, 112, 1.2); rcs(K, g, 90 * u, 31, -126, 1.2)


def aegis(K, coll, root):
    g = 'S'
    # the shield: a dished octagon standing in front of the ship
    for x0, x1, r0, r1, m in ((92, 86, 13, 25, 'armor'), (86, 77, 25, 38, 'armor'), (77, 72, 38, 41, 'armor2')):
        R = [[V((x, r * math.cos(math.radians(a + 22.5)), r * .86 * math.sin(math.radians(a + 22.5)))) for a in A8] for x, r in ((x0, r0), (x1, r1))]
        for j in range(8):
            k = (j + 1) % 8; q = (R[0][j], R[1][j], R[1][k], R[0][k]); K.plates(g, q, V((40, 0, 0)), m, .9, .4, (6, 11), bolts=0, extras=0, cut=.2, alt=('armor2', .2))
        K.loft(g, 'hull', [[V((p.x - 1.6, p.y * .97, p.z * .97)) for p in r] for r in R])
    K.cyl(g, 'dark', (93.6, 0, 0), (86, 0, 0), 10, 12, 8, phase=math.pi / 8); K.cyl(g, 'accent', (94.4, 0, 0), (93, 0, 0), 5, 7, 24)
    for a in A8:
        K.cyl(g, 'armor2', face(a + 22.5, 33 * (.94 if a % 90 else 1), 74), face(a + 22.5, 13, 44), 1.5, 1.9, 10); fbox(K, g, 'dark', a, 34 if a % 180 == 0 else 30, 74, 0, .4, (5, 8, 4))
    # the ship behind it
    st = [(56, 9, 8), (46, 15, 12.5), (10, 18, 15), (-40, 18, 15), (-60, 16, 13)]
    shell(K, g, [(x, ob(w, h, .5)) for x, w, h in st], size=(5, 13), t=.45, alt=('armor2', .18), skip=.04)
    for u in (1, -1):
        shell(K, g, [(-6, ob(7, 3, .6, 16.5 * u)), (-12, ob(10, 5.2, .6, 18 * u)), (-36, ob(10.6, 5.6, .6, 18 * u)), (-46, ob(8, 3, .6, 16.5 * u))], size=(3.2, 8), t=.35, alt=('accent', .05))
        fbox(K, g, 'armor2', 90 * u, 14.6, 22, 0, .6, (22, 20, 2.2)); K.box(g, 'glass', (-9.4, 0, 21.4 * u), (1.2, 12, 1.8), Matrix.Rotation(-.6 * u, 3, 'Y')); windows(K, g, -14, -36, 10.4, 20 * u)
        K.box(g, 'dark', (-24, 0, 26 * u), (3, 3, 6)); K.box(g, 'armor2', (-24, 0, 31 * u), (2.4, 22, 7), Matrix.Rotation(.18 * u, 3, 'Y')); K.box(g, 'copper', (-22.6, 0, 31 * u), (.5, 20, 5.6), Matrix.Rotation(.18 * u, 3, 'Y'))
    for s in (1, -1):
        a = 0 if s > 0 else 180; vls(K, g, a, 17.4, -8, 9, 3, 3.6); fbox(K, g, 'accent', a, 17.4, 14, 0, .6, (3, 13, 1.2))
        radiator(K, g, 38 if s > 0 else 142, 21, 48, -80, -48, sweep=12, n=5, taper=.7); radiator(K, g, -38 if s > 0 else 218, 21, 48, -80, -48, sweep=12, n=5, taper=.7)
        for u in (1, -1): nozzle(K, g, -80, 11 * s, 8 * u, 7.2, 15)
        rcs(K, g, a, 15, 46, .8); rcs(K, g, a, 17.6, -68, .8)
    for u in (1, -1): rcs(K, g, 90 * u, 12.6, 46, .8); rcs(K, g, 90 * u, 15.4, -68, .8)
    hull(K, g, A8, block(-80, -58, [18, 16.6] * 4, 2.5, .9), size=(4, 12), t=.5, mat='armor2', alt=('armor', .3))


def heron(K, coll, root):
    g = 'S'
    # the dish
    prof = [(i / 9, 104 + 15 * (i / 9) ** 2) for i in range(10)]
    B = [circ(x, 0, 0, 42 * f, 48) for f, x in prof[1:]]; K.shell(g, 'white', B[:-1], .4); K.shell(g, 'accent', B[-2:], .4); K.shell(g, 'armor2', [[p - V((.5, 0, 0)) for p in r] for r in B], .9)
    K.tube(g, 'steel', (117.6, 0, 0), (119.4, 0, 0), 43, 41, 48); K.cyl(g, 'dark', (100, 0, 0), (106, 0, 0), 7, 5, 24)
    for a in (30, 150, 270): K.cyl(g, 'armor2', face(a, 41, 118.6), face(a, 2.6, 139), .7, .5, 8)
    turned(K, g, (0, 0, 0), [(144, .1, 'red'), (142.6, 1.6, 'accent'), (140, 3.4, 'dark'), (136, 3., 'copper'), (134, 1.2, None)], 20)
    for a in range(0, 360, 45): K.cyl(g, 'dark', face(a, 34, 112), face(a, 6, 84), .8, .8, 8)
    # the stalk: laboratories strung like beads on a tube
    K.cyl(g, 'hull', (102, 0, 0), (-70, 0, 0), 4.2, None, 24)
    for x, r, L, m in ((70, 9.5, 20, 'armor'), (43, 11, 22, 'white'), (12, 12, 26, 'armor'), (-20, 10, 20, 'white')):
        turned(K, g, (0, 0, 0), [(x + L / 2, 4, 'dark'), (x + L / 2 - 2, r * .8, m), (x + L / 2 - 5, r, m), (x + 1, r, 'accent'), (x, r, m), (x - L / 2 + 5, r, m), (x - L / 2 + 2, r * .8, 'dark'), (x - L / 2, 4, None)], 32)
        for a in range(0, 360, 20):
            for k in (-.22, .12, .28):
                if K.rng.random() < .5: K.box(g, 'lamp', face(a, r + .1, x + L * k), (1.1, .8, .3), frot(a))
    K.box(g, 'glass', (22.6, 0, 10.4), (3, 9, 3.4), Matrix.Rotation(-.7, 3, 'Y'))
    for a, x in ((90, 43), (270, 12), (90, -20)):                                # instruments on booms
        K.cyl(g, 'dark', face(a, 9, x), face(a, 33, x), .7, .4, 8); K.box(g, 'copper', face(a, 34, x), (7, 7, 2.4), frot(a)); K.cyl(g, 'glass', face(a, 35, x), face(a, 38, x), 2.6, 2.2, 20)
    # wings that radiate
    for s in (1, -1):
        a = 0 if s > 0 else 180; radiator(K, g, a, 13, 92, -66, -28, sweep=30, n=9, taper=.42); K.cyl(g, 'armor2', (-30, 4 * s, 0), (-62, 90 * s, 0), 1.6, .7, 12); K.cyl(g, 'red' if s > 0 else 'lamp', (-78, 92 * s, 0), (-80, 92 * s, 0), .8, .6, 10)
        rcs(K, g, a, 9.6, 74, .7); rcs(K, g, a, 12.6, -88, .7); tank(K, g, -92, -52, 0, 12 * s, 6.6, 'white')
    for u in (1, -1): rcs(K, g, 90 * u, 9.6, 74, .7); rcs(K, g, 90 * u, 12.6, -96, .7)
    hull(K, g, A8, block(-104, -72, [13, 12] * 4, 3, .8), size=(5, 10), t=.4, alt=('armor2', .3)); fbox(K, g, 'armor2', 90, 12.4, -84, 0, .5, (15, 13, 1.6)); nozzle(K, g, -104, 0, 0, 10, 20)


def wasp(K, coll, root):
    g = 'S'
    # the gun is the ship: a slender body round the barrel
    st = [(74, 1.8, 1.8), (62, 3.6, 3.4), (34, 5.2, 5.), (4, 5.4, 5.4), (-14, 4.2, 4.6)]
    shell(K, g, [(x, ob(w, h, .5)) for x, w, h in st], size=(2.6, 9), t=.3, alt=('accent', .05), skip=.05)
    K.tube(g, 'steel', (74, 0, 0), (82, 0, 0), 1.9, 1.1, 20); K.tube(g, 'copper', (78, 0, 0), (79.6, 0, 0), 2.6, 1.8, 20)
    for x in (56, 42, 28): K.tube(g, 'armor2', (x - .8, 0, 0), (x + .8, 0, 0), 6.6, 4., 8, phase=math.pi / 8)
    shell(K, g, [(26, ob(2.4, 1.2, .6, 6.2)), (19, ob(3.6, 2.6, .6, 7.)), (6, ob(3.4, 2.2, .6, 6.8)), (-4, ob(1.6, 1., .6, 5.8))], size=(2, 5), t=.22); K.box(g, 'glass', (21.6, 0, 8.4), (3.4, 4.2, 1.), Matrix.Rotation(.42, 3, 'Y'))
    # the waist: bare frame and two drums
    truss(K, g, -34, -12, 2.6, 4, .45)
    for s in (1, -1): turned(K, g, (0, 5.6 * s, 0), [(-14, 1.4, 'copper'), (-16, 3., 'white'), (-30, 3., 'dark'), (-32, 1.4, None)], 20)
    shell(K, g, [(-32, ob(6, 6, .5)), (-38, ob(9, 9, .5)), (-60, ob(9.6, 9.6, .5)), (-66, ob(7.6, 7.6, .5))], size=(3, 8), t=.35, alt=('armor2', .25))
    for a in (45, 135, 225, 315):                                                # four drives in an X
        p = face(a, 22, 0); shell_ = [(-40, 1.), (-60, 1.)]
        K.loft(g, 'armor2', [[face(a, 8, -40, -1.6), face(a, 8, -40, 1.6), face(a, 18, -44, 1.2), face(a, 18, -44, -1.2)], [face(a, 8, -58, -1.6), face(a, 8, -58, 1.6), face(a, 18, -58, 1.2), face(a, 18, -58, -1.2)]])
        turned(K, g, (0, p.y, p.z), [(-26, .2, 'accent'), (-29, 2., 'armor2'), (-37, 5.2, 'armor'), (-56, 5.8, 'armor2'), (-61, 4.8, 'dark'), (-62, 3., None)], 24); nozzle(K, g, -61.5, p.y, p.z, 5.6, 15)
        for h in (-1, 1): K.box(g, 'dark', V((-46, 0, 0)) + V(face(a, 27.6, 0, h * 1.6)), (9, .8, .8), frot(a))
    for u in (1, -1): radiator(K, g, 90 * u, 9, 44, -62, -34, sweep=26, n=5, taper=.35)
    for s in (1, -1): radiator(K, g, 0 if s > 0 else 180, 9, 30, -60, -38, sweep=14, n=4, taper=.5); rcs(K, g, 0 if s > 0 else 180, 4.4, 50, .36); rcs(K, g, 0 if s > 0 else 180, 9.6, -63, .4)
    for u in (1, -1): rcs(K, g, 90 * u, 4.4, 50, .36); rcs(K, g, 90 * u, 9.6, -64, .4)
    fbox(K, g, 'armor2', 270, 5.2, 14, 0, .3, (12, 9.4, 1.2))


#        name      build    cell  grid          bevel ao detail
FLEET = [('Sparrow', sparrow, 2.5, (50, 26, 20), .05, 4, 1.8), ('Mule', mule, 4., (42, 26, 20), .07, 7, 2.6), ('Ox', ox, 7., (48, 22, 14), .12, 12, 4.), ('Aegis', aegis, 5., (40, 24, 22), .08, 7, 3.),
         ('Heron', heron, 5., (60, 40, 20), .08, 8, 3.), ('Wasp', wasp, 4., (42, 18, 26), .06, 5, 2.)]

from fleet2 import FLEET2
FLEET += FLEET2          # four more, and the frontier yard
from fleet3 import FLEET3
FLEET += FLEET3          # two that take ships whole, one that stays whole, and the post
from fleet4 import FLEET4
FLEET += FLEET4          # the big ones
from fleet5 import FLEET5
from fleet6 import FLEET6
FLEET += FLEET5 + FLEET6          # for people who have made it
