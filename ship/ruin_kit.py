"""What the three ruins share (room_ruin_a, _b, _c), on top of room_deck1: handwriting, rock, ice, books, things left lying. A ruin is walked like a room: door at the origin, onwards to +z.
Its light comes in three layers that the game can dim apart: 'lamp' what still has power, 'red' the emergency lamps, 'glow' what needs no power (sky, helmet lamps, the last growing lamp)."""
from room_more import *
from mathutils import noise as NZ
import room_kit; room_kit.LEAN = 1          # fewer sides on small things: a ruin is full of them (room_lean.json has no say here)
WOOD, WOODD, PAPER, INK, ICE, SNOW, SOIL = (.36, .20, .095), (.20, .108, .053), (.80, .74, .58), (.05, .05, .07), (.60, .75, .84), (.82, .88, .94), (.17, .13, .10)
def mixc(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))
def dim(t, k): return tuple(q * k for q in t)
def basis(n, up=Y): n = V(n).normalized(); r = V(up).cross(n); r = r.normalized() if r.length > 1e-4 else V((1, 0, 0)); return r, n.cross(r), n

# ------------------------------------------------------------------ handwriting: Hangul put together from strokes, one line of ink each
_C = lambda x=.5, y=.5, r=.5, n=8: [(x + r * math.sin(i * 2 * pi / n), y - r * math.cos(i * 2 * pi / n)) for i in range(n + 1)]
_J = {'ㄱ': [[(0, .05), (1, 0), (.75, 1)]], 'ㄴ': [[(.05, 0), (0, .95), (1, .9)]], 'ㄷ': [[(.95, 0), (.05, .05), (0, .95), (1, .92)]], 'ㄹ': [[(0, .04), (.95, 0), (.92, .48), (.04, .52), (0, 1), (1, .95)]], 'ㅁ': [[(.05, 0), (0, 1), (.95, .96), (1, 0), (.05, .03)]], 'ㅂ': [[(.05, 0), (.05, 1), (.95, 1), (.95, 0)], [(.05, .5), (.95, .48)]],
    'ㅅ': [[(.55, 0), (.4, .5), (0, 1)], [(.48, .3), (1, 1)]], 'ㅇ': [_C()], 'ㅈ': [[(0, .05), (.95, 0), (.5, .5), (0, 1)], [(.55, .45), (1, 1)]], 'ㅊ': [[(.35, -.12), (.65, -.08)], [(0, .18), (.95, .14), (.5, .6), (0, 1)], [(.55, .55), (1, 1)]], 'ㅋ': [[(0, .05), (1, 0), (.75, 1)], [(.05, .5), (.88, .45)]], 'ㅌ': [[(.95, 0), (.05, .05), (0, .95), (1, .92)], [(.05, .5), (.9, .46)]], 'ㅍ': [[(0, .05), (1, 0)], [(.3, .05), (.33, .95)], [(.7, .05), (.66, .95)], [(0, 1), (1, .95)]], 'ㅎ': [[(.35, -.1), (.65, -.08)], [(0, .2), (1, .16)], _C(.5, .66, .34)]}
