"""Surfaces of the rooms people live in, made from noise: no photographs.   python make_room_textures.py ../game/godot/textures/room [NAME ...]
Every surface repeats without a seam and gives two pictures: NAME_c.png colour; NAME_n.png normal x, normal y, roughness, height."""
import sys, os, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt
from scipy.spatial import cKDTree
# N: points along a side; F: how many times wider than the drawing below the picture is made (so that it repeats less often); K: how much finer than 1024 points per drawing
FINE = dict(paint=(4096, 2), floortile=(4096, 2), wood=(4096, 1), rubber=(2048, 1)); HALF = 1024
def grid_(n, f): global N, F, K, X, Y; N, F, K = n, f, n / 1024 / f; Y, X = np.mgrid[0:N, 0:N].astype(np.float32) / N
grid_(1024, 1)
def G(a, s): return gaussian_filter(a.astype(np.float32), s * K, mode='wrap')
def fbm(seed, f0=4, oct=6, gain=.5, sx=1, sy=1):
    """Tileable noise, 0..1."""
    r = np.random.default_rng(seed); out = np.zeros((N, N), np.float32); amp = 1.; tot = 0.; more = round(np.log2(K)) if oct > 3 else 0; f0 = f0 if oct > 4 else f0 * F; oct += more + (round(np.log2(F)) if oct > 4 else 0)
    for o in range(oct):
        fx, fy = f0 * sx * 2 ** o, f0 * sy * 2 ** o
        if max(fx, fy) > N // 2: break
        g = r.random((fy, fx)).astype(np.float32); x, y = X * fx, Y * fy; xi, yi = x.astype(int), y.astype(int); u, v = x - xi, y - yi; u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10)
        q = lambda i, j: g[(yi + j) % fy, (xi + i) % fx]; out += amp * ((q(0, 0) * (1 - u) + q(1, 0) * u) * (1 - v) + (q(0, 1) * (1 - u) + q(1, 1) * u) * v); tot += amp; amp *= gain
    out /= tot; return np.clip((out - .5) * 1.9 + .5, 0, 1)
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, k: a * (1 - k[..., None]) + np.asarray(b) * k[..., None] if np.ndim(a) == 3 else np.asarray(a) * (1 - k[..., None]) + np.asarray(b) * k[..., None]
flat = lambda c: np.ones((N, N, 3), np.float32) * np.asarray(c, np.float32)
def scratches(seed, n, l=(.05, .3), w=1.):
    from PIL import ImageDraw
    r = np.random.default_rng(seed); im = Image.new('L', (N, N)); d = ImageDraw.Draw(im)
    for _ in range(n * F * F):
        x, y, a, q = r.random() * N, r.random() * N, r.random() * 6.3, r.uniform(*l) * N / F; k = r.uniform(-.4, .4); p = [(x + np.cos(a + k * t) * q * t, y + np.sin(a + k * t) * q * t) for t in np.linspace(0, 1, 9)]
        for ox in (-N, 0, N):
            for oy in (-N, 0, N): d.line([(u + ox, v + oy) for u, v in p], fill=int(r.integers(60, 255)), width=1)
    return G(np.asarray(im) / 255., .5 * w)
def save(name, col, h, rough, size, depth):
    """size: metres the picture covers; depth: metres between height 0 and 1."""
    size *= F; k = depth / (size / N); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 * k; l = 1 / np.sqrt(gx * gx + gy * gy + 1)
    o = np.stack([-gx * l * .5 + .5, gy * l * .5 + .5, np.clip(rough, .03, 1), np.clip(h, 0, 1)], -1); q = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + np.random.default_rng(1).random(a.shape, np.float32) * .999).astype(np.uint8))
    os.makedirs(f'{OUT}/half', exist_ok=True); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055); q(srgb(np.clip(col, 0, 1))).save(f'{OUT}/{name}_c.png'); q(o).save(f'{OUT}/{name}_n.png'); [Image.open(f'{OUT}/{name}_{e}.png').resize((HALF, HALF), Image.BOX).save(f'{OUT}/half/{name}_{e}.png') for e in 'cn']          # tablets
    Image.fromarray((np.clip(srgb(np.clip(col, 0, 1)), 0, 1) * 255).astype(np.uint8)).resize((256, 256)).save(f'{OUT}/../../../../ship/__pycache__/{name}.png') if os.environ.get('LOOK') else None
