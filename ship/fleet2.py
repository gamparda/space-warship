"""Four more ships, and the first of the frontier yard: that one cuts other people's ships apart and welds the halves together, so left and right never match.
MAGPIE    130 m smuggler (frontier)       half a patrol boat, a hold somebody else lost, drives behind baffles
BADGER    200 m gunboat (Titan)           a slab of a bow and four turrets behind it
BOAR      170 m ram (frontier)            a wedge of stacked plate on a bare spine, pushed by four drives of three makes
PORCUPINE 260 m missile ship (Titan)      a box of launch tubes with a bridge on it"""
import math
from mathutils import Matrix, Vector as V
from cruiser import face, fbox, frot, nozzle, radiator, rcs, ports, hull, block, circ, truss, tank, vls, sensors
from escorts import shell, turned, A8


def ob(w, h, c=.55, z=0., y=0.): return [(y + a, b) for a, b in [(w, z - h * c), (w, z + h * c), (w * c, z + h), (-w * c, z + h), (-w, z + h * c), (-w, z - h * c), (-w * c, z - h), (w * c, z - h)]]
def lamps(K, g, x0, x1, y, z, step=2.6):
    for i in range(int(abs(x1 - x0) / step)):
        if K.rng.random() < .7: K.box(g, 'lamp', (x0 - i * step, y, z), (1., .3, .45))
def patch(K, g, a, d, x, w, h, m='accent'):                                      # a plate from another ship, welded on crooked
    K.box(g, m, face(a, d, x), (w, h, .7), frot(a) @ Matrix.Rotation(K.rng.uniform(-.14, .14), 3, 'Z'))
    for u in (-1, 1): K.box(g, 'steel', face(a, d + .3, x + u * w * .44), (.5, h * .9, .5), frot(a))


