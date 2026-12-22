"""300 m cruiser silhouettes (blockout + large plating). +X = thrust direction / bow.
Every form follows a space-combat rule: axial spinal gun, radial turrets, edge-on radiators,
RCS at the extremities, no bridge, no deck."""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import kit
import turret

rad = math.radians


def materials():
    M = kit.make_materials()
    p, c = kit.painted, kit.rgb
    M.update({
        'armor': p('CRU_Armor', c(.165, .185, .19), .28, s=5),
        'armor2': p('CRU_ArmorDark', c(.07, .08, .087), .25, s=5),
        'accent': p('CRU_Accent', c(.50, .115, .025), .12, s=5),
        'hull': p('CRU_Substructure', c(.03, .032, .035), .2, .62, wear=.4, s=5),
        'white': p('CRU_Tank', c(.42, .41, .38), .08, wear=.8, s=5),
        'rad0': kit.emissive('CRU_RadHot', c(1, .10, .012), .95),
        'rad1': kit.emissive('CRU_RadWarm', c(.8, .07, .012), .55),
        'rad2': kit.emissive('CRU_RadCool', c(.4, .03, .01), .22),
        'drive': kit.emissive('CRU_Drive', c(.35, .62, 1), 30),
    })
    return M


# ------------------------------------------------------------------- helpers
def section(angs, dists):
    """Polygon (y,z) bounded by half-planes at `angs` (deg) and `dists`."""
    out = []
    n = len(angs)
    for i in range(n):
        a, b = rad(angs[i]), rad(angs[(i + 1) % n])
        d, e = dists[i], dists[(i + 1) % n]
        det = math.sin(b - a)
        out.append(((d * math.sin(b) - e * math.sin(a)) / det, (e * math.cos(a) - d * math.cos(b)) / det))
    return out


def hull(K, g, angs, st, mat='armor', size=(7, 20), t=.55, gap=.35, skip=0., alt=('armor2', .16), cut=.3, bare=()):
    """st = [(x, dists)]; plates on every side, faces in `bare` left as substructure."""
    R = [[V((x, y, z)) for y, z in section(angs, d)] for x, d in st]
    K.loft(g, 'hull', R)
    n = len(angs)
    for i in range(len(R) - 1):
        c = ((st[i][0] + st[i + 1][0]) / 2, 0, 0)
        for j in range(n):
            if (j + 1) % n in bare:
                continue
            k = (j + 1) % n
            q = (R[i][j], R[i + 1][j], R[i + 1][k], R[i][k])
            if min((q[1] - q[0]).length, (q[2] - q[1]).length) < .8:
                continue
            K.plates(g, q, c, mat, t, gap, size, skip=skip, bolts=0, extras=0, cut=cut, alt=alt)


def block(x0, x1, d, c=2.5, k=.9):
    """Section with chamfered ends."""
    e = [v * k for v in d]
    return [(x0, e), (x0 + c, d), (x1 - c, d), (x1, e)]


def face(ang, d, x, t=0., h=0.):
    a = rad(ang)
    return V((x, (d + h) * math.cos(a) - t * math.sin(a), (d + h) * math.sin(a) + t * math.cos(a)))


def frot(ang):
    return Matrix.Rotation(rad(ang - 90), 3, 'X')


def fbox(K, g, mat, ang, d, x, t, h, s, **kw):
    K.box(g, mat, face(ang, d, x, t, h), s, frot(ang), **kw)


def mount(coll, root, name, ang, d, x, yaw=0):
    o = bpy.data.objects.new(name, None)
    o.instance_type = 'COLLECTION'
    o.instance_collection = bpy.data.collections['SHIP_Turret']
    o.empty_display_size = 6
    o.parent = root
    o.location = face(ang, d, x, 0, .55)
    o.rotation_euler = (frot(ang) @ Matrix.Rotation(rad(yaw), 3, 'Z')).to_euler()
    coll.objects.link(o)


def circ(x, y, z, r, n=48):
    return [V((x, y + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n))) for i in range(n)]


