#include "ship.h"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <map>
#include <sstream>
#include <stdexcept>

static const ModInfo INFO[] = {
    {"empty", 0, 0, false, false},     {"hull", 18, 8, false, false},      {"armor", 90, 30, false, false},
    {"conduit", 15, 6, true, false},   {"reactor", 160, 30, true, false},  {"capacitor", 90, 18, true, true},
    {"engine", 110, 25, true, true},   {"rcs", 40, 15, false, false},      {"tank", 60, 6, false, false},
    {"radiator", 12, 5, false, false}, {"magazine", 90, 15, false, false}, {"sensor", 25, 10, true, true},
    {"core", 80, 35, true, true},      {"turret", 110, 30, true, true},    {"spinal", 80, 25, true, true},
    {"pd", 30, 15, false, false},      {"launcher", 60, 18, true, true},  {"ring", 120, 40, true, true},     {"coil", 100, 30, true, true},
    {"foundry", 80, 25, true, true},   {"decoy", 40, 15, true, true},     {"oracle", 60, 20, true, true},     {"jammer", 40, 15, false, false}, {"bay", 35, 14, true, true}};

double* Spec::get(const std::string& k) {
#define P(x) if (k == #x) return &x;
    P(reactor_w) P(cap_j) P(engine_n) P(rcs_n) P(radar_w) P(tur_j) P(tur_w) P(slug_v) P(slug_kg) P(slug_dmg) P(slug_kind) P(slew) P(el_min) P(el_max) P(pivot) P(muzzle) P(ammo)
    P(radar_k) P(tough) P(tank_k) P(retro_k) P(drift) P(pd_torp) P(dark_guns) P(flak) P(slope) P(share) P(ghost_hot) P(pierce) P(turnback) P(torp_cold) P(torp_decoy) P(aux_throw) P(puff) P(purge) P(tail) P(salvage) P(hold) P(survey) P(fold_k) P(threat)
    P(shade) P(siege) P(lead) P(wing) P(jury) P(meek) P(dread) P(runup) P(slip) P(snare) P(mend) P(bulk) P(ion) P(spaced) P(veil) P(post) P(ram) P(prow) P(swerve) P(sneak) P(dash) P(dash_t) P(dash_cd) P(scope) P(gimbal) P(jerk) P(locks) P(warp) P(role) P(over) P(torp_dmg) P(torp_hp) P(torp_reload) P(torp_r) P(field_heat) P(nano_k) P(field_torp) P(field_w) P(lock_k) P(jam_r) P(spin_v) P(spin_kg) P(spin_dmg) P(spin_spool) P(spin_dark) P(steer) P(bow) P(radius) P(tip) P(mass_k) P(hp_k) P(sig) P(heat_j) P(rad_w) P(eng_heat)
    P(m_salvo) P(m_ammo) P(m_reload) P(m_dmg) P(pd_range) P(pd_dps) P(pd_w) P(field_r) P(field_auto) P(phantom_n) P(phantom_t) P(phantom_cd) P(phantom_keep) P(craft) P(craft_t) P(craft_dmg) P(bay_y) P(bay_z) P(aux_w) P(plate) P(vent) P(best_lo) P(best_hi)
#undef P
    return nullptr;
}
const ModInfo& info(Mod m) { return INFO[int(m)]; }

std::shared_ptr<const Design> Design::load(const std::string& path) {
    std::ifstream f(path);
    if (!f) throw std::runtime_error("cannot open design " + path);
    std::string text, line;
    while (std::getline(f, line)) {                                  // `base other.ship` starts from another design; later lines overwrite
        std::istringstream s(line); std::string op, name;
        if (s >> op >> name && op == "base") {
            std::ifstream b(path.substr(0, path.find_last_of("/\\") + 1) + name); if (!b) throw std::runtime_error("cannot open base design " + name);
            std::stringstream t; t << b.rdbuf(); line = t.str();
        }
        text += line + "\n";
    }
    return parse(text);
}

