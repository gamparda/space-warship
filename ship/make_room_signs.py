"""Words and pictures on the walls of the rooms, all in one picture.   python make_room_signs.py ../game/godot -> textures/room/signs.png, signs.json next to this file"""
import sys, json, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
G = sys.argv[1]; SET = os.environ.get('PLAN', ''); W, H = 2048, 4096 if SET else 6144; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); R = {}; cx = cy = rowh = 0
def F(z, w=700): f = ImageFont.truetype(G + '/fonts/NotoSansKR.ttf', z); f.set_variation_by_axes([w]); return f
def put(name, w, h, draw, m=0.):
    """w x h points; m: width in metres"""
    global cx, cy, rowh
    if cx + w + 8 > W: cx = 0; cy += rowh + 8; rowh = 0
    assert cy + h <= H, name; t = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)); draw(ImageDraw.Draw(t), w * 2, h * 2, t); im.paste(t.resize((w, h), Image.LANCZOS), (cx, cy)); R[name] = [cx / W, cy / H, (cx + w) / W, (cy + h) / H, m, m * h / w]; cx += w + 8; rowh = max(rowh, h)
IV, BK, OR, RD, GN = (232, 229, 218, 255), (24, 25, 27, 255), (222, 112, 28, 255), (196, 40, 28, 255), (40, 142, 92, 255)
def man(d, x, y, s, c, skirt=False):
    d.ellipse((x - s * .13, y - s * .5, x + s * .13, y - s * .24), fill=c)
    if skirt: d.polygon([(x - s * .10, y - s * .20), (x + s * .10, y - s * .20), (x + s * .24, y + s * .20), (x - s * .24, y + s * .20)], fill=c)
    else: d.rounded_rectangle((x - s * .17, y - s * .20, x + s * .17, y + s * .16), s * .06, fill=c)
    for k in (-1, 1):
        d.rounded_rectangle((x + k * s * .085 - s * .06, y + s * .12, x + k * s * .085 + s * .06, y + s * .5), s * .05, fill=c); d.line((x + k * s * .16, y - s * .15, x + k * s * (.30 if skirt else .235), y + s * .14), fill=c, width=int(s * .085))
def plate(bg, r=.08): return lambda d, w, h: d.rounded_rectangle((2, 2, w - 3, h - 3), int(h * r), fill=bg)
def words(lines, bg=None, ink=BK, z=.5, w8=700, left=False):
    def f(d, w, h, t):
        if bg: plate(bg)(d, w, h)
        n = len(lines); y = h * (.5 - .5 * sum(l[1] for l in lines) * 1.25)
        for s, k in lines: fo = F(int(h * k), w8); y += h * k * .625; d.text((h * .3 if left else w / 2, y), s, ink, fo, 'lm' if left else 'mm'); y += h * k * .625
    return f
def wc(d, w, h, t): plate(OR)(d, w, h); man(d, w * .20, h * .5, h * .70, IV, True); d.line((w * .315, h * .16, w * .315, h * .84), fill=IV, width=8); man(d, w * .43, h * .5, h * .70, IV); d.text((w * .76, h * .40), '화장실', IV, F(int(h * .30), 800), 'mm'); d.text((w * .76, h * .72), '3층 · 공용', IV, F(int(h * .15), 500), 'mm')
def arrow(txt, right):
    def f(d, w, h, t):
        plate(BK, .12)(d, w, h); k = 1 if right else -1; x = w * (.88 if right else .12); y = h / 2; s = h * .24; d.line((x - k * s * 1.2, y, x + k * s * .5, y), fill=OR, width=int(h * .10)); d.polygon([(x + k * s, y), (x + k * s * .1, y - s * .75), (x + k * s * .1, y + s * .75)], fill=OR); d.text((w * (.44 if right else .56), y), txt, IV, F(int(h * .46), 700), 'mm')
    return f
def note(lines, bg, tilt=0):
    def f(d, w, h, t):
        d.rectangle((6, 6, w - 7, h - 7), fill=bg); n = len(lines)
        for i, s in enumerate(lines): d.text((w * .5, h * (.5 + (i - (n - 1) / 2) * .22)), s, (32, 38, 70, 255), F(int(h * .155), 400), 'mm')
        d.rectangle((w * .36, 0, w * .64, h * .09), fill=(214, 205, 170, 200))
    return f
def wash(d, w, h, t):
    plate(IV, .04)(d, w, h); d.rectangle((0, 0, w, h * .17), fill=OR); d.text((w / 2, h * .085), '손 씻기 30초', IV, F(int(h * .095), 800), 'mm'); T = ['물을 적신다', '비누를 묻힌다', '손등까지 문지른다', '헹구고 말린다']
    for i, s in enumerate(T): y = h * (.28 + i * .175); d.ellipse((w * .08, y - h * .055, w * .08 + h * .11, y + h * .055), fill=BK); d.text((w * .08 + h * .055, y), str(i + 1), IV, F(int(h * .07), 800), 'mm'); d.text((w * .08 + h * .15, y), s, BK, F(int(h * .062), 500), 'lm')
    d.text((w / 2, h * .94), '승무원 보건 규정 12항', (110, 108, 100, 255), F(int(h * .04), 400), 'mm')
