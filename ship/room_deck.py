"""The passages of one deck, baked as one place and cut into its cells.   DECK=2 blender -b --factory-startup --python room_deck.py -- ../game/godot/models
DECK counts from the top (0 = 5th deck). LOOK=dir/name photographs instead. The plan is deck_plan.json (deck_plan.py)."""
import collections, heapq, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_more import *
import room_kit
D_ = int(os.environ.get('DECK', 2)); PL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'deck_plan%s.json' % PLAN), encoding='utf8')); DK = PL['decks'][D_]; C = PL['cell']; X0, Z0 = PL['x0'], PL['z0']; HW = DK['half']; MP = DK.get('map', (X0 - 1, Z0 - 1, 146.))
R = Room(40 + D_); A = R.A; G = random.Random(100 + D_); mid = lambda x, y: (X0 + (x + .5) * C, Z0 + (y + .5) * C)
A['gain'] = [6.0, 2.8, 3.6, 5.0, 7.0][D_]
# colour of the deck, lower wall, upper wall, ceiling, floor stuff, height
S_ = [dict(line=(.05, .17, .36), low=(.11, .13, .16), high=(.40, .43, .47), ceil=(.36, .38, .41), floor='rubber', ft=(1.5, 1.6, 1.7), H=2.62, fr=(.13, .16, .20)),
      dict(line=(.09, .30, .12), low=(.36, .25, .15), high=(.86, .81, .68), ceil=(.92, .88, .78), floor='floortile', ft=(1.9, 1.75, 1.5), H=2.60, fr=(.50, .47, .40)),
      dict(line=(.62, .20, .035), low=(.16, .17, .19), high=(.72, .72, .69), ceil=(.66, .66, .64), floor='rubber', ft=(1.3, 1.3, 1.3), H=2.85, fr=(.20, .21, .23)),
      dict(line=(.42, .07, .22), low=(.20, .21, .18), high=(.50, .50, .43), ceil=(.40, .40, .37), floor='stone', ft=(1., .98, .94), H=2.90, fr=(.26, .24, .17)),
      dict(line=(.10, .12, .45), low=(.10, .11, .15), high=(.27, .29, .35), ceil=(.22, .24, .28), floor='steel', ft=(.42, .43, .46), H=2.80, fr=(.12, .13, .17))][D_]; DD = bool(PLAN)
