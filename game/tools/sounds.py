"""All sounds and music of the game, made from nothing but numbers: python tools/sounds.py [name ...]
Writes godot/sounds/*.ogg (not kept in git; without them sfx.gd falls back on its small built-in ones). Needs numpy, scipy, ffmpeg."""
import os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
R = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "godot", "sounds"); TAU = 2 * np.pi
rng = np.random.default_rng(1)

def T(s): return np.arange(int(s * R)) / R
def noise(s): return rng.standard_normal(int(s * R))
def band(x, lo=None, hi=None, n=2):
    w = [lo, hi] if lo and hi else lo or hi
    return sosfilt(butter(n, w, "bandpass" if lo and hi else "highpass" if lo else "lowpass", fs=R, output="sos"), x)
def sweep(f): return np.sin(TAU * np.cumsum(f) / R)                          # f: frequency at every sample
def dec(t, k, a=.002): return np.exp(-t * k) * np.minimum(1, t / a)
def sat(x, k=1.): return np.tanh(x * k) / np.tanh(k)
def fit(x, n): return np.pad(x, (0, max(0, n - len(x))))[:n]
def add(x, y, at=0., g=1.):
    i = int(at * R); n = min(len(y), len(x) - i)
    if n > 0: x[i:i + n] += y[:n] * g
    return x
def ring(t, fs, k, seed=0):                                                  # struck metal: partials that do not fit together, high ones die first
    r = np.random.default_rng(seed); return sum(np.sin(TAU * f * t * (1 + r.uniform(-.004, .004)) + r.uniform(0, 6)) * np.exp(-t * k * (1 + f / 900.)) * r.uniform(.4, 1.) / (1 + i * .35) for i, f in enumerate(fs))
def room(sec, damp=5000., seed=3, ch=2):                                     # the echo of a hull or a hall
    r = np.random.default_rng(seed); t = T(sec); o = []
    for c in range(ch):
        n = r.standard_normal(len(t)); lo = band(n, hi=damp * .25); hi = band(n, lo=damp * .25, hi=damp); o.append(lo * np.exp(-t * 6.9 / sec) + hi * np.exp(-t * 13. / sec))
    o = np.array(o); return o / np.sqrt((o ** 2).sum(1, keepdims=True))
def wet(x, sec, mix, damp=5000., tail=True):
    ir = room(sec, damp); x = np.atleast_2d(x); x = np.repeat(x, 2, 0) if len(x) == 1 else x; n = x.shape[1] + (ir.shape[1] if tail else 0); k = x.shape[1] // 5; x = x.copy(); x[:, -k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2          # a sound that stops short clicks
    return np.array([fit(x[c], n) * (1 - mix * .5) + fit(fftconvolve(x[c], ir[c]), n) * mix for c in range(2)])
def save(name, x, peak=.9, loop=False, q=5):
    x = np.atleast_2d(x).astype(np.float64); x = x - x.mean(1, keepdims=True); x = x / max(1e-9, np.abs(x).max()) * peak
    if not loop:                                                             # cut the silent end, no click at either side
        a = np.abs(x).max(0); e = np.nonzero(a > .0012)[0][-1] + 1; x = x[:, :e]; k = min(1500, e // 4); x[:, -k:] *= np.linspace(1, 0, k)
    os.makedirs(OUT, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(R), "-ac", str(len(x)), "-i", "-", "-c:a", "libvorbis", "-q:a", str(q), os.path.join(OUT, name + ".ogg")], input=x.T.astype(np.float32).tobytes(), check=True)
def mono(x): return np.atleast_2d(x).mean(0)

# ---------------------------------------------------------------- single sounds: what the crew hears through the hull
def gun(i):
    t = T(1.4); f = 38 + 95 * np.exp(-t * 34) + i * 2
    x = sweep(f) * dec(t, 7.5) * 1.2 + band(noise(1.4), hi=1500 + 250 * i) * dec(t, 26) * 1.4 + band(noise(1.4), lo=1800, hi=7000) * dec(t, 70) * .5 + ring(t, [173 + 9 * i, 291, 467, 702 + 21 * i, 1130], 9, i) * .16
    add(x, band(noise(.25), lo=700, hi=3600) * dec(T(.25), 40), .16 + .02 * i, .22); add(x, ring(T(.4), [820 + 40 * i, 1410, 2230], 16, i + 5), .19 + .02 * i, .07)          # the breech
    return mono(wet(sat(x, 1.6), 1.1, .35, 3200))
