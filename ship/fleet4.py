"""The big ones between a cruiser and a carrier.
GREYHOUND 310 m fast cruiser (Centauri)     two thin hulls side by side and a sail of radiators between them
WOLFHOUND 640 m battlecruiser (Earth yard)  a heavy gun with plate round it and engines enough to choose its distance
HERMIT    520 m repair ship (Titan)         a dock that flies: an open cage in front, workshops behind, cranes on both
MAMMOTH   900 m bulk freighter (Titan)      containers, more containers, and a town at the back"""
import math
from mathutils import Matrix, Vector as V
from cruiser import face, fbox, frot, nozzle, radiator, rcs, hull, block, truss, tank, sensors, ports
from escorts import shell, turned, A8
from fleet2 import ob, lamps


def greyhound(K, coll, root):
    g = 'S'
    for s in (1, -1):
        y = 26 * s; oc = lambda w, h, z=0: ob(w, h, .5, z, y)
        shell(K, g, [(x, oc(w, h)) for x, w, h in ((150, .8, .8), (128, 4, 3.6), (70, 8.4, 7.4), (-60, 9, 8.2), (-104, 7.6, 7))], mat='white', size=(5, 17), t=.35, gap=.25, alt=('armor', .3), skip=.02)
        K.cyl(g, 'dark', (149, y, 0), (161, y, 0), .5, .12, 10); K.box(g, 'accent', (104, y, 5.8), (22, 3, .8), Matrix.Rotation(.05, 3, 'Y')); lamps(K, g, 60, -40, y + 8.7 * s, 2.5, 5)
        turned(K, g, (0, y, 0), [(-98, 7, 'dark'), (-104, 9.6, 'armor2'), (-126, 9.6, 'accent'), (-129, 9.6, 'armor2'), (-134, 8, 'dark'), (-136, 6, None)], 32); nozzle(K, g, -135, y, 0, 8.4, 18)
        radiator(K, g, 0 if s > 0 else 180, 34, 84, -112, -40, sweep=34, n=7, taper=.45); K.cyl(g, 'armor2', (-38, 33 * s, 0), (-78, 86 * s, 0), 1.4, .6, 12)
        tank(K, g, -92, -44, y, -11.4, 4.4, 'white'); rcs(K, g, 0 if s > 0 else 180, 31.6, 108, .8); rcs(K, g, 0 if s > 0 else 180, 34.6, -30, .8)
        for u in (1, -1): K.box(g, 'armor2', (112, y, 5.4 * u), (6, 5, 2)); K.box(g, 'dark', (112, y, 6.6 * u), (4, 3.4, 1.)); K.box(g, 'armor2', (-118, y, 10 * u), (6, 5, 2)); K.box(g, 'dark', (-118, y, 11.2 * u), (4, 3.4, 1.))
        for x, u in ((44, 1), (2, -1)): K.cyl(g, 'dark', (x, y, 7.6 * u), (x, y, 9.6 * u), 7.4, 7., 28)
    # what holds them together: a pod with the bridge, two beams and a sail
    for x, w in ((52, 9), (-26, 12)): shell(K, g, [(x + w, [(-20, -1.4), (20, -1.4), (20, 1.4), (-20, 1.4)]), (x - w, [(-20, -2.2), (20, -2.2), (20, 2.2), (-20, 2.2)])], size=(5, 8), t=.3)
    shell(K, g, [(84, ob(1.6, 1.2, .5)), (70, ob(6, 4.6, .5)), (30, ob(7.4, 6.2, .5)), (4, ob(6, 5, .5))], size=(3.4, 9), t=.3, mat='white', alt=('accent', .06)); K.box(g, 'glass', (67, 0, 4.6), (9, 7, 1.6), Matrix.Rotation(.3, 3, 'Y')); lamps(K, g, 56, 14, 7.3, 2, 3); lamps(K, g, 56, 14, -7.3, 2, 3)
    turned(K, g, (0, 0, 0), [(4, 3, 'dark'), (0, 6.4, 'armor2'), (-14, 6.4, 'copper'), (-18, 6.4, 'armor2'), (-60, 6.4, 'white'), (-64, 6.4, 'armor2'), (-70, 3, None)], 28)
    for u in (1, -1): radiator(K, g, 90 * u, 6, 38, -66, -18, sweep=16, n=5, taper=.6)
    for x in (-58, -72): K.cyl(g, 'armor2', (x, 18, 0), (x, -18, 0), 1.8, 1.8, 12)
    K.cyl(g, 'dark', (24, 0, 6), (22, 0, 19), .5, .2, 8); K.box(g, 'copper', (23, 0, 15), (.6, 8, .7))


