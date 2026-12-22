#include "galaxy.h"
#include <fstream>
#include <stdexcept>

Galaxy Galaxy::load(const std::string& path) {
    std::ifstream in(path, std::ios::binary); if (!in) throw std::runtime_error("cannot open " + path);
    Galaxy g; std::string line; int no = 0;
    while (std::getline(in, line)) {
        no++; if (!line.empty() && line.back() == '\r') line.pop_back();
        std::vector<std::string> f; size_t a = 0; for (size_t b; (b = line.find('|', a)) != std::string::npos; a = b + 1) f.push_back(line.substr(a, b - a)); f.push_back(line.substr(a));
        auto d = [&](size_t i) { if (i >= f.size()) throw std::runtime_error(path + ": line " + std::to_string(no) + " is too short"); return std::stod(f[i]); };
        auto v = [&](size_t i) { return V3{d(i), d(i + 1), d(i + 2)}; };
        if (f[0] == "S") { g.sys.push_back({int(d(1)), f[2], v(3), int(d(6)), {}, {}, {}}); if (g.sys.back().id != int(g.sys.size()) - 1) throw std::runtime_error(path + ": systems out of order"); continue; }
        if (g.sys.empty()) continue;
        StarSystem& s = g.sys.back();
        if (f[0] == "T") s.stars.push_back({f[1], d(2), d(3), d(4), d(5), v(6)});
        else if (f[0] == "P") { Body b{f[1], int(d(2)), int(d(3)), v(4), d(7), d(8), int(d(9)), int(d(10)), int(d(11)), v(12), d(20), 0}; b.air = d(21) * 1e5 * std::clamp(b.r / 6.4e6, .4, 3.); s.bodies.push_back(b); }
        else if (f[0] == "N") s.sites.push_back({int(d(1)), f[2], v(3), int(d(6))});
    }
    if (g.sys.empty()) throw std::runtime_error(path + " is empty");
    return g;
}
