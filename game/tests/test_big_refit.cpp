// Refits of the 8 km ship: all 1296 build, each choice is on board only when chosen, and the new systems do what they say.
#include <cstdio>
#include <set>
#include "refit.h"
#include "world.h"
static int fails = 0;
#define CHECK(c, ...) do { bool ok = (c); printf("  %s %s", ok ? "ok  " : "FAIL", #c); printf("  " __VA_ARGS__); puts(""); fails += !ok; } while (0)
static const BigRefit& R() { static BigRefit r = BigRefit::load(DATA_DIR "/titan.ship", DATA_DIR "/titan.refit"); return r; }
static auto D(BigRefit::Opt o) { return R().make(BigRefit::code(o)); }
static int mod(const Ship& s, const char* n) { for (size_t i = 0; i < s.hull.d->modules.size(); i++) if (s.hull.d->modules[i].name == n) return int(i); return -1; }
struct Duel { World w; Ship *a, *b; Duel(BigRefit::Opt x, BigRefit::Opt y, double d) : w(7) { int i = w.spawn("a", D(x), {}, {1, 0, 0}), j = w.spawn("b", D(y), {d, 0, 0}, {-1, 0, 0}); a = w.find(i); b = w.find(j); a->in.radar = b->in.radar = true; a->in.target = j; b->in.target = i; } void run(double s) { for (int i = 0; i < 60 * s; i++) w.step(); } };

