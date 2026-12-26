// The jobs of a campaign as they look from a bridge: convoys, posts, pickets, mines, people to be carried.
#include "task.h"
#include <cstdio>
#include "voyage.h"
#include "war.h"

namespace {
V3 square(V3 n) { V3 a = cross(n, {0, 0, 1}); return len(a) > .05 ? norm(a) : norm(cross(n, {1, 0, 0})); }
double plume(const Ship& s) { return std::max(s.throttle, s.retro); }
double engine(const Ship& s) { return s.hull.efficiency(Mod::Engine); }
double about(const Ship& s) {                                                    // s to turn right round
    const Hull& h = s.hull; V3 cap; for (size_t k = 0; k < h.mods.size(); k++) if (h.d->modules[k].type == Mod::Rcs && h.mods[k].working()) { V3 r = h.d->modules[k].center - h.com; cap += V3{0, std::hypot(r.x, r.z), std::hypot(r.x, r.y)} * (s.spec().rcs_n * h.mods[k].eff); }
    double al = std::max(1e-5, .6 * std::min(cap.y / h.inertia.m[1][1], cap.z / h.inertia.m[2][2]) * std::min(1., s.spec().drift)), tip = std::sqrt(G0 / s.spec().tip); return M_PI * al < tip * tip ? 2 * std::sqrt(M_PI / al) : M_PI / tip + tip / al;
}
bool fired(const World& w, int id) { for (auto& e : w.events) if (e.from == id && (e.type == Event::Fire || e.type == Event::SpinalFire || e.type == Event::Launch || e.type == Event::Scramble) && e.to != -2) return true; return false; }
// a way out from the harbour that does not lead through a world
V3 outward(const StarSystem& S, V3 h, double L, Rng& r) {
    const Body* near = nullptr; double best = 1e30; for (auto& b : S.bodies) if (double d = (len(b.pos - h) - b.r) / b.r; d < best) best = d, near = &b;
    V3 up = near && best < 60 ? norm(h - near->pos) : norm(V3{r.gauss(), r.gauss(), .3 * r.gauss()});
    for (int k = 0; k < 24; k++) {
        V3 d = norm(up + r.gauss3() * (.25 + .05 * k)); bool ok = true;
        for (auto& b : S.bodies) { V3 a = b.pos - h; double u = std::clamp(dot(a, d), 0., L), q = len(a - d * u); ok &= q > std::min(b.r + b.stop * .8, len(a) * .98); }
        if (ok) return d;
    }
    return up;
}
}

bool Task::steer(Ship& s, V3 to, V3 vel, double most, double vmax) {
    double a = s.thrustMax() * s.push / s.hull.mass, k = std::min(a, most); V3 d = to - s.pos; double far = len(d);
    s.in.hold = true; s.in.manual = s.in.gun = s.in.match = s.in.brake = false; if (!s.alive || a <= 0) { s.in.throttle = 0; return false; }
    double turn = 2 + 1.1 * std::min(about(s), s.hull.efficiency(Mod::Coil) > .2 ? 60. : 1e9), c = .75 * k, v = std::min(vmax, c * (std::sqrt(turn * turn + 2 * far / c) - turn));      // as fast as it can still be stopped from, the time to turn round counted in
    V3 dv = vel + (far > 1 ? d * (v / far) : V3{}) - s.vel; double need = len(dv), calm = std::max(3., k * .15);
    if (need < calm) { s.in.throttle = 0; if (far > 3000) s.in.aim = norm(d); }
    else { s.in.aim = norm(dv); s.in.throttle = dot(s.bow(), s.in.aim) > .98 ? std::clamp(need / a, .01, k / a) : 0; }
    if (s.hull.efficiency(Mod::Coil) > .2) { double off = dot(s.bow(), norm(s.in.aim)); s.in.inertia = s.in.inertia ? off < .995 && s.debt < .6 && s.h() < .8 : off < .9 && s.debt < .2 && s.h() < .6; }      // the very big ones do not come round without it
    return far < 1500 + s.spec().radius && len(s.vel - vel) < 60;
}

int Task::pay() const { return twist == Dark ? broken ? 100 : 140 : twist == Rival ? theirs > done && kind != Mines ? 65 : 130 : twist == Lied ? 200 : 100; }
// How much comes against us: their strength as a share of ours, more of it where it is dangerous.
double Task::strength() const { return std::max(threat, .3) * (.55 + .1 * danger) + .7 * more; }
void Task::count(Voyage& v, int n) { if (n == done) return; done = n; if (kind != Patrol && !over) v.notes.push_back({"taskstep", done}); }

