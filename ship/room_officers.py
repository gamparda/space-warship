"""Officers' quarters on deck 4: eight cabins behind partitions of pale wood, a runner down the middle; every one of them belongs to somebody.   blender -b --factory-startup --python room_officers.py -- ../game/godot/models"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_home import *
R = Room(31); R.k = .78; RN = random.Random(6); A = R.A; X0, X1, Z1, H = -11.7, 11.7, 11.5, 2.85
ASH, OAK, BLUE, PALE = (.62, .43, .25), (.36, .21, .105), (.075, .13, .21), (.74, .74, .70); HP = 2.32
shell(R, X0, X1, Z1, H, [(.12, .95, BLUE, 'paint', .024), (.97, 1.03, ASH, 'paint', .034), (1.05, 2.05, PALE, 'paint', .020), (2.07, H, PALE, 'paint', .020), (0, .11, WHITE, 'steel', .024)], None, door=ASH)
planks(R, X0, X1, 0, Z1, 0, (.44, .30, .175), .15, 1.9, 2); emergency(R, X0, X1, Z1, .06, .04)
R.box((0, .007, 5.7), (22.6, .014, 1.15), 'cloth', BLUE, .005); [R.box((0, .0145, 5.7 + q * .50), (22.6, .003, .035), 'cloth', (.62, .50, .26), 0) for q in (-1, 1)]; R.box((0, .0075, 2.45), (1.5, .015, 4.2), 'cloth', BLUE, .005); [R.box((q * .66, .015, 2.45), (.035, .003, 4.2), 'cloth', (.62, .50, .26), 0) for q in (-1, 1)]
for x in (-9.4, -4.7, 0, 4.7, 9.4): R.lamp((x - 1.0, H - .006, 5.7), (x + 1.0, H - .006, 5.7), (0, -1, 0), .15)
R.lamp((0, H - .006, 1.2), (0, H - .006, 3.4), (0, -1, 0), .15)
for x in (-7.05, -2.35, 2.35, 7.05): R.box((x, H - .06, 5.7), (.20, .12, 2.0), 'paint', OAK, .010); vent(R, (x + .5, H - .001, 5.7), (0, -1, 0), .5, .25)
pipes(R, (X0 + .1, H - .10, 6.35), (X1 - .1, H - .10, 6.35), [(0, 0, .035, 'paint', (.50, .09, .05)), (.09, .01, .022, 'steel', WHITE)]); beacon(R, 1.2, 2.62, .30)

def cabin(x, z, yaw, w, d, sd):
    """the doorway in the middle of z = 0, the cabin behind it; a bed across the back, desk on one side, wardrobe on the other"""
    rn = random.Random(sd); acc = ((.42, .12, .07), (.09, .24, .27), (.45, .33, .12), (.17, .24, .12), (.24, .14, .30), (.10, .18, .36), (.40, .20, .10), (.30, .32, .34))[sd % 8]; m = 1 if sd % 2 else -1
    with Put(R, x, 0, z, yaw):
        for q in (-1, 1):                                # front partition
            a, b = .62, w / 2; c = (a + b) / 2; wood(R, (q * c, HP / 2 + .02, 0), (b - a, HP - .10, .045), ASH, max(3, round((b - a) / .22)), 'y', 'z', sd); [R.box((q * c, y, 0), (b - a, .06, .07), 'paint', OAK, .008) for y in (.03, HP)]; R.box((q * .62, HP / 2, 0), (.07, HP, .09), 'paint', OAK, .008)
        R.box((0, HP + .02, 0), (w, .05, .09), 'paint', OAK, .008); rings(R, (-.58, .02), (.58, .02), HP - .12, 14); open_ = rn.random() < .75; curtain(R, (-.57, .02), (-.57 + (.34 if open_ else 1.12), .02), .06, HP - .12, acc, 5 if open_ else 9, .034 if open_ else .022, sd)
        R.box((.40 * m + (1.05 * m), 1.62, -.030), (.24, .07, .014), 'steel', BRASS, .004); R.box((.40 * m + 1.05 * m, 1.62, -.038), (.17, .012, .002), 'plastic', BLACK, 0); R.lamp((-.7, H - .006, d * .5), (.7, H - .006, d * .5), (0, -1, 0), .12)
        # bed across the back wall with drawers below, shelf and lamp above
        L = 2.05; bx = -m * (w / 2 - L / 2 - .10); bz = d - .50; R.box((bx, .21, bz), (L + .04, .34, .92), 'paint', OAK, .010); [(wood(R, (bx + (k - 1) * .67, .21, bz - .47), (.62, .27, .02), ASH, 3, 'x', 'z', k), R.pipe([(bx + (k - 1) * .67 - .07, .25, bz - .48), (bx + (k - 1) * .67 - .07, .245, bz - .505), (bx + (k - 1) * .67 + .07, .245, bz - .505), (bx + (k - 1) * .67 + .07, .25, bz - .48)], .005, 'steel', BRASS, n=8, bend=.01, k=2)) for k in range(3)]
        wood(R, (bx - m * (L / 2 + .03), .55, bz), (.04, .85, .94), ASH, 4, 'y', 'x', sd)
        with Put(R, bx, 0, bz, 0 if m > 0 else 180): bedding(R, L - .02, .88, .39, (1.05, 1.04, 1.), acc, (0., .3, .55, .9)[sd % 4], .14, sd, sleeper=sd == 5, n=(30, 18))
        R.box((bx, 1.50, d - .14), (L, .028, .24), 'paint', ASH, .006); R.box((bx, 1.53, d - .255), (L, .035, .010), 'steel', BRASS, .003); [R.box((bx + q * .8, 1.42, d - .10), (.024, .14, .16), 'paint', OAK, .005) for q in (-1, 1)]; [picture(R, (bx - .7 + k * .36 + rn.uniform(-.04, .04), 1.20 + rn.uniform(-.06, .05), d - .022), (0, 0, -1), .20, .15, sd * 31 + k, rn.uniform(-5, 5), frame=OAK if k % 2 else None) for k in range(rn.randint(2, 5))]
        with Put(R, bx, 0, d - .17, 180): books(R, -.95, .05, 1.514, sd * 3, (.15, .24), .15, rn.uniform(.5, 1.))
        plant(R, (bx - m * 0 - .32, 1.514, d - .15), .42, sd, (.70, .68, .60), 10) if sd % 3 == 0 else mug(R, (bx - .3, 1.514, d - .15), acc, 1.); xh = bx - m * (L / 2 - .12); R.box((xh, 1.18, d - .05), (.07, .10, .05), 'plastic', DARK, .008); R.pipe([(xh, 1.18, d - .07), (xh, 1.18, d - .17), (xh, 1.12, d - .24)], .006, 'steel', BRASS, n=8, bend=.03); R.lathe((xh, 1.13, d - .235), (0, -.9, -.45), [(.014, 0), (.034, .06), (.030, .062), (.02, .04)], 'paint', acc, 18, caps=(True, False)); R.lathe((xh, 1.105, d - .247), (0, -.9, -.45), [(.012, 0), (.022, .02), (0, .026)], 'lamp', WHITE, 12)
        # desk along the side
        X = m * (w / 2 - .06); D = .60; dz = d * .40; wood(R, (X - m * D / 2, .745, dz), (D, .036, 1.35), ASH, 4, 'z', 'y', sd); [R.box((X - m * D / 2, .37, dz + q * .64), (D - .04, .72, .032), 'paint', OAK, .006) for q in (-1, 1)]; R.box((X - m * .30, .60, dz + .40), (.50, .22, .42), 'paint', ASH, .006); [R.box((X - m * .555, .55 + k * .10, dz + .40), (.012, .09, .39), 'paint', shade(ASH, 1.1), .004) for k in (0, 1)]
        with Put(R, X, 0, dz, -90 if m > 0 else 90):
            desklamp(R, (-.50, .765, .16), 20, acc); papers(R, (.02, .766, .32), 4, sd); tablet(R, (.10, .772, .20) if sd % 2 else (-.12, .772, .36), rn.uniform(-15, 15), True); mug(R, (.42, .765, .38), rn.choice(((.8, .78, .7), acc)), 1., rn.uniform(0, 360)); [R.box((0, 1.12 + k * .34, .11), (1.3, .024, .20), 'paint', ASH, .005) for k in (0, 1)]; [R.box((q * .64, 1.29, .11), (.022, .60, .20), 'paint', OAK, .005) for q in (-1, 1)]
            with Put(R, 0, 0, .20): books(R, -.61, .25, 1.133, sd * 7, (.16, .27), .16, rn.uniform(.5, 1.)); books(R, -.2, .61, 1.473, sd * 7 + 1, (.13, .2), .15, rn.uniform(.3, .8))
            R.lathe((-.42, 1.472, .11), (0, 1, 0), [(.03, 0), (.05, .03), (.055, .08), (.025, .14), (.03, .17), (.026, .17), (.02, .14)], 'ceramic', acc, 22); picture(R, (.44, 1.235, .13), V((-.1, .15, 1)), .13, .17, sd * 17, frame=BRASS)
        cx = X - m * .92; chair(R, cx, dz + .05, (90 if m > 0 else -90) + rn.uniform(-25, 25), acc if sd % 3 else (.12, .10, .09), WHITE)
        # wardrobe opposite, uniform on its door, shoes, a rug
        Y = -m * (w / 2 - .04); wz = d * .30
        for k in (0, 1):
            zz = wz + (k - .5) * .62; R.box((Y + m * .28, 1.06, zz), (.54, 2.08, .60), 'paint', OAK, .008); wood(R, (Y + m * .56, 1.07, zz), (.022, 1.98, .57), ASH, 3, 'y', 'x', sd + k); R.cyl((Y + m * .585, 1.0, zz + (.22 if k == 0 else -.22)), (Y + m * .585, 1.22, zz + (.22 if k == 0 else -.22)), .006, 'steel', BRASS, n=8)
        R.box((Y + m * .26, 2.13, wz), (.42, .05 + .20, .72), 'cloth', shade(acc, .6), .05, seg=3); jacket(R, (Y + m * .585, 1.80, wz + .31), (m, 0, 0), (.045, .07, .12), BRASS, sd, .74); boots(R, (Y + m * .30, 0, wz + .82), 90 * m + rn.uniform(-10, 10), (1.5, 1.5, 1.5), .22, sd)
        R.box((-m * .1, .008, d * .55), (1.5, .015, .95), 'cloth', acc, .006, rot=ry(rn.uniform(-3, 3))); [R.box((-m * .1, .0162, d * .55 + q * .38), (1.36, .002, .04), 'cloth', PAPER, 0) for q in (-1, 1)]
        it = sd % 4                                      # something only this one has
        if it == 0:                                      # telescope on a tripod
            o = V((m * .55, 1.18, d - 1.55)); [R.cyl(o, (o.x + math.cos(a) * .33, 0, o.z + math.sin(a) * .33), .012, 'paint', OAK, n=8) for a in (.5, 2.6, 4.7)]; u = V((-.35 * m, .42, .3)).normalized(); R.lathe(o - u * .30 + V((0, .07, 0)), u, [(.016, 0), (.018, .05), (.028, .06), (.028, .30), (.036, .31), (.036, .66), (.041, .67), (.041, .74), (.036, .74), (.034, .70)], 'steel', BRASS, 22); R.lathe(o, (0, 1, 0), [(.03, -.02), (.03, .03), (.014, .07)], 'steel', DARK, 14)
        elif it == 1:                                    # weights
            for q in (0, 1): z_ = d - 1.45 - q * .22; R.cyl((-m * .35 - .10, .07, z_), (-m * .35 + .10, .07, z_), .014, 'steel', n=10); [R.lathe((-m * .35 + s * .10, .07, z_), (s, 0, 0), [(.055, 0), (.068, .006), (.068, .05), (.055, .056)], 'rubber', WHITE, 8) for s in (-1, 1)]
        elif it == 2: plant(R, (m * (w / 2 - .32), 0, d - .75 if m * bx < 0 else d - .4), 1.25, sd, acc, 20)
        else:                                            # a record case and paintings leaning
            R.box((m * .75, .18, d - 1.35), (.42, .34, .30), 'paint', shade(acc, .9), .02); R.box((m * .75, .20, d - 1.505), (.10, .03, .01), 'steel', BRASS, .003); picture(R, (m * 1.35, .36, d - .12), V((0, .18, -1)), .80, .55, sd * 91, frame=OAK)
    M_ = at(x, 0, z, yaw)
    def blk(a, b, c, e): p, q = M_ @ V((a, 0, c)), M_ @ V((b, 0, e)); R.block(min(p.x, q.x), max(p.x, q.x), min(p.z, q.z), max(p.z, q.z))
    blk(-w / 2, -.62, -.03, .03); blk(.62, w / 2, -.03, .03); blk(bx - L / 2, bx + L / 2, bz - .47, d); blk(X - m * D, X, dz - .68, dz + .68); blk(Y, Y + m * .58, wz - .62, wz + .62)
W_ = (X1 - X0) / 4
for i in range(4): cabin(X0 + (i + .5) * W_, 6.75, 0, W_ - .06, Z1 - 6.75 - .02, i)
for i, x in enumerate((X0 + W_ / 2 - .3, -W_ / 2 - 1.2, W_ / 2 + 1.2, X1 - W_ / 2 + .3)): cabin(x, 4.65, 180, 4.9 if False else (5.15 if i in (0, 3) else 5.15) - .42, 4.62, 4 + i)
def side(x, z0, z1): n = 11; wood(R, (x, HP / 2 + .02, (z0 + z1) / 2), (.045, HP - .10, z1 - z0), ASH, n * 2, 'y', 'x', int(x * 10)); [R.box((x, y, (z0 + z1) / 2), (.07, .06, z1 - z0), 'paint', OAK, .008) for y in (.03, HP)]; R.block(x, x, z0, z1, -.03)
for i in (1, 2, 3): side(X0 + i * W_, 6.75, Z1 - .02)
for x in (-6.60, -1.75, 1.75, 6.60): side(x, .02, 4.65)
# the entrance: umbrella of notices, a tall mirror, a bench for boots
R.screen((-1.69, 1.60, 2.4), (1, 0, 0), .95, .56, 'log'); [picture(R, (1.70, 1.62, 1.1 + k * .72), (-1, 0, 0), .5, .38, 700 + k, frame=OAK) for k in range(4)]
R.box((-1.47, .42, 2.4), (.40, .04, 1.7), 'paint', ASH, .010); [R.box((-1.47, .20, 2.4 + q * .75), (.36, .40, .04), 'paint', OAK, .006) for q in (-1, 1)]; R.box((-1.47, .455, 2.4), (.37, .045, 1.6), 'cloth', BLUE, .018, seg=3); R.block(-1.70, -1.27, 1.55, 3.25); [boots(R, (-1.45, 0, 1.85 + k * .38), 90, c, .17, k) for k, c in enumerate(((1.5, 1.5, 1.5), (.30, .16, .08), (.14, .17, .22)))]; plant(R, (1.38, 0, .42), 1.5, 9, (.10, .16, .22), 22); A['posts'].append([1.38, .42, .18])
[R.sign('spot2', (x, 0, z), (0, 1, 0), (0, 0, -1), .8, .003, t) for x, z, t in ((-3, 8.2, 10), (6, 3, 80), (9, 9, 140))]
A['wish'] = ['장교 침실', '명패: 부함장 / 항해장 / 포술장 / 기관장 / 통신장 / 군의관 / 갑판장 / 보급장', '취침 중']; A['views'] = [[[0, 1.66, .5], [-.2, 1.2, 8]], [[-10.6, 1.62, 5.7], [0, 1.2, 5.75]], [[-8.6, 1.66, 7.1], [-9.6, .8, 11.3]], [[-3.1, 1.66, 7.0], [-1.2, .7, 11.0]], [[4.3, 1.66, 4.3], [2.4, .7, .4]], [[8.4, 1.66, 7.0], [10.8, .8, 10.6]]]
bake(R, 'officers', os.path.abspath(sys.argv[sys.argv.index('--') + 1]), eyes_in(X0, X1, 5.0, 6.4, 40) + eyes_in(-1.5, 1.5, .2, 4.4, 20, 3) + [e for i in range(4) for e in eyes_in(X0 + i * W_ + .4, X0 + (i + 1) * W_ - .4, 6.9, 10.8, 15, i)] + [e for i, x in enumerate((-9.1, -4.1, 4.1, 9.1)) for e in eyes_in(x - 1.9, x + 1.9, .9, 4.5, 15, 9 + i)])