std::shared_ptr<const Design> Design::parse(const std::string& text) {
    auto d = std::make_shared<Design>();
    std::istringstream in(text);
    std::string line;
    std::map<std::string, int> ids;
    int no = 0;
    auto fail = [&](const std::string& m) { throw std::runtime_error("design line " + std::to_string(no) + ": " + m); };
    while (std::getline(in, line)) {
        no++;
        line = line.substr(0, line.find('#'));
        std::istringstream s(line);
        std::string op;
        if (!(s >> op)) continue;
        if (op == "name") { s >> d->name; continue; }
        if (op == "size") {
            if (!(s >> d->n[0] >> d->n[1] >> d->n[2])) fail("bad size");
            for (int k : d->n) if (k < 1 || k > 256) fail("size out of range");
            d->type.assign(d->count(), Mod::Empty); d->owner.assign(d->count(), -1); d->armour.assign(d->count(), 0);
            continue;
        }
        if (op == "cell") { if (!(s >> d->cell) || !(d->cell > 0 && d->cell < 1e4)) fail("bad cell size"); continue; }
        if (op == "param") {
            std::string k; double v; if (!(s >> k >> v) || !std::isfinite(v)) fail("expected param name value");
            double* p = d->spec.get(k); if (!p) fail("unknown param " + k);
            *p = v; continue;
        }
        if (op == "room") {
            std::string k; RoomSite q; if (!(s >> k >> q.room >> q.at.x >> q.at.y >> q.at.z >> q.r) || !(q.r > 0)) fail("expected room fault name x y z reach");
            for (q.fault = 0; q.fault < FCount && k != FAULTS[q.fault]; ) q.fault++;
            if (q.fault == FCount) fail("unknown fault " + k);
            d->rooms.push_back(q); continue;
        }
        if (op == "mount") {
            std::string k; V3 c, n; if (!(s >> k >> c.x >> c.y >> c.z >> n.x >> n.y >> n.z)) fail("expected mount name x y z nx ny nz");
            auto it = ids.find(k); if (it == ids.end()) fail("mount for unknown module " + k);
            auto& m = d->modules[it->second]; m.center = c; m.normal = norm(n); m.mounted = true; continue;
        }
        if (op != "box" && op != "shell") fail("unknown keyword " + op);
        std::string t, name; int b[6]; float arm = 0;
        if (!(s >> t >> name >> b[0] >> b[1] >> b[2] >> b[3] >> b[4] >> b[5] >> arm)) fail("expected type name x0 x1 y0 y1 z0 z1 armour");
        Mod type = Mod::Count;
        for (int i = 1; i < int(Mod::Count); i++) if (t == INFO[i].name) type = Mod(i);
        if (type == Mod::Count) fail("unknown type " + t);
        for (int k = 0; k < 3; k++) if (b[2 * k] < 0 || b[2 * k] > b[2 * k + 1] || b[2 * k + 1] >= d->n[k]) fail("box outside grid");
        int id = -1;
        if (name != "-") {
            auto [it, fresh] = ids.try_emplace(name, int(d->modules.size()));
            if (fresh) d->modules.push_back({type, name, {}, {0, 0, 1}, {}});
            id = it->second;
            V3 nrm; if (s >> nrm.x >> nrm.y >> nrm.z) d->modules[id].normal = norm(nrm);
        }
        for (int x = b[0]; x <= b[1]; x++) for (int y = b[2]; y <= b[3]; y++) for (int z = b[4]; z <= b[5]; z++) {
            bool edge = x == b[0] || x == b[1] || y == b[2] || y == b[3] || z == b[4] || z == b[5];
            if (op == "shell" && !edge) continue;
            int i = d->idx(x, y, z);
            d->type[i] = type; d->owner[i] = int16_t(id); d->armour[i] = arm;
        }
    }
    bool core = false;
    for (int i = 0; i < d->count(); i++) if (d->owner[i] >= 0) d->modules[d->owner[i]].cells.push_back(i);
    for (auto& m : d->modules) {
        if (m.cells.empty()) throw std::runtime_error("module " + m.name + " was completely overwritten");
        if (!m.mounted) for (int i : m.cells) m.center += d->pos(i) * (1.0 / m.cells.size());
        core |= m.type == Mod::Core;
    }
    if (!core) throw std::runtime_error("design has no core");
    return d;
}