for _d, _s in (('ㄲ', 'ㄱㄱ'), ('ㄸ', 'ㄷㄷ'), ('ㅃ', 'ㅂㅂ'), ('ㅆ', 'ㅅㅅ'), ('ㅉ', 'ㅈㅈ'), ('ㄳ', 'ㄱㅅ'), ('ㄵ', 'ㄴㅈ'), ('ㄶ', 'ㄴㅎ'), ('ㄺ', 'ㄹㄱ'), ('ㄻ', 'ㄹㅁ'), ('ㄼ', 'ㄹㅂ'), ('ㄽ', 'ㄹㅅ'), ('ㄾ', 'ㄹㅌ'), ('ㄿ', 'ㄹㅍ'), ('ㅀ', 'ㄹㅎ'), ('ㅄ', 'ㅂㅅ')): _J[_d] = [[(x * .46 + k * .54, y) for x, y in q] for k in (0, 1) for q in _J[_s[k]]]
_L, _T = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ', ' ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ'
_v = lambda x: [(x, 0), (x, 1)]; _h = lambda y, x0=0, x1=1: [(x0, y), (x1, y - .03)]
_VV = {0: [_v(.35), _h(.5, .35, 1)], 1: [_v(.2), _h(.5, .2, .8), _v(.8)], 2: [_v(.35), _h(.38, .35, 1), _h(.62, .35, 1)], 3: [_v(.2), _h(.4, .2, .8), _h(.62, .2, .8), _v(.8)], 4: [_v(.8), _h(.5, .1, .8)], 5: [_v(.5), _h(.5, 0, .5), _v(.95)], 6: [_v(.8), _h(.38, .1, .8), _h(.62, .1, .8)], 7: [_v(.5), _h(.4, 0, .5), _h(.62, 0, .5), _v(.95)], 20: [_v(.6)]}
_VH = {8: [_h(1), [(.5, 0), (.5, 1)]], 12: [_h(1), [(.33, 0), (.33, 1)], [(.67, 0), (.67, 1)]], 13: [_h(0), [(.5, 0), (.5, 1)]], 17: [_h(0), [(.33, 0), (.33, 1)], [(.67, 0), (.67, 1)]], 18: [_h(.5)]}
_VC = {9: (8, 0), 10: (8, 1), 11: (8, 20), 14: (13, 4), 15: (13, 5), 16: (13, 20), 19: (18, 20)}
_N = {'0': [_C(.5, .5, .42, 9)], '1': [[(.3, .15), (.55, 0), (.55, 1)]], '2': [[(.1, .2), (.5, 0), (.85, .25), (.1, 1), (.9, 1)]], '3': [[(.1, .05), (.85, .05), (.45, .4), (.85, .7), (.45, 1), (.1, .85)]], '4': [[(.6, 0), (.1, .65), (.95, .65)], [(.7, .35), (.7, 1)]], '5': [[(.85, 0), (.2, 0), (.15, .42), (.75, .45), (.8, .85), (.1, 1)]], '6': [[(.75, 0), (.2, .5), (.2, .95), (.75, .95), (.75, .55), (.2, .6)]], '7': [[(.1, .05), (.9, 0), (.4, 1)]], '8': [[(.8, .15), (.3, .05), (.25, .35), (.8, .7), (.6, 1), (.2, .85), (.75, .3), (.8, .15)]], '9': [[(.8, .4), (.3, .45), (.25, .1), (.75, .05), (.8, .4), (.6, 1)]],
    '.': [[(.3, .92), (.4, 1)]], ',': [[(.4, .9), (.25, 1.15)]], '-': [[(.1, .5), (.8, .48)]], '/': [[(.8, 0), (.2, 1)]], ':': [[(.4, .3), (.45, .36)], [(.4, .8), (.45, .86)]], '!': [[(.5, 0), (.45, .7)], [(.44, .92), (.46, 1)]], '?': [[(.15, .15), (.5, 0), (.8, .25), (.45, .55), (.45, .7)], [(.44, .92), (.46, 1)]], '+': [[(.5, .2), (.5, .8)], [(.15, .5), (.85, .5)]], '=': [[(.1, .35), (.9, .33)], [(.1, .65), (.9, .63)]], '(': [[(.7, -.05), (.4, .5), (.7, 1.05)]], ')': [[(.3, -.05), (.6, .5), (.3, 1.05)]], '*': [[(.5, .1), (.5, .8)], [(.15, .25), (.85, .65)], [(.85, .25), (.15, .65)]], 'm': [[(.05, 1), (.05, .4), (.5, .5), (.5, 1), (.5, .5), (.95, .5), (.95, 1)]], 'c': [[(.9, .45), (.3, .45), (.2, .9), (.9, .95)]], 'x': [[(.1, .4), (.9, 1)], [(.9, .4), (.1, 1)]], '~': [[(.05, .55), (.3, .4), (.65, .6), (.95, .45)]], '%': [[(.85, 0), (.15, 1)], _C(.2, .2, .15, 5), _C(.8, .8, .15, 5)]}
def glyph(ch):
    """strokes in a box 1 wide and 1 high, y down, and how far to go on"""
    k = ord(ch) - 0xAC00
    if not 0 <= k < 11172: return _N.get(ch, []), (.62 if ch in '0123456789mc+=x~%?' else .4)
    l, v, t = k // 588, k // 28 % 21, k % 28; hh = .56 if t else 1.; S = []; put_ = lambda Q, x0, y0, x1, y1: S.extend([(x0 + (x1 - x0) * x, y0 + (y1 - y0) * y) for x, y in q] for q in Q)
    if v in _VV: put_(_J[_L[l]], .02, .08 * hh, .52, .86 * hh); put_(_VV[v], .60, 0, .96, hh * .98)
    elif v in _VH: put_(_J[_L[l]], .18, 0, .80, .52 * hh); a = (.62, .86) if v in (8, 12) else (.70, .98) if v in (13, 17) else (.6, 1.); put_(_VH[v], .02, a[0] * hh, .98, a[1] * hh)
    else: h_, u = _VC[v]; put_(_J[_L[l]], .08, 0, .56, .5 * hh); a = (.60, .82) if h_ == 8 else (.68, .94) if h_ == 13 else (.6, 1.); put_(_VH[h_], 0, a[0] * hh, .66, a[1] * hh); put_(_VV[u], .66, 0, .98, hh * .98)
    if t: put_(_J[_T[t]], .16, .66, .84, 1.)
    return S, 1.08
def hand(R, text, c, n, size=.03, up=Y, tint=INK, mat='rubber', pen=None, lift=.0014, turn=0., seed=0, middle=True, shaky=.05):
    """writes text on the surface at c that faces n; lines are parted by \\n; size: how high a letter is"""
    g = random.Random(sum(map(ord, text)) + seed); r, u, n = basis(n, up); a = math.radians(turn); r, u = r * math.cos(a) + u * math.sin(a), u * math.cos(a) - r * math.sin(a); pen = (pen or size * .085) / 2; c = V(c) + n * lift; vs, fs = [], []; L = text.split('\n')
    for j, line in enumerate(L):
        G = [glyph(q) for q in line]; w = sum(q[1] for q in G) * size; x = -w / 2 if middle else 0.; y0 = (len(L) - 1) * size * .75 - j * size * 1.5
        for S, adv in G:
            dy, sl = g.uniform(-.06, .06), g.uniform(-.04, .04)
            for q in S:
                P = [r * (x + (px + sl * (1 - py) + g.gauss(0, shaky * .4)) * size) + u * (y0 + size * (.5 + dy - py + g.gauss(0, shaky * .4))) for px, py in q]; k0 = len(vs)
                for i, p in enumerate(P):
                    d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); s_ = n.cross(d.normalized() if d.length > 1e-9 else r) * pen * (1.1 if 0 < i < len(P) - 1 else .8); vs += [c + p + s_, c + p - s_]
                fs += [[k0 + 2 * i, k0 + 2 * i + 1, k0 + 2 * i + 3, k0 + 2 * i + 2] for i in range(len(P) - 1)]
            x += adv * size
    if fs: R.add(vs, fs, mat, tint, None, smooth=False)
