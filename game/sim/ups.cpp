#include "ups.h"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <sstream>
#include <stdexcept>

Ups Ups::load(const std::string& path) {
    std::ifstream f(path); if (!f) throw std::runtime_error("cannot open " + path);
    Ups u; std::string line, op; int no = 0; auto bad = [&](const std::string& m) { throw std::runtime_error(path + " line " + std::to_string(no) + ": " + m); };
    while (std::getline(f, line)) {
        no++; std::istringstream s(line.substr(0, line.find('#'))); if (!(s >> op)) continue;
        if (op == "node") {
            Node n; std::string w; if (!(s >> n.key) || u.find(n.key) >= 0) bad("bad or double key");
            while (s >> w) {
                size_t g = std::string("KDES").find(w[0]);
                if (w == "root") n.root = true; else if (w == "relic") n.relic = true; else if (w == "needs") s >> n.needs;
                else if (g != std::string::npos && w.size() == 2 && w[1] >= '0' && w[1] < '4') n.slot = int(g), n.pick = w[1] - '0';
                else if (int p = std::atoi(w.c_str()); p > 0) n.price.push_back(p); else bad("what is " + w);
            }
            if (n.levels() < 1) bad("no price"); u.nodes.push_back(n);
        } else if (op == "link") {
            std::string a, b; s >> a; int i = u.find(a); if (i < 0) bad("no node " + a);
            while (s >> b) { int k = u.find(b); if (k < 0) bad("no node " + b); u.links.push_back({i, k}); }
        } else {
            std::string v; Spec t; if (u.nodes.empty() || !t.get(op)) bad("no such number: " + op);
            if (!(s >> v) || v.size() < 2 || std::string("*+=").find(v[0]) == std::string::npos) bad("say * + or =");
            u.nodes.back().sets.push_back({op, v[0], std::stod(v.substr(1))});
        }
    }
    return u;
}
int Ups::find(const std::string& key) const { for (size_t i = 0; i < nodes.size(); i++) if (nodes[i].key == key) return int(i); return -1; }
Ups::Kit Ups::fresh() const { Kit k; for (auto& n : nodes) k.lv.push_back(n.root), k.off.push_back(0); return k; }
bool Ups::beside(const Kit& k, int i) const { for (auto& [a, b] : links) if ((a == i && k.lv[b]) || (b == i && k.lv[a])) return true; return false; }
int Ups::cost(const Kit& k, int i, double by) const { return nodes[i].relic || k.lv[i] >= nodes[i].levels() || nodes[i].root ? -1 : by == 1 ? nodes[i].price[k.lv[i]] : std::max(20, int(std::lround(nodes[i].price[k.lv[i]] * by / 10)) * 10); }
bool Ups::suits(const Design& d, int i) const {
    const std::string& n = nodes[i].needs; const Spec& S = d.spec; if (n.empty()) return true; auto has = [&](Mod t) { for (auto& m : d.modules) if (m.type == t) return true; return false; };
    return n == "spinal" ? has(Mod::Spinal) : n == "torpedo" ? S.torp_dmg > 0 : n == "missiles" ? has(Mod::Launcher) && S.m_ammo > 0 : n == "pd" ? has(Mod::Pd) : n == "decoys" ? has(Mod::Decoy) : n == "locks" ? S.locks > 1 : n == "hold" ? S.hold > 10 : n == "ram" ? S.ram > 0 : n == "sneak" ? S.sneak < 1 : n == "ion" ? S.ion > 0 : n == "veil" ? S.veil > 0 : n == "spaced" ? S.spaced < 1 : n == "post" ? S.post > 1 : n == "slip" ? S.slip < 1 : n == "siege" ? S.siege > 1 : n == "lead" ? S.lead > 0 : n == "shade" ? S.shade < 1 : n == "jury" ? S.jury > 0 : n == "meek" ? S.meek > 0 : n == "dread" ? S.dread > 0 : n == "runup" ? S.runup > 0 : n == "snare" ? S.snare > 0 : n == "mend" ? S.mend > 0 : n == "bulk" ? S.bulk > 1 : n == "survey" ? S.survey > 1 : n == "salvage" ? S.salvage > 1 : false;
}
bool Ups::opens(const Kit& k, int slot, int pick) const { for (size_t i = 0; i < nodes.size(); i++) if (nodes[i].slot == slot && nodes[i].pick == pick) return k.lv[i] > 0; return false; }
std::shared_ptr<const Design> Ups::fit(const std::shared_ptr<const Design>& d, const Kit& k) const {
    std::shared_ptr<Design> r;
    for (size_t i = 0; i < nodes.size(); i++) if (k.lv[i] > 0 && !k.off[i]) for (auto& s : nodes[i].sets) {
        if (!r) r = std::make_shared<Design>(*d);
        double& x = *r->spec.get(s.what); x = s.op == '*' ? x * std::pow(s.by, k.lv[i]) : s.op == '+' ? x + s.by * k.lv[i] : s.by;
    }
    return r ? std::shared_ptr<const Design>(r) : d;
}
