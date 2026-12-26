#include "world.h"
#include <cstring>

#include <cstdlib>
constexpr double KJ = 300, KP = 10;                                              // a fighting ship jinks: at most so many m/s, another way every so many s
namespace {
constexpr double EYE_R = 3e4, RADAR_R = 1e7, IR_R = 1.5e5, ESM_R = 3e7;             // a radar is heard three times as far as it sees; a silent cold ship stays hard to find
double lerp(double a, double b, double t) { return a + (b - a) * std::clamp(t, 0., 1.); }
double toward(double a, double b, double d) { return a < b ? std::min(b, a + d) : std::max(b, a - d); }
}

Ship::Ship(int i, std::string n, std::shared_ptr<const Design> d) : id(i), name(std::move(n)), hull(d) {
    for (size_t k = 0; k < d->modules.size(); k++) if (d->modules[k].type == Mod::Turret) { Turret t; t.module = int(k); turrets.push_back(t); }
    ammo = int(d->spec.ammo); missiles = hull.efficiency(Mod::Launcher) > 0 ? int(d->spec.m_ammo) : 0;
    energy = energyMax(); ready = int(d->spec.craft); crews.resize(d->spec.radius < 110 ? 2 : d->spec.radius < 450 ? 3 : 4);
}
double Ship::energyMax() const { return spec().cap_j * hull.efficiency(Mod::Capacitor); }
double Ship::thrustMax() const {
    double s = 0;
    for (size_t k = 0; k < hull.mods.size(); k++) if (hull.d->modules[k].type == Mod::Engine && hull.mods[k].powered) s += spec().engine_n * hull.mods[k].eff;
    return (dashT > 0 ? s * spec().dash : s) * fit(FEngine, .65);
}

double Ship::power() const {
    double main = 0, aux = 0; int n = 0;
    for (size_t k = 0; k < hull.mods.size(); k++) if (const auto& m = hull.d->modules[k]; m.type == Mod::Reactor) { double e = hull.mods[k].powered ? hull.mods[k].eff : 0; if (m.name == "AUX") aux = e; else { main += e; n++; } }
    return ((n ? main / n : 0) * spec().reactor_w + aux * spec().aux_w) * fit(FBreaker, .7);
}
int Ship::torpedoes() const {
    int n = 0; if (spec().torp_dmg <= 0) return 0;
    for (size_t k = 0; k < hull.mods.size(); k++) n += hull.d->modules[k].type == Mod::Magazine && hull.d->modules[k].name.compare(0, 4, "TORP") == 0 && hull.mods[k].eff > 0;
    return n;
}

bool Ship::draw(double w) {
    double j = w * DT;
    if (energy < j) return false;
    energy -= j; heat += j * .5;
    return true;
}

static Q4 facingTo(V3 f) {
    f = norm(f); V3 ax = cross({1, 0, 0}, f); double s = len(ax);
    if (s < 1e-9) return f.x > 0 ? Q4{} : axisAngle({0, 0, 1}, M_PI);
    return axisAngle(ax, std::atan2(s, f.x));
}

int World::spawn(const std::string& name, std::shared_ptr<const Design> d, V3 pos, V3 facing, bool bot) {
    auto s = std::make_unique<Ship>((*ids)++, name, d);
    s->pos = pos; s->q = facingTo(facing); s->in.aim = norm(facing); s->bot = bot;
    s->alias = s->id;
    ships.push_back(std::move(s));
    return ships.back()->id;
}
void World::remove(int id) {
    std::vector<int> gone{id};
    for (auto& s : ships) if (s->phantomOf == id) gone.push_back(s->id);
    for (int g : gone) {
        std::erase_if(ships, [&](auto& s) { return s->id == g; });
        for (auto& s : ships) { s->tracks.erase(g); if (s->in.target == g) s->in.target = -1; }
        std::erase_if(crafts, [&](auto& c) { return c.owner == g; });
        for (auto& m : missiles) if (m.target == g) m.target = -1;
    }
}
Ship* World::find(int id) { for (auto& s : ships) if (s->id == id) return s.get(); return nullptr; }
void World::respawn(Ship& s, V3 pos, V3 facing) {
    std::erase_if(crafts, [&](auto& c) { return c.owner == s.id; });
    Ship f(s.id, s.name, s.hull.d);
    f.cls = s.cls; f.team = s.team; f.alias = s.alias; f.chief = s.chief; f.stout = s.stout;
    f.bot = s.bot; f.kills = s.kills; f.pos = pos; f.q = facingTo(facing); f.in.aim = norm(facing);
    f.hull.version = s.hull.version + 1;
    bool xo = s.xo; s = std::move(f); order(s, xo);
    for (auto& o : ships) o->tracks.erase(s.id);
}
bool World::dash(Ship& s) {
    if (s.spec().dash <= 1 || !s.able() || s.hot || s.busy || s.blackout > 0 || s.dashCd > 0 || s.hull.efficiency(Mod::Engine) <= 0) return false;
    s.dashT = s.spec().dash_t; s.dashCd = s.spec().dash_cd; s.in.brake = false; if (s.spec().ram <= 0) s.in.match = false; return true;
}
void World::fireSpinal(int id) {
    Ship* s = find(id);
    if (!s || !s->able() || s->spool > 0 || s->blackout > 0 || s->busy) return;
    if (s->hull.efficiency(Mod::Spinal) <= 0 || s->energy < .2 * s->spec().cap_j || s->hot) return;
    s->spool = s->spec().spin_spool; s->spinalReq = true;
}

bool World::lead(const Ship& s, const Track& t, V3 off, double muzzle, V3 from, V3& dir, double& tof) const {
    if (t.level < 2) return false;
    V3 p = t.pos + off - from, v = t.vel - s.vel, a = t.estA * t.sol;
    double T = len(p) / muzzle; V3 q = p;
    for (int i = 0; i < 12; i++) { q = p + v * T + a * (.5 * T * T); T = len(q) / muzzle; if (!(T < 120)) return false; }
    dir = norm(q); tof = T;
    return true;
}

