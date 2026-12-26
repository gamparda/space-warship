"""What the ruins d, e and f share: worn linings with panels missing, gates between chambers, written words, letters, parcels, footprints, cloth. Built on room_more; coordinates as in room_kit."""
import random, math
from room_more import *
import room_command_parts as C, room_kit
room_kit.LEAN = 1          # the ruins are full of small things: their sides are few
G = random.Random(4711); LOOK_ = bool(os.environ.get('LOOK')); KRAFT, WOOD, WOOD2, PAPER_ = (.52, .36, .20), (.30, .135, .055), (.19, .08, .034), (1.12, 1.08, .96)
WHERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../game/godot/fonts/'); FONT = {}
def turned(yaw=0., pitch=0., roll=0.): return Matrix.Rotation(math.radians(yaw), 3, 'Y') @ Matrix.Rotation(math.radians(pitch), 3, 'X') @ Matrix.Rotation(math.radians(roll), 3, 'Z')
def text(R, s, p, n, h, tint=DARK, mat='plastic', up=Y, align='CENTER', font='NotoSansKR.ttf', bold=.007, lift=.0025, turn=0.):
    """words as thin flat faces; h: about the height of a letter"""
    if font not in FONT: FONT[font] = bpy.data.fonts.load(WHERE + font)
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.font = FONT[font]; cu.size = 1; cu.resolution_u = 1; cu.offset = bold; cu.align_x = align; cu.align_y = 'CENTER'; ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob); me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); vs = [tuple(v.co) for v in me.vertices]; fs = [list(f.vertices) for f in me.polygons]; nz = [f.normal.z for f in me.polygons]; bpy.data.objects.remove(ob)
    n, up = V(n).normalized(), V(up); r = up.cross(n).normalized(); up = n.cross(r); a = math.radians(turn); r, up = r * math.cos(a) + up * math.sin(a), up * math.cos(a) - r * math.sin(a); p = V(p) + n * lift; k = h * 1.9; R.add([p + r * x * k + up * y * k for x, y, _ in vs], [f if z > 0 else f[::-1] for f, z in zip(fs, nz)], mat, tint, smooth=False)
def lining(R, a, b, bands, holes=(), w=1.2, gone=.0, slack=.0, keep=(), seed=0, back=(.55, .55, .55), dots=True):
    """a wall of panels that has had a hard life: some are missing and show ribs and cables, some have slipped. holes: (from, to, low, high) along it; keep: stretches along it that stay whole"""
    g = random.Random(seed); A, d, n, L, rot = frame(a, b); k = max(1, round(L / w)); p = L / k; hi = max(q[1] for q in bands); lo = min(q[0] for q in bands); R.wall(a, b, 0, hi, 'rubber', back, holes)
    for i in range(k):
        for y0, y1, tint, mat in bands:
            seg = [(i * p + .005, (i + 1) * p - .005)]
            for h in holes:
                if y0 < h[3] - .01 and y1 > h[2] + .01: seg = [q for s_ in seg for q in ((s_[0], min(s_[1], h[0] - .05)), (max(s_[0], h[1] + .05), s_[1])) if q[1] - q[0] > .04]
            for h in holes:
                e0, e1 = max(i * p + .005, h[0] - .05), min((i + 1) * p - .005, h[1] + .05)
                for z0, z1 in ((h[3] + .05, y1), (y0, h[2] - .05)):
                    if e1 - e0 > .05 and z1 - z0 > .05 and y0 < h[3] - .01 and y1 > h[2] + .01: R.box(A + d * (e0 + e1) / 2 + Y * (z0 + z1) / 2 + n * .012, (e1 - e0, z1 - z0 - .01, .024), mat, tint, .005, rot, 1)
            for s0, s1 in seg:
                m = (s0 + s1) / 2; W_, H_ = s1 - s0, y1 - y0 - .01; whole = W_ < .5 or H_ < .4 or any(q0 < m < q1 for q0, q1 in keep); f = g.uniform(.86, 1.06); t = tuple(q * f * g.uniform(.97, 1.03) for q in tint); c = A + d * m + Y * (y0 + y1) / 2
                if not whole and g.random() < gone:              # what was behind it
                    for q in (-.3, .02, .33): R.box(c + d * W_ * q + n * .014, (.05, H_, .028), 'steel', (.42, .40, .37), .003, rot, 1)
                    for q in range(3): u = g.uniform(-.4, .4) * H_; cable(R, c - d * W_ * .49 + Y * u + n * .035, c + d * W_ * .49 + Y * (u + g.uniform(-.1, .1)) + n * .035, g.uniform(-.02, .09), g.uniform(.006, .013), g.choice((WHITE, (8, 2.4, .5), (.8, 2.8, 6), (2, 2, 2))), k=8, n=6)
                    continue
                r_ = rot; c = c + n * .012
                if not whole and g.random() < slack: q = g.uniform(-3.5, 3.5); r_ = rot @ Matrix.Rotation(math.radians(q), 3, 'Z') @ Matrix.Rotation(math.radians(g.uniform(1.5, 4)), 3, 'X'); c = c + n * (.03 + H_ * .03) - Y * .03
                R.box(c, (W_, H_, .024), mat, t, .005, r_, 1)
                if dots and H_ > .5 and W_ > .4: [dot(R, c + r_ @ V((x * (W_ / 2 - .05), y * (H_ / 2 - .06), .012)), r_ @ Z) for x in (-1, 1) for y in (-1, 1) if g.random() < .85]