def hit(i):
    t = T(2.2); x = sweep(31 + 70 * np.exp(-t * 20)) * dec(t, 3.6) * 1.3 + band(noise(2.2), hi=900 + 200 * i) * dec(t, 8) * 1.5 + band(noise(2.2), lo=1500, hi=9000) * dec(t, 38) * .8
    x += ring(t, [88 + 7 * i, 141, 233 + 11 * i, 377, 541, 868, 1310 + 60 * i], 3.4, i + 20) * .42; r = np.random.default_rng(i)
    for q in range(26): add(x, ring(T(.18), [r.uniform(1200, 5200), r.uniform(2500, 8000)], 40, q), .08 + r.exponential(.35), r.uniform(.02, .13))          # splinters
    return mono(wet(sat(x, 1.9), 1.6, .4, 3600))
def boom(i):
    t = T(5.); x = sweep(24 + 60 * np.exp(-t * 9)) * dec(t, 1.1, .004) * 1.4 + band(noise(5.), hi=420 + 90 * i) * dec(t, 1.5) * 2.6 + band(noise(5.), lo=300, hi=5000) * dec(t, 7) * 1.; r = np.random.default_rng(i + 40)
    for q in range(9): d = r.exponential(.6) + .1; add(x, band(noise(.9), hi=r.uniform(300, 1400)) * dec(T(.9), r.uniform(5, 14)), d, r.uniform(.4, 1.3) * np.exp(-d * .7))
    x += ring(t, [61, 97 + 5 * i, 158, 251], 1.4, i + 9) * .3; return wet(sat(x, 2.2), 3., .45, 2600)
def spinal():
    t = T(6.); x = sweep(21 + 190 * np.exp(-t * 11)) * dec(t, .9, .001) * 1.7 + band(noise(6.), hi=700) * dec(t, 2.2) * 2.2 + band(noise(6.), lo=2000, hi=12000) * dec(t, 24) * 1.1
    x += sweep(2600 * np.exp(-t * 1.5) + 60) * dec(t, 3.2) * .22 + ring(t, [49, 78, 121, 187, 290, 463], .9, 77) * .55; return wet(sat(x, 2.4), 4., .5, 3000)
def charge():
    t = T(3.); u = t / 3.; x = np.zeros_like(t)
    for h, g in [(1, .5), (1.503, .3), (2.01, .25), (3.02, .14), (4.05, .1)]: x += sweep((52 + 330 * u ** 2.2) * h) * g
    x *= 1 + .35 * np.sin(TAU * np.cumsum(5 + 34 * u) / R); x += band(noise(3.), lo=1500, hi=8000) * u ** 3 * .35; return mono(wet(sat(x * u ** 1.3, 1.5), 1.2, .3))
def tone(L, s, k, a=.004, h=(1., .3, .12)):                                    # clean signals of the consoles: [frequency, from, for]
    x = np.zeros(int(s * R))
    for f, at, n in L: t = T(n); add(x, sum(g * np.sin(TAU * f * (j + 1) * t) for j, g in enumerate(h)) * dec(t, k, a) * np.minimum(1, (n - t) / .012), at)
    return mono(wet(x, .5, .22, 6000))
def alarm():
    x = np.zeros(int(1.0 * R))
    for j, f in enumerate([622, 494]): t = T(.3); add(x, sat(np.sin(TAU * f * t) + .5 * np.sin(TAU * f * 2 * t) + .25 * np.sin(TAU * f * 3 * t), 1.4) * np.minimum(1, t / .01) * np.minimum(1, (.3 - t) / .03), j * .34)
    return mono(wet(band(x, lo=250, hi=4200), .9, .3, 3500))
