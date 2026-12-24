"""The way through the walls: a duct just high enough to crawl, one for all eight.   blender -b --factory-startup --python room_duct.py -- ../game/godot/models"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_more import *
R = Room(79); A = R.A; W, H, L = .56, 1.02, 9.0; A['gain'] = 2.2; G_ = (.34, .35, .36); N = 12
for i in range(N):                                        # folded sheet, a flange with rivets at every joint
    z0, z1 = i * L / N, (i + 1) * L / N; f = RN.uniform(.9, 1.08); t = tuple(v * f for v in (.62, .63, .62))
    for s in (-1, 1): R.quad((s * W, 0, z0), (s * W, 0, z1), (s * W, H, z1), (s * W, H, z0), 'steel', t)
    R.quad((-W, 0, z0), (W, 0, z0), (W, 0, z1), (-W, 0, z1), 'steel', t); R.quad((-W, H, z0), (-W, H, z1), (W, H, z1), (W, H, z0), 'steel', t)
    for q in ((0, .008, 2 * W, .016), (0, H - .02, 2 * W, .04)): R.box((q[0], q[1], z1 - .02), (q[2], q[3], .05), 'paint', G_, .004)
    for s in (-1, 1): R.box((s * (W - .02), H / 2, z1 - .02), (.04, H, .05), 'paint', G_, .004); [R.lathe((s * (W - .040), y, z1 - .02), (-s, 0, 0), [(.010, 0), (.007, .005), (0, .006)], 'steel', n=7) for y in (.15, .38, .61, .84)]
for x, r, m, c in ((-W + .06, .030, 'paint', RED), (-W + .13, .018, 'steel', WHITE), (W - .06, .024, 'paint', (.10, .20, .42))): R.pipe([(x, H - .10, 0), (x, H - .10, L)], r, m, c, n=12, caps=False)
R.pipe([(W - .05, .10, 0), (W - .06, .115, 3), (W - .045, .10, 6), (W - .05, .10, L)], .014, 'rubber', (.9, .5, .1), n=8, bend=.3, caps=False)
R.box((0, .02, L / 2), (.52, .012, L - .1), 'rubber', (2.4, 2.4, 2.4), .003)            # a mat to spare the knees
for z in (1.5, 4.5, 7.5): R.lathe((0, H - .02, z), (0, -1, 0), [(.075, 0), (.075, .02), (.062, .03)], 'steel', n=24, caps=(False, False)); R.lamp((-.045, H - .052, z), (.045, H - .052, z), (0, -1, 0), .045, frame=False)
for z, n in ((.012, 1), (L - .012, -1)):                   # gratings at both ends, light from the room behind falls in
    R.quad((-W, 0, z - n * .01), (W, 0, z - n * .01), (W, H, z - n * .01), (-W, H, z - n * .01), 'rubber', BLACK)
    for i in range(11): R.box((0, .06 + i * .09, z), (2 * W, .05, .006), 'steel', (.8, .8, .8), 0, rot=Matrix.Rotation(.6 * n, 3, 'X'))
R.lamp((-W + .015, .06, .3), (-W + .015, .06, L - .3), (1, 0, 0), .010, 'red', False, on=False)
R.sign('here', (0, .62, L / 2 + .7), (0, 0, -1), w=.0001); R.floor(-W, W, 0, L); A['vents'].append([.3, .9, 5.6]); g = np.random.default_rng(3)
A['views'] = [[[0, .55, .6], [.05, .45, 5]]]; bake(R, 'duct', os.path.abspath(sys.argv[sys.argv.index('--') + 1]), [(g.uniform(-.2, .2), g.uniform(.4, .8), z) for z in np.linspace(.3, L - .3, 40)])