int Task::send(Voyage& v, int cls, V3 at, V3 face, V3 vel, int team, const char* name, bool awake) {
    if (!v.spawn) return -1;
    int id = v.spawn(cls, at, norm(face, {1, 0, 0}), team, name); Ship* s = v.w.find(id); if (!s) return -1;
    s->vel = vel; s->bot = awake; if (!awake) s->in.radar = s->in.weaponsFree = false; (team == 1 ? foes : friends).push_back(id); return id;
}
// Enemies fit for whoever we are: nobody sends cruisers after a patrol boat.
void Task::pack(Voyage& v, double share, V3 c, V3 vel, V3 way, double far) {
    struct H { int cls; double t; }; static const H MID[] = {{5, .35}, {11, .4}, {8, .7}, {12, .85}, {18, .95}, {0, 1}, {17, 1.3}, {20, 1.9}};
    V3 f = norm(way, dir), a = square(f), b = cross(f, a); double rest = strength() * share * (twist == Lied ? 2 : 1); int n = big ? std::clamp(int(std::lround((2 + danger * .6 + more) * share * (twist == Lied ? 2 : 1))), 1, 10) : 6;
    for (int i = 0; i < n && (big || !i || rest > .3); i++) {
        double g = r.uni() * 6.283, k = .2 + .4 * r.uni(), u = r.uni(); int cls = big ? i % 5 == 3 ? 8 : i % 3 == 1 ? 3 : 2 : 5;
        if (!big) { int m = 0; while (m + 1 < 8 && MID[m + 1].t <= rest * 1.1) m++; m = std::max(0, m - int(u * 3)); cls = MID[m].cls; rest -= MID[m].t; }      // the biggest that is left to spend, or a little less
        V3 at = c + norm(f + (a * std::cos(g) + b * std::sin(g)) * k) * (far * (cls == 3 ? 1.6 : .9 + .3 * r.uni())); send(v, cls, at, c - at, vel, 1, "");
    }
}
Ship* Task::nearest(Voyage& v, V3 at) const { Ship* best = nullptr; for (int c : v.crew) if (Ship* m = v.w.find(c); m && m->alive && (!best || len(m->pos - at) < len(best->pos - at))) best = m; return best; }

int Task::wreck(Voyage& v, int cls, V3 at, const char* name) {
    int id = send(v, cls, at, norm(r.gauss3()), {}, 2, name, false); Ship* s = v.w.find(id); if (!s) return id;
    size_t e = v.w.events.size(); for (int i = 0; i < 10; i++) v.w.rip(*s, 400); s->team = 0; v.w.crash(*s); v.w.events.resize(e, Event{}); return id;
}