def magpie(K, coll, root):
    g = 'S'
    # the ship that was: a flat dark wedge, faceted so that echoes go elsewhere
    st = [(64, 1.6, .8), (48, 6.4, 2.6), (22, 11.5, 4.4), (-10, 13.5, 5.6), (-38, 12, 5.6), (-46, 10, 4.6)]
    shell(K, g, [(x, ob(w, h, .3)) for x, w, h in st], mat='armor2', size=(3.4, 10), t=.3, alt=('dark', .3), skip=.03)
    for s in (1, -1): K.loft(g, 'dark', [[(40, 7.4 * s, -.5), (40, 8.4 * s, 0), (40, 7.4 * s, .5)], [(-30, 12.4 * s, -.9), (-30, 19 * s, 0), (-30, 12.4 * s, .9)], [(-42, 10.6 * s, -.7), (-42, 18 * s, 0), (-42, 10.6 * s, .7)]])
    # cockpit off to the right: the middle was already taken
    shell(K, g, [(20, ob(2.2, 1., .5, 5.2, -4.4)), (13, ob(3.6, 2.4, .5, 6.2, -4.4)), (0, ob(3.8, 2.6, .5, 6.8, -4.4)), (-10, ob(2.6, 1.2, .5, 6., -4.4))], size=(2, 5), t=.22)
    K.box(g, 'glass', (15.6, -4.4, 8.), (4.2, 4.6, .8), Matrix.Rotation(.44, 3, 'Y')); lamps(K, g, 10, -8, -8.3, 7)
    # the hold from some freighter, slung under the left side in a cradle of its own
    for x in (24, 8, -8, -24): K.tube(g, 'hazard' if x in (24, -24) else 'dark', (x - .8, 17, -8), (x + .8, 17, -8), 10.6, 9., 8, phase=math.pi / 8); K.cyl(g, 'steel', (x, 8, -2), (x, 13, -5), 1.3, 1., 10)
    turned(K, g, (0, 17, -8), [(31, 3, 'dark'), (29, 7, 'accent'), (25, 9.2, 'white'), (9, 9.2, 'armor'), (-8, 9.2, 'white'), (-25, 9.2, 'accent'), (-29, 7, 'dark'), (-31, 3, None)], 24)
    for a in range(0, 360, 45): K.box(g, 'dark', V(face(a, 9.4, 2)) + V((0, 17, -8)), (50, 1.1, .5), frot(a))
    # one big drive on the right, two small ones on the left, all behind baffles that let the exhaust cool
    turned(K, g, (0, -17, -1), [(-6, 2, 'copper'), (-10, 6, 'armor'), (-20, 7.6, 'hazard'), (-23, 7.6, 'armor2'), (-44, 8.2, 'armor'), (-50, 7, 'dark'), (-52, 5, None)], 28); nozzle(K, g, -51, -17, -1, 6.6, 9)
    K.tube(g, 'dark', (-46, -17, -1), (-65, -17, -1), 10.2, 9., 12); [K.box(g, 'armor2', V(face(a, 9.6, -56)) + V((0, -17, -1)), (17, 3.4, 1.6), frot(a)) for a in range(0, 360, 60)]
    K.cyl(g, 'armor2', (-22, -9, 0), (-24, -13, -1), 4, 3.4, 12); K.cyl(g, 'armor2', (-40, -9, 0), (-40, -13, -1), 3, 2.6, 12)
    for z in (3.6, -4.2): nozzle(K, g, -46, 5, z, 3.2, 8); K.tube(g, 'dark', (-46, 5, z), (-58, 5, z), 4.8, 4.1, 10)
    K.box(g, 'armor2', (-40, 5, 0), (12, 9, 14)); patch(K, g, 90, 5.4, -22, 13, 11); patch(K, g, 90, 5.6, -2, 9, 8, 'hazard'); patch(K, g, 270, 5.6, 6, 15, 10, 'armor'); patch(K, g, 90, 3.8, 36, 8, 6, 'white')
    radiator(K, g, 62, 9, 32, -44, -18, sweep=12, n=4, taper=.55); radiator(K, g, 118, 9, 24, -42, -22, sweep=6, n=3, taper=.7)      # one fin came from something bigger
    K.cyl(g, 'dark', (-14, 1, 5), (-16, 1, 17), .4, .16, 8); K.box(g, 'copper', (-15, 1, 13), (.4, 6, .4)); K.cyl(g, 'steel', (-14, -1, 5), (-14, -1, 9.4), 1.4, 1.1, 14); K.box(g, 'white', (-14, -1, 10.4), (3.4, 3.4, 2.), Matrix.Rotation(.3, 3, 'Z'))
    fbox(K, g, 'armor2', 270, 5.6, 28, 0, .3, (13, 11, 1.4))
    for s in (1, -1): rcs(K, g, 0 if s > 0 else 180, 7., 47, .45); rcs(K, g, 0 if s > 0 else 180, 22.8 if s > 0 else 25.4, -8 if s > 0 else -30, .5)
    for u in (1, -1): rcs(K, g, 90 * u, 3., 46, .45); rcs(K, g, 90 * u, 5.8, -36, .5)