void Design::wire() {
    std::vector<int> from(count(), -2), st;                                         // -2 unseen, -1 live wiring, else the cell it was reached from
    auto next = [&](int i, auto f) { int c[3]; coords(i, c); for (int k = 0; k < 3; k++) for (int s : {-1, 1}) { int e[3] = {c[0], c[1], c[2]}; e[k] += s; if (inside(e)) f(idx(e[0], e[1], e[2])); } };
    auto live = [&](std::vector<int> q) { while (!q.empty()) { int i = q.back(); q.pop_back(); next(i, [&](int j) { if (from[j] == -2 && info(type[j]).conducts) { from[j] = -1; q.push_back(j); } }); } };
    for (auto& m : modules) if (m.type == Mod::Reactor && m.name != "AUX") for (int i : m.cells) { from[i] = -1; st.push_back(i); }
    live(st);
    for (;;) {
        auto cut = std::find_if(modules.begin(), modules.end(), [&](auto& m) { return info(m.type).needsPower && std::none_of(m.cells.begin(), m.cells.end(), [&](int i) { return from[i] == -1; }); });
        if (cut == modules.end()) return;
        std::vector<int> back(count(), -2), q; for (int i : cut->cells) { back[i] = -1; q.push_back(i); } int hit = -1;
        for (size_t h = 0; h < q.size() && hit < 0; h++) next(q[h], [&](int j) {
            if (hit >= 0 || back[j] != -2 || (from[j] != -1 && type[j] != Mod::Hull && type[j] != Mod::Armor && !(info(type[j]).conducts))) return;
            back[j] = q[h]; if (from[j] == -1) hit = j; else q.push_back(j); });
        if (hit < 0) throw std::runtime_error("module " + cut->name + " cannot be wired");
        for (int i = back[hit]; i >= 0; i = back[i]) { if (!info(type[i]).conducts) type[i] = Mod::Conduit; }
        live({hit});
    }
}
void Design::prune() {
    std::vector<uint8_t> seen(count()); std::vector<int> st;
    for (auto& m : modules) if (m.type == Mod::Core) for (int i : m.cells) { seen[i] = 1; st.push_back(i); }
    while (!st.empty()) {
        int i = st.back(), c[3]; st.pop_back(); coords(i, c);
        for (int k = 0; k < 3; k++) for (int s : {-1, 1}) { int e[3] = {c[0], c[1], c[2]}; e[k] += s; if (!inside(e)) continue; int j = idx(e[0], e[1], e[2]); if (!seen[j] && type[j] != Mod::Empty) { seen[j] = 1; st.push_back(j); } }
    }
    for (int i = 0; i < count(); i++) if (!seen[i]) { type[i] = Mod::Empty; owner[i] = -1; armour[i] = 0; }
    for (auto& m : modules) std::erase_if(m.cells, [&](int i) { return !seen[i]; });
    for (auto& m : modules) if (m.cells.empty()) throw std::runtime_error("module " + m.name + " is attached to nothing");
}

Hull::Hull(std::shared_ptr<const Design> design) : d(std::move(design)) {
    hp.resize(d->count());
    for (int i = 0; i < d->count(); i++) hp[i] = float(full(i));
    mods.resize(d->modules.size());
    DamageResult r;
    refresh(r);
    for (size_t m = 0; m < mods.size(); m++)
        if (!mods[m].powered) throw std::runtime_error("module " + d->modules[m].name + " is not wired to a reactor");
    if (!r.severed.empty()) throw std::runtime_error("design has cells not attached to the core");
}

template <class F> static void flood(const Design& d, std::vector<int>& stack, std::vector<uint8_t>& seen, F pass) {
    while (!stack.empty()) {
        int i = stack.back(); stack.pop_back();
        int c[3]; d.coords(i, c);
        for (int k = 0; k < 3; k++) for (int s : {-1, 1}) {
            int e[3] = {c[0], c[1], c[2]}; e[k] += s;
            if (!d.inside(e)) continue;
            int j = d.idx(e[0], e[1], e[2]);
            if (!seen[j] && pass(j)) { seen[j] = 1; stack.push_back(j); }
        }
    }
}