// ------------------------------------------------------------------ setting up
Task::Task(Voyage& v, int what, int how, uint64_t seed) : kind(std::clamp(what, 1, int(Count) - 1)), twist(std::clamp(how, 0, int(Twists) - 1)) {
    r.s ^= (seed + 1) * 0x9E3779B97F4A7C15ull; if (!r.s) r.s = 1;
    danger = v.here().danger; threat = 0; for (int c : v.fleet()) if (Ship* s = v.w.find(c)) { big |= s->big(); threat = std::max(threat, s->spec().threat); more += s->spec().threat >= .6; s->dk.reset(); s->in.throttle = 0; }
    light = !big && threat < .6; more = std::max(0, more - 1); begin(v); show(v); v.notes.push_back({"taskgo", kind});
}
void Task::begin(Voyage& v) {
    Ship* me = nullptr; for (int c : v.crew) if (!me) me = v.w.find(c); if (!me) { limit = 1; return; }
    double a = me->thrustMax() / me->hull.mass, slow = std::min(about(*me), 150.), wide = 4e5 / (1 + slow / 120), L = kind == Courier ? std::clamp(a * 2.2e4, 4e5, 9e5) : kind == Wounded ? std::max(6e5, 1.9e6 / (1 + slow / 60)) : kind == Run ? std::clamp(a * 2.2e4, 4e5, 1.4e6) : LEG;
    int hb = -1; const auto& N = v.here().sites; for (size_t i = 0; i < N.size(); i++) if (len(N[i].pos - v.origin) < 1.6 * L && (hb < 0 || len(N[i].pos - v.origin) < len(N[hb].pos - v.origin))) hb = int(i);
    V3 home = hb >= 0 ? N[hb].pos : v.origin; dir = outward(v.here(), home, L * 1.2, r); side = norm(cross(dir, norm(r.gauss3())), square(dir)); goal = home;
    const bool trip = kind == Escort || kind == Run || kind == Wounded || kind == Mines || kind == Courier;
    if (trip && hb < 0) goal = v.origin + dir * L, dir = dir * -1;               // nobody lives here: a point agreed on
    else if (trip && len(home - v.origin) < .6 * L) v.origin = home + dir * L + (kind == Wounded || kind == Courier ? side * wide : V3{});      // the party goes out to where it begins
    else if (trip) dir = norm(v.origin - home);
    v.still = true; v.drift = {}; from = v.origin;
    V3 c = me->pos, u = me->vel, in = dir * -1; double R = me->spec().radius, room = 6000 + 2.5 * R; int two = twist == Lied ? 2 : 1, ship = big ? 22 : 7;
    switch (kind) {
    case Escort: {
        int n = big ? 4 : 3 + (danger > 2); need = (n + 1) / 2; limit = 720;
        for (int i = 0; i < n; i++) { double g = i * 6.283 / n; V3 at = c + in * (room + 4000) + (side * std::cos(g) + cross(dir, side) * std::sin(g)) * 3500.; Mark k; k.ship = send(v, ship, at, in, u, 2, "호송선", false); marks.push_back(k); }
        if (light) send(v, 8, c + side * room, in, u, 2, "길잡이");
        break; }
    case Raid: {
        int n = big ? 5 : 4 + (danger > 3); need = int(std::ceil(n * .6)); limit = 900; if (light) send(v, 8, c - side * room, side, u, 2, "길잡이"); drag = true; V3 mid = c + side * (big ? 5e4 : 4.5e4) + dir * 3e4; goal = from + mid + dir * 2.2e5;
        for (int i = 0; i < n; i++) { Mark k; V3 at = mid - dir * (i * 4500.) + cross(dir, side) * ((i % 2) * 3000.); k.ship = send(v, ship, at, dir, u + dir * 150, 1, "보급선", false); k.at = V3{0, 0, 0} - dir * (i * 4500.) + cross(dir, side) * ((i % 2) * 3000.); marks.push_back(k); }
        pack(v, .7, mid, u + dir * 150, c - mid, 1.4e4); break; }
    case Scout: {
        need = 3; limit = 900; V3 at = c + dir * 1.6e5;
        for (int i = 0; i < 3 * two; i++) { Mark k; V3 p = at + (i < 3 ? V3{} : side * -1.3e5); k.ship = send(v, light ? 8 : big ? 2 : 0, p, norm(r.gauss3()), {}, 1, "초소", false); k.at = from + p; k.out = i >= 3; marks.push_back(k); if (i == 2) at = c + dir * 1.6e5; else at += norm(dir * .4 + side * (i % 2 ? -1. : 1.) + r.gauss3() * .3) * 1.7e5; }
        break; }
    case Run: {
        need = 1; limit = std::min(900., 720 + 2 * slow); drag = true; int n = (light ? 4 : 5) * two; V3 mid = (goal - from) * .55, up = cross(dir, side);
        for (int i = 0; i < n; i++) { Mark k; int row = i / (n / two); double x = (i % (n / two) - (n / two - 1) / 2.) * 1.3e5 + r.gauss() * 6e3; V3 p = mid + side * x + up * (r.gauss() * 1.5e4) + dir * (row * -.22 * len(goal - from)); k.ship = send(v, light ? 5 : big ? 2 : i % 2 ? 12 : 0, p, dir, {}, 1, "봉쇄선", false); k.at = from + p; marks.push_back(k); }
        break; }
    case Capture: {
        need = 1; limit = 660; drag = true; V3 at = c + dir * ((big ? 5e5 : 2.6e5) + std::min(a, 200.) * 2000); Mark k; k.ship = send(v, big ? 25 : light ? 11 : danger > 3 ? 17 : 18, at, dir, u, 1, "수배된 배", false); if (Ship* s = v.w.find(k.ship)) s->wanted = true; marks.push_back(k);      // she runs until somebody is close
        if (danger > 2 || twist == Lied || big) pack(v, .35, at, u, dir, 1.2e4);
        break; }
    case Wounded: {
        done = PEOPLE; need = 7; limit = std::min(870., 640 - 15 * danger + 2 * slow); V3 p = home + dir * L - from; if (hb < 0) p = side * wide; Mark k; k.ship = wreck(v, light ? 7 : 0, p, "멈춘 배"); k.at = from + p; marks.push_back(k);
        break; }
    case Courier: {
        need = 1; limit = std::min(900., 720 + 2 * slow); V3 p = hb < 0 ? side * wide : home + dir * L - from; Mark k; k.ship = send(v, 27, p, norm(r.gauss3()), {}, 2, "맡긴 배", false); k.at = from + p; marks.push_back(k); break; }      // somebody hands it over out there
    case Survey: case Salvage: case Rescue: {
        need = 3; int n = kind == Rescue ? 4 : twist == Rival ? 5 : 3; limit = std::min(900., kind == Rescue ? 540 + 5 * slow : 740 + 2 * slow); V3 at = c;
        static const char* N[] = {"", "부서진 화물선", "구명정"};
        for (int i = 0; i < n; i++) { V3 way = norm(dir * .7 + side * (i % 2 ? -.8 : .8) + r.gauss3() * .35); at += way * ((kind == Rescue ? 2.8e5 : 3.6e5) * std::min(1., 1.35 / (1 + slow / 45)) * (.8 + .4 * r.uni())); Mark k; if (kind != Survey) k.ship = wreck(v, kind == Salvage ? 7 : 27, at, N[kind - Survey]); k.at = from + at; k.eye = kind == Rescue ? limit * (.6 + .13 * i) : 0; marks.push_back(k); }
        break; }
    case Mines: {
        int n = 40 * two; need = 25 * two; limit = 690 + (two > 1 ? 240 : 0); double pd = 0; for (int s : v.fleet()) if (Ship* m = v.w.find(s)) for (auto& q : m->hull.d->modules) if (q.type == Mod::Pd) pd += m->spec().pd_dps;
        for (int i = 0; i < n; i++) {
            double g = r.uni() * 6.283, q = 1.6e4 * std::sqrt(r.uni()); Missile m; m.id = 2000000000u + uint32_t(r.next() % 1000000) * 100 + uint32_t(i); m.owner = m.target = -1; m.pos = c + in * (2e4 + R + 1.05e5 * (i + r.uni()) / n) + (side * std::cos(g) + cross(dir, side) * std::sin(g)) * q; m.vel = {}; m.dv = 0;
            m.hp = std::clamp(pd * 2.6, 250., 9000.); m.dmg = (big ? 30000 : light ? 700 : 1500) * (two > 1 ? 1.3 : 1); m.torp = big; v.w.missiles.push_back(m); field.push_back(m.id);
        }
        break; }
    case Skirmish: limit = 540; drag = true; if (light) send(v, 8, c - side * room, dir, u, 2, "길잡이"); pack(v, .6, c, u, dir, 8e4); need = int(foes.size()) + 1; break;
    case Patrol: need = 240; limit = 540; drag = true; goal = from + c; if (int n = big ? 2 : 1; n > 0) for (int i = 0; i < n; i++) send(v, big ? 2 : light ? 8 : 0, c + side * ((i ? -1 : 1) * room), dir, u, 2, "순찰 동료"); break;
    default: break;
    }
    if (twist == Rival) {
        const bool racer = kind == Scout || kind == Run || kind >= Courier || kind == Wounded || kind == Mines; rival = send(v, big && !racer ? 20 : light ? 11 : 18, c - side * (room * 1.6), dir, u, 2, "경쟁자", !racer);
    }
}