def grains(seed, size, share):                       # share of the picture covered by chips about `size` points wide
    a = np.zeros((N, N))
    for k in (1., .6): g = G(np.random.default_rng(seed + int(k * 10)).random((N, N)), size * k); t = np.quantile(g, 1 - share * .5); a = np.maximum(a, S(0, g.std() * .25, g - t))
    return a
def grid(nx, ny, joint, size, stagger=0., seed=0, tilt=.12):
    """Tiles nx by ny in the picture. -> height of the glazed pillow, joint mask, random per tile (3)"""
    nx *= F; ny *= F; size = size * F; r0 = .0022
    v = Y * ny; row = v.astype(int); u = X * nx + (row % 2) * stagger; c = np.floor(u).astype(int) % nx; fu, fv = u - np.floor(u), v - row; tw, th = size / nx, size / ny
    dx, dy = np.minimum(fu, 1 - fu) * tw, np.minimum(fv, 1 - fv) * th; r = .0022; ex, ey = np.maximum(r - (dx - joint / 2), 0), np.maximum(r - (dy - joint / 2), 0); d = r - np.sqrt(ex * ex + ey * ey); body = np.clip(d / r, 0, 1)
    R = np.random.default_rng(seed).random((ny, nx, 5)); q = R[row, c]; lean = ((fu - .5) * (q[..., 3] - .5) + (fv - .5) * (q[..., 4] - .5)) * tilt; return np.sqrt(1 - (1 - body) ** 2), 1 - S(0, .12, body), q, lean
def walltile():                                      # 1.2 m: hand sized glazed tiles, 200 x 100 mm in running bond
    b, j, q, lean = grid(6, 12, .003, 1.2, .5, 3); wav = fbm(1, 10, 3); fine = fbm(2, 40, 4); dirt = fbm(4, 5, 5); run = fbm(5, 12, 4, sx=4, sy=1)
    c = flat((.74, .735, .70)) * (.93 + .10 * q[..., :1]) * (1 + (q[..., 1:2] - .5) * np.array([.03, .0, -.05])); c *= (.985 + .03 * fine)[..., None]; c = mix(c, (.55, .47, .34), S(.6, .95, run) * .16)
    g = mix(flat((.42, .40, .36)), (.13, .11, .085), S(.35, .8, dirt)); col = c * (1 - j[..., None]) + g * j[..., None]; h = .15 + .75 * b + lean + wav * .10; rough = .075 + .06 * fine + .12 * S(.55, .9, run) + .05 * q[..., 2]; rough = rough * (1 - j) + .85 * j
    save('walltile', col, np.where(j > .5, .15 + .1 * fine, h), rough, 1.2, .0024)
def floortile():                                     # 1.2 m: 300 mm stoneware, speckled, trodden
    b, j, q, lean = grid(4, 4, .004, 1.2, 0, 8, .05); r = np.random.default_rng(5); sp = np.zeros((N, N, 3)); m = np.zeros((N, N))
    a = grains(110, 1.6, .10); e = grains(120, 1.8, .10); f = grains(130, 1.5, .03); c = flat((.135, .132, .128)) * (.85 + .3 * q[..., :1]) * (.88 + .24 * fbm(7, 6, 6)[..., None]); c = mix(c, (.27, .26, .25), a * .8); c = mix(c, (.055, .054, .053), e * .8); c = mix(c, (.22, .17, .13), f * .7)
    w = fbm(9, 3, 6); g = mix(flat((.10, .095, .088)), (.035, .032, .03), S(.3, .7, w)); col = mix(c, (.07, .062, .052), S(.55, .95, w) * .35); col = col * (1 - j[..., None]) + g * j[..., None]; fine = fbm(14, 90, 3)
    rough = .30 + .16 * fine + .22 * S(.45, .85, w) - .05 * a; save('floortile', col, .2 + .7 * b * (1 - j) + lean + .10 * fine + .03 * a, rough * (1 - j) + .9 * j, 1.2, .0020)