def scrawl(R, c, n, w, h, rows, up=Y, tint=dim(INK, 2.2), seed=1, turn=0., lift=.0012):
    """lines of writing too small to read: a wavy stroke per word"""
    g = random.Random(seed); r, u, n = basis(n, up); a = math.radians(turn); r, u = r * math.cos(a) + u * math.sin(a), u * math.cos(a) - r * math.sin(a); c = V(c) + n * lift; vs, fs = [], []; s_ = h / rows * .055
    for j in range(rows):
        y = h / 2 - (j + .6) * h / rows; x = -w / 2; e = w / 2 - (g.random() ** 3) * w * .6
        while x < e - .008:
            l = min(e - x, g.uniform(.05, .16) * w); m = max(2, int(l / (h / rows) * 2.2)); k0 = len(vs)
            for i in range(m + 1): p = c + r * (x + l * i / m) + u * (y + (g.uniform(.05, .32) if i % 2 else 0) * h / rows); vs += [p + u * s_, p - u * s_]
            fs += [[k0 + 2 * i + 1, k0 + 2 * i + 3, k0 + 2 * i + 2, k0 + 2 * i] for i in range(m)]; x += l + w * .022
    if fs: R.add(vs, fs, 'rubber', tint, None, smooth=False)
def sheet(R, c, n, w, h, up=Y, tint=PAPER, turn=0., curl=.004, rows=0, seed=1, text=None, size=.02, lift=.0012):
    """a sheet of paper on a surface, its corners lifted a little; rows of scrawl on it, or a text to read"""
    g = random.Random(seed); r, u, n = basis(n, up); a = math.radians(turn); r, u = r * math.cos(a) + u * math.sin(a), u * math.cos(a) - r * math.sin(a); c = V(c); m = 6; q = [(g.uniform(.2, 1) * curl * 2.5) for _ in range(4)]
    f = lambda x, y: lift + sum(q[k] * max(0, (sx * x + sy * y) - .62) ** 2 * 6 for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))))
    R.add([c + r * w * i / m + u * h * j / m - (r * w + u * h) / 2 + n * f(i / m - .5, j / m - .5) for j in range(m + 1) for i in range(m + 1)], [[j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i] for j in range(m) for i in range(m)], 'plastic', dim(tint, g.uniform(.9, 1.04)))
    if text: hand(R, text, c + n * lift, n, size, u, turn=0)
    elif rows: scrawl(R, c + n * lift, n, w * .80, h * .84, rows, u, seed=seed)

# ------------------------------------------------------------------ walls and ways between chambers
def lined(R, pts, H, low, hi, trim, holes={}, split=1.0, w=1.2, lmat='paint', hmat='paint', close=False, base=.12):
    """the walls along pts, clockwise as seen from above with x to the right and z away; holes: {number of the wall: [(from, to, low, high)]}"""
    P = list(pts) + ([pts[0]] if close else [])
    for i, (a, b) in enumerate(zip(P, P[1:])):
        h = holes.get(i, []); panels(R, a, b, [(base + .01, split - .05, low, lmat), (split + .05, H, hi, hmat)], h, w=w); rail_strip(R, a, b, split, .09, trim[0], trim[1], holes=h, t=.034); rail_strip(R, a, b, base / 2 + .008, base + .024, dim(low, .6), lmat, holes=h, t=.034)
        A_, d, n, L, rot = frame(a, b)
        for p, q, l, u in h:                             # the wall over a doorway
            if l < .3 and H - u > .25: R.box(A_ + d * (p + q) / 2 + Y * (u + .18 + H) / 2 + n * .012, (q - p + .11, H - u - .19, .024), hmat, hi, .006, rot)
def portal(R, x, z0, z1, w=1.2, h=2.1, tint=DARK, sill='steel', plate=(.55, .55, .55)):
    """a short way through a thick wall: steel lining, a bolted frame at either end; also a floor to walk on"""
    m, L = (z0 + z1) / 2, z1 - z0 + .05
    for q in (-1, 1): R.box((x + q * (w / 2 + .04), h / 2, m), (.08, h, L), 'steel', plate, .006); [R.box((x + q * (w / 2 + .012), h / 2, m + e * L * .25), (.03, h - .1, .05), 'paint', tint, .006) for e in (-1, 1)]
    R.box((x, h + .04, m), (w + .16, .08, L), 'steel', plate, .006); R.box((x, -.006, m), (w, .03, L), sill, plate, .003)
    for i in range(int(L / .12)): R.box((x, .011, m - L / 2 + .08 + i * .12), (w * .8, .006, .03), 'rubber', r=0)
    for z, s in ((z0, -1), (z1, 1)):
        for q in (-1, 1): R.box((x + q * (w / 2 + .11), h / 2 + .06, z + s * .035), (.17, h + .12, .06), 'paint', tint, .010); [bolt(R, (x + q * (w / 2 + .12), y, z + s * .065), (0, 0, s), .012) for y in (.18, .7, 1.25, 1.8)]
        R.box((x, h + .10, z + s * .035), (w + .39, .17, .06), 'paint', tint, .010); [bolt(R, (x + w * k, h + .10, z + s * .065), (0, 0, s), .012) for k in (-.35, 0, .35)]
    R.floor(x - w / 2 - .22, x + w / 2 + .22, z0 - .3, z1 + .3)
