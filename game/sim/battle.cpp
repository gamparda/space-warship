// Fleet battles: who stands where, whom they go for, and when a side has had enough.
#include "battle.h"

#include <cstdlib>
namespace {
constexpr double KR = 1.7, KW = 100, KF = .38, KT = 150;                       // how far off they fight, times the reach of the guns; a squad's round of going in and out, s; the part of it spent at the enemy; s until the lines meet
constexpr double KG = 900, KM = .62, KL = 840;                                  // s before anybody gives up; what a lost ship costs in morale; from then on they stay in longer and longer
constexpr double EDGE = 1.1e5, LONGEST = 1500, LEAVE = 40, PATIENCE = 20;
const int ROLE[30] = {0, 0, 1, 2, 2, 1, 0, 0, 0, 0, 1, 1, 0, 1, 2, 1, 2, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0};       // hulls as the client counts them: 0 line 1 fast 2 far
const bool HEAVY[30] = {0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1};
V3 flat(V3 v, V3 n) { return v - n * dot(v, n); }
}

double Battle::weight(const Ship& s) { const Spec& S = s.spec(); return S.radius > 4000 ? 6 : S.role == 3 ? 2 : S.role == 2 ? 1.4 : std::max(.2, S.threat); }
Squad* Battle::get(int id) { return id >= 0 && id < int(squads.size()) ? &squads[id] : nullptr; }

void Battle::muster(Plan& p) {
    static const int LINE[] = {8, 12, 0, 14, 10, 17, 8, 19, 12, 16, 8, 18, 14, 12, 10}, BIG[] = {25, 20, 28, 24, 29, 26};
    for (int t : {1, 2}) {
        int n = std::clamp(int(std::lround(20 * p.size)), 4, 20), late = n / 5, big = std::min(p.heavy, n - late); auto& L = p.line[t]; auto& R = p.reserve[t]; L.clear(); R.clear();
        for (int k = 0; k < n - late; k++) L.push_back(k < big ? BIG[k % 6] : LINE[(k - big) % 15]);
        for (int k = 0; k < late; k++) R.push_back(LINE[(k + 4) % 15]);
    }
}

void Battle::bring(World& w, int team, const std::vector<int>& hulls, bool reserve) {
    std::vector<int> by[3]; for (int c : hulls) by[c >= 0 && c < 30 ? ROLE[c] : 0].push_back(c);
    for (auto& v : by) std::stable_sort(v.begin(), v.end(), [](int a, int b) { return HEAVY[a] > HEAVY[b]; });
    std::vector<std::pair<int, std::vector<int>>> G;
    for (int r = 0; r < 3; r++) { int n = int(by[r].size()); if (!n) continue; int g = std::max(1, int(std::lround(n / 4.5))); size_t first = G.size(); for (int k = 0; k < g; k++) G.push_back({r, {}}); for (int k = 0; k < n; k++) G[first + k % g].second.push_back(by[r][k]); }
    for (size_t k = 0; k < G.size() && G.size() > 1;) if (G[k].second.size() < 3) { size_t j = k ? 0 : 1; for (int c : G[k].second) G[j].second.push_back(c); G.erase(G.begin() + k); k = 0; } else k++;      // two ships are no squad
    double x = team == 2 ? -1 : 1, beat = rng.uni(); static const char* N[] = {"전열", "기동대", "포격대"};
    for (size_t k = 0; k < G.size(); k++) {
        Squad q{}; q.id = int(squads.size()); q.team = team; q.role = G[k].first; q.reserve = reserve; q.beat = beat + k * .618; q.side = (k + team) % 2 ? 1 : -1; q.name = reserve ? "예비대" : std::string(N[q.role]) + " " + std::to_string(k + 1);
        double y = (double(k) - (G.size() - 1) / 2.) * 2.6e4 + rng.gauss() * 4e3, z = rng.gauss() * 6e3; if (reserve) y += (where[team] == 2 ? 6e4 : 0) * q.side;
        q.at = centre + V3{x * (EDGE - (reserve ? 0 : 2e4)), y, z}; int i = 0;
        for (int c : G[k].second) {
            double a = i * 2.4; V3 at = q.at + V3{0, std::cos(a), std::sin(a)} * (i ? 1800 * std::sqrt(double(i)) + 1200 : 0); i++;
            int id = spawn(c, at, {-x, 0, 0}, team, ""); Ship* s = w.find(id); if (!s) continue; s->squad = q.id; s->sOrder = Squad::Hold; s->sAt = at; if (reserve) s->vel = {-x * 500, 0, 0};
            double u = weight(*s); q.ships.push_back(id); q.full += u; if (!reserve) total[team] += u; all.push_back({id, team, q.id, u});
            if (!reserve && c != 3 && c != 4) { Ship* f = w.find(flag[team]); if (!f || u > weight(*f)) flag[team] = id; }
        }
        q.was = int(q.ships.size()); q.force = q.full; q.mid = q.at; if (q.was) squads.push_back(q);
    }
}