// ---------------------------------------------------------------- sensors and lock-on
void World::assign(Ship& s) {
    if ((s.lockT -= DT) > 0 && (s.in.target < 0 || (!s.locks.empty() && s.locks[0] == s.in.target))) return;
    s.lockT = .25;
    if (s.spec().locks <= 1) { s.locks.clear(); if (s.in.target >= 0) s.locks.push_back(s.in.target); return; }
    if (Ship* o = find(s.in.target); o && ((!o->alive && o->deadFor > 1.5) || o->doomed()) && !s.bot)           // the designated one is dead: on to the nearest that is locked
        for (int i : s.locks) if (Ship* q = find(i); q && q->alive && !q->doomed() && s.tracks[i].level >= 2) { s.in.target = i; s.in.part = -1; break; }
    std::vector<std::pair<double, int>> c;
    for (auto& [k, t] : s.tracks) {
        Ship* o = find(k);
        if (k == s.in.target) c.push_back({-1, k});
        else if (o && o->alive && !o->doomed() && !t.fake && t.rangeQ >= .5 && t.unseen < 5 && !(s.team && o->team == s.team)) c.push_back({len(o->pos - s.pos) * (s.locked(k) ? .8 : 1), k});
    }
    std::sort(c.begin(), c.end()); s.locks.clear();
    for (auto& [d, k] : c) if (int(s.locks.size()) < s.channels()) s.locks.push_back(k);
}
void World::sense(Ship& s) {
    if (!s.real()) return;
    assign(s);
    double eff = (s.blackout > 0 && s.spec().dark_guns <= 0) || !s.able() ? 0 : s.hull.efficiency(Mod::Sensor) * s.fit(FSensor, .5) * (s.blackout > 0 ? .4 : 1);
    bool radarOn = s.in.radar && eff > 0; std::vector<Ship*> veils; for (auto& q : ships) if (q->in.jam && q->real() && q->alive && q->team && q->team != s.team && q->spec().veil > 0) veils.push_back(q.get());
    for (auto& up : ships) {
        Ship& o = *up;
        if (o.id == s.id || o.phantomOf == s.id) continue;
        Track& t = s.tracks[o.id];
        t.id = o.id;
        if (t.fake) { t.level = 0; continue; }
        V3 rel = o.pos - s.pos; double dist = std::max(len(rel), 1.);
        if (s.team == 2 && o.team == 2) {                                        // travelling companions tell each other where they are
            t.unseen = 0; t.rangeQ = 1; t.sol = .5; t.partQ = t.sigma = 0; t.err = t.errV = {}; t.level = s.alive && o.real() ? 3 : 0; t.pos = o.pos; t.vel = o.vel; t.bearing = rel * (1 / dist); t.estA = o.acc; continue;
        }
        double sig = o.spec().sig * (o.alive ? 1 + 24 * std::max(o.throttle, o.retro) + 4 * o.h() : .3) * (o.purgeT > 0 ? 6 : 1);                       // engine plume is a beacon
        bool radar = radarOn && dist < RADAR_R * eff * s.spec().radar_k * fog;
        bool ir = eff > 0 && dist < IR_R * std::sqrt(sig * fog) * s.spec().radar_k;
        bool esm = eff > 0 && o.able() && o.in.radar && o.blackout <= 0 && o.hull.efficiency(Mod::Sensor) > 0 && dist < ESM_R * fog;
        bool noise = o.in.jam && o.real() && o.lame <= 0;                                       // a jammer tells everybody where it is, and nobody what it is doing
        double jam = noise && dist < o.spec().jam_r && dist > .16 * o.spec().jam_r ? o.hull.efficiency(Mod::Jammer) : 0; for (auto* q : veils) if (q != &o && q->team == o.team && len(q->pos - o.pos) < q->spec().veil && dist > .16 * q->spec().veil) jam = std::max(jam, q->hull.efficiency(Mod::Jammer)); if (jam > 0 && s.in.oracle) jam *= .4;
        esm |= noise && eff > 0;
        // no sensor left: the crew looks out of the windows. Near ships only, and the guns shoot by eye
        bool eye = eff <= 0 && s.alive && dist < EYE_R * std::clamp(o.spec().radius / 260, 1., 4.);
        bool seen = radar || ir || esm || eye;
        t.unseen = seen ? 0 : t.unseen + DT;

        double jerk = len(o.acc - t.estA) / G0; if (o.dashT <= 0) jerk *= std::min(1., 5 * G0 * o.hull.mass / std::max(1., o.thrustMax()));      // a very quick ship is not harder to hold just for turning; its dash is what shakes a lock off
                                         // unpredictable burns break the solution
        bool seer = s.in.oracle && !s.hot && s.hull.efficiency(Mod::Oracle) > 0;
        t.estA += (o.acc - t.estA) * std::min(1., DT / (seer ? .15 : 1));
        if (radar) t.rangeQ += DT / 3 * eff;
        else if (eye) t.rangeQ += t.rangeQ < .8 ? DT / 5 : -DT / 8;
        else if (seen) t.rangeQ = t.rangeQ > .6 ? t.rangeQ - DT / 20 : std::min(.6, t.rangeQ + DT / 90 * eff);
        else t.rangeQ -= DT / 8;
        t.rangeQ = std::clamp(t.rangeQ, 0., 1.);

        bool prime = s.in.target == o.id, focus = (prime || s.locked(o.id)) && t.rangeQ >= .5 && seen;      // shared channels settle more slowly and never see single parts
        if (focus) {
            double cap = eye ? .55 : (radar ? 1 : .5) * (1 - .22 * jam);
            t.sol = t.sol > cap ? t.sol - DT / 10 : std::min(cap, t.sol + DT * (eye ? 1 : eff) / (radar ? 12 : eye ? 15 : 45) * (prime || s.spec().share > 0 ? 1 : .7) * (1 - .6 * jam) * s.spec().lock_k * (o.purgeT > 0 ? 3 : 1));
        } else t.sol -= DT / 10;
        t.sol = std::clamp(t.sol - jerk * (seer ? std::min(.04, s.spec().jerk) : s.spec().jerk) * DT, 0., 1.);
        t.partQ = std::clamp(t.partQ + (prime && focus && radar && t.sol > .8 && dist < s.spec().scope ? DT / 8 * eff : -DT / 4), 0., 1.2);

        t.look = prime && seen && (dist < 2.5e4 || t.partQ >= 1) ? t.look + DT : !prime && focus && radar && t.sol > .8 && dist < s.spec().scope ? t.look + DT * .3 : 0;
        if (!o.real() && seen && (t.look > (o.spec().ghost_hot > 0 ? 24 : 12) || dist < (o.spec().ghost_hot > 0 ? 3e3 : 6e3))) {   // a long hard look, or flying past it, tells light from steel
            t.fake = true; t.level = 0;
            if (s.in.target == o.id) s.in.target = -1;
            events.push_back({Event::Unmask, tick, s.id, o.id, -1, o.alias, {}, {}, 0});
            continue;
        }
        t.level = t.unseen > 5 ? 0 : t.rangeQ < .5 ? 1 : t.sol < .4 ? 2 : t.partQ < 1 ? 3 : 4;
        V3 n = rng.gauss3(), m = rng.gauss3();
        t.err += t.err * (-DT / 2) + n * std::sqrt(DT);
        t.errV += t.errV * (-DT / 2) + m * std::sqrt(DT);
        t.sigma = t.rangeQ < .5 ? 5000 : eye ? 20 + .006 * dist : lerp(800, 2, t.sol) * (1 + jam);
        t.pos = o.pos + t.err * t.sigma;
        t.vel = o.vel + t.errV * lerp(20, .2, t.sol);
        t.bearing = norm(rel * (1 / dist) + t.err * .002);
    }
}