def planks(R, x0, x1, z0, z1, tint=WOOD, w=.16, y=0., seed=1, along='z', gap=.004, wear=.18):
    """a floor of boards, each its own shade, some a little proud, with their nails"""
    g = random.Random(seed); R.deck(x0, x1, z0, z1, y - .02, 'rubber', tint=BLACK); a0, a1, b0, b1 = (x0, x1, z0, z1) if along == 'z' else (z0, z1, x0, x1); n = max(1, round((a1 - a0) / w)); p = (a1 - a0) / n
    for i in range(n):
        a, b = a0 + (i + .5) * p, b0 + g.uniform(-2, 0)
        while b < b1:
            e = b + g.uniform(1.6, 3.2); s, t = max(b, b0), min(e, b1); b = e
            if t - s < .05: continue
            f = g.uniform(1 - wear, 1 + wear); q = g.uniform(-.002, .001); c = (a, y - .012 + q, (s + t) / 2) if along == 'z' else ((s + t) / 2, y - .012 + q, a); R.box(c, (p - gap, .024, t - s - gap) if along == 'z' else (t - s - gap, .024, p - gap), 'plastic', dim(tint, f), .003, seg=1, skip=('-y',))
def around(cx, cz, r, k, n, t0=-pi / 2): t = t0 + (k - .5) * 2 * pi / n; return (cx + r * math.cos(t), cz + r * math.sin(t))

# ------------------------------------------------------------------ ice and snow
def frost(R, c, n, w, h, seed=1, up=Y, tint=SNOW, thick=.02, mat='ceramic', spokes=40, rough=.45, lift=.001, fit=None):
    """a patch of ice grown on a surface: thick in the middle, needles at its edge, and a thin clear rim; fit(p) -> (place, normal) lays it on something round"""
    g = V((seed * 3.7, seed * 1.3, 0)); r, u, n = basis(n, up); c = V(c); K = (.0, .38, .70, .88, 1.); vs = []; S = spokes
    for j, k in enumerate(K):
        for i in range(S):
            t = i * 2 * pi / S; e = V((math.cos(t), math.sin(t), 0)); f = 1 + rough * (NZ.noise(e * 1.1 + g) * 1.2 + .45 * NZ.noise(e * 4 + g) * k) + ((.16 * (i % 2) + .10 * (i % 3 == 0)) * (.4 + NZ.noise(e * 6 + g)) if j == 4 else 0); p = r * e.x * w / 2 * k * f + u * e.y * h / 2 * k * f; o, m = fit(c + p) if fit else (c + p, n); vs.append(o + m * (lift + thick * (1 - k ** 2) * (.7 + .6 * NZ.noise(p * 9 + g)) if k < 1 else lift * .5))
    F = lambda js: [[j * S + i, j * S + (i + 1) % S, (j + 1) * S + (i + 1) % S, (j + 1) * S + i][::-1] for j in js for i in range(S)]; fs = F((1, 2)) + [[S + i for i in range(S)]]; R.add(vs, fs, mat, tint); R.add(vs, F((3,)), mat, mixc(dim(ICE, .75), tint, .55))
def icicle(R, p, l, r, tint=ICE, n=6): p = V(p); R.lathe(p + Y * .01, -Y, [(r * 1.5, 0), (r, .02 + l * .05), (r * .75, l * .35), (r * .42, l * .7), (.0006, l + .01)], 'ceramic', tint, n, caps=(False, False))
def icicles(R, a, b, n, l=(.04, .30), seed=1, r=.012):
    """a fringe of icicles along an edge overhead"""
    g = random.Random(seed); a, b = V(a), V(b)
    for i in range(n): t = g.random(); q = l[0] + (l[1] - l[0]) * g.random() ** 2.4; icicle(R, a.lerp(b, t) + V((g.gauss(0, .008), 0, g.gauss(0, .008))), q, r * (.5 + q / l[1]), mixc(ICE, SNOW, g.random()))
def drift(R, a, b, n, w=.5, h=.3, seed=1, tint=SNOW, back=.0, mat='ceramic', cut=.16):
    """snow (or dust, soil) blown against the foot of a wall from a to b (x, z), lying towards n"""
    a, b, n = V((a[0], 0, a[1])), V((b[0], 0, b[1])), V(n); L = (b - a).length; k = max(3, int(L / cut)); m = 7; g = V((seed * 5.1, 0, seed * 2.3)); vs = []
    for i in range(k + 1):
        t = i / k; e = min(1, t * 5, (1 - t) * 5) ** .6; q = a + (b - a) * t; s = e * (.55 + .8 * abs(NZ.noise(q * .9 + g)) + .25 * NZ.noise(q * 3 + g))
        for j in range(m + 1): x = j / m; vs.append(q - n * back + n * (x * w * (.35 + .75 * s) + back * (1 - x)) + Y * (h * s * (1 - x) ** 1.8 + .012 * NZ.noise(q * 8 + V((x * 6, 0, 0)) + g) * (1 - x) - .004 * x + .0005))
    fs = [[i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j] for i in range(k) for j in range(m)]
    if (vs[1] - vs[0]).cross(vs[m + 1] - vs[0]).y < 0: fs = [f[::-1] for f in fs]
    R.add(vs, fs, mat, tint)
