"""Far places: black holes, pulsars, nebulae, clusters, galaxies, quasars. Added to the end of galaxy.txt, after the systems near the Sun.
python -X utf8 make_deep.py DSO_BH_PULSARS_DIR MILLIQUAS_1.txt MILLIQUAS_2.txt ../godot/data/galaxy.txt        (can be run again: old far places are replaced)
Where things are: BlackCAT (holes), ATNF (pulsars), OpenNGC (nebulae, clusters, galaxies), Milliquas v8 (quasars). OpenNGC has no distances: those in DSO below are the
commonly quoted ones, rounded. Quasars: distance today from the redshift (flat universe, H0 67.7, matter .31). Masses of quasars are rough values from the literature or, with src 2, made up.
Extra line per place:  D | category | sky | seed | tint r g b | radius of the thing, light years | distance error % | src 0 measured 1 rounded 2 partly invented | arrival distance, m | note
category 1 black hole 2 pulsar 3 nebula 4 cluster 5 galaxy 6 quasar; sky 0 none 1 cloud 2 shell 3 filaments 4 dark cloud 5 spiral 6 elliptical 7 irregular 8 open cluster 9 globular cluster"""
import csv, math, random, re, sys
D, Q1, Q2, OUT = sys.argv[1:5]
LYPC = 3.26156377716743; AU = 1.495978707e11; LYM = 9.4607e15; GR = 6.6743e-11; MS = 1.98841e30; RS = 6.957e8; RE = 6.371e6; ME = 5.9722e24
ob = math.radians(23.439291111); co, so = math.cos(ob), math.sin(ob); ecl = lambda v: (v[0], v[1] * co + v[2] * so, -v[1] * so + v[2] * co)
def radec(ra, de): ra, de = math.radians(ra), math.radians(de); return ecl((math.cos(de) * math.cos(ra), math.cos(de) * math.sin(ra), math.sin(de)))
def hms(a, b): h = [float(x) for x in a.split(':')]; d = [float(x) for x in re.sub('[+-]', '', b).split(':')]; return (h[0] + h[1] / 60 + h[2] / 3600) * 15, (-1 if b.strip()[0] == '-' else 1) * (d[0] + d[1] / 60 + d[2] / 3600)
def rgb(T):
    t = min(40000, max(1000, T)) / 100; r = 255 if t <= 66 else 329.7 * (t - 60)**-.1332; g = 99.47 * math.log(t) - 161.12 if t <= 66 else 288.12 * (t - 60)**-.0755; b = 255 if t >= 66 else 0 if t <= 19 else 138.52 * math.log(t - 10) - 305.04
    return [round((max(0, min(255, c)) / 255)**2.2, 4) for c in (r, g, b)]
g = lambda x: '%.9g' % x; norm = lambda v: tuple(x / math.sqrt(sum(c * c for c in v)) for x in v); cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
lines = [l for l in open(OUT, encoding='utf8').read().split('\n') if l]; cut = next((i for i, l in enumerate(lines) if l.startswith('D|')), None)
if cut is not None: lines = lines[:max(i for i in range(cut) if lines[i].startswith('S|'))]
idx = sum(l.startswith('S|') for l in lines); first = idx; W = lambda *a: lines.append('|'.join(str(x) for x in a)); count = {}; names = {l.split('|')[2] for l in lines if l.startswith('S|')}

