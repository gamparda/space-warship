"""The crew: small people with big heads in ship's overalls, shaped as distance fields, meshed, put on bones.   blender -b --factory-startup --python crew.py -- OUTDIR [LOOK=dir for pictures]
Blender axes: z up, the person looks towards -y, its left hand is at +x. They are toys on purpose: a half real face is worse than none."""
import bpy, math, os, sys, time
import numpy as np
from mathutils import Vector as V, Matrix
F = np.float32; T0 = time.time()

# ------------------------------------------------------------------ distance fields; p is (n, 3)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def ball(p, c, r): return np.linalg.norm(p - F(c), axis=1) - r
def egg(p, c, r, rot=None):
    q = p - F(c); q = q @ F(rot) if rot is not None else q; r = F(r); k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / (r * r), axis=1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def cone(p, a, b, ra, rb, flat=None):          # a limb: round ends, thickness from ra to rb; flat: (axis, factor) makes it wider that way
    a, b = F(a), F(b); q = p - a; d = b - a
    if flat is not None: ax, f = F(flat[0]), flat[1]; s = (q @ ax); q = q - s[:, None] * ax * (1 - 1 / f)
    t = np.clip(q @ d / (d @ d), 0, 1); return np.linalg.norm(q - t[:, None] * d, axis=1) - (ra + (rb - ra) * t)
def slab(p, c, h, r=.004, rot=None):
    q = p - F(c); q = q @ F(rot) if rot is not None else q; q = np.abs(q) - (F(h) - r); return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
def mir(p): q = p.copy(); q[:, 0] = np.abs(q[:, 0]); return q

def nets(f, lo, hi, h, name=''):
    """surface nets: a mesh of quads through the zero of f"""
    lo, hi = F(lo), F(hi); n = np.ceil((hi - lo) / h).astype(int) + 1; ax = [lo[i] + h * np.arange(n[i], dtype=F) for i in range(3)]
    P = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); D = np.concatenate([f(P[i:i + 400000]) for i in range(0, len(P), 400000)]).reshape(n).astype(F); S = D < 0
    m = n - 1; C = np.zeros((*m, 3), F); W = np.zeros(m, F); g = np.stack(np.meshgrid(*[np.arange(k, dtype=F) for k in m], indexing='ij'), -1)
    co = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; at = lambda c: D[c[0]:c[0] + m[0], c[1]:c[1] + m[1], c[2]:c[2] + m[2]]
    for a in co:
        for e in range(3):
            if a[e]: continue
            b = list(a); b[e] = 1; da, db = at(a), at(b); x = (da < 0) != (db < 0); t = np.where(x, da / np.where(x, da - db, 1), 0); q = np.zeros((*m, 3), F); q[...] = F(a); q[..., e] += t; C += np.where(x[..., None], q, 0); W += x
    used = W > 0; idx = np.full(m, -1); idx[used] = np.arange(used.sum()); v = lo + h * (g[used] + C[used] / W[used][:, None]); Q = []
    for e in range(3):
        u, w = (e + 1) % 3, (e + 2) % 3; sl = [slice(1, -1)] * 3; sl[e] = slice(0, -1); s2 = list(sl); s2[e] = slice(1, None); A, B = S[tuple(sl)], S[tuple(s2)]; i = np.argwhere(A != B); i[:, u] += 1; i[:, w] += 1; ins = S[tuple(i.T)]
        du, dw = np.eye(3, dtype=int)[u], np.eye(3, dtype=int)[w]; q = np.stack([idx[tuple((i - o).T)] for o in (du + dw, dw, du * 0, du)], 1); q[~ins] = q[~ins][:, ::-1]; Q.append(q)
    Q = np.concatenate(Q); assert (Q >= 0).all(), name; return v, Q

# ------------------------------------------------------------------ one body for all; what differs is hair, cap, colours and size
H_ = 1.35; DROP = .055; HC = F((0, .0, 1.105 - DROP))
def person():
    d = F((.80, 0, -.60)); s = F((.112, .004, .735)); e = s + d * .135; h = e + F((d[0], -.12, d[2])) / np.linalg.norm((d[0], -.12, d[2])) * .125
    return {k: F(v) for k, v in dict(hips=(0, .0, .415), spine=(0, 0, .50), chest=(0, 0, .62), neck=(0, .0, .80), head=(0, 0, .83), top=(0, 0, 1.31), clav=(.02, 0, .745), arm=s, fore=e, hand=h, tip=h + (h - e) / .125 * .10, thigh=(.075, 0, .40), shin=(.080, -.004, .235), foot=(.082, .008, .075), toe=(.086, -.095, .02)).items()}