def stripes(d, w, h, t):
    for i in range(-2, 40): d.polygon([(i * h, h), (i * h + h * .5, h), (i * h + h * 1.5, 0), (i * h + h, 0)], fill=(232, 168, 20, 255)); d.polygon([(i * h + h * .5, h), (i * h + h, h), (i * h + h * 2, 0), (i * h + h * 1.5, 0)], fill=BK)
def slip(d, w, h, t):
    d.polygon([(w / 2, h * .12), (w * .92, h * .80), (w * .08, h * .80)], outline=BK, width=18); d.ellipse((w * .50, h * .28, w * .58, h * .355), fill=BK); d.line([(w * .54, h * .38), (w * .46, h * .53), (w * .60, h * .60), (w * .66, h * .72)], fill=BK, width=24, joint='curve'); d.line([(w * .46, h * .53), (w * .36, h * .68)], fill=BK, width=24); d.line([(w * .53, h * .40), (w * .68, h * .47)], fill=BK, width=18); d.text((w / 2, h * .90), '미끄럼 주의', BK, F(int(h * .095), 800), 'mm')
def smear(seed, kind):
    def f(d, w, h, t):
        import random; r = random.Random(seed)
        for _ in range(34 if kind == 'drip' else 60):
            if kind == 'drip': x = r.gauss(w / 2, w * .17); l = h * r.uniform(.2, .95) * max(.2, 1 - abs(x - w / 2) / w * 2); d.line((x, 0, x + r.uniform(-6, 6), l), fill=(118, 84, 44, r.randint(8, 34)), width=r.randint(4, 26))
            else: x, y, q = r.gauss(w / 2, w * .14), r.gauss(h / 2, h * .14), r.uniform(.03, .2) * w; d.ellipse((x - q, y - q * .7, x + q, y + q * .7), fill=(74, 62, 44, r.randint(5, 20)))
        t.paste(t.filter(ImageFilter.GaussianBlur(10 if kind == 'drip' else 22)))
    return f
