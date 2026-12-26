// Rooms break down when they are hit; the crew mends them slowly, the captain quickly.
#include <cstdio>
#include "../sim/world.h"
static int bad = 0;
static void check(bool c, const char* s) { printf("%s  %s\n", c ? "ok  " : "FAIL", s); bad += !c; }
int main(int argc, char** argv) {
    std::string root = argc > 1 ? argv[1] : "data";
    for (const char* f : {"spine", "destroyer", "sniper", "titan"}) {
        auto D = Design::load(root + "/" + f + ".ship"); printf("%s: %zu rooms\n", f, D->rooms.size());
        World w(3); Ship& s = *w.find(w.spawn(f, D, {}, {1, 0, 0})); V3 at = D->rooms.empty() ? D->modules[0].center : D->rooms[0].at;
        double p0 = s.power(), g0 = s.thrustMax();
        w.fault(s, at, at, 0); check(s.faults.empty(), "armour that holds: nothing breaks");
        for (int i = 0; i < 200 && s.faults.empty(); i++) w.fault(s, at, at, 5);
        check(s.faults.size() == 1, "a hit through a room breaks something"); if (s.faults.empty()) continue;
        w.fault(s, at, at, 50); check(s.faults.size() == 1, "not two at once");
        s.crews.resize(1); s.doused.assign(FCount, 1); s.faults = {{FBreaker, 1, 0}, {FEngine, 1, 0}}; check(s.power() < .75 * p0 && s.thrustMax() < .7 * g0, "breaker and engine controls count");
        int t = 0; while (s.faults.size() == 2 && t < 6000) { w.step(); t++; } check(t > 58 * 60 && t < 100 * 60 && s.faults[0].kind == FEngine, "one party needs its way and a minute for the first");
        t = 0; while (!s.faults.empty() && t < 6000) { s.fix = FEngine; s.fixT = .6; w.step(); t++; } check(t > 5 * 60 && t < 8 * 60, "the captain seven seconds"); check(s.power() > .99 * p0 && s.thrustMax() > .99 * g0, "all well again");
        s.ammo = 100; s.missiles = 20; s.heat = 0; s.crews.clear(); s.faults = {{FFire, 1, 0}}; bool burnt = false; for (int i = 0; i < 45 * 60; i++) { w.step(); for (auto& e : w.events) burnt |= e.type == Event::Burnt; } check(burnt && s.ammo == 85 && s.missiles == 17 && s.fit(FFire, 0) == 1, "a fire left alone reaches the ammunition");
        s.faults = {{FFire, 1, 0}}; burnt = false; for (int i = 0; i < 12 * 60; i++) { s.fix = FFire; s.fixT = .6; w.step(); } check(s.ammo == 85 && s.faults.empty(), "a fire put out does not");
        s.faults = {{FPump, 1, 0}}; w.respawn(s, {}, {1, 0, 0}); check(s.faults.empty(), "a new ship has none");
    }
    printf(bad ? "%d FAILED\n" : "ALL PASSED\n", bad); return bad != 0;
}
