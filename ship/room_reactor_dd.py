"""The destroyer's reactor: one bright column in a cage of steel, magnets turning round it, and just enough room to walk about it sideways.   PLAN=_dd bash room_run.sh reactor_dd"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_drive_parts import *
R = Room(62); A = R.A; X0, X1, Z1, H = -5.6, 5.6, 11.2, 4.4; CZ, PIT, DEEP = 6.1, 2.1, 1.1; LO, HI, FR, ACC = (.17, .16, .13), (.46, .48, .43), (.17, .17, .15), (.62, .40, .035); Yv = V((0, 1, 0)); A['gain'] = 3.4
shell(R, X0, X1, Z1, H, 1.0, 2.1, LO, HI, ACC, 'steel', (.42, .43, .44), ceil=(.34, .36, .33), frames=(-3.1, 3.1), fc=FR, pits=((-PIT, PIT, CZ - PIT, CZ + PIT, DEEP),), leaf=HI)
P = lambda r, t, y: V((r * math.cos(t), y, CZ + r * math.sin(t))); O = (0, 0, CZ)
# ------------------------------------------------------------------ the column
R.lathe((0, -DEEP, CZ), Yv, [(1.62, 0), (1.62, .16), (1.40, .22), (1.34, .95), (1.42, 1.02), (1.42, 1.20), (1.22, 1.30), (1.02, 1.52), (1.02, 1.72), (.86, 1.80), (.42, 1.80)], 'paint', (.30, .31, .29), 64, caps=(False, True)); bolts(R, (0, -DEEP + .22, CZ), Yv, 1.50, 24, .026, .03); bolts(R, (0, -DEEP + 1.20, CZ), Yv, 1.33, 28, .020, .022)
for y in (.18, .40, .62): ring(R, (0, -DEEP + y + .18, CZ), Yv, rr(1.34, 1.43, -.035, .035, .008), 'steel', (.5, .5, .5), n=64)
R.lathe((0, .70, CZ), Yv, [(.40, 0), (.44, .03), (.44, .08)], 'steel', n=40); R.cyl((0, .76, CZ), (0, 3.06, CZ), .30, 'glow', n=32)
for i in range(8): t = i * pi / 4; R.cyl(P(.52, t, .74), P(.52, t, 3.08), .050, 'glow', n=12); [R.lathe(P(.52, t, y), Yv, [(.050, 0), (.078, .004), (.078, .10), (.050, .104)], 'steel', BRASS, 16, caps=(False, False)) for y in (.72, 2.96)]
for i in range(6):
    t = i * pi / 3 + pi / 6; R.cyl(P(.90, t, .62), P(.90, t, 3.20), .052, 'steel', (.62, .63, .64), n=18); [R.lathe(P(.90, t, y), Yv, [(.052, 0), (.095, .006), (.095, .07), (.052, .076)], 'steel', n=18, caps=(False, False)) for y in (.66, 1.86, 3.06)]
for y in (1.86,): ring(R, (0, y + .035, CZ), Yv, rr(.80, 1.0, -.03, .03, .008), 'paint', FR, n=56)
R.lathe((0, 3.06, CZ), Yv, [(.44, 0), (.98, .02), (1.10, .10), (1.10, .34), (1.34, .44), (1.34, .66), (1.18, .74), (1.18, 1.34)], 'paint', (.30, .31, .29), 64, caps=(True, False)); bolts(R, (0, 3.50, CZ), -Yv, 1.23, 28, .020, .022)
for i in range(12): t = i * pi / 6 + .1; R.lathe(P(1.10, t, 3.28), P(1, t, 0) - V((0, 0, CZ)), [(.07, 0), (.07, .06), (.045, .07), (.045, .10)], 'steel', COPPER, 18)
# the magnets that turn: each ring a piece of its own
for nm, y, r, k in (('RingA', 1.28, 1.22, 9), ('RingB', 2.46, 1.22, 9)):
    R.piece = nm; A['pieces'][nm] = [0, y, CZ]; ring(R, (0, y, CZ), Yv, rr(r - .055, r + .055, -.045, .045, .012), 'steel', (.55, .57, .60), n=64); ring(R, (0, y, CZ), Yv, rr(r + .05, r + .062, -.012, .012, .002), 'glow', n=64)
    for i in range(k): t = i * 2 * pi / k; q = Matrix.Rotation(-t, 3, 'Y'); R.box(P(r, t, y), (.24, .20, .20), 'paint', (.62, .30, .05), .018, q); R.box(P(r - .02, t, y), (.16, .24, .12), 'steel', COPPER, .010, q); R.cyl(P(r + .10, t, y), P(r + .17, t, y), .035, 'steel', n=14)
R.piece = ''
# ------------------------------------------------------------------ coolant: four legs through the pit, four overhead, each with its valve
for i, t in enumerate((pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)):
    sx, sz = (1 if math.cos(t) > 0 else -1), (1 if math.sin(t) > 0 else -1); c = ((.10, .20, .42), (.50, .09, .05))[i % 2]
    R.pipe([P(1.30, t, -.62), P(3.0, t, -.62)], .10, 'paint', c, n=18); flange(R, P(1.46, t, -.62), P(1, t, 0) - V((0, 0, CZ)), .10, .03, 10); flange(R, P(2.55, t, -.62), P(1, t, 0) - V((0, 0, CZ)), .10, .03, 10)
    z = CZ + sz * 3.4; R.pipe([P(1.16, t, 3.95), (sx * 2.3, 3.95, CZ + sz * 1.9), (sx * 2.3, 3.95, z), (sx * 4.95, 3.95, z), (sx * 4.95, .55, z)], .125, 'paint', c, n=20, bend=.30); flange(R, P(1.18, t, 3.95), P(1, t, 0) - V((0, 0, CZ)), .125, .03, 10); [flange(R, (sx * 4.95, y, z), Yv, .125, .03, 10) for y in (.9, 2.9)]
    # a circulation pump on its foot
    R.box((sx * 4.95, .06, z), (.92, .12, .92), 'paint', FR, .012); R.lathe((sx * 4.95, .12, z), Yv, [(.34, 0), (.36, .02), (.40, .10), (.40, .30), (.30, .40), (.16, .46)], 'paint', c, 36); bolts(R, (sx * 4.95, .42, z), Yv, .34, 12, .016, .016); R.lathe((sx * 4.95 - sx * .38, .32, z), (-sx, 0, 0), [(.15, 0), (.19, .01), (.19, .05), (.17, .06), (.17, .34), (.10, .38), (0, .385)], 'paint', (.12, .13, .13), 28); [ring(R, (sx * 4.95 - sx * (.48 + j * .055), .32, z), (1, 0, 0), rr(.17, .195, -.008, .008, .002), 'paint', (.12, .13, .13), n=28) for j in range(4)]
    valve(R, (sx * 4.95, 1.62, z), Yv, (-sx, 0, 0), .125, RED if i % 2 else BLUE); gauge(R, (sx * 4.80, 2.15, z), (-sx, 0, 0), .075, .3 + .1 * i); R.block(*sorted((sx * 5.6, sx * 4.12)), z - .5, z + .5)
# ------------------------------------------------------------------ rail round the pit, with a hazard line in front of it
g = PIT + .16; rail(R, [(-g, 0, CZ - g), (g, 0, CZ - g), (g, 0, CZ + g), (-g, 0, CZ + g)], closed=True); R.block(-g, g, CZ - g, CZ + g)
for x0, x1, z0, z1 in ((-g - .28, g + .28, CZ - g - .28, CZ - g - .18), (-g - .28, g + .28, CZ + g + .18, CZ + g + .28), (-g - .28, -g - .18, CZ - g - .18, CZ + g + .18), (g + .18, g + .28, CZ - g - .18, CZ + g + .18)): R.box(((x0 + x1) / 2, .0012, (z0 + z1) / 2), (x1 - x0, .002, z1 - z0), 'paint', YEL, 0)
R.lamp((-PIT + .02, -.45, CZ - 1.7), (-PIT + .02, -.45, CZ + 1.7), (1, 0, 0), .03, 'red', False); R.lamp((PIT - .02, -.45, CZ - 1.7), (PIT - .02, -.45, CZ + 1.7), (-1, 0, 0), .03, 'red', False)
# ------------------------------------------------------------------ the watch: a desk on each side of the door looking at the core, cabinets behind
for q, k in ((-1, 'pwr'), (1, 'sys')):
    desk(R, (q * 2.55, 0, 2.10), (0, 0, -1), 1.9, (.22, .23, .20), 5 + q, .92, k); R.block(q * 2.55 - 1.0, q * 2.55 + 1.0, 1.70, 2.50); stool(R, (q * 2.4, 0, 1.18)); A['posts'].append([q * 2.4, 1.18, .20])
    for i in range(2): cabinet(R, (q * (5.57), 0, 1.35 + i * 1.05), (-q, 0, 0), 1.0, 2.05, .42, (.28, .29, .25), (0, 2, 1, 2)[i + (q > 0) * 2], 3 + i + q)
    R.block(*sorted((q * 5.6, q * 5.12)), .8, 2.95)
    for i in range(2): cabinet(R, (q * 5.57, 0, CZ - .55 + i * 1.05), (-q, 0, 0), 1.0, 2.05, .42, (.28, .29, .25), (2, 0, 0, 1)[i + (q > 0) * 2], 13 + i + q)
    R.block(*sorted((q * 5.6, q * 5.12)), CZ - 1.1, CZ + 1.05); extinguisher(R, (q * 1.0, .55, .03), (0, 0, 1)); overhead(R, X0 + .2, X1 - .2, .55 if q < 0 else 10.2, 3.45, H, tints=((.10, .30, .17), (.50, .09, .05), (.60, .60, .52)), axis='x')
for i in range(5): cabinet(R, (-2.1 + i * 1.05, 0, Z1 - .03), (0, 0, -1), 1.0, 2.25, .46, (.26, .27, .24), i % 3, 40 + i)
R.block(-2.65, 2.65, Z1 - .52, Z1); clipboard(R, (-3.2, .955, 1.92), 12); mug(R, (3.25, .95, 1.88)); toolbox(R, (3.6, 0, 9.9), 25)
lights(R, [(-3.9, 1.1, -3.9, 4.2), (3.9, 1.1, 3.9, 4.2), (-3.9, 7.2, -3.9, 10.2), (3.9, 7.2, 3.9, 10.2), (-1.4, 1.2, 1.4, 1.2), (-1.4, 9.9, 1.4, 9.9)], H, .16); beacon(R, (0, H - .02, 2.2)); beacon(R, (0, H - .02, 10.4)); A['vents'] += [[-4.9, 2.6, CZ - 3.0], [4.9, 2.6, CZ + 3.0], [1.4, .3, CZ - 1.4]]
E_ = [e for e in eyes_of(X0 + .4, X1 - .4, .4, Z1 - .7, 46) if not (abs(e[0]) < g and abs(e[2] - CZ) < g)] + [(0, 1.6, .1), (0, 1.6, 1.2)] + [(q * (g - .05), h, CZ + z) for q in (-1, 1) for h in (1.2, 1.7) for z in (-1.5, 0, 1.5)] + [(x, h, CZ + q * (g - .05)) for q in (-1, 1) for h in (1.2, 1.7) for x in (-1.5, 0, 1.5)]
A['core'] = [0, 1.9, CZ]; A['views'] = [[[0, 1.66, .5], [0, 1.7, 6]], [[-4.3, 1.66, 8.9], [1.5, 1.4, 3.6]], [[4.4, 1.66, 3.4], [-1.0, .6, 6.6]]]
bake(R, 'reactor_dd', OUT, E_)
