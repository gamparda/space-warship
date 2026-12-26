// Officers, the base of one's own, and what lost ships cost.
#include <cmath>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include "staff.h"
#include "world.h"
static int bad = 0; static void check(bool ok, const char* what) { printf("STAFF %s %s\n", ok ? "ok  " : "FAIL", what); bad += !ok; }
static Staff all(int skill) { Staff s; for (auto& o : s.of) o.skill = skill; return s; }
struct Num { const char* name; int who; bool up; };
static const Num NUMS[] = {{"steer", Staff::Helm, true}, {"rcs_n", Staff::Helm, true}, {"tur_j", Staff::Gunnery, false}, {"slew", Staff::Gunnery, true}, {"engine_n", Staff::Engines, true}, {"eng_heat", Staff::Engines, false}, {"radar_k", Staff::Sensors, true}, {"lock_k", Staff::Sensors, true}};
static double num(const Design& d, const char* n) { Spec s = d.spec; return *s.get(n); }

static bool sound(const Staff& s) {
    for (auto& o : s.of) if (o.skill < 0 || o.skill > 5 || o.xp < 0 || o.xp > std::max(0, Staff::need(o.skill) - 1) || o.hurt < 0 || o.hurt > 6 || o.tale < 0 || o.tale > 2 || (!o.skill && (o.hurt || o.tale || o.unpaid))) return false;
    return s.ease >= 0 && s.ease < 3;
}
static bool sound(const Base& b) {
    for (int k : b.at) if (k < 0 || k > 3 || (b.sys < 0 && k)) return false;
    return b.sys >= -1 && b.work >= 0 && b.work <= b.mendEvery() && b.berths() <= 4 && b.lostK() >= .69 && b.upsK() >= .849 && b.guardOdds() <= .801;
}

static void ships() {
    bool within = true, right = true, only = true, more = true, idle = true; int n = 0;
    for (auto& e : std::filesystem::directory_iterator(DATA_DIR)) {
        if (e.path().extension() != ".ship") continue;
        auto d = Design::load(e.path().string()); n++; std::shared_ptr<const Design> was = d; idle &= all(0).aboard(d) == d;
        for (int k = 1; k <= 5; k++) {
            auto a = apply(all(k), *d); Spec x = a->spec, y = d->spec;
            for (auto& c : NUMS) {
                double v = num(*a, c.name), o = num(*d, c.name), p = num(*was, c.name); if (o == 0) { within &= v == 0; continue; }
                within &= std::abs(v / o - 1) <= .1 + 1e-9 && std::abs(o / v - 1) <= .1 + 1e-9; more &= c.up ? v > p : v < p;
                *x.get(c.name) = *y.get(c.name) = 0;
            }
            right &= std::memcmp(&x, &y, sizeof x) == 0; was = a;                // nothing else has moved
        }
        for (int w = 0; w < 6; w++) { Staff s; s.of[w].skill = 5; auto a = apply(s, *d); for (auto& c : NUMS) if (num(*d, c.name) != 0) only &= (num(*a, c.name) != num(*d, c.name)) == (c.who == w); }
    }
    check(n > 10 && within, "no number of any ship moves by more than a tenth"); check(more, "every step of skill is worth something, in the right direction"); check(right, "all other numbers stay"); check(only, "each officer his own numbers"); check(idle, "nobody hired: the very same design");
    Staff h = all(5); auto d = Design::load(std::string(DATA_DIR) + "/destroyer.ship"); for (auto& o : h.of) o.hurt = 1; check(h.aboard(d) == d && h.partyBack() == 1 && h.repair() == 1, "the wounded do no work");
    check(std::abs(all(5).partyBack() - 1.1) < 1e-9 && std::abs(all(5).repair() - 1.1) < 1e-9, "medical and deck: a tenth as well");
    // in the world itself: thrust, heat, and the time a turret needs
    double thrust[2], heat[2]; int full[2] = {};
    for (int k = 0; k < 2; k++) {
        World w(1); int id = w.spawn("a", k ? all(5).aboard(d) : d, {}, {1, 0, 0}); Ship& s = *w.find(id); thrust[k] = s.thrustMax(); s.in.throttle = 1; for (auto& t : s.turrets) t.charge = 0;
        for (int i = 0; i < 600; i++) { w.step(); if (!full[k] && !s.turrets.empty() && s.turrets[0].charge >= s.spec().tur_j * .999) full[k] = i; }
        heat[k] = s.heat;
    }
    printf("      destroyer: thrust x%.3f, heat after 10 s x%.3f, turret ready after %d -> %d ticks\n", thrust[1] / thrust[0], heat[1] / heat[0], full[0], full[1]);
    check(thrust[1] > thrust[0] && heat[1] < heat[0] && full[1] < full[0] && full[1] > 0, "a good crew is faster, cooler and sooner ready in the world as well");
}