def klaxon():
    t = T(1.5); x = np.zeros_like(t)
    for at, f0 in [(0, 233), (.62, 233)]: q = T(.5); f = f0 * (1 - .16 * np.exp(-q * 18)); s = sum(sweep(f * h) / h ** .8 for h in range(1, 13)); add(x, s * np.minimum(1, q / .02) * np.minimum(1, (.5 - q) / .06), at)
    return mono(wet(sat(band(x, lo=180, hi=2600), 1.8), 1.8, .4, 2800))
def warpup():
    t = T(4.); u = t / 4.; x = sum(sweep((29 + 130 * u ** 2) * h) * g for h, g in [(1, .6), (1.5, .4), (2.02, .3), (3.01, .2), (5.03, .09)]); x *= .7 + .3 * np.sin(TAU * np.cumsum(1.5 + 12 * u ** 1.6) / R)
    y = noise(4.); n = band(y, lo=300, hi=1200) * (1 - u) + band(y, lo=1500, hi=7000) * u; return wet((sat(x, 1.4) + n * .16 * u) * np.minimum(1, u * 6) * (.35 + .65 * u), 2., .35)
def warp():
    t = T(4.5); x = sweep(20 + 260 * np.exp(-t * 6)) * dec(t, 1.2, .001) * 1.6 + band(noise(4.5), hi=1100) * dec(t, 3.5) * 1.8 + sweep(3800 * np.exp(-t * 2.6) + 90) * dec(t, 2.4) * .28 + band(noise(4.5), lo=3000, hi=14000) * dec(t, 5) * .5; return wet(sat(x, 1.8), 4., .55, 5200)
def missile(i):
    t = T(1.9); n = noise(1.9); x = band(n, hi=600) * dec(t, 2.6, .03) * 2. + band(n, lo=900, hi=5200) * dec(t, 4.2, .05) * .8 + sweep(60 + 150 * t) * dec(t, 5) * .7; add(x, ring(T(.3), [310 + 30 * i, 540, 905], 20, i), 0, .5); return mono(wet(sat(x, 1.5), 1.1, .3, 3600))
def pd():
    x = np.zeros(int(.25 * R)); t = T(.16); add(x, sweep(2600 - 6200 * t) * dec(t, 26) * .5 + band(noise(.16), lo=2200, hi=9000) * dec(t, 42) * .5 + np.sin(TAU * 118 * t) * dec(t, 24) * .8); return mono(wet(x, .4, .2))
def field():
    t = T(2.); e = np.sin(np.pi * np.minimum(1, t / 2.)) ** .8; x = sum(sweep((46 + 60 * t) * h * (1 + .003 * h)) / h for h in [1, 1.5, 2, 3.01, 4.5]) * (1 + .4 * np.sin(TAU * 13 * t)); return wet(sat(x * e, 1.4), 2., .45)
def down():
    t = T(2.4); f = 210 * np.exp(-t * 1.5) + 24; x = sum(sweep(f * h) / h for h in range(1, 7)) * dec(t, 1.5, .01) + band(noise(2.4), lo=1200, hi=7000) * dec(t, 30) * .7; add(x, ring(T(.6), [240, 391, 640], 9, 3), .55, .3); return mono(wet(sat(x, 1.5), 1.4, .35, 3000))
def groan(i):
    t = T(3.2); r = np.random.default_rng(i + 60); w = np.interp(t, np.linspace(0, 3.2, 14), r.uniform(-1, 1, 14)); f = 52 + 9 * i + 14 * w; x = sum(sweep(f * h * (1 + .01 * h)) / h ** .7 for h in [1, 2.02, 3.1, 4.7, 7.3]); stick = np.clip(np.interp(t, np.linspace(0, 3.2, 90), r.uniform(-.2, 1.2, 90)), 0, 1)          # steel slipping on steel
    return mono(wet(sat(x * stick * np.sin(np.pi * np.minimum(1, t / 3.2)) ** .6, 1.8), 2.4, .5, 2400))
