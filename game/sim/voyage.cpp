// Travel: cruise inside a system, jumps between stars, and what happens on the way.
#include "voyage.h"
#include "mission.h"

namespace {
constexpr double TAU_IN = 4.4, TAU_OUT = 2.2, TURN = .3, FAR = 60;               // s of travel per e-fold of distance; rad/s with the drive up; radii within which a body pulls
V3 anyPerp(V3 n) { V3 a = cross(n, {0, 0, 1}); return len(a) > .05 ? norm(a) : norm(cross(n, {1, 0, 0})); }
Q4 swing(V3 from, V3 to, double most) {                                          // shortest turn, limited
    V3 ax = cross(from, to); double s = len(ax), a = std::atan2(s, dot(from, to));
    if (a < 1e-9) return {};
    if (s < 1e-9) ax = anyPerp(from);
    return axisAngle(ax, std::min(a, most));
}
}

Voyage::Voyage(const Galaxy& g, int system, V3 at, uint64_t seed) : G(g), w(seed), sys(system), origin(at) { done.assign(here().sites.size(), 0); settle(); }

V3 Voyage::place(Dest d) const {
    const StarSystem& s = here();
    if (d.kind == 'p' && d.i >= 0 && d.i < int(s.bodies.size())) return s.bodies[d.i].pos;
    if (d.kind == 'n' && d.i >= 0 && d.i < int(s.sites.size())) return s.sites[d.i].pos;
    if (d.kind == 't' && d.i >= 0 && d.i < int(s.stars.size())) return s.stars[d.i].pos;
    return origin;
}
// how close the drive takes us, from the centre
double Voyage::radius(Dest d) const {
    const StarSystem& s = here();
    if (d.kind == 'p' && d.i >= 0 && d.i < int(s.bodies.size())) return s.bodies[d.i].r + s.bodies[d.i].stop;
    if (d.kind == 't' && d.i >= 0 && d.i < int(s.stars.size())) return s.stars[d.i].r * s.stars[d.i].stop;
    return d.kind == 'n' ? 1.5e4 : 0;
}
void Voyage::head(Dest d) {
    const StarSystem& s = here(); size_t n = d.kind == 'p' ? s.bodies.size() : d.kind == 'n' ? s.sites.size() : d.kind == 't' ? s.stars.size() : 0;
    if (d.i < 0 || d.i >= int(n)) d = {};
    dest = d; hand = false; trip = distance();
    if (mode == Cruise && !quiet) ambushAt = -1;
}
double Voyage::distance() const { return dest.kind ? std::max(0., len(place(dest) - origin) - radius(dest)) : 0; }
double Voyage::altitude(V3 at, int& body) const {
    double best = 1e30, alt = 1e30; body = -1; const auto& B = here().bodies;
    for (size_t i = 0; i < B.size(); i++) { double a = len(B[i].pos - at) - B[i].r; if (a / B[i].r < best) { best = a / B[i].r; alt = a; body = int(i); } }
    return alt;
}
int Voyage::foes(double within) const {
    int n = 0; for (auto& s : w.ships) if (s->bot && s->team == 1 && s->alive && !s->doomed() && s->real()) for (int c : crew) { Ship* m = const_cast<World&>(w).find(c); if (m && len(m->pos - s->pos) < within) { n++; break; } }
    return n;
}
bool Voyage::pinned() const {
    for (auto& s : w.ships) if (s->bot && s->team == 1 && s->able() && s->real()) { auto it = s->tracks.find(lead); Ship* m = const_cast<World&>(w).find(lead); if (m && it != s->tracks.end() && it->second.level >= 3 && len(m->pos - s->pos) < 1e5) return true; }
    return false;
}
int Voyage::harbour() const {
    if (mode == Cruise || mode == Jump) return -1;
    const auto& N = here().sites; for (size_t i = 0; i < N.size(); i++) if (N[i].kind == Site::Harbour && len(N[i].pos - origin) < DOCK) return int(i);
    return -1;
}

// ------------------------------------------------------------------ orbit and hazards
void Voyage::settle() {                                                          // a circular path that needs no thrust, the way the planet turns
    int b; altitude(b); drift = {}; still = false; if (b < 0) return;
    for (auto& n : here().sites) if (len(n.pos - origin) < 1e6) { still = true; return; }      // next to something we came for: stay with it
    const Body& B = here().bodies[b]; V3 r = origin - B.pos; double d = len(r); if (d > B.r * FAR) return;
    V3 n = norm(r); axis = B.pole - n * dot(B.pole, n); axis = len(axis) > .05 ? norm(axis) : anyPerp(n); drift = cross(axis, n) * std::sqrt(B.mu / d);
}
void Voyage::hazards() {
    if (mode == Free) for (auto& t : here().stars) if (t.dense() && len(t.pos - origin) < t.r * 60 + 1e6) for (auto& up : w.ships) {      // near a hole or a neutron star one end of the ship is pulled harder than the other
        Ship& s = *up; if (!s.real() || !s.alive) continue;
        double q = len(origin + s.pos - t.pos) / t.r; if (q > (t.cls == "BH" ? 5 : 12) * s.spec().shade + (1 - s.spec().shade)) continue;      // behind a parasol nearly to the edge
        if (!s.bot && tideT <= 0) { notes.push_back({"tide", 0, s.id}); tideT = 6; }
        if (int(w.tick) % 24 == 0) w.rip(s, 300);
        if (q < 1.05) { w.crash(s); notes.push_back({"crash", -1, s.id}); }
    }
    tideT -= DT;
    int b; altitude(b); if (b < 0) return;
    const Body& B = here().bodies[b]; V3 r = origin - B.pos; double d = len(r); bool near = d < B.r * FAR;
    auto pull = [&](V3 at) { V3 q = at - B.pos; double l = std::max(len(q), B.r * .5); return q * (-B.mu / (l * l * l)); };
    V3 g0 = pull(origin); if (near && mode == Free && !still) { origin = B.pos + rot(axisAngle(axis, std::sqrt(B.mu / (d * d * d)) * DT), r); drift = cross(axis, norm(r)) * std::sqrt(B.mu / d); }
    warnT -= DT; bool low = false;
    for (auto& up : w.ships) {
        Ship& s = *up; if (!s.real()) continue;
        if (near && mode == Free) s.vel += (pull(origin + s.pos) - g0) * DT;       // what is left of gravity when everything falls together
        if (mode == Cruise || mode == Jump) continue;
        int own; altitude(origin + s.pos, own); const Body& B = here().bodies[own < 0 ? b : own];      // the world under this ship: it may have flown far from the zero point
        V3 up3 = origin + s.pos - B.pos; double alt = len(up3) - B.r; if (alt > B.stop * .5) continue;
        V3 n = norm(up3);
        if (s.alive && alt < B.stop * .45 && (s.xo || s.bot)) { s.in.match = s.in.gun = s.in.manual = false; s.in.aim = n; s.xoHand[Ship::XHelm] = w.tick * DT; s.in.throttle = dot(s.bow(), n) > .7 ? 1 : 0; }     // whoever has the helm pulls up
        if (!s.bot && warnT <= 0 && s.alive) { notes.push_back({alt < B.air ? "air" : "low", int(alt / 1000), s.id}); low = true; }
        if (alt < B.air) {
            double k = 1 - alt / B.air; s.heat += s.spec().heat_j * (.02 + .5 * k * k) * DT; s.vel += (drift * -1 - s.vel) * (.02 * k * k * DT);
            if (k > .45 && int(w.tick) % 24 == 0) w.rip(s, 60 + 200 * k);
        }
        if (alt < 0 && s.alive) { w.crash(s); notes.push_back({"crash", b, s.id}); }
    }
    if (low) warnT = 6;
}