def wolfhound(K, coll, root):
    g = 'S'
    shell(K, g, [(x, ob(w, h, .5)) for x, w, h in ((210, 26, 22), (150, 36, 29), (20, 42, 33), (-170, 42, 33), (-216, 36, 28))], size=(12, 30), t=1.1, gap=.7, alt=('armor2', .2), skip=.03)
    # the gun: rails with plate standing off from them like jaws
    K.cyl(g, 'dark', (212, 0, 0), (318, 0, 0), 7, 5.6, 28); K.tube(g, 'steel', (310, 0, 0), (322, 0, 0), 8.2, 4.6, 28)
    for i in range(7): K.tube(g, 'copper' if i % 2 else 'armor2', (226 + i * 13, 0, 0), (232 + i * 13, 0, 0), 11.4 - i * .5, 6, 24)
    for u in (1, -1):
        shell(K, g, [(304, [(-9, 13 * u), (9, 13 * u), (7, 17 * u), (-7, 17 * u)]), (280, [(-15, 13 * u), (15, 13 * u), (12, 22 * u), (-12, 22 * u)]), (206, [(-20, 13 * u), (20, 13 * u), (17, 30 * u), (-17, 30 * u)])], size=(9, 20), t=1.3, gap=.6, alt=('armor2', .15)); K.box(g, 'accent', (272, 0, 23.4 * u), (6, 20, 1.2), Matrix.Rotation(.1 * u, 3, 'Y'))
        for x in (218, 250): K.box(g, 'dark', (x, 0, 11 * u), (6, 12, 6))
    for s in (1, -1):
        a = 0 if s > 0 else 180
        shell(K, g, [(262, [(16 * s, -8), (24 * s, -5), (24 * s, 5), (16 * s, 8)]), (206, [(16 * s, -14), (34 * s, -9), (34 * s, 9), (16 * s, 14)])], size=(8, 18), t=1.1, gap=.6)
        # belts of plate along the sides, engines beside the engines
        for i in range(8): K.box(g, 'armor', face(a, 45.5, 128 - i * 38), (35, 26, 3.6), frot(a)); K.box(g, 'armor2' if i % 4 else 'accent', face(a, 47.8, 128 - i * 38), (28, 7, 1.2), frot(a))
        turned(K, g, (0, 52 * s, 0), [(-120, 4, 'dark'), (-134, 14, 'armor'), (-160, 18, 'armor2'), (-164, 18, 'armor'), (-262, 19, 'dark'), (-272, 16, 'dark'), (-276, 11, None)], 36); nozzle(K, g, -274, 52 * s, 0, 16, 32)
        for x in (-150, -230): K.box(g, 'armor2', (x, 40 * s, 0), (22, 14, 13))
        for u in (1, -1): nozzle(K, g, -262, 17 * s, 14 * u, 13, 26); radiator(K, g, (38 if s > 0 else 142) * u, 40, 98, -250, -150, sweep=26, n=7, taper=.7)
        rcs(K, g, a, 47, 170, 2.2); rcs(K, g, a, 72, -200, 2.2); ports(K, g, a, 43.4, -100, 60, (-22, 22), 6, .6)
    hull(K, g, A8, block(-264, -210, [36, 31] * 4, 5, .9), size=(9, 24), t=1.1, mat='armor2', alt=('armor', .3))
    for u in (1, -1):
        for x in (110, 40, -110): K.box(g, 'armor2', (x, 0, 35 * u), (46, 40, 5)); K.cyl(g, 'dark', (x, 0, 37 * u), (x, 0, 39.6 * u), 17, 16.4, 36)
        rcs(K, g, 90 * u, 30, 176, 2.2); rcs(K, g, 90 * u, 32, -226, 2.2)
    shell(K, g, [(-10, ob(12, 6, .7, 42)), (-20, ob(17, 11, .7, 45)), (-62, ob(18, 12, .7, 45)), (-78, ob(13, 7, .7, 42))], size=(6, 14), t=.8, alt=('accent', .05)); shell(K, g, [(-28, ob(9, 4, .7, 60)), (-34, ob(11, 6, .7, 61)), (-54, ob(11, 6, .7, 61)), (-62, ob(8, 4, .7, 60))], size=(5, 9), t=.6); K.box(g, 'glass', (-29.6, 0, 62.4), (1.8, 17, 3), Matrix.Rotation(-.5, 3, 'Y')); sensors(K, g, 90, 67, -48, 26)
    for s in (1, -1): lamps(K, g, -22, -60, 18 * s, 47, 5); lamps(K, g, -36, -54, 11.2 * s, 62, 4)