def badger(K, coll, root):
    g = 'S'
    # the bow: three slabs, each standing off from the one behind it
    for x, w, h, m in ((94, 15, 11, 'armor'), (86, 20, 15.5, 'armor2'), (78, 24, 19, 'armor')):
        q = ob(w, h, .62); q0 = ob(w - 5, h - 4, .62); K.loft(g, 'hull', [[(x - 5, *p) for p in q], [(x + 1, *p) for p in q], [(x + 5, *p) for p in q0]])
        for j in range(8):
            k = (j + 1) % 8; a, b, c, d = (V((x + 5.2, *q0[j])), V((x + 1.2, *q[j])), V((x + 1.2, *q[k])), V((x + 5.2, *q0[k]))); K.plates(g, (a, b, c, d), V((x - 40, 0, 0)), m, .8, .35, (5, 9), bolts=0, extras=0, cut=.2, alt=('armor2', .2))
    K.box(g, 'armor', (99.4, 0, 0), (1.6, 17, 11)); [K.box(g, 'accent', (100.4, s * 6.4, 0), (.6, 2.2, 12)) for s in (1, -1)]
    for a in A8: K.cyl(g, 'dark', face(a + 22.5, 13, 80), face(a + 22.5, 13, 64), 1.4, None, 10)
    # the hull, a box with everything hanging outside
    hull(K, g, A8, [(74, [19, 17] * 4), (66, [23, 20] * 4), (-46, [23, 20] * 4), (-54, [20, 18] * 4)], size=(6, 14), t=.7, gap=.45, alt=('armor2', .3), skip=.06)
    for s in (1, -1):
        a = 0 if s > 0 else 180
        for t, m, r in ((-7, 'copper', 1.), (-4.4, 'rubber', .8), (6.6, 'white', 1.3)): K.pipe(g, m, [face(a, 24.6, 60, t), face(a, 24.6, 6, t), face(a, 26, 0, t), face(a, 26, -30, t), face(a, 24.6, -44, t)], r, 10, 2)
        for x in (52, 34, 12, -14, -36): K.box(g, 'dark', face(a, 24.4, x), (1.4, 18, 2.4), frot(a))
        fbox(K, g, 'hazard', a, 23.4, 24, 0, .6, (12, 14, 2)); K.box(g, 'dark', face(a, 25.6, 24), (9, 11, .6), frot(a))
        tank(K, g, -52, -20, 27 * s, -13, 6, 'white'); tank(K, g, -52, -20, 27 * s, 13, 6, 'armor2')
        radiator(K, g, a, 25, 47, -86, -56, sweep=4, n=4, taper=.95); rcs(K, g, a, 23.6, 62, .9); rcs(K, g, a, 21, -76, .9)
    # the rings of the four guns, stepped so that they see over one another
    for u in (1, -1):
        for x, h in ((46, 1.6), (2, 7.)):
            K.box(g, 'armor2', (x - 2, 0, u * (20 + h / 2)), (26, 24, h)); K.cyl(g, 'dark', (x, 0, u * (20 + h)), (x, 0, u * (21.2 + h)), 9.4, 9., 32)
        rcs(K, g, 90 * u, 20.4, 66, .9); rcs(K, g, 90 * u, 19, -78, .9)
    shell(K, g, [(-16, ob(7, 3.4, .7, 25)), (-20, ob(9, 5.4, .7, 26)), (-38, ob(9.4, 5.8, .7, 26)), (-44, ob(7, 3.6, .7, 24.6))], size=(3, 7), t=.35, alt=('hazard', .06)); K.box(g, 'glass', (-17.6, 0, 28), (1.4, 13, 2.4), Matrix.Rotation(-.4, 3, 'Y'))
    for s in (1, -1): lamps(K, g, -21, -38, 9.4 * s, 27)
    K.cyl(g, 'dark', (-36, 4, 31), (-37, 4, 44), .7, .3, 8); K.box(g, 'armor2', (-36.4, 4, 39), (.8, 9, .8)); K.cyl(g, 'white', (-30, -3, 31), (-30, -3, 35.4), 3, 2.6, 20)
    hull(K, g, A8, block(-86, -52, [18, 16.6] * 4, 2.5, .9), size=(4, 12), t=.5, mat='armor2', alt=('armor', .3))
    for s in (1, -1): nozzle(K, g, -86, 9.4 * s, 0, 8.4, 15); K.tube(g, 'hazard', (-80, 9.4 * s, 0), (-83, 9.4 * s, 0), 10.4, 8.8, 28)
    for u in (1, -1): nozzle(K, g, -86, 0, 11.4 * u, 4., 9)


