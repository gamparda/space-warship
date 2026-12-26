// Heat, missiles, point defence and the five end-tier systems.
#include "world.h"
#include <cstring>

// ------------------------------------------------------------------ heat and housekeeping
void World::rip(Ship& s, double dmg) {                                            // the hull itself gives way, outermost systems first
    DamageResult r; const Hull& h = s.hull; const Design& D = *h.d; int n = D.count();
    for (int k = 0; k < 400 && r.killed.empty(); k++) { int i = int(rng.uni() * n) % n; if (h.alive(i) && D.type[i] != Mod::Core) s.hull.damageCell(i, dmg * D.spec.hp_k, r); }
    if (!r.killed.empty()) s.hull.refresh(r);
    events.push_back({Event::Tear, tick, s.id, s.id, -1, int(r.killed.size() + r.severed.size()), {}, {}, 0});
    broken(s, r.disabled, s.id);
}
void World::gash(Ship& s, double over) {                                         // too much heat or debt: a piece in proportion to the ship comes away in one place, and the further past the limit the bigger
    DamageResult r; const Hull& h = s.hull; const Design& D = *h.d; int n = D.count(), all = 0; for (int i = 0; i < n; i++) all += D.type[i] != Mod::Empty;
    int want = std::max(1, int(all / 3000. * (1 + 2.5 * std::clamp(over, 0., 3.)) * (.6 + .8 * rng.uni()) + .5)), at = -1;
    for (int k = 0; k < 400 && at < 0; k++) { int i = int(rng.uni() * n) % n; if (h.alive(i) && D.type[i] != Mod::Core) at = i; }
    if (at < 0) return;
    std::vector<int> edge{at};
    while (int(r.killed.size()) < want && !edge.empty()) {
        size_t k = size_t(rng.uni() * edge.size()) % edge.size(); int i = edge[k]; edge[k] = edge.back(); edge.pop_back(); if (!h.alive(i)) continue;
        s.hull.damageCell(i, 1e9, r); int c[3]; D.coords(i, c);
        for (int a = 0; a < 3; a++) for (int b : {-1, 1}) { int e[3] = {c[0], c[1], c[2]}; e[a] += b; if (D.inside(e)) { int j = D.idx(e[0], e[1], e[2]); if (h.alive(j) && D.type[j] != Mod::Core) edge.push_back(j); } }
    }
    s.hull.refresh(r); events.push_back({Event::Tear, tick, s.id, s.id, -1, int(r.killed.size() + r.severed.size()), D.pos(at), {}, 0}); broken(s, r.disabled, s.id);
}
void World::shear(Ship& s, double share) {                                      // space let go unevenly: cells are torn out all over, but the core stays and nothing falls off with them
    DamageResult r; const Hull& h = s.hull; const Design& D = *h.d; int n = D.count(), all = 0; for (int i = 0; i < n; i++) all += D.type[i] != Mod::Empty;
    auto loose = [&](int i) {                                                    // would its neighbours still hold together without it, looking one cell around?
        int c[3] = {i / (D.n[1] * D.n[2]), i / D.n[2] % D.n[1], i % D.n[2]}, first = -1, faces = 0, met = 0; bool on[27] = {}, seen[27] = {};
        for (int q = 0; q < 27; q++) { int e[3] = {c[0] + q / 9 - 1, c[1] + q / 3 % 3 - 1, c[2] + q % 3 - 1}; on[q] = q != 13 && D.inside(e) && h.alive(D.idx(e[0], e[1], e[2])); }
        static const int F[6] = {4, 10, 12, 14, 16, 22}; for (int f : F) if (on[f]) faces++, first = f;
        if (faces < 2) return true;
        int st[27], k = 0; st[k++] = first; seen[first] = true;
        while (k) { int q = st[--k]; for (int f : F) met += q == f; int x = q / 9, y = q / 3 % 3, z = q % 3; auto go = [&](bool ok, int to) { if (ok && on[to] && !seen[to]) seen[to] = true, st[k++] = to; }; go(x > 0, q - 9); go(x < 2, q + 9); go(y > 0, q - 3); go(y < 2, q + 3); go(z > 0, q - 1); go(z < 2, q + 1); }
        return met == faces;
    };
    int want = int(all * share); for (int k = 0; k < n * 6 && int(r.killed.size()) < want; k++) { int i = int(rng.uni() * n) % n; if (h.alive(i) && D.type[i] != Mod::Core && D.type[i] != Mod::Reactor && D.type[i] != Mod::Magazine && D.type[i] != Mod::Capacitor && loose(i)) s.hull.damageCell(i, 1e9, r); }
    if (r.killed.empty()) return;
    s.hull.refresh(r); events.push_back({Event::Tear, tick, s.id, s.id, -1, int(r.killed.size() + r.severed.size()), {}, {}, 0}); broken(s, r.disabled, s.id);
}
void World::crash(Ship& s) {
    DamageResult r; const Design& D = *s.hull.d;
    for (int i = 0; i < D.count(); i++) if (D.type[i] == Mod::Core && s.hull.alive(i)) s.hull.damageCell(i, 1e9, r);
    s.hull.refresh(r); kill(s, s.id, true);
}
double World::mortar(int owner, const Ship& s) { Ship* o = find(owner); if (!o) return 1; double k = o->spec().siege, r = o->spec().runup; return (k <= 1 ? 1 : s.spec().radius > 240 ? k : .8) * (r <= 0 ? 1 : 1 + r * std::clamp(dot(o->vel - s.vel, norm(s.pos - o->pos)) / RUSH, 0., 1.)); }      // a fast ship adds its own way to the shell; made for walls: a small ship lets most of it through
void World::jury(Ship& s) {                                                      // patched together from the start: every few seconds one dead system is hooked up to something else
    if (s.spec().jury <= 0 || !s.alive || (s.juryT -= DT) > 0) return;
    s.juryT = 6; Hull& h = s.hull; const Design& D = *h.d; std::vector<size_t> dead; for (size_t m = 0; m < D.modules.size(); m++) if (Mod t = D.modules[m].type; !h.mods[m].working() && t != Mod::Core && t != Mod::Armor && t != Mod::Magazine) dead.push_back(m);
    if (dead.empty()) return; size_t m = dead[size_t(rng.uni() * dead.size()) % dead.size()]; int n = 0; DamageResult r;
    for (int go = 0; go < 6; go++) for (int i : D.modules[m].cells) if (!h.alive(i)) { int k[3]; D.coords(i, k); bool edge = false; for (int a = 0; a < 3; a++) for (int b : {-1, 1}) { int e[3] = {k[0], k[1], k[2]}; e[a] += b; edge |= D.inside(e) && h.alive(D.idx(e[0], e[1], e[2])); } if (edge) h.hp[i] = float(h.full(i) * std::min(.9, s.spec().jury)), n++; }
    if (n) h.refresh(r);
}
bool World::mend(Ship& s, int cells, double heal) {
    Hull& h = s.hull; const Design& D = *h.d; V3 core; for (auto& m : D.modules) if (m.type == Mod::Core) core = m.center;
    std::vector<std::pair<double, int>> c; bool any = false;
    for (int i = 0; i < D.count(); i++) {
        if (D.type[i] == Mod::Empty || (s.lame > 0 && D.type[i] == Mod::Core)) continue;      // the deck is the business of the repair parties
        if (h.alive(i)) { double f = h.full(i); if (h.hp[i] < f) { h.hp[i] = float(std::min(f, h.hp[i] + f * heal)); any = true; } continue; }
        int k[3]; D.coords(i, k); bool edge = false; any = true;
        for (int a = 0; a < 3 && !edge; a++) for (int b : {-1, 1}) { int e[3] = {k[0], k[1], k[2]}; e[a] += b; if (D.inside(e) && h.alive(D.idx(e[0], e[1], e[2]))) edge = true; }
        if (edge) c.push_back({len(D.pos(i) - core) - (D.type[i] == Mod::Conduit ? 3000 : D.owner[i] >= 0 ? 1500 : 0), i});
    }
    size_t n = std::min(c.size(), size_t(std::max(0, cells))); std::partial_sort(c.begin(), c.begin() + n, c.end());
    for (size_t k = 0; k < n; k++) h.hp[c[k].second] = float(h.full(c[k].second) * .3);
    if (n) { DamageResult r; h.refresh(r); }
    return any;
}

