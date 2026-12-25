"""Walkable rooms: bridge, corridor, reactor hall -> game meshes with baked light.
blender -b --factory-startup --python interior.py -- OUTDIR      (ROOM=Bridge|Corridor|Reactor, LM=1024 SPP=16 for a rough light map)
Metres; +X to the bow, Z up. The light map holds three lamp groups the game can dim on its own: R white lamps, G red emergency lamps, B screens and the core."""
import functools, json, math, os, sys, time
print = functools.partial(print, flush=True)
ROOM = os.environ.get('ROOM', 'Bridge'); os.environ['PART'] = 'none'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector as V
import export_game as X
from export_game import kit, part, bake_ao, sc, OUT, GAME

IDS = ['armor', 'armor2', 'hull', 'deck', 'steel', 'dark', 'copper', 'rubber', 'accent', 'hazard', 'lamp', 'red', 'glow', 'core', 'grille', 'seat', 'suit', 'visor']
ALB = [(.40, .40, .38), (.13, .14, .15), (.055, .06, .066), (.09, .092, .095), (.42, .42, .43), (.11, .11, .12), (.55, .27, .14), (.025, .025, .027), (.55, .16, .04), (.5, .3, .04), (.8, .8, .8), (.3, .02, .01), (.05, .3, .4),
       (.3, .5, .8), (.05, .052, .056), (.10, .05, .03), (.34, .33, .30), (.02, .02, .02)]
MAT = {}
for i, k in enumerate(IDS): m = bpy.data.materials.new('INT_' + k); MAT[k] = m; X.name2id[m.name] = i
for a, b in (('white', 'armor'), ('glass', 'dark'), ('metal', 'steel')): MAT[a] = MAT[b]
A = dict(screens=[], lamps=[], floors=[], rings=[], blocks=[], posts=[], doors=[], vents=[], beacons=[])
R2 = lambda v: [round(float(q), 3) for q in v]
G3 = lambda v: [round(float(v[0]), 3), round(float(v[2]), 3), round(float(-v[1]), 3)]
S = 'S'
c = kit.reset_collection('INT'); out = bpy.data.collections.new('OUTI'); sc.collection.children.link(out)
root = kit.empty('R', c, (0, 0, 0)); K = kit.Kit(c, MAT, {'Bridge': 5, 'Corridor': 8, 'Reactor': 11, 'Parts': 2}[ROOM])
at = lambda x, y, z=0., yaw=0.: Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')


def wall(q, outside, mat='armor', size=(.7, 1.7), alt=('armor2', .3), back=True, t=.05):
    """Backing plus irregular plates that face away from `outside`."""
    a, b, c_, d = (V(p) for p in q); n = (c_ - a).cross(d - b).normalized(); ce = (a + b + c_ + d) / 4
    if n.dot(ce - V(outside)) < 0: n = -n
    if back: K.loft(S, 'hull', [[p - n * .12 for p in (a, b, c_, d)], [a, b, c_, d]])
    K.plates(S, q, outside, mat, t, .025, size, skip=.05, bolts=0, extras=0, cut=0, alt=alt)


def strip(p0, p1, n, w=.14, mat='lamp', frame=True):
    """Light strip in a recessed channel."""
    p0, p1, n = V(p0), V(p1), V(n).normalized(); d = (p1 - p0).normalized(); s = d.cross(n).normalized(); L = (p1 - p0).length; ce = (p0 + p1) / 2; rot = Matrix((d, s, n)).transposed()
    if frame:
        for k in (-1, 1): K.box(S, 'steel', ce + s * k * (w / 2 + .025) + n * .03, (L + .06, .04, .09), rot)
    K.box(S, mat, ce + n * .012, (L, w, .024), rot, fine=True)
    if mat == 'lamp': A['lamps'].append(dict(p=G3(K.xf @ (ce + n * .3)), n=G3(K.xf.to_3x3() @ n), l=round(L, 2)))


def screen(p, n, up, w, h, kind, depth=.07):
    p, n, up = V(p), V(n).normalized(), V(up); r = up.cross(n).normalized(); u = n.cross(r); rot = Matrix((r, u, n)).transposed()
    K.box(S, 'dark', p - n * depth / 2, (w + .1, h + .1, depth), rot); K.box(S, 'rubber', p + n * .002, (w + .02, h + .02, .006), rot, fine=True)
    for k in (-1, 1): K.box(S, 'steel', p + r * k * (w / 2 + .03) + n * .004, (.03, h + .1, .02), rot, fine=True)
    x3 = K.xf.to_3x3(); A['screens'].append(dict(p=G3(K.xf @ (p + n * .012)), n=G3(x3 @ n), u=G3(x3 @ u), w=w, h=h, k=kind))


def keys(o, r, u, n, w, h, nx, ny):
    """A field of small buttons, some lit."""
    rot = Matrix((r, u, n)).transposed()
    for i in range(nx):
        for j in range(ny):
            if K.rng.random() < .16: continue
            m = K.rng.choice(('dark', 'dark', 'dark', 'steel', 'glow', 'accent', 'armor')); K.box(S, m, o + r * ((i + .5) / nx - .5) * w + u * ((j + .5) / ny - .5) * h + n * .008, (w / nx * .7, h / ny * .62, .016), rot, fine=True)


def console(x, y, yaw, w=1.9, kinds=('sys', 'log'), z=0., crew=True, low=False):
    """Desk facing local +X; the operator sits behind it."""
    K.xf = at(x, y, z, yaw); h = .98
    K.loft(S, 'armor2', [[(.0, s * w / 2, 0), (.62, s * w / 2, 0), (.62, s * w / 2, h - .02), (.40, s * w / 2, h - .02), (-.18, s * w / 2, .74), (-.18, s * w / 2, .66), (.0, s * w / 2, .6)] for s in (-1, 1)])
    for s in (-1, 1): K.loft(S, 'armor', [[(-.06, y_, 0), (.68, y_, 0), (.68, y_, h + .05), (.38, y_, h + .05), (-.24, y_, .80), (-.24, y_, .62), (-.06, y_, .55)] for y_ in (s * w / 2, s * (w / 2 + .07))])
    K.box(S, 'grille', (.0, 0, .3), (.03, w * .8, .4)); strip((-.02, -w * .4, .56), (-.02, w * .4, .56), (-1, 0, -.3), .03, 'glow', False)
    u = V((.58, 0, .22)).normalized(); n = V((-u.z, 0, u.x)); r = V((0, -1, 0)); o = V((.1, 0, .86))
    for k in (-1, 0, 1): keys(o + r * k * w * .3, r, u, n, w * .26, .36, 9, 6)
    K.pipe(S, 'rubber', [(.55, w * .3, .3), (.8, w * .3, .3), (.8, w * .3, .02)], .03)
    m = len(kinds); sw = (w - .1) / m - .06; hh = min(.52, sw * .62)
    for i, k in enumerate(kinds): screen((.46, (i - (m - 1) / 2) * -(sw + .06), h + .04 + hh / 2 - (.12 if low else 0)), (-1, 0, .28), (.28, 0, 1), sw, hh, k)
    K.box(S, 'dark', (.52, 0, h + .04), (.1, w * .6, .2))
    A['blocks'].append(block((-.1, .72), (-w / 2 - .07, w / 2 + .07)))
    if crew: chair(-.72, 0, True)
    K.xf = Matrix.Identity(4)


def block(xs, ys):
    p = [K.xf @ V((a, b, 0)) for a in xs for b in ys]; return [round(min(q.x for q in p), 3), round(max(q.x for q in p), 3), round(min(-q.y for q in p), 3), round(max(-q.y for q in p), 3)]