// ------------------------------------------------------------------------- flight
double lean(const Q4& q) {                                                      // how far she must roll to stand upright on the screen, rad; 0 with the bow straight up or down, where there is no upright
    V3 b = rot(q, {1, 0, 0}), u = rot(q, {0, 0, 1}), z = V3{0, 0, 1} - b * b.z; return len(z) < .2 ? 0 : std::atan2(dot(cross(u, z), b), dot(u, z));
}
V3 helmRate(const Input& in, V3 b, V3 side) {
    V3 z{0, 0, 1};
    if (len(in.eye) < .5) { V3 r = cross(b, z); bool ok = len(r) > .05; return (ok ? norm(r) : side) * in.up + (ok ? z : norm(cross(side, b))) * -in.right; }
    V3 f = norm(in.eye), r = cross(f, in.head); r = len(r) > .05 ? norm(r) : side; V3 u = cross(r, f);
    auto to = [&](V3 d) { V3 c = cross(b, d); double l = len(c); return l < 1e-6 ? V3{} : c * (std::min(1., 3 * l) / l); };     // the bow goes where the key points on the screen, and comes to rest there
    V3 turn = to(r); double w = std::clamp((std::abs(dot(b, r)) - .9) / .08, 0., 1.);
    turn = turn * (1 - w) + u * (dot(b, f) > -.2 ? -w : w);                      // seen from the side it already points there: go on round, the view comes along
    V3 lift = to(u); double k = std::clamp((std::abs(dot(b, u)) - .7) / .2, 0., 1.);
    lift = lift + (r * dot(lift, r) - lift) * k;                                 // looking up from below, the bow points down the screen: lift it straight through the middle, not round either side
    return turn * in.right + lift * in.up;
}
static constexpr double FAST = 1e6;                                              // m/s: where the help of the drive ends, an hour at full thrust: only a guard for the numbers
void World::fly(Ship& s) {
    if (s.dk && !s.alive) s.dk.reset();
    if (s.dk) { if (s.dk->phase != Dock::Fly) { s.dk->step(s, *this); return; } s.dk->guide(s); }
    const Hull& h = s.hull; const Design& D = *h.d;
    bool match = s.in.match;
    if (s.able() && match && D.spec.ram > 0 && !s.bot && s.blackout <= 0) if (auto it = s.tracks.find(s.in.target); it != s.tracks.end() && it->second.level >= 2) if (Ship* o = find(s.in.target); o && o->alive) { charge(s, it->second); s.in.match = true; match = false; }     // a ram does not match speeds, it runs them down
    const bool able = s.able(); V3 aim = norm(s.in.aim); double want = able ? std::clamp(s.in.throttle, 0., 1.) : 0;
    double ahead = dot(s.vel, s.bow()), push = s.push > 1 ? std::max(1., s.push * std::clamp((FAST - ahead) / 1e5, 0., 1.)) : 1;
    double full = s.thrustMax() / h.mass * push;
    if (match) s.in.brake = false;
    if (s.in.brake) want = 0;
    if (able && match) {
        auto it = s.tracks.find(s.in.target);
        if (it != s.tracks.end() && it->second.level >= 2 && s.blackout <= 0) {
            V3 dv = it->second.vel - s.vel; double m = len(dv);
            want = 0;
            if (m > 5) { aim = norm(dv); if (dot(s.bow(), aim) > .995) want = std::clamp(m / std::max(full * 3, 1.), .02, 1.); }
        }
    }
    if (s.dashT > 0 && !s.in.brake && !match) want = 1;
    s.throttle = toward(s.throttle, want, DT * (s.dashT > 0 ? 3 : .5));
    s.gunErr = -1; s.gunDir = s.bow(); bool follow = able && s.in.gun && !match && s.blackout <= 0;
    if (follow && s.spec().ram > 0) if (auto it = s.tracks.find(s.in.target); it != s.tracks.end() && it->second.level >= 2) if (Ship* o = find(s.in.target); o && o->alive) { aim = collision(s, it->second); follow = false; }      // a ram steers to hit, not to shoot
    if (able) if (auto it = s.tracks.find(s.in.target); it != s.tracks.end() && it->second.level >= 3) {
        Ship* o = find(s.in.target); V3 off, dir; double tof;
        if (o && it->second.level >= 4 && s.in.part >= 0 && s.in.part < int(o->hull.d->modules.size())) off = rot(o->q, o->hull.d->modules[s.in.part].center);
        if (o && lead(s, it->second, off, s.spec().spin_v, s.pos + s.bow() * s.spec().bow, dir, tof)) {
            V3 b = s.bow(), side = dir - b * dot(b, dir); double off = std::atan2(len(cross(b, dir)), dot(b, dir)), bend = std::min(off, s.steer() * M_PI / 180);
            s.gunErr = off - bend; if (off > 1e-9) s.gunDir = b * std::cos(bend) + norm(side) * std::sin(bend);
            if (follow && o->alive) { aim = dir; follow = false; }
        }
    }
    if (follow) if (auto it = s.tracks.find(s.in.target); it != s.tracks.end() && it->second.level >= 1) {      // no firing solution yet: at least face it, without chasing the noise
        Ship* o = find(s.in.target); V3 to = it->second.level >= 2 ? norm(it->second.pos - s.pos) : it->second.bearing;
        if (o && o->alive && std::acos(std::clamp(dot(to, aim), -1., 1.)) > .03) aim = to;
    }
    if (able && (s.in.gun || s.in.match)) s.in.aim = aim;                    // autopilot blind or switched off: hold this heading, not some old order
    bool helm = able && s.in.manual;
    if (helm) aim = s.in.aim = s.bow();
    // follow a moving aim point without lag
    V3 rate = cross(s.lastAim, aim);
    s.aimRate += ((len(rate) < .002 && dot(s.lastAim, aim) > 0 ? rate * (1 / DT) : V3{}) - s.aimRate) * (DT / .4);
    s.lastAim = aim;

    // main engines: thrust acts where the surviving engines are
    V3 F, Teng;
    for (size_t k = 0; k < h.mods.size(); k++) if (D.modules[k].type == Mod::Engine && h.mods[k].working()) {
        V3 f{D.spec.engine_n * (s.dashT > 0 ? D.spec.dash : 1) * h.mods[k].eff * s.throttle, 0, 0};
        F += f; Teng += cross(D.modules[k].center - h.com, f);
    }
    if (D.spec.gimbal > 0) Teng = Teng * .02;
    if (s.ventT > 0) { V3 c = D.modules[s.ventM].center, out = norm(V3{0, c.y, c.z}); Teng += cross(c - h.com, out * (-.4 * D.spec.engine_n)); }     // a burst nozzle blows sideways
    // attitude: limited torque, arrive with zero rate
    V3 cap;
    for (size_t k = 0; k < h.mods.size(); k++) if (D.modules[k].type == Mod::Rcs && able && h.mods[k].working()) {
        V3 r = D.modules[k].center - h.com; double f = D.spec.rcs_n * h.mods[k].eff;
        cap += V3{std::hypot(r.y, r.z), std::hypot(r.x, r.z), std::hypot(r.x, r.y)} * f;
    }
    if (s.throttle < .05) cap = cap * D.spec.drift;
    V3 db = unrot(s.q, aim), ax = cross({1, 0, 0}, db); double sn = len(ax), ang = std::atan2(sn, db.x);
    ax = sn < 1e-9 ? V3{0, 0, 1} : ax * (1 / sn);
    double weak = .6 * std::min(cap.y / h.inertia.m[1][1], cap.z / h.inertia.m[2][2]), tip = std::sqrt(G0 / D.spec.tip);     // 1 g at bow and stern
    double coil = h.efficiency(Mod::Coil);
    bool flywheel = able && s.in.inertia && s.debt < (s.in.gun && !s.in.manual ? .7 : 1) && !s.hot && s.blackout <= 0 && coil > .2;
    // a borrowed spin the thrusters cannot stop: the coils brake it even without power, and the debt still counts
    bool brake = able && !flywheel && coil > .2 && s.debt > 0 && len(s.w) > std::min(std::sqrt(2 * weak * ang), tip) + .002;
    double boost = flywheel || brake ? 200 * coil : 1; cap = cap * boost;
    double alpha = flywheel ? weak * boost : weak, tipLimit = tip * (flywheel ? 5 : 1);
    V3 wd = s.in.hold || s.in.match || s.in.gun ? ax * std::min({std::sqrt(2 * alpha * ang), ang / 1.5, tipLimit}) + unrot(s.q, s.aimRate) : V3{};
    if (helm && flywheel) tipLimit = std::clamp(((.84 - s.debt) * .75 + len(s.w)) / 2, tip, tipLimit);      // always keep enough credit to stop again
    if (helm) {
        V3 rateW = helmRate(s.in, s.bow(), rot(s.q, V3{0, -1, 0})) * tipLimit;
        wd = s.blackout > 0 && !brake ? V3{} : unrot(s.q, rateW); s.aimRate = {};
        if (!s.in.up && !s.in.right && len(s.w) < 2e-4) s.in.manual = false;       // stopped: hold this heading
    }
    V3 gyro = cross(s.w, h.inertia * s.w);
    V3 ask = h.inertia * ((wd - s.w) * 2.5), T = ask + gyro - Teng;
    if (helm) {                                                                  // too much for the thrusters: turn slower, not somewhere else (each axis has its own limit, and the ship may be rolled)
        V3 rest = gyro - Teng; double k = 1; for (int i = 0; i < 3; i++) if (std::abs(ask[i]) > 1e-9) k = std::min(k, ((ask[i] > 0 ? cap[i] : -cap[i]) - rest[i]) / ask[i]);
        T = ask * std::max(k, .1 * std::min(1., len(cap) / (len(ask) + 1e-9))) + rest;
    }
    if (able && s.blackout <= 0 && !brake && !s.busy && (s.in.roll || (!s.bot && !s.in.tilt))) {      // the roll has its own share of the thrusters and never slows the turn
        double ix = h.inertia.m[0][0], own = cap.x / boost, al = .6 * own / ix, most = std::min(.9, std::sqrt(1.2 * al)), a = lean(s.q);
        double wr = s.in.roll ? s.in.roll * most : std::copysign(std::min({std::sqrt(2 * al * std::abs(a)), std::abs(a) / 1.5, most}), a);
        T.x = std::clamp(ix * (wr - s.w.x) * 2.5 + gyro.x - Teng.x, -own, own);
    }
    for (int k = 0; k < 3; k++) T[k] = std::clamp(T[k], -cap[k], cap[k]);
    if (flywheel || brake) {                                                     // whatever the thrusters could not have done is borrowed
        V3 own = cap * (1 / boost), ex;
        for (int k = 0; k < 3; k++) ex[k] = std::max(0., std::abs(T[k]) - own[k]);
        double dw = len(h.invInertia * ex) * DT;
        s.debt += dw / .75;
    }
    s.w += h.invInertia * (T + Teng - gyro) * DT; if (double q = len(s.w); !(q < 2)) s.w = q < 1e9 ? s.w * (2 / q) : V3{};      // the plating would not stand more, and neither would the arithmetic

    V3 c0 = s.pos + rot(s.q, h.com);
    s.acc = rot(s.q, F) * (push / h.mass); s.retro = 0;
    if (able && s.in.brake && !s.busy) {                                                 // the forward nozzles: a little weaker than the main engines, whatever way the bow points
        double v = len(s.vel), most = .8 * D.spec.retro_k * s.thrustMax() / h.mass * s.push; if (v < .5) { s.vel = {}; s.in.brake = false; }
        else if (most > 0) { double a = std::min(most, v / DT); s.acc += s.vel * (-a / v); s.retro = a / most; }
    }
    if (able && s.in.gun && !s.busy && D.spec.swerve > 0 && s.blackout <= 0 && !s.hot) if (auto it = s.tracks.find(s.in.target); it != s.tracks.end() && it->second.level >= 2) {      // side nozzles, for the last stretch
        V3 k; collision(s, it->second, &k); double m = len(k), most = D.spec.swerve * h.efficiency(Mod::Rcs); if (m > 1) { double g = std::min(m, most); s.acc += k * (g / m); s.heat += D.spec.eng_heat * .5 * (g / D.spec.swerve) * DT; }
    }
    if (pull.mu > 0) s.vel += fall(s.pos) * DT;
    s.vel += s.acc * DT;
    c0 += s.vel * DT;
    double wl = len(s.w);
    if (wl > 1e-12) s.q = normq(s.q * axisAngle(s.w, wl * DT));
    s.pos = c0 - rot(s.q, h.com);
}