def heap(R, c, rx, rz, h, seed=1, tint=SNOW, mat='ceramic', n=32, m=9, rough=.25):
    """a low heap on the floor"""
    g = V((seed * 2.9, seed * 1.7, 0)); vs = [V(c) + Y * (h * (1 + rough * NZ.noise(g)))]; c = V(c)
    for j in range(1, m + 1):
        k = j / m
        for i in range(n): t = i * 2 * pi / n; e = V((math.cos(t), 0, math.sin(t))); f = 1 + rough * 1.6 * NZ.noise(e * 1.2 + g); p = V((e.x * rx, 0, e.z * rz)) * k * f; vs.append(c + p + Y * max(-.004, h * (1 - k ** 1.6) * (1 + rough * NZ.noise(p * 3 + g)) + .05 * h * NZ.noise(p * 11 + g) - .004 * k))
    fs = [[0, 1 + (i + 1) % n, 1 + i] for i in range(n)] + [[1 + (j - 1) * n + i, 1 + (j - 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n, 1 + j * n + i] for j in range(1, m) for i in range(n)]; R.add(vs, fs, mat, tint)

# ------------------------------------------------------------------ rock
def rough(p, a=1., g=V((0, 0, 0))): return a * (.55 * (NZ.noise(p * .45 + g) + .5) + .40 * NZ.voronoi(p * .85 + g)[0][0] + .16 * NZ.noise(p * 1.9 + g) + .13 * NZ.voronoi(p * 2.6 + g)[0][0] + .035 * NZ.noise(p * 6.5 + g))
def rock(R, c, s, seed=1, tint=(.62, .58, .54), sub=2, mat='stone', flat=.35, rot=0., y0=None):
    """a stone: an icosphere broken along planes"""
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1.); g = random.Random(seed); c = V(c); s = V(s) if hasattr(s, '__len__') else V((s, s * .8, s)); o = V((seed * 1.7, seed * .9, seed * 2.1)); K = [(V((g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, 1))).normalized(), g.uniform(.55, .85)) for _ in range(9)]; M = Matrix.Rotation(rot, 3, 'Y')
    for v in b.verts:
        p = v.co.copy()
        for n, d in K:
            q = p.dot(n) - d
            if q > 0: p -= n * q * .92
        p *= 1 + .16 * NZ.noise(p * 1.8 + o); v.co = c + M @ V((p.x * s.x, p.y * s.y, p.z * s.z))
        if y0 is not None: v.co.y = max(v.co.y, y0)
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); R.bm(b, mat, tint)
def cave(R, zs, sec, seed=1, amp=.5, n=64, floor=18, tint=(.60, .56, .52), veins=None, mat='stone', end=True, ftint=None, start=False, calm=None):
    """a way cut through rock: sec(z) -> (middle x, half width, height); the rock only ever gives way outwards, so what sec says stays free. veins(p) -> colour or None. calm(z): 0..1, how rough it is there"""
    o = V((seed * 3.1, seed * 7.7, seed * 1.9)); RG = []; pw = .62
    for z in zs:
        x0, w, h = sec(z); r = []; k_ = calm(z) if calm else 1.
        for i in range(n + 1):
            t = pi - pi * i / n; c, s = math.cos(t), math.sin(t); d = V((c, max(s, 0), 0)); p = V((x0 + w * math.copysign(abs(c) ** pw, c), h * max(s, 0) ** pw, z)); q = rough(p, amp * k_, o) * (.35 + .65 * min(1, p.y / .7)); p = p + V((d.x * q, d.y * q, .25 * amp * NZ.noise(p * 1.3 + o) * k_)); r.append(p)
        a, b = r[-1], r[0]
        for j in range(1, floor): p = a.lerp(b, j / floor); p.y = .028 * NZ.noise(p * 1.6 + o) + .016 * NZ.noise(p * 7 + o) - .012 + max(0, abs(p.x - x0) - w + .1) * .5; r.append(p)
        RG.append(r)
    m = len(RG[0]); A_, B_ = {}, {}
    def face(P, fl):
        c = sum(P, V((0, 0, 0))) / len(P); t = (veins(c) if veins else None) or None; f = 1 + .22 * NZ.noise(c * 1.4 + o) + .10 * NZ.noise(c * 5 + o); b = (ftint or dim(tint, .8)) if fl else tint; return (tuple(round(q * f * 24) / 24 for q in b), 'stone') if t is None else t
    V_ = [p for r in RG for p in r]; F = {}
    for i in range(len(RG) - 1):
        for j in range(m): f = [i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m]; F.setdefault(face([V_[k] for k in f], j >= n), []).append(f)
    def cap(r, away):                                    # the rock at the end of the way
        nonlocal V_; c = sum(r, V((0, 0, 0))) / m; c = V((sec(r[0].z)[0], sec(r[0].z)[2] * .45, sum(p.z for p in r) / m)); K = 13; b = len(V_); base = len(V_) - m if away > 0 else 0
        for k in range(1, K + 1):
            for p in r: q = p.lerp(c, k / K); V_.append(q + Z * away * (rough(q + Z * 3, amp * .9, o) - .2) * min(1, k / 3))
        for k in range(K):
            for j in range(m):
                a0 = base + j if k == 0 else b + (k - 1) * m + j; a1 = base + (j + 1) % m if k == 0 else b + (k - 1) * m + (j + 1) % m; f = [a0, b + k * m + j, b + k * m + (j + 1) % m, a1]; F.setdefault(face([V_[z] for z in f], False), []).append(f if away > 0 else f[::-1])
    if end: cap(RG[-1], 1)
    for (t, mt), L in F.items():
        u = sorted({k for f in L for k in f}); at_ = {k: i for i, k in enumerate(u)}; R.add([V_[k] for k in u], [[at_[k] for k in f] for f in L], mt, t, None, jig=False)
    for a, b in zip(zs, zs[1:]): x0, w, _ = sec((a + b) / 2); R.floor(round(x0 - w + .22, 3), round(x0 + w - .22, 3), a, b)

