"""Ship module kit: hard-surface helpers + procedural materials.
Convention: 1 unit = 1 m, +X = forward, +Z = up, 5 m module grid.
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

V = Vector


# ------------------------------------------------------------------ materials
def _new_mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m


class NT:
    """Tiny node-graph helper."""

    def __init__(self, mat):
        self.t = mat.node_tree
        self.n = self.t.nodes
        out = self.n.new('ShaderNodeOutputMaterial')
        self.bsdf = self.n.new('ShaderNodeBsdfPrincipled')
        self.t.links.new(self.bsdf.outputs[0], out.inputs[0])

    def link(self, a, b):
        self.t.links.new(a, b)

    def set(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.link(v, sock)
        else:
            sock.default_value = v

    def math(self, op, a, b=0.0, clamp=False):
        n = self.n.new('ShaderNodeMath')
        n.operation = op
        n.use_clamp = clamp
        self.set(n.inputs[0], a)
        self.set(n.inputs[1], b)
        return n.outputs[0]

    def remap(self, v, a, b, c=0.0, d=1.0):
        n = self.n.new('ShaderNodeMapRange')
        self.set(n.inputs[0], v)
        for i, x in enumerate((a, b, c, d)):
            n.inputs[i + 1].default_value = x
        return n.outputs[0]

    def mix(self, f, a, b, blend='MIX'):
        n = self.n.new('ShaderNodeMix')
        n.data_type = 'RGBA'
        n.blend_type = blend
        self.set(n.inputs[0], f)
        self.set(n.inputs[6], a)
        self.set(n.inputs[7], b)
        return n.outputs[2]

    def noise(self, scale, detail=6, rough=0.6, stretch=None):
        tc = self.n.new('ShaderNodeTexCoord')
        src = tc.outputs['Object']
        if stretch:
            mp = self.n.new('ShaderNodeMapping')
            mp.inputs['Scale'].default_value = stretch
            self.link(src, mp.inputs[0])
            src = mp.outputs[0]
        n = self.n.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = rough
        self.link(src, n.inputs['Vector'])
        return n.outputs[0]

    def edge(self, radius):
        """0 on flats, ~1 on edges (Cycles bevel node)."""
        b = self.n.new('ShaderNodeBevel')
        b.samples = 6
        b.inputs[0].default_value = radius
        g = self.n.new('ShaderNodeNewGeometry')
        d = self.n.new('ShaderNodeVectorMath')
        d.operation = 'DOT_PRODUCT'
        self.link(b.outputs[0], d.inputs[0])
        self.link(g.outputs['Normal'], d.inputs[1])
        return self.math('SUBTRACT', 1.0, d.outputs['Value'])

    def ao(self, dist):
        a = self.n.new('ShaderNodeAmbientOcclusion')
        a.samples = 6
        a.inputs['Distance'].default_value = dist
        return a.outputs['AO']

    def island(self):
        return self.n.new('ShaderNodeNewGeometry').outputs['Random Per Island']


def rgb(r, g, b):
    return (r, g, b, 1.0)


def painted(name, col, var=0.25, rough=0.55, wear=1.0, dirt=1.0, view=None, s=1.0):
    """Painted armour: per-plate tint, grime, crevice dirt, chipped edges."""
    m = _new_mat(name)
    g = NT(m)
    dark = rgb(*(c * (1 - var) for c in col[:3]))
    lite = rgb(*(min(1, c * (1 + var * 0.6)) for c in col[:3]))
    c = g.mix(g.island(), dark, lite)
    # broad mottling + fine grain
    big = g.remap(g.noise(0.35 / s, 8, 0.65), 0.35, 0.7)
    c = g.mix(g.math('MULTIPLY', big, 0.50 * dirt), c, rgb(0.055, 0.05, 0.045))
    # thin fore-aft scouring
    scour = g.remap(g.noise(3.0 / s, 5, 0.7, (0.12, 1.6, 1.6)), 0.56, 0.75)
    c = g.mix(g.math('MULTIPLY', scour, 0.22 * dirt), c, rgb(0.42, 0.41, 0.39))
    # crevice dirt
    occ = g.remap(g.ao(0.8 * s), 0.3, 0.95, 1.0, 0.0)
    c = g.mix(g.math('MULTIPLY', occ, 0.75 * dirt), c, rgb(0.018, 0.016, 0.014))
    # chipped edges
    chip = g.noise(2.6 / s, 8, 0.72)
    e = g.math('MULTIPLY', g.remap(g.edge(0.09 * s), 0.006, 0.06),
               g.remap(chip, 0.43, 0.52))
    e = g.math('MULTIPLY', e, wear, True)
    spots = g.math('MULTIPLY', g.remap(g.noise(1.7 / s, 10, 0.78), 0.635, 0.66), 0.8 * wear, True)
    e = g.math('MAXIMUM', e, spots)
    c = g.mix(e, c, rgb(0.33, 0.32, 0.31))
    g.set(g.bsdf.inputs['Base Color'], c)
    g.set(g.bsdf.inputs['Metallic'], g.math('MULTIPLY', e, 0.9))
    r = g.remap(g.noise(1.1 / s, 8, 0.7), 0.3, 0.7, rough - 0.12, rough + 0.16)
    g.set(g.bsdf.inputs['Roughness'], g.math('SUBTRACT', r, g.math('MULTIPLY', e, 0.18)))
    m.diffuse_color = view or col
    return m


def metal(name, col, rough=0.38, var=0.2, dirt=0.8, metallic=1.0):
    m = _new_mat(name)
    g = NT(m)
    c = g.mix(g.island(), rgb(*(x * (1 - var) for x in col[:3])), col)
    n = g.remap(g.noise(0.9, 8, 0.7), 0.35, 0.7)
    c = g.mix(g.math('MULTIPLY', n, 0.45 * dirt), c, rgb(0.05, 0.045, 0.04))
    occ = g.remap(g.ao(0.4), 0.2, 0.85, 1.0, 0.0)
    c = g.mix(g.math('MULTIPLY', occ, 0.7 * dirt), c, rgb(0.012, 0.011, 0.01))
    e = g.remap(g.edge(0.04), 0.02, 0.15)
    c = g.mix(g.math('MULTIPLY', e, 0.45), c, rgb(0.55, 0.54, 0.52))
    g.set(g.bsdf.inputs['Base Color'], c)
    g.bsdf.inputs['Metallic'].default_value = metallic
    g.set(g.bsdf.inputs['Roughness'],
          g.remap(g.noise(2.2, 8, 0.7), 0.3, 0.7, rough - 0.1, rough + 0.2))
    m.diffuse_color = col
    return m


def hazard(name, a, b, period=0.7):
    """Diagonal warning stripes in object space."""
    m = _new_mat(name)
    g = NT(m)
    tc = g.n.new('ShaderNodeTexCoord')
    s = g.n.new('ShaderNodeSeparateXYZ')
    g.link(tc.outputs['Object'], s.inputs[0])
    t = g.math('ADD', g.math('ADD', s.outputs[0], s.outputs[1]), s.outputs[2])
    f = g.math('GREATER_THAN', g.math('FRACT', g.math('DIVIDE', t, period)), 0.5)
    c = g.mix(f, a, b)
    w = g.remap(g.noise(3.2, 10, 0.75), 0.53, 0.60)
    c = g.mix(g.math('MULTIPLY', w, 0.85), c, rgb(0.10, 0.095, 0.09))
    occ = g.remap(g.ao(0.4), 0.25, 0.85, 1.0, 0.0)
    c = g.mix(g.math('MULTIPLY', occ, 0.7), c, rgb(0.015, 0.014, 0.012))
    g.set(g.bsdf.inputs['Base Color'], c)
    g.bsdf.inputs['Roughness'].default_value = 0.6
    m.diffuse_color = a
    return m


def emissive(name, col, strength):
    m = _new_mat(name)
    g = NT(m)
    g.bsdf.inputs['Base Color'].default_value = rgb(0.01, 0.01, 0.01)
    g.bsdf.inputs['Emission Color'].default_value = col
    g.bsdf.inputs['Emission Strength'].default_value = strength
    m.diffuse_color = col
    return m


def glass(name, col):
    m = _new_mat(name)
    g = NT(m)
    g.bsdf.inputs['Base Color'].default_value = col
    g.bsdf.inputs['Metallic'].default_value = 0.6
    g.bsdf.inputs['Roughness'].default_value = 0.06
    g.bsdf.inputs['Coat Weight'].default_value = 1.0
    m.diffuse_color = col
    return m


def make_materials():
    return {
        'armor': painted('SHIP_Armor', rgb(0.165, 0.185, 0.19), 0.30),
        'armor2': painted('SHIP_ArmorDark', rgb(0.075, 0.085, 0.092), 0.22),
        'accent': painted('SHIP_Accent', rgb(0.50, 0.115, 0.025), 0.12, wear=1.2),
        'hull': painted('SHIP_Substructure', rgb(0.032, 0.034, 0.037), 0.2, 0.62, wear=0.5),
        'white': painted('SHIP_Marking', rgb(0.62, 0.61, 0.57), 0.04, wear=1.6),
        'steel': metal('SHIP_Steel', rgb(0.34, 0.34, 0.345), 0.36),
        'dark': metal('SHIP_Gunmetal', rgb(0.10, 0.103, 0.11), 0.42),
        'copper': metal('SHIP_Copper', rgb(0.60, 0.27, 0.13), 0.30),
        'rubber': metal('SHIP_Cable', rgb(0.022, 0.022, 0.024), 0.62, metallic=0.0),
        'hazard': hazard('SHIP_Hazard', rgb(0.62, 0.36, 0.03), rgb(0.022, 0.022, 0.022)),
        'lamp': emissive('SHIP_LampWarm', rgb(1.0, 0.62, 0.28), 18),
        'red': emissive('SHIP_LampRed', rgb(1.0, 0.04, 0.015), 4),
        'glass': glass('SHIP_Optic', rgb(0.03, 0.012, 0.05)),
    }


# ------------------------------------------------------------------- geometry
class Kit:
    """Accumulates primitives; one object per (group, material, bevel class)."""

    def __init__(self, coll, mats, seed=1):
        self.coll, self.mats = coll, mats
        self.bms = {}
        self.parent = {}
        self.rng = random.Random(seed)
        self.xf = Matrix.Identity(4)
        self.s = 1.0               # detail scale for recessed bays

    def bm(self, group, mat, fine=False):
        k = (group, mat, fine)
        if k not in self.bms:
            self.bms[k] = bmesh.new()
        return self.bms[k]

    def _faces(self, bm, pts, faces):
        vs = [bm.verts.new(self.xf @ V(p)) for p in pts]
        for f in faces:
            try:
                bm.faces.new([vs[i] for i in f])
            except ValueError:
                pass
        return vs

    # -- primitives
    def box(self, g, mat, c, s, rot=None, fine=False, taper=None):
        """taper=(sx, sy): scale of the +Z face."""
        tx, ty = taper or (1, 1)
        x, y, z = (k / 2 for k in s)
        p = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z),
             (-x * tx, -y * ty, z), (x * tx, -y * ty, z), (x * tx, y * ty, z), (-x * tx, y * ty, z)]
        m = Matrix.Translation(c) @ (rot.to_4x4() if rot else Matrix.Identity(4))
        self._faces(self.bm(g, mat, fine), [m @ V(q) for q in p],
                    [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

    def loft(self, g, mat, rings, fine=False, caps=True):
        n = len(rings[0])
        pts = [p for r in rings for p in r]
        fs = []
        for i in range(len(rings) - 1):
            for j in range(n):
                k = (j + 1) % n
                fs.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
        if caps:
            fs.append(tuple(reversed(range(n))))
            fs.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
        self._faces(self.bm(g, mat, fine), pts, fs)

    @staticmethod
    def frame(d):
        d = V(d).normalized()
        up = V((0, 0, 1)) if abs(d.z) < 0.95 else V((1, 0, 0))
        a = up.cross(d).normalized()
        return a, d.cross(a)

    def cyl(self, g, mat, p0, p1, r0, r1=None, seg=32, fine=False, phase=0.0):
        p0, p1 = V(p0), V(p1)
        r1 = r0 if r1 is None else r1
        a, b = self.frame(p1 - p0)
        rs = []
        for p, r in ((p0, r0), (p1, r1)):
            rs.append([p + (a * math.cos(t) + b * math.sin(t)) * r
                       for t in (phase + 2 * math.pi * i / seg for i in range(seg))])
        self.loft(g, mat, rs, fine)

    def tube(self, g, mat, p0, p1, ro, ri, seg=48, fine=False, phase=0.0):
        """Hollow ring."""
        p0, p1 = V(p0), V(p1)
        a, b = self.frame(p1 - p0)
        rs = []
        for p, r in ((p0, ro), (p1, ro), (p1, ri), (p0, ri), (p0, ro)):
            rs.append([p + (a * math.cos(t) + b * math.sin(t)) * r
                       for t in (phase + 2 * math.pi * i / seg for i in range(seg))])
        n = seg
        pts = [p for r in rs[:4] for p in r]
        fs = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % 4) * n + (j + 1) % n, ((i + 1) % 4) * n + j)
              for i in range(4) for j in range(n)]
        self._faces(self.bm(g, mat, fine), pts, fs)

    def shell(self, g, mat, rings, t, fine=False):
        """A dish or a cone of sheet metal, t thick towards the stern. An open surface is turned one way by the export and cannot be seen from the other side."""
        rs = list(rings) + [[p - V((t, 0, 0)) for p in r] for r in reversed(rings)]; n, m = len(rs[0]), len(rs)
        self._faces(self.bm(g, mat, fine), [p for r in rs for p in r], [(i * n + j, i * n + (j + 1) % n, (i + 1) % m * n + (j + 1) % n, (i + 1) % m * n + j) for i in range(m) for j in range(n)])

    def pipe(self, g, mat, pts, r, seg=12, bend=0.35, fine=True):
        """Swept pipe with rounded elbows."""
        pts = [V(p) for p in pts]
        path = [pts[0]]
        for i in range(1, len(pts) - 1):
            a, b, c = pts[i - 1], pts[i], pts[i + 1]
            d = min(bend, (a - b).length * 0.45, (c - b).length * 0.45)
            s, e = b + (a - b).normalized() * d, b + (c - b).normalized() * d
            for k in range(6):
                t = k / 5
                path.append(s * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t * t)
        path.append(pts[-1])
        rings, u = [], None
        for i, p in enumerate(path):
            d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            if u is None:
                u, _ = self.frame(d)
            u = (u - d * u.dot(d)).normalized()
            w = d.cross(u)
            rings.append([p + (u * math.cos(t) + w * math.sin(t)) * r
                          for t in (2 * math.pi * k / seg for k in range(seg))])
        self.loft(g, mat, rings, fine)

    def bolt(self, g, p, n, r=0.07, h=0.05, mat='steel'):
        n = V(n).normalized()
        self.cyl(g, mat, V(p) - n * 0.02, V(p) + n * h, r, r * 0.9, 6, True)

    # -- armour plating
    def plates(self, g, quad, out, mat='armor', t=0.16, gap=0.07, size=(1.8, 3.4),
               skip=0.0, bolts=0.35, margin=None, cells=None, alt=None, extras=0.3, cut=0.35):
        """Cover quad (a,b,c,d) with irregular chamfered plates. `out`: point inside the body."""
        a, b, c, d = (V(p) for p in quad)
        cen = (a + b + c + d) / 4
        n = (c - a).cross(d - b).normalized()
        if n.dot(cen - V(out)) < 0:
            b, d, n = d, b, -n
        W = ((b - a).length + (c - d).length) / 2
        H = ((d - a).length + (c - b).length) / 2
        R = self.rng
        margin = gap if margin is None else margin
        P = lambda u, v, h=0.0: (a * (1 - u) * (1 - v) + b * u * (1 - v) + c * u * v + d * (1 - u) * v) + n * h

        def split(u0, v0, u1, v1):
            w, h = (u1 - u0) * W, (v1 - v0) * H
            lo, hi = size
            if max(w, h) <= hi or max(w, h) < 2 * lo:
                return [(u0, v0, u1, v1)]
            k = R.choice((0.35, 0.42, 0.5, 0.58, 0.65))
            if w >= h:
                m = u0 + (u1 - u0) * k
                return split(u0, v0, m, v1) + split(m, v0, u1, v1)
            m = v0 + (v1 - v0) * k
            return split(u0, v0, u1, m) + split(u0, m, u1, v1)

        for u0, v0, u1, v1 in cells or split(0, 0, 1, 1):
            gu = lambda e, s: (margin if e in (0, 1) else gap / 2) / W * s
            gv = lambda e, s: (margin if e in (0, 1) else gap / 2) / H * s
            U0, U1 = u0 + gu(u0, 1), u1 - gu(u1, 1)
            V0, V1 = v0 + gv(v0, 1), v1 - gv(v1, 1)
            w, h = (U1 - U0) * W, (V1 - V0) * H
            if min(w, h) < 0.12:
                continue
            if R.random() < skip and min(w, h) > 0.7:
                self.recess(g, P, n, (U0, V0, U1, V1), w, h)
                continue
            th = t * R.choice((0.8, 1.0, 1.0, 1.25))
            m = alt[0] if alt and R.random() < alt[1] else mat
            ch = min(w, h) * 0.22 if R.random() < cut else 0
            cx, cy = ch / W, ch / H
            pts = [(U0, V0), (U1, V0), (U1, V1), (U0, V1)]
            if ch:
                k = R.randrange(4)
                rep = {0: [(U0, V0 + cy), (U0 + cx, V0)], 1: [(U1 - cx, V0), (U1, V0 + cy)],
                       2: [(U1, V1 - cy), (U1 - cx, V1)], 3: [(U0 + cx, V1), (U0, V1 - cy)]}[k]
                pts = [q for i, p in enumerate(pts) for q in (rep if i == k else [p])]
            self.loft(g, m, [[P(u, v, -0.03) for u, v in pts], [P(u, v, th) for u, v in pts]])
            iu, iv = 0.2 / W, 0.2 / H
            if min(w, h) > 0.9 and R.random() < bolts:
                for (u, v) in ((U0 + iu, V0 + iv), (U1 - iu, V0 + iv), (U1 - iu, V1 - iv), (U0 + iu, V1 - iv)):
                    if not ch:
                        self.bolt(g, P(u, v, th), n, 0.055, 0.03)
            if min(w, h) > 1.3 and R.random() < extras:
                self.fitting(g, P, n, (U0, V0, U1, V1), w, h, th, W, H)
            elif min(w, h) > 1.1 and extras:
                self.seams(g, m, P, n, (U0, V0, U1, V1), w, h, th, W, H)

    def patch(self, g, mat, P, u0, v0, u1, v1, h0, h1, fine=False):
        q = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        self.loft(g, mat, [[P(u, v, h0) for u, v in q], [P(u, v, h1) for u, v in q]], fine)

    def seams(self, g, m, P, n, r, w, h, th, W, H):
        """Secondary detail on a big plate: applique strip, scribed line, fasteners."""
        R = self.rng
        u0, v0, u1, v1 = r
        du, dv = u1 - u0, v1 - v0
        k = R.uniform(.6, .72) if R.random() < .5 else R.uniform(.28, .4)
        if w >= h:
            q = lambda s, t: (u0 + du * s, v0 + dv * t)
        else:
            q = lambda s, t: (u0 + du * t, v0 + dv * s)
        L, S = max(w, h), min(w, h)

        def strip(mat, s0, t0, s1, t1, h1, fine=True):
            a, b = q(s0, t0), q(s1, t1)
            self.patch(g, mat, P, a[0], a[1], b[0], b[1], th - .01, th + h1, fine)
        e = .28 / S
        strip('hull', k - .014 / L, e, k + .014 / L, 1 - e, .004)
        far = .28 / L if k > .5 else 1 - .28 / L
        a, b = sorted((far, k))
        strip('hull', a, e - .014 / S, b, e + .014 / S, .004)
        strip('hull', a, 1 - e - .014 / S, b, 1 - e + .014 / S, .004)
        # small raised strap on the short side of the scribe
        lo, hi = (k + .16 / L, 1 - .3 / L) if k > .5 else (.3 / L, k - .16 / L)
        if (hi - lo) * L > .3 and S > 1.0:
            c = R.uniform(.35, .6)
            strip(m, lo, c - .16 / S, hi, c + .16 / S, .06, False)
            for s in (lo + .09 / L, hi - .09 / L):
                self.bolt(g, P(*q(s, c), th + .06), n, .035, .025)

    def fitting(self, g, P, n, r, w, h, th, W, H):
        """Small functional item on a plate: hatch, louvre or raised service panel."""
        R = self.rng
        cu, cv = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
        k = R.choice(('panel', 'louvre', 'hatch'))
        a, b = min(w, 1.7) * 0.32, min(h, 1.7) * 0.32
        if k == 'panel':
            self.patch(g, 'armor2', P, cu - a / W, cv - b / H, cu + a / W, cv + b / H, th - .02, th + 0.05)
            for su in (-1, 1):
                self.bolt(g, P(cu + su * (a - .1) / W, cv, th + .05), n, 0.04, 0.025)
        elif k == 'louvre':
            self.patch(g, 'hull', P, cu - a / W, cv - b / H, cu + a / W, cv + b / H, th - .02, th + 0.015)
            c = max(3, int(2 * b / 0.16))
            for i in range(c):
                v = cv + (-b + 2 * b * (i + .5) / c) / H
                self.patch(g, 'dark', P, cu - a * .92 / W, v - .035 / H, cu + a * .92 / W, v + .035 / H, th, th + .07, True)
        else:
            rr = min(a, b) * 0.85
            c = P(cu, cv, th)
            self.tube(g, 'steel', c - n * .02, c + n * .06, rr, rr * .84, 28)
            self.cyl(g, 'armor2', c - n * .02, c + n * .04, rr * .82, None, 28)
            for i in range(6):
                t = i * math.pi / 3
                self.bolt(g, P(cu + math.cos(t) * rr * .65 / W, cv + math.sin(t) * rr * .65 / H, th + .04), n, .035, .02)

    def recess(self, g, P, n, r, w, h):
        """Open bay between plates: conduits and junction boxes."""
        R = self.rng
        u0, v0, u1, v1 = r
        long_u = w >= h
        c = max(2, int((h if long_u else w) / (0.3 * self.s)))
        for i in range(c):
            t = (i + 0.5) / c
            if R.random() < 0.22:
                continue
            rad = R.choice((0.05, 0.07, 0.09)) * self.s
            m = R.choice(('dark', 'steel', 'rubber', 'copper', 'dark'))
            if long_u:
                p, q = P(u0, v0 + (v1 - v0) * t, rad), P(u1, v0 + (v1 - v0) * t, rad)
            else:
                p, q = P(u0 + (u1 - u0) * t, v0, rad), P(u0 + (u1 - u0) * t, v1, rad)
            self.cyl(g, m, p, q, rad, None, 12, True)
        for _ in range(2):
            u, v = u0 + (u1 - u0) * R.uniform(.2, .7), v0 + (v1 - v0) * R.uniform(.15, .6)
            self.patch(g, R.choice(('armor2', 'dark')), P, u, v, u + (u1 - u0) * .18, v + (v1 - v0) * .25, 0, .22 * self.s)

    # -- scale cues
    def ladder(self, g, p0, p1, side, n, w=0.45):
        p0, p1, side, n = V(p0), V(p1), V(side).normalized(), V(n).normalized()
        for s in (-1, 1):
            o = side * s * w / 2 + n * 0.16
            self.cyl(g, 'steel', p0 + o, p1 + o, 0.028, None, 8, True)
        c = int((p1 - p0).length / 0.3)
        for i in range(c):
            q = p0.lerp(p1, (i + .5) / c) + n * 0.16
            self.cyl(g, 'steel', q - side * w / 2, q + side * w / 2, 0.02, None, 8, True)

    def rail(self, g, pts, up=(0, 0, 1), h=1.05, mat='accent'):
        up = V(up)
        pts = [V(p) for p in pts]
        for k in (0.55, 1.0):
            self.pipe(g, mat, [p + up * h * k for p in pts], 0.026, 8, 0.12)
        for a, b in zip(pts, pts[1:]):
            c = max(1, round((b - a).length / 1.3))
            for i in range(c + 1):
                q = a.lerp(b, i / c)
                self.cyl(g, mat, q, q + up * h, 0.026, None, 8, True)

    # -- output
    def finish(self, parents, prefix, bevel=0.03):
        objs = []
        for (g, mat, fine), bm in self.bms.items():
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            for f in bm.faces:
                f.smooth = True
            for e in bm.edges:
                e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(3.2) < math.radians(32)
            name = f"{prefix}_{g}_{mat}{'_fine' if fine else ''}"
            me = bpy.data.meshes.new(name)
            bm.to_mesh(me)
            bm.free()
            me.materials.append(self.mats[mat])
            o = bpy.data.objects.new(name, me)
            self.coll.objects.link(o)
            o.parent = parents[g]
            if not fine:
                b = o.modifiers.new('Bevel', 'BEVEL')
                b.width = bevel
                b.segments = 2
                b.limit_method = 'ANGLE'
                b.angle_limit = math.radians(32)
                b.use_clamp_overlap = True
                b.harden_normals = True
            objs.append(o)
        self.bms = {}
        return objs


def reset_collection(name):
    """Remove only what this kit made earlier under `name`."""
    c = bpy.data.collections.get(name)
    if c:
        for o in list(c.objects):
            d = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if d and d.users == 0 and isinstance(d, bpy.types.Mesh):
                bpy.data.meshes.remove(d)
    else:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def empty(name, coll, loc, parent=None, size=2.0, kind='ARROWS'):
    o = bpy.data.objects.new(name, None)
    o.empty_display_type = kind
    o.empty_display_size = size
    o.location = loc
    o.parent = parent
    coll.objects.link(o)
    return o
