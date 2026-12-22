"""Twin railgun turret. 20 x 20 m footprint (4x4 cells of 5 m), +X = muzzle.
TUR_Yaw rotates about Z, TUR_Pitch about Y (negative = up)."""
import importlib
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector as V

HERE = globals().get('HERE') or os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import kit
importlib.reload(kit)

PIVOT = V((1.0, 0, 5.1))   # trunnion axis
GUN_Y = 2.85               # barrel offset from centreline


def build():
    coll = kit.reset_collection('SHIP_Turret')
    mats = kit.make_materials()
    root = kit.empty('TUR_Root', coll, (0, 0, 0), size=3, kind='PLAIN_AXES')
    yaw = kit.empty('TUR_Yaw', coll, (0, 0, 2.2), root, 9, 'CIRCLE')
    yaw.rotation_euler = (0, 0, 0)
    pitch = kit.empty('TUR_Pitch', coll, PIVOT - V((0, 0, 2.2)), yaw, 2.5)
    lim = pitch.constraints.new('LIMIT_ROTATION')
    lim.owner_space = 'LOCAL'
    lim.use_limit_y = True
    lim.min_y, lim.max_y = math.radians(-50), math.radians(4)
    lim.use_transform_limit = True

    K = kit.Kit(coll, mats, seed=11)
    base(K)
    K.xf = Matrix.Translation((0, 0, -2.2))
    house(K)
    K.xf = Matrix.Identity(4)
    K.finish({'Base': root, 'House': yaw}, 'TUR')

    G = kit.Kit(coll, mats, seed=5)
    gun(G)
    left = kit.empty('TUR_Gun_L', coll, (0, GUN_Y, 0), pitch, 0.6)
    right = kit.empty('TUR_Gun_R', coll, (0, -GUN_Y, 0), pitch, 0.6)
    for o in G.finish({'Gun': left}, 'TUR'):
        d = o.copy()               # shares mesh data
        d.name = o.name + '_R'
        d.parent = right
        coll.objects.link(d)
    markings(coll, mats, yaw)
    return coll


# ---------------------------------------------------------------- static base
def base(K):
    g = 'Base'
    s, c = 10.0, 3.2
    octo = [(s, -s + c), (s, s - c), (s - c, s), (-s + c, s), (-s, s - c), (-s, -s + c), (-s + c, -s), (s - c, -s)]
    K.loft(g, 'hull', [[(x, y, 0) for x, y in octo], [(x, y, 0.45) for x, y in octo]])
    # deck plates: ring of segments around the barbette
    for i in range(8):
        a, b = V((*octo[i], .45)), V((*octo[(i + 1) % 8], .45))
        ia, ib = a * 0.80, b * 0.80
        ia.z = ib.z = .45
        K.plates(g, (a, b, ib, ia), (0, 0, -5), 'armor2', .10, .06, (1.6, 3.6), bolts=.8, extras=0, cut=0)
    # barbette
    K.cyl(g, 'hull', (0, 0, .4), (0, 0, 1.55), 7.7, 7.5, 96)
    for i in range(24):
        t0, t1 = (2 * math.pi * (i + k) / 24 for k in (.03, .97))
        q = lambda t, r, z: (math.cos(t) * r, math.sin(t) * r, z)
        for k in range(2):
            a, b = t0 + (t1 - t0) * k / 2, t0 + (t1 - t0) * (k + 1) / 2
            K.loft(g, 'armor', [[q(a, 7.6, .5), q(b, 7.6, .5), q(b, 7.6, 1.42), q(a, 7.6, 1.42)],
                                [q(a, 7.98, .5), q(b, 7.98, .5), q(b, 7.82, 1.42), q(a, 7.82, 1.42)]])
        t = 2 * math.pi * i / 24
        R = Matrix.Rotation(t, 3, 'Z')
        K.box(g, 'dark', R @ V((8.25, 0, .82)), (.7, .22, .75), R, taper=(.35, 1))
        K.bolt(g, R @ V((8.5, .32, .54)), (0, 0, 1), .08, .08)
        K.bolt(g, R @ V((8.5, -.32, .54)), (0, 0, 1), .08, .08)
    # slewing ring: bearing + gear teeth
    K.tube(g, 'steel', (0, 0, 1.5), (0, 0, 1.78), 7.55, 6.6, 96)
    for i in range(120):
        R = Matrix.Rotation(2 * math.pi * i / 120, 3, 'Z')
        K.box(g, 'dark', R @ V((7.33, 0, 1.92)), (.26, .17, .3), R, fine=True)
    K.cyl(g, 'dark', (0, 0, 1.7), (0, 0, 2.12), 7.2, None, 96)
    # corner fittings: power couplers, tie-downs
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = V((sx * 7.0, sy * 7.0, .55))
            K.box(g, 'armor2', p + V((0, 0, .3)), (1.5, 1.1, .6), Matrix.Rotation(math.pi / 4 * sx * sy, 3, 'Z'), taper=(.85, .8))
            K.cyl(g, 'steel', p + V((0, 0, .55)), p + V((0, 0, .75)), .3, None, 20)
            K.pipe(g, 'rubber', [p + V((0, 0, .7)), p + V((0, 0, 1.05)), p * .87 + V((0, 0, .5)), p * .77 + V((0, 0, .4))], .12)
    for x in (-9.3, 9.3):
        K.box(g, 'hazard', (x, 0, .57), (.7, 9, .06), fine=True)
    for y in (-9.3, 9.3):
        K.box(g, 'hazard', (0, y, .57), (9, .7, .06), fine=True)
    for i in range(8):
        t = math.pi / 8 + i * math.pi / 4
        p = V((math.cos(t) * 9.0, math.sin(t) * 9.0, .5))
        K.cyl(g, 'dark', p, p + V((0, 0, .22)), .13, .1, 12, True)
        K.cyl(g, 'lamp', p + V((0, 0, .22)), p + V((0, 0, .3)), .08, None, 12, True)


