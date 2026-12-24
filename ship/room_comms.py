"""The signals room: padded green walls, five chairs, and people who listen to the dark.   blender -b --factory-startup --python room_comms.py -- ../game/godot/models"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_command_parts import *
R = Room(51); A = R.A; X0, X1, D, H = -8.7, 8.7, 5.4, 2.6; MOSS, SAGE, FOAM, AMBER = (.085, .125, .085), (.38, .44, .34), (.075, .115, .095), (.70, .36, .05); G = random.Random(5)
shell(R, X0, X1, D, H, MOSS, SAGE, AMBER, 'cloth', (.16, .17, .13)); reds(R, X0, X1, D); beacon(R, .95, H - .1, .2)
for x in (-3.4, 3.4): rib(R, x, D, H, (.05, .07, .055), .16, AMBER)
def foam(o, r, u, n, w, h, s_=.12, d=.055):                # pyramids of sound-eating foam on a wall
    o, r, u, n = V(o), V(r), V(u), V(n); a, b = int(w / s_), int(h / s_); vs, fs = [], []
    for i in range(a):
        for j in range(b): k = len(vs); p = o + r * i * s_ + u * j * s_; vs += [p + n * .006, p + r * s_ + n * .006, p + r * s_ + u * s_ + n * .006, p + u * s_ + n * .006, p + (r + u) * s_ / 2 + n * d]; fs += [[k, k + 1, k + 4], [k + 1, k + 2, k + 4], [k + 2, k + 3, k + 4], [k + 3, k, k + 4]]
    R.add(vs, fs, 'cloth', FOAM, smooth=False); R.box(o + r * a * s_ / 2 + u * b * s_ / 2 + n * .004, (a * s_ + .02, b * s_ + .02, .008), 'rubber', BLACK, 0, Matrix((r, u, n)).transposed())
for a, b in ((-8.5, -3.6), (-3.2, 3.2), (3.6, 8.5)): foam((b, 1.98, D - .024), (-1, 0, 0), (0, 1, 0), (0, 0, -1), b - a, .52)
for a, b in ((-8.5, -5.6), (-3.2, -.75), (3.6, 5.6)): foam((a, 1.02, .024), (1, 0, 0), (0, 1, 0), (0, 0, 1), b - a, 1.0)
# --- the bench: five stations along the far wall
for a, b in ((-8.2, -3.55), (-3.25, 3.25), (3.55, 8.2)):
    m, L = (a + b) / 2, b - a; R.box((m, .735, D - .46), (L, .04, .86), 'paint', (.30, .33, .27), .008); R.box((m, .735, D - .893), (L, .044, .012), 'rubber', WHITE, .005); R.box((m, .40, D - .10), (L, .62, .03), 'paint', MOSS, .003); R.block(a, b, D - .9, D); n = round(L / 1.6)
    for i in range(n + 1): R.box((a + .03 + i * (L - .06) / n, .36, D - .44), (.04, .71, .76), 'paint', (.10, .13, .10), .006)
    R.box((m, 1.40, D - .19), (L, 1.10, .30), 'paint', (.10, .125, .105), .010); R.lamp((a + .15, 1.905, D - .40), (b - .15, 1.905, D - .40), (0, -1, -.1), .05); R.box((m, 1.94, D - .33), (L, .05, .22), 'paint', DARK, .006)
def station(x, s_):                                       # frame: back to the wall, front towards the room
    g = random.Random(s_)
    with Put(R, x, 0, D, 180):
        f = .342; wave(R, (-.38, 1.60, f), (0, 0, 1), .62, .34, s_, rows=1); wave(R, (.36, 1.66, f), (0, 0, 1), .56, .22, s_ + 9, rows=3); scr(R, (.36, 1.33, .352), (0, 0, 1), .56, .30, ('log', 'sys', 'tac', 'log', 'pwr')[s_ % 5])
        for i in range(6):                                 # tuning knobs, one big
            x_, y_ = -.62 + (i % 6) * .095, 1.33; R.lathe((x_, y_, f - .002), (0, 0, 1), [(.030, 0), (.030, .003), (.021, .004), (.019, .026), (.016, .028)], 'plastic', DARK, 18); R.box((x_ + .012 * math.sin(i), y_ + .011, f + .0275), (.003, .014, .002), 'plastic', IVORY, 0, Matrix.Rotation(-math.sin(i), 3, 'Z')); [R.box((x_ + math.sin(t) * .037, y_ + math.cos(t) * .037, f - .001), (.0015, .007, .001), 'plastic', IVORY, 0, Matrix.Rotation(-t, 3, 'Z')) for t in (-2.2 + k * .55 for k in range(9))]
        for i in range(12): R.box((-.63 + i * .046, 1.22, f), (.030, .024, .010), 'plastic', (IVORY, IVORY, AMBER, (.1, .35, .25))[g.randrange(4)], .002, seg=1); g.random() < .3 and R.box((-.63 + i * .046, 1.246, f), (.010, .005, .004), 'glow', r=0)
        for i in range(24):
            cx, cy = -.63 + (i % 12) * .046, 1.13 - (i // 12) * .05; R.lathe((cx, cy, f - .002), (0, 0, 1), [(.011, 0), (.011, .004), (.006, .005)], 'steel', BRASS, 10)
        for k in range(4): a_, b_ = g.randrange(12), g.randrange(12); c = ((.6, .05, .03), (.7, .5, .05), (.05, .3, .6), (.7, .7, .65))[k]; p, q = (-.63 + a_ * .046, 1.13, f), (-.63 + b_ * .046, 1.08, f); [R.cyl(z_, (z_[0], z_[1], f + .035), .007, 'plastic', c, n=8, e=.001) for z_ in (p, q)]; R.pipe([(p[0], p[1], f + .03), (p[0], p[1] - .03, f + .06), ((p[0] + q[0]) / 2, .97, f + .07), (q[0], q[1] - .03, f + .06), (q[0], q[1], f + .03)], .0035, 'rubber', tuple(v * 9 for v in c), n=6, bend=.03)
        R.box((.36, 1.03, f - .001), (.52, .18, .006), 'steel', (.3, .32, .3), .002, seg=1); [R.box((.14 + i * .055, 1.03, f + .003), (.006, .14, .003), 'rubber', BLACK, 0) for i in range(9)]; [R.box((.14 + i * .055, 1.03 + g.uniform(-.055, .055), f + .012), (.026, .016, .018), 'plastic', IVORY if i % 4 else AMBER, .003, seg=1) for i in range(9)]
        keyboard(R, .05, .756, .62, 0, (.13, .14, .12), .40); paper(R, -.42, .756, .62, g.uniform(-12, 12), 3); pen(R, -.27, .757, .60, g.uniform(20, 80)); R.lathe((.60, .756, .56), (0, 1, 0), [(.055, 0), (.057, .004), (.05, .015), (.012, .02)], 'steel', n=22); R.pipe([(.60, .77, .56), (.60, .95, .54), (.50, 1.03, .66)], .005, 'steel', n=8, bend=.08); R.lathe((.50, 1.03, .66), (-.5, .2, .6), [(.012, 0), (.018, .006), (.018, .05), (.008, .06)], 'rubber', WHITE, 14)
XS = [-7.2, -4.9, -1.75, 1.3, 4.9, 7.0]
for i, x in enumerate(XS): station(x, i + 1); chair(R, x + (.1, -.15, .05, .5, -.1, .1)[i], (4.12, 4.2, 4.05, 3.7, 4.15, 4.1)[i], (8, -14, 4, 70, -6, 160)[i], (.13, .16, .11), high=i == 2)
for x, z, y, yw in ((-6.75, 4.78, .756, 30), (-1.3, 4.72, .756, -20), (4.45, 4.75, .756, 60), (7.55, 4.8, .756, 10)): headset(R, x, y, z, yw)
[(R.pipe([(x, 1.16, 5.03), (x, 1.16, 4.97), (x, 1.19, 4.965)], .006, 'steel', n=8), ) for x in (-5.74, .46)]; [headset(R, x, 1.075, 4.955, 0, lying=False) for x in (-5.74, .46)]
for x, z, yw, t in ((-7.95, 4.75, 0, AMBER), (2.05, 4.8, 0, (.35, .4, .34)), (5.6, 4.78, 0, (.7, .68, .6))): mug(R, x, .756, z, t)
R.box((2.6, .80, 4.95), (.30, .09, .24), 'plastic', DARK, .01); R.quad((2.48, .846, 4.99), (2.72, .846, 4.99), (2.72, .846, 5.05), (2.48, .846, 5.05), 'rubber', BLACK); R.loft([[(2.48, y, z), (2.72, y, z)] + [(2.72, y + .001, z), (2.48, y + .001, z)] for y, z in ((.85, 4.98), (.93, 4.93), (.90, 4.80), (.775, 4.68), (.758, 4.58), (.70, 4.49), (.40, 4.47), (.12, 4.42), (.015, 4.32), (.004, 4.0))], 'cloth', (1.1, 1.08, .98), (False, False))      # the printer has been running on its own
# --- west end: recorders with turning reels, tapes; east end: transmitter, waveguides out to the aerials
R.piece = ''
for k in range(3):
    x = 1.35 + k * .98; z = 0
    with Put(R, X0, 0, x, 90):
        R.box((0, 1.0, .33), (.94, 2.0, .62), 'paint', (.21, .25, .20), .010); R.box((0, 1.48, .645), (.86, .90, .012), 'steel', (.55, .57, .52), .003)
        for q in (-1, 1):
            nm = f'Reel{k * 2 + (q + 1) // 2}'; c = (q * .21, 1.68, .652); R.piece = nm; w_ = R.M @ V(c); A['pieces'][nm] = [w_.x, w_.y, w_.z]; R.lathe(c, (0, 0, 1), [(.185, .024), (.19, .025), (.19, .028), (.10, .029), (.035, .029)], 'steel', (.8, .8, .8), 40, caps=(True, False)); R.lathe(c, (0, 0, 1), [(.12 + .03 * q * (1 - k * .5), .002), (.12 + .03 * q * (1 - k * .5), .022)], 'plastic', (.09, .035, .02), 36); R.lathe(c, (0, 0, 1), [(.04, .02), (.04, .045), (.03, .05)], 'plastic', IVORY, 20); [R.box((c[0] + math.cos(t) * .11, c[1] + math.sin(t) * .11, .6825), (.10, .035, .002), 'rubber', BLACK, 0, Matrix.Rotation(t, 3, 'Z')) for t in (.3, .3 + 2 * pi / 3, .3 + 4 * pi / 3)]; R.piece = ''
        R.box((0, 1.33, .665), (.20, .09, .035), 'plastic', DARK, .008); [R.cyl((q * .15, 1.36, .65), (q * .15, 1.36, .69), .014, 'steel', n=14) for q in (-1, 1)]; line(R, [(-.21 - .1, 1.60, .668), (-.15, 1.345, .668), (.15, 1.345, .668), (.31, 1.60, .668)], (0, 0, 1), .006, 'plastic', (.09, .035, .02))
        for q in (-1, 1): R.box((q * .20, 1.17, .653), (.24, .12, .01), 'plastic', (.75, .70, .52), .003, seg=1); line(R, [(q * .20 - .09 + j * .02, 1.19 + .012 * math.sin(j * pi / 9), .6585) for j in range(10)], (0, 0, 1), .002, 'plastic', BLACK); line(R, [(q * .20, 1.125, .659), (q * .20 + .05 * (k - 1), 1.20, .659)], (0, 0, 1), .002, 'plastic', (.6, .04, .02))
        [R.box((-.22 + i * .11, 1.06, .655), (.07, .035, .018), 'plastic', (IVORY, IVORY, AMBER, IVORY, (.55, .05, .03))[i], .004, seg=1) for i in range(5)]; R.box((0, .52, .645), (.86, .86, .014), 'paint', (.16, .19, .155), .004); vent(R, (0, .40, .652), .7, .40, k=10); screw(R, (.38, .88, .652), (0, 0, 1), .01); block(R, -.47, .47, 0, .66)
R.lamp((-7.7, H - .006, 1.0), (-7.7, H - .006, 3.6), (0, -1, 0), .12)
[A['moves'].append(f'Reel{i}: 제 앞쪽 축(+x)으로 천천히 돎') for i in range(6)]
R.M = at(X1, 0, 2.3, -90)
for k in range(3): rack(R, -1.2 + k * .64, .46, 0, 2.0, .62, .86, 70 + k, (.12, .145, .115), back=False)
with Put(R, 1.05, 0, .36, 0):
    R.box((0, 1.0, 0), (1.1, 2.0, .68), 'paint', (.21, .25, .20), .012); R.box((0, 1.45, .345), (.98, .8, .014), 'steel', (.5, .52, .48), .003); [(R.lathe((x_, 1.68, .35), (0, 0, 1), [(.085, 0), (.09, .004), (.09, .02), (.08, .024), (.078, .016), (0, .016)], 'plastic', DARK, 28), R.lathe((x_, 1.68, .3665), (0, 0, 1), [(.077, 0), (0, .0005)], 'plastic', (.8, .76, .6), 28, caps=(False, False)), line(R, [(x_, 1.65, .3685), (x_ + .05 * math.sin(a_), 1.65 + .07 * math.cos(a_), .3685)], (0, 0, 1), .003, 'plastic', (.55, .04, .02))) for x_, a_ in ((-.33, -.6), (-.11, .3), (.11, .8), (.33, -.2))]; R.lathe((0, 1.33, .35), (0, 0, 1), [(.13, 0), (.13, .012), (.115, .016), (.10, .05), (.08, .055)], 'plastic', DARK, 36); R.box((0, 1.39, .407), (.012, .05, .004), 'plastic', AMBER, 0); R.pipe([(.30, 1.40, .35), (.30, 1.40, .42), (.30, 1.25, .42), (.30, 1.25, .35)], .010, 'steel', n=10, bend=.02); vent(R, (0, .55, .345), .8, .7, k=16); block(R, -.55, .55, -.36, .36)
R.M = Matrix.Identity(4)
def guide(pts):                                           # brass waveguide: square tube with flanges
    for a, b in zip(pts, pts[1:]): a, b = V(a), V(b); d = b - a; L = d.length; q = Matrix.Identity(3) if abs(d.x) > .1 else Matrix.Rotation(pi / 2, 3, 'Y') if abs(d.z) > .1 else Matrix.Rotation(pi / 2, 3, 'Z'); R.box((a + b) / 2, (L + .06, .085, .055) if abs(d.y) < .1 else (L + .06, .085, .055), 'steel', BRASS, .004, q, 1); [R.box(a + d * t, (.018, .13, .10), 'steel', (1.1, .8, .4), .003, q, 1) for t in ((.12, .88) if L < 1.4 else (.08, .36, .64, .92))]
for i in range(3): z = 1.08 + i * .16; guide([(8.3, 1.98, z), (8.3, 2.38 - i * 0, z), (4.2 - i * .25, 2.38, z), (4.2 - i * .25, 2.38, .12)])
# --- the near wall: maps of beacons, clocks for several ports, a log shelf, a couch for the off watch
for i in range(4):
    x = 1.35 + i * .50; R.lathe((x, 1.92, .024), (0, 0, 1), [(.15, 0), (.155, .005), (.155, .03), (.142, .036), (.138, .028), (0, .028)], 'plastic', DARK, 36); R.lathe((x, 1.92, .0525), (0, 0, 1), [(.136, 0), (0, .0005)], 'plastic', (.82, .80, .72), 36, caps=(False, False)); [R.box((x + math.sin(t) * .115, 1.92 + math.cos(t) * .115, .0538), (.004, .018, .001), 'plastic', BLACK, 0, Matrix.Rotation(-t, 3, 'Z')) for t in (k * pi / 6 for k in range(12))]; [line(R, [(x, 1.92, .055 + l * .001), (x + math.sin(t) * l_, 1.92 + math.cos(t) * l_, .055 + l * .001)], (0, 0, 1), w_, 'plastic', c) for l, (t, l_, w_, c) in enumerate(((i * 1.3 + .4, .07, .008, BLACK), (2.2, .10, .005, BLACK), (4.4, .11, .002, (.6, .04, .02))))]; R.box((x, 1.72, .030), (.26, .05, .008), 'steel', BRASS, .002, seg=1)
handset(R, .98, 1.42, .024) if False else handset(R, 1.12, 1.38, .024)
scr(R, (2.4, 1.36, .06), (0, 0, 1), .95, .46, 'tac'); ext(R, 3.15, .13, (0, 1)); vent(R, (-4.4, 2.3, .026), .8, .22)
with Put(R, -4.5, 0, .0, 0):
    R.box((0, .24, .44), (2.0, .20, .76), 'plastic', (.10, .13, .09), .03, seg=3); R.box((0, .40, .46), (1.96, .14, .72), 'cloth', (.20, .24, .16), .045, seg=4); R.box((0, .70, .13), (1.96, .46, .15), 'cloth', (.20, .24, .16), .05, Matrix.Rotation(-.12, 3, 'X'), 4); [R.box((q * 1.02, .40, .44), (.10, .46, .80), 'plastic', (.10, .13, .09), .03, seg=3) for q in (-1, 1)]; [R.cyl((a * .9, 0, b), (a * .9, .15, b), .02, 'steel', n=12) for a in (-1, 1) for b in (.14, .74)]; pillow(R, -.72, .47, .46, .40, .52, .12, 6, (.70, .68, .58)); crease(R, -.30, .92, .16, .80, .50, (.42, .20, .06), .03, 3, .22, n=30); block(R, -1.07, 1.07, 0, .84)
with Put(R, -6.9, 0, 0, 0):
    R.box((0, .92, .025), (1.5, 1.82, .01), 'paint', MOSS, 0); [R.box((q * .75, .92, .17), (.03, 1.84, .30), 'paint', (.16, .19, .155), .004) for q in (-1, 1)]; [R.box((0, y, .17), (1.5, .025, .30), 'paint', (.16, .19, .155), .004) for y in (.10, .52, .94, 1.36, 1.83)]
    for j, y in enumerate((.113, .533, .953, 1.373)):       # boxed tapes and logs, each on its own spot
        x_ = -.72
        while x_ < .66:
            t = G.uniform(.024, .05)
            if G.random() < .86: h_ = .30 if j % 2 else .27; c = G.choice(((.45, .36, .2), (.2, .23, .18), (.52, .5, .42), (.35, .12, .05), (.12, .2, .22))); R.box((x_ + t / 2, y + h_ / 2, .19), (t - .002, h_, .24), 'cloth', c, .002, seg=1); R.box((x_ + t / 2, y + h_ * .72, .3108), (t * .7, .07, .001), 'cloth', (1.1, 1.05, .9), 0)
            x_ += t
    block(R, -.77, .77, 0, .33)
with Put(R, 6.6, 0, 0, 0): R.box((0, 1.5, .035), (1.9, 1.05, .02), 'paint', (.12, .10, .06), .005); R.box((0, 1.5, .0465), (1.82, .97, .003), 'cloth', (.50, .47, .34), 0); [R.cyl((x_, y_, .047), (x_, y_, .062), .010, 'plastic', c, n=10) for x_, y_, c in [(G.uniform(-.8, .8), G.uniform(1.08, 1.92), G.choice(((.6, .05, .03), AMBER, (.05, .3, .3)))) for _ in range(22)]]; P = [(G.uniform(-.8, .8), G.uniform(1.1, 1.9), .058) for _ in range(7)]; [line(R, [a, b], (0, 0, 1), .003, 'cloth', (.6, .06, .03)) for a, b in zip(P, P[1:])]; [line(R, [(-.9, 1.05 + i * .13, .0482), (.9, 1.05 + i * .13, .0482)], (0, 0, 1), .0012, 'plastic', (.25, .22, .15)) for i in range(8)]; [line(R, [(-.85 + i * .19, 1.03, .0482), (-.85 + i * .19, 1.97, .0482)], (0, 0, 1), .0012, 'plastic', (.25, .22, .15)) for i in range(10)]
with Put(R, 6.6, 0, .36, 0): R.box((0, .72, 0), (1.5, .03, .60), 'paint', (.30, .33, .27), .006); [R.box((q * .70, .35, 0), (.04, .70, .54), 'paint', (.10, .13, .10), .005) for q in (-1, 1)]; [folder(R, -.5 + i * .03, .735 + i * .013, .02, i * 7 - 8, ((.38, .28, .14), MOSS, (.30, .05, .03), NAVY)[i], .012) for i in range(4)]; R.lathe((.45, .735, 0), (0, 1, 0), [(.07, 0), (.075, .01), (.07, .20), (.045, .25), (.03, .26), (.034, .29)], 'steel', n=26); mug(R, .25, .735, .08, AMBER); headset(R, -.05, .735, .05, 40, (.35, .1, .04)); block(R, -.75, .75, -.32, .3)
for a, b in ((-6.4, -3.9), (-2.5, 0.), (.6, 2.9), (4.2, 6.7)): R.lamp((a, H - .006, 2.4), (b, H - .006, 2.4), (0, -1, 0), .14)
tray(R, (-8.4, 2.44, 4.35), (8.4, 2.44, 4.35), .30, 9, 4, .14)
A['views'] = [[(0, 1.6, .5), (-2.2, 1.15, 5.2)], [(-2.6, 1.6, 1.2), (-8.6, 1.1, 3.0)], [(3.0, 1.6, 3.5), (8.6, 1.2, 1.6)], [(-1.9, 1.5, 3.55), (-1.6, 1.15, 5.2)], [(7.6, 1.6, 3.6), (-2.5, 1.1, 2.6)], [(-2.2, 1.6, 3.4), (-6.0, .8, .2)]]
A['wish'] = ['통신실', '송신 중 조용히', '구조 신호 기록']; bake(R, 'comms', out(), eyes(X0, X1, D, H))
