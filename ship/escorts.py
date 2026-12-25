"""Two ships with shapes of their own. +X = bow, 1 unit = 1 m.
DAGGER   180 m torpedo destroyer: a flat blade split by a groove, torpedoes along its flanks, glowing swept wings as the cross-guard, two huge drives as the hilt.
LONGBOW  700 m sniper: the whole ship is one gun. Two rails, a revolver of capacitor drums, a telescope on top, the crew in the grip below."""
import math
from mathutils import Matrix, Vector as V
import kit, cruiser
from cruiser import face, fbox, frot, nozzle, radiator, rcs, ports, hull, block, circ

A8 = [0, 45, 90, 135, 180, 225, 270, 315]


def shell(K, g, rings, mat='armor', size=(3, 9), t=.35, gap=.22, skip=0., alt=('armor2', .16), cut=.3, bare=(), off=(0, 0)):
    """rings: [(x, [(y, z)...])]: a body with plates on every side."""
    R = [[V((x, y, z)) for y, z in p] for x, p in rings]; K.loft(g, 'hull', R); n = len(R[0])
    for i in range(len(R) - 1):
        c = sum(R[i], V()) / (2 * n) + sum(R[i + 1], V()) / (2 * n)
        for j in range(n):
            if j in bare: continue
            k = (j + 1) % n; q = (R[i][j], R[i + 1][j], R[i + 1][k], R[i][k])
            if min((q[1] - q[0]).length, (q[2] - q[1]).length, (q[3] - q[0]).length) < .7: continue
            K.plates(g, q, c, mat, t, gap, size, skip=skip, bolts=0, extras=0, cut=cut, alt=alt)


def turned(K, g, at, prof, seg=32):
    """a body of revolution along X. prof: x, radius, material from there on"""
    for a, b in zip(prof, prof[1:]):
        if a[2] is None: continue
        if abs(a[0] - b[0]) < 1e-4: continue
        K.loft(g, a[2], [circ(at[0] + p[0], at[1], at[2], max(.02, p[1]), seg) for p in (a, b)])


