// Authoritative server: 60 Hz simulation, 20 Hz snapshots. Each client is told only what its sensors know.
#include "ws.h"
#include <algorithm>
#include <chrono>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <memory>
#include <set>
#include <sstream>
#include "refit.h"
#include "world.h"

using Clock = std::chrono::steady_clock;
static std::string fmt(const char* f, ...) {
    char b[1024]; va_list a; va_start(a, f); int n = vsnprintf(b, sizeof b, f, a); va_end(a);
    return std::string(b, std::clamp(n, 0, int(sizeof b) - 1));
}
static std::string v3(V3 v, int p = 1) { return fmt("[%.*f,%.*f,%.*f]", p, v.x, p, v.y, p, v.z); }
static std::string q4(Q4 q) { return fmt("[%.5f,%.5f,%.5f,%.5f]", q.w, q.x, q.y, q.z); }
static std::string clean(std::string s) {
    std::string r;
    for (unsigned char c : s) if (c >= 0x80 || isalnum(c) || c == ' ' || c == '-' || c == '_') r += char(c);
    r = r.substr(0, 24);
    // never cut a UTF-8 sequence in half: verify, otherwise fall back to ASCII
    for (size_t i = 0; i < r.size();) {
        unsigned char c = r[i]; int n = c < 0x80 ? 0 : (c >= 0xC2 && c < 0xE0) ? 1 : (c >= 0xE1 && c <= 0xEF && !(c == 0xED && i + 1 < r.size() && uint8_t(r[i + 1]) >= 0xA0)) ? 2 : -1;
        bool ok = n >= 0 && i + n < r.size();
        for (int k = 1; ok && k <= n; k++) ok = (uint8_t(r[i + k]) & 0xC0) == 0x80;
        if (!ok) { r.resize(i); break; }
        i += n + 1;
    }
    return r.empty() ? "Captain" : r;
}

struct Player { Conn c; int ship = -1, cls = 0, alias = -1; bool delta = false; std::map<int, uint32_t> sent; std::map<int, std::vector<uint8_t>> last; std::set<int> knows; int budget = 30; };

struct Server {
    World w; std::vector<std::shared_ptr<const Design>> designs; std::vector<std::string> designMsg; std::string web; int foe = 0; bool solo = false; Refit refit; BigRefit big;
    static constexpr int REFIT = 4;                                              // classes: 0 cruiser as delivered, 1 titan, 2 raider, 3 lancer, then 4 + refit code
    static constexpr int BIG = REFIT + Refit::COUNT, ALL = BIG + BigRefit::COUNT;    // and the refits of the 8 km ship after those
    static bool isBig(int c) { return c == 1 || c >= BIG; }
    int bigClass(int code) { if (code < 0 || code >= BigRefit::COUNT) return 1; int c = BIG + code; if (!designs[c]) { designs[c] = big.make(code); makeDesign(c); } return c; }
    std::vector<std::unique_ptr<Player>> ps; Sock ls = INVALID_SOCKET; int bots = 1, port = 8080; bool lan = false;
    explicit Server(uint64_t seed) : w(seed) {}

    V3 place(V3& face) {
        // 30-45 km ring around the battle centre, as far as possible from everyone else
        bool big = false; for (auto& s : w.ships) big |= isBig(s->cls);
        double a = w.rng.uni() * 6.2831853, r = (big ? 4.5e4 : 3e4) + w.rng.uni() * 1.5e4, h = (w.rng.uni() - .5) * 1.5e4;
        V3 best{std::cos(a) * r, std::sin(a) * r, h}; double bd = -1;
        for (int i = 0; i < 12; i++) {
            double b = a + i * .5236; V3 p{std::cos(b) * r, std::sin(b) * r, h}; double d = 1e18;
            for (auto& s : w.ships) if (s->alive) d = std::min(d, len(s->pos - p));
            if (d > bd) { bd = d; best = p; }
        }
        face = norm(-best); return best;
    }
    int refitClass(int code) {                                                   // built the first time somebody flies it
        if (code <= 0 || code >= Refit::COUNT) return 0;
        int c = REFIT + code; if (!designs[c]) { designs[c] = refit.make(code); makeDesign(c); }
        return c;
    }
    void fillBots() {
        int humans = 0, have = 0; for (auto& p : ps) humans += p->ship >= 0; for (auto& s : w.ships) have += s->bot;
        int want = humans ? bots : 0;
        while (have < want) {
            static const int GROUP[6] = {2, 3, 2, 2, 3, 2}; int c = foe == 2 ? bots > 6 ? have % 8 == 3 ? 3 : 2 : GROUP[have % 6] : foe; botNo++;      // strike group: raiders and lancers
            V3 f, p = place(f); if (c == 3) p = p * 1.9;
            if (c == 0 && bots > 1) { static const std::array<int, 4> PRE[4] = {{0, 1, 0, 3}, {1, 0, 1, 0}, {2, 2, 3, 1}, {3, 1, 3, 2}}; c = refitClass(Refit::code(PRE[botNo % 4])); }       // a lone cruiser is the plain one, a group is mixed
            int id = w.spawn(c == 2 ? "공격함-" + std::to_string(botNo) : c == 3 ? "주포함-" + std::to_string(botNo) : "BOT-" + std::to_string(botNo), designs[c], p, f, true); w.find(id)->cls = c; have++; }
        bool big = false; for (auto& p : ps) big |= p->ship >= 0 && isBig(p->cls);
        for (auto& s : w.ships) if (s->bot) s->team = big || foe == 2 ? 1 : 0;                // against a titan the bots hunt as a pack
        if (!humans) w.ships.clear(), w.slugs.clear(), w.missiles.clear();
    }
    int botNo = 0; std::map<int, double> farFor;

