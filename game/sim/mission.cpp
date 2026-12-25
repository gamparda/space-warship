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
bool sound(const Galaxy& G, const Mission& m) {
    if (m.kind < 0 || m.kind >= Mission::Count || m.sys < 0 || m.sys >= int(G.sys.size()) || m.at < 0 || m.pay < 0 || m.pay > 1000 || m.parts < 0 || m.parts > 20) return false;
    const auto& S = G.sys[m.sys]; return m.kind == Mission::Survey ? m.at < int(S.bodies.size()) : m.at < int(S.sites.size()) && S.sites[m.at].kind == siteKind(m.kind);
}
Boss bossOf(const Galaxy& G, int sys, int site) {
    static const char* N[] = {"빈 잔", "세 번째 아내", "외상값", "곰팡이", "마지막 월급", "부러진 자", "개밥그릇", "늦은 사과", "쥐덫", "검은 우유", "녹슨 종", "공짜 점심", "남의 이름", "헌 신발", "비 오는 날", "두꺼비집"};
    Rng r(uint64_t(sys) * 7919 + uint64_t(site) * 104729 + 5); for (int i = 0; i < 4; i++) r.next();
    static const int K[3][4] = {{8, 10, 8, 5}, {0, 2, 10, 8}, {3, 4, 0, 2}}; int D = G.sys[sys].danger, tier = D < 2 ? 0 : D < 4 ? 1 : 2; int k = K[tier][size_t(r.uni() * 4) % 4]; return {k, N[size_t(r.uni() * 16) % 16]};
}
int rankOf(int merit) { static const int NEED[] = {60, 200, 450, 900, 1600, 3000}; int r = 0; for (int n : NEED) r += merit >= n; return r; }