bool World::patch(Ship& s, int cells, double heal) {
    Hull& h = s.hull; const Design& D = *h.d; bool any = false; DamageResult r;
    for (int i = 0; i < D.count(); i++) if (h.alive(i) && !(s.lame > 0 && D.type[i] == Mod::Core)) if (double f = h.full(i) * PATCH; h.hp[i] < f * .999) h.hp[i] = float(std::min(f, h.hp[i] + h.full(i) * heal)), any = true;
    for (int go = 0; go < cells; go++) {
        // of the reactors, engines and nozzles, whichever is short: the one that needs the least
        int need = -1; bool cut = false; double best = 1e18;
        for (Mod t : {Mod::Reactor, Mod::Engine, Mod::Rcs}) {
            double sum = 0; int n = 0; for (size_t k = 0; k < D.modules.size(); k++) if (D.modules[k].type == t) n++, sum += h.mods[k].eff > 0 && (h.mods[k].powered || h.mods[k].off) ? h.mods[k].eff : 0;
            if (!n || sum / n >= LIMP) continue;
            for (size_t k = 0; k < D.modules.size(); k++) if (auto& m = D.modules[k]; m.type == t && !(h.mods[k].eff > 0 && (h.mods[k].powered || h.mods[k].off))) if (double q = m.cells.size() * .4 - h.mods[k].alive; q < best) best = q, need = int(k), cut = h.mods[k].eff > 0;
            break;
        }
        if (need < 0) break;
        // one cell beside what still stands: of the part itself, of a line to it, or on the way there
        int pick = -1; double near_ = 1e18;
        for (int i = 0; i < D.count(); i++) if (D.type[i] != Mod::Empty && !h.alive(i) && !(s.lame > 0 && D.type[i] == Mod::Core)) {
            int k[3]; D.coords(i, k); bool edge = false; for (int a = 0; a < 3 && !edge; a++) for (int b : {-1, 1}) { int e[3] = {k[0], k[1], k[2]}; e[a] += b; if (D.inside(e) && h.alive(D.idx(e[0], e[1], e[2]))) edge = true; }
            if (!edge) continue;
            double q = len(D.pos(i) - D.modules[need].center) - (cut ? info(D.type[i]).conducts ? 1e5 : 0 : D.owner[i] == need ? 1e5 : 0); if (q < near_) near_ = q, pick = i;
        }
        if (pick < 0) break;
        h.hp[pick] = float(h.full(pick) * .3); h.refresh(r); any = true;
    }
    return any;
}

