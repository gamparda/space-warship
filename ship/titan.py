"""8 km end-tier ship. +X = bow, metres. Closed armour forward, opening into ring cage aft.
Big shapes are plated lofts; scale comes from instanced 100 m machinery tiles."""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import kit
import cruiser

RNG = random.Random(77)


# ----------------------------------------------------------------- materials
def titan_mat(name, col, lights=0.0, rough=.5, var=.2):
    """Block-panelled plating at 3 scales (3D Chebychev cells: no UVs needed) + city lights."""
    m = kit._new_mat(name)
    g = kit.NT(m)
    tc = g.n.new('ShaderNodeTexCoord')

    def cells(size, stretch=1.8, rnd=0.):
        mp = g.n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (1 / size / stretch, 1 / size, 1 / size)
        mp.inputs['Location'].default_value = (.37, .23, .31)
        g.link(tc.outputs['Object'], mp.inputs[0])
        v = g.n.new('ShaderNodeTexVoronoi')
        v.distance = 'CHEBYCHEV'
        v.inputs['Scale'].default_value = 1
        v.inputs['Randomness'].default_value = rnd
        g.link(mp.outputs[0], v.inputs['Vector'])
        s = g.n.new('ShaderNodeSeparateColor')
        g.link(v.outputs['Color'], s.inputs[0])
        return s.outputs[0], v.outputs['Distance'], s.outputs[1]
    a, _, _ = cells(130)
    b, _, _ = cells(38)
    c, _, _ = cells(13, 2.5)
    h = g.math('ADD', g.math('MULTIPLY', a, .45), g.math('ADD', g.math('MULTIPLY', b, .35), g.math('MULTIPLY', c, .2)))
    base = g.mix(h, kit.rgb(*(x * (1 - var) for x in col[:3])), kit.rgb(*(x * (1 + var) for x in col[:3])))
    big = g.remap(g.noise(.0022, 9, .66), .4, .7)
    base = g.mix(g.math('MULTIPLY', big, .5), base, kit.rgb(.02, .019, .018))
    occ = g.remap(g.ao(60), .2, .95, 1, 0)
    base = g.mix(g.math('MULTIPLY', occ, .7), base, kit.rgb(.006, .006, .006))
    e = g.math('MULTIPLY', g.remap(g.edge(5), .01, .1), g.remap(g.noise(.02, 8, .7), .4, .6))
    base = g.mix(g.math('MULTIPLY', e, .55), base, kit.rgb(.22, .22, .22))
    g.set(g.bsdf.inputs['Base Color'], base)
    g.bsdf.inputs['Metallic'].default_value = .35
    g.set(g.bsdf.inputs['Roughness'], g.remap(b, 0, 1, rough - .14, rough + .16))
    bp = g.n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = .55
    bp.inputs['Distance'].default_value = 5
    g.set(bp.inputs['Height'], h)
    g.link(bp.outputs[0], g.bsdf.inputs['Normal'])
    if lights:
        r, d, r2 = cells(10, 1.5, .5)
        on = g.math('MULTIPLY', g.math('LESS_THAN', d, .16), g.math('GREATER_THAN', r, .62))
        zone = g.math('GREATER_THAN', g.noise(.0045, 3, .5), .52)
        on = g.math('MULTIPLY', on, zone)
        g.bsdf.inputs['Emission Color'].default_value = kit.rgb(1, .66, .36)
        g.set(g.bsdf.inputs['Emission Strength'], g.math('MULTIPLY', on, lights))
    m.diffuse_color = col
    return m


def materials():
    r = kit.rgb
    return {
        'armor': titan_mat('TIT_Armor', r(.062, .067, .073)),
        'armor2': titan_mat('TIT_ArmorDark', r(.030, .033, .037), 3),
        'hull': titan_mat('TIT_Inner', r(.017, .018, .020), 9, .6),
        'metal': kit.metal('TIT_Metal', r(.16, .16, .165), .4),
        'dark': kit.metal('TIT_Dark', r(.05, .052, .055), .45),
        'steel': kit.metal('TIT_Steel', r(.2, .2, .205), .4),
        'copper': kit.metal('TIT_Copper', r(.34, .15, .07), .4),
        'rubber': kit.metal('TIT_Conduit', r(.02, .02, .022), .6, metallic=0.),
        'glow': kit.emissive('TIT_Charge', r(1, .30, .06), 9),
        'core': kit.emissive('TIT_Reactor', r(1, .17, .025), 4),
        'lamp': kit.emissive('TIT_Lights', r(1, .70, .42), 14),
        'white': kit.painted('TIT_Mark', r(.5, .5, .48), .05, s=40),
    }


