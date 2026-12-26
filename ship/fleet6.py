"""The last three hulls.
FINCH     62 m dispatch boat (Earth)          a cabin with a big window, a rack of mail behind it, two drives on stubs; stands on skids like a toy
VULTURE   940 m pirate flagship (frontier)    a hunched black hull with a hooked bow and two arms that reach forward to hold what it has caught; trophies bolted on
CHEETAH   1,550 m fast battleship (Centauri)  a needle with one long gun in it and four great drives on booms"""
import math
from mathutils import Vector as V, Matrix
from cruiser import face, fbox, frot, nozzle, radiator, rcs, hull, block, truss, tank, ports
from escorts import shell, turned, A8
from fleet2 import ob, lamps, patch

circ = lambda x, r, n=64, y=0, z=0: [V((x, y + r * math.cos(i * 2 * math.pi / n), z + r * math.sin(i * 2 * math.pi / n))) for i in range(n)]


def finch(K, coll, root):
    g = 'S'
    # the cabin: round and short, mostly window
    shell(K, g, [(x, ob(w, h, .6)) for x, w, h in ((29, 2.2, 1.8), (26.5, 4.6, 3.8), (21, 6.4, 5.4), (12, 6.8, 5.8), (5, 5.6, 4.8))], mat='white', size=(2.4, 4.5), t=.2, gap=.12, alt=('accent', .1))
    W = [(13.6, 5.4, 6.3), (18, 5.9, 6.55), (21.4, 5.7, 6.1), (24.6, 5., 4.9), (27.4, 3.7, 3.)]      # one bubble of glass with ribs over it
    arch = lambda x, w, h, k=1.: [V((x, w * k * math.cos(i * math.pi / 14), 1.1 + (h * k - 1.1) * math.sin(i * math.pi / 14) ** .8)) for i in range(15)]
    K.loft(g, 'glass', [arch(*q, 1.03) for q in W]); [K.loft(g, 'white' if i else 'accent', [arch(x + e, w, h, 1.09) for e in (-.32, .32)]) for i, (x, w, h) in enumerate(W)]
    for t in (3, 7, 11): K.pipe(g, 'white', [arch(*q, 1.07)[t] for q in W], .3, 8, 2)
    for s in (1, -1):
        K.cyl(g, 'steel', (26.4, 3.1 * s, -1.4), (29.2, 3.1 * s, -1.4), 1.1, 1.3, 20); K.cyl(g, 'lamp', (29.1, 3.1 * s, -1.4), (29.4, 3.1 * s, -1.4), 1., 1., 20)      # headlights
        K.box(g, 'accent', (13, 6.7 * s, 0), (13, .5, 1.1)); lamps(K, g, 15, 8, 6.9 * s, 2.4, 2.2)
    K.box(g, 'armor2', (10, 0, 6.2), (4.4, 4, 1.4)); K.cyl(g, 'dark', (8, 1.2, 6.6), (6.6, 1.6, 13.4), .22, .1, 8); K.tube(g, 'white', (11.2, -1.1, 8.2), (11.6, -1.1, 8.2), 1.5, .4, 24); K.cyl(g, 'dark', (11, -1.1, 6.6), (11, -1.1, 8.2), .25, .2, 8)
    # the rack: a beam with mail strapped to it, no two boxes alike
    K.box(g, 'armor2', (-8, 0, 0), (30, 3., 3.)); [K.tube(g, 'steel', (x, 0, 0), (x + .7, 0, 0), 2.7, 2., 16) for x in (3, -4, -11, -18)]
    B = [('accent', 6, 4.6, 4.4), ('white', 6, 5, 4), ('hazard', 5.6, 4.4, 4.8), ('armor', 6, 4.8, 4.4)]
    for i, x in enumerate((.4, -6.6, -13.6)):
        for j, (y, z) in enumerate(((0, 4.4), (0, -4.4), (4.5, 0), (-4.5, 0))):
            m, l, w, h = B[(i * 3 + j) % 4]; sy, sz = (w, h) if y == 0 else (h, w); K.box(g, m, (x, y, z), (l, sy, sz)); [K.box(g, 'dark', (x + e, y, z), (.5, sy + .3, sz + .3)) for e in (-1.6, 1.6)]
    # two drives on stubs, two fins
    for s in (1, -1):
        a = 0 if s > 0 else 180; K.box(g, 'armor2', (-19, 5.2 * s, 0), (5.5, 9, 1.9)); K.box(g, 'accent', (-16, 6.6 * s, 0), (.7, 5, 2.1))
        turned(K, g, (0, 11 * s, 0), [(-6, .8, 'accent'), (-7.4, 2.5, 'white'), (-12, 3.5, 'accent'), (-13.4, 3.5, 'white'), (-23, 3.5, 'dark'), (-26, 2.7, None)], 32); nozzle(K, g, -25.4, 11 * s, 0, 2.8, 5.2)
        radiator(K, g, 90 * s, 2.6, 12.6, -24, -17.6, sweep=4, n=4, taper=.7); rcs(K, g, a, 5.4, 24.4, .3); rcs(K, g, a, 14.6, -20, .3); rcs(K, g, 90 * s, 6.2 if s > 0 else 5.6, 9 if s > 0 else 20, .3); rcs(K, g, 90 * s, 2.5, -21.6, .3)
        for x in (16, -10): K.cyl(g, 'steel', (x, 2.4 * s, -4.6 if x > 0 else -1.4), (x - .8, 6.4 * s, -10.4), .42, .34, 10)          # skids
        K.cyl(g, 'rubber', (20, 6.4 * s, -10.6), (-15, 6.4 * s, -10.6), .55, None, 12); K.cyl(g, 'rubber', (20, 6.4 * s, -10.6), (22.6, 6.4 * s, -9.3), .55, .5, 12)
    hull(K, g, A8, block(-25, -20, [3.4, 3.] * 4, .6, .9), size=(2, 3), t=.15, mat='armor2')


