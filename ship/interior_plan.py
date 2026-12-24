"""Deck plans of the ship's inside: draws them and proves that nobody can be shut in.   python interior_plan.py OUT.png [OUT.json]
One character = 6 x 6 m. Bow to the right. '.' passage, '#' solid hull, 'R' reactor hall (through all decks), '@' bridge, other letters rooms."""
import collections, heapq, json, random, sys
C = 6.; X0 = -20; H = 5.
DECKS = [
 ('5층 관측·포술', 2, """
########################
###AAAA.BBBBB..CCC.DDDD#
###AAAA#RRRRRR.CCC.DDDD#
#......#RRRRRR.....DDDD#
#EEE.FF.RRRRRR.GGG.II###
#EEE.FF#RRRRRR.GGG.HHHH#
#......#RRRRRR.....HHHH#
######...........#######
########################""", '포탑_하부실 레이더_조작실 센서_정비실 관측_돔 탄약_승강기실 추모실 천문실 요격_레이저실 화장실_5층'),
 ('4층 생활', 1, """
##AAAA.BBB.CCC.DDDD.EE##
##AAAA.BBB.CCC.DDDD.EE##
.......#RRRRRR......EE##
FFF.GGG#RRRRRR.HHH.#####
FFF.GGG.RRRRRR.HHH.#####
FFF.GGG#RRRRRR.III.#####
.......#RRRRRR.III..JJJ#
##KKKK.LLLL......##.JJJ#
##KKKK.LLLL#MMNN####JJJ#""", '온실 식품_창고 주방 식당 휴게실 체육관 샤워·세탁실 승무원_침실_1 승무원_침실_2 함장실 기록_보관실 장교_침실 여자_화장실 남자_화장실'),
 ('3층 지휘·동력', 0, """
AAA.BBB##CCCC.DDD.EEEE##
AAA.BBB..CCCC.DDD.EEEE##
AAA....#RRRRRR....######
FFFF.GG#RRRRRR#HH#II@@@@
FFFF.GG.RRRRRR......@@@@
####.GG#RRRRRR#JJJ.K@@@@
LLL....#RRRRRR.....PP###
LLL.MMM..NNNN.OOO.QQQQ##
LLL.MMM##NNNN.OOO.QQQQ##""", '보조_원자로실 배전반실 원자로_제어실 의무실 작전_회의실 엔진_제어실 냉각_펌프실 서버실 함장_대기실 통신실 무기고 방열판_구동실 축전기실 제염실 수술실 화장실_3층 항법_계산실'),
 ('2층 작업·탄약', -1, """
AAAA.BBB.CCCC.DDDD.EEE##
AAAA.BBB.CCCC.DDDD.EEE##
AAAA...#RRRRRR.....EEE##
FFF.GGG#RRRRRR.HHHH.II##
FFF.GGG.RRRRRR.HHHH.II##
FFF....#RRRRRR......II##
###.JJJ#RRRRRR.KKK.LLLL#
###.JJJ........KKK.LLLL#
########MMM#############""", '화물실 부품_창고 공작실 나노_재건실 미사일_장전실 물_탱크실 산소_발생실 탄약고 구금실 폐기물_처리실 시험실 어뢰_정비실 화장실_2층'),
 ('1층 용골·격납', -2, """
########################
##AAAAAA.BBBB..CCC.DDD##
##AAAAAARRRRRR.CCC.DDD##
##AAAAAARRRRRR.....DDD##
........RRRRRR.EEEE.FF##
GGG.HHH#RRRRRR.EEEE.FF##
GGG.HHH#RRRRRR......FF##
GGG......III.JJJJ.....##
#########III.JJJJ#KKK###""", '격납고 우주복실 에어록 왜곡장_발생실 워프_코일실 블랙박스실 냉각수_탱크실 관성_저장고 탈출_포드실 허상_투사실 화장실_1층')]
# (upper deck index, column, row, kind): one above the other, both ends in a passage. Then crawl ways between rooms: (deck, room, deck, room)
UP = [(0, 1, 6, '계단'), (0, 14, 3, '승강기'), (0, 14, 7, '사다리'), (1, 3, 2, '계단'), (1, 14, 2, '승강기'), (1, 14, 6, '사다리'), (2, 4, 2, '사다리'), (2, 14, 2, '승강기'), (2, 3, 6, '계단'), (3, 3, 4, '계단'), (3, 14, 5, '승강기'), (3, 19, 5, '사다리')]
CRAWL = [(2, 'H', 3, 'H'), (2, 'K', 1, 'J'), (2, 'I', 3, 'H'), (1, 'A', 2, 'A'), (3, 'B', 2, 'B'), (0, 'F', 1, 'G'), (2, 'E', 1, 'E'), (3, 'L', 4, 'D')]
SEAL = {(1, 'J'), (3, 'I'), (4, 'F'), (0, 'I'), (1, 'M'), (1, 'N'), (2, 'P'), (3, 'M'), (4, 'K')}       # one door on purpose
def build(seed):
    rng = random.Random(seed); G = [d[2].strip().split('\n') for d in DECKS]
    for g, d in zip(G, DECKS): assert len(g) == 9 and all(len(r) == 24 for r in g), (d[0], [len(r) for r in g])
    E = collections.defaultdict(dict); doors = []; kinds = {}
    node = lambda d, x, y: None if G[d][y][x] == '#' else (d, x, y) if G[d][y][x] == '.' else ('@',) if G[d][y][x] == '@' else (d, G[d][y][x])
    cells = collections.defaultdict(list)
    for d in range(5):
        for y in range(9):
            for x in range(24):
                n = node(d, x, y)
                if n: cells[n].append((x, y))
    mid = {n: (sum(p[0] for p in c) / len(c), sum(p[1] for p in c) / len(c)) for n, c in cells.items()}
    def join(a, b, l, k): E[a][b] = E[b][a] = l; kinds[a, b] = kinds[b, a] = k
    cand = collections.defaultdict(list)
    for d in range(5):
        for y in range(9):
            for x in range(24):
                a = node(d, x, y)
                if not a: continue
                for X, Y in ((x + 1, y), (x, y + 1)):
                    b = node(d, X, Y) if X < 24 and Y < 9 else None
                    if not b or a == b: continue
                    if len(a) == 3 and len(b) == 3: join(a, b, C, 'way')
                    else: cand[tuple(sorted((a, b), key=str))].append((d, x, y, X, Y))
    rooms = [n for n in cells if len(n) < 3]; have = collections.Counter()
    def door(p, k='door'):
        d, x, y, X, Y = rng.choice(cand[p]); a, b = p; doors.append((d, x, y, X, Y, k)); have[a] += 1; have[b] += 1
        join(a, b, C * (abs(mid[a][0] - mid[b][0]) + abs(mid[a][1] - mid[b][1])), k)
    fixed = lambda p: [q for q in cand[p] if q[2] == 4 and q[4] == 4]
    for p in sorted(cand, key=str):                       # what exists already: bridge and reactor hall open on the middle line
        if ('@',) in p or any(n[-1] == 'R' for n in p if len(n) == 2):
            if ('@',) in p and (2, 'I') in p or ('@',) in p and (2, 'K') in p: door(p); continue          # side ways out of the bridge
            cand[p] = fixed(p)
            if cand[p] and any(len(n) == 3 for n in p): door(p)
    for r in sorted(rooms, key=str):
        if r == ('@',) or r[1] == 'R': continue
        ps = [p for p in sorted(cand, key=str) if r in p and cand[p] and p[1] not in E[p[0]]]; rng.shuffle(ps)
        ps = [p for p in ps if not any(n in SEAL and (have[n] or all(len(m) < 3 for m in p)) for n in p)]          # a room with one door opens on a passage
        ps.sort(key=lambda p: sum(len(n) == 2 for n in p) - 1 if not have[r] else 0)      # the first door leads to a passage if it can
        used = [q[:5] for q in doors]
        for p in ps:
            if have[r] >= (1 if r in SEAL else 2 if len(cells[r]) < 8 else 3): break
            if all(abs(q[1] - e[1]) + abs(q[2] - e[2]) > 2 or q[0] != e[0] for q in used if r in (node(q[0], q[1], q[2]), node(q[0], q[3], q[4])) for e in cand[p][:1]) or have[r] < 1 or rng.random() < .6: door(p)
    for p in sorted(cand, key=str):
        if all(len(n) == 2 and n[1] != 'R' and n not in SEAL for n in p) and p[1] not in E[p[0]]: door(p)
    for d in range(4): join((d, 'R'), (d + 1, 'R'), 12., 'catwalk')
    for d, x, y, k in UP: assert G[d][y][x] == '.' and G[d + 1][y][x] == '.', ('stair', d, x, y); join((d, x, y), (d + 1, x, y), 9., k)
    for a, r, b, q in CRAWL: join((a, r), (b, q), 24., 'crawl')          # slow: counted as twelve metres of crawling
    return G, E, kinds, doors, cells
