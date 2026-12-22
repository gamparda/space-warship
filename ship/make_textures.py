"""Tileable detail textures for the game shader.  python make_textures.py OUTDIR"""
import sys
import numpy as np
from PIL import Image
N, out = 2048, sys.argv[1]
R = np.random.default_rng(7)
fx, fy = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N)
W = lambda: np.fft.fft2(R.standard_normal((N, N)))
def noise(slope, lo, hi, ax=1., ay=1.):
    f = np.sqrt((fx * ax) ** 2 + (fy * ay) ** 2); a = np.where((f >= lo) & (f < hi), np.maximum(f, 1e-6) ** -slope, 0)
    x = np.fft.ifft2(W() * a).real; r = x.argsort(axis=None).argsort(axis=None).reshape(N, N) / (N * N - 1)
    return .5 + (x - x.mean()) / x.std() * .17
tex = np.stack([noise(1.7, 2, 400), noise(1.15, 6, 900), noise(1.2, 3, 700, 14, 1), noise(.9, 8, 1000)], -1)
Image.fromarray((np.clip(tex, 0, 1) * 255).astype('u1'), 'RGBA').save(out + '/detail.png')
# panel lines: recursive split of the torus, thin grooves and fasteners
h = np.ones((N, N), np.float32); P = N
def rect(x0, y0, x1, y1, v): h[np.ix_(np.arange(y0, y1) % N, np.arange(x0, x1) % N)] = v
def split(x0, y0, x1, y1, d):
    w, t = x1 - x0, y1 - y0
    if d == 0 or max(w, t) < 260 or (d < 4 and R.random() < .18):
        rect(x0 - 3, y0 - 3, x1 + 3, y0 + 3, 0); rect(x0 - 3, y0 - 3, x0 + 3, y1 + 3, 0)
        if min(w, t) > 130 and R.random() < .6:
            for x in np.linspace(x0 + 24, x1 - 24, max(2, w // 90)).astype(int):
                for y in (y0 + 24, y1 - 24): rect(x - 4, y - 4, x + 4, y + 4, .45)
        if min(w, t) > 200 and R.random() < .3:
            a, b = x0 + w // 3, y0 + t // 3; rect(a, b, a + w // 4, b + 4, .2); rect(a, b + t // 4, a + w // 4, b + t // 4 + 4, .2); rect(a, b, a + 4, b + t // 4, .2); rect(a + w // 4, b, a + w // 4 + 4, b + t // 4 + 4, .2)
        return
    k = R.choice([.3, .4, .5, .6, .7])
    if w > t: m = x0 + int(w * k); split(x0, y0, m, y1, d - 1); split(m, y0, x1, y1, d - 1)
    else: m = y0 + int(t * k); split(x0, y0, x1, m, d - 1); split(x0, m, x1, y1, d - 1)
split(0, 0, N, N, 7)
g = np.exp(-(fx ** 2 + fy ** 2) / (2 * 330 ** 2)); h = np.fft.ifft2(np.fft.fft2(h) * g).real
dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)), (np.roll(h, -1, 0) - np.roll(h, 1, 0))
Image.fromarray((np.clip(np.stack([.5 - dx * 1.2, .5 - dy * 1.2, h], -1), 0, 1) * 255).astype('u1'), 'RGB').save(out + '/panel.png')