// ------------------------------------------------------------------ the parts
bool Task::noticed(const Ship& p, const Ship& m) const {
    double k = std::clamp(std::sqrt(m.spec().sig), .7, 1.4), far = m.in.jam ? 4e5 : m.in.radar ? 3e5 : plume(m) > .15 ? 1.2e5 * k : 3.5e4 * k; return m.alive && !m.busy && len(m.pos - p.pos) < far + m.spec().radius;
}
void Task::wake(Voyage& v, Mark& k) { if (Ship* s = v.w.find(k.ship); s && s->alive && !s->bot && s->team == 1) s->bot = true, s->in.radar = s->in.weaponsFree = true; }
void Task::convoy(Voyage& v) {                                                   // freighters keep on whatever happens
    int in = 0, lost = 0, going = 0, stopped = 0; double most = 0; V3 way = kind == Escort ? dir * -1 : dir;
    for (size_t i = 0; i < marks.size(); i++) {
        Mark& k = marks[i]; if (k.in) { in++; continue; } if (k.out) { lost++; stopped += k.held > 0; continue; }
        Ship* s = v.w.find(k.ship); const bool gone = !s || !s->alive;
        if (kind == Raid && !gone && (engine(*s) < .4 || s->hull.left() < .75 || s->stuns > 0)) {      // cannot get away any more, and says so
            k.out = true; bool ours = rival < 0; Ship* o = v.w.find(rival); if (!ours) ours = !o || !o->alive || !nearest(v, s->pos) || o->in.target != k.ship || len(nearest(v, s->pos)->pos - s->pos) < len(o->pos - s->pos); k.held = ours ? 1 : 0; theirs += !ours; s->team = 2; s->truce = true; s->in = Input{}; s->in.aim = s->bow(); lost++; stopped += ours; continue;
        }
        if (gone) { k.out = true; if (kind == Raid) { bool ours = !(rival >= 0 && std::any_of(v.w.events.begin(), v.w.events.end(), [&](auto& e) { return e.type == Event::Killed && e.to == k.ship && e.from == rival; })); k.held = ours; theirs += !ours; stopped += ours; } lost++; continue; }
        if (kind == Escort && engine(*s) < .1) { k.out = true; lost++; continue; }
        going++; double a = s->thrustMax() / s->hull.mass, want = 6 * std::min(1., engine(*s) * 1.4); s->push = a > 0 && kind == Escort ? want / a : a > 0 ? std::min(1., 4 / a) : 1;
        V3 to = goal - v.origin + (kind == Escort ? norm(s->pos - (goal - v.origin)) * 3000. : k.at); double far = dot(goal - v.origin - s->pos, way); most = std::max(most, 1 - far / LEG);
        steer(*s, to + way * (kind == Raid ? 5e4 : 0), {}, 50, kind == Escort ? 420 : 270);
        s->in.radar = true; s->in.weaponsFree = kind == Raid || light; double d = 6e4; s->in.target = -1; for (auto& o : v.w.ships) if (o->alive && !o->truce && o->team && o->team != s->team && len(o->pos - s->pos) < d) d = len(o->pos - s->pos), s->in.target = o->id;      // their own two guns
        if (kind == Escort ? len(to - s->pos) < 8000 : far < 0) {
            k.in = true; in++; going--; s->in = Input{}; s->in.aim = s->bow(); s->in.brake = true; s->push = 1;
            if (kind == Raid) { int id = k.ship; v.notes.push_back({"fled", id}); v.w.remove(id); }
        }
    }
    int n = int(marks.size());
    if (kind == Escort) {
        count(v, in); if (most > .12 + .4 * phase && phase < 2) { V3 c, u; int m = 0; for (auto& k : marks) if (Ship* s = v.w.find(k.ship); s && !k.out && !k.in) c += s->pos, u += s->vel, m++; if (m) { phase++; pack(v, (phase == 1 ? 1.4 : 1.8) + (light ? 0 : .2), c * (1. / m), u * (1. / m), side * (phase == 1 ? 1. : -1.) + way * .5, 6.5e4); v.notes.push_back({"wave", 2 - phase}); } }
        if (n - lost < need) end(v, false, Sunk); else if (!going) end(v, in >= need, Sunk);
    } else { count(v, stopped); if (stopped >= need) end(v, true, Fine); else if (stopped + going < need) end(v, false, theirs ? Beaten : Gone); }
}
void Task::watchers(Voyage& v) {                                                 // posts that look out: what burns or shines is seen from afar, what drifts by cold only from near
    bool shot = false; for (int c : v.fleet()) shot |= fired(v.w, c); bool watched = false; int have = 0;
    for (auto& k : marks) {
        Ship* s = v.w.find(k.ship); if (!s || !s->alive || s->team != 1) { if (!k.out) k.out = true, k.in = true; have += k.in; continue; }
        have += k.in; if (s->bot) continue;
        s->vel = {}; s->pos = k.at - v.origin; Ship* m = nullptr; for (int c : v.fleet()) if (Ship* q = v.w.find(c); q && noticed(*s, *q) && (!m || len(q->pos - s->pos) < len(m->pos - s->pos))) m = q;
        k.eye = std::clamp(k.eye + (m ? DT : -DT * .4), 0., 12.); s->in.target = m ? m->id : -1; s->in.radar = k.eye > 4; s->in.weaponsFree = false; if (m) s->in.aim = norm(m->pos - s->pos);
        if (kind == Run && k.eye > 6) { alarm = true; int left = light ? 1 : 2; std::vector<std::pair<double, Mark*>> L; for (auto& q : marks) if (Ship* o = v.w.find(q.ship); o && m) L.push_back({len(o->pos - m->pos), &q}); std::sort(L.begin(), L.end(), [](auto& a, auto& b) { return a.first < b.first; }); for (auto& [d, q] : L) if (left-- > 0) wake(v, *q); return; }
        if (kind == Scout) {
            for (int c : v.fleet()) if (auto t = s->tracks.find(c); t != s->tracks.end() && t->second.level >= 3 && k.eye > 0) watched = true;
            if (!k.out) for (int c : v.fleet()) if (Ship* q = v.w.find(c)) if (auto t = q->tracks.find(k.ship); q->alive && t != q->tracks.end() && t->second.level >= 3 && len(q->pos - s->pos) < WATCH + q->spec().radius) { if ((k.held += DT) >= 10) { k.out = k.in = true; have++; } break; }
        }
    }
    if (shot && !alarm) { alarm = true; for (auto& k : marks) if (Ship* s = v.w.find(k.ship), *m = s ? nearest(v, s->pos) : nullptr; s && m && len(m->pos - s->pos) < 1.8e5) wake(v, k); if (kind == Scout) if (Ship* m = nearest(v, {})) { v.notes.push_back({"wave", 0}); pack(v, .9, m->pos, m->vel, r.gauss3(), 9e4); } }
    if (kind != Scout) return;
    if (watched && !alarm && (seen += DT) > SPOTTED) { count(v, std::min(have, 3)); return end(v, false, Seen); }
    count(v, std::min(have, 3)); if (done >= 3) end(v, true, Fine);
}
void Task::gather(Voyage& v) {                                                   // from place to place: what is to be measured, picked up or saved
    const double near = kind == Survey ? 1.2e4 : 7000, hold = kind == Survey ? 25 : kind == Salvage ? 18 : 6; double far = 1e18; int open = 0; pointed = false; mark = -1;
    for (auto& k : marks) {
        if (k.out) continue;
        V3 at = k.at - v.origin; Ship* o = v.w.find(k.ship); if (o) o->pos = at, o->vel = {};
        if (kind == Rescue && t > k.eye) { k.out = true; v.notes.push_back({"taskstep", done}); continue; }      // their air
        open++; bool by = false; for (int c : v.crew) if (Ship* s = v.w.find(c); s && s->alive && !s->busy) {
            double d = len(s->pos - at); if (d < far) { far = d; point = at; pointed = true; mark = o ? o->alias : -1; }
            by |= d < near + s->spec().radius + (o ? o->spec().radius : 0) && (kind == Survey || len(s->vel) < 120) && (kind != Survey || s->in.radar || twist == Dark);      // a survey is done with the radar, unless it must not be
        }
        k.held = by ? k.held + DT : kind == Survey ? k.held : 0; if (k.held < hold) continue;
        k.out = k.in = true; open--; count(v, done + 1);
        if (done == 2 && !phase && (kind == Salvage || danger > 2 || twist == Lied)) if (Ship* m = nearest(v, at)) { phase = 1; if (light) send(v, 8, m->pos + side * 7000., dir, m->vel, 2, "길잡이"); pack(v, .5, m->pos, m->vel, r.gauss3(), 1.1e5); v.notes.push_back({"wave", 0}); }
    }
    if (done >= need) end(v, true, Fine); else if (done + open < need) end(v, false, theirs ? Beaten : Sunk);
}
void Task::sweep(Voyage& v) {
    auto& M = v.w.missiles; auto at = [&](uint32_t id) { return std::find_if(M.begin(), M.end(), [&](auto& m) { return m.id == id; }); };
    for (int c : v.fleet()) if (Ship* s = v.w.find(c); s && s->alive && !s->busy && !s->hot && s->blackout <= 0 && s->in.weaponsFree && !v.foes(1e5)) for (auto& u : s->turrets) {      // nobody to shoot at: the turrets clear the way
        if (!s->hull.mods[u.module].working() || u.charge < s->spec().tur_j * .999 || s->ammo <= 0) continue;
        const ModuleDef& d = s->hull.d->modules[u.module]; Missile* best = nullptr; double far = 9000 + s->spec().radius;
        for (uint32_t id : field) if (auto m = at(id); m != M.end() && m->hp > 0) { V3 q = unrot(s->q, m->pos - s->pos) - d.center; double l = len(q); if (l < far && dot(q, d.normal) > 0) far = l, best = &*m; }
        if (!best) continue;
        u.charge = 0; s->ammo--; best->hp -= best->hp > 1000 ? 1500 : 400; v.w.events.push_back({Event::Fire, v.w.tick, s->id, -1, u.module, 0, s->pos + rot(s->q, d.center + d.normal * s->spec().pivot), norm(best->pos - s->pos), int(s->spec().slug_kind), {}});
        if (best->hp <= 0) v.w.events.push_back({Event::Intercept, v.w.tick, s->id, -1, u.module, 0, best->pos, best->vel, 2, {}});
    }
    double far = 1e18; pointed = false; int gone = 0;
    std::erase_if(field, [&](uint32_t id) {
        auto m = at(id); if (m == M.end() || m->hp <= 0) { gone++; return true; }
        if (m->target < 0 && m->dv <= 0) {
            m->age = 1; { Ship* s = nearest(v, m->pos); m->vel = s && len(s->pos - m->pos) < 3e4 ? norm(s->pos - m->pos) : V3{}; }
            for (auto& q : v.w.ships) if (q->alive && q->real() && q->id != rival && len(q->pos - m->pos) < (twist == Dark && q->in.radar ? 5000 : MINE) + q->spec().radius * .8) { m->target = q->id; m->dv = 3000; m->vel = norm(q->pos - m->pos) * 200; m->hp *= .5; m->off = {}; break; }      // it lets go and comes for the ship
        } else if (m->age > 14) { m->hp = 0; gone++; return true; }              // flown away from: burnt out
        if (Ship* s = nearest(v, m->pos)) if (double d = len(s->pos - m->pos); m->target < 0 && d < far) far = d, point = m->pos, pointed = true;
        return false;
    });
    if (rival >= 0) if (Ship* s = v.w.find(rival); s && s->alive && !field.empty()) {
        auto m = M.end(); double d = 1e18; for (uint32_t id : field) if (auto q = at(id); q != M.end() && q->target < 0 && len(q->pos - s->pos) < d) d = len(q->pos - s->pos), m = q;
        if (m != M.end()) { steer(*s, m->pos + side * 4000., {}, 60, 900); if (d < 9000 && (rivalT += DT) > 11) { rivalT = 0; theirs++; v.w.events.push_back({Event::Intercept, v.w.tick, rival, -1, -1, 0, m->pos, m->vel, 2, {}}); uint32_t id = m->id; m->hp = 0; std::erase(field, id); } }
    }
    count(v, done + gone); if (done >= need) end(v, true, Fine); else if (done + int(field.size()) < need) end(v, false, theirs ? Beaten : Late);
}
void Task::race(Voyage& v) {                                                     // the other one, where it is a matter of who comes first
    Ship* s = v.w.find(rival); if (!s || !s->alive || s->bot || kind == Mines) return;
    double a = s->thrustMax() / s->hull.mass; s->push = a > 0 ? std::max(1., 200 / a) : 1;
    if (kind == Run) { if (steer(*s, goal - v.origin, {}, 60, len(goal - from) / 420) || len(goal - v.origin - s->pos) < ARRIVED) end(v, false, Beaten); }
    else if (kind == Survey || kind == Salvage || kind == Rescue) { for (size_t i = marks.size(); i-- > 0;) if (Mark& k = marks[i]; !k.out) { V3 at = k.at - v.origin; if (steer(*s, at + side * 1500., {}, 60, 3000) || len(at - s->pos) < 6000) if ((rivalT += DT) > 110) rivalT = 0, k.out = true, theirs++; return; } }      // from the far end
    else if (kind == Wounded || kind == Courier) { if (phase) { s->in.throttle = 0; return; } if (Ship* o = v.w.find(marks[0].ship); o && steer(*s, o->pos + side * (o->spec().radius + 900.), {}, 100, len(marks[0].at - from) / (limit * .42)) && (rivalT += DT) > 45) end(v, false, Beaten); }
    else if (kind == Scout) { if (theirs < 3) { if (len(marks[theirs].at - v.origin - s->pos) < 6.5e4) { if ((rivalT += DT) > 110) rivalT = 0, theirs++; } steer(*s, marks[theirs < 3 ? theirs : 2].at - v.origin + dir * -5e4, {}, 60, 1500); } else end(v, false, Beaten); }
}

