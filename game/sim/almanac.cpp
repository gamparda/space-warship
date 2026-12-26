#include "almanac.h"
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <cstring>

namespace {
constexpr double RE = 6.371e6, RS = 6.957e8, AU = 1.495978707e11, GR = 6.6743e-11, MS = 1.98841e30, INF = 1e300;
// what can be asked of a place
enum Q {
    // the world we are over
    KIND, MOON, RING, R, TEMP, RHO, GRAV, MASS, SURE, ORBIT, YEAR, MOONS, SISTERS, PKIND, PRING, LOW,
    // the star we are at
    SCLS, STEMP, SR, SMASS, SECOND, NEAR,
    // the system
    SYS, CAT, SUNS, SUNTEMP, SUNR, SUNCLS, OUT, LY,
    // what the ship has done so far
    FOLD, HARD, HARBOURS, SYSTEMS, SIGNALS
};
enum Cls { C_O = 1, C_B, C_A, C_F, C_G, C_K, C_M, C_BROWN, C_WD, C_PSR, C_NS, C_BH };
struct Term { Q q; double lo, hi; };
struct Rule { char on; int pay; const char* names; const char* cls; std::vector<Term> want; };      // on: b a world, s a star, p the place, d a deed. names: of the world (b) or the system (s, p), with | between. cls: part of the spectral class

int cls(const Star& s) {
    if (s.cls == "BH") return C_BH;
    if (s.cls == "PSR") return C_PSR;
    if (s.cls == "NS") return C_NS;
    if ((!s.cls.empty() && s.cls[0] == 'D') || s.cls == "백색왜성") return C_WD;
    return s.temp < 2300 ? C_BROWN : s.temp < 3900 ? C_M : s.temp < 5300 ? C_K : s.temp < 6000 ? C_G : s.temp < 7300 ? C_F : s.temp < 10000 ? C_A : s.temp < 30000 ? C_B : C_O;
}
bool ringed(const Body& b) { return b.stop > (b.r < 1.4e7 ? std::max(b.r * .33, 3e5) : b.r * .6) * 1.02; }      // the drive keeps clear of the rings
double round_(const StarSystem& s, const Body& b) { return b.parent >= 0 ? len(b.pos - s.bodies[b.parent].pos) : len(b.pos); }
bool named(const char* list, const std::string& n) {
    for (const char* p = list; *p;) { const char* e = std::strchr(p, '|'); size_t l = e ? size_t(e - p) : std::strlen(p); if (n.size() == l && !n.compare(0, l, p, l)) return true; p += l + (e != nullptr); }
    return false;
}
double value(const Galaxy& G, const Gaze& g, Q q) {
    const StarSystem& s = G.sys[g.sys]; const Star& sun = s.stars[0];
    if (q <= LOW) {
        const Body& b = s.bodies[g.body]; const Body* p = b.parent >= 0 ? &s.bodies[b.parent] : nullptr; double a = round_(s, b);
        switch (q) {
            case KIND: return b.kind;
            case MOON: return p != nullptr;
            case RING: return ringed(b);
            case R: return b.r / RE;
            case TEMP: return b.temp;
            case RHO: return b.mu / GR / (4.18879 * b.r * b.r * b.r) / 1000;
            case GRAV: return b.mu / (b.r * b.r) / 9.80665;
            case MASS: return b.mu / 3.986e14;
            case SURE: return b.src < 2 && !b.flag;                                      // somebody has really found it
            case ORBIT: return a / AU;
            case YEAR: return 6.2831853 * std::sqrt(a * a * a / (p ? p->mu : GR * sun.mass * MS)) / 86400;
            case MOONS: { int n = 0; for (auto& o : s.bodies) n += o.parent == g.body; return n; }
            case SISTERS: { int n = 0; for (auto& o : s.bodies) n += o.parent < 0; return n; }
            case PKIND: return p ? p->kind : -1;
            case PRING: return p && ringed(*p);
            default: return g.alt / b.stop;
        }
    }
    if (q <= NEAR) {
        const Star& t = s.stars[g.star];
        switch (q) {
            case SCLS: return cls(t);
            case STEMP: return t.temp;
            case SR: return t.r / RS;
            case SMASS: return t.mass;
            case SECOND: return g.star;
            default: return g.starAlt / t.r;
        }
    }
    switch (q) {
        case SYS: return g.sys;
        case CAT: return s.cat;
        case SUNS: return double(s.stars.size());
        case SUNTEMP: return sun.temp;
        case SUNR: return sun.r / RS;
        case SUNCLS: return cls(sun);
        case OUT: return g.out / AU;
        case LY: return len(s.at);
        default: return -INF;
    }
}
// What is known of the solar system does not count, but for what it is famous for: AWAY
const Term AWAY{SYS, 1, INF}, WORLD{MOON, 0, 0}, STONY{KIND, 0, 5}, BIG{KIND, 6, 8}, ISMOON{MOON, 1, 1}, HERE{CAT, 0, 0};
Term is(Q q, double v) { return {q, v, v}; }
Term over(Q q, double v) { return {q, v, INF}; }
Term under(Q q, double v) { return {q, -INF, v}; }

const std::vector<Rule>& rules() {
    static const std::vector<Rule> T = {
        // ------------------------------------------------ 0 stars
        {'s', 30, nullptr, nullptr, {is(SCLS, C_M), under(SR, .7), HERE}},
        {'s', 30, nullptr, nullptr, {is(SCLS, C_K), under(SR, 1.2), HERE}},
        {'s', 30, nullptr, nullptr, {is(SCLS, C_G), under(SR, 1.6), HERE}},
        {'s', 60, nullptr, nullptr, {is(SCLS, C_F), {SR, .9, 2.2}, HERE}},
        {'s', 80, nullptr, nullptr, {is(SCLS, C_A), over(SMASS, 1.4), HERE}},
        {'s', 140, nullptr, nullptr, {is(SCLS, C_B), over(SMASS, 2)}},
        {'s', 180, nullptr, nullptr, {is(SCLS, C_O)}},
        {'s', 140, nullptr, nullptr, {{STEMP, 3900, 5300}, over(SR, 8)}},
        {'s', 100, nullptr, "IV", {{STEMP, 4600, 6200}, {SR, 1.8, 7}, HERE}},
        {'s', 60, nullptr, "e", {is(SCLS, C_M), under(SR, .8), HERE}},
        {'s', 100, nullptr, "sd", {HERE}},
        {'s', 220, nullptr, nullptr, {is(SCLS, C_BROWN)}},
        {'s', 100, nullptr, nullptr, {{STEMP, 2300, 2850}, under(SR, .2)}},
        {'s', 60, nullptr, nullptr, {over(SECOND, 1), HERE}},
        {'s', 100, nullptr, nullptr, {over(SUNS, 3), HERE}},
        // ------------------------------------------------ 1 worlds with ground
        {'b', 40, nullptr, nullptr, {AWAY, WORLD, is(KIND, 0)}},
        {'b', 40, nullptr, nullptr, {AWAY, WORLD, is(KIND, 3)}},
        {'b', 50, nullptr, nullptr, {AWAY, WORLD, is(KIND, 2)}},
        {'b', 70, nullptr, nullptr, {AWAY, WORLD, is(KIND, 1)}},
        {'b', 40, nullptr, nullptr, {AWAY, WORLD, is(KIND, 5)}},
        {'b', 40, nullptr, nullptr, {AWAY, WORLD, is(KIND, 4)}},
        {'b', 60, nullptr, nullptr, {AWAY, WORLD, STONY, {R, 1.5, 1.9}}},
        {'b', 80, nullptr, nullptr, {AWAY, WORLD, STONY, under(R, .5)}},
        {'b', 220, nullptr, nullptr, {AWAY, WORLD, STONY, over(RHO, 8), is(SURE, 1), HERE}},
        {'b', 120, nullptr, nullptr, {AWAY, WORLD, is(KIND, 2), {R, .9, 1.1}, {TEMP, 250, 300}}},
        {'b', 50, nullptr, nullptr, {AWAY, WORLD, STONY, under(YEAR, 10), is(SUNCLS, C_M)}},
        {'b', 80, "프록시마 b", nullptr, {}},
        {'b', 150, nullptr, nullptr, {AWAY, WORLD, STONY, is(SUNCLS, C_WD)}},
        {'b', 70, nullptr, nullptr, {AWAY, WORLD, STONY, over(SUNS, 2), HERE}},
        {'b', 180, nullptr, nullptr, {AWAY, WORLD, STONY, under(YEAR, 1)}},
        // ------------------------------------------------ 2 giants
        {'b', 40, nullptr, nullptr, {AWAY, WORLD, is(KIND, 6)}},
        {'b', 150, nullptr, nullptr, {AWAY, WORLD, is(KIND, 7)}},
        {'b', 50, nullptr, nullptr, {AWAY, WORLD, is(KIND, 8), over(R, 3)}},
        {'b', 40, nullptr, nullptr, {AWAY, WORLD, is(KIND, 8), under(R, 2.6)}},
        {'b', 60, nullptr, nullptr, {WORLD, is(KIND, 6), is(RING, 1)}},
        {'b', 60, nullptr, nullptr, {AWAY, WORLD, is(KIND, 8), is(RING, 1)}},
        {'b', 160, nullptr, nullptr, {AWAY, WORLD, BIG, over(MASS, 950)}},
        {'b', 180, nullptr, nullptr, {AWAY, WORLD, BIG, under(RHO, .5)}},
        {'b', 90, nullptr, nullptr, {AWAY, WORLD, is(KIND, 6), under(TEMP, 60)}},
        {'b', 80, nullptr, nullptr, {AWAY, WORLD, is(KIND, 6), {TEMP, 220, 300}}},
        {'b', 80, nullptr, nullptr, {AWAY, WORLD, is(KIND, 6), over(MOONS, 3)}},
        {'b', 120, nullptr, nullptr, {AWAY, WORLD, BIG, over(ORBIT, 60)}},
        {'b', 60, nullptr, nullptr, {AWAY, WORLD, is(KIND, 6), is(SUNCLS, C_M), HERE}},
        {'b', 120, "GJ 876 b|GJ 876 c|GJ 876 e", nullptr, {}},
        {'b', 120, nullptr, nullptr, {AWAY, WORLD, is(KIND, 8), over(TEMP, 800)}},
        // ------------------------------------------------ 3 moons and odd ones
        {'b', 40, nullptr, nullptr, {AWAY, ISMOON, is(PKIND, 6)}},
        {'b', 50, nullptr, nullptr, {AWAY, ISMOON, is(KIND, 4)}},
        {'b', 100, nullptr, nullptr, {ISMOON, is(KIND, 1)}},
        {'b', 60, nullptr, nullptr, {ISMOON, is(PRING, 1), AWAY}},
        {'b', 60, nullptr, nullptr, {AWAY, ISMOON, {PKIND, 0, 5}}},
        {'b', 80, nullptr, nullptr, {AWAY, ISMOON, over(R, .3)}},
        {'b', 60, nullptr, nullptr, {ISMOON, under(R, .055)}},
        {'b', 80, "타이탄", nullptr, {}},
        {'b', 80, "유로파|엔셀라두스", nullptr, {}},
        {'b', 300, "드라우그|폴터가이스트|포베토르", nullptr, {}},
        {'b', 180, nullptr, nullptr, {is(CAT, 3)}},
        {'b', 180, nullptr, nullptr, {is(CAT, 4)}},
        {'b', 300, nullptr, nullptr, {is(CAT, 5)}},
        {'b', 160, nullptr, nullptr, {WORLD, over(SUNR, 8), HERE}},
        {'b', 80, nullptr, nullptr, {AWAY, WORLD, over(SISTERS, 7)}},
        // ------------------------------------------------ 4 dead stars
        {'s', 60, nullptr, nullptr, {is(SCLS, C_WD), HERE}},
        {'s', 80, nullptr, "DA", {HERE}},
        {'s', 80, nullptr, "DC", {HERE}},
        {'s', 100, nullptr, "DQ", {HERE}},
        {'s', 120, nullptr, "DZ", {HERE}},
        {'s', 120, "글리제 1087|글리제 742", "P", {is(SCLS, C_WD)}},
        {'s', 100, "시리우스", nullptr, {is(SCLS, C_WD)}},
        {'s', 150, nullptr, nullptr, {is(SCLS, C_PSR)}},
        {'s', 200, "화가자리 펄서|최초의 밀리초 펄서|가장 빠른 펄서|J0740+6620|검은 과부 펄서|육분의자리 AY|J0711-6830", nullptr, {is(SCLS, C_PSR)}},
        {'s', 260, "마그네타 SGR 1806-20|은하 중심 마그네타", nullptr, {is(SCLS, C_PSR)}},
        {'s', 220, "게 펄서|돛자리 펄서|3C 58 펄서|우주의 손 펄서|대마젤란 펄서", nullptr, {is(SCLS, C_PSR)}},
        {'s', 200, "느린 펄서 J0901|J0250+5854|가장 어두운 펄서", nullptr, {is(SCLS, C_PSR)}},
        {'s', 260, "쌍둥이 펄서|헐스-테일러 펄서", nullptr, {{SCLS, C_PSR, C_NS}}},
        {'s', 240, "리치", nullptr, {is(SCLS, C_PSR)}},
        {'s', 240, "검은 과부 펄서|육분의자리 AY", nullptr, {is(SCLS, C_WD)}},
        // ------------------------------------------------ 5 black holes and quasars
        {'s', 160, nullptr, nullptr, {is(SCLS, C_BH), is(CAT, 1)}},
        {'s', 180, nullptr, nullptr, {is(CAT, 1), over(SUNS, 2), under(SCLS, C_M)}},
        {'s', 200, "외뿔소자리 V616", nullptr, {is(SCLS, C_BH)}},
        {'s', 200, "백조자리 V404", nullptr, {is(SCLS, C_BH)}},
        {'s', 240, "GRS 1915+105", nullptr, {is(SCLS, C_BH)}},
        {'s', 220, nullptr, nullptr, {is(SCLS, C_BH), under(SMASS, 5)}},
        {'s', 220, nullptr, nullptr, {is(SCLS, C_BH), {SMASS, 11, 1000}}},
        {'s', 320, "궁수자리 A*", nullptr, {is(SCLS, C_BH)}},
        {'s', 380, "처녀자리 A* (M87)", nullptr, {is(SCLS, C_BH)}},
        {'p', 260, nullptr, nullptr, {is(CAT, 6), over(LY, 1.5e9)}},
        {'p', 300, "3C 273", nullptr, {}},
        {'p', 320, "쌍둥이 퀘이사|아인슈타인 십자가", nullptr, {}},
        {'p', 320, "3C 279|3C 454.3|도마뱀자리 BL|마카리안 421|마카리안 501|PKS 2155-304|CTA 102", nullptr, {}},
        {'s', 400, nullptr, nullptr, {is(SCLS, C_BH), over(SMASS, 9.9e9)}},
        {'p', 400, "J0313-1806|ULAS J1342+0928|ULAS J1120+0641", nullptr, {}},
        // ------------------------------------------------ 6 nebulae, clusters, galaxies
        {'p', 140, "오리온 대성운|불꽃성운|독수리성운|석호성운|오메가성운|장미성운|북아메리카성운|캘리포니아성운|불타는 별 성운|삼엽성운|용골자리 성운|전쟁과 평화 성운|독거미성운", nullptr, {}},
        {'p', 140, "붓꽃성운|M78|마녀머리성운", nullptr, {}},
        {'p', 140, "말머리성운|석탄자루성운", nullptr, {}},
        {'p', 140, "고리성운|아령성운|나선성운|고양이눈성운|올빼미성운|에스키모성운|나비성운|토성성운|남쪽고리성운", nullptr, {}},
        {'p', 160, "베일성운|해파리성운", nullptr, {}},
        {'p', 160, "거품성운|초승달성운", nullptr, {}},
        {'p', 120, "플레이아데스성단|히아데스성단|프레세페성단|페르세우스 이중성단|보석상자성단|야생오리성단|프톨레마이오스성단|남쪽 플레이아데스|M67", nullptr, {}},
        {'p', 180, "오메가 센타우리|큰부리새자리 47|헤르쿨레스 대성단|M3|M5|M15|M4|M22", nullptr, {}},
        {'p', 160, "플레이아데스성단", nullptr, {}},
        {'p', 240, "대마젤란은하|소마젤란은하", nullptr, {}},
        {'p', 260, "안드로메다은하", nullptr, {}},
        {'p', 260, "삼각형자리 은하|소용돌이은하|바람개비은하|보데은하|솜브레로은하|조각가자리 은하|남쪽바람개비은하|검은눈은하|해바라기은하|M77|불꽃놀이은하", nullptr, {}},
        {'p', 280, "센타우루스자리 A|페르세우스자리 A", nullptr, {}},
        {'p', 280, "시가은하", nullptr, {}},
        {'p', 300, "더듬이은하", nullptr, {}},
        // ------------------------------------------------ 7 firsts
        {'d', 30, nullptr, nullptr, {over(FOLD, .001)}},
        {'d', 100, nullptr, nullptr, {over(FOLD, 1000)}},
        {'d', 200, nullptr, nullptr, {over(FOLD, 1e6)}},
        {'d', 400, nullptr, nullptr, {over(FOLD, 1e10)}},
        {'d', 150, nullptr, nullptr, {over(HARD, 5)}},
        {'d', 150, nullptr, nullptr, {over(HARBOURS, 10)}},
        {'d', 300, nullptr, nullptr, {over(HARBOURS, 25)}},
        {'d', 250, nullptr, nullptr, {over(SYSTEMS, 50)}},
        {'d', 150, nullptr, nullptr, {over(SIGNALS, 3)}},
        {'b', 150, nullptr, nullptr, {over(TEMP, 1400)}},
        {'b', 150, nullptr, nullptr, {under(TEMP, 30)}},
        {'b', 150, nullptr, nullptr, {over(GRAV, 4)}},
        {'b', 100, nullptr, nullptr, {under(LOW, .5)}},
        {'s', 350, nullptr, nullptr, {is(SCLS, C_BH), under(NEAR, 9)}},
        {'p', 120, nullptr, nullptr, {over(OUT, 100), HERE}},
    };
    return T;
}
bool fits(const Galaxy& G, const Rule& r, const Gaze& g) {
    if (g.sys < 0 || g.sys >= int(G.sys.size())) return false;
    const StarSystem& s = G.sys[g.sys]; if (s.stars.empty()) return false;
    if (r.on == 'b' && (g.body < 0 || g.body >= int(s.bodies.size()))) return false;
    if (r.on == 's' && (g.star < 0 || g.star >= int(s.stars.size()))) return false;
    if (r.names && !named(r.names, r.on == 'b' ? s.bodies[g.body].name : s.name)) return false;
    if (r.cls && r.on == 's') {
        const std::string& c = s.stars[g.star].cls; size_t l = std::strlen(r.cls);
        if (r.cls[0] == 'D' || !std::strcmp(r.cls, "sd") ? c.compare(0, l, r.cls) != 0 : c.find(r.cls) == std::string::npos) return false;
    }
    for (auto& t : r.want) { double v = value(G, g, t.q); if (!(v >= t.lo && v <= t.hi)) return false; }
    return true;
}
bool deed(const Almanac& a, const Rule& r) {
    for (auto& t : r.want) { double v = t.q == FOLD ? a.fold : t.q == HARD ? a.hard : t.q == HARBOURS ? double(a.harbours.size()) : t.q == SYSTEMS ? double(a.systems.size()) : double(a.signals.size()); if (!(v >= t.lo && v <= t.hi)) return false; }
    return true;
}
int deeds(Almanac& a, int sys, std::vector<int>* fresh) {
    int n = 0; auto& T = rules(); for (int i = 0; i < ALM_ENTRIES; i++) if (T[i].on == 'd' && !a.has(i) && deed(a, T[i])) { a.at[i] = {sys, -1}; n++; if (fresh) fresh->push_back(i); }
    return n;
}
constexpr Ruin PLACES[RUINS] = {
    {0, "리치", "폴터가이스트 관측소", "망원경이 아직 하늘을 보고 있다. 의자 하나는 창 쪽으로 돌려 놓았다."},
    {1, "느린 펄서 J0901", "일흔여섯 번째 초", "불이 76초마다 한 번 켜진다. 발전기는 꺼져 있다."},
    {2, "궁수자리 A*", "마중", "안쪽 시계는 전부 맞다. 바깥보다 41년 느리게."},
    {3, "오메가 센타우리", "마지막 우체국", "창구에 종이 있다. 누르면 아직 울린다."},
    {4, "독거미성운", "분만실", "출생 기록이 한 권 있다. 마지막 장은 내일 날짜다."},
    {5, "J0313-1806", "먼저 온 배", "천장을 밟고 들어간다. 식탁은 머리 위에 있다."},
};
}