// ------------------------------------------------------------------- power and weapons
void World::gunnery(Ship& s) {
    if (!s.able()) { s.blackout = std::max(0., s.blackout - DT); for (auto& u : s.turrets) u.onTarget = u.blocked = u.inArc = false; return; }
    const Hull& h = s.hull; const Design& D = *h.d;
    double cap = s.energyMax();
    const Spec& S = D.spec;
    s.energy += s.power() * s.fit(FArc, .6) * DT;
    if (s.in.radar && s.blackout <= 0) s.draw(S.radar_w * s.hull.switchedOn(Mod::Sensor) * (1 + .1 * std::max(0, int(s.locks.size()) - 1)));      // every further ship held costs power and heat
    s.blackout = std::max(0., s.blackout - DT); s.ionT = std::max(0., s.ionT - DT);

    auto it = s.tracks.find(s.in.target);
    const Track* t = it == s.tracks.end() ? nullptr : &it->second;
    Ship* o = t ? find(t->id) : nullptr;
    V3 off;                                                                      // selected module, once we can see it
    if (o && t->level >= 4 && s.in.part >= 0 && s.in.part < int(o->hull.d->modules.size())) off = rot(o->q, o->hull.d->modules[s.in.part].center);

    struct Aim { int id; const Track* t; Ship* o; int n; }; std::vector<Aim> aims;          // what the battery may shoot at; [0] is the designated one
    for (int i : s.locks) if (Ship* q = find(i); q && q->alive) { auto k = s.tracks.find(i); if (k != s.tracks.end() && k->second.level >= 3 && (i == s.in.target || len(k->second.pos - s.pos) < S.slug_v * 15)) aims.push_back({i, &k->second, q, 0}); }
    for (auto& u : s.turrets) for (auto& a : aims) a.n += a.id == u.target;
    bool dark = s.blackout > 0 || s.spool > 0 || s.hot || s.busy;
    // behind a distortion field the battery waits for a window and fires together
    bool shut = s.field > .05 && s.window <= 0; int ready = 0, able = 0, lit = 0;
    for (Turret& u : s.turrets) {
        const ModuleDef& m = D.modules[u.module];
        u.onTarget = u.blocked = u.inArc = false;
        if (!h.mods[u.module].working()) continue;
        if (dark && !(s.blackout > 0 && !s.hot && !s.busy && lit++ < S.dark_guns)) continue;             // a few turrets hang on their own cells
        double need = std::min(S.tur_w * DT * (s.led ? 1.2 : 1), S.tur_j - u.charge);
        if (need > 0 && s.draw(need / DT)) u.charge += need;
        V3 n = m.normal, f{1, 0, 0}, side = cross(n, f), piv = m.center + n * S.pivot, dir; double tof = 0;
        double az = 0, el = 0; bool sol = false;
        auto lay = [&](const Aim& a) {
            if (!lead(s, *a.t, a.id == s.in.target ? off : V3{}, S.slug_v, s.pos + rot(s.q, piv), dir, tof)) return false;
            V3 b = unrot(s.q, dir);
            el = std::asin(std::clamp(dot(b, n), -1., 1.)); az = std::atan2(dot(b, side), dot(b, f));
            return el >= S.el_min * M_PI / 180 && el <= S.el_max * M_PI / 180;
        };
        u.hold -= DT; int was = u.target; const Aim* now = nullptr; for (auto& a : aims) if (a.id == u.target) now = &a;
        if (u.stuck > 1) { u.avoid = u.target; u.hold = u.stuck = 0; } else if (u.hold <= 0) u.avoid = -1;                        // our own hull is in the way: try another
        if (S.locks <= 1) { u.target = aims.empty() ? -1 : aims[0].id; now = aims.empty() ? nullptr : &aims[0]; }
        else if (!now || u.hold <= 0 || (now->id != s.in.target && !lay(*now))) {
            double best = 1e18; const Aim* pick = nullptr;
            for (auto& a : aims) {
                if (a.id == u.avoid || !lay(a) || tof > 15) continue;
                double turn = std::hypot(std::remainder(az - u.az, 2 * M_PI), el - u.el), c = a.id == s.in.target ? -100 : tof + turn * 4 + (a.n - (a.id == was) >= 3 ? 12 : 0) - (a.id == was ? 2 : 0);
                if (c < best) { best = c; pick = &a; }
            }
            now = pick ? pick : !aims.empty() && aims[0].id == s.in.target ? &aims[0] : nullptr; u.target = now ? now->id : -1; u.hold = u.avoid >= 0 ? 4 : 1;
            for (auto& a : aims) a.n += (a.id == u.target) - (a.id == was);
        }
        az = el = 0; if (now) { sol = u.inArc = lay(*now); if (!sol) el = std::clamp(el, 0., S.el_max * M_PI / 180); }
        double da = std::remainder(az - u.az, 2 * M_PI);
        double step = S.slew * M_PI / 180 * DT * s.fit(FGun, .5);
        u.az = std::remainder(u.az + std::clamp(da, -step, step), 2 * M_PI); u.el = toward(u.el, el, step);
        if (!sol) continue;
        double tol = std::max(1e-4, .3 * now->t->sigma / std::max(1e3, len(now->t->pos - s.pos)));       // no point in waiting for more than the track is worth
        u.onTarget = std::abs(std::remainder(az - u.az, 2 * M_PI)) < tol && std::abs(el - u.el) < tol;
        V3 bar = (f * std::cos(u.az) + side * std::sin(u.az)) * std::cos(u.el) + n * std::sin(u.el);
        u.blocked = u.onTarget && h.blocked(piv + n * (std::max(0., D.cell - 5) * 1.3), bar, u.module);   // coarse cells stand proud of the real plating
        u.stuck = u.blocked && aims.size() > 1 ? u.stuck + DT : 0;
        if (u.onTarget && !u.blocked) { able++; ready += u.charge >= S.tur_j * .999; }
        if (!u.onTarget || u.blocked || !s.in.weaponsFree || shut || s.flakHold || u.charge < S.tur_j * .999 || s.ammo <= 0 || tof > 15) continue;
        V3 wdir = norm(rot(s.q, norm(bar)) + rng.gauss3() * 1.5e-4);
        Slug g{nextSlug++, s.id, s.pos + rot(s.q, piv) + wdir * S.muzzle, s.vel + wdir * S.slug_v, S.slug_dmg, 0, int(S.slug_kind)};
        slugs.push_back(g);
        s.vel += wdir * (-S.slug_kg * S.slug_v / h.mass);
        u.charge = 0; s.ammo--;
        events.push_back({Event::Fire, tick, s.id, u.target, u.module, 0, g.pos, wdir, int(S.slug_kind)});
    }
    bool heavy = false; if (s.field > .05) for (auto& g : slugs) heavy |= g.spinal == 1 && g.owner != s.id && !g.bent && len(g.pos - s.pos) < 9e4 && dot(g.vel - s.vel, g.pos - s.pos) < 0;    // no window while a heavy shot is close
    if (heavy) s.window = 0;
    if (!heavy && s.field > .05 && s.in.weaponsFree && s.window <= 0 && s.windowT <= 0 && able && ready >= std::max(1, able * 2 / 3)) { s.window = 1.6; s.windowT = 7; }
    // spinal gun: dumps the whole capacitor along the bow
    if (s.spinalReq) {
        s.spool -= DT * s.fit(FGun, .6);
        if (h.efficiency(Mod::Spinal) <= 0) { s.spinalReq = false; s.spool = 0; }
        else if (s.spool <= 0) {
            V3 d = norm(s.gunDir + rng.gauss3() * 4e-5);
            Slug g{nextSlug++, s.id, s.pos + s.bow() * S.bow, s.vel + d * S.spin_v, S.spin_dmg * std::max(0., s.energy) / S.cap_j, 0, 1};
            slugs.push_back(g);
            s.vel += d * (-S.spin_kg * S.spin_v / h.mass);
            s.heat += s.energy * .5; s.energy = 0; s.blackout = S.spin_dark; s.field = 0; s.spinalReq = false; s.spool = 0;
            events.push_back({Event::SpinalFire, tick, s.id, s.in.target, -1, 0, g.pos, d, 1});
        }
    }
    s.energy = std::clamp(s.energy, 0., cap);
}