// ------------------------------------------------------------------ step by step
void Task::end(Voyage& v, bool won, int because) {
    if (over) return;
    over = won ? 2 : 1; why = won ? int(Fine) : because; drag = false; after = 0; v.notes.push_back({won ? "taskwon" : "tasklost", won ? pay() : why});
    for (int f : foes) if (Ship* s = v.w.find(f); s && s->alive && s->team == 1) { s->bot = true; s->wanted = false; s->busy = true; if (std::none_of(v.fleeing.begin(), v.fleeing.end(), [&](auto& q) { return q.first == f; })) v.fleeing.push_back({f, 0}); }      // the others break off
    for (int f : friends) if (Ship* s = v.w.find(f); s && !s->bot) s->in.throttle = 0;
    std::erase_if(v.w.missiles, [&](auto& m) { return std::find(field.begin(), field.end(), m.id) != field.end(); }); field.clear();
    if (won && (kind == Run || kind == Wounded || kind == Escort || kind == Courier) && !v.foes(1e6) && v.w.slugs.empty() && v.w.missiles.empty() && v.w.crafts.empty() && v.mode == Voyage::Free) if (Ship* m = nearest(v, goal - v.origin); m && len(m->pos) > 5e4) v.centre(m->pos);      // the place moves with us, so that the harbour is in reach
}
void Task::leave(Voyage& v) { if (!over) end(v, false, Left); }
void Task::show(Voyage& v) {
    mark = -1; if (kind == Mines || kind >= Survey) { if (over) pointed = false, mark = -1; return; }
    pointed = false; auto on = [&](int id) { if (Ship* s = v.w.find(id)) mark = s->alias; }; Ship* me = nearest(v, {});
    if (kind == Escort || kind == Run || ((kind == Wounded || kind == Courier) && phase)) point = goal - v.origin, pointed = true;
    else if (kind == Wounded || kind == Courier) { point = marks.empty() ? V3{} : marks[0].at - v.origin; pointed = true; if (!marks.empty()) on(marks[0].ship); }
    else if (kind == Patrol) point = goal - v.origin, pointed = true;
    if (kind == Raid || kind == Scout || kind == Capture) { double d = 1e18; int id = -1; for (auto& k : marks) if (Ship* s = v.w.find(k.ship); s && s->alive && !k.out && me && len(s->pos - me->pos) < d) d = len(s->pos - me->pos), id = k.ship; on(id); if (Ship* s = v.w.find(id); s && kind == Scout) point = s->pos, pointed = true; }
}
std::string Task::line() const {
    char b[256]; int n = snprintf(b, sizeof b, ",\"tsk\":{\"k\":%d,\"c\":%d,\"n\":[%d,%d],\"t\":%.0f,\"m\":%d,\"p\":", kind, known(), done, need, over ? -1. : left(), mark); std::string s(b, size_t(std::clamp(n, 0, 255)));
    if (pointed) { snprintf(b, sizeof b, "[%.0f,%.0f,%.0f]}", point.x, point.y, point.z); return s + b; } return s + "null}";
}
void Task::step(Voyage& v) {
    if (over) {                                                                  // whoever came along for this goes home
        if ((after += DT) > 25 && !friends.empty()) { for (int f : friends) if (std::find(v.crew.begin(), v.crew.end(), f) == v.crew.end()) v.w.remove(f); friends.clear(); }
        return;
    }
    if (v.mode == Voyage::Cruise || v.mode == Voyage::Jump) return leave(v);
    v.still = true; t += DT; bool any = false; for (int c : v.crew) if (Ship* s = v.w.find(c)) any |= s->alive;
    if (!any) return end(v, false, Dead);
    if (twist == Dark && !broken) {                                              // somebody hears it
        bool on = false; for (int c : v.fleet()) if (Ship* s = v.w.find(c)) on |= s->alive && s->in.radar;
        if (on && (radar += DT) > 10) { broken = true; if (Ship* m = nearest(v, {})) { v.notes.push_back({"wave", 0}); pack(v, .9, m->pos, m->vel, r.gauss3(), 9e4); } }
    }
    if (kind == Escort || kind == Raid) convoy(v);
    if (over) return;
    if (kind == Scout || kind == Run) watchers(v);
    if (over) return;
    if (rival >= 0) race(v);
    if (over) return;
    if (kind == Mines) sweep(v); else if (kind >= Survey) gather(v);
    else if (kind == Run) { for (int c : v.crew) if (Ship* s = v.w.find(c); s && s->alive && len(s->pos - (goal - v.origin)) < ARRIVED + s->spec().radius && len(s->vel) < 1500) { count(v, 1); return end(v, true, Fine); } }
    else if (kind == Capture) {
        Ship* s = marks.empty() ? nullptr : v.w.find(marks[0].ship); if (!s || !s->alive) return end(v, false, Sunk);
        const Hull& H = s->hull; bool lame = H.left() < .82 || engine(*s) < .6 || H.efficiency(Mod::Turret) < .5 || H.efficiency(Mod::Core) < .7 || s->stuns > 0;      // as the one that is worth more whole
        marks[0].held = lame ? marks[0].held + DT : 0;
        if (marks[0].held > 2.5) { s->wanted = false; s->truce = true; s->team = 2; s->in = Input{}; s->in.aim = s->bow(); v.given.push_back({s->id, 0}); marks[0].out = true; count(v, 1); return end(v, true, Fine); }
        else if (!s->bot) {
            Ship* m = nearest(v, s->pos); if (!m) return; if (len(m->pos - s->pos) < 5e4 + m->spec().radius || H.left() < .97) s->bot = true; else { double a = s->thrustMax() / s->hull.mass; s->push = a > 0 ? std::min(1., 6 / a) : 1; steer(*s, s->pos + dir * 1e6, {}, 50, 600); }
            if (s->bot) s->push = 1;
        }
    } else if (kind == Wounded || kind == Courier) {
        Ship* o = marks.empty() ? nullptr : v.w.find(marks[0].ship); if (o) o->pos = marks[0].at - v.origin, o->vel = {};
        if (!phase) {
            bool by = false; for (int c : v.crew) if (Ship* s = v.w.find(c); s && s->alive && o) by |= len(s->pos - o->pos) < 8000 + s->spec().radius + o->spec().radius && len(s->vel) < 80;
            marks[0].held = by ? marks[0].held + DT : 0; if (marks[0].held > 15) { phase = 1; v.notes.push_back({"taskstep", done}); if (Ship* m = kind == Courier ? nearest(v, o ? o->pos : V3{}) : nullptr) pack(v, .55, m->pos, m->vel, marks[0].at - goal + r.gauss3() * 1e5, 1.3e5), v.notes.push_back({"wave", 0}); }      // somebody else had heard of it
        } else {
            for (int c : v.crew) if (Ship* s = v.w.find(c); s && s->alive) {
                if (len(s->acc) > (twist == Lied ? 9 : GENTLE) * G0 && s->id == nearest(v, goal - v.origin)->id) harsh += DT;
                if (len(s->pos - (goal - v.origin)) < ARRIVED + s->spec().radius && len(s->vel) < 1500) { if (kind == Courier) count(v, 1); return end(v, true, Fine); }
            }
            if (kind == Wounded) count(v, PEOPLE - std::max(0, int(harsh - 3 + 1)));
            if (kind == Wounded && done < need) return end(v, false, Hurt);
        }
    } else if (kind == Skirmish) {
        int left = 0; for (int f : foes) if (Ship* s = v.w.find(f)) left += s->alive && s->team == 1;
        if (rival >= 0) if (Ship* s = v.w.find(rival)) theirs = s->kills;
        if (!phase && t > (left ? 130 : 20)) { if (Ship* m = nearest(v, {})) { phase = 1; pack(v, .5, m->pos, m->vel, r.gauss3(), 7e4); need = int(foes.size()); v.notes.push_back({"wave", 0}); return; } }      // they had friends close by
        count(v, std::max(0, int(foes.size()) - left)); if (!left && phase) return end(v, true, Fine);
    } else if (kind == Patrol) {
        done = std::min(need, int(t)); double R = big ? 3e5 : 1.3e5; V3 c = goal - v.origin; bool ours = false, near = false; 
        for (int s : v.crew) if (Ship* m = v.w.find(s)) ours |= m->alive && len(m->pos - c) < R;
        for (int f : foes) if (Ship* s = v.w.find(f); s && s->alive && s->team == 1) near |= len(s->pos - c) < R;
        if (phase < 2 && t > 8 + phase * 110) { if (Ship* m = nearest(v, c)) { phase++; pack(v, phase == 1 ? .8 : 1, c, {}, r.gauss3() + (c - m->pos) * 1e-5, 7e4); v.notes.push_back({"wave", 2 - phase}); near = true; } }
        aside = ours ? std::max(0., aside - DT) : aside + DT; if (aside > 40) return end(v, false, Gone);
        if (t >= need && phase == 2 && !near) return end(v, true, Fine);
    }
    if (over) return;
    if (t > limit) return end(v, false, Late);
    show(v);
}