def body(J):
    def f(p0):
        p = mir(p0); s, e, h, t, k, a = (J[q] for q in ('arm', 'fore', 'hand', 'thigh', 'shin', 'foot')); d = smin(egg(p, (0, .0, .52), (.158, .138, .165)), egg(p, (0, .0, .69), (.118, .100, .125)), .10)
        d = smin(d, smin(cone(p, s, e, .056, .055), cone(p, e, h, .055, .058), .02), .045); d = smin(d, smin(cone(p, t, k, .080, .070), cone(p, k, a + F((0, 0, .06)), .070, .074), .02), .05); return smax(smax(d, .115 - p[:, 2], .012), np.where(np.linalg.norm(p - h, axis=1) < .09, (p - h) @ F((h - e) / .125), -9), .012)
    return f
def trim(J):          # a thick collar, cuffs, turn-ups, the zip, a badge
    g = body(J)
    def f(p0):
        p = mir(p0); e, h, a = J['fore'], J['hand'], J['foot']; r = np.sqrt(p[:, 0] ** 2 + p[:, 1] ** 2); d = np.hypot(r - .092, (p[:, 2] - .800) * .9) - .026; u = (h - e) / .125; o = p - h; t = o @ u; q = np.linalg.norm(o - t[:, None] * u, axis=1); d = np.minimum(d, np.hypot(q - .050, t) - .0165)
        o = p - F((a[0], a[1] - .001, .125)); d = np.minimum(d, np.hypot(np.hypot(o[:, 0], o[:, 1]) - .066, o[:, 2]) - .0165); d = np.minimum(d, smax(smax(g(p0) - .006, slab(p0, (0, -.10, .60), (.011, .16, .20), .005), .004), p0[:, 1], .004)); return np.minimum(d, smax(smax(g(p0) - .007, np.hypot(p0[:, 0] - .062, p0[:, 2] - .675) - .021, .004), p0[:, 1], .004))
    return f
def belt(J):
    g = body(J)
    def f(p): q = mir(p); d = smax(smax(g(p) - .012, -(g(p) + .004), .002), np.abs(p[:, 2] - .470) - .020, .008); d = np.minimum(d, slab(p, (0, -.150, .470), (.030, .014, .028), .009)); return np.minimum(d, slab(q, (.140, -.065, .455), (.028, .034, .036), .014, Matrix.Rotation(math.radians(35), 3, 'Z')))
    return f
def boots(J):
    def f(p):
        q = mir(p); c = float(J['foot'][0]); d = smin(cone(q, (c, .010, .115), (c, .010, .06), .060, .064), egg(q, (c + .004, -.045, .055), (.069, .100, .060)), .04); d = smax(d, .022 - q[:, 2], .010); sole = smax(egg(q, (c + .003, -.030, .02), (.077, .122, .12)), np.abs(q[:, 2] - .015) - .015, .010); return np.minimum(d, sole)
    return f
def hands(J):          # mittens
    e, h = J['fore'], J['hand']; u = V(h - e).normalized(); n = V((0, 1, 0)); n = (n - u * n.dot(u)).normalized(); M = F([-n, u.cross(n), u]).T
    def f(p): q = (mir(p) - h) @ M; d = smin(egg(q, (0, 0, .046), (.050, .040, .056)), cone(q, (0, 0, 0), (0, 0, .03), .040, .042), .02); d = smin(d, cone(q, (.034, -.006, .030), (.060, -.014, .058), .021, .019), .012); [d := smax(d, -cone(q, (x, .036, .078), (x, -.030, .118), .0035, .0035), .006) for x in (-.017, .010)]; return d
    return f
def skull(p): return smin(egg(p, (0, .004, .018), (.232, .212, .215)), egg(p, (0, -.010, -.075), (.222, .194, .140)), .10)
def head(J):
    def f(p0): p = mir(p0 - HC); d = skull(p); d = smin(d, egg(p, (0, -.208, -.060), (.018, .016, .014)), .018); d = smin(d, egg(p, (.232, .012, -.045), (.026, .036, .046)), .014); d = smax(d, -egg(p, (.262, .000, -.045), (.016, .022, .030)), .008); return smin(d, cone(p0, (0, 0, .78), (0, 0, .90), .070, .075), .03)
    return f
def on(x, z, rx, rz, th, turn=0.):          # something flat on the face
    def f(p0):
        p = mir(p0 - HC); X, Z = p[:, 0] - x, p[:, 2] - z; c, s = math.cos(turn), math.sin(turn); X, Z = X * c + Z * s, Z * c - X * s; e = (np.hypot(X / rx, Z / rz) - 1) * min(rx, rz); return smax(smax(np.abs(skull(p)) - th, e, min(th, .004)), p[:, 1], .001)
    return f