// -------------------------------------------------------- projectiles and damage
void World::moveSlugs(const std::vector<std::pair<V3, Q4>>& before) {
    std::erase_if(slugs, [&](Slug& g) {
        bend(g); if (pull.mu > 0) g.vel += fall(g.pos) * DT;
        V3 p0 = g.pos; g.pos += g.vel * DT; g.age += DT;
        int best = -1; double bt = 2;
        for (size_t i = 0; i < ships.size(); i++) {
            if ((ships[i]->id == g.owner && g.age < 1) || ships[i]->id == g.skip || !ships[i]->real()) continue;
            // relative segment: at 10 km/s a slug crosses 167 m per tick, so test the swept path
            V3 a = p0 - before[i].first, d = (g.pos - ships[i]->pos) - a;
            double q = dot(d, d), u = q > 0 ? std::clamp(-dot(a, d) / q, 0., 1.) : 0;
            V3 at;
            if (len(a + d * u) < ships[i]->spec().radius && u < bt && ships[i]->hull.trace(unrot(before[i].second, a), unrot(ships[i]->q, a + d), at)) { bt = u; best = int(i); }
        }
        if (best >= 0) {
            Ship& s = *ships[best];
            DamageResult r = s.hull.penetrate(unrot(before[best].second, p0 - before[best].first), unrot(s.q, g.pos - s.pos), g.spinal == 1 ? bite(g.owner, s, g.energy) * mortar(g.owner, s) : g.energy);
            if (r.hit) {
                Ship* o = find(g.owner); bool on = g.spinal == 1 && g.skip < 0 && o && o->spec().pierce > 0; applyDamage(s, r, g);
                if (g.spinal == 0 && o && o->spec().ion > 0 && s.alive) {               // charged shot: it empties the capacitor, and an empty ship goes dark for a while
                    s.energy = std::max(0., s.energy - o->spec().ion);
                    if (s.energy < .03 * s.spec().cap_j && s.blackout <= 0 && s.ionT <= 0) { s.blackout = 5; s.ionT = 14; s.stuns++; s.spool = 0; s.spinalReq = false; events.push_back({Event::Stun, tick, g.owner, s.id, -1, 5, {}, {}, 0}); }
                }
                if (on) g.skip = s.id, g.energy *= .5;
                return !on;
            }
        }
        return g.age > 60;
    });
}

void World::applyDamage(Ship& s, DamageResult& r, const Slug& g) {
    s.hits.push_back({tick, g.owner, r.entry, r.exit, r.killed, g.spinal});
    if (s.hits.size() > 200) s.hits.erase(s.hits.begin());
    s.vel += (g.vel - s.vel) * ((g.spinal == 1 ? 2000 : g.spinal == 2 ? 500 : g.spinal == 3 ? 40000 : g.spinal == 4 ? 3000 : 50) / std::max(s.hull.mass, 1e7));
    if (s.big()) s.matter = std::min(1., s.matter + r.severed.size() * .0004);   // what breaks off can be eaten again
    events.push_back({Event::Hit, tick, g.owner, s.id, -1, int(r.killed.size()), r.entry, r.exit, g.spinal, unrot(s.q, norm(s.vel - g.vel))});
    for (int m : r.detonated) events.push_back({Event::Detonation, tick, g.owner, s.id, m, 0, {}, {}, 0});
    for (int m : r.disabled) events.push_back({Event::Disabled, tick, g.owner, s.id, m, 0, {}, {}, 0});
    for (int m : r.lostPower) events.push_back({Event::PowerLost, tick, g.owner, s.id, m, 0, {}, {}, 0});
    if (!r.severed.empty()) events.push_back({Event::Severed, tick, g.owner, s.id, -1, int(r.severed.size()), {}, {}, 0});
    if (!r.detonated.empty()) {
        double all = 0, live = 0;
        for (size_t k = 0; k < s.hull.mods.size(); k++) if (s.hull.d->modules[k].type == Mod::Magazine) { all++; live += s.hull.mods[k].eff > 0; }
        s.ammo = std::min(s.ammo, int(s.spec().ammo * live / all));
    }
    fault(s, r.entry, r.exit, int(r.killed.size()));
    std::vector<int> gone = r.disabled; broken(s, gone, g.owner);
    kill(s, g.owner);
}

// Crippled once the command deck is gone, whatever did it; dead when it does not come back, or when there is too little left to save.
void World::kill(Ship& s, int from, bool now) {
    bool core = false;
    for (size_t k = 0; k < s.hull.mods.size(); k++) core |= s.hull.d->modules[k].type == Mod::Core && s.hull.mods[k].eff > 0;
    if (s.alive && !core && !now) {
        if (s.lame > 0 && from != s.id && find(from)) s.by = from;                // whoever shot last
        now = s.hull.left() < .25; if (!now && s.lame <= 0) cripple(s, from);
    }
    if (s.alive && now) {
        s.alive = false; s.lame = 0; s.faults.clear(); s.crews.assign(s.crews.size(), {}); s.deadFor = 0; s.spinalReq = false; s.spool = 0;
        if (Ship* k = find(from); k && k != &s) k->kills++;
        events.push_back({Event::Killed, tick, from, s.id, -1, 0, {}, {}, 0});
    }
}