# ------------------------------------------------------------------ what people left
def book(R, c, yaw, s=(.17, .032, .23), tint=NAVY, face='up'):
    """a bound book lying down: covers, spine, the block of pages between"""
    with put(R, at(*c, yaw)): w, h, d = s; [R.box((0, y, 0), (w, .004, d), 'plastic', tint, 0) for y in (.002, h - .002)]; R.box((-w / 2 + .003, h / 2, 0), (.006, h, d), 'plastic', dim(tint, .9), .002, seg=1); R.box((.001, h / 2, 0), (w - .012, h - .008, d - .012), 'plastic', PAPER, 0, skip=('+y', '-y'))
def shelf_books(R, a, b, y, depth, n, seed=1, hs=(.19, .26), tints=((.035, .05, .10), (.20, .04, .03), (.07, .10, .06), (.24, .17, .09), (.05, .05, .05)), label=True, full=.97):
    """a row of books standing between a and b (x, z), their backs towards n; here and there one leans or is missing"""
    g = random.Random(seed); a, b = V((a[0], y, a[1])), V((b[0], y, b[1])); u = (b - a).normalized(); L = (b - a).length; n = V(n); rot = Matrix((u, Y, u.cross(Y))).transposed(); x = 0.; run_ = 0; t = g.choice(tints); h = g.uniform(*hs)
    while x < L - .05:
        w = g.uniform(.022, .048)
        if run_ <= 0: run_ = g.randint(4, 12); t = g.choice(tints); h = g.uniform(*hs); x += .0 if g.random() < full else g.uniform(.05, .16)
        run_ -= 1; q = Matrix.Rotation(g.uniform(.12, .2) if g.random() > full else g.uniform(-.006, .006), 3, u.cross(Y)); d = depth * g.uniform(.82, .95); c = a + u * (x + w / 2) + Y * h / 2 - n * (d / 2 - depth / 2 + .012)
        if x + w > L: break
        R.box(c, (w - .002, h, d), 'plastic', dim(t, g.uniform(.8, 1.25)), .004, q @ rot, 1)
        if label and w > .028: R.box(c + n * (d / 2 + .0006) + Y * h * .22, (w * .7, h * .16, .0012), 'plastic', dim(PAPER, g.uniform(.8, 1.)), 0, q @ rot)
        x += w + .001
def openbook(R, c, yaw=0., s=(.36, .25), h=.022, text=None, size=.014, seed=1):
    """an open book: two swelling halves, lines on both; text: what stands on the right-hand page (or on both, as a pair)"""
    with put(R, at(*c, yaw)):
        w, d = s; R.box((0, .003, 0), (w + .02, .006, d + .02), 'plastic', NAVY, .002, seg=1); m = 9; f = lambda t: .006 + h * (.25 + .75 * math.sin(min(1, t * 2.6) * pi / 2)) * (1 - .35 * t)
        for q in (-1, 1):
            P = [(q * w / 2 * i / m, f(i / m)) for i in range(m + 1)]; vs = [(x, y, z) for x, y in P for z in (-d / 2, d / 2)]; fs = [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(m)]; R.add(vs, fs if q > 0 else [k[::-1] for k in fs], 'plastic', PAPER); e = [(x, .006, z) for x, _ in P for z in (-d / 2, d / 2)]; k = 2 * (m + 1); R.add(vs + e, [f_ if q > 0 else f_[::-1] for i in range(m) for f_ in ([2 * i, 2 * i + 2, k + 2 * i + 2, k + 2 * i], [2 * i + 3, 2 * i + 1, k + 2 * i + 1, k + 2 * i + 3])] + [([2 * m, 2 * m + 1, k + 2 * m + 1, k + 2 * m] if q > 0 else [2 * m, 2 * m + 1, k + 2 * m + 1, k + 2 * m][::-1])], 'plastic', dim(PAPER, .85), smooth=False)
        T = text if isinstance(text, (tuple, list)) else (None, text)
        for q, t in ((-1, T[0]), (1, T[1])):
            c_ = V((q * w * .27, .006 + h * .86, 0)); n_ = V((q * .16, 1, 0))
            if t: hand(R, t, c_ + Y * .003, n_, size, -Z, seed=seed)
            else: scrawl(R, c_ + Y * .003, n_, w * .34, d * .82, 13, -Z, seed=seed + q)
def chair(R, x, z, yaw, tint=WOOD, seat=(.20, .05, .04), post_=True):
    """a wooden chair, faces +z at yaw 0"""
    with put(R, at(x, 0, z, yaw)):
        R.box((0, .445, 0), (.44, .03, .43), 'plastic', tint, .010); R.box((0, .472, .01), (.38, .035, .37), 'cloth', seat, .016, seg=3)
        for a in (-1, 1): R.pipe([(a * .185, 0, .185), (a * .175, .44, .17)], .017, 'plastic', tint, n=10); R.pipe([(a * .185, 0, -.21), (a * .175, .44, -.18), (a * .165, .98, -.25)], .017, 'plastic', tint, n=10, bend=.15); R.cyl((a * .18, .20, .18), (a * .18, .20, -.19), .010, 'plastic', tint, 8)
        for y in (.62, .77, .93): R.box((0, y, -.195 - (y - .44) * .115), (.34, .055, .016), 'plastic', dim(tint, 1.1), .006, Matrix.Rotation(-.12, 3, 'X'))
        R.cyl((-.18, .26, .18), (.18, .26, .18), .010, 'plastic', tint, 8)
    if post_: R.A['posts'].append([round(x, 3), round(z, 3), .27])