def dagger(K, coll, root):
    g = 'S'
    # ---- the blade: two halves with the groove between them
    st = [(90, 3.0, 1.1), (76, 6.2, 2.3), (54, 10.6, 4.1), (30, 14.6, 5.9), (6, 18.0, 7.6), (-16, 19.6, 8.8), (-30, 18.0, 9.2)]
    for s in (1, -1):
        half = lambda w, h: [(1.7 * s, -h * .92), (w * .60 * s, -h), (w * s, -.55), (w * s, .55), (w * .60 * s, h), (1.7 * s, h * .92)]
        shell(K, g, [(x, half(w, h)) for x, w, h in st], size=(3.2, 11), alt=('armor2', .14), skip=.05)
        for (x0, w0, h0), (x1, w1, h1) in zip(st, st[1:]):                       # the cutting edge
            K.loft(g, 'accent' if x0 < 60 and x0 > 20 else 'steel', [[(x, (w - .5) * s, -.8), (x, (w + .9) * s, 0), (x, (w - .5) * s, .8)] for x, w in ((x0 - .3, w0), (x1 + .3, w1))])
    K.loft(g, 'hull', [[(x, -1.9, -h * .62), (x, 1.9, -h * .62), (x, 1.9, h * .62), (x, -1.9, h * .62)] for x, w, h in st])
    for u in (1, -1):                                                            # what runs in the groove
        for y, m in ((-.95, 'copper'), (0, 'dark'), (.95, 'rubber')):
            K.pipe(g, m, [(x, y, u * (h * .62 + .25)) for x, w, h in st[1:]], .26, 8, .3)
        for i in range(15):
            x = 78 - i * 6.6; h = next(h0 + (h1 - h0) * (x0 - x) / (x0 - x1) for (x0, _, h0), (x1, _, h1) in zip(st, st[1:]) if x1 <= x <= x0)
            K.box(g, 'drive' if i % 5 == 2 else 'steel', (x, 0, u * (h * .62 + .45)), (.8, 3.3, .5))
    # ---- launch shoulders with two torpedoes on each side
    for s in (1, -1):
        for u in (1, -1):
            c = (0, 22.6 * s, 4.1 * u)
            turned(K, g, c, [(27, 0.1, 'red'), (26.2, 1.2, 'accent'), (22, 2.7, 'white'), (17, 3.0, 'hazard'), (14.8, 3.0, 'white'), (-4, 3.0, 'dark'), (-5, 3.0, 'white'), (-17, 3.0, 'accent'), (-18.6, 3.0, 'dark'), (-22, 2.2, 'dark'), (-22.5, .1, None)], 28)
            for x in (12, -10): K.tube(g, 'armor2', (x - 1.1, *c[1:]), (x + 1.1, *c[1:]), 3.55, 2.8, 28)
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2; K.box(g, 'dark', (-17.5, c[1] + 3.6 * math.cos(a), c[2] + 3.6 * math.sin(a)), (5, .25, 2.2), Matrix.Rotation(a + math.pi / 2, 3, 'X'))
        for x in (12, -10):
            K.box(g, 'armor2', (x, 19.4 * s, 0), (4.6, 7.5, 3.2)); K.box(g, 'dark', (x, 22.6 * s, 0), (2.4, 2.6, 6.2))
        shell(K, g, [(-19, [(17 * s, -6.6), (25.5 * s, -8.2), (27.4 * s, 0), (25.5 * s, 8.2), (17 * s, 6.6)]), (-31, [(14 * s, -8), (24 * s, -8.6), (26.5 * s, 0), (24 * s, 8.6), (14 * s, 8)])], size=(3, 7))
    # ---- hump with the bridge, and the same below with the landing sensors
    for u in (1, -1):
        hp = lambda w, h: [(-w, 7.4 * u), (w, 7.4 * u), (w * .66, h * u), (-w * .66, h * u)]
        shell(K, g, [(-13, hp(4.2, 9.2)), (-20, hp(7.4, 12.6)), (-40, hp(8.4, 13.8)), (-49, hp(7., 11.4))], size=(2.4, 7), t=.3, alt=('armor2', .3))
        fbox(K, g, 'armor2', 90 * u, 8.2, 2, 0, .4, (15, 13.6, 1.4))                # ring of the turret
        K.box(g, 'glass', (-17.6, 0, 11.9 * u), (.9, 6.4, .9), Matrix.Rotation(-.45 * u, 3, 'Y'))
        for k in range(7): K.box(g, 'lamp', (-24 - k * 2.4, 6.2, 12.0 * u), (.9, .35, .3)); K.box(g, 'lamp', (-24 - k * 2.4, -6.2, 12.0 * u), (.9, .35, .3))
        K.cyl(g, 'dark', (-36, 0, 13.4 * u), (-37.5, 0, 20.5 * u), .42, .16, 8); K.box(g, 'armor2', (-36.6, 0, 17 * u), (.5, 4.6, .5)); K.cyl(g, 'red', (-37.5, 0, 20.5 * u), (-37.6, 0, 20.9 * u), .3, None, 8)
        K.cyl(g, 'white', (-43, 0, 12.6 * u), (-43, 0, 14.4 * u), 2.3, 1.6, 24)
    # ---- cross-guard: swept wings that are the radiators
    for s, a in ((1, 0), (-1, 180)):
        radiator(K, g, a, 27, 61, -60, -31, sweep=21, n=6, taper=.5)
        P = lambda x, y, h: (x, y * s, h)
        shell(K, g, [(-26, [(23.5 * s, -2.6), (27.5 * s, -2.2), (27.5 * s, 2.2), (23.5 * s, 2.6)]), (-32, [(23.5 * s, -3.2), (28.5 * s, -2.4), (28.5 * s, 2.4), (23.5 * s, 3.2)])], size=(2, 6))
        for i in range(5):                                                       # armoured leading edge, in five sections
            f0, f1 = i / 5 + .012, (i + 1) / 5 - .012; q = []
            for f in (f0, f1):
                y = 27 + 35.5 * f; x = -30.2 - 28.3 * f; h = 1.7 - .8 * f; q.append([P(x + 4.2 - 1.6 * f, y, 0), P(x, y, h), P(x - 1.6, y, h * .8), P(x - 1.6, y, -h * .8), P(x, y, -h)])
            K.loft(g, 'accent' if i == 3 else 'armor', q)
        K.loft(g, 'armor2', [[P(-54, 61.5, -1.6), P(-54, 64.5, -.8), P(-54, 64.5, .8), P(-54, 61.5, 1.6)], [P(-75, 61.5, -1.6), P(-75, 63.4, -.8), P(-75, 63.4, .8), P(-75, 61.5, 1.6)]])
        K.cyl(g, 'red' if s > 0 else 'lamp', P(-53.6, 63, 0), P(-52.8, 63, 0), .5, .3, 10)
        for u in (1, -1): rcs(K, g, 90 * u, 3.3, 58, .42) if s > 0 else None
        rcs(K, g, a, 9.6, 58, .42)
    # ---- hilt: reactor and drives
    ob = lambda w, h, c=.55: [(w, -h * c), (w, h * c), (w * c, h), (-w * c, h), (-w, h * c), (-w, -h * c), (-w * c, -h), (w * c, -h)]
    shell(K, g, [(-30, ob(18, 8.6)), (-38, ob(20, 9.6)), (-56, ob(20.5, 10)), (-60, ob(18.5, 9.2))], size=(3, 8), skip=.16, alt=('armor2', .3))
    shell(K, g, [(-61.5, ob(19, 9.6)), (-64, ob(22.6, 11.4)), (-69.5, ob(22.6, 11.4)), (-71, ob(20, 10))], mat='armor2', size=(2.6, 9), alt=('accent', .12), t=.45)
    for s in (1, -1):
        nozzle(K, g, -71.5, 11.6 * s, 0, 10.2, 20)
        for u in (1, -1): nozzle(K, g, -71, 0, 7.8 * u, 3.6, 10)
        for u in (1, -1): rcs(K, g, 90 * u, 10.6, -66.5, .5) if s > 0 else None
        rcs(K, g, 0 if s > 0 else 180, 23, -66.8, .5)
    for u in (1, -1):                                                            # tail fins, the smaller radiators
        radiator(K, g, 90 * u, 12.5, 27, -66, -47, sweep=9, n=3, taper=.6)
    for s in (1, -1):
        for u in (1, -1): K.cyl(g, 'armor2', (28, 7.4 * s, 5.6 * u), (28, 7.4 * s, 6.6 * u), 1.7, 1.5, 16); K.cyl(g, 'armor2', (-44, 15.5 * s, 9 * u), (-44, 15.5 * s, 10.4 * u), 1.7, 1.5, 16)