// ---------------------------------------------------------------------- strike group
// Raider: a fast pass at 10-15 km, canisters away inside 19 km, straight on and out, turn, again.
void World::raid(Ship& s, const Track& t) {
    V3 rel = t.pos - s.pos, to = norm(rel), v = s.vel - t.vel; double dist = len(rel), R = 0;
    if (Ship* o = find(t.id)) R = o->spec().radius;
    if (len(s.botJink) < .5) { V3 r = rng.gauss3(); s.botJink = norm(r - to * dot(r, to)); }
    V3 want;
    // a big pack attacks in relays: six at a time, the others circle out of reach of the worst of it
    int busy = 0, waiting = 0; for (auto& q : ships) if (q->id != s.id && q->bot && q->alive && q->spec().role == 1 && q->team == s.team) (q->botPhase == 2 ? waiting : busy)++;
    if (s.botPhase == 2 && busy < 6) { s.botPhase = 0; s.botJink = {}; }
    else if (s.botPhase == 0 && busy >= 6 && dist > R + 3.2e4) s.botPhase = 2;
    if (s.botPhase == 2) want = s.botJink * 300 + to * (dist > R + 8.5e4 ? 900 : dist < R + 6.5e4 ? -900 : 0);
    else if (s.botPhase == 0) {
        want = norm(rel + s.botJink * (R + 9e3)) * (1150 + 150 * (s.id % 5));        // different speeds, so the passes do not all come at once
        if (dist < R + 1.5e4 && t.level >= 2 && s.tReload <= 0) { fireTorpedoes(s.id); fireMissiles(s.id); s.botPhase = 1; }
        else if (dist < R + 8e3) s.botPhase = 1;
        else if (dist < R + 3.4e4 && dist > R + 1.8e4 && s.tReload <= 0 && s.h() < .5 && dot(s.bow(), s.in.aim) > .97 && len(want - v) > 250) dash(s);      // the last stretch, under fire                                   // through; while still turning round it is far away and must not give up
    } else {
        want = norm((len(v) > 300 ? norm(v) : s.botJink) - to * .5) * 1400;
        if (dist > R + 3.2e4 && s.tReload < 28) { s.botPhase = waiting ? 2 : 0; s.botJink = {}; }
    }
    V3 dv = want - v; double need = len(dv);
    s.in.match = s.in.gun = false; s.in.aim = need > 60 ? norm(dv) : to;
    s.in.throttle = need > 60 && dot(s.bow(), s.in.aim) > .9 ? std::clamp(need / 250, .1, 1.) : 0;
}

// Which way to point so as to run into it: against the miss that is coming. `push`: what the side nozzles ought to do, m/s2.
V3 World::collision(const Ship& s, const Track& t, V3* push) const {
    V3 rel = t.pos - s.pos, to = norm(rel), v = s.vel - t.vel; double d = len(rel), in = dot(v, to), a = std::max(5., s.thrustMax() / s.hull.mass);
    const Ship* o = nullptr; for (auto& q : ships) if (q->id == t.id) o = q.get();
    double T = std::clamp(d / std::max(in, 250.), .35, 12.); V3 miss = (v - to * in) * -T; if (o && t.level >= 3) miss += (o->acc - to * dot(o->acc, to)) * (.5 * T * T);
    V3 k = miss * (3.5 / (T * T)); if (push) *push = d < 2e4 && in > 50 ? k : V3{}; k = k * (1 / a); if (double q = len(k); q > .6) k = k * (.6 / q);
    return norm(to + k);
}
// Ram: in with everything it has, through or past, round, and again. Not faster than it can still steer.
void World::charge(Ship& s, const Track& t) {
    V3 rel = t.pos - s.pos, to = norm(rel), v = s.vel - t.vel; double d = len(rel), in = dot(v, to), on = dot(s.bow(), collision(s, t));
    s.in.match = false; s.in.gun = true; s.in.throttle = on < .8 ? 0 : in < 1300 || d > 3e4 && in < 1800 ? 1. : 0;
    s.in.brake = len(v) > 2000 || (in < -250 && d > 6e3);                        // far past it: stop first, then turn back
    if (in > 200 && in < 1500 && d < 1.2e4 && d > 3e3 && on > .97 && s.h() < .7) dash(s);
    if (s.missiles > 0 && s.mReload <= 0 && t.level >= 3 && t.sol > .7) fireMissiles(s.id);
}
// The prow of a ram against whatever it runs into. Other ships pass each other: space is large, and nobody else is built to live through it.
void World::ramming(const std::vector<std::pair<V3, Q4>>& before) {
    for (size_t i = 0; i < ships.size(); i++) {
        Ship& s = *ships[i]; const Spec& S = s.spec(); if (S.ram <= 0) continue; s.ramT = std::max(0., s.ramT - DT); if (s.ramT > 0 || !s.able() || !s.real() || s.dk || s.busy) continue;
        for (size_t j = 0; j < ships.size(); j++) {
            Ship& o = *ships[j]; if (i == j || !o.real() || !o.alive || o.dk || o.truce || (s.team && o.team == s.team) || (o.id != s.in.target && !o.bot)) continue;
            V3 d0 = before[i].first - before[j].first, d1 = s.pos - o.pos; double reach = S.radius + o.spec().radius; if (len(d1) > reach + len(d1 - d0)) continue;
            V3 rv = s.vel - o.vel; double sp = len(rv); if (sp < 60) continue;
            double c = s.hull.d->cell, w = 3.5 * c; V3 at; bool met = false;
            for (int k = 0; k < 9 && !met; k++) { V3 n{S.tip, k ? w * std::cos(k * M_PI / 4) : 0, k ? w * std::sin(k * M_PI / 4) : 0}; V3 a = unrot(before[j].second, d0 + rot(before[i].second, V3{-S.tip * .5, n.y, n.z})), b = unrot(o.q, d1 + rot(s.q, n)); met = o.hull.trace(a, b, at); }
            if (!met) continue;
            // through it, along the way the two met: the wedge opens a trench as wide as itself
            V3 dir = unrot(o.q, norm(rv)), u = norm(cross(dir, std::abs(dir.z) < .9 ? V3{0, 0, 1} : V3{0, 1, 0})), x = cross(dir, u); double E = S.ram * std::min(sp / 1000, 3.); s.ramT = 5; s.rams++;
            double ms = s.hull.mass, mo = o.hull.mass; V3 push = rv * (.6 / (ms + mo));
            for (int k = 0; k < 7 && o.alive; k++) {
                V3 off = k ? u * (w * std::cos(k * M_PI / 3)) + x * (w * std::sin(k * M_PI / 3)) : V3{};
                DamageResult r = o.hull.penetrate(at + off - dir * (o.spec().radius * .6), at + off + dir * (o.spec().radius * 2.2), E / 7);
                if (r.hit) { Slug g{}; g.owner = s.id; g.vel = o.vel + norm(rv) * std::min(sp, 1.); g.spinal = 5; applyDamage(o, r, g); }
            }
            o.vel += push * ms; s.vel += push * -mo;
            blast(s, V3{S.tip - c, 0, 0}, 3.2, S.prow * std::min(sp / 1000, 3.), o.id); break;
        }
    }
}

// Lancer: keeps 85-125 km, coasts while it charges, then picks a new spot.
void World::snipe(Ship& s, const Track& t) {
    V3 rel = t.pos - s.pos, to = norm(rel), v = s.vel - t.vel; double dist = len(rel); V3 dir; double tof;
    bool ready = s.botCd <= 0 && s.energy > .9 * s.spec().cap_j * s.hull.efficiency(Mod::Capacitor) && s.energy > .3 * s.spec().cap_j && !s.hot && s.blackout <= 0 && s.hull.efficiency(Mod::Spinal) > 0;
    s.in.match = false;
    if (s.spool > 0 || (ready && t.level >= 3 && t.sol > .8 && dist < 1.5e5 && lead(s, t, {}, s.spec().spin_v, s.pos, dir, tof))) {
        s.in.gun = true; s.in.throttle = 0;
        if (s.spool <= 0 && s.gunErr >= 0 && s.gunErr < 12 / dist) {
            Ship* o = find(t.id); if (t.level >= 4 && o) for (int k = 0; k < 40; k++) { int i = int(rng.uni() * o->hull.mods.size()) % int(o->hull.mods.size()); if (o->hull.mods[i].eff > 0 && o->hull.d->modules[i].type != Mod::Core) { s.in.part = i; break; } }
            s.botShot = t.id; s.botCd = 32 + rng.uni() * 14; fireSpinal(s.id);
        }
        return;
    }
    s.in.gun = false;
    if (len(s.botJink) < .5) { V3 r = rng.gauss3(); s.botJink = norm(r - to * dot(r, to)); }
    V3 want = s.botJink * 120 + to * (dist > 1.25e5 ? 900 : dist < 8.5e4 ? -900 : 0), dv = want - v; double need = len(dv);
    s.in.aim = need > 60 ? norm(dv) : to;
    s.in.throttle = need > 60 && dot(s.bow(), s.in.aim) > .9 ? std::clamp(need / 250, .1, 1.) : 0;
}

