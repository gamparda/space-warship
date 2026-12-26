// Fleets of 10 to 40 ships: what a second of battle costs the server and how long ships and battles last.   test_battle DATADIR [N ...]
#include "../sim/world.h"
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>
int main(int c, char** v) {
    std::string dir = c > 1 ? v[1] : "data"; std::vector<int> N; for (int i = 2; i < c; i++) N.push_back(atoi(v[i])); if (N.empty()) N = {2, 10, 20, 30, 40};
    const char* LINE[] = {"destroyer", "frigate", "gunboat", "missile", "interceptor", "armored", "greyhound", "ram", "jammer", "patrol"};
    std::vector<std::shared_ptr<const Design>> D; for (auto n : LINE) D.push_back(Design::load(dir + "/" + n + ".ship"));
    for (int n : N) {
        World w(7 + n); for (int i = 0; i < n; i++) { int t = i % 2, k = i / 2; double x = t ? 4e4 : -4e4; int id = w.spawn("s", D[k % 10], {x, (k % 5 - 2) * 4e3, (k / 5 - 1) * 4e3}, {t ? -1. : 1., 0, 0}, true); w.find(id)->team = t + 1; }
        std::vector<double> cost, dead; int left[3] = {}; double T = 0; std::vector<double> first(n + 1, -1);
        while (T < 1500) {
            auto a = std::chrono::steady_clock::now(); w.step(); cost.push_back(std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - a).count()); T = w.tick / 60.;
            for (auto& e : w.events) if (e.type == Event::Killed) dead.push_back(T); w.events.clear();
            left[1] = left[2] = 0; for (auto& s : w.ships) if (s->alive && s->real() && s->team > 0) left[s->team]++; if (!left[1] || !left[2]) break;
        }
        std::sort(cost.begin(), cost.end()); auto q = [&](double p) { return cost[size_t(p * (cost.size() - 1))]; }; std::sort(dead.begin(), dead.end());
        printf("%2d ships: %6.0f s, left %d:%d, step ms median %.3f  99%% %.3f  worst %.2f (of 16.7)", n, T, left[1], left[2], q(.5), q(.99), cost.back());
        if (!dead.empty()) printf(", dead %zu: first %.0f, half %.0f, last %.0f s", dead.size(), dead[0], dead[dead.size() / 2], dead.back()); puts(""); fflush(stdout);
    }
}