def boar(K, coll, root):
    g = 'S'; R = K.rng
    # the prow: a wedge of plate upon plate, the edge upright, two tusks beside it
    P = [(84, .9, 15), (70, 5.4, 18.5), (52, 12.5, 21), (36, 18, 20), (30, 17, 17)]
    shell(K, g, [(x, ob(w, h, .72)) for x, w, h in P], size=(4, 11), t=1.1, gap=.4, alt=('hazard', .1), cut=.35)
    K.box(g, 'steel', (85, 0, 0), (3, 1.6, 31)); [K.box(g, 'armor2', (83.4 - i * 2.2, 0, s * (15.6 + i * .7)), (3, 1.8, 2.2)) for i in range(5) for s in (1, -1)]
    for s in (1, -1):
        for x, w, h, d in ((66, 15, 22, 7.6), (50, 15, 26, 14.4), (39, 9, 24, 18.6)):          # a second and third skin, off other wrecks
            K.box(g, R.choice(('armor2', 'accent', 'armor')), (x, d * s, 0), (w, 1.3, h), Matrix.Rotation(-.38 * s, 3, 'Z') @ Matrix.Rotation(R.uniform(-.06, .06), 3, 'Y'))
            for u in (-1, 0, 1): K.box(g, 'steel', (x, (d + .8) * s, u * h * .4), (w * .94, .7, .7), Matrix.Rotation(-.38 * s, 3, 'Z'))
        K.cyl(g, 'steel', (46, 19 * s, -11), (78, 15 * s, -13), 3.2, 1.2, 14); K.cyl(g, 'dark', (40, 19.6 * s, -10.6), (48, 18.8 * s, -11.2), 4.2, 3.8, 14)
    for z in (-12, 0, 12): K.cyl(g, 'dark', (30, 0, z * .8), (14, 0, z * .3), 2.6, 3.4, 12)        # the dampers the prow rests on
    for y in (-12, 12): K.cyl(g, 'copper', (31, y, 0), (14, y * .5, 0), 2.2, 2.8, 12)
    # a bare spine, and a cabin well behind the plate
    truss(K, g, -36, 24, 6.4, 7, 1.1); K.tube(g, 'armor2', (18, 0, 0), (12, 0, 0), 12, 5, 8, phase=math.pi / 8)
    shell(K, g, [(8, ob(5, 3., .6, 10)), (3, ob(7, 4.6, .6, 11)), (-14, ob(7.4, 5., .6, 11)), (-20, ob(5.4, 3., .6, 10))], size=(2.8, 7), t=.35, alt=('accent', .1)); K.box(g, 'glass', (5.8, 0, 13.4), (1.2, 10, 2.), Matrix.Rotation(-.5, 3, 'Y')); lamps(K, g, 1, -14, 7.4, 12); lamps(K, g, 1, -14, -7.4, 12)
    turned(K, g, (0, 0, -10), [(6, 2, 'dark'), (3, 6, 'white'), (-20, 6, 'hazard'), (-22, 6, 'white'), (-26, 3, None)], 24)
    for y, z, r, m in ((11, -2, 4.6, 'white'), (-10, 3, 4., 'armor2'), (-10, -6, 3.6, 'accent')): tank(K, g, -30, 2, y, z, r, m)
    # four drives of three makes round an old engine room
    hull(K, g, A8, block(-60, -34, [14, 12.6] * 4, 2.4, .9), size=(4, 10), t=.5, mat='armor2', alt=('hazard', .08), skip=.1)
    for y, z, r, m, L in ((18, 9, 8., 'armor', 18), (-19, 8, 9.4, 'accent', 22), (17, -11, 7.2, 'white', 15), (-17, -12, 8., 'armor2', 17)):
        K.cyl(g, 'armor2', (-44, y * .5, z * .5), (-46, y * .8, z * .8), 3.4, 3., 12)
        turned(K, g, (0, y, z), [(-30, r * .3, 'dark'), (-34, r * .8, m), (-40, r, m), (-44, r, 'hazard' if m == 'accent' else 'dark'), (-46, r, m), (-60, r * 1.04, 'armor2'), (-65, r * .86, 'dark'), (-67, r * .6, None)], 26); nozzle(K, g, -66, y, z, r * .9, L)
    radiator(K, g, 90, 12, 40, -60, -32, sweep=10, n=4, taper=.7); radiator(K, g, 270, 12, 30, -58, -36, sweep=0, n=3, taper=.9)
    for a, d, d1 in ((0, 18.4, 27), (180, 18.4, 29.4), (90, 21, 13), (270, 21, 13)): rcs(K, g, a, d, 40, .8); rcs(K, g, a, d1, -50, .8)
    patch(K, g, 90, 13, -48, 14, 9, 'white'); patch(K, g, 225, 13, -47, 15, 9, 'accent'); K.box(g, 'armor2', (-8, 0, -17.4), (13, 11, 2)); K.cyl(g, 'dark', (-16, 3, 16), (-18, 3, 27), .5, .2, 8)


