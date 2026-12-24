"""Traces of use, lying on the surfaces of the rooms.   python make_room_marks.py ../game/godot/textures/room
marks_c/_n.png: 8 x 8 cells of 512 points, a row for every kind; notes_c/_n.png: 8 x 32 cells of 512 x 256, four to a room in the order of room_notes.py. Alpha of _c: how much covers the surface."""
import sys, os, zlib, numpy as np; sys.argv = sys.argv[:2]
import make_room_textures as T; from make_room_textures import *; from PIL import ImageDraw, ImageFont
from room_notes import NOTES, PLAIN
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'; C = 512
KINDS = ['drip', 'ring', 'scuff', 'scratch', 'oil', 'boot', 'smudge', 'damp']
def drops(sd, share):                                # small round splashes, thinning out from the middle
    X, Y = T.X, T.Y; n = np.random.default_rng(sd + 7).random((C, C)); a = np.zeros((C, C))
    for s in (3., 5.5): g = gaussian_filter(n, s, mode='wrap'); g = (g - g.mean()) / g.std() - np.hypot(X - .5, Y - .5) * 2.4; t = np.quantile(g, 1 - share); a = np.maximum(a, S(0, .10, g - t))
    return a
def cell(kind, i):                                   # -> colour, alpha, roughness, height; linear
    T.grid_(C, 1); X, Y = T.X, T.Y; sd = zlib.crc32(kind.encode()) % 9973 + i * 131; r = np.random.default_rng(sd); f = fbm(sd, 4, 7); g = fbm(sd + 1, 24, 5); u, v = X - .5, Y - .5; edge = S(0, .10, np.minimum(np.minimum(X, 1 - X), np.minimum(Y, 1 - Y))); h = np.full((C, C), .5)
    if kind == 'drip':                               # dirty water that ran down from a joint: thin runs, a dark foot to each
        a = np.zeros((C, C)); x0 = .2
        for _ in range(int(r.integers(4, 9))):
            x = r.uniform(.12, .88); l = r.uniform(.25, .88); w = r.uniform(.006, .022); xx = x + (fbm(int(r.integers(1e6)), 3, 3) - .5) * .05; b = np.exp(-((X - xx) / w) ** 2) * S(l + .02, l - .04, Y) if False else np.exp(-((X - xx) / w) ** 2) * (1 - S(l - .03, l + .02, Y)); a = np.maximum(a, b * r.uniform(.35, .9) * (.55 + .45 * (1 - Y / max(l, .1))))
        a = np.maximum(a, (1 - S(.0, .16, Y + (f - .5) * .15)) * .55) * (.55 + .7 * g) * S(0, .10, np.minimum(X, 1 - X)); return flat((.085, .062, .042)) * (.7 + .7 * f)[..., None], a * .85, .55 + .2 * g, h
    if kind == 'ring':                               # cups and tins
        a = np.zeros((C, C))
        for _ in range(int(r.integers(1, 4))): cx, cy, q = r.uniform(.35, .65), r.uniform(.35, .65), r.uniform(.17, .26); d = np.hypot(X - cx, Y - cy) + (f - .5) * .012; w = np.arctan2(Y - cy, X - cx); a = np.maximum(a, np.exp(-((d - q) / .007) ** 2) * S(.05, .6, .5 + .5 * np.sin(w + r.uniform(0, 6)) + g * .5) + .10 * (d < q))
        a = np.maximum(a, drops(sd, .0035) * .6); return flat((.075, .038, .016)), a * edge * .8, .30 + .2 * g, h
    if kind == 'scuff':                              # black marks of heels and wheels
        a = np.zeros((C, C)); im = Image.new('L', (C, C)); d = ImageDraw.Draw(im)
        for _ in range(int(r.integers(5, 16))):
            x, y, w, q, k = r.uniform(.15, .85), r.uniform(.15, .85), r.normal(0, .5) + i, r.uniform(.05, .30), r.uniform(-1.6, 1.6); p = [((x + np.cos(w + k * t) * q * t) * C, (y + np.sin(w + k * t) * q * t) * C) for t in np.linspace(0, 1, 14)]; d.line(p, fill=int(r.integers(90, 255)), width=int(r.integers(2, 11)))
        a = gaussian_filter(np.asarray(im) / 255., 1.3) * S(.30, .62, fbm(sd + 5, 60, 4)); return flat((.016, .015, .015)), a * edge * .75, .62 + .2 * g, h
    if kind == 'scratch':                            # worn through by trolleys and tool boxes
        im = Image.new('L', (C, C)); d = ImageDraw.Draw(im)
        for _ in range(int(r.integers(9, 26))): x, y, l, k = r.uniform(.08, .7), r.normal(.5, .13), r.uniform(.05, .5), r.normal(0, .06); d.line([(x * C, y * C), ((x + l) * C, (y + k * l) * C)], fill=int(r.integers(80, 255)), width=int(r.choice((1, 1, 2, 3))))
        a = gaussian_filter(np.asarray(im) / 255., .7); a = np.clip(a * 1.3, 0, 1) * (.4 + .8 * g); c = mix(flat((.42, .41, .40)), (.16, .075, .035), S(.5, .8, f)); return c, a * edge, .42 + .2 * g, .5 - .5 * a
    if kind == 'oil':                                # spilt, wiped once
        d = np.hypot(u * r.uniform(.8, 1.3), v * r.uniform(.8, 1.3)) + (fbm(sd + 2, 5, 6) - .5) * .34; a = 1 - S(.20, .25, d); a = np.maximum(a * .82, drops(sd, .010) * .8); a *= .75 + .4 * f; return flat((.016, .013, .010)), a * edge, .10 + .16 * g, h
    if kind == 'boot':                               # a pair of prints, heel and sole with bars
        a = np.zeros((C, C))
        for q, (cx, cy) in enumerate(((.33, .68), (.66, .32))):
            w = r.normal(0, .10); x, y = (X - cx) * np.cos(w) + (Y - cy) * np.sin(w), -(X - cx) * np.sin(w) + (Y - cy) * np.cos(w); sole = ((x / .085) ** 2 + ((y + .055) / .135) ** 2 < 1) & (y < .045); heel = (np.abs(x) < .062) & (y > .075) & (y < .175) & (x * x + (y - .10) ** 2 < .008); b = gaussian_filter((sole | heel).astype(np.float32), 1.5) * (.25 + .75 * S(-.2, .3, np.cos(y * 2 * pi * 34 + np.abs(x) * 30))); a = np.maximum(a, b)
        a *= S(.30, .62, f * .6 + g * .4); return flat((.050, .043, .036)), a * .55, .75 + .1 * g, h
    if kind == 'smudge':                             # where hands and shoulders pass
        a = np.zeros((C, C))
        for _ in range(int(r.integers(5, 11))): x, y, w = r.normal(.5, .15), r.normal(.5, .13), r.uniform(0, 3.1); p, q = (X - x) * np.cos(w) + (Y - y) * np.sin(w), -(X - x) * np.sin(w) + (Y - y) * np.cos(w); a += np.exp(-(p / r.uniform(.07, .2)) ** 2 - (q / r.uniform(.02, .06)) ** 2) * r.uniform(.2, .6)
        return flat((.10, .08, .058)), np.clip(a, 0, 1) * (.3 + .9 * f) * edge * .42, .30 + .25 * g, h
    d = np.hypot(u, v) + (fbm(sd + 2, 3, 6) - .5) * .36; q = .27; a = (1 - S(q - .02, q, d)) * .20 + np.exp(-((d - q) / .010) ** 2) * .62 + np.exp(-((d - q * .72) / .016) ** 2) * .30; return flat((.20, .125, .055)), a * edge * (.6 + .6 * g), .7 + .1 * g, h          # damp: old water, brown at the rim
