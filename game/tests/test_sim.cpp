#include <cstdio>
#include <functional>
#include "world.h"
static int fails = 0;
#define CHECK(c, ...) do { bool ok = (c); printf("  %s %s", ok ? "ok  " : "FAIL", #c); printf("  " __VA_ARGS__); puts(""); fails += !ok; } while (0)
static auto D() { static auto d = Design::load(DATA_DIR "/spine.ship"); return d; }
static int mod(const char* n) { for (size_t i = 0; i < D()->modules.size(); i++) if (D()->modules[i].name == n) return int(i); return -1; }
static void kill(Hull& h, int x0, int x1, int y0, int y1, int z0, int z1, DamageResult& r) {
    for (int x = x0; x <= x1; x++) for (int y = y0; y <= y1; y++) for (int z = z0; z <= z1; z++) h.damageCell(h.d->idx(x, y, z), 1e9, r);
    h.refresh(r);
}
static double timeTo(World& w, Track& t, int lvl, double lim) { double s = 0; while (t.level < lvl && s < lim) { w.step(); s += DT; } return s; }

int main() {
    puts("[mass]"); {
        Hull h(D());
        CHECK(h.mass > 5e7 && h.mass < 3e8, "%.0f t", h.mass / 1000);
        CHECK(std::abs(h.com.y) < 3 && std::abs(h.com.z) < 3, "com %.1f %.1f %.1f", h.com.x, h.com.y, h.com.z);
        CHECK(h.inertia.m[1][1] > 5 * h.inertia.m[0][0], "roll is easy, pitch is hard");
    }
    puts("[flight]"); {
        World w; int a = w.spawn("a", D(), {1.496e11, 0, 0}, {1, 0, 0}); Ship& s = *w.find(a);     // 1 AU out: precision check
        printf("  forward %.2f g\n", s.thrustMax() / s.hull.mass / G0);
        s.in.aim = {-1, .001, 0}; double t = 0;
        while (t < 200 && !(dot(s.bow(), norm(s.in.aim)) > .99999 && len(s.w) < 1e-3)) { w.step(); t += DT; }
        CHECK(t > 20 && t < 80, "180 deg flip in %.1f s", t);
        s.in.throttle = 1; for (int i = 0; i < 600; i++) w.step(); s.in.throttle = 0; for (int i = 0; i < 180; i++) w.step();
        V3 v = s.vel; for (int i = 0; i < 3600; i++) w.step();
        CHECK(len(s.vel - v) < 1e-9 && len(v) > 50, "coasts at %.1f m/s with no drag", len(v));
        DamageResult r; kill(s.hull, 0, 5, 11, 13, 11, 13, r);
        s.in.throttle = 1; double off = 0;
        auto fly = [&] { off = 0; for (int i = 0; i < 1200; i++) { w.step(); off = std::max(off, std::acos(std::min(1., dot(s.bow(), norm(s.in.aim))))); } };
        fly(); CHECK(off < .01, "one engine lost: RCS still holds the bow (%.3f deg)", off * 57.3);
        kill(s.hull, 0, 5, 15, 17, 11, 13, r); fly();
        CHECK(off > .2, "two engines lost on one side: thrust overpowers RCS, %.0f deg off", off * 57.3);
    }
    puts("[swept collision]"); {
        int hit = 0; const int N = 200;
        for (int i = 0; i < N; i++) {
            World w; int a = w.spawn("a", D(), {0, 0, 0}, {1, 0, 0}); w.spawn("b", D(), {1e6, 0, 0}, {1, 0, 0});
            w.slugs.push_back({9, 2, {0, -5000 - 167. * i / N, 5}, {0, 1e4, 0}, 120, 0, 0});
            for (int k = 0; k < 90; k++) w.step();
            hit += w.find(a)->hits.size() == 1;
        }
        CHECK(hit == N, "%d/%d phases hit, none tunnelled", hit, N);
    }
    puts("[power, severing, magazine]"); {
        Hull h(D()); DamageResult r; int fu = mod("TUR_FU");
        kill(h, 21, 21, 14, 14, 15, 15, r);
        CHECK(h.mods[fu].powered, "one bus cut: redundant line still feeds the bow");
        kill(h, 21, 21, 14, 14, 13, 13, r);
        CHECK(!h.mods[fu].powered, "both buses cut: bow turret dark");
        CHECK(h.mods[mod("ENG_A")].powered, "engines still lit");
        Hull g(D()); DamageResult q; kill(g, 40, 40, 0, 28, 0, 28, q);
        CHECK(q.severed.size() > 500 && g.mods[fu].eff == 0 && g.coreAlive, "bow cut off: %zu cells drift away", q.severed.size());
        CHECK(g.mass < h.mass, "ship is lighter");
        Hull m(D()); int c = D()->modules[mod("MAG_F")].cells[0]; DamageResult z; m.damageCell(c, 999, z); m.refresh(z);
        CHECK(z.detonated.size() == 1 && z.killed.size() > 40, "magazine blast destroys %zu cells", z.killed.size());
    }
    puts("[penetration]"); {
        Hull a(D()), b(D());
        auto side = a.penetrate({120, -400, 5}, {120, 400, 5}, 120), rs = b.penetrate({-60, -400, 5}, {-60, 400, 5}, 120);
        auto bow = Hull(D()).penetrate({900, 15, 15}, {-900, 15, 15}, 120);
        CHECK(rs.killed.size() > bow.killed.size(), "same slug: flank %zu cells, bow shield %zu", rs.killed.size(), bow.killed.size());
        CHECK(side.hit && bow.hit);
        auto sp = Hull(D()).penetrate({-60, -400, 5}, {-60, 400, 5}, 1500);
        CHECK(sp.killed.size() > 5 * rs.killed.size(), "spinal gun %zu cells", sp.killed.size());
    }
    puts("[radar and lock-on]"); {
        auto run = [&](bool radar, double dist, auto f) { World w(3); int a = w.spawn("a", D(), {}, {1, 0, 0}), b = w.spawn("b", D(), {dist, 0, 0}, {-1, 0, 0});
            Ship& s = *w.find(a); s.in.radar = radar; s.in.target = b; w.step(); f(w, s, *w.find(b), s.tracks[b]); };
        run(true, 6e4, [&](World& w, Ship& s, Ship& o, Track& t) {
            double t2 = timeTo(w, t, 2, 100), t3 = t2 + timeTo(w, t, 3, 100), t4 = t3 + timeTo(w, t, 4, 100);
            CHECK(t2 < t3 && t3 < t4 && t4 < 40, "radar: track %.1fs, solution %.1fs, component %.1fs", t2, t3, t4);
            CHECK(t.sigma < 20, "position error %.1f m", t.sigma);
            CHECK(o.tracks[s.id].level >= 1, "and the target knows it is being painted");
            for (int i = 0; i < 360; i++) { o.in.throttle = (i / 60) % 2; w.step(); }
            double q0 = t.sol; for (int i = 0; i < 1800; i++) { o.in.throttle = (i / 120) % 2; w.step(); q0 = std::min(q0, t.sol); }
            CHECK(q0 < .95, "jinking target shakes the solution down to %.2f", q0);
            DamageResult r; kill(s.hull, 30, 32, 13, 15, 18, 18, r); kill(s.hull, 30, 32, 13, 15, 10, 10, r);
            for (int i = 0; i < 600; i++) w.step();
            CHECK(t.level == 0, "sensors shot away: blind");
        });
        run(false, 6e4, [&](World& w, Ship&, Ship& o, Track& t) {
            CHECK(t.level == 1); double t3 = timeTo(w, t, 3, 300);
            CHECK(t3 > 60 && t3 < 200, "passive only: solution after %.0f s", t3);
            CHECK(o.tracks[1].level < 3, "target never gets a solution on us");
        });
        run(true, 8e6, [&](World& w, Ship&, Ship& o, Track& t) { for (int i = 0; i < 400; i++) w.step(); CHECK(t.level >= 2 && len(t.pos - o.pos) < 5000, "radar finds a silent ship at 8,000 km, %.0f m off", len(t.pos - o.pos)); });
        run(true, 1.2e7, [&](World& w, Ship&, Ship&, Track& t) { for (int i = 0; i < 400; i++) w.step(); CHECK(t.level == 0, "but not at 12,000 km"); });
        run(false, 5e5, [&](World& w, Ship&, Ship& o, Track& t) {
            for (int i = 0; i < 400; i++) w.step();
            CHECK(t.level == 0, "silent ship at 500 km is invisible");
            o.in.throttle = 1; for (int i = 0; i < 200; i++) w.step(); CHECK(t.level == 1, "until it lights its engines");
        });
    }
    puts("[gunnery]"); {
        for (double dist : {3e4, 6e4, 1e5}) {
            World w(7); int a = w.spawn("a", D(), {}, {1, .3, 0}), b = w.spawn("b", D(), {dist, 0, 0}, {0, 1, 0}); Ship& s = *w.find(a);
            s.in.radar = s.in.weaponsFree = true; s.in.target = b; w.find(b)->vel = {0, 300, 40};
            int fired = 0, hits = 0; for (int i = 0; i < 60 * 90; i++) { w.step(); for (auto& e : w.events) { fired += e.type == Event::Fire; hits += e.type == Event::Hit; } }
            printf("  %3.0f km, coasting target: %d fired, %d hit, alive=%d\n", dist / 1000, fired, hits, w.find(b)->alive);
            if (dist < 7e4) CHECK(fired > 10 && hits > fired / 4);
        }
        World w; int a = w.spawn("a", D(), {}, {1, 0, 0}), b = w.spawn("b", D(), {2e4, 0, 0}, {0, 1, 0}); Ship& s = *w.find(a);
        double e0 = s.energy; w.fireSpinal(a); bool f = false; for (int i = 0; i < 300; i++) { w.step(); for (auto& e : w.events) f |= e.type == Event::SpinalFire; if (f) break; }
        CHECK(f && s.energy == 0 && s.blackout > 5 && e0 > 5e10, "spinal shot empties the capacitor, blackout %.0f s", s.blackout);
        for (int i = 0; i < 120; i++) w.step();
        CHECK(!w.find(b)->hits.empty(), "and lands %zu cells of damage at 20 km", w.find(b)->hits.empty() ? 0 : w.find(b)->hits[0].cells.size());
    }
    puts("[by eye]"); {                                                           // every sensor shot away: near ships are still seen, and shot at, only worse
        for (double dist : {5e3, 1e4, 2e4, 4e4}) {
            int hits[2] = {}, fired[2] = {}, lvl = 0; double t3 = -1; for (int blind = 0; blind < 2; blind++) for (int seed = 1; seed < 4; seed++) {
                World w(seed); int a = w.spawn("a", D(), {}, {1, .3, 0}), b = w.spawn("b", D(), {dist, 0, 0}, {0, 1, 0}); Ship& s = *w.find(a);
                if (blind) { DamageResult r; for (int i = 0; i < D()->count(); i++) if (int m = D()->owner[i]; m >= 0 && D()->modules[m].type == Mod::Sensor) s.hull.damageCell(i, 1e9, r); s.hull.refresh(r); }
                s.in.radar = s.in.weaponsFree = true; s.in.target = b; w.find(b)->vel = {0, 100, 40};
                for (int i = 0; i < 60 * 60; i++) { w.step(); for (auto& e : w.events) if (e.from == a) { fired[blind] += e.type == Event::Fire; hits[blind] += e.type == Event::Hit; } if (blind) { lvl = std::max(lvl, s.tracks[b].level); if (t3 < 0 && s.tracks[b].level >= 3) t3 = i * DT; } }
            }
            printf("  %2.0f km: %d of %d hit with sensors, %d of %d by eye, level %d after %.0f s\n", dist / 1000, hits[0], fired[0], hits[1], fired[1], lvl, t3);
            if (dist < 3e4) CHECK(lvl == 3 && fired[1] > 10 && hits[1] > 0 && hits[1] * double(fired[0]) < .8 * hits[0] * double(fired[1])); else CHECK(lvl == 0 && fired[1] == 0);
        }
    }
    puts("[switched off]"); {
        auto put = [](Ship& s, Mod t, bool off) { for (size_t k = 0; k < s.hull.mods.size(); k++) if (s.hull.d->modules[k].type == t) s.hull.mods[k].off = off; DamageResult r; s.hull.refresh(r); return int(r.lostPower.size()); };
        double turned[3], gone[3]; int shots[3], lost = 0;
        for (int k = 0; k < 3; k++) {                                              // as it is; thrusters, engines and guns off; off and on again
            World w(6); int a = w.spawn("a", D(), {}, {1, 0, 0}), b = w.spawn("b", D(), {2e4, 0, 0}, {0, 1, 0}); Ship& s = *w.find(a); s.in.radar = s.in.weaponsFree = true; s.in.target = b; s.in.aim = {0, 1, 0}; s.in.hold = true; s.in.throttle = 1;
            for (int p = k; p > 0; p--) for (Mod t : {Mod::Rcs, Mod::Engine, Mod::Turret}) lost += put(s, t, p == k);
            int am = int(s.ammo); V3 v0 = s.vel; for (int i = 0; i < 60 * 40; i++) w.step(); turned[k] = std::acos(std::clamp(s.bow().x, -1., 1.)); gone[k] = len(s.vel - v0); shots[k] = am - int(s.ammo);
        }
        printf("  turned %.2f %.2f %.2f rad, speed %.0f %.0f %.0f m/s, shots %d %d %d\n", turned[0], turned[1], turned[2], gone[0], gone[1], gone[2], shots[0], shots[1], shots[2]);
        CHECK(turned[0] > .3 && turned[1] < .02 && std::abs(turned[2] - turned[0]) < .1, "no turning without thrusters");
        CHECK(gone[0] > 50 && gone[1] < 3 && gone[2] > 50, "no speed without engines"); CHECK(shots[0] > 0 && shots[1] == 0 && shots[2] > 0, "no shots without guns"); CHECK(lost == 0, "nobody reports a loss of power");
    }
    puts("[spinal gun laying]"); {
        World w(4); int a = w.spawn("a", D(), {}, {1, .4, 0}), b = w.spawn("b", D(), {6e4, 0, 0}, {0, 1, 0}); Ship& s = *w.find(a);
        w.find(b)->vel = {0, 400, 50}; s.in.radar = s.in.gun = true; s.in.target = b;
        double t = 0; while (t < 120 && !(s.gunErr >= 0 && s.gunErr < 12 / 6e4 && t > 30)) { w.step(); t += DT; }
        double worst = 0; for (int i = 0; i < 300; i++) { w.step(); worst = std::max(worst, s.gunErr); }
        CHECK(worst * 6e4 < 25, "crossing target at 400 m/s: bow stays within %.0f m at 60 km", worst * 6e4);
        w.fireSpinal(a); for (int i = 0; i < 60 * 8; i++) w.step();
        CHECK(w.find(b)->hits.size() == 1, "shot lands: %zu cells", w.find(b)->hits.empty() ? 0 : w.find(b)->hits[0].cells.size());
    }
    puts("[determinism and duels]"); {
        uint64_t h[2]; int done = 0;
        for (int k = 0; k < 2; k++) { World w(5); w.spawn("a", D(), {}, {1, 0, 0}, true); w.spawn("b", D(), {8e4, 0, 0}, {-1, 0, 0}, true); for (int i = 0; i < 6000; i++) w.step(); h[k] = w.hash(); }
        CHECK(h[0] == h[1], "%016llx", (unsigned long long)h[0]);
        for (int k = 0; k < 6; k++) { World w(20 + k); w.spawn("a", D(), {}, {1, 0, 0}, true); w.spawn("b", D(), {8e4, 9e3, 0}, {-1, 0, 0}, true);
            int i = 0; for (; i < 60 * 900 && w.ships[0]->alive && w.ships[1]->alive; i++) w.step();
            bool e = !(w.ships[0]->alive && w.ships[1]->alive); done += e; printf("  duel %d: %s after %.0f s, hits %zu/%zu\n", k, e ? "kill" : "undecided", i * DT, w.ships[0]->hits.size(), w.ships[1]->hits.size()); }
        CHECK(done >= 4, "%d of 6 decided", done);
    }
    puts("[bad data]"); {
        int bad = 0; for (const char* t : {"size 5 5 5\nbox hull - 0 9 0 0 0 0 0", "size 3 3 3\nbox hull - 0 2 0 2 0 2 0", "size 0 1 1", "size 3 1 1\nbox reactor R 0 0 0 0 0 0 0\nbox core C 2 2 0 0 0 0 0"})
            try { Hull h(Design::parse(t)); } catch (const std::exception&) { bad++; }
        CHECK(bad == 4, "broken designs are rejected");
    }
    printf("\n%s (%d failed)\n", fails ? "FAILED" : "ALL PASSED", fails);
    return fails != 0;
}