    // what the refit screen compares, worked out by the same code that flies the ship
    static std::string stats(std::shared_ptr<const Design> d) {
        Ship s(0, "", d); const Spec& S = d->spec; const Hull& h = s.hull; V3 cap;
        for (size_t k = 0; k < h.mods.size(); k++) if (d->modules[k].type == Mod::Rcs) { V3 r = d->modules[k].center - h.com; cap += V3{0, std::hypot(r.x, r.z), std::hypot(r.x, r.y)} * S.rcs_n; }
        double al = .6 * std::min(cap.y / h.inertia.m[1][1], cap.z / h.inertia.m[2][2]), tip = std::sqrt(G0 / S.tip), ang = M_PI / 2, turn = al * ang < tip * tip ? 2 * std::sqrt(ang / al) : ang / tip + tip / al;
        double need = S.radar_w * (1 + .1 * (S.locks - 1)) + s.turrets.size() * S.tur_w, shots = std::min(s.turrets.size() * S.tur_w, std::max(0., s.power() - S.radar_w)) / S.tur_j;
        double main = S.torp_dmg > 0 ? s.torpedoes() * S.torp_dmg : h.efficiency(Mod::Spinal) > 0 ? S.spin_dmg : 0;
        return fmt("{\"mass\":%.0f,\"g\":%.2f,\"turn\":%.1f,\"power\":%.2f,\"need\":%.2f,\"cool\":%.2f,\"heat\":%.2f,\"guns\":%.0f,\"main\":%.0f,\"tur\":%d,\"pd\":%d,\"locks\":%.0f,\"mis\":%.0f}", h.mass / 1e6, s.thrustMax() / h.mass / G0, turn, s.power() / 1e9, need / 1e9, S.rad_w * 1.4 / 1e9, (S.eng_heat + .5 * std::min(need, s.power())) / 1e9, shots * S.slug_dmg, main, int(s.turrets.size()), int(std::count_if(d->modules.begin(), d->modules.end(), [](auto& m) { return m.type == Mod::Pd; })), S.locks, h.efficiency(Mod::Launcher) > 0 ? S.m_ammo : 0);
    }
    void makeDesign(int c) {
        const Design& D = *designs[c]; const Spec& S = D.spec; std::string opt; if (c >= BIG) { for (int x : BigRefit::choices(c - BIG)) opt += (opt.empty() ? "" : ",") + std::to_string(x); } else if (!isBig(c)) for (int x : Refit::choices(c >= REFIT ? c - REFIT : 0)) opt += (opt.empty() ? "" : ",") + std::to_string(x); auto has = [&](Mod t) { for (auto& m : D.modules) if (m.type == t) return true; return false; };
        designMsg.resize(designs.size()); std::string& designMsg = this->designMsg[c]; std::string cells(D.count(), '0');
        for (int i = 0; i < D.count(); i++) cells[i] = char('a' + int(D.type[i]));
        std::string own = "[";
        for (int i = 0; i < D.count(); i++) own += (i ? "," : "") + std::to_string(D.owner[i]);
        designMsg = fmt("{\"t\":\"design\",\"c\":%d,\"name\":\"%s\",\"n\":[%d,%d,%d],\"cell\":%.1f,\"bow\":%.0f,\"radius\":%.0f,\"pivot\":%.1f,\"muzzle\":%.0f,\"spool\":%.1f,\"salvo\":%.0f,\"tech\":%d,\"k\":%d,\"opt\":[%s],\"has\":{\"field\":%d,\"inertia\":%d,\"nano\":%d,\"phantom\":%d,\"oracle\":%d,\"warp\":%d,\"spinal\":%d,\"torp\":%d,\"jam\":%d,\"mis\":%d},\"trm\":%.0f,\"pcm\":%.0f,\"band\":[%.0f,%.0f],\"auto\":%d,\"stat\":%s,\"warp\":%.0f,\"reach\":%.0f,\"cells\":\"", c, D.name.c_str(), D.n[0], D.n[1], D.n[2], D.cell, S.bow, S.radius, S.pivot, S.muzzle, S.spin_spool, S.m_salvo, int(has(Mod::Coil)), isBig(c) ? 1 : c >= REFIT ? 0 : c, opt.c_str(), int(has(Mod::Ring) && S.field_r > 0), int(has(Mod::Coil)), int(has(Mod::Foundry)), int(has(Mod::Decoy)), int(has(Mod::Oracle)), int(S.warp > 0), int(has(Mod::Spinal)), int(S.torp_dmg > 0), int(S.jam_r > 0), int(has(Mod::Launcher)), S.torp_reload, S.phantom_cd, S.best_lo, S.best_hi, int(S.field_auto > 0), stats(designs[c]).c_str(), S.warp, S.slug_v * 15) + cells + "\",\"owner\":" + own + "],\"mods\":[";
        for (size_t k = 0; k < D.modules.size(); k++) { auto& m = D.modules[k]; designMsg += fmt("%s{\"name\":\"%s\",\"type\":\"%s\",\"c\":", k ? "," : "", m.name.c_str(), info(m.type).name) + v3(m.center) + ",\"n\":" + v3(m.normal, 3) + "}"; }
        designMsg += "]";
        if (c >= BIG) {                                                          // what the shipyard took off: holes in the skin, and bare turret rings
            const Design& B = *designs[1]; std::string g, t; for (int i = 0; i < D.count(); i++) if (B.type[i] != Mod::Empty && D.type[i] == Mod::Empty) g += (g.empty() ? "" : ",") + std::to_string(i);
            for (auto& m : B.modules) if (m.type == Mod::Turret && std::none_of(D.modules.begin(), D.modules.end(), [&](auto& q) { return q.name == m.name; })) t += (t.empty() ? "[" : ",[") + v3(m.center) + "," + v3(m.normal, 3) + "]";
            designMsg += ",\"gone\":[" + g + "],\"bare\":[" + t + "]";
        }
        designMsg += "}";
    }
    static std::string mask(const Ship& s) {
        static const char* H = "0123456789abcdef"; std::string r; int n = int(s.hull.hp.size());
        for (int i = 0; i < n; i += 4) { int v = 0; for (int k = 0; k < 4; k++) if (i + k < n && s.hull.alive(i + k)) v |= 1 << k; r += H[v]; }
        return fmt("{\"t\":\"mask\",\"i\":%d,\"c\":%d,\"ver\":%u,\"b\":\"", s.alias, s.cls, s.hull.version) + r + "\"}";
    }
    static std::string mods(const Ship& s) {
        std::string r = "["; for (size_t k = 0; k < s.hull.mods.size(); k++) r += fmt("%s[%.2f,%d]", k ? "," : "", s.hull.mods[k].eff, int(s.hull.mods[k].powered)); return r + "]";
    }

