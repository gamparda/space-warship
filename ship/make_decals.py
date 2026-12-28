"""Marks that shots leave on the armour: game/godot/textures/decals/{pit,burn,gouge}{0..3}[_n].png   (python ship/make_decals.py)
pit: a shell that did not get through. burn: soot round a hole. gouge: a shell that slid off."""
import os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "godot", "textures", "decals"); N = 256
y, x = np.mgrid[0:N, 0:N] / (N - 1) * 2 - 1; r = np.hypot(x, y); a = np.arctan2(y, x)
def ss(e0, e1, v): t = np.clip((v - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def fbm(g, s=48): return sum(blur(g.standard_normal((N, N)), s / 2 ** k, mode="wrap") * s / 2 ** k for k in range(5)) / 2.4
def rays(g, n, sharp=2.):                                              # soot thrown outwards, unevenly
    t = np.linspace(-np.pi, np.pi, 721); v = np.zeros_like(t)
    for _ in range(n): d = np.angle(np.exp(1j * (t - g.uniform(-np.pi, np.pi)))); v += g.uniform(.3, 1.) * np.exp(-(d / g.uniform(.03, .22)) ** 2)
    return np.interp(a, t, v / v.max()) ** (1 / sharp)
def save(n, col, alpha, h, k=5.):
    os.makedirs(OUT, exist_ok=True); alpha = alpha * ss(1., .86, r); im = np.dstack([np.clip(col, 0, 1), np.clip(alpha, 0, 1)[..., None]])
    Image.fromarray((im * 255).astype(np.uint8), "RGBA").save(f"{OUT}/{n}.png"); gy, gx = np.gradient(h * N / 2); q = np.dstack([-gx * k, gy * k, np.ones_like(h) * 1.]); q /= np.linalg.norm(q, axis=2, keepdims=True)
    Image.fromarray(((q * .5 + .5) * 255).astype(np.uint8), "RGB").save(f"{OUT}/{n}_n.png")
def grey(v): return np.repeat(v[..., None], 3, 2) * np.array([1., .985, .95])
for i in range(4):
    g = np.random.default_rng(i + 1); f = fbm(g); w = r + f * .10; ry = rays(g, 26)
    # pit: bare bright metal in a bowl with a raised lip, thin soot round it
    bowl = ss(.30, .10, w); lip = np.exp(-((w - .30) / .055) ** 2); soot = ss(.92, .22, w / (.55 + .55 * ry)) * .8
    c = np.where((w < .33)[..., None], grey(.30 + .28 * lip + .10 * f - .22 * bowl * ss(.25, 0, r)), grey(.018 + 0 * r)); save(f"pit{i}", c, np.maximum(soot, ss(.40, .30, w)), -.10 * bowl + .055 * lip + .006 * f)
    # burn: only soot, thick near the hole, streaks far out, blued edge
    s = ss(1., .12, w / (.42 + .62 * ry)); b = np.exp(-((w - .50) / .10) ** 2)[..., None]; save(f"burn{i}", grey(.012 + .02 * ss(.3, .9, r)) + b * np.array([.02, .022, .05]), s * .95, .02 * f * s)
    # gouge: a groove along x, deep where it struck, thinning out; scratches beside it
    u = (x + .78) / 1.5; bend = .05 * np.sin(u * 3 + i) ; d = np.abs(y - bend * u) / (.085 * np.clip(1.15 - u, .08, 1.) + 1e-3); on = ss(-.02, .05, u) * ss(1.02, .8, u); cut = ss(1., .3, d + f * .25) * on; edge = np.exp(-((d - 1.15) / .3) ** 2) * on
    scr = np.zeros((N, N))
    for _ in range(9): y0 = g.uniform(-.2, .2); u0 = g.uniform(0, .4); L = g.uniform(.15, .5); scr = np.maximum(scr, np.exp(-((y - y0 - bend * u) / .007) ** 2) * ss(u0, u0 + .06, u) * ss(u0 + L, u0 + L * .7, u) * g.uniform(.4, .9))
    m = np.maximum(cut, scr); sm = ss(.40, .05, np.abs(y - bend * u) + .12 * f) * ss(-.05, .1, u) * ss(1.1, .4, u) * .55
    save(f"gouge{i}", grey(np.where(m > .12, .34 + .2 * edge + .08 * f, .02)), np.maximum(np.maximum(m, edge * .8), sm), -.055 * cut + .035 * edge - .012 * scr)
print("12 marks")