# ------------------------------------------------------------------ gun house
def ring(x, half, kx=1.0, kz=1.0, z0=2.6):
    """Mirror half profile (y,z) into a closed ring at x."""
    h = [(x, y * kx, z0 + (z - z0) * kz) for y, z in half]
    return h + [(x, -y, z) for _, y, z in reversed(h)]


def skin(K, g, rings, inside, skipj=(), **kw):
    n = len(rings[0])
    for i in range(len(rings) - 1):
        for j in range(n):
            if j in skipj:
                continue
            k = (j + 1) % n
            K.plates(g, (rings[i][j], rings[i + 1][j], rings[i + 1][k], rings[i][k]), inside, **kw)


def house(K):
    g = 'House'
    # turntable
    K.cyl(g, 'dark', (0, 0, 2.15), (0, 0, 2.3), 7.5, None, 96)
    K.cyl(g, 'armor2', (0, 0, 2.3), (0, 0, 2.62), 7.7, 7.55, 96)
    for i in range(36):
        t = 2 * math.pi * i / 36
        K.bolt(g, (math.cos(t) * 7.3, math.sin(t) * 7.3, 2.62), (0, 0, 1), .09, .07)

    # --- rear casemate
    half = [(5.9, 2.7), (6.9, 4.1), (6.9, 5.7), (5.2, 7.3)]
    R = [ring(-9.2, half, .84, .80), ring(-7.4, half), ring(-1.2, half)]
    K.loft(g, 'hull', R)
    mid = (-4, 0, 5)
    n = len(R[0])
    # sides: lower, main belt, shoulder (0,1,2 / mirrored 4,5,6), roof = 3
    for i in range(2):
        for j in (0, 1, 2, 4, 5, 6):
            q = (R[i][j], R[i + 1][j], R[i + 1][j + 1], R[i][j + 1])
            big = i == 1 and j in (1, 5)
            K.plates(g, q, mid, 'armor', .2 if big else .16, .07, (1.7, 3.6),
                     skip=0 if big or i == 0 else .22, extras=.0 if big else .3, alt=('armor2', .12),
                     cells=[(0, 0, .34, 1), (.34, 0, 1, 1)] if big else None)
    a, b = R[0], R[1]
    K.plates(g, (a[3], b[3], b[4], a[4]), mid, 'armor', .16, size=(1.8, 4), extras=.2)
    # underside rear
    K.box(g, 'dark', (-5, 0, 2.62), (7, 10, .2))

    rear(K, g, R[0])
    roof(K, g)

    # --- front cheeks (outboard of the guns)
    for s in (1, -1):
        o = [(4.55, 2.7), (5.9, 2.7), (6.9, 4.1), (6.9, 5.7), (5.2, 7.3), (4.55, 7.3)]
        f = [(4.55, 2.7), (5.7, 2.7), (6.45, 3.7), (6.45, 4.5), (5.2, 5.5), (4.55, 5.5)]
        e = [(4.55, 2.85), (5.1, 2.85), (5.45, 3.3), (5.45, 3.6), (5.0, 4.0), (4.55, 4.0)]
        rs = [[(x, y * s, z) for y, z in p] for x, p in ((-1.2, o), (4.6, f), (6.4, e))]
        K.loft(g, 'hull', rs)
        c = (1.5, 5.4 * s, 4.4)
        for i in range(2):
            for j in range(1, 5):
                q = (rs[i][j], rs[i + 1][j], rs[i + 1][j + 1], rs[i][j + 1])
                main = i == 0 and j == 2
                K.plates(g, q, c, 'armor', .24 if i == 0 else .2, .07, (1.7, 3.6), bolts=.5,
                         extras=0 if main else .2, cells=[(0, 0, .62, 1), (.62, 0, 1, 1)] if main else None)
        # nose face, orange sector flash
        r = rs[2]
        K.loft(g, 'accent', [[V(p) + V((-.02, 0, 0)) for p in r], [V(p) + V((.12, 0, 0)) for p in r]])
        # inner liner of the gun slot
        for k in range(5):
            x = -.6 + k * 1.15
            K.box(g, 'dark', (x, 4.54 * s, 4.1), (.18, .12, 2.4))
        # trunnion bearing housing on the outer cheek
        K.cyl(g, 'steel', (PIVOT.x, 4.3 * s, PIVOT.z), (PIVOT.x, 7.12 * s, PIVOT.z), .8, None, 40)
        K.tube(g, 'dark', (PIVOT.x, 6.8 * s, PIVOT.z), (PIVOT.x, 7.3 * s, PIVOT.z), 1.12, .72, 40)
        K.cyl(g, 'accent', (PIVOT.x, 7.0 * s, PIVOT.z), (PIVOT.x, 7.22 * s, PIVOT.z), .42, .36, 24)
        for i in range(10):
            t = 2 * math.pi * i / 10
            K.bolt(g, (PIVOT.x + math.cos(t) * .92, 7.3 * s, PIVOT.z + math.sin(t) * .92), (0, s, 0), .07, .05)
        # access: door at casemate side, ladder and handrail
        side_access(K, g, s)

    # --- centre spine between the guns
    w = 1.1
    prof = [(-1.2, 7.2), (1.6, 6.9), (4.9, 5.3), (6.0, 3.9)]
    rs = [[(x, -w, 2.7), (x, w, 2.7), (x, w, z), (x, -w, z)] for x, z in prof]
    K.loft(g, 'hull', rs)
    for i in range(3):
        K.plates(g, (rs[i][3], rs[i + 1][3], rs[i + 1][2], rs[i][2]), (2, 0, 3), 'armor', .2, size=(1.9, 3.2), bolts=1, extras=.0)
    K.loft(g, 'accent', [[V(p) + V((-.02, 0, 0)) for p in rs[3]], [V(p) + V((.12, 0, 0)) for p in rs[3]]])
    K.cyl(g, 'steel', (PIVOT.x, -1.35, PIVOT.z), (PIVOT.x, 1.35, PIVOT.z), .8, None, 40)
    # coaxial sensor in spine face
    K.box(g, 'dark', (5.72, 0, 4.75), (.9, 1.3, .8), Matrix.Rotation(math.radians(10), 3, 'Y'))
    K.cyl(g, 'steel', (6.0, 0, 4.7), (6.3, 0, 4.65), .32, .36, 28)
    K.cyl(g, 'glass', (6.25, 0, 4.66), (6.32, 0, 4.65), .3, None, 28)
    # gun-well floor
    for s in (1, -1):
        K.box(g, 'dark', (2.2, 2.82 * s, 2.72), (6.8, 3.3, .2))
        K.box(g, 'hazard', (5.35, 2.82 * s, 2.84), (.45, 3.2, .05), fine=True)