void World::systems(Ship& s) {
    const Spec& S = s.spec(); const Hull& h = s.hull;
    double hh = s.h();
    s.heat += S.eng_heat * (s.dashT > 0 ? S.dash : 1) * std::max(s.throttle, .8 * S.retro_k * s.retro) * DT;
    s.dashT = s.able() && s.blackout <= 0 && !s.hot ? std::max(0., s.dashT - DT) : 0; s.dashCd = std::max(0., s.dashCd - DT);
    s.heat = std::max(0., s.heat - S.rad_w * (.08 + .92 * h.efficiency(Mod::Radiator)) * s.fit(FPump, .6) * (.05 + 1.35 * hh) * DT);
    hh = s.h();
    if (!s.hot && hh > 1 && s.alive) { s.hot = true; events.push_back({Event::Overheat, tick, s.id, s.id, -1, 0, {}, {}, 0}); }
    if (s.hot && hh < .75) s.hot = false;
    if (!s.alive) { s.field = 0; s.queued = 0; s.beams.clear(); return; }

    tend(s); if (!s.alive) return;
    s.puffCd = std::max(0., s.puffCd - DT); s.purgeCd = std::max(0., s.purgeCd - DT); s.purgeT = std::max(0., s.purgeT - DT); s.backCd = std::max(0., s.backCd - DT);
    if (S.puff > 0 && s.lame <= 0 && s.puffCd <= 0 && s.blackout <= 0 && !s.dk && !s.busy && (tick + s.id) % 6 == 0 && h.efficiency(Mod::Tank) > 0)
        for (auto& g : dangers(s)) if (g.kind == 1 && g.t < 3) {                 // propellant out of one side: past the thin side of the hull
            V3 c = cross(s.bow(), g.dir); s.puffV = (len(c) > .1 ? norm(c) : rot(s.q, V3{0, 1, 0})) * (rng.uni() < .5 ? -1. : 1.); s.puffT = .8; s.puffCd = 150; events.push_back({Event::Vent, tick, s.id, s.id, -1, 0, {}, s.puffV, 0}); break;
        }
    if (s.puffT > 0) { s.puffT -= DT; s.vel += s.puffV * (12 / .8 * DT); }
    if (S.purge > 0 && s.purgeCd <= 0 && hh > .92) { s.heat -= .45 * S.heat_j; s.purgeCd = 90; s.purgeT = 5; s.hot = false; hh = s.h(); }
    s.tearT -= DT;
    if (s.tearT <= 0 && (hh > 1.2 || s.debt > 1)) { s.tearT = .6; gash(s, std::max(hh - 1.2, s.debt - 1)); }

    bool power = s.lame <= 0 && s.blackout <= 0 && !s.hot;
    // inertia debt drains as heat, and only while nothing more is being borrowed
    if (s.debt > 0) {
        double coil = h.efficiency(Mod::Coil), d = std::min(s.debt, (s.in.inertia && power ? .002 : .016) * (.2 + .8 * coil) * DT);
        s.debt -= d; s.heat += d * .3 * S.heat_j;
    }
    // distortion field
    double ring = h.efficiency(Mod::Ring);
    s.collapse = std::max(0., s.collapse - DT); s.window = std::max(0., s.window - DT); s.windowT = std::max(0., s.windowT - DT);
    s.load = std::max(0., s.load - .12 * DT);
    bool ask = s.in.field;
    if (S.field_auto > 0 && !ask && ring > .3) {                                 // by itself, for heavy shots only
        if ((tick + s.id) % 6 == 0) { s.alert = 99; for (auto& g : dangers(s)) if (g.kind < 2 || S.field_torp > 0) s.alert = std::min(s.alert, g.t); }
        ask = s.alert < 5 && hh < .9;
    }
    bool up = ask && power && !s.busy && s.warpT <= 0 && S.field_r > 0 && ring > .3 && s.collapse <= 0 && s.spool <= 0 && s.draw(S.field_w * S.power());
    s.field = up ? std::min(ring, s.field + DT / 2.5) : std::max(0., s.field - DT / .8);
    if (s.field > 0 && s.load > 1) { s.field = 0; s.collapse = 12; s.load = 0; events.push_back({Event::FieldDown, tick, s.id, s.id, -1, 0, {}, {}, 0}); }
    // oracle
    if (s.in.oracle && (!power || h.efficiency(Mod::Oracle) <= 0 || !s.draw(.12 * S.power()))) s.in.oracle = false;
    if (s.in.jam && (!power || h.efficiency(Mod::Jammer) <= 0 || !s.draw(.1 * S.power()))) s.in.jam = false;
    s.phantomCd = std::max(0., s.phantomCd - DT); s.tReload = std::max(0., s.tReload - DT * s.fit(FLoader, .3)); s.ventT = std::max(0., s.ventT - DT);
    if (s.fuse > 0) {                                                            // the second reactor is running away
        s.fuse -= DT; DamageResult r; const auto& cells = h.d->modules[s.fuseM].cells;
        if (s.in.eject || s.fuse <= 0) {
            bool out = s.in.eject; s.fuse = 0; s.in.eject = false;
            for (int i : cells) if (h.alive(i)) s.hull.damageCell(i, 1e9, r);
            s.hull.refresh(r);
            events.push_back({out ? Event::Eject : Event::Blast, tick, s.id, s.id, s.fuseM, 0, {}, {}, 0});
            if (auto it = s.tracks.find(s.in.target); out && S.aux_throw > 0 && it != s.tracks.end() && it->second.level >= 2) {      // let go towards them
                V3 c = h.d->modules[s.fuseM].center, n = rot(s.q, norm(V3{0, c.y, c.z})); Missile q{nextSlug++, s.id, s.in.target, s.pos + rot(s.q, c) + n * (4 * h.d->cell), s.vel + n * 60}; q.torp = true; q.dmg = 9000; q.hp = 3000; q.dv = 9000;
                missiles.push_back(q); events.push_back({Event::Launch, tick, s.id, s.in.target, s.fuseM, 0, q.pos, n, 4});
            }
            if (!out) blast(s, h.d->modules[s.fuseM].center, 4.2, 26, s.id);
        }
    } else s.in.eject = false;
    grow(s);

    // missile ripple
    s.mReload = std::max(0., s.mReload - DT * s.fit(FLoader, .3)); s.mRipple -= DT;
    if (s.queued > 0 && s.mRipple <= 0 && s.missiles > 0) {
        std::vector<int> tubes; for (size_t k = 0; k < h.mods.size(); k++) if (h.d->modules[k].type == Mod::Launcher && h.mods[k].working()) tubes.push_back(int(k));
        std::vector<int> L; for (int i : s.locks) if (Ship* q = find(i); q && q->alive && s.tracks[i].level >= 2 && (i == s.in.target || len(q->pos - s.pos) < 1.5e5)) L.push_back(i);
        int to = s.in.target; bool prime = !L.empty() && L[0] == s.in.target; size_t others = std::min<size_t>(4, L.size() - prime);
        if (others && (!prime || s.queued % 2)) to = L[prime + s.queued / 2 % others];              // half the salvo for the designated one, the rest for the four nearest
        Ship* o = find(to); auto it = s.tracks.find(to);
        if (tubes.empty() || !o || it == s.tracks.end() || it->second.level < 2) s.queued = 0;
        else {
            const ModuleDef& m = h.d->modules[tubes[s.tube++ % tubes.size()]];
            V3 n = rot(s.q, m.normal), side = rot(s.q, V3{1, 0, 0}), jit = rng.gauss3();
            Missile q{nextSlug++, s.id, o->id, s.pos + rot(s.q, m.center + m.normal * (h.d->cell * .6)) + side * (jit.x * h.d->cell * .5), s.vel + n * (90 + 20 * jit.y) + side * (jit.z * 12)};
            q.dmg = S.m_dmg; q.weave = rng.uni() * 6.28;
            const Design& O = *o->hull.d;
            if (to == s.in.target && it->second.level >= 4 && s.in.part >= 0 && s.in.part < int(O.modules.size())) q.off = O.modules[s.in.part].center;
            else for (int k = 0; k < 200; k++) { int i = int(rng.uni() * O.count()) % O.count(); if (o->hull.alive(i)) { q.off = O.pos(i); break; } }
            if (missiles.size() < 800) { missiles.push_back(q); events.push_back({Event::Launch, tick, s.id, o->id, tubes[(s.tube - 1) % tubes.size()], 0, q.pos, n, 2}); }
            s.missiles--; s.queued--; s.mRipple = std::min(.25, 2.5 / S.m_salvo);
        }
    }
}