static void people() {
    bool up = true; for (int i = 0; i < 6; i++) for (int r = 1; r <= 6; r++) up &= Staff::price(i, r) > Staff::price(i, r - 1) && Staff::starts(r) >= Staff::starts(r - 1);
    check(up && Staff::price(6, 0) < 0 && Staff::price(-1, 0) < 0, "a better name: better people, dearer");
    Staff s; int cr = Staff::price(1, 0) - 1; check(!s.hire(1, 0, cr) && !s.of[1].skill, "no hiring on credit"); cr++; check(s.hire(1, 0, cr) && cr == 0 && s.of[1].skill == 1, "hired, and the money is gone"); cr = 9999; check(!s.hire(1, 0, cr) && cr == 9999, "nobody twice");
    // six campaigns of 28 turns, every second one a job
    Staff t = all(1); int turn = 0, five = 0, wages = 0; for (int c = 0; c < 6; c++) for (int i = 0; i < 28; i++) { int m = 1000000; wages += t.tick(i, m); static const int WHAT[] = {Staff::Job, Staff::Skirmish, Staff::Job, Staff::Op}; t.learn(i == 27 ? int(Staff::Last) : i % 7 == 6 ? int(Staff::Fleet) : WHAT[i % 4], i % 5 != 0); turn++; if (!five && t.of[0].skill == 5) five = turn; }
    printf("      best after %d turns of 168, wages %d cr in all, %d a turn at the end\n", five, wages, t.wages()); check(five > 56 && five < 168, "mastery comes in the second half of the war, not at once");
    Staff p = all(3); cr = Staff::wage(3) * 2 + 1; p.tick(1, cr); check(cr == 1 && !p.of[0].unpaid && !p.of[1].unpaid && p.of[2].unpaid, "wages as far as the money goes"); Staff q = p; p.learn(Staff::Fleet, true); check(p.of[0].xp > q.of[0].xp && p.of[2].xp == q.of[2].xp && p.of[2].skill == 3 && p.fit(2) == 3, "the unpaid work on, but do not learn"); cr = 1000; int had = cr; p.tick(1, cr); check(cr == had, "one turn is paid once");
    Staff a = all(1), b = all(1), c = all(1); a.learn(Staff::Op, true); b.learn(Staff::Op, false); c.learn(Staff::Op, true, 3); check(a.of[0].xp == 300 && b.of[0].xp == 150 && c.of[0].xp == 390, "a lost battle teaches half, quarters help"); a.learn(-1, true); a.learn(99, true); check(a.of[0].xp == 300, "no such thing: nothing learnt");
    auto wounds = [](int medic, double left, bool lost) { Rng g; double n = 0, sum = 0; for (int i = 0; i < 40000; i++) { Staff s = all(1); s.of[Staff::Medical].skill = medic; s.hurtBy(left, lost, g); n += s.of[0].hurt > 0; sum += s.of[0].hurt; } return std::pair{n / 40000, sum / std::max(1., n)}; };
    auto w0 = wounds(0, .5, false), w5 = wounds(5, .5, false), l0 = wounds(0, 0, true); printf("      half a hull left: %.0f%% hurt for %.2f turns, %.2f with the best medic; ship lost: %.0f%% for %.2f\n", 100 * w0.first, w0.second, w5.second, 100 * l0.first, l0.second);
    check(std::abs(w5.second / w0.second - .9) < .01, "the best medic: a tenth shorter"); check(l0.first > w0.first && l0.second > w0.second && wounds(0, 1, false).first == 0, "worse battles, worse wounds, none without a scratch");
    Rng g; bool died = false; for (int i = 0; i < 3000; i++) { Staff m = all(3); m.hurtBy(0, true, g); for (auto& o : m.of) died |= !o.skill; } check(!died, "nobody dies unless asked for"); int dead = 0; for (int i = 0; i < 3000; i++) { Staff m = all(3); m.mortal = true; dead += m.hurtBy(0, true, g).died != 0; m.hurtBy(.1, false, g); } check(dead > 300 && dead < 1500, "in the hard mode they may, with the ship");
    int last = 99; bool sooner = true; for (int k = 0; k <= 3; k++) { Staff m = all(1); m.of[0].hurt = 6; int n = 0; cr = 0; while (m.of[0].hurt) m.tick(n++, cr, k); printf("      quarters %d: six turns become %d\n", k, n); sooner &= n < last; last = n; } check(sooner, "better quarters, sooner well");
    Staff f = all(1); check(!f.tell(0), "nobody tells a stranger anything"); f.of[0].skill = 2; check(f.tell(0) && !f.tell(0), "the first story"); f.of[0].skill = 4; f.of[0].hurt = 1; check(!f.tell(0), "not from the sickbed"); f.of[0].hurt = 0; check(f.tell(0) && !f.ripe(0) && !f.tell(-1) && !f.tell(6), "the second, and that is all");
}

