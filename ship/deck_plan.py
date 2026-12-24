"""The five decks as they are built: every room at its true size with its one entrance, and the passages between them.
python deck_plan.py [OUT.png]   checks everything, writes deck_plan.json (for room_deck.py and the game).
One character = 6 x 6 m, 24 x 11; bow to the right, port at the top. '.' passage, '#' hull, 'R' reactor hall, '@' bridge, 'S' stairs, 'T' lift, other letters rooms (deck_rooms.py)."""
import collections, heapq, json, math, os, sys
from deck_rooms import ROOM
HERE = os.path.dirname(os.path.abspath(__file__)); C = 6.; X0 = -120.; Z0 = -33.; H = 5.; W, N = 24, 11
NAMES = ['5층 관측 · 포술', '4층 생활', '3층 지휘 · 동력', '2층 작업 · 탄약', '1층 용골 · 격납']
KOR = dict(turret='포탑 하부실', radar='레이더 조작실', sensors='센서 정비실', dome='관측 돔', shell_lift='탄약 승강기실', memorial='추모실', astronomy='천문실', lasers='요격 레이저실', wc5='화장실',
    greenhouse='온실', pantry='식품 창고', galley='주방', mess='식당', lounge='휴게실', gym='체육관', laundry='샤워 · 세탁실', crew1='승무원 침실 1', crew2='승무원 침실 2', captain='함장실', archive='기록 보관실', officers='장교 침실', wc_women='여자 화장실', wc_men='남자 화장실',
    aux_reactor='보조 원자로실', switchgear='배전반실', reactor_ctl='원자로 제어실', medbay='의무실', briefing='작전 회의실', engine_ctl='엔진 제어실', pumps='냉각 펌프실', servers='서버실', ready='함장 대기실', comms='통신실', armory='무기고', radiator='방열판 구동실', capacitors='축전기실', decon='제염실', surgery='수술실', wc='화장실', navcomp='항법 계산실',
    cargo='화물실', stores='부품 창고', workshop='공작실', nano='나노 재건실', missiles='미사일 장전실', water='물 탱크실', oxygen='산소 발생실', magazine='탄약고', brig='구금실', waste='폐기물 처리실', lab='시험실', torpedoes='어뢰 정비실', wc2='화장실',
    hangar='격납고', suits='우주복실', airlock='에어록', warpfield='왜곡장 발생실', warpcoil='워프 코일실', blackbox='블랙박스실', coolant='냉각수 탱크실', flywheel='관성 저장고', pods='탈출 포드실', decoys='허상 투사실', wc1='화장실', bridge='함교', reactor='원자로실', stairs='계단', lift='승강기')
MAPS = ["""
###AAAA#######CCC##DDDD#
###AAAA.BBBBB#CCC##DDDD#
###................DDDD#
###.#FF#RRRRRR#GGG.....#
###.#FF#RRRRRR#GGG.II###
##......RRRRRR........##
##.EEE.#RRRRRR.###HHHH##
##.EEE.#RRRRRR.###HHHH##
##.............#########
########################
########################""", """
##AAAA#BBB#CCC#DDDD#####
##AAAA#BBB#CCC#DDDD.EEE#
##..................EEE#
FFF.GGG#RRRRRR#HHH.#####
FFF.GGG#RRRRRR#HHH.#####
FFF.GGG.RRRRRR.....#####
#.......RRRRRR.III.#JJJ#
KKKK.###RRRRRR.III..JJJ#
KKKK...............#JJJ#
#######LLLL#MM#NN#######
#######LLLL#############""", """
AAA.BBB.......DDD#EEE###
AAA.BBB.#CCCC.DDD#EEE###
AAA.....#CCCC........###
FFF.GG.#RRRRRR###.######
FFF.GG.#RRRRRR#HH.II@@@@
###.GG..RRRRRR......@@@@
LLL.GG.#RRRRRR#JJJ.K@@@@
LLL.....RRRRRR.....PP###
LLL.MMM.#NNNN#OOO.QQQQ##
###.MMM.#NNNN#OOO.QQQQ##
#######..............###""", """
AAAA#BBB#CCCC#DDDD######
AAAA#BBB#CCCC#DDDD##EEE#
AAAA.............##.EEE#
....GGG#RRRRRR##....EEE#
FFF.GGG#RRRRRR#HHHH...##
FFF.....RRRRRR.HHHH.II##
FFF.JJJ#RRRRRR......II##
###.JJJ#RRRRRR.KKK#.II##
###............KKK#....#
#######MMM########LLLL##
##################LLLL##""", """
#AAAAAA######CCC#DDD####
#AAAAAA.BBBB#CCC.DDD####
#AAAAAA..........DDD####
........RRRRRR##.......#
GGG.HHH#RRRRRR#EEEE.FFF#
GGG.HHH.RRRRRR.EEEE.FFF#
GGG.....RRRRRR.........#
###.JJJJRRRRRR.KKK.III##
###.JJJJ######.....III##
###............#########
########################"""]
TOWER = {(7, 3): ('S', 'stairs_aft'), (14, 3): ('S', 'stairs_fwd'), (7, 4): ('T', 'lift_aft'), (14, 4): ('T', 'lift_fwd')}          # stairs open to row 2 (port), lifts to row 5
YAW = {'d': 0, 'r': 90, 'u': 180, 'l': 270}                # the room lies on this side of its door
F = json.load(open(HERE + '/room_facts.json', encoding='utf8'))
GRID = [[list(r) for r in m.strip().split('\n')] for m in MAPS]
for d, g in enumerate(GRID):
    assert len(g) == N and all(len(r) == W for r in g), (d, [len(r) for r in g])
    for (x, y), (c, _) in TOWER.items(): assert g[y][x] in '#.', ('tower', d, x, y, g[y][x]); g[y][x] = c