    void snapshot(Player& p) {
        Ship* s = w.find(p.ship); if (!s) return;
        auto sync = [&](Ship& o) {
            if (p.knows.insert(o.cls).second) p.c.text(designMsg[o.cls]);
            auto& v = p.sent[o.alias]; if (v == o.hull.version) return;
            v = o.hull.version;
            if (!p.delta) { p.c.text(mask(o)); return; }
            auto& L = p.last[o.alias]; int n = int(o.hull.hp.size()), k = 0; bool full = int(L.size()) != n; std::string f;
            if (full) L.assign(n, 0);
            for (int i = 0; i < n; i++) { uint8_t a = o.hull.alive(i); if (a != L[i]) { L[i] = a; if (!full && ++k <= 4000) f += (k > 1 ? "," : "") + std::to_string(i); } }
            if (full || k > 4000) p.c.text(mask(o)); else if (k) p.c.text(fmt("{\"t\":\"flip\",\"i\":%d,\"ver\":%u,\"f\":[", o.alias, v) + f + "]}");
        };
        if (p.alias != s->alias) {                                                // our own number changed with the phantoms: same hull, no need to resend
            if (p.alias >= 0) { p.sent[s->alias] = p.sent[p.alias]; p.last[s->alias] = std::move(p.last[p.alias]); p.sent.erase(p.alias); p.last.erase(p.alias); }
            p.alias = s->alias;
        }
        sync(*s); const Spec& S = s->spec();
        std::string j = fmt("{\"t\":\"s\",\"k\":%llu,\"me\":{\"i\":%d,\"p\":", (unsigned long long)w.tick, s->alias) + v3(s->pos, 2) + ",\"v\":" + v3(s->vel, 2) + ",\"q\":" + q4(s->q) + ",\"w\":" + v3(s->w, 5);
        j += fmt(",\"e\":%.3f,\"em\":%.3f,\"thr\":%.3f,\"g\":%.3f,\"gm\":%.3f,\"spool\":%.2f,\"dark\":%.2f,\"ammo\":%d,\"alive\":%d,\"dead\":%.1f,\"kills\":%d,\"tgt\":%d,\"part\":%d,\"radar\":%d,\"free\":%d,\"match\":%d,\"gun\":%d,\"gerr\":%.6f,\"steer\":%.2f,\"tur\":[",
                 s->energy / S.cap_j, s->energyMax() / S.cap_j, s->throttle, len(s->acc) / G0, s->thrustMax() / s->hull.mass / G0, s->spool, s->blackout, s->ammo, int(s->alive), s->deadFor, s->kills, aliasOf(s->in.target), s->in.part, int(s->in.radar), int(s->in.weaponsFree), int(s->in.match), int(s->in.gun), s->gunErr, s->steer());
        for (size_t k = 0; k < s->turrets.size(); k++) { auto& t = s->turrets[k]; j += fmt("%s[%d,%.3f,%.3f,%.2f,%d,%d,%d,%d]", k ? "," : "", t.module, t.az, t.el, t.charge / S.tur_j, int(t.inArc), int(t.onTarget), int(t.blocked), aliasOf(t.target)); }
        j += fmt("],\"c\":%d,\"heat\":%.3f,\"hot\":%d,\"mis\":%d,\"mrl\":%.1f,\"que\":%d,\"fld\":%.2f,\"load\":%.2f,\"col\":%.1f,\"win\":%.2f,\"debt\":%.3f,\"mat\":%.3f,\"grown\":%d,\"eat\":%d,\"pcd\":%.0f,\"field\":%d,\"inertia\":%d,\"nano\":%d,\"oracle\":%d",
                 s->cls, s->h(), int(s->hot), s->missiles, s->mReload, s->queued, s->field, s->load, s->collapse, s->window, s->debt, s->matter, s->grown, aliasOf(s->eating), s->phantomCd, int(s->in.field), int(s->in.inertia), int(s->in.nano), int(s->in.oracle));
        j += fmt(",\"wt\":%.2f,\"wf\":%.2f,\"wcd\":%.1f,\"wto\":%d,\"man\":%d,\"nl\":%d,\"nc\":%d", s->warpT, s->warpFull, s->warpCd, s->warpT > 0 ? aliasOf(s->warpTo) : -1, int(s->in.manual), int(s->locks.size()), s->channels());
        j += fmt(",\"trl\":%.1f,\"trn\":%d,\"fuse\":%.2f,\"jam\":%d,\"xo\":%d", s->tReload, s->torpedoes(), s->fuse, int(s->in.jam), int(s->xo));
        j += ",\"dgr\":["; { bool f0 = true; for (auto& d : w.dangers(*s)) { j += fmt("%s{\"k\":%d,\"i\":%d,\"t\":%.2f,\"n\":%d,\"m\":%d,\"b\":", f0 ? "" : ",", d.kind, aliasOf(d.from), d.t, d.count, d.part) + v3(d.dir, 4) + "}"; f0 = false; } } j += "]";
        j += ",\"mods\":" + mods(*s);
        if (s->in.oracle) {                                                      // seconds ahead: incoming fire on our hull, and where the target will be
            j += ",\"inc\":["; bool f1 = true;
            for (auto& h : w.threats(*s)) { j += fmt("%s[%.0f,%.0f,%.0f,%.2f,%d]", f1 ? "" : ",", h.at.x, h.at.y, h.at.z, h.t, h.kind); f1 = false; }
            j += "]"; Ship* o = w.find(s->in.target); auto t = s->tracks.find(s->in.target);
            if (o && o->alive && t != s->tracks.end() && t->second.level >= 3) { j += ",\"fut\":["; for (int k = 1; k <= 5; k++) { V3 fp; Q4 fq; w.predict(*o, k, fp, fq); j += (k > 1 ? ",[" : "[") + v3(fp + (t->second.pos - o->pos) - s->pos - s->vel * k, 1) + "," + q4(fq) + "]"; } j += "]"; }
        }
        auto it = s->tracks.find(s->in.target); V3 dir; double tof;
        if (it != s->tracks.end() && it->second.level >= 3 && w.lead(*s, it->second, {}, S.spin_v, s->pos, dir, tof)) j += ",\"lead\":" + v3(dir, 6) + fmt(",\"tof\":%.2f", tof);
        j += "},\"trk\":[";
        bool first = true;
        for (auto& [id, t] : s->tracks) {
            Ship* o = w.find(id); if (!o || t.level < 1) continue;
            j += fmt("%s{\"i\":%d,\"l\":%d,\"lk\":%d,\"b\":", first ? "" : ",", o->alias, t.level, int(s->locked(id))) + v3(t.bearing, 5); first = false;
            if (t.level >= 2) j += ",\"p\":" + v3(t.pos, 1) + ",\"v\":" + v3(t.vel, 2) + fmt(",\"s\":%.1f,\"sol\":%.3f,\"pq\":%.2f", t.sigma, t.sol, std::min(1., t.partQ));
            if (t.level >= 3) { sync(*o); j += ",\"q\":" + q4(o->q) + ",\"n\":\"" + o->name + "\"" + fmt(",\"c\":%d,\"alive\":%d,\"thr\":%.2f,\"spool\":%.2f,\"heat\":%.2f,\"fld\":%.2f,\"win\":%.2f,\"debt\":%.2f,\"tur\":[", o->cls, int(o->alive), o->throttle, o->spool, o->h(), o->field, o->window, o->debt);
                for (size_t k = 0; k < o->turrets.size(); k++) j += fmt("%s[%.3f,%.3f]", k ? "," : "", o->turrets[k].az, o->turrets[k].el);
                j += "]"; }
            if (t.level >= 4) j += ",\"mods\":" + mods(*o);
            j += "}";
        }
        j += "],\"pr\":["; first = true;
        bool eyes = s->in.radar && s->blackout <= 0 && s->hull.efficiency(Mod::Sensor) > 0;
        for (auto& g : w.slugs) {
            double d = len(g.pos - s->pos);
            if (d > 2e5 || (g.owner != s->id && !(eyes || d < 5e3))) continue;
            j += fmt("%s[%u,%.0f,%.0f,%.0f,%.0f,%.0f,%.0f,%d,%d]", first ? "" : ",", g.id, g.pos.x, g.pos.y, g.pos.z, g.vel.x, g.vel.y, g.vel.z, int(g.owner == s->id), int(g.spinal)); first = false;
        }
        j += "],\"ms\":["; first = true; int cap = 260;                           // missiles, relative to us; plume direction last
        for (auto& m : w.missiles) {
            V3 r = m.pos - s->pos; double d = len(r);
            if (d > 2e5 || (m.owner != s->id && !(eyes || d < 5e3)) || cap-- <= 0) continue;
            V3 a = len(m.acc) > 1 ? norm(m.acc) : V3{};
            j += fmt("%s[%u,%.0f,%.0f,%.0f,%.0f,%.0f,%.0f,%.2f,%.2f,%.2f,%d,%d]", first ? "" : ",", m.id, r.x, r.y, r.z, m.vel.x, m.vel.y, m.vel.z, a.x, a.y, a.z, m.owner == s->id ? 1 : m.target == s->id ? 2 : 0, int(m.torp)); first = false;
        }
        j += "],\"la\":["; first = true;
        for (auto& o : w.ships) {
            if (o->id != s->id) { auto t = s->tracks.find(o->id); if (t == s->tracks.end() || t->second.level < 3) continue; }
            for (auto& b : o->beams) { j += fmt("%s[%d,%d,%u]", first ? "" : ",", o->alias, b.first, b.second); first = false; }
        }
        j += "],\"ph\":["; first = true;
        for (auto& o : w.ships) if (o->phantomOf == s->id) { j += fmt("%s{\"i\":%d,\"p\":", first ? "" : ",", o->alias) + v3(o->pos - s->pos, 0) + ",\"q\":" + q4(o->q) + fmt(",\"ttl\":%.0f}", o->ttl); first = false; }
        p.c.text(j + "]}");
    }
    int aliasOf(int id) { Ship* o = w.find(id); return o ? o->alias : -1; }
    void sendEvents() {
        static const char* N[] = {"fire", "hit", "disabled", "power", "boom", "severed", "killed", "spinal", "launch", "hot", "fielddown", "phantom", "unmask", "tear", "intercept", "warp", "warpfail", "vent", "arc", "burst", "fuse", "blast", "eject", "shock"};
        for (auto& p : ps) if (Ship* s = p->ship < 0 ? nullptr : w.find(p->ship)) {  // the first officer reports
            for (auto& [k, v] : s->xoSay) p->c.text(fmt("{\"t\":\"xo\",\"k\":%d,\"v\":%d}", k, k == Ship::XTarget ? aliasOf(v) : v));
            s->xoSay.clear();
        }
        for (auto& e : w.events) for (auto& p : ps) {
            if (p->ship < 0) continue;
            bool mine = e.from == p->ship, me = e.to == p->ship;
            Ship* s = w.find(p->ship); int lvl = 0, src = 0;
            if (s) { auto it = s->tracks.find(e.to); if (it != s->tracks.end()) lvl = it->second.level; it = s->tracks.find(e.from); if (it != s->tracks.end()) src = it->second.level; }
            bool see = e.type == Event::Killed;                                  // everybody sees a ship die
            if (e.type == Event::Shock || e.type == Event::Fire || e.type == Event::SpinalFire || e.type == Event::Launch) see = mine || src >= 3;       // muzzle flash of a ship we can see
            else if (e.type == Event::Hit || e.type == Event::Severed || e.type == Event::Detonation || e.type == Event::Blast || e.type == Event::Burst || e.type == Event::Arc || e.type == Event::Eject) see |= me || (mine && lvl >= 3);
            else if (e.type == Event::Overheat || e.type == Event::FieldDown || e.type == Event::Tear) see = me || lvl >= 3;
            else if (e.type == Event::Intercept) see = mine || me || src >= 3;
            else if (e.type == Event::Unmask) see = mine;
            else if (e.type == Event::Phantom) { if (!mine && src >= 1) p->c.text("{\"t\":\"e\",\"y\":\"phantom\",\"f\":-1,\"o\":-1,\"m\":-1,\"n\":" + std::to_string(e.count) + ",\"sp\":0,\"a\":[0,0,0],\"b\":[0,0,0]}"); see = mine; }   // never say which one is real
            else if (!see) see = me || (mine && lvl >= 4);
            if (e.type == Event::Warp) see = mine || src >= 1; else if (e.type == Event::WarpFail) see = mine;
            if (!see) continue;
            p->c.text(fmt("{\"t\":\"e\",\"y\":\"%s\",\"f\":%d,\"o\":%d,\"m\":%d,\"n\":%d,\"sp\":%d,\"a\":", N[e.type], aliasOf(e.from), aliasOf(e.to), e.module, e.count, int(e.spinal)) + v3(e.a) + ",\"b\":" + v3(e.b, e.type == Event::SpinalFire ? 5 : 1) + "}");
        }
    }

