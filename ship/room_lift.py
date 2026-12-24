"""The lift cabin; one mesh serves both shafts and all decks. Door at x = 0, z = 0, cabin to +z.   blender -b --factory-startup --python room_lift.py -- ../game/godot/models"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_more import *
R = Room(78); A = R.A; W, D, H = 1.25, 2.4, 2.45; A['gain'] = 3.4; HI, FR = (.60, .61, .60), (.14, .15, .165)
R.deck(-W, W, 0, D, 0, 'rubber', tint=(1.5, 1.5, 1.5), cut=99); R.deck(-W, W, 0, D, H, 'paint', up=False, tint=(.55, .56, .57), cut=99); R.floor(-W, W, 0, D); R.floor(-.6, .6, -.6, .1)
hole = [(W - .6, W + .6, 0, 2.1)]
for a, b, h in (((-W, 0), (W, 0), hole), ((W, 0), (W, D), []), ((W, D), (-W, D), []), ((-W, D), (-W, 0), [])):
    panels(R, a, b, [(.14, .86, FR, 'paint'), (1.04, 2.30, (.60, .60, .57), 'paint')], h, w=1.25, top=H, screws=True); rail_strip(R, a, b, .07, .13, WHITE, 'steel', holes=h); rail_strip(R, a, b, 2.375, .13, FR, holes=h)
    if not h: A_, d, n, L, rot = frame(a, b); p = [A_ + d * .12 + n * .075 + Y * .95, A_ + d * (L - .12) + n * .075 + Y * .95]; R.pipe(p, .018, 'steel', n=12); [R.cyl(q - n * .075, q, .010, 'steel', n=8) for q in (p[0] + d * .1, (p[0] + p[1]) / 2, p[1] - d * .1)]
surround(R, 'x', 0, -.22, .02, 1.2, 2.1, FR); leaf(R, 'Slide', 'x', 0, -.10, 1.2, 2.1, (.62, .63, .62), ORANGE)
for z in (.55, 1.2, 1.85): R.lamp((-.8, H - .014, z), (.8, H - .014, z), (0, -1, 0), .06)
for x in (-1, 1): R.lamp((x * (W - .04), .17, .2), (x * (W - .04), .17, D - .2), (-x, 0, 0), .014, 'red', False, on=False)
# the buttons: five decks
px = 1.235; R.box((W - .035, 1.36, .62), (.05, .62, .30), 'steel', (.5, .5, .5), .012)
for i in range(5): y = 1.58 - i * .105; R.lathe((W - .060, y, .62), -X, [(.034, 0), (.034, .006), (.029, .010), (0, .011)], 'plastic', BLACK, 18, caps=(True, False)); R.sign('num%d' % i, (W - .0715, y, .62), -X, w=.032)
R.screen((W - .065, 1.76, .62), -X, .24, .10, 'sys'); R.sign('liftpanel', (-W + .025, 1.62, .75), X, w=.22); R.sign('hold', (0, 1.62, D - .026), -Z, w=.62); R.sign('deck2', (0, 2.0, D - .026), -Z, w=.0001)
R.box((-.55, H - .02, 2.05), (.5, .03, .3), 'steel', (.7, .7, .7), .004); [R.box((-.55, H - .037, 1.94 + i * .04), (.44, .004, .018), 'rubber', BLACK, 0) for i in range(6)]
A['beacons'].append([.9, H - .1, .3]); g = np.random.default_rng(5); A['views'] = [[[-.9, 1.6, 2.1], [.9, 1.3, .2]], [[0, 1.6, -1.3], [0, 1.4, 2]]]
bake(R, 'lift', os.path.abspath(sys.argv[sys.argv.index('--') + 1]), [(g.uniform(-1, 1), h, g.uniform(.15, D - .2)) for h in (.4, 1.2, 1.66, 2.1) for _ in range(12)])
