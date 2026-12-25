// The carrier and its craft: launch, attack, guard, return, lost bays, save for both sides.
#include "world.h"
#include <cstdio>
#include <cstdlib>
#include <chrono>
static int bad = 0;
#define CHECK(c, ...) do { if (!(c)) { bad++; printf("FAIL line %d: %s  ", __LINE__, #c); printf(__VA_ARGS__); puts(""); } } while (0)
static std::shared_ptr<const Design> load(const char* f) { return Design::load(std::string(DATA_DIR) + "/" + f); }
int main() {
    auto Q = load("carrier.ship"), D = load("destroyer.ship"), C = load("spine.ship");
    CHECK(Q->spec.craft == 24, "%g", Q->spec.craft);
    int bays = 0; for (auto& m : Q->modules) bays += m.type == Mod::Bay; CHECK(bays == 6, "%d", bays);
    {   // attack, then home
        World w(5); int a = w.spawn("Q", Q, {0, 0, 0}, {1, 0, 0}), b = w.spawn("C", C, {6e4, 5e3, 0}, {-1, 0, 0}); Ship* s = w.find(a);
        s->in.radar = true; s->in.weaponsFree = true; s->in.target = b; s->in.wing = 1; int most = 0; double near = 1e9, first = -1;
        for (int k = 0; k < int(180 / DT); k++) { w.step(); most = std::max(most, w.flying(*s)); Ship* o = w.find(b); if (first < 0 && !o->alive) first = k * DT; for (auto& c : w.crafts) near = std::min(near, len(c.pos - o->pos)); }
        printf("attack: at most %d out, nearest %.0f m, target left %.2f, dead at %.0f s, ready %d rearm %zu\n", most, near, w.find(b)->hull.left(), first, s->ready, s->rearm.size());
        CHECK(most >= 18, "%d", most); CHECK(w.find(b)->hull.left() < .97, "%.3f", w.find(b)->hull.left()); CHECK(s->hull.left() > .999, "own ship hit %.4f", s->hull.left());
        s->in.wing = 0; double t = 0; while (!w.crafts.empty() && t < 200) { w.step(); t += DT; }
        printf("home after %.0f s, ready %d rearm %zu\n", t, s->ready, s->rearm.size()); CHECK(w.crafts.empty(), "%zu still out", w.crafts.size());
        for (int k = 0; k < int(60 / DT); k++) w.step(); CHECK(s->ready + int(s->rearm.size()) <= 24, "%d", s->ready); CHECK(s->ready > 12, "%d", s->ready);
    }
    double left[2]; int hits[2] = {};
    for (int g = 0; g < 2; g++) {   // a raid by four destroyers, without and with the craft as guards
        World w(9); int a = w.spawn("Q", Q, {0, 0, 0}, {1, 0, 0}); Ship* s = w.find(a); s->in.radar = true; s->in.wing = g ? 2 : 0;
        for (int k = 0; k < 4; k++) { int i = w.spawn("D", D, {5e4, (k - 1.5) * 6e3, 0}, {-1, 0, 0}, true); w.find(i)->team = 1; }
        for (int k = 0; k < int(150 / DT); k++) { w.step(); for (auto& e : w.events) hits[g] += e.type == Event::Intercept && e.module < 0; }
        left[g] = w.find(a)->hull.left(); printf("raid, guard %d: hull %.3f, %d shot down by craft, craft %zu\n", g, left[g], hits[g], w.crafts.size());
    }
    CHECK(hits[1] > 0, "guards shot nothing down"); CHECK(left[1] >= left[0] - .02, "%.3f %.3f", left[1], left[0]);
    {   // no bays, no craft; same seed, same end
        World w(3); int a = w.spawn("Q", Q, {}, {1, 0, 0}); Ship* s = w.find(a); s->in.wing = 2; DamageResult r;
        for (int i = 0; i < Q->count(); i++) if (Q->type[i] == Mod::Bay) s->hull.damageCell(i, 1e9, r); s->hull.refresh(r);
        for (int k = 0; k < 300; k++) w.step(); CHECK(w.crafts.empty(), "%zu", w.crafts.size());
        uint64_t h[2]; for (int n = 0; n < 2; n++) { World v(77); v.spawn("Q", Q, {}, {1, 0, 0}, true); v.spawn("C", C, {9e4, 0, 0}, {-1, 0, 0}, true); for (int k = 0; k < 6000; k++) v.step(); h[n] = v.hash(); } CHECK(h[0] == h[1], "not the same twice");
    }
    {   // price of two full wings
        World w(4); w.spawn("Q", Q, {}, {1, 0, 0}, true); w.spawn("R", Q, {1.2e5, 0, 0}, {-1, 0, 0}, true); auto t0 = std::chrono::steady_clock::now(); size_t most = 0; int N = int(120 / DT);
        for (int k = 0; k < N; k++) { w.step(); most = std::max(most, w.crafts.size()); } double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count() / N;
        printf("two carriers: %zu craft, %.3f ms a step\n", most, ms); CHECK(ms < DT * 1000 * .25, "%.3f ms", ms);
    }
    puts(bad ? "FAILED" : "all good"); return bad != 0;
}