void Battle::open(World& w, const Plan& p, V3 c, const Spawn& f) {
    *this = {}; plan = p; centre = station = c; spawn = f; rng.s ^= p.seed * 0x9E3779B97F4A7C15ull; if (!rng.s) rng.s = 1; for (int k = 0; k < 8; k++) rng.next();
    for (int t : {2, 1}) { bring(w, t, p.line[t], false); for (int h : p.reserve[t]) total[t] += h >= 0 && h < 30 && HEAVY[h] ? 2 : .9; come[t] = 480 + rng.uni() * 360; }
    double x = p.ward == 2 ? -1 : 1;
    if (p.rule == 1) {                                                           // across the field, behind their own line
        Squad q{}; q.id = int(squads.size()); q.team = p.ward; q.name = "수송대"; q.convoy = q.hand = true; q.at = c + V3{x * 5e4, -1.3e5, 0};
        for (int k = 0; k < 4; k++) { V3 at = q.at + V3{k % 2 * 3e3, k / 2 * 3e3, 0}; int id = f(7, at, {0, 1, 0}, q.team, ""); if (Ship* s = w.find(id)) { s->squad = q.id; s->sOrder = Squad::Hold; s->sAt = at; q.ships.push_back(id); q.full += weight(*s); all.push_back({id, q.team, q.id, weight(*s)}); } }
        q.was = int(q.ships.size()); q.force = q.full; q.mid = q.at; squads.push_back(q);
    }
    w.fog = p.rule == 2 ? .005 : 1;                                              // a radar reaches 10 000 km in the clear: a quarter of the field is what is left here, 50 km
    w.pull = p.rule == 4 ? World::Pull{c, 1.9e10} : World::Pull{};               // 30 m/s2 at 25 km, 2 at 100
    if (p.rule == 3) station = c + V3{x * 3e4, 0, 0};
    look(w);
}

void Battle::look(World& w) {
    for (auto& o : all) if (!o.out) {
        Ship* s = w.find(o.id); Squad& q = squads[o.squad]; bool gone = !s || !s->alive, spent = false;
        if (!gone) { const Hull& h = s->hull; spent = h.left() < .3 || (h.efficiency(Mod::Turret) <= 0 && h.efficiency(Mod::Spinal) <= 0 && h.efficiency(Mod::Launcher) <= 0 && h.efficiency(Mod::Bay) <= 0) || h.efficiency(Mod::Engine) <= 0; }
        if (!gone && !spent) continue;
        o.out = true; std::erase(q.ships, o.id); if (rout || over) continue;     // a ship that cannot fight or steer any more is as good as lost to its side
        double m = o.w / std::max(1., total[o.team]); lost[o.team] += o.w; morale[o.team] -= KM * m + (q.convoy ? .12 : 0) + (o.id == flag[o.team] ? .2 : 0);
        if (s && s->alive) { s->sOrder = Squad::Back; s->sPrey = -1; s->sAt = centre + V3{o.team == 2 ? -EDGE * 1.6 : EDGE * 1.6, s->pos.y - centre.y, s->pos.z - centre.z}; }
    }
    for (auto& q : squads) {
        V3 m; double f = 0; for (int id : q.ships) if (Ship* s = w.find(id)) { double u = weight(*s) * s->hull.left(); m += s->pos * u; f += u; }
        if (f > 0) q.mid = m * (1 / f);
        q.force = f; if (!q.broke && !q.convoy && f < .42 * q.full) { q.broke = true; if (q.hand) q.rest = 60; if (!rout) morale[q.team] -= .05; }
    }
}

