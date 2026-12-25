"""Ships for people who have made it.
CRANE     700 m pilgrim ship (Centauri)     a parasol, a string of cabins behind it, and wings to be rid of the heat
TORTOISE  1,100 m siege ship (Titan)        a mortar a small ship could fly into, with a shell round it and legs to take the recoil
MASTIFF   1,680 m battleship (Earth yard)   three guns in the bow, turrets on every deck, and a tower to lead others from
HYENA     1,500 m patchwork battleship      half of one ship, a third of another and whatever joined them (frontier)"""
import math
from mathutils import Matrix, Vector as V
from cruiser import face, fbox, frot, nozzle, radiator, rcs, hull, block, truss, tank, ports
from escorts import shell, turned, A8
from fleet2 import ob, lamps, patch

circ = lambda x, r, n=64, y=0, z=0: [V((x, y + r * math.cos(i * 2 * math.pi / n), z + r * math.sin(i * 2 * math.pi / n))) for i in range(n)]


def crane(K, coll, root):
    g = 'S'
    # the parasol: a shallow bowl, white in front, gold behind, held by eight stays
    prof = [(0, 322), (.12, 321), (.3, 317), (.5, 309), (.7, 298), (.86, 287), (1, 275)]; R = 126
    B = [circ(x, R * f) for f, x in prof[1:]]; K.shell(g, 'white', B[:-1], .6); K.shell(g, 'accent', B[-2:], .6); K.shell(g, 'copper', [[p - V((.8, 0, 0)) for p in r] for r in B], 4.2)
    K.cyl(g, 'armor2', (300, 0, 0), (322.5, 0, 0), 20, 15, 48); K.cyl(g, 'accent', (322, 0, 0), (327, 0, 0), 9, 7, 40); K.tube(g, 'steel', (268, 0, 0), (276, 0, 0), R + 2.4, R - 3, 64)
    for a in range(0, 360, 15):
        for (f0, x0), (f1, x1) in zip(prof[2:], prof[3:]): K.cyl(g, 'armor2', face(a, R * f0, x0 - 7.5), face(a, R * f1, x1 - 7.5), 1.3, 1.3, 8)
    for a in range(22, 382, 45): K.cyl(g, 'dark', face(a, 116, 273), face(a, 12, 196), 1.9, 1.9, 10); K.box(g, 'lamp', face(a, 121, 268), (2, 6, 3), frot(a))
    # the string: a tube with cabins on it, two of them turning
    K.cyl(g, 'hull', (304, 0, 0), (-210, 0, 0), 9.5, None, 32)
    for i in range(12): K.tube(g, 'armor2', (190 - i * 34, 0, 0), (194 - i * 34, 0, 0), 11.4, 9, 24)
    for x, r, L, m in ((160, 27, 54, 'white'), (-28, 30, 62, 'white'), (-100, 25, 46, 'armor')):
        turned(K, g, (0, 0, 0), [(x + L / 2 + 6, 9, 'dark'), (x + L / 2, r * .72, 'armor2'), (x + L / 2 - 8, r, m), (x + 5, r, 'accent'), (x + 1, r, m), (x - L / 2 + 8, r, m), (x - L / 2, r * .72, 'dark'), (x - L / 2 - 6, 9, None)], 40)
        for k in (-.3, -.14, .16, .3):
            for a in range(0, 360, 10):
                if K.rng.random() < .55: K.box(g, 'lamp', face(a, r + .2, x + L * k), (2.6, 2., .7), frot(a))
    # the great wheel: cabins with a view, eight spokes
    x = 66; K.tube(g, 'white', (x - 11, 0, 0), (x + 11, 0, 0), 92, 74, 64); K.tube(g, 'accent', (x - 3, 0, 0), (x + 3, 0, 0), 93.6, 90, 64); K.tube(g, 'armor2', (x - 13.5, 0, 0), (x - 11, 0, 0), 90, 76, 64); K.tube(g, 'armor2', (x + 11, 0, 0), (x + 13.5, 0, 0), 90, 76, 64)
    for a in range(0, 360, 45): K.cyl(g, 'white', face(a, 8, x), face(a, 77, x), 4.4, 3.4, 20); K.box(g, 'armor2', face(a, 71, x), (15, 13, 7), frot(a))
    for a in range(0, 360, 6):
        for u in (-7, 7):
            if K.rng.random() < .7: K.box(g, 'glass' if a % 30 else 'lamp', face(a, 92.4, x + u), (4, 6.4, 1.2), frot(a))
    turned(K, g, (0, 0, 0), [(x + 18, 9, 'dark'), (x + 14, 19, 'armor2'), (x - 14, 19, 'armor2'), (x - 18, 9, None)], 40)
    # a chapel, if that is what it is: glass, looking to where the ship has been
    K.box(g, 'armor2', (-28, 0, 32), (30, 16, 9)); shell(K, g, [(-14, ob(9, 4, .6, 40)), (-20, ob(12, 7, .6, 42)), (-38, ob(12, 7, .6, 42)), (-46, ob(8, 4, .6, 40))], size=(4, 9), t=.5, alt=('accent', .08)); K.box(g, 'glass', (-15.4, 0, 43.4), (2, 17, 4.6), Matrix.Rotation(-.4, 3, 'Y'))
    # wings
    for s in (1, -1):
        a = 0 if s > 0 else 180; radiator(K, g, a, 28, 136, -262, -150, sweep=54, n=11, taper=.45); radiator(K, g, a + 34 * s, 28, 104, -270, -190, sweep=30, n=7, taper=.5); radiator(K, g, a - 34 * s, 28, 104, -270, -190, sweep=30, n=7, taper=.5)
        K.cyl(g, 'armor2', (-150, 24 * s, 0), (-206, 134 * s, 0), 3.4, 1.4, 14); tank(K, g, -206, -134, 27 * s, 0, 13, 'white'); rcs(K, g, a, 31, -28, 1.6); rcs(K, g, a, 30, -276, 1.6); rcs(K, g, a, 28, 160, 1.6)
    for u in (1, -1): tank(K, g, -206, -134, 0, 27 * u, 13, 'armor2'); rcs(K, g, 90 * u, 28, 160, 1.6); rcs(K, g, 90 * u, 30, -276, 1.6)
    hull(K, g, A8, block(-296, -206, [31, 28] * 4, 5, .85), size=(8, 18), t=.8, mat='armor', alt=('armor2', .3)); nozzle(K, g, -294, 0, 0, 20, 36)
    for a in (45, 135, 225, 315): p = face(a, 25, 0); nozzle(K, g, -294, p.y, p.z, 8, 20)
    for u in (1, -1): K.cyl(g, 'dark', (-122, 0, 23 * u), (-122, 0, 27 * u), 8.6, 8, 28)