pi = np.pi
def pack(c, a, ro, h, depth=.6): gx, gy = np.gradient(h, axis=1) * depth * 4, np.gradient(h, axis=0) * depth * 4; l = 1 / np.sqrt(gx * gx + gy * gy + 1); s = np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055); q = lambda z: (np.clip(z, 0, 1) * 255 + .5).astype(np.uint8); return q(np.dstack([s, a])), q(np.dstack([-gx * l * .5 + .5, gy * l * .5 + .5, ro, h]))
def font(size, w):
    f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../game/godot/fonts/NotoSansKR.ttf'), size)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
def hand(d_size, text, size, sd, w=350, gap=1.18):   # letters that stand unevenly, then pulled about a little
    W, H = d_size; r = np.random.default_rng(sd); im = Image.new('L', (W * 2, H * 2)); lines = text.split('\n'); size *= 2; f = font(size, w)
    while max(f.getlength(q) for q in lines) * 1.02 > W * 2 * .86: size -= 4; f = font(size, w)
    y = H - size * gap * len(lines) / 2 - size * .16
    for q in lines:
        x = W - f.getlength(q) * .5 + r.normal(0, 14); slope = r.normal(0, .018)
        for ch in q:
            g = Image.new('L', (size * 2, size * 2)); ImageDraw.Draw(g).text((size * .5, size * .3), ch, font=f, fill=255); k = r.normal(1, .06); g = g.rotate(r.normal(0, 4), Image.BICUBIC).resize((int(size * 2 * k), int(size * 2 * k * r.normal(1, .04)))); im.paste(255, (int(x - size * .5), int(y - size * .3 + r.normal(0, size * .035) + slope * (x - W))), g); x += f.getlength(ch) * .97
        y += size * gap
    a = np.asarray(im, np.float32) / 255; dx, dy = (gaussian_filter(r.standard_normal(a.shape).astype(np.float32), 13) * 13 * 3.4 * 2.2 for _ in range(2)); from scipy.ndimage import map_coordinates
    yy, xx = np.mgrid[0:H * 2, 0:W * 2]; a = map_coordinates(a, [yy + dy, xx + dx], order=1); return a.reshape(H, 2, W, 2).mean((1, 3))
