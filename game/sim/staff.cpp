#include "staff.h"
#include <algorithm>
#include <climits>
#include <cmath>
#include <sstream>

// ------------------------------------------------------------------ officers
static int rankIn(int rank) { return std::clamp(rank, 0, 6); }
int Staff::price(int i, int rank) { static const int MORE[Count] = {100, 150, 100, 50, 0, 50}; return i < 0 || i >= Count ? -1 : 600 + 250 * rankIn(rank) + MORE[i]; }
int Staff::starts(int rank) { return 1 + rankIn(rank) / 3; }
int Staff::need(int skill) { return skill < 1 || skill >= BEST ? 0 : 2000 * skill; }
int Staff::wage(int skill) { return skill < 1 ? 0 : 8 + 4 * std::min(skill, BEST); }
bool Staff::hire(int i, int rank, int& cr) {
    if (i < 0 || i >= Count || of[i].skill || cr < price(i, rank)) return false;
    cr -= price(i, rank); of[i] = {}; of[i].skill = starts(rank); return true;
}
int Staff::wages() const { int n = 0; for (auto& o : of) n += wage(o.skill); return n; }
void Staff::learn(int did, bool won, int quarters) {
    static const int XP[Dids] = {100, 200, 300, 500, 800, 300}; if (did < 0 || did >= Dids) return;
    int n = XP[did] / (won ? 1 : 2) * (10 + std::clamp(quarters, 0, 3)) / 10;
    for (auto& o : of) {
        if (!o.skill || o.hurt || o.unpaid || !need(o.skill)) continue;
        o.xp += n; while (need(o.skill) && o.xp >= need(o.skill)) o.xp -= need(o.skill), o.skill++;
        if (!need(o.skill)) o.xp = 0;
    }
}
Staff::Hit Staff::hurtBy(double left, bool lost, Rng& g) {
    Hit r; double p = lost ? .4 : .3 * (1 - (left > 0 ? std::min(left, 1.) : 0)); int medic = fit(Medical);
    for (int i = 0; i < Count; i++) {
        double hit = g.uni(), bad = g.uni(), save = g.uni(), dies = g.uni();     // always four, so that one officer's luck does not hang on another's
        Officer& o = of[i]; if (!o.skill || o.hurt || hit >= p) continue;
        if (mortal && lost && dies < .15) { o = {}; r.died |= 1 << i; continue; }
        int n = 2 + std::min(2, int(bad * 3)) + (lost ? 2 : 0);
        if (save < .02 * medic * n) n--;                                         // a tenth shorter on average with the best medic
        o.hurt = n; r.hurt |= 1 << i;
    }
    return r;
}
int Staff::tick(int turn, int& cr, int quarters) {
    if (turn == last || turn < 0) return 0;
    last = turn; int paid = 0; bool any = false; for (auto& o : of) any |= o.hurt > 0;
    ease = any ? ease + std::clamp(quarters, 0, 3) : 0; int rest = 1 + (ease >= 3); ease %= 3;
    for (auto& o : of) {
        o.hurt = std::max(0, o.hurt - rest); int w = wage(o.skill);
        o.unpaid = w > 0 && cr < w; if (w && !o.unpaid) cr -= w, paid += w;
    }
    return paid;
}
bool Staff::ripe(int i) const { return i >= 0 && i < Count && of[i].tale < STORIES && fit(i) >= 2 + 2 * of[i].tale; }
bool Staff::tell(int i) { if (!ripe(i)) return false; of[i].tale++; return true; }

std::shared_ptr<const Design> apply(const Staff& s, const Design& d) {
    // The spread of the turrets is not a number of the design, so gunnery turns them faster instead.
    struct Change { int who; double Spec::* what; bool up; };                    // up: more is better
    static const Change ALL[] = {
        {Staff::Helm, &Spec::steer, true}, {Staff::Helm, &Spec::rcs_n, true},
        {Staff::Gunnery, &Spec::tur_j, false}, {Staff::Gunnery, &Spec::slew, true},      // a shot needs less charge, so the next is ready sooner
        {Staff::Engines, &Spec::engine_n, true}, {Staff::Engines, &Spec::eng_heat, false},
        {Staff::Sensors, &Spec::radar_k, true}, {Staff::Sensors, &Spec::lock_k, true},
    };
    auto r = std::make_shared<Design>(d);
    for (auto& c : ALL) if (s.fit(c.who) > 0) {
        double& x = r->spec.*c.what; x = c.up ? x * s.k(c.who) : x / s.k(c.who);
    }
    r->mend = s.repair(); r->heal = s.partyBack(); return r;
}
std::shared_ptr<const Design> Staff::aboard(const std::shared_ptr<const Design>& d) const {
    for (int i = 0; i < Count; i++) if (fit(i)) return apply(*this, *d);
    return d;
}