def tortoise(K, coll, root):
    g = 'S'
    # the mortar
    K.tube(g, 'armor2', (150, 0, 0), (470, 0, 0), 62, 44, 64); K.tube(g, 'dark', (120, 0, 0), (474, 0, 0), 45, 36, 64); K.tube(g, 'steel', (470, 0, 0), (486, 0, 0), 68, 38, 64); K.cyl(g, 'dark', (118, 0, 0), (124, 0, 0), 44, None, 64); K.cyl(g, 'red', (124, 0, 0), (126, 0, 0), 26, 26, 40)
    for i in range(7): x = 214 + i * 38; K.tube(g, 'hazard' if i in (0, 6) else 'copper' if i % 2 else 'armor', (x, 0, 0), (x + 13, 0, 0), 70 - i * .8, 60, 48)
    for a in range(0, 360, 45): K.box(g, 'armor2', face(a, 67, 330), (250, 9, 11), frot(a))
    for a in (30, 150, 270, 90, 210, 330):                                       # what takes the recoil
        K.cyl(g, 'steel', face(a, 86, 372), face(a, 86, 190), 6.6, None, 24); K.cyl(g, 'armor2', face(a, 86, 262), face(a, 86, 120), 11, None, 28); K.cyl(g, 'hazard', face(a, 86, 258), face(a, 86, 264), 11.8, None, 28); K.box(g, 'armor2', face(a, 77, 372), (22, 20, 28), frot(a))
    # the shell: plates over plates
    S = [(236, 92, 78), (206, 128, 104), (120, 158, 126), (-60, 172, 134), (-220, 164, 128), (-300, 132, 104)]
    shell(K, g, [(x, ob(w, h, .5)) for x, w, h in S], size=(30, 62), t=3.4, gap=1.8, alt=('armor2', .26), skip=.02, off=(0, 0))
    for i, (x, w, h) in enumerate(((170, 146, 118), (70, 168, 134), (-40, 178, 141), (-150, 174, 138))):
        for a, d, n in ((90, h, 3), (270, h, 3)):
            for t in range(-n // 2 + 1, n // 2 + 1): fbox(K, g, 'armor' if (i + t) % 3 else 'hazard' if i == 0 else 'armor2', a, d, x, t * 54, 7, (92, 50, 9))
        for s in (1, -1): fbox(K, g, 'armor' if i % 2 else 'armor2', 0 if s > 0 else 180, w, x, 0, 7, (92, 96, 9))
    # bridge: a slot in the plate
    K.box(g, 'armor2', (112, 0, 142), (92, 84, 26)); shell(K, g, [(150, ob(26, 8, .6, 157)), (134, ob(38, 15, .6, 160)), (70, ob(38, 15, .6, 160)), (56, ob(26, 8, .6, 157))], size=(12, 26), t=1.8, alt=('accent', .06)); K.box(g, 'glass', (145, 0, 164), (3, 52, 5), Matrix.Rotation(-.5, 3, 'Y')); K.cyl(g, 'dark', (76, 14, 174), (72, 14, 204), 1.6, .8, 10); K.box(g, 'copper', (73, 14, 196), (2, 22, 2))
    for s in (1, -1): lamps(K, g, 130, 74, 38.4 * s, 162, 6)
    # shells for the mortar, along the belly, and the lift
    for i in range(6):
        for s in (1, -1): x = 60 - i * 46; turned(K, g, (0, 34 * s, -150), [(x + 20, 2, 'red'), (x + 12, 11, 'steel'), (x + 4, 14, 'hazard'), (x, 14, 'armor2'), (x - 18, 14, 'dark'), (x - 21, 9, None)], 28)
    K.box(g, 'armor2', (-55, 0, -141), (300, 98, 9)); K.box(g, 'dark', (-55, 0, -154), (296, 10, 22))
    # machinery and drives
    hull(K, g, A8, block(-430, -292, [118, 106] * 4, 12, .88), size=(26, 58), t=2.6, gap=1.6, mat='armor2', alt=('armor', .3), skip=.05)
    for s in (1, -1):
        a = 0 if s > 0 else 180
        nozzle(K, g, -430, 56 * s, 40, 40, 70); nozzle(K, g, -430, 56 * s, -40, 40, 70); radiator(K, g, a, 122, 214, -428, -300, sweep=10, n=6, taper=.92); tank(K, g, -404, -312, 88 * s, 74, 26, 'white'); tank(K, g, -404, -312, 88 * s, -74, 26, 'armor2')
        rcs(K, g, a, 186, -40, 4.6); rcs(K, g, a, 122, -286, 4.6); ports(K, g, a, 171, -120, 40, (-40, -28, 28, 40), 9, .6)
        for x in (150, -190): K.box(g, 'armor2', (x, 150 * s, 74), (54, 44, 12)); K.cyl(g, 'dark', (x, 150 * s, 80), (x, 150 * s, 87), 20, 19, 36); K.box(g, 'armor2', (x, 128 * s, 60), (54, 40, 26))
    nozzle(K, g, -430, 0, 0, 22, 44)
    for u in (1, -1): rcs(K, g, 90 * u, 148 if u > 0 else 158, -110, 4.6); rcs(K, g, 90 * u, 112, -360, 4.6)


def mastiff(K, coll, root):
    g = 'S'
    # hull: a long plated wedge, wide where the turrets stand
    S = [(690, 74, 60), (600, 104, 82), (330, 136, 100), (-120, 150, 108), (-470, 146, 104), (-600, 122, 90)]
    shell(K, g, [(x, ob(w, h, .5)) for x, w, h in S], size=(30, 76), t=3.2, gap=1.8, alt=('armor2', .2), skip=.02)
    # the bow: three guns behind one plate
    for y, z in ((0, 24), (30, -20), (-30, -20)):
        K.cyl(g, 'dark', (680, y, z), (828, y, z), 15, 12, 32); K.tube(g, 'steel', (812, y, z), (840, y, z), 17.4, 10, 32)
        for i in range(5): K.tube(g, 'copper' if i % 2 else 'armor2', (706 + i * 22, y, z), (717 + i * 22, y, z), 22 - i, 13, 28)
    for s in (1, -1):
        shell(K, g, [(800, [(50 * s, -20), (62 * s, -14), (62 * s, 16), (50 * s, 22)]), (686, [(50 * s, -40), (92 * s, -24), (92 * s, 26), (50 * s, 42)])], size=(20, 46), t=3, gap=1.6, alt=('accent', .08))
    for u in (1, -1): shell(K, g, [(784, [(-40, 48 * u), (40, 48 * u), (30, 56 * u), (-30, 56 * u)]), (686, [(-64, 48 * u), (64, 48 * u), (50, 74 * u), (-50, 74 * u)])], size=(20, 46), t=3, gap=1.6, alt=('armor2', .2))
    # belts of plate
    for s in (1, -1):
        a = 0 if s > 0 else 180
        for i in range(12): x = 470 - i * 84; w = 150 - max(0, x - 0) * .055; fbox(K, g, 'armor', a, w, x, 0, 9, (78, 82, 11)); fbox(K, g, 'accent' if i in (2, 3) else 'armor2', a, w + 9, x, 0, 3, (62, 18, 4))
        # hangar for a boat, open and lit
        fbox(K, g, 'dark', a, 150, -520, 0, 3, (72, 60, 6)); fbox(K, g, 'lamp', a, 153, -520, 0, 1, (60, 5, 2)); ports(K, g, a, 140, -420, 420, (-62, -52, 52, 62), 11, .55)
        # drives in their own hulls
        turned(K, g, (0, 150 * s, 0), [(-420, 12, 'dark'), (-452, 46, 'armor'), (-520, 58, 'armor2'), (-530, 58, 'armor'), (-742, 60, 'dark'), (-764, 52, 'dark'), (-772, 40, None)], 48); nozzle(K, g, -768, 150 * s, 0, 52, 78)
        for x in (-500, -600, -700): K.box(g, 'armor2', (x, 112 * s, 0), (52, 60, 46))
        for u in (1, -1): nozzle(K, g, -752, 46 * s, 44 * u, 34, 56); radiator(K, g, (40 if s > 0 else 140) * u, 118, 252, -740, -500, sweep=60, n=9, taper=.7)
        rcs(K, g, a, 122, 560, 6); rcs(K, g, a, 212, -640, 6)
    hull(K, g, A8, block(-752, -590, [104, 92] * 4, 14, .9), size=(26, 60), t=2.8, gap=1.6, mat='armor2', alt=('armor', .3))
    # turret decks: steps, so that every turret sees over the one before it
    for u in (1, -1):
        for x, z, L in ((430, 104, 150), (270, 116, 150), (-250, 116, 150), (-410, 104, 150)): K.box(g, 'armor2', (x, 0, (z - 8) * u), (L, 128, 26)); K.cyl(g, 'dark', (x, 0, (z + 5) * u), (x, 0, (z + 12) * u), 44, 43, 48); K.box(g, 'accent', (x + 58, 0, (z + 5.4) * u), (10, 96, 2))
        rcs(K, g, 90 * u, 84, 590, 6); rcs(K, g, 90 * u, 98, -650, 6)
    # the tower
    K.box(g, 'armor2', (0, 0, 126), (250, 116, 44)); K.box(g, 'armor2', (0, 0, 162), (200, 88, 36)); K.box(g, 'armor2', (-20, 0, -122), (210, 100, 36))
    shell(K, g, [(96, ob(30, 14, .6, 196)), (74, ob(48, 26, .6, 200)), (-70, ob(48, 26, .6, 200)), (-96, ob(34, 16, .6, 196))], size=(14, 34), t=2, alt=('accent', .05)); K.box(g, 'glass', (88, 0, 206), (4, 66, 9), Matrix.Rotation(-.55, 3, 'Y'))
    shell(K, g, [(44, ob(20, 9, .6, 238)), (32, ob(30, 14, .6, 240)), (-36, ob(30, 14, .6, 240)), (-50, ob(20, 9, .6, 238))], size=(12, 26), t=1.6, alt=('accent', .08)); K.box(g, 'glass', (40, 0, 244), (3, 42, 6), Matrix.Rotation(-.55, 3, 'Y'))
    for s in (1, -1): lamps(K, g, 70, -66, 48.6 * s, 206, 8); lamps(K, g, 70, -66, 48.6 * s, 192, 8); lamps(K, g, 28, -34, 30.6 * s, 242, 7); K.box(g, 'armor2', (-40, 66 * s, 178), (60, 44, 10)); turned(K, g, (0, 84 * s, 186), [(-16, 3, 'dark'), (-20, 15, 'white'), (-56, 15, 'armor2'), (-60, 3, None)], 28)
    for y, h in ((0, 330), (13, 300), (-13, 306)): K.cyl(g, 'dark', (-14, y, 250), (-20, y, h), 2.4, .9, 10); K.box(g, 'copper', (-18, y, h - 20), (2, 30, 3))
    K.tube(g, 'white', (-60, 0, 268), (-54, 0, 268), 24, 6, 40); K.cyl(g, 'dark', (-62, 0, 250), (-62, 0, 268), 4, 3, 14)


def hyena(K, coll, root):
    g = 'S'; R = K.rng
    # the front third of a battleship, its plate still painted
    S = [(600, 70, 58), (510, 104, 82), (250, 126, 96), (150, 128, 96)]
    shell(K, g, [(x, ob(w, h, .5)) for x, w, h in S], size=(28, 70), t=3, gap=1.8, alt=('armor2', .24), skip=.09)
    K.cyl(g, 'dark', (590, 0, 8), (736, 0, 8), 18, 14, 32); K.tube(g, 'steel', (716, 0, 8), (748, 0, 8), 21, 12, 32)
    for i in range(5): K.tube(g, 'copper' if i % 2 else 'hazard', (612 + i * 22, 0, 8), (624 + i * 22, 0, 8), 27 - i, 16, 28)
    shell(K, g, [(706, [(44, -22), (58, -14), (58, 18), (44, 26)]), (596, [(44, -44), (92, -26), (92, 28), (44, 46)])], size=(20, 46), t=3, gap=1.6, alt=('accent', .1)); K.cyl(g, 'hazard', (600, -52, -30), (690, -60, -36), 9, 5, 20); K.cyl(g, 'hazard', (600, -52, 34), (668, -58, 40), 9, 6, 20)      # one cheek is gone; two girders where it was
    for x, y, w, h, m, a in ((470, 20, 90, 60, 'hazard', 90), (380, -40, 70, 70, 'white', 90), (300, 30, 100, 54, 'accent', 90), (420, 10, 80, 90, 'armor2', 180), (310, -14, 90, 60, 'hazard', 180), (210, 20, 70, 80, 'white', 180), (330, 0, 110, 50, 'accent', 270)): patch(K, g, a, (98 if a in (90, 270) else 124) + 2, x, w, h, m)
    # where it was cut: ribs, daylight, pipes; a truss off a freighter carries the load
    for i in range(6): x = 138 - i * 34; K.tube(g, 'armor2' if i % 2 else 'hazard', (x, 0, 0), (x + 9, 0, 0), 104, 90, 8, phase=math.pi / 8)
    truss(K, g, -90, 150, 56, 5, 7)
    for a, m, r in ((20, 'copper', 6), (75, 'rubber', 8), (140, 'copper', 5), (200, 'rubber', 7), (300, 'white', 9)): K.pipe(g, m, [face(a, 74, 160), face(a + 8, 80, 60), face(a - 6, 72, -20), face(a, 78, -96)], r, 12, 3)
    K.cyl(g, 'red', (90, 0, 0), (-60, 0, 0), 26, 26, 32)                          # the reactor of somebody else, showing
    for i in range(5): K.tube(g, 'steel', (76 - i * 32, 0, 0), (84 - i * 32, 0, 0), 32, 25, 32)
    # containers down one side, a cruiser's flank down the other
    for i in range(4):
        for k in range(2): K.box(g, R.choice(('accent', 'white', 'hazard', 'armor2')), (112 - i * 62, 128, -28 + k * 56), (56, 44, 50)); [K.box(g, 'dark', (112 - i * 62 + 28.4 * e, 128, -28 + k * 56), (2, 46, 52)) for e in (1, -1)]
    shell(K, g, [(170, [(-96, -40), (-136, -26), (-140, 24), (-96, 44)]), (-70, [(-96, -46), (-146, -30), (-150, 28), (-96, 50)])], size=(26, 56), t=2.6, gap=1.6, alt=('white', .2), skip=.08)
    # the back half: a carrier's engine room, turned the wrong way up
    hull(K, g, A8, [(-86, [104, 100] * 4), (-110, [132, 118, 112, 118] * 2), (-420, [136, 120, 116, 120] * 2), (-470, [112, 104, 100, 104] * 2)], size=(28, 62), t=2.8, gap=1.7, alt=('hazard', .07), skip=.07)
    for x, t, w, h, m, a in ((-180, 20, 90, 70, 'white', 90), (-300, -30, 100, 60, 'hazard', 90), (-220, 0, 110, 70, 'accent', 0), (-350, 10, 80, 90, 'armor2', 0), (-260, -20, 90, 80, 'hazard', 180), (-160, 14, 60, 60, 'accent', 180), (-300, 10, 120, 60, 'white', 270)): patch(K, g, a, {90: 114, 270: 114, 0: 134, 180: 134}[a] + 2, x, w, h, m)
    hull(K, g, A8, block(-620, -464, [94, 84] * 4, 12, .9), size=(24, 54), t=2.4, gap=1.6, mat='armor2', alt=('hazard', .08), skip=.08)
    # drives: one great, two middling, one off a tug; none of them the same
    nozzle(K, g, -616, 24, 18, 58, 96); nozzle(K, g, -616, -56, 34, 26, 50); nozzle(K, g, -616, -52, -34, 34, 64); nozzle(K, g, -616, 30, -58, 20, 40)
    turned(K, g, (0, 150, -10), [(-350, 10, 'dark'), (-376, 42, 'hazard'), (-430, 46, 'armor2'), (-436, 46, 'accent'), (-600, 46, 'dark'), (-616, 36, None)], 40); nozzle(K, g, -612, 150, -10, 38, 64); [K.box(g, 'armor2', (x, 112, -6), (44, 60, 38)) for x in (-420, -540)]
    radiator(K, g, 60, 108, 236, -600, -440, sweep=40, n=6, taper=.7); radiator(K, g, 118, 108, 200, -590, -470, sweep=10, n=4, taper=.8); radiator(K, g, 180, 100, 226, -606, -430, sweep=30, n=6, taper=.75); radiator(K, g, 262, 104, 206, -590, -450, sweep=20, n=5, taper=.8)
    tank(K, g, -420, -300, -148, -30, 24, 'white'); tank(K, g, -400, -300, -146, 28, 19, 'hazard'); tank(K, g, -286, -190, -148, 0, 26, 'accent')
    # turret beds, and a bridge that came off a liner
    for x, z, y, u in ((440, 90, 0, 1), (280, 96, 0, 1), (-180, 118, 34, 1), (-340, 118, -30, 1), (380, 92, 0, -1), (-250, 114, 0, -1)): K.box(g, 'armor2', (x, y, (z - 2) * u), (112, 108, 22)); K.cyl(g, 'dark', (x, y, (z + 9) * u), (x, y, (z + 16) * u), 41, 40, 44)
    K.box(g, 'armor2', (110, 0, 122), (120, 84, 46)); shell(K, g, [(168, ob(30, 12, .6, 158)), (150, ob(46, 24, .6, 162)), (60, ob(46, 24, .6, 162)), (44, ob(32, 13, .6, 158))], size=(14, 30), t=1.8, mat='white', alt=('accent', .12)); K.box(g, 'glass', (162, 0, 168), (4, 62, 9), Matrix.Rotation(-.5, 3, 'Y')); K.box(g, 'hazard', (96, 20, 196), (50, 30, 20)); K.cyl(g, 'dark', (84, -16, 184), (74, -20, 254), 2.6, 1, 10); K.box(g, 'copper', (76, -19, 236), (3, 34, 3))
    for s in (1, -1): lamps(K, g, 144, 64, 46.6 * s, 166, 8)
    for a, d, x in ((0, 108, 520), (180, 108, 520), (0, 196, -500), (180, 104, -470), (90, 82, 530), (270, 82, 530), (90, 108, -440), (270, 106, -430)): rcs(K, g, a, d, x, 5.4)


#         name           build     cell  grid          bevel ao detail
FLEET5 = [('Crane', crane, 14., (50, 22, 20), .16, 18, 6.5), ('Tortoise', tortoise, 24., (46, 22, 20), .3, 32, 10.), ('Mastiff', mastiff, 34., (54, 18, 22), .5, 48, 15.), ('Hyena', hyena, 32., (50, 18, 20), .45, 44, 14.)]