// ------------------------------------------------------------------ which job it is
// The texts of godot/war_text.gd follow this table: campaign, number of the operation; tests/test_task.cpp compares them. Eight in a campaign, ten in the last; the rest is spare.
int taskOf(int campaign, int op, int* twist) {
    using T = Task; static const uint8_t K[6][10] = {
        {T::Survey, T::Rescue, T::Salvage, T::Courier, T::Skirmish, T::Scout, T::Escort, T::Run, T::Escort, T::Raid},
        {T::Escort, T::Raid, T::Courier, T::Salvage, T::Scout, T::Wounded, T::Run, T::Skirmish, T::Raid, T::Capture},
        {T::Survey, T::Salvage, T::Scout, T::Courier, T::Rescue, T::Skirmish, T::Run, T::Capture, T::Scout, T::Raid},
        {T::Survey, T::Courier, T::Run, T::Wounded, T::Scout, T::Raid, T::Rescue, T::Salvage, T::Run, T::Escort},
        {T::Survey, T::Scout, T::Salvage, T::Courier, T::Escort, T::Capture, T::Rescue, T::Raid, T::Scout, T::Capture},
        {T::Courier, T::Rescue, T::Survey, T::Skirmish, T::Escort, T::Scout, T::Raid, T::Capture, T::Run, T::Wounded}};
    static const uint8_t C[6][10] = {{0, 0, 2, 0, 0, 0, 0, 0, 0, 0}, {0, 0, 0, 2, 0, 0, 1, 3, 0, 0}, {1, 0, 1, 0, 0, 0, 1, 0, 0, 0}, {0, 0, 0, 2, 0, 0, 0, 3, 0, 0}, {0, 1, 2, 0, 0, 0, 0, 3, 0, 0}, {0, 0, 2, 0, 3, 1, 0, 2, 0, 0}};
    campaign = std::clamp(campaign, 0, 5); op = std::clamp(op, 0, 9); if (twist) *twist = C[campaign][op]; return K[campaign][op];
}
std::unique_ptr<Task> taskFor(const War& W, int act, int op, Voyage& v, int ship) {
    const uint64_t seed = v.w.rng.next(); int twist = Task::Plain, kind = Task::Skirmish;
    if (auto it = std::find(v.crew.begin(), v.crew.end(), ship); it != v.crew.end()) std::iter_swap(v.crew.begin(), it);      // it begins round the one whose war it is
    if (act == War::Op && op != 99 && W.no >= 0) kind = taskOf(W.no, op, &twist);
    else if (op != 99) { static const int K[4] = {Task::Skirmish, Task::Patrol, Task::Skirmish, Task::Mines}; kind = K[(W.turn + W.no) & 3]; if (W.no > 0 && W.turn % 5 == 4) twist = Task::Dark + int(seed % 3); }
    return std::make_unique<Task>(v, kind, twist, seed);
}
