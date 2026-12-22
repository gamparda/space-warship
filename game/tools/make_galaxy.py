"""Everything there is to visit, worked out once from the catalogues.
python -I make_galaxy.py HYG.csv SNAPSHOT.json PSCOMPPARS.csv OUTDIR
galaxy.txt: one line per thing, fields split by |          (read by the server and by the game)
stars.bin:  float32 x y z (light years, ecliptic J2000), absolute magnitude, r g b     every star that can be seen from somewhere within reach
Ecliptic J2000 axes everywhere. Units: light years between systems, metres inside one. The same input always gives the same worlds."""
import csv, json, math, random, re, struct, sys, collections
csv.field_size_limit(10**9)
HYG, SNAP, EXO, OUT = sys.argv[1:5]
LY = 3.26156377716743; AU = 1.495978707e11; RE = 6.371e6; ME = 5.9722e24; GR = 6.6743e-11; MS = 1.98841e30; RS = 6.957e8; REACH = 50.
ob = math.radians(23.439291111); co, so = math.cos(ob), math.sin(ob)
ecl = lambda v: (v[0], v[1] * co + v[2] * so, -v[1] * so + v[2] * co)          # catalogue axes are equatorial
f = lambda x: float(x) if x not in ('', None) else None
def norm(v): l = math.sqrt(sum(x * x for x in v)); return tuple(x / l for x in v)
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def radec(ra, de): ra, de = math.radians(ra), math.radians(de); return (math.cos(de) * math.cos(ra), math.cos(de) * math.sin(ra), math.sin(de))
KO = {'Sol': '태양계', 'Sun': '태양계', 'Proxima Centauri': '프록시마', 'Rigil Kentaurus': '센타우루스자리 알파', 'Toliman': '센타우루스자리 알파 B', "Barnard's Star": '바너드별', 'Sirius': '시리우스', 'Procyon': '프로키온', 'Altair': '알타이르', 'Vega': '베가', 'Fomalhaut': '포말하우트', 'Pollux': '폴룩스', 'Arcturus': '아르크투루스',
      'Capella': '카펠라', 'Castor': '카스토르', 'Ran': '에리다누스자리 엡실론', "Teegarden's Star": '티가든의 별', 'Denebola': '데네볼라', 'Keid': '에리다누스자리 40', 'Achird': '카시오페이아자리 에타', 'Copernicus': '게자리 55', 'Caph': '카프', "Van Maanen's Star": '판마넨별', "Kapteyn's Star": '캅테인별', "Luyten's Star": '루이텐의 별', 'Lalande 21185': '랄랑드 21185', 'Wolf 359': '울프 359', 'Alsafi': '알사피', 'Chara': '카라', 'Rasalhague': '라스알하게', 'Alderamin': '알데라민', 'Titawin': '티타윈', 'Tau Ceti': '고래자리 타우'}
EX = {'TRAPPIST-1': '트라피스트-1', 'Wolf 1061': '울프 1061', 'eps Eri': '에리다누스자리 엡실론', "Barnard's star": '바너드별', 'Proxima Cen': '프록시마', "Teegarden's Star": '티가든의 별', 'tau Cet': '고래자리 타우', '55 Cnc': '게자리 55', 'eps Ind A': '인디언자리 엡실론', 'LP 890-9': 'LP 890-9', 'Ross 128': '로스 128', 'Wolf 359': '울프 359', 'Lalande 21185': '랄랑드 21185', 'HD 219134': 'HD 219134', 'Fomalhaut': '포말하우트'}
def star_name(s):
    if s['proper'] in KO: return KO[s['proper']]
    if s['proper']: return re.sub(r'^Ross ', '로스 ', re.sub(r'^Wolf ', '울프 ', re.sub(r'^Lacaille ', '라카유 ', s['proper'])))
    m = re.match(r'(Gl|GJ|NN|Wo)\s*(.+)', s['gl'])
    return ('글리제 ' + m[2].strip() if m else 'HIP ' + s['hip'] if s['hip'] else 'HYG ' + s['id'])