def smile(p0): p = mir(p0 - HC); r = np.hypot(p[:, 0], p[:, 2] + .078); return smax(smax(np.abs(skull(p)) - .0025, np.maximum(np.abs(r - .034) - .0042, p[:, 2] + .094 + 0 * r), .002), p[:, 1], .001)
def hair(style):
    def f(p0):
        p = p0 - HC; q = mir(p); X, Y_, Z = q[:, 0], q[:, 1], q[:, 2]; x = p[:, 0]; sk = skull(q); wave = .006 * np.sin(np.arctan2(p[:, 1], x) * 9 + 5 * Z)
        line = lambda pts: Z - np.interp(Y_, *pts); short = ([-.22, -.15, -.06, .0, .05, .2], [.105, .085, .030, -.010, -.060, -.120]); long = ([-.22, -.15, -.08, .0, .05, .2], [.100, .080, -.05, -.10, -.13, -.14])
        if style == 0:          # short, with a tuft
            d = smax(sk - .020 - wave * .5, -line(short), .016); d = smin(d, cone(p, (.02, -.06, .225), (-.045, -.10, .285), .034, .008), .030); d = smin(d, cone(p, (.0, .0, .23), (.05, .03, .290), .034, .008), .030)
        elif style == 1:          # a fringe swept to one side
            d = smax(sk - .024 - wave, -line(short), .016); d = smin(d, smax(sk - .036, np.maximum(np.hypot((x + .06) / 1.5, Z - .165) - .095, p[:, 1] + .03), .020), .015)
        elif style == 2:          # two buns
            d = smax(sk - .022 - wave * .6, -line(short), .016); d = smin(d, smax(sk - .030, np.maximum(np.hypot(X - .085, (Z - .150) * 1.1) - .070, q[:, 1] + .03), .018), .010); d = np.minimum(d, ball(q, (.155, .035, .215), .072) - wave * .5)
        else:          # a bob
            d = smax(sk - .026 - wave * .6, -line(long), .018); d = smin(d, smax(sk - .036, np.maximum(np.abs(Z - .125) - .050 - .015 * np.sin(x * 60), q[:, 1] + .04), .016), .012)
        return d
    return f
def cap(p0):          # a peaked cap for the officers
    p = p0 - HC; d = smax(skull(mir(p)) - .046, .085 - p[:, 2], .012); d = smin(d, egg(p, (0, .01, .172), (.275, .258, .066)), .03); peak = smax(egg(p, (0, -.165, .088), (.165, .125, .030)), -egg(p, (0, -.160, .055), (.20, .16, .040)), .008); return np.minimum(d, peak)
def headset(p0): p = p0 - HC; q = mir(p); d = np.maximum(np.abs(np.hypot(p[:, 0], p[:, 2] + .02) - .272) - .010, np.maximum(np.abs(p[:, 1] - .01) - .017, -.02 - p[:, 2])); d = np.minimum(d, cone(q, (.236, .010, -.045), (.268, .010, -.045), .050, .046)); d = np.minimum(d, smin(cone(p, (.255, -.02, -.075), (.165, -.195, -.120), .0075, .0075), ball(p, (.160, -.200, -.120), .017), .01)); return d

# ------------------------------------------------------------------ to Blender
MATS = ['suit', 'trim', 'boots', 'skin', 'hair', 'dark', 'shine', 'blush']
def obj(name, v, q, mat):
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], q.tolist()); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); [me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m)) for m in MATS]; me.polygons.foreach_set('material_index', [MATS.index(mat)] * len(me.polygons)); return o
def thin(o, tris):
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n > tris: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / n; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
def build():
    J = person(); t = time.time(); O = {}; c = HC; Q = lambda x, y, z: (x, y, z - DROP); A = Q(-.31, -.29, .82); B = Q(.31, .30, 1.47); face = (Q(-.16, -.25, .95), Q(.16, -.12, 1.22))
    for n, f, lo, hi, h, m, k in (('body', body(J), (-.42, -.18, .09), (.42, .18, .86), .0055, 'suit', 3600), ('trim', trim(J), (-.42, -.19, .08), (.42, .19, .86), .0045, 'trim', 2600), ('belt', belt(J), (-.22, -.20, .41), (.22, .20, .53), .0045, 'boots', 900), ('boots', boots(J), (-.18, -.18, -.01), (.18, .12, .20), .0045, 'boots', 1600), ('hands', hands(J), (-.46, -.14, .42), (.46, .12, .68), .0042, 'skin', 1500), ('head', head(J), A, B, .0065, 'skin', 3000),
        ('eyes', on(.086, -.032, .0245, .0375, .0065), *face, .0028, 'dark', 900), ('shine', on(.078, -.016, .0080, .0095, .0092), *face, .0020, 'shine', 240), ('brows', on(.088, .048, .024, .0060, .006, -.20), *face, .0024, 'hair', 300), ('blush', on(.142, -.088, .030, .018, .0040), Q(-.20, -.25, .98), Q(.20, -.10, 1.07), 0.0022, 'blush', 900), ('smile', smile, Q(-.06, -.25, .97), Q(.06, -.17, 1.03), .0018, 'dark', 300),
        *[('hair%d' % s, hair(s), Q(-.33, -.30, .92), Q(.33, .31, 1.48), .0065, 'hair', 2600) for s in range(4)], ('cap', cap, Q(-.33, -.34, 1.08), Q(.33, .32, 1.43), .0060, 'suit', 1500), ('headset', headset, Q(-.35, -.25, .94), Q(.35, .10, 1.42), .0050, 'boots', 1200)): O[n] = thin(obj(n, *nets(f, lo, hi, h, n), m), k)
    print('BODY', {k: sum(len(p.vertices) - 2 for p in o.data.polygons) for k, o in O.items()}, '%.0f s' % (time.time() - t)); return J, O