def side_access(K, g, s):
    # two capacitor drums in the lower flank, forward of the rear quarter
    for x in (-6.4, -5.1):
        c = V((x, 6.65 * s, 3.25))
        K.cyl(g, 'dark', c + V((-.55, 0, 0)), c + V((.55, 0, 0)), .5, None, 28)
        for k in (-.4, 0, .4):
            K.tube(g, 'steel', c + V((k - .05, 0, 0)), c + V((k + .05, 0, 0)), .55, .45, 28)
        K.pipe(g, 'copper', [c + V((.3, 0, .45)), c + V((.3, .1 * s, .8)), c + V((.3, -.25 * s, 1.0))], .06)
    # personnel door (2 m) in the main belt
    y = 6.9 * s + .2 * s
    K.box(g, 'dark', (-6.3, y, 4.9), (1.15, .16, 1.5))
    K.box(g, 'accent', (-6.3, y + .08 * s, 4.9), (.92, .1, 1.28))
    K.box(g, 'glass', (-6.3, y + .15 * s, 5.2), (.4, .05, .22), fine=True)
    K.tube(g, 'steel', (-6.3, y + .12 * s, 4.7), (-6.3, y + .2 * s, 4.7), .17, .12, 20, True)
    K.box(g, 'lamp', (-6.3, y + .14 * s, 5.78), (.55, .12, .07), fine=True)
    # grated walkway with rail
    K.box(g, 'dark', (-4.6, 7.55 * s, 4.05), (5.4, .95, .08))
    for i in range(18):
        K.box(g, 'steel', (-7.15 + i * .3, 7.55 * s, 4.1), (.05, .95, .05), fine=True)
    for x in (-7.0, -5.3, -3.6, -2.1):
        K.box(g, 'dark', (x, 7.4 * s, 3.8), (.12, 1.1, .4), taper=(1, .5))
    K.rail(g, [(-7.25, 7.05 * s, 4.1), (-7.25, 8.0 * s, 4.1), (-2.5, 8.0 * s, 4.1)])
    # ladder over the shoulder to the roof
    K.ladder(g, (-2.35, 7.1 * s, 5.0), (-2.35, 7.1 * s, 5.8), (1, 0, 0), (0, s, 0))
    K.ladder(g, (-2.35, 7.02 * s, 5.78), (-2.35, 5.35 * s, 7.36), (1, 0, 0), (0, .68 * s, .73))
    # belt lamps
    K.box(g, 'dark', (-1.75, 7.17 * s, 4.75), (.3, .2, .3))
    K.box(g, 'red' if s > 0 else 'lamp', (-1.75, 7.29 * s, 4.75), (.18, .05, .18), fine=True)