double Battle::odds(int team) const {
    double f[3] = {}; for (auto& q : squads) if (!q.convoy) f[q.team] += q.force * (.5 + .5 * std::max(0., morale[q.team])); 
    for (int t : {1, 2}) if (!called[t]) f[t] += .9 * double(plan.reserve[t].size());
    double a = f[team] * f[team], b = f[3 - team] * f[3 - team]; return a + b > 0 ? a / (a + b) : .5;
}

void Battle::mood(World& w) {                                                    // once a second
    for (int t : {1, 2}) {
        double d = 0; for (auto& q : squads) if (q.team == t && !q.convoy && !q.ships.empty()) {                // shot at from two sides
            const Squad* a = nullptr; double b = 7e4; for (auto& e : squads) if (e.team != t && !e.ships.empty() && !e.convoy && len(e.mid - q.mid) < b) b = len(e.mid - q.mid), a = &e;
            if (a) for (auto& e : squads) if (e.team != t && !e.ships.empty() && !e.convoy && len(e.mid - q.mid) < 7e4 && dot(norm(e.mid - q.mid), norm(a->mid - q.mid)) < -.2) { d += .00035; break; }
        }
        double mine = lost[t] / std::max(1., total[t]), theirs = lost[3 - t] / std::max(1., total[3 - t]); if (theirs > mine + .08) d -= .0002;
        morale[t] = std::min(1., morale[t] - d);
    }
    if (plan.rule == 3) {
        bool in = false; for (auto& o : all) if (!o.out && o.team != plan.ward) if (Ship* s = w.find(o.id)) in |= len(s->pos - station) < 1.5e4;
        siegeT = in ? siegeT + 1 : std::max(0., siegeT - 2); if (siegeT > 45) morale[plan.ward] -= .0012;
    }
}

void Battle::leave(int team) { if (rout || over) return; rout = team; routT = 0; morale[team] = 0; ask = {}; for (auto& q : squads) if (q.team == team) q.order = Squad::Back, q.hand = false; }