STAR = {'O': (30, 9, 39000, 3e5), 'B': (8, 4.5, 20000, 3000), 'A': (2.1, 1.8, 8800, 20), 'F': (1.3, 1.4, 6700, 3.5), 'G': (1, 1, 5700, 1), 'K': (.7, .72, 4500, .2), 'M': (.35, .36, 3400, .015), 'g': (1.2, 12, 4600, 60), 'D': (.62, .02, 110000, 50)}
def star(cls, k, pos=(0, 0, 0)): M, R, T, L = STAR[k]; W('T', cls, M, g(R * RS), T, g(L), *(g(c) for c in pos), *rgb(T))
def planet(R, name, k, a, r, m, T, src, note, L):          # one world, the way make_galaxy.py writes them
    n = norm((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))); x = norm(cross((0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0), n)); z = cross(n, x); t = R.uniform(0, 6.283); pos = tuple(a * AU * (math.cos(t) * p + math.sin(t) * q) for p, q in zip(x, z)); Rm = r * RE; stop = max(Rm * .33, 3e5) if Rm < 1.4e7 else Rm * .6
    air = {0: 0, 1: .3, 2: 1, 3: .35, 4: .1 if r > .5 else 0, 5: 2, 6: 1.4, 7: 1.6, 8: 1.4}[k]; ring = (Rm * R.uniform(1.3, 1.6), Rm * R.uniform(2., 2.6)) if k in (6, 8) and R.random() < .5 else (0, 0); L.append((pos, Rm))
    W('P', name, k, -1, *(g(c) for c in pos), g(Rm), g(GR * m * ME), round(T), src, 0, *(round(c, 5) for c in n), round(R.uniform(9, 60), 3), -1, *(g(c) for c in ring), R.randrange(10**6), g(max(stop, ring[1] * 1.15 - Rm)), air, g(a * AU), g(3.156e7 * a**1.5), note)
def place(name, cat, sky, at, danger, tint, size, err, src, arrive, note, core, seed=0):
    global idx
    if name in names: raise SystemExit('twice: ' + name)
    names.add(name); R = random.Random('deep' + name); W('S', idx, name, *('%.5f' % c for c in at), danger, {1: '블랙홀', 2: '펄서'}.get(cat, '')); W('D', cat, sky, R.randrange(1000), *tint, g(size), err, src, g(arrive), note); idx += 1; count[cat] = count.get(cat, 0) + 1; core(R); return R
def sites(R, name, dist, home, danger=3):                  # somewhere to stop, well clear of what is in the middle
    v = lambda q: tuple(c * dist * q for c in norm((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .4))))
    if home: W('N', 0, name + ' 관측 정박지', *(g(c) for c in v(1.)), -1)
    for q in range(R.choice((1, 2))): k = R.choices((1, 2, 3, 4), (4, 2, 1 + danger / 2, 3))[0]; W('N', k, {1: '버려진 탐사선', 2: '구조 신호', 3: '습격대 소굴', 4: '정체불명 신호'}[k], *(g(c) for c in v(R.uniform(1.4, 3))), -1)
def worlds(R, name, k, n=2):                               # nobody has seen these
    L = []; lum = STAR[k][3]; hz = math.sqrt(lum)
    for i in range(n): a = hz * (.75, 2.4, 6)[i] * R.uniform(.9, 1.2); T = 278 * lum**.25 / math.sqrt(a); kd = R.choice((2, 3, 5)) if i == 0 else R.choice((6, 8, 4)); r = R.uniform(7, 11) if kd == 6 else R.uniform(3, 4.3) if kd == 8 else R.uniform(.8, 1.7); planet(R, f'{name} {i + 1}행성', kd, a, r, r**2 * 2 if kd in (6, 8) else r**3.2, T, 2, '', L)