put('wc', 620, 250, wc, .62); put('deck', 520, 130, words([('3층  지휘 · 동력', .52)], None, OR, w8=900), 1.5); put('toward_wc', 430, 104, arrow('화장실', True), .52); put('toward_bridge', 430, 104, arrow('함교', False), .52)
put('wash', 300, 400, wash, .30); put('slip', 240, 330, slip, .24); put('note1', 210, 180, note(['3번 칸', '물 약함!', '-정비반-'], (246, 226, 120, 255)), .105); put('note2', 210, 180, note(['컵 가져간 사람', '돌려주세요 ㅠㅠ'], (188, 220, 236, 255)), .105); put('note3', 260, 150, note(['전투 배치 중엔', '참으세요'], (246, 200, 186, 255)), .14)
for i in range(1, 7): put('n%d' % i, 90, 90, words([(str(i), .8)], None, IV, w8=800), .09)
put('free', 150, 46, words([('비어 있음', .62)], GN, IV), .075); put('busy', 150, 46, words([('사용 중', .62)], RD, IV), .075)
put('stripes', 900, 60, stripes, 1.35); put('closed', 560, 170, words([('정비 통로', .36), ('출입 통제', .24)], (232, 168, 20, 255), BK, w8=800), .56); put('store', 330, 100, words([('청소 도구', .5)], BK, IV), .30)
put('drip1', 200, 280, smear(1, 'drip'), .36); put('drip2', 200, 280, smear(5, 'drip'), .30); put('spot1', 280, 220, smear(2, 'spot'), .75); put('spot2', 280, 220, smear(9, 'spot'), .55)
put('push', 150, 60, words([('누르세요', .52)], None, BK, w8=600), .07); put('drink', 330, 90, words([('마시는 물 아님', .46)], (40, 96, 160, 255), IV), .15); put('alarm', 420, 90, words([('전투 경보', .56)], RD, IV, w8=800), .34); put('pipe1', 330, 70, words([('◀  재생수', .62)], (52, 128, 84, 255), IV), .26); put('pipe2', 330, 70, words([('온수  ▶', .62)], (188, 52, 34, 255), IV), .26); put('id', 380, 90, words([('W-03-19   배수 펌프', .42)], IV, BK, w8=600), .20)
# ------------------------------------------------------------------ the rules of every room, names for doors and direction boards, deck names, maps
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = sys.argv[:1]
import re
if SET == '_dd': from plan_dd import KOR, NAMES, ROOMS, rects, TOWER, TW, SW, X0, Z0; FACTS = {}
elif SET: from plan_kit import SW; P = __import__('plan' + SET).P; KOR, NAMES, ROOMS, rects, TOWER, TW, X0, Z0, FACTS = P.KOR, P.NAMES, P.ROOMS, P.rects, {}, P.TW, P.X0, P.Z0, {}
else: from deck_plan import KOR, NAMES, ROOMS, F as FACTS, rects, GRID, mid, TOWER, X0, Z0
YL = (232, 168, 20, 255); LINE = [(70, 150, 214, 255), (92, 178, 104, 255), (226, 124, 36, 255), (196, 84, 140, 255), (96, 116, 220, 255)]; TOP = 5
if SET: LINE[1:4] = {'_dd': (LINE[1], (70, 196, 190, 255), (232, 178, 44, 255)), '_ca': ((92, 148, 226, 255), (232, 132, 44, 255), (222, 78, 58, 255)), '_sn': ((150, 176, 92, 255), (214, 74, 56, 255), (226, 184, 62, 255)), '_st': ((206, 130, 190, 255), (60, 196, 200, 255), (242, 176, 44, 255)), '_cv': ((70, 190, 140, 255), (74, 150, 226, 255), (240, 160, 40, 255))}[SET]; TOP = 4
WARN = re.compile('위험|고압|고전압|엄금|주의|감압|수술 중|고온|방사'); RULE = re.compile('말 것|마시오|금지|착용|확인|시오|것$|조용|정숙|취침|주세요|제자리|고리에|돌리|보관|챙|반납|서명|닫|먼저|10분|집결|한 컵|30초|규정|유지|문의|가까이|지킨다|나갑니다|고치나요|쓴 뒤')
def rule(txt, bg, ink, edge):
    def f(d, w, h, t):
        plate(edge, .10)(d, w, h); q = int(h * .055); d.rounded_rectangle((q, q, w - q, h - q), int(h * .07), fill=bg); x = h * .34
        if edge != bg and WARN.search(txt): d.polygon([(h * .5, h * .20), (h * .82, h * .78), (h * .18, h * .78)], outline=ink, width=int(h * .06)); d.text((h * .5, h * .585), '!', ink, F(int(h * .36), 900), 'mm'); x = h * .98
        z = h * .40; f_ = F(int(z), 700)
        while d.textlength(txt, f_) > w - x - h * .25: z *= .95; f_ = F(int(z), 700)
        d.text(((x + w - h * .2) / 2, h * .5), txt, ink, f_, 'mm')
    return f
RULES = {}
for slug, o in FACTS.items():
    L = [re.sub(r'\s*\([^)]*\)', '', str(q)).strip() for q in o['wish']]; L = [q for q in L if (RULE.search(q) or WARN.search(q)) and len(q) < 30][:4]
    for i, q in enumerate(L):
        w = min(420, 60 + 21 * len(q) + (60 if WARN.search(q) else 0)); st = (YL, BK, BK) if WARN.search(q) or '말' in q and i % 2 else (IV, BK, BK) if i % 2 else (BK, IV, IV); put('w_%s_%d' % (slug, i), w, 66, rule(q, *st), .0024 * w)
    RULES[slug] = len(L)
def name(txt, ink=IV, z=.60):
    def f(d, w, h, t): d.text((h * .1, h * .5), txt, ink, F(int(h * z), 700), 'lm')
    return f
for slug, q in KOR.items(): w = int(F(36).getlength(q)) + 14; put('r_' + slug, w, 60, name(q), w * .0023)
for r in ROOMS: put('no_' + r['slug'], 120, 66, words([('%d-%02d' % (TOP - r['deck'], [q['slug'] for q in ROOMS if q['deck'] == r['deck']].index(r['slug']) + 1), .52)], None, LINE[r['deck']], w8=800), .12 * 2.1)
def ar(k):
    def f(d, w, h, t):
        c, s = w / 2, h * .32; P = [(-1.1, -.22), (.15, -.22), (.15, -.72), (1.05, 0), (.15, .72), (.15, .22), (-1.1, .22)]; m = dict(r=(1, 0), l=(-1, 0), u=(0, -1), d=(0, 1))[k]; d.polygon([(c + s * (x * m[0] - y * m[1]), h / 2 + s * (x * m[1] + y * m[0])) for x, y in P], fill=IV)
    return f
for k in 'rlud': put('a_' + k, 66, 66, ar(k), .14)
for d, n in enumerate(NAMES):
    if not n: continue
    put('deck%d' % d, 700, 150, words([(n, .52)], None, LINE[d], w8=900), 2.1); put('num%d' % d, 230, 300, words([(str(TOP - d), .84)], None, LINE[d], w8=900), .62)
