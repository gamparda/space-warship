// Authoritative server: 60 Hz simulation, 20 Hz snapshots. Each client is told only what its sensors know.
#include "ws.h"
#include <algorithm>
#include <chrono>
#include <csignal>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <memory>
#include <set>
#include <sstream>
#include "refit.h"
#include "voyage.h"

using Clock = std::chrono::steady_clock;
static volatile std::sig_atomic_t stopping = 0;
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

struct Player { Conn c; bool in = false, shown = false; std::string from; Clock::time_point since = Clock::now(); int ship = -1, cls = 0, alias = -1; bool delta = false; std::map<int, uint32_t> sent; std::map<int, std::vector<uint8_t>> last; std::set<int> knows; int budget = 30;
    Voyage* v = nullptr; bool travel = false, fresh = false; std::string key, name; Dest dest; int home = 0, homeSite = 0; std::set<int> been, done; };      // travelling: where, under which name it is kept, last harbour, systems seen, sites finished (system * 100 + site)

struct Server {
    World w; World* cur = &w; std::unique_ptr<Galaxy> galaxy; std::vector<std::unique_ptr<Voyage>> voyages; std::string saves, pass; int serial = 0; std::vector<std::shared_ptr<const Design>> designs; std::vector<std::string> designMsg; std::string web; int foe = 0; double fate = 1; bool solo = false; Refit refit; BigRefit big;
    static constexpr int REFIT = 4;                                              // classes: 0 cruiser as delivered, 1 titan, 2 destroyer, 3 sniper, then 4 + refit code
    static constexpr int BIG = REFIT + Refit::COUNT, ALL = BIG + BigRefit::COUNT;    // and the refits of the 8 km ship after those
    static bool isBig(int c) { return c == 1 || c >= BIG; }
    int bigClass(int code) { if (code < 0 || code >= BigRefit::COUNT) return 1; int c = BIG + code; if (!designs[c]) { designs[c] = big.make(code); makeDesign(c); } return c; }
    std::vector<std::unique_ptr<Player>> ps; Sock ls = INVALID_SOCKET; int bots = 1, port = 8080; bool lan = false;
    explicit Server(uint64_t seed) : w(seed) {}