def clank(i): t = T(1.6); return mono(wet(sat(ring(t, [143 + 12 * i, 219, 391, 617 + 20 * i, 1015, 1660], 5, i + 80) + sweep(44 + 60 * np.exp(-t * 30)) * dec(t, 8) + band(noise(1.6), lo=600, hi=5000) * dec(t, 60) * .8, 1.3), 1.6, .4, 3400))
def clamp():
    x = np.zeros(int(1.9 * R))
    for at, g in [(0, .8), (.33, 1.1)]: t = T(.9); add(x, ring(t, [88, 173, 247, 455, 910], 8, int(at * 100)) + sweep(33 + 70 * np.exp(-t * 28)) * dec(t, 7) + band(noise(.9), hi=2600) * dec(t, 34) * .8, at, g)
    add(x, band(noise(.35), lo=1500, hi=6000) * np.sin(np.pi * T(.35) / .35), .05, .18); return mono(wet(sat(x, 1.5), 2., .4, 3000))
def jets(): t = T(.5); return band(noise(.5), lo=160, hi=2600) * np.sin(np.pi * t / .5) ** .7
def air(): t = T(3.6); n = noise(3.6); return mono(wet((band(n, lo=700, hi=6500) * .7 + band(n, hi=500)) * np.minimum(1, t * 9) * np.exp(-t * 1.), 1.6, .3)) 
def hiss(): t = T(1.5); return band(noise(1.5), lo=1400, hi=9000) * np.minimum(1, t * 22) * np.exp(-t * 2.8)
def step(i): t = T(.3); r = np.random.default_rng(i); return mono(wet(sweep(70 + 60 * np.exp(-t * 60) + r.uniform(-6, 6)) * dec(t, 26) + band(noise(.3), lo=300, hi=2600 + 300 * i) * dec(t, 55) * .5 + ring(t, [310 + 30 * i, 612, 1190 + 50 * i], 26, i) * .16, .5, .16, 3000))
def door(): t = T(.95); x = band(noise(.95), lo=400, hi=3600) * np.minimum(1, t * 20) * np.exp(-t * 5) * .8 + sum(sweep((74 + 90 * np.minimum(1, t * 3)) * h) / h for h in [1, 2, 3.02]) * .16 * (t < .6); add(x, ring(T(.35), [96, 188, 402, 860], 17, 4) + band(noise(.35), hi=1800) * dec(T(.35), 40), .56, .8); return mono(wet(x, .9, .25, 3400))
def latch(): x = np.zeros(int(.3 * R)); [add(x, ring(T(.14), [900, 1730, 2900], 40, j) + band(noise(.14), lo=900, hi=7000) * dec(T(.14), 80), a, g) for j, (a, g) in enumerate([(0, .7), (.085, 1.)])]; return mono(wet(x, .4, .18))
def crawl(i): t = T(.5); return mono(wet(band(noise(.5), lo=160, hi=1800) * np.sin(np.pi * t / .5) ** 2 * .5 + ring(t, [128 + 9 * i, 307, 511], 15, i) * .5, .7, .3, 2400))
def flush():
    t = T(4.4); n = noise(4.4); e = np.minimum(1, t / .12) * (np.exp(-t * .8) + .14 * np.clip((t - 1.2) / .8, 0, 1)) * np.minimum(1, (4.4 - t) * 2); x = band(n, lo=250, hi=2600) + band(n, hi=260) * .9; r = np.random.default_rng(3)
    for q in range(40): d = r.uniform(.3, 3.6); s = T(.09); add(x, sweep(r.uniform(240, 700) * (1 + 6 * s)) * dec(s, 40), d, .5)
    return mono(wet(x * e, .9, .3, 4500))
def bell(): t = T(4.); return wet(sum(np.sin(TAU * f * t) * g * np.exp(-t * k) for f, g, k in [(523, 1, .9), (524.6, .6, .9), (1255, .45, 1.8), (2093, .3, 3.2), (3410, .16, 6), (262, .3, .7)]) * np.minimum(1, t / .002), 2., .3)
def thud(): t = T(.45); return mono(wet(sweep(62 + 60 * np.exp(-t * 30)) * dec(t, 13) + band(noise(.45), hi=700) * dec(t, 24), .6, .2, 2000))
def far(i): t = T(1.6); return mono(wet(sweep(40 + 40 * np.exp(-t * 14) + 3 * i) * dec(t, 5, .01) + band(noise(1.6), hi=320 + 60 * i) * dec(t, 6, .008) * 1.8, 2., .5, 1200))          # somebody else's gun
def ric(i): t = T(.9); f = (2300 + 400 * i) * np.exp(-t * (1.6 + .3 * i)) + 300; return mono(wet(sweep(f) * dec(t, 7) * .4 + ring(t, [830 + 90 * i, 1370, 2440], 9, i + 30) * .6 + band(noise(.9), lo=2000, hi=9000) * dec(t, 60), 1., .3))

