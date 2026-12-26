#include "mission.h"
#include <algorithm>
#include <cmath>

static int siteKind(int kind) { return kind == Mission::Salvage ? Site::Wreck : kind == Mission::Rescue ? Site::Distress : kind == Mission::Hunt || kind == Mission::Bounty ? Site::Den : Site::Harbour; }

std::vector<Mission> missionBoard(const Galaxy& G, int sys, int site, int turn, const std::vector<Mission>& taken) {
    std::vector<Mission> out; if (sys < 0 || sys >= int(G.sys.size()) || site < 0 || site >= int(G.sys[sys].sites.size()) || G.sys[sys].sites[site].kind != Site::Harbour) return out;
    Rng r(uint64_t(sys) * 1000003 + uint64_t(site) * 7919 + uint64_t(turn) * 104729 + 17); for (int i = 0; i < 4; i++) r.next();
    std::vector<std::pair<double, int>> near; for (int i = 0; i < int(G.sys.size()); i++) if (G.sys[i].cat == 0 || i == sys) near.push_back({G.ly(sys, i), i});
    std::sort(near.begin(), near.end()); if (near.size() > 14) near.resize(14);
    auto add = [&](int kind, int s, int at) {
        Mission m; m.kind = kind; m.sys = s; m.at = at; m.fromSys = sys; m.fromSite = site; int D = G.sys[s].danger; double d = G.ly(sys, s);
        static const int BASE[Mission::Count] = {15, 20, 25, 35, 40, 50, 60}, RISK[Mission::Count] = {1, 1, 4, 8, 12, 12, 20}, PARTS[Mission::Count] = {2, 2, 2, 4, 5, 6, 6};
        m.pay = int(std::lround((BASE[kind] + RISK[kind] * D + std::min(d, 40.) * 1.5) / 5) * 5); m.parts = PARTS[kind];
        for (auto& o : out) if (o.same(m)) return false;
        out.push_back(m); return true;
    };
    for (int kind = 0; kind < Mission::Siege; kind++) {
        std::vector<std::pair<int, int>> C; for (auto& [d, i] : near) {
            const auto& S = G.sys[i];
            if (kind == Mission::Survey) { for (size_t b = 0; b < S.bodies.size(); b++) if (S.bodies[b].r > 2e5) C.push_back({i, int(b)}); }
            else for (size_t n = 0; n < S.sites.size(); n++) if (S.sites[n].kind == siteKind(kind) && !(i == sys && int(n) == site)) C.push_back({i, int(n)});
        }
        for (int n = kind == Mission::Courier || kind == Mission::Hunt ? 2 : 1, tries = 0; n > 0 && !C.empty() && tries < 20; tries++) { auto [s, at] = C[size_t(r.uni() * C.size()) % C.size()]; n -= add(kind, s, at); }
    }
    if (r.uni() < .35 + .1 * G.sys[sys].danger) add(Mission::Siege, sys, site);          // word of an attack on this very place
    { std::vector<std::pair<int, int>> C; for (auto& [d, i] : near) for (size_t n = 0; n < G.sys[i].sites.size(); n++) if (G.sys[i].sites[n].kind == Site::Den) C.push_back({i, int(n)}); if (!C.empty() && r.uni() < .75) { auto [s, at] = C[size_t(r.uni() * C.size()) % C.size()]; add(Mission::Bounty, s, at); } }
    std::erase_if(out, [&](auto& m) { return std::any_of(taken.begin(), taken.end(), [&](auto& o) { return o.same(m); }); });
    return out;
}
// what is asked, chapter by chapter; the fork has two, and what comes after it may differ
struct Leaf { int kind[2]; };
static const int FROM[TALES + 1] = {0, 0, 1, 1, 0, 2};                           // from which rank on they trust us
static const Leaf TALE[TALES + 1][CHAPTERS] = {{},
    {{{Mission::Courier, -1}}, {{Mission::Courier, -1}}, {{Mission::Rescue, -1}}, {{Mission::Hunt, Mission::Courier}}, {{Mission::Courier, Mission::Courier}}},       // Marta and her youngest
    {{{Mission::Courier, -1}}, {{Mission::Courier, -1}}, {{Mission::Salvage, -1}}, {{Mission::Courier, Mission::Courier}}, {{Mission::Rescue, Mission::Hunt}}},       // Captain Oh's boxes
    {{{Mission::Salvage, -1}}, {{Mission::Survey, -1}}, {{Mission::Salvage, -1}}, {{Mission::Courier, Mission::Courier}}, {{Mission::Hunt, Mission::Courier}}},       // the ship Park served in
    {{{Mission::Survey, -1}}, {{Mission::Survey, -1}}, {{Mission::Courier, -1}}, {{Mission::Survey, Mission::Salvage}}, {{Mission::Survey, Mission::Survey}}},        // a thesis
    {{{Mission::Bounty, -1}}, {{Mission::Hunt, -1}}, {{Mission::Courier, -1}}, {{Mission::Bounty, Mission::Courier}}, {{Mission::Courier, Mission::Courier}}}};       // Leo's ledger