# ---------------------------------------------------------------- what a star is like
def physics(sp, absmag, ci):
    """mass, radius (Sun = 1), temperature, light (Sun = 1) from class and brightness"""
    sp = sp or ''; m = re.search(r'([OBAFGKMLTY])(\d(?:\.\d)?)?', sp); white = bool(re.match(r'\s*(D[ABCOQZX]|D\b|DA|wd)', sp)) or sp.startswith('D')
    if white:
        T = {'0': 40000}.get('', 9000); k = re.search(r'D[A-Z]*(\d+(?:\.\d)?)', sp); T = min(40000, max(4500, 50400 / float(k[1]))) if k and float(k[1]) > 0 else 9000; return .62, .0125, T, .0125**2 * (T / 5772)**4, 'D'
    if m:
        base = {'O': (50000, 30000), 'B': (30000, 10000), 'A': (9900, 7400), 'F': (7300, 6000), 'G': (5950, 5300), 'K': (5250, 3950), 'M': (3850, 2400), 'L': (2300, 1300), 'T': (1250, 600), 'Y': (550, 300)}[m[1]]; T = base[0] + (base[1] - base[0]) * float(m[2] or 5) / 10; c = m[1]
    elif ci is not None: T = 4600 * (1 / (.92 * ci + 1.7) + 1 / (.92 * ci + .62)); c = 'A' if T > 7400 else 'F' if T > 6000 else 'G' if T > 5300 else 'K' if T > 3900 else 'M'
    else: T = 3300; c = 'M'
    x = math.log10(T); bc = -8.499 * (x - 4)**4 + 13.421 * (x - 4)**3 - 8.131 * (x - 4)**2 - 3.901 * (x - 4) - .438 if T > 3200 else -2.2 - (3200 - T) / 450      # what the eye does not see
    L = 10**(.4 * (4.74 - absmag - bc)); R = math.sqrt(L) * (5772 / T)**2; R = min(max(R, .09), 60)
    M = L**.25 if L > .03 else max(.075, .35 * L**.35 * 1.6); return M, R, T, L, c
def rgb(T):
    t = min(40000, max(1000, T)) / 100; r = 255 if t <= 66 else 329.7 * (t - 60)**-.1332; g = 99.47 * math.log(t) - 161.12 if t <= 66 else 288.12 * (t - 60)**-.0755; b = 255 if t >= 66 else 0 if t <= 19 else 138.52 * math.log(t - 10) - 305.04
    return [round((max(0, min(255, c)) / 255)**2.2, 4) for c in (r, g, b)]

# ---------------------------------------------------------------- stars
rows = list(csv.DictReader(open(HYG, encoding='utf8'))); cat = []; far = []
for s in rows:
    d = f(s['dist']); am = f(s['absmag']); ci = f(s['ci'])
    if d is None: continue
    if d >= 1e5:                                             # distance unknown: only ever a point in the background
        n = norm(tuple(f(s[k]) for k in 'xyz')); q = 1000.; far.append((ecl(tuple(c * q * LY for c in n)), f(s['mag']) - 5 * math.log10(q / 10), ci)); continue
    cat.append((ecl(tuple(f(s[k]) * LY for k in 'xyz')), am, ci, s, d * LY))
def seen(p, am, ci, dl):
    if dl < 1e-3: return False
    return am + 5 * math.log10(max(.3, (dl - REACH - 2)) / LY / 10) <= 7.3
pts = [(p, a, c) for p, a, c, s, d in cat if seen(p, a, c, d)] + [q for q in far if q[1] + 5 * math.log10(1000 / 10) < 7.3]

# ---------------------------------------------------------------- systems: stars that belong together
groups = collections.OrderedDict()
for p, am, ci, s, d in sorted(cat, key=lambda c: c[4]):
    if d <= REACH: groups.setdefault(s['comp_primary'] or s['id'], []).append((p, am, ci, s, d))