def chair(x, y, crew=False, big=False):
    """Seat facing local +X, with a figure in a pressure suit."""
    b = K.xf.copy(); K.xf = b @ Matrix.Translation((x, y, 0)); e = 1.12 if big else 1.
    K.cyl(S, 'steel', (0, 0, 0), (0, 0, .05), .3 * e, .26 * e, 24); K.cyl(S, 'dark', (0, 0, .05), (0, 0, .36), .07, None, 20); K.box(S, 'dark', (0, 0, .38), (.44 * e, .44 * e, .06))
    K.loft(S, 'seat', [[(-.27 * e, s * .25 * e, .42), (.27 * e, s * .25 * e, .44), (.31 * e, s * .24 * e, .49), (.26 * e, s * .22 * e, .54), (-.24 * e, s * .22 * e, .51)] for s in (-1, 1)])
    for i in range(3): K.loft(S, 'seat', [[(-.24 - .05 * i, s * (.24 - .02 * i) * e, .54 + .22 * i * e), (-.17 - .05 * i, s * (.21 - .02 * i) * e, .55 + .22 * i * e), (-.215 - .05 * i, s * (.21 - .02 * i) * e, .745 + .22 * i * e), (-.29 - .05 * i, s * (.24 - .02 * i) * e, .74 + .22 * i * e)] for s in (-1, 1)])
    K.loft(S, 'dark', [[(-.36 - z * .2, s * w, .42 + z), (-.29 - z * .2, s * w, .42 + z), (-.29 - z * .2, -s * w, .42 + z), (-.36 - z * .2, -s * w, .42 + z)] for z, w, s in ((0, .2 * e, 1), (.45, .23 * e, 1), (.8 * e, .15 * e, 1))])
    for s in (-1, 1):
        K.box(S, 'dark', (-.1, s * .30 * e, .58), (.06, .05, .28)); K.box(S, 'armor2', (.03, s * .31 * e, .74), (.46 * e, .09, .05))
        if big: K.box(S, 'dark', (.24, s * .32 * e, .79), (.2, .13, .06)); keys(V((.24, s * .32 * e, .82)), V((0, -1, 0)), V((1, 0, 0)), V((0, 0, 1)), .11, .18, 3, 5)
    if crew:
        w0 = K.xf @ V((0, 0, 0)); A['posts'].append([round(w0.x, 3), round(-w0.y, 3), .25])
        J = lambda p, r, m='suit': ball(p, r, m)
        rg = lambda ce, rx, ry, z: [(ce + rx * math.cos(t), ry * math.sin(t), z) for t in (i * math.pi / 8 for i in range(16))]
        K.loft(S, 'suit', [rg(-.07, .13, .17, .53), rg(-.08, .14, .18, .62), rg(-.10, .125, .165, .75), rg(-.12, .15, .20, .92), rg(-.13, .145, .215, 1.04), rg(-.13, .09, .13, 1.12), rg(-.12, .075, .085, 1.17)])
        K.box(S, 'armor2', (-.29, 0, .92), (.12, .3, .36), taper=(.9, .85)); K.box(S, 'accent', (-.10, .225, 1.03), (.09, .03, .06))
        for s in (-1, 1):
            hip, kn, an = (.0, s * .10, .60), (.40, s * .13, .62), (.44, s * .13, .14); sh, el, wr = (-.12, s * .235, 1.03), (.04, s * .29, .80), (.33, s * .20, .88)
            for p, q, r0, r1 in ((hip, kn, .092, .072), (kn, an, .068, .05), (sh, el, .062, .052), (el, wr, .05, .038)): K.cyl(S, 'suit', p, q, r0, r1, 14)
            J(kn, .08, 'armor2'); J(sh, .078); J(el, .057, 'armor2'); K.box(S, 'rubber', (.49, s * .13, .06), (.28, .1, .12), taper=(.8, .8)); K.box(S, 'rubber', (.39, s * .195, .885), (.13, .085, .04))
        J((-.095, 0, 1.30), .145); ball((-.045, 0, 1.30), .118, 'visor'); K.tube(S, 'steel', (-.12, 0, 1.15), (-.12, 0, 1.19), .115, .08, 24)
        for s in (-1, 1): K.cyl(S, 'dark', (-.10, s * .13, 1.30), (-.10, s * .165, 1.30), .045, None, 14)
    K.xf = b


def ball(p, r, m):
    p = V(p); K.loft(S, m, [[p + V((math.sin(a) * math.cos(t), math.sin(a) * math.sin(t), -math.cos(a))) * r for t in (i * math.pi / 8 for i in range(16))] for a in (.15, .5, .85, 1.2, 1.57, 1.94, 2.29, 2.64, 2.99)])


def rail(pts, z, h=1.0):
    for a, b in zip(pts, pts[1:]):
        a, b = V((*a, z)), V((*b, z)); L = (b - a).length; n = max(1, round(L / 1.05))
        K.cyl(S, 'steel', a + V((0, 0, h)), b + V((0, 0, h)), .028, None, 12); K.cyl(S, 'dark', a + V((0, 0, h * .55)), b + V((0, 0, h * .55)), .014, None, 8)
        for i in range(n + 1): p = a.lerp(b, i / n); K.box(S, 'dark', p + V((0, 0, h / 2)), (.045, .045, h)); K.box(S, 'steel', p + V((0, 0, .02)), (.13, .13, .04))
        K.loft(S, 'armor2', [[a + V((0, 0, .02)), b + V((0, 0, .02)), b + V((0, 0, .14)), a + V((0, 0, .14))], [p + (b - a).cross(V((0, 0, 1))).normalized() * .02 for p in (a + V((0, 0, .02)), b + V((0, 0, .02)), b + V((0, 0, .14)), a + V((0, 0, .14)))]])


def frame(x, w=2.3, h=2.55, d=1.):
    """Door surround through a bulkhead, centred on x."""
    d += .03                                             # proud of the plates on the wall beside it
    for s in (-1, 1): K.loft(S, 'armor2', [[(x_, s * w / 2, 0), (x_, s * (w / 2 + .45), 0), (x_, s * (w / 2 + .45), h + .4), (x_, s * (w / 2 - .35), h + .4), (x_, s * (w / 2 - .35), h), (x_, s * w / 2, h - .4)] for x_ in (x - d, x + d)])
    K.box(S, 'armor2', (x, 0, h + .2), (2 * d, w - .7, .4));          # between the two side pieces, which reach round the corner
    K.box(S, 'deck', (x, 0, -.06), (2 * d, w + .8, .12))
    for e in (-1, 1):
        for s in (-1, 1): K.box(S, 'hazard', (x + e * (d + .01), s * (w / 2 + .1), 1.2), (.02, .14, 2.2)); strip((x + e * (d - .3), s * (w / 2 - .005), .3), (x + e * (d - .3), s * (w / 2 - .005), 2.0), (0, -s, 0), .05)
        K.box(S, 'red', (x + e * (d + .03), 0, h + .28), (.05, .5, .07), fine=True)
    A['doors'].append([round(x, 3), w, h]); A['floors'].append([x - d - .37, x + d + .37, -w / 2, w / 2, 0, 0])


def beacon(p, n=(0, 0, -1)):
    p, n = V(p), V(n); K.cyl(S, 'dark', p, p + n * .06, .11, None, 20); K.cyl(S, 'red', p + n * .06, p + n * .17, .065, .05, 16, fine=True); A['beacons'].append(G3(p + n * .14))


def duct(p0, p1, r, m='dark', every=1.5):
    p0, p1 = V(p0), V(p1); K.cyl(S, m, p0, p1, r, None, 20); L = (p1 - p0).length; d = (p1 - p0) / L
    for i in range(int(L / every) + 1): q = p0 + d * min(L - .06, i * every); K.cyl(S, 'steel', q, q + d * .06, r * 1.18, None, 20)