# ---------------------------------------------------------------- black holes
num = lambda s: float(re.search(r'\d+(?:\.\d+)?', s)[0]) if re.search(r'\d', s) else None
KO = {'GS 2023+338': '백조자리 V404', '3A 0620-003': '외뿔소자리 V616', '1H 1659-487': 'GX 339-4', 'GRO J1655-40': 'GRO J1655-40', 'SAX J1819.3-2525': '궁수자리 V4641', 'XTE J1118+480': '큰곰자리 KV', 'GRS 1124-684': '파리자리 GU', 'GS 2000+251': '여우자리 QZ'}
def hole(M, tilt, seed, lum): W('T', 'BH', '%.4g' % M, g(2953.25 * M), 0, g(lum), 0, 0, 0, 1.0, .72, .42)
def bh(name, at, M, err, src, per, comp, note, danger=4):
    r = 2953.25 * M
    def core(R):
        hole(M, 0, 0, .5)
        if per: k = next((c for c in (comp or 'K') if c in 'OBAFGKM'), 'K'); k = 'g' if 'III' in (comp or '') and k in 'GK' else k; m = STAR[k][0]; a = ((M + m) * (per / 8766)**2)**(1 / 3) * AU; n = norm((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .3))); W('T', comp or '동반성', m, g(min(STAR[k][1] * RS, a * .32)), STAR[k][2], g(STAR[k][3]), *(g(c * a) for c in n), *rgb(STAR[k][2]))
        sites(R, name, max(4e9 if per else 1.5e9, r * 60), R.random() < .3, 4)
    place(name, 1, 0, at, danger, (1, .7, .4), 0, err, src, r * 34, note, core)
for r in csv.DictReader(open(D + '/blackcat/parsed/blackcat_transients_full.csv', encoding='utf8')):
    s = r['distance_kpc'].replace('–', '-').strip()
    if not s or 'Sgr A' in s: continue
    if r['name'] == 'MAXI J1820+070': s = '2.96±0.33'
    if r['name'] == '4U 1630-472': s = '8.1±3.4'
    d = num(s); m = r['dyn_bh_mass_msun'].replace('–', '-'); k = re.findall(r'\d+(?:\.\d+)?', m); M = 12. if r['name'].startswith('GRS 1915') else (float(k[0]) + float(k[1])) / 2 if '-' in m and '±' not in m and '/' not in m and len(k) > 1 else float(k[0]) if k else 8.; per = num(r['porb_h']); e = re.search(r'±(\d+(?:\.\d+)?)', s); per = per if per and '<' not in r['porb_h'] and '≤' not in r['porb_h'] else None
    comp = re.sub(r'\s+', ' ', r['dyn_companion_spectral_type'].replace('–', '-').replace('~', '').replace('∼', '').replace('≥', '').replace('probably', '')).strip()[:12]
    bh(KO.get(r['name'], r['name']), tuple(c * d * 1000 * LYPC for c in radec(*hms(r['ra_hms'], r['dec_dms']))), M, round(100 * float(e[1]) / d) if e else 30, 0 if k and e else 2, per, comp, (f'{r["name"]}. ' if r['name'] in KO else '') + f'{r["discovery_year"]}년 발견' + ('' if k else '. 질량은 가정한 값'))
bh('궁수자리 A*', tuple(c * 26670 for c in radec(266.41684, -29.00781)), 4.3e6, 1, 0, None, '', '우리 은하 한가운데의 초대질량 블랙홀', 5)

