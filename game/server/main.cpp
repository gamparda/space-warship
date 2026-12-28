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
#include "ups.h"
#include "refit.h"
#include "voyage.h"
#include "mission.h"
#include "trade.h"
#include "war.h"
#include "battle.h"
#include "task.h"
#include "staff.h"
#include "almanac.h"
#include <ctime>
#include "flight_log.h"
#include "reel.h"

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

struct Player { std::map<int, std::pair<std::shared_ptr<const std::string>, int>> reels; std::map<uint64_t, int> fought; Conn c; bool in = false, shown = false; std::string from; Clock::time_point since = Clock::now(); int ship = -1, cls = 0, alias = -1; bool delta = false; std::map<int, uint32_t> sent; std::map<int, std::vector<uint8_t>> last; std::set<int> knows; int budget = 30;
    Voyage* v = nullptr; bool travel = false, fresh = false; std::string key, name; Dest dest; int home = 0, homeSite = 0; std::set<int> been, done; std::vector<Mission> jobs; Tale tale; int merit = 0, turn = 0, aboard = -1; bool yard = false, career = false; int cr = 0; Ups::Kit kit; struct Own { int cls = 0; Ups::Kit kit; bool down = false; }; struct Mate { int kind = -1, ship = -1; }; std::vector<Mate> mates; int word = 0; bool with(int k) const { for (auto& m : mates) if (m.kind == k) return true; return false; } bool mine(int id) const { for (auto& m : mates) if (m.ship == id && id >= 0) return true; return false; } std::map<int, Own> own; std::array<int, GOODS> cargo{}, spent{}; bool haggle = false;
    struct Duty { int act = -1, place = -1, op = -1; bool on = false; double wait = 0; }; struct Wreck { int kind = -1, sys = 0, site = 0; }; War war; Legacy leg; Duty duty; Wreck wreck; Staff staff; Base base;
    Almanac alm; Watch watch; std::array<int, RUINS> ruins{}; int ruin = -1, foldFrom = -1, foldHard = 2; double almT = 0, ruinT = 0; };      // what has been seen; ruins: what was found in each, a bit for each thing; ruin: the one the captain is in      // duty: what the captain has set out to do in the war, on: it has begun; wreck: a ship of his that lies out there      // own: the other hulls, by kind      // travelling: where, under which name it is kept, last harbour, systems seen, sites finished (system * 100 + site)

struct Server {
    FlightLog flog; std::map<uint64_t, std::unique_ptr<Reel>> reels; int reelNo = 0;
    World w; World* cur = &w; std::unique_ptr<Galaxy> galaxy; std::vector<std::unique_ptr<Voyage>> voyages; std::string saves, pass; int serial = 0; std::vector<std::shared_ptr<const Design>> designs; std::vector<std::string> designMsg; std::string web; int foe = 0; double fate = 1; bool solo = false; Refit refit; BigRefit big; Ups ups, common;
    static constexpr int REFIT = 4;                                              // classes: 0 cruiser as delivered, 1 titan, 2 destroyer, 3 sniper, then 4 + refit code
    static constexpr int BIG = REFIT + Refit::COUNT, ALL = BIG + BigRefit::COUNT, KINDS = 30, PRIZE = 28, MOST = ALL + KINDS - 4;    // and the refits of the 8 km ship after those
    static constexpr int CARRIER = ALL;                                          // the 1.5 km carrier: after everything else, so that no older number changes its meaning. Players ask for it as 4
    static bool isBig(int c) { return c == 1 || (c >= BIG && c < ALL); }
    static bool lone(int c) { return c == 2 || c == 3 || c >= CARRIER; }         // hulls that come in one kind only
    static int kindOf(int c) { return isBig(c) ? 1 : c >= CARRIER ? 4 + c - CARRIER : lone(c) ? c : 0; }      // as the client counts them: 0 cruiser 1 titan 2 destroyer 3 sniper 4 carrier 5 patrol boat 6 tug 7 freighter 8 frigate 9 survey ship 10 interceptor 11 smuggler 12 gunboat 13 ram 14 missile ship
    static int ofKind(int k) { return k >= 4 ? CARRIER + k - 4 : k; }
    struct HullFor { const char *file, *name; int price, rank; double by; int bag; };      // what it costs, from which rank on, how dear its parts are, what is paid for shooting one down
    static constexpr HullFor HULLS[KINDS] = {{"", "순양함", 9500, 2, 1, 160}, {"titan", "전함", 70000, 5, 3, 2500}, {"destroyer", "구축함", 7500, 2, .8, 120}, {"sniper", "저격함", 14000, 3, 1.3, 220}, {"carrier", "항모", 32000, 4, 2, 700}, {"patrol", "초계정", 0, 0, .35, 80}, {"tug", "예인선", 1800, 0, .4, 60}, {"freighter", "화물선", 3200, 1, .5, 90}, {"frigate", "호위함", 4200, 1, .6, 140}, {"survey", "탐사선", 3400, 1, .5, 70}, {"interceptor", "요격함", 5400, 2, .75, 170},
        {"smuggler", "밀수선", 3900, 1, .5, 110}, {"gunboat", "포함", 7000, 2, .8, 160}, {"ram", "충각함", 6200, 2, .75, 150}, {"missile", "미사일함", 11000, 3, 1.1, 200},
        {"courier", "전령선", 2900, 1, .4, 70}, {"jammer", "전자전함", 8600, 2, .9, 170}, {"armored", "장갑순양함", 13500, 3, 1.2, 240}, {"privateer", "사략선", 8200, 2, .85, 180},
        {"greyhound", "고속순양함", 12000, 3, 1.15, 230}, {"wolfhound", "전투순양함", 24000, 4, 1.8, 480}, {"hermit", "공작함", 15000, 3, 1.2, 260}, {"mammoth", "대형 화물선", 16000, 3, 1.3, 260},
        {"crane", "순례선", 18000, 3, 1.3, 240}, {"tortoise", "공성함", 34000, 4, 2.1, 650}, {"mastiff", "기함", 52000, 5, 2.6, 1500}, {"hyena", "누더기 전함", 26000, 4, 2., 700},
        {"dispatch", "연락정", 900, 0, .3, 50}, {"reaver", "해적 기함", 30000, 4, 1.9, 1200}, {"fast", "고속전함", 46000, 5, 2.6, 1600}};
    std::string called(int c, const std::string& n) const { return std::string(HULLS[kindOf(c)].name) + " " + n; }
    int bigClass(int code) { if (code < 0 || code >= BigRefit::COUNT) return 1; int c = BIG + code; if (!designs[c]) { designs[c] = big.make(code); makeDesign(c); } return c; }
    std::vector<std::unique_ptr<Player>> ps; Sock ls = INVALID_SOCKET; int bots = 1, port = 8080; bool lan = false;
    explicit Server(uint64_t seed) : w(seed) {}

