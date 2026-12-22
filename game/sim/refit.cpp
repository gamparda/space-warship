#include "refit.h"
#include <algorithm>
#include <fstream>
#include <sstream>
#include <stdexcept>

Refit Refit::load(const std::string& shipPath, const std::string& refitPath) {
    Refit r; std::ifstream s(shipPath), f(refitPath);
    if (!s || !f) throw std::runtime_error("cannot open " + (s ? refitPath : shipPath));
    std::stringstream t; t << s.rdbuf(); r.base = t.str();
    std::string line, *to = nullptr;
    while (std::getline(f, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.empty() || line[0] == '#') continue;
        if (line[0] == '@') {
            size_t g = line.size() > 1 ? std::string("KDES").find(line[1]) : std::string::npos;
            if (line.rfind("@*", 0) == 0) to = &r.common;
            else if (g != std::string::npos && line.size() > 2 && line[2] >= '0' && line[2] < '4') to = &r.option[g][line[2] - '0'];
            else throw std::runtime_error("bad refit heading " + line);
        } else if (to) *to += line + "\n";
    }
    return r;
}

std::shared_ptr<const Design> Refit::make(int code) const {
    auto o = choices(code); std::string under, over, out, line; std::vector<std::string> drop;
    for (int g = -1; g < 4; g++) {
        std::istringstream f(g < 0 ? common : option[g][o[g]]);
        while (std::getline(f, line)) {
            if (line[0] == '-') drop.push_back(line.substr(1));
            else if (line[0] == '^') under += line.substr(1) + "\n";
            else over += line + "\n";
        }
    }
    std::istringstream f(base);
    while (std::getline(f, line)) {
        std::istringstream w(line); std::string op, type, name; w >> op >> type >> name;
        bool gone = false; for (auto& d : drop) gone |= (op == "box" || op == "shell") && name == d;
        if (gone) continue;
        out += line + "\n";
        if (op == "size") out += under;
    }
    return Design::parse(out + over + "name SPINE-" + char('0' + o[0]) + char('0' + o[1]) + char('0' + o[2]) + char('0' + o[3]) + "\n");
}

// ------------------------------------------------------------------ the 8 km ship
static const int PAIR[6][2] = {{0, 1}, {0, 2}, {0, 3}, {1, 2}, {1, 3}, {2, 3}};
int BigRefit::code(const Opt& o) {
    int c = 0;
    for (int g = 3; g >= 0; g--) { int a = std::min(o[2 * g], o[2 * g + 1]), b = std::max(o[2 * g], o[2 * g + 1]), p = -1; for (int k = 0; k < 6; k++) if (PAIR[k][0] == a && PAIR[k][1] == b) p = k; if (p < 0) return -1; c = c * 6 + p; }
    return c;
}
BigRefit::Opt BigRefit::choices(int c) { Opt o; for (int g = 0; g < 4; g++, c /= 6) o[2 * g] = PAIR[c % 6][0], o[2 * g + 1] = PAIR[c % 6][1]; return o; }

BigRefit BigRefit::load(const std::string& shipPath, const std::string& refitPath) {
    BigRefit r; std::ifstream s(shipPath), f(refitPath);
    if (!s || !f) throw std::runtime_error("cannot open " + (s ? refitPath : shipPath));
    std::stringstream t; t << s.rdbuf(); r.base = t.str(); std::string line;
    while (std::getline(f, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.empty() || line[0] == '#') continue;
        if (line[0] != '@') { if (r.rules.empty()) throw std::runtime_error("line before the first refit heading"); r.rules.back().lines += line + "\n"; continue; }
        Rule u{true, {}, {}}; size_t i = 1; if (line[i] == '!') { u.chosen = false; i++; }
        if (line[i] != '*') for (; i + 1 < line.size() && line[i] != ' '; i += 2) {
            size_t g = std::string("KDES").find(line[i]); if (g == std::string::npos || line[i + 1] < '0' || line[i + 1] > '3') throw std::runtime_error("bad refit heading " + line);
            u.of.push_back({int(g), line[i + 1] - '0'});
        }
        r.rules.push_back(u);
    }
    return r;
}

static bool like(const std::string& pat, const std::string& name) {               // one * anywhere
    size_t s = pat.find('*'); if (s == std::string::npos) return pat == name;
    std::string a = pat.substr(0, s), b = pat.substr(s + 1);
    return name.size() >= a.size() + b.size() && name.compare(0, a.size(), a) == 0 && name.compare(name.size() - b.size(), b.size(), b) == 0;
}
std::shared_ptr<const Design> BigRefit::make(int code) const {
    auto o = choices(code); auto has = [&](const std::array<int, 2>& q) { return o[2 * q[0]] == q[1] || o[2 * q[0] + 1] == q[1]; };
    std::string under, over, out, line; std::vector<std::string> drop; std::vector<std::array<std::string, 3>> turn; double plate = 1;
    for (auto& u : rules) {
        bool any = u.of.empty(); for (auto& q : u.of) any |= has(q);
        if (any != u.chosen) continue;
        std::istringstream f(u.lines);
        while (std::getline(f, line)) {
            std::istringstream w(line.substr(1)); std::string a, b, c;
            if (line[0] == '-') { w >> a; drop.push_back(a); }
            else if (line[0] == '=') { w >> a >> b >> c; turn.push_back({a, b, c}); }
            else if (line[0] == '*') { w >> a >> plate; }
            else if (line[0] == '^') under += line.substr(1) + "\n";
            else over += line + "\n";
        }
    }
    std::istringstream f(base);
    while (std::getline(f, line)) {
        std::istringstream w(line); std::string op, type, name; w >> op;
        if (op == "mount") w >> name; else if (op == "box" || op == "shell") w >> type >> name;
        if (!name.empty() && name != "-") {
            bool gone = false; for (auto& d : drop) gone |= like(d, name);
            for (auto& t : turn) if (!gone && like(t[0], name)) {
                if (op != "mount") { int b[6]; for (int& x : b) w >> x; out += "box " + t[1] + " -"; for (int x : b) out += " " + std::to_string(x); out += " " + t[2] + "\n"; }
                gone = true;
            }
            if (gone) continue;
        } else if (type == "armor" && plate != 1) {
            int b[6]; double a; for (int& x : b) w >> x; w >> a; out += "box armor -"; for (int x : b) out += " " + std::to_string(x); out += " " + std::to_string(a * plate) + "\n"; continue;
        }
        out += line + "\n";
        if (op == "size") out += under;
    }
    std::string name = "name TITAN-"; for (int x : o) name += char('0' + x);
    auto d = std::make_shared<Design>(*Design::parse(out + over + name + "\n")); d->prune(); d->wire();
    return d;
}