def nozzle(K, g, x, y, z, r, L):
    """Magnetic/regenerative bell pointing -X."""
    prof = [(t / 9, .30 + .70 * math.sqrt(t / 9)) for t in range(10)]
    outer = [circ(x - L * t, y, z, r * k) for t, k in prof]
    inner = [circ(x - L * t, y, z, r * k - .35) for t, k in reversed(prof)]
    K.loft(g, 'dark', outer + inner, caps=False)
    K.cyl(g, 'drive', (x - L * .06, y, z), (x - L * .05, y, z), r * .36, None, 32)
    for i, (t, k) in enumerate(prof[1:]):
        X = x - L * t
        K.tube(g, 'copper' if i in (1, 2) else 'steel', (X + .35, y, z), (X - .35, y, z), r * k + .45, r * k - .2, 48)
    for i in range(16):           # hoop-to-hoop stiffeners
        a = 2 * math.pi * i / 16
        pts = [V((x - L * t, y + (r * k + .3) * math.cos(a), z + (r * k + .3) * math.sin(a))) for t, k in prof[1:]]
        K.pipe(g, 'dark', pts, .28, 6, .1)
    K.cyl(g, 'armor2', (x + r * .5, y, z), (x, y, z), r * .62, r * .42, 32)
    K.tube(g, 'steel', (x + r * .2, y, z), (x - .2, y, z), r * .72, r * .4, 32)


def radiator(K, g, ang, r0, r1, x0, x1, sweep=0., n=5, taper=1.0):
    """Panel wing in a plane containing the long axis: edge-on to the bow."""
    P = lambda x, r, h=0.: face(ang, r, x, h)
    mid = (x0 + x1) / 2

    def X(x, r):
        f = (r - r0) / (r1 - r0)
        return mid + (x - mid) * (1 - (1 - taper) * f) - sweep * f
    bays = 4
    for i in range(n):
        a, b = r0 + (r1 - r0) * i / n + .35, r0 + (r1 - r0) * (i + 1) / n - .35
        m = ('rad0', 'rad1', 'rad1', 'rad2', 'rad2', 'rad2')[min(5, int(i * 6 / n))]
        for j in range(bays):
            u, v = x0 + (x1 - x0) * j / bays + .6, x0 + (x1 - x0) * (j + 1) / bays - .6
            q = [(X(u, a), a), (X(v, a), a), (X(v, b), b), (X(u, b), b)]
            K.loft(g, 'dark', [[P(x, r, -.28) for x, r in q], [P(x, r, .28) for x, r in q]])
            for s in (1, -1):    # glowing strips between coolant ribs
                for k in range(6):
                    e, f = u + (v - u) * (k + .12) / 6, u + (v - u) * (k + .88) / 6
                    w = [(X(e, a + .3), a + .3), (X(f, a + .3), a + .3), (X(f, b - .3), b - .3), (X(e, b - .3), b - .3)]
                    K.loft(g, m, [[P(x, r, .2 * s) for x, r in w], [P(x, r, .36 * s) for x, r in w]], True)
    for j in range(bays + 1):
        x = x0 + (x1 - x0) * j / bays
        edge = j in (0, bays)
        K.cyl(g, 'armor' if edge else 'dark', P(X(x, r0 - 2), r0 - 2), P(X(x, r1), r1), .95 if edge else .5, .6 if edge else .35, 10)
    K.cyl(g, 'armor2', P(X(x0, r1), r1), P(X(x1, r1), r1), .6, None, 10)
    K.cyl(g, 'steel', P(x0 - 1, r0 - .6), P(x1 + 1, r0 - .6), 1.1, None, 16)
    for x in (x0 + 3, mid, x1 - 3):   # folding hinges
        K.cyl(g, 'dark', P(x - 2, r0 - .6), P(x + 2, r0 - .6), 1.9, None, 20)


def truss(K, g, x0, x1, w, bays, r=.7):
    c = [(w, w), (-w, w), (-w, -w), (w, -w)]
    dx = (x1 - x0) / bays
    for y, z in c:
        K.cyl(g, 'armor2', (x0, y, z), (x1, y, z), r, None, 10)
    for i in range(bays + 1):
        x = x0 + dx * i
        for k in range(4):
            a, b = c[k], c[(k + 1) % 4]
            K.cyl(g, 'dark', (x, *a), (x, *b), r * .65, None, 8)
            if i < bays:
                p, q = (a, b) if i % 2 else (b, a)
                K.cyl(g, 'dark', (x, *p), (x + dx, *q), r * .45, None, 8)