// ---------------------------------------------------------------------- a ship of ours that goes along
int World::prey(const Ship& s) const {                                          // nobody far from the ship it looks after; first the one that ship has picked
    const Ship* c = nullptr; for (auto& o : ships) if (o->id == s.chief) c = o.get(); if (!c || !c->alive) return -1;
    double best = 2.5e5; int id = -1; if (s.word == 1 && c->in.target < 0) return -1;      // told to shoot at what the captain shoots at, and nothing is picked
    for (auto& [k, t] : s.tracks) for (auto& o : ships) if (o->id == k && o->alive && !o->doomed() && !o->truce && t.level >= 1 && o->team && o->team != s.team && (s.word != 1 || k == c->in.target)) { double d = len(o->pos - c->pos); if (d < 2.5e5) d *= k == c->in.target ? .3 : k == s.in.target ? .7 : 1; if (d < best) best = d, id = k; }
    return id;
}
void World::follow(Ship& s) {
    s.in.target = -1; s.in.match = s.in.gun = s.in.manual = s.in.jam = s.in.nano = s.in.brake = false; s.in.throttle = 0; Ship* c = find(s.chief); if (!c || s.busy) return;
    V3 d = s.pos - c->pos; double R = (s.spec().radius + c->spec().radius) * 1.6 + (c->dk ? 7000 : 900), r = len(d), a = std::max(.5, s.thrustMax() * s.push / s.hull.mass);
    V3 out = r > 1 ? d * (1 / r) : V3{0, 1, 0}, go = out * (R - r); double far = len(go), v = std::min({std::sqrt(.6 * a * far), far * .08, 4000.}); V3 dv = c->vel + (far > R * .3 ? norm(go) * v : V3{}) - s.vel; double need = len(dv);
    if (need < (s.lastFollow ? 4 : 20)) { s.lastFollow = false; s.in.aim = c->alive ? c->bow() : s.bow(); return; }
    s.lastFollow = true; s.in.aim = norm(dv); s.in.throttle = dot(s.bow(), s.in.aim) > .97 ? std::clamp(need / (a * 1.5), .03, 1.) : 0;
}
void World::leash(Ship& s) {                                                    // fighting, but not out of reach of the ship it looks after: the turrets go on while the engines bring it back
    Ship* c = find(s.chief); if (!c || !s.alive) return; V3 d = s.pos - c->pos; double r = len(d), far = s.spec().role == 2 || s.big() ? 8e4 : 3e4; if (r < far) return;
    V3 in = d * (-1 / r), dv = c->vel + in * std::min(1500., (r - far * .7) * .05) - s.vel; if (dot(dv, in) < 60) return;
    s.in.match = s.in.gun = s.in.brake = false; s.in.aim = norm(dv); s.in.throttle = dot(s.bow(), s.in.aim) > .9 ? 1 : 0;
}

// ---------------------------------------------------------------------- a ship in a squad
int World::marked(const Ship& s) const {                                       // the squad's mark, or whoever is near enough to be shot at meanwhile
    auto sees = [&](int i) { auto t = s.tracks.find(i); return t != s.tracks.end() && t->second.level >= 1 && !t->second.fake ? &t->second : nullptr; };
    const Ship *now = nullptr, *mark = nullptr; for (auto& o : ships) { if (o->id == s.in.target && o->alive) now = o.get(); if (o->id == s.sPrey && o->alive) mark = o.get(); }
    if (now && now->phantomOf >= 0 && now->phantomOf == s.sPrey && sees(now->id)) return now->id;          // it cannot tell it from the real one
    if (mark && sees(mark->id) && len(mark->pos - s.pos) < 1.4e5) return mark->id;
    double best = 7e4; int id = -1;
    for (auto& o : ships) if (o->alive && o->team && o->team != s.team && !o->truce && sees(o->id)) { double d = len(o->pos - s.pos) * (o->id == s.in.target ? .7 : 1); if (d < best) best = d, id = o->id; }
    return id >= 0 || !mark || !sees(mark->id) ? id : mark->id;
}
void World::keep(Ship& s) {                                                     // to its place in the squad, and there it weaves
    s.in.match = s.in.gun = s.in.brake = s.in.manual = false; double a = std::max(.5, s.thrustMax() / s.hull.mass);
    V3 d = s.sAt - s.pos, want; double far = len(d); if (far > 400) want = d * (std::min({std::sqrt(.7 * a * far), far * .07, 1300.}) / far);
    if (s.in.target >= 0) { if (!s.big() && (tick + s.id * 97) % int(60 * KP) == 0) { V3 r = rng.gauss3(); s.botJink = norm(r); } want += s.botJink * std::min(KJ, KP * .6 * a); }
    for (auto& o : ships) if (o->id != s.id && o->real() && o->alive) { V3 q = s.pos - o->pos; double r = len(q), R = (s.spec().radius + o->spec().radius) * 2 + 500; if (r < R && r > 1) want += q * (150 * (1 - r / R) / r); }
    if (pull.mu > 0) {                                                           // never through the middle: round it, and hold against the pull
        V3 q = s.pos - pull.at; double r = std::max(1., len(q)), R = 5e4; V3 out = q * (1 / r); if (r < R * 1.4) { double in = -dot(want, out); if (in > 0) { V3 side = d - out * dot(d, out); want += out * in + norm(side, cross(out, V3{0, 0, 1})) * std::min(in, 500.); } }
        if (r < R) want += out * (900 * (1 - r / R) + 120); want += fall(s.pos) * -6;
    }
    V3 dv = want - s.vel; double need = len(dv), slack = 25;
    if (need < slack) { auto t = s.tracks.find(s.in.target); if (t != s.tracks.end() && t->second.level >= 1) s.in.aim = t->second.bearing; s.in.throttle = 0; return; }
    s.in.aim = norm(dv); s.in.throttle = dot(s.bow(), s.in.aim) > .9 ? std::clamp(need / (a * 2), .05, 1.) : 0;
}
void World::drill(Ship& s, const Track& t) {                                    // the special ones fight as they always do, but only near their squad
    int role = s.spec().role > 0 ? int(s.spec().role) : 0; double d = t.level >= 2 ? len(t.pos - s.pos) : 1e9; bool go = s.sOrder == 0 || s.sOrder == 2;
    if (t.level < 2) return keep(s);
    if (role == 1) { if (go && d < 7e4) return raid(s, t); keep(s); if (d < 1.5e4 + 5e3 && s.tReload <= 0) fireTorpedoes(s.id); return; }
    if (role == 4) return go && d < 5e4 ? charge(s, t) : keep(s);
    if (role == 2) { snipe(s, t); if (!s.in.gun) keep(s); return; }
    herd(s, t); keep(s);
}

