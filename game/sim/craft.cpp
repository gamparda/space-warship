// The craft of a carrier: they leave through the tunnels, hunt what the captain has designated or shoot down what flies at the ship, come home when they are empty, and go out again.
#include "world.h"

namespace {
constexpr double ACC = 520, FAST = 3600, GUN = 6000, MUZZLE = 9000, FUEL = 260, HP = 120;
constexpr double IN = 260, OUT = 520;                  // how far behind and ahead of the middle of a bay the tunnel runs, m
double ease(double t) { t = std::clamp(t, 0., 1.); return t * t; }
}

// Steers towards a velocity with all it has.
static void steer(Craft& c, V3 want) {
    V3 dv = want - c.vel; double l = len(dv); c.acc = l > 1 ? dv * (std::min(ACC, l * 3) / l) : V3{};
    c.vel += c.acc * DT; c.pos += c.vel * DT; c.fuel -= DT; if (len(c.vel) > 1) c.dir = norm(l > 60 ? dv + c.vel * .02 : c.vel);
}

int World::flying(const Ship& s) const { int n = 0; for (auto& c : crafts) n += c.owner == s.id && c.state != Craft::Home; return n; }

void World::launchCraft(Ship& s) {
    const Spec& S = s.spec(); const Design& D = *s.hull.d; if (S.craft <= 0) return;
    std::vector<int> bays; for (size_t k = 0; k < D.modules.size(); k++) if (D.modules[k].type == Mod::Bay && s.hull.mods[k].working() && s.hull.mods[k].eff > .25) bays.push_back(int(k));
    for (auto& t : s.rearm) t -= DT * (bays.empty() ? 0 : s.fit(FLoader, .3));
    while (!s.rearm.empty() && s.rearm.front() <= 0) { s.rearm.erase(s.rearm.begin()); s.ready++; }
    int out = 0; for (auto& c : crafts) out += c.owner == s.id;
    if (!bays.empty() && out + s.ready + int(s.rearm.size()) < int(S.craft) && (s.buildT += DT) > 45) { s.buildT = 0; s.rearm.push_back(S.craft_t); }      // the workshop puts another one together
    s.launchT = std::max(0., s.launchT - DT);
    if (!s.able() || s.in.wing <= 0 || s.ready <= 0 || bays.empty() || s.launchT > 0 || s.blackout > 0 || s.busy || crafts.size() >= 200) return;
    if (s.in.wing == 1 && !quarry(s)) return;                                    // nobody to fly at
    const ModuleDef& m = D.modules[bays[s.bay++ % bays.size()]];
    Craft c; c.id = nextSlug++; c.owner = s.id; c.at = S.bay_y > 0 ? V3{m.center.x, std::copysign(S.bay_y, m.center.y), std::round(m.center.z / S.bay_z) * S.bay_z} : m.center; c.hp = HP; c.fuel = FUEL; c.weave = rng.uni() * 6.28; c.off = rng.gauss3(); c.slot = s.sent++;
    c.pos = s.pos + rot(s.q, c.at - V3{IN, 0, 0}); c.vel = s.vel; c.dir = s.bow(); crafts.push_back(c); s.ready--; s.launchT = 2.4 / bays.size();
    events.push_back({Event::Scramble, tick, s.id, s.id, int(&m - D.modules.data()), 0, c.pos, s.bow(), 0});
}

// Whom the craft go for: what is designated, otherwise the nearest thing the fire control holds.
Ship* World::quarry(Ship& s) {
    auto good = [&](int i) { Ship* o = find(i); auto t = s.tracks.find(i); return o && o->alive && t != s.tracks.end() && t->second.level >= 2 && !(s.team && o->team == s.team) && len(o->pos - s.pos) < 4e5 ? o : nullptr; };
    if (Ship* o = good(s.in.target)) return o;
    for (int i : s.locks) if (Ship* o = good(i)) return o;
    return nullptr;
}