def chamber(R, x0, x1, z0, z1, H, bands, holes={}, w=1.2, floor=None, ceil=('panel', (.6, .6, .58)), y=0., keep={}, seed=0, gone=.0, slack=.0, rail=None, skirt=(.5, .5, .5), sides=('near', 'right', 'far', 'left')):
    """four lined walls round a floor. holes: side -> [(centre along the axis, width, from, to)]"""
    if floor: R.deck(x0, x1, z0, z1, 0, floor[0], tint=floor[1])
    if ceil: R.deck(x0, x1, z0, z1, H, ceil[0], up=False, tint=ceil[1])
    for k, a, b, f in (('near', (x0, z0), (x1, z0), lambda c: c - x0), ('right', (x1, z0), (x1, z1), lambda c: c - z0), ('far', (x1, z1), (x0, z1), lambda c: x1 - c), ('left', (x0, z1), (x0, z0), lambda c: z1 - c)):
        if k not in sides: continue
        h = [(f(c) - q / 2, f(c) + q / 2, l, u) for c, q, l, u in holes.get(k, ())]; kp = [tuple(sorted((f(p), f(q)))) for p, q in keep.get(k, ())]; lining(R, a, b, bands, h, w, gone, slack, kp, seed * 7 + ord(k[0]))
        if rail: rail_strip(R, a, b, rail[0], rail[1], rail[2], rail[3] if len(rail) > 3 else 'paint', h, .034)
        rail_strip(R, a, b, .06, .12, skirt, 'steel', h, .03)
def gate(R, c, z0, z1, w, h, tint, frames=(True, True), axis='x', sill=True, t=.05):
    """the lining of an opening in a wall between z0 and z1, with a frame on either side"""
    S = (lambda a, y, b: (a, y, b)) if axis == 'x' else (lambda a, y, b: (b, y, a)); P = lambda a, y, b: V(S(c + a, y, b)); m, L = (z0 + z1) / 2, z1 - z0
    for q in (-1, 1): R.box(P(q * (w / 2 + .03), h / 2, m), S(.06, h, L + .06), 'steel', (.7, .7, .68), .005)
    R.box(P(0, h + .03, m), S(w + .12, .06, L + .06), 'steel', (.7, .7, .68), .005)
    if sill: R.box(P(0, .002, m), S(w, .016, L + .1), 'steel', (.8, .78, .72), .003)
    for on, z, s in ((frames[0], z0, -1), (frames[1], z1, 1)):
        if not on: continue
        for q in (-1, 1): R.box(P(q * (w / 2 + .10), h / 2 + .06, z + s * .03), S(.11, h + .12, t), 'paint', tint, .008); [bolt(R, P(q * (w / 2 + .10), y, z + s * (.03 + t / 2)), S(0, 0, s), .009) for y in (.18, .8, 1.45, 2.0) if y < h]
        R.box(P(0, h + .11, z + s * .03), S(w + .09, .11, t), 'paint', tint, .008)