# ------------------------------------------------------------------ bridge
def bridge():
    H = 4.9
    # plan of the glass front, and the sill and header that hold it
    F = [(12.5, -9.), (17.6, -6.6), (20.2, -2.3), (20.2, 2.3), (17.6, 6.6), (12.5, 9.)]; sill, top = -.6, 3.75
    lean = [(p[0] - 1.5, p[1] * .86) for p in F]
    for (a, b, c0, d0) in zip(F, F[1:], lean, lean[1:]):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; o = V((mx - 8, my, 0)).normalized() * 4
        wall([(*a, -1.), (*b, -1.), (*b, sill), (*a, sill)], (mx + o.x, my + o.y, -.5), 'armor2', (.8, 1.6), ('armor', .25))
        q = lambda p, t, z: (p[0] + (mx - p[0]) * 0 - o.x * t / 4, p[1] - o.y * t / 4, z)
        K.loft(S, 'armor2', [[q(p, 0, sill - .06), q(p, .55, sill - .1), q(p, .55, sill + .03), q(p, 0, sill + .10)] for p in (a, b)])                     # sill
        K.loft(S, 'hull', [[(p[0], p[1], top - .12), (p[0] - .55 * o.x / 4, p[1] - .55 * o.y / 4, top - .12), (p[0] - .7 * o.x / 4, p[1] - .7 * o.y / 4, H + .1), (p[0], p[1], H + .1)] for p in (c0, d0)])      # header
        strip(V(q(c0, .30, top - .13)).lerp(V(q(d0, .30, top - .13)), .08), V(q(c0, .30, top - .13)).lerp(V(q(d0, .30, top - .13)), .92), (0, 0, -1), .07)
        for k in (.5,):          # slim glazing bar
            l, h_ = V((*a, sill)).lerp(V((*b, sill)), k), V((*c0, top)).lerp(V((*d0, top)), k); K.cyl(S, 'dark', l, h_, .035, None, 12)
        l, h_ = V((*a, sill)).lerp(V((*c0, top)), .72), V((*b, sill)).lerp(V((*d0, top)), .72); K.cyl(S, 'dark', l, h_, .03, None, 12)
    for p, l in zip(F, lean):            # main mullions
        d = V((p[0] - 8, p[1], 0)).normalized(); s = V((-d.y, d.x, 0))
        K.loft(S, 'hull', [[V((*e, z)) + d * a_ + s * b_ for a_, b_ in ((.15, -.13), (.15, .13), (-.32, .07), (-.32, -.07))] for e, z in ((p, sill - .1), (l, top + .1))])
        K.loft(S, 'steel', [[V((*e, z)) + d * a_ + s * b_ for a_, b_ in ((-.31, -.03), (-.31, .03), (-.35, .03), (-.35, -.03))] for e, z in ((p, sill + .2), (l, top - .2))])
    # side walls: panels, ribs, big displays
    for s in (-1, 1):
        o = (6, s * 14, 2)
        wall([(0, s * 9, 0), (12.5, s * 9, 0), (12.5, s * 9, 1.15), (0, s * 9, 1.15)], o, 'armor2', (.8, 2.), ('armor', .2)); wall([(0, s * 9, 1.15), (12.5, s * 9, 1.15), (11.6, s * 8.4, 3.75), (0, s * 8.6, 3.75)], o, 'armor', (.9, 1.9), ('armor2', .35))
        wall([(0, s * 8.6, 3.75), (11.1, s * 8.0, 3.75), (11.1, s * 6.6, H), (0, s * 6.6, H)], (6, s * 12, 7), 'armor2', (1., 2.2), ('grille', .3))
        for x in (.2, 3.4, 6.6, 9.8, 12.3): K.loft(S, 'hull', [[(x + a_, s * y_, z) for a_ in ((-.13, .13) if e == 0 else (.13, -.13)) for e in (0,)] + [(x + .13, s * (y_ + .5), z), (x - .13, s * (y_ + .5), z)] for y_, z, e in ((8.72, -.05, 0), (8.66, 1.15, 0), (8.2 if x < 9 else 7.95, 3.75, 0), (6.4, H - .15, 0))])
        for i, x in enumerate((1.8, 5.0, 8.2)): screen((x, s * 8.62, 2.35), (0, -s, .16), (0, 0, 1), 2.6, 1.46, (('sys', 'tac', 'log') if s > 0 else ('wpn', 'eye', 'pwr'))[i], .1)
        strip((.5, s * 8.42, 3.52), (11.4, s * 8.12, 3.52), (0, -s, -.3), .09); strip((.4, s * 8.93, .12), (12.2, s * 8.93, .12), (0, -s, 0), .05, 'red')
        duct((.1, s * 7.9, 4.05), (10.9, s * 7.5, 4.05), .13); duct((.1, s * 7.45, 4.38), (10.9, s * 7.05, 4.38), .08, 'copper')
        console(5.0, s * 7.75, 90 * s, 2.4, ('tac', 'sys')); console(8.2 if s > 0 else 2.0, s * 7.75, 90 * s, 2.4, ('log', 'pwr'), crew=s > 0)
        wall([(9, s * 9, -1), (12.5, s * 9, -1), (12.5, s * 9, 0), (9, s * 9, 0)], o, 'armor2')
    # ceiling: coffers with light, a spine beam, cables
    K.box(S, 'hull', (5.6, 0, H + .1), (11.4, 13.6, .14))
    wall([(11.3, -6.6, H), (11.3, 6.6, H), (16.4, 5.0, H), (16.4, -5.0, H)], (12, 0, 9), 'armor2', (1., 2.))
    K.loft(S, 'hull', [[(16.2, -5.6, H - .02), (16.2, 5.6, H - .02), (19.2, 2.4, H - .02), (19.2, -2.4, H - .02)], [(16.2, -5.6, H + .1), (16.2, 5.6, H + .1), (19.2, 2.4, H + .1), (19.2, -2.4, H + .1)]])
    for i in range(6): K.box(S, 'hull', (.2 + i * 2.2, 0, H - .16), (.22, 13.2, .36))
    for y in (-4.6, -1.6, 1.6, 4.6): K.box(S, 'dark', (5.6, y, H - .1), (11.2, .12, .24))
    for i in range(5):
        x = 1.3 + i * 2.2
        for y, w in ((-3.1, 2.6), (0, 2.8), (3.1, 2.6)):
            K.box(S, 'grille' if (i + int(y)) % 2 else 'armor2', (x, y, H - .01), (1.8, w, .06))
            if y: strip((x, y - w * .38, H - .05), (x, y + w * .38, H - .05), (0, 0, -1), .16)
    for y in (-.5, -.2, .3): duct((.1, y, H - .4), (16.6, y, H - .4), .07 if y != .3 else .13, 'rubber' if y == -.2 else 'dark', 2.2)
    for y in (-3.4, 0, 3.4): strip((12.6, y, H - .06), (15.6, y * .8, H - .06), (0, 0, -1), .16)
    # after bulkhead with the door
    for s in (-1, 1): wall([(0, s * 1.6, 0), (0, s * 9, 0), (0, s * 8.6, 3.75), (0, s * 1.6, 3.75)], (-3, s * 4, 2), 'armor', (.9, 1.8), ('armor2', .4)); wall([(0, s * 1.6, 3.75), (0, s * 8.6, 3.75), (0, s * 6.6, H), (0, s * 1.6, H)], (-3, s * 4, 4), 'armor2'); locker(.02, s * 3.3); locker(.02, s * 4.5)
    wall([(0, -1.6, 2.95), (0, 1.6, 2.95), (0, 1.6, H), (0, -1.6, H)], (-3, 0, 3), 'armor2'); screen((.12, 0, 3.75), (1, 0, -.15), (0, 0, 1), 2.8, .8, 'banner')
    # upper deck, its edge, two stairs to the pit
    K.box(S, 'hull', (4.5, 0, -.14), (9, 18, .2))
    wall([(0, -9, -.02), (9, -9, -.02), (9, 9, -.02), (0, 9, -.02)], (4, 0, -3), 'deck', (1.2, 2.4), ('grille', .16), False, .02); wall([(9, -9, -1.02), (20, -5, -1.02), (20, 5, -1.02), (9, 9, -1.02)], (12, 0, -4), 'deck', (1.2, 2.4), ('grille', .22), True, .02)
    K.box(S, 'hull', (14.5, 0, -1.2), (12.5, 18.2, .2))
    wall([(9, -9, -1), (9, 9, -1), (9, 9, -.2), (9, -9, -.2)], (4, 0, -.5), 'armor2', (.6, 2.)); strip((9.02, -5, -.12), (9.02, 5, -.12), (1, 0, 0), .06); K.box(S, 'steel', (9.0, 0, -.02), (.1, 18, .06))
    rail([(8.9, -5.4), (8.9, -2.6)], 0); rail([(8.9, 2.6), (8.9, 5.4)], 0); rail([(8.9, -2.6), (9.05, -1.4), (9.05, 1.4), (8.9, 2.6)], 0)
    for s in (-1, 1):
        rail([(8.9, s * 7.3), (8.9, s * 8.8)], 0)
        for i in range(5): K.box(S, 'steel', (9.15 + i * .34, s * 6.35, -.12 - i * .2), (.36, 1.7, .05)); K.box(S, 'accent', (9.31 + i * .34, s * 6.35, -.11 - i * .2), (.03, 1.7, .055))
        for y in (5.45, 7.25): K.loft(S, 'armor2', [[(9., s * (y + e), -.02), (9., s * (y + e), -.3), (10.5, s * (y + e), -1.05), (10.85, s * (y + e), -1.05)] for e in (-.04, .04)]); K.cyl(S, 'steel', (9.0, s * y, 1.0), (10.8, s * y, -.05), .028, None, 12); K.box(S, 'dark', (10.8, s * y, -.53), (.045, .045, 1.))
        A['floors'].append([9., 10.75, min(s * 5.55, s * 7.15), max(s * 5.55, s * 7.15), 0, -1.])
    # command chair on a low dais
    n = 8; dp = lambda r, z: [(6.7 + r * math.cos(t), r * math.sin(t), z) for t in (math.pi / 8 + i * math.pi / 4 for i in range(n))]
    K.loft(S, 'armor2', [dp(1.75, 0), dp(1.72, .13), dp(1.62, .16)]); K.loft(S, 'deck', [dp(1.55, .155), dp(1.53, .18)])
    ring = dp(1.79, .05)
    for a, b in zip(ring, ring[1:] + ring[:1]): strip(V(a).lerp(V(b), .06), V(a).lerp(V(b), .94), (V(a) + V(b)) / 2 - V((6.7, 0, .05)), .045, 'glow', False)
    K.xf = at(6.7, 0, .18); chair(0, 0, False, True)
    for s in (-1, 1):
        K.pipe(S, 'dark', [(.2, s * .62, 0), (.2, s * .62, .8), (.55, s * .66, .95)], .035); screen((.62, s * .60, 1.0), (-1, -s * .55, .75), (.6, 0, 1), .46, .29, 'sys' if s > 0 else 'wpn', .035)
    K.xf = Matrix.Identity(4); A['chair'] = G3((6.7, 0, .18)); A['posts'].append([6.7, 0, .42])
    # pit: hologram table, helm and gunnery seats, side benches
    K.cyl(S, 'armor2', (12.2, 0, -1), (12.2, 0, -.55), 1.0, .85, 48); K.cyl(S, 'dark', (12.2, 0, -.55), (12.2, 0, -.2), .85, 1.45, 48); K.cyl(S, 'armor', (12.2, 0, -.2), (12.2, 0, -.10), 1.55, 1.5, 48); K.tube(S, 'steel', (12.2, 0, -.10), (12.2, 0, -.07), 1.42, 1.30, 48); K.cyl(S, 'visor', (12.2, 0, -.10), (12.2, 0, -.088), 1.28, None, 48, fine=True); K.tube(S, 'glow', (12.2, 0, -.10), (12.2, 0, -.078), 1.27, 1.22, 64, fine=True); K.tube(S, 'glow', (12.2, 0, -.10), (12.2, 0, -.084), .22, .18, 48, fine=True)
    for i in range(12): a = i * math.pi / 6; K.box(S, 'grille', (12.2 + .93 * math.cos(a), .93 * math.sin(a), -.78), (.06, .3, .3), Matrix.Rotation(a, 3, 'Z'))
    A['holo'] = G3((12.2, 0, .62)); A['posts'].append([12.2, 0, 1.6])
    for s in (-1, 1): console(16.5, s * 3.15, 7 * s, 2.2, ('tac', 'eye') if s > 0 else ('wpn', 'sys'), -1., low=True); console(13.7, s * 6.1, 32 * s, 2.1, ('pwr', 'log') if s > 0 else ('sys', 'tac'), -1., low=True)
    for p in ((1.2, 6.9), (1.2, -6.9), (11.0, 4.9), (11.0, -4.9)): beacon((*p, H - .2))
    A['floors'] += [[.0, 9.0, -8.45, 8.45, 0, 0], [9.05, 12.6, -8.5, 8.5, -1, -1], [12.6, 15.2, -7.2, 7.2, -1, -1], [15.2, 17.2, -5.9, 5.9, -1, -1], [17.2, 18.7, -3.4, 3.4, -1, -1]]
    A['blocks'] += [[.0, .62, s * 3.9 - 1.25, s * 3.9 + 1.25] for s in (-1, 1)] + [[8.75, 9.15, -5.5, 5.5]] + [[8.75, 9.15, min(s * 7.2, s * 9), max(s * 7.2, s * 9)] for s in (-1, 1)] + [[8.9, 10.85, min(s * y, s * (y + .1)) - .0, max(s * y, s * (y + .1))] for s in (-1, 1) for y in (5.4, 7.2)]