def vulture(K, coll, root):
    g = 'S'; R = K.rng
    # the body: high shoulders, low head
    S = [(250, 40, 34, 10), (170, 70, 62, 20), (40, 92, 88, 34), (-110, 100, 92, 30), (-240, 88, 74, 14), (-320, 74, 60, 4)]
    shell(K, g, [(x, [(y, z + o) for y, z in ob(w, h, .5)]) for x, w, h, o in S], mat='dark', size=(20, 44), t=2.4, gap=1.4, alt=('armor2', .34), skip=.05)
    # the neck and the beak: plates over the gun, the upper one hooked down over its muzzle
    shell(K, g, [(388, ob(20, 16, .5, 0)), (330, ob(30, 24, .5, 2)), (240, ob(42, 34, .5, 8))], mat='armor2', size=(18, 34), t=2.2, gap=1.2, alt=('accent', .1))
    K.cyl(g, 'dark', (370, 0, -4), (428, 0, -4), 11, 9, 28); K.tube(g, 'steel', (418, 0, -4), (436, 0, -4), 13.5, 7.6, 28); [K.tube(g, 'copper' if i % 2 else 'accent', (380 + i * 12, 0, -4), (386 + i * 12, 0, -4), 15 - i, 9, 24) for i in range(4)]
    K.loft(g, 'accent', [[V((x, y * w, z * h + o)) for y, z in ((1, 0), (.7, .8), (0, 1), (-.7, .8), (-1, 0), (0, -.35))] for x, w, h, o in ((300, 30, 26, 20), (380, 27, 22, 20), (430, 20, 17, 16), (458, 11, 12, 4), (468, 3, 5, -14))])
    for s in (1, -1): K.cyl(g, 'red', (352, 25 * s, 21), (356, 28 * s, 21), 4.6, 4., 20); K.tube(g, 'accent', (351, 23.4 * s, 21), (356, 26 * s, 21), 7, 4.6, 20)      # eyes, of course
    # crest: a row of blades down the back
    for i, x in enumerate(range(200, -260, -46)): h = 34 + 22 * math.sin(i / 9 * math.pi); K.loft(g, 'accent' if i % 3 == 0 else 'armor2', [[V((x + u * f - (1 - f) * 34, v * f, z)) for u, v in ((22, 0), (0, 4), (-22, 0), (0, -4))] for f, z in ((1, 84), (.25, 112 + h))])
    # two arms, and what they end in
    for s in (1, -1):
        P = [V(p) for p in ((-60, 92 * s, 8), (20, 176 * s, 0), (170, 212 * s, -12), (330, 176 * s, -22), (420, 112 * s, -26))]
        for i, (a, b) in enumerate(zip(P, P[1:])):
            r = 23 - i * 3.4; K.cyl(g, 'armor2' if i % 2 else 'dark', a, b, r, r - 2.6, 16); K.cyl(g, 'steel', b + V((0, 0, -r - 5)), b + V((0, 0, r + 5)), r * .92, None, 24); K.cyl(g, 'copper', a.lerp(b, .12) + V((0, 0, r + 1)), a.lerp(b, .82) + V((0, 0, r - 1)), 4.4, None, 12)
            fbox(K, g, 'accent' if i == 1 else 'armor2', 0 if s > 0 else 180, max(abs(a.y), abs(b.y)) * .5 + min(abs(a.y), abs(b.y)) * .5 + r, (a.x + b.x) / 2, (a.z + b.z) / 2 * s, 4, ((b.x - a.x) * .55, r * 1.5, 7))
        e = P[-1]
        for dz, dy in ((26, -.2), (0, .5), (-26, -.2)): K.cyl(g, 'steel', e + V((0, 0, dz * .5)), e + V((44, (-14 + 24 * dy) * s, dz * 1.2)), 8, 6, 14); K.cyl(g, 'accent', e + V((44, (-14 + 24 * dy) * s, dz * 1.2)), e + V((78, -52 * s, dz * .7)), 6, .8, 14)      # the claws
        # boats for boarding, slung under the arms; a lamp on each
        for x, y in ((70, 178), (130, 192)): turned(K, g, (0, y * s, -44), [(x + 24, 4, 'accent'), (x + 14, 11, 'armor'), (x - 18, 11, 'dark'), (x - 26, 6, None)], 20); K.box(g, 'steel', (x, y * s, -27), (12, 8, 14))
    # trophies: plates cut out of other ships, still in their colours
    for x, t, w, h, m, a, d in ((90, 10, 74, 50, 'white', 0, 88), (0, -20, 60, 54, 'hazard', 0, 97), (-150, 6, 80, 60, 'accent', 0, 98), (70, 0, 60, 60, 'accent', 180, 88), (-60, 16, 80, 48, 'white', 180, 99), (-190, -8, 60, 60, 'hazard', 180, 94), (-60, 30, 60, 44, 'white', 90, 121), (-60, -10, 90, 60, 'hazard', 270, 57)): patch(K, g, a, d + 2, x, w, h, m)
    # a bridge out of somebody's liner, on the shoulders
    K.box(g, 'armor2', (-30, 0, 128), (104, 66, 26)); shell(K, g, [(24, ob(22, 9, .6, 152)), (10, ob(36, 17, .6, 156)), (-66, ob(36, 17, .6, 156)), (-80, ob(24, 10, .6, 152))], size=(11, 24), t=1.4, mat='white', alt=('accent', .14)); K.box(g, 'glass', (19, 0, 161), (3, 50, 7), Matrix.Rotation(-.5, 3, 'Y'))
    for s in (1, -1): lamps(K, g, 4, -60, 36.6 * s, 159, 6); K.cyl(g, 'dark', (-56, 18 * s, 170), (-70, 24 * s, 214), 1.8, .7, 10)
    K.box(g, 'accent', (-72, 0, 196), (24, 1.4, 34)); K.cyl(g, 'dark', (-60, 0, 170), (-60, 0, 216), 1.6, 1., 10)             # a flag of sheet metal
    # engines: three big ones off three ships, and what cools them
    hull(K, g, A8, block(-400, -314, [70, 60] * 4, 10, .9), size=(18, 40), t=1.9, gap=1.2, mat='armor2', alt=('accent', .08), skip=.06)
    nozzle(K, g, -396, 0, 28, 36, 58)
    for s in (1, -1):
        a = 0 if s > 0 else 180; turned(K, g, (0, 86 * s, -8), [(-210, 8, 'dark'), (-232, 30, 'accent' if s > 0 else 'hazard'), (-262, 36, 'armor2'), (-380, 36, 'dark'), (-394, 28, None)], 36); nozzle(K, g, -390, 86 * s, -8, 30, 50); nozzle(K, g, -396, 30 * s, -32, 17, 32); [K.box(g, 'armor2', (x, 58 * s, -4), (34, 40, 28)) for x in (-280, -350)]
        radiator(K, g, 38 if s > 0 else 142, 88, 218, -380, -220, sweep=66, n=6, taper=.55); radiator(K, g, -42 if s > 0 else 222, 84, 176, -376, -260, sweep=40, n=5, taper=.6)
        tank(K, g, -200, -110, 104 * s, -46, 17, 'hazard' if s > 0 else 'white'); rcs(K, g, a, 58, 214, 3.6); rcs(K, g, a, 123, -300, 3.6); ports(K, g, a, 99, -120, 40, (-14, 6, 26), 9, .5)
    # beds for the turrets
    for x, y, z, u in ((120, 0, 88, 1), (-170, 0, 112, 1), (110, 0, -48, -1), (-130, 0, -66, -1)): K.box(g, 'armor2', (x, y, z - 1 * u), (76, 70, 16)); K.cyl(g, 'dark', (x, y, z + 7 * u), (x, y, z + 13 * u), 26, 25, 36)
    for s in (1, -1): K.box(g, 'armor2', (170, 214 * s, 6), (54, 46, 14)); K.cyl(g, 'dark', (170, 214 * s, 13), (170, 214 * s, 19), 21, 20, 32)
    for u in (1, -1): rcs(K, g, 90 * u, 62 if u > 0 else 34, 236, 3.6); rcs(K, g, 90 * u, 70, -340, 3.6)