    V3 place(V3& face) {
        // 30-45 km ring around the battle centre, as far as possible from everyone else
        bool big = false; for (auto& s : w.ships) big |= isBig(s->cls);
        bool wide = false; for (auto& p : ps) wide |= p->cls == 3 && !p->travel;      // a sniper starts where a sniper wants to be
        double a = w.rng.uni() * 6.2831853, r = ((big ? 4.5e4 : 3e4) + w.rng.uni() * 1.5e4) * (wide ? 3.2 : 1) * (getenv("SHIP_NEAR") ? .2 : 1), h = (w.rng.uni() - .5) * 1.5e4;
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
            static const int GROUP[6] = {2, 3, 2, 10, 8, 2}; int c = foe == 2 ? bots > 6 ? have % 8 == 3 ? 3 : have % 8 == 5 ? ofKind(8) : have % 8 == 6 ? ofKind(10) : have % 8 == 7 ? ofKind(have / 8 % 2 ? 16 : 12 + have / 16 % 3) : 2 : have % 6 > 2 && have % 6 < 5 ? ofKind(GROUP[have % 6]) : GROUP[have % 6] : foe == 3 ? have ? 2 : CARRIER : foe; botNo++;      // strike group: destroyers and snipers
            V3 f, p = place(f); if (c == 3 && len(p) < 7e4) p = p * 1.9; if (c == CARRIER) p = norm(p) * 1.1e5;
            if (c == 0 && bots > 1) { static const std::array<int, 4> PRE[4] = {{0, 1, 0, 3}, {1, 0, 1, 0}, {2, 2, 3, 1}, {3, 1, 3, 2}}; c = refitClass(Refit::code(PRE[botNo % 4])); }       // a lone cruiser is the plain one, a group is mixed
            int id = w.spawn(called(c, std::to_string(botNo)), designs[c], p, f, true); w.find(id)->cls = c; have++; }
        bool big = false; for (auto& p : ps) big |= p->ship >= 0 && !p->v && isBig(p->cls);
        for (auto& s : w.ships) if (s->bot) s->team = big || foe >= 2 ? 1 : 0;                // against a titan the bots hunt as a pack
        if (!humans) w.ships.clear(), w.slugs.clear(), w.missiles.clear();
    }
    // ---------------------------------------------------------------- travelling
    Voyage* open(int sys, V3 at) {
        auto v = std::make_unique<Voyage>(*galaxy, sys, at, w.rng.next()); equip(*v); v->fate = fate; voyages.push_back(std::move(v)); return voyages.back().get();
    }
    void equip(Voyage& v) {
        v.w.ids = w.ids; Voyage* V = &v;
        v.spawn = [this, V](int c, V3 at, V3 face, int team, const std::string& name) {
            botNo++; static const std::array<int, 4> PRE[4] = {{0, 0, 0, 0}, {1, 0, 1, 0}, {0, 1, 0, 3}, {3, 1, 3, 2}}; if (c == 0) c = refitClass(Refit::code(PRE[botNo % 4])); else c = ofKind(c);
            static const char* N[] = {"왼손잡이", "감자", "두 번째 기회", "헛기침", "낮잠", "빈 주머니", "삼촌", "양철 이빨", "식은 커피", "절름발이", "월요일", "작은 불", "소금기", "못난이", "막내", "외눈", "긴 밤", "찬밥", "도둑고양이", "구멍 난 양말", "새벽 네 시", "모래알", "깡통", "늙은 개", "마른기침", "성냥", "쉰 목소리", "꼬리표", "무단횡단", "딸꾹질", "먼지", "헌책"};
            int id = V->w.spawn(called(c, name.empty() ? N[(botNo * 13 + galaxy->sys[V->sys].id * 7) % 32] : name), designs[c], at, face, true); Ship* s = V->w.find(id); s->cls = c; s->team = team; return id;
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
        std::string b = fmt("space-warship 1\nat %d %.3f %.3f %.3f\nhome %d %d\nship %d %d %d %d %d\nbeen", sys, o.x, o.y, o.z, p.home, p.homeSite, isBig(s->cls) ? 1 : lone(s->cls) ? 2 : 0, lone(s->cls) ? kindOf(s->cls) : s->cls == 1 ? -1 : s->cls >= BIG ? s->cls - BIG : s->cls >= REFIT ? s->cls - REFIT : 0, s->parts, s->kills, s->alive ? s->ammo : -1);
        for (int x : p.been) b += " " + std::to_string(x);
        b += "\ndone"; for (int x : p.done) b += " " + std::to_string(x);
        b += "\nhull "; if (s->alive) for (size_t i = 0; i < s->hull.hp.size(); i++) b += char('0' + int(std::ceil(std::clamp(double(s->hull.hp[i]) / std::max(1e-9, s->hull.full(int(i))), 0., 1.) * 9)));
        for (auto& m : p.jobs) b += fmt("\njob %d %d %d %d %d %d %d %d %d %d %d", m.kind, m.sys, m.at, m.pay, m.parts, m.fromSys, m.fromSite, int(m.ready), m.who, m.step, m.alt);
        b += "\ntale"; for (int i = 1; i <= TALES; i++) b += fmt(" %d %d", p.tale.at[i], p.tale.way[i]);
        if (p.career) {
            auto list = [&](int c, const Ups::Kit& kit) { auto& u = tree(c); std::string t; for (size_t i = 0; i < u.nodes.size(); i++) if (kit.lv[i] && !u.nodes[i].root) t += " " + u.nodes[i].key + " " + std::to_string(kit.lv[i] * (kit.off[i] ? -1 : 1)); return t; };
            b += fmt("\npurse %d\nups", p.cr) + list(p.cls, p.kit); for (auto& [k, o] : p.own) if (k != kindOf(p.cls)) b += fmt("\nown %d %d", k, o.cls) + list(o.cls, o.kit);
            for (auto& m : p.mates) b += fmt("\nmate %d", m.kind); for (auto& [k, o] : p.own) if (o.down) b += fmt("\ndown %d", k);
            b += "\ncargo"; for (int g = 0; g < GOODS; g++) b += fmt(" %d %d", p.cargo[g], p.spent[g]);
        }
        if (p.career) b += warLines(p);
        b += almLines(p);
        b += fmt("\nmerit %d %d\nmissiles %d\nend\n", p.merit, p.turn, s->missiles);
        std::error_code e; std::filesystem::create_directories(saves, e); { std::ofstream out(f + ".new", std::ios::binary); out << b; if (!out.flush()) return; } std::filesystem::rename(f + ".new", f, e);
    }
    bool wellKept(Player& p, int& sys, V3& o, std::string& hull, std::array<int, 4>& n) {      // reads it back; a file that makes no sense counts as none
        std::ifstream in(file(p), std::ios::binary); std::string l; if (!in || !std::getline(in, l) || l != "space-warship 1") return false;
        int kind = 0, code = 0; bool end = false; Player q; std::string mine; int S = int(galaxy->sys.size());
        while (std::getline(in, l)) {
            std::istringstream is(l); std::string k; is >> k;
            if (k == "at") is >> sys >> o.x >> o.y >> o.z; else if (k == "home") is >> q.home >> q.homeSite; else if (k == "ship") is >> kind >> code >> n[0] >> n[1] >> n[2];
            else if (k == "been") { for (int x; is >> x;) if (x >= 0 && x < S) q.been.insert(x); } else if (k == "done") { for (int x; is >> x;) q.done.insert(x); } else if (k == "hull") is >> hull; else if (k == "merit") is >> q.merit >> q.turn; else if (k == "job") { Mission m; int r = 0; if (is >> m.kind >> m.sys >> m.at >> m.pay >> m.parts >> m.fromSys >> m.fromSite >> r && ((is >> m.who >> m.step >> m.alt) || (is.clear(), m.who = m.step = m.alt = 0, true)) && sound(*galaxy, m) && q.jobs.size() < MOST_MISSIONS) m.ready = r != 0, q.jobs.push_back(m); } else if (k == "tale") { for (int i = 1, a, w_; i <= TALES && is >> a >> w_; i++) q.tale.at[i] = std::clamp(a, 0, CHAPTERS), q.tale.way[i] = w_ == 1; is.clear(); } else if (k == "missiles") is >> n[3]; else if (k == "purse") { q.career = bool(is >> q.cr); }
            else if (warRead(q, k, is) || almRead(q, k, is)) {} else if (k == "ups") std::getline(is, mine), is.clear(); else if (k == "own") { int h = -1, c = 0; if (is >> h >> c && h >= 0 && h < KINDS && c >= 0 && c < MOST) { if (c >= BIG && c < ALL) c = bigClass(c - BIG); else if (c >= REFIT && c < BIG) c = refitClass(c - REFIT); if (kindOf(c) == h) { std::string t; std::getline(is, t); is.clear(); q.own[h] = {c, kitOf(c, t)}; } } } else if (k == "cargo") for (int g = 0; g < GOODS; g++) { int a = 0, b = 0; is >> a >> b; q.cargo[g] = std::clamp(a, 0, 100000); q.spent[g] = std::clamp(b, 0, 100000000); } else if (k == "mate") { int h = -1; if (is >> h && q.mates.size() < 4 && !q.with(h)) q.mates.push_back({h, -1}); } else if (k == "down") { int h = -1; if (is >> h && q.own.count(h)) q.own[h].down = true; } else if (k == "end") end = true;
            if (is.bad()) return false;
        }
        if (!end || sys < 0 || sys >= S || q.home < 0 || q.home >= S || !finite(o) || len(o) > 2 * galaxy->sys[sys].edge || q.homeSite < 0 || q.homeSite >= std::max<int>(1, int(galaxy->sys[q.home].sites.size()))) return false;
        if (kind == 2 ? code < 2 || code >= KINDS : kind == 1 ? code < -1 || code >= BigRefit::COUNT : code < 0 || code >= Refit::COUNT) return false;
        for (int& x : n) x = std::clamp(x, -1, 100000);
        p.cls = kind == 2 ? ofKind(code) : kind == 1 ? bigClass(code) : refitClass(code); p.home = q.home; p.homeSite = q.homeSite; p.been = q.been; p.done = q.done; p.jobs = q.jobs; p.tale = q.tale; p.merit = std::clamp(q.merit, 0, 10000000); p.turn = std::clamp(q.turn, 0, 10000000); p.career = q.career; p.cr = std::clamp(q.cr, 0, 100000000); p.kit = kitOf(p.cls, mine); p.own = q.own; if (p.career) p.own[kindOf(p.cls)] = {p.cls, p.kit}; p.own[kindOf(p.cls)].down = false; p.mates = q.mates; std::erase_if(p.mates, [&](auto& m) { return !p.career || m.kind == kindOf(p.cls) || !q.own.count(m.kind) || q.own[m.kind].down; }); p.cargo = q.cargo; p.spent = q.spent; if (p.career) { p.war = q.war; p.leg = q.leg; p.duty = q.duty; p.wreck = q.wreck; p.staff = q.staff; p.base = q.base; std::istringstream br(q.name); std::string key; for (int h; br >> h >> key;) { Ups::Kit* t = h == kindOf(p.cls) ? &p.kit : p.own.count(h) ? &p.own[h].kit : nullptr; int i = t ? tree(ofKind(h)).find(key) : -1; if (i >= 0 && t->lv[i]) t->off[i] = 2; } }      // off 2: a relic that came back broken
        p.alm = q.alm; p.ruins = q.ruins;
        return true;
    }
    static void testFaults(Ship& s) { if (const char* t = getenv("SHIP_FAULT")) for (; *t >= '0' && *t < '0' + FCount; t++) s.faults.push_back({*t - '0', 1, 0}); if (getenv("SHIP_BLIND")) { DamageResult r; for (int i = 0; i < s.hull.d->count(); i++) if (int m = s.hull.d->owner[i]; m >= 0 && s.hull.d->modules[m].type == Mod::Sensor) s.hull.damageCell(i, 1e9, r); s.hull.refresh(r); } }          // for tests: broken from the start
    void embark(Player& p) {
        int sys = 0; V3 o; std::string hull; std::array<int, 4> n{2, 0, -1, -1}; bool old = !p.fresh && !file(p).empty() && wellKept(p, sys, o, hull, n);
        if (!old) { sys = p.home = p.homeSite = 0; o = berth(0, 0); p.been = {0}; p.done.clear(); p.jobs.clear(); p.tale = {}; p.merit = p.turn = 0; p.career = p.yard; p.cr = PURSE; p.own.clear(); p.mates.clear(); p.war = {}; p.leg = {}; p.duty = {}; p.wreck = {}; p.staff = {}; p.base = {}; p.cargo = p.spent = {}; if (p.career) p.cls = ofKind(5); p.kit = tree(p.cls).fresh(); if (p.career) p.own[kindOf(p.cls)] = {p.cls, p.kit}; }
        if (!old) p.alm = {}, p.ruins = {};
        if (const char* t = getenv("SHIP_AT")) if (int a = 0, b = 0; sscanf(t, "%d %d", &a, &b) == 2 && a >= 0 && a < int(galaxy->sys.size()) && b >= 0 && b < int(galaxy->sys[a].sites.size())) sys = p.home = a, p.homeSite = b, o = galaxy->sys[a].sites[b].kind == Site::Harbour ? berth(a, b) : galaxy->sys[a].sites[b].pos + V3{5000, 0, 0};      // for tests
        p.v = open(sys, o); Voyage& v = *p.v; int hb = v.harbour(); V3 f = hb >= 0 ? cross(norm(galaxy->sys[sys].sites[hb].pos - v.origin), {0, 0, 1}) : -v.origin; p.ship = v.w.spawn(p.name, yours(p, p.cls), {}, norm(f, {1, 0, 0})); v.crew = {p.ship}; Ship* s = v.w.find(p.ship); s->cls = p.cls; s->team = 2;
        if (old) {
            s->parts = std::max(0, n[0]); s->kills = std::max(0, n[1]); if (n[2] >= 0) s->ammo = std::min(s->ammo, n[2]); if (n[3] >= 0) s->missiles = std::min(s->missiles, n[3]);
            if (hull.size() == s->hull.hp.size()) { DamageResult r; for (size_t i = 0; i < hull.size(); i++) if (s->hull.d->type[i] != Mod::Empty) s->hull.hp[i] = float(s->hull.full(int(i)) * std::clamp(hull[i] - '0', 0, 9) / 9.); s->hull.refresh(r); v.w.kill(*s, -1); if (!s->alive) v.w.respawn(*s, s->pos, {1, 0, 0}), v.w.find(p.ship)->team = 2; }
            else p.cls = s->cls;
        }
        for (int x : p.done) if (x / 100 == sys && x % 100 < int(v.done.size())) v.done[x % 100] = 1;
        callMates(p);
        p.been.insert(sys); p.knows.insert(p.cls); p.c.text(designMsg[p.cls]); p.c.text(fmt("{\"t\":\"hello\",\"i\":%d}", p.ship)); logbook(p); duties(p); yard(p); if (hb >= 0) board(p, hb); warTell(p); crewTell(p); keep(p);
        p.watch = {}; p.ruin = p.foldFrom = -1; almTell(p);
        testFaults(*s); printf("voyage: ship %d in system %d%s\n", p.ship, sys, old ? ", continued" : ""); fflush(stdout);
    }
    void logbook(Player& p) {
        for (size_t i = 0; i < p.v->done.size(); i++) if (p.v->done[i]) p.done.insert(p.v->sys * 100 + int(i));
        std::string b = "{\"t\":\"log\",\"been\":["; for (int x : p.been) b += (b.back() == '[' ? "" : ",") + std::to_string(x);
        b += "],\"done\":["; for (int x : p.done) b += (b.back() == '[' ? "" : ",") + std::to_string(x); p.c.text(b + fmt("],\"home\":[%d,%d]}", p.home, p.homeSite));
    }
    // ---------------------------------------------------------------- the dockyard: a career starts with a patrol boat and buys the rest
    static constexpr int PURSE = 300, FEE = 14;                                    // what a career starts with; credits for one point of merit
    static bool cruiser(int c) { return c == 0 || (c >= REFIT && c < BIG); }
    const Ups& tree(int cls) const { return cruiser(cls) ? ups : common; }         // the cruiser has a tree of its own, all other hulls share one
    Ups::Kit kitOf(int cls, const std::string& l) const {                          // KEY LEVEL KEY LEVEL ..., negative: switched off
        auto& u = tree(cls); auto k = u.fresh(); std::istringstream is(l); std::string n; int v; while (is >> n >> v) if (int i = u.find(n); i >= 0 && v) k.lv[i] = std::clamp(std::abs(v), 1, u.nodes[i].levels()), k.off[i] = v < 0 && u.idle(i); return k;
    }
    std::shared_ptr<const Design> yours(const Player& p, int cls) const { return p.career ? p.staff.aboard(tree(cls).fit(designs[cls], p.kit)) : designs[cls]; }
    void yard(Player& p) {
        if (!p.career) return;
        const Ups& ups = tree(p.cls); int kind = kindOf(p.cls); auto o = Refit::choices(cruiser(p.cls) && p.cls >= REFIT ? p.cls - REFIT : 0); bool first = true; std::string b = fmt("{\"t\":\"yard\",\"k\":%d,\"cr\":%d,\"o\":[%d,%d,%d,%d],\"s\":", kind, p.cr, o[0], o[1], o[2], o[3]) + stats(yours(p, p.cls)) + ",\"N\":{";
        for (size_t i = 0; i < ups.nodes.size(); i++) if (auto& n = ups.nodes[i]; ups.suits(*designs[p.cls], int(i))) { b += fmt("%s\"%s\":[%d,%d,%d,%d,%d,%d,%d,%d]", first ? "" : ",", n.key.c_str(), p.kit.lv[i], n.levels(), int(p.kit.off[i]), ups.cost(p.kit, int(i), HULLS[kind].by * p.base.upsK()), int(ups.beside(p.kit, int(i))), n.slot, n.pick, int(n.relic) + 2 * int(ups.idle(int(i)))); first = false; }
        b += "},\"L\":["; for (auto& [x, y] : ups.links) if (ups.suits(*designs[p.cls], x) && ups.suits(*designs[p.cls], y)) b += (b.back() == '[' ? "" : ",") + ("[\"" + ups.nodes[x].key + "\",\"" + ups.nodes[y].key + "\"]"); b += "],\"H\":[";
        for (int k = 0; k < KINDS; k++) { auto it = p.own.find(k); int c = k == kind ? p.cls : it != p.own.end() ? it->second.cls : ofKind(k); auto d = k == kind ? yours(p, c) : it != p.own.end() ? tree(c).fit(designs[c], it->second.kit) : designs[c]; b += fmt("%s[%d,%d,%d,%d,", k ? "," : "", k, HULLS[k].price, HULLS[k].rank, int(k == kind || it != p.own.end())) + stats(d) + fmt(",%d]", it != p.own.end() && it->second.down ? mending(k) : 0); }
        p.c.text(b + "],\"mate\":[" + [&] { std::string l; for (auto& m : p.mates) l += (l.empty() ? "" : ",") + std::to_string(m.kind); return l; }() + fmt("],\"wings\":%d}", wings(p)));
    }
    // ---------------------------------------------------------------- a second ship that comes along
    static int mending(int k) { return std::max(100, HULLS[k].price / 10); }
    void callMates(Player& p) {
        dropMates(p); Ship* s = p.v ? p.v->w.find(p.ship) : nullptr; if (!s) return; while (int(p.mates.size()) > wings(p)) p.mates.erase(p.mates.begin());      // no room for more: the last ones called stay
        const V3 side = norm(cross(s->bow(), {0, 0, 1}), {0, 1, 0}), pos = s->pos, f = s->bow(), u = s->vel; const double R = s->spec().radius; World& W = p.v->w; int n = 0;
        for (auto& m : p.mates) {
            auto it = p.own.find(m.kind); if (it == p.own.end()) continue; int c = it->second.cls; auto d = tree(c).fit(designs[c], it->second.kit); m.ship = W.spawn(std::string("아군 ") + HULLS[m.kind].name, d, pos + side * (((d->spec.radius + R) * 1.6 + 900) * (n++ % 2 ? -1 : 1)), f, true);
            Ship* q = W.find(m.ship); q->team = 2; q->cls = c; q->chief = p.ship; q->word = p.word; q->vel = u; q->parts = 3;
        }
    }
    void dropMates(Player& p) { for (auto& m : p.mates) { if (p.v && m.ship >= 0) { p.v->w.remove(m.ship); std::erase(p.v->party, m.ship); } m.ship = -1; } }
    void watchMates(Player& p) {                                                   // shot down: towed home, and off duty until somebody pays for it
        for (size_t i = 0; i < p.mates.size(); i++) {
            if (p.mates[i].ship < 0) continue; Ship* m = p.v->w.find(p.mates[i].ship); if (static const char* t = getenv("SHIP_MATE_DIES"); t && m && m->alive && p.v->w.tick % (60 * std::max(1, atoi(t))) == 0) { DamageResult r; for (int i = 0; i < m->hull.d->count(); i++) if (m->hull.d->type[i] == Mod::Core) m->hull.damageCell(i, 1e9, r); m->hull.refresh(r); p.v->w.kill(*m, -1, true); }      // for tests
            if (m && m->alive) continue;
            const int k = p.mates[i].kind; if (auto it = p.own.find(k); it != p.own.end()) it->second.down = true;
            p.c.text(fmt("{\"t\":\"n\",\"k\":\"matelost\",\"v\":%d}", k)); p.mates.erase(p.mates.begin() + i--); yard(p); keep(p);
        }
    }
    void earn(Player& p, int n) { if (p.mates.size()) n = n * 4 / 5; if (p.career && n > 0) { p.cr = std::min(p.cr + n, 100000000); p.c.text(fmt("{\"t\":\"n\",\"k\":\"cash\",\"v\":%d}", n)); } }
    void relic(Player& p, const char* key) {                                       // into the ship we fly, or else into the cruiser at home; what fits nowhere is sold
        if (!p.career) return;
        auto put = [&](int cls, Ups::Kit& k) { auto& u = tree(cls); int i = u.find(key); if (i < 0 || !u.suits(*designs[cls], i) || k.lv[i]) return false; k.lv[i] = 1; return true; };
        if (!put(p.cls, p.kit)) { auto it = p.own.find(0); if (kindOf(p.cls) == 0 || it == p.own.end() || !put(it->second.cls, it->second.kit)) { earn(p, 800); return; } }
         p.c.text(fmt("{\"t\":\"n\",\"k\":\"relic\",\"v\":%d}", key[0] == 'W' ? 0 : 1));
    }
    bool shop(Player& p, Ship& s, const std::string& op, std::istringstream& in) {      // buy KEY, fit KEY, idle KEY 0|1, peek KEY, yard, hull KIND, market, tbuy GOOD N, tsell GOOD N
        if (op == "hull" || op == "mate" || op == "mend" || op == "market" || op == "tbuy" || op == "tsell") return p.career ? deal(p, s, op, in) : true;
        if (op != "buy" && op != "fit" && op != "idle" && op != "peek" && op != "yard") return false;
        if (!p.career) return true;
        if (op == "yard") { yard(p); return true; }
        auto no = [&](const char* w) { p.c.text(std::string("{\"t\":\"no\",\"k\":\"") + op + "\",\"w\":\"" + w + "\"}"); return true; };
        const Ups& ups = tree(p.cls); double by = HULLS[kindOf(p.cls)].by * p.base.upsK(); std::string key; in >> key; int i = ups.find(key); if (i < 0 || !ups.suits(*designs[p.cls], i)) return true;
        const auto& n = ups.nodes[i]; Ups::Kit k = p.kit; int cost = ups.cost(k, i, by), cls = p.cls;
        auto choose = [&] { auto o = Refit::choices(cruiser(p.cls) && p.cls >= REFIT ? p.cls - REFIT : 0); o[n.slot] = n.pick; return Refit::code(o); };
        if (op == "peek") {                                                        // the numbers if it were ours and fitted
            if (k.lv[i] < n.levels() && !n.root) k.lv[i]++; else if (n.slot < 0 && ups.idle(i)) k.off[i] ^= 1;
            std::shared_ptr<const Design> d = designs[cls]; if (n.slot >= 0) { int c = choose(); d = c == 0 ? designs[0] : designs[REFIT + c] ? designs[REFIT + c] : refit.make(c); }
            p.c.text("{\"t\":\"peek\",\"k\":\"" + key + "\",\"s\":" + stats(ups.fit(d, k)) + "}"); return true;
        }
        Voyage& v = *p.v; if (v.harbour() < 0 || v.foes() || s.busy) return no("nowhere"); if (!v.moored(p.ship)) return no("loose");
        if (op == "buy") {
            if (cost < 0) return true; if (!ups.beside(k, i) && !k.lv[i]) return no("far"); if (cost > p.cr) return no("poor");
            if (n.slot >= 0 && (!seaworthy(p, v) || cost > p.cr)) return yard(p), no(cost > p.cr ? "poor" : "broken");
            p.cr -= cost; p.kit.lv[i]++; if (n.slot >= 0) cls = refitClass(choose());
        } else if (op == "fit") { if (n.slot < 0 || !k.lv[i]) return true; if (!seaworthy(p, v)) return yard(p), no("broken"); cls = refitClass(choose()); }
        else { int off = 0; if (!(in >> off) || !ups.idle(i) || !k.lv[i] || k.off[i] > 1) return true; p.kit.off[i] = off != 0; }
        if (cls != p.cls) rebuild(p, s, cls);                                      // other steel
        else {                                                                     // the same ship with other numbers
            std::vector<double> had; for (size_t c = 0; c < s.hull.hp.size(); c++) had.push_back(s.hull.hp[c] / s.hull.full(int(c)));      // and just as worn
            s.hull.d = yours(p, cls); DamageResult r; for (size_t c = 0; c < s.hull.hp.size(); c++) if (s.hull.hp[c] > 0) s.hull.hp[c] = float(s.hull.full(int(c)) * std::min(had[c], 1.));
            s.hull.refresh(r); keep(p);
        }
        yard(p); return true;
    }
    // ---------------------------------------------------------------- other hulls, and cargo
    static double today() { return double(std::time(nullptr) % 86400000); }
    int wings(const Player& p) const { return std::max(int(designs[p.cls]->spec.wing), p.base.berths()); }      // the docks of the base are manned as well
    int room(const Player& p) const { return int(yours(p, p.cls)->spec.hold); }
    static int load(const Player& p) { int n = 0; for (int x : p.cargo) n += x; return n; }
    void market(Player& p) {                                                       // what it costs here, and the best price among the places we have been to
        int h = p.v->harbour(); if (!p.career || h < 0) return;
        double t = today(); std::string b = fmt("{\"t\":\"market\",\"cr\":%d,\"cap\":%d,\"L\":[", p.cr, room(p));
        for (int g = 0; g < GOODS; g++) {
            Price q = priceFor(p, p.v->sys, h, g, t); int bs = -1, bp = 0; for (int y : p.been) if (y != p.v->sys) for (size_t k = 0; k < galaxy->sys[y].sites.size(); k++) if (galaxy->sys[y].sites[k].kind == Site::Harbour) if (int v = priceFor(p, y, int(k), g, t).sell; v > bp) bp = v, bs = y;
            b += fmt("%s[%d,%d,%d,%d,%d,%d]", g ? "," : "", q.buy, q.sell, p.cargo[g], p.spent[g], bs, bp);
        }
        p.c.text(b + "]}");
    }
    Price priceFor(const Player& p, int sys, int site, int g, double t) const { Price q = priceOf(sys, site, g, t); if (double b = yours(p, p.cls)->spec.bulk; b > 1) q.sell = std::max(q.sell, std::min(q.buy - 1, int(q.sell * b + .5))); if (p.tale.told(2)) q.sell = std::max(q.sell, std::min(q.buy - 1, int(q.sell * 1.04 + .5))); return q; }      // Captain Oh has put in a word
    bool deal(Player& p, Ship& s, const std::string& op, std::istringstream& in) {
        auto no = [&](const char* w) { p.c.text(std::string("{\"t\":\"no\",\"k\":\"") + op + "\",\"w\":\"" + w + "\"}"); return true; };
        Voyage& v = *p.v; int h = v.harbour(); if (h < 0 || v.foes() || s.busy) return no("nowhere"); if (op == "market") { market(p); return true; }
        if (!v.moored(p.ship)) return no("loose");
        if (op == "mate" || op == "mend") {                                        // mate KIND: that one comes along, -1: nobody. mend KIND: made good again
            int k = -2, on = 1; if (!(in >> k)) return true; in >> on; if (op == "mate" && (k == -1 || !on)) { dropMates(p); std::erase_if(p.mates, [&](auto& m) { return k == -1 || m.kind == k; }); callMates(p); yard(p); keep(p); return true; }
            auto it = p.own.find(k); if (it == p.own.end() || k == kindOf(p.cls)) return true;
            if (op == "mend") { if (!it->second.down) return true; if (p.cr < mending(k)) return no("poor"); p.cr -= mending(k); it->second.down = false; }
            else { if (it->second.down) return no("broken"); if (p.with(k)) return true; dropMates(p); p.mates.push_back({k, -1}); callMates(p); }
            yard(p); keep(p); return true;
        }
        if (op == "hull") {
            int k = -1; if (!(in >> k) || k < 0 || k >= KINDS || k == kindOf(p.cls)) return true;
            auto it = p.own.find(k); if (it == p.own.end()) { if (k == PRIZE) return no("prize"); if (rankOf(p.merit) < HULLS[k].rank) return no("rank"); if (p.cr < HULLS[k].price) return no("poor"); }
            int c = it == p.own.end() ? ofKind(k) : it->second.cls; auto kit = it == p.own.end() ? tree(c).fresh() : it->second.kit;
            if (load(p) > int(tree(c).fit(designs[c], kit)->spec.hold)) return no("cargo");
            if (it != p.own.end() && it->second.down) return no("broken"); if (!seaworthy(p, v)) return yard(p), no("broken"); if (it == p.own.end() && p.cr < HULLS[k].price) return yard(p), no("poor"); int old = kindOf(p.cls); dropMates(p); for (auto& m : p.mates) if (m.kind == k) m.kind = old;
            if (it == p.own.end()) p.cr -= HULLS[k].price;
            p.own[kindOf(p.cls)] = {p.cls, p.kit}; p.kit = kit; p.own[k] = {c, kit}; rebuild(p, s, c); callMates(p); yard(p); market(p); return true;
        }
        int g = -1, n = 0; if (!(in >> g >> n) || g < 0 || g >= GOODS || n <= 0) return true;
        Price q = priceFor(p, v.sys, h, g, today());
        if (op == "tbuy") { n = std::min({n, room(p) - load(p), p.cr / q.buy}); if (n <= 0) return no(room(p) <= load(p) ? "full" : "poor"); p.cr -= n * q.buy; p.cargo[g] += n; p.spent[g] += n * q.buy; }
        else { n = std::min(n, p.cargo[g]); if (n <= 0) return true; p.cr = std::min(p.cr + n * q.sell, 100000000); p.spent[g] -= int(std::int64_t(p.spent[g]) * n / p.cargo[g]); p.cargo[g] -= n; }
        market(p); yard(p); keep(p); return true;
    }
    int worth(const Player& p) const { int n = 0; for (int g = 0; g < GOODS; g++) n += p.spent[g]; return n; }
#include "war_server.h"
#include "ruin_server.h"
    // ---------------------------------------------------------------- missions
    std::vector<Mission> offers(const Player& p, int site) const { auto L = taleBoard(*galaxy, p.v->sys, site, p.tale, rankOf(p.merit), p.jobs), M = missionBoard(*galaxy, p.v->sys, site, p.turn, p.jobs); if (Mission m; p.career && rankOf(p.merit) >= 3 && !p.own.count(PRIZE) && kindOf(p.cls) != PRIZE && std::none_of(p.jobs.begin(), p.jobs.end(), prized) && prizeJob(*galaxy, p.v->sys, site, p.turn, m)) L.push_back(m); L.insert(L.end(), M.begin(), M.end()); return L; }
    static bool prized(const Mission& m) { return m.kind == Mission::Bounty && !m.who && m.alt; }      // those with a name first
    std::string line(const Mission& m) const { if (m.who) { Boss b = m.kind == Mission::Bounty ? bossOf(*galaxy, m.sys, m.at) : Boss{0, ""}; return fmt("[%d,%d,%d,%d,%d,%d,%.0f,%d,\"%s\",%d,%d,%d]", m.kind, m.sys, m.at, m.pay, m.parts, int(m.ready), m.t, b.kind, b.name, m.who, m.step, m.alt); } if (prized(m)) { Boss b = prizeShip(); return fmt("[%d,%d,%d,%d,%d,%d,%.0f,%d,\"%s\",0,0,1]", m.kind, m.sys, m.at, m.pay, m.parts, int(m.ready), m.t, b.kind, b.name); } if (m.kind == Mission::Bounty) { Boss b = bossOf(*galaxy, m.sys, m.at); return fmt("[%d,%d,%d,%d,%d,%d,%.0f,%d,\"%s\"]", m.kind, m.sys, m.at, m.pay, m.parts, int(m.ready), m.t, b.kind, b.name); } return fmt("[%d,%d,%d,%d,%d,%d,%.0f]", m.kind, m.sys, m.at, m.pay, m.parts, int(m.ready), m.t); }
    void duties(Player& p) { std::string b = fmt("{\"t\":\"jobs\",\"merit\":%d,\"rank\":%d,\"L\":[", p.merit, rankOf(p.merit)); for (auto& m : p.jobs) b += (b.back() == '[' ? "" : ",") + line(m); p.c.text(b + "]}"); }
    void board(Player& p, int site) { std::string b = fmt("{\"t\":\"board\",\"sy\":%d,\"st\":%d,\"L\":[", p.v->sys, site); for (auto& m : offers(p, site)) b += (b.back() == '[' ? "" : ",") + line(m); p.c.text(b + "]}"); }
    void reopen(Player& p, const Mission& m) { if (!m.clears()) return; p.done.erase(m.sys * 100 + m.at); if (p.v->sys == m.sys && m.at < int(p.v->done.size())) p.v->done[m.at] = 0; }      // somebody is there again
    void paid(Player& p, Ship& s, int h) {                                       // at a harbour: what was brought, and what is owed
        int sum = 0; double fee = 0; const Spec& S = yours(p, p.cls)->spec; for (auto& m : p.jobs) { if (m.kind == Mission::Courier && m.sys == p.v->sys && m.at == h) m.ready = true; if (m.ready) sum += m.pay, fee += m.pay * (m.kind == Mission::Courier ? (1 + std::min(S.hold, 200.) / 250) * S.post : m.kind == Mission::Survey ? S.survey : 1) * (m.kind == Mission::Courier && p.tale.told(1) ? 1.2 : m.kind == Mission::Survey && p.tale.told(4) ? 1.3 : 1), s.parts += p.tale.told(3) ? m.parts * 3 / 2 : m.parts, p.turn++; }
        for (auto& m : p.jobs) if (m.ready) p.staff.learn(Staff::Job, true, p.base.step(Base::Quarters)), warJob(p, m);
        for (auto& m : p.jobs) if (m.ready && m.who && p.tale.at[m.who] == m.step) { p.tale.at[m.who]++; if (m.step == FORK) p.tale.way[m.who] = m.alt; p.c.text(fmt("{\"t\":\"tale\",\"w\":%d,\"s\":%d,\"a\":%d}", m.who, m.step, m.step < FORK ? 0 : p.tale.way[m.who])); }
        std::erase_if(p.jobs, [](auto& m) { return m.ready; }); if (sum) { int r = rankOf(p.merit); p.merit += sum; earn(p, int(std::lround(fee * FEE))); p.c.text(fmt("{\"t\":\"n\",\"k\":\"paid\",\"v\":%d}", sum)); if (rankOf(p.merit) > r) p.c.text(fmt("{\"t\":\"n\",\"k\":\"rank\",\"v\":%d}", rankOf(p.merit))); }
        duties(p); board(p, h); yard(p); market(p);
    }
    void missions(Player& p) {                                                   // every step
        Voyage& v = *p.v; Ship* s = v.w.find(p.ship); if (!s) return;
        if (p.career && v.lead == p.ship) v.demand = 60 + 60 * galaxy->sys[v.sys].danger + worth(p) / 5;       // they can smell what is in the hold
        else if (!p.career && v.lead == p.ship) v.demand = 0;
        if (!s->alive && load(p)) p.cargo = p.spent = {};                          // gone with the ship
        for (auto& m : p.jobs) if (m.kind == Mission::Bounty && m.sys == v.sys && !m.ready) v.bounty = m.at, v.prize = !m.who && m.alt;
        if (p.jobs.empty()) return;
        bool news = false; auto tell = [&](Mission& m) { m.ready = news = true; p.c.text(fmt("{\"t\":\"n\",\"k\":\"jobdone\",\"v\":%d}", m.kind)); };
        for (size_t i = 0; i < p.jobs.size(); i++) {
            Mission& m = p.jobs[i]; if (m.ready) continue;
            if (m.kind == Mission::Siege) {
                if (v.sys == m.sys && v.harbour() == m.at && s->alive && v.besieged == 0) v.siege(2 + galaxy->sys[m.sys].danger / 2);
                else if (v.sys == m.sys && v.besieged == 2) { v.besieged = 0; tell(m); }
                else if (v.besieged != 1) { v.besieged = 0; p.jobs.erase(p.jobs.begin() + i--); news = true; p.c.text("{\"t\":\"n\",\"k\":\"jobgone\",\"v\":0}"); }
            } else if (v.sys != m.sys) { if (m.t > 0) m.t = 0, news = true; continue; }
            else if (m.clears()) { if (m.at < int(v.done.size()) && v.done[m.at]) tell(m); }
            else if (m.kind == Mission::Survey) {
                int b; double alt = v.altitude(v.origin + s->pos, b); const Body& B = galaxy->sys[m.sys].bodies[m.at]; bool there = v.mode == Voyage::Free && s->alive && b == m.at && alt < std::max(B.stop * 1.6, B.r * .5);
                double was = m.t; m.t = there ? m.t + DT : 0; if (int(was) != int(m.t)) news = true; if (m.t >= SURVEY) tell(m);
            }
        }
        if (news) duties(p);
    }
    void depart(Player& p) {
        if (!p.v) { w.remove(p.ship); return; }
        keep(p); dropMates(p); Voyage* v = p.v; v->w.remove(p.ship); std::erase(v->crew, p.ship); std::erase(v->party, p.ship); p.v = nullptr; p.ship = -1;
        std::erase_if(voyages, [&](auto& q) { return q->crew.empty(); });
    }
    void rebuild(Player& p, Ship& s, int cls) {                                    // a different ship at the same berth
        Voyage& v = *p.v; auto n = std::make_unique<Ship>(s.id, s.name, yours(p, cls)); n->pos = s.pos; n->vel = s.vel; n->q = s.q; n->in.aim = s.bow(); n->team = 2; n->kills = s.kills; n->parts = p.career ? s.parts : std::max(3, s.parts); n->cls = p.cls = cls; n->alias = s.alias; n->hull.version = s.hull.version + 1; bool xo = s.xo, tied = v.moored(s.id); int say = tied ? s.dk->say : 0;
        v.w.release(s.id); Ship* q = v.w.adopt(std::move(n)); v.w.order(*q, xo); if (tied) v.berth(q->id, true), q->dk->say = say; p.last.erase(q->alias); if (p.knows.insert(cls).second) p.c.text(designMsg[cls]); p.c.text(fmt("{\"t\":\"refit\",\"c\":%d}", cls)); keep(p);
    }
    double yardBy(const Player& p) const { int mines = 0; if (p.war.no >= 0 && p.war.end == War::Open) for (auto& a : p.war.at) mines += a.owner == 2 && a.kind == War::Works; return p.base.upsK() * (1 - .1 * std::min(mines, 3)); }      // mines of ours and our own workshop make it cheaper
    int repairBill(const Player& p, double worn) const { return p.career ? repairCost(HULLS[kindOf(p.cls)].price, worn, yardBy(p)) : 0; }      // the boat every captain has is seen to for nothing
    std::array<int, 3> serve(Player& p, Voyage& v) {                               // repaired as far as the money goes, then spare parts, those only out of what can be spared: paid, still owed, parts bought
        Ship* q = v.w.find(p.ship); int bill = repairBill(p, q->hull.worn()), can = std::min(p.cr, bill), each = repairBill(p, PART_MENDS), n = std::max(0, 3 - q->parts);
        if (each) n = std::min(n, (p.cr - can) / 2 / each);
        if (!v.dock(p.ship, bill ? double(can) / bill : 1, q->parts + n)) return {0, bill, 0};
        p.cr -= can + n * each; return {can + n * each, bill - can, n};
    }
    void made(Player& p, Voyage& v) {                                              // fast to the harbour: paid, repaired, armed. The pay for the jobs first: it may be what the repair is paid with
        int h = v.harbour(); Ship* q = v.w.find(p.ship); if (h < 0 || !q || !q->alive || v.foes()) return;
        p.home = v.sys; p.homeSite = h; paid(p, *q, h); auto [cost, owed, n] = serve(p, v); q = v.w.find(p.ship); p.last.erase(q->alias);
        p.c.text(fmt("{\"t\":\"n\",\"k\":\"docked\",\"v\":%d,\"left\":%d,\"parts\":%d,\"each\":%d}", cost, owed, n, repairBill(p, PART_MENDS))); logbook(p); if (cost) yard(p), market(p); keep(p);
    }
    bool seaworthy(Player& p, Voyage& v) {                                             // no other steel for a ship whose repair is not paid; if the money is there by now, it is done
        Ship* q = v.w.find(p.ship); if (!repairBill(p, q->hull.worn())) return true;
        int now = p.cr; auto [cost, owed, n] = serve(p, v); p.last.erase(v.w.find(p.ship)->alias); if (now != p.cr) p.c.text(fmt("{\"t\":\"n\",\"k\":\"docked\",\"v\":%d,\"left\":%d,\"parts\":%d,\"each\":%d}", cost, owed, n, repairBill(p, PART_MENDS))); return !owed;
    }
    static std::string pier(const Voyage& v, const Ship& s) {                      // the berth, how the ship lies to it, and every open nozzle
        std::string j; bool f = true; for (auto& o : v.w.ships) if (o->dk && o->alive && !o->dk->rig->big) { j += fmt("%s[%d,%.0f,%d,%.2f,%.0f]", f ? ",\"bt\":[" : ",", o->dk->berth, o->dk->cx, int(o->dk->phase == Dock::Held), o->dk->rig->wide, o->dk->rig->boom); f = false; } if (!f) j += "]";
        if (!s.dk) return j;
        const Dock& k = *s.dk; std::string u; for (double x : k.u) u += char('0' + int(std::ceil(std::clamp(x, 0., 1.) * 40)));
        return j + fmt(",\"dk\":{\"ph\":%d,\"b\":%d,\"cx\":%.1f,\"big\":%d,\"hand\":%d,\"tilt\":%.2f,\"gap\":%.2f,\"t\":%.1f,\"e\":", k.phase, k.berth, k.cx, int(k.rig->big), int(k.hand), k.tilt, k.gap, k.all) + v3(k.togo, 2) + ",\"v\":" + v3(k.rate, 3) + ",\"u\":\"" + (u.find_first_not_of('0') == std::string::npos ? "" : u) + "\"}";
    }
    bool travel(Player& p, Ship& s, const std::string& op, std::istringstream& in) {
        Voyage& v = *p.v; auto no = [&](const std::string& why) { if (!why.empty()) p.c.text("{\"t\":\"no\",\"k\":\"" + op + "\",\"w\":\"" + why + "\"}"); return true; }; int i = 0;
        auto ask = [&](int to) { for (auto& q : ps) if (q->v == &v && q->ship != p.ship) q->c.text(fmt("{\"t\":\"ask\",\"n\":\"%s\",\"i\":%d}", s.name.c_str(), to)); };
        bool busy = v.mode != Voyage::Free && v.lead != p.ship;
        if (ruinOp(p, s, op, in)) return true;
        if (op == "dest") { char k = 0; if (!(in >> k)) return true; bool lead = v.mode == Voyage::Cruise && v.lead == p.ship; Dest was = v.dest; if (k != '-' && !(in >> i)) return true; v.head(k == '-' ? Dest{} : Dest{k, i}); p.dest = v.dest; if (!lead) v.dest = was; return true; }
        if (op == "cruise") { if (busy || !(in >> i)) return true; bool was = v.mode == Voyage::Free; if (was) v.fate = p.career && !p.merit ? 0 : fate;          // nobody lies in wait for a captain on the very first job
            if (was && i) v.head(p.dest); std::string e = v.cruise(p.ship, i != 0); if (e.empty() && i && was) ask(-1); return no(e); }
        if (op == "jump") { if (busy || !(in >> i)) return true; int n = 2; in >> n; std::string e = v.jump(p.ship, i, n < 1 || n > 5 ? 2 : n); if (e.empty()) ask(i); return no(e); }
        if (op == "roam") { if (busy) return true; if (v.mode == Voyage::Cruise) { v.head({}); v.hand = true; p.dest = {}; return true; } if (v.mode != Voyage::Free) return true; v.head({}); return no(v.cruise(p.ship, true)); }      // no goal: by hand
        if (op == "thr" && v.mode == Voyage::Cruise && v.lead == p.ship) { double a; if (in >> a && std::isfinite(a)) { v.gear = std::clamp(a, 0., 1.); if (a > 0) s.in.brake = false; } return true; }
        if (op == "answer") {                                                      // 1: pay the pirates
            if (!v.asked || !(in >> i)) return true; if (i && p.cr < v.asked) p.cr = 0, s.parts = 0, yard(p);      // not enough: they take what there is, and the spare parts
            else if (i) p.cr -= v.asked, yard(p);
            v.answer(i != 0); return true;
        }
        if (op == "fold") { if (in >> i) v.fold(p.ship, i); return true; }
        if (op == "go") { if ((v.mode == Voyage::Charge || v.mode == Voyage::JumpCharge) && s.alive && std::find(v.party.begin(), v.party.end(), p.ship) == v.party.end()) v.along(p.ship); return true; }
        if (op == "enter") {                                                       // over to a dead ship: which one, what kind, how much lies in it
            int h = v.hulk(p.ship); Ship* o = v.w.find(h); if (!o) return no(v.foes() ? "foes" : "nohulk"); p.aboard = h; s.tracks[h].id = h; int k = kindOf(o->cls);
            p.c.text(fmt("{\"t\":\"aboard\",\"i\":%d,\"k\":%d,\"left\":%d,\"n\":\"%s\"}", aliasOf(h), k, v.finds(h), o->name.c_str())); return true;
        }
        if (op == "exit") { p.aboard = -1; return true; }
        if (op == "loot") {
            int left = v.loot(p.ship, p.aboard); if (left < 0) return no("empty");
            earn(p, int(60 * yours(p, p.cls)->spec.salvage)); if (!left) { p.merit += 10, duties(p); if (galaxy->sys[v.sys].danger >= 4) relic(p, "Wd"); }
            yard(p);
            p.c.text(fmt("{\"t\":\"n\",\"k\":\"loot\",\"v\":%d}", left)); logbook(p); keep(p); return true;
        }
        if (op == "drill") return no(v.drill(p.ship));
        if (op == "work") return no(v.work(p.ship));
        if (op == "board") { if (int h = v.harbour(); h >= 0) board(p, h); return true; }
        if (op == "take") {                                                        // kind, system, place: must hang on this board
            Mission m; int h = v.harbour(); if (!(in >> m.kind >> m.sys >> m.at)) return true; bool old = !(in >> m.who >> m.alt); if (old) m.who = m.alt = 0; auto it = [&](const Mission& o) { return o.same(m) || (old && o.kind == m.kind && o.sys == m.sys && o.at == m.at); }; if (h < 0) return no("nowhere"); if (v.foes()) return no("foes"); if (p.jobs.size() >= MOST_MISSIONS) return no("full");
            for (auto& o : offers(p, h)) if (it(o)) { p.jobs.push_back(o); reopen(p, o); logbook(p); duties(p); board(p, h); keep(p); return true; }
            return no("gone");
        }
        if (op == "drop") { Mission m; if (!(in >> m.kind >> m.sys >> m.at)) return true; bool old = !(in >> m.who >> m.alt); if (old) m.who = m.alt = 0; if (std::erase_if(p.jobs, [&](auto& o) { return o.same(m) || (old && o.kind == m.kind && o.sys == m.sys && o.at == m.at); })) { if (m.kind == Mission::Siege && v.besieged == 1) v.besieged = 0, v.waves = 0; duties(p); if (int h = v.harbour(); h >= 0) board(p, h); keep(p); } return true; }
        if (op == "save") { keep(p); return true; }                            // the window is about to close
        if (op == "dock") { int h = v.reach(s); if (h < 0) return no("nowhere"); if (v.foes()) return no("foes"); int now = 0; in >> now; return no(v.berth(p.ship, now != 0)); }      // the pilot brings us in; 1: skip the way there
        if (op == "undock") { int now = 0; in >> now; v.unberth(p.ship, now != 0); return true; }          // 1: skip the way out
        if (op == "dkhand") { if (in >> i; s.dk) s.dk->take(s, i != 0); return true; }
        if (op == "dkpush") { double x, y, z; if (in >> x >> y >> z >> i && finite(V3{x, y, z}) && s.dk) { auto c = [](double q) { return std::clamp(q, -1., 1.); }; s.dk->push = {c(x), c(y), c(z)}; s.dk->stop = i != 0; } return true; }
        if (warOrder(p, s, op, in) || shop(p, s, op, in)) return true;
        if (op == "refit") {
            if (p.career && kindOf(p.cls) != 1) return no("nowhere");                // a career buys it; only the great ship is fitted out at will
            if (v.harbour() < 0 || v.foes() || s.busy) return no("nowhere"); if (!v.moored(p.ship)) return no("loose");
            std::vector<int> o; for (int x; o.size() < 9 && in >> x; ) o.push_back(x);
            if (!in.eof() || (o.size() == 1 ? o[0] < 0 || o[0] >= KINDS : std::any_of(o.begin(), o.end(), [](int x) { return x < 0 || x > 3; }))) return true;
            if (p.career && o.size() != 8) return true;
            if (o.size() == 1 && o[0] > 0) rebuild(p, s, ofKind(o[0]));          // another hull as it was delivered
            else if (o.size() == 4) rebuild(p, s, refitClass(Refit::code({o[0], o[1], o[2], o[3]}))); else if (o.size() == 8) if (BigRefit::Opt q; std::copy(o.begin(), o.end(), q.begin()), BigRefit::code(q) >= 0) rebuild(p, s, bigClass(BigRefit::code(q)));
            return true;
        }
        if (op == "respawn") {
            if (s.alive || s.deadFor <= 5) return true;
            if (p.duty.on) sunk(p);                                                // the battle goes on without us, and we hear how it ended
            const auto& N = galaxy->sys[p.home].sites; V3 o = p.homeSite < int(N.size()) ? berth(p.home, p.homeSite) : V3{1e11, 0, 0}; dropMates(p); auto me = v.w.release(p.ship); std::erase(v.crew, p.ship); std::erase(v.party, p.ship); int parts = std::max(1, me->parts / 2);
            p.v = open(p.home, o); p.v->crew = {p.ship}; Ship* q = p.v->w.adopt(std::move(me)); p.v->w.respawn(*q, {}, {1, 0, 0}); q->team = 2; q->parts = parts; for (int x : p.done) if (x / 100 == p.home && x % 100 < int(p.v->done.size())) p.v->done[x % 100] = 1;
            if (int tow = std::min(p.cr, repairBill(p, 1))) p.cr -= tow, yard(p), p.c.text(fmt("{\"t\":\"n\",\"k\":\"towed\",\"v\":%d}", tow));      // going down is never cheaper than coming home
            callMates(p); p.dest = {}; std::erase_if(voyages, [&](auto& x) { return x->crew.empty(); }); keep(p); return true;
        }
        return false;
    }
    std::string wing(const Player& p, const Voyage& v) const { std::string l; for (auto& m : p.mates) if (m.ship >= 0) l += fmt("%s[%d,%.2f]", l.empty() ? ",\"wg\":[" : ",", m.ship, whole(v.w, m.ship)); return l.empty() ? l : l + fmt("],\"wo\":%d", p.word); }
    static double whole(const World& w, int id) { for (auto& s : w.ships) if (s->id == id) { double a = 0, b = 0; for (size_t i = 0; i < s->hull.hp.size(); i++) if (s->hull.d->type[i] != Mod::Empty) a++, b += s->hull.hp[i] > 0; return b / std::max(1., a); } return 0; }      // share of its cells that are left
    std::string talks(const Voyage& v) const { return v.asked ? fmt(",\"tl\":[%d,%.0f]", v.asked, v.talkT) : ""; }
    std::string nav(const Player& p, const Voyage& v, const Ship& s) const {
        int b, hk = v.hulk(s.id); Dest d = v.mode == Voyage::Free || std::find(v.party.begin(), v.party.end(), s.id) == v.party.end() ? p.dest : v.dest; double alt = v.altitude(v.origin + s.pos, b); std::string j = fmt(",\"nav\":{\"z\":%llu,\"sy\":%d,\"o\":[%.2f,%.2f,%.2f],\"dv\":[%.1f,%.1f,%.1f],\"md\":%d,\"mt\":%.2f,\"mf\":%.2f,\"sp\":%.0f,\"d\":\"%c\",\"di\":%d,\"gl\":%d", (unsigned long long)(reinterpret_cast<uintptr_t>(&v) >> 4 & 0xffffffff), v.sys, v.origin.x, v.origin.y, v.origin.z, v.drift.x, v.drift.y, v.drift.z, int(v.mode), v.t, v.full, v.speed, d.kind ? d.kind : '-', d.i, v.goal);
        return j + fmt(",\"ld\":%d,\"ge\":%.2f,\"alt\":%.0f,\"b\":%d,\"pin\":%d,\"hb\":%d,\"hr\":%d,\"foe\":%d,\"pa\":%d,\"job\":%d,\"jt\":%.1f,\"cr\":%d,\"fo\":%d,\"hk\":%d,\"hn\":%d", int(v.lead == s.id), v.gear, alt, b, int((v.mode == Voyage::Charge || v.mode == Voyage::JumpCharge) && v.pinned()), v.call(s), v.reach(s), v.foes(), s.parts, v.job, v.jobT, int(v.crew.size()), v.level, hk >= 0 ? const_cast<World&>(v.w).find(hk)->alias : -1, hk >= 0 ? v.finds(hk) : 0) + ruinNav(p, v, s) + wing(p, v) + talks(v) + pier(v, s) + "}";
    }
    // ---------------------------------------------------------------- fights to be watched again
    void film(World& w, Voyage* v) {
        auto it = reels.find(w.serial);
        if (it == reels.end()) {
            if (std::none_of(w.events.begin(), w.events.end(), [](auto& e) { return e.type == Event::Fire || e.type == Event::SpinalFire || e.type == Event::Launch || e.type == Event::Hit; })) return;
            auto r = std::make_unique<Reel>(); r->t0 = w.tick; r->no = ++reelNo; if (v) r->sys = v->sys, r->at = v->origin, r->base = v->moved; for (auto& s : w.ships) if (s->real() || s->alive) r->enter(*s);
            it = reels.emplace(w.serial, std::move(r)).first;
        }
        Reel& r = *it->second; if (v && v->battle && r.rule < 0) r.rule = v->battle->rule(), r.mid = r.at + (v->moved - r.base) + (r.rule == 3 ? v->battle->station : v->battle->centre);
        r.step(w, v ? v->moved - r.base : V3{}); bool here = false;
        for (auto& p : ps) if (p->ship >= 0 && &at(*p) == &w) { here = true; int k = r.line(p->ship); if (k != 0xFFFF) { auto f = p->fought.find(w.serial); if (f == p->fought.end() || f->second != k) p->fought[w.serial] = k; } }
        double calm = r.t - r.lastShot; bool foes = v ? v->foes() > 0 : true, big = v && (v->battle || v->task);
        if (!here || calm > (big ? 150 : foes ? 45 : Reel::QUIET) || (r.full && ps.size() == 1)) wrap(w.serial);
    }
    void wrap(uint64_t place) {                                                   // it is over: everybody who was in it may have it
        auto it = reels.find(place); if (it == reels.end()) return;
        std::shared_ptr<const std::string> o; Reel& r = *it->second; if (r.worth()) o = r.finish(designMsg);
        for (auto& p : ps) if (auto f = p->fought.find(place); f != p->fought.end()) {
            if (o) { p->reels[r.no] = {o, f->second}; if (p->reels.size() > 3) p->reels.erase(p->reels.begin()); p->c.text(fmt("{\"t\":\"reel\",\"no\":%d,\"size\":%zu,\"me\":%d}", r.no, o->size(), f->second)); }
            p->fought.erase(f);
        }
        reels.erase(it);
    }
    void films() {
        std::set<uint64_t> live{w.serial}; for (auto& v : voyages) live.insert(v->w.serial);
        std::vector<uint64_t> gone; for (auto& [k, r] : reels) if (!live.count(k)) gone.push_back(k);
        for (auto k : gone) wrap(k);
    }
    void sail(int n) {                                                           // one step of every place somebody is in
        for (size_t k = 0; k < voyages.size(); k++) {
            Voyage& v = *voyages[k]; v.step(); sendEvents(v.w); film(v.w, &v);
            for (auto& p : ps) if (p->v == &v) { missions(*p); warStep(*p); almStep(*p); watchMates(*p); if (p->aboard >= 0 && !v.within(p->ship, p->aboard)) { p->aboard = -1; p->c.text("{\"t\":\"n\",\"k\":\"thrown\",\"v\":0}"); } }
            for (auto& e : std::vector<Note>(v.notes)) if (e.k == "dkhard") for (auto& p : ps) if (p->v == &v && p->ship == e.ship) made(*p, v);
            if (flog.on()) { flog.t = n * DT; for (auto& e : v.notes) flog.line(flog.head('n', e.ship) + " " + e.k + " " + std::to_string(e.v)); for (auto& p : ps) if (p->v == &v) if (Ship* s = v.w.find(p->ship)) flog.ship(v, *s, p->dest, n % (s->dk ? 12 : 30) == 0); }
            for (auto& e : v.notes) {
                if (e.k == "hand" || e.k == "arrive") for (auto& p : ps) if (p->v == &v) p->dest = {};
                if (e.k == "arrive") for (auto& p : ps) if (p->v == &v) { p->been.insert(v.sys); for (int x : p->done) if (x / 100 == v.sys && x % 100 < int(v.done.size())) v.done[x % 100] = 1; }
                for (auto& p : ps) if (p->v == &v && (e.ship < 0 || e.ship == p->ship || e.k == "crash")) p->c.text(fmt("{\"t\":\"n\",\"k\":\"%s\",\"v\":%d}", e.k.c_str(), e.k == "flee" || e.k == "fled" || e.k == "yield" || e.k == "prize" || e.k == "boss" ? aliasOf(e.v) : e.v));
                if (e.k == "prize") for (auto& p : ps) if (p->v == &v && p->career && !p->own.count(PRIZE) && std::any_of(p->jobs.begin(), p->jobs.end(), [&](auto& m) { return prized(m) && m.sys == v.sys; })) { int c = ofKind(PRIZE); p->own[PRIZE] = {c, tree(c).fresh()}; p->own[PRIZE].down = true; yard(*p); keep(*p); }      // towed in; the yard has to put her right first
                if (e.k == "yield") if (Ship* o = v.w.find(e.v)) for (auto& p : ps) if (p->v == &v) earn(*p, HULLS[kindOf(o->cls)].bag * 3 / 2), yard(*p);      // they hand over what they have
                if (e.k == "clear" && e.v == 4 && galaxy->sys[v.sys].danger >= 4) for (auto& p : ps) if (p->v == &v) relic(*p, "Dg"), yard(*p);
                if (e.k == "arrive" || e.k == "found" || e.k == "clear") for (auto& p : ps) if (p->v == &v) { logbook(*p); keep(*p); }
            }
            bool off = false; for (auto& e : v.notes) off |= e.k == "cruise" || e.k == "jump"; v.notes.clear();
            if (off && (!v.whole() || v.w.ships.size() != v.party.size())) {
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
        return fmt("{\"mass\":%.0f,\"g\":%.2f,\"turn\":%.1f,\"power\":%.2f,\"need\":%.2f,\"cool\":%.2f,\"heat\":%.2f,\"guns\":%.0f,\"main\":%.0f,\"tur\":%d,\"pd\":%d,\"locks\":%.0f,\"mis\":%.0f,\"cyc\":%.2f,\"brake\":%.2f,\"hold\":%.0f,\"sal\":%.1f,\"sur\":%.1f,\"fold\":%.2f,\"hear\":%.2f,\"run\":%.2f}", h.mass / 1e6, s.thrustMax() / h.mass / G0, turn, s.power() / 1e9, need / 1e9, S.rad_w * 1.4 / 1e9, (S.eng_heat + .5 * std::min(need, s.power())) / 1e9, shots * S.slug_dmg, main, int(s.turrets.size()), int(std::count_if(d->modules.begin(), d->modules.end(), [](auto& m) { return m.type == Mod::Pd; })), S.locks, h.efficiency(Mod::Launcher) > 0 ? S.m_ammo : 0, S.torp_dmg > 0 ? S.torp_reload : h.efficiency(Mod::Spinal) > 0 ? S.spin_spool : 0, .8 * S.retro_k * s.thrustMax() / h.mass / G0, S.hold, S.salvage, S.survey, S.fold_k, S.radar_k, S.runup);
    }
    void makeDesign(int c) {
        const Design& D = *designs[c]; const Spec& S = D.spec; std::string opt; if (isBig(c) && c != 1) { for (int x : BigRefit::choices(c - BIG)) opt += (opt.empty() ? "" : ",") + std::to_string(x); } else if (c == 0 || (c >= REFIT && c < BIG)) for (int x : Refit::choices(c >= REFIT ? c - REFIT : 0)) opt += (opt.empty() ? "" : ",") + std::to_string(x); auto has = [&](Mod t) { for (auto& m : D.modules) if (m.type == t) return true; return false; };
        designMsg.resize(designs.size()); std::string& designMsg = this->designMsg[c]; std::string cells(D.count(), '0');
        for (int i = 0; i < D.count(); i++) cells[i] = char('a' + int(D.type[i]));
        std::string own = "[";
        for (int i = 0; i < D.count(); i++) own += (i ? "," : "") + std::to_string(D.owner[i]);
        designMsg = fmt("{\"t\":\"design\",\"c\":%d,\"name\":\"%s\",\"n\":[%d,%d,%d],\"cell\":%.1f,\"bow\":%.0f,\"radius\":%.0f,\"pivot\":%.1f,\"muzzle\":%.0f,\"spool\":%.1f,\"salvo\":%.0f,\"tech\":%d,\"k\":%d,\"opt\":[%s],\"has\":{\"field\":%d,\"inertia\":%d,\"nano\":%d,\"phantom\":%d,\"oracle\":%d,\"warp\":%d,\"spinal\":%d,\"torp\":%d,\"jam\":%d,\"dash\":%d,\"mis\":%d,\"wing\":%d,\"ram\":%d},\"trm\":%.0f,\"pcm\":%.0f,\"band\":[%.0f,%.0f],\"auto\":%d,\"stat\":%s,\"warp\":%.0f,\"reach\":%.0f,\"cells\":\"", c, D.name.c_str(), D.n[0], D.n[1], D.n[2], D.cell, S.bow, S.radius, S.pivot, S.muzzle, S.spin_spool, S.m_salvo, int(has(Mod::Coil)), kindOf(c), opt.c_str(), int(has(Mod::Ring) && S.field_r > 0), int(has(Mod::Coil)), int(has(Mod::Foundry)), int(has(Mod::Decoy)), int(has(Mod::Oracle)), int(S.warp > 0), int(has(Mod::Spinal)), int(S.torp_dmg > 0), int(S.jam_r > 0), int(S.dash > 1), int(has(Mod::Launcher)), int(S.craft), int(S.ram > 0), S.torp_reload, S.phantom_cd, S.best_lo, S.best_hi, int(S.field_auto > 0), stats(designs[c]).c_str(), S.warp, S.slug_v * 15) + cells + "\",\"owner\":" + own + "],\"mods\":[";
        for (size_t k = 0; k < D.modules.size(); k++) { auto& m = D.modules[k]; designMsg += fmt("%s{\"name\":\"%s\",\"type\":\"%s\",\"c\":", k ? "," : "", m.name.c_str(), info(m.type).name) + v3(m.center) + ",\"n\":" + v3(m.normal, 3) + "}"; }
        designMsg += "]"; auto rig = rigOf(designs[c]); designMsg += ",\"lock\":" + v3(rig->port) + fmt(",\"lockr\":%.2f,\"boom\":%.0f", rig->wide, rig->boom) + ",\"noz\":[";
        for (size_t k = 0; k < rig->noz.size(); k++) { auto& z = rig->noz[k]; designMsg += fmt("%s[%.1f,%.1f,%.1f,%.0f,%.0f,%.0f,%d]", k ? "," : "", z.p.x, z.p.y, z.p.z, z.d.x, z.d.y, z.d.z, z.kind); }
        designMsg += "]";
        if (c >= BIG && c < ALL) {                                               // what the shipyard took off: holes in the skin, and bare turret rings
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
        if (S.craft > 0) { double next = 0; for (double t : s->rearm) next = next > 0 ? std::min(next, t) : t; j += fmt(",\"wing\":%d,\"rdy\":%d,\"out\":%d,\"rrm\":%d,\"rnx\":%.0f", s->in.wing, s->ready, w.flying(*s), int(s->rearm.size()), next); }
        if (s->lame > 0) j += fmt(",\"lame\":%.1f", s->lame);
        if (std::any_of(s->crews.begin(), s->crews.end(), [](auto& c) { return c.kind; })) { j += ",\"crw\":["; for (size_t k = 0; k < s->crews.size(); k++) j += fmt("%s[%d,%d,%.1f]", k ? "," : "", s->crews[k].kind, s->crews[k].room, World::toil(*s, s->crews[k])); j += "]"; }
        j += ",\"flt\":["; for (size_t k = 0; k < s->faults.size(); k++) { auto& f = s->faults[k]; j += fmt("%s[%d,%.3f,%.1f,%.2f,%d]", k ? "," : "", f.kind, f.left, f.age, f.burn < 0 ? 0 : std::max(.01, std::fmod(f.burn, 25) / 25), s->shut >> f.kind & 1); }
        j += "],\"dgr\":["; { bool f0 = true; for (auto& d : w.dangers(*s)) { j += fmt("%s{\"k\":%d,\"i\":%d,\"t\":%.2f,\"n\":%d,\"m\":%d,\"b\":", f0 ? "" : ",", d.kind, aliasOf(d.from), d.t, d.count, d.part) + v3(d.dir, 4) + "}"; f0 = false; } } j += "]";
        j += fmt(",\"hl\":%.3f", 1 - s->hull.worn()); j += ",\"mods\":" + mods(*s); { std::string o; for (size_t k = 0; k < s->hull.mods.size(); k++) if (s->hull.mods[k].off) o += (o.empty() ? "" : ",") + std::to_string(k); if (o.size()) j += ",\"off\":[" + o + "]"; }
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
        for (auto& [id, seen] : s->tracks) {
            Ship* o = w.find(id); Track t = seen; if (o && id == p.aboard) { t.level = std::max(3, t.level); t.pos = o->pos; t.vel = o->vel; t.bearing = norm(o->pos - s->pos); }      // our people are there
            if (!o || t.level < 1) continue;
            j += fmt("%s{\"i\":%d,\"l\":%d,\"lk\":%d,%s\"b\":", first ? "" : ",", o->alias, t.level, int(s->locked(id)), s->team == 2 && o->team == 2 ? "\"fr\":1," : "") + v3(t.bearing, 5); first = false;
            if (t.level >= 2) j += ",\"p\":" + v3(t.pos, 1) + ",\"v\":" + v3(t.vel, 2) + fmt(",\"s\":%.1f,\"sol\":%.3f,\"pq\":%.2f", t.sigma, t.sol, std::min(1., t.partQ));
            if (t.level >= 3) { sync(*o); if (o->lame > 0) j += ",\"lm\":1"; j += ",\"q\":" + q4(o->q) + ",\"n\":\"" + o->name + "\"" + fmt(",\"c\":%d,\"alive\":%d,\"thr\":%.2f,\"spool\":%.2f,\"heat\":%.2f,\"fld\":%.2f,\"win\":%.2f,\"debt\":%.2f,\"tur\":[", o->cls, int(o->alive), o->throttle * (o->dashT > 0 ? 1.8 : 1), o->spool, o->h(), o->field, o->window, o->debt);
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
        j += "],\"cr\":["; first = true; cap = 120;                                // craft of carriers, relative to us: place, speed, nose, side (1 ours 2 hostile 0 other), how hard they burn, what their laser is on
        for (auto& c : w.crafts) {
            V3 r = c.pos - s->pos; double d = len(r); bool own = c.owner == s->id;
            if (d > 4e5 || (!own && !((eyes && d < 2e5) || d < 5e3)) || cap-- <= 0) continue;
            Ship* o = own ? s : w.find(c.owner); int side = own || (s->team && o && o->team == s->team) ? 1 : 2;
            j += fmt("%s[%u,%.1f,%.1f,%.1f,%.0f,%.0f,%.0f,%.3f,%.3f,%.3f,%d,%.2f,%u]", first ? "" : ",", c.id, r.x, r.y, r.z, c.vel.x, c.vel.y, c.vel.z, c.dir.x, c.dir.y, c.dir.z, own ? 1 : side == 1 ? 3 : 2, std::min(1., len(c.acc) / 400), c.shot); first = false;
        }
        j += "],\"la\":["; first = true;
        for (auto& o : w.ships) {
            if (o->id != s->id) { auto t = s->tracks.find(o->id); if (t == s->tracks.end() || t->second.level < 3) continue; }
            for (auto& b : o->beams) { j += fmt("%s[%d,%d,%u]", first ? "" : ",", o->alias, b.first, b.second); first = false; }
        }
        j += "],\"ph\":["; first = true;
        for (auto& o : w.ships) if (o->phantomOf == s->id) { j += fmt("%s{\"i\":%d,\"p\":", first ? "" : ",", o->alias) + v3(o->pos - s->pos, 0) + ",\"q\":" + q4(o->q) + fmt(",\"ttl\":%.0f}", o->ttl); first = false; }
        p.c.text(j + "]" + (p.v ? nav(p, *p.v, *s) + battleLine(p, *p.v, *s) : "") + "}");
    }
    int aliasOf(int id) { Ship* o = cur->find(id); return o ? o->alias : -1; }
    void sendEvents(World& w) {
        cur = &w;
        static const char* N[] = {"fire", "hit", "disabled", "power", "boom", "severed", "killed", "spinal", "launch", "hot", "fielddown", "phantom", "unmask", "tear", "intercept", "warp", "warpfail", "vent", "arc", "burst", "fuse", "blast", "eject", "shock", "fault", "mended", "burnt", "scramble", "craftlost", "stun", "lame", "revived", "spread", "doused", "vented"};
        for (auto& p : ps) if (Ship* s = p->ship < 0 || &at(*p) != &w ? nullptr : w.find(p->ship)) {  // the first officer reports
            for (auto& [k, v] : s->xoSay) p->c.text(fmt("{\"t\":\"xo\",\"k\":%d,\"v\":%d}", k, k == Ship::XTarget ? aliasOf(v) : v));
            s->xoSay.clear();
        }
        for (auto& e : w.events) for (auto& p : ps) {
            if (p->ship < 0 || &at(*p) != &w) continue;
            bool mine = e.from == p->ship, me = e.to == p->ship;
            if (e.type == Event::Killed && (mine || p->mine(e.from)) && !me && p->career && p->v) if (Ship* o = w.find(e.to); o && o->bot && o->team == 1 && !o->dummy) earn(*p, HULLS[kindOf(o->cls)].bag * (p->tale.told(5) ? 5 : 4) / 4);
            Ship* s = w.find(p->ship); int lvl = 0, src = 0;
            if (s) { auto it = s->tracks.find(e.to); if (it != s->tracks.end()) lvl = it->second.level; it = s->tracks.find(e.from); if (it != s->tracks.end()) src = it->second.level; }
            bool see = e.type == Event::Killed;                                  // everybody sees a ship die
            if (e.type == Event::Shock || e.type == Event::Fire || e.type == Event::SpinalFire || e.type == Event::Launch) see = mine || src >= 3;       // muzzle flash of a ship we can see
            else if (e.type == Event::Hit || e.type == Event::Severed || e.type == Event::Detonation || e.type == Event::Blast || e.type == Event::Burst || e.type == Event::Arc || e.type == Event::Eject) see |= me || (mine && lvl >= 3);
            else if (e.type == Event::Overheat || e.type == Event::FieldDown || e.type == Event::Tear || e.type == Event::Lame || e.type == Event::Revived) see = me || lvl >= 3;
            else if (e.type == Event::Intercept || e.type == Event::CraftLost || e.type == Event::Scramble) see = mine || me || src >= 3;
            else if (e.type == Event::Unmask) see = mine;
            else if (e.type == Event::Phantom) { if (!mine && src >= 1) p->c.text("{\"t\":\"e\",\"y\":\"phantom\",\"f\":-1,\"o\":-1,\"m\":-1,\"n\":" + std::to_string(e.count) + ",\"sp\":0,\"a\":[0,0,0],\"b\":[0,0,0]}"); see = mine; }   // never say which one is real
            else if (!see) see = me || (mine && lvl >= 4);
            if (e.type == Event::Warp) see = mine || src >= 1; else if (e.type == Event::WarpFail) see = mine;
            if (!see) continue;
            p->c.text(fmt("{\"t\":\"e\",\"y\":\"%s\",\"f\":%d,\"o\":%d,\"m\":%d,\"n\":%d,\"sp\":%d,\"a\":", N[e.type], aliasOf(e.from), aliasOf(e.to), e.module, e.count, int(e.spinal)) + v3(e.a) + ",\"b\":" + v3(e.b, e.type == Event::SpinalFire ? 5 : 1) + (e.type == Event::Hit ? ",\"d\":" + v3(e.dir, 3) : "") + "}");
        }
    }

    void command(Player& p, const std::string& m) {
        std::istringstream in(m); std::string op; in >> op; World& w = at(p); cur = &w;
        if (op == "pass") { std::string k; in >> k; p.in = k == pass; if (p.in || pass.empty()) return; }
        if (!pass.empty() && !p.in) { p.c.text("{\"t\":\"no\",\"k\":\"pass\",\"w\":\"pass\"}"); p.c.closing = true; return; }       // nothing at all without the password
        if (op == "key" && p.ship < 0) { std::string k; in >> k; if (k.size() >= 8 && k.size() <= 40 && std::all_of(k.begin(), k.end(), [](char c) { return isalnum(uint8_t(c)); })) p.key = k; return; }
        if (op == "voyage" && p.ship < 0) { std::string k; in >> k; p.travel = galaxy != nullptr; p.fresh = k != "on"; return; }
        if (op == "delta") { p.delta = true; return; }
        if (op == "yard" && p.ship < 0) { p.yard = true; return; }                 // this client has a dockyard: a new voyage is a career
        if (op == "class" && p.ship < 0) { int c; if (in >> c && c >= 0 && c < KINDS) p.cls = ofKind(c); return; }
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
        if (op == "reel") {                                                      // a piece of a fight that is over. cut: it ends here, for the only one who is in it
            std::string k; in >> k; if (k == "cut") { bool alone = true; for (auto& q : ps) alone &= q.get() == &p || q->ship < 0 || &at(*q) != &w; if (alone && p.ship >= 0) wrap(w.serial); p.c.text("{\"t\":\"reelcut\"}"); return; }
            int no = atoi(k.c_str()); size_t from = 0; in >> from; auto it = p.reels.find(no); if (it == p.reels.end()) return;
            const std::string& o = *it->second.first; if (from >= o.size()) { p.reels.erase(it); return; }
            std::string b; Reel::put(b, uint32_t(no)); Reel::put(b, uint32_t(from)); p.c.frame(2, b + o.substr(from, 1 << 16)); return;
        }
        if (op == "log") { int i = 0; in >> i; if (solo && !saves.empty()) { if (i) flog.start(saves + "/log"); else flog.stop(); } return; }      // only for the one whose computer this is
        flog.order(p.ship, op, m);
        if (op == "join" && p.ship < 0) {
            std::string n; std::getline(in, n); if (!n.empty()) n.erase(0, 1);
            p.name = clean(n); if (p.travel) { embark(p); return; }
            V3 f, at = place(f); p.ship = w.spawn(p.name, designs[p.cls], at, f); w.find(p.ship)->cls = p.cls; testFaults(*w.find(p.ship));
            if (getenv("SHIP_LAME")) { Ship& q = *w.find(p.ship); DamageResult r; for (int i = 0; i < q.hull.d->count(); i++) if (int m = q.hull.d->owner[i]; m >= 0 && q.hull.d->type[i] == Mod::Core) q.hull.hp[i] = 0; q.hull.refresh(r); w.cripple(q, -1); }      // a test: her command deck is gone
            p.knows.insert(p.cls); p.c.text(designMsg[p.cls]); p.c.text(fmt("{\"t\":\"hello\",\"i\":%d}", p.ship));
            printf("join: ship %d\n", p.ship); fflush(stdout);
            fillBots(); return;
        }
        Ship* s = w.find(p.ship); if (!s) return;
        double a, b, c; int i; if (p.v && travel(p, *s, op, in)) return;
        if (op == "xo") { if (in >> i) w.order(*s, i != 0); return; }
        if (s->xo) {                                                             // what the captain does personally, the first officer leaves alone
            static const std::map<std::string, int> HAND = {{"field", Ship::XField}, {"inertia", Ship::XInertia}, {"nano", Ship::XNano}, {"oracle", Ship::XOracle}, {"jam", Ship::XJam}, {"radar", Ship::XRadar}, {"free", Ship::XGuns}, {"aim", Ship::XHelm}, {"turn", Ship::XHelm}, {"match", Ship::XHelm}, {"gun", Ship::XHelm}, {"thr", Ship::XThrottle}, {"brake", Ship::XThrottle}, {"wing", Ship::XWing}};
            if (auto h = HAND.find(op); h != HAND.end()) w.touch(*s, h->second);
            if (op == "target") s->xoPick = -1;
        }
        if (op == "aim" && in >> a >> b >> c) { V3 v{a, b, c}; if (finite(v) && len(v) > 1e-6 && len(v) < 1e6) { s->in.aim = norm(v); s->in.match = s->in.gun = s->in.manual = false; } }
        else if (op == "roll" && in >> a >> i && std::isfinite(a)) { s->in.roll = std::clamp(a, -1., 1.); if (i) s->in.tilt = false; else if (a != 0) s->in.tilt = true; else if (std::abs(lean(s->q)) < .2) s->in.tilt = false; }      // let go near enough to upright: the rest of the way by herself
        else if (op == "turn" && in >> a >> b && std::isfinite(a) && std::isfinite(b)) { s->in.up = std::clamp(a, -1., 1.); s->in.right = std::clamp(b, -1., 1.); V3 f, u; if (in >> f.x >> f.y >> f.z >> u.x >> u.y >> u.z && finite(f) && finite(u) && len(f) > .5 && len(f) < 2 && len(cross(norm(f), u)) > .05 && len(u) < 2) s->in.eye = f, s->in.head = u; else if (a != 0 || b != 0) s->in.eye = {}; if (a != 0 || b != 0) { s->in.manual = true; s->in.gun = s->in.match = false; } }
        else if (op == "thr" && in >> a && std::isfinite(a)) { s->in.throttle = std::clamp(a, 0., 1.); s->in.match = false; if (a > 0) s->in.brake = false; }
        else if (op == "brake" && in >> i) { s->in.brake = i != 0; if (i) { s->in.throttle = 0; s->in.match = false; } }
        else if (op == "match" && in >> i) { s->in.match = i != 0; if (i) s->in.manual = false; }
        else if (op == "gun" && in >> i) { s->in.gun = i != 0; if (i) s->in.match = s->in.manual = false; }
        else if (op == "radar" && in >> i) s->in.radar = i != 0;
        else if (op == "sw" && in >> i) {                                          // sw 0|1 part part ...: switch them off or on
            auto& h = s->hull; int m, n = 0; while (in >> m && ++n < 400) if (m >= 0 && m < int(h.mods.size()) && h.canSwitch(m)) h.mods[m].off = !i;
            if (n) { DamageResult r; h.refresh(r); }
        }
        else if (op == "free" && in >> i) s->in.weaponsFree = i != 0;
        else if (op == "part" && in >> i) { Ship* o = w.find(s->in.target); s->in.part = o && i >= 0 && i < int(o->hull.d->modules.size()) ? i : -1; }
        else if (op == "target" && in >> i) { int k = -1; for (auto& o : w.ships) if (o->alias == i && o->id != s->id && !(s->team == 2 && o->team == 2)) k = o->id; i = k; auto t = s->tracks.find(i); s->in.target = t != s->tracks.end() && t->second.level > 0 ? i : -1; s->in.part = -1;
            if (s->in.target >= 0) { s->in.gun = true; if (!s->in.up && !s->in.right) s->in.manual = false; } }      // the bow follows whatever is designated, until the captain takes the helm
        else if (op == "spinal") w.fireSpinal(p.ship);
        else if (op == "warp" && in >> a >> b >> c) { V3 v{a, b, c}; if (finite(v) && len(v) > 1e-6 && len(v) < 1e6) w.startWarp(p.ship, v); }
        else if (op == "missile") w.fireMissiles(p.ship);
        else if (op == "torp") s->in.torpedo = true;
        else if (op == "dash") w.dash(*s);
        else if (op == "word" && in >> i) { p.word = std::clamp(i, 0, 2); for (auto& m : p.mates) if (Ship* q = w.find(m.ship)) q->word = p.word; }      // to the ships that go along: 0 as they see fit, 1 what we shoot at, 2 stay close
        else if (op == "wing" && in >> i) s->in.wing = s->spec().craft > 0 ? std::clamp(i, 0, 3) : 0;
        else if (op == "first" && in >> i) s->first = i >= 0 && i < FCount ? i : -1;      // what the repair parties see to first
        else if (op == "door" && in >> i) { int k = 1; in >> k; at(p).door(*s, i, k != 0); }
        else if (op == "vent" && in >> i) at(p).vent(*s, i);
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
                sendEvents(w); film(w, nullptr); sail(n); films();
                for (auto& s : w.ships) if (s->bot && s->deadFor > (foe >= 2 ? 30 : 12)) { V3 f, at = place(f); if (s->cls == 3 && len(at) < 7e4) at = at * 1.9; V3 c, v; for (auto& p : ps) if (Ship* h = w.find(p->ship)) { c = h->pos; v = h->vel; break; } if (foe < 2) c = v = {}; if (s->cls == CARRIER) at = norm(at) * 1.1e5; w.respawn(*s, c + at, f); s->vel = v; }
                if (foe >= 2 && n % 60 == 0) for (auto& s : w.ships) if (s->bot && s->alive) {      // crippled and drifting out of the fight: gone, a fresh ship takes its place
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
        if (a == "--root") root = val(); else if (a == "--saves") saves = val(); else if (a == "--port") port = atoi(val().c_str()); else if (a == "--bots") bots = std::clamp(atoi(val().c_str()), 0, 40);
        else if (a == "--foe") { std::string v = val(); foe = v == "titan" ? 1 : v == "strike" ? 2 : v == "carrier" ? 3 : 0; } else if (a == "--fate") fate = atof(val().c_str()); else if (a == "--seconds") secs = atof(val().c_str()); else if (a == "--seed") seed = strtoull(val().c_str(), nullptr, 10); else if (a == "--lan") lan = true; else if (a == "--solo") solo = true; else if (a == "--dump-design") dump = true; else if (a == "--dump-class") { dump = true; foe = std::clamp(atoi(val().c_str()), 0, Server::KINDS - 1); }
        else if (a == "--dump-refit") { int k = 0; std::array<int, 4> o{}; BigRefit::Opt q{}; std::string d = val(); for (char ch : d) if (ch >= '0' && ch < '4' && k < 8) { if (k < 4) o[k] = ch - '0'; q[k++] = ch - '0'; } dumpCode = k == 8 ? Server::BIG + BigRefit::code(q) : Refit::code(o); if (k == 8 && BigRefit::code(q) < 0) { puts("two different choices per slot"); return 1; } }
        else { puts("server [--root DIR] [--port N] [--bots N] [--foe spine|titan|strike|carrier] [--lan] [--seed N] [--seconds N]"); return 1; } }
#ifdef _WIN32
    WSADATA wd; WSAStartup(MAKEWORD(2, 2), &wd);
#endif
    try {
        Server s(seed); s.port = port; s.bots = bots; s.lan = lan; s.solo = solo; s.fate = fate; s.web = root + "/web"; if (const char* k = getenv("SHIP_PASS")) s.pass = k;
        std::signal(SIGINT, [](int) { stopping = 1; }); std::signal(SIGTERM, [](int) { stopping = 1; });
        s.saves = saves.empty() ? root + "/save" : saves; try { s.galaxy = std::make_unique<Galaxy>(Galaxy::load(root + "/godot/data/galaxy.txt")); } catch (const std::exception& e) { fprintf(stderr, "no travelling: %s\n", e.what()); }
        s.foe = foe; s.refit = Refit::load(root + "/data/spine.ship", root + "/data/cruiser.refit"); s.ups = Ups::load(root + "/data/cruiser.ups"); s.common = Ups::load(root + "/data/common.ups"); s.big = BigRefit::load(root + "/data/titan.ship", root + "/data/titan.refit"); s.designs.resize(Server::MOST);
        for (int c = 0; c < (dumpCode >= 0 ? 2 : Server::REFIT); c++) { static const char* F[] = {"", "titan", "destroyer", "sniper"}; s.designs[c] = c ? Design::load(root + "/data/" + F[c] + ".ship") : s.refit.make(0); s.makeDesign(c); }
        if (dumpCode < 0) for (int k = 4; k < Server::KINDS; k++) { int c = Server::ofKind(k); s.designs[c] = Design::load(root + "/data/" + Server::HULLS[k].file + ".ship"); s.makeDesign(c); }
        if (dumpCode >= 0) { puts(s.designMsg[dumpCode >= Server::BIG ? s.bigClass(dumpCode - Server::BIG) : s.refitClass(dumpCode)].c_str()); return 0; }
        if (dump) { puts(s.designMsg[Server::ofKind(foe)].c_str()); return 0; }
        if (!s.listenOn()) { fprintf(stderr, "cannot listen on port %d\n", port); return 1; }
        printf("http://localhost:%d  (%s, bots %d)\n", port, lan ? "LAN open" : "this computer only", bots); fflush(stdout);
        s.run(secs);
    } catch (const std::exception& e) { fprintf(stderr, "error: %s\n", e.what()); return 1; }
}