COL = dict(suit=(.045, .11, .25), trim=(.85, .30, .05), boots=(.045, .042, .05), skin=(.80, .47, .32), hair=(.09, .045, .025), dark=(.012, .008, .008), shine=(1, 1, 1), blush=(.86, .27, .22))
def look(O, out):
    """five of them in a row, and faces"""
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.45, .5, .58, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
    who = [(0, None, {}), (2, 'headset', dict(suit=(.42, .10, .05), trim=(.85, .80, .65), hair=(.36, .13, .04), skin=(.86, .55, .40))), (1, 'cap', dict(suit=(.03, .045, .09), trim=(.80, .55, .15), skin=(.36, .18, .10), hair=(.015, .012, .01))), (3, None, dict(suit=(.80, .80, .76), trim=(.10, .42, .40), hair=(.02, .018, .025), skin=(.82, .52, .36))), (0, 'headset', dict(suit=(.62, .36, .05), trim=(.10, .10, .12), hair=(.55, .36, .14), skin=(.88, .60, .47)))]
    for o in O.values(): o.hide_render = True
    for i, (h, x, c) in enumerate(who):
        T = {}
        for k, a in O.items():
            if k.startswith('hair') and k != 'hair%d' % h or k in ('cap', 'headset') and k != x or k.startswith('hair') and x == 'cap' and False: continue
            o = a.copy(); o.data = a.data.copy(); sc.collection.objects.link(o); o.hide_render = False; o.location = ((i - 2) * .86, 0, 0); o.rotation_euler[2] = (i - 2) * -.06
            for j, m in enumerate(MATS):
                if m not in T: q = T[m] = bpy.data.materials.new(m); q.use_nodes = True; b = q.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*({**COL, **c})[m], 1); b.inputs['Roughness'].default_value = dict(dark=.15, boots=.45, skin=.6, hair=.6).get(m, .8); b.inputs['Emission Color'].default_value = (1, 1, 1, 1); b.inputs['Emission Strength'].default_value = float(m == 'shine')
                o.data.materials[j] = T[m]
    me = bpy.data.meshes.new('floor'); me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); fl = bpy.data.objects.new('floor', me); sc.collection.objects.link(fl)
    for p, e, s in (((2.6, -3.4, 3.6), 220, 1.6), ((-3.4, -2., 2.2), 70, 2.), ((.3, 3., 3.2), 150, 1.2)): l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = s; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (V((0, 0, .8)) - V(p)).to_track_quat('-Z', 'Y').to_euler()
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
    for n, p, t, f, r in (('row', (.5, -6.4, 1.5), (0, 0, .70), 48, (1800, 800)), ('face', (.45, -2.1, 1.25), (-.02, 0, 1.0), 50, (1200, 800)), ('back', (-1., 5.6, 2.0), (0, 0, .70), 42, (1200, 800))): cam.location = p; cam.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.resolution_x, sc.render.resolution_y = r; sc.render.filepath = os.path.join(out, 'crew_%s.png' % n); bpy.ops.render.render(write_still=True)

# ------------------------------------------------------------------ bones, skin, one surface
SKEL = dict(hips=(None, 'hips', 'spine'), spine=('hips', 'spine', 'chest'), chest=('spine', 'chest', 'neck'), head=('chest', 'head', 'top'))          # bone: its parent, from, to
for q in 'LR': SKEL |= {'arm.' + q: ('chest', 'arm.' + q, 'fore.' + q), 'fore.' + q: ('arm.' + q, 'fore.' + q, 'hand.' + q), 'hand.' + q: ('fore.' + q, 'hand.' + q, 'tip.' + q), 'thigh.' + q: ('hips', 'thigh.' + q, 'shin.' + q), 'shin.' + q: ('thigh.' + q, 'shin.' + q, 'foot.' + q), 'foot.' + q: ('shin.' + q, 'foot.' + q, 'toe.' + q)}
FIX = dict(head='head', eyes='head', shine='head', brows='head', blush='head', smile='head', cap='head', headset='head', belt='hips', hands='hand', boots='foot', wrench='hand.R', cup='hand.R', tablet='hand.L')
def joints(J):
    P = {}
    for k, v in J.items():
        if k in ('arm', 'fore', 'hand', 'tip', 'thigh', 'shin', 'foot', 'toe'): P[k + '.L'] = V(v); P[k + '.R'] = V((-v[0], v[1], v[2]))
        elif k != 'clav': P[k] = V(v)
    return P