void World::moveCraft() {
    for (auto& up : ships) if (up->real()) launchCraft(*up);
    if (crafts.empty()) return;
    std::vector<uint32_t> taken;                                                 // one hunter for each thing that comes at the ship
    for (auto& c : crafts) {
        Ship* s = find(c.owner); c.age += DT; c.gun = std::max(0., c.gun - DT); c.shot = 0;
        if (!s) { c.hp = 0; continue; }
        if (c.state == Craft::Launch) {                                          // along the rail and out at the bow, in the frame of the ship
            double t = c.age / 1.7, x = -IN + (IN + OUT) * ease(t); c.pos = s->pos + rot(s->q, c.at + V3{x, 0, 0}); double v = 2 * (IN + OUT) / 1.7 * std::min(1., t); c.vel = s->vel + rot(s->q, {v, 0, 0}); c.dir = s->bow(); c.acc = s->bow() * ACC;
            if (t >= 1) c.state = Craft::Fly;
            continue;
        }
        if (c.state == Craft::Home) {                                            // in at the stern, slowing down to the middle
            double t = std::min(1., c.age / 3), k = (1 - t) * (1 - t); c.pos = s->pos + rot(s->q, c.at + c.off * k); c.vel = s->vel + rot(s->q, c.off * (-2. / 3 * (1 - t))); c.dir = s->bow(); c.acc = {};
            if (t >= 1) { c.hp = -1; s->rearm.push_back(s->spec().craft_t * (1.6 - .6 * c.fuel / FUEL + (c.home < HP * .45 ? 1 : 0))); }
            continue;
        }
        bool guard = s->in.wing == 2 || (s->in.wing == 3 && c.slot % 2); Ship* o = guard || s->in.wing <= 0 || !s->alive ? nullptr : quarry(*s);
        bool back = s->in.wing <= 0 || c.fuel < 60 || c.hp < HP * .45 || (c.shells <= 0 && c.missiles <= 0);
        if (!s->alive) { if (c.fuel < 0 || c.age > 400) c.hp = 0; steer(c, c.vel); continue; }                    // nowhere to go back to
        if (back) {                                                              // round to the stern first, then up the glide path
            V3 L = unrot(s->q, c.pos - s->pos) - c.at; double side = std::hypot(L.y, L.z), R = s->spec().radius;
            if (L.x < -IN - 100 && L.x > -IN - 420 && side < 70) { c.state = Craft::Home; c.age = 0; c.home = c.hp; c.off = L; continue; }
            V3 g = L.x > -IN - 300 && side < R * .8 ? V3{L.x - 400, L.y * 4 + (L.y >= 0 ? 400 : -400), L.z * 2}                          // beside the ship: outwards and aft
                 : L.x > -IN - 900 && side > 200 ? V3{-IN - 1500, L.y * .7, L.z * .7} : V3{-IN - (side > 60 ? std::min(1400., 260 + side * 3) : 200), 0, 0};
            if (L.x < -IN - 100) g.y += std::copysign(.15 * (-L.x - IN - 100), c.at.y);          // past the engines, not through them
            V3 d = g - L; double q = len(d); steer(c, s->vel + rot(s->q, norm(d)) * std::min(FAST, std::sqrt(2 * ACC * .45 * q) + 30));
            if (c.fuel < -60) c.hp = 0;
            continue;
        }
        // what flies at the ship: missiles, torpedoes, the craft of others
        Missile* prey = nullptr; Craft* foe = nullptr; double bd = guard ? 5e4 : 4e3;
        if (guard) for (auto& m : missiles) { if (m.target != s->id || m.owner == s->id || m.hp <= 0 || std::find(taken.begin(), taken.end(), m.id) != taken.end()) continue; double d = len(m.pos - c.pos); if (d < bd && len(m.pos - s->pos) < 7e4) bd = d, prey = &m; }
        if (!prey) for (auto& e : crafts) { Ship* w = &e == &c || e.owner == c.owner || e.hp <= 0 || e.state != Craft::Fly ? nullptr : find(e.owner); if (!w || (s->team && w->team == s->team)) continue; double d = len(e.pos - c.pos); if (d < bd && len(e.pos - s->pos) < 7e4) bd = d, foe = &e; }
        if (prey || (foe && guard)) {
            V3 p = prey ? prey->pos : foe->pos, v = prey ? prey->vel : foe->vel, r = p - c.pos; double d = len(r), t = d / std::max(800., len(v - c.vel)); if (prey) taken.push_back(prey->id);
            steer(c, (d < 2500 ? v : s->vel) + norm(r + (v - s->vel) * std::min(t, 6.) * (d < 2500 ? 0 : 1)) * std::min(FAST, 300 + d * .6));
            if (d < 3200) {                                                      // a small laser
                double& hp = prey ? prey->hp : foe->hp; hp -= (prey ? prey->torp ? 500 : 130 : 45) * DT; c.shot = prey ? prey->id : foe->id;
                if (hp <= 0) events.push_back({prey ? Event::Intercept : Event::CraftLost, tick, s->id, prey ? prey->owner : foe->owner, -1, 0, p, v, prey ? prey->torp ? 4 : 2 : 0});
            }
            continue;
        }
        if (foe) { c.shot = foe->id; foe->hp -= 30 * DT; if (foe->hp <= 0) events.push_back({Event::CraftLost, tick, s->id, foe->owner, -1, 0, foe->pos, foe->vel, 0}); }
        if (!o) {                                                                // in a ring round the ship
            double R = s->spec().radius * 1.6 + 700, a = c.slot * 2.39996 + tick * DT * .16; V3 p = s->pos + rot(s->q, V3{(c.slot % 5 - 2) * R * .35, std::cos(a) * R, std::sin(a) * R}), r = p - c.pos;
            steer(c, s->vel + r * std::min(.9, FAST / std::max(1., len(r)))); c.fuel += DT * .75; continue;            // idling costs little
        }
        // attack: fast past the target, guns and missiles on the way in, out at the other side, round again
        double R = o->spec().radius, far = len(o->pos - c.pos); const Track& T = s->tracks[o->id]; V3 tp = far > 2.5e4 ? T.pos : o->pos, tv = far > 2.5e4 ? T.vel : o->vel;
        V3 side = norm(cross(tp - c.pos, c.off)), aim = tp + side * (R * .75 + 350), r = aim - c.pos; double d = len(r);
        if (c.away > 0) { c.away -= DT; steer(c, tv + norm(norm(c.pos - o->pos) + side * .5) * 1500); continue; }
        c.weave += DT * 2.6; V3 b = cross(norm(r), side); V3 want = tv + norm(r) * std::clamp(d * .3, 1100., FAST); if (d < 1.6e4) want += (side * std::cos(c.weave) + b * std::sin(c.weave)) * 260;
        steer(c, want);
        if (d < R + 900 || (d < R + 4000 && dot(r, c.vel - tv) < 0)) { c.away = 7 + 2 * rng.uni(); c.off = rng.gauss3(); }
        V3 los = o->pos - c.pos; double l = len(los);
        if (!s->in.weaponsFree) continue;
        if (c.missiles > 0 && l < R + 1.6e4 && c.gun <= 0 && missiles.size() < 800) {
            Missile q{nextSlug++, s->id, o->id, c.pos, c.vel}; q.dmg = s->spec().craft_dmg; q.dv = 5000; q.age = .5; q.weave = c.weave; const Design& O = *o->hull.d;
            for (int k = 0; k < 200; k++) { int i = int(rng.uni() * O.count()) % O.count(); if (o->hull.alive(i)) { q.off = O.pos(i); break; } }
            missiles.push_back(q); events.push_back({Event::Launch, tick, s->id, o->id, -1, 0, q.pos, norm(los), 2}); c.missiles--; c.gun = .7;
        } else if (c.shells > 0 && l < R + GUN && c.gun <= 0 && slugs.size() < 1500) {
            double t = l / MUZZLE; V3 p = o->pos + (o->vel - c.vel) * t + rng.gauss3() * (R * .22); V3 u = norm(p - c.pos); c.dir = u;
            slugs.push_back({nextSlug++, s->id, c.pos + u * 12, c.vel + u * MUZZLE, s->spec().craft_dmg * .16}); c.shells--; c.gun = .28;
        }
    }
    std::erase_if(crafts, [](const Craft& c) { return c.hp <= 0; });
}

