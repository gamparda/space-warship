"""Escape pod room, deck 1: six launch tubes in a row, two pods standing open."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_deck1 import *
R = Room(25); A = R.A; X0, X1, D, H = -9., 9., 12., 3.4; ZB = 7.0; YC = 1.42; PX = [-7.35 + i * 2.94 for i in range(6)]; LOW, HI, FR = (.46, .10, .03), (.70, .68, .62), (.10, .11, .125)
R.deck(X0, X1, 0, ZB + .3, 0, 'rubber'); R.deck(X0, X1, 0, ZB + .3, H, 'panel', up=False, tint=(.55, .56, .58)); R.floor(X0, X1, .02, ZB); R.floor(-.5, .5, -.4, .1)
BD = [(.12, .95, LOW, 'paint'), (1.05, 2.25, HI, 'paint'), (2.28, H, HI, 'paint')]
for a, b, h in (((X0, 0), (X1, 0), [(8.5, 9.5, 0, 2.1)]), ((X1, 0), (X1, ZB + .3), []), ((X0, ZB + .3), (X0, 0), [])): panels(R, a, b, BD, h, w=1.4); rail_strip(R, a, b, 1.0, .09, NAVY, holes=h); rail_strip(R, a, b, .06, .12, WHITE, 'steel', holes=h)
surround(R, 'x', 0, -.22, .02, tint=LOW); leaf(R, 'SlideA', 'x', 0, -.10, 1.0, 2.1, HI, LOW)
# ---------------------------------------------------------------- the launch wall: a thick plate with six round mouths
def disc_plate(cx, w, r, z, y0, y1, mat, tint, n=48):
    """square plate with a round hole, facing -z"""
    out, inn = [], []
    for i in range(n):
        t = i * 2 * pi / n; c, s = math.cos(t), math.sin(t); k = min((w / 2) / max(abs(c), 1e-6), ((y1 - YC) if s > 0 else (YC - y0)) / max(abs(s), 1e-6)); out.append((cx + c * k, YC + s * k, z)); inn.append((cx + c * r, YC + s * r, z))
    R.add(out + inn, [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)], mat, tint, smooth=False)
    for t in (math.atan2(y1 - YC, w / 2), math.atan2(y1 - YC, -w / 2), math.atan2(y0 - YC, w / 2), math.atan2(y0 - YC, -w / 2)): pass
for i, cx in enumerate(PX):
    disc_plate(cx, 2.94, 1.18, ZB, 0, H, 'paint', FR); R.lathe((cx, YC, ZB - .06), Z, [(1.18, .40), (1.14, .06), (1.14, .02), (1.18, 0), (1.32, 0), (1.34, .02), (1.34, .062)], 'steel', n=56, caps=(False, False))
    for j in range(20): t = j * pi / 10 + .1; bolt(R, (cx + math.cos(t) * 1.25, YC + math.sin(t) * 1.25, ZB - .06), -Z, .015, .014)
    for j in range(24):                                   # warning teeth round the mouth
        t0, t1 = j * pi / 12, (j + .5) * pi / 12; P = lambda t, r: (cx + math.cos(t) * r, YC + math.sin(t) * r, ZB - .003); (R.quad(P(t0, 1.35), P(t0, 1.41), P(t1, 1.41), P(t1, 1.35), 'paint', YEL)) if YC - 1.41 > 0 or math.sin(t0) > -.98 else None
    R.lathe((cx, YC, ZB + .30), Z, [(1.32, 0), (1.32, 5.0), (0, 5.0)][::-1], 'paint', (.05, .055, .06), 48, caps=(False, False))
    for q in (-1, 1): R.box((cx + q * 1.44, H / 2, ZB - .06), (.10, H, .14), 'paint', LOW, .010)
R.floor(X0, X1, ZB - .05, ZB + .02)
# ---------------------------------------------------------------- pods
def pod(i, cx, state):
    with put(R, at(cx, YC, ZB + .10)):
        ro, ri, rh, L = 1.08, .97, .74, 4.3; prof = [(0, L), (.55, L - .02), (.86, L - .22), (ro, L - .8), (ro, .26), (ro - .03, .10), (ro - .12, .0), (rh + .05, -.02), (rh, .0), (rh, .16), (ri - .06, .18), (ri, .26), (ri, L - .85), (.78, L - .32), (0, L - .15)]
        R.lathe((0, 0, 0), Z, prof[:6], 'paint', (.78, .76, .70), 48, caps=(False, False)); R.lathe((0, 0, 0), Z, prof[5:10], 'paint', (.80, .34, .05), 48, caps=(False, False)); R.lathe((0, 0, 0), Z, prof[9:], 'plastic', (.58, .60, .60), 48, caps=(False, False))
        for j in range(16): t = j * pi / 8; dot(R, (math.cos(t) * .90, math.sin(t) * .90, -.012), -Z, .013)
        R.lathe((0, 0, -.02), -Z, [(rh + .045, 0), (rh + .045, .02), (rh + .01, .025), (rh + .002, .0)], 'rubber', n=48, caps=(False, False))
        if state == 'shut':
            R.lathe((0, 0, -.03), -Z, [(rh + .03, 0), (rh + .03, .05), (rh - .02, .075), (.36, .10), (.34, .085)], 'paint', (.80, .34, .05), 48, caps=(False, False)); R.lathe((0, .0, -.115), -Z, [(.36, -.02), (.36, .02), (.30, .035), (.27, .01)], 'steel', n=36, caps=(False, False)); R.lathe((0, 0, -.118), -Z, [(.275, 0), (.15, .02), (0, .028)], 'ceramic', (.03, .05, .06), 32, caps=(False, False))
            for j in range(12): t = j * pi / 6 + .13; bolt(R, (math.cos(t) * .33, math.sin(t) * .33, -.150), -Z, .009)
            for j in range(3): t = j * 2.094 + .52; e = V((math.cos(t), math.sin(t), 0)); R.cyl(e * .40 - Z * .125, e * .80 - Z * .10, .020, 'steel'); R.box(e * .82 - Z * .07, (.09, .09, .10), 'steel', r=.012)
            R.pipe([(-.46, -.48, -.10), (-.46, -.48, -.17), (.46, -.48, -.17), (.46, -.48, -.10)], .016, 'steel', n=10, bend=.04)
        else:                                             # hatch swung up on two arms
            with put(R, at(0, rh + .06, -.10, 0, 74)):
                R.lathe((0, rh, 0), -Z, [(0, -.03), (rh - .05, -.03), (rh + .02, 0), (rh + .02, .05), (rh - .02, .075), (.36, .10), (.34, .085)], 'paint', (.80, .34, .05), 48, caps=(False, False)); R.lathe((0, rh, -.08), -Z, [(.36, -.01), (.36, .03), (.28, .035), (0, .034)], 'steel', n=32, caps=(False, False)); R.lathe((0, rh, .03), Z, [(rh - .06, 0), (rh - .10, .03), (0, .03)], 'plastic', (.58, .60, .60), 40, caps=(False, False))
            for q in (-1, 1): R.cyl((q * .55, .45, .02), (q * .50, .98, -.62), .017, 'steel'); R.cyl((q * .55, .45, .02), (q * .525, .72, -.30), .028, 'paint', FR)
        # inside: a floor, six seats facing each other, harnesses, lamp ring, stores at the back
        R.box((0, -.66, 1.9), (1.30, .03, 3.2), 'rubber', r=.004); R.box((0, -.643, 1.9), (.36, .006, 3.1), 'steel', r=.001); R.lamp((-.18, .90, .5), (-.18, .90, 3.0), (.1, -1, 0), .06, on=state != 'shut'); R.lamp((.18, .90, .5), (.18, .90, 3.0), (-.1, -1, 0), .06, on=False)
        if state != 'shut':
            for q in (-1, 1):
                for k in range(3):
                    with put(R, at(q * .66, -.64, .78 + k * .80, 90 if q < 0 else -90)):      # local z looks to the middle
                        R.box((0, .20, .02), (.44, .10, .34), 'steel', r=.010); R.box((0, .31, .06), (.50, .12, .40), 'cloth', (.08, .12, .22), .045, seg=4); R.box((0, .68, -.10), (.48, .66, .12), 'cloth', (.08, .12, .22), .045, Matrix.Rotation(-.10, 3, 'X'), 4); R.box((0, 1.07, -.05), (.28, .18, .11), 'cloth', (.62, .20, .04), .04, Matrix.Rotation(-.1, 3, 'X'), 4)
                        for s in (-1, 1): R.pipe([(s * .13, 1.02, -.02), (s * .14, .80, -.02), (s * .10, .52, .06), (s * .03, .40, .16)], .013, 'cloth', (.80, .42, .04), n=6, bend=.05); R.box((s * .24, .42, .08), (.05, .06, .30), 'rubber', r=.018)
                        R.lathe((0, .40, .18), Y, [(.04, 0), (.045, .005), (.045, .02), (.03, .026)], 'steel', n=16)
            R.box((0, .05, 3.35), (1.10, 1.1, .10), 'plastic', (.45, .47, .47), .03); [(R.box((x, y, 3.29), (.30, .28, .04), 'plastic', t, .015), R.box((x, y - .06, 3.265), (.12, .025, .02), 'steel', r=.004)) for x, y, t in ((-.34, .30, RED), (0, .30, (.6, .62, .6)), (.34, .30, (.6, .62, .6)), (-.34, -.06, (.6, .62, .6)), (.34, -.06, OLIVE))]; R.box((0, -.05, 3.29), (.28, .20, .03), 'plastic', BLACK, .008); R.box((0, -.05, 3.272), (.24, .15, .003), 'glow', r=0); [R.pipe([(x, .62, .5), (x, .56, .7), (x, .56, 2.8), (x, .62, 3.0)], .012, 'plastic', YEL, n=8, bend=.05) for x in (-.42, .42)]
for i, cx in enumerate(PX): pod(i, cx, 'open' if i in (2, 4) else 'shut')
# steps up to every mouth, the sill bar, a panel with a pull handle on each pier between them
for i, cx in enumerate(PX):
    R.box((cx, .10, ZB - .52), (1.3, .20, .34), 'paint', FR, .012); R.box((cx, .30, ZB - .25), (1.3, .60, .26), 'paint', FR, .012); [R.box((cx, y, z), (1.24, .012, d), 'rubber', r=.003) for y, z, d in ((.205, ZB - .52, .30), (.605, ZB - .25, .22))]; [R.box((cx, y, z), (1.3, .03, .02), 'paint', YEL, .004) for y, z in ((.19, ZB - .69), (.59, ZB - .382))]; R.block(cx - .65, cx + .65, ZB - .70, ZB)
    R.box((cx, 2.98, ZB - .10), (1.10, .34, .20), 'paint', (.13, .14, .16), .015); R.box((cx, 2.98, ZB - .203), (1.02, .26, .01), 'plastic', BLACK, .003); R.sign('n%d' % (i + 1), (cx - .36, 2.98, ZB - .209), -Z, w=.22); [R.box((cx - .10 + j * .13, 2.98, ZB - .210), (.09, .07, .006), 'glow' if not (i == 4 and j > 1) else 'red', r=.002) for j in range(4)]
    q = -1 if i % 2 else 1
for i in range(5):
    x = (PX[i] + PX[i + 1]) / 2
    with put(R, at(x, 0, ZB - .02, 180)):
        R.box((0, 1.35, .12), (.20, .62, .12), 'paint', (.55, .55, .52), .010); R.box((0, 1.48, .185), (.15, .20, .012), 'plastic', BLACK, .003); [R.box((0, 1.54 - j * .04, .193), (.11, .012, .003), 'glow' if j < 3 else 'red', r=0) for j in range(4)]; R.pipe([(-.06, 1.26, .18), (-.06, 1.26, .25), (.06, 1.26, .25), (.06, 1.26, .18)], .012, 'paint', RED, n=10, bend=.03); [R.lathe((x_, 1.13, .18), Z, [(.018, 0), (.018, .01), (.012, .015), (0, .016)], 'plastic', c, 14) for x_, c in ((-.05, (.1, .5, .15)), (.05, RED))]
        run(R, [(-.05, 1.66, .12), (-.05, H, .12)], .016, WHITE, 'steel', .5); run(R, [(.05, 1.66, .12), (.05, H, .12)], .016, (.45, .10, .06), hold=.5); run(R, [(0, 1.04, .12), (0, .02, .12)], .022, FR, hold=.5)
R.lamp((X0, H - .06, ZB - .16), (X1, H - .06, ZB - .16), (0, -.7, -1), .024, 'red', False)
# ---------------------------------------------------------------- floor: lanes to the mouths, hazard line, worn paths
hazard(R, (X0 + .1, ZB - .95), (X1 - .1, ZB - .95), .001)
for i, cx in enumerate(PX): R.box((cx, .0015, 3.6), (.07, .003, 4.6), 'paint', YEL, 0); R.sign('n%d' % (i + 1), (cx, .0035, 5.55), Y, Z, .42); [R.add([(cx - .16, .0034, z), (cx, .0034, z + .16), (cx + .16, .0034, z), (cx + .16, .0034, z - .07), (cx, .0034, z + .09), (cx - .16, .0034, z - .07)], [[0, 1, 4, 5], [1, 2, 3, 4]], 'paint', YEL, smooth=False) for z in (2.4, 4.4)]
for n_, x, z, w, t in (('spot1', -2., 3., 1.3, 20), ('spot2', 4.4, 5.2, 1.1, 60), ('spot1', 6.2, 2.2, 1.2, 160), ('spot2', -6., 4.5, 1.2, 0)): R.sign(n_, (x, .0005, z), Y, -Z, w, .0010, t)
# ---------------------------------------------------------------- the near wall: muster board, survival packs, benches, first aid
R.screen((-2.2, 1.72, .045), Z, 1.5, .86, 'sys'); R.sign('alarm', (0, 2.40, .024), Z, w=.5); beacon(R, (-.85, 2.55, .03), Z); beacon(R, (.85, 2.55, .03), Z)
with put(R, at(-5.9, 0, .03)):                            # rack of six survival packs with straps
    for x in (-2.0, -.66, .66, 2.0): R.box((x, 1.02, .22), (.04, 2.04, .42), 'steel', r=.005)
    for y in (.12, .74, 1.36, 2.02): R.box((0, y, .22), (4.04, .03, .42), 'steel', r=.004)
    for r_ in range(3):
        for c in range(3):
            for s in (-1, 1):
                x, y = (c - 1) * 1.33 + s * .31, (.135, .755, 1.375)[r_]; t = ((.72, .22, .03), (.72, .22, .03), OLIVE)[(r_ + c) % 3]
                if (r_, c, s) == (1, 1, 1): R.pipe([(x, y + .30, .1), (x, y + .02, .42), (x + .05, y - .25, .43)], .012, 'cloth', YEL, n=6); continue
                R.box((x, y + .24, .22), (.50, .46, .32), 'cloth', t, .07, seg=5); R.box((x, y + .20, .40), (.34, .26, .08), 'cloth', tuple(q * .85 for q in t), .03, seg=4); [R.box((x + q * .17, y + .24, .385), (.035, .47, .012), 'cloth', BLACK, .003) for q in (-1, 1)]; [R.box((x + q * .17, y + .36, .394), (.05, .035, .014), 'plastic', BLACK, .003) for q in (-1, 1)]; R.box((x, y + .20, .4415), (.16, .09, .002), 'cloth', CREAM, 0)
R.block(-7.95, -3.85, 0, .50)
for cx, L in ((3.0, 3.2),):                               # bench with lockers below, straps hanging
    R.box((cx, .43, .28), (L, .05, .46), 'paint', (.34, .20, .10), .014, seg=3); R.box((cx, .20, .26), (L - .06, .40, .40), 'paint', FR, .010); [(R.box((cx - L / 2 + .42 + i * .79, .21, .465), (.74, .32, .012), 'paint', (.16, .18, .2), .004), R.box((cx - L / 2 + .42 + i * .79, .30, .476), (.14, .02, .016), 'steel', r=.004)) for i in range(4)]; R.block(cx - L / 2, cx + L / 2, 0, .52)
folded(R, (2.2, .456, .27), 8, (.62, .60, .54), .36, .30, 5); helmet(R, (3.3, .46, .26), stripe=RED); R.box((4.1, .50, .26), (.36, .09, .25), 'plastic', RED, .02); R.box((4.1, .5465, .26), (.12, .002, .035), 'plastic', WHITE, 0); R.box((4.1, .5467, .26), (.035, .002, .12), 'plastic', WHITE, 0)
with put(R, at(6.6, 0, .03)):                             # breathing sets and a stretcher
    for i in range(5):
        x = -.95 + i * .42; R.box((x, 1.42, .05), (.32, .56, .05), 'plastic', (.12, .13, .14), .02); bottle(R, (x, 1.14, .16), .075, .50, YEL); R.pipe([(x + .05, 1.68, .16), (x + .15, 1.60, .20), (x + .12, 1.35, .24), (x + .02, 1.28, .25)], .011, 'rubber', n=8, bend=.06); R.lathe((x + .01, 1.30, .24), (0, -.2, 1), [(.075, 0), (.08, .02), (.05, .06), (.03, .07)], 'rubber', (3, 3, 3), 18, sx=.85); [R.pipe([(x + q * .11, 1.68, .08), (x + q * .13, 1.40, .15), (x + q * .10, 1.16, .08)], .010, 'cloth', YEL, n=6, bend=.05) for q in (-1, 1)]
    for y in (.45, .85): R.cyl((-1.15, y, .12), (1.05, y, .12), .018, 'steel', n=12)
    R.box((-.05, .65, .12), (1.80, .40, .012), 'cloth', (.72, .22, .03), .004); [R.box((x, .65, .06), (.04, .55, .12), 'steel', r=.005) for x in (-.8, .7)]
R.block(5.4, 7.9, 0, .34); extinguisher(R, (8.4, .55, .024), Z)
# side walls: cable ways, breaker boxes, air bottles for the ejection
for s, x in ((-1, X0), (1, X1)):
    n = V((-s, 0, 0)); 
    for k in range(6): bottle(R, (x - s * .22, .06, 2.0 + k * .36), .15, 1.75, ((.30, .32, .33), (.09, .20, .12))[k // 3])
    R.box((x - s * .22, .03, 2.9), (.40, .06, 2.3), 'steel', r=.006); [R.pipe([(x - s * .02, y, 1.80), (x - s * .40, y, 1.80), (x - s * .40, y, 4.0), (x - s * .02, y, 4.0)], .013, 'steel', n=10, bend=.05) for y in (.6, 1.3)]; run(R, [(x - s * .10, 2.02, 1.9), (x - s * .10, 2.02, 5.4), (x - s * .10, H - .15, 5.4), (x - s * .10, H - .15, ZB)], .030, WHITE, 'steel', .9); [R.pipe([(x - s * .22, 1.92, 2.0 + k * .36), (x - s * .22, 2.02, 2.0 + k * .36), (x - s * .10, 2.02, 2.0 + k * .36)], .008, 'steel', n=8, bend=.04) for k in range(6)]; R.block(min(x, x - s * .45), max(x, x - s * .45), 1.75, 4.05)
    for k in range(3): g = jbox(R, (x - s * .024, 1.45, 4.75 + k * .52), n, .40, .56, .15, (GREY, (.55, .54, .50), GREY)[k], 3); [cable(R, p, (p[0], .10, p[2] + .05), 0, .010) for p in g]
    gauge(R, (x - s * .024, 1.75, 1.45), n, .07); gauge(R, (x - s * .024, 1.45, 1.45), n, .07); valve(R, (x - s * .10, 2.02, 5.0), n, .09, RED, .10)
# overhead: six ejection rails, ducts, beams, lamps in rows
for cx in PX: R.box((cx, H - .09, 3.6), (.10, .14, 6.4), 'paint', YEL, .006); R.box((cx, H - .17, 3.6), (.20, .02, 6.4), 'steel', r=.004)
for z in (1.2, 3.6, 6.0): beam(R, (X0, H - .22, z), (X1, H - .22, z), FR, .20, .16)
for z, r, t, m in ((.45, .13, (.45, .46, .47), 'paint'), (2.2, .05, (.45, .10, .06), 'paint'), (2.36, .03, WHITE, 'steel'), (2.48, .03, (.08, .16, .40), 'paint')): run(R, [(X0 + .02, H - .34, z), (X1 - .02, H - .34, z)], r, t, m, 2.0, flange=0 if r > .1 else 3.6)
for i in range(6):
    for z in (1.7, 4.8): R.lamp((PX[i] - .95, H - .33, z), (PX[i] + .95, H - .33, z), (0, -1, 0), .13, on=True); R.box((PX[i], H - .295, z), (2.1, .06, .20), 'paint', FR, .008); [R.cyl((PX[i] + q * .8, H - .28, z), (PX[i] + q * .8, H, z), .006, 'steel', n=6) for q in (-1, 1)]
for s, x in ((1, X0 + .03), (-1, X1 - .03)): R.lamp((x, .16, .3), (x, .16, 1.7), (s, 0, 0), .018, 'red', False)
R.lamp((.8, .16, .03), (1.35, .16, .03), Z, .018, 'red', False)
# the pod being serviced: number five has its tools out
toolbox(R, (PX[4] + .95, .0, ZB - .95), 30, NAVY, True); R.box((PX[4] - .95, .004, ZB - 1.25), (.62, .006, .46), 'cloth', (.24, .30, .36), .002, Matrix.Rotation(.2, 3, 'Y')); [spanner(R, (PX[4] - 1.05 + j * .10, .008, ZB - 1.25), 80 + 9 * j, .26 - j * .05) for j in range(3)]; cable(R, (PX[4] + .55, .62, ZB - .2), (PX[4] + 1.1, .02, ZB - 1.1), .12, .011, (12, 5, .5)); coil(R, (PX[4] + 1.35, .014, ZB - 1.45), Y, .17, .011, 4.5, (12, 5, .5)); A['posts'].append([PX[4] + 1.0, ZB - .95, .28]); R.sign('closed', (PX[4], .47, ZB - .384), -Z, w=.42)
A['wish'] = ['탈출 포드 1~6', '정원 6명', '당겨서 사출', '집결 위치', '비상 물자']
A['views'] = [[[.6, 1.66, .8], [-1.5, 1.4, 7]], [[-8., 1.66, 5.2], [3., 1.3, 6.8]], [[PX[2], 1.62, 5.1], [PX[2], 1.3, 9]], [[PX[4] - 1.6, 1.66, 3.6], [PX[4] + .3, 1.0, 7]], [[-2.4, 1.66, 4.2], [-6.4, 1.1, .2]], [[1.6, 1.66, 4.4], [7.2, 1.2, .4]]]
finish(R, 'pods', [(-8.4, 8.4, .8, 5.9, 0, 26)] + [(PX[i] - .3, PX[i] + .3, 7.4, 9.6, .75, 3) for i in (2, 4)], [(0, 1.6, -.05)])