# the destroyer: narrow, painted like a submarine, the pipes at one's shoulder
if DD: S_ = {2: dict(line=(.05, .30, .29), low=(.10, .15, .15), high=(.62, .68, .60), ceil=(.50, .54, .49), floor='rubber', ft=(1.4, 1.5, 1.5), H=2.56, fr=(.15, .20, .19)), 3: dict(line=(.62, .40, .035), low=(.17, .16, .13), high=(.46, .48, .43), ceil=(.34, .36, .33), floor='steel', ft=(.40, .41, .42), H=2.56, fr=(.17, .17, .15))}.get(D_); A['gain'] = {1: 3.4, 2: 3.4, 3: 4.2}[D_]
if PLAN == '_ca': S_ = {1: dict(line=(.07, .19, .48), low=(.075, .10, .155), high=(.60, .59, .55), ceil=(.50, .51, .52), floor='rubber', ft=(1.0, 1.15, 1.45), H=2.62, fr=(.13, .16, .21)), 2: dict(line=(.62, .30, .04), low=(.055, .085, .15), high=(.56, .59, .60), ceil=(.45, .47, .49), floor='rubber', ft=(1.0, 1.15, 1.4), H=2.62, fr=(.13, .16, .21)), 3: dict(line=(.55, .075, .04), low=(.12, .13, .155), high=(.42, .44, .46), ceil=(.33, .35, .37), floor='steel', ft=(.42, .43, .45), H=2.62, fr=(.14, .17, .21))}[D_]
if PLAN == '_sn': S_ = {1: dict(line=(.24, .33, .10), low=(.10, .105, .085), high=(.46, .46, .39), ceil=(.36, .37, .33), floor='rubber', ft=(1.3, 1.25, 1.05), H=2.70, fr=(.12, .125, .11)), 2: dict(line=(.50, .07, .035), low=(.055, .06, .055), high=(.29, .30, .265), ceil=(.24, .25, .23), floor='rubber', ft=(1.1, 1.05, .95), H=2.70, fr=(.10, .105, .095)), 3: dict(line=(.60, .42, .05), low=(.085, .09, .08), high=(.34, .35, .31), ceil=(.27, .28, .26), floor='steel', ft=(.36, .37, .36), H=2.70, fr=(.12, .125, .11))}[D_]; A['gain'] = {1: 3.6, 2: 4.0, 3: 4.6}[D_]
if PLAN == '_cv': S_ = {1: dict(line=(.05, .34, .22), low=(.13, .115, .09), high=(.64, .60, .52), ceil=(.54, .52, .46), floor='rubber', ft=(1.4, 1.3, 1.1), H=2.70, fr=(.17, .16, .14)), 2: dict(line=(.04, .24, .50), low=(.08, .095, .12), high=(.52, .54, .55), ceil=(.43, .45, .46), floor='rubber', ft=(1.1, 1.15, 1.25), H=2.70, fr=(.13, .145, .16)), 3: dict(line=(.70, .36, .03), low=(.14, .13, .11), high=(.44, .44, .41), ceil=(.34, .35, .33), floor='steel', ft=(.42, .42, .41), H=2.70, fr=(.17, .165, .15))}[D_]; A['gain'] = {1: 3.4, 2: 3.7, 3: 4.3}[D_]
if PLAN == '_st': S_ = {1: dict(line=(.36, .16, .30), low=(.16, .12, .09), high=(.70, .66, .58), ceil=(.62, .60, .54), floor='rubber', ft=(1.6, 1.35, 1.1), H=2.80, fr=(.24, .21, .17)), 2: dict(line=(.03, .36, .38), low=(.10, .13, .14), high=(.72, .72, .68), ceil=(.62, .63, .61), floor='stone', ft=(1.05, 1.05, 1.0), H=2.90, fr=(.22, .23, .23)), 3: dict(line=(.72, .44, .03), low=(.12, .13, .14), high=(.50, .51, .50), ceil=(.38, .39, .39), floor='steel', ft=(.46, .46, .45), H=2.80, fr=(.18, .185, .19))}[D_]; A['gain'] = {1: 3.4, 2: 3.4, 3: 4.2}[D_]          # a harbour: light and clean, people live here
H, LINE, FR = S_['H'], S_['line'], S_['fr']; WOOD = (.30, .15, .06)
RECT = [tuple(q) for q in DK['rects']]; CELLS = sorted({(q[4], q[5]) for q in RECT}); CS = set(CELLS)
SPINE = lambda c: D_ == 2 and not DD and c[1] == 5 and c[0] >= 14
def link(c, k): d = dict(l=(-1, 0), r=(1, 0), u=(0, -1), d=(0, 1))[k]; n = (c[0] + d[0], c[1] + d[1]); return n if n in CS and joined(c, n) else None
def filled(x, z): return any(a < x < b and c < z < e for a, b, c, e, *_ in RECT)
def joined(a, b): (ax, az), (bx, bz) = mid(*a), mid(*b); u, v = (bx - ax) / 6, (bz - az) / 6; return all(filled((ax + bx) / 2 + u * q, (az + bz) / 2 + v * q) for q in (-.1, .1))
def owner(x, z): q = (int((x - X0) // C), int((z - Z0) // C)); return q if q in CS else min(CELLS, key=lambda c: (mid(*c)[0] - x) ** 2 + (mid(*c)[1] - z) ** 2)
def piece(c): R.piece = 'c_%d_%d' % c; A['pieces'][R.piece] = [round(q, 3) for q in (mid(*c)[0], 0, mid(*c)[1])]
OUT = dict(d=(0, 1), u=(0, -1), r=(1, 0), l=(-1, 0)); YW = dict(d=180, u=0, r=270, l=90)              # way out of the passage through the door; turn of a thing that hangs on that wall
DOORS = [dict(slug=r['slug'], p=r['door'], side=r['side'], dw=r['dw'], cell=tuple(r['cell'])) for r in PL['rooms'] if r['deck'] == D_]
if D_ == 2 and not DD: DOORS.append(dict(slug='wc', p=[-10.5, 12.], side='r', dw=1.0, cell=(17, 7), back=True))
for t in PL['tower'] if DD else []: DOORS.append(dict(slug=t['name'], p=t['at'], side=t['side'], dw=1.2, cell=tuple(t['cell'])))
for t in PL['tower'] if not DD else []: x, y = t['cell']; m = mid(x, y); s = t['kind'] == 'stairs'; DOORS.append(dict(slug=t['name'], p=[m[0], m[1] - 3 if s else m[1] + 3], side='d' if s else 'u', dw=1.2, cell=(x, 2 if s else 5)))
OPEN = [((-1.9, 0), 'r', 2.4, 2.58, 'bridge'), ((-38.1, 0), 'l', 2.4, 2.58, 'reactor'), ((-69.9, 0), 'r', 2.4, 2.58, 'reactor')] if D_ == 2 and not DD else []
REACH = HW + .65 if DD else 3.          # how far from the middle of the passage a door lies

def porch(x, z):
    """the recess before a door belongs to the cell of the door, also where it lies across two cells: a wall cut in two there would get no opening"""
    for d in DOORS:
        o = OUT[d['side']]; t = abs((x - d['p'][0]) * o[1]) + abs((z - d['p'][1]) * o[0]); l = (d['p'][0] - x) * o[0] + (d['p'][1] - z) * o[1]
        if t < d['dw'] / 2 + .34 and 0 < l < REACH - HW + .01: return d['cell']
# ------------------------------------------------------------------ floor and ceiling, wall lines
xs = sorted({q for r in RECT for q in r[:2]} | {X0 + i * C for i in range(PL.get('w', 24) + 1)}); zs = sorted({q for r in RECT for q in r[2:4]} | {Z0 + i * C for i in range(max(12, math.ceil(-2 * Z0 / C) + 1))}); FL = {}
for i, (a, b) in enumerate(zip(xs, xs[1:])):
    for j, (c, e) in enumerate(zip(zs, zs[1:])):
        if b - a > 1e-3 and e - c > 1e-3 and filled((a + b) / 2, (c + e) / 2): FL[i, j] = porch((a + b) / 2, (c + e) / 2) or owner((a + b) / 2, (c + e) / 2)
def merge(L):
    """rectangles of one cell, made as large as they go"""
    L = set(L); O = []
    while L:
        i, j = min(L); i1 = i
        while (i1 + 1, j) in L: i1 += 1
        j1 = j
        while all((k, j1 + 1) in L for k in range(i, i1 + 1)): j1 += 1
        [L.discard((k, m)) for k in range(i, i1 + 1) for m in range(j, j1 + 1)]; O.append((xs[i], xs[i1 + 1], zs[j], zs[j1 + 1]))
    return O
by = collections.defaultdict(list); [by[c].append(k) for k, c in FL.items()]
for c, L in by.items():
    piece(c)
    for a, b, d, e in merge(L): R.deck(a, b, d, e, 0, S_['floor'], tint=S_['ft'], cut=99); R.deck(a, b, d, e, H, 'panel', up=False, tint=S_['ceil'], cut=99); R.floor(a, b, d, e)
# the passages are long: what repeats is drawn with as few faces as its outline needs, relief and wear are in the materials
def pane(A, d, n, s0, s1, y0, y1, mat, tint, t=.024, e=.012):
    """a panel in front of the wall: its face and four slanted edges, no back"""
    o = [A + d * x + Y * y for x, y in ((s0, y0), (s1, y0), (s1, y1), (s0, y1))]; i = [A + d * x + Y * y + n * t for x, y in ((s0 + e, y0 + e), (s1 - e, y0 + e), (s1 - e, y1 - e), (s0 + e, y1 - e))]; R.add(o + i, [[4, 5, 6, 7]] + [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)], mat, tint, smooth=False)
def lining(a, b, bands, w=1.5):
    A, d, n, L, _ = frame(a, b); k = max(1, round(L / w)); p = L / k; R.wall(a, b, 0, H, 'rubber', BLACK, cut=99)
    for i in range(k):
        for y0, y1, tint, mat in bands: f = RN.uniform(.93, 1.05); pane(A, d, n, i * p + .005, (i + 1) * p - .005, y0, y1, mat, tuple(q * f for q in tint))
def strip_(a, b, y, h, tint, mat='paint', t=.030): A, d, n, L, _ = frame(a, b); pane(A, d, n, 0, L, y - h / 2, y + h / 2, mat, tint, t, .008)
def stud(p, n, r=.011, h=.008): p, n = V(p), V(n).normalized(); R.lathe(p, n, [(r, 0), (r, h)], 'steel', n=6, caps=(False, True))
def hat(a, b, n, tint, w=.20, d=.15, bolts=()):
    """a frame of the hull from a to b that stands out along n"""
    a, b, n = V(a), V(b), V(n); u = (b - a).normalized(); t = u.cross(n); q = [(-w / 2, 0), (-w / 2, .02), (-w * .30, .03), (-w * .30, d - .025), (-w * .22, d), (w * .22, d), (w * .30, d - .025), (w * .30, .03), (w / 2, .02), (w / 2, 0)]; P = [p + t * x + n * y for p in (a, b) for x, y in q]; k = len(q)
    c = (P[4] + P[5 + k]) / 2 - P[4]; f = [[i, i + 1, k + i + 1, k + i] for i in range(k - 1)]; m = (P[k + 4] - P[4]).cross(P[5] - P[4]); f = f if m.dot(n) < 0 else [g[::-1] for g in f]; R.add(P, f, 'paint', tint, smooth=False); L = (b - a).length; [stud(a + u * L * g + t * e * w * .13 + n * d, n) for g in bolts for e in (-1, 1)]
def valve(R, p, n, r, tint, stem=.12):
    p, n = V(p), V(n); R.lathe(p, n, [(.032, -.02), (.032, .03), (.018, .036), (.014, stem + .012)], 'steel', n=8); c = p + n * stem; u, w = X, Y; k = 14; Q = []
    for i in range(k): t = i * 2 * pi / k; e = u * math.cos(t) + w * math.sin(t); Q += [c + e * (r + .009), c + e * r + n * .009, c + e * (r - .009), c + e * r - n * .009]
    R.add(Q, [[i * 4 + j, (i + 1) % k * 4 + j, (i + 1) % k * 4 + (j + 1) % 4, i * 4 + (j + 1) % 4] for i in range(k) for j in range(4)], 'paint', tint); [R.box(c, (2 * r - .01, .014, .008), 'paint', tint, 0, Matrix.Rotation(math.radians(q), 3, 'Z')) for q in (15, 75, 135)]
def jbox(R, p, n, w, h, d, tint):
    p, n = V(p), V(n); R.box(p + n * d / 2, (w, h, d), 'paint', tint, .010); R.box(p + n * (d + .004), (w - .03, h - .03, .010), 'paint', tint, 0); [stud(p + n * (d + .009) + X * x * (w / 2 - .03) + Y * y * (h / 2 - .03), n, .008, .004) for x in (-1, 1) for y in (-1, 1)]
    [R.box(p + n * (d + .012) + X * (i - 1) * .045 + Y * h * .28, (.018, .018, .008), ('glow', 'red', 'glow')[i], r=0) for i in range(3)]; R.box(p + n * (d + .018) - Y * h * .12, (.018, .07, .024), 'plastic', BLACK, .004); return [p + n * d * .5 + X * (i - 1) * .055 - Y * h / 2 for i in range(3)]
SEG = []                                                 # (a, b, inward normal, cell): a wall line, cut at the cells
def run_(L, key, make):
    L.sort()
    while L:
        s = L.pop(0); a, b, k = s
        while L and L[0][2] == k and abs(L[0][0] - b) < 1e-6: b = L.pop(0)[1]
        SEG.append(make(a, b) + (k,))
for j in range(len(zs)):
    for sg in (1, -1):                                  # floor on the +z side, on the -z side
        L = [(xs[i], xs[i + 1], FL[i, jj]) for i in range(len(xs) - 1) for jj in [j if sg > 0 else j - 1] if (i, jj) in FL and (i, j - 1 if sg > 0 else j) not in FL]
        run_(L, None, lambda a, b, z=zs[j], sg=sg: (((a, z), (b, z)) if sg > 0 else ((b, z), (a, z)), (0, sg)))
for i in range(len(xs)):
    for sg in (1, -1):
        L = [(zs[j], zs[j + 1], FL[ii, j]) for j in range(len(zs) - 1) for ii in [i if sg > 0 else i - 1] if (ii, j) in FL and (i - 1 if sg > 0 else i, j) not in FL]
        run_(L, None, lambda a, b, x=xs[i], sg=sg: (((x, b), (x, a)) if sg > 0 else ((x, a), (x, b)), (sg, 0)))
def hole_of(a, b, n):
    """the door or the way out in this piece of wall: (from, to, high) along it"""
    m = V(((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2)); L = math.hypot(b[0] - a[0], b[1] - a[1])
    for d in DOORS:
        o = OUT[d['side']]
        if o == (-n[0], -n[1]):
            q = (d['p'][0] - o[0] * .5, d['p'][1] - o[1] * .5)
            if abs((q[0] - a[0]) * n[0] + (q[1] - a[1]) * n[1]) < .02: u = ((q[0] - a[0]) * (b[0] - a[0]) + (q[1] - a[1]) * (b[1] - a[1])) / L; 
            else: continue
            if 0 < u < L: return u - d['dw'] / 2, u + d['dw'] / 2, 2.1, d
    for p, s, w, h, nm in OPEN:
        o = OUT[s]
        if o == (-n[0], -n[1]) and abs((p[0] - a[0]) * n[0] + (p[1] - a[1]) * n[1]) < .02: u = ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L; return u - w / 2, u + w / 2, h, nm
    return None

# ------------------------------------------------------------------ things that hang or stand on a wall; x along it, z out of it
def obj_locker(w=1.2, n=2):
    t = tuple(q * 1.15 for q in S_['low']); R.box((0, .96, .15), (n * .46, 1.86, .28), 'paint', t, .010); R.box((0, .025, .14), (n * .46 - .04, .05, .24), 'rubber', BLACK, 0)
    for i in range(n):
        x = (i - (n - 1) / 2) * .46; R.box((x, .97, .296), (.44, 1.80, .014), 'paint', t, .006); R.box((x + .15, 1.02, .310), (.02, .14, .022), 'steel', r=.004); R.box((x, 1.62, .305), (.17, .055, .003), 'plastic', CREAM, 0)
        [R.box((x, y, .3045), (.24, .010, .003), 'rubber', BLACK, 0) for y in (1.76, 1.73, 1.70, .24, .21)]
    if G.random() < .6: toolbox(R, (G.uniform(-.2, .2), 1.89, .15), G.uniform(-20, 20), G.choice((RED, YEL, NAVY)))
    return n * .46 + .06, .32
def obj_fire(): extinguisher(R, (.0, .55, 0), (0, 0, 1)); R.sign('hydrant', (0, 1.55, 0), (0, 0, 1)); return .4, 0
def obj_hose():
    R.box((0, 1.05, .10), (.72, .80, .20), 'paint', RED, .010); R.box((0, 1.05, .201), (.60, .68, .006), 'plastic', (.10, .03, .03), .002); [R.lathe((0, 1.05, .195 + i * .004), (0, 0, 1), [(g - .024, 0), (g - .012, .020), (g + .012, .020), (g + .024, 0)], 'cloth', (.62, .55, .40), 26, caps=(False, False)) for i, g in enumerate((.10, .15, .20, .25))]; R.lathe((0, 1.05, .20), (0, 0, 1), [(.06, 0), (.06, .02), (.02, .022), (.02, .04)], 'steel', n=18); R.box((.33, 1.05, .215), (.02, .12, .02), 'steel', r=.004); R.sign('hydrant', (0, 1.62, 0), (0, 0, 1)); return .8, .22
def obj_boxes():
    for x, w, h, y, t in ((-.24, .34, .46, 1.42, GREY), (.18, .26, .34, 1.36, FR)):
        for g in jbox(R, (x, y, 0), (0, 0, 1), w, h, .12, tuple(q * 1.6 for q in t)): R.pipe([g, g - Y * .12, (g.x, .18, .03)], .010, 'rubber', (1.4, 1.4, 1.4), n=7, bend=.03, k=2)
        R.pipe([(x, y + h / 2, .06), (x, H - .02, .06)], .018, 'steel', n=10)
    if G.random() < .7: R.sign('panelhv', (0, 1.86, 0), (0, 0, 1), w=.46)
    return .85, .15
def obj_pipes():
    T = G.sample([(.10, .30, .17), RED, (.45, .30, .08), (.10, .20, .42), GREY], 3)
    for i, t in enumerate(T):
        x = (i - 1) * .19; r = (.045, .032, .055)[i]; R.pipe([(x, 0, .10), (x, H, .10)], r, 'paint', t, n=12, caps=False); [R.lathe((x, y, .10), Y, [(r, 0), (r + .012, .001), (r + .012, .035), (r, .036)], 'steel', n=12, caps=(False, False)) for y in (.02, .82, 1.9)]; [R.box((x, y + .018, .03), (.03, .03, .10), 'steel', r=0) for y in (.82, 1.9)]
    y = G.uniform(1.0, 1.3); valve(R, (-.19, y, .14), (0, 0, 1), .085, RED); gauge(R, (.0, y + .32, .132), (0, 0, 1), .05); valve(R, (.19, y + .15, .15), (0, 0, 1), .07, YEL); return .65, .26
def obj_bench():
    R.box((0, .45, .19), (1.25, .05, .34), 'plastic' if D_ != 1 else 'paint', (.10, .11, .12) if D_ != 1 else WOOD, .014); R.box((0, .485, .19), (1.21, .035, .31), 'cloth', LINE, .012); R.box((0, .80, .03), (1.21, .34, .045), 'cloth', LINE, .014)
    for x in (-.48, .48): R.box((x, .25, .10), (.04, .42, .04), 'steel', r=.004); R.box((x, .40, .20), (.04, .035, .30), 'steel', r=.004)
    k = G.random()
    if k < .35: folded(R, (G.uniform(-.4, .4), .503, .18), G.uniform(-12, 12), G.choice(((.45, .40, .30), (.16, .22, .30), (.40, .12, .08))))
    elif k < .6: mug(R, (G.uniform(-.4, .4), .503, .22))
    return 1.35, .38
def obj_board():
    R.box((0, 1.52, .015), (1.02, .72, .03), 'steel', r=.004); R.box((0, 1.52, .032), (.96, .66, .006), 'cloth', (.42, .27, .14), 0); names = G.sample(['note1', 'note2', 'note3', 'quiet', 'hold', 'muster', 'wash'], 4)
    for i, q in enumerate(names):
        w = {'wash': .22}.get(q, .15 if q.startswith('note') else .34); p = (((-.27, .24)[i % 2]) + G.uniform(-.05, .05), 1.52 + (.16, -.15)[i // 2] + G.uniform(-.03, .03), .036)
        if not q.startswith('note'): R.box((p[0], p[1], .0355), (w + .02, w * SIGNS[q][5] / SIGNS[q][4] + .02, .001), 'cloth', CREAM, 0)
        R.sign(q, (p[0], p[1], .0365), (0, 0, 1), w=w, turn=G.uniform(-5, 5)); R.lathe((p[0], p[1] + w * SIGNS[q][5] / SIGNS[q][4] * .42, .037), (0, 0, 1), [(.007, 0), (.006, .008), (0, .010)], 'plastic', G.choice((RED, YEL, TEAL)), 8, caps=(False, False))
    return 1.1, 0
def obj_vent():
    R.box((0, 2.02, .012), (.70, .34, .024), 'paint', FR, .005); R.box((0, 2.02, .0245), (.62, .26, .002), 'rubber', BLACK, 0)
    for i in range(7): R.box((0, 1.92 + i * .034, .028), (.62, .020, .004), 'steel', (.7, .7, .7), 0, Matrix.Rotation(.6, 3, 'X'))
    q = R.M @ V((0, 2.0, .05)); A['vents'].append([round(e, 3) for e in q]); return .75, 0
def obj_phone():
    R.box((0, 1.42, .04), (.19, .28, .08), 'plastic', (.62, .60, .54), .014); R.box((-.05, 1.43, .092), (.045, .21, .04), 'plastic', BLACK, .014); [R.box((.02 + i * .027, 1.36 + j * .028, .082), (.018, .018, .006), 'plastic', IVORY, .002) for i in range(3) for j in range(3)]; R.box((.045, 1.50, .082), (.075, .030, .004), 'glow', r=0); R.pipe([(-.05, 1.33, .09), (-.05, 1.18, .07), (.0, 1.12, .05), (.03, 1.29, .05)], .006, 'rubber', (1.6, 1.6, 1.6), n=6, bend=.05, k=2); return .3, 0
def obj_screen(): R.screen((0, 1.58, .055), (0, 0, 1), .86, .48, G.choice(('sys', 'log', 'tac', 'pwr'))); R.box((0, 1.58, .022), (.20, .20, .044), 'steel', r=.004); return .95, 0
def obj_crates():
    s = (.80, .46, .42); crate(R, (0, 0, .25), s, G.choice((OLIVE, (.22, .24, .28), (.34, .20, .10))), G.uniform(-2, 2))
    if G.random() < .6: crate(R, (G.uniform(-.06, .06), .46, .24), (.62, .36, .38), G.choice((OLIVE, (.30, .28, .20), NAVY)), G.uniform(-4, 4))
    return .9, .50
def obj_bottles():
    n = 3; [bottle(R, ((i - 1) * .27, .05, .15), .11, 1.30, t) for i, t in enumerate(G.sample([TEAL, GREY, (.40, .10, .06), (.10, .24, .12)], n))]; R.box((0, .025, .15), (.86, .05, .30), 'steel', r=.005)
    for y in (.42, 1.02): R.box((0, y, .285), (.86, .035, .012), 'steel', r=.003); [R.box((x, y, .15), (.012, .035, .28), 'steel', r=.002) for x in (-.425, .425)]
    return .95, .32
def obj_plant():
    R.box((0, .22, .19), (.84, .42, .32), 'paint', WOOD, .010); R.box((0, .435, .19), (.78, .01, .26), 'cloth', (.09, .06, .04), 0); g = G.random() * 6
    for i in range(34):
        x, z = G.uniform(-.36, .36), G.uniform(.09, .29); a = G.uniform(0, 6.3); h = G.uniform(.18, .52); o = V((math.cos(a) * h * .5, h, math.sin(a) * h * .22 + .03)); s = V((-math.sin(a), 0, math.cos(a))) * G.uniform(.022, .045); p = V((x, .44, z)); m = p + o * .55 + Y * h * .16; t = tuple(q * G.uniform(.7, 1.3) for q in (.10, .26, .08)); R.add([p, m - s, p + o, m + s], [[0, 1, 2, 3]], 'plastic', t, smooth=False)
    return .9, .38
def obj_picture():
    R.box((0, 1.58, .018), (.78, .56, .034), 'paint', WOOD, .008); R.box((0, 1.58, .036), (.70, .48, .003), 'cloth', CREAM, 0); g = G.random(); c = [((.03, .05, .13), (.62, .30, .10)), ((.10, .22, .34), (.12, .26, .12)), ((.04, .04, .07), (.50, .46, .36))][G.randrange(3)]; R.box((0, 1.58, .038), (.54, .34, .002), 'cloth', c[0], 0); R.lathe((G.uniform(-.12, .12), 1.58 + G.uniform(-.03, .04), .039), (0, 0, 1), [(G.uniform(.05, .12), 0), (0, .0006)], 'cloth', c[1], 28, caps=(False, False)); R.box((0, 1.24, .004), (.16, .035, .006), 'steel', r=.001); return .85, 0
def obj_rack():
    R.box((0, 1.0, .15), (.62, 1.92, .29), 'paint', DARK, .008)
    for i in range(9):
        y = .16 + i * .20; R.box((0, y, .298), (.56, .175, .010), 'plastic', (.05, .055, .062), .003); [R.box((-.22 + k * .035, y + .04, .305), (.010, .010, .004), G.choice(('glow', 'glow', 'red')), r=0) for k in range(G.randrange(1, 5))]; [R.box((q * .262, y, .306), (.012, .10, .02), 'steel', r=0) for q in (-1, 1)]
    return .68, .32
def obj_masks():
    R.box((0, 1.42, .10), (.52, .52, .20), 'paint', (.10, .32, .20), .010); R.box((0, 1.42, .203), (.42, .42, .006), 'plastic', (.03, .06, .05), .002); [R.lathe((x, 1.42 + y, .19), (0, 0, 1), [(.055, 0), (.05, .02), (.02, .035)], 'rubber', (1.8, 1.8, 1.8), 14) for x in (-.10, .10) for y in (-.09, .10)]; R.box((.22, 1.42, .215), (.02, .10, .02), 'steel', r=.004); R.sign('muster', (0, 1.80, 0), (0, 0, 1), w=.40); return .6, .22
def obj_deck(): R.sign('num%d' % D_, (0, 1.62, 0), (0, 0, 1), w=.62); return .7, 0
KIT = [dict(rack=3, screen=3, boxes=3, vent=2, phone=2, fire=2, pipes=1, bench=1, picture=1, locker=2, board=1, masks=1),
       dict(plant=3, bench=3, picture=4, board=3, fire=2, phone=2, vent=2, locker=2, hose=1, masks=1),
       dict(rack=2, screen=3, boxes=2, vent=2, phone=2, fire=2, locker=2, bench=2, board=1, hose=1, masks=2, pipes=1),
       dict(crates=4, bottles=3, pipes=3, boxes=3, hose=2, fire=2, locker=2, board=1, vent=1, phone=1, masks=1, screen=1),
       dict(pipes=4, crates=3, bottles=2, boxes=3, hose=2, vent=2, fire=2, masks=2, rack=1, phone=1, locker=1)][D_]
BIG = {'locker', 'bench', 'crates', 'bottles', 'plant', 'rack'}; recent = collections.deque(maxlen=5)

# ------------------------------------------------------------------ where two passages cross: which way to what
def ways():
    E = collections.defaultdict(dict)
    for c in CELLS:
        for k in 'rd':
            n = link(c, k)
            if n: E[c][n] = E[n][c] = 1.
    for d in DOORS:
        if not d.get('back'): E[d['cell']][d['slug']] = .5
    if D_ == 2 and not DD: E[(19, 5)]['bridge'] = .5; E[(14, 5)]['reactor'] = .5; E[(7, 5)]['reactor'] = .5
    return E
WAY = ways()
def beyond(c, n):
    """rooms nearest by that way, and nearer that way than by any other"""
    def dist(a, cut=None):
        D = {a: 0.}; Q = [(0., str(a), a)]
        while Q:
            l, _, m = heapq.heappop(Q)
            if l > D[m]: continue
            for o, w in WAY[m].items():
                if o != cut and l + w < D.get(o, 1e9): D[o] = l + w; heapq.heappush(Q, (l + w, str(o), o))
        return D
    a = dist(n, c); L = []
    for m, l in a.items():
        if isinstance(m, str) and all(l <= dist(o, c).get(m, 1e9) for o in [q for q in WAY[c] if not isinstance(q, str) and q != n]): L.append((l, m))
    return [m for _, m in sorted(L)]
NAME = lambda s: 'r_stairs' if s.startswith('stairs') else 'r_lift' if s.startswith('lift') else 'r_' + s
def overhead(c, k, L):
    """a board across the passage, read from the crossing"""
    mx, mz = mid(*c); o = OUT[k]; hw = 1.62 if SPINE(c) and k in 'lr' else HW; p = (mx + o[0] * (hw + .22), mz + o[1] * (hw + .22)); L = L[:4]; rows = [L[:2], L[2:4]] if len(L) > 2 else [L]; w = max(sum(SIGNS[NAME(s)][4] for s in r) + .09 * (len(r) - 1) for r in rows) + .36; w = min(max(w, 1.0), hw * 2 - .3); h = .17 * len(rows) + .05; y = H - .18 - h / 2
    with put(R, at(p[0], 0, p[1], YW[k])):
        R.box((0, y, 0), (w, h, .05), 'paint', (.035, .038, .042), .008); R.box((0, y - h / 2 + .012, .0262), (w - .02, .016, .002), 'paint', LINE, 0); [R.cyl((x, y + h / 2 - .01, 0), (x, H, 0), .010, 'steel', n=8) for x in (-w * .38, w * .38)]
        R.sign('a_u', (-w / 2 + .11, y + .005, .026), (0, 0, 1))
        for i, r in enumerate(rows):
            gap = .09; tot = sum(SIGNS[NAME(s)][4] for s in r) + gap * (len(r) - 1); k_ = min(1., (w - .28) / tot); x = -w / 2 + .21
            for s in r: q = SIGNS[NAME(s)][4] * k_; R.sign(NAME(s), (x + q / 2, y + h / 2 - .10 - i * .17, .026), (0, 0, 1), w=q); x += q + gap * k_; s != r[-1] and R.box((x - gap * k_ * .55, y + h / 2 - .10 - i * .17, .0262), (.008, .075, .001), 'paint', LINE, 0)
        R.sign('deck%d' % D_, (0, y, -.0262), (0, 0, -1), w=min(w * .9, 1.3))

# ------------------------------------------------------------------ walls
def passed(yaw, p):
    """where the pipes and the cables of the main way go through the beam over the great doors: a collar round each"""
    k = round(math.sin(math.radians(yaw)))               # the way runs along x: which side is which, seen from here
    for off, r, t in ((-1.12, .050, FR), (-.98, .030, FR), (1.02, .040, FR)): R.lathe((-off * k, H - .12 - r, .158), (0, 0, 1), [(r + .034, 0), (r + .034, .010), (r + .004, .024), (r - .004, .024)], 'paint', tuple(min(.8, q * 1.7) for q in FR), n=20, caps=(False, False))
    R.box((-.72 * k, H - .15, .166), (.36, .13, .020), 'rubber', (1.4, 1.4, 1.4), .006)
mapped = set(); BUSY = collections.defaultdict(list)
def bay(a, b, n, c):
    piece(c); L = math.hypot(b[0] - a[0], b[1] - a[1]); hole = hole_of(a, b, n); holes = [(hole[0], hole[1], 0, hole[2])] if hole else []; d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); spine = SPINE(c)
    if L < .35 or hole and not isinstance(hole[3], str):  # a corner, or the end of a recess
        R.wall(a, b, 0, H, 'paint', FR if hole or L < .35 else S_['low'], holes, cut=99)
        if not hole: return
    elif hole: R.wall(a, b, 0, H, 'paint', FR, holes, cut=99)
    else:
        bands = [(.12, 1.00, S_['low'], 'paint'), (1.12, H - .22, S_['high'], 'walltile' if D_ == 1 else 'paint')]; lining(a, b, bands); strip_(a, b, 1.06, .10, LINE); strip_(a, b, .06, .12, WHITE, 'steel'); strip_(a, b, H - .11, .20, FR)
    yaw = math.degrees(math.atan2(n[0], n[1])); P = lambda u: (a[0] + d[0] * u, a[1] + d[1] * u)
    if hole and not isinstance(hole[3], str):            # the frame of a door, its outer leaf, name and number
        D = hole[3]; u = (hole[0] + hole[1]) / 2; w = D['dw']; p = P(u); s = D['slug']
        with put(R, at(p[0], 0, p[1], yaw)):
            for q in (-1, 1): R.box((q * (w / 2 + .10), 1.09, .02), (.20, 2.30, .05), 'paint', LINE, .010); R.box((q * (w / 2 + .012), 1.05, -.16), (.03, 2.10, .30), 'steel', r=.004); [bolt(R, (q * (w / 2 + .13), y, .045), (0, 0, 1), .011) for y in (.2, .8, 1.4, 2.0)]
            R.box((0, 2.19, .02), (w + .02, .18, .05), 'paint', LINE, .010); R.box((0, 2.112, -.16), (w, .03, .30), 'steel', r=.003); R.box((0, -.008, -.16), (w + .02, .03, .42), 'steel', r=.003)
            z = SIGNS[NAME(s)][4]; e = 0 if s.startswith(('stairs', 'lift')) else .20; k_ = min(1, (w + .5) / (z + e + .1)); R.box((0, 2.42, .022), ((z + e) * k_ + .10, .20, .04), 'paint', (.035, .038, .042), .006); R.sign(NAME(s), (e * k_ / 2, 2.42, .0425), (0, 0, 1), w=z * k_)
            if e: R.sign('no_' + s, (-(z * k_) / 2 - .005, 2.42, .0425), (0, 0, 1), w=.24 * k_)
            R.box((w / 2 + .10, 1.20, .055), (.10, .17, .022), 'plastic', BLACK, .005); R.box((w / 2 + .10, 1.24, .067), (.045, .022, .004), 'glow', r=0); R.lamp((-w * .36, 2.092, -.10), (w * .36, 2.092, -.10), (0, -1, 0), .035, frame=False, on=False)
        q = 'door_%s%s' % (s, '_b' if D.get('back') else ''); R.piece = q; o = OUT[D['side']]; c0 = (p[0] + o[0] * .085, p[1] + o[1] * .085); A['pieces'][q] = [round(c0[0], 4), 0, round(c0[1], 4)]
        with put(R, at(c0[0], 0, c0[1], yaw)):
            t = tuple(min(1, x * 1.05) for x in S_['high']); R.box((0, 1.045, 0), (w + .06, 2.09, .045), 'paint', t, .008)
            for x in (-1, 1): R.box((x * w * .30, 1.05, .0235), (.03, 1.96, .006), 'paint', tuple(v * .6 for v in t), .002)
            R.box((0, .17, .0245), (w - .04, .26, .004), 'steel', r=.001); R.box((0, 1.02, .0245), (w + .05, .10, .003), 'paint', LINE, 0); R.box((w * .40, 1.08, .034), (.045, .24, .024), 'steel', r=.006); R.box((0, 1.52, .0245), (w * .36, .46, .006), 'steel', r=.002); R.box((0, 1.52, .0265), (w * .36 - .05, .41, .006), 'plastic', (.04, .055, .07), .002)
        A.setdefault('doors', []).append(dict(slug=s, piece=q, p=D['p'], side=D['side'], w=w, cell=list(c), back=bool(D.get('back')))); piece(c); return
    if hole:                                              # the way into the bridge or the reactor hall
        u = (hole[0] + hole[1]) / 2; p = P(u)
        with put(R, at(p[0], 0, p[1], yaw)):
            for q in (-1, 1): R.box((q * 1.28, 1.36, -.10), (.18, 2.72, .52), 'paint', FR, .012); R.box((q * 1.20, 1.28, .10), (.05, 2.5, .10), 'paint', LINE, .006); [bolt(R, (q * 1.29, y, .162), (0, 0, 1), .013) for y in (.2, .9, 1.6, 2.3)]
            R.box((0, (2.57 + H) / 2, -.10), (2.74, H - 2.57, .52), 'paint', FR, .006); passed(yaw, p); R.box((0, 2.58, .10), (2.4, .05, .10), 'paint', LINE, .006); s = NAME(hole[3]); R.box((0, 2.68, .172), (SIGNS[s][4] * 1.15 + .12, .19, .012), 'paint', (.035, .038, .042), .004); R.sign(s, (0, 2.68, .179), (0, 0, 1), w=SIGNS[s][4] * 1.15); R.box((0, -.01, -.1), (2.4, .03, .56), 'steel', r=.003)
        return
    if L > 2.0: q0, q1 = P(.25), P(L - .25); R.lamp((q0[0] + n[0] * .02, .155, q0[1] + n[1] * .02), (q1[0] + n[0] * .02, .155, q1[1] + n[1] * .02), (n[0], 0, n[1]), .016, 'red', False, on=False)
    rec = [e for e in SEG if e[2] == c and False]; u = .30
    if L < 1.0: return
    # a map where passages cross, then this and that
    if (len([1 for k in 'lrud' if link(c, k)]) > 2 or DD and any(d['cell'] == c and d['slug'].startswith('stairs') for d in DOORS)) and c not in mapped and L > 1.7:
        mapped.add(c); p = P(L / 2)
        with put(R, at(p[0], 0, p[1], yaw)):
            R.box((0, 1.56, .040), (1.42, .76, .05), 'steel', r=.008); R.sign('map%d' % D_, (0, 1.56, .066), (0, 0, 1), w=1.36); s = (1.36 - 1.36 * .04) / MP[2]; hh = 1.36 * .52; m = mid(*c); x = -.68 + 1.36 * .02 + (m[0] - MP[0]) * s; y = 1.56 + hh / 2 - hh * .115 - (m[1] - MP[1]) * s; R.lathe((x, y, .068), (0, 0, 1), [(.012, 0), (.009, .004), (0, .005)], 'red', n=12, caps=(False, False)); R.sign('here', (x, y + .033, .0675), (0, 0, 1), w=.11)
            R.lamp((-.6, 1.985, .10), (.6, 1.985, .10), (0, -.9, -.4), .03, on=False)
        BUSY[c].append((p, .8)); return
    while u < L - .4:
        left = L - .25 - u; pool = [k for k in KIT if k not in recent for _ in range(KIT[k])]; G.shuffle(pool)
        if G.random() < .15: u += G.uniform(.4, 1.0); continue
        for k in pool:
            need = dict(locker=.98, fire=.4, hose=.8, boxes=.85, pipes=.65, bench=1.35, board=1.1, vent=.75, phone=.3, screen=.95, crates=.95, bottles=.95, plant=.92, picture=.85, rack=.68, masks=.6)[k]
            if need > left: continue
            p = P(u + need / 2); q = (p[0] + n[0] * .4, p[1] + n[1] * .4)
            if any(math.hypot(q[0] - e[0][0], q[1] - e[0][1]) < e[1] + need / 2 for e in KEEP): u += .3; break
            if k in BIG and (HW < 1.4 and k in ('crates',) and False or any(math.hypot(q[0] - e[0][0], q[1] - e[0][1]) < 1.9 and e[1] > 0 for e in BUSY[c])): continue
            with put(R, at(p[0] + n[0] * .024, 0, p[1] + n[1] * .024, yaw)): w, dp = globals()['obj_' + k]()
            if dp > .2: xx = sorted((p[0] - d[0] * w / 2, p[0] + d[0] * w / 2, p[0] - d[0] * w / 2 + n[0] * dp, p[0] + d[0] * w / 2 + n[0] * dp)); zz = sorted((p[1] - d[1] * w / 2, p[1] + d[1] * w / 2, p[1] - d[1] * w / 2 + n[1] * dp, p[1] + d[1] * w / 2 + n[1] * dp)); R.block(xx[0], xx[-1], zz[0], zz[-1])
            BUSY[c].append((q, 1 if k in BIG else 0)); recent.append(k); u += need + G.uniform(.12, .55); break
        else: u += .4
# frames of the hull across the passage, and where nothing may stand: in front of doors and frames
KEEP = [((d['p'][0] - OUT[d['side']][0] * (1.6 if not DD else HW - .1), d['p'][1] - OUT[d['side']][1] * (1.6 if not DD else HW - .1)), .75 if not DD else .7) for d in DOORS]; FRAMES = []
for c in CELLS:
    mx, mz = mid(*c)
    for k in 'rd':
        if link(c, k): FRAMES.append((c, k, (mx + 3, mz) if k == 'r' else (mx, mz + 3)))
    ln = {k for k in 'lrud' if link(c, k)}
    if ln in ({'l', 'r'}, {'u', 'd'}): FRAMES.append((c, 'r' if 'l' in ln else 'd', (mx, mz)))
FRAMES = [f for f in FRAMES if not any(math.hypot(f[2][0] - d['p'][0], f[2][1] - d['p'][1]) < 3.6 and abs((f[2][0] - d['p'][0]) if d['side'] in 'ud' else (f[2][1] - d['p'][1])) < d['dw'] / 2 + .55 for d in DOORS)]
KEEP += [(f[2] if False else (f[2][0], f[2][1] + s * (1.62 if SPINE(f[0]) else HW) if f[1] == 'r' else f[2][1]) if f[1] == 'r' else (f[2][0] + s * HW, f[2][1]), .14) for f in FRAMES for s in (-1, 1)]
for (a, b), n, c in sorted(SEG, key=lambda s: str(s)): bay(a, b, n, c)
CORN = collections.Counter()
for i, x in enumerate(xs):                               # guards on the corners that stand out into the passage
    for j, z in enumerate(zs):
        q = [(i - 1, j - 1) in FL, (i, j - 1) in FL, (i - 1, j) in FL, (i, j) in FL]
        if sum(q) != 3: continue
        k = q.index(False); sx, sz = (1, -1)[k % 2], (1, -1)[k // 2]; piece(owner(x + sx * .05, z + sz * .05)); w = .055; e = .034          # the hull lies on the other side of (sx, sz)
        P = [(x - sx * w, z + sz * e), (x + sx * e * .5, z + sz * e), (x + sx * e, z + sz * e * .5), (x + sx * e, z - sz * w)]; f = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6]]; R.add([(a, y, b) for y in (0, H) for a, b in P], f if sx * sz > 0 else [t[::-1] for t in f], 'paint', tuple(min(.8, q * 1.6) for q in FR) if D_ != 1 else FR, smooth=False)
for c, k, p in FRAMES:
    piece(c); hw = 1.62 if SPINE(c) and k == 'r' else HW
    for s in (-1, 1): x, z = p[0] + (0 if k == 'r' else s * hw), p[1] + (s * hw if k == 'r' else 0); hat((x, 0, z), (x, H, z), (0, 0, -s) if k == 'r' else (-s, 0, 0), FR, bolts=(.07, .40, .75))
    a, b = ((p[0], H, p[1] - hw), (p[0], H, p[1] + hw)) if k == 'r' else ((p[0] - hw, H, p[1]), (p[0] + hw, H, p[1])); hat(a, b, (0, -1, 0), FR, d=.17, bolts=(.12, .88))
    if k == 'r': R.box((p[0], .003, p[1]), (.10, .012, 2 * hw), 'steel', r=.002)
    else: R.box((p[0], .003, p[1]), (2 * hw, .012, .10), 'steel', r=.002)
# ------------------------------------------------------------------ overhead: lamps, pipes, cables; on the floor a line in the colour of the deck
for c in CELLS:
    piece(c); mx, mz = mid(*c); ln = {k for k in 'lrud' if link(c, k)}; hw = 1.62 if SPINE(c) else HW
    for ax, neg, pos in (('x', 'l', 'r'), ('z', 'u', 'd')):
        ex = {'l', 'r'} if ax == 'x' else {'u', 'd'}
        if not ln & ex and not (len(ln) == 0 and ax == 'x'): continue
        t0 = -3. if neg in ln else -hw + .05; t1 = 3. if pos in ln else hw - .05; Q = (lambda t, y, s: (mx + t, y, mz + s)) if ax == 'x' else (lambda t, y, s: (mx + s, y, mz + t)); hi = H - (.10 if ax == 'x' else .20)
        # lamps
        halves = [(t0, -.0), (0., t1)] if t0 < -2 and t1 > 2 else [(t0, t1)]
        for i, (a, b) in enumerate(halves):
            if D_ == 4 and len(halves) == 2 and i == (c[0] + c[1]) % 2: continue          # the keel is lit by half as many
            m, l = (a + b) / 2, {0: .9, 1: 1.7, 2: 1.7, 3: 1.3, 4: 1.3}[D_]; l = min(l, (b - a) - .5); w = {0: .09, 1: .20, 2: .15, 3: .11, 4: .11}[D_]; off = {0: 0., 1: 0., 2: 0., 3: .28, 4: -.30}[D_]; y = H - .035 if D_ in (0, 1, 2) else H - .30
            R.lamp(Q(m - l / 2, y, off), Q(m + l / 2, y, off), (0, -1, 0), w, frame=False); s = (l + .16, .05, w + .12) if ax == 'x' else (w + .12, .05, l + .16); R.box(Q(m, y + .034, off), s, 'paint', FR, 0)
            if D_ > 2: [R.cyl(Q(m + g * l * .4, y + .05, off), Q(m + g * l * .4, H, off), .007, 'steel', n=6) for g in (-1, 1)]
            if SPINE(c): [R.lamp(Q(m - l / 2, H - .05, g * 1.32), Q(m + l / 2, H - .05, g * 1.32), (0, -.8, g * .6) if ax == 'x' else (g * .6, -.8, 0), .05) for g in (-1, 1)]
        if D_ == 2 and not DD and ax == 'x' and c in ((14, 5), (7, 5)): g = -1 if c[0] == 14 else 1; R.lamp(Q(g * 4.0 - .5, H - .035, 0), Q(g * 4.0 + .5, H - .035, 0), (0, -1, 0), .15, frame=False); R.box(Q(g * 4.0, H - .001, 0), (1.16, .05, .27), 'paint', FR, 0)          # before the doors of the reactor hall
        if D_ == 2 and not DD and ax == 'x' and c == (14, 5): t0 = -38.1 + .16 - mx          # on to the beam over the doors of the reactor hall
        if D_ == 2 and not DD and ax == 'x' and c == (7, 5): t1 = -69.9 - .16 - mx
        # pipes and trays
        if D_ != 1:
            P_ = {0: [(-.98, .045, (.10, .18, .32)), (-.86, .028, GREY), (.94, .035, (.42, .42, .40))], 2: [(-1.12, .050, (.30, .31, .32)), (-.98, .030, (.55, .22, .05)), (1.02, .040, (.30, .31, .32))], 3: [(-1.18, .075, (.30, .30, .26)), (-1.00, .045, (.10, .30, .17)), (-.88, .030, RED), (1.12, .085, (.36, .34, .28))], 4: [(-.98, .10, (.20, .22, .27)), (-.74, .055, (.36, .26, .08)), (.95, .13, (.17, .18, .22)), (.66, .04, (.10, .28, .32))]}[D_]
            if DD: P_ = {2: [(-.86, .060, (.62, .60, .50)), (-.71, .038, (.10, .30, .17)), (-.60, .026, RED), (.90, .045, (.10, .18, .34)), (.80, .024, (.55, .30, .05))], 3: [(-.82, .095, (.36, .34, .28)), (-.62, .050, (.55, .22, .05)), (-.50, .030, RED), (.88, .060, (.10, .30, .17)), (.77, .030, GREY)]}.get(D_)
            if PLAN == '_ca': P_ = {1: [(-.90, .050, (.60, .60, .56)), (-.76, .032, (.10, .20, .42)), (.92, .040, (.10, .30, .17))], 2: [(-.90, .055, (.60, .60, .56)), (-.74, .034, (.10, .20, .42)), (-.62, .024, RED), (.92, .045, (.55, .28, .05))], 3: [(-.84, .090, (.10, .20, .42)), (-.63, .055, (.50, .09, .05)), (-.50, .030, GREY), (.90, .065, (.10, .30, .17)), (.77, .030, RED)]}[D_]
            if PLAN == '_sn': P_ = {1: [(-.90, .050, (.32, .32, .28)), (-.76, .034, (.24, .33, .10)), (.92, .045, (.32, .32, .28))], 2: [(-.90, .060, (.30, .30, .26)), (-.74, .034, (.36, .22, .05)), (-.62, .024, (.42, .05, .03)), (.92, .045, (.30, .30, .26))], 3: [(-.82, .105, (.92, .46, .24)), (-.58, .055, (.42, .05, .03)), (.88, .075, (.36, .22, .05)), (.72, .034, GREY)]}[D_]
            if PLAN == '_cv': P_ = {1: [(-.90, .050, (.60, .56, .48)), (-.76, .034, (.05, .30, .20)), (.92, .045, (.10, .20, .42))], 2: [(-.90, .060, (.50, .52, .53)), (-.74, .034, (.05, .22, .46)), (-.62, .024, RED), (.92, .045, (.60, .32, .04))], 3: [(-.82, .105, (.60, .32, .04)), (-.58, .055, (.10, .30, .17)), (.88, .075, (.36, .34, .28)), (.72, .034, RED)]}[D_]
            if PLAN == '_st': P_ = {1: [(-.90, .045, (.62, .58, .50)), (-.77, .030, (.32, .14, .26)), (.92, .040, (.62, .58, .50))], 2: [(-.90, .050, (.66, .66, .62)), (-.75, .032, (.03, .32, .34)), (.92, .040, (.66, .66, .62))], 3: [(-.82, .105, (.62, .38, .03)), (-.58, .055, (.03, .32, .34)), (.88, .075, (.40, .40, .38)), (.72, .034, RED)]}[D_]
            if DD: P_ = [(x + math.copysign(HW - 1., x), r, t) for x, r, t in P_]
            for off, r, t in P_:
                y = hi - r - .02; a, b = Q(t0, y, off), Q(t1, y, off); R.pipe([a, b], r, 'paint', t, n=8 if r < .06 else 14, caps=False); [R.lathe(V(a) + (V(b) - V(a)) * g - (V(b) - V(a)).normalized() * .02, V(b) - V(a), [(r, 0), (r + .010, .001), (r + .010, .04), (r, .041)], 'steel', n=10 if r < .06 else 14, caps=(False, False)) for g in ((.27, .76) if t1 - t0 > 3 else (.5,))]
            tx = .56 if DD else .72 if D_ != 3 else .80
            for s in (-.13, .13): R.box(Q((t0 + t1) / 2, hi - .06, tx + s - (.1 if D_ == 4 else 0) * 0), (t1 - t0, .05, .012) if ax == 'x' else (.012, .05, t1 - t0), 'steel', r=0)
            for i in range(int((t1 - t0) / .75)): R.box(Q(t0 + .37 + i * .75, hi - .075, tx), (.03, .012, .26) if ax == 'x' else (.26, .012, .03), 'steel', r=0)
            for i in range(4): o = tx - .09 + i * .056; r = G.uniform(.009, .016); yy = hi - .068 + r; R.pipe([Q(t0 + (t1 - t0) * q / 4, yy + G.uniform(0, .012), o + G.uniform(-.012, .012)) for q in range(5)], r, 'rubber', G.choice(((1.2, 1.2, 1.2), (5., 1.8, .5), (.8, 1.5, 3.2), (3, 3, 3))), n=5, bend=.05, k=1, caps=False)
        else:
            for s in (-1, 1): R.box(Q((t0 + t1) / 2, H - .05, s * (HW - .16)), (t1 - t0, .10, .20) if ax == 'x' else (.20, .10, t1 - t0), 'paint', tuple(q * .92 for q in S_['ceil']), .02)
        # the line, and hand rails where people live and where they run
        for s in (-1, 1):
            w_ = .05; o = s * (hw - .30); R.box(Q((t0 + t1) / 2, .0006, o), (t1 - t0, .0014, w_) if ax == 'x' else (w_, .0014, t1 - t0), 'paint', LINE, 0) if len(ln) < 3 else None
    if len(ln) > 2:
        for k in ln:
            L = beyond(c, link(c, k))
            if L: overhead(c, k, L)
    if len(ln) == 1:                                      # the end of a passage: a closed ladder to the deck above
        k = {'l': 'r', 'r': 'l', 'u': 'd', 'd': 'u'}[next(iter(ln))]; o = OUT[k]; p = (mx + o[0] * (hw - .02), mz + o[1] * (hw - .02))
        if not any(d['cell'] == c and d['side'] == k for d in DOORS) and not any(math.hypot(e[0][0] - p[0], e[0][1] - p[1]) < 1.1 for e in BUSY[c]) and not SPINE(c) and not (D_ == 2 and not DD and c == (7, 5)): ladder(R, (p[0], 0, p[1]), H, (-o[0], 0, -o[1])); R.box((p[0] - o[0] * .42, H - .02, p[1] - o[1] * .42), (.72, .05, .72), 'paint', YEL, .02); R.lathe((p[0] - o[0] * .42, H - .045, p[1] - o[1] * .42), (0, -1, 0), [(.12, 0), (.12, .03), (.03, .035), (.03, .06)], 'steel', n=20)
    if len(ln) != 2 or c[0] % 3 == 0: beacon(R, (mx + (.55 if len(ln) > 2 else .0), H - .02, mz + .45)); A['beacons'].append([round(mx + (.55 if len(ln) > 2 else 0), 3), H - .1, round(mz + .45, 3)])
R.piece = ''
# ------------------------------------------------------------------ eyes, views, bake
E_ = []; g = np.random.default_rng(3)
for a, b, c, e, *_ in RECT:
    if b - a < .5 or e - c < .3: continue
    n = max(2, int((b - a) * (e - c) / 2.2)); E_ += [(g.uniform(a + .22, b - .22) if b - a > .5 else (a + b) / 2, h, g.uniform(c + .15, e - .15)) for h in (.45, 1.15, 1.66, 2.15) for _ in range(n)]
A['views'] = []
if os.environ.get('VIEW'): A['views'] = json.loads(os.environ['VIEW'])
else:
    J = [c for c in CELLS if len([1 for k in 'lrud' if link(c, k)]) > 2][:2]
    for c in J: m = mid(*c); k = next(k for k in 'lrud' if link(c, k)); o = OUT[k]; A['views'].append([[m[0] + o[0] * 4.6, 1.66, m[1] + o[1] * 4.6 + .3 * o[0]], [m[0], 1.5, m[1]]])
    d = [q for q in DOORS if not q.get('back')][3]; o = OUT[d['side']]; A['views'].append([[d['p'][0] - o[0] * 2.6 + o[1] * 1.3, 1.6, d['p'][1] - o[1] * 2.6 + o[0] * 1.3], [d['p'][0], 1.4, d['p'][1]]])
print('CELLS', len(CELLS), 'SEG', len(SEG), 'lamps', len(A['lamps']), 'doors', len(A.get('doors', [])), 'blocks', len(A['blocks']), 'eyes', len(E_)); q = collections.Counter(R.p); print('FACES a cell: mean %.0f most %d' % (len(R.f) / len(CELLS), max(q.values())))
bake(R, PL.get('pre', 'deck') + str(D_), os.path.abspath(sys.argv[sys.argv.index('--') + 1]), E_)
