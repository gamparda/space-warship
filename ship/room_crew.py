"""One of the crew, standing, in parts that swing: what the mirrors show of whoever walks here.   blender -b --factory-startup --python room_crew.py -- ../game/godot/models"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_kit import *
R = Room(9); SUIT, PLATE, TRIM = (.92, .88, .78), (.30, .31, .33), ORANGE      # faces +x, feet at 0, eyes at 1.66
def ring(c, rx, rz, n=26, sq=2.3, tilt=0.): return [(c[0] + rx * abs(math.cos(t)) ** (2 / sq) * math.copysign(1, math.cos(t)), c[1] + tilt * math.cos(t), c[2] + rz * abs(math.sin(t)) ** (2 / sq) * math.copysign(1, math.sin(t))) for t in (-i * 2 * pi / n for i in range(n))][::-1]
def limb(pts, mat, tint, folds=()):                       # (x, y, z, rx, rz) from the top down; folds: cloth bunches there
    L = []
    for a, b in zip(pts, pts[1:]):
        for k in range(8): t = k / 8; q = [p + (r - p) * t for p, r in zip(a, b)]; f = sum(math.exp(-((q[1] - y) / w) ** 2) * math.sin((q[1] - y) * 170) for y, w in folds) * .0055; L.append(ring(q[:3], q[3] + f, q[4] + f))
    L.append(ring(pts[-1][:3], *pts[-1][3:])); R.loft([r[::-1] for r in L], mat, tint)
P = lambda name, at: (setattr(R, 'piece', name), R.A['pieces'].__setitem__(name, list(at)))
P('Torso', (0, .96, 0))
limb([(-.005, 1.50, 0, .055, .060), (-.01, 1.46, 0, .075, .115), (-.012, 1.41, 0, .108, .185), (-.01, 1.30, 0, .132, .190), (-.002, 1.16, 0, .122, .165), (0, 1.04, 0, .120, .160), (-.005, .93, 0, .130, .175), (-.005, .86, 0, .110, .160)], 'cloth', SUIT, ((1.12, .05), (.93, .03)))
R.box((.118, 1.31, 0), (.05, .17, .25), 'plastic', PLATE, .018, seg=3); R.box((.146, 1.30, .055), (.014, .075, .09), 'plastic', BLACK, .005); R.box((.1535, 1.32, .055), (.002, .012, .06), 'glow', r=0); R.box((.146, 1.345, -.065), (.012, .022, .08), 'plastic', TRIM, .004)
R.box((-.185, 1.27, 0), (.15, .42, .32), 'plastic', PLATE, .035, seg=3); R.box((-.265, 1.27, 0), (.02, .30, .22), 'paint', (.62, .60, .54), .01); [R.pipe([(-.16, 1.44, q * .10), (-.05, 1.535, q * .13), (.055, 1.50, q * .105), (.10, 1.40, q * .10)], .014, 'rubber', WHITE, n=12, bend=.06) for q in (-1, 1)]
R.box((0, 1.0, 0), (.262, .055, .355), 'rubber', WHITE, .016, seg=3); R.box((.133, 1.0, 0), (.014, .05, .07), 'steel', r=.005); [R.box((.02, .985, q * .185), (.11, .11, .045), 'cloth', PLATE, .014, seg=3) for q in (-1, 1)]
R.lathe((-.005, 1.475, 0), (0, 1, 0), [(.105, 0), (.118, .006), (.118, .030), (.105, .038)], 'steel', n=34)
S_ = [(-.35, .105, .108), (-.2, .134, .136), (0, .150, .148), (.25, .152, .148), (.5, .140, .136), (.72, .112, .108), (.88, .074, .072), (.97, .036, .035)]          # helmet: an egg with a dark window
R.loft([ring((-.004 - .006 * k, 1.632 + k * .158, 0), a, b, 34, 2.1) for k, a, b in S_], 'plastic', (.92, .90, .84))
g = []
for i in range(13):
    e = -.62 + i * .098; r = []
    for j in range(21): a = (j / 20 - .5) * 2.25; k = max(0, 1 - (abs(a) / 1.18) ** 4) ** .5 * max(0, 1 - (abs(e + .03) / .66) ** 4) ** .5; d = .153 + .008 * k; r.append((-.004 + d * math.cos(e) * math.cos(a), 1.655 + d * 1.0 * math.sin(e), -d * math.cos(e) * math.sin(a)))
    g.append(r)
R.add([p for r in g for p in r], [[i * 21 + j, i * 21 + j + 1, (i + 1) * 21 + j + 1, (i + 1) * 21 + j] for i in range(12) for j in range(20)], 'ceramic', (.016, .015, .013))
R.pipe([g[0][0], *[g[0][j] for j in range(2, 20, 2)], g[0][20], *[g[i][20] for i in range(2, 12, 2)], g[12][20], *[g[12][j] for j in range(18, 0, -2)], g[12][0], *[g[i][0] for i in range(10, 0, -2)], g[0][0]], .006, 'rubber', WHITE, n=8, bend=.012, k=3)
for q in (-1, 1): R.lathe((-.02, 1.64, q * .138), (0, 0, q), [(.040, 0), (.042, .006), (.036, .022), (.018, .026)], 'plastic', PLATE, 24); R.box((.02, 1.735, q * .118), (.05, .022, .028), 'plastic', PLATE, .006)
for q, s_ in ((-1, 'L'), (1, 'R')):
    P('Leg' + s_, (0, .90, q * .095)); limb([(-.005, .94, q * .085, .105, .085), (0, .80, q * .098, .098, .090), (.008, .62, q * .102, .078, .074), (.012, .50, q * .104, .064, .062), (.004, .40, q * .105, .066, .064), (-.006, .28, q * .106, .062, .060), (-.004, .17, q * .107, .050, .050)], 'cloth', SUIT, ((.50, .05), (.20, .05), (.80, .04)))
    R.box((.066, .50, q * .104), (.045, .14, .11), 'plastic', PLATE, .018, seg=3); R.box((.0, .60, q * .175), (.09, .012, .008), 'paint', TRIM, .002)
    limb([(-.004, .22, q * .107, .060, .058), (-.004, .12, q * .107, .056, .052), (.0, .08, q * .108, .070, .050)], 'rubber', (1.6, 1.6, 1.6)); R.loft([ring((.045, y, q * .110), a, b, 30, 2.8) for y, a, b in ((0, .138, .050), (.022, .143, .054), (.030, .138, .050), (.065, .118, .046), (.10, .075, .042))], 'rubber', (1.6, 1.6, 1.6)); R.loft([ring((.045, y, q * .110), a, b, 30, 2.8) for y, a, b in ((-.001, .143, .055), (.018, .146, .057))], 'plastic', BLACK)
    P('Arm' + s_, (-.01, 1.40, q * .205)); limb([(-.01, 1.445, q * .172, .062, .050), (-.01, 1.41, q * .215, .070, .058), (-.012, 1.30, q * .243, .058, .054), (-.004, 1.13, q * .262, .050, .047), (.022, 1.02, q * .266, .047, .044), (.055, .90, q * .262, .038, .036)], 'cloth', SUIT, ((1.12, .05), (.93, .03), (1.36, .04)))
    R.box((-.012, 1.40, q * .262), (.11, .10, .035), 'plastic', PLATE, .015, seg=3); R.box((-.012, 1.40, q * .2805), (.06, .05, .003), 'paint', TRIM, .001); R.box((-.028, 1.115, q * .272), (.06, .10, .05), 'plastic', PLATE, .018, seg=3)
    limb([(.050, .925, q * .262, .045, .042), (.060, .885, q * .261, .040, .036)], 'rubber', (1.6, 1.6, 1.6)); R.box((.078, .825, q * .258), (.085, .095, .036), 'rubber', (1.6, 1.6, 1.6), .015, seg=3)
    for k in range(4): x = .050 + k * .021; R.pipe([(x, .79, q * .260), (x + .006, .745, q * .258), (x + .004, .705, q * .238)], .0105, 'rubber', (1.6, 1.6, 1.6), n=10, bend=.03)
    R.pipe([(.112, .845, q * .250), (.135, .81, q * .238), (.130, .765, q * .230)], .012, 'rubber', (1.6, 1.6, 1.6), n=10, bend=.03)
R.piece = ''; bake(R, 'crew', os.path.abspath(sys.argv[sys.argv.index('--') + 1]), [], light=False)
