// The first officer: fights and defends on its own, never overrules the captain, and hands the ship back as it was.
#include <cstdio>
#include <future>
#include "refit.h"
#include "world.h"
static int fails = 0;
#define CHECK(c, ...) do { bool ok = (c); printf("  %s %s", ok ? "ok  " : "FAIL", #c); printf("  " __VA_ARGS__); puts(""); fails += !ok; } while (0)
static auto T() { static auto d = Design::load(DATA_DIR "/titan.ship"); return d; }
static auto R() { static auto d = Design::load(DATA_DIR "/destroyer.ship"); return d; }
static auto N() { static auto d = Design::load(DATA_DIR "/sniper.ship"); return d; }
static auto C(int a = 0, int b = 0, int c = 0, int d = 0) { static Refit r = Refit::load(DATA_DIR "/spine.ship", DATA_DIR "/cruiser.refit"); return r.make(Refit::code({a, b, c, d})); }
static auto B(BigRefit::Opt o) { static BigRefit r = BigRefit::load(DATA_DIR "/titan.ship", DATA_DIR "/titan.refit"); return r.make(BigRefit::code(o)); }
struct Res { double kills = 0, left = 0, dead = 0, hot = 0; std::array<int, Ship::XCount> said{}; };
static double left(const Ship& s) { double a = 0; for (auto& m : s.hull.mods) a += m.eff; return s.alive ? a / s.hull.mods.size() : 0; }
// who: 0 nobody at the controls, 1 first officer, 2 the full computer captain
static Res fight(std::shared_ptr<const Design> d, bool strike, int who, int seed, double T) {
    World w(seed); int id = w.spawn("me", d, {}, {1, 0, 0}, who == 2); w.find(id)->team = 0; if (who == 1) w.order(*w.find(id), true); Res r;
    for (int i = 0; i < (strike ? 6 : 1); i++) { double a = i * 1.05 + seed; V3 p = V3{std::cos(a), std::sin(a), .2 * std::sin(3 * a)} * (strike ? i % 3 == 1 ? 1.1e5 : 6e4 : 4e4); w.find(w.spawn("e", strike ? i % 3 == 1 ? N() : R() : C(), p, p * -1, true))->team = 1; }
    for (int i = 0; i < 60 * T; i++) { w.step(); Ship& s = *w.find(id); for (auto& [k, v] : s.xoSay) r.said[k]++; s.xoSay.clear(); r.hot += s.hot * DT; if (!s.alive) break; }
    Ship& s = *w.find(id); r.kills = s.kills; r.left = left(s); r.dead = !s.alive; return r;
}
static Res many(std::shared_ptr<const Design> d, bool strike, int who, int n, double T) {
    std::vector<std::future<Res>> f; for (int i = 0; i < n; i++) f.push_back(std::async(std::launch::async, fight, d, strike, who, i + 1, T));
    Res r; for (auto& q : f) { Res x = q.get(); r.kills += x.kills / n; r.left += x.left / n; r.dead += x.dead / n; r.hot += x.hot / n; for (int k = 0; k < Ship::XCount; k++) r.said[k] += x.said[k]; } return r;
}
static void show(const char* n, const Res& r) { printf("       %-10s %.1f kills, %3.0f%% left, %3.0f%% lost, %.0f s overheated | said", n, r.kills, r.left * 100, r.dead * 100, r.hot); for (int k : r.said) printf(" %d", k); puts(""); }