void Battle::command(int team, bool captain) {                                   // the staff of one side, every four seconds
    const int M = plan.manner[team]; double x = team == 2 ? -1 : 1;
    if (t > KG && odds(team) < .25 && t > refused) {
        if (!captain) return leave(team);
        if (!ask.kind) ask = {1, PATIENCE};
    }
    std::vector<const Squad*> foe; for (auto& e : squads) if (e.team != team && !e.ships.empty()) foe.push_back(&e); if (foe.empty()) return;
    const Squad* home = nullptr; for (auto& q : squads) if (q.team == team) for (int i : q.ships) if (i == flag[team]) home = &q;
    const Squad* near = nullptr; if (home) { double b = 3e4; for (auto* e : foe) if (!e->convoy && len(e->mid - home->mid) < b) b = len(e->mid - home->mid), near = e; }
    std::vector<int> taken(squads.size()); for (auto& q : squads) if (q.team == team && q.prey >= 0 && !q.ships.empty()) taken[q.prey]++;
    const Squad* led = nullptr; for (auto& q : squads) if (q.team == team && q.hand && !q.convoy && !q.ships.empty() && q.rest <= 0 && (q.order == Squad::Attack || q.order == Squad::Flank)) if (const Squad* e = get(q.prey); e && !e->ships.empty() && len(e->mid - q.mid) < 1.1e5) led = &q;      // the captain has sent somebody in
    int n = 0;
    for (auto& q : squads) {
        if (q.team != team || q.ships.empty() || q.convoy) continue;
        n++; if (q.hand) continue;
        q.calm = std::max(0., q.calm - 4);
        if (q.order == Squad::Back && q.calm > 0) continue;
        double close = 1e18; for (auto* e : foe) if (!e->convoy) close = std::min(close, len(e->mid - q.mid));
        if (q.broke && q.calm <= 0 && q.order != Squad::Back && close < 5e4) { q.order = Squad::Back; q.prey = -1; q.calm = 60; q.at = centre + V3{x * 1e5, q.mid.y - centre.y, q.mid.z - centre.z}; continue; }      // it catches its breath, then goes on
        if (near && &q != home && !q.broke && q.prey != near->id && taken[near->id] < 2) { if (q.prey >= 0) taken[q.prey]--; q.prey = near->id; taken[near->id]++; q.order = Squad::Attack; q.calm = 40; continue; }
        if (double k = std::fmod(t / KW + q.beat, 1.); &q != near && !(led && !q.broke) && (t < KT || (k > KF + std::max(0., t - KL) / 600 && close < 7e4 * KR))) {          // they take turns: while some are at it the others catch their breath out of reach
            if (q.prey >= 0) taken[q.prey]--;
            q.order = Squad::Hold; q.prey = -1; q.calm = 0; q.at = centre + V3{x * (t < KT ? 8e4 - 2e4 * t / KT : 6.5e4) * std::max(1., KR * .7), q.mid.y - centre.y, q.mid.z - centre.z}; continue;
        }
        const Squad* old = get(q.prey); if (q.calm > 0 && old && !old->ships.empty()) continue;
        const Squad* best = nullptr; double b = 1e18;
        for (auto* e : foe) {
            int on = taken[e->id] - (e->id == q.prey); double d = len(e->mid - q.mid) / 1e4, c = d + 3 * on;
            if (M == 1) c = d - 1.2 * on; else if (M == 2) c = d + 1.5 * e->force - .5 * on; else if (M == 3) c = d * .6 + 1.2 * e->force + 1.5 * on;
            if (e->convoy) c += on ? 8 : 0; if (e->id == q.prey) c -= 2;
            if (led && !e->convoy) c -= e->id == led->prey ? 4 : std::max(0., 3 - len(e->mid - led->mid) / 3e4);      // those that are not ordered about go in with them
            if (c < b) b = c, best = e;
        }
        if (q.prey >= 0) taken[q.prey]--;
        q.prey = best->id; taken[best->id]++; q.calm = 24 + rng.uni() * 16; q.order = Squad::Attack;
        if (M == 3 && &q != home && q.role != 2 && n % 2 == 0) q.order = Squad::Flank;
        if (M == 0 && q.role == 1) q.order = Squad::Flank;
        if (plan.rule == 3 && team == plan.ward && (&q == home || M == 1)) { q.order = Squad::Hold; q.at = station + V3{-x * 5e3, (q.id % 3 - 1) * 1.2e4, 0}; }
    }
}