def steel():                                         # 0.6 m: brushed stainless, brushed along x
    b = fbm(21, 2, 9, .72, 1, 64); b2 = fbm(22, 6, 7, .7, 1, 60); fp = fbm(23, 7, 5); sc_ = scratches(24, 60, (.02, .22)); c = flat((.56, .555, .54)) * (.90 + .14 * b + .06 * b2)[..., None]; c = mix(c, (.42, .39, .35), S(.62, .95, fp) * .22)
    save('steel', c, .5 + .30 * (b - .5) + .15 * (b2 - .5) - .35 * sc_, .23 + .13 * b2 + .16 * S(.5, .85, fp) + .15 * sc_, .6, .00022)
def paint():                                         # 1.2 m: powder coat, white: the colour comes from the material
    o = fbm(31, 160, 2, .6); o2 = G(np.random.default_rng(32).random((N, N)), 2.2); o2 = (o2 - o2.mean()) / o2.std() * .16 + .5; g = fbm(33, 4, 6); sc_ = scratches(34, 90, (.01, .12)); run = fbm(35, 10, 5, sx=4, sy=1); cn = fbm(36, 14, 6, .62); q_ = np.percentile(cn, 99.8); chip = S(q_, q_ + .012, cn)
    c = flat((.86, .86, .85)) * (.965 + .04 * g)[..., None]; c = mix(c, (.38, .33, .27), S(.70, 1.0, run) * .05 + S(.68, .95, g) * .06); c = mix(c, (.98, .97, .95), sc_ * .35); c = mix(c, (.16, .15, .145), chip * .9)
    save('paint', c, .6 + .28 * (o2 - .5) + .06 * o - .10 * sc_ - .5 * chip, .34 + .10 * o2 + .22 * S(.5, .9, g) + .08 * chip, 1.2, .00042)
def ceramic():                                       # 0.6 m: sanitary ware
    w = fbm(41, 3, 3); f = fbm(42, 60, 3); s = fbm(43, 6, 6); c = mix(flat((.80, .795, .775)), (.62, .54, .40), S(.72, 1.0, s) * .22); save('ceramic', c, .5 + .4 * (w - .5) + .015 * f, .055 + .03 * f + .10 * S(.6, .95, s), .6, .0012)
def plastic():                                       # 0.3 m: moulded grain, white
    o = G(np.random.default_rng(51).random((N, N)), 2.6); o = (o - o.mean()) / o.std() * .2 + .5; g = fbm(52, 4, 6); s = scratches(53, 40, (.03, .3)); c = flat((.84, .84, .83)) * (.96 + .05 * g)[..., None]; save('plastic', mix(c, (.5, .46, .4), S(.65, .95, g) * .12), o - .25 * s, .38 + .12 * (o - .5) + .14 * S(.5, .9, g), .3, .00010)
def rubber():                                        # 0.48 m: studded rubber floor, 24 mm pitch
    n = 16 * F; u, v = X * n, Y * n; fu, fv = (u % 1) - .5, (v % 1) - .5; d = np.hypot(fu, fv); st = 1 - S(.27, .34, d); f = fbm(61, 70, 4); w = fbm(62, 3, 6); c = flat((.040, .041, .043)) * (.8 + .5 * f)[..., None]; c = mix(c, (.095, .09, .082), (.35 + .2 * S(.3, .9, f)) * (1 - st)); c = mix(c, (.085, .084, .082), st * .6 * .6)
    save('rubber', c, st * .8 + .12 * f, .58 + .2 * f - .12 * st, .48, .0016)
def stone():                                         # 0.6 m: cast counter, pale with chips
    a = grains(710, 2.2, .12); b = grains(720, 1.9, .08); d = grains(730, 2.6, .02); g = fbm(74, 4, 6); c = flat((.30, .295, .285)) * (.92 + .12 * g)[..., None]; c = mix(c, (.52, .505, .48), a * .8); c = mix(c, (.10, .098, .095), b * .8); c = mix(c, (.33, .23, .16), d * .7); s = scratches(75, 50, (.02, .2))
    save('stone', c, .5 + .02 * a - .1 * s, .15 + .05 * b + .13 * S(.5, .9, g) + .12 * s, .6, .0004)