double Hull::cellMass(int i) const {
    const Spec& S = d->spec; double thick = S.plate > 0 && d->type[i] == Mod::Armor ? .25 + .75 * d->armour[i] / S.plate : 1;
    return info(d->type[i]).tonnes * 1000 * S.mass_k * thick;
}
void Hull::refresh(DamageResult& r) {
    const Design& D = *d; const double CELL = D.cell;
    version++;
    std::vector<int> st; std::vector<uint8_t> seen(D.count());
    // 1. anything no longer attached to the core drifts off
    for (auto& m : D.modules) if (m.type == Mod::Core) {
        int n = 0; for (int i : m.cells) n += alive(i);
        if (n >= .4 * m.cells.size()) for (int i : m.cells) if (alive(i)) { seen[i] = 1; st.push_back(i); }      // a deck shot to rags holds nothing, and lets go of nothing: the ship is crippled as it is
    }
    if (st.empty()) { r.coreLost = coreAlive; coreAlive = false; }
    else {
        coreAlive = true; flood(D, st, seen, [&](int j) { return alive(j); });
        for (int i = 0; i < D.count(); i++) if (alive(i) && !seen[i]) { hp[i] = 0; r.severed.push_back(i); }
    }
    // 2. power flows from live reactor cells through conducting cells
    std::fill(seen.begin(), seen.end(), 0); st.clear();
    for (size_t k = 0; k < D.modules.size(); k++) {
        auto& m = D.modules[k]; int n = 0;
        for (int i : m.cells) n += alive(i);
        double f = double(n) / m.cells.size();
        bool was = mods[k].eff > 0;
        mods[k].alive = n; mods[k].eff = f >= .4 ? f : 0;
        if (was && mods[k].eff == 0) r.disabled.push_back(int(k));
        if (m.type == Mod::Reactor && mods[k].eff > 0) for (int i : m.cells) if (alive(i)) { seen[i] = 1; st.push_back(i); }
    }
    flood(D, st, seen, [&](int j) { return alive(j) && info(D.type[j]).conducts; });
    for (size_t k = 0; k < D.modules.size(); k++) {
        bool p = !info(D.modules[k].type).needsPower;
        if (!p) for (int i : D.modules[k].cells) if (alive(i) && seen[i]) { p = true; break; }
        if (mods[k].powered && !p && mods[k].eff > 0) r.lostPower.push_back(int(k));
        mods[k].powered = p && !mods[k].off;
    }
    // 3. mass, centre of mass, inertia tensor
    mass = 0; com = {};
    for (int i = 0; i < D.count(); i++) if (alive(i)) { double m = cellMass(i); mass += m; com += D.pos(i) * m; }
    if (mass <= 0) { mass = 1; return; }
    com = com * (1 / mass);
    inertia = {};
    for (int i = 0; i < D.count(); i++) if (alive(i)) {
        double m = cellMass(i); V3 p = D.pos(i) - com; double s = dot(p, p) + CELL * CELL / 6;
        for (int a = 0; a < 3; a++) for (int b = 0; b < 3; b++) inertia.m[a][b] += m * ((a == b ? s : 0) - p[a] * p[b]);
    }
    invInertia = inertia.inverse();
}

void Hull::damageCell(int i, double dmg, DamageResult& r) {
    if (!alive(i) || dmg <= 0) return;
    hp[i] -= float(dmg);
    if (hp[i] > 0) return;
    hp[i] = 0; r.killed.push_back(i);
    int m = d->owner[i];
    if (m < 0 || d->type[i] != Mod::Magazine) return;
    for (int k : r.detonated) if (k == m) return;
    r.detonated.push_back(m);                       // ammunition cooks off: whole magazine at once
    int c[3]; d->coords(i, c);
    for (int j : d->modules[m].cells) if (alive(j)) { hp[j] = 0; r.killed.push_back(j); }
    const int R = 5;
    for (int x = -R; x <= R; x++) for (int y = -R; y <= R; y++) for (int z = -R; z <= R; z++) {
        int e[3] = {c[0] + x, c[1] + y, c[2] + z}; double q = std::sqrt(double(x * x + y * y + z * z));
        if (q <= R && d->inside(e)) damageCell(d->idx(e[0], e[1], e[2]), 90 * d->spec.hp_k * (1 - q / (R + 1)), r);
    }
}

// Amanatides-Woo grid walk. visit(cell, axis entered through, t) -> false stops.
template <class F> static void walk(const Design& D, V3 a, V3 b, F visit) {
    const double CELL = D.cell;
    V3 half{D.n[0] * CELL / 2, D.n[1] * CELL / 2, D.n[2] * CELL / 2}, dir = b - a;
    double t0 = 0, t1 = 1; int axis = 0;
    for (int k = 0; k < 3; k++) {
        if (std::abs(dir[k]) < 1e-12) { if (std::abs(a[k]) >= half[k]) return; continue; }
        double u = (-half[k] - a[k]) / dir[k], v = (half[k] - a[k]) / dir[k];
        if (u > v) std::swap(u, v);
        if (u > t0) { t0 = u; axis = k; }
        t1 = std::min(t1, v);
    }
    if (t0 >= t1) return;
    V3 p = a + dir * t0;
    int c[3], step[3]; double tm[3], td[3];
    for (int k = 0; k < 3; k++) {
        c[k] = std::clamp(int(std::floor((p[k] + half[k]) / CELL)), 0, D.n[k] - 1);
        step[k] = dir[k] > 0 ? 1 : -1;
        if (std::abs(dir[k]) < 1e-12) { tm[k] = td[k] = 1e300; continue; }
        td[k] = CELL / std::abs(dir[k]);
        tm[k] = ((c[k] + (step[k] > 0)) * CELL - half[k] - a[k]) / dir[k];
    }
    double t = t0;
    while (t < t1) {
        if (!visit(D.idx(c[0], c[1], c[2]), axis, t)) return;
        axis = tm[0] < tm[1] ? (tm[0] < tm[2] ? 0 : 2) : (tm[1] < tm[2] ? 1 : 2);
        t = tm[axis]; tm[axis] += td[axis]; c[axis] += step[axis];
        if (c[axis] < 0 || c[axis] >= D.n[axis]) return;
    }
}