// Some parts take their neighbours with them.
void World::blast(Ship& s, V3 at, double r, double dmg, int from) {
    DamageResult d; const Design& D = *s.hull.d;
    for (int i = 0; i < D.count(); i++) if (s.hull.alive(i)) { double q = len(D.pos(i) - at) / D.cell; if (q < r) s.hull.damageCell(i, dmg * D.spec.hp_k * (1 - q / r), d); }
    s.hull.refresh(d); fault(s, at, at, int(d.killed.size()), r * D.cell);
    if (!d.severed.empty()) events.push_back({Event::Severed, tick, from, s.id, -1, int(d.severed.size()), {}, {}, 0});
    for (int m : d.disabled) events.push_back({Event::Disabled, tick, from, s.id, m, 0, {}, {}, 0});
    broken(s, d.disabled, from); kill(s, from);
}
void World::broken(Ship& s, const std::vector<int>& mods, int from) {
    const Design& D = *s.hull.d; const Spec& S = D.spec;
    if (!s.alive) return;
    auto tell = [&](Event::Type t, int m) { events.push_back({t, tick, from, s.id, m, 0, {}, {}, 0}); };
    for (int m : mods) {
        const ModuleDef& d = D.modules[m]; double full = s.energy / S.cap_j;
        if (d.type == Mod::Spinal && s.spool > 0) {                               // hit while charging: everything it had gathered goes off inside
            s.spool = 0; s.spinalReq = false; s.energy = 0; s.blackout = std::max(s.blackout, 3.); tell(Event::Burst, m); blast(s, d.center, 3.5, 40 * full, from);
        } else if (d.type == Mod::Capacitor && (d.name == "CAP_L" || d.name == "CAP_R") && full > .5) {
            s.spool = 0; s.spinalReq = false; s.energy *= .3; s.blackout = std::max(s.blackout, 4.); tell(Event::Arc, m);
        } else if (d.type == Mod::Ring && s.field > .3 && s.hull.efficiency(Mod::Ring) <= .3) {
            s.field = 0; s.collapse = 12; s.load = 0; s.heat += .15 * S.heat_j; tell(Event::FieldDown, -1);
        } else if (d.type == Mod::Engine && S.vent > 0 && s.throttle > .1) { s.ventT = 3; s.ventM = m; tell(Event::Vent, m); }
        else if (d.type == Mod::Reactor && d.name == "AUX" && s.fuse <= 0) { s.fuse = 3; s.fuseM = m; tell(Event::Fuse, m); }
        else if (d.type == Mod::Decoy && s.hull.efficiency(Mod::Decoy) <= 0) for (auto& p : ships) if (p->phantomOf == s.id) p->ttl = std::min(p->ttl, 1.5);     // no projector, no phantom
        if (!s.alive) return;
    }
}

void World::fireMissiles(int id) {
    Ship* s = find(id);
    if (!s || !s->able() || !s->real() || s->busy || s->mReload > 0 || s->queued > 0 || s->missiles <= 0 || s->hot || s->hull.efficiency(Mod::Launcher) <= 0) return;
    bool any = false; for (int i : s->locks) any |= s->tracks[i].level >= 2;
    if (auto it = s->tracks.find(s->in.target); !any && (it == s->tracks.end() || it->second.level < 2)) return;
    s->queued = std::min(s->missiles, int(std::ceil(s->spec().m_salvo * s->hull.efficiency(Mod::Launcher)))); s->mReload = s->spec().m_reload;
}

// Torpedoes: slow, tough and heavy. One from every canister that is still there.
void World::fireTorpedoes(int id) {
    Ship* s = find(id); if (!s || !s->able() || s->busy || s->tReload > 0 || s->hot || s->spec().torp_dmg <= 0) return;
    Ship* o = find(s->in.target); auto it = s->tracks.find(s->in.target);
    if (!o || it == s->tracks.end() || it->second.level < 2) return;
    const Design& D = *s->hull.d; const Design& O = *o->hull.d; int n = 0;
    for (size_t k = 0; k < D.modules.size(); k++) {
        const ModuleDef& m = D.modules[k]; if (m.type != Mod::Magazine || m.name.compare(0, 4, "TORP") || s->hull.mods[k].eff <= 0) continue;
        V3 out = norm(V3{0, m.center.y, m.center.z}), n3 = rot(s->q, out);
        Missile q{nextSlug++, s->id, o->id, s->pos + rot(s->q, m.center + out * (2.8 * D.cell) + V3{5 * D.cell, 0, 0}), s->vel + n3 * (D.cell > 40 ? 160 : 45)};
        q.torp = true; q.dmg = s->spec().torp_dmg; q.hp = s->spec().torp_hp; q.dv = 9000; q.weave = rng.uni() * 6.28;
        for (int j = 0; j < 50; j++) { int i = int(rng.uni() * O.modules.size()) % int(O.modules.size()); if (o->hull.mods[i].eff > 0 && O.modules[i].type != Mod::Core) { q.off = O.modules[i].center; break; } }
        if (missiles.size() < 800) {
            missiles.push_back(q); events.push_back({Event::Launch, tick, s->id, o->id, int(k), 0, q.pos, n3, 4}); n++;
            if (s->spec().torp_decoy > 0) { q.id = nextSlug++; q.sham = true; q.dmg = 0; q.hp *= .5; q.vel += rot(s->q, V3{25, 0, 0}); q.weave += 3; missiles.push_back(q); }
        }
    }
    if (n) s->tReload = s->spec().torp_reload;
}

std::vector<Danger> World::dangers(const Ship& s) const {
    std::vector<Danger> r; if (!s.able() || s.blackout > 0 || s.hull.efficiency(Mod::Sensor) <= 0) return r;
    for (auto& up : ships) if (const Ship& o = *up; o.real() && o.able() && o.spec().ram > 0 && o.in.target == s.id && o.team != s.team) {
        V3 a = o.pos - s.pos, v = o.vel - s.vel; double d = len(a), in = -dot(a, v) / std::max(d, 1.), t = d / std::max(in, 1.); auto k = s.tracks.find(o.id);
        if (in > 400 && t < 12 && len(a + v * t) < 2500 && k != s.tracks.end() && k->second.level >= 1) r.push_back({3, o.id, t, norm(a)});
    }
    for (auto& up : ships) {
        const Ship& o = *up; if (!o.real() || !o.spinalReq || o.in.target != s.id) continue;
        auto t = s.tracks.find(o.id); if (t == s.tracks.end() || t->second.level < 1) continue;
        r.push_back({0, o.id, o.spool + len(o.pos - s.pos) / o.spec().spin_v, norm(o.pos - s.pos), s.in.oracle ? o.in.part : -1, 1});
    }
    for (auto& g : slugs) if (g.spinal == 1 && g.owner != s.id && !g.bent) {
        V3 a = g.pos - s.pos, v = g.vel - s.vel; double q = dot(v, v), t = -dot(a, v) / std::max(q, 1.);
        if (t > 0 && t < 30 && len(a + v * t) < s.spec().radius * 1.1) r.push_back({1, g.owner, t, norm(a)});
    }
    Danger w{2, -1, 1e9, {}, -1, 0}; const Missile* first = nullptr;
    for (auto& m : missiles) if (m.torp && m.target == s.id && m.owner != s.id) { double c = std::max(300., -dot(m.vel - s.vel, norm(m.pos - s.pos))), t = len(m.pos - s.pos) / c; w.count++; if (t < w.t) { w.t = t; first = &m; } }
    if (first) { w.from = first->owner; w.dir = norm(first->pos - s.pos); r.push_back(w); }
    return r;
}

