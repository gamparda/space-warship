"""Where the crew can sit and work, read off the finished rooms: seats, sofas and worktops are flat places at a certain height with nothing in the way.
python ship/crew_jobs.py [NAMES...] -> game/godot/models/crew_jobs.json   {room: {seats: [[x, height, z, degrees, clip]], works: [[x, z, degrees]]}}.  PIC=dir draws plans."""
import json, os, struct, sys, glob, math
import numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'game', 'godot', 'models'); C = .04
CT = {5123: np.uint16, 5125: np.uint32, 5126: np.float32, 5121: np.uint8}; N = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def tris(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); o = 28 + n; out = []
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; w = N[a['type']]; return np.frombuffer(b, CT[a['componentType']], a['count'] * w, o + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w)
    for q in j['nodes']:
        if 'mesh' not in q or q.get('name', '').startswith(('Slide', 'Door')): continue
        for p in j['meshes'][q['mesh']]['primitives']: out.append((acc(p['attributes']['POSITION']).astype(np.float64) + np.array(q.get('translation', [0, 0, 0])))[acc(p['indices']).ravel()].reshape(-1, 3, 3))
    return np.concatenate(out)
def points(T):                                            # the surface as points no farther apart than half a cell
    e = np.linalg.norm(np.roll(T, -1, 1) - T, axis=2).max(1); k = np.clip(np.ceil(e / (C * .5)).astype(int), 1, 400); P = []; I = []
    for n in np.unique(k):
        S = np.nonzero(k == n)[0]; g = np.array([(a, b) for a in range(n + 1) for b in range(n + 1 - a)], np.float64) / n
        for s in np.array_split(S, max(1, len(S) * len(g) // 2000000)): t = T[s]; P.append((t[:, None, 0] + (t[:, 1] - t[:, 0])[:, None] * g[None, :, :1] + (t[:, 2] - t[:, 0])[:, None] * g[None, :, 1:]).reshape(-1, 3)); I.append(np.repeat(s, len(g)))
    return np.concatenate(P), np.concatenate(I)
def parts(M):                                             # connected areas
    L = np.zeros(M.shape, int); n = 0; out = []
    for s in zip(*np.nonzero(M)):
        if L[s]: continue
        n += 1; L[s] = n; Q = [s]; k = 0
        while k < len(Q):
            x, y = Q[k]; k += 1
            for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= a < M.shape[0] and 0 <= b < M.shape[1] and M[a, b] and not L[a, b]: L[a, b] = n; Q.append((a, b))
        out.append(np.array(Q))
    return out
def room(name):
    A = json.load(open(f'{D}/interior_{name}.json', encoding='utf8')); F = [f for f in A['floors'] if abs(f[4]) < .12 and abs(f[5]) < .12]
    if not F: return None
    T = tris(f'{D}/interior_{name}.glb'); T = T[(T[:, :, 1].min(1) < 1.7) & (T[:, :, 1].max(1) > .1)]; lo = np.array([min(f[0] for f in F), min(f[2] for f in F)]); hi = np.array([max(f[1] for f in F), max(f[3] for f in F)]); S = np.ceil((hi - lo) / C).astype(int) + 1
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(n, axis=1); up = np.abs(n[:, 1]) > .85 * l; P, I = points(T); g = np.floor((P[:, [0, 2]] - lo) / C).astype(int); ok = (g >= 0).all(1) & (g < S).all(1); P, I, g = P[ok], I[ok], g[ok]; y = P[:, 1]
    def grid(m): M = np.zeros(S, bool); M[g[m, 0], g[m, 1]] = True; return M
    def height(m): H = np.zeros(S); np.maximum.at(H, (g[m, 0], g[m, 1]), y[m]); return H
    flat = up[I]; low = flat & (y > .36) & (y < .64); H = height(low); back = grid((y > .68) & (y < 1.25)); over = grid((y > .66) & (y < 1.5)); table = grid(flat & (y > .66) & (y < .86)); big = np.zeros(S, bool); [big.__setitem__((q[:, 0], q[:, 1]), True) for q in parts(table) if len(q) * C * C > .2]; table = big; seats = []; pt = lambda c: lo + (np.asarray(c) + .5) * C
    scr = [(np.array([q['p'][0], q['p'][2]]), q['p'][1]) for q in A.get('screens', [])]; ph = np.arange(24) * math.tau / 24; ring = np.stack([np.sin(ph), np.cos(ph)], 1)
    for q in parts((H > 0) & ~over):
        a = len(q) * C * C; w = (np.ptp(q, 0) + 1) * C; c = q.mean(0)
        if not .05 < a < 2.6 or min(w) < .22: continue
        h = float(np.median(H[q[:, 0], q[:, 1]])); at = lambda M, p, r: sum(M[tuple(k)] for k in ((np.asarray(p) + ring * r / C).round().astype(int)) if (k >= 0).all() and (k < S).all())
        def look(M, p, r): v = np.zeros(2); k = (np.asarray(p) + ring * r / C).round().astype(int); g_ = [(k[i] >= 0).all() and (k[i] < S).all() and M[tuple(k[i])] for i in range(24)]; return sum((ring[i] for i in range(24) if g_[i]), v), sum(g_)
        if max(w) < .68:                                  # a chair or a stool
            if a < .06 or a > .36 or a < .55 * w[0] * w[1]: continue
            b, m = look(back, c, max(w) * .5 + .05); t, k = look(table, c, .46); u = look(table, c, .62)[0]; d = t if k > 2 else -b if 1 < m < 15 and np.linalg.norm(b) > 1 else t if k else u
            if np.linalg.norm(d) < .5: d = pt(S / 2 - .5) - pt(c)
            d = d / np.linalg.norm(d); S_ = [c]
        elif min(w) > .38 and min(w) < 1.0 and max(w) < 3.6 and a > .5 * w[0] * w[1]:   # a sofa or a bench: along its longer side
            ax = int(w[1] > w[0]); d = np.zeros(2); E = [back[tuple(np.clip((c + s * np.eye(2)[1 - ax] * (min(w) / 2 + .07) / C + np.eye(2)[ax] * i / C).round().astype(int), 0, S - 1))] for s in (-1, 1) for i in np.linspace(-max(w) * .35, max(w) * .35, 7)]; e = np.array(E).reshape(2, 7).sum(1)
            if e.max() < 5 or e.min() > 2: continue
            d[1 - ax] = 1 if e[0] > e[1] else -1; k = max(1, int((max(w) - .1) / .66)); S_ = [c + np.eye(2)[ax] * (i - (k - 1) / 2) * .66 / C + d * min(w) * .08 / C for i in range(k)]
        else: continue
        for s in S_:
            p = pt(s - .5 + 0); front = pt(s) + d * .55; t = look(table, s, .42)[0].dot(d) > .5; near = [z for z, zy in scr if np.linalg.norm(z - pt(s)) < 1.5 and (z - pt(s)).dot(d) > .3 and .7 < zy < 1.6]
            if any(math.hypot(q_[0] - p[0], q_[2] - p[1]) < .5 for q_ in seats): continue
            seats.append([round(float(p[0]), 2), round(h, 3), round(float(p[1]), 2), round(math.degrees(math.atan2(d[0], d[1])), 1), 'type' if near else 'eat' if t and name in ('mess',) else 'sit'])
    top = (height(flat & (y > .72) & (y < 1.1)) > 0) & ~grid((y > 1.16) & (y < 1.6)); works = []; free = np.ones(S, bool)
    for b in A['blocks']:
        i = np.floor((np.array([[b[0], b[2]], [b[1], b[3]]]) - lo) / C).astype(int); i = np.clip(i, 0, S); free[i[0][0]:i[1][0], i[0][1]:i[1][1]] = False
    tall = grid((y > .3) & (y < 1.4))
    for b in A['blocks']:
        if any(b[0] < q[0] < b[1] and b[2] < q[2] < b[3] for q in seats): continue
        m = np.array([b[0] + b[1], b[2] + b[3]]) / 2; h = np.array([b[1] - b[0], b[3] - b[2]]) / 2
        for d in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            d = np.array(d); o = np.array([d[1], d[0]]); w = h[abs(o).argmax()] if d[0] == 0 else h[1]
            if w < .3 or w < .55 and max(h) > .6: continue
            for i in range(max(1, int(w * 2 / 1.1))):
                e = m + d * h + o * (0 if w < .55 else -w + (i + .5) * 1.1); s = np.floor((e + d * .36 - lo) / C).astype(int); s0 = s - 5; s1 = s + 6
                if (s0 < 0).any() or (s1 > S).any() or not free[s0[0]:s1[0], s0[1]:s1[1]].all() or tall[s0[0]:s1[0], s0[1]:s1[1]].mean() > .06: continue
                k = [np.floor((e - d * r + o * v - lo) / C).astype(int) for r in (.08, .14, .2, .26) for v in (-.2, -.1, 0, .1, .2)]; k = [q for q in k if (q >= 0).all() and (q < S).all()]
                if not k or np.mean([top[tuple(q)] for q in k]) < .6: continue
                p = e + d * .36
                if not any(f[0] < p[0] < f[1] and f[2] < p[1] < f[3] for f in F): continue
                if all(math.hypot(q[0] - p[0], q[1] - p[1]) > .9 for q in works): works.append([round(float(p[0]), 2), round(float(p[1]), 2), round(math.degrees(math.atan2(-d[0], -d[1])))])
    if os.environ.get('PIC'):
        from PIL import Image, ImageDraw
        im = np.zeros((*S, 3), np.uint8); im[~free] = (50, 50, 60); im[tall] = (90, 90, 100); im[table] = (120, 90, 50); im[top] = (60, 110, 60); im[H > 0] = (60, 90, 150); z = Image.fromarray(im.transpose(1, 0, 2)).resize((S[0] * 3, S[1] * 3), 0); dr = ImageDraw.Draw(z)
        for x, zz, a, col in [(q[0], q[2], q[3], {'eat': (255, 200, 60), 'type': (90, 230, 255), 'sit': (255, 120, 120)}[q[4]]) for q in seats] + [(q[0], q[1], q[2], (140, 255, 140)) for q in works]: p = (np.array([x, zz]) - lo) / C * 3; e = p + np.array([math.sin(math.radians(a)), math.cos(math.radians(a))]) * 22; dr.ellipse([p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6], fill=col); dr.line([*p, *e], fill=col, width=3)
        z.save(f"{os.environ['PIC']}/jobs_{name}.png")
    return dict(seats=seats, works=works)
if __name__ == '__main__':
    L = sys.argv[1:] or sorted(os.path.basename(p)[9:-5] for p in glob.glob(f'{D}/interior_*.json')); L = [n for n in L if os.path.exists(f'{D}/interior_{n}.glb') and not n.startswith(('deck', 'stairs', 'corridor', 'crew_'))]
    from concurrent.futures import ProcessPoolExecutor
    f = f'{D}/crew_jobs.json'; J = json.load(open(f)) if os.path.exists(f) else {}
    with ProcessPoolExecutor(4) as X:
        for n, r in zip(L, X.map(room, L)):
            if r: J[n] = r; print(f"{n:12} seats {len(r['seats']):3}  works {len(r['works']):3}")
    json.dump(J, open(f, 'w'), separators=(',', ':'))
