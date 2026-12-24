"""The cruiser's reactor: a ball of light held in the air by three rings that turn about three axes, over a deep pit, between two rows of heat exchangers.   PLAN=_ca bash room_run.sh reactor_ca"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_drive_parts import *
R = Room(65); A = R.A; X, Z1, H = 7.0, 16.0, 4.5; CZ, PIT, DEEP, CY = 8.4, 2.75, 1.7, 1.75; LO, HI, FR, ACC = (.10, .13, .18), (.56, .58, .58), (.14, .17, .21), (.62, .30, .04); Yv = V((0, 1, 0)); A['gain'] = 3.6
S = -1.5          # the hull is narrow here: the room lies this far to one side of its door
shell(R, S - X, S + X, Z1, H, 1.0, 2.1, LO, HI, ACC, 'steel', (.42, .43, .45), ceil=(.42, .45, .47), frames=(S - 3.6, S + 3.6), fc=FR, pits=((S - PIT, S + PIT, CZ - PIT, CZ + PIT, DEEP),), leaf=HI); MARK = {k: len(v) for k, v in A.items() if isinstance(v, list)}; PIECES = set(A['pieces']); R.M = Matrix.Translation((S, 0, 0))
P = lambda r, t, y: V((r * math.cos(t), y, CZ + r * math.sin(t))); C0 = V((0, CY, CZ))
# ------------------------------------------------------------------ the ball and the two horns that hold it
R.lathe((0, CY - .55, CZ), Yv, [(.55 * math.sin(t), .55 - .55 * math.cos(t)) for t in [i * pi / 18 for i in range(1, 18)]], 'glow', n=40)
for s in (-1, 1):
    y0 = -DEEP if s < 0 else H; y = lambda h: y0 - s * h; L = [(1.95, 0), (1.95, .18), (1.70, .26), (1.62, .60), (1.20, .95), (.82, 1.25), (.62, 1.6 if s < 0 else 1.45), (.40, 1.9 if s < 0 else 1.62)]; R.lathe((0, y0, CZ), (0, -s, 0), L, 'paint', (.26, .28, .30), 60, caps=(False, True)); bolts(R, (0, y(.26), CZ), (0, -s, 0), 1.80, 28, .026, .03); ring(R, (0, y(1.27), CZ), Yv, rr(.80, .90, -.05, .05, .01), 'steel', COPPER, n=52); ring(R, (0, y(.62), CZ), Yv, rr(1.58, 1.70, -.05, .05, .01), 'steel', (.5, .5, .5), n=60); R.lathe((0, y(1.90 if s < 0 else 1.62), CZ), (0, -s, 0), [(.30, 0), (.10, .22), (0, .23)], 'glow', n=30, caps=(False, False))
    for i in range(12): t = i * pi / 6; R.lathe(P(1.36, t, y(.80)), P(.7, t, -s * .5) - V((0, 0, CZ)), [(.075, 0), (.075, .08), (.05, .09), (.05, .14)], 'steel', COPPER, 18)
# rings: each a piece of its own, one inside the other
for nm, r, ax, k, t in (('RingA', 2.18, (.52, .86, 0), 12, (.62, .30, .05)), ('RingB', 1.82, (-.20, .82, .54), 10, (.10, .20, .42)), ('RingC', 1.46, (.16, .93, -.33), 8, (.50, .06, .03))):
    R.piece = nm; A['pieces'][nm] = [0, CY, CZ]; a = V(ax).normalized(); ring(R, C0, a, rr(r - .06, r + .06, -.07, .07, .014), 'steel', (.55, .57, .60), n=72); ring(R, C0, a, rr(r - .072, r - .058, -.02, .02, .002), 'glow', n=72); u = a.orthogonal().normalized(); w = a.cross(u)
    for i in range(k): q = i * 2 * pi / k; d = u * math.cos(q) + w * math.sin(q); rot = Matrix((d, a, d.cross(a))).transposed(); R.box(C0 + d * r, (.20, .26, .30), 'paint', t, .02, rot); R.box(C0 + d * (r + .02), (.12, .32, .18), 'steel', COPPER, .010, rot)
R.piece = ''
# ------------------------------------------------------------------ rail, hazard line, light in the pit
g = PIT + .18; rail(R, [(-g, 0, CZ - g), (g, 0, CZ - g), (g, 0, CZ + g), (-g, 0, CZ + g)], closed=True); R.block(-g, g, CZ - g, CZ + g)
for x0, x1, z0, z1 in ((-g - .3, g + .3, CZ - g - .3, CZ - g - .2), (-g - .3, g + .3, CZ + g + .2, CZ + g + .3), (-g - .3, -g - .2, CZ - g - .2, CZ + g + .2), (g + .2, g + .3, CZ - g - .2, CZ + g + .2)): R.box(((x0 + x1) / 2, .0012, (z0 + z1) / 2), (x1 - x0, .002, z1 - z0), 'paint', YEL, 0)
for q in (-1, 1): R.lamp((q * (PIT - .02), -.6, CZ - 2.2), (q * (PIT - .02), -.6, CZ + 2.2), (-q, 0, 0), .03, 'red', False); R.lamp((q * 1.9, -.12, CZ + PIT - .03), (q * .4, -.12, CZ + PIT - .03), (0, 0, -1), .04)
# ------------------------------------------------------------------ heat exchangers: three tall drums on each side, joined to the pit
for q in (-1, 1):
    for i in range(3):
        z = CZ - 3.1 + i * 3.1; x = q * 5.75; c = ((.10, .20, .42), (.50, .09, .05), (.10, .20, .42))[i]; R.box((x, .08, z), (1.7, .16, 1.7), 'paint', FR, .016); R.lathe((x, .16, z), Yv, [(.62, 0), (.70, .04), (.70, .26), (.66, .30), (.66, 2.55), (.70, 2.59), (.70, 2.80), (.60, 2.96), (.34, 3.12), (.17, 3.16), (.17, 3.40)], 'paint', (.50, .52, .52), 44); [ring(R, (x, y, z), Yv, rr(.65, .70, -.03, .03, .006), 'steel', n=40) for y in (.95, 1.6, 2.25)]; bolts(R, (x, 2.95, z), Yv, .655, 18, .018, .02)
        R.pipe([(x, 3.5, z), (x, 3.95, z), (q * 3.2, 3.95, z), (q * 1.9, 4.0, CZ + (z - CZ) * .35)], .13, 'paint', c, n=20, bend=.28); flange(R, (x, 3.56, z), Yv, .17, .04, 12); flange(R, (q * 4.2, 3.95, z), (q, 0, 0), .13, .03, 10); R.pipe([(x - q * .68, .55, z), (q * 3.6, .55, z), (q * 3.6, -.03, z)] if False else [(x - q * .66, .42, z + .35), (q * 4.70, .42, z + .35), (q * 4.70, -.05, z + .35)], .075, 'paint', c, n=16, bend=.16)
        valve(R, (x - q * .82, 1.30, z), Yv, (-q, 0, 0), .05, RED if i % 2 else BLUE); R.pipe([(x - q * .82, .60, z), (x - q * .82, 2.10, z), (x - q * .55, 2.10, z)], .05, 'steel', n=14, bend=.08); gauge(R, (x - q * .70, 1.85, z - .28), (-q, 0, 0), .080, .3 + .13 * i); R.block(*sorted((q * X, q * 4.85)), z - .85, z + .85)
# ------------------------------------------------------------------ the watch: three desks facing the ball; breakers and pumps along the ends
for x, k in ((-3.6, 'pwr'), (3.6, 'sys')): desk(R, (x, 0, 2.7), (0, 0, -1), 2.2, (.12, .15, .20), 7 + int(x), .92, k); R.block(x - 1.15, x + 1.15, 2.3, 3.1); [stool(R, (x + s * .6, 0, 1.75)) for s in (-1, 1)]; [A['posts'].append([x + s * .6, 1.75, .20]) for s in (-1, 1)]
for q in (-1, 1):
    for i in range(2): cabinet(R, (q * 6.97, 0, 1.15 + i * 1.05), (-q, 0, 0), 1.0, 2.15, .44, (.16, .20, .26), (0, 2, 1, 0)[i + (q > 0) * 2], 3 + i + q)
    R.block(*sorted((q * X, q * 6.5)), .6, 2.75); extinguisher(R, (q * 1.1 + (1.7 if q > 0 else 0), .55, .03), (0, 0, 1)); overhead(R, -X + .2, X - .2, .6 if q < 0 else 14.7, 3.5, H, tints=((.10, .30, .17), (.10, .20, .42), (.60, .60, .52)), axis='x')
for i in range(8):
    if i in (3, 4): continue
    cabinet(R, (-3.85 + i * 1.1, 0, Z1 - .03), (0, 0, -1), 1.05, 2.3, .48, (.16, .20, .26), i % 3, 40 + i)
R.block(-4.4, -1.1, Z1 - .55, Z1); R.block(1.1, 4.4, Z1 - .55, Z1)
R.lathe((0, 0, 14.6), Yv, [(.62, 0), (.64, .02), (.64, .10), (.50, .14), (.50, .70), (.56, .72), (.56, .82), (.30, .95), (.12, .97), (.12, 1.2)], 'paint', (.42, .12, .05), 40); A['posts'].append([0, 14.6, .68]); wheel(R, (0, 1.22, 14.6), Yv, .26, RED); bolts(R, (0, .82, 14.6), Yv, .50, 14, .018, .018)          # the valve that drowns everything
clipboard(R, (-4.4, .955, 2.45), 12); mug(R, (4.3, .95, 2.4)); toolbox(R, (5.6, 0, 13.6), 25)
lights(R, [(q * 4.9, a, q * 4.9, b) for q in (-1, 1) for a, b in ((.9, 3.6), (12.6, 15.2))] + [(q * 4.0, a, q * 4.0, b) for q in (-1, 1) for a, b in ((5.0, 7.6), (9.2, 11.8))] + [(-1.6, 1.4, 1.6, 1.4), (-1.6, 13.4, 1.6, 13.4)], H, .16); beacon(R, (0, H - .02, 3.2)); beacon(R, (0, H - .02, 14.6)); A['vents'] += [[-6.0, 3.4, CZ - 3.1], [6.0, 3.4, CZ + 3.1], [1.6, .3, CZ - 1.6]]
E_ = [e for e in eyes_of(-X + .4, X - .4, .4, Z1 - .7, 56) if not (abs(e[0]) < g and abs(e[2] - CZ) < g) and not (abs(e[0]) > 4.8 and abs(e[2] - CZ) < 4.1)] + [(0, 1.6, .1), (0, 1.6, 1.2)] + [(q * (g - .05), h, CZ + z) for q in (-1, 1) for h in (1.2, 1.7) for z in (-1.8, 0, 1.8)] + [(x, h, CZ + q * (g - .05)) for q in (-1, 1) for h in (1.2, 1.7) for x in (-1.8, 0, 1.8)]
A['core'] = [0, CY, CZ]; A['views'] = [[[-S, 1.66, .5], [0, 1.7, 8]], [[-4.4, 1.66, 13.6], [1.2, 1.6, 6.0]], [[4.2, 1.66, 4.6], [-1.0, 1.0, 9.6]]]
# what the kit notes down in the room's own axes moves along (lamps already did)
for q in A['screens'][MARK['screens']:]: q['p'][0] = round(q['p'][0] + S, 3)
for k, I in (('blocks', (0, 1)), ('posts', (0,)), ('beacons', (0,)), ('vents', (0,))):
    for q in A[k][MARK[k]:]:
        for j in I: q[j] = round(q[j] + S, 3)
for k, q in A['pieces'].items():
    if k not in PIECES: q[0] += S
A['core'][0] += S
for v in A['views']:
    for q in v: q[0] += S
E_ = [(e[0] + S, *e[1:]) for e in E_ if e[0] or e[2] > 1.3] + [(0, 1.6, .1), (0, 1.6, 1.2)]
bake(R, 'reactor_ca', OUT, E_)