# ---------------------------------------------------------------- pulsars
P = {r['name']: r for r in csv.DictReader(open(D + '/atnf_pulsars/atnf_pulsars.csv', encoding='utf8'))}
PSR = {'J0534+2200': ('게 펄서', 3, (.55, .62, 1.), 5.5, '1054년에 터진 초신성이 남긴 별. 게성운(M1) 한가운데 있습니다'), 'J0835-4510': ('돛자리 펄서', 3, (.5, .8, 1.), 50, '약 1만 1천 년 전 초신성의 잔해'), 'J0633+1746': ('게밍가', 0, 0, 0, '감마선으로 먼저 찾아낸 가까운 중성자별'), 'J1921+2153': ('최초의 펄서', 0, 0, 0, 'B1919+21. 1967년에 처음 찾은 펄서'), 'J0437-4715': ('화가자리 펄서', 0, 0, 0, '가장 가까운 밀리초 펄서'),
  'J1300+1240': ('리치', 0, 0, 0, 'B1257+12. 태양계 밖 행성을 처음 찾은 곳'), 'J1939+2134': ('최초의 밀리초 펄서', 0, 0, 0, 'B1937+21. 1초에 642번 돕니다'), 'J1748-2446ad': ('가장 빠른 펄서', 9, (1, .85, .65), 9, '1초에 716번 돕니다. 구상성단 테르잔 5 안에 있습니다'), 'J0737-3039A': ('쌍둥이 펄서', 0, 0, 0, '펄서 두 개가 서로를 돕니다'), 'J1915+1606': ('헐스-테일러 펄서', 0, 0, 0, 'B1913+16. 중력파가 있음을 처음 보여 준 별'),
  'J1808-2024': ('마그네타 SGR 1806-20', 0, 0, 0, '2004년에 관측 역사상 가장 강한 감마선 섬광을 냈습니다'), 'J1745-2900': ('은하 중심 마그네타', 1, (1, .55, .35), 40, '궁수자리 A* 바로 곁의 자석별'), 'J0205+6449': ('3C 58 펄서', 3, (.6, .7, 1.), 15, '1181년 초신성의 잔해로 보입니다'), 'J1513-5908': ('우주의 손 펄서', 3, (.45, .6, 1.), 75, 'B1509-58. 엑스선으로 보면 손 모양인 성운을 만들었습니다'), 'J2144-3933': ('가장 어두운 펄서', 0, 0, 0, '8.5초에 한 번 돕니다'),
  'J0348+0432': ('J0348+0432', 0, 0, 0, '태양의 약 두 배로 무거운 중성자별'), 'J0740+6620': ('J0740+6620', 0, 0, 0, '가장 무거운 중성자별 가운데 하나'), 'J0901-4046': ('느린 펄서 J0901', 0, 0, 0, '76초에 한 번 돕니다'), 'J1959+2048': ('검은 과부 펄서', 0, 0, 0, '곁의 별을 조금씩 태워 없애고 있습니다'), 'J1023+0038': ('육분의자리 AY', 0, 0, 0, '엑스선 쌍성과 펄서 사이를 오갑니다'), 'J0537-6910': ('대마젤란 펄서', 3, (.8, .5, .6), 50, '1초에 62번 돌며, 대마젤란은하에 있습니다'),
  'J0250+5854': ('J0250+5854', 0, 0, 0, '23.5초에 한 번 돕니다'), 'J0659+1414': ('쌍둥이자리 고리 펄서', 0, 0, 0, 'B0656+14'), 'J1057-5226': ('돛자리 B1055-52', 0, 0, 0, '가까운 감마선 펄서'), 'J0711-6830': ('J0711-6830', 0, 0, 0, '가까운 밀리초 펄서')}
for k, (name, sky, tint, size, note) in PSR.items():
    r = P[k]; d = {'J0835-4510': .287}.get(k, float(r['dist_best_kpc'])); per = float(r['spin_period_s']); mag = 'AXP' in r['type']
    def core(R):
        W('T', 'PSR', 1.4, g(1.2e4), 900000, g(.05), 0, 0, 0, .62, .78, 1.); L = []
        if k == 'J1300+1240':
            for n, a, m, T in (('드라우그', .19, .02, 700), ('폴터가이스트', .36, 4.3, 560), ('포베토르', .46, 3.9, 500)): planet(R, n, 0 if m < 1 else 3, a, max(.35, m**.27), m, T, 1, '펄서 주기로 찾은 행성. 크기는 추정', L)
        elif r['binary'] and float(r['pb_d'] or 0) > 0: a = ((1.4 + .3) * (float(r['pb_d']) / 365.25)**2)**(1 / 3) * AU; ns = 'NS' in r['bincomp'] or k == 'J0737-3039A'; n = norm((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .3))); W('T', 'PSR' if k == 'J0737-3039A' else 'NS' if ns else 'D', 1.3 if ns else .25, g(1.2e4 if ns else min(1.6e7, a * .2)), 300000 if ns else 9000, g(.01), *(g(c * a) for c in n), .8, .88, 1.)
        sites(R, name, 1.2e9, R.random() < .4)
    place(name, 2, sky, tuple(c * d * 1000 * LYPC for c in radec(float(r['ra_deg']), float(r['dec_deg']))), 3, tint or (.5, .7, 1.), size, 20, 0 if r['dist_a_kpc'] or r['px_mas'] else 1, 1.2e4 * 45, f'{per:.9g}/{int(mag)}/{note}', core)

