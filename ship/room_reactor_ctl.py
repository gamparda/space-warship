"""Reactor control room, deck 3: sage green desks before a long slanted window on the reactor.   bash room_run.sh reactor_ctl   (photographs) or blender -b ... -- MODELS (bake)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from power_parts import *
R = Room(21); A = R.A; COST = spent(R) if os.environ.get('SPENT') else None; K = P(R, 7); X0, X1, Z1, H = -11., 11., 10.8, 3.3; WX, WY0, WY1 = 8.4, 1.12, 2.86; WAL, TEAK = (.23, .105, .042), (.34, .17, .07); G = 'steel'
# ------------------------------------------------------------------ floor, walls, ceiling
R.deck(X0, X1, 0, Z1, 0, 'floortile', tint=(1.5, 1.6, 1.42)); R.deck(X0, X1, 0, Z1, H, 'panel', up=False, tint=(1.15, 1.15, 1.08))
lo, mid, hi = (.10, .92, 'paint', SAGE, .024), (1.02, 2.42, 'paint', CREAM, .024), (2.48, H - .02, 'panel', (.8, .8, .74), .018); rail = (.93, 1.01, 'paint', WAL, .034); foot = (0, .09, 'steel', WHITE, .02)
K.lining((X0, 0), (X1, 0), (foot, lo, rail, mid, hi), [(-X0 - .58, -X0 + .58, 0, 2.2)]); K.lining((X1, 0), (X1, Z1), (foot, lo, rail, mid, hi)); K.lining((X0, Z1), (X0, 0), (foot, lo, rail, mid, hi))
K.lining((X1, Z1), (X0, Z1), (foot, (.10, .955, 'paint', SAGE, .024), (3.03, H - .02, 'paint', SAGE, .024)), [(X1 - WX, X1 + WX, WY0 - .1, WY1 + .1)]); K.door(1.0, 2.1, CREAM, SAGE)
for x0, x1 in ((X0, -WX - .1), (WX + .1, X1)): K.bx(((x0 + x1) / 2, 2.0, Z1 - .02), (x1 - x0 - .02, 1.9, .04), 'paint', SAGE, .006)
for x in (-7.3, -3.65, 3.65, 7.3): K.bx((x, H - .07, Z1 / 2), (.16, .14, Z1), 'paint', (.22, .27, .23), .010)
for z in (1.7, 4.4, 7.0, 9.4):
    for x in (-9.1, -5.5, -1.8, 1.8, 5.5, 9.1): R.lamp((x - 1.05, H - .008, z), (x + 1.05, H - .008, z), (0, -1, 0), .30)
for a, b in (((X0 + .03, .115, .3), (X0 + .03, .115, Z1 - .3)), ((X1 - .03, .115, .3), (X1 - .03, .115, Z1 - .3))): R.lamp(a, b, (1 if a[0] < 0 else -1, 0, 0), .018, 'red', False)
R.lamp((-WX, WY1 + .115, Z1 - .05), (WX, WY1 + .115, Z1 - .05), (0, 0, -1), .022, 'red', False)
# ------------------------------------------------------------------ the window, seven panes, leaning outwards at the head
def wp(x, y): return V((x, y, Z1 + .06 + (y - WY0) * .34))
for i in range(8):
    x = -WX + i * 2 * WX / 7; a, b = wp(x, WY0 - .04), wp(x, WY1 + .04); K.bx((a + b) / 2, (.11, (b - a).length, .16), 'paint', (.22, .27, .23), .012, Matrix.Rotation(math.atan(.34), 3, 'X')); [K.bolt(wp(x, WY0 + .1 + j * .3) - V((0, 0, .085)), (0, .3, -1), .011) for j in range(6)]
for y, d in ((WY0 - .05, .3), (WY1 + .05, .3)): K.bx((0, y, wp(0, y).z - .03), (2 * WX + .2, .12, d), 'paint', (.22, .27, .23), .012)
for i in range(7):                                       # gaskets
    a, b = -WX + i * 2.4 + .055, -WX + (i + 1) * 2.4 - .055; R.pipe([wp(a, WY0 + .02), wp(b, WY0 + .02), wp(b, WY1 - .02), wp(a, WY1 - .02), wp(a, WY0 + .02)], .014, 'rubber', WHITE, n=8, bend=.05); A.setdefault('glass', []).append([[round(q, 3) for q in wp(*p)] for p in ((a, WY0), (b, WY0), (b, WY1), (a, WY1))])
for i in (1, 5):                                         # lead shutters half run up, on their screws
    a = -WX + i * 2.4 + .08; R.cyl((a + .03, WY1 + .3, Z1 - .10), (a + .03, WY0, Z1 - .10), .014, 'steel', n=10); R.cyl((a + 2.21, WY1 + .3, Z1 - .10), (a + 2.21, WY0, Z1 - .10), .014, 'steel', n=10)
    with K.piece('Shutter%d' % i, (a + 1.12, WY1, Z1 - .10), 'lead shutter, runs down 1.5 m in an alarm'): [K.bx((a + 1.12, WY1 + .02 - j * .1, Z1 - .10), (2.18, .092, .04), 'paint', (.35, .37, .36), .008) for j in range(3)]; K.hazard((a + 1.12, WY1 - .21, Z1 - .122), (-1, 0, 0), (0, 1, 0), 2.1, .05)
# ------------------------------------------------------------------ what lies beyond: the reactor in its shaft
SZ, CX = 17.2, 0.; SH = 9.
R.wall((-13, SZ + 4.6), (-13, Z1 + 1.1), -5, SH, 'paint', (.20, .24, .28), cut=2.4); R.wall((13, Z1 + 1.1), (13, SZ + 4.6), -5, SH, 'paint', (.20, .24, .28), cut=2.4); R.wall((13, SZ + 4.6), (-13, SZ + 4.6), -5, SH, 'paint', (.26, .30, .34), cut=2.4); R.deck(-13, 13, Z1 + 1., SZ + 4.6, -5, 'paint', tint=(.1, .11, .12)); R.deck(-13, 13, Z1 + 1., SZ + 4.6, SH, 'paint', up=False, tint=(.1, .11, .12))
R.wall((-13, Z1 + 1.0), (13, Z1 + 1.0), -5, WY0 - .1, 'paint', (.2, .24, .28), cut=2.4)
R.lathe((CX, -5, SZ), (0, 1, 0), [(.85, 0), (.85, 14)], 'glow', n=40)
for y, r in ((-3, 1.7), (-.2, 1.55), (4.4, 1.55), (6.6, 1.8)): R.lathe((CX, y, SZ), (0, 1, 0), [(1.0, -.5), (r, -.5), (r + .1, -.4), (r + .1, .4), (r, .5), (1.0, .5), (1.0, -.5)], 'steel', (.75, .8, .85), 48, caps=(False, False)); K.bolts((CX, y + .5, SZ), (0, 1, 0), r - .1, 24, .035); R.lathe((CX, y, SZ), (0, 1, 0), [(r + .1, -.05), (r + .14, -.04), (r + .14, .04), (r + .1, .05)], 'glow', n=48, caps=(False, False))
for i in range(12): t = i * pi / 6; R.cyl((CX + .98 * math.cos(t), 0, SZ + .98 * math.sin(t)), (CX + .98 * math.cos(t), 4.2, SZ + .98 * math.sin(t)), .045, 'steel', (.5, .55, .6), n=10)   # rods and hoops before the light
for i in range(6): R.lathe((CX, .7 + i * .62, SZ), (0, 1, 0), [(.93, -.03), (1.05, -.028), (1.05, .028), (.93, .03), (.93, -.03)], 'steel', (.5, .55, .6), 40, caps=(False, False))
for i in range(12): K.bx((-12 + i * 2.18, 2, SZ + 4.5), (.10, 14, .16), 'paint', (.34, .40, .45), .01)
for y in (-1, 1.2, 3.4, 5.6): K.bx((0, y, SZ + 4.5), (26, .12, .12), 'paint', (.34, .40, .45), .01)
for i in range(8):                                       # coils that hold the light, and their feeds
    t = i * pi / 4 + .2; c, s = math.cos(t), math.sin(t); R.pipe([(CX + c * 1.75, 4.0, SZ + s * 1.75), (CX + c * 2.6, 3.4, SZ + s * 2.6), (CX + c * 2.6, .8, SZ + s * 2.6), (CX + c * 1.75, .2, SZ + s * 1.75)], .20, 'steel', COPPER, n=18, bend=.8, k=8); [R.lathe((CX + c * 2.6, y, SZ + s * 2.6), (0, 1, 0), [(.20, -.10), (.27, -.08), (.27, .08), (.20, .10)], 'paint', (.5, .52, .5), 18, caps=(False, False)) for y in (1.2, 2.1, 3.0)]
for y in (1.05, 5.6):                                    # galleries round it
    for r0, r1 in ((4.3, 5.2),): R.lathe((CX, y, SZ), (0, 1, 0), [(r0, 0), (r1, 0), (r1, .09), (r0, .09), (r0, 0)], 'steel', n=56, caps=(False, False))
    for k in (.55, 1.05): R.pipe([(CX + 4.32 * math.cos(t), y + k, SZ + 4.32 * math.sin(t)) for t in (i * pi / 28 for i in range(57))], .028, 'paint', YEL, n=8, bend=.01, k=1)
    for i in range(28): t = i * pi / 14; p = V((CX + 4.32 * math.cos(t), y, SZ + 4.32 * math.sin(t))); R.cyl(p, p + V((0, 1.05, 0)), .024, 'paint', YEL, n=8)
for x in (-11.2, -8.6, 8.6, 11.2):
    K.bx((x, 2, SZ + 3.9), (.7, 14, .7), 'paint', (.26, .30, .34), .05); R.lamp((x, -3, SZ + 3.52), (x, 7.5, SZ + 3.52), (0, 0, -1), .12, on=False)
for i, x in enumerate((-10., -9.5, 9.7, 10.2)): K.run([(x, -5, SZ + 3), (x, 3.2 + i * .2, SZ + 3), (x * .3, 3.2 + i * .2, SZ + 3), (x * .3, 3.2 + i * .2, SZ + 1.4)], .17, 'paint', ((.10, .30, .17), RED, (.4, .42, .42), BLUE)[i], fl=((0, .4), (0, .8), (1, .5)))
# ------------------------------------------------------------------ operators' desks: five bays on an arc before the window
def desk(w, kind):
    """a bay seen from the seat, which is on the +z side: front faces +z"""
    K.bx((0, .05, -.28), (w - .02, .10, .62), 'paint', DARK, .004); K.bx((0, .40, -.34), (w - .012, .60, .50), 'paint', SAGE, .012); [K.bx((q * w * .245, .40, -.082), (w * .47, .54, .018), 'paint', tuple(v * 1.08 for v in SAGE), .006) for q in (-1, 1)]; [R.cyl((q * .04, .56, -.072), (q * .04, .56, -.058), .016, 'steel', n=14) for q in (-1, 1)]
    [K.bx((-w * .25 + (j - 4) * .05, .24, -.071), (.03, .10, .004), 'paint', (.12, .15, .12), .001) for j in range(9)]
    for q in (-1, 1):                                    # cheeks, in one sweep from floor to hood
        S_ = [(0, 0), (.06, .0), (.06, .66), (.13, .74), (.13, .785), (-.24, .93), (-.36, 1.24), (-.60, 1.26), (-.60, 0)]; R.loft([[(q * w / 2 + o, y, z - .06) for z, y in S_] for o in (-.014, .014)], 'paint', WAL)
    al = math.atan2(.12, .36); T = Matrix.Rotation(al, 3, 'X'); K.bx((0, .845, -.13), (w - .03, .024, .385), 'paint', (.62, .66, .58), .004, T); R.cyl((-w / 2 + .02, .782, .062), (w / 2 - .02, .782, .062), .022, 'rubber', WHITE, n=14)
    be = math.atan2(.12, .31); K.bx((0, 1.085, -.36), (w - .03, .33, .024), 'paint', (.62, .66, .58), .004, Matrix.Rotation(-be, 3, 'X')); K.bx((0, 1.245, -.52), (w - .03, .02, .26), 'paint', WAL, .004); K.bx((0, .75, -.63), (w - .03, 1.0, .02), 'paint', SAGE, .004)
    sl = lambda x, k: V((x, .858 + (.5 - k) * .117, -.128 + (k - .5) * .365)); n1 = V((0, math.cos(al), math.sin(al))); u, v = V((1, 0, 0)), n1.cross(V((1, 0, 0)))
    up = lambda x, k: V((x, .945 + k * .29, -.306 - k * .112)); n2 = V((0, math.sin(be), math.cos(be))); v2 = V((0, math.cos(be), -math.sin(be)))
    K.keys(sl(-w * .44, .86), u, v, 9, 5, .024, (CREAM, CREAM, (.25, .3, .28), ORANGE)); K.toggles(sl(-w * .05, .80), u, v, 7, .036); K.toggles(sl(-w * .05, .52), u, v, 7, .036)
    for i in range(3):                                   # sliders in their slots, or big round knobs
        p = sl(w * .24 + i * .085, .5)
        if kind % 2: K.bx(p, (.012, .003, .22), 'plastic', BLACK, 0, T); K.bx(p + n1 * .012 + v * (.05 * i - .06), (.032, .022, .02), 'plastic', (RED, CREAM, CREAM)[i], .004, T)
        else: R.lathe(p, n1, [(.030, 0), (.031, .004), (.024, .008), (.022, .026), (.018, .029), (0, .029)], 'plastic', BLACK, 18); K.bx(p + n1 * .030 + v * .012, (.003, .001, .02), 'plastic', CREAM, 0, T)
    if kind == 2: K.screen(up(0, .5) + n2 * .012, n2, w * .62, .25, 'pwr'); [K.gauge(up(q * w * .4, .52) + n2 * .012, n2, .058, .5 + q * .2, (.4, .42, .4)) for q in (-1, 1)]
    elif kind in (1, 3): K.screen(up(-w * .2, .5) + n2 * .012, n2, w * .42, .25, ('sys', 'log')[kind // 2]); [K.gauge(up(w * (.12 + .15 * i), .66) + n2 * .012, n2, .050, K.r.uniform(.3, .8), (.4, .42, .4)) for i in range(3)]; [K.pilot(up(w * .07 + i * .045, .22) + n2 * .012, n2, ('glow', 'red', 'plastic', 'glow')[i % 4], CREAM, .010) for i in range(10)]
    else:
        for i in range(5): K.gauge(up((i - 2) * w * .17, .6) + n2 * .012, n2, .066, K.r.uniform(.25, .85), (.4, .42, .4)); K.bx(up((i - 2) * w * .17, .20) + n2 * .013, (.09, .018, .002), 'plastic', BLACK, 0, Matrix.Rotation(-be, 3, 'X'))
AR = 11.; CZ = 8.25; BAY = 1.86
for i in range(5):
    t = (i - 2) * BAY / AR; x, z = AR * math.sin(t), CZ - AR + AR * math.cos(t) + .55
    with K.put(x, 0, z, 180 + math.degrees(t)): desk(BAY, (0, 1, 2, 3, 4)[i])
    R.block(x - .8, x + .8, z - .02, z + .6); a = math.degrees(t); K.chair(x - math.sin(t) * .72 + (.10 if i == 3 else 0), z - math.cos(t) * .72, a + (34 if i == 3 else 0), (.50, .19, .06)); A['posts'].append([round(x - math.sin(t) * .72, 2), round(z - math.cos(t) * .72, 2), .2])
K.mug(3.0, .96 + .30, 8.62, (.62, .30, .12)); K.clip(-1.35, 1.262, 9.32, 12)
# ------------------------------------------------------------------ the duty engineer's place: a round step, a desk, the big key switch
DZ = 3.9; R.lathe((0, 0, DZ), (0, 1, 0), [(2.35, 0), (2.35, .15), (2.32, .17), (0, .17)], 'rubber', WHITE, 72); R.lathe((0, 0, DZ), (0, 1, 0), [(2.351, .02), (2.37, .025), (2.37, .06), (2.351, .065)], 'steel', BRASS, 72, caps=(False, False)); R.lamp((-.9, .09, DZ + 2.26), (.9, .09, DZ + 2.26), (0, 0, 1), .02, 'glow', False); A['step'] = [0, DZ, 2.35, .17]
K.railing([(1.0 + 1.1 * math.cos(t), DZ + 1.0 * math.sin(t)) for t in (-1.2, -.6, 0, .6, 1.2)], .95, .17, WAL, 1.2, False); K.railing([(-1.0 - 1.1 * math.cos(t), DZ + 1.0 * math.sin(t)) for t in (-1.2, -.6, 0, .6, 1.2)], .95, .17, WAL, 1.2, False)
with K.put(0, .17, DZ + 1.05, 180): desk(2.0, 2); K.bx((0, 1.262, -.50), (2.06, .012, .30), 'paint', TEAK, .003); K.mug(.62, 1.268, -.50, (.10, .22, .32)); K.clip(-.55, 1.268, -.50, 80)
R.block(-1.0, 1.0, DZ + 1.0, DZ + 1.7); K.chair(0, DZ + .28, 0, (.10, .10, .11), .17); A['posts'].append([0, DZ + .28, .22])
with K.put(1.62, .17, DZ + .95, 215):                     # pedestal: the lever that shuts the reactor down
    K.bx((0, .45, 0), (.34, .90, .30), 'paint', SAGE, .014); K.bx((0, .905, 0), (.38, .03, .34), 'paint', CREAM, .008); K.hazard((0, .9215, .13), (1, 0, 0), (0, 0, -1), .34, .04); K.hazard((0, .9215, -.13), (1, 0, 0), (0, 0, -1), .34, .04); K.bx((0, .925, 0), (.06, .014, .18), 'plastic', BLACK, .003)
    with K.piece('Scram', (0, .925, 0), 'swings 70 degrees about x: shuts the reactor down'): R.cyl((0, .92, -.02), (0, 1.17, -.09), .012, 'steel', n=12); R.cyl((-.07, 1.18, -.092), (.07, 1.18, -.092), .024, 'plastic', RED, n=16, e=.008)
    [K.pilot((q * .12, .92, .06), (0, 1, 0), m, WHITE, .016) for q, m in ((-1, 'glow'), (1, 'red'))]; R.pipe([(-.10, .4, .155), (-.10, .55, .185), (.10, .55, .185), (.10, .4, .155)], .006, 'steel', n=8, bend=.03)
A['posts'].append([1.62, DZ + .95, .22])
# ------------------------------------------------------------------ left wall: the circuit of the whole plant drawn on enamel, with real lamps and dials in it
with K.put(X0 + .03, 0, 5.4, 90):
    W_ = 7.6; K.bx((0, 1.62, .05), (W_, 1.76, .10), 'paint', (.60, .63, .54), .010); [K.bx((-W_ / 2 + (i + .5) * W_ / 5, 1.62, .105), (W_ / 5 - .012, 1.72, .012), 'paint', (.66, .69, .60), .004) for i in range(5)]; [K.bolt((-W_ / 2 + i * W_ / 5 + q, y, .111), (0, 0, 1), .009) for i in range(5) for q in (.05, W_ / 5 - .05) for y in (.80, 2.44)]
    f = .1125; ln = lambda pts, c, w=.028: [K.bx(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, f + .002), (abs(a[0] - b[0]) + w, abs(a[1] - b[1]) + w, .005), 'paint', c, 0) for a, b in zip(pts, pts[1:])]
    def sym(x, y, w, h, c): K.bx((x, y, f + .005), (w, h, .012), 'paint', c, .003); K.bx((x, y, f + .012), (w - .04, h - .04, .004), 'paint', CREAM, 0)
    ln([(-2.9, 1.9), (-1.2, 1.9), (-1.2, 2.2), (1.3, 2.2), (1.3, 1.9), (3.2, 1.9)], RED); ln([(-2.9, 1.3), (-1.7, 1.3), (-1.7, 1.0), (2.2, 1.0), (2.2, 1.3), (3.2, 1.3)], BLUE); ln([(-1.2, 1.9), (-1.2, 1.0)], RED); ln([(.2, 2.2), (.2, 1.0)], (.10, .30, .17)); ln([(2.2, 1.9), (2.2, 1.3)], ORANGE); ln([(-2.9, 1.6), (-3.5, 1.6), (-3.5, 2.3), (-2.2, 2.3)], YEL)
    sym(-2.9, 1.6, .56, .9, SAGE); sym(-1.2, 1.5, .34, .34, RED); sym(.2, 1.6, .5, .42, (.10, .30, .17)); sym(2.2, 1.6, .42, .34, ORANGE); sym(3.2, 1.6, .4, .8, BLUE); R.lathe((-2.9, 1.6, f + .01), (0, 0, 1), [(.17, 0), (.17, .01), (.15, .013)], 'glow', n=28)
    for x, y, v in ((-2.9, 2.18, .6), (-1.2, 1.5, .7), (.2, 1.6, .45), (2.2, 1.6, .3), (3.2, 1.75, .62), (3.2, 1.42, .5), (-.5, 2.36, .55), (.9, 2.36, .4), (-.5, .92, .3)): K.gauge((x, y, f + .01), (0, 0, 1), .085, v, (.4, .42, .4))
    for i in range(26): x = -2.2 + (i % 13) * .38; y = (1.9 if i < 13 else 1.0) + .09; K.pilot((x, y if abs(x - .2) > .1 else y + .05, f), (0, 0, 1), ('glow', 'glow', 'red', 'plastic')[K.r.randrange(4)], CREAM, .011)
    for i in range(11): x = -2.0 + i * .42; R.lathe((x, (1.0, 2.2)[i % 2] if -1.2 < x < 1.3 else 1.0, f + .003), (0, 0, 1), [(.030, 0), (.030, .008), (.022, .010), (.018, .024), (0, .025)], 'plastic', BLACK, 14)
    K.bx((0, .69, .16), (W_, .035, .30), 'paint', WAL, .006); K.bx((0, 2.54, .10), (W_, .05, .20), 'paint', WAL, .006); R.lamp((-W_ / 2 + .2, 2.512, .15), (W_ / 2 - .2, 2.512, .15), (0, -1, -.4), .04, frame=False); [K.bx((x, .36, .12), (.05, .64, .20), 'paint', WAL, .005) for x in (-3.7, -1.9, 0, 1.9, 3.7)]
    K.clip(-2.4, .708, .17, 90); K.mug(2.9, .708, .18, CREAM)
    for i in range(14): K.bx((.6 + i * .036, .708 + .11, .14), (.030, .22 + .02 * (i % 3), .20), 'plastic', ((.35, .06, .04), SAGE, (.12, .2, .32), CREAM)[i % 4], .003); K.bx((.6 + i * .036, .84, .2405), (.018, .05, .001), 'cloth', (1.1, 1.1, 1), 0)
R.block(X0, X0 + .38, 1.6, 9.2)
# ------------------------------------------------------------------ right wall: relay racks, one of them open; the place for keys and cards
for i in range(8):
    z = 2.1 + i * .82
    with K.put(X1 - .68, 0, z, -90):
        if i != 3: K.cabinet(.80, 2.12, .62, SAGE if i % 2 else (.46, .55, .47), 1, True, WAL, 4); [K.bx((0, 1.36 + j * .11, .008), (.56, .085, .008), 'plastic', (.10, .12, .11), .002) for j in range(3)]; [K.pilot((-.22 + q * .049, 1.36 + j * .11, .012), (0, 0, 1), 'glow' if K.r.random() < .5 else 'plastic', (.3, .28, .2), .006) for j in range(3) for q in range(10)]
        else:                                            # the open one: shelves of relays, cables combed down the side
            [K.bx(c, d, 'paint', (.46, .55, .47), .004) for c, d in (((-.385, 1.06, -.3), (.02, 2.1, .60)), ((.385, 1.06, -.3), (.02, 2.1, .60)), ((0, 2.10, -.3), (.79, .02, .60)), ((0, .06, -.3), (.79, .10, .60)), ((0, 1.06, -.59), (.79, 2.1, .02)))]
            for j in range(6):
                y = .28 + j * .31; K.bx((0, y, -.26), (.75, .012, .40), 'steel', r=.002)
                for q in range(9): x = -.33 + q * .076; K.bx((x, y + .075, -.13), (.058, .125, .09), 'plastic', (.62, .58, .45) if (q * 7 + j * 3) % 5 else (.5, .1, .05), .004); R.cyl((x, y + .13, -.085), (x, y + .13, -.078), .008, 'steel', n=8); R.pipe([(x + .015, y + .015, -.085), (x + .015, y - .03, -.04), (x + .06, y - .05, -.035)], .003, 'rubber', (9, 2, 1) if q % 2 else (2, 4, 7), n=5, bend=.02, k=2)
            for q in range(12): R.pipe([(.36 - (q % 4) * .009, 1.98, -.04 - (q // 4) * .009), (.36 - (q % 4) * .009, .16, -.04 - (q // 4) * .009)], .004, 'rubber', ((9, 2, 1), (2, 4, 7), (8, 7, 5), WHITE)[q % 4], n=6)
            with K.put(-.39, 0, .0, -112): K.bx((.39, 1.10, .0), (.76, 2.02, .022), 'paint', (.48, .57, .49), .005); K.bx((.40, 1.35, .013), (.30, .42, .003), 'cloth', (1.15, 1.13, 1.0), 0); [K.bx((.40 + (j % 2) * .02, 1.50 - j * .035, .015), (.22, .004, .0005), 'plastic', BLACK, 0) for j in range(9)]
R.block(X1 - .70, X1, 1.65, 8.35); K.toolbox(X1 - 1.15, 0, 4.15, 70); K.spanner(X1 - 1.25, 0, 3.75, 30); K.mug(X1 - 1.05, 0, 5.0, (.62, .30, .12))
# ------------------------------------------------------------------ beside the door: coffee, coats, the clock
with K.put(3.6, 0, .03, 0):
    K.cabinet(1.7, .88, .02, WAL, 1, False, DARK, 0, False, False); K.bx((0, .47, .26), (1.7, .78, .50), 'paint', WAL, .008); [K.bx((-.56 + i * .56, .50, .514), (.54, .66, .018), 'paint', TEAK, .005) for i in range(3)]; [R.pipe([(-.56 + i * .56 - .05, .76, .522), (-.56 + i * .56 - .05, .76, .548), (-.56 + i * .56 + .05, .76, .548), (-.56 + i * .56 + .05, .76, .522)], .005, 'steel', BRASS, n=8, bend=.01, k=3) for i in range(3)]; K.bx((0, .885, .26), (1.76, .035, .56), 'stone', WHITE, .006)
    K.bx((-.5, 1.10, .20), (.32, .40, .30), 'steel', r=.014); K.bx((-.5, 1.12, .353), (.26, .20, .006), 'plastic', BLACK, .002); K.pilot((-.58, 1.25, .35), (0, 0, 1), 'red', WHITE, .008); K.bx((-.5, .94, .40), (.26, .02, .14), 'steel', r=.003); R.lathe((-.5, .952, .41), (0, 1, 0), [(.05, 0), (.068, .01), (.072, .07), (.05, .12), (.053, .135)], 'ceramic', (.12, .06, .03), 24); R.cyl((-.5, 1.08, .37), (-.5, 1.12, .37), .02, 'steel', n=12)
    [K.mug(-.12 + i * .11, .903, .20 + .1 * (i % 2), (CREAM, (.62, .30, .12), (.10, .22, .32), SAGE)[i], False) for i in range(4)]; R.lathe((.5, .903, .26), (0, 1, 0), [(.09, 0), (.12, .006), (.15, .05), (.148, .052), (.11, .012), (0, .010)], 'ceramic', CREAM, 30); [R.lathe((.5 + q[0], .93 + q[2], .26 + q[1]), (.2, 1, .1), [(.012, -.035), (.034, -.018), (.037, 0), (.032, .022), (.010, .033)], 'plastic', q[3], 16) for q in ((-.05, 0, .01, (.6, .10, .03)), (.045, .03, .01, (.62, .32, .04)), (.01, -.05, .012, (.35, .5, .06)), (.0, .01, .06, (.6, .12, .03)))]
    K.bx((.1, 1.95, .10), (1.0, .026, .22), 'paint', TEAK, .004); [R.lathe((-.3 + i * .1, 1.963, .10), (0, 1, 0), [(.036, 0), (.038, .004), (.038, .10), (.03, .12), (.03, .13)], 'steel' if i % 2 else 'plastic', (BRASS, SAGE)[i % 2], 18) for i in range(7)]
R.block(2.7, 4.5, 0, .62)
with K.put(-3.4, 0, .03, 0):
    K.bx((0, 1.72, .02), (1.6, .09, .03), 'paint', TEAK, .006)
    for i in range(5): x = -.62 + i * .31; R.pipe([(x, 1.72, .035), (x, 1.70, .085), (x, 1.745, .10)], .008, 'steel', BRASS, n=8, bend=.02)
    for x, c in ((-.62, (.50, .19, .06)), (0, (.20, .26, .22)), (.31, (.55, .52, .42))):              # jackets
        L = []
        for y, w, d in ((1.70, .03, .02), (1.67, .10, .05), (1.62, .20, .075), (1.45, .225, .10), (1.2, .23, .11), (1.0, .25, .12), (.92, .255, .115)): L.append([(x + math.cos(t) * w * (1 + .05 * math.sin(7 * t + y * 9)), y, .10 + math.sin(t) * d * (1 + .16 * math.sin(9 * t + y * 4))) for t in (i * pi / 20 for i in range(40))])
        R.loft(L, 'cloth', c); [R.pipe([(x + q * .19, 1.60, .10), (x + q * .25, 1.3, .13), (x + q * .235, 1.0, .15)], .045, 'cloth', c, n=12, bend=.1) for q in (-1, 1)]
    K.bx((0, .40, .22), (1.6, .04, .36), 'paint', TEAK, .008); [K.bx((q * .66, .20, .22), (.04, .38, .30), 'steel', r=.004) for q in (-1, 1)]; [R.loft([[(x0 + sx * math.cos(t), y, zc + sz * math.sin(t)) for t in (i * pi / 12 for i in range(24))] for y, sx, sz, zc in ((0, .045, .13, .24), (.03, .048, .135, .24), (.07, .043, .11, .23), (.12, .040, .055, .17), (.26, .045, .055, .165), (.262, .030, .04, .165))], 'rubber', (2, 1.6, 1.2)) for x0 in (-.42, -.31)]
R.block(-4.25, -2.55, 0, .44); K.gauge((0, 2.72, .035), (0, 0, 1), .17, .3, BRASS); K.extinguisher(-1.15, .12, .03); K.extinguisher(X1 - .05, .12, 9.3, -90)
K.screen((6.3, 1.72, .07), (0, 0, 1), 1.5, .84, 'tac'); R.sign('alarm', (6.3, 2.32, .025), (0, 0, 1), w=.4); R.sign('id', (1.0, 1.75, .025), (0, 0, 1), w=.24)
for x in (-7.6, 8.9): R.lathe((x, 2.75, .09), (0, -1, 0), [(.07, -.06), (.07, 0), (.055, .004)], 'paint', DARK, 22); R.lathe((x, 2.746, .09), (0, -1, 0), [(.048, 0), (.048, .05), (.036, .075), (0, .082)], 'red', n=18); K.bx((x, 2.80, .045), (.06, .06, .09), 'steel', r=.004); A['beacons'].append([x, 2.66, .10])
with K.put(-7.4, 0, .03, 0):                              # file drawers and a pin board above
    for i in range(4):
        x = -1.05 + i * .70; K.bx((x, .55, .26), (.68, 1.10, .50), 'paint', (.40, .48, .41), .008)
        for j in range(4): K.bx((x, .16 + j * .265, .515), (.64, .25, .014), 'paint', SAGE, .004); K.bx((x, .20 + j * .265, .530), (.14, .035, .016), 'steel', r=.004); K.bx((x, .245 + j * .265, .524), (.10, .035, .003), 'cloth', (1.1, 1.1, 1), 0)
    K.bx((0, 1.75, .02), (2.2, .95, .03), 'cloth', (.42, .25, .12), .004); [K.bx((0, y, .025), (2.24, .03, .04), 'paint', TEAK, .003) for y in (1.27, 2.23)]; [K.bx((x, 1.75, .025), (.03, .98, .04), 'paint', TEAK, .003) for x in (-1.11, 1.11)]
    for i in range(13): x, y = -.92 + (i % 7) * .30 + K.r.uniform(-.03, .03), (2.0 if i < 7 else 1.56) + K.r.uniform(-.05, .05); K.bx((x, y, .0375 + i * .0003), (.19 + .03 * (i % 2), .26, .001), 'cloth', ((1.2, 1.2, 1.12), (1.1, 1., .6), (1.2, 1.2, 1.15), (.7, .95, 1.1))[i % 4], 0, Matrix.Rotation(K.r.uniform(-.08, .08), 3, 'Z')); R.lathe((x, y + .11, .038), (0, 0, 1), [(.008, 0), (.008, .008), (0, .010)], 'plastic', (RED, BLUE, YEL)[i % 3], 8)
    [K.bx((x, 1.10 + .13, .2), (.30, .26, .30), 'plastic', c, .006) for x, c in ((-1.0, (.62, .50, .34)), (.95, (.62, .50, .34)))]
R.block(-8.85, -5.95, 0, .57)
for x in (-9.0, 9.0): K.tray((x, H - .22, .1), (x, H - .22, Z1 - .1), .42, 10, drop=.16)
K.run([(X0 + .16, H - .24, .04), (X0 + .16, H - .24, Z1 - .04)], .05, 'paint', (.10, .30, .17), fl=((0, .3), (0, .7)), clamp=((0, .15), (0, .5), (0, .85))); K.run([(X0 + .30, H - .22, .04), (X0 + .30, H - .22, Z1 - .04)], .03, 'paint', RED, clamp=((0, .15), (0, .5), (0, .85)))
for s_, x, z, w, t in (('spot1', -4, 6.6, 1.2, 30), ('spot2', 2.5, 6.9, 1., 80), ('spot1', 8.6, 5.2, 1.2, 10), ('spot2', 0, 1.2, 1., 150)): R.sign(s_, (x, 0, z), (0, 1, 0), (0, 0, -1), w, .0015, t)
A['posts'] += [[-2.05, DZ, .1], [2.05, DZ, .1]]; R.floor(X0, X1, 0, Z1); A['wish'] = ['원자로 제어실', '비상 정지 (SCRAM)', '1차 냉각', '2차 냉각', '노심 온도', '중성자속', '격납 차폐문', '열쇠함']
A['views'] = [[[-.3, 1.75, .5], [0, 1.35, 9]], [[0, 1.75, 5.9], [.3, 1.5, 14]], [[7.6, 1.7, 1.2], [-6, 1.2, 8.5]], [[-6.2, 1.65, 5.6], [-11, 1.4, 5.2]], [[7.4, 1.65, 5.6], [11, 1.1, 3.9]], [[-2.0, 1.65, 7.4], [1.6, .9, 8.8]]]
if COST: print('SPENT', sum(COST.values()), COST.most_common(22))
bake(R, 'reactor_ctl', os.path.abspath(sys.argv[sys.argv.index('--') + 1]), eyes(X0, X1, 0, Z1, H, avoid=[(X0, X0 + .5, 1.5, 9.3), (X1 - .8, X1, 1.5, 8.5), (-1.1, 1.1, 4.8, 5.8), (-5, 5, 7.9, 9.6)]))
