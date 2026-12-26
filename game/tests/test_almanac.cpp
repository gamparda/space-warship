// The explorer's log: every entry can be had with what is really in the catalogue, the start gives nothing away, the whole of it fits into a long journey, and a kept log survives anything.
//   test_almanac list      also prints the places for each entry
#include <chrono>
#include <cstdio>
#include <cstring>
#include <random>
#include "almanac.h"
#include "refit.h"
#include "voyage.h"
static int fails = 0;
#pragma GCC diagnostic ignored "-Wformat-zero-length"
#define CHECK(c, ...) do { bool ok = (c); printf("  %s %s  ", ok ? "ok  " : "FAIL", #c); printf("" __VA_ARGS__); puts(""); fails += !ok; } while (0)
static const Galaxy& G() { static Galaxy g = Galaxy::load(GALAXY); return g; }

struct Stop { int sys; char kind; int i; V3 at; std::vector<int> fills; };      // somewhere the drive can bring us: p a world, t a star, n a site, - where a fold ends
static V3 beside(const StarSystem& s, V3 c, double d) { return c + norm(V3{.3, .2, .9} + s.axis * .1) * d; }
static std::vector<Stop> stops() {
    std::vector<Stop> L;
    for (auto& s : G().sys) {
        auto put = [&](char k, int i, V3 at) {
            if (len(at) > s.edge * .95) return;                                  // the drive stops short of the edge
            Stop q{s.id, k, i, at, {}}; Gaze g = gazeAt(G(), s.id, at); g.tBody = g.tStar = g.tSys = 60;
            for (int e = 0; e < ALM_ENTRIES; e++) if (almanacFits(G(), e, g)) q.fills.push_back(e);
            L.push_back(q);
        };
        put('-', 0, beside(s, {}, s.arrive > 0 ? s.arrive : std::max(s.stars[0].r * 40, 1.496e11 * std::sqrt(s.stars[0].lum) * 1.6)));
        for (size_t i = 0; i < s.bodies.size(); i++) put('p', int(i), beside(s, s.bodies[i].pos, s.bodies[i].r + s.bodies[i].stop)), put('p', int(i), beside(s, s.bodies[i].pos, s.bodies[i].r + s.bodies[i].stop * .48));
        for (size_t i = 0; i < s.stars.size(); i++) { put('t', int(i), beside(s, s.stars[i].pos, s.stars[i].r * s.stars[i].stop)); if (s.cat == 1) put('t', int(i), beside(s, s.stars[i].pos, s.stars[i].r * 8.5)); }
        for (size_t i = 0; i < s.sites.size(); i++) put('n', int(i), s.sites[i].pos + V3{1.5e4, 0, 0});
        if (!s.cat) put('-', 1, norm(V3{.2, .3, .9}) * 1.6e13);
    }
    return L;
}
static std::string where(const Stop& q) { auto& s = G().sys[q.sys]; return s.name + (q.kind == 'p' ? "/" + s.bodies[q.i].name : q.kind == 't' ? "/" + s.stars[q.i].cls : q.kind == 'n' ? "/" + s.sites[q.i].name : ""); }