mid = lambda x, y: (X0 + (x + .5) * C, Z0 + (y + .5) * C)
at = lambda d, x, y: GRID[d][y][x] if 0 <= x < W and 0 <= y < N else '#'
def turn(yaw, x, z): c, s = round(math.cos(math.radians(yaw))), round(math.sin(math.radians(yaw))); return x * c + z * s, -x * s + z * c          # Godot's rotation about y
ROOMS = []; bad = []
for d in range(5):
    for c, slug in ROOM[d].items():
        P = [(x, y) for y in range(N) for x in range(W) if at(d, x, y) == c]; assert P, (d, c)
        x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P) + 1, min(p[1] for p in P), max(p[1] for p in P) + 1; assert len(P) == (x1 - x0) * (y1 - y0), (d, c)
        if slug == 'wc': ROOMS.append(dict(slug=slug, deck=d, yaw=0, at=[0., 0.], door=[-9.442, 2.68], cell=[18, 5], side='d', dw=1.34, rect=[x0, y0, x1, y1])); continue
        A = F[slug]; fl = A['floors']; a, b, z1 = min(f[0] for f in fl), max(f[1] for f in fl), max(f[3] for f in fl); wx = [X0 + x0 * C, X0 + x1 * C, Z0 + y0 * C, Z0 + y1 * C]; best = None
        for side, yaw in YAW.items():
            along = (x1 - x0 if side in 'du' else y1 - y0) * C; deep = (y1 - y0 if side in 'du' else x1 - x0) * C
            if b - a > along + .1 or z1 > deep + .1: continue
            # local x runs along the wall: +x world for 'd', and turned with it
            for k in range(25):
                slack = max(0., along - (b - a)); off = (k / 24 - .5) * slack * .9; m = (a + b) / 2          # where the entrance falls when the room sits so in its place
                cx, cz = (wx[0] + wx[1]) / 2, (wx[2] + wx[3]) / 2; dx, dz = turn(yaw, -m + off, -deep / 2); px, pz = cx + dx, cz + dz
                ox, oz = turn(yaw, 0, -1.5); q = (int((px + ox - X0) // C), int((pz + oz - Z0) // C))
                if at(d, *q) != '.': continue
                mx, mz = mid(*q); u = (px - mx) if side in 'du' else (pz - mz); nx = (q[0] + (1 if u > 0 else -1), q[1]) if side in 'du' else (q[0], q[1] + (1 if u > 0 else -1)); on = at(d, *nx) == '.'; sc = abs(off) * .3 + (0 if on else max(0, abs(u) - 1.6) * 5 + (abs(u) > 2.1) * 50)          # with passage on that side too it may stand anywhere
                if best is None or sc < best[0]: best = (sc, side, yaw, px, pz, q)
        if best is None or best[0] > 50: bad.append((d, slug, best)); continue
        _, side, yaw, px, pz, q = best; ROOMS.append(dict(slug=slug, deck=d, yaw=yaw, at=[round(px, 3), round(pz, 3)], door=[round(px, 3), round(pz, 3)], cell=list(q), side=side, dw=A['dw'], rect=[x0, y0, x1, y1]))
# ------------------------------------------------------------------ who joins whom
E = collections.defaultdict(dict)
def join(a, b, l): E[a][b] = min(l, E[a].get(b, 1e9)); E[b][a] = E[a][b]
SHUT = {(4, 7, 3), (3, 7, 3), (3, 14, 3)}
def linked(d, x, y, X, Y): return at(d, x, y) == '.' and at(d, X, Y) == '.'
CELLS = [(d, x, y) for d in range(5) for y in range(N) for x in range(W) if at(d, x, y) == '.']
for d, x, y in CELLS:
    for X, Y in ((x + 1, y), (x, y + 1)):
        if linked(d, x, y, X, Y): join((d, x, y), (d, X, Y), C)
for r in ROOMS: join((r['deck'], *r['cell']), r['slug'], C)
for d in range(5):
    for (x, y), (c, n) in TOWER.items():
        q = (x, 2) if c == 'S' else (x, 5); assert at(d, *q) == '.', ('no way to', n, d); join((d, *q), (n, d), 4.); d and join((n, d), (n, d - 1), 9. if c == 'S' else 6.)
join((2, 19, 5), 'bridge', C); join((2, 14, 5), 'reactor', C); join((2, 7, 5), 'reactor', C)
CRAWL = [('servers', 'magazine'), ('captain', 'armory'), ('greenhouse', 'aux_reactor'), ('stores', 'switchgear'), ('shell_lift', 'laundry'), ('torpedoes', 'warpfield'), ('radar', 'mess'), ('capacitors', 'waste')]
for a, b in CRAWL: join(a, b, 24.)
def dist(a, cut=(), crawl=True):
    D = {a: 0.}; Q = [(0., str(a), a)]
    while Q:
        l, _, n = heapq.heappop(Q)
        if l > D[n]: continue
        for m, w in E[n].items():
            if m not in cut and l + w < D.get(m, 1e9): D[m] = l + w; heapq.heappush(Q, (l + w, str(m), m))
    return D
# ------------------------------------------------------------------ the floor of the passages, as rectangles; what can be seen from where
WIDE = [1.35, 1.5, 1.6, 1.5, 1.3]                          # half the width, by deck
WASH = {(2, 18, 6), (2, 18, 7)}
def rects(d):
    """[(x0, x1, z0, z1, cell)]"""
    L = []; w = WIDE[d]
    for q in [c for c in CELLS if c[0] == d and c not in WASH]:          # the way past the wash room of deck 3 belongs to that room
        _, x, y = q; mx, mz = mid(x, y); hw = 1.62 if d == 2 and y == 5 else w; e = [mx - hw, mx + hw, mz - hw, mz + hw]; al = [mx - hw, mx + hw, mz - hw, mz + hw]
        open_ = {k: linked(d, x, y, x + a, y + b) and (d, x + a, y + b) not in WASH for k, a, b in (('l', -1, 0), ('r', 1, 0), ('u', 0, -1), ('d', 0, 1))}
        doors = [(r['side'], r['door'], r['dw'], r['slug']) for r in ROOMS if r['deck'] == d and tuple(r['cell']) == (x, y)]
        if (d, x, y) == (2, 17, 7): doors.append(('r', (-10.5, 12.), 1.0, 'wc'))
        for (tx, ty), (c, n) in TOWER.items():
            if (x, y) == ((tx, 2) if c == 'S' else (tx, 5)): doors.append(('d' if c == 'S' else 'u', (mx, mz + (C / 2 if c == 'S' else -C / 2)), 1.2, n))
        if d == 2 and (x, y) == (19, 5): open_['r'] = 1
        if d == 2 and (x, y) in ((14, 5),): open_['l'] = 1
        if d == 2 and (x, y) == (7, 5): open_['r'] = 1
        for s, p, dw, slug in doors:                       # the strip reaches as far as the door needs
            u = p[0] if s in 'du' else p[1]; k = 0 if s in 'du' else 2; al[k] = min(al[k], u - dw / 2 - .45); al[k + 1] = max(al[k + 1], u + dw / 2 + .45)
        sx = any(s in 'du' for s, *_ in doors); sz = any(s in 'lr' for s, *_ in doors)
        L.append((mx - 3 if open_['l'] else (min(e[0], al[0]) if sx else e[0]), mx + 3 if open_['r'] else (max(e[1], al[1]) if sx else e[1]), mz - hw, mz + hw, (x, y)))
        if open_['u'] or open_['d'] or sz: L.append((mx - hw, mx + hw, mz - 3 if open_['u'] else min(e[2], al[2]) if sz else e[2], mz + 3 if open_['d'] else max(e[3], al[3]) if sz else e[3], (x, y)))
        for s, p, dw, slug in doors:                       # the recess in front of the door
            a = dw / 2 + .34
            if s == 'd': L.append((p[0] - a, p[0] + a, mz + hw, p[1] - .5, (x, y)))
            if s == 'u': L.append((p[0] - a, p[0] + a, p[1] + .5, mz - hw, (x, y)))
            if s == 'r': L.append((mx + hw, p[0] - .5, p[1] - a, p[1] + a, (x, y)))
            if s == 'l': L.append((p[0] + .5, mx - hw, p[1] - a, p[1] + a, (x, y)))
    if d == 2:
        L = [(a, b if b < -.5 else -1.9, c, e, q) if q == (19, 5) else (a if q != (14, 5) or a > -35.9 else -38.1, b, c, e, q) for a, b, c, e, q in L]; L = [(a, b if q != (7, 5) or b < -72.1 else -69.9, c, e, q) for a, b, c, e, q in L]
    return [tuple(round(v, 3) for v in r[:4]) + (r[4],) for r in L]
def sees(d, R):
    """cell -> cells of which some floor is in line with some floor of it"""
    import numpy as np
    q = .3; g = np.zeros((int(66 / q), int(150 / q)), bool)
    for a, b, c, e, _ in R: g[max(0, int(round((c - Z0) / q))):int(round((e - Z0) / q)), max(0, int(round((a - X0) / q))):int(round((b - X0) / q))] = 1
    own = collections.defaultdict(list)
    for a, b, c, e, k in R:
        for x in np.arange(a + .16, b, .55):
            for z in np.arange(c + .16, e, .55): own[k].append((x, z))
    V = {k: {k} for k in own}; keys = list(own)
    for i, k in enumerate(keys):
        A = np.array(own[k][::2])
        for m in keys[i + 1:]:
            if m in V[k]: continue
            B = np.array(own[m][::2]); a = np.repeat(A, len(B), 0); b = np.tile(B, (len(A), 1))
            if len(a) > 900: s = np.linspace(0, len(a) - 1, 900).astype(int); a, b = a[s], b[s]
            n = int(np.abs(b - a).max() / q) + 2; t = np.linspace(0, 1, n)[None, :, None]; p = a[:, None] + (b - a)[:, None] * t; ix = ((p[..., 0] - X0) / q).astype(int).clip(0, g.shape[1] - 1); iz = ((p[..., 1] - Z0) / q).astype(int).clip(0, g.shape[0] - 1)
            if g[iz, ix].all(1).any(): V[k].add(m); V[m].add(k)
    return V
def check():
    D = dist('bridge'); miss = [r['slug'] for r in ROOMS if r['slug'] not in D]; far = max((v, str(k)) for k, v in D.items()); way = D['reactor']; main = {(2, x, 5) for x in range(14, 18)}; b2 = dist('bridge', main)
    ways = [(dist('bridge', main | {c}).get('reactor', 1e9), c) for c in CELLS if c not in main and c not in ((2, 19, 5), (2, 18, 5), (2, 7, 5))]; worst = max(ways)
    cut = {}          # the two cells before the bridge and the one behind the reactor are never to fall in
    for c in CELLS:
        lost = [r['slug'] for r in ROOMS if r['slug'] not in dist('bridge', {c}) and tuple([r['deck'], *r['cell']]) != c]
        if lost: cut[c] = len(lost) if len(lost) > 6 else lost
    wcs = [r['slug'] for r in ROOMS if r['slug'].startswith('wc')]; DW = [dist(w) for w in wcs]
    print('rooms', len(ROOMS), 'misfits', bad, 'unreached', miss); print('passages %d m, junctions %d, loops %d' % (6 * len(CELLS), sum(1 for c in CELLS if len([m for m in E[c] if isinstance(m, tuple) and len(m) == 3]) > 2), sum(len(v) for v in E.values()) // 2 - len(E) + 1))
    print('bridge-reactor %.0f m, main way shut %.0f m, one more shut at worst %.0f m at %s; farthest %s' % (way, b2.get('reactor', 1e9), *worst, far)); print('toilet from the bridge %.0f m, from anywhere at most %.0f m' % (min(D[w] for w in wcs), max(min(q[n] for q in DW) for n in D))); print('a single block cuts off:', cut)
def draw(out):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle
    plt.rcParams['font.family'] = 'Malgun Gothic'; fig, ax = plt.subplots(5, 1, figsize=(15, 34), facecolor='#0b0f14'); fig.subplots_adjust(.01, .005, .99, .985, 0, .06); COL = ['#28506b', '#3c5a3a', '#6b4a28', '#5a3a4e', '#3a4468']
    for d in range(5):
        a = ax[d]; a.set_facecolor('#0b0f14'); a.set_xlim(X0 - 1, X0 + W * C + 1); a.set_ylim(Z0 + N * C + 1, Z0 - 1); a.set_aspect('equal'); a.axis('off'); a.set_title(NAMES[d], color='#dfe8ee', fontsize=17, loc='left')
        for p, q, r, s, _ in rects(d): a.add_patch(Rectangle((p, r), q - p, s - r, color='#5d7585', lw=0))
        a.add_patch(Rectangle((-68, -14), 28, 28, color='#8a4a1c')); a.text(-54, 0, '원자로실', color='w', ha='center', va='center', fontsize=13)
        if d == 2: a.add_patch(Rectangle((-1.9, -8.5), 20.6, 17, color='#1f7fa8')); a.text(8, 0, '함교', color='w', ha='center', va='center', fontsize=13)
        for r in ROOMS:
            if r['deck'] != d: continue
            for f in F[r['slug']]['floors']:
                if (f[1] - f[0]) * (f[3] - f[2]) < 3: continue
                p, q = turn(r['yaw'], f[0], f[2]), turn(r['yaw'], f[1], f[3]); x0, x1 = sorted((p[0], q[0])); z0, z1 = sorted((p[1], q[1])); a.add_patch(Rectangle((x0 + r['at'][0], z0 + r['at'][1]), x1 - x0, z1 - z0, color=COL[d], lw=0))
            x0, y0, x1, y1 = r['rect']; a.text(X0 + (x0 + x1) / 2 * C, Z0 + (y0 + y1) / 2 * C, KOR[r['slug']].replace(' ', '\n') if x1 - x0 < 3 else KOR[r['slug']], color='w', ha='center', va='center', fontsize=11); a.plot(*r['door'], 's', color='#ffb060', ms=7)
        for (x, y), (c, n) in TOWER.items(): m = mid(x, y); a.add_patch(Rectangle((m[0] - 2.7, m[1] - 2.7), 5.4, 5.4, color='#2f7a55' if c == 'S' else '#2b6f9c')); a.text(*m, '계단' if c == 'S' else '승강기', color='w', ha='center', va='center', fontsize=9)
    fig.savefig(out, dpi=70, facecolor=fig.get_facecolor())
if __name__ == '__main__':
    check()
    if len(sys.argv) > 1: draw(sys.argv[1])
    out = dict(cell=C, x0=X0, z0=Z0, high=H, names=NAMES, rooms=[dict(r, name=KOR[r['slug']]) for r in ROOMS], tower=[dict(cell=k, kind='stairs' if v[0] == 'S' else 'lift', name=v[1]) for k, v in TOWER.items()], decks=[])
    from concurrent.futures import ProcessPoolExecutor
    RR = [rects(d) for d in range(5)]
    with ProcessPoolExecutor(5) as ex: VV = list(ex.map(sees, range(5), RR))
    for d, (R, V) in enumerate(zip(RR, VV)): out['decks'].append(dict(y=(2 - d) * H, half=WIDE[d], rects=[[*r[:4], *r[4]] for r in R], sees={'%d,%d' % k: [list(m) for m in sorted(v)] for k, v in V.items()})); print(NAMES[d], 'cells', len(V), 'seen from one: %.1f, most %d' % (sum(map(len, V.values())) / len(V), max(map(len, V.values()))))
    json.dump(out, open(HERE + '/deck_plan.json', 'w', encoding='utf8'), ensure_ascii=False)