def note(k, i, sl, n):                               # i: 0 paper stuck on, 1 scrawl of a felt pen, 2 printed label, 3 check list
    W, H = 512, 256; sd = n * 17 + i; r = np.random.default_rng(sd); T.grid_(512, 1); f = T.fbm(sd, 5, 6)[:H]; fine = T.fbm(sd + 1, 90, 3)[:H]; Y, X = np.mgrid[0:H, 0:W]; txt = NOTES[sl] if sl else None; one = lambda c: np.ones((H, W, 3)) * np.asarray(c)
    ro = .78 + .1 * fine; h = np.full((H, W), .5)
    ink = lambda t, s, w=350, seed=0: hand((W, H), t, s, sd + seed, w)[..., None]
    if i == 1: a = ink(txt[1], 62, 520)[..., 0]; col = ((.02, .02, .025), (.05, .07, .22), (.30, .03, .025))[n % 3]; return one(col), a * (.55 + .45 * T.S(.2, .5, f)) * .88, ro * .7, h
    ang = r.normal(0, .035) if i != 2 else 0; x, y = (X - W / 2) * np.cos(ang) + (Y - H / 2) * np.sin(ang), -(X - W / 2) * np.sin(ang) + (Y - H / 2) * np.cos(ang); hw, hh = ((205, 98) if i == 0 else (222, 104) if i == 2 else (214, 110)); a = ((np.abs(x) < hw) & (np.abs(y) < hh)).astype(float)
    if i == 0:
        c = one(((.78, .66, .20), (.74, .72, .66), (.36, .60, .62), (.74, .42, .40))[n % 4]) * (.86 + .22 * f)[..., None]; q = ink(txt[0], 52, 420); c = c * (1 - q * .93) + np.array((.02, .022, .045)) * q * .93; tape = (np.abs(x) < 62) & (np.abs(y + hh - 6) < 17); c = np.where(tape[..., None], c * .5 + .5 * np.array((.62, .55, .36)), c); a = np.maximum(a, tape * .55); ro = np.where(tape, .25, ro); h = h + (f - .5) * .5; curl = np.clip((y / hh) * .5 + .5, 0, 1); c = c * (1 - .16 * curl ** 6)[..., None]
    else:
        im = Image.new('RGB', (W * 2, H * 2), (236, 234, 224) if i == 3 else (214, 170, 40) if n % 2 else (222, 224, 222)); d = ImageDraw.Draw(im); num = zlib.crc32(sl.encode()) % 9000 + 1000
        if i == 2:
            d.rectangle((58, 48, 966, 464), outline=(24, 24, 26), width=6); d.rectangle((58, 48, 966, 150), fill=(24, 24, 26)); d.text((512, 98), '정기 점검', font=font(66, 800), fill=(236, 234, 224), anchor='mm')
            for j, t in enumerate(('구역  %d-%s' % (n % 5 + 1, num), '점검  %d일마다' % (7 + num % 5 * 7), '담당  정비 %d조' % (num % 6 + 1))): d.text((100, 172 + j * 92), t, font=font(58, 600), fill=(24, 24, 26))
            d.ellipse((740, 220, 900, 380), outline=(150, 30, 26), width=8); d.text((820, 300), '합격', font=font(54, 800), fill=(150, 30, 26), anchor='mm')
        else:
            d.text((512, 78), '하루 점검표', font=font(52, 700), fill=(30, 30, 34), anchor='mm'); [d.line((90, 124 + j * 100, 934, 124 + j * 100), fill=(150, 150, 150), width=3) for j in range(4)]
            for j, t in enumerate(txt[2].split('|')):
                d.text((110, 140 + j * 100), t, font=font(50, 450), fill=(30, 30, 34))
                for q in range(5):
                    x0 = 540 + q * 78; d.rectangle((x0, 146 + j * 100, x0 + 52, 198 + j * 100), outline=(90, 90, 90), width=3)
                    if (num >> (j * 5 + q)) % 4 or q < 2: d.line((x0 + 6, 172 + j * 100, x0 + 22, 192 + j * 100, x0 + 56 + int(r.integers(0, 12)), 136 + j * 100), fill=(28, 44, 130), width=7)
        c = (np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255) ** 2.2 * (.80 + .22 * f)[..., None]; c = T.mix(c, (.34, .26, .16), T.S(.66, .95, f) * .5); ro = ro if i == 3 else .32 + .2 * f
        if i == 2: ex = np.minimum(np.abs(np.abs(x) - 206), 99) + np.minimum(np.abs(np.abs(y) - 90), 99); c = np.where((ex < 9)[..., None], .20, c); h = np.where(ex < 9, .8, h)
        else: c = np.where((np.hypot(np.abs(x) - 196, y + 96) < 6)[..., None], (.5, .05, .03), c)
    return c, gaussian_filter(a, .6), ro, h