def tank(K, g, x0, x1, y, z, r, mat='white'):
    rs = []
    for i in range(1, 8):
        a = math.pi / 2 * i / 7
        rs.append((x0 + r * .7 * (1 - math.cos(a)), r * math.sin(a)))
    rs = [(x0, r * .06)] + rs
    rs += [(x0 + x1 - x, q) for x, q in reversed(rs)]
    K.loft(g, mat, [circ(x, y, z, q, 40) for x, q in rs])
    for x in (x0 + r * .75, (x0 + x1) / 2, x1 - r * .75):
        K.tube(g, 'dark', (x - .6, y, z), (x + .6, y, z), r + .35, r - .3, 40)


def rcs(K, g, ang, d, x, s=1.):
    fbox(K, g, 'armor2', ang, d, x, 0, 1.2 * s, (6 * s, 5 * s, 2.6 * s), taper=(.75, .7))
    c = face(ang, d, x, 0, 1.6 * s)
    T = (face(ang, d, x, 1) - face(ang, d, x, 0)).normalized()
    for n in (V((1, 0, 0)), V((-1, 0, 0)), T, -T):
        for o in (-1, 1):
            q = c + (T if abs(n.x) > .5 else V((1, 0, 0))) * o * 1.05 * s + n * 1.9 * s
            K.cyl(g, 'dark', q, q + n * 2.1 * s, .35 * s, .85 * s, 16)


def ciws(K, g, ang, d, x, t=0.):
    n = (face(ang, d, x, 0, 1) - face(ang, d, x)).normalized()
    p = face(ang, d, x, t, .4)
    K.cyl(g, 'dark', p, p + n * .9, 2.1, 1.9, 24)
    K.box(g, 'armor', p + n * 1.9, (3, 2.6, 2.1), frot(ang), taper=(.7, .8))
    for o in (-.35, .35):
        q = p + n * 2.0 + (face(ang, d, x, 1) - face(ang, d, x)) * o
        K.cyl(g, 'steel', q, q + V((4.6, 0, 0)) + n * .4, .16, None, 8)


def vls(K, g, ang, d, x, nx, nt, s=3.4):
    fbox(K, g, 'armor2', ang, d, x, 0, .5, (nx * s + 1.4, nt * s + 1.4, 1.2))
    for i in range(nx):
        for j in range(nt):
            a, b = x + (i - (nx - 1) / 2) * s, (j - (nt - 1) / 2) * s
            fbox(K, g, 'armor', ang, d, a, b, 1.2, (s * .82, s * .82, .45))
            fbox(K, g, 'accent', ang, d, a + s * .28, b, 1.44, (.35, s * .5, .08), fine=True)


def ports(K, g, ang, d, x0, x1, ts, step=3.2, keep=.6):
    """Tiny lights. Rings across the axis = decks stacked along thrust."""
    x = x0
    while x < x1:
        for t in ts:
            if K.rng.random() < keep:
                fbox(K, g, 'lamp', ang, d, x, t, .62, (.38, .8, .12), fine=True)
        x += step


def spinal(K, g, x0, x1, r):
    """Axial main gun muzzle."""
    for s in (1, -1):
        K.box(g, 'copper', ((x0 + x1) / 2, 0, s * r * .36), (x1 - x0, r * .5, r * .16))
        K.loft(g, 'dark', [[(x, -w, r * .44 * s), (x, w, r * .44 * s), (x, w * .7, h * s), (x, -w * .7, h * s)]
                           for x, w, h in ((x0, r * .62, r * .98), (x1 - 3, r * .56, r * .86), (x1, r * .4, r * .7))])
    n = max(3, int((x1 - x0) / 5.5))
    for i in range(n):
        x = x0 + (x1 - x0 - 5) * i / (n - 1)
        turret.octframe(K, g, 'accent' if i == n - 1 else 'armor', x, x + 1.7, r * 1.04, r * 1.22, r * .4, r * .25)


def sensors(K, g, ang, d, x, h=9):
    a, b = face(ang, d, x), face(ang, d, x, 0, h)
    K.cyl(g, 'dark', a, b, .5, .22, 10)
    for k in (.55, .8):
        c = a.lerp(b, k)
        K.box(g, 'armor2', c, (2.4, 2.0, .5), frot(ang))
    K.cyl(g, 'red', b, b + (b - a).normalized() * .4, .28, None, 8, True)
    c = face(ang, d, x - 5, 0, 2.2)
    K.cyl(g, 'dark', face(ang, d, x - 5), c, .5, None, 10)
    K.cyl(g, 'white', c, c + (b - a).normalized() * .9 + V((.5, 0, 0)), .5, 2.1, 28)


