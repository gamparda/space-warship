"""The inside of the 180 m destroyer: two decks along one narrow passage each, twelve rooms of the big ship at their true size, and a bridge, a reactor room and stairs of its own.
python plan_dd.py [OUT.png]   checks it against the hull, writes deck_plan_dd.json. Same axes as deck_plan.py (x to the bow, z to starboard, cells of 6 m, passage along z = 0).
Rooms stand right beside the passage: the door is GAP outside its wall, not at the edge of a cell."""
import json, math, os, sys
import numpy as np
from deck_plan import C, X0, Z0, KOR as KOR0, turn, sees, HERE
F = json.load(open(HERE + '/room_facts.json', encoding='utf8')); F.update(json.load(open(HERE + '/room_facts_dd.json', encoding='utf8')))
KOR = dict(KOR0, bridge_dd='함교', reactor_dd='원자로실'); HW, GAP, ROW = 1.0, .65, 5; H = 5.; SHIFT = 0.          # SHIFT: x of the hull less x here
NAMES = ['', '', '2층 지휘 · 생활', '1층 전투 · 기관', '']; DECKS = (2, 3)
RUN = {2: (11, 19), 3: (11, 22)}                          # first and last cell of the passage
# what stands along it, from aft to bow: port (-z, doors look 'u'), then starboard; None: what is left over is shared out here
SIDE = {(2, 'u'): ['stairs_aft', 'medbay', 'comms', 'armory'], (2, 'd'): ['crew1', 'wc5', 'ready', 'stairs_fwd'],
        (3, 'u'): ['stairs_aft', 'engine_ctl', 'torpedoes', 'mess'], (3, 'd'): ['switchgear', 'magazine', 'stairs_fwd', 'galley']}