# ---------------------------------------------------------------- nebulae, clusters, galaxies.   name in the catalogue: (Korean, sky, distance ly, tint, star, size override arcmin, note)
RED, TEAL, BLUE, PINK, GOLD = (1, .32, .30), (.30, .85, .80), (.38, .58, 1.), (1, .42, .55), (1, .80, .52)
DSO = {'NGC1976': ('오리온 대성운', 1, 1344, PINK, 'O', 65, '별이 태어나는 곳. 맨눈으로도 보입니다'), 'B033': ('말머리성운', 4, 1375, RED, 'O', 0, '붉은 빛을 가린 먼지 구름'), 'NGC2024': ('불꽃성운', 1, 1350, (1, .55, .28), 'O', 0, ''), 'NGC2070': ('독거미성운', 1, 160000, (1, .45, .5), 'O', 0, '대마젤란은하에 있는 거대한 별 공장'), 'NGC3372': ('용골자리 성운', 1, 8500, (1, .48, .34), 'O', 0, '폭발 직전의 별 에타 카리나가 있는 곳'), 'NGC6611': ('독수리성운', 1, 5700, (.85, .50, .42), 'O', 35, '창조의 기둥이 있는 곳'), 'NGC6523': ('석호성운', 1, 4100, PINK, 'O', 0, ''), 'NGC6514': ('삼엽성운', 1, 4100, (.9, .42, .75), 'O', 0, '붉은 빛과 푸른 빛이 함께 있습니다'), 'NGC6618': ('오메가성운', 1, 5500, (1, .5, .45), 'O', 0, ''),
  'NGC2238': ('장미성운', 1, 5200, RED, 'O', 0, '가운데 별들이 구멍을 뚫었습니다'), 'NGC7000': ('북아메리카성운', 1, 2590, RED, 'O', 0, ''), 'NGC1499': ('캘리포니아성운', 1, 1000, RED, 'O', 0, ''), 'IC0405': ('불타는 별 성운', 1, 1500, (.9, .4, .5), 'O', 0, ''), 'NGC7023': ('붓꽃성운', 1, 1300, BLUE, 'B', 0, '별빛을 반사하는 푸른 먼지'), 'NGC2068': ('M78', 1, 1350, BLUE, 'B', 8, '반사성운'), 'NGC1909': ('마녀머리성운', 1, 900, (.5, .66, 1.), 'B', 0, '리겔의 빛을 반사합니다'), 'IC4604': ('뱀주인자리 로 성운', 1, 460, (.85, .62, .6), 'B', 0, '가장 가까운 별 탄생 지역 가운데 하나'), 'NGC7635': ('거품성운', 2, 7100, (.6, .6, .95), 'O', 0, '거대한 별의 바람이 불어 만든 거품'), 'NGC6888': ('초승달성운', 2, 5000, (1, .42, .45), 'O', 0, ''), 'NGC6357': ('전쟁과 평화 성운', 1, 5500, (1, .55, .4), 'O', 35, ''), 'C099': ('석탄자루성운', 4, 590, (.5, .38, .3), 'B', 350, '은하수를 가리는 검은 구름'),
  'NGC6720': ('고리성운', 2, 2570, (.45, .85, .75), 'D', 0, '죽어 가는 별이 벗어 놓은 껍질'), 'NGC6853': ('아령성운', 2, 1360, (.5, .85, .8), 'D', 0, ''), 'NGC7293': ('나선성운', 2, 650, (.55, .75, .7), 'D', 25, '신의 눈이라고도 합니다'), 'NGC6543': ('고양이눈성운', 2, 3300, (.4, .8, .7), 'D', 0, ''), 'NGC3587': ('올빼미성운', 2, 2030, (.45, .75, .85), 'D', 0, ''), 'NGC2392': ('에스키모성운', 2, 6500, (.5, .8, .75), 'D', 0, ''), 'NGC6302': ('나비성운', 1, 3400, (1, .58, .38), 'D', 3, ''), 'NGC7009': ('토성성운', 2, 5000, (.4, .85, .8), 'D', 0, ''), 'NGC3132': ('남쪽고리성운', 2, 2000, (.55, .7, .8), 'D', 1.2, ''), 'NGC6992': ('베일성운', 3, 2400, (.5, .75, .9), 'B', 180, '약 1만 년 전 초신성이 남긴 실오라기'), 'IC0443': ('해파리성운', 3, 5000, (1, .5, .42), 'B', 0, '초신성 잔해'),
  'Mel022': ('플레이아데스성단', 8, 444, BLUE, 'B', 0, '좀생이별. 맨눈으로 예닐곱 개가 보입니다'), 'C041': ('히아데스성단', 8, 153, GOLD, 'g', 0, '가장 가까운 산개성단'), 'NGC2632': ('프레세페성단', 8, 610, (.9, .88, .8), 'A', 0, '벌집성단'), 'NGC0869': ('페르세우스 이중성단', 8, 7500, BLUE, 'B', 0, ''), 'NGC4755': ('보석상자성단', 8, 6440, (.6, .72, 1.), 'B', 0, ''), 'NGC6705': ('야생오리성단', 8, 6200, (.8, .85, 1.), 'A', 0, ''), 'NGC6475': ('프톨레마이오스성단', 8, 980, (.75, .82, 1.), 'B', 0, ''), 'IC2602': ('남쪽 플레이아데스', 8, 550, BLUE, 'B', 0, ''), 'NGC2682': ('M67', 8, 2800, GOLD, 'G', 0, '태양만큼 늙은 성단'),
  'NGC5139': ('오메가 센타우리', 9, 17000, GOLD, 'g', 36, '별이 천만 개 모인 우리 은하 최대의 구상성단'), 'NGC0104': ('큰부리새자리 47', 9, 14700, GOLD, 'g', 0, ''), 'NGC6205': ('헤르쿨레스 대성단', 9, 23000, (1, .86, .68), 'g', 0, 'M13. 1974년에 지구가 전파 편지를 보낸 곳'), 'NGC5272': ('M3', 9, 33900, GOLD, 'g', 0, ''), 'NGC5904': ('M5', 9, 24500, GOLD, 'g', 0, ''), 'NGC7078': ('M15', 9, 35700, GOLD, 'g', 0, '가운데가 유난히 빽빽합니다'), 'NGC6121': ('M4', 9, 6000, GOLD, 'g', 0, '가장 가까운 구상성단 가운데 하나'), 'NGC6656': ('M22', 9, 10400, GOLD, 'g', 0, ''),
  'ESO056-115': ('대마젤란은하', 7, 160000, (.7, .78, 1.), 'B', 0, '우리 은하를 도는 작은 은하'), 'NGC0292': ('소마젤란은하', 7, 200000, (.72, .8, 1.), 'B', 0, ''), 'NGC0224': ('안드로메다은하', 5, 2.5e6, (.85, .86, 1.), 'G', 0, '우리 은하와 약 45억 년 뒤에 만납니다'), 'NGC0598': ('삼각형자리 은하', 5, 2.73e6, (.66, .78, 1.), 'B', 0, ''), 'NGC5194': ('소용돌이은하', 5, 3.1e7, (.72, .78, 1.), 'B', 0, '작은 은하와 부딪치며 팔이 선명해졌습니다'), 'NGC5457': ('바람개비은하', 5, 2.1e7, (.7, .8, 1.), 'B', 0, ''), 'NGC3031': ('보데은하', 5, 1.2e7, (.9, .84, .9), 'G', 0, ''), 'NGC3034': ('시가은하', 7, 1.2e7, (1, .6, .5), 'O', 0, '별이 폭발하듯 태어나는 은하'), 'NGC4594': ('솜브레로은하', 5, 3.1e7, (1, .88, .7), 'g', 0, ''), 'NGC5128': ('센타우루스자리 A', 6, 1.2e7, (1, .8, .6), 'g', 0, '가운데 블랙홀이 물질을 내뿜는 은하'), 'NGC0253': ('조각가자리 은하', 5, 1.14e7, (.85, .8, .85), 'G', 0, ''), 'NGC5236': ('남쪽바람개비은하', 5, 1.5e7, (.75, .78, 1.), 'B', 0, ''), 'NGC4826': ('검은눈은하', 5, 1.7e7, (1, .82, .62), 'G', 0, ''), 'NGC5055': ('해바라기은하', 5, 2.9e7, (.95, .88, .8), 'G', 0, ''), 'NGC4038': ('더듬이은하', 7, 6.5e7, (.8, .7, .9), 'O', 0, '두 은하가 부딪치고 있습니다'), 'NGC1275': ('페르세우스자리 A', 6, 2.3e8, (1, .74, .6), 'g', 0, ''), 'NGC1068': ('M77', 5, 4.7e7, (.9, .82, .85), 'G', 0, ''), 'NGC6946': ('불꽃놀이은하', 5, 2.5e7, (.72, .78, 1.), 'B', 0, '지난 백여 년 동안 초신성이 열 번 터졌습니다')}