def bones(P):
    a = bpy.data.armatures.new('rig'); r = bpy.data.objects.new('rig', a); bpy.context.scene.collection.objects.link(r); bpy.context.view_layer.objects.active = r; bpy.ops.object.mode_set(mode='EDIT')
    for n, (up, h, t) in SKEL.items(): b = a.edit_bones.new(n); b.head = P[h]; b.tail = P[t]; b.parent = a.edit_bones[up] if up else None
    bpy.ops.object.mode_set(mode='OBJECT'); return r
def skin(o, name, P, r):
    me = o.data; v = np.zeros(len(me.vertices) * 3, F); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); G = {n: o.vertex_groups.new(name=n) for n in SKEL}; fix = 'head' if name.startswith('hair') else FIX.get(name)
    if fix in ('hand', 'foot'): [G['%s.%s' % (fix, q)].add([int(i) for i in np.flatnonzero((v[:, 0] > 0) == (q == 'L'))], 1, 'REPLACE') for q in 'LR']
    elif fix: G[fix].add(list(range(len(v))), 1, 'REPLACE')
    else:          # cloth: shared between the bones it lies near
        N = [n for n in SKEL if n != 'head']; D = np.stack([np.linalg.norm(v - (F(P[SKEL[n][1]]) + np.clip((v - F(P[SKEL[n][1]])) @ F(P[SKEL[n][2]] - P[SKEL[n][1]]) / (P[SKEL[n][2]] - P[SKEL[n][1]]).length_squared, 0, 1)[:, None] * F(P[SKEL[n][2]] - P[SKEL[n][1]])), axis=1) - (.055 if n in ('hips', 'spine', 'chest') else 0) for n in N], 1)
        for k, n in enumerate(N):
            if n.endswith('L'): D[v[:, 0] < 0, k] += .5
            if n.endswith('R'): D[v[:, 0] > 0, k] += .5
            if n.startswith('foot'): D[:, k] += .06
            if n.startswith('hand'): D[:, k] += .02
        W = np.exp(-(D - D.min(1, keepdims=True)) / .016); W[W < .04] = 0; W /= W.sum(1, keepdims=True)
        for k, n in enumerate(N): [G[n].add([int(i)], float(W[i, k]), 'REPLACE') for i in np.flatnonzero(W[:, k])]
    o.parent = r; m = o.modifiers.new('rig', 'ARMATURE'); m.object = r
def slots(o, shade):          # which colour a face has, and how much light its hollows get, are written into the corners: one surface, one material
    me = o.data; n = len(me.loops); s = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', s); lt = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); vi = np.zeros(n, np.int32); me.loops.foreach_get('vertex_index', vi); v = np.zeros(len(me.vertices) * 3, F); me.vertices.foreach_get('co', v); no = np.zeros(len(me.vertices) * 3, F); me.vertices.foreach_get('normal', no); v, no = v.reshape(-1, 3), no.reshape(-1, 3)
    ao = np.ones(len(v), F)
    for h in (.02, .05, .10): ao -= np.clip(h - shade(v + no * h), 0, h) / h * .30
    c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); a = np.ones((n, 4), F); a[:, 0] = np.repeat(s, lt) / 8 + .0625; a[:, 1] = np.clip(ao, .15, 1)[vi]; c.data.foreach_set('color', a.ravel()); me.materials.clear(); me.materials.append(bpy.data.materials.get('crew') or bpy.data.materials.new('crew')); me.polygons.foreach_set('material_index', [0] * len(me.polygons))

# ------------------------------------------------------------------ how they move: hips, back, head in degrees; hands and feet are told where to be, the limbs follow
FPS = 30; Q = lambda *a: (Matrix.Rotation(math.radians(a[2]), 3, 'Z') @ Matrix.Rotation(math.radians(a[1]), 3, 'Y') @ Matrix.Rotation(math.radians(a[0]), 3, 'X')); S, C = (lambda t: math.sin(2 * math.pi * t)), (lambda t: math.cos(2 * math.pi * t))
def reach(a, b, l1, l2, pole):          # two bones from a to b, bent towards pole: their directions
    d = b - a; L = min(max(d.length, abs(l1 - l2) + .004), (l1 + l2) * .998); d = d.normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); n = (pole - d * pole.dot(d)).normalized(); m = a + d * x + n * math.sqrt(max(l1 * l1 - x * x, 0)); return (m - a).normalized(), (a + d * L - m).normalized()
