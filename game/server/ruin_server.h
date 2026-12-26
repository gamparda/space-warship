// The explorer's log and the six ruins, tied to a captain and to what is kept. This is a part of struct Server: main.cpp includes it inside the class.
// What counts as seen and where the ruins lie is in sim/almanac.cpp; the words are in godot/almanac_text.gd and godot/ruin.gd.
//   client -> server   alm      enter (within reach of a ruin)      find K   0..4      exit
//   server -> client   {"t":"alm",...}      {"t":"ruin","k":"in"|"find"|"done","i":RUIN,"v":K,"m":FOUND}      {"t":"ruin","k":"signal","v":FINISHED}
// FOUND: a bit for each of the five. In the snapshot nav.rn = [RUIN, FOUND] while one is within reach.

static constexpr int RUIN_FINDS = 5, RUIN_ALL = (1 << RUIN_FINDS) - 1, RUIN_CR = 250, RUIN_END = 2000, RUIN_MERIT = 30, RUIN_OPEN = 4;      // OPEN: after so many somebody calls
static constexpr int RUIN_ENTRY[RUINS] = {73, 71, 82, 97, 90, 89};               // the card of the log that belongs to the place
mutable std::array<int, RUINS> ruinSys, ruinSiteNo; mutable bool ruinKnown = false;

int ruinAt(const Voyage& v, const Ship& s) const {                                     // the ruin this ship could send a boat to just now, or -1
    if (!ruinKnown) { for (int i = 0; i < RUINS; i++) ruinSys[i] = ruinSystem(*galaxy, i), ruinSiteNo[i] = ruinSite(*galaxy, i); ruinKnown = true; }
    for (int i = 0; i < RUINS; i++) if (ruinSys[i] == v.sys && ruinSiteNo[i] >= 0)
        if (v.mode == Voyage::Free && s.alive && len(galaxy->sys[v.sys].sites[ruinSiteNo[i]].pos - (v.origin + s.pos)) < Voyage::WORK && !v.foes()) return i;
    return -1;
}
std::string ruinNav(const Player& p, const Voyage& v, const Ship& s) const { int i = ruinAt(v, s); return i < 0 ? "" : fmt(",\"rn\":[%d,%d]", i, p.ruins[i]); }
static int ruinsDone(const Player& p) { int n = 0; for (int m : p.ruins) n += m == RUIN_ALL; return n; }

void almTell(Player& p, const std::vector<int>& fresh = {}) { p.c.text(p.alm.json(fresh)); }
void almGain(Player& p, const std::vector<int>& fresh) {                         // new cards: paid at once, a full shelf too
    if (fresh.empty()) return;
    auto g = almanacGain(p.alm, fresh); earn(p, g.cr); for (auto* r : g.relics) relic(p, r);
    almTell(p, fresh); yard(p); keep(p);
}
bool ruinOp(Player& p, Ship& s, const std::string& op, std::istringstream& in) { // true: this was for us
    Voyage& v = *p.v; auto tell = [&](const char* k, int i, int n) { p.c.text(fmt("{\"t\":\"ruin\",\"k\":\"%s\",\"i\":%d,\"v\":%d,\"m\":%d}", k, i, n, i >= 0 ? p.ruins[i] : 0)); };
    if (op == "alm") { almTell(p); return true; }
    if (op == "enter" || op == "work") { int i = ruinAt(v, s), h = v.hulk(p.ship); if (i < 0 || (h >= 0 && (op == "work" || (p.ruins[i] == RUIN_ALL && v.finds(h) > 0)))) return false; p.aboard = -1; p.ruin = i; p.ruinT = -99; tell("in", i, 0); return true; }
    if (op == "exit") { p.ruin = -1; return false; }
    if (op != "find") return false;
    int k = -1; auto no = [&] { p.c.text("{\"t\":\"no\",\"k\":\"find\",\"w\":\"empty\"}"); return true; };
    if (!(in >> k) || k < 0 || k >= RUIN_FINDS || p.ruin < 0 || p.ruin != ruinAt(v, s)) return no();
    int i = p.ruin; if (p.ruins[i] >> k & 1 || v.age - p.ruinT < 1.5) return no();
    p.ruinT = v.age; p.ruins[i] |= 1 << k; earn(p, RUIN_CR); tell("find", i, k);
    if (p.ruins[i] == RUIN_ALL) {
        earn(p, RUIN_END); p.merit += RUIN_MERIT; duties(p); tell("done", i, ruinsDone(p));
        if (int e = RUIN_ENTRY[i]; !p.alm.has(e)) p.alm.at[e] = {v.sys, -1}, almGain(p, {e});
        if (ruinsDone(p) == RUIN_OPEN) tell("signal", -1, RUIN_OPEN);
    }
    yard(p); keep(p); return true;
}
void almStep(Player& p) {                                                        // every step; the log itself looks once a second
    Voyage& v = *p.v; Ship* s = v.w.find(p.ship); if (!s) return;
    if (p.ruin >= 0 && p.ruin != ruinAt(v, *s)) p.ruin = -1, p.c.text("{\"t\":\"n\",\"k\":\"thrown\",\"v\":0}");
    std::vector<int> fresh;
    if (v.mode == Voyage::Jump) p.foldFrom = p.foldFrom < 0 ? v.sys : p.foldFrom, p.foldHard = v.level;      // v.sys changes at the far end
    else if (p.foldFrom >= 0) { if (s->alive && v.sys != p.foldFrom) almanacFold(*galaxy, p.alm, p.foldFrom, v.sys, p.foldHard, &fresh); p.foldFrom = -1; }
    if ((p.almT += DT) >= 1) {
        bool free = v.mode == Voyage::Free && s->alive; Gaze g = p.watch.step(*galaxy, v.sys, v.origin + s->pos, p.almT, free, free && v.moored(p.ship) ? v.harbour() : -1); p.almT = 0;
        if (free) almanacSee(*galaxy, p.alm, g, &fresh);
    }
    almGain(p, fresh);
}
std::string almLines(const Player& p) const { std::string b = "\nalm " + p.alm.save() + "\nruins"; for (int m : p.ruins) b += " " + std::to_string(m); return b; }
bool almRead(Player& q, const std::string& k, std::istringstream& is) const {
    if (k == "alm") { std::string l; is >> l; q.alm.load(*galaxy, l); }
    else if (k == "ruins") { for (int& m : q.ruins) { int x = 0; if (!(is >> x)) break; m = x >= 0 && x <= RUIN_ALL ? x : 0; } is.clear(); }
    else return false;
    return true;
}
