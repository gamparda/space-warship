// The campaigns: how they are laid out, that they survive being kept, and thousands of them played by a careless captain and by a careful one.
#include <algorithm>
#include <cstdarg>
#include <cstdio>
#include <functional>
#include <set>
#include "war.h"
static int fails = 0; static void ok(bool c, const std::string& t) { printf("  %s  %s\n", c ? "ok " : "FAIL", t.c_str()); fails += !c; }
static std::string fmt_(const char* f, ...) { char b[300]; va_list a; va_start(a, f); vsnprintf(b, sizeof b, f, a); va_end(a); return b; }
static std::vector<int> hops(const War& w, std::vector<int> Q, int shut = -1) {
    std::vector<int> d(w.at.size(), 99); for (int q : Q) d[q] = 0;
    for (size_t i = 0; i < Q.size(); i++) for (int a = Q[i]; int b : w.at[a].next) if (b != shut && d[b] == 99) { d[b] = d[a] + 1; Q.push_back(b); }
    return d;
}

// Two captains. What they are is given (the plan, 3.3); the rules are tuned to them, never the other way round.
struct Captain { const char* name; double battle, heed; };                       // battle: chance to win one; heed: how often a strike seen coming is met with a skirmish
static const Captain CARELESS{"careless", .55, 0}, CAREFUL{"careful", .65, .5};  // half of them met, two thirds of those won: a third of the strikes never come
static const double OP = .15;                                                    // an operation has a story and a way out: easier than a battle. A job is simply done
struct Run { int end, turns, taken, lost, guards, fleets; bool ahead, stuck; };
static Run play(War w, const Captain& c, uint64_t seed) {
    Rng r; r.s = seed * 7046029254386353131ull + 99; for (int i = 0; i < 6; i++) r.next();
    Run out{}; bool thorough = c.heed > 0;
    while (w.end == War::Open) {
        int n = int(w.at.size()), at = -1, act = -1, was = w.turn;
        for (int i = 0; i < n; i++) if (warCan(w, War::Guard, i)) { at = i; act = War::Guard; }
        if (at < 0 && thorough) for (int i = 0; i < n; i++) if (w.at[i].threat == 2 && r.uni() < c.heed) { at = i; act = War::Skirmish; }      // it has scouted, so it knows where
        if (at < 0) {                                                            // what stands between us and their capital: a gate, then the weakest place
            int best = 1 << 30; bool gate = false; for (auto& p : w.at) gate |= p.had && p.kind == War::Gate;
            for (int i = 0; i < n; i++) if (warCan(w, War::Job, i) || warCan(w, War::Fleet, i) || warCan(w, War::Last, i)) {
                auto& p = w.at[i]; int v = p.def * 20 + i + (p.had || p.fell ? 5000 : 0) + (p.kind == War::Capital ? -200000 : p.kind != War::Gate ? 0 : gate ? 3000 : -100000); if (v < best) { best = v; at = i; } }
            if (at < 0) { out.stuck = true; break; }
            auto& p = w.at[at]; bool capital = p.kind == War::Capital; int over = p.def - (capital ? 20 : 60);
            if (over <= 0) act = capital ? War::Last : War::Fleet;
            else { double x = r.uni() * 20; act = x < 7 && warCan(w, War::Op, at) ? War::Op : x < 13 ? War::Skirmish : War::Job; if (thorough && over <= 10) act = War::Job; }      // seven, six and seven of twenty, as the plan counts them
        }
        if (act >= War::Fleet) { out.fleets++; out.guards += act == War::Guard; }
        bool won = act == War::Job || r.uni() < c.battle + (act == War::Op ? OP : 0);
        warDone(w, act, at, won); if (w.turn != was + 1) { out.stuck = true; break; }
    }
    out.end = w.end; out.turns = w.turn; out.taken = w.taken; out.lost = w.lost; out.ahead = warAhead(w); return out;
}
static void idle(War& w) { for (int i = 0; i < int(w.at.size()); i++) if (warCan(w, War::Job, i)) return warDone(w, War::Job, i, false); }