def stamp(R, c, r, u, n, g, w, h):
    """on an envelope: its stamp and three lines of address; c middle of its face"""
    q = lambda a, b, dx, dy, mat, tint: R.quad(*[c + r * (a + x * dx / 2) + u * (b + y * dy / 2) + n * .0006 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], mat, tint)
    q(w * .38, h * .30, w * .14, h * .26, 'plastic', g.choice(((.5, .06, .04), (.05, .15, .32), (.08, .25, .14), (.5, .33, .06)))); [q(-w * .05 + i * w * .03, h * (.02 - i * .15), w * (.42 - .08 * i), h * .035, 'plastic', (.10, .10, .14)) for i in range(2)]
ENV = ((1.10, 1.05, .92), (1.14, 1.12, 1.05), (1.0, .93, .74), (.92, .98, 1.10), (1.1, .98, .90), (.86, .76, .52))
def letter(R, p, yaw=0., pitch=0., roll=0., g=G, w=.22, h=.11, face=True, t=.003):
    """an envelope that lies"""
    M_ = turned(yaw, pitch, roll); p = V(p); R.box(p, (w, t, h), 'cloth', g.choice(ENV), 0, M_)
    if face: s = 1 if g.random() < .75 else 0; s and stamp(R, p + M_ @ V((0, t / 2, 0)), M_ @ X, M_ @ -Z, M_ @ Y, g, w, h)
def bundle(R, p, yaw=0., n=8, g=G, w=.22, h=.11):
    """letters tied with string"""
    with put(R, at(*p, yaw)):
        for i in range(n): letter(R, (g.uniform(-.004, .004), .003 + i * .0062, g.uniform(-.004, .004)), g.uniform(-3, 3), g=g, w=w, h=h, face=i == n - 1, t=.0055)
        y = n * .0062 + .002; [R.box((0, y / 2, 0), s_, 'cloth', (.55, .38, .2), 0) for s_ in ((.004, y + .003, h + .012), (w + .012, y + .003, .004))]
def drift(R, cx, cz, rx, rz, h, n, seed=0, y=0., mat='cloth'):
    """a heap of letters: a soft mound with the letters lying on it"""
    g = random.Random(seed); f = lambda r: h * max(0, 1 - r * r) ** 1.5; m = 18; k = 6; rings = [[(cx + math.cos(a) * rx * q, y + max(.001, f(q) - .006), cz + math.sin(a) * rz * q) for a in (-i * 2 * pi / m for i in range(m))] for q in [j / k for j in range(1, k)]]
    if h > .06: R.add([(cx, y + h - .006, cz)] + [p for r in rings for p in r], [[0, 1 + i, 1 + (i + 1) % m] for i in range(m)] + [[1 + j * m + i, 1 + (j + 1) * m + i, 1 + (j + 1) * m + (i + 1) % m, 1 + j * m + (i + 1) % m] for j in range(k - 2) for i in range(m)], mat, (1.0, .95, .82))
    for i in range(n):
        a, r = g.uniform(0, 2 * pi), g.random() ** .55 * 1.12; b = f(min(1, r)); s = min(24, 60 * h) * min(1, r) * (1 - min(1, r) * .5) * 1.6; letter(R, (cx + math.cos(a) * rx * r, y + b + .003 + g.random() * .012, cz + math.sin(a) * rz * r), g.uniform(0, 360), g.uniform(-s, s) * .6, g.uniform(-s, s) * .6, g)
