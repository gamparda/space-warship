// The ram (role 4, ram.ship): does it reach what it aims at, what does it do there, what does it cost it?   test_ram DATADIR [fights]
#include "../sim/world.h"
#include <cstdio>
#include <cstdlib>
#include <string>
static int bad = 0;
#define CHECK(c, ...) do { printf("%s  ", (c) ? "ok  " : "FAIL"); printf(__VA_ARGS__); puts(""); if (!(c)) bad++; } while (0)
static double left(const Ship& s) { int n = 0, a = 0; const Design& D = *s.hull.d; for (int i = 0; i < D.count(); i++) if (D.type[i] != Mod::Empty) n++, a += s.hull.alive(i); return double(a) / n; }
int main(int c, char** v) {
    std::string dir = c > 1 ? v[1] : "data"; int N = c > 2 ? atoi(v[2]) : 12; auto R = Design::load(dir + "/ram.ship");
    {   // straight in at 1 km/s: one blow, a trench, its own bow bent, and the push goes both ways
        auto T = Design::load(dir + "/freighter.ship"); World w(3); int a = w.spawn("ram", R, {-3000, 0, 0}, {1, 0, 0}), b = w.spawn("t", T, {0, 0, 0}, {0, 1, 0}); Ship &s = *w.find(a), &o = *w.find(b); s.team = 1; o.team = 2; o.bot = true; o.truce = false; o.in.radar = true; s.vel = {1000, 0, 0}; s.in.target = b;
        double m = s.hull.mass * s.vel.x; int hits = 0, warned = 0; for (int i = 0; i < 60 * 6; i++) { w.step(); if (!s.rams) for (auto& d : w.dangers(o)) warned += d.kind == 3 && d.from == a; for (auto& e : w.events) hits += e.type == Event::Hit && e.spinal == 5; }
        CHECK(s.rams == 1 && hits > 0, "struck %d time, %d cuts", s.rams, hits); CHECK(warned > 30, "the other one is warned, for %.1f s", warned / 60.); CHECK(left(o) < .97, "target %.0f%% whole", 100 * left(o)); CHECK(left(s) > .85 && s.alive, "ram %.0f%% whole", 100 * left(s)); CHECK(s.vel.x < 950, "slowed to %.0f m/s (momentum %.2g)", s.vel.x, m);
    }
    {   // a friend is left alone, and so is a neutral captain it did not aim at
        World w(4); int a = w.spawn("ram", R, {-3000, 0, 0}, {1, 0, 0}), b = w.spawn("t", R, {0, 0, 0}, {0, 1, 0}); w.find(a)->team = w.find(b)->team = 2; w.find(a)->vel = {1000, 0, 0}; for (int i = 0; i < 360; i++) w.step(); CHECK(w.find(a)->rams == 0 && left(*w.find(b)) == 1, "passes through a friend");
    }
    {   // a captain who only picks the target and says: into it
        int hit = 0; for (int i = 0; i < 10; i++) { World w(80 + i); int a = w.spawn("ram", R, {-2.2e4, 0, 1e3}, {1, 0, 0}), b = w.spawn("t", Design::load(dir + "/spine.ship"), {2.2e4, 0, 0}, {-1, 0, 0}, true); Ship& s = *w.find(a); s.team = 1; w.find(b)->team = 2; s.in.radar = s.in.weaponsFree = true; s.in.target = b; s.in.match = true; for (int t = 0; t < 60 * 120 && s.alive && !s.rams; t++) w.step(); hit += s.rams > 0; if (!i) CHECK(s.in.match || !s.alive, "the order stands"); }
        CHECK(hit >= 7, "a captain's order runs down a cruiser %d times in 10", hit);
    }
    for (const char* n : {"spine", "destroyer", "freighter", "carrier"}) {      // by itself, against captains who know what it is
        double rams = 0, win = 0, first = 0, l0 = 0, l1 = 0; for (int i = 0; i < N; i++) { World w(50 + i); int a = w.spawn("ram", R, {-2.2e4, 0, 1e3}, {1, 0, 0}, true), b = w.spawn("t", Design::load(dir + "/" + n + ".ship"), {2.2e4, 0, 0}, {-1, 0, 0}, true); Ship &s = *w.find(a), &o = *w.find(b); s.team = 1; o.team = 2; int t = 0, f = 0; for (; t < 60 * 240 && s.alive && o.alive; t++) { w.step(); if (!f && s.rams) f = t; }
            rams += s.rams; first += f / 60.; l0 += left(s); l1 += left(o); win += s.alive && !o.alive; }
        printf("      against %-10s %.1f blows, first after %.0f s, ram %.0f%% whole, other %.0f%% whole, kills %.0f%%\n", n, rams / N, first / N, 100 * l0 / N, 100 * l1 / N, 100 * win / N); if (std::string(n) == "freighter") CHECK(rams >= N * .8, "it does catch a freighter");
    }
    printf(bad ? "%d FAILED\n" : "PASSED\n", bad); return bad != 0;
}