const Ruin& ruin(int i) { return PLACES[std::clamp(i, 0, RUINS - 1)]; }
int ruinSystem(const Galaxy& G, int i) { for (auto& s : G.sys) if (s.name == ruin(i).system) return s.id; return -1; }
int ruinSite(const Galaxy& G, int i) {
    int s = ruinSystem(G, i); if (s < 0) return -1;
    const auto& N = G.sys[s].sites; for (int k : {int(Site::Signal), int(Site::Wreck)}) for (size_t j = 0; j < N.size(); j++) if (N[j].kind == k) return int(j);
    return -1;
}

Gaze gazeAt(const Galaxy& G, int sys, V3 at) {
    Gaze g; g.sys = sys; if (sys < 0 || sys >= int(G.sys.size())) return g;
    const StarSystem& s = G.sys[sys]; g.out = len(at); double best = 1e30;
    for (size_t i = 0; i < s.bodies.size(); i++) { const Body& b = s.bodies[i]; double a = len(b.pos - at) - b.r; if (a / b.r < best) { best = a / b.r; g.alt = a; g.body = int(i); } }      // the same world that Voyage::altitude means
    if (g.body >= 0) { const Body& b = s.bodies[g.body]; if (g.alt >= std::max(b.stop * 1.6, b.r * .5)) g.body = -1, g.alt = 1e30; }
    best = 1e30;
    for (size_t i = 0; i < s.stars.size(); i++) { const Star& t = s.stars[i]; double d = len(t.pos - at), near = d / (t.r * t.stop * 1.3 + 6e4); if (near < 1 && near < best) { best = near; g.starAlt = d; g.star = int(i); } }
    for (size_t i = 0; i < s.sites.size(); i++) if (s.sites[i].kind == Site::Signal && len(s.sites[i].pos - at) < 4e4) g.signal = int(i);
    return g;
}
Gaze Watch::step(const Galaxy& G, int sys, V3 at, double dt, bool free, int harbour) {
    if (!free) { last = {}; last.sys = sys; return last; }
    Gaze g = gazeAt(G, sys, at); g.harbour = harbour;
    if (sys == last.sys) { g.tSys = last.tSys + dt; if (g.body >= 0 && g.body == last.body) g.tBody = last.tBody + dt; if (g.star >= 0 && g.star == last.star) g.tStar = last.tStar + dt; }
    return last = g;
}