static void home() {
    Base b; int cr = 1000000; check(!b.raise(0, cr) && b.berths() == 0 && b.lostK() == 1 && b.upsK() == 1 && b.guardOdds() == 0 && !b.canGuard(), "no base, no use of it"); check(!b.found(-1) && b.found(7) && !b.found(8) && b.sys == 7, "founded once");
    bool grows = true; int sum = 0; for (int s = 0; s < 4; s++) for (int k = 1; k <= 3; k++) { Base o = b; int p = Base::price(s, k), was = cr; int poor = p - 1; grows &= p > Base::price(s, k - 1) && !b.raise(s, poor) && b.raise(s, cr) && was - cr == p; sum += p; grows &= b.berths() >= o.berths() && b.lostK() <= o.lostK() && b.upsK() <= o.upsK() && b.guardOdds() >= o.guardOdds(); }
    printf("      the whole base: %d cr\n", sum); check(grows, "each step dearer and better"); check(!b.raise(0, cr) && b.next(0) < 0 && b.next(9) < 0 && b.next(-1) < 0, "three steps, no more");
    check(b.berths() == 4 && std::abs(b.lostK() - .7) < 1e-9 && std::abs(b.upsK() - .85) < 1e-9 && b.mendEvery() == 4, "what the full base gives");
    int fixed = 0; for (int i = 0; i < 36; i++) fixed += b.tick(1); check(fixed == 9 && !b.tick(0), "a relic every four turns"); for (int i = 0; i < 20; i++) b.tick(0); check(b.tick(1) && !b.tick(1), "work done beforehand counts for one");
    Rng g; for (int k = 1; k <= 3; k++) { Base c; c.found(1); c.at[Base::Battery] = k; int won = 0; for (int i = 0; i < 20000; i++) { c.campaign(); won += c.guard(g); if (c.guard(g) || c.canGuard()) won = -1000000; } check(std::abs(won / 20000. - (.2 + .2 * k)) < .015, "the battery wins 40, 60, 80 in a hundred, once a campaign"); }
    bool span = true; for (uint64_t s = 0; s < 2000; s++) { span &= !Base::raidDue(3, s) && !Base::raidDue(-1, s); for (int no : {4, 5}) { int d = Base::raidDue(no, s); span &= d >= 10 && d <= 24 && d == Base::raidDue(no, s); } } check(span, "raids only in the last two campaigns, turn 10 to 24");
    auto run = [&](auto online) { b.campaign(); std::pair<int, int> r{-1, -1}; for (int t = 0; t < 36; t++) { int k = b.raid(t, 15, online(t)); if (k == Base::Announced) r.first = t; if (k == Base::Due) r.second = r.second < 0 ? t : 999; } return r; };
    check(run([](int) { return true; }) == std::pair{12, 15}, "announced three turns before"); check(run([](int) { return false; }) == std::pair{-1, -1}, "never while away"); check(run([](int t) { return t >= 20; }) == std::pair{20, 23}, "late to come home: still three turns of warning"); check(run([](int t) { return t < 14 || t > 18; }) == std::pair{12, 19}, "it waits for whoever goes away after the word");
}