def parcel(R, p, s, yaw=0., tint=KRAFT, string=True, g=G, rot=None):
    """brown paper, string, a label; p: middle of its underside"""
    w, h, d = s
    with put(R, at(*p, yaw) if rot is None else Matrix.Translation(p) @ rot.to_4x4()):
        f = g.uniform(.82, 1.1); R.box((0, h / 2, 0), s, 'cloth', tuple(q * f for q in tint), .008); R.box((0, h + .0006, 0), (w * .98, .001, .05), 'plastic', (.50, .36, .18), 0)
        if string: x = g.uniform(-.12, .12) * w; [R.box((c[0], h / 2, c[2]), q, 'cloth', (.75, .66, .48), 0) for c, q in (((x, 0, 0), (.006, h + .006, d + .006)), ((0, 0, x * .5), (w + .006, h + .006, .006)))]; R.lathe((x, h + .002, x * .5), Y, [(.012, 0), (.014, .006), (.006, .012)], 'cloth', (.75, .66, .48), 8)
        a = min(.16, w * .42); R.quad(*[(w * .22 + i * a / 2, h + .0016, d * .18 + j * a * .3) for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))], 'cloth', PAPER_); [R.quad(*[(w * .22 - a * .05 + i * a * .36, h + .0022, d * .18 - a * .15 + q * a * .12 + j * a * .016) for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))], 'plastic', (.1, .1, .13)) for q in range(3)]
        R.quad(*[(-w * .5 + w * .16 + i * w * .11, h * .55 + j * h * .12, d / 2 + .0008) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'plastic', (.50, .05, .03))
def sack(R, p, r=.24, h=.62, tint=(.62, .55, .40), seed=0, yaw=0., tied=True):
    """a mail sack standing, full of corners"""
    g = random.Random(seed); W = [(g.randint(2, 5), g.uniform(0, 6), g.uniform(.02, .06), g.uniform(2, 6)) for _ in range(5)]; n = 32; prof = [(.55, 0), (.86, .015), (1.0, .10), (1.04, .30), (1.0, .50), (.93, .66), (.78, .79), (.50, .88), (.24, .93), (.18, .955), (.26, .99), (.40, 1.05), (.44, 1.09)] if tied else [(.55, 0), (.86, .015), (1.0, .10), (1.03, .32), (1.0, .60), (.98, .88), (1.0, 1.0), (1.03, 1.01), (.98, 1.0), (.94, .86), (.90, .70)]
    fold = lambda a, v: .16 * max(0, v - .55) / .45 * math.sin(a * 8 + 1) if tied else .03 * math.sin(a * 6) * v
    with put(R, at(*p, yaw)):
        L = [[V((math.cos(a) * r * q * (1 + sum(s * math.sin(k * a + f + v * w) for k, f, s, w in W) * (1 if .05 < v < .8 else .5) + fold(a, v)), h * v, math.sin(a) * r * q * (1 + sum(s * math.cos(k * a + f + v * w) for k, f, s, w in W) * (1 if .05 < v < .8 else .5) + fold(a, v)))) for a in (-i * 2 * pi / n for i in range(n))][::-1] for q, v in prof]; R.loft(L, 'cloth', tint, (True, tied)); tied and R.lathe((0, h * .925, 0), Y, [(r * .25, 0), (r * .29, .006), (r * .29, .020), (r * .25, .026)], 'cloth', (.75, .60, .36), 14, caps=(False, False))
        if not tied: R.lathe((0, h * .72, 0), Y, [(r * .92, 0), (r * .5, .06), (0, .07)], 'cloth', (1.0, .95, .82), 18, caps=(False, False)); [letter(R, (g.uniform(-.5, .5) * r, h * .82 + g.uniform(0, .05), g.uniform(-.5, .5) * r), g.uniform(0, 360), g.uniform(-40, 40), g.uniform(-40, 40), g) for _ in range(14)]
        R.box((0, h * .5, r * 1.02), (.14, .10, .004), 'cloth', PAPER_, 0); R.box((0, h * .52, r * 1.02 + .003), (.09, .014, .001), 'plastic', DARK, 0)
def sole(R, x, z, yaw, left, tint, y=.0035, k=1., mat='stone'):
    """the print of a boot: ball, waist and heel, with its tread"""
    s = -1 if left else 1; P = lambda L: [(q[0] * s * k, y, q[1] * k) for q in L]; ball = [(-.043, .03), (-.050, .075), (-.045, .115), (-.022, .143), (.010, .146), (.034, .122), (.044, .08), (.040, .03)]; heel = [(-.032, -.125), (-.036, -.075), (.034, -.075), (.032, -.125), (.016, -.143), (-.016, -.143)]
    with put(R, at(x, 0, z, yaw)):
        for L in (ball, heel): q = P(L); a = sum(q[i][0] * q[(i + 1) % len(q)][2] - q[(i + 1) % len(q)][0] * q[i][2] for i in range(len(q))); R.add(q if a < 0 else q[::-1], [list(range(len(q)))], mat, tint, smooth=False)
        for i in range(5): R.quad(*[(a * .034 * k, y + .001, (.045 + i * .02 + b * .003) * k) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))], mat, tuple(q * 1.8 for q in tint))
        for i in range(2): R.quad(*[(a * .025 * k, y + .001, (-.115 + i * .022 + b * .003) * k) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))], mat, tuple(q * 1.8 for q in tint))