N = {}
for f in ('NGC.csv', 'addendum.csv'):
    for r in csv.DictReader(open(D + '/openngc/' + f, encoding='utf8'), delimiter=';'): N[r['Name']] = r
for k, (name, sky, d, tint, st, arc, note) in DSO.items():
    r = N[k]; cat = 5 if sky in (5, 6, 7) else 4 if sky in (8, 9) else 3; size = d * math.tan(math.radians((arc or float(r['MajAx'])) / 120)); hz = math.sqrt(STAR[st][3]); at = tuple(c * d for c in radec(*hms(r['RA'], r['Dec']))); code = ('M' + r['M'].lstrip('0') + '  ' if r['M'] else '') + (re.sub(r'(NGC|IC)0*', r'\1 ', k) if k[:2] in ('NG', 'IC') else '')
    if cat == 5: q = 2.3 if sky == 5 else 2.6; at = tuple(c * (d - size * q) for c in radec(*hms(r['RA'], r['Dec'])))            # outside, where all of it can be seen
    if sky == 2 or st == 'D': st = 'K'                                                                      # we look at it from outside, next to an ordinary star
    hz = math.sqrt(STAR[st][3]); cl = {'K': 'K2V', 'O': 'O7V', 'B': 'B2V', 'A': 'A5V', 'G': 'G2V', 'g': 'K1III', 'D': '백색왜성'}[st]
    def core(R): star(cl, st); worlds(R, name, st, 1 if st == 'K' else 2); sites(R, name, max(6 * hz, .6) * AU * .4, R.random() < .55)
    place(name, cat, sky, at, 3 if cat < 5 else 4, tint, size, 10, 1, max(STAR[st][1] * RS * 40, AU * hz * 1.6), (code + '. ' if code and code.replace('  ', '') != name else '') + note, core)