def side(a, b): return math.hypot(*cross(a, b)) / max(1e-9, math.hypot(*b))          # distance across the sky only: the depth in the catalogue is too noisy for pairs
S = []
for g in groups.values():
    left = list(g)
    while left:                                              # companions a long way off are places of their own
        a = left[0]; mine = [q for q in left if side(q[0], a[0]) < .02]; left = [q for q in left if q not in mine]; mine.sort(key=lambda q: q[1]); S.append({'pos': mine[0][0], 'members': mine, 'planets': []})      # the brightest one is the centre
for y in S:
    y['name'] = re.sub(r'(?<=\d)[A-C]$|(?<=\d) [A-C]$', '', star_name(y['members'][0][3])); y['hip'] = {m[3]['hip'] for m in y['members'] if m[3]['hip']}; y['stars'] = [physics(m[3]['spect'], m[1], m[2]) + (m[3]['spect'] or '?',) for m in y['members']]
sol = next(y for y in S if math.hypot(*y['pos']) < 1e-3); sol['name'] = '태양계'; sol['stars'] = [(1, 1, 5772, 1, 'G', 'G2V')]; sol['pos'] = (0., 0., 0.)

# ---------------------------------------------------------------- planets that have been found
hosts = collections.OrderedDict(); left_out = []
for p in csv.DictReader(open(EXO, encoding='utf8')):
    d = 1000 / f(p['sy_plx']) if f(p['sy_plx']) else f(p['sy_dist'])
    if (f(p['sy_dist']) and f(p['sy_dist']) * LY <= REACH): hosts.setdefault(p['hostname'], []).append(p)
byhip = {h: y for y in S for h in y['hip']}; how = collections.Counter()
for h, L in hosts.items():
    p = L[0]; d = 1000 / f(p['sy_plx']) if f(p['sy_plx']) else f(p['sy_dist']); v = ecl(tuple(c * d * LY for c in radec(f(p['ra']), f(p['dec'])))); k = re.search(r'\d+', p['hip_name'] or ''); y = byhip.get(k[0]) if k else None
    if y: how['by number'] += 1
    else:
        c = min(S[1:], key=lambda q: math.dist(q['pos'], v)); a = math.degrees(math.acos(max(-1, min(1, sum(x * z for x, z in zip(norm(c['pos']), norm(v)))))))
        if a < .35 and abs(math.hypot(*c['pos']) - d * LY) < .15 * d * LY + 1: y = c; how['by place'] += 1
        else:
            T = f(p['st_teff']) or 3000; L_ = 10**f(p['st_lum']) if f(p['st_lum']) is not None else None; R = f(p['st_rad']) or .15; L_ = L_ or R * R * (T / 5772)**4; y = {'pos': v, 'members': [], 'hip': set(), 'planets': [], 'name': EX.get(h, h), 'stars': [(f(p['st_mass']) or .1, R, T, L_, (p['st_spectype'] or 'M')[0], p['st_spectype'] or 'M')]}; S.append(y); how['new'] += 1
            am = f(p['sy_vmag']) - 5 * math.log10(d / 10) if f(p['sy_vmag']) else 15.; pts.append((v, am, None, T))
    if h in EX: y['name'] = EX[h]
    if f(p['st_teff']) and y is not sol and not y['planets']:
        s0 = y['stars'][0]; T = f(p['st_teff']); R = f(p['st_rad']) or s0[1]; y['stars'][0] = (f(p['st_mass']) or s0[0], R, T, R * R * (T / 5772)**4, s0[4], s0[5])
    y['planets'] += [(h, q) for q in L]
print('hosts', len(hosts), dict(how), 'planets', sum(len(L) for L in hosts.values()))
seen_n = collections.Counter()
for y in S:
    seen_n[y['name']] += 1
    if seen_n[y['name']] > 1: y['name'] += ' ' + 'ABCDEFGH'[seen_n[y['name']]]