def rear(K, g, r):
    """Back face: radiator grille, bus-bar couplers, conduits."""
    x = r[0][0]
    K.box(g, 'armor2', (x - .1, 0, 4.55), (.3, 8.9, 2.9))
    for s in (1, -1):
        K.box(g, 'dark', (x - .3, 2.35 * s, 4.55), (.3, 3.7, 2.4))
        for i in range(13):
            K.box(g, 'steel', (x - .5, 2.35 * s, 3.5 + i * .175), (.42, 3.45, .05), Matrix.Rotation(math.radians(22), 3, 'Y'), fine=True)
        for k in (-1, 0, 1):
            K.box(g, 'armor', (x - .52, 2.35 * s + k * 1.75, 4.55), (.5, .16, 2.55))
    K.box(g, 'armor', (x - .35, 0, 4.55), (.6, .9, 2.7))
    for z in (3.8, 4.55, 5.3):
        K.cyl(g, 'copper', (x - .6, 0, z), (x - .95, 0, z), .24, None, 24)
        K.tube(g, 'dark', (x - .6, 0, z), (x - .8, 0, z), .34, .22, 24)
    for i, y in enumerate((-.6, -.2, .2, .6)):
        K.pipe(g, 'rubber', [(x - .2, y * 1.2, 3.3), (x - .75, y * 1.2, 3.2), (x - .75, y * 1.4, 2.75), (x + 1.6, y * 2.2, 2.45)], .11)
    K.box(g, 'hazard', (x - .3, 0, 6.08), (.18, 8.2, .22), fine=True)


