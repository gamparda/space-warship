"""Shell and lights for the rooms built last (stores, cargo, nano, decoys, hangar, archive, greenhouse, laundry), on top of room_deck1."""
import sys
from room_deck1 import *
def shell(R, X0, X1, D, H, low, hi, fr, floor='rubber', ftint=WHITE, ctint=(.55, .56, .58), band=None, dw=1.0, dh=2.1, split=1.05, top=2.45, ribs=3.6, w=1.4, lmat='paint', hmat='paint', extra={}, ceil='panel', red=True):
    """four lined walls, floor, ceiling, the entrance at x = 0 and the frames of the hull; extra: more holes per wall ('near', 'right', 'far', 'left')"""
    A = R.A; band = band or fr; R.deck(X0, X1, 0, D, 0, floor, tint=ftint); R.deck(X0, X1, 0, D, H, ceil, up=False, tint=ctint); R.floor(X0, X1, .02, D); R.floor(-dw / 2, dw / 2, -.4, .1)
    bands = [(.12, split - .05, low, lmat), (split + .05, top, hi, hmat)] + ([(top + .03, H, hi, 'paint')] if H - top > .3 else [])
    if H > 5: bands[-1:] = [(top + .03, (top + H) / 2, hi, 'paint'), ((top + H) / 2 + .03, H, hi, 'paint')]
    for k, a, b in (('near', (X0, 0), (X1, 0)), ('right', (X1, 0), (X1, D)), ('far', (X1, D), (X0, D)), ('left', (X0, D), (X0, 0))):
        h = list(extra.get(k, ())) + ([(-X0 - dw / 2, -X0 + dw / 2, 0, dh)] if k == 'near' else []); panels(R, a, b, bands, h, w=w); rail_strip(R, a, b, split, .09, band, holes=h); rail_strip(R, a, b, .06, .12, WHITE, 'steel', holes=h)
    surround(R, 'x', 0, -.22, .02, dw, dh, band); leaf(R, 'SlideA', 'x', 0, -.10, dw, dh, hi, band)
    if ribs:
        n = max(1, round(D / ribs))
        for i in range(1, n): z = D * i / n; rib(R, X0 + .02, z, (1, 0, 0), H, fr); rib(R, X1 - .02, z, (-1, 0, 0), H, fr); beam(R, (X0, H - .14, z), (X1, H - .14, z), fr, .20, .20)
    if red:
        for a, b, n in (((X0 + .04, .17, .3), (X0 + .04, .17, D - .3), X), ((X1 - .04, .17, .3), (X1 - .04, .17, D - .3), -X), ((X0 + .3, .17, D - .04), (X1 - .3, .17, D - .04), -Z)): R.lamp(a, b, n, .018, 'red', False, on=False)
    beacon(R, (0, H - .30 if ribs else H - .01, .9))
def lights(R, L, H, w=.15, drop=.0, on=24, tint=GREY):
    """ceiling lamps: (x0, z0, x1, z1)"""
    for i, (a, b, c, d) in enumerate(L):
        y = H - drop - .05; R.lamp((a, y, b), (c, y, d), (0, -1, 0), w, on=i < on); lx, lz = abs(c - a), abs(d - b); R.box(((a + c) / 2, y + .035, (b + d) / 2), (max(lx + .14, w + .10), .05, max(lz + .14, w + .10)), 'paint', tint, .008)
        if drop > .1: [R.cyl((a + (c - a) * q, y + .05, b + (d - b) * q), (a + (c - a) * q, H, b + (d - b) * q), .006, 'steel', n=6) for q in (.12, .88)]
def box0(R, c, d, mat, tint=WHITE): R.box(c, d, mat, tint, 0)
def bin_open(R, c, s, tint, fill=None, face=1):
    """picking bin, open at the front top; c: middle of its underside, face: +1 or -1 along z"""
    x, y, z = c; w, h, d = s; t = .008
    for p, q in (((x, y + t / 2, z), (w, t, d)), ((x - w / 2 + t / 2, y + h / 2, z), (t, h, d)), ((x + w / 2 - t / 2, y + h / 2, z), (t, h, d)), ((x, y + h / 2, z - face * (d / 2 - t / 2)), (w, h, t)), ((x, y + h * .28, z + face * (d / 2 - t / 2)), (w, h * .56, t))): box0(R, p, q, 'plastic', tint)
    box0(R, (x, y + h * .28, z + face * (d / 2 + .001)), (w * .6, h * .26, .002), 'cloth', CREAM)
    if fill: box0(R, (x, y + h * .34, z), (w - .03, h * .3, d - .04), fill[0], fill[1])
def screen_on(R, c, n, w, h, kind='sys'): c, n = V(c), V(n).normalized(); t = Y.cross(n); R.box(c - n * .022, (w + .05, h + .05, .04), 'plastic', DARK, .008, Matrix((t, n.cross(t), n)).transposed()); R.screen(c + n * .001, n, w, h, kind)
def stool(R, x, z, tint=(.10, .10, .11), h=.62):
    R.lathe((x, 0, z), Y, [(.19, 0), (.19, .012), (.05, .035), (.026, .05), (.026, h - .05), (.06, h - .04)], 'steel', n=22); R.lathe((x, h - .04, z), Y, [(.16, 0), (.18, .012), (.18, .045), (.16, .06), (0, .058)], 'cloth', tint, 26); R.pipe([(x + math.cos(t) * .15, .22, z + math.sin(t) * .15) for t in (i * pi / 9 for i in range(19))], .008, 'steel', n=8, bend=.01, k=1); R.A['posts'].append([x, z, .2])
def table(R, x, z, w, d, h=.9, top='steel', tint=WHITE, legs=GREY, yaw=0., shelf=True):
    with put(R, at(x, 0, z, yaw)):
        R.box((0, h - .02, 0), (w, .04, d), top, tint, .006)
        for a in (-1, 1):
            for b in (-1, 1): R.box((a * (w / 2 - .05), h / 2 - .02, b * (d / 2 - .05)), (.045, h - .04, .045), 'paint', legs, .004)
        for b in (-1, 1): R.box((0, h - .07, b * (d / 2 - .05)), (w - .1, .06, .03), 'paint', legs, .003)
        if shelf: R.box((0, .22, 0), (w - .08, .02, d - .08), 'steel', r=.003)
    q = yaw % 180 > 45; a, b = (d, w) if q else (w, d); R.block(x - a / 2, x + a / 2, z - b / 2, z + b / 2)
def boxes(c, d, seed): g = random.Random(seed); return [(c[0] + g.uniform(-d[0], d[0]), c[1], c[2] + g.uniform(-d[1], d[1])) for _ in range(d[2])]