def cloth():                                         # 0.12 m: looped towel, white
    n = 48 * F; u, v = X * n + .22 * np.sin(Y * 2 * np.pi * 7), Y * n + .22 * np.sin(X * 2 * np.pi * 5); k = np.floor(u).astype(int) + np.floor(v).astype(int); fu, fv = (u % 1) - .5, (v % 1) - .5; L = np.clip(1 - (np.where(k % 2 == 0, fu * 1.5 + fv * .5, fv * 1.5 + fu * .5) ** 2 + (fu * fu + fv * fv) * 1.1) * 2.2, 0, 1); f = fbm(81, 100, 3); g = fbm(82, 6, 4)
    save('cloth', flat((.80, .80, .78)) * (.42 + .52 * L + .12 * f)[..., None], L * .8 + .2 * f, .93 + .05 * g, .12, .0011)
def panel():                                         # 1.2 m: perforated ceiling cassettes 600 mm, white
    b, j, q, lean = grid(2, 2, .006, 1.2, 0, 4, .03); n = 80 * F; fu, fv = (X * n % 1) - .5, (Y * n % 1) - .5; inn = (np.minimum(X * 2 * F % 1, 1 - X * 2 * F % 1) > .06) & (np.minimum(Y * 2 * F % 1, 1 - Y * 2 * F % 1) > .06); hole = (1 - S(.20, .30, np.hypot(fu, fv))) * inn; g = fbm(91, 4, 6)
    c = flat((.72, .72, .70)) * (.93 + .1 * g)[..., None]; c = mix(c, (.42, .37, .29), S(.66, .98, g) * .25); c = mix(c, (.03, .03, .03), np.maximum(hole, j)); save('panel', c, b * .8 * (1 - hole), .42 + .2 * g + .4 * hole, 1.2, .0018)
def along(seed, n, l, w, lo=.4):
    """fine strokes along x: n of them, about l long and w wide, in points of the picture; 0..1"""
    r = np.random.default_rng(seed); a = np.zeros((N, N), np.float32); a[r.integers(0, N, n), r.integers(0, N, n)] = r.uniform(lo, 1, n); a = gaussian_filter(a, (w, l), mode='wrap'); return np.clip(a / np.quantile(a, .997), 0, 1)
def wood():                                          # 1.2 m, the grain along x; pale, for the colour comes from the material: flamed oak with open pores, oiled
    warp = fbm(101, 1, 5, .40, 1, 3); long = fbm(102, 2, 6, .5, 1, 9); u = Y * 44 + warp * 7 + long * 3.0; f = u - np.floor(u); ring = S(0, .72, f) * (1 - S(.90, 1, f)); fib = fbm(103, 3, 8, .72, 1, 90)
    pore = along(104, 150000, 26, .8) * (.35 + .65 * ring); ray = along(105, 5000, 9, 2.2); tone = fbm(106, 2, 4, .5, 1, 3)
    c = flat((1.0, .97, .93)) * (1.02 - .17 * ring - .24 * (1 - fib))[..., None] * (.90 + .20 * tone)[..., None]; c = mix(c, (.42, .34, .27), pore * .62); c = mix(c, (1., .99, .96), ray * .16); wear = fbm(107, 4, 5)
    save('wood', c * .96, .62 + .12 * fib - .10 * ring - .52 * pore, .36 + .12 * fib + .20 * pore + .16 * S(.55, .9, wear), 1.2, .00030)