def locker(x, y, yaw=0.):
    b = K.xf.copy(); K.xf = b @ at(x, y, 0, yaw)
    K.box(S, 'armor', (.24, 0, 1.12), (.48, 1.06, 2.2)); K.box(S, 'dark', (.485, 0, 1.12), (.02, .03, 2.1))
    for s in (-1, 1): K.box(S, 'armor2', (.49, s * .27, 1.2), (.03, .44, 1.9)); K.box(S, 'steel', (.52, s * .1, 1.2), (.03, .03, .3)); K.box(S, 'grille', (.51, s * .27, 1.9), (.02, .3, .24))
    K.box(S, 'accent', (.508, .27, .55), (.006, .3, .12), fine=True); K.xf = b


# ------------------------------------------------------------------ corridor
def corridor():
    x0, x1 = -1.9, -38.1; w, h = 1.75, 3.1; N = 12; st = (x0 - x1) / N
    pr = [(w, 0), (w + .35, 1.0), (w + .35, 2.15), (w - .45, h)]
    K.box(S, 'hull', ((x0 + x1) / 2, 0, -.16), (x0 - x1, 4.6, .2))
    for i in range(N):
        a, b = x0 - i * st, x0 - (i + 1) * st; win = i in (4, 5, 6, 7)
        wall([(a, -.7, 0), (b, -.7, 0), (b, .7, 0), (a, .7, 0)], (a, 0, -3), 'grille', (1.4, 1.5), None, False, .03)
        wall([(a, -w + .45, h), (b, -w + .45, h), (b, w - .45, h), (a, w - .45, h)], (a, 0, 6), 'armor2', (1., 1.6), ('grille', .4))
        for s in (-1, 1):
            side = i == 2 and s < 0; m = (a + b) / 2; J = [(a, m + .92), (m - .92, b)] if side else [(a, b)]           # the way to the wash room leaves the wall open
            o = (a, s * 6, 1.5); wall([(a, s * .74, 0), (b, s * .74, 0), (b, s * w, 0), (a, s * w, 0)], (a, 0, -3), 'deck', (1., 1.6), None, False, .035)
            for a_, b_ in J: wall([(a_, s * pr[0][0], 0), (b_, s * pr[0][0], 0), (b_, s * pr[1][0], 1.0), (a_, s * pr[1][0], 1.0)], (a, s * 6, -1), 'armor2', (.6, 1.6), ('armor', .25))
            wall([(a, s * pr[2][0], 2.15), (b, s * pr[2][0], 2.15), (b, s * pr[3][0], h), (a, s * pr[3][0], h)], (a, s * 6, 6), 'armor2', (.6, 1.6), ('grille', .3))
            if win:                                    # gallery: the outside goes by
                y = s * (w + .35); K.loft(S, 'hull', [[(q, y, 1.0), (q, y + s * .3, .9), (q, y + s * .3, 1.02), (q, y, 1.12)] for q in (a, b)]); K.loft(S, 'hull', [[(q, y, 2.15), (q, y + s * .3, 2.25), (q, y + s * .3, 2.12), (q, y, 2.04)] for q in (a, b)]); K.cyl(S, 'dark', ((a + b) / 2, y + s * .2, 1.0), ((a + b) / 2, y + s * .2, 2.2), .03, None, 12)
            else:
                for a_, b_ in J: wall([(a_, s * pr[1][0], 1.0), (b_, s * pr[1][0], 1.0), (b_, s * pr[2][0], 2.15), (a_, s * pr[2][0], 2.15)], o, 'armor', (.55, 1.5), ('armor2', .25))
                if side:
                    for q in (-1, 1): K.box(S, 'armor2', (m + q * .80, s * 2.02, 1.13), (.26, .92, 2.26)); K.box(S, 'hazard', (m + q * .80, s * 1.555, 1.15), (.12, .012, 1.9)); strip((m + q * .665, s * 1.75, .3), (m + q * .665, s * 1.75, 1.95), (-q, 0, 0), .04)
                    K.box(S, 'armor2', (m, s * 2.02, 2.24), (1.86, .92, .24)); K.box(S, 'red', (m, s * 1.55, 2.24), (.4, .04, .06), fine=True); K.box(S, 'deck', (m, s * 2.05, -.05), (1.4, 1.1, .102))
                elif (i + (s > 0)) % 3 == 0: screen((m, s * (w + .28), 1.62), (0, -s, 0), (0, 0, 1), 1.3, .74, ('sys', 'pwr', 'log', 'tac')[i % 4], .06)
                elif (i + (s > 0)) % 3 == 1:            # service panel
                    K.box(S, 'dark', (m, s * (w + .27), 1.55), (1.2, .1, .8)); keys(V((m - .3, s * (w + .21), 1.6)), V((-s, 0, 0)), V((0, 0, 1)), V((0, -s, 0)), .5, .5, 6, 6)
                    for k in range(4): K.pipe(S, ('copper', 'rubber', 'accent', 'rubber')[k], [(m + .1 + k * .1, s * (w + .2), 1.9), (m + .1 + k * .1, s * (w + .17), 1.7), (m + .16 + k * .09, s * (w + .17), 1.4), (m + .1 + k * .1, s * (w + .2), 1.2)], .018)
                else: K.cyl(S, 'accent', (m, s * (w + .15), 1.2), (m, s * (w + .15), 1.85), .09, None, 20); K.cyl(S, 'dark', (m, s * (w + .15), 1.85), (m, s * (w + .15), 1.95), .05, None, 14); K.box(S, 'steel', (m, s * (w + .2), 1.5), (.3, .1, .06))
            strip((a - .25, s * (w + .13), 2.28), (b + .25, s * (w + .13), 2.28), (0, -s, -.9), .1); 
            for a_, b_ in ((a - .2, m + .96), (m - .96, b + .2)) if side else ((a - .2, b + .2),): strip((a_, s * (w - .02), .06), (b_, s * (w - .02), .06), (0, -s, .3), .035, 'red')
    for i in range(N + 1):
        x = x0 - i * st; q = [(y - .02 - (.16 if z else .1), z) for y, z in pr]
        L = [(pr[0][0] + .1, -.05), (pr[1][0] + .1, 1.), (pr[2][0] + .1, 2.15), (pr[3][0] + .1, h + .1)]
        for s in (-1, 1):
            I = [(pr[0][0] - .12, -.05), (pr[1][0] - .16, 1.), (pr[2][0] - .16, 2.12), (pr[3][0] - .1, h - .16)]
            K.loft(S, 'hull', [[(x - .14, s * a[0], a[1]), (x + .14, s * a[0], a[1]), (x + .17, s * b[0], b[1]), (x - .17, s * b[0], b[1])] for a, b in zip(I, L)]); K.box(S, 'accent' if i % 4 == 0 else 'steel', (x, s * (I[1][0] - .005), 1.55), (.2, .015, .5))
        K.box(S, 'hull', (x, 0, h - .07), (.3, 2 * (w - .5), .2)); K.box(S, 'steel', (x, 0, .005), (.12, 3.4, .03))
        if i % 3 == 1: beacon((x, 0, h - .17))
    for y, z, r, m in ((-1.0, h - .22, .085, 'dark'), (-.78, h - .2, .045, 'copper'), (.98, h - .22, .10, 'dark'), (.72, h - .18, .04, 'accent')): duct((x0, y, z), (x1, y, z), r, m)
    A['floors'].append([x1, x0, -1.55, 1.55, 0, 0]); A['vents'] += [G3((x0 - st * k, s * 1.5, 2.6)) for k, s in ((2, 1), (6, -1), (9, 1))]
    for x, s in ((x0, 1), (x1, -1)):                  # bulkheads round the doors
        for e in (-1, 1): K.box(S, 'armor2', (x - s * .05, e * 2.0, 1.6), (.1, .8, 3.4))
        K.box(S, 'armor2', (x - s * .05, 0, 3.0), (.1, 3.4, .5))


