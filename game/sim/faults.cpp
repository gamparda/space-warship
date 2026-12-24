// What goes wrong in the rooms when the ship is hit, beside the parts that are shot away: a breaker falls out, a pump stops, a fire starts.
// The crew sees to it by itself, one thing after another; the captain can walk there and do it in a tenth of the time.
#include "world.h"

const char* const FAULTS[FCount] = {"breaker", "pump", "engine", "fire", "loader", "arc", "sensor", "server", "gun"};
constexpr double CREW = 60, HAND = 7, BURN = 40, REST = 10;          // seconds: the crew's work, the captain's, until a fire reaches the ammunition, between two faults

double Ship::fit(int fault, double hurt) const { for (auto& f : faults) if (f.kind == fault) return hurt; return 1; }

void World::fault(Ship& s, V3 a, V3 b, int killed, double extra) {
    if (!s.alive || !s.real() || killed <= 0 || s.faultT > 0 || s.faults.size() >= 3) return;
    const Design& D = *s.hull.d; int best = -1; double bd = 1e18;
    auto look = [&](int kind, V3 at, double r) {
        if (s.fit(kind, 0) == 0) return;
        V3 u = b - a; double l = dot(u, u), t = l > 0 ? std::clamp(dot(at - a, u) / l, 0., 1.) : 0, d = len(at - (a + u * t)) / (r + extra);
        if (d < 1 && d < bd) { bd = d; best = kind; }
    };
    for (auto& q : D.rooms) look(q.fault, q.at, q.r);
    if (D.rooms.empty()) {                                                        // no plan of the rooms in the design: they lie at the parts they serve
        static const Mod AT[FCount] = {Mod::Reactor, Mod::Radiator, Mod::Engine, Mod::Magazine, Mod::Launcher, Mod::Capacitor, Mod::Sensor, Mod::Core, Mod::Turret};
        for (auto& m : D.modules) for (int k = 0; k < FCount; k++) if (m.type == AT[k]) look(k, m.center, D.cell * 1.6);
    }
    if (best < 0 || rng.uni() > std::min(.75, .25 + .05 * killed)) return;
    s.faults.push_back({best, 1, 0}); s.faultT = REST; events.push_back({Event::Fault, tick, s.id, s.id, -1, best, {}, {}, 0});
}

void World::tend(Ship& s) {
    s.faultT = std::max(0., s.faultT - DT); s.fixT = std::max(0., s.fixT - DT);
    if (!s.alive) s.faults.clear();
    if (s.faults.empty()) return;
    size_t crew = 0; for (size_t i = 0; i < s.faults.size(); i++) if (s.faults[i].kind == FFire) crew = i;          // a fire first, otherwise in the order they came
    for (size_t i = 0; i < s.faults.size(); i++) {
        auto& f = s.faults[i]; f.age += DT; if (i == crew) f.left -= DT / CREW; if (s.fixT > 0 && s.fix == f.kind) f.left -= DT / HAND;
        if (f.kind == FFire) s.heat += .003 * s.spec().heat_j * DT;
        if (f.kind == FFire && f.age > BURN && f.left > 0) { f.left = 0; s.ammo = int(s.ammo * .85); s.missiles = int(s.missiles * .85); s.heat += .08 * s.spec().heat_j; events.push_back({Event::Burnt, tick, s.id, s.id, -1, f.kind, {}, {}, 0}); }
        else if (f.left <= 0) events.push_back({Event::Mended, tick, s.id, s.id, -1, f.kind, {}, {}, 0});
    }
    std::erase_if(s.faults, [](auto& f) { return f.left <= 0; });
}
