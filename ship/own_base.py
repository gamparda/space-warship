"""The player's own base: an abandoned station that is taken over and built up. Four sections (dock, workshop, battery, quarters), each in steps 0 (a ruin) to 3, and the spine they hang on.
blender -b --factory-startup -P own_base.py -- MODELDIR [section[_step] ...]
Writes own_base_<section>_<step>.glb (all sections share one origin, so they only have to be put in the same place), own_base_core.glb and own_base_props.glb (what stands about in campaign battles: beacon, buoy, pylon, searchlight, containers, scrap).
Each section holds two meshes: near, and one for afar called ..._far. Metres, +Z along the spine. Material slots as the harbour's, and one more: hull dark panel lamp red power"""
import bpy, math, random, sys
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index('--') + 1:]; OUT, ONLY = A[0], A[1:]
SL = ('hull', 'dark', 'panel', 'lamp', 'red', 'power'); PI, TAU = math.pi, math.tau
T = Matrix.Translation; RZ = lambda a: Matrix.Rotation(a, 4, 'Z'); RX = lambda a: Matrix.Rotation(a, 4, 'X'); RY = lambda a: Matrix.Rotation(a, 4, 'Y')
I = Matrix.Identity(4)
FACES = ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))


class B:
    """Collects boxes, tubes and plated walls. far: only what one can make out from a distance. bad: how much of it is broken, 0..1"""
    def __init__(s, seed, bad=0., far=False): s.v, s.f, s.m, s.sm, s.R, s.bad, s.far = [], [], [], [], random.Random(seed), bad, far
    def add(s, V, F, mat, smooth=False):
        k = len(s.v); s.v += V; s.f += [tuple(k + i for i in f) for f in F]; s.m += [SL.index(mat)] * len(F); s.sm += [smooth] * len(F)
    def box(s, m, size, mat, top=1.):                                  # top: how much narrower the upper end is
        if s.far and max(size) < 46: return
        x, y, z = (c / 2 for c in size); V = [m @ Vector((sx * x * (top if sz > 0 else 1), sy * y * (top if sz > 0 else 1), sz * z)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
        s.add(V, FACES, mat)
    def tube(s, m, r1, r2, h, n, mat, cap=True, arc=1.):
        if s.far:
            if max(r1, r2, h / 2) < 26: return
            n = max(6, n // 2)
        k = n + (0 if arc == 1. else 1); V = [m @ Vector((math.cos(i * TAU * arc / n) * r, math.sin(i * TAU * arc / n) * r, z)) for r, z in ((r1, -h / 2), (r2, h / 2)) for i in range(k)]
        s.add(V, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(n)], mat, n > 11)
        if cap:
            for q, up in ((V[:k], False), (V[k:], True)): s.add(list(q), [tuple(range(k)) if up else tuple(reversed(range(k)))], mat)
    def rail(s, p, q, w, mat):
        p, q = Vector(p), Vector(q); d = q - p
        if d.length > 1: s.box(T((p + q) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), (w, w, d.length), mat)
    def broken(s, k=1.): return s.R.random() < s.bad * k
    def truss(s, p, q, side, w, step, mat='hull', web='dark'):         # an open girder of four rails; a broken one loses diagonals and hangs askew
        p, q = Vector(p), Vector(q); d = q - p; M = T(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); L = d.length; n = max(1, round(L / step)); C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for a, b in C:
            if s.bad and s.broken(.35):
                c = L * s.R.uniform(.3, .8); s.rail(M @ Vector((a * side / 2, b * side / 2, 0)), M @ Vector((a * side / 2, b * side / 2, c)), w, mat); s.rail(M @ Vector((a * side / 2, b * side / 2, c)), M @ Vector((a * side * s.R.uniform(.3, 1.6), b * side * s.R.uniform(.3, 1.6), c + (L - c) * .6)), w, mat); continue
            s.rail(M @ Vector((a * side / 2, b * side / 2, 0)), M @ Vector((a * side / 2, b * side / 2, L)), w, mat)
        if s.far and side < 90: return
        for k in range(n):
            for i in range(4):
                (a, b), (c, e) = C[i], C[(i + 1) % 4]; z0, z1 = L * k / n, L * (k + 1) / n
                if not s.broken(.6): s.rail(M @ Vector((a * side / 2, b * side / 2, z0 if k % 2 else z1)), M @ Vector((c * side / 2, e * side / 2, z1 if k % 2 else z0)), w * .5, web)
                if not s.far and not s.broken(.5): s.rail(M @ Vector((a * side / 2, b * side / 2, z1)), M @ Vector((c * side / 2, e * side / 2, z1)), w * .5, web)
    def wall(s, m, w, h, mat, cell=44., thick=6., win=0.):             # plates on a frame, the outside towards +z of m; where plates are gone one sees the ribs and the dark behind them
        if s.far and not s.bad:
            s.add([m @ Vector(p) for p in ((-w / 2, -h / 2, thick), (w / 2, -h / 2, thick), (w / 2, h / 2, thick), (-w / 2, h / 2, thick))], [(0, 1, 2, 3)], mat); return
        cell = cell * (2. if s.far else 1.); nx, ny = max(1, round(w / cell)), max(1, round(h / cell)); cx, cy = w / nx, h / ny; g = min(cx, cy) * .035; blows = [(s.R.uniform(-.5, .5) * w, s.R.uniform(-.5, .5) * h, s.R.uniform(.12, .42) * min(w, h)) for _ in range(round(s.bad * 3.4))]
        s.add([m @ Vector(p) for p in ((-w / 2, -h / 2, -14), (w / 2, -h / 2, -14), (w / 2, h / 2, -14), (-w / 2, h / 2, -14))], [(0, 1, 2, 3)], 'dark')
        if s.bad:
            for i in range(nx + 1): s.box(m @ T((-w / 2 + i * cx, 0, -5)), (5, h, 12), 'dark')
            for i in range(ny + 1): s.box(m @ T((0, -h / 2 + i * cy, -5)), (w, 5, 12), 'dark')
        for i in range(nx):
            for j in range(ny):
                x, y = -w / 2 + (i + .5) * cx, -h / 2 + (j + .5) * cy; d = min([math.hypot(x - a, y - b) / r for a, b, r in blows] + [9.]); q = m @ T((x, y, thick / 2))
                if d < .8 or s.broken(.10): continue
                if d < 1.25 and s.R.random() < .7: q = q @ RX(s.R.uniform(-.7, .7)) @ RY(s.R.uniform(-.7, .7)) @ T((0, 0, s.R.uniform(0, 14)))
                t = thick * s.R.choice([1, 1, 1.5, 2.2]); lit = not s.bad and win and s.R.random() < win
                s.box(q, (cx - g * 2, cy - g * 2, t), mat if s.R.random() < .86 else 'dark')
                if lit: s.add([q @ Vector((a * cx * .32, b * cy * .10, t / 2 + .8)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], 'lamp')
                elif not s.far and s.R.random() < .22 and d > 1.6: s.box(q @ T((s.R.uniform(-.2, .2) * cx, s.R.uniform(-.2, .2) * cy, t / 2 + 4)), (cx * s.R.uniform(.2, .5), cy * s.R.uniform(.2, .5), s.R.uniform(6, 16)), s.R.choice(('dark', 'hull', 'dark')))
    def house(s, m, size, mat, cell=44., win=0., skip=()):             # a plated box; skip: faces left open, of '+x -x +y -y +z -z'
        x, y, z = size
        for n, q, w, h in (('+z', T((0, 0, z / 2)), x, y), ('-z', T((0, 0, -z / 2)) @ RX(PI), x, y), ('+x', T((x / 2, 0, 0)) @ RZ(PI / 2) @ RX(PI / 2), y, z), ('-x', T((-x / 2, 0, 0)) @ RZ(-PI / 2) @ RX(PI / 2), y, z), ('+y', T((0, y / 2, 0)) @ RZ(PI) @ RX(PI / 2), x, z), ('-y', T((0, -y / 2, 0)) @ RX(PI / 2), x, z)):
            if n not in skip: s.wall(m @ q, w, h, mat, cell, win=win if n[1] != 'z' else 0.)
    def drum(s, m, r, h, n, mat, rows, win=0.):                        # a plated barrel round z
        if s.far and not s.bad: s.tube(m, r + 5, r + 5, h, n, mat); return
        s.tube(m, r - 10, r - 10, h, n, 'dark', not s.bad); hh = h / rows; W = 2 * r * math.tan(PI / n); blows = [(s.R.uniform(0, TAU), s.R.uniform(-.5, .5) * h, s.R.uniform(.3, .8) * r) for _ in range(round(s.bad * 3.5))]
        for i in range(n):
            a = i * TAU / n
            for j in range(rows):
                z = -h / 2 + (j + .5) * hh; d = min([math.hypot(((a - b + PI) % TAU - PI) * r, z - c) / e for b, c, e in blows] + [9.]); t = 8 * s.R.choice([1, 1, 1.6, 2.4]); q = m @ RZ(a) @ T((r + t / 2 - 4, 0, z))
                if d < .8 or s.broken(.1): continue
                if d < 1.2: q = q @ RY(s.R.uniform(-.6, .6)) @ T((s.R.uniform(0, 14), 0, 0))
                s.box(q, (t, W * .95, hh * .95), mat if s.R.random() < .85 else 'dark')
                if win and s.R.random() < win: s.box(q @ T((t / 2, 0, 0)), (1.6, W * .62, min(9., hh * .2)), 'lamp')
        for j in range(rows + 1):
            if not s.broken(.4): s.tube(m @ T((0, 0, -h / 2 + j * hh)), r + 9, r + 9, 7, n, 'dark')
    def rubble(s, at, spread, n, size):                                # what has come off and never went away
        for _ in range(n):
            p = Vector(at) + Vector([s.R.gauss(0, k) for k in spread]); q = T(p) @ RX(s.R.random() * 6) @ RY(s.R.random() * 6) @ RZ(s.R.random() * 6); k = size * s.R.uniform(.3, 1.4)
            if s.R.random() < .35: s.truss(q @ Vector((0, 0, -k)), q @ Vector((0, 0, k)), k * .3, 4, k * .4)
            else: s.box(q, (k, k * s.R.uniform(.4, .9), 6), s.R.choice(('hull', 'dark', 'hull', 'panel')))
    def solar(s, m, n, w, h):                                          # a wing of n panels along x
        s.box(m @ T((n * (w + 12) / 2, 0, 0)), (n * (w + 12), 10, 10), 'hull')
        for i in range(n):
            if s.broken(.55): continue
            q = m @ T(((i + .5) * (w + 12), 0, 0)) @ (RX(s.R.uniform(-.5, .5)) if s.bad else I); s.box(q @ T((0, h / 2 + 14, 0)), (w, h, 4), 'panel'); s.box(q @ T((0, -h / 2 - 14, 0)), (w, h, 4), 'panel')
            if not s.far:
                for k in (-1, 1): s.box(q @ T((0, k * (h / 2 + 14), -4)), (6, h, 5), 'dark')
    def lampmast(s, p, h, up=Vector((0, 0, 1))):
        q = T(p) @ Vector(up).to_track_quat('Z', 'Y').to_matrix().to_4x4(); s.box(q @ T((0, 0, h / 2)), (5, 5, h), 'dark'); s.box(q @ T((0, 0, h)), (10, 10, 10), 'red')
    def gun(s, m, k):                                                  # two long barrels in a broad house
        s.tube(m @ T((0, 0, 12 * k)), 62 * k, 58 * k, 24 * k, 24, 'dark'); s.box(m @ T((-8 * k, 0, 48 * k)), (120 * k, 96 * k, 48 * k), 'hull', .82); s.box(m @ T((-60 * k, 0, 46 * k)), (34 * k, 70 * k, 34 * k), 'dark')
        for y in (-1, 1):
            q = m @ T((0, y * 24 * k, 52 * k)) @ RY(PI / 2 - .10); s.tube(q @ T((0, 0, 130 * k)), 9 * k, 7 * k, 200 * k, 12, 'hull'); s.tube(q @ T((0, 0, 72 * k)), 14 * k, 13 * k, 70 * k, 12, 'dark'); s.tube(q @ T((0, 0, 228 * k)), 11 * k, 11 * k, 16 * k, 12, 'dark')
            for i in range(4): s.box(q @ T((0, 0, (115 + i * 26) * k)), (22 * k, 22 * k, 4 * k), 'power')
    def dish(s, m, r):
        n = 28; P = [(r * (.12 + .88 * j / 5), r * .34 * (j / 5) ** 2) for j in range(6)]
        if s.far: n = 14; P = P[::5]
        V = [m @ Vector((math.cos(i * TAU / n) * a, math.sin(i * TAU / n) * a, b)) for a, b in P for i in range(n)]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(P) - 1) for i in range(n) if not s.broken(.3)]
        s.add(V, F, 'hull', True); s.add([m @ (m.inverted() @ v + Vector((0, 0, -3))) for v in V], [tuple(reversed(f)) for f in F], 'dark', True)
        for i in range(3): a = i * TAU / 3; s.rail(m @ Vector((math.cos(a) * r * .8, math.sin(a) * r * .8, r * .2)), m @ Vector((0, 0, r * .75)), 4, 'dark')
        s.box(m @ T((0, 0, r * .75)), (16, 16, 22), 'dark'); s.tube(m @ T((0, 0, -r * .12)), r * .14, r * .1, r * .3, 12, 'dark')


# ---------------------------------------------------------------- the sections. n: step 0..3
def core(b, n):
    b.bad = .28
    for z, r, h, rows in ((-900, 130, 420, 7), (-240, 160, 520, 9), (420, 130, 380, 6), (980, 110, 300, 5)): b.drum(T((0, 0, z)), r, h, 24, 'hull', rows)
    b.bad = .15
    b.truss((0, 0, -1500), (0, 0, 1500), 150, 16, 110)
    for a in range(3): q = RZ(a * TAU / 3 + .4); b.tube(q @ T((78, 0, 720)), 30, 30, 200, 16, 'panel'); b.tube(q @ T((78, 0, -570)), 34, 34, 170, 16, 'dark')
    b.tube(T((0, 0, -1540)), 90, 120, 90, 24, 'dark'); b.tube(T((0, 0, 1530)), 90, 50, 80, 24, 'dark'); b.lampmast((0, 0, 1570), 260); b.lampmast((0, 0, -1580), 160, (0, 0, -1))
    for s in (-1, 1): b.solar(T((s * 60, 0, -1330)) @ RZ(0 if s > 0 else PI), 5, 88, 190)
    b.rubble((0, 0, 200), (330, 330, 700), 40, 46)

def dock(b, n):                                                         # +x: a berth between two long arms
    b.bad = (.62, .16, 0, 0)[n]; L = (720, 760, 980, 1180)[n]; W = 210; X = 330
    b.truss((120, 0, -60), (X + 40, 0, -60), 120, 13, 70); b.house(T((X + 60, 0, -60)), (120, 520, 190), 'hull', 40, .3 if n > 1 else 0)
    if n: b.box(T((X + 124, 0, -20)), (4, 380, 18), 'lamp')
    for s in (-1, 1):
        if n == 0 and s > 0: b.truss((X + 120, s * W, -60), (X + 120 + L * .42, s * W + 46, -20), 90, 11, 60); b.house(T((X + 250, s * W, -60)) @ RZ(.05), (170, 74, 110), 'hull'); b.truss((X + 660, s * W + 150, 60), (X + 980, s * W + 260, 190), 90, 11, 60); continue
        b.truss((X + 120, s * W, -60), (X + 120 + L, s * W, -60), 100, 12, 66)
        for k in range(int(L // 150)):
            x = X + 195 + k * 150
            if n > 0 or k % 2 == 0: b.house(T((x, s * (W + 6), -60)), (120, 74, 118 + (k * 37 % 3) * 16), 'hull' if k % 3 else 'dark', 36, .35 if n > 1 else .12)
            if n: b.box(T((x, s * (W - 44), -30)), (110, 3, 9), 'lamp'); b.box(T((x, s * (W - 40), -100)), (40, 26, 30), 'dark')
            if n > 1: b.tube(T((x, s * (W + 62), -60)) @ RY(PI / 2), 24, 24, 110, 14, 'panel' if k % 2 else 'hull')
        if n: b.box(T((X + 126 + L, s * W, -60)), (14, 110, 110), 'dark'); b.box(T((X + 138 + L, s * W, -60)), (12, 12, 12), 'red')
    if n:                                                                # the cradle: ribs under the ship, clamps that reach to it
        for k in range(int(L // 130)): x = X + 180 + k * 130; b.rail((x, -W, -118), (x, W, -118), 16, 'dark'); b.box(T((x, 0, -104)), (46, 70, 18), 'hull')
    if n > 1:                                                            # a gantry crane over the berth
        for x in (X + 330, X + 330 + L * .5):
            for s in (-1, 1): b.truss((x, s * (W + 10), 0), (x, s * (W + 10), 250), 44, 8, 44)
            b.truss((x, -W - 40, 262), (x, W + 40, 262), 50, 9, 50); b.house(T((x, -60, 226)), (56, 60, 40), 'hull', 20); b.rail((x, -60, 206), (x, -60, 120), 3, 'dark'); b.box(T((x, -60, 116)), (26, 26, 12), 'power')
            for y in range(-2, 3): b.box(T((x, y * 80, 236)), (24, 40, 3), 'lamp')
    if n > 2:                                                            # a second berth below, tanks and a control tower
        for s in (-1, 1): b.truss((X + 120, s * W, -330), (X + 120 + L * .8, s * W, -330), 84, 11, 66); b.house(T((X + 330, s * W, -330)), (240, 70, 100), 'hull', 36, .3); b.house(T((X + 760, s * W, -330)), (280, 70, 100), 'hull', 36, .3); b.box(T((X + 500, s * (W - 48), -300)), (660, 3, 10), 'lamp')
        b.house(T((X + 60, 0, -270)), (130, 480, 200), 'dark', 40, .3); b.house(T((X + 60, 0, 110)), (90, 150, 130), 'hull', 30, .5); b.tube(T((X + 60, 0, 200)), 62, 74, 44, 20, 'dark'); b.tube(T((X + 60, 0, 204)), 75, 77, 14, 20, 'lamp'); b.lampmast((X + 60, 0, 222), 90)
        for k in range(4): b.tube(T((X + 60, -330 + (k // 2) * 660, -120 - (k % 2) * 130)) @ RY(PI / 2), 54, 54, 150, 18, 'panel')
    if not n: b.rubble((X + 460, 120, -20), (260, 170, 120), 60, 50)

def workshop(b, n):                                                     # -x: a hall ships are rebuilt in, open at the end
    b.bad = (.66, .15, 0, 0)[n]; L = (460, 480, 620, 760)[n]; X = -300
    b.truss((-120, 0, 40), (X, 0, 40), 110, 13, 60); m = T((X - L / 2, 0, 40))
    b.house(m, (L, 380, 300), 'hull', 44, .18 if n > 1 else .06 * n, ('-x',))
    for k in range(int(L // 90) + 1):                                    # portal ribs
        x = X - 6 - k * (L - 12) / (L // 90)
        for s in (-1, 1): b.box(T((x, s * 199, 40)), (16, 18, 318), 'dark'); b.box(T((x, 0, 40 + s * 159)), (16, 400, 18), 'dark')
    if n:                                                                # inside: lights, a crane rail, a hull on the stocks
        for s in (-1, 1):
            b.box(T((X - L / 2, s * 176, 150)), (L * .92, 4, 10), 'lamp'); b.box(T((X - L / 2, s * 120, 176)), (L * .95, 12, 12), 'dark')
        b.box(T((X - L * .7, 0, 168)), (40, 260, 22), 'hull'); b.box(T((X - 30, 0, 40)), (4, 240, 120), 'lamp')
        for k in range(5): b.tube(T((X - L * .25 - k * 60, 0, 10)) @ RY(PI / 2), 62 - abs(k - 2) * 9, 62 - abs(k - 2) * 9, 9, 20, 'hull')
        b.box(T((X - L * .25 - 120, 0, 10)), (270, 16, 16), 'dark')
    if n > 1:                                                            # foundry chimneys, radiators, an outside arm
        for k in range(3): b.drum(T((X - 90 - k * 130, 130, 240)), 38, 90, 14, 'dark', 2); b.tube(T((X - 90 - k * 130, 130, 292)), 26, 26, 8, 14, 'power')
        for s in (-1, 1):
            for k in range(3): b.box(T((X - 110 - k * 170, s * 330, -40)) @ RX(s * .22), (150, 230, 7), 'panel'); b.rail((X - 110 - k * 170, s * 200, 0), (X - 110 - k * 170, s * 440, -60), 10, 'hull')
        b.rail((X - L + 20, 150, 200), (X - L - 130, 150, 330), 18, 'hull'); b.rail((X - L - 130, 150, 330), (X - L - 270, 60, 210), 13, 'hull'); b.box(T((X - L - 130, 150, 330)), (34, 34, 34), 'dark'); b.box(T((X - L - 274, 56, 200)), (22, 22, 30), 'power')
    if n > 2:                                                            # a second, lower hall with stores along it
        b.house(T((X - 260, 0, -260)), (520, 300, 220), 'hull', 40, .3); b.box(T((X - 524, 0, -260)), (4, 230, 130), 'lamp'); b.truss((X - 100, 0, -110), (X - 100, 0, -150), 90, 10, 40)
        for k in range(18): b.box(T((X - 30 - (k % 9) * 56, (1 if k < 9 else -1) * 186, -330 + b.R.choice((0, 34)))), (50, 26, 30), b.R.choice(('hull', 'dark', 'panel')))
        b.house(T((X - L + 120, 0, 236)), (120, 170, 76), 'hull', 30, .6); b.lampmast((X - L + 120, 60, 276), 80)
    if not n: b.rubble((X - 330, 0, 20), (210, 190, 170), 70, 56)

def battery(b, n):                                                      # +z: guns, their magazines and the eyes
    b.bad = (.6, .14, 0, 0)[n]; Z = 1240
    b.drum(T((0, 0, Z)), 210, 130, 28, 'hull', 3, .25 if n > 1 else 0); b.tube(T((0, 0, Z - 100)), 130, 200, 70, 28, 'dark')
    arms = (3, 3, 4, 6)[n]
    for i in range(arms):
        a = i * TAU / arms + .3; q = RZ(a); R_ = 430 if n < 3 else 480; b.truss(q @ Vector((200, 0, Z)), q @ Vector((R_, 0, Z)), 90, 12, 58)
        if n == 0 and i == 1: b.rubble(q @ Vector((R_, 0, Z)), (60, 60, 60), 14, 40); continue
        b.drum(q @ T((R_ + 40, 0, Z)), 78, 96, 20, 'hull', 2); up = q @ T((R_ + 40, 0, Z + 50)); dn = q @ T((R_ + 40, 0, Z - 50)) @ RX(PI)
        if n == 0: b.gun(up @ RX(.25) @ RY(.35) @ RZ(1.9 * i), .8); continue
        b.gun(up @ RZ((-.4, .5, .1, -.2, .3, 0)[i]), .92 if n < 3 else 1.1)
        if n > 1: b.gun(dn @ RZ((.3, -.5, .2, -.1, .4, 0)[i]), .92)
        b.box(q @ T((R_ + 122, 0, Z)), (12, 12, 12), 'red'); b.box(q @ T((R_ + 118, 0, Z - 24)), (3, 90, 8), 'lamp')
    b.dish(T((0, 0, Z + 190)) @ RX(.5 if n else 1.3) @ RY(.2), (105, 105, 130, 150)[n]); b.truss((0, 0, Z + 60), (0, 0, Z + 160), 50, 9, 40)
    if n > 1:                                                            # missile cells and magazines
        for i in range(8): a = i * TAU / 8 + .1; q = RZ(a); b.box(q @ T((160, 0, Z + 84)), (46, 60, 40), 'dark'); [b.tube(q @ T((160 + x * 11, y * 14, Z + 105)), 5, 5, 6, 8, 'panel') for x in (-1, 1) for y in (-1, 0, 1)]
        for i in range(4): q = RZ(i * TAU / 4 + .7); b.tube(q @ T((160, 0, Z - 190)), 44, 44, 150, 16, 'panel')
    if n > 2:                                                            # one great gun and a ring of armour
        b.truss((0, 0, Z + 190), (0, 0, Z + 330), 70, 11, 46); b.drum(T((0, 0, Z + 390)), 96, 120, 20, 'hull', 2, .2); b.gun(T((0, 0, Z + 450)) @ RZ(.5), 1.9)
        for i in range(24):
            if i % 4: q = RZ(i * TAU / 24 + .16); b.box(q @ T((330, 0, Z)) @ RY(.12), (18, 78, 150), 'hull')
    if not n: b.rubble((0, 0, Z + 120), (300, 300, 160), 46, 46)

def quarters(b, n):                                                     # -z: a turning ring people live in, or what is left of it
    b.bad = (.6, .16, 0, 0)[n]; Z = -560; R_ = 640; N = 48; have = (.62, 1., 1., 1.)[n]; W = 2 * R_ * math.tan(PI / N) * 1.0
    for i in range(N):
        if i > N * have or (n == 0 and i in (9, 10, 21)): continue
        q = RZ(i * TAU / N) @ T((R_, 0, Z)) @ (RY(b.R.uniform(-.05, .05)) if n == 0 else I)
        if n == 1 and i % 12 in (5, 6): b.truss(q @ Vector((0, -W / 2, 0)), q @ Vector((0, W / 2, 0)), 90, 10, 44); continue         # not closed yet: only the frame
        b.house(q, (104, W, 150), 'hull', 40 if n else 48, 0, ('+y', '-y')); b.box(q @ T((0, W / 2, 0)), (116, 8, 162), 'dark')
        if n and i % 2 == 0 or n > 1:
            for z in ((0,) if n < 2 else (-36, 0, 36)): b.box(q @ T((-54, 0, z)), (3, W * .7, 9), 'lamp')
            for z in (-22, 22): b.box(q @ T((59, 0, z)), (3, W * .55, 7), 'lamp')
        if not b.far and b.R.random() < .5: b.box(q @ T((b.R.uniform(-30, 30), 0, 88)), (40, 40, 24), b.R.choice(('dark', 'hull')))
    for i in range(6):
        q = RZ(i * TAU / 6 + .1)
        if n == 0 and i > 3: b.truss(q @ Vector((150, 0, Z)), q @ Vector((340, 30, Z + 40)), 60, 9, 50); continue
        b.truss(q @ Vector((150, 0, Z)), q @ Vector((R_ - 50, 0, Z)), 64, 10, 60)
        if n: b.tube(q @ T(((R_ + 90) / 2, 0, Z)) @ RY(PI / 2), 20, 20, R_ - 200, 12, 'hull')
    b.drum(T((0, 0, Z)), 172, 190, 28, 'hull', 4, .3 if n > 1 else 0)
    if n > 1:                                                            # gardens under glass, a lookout
        for i in range(6): q = RZ(i * TAU / 6 + .62) @ T((R_ - 66, 0, Z)) @ RY(-PI / 2); b.tube(q @ T((0, 0, 8)), 56, 50, 16, 20, 'dark'); b.tube(q @ T((0, 0, 24)), 46, 30, 20, 20, 'power'); b.tube(q @ T((0, 0, 38)), 30, 8, 10, 20, 'power')
    if n > 2:                                                            # a second, smaller ring that turns with it, and a tower of flats
        for i in range(36):
            q = RZ(i * TAU / 36) @ T((400, 0, Z - 250)); w = 2 * 400 * math.tan(PI / 36); b.house(q, (80, w, 110), 'hull', 40, 0, ('+y', '-y')); b.box(q @ T((0, w / 2, 0)), (90, 7, 120), 'dark')
            for z in (-22, 22): b.box(q @ T((-43, 0, z)), (3, w * .7, 9), 'lamp'); b.box(q @ T((46, 0, z)), (3, w * .5, 7), 'lamp')
        for i in range(6): q = RZ(i * TAU / 6 + .5); b.truss(q @ Vector((100, 0, Z - 250)), q @ Vector((365, 0, Z - 250)), 50, 9, 50); b.truss(q @ Vector((400, 0, Z - 190)), q @ Vector((600, 0, Z - 70)), 40, 8, 50)
        b.drum(T((0, 0, Z - 250)), 120, 130, 24, 'hull', 3, .5)
    if not n: b.rubble((330, -420, Z), (240, 240, 110), 60, 56)

SECTIONS = {'dock': dock, 'workshop': workshop, 'battery': battery, 'quarters': quarters}

# ---------------------------------------------------------------- what stands about in battles
def beacon(b):                                                          # 170 m, marks the lane
    b.tube(T((0, 0, 0)), 9, 9, 120, 12, 'hull'); b.tube(T((0, 0, 66)), 16, 11, 22, 16, 'dark'); b.tube(T((0, 0, 80)), 12, 12, 8, 16, 'power'); b.tube(T((0, 0, 88)), 13, 6, 8, 16, 'dark'); b.tube(T((0, 0, -58)), 20, 20, 30, 16, 'hull'); b.tube(T((0, 0, -78)), 12, 18, 12, 16, 'dark')
    for i in range(3):
        q = RZ(i * TAU / 3); b.box(q @ T((38, 0, -20)), (58, 3, 5), 'dark'); b.box(q @ T((52, 0, -20)), (62, 1.6, 34), 'panel'); b.box(q @ T((52, 0, 2)), (62, 1.8, 3), 'hull'); b.box(q @ T((10, 0, 30)), (4, 8, 40), 'dark'); b.box(q @ T((85, 0, -20)), (3, 3, 34), 'lamp')
        b.tube(q @ T((22, 0, -62)), 6, 6, 24, 10, 'panel')
def buoy(b):                                                            # 260 m, carries a banner of light
    b.tube(T((0, 0, 0)), 7, 7, 200, 12, 'hull'); b.tube(T((0, 0, -96)), 8, 26, 34, 20, 'hull'); b.tube(T((0, 0, -120)), 26, 14, 16, 20, 'dark'); b.tube(T((0, 0, 104)), 18, 12, 16, 16, 'dark'); b.tube(T((0, 0, 114)), 10, 10, 6, 16, 'power'); b.lampmast((0, 0, 117), 22)
    for i in range(4): q = RZ(i * PI / 2); b.rail(q @ Vector((24, 0, -100)), q @ Vector((58, 0, -40)), 3, 'dark'); b.box(q @ T((60, 0, -30)), (4, 22, 44), 'panel'); b.box(q @ T((8, 0, 20)), (4, 5, 130), 'dark')
    for i in range(16): a = i * TAU / 16; b.box(RZ(a) @ T((36, 0, 60)), (5, 13, 7), 'hull'); b.box(RZ(a) @ T((39, 0, 60)), (1.4, 9, 3), 'power')
    for i in range(3): b.rail((0, 0, 60), RZ(i * TAU / 3) @ Vector((36, 0, 60)), 3, 'dark')
    b.rail((0, 0, 92), (150, 0, 92), 4, 'hull'); b.rail((0, 0, -72), (150, 0, -72), 4, 'hull'); b.box(T((75, 0, 89)), (146, 2, 2), 'power'); b.box(T((75, 0, -69)), (146, 2, 2), 'power')
def pylon(b):                                                           # 900 m, throws a shield
    b.tube(T((0, 0, -60)), 34, 24, 520, 16, 'dark')
    for k in range(9): b.tube(T((0, 0, -290 + k * 54)), 56 - k * 1.5, 56 - k * 1.5, 16, 24, 'hull'); b.tube(T((0, 0, -263 + k * 54)), 44, 44, 5, 24, 'power')
    b.drum(T((0, 0, -350)), 92, 90, 20, 'hull', 2, .4); b.tube(T((0, 0, -410)), 40, 86, 30, 20, 'dark')
    for i in range(3):
        q = RZ(i * TAU / 3)
        for (x0, z0), (x1, z1), w in (((40, 190), (150, 270), 44), ((150, 270), (170, 390), 36), ((170, 390), (92, 500), 26)): b.rail(q @ Vector((x0, 0, z0)), q @ Vector((x1, 0, z1)), w, 'hull'); b.rail(q @ Vector((x0 - 14, 0, z0 + 12)), q @ Vector((x1 - 16, 0, z1)), w * .42, 'power')
        b.box(q @ T((166, 0, 330)), (60, 26, 90), 'dark'); b.box(q @ T((92, 0, 505)), (18, 18, 18), 'red'); b.rail(q @ Vector((88, 0, -350)), q @ Vector((260, 0, -350)), 14, 'hull')
        for s in (-1, 1): b.box(q @ T((250, s * 78, -350)) @ RX(s * .3), (170, 130, 5), 'panel')
        b.tube(q @ T((62, 0, -170)), 17, 17, 150, 12, 'panel')
    b.tube(T((0, 0, 226)), 46, 30, 40, 20, 'dark')
def light(b):                                                           # a searchlight: the lens looks along +z
    b.tube(T((0, 0, 0)), 30, 40, 56, 20, 'dark'); b.tube(T((0, 0, 31)), 42, 42, 8, 20, 'hull'); b.tube(T((0, 0, 34)), 36, 36, 6, 20, 'lamp'); b.tube(T((0, 0, -34)), 16, 26, 14, 14, 'hull')
    for s in (-1, 1): b.box(T((0, s * 48, -14)), (16, 8, 74), 'hull')
    b.box(T((0, 0, -54)), (22, 104, 12), 'hull')
    for i in range(10): b.box(RZ(i * TAU / 10) @ T((37, 0, -4)), (10, 3, 44), 'hull')
def container(b):
    b.box(I, (70, 24, 24), 'hull')
    for s in (-1, 1):
        for i in range(12): b.box(T((-30.5 + i * 5.55, s * 12.4, 0)), (2.4, 1.2, 20), 'hull'); b.box(T((-30.5 + i * 5.55, 0, s * 12.4)), (2.4, 20, 1.2), 'hull')
        for t in (-1, 1): b.box(T((0, s * 12, t * 12)), (72, 2.4, 2.4), 'dark')
        b.box(T((s * 35.2, 0, 0)), (2, 21, 21), 'dark'); [b.box(T((s * 36.6, y * 5, 0)), (1, 1, 18), 'panel') for y in (-1.4, -.6, .6, 1.4)]
def tank(b):
    b.tube(RY(PI / 2), 15, 15, 56, 20, 'hull')
    for s in (-1, 1): b.tube(T((s * 32, 0, 0)) @ RY(s * PI / 2), 15, 6, 8, 20, 'hull'); b.box(T((s * 28, 0, 0)), (4, 34, 34), 'dark'); [b.box(T((0, s * 15.6, t * 15.6)), (60, 2.4, 2.4), 'dark') for t in (-1, 1)]
    for k in range(3): b.tube(T((-16 + k * 16, 0, 0)) @ RY(PI / 2), 15.8, 15.8, 2, 20, 'dark')
def scrap(b, k):
    b.bad = .55
    if k == 0: b.truss((0, 0, -60), (8, 6, 60), 26, 3.4, 18)
    elif k == 1: b.wall(I, 100, 70, 'hull', 18, 3); b.box(T((0, 0, -9)), (90, 60, 8), 'dark')
    else: b.drum(I, 32, 50, 12, 'hull', 3); b.rail((0, 0, -50), (10, 4, 60), 6, 'hull')
PROPS = {'beacon': beacon, 'buoy': buoy, 'pylon': pylon, 'searchlight': light, 'container': container, 'tank': tank, 'scrap0': lambda b: scrap(b, 0), 'scrap1': lambda b: scrap(b, 1), 'scrap2': lambda b: scrap(b, 2)}


def obj(name, b):
    me = bpy.data.meshes.new(name); me.from_pydata(b.v, [], b.f); [me.materials.append(M[n]) for n in SL]; me.polygons.foreach_set('material_index', b.m); me.polygons.foreach_set('use_smooth', b.sm); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); print('BASE', name, sum(len(f) - 2 for f in b.f), 'triangles', flush=True)
def fresh():
    global M
    bpy.ops.wm.read_factory_settings(use_empty=True); M = {n: bpy.data.materials.new(n) for n in SL}
def save(name): bpy.ops.export_scene.gltf(filepath=f'{OUT}/{name}.glb', export_format='GLB', export_yup=True, export_apply=True, export_texcoords=False, export_animations=False)
want = lambda n: not ONLY or any(n == o or n.rsplit('_', 1)[0] == o for o in ONLY)
for name, f in [('core', core)] + list(SECTIONS.items()):
    for n in range(4 if name != 'core' else 1):
        full = f'{name}_{n}' if name != 'core' else 'core'
        if not want(full): continue
        fresh()
        for far in (False, True): b = B(sum(map(ord, name)) * 7 + n, 0., far); f(b, n); obj(full + ('_far' if far else ''), b)
        save('own_base_' + full)
if want('props'):
    fresh()
    for n, f in PROPS.items(): b = B(len(n) * 31 + ord(n[-1])); f(b); obj(n, b)
    save('own_base_props')
