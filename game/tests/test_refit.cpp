// Cruiser refits: every combination builds, costs what it says, and breaks the way it says.
#include <cstdio>
#include "refit.h"
#include "world.h"
static int fails = 0;
#define CHECK(c, ...) do { bool ok = (c); printf("  %s %s", ok ? "ok  " : "FAIL", #c); printf("  " __VA_ARGS__); puts(""); fails += !ok; } while (0)
static const Refit& R() { static Refit r = Refit::load(DATA_DIR "/spine.ship", DATA_DIR "/cruiser.refit"); return r; }
static auto D(int k, int d, int e, int s) { return R().make(Refit::code({k, d, e, s})); }
static int mod(const Ship& s, const char* n) { for (size_t i = 0; i < s.hull.d->modules.size(); i++) if (s.hull.d->modules[i].name == n) return int(i); return -1; }
static Slug shot(Ship& s, const char* n, double e, int kind = 0) { V3 c = s.hull.d->modules[mod(s, n)].center; V3 o = norm(V3{0, c.y, c.z}); return Slug{9000, -5, s.pos + rot(s.q, c + o * 60), s.vel + rot(s.q, o * -3000), e, 0, kind}; }
static bool saw(World& w, Event::Type t, int n) { for (int i = 0; i < n; i++) { w.step(); for (auto& e : w.events) if (e.type == t) return true; } return false; }
// pour fire into one module, all over it, until something happens
static bool wreck(World& w, Ship& s, const char* n, Event::Type want, double e = 250) {
    const auto& c = s.hull.d->modules[mod(s, n)].cells; bool got = false;
    for (size_t k = 0; k < 3 * c.size() && !got; k++) { V3 p = s.hull.d->pos(c[k * 7 % c.size()]), o = norm(V3{0, p.y + .1, p.z + .1}); w.slugs.push_back({9500u + uint32_t(k), -5, s.pos + rot(s.q, p + o * 60), s.vel + rot(s.q, o * -3500), e, 0, 2}); for (int i = 0; i < 2; i++) { w.step(); for (auto& v : w.events) got |= v.type == want; if (got) break; } }
    return got;
}
struct Duel { World w; Ship *a, *b; Duel(std::shared_ptr<const Design> x, double d = 3e4, std::shared_ptr<const Design> y = D(0, 0, 0, 0)) : w(7) { int i = w.spawn("a", x, {}, {1, 0, 0}), j = w.spawn("b", y, {d, 0, 0}, {-1, 0, 0}); a = w.find(i); b = w.find(j); a->in.radar = b->in.radar = true; a->in.target = j; b->in.target = i; } void run(double s) { for (int i = 0; i < 60 * s; i++) w.step(); } };