def porcupine(K, coll, root):
    g = 'S'
    # the box: launch tubes in the back, in the belly and along both sides
    hull(K, g, A8, [(112, [15, 14] * 4), (104, [22, 20] * 4), (90, [26, 23] * 4), (-76, [26, 23] * 4), (-86, [23, 21] * 4)], size=(7, 16), t=.6, gap=.4, alt=('armor2', .26), skip=.04)
    turned(K, g, (0, 0, 0), [(121, .1, 'dark'), (119, 7, 'white'), (115, 11, 'accent'), (111, 12, 'dark'), (108, 9, None)], 32)
    for x in (68, 34, 0, -34):
        for a in (90, 270): K.box(g, 'armor2', face(a, 27, x), (28, 27, 6), frot(a)); vls(K, g, a, 30.2, x, 6, 5, 4.); [K.box(g, 'hazard', face(a, 30.4, x + e), (1.2, 27, .8), frot(a)) for e in (-13.4, 13.4)]
        for a in (0, 180): K.box(g, 'armor2', face(a, 29, x), (28, 18, 5), frot(a)); vls(K, g, a, 31.7, x, 6, 3, 4.); K.box(g, 'dark', face(a, 31.6, x - 13.6), (.9, 18, .8), frot(a))
        K.tube(g, 'dark', (x + 16.4, 0, 0), (x + 17.8, 0, 0), 28.6, 25, 8, phase=math.pi / 8)
    for a in (45, 135, 225, 315):                                                # feed lines along the edges
        K.pipe(g, 'copper', [face(a, 27, 88), face(a, 27, -74)], 1.1, 8, 1); K.pipe(g, 'rubber', [face(a, 26.6, 88, 3), face(a, 26.6, -74, 3)], .8, 8, 1)
    # bridge right aft, high over its own smoke
    K.box(g, 'armor2', (-62, 0, 31), (18, 14, 18)); shell(K, g, [(-46, ob(9, 3.6, .7, 43)), (-51, ob(12, 5.4, .7, 43.6)), (-68, ob(12, 5.4, .7, 43.6)), (-74, ob(9, 3.8, .7, 43))], size=(3, 7), t=.35, alt=('accent', .06)); K.box(g, 'glass', (-47.4, 0, 45), (1.6, 17, 2.6), Matrix.Rotation(-.4, 3, 'Y'))
    for s in (1, -1): lamps(K, g, -52, -68, 12.1 * s, 44); K.box(g, 'accent', (-62, 7.6 * s, 31), (12, .8, 12))
    sensors(K, g, 90, 49, -64, 12)
    hull(K, g, A8, block(-118, -84, [24, 22] * 4, 3, .9), size=(5, 14), t=.6, mat='armor2', alt=('armor', .3), skip=.08)
    for s in (1, -1):
        a = 0 if s > 0 else 180; nozzle(K, g, -118, 12.4 * s, 0, 11, 20); radiator(K, g, a, 25, 58, -118, -84, sweep=6, n=5, taper=.85); rcs(K, g, a, 25, 96, 1.1); rcs(K, g, a, 24, -92, 1.1)
        tank(K, g, -108, -80, 20 * s, -22, 7, 'white'); fbox(K, g, 'armor2', a, 26, 86, 0, .5, (10, 12, 1.6))
    for u in (1, -1): nozzle(K, g, -118, 0, 15 * u, 4.6, 10); rcs(K, g, 90 * u, 23, 98, 1.1); rcs(K, g, 90 * u, 23, -96, 1.1); fbox(K, g, 'armor2', 90 * u, 23, 90, 0, .6, (12, 14, 2.6))


#         name       build    cell  grid          bevel ao detail
FLEET2 = [('Magpie', magpie, 3., (46, 24, 26), .05, 5, 2.), ('Badger', badger, 5., (44, 24, 22), .08, 7, 3.), ('Boar', boar, 4., (46, 20, 26), .07, 6, 2.6), ('Porcupine', porcupine, 6., (46, 24, 22), .1, 9, 3.6)]