static int taleKind(int who, int step, int alt) { return TALE[who][step].kind[alt]; }
std::vector<Mission> taleBoard(const Galaxy& G, int sys, int site, const Tale& tale, int rank, const std::vector<Mission>& taken) {
    std::vector<Mission> out; if (sys < 0 || sys >= int(G.sys.size()) || site < 0 || site >= int(G.sys[sys].sites.size()) || G.sys[sys].sites[site].kind != Site::Harbour) return out;
    std::vector<std::pair<double, int>> near; for (int i = 0; i < int(G.sys.size()); i++) if (G.sys[i].cat == 0 || i == sys) near.push_back({G.ly(sys, i), i});
    std::sort(near.begin(), near.end()); int asks = 0;
    std::vector<int> order; for (int begun = 1; begun >= 0; begun--) for (int who : {1, 4, 2, 3, 5}) if ((tale.at[who] > 0) == (begun > 0)) order.push_back(who);      // what is begun goes on first
    for (int who : order) { if (asks >= 2) break;
        int step = tale.at[who]; if (step < 0 || step >= CHAPTERS || rank < FROM[who]) continue;
        asks++; if (std::any_of(taken.begin(), taken.end(), [&](auto& o) { return o.who == who; })) continue;      // under way already; two people at a time are enough
        for (int alt = step == FORK ? 0 : step > FORK ? tale.way[who] : 0, last = step == FORK ? 1 : alt; alt <= last; alt++) {
            int kind = taleKind(who, step, step < FORK ? 0 : alt); Rng r(uint64_t(sys) * 7577 + uint64_t(site) * 3571 + uint64_t(who) * 104729 + uint64_t(step * 2 + alt) * 15485863 + 3); for (int i = 0; i < 4; i++) r.next();
            std::vector<std::pair<int, int>> C; int seen = 0;
            for (auto& [d, i] : near) { if (seen++ >= 10 && !C.empty()) break; const auto& S = G.sys[i]; if (i == sys && kind != Mission::Survey && step) continue;
                if (kind == Mission::Survey) { for (size_t b = 0; b < S.bodies.size(); b++) if (S.bodies[b].r > 2e5) C.push_back({i, int(b)}); }
                else for (size_t n = 0; n < S.sites.size(); n++) if (S.sites[n].kind == siteKind(kind) && !(i == sys && int(n) == site)) C.push_back({i, int(n)}); }
            for (int tries = 0; tries < 12 && !C.empty(); tries++) {
                auto [s, at] = C[size_t(r.uni() * C.size()) % C.size()]; Mission m; m.kind = kind; m.sys = s; m.at = at; m.fromSys = sys; m.fromSite = site; m.who = who; m.step = step; m.alt = step < FORK ? 0 : alt;
                if (std::any_of(out.begin(), out.end(), [&](auto& o) { return o.sys == s && o.at == at; }) || std::any_of(taken.begin(), taken.end(), [&](auto& o) { return o.kind == kind && o.sys == s && o.at == at; })) continue;
                static const int BASE[Mission::Count] = {30, 35, 45, 55, 65, 70, 90}; m.pay = int(std::lround((BASE[kind] + step * 12 + 6 * G.sys[s].danger + std::min(G.ly(sys, s), 40.) * 1.5) / 5) * 5); m.parts = 3 + step; out.push_back(m); break;
            }
        }
    }
    return out;
}
bool prizeJob(const Galaxy& G, int sys, int site, int turn, Mission& m) {
    std::vector<std::pair<double, std::pair<int, int>>> C; for (auto& S : G.sys) if (S.cat == 0 && S.danger >= 3) for (size_t n = 0; n < S.sites.size(); n++) if (S.sites[n].kind == Site::Den) C.push_back({G.ly(sys, S.id), {S.id, int(n)}});
    if (C.empty()) return false; std::sort(C.begin(), C.end()); if (C.size() > 6) C.resize(6); auto [d, at] = C[size_t(turn / 3) % C.size()];      // she moves on now and then
    m = {}; m.kind = Mission::Bounty; m.sys = at.first; m.at = at.second; m.fromSys = sys; m.fromSite = site; m.alt = 1; m.parts = 6; m.pay = int(std::lround((140 + std::min(d, 40.) * 1.5) / 5) * 5); return true;
}
bool sound(const Galaxy& G, const Mission& m) {
    if (m.who < 0 || m.who > TALES || m.step < 0 || m.step >= CHAPTERS || m.alt < 0 || m.alt > 1 || (m.who && taleKind(m.who, m.step, m.alt) != m.kind)) return false;
    if (m.kind < 0 || m.kind >= Mission::Count || m.sys < 0 || m.sys >= int(G.sys.size()) || m.at < 0 || m.pay < 0 || m.pay > 1000 || m.parts < 0 || m.parts > 20) return false;
    const auto& S = G.sys[m.sys]; return m.kind == Mission::Survey ? m.at < int(S.bodies.size()) : m.at < int(S.sites.size()) && S.sites[m.at].kind == siteKind(m.kind);
}
Boss bossOf(const Galaxy& G, int sys, int site) {
    static const char* N[] = {"빈 잔", "세 번째 아내", "외상값", "곰팡이", "마지막 월급", "부러진 자", "개밥그릇", "늦은 사과", "쥐덫", "검은 우유", "녹슨 종", "공짜 점심", "남의 이름", "헌 신발", "비 오는 날", "두꺼비집"};
    Rng r(uint64_t(sys) * 7919 + uint64_t(site) * 104729 + 5); for (int i = 0; i < 4; i++) r.next();
    static const int K[5][4] = {{5, 11, 15, 5}, {8, 5, 11, 12}, {0, 10, 13, 12}, {2, 0, 18, 3}, {20, 26, 24, 3}}; int k = K[std::clamp(G.sys[sys].danger, 1, 5) - 1][size_t(r.uni() * 4) % 4]; return {k, N[size_t(r.uni() * 16) % 16]};
}
int rankOf(int merit) { static const int NEED[] = {60, 200, 450, 900, 1600, 3000}; int r = 0; for (int n : NEED) r += merit >= n; return r; }