WC = [(0, 'I'), (1, 'M'), (1, 'N'), (2, 'P'), (3, 'M'), (4, 'K'), (1, 'G')]     # the showers have some too
def wc(P): D = [dist(P[1], w) for w in WC]; return max((min(d.get(n, 1e9) for d in D), n) for n in P[4] if len(n) < 3), D[3]['@',]
def score(P): j = judge(P); return len(j['unreached']), j['worst'] > 1e8, 8 * len({m for _, m in j['trapped'] if len(m) == 2}) + wc(P)[0][0] + j['far'][0], -j['loops']
SEED = 284       # the best of many by score()
def dist(E, a, cut=(), no=()):
    D = {a: 0.}; Q = [(0., str(a), a)]
    while Q:
        l, _, n = heapq.heappop(Q)
        if l > D[n]: continue
        for m, w in E[n].items():
            if m in cut or (n, m) in no or (m, n) in no: continue
            if l + w < D.get(m, 1e9): D[m] = l + w; heapq.heappush(Q, (l + w, str(m), m))
    return D
def judge(P):
    G, E, K, doors, cells = P; b = ('@',); r = (2, 'R'); D = dist(E, b); worst = 0; cutoff = []
    for n in cells:
        if n in (b, r): continue
        d = dist(E, b, (n,)); worst = max(worst, d.get(r, 1e9)); cutoff += [(n, m) for m in cells if m != n and m not in d]
    edges = {frozenset((a, c)) for a in E for c in E[a]}; R2 = [n for n in cells if len(n) == 2 and n[1] != 'R']
    return dict(unreached=[n for n in cells if n not in D], way=D.get(r), worst=worst, trapped=cutoff, loops=len(edges) - len(cells) + 1, rooms=len(R2) + 2, dead=[n for n in R2 if len(E[n]) == 1], far=max((v, k) for k, v in D.items() if len(k) == 2), metres=C * sum(len(n) == 3 for n in cells), doors=len(doors))