static void prices() {
    check(salvageCost(7500) == 750 && salvageCost(24000) == 2400 && salvageCost(70000) == 4000, "salvaged: as in the plan"); check(giveUpCost(7500) == 2250 && giveUpCost(24000) == 7200 && giveUpCost(70000) == 12000, "given up: as in the plan"); check(relicCost(1) == 2200 && relicCost(0) == 0 && relicCost(-5) == 0 && relicCost(2000000000) > 0, "a broken relic");
    bool ok = true; int a = 0, b = 0; for (int p = 0; p < 200000; p += 137) { int x = salvageCost(p), y = giveUpCost(p); ok &= x >= a && y >= b && y >= x && x <= 4000 && y <= 12000 && salvageCost(p, .7) <= x && giveUpCost(p, .7) <= y; a = x; b = y; } check(ok && salvageCost(-9) == 0 && giveUpCost(2147483647) == 12000 && giveUpCost(70000, .7) == 8400, "never falls with the price, never above its limit, cheaper with a dock");
}

static void kept() {
    Rng g; auto r = [&](int n) { return int(g.uni() * n); }; Staff s; Base b; int cr = 5000, rank = 0; bool ok = true, same = true; long long steps = 0;
    for (int i = 0; i < 20000; i++) {
        switch (r(12)) {
            case 0: s.hire(r(8) - 1, rank = r(9) - 1, cr); break; case 1: s.learn(r(8) - 1, r(2), r(6) - 1); break; case 2: s.hurtBy(g.uni() * 1.4 - .2, r(3) == 0, g); break;
            case 3: case 4: s.tick(r(40) - 1, cr, r(6) - 1); break; case 5: s.tell(r(8) - 1); break; case 6: cr = std::min(cr + r(3000), 200000); break; case 7: b.raise(r(6) - 1, cr); break;
            case 8: b.tick(r(3) - 1); break; case 9: b.guard(g); b.raid(r(40) - 1, r(30) - 1, r(2)); break; case 10: if (!r(20)) b.campaign(), s.mortal = r(2); else b.found(r(40) - 1); break; case 11: if (!r(400)) s = {}, b = {}; break;
        }
        ok &= cr >= 0 && sound(s) && sound(b); steps++;
        Staff t; Base c; same &= staffLoad(staffSave(s), t) && staffSave(t) == staffSave(s) && baseLoad(baseSave(b), c) && baseSave(c) == baseSave(b) && staffSave(s).find('\n') == std::string::npos;
    }
    check(ok && steps == 20000, "20000 random things: nothing negative, nothing out of bounds"); check(same, "what is kept comes back the same");
    Loss l{29, 3, 2, 4}, m; check(lossLoad(lossSave(l), m) && lossSave(m) == lossSave(l) && !lossLoad("loss1 30 0 0 0", m) && m.kind == 29 && !lossLoad(lossSave(l), m, 3), "a loss as well, and not in a system that is not there");
    const std::string good[] = {staffSave(all(4)), baseSave(b), lossSave(l)}; bool safe = true, kept = true; int taken = 0;
    for (int i = 0; i < 60000; i++) {
        std::string x = good[i % 3]; int n = 1 + r(5);
        while (n--) switch (r(5)) { case 0: if (x.size()) x[r(int(x.size()))] = char(r(256)); break; case 1: x = x.substr(0, r(int(x.size()) + 1)); break; case 2: x.insert(r(int(x.size()) + 1), "99999999999999999999"); break; case 3: x.insert(r(int(x.size()) + 1), " -1 "); break; case 4: if (x.size()) x[r(int(x.size()))] = char('0' + r(10)); break; }
        Staff t = all(2); Base c; Loss q; std::string t0 = staffSave(t), c0 = baseSave(c), q0 = lossSave(q); bool a = staffLoad(x, t), d = baseLoad(x, c), e = lossLoad(x, q); taken += a + d + e;
        safe &= sound(t) && sound(c) && q.kind >= 0 && q.kind < HULLS && q.sys >= 0 && q.site >= 0 && q.relicsBroken >= 0; kept &= (a || staffSave(t) == t0) && (d || baseSave(c) == c0) && (e || lossSave(q) == q0);
    }
    printf("      %d of 60000 spoilt lines still made sense\n", taken); check(safe, "garbage never gets in"); check(kept, "a refused line changes nothing"); Staff t; check(!staffLoad("", t) && !staffLoad(good[0] + " 1", t) && !staffLoad(std::string(100000, '1'), t) && !staffLoad(good[1], t), "empty, too long, or somebody else's");
}
int main() { ships(); people(); home(); prices(); kept(); printf(bad ? "%d FAILED\n" : "all good\n", bad); return bad != 0; }