DamageResult Hull::penetrate(V3 a, V3 b, double energy) {
    DamageResult r;
    V3 dir = norm(b - a), seg = b - a; const double shot = energy; int front = -1;
    walk(*d, a, b, [&](int i, int axis, double t) {
        if (!alive(i)) return true;
        if (front < 0) front = i;
        V3 p = a + seg * t;
        if (!r.hit) { r.hit = true; r.entry = p; }
        r.exit = p;
        if (i == front && d->spec.slope > 0 && shot <= 200 && d->armour[i] > 0 && std::abs(dir[axis]) < d->spec.slope) return false;      // glances off
        energy -= d->armour[i] / std::max(.25, std::abs(dir[axis]));     // sloped plate is thicker
        if (energy <= 0) return false;
        double take = std::min<double>(energy, hp[i]);
        energy -= take;
        damageCell(i, take + 1e-3, r);
        int c[3]; d->coords(i, c);                                        // spall into neighbours
        for (int k = 0; k < 3; k++) for (int s : {-1, 1}) {
            int e[3] = {c[0], c[1], c[2]}; e[k] += s;
            if (k != axis && d->inside(e)) damageCell(d->idx(e[0], e[1], e[2]), take * .2, r);
        }
        if (energy > 300 * d->spec.hp_k) {                                               // spinal slug: plasma channel, not a pinhole
            const int R = energy > 20000 && d->cell < 20 ? 4 : 2, R2 = R == 4 ? 18 : 5;  // the heaviest one takes everything within twenty metres along
            for (int x = -R; x <= R; x++) for (int y = -R; y <= R; y++) for (int z = -R; z <= R; z++) {
                int e[3] = {c[0] + x, c[1] + y, c[2] + z}, q = x * x + y * y + z * z;
                if (q <= R2 && d->inside(e)) if (int j = d->idx(e[0], e[1], e[2]); q <= 5 || d->type[j] != Mod::Core) damageCell(j, energy * .02, r);
            }
        }
        return energy > 0;
    });
    if (front >= 0 && d->spec.hp_k > 1) {                                        // a giant's plate may stop the shot, but not for nothing: it breaks where it was struck
        double blow = d->spec.hp_k * 110 * std::sqrt(std::min(shot, 4000.) / 120); int c[3]; d->coords(front, c); damageCell(front, blow, r);
        for (int k = 0; k < 3; k++) for (int s : {-1, 1}) { int e[3] = {c[0], c[1], c[2]}; e[k] += s; if (d->inside(e) && d->type[d->idx(e[0], e[1], e[2])] != Mod::Core) damageCell(d->idx(e[0], e[1], e[2]), blow * .3, r); }
    }
    if (!r.killed.empty()) refresh(r);
    return r;
}

bool Hull::trace(V3 a, V3 b, V3& at) const {
    bool hit = false;
    walk(*d, a, b, [&](int i, int, double t) { if (!alive(i)) return true; hit = true; at = a + (b - a) * t; return false; });
    return hit;
}

bool Hull::blocked(V3 from, V3 dir, int ignore) const {
    bool hit = false;
    walk(*d, from, from + dir * (d->spec.radius * 2.3), [&](int i, int, double) { hit = alive(i) && d->owner[i] != ignore; return !hit; });
    return hit;
}

double Hull::worn() const { int n = 0; double a = 0; for (int i = 0; i < d->count(); i++) if (d->type[i] != Mod::Empty) n++, a += std::clamp(1 - hp[i] / full(i), 0., 1.); return n ? a / n : 0; }
double Hull::left() const {
    if (leftV != version) { int n = 0, a = 0; for (int i = 0; i < d->count(); i++) if (d->type[i] != Mod::Empty) n++, a += hp[i] > 0; leftV = version; leftN = n ? double(a) / n : 0; }
    return leftN;
}
double Hull::efficiency(Mod t) const {
    double s = 0; int n = 0;
    for (size_t k = 0; k < mods.size(); k++) if (d->modules[k].type == t) { n++; if (mods[k].powered) s += mods[k].eff; }
    return n ? s / n : 0;
}