# ---------------------------------------------------------------- worlds
KIND = ROCK, LAVA, OCEAN, DESERT, ICE, VENUS, GAS, HOTGAS, ICEGIANT = range(9)
def kind(r, T, R):
    if r > 6: return HOTGAS if T > 900 else GAS
    if r > 1.9: return ICEGIANT
    if T > 1000: return LAVA
    if r < .45: return ICE if T < 160 else ROCK
    if T > 330: return VENUS if r > .7 and R.random() < .45 else DESERT if R.random() < .5 else ROCK
    if T > 215: return OCEAN if R.random() < .7 else DESERT
    return ICE
def mass_of(r): return r**3.4 if r < 1.6 else 2.7 * r**1.3 if r < 6 else min(4000., 318 * (r / 11.2)**2) if r < 9 else 318.
def radius_of(m): return m**.29 if m < 4 else .85 * m**.55 if m < 120 else 11.2
def atmosphere(k, r): return {ROCK: 0, LAVA: .3, OCEAN: 1, DESERT: .35, ICE: .1 if r > .5 else 0, VENUS: 2, GAS: 1.4, HOTGAS: 1.6, ICEGIANT: 1.4}[k]
def stop_at(R, k): return max(R * .33, 3e5) if R < 1.4e7 else R * .6
out = []; W = lambda *a: out.append('|'.join(str(x) for x in a)); g = lambda x: '%.9g' % x
def frame(n):
    x = norm(cross((0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0), n)); return x, cross(n, x)
S.sort(key=lambda y: (y is not sol, math.hypot(*y['pos']))); made = found = 0; NS = {'A': '첫째', 'B': '둘째'}
SOLKO = dict(mercury='수성', venus='금성', earth='지구', moon='달', mars='화성', jupiter='목성', saturn='토성', uranus='천왕성', neptune='해왕성', pluto='명왕성', ceres='세레스')
POLE = dict(sun=(286.13, 63.87), mercury=(281.01, 61.41), venus=(272.76, 67.16), earth=(0, 90), moon=(266.86, 65.64), mars=(317.68, 52.89), jupiter=(268.06, 64.5), saturn=(40.59, 83.54), uranus=(257.31, -15.18), neptune=(299.36, 43.46), pluto=(132.99, -6.16), ceres=(291.42, 66.76))
MOONS = {'mars': [('포보스', 9.376e6, 1.1e4, ROCK), ('데이모스', 2.346e7, 6.2e3, ROCK)], 'jupiter': [('이오', 4.217e8, 1.8216e6, LAVA), ('유로파', 6.709e8, 1.5608e6, ICE), ('가니메데', 1.0704e9, 2.6341e6, ICE), ('칼리스토', 1.8827e9, 2.4103e6, ROCK)],
         'saturn': [('엔셀라두스', 2.380e8, 2.521e5, ICE), ('테티스', 2.947e8, 5.31e5, ICE), ('디오네', 3.774e8, 5.614e5, ICE), ('레아', 5.271e8, 7.638e5, ICE), ('타이탄', 1.22187e9, 2.5747e6, VENUS), ('이아페투스', 3.5608e9, 7.345e5, ROCK)],
         'uranus': [('아리엘', 1.909e8, 5.789e5, ICE), ('움브리엘', 2.66e8, 5.847e5, ROCK), ('티타니아', 4.363e8, 7.884e5, ICE), ('오베론', 5.835e8, 7.614e5, ICE)], 'neptune': [('트리톤', 3.548e8, 1.3534e6, ICE)], 'pluto': [('카론', 1.9596e7, 6.06e5, ICE)]}
snap = {b['id']: b for b in json.load(open(SNAP, encoding='utf8'))['bodies']}
def planet(name, k, parent, pos, R, mu, T, src, flag, pole, rot, tex, ring, seed, a, per, note):
    W('P', name, k, parent, *(g(c) for c in pos), g(R), g(mu), round(T), src, flag, *(round(c, 5) for c in pole), round(rot, 3), tex, *(g(c) for c in ring), seed, g(max(stop_at(R, k), ring[1] * 1.15 - R)), atmosphere(k, R / RE) if tex not in (0, 3, 9, 10) else 0, g(a), g(per), note)