void World::recall(Ship& s) {                                                    // the ship leaves this place: everybody who is out comes along
    int n = 0; for (auto& c : crafts) n += c.owner == s.id && c.hp > 0;
    std::erase_if(crafts, [&](const Craft& c) { return c.owner == s.id; }); for (int k = 0; k < n; k++) s.rearm.push_back(s.spec().craft_t);
}

// Carrier captain: stays far out, sends everything it has, keeps half at home while something is on its way here.
void World::herd(Ship& s, const Track& t) {
    V3 rel = t.pos - s.pos, to = norm(rel), v = s.vel - t.vel; double dist = len(rel);
    int inbound = 0; for (auto& m : missiles) inbound += m.target == s.id && m.owner != s.id; for (auto& c : crafts) if (Ship* o = find(c.owner); o && c.owner != s.id && !(s.team && o->team == s.team) && len(c.pos - s.pos) < 4e4) inbound++;
    s.in.wing = inbound > 14 ? 2 : inbound > 2 ? 3 : 1;
    if (dist < 1e5 && t.level >= 3 && s.phantomCd <= 0 && s.hull.efficiency(Mod::Decoy) > 0) firePhantoms(s.id);
    s.in.jam = s.h() < .7 && s.spec().jam_r > 0 && dist < s.spec().jam_r; s.in.match = s.in.gun = false;
    if (len(s.botJink) < .5) { V3 r = rng.gauss3(); s.botJink = norm(r - to * dot(r, to)); }
    V3 want = s.botJink * 150 + to * (dist > s.spec().best_hi ? 900 : dist < s.spec().best_lo ? -900 : 0), dv = want - v; double need = len(dv);
    s.in.aim = need > 60 ? norm(dv) : to; s.in.throttle = need > 60 && dot(s.bow(), s.in.aim) > .9 ? std::clamp(need / 250, .1, 1.) : 0;
}