# ------------------------------------------------------------------ reactor hall
def reactor():
    cx, R, Z0, Z1, n = -54., 13.5, -11., 12., 16; P = lambda r, a, z: (cx + r * math.cos(a), r * math.sin(a), z); T = 2 * math.pi / n; lv = [Z0, -5.5, -.4, 3.4, 8., Z1]
    for i in range(n):
        a, b = (i - .5) * T, (i + .5) * T; m = i * T
        for j, (z, y) in enumerate(zip(lv, lv[1:])):
            if i in (0, 8) and j == 2:                 # door sides, to the bow and aft
                q0, q1 = P(R, a, 0), P(R, b, 0)
                for s, q in ((-1, q0), (1, q1)) if i == 0 else ((1, q0), (-1, q1)): wall([(q[0], q[1], z), (q[0], s * 1.6, z), (q[0], s * 1.6, y), (q[0], q[1], y)], (0, 0, 1), 'armor2')
                wall([(q0[0], -1.6, 2.95), (q0[0], 1.6, 2.95), (q0[0], 1.6, y), (q0[0], -1.6, y)], (0, 0, 1), 'armor2'); wall([(q0[0], -1.6, z), (q0[0], 1.6, z), (q0[0], 1.6, -.1), (q0[0], -1.6, -.1)], (0, 0, -1), 'armor2'); continue
            wall([P(R, a, z), P(R, b, z), P(R, b, y), P(R, a, y)], P(R + 9, m, (z + y) / 2), 'armor' if j in (2, 3) else 'armor2', (1.1, 2.6), ('armor2' if j in (2, 3) else 'grille', .3), t=.08)
        K.loft(S, 'hull', [[P(R + .1, a - .02, z), P(R + .1, a + .02, z), P(R - .55, a + .013, z), P(R - .55, a - .013, z)] for z in (Z0, Z1)])
        for z in lv[1:-1]: K.loft(S, 'hull', [[P(R, t, z - .2), P(R - .4, t, z - .14), P(R - .4, t, z + .14), P(R, t, z + .2)] for t in (a, b)])
        for z in (3.1, 7.7, -5.8): strip(P(R - .3, a + .06, z), P(R - .3, b - .06, z), (-math.cos(m), -math.sin(m), -.8), .16)
        strip(P(R - .12, a + .08, .25), P(R - .12, b - .08, .25), (-math.cos(m), -math.sin(m), 0), .07, 'red')
        if i % 2 and i not in (1, 15):                 # storage columns
            K.cyl(S, 'dark', P(11.6, m, Z0), P(11.6, m, -7), 1.25, 1.1, 32); K.cyl(S, 'copper', P(11.6, m, -7), P(11.6, m, 6.5), .82, None, 32); K.cyl(S, 'dark', P(11.6, m, 6.5), P(11.6, m, Z1), 1.0, 1.2, 32)
            for k in range(15):
                z = -6.6 + k * .92; K.tube(S, 'steel' if k % 3 else 'glow', P(11.6, m, z), P(11.6, m, z + (.16 if k % 3 else .08)), 1.0, .78, 32, fine=not k % 3)
    # floor, ceiling, and what the core stands in
    ring = lambda r, z: [P(r, (i + .5) * T, z) for i in range(n)]
    K.loft(S, 'hull', [ring(R, Z0 - .3), ring(R, Z0)]); K.loft(S, 'hull', [ring(R, Z1), ring(R, Z1 + .3)])
    for i in range(n): a, b = (i - .5) * T, (i + .5) * T; wall([P(5, a, Z0), P(R, a, Z0), P(R, b, Z0), P(5, b, Z0)], (cx, 0, -20), 'deck', (1.4, 2.6), ('grille', .3), False); wall([P(4.4, a, Z1), P(R, a, Z1), P(R, b, Z1), P(4.4, b, Z1)], (cx, 0, 20), 'armor2', (1.4, 2.6), ('grille', .3), False)
    for s, z in ((1, Z0), (-1, Z1)):
        K.cyl(S, 'armor2', (cx, 0, z), (cx, 0, z + s * 1.2), 4.8, 4.4, 48); K.cyl(S, 'dark', (cx, 0, z + s * 1.2), (cx, 0, z + s * 3.6), 3.6, 2.5, 48); K.cyl(S, 'steel', (cx, 0, z + s * 3.6), (cx, 0, z + s * 4.1), 2.3, 1.9, 48)
        for i in range(12): a = i * math.pi / 6 + .13; K.pipe(S, 'copper' if i % 3 else 'accent', [P(3.0, a, z + s * 3.2), P(4.3, a, z + s * 3.4), P(5.4, a, z + s * 1.4), P(5.6, a, z + s * .1)], .13, 14, 1.)
        for k in range(3): K.tube(S, 'copper', (cx, 0, z + s * (4.5 + k * .75)), (cx, 0, z + s * (4.9 + k * .75)), 2.15, 1.55, 48); K.tube(S, 'dark', (cx, 0, z + s * (4.42 + k * .75)), (cx, 0, z + s * (4.98 + k * .75)), 2.3, 2.15, 48)
    K.cyl(S, 'core', (cx, 0, Z0 + 4), (cx, 0, Z1 - 4), 1.0, None, 48, fine=True)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2; K.loft(S, 'hull', [[P(r - .28, a - .06, z), P(r + .28, a - .05, z), P(r + .28, a + .05, z), P(r - .28, a + .06, z)] for r, z in ((3.5, Z0 + 1.), (4.75, -4.2), (4.75, 5.2), (3.5, Z1 - 1.))])
        for z in (-4, 0, 4): K.loft(S, 'steel', [[P(r_, a + e, z + q) for e, q in ((-.075, -.2), (.075, -.2), (.075, .2), (-.075, .2))] for r_ in (4.4, 5.1)])
    # catwalk all the way round, its rails and brackets
    for i in range(2 * n):
        t = T / 2; a, b = (i - .5) * t, (i + .5) * t; m = i * t
        wall([P(5.7, a, 0), P(8.9, a, 0), P(8.9, b, 0), P(5.7, b, 0)], (cx, 0, -9), 'grille' if i % 2 else 'deck', (1.4, 2.2), None, False, .05); K.loft(S, 'hull', [[P(r, t_, z) for r, z in ((5.65, -.02), (8.95, -.02), (8.95, -.22), (5.65, -.22))] for t_ in (a, b)])
        rail([P(5.8, a, 0)[:2], P(5.8, b, 0)[:2]], 0)
        if i not in (0, 1, 31, 15, 16, 17): rail([P(8.8, a, 0)[:2], P(8.8, b, 0)[:2]], 0)
        strip(P(5.62, a + .03, -.12), P(5.62, b - .03, -.12), (-math.cos(m), -math.sin(m), 0), .06, 'glow', False)
        if i % 2: K.loft(S, 'hull', [[P(8.7, m - .012, -.2), P(8.7, m + .012, -.2), P(8.7, m + .012, -.6), P(8.7, m - .012, -.6)], [P(R, m - .01, -.6), P(R, m + .01, -.6), P(R, m + .01, -1.9), P(R, m - .01, -1.9)]])
    for g in (1, -1):                                  # gangways to both doors
        wall([(cx + g * 8.6, -1.4, .01), (cx + g * R, -1.4, .01), (cx + g * R, 1.4, .01), (cx + g * 8.6, 1.4, .01)], (cx, 0, -9), 'deck', (1.4, 2.), None, True, .05)
        for s in (-1, 1): rail([(cx + g * 8.7, s * 1.4), (cx + g * (R - .3), s * 1.4)], 0); K.box(S, 'hull', (cx + g * 11, s * 1.35, -.2), (5, .14, .34))
        A['blocks'] += [[min(cx + g * 8.9, cx + g * R), max(cx + g * 8.9, cx + g * R), s * 1.4 - .05, s * 1.4 + .05] for s in (-1, 1)]; A['floors'].append([min(cx + g * 8.3, cx + g * (R + .6)), max(cx + g * 8.3, cx + g * (R + .6)), -1.2, 1.2, 0, 0])
    # control desks on the catwalk, with their backs to the outer rail
    for a in (40, -40, 180):
        r = math.radians(a); x, y = cx + 6.75 * math.cos(r), 6.75 * math.sin(r); console(x, y, a + 180, 2.2, ('pwr', 'sys') if a > 0 else ('pwr', 'log'), crew=False, low=True); A['blocks'].pop(); A['posts'].append([round(x, 3), round(-y, 3), .85])
    for a in (0, 90, 180, 270): beacon(P(R - .4, math.radians(a + 11), 2.9), (-math.cos(math.radians(a + 11)), -math.sin(math.radians(a + 11)), 0))
    A['rings'].append([cx, 0, 5.95, 8.65, 0]); A['core'] = G3((cx, 0, .8)); A['vents'] += [G3(P(R - .6, a, 2.)) for a in (1., 2.5, 4.4)]