def leather():                                       # 0.3 m: grained hide with soft creases
    r = np.random.default_rng(111); n = 15000; q = r.random((n, 2)); T = cKDTree(q, boxsize=1.); w1, w2 = fbm(112, 14, 4), fbm(113, 14, 4); P = np.stack([(X + (w1 - .5) * .010) % 1, (Y + (w2 - .5) * .010) % 1], -1).reshape(-1, 2)
    d, i = T.query(P, k=2, workers=4); e = ((d[:, 1] - d[:, 0]) * np.sqrt(n)).reshape(N, N); cell = S(-.05, .75, e); own = r.random(n)[i[:, 0]].reshape(N, N); a = fbm(114, 5, 5); cr = 1 - S(0, .016, np.abs(a - .5)); cr *= S(.6, .9, fbm(115, 4, 4)) * .7; shine = fbm(116, 4, 6)
    c = flat((.98, .97, .96)) * (.80 + .17 * cell + .04 * own)[..., None] * (.93 + .10 * shine)[..., None]; c = mix(c, (.45, .42, .40), cr * .5); save('leather', c, .25 + .55 * cell + .12 * own - .4 * cr, .50 - .10 * cell + .14 * S(.45, .8, shine) + .15 * cr, .3, .00060)
def card():                                          # 0.6 m: corrugated board, the flutes along y
    fl = .5 + .5 * np.cos(X * 2 * np.pi * 84); fib = along(121, 60000, 16, .9); fib2 = along(122, 30000, 3, 1.4); g = fbm(123, 5, 6); sp = grains(1240, 1.3, .02); sc_ = scratches(125, 26, (.05, .4)); rub = S(.62, .92, g)
    c = flat((.93, .925, .90)) * (.92 + .05 * fl + .08 * g)[..., None]; c = mix(c, (.60, .55, .47), fib * .30); c = mix(c, (1.08, 1.06, 1.0), fib2 * .22); c = mix(c, (.40, .34, .27), sp * .6 + rub * .16); save('card', c, .5 + .22 * fl + .05 * fib - .3 * sc_, .80 + .08 * g, .6, .00045)
def weave():                                         # 0.15 m: plain woven cotton
    n = 150; u, v = X * n + .10 * np.sin(Y * 2 * np.pi * 5) , Y * n + .10 * np.sin(X * 2 * np.pi * 4); k = (np.floor(u) + np.floor(v)).astype(int) % 2; fu, fv = (u % 1) - .5, (v % 1) - .5; A = np.cos(np.pi * fu) * (.55 + .45 * np.cos(np.pi * fv)); B = np.cos(np.pi * fv) * (.55 + .45 * np.cos(np.pi * fu)); L = np.where(k == 0, A, B)
    sl = fbm(131, 3, 7, .7, 1, 40); sl2 = fbm(132, 3, 7, .7, 40, 1); f = fbm(133, 160, 3); g = fbm(134, 3, 4); save('weave', flat((.90, .90, .885)) * (.52 + .40 * L + .10 * np.where(k == 0, sl2, sl) + .06 * f)[..., None] * (.95 + .08 * g)[..., None], L * .8 + .15 * f, .86 + .08 * f, .15, .00035)
def carpet():                                        # 0.5 m: short cut pile, trodden
    r = np.random.default_rng(141); n = 46000; q = r.random((n, 2)); T = cKDTree(q, boxsize=1.); w1, w2 = fbm(142, 60, 3), fbm(143, 60, 3); P = np.stack([(X + (w1 - .5) * .004) % 1, (Y + (w2 - .5) * .004) % 1], -1).reshape(-1, 2); d, i = T.query(P, k=1, workers=4)
    t = 1 - np.clip(d.reshape(N, N) * np.sqrt(n) / .85, 0, 1); own = r.random(n)[i].reshape(N, N); f = fbm(144, 200, 3); g = fbm(145, 3, 5); save('carpet', flat((.90, .90, .89)) * (.36 + .50 * t + .22 * own + .10 * f)[..., None] * (.88 + .16 * g)[..., None], .15 + .6 * t + .2 * own, .95 + .04 * f, .5, .0030)
ALL = [walltile, floortile, steel, paint, ceramic, plastic, rubber, stone, cloth, panel, wood, leather, card, weave, carpet]; OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
def run(f): grid_(*FINE.get(f.__name__, (2048, 1))); f(); return f.__name__
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); want = sys.argv[2:]; fs = [f for f in ALL if not want or f.__name__ in want]
    fs.sort(key=lambda f: -FINE.get(f.__name__, (2048, 1))[0])
    with ProcessPoolExecutor(3, max_tasks_per_child=1) as ex: [print(q, flush=True) for q in ex.map(run, fs)]
