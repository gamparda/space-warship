// The first officer: runs the ship while the captain is busy, for instance walking about inside.
// Rules: the captain's hand always wins, course and speed stay as ordered except for a short dodge,
// and what costs the ship dearly (spinal gun, jump) is left to the captain.
#include "world.h"

void World::order(Ship& s, bool on) {
    if (on == s.xo) return;
    s.xo = on; s.xoHand.fill(-1e9); s.xoWait.fill(0); s.xoPick = -1;
    if (on) { s.xoMine = 0; return; }
    bool* sw[] = {&s.in.field, &s.in.inertia, &s.in.nano, &s.in.oracle, &s.in.jam};       // what the officer switched on is switched off again; radar and guns stay
    for (int k = 0; k < 5; k++) if (s.xoMine >> k & 1) *sw[k] = false;
    if (s.xoThr >= 0) s.in.throttle = s.xoThr;
    s.xoMine = 0; s.xoThr = -1;
}

void World::touch(Ship& s, int what) {                                           // the captain did this personally
    s.xoHand[what] = tick * DT;
    if (what < Ship::XRadar) s.xoMine &= ~(1 << what);
    if (what == Ship::XThrottle) s.xoThr = -1;
}

void World::officer(Ship& s) {
    if (!s.xo || !s.able() || s.bot) return;
    const Spec& S = s.spec(); const Hull& h = s.hull; const double now = tick * DT, heat = s.h();
    auto say = [&](int what, int v) { s.xoSay.push_back({what, v}); };
    auto free = [&](int what, double hold) { return now - s.xoHand[what] > hold; };
    auto set = [&](int what, bool& sw, bool want) {                               // no switching back and forth
        s.xoWait[what] = std::max(0., s.xoWait[what] - DT);
        if (sw != want && s.xoWait[what] <= 0 && free(what, 30)) { sw = want; s.xoWait[what] = want ? 4 : 1.5; s.xoMine = want ? s.xoMine | 1 << what : s.xoMine & ~(1 << what); say(what, want); }
    };
    if (s.fuse > 0 && s.fuse < 1.5) s.in.eject = true;
    if (s.blackout > 0 || s.fit(FServer, 0) == 0) return;                        // the computers are down

    if (!s.in.radar && free(Ship::XRadar, 1e8)) { s.in.radar = true; say(Ship::XRadar, 1); }
    if (free(Ship::XGuns, 1e8)) {                                                // cease fire rather than cook the ship
        bool want = s.in.weaponsFree ? heat < .93 : heat < .75; if (want != s.in.weaponsFree) { s.in.weaponsFree = want; say(Ship::XGuns, want); }
    }
    // what is coming at us
    auto L = dangers(s); double shot = 99, torp = 99, slug = 99; int from = -1, inbound = 0;
    for (auto& d : L) { if (d.kind == 3) torp = std::min(torp, d.t), slug = std::min(slug, d.t); else if (d.kind == 2) torp = std::min(torp, d.t); else if (d.t < shot) { shot = d.t; if (d.kind == 0) from = d.from; } if (d.kind == 1) slug = std::min(slug, d.t); }
    for (auto& m : missiles) inbound += m.target == s.id && m.owner != s.id && len(m.pos - s.pos) < 6e4;
    bool alarm = shot < 90 || torp < 60 || inbound > 3; if (alarm) s.xoCalm = 0; else s.xoCalm += DT;

    // target: the captain's choice stands while it lives; otherwise whoever is about to shoot, then the nearest
    auto good = [&](int i) { Ship* o = find(i); auto t = s.tracks.find(i); return o && o->alive && !o->doomed() && i != s.id && t != s.tracks.end() && t->second.level > 0 && !t->second.fake && !(s.team && o->team == s.team); };
    bool mine = s.in.target < 0 || s.in.target == s.xoPick;
    if (!good(s.in.target) || (mine && tick % 60 == 0)) {
        int best = -1; double b = 1e18;
        for (auto& [i, t] : s.tracks) if (good(i)) { double d = t.level >= 2 ? len(t.pos - s.pos) : 4e5; if (i == s.in.target) d *= .6; if (i == from) d *= .3; if (d < b || (d == b && i < best)) { b = d; best = i; } }
        if (best != s.in.target) { s.in.target = best; s.in.part = -1; s.xoPick = best; if (best >= 0) say(Ship::XTarget, best); }
    }
    auto it = s.tracks.find(s.in.target); const Track* t = it == s.tracks.end() ? nullptr : &it->second;
    // the bow follows it, a few seconds after the captain has let go of the helm
    if (s.in.up || s.in.right) s.xoHand[Ship::XHelm] = now;
    if (t && !s.busy && !s.in.match && !s.in.gun && free(Ship::XHelm, 6)) { s.in.gun = true; s.in.manual = false; say(Ship::XHelm, 1); }
    double off = t && s.in.gun ? std::acos(std::clamp(dot(s.bow(), norm(t->level >= 2 ? t->pos - s.pos : t->bearing)), -1., 1.)) : 0;

    if (slug < 5 && S.dash > 1 && s.dashCd <= 0 && !s.in.match && heat < .7 && free(Ship::XThrottle, 5) && dash(s)) say(Ship::XDash, 1);
    // a slug is already flying to where we would have been: change speed at the last moment that still counts
    if (slug < 20 && !s.busy && s.xoThr < 0 && !s.in.match && s.warpT <= 0 && free(Ship::XThrottle, 5)) { s.xoThr = s.in.throttle; s.in.throttle = s.in.throttle > .5 ? 0 : 1; say(Ship::XThrottle, 1); }
    else if (s.xoThr >= 0 && slug > 90) { s.in.throttle = s.xoThr; s.xoThr = -1; }

    // equipment, only what is on board
    if (tick % 60 == 0) { s.xoHurt = false; for (size_t i = 0; i < h.hp.size() && !s.xoHurt; i++) s.xoHurt = h.hp[i] <= 0 && h.d->type[i] != Mod::Empty; }
    if (S.field_r > 0 && S.field_auto <= 0 && h.efficiency(Mod::Ring) > .3) set(Ship::XField, s.in.field, shot < 6 && heat < .85 && s.spool <= 0);
    if (h.efficiency(Mod::Coil) > .2) set(Ship::XInertia, s.in.inertia, s.in.inertia ? off > .12 && s.debt < .6 && heat < .8 : off > .6 && s.debt < .25 && heat < .6);
    if (h.efficiency(Mod::Foundry) > 0) set(Ship::XNano, s.in.nano, s.xoHurt && s.matter > .02 && heat < (s.in.nano ? .85 : .7));
    if (h.efficiency(Mod::Oracle) > 0) set(Ship::XOracle, s.in.oracle, s.xoCalm < (s.in.oracle ? 5 : .1) && heat < (s.in.oracle ? .8 : .6));
    if (S.jam_r > 0 && h.efficiency(Mod::Jammer) > 0) set(Ship::XJam, s.in.jam, s.xoCalm < (s.in.jam ? 8 : .1) && heat < (s.in.jam ? .85 : .7));
    if (alarm && s.phantomCd <= 0 && s.spool <= 0 && !s.phantomReq) { firePhantoms(s.id); if (s.phantomReq) say(Ship::XPhantom, 1); }
    if (S.craft > 0 && s.xoWait[Ship::XWing] <= 0 && free(Ship::XWing, 40)) {          // the craft: out when there is somebody to fly at, half of them near the ship while something is on its way
        int raid = inbound; for (auto& c : crafts) if (Ship* o = find(c.owner); o && o->id != s.id && !(s.team && o->team == s.team) && len(c.pos - s.pos) < 5e4) raid++;
        bool prey = s.in.weaponsFree && quarry(s); int want = raid > 14 ? 2 : prey ? raid > 2 ? 3 : 1 : raid > 0 ? 2 : 0;
        if (want != s.in.wing) { s.in.wing = want; s.xoWait[Ship::XWing] = 8; say(Ship::XWing, want); }
    } else s.xoWait[Ship::XWing] = std::max(0., s.xoWait[Ship::XWing] - DT);
    // answer with what reloads by itself
    if (t && t->level >= 3 && t->sol > .7 && !t->fake && s.in.weaponsFree && heat < .85) {
        double d = len(t->pos - s.pos);
        if (s.missiles > 0 && s.mReload <= 0 && s.queued <= 0 && d < 1.5e5) { fireMissiles(s.id); if (s.queued > 0) say(Ship::XMissile, s.queued); }
        if (S.torp_dmg > 0 && s.tReload <= 0 && s.torpedoes() > 0 && d < S.best_hi && !s.in.torpedo) { s.in.torpedo = true; say(Ship::XTorp, s.torpedoes()); }
    }
}
