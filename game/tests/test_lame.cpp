// Ships that are hard to kill: crippled without the command deck, brought back by the repair parties; fires that spread, extinguishers, doors, air let out.   test_lame DATADIR
#include <cstdio>
#include <cstdlib>
#include <string>
#include "../sim/world.h"
static int bad = 0;
#define CHECK(c, ...) do { bool ok = (c); printf("%s %s: ", ok ? "ok  " : "FAIL", #c); printf("" __VA_ARGS__); puts(""); bad += !ok; } while (0)
static void deck(Ship& s) { DamageResult r; for (int i = 0; i < s.hull.d->count(); i++) if (s.hull.d->type[i] == Mod::Core) s.hull.damageCell(i, 1e9, r); s.hull.refresh(r); }
static int count(World& w, Event::Type t, int to = -1) { int n = 0; for (auto& e : w.events) n += e.type == t && (to < 0 || e.to == to); return n; }
static void bare(Ship& s) { s.doused.assign(FCount, 1); }              // extinguishers spent
struct Tally { int fires = 0, dry = 0, saved = 0, burnt = 0, spread = 0, lame = 0, lit = 0, whole = 0; };
// A shot of a turret every few seconds from all sides, for five minutes. A fire is saved when it is out before it has spread or reached the ammunition.
static Tally steady(std::shared_ptr<const Design> D, int seed, double every) {
    World w(seed); int id = w.spawn("s", D, {}, {1, 0, 0}); Ship& s = *w.find(id); Rng g; g.s ^= seed * 77773ull; Tally t; bool open[FCount] = {}; double next = 1;
    for (double T = 0; T < 300 && s.able(); T += DT) {
        if (T > next) { next = T + every * (.5 + g.uni()); V3 to = D->modules[size_t(g.uni() * D->modules.size()) % D->modules.size()].center + g.gauss3() * D->cell * 2, n = norm(g.gauss3()); w.slugs.push_back({uint32_t(1e6 + T * 60), -1, s.pos + rot(s.q, to) + n * 3000, s.vel + n * -1e4, 120 * D->spec.hp_k, 0, 0}); }
        w.step(); s.heat = 0;
        for (auto& e : w.events) {
            if ((e.type == Event::Fault && e.count == FFire) || e.type == Event::Spread) t.fires++, open[e.count] = true;
            if (e.type == Event::Doused) t.dry++, t.saved += open[e.count], open[e.count] = false;
            if (e.type == Event::Spread) t.spread++, open[e.module] = false;
            if (e.type == Event::Burnt) t.burnt++, open[e.count] = false;
        }
        for (int k = 0; k < FCount; k++) if (open[k]) { bool on = false; for (auto& f : s.faults) on |= f.kind == k && f.burn >= 0; if (!on) open[k] = false, t.saved++; }
    }
    for (bool o : open) t.fires -= o; t.lame = !s.able(); t.lit = t.fires > 0; t.whole = t.lit && !t.spread && !t.burnt; return t;
}
int main(int argc, char** argv) {
    std::string dir = argc > 1 ? argv[1] : "data"; auto L = [&](const char* n) { return Design::load(dir + "/" + n + ".ship"); };
    puts("[a captain's ship]");
    for (const char* n : {"spine", "destroyer", "sniper", "frigate", "patrol", "wolfhound", "titan"}) {
        World w(5); int id = w.spawn("me", L(n), {}, {1, 0, 0}), by = w.spawn("e", L("patrol"), {9e6, 0, 0}, {1, 0, 0}); Ship& s = *w.find(id); s.in.throttle = 1; s.in.radar = true; for (int i = 0; i < 180; i++) w.step(); double was = s.hull.left();
        deck(s); w.events.clear(); w.kill(s, by); CHECK(s.alive && !s.able() && !s.doomed() && s.lame == 90 && count(w, Event::Lame) == 1 && !count(w, Event::Killed) && w.find(by)->kills == 0, "%s", n);
        s.queued = 3; w.fireSpinal(id); w.fireMissiles(id); CHECK(s.spool == 0, "no gun"); int t = 0, back = 0; double thr = 0; for (; t < 60 * 100 && !back; t++) { w.step(); back = count(w, Event::Revived); if (t == 180) thr = s.throttle; }
        CHECK(thr == 0 && s.missiles == int(s.spec().m_ammo), "drifts, and shoots nothing"); CHECK(back && t > 40 * 60 && t < 70 * 60, "%s back after %.0f s, core at %.2f", n, t / 60., s.hull.efficiency(Mod::Core));
        CHECK(s.able() && s.hull.coreAlive && s.hull.efficiency(Mod::Core) < .7 && s.hull.left() > was - .06, "%.3f of the hull, was %.3f", s.hull.left(), was); for (int i = 0; i < 180; i++) w.step(); CHECK(s.throttle > .9, "under way again");
    }
    puts("[an ordinary one]"); {
        World w(5); int id = w.spawn("e", L("frigate"), {}, {1, 0, 0}, true), a = w.spawn("a", L("spine"), {9e6, 0, 0}, {1, 0, 0}), b = w.spawn("b", L("spine"), {-9e6, 0, 0}, {1, 0, 0}); Ship& s = *w.find(id);
        deck(s); w.kill(s, a); CHECK(s.doomed() && s.lame == 15, "15 s"); w.kill(s, b); w.kill(s, -1); int t = 0; for (; s.alive && t < 6000; t++) w.step(); CHECK(t > 14 * 60 && t < 16 * 60 && count(w, Event::Killed) == 1, "dead after %.1f s", t / 60.); CHECK(w.find(a)->kills == 0 && w.find(b)->kills == 1, "whoever shot last");
        w.respawn(s, {}, {1, 0, 0}); CHECK(s.able(), "a new one"); deck(s); w.kill(s, a); while (s.alive) w.step(); CHECK(w.find(a)->kills == 1, "or whoever crippled it");
        w.respawn(s, {}, {1, 0, 0}); s.stout = true; deck(s); w.kill(s, a); CHECK(s.lame == 90 && s.holds(), "a stout one holds out"); w.respawn(s, {}, {1, 0, 0}); CHECK(s.stout, "and stays stout");
        s.stout = false; s.chief = a; deck(s); w.kill(s, a); CHECK(s.lame == 90, "so does one that goes along"); w.crash(s); CHECK(!s.alive, "nobody lives through a planet");
    }
    puts("[too little left]"); {
        World w(5); Ship& s = *w.find(w.spawn("me", L("spine"), {}, {1, 0, 0})); deck(s); w.kill(s, -1); DamageResult r; for (int i = 0; i < s.hull.d->count() && s.hull.left() >= .24; i++) if (s.hull.alive(i)) s.hull.damageCell(i, 1e9, r), s.hull.version++;
        w.kill(s, -1); CHECK(!s.alive, "%.2f of the hull", s.hull.left());
    }
    puts("[shot at all the time]"); {
        int back = 0; for (int k = 0; k < 6; k++) { World w(20 + k); Ship& s = *w.find(w.spawn("me", L("spine"), {}, {1, 0, 0})); deck(s); w.kill(s, -1); V3 c; for (auto& m : s.hull.d->modules) if (m.type == Mod::Core) c = m.center;
            for (int i = 0; i < 60 * 95 && s.alive && s.lame > 0; i++) { if (i % 150 == 0) { V3 n = norm(w.rng.gauss3()); w.slugs.push_back({uint32_t(1e6 + i), -1, s.pos + rot(s.q, c + w.rng.gauss3() * 30) + n * 2000, n * -1e4, 120, 0, 0}); } w.step(); } back += s.able(); }
        CHECK(back <= 1, "%d of 6 came back", back);
    }
    puts("[fire]");
    for (const char* n : {"spine", "destroyer", "frigate", "titan"}) {
        World w(3); Ship& s = *w.find(w.spawn("me", L(n), {}, {1, 0, 0})); auto run = [&](double t, Event::Type e) { int k = 0; for (int i = 0; i < 60 * t; i++) { w.step(); s.heat = 0; k += count(w, e); } return k; };
        s.faults = {{FFire, 1, 0}}; CHECK(run(3.5, Event::Doused) == 1 && s.faults.empty(), "%s: the extinguisher, once", n); s.faults = {{FFire, 1, 0}}; CHECK(run(3.5, Event::Doused) == 0 && s.faults.size() == 1, "not twice"); s.faults.clear();
        w.respawn(s, {}, {1, 0, 0}); s.faults = {{FFire, 1, 0}}; CHECK(run(3.5, Event::Doused) == 1, "a new ship has them full"); bare(s);
        s.crews.clear(); s.faults = {{FFire, 1, 0}}; CHECK(run(24, Event::Spread) == 0 && run(2, Event::Spread) == 1 && s.faults.size() == 2 && s.faults[1].burn >= 0, "spreads after 25 s"); int more = run(52, Event::Spread); CHECK(more >= 2 && s.faults.size() <= 6, "and on");
        s.faults = {{FFire, 1, 0}}; CHECK(w.door(s, FFire, true) && run(30, Event::Spread) == 0, "not through a shut door"); w.door(s, FFire, false);
        s.ammo = 100; s.faults = {{FEngine, 1, 0}}; s.faults[0].burn = 0; w.door(s, FEngine, true); CHECK(run(60, Event::Burnt) == 0, "only the magazine cooks off"); w.door(s, FEngine, false);
        s.crews.resize(2); s.crews[0] = {2, FEngine, 0, 0}; s.faults = {{FEngine, 1, 0}}; s.faults[0].burn = 1; CHECK(w.vent(s, FEngine) && !w.vent(s, FEngine) && !w.vent(s, FPump), "air out");
        CHECK(run(.1, Event::Vented) == 1 && s.crews[0].kind == 3, "whoever was in there is hurt"); run(4, Event::Vented); CHECK(s.faults[0].burn >= 0, "still burning"); run(1.5, Event::Vented); CHECK(s.faults[0].burn < 0 && s.fit(FEngine, .5) == .5, "out, and the room is of no use"); bool in = false; for (int i = 0; i < 60 * 22; i++) { w.step(); in |= s.crews[1].kind == 2; } CHECK(!in, "nobody goes in"); run(3, Event::Vented); run(100, Event::Vented); CHECK(s.faults.empty(), "then it is mended");
    }
    puts("[the parties]"); {
        World w(3); Ship& s = *w.find(w.spawn("me", L("spine"), {}, {1, 0, 0})); bare(s); CHECK(s.crews.size() == 3 && Ship(9, "t", L("titan")).crews.size() == 4 && Ship(9, "p", L("patrol")).crews.size() == 2, "2 to 4"); auto run = [&](double t) { for (int i = 0; i < 60 * t; i++) w.step(); };
        s.crews.resize(1); s.first = FSensor; s.faults = {{FBreaker, 1, 0}, {FSensor, 1, 0}}; run(1); CHECK(s.crews[0].kind == 1 && s.crews[0].room == FSensor && s.crews[0].way > 0, "what the captain wants first"); s.faults.push_back({FFire, 1, 0}); run(1); CHECK(s.crews[0].room == FFire, "but a fire before that");
        s.first = -1; s.faults = {{FBreaker, 1, 0}}; run(1); while (s.crews[0].kind == 1) w.step(); int t = 0; while (!s.faults.empty()) w.step(), t++; CHECK(t > 58 * 60 && t < 62 * 60, "one party a minute"); s.crews.resize(2); s.faults = {{FBreaker, 1, 0}}; run(40); t = 0; s.faults.assign(1, {FBreaker, 1, 0}); while (!s.faults.empty()) w.step(), t++; CHECK(t > 28 * 60 && t < 32 * 60, "two parties half of it");
        s.faults = {{FBreaker, 1, 0}}; for (auto& c : s.crews) c = {2, FBreaker, 0, 0}; V3 at; for (auto& q : s.hull.d->rooms) if (q.fault == FBreaker) at = q.at; w.fault(s, at, at, 3); CHECK(s.crews[0].kind == 3 && s.crews[0].hurt == 60, "hurt by a hit"); run(61); CHECK(s.crews[0].kind != 3, "back after a minute");
    }
    puts("[steady fire]"); {
        int fires = 0, saved = 0, sfires = 0, lit = 0, whole = 0; for (const char* n : {"spine", "destroyer", "sniper", "frigate", "missile", "greyhound", "wolfhound"}) { Tally t; auto D = L(n); for (int k = 0; k < 30; k++) { Tally q = steady(D, k + 1, 1.5); t.fires += q.fires; t.dry += q.dry; t.saved += q.saved; t.burnt += q.burnt; t.spread += q.spread; t.lame += q.lame; t.lit += q.lit; t.whole += q.whole; }
            printf("     %-10s %3d fires: %3d put out (%d by themselves), %d spread, %d reached the ammunition; crippled %d of 30; %d of %d ships lost nothing to fire\n", n, t.fires, t.saved, t.dry, t.spread, t.burnt, t.lame, t.whole, t.lit); lit += t.lit; whole += t.whole; fires += t.fires; saved += t.saved; sfires += t.fires - t.dry; }
        double q = double(saved) / fires; CHECK(q > .65 && q < .85, "%.0f%% of %d fires; without the extinguishers %.0f%%", q * 100, fires, 100. * (saved - (fires - sfires)) / sfires); double k = double(whole) / lit; CHECK(k > .65 && k < .85, "%.0f%% of %d burning ships lost nothing to a fire", k * 100, lit);
    }
    printf(bad ? "%d FAILED\n" : "ALL PASSED\n", bad); return bad != 0;
}