// ------------------------------------------------------------------ one line each
namespace {
struct Line {                                                                    // whole numbers after a word, each within its bounds, and nothing behind them
    std::istringstream s; bool ok;
    Line(const std::string& text, const char* word) : s(text.size() < 400 ? text : ""), ok(true) { std::string w; ok = bool(s >> w) && w == word; }
    int get(int lo, int hi) { long long v = 0; if (!ok || !(s >> v) || v < lo || v > hi) { ok = false; return lo; } return int(v); }
    bool end() { std::string w; return ok && !(s >> w); }
};
}
std::string staffSave(const Staff& s) {
    std::ostringstream o; o << "staff1 " << s.mortal << ' ' << s.ease << ' ' << s.last;
    for (auto& f : s.of) o << ' ' << f.skill << ' ' << f.xp << ' ' << f.hurt << ' ' << f.tale << ' ' << f.unpaid;
    return o.str();
}
bool staffLoad(const std::string& line, Staff& s) {
    Line l(line, "staff1"); Staff n; n.mortal = l.get(0, 1); n.ease = l.get(0, 2); n.last = l.get(-1, INT_MAX);
    for (auto& f : n.of) {
        f.skill = l.get(0, Staff::BEST); f.xp = l.get(0, std::max(0, Staff::need(f.skill) - 1)); int some = f.skill > 0;      // nobody there: nothing to know about him
        f.hurt = l.get(0, 6 * some); f.tale = l.get(0, Staff::STORIES * some); f.unpaid = l.get(0, some);
    }
    if (!l.end()) return false;
    s = n; return true;
}

// ------------------------------------------------------------------ the base
int Base::price(int section, int step) {
    static const int CR[Sections][TOP] = {{3200, 7500, 16000}, {3000, 7000, 15000}, {2800, 7200, 15500}, {2600, 6500, 14000}};
    return section < 0 || section >= Sections || step < 1 || step > TOP ? -1 : CR[section][step - 1];
}
int Base::next(int section) const { return sys < 0 || section < 0 || section >= Sections ? -1 : price(section, at[section] + 1); }
bool Base::raise(int section, int& cr) { int p = next(section); if (p < 0 || cr < p) return false; cr -= p; at[section]++; work = std::min(work, mendEvery()); return true; }
bool Base::tick(int broken) {
    int n = mendEvery(); if (!n) return false;
    work = std::min(work + 1, n); if (broken <= 0 || work < n) return false;     // ready beforehand if nothing is broken
    work = 0; return true;
}
bool Base::guard(Rng& g) { if (!canGuard()) return false; guarded = true; return g.uni() < guardOdds(); }
int Base::raidDue(int no, uint64_t seed) {
    if (no < FIRST) return 0;
    uint64_t x = seed + 0x9e3779b97f4a7c15ull * uint64_t(no + 1); x = (x ^ x >> 30) * 0xbf58476d1ce4e5b9ull; x = (x ^ x >> 27) * 0x94d049bb133111ebull; x ^= x >> 31;
    return 10 + int(x % 15);                                                     // 10 .. 24 of 36
}
int Base::raid(int turn, int due, bool online) {
    if (sys < 0 || due <= 0 || raided || !online || turn < 0) return None;
    if (said < 0) { if (turn < due - NOTICE) return None; said = turn; return Announced; }
    if (turn < due || turn - said < NOTICE) return None;
    raided = true; return Due;
}
std::string baseSave(const Base& b) {
    std::ostringstream o; o << "base1 " << b.sys; for (int s : b.at) o << ' ' << s;
    o << ' ' << b.work << ' ' << b.said << ' ' << b.guarded << ' ' << b.raided; return o.str();
}
bool baseLoad(const std::string& line, Base& b, int systems) {
    Line l(line, "base1"); Base n; n.sys = l.get(-1, systems - 1); int some = n.sys >= 0;
    for (int& s : n.at) s = l.get(0, Base::TOP * some);
    n.work = l.get(0, n.mendEvery()); n.said = l.get(-1, some ? INT_MAX : -1); n.guarded = l.get(0, some); n.raided = l.get(0, some);
    if (!l.end()) return false;
    b = n; return true;
}

// ------------------------------------------------------------------ lost ships
static int share(int list, double part, int most, double by) { return int(std::lround(std::min(std::max(0, list) * part, double(most)) * std::clamp(by, 0., 1.) / 10)) * 10; }
int salvageCost(int list, double by) { return share(list, .1, SALVAGE_MOST, by); }
int repairCost(int list, double worn, double by) { return worn < .01 ? 0 : int(std::lround(share(list, .1, SALVAGE_MOST, 1) * std::clamp(worn * 4, 0., 1.) * std::clamp(by, 0., 1.) / 10)) * 10; }
int giveUpCost(int list, double by) { return share(list, .3, GIVEUP_MOST, by); }
int relicCost(int broken) { return RELIC_MEND * std::clamp(broken, 0, 1000); }
std::string lossSave(const Loss& l) { std::ostringstream o; o << "loss1 " << l.kind << ' ' << l.sys << ' ' << l.site << ' ' << l.relicsBroken; return o.str(); }
bool lossLoad(const std::string& line, Loss& l, int systems) {
    Line t(line, "loss1"); Loss n; n.kind = t.get(0, HULLS - 1); n.sys = t.get(0, systems - 1); n.site = t.get(0, 999); n.relicsBroken = t.get(0, 1000);
    if (!t.end()) return false;
    l = n; return true;
}