# ------------------------------------------------------------------ things that move: door leaf, containment ring
def parts():
    P = []
    def make(name, f, bevel, ao):
        f(); K.finish({'S': root}, name, bevel); P.append(part(name, [o for o in c.objects if o.type == 'MESH'], Matrix.Identity(4), out, 2))
        for o in list(c.objects):
            if o.type == 'MESH': bpy.data.objects.remove(o)
        bake_ao([P[-1]], ao); P[-1].hide_render = True
    def leaf():                                        # closes towards -Y; origin at the meeting edge
        K.box(S, 'armor2', (0, .6, 1.29), (.10, 1.2, 2.58))
        for e in (-1, 1):
            x = e * .05
            for z0, z1, m in ((.06, .62, 'armor'), (.66, 1.25, 'armor2'), (1.62, 2.5, 'armor')): K.loft(S, m, [[(x, .05, z0), (x, 1.15, z0), (x, 1.15, z1), (x, .05 + (.2 if z1 > 2 else 0), z1), (x, .05, z1 - (.2 if z1 > 2 else .0001))], [(x + e * .025, .07, z0 + .02), (x + e * .025, 1.13, z0 + .02), (x + e * .025, 1.13, z1 - .02), (x + e * .025, .07 + (.2 if z1 > 2 else 0), z1 - .02), (x + e * .025, .07, z1 - (.22 if z1 > 2 else .021))]])
            K.box(S, 'hazard', (x + e * .01, .62, 1.44), (.02, 1.06, .24)); K.box(S, 'steel', (x + e * .03, .1, 1.44), (.05, .07, .5)); K.box(S, 'glow', (x + e * .028, .3, 2.2), (.01, .2, .05), fine=True)
            for z in (.2, .5, 1.76, 2.3): K.cyl(S, 'steel', (x, 1.05, z), (x + e * .04, 1.05, z), .022, None, 12)
    def ring():
        for i in range(24):
            a, b = i * math.pi / 12, (i + .86) * math.pi / 12; q = lambda r, t, z: (r * math.cos(t), r * math.sin(t), z)
            K.loft(S, ('armor2', 'steel', 'armor2', 'copper')[i % 4], [[q(r, t, z) for r, z in ((.93, -.05), (1.03, -.065), (1.07, 0), (1.03, .065), (.93, .05))] for t in (a, (a + b) / 2, b)])
            K.loft(S, 'glow', [[q(r, t, z) for r, z in ((.915, -.018), (.94, -.018), (.94, .018), (.915, .018))] for t in (a, (a + b) / 2, b)], True)
        K.tube(S, 'dark', (0, 0, -.03), (0, 0, .03), 1.02, .95, 96)
    make('Leaf', leaf, .008, .4); make('Ring', ring, .006, .3)
    bpy.ops.object.select_all(action='DESELECT')
    for o in P: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'interior_parts.glb'), export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_materials='PLACEHOLDER', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_texcoords=False, export_animations=False)
    print('DONE Parts'); sys.exit(0)