for idx, y in enumerate(S):
    R = random.Random('sys' + y['name'] + '%.3f' % math.hypot(*y['pos'])); D = math.hypot(*y['pos']); y['i'] = idx; st = y['stars']; M, Rs, T, L, cl = st[0][:5]
    danger = 1 if y is sol else max(1, min(5, round(1 + D / 14 + R.uniform(-.8, 1.4))))
    W('S', idx, y['name'], *(('%.5f' % c) for c in y['pos']), danger, cl)
    n = norm((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))) if y is not sol else (0, 0, 1); ex, ey = frame(n); hz = math.sqrt(L); off = (0., 0., 0.); sep0 = 1e9
    for k, q in enumerate(st):                               # companions: real separation if the catalogue has it, otherwise a likely one
        if k:
            if side(y['members'][k][0], y['pos']) > 1e-5 and k < len(y['members']): u_, w_ = y['members'][k][0], y['pos']; t_ = math.hypot(*w_) / math.hypot(*u_); v = tuple((a * t_ - b) * 63241 * AU for a, b in zip(u_, w_)); q_ = math.hypot(*v); v = tuple(c * min(1, 400 * AU / q_) for c in v)
            else: r = {'센타우루스자리 알파': 23.5, '시리우스': 20., '프로키온': 15.}.get(y['name'], R.uniform(12, 60)) * AU; t = R.uniform(0, 6.283); v = tuple(r * (math.cos(t) * a + math.sin(t) * b) for a, b in zip(ex, ey))
            sep0 = min(sep0, math.hypot(*v) / AU); off = v
        W('T', q[5], '%.4g' % q[0], '%.4g' % (q[1] * RS), round(q[2]), '%.4g' % q[3], *(g(c) for c in (off if k else (0, 0, 0))), *rgb(q[2]))
    bodies = []
    if y is sol:
        tex = dict(mercury=0, venus=1, earth=2, moon=3, mars=4, jupiter=5, saturn=6, uranus=7, neptune=8, pluto=9, ceres=10); kd = dict(mercury=ROCK, venus=VENUS, earth=OCEAN, moon=ROCK, mars=DESERT, jupiter=GAS, saturn=GAS, uranus=ICEGIANT, neptune=ICEGIANT, pluto=ICE, ceres=ROCK); order = ['mercury', 'venus', 'earth', 'moon', 'mars', 'ceres', 'jupiter', 'saturn', 'uranus', 'neptune', 'pluto']; num = {}
        teq = dict(mercury=440, venus=737, earth=288, moon=250, mars=210, ceres=168, jupiter=165, saturn=134, uranus=76, neptune=72, pluto=44)
        for b in order:
            q = snap[b]; ph = q['physical']; pos = tuple(c * 1e3 for c in q['position_km']); r = math.hypot(*pos); par = num['earth'] if b == 'moon' else -1; pole = ecl(radec(*POLE[b])); a = r if b != 'moon' else 3.844e8
            num[b] = len(bodies); bodies.append((pos, ph['mean_radius_km'] * 1e3)); planet(SOLKO[b], kd[b], par, pos, ph['mean_radius_km'] * 1e3, ph['gm_km3_s2'] * 1e9, teq[b], 0, 0, pole, ph['rotation_period_hours'], tex[b], (7.4e7, 1.4022e8) if b == 'saturn' else (0, 0), 1, a, 2 * math.pi * math.sqrt(a**3 / (GR * MS if b != 'moon' else ph['gm_km3_s2'] * 1e9 + 3.986e14)), '')
            for mn, ma, mr, mk in MOONS.get(b, []):
                x, z = frame(pole); t = R.uniform(0, 6.283); mp = tuple(c + ma * (math.cos(t) * u + math.sin(t) * w) for c, u, w in zip(pos, x, z)); mmu = GR * 4.19 * mr**3 * (3300 if mk in (ROCK, LAVA) else 1900); bodies.append((mp, mr))
                planet(mn, mk, num[b], mp, mr, mmu, teq[b] - 10, 0, 0, pole, 2 * math.pi * math.sqrt(ma**3 / (ph['gm_km3_s2'] * 1e9)) / 3600, -1, (0, 0), R.randrange(10**6), ma, 2 * math.pi * math.sqrt(ma**3 / (ph['gm_km3_s2'] * 1e9)), '')
    else:
        P = []
        for h, p in y['planets']:
            per = f(p['pl_orbper']); a = f(p['pl_orbsmax']); m = f(p['pl_bmasse']); r = f(p['pl_rade'])
            if a is None: a = (M * (per / 365.25)**2)**(1 / 3) if per else hz * 1.5
            if per is None: per = 365.25 * math.sqrt(a**3 / M)
            if r is None: r = radius_of(m) if m else 1.2
            if m is None: m = mass_of(r)
            T_ = f(p['pl_eqt']) or 278 * (L**.25) / math.sqrt(a); meas = bool(p['pl_rade']) and 'alculated' not in p['pl_rade_reflink']; P.append((a, per, m, r, T_, f(p['pl_orbeccen']) or 0., 0 if meas else 1, int(p['pl_controv_flag'] == '1'), (EX.get(h, h) + ' ' + p['pl_letter']), '%s %s' % (p['discoverymethod'], p['disc_year']))); found += 1
        lim = min(sep0 * .22, 40 * max(hz, .1))
        if len(P) < 5:                                       # and what nobody has found yet, filled in by rule
            a = max(.02, .055 * max(hz, M**.5) * R.uniform(.7, 1.6)); want = R.choice((1, 2, 2, 3, 3, 4, 5)) + (2 if M > .5 else 0) - (0 if cl != 'D' else 1); k = 0
            while k < want and a < lim:
                if all(abs(math.log(a / q[0])) > .42 for q in P):
                    T_ = 278 * L**.25 / math.sqrt(a); cold = a > 2.2 * hz; big = R.random() < (.55 if cold else .06) * min(1, M / .5 + .2); r = R.uniform(7, 12.5) if big else min(4.6, max(.3, R.lognormvariate(.15, .45) * (1.7 if cold and R.random() < .5 else 1))); m = mass_of(r); P.append((a, 365.25 * math.sqrt(a**3 / M), m, r, T_, min(.3, abs(R.gauss(0, .06))), 2, 0, '', '')); k += 1
                a *= R.uniform(1.45, 2.5)
        P.sort(); num = 0
        for a, per, m, r, T_, e, src, flag, name, note in P:
            num += 1; t = R.uniform(0, 6.283); tilt = norm(tuple(c + R.gauss(0, .025) for c in n)); x, z = frame(tilt); rr = a * AU * (1 - e * e) / (1 + e * math.cos(t)); pos = tuple(rr * (math.cos(t) * u + math.sin(t) * w) for u, w in zip(x, z)); k = kind(r, T_, R); pole = norm(tuple(c + R.gauss(0, .3) for c in tilt)); Rm = r * RE; mu = GR * m * ME
            ring = (Rm * R.uniform(1.3, 1.6), Rm * R.uniform(2., 2.6)) if k in (GAS, ICEGIANT) and R.random() < .35 else (0, 0); me = len(bodies); bodies.append((pos, Rm)); made += src == 2
            planet(name or f'{y["name"]} {num}행성', k, -1, pos, Rm, mu, T_, src, flag, pole, R.uniform(9, 40) if a > .15 * M else per * 24, -1, ring, R.randrange(10**6), a * AU, per * 86400, note)
            for j in range(R.choice((0, 0, 0, 1)) if r < 2 else R.choice((0, 1, 2, 3)) if r > 6 else R.choice((0, 0, 1))):
                ma = Rm * R.uniform(9, 14) * 1.9**j; mr = R.uniform(4e5, 2.4e6) * (1 if r > 2 else .7); u = R.uniform(0, 6.283); px, pz = frame(pole)
                if ma > a * AU * (m * ME / (3 * M * MS))**(1 / 3) * .4: break
                mp = tuple(c + ma * (math.cos(u) * p_ + math.sin(u) * q_) for c, p_, q_ in zip(pos, px, pz)); mk = kind(mr / RE, T_, R); bodies.append((mp, mr)); planet(f'{name or f"{num}행성"}의 {"첫째" if j == 0 else "둘째" if j == 1 else "셋째"} 달', mk, me, mp, mr, GR * 4.19 * mr**3 * 2500, T_, 2, 0, pole, 2 * math.pi * math.sqrt(ma**3 / mu) / 3600, -1, (0, 0), R.randrange(10**6), ma, 2 * math.pi * math.sqrt(ma**3 / mu), '')
    # places worth stopping at, on the sunny side. N kind: 0 harbour 1 wreck 2 distress call 3 raiders' den 4 strange signal
    def near(b, q): v = norm((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .5))); v = tuple(-c for c in v) if sum(c * w for c, w in zip(bodies[b][0], v)) > 0 else v; r = bodies[b][1] * q + 2e6; return tuple(c + r * w for c, w in zip(bodies[b][0], v))
    def site(k, name, pos, b): W('N', k, name, *(g(c) for c in pos), b)
    if y is sol: site(0, '지구 정박지', near(num['earth'], 2.2), num['earth']); site(0, '화성 정박지', near(num['mars'], 2.6), num['mars']); site(0, '타이탄 정박지', near(num['saturn'], 5.), num['saturn']); site(1, '버려진 순양함', near(num['ceres'], 9.), num['ceres']); site(3, '트로이 소행성군 소굴', near(num['jupiter'], 30.), num['jupiter'])
    else:
        main_b = [i for i, b in enumerate(bodies) if b[1] > 2.5e6] or list(range(len(bodies)))
        if bodies and (R.random() < .5 or D < 9): site(0, y['name'] + ' 정박지', near(b_ := R.choice(main_b), 2.4), b_)
        for j in range(R.choice((1, 2, 2, 3))):
            k = R.choices((1, 2, 3, 4), (3, 3, 2 + danger, 2))[0]; b_ = R.choice(main_b) if bodies else -1; pos = near(b_, R.uniform(3, 20)) if bodies else tuple(c * AU * hz for c in norm((R.gauss(0, 1), R.gauss(0, 1), .2)))
            site(k, {1: '버려진 함선', 2: '구조 신호', 3: '습격대 소굴', 4: '정체불명 신호'}[k], pos, b_)