def side(j):
    if j < 64: k = KINDS[j // 8]; return j, pack(*cell(k, j % 8))
    j -= 64; sl = list(NOTES)[j // 4]; return j + 64, pack(*note(None, j % 4, sl, j // 4), depth=.25)
if __name__ == '__main__':
    A = [np.zeros((C * 8, C * 8, 4), np.uint8) for _ in range(2)]; n = len(NOTES); Bq = [np.zeros((256 * 32, C * 8, 4), np.uint8) for _ in range(2)]
    for q in A + Bq: q[..., :3] = 128
    with ProcessPoolExecutor(6) as ex:
        for j, (c, m) in ex.map(side, range(64 + n * 4), chunksize=4):
            if j < 64: y, x = j // 8 * C, j % 8 * C; A[0][y:y + C, x:x + C], A[1][y:y + C, x:x + C] = c, m
            else: j -= 64; y, x = j // 8 * 256, j % 8 * C; Bq[0][y:y + 256, x:x + C], Bq[1][y:y + 256, x:x + C] = c, m
    os.makedirs(OUT + '/half', exist_ok=True)
    for nm, q in (('marks', A), ('notes', Bq)):
        for e, a in zip('cn', q): im = Image.fromarray(a); im.save(f'{OUT}/{nm}_{e}.png', compress_level=3); im.resize((im.width // 2, im.height // 2), Image.BOX).save(f'{OUT}/half/{nm}_{e}.png')
    bg = lambda a: Image.fromarray((a[..., :3] * (a[..., 3:] / 255.) + 190 * (1 - a[..., 3:] / 255.)).astype(np.uint8)); bg(A[0]).resize((1024, 1024)).save('__pycache__/marks.png'); bg(Bq[0][:2048]).resize((1600, 800)).save('__pycache__/notes.png'); print(n, 'rooms')