bool almanacFits(const Galaxy& G, int entry, const Gaze& g) { return entry >= 0 && entry < ALM_ENTRIES && rules()[entry].on != 'd' && fits(G, rules()[entry], g); }
int almanacSee(const Galaxy& G, Almanac& a, const Gaze& g, std::vector<int>* fresh) {
    if (g.sys < 0 || g.sys >= int(G.sys.size())) return 0;
    int n = 0; auto& T = rules();
    for (int i = 0; i < ALM_ENTRIES; i++) {
        const Rule& r = T[i]; if (r.on == 'd' || a.has(i) || (r.on == 'b' ? g.tBody < ALM_LOOK : r.on == 's' ? g.tStar < ALM_LOOK : g.tSys < ALM_STAY) || !fits(G, r, g)) continue;
        a.at[i] = {g.sys, r.on == 'b' ? g.body : -1}; n++; if (fresh) fresh->push_back(i);
    }
    if (g.tSys >= ALM_STAY) a.systems.insert(g.sys);
    const auto& N = G.sys[g.sys].sites;
    if (g.harbour >= 0 && g.harbour < int(N.size()) && N[g.harbour].kind == Site::Harbour) a.harbours.insert(g.sys * 100 + g.harbour);
    if (g.signal >= 0 && g.signal < int(N.size()) && N[g.signal].kind == Site::Signal) a.signals.insert(g.sys * 100 + g.signal);
    return n + deeds(a, g.sys, fresh);
}
int almanacFold(const Galaxy& G, Almanac& a, int from, int to, int level, std::vector<int>* fresh) {
    int S = int(G.sys.size()); if (from < 0 || to < 0 || from >= S || to >= S || from == to) return 0;
    a.fold = std::max(a.fold, G.ly(from, to)); a.hard = std::max(a.hard, std::clamp(level, 1, 5)); return deeds(a, to, fresh);
}