def cheetah(K, coll, root):
    g = 'S'
    # one gun with a ship round it
    K.cyl(g, 'dark', (300, 0, 0), (762, 0, 0), 20, 16, 40); K.tube(g, 'steel', (738, 0, 0), (776, 0, 0), 24, 14, 40)
    for i in range(14): x = 330 + i * 29; K.tube(g, 'copper' if i % 2 else 'armor2', (x, 0, 0), (x + 13, 0, 0), 32 - i * .7, 19, 32)
    for a in (45, 135, 225, 315): K.box(g, 'armor2', face(a, 31, 520), (420, 7, 9), frot(a))
    S = [(470, 26, 26), (420, 52, 46), (250, 88, 74), (20, 108, 86), (-210, 98, 80), (-400, 70, 60), (-470, 58, 50)]
    shell(K, g, [(x, ob(w, h, .6)) for x, w, h in S], mat='white', size=(30, 80), t=2.8, gap=1.6, alt=('armor', .22), skip=.015)
    for s in (1, -1):                                                                                                              # intakes along the waist, a stripe, windows
        a = 0 if s > 0 else 180; ports(K, g, a, 106, -160, 200, (-24, -12, 12, 24), 12, .6)
        for i in range(8): x = 250 - i * 52; w = 88 + 20 * min(1, (250 - x) / 230) if x > 20 else 108 - (20 - x) * .043; fbox(K, g, 'accent' if i in (1, 2) else 'armor2', a, w, x, 0, 5, (44, 15, 6))
    # four booms, each with a drive as big as a cruiser
    for a in (38, 142, 218, 322):
        c = face(a, 196, 0); m = frot(a)
        for x in (-250, -420, -560): K.box(g, 'armor2', face(a, 122, x), (54, 26, 150), m); K.box(g, 'accent' if x == -250 else 'dark', face(a, 122, x + 29), (5, 28, 146), m)
        turned(K, g, (0, c.y, c.z), [(-60, 1, 'accent'), (-84, 16, 'white'), (-170, 36, 'accent'), (-184, 38, 'white'), (-430, 46, 'armor2'), (-446, 46, 'white'), (-640, 46, 'dark'), (-668, 40, None)], 48); nozzle(K, g, -662, c.y, c.z, 48, 92)
        for x in (-230, -330, -520, -600): K.tube(g, 'armor2', (x, c.y, c.z), (x + 12, c.y, c.z), 51, 38, 40)
        b = face(a, 46.5, 0); [K.box(g, 'copper', (x, c.y + b.y, c.z + b.z), (60, 14, 5), m) for x in (-380, -480, -560)]
        K.pipe(g, 'rubber', [face(a + 9, 92, -180), face(a + 9, 150, -240), face(a + 5, 176, -330)], 7, 12, 3)
    hull(K, g, A8, block(-610, -460, [66, 56] * 4, 12, .85), size=(26, 56), t=2.6, gap=1.6, mat='armor2', alt=('white', .2)); nozzle(K, g, -604, 0, 0, 40, 74)
    # heat goes out along the whole length: four thin blades
    for a in (0, 180): radiator(K, g, a, 104, 196, -470, -90, sweep=110, n=13, taper=.5)
    for a in (90, 270): radiator(K, g, a, 78, 214, -560, -330, sweep=110, n=8, taper=.45)
    # turrets: a line above, a line below
    for u in (1, -1):
        for x, z in ((250, 76), (90, 85), (-110, 85)): K.box(g, 'armor2', (x, 0, (z + 1) * u), (118, 104, 18)); K.cyl(g, 'dark', (x, 0, (z + 10) * u), (x, 0, (z + 17) * u), 38, 37, 44); K.box(g, 'accent', (x + 48, 0, (z + 10.4) * u), (8, 80, 1.6))
        rcs(K, g, 90 * u, 50, 408, 5.4); rcs(K, g, 90 * u, 64, -590, 5.4)
    # the bridge lies low, swept back
    K.box(g, 'armor2', (-226, 0, 88), (130, 66, 24)); shell(K, g, [(-160, ob(16, 6, .6, 104)), (-186, ob(34, 15, .6, 110)), (-268, ob(34, 18, .6, 112)), (-300, ob(20, 9, .6, 106))], size=(13, 28), t=1.7, mat='white', alt=('accent', .08)); K.box(g, 'glass', (-172, 0, 116), (10, 44, 4), Matrix.Rotation(.45, 3, 'Y'))
    for s in (1, -1): lamps(K, g, -192, -264, 34.6 * s, 115, 7); rcs(K, g, 0 if s > 0 else 180, 54, 414, 5.4); rcs(K, g, 0 if s > 0 else 180, 66, -540, 5.4); K.cyl(g, 'dark', (-280, 14 * s, 124), (-310, 20 * s, 176), 2., .7, 10)
    K.tube(g, 'white', (-250, 0, 142), (-245, 0, 142), 17, 4, 36); K.cyl(g, 'dark', (-252, 0, 126), (-252, 0, 142), 3, 2, 12)


#         name           build     cell  grid          bevel ao detail
FLEET6 = [('Finch', finch, 2., (32, 18, 18), .035, 3., 1.3), ('Vulture', vulture, 20., (52, 26, 24), .25, 28, 8.5), ('Cheetah', cheetah, 30., (54, 20, 20), .45, 44, 14.)]