// ---------------------------------------------------------------------- simple opponent
void World::think(Ship& s) {
    if (!s.alive) return;
    s.in.radar = s.in.weaponsFree = s.in.hold = true;
    double best = 1e18; int id = -1;
    auto root = [](const Ship& q) { return q.real() ? q.id : q.phantomOf; };
    Ship* now = find(s.in.target); auto nt = s.tracks.find(s.in.target);
    if (now && (!now->alive || nt == s.tracks.end() || nt->second.level < 1)) now = nullptr;
    for (auto& [k, t] : s.tracks) {
        Ship* o = find(k);
        if (!o || !o->alive || t.level < 1 || (s.team && o->team == s.team)) continue;
        if (now && o != now && root(*o) == root(*now)) continue;                 // cannot tell a ship from its phantoms: stay with the one picked
        double d = len(o->pos - s.pos) * (k == s.in.target ? .7 : 1);
        if (d < best || (d == best && k < id)) { best = d; id = k; }
    }
    if (id >= 0 && id != s.in.target) {                                          // several contacts that look the same: guess
        std::vector<int> same; for (auto& [k, t] : s.tracks) if (Ship* o = find(k); o && o->alive && t.level >= 1 && root(*o) == root(*find(id))) same.push_back(k);
        std::sort(same.begin(), same.end()); id = same[size_t(rng.uni() * same.size()) % same.size()];
    }
    if (s.chief >= 0) {
        id = prey(s); const bool near = s.word == 2 || s.hull.left() < .3;       // told to stay close, or badly hurt: keeps its place, and what it can reach from there it shoots at
        if (id < 0) return follow(s);
        if (near) { follow(s); s.in.target = id; const Track& t = s.tracks[id]; if (t.level >= 3 && t.sol > .7 && s.missiles > 0 && s.mReload <= 0) fireMissiles(s.id); return; }
    }
    if (s.squad >= 0) id = marked(s);
    s.in.target = id;
    if (id < 0 && s.squad >= 0) return keep(s);
    if (id < 0) { s.in.throttle = 0; s.in.match = false; return; }
    const Track& t = s.tracks[id];
    s.botCd = std::max(0., s.botCd - DT);
    if (s.spinalReq && s.spec().role == 2 && (id != s.botShot || t.level < 3)) { s.spinalReq = false; s.spool = 0; s.botCd = 14; }      // lost what it was aiming at: abort the charge
    if (s.squad >= 0 && (t.level < 2 || s.spec().role)) return drill(s, t);
    if (t.level < 2) { s.in.aim = t.bearing; s.in.throttle = s.spec().role == 2 ? 0 : .3; return; }
    if (s.spec().role == 1) return raid(s, t);
    if (s.spec().role == 2) return snipe(s, t);
    if (s.spec().role == 3) return herd(s, t);
    if (s.spec().role == 4) return charge(s, t);
    V3 rel = t.pos - s.pos; double dist = len(rel); V3 to = norm(rel), dv = t.vel - s.vel;
    s.in.match = len(dv) > 1200 || (s.in.match && len(dv) > 150);
    if (Ship* o = find(id); o && o->spec().ram > 0) if (double in = dot(dv, to) * -1; in > 300 && dist / in < 9) {      // it means to run us down: straight out of its way, guns still going
        V3 side = s.bow() - to * dot(s.bow(), to); s.in.match = s.in.gun = false; s.in.aim = norm(len(side) > .2 ? side : s.botJink); s.in.throttle = 1; if (dist / in > 2) dash(s); return;
    }
    s.botT -= DT;
    if (s.botT <= 0) { s.botT = 6 + rng.uni() * 8; V3 r = rng.gauss3(); s.botJink = norm(r - to * dot(r, to)); }
    if (t.level >= 3 && t.sol > .7 && s.missiles > 0 && s.mReload <= 0) fireMissiles(s.id);
    if (s.spec().torp_dmg > 0 && t.level >= 3 && dist < s.spec().best_hi) fireTorpedoes(s.id);
    if (s.fuse > 0 && s.fuse < 1.2) s.in.eject = true;
    if (!s.big()) {                                                    // a cruiser with borrowed end-tier parts
        s.in.oracle = s.h() < .7 && s.hull.efficiency(Mod::Oracle) > 0; s.in.jam = s.spec().veil > 0 && s.h() < (s.in.jam ? .85 : .7) && s.hull.efficiency(Mod::Jammer) > 0; s.in.nano = s.spec().mend > 0 && s.matter > .02 && s.h() < .8 && s.hull.efficiency(Mod::Foundry) > 0;
        if (t.level >= 3 && s.phantomCd <= 0 && s.hull.efficiency(Mod::Decoy) > 0 && (!missiles.empty() || s.h() > .3 || tick > 1200)) firePhantoms(s.id);
    } else {                                           // end-tier captain
        bool threat = false; for (auto& g : slugs) threat |= g.owner != s.id && len(g.pos - s.pos) < 1.2e5;
        s.in.field = s.spec().field_auto <= 0 && threat && s.h() < .85; s.in.oracle = s.h() < .6; s.in.jam = s.spec().jam_r > 0 && s.h() < .7; s.in.nano = s.matter > .02 && s.h() < .8;
        s.in.inertia = s.debt < .6 && dot(s.bow(), norm(s.in.aim)) < .8;
        if (t.level >= 3 && s.phantomCd <= 0) firePhantoms(s.id);
        if (dist > 1.6e5 && s.warpT <= 0 && s.warpCd <= 0) startWarp(s.id, to);
    }
    V3 dir; double tof;
    bool shot = t.level >= 3 && t.sol > .85 && s.energy > .8 * s.spec().cap_j && !s.hot && dist < 7e4 && s.blackout <= 0 && lead(s, t, {}, s.spec().spin_v, s.pos, dir, tof);
    if (shot || s.spool > 0) {
        s.in.gun = true; s.in.match = false; s.in.throttle = 0;
        if (shot && s.gunErr >= 0 && s.gunErr < 12 / dist) fireSpinal(s.id);
        return;
    }
    s.in.gun = false; if (s.squad >= 0) return keep(s);
    if (s.spec().threat < 1) {                                          // the small ones have to get close: their guns do nothing from afar. A burn spoils the aim of whoever shoots at us, but nobody burns for ever
        double hi = s.spec().best_hi, lo = s.spec().best_lo, closing = -dot(rel, dv) / std::max(1., dist), want = (dist - .5 * (lo + hi)) * .04; bool in = dist < 1.3 * hi;
        s.in.match = in && len(dv) > 900; s.in.aim = norm(to * (closing < want ? 1.5 : -.8) + s.botJink * (in ? 1. : .4));
        s.in.throttle = !in ? 1 : s.botCd > 0 || std::abs(closing - want) > 400 ? .9 : 0; if (s.botT > 100 || s.botT < DT * 1.5) s.botCd = 2 + 2 * s.h(); return;
    }
    s.in.aim = norm(to * (dist > 5e4 ? 1.5 : -.2) + s.botJink);
    s.in.throttle = dist > 5e4 ? .8 : .5;
}

std::unique_ptr<Ship> World::release(int id) {
    if (Ship* s = find(id)) recall(*s);
    std::unique_ptr<Ship> r; for (auto& s : ships) if (s->id == id) r = std::move(s);
    std::erase_if(ships, [](auto& s) { return !s; }); if (!r) return r;
    remove(id);                                                                  // its phantoms, and what the others knew of it
    r->tracks.clear(); r->locks.clear(); r->beams.clear(); r->in.target = r->in.part = -1; r->queued = 0; r->spinalReq = false; r->spool = 0; r->warpT = 0; r->window = 0; r->eating = -1; r->alias = r->id; r->xoPick = -1; r->phantomReq = false;
    return r;
}
Ship* World::adopt(std::unique_ptr<Ship> s) { ships.push_back(std::move(s)); return ships.back().get(); }

void World::step() {
    events.clear();
    tick++; bool hush = false; for (auto& s : ships) hush |= s->truce && s->team == 1;      // while they talk nobody opens fire by himself
    std::vector<std::pair<V3, Q4>> before;
    for (auto& s : ships) if (s->lame > 0) continue; else if (s->bot) { if (s->chief >= 0 && hush) follow(*s), s->in.weaponsFree = false; else if (!s->truce && !s->dummy) { think(*s); if (s->chief >= 0 && s->in.target >= 0) leash(*s); } } else if (s->xo && !hush) officer(*s);
    for (auto& s : ships) if (s->in.torpedo) { s->in.torpedo = false; fireTorpedoes(s->id); }      // inside the step, so that everyone hears of it
    spawnPhantoms();
    for (auto& s : ships) if (s->real()) jump(*s);
    for (auto& s : ships) before.push_back({s->pos, s->q});
    for (auto& s : ships) sense(*s);
    for (auto& s : ships) { if (!s->real()) continue; fly(*s); if (!s->alive) s->deadFor += DT; }
    ramming(before);
    for (auto& s : ships) if (s->real()) { gunnery(*s); systems(*s); defend(*s); }
    moveMissiles();
    moveCraft();
    moveSlugs(before);
}

uint64_t World::hash() const {
    uint64_t h = 1469598103934665603ull;
    auto mix = [&](double d) { uint64_t u; std::memcpy(&u, &d, 8); h = (h ^ u) * 1099511628211ull; };
    for (auto& s : ships) { for (int k = 0; k < 3; k++) { mix(s->pos[k]); mix(s->vel[k]); mix(s->w[k]); } mix(s->q.w); mix(s->energy); for (float f : s->hull.hp) mix(f); }
    for (auto& g : slugs) mix(g.pos.x);
    for (auto& m : missiles) mix(m.pos.y);
    for (auto& c : crafts) mix(c.pos.z);
    for (auto& s : ships) { mix(s->heat); mix(s->debt); }
    return h;
}
