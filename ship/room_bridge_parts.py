"""What the bridges of the smaller ships are put together from: walls of any outline with windows let into them, the captain's chair, stations, the plot."""
from room_command_parts import *
import room_drive_parts as DP
Y_ = V((0, 1, 0))
def bx(R, c, d, m, t=WHITE, r=.004, rot=None): R.box(c, d, m, t, r, rot, 1)
def hull(R, W, WIN, H, lo, hi, fr, line, sill, top, split, dw=1.0, floor=(1.25, 1.35, 1.35), ceil=(.42, .47, .45), seed=4, panel=1.1, wiper=True, rough='rubber'):
    """walls round the outline W, first side with the door in its middle; WIN: side -> [(from, to)] along it"""
    g = random.Random(seed); A = R.A; A.setdefault('glass', []); N = len(W); x0 = W[0][0]
    R.add([(x, 0, z) for x, z in W], [list(range(N))[::-1]], rough, floor, smooth=False); R.add([(x, H, z) for x, z in W], [list(range(N))], 'panel', ceil, smooth=False)
    for k in range(N):
        a, b = V((W[k][0], 0, W[k][1])), V((W[(k + 1) % N][0], 0, W[(k + 1) % N][1])); L = (b - a).length; d = (b - a) / L; n = V((-d.z, 0, d.x)); rot = Matrix((d, Y_, n)).transposed(); door = [(-x0 - dw / 2, -x0 + dw / 2, 0, 2.1)] if k == 0 else []; win = [(p, q, sill, top) for p, q in WIN.get(k, [])]; P = lambda s, y, o=0.: a + d * s + Y_ * y + n * o
        R.wall(W[k], W[(k + 1) % N], 0, H, 'rubber', BLACK, door + win, cut=2.4); c = max(1, round(L / panel)); w = L / c
        for i in range(c):
            for y0, y1, t in ((.12, split - .07, lo), (split, 2.13, hi), (2.16, H - .01, hi)):
                seg = [(i * w + .005, (i + 1) * w - .005)]
                for h in door + win:
                    if y0 < h[3] + .05 and y1 > h[2] - .05: seg = [q for s_ in seg for q in ((s_[0], min(s_[1], h[0] - .09)), (max(s_[0], h[1] + .09), s_[1])) if q[1] - q[0] > .04]
                for s0, s1 in seg:
                    bx(R, P((s0 + s1) / 2, (y0 + y1) / 2, .012), (s1 - s0, y1 - y0, .024), 'paint', tuple(q * g.uniform(.94, 1.05) for q in t), .005, rot)
                    if s1 - s0 > .4 and y1 - y0 > .5: [screw(R, P(s, y, .024), n, .007) for s in (s0 + .05, s1 - .05) for y in (y0 + .05, y1 - .05)]
        for p, q, y0, y1 in win: e = 2.13 if y1 < 2.0 else H - .01; bx(R, P((p + q) / 2, (y1 + .06 + e) / 2, .012), (q - p + .16, e - y1 - .06, .024), 'paint', hi, .005, rot)          # over the glass
        for s0, s1 in ([(0, L)] if not door else [(0, door[0][0] - .09), (door[0][1] + .09, L)]): m = (s0 + s1) / 2; bx(R, P(m, split - .035, .016), (s1 - s0, .06, .03), 'paint', line, .004, rot); bx(R, P(m, .06, .012), (s1 - s0, .115, .024), 'steel', r=.003, rot=rot); R.lamp(P(s0 + .15, .135, .032), P(s1 - .15, .135, .032), n, .018, 'red', False)
        for p, q, y0, y1 in win:                           # thick frame, deep reveal, a pane, bolts
            m, l, h = (p + q) / 2, q - p, y1 - y0; e = max(3, round(l / .5))
            for y in (y0, y1): bx(R, P(m, y, -.06), (l + .16, .09, .24), 'paint', fr, .010, rot); [R.lathe(P(p + .10 + i * (l - .2) / (e - 1), y, .06), n, [(.014, 0), (.014, .008), (.009, .011)], 'steel', n=6) for i in range(e)]
            for s in (p, q): bx(R, P(s, (y0 + y1) / 2, -.06), (.09, h + .08, .24), 'paint', fr, .010, rot)
            bx(R, P(m, y0 + .055, -.05), (l - .09, .02, .20), 'rubber', (1.5, 1.5, 1.5), 0, rot); A['glass'].append([[round(v, 3) for v in P(s, y, -.10)] for s, y in ((p + .04, y0 + .04), (q - .04, y0 + .04), (q - .04, y1 - .04), (p + .04, y1 - .04))])
            if wiper: R.pipe([P(p + .12, y0 + .075, -.02), P(p + .12 + l * .42, y0 + .16, -.055)], .008, 'steel', n=8); bx(R, P(p + .12 + l * .42, y0 + .20, -.06), (.44, .018, .012), 'rubber', BLACK, 0, rot @ Matrix.Rotation(.16, 3, 'Z'))
    for q in (-1, 1): bx(R, (q * (dw / 2 + .035), 1.05, -.03), (.07, 2.1, .16), 'steel', r=.006); bx(R, (q * (dw / 2 + .12), 1.09, .02), (.10, 2.28, .05), 'paint', line, .008)
    bx(R, (0, 2.135, -.03), (dw + .14, .07, .16), 'steel', r=.006); bx(R, (0, 2.24, .02), (dw + .34, .12, .05), 'paint', line, .008); bx(R, (0, -.012, -.06), (dw, .03, .16), 'steel', r=.003)
    R.piece = 'Slide'; A['pieces']['Slide'] = [0, 0, -.06]; bx(R, (0, 1.045, -.06), (dw + .05, 2.088, .05), 'paint', hi, .008)
    for q in (-1, 1): bx(R, (0, .15, -.06 + q * .026), (dw - .08, .22, .004), 'steel', r=.001); bx(R, (0, 1.50, -.06 + q * .027), (.32, .48, .006), 'steel', r=.002); bx(R, (0, 1.50, -.06 + q * .0295), (.27, .43, .005), 'plastic', (.05, .07, .09), .002); bx(R, (dw * .36, 1.05, -.06 + q * .036), (.05, .22, .022), 'steel', r=.006); bx(R, (0, split - .035, -.06 + q * .0262), (dw + .05, .06, .0015), 'paint', line, 0)
    R.piece = ''; bx(R, (dw / 2 + .28, 1.18, .035), (.10, .16, .025), 'plastic', DARK, .006); bx(R, (dw / 2 + .28, 1.21, .049), (.07, .045, .003), 'glow', r=0); A['floors'].append([-dw / 2, dw / 2, -.4, .1, 0, 0])