int main() {
    puts("[1296 builds]"); {
        int bad = 0, dead = 0, round = 0; double lo = 9, hi = 0; std::set<std::string> names;
        for (int c = 0; c < BigRefit::COUNT; c++) try {
            round += BigRefit::code(BigRefit::choices(c)) != c; auto d = R().make(c); names.insert(d->name); Ship s(1, "a", d); for (auto& m : s.hull.mods) dead += !m.working(); double g = s.thrustMax() / s.hull.mass / G0; lo = std::min(lo, g); hi = std::max(hi, g);
        } catch (const std::exception& e) { if (!bad++) printf("  build %d: %s\n", c, e.what()); }
        CHECK(!bad && !dead, "all wired and attached; %.2f to %.2f g", lo, hi); CHECK(!round && names.size() == 1296, "codes round trip, names differ");
        CHECK(BigRefit::code({0, 0, 0, 1, 0, 1, 0, 1}) == -1 && BigRefit::code({1, 0, 0, 1, 0, 1, 0, 1}) == BigRefit::code({0, 1, 0, 1, 0, 1, 0, 1}), "the same thing twice is no refit, the order does not matter");
    }
    puts("[only what was chosen]"); {
        Ship a(1, "a", D({0, 1, 0, 1, 0, 1, 0, 1})), b(2, "b", D({2, 3, 2, 3, 2, 3, 2, 3}));
        CHECK(a.hull.efficiency(Mod::Spinal) > 0 && b.hull.efficiency(Mod::Spinal) == 0 && a.torpedoes() == 0 && b.torpedoes() == 4, "main guns"); CHECK(a.turrets.size() == 16 && b.turrets.size() == 8, "turrets");
        CHECK(b.hull.efficiency(Mod::Jammer) > 0 && a.hull.efficiency(Mod::Jammer) == 0 && b.hull.efficiency(Mod::Foundry) > 0 && a.hull.efficiency(Mod::Foundry) == 0, "systems"); CHECK(b.power() > 1.4 * a.power() && a.hull.mass > 1.3 * b.hull.mass, "%.2f against %.2f TW, armour weighs", b.power() / 1e12, a.power() / 1e12); CHECK(a.spec().locks == 24 && b.spec().locks == 8, "channels");
        b.in.field = b.in.inertia = true; World w; Ship& c = *w.find(w.spawn("c", b.hull.d, {}, {1, 0, 0})); c.in.field = c.in.inertia = true; for (int i = 0; i < 120; i++) w.step(); CHECK(c.field < .01 && c.debt < .01, "asking for what is not there does nothing");
    }
    puts("[jammer]"); {
        double sol[2]; for (int k = 0; k < 2; k++) { Duel d({0, 1, 1, 2, 0, 1, 0, 1}, {0, 1, 1, 2, 0, 1, 2, 3}, 8e4); d.b->in.jam = k; d.run(14); sol[k] = d.a->tracks[d.b->id].sol; if (k) CHECK(d.b->in.jam, "stays on"); }
        CHECK(sol[1] < .8 * sol[0], "solution against it after 14 s: %.2f, without %.2f", sol[1], sol[0]);
        Duel d({0, 1, 1, 2, 0, 1, 0, 1}, {0, 1, 1, 2, 0, 1, 2, 3}, 8e4); d.b->in.jam = true; d.run(2); for (const char* n : {"JAM_L", "JAM_R"}) for (int c : d.b->hull.d->modules[mod(*d.b, n)].cells) d.b->hull.hp[c] = 0; d.b->hull.mods[mod(*d.b, "JAM_L")].eff = d.b->hull.mods[mod(*d.b, "JAM_R")].eff = 0; d.run(1); CHECK(!d.b->in.jam, "dishes gone: it falls silent");
    }
    puts("[siege torpedoes]"); {
        Duel d({0, 3, 1, 3, 0, 1, 0, 1}, {0, 1, 1, 3, 0, 1, 0, 1}, 2.5e4); int near = d.w.spawn("n", D({0, 1, 1, 3, 0, 1, 0, 1}), {2.5e4, 9000, 0}, {-1, 0, 0}); d.b->in.weaponsFree = false; for (auto& s : d.w.ships) for (size_t i = 0; i < s->hull.mods.size(); i++) if (s->hull.d->modules[i].type == Mod::Pd) s->hull.mods[i].eff = 0;
        int full = 0; for (float h : d.b->hull.hp) full += h <= 0; d.run(9); d.a->in.weaponsFree = false; d.w.fireTorpedoes(d.a->id); d.w.step(); int n = 0; for (auto& m : d.w.missiles) n += m.torp; CHECK(n == 4 && d.a->tReload > 45, "four away, reload %.0f s", d.a->tReload); bool burst = false; for (int i = 0; i < 60 * 60 && !burst; i++) { d.w.step(); for (auto& e : d.w.events) burst |= e.type == Event::Shock; }
        int lost = -full; for (float h : d.b->hull.hp) lost += h <= 0; (void)near; CHECK(burst, "one goes off; %d cells gone there", lost);
    }
    puts("[field turns torpedoes aside]"); {
        int hit[2]; for (int k = 0; k < 2; k++) { hit[k] = 0; for (int r = 0; r < 4; r++) { Duel d({0, 3, 1, 3, 0, 1, 0, 1}, {0, 1, k ? 0 : 1, k ? 1 : 3, 0, 1, 0, 1}, 3e4); for (int i = 0; i < r * 37; i++) d.w.step(); for (auto& s : d.w.ships) for (size_t i = 0; i < s->hull.mods.size(); i++) if (s->hull.d->modules[i].type == Mod::Pd) s->hull.mods[i].eff = 0;
            d.run(9); d.w.fireTorpedoes(d.a->id); d.b->in.field = k; std::set<uint32_t> live; for (int i = 0; i < 60 * 45; i++) { d.b->in.field = k; if (k) d.b->energy = std::max(d.b->energy, .5 * d.b->spec().cap_j); d.w.step(); for (auto& e : d.w.events) hit[k] += e.type == Event::Shock; } } }
        CHECK(hit[0] > 0 && hit[1] < .7 * hit[0], "%d of 16 burst at the ship with the field up, %d without", hit[1], hit[0]);
    }
    puts("[repeatable]"); { uint64_t h[2]; for (int k = 0; k < 2; k++) { World w(5); for (int i = 0; i < 2; i++) w.spawn("s", R().make(i ? 1200 : 77), {i * 6e4, 0, 0}, {1, 0, 0}, true); for (int i = 0; i < 60 * 30; i++) w.step(); h[k] = w.hash(); } CHECK(h[0] == h[1], "same seed, same fight"); }
    puts(fails ? "FAILED" : "ALL PASSED"); return fails;
}