    void command(Player& p, const std::string& m) {
        std::istringstream in(m); std::string op; in >> op;
        if (op == "delta") { p.delta = true; return; }
        if (op == "class" && p.ship < 0) { int c; if (in >> c && c >= 0 && c < 2) p.cls = c; return; }
        if (op == "refit" && p.ship < 0) {                                       // four numbers: the cruiser. eight: the 8 km ship, two different ones per slot
            std::vector<int> o; for (int x; o.size() < 9 && in >> x; ) o.push_back(x);
            if (std::any_of(o.begin(), o.end(), [](int x) { return x < 0 || x > 3; }) || !in.eof()) return;
            if (o.size() == 4) p.cls = refitClass(Refit::code({o[0], o[1], o[2], o[3]}));
            if (o.size() == 8) if (BigRefit::Opt q; std::copy(o.begin(), o.end(), q.begin()), BigRefit::code(q) >= 0) p.cls = bigClass(BigRefit::code(q));
            return;
        }
        if (op == "join" && p.ship < 0) {
            std::string n; std::getline(in, n); if (!n.empty()) n.erase(0, 1);
            V3 f, at = place(f); p.ship = w.spawn(clean(n), designs[p.cls], at, f); w.find(p.ship)->cls = p.cls;
            p.knows.insert(p.cls); p.c.text(designMsg[p.cls]); p.c.text(fmt("{\"t\":\"hello\",\"i\":%d}", p.ship));
            printf("join: ship %d\n", p.ship); fflush(stdout);
            fillBots(); return;
        }
        Ship* s = w.find(p.ship); if (!s) return;
        double a, b, c; int i;
        if (op == "xo") { if (in >> i) w.order(*s, i != 0); return; }
        if (s->xo) {                                                             // what the captain does personally, the first officer leaves alone
            static const std::map<std::string, int> HAND = {{"field", Ship::XField}, {"inertia", Ship::XInertia}, {"nano", Ship::XNano}, {"oracle", Ship::XOracle}, {"jam", Ship::XJam}, {"radar", Ship::XRadar}, {"free", Ship::XGuns}, {"aim", Ship::XHelm}, {"turn", Ship::XHelm}, {"match", Ship::XHelm}, {"gun", Ship::XHelm}, {"thr", Ship::XThrottle}};
            if (auto h = HAND.find(op); h != HAND.end()) w.touch(*s, h->second);
            if (op == "target") s->xoPick = -1;
        }
        if (op == "aim" && in >> a >> b >> c) { V3 v{a, b, c}; if (finite(v) && len(v) > 1e-6 && len(v) < 1e6) { s->in.aim = norm(v); s->in.match = s->in.gun = s->in.manual = false; } }
        else if (op == "turn" && in >> a >> b && std::isfinite(a) && std::isfinite(b)) { s->in.up = std::clamp(a, -1., 1.); s->in.right = std::clamp(b, -1., 1.); if (a != 0 || b != 0) { s->in.manual = true; s->in.gun = s->in.match = false; } }
        else if (op == "thr" && in >> a && std::isfinite(a)) { s->in.throttle = std::clamp(a, 0., 1.); s->in.match = false; }
        else if (op == "match" && in >> i) { s->in.match = i != 0; if (i) s->in.manual = false; }
        else if (op == "gun" && in >> i) { s->in.gun = i != 0; if (i) s->in.match = s->in.manual = false; }
        else if (op == "radar" && in >> i) s->in.radar = i != 0;
        else if (op == "free" && in >> i) s->in.weaponsFree = i != 0;
        else if (op == "part" && in >> i) { Ship* o = w.find(s->in.target); s->in.part = o && i >= 0 && i < int(o->hull.d->modules.size()) ? i : -1; }
        else if (op == "target" && in >> i) { int k = -1; for (auto& o : w.ships) if (o->alias == i && o->id != s->id) k = o->id; i = k; auto t = s->tracks.find(i); s->in.target = t != s->tracks.end() && t->second.level > 0 ? i : -1; s->in.part = -1;
            if (s->in.target >= 0) { s->in.gun = true; if (!s->in.up && !s->in.right) s->in.manual = false; } }      // the bow follows whatever is designated, until the captain takes the helm
        else if (op == "spinal") w.fireSpinal(p.ship);
        else if (op == "warp" && in >> a >> b >> c) { V3 v{a, b, c}; if (finite(v) && len(v) > 1e-6 && len(v) < 1e6) w.startWarp(p.ship, v); }
        else if (op == "missile") w.fireMissiles(p.ship);
        else if (op == "torp") s->in.torpedo = true;
        else if (op == "eject") { if (s->fuse > 0) s->in.eject = true; }
        else if (op == "phantom") w.firePhantoms(p.ship);
        else if (op == "field" && in >> i) s->in.field = i != 0;
        else if (op == "inertia" && in >> i) s->in.inertia = i != 0;
        else if (op == "jam" && in >> i) s->in.jam = i != 0 && s->spec().jam_r > 0;
        else if (op == "nano" && in >> i) s->in.nano = i != 0;
        else if (op == "oracle" && in >> i) s->in.oracle = i != 0;
        else if (op == "respawn" && !s->alive && s->deadFor > 5) { V3 f, at = place(f); w.respawn(*s, at, f); }
        else if (op == "ping") p.c.text("{\"t\":\"pong\"}");
    }