dict(Bridge=bridge, Corridor=corridor, Reactor=reactor, Parts=parts)[ROOM]()
if ROOM == 'Bridge': frame(-.95)
if ROOM == 'Reactor': frame(-39.3, d=1.2); frame(-68.7, d=1.2)
K.finish({'S': root}, 'I', .010 if ROOM != 'Reactor' else .016); t0 = time.time()
P = [part(ROOM, [o for o in c.objects if o.type == 'MESH'], Matrix.Identity(4), out, 1)]
for o in list(c.objects): bpy.data.objects.remove(o)
ob = P[0]; print('BUILT', len(ob.data.polygons), 'tris %.0f s' % (time.time() - t0))
json.dump(A, open(os.path.join(OUT, f'interior_{ROOM.lower()}.json'), 'w'))
bake_ao(P, 1.6 if ROOM != 'Reactor' else 3.); print('AO %.0f s' % (time.time() - t0))
# only what someone on foot could see gets room on the light map
from mathutils.bvhtree import BVHTree
me = ob.data; co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); vi = np.zeros(len(me.polygons) * 3, np.int32); me.polygons.foreach_get('vertices', vi); vi = vi.reshape(-1, 3)
bvh = BVHTree.FromPolygons(co.tolist(), vi.tolist(), all_triangles=True); RG = np.random.default_rng(3); eyes = []
ins = lambda x, y: any(b[0] - .1 < x < b[1] + .1 and b[2] - .1 < y < b[3] + .1 for b in A['blocks']) or any(math.hypot(x - q[0], y - q[1]) < q[2] for q in A['posts'])
for f in A['floors']:
    for _ in range(max(6, int((f[1] - f[0]) * (f[3] - f[2]) * (.35 if ROOM == 'Bridge' else .9)))):
        x, y = RG.uniform(f[0] + .2, f[1] - .2), RG.uniform(f[2] + .2, f[3] - .2)
        if not ins(x, -y): eyes.append(V((x, -y, f[4] + (f[5] - f[4]) * (x - f[0]) / (f[1] - f[0]) + RG.choice((.5, 1.2, 1.7, 1.7, 2.1)))))
for r in A['rings']: eyes += [V((r[0] + q * math.cos(a), q * math.sin(a), h)) for a in np.linspace(0, 6.28, 30) for q, h in ((6.1, 1.8), (8.4, 1.5))]
RG.shuffle(eyes); eyes = [V(e) for e in eyes][:110 if ROOM != 'Reactor' else 220] + [V((d[0] + q, z, h)) for d in A['doors'] for q in (-2.6, -1.4, -.5, .5, 1.4, 2.6) for z in (-.9, 0, .9) for h in (.6, 1.7)]; P3 = co[vi]; ce = P3.mean(1); nn = np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0]); area = np.linalg.norm(nn, axis=1); nn /= np.maximum(area, 1e-12)[:, None]; E_ = np.array([list(e) for e in eyes], np.float32); seen = np.zeros(len(P3), bool)
ca = np.zeros(len(ob.data.loops) * 4, np.float32); ob.data.color_attributes['Col'].data.foreach_get('color', ca); buried = ca.reshape(-1, 3, 4)[..., 0].max(1) < .012; buried &= area < .3; print('buried', buried.sum())
for i in np.nonzero(~buried)[0]:
    d = E_ - ce[i]; front = np.nonzero(d @ nn[i] > .001)[0]
    if not len(front): continue
    big = area[i] > .06; pts = [ce[i]] + ([P3[i][k] * .9 + ce[i] * .1 for k in range(3)] if big else [])
    far = np.argsort((d[front] ** 2).sum(1)); front = [*front[far[:24]], *front[:40]]          # the nearest eyes first: a face in a niche or a doorway is seen from close by only
    for k in front:
        for p in pts:
            q = V(p + nn[i] * .004); v = eyes[k] - q; L_ = v.length
            if bvh.ray_cast(q, v / L_, L_)[0] is None: seen[i] = True; break
        if seen[i]: break
for _ in range(2):                                        # the other half of a visible quad is visible too
    ed = np.sort(np.stack([vi, np.roll(vi, -1, 1)], -1).reshape(-1, 2), 1); key = ed[:, 0].astype(np.int64) * len(co) + ed[:, 1]; od = np.argsort(key, kind='stable'); same = key[od][1:] == key[od][:-1]; fa, fb = od[:-1][same] // 3, od[1:][same] // 3
    flat = (nn[fa] * nn[fb]).sum(1) > .99; fa, fb = fa[flat], fb[flat]; s0 = seen.copy(); seen[fa[s0[fb]]] = True; seen[fb[s0[fa]]] = True
