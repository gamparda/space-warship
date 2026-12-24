"""Lays out the inside of a smaller ship: passages along the cells of a grid, rooms of the big ship at their true size right beside them, stairs that stand at the same place on every deck.
Used by plan_ca.py (cruiser) and plan_sn.py (sniper). Same axes as deck_plan.py: x to the bow, z to starboard, cells of 6 m; deck 2 is at y = 0, a deck is 5 m."""
import json, re, sys
import numpy as np
from deck_plan import KOR as KOR0, turn, HERE
C = 6.; H = 5.; GAP = .65; SW = 2.62; SD = 5.6; WALL = .30; YAW = dict(d=0, r=90, u=180, l=270)
def hull(path):
    """cells of a ship file: V[x, z, y], size of a cell"""
    c = 5.; V = None
    for l in open(path, encoding='utf8'):
        l = l.split('#')[0]; w = l.split()
        if not w: continue
        if w[0] == 'cell': c = float(w[1])
        if w[0] == 'size': V = np.zeros([int(v) for v in w[1:4]], bool)
        if w[0] in ('box', 'shell'): k = [int(v) for v in re.findall(r'(?<=\s)-?\d+(?=\s|$)', l)][:6]; V[k[0]:k[1] + 1, k[2]:k[3] + 1, k[4]:k[5] + 1] = 1
    return V, c