def solve(P, p):
    R, X = {}, {}; hip = P['hips'] + V(p.get('at', (0, 0, 0))); R['hips'] = Q(*p.get('hips', (0, 0, 0))); X['hips'] = hip; at = lambda n, up: X[up] + R[up] @ (P[SKEL[n][1]] - P[SKEL[up][1]])
    for n, up in (('spine', 'hips'), ('chest', 'spine'), ('head', 'chest')): X[n] = at(n, up); R[n] = R[up] @ Q(*p.get(n, (0, 0, 0)))
    for q, s in (('L', 1), ('R', -1)):
        for a, b, c, up, tgt, pole in (('arm', 'fore', 'hand', 'chest', p['hand' + q], V((s * .9, .5, -.4))), ('thigh', 'shin', 'foot', 'hips', p.get('foot' + q, (0, 0, 0)), R['hips'] @ V((s * p.get('knee', .15), -1, .05)))):
            a, b, c = a + '.' + q, b + '.' + q, c + '.' + q; X[a] = at(a, up); ra, rb = P[SKEL[a][2]] - P[SKEL[a][1]], P[SKEL[b][2]] - P[SKEL[b][1]]
            t = V(tgt[:3]) + (P[c] if a[0] == 't' else V((0, 0, 0))); t = X['chest'] + R['chest'] @ (V(tgt[:3]) - P['chest']) if a[0] == 'a' and not p.get('fixed') else t; u, f = reach(X[a], t, ra.length, rb.length, pole)
            R[a] = (R[up] @ ra).rotation_difference(u).to_matrix() @ R[up]; X[b] = X[a] + R[a] @ ra; R[b] = (R[a] @ rb).rotation_difference(f).to_matrix() @ R[a]; X[c] = X[b] + R[b] @ rb; w = tgt[3:] or (0, 0, 0); R[c] = R[b] @ Q(*w) if a[0] == 'a' else (R['hips'] if p.get('hang') else Matrix.Identity(3)) @ Q(*w)
    return R, X
def rest(y=0., x=.205, z=.505): return dict(handL=(x, -.02 + y, z), handR=(-x, -.02 - y, z))
def step(t, a, up, duty=.5):          # one foot: back along the floor, then through the air; how far, how high, how it tips
    t %= 1
    if t < duty: k = t / duty; return (0, -a + 2 * a * k, 0, 16 * max(0, 1 - k * 5) * -1 + 26 * max(0, k * 4 - 3) * 1)
    k = (t - duty) / (1 - duty); e = k * k * (3 - 2 * k); return (0, a - 2 * a * e, up * math.sin(math.pi * k), 26 * (1 - e) - 16 * e)
def f_walk(t, a=.120, up=.050, lean=3, bob=.010, arm=.085, duty=.56):
    l, r = step(t, a, up, duty), step(t + .5, a, up, duty); return dict(at=(.012 * S(t + .1), 0, bob * C(2 * t + .1) - .012), hips=(lean, 3 * S(t + .1), -7 * C(t)), chest=(0, -2 * S(t + .1), 12 * C(t)), head=(-lean, -2 * S(t), -5 * C(t)), handL=(.200, .02 + arm * C(t), .515 + .02 * abs(C(t))), handR=(-.200, .02 - arm * C(t), .515 + .02 * abs(C(t))), footL=(l[0], l[1], l[2], l[3], 0, 0), footR=(r[0], r[1], r[2], r[3], 0, 0))