def lantern(R, p, lit=True, mat='lamp', tint=(.30, .04, .03), h=.26):
    """a storm lantern; what shines is a small tube behind its glass bars"""
    p = V(p); R.lathe(p, Y, [(.062, 0), (.068, .008), (.068, .045), (.052, .06), (.03, .066), (0, .066)], 'paint', tint, 22, caps=(True, False)); R.lathe(p + Y * (h - .06), Y, [(.045, -.012), (.055, 0), (.05, .015), (.026, .035), (.026, .05), (0, .052)], 'paint', tint, 22, caps=(True, False))
    for i in range(4): t = i * pi / 2 + .4; e = V((math.cos(t), 0, math.sin(t))); R.pipe([p + e * .05 + Y * .055, p + e * .064 + Y * h * .5, p + e * .05 + Y * (h - .065)], .0032, 'steel', n=5, bend=.06)
    R.lathe(p + Y * .066, Y, [(.020, 0), (.024, .02), (.018, .085), (.005, .11)], mat if lit else 'ceramic', WHITE if lit else (.4, .38, .33), 14, caps=(False, False)); R.pipe([p + V((-.066, h - .06, 0)), p + V((-.055, h + .06, 0)), p + V((.055, h + .06, 0)), p + V((.066, h - .06, 0))], .003, 'steel', n=6, bend=.05)
    if lit and mat == 'lamp': q = p + Y * .12; R.A['lamps'].append([*[round(v, 3) for v in R.M @ (q - X * .02)], *[round(v, 3) for v in R.M @ (q + X * .02)], .02, 0., 1., 0.])
def pendant(R, x, z, H, drop=.7, tint=(.10, .16, .13), lit=False, mat='lamp', r=.17):
    """a tin shade on its cord; most of them are out"""
    y = H - drop; R.cyl((x, y + .10, z), (x, H, z), .006, 'rubber', n=6); R.lathe((x, H, z), -Y, [(.05, 0), (.05, .012), (.02, .03)], 'steel', n=16); R.lathe((x, y, z), Y, [(r, 0), (r * .97, .012), (r * .55, .085), (.035, .11), (.035, .15), (0, .152)], 'paint', tint, 28, caps=(False, False)); R.lathe((x, y, z), Y, [(r * .985, .001), (r * .95, .010), (r * .53, .08), (0, .082)][::-1], 'paint', (.75, .74, .68), 28, caps=(False, False)); R.lathe((x, y + .075, z), -Y, [(.016, 0), (.034, .035), (.03, .062), (0, .075)], mat if lit else 'ceramic', WHITE if lit else (.45, .42, .35), 16, caps=(False, False))
    if lit and mat == 'lamp': R.A['lamps'].append([round(x - .02, 3), y, z, round(x + .02, 3), y, z, .03, 0., -1., 0.])
def plate(R, p, r=.12, tint=(.78, .76, .70), n=26): R.lathe(p, Y, [(r * .55, 0), (r * .6, .004), (r * .95, .018), (r, .020), (r * .93, .0165), (r * .58, .007), (0, .006)], 'ceramic', tint, n, caps=(True, False))
def cutlery(R, c, yaw=0., k='spoon'):
    with put(R, at(*c, yaw)):
        R.box((0, .003, -.02), (.012, .003, .13), 'steel', r=.001, seg=1)
        if k == 'spoon': R.lathe((0, .0015, .065), Y, [(.018, 0), (.021, .003), (.015, .0035), (0, .002)], 'steel', n=12, sx=1.)
        elif k == 'fork': R.box((0, .003, .055), (.022, .003, .024), 'steel', r=0); [R.box((x, .003, .082), (.003, .0025, .035), 'steel', r=0) for x in (-.009, -.003, .003, .009)]
        else: R.box((.002, .003, .085), (.016, .002, .10), 'steel', r=0)
def sticks(R, c, yaw=0.):
    with put(R, at(*c, yaw)): [R.box((x, .0035, 0), (.006, .005, .22), 'steel', r=.002, seg=1) for x in (-.007, .008)]
