"""The server room: a black wood of cabinets with gaps just wide enough for shoulders; the first officer's core stands in the clearing.   blender -b --factory-startup --python room_servers.py -- ../game/godot/models"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_command_parts import *
R = Room(41); A = R.A; X0, X1, D, H = -5.7, 5.7, 5.4, 2.7; INK, FOG, ICE = (.075, .083, .098), (.17, .19, .22), (.10, .42, .55); G = random.Random(12)
shell(R, X0, X1, D, H, (.07, .08, .095), FOG, ICE, 'rubber', (1.2, 1.25, 1.35)); reds(R, X0, X1, D); beacon(R, .95, H - .1, .2)
# raised floor: 0.6 m tiles, some with slots that breathe cold air; one lifted to reach the cables
for i in range(19):
    for j in range(9):
        x, z = X0 + .3 + i * .6, .3 + j * .6
        if x > X1 - .2: continue
        if i in (4, 10, 15) or (j == 7 and i % 2): [R.box((x, .0025, z - .21 + k * .06), (.46, .004, .022), 'rubber', BLACK, 0) for k in range(8)]
        for a, b in ((-1, -1), (1, 1)): R.cyl((x + a * .27, 0, z + b * .27), (x + a * .27, .003, z + b * .27), .010, 'steel', n=8, e=.001)
for i in range(1, 19): R.box((X0 + i * .6, .0015, D / 2), (.006, .003, D), 'steel', (.25, .25, .25), 0)
for j in range(1, 9): R.box((0, .0012, j * .6), (X1 - X0, .0024, .006), 'steel', (.25, .25, .25), 0)
def shut(x, z, yaw, seed, H_=2.12, w=.60, d=.86, dead=False):       # closed cabinet: a slotted door with the lights of the machines behind it
    g = random.Random(seed)
    with Put(R, x, 0, z, yaw):
        R.box((0, H_ / 2 + .02, -.01), (w - .006, H_ - .04, d - .03), 'paint', INK, .006); R.box((0, .02, 0), (w - .05, .04, d - .08), 'rubber', BLACK, 0); f = d / 2 - .008
        R.box((0, H_ / 2 + .02, f), (w - .03, H_ - .08, .022), 'paint', (.045, .05, .058), .005); R.quad((-w * .40, .16, f + .0118), (w * .33, .16, f + .0118), (w * .33, H_ - .14, f + .0118), (-w * .40, H_ - .14, f + .0118), 'rubber', BLACK)
        for k in range(30): R.box((-w * .035, .19 + k * (H_ - .36) / 29, f + .014), (w * .73, .016, .005), 'paint', (.06, .066, .076), 0)
        y = .23
        while y < H_ - .22:
            n = g.choice((2, 3, 6, 9))
            if not dead and g.random() < .75: [R.quad(*[(-w * .34 + q * .030 + a, y + b, f + .0175) for a, b in ((0, 0), (.012, 0), (.012, .005), (0, .005))], 'glow' if g.random() < .93 else 'red') for q in range(n)]
            y += (H_ - .36) / 29 * g.choice((1, 1, 2, 3))
        R.box((w * .40, 1.08, f + .02), (.022, .20, .022), 'steel', r=.006); R.box((w * .40, 1.22, f + .014), (.034, .05, .008), 'plastic', DARK, .003, seg=1); R.box((-w * .02, H_ - .075, f + .013), (.20, .045, .004), 'plastic', (.6, .62, .64), .001, seg=1); line(R, [(-w * .02 - .08, H_ - .075, f + .0158), (-w * .02 + g.uniform(0, .07), H_ - .075, f + .0158)], (0, 0, 1), .014, 'plastic', BLACK); [R.box((-w * .47, y_, f + .008), (.014, .09, .02), 'steel', r=.003, seg=1) for y_ in (.3, H_ - .3)]
        block(R, -w / 2, w / 2, -d / 2, d / 2)
def row(z, xs, yaw, s0, open_=(), dead=()):
    for i, x in enumerate(xs):
        if i in open_: rack(R, x, z, yaw, 2.12, .60, .86, s0 + i, INK, back=False)
        else: shut(x, z, yaw, s0 + i, dead=i in dead)
row(1.48, [-5.39 + i * .605 for i in range(7)], 0, 100, (2,), (5,)); row(1.48, [-.30 + i * .605 for i in range(6)], 180, 120, (1,)); row(3.15, [-4.55 + i * .605 for i in range(8)], 0, 140, (3,)); row(3.15 + 0, [1.0], 0, 160)
row(4.95, [-5.36 + i * .605 for i in range(12)], 180, 180, (3, 8), (6,))
for a, b, z in ((-5.6, -1.5, 1.92), (-.55, 3.0, 1.03), (-4.8, 0, 3.6), (-5.6, 1.5, 4.50)): R.lamp((a, 2.135, z), (b, 2.135, z), (0, .5, 1 if z in (1.92, 3.6) else -1), .012, 'glow', False)       # cold lines along the tops
# cables overhead: trays along the rows, falls into the cabinets
for z, s_ in ((1.48, 1), (3.15, 2), (4.95, 3)): tray(R, (-5.6, 2.36, z), (3.4 if z < 4.9 else 5.6, 2.36, z), .42, 12, s_, .32)
tray(R, (2.3, 2.52, .2), (2.3, 2.52, 5.2), .30, 8, 6, .16); tray(R, (-5.0, 2.52, .2), (-5.0, 2.52, 5.2), .30, 8, 7, .16)
for i in range(26):
    z = (1.48, 3.15, 4.95)[i % 3]; x = G.uniform(-5.2, 1.6); o = G.uniform(-.18, .18); R.pipe([(x - .2, 2.38, z + o), (x, 2.38, z + o), (x + .02, 2.12, z + o * .8)], G.uniform(.007, .013), 'rubber', G.choice(((1, 1, 1), (.6, 2.6, 6), (8, 2.4, .5), (1.6, 1.6, 1.6))), n=7, bend=.09)
duct(R, (-5.6, 2.52, .24), (-.75, 2.52, .24), .12, (.35, .37, .4)); duct(R, (1.3, 2.52, .24), (5.6, 2.52, .24), .12, (.35, .37, .4))
for x, z, along in ((-3.6, 2.32, 1), (-.9, .62, 1), (-2.6, 4.05, 1), (1.7, 2.45, 1), (4.5, 1.2, 1), (4.5, 4.4, 1), (-5.0, .62, 1)): R.lamp((x - .5, H - .006, z), (x + .5, H - .006, z), (0, -1, 0), .10)
# --- the clearing: the first officer's core
C = V((4.35, 0, 3.05)); lat = lambda prof, mat, tint, n=40, y=0.: R.lathe((C.x, y, C.z), (0, 1, 0), prof, mat, tint, n)
lat([(.78, 0), (.80, .02), (.80, .10), (.74, .13)], 'paint', (.06, .065, .075)); lat([(.62, .12), (.62, .20), (.50, .26), (.46, .55), (.50, .60), (.50, .66), (.44, .69)], 'steel', (.30, .32, .35)); lat([(.44, 1.86), (.50, 1.89), (.50, 1.97), (.46, 2.03), (.40, 2.30), (.52, 2.42), (.52, 2.70)], 'steel', (.30, .32, .35))
lat([(.20, .68), (.24, .72), (.24, .78), (.17, .82), (.17, 1.74), (.24, 1.78), (.24, 1.84), (.20, 1.88)], 'plastic', (.05, .055, .065)); [lat([(.171, y), (.205, y + .004), (.205, y + .034), (.171, y + .038)], 'steel' if k % 2 else 'plastic', (.55, .5, .42) if k % 2 else (.09, .10, .12), 32) for k, y in enumerate(.86 + i * .067 for i in range(13))]
for k in range(4): y = .905 + k * .201; lat([(.186, y + .002), (.190, y + .005), (.190, y + .012), (.186, y + .015)], 'glow', WHITE, 32)
for i in range(8):
    t = i * pi / 4 + .2; c, s_ = math.cos(t), math.sin(t); R.cyl((C.x + c * .43, .66, C.z + s_ * .43), (C.x + c * .43, 1.90, C.z + s_ * .43), .014, 'steel', n=12); [R.lathe((C.x + c * .43, y, C.z + s_ * .43), (0, 1, 0), [(.024, 0), (.026, .004), (.026, .026), (.024, .03)], 'steel', BRASS, 10) for y in (.69, 1.27, 1.84)]
    R.pipe([(C.x + c * .20, 1.86, C.z + s_ * .20), (C.x + c * .30, 1.80, C.z + s_ * .30), (C.x + c * .31, 1.0 + (i % 3) * .2, C.z + s_ * .31), (C.x + c * .19, .94 + (i % 3) * .2, C.z + s_ * .19)], .008, 'rubber', (1, 1, 1) if i % 2 else (.6, 2.6, 6), n=7, bend=.05)
    R.pipe([(C.x + c * .48, .22, C.z + s_ * .48), (C.x + c * .66, .20, C.z + s_ * .66), (C.x + c * .70, .02, C.z + s_ * .70)], .022, 'rubber', WHITE, n=10, bend=.05)
lat([(.445, .665), (.455, .67), (.455, .685), (.445, .69)], 'glow', WHITE); A['posts'].append([C.x, C.z, .8])
with Put(R, 3.42, 0, 3.05, -90):                            # the desk where one talks to it: a dead face, a key switch, a lever under a guard
    R.loft([[(a * w, y, z + b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d, z in ((0, .30, .16, 0), (.06, .30, .16, 0), (.08, .22, .11, 0), (.86, .24, .13, 0), (.92, .34, .20, 0))], 'paint', (.07, .076, .088)); T = Matrix.Rotation(.42, 3, 'X'); R.box((0, .96, 0), (.70, .05, .44), 'plastic', DARK, .008, T); p = lambda x, u, h=.026: V((x, .96, 0)) + T @ V((0, h, u)); scr(R, p(-.12, -.02, .03), T @ V((0, 1, 0)), .38, .26, 'log', T @ V((0, 0, -1)))
    R.box(p(.22, -.05), (.12, .010, .24), 'paint', ORANGE, .003, T, 1); R.box(p(.22, -.05, .034), (.05, .004, .18), 'rubber', BLACK, 0, T); R.cyl(p(.22, .03, .03), p(.22, .01, .13), .009, 'steel', n=10); R.lathe(p(.22, .01, .125), T @ V((0, 1, -.2)), [(.012, 0), (.020, .008), (.020, .026), (.010, .034)], 'plastic', (.6, .04, .02), 16); [R.cyl(p(-.27 + i * .05, .17), p(-.27 + i * .05, .17, .040), .013, 'plastic', (IVORY, ORANGE, (.1, .4, .3), IVORY, (.5, .05, .03))[i % 5], n=12, e=.002) for i in range(7)]; block(R, -.35, .35, -.22, .22)
# --- what the last watch left: an opened floor tile, a laptop on a crate, a blanket, a torch
with Put(R, 4.75, 0, 1.12, 12):
    R.box((0, .0045, 0), (.60, .006, .60), 'rubber', (.25, .25, .25), 0); [R.box((a * .30, .012, 0), (.025, .024, .62), 'steel', r=.003, seg=1) for a in (-1, 1)]; [R.box((0, .012, b * .30), (.62, .024, .025), 'steel', r=.003, seg=1) for b in (-1, 1)]; [R.pipe([(-.28, .015, -.2 + i * .06), (-.05, .03 + .012 * (i % 3), -.18 + i * .055), (.10, .025, -.05 + i * .04), (.28, .015, -.2 + i * .06)], .011, 'rubber', ((1, 1, 1), (.6, 2.6, 6), (8, 2.4, .5), (1.6, 1.6, 1.6))[i % 4], n=7, bend=.08) for i in range(7)]; R.box((.50, .30, .0), (.59, .035, .59), 'steel', (.4, .42, .45), .004, Matrix.Rotation(-1.33, 3, 'Z'))
with Put(R, 5.2, 0, 2.0, -70):
    R.box((0, .17, 0), (.56, .34, .38), 'plastic', (.09, .12, .10), .015); [R.box((q * .18, .26, .194), (.05, .07, .015), 'steel', r=.004) for q in (-1, 1)]; R.box((0, .352, .03), (.34, .018, .24), 'plastic', DARK, .005); [R.box((-.14 + i * .028, .363, -.03 + j * .026), (.022, .004, .020), 'plastic', (.18, .19, .2), 0) for i in range(11) for j in range(4)]; scr(R, (0, .485, -.105), V((0, .25, 1)), .33, .21, 'sys', V((0, 1, -.25))); block(R, -.28, .28, -.2, .2)
crease(R, 4.55, 5.55, 4.60, 5.25, .055, (.18, .20, .16), .05, 6, mat='cloth', n=30, m=20); pillow(R, 5.30, .05, 4.95, .34, .42, .10, 5, (.30, .34, .40)); mug(R, 4.42, 0, 4.72, (.5, .5, .5)); R.lathe((4.36, .022, 4.45), (.9, 0, .4), [(.014, 0), (.016, .005), (.016, .12), (.022, .15), (.022, .175)], 'plastic', (.6, .35, .04), 16); paper(R, 4.1, .001, 4.75, 40, 3)
R.pipe([(3.55, .012, 1.55), (3.9, .012, 1.9), (4.3, .012, 1.65), (4.75, .012, 1.35)], .008, 'rubber', (8, 2.4, .5), n=8, bend=.2)
ext(R, 1.15, .13, (0, 1)); handset(R, 1.62, 1.45, .024); vent(R, (-3.4, 1.55, .026), 1.0, .5); scr(R, (3.0, 1.60, .06), (0, 0, 1), .9, .52, 'pwr')
R.M = at(X1, 0, 1.6, -90); R.box((0, 1.45, .10), (.9, 1.2, .16), 'paint', FOG, .008); R.box((0, 1.45, .185), (.82, 1.12, .012), 'paint', (.10, .11, .13), .004); [R.box((-.30 + (i % 7) * .10, 1.84 - (i // 7) * .20, .197), (.05, .09, .016), 'plastic', DARK, .003, seg=1) for i in range(28)]; [R.box((-.30 + (i % 7) * .10, 1.84 - (i // 7) * .20 + (.018 if i not in (9, 10, 17) else -.018), .210), (.022, .034, .018), 'plastic', IVORY if i not in (9, 10, 17) else ORANGE, .002, seg=1) for i in range(28)]; R.M = Matrix.Identity(4)
R.M = at(X1, 0, 3.7, -90); vent(R, (0, 1.6, .026), 1.2, .8, k=14); R.M = Matrix.Identity(4)
A['views'] = [[(0, 1.6, .3), (-3.0, 1.2, .9)], [(.9, 1.6, .5), (4.6, 1.0, 2.8)], [(-1.45, 1.6, 2.32), (-5.4, 1.2, 2.5)], [(2.2, 1.6, 4.1), (4.5, 1.1, 3.0)], [(1.4, 1.6, 4.05), (-4.5, 1.1, 4.1)], [(2.7, 1.55, 2.5), (5.4, .6, 1.2)]]
A['wish'] = ['서버실', '부함장 핵', '낮은 온도 유지']; bake(R, 'servers', out(), eyes(X0, X1, D, H))