int main(int argc, char** argv) {
    setvbuf(stdout, nullptr, _IONBF, 0); const Galaxy& g = G(); auto L = stops(); bool list = argc > 1 && !strcmp(argv[1], "list");
    puts("every entry can be had");
    std::vector<std::vector<const Stop*>> by(ALM_ENTRIES); for (auto& q : L) for (int e : q.fills) if (by[e].empty() || by[e].back()->sys != q.sys || by[e].back()->i != q.i) by[e].push_back(&q);
    std::set<int> deeds{105, 106, 107, 108, 109, 110, 111, 112, 113}; int none = 0, cheap = 0, sum = 0;
    for (int e = 0; e < ALM_ENTRIES; e++) {
        int p = almanacPay(e); sum += p; cheap += p < 30 || p > 400;
        if (list) { printf("  %3d %4d cr %5zu  ", e, p, by[e].size()); for (size_t i = 0; i < by[e].size() && i < 5; i++) printf("%s; ", where(*by[e][i]).c_str()); puts(""); }
        if (by[e].empty() && !deeds.count(e)) { none++; printf("  nowhere: %d\n", e); }
    }
    CHECK(none == 0); CHECK(cheap == 0, "%d cr for all of them", sum);

    puts("at the Sun");
    { Almanac a; Watch w; V3 home = g.sys[0].sites[0].pos + V3{2e4, 0, 0}; int n = 0; for (int i = 0; i < 600; i++) n += almanacSee(g, a, w.step(g, 0, home, 1, true)); CHECK(n == 0, "%d by waiting at the first harbour", n);
      std::set<int> sun; for (auto& q : L) if (q.sys == 0) sun.insert(q.fills.begin(), q.fills.end()); for (int e : sun) printf("  %d", e); puts(""); CHECK(sun.size() <= 9, "%zu in the whole solar system", sun.size()); }

    puts("the whole log");
    { // greedy: always the stop that fills most; worlds that we are passing anyway come first
        std::set<int> open; for (int e = 0; e < ALM_ENTRIES; e++) if (!deeds.count(e)) open.insert(e);
        Almanac a; std::vector<int> all; int n = 0, at = 0, jumps = 0; double way = 0; std::set<const Stop*> used;
        auto go = [&](const Stop& q) {
            n++; used.insert(&q); if (q.sys != at) { way += g.ly(at, q.sys); almanacFold(g, a, at, q.sys, 5, &all); at = q.sys; jumps++; }
            Watch w; for (int i = 0; i < 40; i++) almanacSee(g, a, w.step(g, q.sys, q.at, 1, true, q.kind == 'n' && g.sys[q.sys].sites[q.i].kind == Site::Harbour ? q.i : -1), &all);
            for (int e : all) open.erase(e);
        };
        while (!open.empty()) {
            const Stop* best = nullptr; double most = 0;
            for (auto& q : L) { double k = 0; for (int e : q.fills) k += open.count(e); if (k > 0 && q.sys == at) k += .6; if (k > most) most = k, best = &q; }
            if (!best) break;
            go(*best);
        }
        int first = n; for (auto& q : L) { if (a.harbours.size() >= 25 && a.signals.size() >= 3 && a.systems.size() >= 50) break; if (used.count(&q) || q.kind != 'n') continue; int k = g.sys[q.sys].sites[q.i].kind; if (q.sys && !a.systems.count(q.sys) && (k == Site::Harbour || (k == Site::Signal && a.signals.size() < 3))) go(q); }
        CHECK(a.count() == ALM_ENTRIES, "%d", a.count()); for (int e = 0; e < ALM_ENTRIES; e++) if (!a.has(e)) printf("  missing %d\n", e);
        CHECK(n < 150, "%d stops, %d of them for harbours and the like, %d folds", n, n - first, jumps);
        CHECK(all.size() == ALM_ENTRIES && std::set<int>(all.begin(), all.end()).size() == ALM_ENTRIES, "each one told once");
        auto G1 = almanacGain(a, all); CHECK(G1.shelves.size() == ALM_GROUPS && G1.relics.size() == 2 && G1.cr > sum, "%d cr", G1.cr); CHECK(almanacGain(a, {}).cr == 0);

        puts("keeping it");
        std::string s = a.save(); Almanac b; CHECK(b.load(g, s) && b.save() == s && b.count() == ALM_ENTRIES, "%zu bytes", s.size()); CHECK(s.find_first_of(" \n") == std::string::npos);
        Almanac e; CHECK(e.load(g, Almanac{}.save()) && e.count() == 0); CHECK(!e.load(g, "") && !e.load(g, "alm2;e1,1,1") && !e.load(g, "alm12;e1,1,1"));
        CHECK(e.load(g, "alm1;e0,0,-1;e1,99999,-1;e2,0,500;e500,0,-1;e-1,0,-1;e3,nan,-1;e4,1e99,-1;;x;h7;s-4;s3;fnan;f-2;d9;e5") && e.count() == 1 && e.systems.size() == 1 && e.harbours.empty() && e.fold == 0 && e.hard == 0, "only what makes sense: %s", e.save().c_str());
        std::mt19937 R(7); int wrong = 0;
        for (int i = 0; i < 20000; i++) {
            std::string t = s.substr(0, R() % 3 ? s.size() : R() % s.size()); if (R() % 2) t = t.substr(0, 400); for (int k = R() % 12; k-- && t.size();) { size_t p = R() % t.size(); switch (R() % 4) { case 0: t[p] = char(R()); break; case 1: t.erase(p, R() % 9); break; case 2: t.insert(p, 1, "0123456789,;-.e\0shgfd"[R() % 21]); break; default: t.insert(p, t.substr(R() % t.size(), R() % 20)); } }
            Almanac c; bool ok = c.load(g, t); if (!ok && c.count()) wrong++;
            for (auto& q : c.at) wrong += q.sys >= int(g.sys.size()) || (q.sys >= 0 && q.body >= int(g.sys[q.sys].bodies.size())) || q.body < -1;
            Almanac d; if (ok && (!d.load(g, c.save()) || d.save() != c.save())) wrong++;
        }
        CHECK(wrong == 0, "%d of 20000 damaged lines", wrong);
        printf("  %s\n", Almanac{}.json({3, 4}).c_str());
    }

    puts("nonsense"); { Almanac a; Gaze z; int n = 0; for (int s : {-1, 5000}) { z.sys = s; z.body = z.star = 3; z.tBody = z.tStar = z.tSys = 99; n += almanacSee(g, a, z); } z.sys = 876; z.body = 70; z.star = 70; z.harbour = z.signal = 70; n += almanacSee(g, a, z) - 0; CHECK(!a.has(75) && a.harbours.empty() && a.signals.empty(), "%d", n); CHECK(almanacFold(g, a, 0, 0, 5) == 0 && almanacFold(g, a, -1, 7000, 5) == 0 && a.fold == 0); }

    puts("flown"); {
        auto D = Design::load(DATA_DIR "/destroyer.ship");
        auto fly = [&](int sys, Dest d) {
            const auto& s = g.sys[sys]; Voyage v(g, sys, beside(s, {}, s.arrive > 0 ? s.arrive : 1.496e11 * std::sqrt(s.stars[0].lum) * 1.6), 3); v.quiet = true; int me = v.w.spawn("me", D, {}, {1, 0, 0}); v.w.find(me)->team = 2; v.crew = {me}; v.head(d);
            std::string e = v.cruise(me, true); if (e.size()) printf("  refused: %s\n", e.c_str());
            Almanac a; Watch w; std::vector<int> f; for (int i = 0; i < 24 * 400 && v.w.find(me); i++) { v.step(); if (i % 24 == 0) almanacSee(g, a, w.step(g, v.sys, v.origin + v.w.find(me)->pos, 24 * DT, v.mode == Voyage::Free), &f); }
            printf("  %s:", s.name.c_str()); for (int e : f) printf(" %d", e); puts(""); return a;
        };
        auto find = [&](const char* n) { for (auto& s : g.sys) if (s.name == n) return s.id; return 0; };
        CHECK(fly(0, {'p', 7}).count() == 0, "Ceres is nothing new"); CHECK(fly(find("프록시마"), {'p', 1}).has(26)); CHECK(fly(find("시리우스"), {'t', 1}).has(66)); CHECK(fly(find("외뿔소자리 V616"), {'t', 0}).has(77)); CHECK(fly(find("리치"), {'p', 1}).has(54)); CHECK(fly(find("TON 618"), {'t', 0}).has(88));
    }

    puts("ruins"); for (int i = 0; i < RUINS; i++) { int s = ruinSystem(g, i), n = ruinSite(g, i); CHECK(ruin(i).id == i && s > 0 && n >= 0, "%s, site %d: %s, %.0f ly", s > 0 ? g.sys[s].name.c_str() : "?", n, n >= 0 ? g.sys[s].sites[n].name.c_str() : "?", s > 0 ? g.ly(0, s) : 0.); }
    printf(fails ? "%d FAILED\n" : "all good\n", fails); return fails != 0;
}