// ------------------------------------------------------------------ cruise
double Voyage::clear(const Body& b) const {                                      // the height we keep; less when the place we are going to lies lower than that
    double S = b.r + b.stop; if (dest.kind == 'n' && !hand) { double d = len(place(dest) - b.pos); if (d < S * 1.25) S = std::max(b.r + std::min(b.stop, b.air + 5e4), d * .75); } return S;
}
V3 Voyage::heading(V3 p) const {                                                 // towards the destination, round whatever is in the way
    V3 to = place(dest) - p; double D = len(to); V3 dir = norm(to); const auto& B = here().bodies; double first = 1e30; V3 out = dir;
    auto round = [&](V3 at, double S, bool own) {
        V3 rel = at - p; double along = dot(rel, dir), d = len(rel); if (own || along <= 0 || along > D || along > first) return;
        V3 miss = p + dir * along - at; double m = len(miss); if (m > S * 1.06) return;
        V3 n = m > 1 ? norm(miss) : anyPerp(dir); first = along;
        if (d > S * 1.2) out = norm(at + n * (S * 1.18) - p);
        else { V3 u = norm(-rel), tan = dir - u * dot(dir, u); tan = len(tan) > 1e-3 ? norm(tan) : anyPerp(u); out = norm(tan + u * std::clamp((S * 1.18 - d) / S * 4, -.2, 1.)); }
    };
    for (size_t i = 0; i < B.size(); i++) round(B[i].pos, clear(B[i]), dest.kind == 'p' && dest.i == int(i));
    const auto& T = here().stars; for (size_t i = 0; i < T.size(); i++) round(T[i].pos, T[i].r * T[i].stop, dest.kind == 't' && dest.i == int(i));
    return out;
}
double Voyage::left(V3 p) const {                                                // straight on until the place where the drive lets go
    return dest.kind ? std::max(0., len(place(dest) - p) - radius(dest)) : 1e30;
}
double Voyage::limit(V3 p, V3 dir) const {                                       // the emptier space is, the faster: distance to the nearest thing, over a few seconds
    double v = std::max(0., here().edge - len(p)) / TAU_IN; if (dot(p, dir) < 0) v = here().edge / TAU_OUT;
    auto by = [&](V3 at, double r, double S) {
        V3 rel = at - p; double along = dot(rel, dir), d = len(rel), alt = std::max(d - r, (S - r) * .3), miss2 = d * d - along * along;
        if (along > 0 && miss2 < S * S) v = std::min(v, d <= S ? 0 : (along - std::sqrt(S * S - miss2)) / TAU_IN);
        else v = std::min(v, alt / TAU_OUT);
    };
    for (auto& b : here().bodies) by(b.pos, b.r, clear(b));
    for (auto& s : here().stars) by(s.pos, s.r, s.r * s.stop);
    if (dest.kind == 'n' && !hand) v = std::min(v, left(p) / TAU_IN);
    return v;
}
static std::string fit(const Ship& s, Mod m) { return !s.able() ? "dead" : s.hot ? "hot" : s.blackout > 0 ? "dark" : s.hull.efficiency(m) <= .05 ? "engine" : ""; }
bool Voyage::snared(const Ship& s) const {
    for (auto& o : w.ships) if (o->spec().snare > 0 && o->real() && o->able() && !o->truce && o->team != s.team && o->blackout <= 0 && !o->hot && o->hull.efficiency(Mod::Jammer) > .3 && len(o->pos - s.pos) < o->spec().snare) return true;
    return false;
}
std::vector<int> Voyage::fleet() const { auto f = crew; for (auto& s : w.ships) if (s->chief >= 0 && s->alive && s->real()) f.push_back(s->id); return f; }
void Voyage::along(int ship) { party.push_back(ship); for (auto& s : w.ships) if (s->chief == ship && s->alive && s->real()) party.push_back(s->id); }
bool Voyage::whole() const { for (int c : crew) if (std::find(party.begin(), party.end(), c) == party.end()) return false; return true; }
std::string Voyage::cruise(int ship, bool on) {
    Ship* s = w.find(ship); if (!s) return "";
    if (asked && on) answer(false);                                              // running is an answer too
    if (!on) {
        if (mode == Charge || mode == JumpCharge) leaveCharge("off");
        else if (mode == Cruise) { mode = Free; speed = 0; settle(); notes.push_back({"stop"}); arrive(); }
        return "";
    }
    if (s->dk && s->dk->phase != Dock::Far && s->dk->phase != Dock::Fly) return "docked";
    s->dk.reset(); if (auto e = fit(*s, Mod::Engine); e.size() || mode != Free) return mode != Free ? "busy" : e;
    if (dest.kind && left(origin + s->pos) < std::max(3e4, .05 * (radius(dest)))) return "there"; if (snared(*s)) return "snared";
    lead = ship; party.clear(); along(ship); mode = Charge; t = 0; gear = dest.kind ? 1 : .5; s->in.brake = false; full = (dest.kind || foes(4e5) ? CHARGE : 4) * s->spec().slip; trip = distance(); job = -1; notes.push_back({"charge", 0, -1}); return "";
}
Voyage::Toll Voyage::toll(double ly, int level) {
    static const double T[5] = {6, 3, 1.6, .9, .5}, D[5] = {4, 10, 17, 26, 36}, H[5] = {.2, .42, .6, .8, 1}, R[5] = {0, 0, .008, .03, .07}, M[5] = {0, .3, 1.5, 6, 20}, W[5] = {0, 0, .15, .4, .75};
    int i = std::clamp(level, 1, 5) - 1; double k = std::log10(1 + ly), m = .7 + .13 * k; return {12 + T[i] * k * k, std::min(60., D[i] * m), std::min(1.3, H[i] * m), R[i] * m, M[i], W[i]};
}
std::string Voyage::fold(int ship, int n) {
    if (mode != Jump || lead != ship || n <= level) return "";
    level = std::min(n, 5); double f = toll(G.ly(sys, goal), level).time; t *= f / full; full = f; notes.push_back({"fold", level, -1}); return "";
}
std::string Voyage::jump(int ship, int system, int n) {
    Ship* s = w.find(ship); if (!s) return ""; if (system < 0 || system >= int(G.sys.size()) || system == sys) return "nowhere";
    if (asked) answer(false);
    if (s->dk && s->dk->phase != Dock::Far && s->dk->phase != Dock::Fly) return "docked";
    s->dk.reset(); if (auto e = fit(*s, Mod::Reactor); e.size() || (mode != Free && mode != Cruise)) return mode != Free && mode != Cruise ? "busy" : e;
    if (snared(*s)) return "snared"; if (mode == Cruise) { speed = 0; settle(); }
    lead = ship; party.clear(); along(ship); goal = system; level = std::clamp(n, 1, 5); mode = JumpCharge; t = 0; full = JUMP_CHARGE * s->spec().slip; job = -1; notes.push_back({"jcharge", system, -1}); return "";
}
void Voyage::leaveCharge(const char* why) { mode = Free; for (auto& s : w.ships) s->busy = false; notes.push_back({"abort", why[0] == 'o' ? 0 : why[0] == 'd' ? 1 : 2}); }

