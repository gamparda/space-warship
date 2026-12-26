// Balance lab: AI captains in random refits fight each other under the real rules.
//   refit_lab DATA_DIR FIGHTS duel|team|preset|ships|ups|kit SEED [NAME=VALUE ...]      NAME=VALUE: extra `param` for the option, e.g. E3.aux_w=2e9
#include <algorithm>
#include <atomic>
#include <cstdio>
#include <map>
#include <mutex>
#include <thread>
#include "refit.h"
#include "ups.h"
#include "world.h"
using P = std::shared_ptr<const Design>;
static const char* NM[4][4] = {{"spinal", "torpedo", "guns", "sniper"}, {"plain", "armour", "lasers", "field"}, {"std", "thrust", "cooling", "reactor"}, {"aim", "multi", "phantom", "oracle"}};
struct Res { double s, T; bool kill; };
static double left(Ship& s) { if (!s.alive) return 0; double m = 0; for (auto& x : s.hull.mods) m += x.working(); return m / s.hull.mods.size(); }
static Res fight(std::vector<P> a, std::vector<P> b, int sd, double far = 0) {
    World w(sd); int n = a.size(), k; double an = sd * 1.7, d = sd % 3 == 0 ? 3e4 : sd % 3 == 1 ? 5e4 : 9e4; if (far > 0) d = far; V3 p{std::cos(an) * d / 2, std::sin(an) * d / 2, 2e3}, q = norm(V3{-p.y, p.x, 0}); std::vector<int> id[2];
    for (k = 0; k < n; k++) for (int side = 0; side < 2; side++) { V3 o = q * ((k - (n - 1) / 2.) * 9e3) + V3{0, 0, (k % 2) * 4e3}; bool first = (sd + side) & 1; V3 at = first ? p + o : -p - o; int i = w.spawn("s", first ? a[k] : b[k], at, norm(-at), true); w.find(i)->team = first ? 1 : 2; id[!first].push_back(i); }
    auto up = [&](int z) { int c = 0; for (int i : id[z]) c += w.find(i)->alive; return c; };
    for (k = 0; k < 60 * 240 && up(0) && up(1); k++) w.step();
    double x[2] = {}; for (int z = 0; z < 2; z++) for (int i : id[z]) x[z] += left(*w.find(i)) / n;
    return {x[0] - x[1] > .12 / n ? 1. : x[1] - x[0] > .12 / n ? 0. : .5, k / 60., !up(0) || !up(1)};
}
template <class F> static void parallel(int n, F f) { std::atomic<int> nx{0}; std::vector<std::thread> t; for (int i = 0; i < 9; i++) t.emplace_back([&] { int k; while ((k = nx++) < n) f(k); }); for (auto& x : t) x.join(); }
// The 8 km ship alone against a pack of 24: what each choice is worth in kills and in what is left of the ship.
static const char* BG[4][4] = {{"spinal", "batteries", "missiles", "siege torp"}, {"field", "armour", "lasers", "nano"}, {"warp", "inertia", "reactor", "radiators"}, {"24 locks", "phantoms", "oracle", "jammer"}};
static int bigLab(const std::string& dir, int N, int seed, int foes, const std::vector<std::string>& extra) {
    BigRefit rf = BigRefit::load(dir + "/titan.ship", dir + "/titan.refit"); auto R = Design::load(dir + "/destroyer.ship"), L = Design::load(dir + "/sniper.ship"), T = Design::load(dir + "/titan.ship");
    for (auto& s : extra) { size_t d = s.find('.'), e = s.find('='); BigRefit::Rule u{true, {}, "param " + s.substr(d + 1, e - d - 1) + " " + s.substr(e + 1) + "\n"}; if (s[0] != '*') u.of.push_back({int(std::string("KDES").find(s[0])), s[1] - '0'}); rf.rules.push_back(u); }
    std::vector<P> D(BigRefit::COUNT); std::atomic<int> bad{0}; double lo = 1e30, hi = 0; std::mutex mu;
    if (N <= 0) parallel(BigRefit::COUNT, [&](int i) { try { D[i] = rf.make(i); Hull h(D[i]); std::lock_guard<std::mutex> l(mu); lo = std::min(lo, h.mass); hi = std::max(hi, h.mass); } catch (const std::exception& e) { std::lock_guard<std::mutex> l(mu); if (bad++ < 6) { auto o = BigRefit::choices(i); printf("  BAD "); for (int x : o) printf("%d", x); printf(" %s\n", e.what()); } } });
    if (N <= 0) printf("%d refits, %d broken, mass %.2e to %.2e, prototype %.2e\n", BigRefit::COUNT, int(bad), lo, hi, Hull(T).mass); if (bad || N <= 0) return bad;
    if (foes == 1) {                                                          // one refit against another
        std::vector<std::array<int, 2>> c(N); std::vector<Res> q(N); Rng rg; rg.s = seed; for (auto& x : c) for (int& y : x) y = int(rg.uni() * BigRefit::COUNT) % BigRefit::COUNT;
        parallel(N, [&](int i) { World w(seed + i); int id[2]; for (int k = 0; k < 2; k++) { double d = 4e4 + i % 3 * 2e4; V3 p{(k ? -1 : 1) * d, 0, 0}; id[k] = w.spawn("t", rf.make(c[i][k]), p, norm(p * -1.), true); w.find(id[k])->cls = 1; }
            for (int k = 0; k < 60 * 300 && w.find(id[0])->alive && w.find(id[1])->alive; k++) w.step();
            double d = left(*w.find(id[0])) - left(*w.find(id[1])); q[i] = {d > .05 ? 1. : d < -.05 ? 0. : .5, 0, !w.find(id[0])->alive || !w.find(id[1])->alive}; });
        double K = 0; for (auto& x : q) K += 100. * x.kill / N; printf("%d duels, %.0f%% end by a kill\n", N, K); std::vector<double> W(16, 0);
        for (int it = 0; it < 500; it++) { std::vector<double> G(16, 0); for (int i = 0; i < N; i++) { double f = 0, x[16] = {}; auto a = BigRefit::choices(c[i][0]), b = BigRefit::choices(c[i][1]); for (int k = 0; k < 8; k++) x[k / 2 * 4 + a[k]]++, x[k / 2 * 4 + b[k]]--; for (int z = 0; z < 16; z++) f += x[z] * W[z]; f = q[i].s - 1 / (1 + std::exp(-f)); for (int z = 0; z < 16; z++) G[z] += f * x[z]; } for (int z = 0; z < 16; z++) W[z] += 1.2 * G[z] / N; for (int g = 0; g < 4; g++) { double m = 0; for (int k = 0; k < 4; k++) m += W[g * 4 + k] / 4; for (int k = 0; k < 4; k++) W[g * 4 + k] -= m; } }
        for (int g = 0; g < 4; g++) { for (int k = 0; k < 4; k++) printf("  %-10s %3.0f%%", BG[g][k], 100 / (1 + std::exp(-W[g * 4 + k]))); puts(""); } return 0;
    }
    struct X { int code; double kills, left; bool dead; }; std::vector<X> r(N + 40); Rng rg; rg.s = seed; for (int i = 0; i < N + 40; i++) r[i].code = i < N ? int(rg.uni() * BigRefit::COUNT) % BigRefit::COUNT : -1;
    parallel(N + 40, [&](int i) {
        World w(seed + i); int t = w.spawn("t", r[i].code < 0 ? T : rf.make(r[i].code), {}, {1, 0, 0}, true); w.find(t)->cls = 1;
        for (int k = 0; k < foes; k++) { double a = k * 6.283 / foes + seed + i; V3 p{std::cos(a) * 6e4, std::sin(a) * 6e4, (k % 5 - 2) * 4e3}; bool lan = k % 4 == 3; if (lan) p = p * 1.9; w.find(w.spawn("e", lan ? L : R, p, norm(p * -1.), true))->team = 1; }
        for (int k = 0; k < 60 * 240 && w.find(t)->alive && w.find(t)->kills < foes; k++) w.step();
        r[i].kills = w.find(t)->kills; r[i].left = left(*w.find(t)); r[i].dead = !w.find(t)->alive;
    });
    double mk = 0, ml = 0, md = 0, pk = 0, pl = 0; for (int i = 0; i < N; i++) mk += r[i].kills / N, ml += r[i].left / N, md += 100. * r[i].dead / N; for (int i = N; i < N + 40; i++) pk += r[i].kills / 40, pl += r[i].left / 40;
    printf("%d fights against %d: mean %.1f kills, %.0f%% left, %.0f%% lost.  prototype %.1f kills, %.0f%% left\n", N, foes, mk, 100 * ml, md, pk, 100 * pl);
    for (int g = 0; g < 4; g++) for (int o = 0; o < 4; o++) {
        double a[2] = {}, b[2] = {}, n[2] = {}, v = 0; for (int i = 0; i < N; i++) { auto q = BigRefit::choices(r[i].code); int h = q[2 * g] == o || q[2 * g + 1] == o; a[h] += r[i].kills; b[h] += r[i].left; n[h]++; v += (r[i].kills - mk) * (r[i].kills - mk) / N; }
        printf("  %-10s kills %+5.1f   left %+5.0f%%   (error %.1f)\n", BG[g][o], a[1] / n[1] - a[0] / n[0], 100 * (b[1] / n[1] - b[0] / n[0]), 2 * std::sqrt(v / N));
    }
    return 0;
}
int main(int c, char** v) {
    if (c > 4 && std::string(v[3]).rfind("big", 0) == 0) return bigLab(v[1], atoi(v[2]), atoi(v[4]), atoi(v[3] + 3) ? atoi(v[3] + 3) : 24, std::vector<std::string>(v + 5, v + c));      // big24: against 24
    std::string dir = v[1], mode = v[3]; Refit rf = Refit::load(dir + "/spine.ship", dir + "/cruiser.refit"); int N = atoi(v[2]), seed = atoi(v[4]);
    for (int i = 5; i < c && mode != "ships"; i++) { std::string s = v[i]; size_t d = s.find('.'), e = s.find('='); rf.option[std::string("KDES").find(s[0])][s[1] - '0'] += "param " + s.substr(d + 1, e - d - 1) + " " + s.substr(e + 1) + "\n"; }
    std::vector<P> D(256); for (int i = 0; i < 256; i++) D[i] = rf.make(i);
    if (mode == "fleet" || mode == "fleetkit" || mode == "fleetnode") {                                  // every hull against every other one (both with TEAM ships); or with all it can buy against itself bare
        static const char* F[] = {"spine", "destroyer", "sniper", "patrol", "tug", "freighter", "frigate", "survey", "interceptor", "smuggler", "gunboat", "ram", "missile", "courier", "jammer", "armored", "privateer", "greyhound", "wolfhound", "hermit", "mammoth", "crane", "tortoise", "mastiff", "hyena", "dispatch", "reaver", "fast"}; std::vector<P> H; for (auto f : F) H.push_back(std::string(f) == "spine" ? D[0] : Design::load(dir + "/" + f + ".ship"));
        if (N == 0) { for (size_t x = 0; x < H.size(); x++) { Hull h(H[x]); const Spec& S = H[x]->spec; int e = 0; for (auto& m : H[x]->modules) e += m.type == Mod::Engine; printf("%12s %7.0f t  %5.1f g  %d cells\n", F[x], h.mass / 1000, S.engine_n * e / h.mass / 9.81, H[x]->count()); } return 0; }
        size_t size = getenv("TEAM") ? atoi(getenv("TEAM")) : 1; Ups U = Ups::load(dir + "/common.ups"), C = Ups::load(dir + "/cruiser.ups"); if (mode == "fleet") { printf("%12s", ""); for (auto f : F) printf("%7.6s", f); puts(""); }
        if (mode == "fleetnode") {                                                // hull ROW: every node alone, all its levels, against the same hull bare
            size_t x = atoi(getenv("ROW")); auto& u = x ? U : C; std::string only = getenv("KEY") ? std::string(",") + getenv("KEY") + "," : "";
            size_t y = getenv("FOE") ? atoi(getenv("FOE")) : x;      // or against hull FOE; then the last number is the bare hull against it
            for (size_t i = 0; i < u.nodes.size(); i++) if (!u.nodes[i].root && !u.nodes[i].relic && u.nodes[i].slot < 0 && u.suits(*H[x], int(i)) && (only.empty() || only.find("," + u.nodes[i].key + ",") != std::string::npos)) {
                auto k = u.fresh(); k.lv[i] = u.nodes[i].levels(); P one = u.fit(H[x], k); double w = 0, w0 = 0; std::mutex mu;
                parallel(N, [&](int j) { auto r = fight(std::vector<P>(size, one), std::vector<P>(size, H[y]), seed + j + 1); std::lock_guard<std::mutex> l(mu); w += r.s / N; auto q = getenv("FOE") ? fight(std::vector<P>(size, H[x]), std::vector<P>(size, H[y]), seed + j + 1) : Res{}; w0 += q.s / N; }); printf("%s %s %.0f%% %.0f%%\n", F[x], u.nodes[i].key.c_str(), 100 * w, 100 * w0); fflush(stdout);
            }
            return 0;
        }
        for (size_t x = 0; x < H.size(); x++) {
            if (getenv("ROW") && int(x) < atoi(getenv("ROW"))) continue; if (getenv("ONE") && int(x) != atoi(getenv("ONE"))) continue;          // only from this one on
            printf("%12s", F[x]); double all = 0;
            for (size_t y = 0; y < H.size(); y++) {
                if (mode == "fleetkit" && y > 2) break;
                P one = H[x], two = H[y]; if (mode == "fleetkit") { two = one; auto& u = x ? U : C; auto k = u.fresh(); for (size_t i = 0; i < u.nodes.size(); i++) if (u.nodes[i].slot < 0 && !u.nodes[i].relic && u.suits(*one, int(i)) && (y == 0 || (y == 1) == (u.nodes[i].levels() > 1))) k.lv[i] = u.nodes[i].levels(); one = u.fit(one, k); }
                double w = 0; std::mutex mu; parallel(N, [&](int i) { auto r = fight(std::vector<P>(size, one), std::vector<P>(size, two), seed + i + 1); std::lock_guard<std::mutex> l(mu); w += r.s / N; }); printf("%6.0f%%", 100 * w); all += w; fflush(stdout);
            }
            printf(mode == "fleet" ? "   %.0f%%\n" : "   (all, numbers, abilities)\n", 100 * all / H.size());
        }
        return 0;
    }
    if (mode == "ups" || mode == "kit") {                                         // what a node is worth: the same fights with and without it (all levels). KEY=ONLY picks some; extra arguments KEY.name=value set one of its numbers
        Ups U = Ups::load(dir + "/cruiser.ups"); std::string only = getenv("KEY") ? std::string(",") + getenv("KEY") + "," : "";
        for (int i = 5; i < c; i++) { std::string s = v[i]; size_t d = s.find('.'), e = s.find('='); int k = U.find(s.substr(0, d)); if (k < 0) return 1; bool f = false; for (auto& q : U.nodes[k].sets) if (q.what == s.substr(d + 1, e - d - 1)) q.by = atof(s.c_str() + e + 1), f = true; if (!f) U.nodes[k].sets.push_back({s.substr(d + 1, e - d - 1), '=', atof(s.c_str() + e + 1)}); }
        static const std::map<std::string, std::array<int, 4>> FOR = {{"Wa", {0, -1, -1, -1}}, {"Wb", {0, -1, -1, -1}}, {"Wd", {0, -1, -1, -1}}, {"Ta", {1, -1, -1, -1}}, {"Tb", {1, -1, -1, -1}}, {"Tc", {1, -1, -1, -1}}, {"Ec", {-1, -1, -1, 1}}, {"Ef", {-1, -1, -1, 2}}, {"De", {-1, 2, -1, -1}}, {"Dg", {-1, 3, -1, -1}}, {"Re", {-1, -1, 3, -1}}};
        static const std::map<std::string, int> FOE = {{"Gc", 1}, {"De", 1}, {"Me", 1}, {"Dg", 0}, {"Pa", 0}, {"Dc", 2}};          // only of use against this weapon: 0 spinal 1 torpedo 2 guns
        int size = getenv("TEAM") ? 3 : 1;
        auto run = [&](const std::string& key, std::array<int, 4> own, int foe, const Ups::Kit& kit) {
            double w0 = 0, w1 = 0, up = 0, dn = 0, k0 = 0; std::mutex mu;
            parallel(N, [&](int i) {
                Rng rg; rg.s = (seed + i) * 7919ull + 13; std::vector<P> a, a2, b;
                for (int k = 0; k < size; k++) { std::array<int, 4> x, y; for (int g = 0; g < 4; g++) x[g] = own[g] >= 0 ? own[g] : int(rg.uni() * 4) & 3, y[g] = !g && foe >= 0 ? foe : int(rg.uni() * 4) & 3; if (key == "kit" && getenv("SAME")) y = x; P q = D[Refit::code(x)]; a.push_back(q); a2.push_back(U.fit(q, kit)); b.push_back(D[Refit::code(y)]); }
                Res p = fight(a, b, seed + i + 1), q = fight(a2, b, seed + i + 1); std::lock_guard<std::mutex> l(mu); w0 += p.s / N; w1 += q.s / N; up += q.s > p.s; dn += q.s < p.s; k0 += double(q.kill) / N;
            });
            printf("  %-4s %3.0f%% -> %3.0f%%   %+5.1f  (+-%.1f)   better %3.0f worse %3.0f   killed %.0f%%\n", key.c_str(), 100 * w0, 100 * w1, 100 * (w1 - w0), 200 * std::sqrt(up + dn) / N, up, dn, 100 * k0); fflush(stdout);
        };
        if (mode == "kit") {                                                      // everything there is, everything that only turns a number, everything that does something
            for (int m = 0; m < 3; m++) { Ups::Kit k = U.fresh(); for (size_t i = 0; i < U.nodes.size(); i++) if (U.nodes[i].slot < 0 && !U.nodes[i].relic && (m == 0 || (m == 1) == (U.nodes[i].levels() > 1))) k.lv[i] = U.nodes[i].levels(); printf("%s\n", m == 0 ? "all" : m == 1 ? "numbers" : "abilities"); run("kit", {-1, -1, -1, -1}, -1, k); }
            return 0;
        }
        for (size_t i = 0; i < U.nodes.size(); i++) { auto& n = U.nodes[i]; if (n.root || n.slot >= 0 || (!only.empty() && only.find("," + n.key + ",") == std::string::npos)) continue; Ups::Kit k = U.fresh(); k.lv[i] = n.levels(); auto f = FOR.find(n.key); auto o = FOE.find(n.key); run(n.key, f == FOR.end() ? std::array<int, 4>{-1, -1, -1, -1} : f->second, o == FOE.end() ? -1 : o->second, k); }
        return 0;
    }
    if (mode == "preset") {
        const int pr[4] = {Refit::code({0, 1, 0, 3}), Refit::code({1, 0, 1, 0}), Refit::code({2, 2, 3, 1}), Refit::code({3, 1, 3, 2})}; const int A[6] = {0, 0, 0, 1, 1, 2}, B[6] = {1, 2, 3, 2, 3, 3}; double X[4][4] = {}; std::mutex mu;
        parallel(6 * N, [&](int i) { int a = A[i % 6], b = B[i % 6]; Res r = fight({D[pr[a]]}, {D[pr[b]]}, seed + i / 6); std::lock_guard<std::mutex> l(mu); X[a][b] += 100 * r.s / N; X[b][a] += 100 * (1 - r.s) / N; });
        for (auto& r : X) printf("  %4.0f %4.0f %4.0f %4.0f\n", r[0], r[1], r[2], r[3]);
        return 0;
    }
    if (mode == "ships") {                                                        // the three smaller hulls against each other, one to one and as squads of three
        const char* H[3] = {"cruiser", "destroyer", "sniper"}; P h[3] = {D[Refit::code({0, 0, 0, 0})], Design::load(dir + "/destroyer.ship"), Design::load(dir + "/sniper.ship")};
        for (int i = 5; i < c; i++) { std::string s = v[i]; size_t d = s.find('.'), e = s.find('='); for (int k = 0; k < 3; k++) if (s.substr(0, d) == H[k]) { auto q = std::make_shared<Design>(*h[k]); if (double* x = q->spec.get(s.substr(d + 1, e - d - 1))) *x = atof(s.c_str() + e + 1); else printf("no such number: %s\n", v[i]); h[k] = q; } }      // e.g. sniper.plate=9
        if (const char* g = getenv("TRACE")) {                                    // TRACE="0 1 60000": what happens in N such fights, for each side
            int a, b; double far; if (sscanf(g, "%d %d %lf", &a, &b, &far) != 3) return 1; std::map<std::string, double> C[2];
            for (int i = 0; i < N; i++) {
                World w(seed + i); int id[2]; for (int k = 0; k < 2; k++) { id[k] = w.spawn("s", h[k ? b : a], V3{(k ? 1 : -1) * far / 2, 0, k * 2e3}, V3{k ? -1. : 1., 0, 0}, true); w.find(id[k])->team = k; }
                for (int t = 0; t < 60 * 240 && w.find(id[0])->alive && w.find(id[1])->alive; t++) { w.step();
                    for (int k = 0; k < 2; k++) { Ship& s = *w.find(id[k]); C[k]["s hot"] += s.hot * DT; C[k]["s dark"] += (s.blackout > 0) * DT; C[k]["s faults"] += s.faults.size() * DT; C[k]["s solution"] += (s.tracks[id[!k]].level >= 3) * DT; C[k]["s alive"] += DT; C[k]["km mean"] += len(s.pos - w.find(id[!k])->pos) / 1e3 / 14400; }
                    for (auto& e : w.events) { int k = e.to == id[1]; std::string n = std::to_string(int(e.type)); if (e.type == Event::Hit) C[!k]["hits kind " + std::to_string(e.spinal)]++, C[!k]["cells kind " + std::to_string(e.spinal)] += e.count; else if (e.type == Event::Fire || e.type == Event::SpinalFire || e.type == Event::Launch) C[e.from == id[1]][e.type == Event::Fire ? "shots gun" : e.type == Event::SpinalFire ? "shots spinal" : "shots missile " + std::to_string(e.spinal)]++; else if (e.type == Event::Intercept) C[e.from == id[1]]["intercepts"]++; else if (e.type == Event::Disabled && e.module >= 0) C[k]["lost " + std::string(info(w.find(e.to)->hull.d->modules[e.module].type).name)]++; }
                }
                for (int k = 0; k < 2; k++) C[k]["left %"] += 100 * left(*w.find(id[k])), C[k]["dead"] += !w.find(id[k])->alive;
            }
            for (int k = 0; k < 2; k++) { printf("%s:", H[k ? b : a]); for (auto& [n, v] : C[k]) printf("  %s %.1f", n.c_str(), v / N); puts(""); }
            return 0;
        }
        bool any = getenv("ANY") != nullptr;                                      // the cruiser in a refit chosen at random for every fight
        for (int n = 1; n <= (getenv("ONE") ? 1 : 3); n += 2) for (int a = 0; a < 3; a++) for (int b = a + 1; b < 3; b++) {
            static const double FAR[4] = {3e4, 6e4, 9e4, 1.5e5}; double x[4] = {}, T = 0, K = 0; std::mutex mu;
            parallel(4 * N, [&](int i) { Res r = fight(std::vector<P>(n, any && !a ? D[(seed * 7919 + i / 4 * 104729) & 255] : h[a]), std::vector<P>(n, h[b]), seed + i / 4, FAR[i % 4]); std::lock_guard<std::mutex> l(mu); x[i % 4] += 100 * r.s / N; T += r.T / 4 / N; K += 25. * r.kill / N; });
            printf("%dx %-9s against %-9s  %3.0f%%   from 30 km %3.0f%%  60 km %3.0f%%  90 km %3.0f%%  150 km %3.0f%%   %3.0f s, %3.0f%% end by a kill\n", n, H[a], H[b], (x[0] + x[1] + x[2] + x[3]) / 4, x[0], x[1], x[2], x[3], T, K);
        }
        return 0;
    }
    int n = mode == "team" ? 3 : 1; Rng rg; rg.s = seed; struct J { int a[3], b[3]; }; std::vector<J> js(N); std::vector<Res> res(N);
    for (auto& j : js) for (int k = 0; k < 3; k++) { j.a[k] = int(rg.uni() * 256) & 255; j.b[k] = int(rg.uni() * 256) & 255; }
    parallel(N, [&](int i) { std::vector<P> a, b; for (int k = 0; k < n; k++) a.push_back(D[js[i].a[k]]), b.push_back(D[js[i].b[k]]); res[i] = fight(a, b, seed % 100000 + i + 1); });
    double T = 0, K = 0; for (auto& r : res) T += r.T / N, K += 100. * r.kill / N;
    printf("%s, %d fights, mean %.0f s, %.0f%% end by a kill\n", mode.c_str(), N, T, K);
    std::vector<double> W(16, 0);                                             // logistic fit: what each choice adds, everything else equal
    for (int it = 0; it < 400; it++) {
        std::vector<double> G(16, 0);
        for (int i = 0; i < N; i++) { double f = 0, x[16] = {}; for (int k = 0; k < n; k++) for (int g = 0; g < 4; g++) x[g * 4 + (js[i].a[k] >> 2 * g & 3)]++, x[g * 4 + (js[i].b[k] >> 2 * g & 3)]--; for (int z = 0; z < 16; z++) f += x[z] * W[z]; double e = res[i].s - 1 / (1 + std::exp(-f)); for (int z = 0; z < 16; z++) G[z] += e * x[z]; }
        for (int z = 0; z < 16; z++) W[z] += 1.5 * G[z] / N;
        for (int g = 0; g < 4; g++) { double m = 0; for (int k = 0; k < 4; k++) m += W[g * 4 + k] / 4; for (int k = 0; k < 4; k++) W[g * 4 + k] -= m; }
    }
    for (int g = 0; g < 4; g++) { for (int k = 0; k < 4; k++) printf("  %-8s %3.0f%%", NM[g][k], 100 / (1 + std::exp(-W[g * 4 + k]))); puts(""); }
    if (n > 1) return 0;
    double X[4][4] = {}, Y[4][4] = {}; for (int i = 0; i < N; i++) { int u = js[i].a[0] & 3, z = js[i].b[0] & 3; X[u][z] += res[i].s; Y[u][z]++; X[z][u] += 1 - res[i].s; Y[z][u]++; }
    puts("  weapon against weapon (row wins)"); for (int u = 0; u < 4; u++) { printf("  %-8s", NM[0][u]); for (int z = 0; z < 4; z++) printf(" %4.0f", 100 * X[u][z] / std::max(1., Y[u][z])); puts(""); }
    std::vector<std::pair<double, int>> b; for (int i = 0; i < 256; i++) { double f = 0; for (int g = 0; g < 4; g++) f += W[g * 4 + (i >> 2 * g & 3)]; b.push_back({f, i}); } std::sort(b.begin(), b.end());
    for (int i : {255, 254, 0, 1}) { printf("  %.0f%%", 100 / (1 + std::exp(-b[i].first))); for (int g = 0; g < 4; g++) printf(" %s", NM[g][b[i].second >> 2 * g & 3]); } puts("");
}
