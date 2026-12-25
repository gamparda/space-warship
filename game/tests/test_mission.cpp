// The boards of all harbours, and a siege beaten off, given up and lost.
#include <cstdio>
#include "mission.h"
#include "voyage.h"
static int fails = 0; static void ok(bool c, const std::string& t) { printf("  %s  %s\n", c ? "ok " : "FAIL", t.c_str()); fails += !c; }
int main() {
    Galaxy G = Galaxy::load(DATA_DIR "/../godot/data/galaxy.txt"); size_t least = 99, most = 0; int boards = 0, bad = 0, twice = 0, count[Mission::Count] = {}, lo = 9999, hi = 0, silly = 0;
    for (int s = 0; s < int(G.sys.size()); s++) for (int n = 0; n < int(G.sys[s].sites.size()); n++) { if (G.sys[s].sites[n].kind != Site::Harbour) { silly += !missionBoard(G, s, n, 0).empty(); continue; }
        for (int turn = 0; turn < 3; turn++) { auto L = missionBoard(G, s, n, turn), M = missionBoard(G, s, n, turn); boards++; least = std::min(least, L.size()); most = std::max(most, L.size());
            for (size_t i = 0; i < L.size(); i++) { bad += !sound(G, L[i]) || (L[i].kind != Mission::Siege && L[i].sys == s && L[i].at == n && L[i].kind != Mission::Survey); twice += !L[i].same(M[i]); count[L[i].kind]++; lo = std::min(lo, L[i].pay); hi = std::max(hi, L[i].pay); for (size_t j = 0; j < i; j++) twice += L[i].same(L[j]); } } }
    printf("   %d boards, %zu to %zu missions, pay %d to %d; of each kind", boards, least, most, lo, hi); for (int c : count) printf(" %d", c); puts("");
    ok(least >= 3 && !bad && !twice && !silly, "every harbour has work, all of it possible, nothing twice, the same for everybody"); auto A = missionBoard(G, 0, 0, 0), B = missionBoard(G, 0, 0, 0, {A[0]}), C = missionBoard(G, 0, 0, 1); ok(B.size() == A.size() - 1 && !B[0].same(A[0]), "what is taken is off the board");
    bool other = false; for (size_t i = 0; i < std::min(A.size(), C.size()); i++) other |= !A[i].same(C[i]); ok(other, "finished work brings new work"); ok(rankOf(0) == 0 && rankOf(60) == 1 && rankOf(99999) == 6, "ranks"); Mission m; m.kind = Mission::Hunt; m.at = 0; ok(!sound(G, m), "a den that is a harbour is not believed");
    auto D = Design::load(std::string(DATA_DIR) + "/spine.ship");
    for (int run = 0; run < 3; run++) {          // 0: the raiders are shot by magic; 1: we fly off; 2: we die
        Voyage v(G, 0, G.sys[0].sites[0].pos + V3{2e4, 0, 0}, 5 + run); int spawned = 0; v.spawn = [&](int, V3 at, V3 f, int team, const std::string& n) { int id = v.w.spawn(n, D, at, f, true); v.w.find(id)->team = team; spawned++; return id; };
        int me = v.w.spawn("me", D, {}, {1, 0, 0}); v.w.find(me)->team = 2; v.crew = {me}; v.siege(2); int heard = 0, first = -1;
        for (int k = 0; k < 60 * 150 && v.besieged == 1; k++) {
            v.step(); for (auto& e : v.notes) if (e.k == "wave") { heard++; if (first < 0) first = k; } v.notes.clear();
            if (run == 0 && k % 300 == 0) { std::vector<int> f; for (auto& s : v.w.ships) if (s->team == 1) f.push_back(s->id); for (int i : f) v.w.remove(i); }
            if (run == 1 && k == 60 * 5) v.origin = v.origin + V3{0, 0, 5e5};
            if (run == 2 && k == 60 * 5) v.w.find(me)->alive = false;
        }
        if (run == 0) ok(v.besieged == 2 && heard == 2 && spawned >= 2 && first > 60 * 20, "two waves beaten off, the first after " + std::to_string(first / 60) + " s, " + std::to_string(spawned) + " raiders"); else ok(v.besieged == 3 && heard == 0, run == 1 ? "flown off: given up" : "lost with the ship");
    }
    puts(fails ? "FAILED" : "all good"); return fails;
}