    V3 place(V3& face) {
        // 30-45 km ring around the battle centre, as far as possible from everyone else
        bool big = false; for (auto& s : w.ships) big |= isBig(s->cls);
        bool wide = false; for (auto& p : ps) wide |= p->cls == 3 && !p->travel;      // a sniper starts where a sniper wants to be
        double a = w.rng.uni() * 6.2831853, r = ((big ? 4.5e4 : 3e4) + w.rng.uni() * 1.5e4) * (wide ? 3.2 : 1), h = (w.rng.uni() - .5) * 1.5e4;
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
        int humans = 0, have = 0; for (auto& p : ps) humans += p->ship >= 0 && !p->v; for (auto& s : w.ships) have += s->bot;
        int want = humans ? bots : 0;
        while (have < want) {
            static const int GROUP[6] = {2, 3, 2, 2, 3, 2}; int c = foe == 2 ? bots > 6 ? have % 8 == 3 ? 3 : 2 : GROUP[have % 6] : foe; botNo++;      // strike group: destroyers and snipers
            V3 f, p = place(f); if (c == 3 && len(p) < 7e4) p = p * 1.9;
            if (c == 0 && bots > 1) { static const std::array<int, 4> PRE[4] = {{0, 1, 0, 3}, {1, 0, 1, 0}, {2, 2, 3, 1}, {3, 1, 3, 2}}; c = refitClass(Refit::code(PRE[botNo % 4])); }       // a lone cruiser is the plain one, a group is mixed
            int id = w.spawn(c == 2 ? "구축함-" + std::to_string(botNo) : c == 3 ? "저격함-" + std::to_string(botNo) : "BOT-" + std::to_string(botNo), designs[c], p, f, true); w.find(id)->cls = c; have++; }
        bool big = false; for (auto& p : ps) big |= p->ship >= 0 && !p->v && isBig(p->cls);
        for (auto& s : w.ships) if (s->bot) s->team = big || foe == 2 ? 1 : 0;                // against a titan the bots hunt as a pack
        if (!humans) w.ships.clear(), w.slugs.clear(), w.missiles.clear();
    }
    // ---------------------------------------------------------------- travelling
    Voyage* open(int sys, V3 at) {
        auto v = std::make_unique<Voyage>(*galaxy, sys, at, w.rng.next()); equip(*v); v->fate = fate; voyages.push_back(std::move(v)); return voyages.back().get();
    }
    void equip(Voyage& v) {
        v.w.ids = w.ids; Voyage* V = &v;
        v.spawn = [this, V](int c, V3 at, V3 face, int team, const std::string& name) {
            botNo++; static const std::array<int, 4> PRE[4] = {{0, 0, 0, 0}, {1, 0, 1, 0}, {0, 1, 0, 3}, {3, 1, 3, 2}}; if (c == 0) c = refitClass(Refit::code(PRE[botNo % 4]));
            int id = V->w.spawn(name + (name.back() == '-' ? std::to_string(botNo) : ""), designs[c], at, face, true); Ship* s = V->w.find(id); s->cls = c; s->team = team; return id;
        };
    }
    V3 berth(int sys, int site) {                                          // off the harbour, with its world behind it
        const auto& S = galaxy->sys[sys]; const auto& n = S.sites[site]; if (n.body < 0) return n.pos + V3{2e4, 0, 0};
        V3 r = norm(n.pos - S.bodies[n.body].pos), a = cross(r, {0, 0, 1}); return n.pos + norm(r + norm(a, {0, 1, 0}) * .55 + V3{0, 0, .12}) * 2.2e4 + norm(w.rng.gauss3()) * 4e3;
    }
    std::string file(const Player& p) const { return p.key.empty() || saves.empty() ? "" : saves + "/" + p.key + ".sav"; }
    void keep(Player& p) {                                                       // everything needed to go on tomorrow
        std::string f = file(p); Ship* s = p.v ? p.v->w.find(p.ship) : nullptr; if (f.empty() || !s) return;
        if (std::error_code e; !std::filesystem::exists(f, e)) { size_t n = 0; for (auto it = std::filesystem::directory_iterator(saves, e); !e && it != std::filesystem::directory_iterator(); it.increment(e)) n++; if (n > 2000) return; }     // made-up names must not fill the disk
        for (size_t i = 0; i < p.v->done.size(); i++) if (p.v->done[i]) p.done.insert(p.v->sys * 100 + int(i));
        bool under = p.v->mode == Voyage::Jump; V3 o = under || !s->alive ? V3{} : p.v->origin; const auto& N = galaxy->sys[p.home].sites; int sys = p.v->sys;
        if (under || !s->alive) { sys = p.home; if (p.homeSite < int(N.size())) o = berth(p.home, p.homeSite); }
        std::string b = fmt("space-warship 1\nat %d %.3f %.3f %.3f\nhome %d %d\nship %d %d %d %d %d\nbeen", sys, o.x, o.y, o.z, p.home, p.homeSite, isBig(s->cls) ? 1 : s->cls == 2 || s->cls == 3 ? 2 : 0, s->cls == 2 || s->cls == 3 ? s->cls : s->cls == 1 ? -1 : s->cls >= BIG ? s->cls - BIG : s->cls >= REFIT ? s->cls - REFIT : 0, s->parts, s->kills, s->alive ? s->ammo : -1);
        for (int x : p.been) b += " " + std::to_string(x);
        b += "\ndone"; for (int x : p.done) b += " " + std::to_string(x);
        b += "\nhull "; if (s->alive) for (size_t i = 0; i < s->hull.hp.size(); i++) b += char('0' + int(std::ceil(std::clamp(double(s->hull.hp[i]) / std::max(1e-9, s->hull.full(int(i))), 0., 1.) * 9)));
        b += fmt("\nmissiles %d\nend\n", s->missiles);
        std::error_code e; std::filesystem::create_directories(saves, e); { std::ofstream out(f + ".new", std::ios::binary); out << b; if (!out.flush()) return; } std::filesystem::rename(f + ".new", f, e);
    }
    bool wellKept(Player& p, int& sys, V3& o, std::string& hull, std::array<int, 4>& n) {      // reads it back; a file that makes no sense counts as none
        std::ifstream in(file(p), std::ios::binary); std::string l; if (!in || !std::getline(in, l) || l != "space-warship 1") return false;
        int kind = 0, code = 0; bool end = false; Player q; int S = int(galaxy->sys.size());
        while (std::getline(in, l)) {
            std::istringstream is(l); std::string k; is >> k;
            if (k == "at") is >> sys >> o.x >> o.y >> o.z; else if (k == "home") is >> q.home >> q.homeSite; else if (k == "ship") is >> kind >> code >> n[0] >> n[1] >> n[2];
            else if (k == "been") { for (int x; is >> x;) if (x >= 0 && x < S) q.been.insert(x); } else if (k == "done") { for (int x; is >> x;) q.done.insert(x); } else if (k == "hull") is >> hull; else if (k == "missiles") is >> n[3]; else if (k == "end") end = true;
            if (is.bad()) return false;
        }
        if (!end || sys < 0 || sys >= S || q.home < 0 || q.home >= S || !finite(o) || len(o) > 2 * galaxy->sys[sys].edge || q.homeSite < 0 || q.homeSite >= std::max<int>(1, int(galaxy->sys[q.home].sites.size()))) return false;
        if (kind == 2 ? code != 2 && code != 3 : kind == 1 ? code < -1 || code >= BigRefit::COUNT : code < 0 || code >= Refit::COUNT) return false;
        for (int& x : n) x = std::clamp(x, -1, 100000);
        p.cls = kind == 2 ? code : kind == 1 ? bigClass(code) : refitClass(code); p.home = q.home; p.homeSite = q.homeSite; p.been = q.been; p.done = q.done; return true;
    }
    static void testFaults(Ship& s) { if (const char* t = getenv("SHIP_FAULT")) for (; *t >= '0' && *t < '0' + FCount; t++) s.faults.push_back({*t - '0', 1, 0}); }          // for tests: broken from the start
    void embark(Player& p) {
        int sys = 0; V3 o; std::string hull; std::array<int, 4> n{2, 0, -1, -1}; bool old = !p.fresh && !file(p).empty() && wellKept(p, sys, o, hull, n);
        if (!old) { sys = p.home = p.homeSite = 0; o = berth(0, 0); p.been = {0}; p.done.clear(); }
        p.v = open(sys, o); Voyage& v = *p.v; int hb = v.harbour(); V3 f = hb >= 0 ? cross(norm(galaxy->sys[sys].sites[hb].pos - v.origin), {0, 0, 1}) : -v.origin; p.ship = v.w.spawn(p.name, designs[p.cls], {}, norm(f, {1, 0, 0})); v.crew = {p.ship}; Ship* s = v.w.find(p.ship); s->cls = p.cls; s->team = 2;
        if (old) {
            s->parts = std::max(0, n[0]); s->kills = std::max(0, n[1]); if (n[2] >= 0) s->ammo = std::min(s->ammo, n[2]); if (n[3] >= 0) s->missiles = std::min(s->missiles, n[3]);
            if (hull.size() == s->hull.hp.size()) { DamageResult r; for (size_t i = 0; i < hull.size(); i++) if (s->hull.d->type[i] != Mod::Empty) s->hull.hp[i] = float(s->hull.full(int(i)) * std::clamp(hull[i] - '0', 0, 9) / 9.); s->hull.refresh(r); v.w.kill(*s, -1); if (!s->alive) v.w.respawn(*s, s->pos, {1, 0, 0}), v.w.find(p.ship)->team = 2; }
            else p.cls = s->cls;
        }
        for (int x : p.done) if (x / 100 == sys && x % 100 < int(v.done.size())) v.done[x % 100] = 1;
        p.been.insert(sys); p.knows.insert(p.cls); p.c.text(designMsg[p.cls]); p.c.text(fmt("{\"t\":\"hello\",\"i\":%d}", p.ship)); logbook(p); keep(p);
        testFaults(*s); printf("voyage: ship %d in system %d%s\n", p.ship, sys, old ? ", continued" : ""); fflush(stdout);
    }
    void logbook(Player& p) {
        for (size_t i = 0; i < p.v->done.size(); i++) if (p.v->done[i]) p.done.insert(p.v->sys * 100 + int(i));
        std::string b = "{\"t\":\"log\",\"been\":["; for (int x : p.been) b += (b.back() == '[' ? "" : ",") + std::to_string(x);
        b += "],\"done\":["; for (int x : p.done) b += (b.back() == '[' ? "" : ",") + std::to_string(x); p.c.text(b + fmt("],\"home\":[%d,%d]}", p.home, p.homeSite));
    }
    void depart(Player& p) {
        if (!p.v) { w.remove(p.ship); return; }
        keep(p); Voyage* v = p.v; v->w.remove(p.ship); std::erase(v->crew, p.ship); std::erase(v->party, p.ship); p.v = nullptr; p.ship = -1;
        std::erase_if(voyages, [&](auto& q) { return q->crew.empty(); });
    }
    void rebuild(Player& p, Ship& s, int cls) {                                    // a different ship at the same berth
        Voyage& v = *p.v; auto n = std::make_unique<Ship>(s.id, s.name, designs[cls]); n->pos = s.pos; n->vel = s.vel; n->q = s.q; n->in.aim = s.bow(); n->team = 2; n->kills = s.kills; n->parts = std::max(3, s.parts); n->cls = p.cls = cls; n->alias = s.alias; n->hull.version = s.hull.version + 1; bool xo = s.xo;
        v.w.release(s.id); Ship* q = v.w.adopt(std::move(n)); v.w.order(*q, xo); p.last.erase(q->alias); if (p.knows.insert(cls).second) p.c.text(designMsg[cls]); p.c.text(fmt("{\"t\":\"refit\",\"c\":%d}", cls)); keep(p);
    }
    bool travel(Player& p, Ship& s, const std::string& op, std::istringstream& in) {
        Voyage& v = *p.v; auto no = [&](const std::string& why) { if (!why.empty()) p.c.text("{\"t\":\"no\",\"k\":\"" + op + "\",\"w\":\"" + why + "\"}"); return true; }; int i = 0;
        auto ask = [&](int to) { for (auto& q : ps) if (q->v == &v && q->ship != p.ship) q->c.text(fmt("{\"t\":\"ask\",\"n\":\"%s\",\"i\":%d}", s.name.c_str(), to)); };
        bool busy = v.mode != Voyage::Free && v.lead != p.ship;
        if (op == "dest") { char k = 0; if (!(in >> k)) return true; bool lead = v.mode == Voyage::Cruise && v.lead == p.ship; Dest was = v.dest; if (k != '-' && !(in >> i)) return true; v.head(k == '-' ? Dest{} : Dest{k, i}); p.dest = v.dest; if (!lead) v.dest = was; return true; }
        if (op == "cruise") { if (busy || !(in >> i)) return true; bool was = v.mode == Voyage::Free; if (was && i) v.head(p.dest); std::string e = v.cruise(p.ship, i != 0); if (e.empty() && i && was) ask(-1); return no(e); }
        if (op == "jump") { if (busy || !(in >> i)) return true; int n = 2; in >> n; std::string e = v.jump(p.ship, i, n < 1 || n > 5 ? 2 : n); if (e.empty()) ask(i); return no(e); }
        if (op == "roam") { if (busy) return true; if (v.mode == Voyage::Cruise) { v.head({}); v.hand = true; p.dest = {}; return true; } if (v.mode != Voyage::Free) return true; v.head({}); return no(v.cruise(p.ship, true)); }      // no goal: by hand
        if (op == "thr" && v.mode == Voyage::Cruise && v.lead == p.ship) { double a; if (in >> a && std::isfinite(a)) { v.gear = std::clamp(a, 0., 1.); if (a > 0) s.in.brake = false; } return true; }
        if (op == "fold") { if (in >> i) v.fold(p.ship, i); return true; }
        if (op == "go") { if ((v.mode == Voyage::Charge || v.mode == Voyage::JumpCharge) && s.alive && std::find(v.party.begin(), v.party.end(), p.ship) == v.party.end()) v.party.push_back(p.ship); return true; }
        if (op == "work") return no(v.work(p.ship));
        if (op == "save") { keep(p); return true; }                            // the window is about to close
        if (op == "dock") { int h = v.harbour(); if (h < 0) return no("nowhere"); if (v.foes()) return no("foes"); if (s.busy) return no("busy"); if (v.dock(p.ship)) { p.home = v.sys; p.homeSite = h; p.last.erase(s.alias); p.c.text("{\"t\":\"n\",\"k\":\"docked\",\"v\":0}"); logbook(p); keep(p); } return true; }
        if (op == "refit") {
            if (v.harbour() < 0 || v.foes() || s.busy) return no("nowhere");
            std::vector<int> o; for (int x; o.size() < 9 && in >> x; ) o.push_back(x);
            if (std::any_of(o.begin(), o.end(), [](int x) { return x < 0 || x > 3; }) || !in.eof()) return true;
            if (o.size() == 1 && o[0] > 0) rebuild(p, s, o[0]);          // another hull as it was delivered
            else if (o.size() == 4) rebuild(p, s, refitClass(Refit::code({o[0], o[1], o[2], o[3]}))); else if (o.size() == 8) if (BigRefit::Opt q; std::copy(o.begin(), o.end(), q.begin()), BigRefit::code(q) >= 0) rebuild(p, s, bigClass(BigRefit::code(q)));
            return true;
        }
        if (op == "respawn") {
            if (s.alive || s.deadFor <= 5) return true;
            const auto& N = galaxy->sys[p.home].sites; V3 o = p.homeSite < int(N.size()) ? berth(p.home, p.homeSite) : V3{1e11, 0, 0}; auto me = v.w.release(p.ship); std::erase(v.crew, p.ship); std::erase(v.party, p.ship); int parts = std::max(1, me->parts / 2);
            p.v = open(p.home, o); p.v->crew = {p.ship}; Ship* q = p.v->w.adopt(std::move(me)); p.v->w.respawn(*q, {}, {1, 0, 0}); q->team = 2; q->parts = parts; for (int x : p.done) if (x / 100 == p.home && x % 100 < int(p.v->done.size())) p.v->done[x % 100] = 1;
            p.dest = {}; std::erase_if(voyages, [&](auto& x) { return x->crew.empty(); }); keep(p); return true;
        }
        return false;
    }
    std::string nav(const Player& p, const Voyage& v, const Ship& s) const {
        int b; Dest d = v.mode == Voyage::Free || std::find(v.party.begin(), v.party.end(), s.id) == v.party.end() ? p.dest : v.dest; double alt = v.altitude(v.origin + s.pos, b); std::string j = fmt(",\"nav\":{\"z\":%llu,\"sy\":%d,\"o\":[%.2f,%.2f,%.2f],\"dv\":[%.1f,%.1f,%.1f],\"md\":%d,\"mt\":%.2f,\"mf\":%.2f,\"sp\":%.0f,\"d\":\"%c\",\"di\":%d,\"gl\":%d", (unsigned long long)(reinterpret_cast<uintptr_t>(&v) >> 4 & 0xffffffff), v.sys, v.origin.x, v.origin.y, v.origin.z, v.drift.x, v.drift.y, v.drift.z, int(v.mode), v.t, v.full, v.speed, d.kind ? d.kind : '-', d.i, v.goal);
        return j + fmt(",\"ld\":%d,\"ge\":%.2f,\"alt\":%.0f,\"b\":%d,\"pin\":%d,\"hb\":%d,\"foe\":%d,\"pa\":%d,\"job\":%d,\"jt\":%.1f,\"cr\":%d,\"fo\":%d}", int(v.lead == s.id), v.gear, alt, b, int((v.mode == Voyage::Charge || v.mode == Voyage::JumpCharge) && v.pinned()), v.harbour(), v.foes(), s.parts, v.job, v.jobT, int(v.crew.size()), v.level);
    }
    void sail(int n) {                                                           // one step of every place somebody is in
        for (size_t k = 0; k < voyages.size(); k++) {
            Voyage& v = *voyages[k]; v.step(); sendEvents(v.w);
            for (auto& e : v.notes) {
                if (e.k == "hand" || e.k == "arrive") for (auto& p : ps) if (p->v == &v) p->dest = {};
                if (e.k == "arrive") for (auto& p : ps) if (p->v == &v) { p->been.insert(v.sys); for (int x : p->done) if (x / 100 == v.sys && x % 100 < int(v.done.size())) v.done[x % 100] = 1; }
                for (auto& p : ps) if (p->v == &v && (e.ship < 0 || e.ship == p->ship || e.k == "crash")) p->c.text(fmt("{\"t\":\"n\",\"k\":\"%s\",\"v\":%d}", e.k.c_str(), e.k == "flee" || e.k == "fled" ? aliasOf(e.v) : e.v));
                if (e.k == "arrive" || e.k == "found" || e.k == "clear") for (auto& p : ps) if (p->v == &v) { logbook(*p); keep(*p); }
            }
            bool off = false; for (auto& e : v.notes) off |= e.k == "cruise" || e.k == "jump"; v.notes.clear();
            if (off && (v.crew.size() != v.party.size() || v.w.ships.size() != v.party.size())) {
                auto q = v.split(); equip(*q); Voyage* Q = q.get(); for (auto& p : ps) if (p->v == &v && std::find(Q->crew.begin(), Q->crew.end(), p->ship) != Q->crew.end()) p->v = Q;
                voyages.push_back(std::move(q));
            }
        }
        if (n % 60 == 0) for (size_t a = 0; a < voyages.size(); a++) for (size_t b = a + 1; b < voyages.size(); b++) {      // two that come close share one place
            Voyage &A = *voyages[a], &B = *voyages[b]; if (A.sys != B.sys || A.mode != Voyage::Free || B.mode != Voyage::Free || A.crew.empty() || B.crew.empty() || len(A.origin - B.origin) > 2e5) continue;
            for (auto& p : ps) if (p->v == &B) p->v = &A;
            A.join(B);
        }
        std::erase_if(voyages, [](auto& q) { return q->crew.empty(); });
        if (n % 1200 == 0) for (auto& p : ps) if (p->v) keep(*p);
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
        const Design& D = *designs[c]; const Spec& S = D.spec; std::string opt; if (c >= BIG) { for (int x : BigRefit::choices(c - BIG)) opt += (opt.empty() ? "" : ",") + std::to_string(x); } else if (c == 0 || c >= REFIT) for (int x : Refit::choices(c >= REFIT ? c - REFIT : 0)) opt += (opt.empty() ? "" : ",") + std::to_string(x); auto has = [&](Mod t) { for (auto& m : D.modules) if (m.type == t) return true; return false; };
        designMsg.resize(designs.size()); std::string& designMsg = this->designMsg[c]; std::string cells(D.count(), '0');
        for (int i = 0; i < D.count(); i++) cells[i] = char('a' + int(D.type[i]));
        std::string own = "[";
        for (int i = 0; i < D.count(); i++) own += (i ? "," : "") + std::to_string(D.owner[i]);
        designMsg = fmt("{\"t\":\"design\",\"c\":%d,\"name\":\"%s\",\"n\":[%d,%d,%d],\"cell\":%.1f,\"bow\":%.0f,\"radius\":%.0f,\"pivot\":%.1f,\"muzzle\":%.0f,\"spool\":%.1f,\"salvo\":%.0f,\"tech\":%d,\"k\":%d,\"opt\":[%s],\"has\":{\"field\":%d,\"inertia\":%d,\"nano\":%d,\"phantom\":%d,\"oracle\":%d,\"warp\":%d,\"spinal\":%d,\"torp\":%d,\"jam\":%d,\"dash\":%d,\"mis\":%d},\"trm\":%.0f,\"pcm\":%.0f,\"band\":[%.0f,%.0f],\"auto\":%d,\"stat\":%s,\"warp\":%.0f,\"reach\":%.0f,\"cells\":\"", c, D.name.c_str(), D.n[0], D.n[1], D.n[2], D.cell, S.bow, S.radius, S.pivot, S.muzzle, S.spin_spool, S.m_salvo, int(has(Mod::Coil)), isBig(c) ? 1 : c >= REFIT ? 0 : c, opt.c_str(), int(has(Mod::Ring) && S.field_r > 0), int(has(Mod::Coil)), int(has(Mod::Foundry)), int(has(Mod::Decoy)), int(has(Mod::Oracle)), int(S.warp > 0), int(has(Mod::Spinal)), int(S.torp_dmg > 0), int(S.jam_r > 0), int(S.dash > 1), int(has(Mod::Launcher)), S.torp_reload, S.phantom_cd, S.best_lo, S.best_hi, int(S.field_auto > 0), stats(designs[c]).c_str(), S.warp, S.slug_v * 15) + cells + "\",\"owner\":" + own + "],\"mods\":[";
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

    World& at(Player& p) { return p.v ? p.v->w : w; }
    void snapshot(Player& p) {
        World& w = at(p); cur = &w;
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
        j += fmt(",\"e\":%.3f,\"em\":%.3f,\"thr\":%.3f,\"g\":%.3f,\"gm\":%.3f,\"spool\":%.2f,\"dark\":%.2f,\"ammo\":%d,\"alive\":%d,\"dead\":%.1f,\"kills\":%d,\"brk\":%d,\"ret\":%.2f,\"tgt\":%d,\"part\":%d,\"radar\":%d,\"free\":%d,\"match\":%d,\"gun\":%d,\"gerr\":%.6f,\"steer\":%.2f,\"tur\":[",
                 s->energy / S.cap_j, s->energyMax() / S.cap_j, s->throttle, len(s->acc) / G0, s->thrustMax() / s->hull.mass / G0, s->spool, s->blackout, s->ammo, int(s->alive), s->deadFor, s->kills, int(s->in.brake), s->retro, aliasOf(s->in.target), s->in.part, int(s->in.radar), int(s->in.weaponsFree), int(s->in.match), int(s->in.gun), s->gunErr, s->steer());
        for (size_t k = 0; k < s->turrets.size(); k++) { auto& t = s->turrets[k]; j += fmt("%s[%d,%.3f,%.3f,%.2f,%d,%d,%d,%d]", k ? "," : "", t.module, t.az, t.el, t.charge / S.tur_j, int(t.inArc), int(t.onTarget), int(t.blocked), aliasOf(t.target)); }
        j += fmt("],\"c\":%d,\"heat\":%.3f,\"hot\":%d,\"mis\":%d,\"mrl\":%.1f,\"que\":%d,\"fld\":%.2f,\"load\":%.2f,\"col\":%.1f,\"win\":%.2f,\"debt\":%.3f,\"mat\":%.3f,\"grown\":%d,\"eat\":%d,\"pcd\":%.0f,\"field\":%d,\"inertia\":%d,\"nano\":%d,\"oracle\":%d",
                 s->cls, s->h(), int(s->hot), s->missiles, s->mReload, s->queued, s->field, s->load, s->collapse, s->window, s->debt, s->matter, s->grown, aliasOf(s->eating), s->phantomCd, int(s->in.field), int(s->in.inertia), int(s->in.nano), int(s->in.oracle));
        j += fmt(",\"wt\":%.2f,\"wf\":%.2f,\"wcd\":%.1f,\"wto\":%d,\"man\":%d,\"nl\":%d,\"nc\":%d", s->warpT, s->warpFull, s->warpCd, s->warpT > 0 ? aliasOf(s->warpTo) : -1, int(s->in.manual), int(s->locks.size()), s->channels());
        j += fmt(",\"trl\":%.1f,\"trn\":%d,\"fuse\":%.2f,\"jam\":%d,\"xo\":%d,\"dt\":%.2f,\"dcd\":%.1f", s->tReload, s->torpedoes(), s->fuse, int(s->in.jam), int(s->xo), s->dashT, s->dashCd);
        j += ",\"flt\":["; for (size_t k = 0; k < s->faults.size(); k++) j += fmt("%s[%d,%.3f,%.1f]", k ? "," : "", s->faults[k].kind, s->faults[k].left, s->faults[k].age);
        j += "],\"dgr\":["; { bool f0 = true; for (auto& d : w.dangers(*s)) { j += fmt("%s{\"k\":%d,\"i\":%d,\"t\":%.2f,\"n\":%d,\"m\":%d,\"b\":", f0 ? "" : ",", d.kind, aliasOf(d.from), d.t, d.count, d.part) + v3(d.dir, 4) + "}"; f0 = false; } } j += "]";
        j += fmt(",\"hl\":%.3f", s->hull.left()); j += ",\"mods\":" + mods(*s);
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
            j += fmt("%s{\"i\":%d,\"l\":%d,\"lk\":%d,%s\"b\":", first ? "" : ",", o->alias, t.level, int(s->locked(id)), s->team == 2 && o->team == 2 ? "\"fr\":1," : "") + v3(t.bearing, 5); first = false;
            if (t.level >= 2) j += ",\"p\":" + v3(t.pos, 1) + ",\"v\":" + v3(t.vel, 2) + fmt(",\"s\":%.1f,\"sol\":%.3f,\"pq\":%.2f", t.sigma, t.sol, std::min(1., t.partQ));
            if (t.level >= 3) { sync(*o); j += ",\"q\":" + q4(o->q) + ",\"n\":\"" + o->name + "\"" + fmt(",\"c\":%d,\"alive\":%d,\"thr\":%.2f,\"spool\":%.2f,\"heat\":%.2f,\"fld\":%.2f,\"win\":%.2f,\"debt\":%.2f,\"tur\":[", o->cls, int(o->alive), o->throttle * (o->dashT > 0 ? 1.8 : 1), o->spool, o->h(), o->field, o->window, o->debt);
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
        p.c.text(j + "]" + (p.v ? nav(p, *p.v, *s) : "") + "}");
    }
    int aliasOf(int id) { Ship* o = cur->find(id); return o ? o->alias : -1; }
    void sendEvents(World& w) {
        cur = &w;
        static const char* N[] = {"fire", "hit", "disabled", "power", "boom", "severed", "killed", "spinal", "launch", "hot", "fielddown", "phantom", "unmask", "tear", "intercept", "warp", "warpfail", "vent", "arc", "burst", "fuse", "blast", "eject", "shock", "fault", "mended", "burnt"};
        for (auto& p : ps) if (Ship* s = p->ship < 0 || &at(*p) != &w ? nullptr : w.find(p->ship)) {  // the first officer reports
            for (auto& [k, v] : s->xoSay) p->c.text(fmt("{\"t\":\"xo\",\"k\":%d,\"v\":%d}", k, k == Ship::XTarget ? aliasOf(v) : v));
            s->xoSay.clear();
        }
        for (auto& e : w.events) for (auto& p : ps) {
            if (p->ship < 0 || &at(*p) != &w) continue;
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
        std::istringstream in(m); std::string op; in >> op; World& w = at(p); cur = &w;
        if (op == "pass") { std::string k; in >> k; p.in = k == pass; if (p.in || pass.empty()) return; }
        if (!pass.empty() && !p.in) { p.c.text("{\"t\":\"no\",\"k\":\"pass\",\"w\":\"pass\"}"); p.c.closing = true; return; }       // nothing at all without the password
        if (op == "key" && p.ship < 0) { std::string k; in >> k; if (k.size() >= 8 && k.size() <= 40 && std::all_of(k.begin(), k.end(), [](char c) { return isalnum(uint8_t(c)); })) p.key = k; return; }
        if (op == "voyage" && p.ship < 0) { std::string k; in >> k; p.travel = galaxy != nullptr; p.fresh = k != "on"; return; }
        if (op == "delta") { p.delta = true; return; }
        if (op == "class" && p.ship < 0) { int c; if (in >> c && c >= 0 && c < REFIT) p.cls = c; return; }
        if (op == "refit" && p.ship < 0) {                                       // four numbers: the cruiser. eight: the 8 km ship, two different ones per slot
            std::vector<int> o; for (int x; o.size() < 9 && in >> x; ) o.push_back(x);
            if (std::any_of(o.begin(), o.end(), [](int x) { return x < 0 || x > 3; }) || !in.eof()) return;
            if (o.size() == 4) p.cls = refitClass(Refit::code({o[0], o[1], o[2], o[3]}));
            if (o.size() == 8) if (BigRefit::Opt q; std::copy(o.begin(), o.end(), q.begin()), BigRefit::code(q) >= 0) p.cls = bigClass(BigRefit::code(q));
            return;
        }
        if (op == "show" && p.ship < 0) {                                        // a tablet has no server of its own to work out a refit: one answer for each connection
            if (p.shown) return;
            p.shown = true; std::string k; in >> k; int c = -1, code; if ((k.size() != 4 && k.size() != 8) || std::any_of(k.begin(), k.end(), [](char x) { return x < '0' || x > '3'; })) { p.c.closing = true; return; }
            if (k.size() == 4) c = REFIT + Refit::code({k[0] - '0', k[1] - '0', k[2] - '0', k[3] - '0'}); else { BigRefit::Opt q; for (int i = 0; i < 8; i++) q[i] = k[i] - '0'; if ((code = BigRefit::code(q)) >= 0) c = BIG + code; }
            if (c >= 0) { bool had = designs[c] != nullptr; if (c >= BIG) bigClass(c - BIG); else refitClass(c - REFIT); p.c.text(designMsg[c]); if (!had) { designs[c].reset(); designMsg[c].clear(); } }       // only looked at: do not keep it
            return;                                                              // they hang up when they have it all: closing from here cut long answers short
        }
        if (op == "join" && p.ship < 0) {
            std::string n; std::getline(in, n); if (!n.empty()) n.erase(0, 1);
            p.name = clean(n); if (p.travel) { embark(p); return; }
            V3 f, at = place(f); p.ship = w.spawn(p.name, designs[p.cls], at, f); w.find(p.ship)->cls = p.cls; testFaults(*w.find(p.ship));
            p.knows.insert(p.cls); p.c.text(designMsg[p.cls]); p.c.text(fmt("{\"t\":\"hello\",\"i\":%d}", p.ship));
            printf("join: ship %d\n", p.ship); fflush(stdout);
            fillBots(); return;
        }
        Ship* s = w.find(p.ship); if (!s) return;
        double a, b, c; int i; if (p.v && travel(p, *s, op, in)) return;
        if (op == "xo") { if (in >> i) w.order(*s, i != 0); return; }
        if (s->xo) {                                                             // what the captain does personally, the first officer leaves alone
            static const std::map<std::string, int> HAND = {{"field", Ship::XField}, {"inertia", Ship::XInertia}, {"nano", Ship::XNano}, {"oracle", Ship::XOracle}, {"jam", Ship::XJam}, {"radar", Ship::XRadar}, {"free", Ship::XGuns}, {"aim", Ship::XHelm}, {"turn", Ship::XHelm}, {"match", Ship::XHelm}, {"gun", Ship::XHelm}, {"thr", Ship::XThrottle}, {"brake", Ship::XThrottle}};
            if (auto h = HAND.find(op); h != HAND.end()) w.touch(*s, h->second);
            if (op == "target") s->xoPick = -1;
        }
        if (op == "aim" && in >> a >> b >> c) { V3 v{a, b, c}; if (finite(v) && len(v) > 1e-6 && len(v) < 1e6) { s->in.aim = norm(v); s->in.match = s->in.gun = s->in.manual = false; } }
        else if (op == "turn" && in >> a >> b && std::isfinite(a) && std::isfinite(b)) { s->in.up = std::clamp(a, -1., 1.); s->in.right = std::clamp(b, -1., 1.); V3 f, u; if (in >> f.x >> f.y >> f.z >> u.x >> u.y >> u.z && finite(f) && finite(u) && len(f) > .5 && len(f) < 2 && len(cross(norm(f), u)) > .05 && len(u) < 2) s->in.eye = f, s->in.head = u; else if (a != 0 || b != 0) s->in.eye = {}; if (a != 0 || b != 0) { s->in.manual = true; s->in.gun = s->in.match = false; } }
        else if (op == "thr" && in >> a && std::isfinite(a)) { s->in.throttle = std::clamp(a, 0., 1.); s->in.match = false; if (a > 0) s->in.brake = false; }
        else if (op == "brake" && in >> i) { s->in.brake = i != 0; if (i) { s->in.throttle = 0; s->in.match = false; } }
        else if (op == "match" && in >> i) { s->in.match = i != 0; if (i) s->in.manual = false; }
        else if (op == "gun" && in >> i) { s->in.gun = i != 0; if (i) s->in.match = s->in.manual = false; }
        else if (op == "radar" && in >> i) s->in.radar = i != 0;
        else if (op == "free" && in >> i) s->in.weaponsFree = i != 0;
        else if (op == "part" && in >> i) { Ship* o = w.find(s->in.target); s->in.part = o && i >= 0 && i < int(o->hull.d->modules.size()) ? i : -1; }
        else if (op == "target" && in >> i) { int k = -1; for (auto& o : w.ships) if (o->alias == i && o->id != s->id && !(s->team == 2 && o->team == 2)) k = o->id; i = k; auto t = s->tracks.find(i); s->in.target = t != s->tracks.end() && t->second.level > 0 ? i : -1; s->in.part = -1;
            if (s->in.target >= 0) { s->in.gun = true; if (!s->in.up && !s->in.right) s->in.manual = false; } }      // the bow follows whatever is designated, until the captain takes the helm
        else if (op == "spinal") w.fireSpinal(p.ship);
        else if (op == "warp" && in >> a >> b >> c) { V3 v{a, b, c}; if (finite(v) && len(v) > 1e-6 && len(v) < 1e6) w.startWarp(p.ship, v); }
        else if (op == "missile") w.fireMissiles(p.ship);
        else if (op == "torp") s->in.torpedo = true;
        else if (op == "dash") w.dash(*s);
        else if (op == "fix" && in >> i) { s->fix = i; s->fixT = .6; }             // by hand, as long as it keeps coming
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
            if (key.empty() || (!o.empty() && o != "http://" + h["host"] && o != "https://" + h["host"])) return reply("403 Forbidden", "text/plain", "bad origin");   // other sites may not drive the game
            p.from = h["x-forwarded-for"]; int same = 0; for (auto& q : ps) same += !p.from.empty() && q->from == p.from;
            if (same > 6) return reply("429 Too Many Requests", "text/plain", "");                // one house may not take every seat
            auto d = sha1(key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11");
            p.c.out += "HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: " + base64(d.data(), 20) + "\r\n\r\n";
            p.c.ws = true; return;
        }
        if (!pass.empty()) return reply("404 Not Found", "text/plain", "");             // open to the internet: the game only, no pages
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
        while (!stopping) { if (seconds > 0 && std::chrono::duration<double>(Clock::now() - start).count() >= seconds) break;
            fd_set rd; FD_ZERO(&rd); FD_SET(ls, &rd); Sock mx = ls; for (auto& p : ps) { FD_SET(p->c.s, &rd); mx = std::max(mx, p->c.s); }
            timeval tv{0, ps.empty() ? 40000 : 2000}; select(int(mx) + 1, &rd, nullptr, nullptr, &tv);
            for (;;) { Sock s = accept(ls, nullptr, nullptr); if (s == INVALID_SOCKET) break;
                if (ps.size() >= 24) { closesocket(s); continue; }
                setNB(s); int one = 1; setsockopt(s, IPPROTO_TCP, TCP_NODELAY, (char*)&one, sizeof one); ps.push_back(std::make_unique<Player>()); ps.back()->c.s = s; }
            for (auto& p : ps) { if (FD_ISSET(p->c.s, &rd)) p->c.pump(); if (!p->c.ws && !p->c.closing) http(*p);
                if (p->c.ws) for (auto& m : p->c.messages()) if (p->budget > 0) { p->budget--; command(*p, m); if (p->c.closing) break; } }
            auto now = Clock::now(); int guard = 0;
            for (auto& p : ps) if (p->ship < 0 && now - p->since > std::chrono::seconds(15)) p->c.dead = true;      // came in and never joined
            if (!ps.empty()) busy = now;
            if (solo && now - busy > std::chrono::seconds(20)) return;              // started by a game window that is gone
            while (now >= next && guard++ < 6) {
                w.step(); next += std::chrono::nanoseconds(16666667); n++;
                sendEvents(w); sail(n);
                for (auto& s : w.ships) if (s->bot && s->deadFor > (foe == 2 ? 30 : 12)) { V3 f, at = place(f); if (s->cls == 3 && len(at) < 7e4) at = at * 1.9; V3 c, v; for (auto& p : ps) if (Ship* h = w.find(p->ship)) { c = h->pos; v = h->vel; break; } if (foe != 2) c = v = {}; w.respawn(*s, c + at, f); s->vel = v; }
                if (foe == 2 && n % 60 == 0) for (auto& s : w.ships) if (s->bot && s->alive) {      // crippled and drifting out of the fight: gone, a fresh ship takes its place
                    double d = 1e18; for (auto& p : ps) if (Ship* h = w.find(p->ship)) d = std::min(d, len(h->pos - s->pos));
                    double& lost = farFor[s->id]; lost = d > 2.6e5 && d < 1e17 ? lost + (s->thrustMax() < .4 * s->spec().engine_n * 4 ? 12 : 1) : 0;   // healthy ships get time to come after us
                    if (lost < 100) continue;
                    lost = 0;
                    for (auto& p : ps) if (p->ship >= 0) p->c.text(fmt("{\"t\":\"e\",\"y\":\"withdraw\",\"f\":-1,\"o\":%d,\"m\":-1,\"n\":0,\"sp\":0,\"a\":[0,0,0],\"b\":[0,0,0]}", s->alias));
                    V3 c; for (auto& p : ps) if (Ship* h = w.find(p->ship)) { c = h->pos; break; }
                    V3 f, at = place(f); if (s->cls == 3 && len(at) < 7e4) at = at * 1.9; w.respawn(*s, c + at, f); if (Ship* h = w.find(ps[0]->ship)) s->vel = h->vel;
                }
                for (auto& p : ps) {
                    p->budget = std::min(p->budget + 3, 120);
                    if (n % 3 == 0) snapshot(*p);
                }
            }
            if (now > next + std::chrono::milliseconds(500)) next = now;         // fell far behind: do not spiral
            for (auto& p : ps) p->c.flush();
            bool left = false;
            std::erase_if(ps, [&](auto& p) { if (!p->c.dead) return false; closesocket(p->c.s); if (p->ship >= 0) { printf("leave: ship %d\n", p->ship); fflush(stdout); depart(*p); left = true; } return true; });
            if (left) fillBots();
        }
        for (auto& p : ps) if (p->v) keep(*p);                                    // told to stop: nobody loses a voyage
    }
};

int main(int argc, char** argv) {
    std::string root = ".", saves; double secs = 0, fate = 1; uint64_t seed = uint64_t(Clock::now().time_since_epoch().count()); int port = 8080, bots = 1, foe = 0, dumpCode = -1; bool lan = false, dump = false, solo = false;
    for (int i = 1; i < argc; i++) { std::string a = argv[i]; auto val = [&] { return i + 1 < argc ? std::string(argv[++i]) : std::string(); };
        if (a == "--root") root = val(); else if (a == "--saves") saves = val(); else if (a == "--port") port = atoi(val().c_str()); else if (a == "--bots") bots = std::clamp(atoi(val().c_str()), 0, 24);
        else if (a == "--foe") { std::string v = val(); foe = v == "titan" ? 1 : v == "strike" ? 2 : 0; } else if (a == "--fate") fate = atof(val().c_str()); else if (a == "--seconds") secs = atof(val().c_str()); else if (a == "--seed") seed = strtoull(val().c_str(), nullptr, 10); else if (a == "--lan") lan = true; else if (a == "--solo") solo = true; else if (a == "--dump-design") dump = true; else if (a == "--dump-class") { dump = true; foe = std::clamp(atoi(val().c_str()), 0, 3); }
        else if (a == "--dump-refit") { int k = 0; std::array<int, 4> o{}; BigRefit::Opt q{}; std::string d = val(); for (char ch : d) if (ch >= '0' && ch < '4' && k < 8) { if (k < 4) o[k] = ch - '0'; q[k++] = ch - '0'; } dumpCode = k == 8 ? Server::BIG + BigRefit::code(q) : Refit::code(o); if (k == 8 && BigRefit::code(q) < 0) { puts("two different choices per slot"); return 1; } }
        else { puts("server [--root DIR] [--port N] [--bots N] [--foe spine|titan|strike] [--lan] [--seed N] [--seconds N]"); return 1; } }
#ifdef _WIN32
    WSADATA wd; WSAStartup(MAKEWORD(2, 2), &wd);
#endif
    try {
        Server s(seed); s.port = port; s.bots = bots; s.lan = lan; s.solo = solo; s.fate = fate; s.web = root + "/web"; if (const char* k = getenv("SHIP_PASS")) s.pass = k;
        std::signal(SIGINT, [](int) { stopping = 1; }); std::signal(SIGTERM, [](int) { stopping = 1; });
        s.saves = saves.empty() ? root + "/save" : saves; try { s.galaxy = std::make_unique<Galaxy>(Galaxy::load(root + "/godot/data/galaxy.txt")); } catch (const std::exception& e) { fprintf(stderr, "no travelling: %s\n", e.what()); }
        s.foe = foe; s.refit = Refit::load(root + "/data/spine.ship", root + "/data/cruiser.refit"); s.big = BigRefit::load(root + "/data/titan.ship", root + "/data/titan.refit"); s.designs.resize(Server::ALL);
        for (int c = 0; c < (dumpCode >= 0 ? 2 : Server::REFIT); c++) { static const char* F[] = {"", "titan", "destroyer", "sniper"}; s.designs[c] = c ? Design::load(root + "/data/" + F[c] + ".ship") : s.refit.make(0); s.makeDesign(c); }
        if (dumpCode >= 0) { puts(s.designMsg[dumpCode >= Server::BIG ? s.bigClass(dumpCode - Server::BIG) : s.refitClass(dumpCode)].c_str()); return 0; }
        if (dump) { puts(s.designMsg[foe].c_str()); return 0; }
        if (!s.listenOn()) { fprintf(stderr, "cannot listen on port %d\n", port); return 1; }
        printf("http://localhost:%d  (%s, bots %d)\n", port, lan ? "LAN open" : "this computer only", bots); fflush(stdout);
        s.run(secs);
    } catch (const std::exception& e) { fprintf(stderr, "error: %s\n", e.what()); return 1; }
}