print('SEEN %d of %d, area %.0f of %.0f m2, %.0f s' % (seen.sum(), len(seen), area[seen].sum() / 2, area.sum() / 2, time.time() - t0))
me.polygons.foreach_set('select', seen); me.uv_layers.new(name='UV')
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob; sc.tool_settings.mesh_select_mode = (False, False, True); me.polygons.foreach_set('select', seen)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0002, margin_method='FRACTION'); bpy.ops.object.mode_set(mode='OBJECT'); uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); uv[~seen] = .0001; me.uv_layers.active.data.foreach_set('uv', uv.ravel()); T_ = uv[seen]; d1, d2 = T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]; ua = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum() / 2; print('UV used %.0f%%  %.0f s' % (ua * 100, time.time() - t0))

# material used only while baking: true colours, and one lamp group burning at a time
N = int(os.environ.get('LM', 2048)); im = bpy.data.images.new('LM', N, N, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
mid = np.floor(ca.reshape(-1, 3, 4)[:, 0, 3] * 32).astype(np.int32); LIT = {'lamp': 1, 'red': 2, 'glow': 3, 'core': 4}; EM = {}


def baker(name, build):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); mo = nt.nodes.new('ShaderNodeOutputMaterial'); r = build(nt); nt.links.new(r.outputs[0], mo.inputs[0]); ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = im; nt.nodes.active = ti; return m


def dull(nt):                                             # everything that does not shine: only its colour
    va = nt.nodes.new('ShaderNodeVertexColor'); va.layer_name = 'Col'; ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'; el = ramp.color_ramp.elements
    while len(el) < len(IDS): el.new(.5)
    for i in range(len(IDS)): el[i].position = i / 32
    for i in range(len(IDS)): el[i].color = (*ALB[i], 1)
    nt.links.new(va.outputs['Alpha'], ramp.inputs[0]); bs = nt.nodes.new('ShaderNodeBsdfDiffuse'); nt.links.new(ramp.outputs[0], bs.inputs[0]); return bs


def shine(nt): EM[len(EM)] = e = nt.nodes.new('ShaderNodeEmission'); return e


me.materials.clear(); me.materials.append(baker('dull', dull))
for k in LIT: me.materials.append(baker(k, shine))        # real lamps of their own, so the renderer aims at them
mi = np.zeros(len(mid), np.int32)
for k, i in LIT.items(): mi[mid == IDS.index(k)] = i
me.polygons.foreach_set('material_index', mi); me.update()
sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences
try: p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; sc.cycles.device = 'GPU'
except Exception as e: print('no GPU', e)
sc.world = sc.world or bpy.data.worlds.new('W'); sc.world.use_nodes = True
for q in sc.world.node_tree.nodes:
    if q.type == 'BACKGROUND': q.inputs[1].default_value = 0
sc.cycles.samples = int(os.environ.get('SPP', 64)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 6; sc.cycles.sample_clamp_indirect = 8
sc.render.bake.use_pass_direct = sc.render.bake.use_pass_indirect = True; sc.render.bake.use_pass_color = False; sc.render.bake.margin = 6
# the passage outside each door has lamps too: they light the side of the wall that is seen from there; a shut door keeps their light out of the room
def stand_in(n, vs, mat):
    q = bpy.data.meshes.new(n); q.from_pydata(vs, [], [tuple(range(i, i + 4)) for i in range(0, len(vs), 4)]); q.materials.append(mat); bpy.context.collection.objects.link(bpy.data.objects.new(n, q))
shut = bpy.data.materials.new('shut'); shut.use_nodes = True; way = -1 if ROOM == 'Bridge' else 0
for d in A['doors']:
    o = way or (1 if d[0] > A['core'][0] else -1); x = d[0]; w = d[1] / 2 + .25
    stand_in('Out', [(x + o * u, y, 2.92) for u, y in ((1.5, -.75), (1.5, .75), (1.95, .75), (1.95, -.75))] + [(x + o * u, y, 2.92) for u, y in ((3.6, -.75), (3.6, .75), (4.05, .75), (4.05, -.75))], me.materials[LIT['lamp']])
    stand_in('Shut', [(x, -w, -.05), (x, w, -.05), (x, w, d[2] + .2), (x, -w, d[2] + .2)], shut)
lay = np.zeros((N, N, 3), np.float32); buf = np.zeros(N * N * 4, np.float32)
spp = sc.cycles.samples; sc.cycles.samples = 1; sc.cycles.use_denoising = False; aux = {}
for ty in ('POSITION', 'NORMAL'): bpy.ops.object.bake(type=ty, use_clear=True, margin=0, normal_space='OBJECT'); im.pixels.foreach_get(buf); aux[ty] = buf.reshape(N, N, 4)[::-1].copy()
PO, NO, OKAY = aux['POSITION'][..., :3], aux['NORMAL'][..., :3] * 2 - 1, aux['NORMAL'][..., :3].sum(-1) > 0; sc.cycles.samples = spp


def smooth(a):                                            # blur along the surface, never across an edge or into the next patch
    for st, sg in ((1, .10), (2, .16), (4, .22)):
        s_, w_ = a.copy(), np.ones_like(a)
        for dy in (-st, 0, st):
            for dx in (-st, 0, st):
                if dx or dy: r_ = lambda q: np.roll(q, (dy, dx), (0, 1)); w = np.exp(-((r_(PO) - PO) ** 2).sum(-1) / (sg * sg) * 2) * ((r_(NO) * NO).sum(-1) > .9) * r_(OKAY); s_ += r_(a) * w; w_ += w
        a = np.where(OKAY, s_ / w_, a)
    return a


def bleed(a):                                             # fill the gaps between patches from their rims
    ok = OKAY.copy(); a = np.where(ok, a, 0)
    for _ in range(4):
        s_ = np.zeros_like(a); w_ = np.zeros_like(a)
        for sh in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)): k = np.roll(ok, sh, (0, 1)); s_ += np.roll(a, sh, (0, 1)) * k; w_ += k
        a = np.where(ok, a, s_ / np.maximum(w_, 1)); ok = ok | (w_ > 0)
    return a


for ch, on in enumerate(({0: 9.}, {1: 9.}, {2: 5., 3: 15.})):
    for k, e in EM.items(): e.inputs['Strength'].default_value = on.get(k, 0.)
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, use_clear=True, margin=0); im.pixels.foreach_get(buf); lay[..., ch] = bleed(smooth(buf.reshape(N, N, 4)[::-1, :, 0])); print('GROUP', ch, 'mean %.3f p99 %.2f  %.0f s' % (lay[..., ch].mean(), np.percentile(lay[::7, ::7, ch], 99), time.time() - t0))
from numpy import clip, sqrt
hi = [max(1e-3, float(np.percentile(lay[::3, ::3, k], 99.7))) for k in range(3)]; A['scale'] = [round(h, 4) for h in hi]
img = bpy.data.images.new('LM8', N, N); o8 = np.ones((N, N, 4), np.float32); o8[..., :3] = sqrt(clip(lay / np.array(hi, np.float32), 0, 1)); img.colorspace_settings.name = 'Non-Color'; img.pixels.foreach_set(o8[::-1].ravel()); img.filepath_raw = os.path.join(OUT, f'../textures/interior_{ROOM.lower()}.png'); img.file_format = 'PNG'; img.save()
json.dump(A, open(os.path.join(OUT, f'interior_{ROOM.lower()}.json'), 'w'))
me.materials.clear(); me.materials.append(GAME); me.polygons.foreach_set('material_index', np.zeros(len(mid), np.int32))
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f'interior_{ROOM.lower()}.glb'), export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_materials='PLACEHOLDER', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_texcoords=True, export_animations=False)
print('DONE', ROOM, '%.0f s' % (time.time() - t0))