def longbow(K, coll, root):
    g = 'S'
    oc = lambda r: [r, r * 1.09] * 4
    # ---- the rails
    for u in (1, -1):
        rl = lambda w, a, b: [(-w, a * u), (w, a * u), (w * .72, b * u), (-w * .72, b * u)]
        shell(K, g, [(350, rl(4, 9, 13)), (322, rl(8, 8, 19)), (180, rl(10.5, 7.5, 23)), (20, rl(12, 7.5, 25)), (-122, rl(13, 7.5, 27))], size=(9, 34), t=.7, gap=.5, skip=.06, alt=('armor2', .15), cut=.15)
        K.box(g, 'copper', (105, 0, 7.0 * u), (440, 6.4, 1.6)); K.box(g, 'steel', (105, 0, 6.0 * u), (446, 2.6, 1.2))
        for i in range(40): K.box(g, 'dark', (322 - i * 11.2, 0, 7.5 * u), (2.2, 11, 2.4))
        for s in (1, -1):
            K.pipe(g, 'rubber' if s > 0 else 'copper', [(300, 8.6 * s, 17 * u), (150, 10.4 * s, 18 * u), (-118, 12.4 * s, 20 * u)], .9, 8, 2)
            K.pipe(g, 'dark', [(255, 9.4 * s, 13 * u), (60, 11.6 * s, 13 * u), (-118, 12.8 * s, 13 * u)], .65, 8, 2)
    # accelerator rings, closer and heavier towards the breech
    X = [318, 280, 240, 199, 157, 114, 70, 25, -20]
    for i, x in enumerate(X):
        r = 25 + i * 1.5; w = 3.6 + i * .5
        for (x0, x1, a, b, m) in ((x - w, x + w, r + 3.6, r - 1.2, 'accent' if i == 0 else 'armor'), (x - w * .45, x + w * .45, r + 5.2, r + 3, 'armor2'), (x - w - .8, x + w + .8, r - .4, r - 2.6, 'copper')):
            K.tube(g, m, (x0, 0, 0), (x1, 0, 0), a, b, 8 if m != 'copper' else 40, phase=math.pi / 8)
        for a in A8[1::2]: K.box(g, 'dark', face(a, r + 4.4, x), (w * 3.4, 7, 4.4), frot(a)); fbox(K, g, 'drive', a, r + 6.4, x, 0, .3, (w * 1.6, 1., .5))
        for s in (1, -1): K.box(g, 'armor2', (x, 14 * s, 0), (w * 1.5, r - 7, 7)); K.cyl(g, 'steel', (x, 8.5 * s, 0), (x, (r - 1) * s, 0), 1.6, None, 12)
    for (a, b) in zip(X, X[1:]):                                                 # stays between the rings
        for k in A8[1::2]: K.cyl(g, 'dark', face(k, 26, a), face(k, 27.5, b), .85, None, 8)
        for k in (0, 180): K.cyl(g, 'dark', face(k, 25, a), face(k, 27, (a + b) / 2, 7), .6, None, 8); K.cyl(g, 'dark', face(k, 27, (a + b) / 2, 7), face(k, 26, b), .6, None, 8)
    # ---- forward outriggers with the thrusters that swing the barrel
    for s in (1, -1):
        shell(K, g, [(246, [(24 * s, -3), (58 * s, -1.8), (58 * s, 1.8), (24 * s, 3)]), (228, [(24 * s, -3.6), (62 * s, -2.2), (62 * s, 2.2), (24 * s, 3.6)])], size=(5, 14), t=.5, gap=.4)
        rcs(K, g, 0 if s > 0 else 180, 60, 236, 1.5); rcs(K, g, 90 * s, 29, 236, 1.4)
        K.cyl(g, 'dark', (238, 27 * s, 0), (196, 27 * s, 0), 2, 1.2, 12)
    # ---- telescope
    turned(K, g, (0, 0, 58), [(96, 12.4, 'armor'), (88, 12.4, 'accent'), (85, 12.4, 'armor'), (62, 12.4, 'armor2'), (54, 9.2, 'armor'), (-4, 9.2, 'dark'), (-6, 9.8, 'armor2'), (-26, 9.8, 'armor'), (-34, 7, 'dark'), (-40, 5.6, 'dark'), (-41, .1, None)], 40)
    K.tube(g, 'dark', (95, 0, 58), (98, 0, 58), 12.8, 10.8, 40); K.cyl(g, 'glass', (93, 0, 58), (96.4, 0, 58), 11, 10.2, 40)
    for x in (66, 18, -18):
        K.box(g, 'armor2', (x, 0, 41), (7, 6, 26), taper=(.7, .6)); K.tube(g, 'steel', (x - 2.4, 0, 58), (x + 2.4, 0, 58), 13.4 if x == 66 else 10.8, 8.6, 32)
    for s in (1, -1): K.pipe(g, 'rubber', [(-30, 4 * s, 52), (-52, 5 * s, 50), (-60, 5 * s, 34)], 1, 8, 4)
    # ---- the revolver: six capacitor drums round the breech
    for i in range(6):
        a = 30 + 60 * i; p = face(a, 41, 0)
        turned(K, g, (0, p.y, p.z), [(-30, 4, 'copper'), (-33, 10, 'armor2'), (-38, 13.4, 'white'), (-62, 13.4, 'copper'), (-65, 12.7, 'dark'), (-72, 12.7, 'copper'), (-75, 13.4, 'white'), (-100, 13.4, 'copper'), (-103, 12.7, 'dark'), (-110, 12.7, 'copper'), (-113, 13.4, 'white'), (-138, 13.4, 'armor2'), (-143, 10, 'copper'), (-146, 4, None)], 36)
        for x in (-50, -88, -126): K.box(g, 'accent' if x == -50 else 'armor2', face(a, 54.6, x), (12, 6, 1.4), frot(a)); K.cyl(g, 'steel', face(a, 24, x), face(a, 30, x), 2.4, None, 12)
        for b in (-11, 11): K.cyl(g, 'rubber', face(a, 34, -30, b * .4), face(a, 24, -14, b * .3), 1.1, None, 8)
    for x, w in ((-31, 5), (-145, 6)):
        K.tube(g, 'armor2', (x - w / 2, 0, 0), (x + w / 2, 0, 0), 46, 22, 48); K.tube(g, 'armor', (x - w, 0, 0), (x + w, 0, 0), 58, 52, 12)
        for i in range(6): K.box(g, 'armor2', face(60 * i, 49, x), (w * 1.4, 8, 13), frot(60 * i))
        for i in range(12):                                                      # armour segments on the rim
            fbox(K, g, 'armor2' if i % 3 else 'accent', 30 * i, 56.6, x, 0, 1., (w * 1.5, 21, 2.6)); fbox(K, g, 'steel', 30 * i, 58, x, 0, 1.2, (w * .5, 12, 1.4))
    # ---- grip: crew and fire control hang below the gun
    for (z0, z1, x0, x1, y) in ((-54, -66, -22, -78, 12), (-66, -84, -26, -76, 15), (-84, -100, -34, -72, 13)):
        ring = lambda z, k=1.: [V((x0 * .5 + x1 * .5 + (x0 - x1) / 2 * k * a, y * k * b, z)) for a, b in ((1, .6), (.85, 1), (-.85, 1), (-1, .6), (-1, -.6), (-.85, -1), (.85, -1), (1, -.6))]
        R = [ring(z0 - .8), ring(z1 + .8, .97)]; K.loft(g, 'hull', R)
        for j in range(8):
            k = (j + 1) % 8; q = (R[0][j], R[1][j], R[1][k], R[0][k]); K.plates(g, q, sum(R[0] + R[1], V()) / 16, 'armor', .5, .35, (5, 13), bolts=0, extras=0, cut=.2, alt=('armor2', .2))
        for s in (1, -1):
            for k in range(int((x0 - x1 - 12) / 4)):
                for h in (.35, .65):
                    if K.rng.random() < .72: K.box(g, 'lamp', (x0 - 7 - k * 4, (y + .55) * s, z0 + (z1 - z0) * h), (1.3, .3, .7))
    K.box(g, 'armor2', (-50, 0, -50), (34, 14, 14)); K.box(g, 'glass', (-31, 0, -92), (1.4, 16, 5)); K.cyl(g, 'dark', (-60, 0, -100), (-60, 0, -116), 1, .4, 10); K.cyl(g, 'red', (-60, 0, -116), (-60, 0, -117), .8, None, 8)
    # ---- reactor block and drives
    hull(K, g, A8, block(-236, -152, oc(43), 6, .88), size=(9, 26), t=.8, gap=.5, skip=.1, alt=('armor2', .16))
    for a in (90, 270):
        fbox(K, g, 'armor2', a, 43, -192, 0, .6, (34, 30, 2.4))
    for a in (0, 180): fbox(K, g, 'accent', a, 43, -168, 0, .9, (4, 26, 1.2)); ports(K, g, a, 43.4, -224, -180, (-12, -8, 8, 12), 5, .5)
    hull(K, g, A8, [(-246, oc(33)), (-238, oc(33))], mat='armor2', size=(5, 26), gap=.4)
    for a in A8[1::2]:
        radiator(K, g, a, 54, 146, -292, -176, sweep=34, n=7, taper=.55)
        for x in (-172, -234, -290): K.cyl(g, 'armor2', face(a, 26, max(x, -286)), face(a, 55, x), 2.2, None, 12)
    hull(K, g, A8, [(-292, oc(38)), (-286, oc(45)), (-258, oc(45)), (-250, oc(34))], mat='armor2', size=(8, 24), t=.9, gap=.5, alt=('armor', .25), skip=.08)
    for a in (0, 90, 180, 270): rcs(K, g, a, 45.6, -272, 1.7)
    nozzle(K, g, -293, 0, 0, 27, 56)
    for a in A8[1::2]:
        p = face(a, 37, 0); nozzle(K, g, -291, p.y, p.z, 9.5, 24)