int almanacPay(int entry) { return entry >= 0 && entry < ALM_ENTRIES ? rules()[entry].pay : 0; }
ShelfPrize almanacPrize(int group) {
    static constexpr ShelfPrize P[ALM_GROUPS] = {{800, nullptr}, {1000, nullptr}, {1000, nullptr}, {1200, nullptr}, {600, "Dg"}, {1000, "Wd"}, {2000, nullptr}, {2500, nullptr}};
    return group >= 0 && group < ALM_GROUPS ? P[group] : ShelfPrize{0, nullptr};
}
AlmanacGain almanacGain(const Almanac& a, const std::vector<int>& fresh) {
    AlmanacGain g; std::set<int> shelf; for (int e : fresh) if (e >= 0 && e < ALM_ENTRIES) g.cr += almanacPay(e), shelf.insert(e / ALM_SHELF);
    for (int s : shelf) if (a.full(s)) { auto p = almanacPrize(s); g.cr += p.cr; g.shelves.push_back(s); if (p.relic) g.relics.push_back(p.relic); }
    return g;
}

// alm1;e12,0,7;s4;h103;g9001;f12.5;d3      every part stands for itself: one that is damaged costs only itself
std::string Almanac::save() const {
    std::string b = "alm1"; auto put = [&](char k, int v) { b += ';'; b += k; b += std::to_string(v); };
    for (int i = 0; i < ALM_ENTRIES; i++) if (has(i)) { put('e', i); b += "," + std::to_string(at[i].sys) + "," + std::to_string(at[i].body); }
    for (int s : systems) put('s', s);
    for (int s : harbours) put('h', s);
    for (int s : signals) put('g', s);
    if (fold > 0) { char t[40]; snprintf(t, sizeof t, ";f%.4f", fold); b += t; }
    if (hard > 0) put('d', hard);
    return b;
}
bool Almanac::load(const Galaxy& G, const std::string& line) {
    *this = {}; size_t end = line.find_last_not_of("\r\n \t"); std::string l = end == std::string::npos ? "" : line.substr(0, end + 1);
    if (l.compare(0, 4, "alm1") || (l.size() > 4 && l[4] != ';') || l.size() > 200000) return false;
    int S = int(G.sys.size()); auto site = [&](int v, int kind) { int s = v / 100, i = v % 100; return v >= 0 && s < S && i < int(G.sys[s].sites.size()) && G.sys[s].sites[i].kind == kind; };
    for (size_t p = 4; p < l.size();) {
        size_t q = std::min(l.find(';', p + 1), l.size()); std::string x = l.substr(p + 1, q - p - 1); p = q; if (x.size() < 2 || x.size() > 40) continue;
        double v[3]; int n = 0; const char* c = x.c_str() + 1; bool good = true;
        while (n < 3) { if (!(*c >= '0' && *c <= '9') && *c != '-') { good = false; break; } char* e; v[n] = std::strtod(c, &e); if (e == c || !std::isfinite(v[n])) { good = false; break; } n++; c = e; if (*c != ',') break; c++; }
        if (!good || *c || std::abs(v[0]) > 1e12) continue;
        if (x[0] == 'f') { if (n == 1 && v[0] > 0) fold = v[0]; continue; }
        bool whole = true; for (int i = 0; i < n; i++) whole &= std::abs(v[i]) < 1e9 && v[i] == std::floor(v[i]);
        if (!whole) continue;
        int a = int(v[0]);
        if (x[0] == 'e' && n == 3) { int s = int(v[1]), b = int(v[2]); if (a >= 0 && a < ALM_ENTRIES && s >= 0 && s < S && b >= -1 && b < int(G.sys[s].bodies.size()) && (b >= 0) == (rules()[a].on == 'b')) at[a] = {s, b}; }
        else if (n != 1) continue;
        else if (x[0] == 's' && a >= 0 && a < S) systems.insert(a);
        else if (x[0] == 'h' && site(a, Site::Harbour)) harbours.insert(a);
        else if (x[0] == 'g' && site(a, Site::Signal)) signals.insert(a);
        else if (x[0] == 'd' && a >= 1 && a <= 5) hard = a;
    }
    return true;
}
std::string Almanac::json(const std::vector<int>& fresh) const {
    std::string b = "{\"t\":\"alm\",\"L\":["; bool one = true; auto num = [](int v) { return std::to_string(v); };
    for (int i = 0; i < ALM_ENTRIES; i++) if (has(i)) { b += (one ? "[" : ",[") + num(i) + "," + num(at[i].sys) + "," + num(at[i].body) + "]"; one = false; }
    b += "],\"new\":["; for (size_t i = 0; i < fresh.size(); i++) b += (i ? "," : "") + num(fresh[i]);
    return b + "]}";
}