def hermit(K, coll, root):
    g = 'S'; R = K.rng
    # the cage: four long beams, frames, and nothing inside but light
    for a in (45, 135, 225, 315):
        p = face(a, 70, 0); K.box(g, 'armor2', (130, p.y, p.z), (252, 11, 11)); K.box(g, 'hazard', (130, p.y * 1.09, p.z * 1.09), (244, 5, 2.4), frot(a))
        for i in range(12): K.box(g, 'lamp', face(a, 62.6, 20 + i * 20), (5, 1.6, .8), frot(a))
    for i in range(6):
        x = 12 + i * 47
        for a in (0, 90, 180, 270): K.box(g, 'armor' if i % 2 else 'armor2', face(a, 52, x), (9, 92, 7), frot(a)); K.box(g, 'steel', face(a, 56.2, x), (4, 84, 1.6), frot(a))
    for a in (0, 90, 180, 270):
        for i in range(5): K.cyl(g, 'dark', face(a, 53, 16 + i * 47, -46), face(a, 53, 56 + i * 47, 46), 1.5, 1.5, 8)
    # cranes on rails, each reaching for something that is not there today
    for x, a, r, t in ((224, 90, 26, 14), (150, 0, 20, -10), (78, 180, 24, 12), (190, 270, 22, -14)):
        b, c = face(a, 50, x), face(a, r, x - 14, t); K.box(g, 'accent', face(a, 48, x), (16, 20, 9), frot(a)); K.cyl(g, 'armor2', b, c, 2.8, 1.9, 14); K.cyl(g, 'dark', c - V((3, 0, 0)), c + V((3, 0, 0)), 3.4, 3.4, 14); K.cyl(g, 'hazard', c, c + (face(a, 0, x + 6, 0) - c) * .8, 1.8, .9, 12)
    # workshops
    hull(K, g, A8, [(2, [52, 49] * 4), (-10, [58, 54] * 4), (-120, [58, 54] * 4), (-132, [50, 47] * 4)], size=(12, 28), t=1.2, gap=.7, alt=('armor2', .3), skip=.05)
    K.tube(g, 'dark', (2, 0, 0), (6, 0, 0), 46, 30, 8, phase=math.pi / 8); K.cyl(g, 'lamp', (3, 0, 0), (5, 0, 0), 26, 26, 8, phase=math.pi / 8)
    for s in (1, -1):                                                            # the foundries: drums that glow at the seams
        turned(K, g, (0, 70 * s, 0), [(-14, 6, 'dark'), (-20, 22, 'armor2'), (-46, 22, 'hazard'), (-52, 22, 'armor'), (-86, 22, 'copper'), (-90, 22, 'armor2'), (-116, 18, 'dark'), (-120, 8, None)], 36)
        for x in (-34, -70, -104): K.box(g, 'steel', (x, 57 * s, 0), (9, 12, 18)); K.tube(g, 'red', (x - 1, 70 * s, 0), (x + 1, 70 * s, 0), 22.5, 21.6, 36)
        a = 0 if s > 0 else 180; radiator(K, g, a, 40, 104, -226, -150, sweep=6, n=7, taper=.9); rcs(K, g, a, 62, 230, 2); rcs(K, g, a, 47, -146, 2)
        nozzle(K, g, -218, 24 * s, 0, 20, 36)
        for u in (1, -1): tank(K, g, -206, -138, 30 * s, 48 * u, 13, 'white' if s * u > 0 else 'armor2'); nozzle(K, g, -218, 0, 27 * u, 9, 20)
    for u in (1, -1): rcs(K, g, 90 * u, 57, 230, 2); rcs(K, g, 90 * u, 46, -178, 2)
    hull(K, g, A8, block(-220, -130, [45, 42] * 4, 5, .9), size=(11, 26), t=1.1, mat='armor2', alt=('armor', .3), skip=.07)
    # the bridge looks forward into the cage, over its top
    K.box(g, 'armor2', (-52, 0, 64), (40, 34, 16)); shell(K, g, [(-26, ob(16, 6, .7, 78)), (-34, ob(21, 10, .7, 80)), (-70, ob(21, 10, .7, 80)), (-80, ob(16, 7, .7, 78))], size=(6, 13), t=.7, alt=('hazard', .06)); K.box(g, 'glass', (-28.6, 0, 81.6), (2, 31, 5), Matrix.Rotation(-.4, 3, 'Y')); sensors(K, g, 90, 90, -66, 22)
    for s in (1, -1): lamps(K, g, -36, -70, 21.4 * s, 81, 5)
    for i in range(9): K.box(g, R.choice(('white', 'accent', 'hazard', 'armor2')), (-20 - i % 5 * 20, -30 + i // 5 * 16, -62), (17, 13, 10))


def mammoth(K, coll, root):
    g = 'S'; R = K.rng
    truss(K, g, -230, 370, 17, 18, 2.6)
    for a in A8[::2]: K.pipe(g, 'copper' if a % 180 else 'rubber', [face(a, 21, 366), face(a, 21, -228)], 2.2, 8, 1)
    for i in range(8):
        x = 326 - i * 72; K.tube(g, 'armor2', (x + 34, 0, 0), (x + 38.4, 0, 0), 66, 54, 8, phase=math.pi / 8)
        for a in (0, 90, 180, 270):
            for t in (-34, 0, 34):
                for d in (38, 66, 94):
                    if d == 94 and abs(t) > 1 and R.random() < .5 or R.random() < .05: continue
                    m = R.choice(('accent', 'accent', 'white', 'armor2', 'armor', 'hazard', 'armor2', 'dark')); K.box(g, m, face(a, d, x, t), (64, 32, 26), frot(a))
                    for j in range(8): K.box(g, 'dark', face(a, d + 13.2, x - 27 + j * 7.7, t), (1.7, 30, .9), frot(a))
                    for e in (-32.3, 32.3): K.box(g, 'steel', face(a, d, x + e, t), (1., 33, 27), frot(a))
        for a in (45, 135, 225, 315): K.cyl(g, 'dark', face(a, 24, x + 36), face(a, 84, x + 36), 3, 2, 8)
    hull(K, g, A8, [(368, [58, 52] * 4), (380, [66, 60] * 4), (412, [62, 56] * 4), (440, [38, 34] * 4)], size=(15, 34), t=1.5, gap=1, alt=('armor2', .3)); turned(K, g, (0, 0, 0), [(456, 5, 'white'), (450, 16, 'armor2'), (438, 24, 'dark'), (430, 20, None)], 32); K.box(g, 'accent', (398, 0, 63), (9, 70, 3.4)); K.box(g, 'accent', (398, 0, -63), (9, 70, 3.4))
    # the town: bridge high over the cargo so that it can see past it
    hull(K, g, A8, [(-236, [70, 64] * 4), (-248, [84, 77] * 4), (-372, [84, 77] * 4), (-392, [74, 68] * 4)], size=(17, 40), t=1.7, gap=1.1, alt=('armor2', .3), skip=.05)
    K.box(g, 'armor2', (-276, 0, 104), (46, 54, 50)); shell(K, g, [(-244, ob(34, 10, .7, 136)), (-254, ob(46, 17, .7, 138)), (-300, ob(46, 17, .7, 138)), (-312, ob(34, 11, .7, 136))], size=(9, 20), t=1.1, alt=('accent', .05)); K.box(g, 'glass', (-247.4, 0, 141), (3, 70, 7), Matrix.Rotation(-.4, 3, 'Y')); sensors(K, g, 90, 155, -290, 34)
    for s in (1, -1):
        a = 0 if s > 0 else 180; lamps(K, g, -256, -300, 46.4 * s, 140, 6); K.box(g, 'armor2', (-278, 58 * s, 138), (18, 30, 7)); ports(K, g, a, 86, -360, -250, (-30, -20, 20, 30), 7, .7)
        nozzle(K, g, -394, 36 * s, 24, 31, 52); nozzle(K, g, -394, 36 * s, -34, 22, 40); radiator(K, g, a, 84, 176, -392, -290, sweep=16, n=7, taper=.85); rcs(K, g, a, 66, 396, 3.4); rcs(K, g, a, 88, -262, 3.4)
        for u in (1, -1): tank(K, g, -366, -262, 74 * s, 74 * u, 25, 'white' if u > 0 else 'armor2')
    for u in (1, -1): rcs(K, g, 90 * u, 66, 382, 3.4); rcs(K, g, 90 * u, 86, -350, 3.4)


#         name             build      cell  grid          bevel ao detail
FLEET4 = [('Greyhound', greyhound, 7., (48, 28, 14), .08, 8, 3.2), ('Wolfhound', wolfhound, 13., (50, 14, 16), .2, 20, 7.), ('Hermit', hermit, 12., (46, 20, 22), .18, 18, 6.), ('Mammoth', mammoth, 18., (52, 22, 24), .3, 30, 9.)]