def f_run(t): p = f_walk(t, .165, .11, 12, .022, .11, .38); p['at'] = (0, 0, -.018 + .030 * abs(S(t + .16))); p['handL'] = (.185, -.05 + .13 * C(t), .60 - .05 * C(t)); p['handR'] = (-.185, -.05 - .13 * C(t), .60 + .05 * C(t)); return p
def f_idle(t): b = S(2 * t); return dict(at=(.010 * S(t), 0, -.006 + .003 * b), hips=(0, 1.2 * S(t), 0), chest=(-1.2 * b, -1.6 * S(t), 0), head=(1.5 * b, 0, 7 * S(t + .2)), **rest(.006 * b))
def f_look(t): k = max(-1, min(1, 2.2 * S(t))); return dict(at=(.014 * k, 0, -.006), hips=(0, 1.5 * k, 3 * k), chest=(-2, -2 * k, 8 * k), head=(-4, 0, 30 * k), handL=(.165, -.055, .50, 0, 0, 0), handR=(-.165, -.055, .50))
SEAT = .125          # the hips on a seat: the seat itself is .45 above the floor, and .125 lower are the hips when standing
def f_sit(t, y=0): a, b = 9 * S(t), 9 * S(t + .37); up = .535 - .415; return dict(at=(0, .02, up), hips=(-3, 0, 0), chest=(4 + S(2 * t), 0, 2 * S(t)), head=(-2, 3 * S(t), 9 * S(t + .3)), handL=(.115, -.165, .535), handR=(-.115, -.165, .535), hang=True, footL=(.012, -.165 - .0022 * a, .285, a * 1.2, 0, 0), footR=(-.012, -.165 - .0022 * b, .285, b * 1.2, 0, 0))
def f_type(t): p = f_sit(t); k = lambda f, o: .014 * max(0, S(f * t + o)); p |= dict(chest=(7, 0, 3 * S(t)), head=(3 + 2 * S(3 * t), 0, 10 * S(t + .1)), handL=(.100 + .03 * S(2 * t), -.235, .625 + k(7, 0), -10, 0, 0), handR=(-.100 + .03 * S(t + .3), -.235, .625 + k(8, .4), -10, 0, 0)); return p
def f_eat(t): p = f_sit(t); k = max(0, S(t)) ** .6 if S(t) > 0 else 0; e = k * k * (3 - 2 * k); p |= dict(chest=(9 - 4 * e, 0, 0), head=(8 - 8 * e + 2.5 * S(6 * t) * (S(t) < 0), 0, 0), handL=(.105, -.225, .620), handR=(-.115 + .055 * e, -.225 - .02 * e, .620 + .150 * e, -20 * e, 0, 0)); return p
def f_press(t): k = .5 + .5 * S(2 * t); m = .5 + .5 * S(3 * t + .2); return dict(at=(.01 * S(t), .0, -.006), hips=(3, 0, 0), chest=(2, 0, 6 * S(t)), head=(-6, 0, 12 * S(t)), handL=(.085 + .05 * S(t), -.205 - .02 * k, .71 + .03 * S(t + .3), -30, 0, 0), handR=(-.095 + .04 * S(t + .4), -.205 - .02 * m, .69 + .04 * S(t), -30, 0, 0))
def f_fix(t): k = S(t); return dict(at=(0, .015, -.115), hips=(22, 0, 0), chest=(10, 0, 5 * k), head=(-8, 4 * k, 0), handL=(.12, -.205, .56), handR=(-.075 + .035 * k, -.215, .60 + .035 * C(t), 0, 25 * k, 0), footL=(.03, -.045, 0, 0, 0, 12), footR=(-.03, .035, 0, 0, 0, -12), knee=.5)
def f_wave(t): k = S(2 * t); return dict(f_idle(t), handR=(-.235 - .035 * k, -.05, .90, 0, 18 * k, 0), head=(-4, 6 + 2 * k, 0), chest=(0, 3, 0))
def f_salute(t): return dict(f_idle(t), handR=(-.215, -.135, .955, 0, -35, 0), head=(-3, 0, 0), chest=(-4, 0, 0), hips=(0, 0, 0))
def f_brace(t): a, b = S(3 * t), S(2 * t + .2); return dict(at=(.02 * a, 0, -.045 + .006 * b), hips=(8, 4 * a, 0), chest=(4, -6 * a, 4 * b), head=(-6, 5 * b, 8 * a), handL=(.255, -.09 + .02 * a, .66), handR=(-.255, -.09 - .02 * b, .66), footL=(.05, -.03, 0, 0, 0, 10), footR=(-.05, .03, 0, 0, 0, -10), knee=.4)
def f_sleep(t): b = S(t); return dict(at=(0, 0, 0), hips=(0, 0, 0), chest=(-1.5 * b, 0, 0), head=(4 + b, 0, 14), **rest(0, .185, .50))
def f_tablet(t): return dict(f_idle(t), handL=(.075, -.175, .625, -25, 0, 0), handR=(-.055 + .02 * S(3 * t), -.205, .655 + .015 * S(2 * t), -25, 0, 0), head=(14, 0, 3 * S(t)), chest=(4, 0, 0))
def f_drink(t): e = max(0, S(t)); e = e * e * (3 - 2 * e); return dict(f_idle(t), handR=(-.115 + .06 * e, -.175 - .03 * e, .615 + .165 * e, -25 * e, 0, 0), head=(-9 * e, 0, 0))
CLIPS = dict(idle=(f_idle, 3.6), walk=(f_walk, .80), run=(f_run, .46), look=(f_look, 5.), sit=(f_sit, 4.), type=(f_type, 3.), eat=(f_eat, 3.2), press=(f_press, 3.4), fix=(f_fix, 1.1), wave=(f_wave, 1.6), salute=(f_salute, 3.), brace=(f_brace, 1.3), sleep=(f_sleep, 4.6), tablet=(f_tablet, 4.), drink=(f_drink, 4.4))
def pose(r, P, p, f=None):
    R, X = solve(P, p)
    for n, (up, h, t) in SKEL.items():
        b = r.pose.bones[n]; M = r.data.bones[n].matrix_local.to_3x3(); L = (R[up].inverted() if up else Matrix.Identity(3)) @ R[n]; b.rotation_mode = 'QUATERNION'; q = (M.inverted() @ L @ M).to_quaternion()
        if f and q.dot(b.rotation_quaternion) < 0: q.negate()
        b.rotation_quaternion = q
        if f is not None: b.keyframe_insert('rotation_quaternion', frame=f)
        if not up:
            b.location = M.inverted() @ (X[n] - P[n])
            if f is not None: b.keyframe_insert('location', frame=f)
