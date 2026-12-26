// Fleet battles, staff against staff: how long, who wins, what each order, each habit and one good captain change, and what a step costs.
//   test_battle DATADIR            all of it, as many at a time as the computer has threads, less three; fails outside the tolerances
//   test_battle DATADIR one SEED RULE US THEM MODE [SIZE HEAVY]     one battle, one line; SIZE may be negative: a report every minute
//   test_battle DATADIR many N RULE US THEM MODE                    a table line for N seeds
#include "../sim/battle.h"
#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <string>
#include <thread>
#ifdef _WIN32
#define popen _popen
#define pclose _pclose
#endif
static std::string dir, self; static int bad = 0;
static void check(bool ok, const std::string& what) { printf("  %s %s\n", ok ? "ok  " : "FAIL", what.c_str()); bad += !ok; fflush(stdout); }
static const char* F[30] = {"", "titan", "destroyer", "sniper", "carrier", "patrol", "tug", "freighter", "frigate", "survey", "interceptor", "smuggler", "gunboat", "ram", "missile", "courier", "jammer", "armored", "privateer", "greyhound", "wolfhound", "hermit", "mammoth", "crane", "tortoise", "mastiff", "hyena", "dispatch", "reaver", "fast"};
static std::shared_ptr<const Design> design(int c) { static std::map<int, std::shared_ptr<const Design>> D; auto& d = D[c]; if (!d) d = Design::load(dir + "/" + (c ? F[c] : "armored") + ".ship"); return d; }
struct Out { int over = 0, crash = 0, fell = 0, stuck = 0, safe = 0; double t = 0, m1 = 0, m2 = 0, l1 = 0, l2 = 0, cost = 0, worst = 0; unsigned long long hash = 0; int most = 0; };
enum Mode { Staff, Hand, Strong, Idle };
static Out run(uint64_t seed, int rule, int us, int them, int mode, double size, int heavy) {
    World w(seed * 7919 + 13); Battle b; Battle::Plan p; p.seed = seed; p.rule = rule; p.size = std::abs(size); p.heavy = heavy; p.manner = {0, them, us}; Battle::muster(p); bool loud = size < 0;
    auto spawn = [&](int c, V3 at, V3 face, int team, const std::string& n) { int id = w.spawn(n, design(c), at, face, true); Ship* s = w.find(id); s->cls = c; s->team = team; return id; };
    b.open(w, p, {}, spawn); Out o; int me = -1; std::vector<double> cost; std::map<int, V3> last; std::map<int, int> still; double by[6] = {};
    if (mode == Strong) { me = spawn(29, {-1.05e5, 0, 0}, {1, 0, 0}, 2, "me"); w.find(me)->squad = 1000; }
    if (mode == Idle) { me = w.spawn("me", design(17), {-1.6e5, 0, 0}, {1, 0, 0}, false); w.find(me)->team = 2; }
    while (!b.over && b.t < 1800) {
        auto a = std::chrono::steady_clock::now(); w.step(); b.step(w); if (loud) for (auto& e : w.events) if (e.type == Event::Hit) by[std::clamp(e.spinal, 0, 5)] += e.count; if (w.tick % 8 == 0) cost.push_back(std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - a).count());
        if (mode == Strong && w.tick % 60 == 0) if (Ship* s = w.find(me); s && s->alive) {           // one determined ship that only wants the enemy flag
            Ship* f = w.find(b.flag[1]); s->sOrder = 0; s->sPrey = f && f->alive ? f->id : -1; V3 to; if (f && f->alive) to = f->pos; else { double r = 1e18; for (auto& q : b.squads) if (q.team == 1 && !q.ships.empty() && len(q.mid - s->pos) < r) r = len(q.mid - s->pos), to = q.mid; }
            s->sAt = to + norm(s->pos - to) * 2.4e4;
        }
        if (mode == Hand && w.tick % 600 == 0 && !b.rout) {                                          // a simple captain: two squads on the weakest one, the rest is the staff's
            const Squad* weak = nullptr; for (auto& q : b.squads) if (q.team == 1 && !q.ships.empty() && !q.convoy && (!weak || q.force < weak->force)) weak = &q;
            std::vector<std::pair<double, int>> k; for (auto& q : b.squads) if (q.team == 2 && !q.ships.empty() && !q.convoy) { b.release(q.id); if (weak && std::find(q.ships.begin(), q.ships.end(), b.flag[2]) == q.ships.end()) k.push_back({len(q.mid - weak->mid), q.id}); }
            std::sort(k.begin(), k.end()); for (size_t i = 0; i < k.size() && i < 2; i++) b.order(k[i].second, Squad::Attack, weak->id, {});
        }
        if (w.tick % 3600 == 0) {
            int n = 0; for (auto& s : w.ships) if (s->alive && s->real()) { n++; if (s->bot && s->thrustMax() > .5 * s->spec().engine_n && len(s->vel) < 1 && last.count(s->id) && len(last[s->id] - s->pos) < 50 && len(s->sAt - s->pos) > 5e3) still[s->id]++; last[s->id] = s->pos; }
            o.most = std::max(o.most, n);
            if (loud) { printf("%2.0f min  morale %.2f %.2f  lost %.1f/%.1f %.1f/%.1f odds %.2f ships %d\n", b.t / 60, b.morale[2], b.morale[1], b.lost[2], b.total[2], b.lost[1], b.total[1], b.odds(2), n); printf("     cells by light %.0f spinal %.0f missile %.0f heavy %.0f torpedo %.0f ram %.0f\n", by[0], by[1], by[2], by[3], by[4], by[5]); for (auto& q : b.squads) if (!q.ships.empty()) printf("     %d t%d %-10s n%zu/%d f%.1f o%d p%d (%.0f %.0f %.0f)\n", q.id, q.team, q.name.c_str(), q.ships.size(), q.was, q.force, q.order, q.prey, q.mid.x / 1e3, q.mid.y / 1e3, q.mid.z / 1e3); }
        }
        if (rule == 4 && w.tick % 60 == 0) for (auto& s : w.ships) if (s->alive && s->real() && s->thrustMax() > .5 * s->spec().engine_n && len(s->pos) < 1e4) o.fell++;
    }
    for (auto& [i, n] : still) o.stuck += n > 1;
    std::sort(cost.begin(), cost.end()); o.cost = cost[cost.size() / 2]; o.worst = cost[size_t(cost.size() * .99)]; o.over = b.over; o.t = b.t; o.m1 = b.morale[1]; o.m2 = b.morale[2]; o.l1 = b.lost[1] / b.total[1]; o.l2 = b.lost[2] / b.total[2]; o.hash = w.hash(); o.safe = b.safe[1] + b.safe[2]; return o;
}
struct Job { uint64_t seed; int rule, us, them, mode, heavy; Out o; };
static void batch(std::vector<Job>& J) {
    std::atomic<size_t> next{0}; std::vector<std::thread> T;
    for (int k = 0, n = std::max(2, int(std::thread::hardware_concurrency()) - 3); k < n; k++) T.emplace_back([&] { for (size_t i; (i = next++) < J.size();) {
        Job& j = J[i]; char cmd[600]; snprintf(cmd, sizeof cmd, "\"\"%s\" \"%s\" one %llu %d %d %d %d 1 %d\"", self.c_str(), dir.c_str(), (unsigned long long)j.seed, j.rule, j.us, j.them, j.mode, j.heavy);
#ifndef _WIN32
        snprintf(cmd, sizeof cmd, "'%s' '%s' one %llu %d %d %d %d 1 %d", self.c_str(), dir.c_str(), (unsigned long long)j.seed, j.rule, j.us, j.them, j.mode, j.heavy);
#endif
        FILE* f = popen(cmd, "r"); char l[400] = {}; Out& o = j.o; o.crash = 1; if (f) { if (fgets(l, sizeof l, f) && sscanf(l, "%d %lf %lf %lf %lf %lf %lf %lf %d %d %d %d %llx", &o.over, &o.t, &o.m2, &o.m1, &o.l2, &o.l1, &o.cost, &o.worst, &o.most, &o.stuck, &o.fell, &o.safe, &o.hash) == 13) o.crash = 0; pclose(f); } } });
    for (auto& t : T) t.join();
}
struct Sum { int n = 0, crash = 0, stuck = 0, fell = 0, safe = 0, most = 0; double us = 0, p10 = 0, p50 = 0, p90 = 0, l1 = 0, l2 = 0, cost = 0, worst = 0; };
static Sum sum(const std::vector<Job>& J, size_t a, size_t e) {
    Sum s; std::vector<double> T, C; for (size_t i = a; i < e; i++) { const Out& o = J[i].o; s.n++; s.crash += o.crash; if (o.crash) continue; s.us += o.over == 2 ? 1 : o.over == 3 ? .5 : 0; T.push_back(o.t / 60); C.push_back(o.cost); s.worst = std::max(s.worst, o.worst); s.l1 += o.l1; s.l2 += o.l2; s.stuck += o.stuck; s.fell += o.fell; s.safe += o.safe; s.most = std::max(s.most, o.most); }
    if (T.empty()) return s;
    s.us /= T.size(); s.l1 /= T.size(); s.l2 /= T.size(); std::sort(T.begin(), T.end()); std::sort(C.begin(), C.end()); auto q = [&](double p) { return T[size_t(p * (T.size() - 1))]; }; s.p10 = q(.1); s.p50 = q(.5); s.p90 = q(.9); s.cost = C[C.size() / 2]; return s;
}
static Sum many(int n, int rule, int us, int them, int mode, int heavy = 2, int first = 1) { std::vector<Job> J; for (int i = 0; i < n; i++) J.push_back({uint64_t(first + i), rule, us, them, mode, heavy, {}}); batch(J); return sum(J, 0, J.size()); }
static void line(const char* what, const Sum& s) { printf("%-28s n %3d  we win %4.0f%%  minutes %4.1f %4.1f %4.1f  lost us %.2f them %.2f  step %.2f ms (99%% %.2f)  ships %d  stuck %d crash %d\n", what, s.n, 100 * s.us, s.p10, s.p50, s.p90, s.l2, s.l1, s.cost, s.worst, s.most, s.stuck, s.crash); fflush(stdout); }
int main(int c, char** v) {
    self = v[0]; dir = c > 1 ? v[1] : "data"; std::string op = c > 2 ? v[2] : ""; auto a = [&](int i, int d) { return c > i ? atoi(v[i]) : d; };
    if (op == "one") { Out o = run(a(3, 1), a(4, 0), a(5, 0), a(6, 0), a(7, 0), c > 8 ? atof(v[8]) : 1, a(9, 2)); printf("%d %.1f %.3f %.3f %.3f %.3f %.3f %.3f %d %d %d %d %llx\n", o.over, o.t, o.m2, o.m1, o.l2, o.l1, o.cost, o.worst, o.most, o.stuck, o.fell, o.safe, o.hash); return 0; }
    if (op == "many") { line("", many(a(3, 24), a(4, 0), a(5, 0), a(6, 0), a(7, 0), a(8, 2))); return 0; }
    std::vector<Job> J; auto put = [&](int n, int rule, int us, int them, int mode) { size_t at = J.size(); for (int i = 0; i < n; i++) J.push_back({uint64_t(at + i + 1), rule, us, them, mode, 2, {}}); return std::pair<size_t, size_t>{at, J.size()}; };
    using P = std::pair<size_t, size_t>; const int N = 20; P even[3], cross[5], rules[5], hand, strong, idle;
    for (int m = 0; m < 3; m++) even[m] = put(N, 0, m, m, Staff), cross[m] = put(N, 0, m, (m + 1) % 3, Staff);
    cross[3] = put(N, 0, 3, 0, Staff); cross[4] = put(N, 0, 4, 1, Staff);
    for (int r = 1; r < 5; r++) rules[r] = put(24, r, 0, 0, Staff);
    hand = put(2 * N, 0, 0, 0, Hand); strong = put(N, 0, 0, 0, Strong); idle = put(8, 0, 0, 0, Idle); J.push_back(J[0]); batch(J);      // the last one is the first again
    auto s = [&](const char* what, P p) { Sum x = sum(J, p.first, p.second); line(what, x); return x; }; double won = 0, slow = 0, dear = 0; int crash = 0, stuck = 0; std::vector<double> T; char b[200];
    for (int m = 0; m < 3; m++) { Sum x = s(m == 0 ? "steady against steady" : m == 1 ? "bold against bold" : "wary against wary", even[m]); won += x.us / 3; for (size_t i = even[m].first; i < even[m].second; i++) T.push_back(J[i].o.t / 60); }
    static const char* H[] = {"steady against bold", "bold against wary", "wary against steady", "round the side, steady", "our own flag, bold"}; for (int m = 0; m < 5; m++) { Sum x = s(H[m], cross[m]); snprintf(b, sizeof b, "no habit is hopeless against another: %.0f%%", 100 * x.us); check(x.us > .2 && x.us < .8, b); }
    static const char* R[] = {"", "convoy", "fog", "station", "pull"}; for (int r = 1; r < 5; r++) { Sum x = s(R[r], rules[r]); snprintf(b, sizeof b, "%s: half are over in %.1f min, we win %.0f%%", R[r], x.p50, 100 * x.us); check(x.p50 >= 10 && x.p50 <= 25.1 && x.us > .15 && x.us < .85, b); }
    Sum h = s("a simple captain", hand), g = s("one strong ship", strong); s("a captain who does nothing", idle); double e = won;
    snprintf(b, sizeof b, "a clumsy captain does not ruin it: %.0f%% against %.0f%% of the staff alone", 100 * h.us, 100 * e); check(h.us >= e - .12, b); snprintf(b, sizeof b, "one good ship helps and does not decide it: %.0f%%", 100 * g.us); check(g.us >= e && g.us <= .95, b);
    for (auto& j : J) crash += j.o.crash, stuck += j.o.stuck, slow = std::max(slow, j.o.worst), dear = std::max(dear, j.o.cost); std::sort(T.begin(), T.end()); double mid = T[T.size() / 2];
    snprintf(b, sizeof b, "evenly matched: we win %.0f%% of %zu", 100 * won, T.size()); check(won > .37 && won < .63, b);                             // 45 to 55 is wanted; sixty battles cannot tell any closer
    snprintf(b, sizeof b, "a quarter of an hour and more: %.1f %.1f %.1f min", T[T.size() / 10], mid, T[T.size() * 9 / 10]); check(mid >= 15 && mid <= 25 && T[T.size() / 10] >= 12, b);
    snprintf(b, sizeof b, "%zu battles, %d crashed, %d ships stuck", J.size(), crash, stuck); check(!crash && stuck <= int(J.size()) / 10, b); check(J[0].o.hash == J.back().o.hash && !J[0].o.crash, "the same battle comes out the same"); snprintf(b, sizeof b, "a step costs %.2f ms, at worst %.2f", dear, slow); check(dear < 2, b);
    puts(bad ? "FAILED" : "ALL PASSED"); return bad != 0;
}