def roof(K, g):
    z = 7.3
    # heat-sink fins, two banks
    for s in (1, -1):
        K.box(g, 'armor2', (-5.3, 3.1 * s, z + .1), (3.9, 2.9, .26))
        for i in range(17):
            K.box(g, 'dark', (-7.0 + i * .212, 3.1 * s, z + .52), (.06, 2.6, .62), fine=True)
        for k in (-1, 1):
            K.box(g, 'armor', (-5.3, (3.1 + k * 1.38) * s, z + .42), (3.9, .14, .85))
    # roof plates forward of fins
    c = (-4, 0, 4)
    K.plates(g, ((-3.2, -5.1, z), (-1.25, -5.1, z), (-1.25, 5.1, z), (-3.2, 5.1, z)), c, 'armor', .18, size=(1.7, 3.0), bolts=.8, extras=.6)
    K.plates(g, ((-7.35, -1.55, z), (-3.2, -1.55, z), (-3.2, 1.55, z), (-7.35, 1.55, z)), c, 'armor', .16, size=(1.6, 3.0), extras=.0)
    # rangefinder: pedestal, wide optical bar
    K.cyl(g, 'dark', (-4.6, 0, z + .1), (-4.6, 0, z + .7), .95, .8, 40)
    K.cyl(g, 'steel', (-4.6, 0, z + .7), (-4.6, 0, z + .85), .86, None, 40)
    K.loft(g, 'armor', [[(-5.5, y, z + a) for y, a in ((-1.1, .85), (1.1, .85), (1.1, 1.75), (-1.1, 1.75))],
                        [(-4.0, y, z + a) for y, a in ((-1.2, .85), (1.2, .85), (1.2, 2.05), (-1.2, 2.05))],
                        [(-3.45, y, z + a) for y, a in ((-1.05, .95), (1.05, .95), (1.05, 1.75), (-1.05, 1.75))]])
    for y, r in ((-.55, .36), (.35, .24), (.8, .13)):
        K.cyl(g, 'dark', (-3.6, y, z + 1.36), (-3.2, y, z + 1.36), r + .07, r + .04, 28)
        K.cyl(g, 'glass', (-3.3, y, z + 1.36), (-3.18, y, z + 1.36), r - .02, r * .8, 28)
    K.box(g, 'accent', (-4.6, 0, z + 1.98), (1.0, 1.5, .1), Matrix.Rotation(math.radians(-11), 3, 'Y'))
    # masts
    for y, h, r in ((-1.25, 3.4, .045), (1.25, 2.5, .035)):
        K.cyl(g, 'dark', (-6.6, y, z), (-6.6, y, z + .5), .16, .1, 16)
        K.cyl(g, 'steel', (-6.6, y, z + .4), (-6.6, y, z + h), r, r * .5, 10, True)
    K.cyl(g, 'red', (-6.6, -1.25, z + 3.4), (-6.6, -1.25, z + 3.52), .07, None, 12, True)
    # conduits from casemate to gun wells
    for s in (1, -1):
        for i in range(3):
            y = (2.15 + i * .42) * s
            K.pipe(g, ('rubber', 'copper', 'rubber')[i],
                   [(-3.6, y, z + .35), (-2.4, y, z + .42), (-1.3, y, z + .38), (-1.05, y, z - .1), (-1.05, y, z - 1.0)], .09, bend=.4)
            for x in (-2.7, -1.6):
                K.box(g, 'dark', (x, y, z + .3), (.12, .32, .3))
        K.rail(g, [(-7.2, 4.95 * s, z + .1), (-3.1, 4.95 * s, z + .15)])


