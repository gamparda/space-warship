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
        if (f[0] == "D") { s.cat = int(d(1)); s.seed = int(d(3)); s.arrive = d(10); s.axis = norm(V3{std::sin(s.seed * 1.) * .6, std::cos(s.seed * 1.7) * .6, 1}); }
        else if (f[0] == "T") { Star t{f[1], d(2), d(3), d(4), d(5), v(6)}; t.stop = t.cls == "BH" ? 14 : t.dense() ? 25 : 6; s.stars.push_back(t); s.edge = std::max(s.edge, t.r * 400); }
        else if (f[0] == "P") { Body b{f[1], int(d(2)), int(d(3)), v(4), d(7), d(8), int(d(9)), int(d(10)), int(d(11)), v(12), d(20), 0}; b.air = d(21) * 1e5 * std::clamp(b.r / 6.4e6, .4, 3.); s.bodies.push_back(b); }
        else if (f[0] == "N") { s.sites.push_back({int(d(1)), f[2], v(3), int(d(6))}); s.edge = std::max(s.edge, len(v(3)) * 1.5); }
    }
    for (auto& s : g.sys) if (s.cat) for (auto& t : s.stars) for (auto& o : s.stars) if (&o != &t && !t.dense()) t.stop = std::min(t.stop, std::max(1.3, .45 * len(o.pos - t.pos) / t.r));      // a star in a close pair must leave room to reach the other
    if (g.sys.empty()) throw std::runtime_error(path + " is empty");
    return g;
}