open(OUT + '/galaxy.txt', 'w', encoding='utf8', newline='\n').write('\n'.join(out) + '\n')
def col(q): ci = q[2]; T = q[3] if len(q) > 3 else 4600 * (1 / (.92 * ci + 1.7) + 1 / (.92 * ci + .62)) if ci is not None else 6600; return rgb(T)
with open(OUT + '/stars.bin', 'wb') as h:
    for q in pts: h.write(struct.pack('<7f', *q[0], q[1], *col(q)))
sun_ = [((0., 0., 0.), 4.83, .656)]
with open(OUT + '/stars.bin', 'ab') as h:
    for q in sun_: h.write(struct.pack('<7f', *q[0], q[1], *col(q)))
print('systems', len(S), 'planets found', found, 'made', made, 'lines', len(out), 'stars in the sky', len(pts) + 1, 'kinds', collections.Counter(l.split('|')[2] for l in out if l[0] == 'P'), 'sites', collections.Counter(l.split('|')[1] for l in out if l[0] == 'N'))
N = [y['pos'] for y in S]; hop = {0: 0}; q = [0]
while q:
    i = q.pop(0)
    for j in range(len(N)):
        if j not in hop and math.dist(N[i], N[j]) <= 10: hop[j] = hop[i] + 1; q.append(j)
print('10 ly jumps reach', len(hop), 'of', len(S)); print([(y['name'], round(math.hypot(*y['pos']), 1), len(y['planets'])) for y in S[:14]], [y['name'] for y in S if '트라피' in y['name']])