def chart(k):
    def f(d, w, h, t):
        plate((14, 20, 26, 255), .03)(d, w, h); mx, mz, mw = json.load(open(HERE + '/deck_plan%s.json' % SET, encoding='utf8'))['decks'][k].get('map', (X0 - 1, Z0 - 1, 146.)); s = (w - 40) / mw; T = lambda x, z: (20 + (x - mx) * s, h * .115 + (z - mz) * s); d.text((30, h * .055), NAMES[k], LINE[k], F(int(h * .062), 800), 'lm')
        for a, b, c, e, _ in rects(k): d.rectangle((*T(a, c), *T(b, e)), fill=(92, 112, 126, 255))
        if not SET: d.rectangle((*T(-68, -14), *T(-40, 14)), fill=(112, 58, 22, 255)); d.text(T(-54, 0), '원자로실', IV, F(int(h * .036), 600), 'mm')
        if k == 2 and not SET: d.rectangle((*T(-1.9, -8.5), *T(18.7, 8.5)), fill=(28, 104, 140, 255)); d.text(T(8, 0), '함교', IV, F(int(h * .036), 600), 'mm')
        for r in ROOMS:
            if r['deck'] != k: continue
            x0, y0, x1, y1 = r['rect']; a, b = T(X0 + x0 * 6 + .5, Z0 + y0 * 6 + .5), T(X0 + x1 * 6 - .5, Z0 + y1 * 6 - .5); d.rectangle((*a, *b), fill=tuple(int(q * .42) for q in LINE[k][:3]) + (255,)); q = KOR[r['slug']]; z = h * .034; fo = F(int(z), 600)
            if d.textlength(q, fo) > b[0] - a[0] - 8 and ' ' in q: u = q.rsplit(' ', 1); [d.text(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + (i - .5) * z * 1.1), v, IV, F(int(z * .9), 600), 'mm') for i, v in enumerate(u)]
            else: d.text(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), q, IV, fo if d.textlength(q, fo) < b[0] - a[0] else F(int(z * .74), 600), 'mm')
            c = T(*r['door']); d.ellipse((c[0] - 7, c[1] - 7, c[0] + 7, c[1] + 7), fill=(255, 176, 96, 255))
        for t_ in TW if SET else []: q_ = 2.8 if t_['side'] == 'd' else -2.8; m = T(t_['at'][0], t_['at'][1] + q_); d.rectangle((m[0] - s * SW, m[1] - s * 2.8, m[0] + s * SW, m[1] + s * 2.8), fill=(38, 120, 82, 255)); d.text(m, '계단', IV, F(int(h * .027), 600), 'mm')
        for (x, y), (c, n) in TOWER.items(): m = T(*mid(x, y)); d.rectangle((m[0] - s * 2.6, m[1] - s * 2.6, m[0] + s * 2.6, m[1] + s * 2.6), fill=(38, 120, 82, 255) if c == 'S' else (36, 100, 152, 255)); d.text(m, '계단' if c == 'S' else '승강', IV, F(int(h * .027), 600), 'mm')
    return f
for d in range(5):
    if NAMES[d]: put('map%d' % d, 1000, 520, chart(d), 1.5)
put('here', 170, 50, words([('현위치', .62)], RD, IV, w8=800), .16); put('glow', 40, 40, lambda d, w, h, t: d.rectangle((0, 0, w, h), fill=(190, 226, 150, 255)), .05); put('crawl', 420, 96, rule('환기구 · 기어서 통과', BK, IV, YL), .60); put('hydrant', 300, 96, words([('소화전', .56)], RD, IV, w8=800), .42); put('panelhv', 420, 96, rule('고전압 · 접근 주의', YL, BK, BK), .60); put('quiet', 420, 96, rule('소등 뒤 조용히', BK, IV, IV), .60); put('muster', 420, 96, rule('집결 위치', (40, 142, 92, 255), IV, IV), .60); put('hold', 420, 96, rule('경보 때 손잡이를 잡으시오', YL, BK, BK), .60); put('liftpanel', 200, 420, lambda d, w, h, t: [plate((36, 38, 42, 255), .04)(d, w, h)] + [(d.ellipse((w * .28, h * (.06 + i * .18), w * .28 + h * .145, h * (.06 + i * .18) + h * .145), fill=LINE[i]), d.text((w * .28 + h * .0725, h * (.06 + i * .18) + h * .07), str(5 - i), IV, F(int(h * .09), 800), 'mm')) for i in range(5)], .20)
im.save(G + '/textures/room/signs%s.png' % SET); json.dump(R, open(HERE + '/room_signs%s.json' % SET, 'w')); SET or json.dump(RULES, open(HERE + '/room_rules.json', 'w')); print(len(R), 'signs, used rows', cy + rowh, 'rules', sum(RULES.values()))