void Voyage::fly(double dt) {
    Ship* s = leader(); if (mode == Free) return;
    if (!s || !s->able()) { if (mode != Jump) { leaveCharge("dead"); settle(); return; } }
    V3 want = !s ? V3{1, 0, 0} : s->bow();
    if (mode == JumpCharge || mode == Jump) want = norm(G.sys[goal].at - G.sys[sys].at, want); else if (dest.kind && !hand) want = heading(origin + (whole() ? s->pos : V3{}));
    else if (mode == Charge && !hand && s) { int b; altitude(origin, b); if (b >= 0) { const Body& B = here().bodies[b]; V3 r = origin - B.pos, u = norm(r), f = want - u * dot(want, u); if (len(r) < B.r * 9 + B.stop) want = len(f) > .05 ? norm(f) : anyPerp(u); } }      // off round the planet: level with the horizon first
    for (int c : party) if (Ship* m = w.find(c); m && m->alive) {
        w.recall(*m); m->busy = true; m->in.throttle = 0; m->in.match = m->in.gun = false; if (m != s || mode != Cruise) m->in.brake = false;
        if (m == s && (mode == Charge || mode == Cruise) && m->in.manual && (m->in.up || m->in.right)) {      // the captain takes the wheel
            if (!hand) notes.push_back({"hand", 0, m->id});
            hand = true; dest = {}; V3 r = helmRate(m->in, m->bow(), rot(m->q, V3{0, -1, 0})); double a = len(r);
            if (a > 1e-9) m->q = normq(axisAngle(r * (1 / a), a * TURN / m->spec().slip * dt) * m->q); want = m->bow();
        } else m->q = normq(swing(m->bow(), want, TURN / m->spec().slip * dt) * m->q);
        if (double a = lean(m->q), k = m->in.roll ? m->in.roll * TURN * 2 : m->in.tilt ? 0 : std::clamp(a / 1.2, -TURN, TURN); k) m->q = normq(axisAngle(m->bow(), k / m->spec().slip * dt) * m->q);      // turning the bow alone would leave her on her back for good
        m->w = {}; m->in.aim = m->lastAim = m->bow(); if (!m->in.up && !m->in.right) m->in.manual = false;
    }
    if (mode == Charge || mode == JumpCharge) {
        if (s->hot || s->blackout > 0) { leaveCharge("hot"); return; }
        t += pinned() ? dt / 2 : dt;
        if (t >= full && dot(s->bow(), want) < .995) t = full;                     // not before the bow is round
        else if (t >= full) {
            chase = 0; for (auto& q : w.ships) if (q->bot && q->team == 1 && q->able() && q->real() && q->thrustMax() > .6 * q->spec().engine_n && len(q->pos - s->pos) < 4e5) chase += w.rng.uni() < .5;
            chaseT = 10 + w.rng.uni() * 12; bool j = mode == JumpCharge; mode = j ? Jump : Cruise; t = 0; if (!j && whole() && !foes(1e6)) centre(s->pos); full = j ? toll(G.ly(sys, goal), level).time : 1; if (j) chase = 0; else s->heat += .06 * s->spec().heat_j; ripple = false;
            trip = distance(); ambushAt = !quiet && !chase && !j && trip > 3e9 && w.rng.uni() < fate * (leader() ? leader()->spec().sneak : 1) * (.2 + .04 * here().danger) ? .25 + .5 * w.rng.uni() : -1; notes.push_back({j ? "jump" : "cruise", chase, lead});
        }
        return;
    }
    for (int c : party) if (Ship* m = w.find(c)) m->vel = {};                      // the drive carries her: what the engines gave her before would take her away from where we steer
    if (mode == Cruise && s && len(s->pos) > 1 && whole() && !foes(1e6)) centre(s->pos);      // and what we steer is the ship, not the place she left
    if (mode == Jump) {
        t += dt; if (t < full) return;
        Toll cost = toll(G.ly(sys, goal), level); V3 back = norm(G.sys[sys].at - G.sys[goal].at); sys = goal; goal = -1; done.assign(here().sites.size(), 0); wrecks.clear(); friendId = fight = -1; dest = {};
        const Star& S = here().stars[0]; double d = std::max(S.r * 40, 1.496e11 * std::sqrt(S.lum) * 1.6);
        if (here().arrive > 0) d = here().arrive;
        if (S.dense()) { V3 a = here().axis, f = back - a * dot(back, a); back = norm((len(f) > .05 ? norm(f) : anyPerp(a)) + a * .24); }      // a little above the disc, where it is best seen
        if (!quiet) { d *= 1 + cost.miss * (.4 + .6 * w.rng.uni()); if (level > 2) back = norm(back + w.rng.gauss3() * (.05 * level)); }
        origin = back * std::min(d, here().edge * .5);
        for (auto& b : here().bodies) if (len(b.pos - origin) < b.r * 80) origin = origin + norm(origin - b.pos) * (b.r * 80);
        mode = Free; speed = 0; settle(); for (int c : party) if (Ship* m = w.find(c)) {
            m->busy = false; double k = m->spec().fold_k; m->blackout = cost.dark * k; m->heat += cost.heat * k * m->spec().heat_j; if (cost.tear > 0) w.shear(*m, cost.tear * k);
        }
        if (!quiet && w.rng.uni() < fate * (leader() ? leader()->spec().sneak : 1) * cost.wake) { chase = here().danger > 3 ? 3 : 2; ripple = true; chaseT = cost.dark + 6 + 8 * w.rng.uni(); }
        notes.push_back({"arrive", sys}); return;
    }
    V3 dir = s->bow(); double v, most = left(origin); bool free = hand || !dest.kind, dive = false; int nb; altitude(origin, nb); V3 up0; double lvl = 0;
    if (free && nb >= 0) {                                                       // by hand near a planet: never below the safe height, and the bow comes round with the horizon
        const Body& B = here().bodies[nb]; V3 rel = origin - B.pos; double d = len(rel), S = clear(B); up0 = norm(rel); lvl = std::clamp((10 - (d - B.r) / B.r) / 4, 0., 1.);
        double down = -dot(dir, up0), k = std::clamp(1 - (d - S) / (S * .15), 0., 1.); dive = down > .97;
        if (down > -.06 && k > 0) { V3 flat = dir + up0 * (std::max(down, 0.) * k); double q = std::min(1., len(flat)); dir = norm(flat + up0 * (d < S ? .05 : 0), up0); v = limit(origin, dir) * q; }
        else v = limit(origin, dir);
    } else v = limit(origin, dir);
    double room = v; v *= s->in.brake ? 0 : gear; speed += (v - speed) * std::min(1., dt * (room < speed ? 60 : v < speed ? 2.5 : 2));
    if (s->in.brake && speed < 300) { mode = Free; speed = 0; settle(); for (int c : party) if (Ship* m = w.find(c)) m->busy = m->in.brake = false; notes.push_back({"stop"}); arrive(); return; }
    if (!hand && dest.kind && dot(dir, norm(place(dest) - origin)) > .9999 && dest.kind != 'n') speed = std::min(speed, most / TAU_IN);
    origin += dir * (speed * dt); drift = dir * speed;
    if (lvl > 0) { V3 up1 = norm(origin - here().bodies[nb].pos), ax = cross(up0, up1); double a = std::atan2(len(ax), dot(up0, up1)); if (a > 1e-12) for (int c : party) if (Ship* m = w.find(c)) { m->q = normq(axisAngle(norm(ax), a * lvl) * m->q); m->in.aim = m->lastAim = m->bow(); } }
    if (ambushAt > 0 && trip > 0 && most / trip < ambushAt) {
        ambushAt = -1; mode = Free; speed = 0; settle(); for (int c : party) if (Ship* m = w.find(c)) m->busy = false;
        notes.push_back({"ambush"}); Ship* m = leader(); raiders(0, 4.5e4, m ? m->bow() : dir);
        if (m && m->spec().meek > 0 && fleet().size() == 1) {                    // nothing to be had from this one, and they know it
            passT = 9; for (auto& s : w.ships) if (s->bot && s->team == 1 && s->alive) s->truce = true, s->in.radar = true, s->in.throttle = 0;
            m->in.weaponsFree = false; notes.push_back({"meek"});
        } else if (demand > 0) {                                                        // they block the way and call
            asked = demand; talkT = PARLEY; for (auto& s : w.ships) if (s->bot && s->team == 1 && s->alive) s->truce = true, s->in.radar = true, s->in.throttle = 0;
            for (int c : crew) if (Ship* s = w.find(c)) s->in.weaponsFree = false;
            notes.push_back({"demand", asked});
        }
        return;
    }
    double close = dest.kind == 'p' || dest.kind == 't' ? .012 * radius(dest) + 2e3 : 1.5e4; bool at = dest.kind && !hand && most < close; if (at && dest.kind == 'n') at = most < 3e3;
    if (!at && !dest.kind && room < 2e4 && speed < 2e4 && (dive || room < 1 || nb < 0)) at = true;                    // flown by hand into something
    if (at) { mode = Free; speed = 0; settle(); for (int c : party) if (Ship* m = w.find(c)) m->busy = false; notes.push_back({"there", dest.kind == 'p' ? dest.i : dest.kind == 'n' ? 1000 + dest.i : dest.kind == 't' ? 2000 + dest.i : -1}); arrive(); }
}