def ringframe(K, g, x, r, w=1.6, mat='dark'):
    K.tube(g, mat, (x - w / 2, 0, 0), (x + w / 2, 0, 0), r, r - 2.2, 48)


# ------------------------------------------------------------------ A: LANCE
def lance(K, coll, root):
    """Spinal gun with a ship built round it. 3-fold symmetry: no blind side, minimum bow profile."""
    g = 'S'
    A = [30, 90, 150, 210, 270, 330]            # wide faces at 90/210/330
    D = lambda k, w=1.: [21 * k * w, 18 * k] * 3
    W, N = (90, 210, 330), (30, 150, 270)
    spinal(K, g, 112, 150, 5.2)
    hull(K, g, A, [(124, D(.36)), (118, D(.44)), (92, D(.74)), (68, D(1.02)), (64, D(.94))], t=.9, size=(9, 26), cut=.15, alt=('armor2', .08))
    for a in N:                                  # prow keels protect the RCS behind them
        K.loft(g, 'accent', [[face(a, d, x, t, h) for t, h in ((-w, 0), (w, 0), (w * .5, 2.2), (-w * .5, 2.2))]
                             for x, d, w in ((112, 21 * .51, 1.0), (92, 21 * .74, 1.6), (69, 21.2, 2.2))])
        rcs(K, g, a, 20.6, 58)
    ringframe(K, g, 62.5, 16.5)
    hull(K, g, A, block(4, 61, D(1)), skip=.12)
    for a in W:
        fbox(K, g, 'armor2', a, 18, 34, 0, .3, (26, 23, 1.2))
        mount(coll, root, f'LAN_Turret_F{a}', a, 18.4, 34)
        ports(K, g, a, 18, 8, 20, (-11, -8, 8, 11))
    for a in N:
        ciws(K, g, a, 21, 42)
        ciws(K, g, a, 21, 12)
        ports(K, g, a, 21, 20, 36, (-4, -1.5, 1.5, 4))
    # propellant bay: six tanks caged between two bulkheads, close to the CoM
    K.cyl(g, 'hull', (6, 0, 0), (-46, 0, 0), 7.5, None, 32)
    for i in range(6):
        a = 30 + 60 * i
        p = face(a, 12.6, 0)
        tank(K, g, -42, 2, p.y, p.z, 6.1)
    for x in (-8.5, -20, -31.5):
        hull(K, g, A, [(x - 1.1, D(1.0)), (x + 1.1, D(1.0))], t=.5, size=(3, 30))
    for a in W:                                  # outer armour straps over the tanks
        q = [face(a, 18.6, x, t) for x, t in ((-42, -5.5), (2, -5.5), (2, 5.5), (-42, 5.5))]
        K.loft(g, 'hull', [[p - (face(a, 1, 0) - V((0, 0, 0))) * .8 for p in q], q])
        K.plates(g, q, (-20, 0, 0), 'armor', .6, .35, (8, 16), bolts=0, extras=0)
    # reactor section
    hull(K, g, A, block(-100, -42, D(1.0)), skip=.2)
    for a in W:
        fbox(K, g, 'armor2', a, 18, -72, 0, .3, (26, 23, 1.2))
        mount(coll, root, f'LAN_Turret_A{a}', a, 18.4, -72, 180)
    for a in N:
        radiator(K, g, a, 23.5, 66, -98, -48, sweep=16, taper=.62)
    sensors(K, g, 30, 21, -45)
    # shadow shield + thrust frame
    hull(K, g, A, [(-118, D(.98)), (-112, D(1.16)), (-104, D(1.16)), (-101, D(.96))], mat='armor2', t=.8, size=(6, 24), alt=('armor', .2))
    for a in N:
        rcs(K, g, a, 24.4, -108)
    for a in N:
        p = face(a, 11.6, 0)
        nozzle(K, g, -121, p.y, p.z, 9.6, 27)
    K.cyl(g, 'dark', (-117, 0, 0), (-126, 0, 0), 5, 3, 24)