# ---------------------------------------------------------------- things that go on: whole loops, made in a circle so that the end fits the beginning
def round_(s, f):                                                            # noise whose spectrum is f(frequency)
    n = int(s * R); X = np.fft.rfft(rng.standard_normal(n)); q = np.fft.rfftfreq(n, 1 / R); return np.fft.irfft(X * f(q), n) / 1.
def bump(c, w): return lambda q: np.exp(-(np.log(np.maximum(q, 1) / c) / w) ** 2)
def humm(s, L): t = T(s); return sum(g * np.sin(TAU * round(f * s) / s * t + i) for i, (f, g) in enumerate(L))
def norm(x): return x / np.sqrt((x ** 2).mean())
def lfo(s, n, d): return 1 - d + d * np.sin(TAU * n / s * T(s))
S = 8.
def loops():
    n = lambda c, w: norm(round_(S, bump(c, w)))
    return dict(
        l_hum=humm(S, [(50, .5), (100, .22), (27, .5), (150.5, .08), (200, .05)]) + n(180, .8) * .16 + n(1400, .7) * .02,
        l_core=(humm(S, [(41, .7), (82, .4), (123, .26), (164.4, .12), (246, .06)]) * lfo(S, 24, .22) + n(90, .7) * .3 + n(700, .8) * .04),
        l_fan=n(420, .9) * .5 + n(2200, .8) * .12 + humm(S, [(60, .12), (182, .16), (364, .07)]) * lfo(S, 9, .1),
        l_pump=(humm(S, [(24, .7), (48, .36), (96, .16)]) + n(300, .9) * .45) * (.62 + .38 * np.maximum(0, np.sin(TAU * 6 * T(S))) ** 2) + n(1800, .5) * .05,
        l_elec=sat(humm(S, [(100, .6), (200, .5), (300, .3), (500, .2), (700, .13), (1100, .06)]), 1.6) * .5 + n(4200, .5) * .03,
        l_water=n(900, .8) * lfo(S, 11, .22) * lfo(S, 17, .18) + n(2800, .6) * .4 * lfo(S, 29, .3),
        l_rush=n(1300, 1.1) + n(5000, .6) * .5,
        l_fire=n(120, .8) * .8 * lfo(S, 13, .3) * lfo(S, 21, .2) + n(1100, .9) * .35 + fit(cracks(), int(S * R)),
        l_drive=n(55, .7) * 1. + n(210, .7) * .4 * lfo(S, 27, .16) + n(1000, .8) * .07 + humm(S, [(31, .5), (62.5, .2)]),
        l_warp=(humm(S, [(36, .7), (54.25, .5), (72.5, .4), (108.75, .22), (163, .12), (326.5, .05)]) * lfo(S, 5, .3) * lfo(S, 13, .16) + n(500, .7) * .2 * lfo(S, 3, .5) + n(3200, .5) * .03),
        l_void=n(70, .6) * lfo(S, 2, .35) + n(330, .5) * .22 * lfo(S, 3, .5))
def cracks():
    x = np.zeros(int(S * R)); r = np.random.default_rng(8)
    for q in range(150): s = r.uniform(.004, .03); add(x, r.standard_normal(int(s * R)) * dec(T(s)[:int(s * R)], 1.5 / s, .0004), r.uniform(0, S - .05), r.uniform(.3, 2.6))
    return x