// ------------------------------------------------------------------ missiles
void World::moveMissiles() {
    for (auto& m : missiles) {
        m.age += DT; m.acc = {};
        Ship* o = find(m.target); Ship* own = find(m.owner);
        V3 p0 = m.pos;
        if (o && m.age > .7) {
            V3 tp = o->pos + rot(o->q, m.off), tv = o->vel; double d = len(tp - m.pos);
            if (d > 2e4 && own) { auto it = own->tracks.find(m.target); if (it != own->tracks.end() && it->second.level >= 2) { tp = it->second.pos + rot(o->q, m.off); tv = it->second.vel; } }  // midcourse: only as good as the shooter's track
            V3 r = tp - m.pos, v = tv - m.vel; d = std::max(1., len(r)); V3 los = r * (1 / d);
            double close = -dot(v, los), tgo = close > 50 ? d / close : std::sqrt(2 * d / 400);
            tgo = std::max(tgo, .05);
            V3 zem = r + v * tgo; zem = zem - los * dot(zem, los);
            V3 lat = zem * (3 / (tgo * tgo));
            double amax = (m.dv > 1500 ? 400 : m.dv > 0 ? 300 : 0) * (m.torp ? .5 : 1);
            if (d < 3e4) { m.weave += DT * 3.1; V3 a = norm(cross(los, std::abs(los.z) < .9 ? V3{0, 0, 1} : V3{0, 1, 0})), b = cross(los, a); if (tgo > .8) lat += (a * std::cos(m.weave) + b * std::sin(m.weave)) * (m.torp ? 25 : 110); }
            double l = len(lat); if (l > amax * .9) lat = lat * (amax * .9 / l);
            double fwd = m.dv > 1500 && close < (m.torp ? 2600 : 6500) ? std::sqrt(std::max(0., amax * amax - dot(lat, lat))) : 0;
            m.acc = lat + los * fwd;
            m.cold = m.torp && own && own->spec().torp_cold > 0 && m.age > 5 && close > 1200 && d < 1.5e4 && d > 5e3; if (m.cold) m.acc = {};          // it knows the way: engine off for the stretch where the lasers wait
        }
        m.dv -= len(m.acc) * DT; m.vel += m.acc * DT; m.pos += m.vel * DT;
        // swept test against every real ship except a fresh launcher
        for (auto& up : ships) {
            Ship& s = *up; if (!s.real() || (s.id == m.owner && m.age < 8)) continue;
            V3 a = p0 - (s.pos - s.vel * DT), b = m.pos - s.pos, d = b - a; double q = dot(d, d), u = q > 0 ? std::clamp(-dot(a, d) / q, 0., 1.) : 0;
            if (len(a + d * u) > s.spec().radius) continue;
            V3 la = unrot(s.q, a), lb = unrot(s.q, b), at;
            if (m.sham) { if (s.id == m.target && m.age > 1) m.hp = 0; break; }
            if (!s.hull.trace(la, lb, at)) {
                if (s.id != m.target || m.age < 1) continue;
                V3 off = m.off - (la + (lb - la) * std::clamp(dot(m.off - la, lb - la) / std::max(1e-9, dot(lb - la, lb - la)), 0., 1.));
                if (len(off) > 14 + s.hull.d->cell * .5) continue;                 // proximity fuse
                lb = m.off; la = lb + norm(la - lb) * (s.hull.d->cell * 2);
            } else { V3 dir = norm(lb - la); lb = at + dir * (s.hull.d->cell * 12); la = at - dir; }
            DamageResult r = s.hull.penetrate(la, lb, (m.torp ? bite(m.owner, s, m.dmg) : m.dmg) * s.spec().spaced);
            if (r.hit) applyDamage(s, r, Slug{m.id, m.owner, m.pos, m.vel, m.dmg, 0, m.torp ? 4 : 2});
            if (m.torp) shock(m, m.pos, s.id);
            m.hp = 0; break;
        }
        if (o && m.hp > 0 && o->real() && o->field > .3 && !m.bent && o->spec().field_torp > 0 && len(m.pos - o->pos) < o->spec().field_r) {   // space itself turns it aside
            m.bent = true; o->load += m.torp ? .08 : .01;
            if (rng.uni() < o->spec().field_torp * o->field) { V3 r = norm(m.pos - o->pos), v = m.vel - o->vel, side = v - r * dot(v, r); m.vel += (len(side) > 1 ? norm(side) : norm(cross(r, V3{.3, .5, .8}))) * (len(v) * .9); m.target = -1; }
        }
        if (o && m.hp > 0 && m.age > 1 && o->real() && o->in.jam && !m.lost && len(m.pos - o->pos) < 2.4e4) { m.lost = true; if (rng.uni() < (o->spec().veil > 0 ? .6 : .25) * o->hull.efficiency(Mod::Jammer)) m.target = -1; }     // seeker blinded
        if (o && !o->real() && len(m.pos - o->pos) < 600) m.hp = 0;                // flew through a phantom
    }
    std::erase_if(missiles, [](const Missile& m) { return m.hp <= 0 || m.age > 90; });
}