# ------------------------------------------------------------------ B: SPINE
def spine(K, coll, root):
    """Open truss carrying swappable modules behind a stand-off shield. Shows refit and damage best."""
    g = 'S'
    A = [0, 45, 90, 135, 180, 225, 270, 315]
    D = lambda a, b=None: [a, b or a * 1.12] * 4
    Q, X = (0, 90, 180, 270), (45, 135, 225, 315)
    truss(K, g, -112, 122, 6.2, 26)
    K.cyl(g, 'copper', (120, 0, 0), (-40, 0, 0), 2.6, None, 24)       # spinal barrel visible in the spine
    for x in range(-36, 120, 9):
        K.tube(g, 'dark', (x, 0, 0), (x + 2, 0, 0), 3.7, 2.4, 24)
    # stand-off shield
    spinal(K, g, 128, 150, 4.6)
    hull(K, g, A, [(136, D(7.5)), (131, D(11)), (118, D(21.5)), (110, D(24.5)), (107, D(23))], t=1.0, size=(8, 24), cut=.1, alt=('armor2', .1))
    hull(K, g, A, [(105, D(18)), (103, D(18))], mat='armor2', size=(3, 20))
    for a in X:
        K.cyl(g, 'steel', face(a, 15, 108), face(a, 8, 94), .7, None, 10)
        rcs(K, g, a, 23, 98, .9)
        K.cyl(g, 'armor2', face(a, 8, 97), face(a, 23, 98), 1.1, None, 10)
    # forward weapon module
    hull(K, g, A, block(56, 88, D(20, 22.5)), skip=.12)
    for a in Q:
        fbox(K, g, 'armor2', a, 20, 72, 0, .3, (24, 21, 1.6))
        mount(coll, root, f'SPI_Turret_F{a}', a, 20.6, 72)
    for a in X:
        ciws(K, g, a, 22.5, 72)
    # tank clusters
    for a in X:
        p = face(a, 16.5, 0)
        tank(K, g, 12, 52, p.y, p.z, 9.2)
        for x in (18, 46):
            K.cyl(g, 'steel', (x, 6.2 * (1 if p.y > 0 else -1), 6.2 * (1 if p.z > 0 else -1)), (x, p.y, p.z), 1, None, 10)
    # crew / command drum buried mid-ship: decks across the thrust axis
    hull(K, g, A, block(-10, 8, D(17, 18.5)), size=(6, 16), alt=('accent', .1))
    for a in A:
        ports(K, g, a, 17 if a % 90 == 0 else 18.5, -6, 5, (-4.5, -2.5, 0, 2.5, 4.5), 2.6, .7)
    sensors(K, g, 45, 18.5, 2, 13)
    sensors(K, g, 225, 18.5, 2, 13)
    # aft weapon module: two turrets, two missile banks
    hull(K, g, A, block(-50, -14, D(20, 22.5)), skip=.15)
    for a in (0, 180):
        fbox(K, g, 'armor2', a, 20, -32, 0, .3, (24, 21, 1.6))
        mount(coll, root, f'SPI_Turret_A{a}', a, 20.6, -32, 180)
    for a in (90, 270):
        vls(K, g, a, 20, -32, 8, 4)
    for a in X:
        ciws(K, g, a, 22.5, -32)
    # reactor in an open cage, radiators on booms
    K.loft(g, 'armor2', [circ(-78 + 13 * math.cos(math.pi * i / 14), 0, 0, max(.1, 12.5 * math.sin(math.pi * i / 14))) for i in range(15)])
    for x in (-68, -78, -88):
        ringframe(K, g, x, 14.4 if x == -78 else 12.4)
    for a in X:
        radiator(K, g, a, 17, 74, -95, -60, sweep=0, n=6, taper=.8)   # same cells as game/data/spine.ship
        for x in (-60, -78, -96):
            K.cyl(g, 'armor2', face(a, 9, x), face(a, 17, x), .9, None, 10)
    hull(K, g, A, [(-108, D(20)), (-104, D(20.5)), (-101, D(15))], mat='armor2', t=.8, size=(6, 18))
    # engine block
    hull(K, g, A, block(-122, -110, D(17, 19)), mat='armor2', size=(5, 16), alt=('armor', .3))
    for a in X:
        rcs(K, g, a, 17.5, -98.5, .9)
    for a in X:
        p = face(a, 14.2, 0)
        nozzle(K, g, -125, p.y, p.z, 8.6, 24)