def quiver(K, coll, root):
    """QUIVER 1500 m carrier: six open tunnels bundled round a tall keel, three to a side; craft leave at the bow and come home at the stern."""
    g = 'S'; HX = [30 + 60 * i for i in range(6)]
    hexa = lambda x, y, z, r: [(x, y + r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a))) for a in HX]
    # ---- the keel: a blade standing upright, from the ram to the drives
    kl = lambda w, a, b: [(-w * .45, a), (w * .45, a), (w, a + (b - a) * .16), (w, b - (b - a) * .16), (w * .45, b), (-w * .45, b), (-w, b - (b - a) * .16), (-w, a + (b - a) * .16)]
    st = [(740, 5, -26, 40), (690, 11, -58, 78), (560, 19, -104, 122), (380, 25, -140, 156), (120, 28, -158, 172), (-160, 30, -166, 176), (-430, 30, -160, 168), (-520, 28, -140, 146)]
    shell(K, g, [(x, kl(w, a, b)) for x, w, a, b in st], size=(18, 62), t=1.3, gap=.9, skip=.05, alt=('armor2', .17), cut=.2)
    for i, x in enumerate((655, 610, 500, 455)):                                 # sensor slits and markings on the bow
        for s in (1, -1): K.box(g, 'accent' if i > 1 else 'dark', (x, (13.6 + (690 - x) * .062 + .6) * s, 8), (7, 2.6, 74 if i > 1 else 40))
    for s in (1, -1):
        for z in (-122, 134): K.pipe(g, 'copper' if z < 0 else 'rubber', [(430, 25.5 * s, z * .92), (100, 30.4 * s, z), (-420, 32 * s, z)], 1.8, 8, 4)
    # ---- the tunnels
    for s in (1, -1):
        for k, (z, x0, x1) in enumerate(((94, 430, -350), (0, 545, -430), (-94, 430, -350))):
            y = 86 * s; n = 9 if k == 1 else 7; L = (x0 - x1) / n
            K.tube(g, 'hull', (x1 + 4, y, z), (x0 - 4, y, z), 42.4, 39.4, 6, phase=math.pi / 6)
            for i in range(n):                                                   # armoured sections with a gap where the frames show
                a, b = x0 - i * L - (7 if i else 3), x0 - (i + 1) * L + 7; R = [(a, 47.5), (a - 6, 50), (b + 6, 50), (b, 47.5)]
                for (p, r), (q, t) in zip(R, R[1:]):
                    A, B = hexa(p, y, z, r), hexa(q, y, z, t); K.loft(g, 'hull', [hexa(p, y, z, r - 5), A, B, hexa(q, y, z, t - 5)], caps=False)
                    if p - q < 10: continue
                    for j in range(6):
                        m = (j + 1) % 6; Q = tuple(V(v) for v in (A[j], B[j], B[m], A[m]))
                        if HX[j] + 30 == (180 if s > 0 else 360): continue        # the side towards the keel
                        K.plates(g, Q, V(((p + q) / 2, y, z)), 'armor', 1.2, .8, (15, 44), skip=.05, bolts=0, extras=0, cut=.22, alt=('armor2', .18))
                K.tube(g, 'steel', (b - 12, y, z), (b - 2, y, z), 45.4, 39, 6, phase=math.pi / 6)
                for j in range(6): K.box(g, 'dark', face(60 * j, 43.4, b - 7) + V((0, y, z)), (15, 15, 3.4), frot(60 * j))
            for x, d in ((x0, 1), (x1, -1)):                                     # the mouths: a heavy lip, warning paint, guide lights
                K.tube(g, 'armor2', (x - 9 * d, y, z), (x + 5 * d, y, z), 53, 40.4, 6, phase=math.pi / 6); K.tube(g, 'hazard' if d > 0 else 'accent', (x + 4 * d, y, z), (x + 6.4 * d, y, z), 50.6, 42.4, 6, phase=math.pi / 6)
                for j in range(6): K.box(g, 'drive' if d > 0 else 'lamp', face(60 * j, 41.4, x + 6.6 * d) + V((0, y, z)), (1.4, 24, 1.2), frot(60 * j))
            for i in range(int((x0 - x1) / 38)):                                  # inside: ribs, strips of light, the rail the craft ride
                x = x0 - 20 - i * 38; K.tube(g, 'dark', (x - 2, y, z), (x + 2, y, z), 39.6, 36.4, 6, phase=math.pi / 6)
                for j in (1, 2, 4, 5): K.box(g, 'lamp' if i % 4 else 'drive', face(60 * j, 33.3, x - 19) + V((0, y, z)), (26, 2.4, 1.2), frot(60 * j))
            for u in (1, -1): K.box(g, 'copper', ((x0 + x1) / 2, y + 5 * u, z - 32.6), (x0 - x1 - 20, 1.6, 2.2))
            K.box(g, 'armor2', ((x0 + x1) / 2, y, z - 34.4), (x0 - x1 - 16, 26, 2.4))
            for x in (x0 - 110, 60, x1 + 90): K.box(g, 'armor2', (x, 34 * s, z), (58, 26, 44), taper=(.86, .8)); K.box(g, 'dark', (x, 36 * s, z), (40, 14, 52))
        for z in (47, -47):                                                       # struts and lifts between one tunnel and the next
            for x in (330, 170, 10, -150, -290): K.box(g, 'armor2', (x, 98 * s, z), (30, 26, 14)); K.box(g, 'dark', (x, 118 * s, z), (18, 6, 30)); K.cyl(g, 'steel', (x + 26, 112 * s, z - 14), (x + 26, 112 * s, z + 14), 2.6, None, 10)
    # ---- the island: bridge and flight control on the ridge, sensors under the keel
    for u, H in ((1, 176), (-1, -166)):
        T = lambda w, h: [(-w, H - 6 * u), (w, H - 6 * u), (w * .7, H + h * u), (-w * .7, H + h * u)]
        shell(K, g, [(-40, T(12, 8)), (-66, T(23, 30 if u > 0 else 16)), (-170, T(25, 34 if u > 0 else 18)), (-214, T(17, 12))], size=(8, 24), t=.9, gap=.5, alt=('armor2', .3))
    for (x0, x1, w, h0, h1) in ((-78, -160, 15, 208, 226), (-86, -146, 11, 226, 240)):
        shell(K, g, [(x0, [(-w * .8, h0), (w * .8, h0), (w * .7, h1), (-w * .7, h1)]), (x0 - 7, [(-w, h0), (w, h0), (w * .9, h1), (-w * .9, h1)]), (x1, [(-w, h0), (w, h0), (w * .9, h1), (-w * .9, h1)])], size=(6, 18), t=.7, gap=.4, alt=('armor2', .3))
        K.box(g, 'glass', (x0 - 1.4, 0, (h0 + h1) / 2 + 1), (5, w * 1.7, (h1 - h0) * .36))
        for s in (1, -1): K.box(g, 'glass', ((x0 + x1) / 2 + 12, (w - .1) * s, (h0 + h1) / 2 + 1), ((x0 - x1) * .5, 1.6, (h1 - h0) * .3))
    for x, h in ((-120, 300), (-134, 276), (-104, 270)): K.cyl(g, 'dark', (x, 0, 238), (x - 6, 0, h), 1.7, .5, 10); K.box(g, 'armor2', (x - 2, 0, 252), (2.4, 20, 2)); K.cyl(g, 'red', (x - 6, 0, h), (x - 6.2, 0, h + 1.6), 1.2, None, 8)
    for s in (1, -1): K.cyl(g, 'white', (-184, 12 * s, 204), (-190, 12 * s, 214), 9, 6, 28); K.cyl(g, 'white', (-120, 13 * s, -184), (-120, 13 * s, -196), 10, 6, 28)
    for u in (1, -1):
        for x, d in ((250, 166 if u > 0 else 150), (-300, 173 if u > 0 else 164)): fbox(K, g, 'armor2', 90 * u, d, x, 0, .8, (44, 26, 7), taper=(.9, .85))
    for a, s in ((0, 1), (180, -1)):
        for z in (-70, 60, 118): ports(K, g, a, 30.6, -420, 380, (z * s, (z + 9) * s), 13, .5)
    # ---- the drive block
    ob = lambda w, h, c=.62: [(w, -h * c), (w, h * c), (w * c, h), (-w * c, h), (-w, h * c), (-w, -h * c), (-w * c, -h), (w * c, -h)]
    shell(K, g, [(-450, ob(34, 120)), (-474, ob(74, 142)), (-620, ob(80, 150)), (-642, ob(66, 134))], size=(18, 48), t=1.3, gap=.8, skip=.1, alt=('armor2', .24))
    shell(K, g, [(-644, ob(70, 140)), (-652, ob(84, 158)), (-684, ob(84, 158)), (-694, ob(74, 146))], mat='armor2', size=(14, 44), t=1.6, gap=.8, alt=('accent', .1))
    for s in (1, -1):
        for z in (-92, 0, 92): nozzle(K, g, -694, 42 * s, z, 34 if z else 38, 62)
        for z in (-46, 46): nozzle(K, g, -694, 6 * s + 62 * s, z, 9, 22)
        for a0, z in ((0, 0),): radiator(K, g, 0 if s > 0 else 180, 84, 214, -668, -482, sweep=54, n=8, taper=.6)
        fbox(K, g, 'accent', 0 if s > 0 else 180, 80, -500, 0, 1.6, (9, 170, 2.4))
    for a in (62, 118, 242, 298): radiator(K, g, a, 150, 250, -664, -500, sweep=60, n=6, taper=.55)
    for x, d in ((640, 17), (-560, 81)):
        for a in (0, 180): rcs(K, g, a, d, x, 3.4)
    for x, d in ((560, 122), (-560, 150)): rcs(K, g, 90, d, x, 3.4); rcs(K, g, 270, d - (18 if x > 0 else 0), x, 3.4)