# ---------------------------------------------------------------- music: one piece in layers that all fit over each other (75 to the minute, 32 bars, D minor), and one for harbours
BAR = 3.2; N = 32; LEN = BAR * N; BEAT = BAR / 4
def hz(m): return 440. * 2 ** ((m - 69) / 12.)
CH = [(38, [50, 57, 62, 65, 69]), (34, [46, 53, 58, 62, 65]), (41, [48, 53, 57, 60, 65]), (36, [48, 52, 55, 60, 64]), (38, [50, 57, 62, 65, 72]), (31, [43, 50, 58, 62, 67]), (34, [46, 53, 58, 62, 69]), (33, [45, 52, 57, 61, 64])]          # Dm Bb F C Dm Gm Bb A
def mix(): return np.zeros((2, int(LEN * R)))
def putc(M, x, at, g=1., pan=0.):                                              # round the end into the beginning
    i = int(at * R) % M.shape[1]; k = np.arange(len(x)) + i; k %= M.shape[1]; a = (pan + 1) * np.pi / 4; np.add.at(M[0], k, x * g * np.cos(a)); np.add.at(M[1], k, x * g * np.sin(a))
def hall(M, sec, m, damp=5000.):
    n = M.shape[1]; ir = room(sec, damp, 11); return np.array([M[c] * (1 - m * .4) + np.fft.irfft(np.fft.rfft(M[c]) * np.fft.rfft(fit(ir[c], n)), n) * m for c in range(2)])
def wave(f, top): u = np.linspace(0, 1, 2049); return sum(np.sin(TAU * h * u) / h / (1 + (h * f / top) ** 3) for h in range(1, max(2, int(min(top * 2.2, 9000) / f))))
def saw(f, s, top, det=.0035, v=3, seed=0):                                    # soft strings: detuned saws made of partials below `top`
    t = T(s); r = np.random.default_rng(seed); x = np.zeros_like(t); vib = 1 + .0022 * np.sin(TAU * 4.7 * t + r.uniform(0, 6)) * np.minimum(1, t)
    for q in range(v):
        ph = np.cumsum(f * (1 + det * (q - (v - 1) / 2)) * vib) / R + r.uniform(0, 1); x += np.interp(ph % 1., np.linspace(0, 1, 2049), wave(f, top))
    return x / v
def env(s, a, r): t = T(s); return np.minimum(1, t / a) ** 1.5 * np.minimum(1, (s - t) / r) ** 1.5
def key(f, s, k=1.7):                                                          # a felt piano
    t = T(s); return sum(np.sin(TAU * f * h * np.sqrt(1 + .0004 * h * h) * t) * np.exp(-t * k * (.7 + .45 * h)) / h ** 1.5 for h in range(1, 9)) * np.minimum(1, t / .006) + band(rng.standard_normal(len(t)), hi=900) * np.exp(-t * 60) * .12
def pluck(f, s, top): return saw(f, s, top, .004, 2) * dec(T(s), 9., .004)
def drum(f, s, k, n=.5): t = T(s); return sweep(f * (1 + 1.6 * np.exp(-t * 32))) * dec(t, k, .001) + band(rng.standard_normal(len(t)), lo=180, hi=2400) * dec(t, 34, .001) * n
def chords(): 
    for i, (b, L) in enumerate(CH): yield i * BAR * 4, b, L
def m_calm():
    M = mix(); d = BAR * 4
    for at, b, L in chords():
        for j, m in enumerate(L): putc(M, saw(hz(m), d + 3, 620 + 160 * j, .005, 3, m) * env(d + 3, 3.2, 3.6), at - 1.4, .13, (j - 2) * .32)
        t = T(d + 1.5); putc(M, (np.sin(TAU * hz(b - 12) * t) + .35 * np.sin(TAU * hz(b) * t)) * env(d + 1.5, 1.4, 1.8), at - .4, .30)
        for q, (n, w) in enumerate([(4, 0.), (2, 2.5), (3, 5.), (1, 8.), (4, 10.5), (3, 12.)]): putc(M, key(hz(L[n] + 12), 4.5), at + w * BEAT, .15 - .012 * q, [-.4, .3, -.1, .45, 0, -.3][q])
    return hall(M, 5.5, .75, 4200)