# ---------------------------------------------------------------- quasars
def far(z):                                                # distance today, light years
    n = 2000; h = z / n; s = sum((1 if i in (0, n) else 4 if i % 2 else 2) / math.sqrt(.31 * (1 + i * h)**3 + .69) for i in range(n + 1)) * h / 3; return 299792.458 / 67.7 * s * 1e6 * LYPC
QS = {'3C 273': ('3C 273', 8.9e8, 1, '1963년에 처음 정체가 밝혀진 퀘이사. 제트가 뻗어 있습니다'), '3C 48.0': ('3C 48', 5e8, 0, '가장 먼저 찾은 퀘이사 가운데 하나'), '3C 279': ('3C 279', 5e8, 1, '제트가 지구 쪽을 향합니다'), 'OJ 287': ('OJ 287', 1.8e10, 1, '블랙홀 두 개가 서로를 돈다고 여겨집니다'), 'S5 0014+81': ('S5 0014+81', 4e10, 1, '가장 무거운 블랙홀 후보 가운데 하나'), 'APM 08279+5255': ('APM 08279+5255', 1e10, 0, '엄청난 양의 수증기에 싸여 있습니다'), 'Q 0957+561A': ('쌍둥이 퀘이사', 2e9, 0, '중력렌즈로 둘로 보인 첫 천체'), 'Q 2237+0305': ('아인슈타인 십자가', 1.2e9, 0, '앞의 은하가 빛을 휘어 넷으로 보입니다'), 'BL LAC': ('도마뱀자리 BL', 1.7e8, 1, ''), '3C 454.3': ('3C 454.3', 1e9, 1, '가끔 하늘에서 가장 밝은 감마선원이 됩니다'), 'CTA 102': ('CTA 102', 8.5e8, 1, '한때 외계 문명의 신호로 오해받았습니다'), 'ULAS J112001.48+064124.3': ('ULAS J1120+0641', 2e9, 0, '우주가 8억 살도 되기 전의 모습'), 'ULAS J134208.10+092838.6': ('ULAS J1342+0928', 8e8, 0, ''), 'J031343.84-180636.4': ('J0313-1806', 1.6e9, 0, '알려진 가장 먼 퀘이사'), 'MARK 421': ('마카리안 421', 2e8, 1, ''), 'MARK 501': ('마카리안 501', 9e8, 1, ''), 'PKS 2155-304': ('PKS 2155-304', 1e9, 1, '')}
got = {}; more = []; hold = {}
for path in (Q1, Q2):
    for l in open(path, encoding='ascii'):
        n = l[25:50].strip(); z = l[76:82].strip()
        if not z: continue
        q = (float(l[:11]), float(l[12:23]), float(z), float(l[56:61] or 0), l[51:55].strip())
        if n in QS: got[n] = q
        elif 'NGC 4486' == n or n == 'M 87': hold['M87'] = q
        elif q[4][:1] == 'Q' and 'R' in q[4] and .1 < q[2] and 8 < q[3] < 15.7 and re.match(r'(3C|4C|PKS|PG|HE|TON|MARK|B2|S5|OQ|PHL)\b', n): more.append((q[3], n, q))