// A siege torpedo is worth an escort group: everything hostile near the burst is caught in it.
void World::shock(const Missile& m, V3 at, int direct) {
    Ship* own = find(m.owner); double R = own ? own->spec().torp_r : 0; if (R <= 0) return;
    events.push_back({Event::Shock, tick, m.owner, direct, -1, int(R), at, {}, 4});
    for (size_t k = 0; k < ships.size(); k++) {
        Ship& s = *ships[k]; if (!s.real() || !s.alive || s.id == m.owner || s.id == direct || (own->team && s.team == own->team)) continue;
        V3 r = s.pos - at; double d = len(r) - s.spec().radius * .5; if (d > R) continue;
        double e = m.dmg * .05 * (1 - std::max(0., d) / R); V3 dir = norm(r);      // the burst arrives as a handful of fragments through the near side
        for (int j = 0; j < 5 && s.alive; j++) {
            V3 off = rng.gauss3() * (s.hull.d->cell * 2), b = unrot(s.q, off + dir * s.spec().radius), a = unrot(s.q, off - dir * s.spec().radius);
            DamageResult q = s.hull.penetrate(a, b, e / 5); if (q.hit) applyDamage(s, q, Slug{m.id, m.owner, at, s.vel + dir * 3000, e / 5, 0, 2});
        }
    }
}

// ------------------------------------------------------------------ laser point defence
void World::defend(Ship& s) {
    s.beams.clear(); s.flakHold = false;
    if (!s.able() || s.blackout > 0 || (missiles.empty() && crafts.empty())) return;
    const Spec& S = s.spec(); const Hull& h = s.hull;
    double range = S.pd_range * (s.in.oracle ? 1.6 : 1), reach = range + S.radius;
    struct Tgt { Missile* m; V3 p; double d; int n; Craft* c = nullptr; double& hp() const { return c ? c->hp : m->hp; } uint32_t id() const { return c ? c->id : m->id; } }; std::vector<Tgt> near;
    for (auto& m : missiles) if (m.owner != s.id && m.hp > 0) {
        V3 r = m.pos - s.pos; double d = len(r);
        if (m.cold && d > 7e3) continue;
        if (S.tail > 0 && s.throttle > .4 && d < 6000 + S.radius && dot(r, s.bow()) < -.7 * d && (m.hp -= 6000 * DT) <= 0) { events.push_back({Event::Intercept, tick, s.id, m.owner, -1, 0, m.pos, m.vel, m.torp ? 4 : 2}); continue; }
        if (d < reach && dot(m.vel - s.vel, r) < 0) near.push_back({&m, unrot(s.q, r), S.pd_torp > 1 && !m.torp ? d + 2e4 : d, 0});
    }
    for (auto& c : crafts) if (c.owner != s.id && c.hp > 0 && c.state == Craft::Fly) {
        V3 r = c.pos - s.pos; double d = len(r); if (d >= reach) continue;
        Ship* o = find(c.owner); if (!o || (s.team && o->team == s.team) || !(o->alive || c.age < 60)) continue;
        near.push_back({nullptr, unrot(s.q, r), d + 3000, 0, &c});                 // missiles first
    }
    if (near.empty()) return;
    std::sort(near.begin(), near.end(), [](auto& a, auto& b) { return a.d < b.d || (a.d == b.d && a.id() < b.id()); });
    if (S.flak > 0 && !s.hot && !s.busy) for (Turret& u : s.turrets) {            // the battery leaves the enemy alone and fills the way of what is coming with splinters
        const ModuleDef& m = h.d->modules[u.module]; if (!h.mods[u.module].working()) continue;
        for (auto& t : near) if (t.m && t.hp() > 0 && len(t.p - m.center) < 11000 && dot(t.p - m.center, m.normal) > 0) {
            s.flakHold = true; if (u.charge < S.tur_j * .999 || s.ammo <= 0) break;
            u.charge = 0; s.ammo--; V3 at = t.m->pos; events.push_back({Event::Fire, tick, s.id, -1, u.module, 0, s.pos + rot(s.q, m.center + m.normal * S.pivot), norm(at - s.pos), int(S.slug_kind)});
            for (auto& q : near) if (q.m && q.hp() > 0 && len(q.m->pos - at) < 400 && (q.m->hp -= 700) <= 0) events.push_back({Event::Intercept, tick, s.id, q.m->owner, u.module, 0, q.m->pos, q.m->vel, q.m->torp ? 4 : 2});
            break;
        }
    }
    for (size_t k = 0; k < h.mods.size(); k++) {
        const ModuleDef& m = h.d->modules[k];
        if (m.type != Mod::Pd || !h.mods[k].working()) continue;
        Tgt* best = nullptr;
        for (auto& t : near) { if (t.hp() <= 0) continue; V3 r = t.p - m.center; double d = len(r); if (d < range && dot(r, m.normal) > -.05 * d && (!best || t.n < best->n)) { best = &t; if (!t.n) break; } }
        if (!best || !s.draw(S.pd_w)) continue;
        double d = len(best->p - m.center);
        best->n++; best->hp() -= S.pd_dps * (best->c ? .12 : best->m->torp ? S.pd_torp : 1) * h.mods[k].eff * (1.3 - d / range) * DT;
        s.beams.push_back({int(k), best->id()});
        if (best->c) { if (best->c->hp <= 0) events.push_back({Event::CraftLost, tick, s.id, best->c->owner, int(k), 0, best->c->pos, best->c->vel, 0}); }
        else if (best->m->hp <= 0) { events.push_back({Event::Intercept, tick, s.id, best->m->owner, int(k), 0, best->m->pos, best->m->vel, best->m->torp ? 4 : 2}); }
    }
}