int main(int argc, char** argv) {
    Galaxy G = Galaxy::load(argc > 1 ? std::string(argv[1]) + "/godot/data/galaxy.txt" : DATA_DIR "/../godot/data/galaxy.txt");
    static const int SIZE[CAMPAIGNS] = {8, 12, 12, 12, 12, 14}; static const char* KIND = "CYWGOP";
    std::array<std::set<int>, CAMPAIGNS> where; int bad = 0, moved = 0, layouts = 0;
    for (int no = 0; no < CAMPAIGNS; no++) {
        int far = 0, why[11] = {}; std::set<std::string> kinds;
        for (int s = 0; s < 2; s++) for (uint64_t seed = 1; seed <= 50; seed++) {
            Legacy l; int side = warSides(no, l)[s]; War w = warOpen(G, no, side, l, seed), v = warOpen(G, no, side, l, seed); int n = int(w.at.size());
            if (n != SIZE[no]) { why[0]++; continue; }
            why[1] += warSave(w) != warSave(v) || w.side != side || w.foe == side;
            std::array<int, 6> many{}; std::vector<int> us; int caps[3] = {-1, -1, -1}, gates[3] = {}, theirs = 0; std::set<int> sys; std::string k;
            for (int i = 0; i < n; i++) {
                auto& p = w.at[i]; many[p.kind]++; k += KIND[p.kind]; sys.insert(p.sys); if (p.kind == War::Capital) caps[p.owner] = i;
                if (p.kind == War::Gate) gates[p.owner]++;
                if (p.owner == 2) us.push_back(i); else theirs += p.kind != War::Capital && p.kind != War::Gate;
                why[2] += G.sys[p.sys].sites[p.site].kind != Site::Harbour || G.sys[p.sys].cat || len(G.sys[p.sys].at) > 30; why[3] += p.def != (p.owner == 1 ? 100 : 0) || p.threat || p.had || p.fell;
                for (int j : p.next) why[4] += j == i || std::count(w.at[j].next.begin(), w.at[j].next.end(), i) != 1; }
            kinds.insert(k); if (where[no].empty()) where[no] = sys;
            moved += where[no] != sys || int(sys.size()) != n;
            if (caps[1] < 0 || caps[2] < 0) { why[5]++; continue; }
            auto d = hops(w, us), e = hops(w, us, caps[1]), h = hops(w, {caps[2]}); for (int i = 0; i < n; i++) why[6] += d[i] == 99 || (i != caps[1] && e[i] == 99);      // all of one piece, and nothing hides behind their capital
            why[7] += d[caps[1]] < 3; why[8] += h[caps[1]] < *std::max_element(h.begin(), h.end()) - 1 || h[caps[1]] < 4; far = std::max(far, h[caps[1]]);
            why[9] += gates[1] != 1 || gates[2] != 1 || theirs < 3 || int(us.size()) < 3; why[10] += n == 12 && many != std::array<int, 6>{2, 2, 3, 2, 1, 2};
        }
        int sum = 0; for (int x : why) sum += x; bad += sum; layouts += int(kinds.size()); printf("   campaign %d: %zu layouts, up to %d links between the capitals; faults", no, kinds.size(), far); for (int x : why) printf(" %d", x); puts("");
    }
    ok(!bad && !moved, fmt_("six campaigns, either side, 50 seeds: %d faults, %d on other ground, %d layouts", bad, moved, layouts));
    int wrong = 0; for (int a = 0; a < CAMPAIGNS; a++) for (int b = a + 1; b < CAMPAIGNS; b++) { int n = 0; for (int s : where[a]) n += int(where[b].count(s)); wrong += b == a + 1 ? n < 2 || n > 3 : n > 0; }
    ok(!wrong, "neighbours in time share two or three places, the others none"); ok(warOpen(G, 6, 0, {}, 1).no == -1 && warOpen(G, -1, 0, {}, 1).no == -1, "there is no seventh");
    if (fails) { puts("FAILED"); return fails; }                                 // the rest needs ground to stand on
    {   // what is won or lost is found again, of the same kind, and can still be played
        int faults = 0, most = 0, least = 99; for (int no = 0; no + 1 < CAMPAIGNS; no++) for (uint64_t seed = 1; seed <= 40; seed++) for (int end : {War::Won, War::Truce, War::Lost}) {
            War w = warOpen(G, no, 9, {}, seed); w.end = end; Rng r; r.s = seed * 77 + 5; for (int i = 0; i < 5; i++) r.next();
            for (auto& p : w.at) p.owner = r.uni() < .5 ? 1 : 2;
            Legacy l; warClose(w, l); War v = warOpen(G, no + 1, 9, l, seed + 9); int n = 0, ours = 0, caps = 0, cap = 0, left = 0; std::vector<int> us;
            for (int i = 0; i < int(v.at.size()); i++) { auto& p = v.at[i]; if (p.owner == 2) { us.push_back(i); ours++; } else if (p.kind == War::Capital) { cap = i; caps++; } else left += p.kind != War::Gate;
                for (auto& q : w.at) if (q.sys == p.sys) { n++; faults += q.kind != p.kind || (p.owner == 2) != (end == War::Won || q.owner == 2); } }
            faults += n < 2 || caps != 1 || ours < 3 || left < 3 || hops(v, us)[cap] < 3; most = std::max(most, ours); least = std::min(least, ours); }
        ok(!faults, fmt_("ground carried over to the next campaign: %d faults, we begin with %d to %d places", faults, least, most));
        Legacy l; War w = warOpen(G, 1, 1, l, 3); w.end = War::Lost; warClose(w, l); bool once = l.offer(); warClose(w, l); War v = warOpen(G, 2, 0, l, 3); bool asked = l.offer() && !v.aid; bool taken = warHelp(v, l) && v.aid == 1 && l.debt == 1 && !l.offer() && !warHelp(v, l);
        w.end = War::Won; warClose(w, l); ok(!once && asked && taken && !l.losses, "two lost in a row: help is offered, comes only when asked for, and leaves a debt");
    }
    {   // the turn, step by step
        War w = warOpen(G, 1, 1, {}, 5); int t = -1, inner = -1, cap = -1, own = -1; for (int i = 0; i < 12; i++) { if (warCan(w, War::Job, i)) t = i; else if (w.at[i].owner == 2) own = i; else if (w.at[i].kind == War::Capital) cap = i; else inner = i; }
        ok(t >= 0 && !warCan(w, War::Fleet, t) && !warCan(w, War::Op, cap) && !warCan(w, War::Last, cap) && !warCan(w, War::Job, own) && !warCan(w, War::Guard, own) && (inner < 0 || !warCan(w, War::Op, inner)) && !warCan(w, War::Op, -1) && !warCan(w, 9, t) && !warCan(w, War::Op, 99), "one begins at the border, not with their capital");
        warDone(w, War::Op, t, true, 3); bool shut = w.turn == 0 && !warOpOpen(w, 3) && warOpOpen(w, 2);
        warDone(w, War::Op, t, true, 2); warDone(w, War::Job, t, true); bool open = w.at[t].def == 60 && warCan(w, War::Fleet, t) && w.ops == std::vector<int>{2}; double o = warOdds(w, t); w.prep = 7; double p = warOdds(w, t); warDone(w, War::Fleet, t, false); bool stays = w.at[t].def == 60 && !w.prep && w.turn == 3; warDone(w, War::Fleet, t, true);
        ok(open && o == .5 && p == .75 && stays && w.at[t].owner == 2 && w.taken == 1 && w.turn == 4, "forty off opens a fleet battle; one lost leaves the defence worn down; the odds go from a half to three quarters");
        for (int no : {0, 5}) { War q; q.no = no; int first = OPS[no][0], second = first + OPS[no][1]; q.ops = {0}; shut &= !warOpOpen(q, first) && warOpOpen(q, first - 1) && !warOpOpen(q, 0); q.ops = {0, 1}; shut &= warOpOpen(q, first) && warOpOpen(q, 2) && !warOpOpen(q, second); q.ops = {0, 1, first, first + 1}; shut &= warOpOpen(q, second) && warOpOpen(q, 2) && warOpOpen(q, warOps(no) - 1) && !warOpOpen(q, warOps(no)); }
        ok(shut && warOps(0) == 8 && warOps(5) == 10, "operations open group by group, two of one for the next, and a closed one costs no turn");
        while (w.turn < 6) idle(w);
        int x = -1; for (int i = 0; i < 12; i++) if (w.at[i].threat) x = i;
        if (x < 0) ok(false, "no strike on the sixth turn");
        else {
            War y = w; bool sign = w.at[x].threat == 2 && warCan(w, War::Skirmish, x) && !warCan(w, War::Guard, x); warDone(y, War::Skirmish, x, true); bool held = !y.at[x].threat; idle(w); idle(w);
            bool come = w.at[x].threat == -1 && warCan(w, War::Guard, x) && !warCan(w, War::Skirmish, x); y = w; warDone(y, War::Guard, x, false);
            ok(sign && held && come && y.at[x].owner == 1 && y.lost == 1, "a strike shows two turns ahead, a skirmish stops it, a guard battle lost loses the place");
            int gone = 0; for (uint64_t s = 1; s <= 2000; s++) { War z = w; z.seed = s; idle(z); gone += z.at[x].owner == 1; }
            ok(gone > 900 && gone < 1100, fmt_("left to the staff it is a coin: %d of 2000 lost", gone));
        }
        War f = warOpen(G, 5, 4, {}, 5); int before = 0, can = 0, who = -1, other = -1; for (int q = 0; q < 5; q++) before += warMayPact(f, q);
        f.turn = 9; for (int q = 0; q < 5; q++) if (warMayPact(f, q)) { can++; who = q; }
        bool sent = warPact(f, who, true) && f.aid == 1 && !warPact(f, (who + 1) % 4, true); f.turn = 18; bool again = warMayPact(f, who); for (int q = 0; q < 4; q++) if (warMayPact(f, q)) other = q;
        sent &= warPact(f, other, false) && f.calm == 1; f.turn = 23; idle(f); int threats = 0; for (auto& q : f.at) threats += q.threat != 0;
        ok(!before && can >= 2 && sent && !again && f.turn == 24 && !threats && !f.calm, "the others can be won over at the set turns, each once: a squadron, or a strike that does not come");
    }
    {   // kept in the middle and gone on with; and rubbish
        int differ = 0, half = 0, taken = 0, tries = 0; Rng r; r.s = 4711; std::vector<std::string> lines;
        for (int no = 0; no < CAMPAIGNS; no++) for (uint64_t seed = 1; seed <= 30; seed++) {
            War w = warOpen(G, no, 9, {}, seed * 0x9e3779b97f4a7c15ull), v;
            for (int k = 0; w.end == War::Open; k++) {
                std::string s = warSave(w); differ += !warLoad(G, s, v) || warSave(v) != s || s.find('\n') != std::string::npos; if (k % 9 == 0) lines.push_back(s);
                std::vector<std::pair<int, int>> C; for (int a = 0; a < 6; a++) for (int i = 0; i < int(w.at.size()); i++) if (warCan(w, a, i)) C.push_back({a, i});
                if (C.empty()) { differ++; break; }
                auto [a, i] = C[r.next() % C.size()]; bool won = r.uni() < .6; warDone(w, a, i, won); warDone(v, a, i, won); differ += warSave(w) != warSave(v); }
            std::string s = warSave(w); differ += !warLoad(G, s, v) || warSave(v) != s; }
        War none, back; differ += !warLoad(G, warSave(none), back) || back.no != -1; ok(!differ, fmt_("kept and gone on with at every turn: %d differences", differ));
        static const char* BITS[] = {" ", "-", "9", "0", "99999999999999999999", "x", "\n", " -1", " 4000000000", " 1", ""};
        for (int k = 0; k < 60000; k++) {
            std::string s = lines[r.next() % lines.size()]; for (int m = 1 + int(r.next() % 3); m > 0; m--) { size_t a = r.next() % (s.size() + 1); int how = int(r.next() % 4); if (how == 0 && k % 5 == 0) s.resize(a); else if (how == 1 && a < s.size()) s[a] = char(r.next()); else if (how == 2) s.insert(a, BITS[r.next() % 11]); else if (a < s.size()) s[a] = char('0' + r.next() % 10); }
            War w; tries++; if (!warLoad(G, s, w)) { half += w.no != -1 || !w.at.empty(); continue; }
            taken++; for (int t = 0; t < 50 && w.end == War::Open; t++) for (int a = 0; a < 6; a++) warDone(w, a, int(r.next() % 14), r.uni() < .5);
            warSees(w); warAhead(w); Legacy l; warClose(w, l); }
        for (const char* s : {"", "W1", "W1 ", "W2 1", "W1 0 0 3", "{}", "W1 -"}) { War w; half += warLoad(G, s, w); Legacy l; half += legacyLoad(s, l); }
        ok(!half && taken, fmt_("%d lines of rubbish, %d still made sense and were played on, %d wrongly believed", tries, taken, half));
        Legacy l, m; l.end = {1, 2, 3, 1, 0, 0}; l.side = {0, 1, 2, 0, 0, 4}; l.held = {255, 4095, 7, 0, 0, 16383}; l.losses = 1; l.debt = 2; l.own = true; std::string s = legacySave(l); bool same = legacyLoad(s, m) && legacySave(m) == s && m.own && m.held[5] == 16383;
        for (int k = 0; k < 20000; k++) { std::string x = s; x[r.next() % x.size()] = k % 2 ? char(r.next()) : char('0' + r.next() % 10); if (k % 3 == 0) x.resize(r.next() % x.size()); Legacy q; if (legacyLoad(x, q)) same &= warOpen(G, int(r.next() % 6), 4, q, 1).at.size() >= 8; }
        ok(same, "what the campaigns leave is kept too");
    }
    {   // the balance
        struct Aim { const Captain& c; double won[2], lost[2]; }; const Aim A[2] = {{CARELESS, {45, 55}, {15, 35}}, {CAREFUL, {70, 80}, {2, 10}}}; const double SLACK = 3; int missed = 0, stuck = 0;
        auto table = [&](const char* name, const std::function<Legacy(int)>& past, bool aim) {
            printf("   %s\n   campaign captain     won truce ahead  lost  turns  settled guards fleets\n", name);
            for (auto& a : A) for (int no = 0; no < CAMPAIGNS; no++) {
                int n = 1000, end[4] = {}, guards = 0, fleets = 0, ahead = 0; std::vector<int> T; Legacy l = past(no);
                for (int k = 0; k < n; k++) { Run r = play(warOpen(G, no, 9, l, uint64_t(k) * 31 + 7), a.c, uint64_t(k) * 6 + uint64_t(no) + 1); end[r.end]++; ahead += r.end == War::Truce && r.ahead; stuck += r.stuck; guards += r.guards; fleets += r.fleets; T.push_back(r.turns); }
                std::sort(T.begin(), T.end()); double won = end[1] * 100. / n, lost = end[3] * 100. / n; int mid = T[size_t(n / 2)];
                bool good = won >= a.won[0] - SLACK && won <= a.won[1] + SLACK && lost >= a.lost[0] - SLACK && lost <= a.lost[1] + SLACK && mid >= 24 && mid <= 32;
                printf("   %5d    %-9s %5.1f %5.1f %5.1f %5.1f  %4d   %5.1f  %4.1f  %4.1f%s\n", no, a.c.name, won, end[2] * 100. / n, ahead * 100. / n, lost, mid, 100 - end[2] * 100. / n, guards * 1. / n, fleets * 1. / n, aim && !good ? "   <- missed" : ""); if (aim) missed += !good; } };
        table("each on its own", [](int) { return Legacy{}; }, true);
        auto after = [](int end) { return [end](int no) { Legacy l; if (no) { l.end[no - 1] = end; l.held[no - 1] = end == War::Won ? 0xffff : 0; } return l; }; };
        table("after one that was won: for the eye only", after(War::Won), false); table("after one lost with everything: for the eye only", after(War::Lost), false);
        ok(!stuck, fmt_("%d left without something to do", stuck)); ok(!missed, fmt_("%d of 12 miss what was aimed at by more than %.0f points", missed, SLACK));
    }
    puts(fails ? "FAILED" : "all good"); return fails;
}