assert set(got) == set(QS), set(QS) - set(got)
def quasar(name, at, M, z, jet, src, note, sky=0, tint=(1, .85, .7), size=0):
    r = 2953.25 * M
    def core(R): hole(M, 0, 0, 1e12); sites(R, name, r * 60, R.random() < .3, 5)
    place(name, 6, sky, at, 5, tint, size, 5, src, r * 34, f'{z:.3f}/{jet}/{note}', core)
for n, (name, M, jet, note) in QS.items(): q = got[n]; quasar(name, tuple(c * far(q[2]) for c in radec(q[0], q[1])), M, q[2], jet, 1, note)
for m, n, q in sorted(more)[:36]:
    R = random.Random(n); name = n.replace('MARK', '마카리안')
    if name not in names: quasar(name, tuple(c * far(q[2]) for c in radec(q[0], q[1])), float('%.2g' % 10**R.uniform(8, 9.6)), q[2], 1, 2, '질량은 가정한 값')
quasar('TON 618', tuple(c * far(2.219) for c in radec(187.10425, 31.47722)), 4.07e10, 2.219, 1, 1, '알려진 가장 무거운 블랙홀 가운데 하나. 태양계가 통째로 들어갑니다')
quasar('처녀자리 A* (M87)', tuple(c * 5.35e7 for c in radec(187.70593, 12.39112)), 6.5e9, .0043, 1, 0, '2019년에 처음으로 사진이 찍힌 블랙홀', 6, GOLD, 6e4)
open(OUT, 'w', encoding='utf8', newline='\n').write('\n'.join(lines) + '\n'); print('near', first, 'far', idx - first, count)
