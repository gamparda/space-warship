"""The sniper's reactors: two slim columns side by side, and between them the bus that fills the gun, thick as a tree.   PLAN=_sn bash room_run.sh reactor_sn"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_drive_parts import *
R = Room(66); A = R.A; X, Z1, H = 8.0, 13.0, 4.5; CZ, PIT, DEEP, CX = 6.9, 1.55, 1.2, 3.5; LO, HI, FR, ACC = (.085, .09, .08), (.33, .34, .30), (.12, .125, .11), (.50, .07, .035); Yv = V((0, 1, 0)); A['gain'] = 4.6
shell(R, -X, X, Z1, H, 1.0, 2.1, LO, HI, ACC, 'steel', (.36, .37, .36), ceil=(.26, .27, .25), frames=(-5.6, 0, 5.6), fc=FR, pits=tuple((s * CX - PIT, s * CX + PIT, CZ - PIT, CZ + PIT, DEEP) for s in (-1, 1)), leaf=HI)
for s in (-1, 1):
    c = s * CX; P = lambda r, t, y: V((c + r * math.cos(t), y, CZ + r * math.sin(t)))
    R.lathe((c, -DEEP, CZ), Yv, [(1.20, 0), (1.20, .16), (1.0, .22), (.96, .95), (1.04, 1.02), (1.04, 1.24), (.86, 1.34), (.70, 1.60), (.40, 1.66)], 'paint', (.22, .23, .21), 52, caps=(False, True)); bolts(R, (c, -DEEP + 1.24, CZ), Yv, .95, 20, .020, .022); R.cyl((c, .44, CZ), (c, 3.36, CZ), .20, 'glow', n=30)
    for i in range(9): y = .74 + i * .30; ring(R, (c, y, CZ), Yv, rr(.42, .60, -.055, .055, .012), 'steel', COPPER if i % 2 else (.42, .43, .42), n=48); [R.cyl(P(.60, t, y), P(.68, t, y), .022, 'steel', n=10) for t in [j * pi / 3 + (i % 2) * pi / 6 for j in range(6)]]
    for i in range(6): t = i * pi / 3; R.cyl(P(.70, t, .40), P(.70, t, 3.52), .034, 'steel', (.6, .6, .58), n=14)
    R.lathe((c, 3.36, CZ), Yv, [(.40, 0), (.74, .04), (.84, .12), (.84, .36), (1.02, .46), (1.02, 1.14)], 'paint', (.22, .23, .21), 52, caps=(True, False)); bolts(R, (c, 3.82, CZ), -Yv, .93, 20, .020, .022); nm = 'RingA' if s < 0 else 'RingB'
    R.piece = nm; A['pieces'][nm] = [c, 1.95, CZ]; ring(R, (c, 1.95, CZ), Yv, rr(.98, 1.09, -.06, .06, .012), 'steel', (.52, .54, .54), n=60); ring(R, (c, 1.95, CZ), Yv, rr(1.085, 1.097, -.014, .014, .002), 'glow', n=60)
    for i in range(8): t = i * pi / 4; q = Matrix.Rotation(-t, 3, 'Y'); R.box(P(1.03, t, 1.95), (.24, .30, .22), 'paint', (.42, .055, .03), .018, q); R.box(P(1.02, t, 1.95), (.14, .36, .12), 'steel', COPPER, .01, q)
    R.piece = ''; g = PIT + .16; rail(R, [(c - g, 0, CZ - g), (c + g, 0, CZ - g), (c + g, 0, CZ + g), (c - g, 0, CZ + g)], closed=True); R.block(c - g, c + g, CZ - g, CZ + g); R.lamp((c - .9, -.5, CZ + PIT - .02), (c + .9, -.5, CZ + PIT - .02), (0, 0, -1), .03, 'red', False); R.lamp((c - .9, -.12, CZ - PIT + .02), (c + .9, -.12, CZ - PIT + .02), (0, 0, 1), .03)
    # coolant from the wall, overhead and through a pump
    for i, z in enumerate((3.6, 9.9)):
        t = ((.10, .20, .42), (.50, .09, .05))[i]; x = s * 7.3; R.pipe([(c + s * .84, 3.62, CZ + (z - CZ) * .1), (s * 5.4, 3.62, z), (x, 3.62, z), (x, .60, z)], .12, 'paint', t, n=20, bend=.28); [flange(R, (x, y, z), Yv, .12, .03, 10) for y in (.95, 2.9)]; valve(R, (x, 1.72, z), Yv, (-s, 0, 0), .12, RED if i else BLUE); R.box((x, .06, z), (1.0, .12, 1.0), 'paint', FR, .012); R.lathe((x, .12, z), Yv, [(.36, 0), (.42, .06), (.42, .32), (.30, .44), (.16, .50)], 'paint', t, 36); R.block(*sorted((s * X, s * 6.75)), z - .52, z + .52); gauge(R, (x - s * .15, 2.3, z), (-s, 0, 0), .080, .35 + i * .2)
    for i in range(3): cabinet(R, (s * 7.97, 0, CZ - 1.05 + i * 1.05), (-s, 0, 0), 1.0, 2.15, .44, (.15, .155, .14), (0, 2, 1)[i], 13 + i + s)
    R.block(*sorted((s * X, s * 7.5)), CZ - 1.6, CZ + 1.6); extinguisher(R, (s * 1.1, .55, .03), (0, 0, 1)); desk(R, (s * 3.4, 0, 2.25), (0, 0, -1), 2.2, (.13, .135, .12), 9 + s, .92, 'pwr' if s < 0 else 'sys'); R.block(s * 3.4 - 1.15, s * 3.4 + 1.15, 1.85, 2.65); stool(R, (s * 3.2, 0, 1.3)); A['posts'].append([s * 3.2, 1.3, .20])
    overhead(R, -X + .2, X - .2, .5 if s < 0 else 11.7, 3.5, H, tints=((.36, .22, .05), (.42, .05, .03), (.32, .32, .28)), axis='x')
# ------------------------------------------------------------------ the bus to the gun: rises from both columns, goes aft wall to wall over one's head, down through the floor behind
for s in (-1, 1):
    for k in range(3): o = (k - 1) * .24; R.pipe([(s * (CX - .84), 3.62 - abs(o) * .2, CZ + o), (s * 1.2, 3.62 - abs(o) * .2, CZ + o), (s * (.36 + .02 * k), 3.0, CZ + o), (s * .36, 2.2, CZ + o)], .095, 'steel', COPPER, n=18, bend=.35)
R.lathe((0, 0, CZ), Yv, [(.86, 0), (.86, .14), (.70, .20), (.62, .30), (.62, 1.72), (.70, 1.80), (.70, 2.06), (.50, 2.22)], 'paint', (.16, .165, .15), 48); [ring(R, (0, y, CZ), Yv, rr(.62, .72, -.05, .05, .012), 'plastic', (.32, .06, .03), n=48) for y in (.55, .80, 1.05, 1.30, 1.55)]; ring(R, (0, 1.90, CZ), Yv, rr(.70, .712, -.03, .03, .002), 'glow', n=48); bolts(R, (0, .14, CZ), Yv, .79, 20, .02, .02); A['posts'].append([0, CZ, .90])
for x0, x1, z0, z1 in ((-1.25, 1.25, CZ - 1.25, CZ - 1.15), (-1.25, 1.25, CZ + 1.15, CZ + 1.25)): R.box(((x0 + x1) / 2, .0012, (z0 + z1) / 2), (x1 - x0, .002, z1 - z0), 'paint', YEL, 0)
for i in range(11): cabinet(R, (-5.5 + i * 1.1, 0, Z1 - .03), (0, 0, -1), 1.05, 2.3, .48, (.15, .155, .14), (1, 0, 2, 0)[i % 4], 40 + i)
R.block(-6.05, 6.05, Z1 - .55, Z1); clipboard(R, (-4.0, .955, 2.0), 12); mug(R, (4.1, .95, 2.0)); toolbox(R, (1.4, 0, 11.2), 25)
lights(R, [(q * 5.6 + d, a, q * 5.6 + d, b) for q, d in ((-1, .6), (1, -.6)) for a, b in ((.9, 3.0), (10.4, 12.2))] + [(q * 1.7, a, q * 1.7, b) for q in (-1, 1) for a, b in ((3.4, 5.2), (8.8, 11.2))] + [(-1.2, 1.4, 1.2, 1.4)], H, .13); beacon(R, (.6, H - .02, 2.8)); beacon(R, (.6, H - .02, 11.6)); A['vents'] += [[-7.0, 3.3, 3.6], [7.0, 3.3, 9.9], [CX, .2, CZ - 1.2]]
E_ = [e for e in eyes_of(-X + .4, X - .7, .4, Z1 - .8, 60) if not (abs(abs(e[0]) - CX) < g and abs(e[2] - CZ) < g) and math.hypot(e[0], e[2] - CZ) > 1.0] + [(0, 1.6, .1), (0, 1.6, 1.2)] + [(s * CX + x, h, CZ + q * (g - .05)) for s in (-1, 1) for q in (-1, 1) for h in (1.2, 1.7) for x in (-.9, .9)]
A['core'] = [0, 1.9, CZ]; A['views'] = [[[0, 1.66, .5], [0, 1.7, 7]], [[-6.2, 1.66, 11.2], [1.5, 1.6, 5.0]], [[1.7, 1.66, 3.2], [-3.4, 1.4, 7.4]]]
bake(R, 'reactor_sn', OUT, E_)