def track(R, pts, tint, step=.62, wide=.11, seed=0, mat='stone', y=.0035):
    """footprints along a way"""
    g = random.Random(seed); s = .2; left = False; P = [V((x, 0, z)) for x, z in pts]; L = [(b - a).length for a, b in zip(P, P[1:])]
    while s < sum(L):
        q, i = s, 0
        while q > L[i]: q -= L[i]; i += 1
        d = (P[i + 1] - P[i]).normalized(); c = P[i] + d * q + Y.cross(d) * wide * (1 if left else -1); sole(R, c.x + g.uniform(-.02, .02), c.z + g.uniform(-.02, .02), math.degrees(math.atan2(d.x, d.z)) + g.uniform(-6, 6) + (7 if left else -7), left, tint, y, mat=mat); left = not left; s += step * g.uniform(.9, 1.08)
def sheet(R, P, mat, tint, seed=0, amp=.02, n=22, m=14):
    """cloth over four corners a b c d, hanging and creased"""
    g = random.Random(seed); a, b, c, d = map(V, P); nn = (b - a).cross(d - a).normalized(); W = [(g.uniform(4, 14), g.uniform(4, 14), g.uniform(0, 6)) for _ in range(5)]; f = lambda u, v: sum(math.sin(p * u + q * v + r) ** 3 for p, q, r in W) / 3 * amp; R.add([a.lerp(b, i / n).lerp(d.lerp(c, i / n), j / m) + nn * f(i / n, j / m) for j in range(m + 1) for i in range(n + 1)], [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(m) for i in range(n)], mat, tint)
def pendant(R, x, z, H, y=2.6, on=True, r=.24, tint=(.05, .16, .12), tilt=0., chain=True):
    """an enamel shade on its cord"""
    o = V((x, y, z)); ax = turned(0, tilt, tilt * .6) @ Y; R.lathe(o, ax, [(r, 0), (r * 1.02, .006), (r * .94, .05), (r * .62, .12), (r * .28, .165), (r * .20, .175), (r * .20, .25), (r * .10, .27)], 'paint', tint, 30, caps=(False, True)); R.lathe(o + ax * .003, ax, [(r * .985, 0), (r * .90, .05), (r * .58, .115), (0, .13)], 'ceramic', (1.1, 1.1, 1.05), 30, caps=(False, False)); R.lathe(o + ax * .035, ax, [(0, -.055), (.03, -.045), (.045, -.01), (.03, .04), (.018, .08)], 'lamp' if on else 'plastic', WHITE if on else (.3, .3, .28), 16, caps=(False, False)); on and R.lathe(o + ax * .012, -ax, [(0, .004), (r * .80, 0)][::-1], 'lamp', WHITE, 24, caps=(False, False)); t = o + ax * .26; chain and R.pipe([t, V((x, max(H - .6, y + .3), z)).lerp(t, .3), (x, H, z)], .007, 'rubber', n=7)
    if on: R.A['lamps'].append([round(q, 3) for q in (x - r * .7, y, z, x + r * .7, y, z, r * .6, 0, -1, 0)])
def spot(R, k, p, what, look):
    """a place where something is to be found: p on the floor where the case lies, look: the thing itself"""
    R.A.setdefault('spots', []).append(dict(i=k, p=[round(q, 2) for q in p], look=[round(q, 2) for q in look], what=what))
def close(R, name, E, views, extra=()):
    """to the bake, or to the photographs"""
    bpy.context.scene.view_settings.exposure = float(os.environ.get('EXPO', 1.0)); R.A['views'] = views; pick = os.environ.get('VIEWS'); 
    if pick: R.A['views'] = [views[int(i)] for i in pick.split(',')]
    finish(R, name, E, extra)