    void http(Player& p) {
        size_t e = p.c.in.find("\r\n\r\n"); if (e == std::string::npos) { if (p.c.in.size() > 16384) p.c.dead = true; return; }
        std::string req = p.c.in.substr(0, e + 2); p.c.in.erase(0, e + 4);
        std::map<std::string, std::string> h; std::istringstream in(req); std::string line, method, path;
        in >> method >> path; std::getline(in, line);
        while (std::getline(in, line)) {
            auto c = line.find(':'); if (c == std::string::npos) continue;
            std::string k = line.substr(0, c), v = line.substr(c + 1);
            for (char& x : k) x = char(tolower(uint8_t(x)));
            while (!v.empty() && isspace(uint8_t(v.back()))) v.pop_back();
            while (!v.empty() && v[0] == ' ') v.erase(0, 1);
            h[k] = v;
        }
        auto reply = [&](const char* st, const char* ty, const std::string& b) { p.c.out += fmt("HTTP/1.1 %s\r\nContent-Type: %s; charset=utf-8\r\nContent-Length: %zu\r\nCache-Control: no-store\r\nX-Content-Type-Options: nosniff\r\nConnection: close\r\n\r\n", st, ty, b.size()) + b; p.c.closing = true; };
        if (path == "/ws") {
            std::string o = h["origin"], key = h["sec-websocket-key"];
            if (key.empty() || (!o.empty() && o != "http://" + h["host"])) return reply("403 Forbidden", "text/plain", "bad origin");   // other sites may not drive the game
            auto d = sha1(key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11");
            p.c.out += "HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: " + base64(d.data(), 20) + "\r\n\r\n";
            p.c.ws = true; return;
        }
        static const std::map<std::string, std::pair<const char*, const char*>> files = {{"/", {"index.html", "text/html"}}, {"/client.js", {"client.js", "text/javascript"}}};
        auto f = files.find(path.substr(0, path.find('?')));
        if (method != "GET" || f == files.end()) return reply("404 Not Found", "text/plain", "not found");
        std::ifstream s(web + "/" + f->second.first, std::ios::binary); std::stringstream b; b << s.rdbuf();
        reply("200 OK", f->second.second, b.str());
    }

    bool listenOn() {
        ls = socket(AF_INET, SOCK_STREAM, 0); int one = 1;
#ifdef _WIN32
        setsockopt(ls, SOL_SOCKET, SO_EXCLUSIVEADDRUSE, (char*)&one, sizeof one);
#else
        setsockopt(ls, SOL_SOCKET, SO_REUSEADDR, (char*)&one, sizeof one);
#endif
        sockaddr_in a{}; a.sin_family = AF_INET; a.sin_port = htons(uint16_t(port)); a.sin_addr.s_addr = htonl(lan ? INADDR_ANY : INADDR_LOOPBACK);
        if (bind(ls, (sockaddr*)&a, sizeof a) || listen(ls, 16)) return false;
        setNB(ls); return true;
    }
    void run(double seconds) {
        auto start = Clock::now(), next = start, busy = start; int n = 0;
        while (seconds <= 0 || std::chrono::duration<double>(Clock::now() - start).count() < seconds) {
            fd_set rd; FD_ZERO(&rd); FD_SET(ls, &rd); Sock mx = ls; for (auto& p : ps) { FD_SET(p->c.s, &rd); mx = std::max(mx, p->c.s); }
            timeval tv{0, 2000}; select(int(mx) + 1, &rd, nullptr, nullptr, &tv);
            for (;;) { Sock s = accept(ls, nullptr, nullptr); if (s == INVALID_SOCKET) break;
                if (ps.size() >= 24) { closesocket(s); continue; }
                setNB(s); int one = 1; setsockopt(s, IPPROTO_TCP, TCP_NODELAY, (char*)&one, sizeof one); ps.push_back(std::make_unique<Player>()); ps.back()->c.s = s; }
            for (auto& p : ps) { if (FD_ISSET(p->c.s, &rd)) p->c.pump(); if (!p->c.ws && !p->c.closing) http(*p);
                if (p->c.ws) for (auto& m : p->c.messages()) if (p->budget > 0) { p->budget--; command(*p, m); } }
            auto now = Clock::now(); int guard = 0;
            if (!ps.empty()) busy = now;
            if (solo && now - busy > std::chrono::seconds(20)) return;              // started by a game window that is gone
            while (now >= next && guard++ < 6) {
                w.step(); next += std::chrono::nanoseconds(16666667); n++;
                sendEvents();
                for (auto& s : w.ships) if (s->bot && s->deadFor > (foe == 2 ? 30 : 12)) { V3 f, at = place(f); if (s->cls == 3) at = at * 1.9; V3 c, v; for (auto& p : ps) if (Ship* h = w.find(p->ship)) { c = h->pos; v = h->vel; break; } if (foe != 2) c = v = {}; w.respawn(*s, c + at, f); s->vel = v; }
                if (foe == 2 && n % 60 == 0) for (auto& s : w.ships) if (s->bot && s->alive) {      // crippled and drifting out of the fight: gone, a fresh ship takes its place
                    double d = 1e18; for (auto& p : ps) if (Ship* h = w.find(p->ship)) d = std::min(d, len(h->pos - s->pos));
                    double& lost = farFor[s->id]; lost = d > 2.6e5 && d < 1e17 ? lost + (s->thrustMax() < .4 * s->spec().engine_n * 4 ? 12 : 1) : 0;   // healthy ships get time to come after us
                    if (lost < 100) continue;
                    lost = 0;
                    for (auto& p : ps) if (p->ship >= 0) p->c.text(fmt("{\"t\":\"e\",\"y\":\"withdraw\",\"f\":-1,\"o\":%d,\"m\":-1,\"n\":0,\"sp\":0,\"a\":[0,0,0],\"b\":[0,0,0]}", s->alias));
                    V3 c; for (auto& p : ps) if (Ship* h = w.find(p->ship)) { c = h->pos; break; }
                    V3 f, at = place(f); if (s->cls == 3) at = at * 1.9; w.respawn(*s, c + at, f); if (Ship* h = w.find(ps[0]->ship)) s->vel = h->vel;
                }
                for (auto& p : ps) {
                    p->budget = std::min(p->budget + 3, 120);
                    if (n % 3 == 0) snapshot(*p);
                }
            }
            if (now > next + std::chrono::milliseconds(500)) next = now;         // fell far behind: do not spiral
            for (auto& p : ps) p->c.flush();
            bool left = false;
            std::erase_if(ps, [&](auto& p) { if (!p->c.dead) return false; closesocket(p->c.s); if (p->ship >= 0) { printf("leave: ship %d\n", p->ship); fflush(stdout); w.remove(p->ship); left = true; } return true; });
            if (left) fillBots();
        }
    }
};

int main(int argc, char** argv) {
    std::string root = "."; double secs = 0; uint64_t seed = uint64_t(Clock::now().time_since_epoch().count()); int port = 8080, bots = 1, foe = 0, dumpCode = -1; bool lan = false, dump = false, solo = false;
    for (int i = 1; i < argc; i++) { std::string a = argv[i]; auto val = [&] { return i + 1 < argc ? std::string(argv[++i]) : std::string(); };
        if (a == "--root") root = val(); else if (a == "--port") port = atoi(val().c_str()); else if (a == "--bots") bots = std::clamp(atoi(val().c_str()), 0, 24);
        else if (a == "--foe") { std::string v = val(); foe = v == "titan" ? 1 : v == "strike" ? 2 : 0; } else if (a == "--seconds") secs = atof(val().c_str()); else if (a == "--seed") seed = strtoull(val().c_str(), nullptr, 10); else if (a == "--lan") lan = true; else if (a == "--solo") solo = true; else if (a == "--dump-design") dump = true; else if (a == "--dump-class") { dump = true; foe = std::clamp(atoi(val().c_str()), 0, 3); }
        else if (a == "--dump-refit") { int k = 0; std::array<int, 4> o{}; BigRefit::Opt q{}; std::string d = val(); for (char ch : d) if (ch >= '0' && ch < '4' && k < 8) { if (k < 4) o[k] = ch - '0'; q[k++] = ch - '0'; } dumpCode = k == 8 ? Server::BIG + BigRefit::code(q) : Refit::code(o); if (k == 8 && BigRefit::code(q) < 0) { puts("two different choices per slot"); return 1; } }
        else { puts("server [--root DIR] [--port N] [--bots N] [--foe spine|titan|strike] [--lan] [--seed N] [--seconds N]"); return 1; } }
#ifdef _WIN32
    WSADATA wd; WSAStartup(MAKEWORD(2, 2), &wd);
#endif
    try {
        Server s(seed); s.port = port; s.bots = bots; s.lan = lan; s.solo = solo; s.web = root + "/web";
        s.foe = foe; s.refit = Refit::load(root + "/data/spine.ship", root + "/data/cruiser.refit"); s.big = BigRefit::load(root + "/data/titan.ship", root + "/data/titan.refit"); s.designs.resize(Server::ALL);
        for (int c = 0; c < (dumpCode >= 0 ? 2 : Server::REFIT); c++) { static const char* F[] = {"", "titan", "raider", "lancer"}; s.designs[c] = c ? Design::load(root + "/data/" + F[c] + ".ship") : s.refit.make(0); s.makeDesign(c); }
        if (dumpCode >= 0) { puts(s.designMsg[dumpCode >= Server::BIG ? s.bigClass(dumpCode - Server::BIG) : s.refitClass(dumpCode)].c_str()); return 0; }
        if (dump) { puts(s.designMsg[foe].c_str()); return 0; }
        if (!s.listenOn()) { fprintf(stderr, "cannot listen on port %d\n", port); return 1; }
        printf("http://localhost:%d  (%s, bots %d)\n", port, lan ? "LAN open" : "this computer only", bots); fflush(stdout);
        s.run(secs);
    } catch (const std::exception& e) { fprintf(stderr, "error: %s\n", e.what()); return 1; }
}