int main() {
    T(); R(); N(); auto cr = C(), ph = C(0, 3, 0, 2); auto ref = B({1, 3, 2, 3, 2, 3, 0, 3});
    struct Case { const char* n; std::shared_ptr<const Design> d; bool strike; double T; };
    for (Case c : {Case{"8 km ship against a strike group", T(), true, 150}, Case{"its refit with torpedoes and jammer", ref, true, 150}, Case{"cruiser duel", cr, false, 150}, Case{"cruiser with field and phantom", ph, false, 150}}) {
        printf("[%s]\n", c.n); Res a = many(c.d, c.strike, 0, 6, c.T), b = many(c.d, c.strike, 1, 6, c.T), k = many(c.d, c.strike, 2, 6, c.T); show("nobody", a); show("officer", b); show("captain AI", k);
        CHECK(b.kills > a.kills || b.left > a.left + .1, "better than an empty bridge"); CHECK(b.left > a.left - .02 && b.hot < 15, "and does not wear the ship out");
        int sum = 0; for (int x : b.said) sum += x; CHECK(sum / 6. < 60, "%.0f reports a fight", sum / 6.);
    }
    puts("[the captain's hand wins]"); {
        World w(3); int me = w.spawn("me", ref, {}, {1, 0, 0}), a = w.spawn("a", cr, {4e4, 0, 0}, {-1, 0, 0}), b = w.spawn("b", cr, {0, 6e4, 0}, {-1, 0, 0}); auto S = [&]() -> Ship& { return *w.find(me); }; auto run = [&](double s) { for (int i = 0; i < 60 * s; i++) w.step(); };
        run(5); CHECK(!S().in.radar && !S().in.weaponsFree, "off duty: touches nothing"); S().in.throttle = .4; w.order(S(), true); run(12); CHECK(S().in.radar && S().in.weaponsFree && S().in.target == a && S().in.gun, "takes over, nearest target"); CHECK(S().in.throttle == .4, "speed as ordered");
        S().in.target = b; S().xoPick = -1; run(5); CHECK(S().in.target == b, "keeps the captain's target"); w.touch(S(), Ship::XGuns); S().in.weaponsFree = false; w.touch(S(), Ship::XRadar); S().in.radar = false; run(40); CHECK(!S().in.weaponsFree && !S().in.radar, "what was switched off by hand stays off");
        w.touch(S(), Ship::XHelm); S().in.gun = false; S().in.manual = true; S().in.right = 1; run(3); CHECK(!S().in.gun && S().in.manual, "hand on the helm"); S().in.right = 0; run(40); CHECK(S().in.gun, "follows again after letting go");
        S().in.jam = false; S().xoHand.fill(-1e9); S().xoCalm = 0; run(.1); bool on = S().in.jam; w.order(S(), false); CHECK(on && !S().in.jam && !S().in.nano, "hands back without leaving the costly systems on");
        S().in.nano = true; w.order(S(), true); w.touch(S(), Ship::XNano); run(1); w.order(S(), false); CHECK(S().in.nano, "but what the captain switched on stays on");
    }
    puts("[dodge]"); {
        double miss[2]; for (int k = 0; k < 2; k++) { World w(3); int me = w.spawn("me", cr, {}, {0, 1, 0}); w.spawn("a", cr, {1.2e5, 0, 0}, {-1, 0, 0}); Ship& s = *w.find(me); if (k) w.order(s, true); for (int i = 0; i < 60; i++) w.step(); s.in.radar = true; s.in.throttle = 0; w.slugs.push_back({9001, w.ships[1]->id, s.pos + V3{8e4, 0, 0}, s.vel + V3{-1e4, 0, 0}, 900, 0, 1}); double m = 1e18; bool hit = false; for (int i = 0; i < 60 * 9; i++) { w.step(); for (auto& e : w.events) hit |= e.type == Event::Hit && e.to == me && e.spinal == 1; for (auto& g : w.slugs) if (g.id == 9001) m = std::min(m, len(g.pos - w.find(me)->pos)); } miss[k] = hit ? 0 : m; if (k) { for (int i = 0; i < 120; i++) w.step(); CHECK(w.find(me)->in.throttle == 0, "back to the ordered speed"); } }
        CHECK(miss[0] < 200 && miss[1] > miss[0] + 150, "slug passes %.0f m away, %.0f m without", miss[1], miss[0]);
    }
    puts(fails ? "FAILED" : "ALL PASSED"); return fails;
}