void Battle::steer(World& w) {                                                   // once a second: from the order to a place and a mark for every ship
    const Ship* cap = nullptr; for (auto& s : w.ships) if (!s->bot && s->team == 2 && s->alive && s->real() && s->squad < 0) { cap = s.get(); break; }
    V3 mid[3]; double f[3] = {}; for (auto& q : squads) if (!q.convoy) mid[q.team] += q.mid * q.force, f[q.team] += q.force; for (int k : {1, 2}) mid[k] = f[k] > 0 ? mid[k] * (1 / f[k]) : centre;
    for (auto& q : squads) {
        if (q.ships.empty()) continue;
        const double x = q.team == 2 ? -1 : 1; const int M = plan.manner[q.team]; Squad* e = get(q.prey); if (e && (e->ships.empty() || e->team == q.team)) e = nullptr;
        if (q.convoy) { if (!rout) q.at.y += 210; if (q.mid.y > centre.y + 1.3e5) { for (int i : q.ships) { safe[q.team]++; for (auto& o : all) if (o.id == i) o.out = true; w.remove(i); } morale[q.team] = std::min(1., morale[q.team] + .03 * double(q.ships.size())); q.ships.clear(); continue; } }
        V3 goal = q.at, face{-x, 0, 0}; double reach = q.role == 2 ? 6e4 : q.role == 1 ? 2.2e4 : 2.6e4; if (M == 1) reach *= .95; if (M == 2) reach *= 1.08; reach *= KR;
        bool lead = std::find(q.ships.begin(), q.ships.end(), flag[q.team]) != q.ships.end(); if (lead && !q.hand) reach += 1e4;
        q.rest = std::max(0., q.rest - 1); const bool back = q.order == Squad::Back || q.rest > 0;      // shot to pieces under orders: it falls back for a minute, then does as it was told
        if (rout == q.team || back) goal = {centre.x + x * (rout ? 4e5 : 1e5), q.mid.y, q.mid.z};
        else if (q.order == Squad::Close) goal = cap ? cap->pos : q.team == 2 ? q.at : q.mid;
        else if (e && q.order != Squad::Hold) {
            V3 d = q.mid - e->mid, to = norm(d, {x, 0, 0});
            if (q.order == Squad::Flank) {                                       // first out to the side, then in from behind
                V3 back = norm(e->mid - mid[q.team], {-x, 0, 0}), out = norm(flat(V3{0, double(q.side), .2}, back)), want = norm(out + back * .5);
                if (dot(to, want) < .75) { double R = 5.5e4; goal = e->mid + (dot(to, want) < 0 ? out : norm(to + want)) * R; } else goal = e->mid + to * reach;
            } else goal = e->mid + to * reach;
            if (q.hand && !lead) {                                               // sent in by the captain: not alone into the middle of them, but up to where they can be reached, until the others are there
                double us = q.force, them = 0; for (auto& k : squads) if (&k != &q && !k.convoy && !k.ships.empty()) { double r = len(k.mid - goal); if (k.team == q.team) us += r < 1.1e5 ? k.force : 0; else them += r < 8e4 ? k.force : 0; }
                if (them > us) goal = e->mid + norm(mid[q.team] - e->mid, to) * 1.05e5;
            }
            face = norm(e->mid - goal);
        }
        // the marks: all of them on one ship until it is gone, the nearest and the most hurt first
        Ship* m = w.find(q.mark); bool ok = m && m->alive && !rout && e && std::find(e->ships.begin(), e->ships.end(), q.mark) != e->ships.end() && len(m->pos - q.mid) < 1.3e5;
        if (!ok) {
            q.mark = -1; double b = 1e18; Squad* from = e; if (!e || len(e->mid - q.mid) > 9e4) { double r = 8e4; for (auto& k : squads) if (k.team != q.team && !k.ships.empty() && len(k.mid - q.mid) < r) r = len(k.mid - q.mid), from = &k; }
            if (from) for (int i : from->ships) if (Ship* s = w.find(i)) { double c = len(s->pos - q.mid) * (.4 + s->hull.left()) * (i == flag[from->team] ? .9 : 1); if (c < b) b = c, q.mark = i; }
        }
        // not all the way at once: the squad moves together
        V3 go = goal - q.mid; double far = len(go), pace = q.role == 1 ? 3e4 : 1.6e4; if (far > pace && !rout) goal = q.mid + go * (pace / far); if (q.convoy) goal = q.at;
        V3 u = norm(flat(V3{0, 0, 1}, face), {0, 1, 0}), v = cross(face, u); int i = 0;
        for (int id : q.ships) if (Ship* s = w.find(id)) {
            double a = i * 2.4, r = q.order == Squad::Close ? 4e3 + 900 * i : i ? 1900 * std::sqrt(double(i)) + 1000 + s->spec().radius * 2 : 0; i++;
            s->sAt = goal + (u * std::cos(a) + v * std::sin(a)) * r; s->sOrder = rout == q.team || back ? int(Squad::Back) : q.order; s->sPrey = rout ? -1 : q.mark;
        }
    }
}