# ------------------------------------------------------- instanced machinery
def tiles(M, n=8):
    """100 x 100 m blocks of superstructure; origin at base centre, +Z out."""
    out = []
    slots = ['armor2', 'hull', 'metal', 'lamp', 'armor']
    for k in range(n):
        vs, fs, mi = [], [], []

        def box(x, y, z, a, b, c, m):
            i = len(vs)
            vs.extend([(x + sx * a / 2, y + sy * b / 2, z + (sz + 1) * c / 2)
                       for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            for f in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                fs.append([i + j for j in f])
                mi.append(m)
        R = random.Random(100 + k)
        tall = 26 if k < 5 else 52
        for _ in range(12):
            a, b = R.uniform(14, 46), R.uniform(12, 34)
            box(R.uniform(-50 + a / 2, 50 - a / 2), R.uniform(-50 + b / 2, 50 - b / 2), -4, a, b, R.uniform(6, tall), R.choice((0, 0, 1, 4)))
        for _ in range(34):
            a, b = R.uniform(3, 14), R.uniform(3, 10)
            box(R.uniform(-44, 44), R.uniform(-44, 44), -2, a, b, R.uniform(6, tall * .95), R.choice((0, 1, 1, 2)))
        for _ in range(5):
            y, z = R.uniform(-45, 45), R.uniform(3, tall * .7)
            box(0, y, z, 100, 2.2, 2.2, 2)
        for _ in range(9):
            box(R.uniform(-45, 45), R.uniform(-45, 45), R.uniform(3, tall * .8), R.uniform(2, 9), 1.6, 1.6, 3)
        me = bpy.data.meshes.new(f'TIT_Tile_{k}')
        me.from_pydata(vs, [], fs)
        for s in slots:
            me.materials.append(M[s])
        me.polygons.foreach_set('material_index', mi)
        me.update()
        out.append(me)
    return out


class Scatter:
    def __init__(self, coll, root, meshes):
        self.c, self.r, self.m, self.n = coll, root, meshes, 0

    def put(self, p, nrm, x=V((1, 0, 0)), s=1., pick=None, h=1.):
        nrm = nrm.normalized()
        x = (x - nrm * x.dot(nrm)).normalized()
        y = nrm.cross(x)
        q = RNG.randrange(4) * math.pi / 2
        a = x * round(math.cos(q)) + y * round(math.sin(q))
        b = nrm.cross(a)
        o = bpy.data.objects.new('TIT_g', RNG.choice(pick or self.m))
        M = Matrix((a * s, b * s, nrm * s * h)).transposed().to_4x4()
        M.translation = p
        o.matrix_world = M
        o.parent = self.r
        self.c.objects.link(o)
        self.n += 1

    def quad(self, a, b, c, d, out, s=1., keep=1., h=1., pick=None):
        a, b, c, d = map(V, (a, b, c, d))
        n = (b - a).cross(d - a).normalized()
        if n.dot((a + c) / 2 - V(out)) < 0:
            n = -n
        U, W = max(1, round((b - a).length / 100 / s)), max(1, round((d - a).length / 100 / s))
        for i in range(U):
            for j in range(W):
                if RNG.random() > keep:
                    continue
                u, v = (i + .5) / U, (j + .5) / W
                p = (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v
                self.put(p, n, b - a, s, pick, h * RNG.uniform(.7, 1.25))


# --------------------------------------------------------------- big shapes
def slab(K, st, mat='armor', skipf=(), size=(280, 820), t=20, gap=9, cut=.35, alt=('armor2', .16), skip=0.):
    """st = [(x, [(y,z)...])]"""
    R = [[V((x, y, z)) for y, z in p] for x, p in st]
    K.loft('S', 'hull', R)
    n = len(R[0])
    for i in range(len(R) - 1):
        cen = sum(R[i] + R[i + 1], V()) / (2 * n)
        for j in range(n):
            if j in skipf:
                continue
            k = (j + 1) % n
            q = (R[i][j], R[i + 1][j], R[i + 1][k], R[i][k])
            if min((q[1] - q[0]).length, (q[2] - q[1]).length) < 30:
                continue
            K.plates('S', q, cen, mat, t, gap, size, skip=skip, bolts=0, extras=0, cut=cut, alt=alt)
            if t >= 16:
                applique(K, q, cen, t)


def applique(K, q, cen, t):
    """Third plating level: 40-160 m pieces laid over the big plates in clusters."""
    a, b, c, d = q
    n = (b - a).cross(d - a).normalized()
    if n.dot((a + c) / 2 - cen) < 0:
        n = -n
    W, H = (b - a).length, (d - a).length
    nu, nv = max(1, round(W / 95)), max(1, round(H / 48))
    cells, R = [], K.rng
    for j in range(nv):
        i = 0
        while i < nu:
            L = min(R.choice((1, 1, 2, 3)), nu - i)
            if R.random() < .42:
                cells.append((i / nu, j / nv, (i + L) / nu, (j + 1) / nv))
            i += L
    if cells:
        K.plates('S', [p + n * t * .8 for p in q], cen, 'armor', 10, 5, bolts=0, extras=0, cut=.25, cells=cells, alt=('armor2', .35), margin=16)


def lerp_table(T, x):
    T = sorted(T)
    if x <= T[0][0]:
        return T[0][1:]
    for a, b in zip(T, T[1:]):
        if x <= b[0]:
            f = (x - a[0]) / (b[0] - a[0])
            return tuple(p + (q - p) * f for p, q in zip(a[1:], b[1:]))
    return T[-1][1:]


def jawpts(w, z0, z1, z2, s, k=.70):
    return [(-w, s * z0), (-w, s * z1), (-w * k, s * z2), (w * k, s * z2), (w, s * z1), (w, s * z0)]


UP = [(100, 430, 130, 300, 440), (700, 510, 130, 350, 520), (2500, 460, 130, 320, 460), (3350, 400, 165, 300, 410), (3820, 330, 185, 280, 350), (4000, 270, 200, 250, 290)]
LO = [(0, 420, 130, 300, 430), (600, 500, 130, 400, 590), (2100, 480, 130, 390, 560), (3050, 410, 165, 340, 470), (3500, 340, 185, 300, 400), (3680, 280, 200, 260, 320)]


def jaw(K, S, T, s, layers, ridge):
    slab(K, [(x, jawpts(*p, s)) for x, *p in T], skipf=(5,))
    for x0, x1 in layers:                      # overlapping second shell
        def p(x, f):
            w, z0, z1, z2 = lerp_table(T, x)
            h = 75 * f
            return [(-w * .80, s * (z2 - 90)), (-w * .60, s * (z2 + h)), (w * .60, s * (z2 + h)), (w * .80, s * (z2 - 90))]
        slab(K, [(x0, p(x0, .3)), (x0 + 130, p(x0 + 130, 1)), (x1 - 90, p(x1 - 90, 1)), (x1, p(x1, .55))], skipf=(3,), t=16, size=(240, 700))
    x0, x1, w, h = ridge
    z = lambda x: lerp_table(T, x)[3]
    slab(K, [(x, [(-w * f, s * z(x)), (-w * .6 * f, s * (z(x) + 75 + h * f)), (w * .6 * f, s * (z(x) + 75 + h * f)), (w * f, s * z(x))])
             for x, f in ((x0, .5), (x0 + 260, 1), (x1 - 160, 1), (x1, .7))], 'armor2', skipf=(3,), t=12, size=(160, 420), alt=('armor', .3))
    # machinery in the seams between shell layers
    for a, b in zip(layers, layers[1:]):
        lo, hi = min(a[1], b[1]), max(a[0], b[0])
        lo, hi = min(lo, hi), max(lo, hi)
        w, _, _, z2 = lerp_table(T, (lo + hi) / 2)
        for y in range(int(-w * .55), int(w * .55), 70):
            S.put(V(((lo + hi) / 2, y, s * (z2 + 4))), V((0, 0, s)), s=.75)
    # sparse small structures on the shoulders, for scale
    x = T[0][0] + 60
    while x < T[-1][0] - 60:                     # machinery belts along the jaw edge and shoulder
        w, z0, z1, z2 = lerp_table(T, x)
        for q in (1, -1):
            S.put(V((x, q * (w + 6), s * (z0 + 20))), V((0, q, 0)), s=.36, h=.9)
            if int(x / 330) % 3:
                S.put(V((x, q * (w - 4), s * (z1 - 2))), V((0, q, s * .6)), s=.34, h=.9)
        x += 36
    w, z0, z1, z2 = lerp_table(T, T[-1][0])
    S.quad((T[-1][0], -w * .9, s * z0), (T[-1][0], w * .9, s * z0), (T[-1][0], w * .8, s * z1), (T[-1][0], -w * .8, s * z1), (0, 0, 0), .5)
    for i in range(330):
        x = RNG.uniform(T[0][0] + 80, T[-1][0] - 420)
        w, z0, z1, z2 = lerp_table(T, x)
        q = RNG.choice((-1, 1))
        if RNG.random() < .5:                    # side face
            S.put(V((x, q * (w + 16), s * RNG.uniform(z0 + 25, z1 - 25))), V((0, q, 0)), s=RNG.uniform(.08, .24), h=.8)
        else:                                    # sloped shoulder
            f = RNG.uniform(.1, .5)
            n = V((0, (z2 - z1), w * .30 * s)); n.y *= q
            S.put(V((x, q * (w - w * .3 * f), s * (z1 + (z2 - z1) * f))) + n.normalized() * 16, n, s=RNG.uniform(.08, .24), h=.8)


def arc(K, mat, x, r, a0, a1, wx, t, seg, gap=1.2, mirrored=False):
    """Segmented ring block chain, radius r (outer), angles in degrees."""
    n = max(1, round((a1 - a0) / seg))
    d = (a1 - a0) / n
    for i in range(n):
        u, v = a0 + d * i + gap / 2, a0 + d * (i + 1) - gap / 2
        m = max(1, round((v - u) / 6))
        rings = []
        for k in range(m + 1):
            a = math.radians(u + (v - u) * k / m)
            c, s = math.cos(a), math.sin(a)
            rings.append([(x + e * wx / 2, q * c, q * s) for e, q in ((-1, r - t), (1, r - t), (1, r - t * .3), (.6, r), (-.6, r), (-1, r - t * .3))])
        K.loft('S', mat, rings)


def rib(K, mat, ang, path, w):
    """Curved claw along the hull: path = [(x, radius, thickness)]."""
    a = math.radians(ang)
    e, tn = V((0, math.cos(a), math.sin(a))), V((0, -math.sin(a), math.cos(a)))
    pts = []
    for (x0, r0, t0), (x1, r1, t1) in zip(path, path[1:]):
        for k in range(2):
            f = k / 2
            f2 = f
            pts.append((x0 + (x1 - x0) * f, r0 + (r1 - r0) * f2, t0 + (t1 - t0) * f))
    pts.append(path[-1])
    rings = []
    for i, (x, r, t) in enumerate(pts):
        k = .35 + .65 * min(1, t / 70)
        c = V((x, 0, 0)) + e * r
        rings.append([c - tn * w * k - e * t, c + tn * w * k - e * t, c + tn * w * k * .9, c + tn * w * .4 * k + e * t * .35,
                      c - tn * w * .4 * k + e * t * .35, c - tn * w * k * .9])
    step = 2                                    # split into armoured segments
    for i in range(0, len(rings) - 1, step):
        K.loft('S', 'hull', rings[i:i + step + 1])
    for r0, r1 in zip(rings, rings[1:]):
        cen = sum(r0 + r1, V()) / 12
        for j in range(6):
            k = (j + 1) % 6
            q = (r0[j], r1[j], r1[k], r0[k])
            if min((q[3] - q[0]).length, (q[2] - q[1]).length) > 22:
                K.plates('S', q, cen, mat, 13, 7, (90, 260), skip=.06, bolts=0, extras=0, cut=.3, alt=('armor2', .25))


def battery(K, p, nrm, L=190):
    """Capital turret, ~200 m."""
    n = V(nrm).normalized()
    side = n.cross(V((1, 0, 0))).normalized()
    fr = lambda x, y, z: p + V((x, 0, 0)) + side * y + n * z
    K.cyl('S', 'hull', fr(0, 0, -6), fr(0, 0, 14), 62, 58, 40)
    prof = [(-70, 40, 18), (-52, 50, 44), (18, 50, 44), (62, 34, 24)]
    K.loft('S', 'armor', [[fr(x, -w, 14), fr(x, w, 14), fr(x, w * .75, h), fr(x, -w * .75, h)] for x, w, h in prof])
    for y in (-27, -9, 9, 27):
        K.cyl('S', 'armor2', fr(30, y, 28), fr(L * .55, y, 31), 6.5, 5.5, 10)
        K.cyl('S', 'metal', fr(L * .55, y, 31), fr(L, y, 34), 3.8, 3.2, 10)


# ------------------------------------------------------------------- assembly
def build():
    cruiser.build()
    for n, _ in cruiser.CONCEPTS:
        c = bpy.data.collections['CRU_' + n]
        c.use_fake_user = True
        bpy.data.objects[f'CRU_{n}_Root'].location = (0, 0, 0)
        bpy.context.scene.collection.children.unlink(c)
    M = materials()
    coll = kit.reset_collection('TITAN')
    det = kit.reset_collection('TITAN_Machinery')
    root = kit.empty('TIT_Root', coll, (0, 0, 0), None, 500, 'PLAIN_AXES')
    TL = tiles(M)
    low, high = TL[:5], TL[5:]
    S = Scatter(det, root, low)
    K = kit.Kit(coll, M, 9)
    K.s = 90

    # 1. closed armour: two jaws that part to clear the bore
    jaw(K, S, UP, 1, [(3380, 2560), (2470, 1560), (1470, 330)][::1] and [(2560, 3380), (1560, 2470), (330, 1470)], (620, 2250, 120, 70))
    jaw(K, S, LO, -1, [(2150, 3050), (1150, 2060), (260, 1060)], (420, 1900, 150, 80))

    # 2. spine between the jaws, with the charge seam
    for s in (1, -1):
        a, b = 34, 128
        slab(K, [(x, [(-w, s * a), (-w, s * b), (w, s * b), (w, s * a)]) for x, w in ((-200, 400), (2600, 395), (3450, 240))], 'hull', skipf=(0, 1, 2, 3))
        for q in (1, -1):
            S.quad((-150, 400 * q, s * 81), (2600, 395 * q, s * 81), (2600, 395 * q, s * 82), (-150, 400 * q, s * 82), (0, 0, 0), .95, h=.8)
            S.quad((2600, 395 * q, s * 81), (3450, 240 * q, s * 81), (3450, 240 * q, s * 82), (2600, 395 * q, s * 82), (0, 0, 0), .95, h=.7)
    x = -100
    while x < 3400:
        w = 330 if x < 2600 else 330 - (x - 2600) * .19
        for q in (1, -1):
            K.box('S', 'glow', (x + 40, q * w, 0), (78, 20, 13))
            K.box('S', 'armor2', (x + 84, q * (w + 8), 0), (8, 40, 60))
        x += 90
    # bore: coil throat running out between the jaw tips
    for s in (1, -1):
        K.loft('S', 'metal', [[(x, -w, s * 30), (x, w, s * 30), (x, w * .7, s * h), (x, -w * .7, s * h)] for x, w, h in ((3300, 85, 105), (3820, 60, 80), (3900, 34, 52))])
        K.box('S', 'glow', (3560, 0, s * 26), (560, 60, 6))
    for i in range(7):
        x = 3420 + i * 66
        arc(K, 'armor2' if i % 2 else 'armor', x, 158 - i * 5, 0, 360, 30, 34, 45, 2)

    # 3. flank armour with hangar mouths; leaves slits above and below
    for q in (1, -1):
        for x0, x1 in ((430, 1080), (1420, 2050), (2110, 2760)):
            p = lambda y0, y1, h: [(q * y0, -h), (q * y1, -h * .55), (q * y1, h * .55), (q * y0, h)]
            slab(K, [(x0, p(430, 520, 80)), (x0 + 90, p(430, 610, 112)), (x1 - 120, p(430, 600, 112)), (x1, p(420, 490, 76))], size=(200, 460), t=16, skipf=(3,))
        # hangar: lit cavern, frame, landing lights
        K.box('S', 'lamp', (1250, q * 402, 0), (300, 6, 150))
        for z in (-92, 92):
            K.box('S', 'armor', (1250, q * 500, z), (400, 190, 30))
        for x in (1072, 1428):
            K.box('S', 'armor', (x, q * 500, 0), (36, 190, 180))
        for i in range(9):
            K.box('S', 'armor2', (1110 + i * 35, q * 432, 0), (7, 50, 150))
        for i in range(8):
            for z in (-74, 74):
                K.box('S', 'lamp', (1110 + i * 40, q * 596, z), (9, 5, 4), fine=True)

    # 4. heavy batteries, radial: dorsal, ventral
    for T, s, xs in ((UP, 1, (2380, 2860)), (LO, -1, (1960, 2460))):
        for x in xs:
            w, z0, z1, z2 = lerp_table(T, x)
            battery(K, V((x, 0, s * (z2 + 92))), (0, 0, s))
        for x in (700, 1250, 1800):
            w, z0, z1, z2 = lerp_table(T, x)
            for q in (1, -1):
                n = V((0, q * (z2 - z1), s * w * .30))
                battery(K, V((x + 120, q * w * .87, s * (z1 + (z2 - z1) * .45))) + n.normalized() * 24, n)
    tc = bpy.data.collections['SHIP_Turret']      # the 37 m turret: now only point defence
    for i in range(44):
        T, s = ((UP, 1), (LO, -1))[i % 2]
        x = 300 + (i // 2) * 135
        w, z0, z1, z2 = lerp_table(T, x)
        q = 1 if (i // 2) % 2 else -1
        o = bpy.data.objects.new('TIT_PD', None)
        o.instance_type, o.instance_collection = 'COLLECTION', tc
        o.matrix_world = Matrix.Translation((x, q * (w + 26), s * (z0 + 50))) @ Matrix.Rotation(-q * math.pi / 2, 4, 'X')
        o.parent = root
        det.objects.link(o)

    # 5. aft core: machinery-clad drum, open to space
    def drum(x0, x1, r, h=1., n=16, pick=None, keep=1.):
        K.cyl('S', 'hull', (x0, 0, 0), (x1, 0, 0), r, None, n)
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            c, d, e, f = math.cos(a) * r, math.sin(a) * r, math.cos(b) * r, math.sin(b) * r
            S.quad((x0, c, d), (x1, c, d), (x1, e, f), (x0, e, f), ((x0 + x1) / 2, 0, 0), .95 if r > 250 else .8, keep, h, pick)
    drum(-1050, 180, 385, 1.0, pick=low + high)
    drum(-2150, -1050, 240, .8, 12)
    drum(-3150, -2150, 400, 1.0, pick=low + high)
    # reactor: glowing cells between radial fins (the exposed heart)
    for i in range(24):
        a = 2 * math.pi * i / 24
        e, tn = V((0, math.cos(a), math.sin(a))), V((0, -math.sin(a), math.cos(a)))
        for x0, x1 in ((-1560, -1130), (-2080, -1640)):
            K.loft('S', 'metal', [[V((x, 0, 0)) + e * r + tn * k for k in (-7, 7) for r in ((250, 455) if k < 0 else (455, 250))] for x in (x0, x1)])
        a += math.pi / 24
        e = V((0, math.cos(a), math.sin(a)))
        for x0, x1 in ((-1545, -1145), (-2065, -1655)):
            K.cyl('S', 'core', V((x0, 0, 0)) + e * 352, V((x1, 0, 0)) + e * 352, 21, None, 10)
    for x, r in ((-1100, 480), (-1600, 500), (-2115, 480)):
        arc(K, 'armor2', x, r, 0, 360, 80, 110, 30, 1.5)

    # 6. ring cage. Broken arcs, uneven spacing: grown over generations
    cage = [(60, 640, 90, 110, ((20, 160), (200, 340))), (-190, 720, 70, 80, ((-30, 75), (105, 210), (235, 310))),
            (-420, 690, 120, 95, ((10, 170), (190, 350))), (-900, 760, 90, 100, ((-60, 60), (80, 200), (220, 280))),
            (-1330, 700, 60, 70, ((25, 155), (205, 335))), (-1850, 720, 70, 75, ((-50, 50), (130, 230))),
            (-2330, 730, 130, 110, ((15, 165), (195, 345))), (-2620, 660, 70, 80, ((-70, 70), (110, 250))),
            (-2900, 600, 110, 95, ((0, 170), (185, 355)))]
    for j, (x, r, w, t, arcs) in enumerate(cage):
        for a0, a1 in arcs:
            arc(K, 'armor' if j % 2 == 0 else 'armor2', x, r, a0, a1, w, t, 17)
            arc(K, 'hull', x, r - t * .55, a0, a1, w * 1.35, t * .5, 9, .8)
            k = int((a1 - a0) / 26)
            for i in range(k + 1):
                a = math.radians(a0 + 5 + (a1 - a0 - 10) * i / k)
                e = V((0, math.cos(a), math.sin(a)))
                K.cyl('S', 'metal', V((x, 0, 0)) + e * 370, V((x, 0, 0)) + e * (r - t * .6), 9, None, 8)
                if RNG.random() < .7:
                    S.put(V((x, 0, 0)) + e * (r - 3), e, s=RNG.uniform(.35, .7))
    # claws sweep from the jaws over the cage; second set reaches forward from the drive
    for i, a in enumerate((38, 142, 218, 322)):
        L = (0, -260, 90, -120)[i % 4]
        rib(K, 'armor', a, [(520, 430, 60), (100, 690, 95), (-600 + L, 860, 90), (-1150 + L, 850, 62), (-1560 + L, 740, 22)], 125)
    for i, a in enumerate((0, 90, 180, 270)):
        L = (0, 210, 60, 280)[i % 4]
        rib(K, 'armor2', a, [(-3320, 480, 70), (-3000, 690, 90), (-2450 + L, 800, 78), (-1950 + L, 770, 22)], 95)

    # 7. warp ring: the one perfect circle on the ship
    X = -2060
    arc(K, 'armor', X, 1080, 0, 360, 150, 120, 15, .7)
    arc(K, 'glow', X, 968, 0, 360, 40, 14, 7.5, 1.6)
    arc(K, 'armor2', X, 985, 0, 360, 210, 40, 30, 3)
    for i in range(6):
        a = math.radians(30 + 60 * i)
        e, tn = V((0, math.cos(a), math.sin(a))), V((0, -math.sin(a), math.cos(a)))
        q = lambda x, r, k: V((x, 0, 0)) + e * r + tn * k
        K.loft('S', 'armor', [[q(X + w, r, -k), q(X + w, r, k), q(X - w, r, k), q(X - w, r, -k)] for r, w, k in ((390, 170, 60), (640, 90, 36), (985, 60, 28))])

    # 8. drive: magnetic coil cage, no bell
    K.cyl('S', 'armor2', (-3150, 0, 0), (-3420, 0, 0), 520, 400, 24)
    drive = [(-3440, 330), (-3540, 350), (-3640, 385), (-3750, 430), (-3870, 485), (-3990, 545)]
    for i, (x, r) in enumerate(drive):
        arc(K, 'armor' if i % 2 else 'armor2', x, r, 0, 360, 46, 62, 20, 1.6)
        arc(K, 'glow', x, r - 60, 0, 360, 22, 8, 20, 4)
    for i in range(12):
        a = 2 * math.pi * i / 12
        e = V((0, math.cos(a), math.sin(a)))
        for (x0, r0), (x1, r1) in zip(drive, drive[1:]):
            K.cyl('S', 'metal', V((x0, 0, 0)) + e * (r0 - 8), V((x1, 0, 0)) + e * (r1 - 8), 13, None, 8)
    K.cyl('S', 'core', (-3405, 0, 0), (-3425, 0, 0), 250, None, 40)

    # 9. sensor forests at the extremities
    for i in range(46):
        s = RNG.choice((1, -1))
        T = UP if s > 0 else LO
        x = RNG.choice((RNG.uniform(T[-1][0] - 700, T[-1][0] - 60), RNG.uniform(200, 900)))
        w, z0, z1, z2 = lerp_table(T, x)
        q = RNG.uniform(-.65, .65)
        p = V((x, q * w, s * z2))
        K.cyl('S', 'metal', p, p + V((RNG.uniform(0, 25), 0, s * RNG.uniform(70, 230))), 3.2, .9, 6, True)
    K.finish({'S': root}, 'TIT', bevel=4)
    return coll, S.n