// ------------------------------------------------------------------ short jump
bool World::startWarp(int id, V3 dir) {
    Ship* s = find(id); if (!s || !s->able() || !s->real() || s->spec().warp <= 0 || s->busy || s->warpT > 0 || s->warpCd > 0 || s->hot || s->blackout > 0 || s->spool > 0) return false;
    if (s->hull.efficiency(Mod::Ring) < .4 || s->energy < .6 * s->spec().cap_j) return false;
    s->warpDir = norm(dir); s->warpTo = -1; double d = s->spec().warp / 4;
    auto it = s->tracks.find(s->in.target); Ship* o = find(s->in.target);
    if (o && it != s->tracks.end() && it->second.level >= 2 && dot(s->warpDir, norm(it->second.pos - s->pos)) > .985) { s->warpTo = o->id; d = len(it->second.pos - s->pos); }
    s->warpT = s->warpFull = 4 + 4 * std::min(1., d / s->spec().warp);
    return true;
}
void World::jump(Ship& s) {
    s.warpCd = std::max(0., s.warpCd - DT);
    if (s.warpT <= 0) return;
    if (!s.able() || s.hot || s.blackout > 0 || s.hull.efficiency(Mod::Ring) < .4) { s.warpT = 0; s.warpCd = 10; events.push_back({Event::WarpFail, tick, s.id, s.id, -1, 0, {}, {}, 0}); return; }
    s.warpT -= DT;
    if (s.warpT > 0) return;
    s.warpT = 0; s.warpCd = 40;
    V3 from = s.pos, dir = s.warpDir, at = from + dir * (s.spec().warp / 4); int n = 0;
    auto it = s.tracks.find(s.warpTo); Ship* o = find(s.warpTo);
    if (o && it != s.tracks.end() && it->second.level >= 2) {                     // beside the target and already moving with it
        V3 r = it->second.pos - from; double d = len(r), stop = s.spec().radius + o->spec().radius + 1.6e4; dir = norm(r); n = 1;
        at = from + dir * std::min(s.spec().warp, d - stop); if (d - stop < s.spec().warp) s.vel = it->second.vel;
    }
    for (int k = 0; k < 20; k++) { bool clear = true; for (auto& q : ships) if (q->id != s.id && q->real() && len(q->pos - at) < s.spec().radius + q->spec().radius + 1500) clear = false; if (clear) break; at += V3{0, 0, 4000}; }
    s.pos = at; s.energy = std::max(0., s.energy - .6 * s.spec().cap_j); s.heat += .3 * s.spec().heat_j; s.field = 0;
    for (auto& q : ships) if (q->id != s.id && q->real()) { auto t = q->tracks.find(s.id); if (t != q->tracks.end()) { t->second.sol = t->second.partQ = 0; t->second.rangeQ = std::min(t->second.rangeQ, .3); } }
    for (auto& m : missiles) if (m.target == s.id && len(m.pos - at) > 3e4) m.target = -1;                 // nothing that was chasing us can follow
    events.push_back({Event::Warp, tick, s.id, s.id, -1, n, from, at, 0});
}

// ------------------------------------------------------------------ distortion field
void World::bend(Slug& g) {
    for (auto& up : ships) {
        Ship& s = *up; double R = s.spec().field_r;
        if (g.owner == s.id || R <= 0 || (!(g.push > 0) && (s.field < .05 || s.window > 0))) continue;     // a heavy shot keeps the push it got even while the field falls
        V3 r = g.pos - s.pos, v = g.vel - s.vel; double d = len(r);
        if (d > R || dot(r, v) >= 0) continue;
        V3 vh = norm(v), ax = s.bow(), c = cross(ax, vh);
        // push past the thin side of the hull
        V3 dir = len(c) > .3 ? norm(c) : norm(r - vh * dot(r, vh) + ax * 1e-3);
        V3 near = r - vh * dot(r, vh);
        if (len(c) > .3 && (std::abs(dot(near, dir)) > 5 ? dot(near, dir) < 0 : g.id & 1)) dir = dir * -1.;
        if (Ship* o = find(g.owner); o && !g.bent && g.spinal == 1 && s.spec().turnback > 0 && s.field > .5 && s.backCd <= 0) {      // all the way round
            double sp = len(v) * .8, T = len(o->pos - g.pos) / sp; g.vel = s.vel + norm(o->pos + (o->vel - s.vel) * T - g.pos) * sp;
            g.owner = s.id; g.energy = std::min(g.energy * .5, 2000.); g.age = 0; g.bent = true; s.field = 0; s.collapse = s.backCd = 90; continue;
        }
        if (!g.bent && g.spinal == 1) g.push = s.field * 60000;                     // the whole field goes into one shove
        g.vel += dir * (std::max(g.push, s.field * 6000) * DT);
        if (!g.bent) { g.bent = true; s.load += g.energy / 9000 / std::max(.3, s.field); s.heat += std::min(g.energy * 3e9, s.spec().field_heat * s.spec().heat_j); }
    }
}

// ------------------------------------------------------------------ nano foundry
void World::grow(Ship& s) {
    s.eating = -1; if (s.lame > 0) { s.grown = 0; return; } jury(s); if (tick % 30 == 0) { s.led = false; if (s.team) for (auto& o : ships) s.led |= o->id != s.id && o->team == s.team && o->able() && o->real() && o->spec().lead > 0 && o->blackout <= 0 && len(o->pos - s.pos) < o->spec().lead; }
    if (s.spec().mend > 0 && s.team && tick % 30 == 0 && !s.hot && s.blackout <= 0 && s.matter > 0 && s.hull.efficiency(Mod::Foundry) > 0) for (auto& o : ships) if (o->id != s.id && o->team == s.team && o->real() && o->alive && len(o->pos - s.pos) < s.spec().mend) {      // a dock that flies: friends within reach
        double e = s.hull.efficiency(Mod::Foundry); int gone = 0; for (size_t i = 0; i < o->hull.hp.size(); i++) gone += o->hull.hp[i] <= 0 && o->hull.d->type[i] != Mod::Empty; int n = std::min(gone, int(std::ceil(6 * e)));
        if (gone && s.draw(.15 * s.spec().reactor_w * .5)) { mend(*o, n, .02 * e); s.matter = std::max(0., s.matter - n / 1800.); s.heat += .001 * s.spec().heat_j; s.helped = o->id; break; }
    }
    Hull& h = s.hull; const Design& D = *h.d; double eff = h.efficiency(Mod::Foundry); bool cells = false;
    if (eff <= 0) {                                                             // cut off from the reactors: internal cells still feed one line, wiring first
        for (size_t k = 0; k < h.mods.size(); k++) if (D.modules[k].type == Mod::Foundry && h.mods[k].eff > 0) { eff = .3; cells = true; break; }
    }
    if (eff <= 0) { s.grown = 0; return; }
    for (auto& o : ships) if (o->real() && !o->alive && o->id != s.id && s.matter < 1 && len(o->pos - s.pos) < 1e5) { s.eating = o->id; s.matter = std::min(1., s.matter + .02 * eff * DT); break; }
    if (!s.in.nano || s.hot || s.blackout > 0) { s.grown = 0; return; }
    s.growT -= DT;
    if (s.growT > 0) return;
    s.growT = .5 / s.spec().nano_k;
    if (s.matter <= 0) { s.grown = 0; return; }
    V3 core; for (auto& m : D.modules) if (m.type == Mod::Core) core = m.center;
    struct C { double score; int i; }; std::vector<C> c; bool healing = false;
    for (int i = 0; i < D.count(); i++) {
        if (D.type[i] == Mod::Empty) continue;
        if (h.alive(i)) { double f = h.full(i); if (h.hp[i] < f) { h.hp[i] = float(std::min(f, h.hp[i] + f * .035)); healing = true; } continue; }
        int k[3]; D.coords(i, k); bool edge = false;
        for (int a = 0; a < 3 && !edge; a++) for (int b : {-1, 1}) { int e[3] = {k[0], k[1], k[2]}; e[a] += b; if (D.inside(e) && h.alive(D.idx(e[0], e[1], e[2]))) edge = true; }
        if (edge) c.push_back({len(D.pos(i) - core) - (D.type[i] == Mod::Conduit ? 3000 : D.owner[i] >= 0 ? 1500 : 0), i});
    }
    s.grown = int(c.size());
    if (c.empty() && !healing) return;
    if (!cells && !s.draw((c.empty() ? .1 : .6) * s.spec().reactor_w * .5)) return;             // power is drawn in bursts
    s.heat += .004 * s.spec().heat_j;
    size_t n = std::min(c.size(), size_t(std::ceil(4 * eff)));
    std::partial_sort(c.begin(), c.begin() + n, c.end(), [](auto& a, auto& b) { return a.score < b.score || (a.score == b.score && a.i < b.i); });
    for (size_t k = 0; k < n; k++) { h.hp[c[k].i] = float(h.full(c[k].i) * .12); s.matter = std::max(0., s.matter - 1. / 900); }
    if (n) { DamageResult r; h.refresh(r); }
}