void Battle::step(World& w) {
    if (over) return;
    t += DT; const long long n = std::llround(t * 60);
    if (ask.kind && (ask.t -= DT) <= 0) { if (ask.kind == 1 && odds(2) < .25) leave(2); ask = {}; }
    if (plan.rule == 4) for (auto& s : w.ships) if (s->alive && s->real() && len(s->pos - w.pull.at) < 6e3) { DamageResult r; for (int i = 0; i < s->hull.d->count(); i++) if (s->hull.d->type[i] == Mod::Core) s->hull.damageCell(i, 1e12, r); s->hull.refresh(r); w.kill(*s, -1); }
    if (n % 60 && n > 1) return;
    look(w); mood(w);
    bool captain = false; for (auto& s : w.ships) captain |= !s->bot && s->team == 2 && s->alive && s->real();
    for (int k : {1, 2}) if (!called[k] && !rout && !plan.reserve[k].empty()) {
        if (k == 2 && captain && !ask.kind && t > come[k] - PATIENCE - 2 && t < come[k] - PATIENCE) ask = {2, PATIENCE};
        if (t >= come[k]) { called[k] = true; if (!where[k]) where[k] = plan.manner[k] == 3 ? 2 : 1; bring(w, k, plan.reserve[k], true); morale[k] = std::min(1., morale[k] + .04); }
    }
    if (!rout) {
        for (int k : {1, 2}) if (morale[k] <= 0 && morale[k] <= morale[3 - k]) leave(k);
        double f[3] = {}; for (auto& q : squads) f[q.team] += q.force; for (int k : {1, 2}) if (f[k] <= 0 && called[k]) leave(k);
        if (t >= LONGEST) { over = std::abs(morale[1] - morale[2]) < .02 ? 3 : morale[1] > morale[2] ? 1 : 2; return; }
        if (!rout && n % 240 == 0) for (int k : {1, 2}) if (staff[k] && !rout) command(k, k == 2 && captain);
    } else if ((routT += 1) >= LEAVE) {
        over = 3 - rout; std::vector<int> gone; for (auto& s : w.ships) if (s->bot && s->team == rout && s->alive && s->squad >= 0) gone.push_back(s->id); for (int i : gone) w.remove(i); return;
    }
    steer(w);
}

void Battle::order(int id, int what, int prey, V3 at) {
    Squad* q = get(id); if (!q || q->convoy || rout || what < 0 || what > Squad::Close || !finite(at)) return; Squad* e = get(prey);
    if (q->hand && q->order == what && what != Squad::Hold && what != Squad::Back && (what == Squad::Close || (e && q->prey == prey))) return;      // told so already
    q->order = what; q->prey = e && e->team != q->team ? prey : -1; if (what == Squad::Hold) q->at = at; q->hand = true; q->mark = -1; q->rest = 0;
    if ((what == Squad::Attack || what == Squad::Flank) && q->prey < 0) { double b = 1e18; for (auto& k : squads) if (k.team != q->team && !k.ships.empty() && len(k.mid - q->mid) < b) b = len(k.mid - q->mid), q->prey = k.id; }      // nobody named: the nearest
}
void Battle::release(int id) { if (Squad* q = get(id); q && !q->convoy) q->hand = false, q->calm = 0; }
void Battle::answer(int a) {
    if (ask.kind == 1) { if (a == 1) leave(2); else refused = t + 180; }
    if (ask.kind == 2) where[2] = a == 2 ? 2 : 1;
    ask = {};
}