def m_tense():
    M = mix()
    for at, b, L in chords():
        for k in range(32):                                                    # eighths, low strings
            m = [b + 12, b + 12, L[1], b + 12, b + 12, L[2], b + 12, L[1]][k % 8]; putc(M, pluck(hz(m), .7, 900 + 500 * (k % 4 == 0)), at + k * BEAT / 2, .30 if k % 4 == 0 else .19, .25 if k % 2 else -.25)
        for k in range(16): putc(M, drum(52, .5, 11, .1), at + k * BEAT, .24 if k % 4 == 0 else .1)
        for k in range(64):
            if k % 4 != 0: putc(M, band(rng.standard_normal(int(.05 * R)), lo=6500) * dec(T(.05), 90, .0005), at + k * BEAT / 4, .05 if k % 2 else .08, .5 if k % 3 else -.5)
        putc(M, saw(hz(L[0]), BAR * 4 + 1, 420, .008, 3, 5) * env(BAR * 4 + 1, 2., 1.5), at, .16)
    return hall(M, 2.2, .35, 4200)
def m_battle():
    M = mix()
    for i, (at, b, L) in enumerate(chords()):
        for br in range(4):
            a = at + br * BAR
            for p, g, f in [(0, 1., 46), (.75, .5, 58), (1.5, .8, 46), (2., .55, 70), (2.5, .75, 52), (3., .6, 58), (3.25, .45, 70), (3.5, .7, 46)]: putc(M, drum(f, 1.3, 5.5, .55), a + p * BEAT, g * .62, (f - 58) / 40.)
            for p in ([1, 3] if br < 3 else [1, 2.5, 3, 3.25, 3.5, 3.75]): putc(M, band(rng.standard_normal(int(.35 * R)), lo=500, hi=7000) * dec(T(.35), 15, .001) + drum(170, .35, 18, .2), a + p * BEAT, .17, .1)
            for k in range(16): m = [L[2], L[2], L[3], L[2], L[4], L[2], L[3], L[2]][k % 8]; putc(M, pluck(hz(m + 12), .3, 2600), a + k * BEAT / 4, .15 if k % 4 == 0 else .10, .4 if k % 2 else -.4)
            for p, n in ([(0, 1.6), (2.5, .7), (3.25, .6)] if br % 2 == 0 else [(0, 2.6)]):          # low brass
                s = n * BEAT + .25; t = T(s); w = np.minimum(1, t / .16)
                for m, g in [(b + 12, .30), (L[1], .2), (L[2], .16)]: lo = saw(hz(m), s, 700, .003, 2, m); hi = saw(hz(m), s, 2600, .003, 2, m); putc(M, (lo * (1 - w) + hi * w) * env(s, .05, .22), a + p * BEAT, g, (m - 50) / 60.)
        t = T(3.2); putc(M, band(rng.standard_normal(len(t)), lo=2500, hi=12000) * (t / 3.2) ** 3, at + BAR * 4 - 3.2, .09); putc(M, band(rng.standard_normal(int(2.6 * R)), lo=2000, hi=13000) * dec(T(2.6), 1.9, .002), at, .14)
    return sat(hall(M, 2.6, .4, 5200) * .9, 1.1)
TUNE = [(69, 3), (65, 1), (74, 4), (72, 2), (70, 1), (69, 1), (65, 4), (69, 3), (67, 1), (65, 4), (64, 2), (67, 2), (64, 4), (69, 3), (74, 1), (77, 4), (74, 2), (70, 1), (67, 1), (62, 4), (65, 3), (69, 1), (74, 4), (73, 3), (76, 1), (69, 4)]          # two beats of rest make up the rest of the four bars
def m_theme():
    M = mix(); at = 0.
    for m, n in TUNE:
        s = n * BEAT * 1.0 * (128 / sum(q for _, q in TUNE)) ; d = s + .5; x = saw(hz(m), d, 1500, .003, 3, m) * env(d, .22, .6); y = saw(hz(m - 12), d, 700, .003, 2, m + 1) * env(d, .3, .6); putc(M, x, at, .2, -.12); putc(M, y, at, .22, .15); at += s
    return hall(M, 4.5, .7, 5000)