def tin(R, p, r=.04, h=.10, tint=(.5, .1, .05)): R.lathe(p, Y, [(r, 0), (r * 1.03, .003), (r, .008), (r, h - .008), (r * 1.03, h - .003), (r, h), (r * .92, h - .003), (0, h - .003)], 'steel', n=20, caps=(True, False)); R.lathe(p, Y, [(r + .0008, .012), (r + .0008, h - .012)], 'plastic', tint, 20, caps=(False, False))
def bed(R, x, z, w, l, tint=(.10, .13, .20), wood=WOODD, blanket=(.32, .08, .05), h=.42):
    """a cot along z, its head at the far end, the blanket as somebody threw it back"""
    for a in (-1, 1):
        for b in (-1, 1): R.box((x + a * (w / 2 - .03), (h + (.28 if b > 0 else .08)) / 2, z + b * (l / 2 - .03)), (.06, h + (.28 if b > 0 else .08), .06), 'plastic', wood, .006)
        R.box((x + a * (w / 2 - .03), h - .10, z), (.03, .14, l - .1), 'plastic', wood, .005)
    for b, hh in ((-1, .18), (1, .42)): R.box((x, h - .10 + hh / 2, z + b * (l / 2 - .03)), (w - .1, hh, .026), 'plastic', wood, .005)
    R.box((x, h - .02, z), (w - .06, .15, l - .08), 'cloth', (.62, .60, .54), .045, seg=3); R.box((x + .03, h + .10, z + l / 2 - .26), (w * .62, .10, .32), 'cloth', (.70, .68, .62), .045, Matrix.Rotation(.12, 3, 'Y'), 4); n, m = 26, 14; g = V((x * 2.3, 1.1, z))
    R.add([(x - (w / 2 + .012) + (w + .024) * j / m, (h + .094 + .030 * NZ.noise(V((j * .5, i * .32, 0)) + g) + .016 * NZ.noise(V((j * 1.1, i * .9, 3)) + g)) - (.27 * max(0, abs(j / m - .5) * 2 - .86) / .14), z - l / 2 + .05 + (l * .66 + .10 * math.sin(j * .5)) * i / n) for i in range(n + 1) for j in range(m + 1)], [[i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1] for i in range(n) for j in range(m)], 'cloth', blanket); R.block(x - w / 2, x + w / 2, z - l / 2, z + l / 2)
def coat(R, p, n, tint=(.24, .15, .07), l=.95, fur=(.55, .48, .36)):
    """a heavy coat on its hook, seen from the front towards n"""
    r, u, n = basis(n); p = V(p); rot = Matrix((n, Y, n.cross(Y))).transposed()
    with put(R, Matrix.Translation(p) @ rot.to_4x4()):
        limb(R, [(.09, .02, 0, .05, .06), (.10, -.05, 0, .085, .17), (.11, -.16, 0, .10, .22), (.11, -.45, 0, .105, .23), (.12, -l * .75, 0, .115, .26), (.12, -l, 0, .12, .28)], 'cloth', tint, ((-.40, .07), (-.62, .08), (-.85, .06))); R.lathe((.10, -.02, 0), Y, [(.10, -.04), (.125, 0), (.115, .05), (.07, .07), (.05, .03)], 'cloth', fur, 20, sx=1.)
        for q in (-1, 1): limb(R, [(.10, -.10, q * .20, .07, .06), (.11, -.30, q * .255, .068, .062), (.13, -.52, q * .27, .062, .058), (.14, -.70, q * .265, .058, .055)], 'cloth', tint, ((-.32, .06), (-.55, .05))); R.box((.226, -.60, q * .13), (.02, .16, .15), 'cloth', dim(tint, .8), .008)
        for i in range(5): R.lathe((.208 + .004 * i, -.14 - i * .15, 0), X, [(.011, -.01), (.012, .003), (0, .005)], 'steel', BRASS, 10, caps=(False, False))
def boots(R, x, z, yaw=0., tint=(.10, .07, .05), k=1.):
    for q in (-1, 1):
        with put(R, at(x, 0, z, yaw)): R.loft([ring((.05 * k * (1 - y * 3), y * k, q * .07 * k), a * k, b * k, 18, 2.6) for y, a, b in ((0, .125, .045), (.022, .128, .047), (.06, .115, .044), (.10, .085, .042), (.14, .060, .042), (.24, .058, .046), (.27, .062, .050))], 'rubber', dim(tint, 14)); R.lathe((.05 * k * (1 - .81), .265 * k, q * .07 * k), Y, [(.045 * k, .006), (0, -.06 * k)], 'rubber', BLACK, 14, caps=(False, False))
def spot(R, p, stand, what, text, n=None):
    """a place where something is found: p, where it lies; stand, where one stands to take it"""
    R.A.setdefault('spots', []).append(dict(p=[round(q, 3) for q in R.M @ V(p)], stand=[round(q, 2) for q in stand], what=what, text=list(text)))
def stars(R, P, u, w, n, count, seed=1, r=(.004, .012)):
    """stars on a dark sheet: P(a, b) -> place for a, b in 0..1; u, w: along it, n towards the eye"""
    g = random.Random(seed); vs, fs = [], []
    for _ in range(count): p = V(P(g.random(), g.random())); k = r[0] + (r[1] - r[0]) * g.random() ** 5; b = len(vs); vs += [p - u * k, p - w * k, p + u * k, p + w * k]; fs.append([b, b + 1, b + 2, b + 3])
    if u.cross(w).dot(n) < 0: fs = [f[::-1] for f in fs]
    R.add(vs, fs, 'glow', WHITE, None, smooth=False)
def begin(R, glow, gain):
    """the colour of the light that needs no power, and how strong the few lamps burn. The game shows lamps 2.3 times and red ones 5 times as bright as the photographs of room_kit._look, which are told so here"""
    R.A['tone'] = dict(glow=(*glow, 1.)); R.A['gain'] = gain
    if os.environ.get('LOOK'): R.A['tone'].update(lamp=(2.3, 2., 1.65, 1.), red=(5., .4, .2, 1.))
def check(R, name):
    """can one walk to every place where something lies? Says so before the long bake"""
    from room_spots import spots
    S = spots(name, dict(R.A)); ok = lambda x, z: min((math.hypot(x - a, z - c) for a, _, c in S), default=99)
    print('WALK', name, len(S), 'places, z to %.2f' % max(s[2] for s in S), [(s['what'], round(ok(*s['stand']), 2), round(math.dist(s['stand'], (s['p'][0], s['p'][2])), 2)) for s in R.A['spots']])