END = {2: (('l', 'reactor_dd'), ('r', 'bridge_dd'))}; YAW = dict(d=0, r=90, u=180, l=270); WALL = .30
mid = lambda x: X0 + (x + .5) * C; cell = lambda x: int((x - X0) // C)
STAIR = {'stairs_aft': -49.7, 'stairs_fwd': -5.0}; SW = 2.62          # both decks have them at the same place
def width(s, side):                                        # how far a room reaches aft and to the bow of its door
    if s in STAIR: return SW, SW
    f = F[s]['floors']; a, b = min(q[0] for q in f), max(q[1] for q in f); return (-a, b) if side == 'd' else (b, -a)          # turned by 180 degrees the room is the other way round
ROOMS = []; TOWERS = {}; bad = []
def room(s, d, side, px, pz):
    yaw = YAW[side]; q = F[s]; f = q['floors']; P = [turn(yaw, x, z) for a in f for x in a[:2] for z in a[2:4]]; r = [px + min(p[0] for p in P), pz + min(p[1] for p in P), px + max(p[0] for p in P), pz + max(p[1] for p in P)]
    ROOMS.append(dict(slug=s, deck=d, yaw=yaw, at=[round(px, 3), round(pz, 3)], door=[round(px, 3), round(pz, 3)], cell=[min(max(cell(px), RUN[d][0]), RUN[d][1]), ROW], side=side, dw=q['dw'], rect=[round((r[0] - X0) / C, 4), round((r[1] - Z0) / C, 4), round((r[2] - X0) / C, 4), round((r[3] - Z0) / C, 4)]))
for (d, side), L in SIDE.items():
    lo, hi = mid(RUN[d][0]) - 2.2, mid(RUN[d][1]) + 2.6; z = (HW + GAP) * (1 if side == 'd' else -1); k = [i for i, s in enumerate(L) if s in STAIR]
    if not k: k = []
    marks = [(-1, lo)] + [(i, STAIR[L[i]]) for i in k] + [(len(L), hi)]
    for (i, x0), (j, x1) in zip(marks, marks[1:]):
        a = x0 + (SW + WALL if i >= 0 else 0); b = x1 - (SW + WALL if j < len(L) else 0); W = [width(s, side) for s in L[i + 1:j]]; free = b - a - sum(map(sum, W)); gap = max(0., free) / (len(W) + 1) if W else 0
        if d == 3 and j == len(L): gap = min(gap, .8)      # the bow is narrow: close up towards the middle
        if W and free < WALL * (len(W) - 1) - 1e-6: bad.append((d, side, L[i + 1:j], round(free, 2)))
        if W and (free / (len(W) + 1)) < WALL: gap = 0; w_ = free / max(1, len(W) - 1)
        else: w_ = gap
        x = a + gap
        for s, (l, r) in zip(L[i + 1:j], W): room(s, d, side, x + l, z); x += l + r + w_
    for i in k: TOWERS.setdefault(L[i], (STAIR[L[i]], z, side))
for d, E in END.items():
    for side, s in E: x = mid(RUN[d][0 if side == 'l' else 1]); room(s, d, side, x + (HW + GAP) * (1 if side == 'r' else -1), 0.)
TOWER = {}; TW = [dict(name=n, kind='stairs', cell=[cell(x), ROW], at=[x, z], yaw=YAW[side], side=side) for n, (x, z, side) in TOWERS.items()]
def rects(d):
    if d not in RUN: return []
    L = []
    for c in range(RUN[d][0], RUN[d][1] + 1): m = mid(c); L.append((m - 3 if c > RUN[d][0] else m - HW, m + 3 if c < RUN[d][1] else m + HW, -HW, HW, (c, ROW)))
    for r in [*[dict(p=r['door'], side=r['side'], dw=r['dw'], c=r['cell'][0]) for r in ROOMS if r['deck'] == d], *[dict(p=t['at'], side=t['side'], dw=1.2, c=t['cell'][0]) for t in TW]]:
        (x, z), a, q = r['p'], r['dw'] / 2 + .30, (r['c'], ROW)
        if r['side'] == 'd': L.append((x - a, x + a, HW, z - .5, q))
        if r['side'] == 'u': L.append((x - a, x + a, z + .5, -HW, q))
        if r['side'] == 'r': L.append((mid(RUN[d][1]) + HW, x - .5, -a, a, q))
        if r['side'] == 'l': L.append((x + .5, mid(RUN[d][0]) - HW, -a, a, q))
    return [tuple(round(v, 3) for v in r[:4]) + (r[4],) for r in L]
def check():
    h = json.load(open(HERE + '/../game/godot/title_destroyer.json', encoding='utf8')); n = h['n']; S = h['cell']; V = np.array(list(h['cells'])).reshape(n) != 'a'; out = []
    for r in ROOMS:
        q = F[r['slug']]; y0 = (2 - r['deck']) * H; x0, z0, x1, z1 = [v * C + o for v, o in zip(r['rect'], (X0, Z0, X0, Z0))]; hi = min(q['hi'][1], 4.4); m = t = 0
        for x in np.arange(x0 + .5, x1, 1.):
            for z in np.arange(z0 + .5, z1, 1.):
                for y in (y0 + .2, y0 + hi - .2):
                    i, j, k = int((x + SHIFT) / S + n[0] / 2), int(z / S + n[1] / 2), int(y / S + n[2] / 2); t += 1; m += not V[i, j, k]
        if m: out.append((r['slug'], '%.0f%%' % (100 * m / t)))
    over = []
    B = [(r['slug'], r['deck'], [r['rect'][0] * C + X0, r['rect'][1] * C + Z0, r['rect'][2] * C + X0, r['rect'][3] * C + Z0]) for r in ROOMS] + [(t['name'], d, [t['at'][0] - SW, min(t['at'][1], t['at'][1] + 5.6 * (1 if t['side'] == 'd' else -1)), t['at'][0] + SW, max(t['at'][1], t['at'][1] + 5.6 * (1 if t['side'] == 'd' else -1))]) for t in TW for d in DECKS]
    for i, (a, d, p) in enumerate(B):
        for b, e, q in B[i + 1:]:
            if d == e and min(p[2], q[2]) - max(p[0], q[0]) > .01 and min(p[3], q[3]) - max(p[1], q[1]) > .01: over.append((a, b))
    print('rooms', len(ROOMS), 'too long', bad, 'overlap', over, 'outside the hull', out); [print(' ', r['deck'], r['slug'], 'door', r['door'], 'cell', r['cell'][0], 'x %.1f..%.1f' % (r['rect'][0] * C + X0, r['rect'][2] * C + X0)) for r in ROOMS]; return not (bad or over)
def draw(out):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle
    plt.rcParams['font.family'] = 'Malgun Gothic'; h = json.load(open(HERE + '/../game/godot/title_destroyer.json', encoding='utf8')); n = h['n']; S = h['cell']; V = np.array(list(h['cells'])).reshape(n) != 'a'
    fig, ax = plt.subplots(2, 1, figsize=(17, 11), facecolor='#0b0f14'); fig.subplots_adjust(.01, .01, .99, .95, 0, .1)
    for a, d in zip(ax, DECKS):
        a.set_facecolor('#0b0f14'); a.set_xlim(-94, 92); a.set_ylim(30, -30); a.set_aspect('equal'); a.axis('off'); a.set_title(NAMES[d], color='#dfe8ee', fontsize=18, loc='left'); k = int(((2 - d) * H + 1.3) / S + n[2] / 2)
        a.imshow(np.where(V[:, :, k].T[..., None], (28, 36, 44), (11, 15, 20)).astype(np.uint8), extent=(-n[0] * S / 2 - SHIFT, n[0] * S / 2 - SHIFT, n[1] * S / 2, -n[1] * S / 2))
        for p, q, r, s, _ in rects(d): a.add_patch(Rectangle((p, r), q - p, s - r, color='#5d7585', lw=0))
        for r in ROOMS:
            if r['deck'] != d: continue
            x0, y0, x1, y1 = [v * C + o for v, o in zip(r['rect'], (X0, Z0, X0, Z0))]; a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, color='#1f7fa8' if 'bridge' in r['slug'] else '#8a4a1c' if 'reactor' in r['slug'] else '#28606b' if d == 2 else '#6b5a28', lw=0)); a.text((x0 + x1) / 2, (y0 + y1) / 2, KOR[r['slug']].replace(' ', '\n') if x1 - x0 < 12 else KOR[r['slug']], color='w', ha='center', va='center', fontsize=11); a.plot(*r['door'], 's', color='#ffb060', ms=6)
        for t in TW: s = 1 if t['side'] == 'd' else -1; a.add_patch(Rectangle((t['at'][0] - SW, min(t['at'][1], t['at'][1] + 5.6 * s)), 2 * SW, 5.6, color='#2f7a55')); a.text(t['at'][0], t['at'][1] + 2.8 * s, '계단', color='w', ha='center', va='center', fontsize=10)
    fig.savefig(out, dpi=70, facecolor=fig.get_facecolor())
if __name__ == '__main__':
    good = check()
    if len(sys.argv) > 1: draw(sys.argv[1])
    out = dict(pre='deckd', stairs='stairs_dd', low=3, bridge='bridge_dd', reactor='reactor_dd', cell=C, x0=X0, z0=Z0, high=H, names=NAMES, rooms=[dict(r, name=KOR[r['slug']]) for r in ROOMS], tower=TW, crawl=[], decks=[])
    for d in range(5): R = rects(d); V = sees(d, R) if R else {}; out['decks'].append(dict(y=(2 - d) * H, half=HW, rects=[[*r[:4], *r[4]] for r in R], sees={'%d,%d' % k: [list(m) for m in sorted(v)] for k, v in V.items()}))
    json.dump(out, open(HERE + '/deck_plan_dd.json', 'w', encoding='utf8'), ensure_ascii=False); print('written' if good else 'WRITTEN WITH FAULTS')