# ------------------------------------------------------------------ C: TOWER
def tower(K, coll, root):
    """A skyscraper that flies: decks stacked on one huge drive, stepped armoured slabs."""
    g = 'S'
    A = [0, 40, 90, 140, 180, 220, 270, 320]
    D = lambda w, h, c=.80: [w, (w * math.cos(rad(40)) + h * math.sin(rad(40))) * c, h] * 1 + \
        [(w * math.cos(rad(40)) + h * math.sin(rad(40))) * c, w, (w * math.cos(rad(40)) + h * math.sin(rad(40))) * c, h,
         (w * math.cos(rad(40)) + h * math.sin(rad(40))) * c]
    spinal(K, g, 122, 150, 5.0)
    hull(K, g, A, [(130, D(9, 8)), (124, D(13, 11)), (96, D(19, 15)), (92, D(18, 14))], t=.9, size=(8, 24), cut=.15)
    hull(K, g, A, block(40, 94, D(23, 17)), skip=.1)
    hull(K, g, A, block(-22, 42, D(29, 20)), skip=.12)
    hull(K, g, A, block(-84, -20, D(33, 23)), skip=.14)
    hull(K, g, A, [(-108, D(24, 20)), (-100, D(30, 24)), (-88, D(30, 24)), (-82, D(27, 20))], mat='armor2', t=.8, alt=('armor', .25))
    for a in (90, 270):
        fbox(K, g, 'armor2', a, 17, 68, 0, .4, (25, 22, 1.8))
        mount(coll, root, f'TOW_Turret_F{a}', a, 17.8, 68)
        fbox(K, g, 'armor2', a, 20, 8, 0, .4, (25, 22, 1.8))
        mount(coll, root, f'TOW_Turret_M{a}', a, 20.8, 8)
        fbox(K, g, 'armor2', a, 23, -58, 0, .4, (25, 22, 1.8))
        mount(coll, root, f'TOW_Turret_A{a}', a, 23.8, -58, 180)
        vls(K, g, a, 23, -31, 4, 6)
        ciws(K, g, a, 17, 88, -8)
        ciws(K, g, a, 17, 88, 8)
    for a in (0, 180):
        # stacked deck lights, broken by a full-height radiator slot
        ports(K, g, a, 23, 46, 90, (-6, -4, 4, 6), 3.4, .6)
        ports(K, g, a, 29, -16, 38, (-8, -6, -4, 4, 6, 8), 3.4, .55)
        rcs(K, g, a, 23, 82)
        rcs(K, g, a, 30, -94, 1.2)
        fbox(K, g, 'accent', a, 29, 36, 0, .7, (2, 13, .7))
        fbox(K, g, 'accent', a, 33, -26, 0, .7, (2, 15, .7))
        radiator(K, g, a, 35.5, 72, -80, -34, sweep=10, n=5, taper=.72)
        ciws(K, g, a, 29, 20)
        ciws(K, g, a, 29, -8)
    sensors(K, g, 40, D(23, 17)[1], 50, 12)
    sensors(K, g, 220, D(23, 17)[1], 50, 12)
    K.cyl(g, 'armor2', (-106, 0, 0), (-114, 0, 0), 15, 11, 48)
    nozzle(K, g, -114, 0, 0, 21, 36)
    for y in (-23, 23):
        for z in (-9, 9):
            nozzle(K, g, -109, y, z, 4.4, 12)


CONCEPTS = (('LANCE', lance), ('SPINE', spine), ('TOWER', tower))


def build(only=None, spacing=190):
    turret.build()
    tc = bpy.data.collections['SHIP_Turret']
    M = materials()
    for i, (n, f) in enumerate(CONCEPTS):
        if only and n not in only:
            continue
        c = kit.reset_collection('CRU_' + n)
        root = kit.empty(f'CRU_{n}_Root', c, (0, i * spacing, 0), None, 20, 'PLAIN_AXES')
        K = kit.Kit(c, M, 21 + i)
        K.s = 4
        f(K, c, root)
        K.finish({'S': root}, 'CRU_' + n, bevel=.14)
    # turret stays only as the instanced source
    tc.use_fake_user = True
    if tc.name in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.unlink(tc)