def frames(R, L, H, fr):
    """ribs across the room at z, reaching x to either side"""
    for z, x in L:
        bx(R, (0, H - .09, z), (2 * x, .18, .13), 'paint', fr, .012); bx(R, (0, H - .185, z), (2 * x, .02, .20), 'paint', fr, .004)
        for q in (-1, 1): bx(R, (q * (x - .07), H / 2, z), (.14, H, .13), 'paint', fr, .012); bx(R, (q * (x - .30), H - .30, z), (.42, .03, .10), 'paint', fr, .003, Matrix.Rotation(q * -.785, 3, 'Z')); [screw(R, (q * (x - .14), y, z), (-q, 0, 0), .010) for y in (.3, 1.2, 1.9)]
def captain(R, z, fr, rad=.96, high=.12, hide=(.16, .10, .06), lit=True):
    """a round step with the chair on it; tells the game where one sits"""
    A = R.A; e = rad + .02; R.lathe((0, 0, z), (0, 1, 0), [(e, 0), (e, high - .025), (e - .025, high)], 'steel', (.6, .62, .62), 48, caps=(False, False)); R.lathe((0, high, z), (0, 1, 0), [(e - .025, 0), (0, .001)], 'rubber', (1.6, 1.6, 1.6), 48, caps=(False, False)); R.lathe((0, high * .46, z), (0, 1, 0), [(e + .003, -.012), (e + .003, .012)], 'glow', n=48, caps=(False, False)); A['step'] = [0, z, rad, high]; A['chair'] = [0, high, z]
    with Put(R, 0, high, z):
        R.lathe((0, 0, 0), (0, 1, 0), [(.30, 0), (.30, .02), (.12, .05), (.09, .10), (.09, .36), (.20, .40)], 'steel', (.5, .52, .54), 28); bx(R, (0, .43, .02), (.60, .10, .58), 'plastic', DARK, .03); R.box((0, .505, .03), (.52, .09, .52), 'plastic', hide, .035, seg=3)
        R.box((0, .94, -.29), (.54, .80, .12), 'plastic', DARK, .04, Matrix.Rotation(-.12, 3, 'X'), 3); [R.box((0, y, -.215 - (y - .6) * .12), (.46, .22, .07), 'plastic', hide, .03, Matrix.Rotation(-.12, 3, 'X'), 3) for y in (.68, .92, 1.16)]
        for q in (-1, 1):
            bx(R, (q * .37, .60, .02), (.13, .30, .50), 'paint', fr, .02); R.box((q * .37, .765, .02), (.15, .045, .54), 'plastic', tuple(v * .65 for v in hide), .018, seg=3)
            with Put(R, q * .39, .80, .37, 0): r3 = Matrix.Rotation(.62, 3, 'X'); bx(R, (0, -.02, 0), (.26, .03, .20), 'plastic', DARK, .008, r3); [R.box(r3 @ V(((i - 2) * .042, .002, -.055 + j * .045)) + V((0, -.012, 0)), (.030, .010, .030), 'glow' if (i + j * 2) % 7 == 0 else 'plastic', (.75, .74, .68) if (i + j) % 3 else (.62, .24, .03), .002, r3, 1) for i in range(5) for j in range(3)]
    A['posts'].append([0, z, .36])