def clips(r, P):
    r.animation_data_create()
    for n, (g, T) in CLIPS.items():
        a = bpy.data.actions.new(n); r.animation_data.action = a; k = round(T * FPS / 2)
        for i in range(k + 1): pose(r, P, g(i / k % 1 if i < k else 0), i * 2 + 1)
        a.use_fake_user = True; tr = r.animation_data.nla_tracks.new(); tr.name = n; tr.strips.new(n, 1, a); tr.mute = True
    r.animation_data.action = None
def moves(r, P, O, W, out):
    """a sheet of what they do: four moments of every clip"""
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'VERTEX'; sc.display.shading.show_cavity = True; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (2.6, -3.6, 1.2); cam.rotation_euler = (V((0, 0, .66)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 72; sc.render.resolution_x, sc.render.resolution_y = 260, 300
    for o in O.values():
        try: o.hide_render = o.name not in ('crew', 'hair0', 'headset')
        except ReferenceError: continue
        if not o.hide_render or o.name in W: a = o.data.color_attributes['Col']; b = np.zeros(len(a.data) * 4, F); a.data.foreach_get('color', b); b = b.reshape(-1, 4); s = (b[:, 0] * 8).astype(int); g = b[:, 1:2].copy(); b[:, :3] = F([COL.get(m, (.5, .5, .5)) for m in MATS])[s] * g; b[:, 3] = 1; a.data.foreach_set('color', b.ravel())
    for n, (g, T) in CLIPS.items():
        for k, w in dict(fix='wrench', drink='cup', tablet='tablet').items(): bpy.data.objects[w].hide_render = n != k
        for i in range(4): pose(r, P, g(i / 4)); sc.render.filepath = os.path.join(out, 'm_%s_%d.png' % (n, i)); bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; J, O = build(); P = joints(J); h = P['hand.R'].lerp(P['tip.R'], .5)
    c = h + V((.0, -.055, .0)); W = {}          # what they hold, where the hand is when the arms stand off
    W['wrench'] = (lambda p: smax(np.minimum(cone(p, c + V((0, .06, 0)), c + V((0, -.09, 0)), .012, .012), np.maximum(np.abs(np.hypot(p[:, 1] - c.y + .115, p[:, 2] - c.z) - .024) - .010, np.abs(p[:, 0] - c.x) - .009)), -slab(p, c + V((0, -.145, 0)), (.03, .024, .011)), .003), c - V((.05, .17, .05)), c + V((.05, .09, .05)), .003, 'steel', 500)
    W['cup'] = (lambda p: np.minimum(smax(smax(np.hypot(p[:, 0] - c.x, p[:, 1] - c.y) - .036, np.abs(p[:, 2] - c.z) - .042, .006), -np.maximum(np.hypot(p[:, 0] - c.x, p[:, 1] - c.y) - .030, c.z - .032 - p[:, 2]), .003), 9), c - V((.05, .05, .06)), c + V((.05, .05, .06)), .003, 'steel', 500)
    d = V((-c.x - .03, c.y - .03, c.z + .01)); W['tablet'] = (lambda p: np.minimum(slab(p, d, (.075, .060, .007), .006), 9), d - V((.09, .08, .02)), d + V((.09, .08, .02)), .0035, 'boots', 300)
    MATS.append('steel') if 'steel' not in MATS else None
    for n, (f, lo, hi, q, m, k) in W.items(): O[n] = thin(obj(n, *nets(f, lo, hi, q, n), 'shine' if m == 'steel' else m), k)
    if os.environ.get('LOOK') and not os.environ.get('MOVES'): [O.pop(n) for n in W]; look(O, os.environ['LOOK']); sys.exit()
    r = bones(P); B, T, H = body(J), trim(J), head(J); shade = lambda p: np.minimum(np.minimum(B(p), T(p)), np.minimum(H(p), boots(J)(p)))
    for n, o in O.items(): slots(o, shade if n not in W else (lambda p: np.full(len(p), 9, F)))
    one = [o for n, o in O.items() if not n.startswith('hair') and n not in ('cap', 'headset') and n not in W]
    for n, o in O.items(): skin(o, n, P, r)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in one]; bpy.context.view_layer.objects.active = O['body']; bpy.ops.object.join(); O['body'].name = O['body'].data.name = 'crew'
    clips(r, P); out = sys.argv[sys.argv.index('--') + 1]
    if os.environ.get('MOVES'): moves(r, P, O, W, os.environ['MOVES']); sys.exit()
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'crew.glb'), export_format='GLB', export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=False, export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_yup=True, export_apply=False, export_def_bones=False, export_optimize_animation_size=True)
    print('CREW %d corners, %.1f MB, %.0f s' % (sum(len(o.data.loops) for o in bpy.data.objects if o.type == 'MESH'), os.path.getsize(os.path.join(out, 'crew.glb')) / 1e6, time.time() - T0))