PORT = [(41, [53, 57, 60, 64, 67]), (36, [52, 55, 60, 62, 67]), (38, [53, 57, 60, 65, 69]), (34, [53, 58, 62, 65, 69])]          # F C Dm Bb, warm
def m_port():
    M = mix(); d = BAR * 4
    for i in range(8):
        b, L = PORT[i % 4]; at = i * d
        for j, m in enumerate(L): putc(M, saw(hz(m), d + 2.5, 760, .005, 3, m) * env(d + 2.5, 2.6, 3.), at - 1., .085, (j - 2) * .35)
        for br in range(4): t = T(2.6); putc(M, (np.sin(TAU * hz(b) * t) + .3 * np.sin(TAU * hz(b + 12) * t)) * dec(t, 1.4, .02), at + br * BAR, .34); putc(M, (np.sin(TAU * hz(b) * t)) * dec(t, 2., .02), at + br * BAR + 2.5 * BEAT, .2)
        for k in range(32):
            if (k * 5 + i * 3) % 8 in (0, 2, 3, 5, 7): m = L[(k * 3 + i) % 5] + (12 if (k + i) % 7 < 4 else 0); putc(M, key(hz(m), 3., 2.4), at + k * BEAT / 2 + rng.uniform(0, .02), .13 if k % 4 else .18, np.sin(k * 1.7) * .5)
        if i >= 4:
            for m, p, n in [(L[4] + 12, 0, 5), (L[3] + 12, 5, 3), (L[2] + 12, 8, 6)]: putc(M, saw(hz(m), n * BEAT + .6, 1300, .003, 2, m) * env(n * BEAT + .6, .4, .8), at + p * BEAT, .08, .2)
    return hall(M, 3.2, .5, 5200)
def sting(L, low):                                                             # after a fight
    M = np.zeros((2, int(7 * R)))
    for j, (at, ms, n) in enumerate(L):
        for m in ms: x = saw(hz(m), n, 1900, .003, 3, m) * env(n, .06, min(2., n * .6)); i = int(at * R); k = min(len(x), M.shape[1] - i); M[:, i:i + k] += x[:k] * .2
        x = drum(low, 1.6, 4, .4); i = int(at * R); k = min(len(x), M.shape[1] - i); M[:, i:i + k] += x[:k] * .8
    return wet(M, 3.5, .5)
JOBS = {k: (f, a) for k, f, a in [(n + str(i + 1), g, (i,)) for n, g, c in [("gun", gun, 4), ("hit", hit, 4), ("boom", boom, 3), ("missile", missile, 3), ("groan", groan, 3), ("clank", clank, 3), ("step", step, 5), ("crawl", crawl, 3), ("far", far, 3), ("ric", ric, 3)] for i in range(c)]
    + [(f.__name__, f, ()) for f in [spinal, charge, alarm, klaxon, warpup, warp, pd, field, down, clamp, jets, air, hiss, door, latch, flush, bell, thud]]
    + [("lock", tone, ([(1175, 0, .07), (1568, .075, .16)], .3, 14)), ("unlock", tone, ([(784, 0, .09), (523, .09, .2)], .35, 12)), ("click", tone, ([(880, 0, .05)], .09, 70, .001, (1., .5, .3))), ("beep", tone, ([(1640, 0, .08)], .12, 12)), ("ding", tone, ([(880, 0, .9), (1318, .22, 1.2)], 1.6, 3.6))]
    + [("win", sting, ([(0, [50, 57, 62], .5), (.5, [50, 57, 65], .5), (1., [53, 60, 69], .5), (1.5, [50, 57, 62, 66, 74], 5)], 50)), ("loss", sting, ([(0, [50, 57, 65], 1.4), (1.3, [46, 53, 62], 1.6), (2.8, [38, 45, 50, 53], 4.2)], 40))]
    + [(f.__name__, f, ()) for f in [m_calm, m_tense, m_battle, m_theme, m_port]]}
QUIET = {"click": .35, "beep": .5, "lock": .5, "unlock": .5, "ding": .5, "alarm": .55, "klaxon": .7, "step": .5, "jets": .5, "hiss": .5}
def one(k):
    global rng
    rng = np.random.default_rng(sum(map(ord, k)))
    if k == "loops":
        for n, x in loops().items(): save(n, x, .7, True)
        return k
    f, a = JOBS[k]; save(k, f(*a), next((v for q, v in QUIET.items() if k.startswith(q)), .9), k.startswith("m_"), 5 if k.startswith("m_") else 4); return k
if __name__ == "__main__":
    L = sys.argv[1:] or [*JOBS, "loops"]
    with ProcessPoolExecutor(6) as p:
        for k in p.map(one, L): print(k, end=" ", flush=True)
    print()
