"""The last post office: a relay at the edge where the mail stopped going on. A hall with a counter and a bell, the sorting hall with its machine jammed on one parcel, and the room of the postmaster, who began to answer the letters himself.
blender -b --factory-startup --python room_ruin_d.py -- ../game/godot/models"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ruin_kit2 import *
R = Room(104); A = R.A; g = random.Random(12); GREEN, CREAMY, POST, BRASS2 = (.055, .15, .105), (.66, .60, .44), (.55, .045, .025), (1.25, .90, .42)
A['tone'] = dict(glow=[1., .56, .20, 1.]); A['gain'] = 3.1
B1 = [(.12, 1.02, GREEN, 'paint'), (1.12, 2.2, CREAMY, 'paint'), (2.2, 3.1, CREAMY, 'paint')]
# ================================================================ I. the hall
HX, HZ, HH = 4.6, 6.0, 3.1; OX0, OX1 = -4.0, 2.0; GX = 3.35
def tiles(x0, x1, z0, z1, s, wear, a, b, mat='stone'):
    nx, nz = round((x1 - x0) / s), round((z1 - z0) / s); p, q = (x1 - x0) / nx, (z1 - z0) / nz
    for i in range(nx):
        for j in range(nz):
            x, z = x0 + i * p, z0 + j * q; k = wear(x + p / 2, z + q / 2); t = a if (i + j) % 2 else b; t = tuple((c * (1 - .55 * k) + 1.5 * .55 * k) * g.uniform(.88, 1.08) for c in t); R.quad((x, 0, z), (x, 0, z + q), (x + p, 0, z + q), (x + p, 0, z), mat, t)
def wear(x, z): return max(math.exp(-((x + .8) / .55) ** 2) * (z > .3), math.exp(-((x + 2.0) / .35) ** 2) * (2.2 < z < 5.4), math.exp(-((z - 5.15) / .35) ** 2) * (x < 2.2), .7 * math.exp(-((z - 1.7) / .5) ** 2) * (x < 0))
tiles(-HX, HX, 0, HZ, .46, wear, (1.55, 1.45, 1.15), (.42, .62, .50))
chamber(R, -HX, HX, 0, HZ, HH, B1, dict(near=[(0, 1.0, 0, 2.1)], far=[((OX0 + OX1) / 2, OX1 - OX0, 1.0, 2.35), (GX, 1.0, 0, 2.1)]), w=1.15, ceil=('panel', (.70, .66, .54)), seed=1, gone=.05, slack=.05, rail=(1.07, .09, (.30, .135, .055)), keep=dict(left=[(.6, 5.4)], near=[(-1, 1)]))
R.floor(-HX, HX, .02, HZ); R.floor(-.5, .5, -.4, .1); surround(R, 'x', 0, -.22, .02, 1.0, 2.1, POST); leaf(R, 'SlideA', 'x', 0, -.10, 1.0, 2.1, CREAMY, POST)
for z in (2.0, 4.0): R.box((0, HH - .09, z), (HX * 2, .18, .22), 'paint', WOOD, .01); [R.box((s * (HX - .07), HH / 2, z), (.14, HH, .20), 'paint', GREEN, .008) for s in (-1, 1)]
for x, z in ((-2.4, 1.0), (2.4, 1.0), (-2.4, 5.0), (2.4, 3.0), (-2.4, 3.0)): on = (x, z) in ((-2.4, 5.0), (2.4, 1.0)); R.box((x, HH - .035, z), (1.5, .06, .26), 'paint', (.6, .58, .5), .008); R.lamp((x - .68, HH - .075, z), (x + .68, HH - .075, z), (0, -1, 0), .13, 'lamp' if on else 'plastic', on=on)
# --- the counter, with three wickets
CX = (OX0 + OX1) / 2; CW = OX1 - OX0 + .3; R.box((CX, 1.05, 6.02), (CW, .06, 1.16), 'paint', WOOD, .012); R.box((CX, 1.083, 5.62), (CW - .1, .006, .24), 'steel', BRASS2, .002); R.box((CX, .54, 5.62), (CW - .1, .98, .10), 'paint', WOOD2, .006); R.box((CX, .06, 5.55), (CW, .12, .04), 'steel', r=.004)
for i in range(6): x = OX0 + .5 + i * 1.0; R.box((x, .58, 5.562), (.84, .70, .02), 'paint', WOOD, .008); R.box((x, .58, 5.549), (.66, .52, .012), 'paint', (.22, .10, .04), .010)
for i in range(7): R.box((OX0 + i * 1.0, .56, 5.552), (.07, .92, .035), 'paint', (.24, .11, .045), .006)
R.block(OX0 - .15, OX1 + .15, 5.45, 6.62); R.box((CX, .5, 6.52), (CW - .1, .9, .03), 'paint', WOOD2, .004)
for i in range(4): x = OX0 + i * 2.0; R.box((x + (.05 if i == 0 else -.05 if i == 3 else 0), 1.71, 6.05), (.11, 1.28, .26), 'paint', WOOD2, .008)
R.box((CX, 2.38, 6.05), (6.2, .12, .30), 'paint', WOOD2, .008); R.box((CX, 2.68, 5.94), (6.3, .42, .06), 'paint', POST, .010); text(R, '제9 중계 우체국', (CX, 2.68, 5.905), (0, 0, -1), .26, (1.0, .92, .70)); [R.box((CX, 2.68 + s * .185, 5.905), (6.1, .012, .006), 'steel', BRASS2, .001) for s in (-1, 1)]
for k, w_ in enumerate(('소포', '등기', '일반')):
    x = OX0 + 5.0 - k * 2.0; R.box((x, 2.20, 5.93), (.62, .20, .03), 'plastic', (.9, .85, .68), .004); text(R, w_, (x, 2.20, 5.913), (0, 0, -1), .12, DARK)
    up_ = k == 0; n = 13; bars = [x - .84 + i * 1.68 / (n - 1) for i in range(n)]
    for i, b in enumerate(bars):
        if up_: R.cyl((b, 1.98, 6.05), (b, 2.31, 6.05), .008, 'steel', BRASS2, 7)
        elif not (4 <= i <= 8): R.cyl((b, 1.09, 6.05), (b, 2.31, 6.05), .008, 'steel', BRASS2, 7)
        else: R.cyl((b, 1.42, 6.05), (b, 2.31, 6.05), .008, 'steel', BRASS2, 7)
    for y in ((1.98, 2.10) if up_ else (1.42, 1.86)): R.box((x, y, 6.05), (1.74, .022, .018), 'steel', BRASS2, .003)
    R.lathe((x + .55, 2.27, 5.82), (0, -1, 0), [(.012, -.05), (.05, 0), (.06, .06), (.02, .062)], 'steel', BRASS2, 14); R.lathe((x + .55, 2.21, 5.82), (0, -1, 0), [(.02, 0), (.034, .025), (.02, .06), (0, .065)], 'glow' if k != 2 else 'plastic', WHITE if k != 2 else (.3, .28, .22), 12, caps=(False, False))
def bell(x, y, z): R.lathe((x, y, z), Y, [(.075, 0), (.078, .006), (.070, .014), (.03, .018)], 'paint', WOOD2, 26); R.lathe((x, y + .018, z), Y, [(.062, 0), (.066, .003), (.062, .022), (.046, .040), (.022, .050), (.006, .052), (.006, .066), (.010, .068), (.010, .074), (0, .077)], 'steel', (1.5, 1.12, .55), 30, caps=(True, False))
bell(1.35, 1.086, 5.66); R.box((.92, 1.088, 5.68), (.26, .004, .14), 'cloth', PAPER_, 0, turned(8)); text(R, '한 번만 눌러 주세요', (.92, 1.091, 5.68), (0, 1, 0), .022, DARK, up=(0, 0, 1), turn=-8)
# scales, a pad, a rubber stamp rack, leaflets, one glove
with put(R, at(-.9, 1.08, 6.18, 180)): R.box((0, .04, 0), (.30, .08, .34), 'paint', GREEN, .015); R.lathe((0, .08, -.03), Y, [(.03, 0), (.03, .05), (.15, .055), (.16, .07), (.15, .066), (0, .064)], 'steel', BRASS2, 26, caps=(False, False)); R.box((0, .22, .13), (.24, .24, .05), 'paint', GREEN, .02); R.lathe((0, .23, .157), Z, [(.095, 0), (.095, .006), (.086, .007), (0, .0072)], 'plastic', (.9, .86, .72), 26, caps=(False, False)); R.box((.02, .26, .167), (.004, .075, .002), 'paint', POST, 0, turned(0, 0, -30))
for i in range(5): R.cyl((-3.3 + i * .09, 1.085, 6.30), (-3.3 + i * .09, 1.13, 6.30), .024, 'rubber', WHITE, 12); R.lathe((-3.3 + i * .09, 1.13, 6.30), Y, [(.016, 0), (.010, .02), (.018, .05), (.014, .075), (0, .08)], 'paint', WOOD, 12, caps=(False, False))
bundle(R, (-2.6, 1.083, 6.2), 20, 9); bundle(R, (-2.35, 1.083, 6.32), -14, 6); parcel(R, (.35, 1.083, 6.15), (.34, .20, .26), 12); C.paper(R, -2.0, 1.083, 5.75, 172, 3); C.pen(R, -1.8, 1.083, 5.72, 40); [letter(R, (g.uniform(-3.8, 1.6), 1.0885, g.uniform(5.62, 5.9)), g.uniform(0, 360), g=g) for _ in range(9)]
# --- rails of the queue, polished where hands went
def qrail(pts):
    P = [V(p) for p in pts]
    for p in P: R.lathe(p, Y, [(.13, 0), (.135, .008), (.12, .02), (.035, .035), (.024, .05), (.024, 1.0), (.034, 1.005), (.036, 1.03), (.024, 1.05), (0, 1.062)], 'steel', BRASS2, 18, caps=(True, False))
    for a, b in zip(P, P[1:]):
        L = (b - a).length; d = (b - a) / L
        for y, r in ((.94, .024), (.48, .016)):
            c = [0, .10, .30, .72, .90, 1] if y > .6 else [0, 1]; q = [((.16, .13, .07), 'paint'), ((.7, .5, .25), 'steel'), ((1.9, 1.75, 1.45), 'steel'), ((.7, .5, .25), 'steel'), ((.16, .13, .07), 'paint')] if y > .6 else [((.16, .13, .07), 'paint')]
            for u, v, (t, m) in zip(c, c[1:], q): R.lathe(a + Y * y + d * L * u, d, [(r, 0), (r * (.93 if m == 'steel' else 1), .002), (r * (.93 if m == 'steel' else 1), L * (v - u) - .002), (r, L * (v - u))], m, t, 14, caps=(False, False))
for x in (-2.75, -1.35, .05): qrail([(x, 0, 2.55), (x, 0, 3.6), (x, 0, 4.6)]); R.block(x - .10, x + .10, 2.45, 4.7)
# --- post boxes along the left wall
def boxes_():
    x = -HX + .24; nz, ny, w, h = 20, 10, .215, .165; z0, y0 = .85, .52; R.box((-HX + .13, y0 + ny * h / 2, z0 + nz * w / 2), (.20, ny * h + .16, nz * w + .16), 'paint', WOOD2, .008); R.box((-HX + .14, .22, z0 + nz * w / 2), (.22, .44, nz * w + .16), 'paint', WOOD, .008)
    for i in range(nz):
        for j in range(ny):
            z, y = z0 + (i + .5) * w, y0 + (j + .5) * h; num = (i, j) == (12, 6); ajar = num or g.random() < .04
            if ajar:
                R.box((x - .004, y, z), (.004, h - .012, w - .012), 'rubber', BLACK, 0); q = -105 if num else -g.uniform(20, 60); M_ = turned(q); c = V((x + .003, y, z - w / 2 + .008)); R.box(c + M_ @ V((0, 0, (w - .014) / 2)), (.008, h - .014, w - .014), 'steel', BRASS2, 0, M_)
                if num: R.box((x + .03, y - .03, z + .02), (.09, .05, .12), 'cloth', PAPER_, 0, turned(8)); text(R, '117', c + M_ @ V((.006, .02, (w - .014) / 2)), M_ @ X, .045, DARK); R.cyl(c + M_ @ V((.004, -.03, .15)), c + M_ @ V((.03, -.03, .15)), .004, 'steel', n=6); R.lathe(c + M_ @ V((.03, -.03, .15)), M_ @ Z, [(.014, 0), (.014, .003)], 'steel', BRASS2, 10); R.pipe([c + M_ @ V((.03, -.03, .15)), c + M_ @ V((.034, -.12, .15))], .0025, 'cloth', (.6, .08, .04), 5)
                continue
            t = tuple(c * g.uniform(.62, .95) for c in BRASS2); R.box((x, y, z), (.016, h - .012, w - .012), 'steel', t, .003, seg=1); R.box((x + .009, y + .028, z), (.002, .034, .10), 'plastic', (.04, .05, .05), 0); R.box((x + .009, y - .018, z), (.002, .020, .044), 'plastic', (.86, .8, .62), 0); R.cyl((x + .008, y - .046, z), (x + .013, y - .046, z), .009, 'steel', (.5, .4, .25), 8)
            if g.random() < .3: R.box((x + .0095, y + .024, z + g.uniform(-.02, .02)), (.0022, .022, .07), 'cloth', PAPER_, 0)          # still full
    R.box((-HX + .16, y0 + ny * h + .12, z0 + nz * w / 2), (.30, .05, nz * w + .24), 'paint', WOOD, .008); R.block(-HX, -HX + .30, z0 - .1, z0 + nz * w + .1); text(R, '사 서 함', (-HX + .315, y0 + ny * h + .12, z0 + nz * w / 2), X, .035, BRASS2, 'steel')
boxes_(); spot(R, 0, (-3.75, 0, 3.55), '사서함 117호: 열쇠가 꽂힌 채 열려 있다', (-4.3, 1.6, 3.54))
# --- a red pillar box, a writing desk with a pen on a chain, a bench, the board, the clock
R.lathe((2.0, 0, .55), Y, [(.27, 0), (.28, .01), (.28, .16), (.25, .18), (.25, 1.22), (.29, 1.24), (.30, 1.30), (.27, 1.34), (.20, 1.40), (.08, 1.44), (0, 1.45)], 'paint', POST, 36, caps=(True, False)); R.box((2.0, 1.12, .80), (.30, .07, .05), 'paint', POST, .01); R.box((2.0, 1.115, .828), (.24, .028, .004), 'rubber', BLACK, 0); R.box((2.0, .86, .80), (.22, .16, .012), 'plastic', (.9, .86, .7), .002); text(R, '우편', (2.0, .86, .807), Z, .085, POST); R.box((2.0, .48, .79), (.26, .42, .03), 'paint', (.48, .04, .02), .006); R.cyl((2.09, .5, .80), (2.09, .5, .815), .014, 'steel', n=12); A['posts'].append([2.0, .55, .32])
letter(R, (2.03, 1.125, .85), 90, 0, 0, g); letter(R, (2.12, .003, 1.0), 40, g=g); letter(R, (1.72, .003, 1.12), 100, g=g)
with put(R, at(4.1, 0, 2.9, -90)):
    R.box((0, 1.0, 0), (1.9, .035, .60), 'paint', WOOD, .008, turned(0, 8)); [R.box((s * .85, .49, 0), (.06, .98, .46), 'paint', WOOD2, .006) for s in (-1, 1)]; R.box((0, .30, 0), (1.66, .03, .30), 'paint', WOOD2, .005); R.box((0, 1.20, -.27), (1.9, .30, .03), 'paint', WOOD2, .006)
    for x in (-.55, .1, .6): R.lathe((x, 1.04, -.17), Y, [(.045, 0), (.05, .03), (.03, .034), (.015, .05)], 'plastic', BLACK, 14); C.pen(R, x + .12, 1.022, .02, 60 + 30 * x); C.cable(R, (x, 1.075, -.17), (x + .09, 1.03, .0), .04, .0022, (.8, .7, .5), 'steel', 9, 5)
    C.paper(R, -.2, 1.018, .02, 184, 2); C.paper(R, .42, 1.018, .04, 172, 1, .15, .21); R.box((-.65, 1.27, -.22), (.30, .12, .06), 'steel', (.6, .55, .4), .004); [R.box((-.72 + i * .05, 1.33, -.215), (.10, .16, .002), 'cloth', PAPER_, 0, turned(0, 6, g.uniform(-5, 5))) for i in range(4)]; block(R, -.95, .95, -.3, .3) if False else None
R.block(3.75, HX, 1.9, 3.9)
with put(R, at(3.2, 0, .42)):
    for y, z in ((.44, .05), (.44, -.06), (.44, -.17), (.70, -.24), (.84, -.26)): R.box((0, y, z + .03), (1.7 if y < .5 else 1.7, .028, .085) if y < .5 else (1.7, .085, .025), 'paint', WOOD, .006)
    for s in (-1, 1): R.pipe([(s * .7, 0, .12), (s * .7, .42, .10), (s * .7, .42, -.18), (s * .7, .90, -.26)], .018, 'paint', DARK, 9, bend=.05); R.pipe([(s * .7, 0, -.22), (s * .7, .42, -.16)], .018, 'paint', DARK, 9)
    parcel(R, (-.38, .455, .02), (.40, .28, .30), 9, (.52, .36, .20)); text(R, '할머니께', (-.42, .60, .178), Z, .045, NAVY, turn=5); C.crease(R, .15, .75, -.12, .12, .475, (.16, .20, .28), .03, 4, 0, n=16, m=8)
R.block(2.32, 4.1, .1, .62); R.box((2.9, 1.75, .045), (1.5, .95, .04), 'cloth', (.42, .27, .14), .004); [R.box((2.9, 1.75 + s * .49, .05), (1.6, .05, .06), 'paint', WOOD, .005) for s in (-1, 1)]; [R.box((2.9 + s * .775, 1.75, .05), (.05, 1.0, .06), 'paint', WOOD, .005) for s in (-1, 1)]
for i in range(11): x, y = 2.35 + (i % 5) * .27 + g.uniform(-.03, .03), 1.5 + (i // 5) * .22 + g.uniform(-.03, .03); q = turned(0, 0, g.uniform(-7, 7)); R.box((x, y, .069), (g.uniform(.14, .22), g.uniform(.14, .20), .002), 'cloth', g.choice(ENV), 0, q); [R.box(V((x, y + .035 - k * .025, .0705)), (.10 - .02 * (k % 3), .006, .0006), 'plastic', DARK, 0, q) for k in range(4)]; R.lathe((x, y + .075, .069), Z, [(.007, 0), (.005, .008), (0, .009)], 'plastic', POST, 8, caps=(False, False))
R.box((-2.1, 1.72, .045), (2.0, 1.0, .03), 'paint', (.03, .07, .10), .004); text(R, '우편 항로', (-2.1, 2.12, .061), Z, .07, (1.0, .9, .6))
def route(P, t): C.line(R, [(x, y, .0625) for x, y in P], Z, .006, 'plastic', t); [R.lathe((x, y, .061), Z, [(.018, 0), (.014, .005), (0, .006)], 'plastic', (1.0, .9, .6), 10, caps=(False, False)) for x, y in P]
route([(-1.25, 1.42), (-1.55, 1.62), (-1.95, 1.55), (-2.3, 1.80), (-2.95, 1.92)], (.8, .10, .04)); route([(-1.95, 1.55), (-2.1, 1.35), (-2.6, 1.40)], (.15, .5, .6)); route([(-1.55, 1.62), (-1.45, 1.95), (-1.8, 2.02)], (.15, .5, .6)); text(R, '여기', (-2.88, 1.99, .061), Z, .045, (1., .3, .15)); [R.box((-2.62, 1.86, .0635), (.13, .014, .001), 'plastic', (1, .9, .7), 0, turned(0, 0, q)) for q in (45, -45)]
R.lathe((-3.75, 2.55, .04), Z, [(.20, 0), (.20, .05), (.17, .06), (.165, .045), (0, .045)], 'paint', WOOD2, 30, caps=(True, False)); R.lathe((-3.75, 2.55, .087), Z, [(.163, 0), (0, .001)], 'plastic', (.95, .92, .8), 30, caps=(False, False)); [R.box((-3.75 + math.sin(t) * .14, 2.55 + math.cos(t) * .14, .0895), (.008, .024, .001), 'plastic', DARK, 0, turned(0, 0, -math.degrees(t))) for t in (i * pi / 6 for i in range(12))]; C.line(R, [(-3.75, 2.55, .091), (-3.67, 2.58, .091)], Z, .011, 'plastic', DARK); C.line(R, [(-3.75, 2.55, .092), (-3.77, 2.67, .092)], Z, .007, 'plastic', DARK)
for x, z in ((-3.2, 5.0), (.7, 2.6), (1.1, 4.4), (-2.0, 3.6), (2.6, 4.9), (.9, 1.6), (3.0, 3.6), (-3.4, 1.6), (2.7, 5.3), (3.5, 5.5), (3.2, 5.9)): letter(R, (x, .003, z), g.uniform(0, 360), g=g)
extinguisher(R, (HX - .026, .35, 1.0), (-1, 0, 0)); tick_ = None
# ================================================================ II. the sorting hall
SX, S0, S1, SH = 6.3, 6.22, 14.6, 4.2; DX = -2.0; LOWS = (.16, .19, .17)
gate(R, GX, HZ - .02, S0 + .02, 1.0, 2.1, WOOD); R.floor(GX - .5, GX + .5, HZ - .1, S0 + .1)
with put(R, at(GX + .48, 0, S0 + .06, -82)): R.box((-.47, .62, 0), (.92, .85, .035), 'paint', WOOD, .008); R.box((-.47, 1.07, 0), (.94, .05, .16), 'paint', WOOD2, .008)          # the half door stands open
B2 = [(.12, 1.2, LOWS, 'paint'), (1.26, 2.7, (.60, .58, .48), 'paint'), (2.7, SH, (.56, .54, .45), 'paint')]
R.deck(-SX, SX, S0, S1, 0, 'rubber', tint=(6.2, 5.6, 4.6)); chamber(R, -SX, SX, S0, S1, SH, B2, dict(near=[((OX0 + OX1) / 2, OX1 - OX0, 1.0, 2.35), (GX, 1.0, 0, 2.1)], far=[(DX, 1.0, 0, 2.1)]), w=1.4, ceil=('panel', (.44, .43, .38)), seed=2, gone=.08, slack=.06, rail=(1.23, .06, POST)); R.floor(-SX, SX, S0, S1)
R.box((CX, .5, 6.27), (OX1 - OX0, .9, .02), 'paint', LOWS, .003) if False else None
for z in (9.0, 11.8): beam(R, (-SX, SH - .15, z), (SX, SH - .15, z), (.20, .22, .20), .22, .24); [rib(R, s * (SX - .02), z, (-s, 0, 0), SH, (.20, .22, .20), .24, .16) for s in (-1, 1)]
for x in (OX0 - .02, OX1 + .02): R.box((x, 1.72, 6.12), (.12, 1.42, .32), 'paint', WOOD2, .006)
R.box((CX, 2.40, 6.17), (OX1 - OX0 + .2, .12, .20), 'paint', WOOD2, .006); R.box((CX, 1.0, 6.24), (OX1 - OX0 + .2, .06, .06), 'paint', WOOD2, .006)
for z, x0, x1 in ((8.35, -5.2, 4.7), (12.05, -4.4, 5.3)):
    x = x0
    while x < x1: l = g.uniform(.3, 1.6); g.random() < .8 and R.box((x + l / 2, .002, z), (l - .03, .003, .08), 'paint', tuple(q * g.uniform(.5, .9) for q in YEL), 0); x += l
# --- the machine
MZ, MY = 10.2, .92; M0, M1 = -4.3, 3.4; FR_ = (.10, .22, .24)
for s in (-1, 1): R.box(((M0 + M1) / 2, MY - .06, MZ + s * .44), (M1 - M0, .18, .05), 'paint', FR_, .006); R.box(((M0 + M1) / 2, MY + .045, MZ + s * .44), (M1 - M0, .03, .07), 'steel', (.75, .72, .65), .004); R.box(((M0 + M1) / 2, .30, MZ + s * .40), (M1 - M0 - .2, .05, .04), 'paint', FR_, .004)
for i in range(8): x = M0 + .25 + i * (M1 - M0 - .5) / 7; [R.box((x, .42, MZ + s * .42), (.07, .84, .06), 'paint', FR_, .005) for s in (-1, 1)]; R.box((x, .30, MZ), (.05, .05, .8), 'paint', FR_, .004); [R.box((x, .01, MZ + s * .42), (.16, .02, .16), 'steel', r=.003) for s in (-1, 1)]
R.box(((M0 + .9) / 2, MY + .012, MZ), (.9 - M0, .02, .80), 'rubber', (3.6, 3.4, 3.0), .003); [R.box((M0 + .4 + i * .62, MY + .025, MZ), (.012, .008, .80), 'rubber', WHITE, 0) for i in range(8)]; R.lathe((M0 + .02, MY - .05, MZ - .40), Z, [(.06, 0), (.07, .004), (.07, .796), (.06, .80)], 'steel', n=18)
for i in range(27): R.cyl((1.02 + i * .089, MY - .01, MZ - .41), (1.02 + i * .089, MY - .01, MZ + .41), .030, 'steel', (.7, .68, .62), 12)          # rollers after the gate
R.pipe([(-3.0, .55, MZ - .62), (-3.0, .55, MZ + .1)], .05, 'steel', n=12); R.box((-3.0, .52, MZ - .80), (.52, .36, .40), 'paint', FR_, .02); [R.box((-3.2 + i * .05, .52, MZ - .80), (.012, .34, .44), 'paint', FR_, .002) for i in range(9)]; R.block(M0 - .1, M1 + .1, MZ - .56, MZ + .56); R.block(-3.4, -2.6, MZ - 1.05, MZ)
# the gate that measures, and what it could not swallow
for s in (-1, 1): R.box((.55, 1.42, MZ + s * .54), (.62, 1.56, .14), 'paint', FR_, .015); [R.box((.55 + q * .25, 1.42, MZ + s * .618), (.03, 1.4, .012), 'paint', YEL, .002) for q in (-1, 1)]
R.box((.55, 2.28, MZ), (.70, .34, 1.26), 'paint', FR_, .02); hazard(R, (.195, MZ + .52), (.195, MZ - .52), 2.18, (-1, 0, 0)); hazard(R, (.195, MZ + .52), (.195, MZ - .52), 2.39, (-1, 0, 0)); R.box((.18, 1.72, MZ), (.04, .74, .92), 'steel', (.45, .44, .42), .004); text(R, '규격 초과', (.155, 2.285, MZ), -X, .085, (.9, .85, .7))
for i in range(5): R.box((.17, 1.36, MZ - .36 + i * .18), (.03, .10, .10), 'rubber', WHITE, .006, turned(0, 0, 18))
for z in (-.35, .35): R.lathe((.55, 2.45, MZ + z), Y, [(.05, 0), (.05, .03), (.036, .034), (.036, .09), (0, .11)], 'red' if z < 0 else 'plastic', WHITE if z < 0 else (.3, .22, .05), 14, caps=(False, False))
J = turned(14, 4, -19); parcel(R, (.05, MY + .07, MZ + .02), (.98, .56, .72), rot=J); JP = V((.05, MY + .07, MZ + .02)); text(R, '깨지기 쉬움', JP + J @ V((-.2, .30, .362)), J @ Z, .085, POST, turn=-4); text(R, '반송 불가', JP + J @ V((-.18, .5635, .05)), J @ Y, .07, POST, up=J @ -Z); [R.box(JP + J @ V((x, .28, 0)), (.03, .575, .735), 'cloth', (.75, .66, .48), .002, J) for x in (-.33, .30)]
spot(R, 1, (.0, 0, MZ - 1.0), '분류기에 낀 소포', (0, 1.25, MZ))
g2 = random.Random(5)
for i, (x, z, s, q, y) in enumerate(((-.75, -.12, (.42, .30, .36), 12, 0), (-.72, .24, (.30, .22, .26), -20, 0), (-.80, -.10, (.30, .20, .30), 40, .30), (-1.25, .10, (.44, .34, .46), 7, 0), (-1.22, .06, (.36, .22, .30), -25, .34), (-1.75, -.14, (.36, .26, .34), 22, 0), (-1.8, .24, (.26, .16, .22), 60, 0), (-2.25, .05, (.52, .22, .40), -9, 0), (-2.2, .0, (.28, .18, .24), 31, .22), (-2.85, -.08, (.34, .28, .30), 18, 0), (-3.5, .12, (.40, .20, .32), -30, 0), (-3.95, -.12, (.30, .24, .30), 5, 0))): parcel(R, (x, MY + .024 + y, MZ + z), s, q, g=g2)
for i in range(130): x = -abs(g.gauss(0, 1.5)) - .5; x > M0 + .15 and letter(R, (x, MY + .028 + g.random() * .02, MZ + g.uniform(-.36, .36)), g.uniform(0, 360), g.uniform(-4, 4), g.uniform(-4, 4), g)
drift(R, -1.0, MZ - 1.0, 1.0, .42, .16, 120, 3); drift(R, -1.6, MZ + .95, 1.3, .42, .20, 150, 4); R.block(-1.7, -.35, MZ - 1.25, MZ - .5); R.block(-2.7, -.6, MZ + .5, MZ + 1.2)
# chutes to the bins behind the gate
for i in range(3):
    x = 1.45 + i * .85; R.add([(x - .32, MY, MZ - .46), (x + .32, MY, MZ - .46), (x + .28, .62, MZ - .98), (x - .28, .62, MZ - .98)], [[3, 2, 1, 0]], 'steel', (.75, .74, .7)); R.add([(x - .32, MY - .006, MZ - .46), (x + .32, MY - .006, MZ - .46), (x + .28, .614, MZ - .98), (x - .28, .614, MZ - .98)], [[0, 1, 2, 3]], 'steel', (.6, .6, .57)); [R.box((x + s * .31, .84, MZ - .72), (.012, .16, .62), 'steel', (.65, .64, .6), 0, turned(0, -30)) for s in (-1, 1)]
    with put(R, at(x, 0, MZ - 1.32)):
        for a, b in (((0, .28, -.33), (.70, .52, .02)), ((0, .28, .33), (.70, .52, .02)), ((-.34, .28, 0), (.02, .52, .66)), ((.34, .28, 0), (.02, .52, .66))): R.box(a, b, 'cloth', (.42, .44, .36), .004)
        [R.box((s * .35, .55, 0), (.025, .03, .72), 'steel', r=.003) for s in (-1, 1)]; [R.box((0, .55, s * .35), (.72, .03, .025), 'steel', r=.003) for s in (-1, 1)]; [R.lathe((a * .28, .035, b * .28 - .012), Z, [(.03, 0), (.035, .004), (.035, .02), (.03, .024)], 'rubber', WHITE, 12) for a in (-1, 1) for b in (-1, 1)]; R.box((0, .06, 0), (.66, .02, .64), 'paint', GREY, .003)
        n = (6, 40, 24)[i]; R.box((0, .09 + n * .004, 0), (.64, .05, .62), 'cloth', (1.0, .95, .82), .01); [letter(R, (g.uniform(-.22, .22), .125 + n * .004 + g.random() * .03, g.uniform(-.22, .22)), g.uniform(0, 360), g.uniform(-8, 8), g.uniform(-8, 8), g) for _ in range(n)]
    R.block(x - .37, x + .37, MZ - 1.70, MZ - .5)
# the post with its buttons
R.box((3.75, .60, MZ + .05), (.34, 1.2, .26), 'paint', FR_, .015); R.box((3.75, 1.24, MZ - .02), (.40, .06, .36), 'paint', FR_, .01, turned(0, -20)); [R.cyl((3.63 + i * .08, 1.262, MZ - .06), (3.63 + i * .08, 1.30, MZ - .075), .02, 'plastic', c, 12) for i, c in enumerate((GRN_ if False else (.05, .35, .12), YEL, RED, DARK))]; R.lathe((3.75, 1.27, MZ - .14), Y, [(.035, 0), (.035, .02), (.055, .03), (.055, .045), (0, .06)], 'plastic', RED, 16, caps=(False, False)); R.block(3.52, 3.98, MZ - .25, MZ + .25); R.pipe([(3.75, .10, MZ + .1), (3.75, .06, MZ + .5), (3.2, .05, MZ + .5)], .02, 'rubber', n=8)
# --- pigeon holes: every star had one
def holes_(x0, x1, y0, ny, z, face=-1, cw=.335, ch=.262, d=.36, seed=0, full=.86):
    q = random.Random(seed); nx = round((x1 - x0) / cw); w = (x1 - x0) / nx; h = ny * ch; zc = z + face * d / 2; zf = z + face * d
    R.box(((x0 + x1) / 2, y0 + h / 2, z + face * .012), (x1 - x0, h, .02), 'paint', (.13, .06, .025), 0)
    for i in range(nx + 1): R.box((x0 + i * w, y0 + h / 2, zc), (.016, h + .016, d), 'paint', WOOD, 0)
    for j in range(ny + 1): R.box(((x0 + x1) / 2, y0 + j * ch, zc - face * .002), (x1 - x0 + .016, .014, d - .004), 'paint', WOOD, 0)
    R.box(((x0 + x1) / 2, y0 + h + .05, zc), (x1 - x0 + .10, .07, d + .05), 'paint', WOOD2, .008); R.box(((x0 + x1) / 2, y0 / 2, zc), (x1 - x0 + .04, y0 - .02, d), 'paint', WOOD2, .006); [R.box((x, y0 + h / 2, zc), (.03, h + .03, d + .02), 'paint', WOOD2, .004) for x in (x0 - .018, x1 + .018)]
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (i + .5) * w, y0 + j * ch + .008; R.box((x, y0 + j * ch, zf + face * .002), (.13, .013, .003), 'plastic', (.88, .82, .62), 0)
            if q.random() > full: continue
            if q.random() < .55:                          # standing on edge, leaning
                n = q.randint(3, 8); a = x - w / 2 + .03
                for k in range(n):
                    t = q.uniform(.004, .022); lh = q.uniform(.13, .2)
                    if a + t > x + w / 2 - .03: break
                    R.box((a + t / 2, y + lh / 2, zf - face * (.11 + q.uniform(.0, .05))), (t, lh, .20), 'cloth', q.choice(ENV), 0, turned(0, 0, q.uniform(-9, 2))); a += t + q.uniform(.003, .02)
            else:                                         # a pile that has slid
                b = y
                for k in range(q.randint(2, 9)): t = q.uniform(.004, .020); R.box((x + q.uniform(-.03, .03), b + t / 2, zf - face * (.12 + q.uniform(-.09, .05))), (.22, t, .16), 'cloth', q.choice(ENV), 0, turned(q.uniform(-9, 9))); b += t; 
holes_(-6.05, -2.70, .42, 11, S1 - .03, seed=1); holes_(-1.30, 6.05, .42, 11, S1 - .03, seed=2); R.block(-6.2, -2.62, S1 - .5, S1); R.block(-1.38, 6.2, S1 - .5, S1)
for x, w_ in ((-4.4, '안쪽 항성계'), (.4, '바깥 항로'), (2.9, '없어진 곳'), (5.1, '수취인 불명')): R.box((x, 3.56, S1 - .30), (1.5, .20, .03), 'plastic', (.86, .80, .62), .004); text(R, w_, (x, 3.56, S1 - .318), (0, 0, -1), .115, POST if w_ == '수취인 불명' else DARK)
for i in range(16): y = .55 + g.random() * 2.4; letter(R, (4.2 + g.random() * 1.8, .42 + .262 * g.randint(1, 10) + .012, S1 - .46), 90 + g.uniform(-20, 20), 0, g.uniform(-14, 0), g)
drift(R, 5.2, S1 - .95, 1.0, .5, .26, 190, 7); R.block(4.5, 6.2, S1 - 1.2, S1 - .4); spot(R, 2, (3.9, 0, S1 - .85), '수취인 불명 칸 아래 쌓인 편지 더미', (5.1, .5, S1 - .8)); drift(R, -3.4, S1 - .85, .8, .35, .05, 40, 8)
# a ladder leaning on them
LAD = turned(0, 12); 
for s in (-1, 1): R.box(V((2.2 + s * .21, 1.52, S1 - .75)), (.035, 3.05, .07), 'paint', (.42, .24, .09), .006, turned(0, 10))
[R.box((2.2, .25 + i * .28, S1 - 1.01 + (i * .28 + .25) * .176 + .0), (.40, .025, .075), 'paint', (.42, .24, .09), .004) for i in range(10)]; R.block(1.95, 2.45, S1 - 1.1, S1 - .4)
# --- sacks in their frame, sacks on the floor, a cage trolley
with put(R, at(-5.72, 0, 8.2, 90)):
    for y in (.95, .12): [R.pipe([(-1.5, y, s * .28), (1.5, y, s * .28)], .018, 'steel', (.6, .6, .55), 10) for s in (-1, 1)]
    for x in (-1.5, -.5, .5, 1.5): [R.cyl((x, 0, s * .28), (x, .95, s * .28), .018, 'steel', (.6, .6, .55), 10) for s in (-1, 1)]; R.pipe([(x, .95, -.28), (x, .95, .28)], .018, 'steel', (.6, .6, .55), 10)
    for i in range(3): sack(R, (-1 + i, .13, 0), .27, .82, ((.62, .55, .40), (.50, .46, .36), (.62, .55, .40))[i], 20 + i, tied=False); R.box((-1 + i, .80, .315), (.34, .16, .012), 'plastic', (.86, .80, .62), .002); text(R, ('3구역', '5구역', '반송')[i], (-1 + i, .80, .3215), Z, .075, DARK)
R.block(-6.1, -5.35, 6.65, 9.75)
for i, (x, z, r, h, t) in enumerate(((-5.6, 12.0, .30, .72, 1), (-5.1, 12.45, .27, .62, 1), (-5.75, 12.75, .29, .70, 1), (-4.95, 11.95, .25, .5, 1), (5.75, 7.0, .28, .70, 1), (5.2, 6.75, .26, .6, 1), (5.8, 7.65, .27, .66, 0))): sack(R, (x, 0, z), r, h, ((.62, .55, .40), (.54, .42, .26), (.42, .44, .36))[i % 3], 40 + i, g.uniform(0, 360), bool(t)); 
R.block(-6.2, -4.7, 11.7, 13.1); R.block(4.9, 6.2, 6.4, 8.0)
with put(R, at(5.78, 0, 10.4, 0)):
    R.box((0, .16, 0), (.86, .04, 1.3), 'paint', GREY, .006); [R.lathe((a * .36, .07, b * .55 - .015), Z, [(.06, 0), (.07, .005), (.07, .025), (.06, .03)], 'rubber', WHITE, 16) for a in (-1, 1) for b in (-1, 1)]
    for a in (-1, 1):
        for b in (-1, 1): R.cyl((a * .41, .18, b * .63), (a * .41, 1.7, b * .63), .014, 'steel', n=8)
    for y in (.5, .9, 1.3, 1.7): R.box((.41, y, 0), (.012, .012, 1.26), 'steel', r=0); [R.box((0, y, b * .63), (.82, .012, .012), 'steel', r=0) for b in (-1, 1)]
    for i in range(12): R.box((.41, .94, -.57 + i * .104), (.006, 1.5, .006), 'steel', r=0)
    for i in range(7): [R.box((-.33 + i * .11, .94, b * .63), (.006, 1.5, .006), 'steel', r=0) for b in (-1, 1)]
    for p, s, q in (((-.1, .18, -.3), (.52, .42, .5), 4), ((.05, .18, .32), (.46, .34, .48), -8), ((-.05, .60, -.32), (.40, .30, .42), 15), ((.02, .52, .28), (.50, .30, .40), 3), ((-.02, .90, -.26), (.34, .24, .3), -20), ((.0, .82, .30), (.36, .22, .34), 11)): parcel(R, p, s, q, g=g2)
R.block(5.33, 6.25, 9.7, 11.1)
# shelves with parcels against the wall behind the counter, a stool, a cap
for y in (.35, .85, 1.35, 1.85): R.box((5.95, y, 12.55), (.5, .03, 2.2), 'paint', WOOD, .005); x = 11.55; [parcel(R, (5.95 + g.uniform(-.05, .02), y + .016, 11.7 + k * .37), (g.uniform(.26, .36), g.uniform(.16, .36), g.uniform(.22, .30)), 90 + g.uniform(-8, 8), g=g2) for k in range(6) if g.random() < .82]
[R.box((5.95 + a * .23, 1.0, 12.55 + b * 1.1), (.04, 2.0, .05), 'paint', WOOD2, .004) for a in (-1, 1) for b in (-1, 0, 1)]; R.block(5.65, 6.25, 11.4, 13.7)
stool(R, -1.0, 7.25, (.30, .06, .04)); stool(R, -3.2, 7.3, (.30, .06, .04)); 
for x in (-3.6, -1.7, .2): R.box((x + .4, .74, 6.82), (.9, .10, .46), 'paint', WOOD2, .006) if False else None
R.box((.9, .74, 6.76), (.95, .20, .46), 'paint', WOOD2, .006); R.box((.9, .72, 6.97), (.80, .13, .02), 'paint', WOOD, .004)          # the drawer that was left open
for c, d in (((.9, .70, 7.12), (.80, .015, .30)), ((.9, .74, 7.27), (.82, .11, .016)), ((.5, .74, 7.12), (.016, .10, .30)), ((1.3, .74, 7.12), (.016, .10, .30))): R.box(c, d, 'paint', WOOD, .002)
for i in range(5): R.box((.60 + i * .15, .725, 7.12), (.012, .06, .28), 'paint', WOOD2, 0); [R.lathe((.55 + i * .15 + g.uniform(-.02, .02), .709 + k * .004, 7.05 + g.uniform(0, .14)), Y, [(.012, 0), (.012, .003)], 'steel', BRASS2, 8) for k in range(4)]
R.block(.4, 1.42, 6.5, 7.32); spot(R, 3, (.95, 0, 7.75), '창구 뒤 서랍: 우표와 잔돈', (.9, .75, 7.1))
# lamps of the hall: enamel shades, two of them still burning, one hanging by its cord; a tube post
for x, z, on, y, t in ((-3.6, 8.0, 0, 2.95, 0), (-.6, 7.9, 1, 2.95, 0), (3.6, 8.0, 0, 2.95, 0), (-3.4, 12.9, 1, 2.95, 0), (-.3, 10.2, 1, 2.98, 0), (3.9, 12.9, 1, 2.95, 0), (-4.6, 10.6, 0, 2.3, 24)): pendant(R, x, z, SH, y, bool(on), .30, tilt=t)
for y, z in ((3.62, 6.55), (3.45, 6.62)): R.pipe([(-SX + .3, y, 14.1), (-SX + .3, y, z), (2.9, y, z), (2.9, 2.9 - (y - 3.45), z), (2.9, 2.45, z)] if y > 3.5 else [(-SX + .3, y, 14.1), (-SX + .3, y, z), (1.6, y, z), (1.6, 2.6, z)], .055, 'steel', (.95, .75, .42), 14, bend=.22)
R.lathe((2.9, 2.45, 6.55), (0, -1, 0), [(.07, 0), (.075, .01), (.075, .12), (.05, .16)], 'steel', BRASS2, 18); R.lathe((1.6, 2.6, 6.62), (0, -1, 0), [(.07, 0), (.075, .01), (.075, .12), (.05, .16)], 'steel', BRASS2, 18)
tray(R, (-5.8, 3.72, 12.9), (5.8, 3.72, 12.9), .30, 6, .34, 2) if False else C.tray(R, (-6.0, 3.75, 13.3), (6.0, 3.75, 13.3), .3, 7, 3, .4)
for i in range(70): x, z = g.uniform(-5, 5), g.uniform(6.9, 13.6); letter(R, (x, .003 + g.random() * .002, z), g.uniform(0, 360), g=g)
# ================================================================ III. the postmaster
P0, P1, PX0, PX1, PH = 14.82, 19.4, -5.0, 1.4, 2.65; gate(R, DX, S1 - .02, P0 + .02, 1.0, 2.1, WOOD); R.floor(DX - .5, DX + .5, S1 - .1, P0 + .1)
nb = round((PX1 - PX0) / .16); [R.quad((PX0 + i * .16, 0, a), (PX0 + i * .16, 0, b), (PX0 + (i + 1) * .16, 0, b), (PX0 + (i + 1) * .16, 0, a), 'paint', tuple(c * q for c in WOOD)) for i in range(nb) for q in (g.uniform(.75, 1.15),) for a, b in ((P0, P0 + 1.3 + (i * 7 % 5) * .5), (P0 + 1.3 + (i * 7 % 5) * .5, P1))]
chamber(R, PX0, PX1, P0, P1, PH, [(.12, .95, WOOD, 'paint'), (1.03, 1.9, (.40, .46, .38), 'paint'), (1.9, PH, (.40, .46, .38), 'paint')], dict(near=[(DX, 1.0, 0, 2.1)]), w=.8, ceil=('panel', (.62, .58, .46)), seed=3, gone=.0, slack=.03, rail=(.99, .08, WOOD2), skirt=(.45, .32, .2)); R.floor(PX0, PX1, P0, P1)
# desk with the green lamp still burning
KX, KZ = -2.2, 18.55
with put(R, at(KX, 0, KZ, 180)):
    R.box((0, .755, 0), (1.9, .05, .85), 'paint', WOOD2, .012); R.box((0, .7815, .02), (1.2, .004, .56), 'plastic', (.05, .14, .09), .001); [R.box((s * .68, .37, 0), (.46, .72, .76), 'paint', WOOD, .008) for s in (-1, 1)]; [R.box((s * .68, .16 + j * .23, .388), (.40, .20, .02), 'paint', WOOD2, .006) for s in (-1, 1) for j in range(3)]; [R.box((s * .68, .16 + j * .23, .405), (.10, .02, .02), 'steel', BRASS2, .005) for s in (-1, 1) for j in range(3)]; R.box((0, .45, -.36), (.9, .54, .03), 'paint', WOOD, .004)
    R.lathe((-.62, .78, -.18), Y, [(.10, 0), (.105, .01), (.09, .02), (.02, .03), (.012, .05), (.012, .30)], 'steel', BRASS2, 26); R.pipe([(-.62, 1.08, -.18), (-.62, 1.13, -.18), (-.62, 1.13, -.10)], .010, 'steel', BRASS2, 8, bend=.03)
    P = [V((-.62, 1.10, -.05)) + V((0, math.sin(t) * .075, math.cos(t) * .095)) for t in (i * pi / 9 for i in range(10))]; R.loft([[p + X * x for p in P] for x in (-.15, .15)], 'glow' if False else 'plastic', (.02, .20, .10), (False, False), False); R.loft([[p * 1 + X * x - Y * .004 for p in P[::-1]] for x in (-.148, .148)], 'ceramic', (1.1, 1.1, 1.0), (False, False), False); R.lamp((-.75, 1.108, -.05), (-.49, 1.108, -.05), (0, -1, 0), .15, 'lamp', False)
    C.paper(R, .05, .784, .10, 3, 4); C.pen(R, .20, .789, .12, 50); [letter(R, (-.30 + g.uniform(-.05, .05), .787 + i * .0035, -.02 + g.uniform(-.05, .05)), g.uniform(-25, 25), g=g) for i in range(6)]; bundle(R, (.45, .782, -.14), 8, 14); bundle(R, (.70, .782, -.16), -6, 18); bundle(R, (.57, .782, .13), 88, 9); C.mug(R, -.35, .782, .24, POST); C.folder(R, .78, .782, .16, -12, (.12, .06, .03), .03)
R.block(KX - 1.0, KX + 1.0, KZ - .5, KZ + .48); C.chair(R, KX + .1, KZ - .85, 24, (.20, .055, .03), arms=True, high=False); spot(R, 4, (KX - 1.35, 0, KZ - .75), '국장의 책상: 답장을 쓰던 편지와 일지', (KX - .1, .8, KZ))
# a map with pins behind it, his coat, the stove, the bed, tea things
R.box((KX, 1.75, P1 - .045), (2.2, 1.15, .02), 'cloth', (.70, .62, .42), .003); [R.box((KX, 1.75 + s * .59, P1 - .05), (2.3, .05, .04), 'paint', WOOD2, .005) for s in (-1, 1)]; g3 = random.Random(8); Q = [(KX + g3.uniform(-1, 1), 1.75 + g3.uniform(-.5, .5)) for _ in range(26)]
for x, y in Q: R.lathe((x, y, P1 - .056), (0, 0, -1), [(.004, 0), (.004, .012), (.010, .014), (.010, .024), (0, .028)], 'plastic', g3.choice((POST, YEL, (.1, .3, .5))), 8, caps=(False, False))
C.line(R, [(x, y, P1 - .066) for x, y in sorted(Q)[::2]], (0, 0, -1), .005, 'cloth', (.7, .06, .03)); [C.line(R, [(KX + math.cos(t) * r * 1.7, 1.75 + math.sin(t) * r, P1 - .0565) for t in (i * pi / 24 for i in range(49))], (0, 0, -1), .003, 'plastic', (.30, .24, .14)) for r in (.15, .3, .45)]
with put(R, at(PX1 - .52, 0, 17.9, 0)):                    # bed along the right wall
    [R.box((0, .27, s * .98), (.92, .54 if s < 0 else .80, .05), 'paint', WOOD, .01) for s in (-1, 1)]; [R.box((s * .44, .30, 0), (.04, .16, 1.94), 'paint', WOOD, .008) for s in (-1, 1)]; R.box((0, .42, 0), (.84, .16, 1.90), 'cloth', (.80, .76, .66), .04, seg=3); C.pillow(R, 0, .49, .72, .56, .36, .13, 5, (.95, .92, .85)); C.crease(R, -.45, .43, -.95, .40, .53, (.16, .20, .15), .03, 5, .22, n=34, m=30) if False else C.crease(R, -.46, .44, -.93, .42, .535, (.14, .22, .17), .035, 5, 0, n=36, m=40)
R.block(PX1 - 1.02, PX1, 16.85, P1)
with put(R, at(PX0 + .50, 0, 18.7, 0)):                    # the stove, with its pipe
    R.lathe((0, .16, 0), Y, [(.24, 0), (.27, .02), (.27, .60), (.30, .62), (.30, .66), (.22, .68), (0, .69)], 'paint', (.05, .05, .055), 28, caps=(True, False)); [R.cyl((math.cos(a) * .2, 0, math.sin(a) * .2), (math.cos(a) * .2, .17, math.sin(a) * .2), .02, 'paint', DARK, 8) for a in (.8, 2.4, 3.9, 5.5)]; R.box((.0, .45, -.265), (.24, .22, .03), 'paint', (.04, .04, .045), .01); [R.box((-.075 + i * .05, .45, -.282), (.018, .13, .004), 'glow', WHITE, 0) for i in range(4)]; R.pipe([(0, .84, .14), (0, 2.0, .14), (0, 2.0, .7)], .06, 'steel', (.4, .39, .38), 16, bend=.14)
    R.lathe((-.02, .85, -.06), Y, [(.09, 0), (.115, .02), (.11, .09), (.06, .13), (.02, .14), (.014, .16), (0, .17)], 'steel', (.5, .5, .5), 22, caps=(True, False)); R.pipe([(-.10, .95, -.06), (-.10, 1.08, -.06), (.06, 1.08, -.06), (.06, .95, -.06)], .006, 'steel', n=7, bend=.04); A['posts'].append([PX0 + .5, 18.7, .34])
with put(R, at(PX0 + .20, 0, 16.4, 90)):                   # shelves of what he kept, and the coat beside
    [R.box((s * .75, 1.05, 0), (.035, 2.1, .32), 'paint', WOOD2, .005) for s in (-1, 1)]; [R.box((0, y, 0), (1.5, .03, .32), 'paint', WOOD, .005) for y in (.10, .52, .94, 1.36, 1.78, 2.09)]; [C.books(R, -.72, y + .016, .13, w_, i, h=(.2, .31)) for i, (y, w_) in enumerate(((.52, 1.3), (1.36, .8), (.94, .5)))]; [bundle(R, (-.55 + i * .28, .116 + k * .085, 0), 90 + g.uniform(-5, 5), 12) for i in range(5) for k in range(3)]; [bundle(R, (.05 + i * .28, .956 + k * .08, 0), 90 + g.uniform(-5, 5), 11) for i in range(3) for k in range(3 - i)]; parcel(R, (.35, 1.376, 0), (.4, .22, .26), 5); parcel(R, (-.3, 1.796, 0), (.5, .2, .26), -4); C.block(R, -.78, .78, -.2, .2)
for i, x in enumerate((-.9, -.55, -.2)): R.pipe([(x, 1.75, P0 + .03), (x, 1.72, P0 + .11), (x, 1.76, P0 + .12)], .007, 'steel', BRASS2, 7, bend=.02)
R.loft([[(-.9 + a * w, y, P0 + .10 + b * d + .015 * math.sin(a * 9 + y * 8)) for a, b in ((math.cos(t), math.sin(t)) for t in (-i * 2 * pi / 26 for i in range(26)))] for y, w, d in ((.55, .20, .055), (.60, .205, .06), (1.0, .185, .06), (1.35, .19, .065), (1.60, .17, .06), (1.70, .06, .04), (1.73, .03, .03))], 'cloth', (.03, .06, .16)); [R.lathe((-.9, 1.5 - i * .14, P0 + .175), Z, [(.011, 0), (.009, .005), (0, .006)], 'steel', BRASS2, 8, caps=(False, False)) for i in range(4)]
R.lathe((-.55, 1.70, P0 + .13), (0, -.25, 1), [(.105, 0), (.115, .01), (.12, .05), (.10, .07), (0, .075)], 'cloth', (.03, .06, .16), 24, caps=(True, False)); R.box((-.55, 1.62, P0 + .19), (.16, .008, .08), 'plastic', BLACK, .003, turned(0, 25)); R.box((-.2, 1.42, P0 + .12), (.36, .30, .12), 'plastic', (.32, .11, .035), .03); R.pipe([(-.36, 1.55, P0 + .10), (-.2, 1.76, P0 + .11), (-.04, 1.55, P0 + .10)], .010, 'plastic', (.25, .09, .03), 7, bend=.06)
pendant(R, -1.4, 16.5, PH, 2.1, True, .19, (.55, .5, .36)); R.deck(-3.4, -.6, 15.9, 17.4, .006, 'cloth', tint=(.34, .09, .05)); [R.box((-2.0, .008, z), (2.8, .004, .05), 'cloth', (.62, .5, .26), 0) for z in (16.02, 17.28)]
for i in range(16): letter(R, (g.uniform(-4, .2), .0095, g.uniform(15.2, 17.8)), g.uniform(0, 360), g=g)
R.lamp((PX0 + 1.6, PH - .012, 15.7), (PX0 + 2.6, PH - .012, 15.7), (0, -1, 0), .10, 'plastic', on=False)
for a, b, n in (((-SX + .05, .17, 6.6), (-SX + .05, .17, 14.0), X), ((SX - .05, .17, 6.6), (SX - .05, .17, 14.0), -X), ((HX - .05, .17, .4), (HX - .05, .17, 5.6), -X)): R.lamp(a, b, n, .016, 'red', False, on=False)
A['wish'] = ['제9 중계 우체국', '소포 / 등기 / 일반', '수취인 불명']
close(R, 'ruin_d', [(-4.2, 4.2, .4, 5.3, 0, 26), (-5.4, 5.6, 6.9, 9.3, 0, 26), (-5.4, 5.6, 11, 13.9, 0, 26), (-4.4, .3, 15, 18.3, 0, 22)],
      [[[.6, 1.62, .5], [-1.4, 1.35, 6]], [[2.9, 1.62, 5.0], [-4.4, 1.1, 1.8]], [[3.2, 1.7, 6.9], [-1.5, 1.2, 11.2]], [[-4.6, 1.75, 11.7], [4.5, 1.1, 12.8]], [[-1.9, 1.62, 15.1], [-2.3, 1.0, 19]], [[-1.7, 1.6, 8.9], [.2, 1.2, 10.3]], [[-.4, 1.6, 17.2], [-5, 1.1, 16.6]], [[-2.4, 1.6, 7.9], [4, 1.0, 9]]])
