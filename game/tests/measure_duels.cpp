// How long duels of the same size last and how they end. Not a test: prints the distribution.   measure_duels DATADIR [SEEDS]
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <future>
#include <string>
#include "../sim/world.h"
struct Res { double t = 0; int end = 0, lame = 0, back = 0; };        // end: 0 nobody, 1 ours dead, 2 theirs
static Res duel(std::shared_ptr<const Design> A, std::shared_ptr<const Design> B, bool xo, int seed, double far) {
    World w(seed); double a = seed * 1.7; V3 p{std::cos(a) * far, std::sin(a) * far, far * .1 * std::sin(3 * a)}; int me = w.spawn("me", A, {}, norm(p), !xo), it = w.spawn("it", B, p, norm(p) * -1, true);
    Ship& s = *w.find(me); s.team = 2; w.find(it)->team = 1; if (xo) w.order(s, true), s.in.throttle = .3; else s.wanted = true;      // wanted: holds out as a captain's ship would
    Res r; for (; r.t < 1200; r.t += DT) {
        w.step();
#ifndef BEFORE
        for (auto& e : w.events) if (e.to == me) r.lame += e.type == Event::Lame, r.back += e.type == Event::Revived;
#endif
        if (!s.alive || !w.find(it)->alive) { r.end = s.alive ? 2 : 1; break; }
    }
    return r;
}
int main(int argc, char** argv) {
    std::string dir = argc > 1 ? argv[1] : "data"; int N = argc > 2 ? atoi(argv[2]) : 40;
    struct Case { const char *a, *b; double far; }; std::vector<double> all[2];
    for (Case c : {Case{"patrol", "patrol", 3e4}, {"destroyer", "destroyer", 4e4}, {"destroyer", "frigate", 4e4}, {"gunboat", "frigate", 4e4}, {"spine", "spine", 5e4}, {"greyhound", "armored", 5e4}, {"wolfhound", "reaver", 6e4}, {"mastiff", "hyena", 7e4}}) {
        auto A = Design::load(dir + "/" + c.a + ".ship"), B = Design::load(dir + "/" + c.b + ".ship");
        for (int xo = 0; xo < 2; xo++) {
            std::vector<Res> R(N); for (int i = 0; i < N; i += 8) { std::vector<std::future<Res>> f; for (int k = i; k < std::min(N, i + 8); k++) f.push_back(std::async(std::launch::async, duel, A, B, xo == 1, k + 1, c.far)); for (size_t k = 0; k < f.size(); k++) R[i + k] = f[k].get(); }
            std::vector<double> t; int e[3] = {}, l = 0, b = 0; for (auto& r : R) t.push_back(r.t), e[r.end]++, l += r.lame, b += r.back; std::sort(t.begin(), t.end()); all[xo].insert(all[xo].end(), t.begin(), t.end()); auto q = [&](double p) { return t[size_t(p * (N - 1))]; };
            printf("%-10s %-10s %-7s  10%% %4.0f  25%% %4.0f  median %4.0f  75%% %4.0f  90%% %4.0f s | won %2d lost %2d open %2d | crippled %d, came back %d\n", c.a, c.b, xo ? "officer" : "bot", q(.1), q(.25), q(.5), q(.75), q(.9), e[2], e[1], e[0], l, b); fflush(stdout);
        }
    }
    for (int k = 0; k < 2; k++) { auto& t = all[k]; std::sort(t.begin(), t.end()); auto q = [&](double p) { return t[size_t(p * (t.size() - 1))]; }; printf("all, %s: 10%% %.0f  25%% %.0f  median %.0f  75%% %.0f  90%% %.0f s\n", k ? "officer" : "bot", q(.1), q(.25), q(.5), q(.75), q(.9)); }
}