// ------------------------------------------------------------------ who else is out here
void Voyage::raiders(int n, double far, V3 from) {
    if (!spawn) return;
    bool big = false; double threat = 0; V3 c, v; int m = 0; for (int i : crew) if (Ship* s = w.find(i)) { big |= s->big(); threat = std::max(threat, s->spec().threat); c += s->pos; v += s->vel; m++; } int more = 0; for (auto& s : w.ships) if (s->chief >= 0 && s->alive && s->real()) big |= s->big(), threat = std::max(threat, s->spec().threat), more += s->spec().threat >= .6; if (m) c = c * (1. / m), v = v * (1. / m);
    const bool green = rank < 2 && !big; bool light = threat < .6 || green; int D = here().danger; if (n <= 0) n = big ? 2 + D : 1 + D / 2; else if (light) n = (n + 1) / 2;
    if (green) n = D > 3 - rank ? 2 : 1; else if (!big && rank < 4 && threat < 1) n = std::max(1, n - 1);      // a small ship meets fewer of them until its captain has a name
    n = std::min(big ? 12 : light ? 4 : 5, n * std::max(1, (m + 1) / 2) + more);      // nobody sends cruisers after a patrol boat
    V3 f = norm(from), a = anyPerp(f), b = cross(f, a);
    for (int i = 0; i < n; i++) {
        bool odd = !big && w.rng.uni() < .4; double g = w.rng.uni() * 6.283, k = .25 + .5 * w.rng.uni(); int cls = green && D < 4 ? (i % 2 ? 5 : odd ? D + rank > 2 ? 10 : 11 : D + rank > 3 ? 8 : 5) : big ? (i % 7 == 4 ? 20 : i % 3 == 1 ? 3 : i % 5 == 3 ? 8 : 2) : light ? (D >= 3 && i % 2 == 0 ? i % 4 ? 10 : 8 : D >= 1 && i % 3 == 1 ? 10 : odd ? 11 : 5) : D >= 4 && i == 1 ? 3 : D >= 4 && i == 2 && odd ? 20 : D >= 3 && !i && g > 5.5 ? 19 : odd && !i ? D >= 3 && g > 4.7 ? 14 : D >= 2 && g > 3.14 ? 18 : g > 1.57 ? 13 : 12 : i % 2 ? (i % 4 == 3 ? 10 : 2) : i % 4 == 2 ? odd && D >= 3 ? 16 : 8 : 0; double r = far * (cls == 3 ? 1.9 : .9 + .4 * w.rng.uni());
        V3 at = c + norm(f + (a * std::cos(g) + b * std::sin(g)) * k) * r; int id = spawn(cls, at, norm(c - at), 1, ""); if (Ship* s = w.find(id)) s->vel = v; shabby(id);
    }
    wasFoes = true; calm = 0;
}
void Voyage::shabby(int id) {                                                    // what goes after beginners is old and badly kept, and has no missiles to spare
    Ship* s = w.find(id); if (!s || rank >= 2 || s->big()) return; const double k = rank ? .75 : .5;
    for (size_t i = 0; i < s->hull.hp.size(); i++) s->hull.hp[i] *= float(k); if (!rank) s->missiles = 0;
}
void Voyage::arrive() {
    if (dest.kind != 'n' || dest.i < 0 || dest.i >= int(here().sites.size()) || len(here().sites[dest.i].pos - origin) > 2e5) return;
    const Site& N = here().sites[dest.i]; if (done[dest.i] || !spawn) return; V3 at = N.pos - origin; Ship* m = leader(); V3 f = m ? m->bow() : V3{1, 0, 0};
    if (N.kind == Site::Wreck || N.kind == Site::Signal) {
        for (auto& q : wrecks) if (q.site == dest.i) return;
        size_t ev = w.events.size(); int id = spawn(N.kind == Site::Wreck ? 0 : 2, at, norm(w.rng.gauss3()), 0, "버려진 배"); Ship* s = w.find(id); if (!s) return;
        s->bot = false; for (int k = 0; k < 14; k++) w.rip(*s, 400); w.crash(*s); w.events.resize(ev, Event{}); s->vel = {}; s->w = w.rng.gauss3() * .01; wrecks.push_back({id, dest.i});
        if (!quiet && w.rng.uni() < fate * (N.kind == Site::Signal ? .55 : .12 + .05 * here().danger)) { fight = dest.i; notes.push_back({"trap"}); raiders(0, 5e4, f); }
    } else if (N.kind == Site::Den) { if (fight == dest.i && foes()) return; fight = dest.i; notes.push_back({"den"}); int D = here().danger; bool big = m && m->big();
        if (bounty == dest.i) {                                                  // the one they are paying for is at home
            Boss b = prize ? prizeShip() : bossOf(G, sys, dest.i); int id = spawn(b.kind, at + f * 6e4 * (b.kind >= 3 && b.kind <= 4 ? 1.8 : 1), -f, 1, b.name); if (Ship* s = w.find(id)) s->wanted = true, s->prize = prize, s->vel = m ? m->vel : V3{}, shabby(id); bounty = -1; prize = false; notes.push_back({"boss", id});
            if (rank >= 2 || big) raiders(big ? 3 + D : 1 + D / 3, 6e4, f); else wasFoes = true, calm = 0;
        } else raiders(big ? 4 + D : 2 + D / 2, 6e4, f); }
    else if (N.kind == Site::Distress) {
        if (w.find(friendId)) return;
        fight = dest.i; friendId = spawn(0, at + f * 2.5e4, anyPerp(f), 2, "상선 호위"); if (Ship* s = w.find(friendId)) s->stout = true; raiders(0, 4.5e4, f); notes.push_back({"distress"});
    }
}
std::string Voyage::drill(int ship) {
    Ship* s = w.find(ship); int h = harbour(); if (!s || !s->able()) return "dead"; if (h < 0 || mode != Free || !spawn) return "nowhere"; if (foes()) return "foes"; if (s->dk) return "loose"; if (s->busy || battle || task) return "busy";
    V3 out = norm(s->pos - (here().sites[h].pos - origin)), v = s->vel; int id = spawn(5, s->pos + out * 2.2e4, anyPerp(out), 1, "연습 표적"); if (Ship* o = w.find(id)) o->dummy = true, o->vel = v;
    wasFoes = true; calm = 0; notes.push_back({"drill", id}); return "";
}
void Voyage::siege(int n) { if (besieged == 1 || mode != Free || harbour() < 0) return; besieged = 1; waves = std::max(1, n); siegeT = 25; notes.push_back({"siege", waves}); }
bool Voyage::within(int ship, int hulk) const {
    auto& W = const_cast<World&>(w); const Ship *m = W.find(ship), *h = W.find(hulk); return m && h && m != h && m->alive && !h->alive && h->real() && mode == Free && !foes() && len(m->pos - h->pos) < WORK;
}
int Voyage::hulk(int ship) const {
    const Ship* m = const_cast<World&>(w).find(ship); int best = -1; double bd = WORK; if (!m) return -1;
    for (auto& s : w.ships) if (double d = len(s->pos - m->pos); !s->alive && s->id != ship && s->chief < 0 && s->real() && !s->big() && d < bd && std::find(crew.begin(), crew.end(), s->id) == crew.end()) bd = d, best = s->id;
    return best >= 0 && within(ship, best) ? best : -1;
}
int Voyage::loot(int ship, int hulk) {
    if (!within(ship, hulk) || finds(hulk) <= 0 || age - (lootT.count(ship) ? lootT[ship] : -99) < 2.5) return -1;      // nobody opens two boxes at once
    lootT[ship] = age; taken[hulk]++; if (Ship* s = w.find(ship)) s->parts++;
    int left = finds(hulk); if (!left) for (auto& q : wrecks) if (q.ship == hulk) done[q.site] = 1;
    return left;
}
std::string Voyage::work(int ship) {
    Ship* s = w.find(ship); if (!s || !s->alive || mode != Free) return "busy"; if (foes()) return "foes"; if (job >= 0) return "busy";
    for (auto& q : wrecks) if (Ship* o = w.find(q.ship); o && !done[q.site] && finds(q.ship) == FINDS && len(o->pos - s->pos) < WORK) { job = q.site; jobT = 0; notes.push_back({"work", job}); return ""; }
    return "nothing";
}
std::string Voyage::berth(int ship, bool now) {
    Ship* s = w.find(ship); int hb = s ? reach(*s) : -1; if (!s || !s->able()) return "dead"; if (hb < 0) return "nowhere"; if (foes()) return "foes";
    if (moored(ship)) return "";
    // that somebody else is about to leave is no reason to wait
    if (const bool other = (mode == Charge || mode == JumpCharge) && lead != ship && harbour() == hb; mode != Free && !other) { if (lead != ship || mode == Jump) return "busy"; cruise(ship, false); for (int c : party) if (Ship* m = w.find(c)) m->busy = false; if (foes()) return "foes"; }      // under way: stop, and go in from here
    if (s->busy) return "busy";
    if (harbour() != hb) { if (battle || task) return "busy"; V3 p = here().sites[hb].pos - origin; centre(p + norm(s->pos - p) * 2e4); settle(); }      // the harbour becomes the middle of this place, however far off the ship is
    auto k = s->dk; if (!k) {
        k = std::make_shared<Dock>(); k->rig = rigOf(s->hull.d); k->site = hb; k->at = here().sites[hb].pos - origin; k->cx = std::max(3400., 2850 + k->rig->bow - k->rig->port.x);
        int b = Dock::nearest(k->at, s->pos), n = 0; auto used = [&](int i) { for (auto& o : w.ships) if (o->dk && o.get() != s && o->alive && !o->dk->rig->big && o->dk->berth == i) return true; return false; };
        while (n < 4 && used((b + n) % 4)) n++;
        if (n == 4 && !k->rig->big) return "berths"; k->berth = (b + n) % 4; s->dk = k; if (!now) notes.push_back({"dkgo", int(k->rig->big), ship});
    }
    if (k->phase == Dock::Leave || k->phase == Dock::Back || k->phase == Dock::Hand || k->phase == Dock::Fly) k->approach();
    w.recall(*s); if (now) { k->snap(*s); k->say = k->rig->big ? Dock::Moored : Dock::Hard; } return "";
}
bool Voyage::moored(int ship) const { const Ship* s = const_cast<World&>(w).find(ship); return s && s->alive && s->dk && (s->dk->phase == Dock::Held || s->dk->phase == Dock::Hold); }
void Voyage::unberth(int ship, bool now) {
    Ship* s = w.find(ship); if (!s || !s->dk) return; auto& k = *s->dk;
    if (k.rig->big || k.phase == Dock::Far || k.phase == Dock::Fly || foes()) {      // with raiders about nobody waits for the clamps
        s->dk.reset(); notes.push_back({"dkfree", 0, ship}); return; }
    if (now && (moored(ship) || k.phase == Dock::Leave || k.phase == Dock::Back)) { k.clear(*s); s->dk.reset(); notes.push_back({"dkfree", 0, ship}); return; }
    if (k.phase == Dock::Leave || k.phase == Dock::Back) return;
    k.t = 0; k.phase = k.gap < Dock::LANE - 8 && std::abs(k.togo.x) < 60 ? Dock::Leave : Dock::Back; k.hand = false; notes.push_back({"dkoff", 0, ship});
}
void Voyage::piers() {                                                           // before the world moves: the station stays where it is, whatever the zero point does
    for (auto& up : w.ships) if (Ship& s = *up; s.dk) {
        auto& k = *s.dk; int hb = harbour(); if (k.site < 0 || k.site >= int(here().sites.size()) || mode == Cruise || mode == Jump || s.busy || (foes() && !moored(s.id))) { s.dk.reset(); notes.push_back({"dkfree", int(foes() > 0), s.id}); continue; }
        k.at = here().sites[k.site].pos - origin; int say = k.say; k.say = 0; static const char* N[] = {"", "dktouch", "dklatch", "dkhard", "dkfree", "dkbounce", "dkfail", "dkhard"};
        if (say) notes.push_back({N[say], int(k.rig->big), s.id}); if (say == Dock::Free || say == Dock::Failed) s.dk.reset();
    }
}
bool Voyage::dock(int ship, double paid, int stock) {                            // paid: how much of the damage the yard sees to; what she needs to fly is always done. stock: spare parts aboard afterwards, at least
    Ship* s = w.find(ship); if (!s || !s->alive || harbour() < 0 || foes()) return false;
    V3 p = s->pos, v = s->vel, f = s->bow(); int team = s->team, keep = s->parts; auto k = s->dk; Q4 q = s->q; const auto was = s->hull.hp; const double worn = s->hull.worn(); w.respawn(*s, p, f);
    if (Ship* n = w.find(ship); n && paid < 1 && worn > 0) {
        Hull& h = n->hull; DamageResult r; for (size_t i = 0; i < was.size() && i < h.hp.size(); i++) if (h.d->type[i] != Mod::Core) h.hp[i] = std::min(h.hp[i], was[i]);
        h.refresh(r); const int cells = std::max(1, h.d->count() / 100); for (int i = 0; i < 1000 && h.worn() > worn * (1 - paid) && w.mend(*n, cells, .03); i++) {} for (int i = 0; i < 400 && w.patch(*n, 12, .05); i++) {}
    }
    if (Ship* n = w.find(ship)) { n->vel = v; n->team = team; n->dk = k; n->q = q; } if (Ship* n = w.find(ship)) n->parts = std::max(keep, stock); for (auto& m : w.ships) if (m->chief == ship && m->alive && m->real()) { V3 at = m->pos, u = m->vel, b = m->bow(); w.respawn(*m, at, b); m->vel = u; m->parts = 3; } return true;
}
void Voyage::prizes() {                                                          // she is worth more whole: strikes when she can no longer fight or run
    if (w.tick % 30) return; double dread = 0; for (int c : crew) if (Ship* m = w.find(c); m && m->alive) dread = std::max(dread, m->spec().dread);
    for (auto& up : w.ships) if (Ship& s = *up; s.prize) {
        if (!s.alive) { s.prize = false; notes.push_back({"sunk", s.id}); continue; }
        if (s.lame > 0 && !s.hits.empty() && w.tick < s.hits.back().tick + 240) continue;      // nobody can strike while the shells still come in: hold fire and she will, go on and she is lost
        auto& H = s.hull; double left = H.left(); bool lame = left < .82 + .05 * dread || H.efficiency(Mod::Engine) < .6 || H.efficiency(Mod::Turret) < .5 || H.efficiency(Mod::Core) < .7 || s.stuns > 0 || (snared(s) && left < .97); static const bool soon = getenv("SHIP_STRIKES"); if (!soon && (!lame || quiet || w.rng.uni() > .2 + .15 * dread)) continue;
        s.prize = s.wanted = false; s.truce = s.stout = true; s.team = 2; s.in.radar = s.in.weaponsFree = false; s.in.throttle = 0; given.push_back({s.id, 0}); notes.push_back({"prize", s.id});
    }
}
void Voyage::bots() {                                                             // cripples run, by the same rules as we do
    prizes(); double dread = 0; for (int c : crew) if (Ship* m = w.find(c); m && m->alive) dread = std::max(dread, m->spec().dread);
    for (auto& up : w.ships) {
        Ship& s = *up; if (!s.bot || !s.alive || !s.real() || s.team != 1 || s.dummy || (battle && s.squad >= 0)) continue;      // in a battle the staff says who leaves
        auto it = std::find_if(fleeing.begin(), fleeing.end(), [&](auto& f) { return f.first == s.id; });
        if (s.lame > 0) { if (it != fleeing.end()) fleeing.erase(it), s.busy = false; continue; }      // dead in space: neither runs nor calls
        if (it == fleeing.end()) { if (w.tick % 30 == 0) { double hurt = 0; int n = 0; for (size_t i = 0; i < s.hull.hp.size(); i++) if (s.hull.d->type[i] != Mod::Empty) n++, hurt += s.hull.hp[i] <= 0; if (!s.truce && !s.wanted && (hurt > (.3 - .12 * dread) * n || s.hull.efficiency(Mod::Engine) < .45 || s.stuns > 1)) {
                if (!quiet && w.rng.uni() < std::min(.95, (s.stuns ? .8 : .4) + .35 * dread)) { s.truce = true; s.team = 2; s.in.radar = s.in.weaponsFree = false; s.in.throttle = 0; given.push_back({s.id, 0}); notes.push_back({"yield", s.id}); continue; }      // enough of it
                fleeing.push_back({s.id, 0}); s.busy = true; notes.push_back({"flee", s.id}); } } continue; }
        bool held = false; for (int c : crew) if (Ship* m = w.find(c)) if (auto q = m->tracks.find(s.id); q != m->tracks.end() && q->second.level >= 3 && len(m->pos - s.pos) < 1e5) held = true;
        if (!s.truce && snared(s)) { if (!quiet && w.tick % 600 == 0 && w.rng.uni() < .35) { s.truce = true; s.team = 2; s.busy = false; s.in.radar = s.in.weaponsFree = false; s.in.throttle = 0; it->second = -1; given.push_back({s.id, 0}); notes.push_back({"yield", s.id}); } continue; }      // nowhere to go: sooner or later they see it
        it->second += held ? DT / 2 : DT;
    }
    std::erase_if(fleeing, [&](auto& f) {
        Ship* s = w.find(f.first); if (!s || !s->alive || (s->truce && s->team == 2)) return true; if (f.second < CHARGE) return false;
        notes.push_back({"fled", s->id}); w.remove(f.first); return true;
    });
    std::erase_if(given, [&](auto& g) { Ship* s = w.find(g.first); if (!s || !s->alive) return true; if ((g.second += DT) < 60) return false; w.remove(g.first); return true; });
    if (chase > 0 && mode == Free && (chaseT -= DT) <= 0) { int n = chase; chase = 0; notes.push_back({ripple ? "ripple" : "chase", n}); ripple = false; Ship* m = leader(); raiders(n, 6e4, m ? -m->bow() : V3{1, 0, 0}); }
    if (chase > 0 && mode == Cruise && t++ > 70 * 60) chase = 0;                     // outran them
    bool now = foes(1e6) > 0; if (now) calm = 0; else calm += DT;
    if (mode == Free && w.tick % 10 == 0 && !now && !battle && !task && harbour() < 0 && w.slugs.empty() && w.missiles.empty() && w.crafts.empty()) {      // flown to a harbour on the engines alone: the place comes along, or nobody there would hear us
        Ship* m = nullptr; bool near = true; for (int c : crew) if (Ship* q = w.find(c); q && q->alive) { if (!m) m = q; near &= !q->dk && len(q->pos - m->pos) < DOCK; }      // and nobody is left behind
        if (m && near) for (auto& n : here().sites) if (n.kind == Site::Harbour && len(n.pos - origin - m->pos) < DOCK * .9) { centre(m->pos); settle(); break; }
    }
    for (auto& q : w.ships) if (q->dummy && q->alive && q->hull.left() < .97) { w.kill(*q, crew.empty() ? -1 : crew[0], true); break; }      // the practice target is filled with old charges: a minute of gunnery is lesson enough
    if (wasFoes && !now && calm > 1.5) {
        wasFoes = false; int got = fight >= 0 && fight < int(done.size()) ? (here().sites[fight].kind == Site::Den ? 4 : here().sites[fight].kind == Site::Distress ? 3 : 1) : 1; Ship* fr = w.find(friendId);
        if (fight >= 0 && here().sites[fight].kind == Site::Distress && (!fr || !fr->alive)) { notes.push_back({"lostfriend"}); got = 1; }
        if (fight >= 0 && (here().sites[fight].kind == Site::Den || here().sites[fight].kind == Site::Distress)) done[fight] = 1;
        share(got); notes.push_back({"clear", got}); fight = -1;
    }
}
void Voyage::talk() {
    if (!asked && passT <= 0) return;
    bool shot = false, there = false; for (auto& e : w.events) if (e.type == Event::Fire || e.type == Event::SpinalFire || e.type == Event::Launch) shot |= std::find(crew.begin(), crew.end(), e.from) != crew.end();
    for (auto& s : w.ships) there |= s->truce && s->team == 1 && s->alive;
    if (passT > 0) { if (!there) passT = 0; else if (shot) { passT = 0; for (auto& s : w.ships) if (s->team == 1) s->truce = false; for (int c : crew) if (Ship* s = w.find(c)) s->in.weaponsFree = true; notes.push_back({"refused"}); } else if ((passT -= DT) <= 0) letPass(); return; }
    if (!there) asked = 0; else if (shot || (talkT -= DT) <= 0) answer(false);
}
void Voyage::letPass() { passT = 0; wasFoes = false; for (auto& s : w.ships) if (s->truce && s->team == 1) fleeing.push_back({s->id, 0}), s->busy = true; }
void Voyage::answer(bool pay) {
    if (!asked) return;
    asked = 0; for (auto& s : w.ships) if (s->truce && s->team == 1) { if (pay) fleeing.push_back({s->id, 0}), s->busy = true; else s->truce = false; }
    if (pay) wasFoes = false; else for (int c : crew) if (Ship* s = w.find(c)) s->in.weaponsFree = true;
    notes.push_back({pay ? "bought" : "refused"});
}
void Voyage::beset() {
    if (besieged != 1) return;
    bool any = false; for (int c : crew) if (Ship* s = w.find(c)) any |= s->alive;
    if (harbour() < 0 || !any) { besieged = 3; waves = 0; notes.push_back({"siegelost"}); return; }
    if (foes(1e6) || wasFoes) return;
    if (waves <= 0) { besieged = 2; notes.push_back({"siegewon"}); return; }
    if ((siegeT -= DT) > 0) return;
    waves--; siegeT = 20; notes.push_back({"wave", waves}); raiders(0, 7e4, norm(w.rng.gauss3()));
}
void Voyage::repairs() {                                                         // damage control: with spare parts as new, without them only enough to fly home
    if ((mendT -= DT) > 0) return;
    mendT = 1;
    if (mode == Free && calm < 12) return;
    for (int c : fleet()) if (Ship* s = w.find(c); s && s->alive) {
        int all = 0, gone = 0; for (size_t i = 0; i < s->hull.hp.size(); i++) if (s->hull.d->type[i] != Mod::Empty) all++, gone += s->hull.hp[i] <= 0;
        bool free = s->spec().mend > 0, rich = (free || s->parts > 0) && gone > all / 200; int n = std::max(1, all / (rich ? 220 : 900));
        if (!free && s->parts <= 0) { if (w.patch(*s, std::min(n, all > 20000 ? 4 : 12), .01)) patched.erase(c); else if (s->hull.worn() > .02 && s->lame <= 0 && patched.insert(c).second) notes.push_back({"patched", int(std::lround(s->hull.worn() * 100)), c}); continue; }
        patched.erase(c); if (w.mend(*s, gone ? n : 0, rich ? .03 : .01) && rich && !free && w.tick % (60 * 15) < 60) { s->parts--; notes.push_back({"parts", s->parts, c}); }
    }
}
void Voyage::centre(V3 c) { origin += c; for (auto& s : w.ships) { s->pos += c * -1; for (auto& [i, t] : s->tracks) t.pos += c * -1; } for (auto& q : w.slugs) q.pos += c * -1; for (auto& q : w.missiles) q.pos += c * -1; for (auto& q : w.crafts) q.pos += c * -1; }     // the zero point follows a ship that has flown far
void Voyage::share(int n) { for (int c : crew) if (Ship* s = w.find(c)) s->parts += n; }
std::unique_ptr<Voyage> Voyage::split() {
    auto n = std::make_unique<Voyage>(G, sys, origin, w.rng.next()); Voyage& v = *n; v.w.ids = w.ids; v.w.tick = w.tick; v.spawn = nullptr;
    for (int c : party) if (auto s = w.release(c)) { v.w.adopt(std::move(s)); v.party.push_back(c); if (std::erase(crew, c)) v.crew.push_back(c); }
    if (Ship* s = v.w.find(lead)) v.centre(s->pos);
    v.mode = mode; v.gear = gear; v.t = t; v.full = full; v.speed = speed; v.trip = trip; v.lead = lead; v.goal = goal; v.dest = dest; v.hand = hand; v.done = done; v.chase = chase; v.level = level; v.ripple = ripple; v.chaseT = chaseT; v.ambushAt = ambushAt; v.quiet = quiet; v.fate = fate; v.drift = drift; v.calm = calm; v.age = age;
    if (task && crew.empty()) task->leave(*this), v.notes = std::move(notes), v.task = std::move(task);      // nobody stays to see it through
    mode = Free; party.clear(); lead = goal = -1; speed = 0; chase = 0; settle(); return n;
}
void Voyage::join(Voyage& o) {
    V3 off = o.origin - origin, dv = o.drift - drift; std::vector<int> ids; for (auto& s : o.w.ships) if (s->real()) ids.push_back(s->id);
    for (int i : ids) if (auto s = o.w.release(i)) { s->pos += off; s->vel += dv; w.adopt(std::move(s)); }
    crew.insert(crew.end(), o.crew.begin(), o.crew.end()); o.crew.clear(); wrecks.insert(wrecks.end(), o.wrecks.begin(), o.wrecks.end()); for (size_t i = 0; i < done.size(); i++) done[i] |= o.done[i];
    for (int i : ids) if (Ship* s = w.find(i); s && s->dk && !s->dk->rig->big) {      // two harbours became one: whoever comes to a berth already taken goes to the next
        auto used = [&](int b) { for (auto& q : w.ships) if (q->dk && q.get() != s && !q->dk->rig->big && q->dk->berth == b) return true; return false; };
        int n = 0, b = s->dk->berth; while (n < 4 && used((b + n) % 4)) n++;
        if (n == 4) s->dk.reset(), notes.push_back({"dkfree", 0, i}); else if (n) { bool fast = moored(i); auto& k = *s->dk; k.berth = (b + n) % 4; if (fast) k.at = here().sites[k.site].pos - origin, k.snap(*s), k.say = 0; else k.phase = Dock::Far, k.t = 0, k.hand = false; }
    }
    if (fight < 0) fight = o.fight;
    if (o.task && (!task || (task->over && !o.task->over))) task = std::move(o.task);
    if (friendId < 0) friendId = o.friendId;
    for (auto& [h, n] : o.taken) taken[h] = std::max(taken[h], n);
    if (besieged != 1 && o.besieged) besieged = o.besieged, waves = o.waves, siegeT = o.siegeT;
    given.insert(given.end(), o.given.begin(), o.given.end()); if (!asked) asked = o.asked, talkT = o.talkT;
    wasFoes |= o.wasFoes; if (!chase) { chase = o.chase; chaseT = o.chaseT; }
}
void Voyage::step() {
    bool quietHere = mode == Free && !foes(4e5) && !(task && task->drag);                                  // where nobody is fighting the drive helps the engines: about 30 g for every ship, less with damaged ones
    for (int c : fleet()) if (Ship* s = w.find(c)) { double e = s->hull.efficiency(Mod::Engine), a = s->thrustMax() / s->hull.mass; s->push = quietHere && a > 0 ? std::max(1., 300 * e / a) : 1; }
    age += DT; piers(); w.step(); if (battle) battle->step(w); if (task) task->step(*this); hazards(); fly(DT); talk(); bots(); beset(); repairs();
    if (job >= 0) {
        bool near = false; for (auto& q : wrecks) if (q.site == job) if (Ship* o = w.find(q.ship)) for (int c : crew) if (Ship* m = w.find(c)) near |= m->alive && len(o->pos - m->pos) < WORK * 1.3;
        if (!near || foes() || mode != Free) { job = -1; notes.push_back({"workoff"}); }
        else if ((jobT += DT) > 15) { done[job] = 1; for (auto& q : wrecks) if (q.site == job) taken[q.ship] = FINDS; int n = 2 + int(w.rng.uni() * 3); share(n); notes.push_back({"found", n}); job = -1; }
    }
}