# --------------------------------------------------------- one gun, at trunnion
def octring(x, hy, hz, c):
    return [(x, hy, -hz + c), (x, hy, hz - c), (x, hy - c, hz), (x, -hy + c, hz),
            (x, -hy, hz - c), (x, -hy, -hz + c), (x, -hy + c, -hz), (x, hy - c, -hz)]


def octframe(K, g, mat, x0, x1, hy, hz, c, t):
    """Octagonal clamp with an open centre."""
    o0, o1 = octring(x0, hy, hz, c), octring(x1, hy, hz, c)
    ci = max(.05, c - t * .4)
    i0, i1 = octring(x0, hy - t, hz - t, ci), octring(x1, hy - t, hz - t, ci)
    pts = o0 + o1 + i1 + i0
    fs = [(r * 8 + j, r * 8 + (j + 1) % 8, ((r + 1) % 4) * 8 + (j + 1) % 8, ((r + 1) % 4) * 8 + j) for r in range(4) for j in range(8)]
    K._faces(K.bm(g, mat, False), pts, fs)


def gun(K):
    g = 'Gun'
    # breech / cradle
    K.loft(g, 'hull', [octring(-1.55, 1.05, .95, .3), octring(-1.2, 1.2, 1.15, .3), octring(3.0, 1.2, 1.15, .3)])
    K.cyl(g, 'steel', (0, -1.62, 0), (0, 1.62, 0), .62, None, 36)
    for s in (1, -1):
        K.cyl(g, 'dark', (0, 1.15 * s, 0), (0, 1.42 * s, 0), .95, None, 40)
        for x in (1.35, 2.0, 2.65):
            K.box(g, 'armor2', (x, 1.24 * s, 0), (.42, .18, 1.5))
    # capacitor stack on the breech top
    for i in range(4):
        x = -.75 + i * .80
        K.cyl(g, 'dark', (x, -.72, 1.32), (x, .72, 1.32), .33, None, 24)
        for y in (-.55, 0, .55):
            K.tube(g, 'copper', (x, y - .06, 1.32), (x, y + .06, 1.32), .36, .28, 24)
    # mantlet: heavy faceted shroud that seals the slot
    A = [octring(2.3, 1.36, 1.42, .42), octring(3.2, 1.42, 1.5, .45), octring(6.4, 1.12, 1.16, .36), octring(7.2, .92, .96, .3)]
    K.loft(g, 'hull', A)
    skin(K, g, A[:3], (4, 0, 0), mat='armor', t=.14, gap=.06, size=(1.5, 3.6), bolts=.5, extras=0, cut=.15)
    skin(K, g, A[2:], (6.5, 0, 0), mat='armor2', t=.1, gap=.05, size=(1, 3), bolts=0, extras=0, cut=0)
    # recoil cylinders over/under the barrel root
    for y in (-.5, .5):
        K.cyl(g, 'dark', (5.8, y, 1.2), (8.6, y, 1.14), .24, None, 24)
        K.tube(g, 'steel', (8.35, y, 1.14), (8.62, y, 1.14), .29, .17, 24)
        K.cyl(g, 'steel', (8.6, y, 1.14), (11.2, y, 1.1), .13, None, 20)
        K.box(g, 'dark', (11.2, y, 1.02), (.4, .4, .42))

    # conductor rails (bore stays open between them)
    L0, L1 = 6.5, 24.6
    for s in (1, -1):
        K.box(g, 'copper', ((L0 + L1) / 2, 0, .30 * s), (L1 - L0, .46, .14))
        K.loft(g, 'dark', [[(x, -w, .36 * s), (x, w, .36 * s), (x, w * .72, h * s), (x, -w * .72, h * s)]
                           for x, w, h in ((L0, .52, .92), (13, .50, .86), (L1, .42, .66))])
        # armour caps on the rail backs, broken by clamps
        for i in range(7):
            x0, x1 = 8.55 + i * 2.2, 10.25 + i * 2.2
            h = .90 - i * .032
            if x0 > 11 or s < 0:
                K.box(g, 'armor' if i != 5 else 'accent', ((x0 + x1) / 2, 0, (h + .06) * s), (x1 - x0, .70, .16))
            # side insulators, slot visible along the bore
            for q in (1, -1):
                K.box(g, 'armor2', ((x0 + x1) / 2, .50 * q, .40 * s), (x1 - x0, .12, .54))
                for k in range(5):
                    K.box(g, 'steel', (x0 + .2 + k * .33, .575 * q, .42 * s), (.07, .06, .36), fine=True)
    # clamps
    for i in range(8):
        x = 7.75 + i * 2.2 + (.15 if i else 0)
        k = 1 - i * .028
        octframe(K, g, 'armor' if i % 2 else 'armor2', x, x + .5, .92 * k, 1.12 * k, .34, .24)
        octframe(K, g, 'steel', x + .12, x + .38, .97 * k, 1.17 * k, .36, .2)
        for sy in (1, -1):
            for sz in (1, -1):
                K.bolt(g, (x + .25, .97 * k * sy, .45 * sz), (0, sy, 0), .075, .07)
    # coolant lines, clipped to the clamps
    for s in (1, -1):
        for j, (z, r, m) in enumerate(((-.72, .085, 'steel'), (-.92, .06, 'copper'))):
            K.pipe(g, m, [(5.6, .95 * s, z - .1), (7.2, 1.03 * s, z), (20.6, .94 * s, z * .92), (21.5, .90 * s, z * .8), (21.75, .45 * s, -.5)], r)
    # power cable loops from cradle into first clamp
    for s in (1, -1):
        K.pipe(g, 'rubber', [(1.2, .9 * s, 1.1), (1.2, .95 * s, 1.75), (3.4, .9 * s, 1.95), (6.6, .72 * s, 1.55), (7.9, .55 * s, 1.0)], .1, bend=.8)
    # muzzle: collar + split prongs
    octframe(K, g, 'dark', 23.7, 24.7, .84, 1.0, .3, .3)
    octframe(K, g, 'accent', 23.95, 24.2, .88, 1.04, .31, .2)
    for s in (1, -1):
        K.loft(g, 'dark', [[(x, -w, a * s), (x, w, a * s), (x, w * .7, b * s), (x, -w * .7, b * s)]
                           for x, w, a, b in ((24.6, .62, .30, .92), (25.9, .56, .32, .84), (26.5, .34, .40, .62))])
        K.box(g, 'copper', (25.3, 0, .28 * s), (1.5, .4, .08))
        for x in (24.95, 25.3, 25.65):
            for q in (1, -1):
                K.box(g, 'hull', (x, .56 * q, .6 * s), (.14, .12, .34), fine=True)
    K.box(g, 'red', (24.2, 0, 1.08), (.14, .2, .1), fine=True)