def plot(R, z, fr, k=.40, rad=.64, y=.56):
    """the table the ships float above"""
    A = R.A; s = rad / .64; A['holo'] = [0, y + .24, z]; A['holo_k'] = k; R.lathe((0, 0, z), (0, 1, 0), [(.36 * s, 0), (.36 * s, .04), (.22 * s, .10), (.20 * s, y - .20), (.46 * s, y - .06), (.62 * s, y - .03), (.64 * s, y), (.60 * s, y + .025), (.54 * s, y + .015)], 'paint', fr, 44, caps=(True, False)); R.lathe((0, y + .01, z), (0, 1, 0), [(.545 * s, 0), (.50 * s, .004)], 'glow', n=44, caps=(False, False)); R.lathe((0, y + .012, z), (0, 1, 0), [(.50 * s, 0), (0, .0005)], 'plastic', (.015, .03, .04), 44, caps=(False, False)); A['posts'].append([0, z, rad - .04])
    for i in range(6): t = i * pi / 3 + .3; R.box((.625 * s * math.cos(t), y + .005, z + .625 * s * math.sin(t)), (.05, .03, .09), 'steel', r=.004, rot=Matrix.Rotation(-t, 3, 'Y'))
def station(R, x, z, seed, kinds, stick, lo, yaw=0., w=1.72, seat=(.10, .13, .13), low=False):
    """a desk with screens, the one who works there looks along +z (turned by yaw)"""
    with Put(R, x, 0, z, yaw):
        bx(R, (0, .36, .12), (w, .60, .50), 'paint', lo, .014); bx(R, (0, .06, .12), (w - .1, .12, .42), 'paint', DARK, .004); bx(R, (0, .36, -.134), (w - .5, .44, .008), 'paint', tuple(q * 1.7 for q in lo), .004); r3 = Matrix.Rotation(-.22, 3, 'X'); bx(R, (0, .715, .06), (w + .04, .045, .66), 'paint', DARK, .014, r3); q_ = random.Random(seed); T = lambda a, b, c=0.: V((0, .7375, .06)) + r3 @ V((a, .002 + c, b)); N = len(kinds); f = w / N
        for i, k in enumerate(kinds): m = (i - (N - 1) / 2) * (f - .02); bx(R, T(m, .16, .055), (min(.62, f - .06), .10, .29), 'plastic', DARK, .010, r3); nn = r3 @ V((0, .88, -.475)); uu = r3 @ V((0, .475, .88)); R.box(T(m, .14, .165) - nn.normalized() * .075, (min(.57, f - .09), .285, .09), 'plastic', DARK, .008, Matrix((r3 @ V((1, 0, 0)), uu.normalized(), nn.normalized())).transposed()); scr(R, T(m, .14, .165), nn, min(.52, f - .14), .235, k, uu)
        for i in range(int((w - .8) / .043)):
            for j in range(2):
                h = int((w - .8) / .086)
                if q_.random() < .8: R.box(T(-.44 - i * .043 if i < h else .44 + (i - h) * .043, -.10 - j * .055, .010), (.030, .018, .034), 'glow' if q_.random() < .12 else 'plastic', q_.choice(((.75, .74, .68), (.75, .74, .68), (.12, .13, .14), (.62, .24, .03), (.10, .30, .5))), .003, r3, 1)
        if stick: R.lathe(T(0, -.13), r3 @ V((0, 1, 0)), [(.07, 0), (.06, .02), (.022, .035), (.018, .15), (.030, .16), (.030, .19), (0, .20)], 'plastic', DARK, 20); [R.pipe([T(q * .012, -.13, .17), T(q * .11, -.13, .17), T(q * .13, -.13, .23)], .014, 'plastic', DARK, n=10, bend=.03) for q in (-1, 1)]; [R.pipe([T(-.27 + q * .05, -.14), T(-.27 + q * .05, -.11, .13)], .008, 'steel', n=8) for q in (0, 1)]; [R.lathe(T(-.27 + q * .05, -.11, .13), (0, 1, 0), [(.018, 0), (.02, .03), (0, .036)], 'plastic', ((.62, .05, .03), (.8, .5, .03))[q], 14) for q in (0, 1)]
        else: keyboard(R, *T(0, -.13, .004), 0)
        block(R, -w / 2, w / 2, -.26, .40); chair(R, 0, -.70, 0, seat)
def ceiling(R, H, z1, ps, cols, trays=(), seed=3):
    """pipes along both sides, trays of cable; ps: (x, radius)"""
    for q in (-1, 1):
        for (x, r), t in zip(ps, cols): R.pipe([(q * x, H - .25 - r, .0), (q * x, H - .25 - r, z1)], r, 'paint', t, n=12, caps=False); [bx(R, (q * x, H - .24, z), (.03, .06, .03), 'steel', r=0) for z in np.arange(.5, z1, 1.7)]
        for x in trays: tray(R, (q * x, H - .21, .1), (q * x, H - .21, z1), .26, 8, seed + q)