// ------------------------------------------------------------------ phantom fleet
void World::firePhantoms(int id) {
    Ship* s = find(id);
    if (s && s->able() && s->real() && s->phantomCd <= 0 && !s->hot && s->blackout <= 0 && s->energy > .3 * s->spec().cap_j && s->hull.efficiency(Mod::Decoy) > 0) s->phantomReq = true;
}
void World::spawnPhantoms() {
    for (size_t i = 0; i < ships.size(); i++) {
        Ship& s = *ships[i];
        if (!s.phantomReq) continue;
        const Spec& S = s.spec(); const int N = std::max(1, int(S.phantom_n)); const double keep = S.phantom_keep, life = S.phantom_t * (keep > 0 ? s.hull.efficiency(Mod::Decoy) : 1);     // one small projector alone holds the picture half as long
        s.phantomReq = false; s.phantomCd = S.phantom_cd; s.energy -= .3 * S.cap_j; s.heat += .1 * S.heat_j;
        std::vector<int> al{s.alias};
        for (int k = 0; k < N; k++) {
            auto p = std::make_unique<Ship>((*ids)++, s.name, s.hull.d);
            p->hull = s.hull; p->pos = s.pos; p->vel = s.vel; p->q = s.q; p->phantomOf = s.id; p->ttl = p->ttl0 = life; p->cls = s.cls; p->team = s.team; p->in.radar = true; p->alias = p->id; p->bot = false;
            double a = 2 * M_PI / N * k + rng.uni(); p->drift = rot(s.q, V3{(rng.uni() - .5) * 700, std::cos(a) * 1400, std::sin(a) * 1400});
            al.push_back(p->alias); ships.push_back(std::move(p));
        }
        for (int k = N; k > 0; k--) std::swap(al[k], al[int(rng.uni() * (k + 1)) % (k + 1)]);
        s.alias = al[0]; const size_t first = ships.size() - N; for (int k = 0; k < N; k++) ships[first + k]->alias = al[k + 1];
        for (auto& o : ships) if (o->id != s.id && o->real()) {                         // every lock on the real one is lost in the flash, or at least blurred
            auto t = o->tracks.find(s.id);
            if (t != o->tracks.end()) {
                t->second.sol *= keep; t->second.partQ = 0; if (keep <= 0) t->second.rangeQ = std::min(t->second.rangeQ, .3);
                Track c = t->second; for (int k = 0; k < N; k++) { Ship& p = *ships[first + k]; c.id = p.id; c.err = rng.gauss3(); c.look = 0; o->tracks[p.id] = c; }     // several contacts, all known equally well
            }
            if (keep <= 0 && o->in.target == s.id) { int k = int(rng.uni() * (N + 1)) % (N + 1); o->in.target = !o->bot ? -1 : k ? ships[first + k - 1]->id : s.id; o->in.part = -1; }
        }
        for (auto& m : missiles) if (m.target == s.id) m.target = ships[first + m.id % N]->id;
        events.push_back({Event::Phantom, tick, s.id, s.id, -1, N, {}, {}, 0});
    }
    std::vector<int> gone;
    for (auto& up : ships) if (!up->real()) {
        Ship& p = *up; Ship* o = find(p.phantomOf); p.ttl -= DT;
        if (!o || !o->able() || p.ttl <= 0) { gone.push_back(p.id); continue; }
        double k = std::min(1., (p.ttl0 - p.ttl) / 14); V3 v = o->vel + p.drift * (k < 1 ? 1. : .06);
        p.acc = o->acc; p.vel = v; p.pos += v * DT; p.q = o->q; p.w = o->w; p.throttle = o->throttle; p.heat = o->heat; p.field = o->field; p.turrets = o->turrets;
    }
    for (int g : gone) remove(g);
}

// ------------------------------------------------------------------ predictive core
void World::predict(const Ship& o, double T, V3& p, Q4& q) const {
    p = o.pos; q = o.q; V3 v = o.vel, body = unrot(o.q, o.acc); double w = len(o.w); const double h = .1;
    for (double t = 0; t < T; t += h) { if (w > 1e-9) q = normq(q * axisAngle(o.w, w * h)); v += rot(q, body) * h; p += v * h; }
}
std::vector<Threat> World::threats(const Ship& s) const {
    std::vector<Threat> r; double R = s.spec().radius;
    auto test = [&](V3 pos, V3 vel, int kind) {
        V3 a = pos - s.pos, v = vel - s.vel; double q = dot(v, v); if (q < 1) return;
        double t = -dot(a, v) / q; if (t < 0 || t > 14 || len(a + v * t) > R) return;
        double sp = std::sqrt(q), t0 = std::max(0., t - R / sp), t1 = t + R / sp; V3 at;
        if (s.hull.trace(unrot(s.q, a + v * t0), unrot(s.q, a + v * t1), at)) r.push_back({at, t, kind});
    };
    for (auto& g : slugs) if (g.owner != s.id && r.size() < 48) test(g.pos, g.vel, g.spinal);
    for (auto& m : missiles) if (m.target == s.id && m.owner != s.id && r.size() < 48) { double d = len(s.pos - m.pos), c = std::max(200., len(m.vel - s.vel)); if (d < 14 * c) r.push_back({m.off, d / c, 2}); }
    return r;
}