# ------------------------------------------------------------------- markings
def text(coll, mats, name, body, size, loc, rot, parent, mat='white'):
    c = bpy.data.curves.new(name, 'FONT')
    c.body, c.size = body, size
    c.align_x = c.align_y = 'CENTER'
    c.space_character = 1.08
    c.offset = size * .012
    o = bpy.data.objects.new(name, c)
    me = bpy.data.meshes.new_from_object(o)
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(c)
    me.materials.clear()
    me.materials.append(mats[mat])
    o = bpy.data.objects.new(name, me)
    o.location, o.rotation_euler, o.parent = loc, rot, parent
    coll.objects.link(o)


def markings(coll, mats, yaw):
    h = math.pi / 2
    for s, n in ((1, 'L'), (-1, 'R')):
        rot = (h, 0, 0) if s < 0 else (h, 0, math.pi)
        text(coll, mats, f'TUR_Mark_No_{n}', '03', 1.35, (-3.35, (6.9 + .262) * s, 5.0 - 2.2), rot, yaw)
        text(coll, mats, f'TUR_Mark_Warn_{n}', 'RAILGUN  MK IV\nKEEP CLEAR\nOF TRAVERSE', .13,
             (-4.95, (6.9 + .262) * s, 5.35 - 2.2), rot, yaw)


if __name__ in ('__main__', 'ship_turret'):
    build()