if __name__ == '__main__':
    best = build(SEED); J = judge(best); G, E, K, doors, cells = best
    nm = lambda n: '함교' if n == ('@',) else '원자로실' if n[-1] == 'R' else DECKS[n[0]][3].split()[sorted({c for r in G[n[0]] for c in r if c.isalpha() and c != 'R'}).index(n[1])].replace('_', ' ') if len(n) == 2 else '통로'
    for d in range(5): assert len({c for r in G[d] for c in r if c.isalpha() and c != 'R'}) == len(DECKS[d][3].split()), DECKS[d][0]
    print({k: v for k, v in J.items() if k not in ('trapped', 'dead', 'far')})
    main = {(2, x, 4) for x in range(14, 20)}; b, r = ('@',), (2, 'R'); print('straight way blocked: %.0f m; and one more place, worst: %.0f m' % (dist(E, b, main)[r], max(dist(E, b, main | {n}).get(r, 1e9) for n in cells if n not in main and n not in (b, r))))
    print('room to room doors', len({frozenset(e) for e, k in K.items() if k == 'door' and all(len(n) < 3 and n[-1] != 'R' for n in e)}), '| junctions', sum(1 for n in cells if len(n) == 3 and len(E[n]) > 2), '| rooms that can be cut off', sorted({nm(y) for x, y in J['trapped'] if len(y) == 2}))
    print('toilet: %.0f m from the bridge, at most %.0f m from anywhere (%s)' % (wc(best)[1], wc(best)[0][0], nm(wc(best)[0][1])))
    print('trapped if one place is lost:', sorted({(nm(a), nm(b)) for a, b in J['trapped']})); print('one way in:', [nm(n) for n in J['dead']], 'farthest:', nm(J['far'][1]), J['far'][0])
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle
    plt.rcParams['font.family'] = 'Malgun Gothic'; fig, ax = plt.subplots(5, 1, figsize=(15, 29), facecolor='#0b0f14'); fig.subplots_adjust(0.01, .005, .99, .985, 0, .07)
    COL = ['#28506b', '#3c5a3a', '#6b4a28', '#5a3a4e', '#3a4468']
    for d in range(5):
        a = ax[d]; a.set_facecolor('#0b0f14'); a.set_xlim(-.1, 24.1); a.set_ylim(9.1, -.1); a.set_aspect('equal'); a.axis('off'); a.set_title(DECKS[d][0], color='#dfe8ee', fontsize=17, loc='left', pad=5)
        for n, c in cells.items():
            for x, y in c:
                if (len(n) == 3 and n[0] == d) or (len(n) == 2 and n[0] == d) or (n == ('@',) and G[d][y][x] == '@'):
                    a.add_patch(Rectangle((x, y), 1, 1, color='#1d2831' if len(n) == 3 else '#8a4a1c' if n[-1] == 'R' else '#1f7fa8' if n == ('@',) else COL[d], lw=0))
        S = lambda x, y: G[d][y][x] if 0 <= x < 24 and 0 <= y < 9 else '#'
        for y in range(10):
            for x in range(25):
                if x < 24 and S(x, y) != S(x, y - 1): a.plot([x, x + 1], [y, y], color='#c9d6df', lw=1.6)
                if y < 9 and S(x, y) != S(x - 1, y): a.plot([x, x], [y, y + 1], color='#c9d6df', lw=1.6)
        for q in doors:
            if q[0] == d:
                _, x, y, X, Y, k = q
                a.plot([X, X] if X > x else [x + .28, x + .72], [y + .28, y + .72] if X > x else [Y, Y], color='#ffb060', lw=5, solid_capstyle='butt')
        for n, c in cells.items():
            if len(n) == 2 and n[0] == d or n == ('@',) and d == 2:
                xs = [p[0] for p in c]; ys = [p[1] for p in c]; w = max(xs) - min(xs) + 1; t = nm(n); t = t.replace(' ', '\n') if len(t) > w * 2.6 else t
                a.text((min(xs) + max(xs) + 1) / 2, (min(ys) + max(ys) + 1) / 2, t, color='white', ha='center', va='center', fontsize=12.5 if w > 1 else 9)
        for u, x, y, k in UP:
            for q, s in ((u, '▼'), (u + 1, '▲')):
                if q == d: a.text(x + (.3 if s == '▲' else .7), y + .5, s, color={'계단': '#7fe0a0', '승강기': '#7fd0ff', '사다리': '#ffe080'}[k], ha='center', va='center', fontsize=14)
        for p, r, q, s in CRAWL:
            for e, l in ((p, r), (q, s)):
                if e == d: c = cells[e, l]; a.plot(min(p_[0] for p_ in c) + .22, max(p_[1] for p_ in c) + .78, 's', color='#ff70b0', ms=8)
    fig.text(.985, .992, '주황 문   분홍 기어가는 통로   ▲▼ 초록 계단 · 파랑 승강기 · 노랑 사다리   한 칸 6 m, 오른쪽이 뱃머리', color='#aebdc7', ha='right', va='center', fontsize=12); fig.savefig(sys.argv[1], dpi=75, facecolor=fig.get_facecolor())
    if len(sys.argv) > 2: json.dump(dict(cell=C, x0=X0, height=H, decks=[dict(name=x[0], level=x[1], map=G[i], rooms=x[3].split()) for i, x in enumerate(DECKS)], doors=doors, up=UP, crawl=CRAWL), open(sys.argv[2], 'w', encoding='utf8'), ensure_ascii=False)