def kestrel(K, coll, root):
    """KESTREL, the craft a carrier throws: 16 m, no crew, one gun, two small missiles."""
    g = 'S'; bd = lambda w, a, b: [(-w * .5, a), (w * .5, a), (w, (a + b) / 2 - .1), (w * .55, b), (-w * .55, b), (-w, (a + b) / 2 - .1)]
    shell(K, g, [(9.2, bd(.16, -.14, .1)), (6.4, bd(.7, -.5, .42)), (2., bd(1.25, -.85, .95)), (-3.4, bd(1.5, -.95, 1.1)), (-5.6, bd(1.3, -.8, .9))], size=(.9, 2.6), t=.05, gap=.035, alt=('armor2', .2), cut=.2)
    K.box(g, 'glass', (4.6, 0, .62), (2.2, .62, .3), taper=(.6, .5)); K.cyl(g, 'dark', (4, 0, -.72), (9.8, 0, -.62), .16, .13, 14); K.tube(g, 'steel', (9.4, 0, -.62), (9.9, 0, -.62), .22, .1, 14)
    for s in (1, -1):
        K.loft(g, 'armor', [[(2.2, 1.0 * s, -.12), (-4.2, 1.3 * s, -.14), (-4.2, 1.3 * s, .14), (2.2, 1.0 * s, .12)], [(-3.2, 5.6 * s, -.55), (-5.4, 5.6 * s, -.55), (-5.4, 5.6 * s, -.45), (-3.2, 5.6 * s, -.45)]])
        K.loft(g, 'accent', [[(2.3, 1.0 * s, -.14), (1.5, 1.05 * s, -.15), (1.5, 1.05 * s, .15), (2.3, 1.0 * s, .14)], [(-3.1, 5.62 * s, -.57), (-3.6, 5.62 * s, -.57), (-3.6, 5.62 * s, -.43), (-3.1, 5.62 * s, -.43)]])
        K.loft(g, 'armor2', [[(-2.6, 1.0 * s, .7), (-5.6, 1.0 * s, .7), (-5.6, 1.2 * s, .7), (-2.6, 1.2 * s, .7)], [(-5., 2.2 * s, 3.), (-6.6, 2.2 * s, 3.), (-6.6, 2.3 * s, 3.), (-5., 2.3 * s, 3.)]])
        K.cyl(g, 'white', (-3.2, 3.2 * s, -.62), (1.1, 3.2 * s, -.62), .2, None, 14); K.cyl(g, 'red', (1.1, 3.2 * s, -.62), (1.7, 3.2 * s, -.62), .2, .03, 14); K.box(g, 'dark', (-1, 3.2 * s, -.42), (1.2, .12, .3))
        K.cyl(g, 'red' if s > 0 else 'lamp', (-4.3, 5.62 * s, -.5), (-4.9, 5.62 * s, -.5), .09, None, 8)
        turned(K, g, (0, .78 * s, 0), [(-3., .3, 'armor2'), (-3.6, .82, 'armor2'), (-6.2, .86, 'dark'), (-7.2, .66, 'dark'), (-7.25, .5, 'drive'), (-7., .1, None)], 24)