int main() {
    puts("[256 builds]"); {
        int bad = 0, dead = 0; double lo = 9, hi = 0;
        for (int c = 0; c < Refit::COUNT; c++) try {
            World w; Ship& s = *w.find(w.spawn("a", R().make(c), {}, {1, 0, 0})); w.step();
            for (auto& m : s.hull.mods) dead += !m.working(); double g = s.thrustMax() / s.hull.mass / G0; lo = std::min(lo, g); hi = std::max(hi, g);
        } catch (const std::exception& e) { if (!bad++) printf("  build %d: %s\n", c, e.what()); }
        CHECK(!bad && !dead, "all wired and attached; %.2f to %.2f g", lo, hi);
        bool same = true; for (int c = 0; c < 256; c++) same &= Refit::code(Refit::choices(c)) == c; CHECK(same, "codes round trip");
    }
    puts("[costs]"); {
        Hull a(D(0, 0, 0, 0)), b(D(0, 1, 0, 0)), c(D(1, 0, 0, 0)); CHECK(b.mass > a.mass * 1.25, "heavy armour +%.0f%% mass", 100 * (b.mass / a.mass - 1)); CHECK(c.mass > a.mass * 1.1, "torpedoes +%.0f%%", 100 * (c.mass / a.mass - 1));
        Ship n(1, "n", D(0, 0, 0, 0)), x(2, "x", D(0, 0, 3, 0)); CHECK(x.power() > 1.4 * n.power(), "second reactor %.0f GW against %.0f", x.power() / 1e9, n.power() / 1e9);
        CHECK(n.torpedoes() == 0 && Ship(3, "t", c.d).torpedoes() == 4, "canisters");
    }
    puts("[small phantom]"); {
        Duel d(D(0, 0, 0, 2)); d.run(16); int a = d.a->id; double s0 = d.b->tracks[a].sol; d.w.firePhantoms(a); d.w.step(); double s1 = d.b->tracks[a].sol; int n = 0; for (auto& s : d.w.ships) n += !s->real();
        CHECK(n == 1 && s1 > .3 * s0 && s1 < .6 * s0, "one decoy, solution %.2f -> %.2f", s0, s1); CHECK(d.b->in.target == a, "the lock is not lost"); d.run(19); CHECK(d.w.ships.size() == 2, "gone after 18 s");
        d.a->phantomCd = 0; d.a->energy = 6e10; d.w.firePhantoms(a); d.w.step(); CHECK(d.w.ships.size() == 3, "again"); DamageResult r; for (const char* m : {"DECOY_U", "DECOY_D"}) { auto g = shot(*d.a, m, 400); d.w.slugs.push_back(g); } d.run(3); CHECK(d.w.ships.size() == 2, "projectors shot away: the decoy dies with them");
    }
    puts("[field raises itself]"); {
        Duel d(D(0, 3, 0, 0), 5e4); d.run(10); CHECK(d.a->field == 0, "down while nothing comes"); Slug g{9001, d.b->id, {5e4, 0, 0}, {-1e4, 0, 0}, 900, 0, 1}; d.w.slugs.push_back(g); double top = 0; for (int i = 0; i < 60 * 9; i++) { d.w.step(); top = std::max(top, d.a->field); }
        CHECK(top > .5 && d.a->alive, "up to %.0f%% before the hit", top * 100); CHECK(d.a->field < .05, "and down again");
        d.a->in.field = true; d.run(4); CHECK(d.a->field > .9, "by hand it stays up"); for (int x = -1; x < 2; x++) for (int s : {-1, 1}) { d.w.slugs.push_back({9100u + x + s * 5, -5, d.a->pos + rot(d.a->q, V3{-52.5 + 2., s * 90., x * 4.}), d.a->vel + rot(d.a->q, V3{0, -s * 3000., 0}), 4000, 0, 2}); }
        double h0 = d.a->h(); bool down = false; DamageResult r; const auto& cells = d.a->hull.d->modules[mod(*d.a, "RING_A")].cells; for (int k = 0; k < 40 && !down; k++) { V3 c = d.a->hull.d->pos(cells[k * 7 % cells.size()]); V3 o = norm(V3{0, c.y, c.z}); d.w.slugs.push_back({9200u + k, -5, d.a->pos + rot(d.a->q, c + o * 30), d.a->vel + rot(d.a->q, o * -3000), 4000, 0, 2}); for (int i = 0; i < 6; i++) { d.w.step(); for (auto& e : d.w.events) down |= e.type == Event::FieldDown; } }
        CHECK(down && d.a->h() > h0 + .1, "ring broken: the field falls in, heat %.0f%% -> %.0f%%", h0 * 100, d.a->h() * 100);
    }
    puts("[second reactor]"); for (int save = 0; save < 2; save++) {
        Duel d(D(0, 0, 3, 0)); d.run(1); int m = mod(*d.a, "AUX"); bool fuse = wreck(d.w, *d.a, "AUX", Event::Fuse, 60);
        CHECK(fuse && d.a->fuse > 2.8, "hit: %.1f s to go", d.a->fuse); int before = 0; for (float h : d.a->hull.hp) before += h > 0; if (save) d.a->in.eject = true;
        CHECK(saw(d.w, save ? Event::Eject : Event::Blast, 200), "%s", save ? "thrown off in time" : "goes off"); int after = 0; for (float h : d.a->hull.hp) after += h > 0;
        CHECK(d.a->alive && d.a->hull.mods[m].eff == 0 && (save ? before - after <= 18 : before - after > 18), "%d cells lost, the ship lives", before - after); CHECK(std::abs(d.a->power() - 5e9) < 1e7, "back to the first reactor");
    }
    puts("[other parts]"); {
        { Duel d(D(0, 0, 0, 0)); d.run(8); d.w.fireSpinal(d.a->id); d.run(1); bool hit = wreck(d.w, *d.a, "SPINAL", Event::Burst, 400); CHECK(hit && d.a->blackout > 0, "charging gun hit: it goes off inside"); }
        { Duel d(D(3, 0, 0, 0)); d.run(4); bool arc = wreck(d.w, *d.a, "CAP_L", Event::Arc, 200); CHECK(arc && d.a->blackout > 3, "full drum hit: blackout %.1f s", d.a->blackout); }
        { Duel d(D(0, 0, 1, 0)); d.a->in.throttle = 1; d.run(4); bool v = false; for (int k = 0; k < 60 && !v; k++) { auto g = shot(*d.a, "ENG_A", 600, 2); g.id += k; g.pos += rot(d.a->q, V3{(k % 5 - 2) * 5., 0, 0}); d.w.slugs.push_back(g); v = saw(d.w, Event::Vent, 3); } V3 b = d.a->bow(); d.run(3); double off = std::acos(std::clamp(dot(b, d.a->bow()), -1., 1.)) * 57.3; CHECK(v && off > 2, "burst nozzle swings the bow %.0f deg", off); d.a->in.throttle = 0; d.run(25); CHECK(len(d.a->w) < .01, "and the ship recovers"); }
        { Duel d(D(1, 0, 0, 0)); d.run(20); d.w.fireTorpedoes(d.a->id); d.w.step(); int n = 0; for (auto& m : d.w.missiles) n += m.torp; CHECK(n == 4 && d.a->tReload > 34, "four torpedoes, reload %.0f s", d.a->tReload); d.run(5); CHECK(d.a->tReload < 31, "a captain's own reload runs too"); }
    }
    puts("[repeatable]"); { uint64_t h[2]; for (int k = 0; k < 2; k++) { World w(5); for (int i = 0; i < 4; i++) { int c[4] = {0xE5, 0x9E, 0x3B, 0x40}; w.spawn("s", R().make(c[i]), {i * 2e4, i % 2 * 2e4, 0}, {1, 0, 0}, true); } for (int i = 0; i < 60 * 60; i++) w.step(); h[k] = w.hash(); } CHECK(h[0] == h[1], "same seed, same fight"); }
    puts(fails ? "FAILED" : "ALL PASSED"); return fails;
}