class Plan:
    def __init__(s, SET, names, low, X0, Z0, W, HW, segs, places, ends, stairs, kor, bridge, reactor, ship, shift, floor2):
        s.SET, s.NAMES, s.low, s.X0, s.Z0, s.W, s.HW, s.segs, s.bridge, s.reactor, s.shift, s.floor2 = SET, names, low, X0, Z0, W, HW, segs, bridge, reactor, shift, floor2
        s.F = json.load(open(HERE + '/room_facts.json', encoding='utf8')); s.F.update(json.load(open(HERE + '/room_facts%s.json' % SET, encoding='utf8'))); s.KOR = dict(KOR0, **kor); s.hull = hull(HERE + '/../game/data/' + ship); s.bad = []; s.ROOMS = []; s.R_ = HW + GAP
        s.CELLS = {d: [] for d in range(5)}; s.LINK = {d: set() for d in range(5)}
        for d, L in segs.items():
            for k, q, a, b in L:
                P = [(i, q) if k == 'h' else (q, i) for i in range(a, b + 1)]; s.CELLS[d] += [p for p in P if p not in s.CELLS[d]]
                for p, r in zip(P, P[1:]): s.LINK[d] |= {(p, r), (r, p)}
        s.TW = [dict(name=n, kind='stairs', cell=[s.near(low, x, row)[0], row], at=[x, round(s.mz(row) + s.R_ * (1 if side == 'd' else -1), 3)], yaw=YAW[side], side=side) for n, (x, row, side) in stairs.items()]; s.TOWER = {}
        for d, side, q, lo, hi, L in places: s.line(d, side, q, lo, hi, L)
        for d, side, cell, slug in ends: x, z = s.mx(cell[0]), s.mz(cell[1]); s.room(slug, d, side, x + s.R_ * dict(r=1, l=-1).get(side, 0), z + s.R_ * dict(d=1, u=-1).get(side, 0), cell)
    mx = lambda s, c: s.X0 + (c + .5) * C
    mz = lambda s, r: s.Z0 + (r + .5) * C
    def near(s, d, u, q, k='h'): return min([c for c in s.CELLS[d] if c[k == 'h'] == q], key=lambda c: abs((s.mx(c[0]) if k == 'h' else s.mz(c[1])) - u))
    def room(s, slug, d, side, px, pz, cell):
        f = s.F[slug]; P = [turn(YAW[side], x, z) for a in f['floors'] for x in a[:2] for z in a[2:4]]; r = [px + min(p[0] for p in P), pz + min(p[1] for p in P), px + max(p[0] for p in P), pz + max(p[1] for p in P)]
        s.ROOMS.append(dict(slug=slug, deck=d, yaw=YAW[side], at=[round(px, 3), round(pz, 3)], door=[round(px, 3), round(pz, 3)], cell=list(cell), side=side, dw=f['dw'], rect=[round((r[0] - s.X0) / C, 4), round((r[1] - s.Z0) / C, 4), round((r[2] - s.X0) / C, 4), round((r[3] - s.Z0) / C, 4)]))
    def line(s, d, side, q, lo, hi, L):
        """rooms side by side between lo and hi; q: row of the passage ('u', 'd') or its column ('l', 'r'); a number in L is a place left free, 'stairs...' where the tower stands"""
        k = 'h' if side in 'ud' else 'v'; T = {t['name']: t['at'][0] for t in s.TW}; mark = [(-1, lo)] + [(i, T[n]) for i, n in enumerate(L) if n in T] + [(len(L), hi)]
        for (i, a), (j, b) in zip(mark, mark[1:]):
            a += SW + WALL if i >= 0 else 0; b -= SW + WALL if j < len(L) else 0; G = L[i + 1:j]; W = []
            for n in G:
                if not isinstance(n, str): W.append((n / 2, n / 2)); continue
                f = s.F[n]['floors']; p, r = min(v[0] for v in f), max(v[1] for v in f); W.append((-p, r) if side in 'dl' else (r, -p))
            free = b - a - sum(map(sum, W)); gap = free / (len(W) + 1) if W else 0
            if W and free < WALL * (len(W) - 1) - 1e-6: s.bad.append((d, side, G, round(free, 2)))
            edge = gap if gap > WALL else 0.; gap = gap if edge else free / max(1, len(W) - 1); u = a + edge
            for n, (l, r) in zip(G, W):
                if isinstance(n, str): c = s.near(d, u + l, q, k); z = (s.mz(q) if k == 'h' else s.mx(q)) + s.R_ * (1 if side in 'dr' else -1); s.room(n, d, side, *((u + l, z) if k == 'h' else (z, u + l)), c)
                u += l + r + gap
    def rects(s, d):
        L = []; w = s.HW; D = [(r['side'], r['door'], r['dw'], tuple(r['cell'])) for r in s.ROOMS if r['deck'] == d] + [(t['side'], t['at'], 1.2, s.near(d, t['at'][0], t['cell'][1])) for t in s.TW if s.NAMES[d]]
        for x, y in s.CELLS[d]:
            mx, mz = s.mx(x), s.mz(y); o = {k: ((x, y), (x + a, y + b)) in s.LINK[d] for k, a, b in (('l', -1, 0), ('r', 1, 0), ('u', 0, -1), ('d', 0, 1))}; e = [mx - w, mx + w, mz - w, mz + w]; ds = [q for q in D if q[3] == (x, y)]
            for side, p, dw, _ in ds: k = 0 if side in 'du' else 2; u = p[0] if side in 'du' else p[1]; e[k] = min(e[k], u - dw / 2 - .45); e[k + 1] = max(e[k + 1], u + dw / 2 + .45)
            L.append((mx - 3 if o['l'] else e[0], mx + 3 if o['r'] else e[1], mz - w, mz + w, (x, y)))
            if o['u'] or o['d'] or e[2] < mz - w or e[3] > mz + w: L.append((mx - w, mx + w, mz - 3 if o['u'] else e[2], mz + 3 if o['d'] else e[3], (x, y)))
            for side, p, dw, _ in ds:
                a = dw / 2 + .30
                if side == 'd': L.append((p[0] - a, p[0] + a, mz + w, p[1] - .5, (x, y)))
                if side == 'u': L.append((p[0] - a, p[0] + a, p[1] + .5, mz - w, (x, y)))
                if side == 'r': L.append((mx + w, p[0] - .5, p[1] - a, p[1] + a, (x, y)))
                if side == 'l': L.append((p[0] + .5, mx - w, p[1] - a, p[1] + a, (x, y)))
        return [tuple(round(v, 3) for v in r[:4]) + (r[4],) for r in L]
    def box(s, r): return [r['rect'][0] * C + s.X0, r['rect'][1] * C + s.Z0, r['rect'][2] * C + s.X0, r['rect'][3] * C + s.Z0]
    def check(s):
        V, S = s.hull; n = V.shape; out = []; over = []; B = [(r['slug'], r['deck'], s.box(r)) for r in s.ROOMS]
        for t in s.TW: z, q = t['at'][1], SD if t['side'] == 'd' else -SD; B += [(t['name'], d, [t['at'][0] - SW, min(z, z + q), t['at'][0] + SW, max(z, z + q)]) for d in range(5) if s.NAMES[d]]
        for a, d, (x0, z0, x1, z1) in B:
            y0 = (2 - d) * H + s.floor2; hi = min(s.F[a]['hi'][1], 4.4) if a in s.F else 2.9; m = t = 0
            for x in np.arange(x0 + .5, x1, 1.):
                for z in np.arange(z0 + .5, z1, 1.):
                    for y in (y0 + .2, y0 + hi - .2): i, j, k = int((x + s.shift) / S + n[0] / 2), int(z / S + n[1] / 2), int(y / S + n[2] / 2); t += 1; m += not (0 <= i < n[0] and 0 <= j < n[1] and 0 <= k < n[2] and V[i, j, k])
            if m: out.append((a, '%.0f%%' % (100 * m / t)))
        for i, (a, d, p) in enumerate(B):
            for b, e, q in B[i + 1:]:
                if d == e and min(p[2], q[2]) - max(p[0], q[0]) > .01 and min(p[3], q[3]) - max(p[1], q[1]) > .01: over.append((a, b))
        for d in range(5):
            for x0, x1, z0, z1, _ in s.rects(d):
                if min(x1 - x0, z1 - z0) < .7: continue
                over += [(a, 'passage', d) for a, e, q in B if e == d and min(x1, q[2]) - max(x0, q[0]) > .3 and min(z1, q[3]) - max(z0, q[1]) > .3]
        slugs = [r['slug'] for r in s.ROOMS]; twice = {q for q in slugs if slugs.count(q) > 1}; print(s.SET, 'rooms', len(s.ROOMS), 'too long', s.bad, 'overlap', over, 'twice', twice, 'outside the hull', out, 'passages %d m' % sum(6 * len(c) for c in s.CELLS.values())); return not (s.bad or over or twice)
    def draw(s, path):
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle
        plt.rcParams['font.family'] = 'Malgun Gothic'; V, S = s.hull; n = V.shape; DK = [d for d in range(5) if s.NAMES[d]]; fig, ax = plt.subplots(len(DK), 1, figsize=(18, 7.4 * len(DK)), facecolor='#0b0f14'); fig.subplots_adjust(.01, .01, .99, .97, 0, .07); COL = ['', '#3c5a3a', '#28606b', '#6b5a28', '']
        for a, d in zip(ax, DK):
            a.set_facecolor('#0b0f14'); a.set_xlim(s.X0 - 2, s.X0 + s.W * C + 2); a.set_ylim(-s.Z0 + 4 if s.Z0 < -30 else 34, s.Z0 - 2); a.set_aspect('equal'); a.axis('off'); a.set_title(s.NAMES[d], color='#dfe8ee', fontsize=18, loc='left'); k = int(((2 - d) * H + s.floor2 + 1.3) / S + n[2] / 2)
            a.imshow(np.where(V[:, :, k].T[..., None], (28, 36, 44), (11, 15, 20)).astype(np.uint8), extent=(-n[0] * S / 2 - s.shift, n[0] * S / 2 - s.shift, n[1] * S / 2, -n[1] * S / 2), zorder=0); a.set_xlim(s.X0 - 2, s.X0 + s.W * C + 2); a.set_ylim(36, -36)
            for p, q, r, e, _ in s.rects(d): a.add_patch(Rectangle((p, r), q - p, e - r, color='#5d7585', lw=0))
            for r in s.ROOMS:
                if r['deck'] == d: x0, y0, x1, y1 = s.box(r); a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, color='#1f7fa8' if 'bridge' in r['slug'] else '#8a4a1c' if 'reactor' in r['slug'] else COL[d], lw=0)); a.text((x0 + x1) / 2, (y0 + y1) / 2, s.KOR[r['slug']].replace(' ', '\n') if x1 - x0 < 13 else s.KOR[r['slug']], color='w', ha='center', va='center', fontsize=11); a.plot(*r['door'], 's', color='#ffb060', ms=6)
            for t in s.TW: q = 1 if t['side'] == 'd' else -1; a.add_patch(Rectangle((t['at'][0] - SW, min(t['at'][1], t['at'][1] + SD * q)), 2 * SW, SD, color='#2f7a55')); a.text(t['at'][0], t['at'][1] + SD / 2 * q, '계단', color='w', ha='center', va='center', fontsize=10)
        fig.savefig(path, dpi=60, facecolor=fig.get_facecolor())
    def sees(s, d, R):
        import collections
        q = .3; g = np.zeros((int(-2 * s.Z0 / q) + 40, int(s.W * C / q) + 4), bool); own = collections.defaultdict(list)
        for a, b, c, e, k in R:
            g[max(0, int(round((c - s.Z0) / q))):int(round((e - s.Z0) / q)), max(0, int(round((a - s.X0) / q))):int(round((b - s.X0) / q))] = 1; own[k] += [(x, z) for x in np.arange(a + .16, b, .55) for z in np.arange(c + .16, e, .55)]
        V = {k: {k} for k in own}; K = list(own)
        for i, k in enumerate(K):
            A = np.array(own[k][::2])
            for m in K[i + 1:]:
                B = np.array(own[m][::2]); a = np.repeat(A, len(B), 0); b = np.tile(B, (len(A), 1))
                if len(a) > 900: t = np.linspace(0, len(a) - 1, 900).astype(int); a, b = a[t], b[t]
                t = np.linspace(0, 1, int(np.abs(b - a).max() / q) + 2)[None, :, None]; p = a[:, None] + (b - a)[:, None] * t; ix = ((p[..., 0] - s.X0) / q).astype(int).clip(0, g.shape[1] - 1); iz = ((p[..., 1] - s.Z0) / q).astype(int).clip(0, g.shape[0] - 1)
                if g[iz, ix].all(1).any(): V[k].add(m); V[m].add(k)
        return V
    def fit(s, d, R):          # what the map on the wall shows: x, z of its corner and how many metres across
        L = [r[:4] for r in R] + [(b[0], b[2], b[1], b[3]) for b in (s.box(r) for r in s.ROOMS if r['deck'] == d)] + [(t['at'][0] - SW, t['at'][0] + SW, t['at'][1] - SD, t['at'][1] + SD) for t in s.TW]
        if not R: return [0, 0, 1]
        a, b, c, e = min(q[0] for q in L), max(q[1] for q in L), min(q[2] for q in L), max(q[3] for q in L); w = max(b - a + 3, 960 * (e - c + 3) / 445); return [round((a + b - w) / 2, 2), round((c + e - w * 445 / 960) / 2, 2), round(w, 2)]
    def main(s):
        good = s.check()
        if len(sys.argv) > 1: s.draw(sys.argv[1])
        out = dict(pre='deck' + s.SET[1:] + '_', stairs='stairs' + s.SET, low=s.low, bridge=s.bridge, reactor=s.reactor, cell=C, x0=s.X0, z0=s.Z0, w=s.W, shift=s.shift, floor2=s.floor2, high=H, names=s.NAMES, rooms=[dict(r, name=s.KOR[r['slug']]) for r in s.ROOMS], tower=s.TW, crawl=[], decks=[])
        for d in range(5): R = s.rects(d) if s.NAMES[d] else []; V = s.sees(d, R) if R else {}; out['decks'].append(dict(map=s.fit(d, R), y=(2 - d) * H, half=s.HW, rects=[[*r[:4], *r[4]] for r in R], sees={'%d,%d' % k: [list(m) for m in sorted(v)] for k, v in V.items()}))
        json.dump(out, open(HERE + '/deck_plan%s.json' % s.SET, 'w', encoding='utf8'), ensure_ascii=False); print('written' if good else 'WRITTEN WITH FAULTS')
