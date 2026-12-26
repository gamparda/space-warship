// The campaign of a captain, tied to the voyage and to what is kept. This is a part of struct Server: main.cpp includes it inside the class.
// Rules are in sim/war.cpp, the battle itself in sim/battle.cpp, what an operation physically is in sim/task.cpp.

struct Duty { int act = -1, place = -1, op = -1; bool on = false; double wait = 0; int kind = -1; };            // what the captain has set out to do; on: it has begun; kind: the hull he came with

static const char* actName(int a) { static const char* N[] = {"op", "job", "skirmish", "fleet", "last", "guard"}; return a >= 0 && a < 6 ? N[a] : ""; }
static bool fleets(int act) { return act == War::Fleet || act == War::Last || act == War::Guard; }
static int squadsOf(int rank) { return rank >= 5 ? 4 : rank >= 3 ? 2 : rank >= 1 ? 1 : 0; }                      // how many the captain may order about
static int feeOf(int act, int no) { static const int M[] = {90, 0, 60, 170, 420, 150}; return act < 0 || act > 5 ? 0 : M[act] * (10 + 2 * no) / 10; }      // merit; the money goes by it
static int prepCost(int bit, int no) { return (bit == 1 ? 300 : bit == 2 ? 600 : 1000) * (2 + no) / 2; }

// Which hulls a power sends. Light ones first: a small battle has only those.
static std::vector<int> lineOf(int power, int n, int heavy, Rng& r) {
    static const std::vector<int> L[5] = {{2, 8, 0, 8, 2, 15, 0, 3, 2, 8}, {12, 14, 16, 12, 6, 16, 14, 12, 14, 16}, {10, 15, 18, 10, 3, 18, 15, 10, 3, 18}, {13, 11, 17, 13, 10, 17, 11, 14, 17, 13}, {2, 12, 10, 8, 18, 14, 16, 0, 17, 15}};
    static const int BIGONE[5][3] = {{19, 4, 25}, {24, 25, 24}, {29, 23, 29}, {26, 17, 26}, {19, 24, 25}};      // battlecruiser, carrier, flagship, siege ship, fast battleship, patched battleship
    const auto& A = L[std::clamp(power, 0, 4)]; std::vector<int> v; int at = int(r.uni() * 3);
    for (int i = 0; i < heavy && int(v.size()) < n; i++) v.push_back(BIGONE[std::clamp(power, 0, 4)][i % 3]);
    while (int(v.size()) < n) v.push_back(A[size_t(at++) % A.size()]);
    return v;
}
Battle::Plan planFor(const Player& p, int act, int place) {
    const War& W = p.war; Battle::Plan b; Rng r(W.seed * 31 + uint64_t(W.turn) * 977 + uint64_t(place)); for (int i = 0; i < 4; i++) r.next();
    const int no = std::max(0, W.no), last = act == War::Last, n = std::min(16, 7 + no * 3 / 2 + (last ? 3 : 0)), late = std::min(20 - n, 2 + no / 2 + last);
    b.seed = r.next(); b.rule = W.no; b.heavy = no >= 2 ? 1 + last : last; b.manner = {0, W.foe, W.side};
    b.line[1] = lineOf(W.foe, n, b.heavy, r); b.line[2] = lineOf(W.side, n - 1 - int(p.mates.size()), b.heavy, r); b.reserve[1] = lineOf(W.foe, late, 0, r); b.reserve[2] = lineOf(W.side, late, 0, r);
    if (W.prep & 4) for (int k : lineOf(W.side, 2, 0, r)) b.reserve[2].push_back(k);
    if (act == War::Guard) b.reserve[1].clear();                                 // a raid, not their whole fleet
    b.size = double(b.line[1].size() + b.line[2].size()) / 20; return b;
}

// ---------------------------------------------------------------- what the captain is told
void warTell(Player& p) {
    if (!p.career) return;
    const War& W = p.war; std::string b = fmt("{\"t\":\"war\",\"no\":%d,\"can\":%d,\"side\":%d,\"foe\":%d,\"turn\":%d,\"cap\":%d,\"end\":%d,\"prep\":%d,\"P\":[", W.no, warNext(p), W.side, W.foe, W.turn, W.cap, W.end, W.prep), odds = "[", may = "[";
    for (size_t i = 0; i < W.at.size(); i++) {
        const auto& a = W.at[i]; std::string nx; for (int k : a.next) nx += (nx.empty() ? "" : ",") + std::to_string(k);
        b += fmt("%s[%d,%d,%d,%d,%d,%d,[%s]]", i ? "," : "", a.sys, a.site, a.kind, a.owner, a.def, a.owner == 2 && !(W.prep & 1) && a.threat > 1 ? 0 : a.threat, nx.c_str());      // unscouted: only seen when they are at the door
        int m = 0; for (int k = 0; k < 6; k++) if (warCan(W, k, int(i))) m |= 1 << k;
        odds += fmt("%s%.2f", i ? "," : "", warOdds(W, int(i))); may += fmt("%s%d", i ? "," : "", m);
    }
    b += "],\"O\":["; for (size_t i = 0; i < W.ops.size(); i++) b += fmt("%s%d", i ? "," : "", W.ops[i]);
    b += "],\"odds\":" + odds + "],\"may\":" + may + fmt("],\"J\":[%d,%d,%d,%d],\"mode\":%d,\"sq\":%d,\"pc\":[%d,%d,%d],\"leg\":{\"end\":[", p.duty.place, p.duty.act, p.duty.op, int(p.duty.on), int(hostOf(p) != &p), squadsOf(rankOf(p.merit)), prepCost(1, std::max(0, W.no)), prepCost(2, std::max(0, W.no)), prepCost(4, std::max(0, W.no)));
    for (int i = 0; i < CAMPAIGNS; i++) b += fmt("%s%d", i ? "," : "", p.leg.end[i]);
    b += "],\"side\":["; for (int i = 0; i < CAMPAIGNS; i++) b += fmt("%s%d", i ? "," : "", p.leg.side[i]);
    p.c.text(b + fmt("],\"losses\":%d,\"debt\":%d,\"own\":%d}}", p.leg.losses, p.leg.debt, int(p.leg.own)));
}
int warNext(const Player& p) const {                                             // the campaign that can be taken on now, or -1
    if (p.war.no >= 0 && p.war.end == War::Open) return -1;
    static const int RANK[CAMPAIGNS] = {1, 1, 2, 3, 4, 4}; for (int i = 0; i < CAMPAIGNS; i++) if (p.leg.end[i] == War::Open) return rankOf(p.merit) >= RANK[i] ? i : -1;
    return -1;
}
Player* hostOf(Player& p) { if (!p.v) return &p; for (auto& q : ps) if (q->v == p.v && q->duty.on) return q.get(); return &p; }      // whose war is fought here

// ---------------------------------------------------------------- setting out, and what comes of it
bool warOrder(Player& p, Ship& s, const std::string& op, std::istringstream& in) {
    if (op != "war" && op != "sq" && op != "hop") return false;
    Voyage& v = *p.v; auto no = [&](const char* w) { p.c.text(std::string("{\"t\":\"no\",\"k\":\"") + op + "\",\"w\":\"" + w + "\"}"); return true; };
    if (op == "hop") { hop(p, s); return true; }
    if (op == "sq") {
        if (!v.battle) return true;
        Battle& B = *v.battle; std::string w; in >> w; int i = 0, q = -1;
        if (w == "staff") { if (in >> i && hostOf(p) == &p) B.staff[2] = i != 0; return true; }
        if (w == "ans") { if (in >> i && hostOf(p) == &p) B.answer(i); return true; }
        if (w == "free") { if (in >> q) B.release(q); return true; }
        int what = -1; try { what = std::stoi(w); } catch (...) { return true; }
        if (what < 0 || what > Squad::Close || !(in >> q)) return true;
        const Squad* S = nullptr; int held = 0; for (auto& a : B.squads) { if (a.id == q && a.team == 2) S = &a; held += a.team == 2 && a.hand; }
        if (!S) return true;
        if (!S->hand && held >= squadsOf(rankOf(p.merit))) return no("squads");   // the others are not his to order about yet
        int prey = -1; V3 at; if (in >> prey && !(in >> at.x >> at.y >> at.z)) at = {};
        if (!finite(at) || len(at) > 1e7) return true;
        B.order(q, what, prey, at); return true;
    }
    if (!p.career) return no("career");
    std::string w; in >> w; int a = -1, b = -1, c = -1; War& W = p.war;
    if (w == "look") { warTell(p); return true; }
    if (w == "open") {
        if (!(in >> a >> b) || a != warNext(p) || b < 0 || b > POWERS) return no("later");
        if (v.harbour() < 0 || v.foes()) return no("nowhere");
        W = warOpen(*galaxy, a, b, p.leg, w_seed()); if (W.no < 0) return no("side"); p.duty = {}; warTell(p); keep(p); return true;
    }
    if (W.no < 0 || W.end != War::Open) return no("nowar");
    if (w == "prep") {
        if (!(in >> a) || (a != 1 && a != 2 && a != 4) || (W.prep & a)) return true;
        int cost = prepCost(a, W.no); if (p.cr < cost) return no("poor");
        p.cr -= cost; W.prep |= a; yard(p); warTell(p); keep(p); return true;
    }
    if (w == "drop") { if (!p.duty.on) p.duty = {}, warTell(p), keep(p); return true; }
    if (w == "pact") { if (in >> a >> b) { warPact(W, a, b != 0); warTell(p); keep(p); } return true; }
    if (w == "staff") {
        if (!(in >> b) || p.duty.on) return true;
        for (a = War::Fleet; a <= War::Guard && !warCan(W, a, b); a++) {}
        if (a > War::Guard) return no("cannot");
        settle(p, a, b, -1, v.w.rng.uni() < warOdds(W, b), true); return true;
    }
    if (w == "go") {
        if (!(in >> a >> b)) return true;
        in >> c; if (p.duty.on) return no("busy");
        if (!warCan(W, a, b) || a == War::Job) return no("cannot");
        if (a == War::Op && (c < 0 || c > 15 || std::find(W.ops.begin(), W.ops.end(), c) != W.ops.end())) return no("cannot");
        p.duty = {a, b, c}; p.dest = Dest{'n', W.at[b].site}; if (v.sys == W.at[b].sys && v.mode == Voyage::Free) v.head(p.dest);
        warTell(p); keep(p); return true;
    }
    return true;
}
uint64_t w_seed() { return w.rng.next() >> 1; }

void warStep(Player& p) {                                                        // every step
    Duty& d = p.duty; if (d.act < 0 || !p.v) return;
    Voyage& v = *p.v; Ship* s = v.w.find(p.ship); if (!s) return;
    if (p.war.no < 0 || p.war.end != War::Open || d.place < 0 || d.place >= int(p.war.at.size())) { d = {}; return; }
    const auto& at = p.war.at[d.place];
    if (!d.on) {
        bool there = v.mode == Voyage::Free && v.sys == at.sys && v.harbour() == at.site && s->alive && !s->dk && !v.battle && !v.task && !v.foes();
        d.wait = there ? d.wait + DT : 0; if (d.wait < 6) return;                // a moment to look about
        d.on = true; d.kind = kindOf(p.cls); start(p, *s); warTell(p); return;
    }
    if (v.battle && v.battle->over) { bool won = v.battle->over == 2; v.battle.reset(); settle(p, d.act, d.place, d.op, won, false); }
    else if (v.task && v.task->over) { bool won = v.task->over == 2; v.task.reset(); settle(p, d.act, d.place, d.op, won, false); }
    else if (!v.battle && !v.task) d.on = false, d.wait = 0;                     // came back from a kept game: it begins again
}
void start(Player& p, Ship& s) {
    Voyage& v = *p.v; const Duty& d = p.duty; for (auto& q : ps) if (q->v == &v) q->c.text(fmt("{\"t\":\"n\",\"k\":\"war%s\",\"v\":%d}", actName(d.act), d.op));
    if (fleets(d.act)) {
        v.battle = std::make_unique<Battle>();
        v.battle->open(v.w, planFor(p, d.act, d.place), s.pos + s.bow() * 4.5e4, v.spawn);
    } else v.task = taskFor(p.war, d.act, d.op, v, p.ship);
}
// One turn of the war is over: the ground, the pay, the ships that did not come back.
void settle(Player& p, int act, int place, int op, bool won, bool staff) {
    War& W = p.war; const int turn = W.turn, no = W.no; std::string lost; Voyage& v = *p.v; Ship* s = v.w.find(p.ship);
    if (staff && !won) for (auto& [k, o] : p.own) if (k != kindOf(p.cls) && p.with(k) && !o.down && v.w.rng.uni() < .5) { o.down = true; lost += fmt("%s%d", lost.empty() ? "" : ",", k); }
    if (!staff && s && !s->alive) { int k = kindOf(p.cls); lost += fmt("%s%d", lost.empty() ? "" : ",", k); if (!won) p.wreck = {k, W.at[place].sys, W.at[place].site}; }
    dropMates(p); std::erase_if(p.mates, [&](auto& m) { auto it = p.own.find(m.kind); return it == p.own.end() || it->second.down; });
    warDone(W, act, place, won, op); W.prep = 0; int fee = won ? feeOf(act, no) : feeOf(act, no) / 5; if (staff) fee /= 2;
    int was = rankOf(p.merit); p.merit += fee; earn(p, fee * FEE); if (rankOf(p.merit) > was) p.c.text(fmt("{\"t\":\"n\",\"k\":\"rank\",\"v\":%d}", rankOf(p.merit)));
    for (auto& q : ps) if (q.get() != &p && q->v == p.v && q->career && !staff) { int most = 0; for (int i = 0; i < CAMPAIGNS; i++) if (q->leg.end[i] != War::Open || q->war.no == i) most = i; int f = std::min(fee, feeOf(act, most)); q->merit += f; earn(*q, f * FEE); duties(*q); }      // friends are paid by how far they have come themselves
    if (Ship* m = v.w.find(p.ship); m && m->alive) callMates(p);
    p.duty = {}; p.c.text(fmt("{\"t\":\"warres\",\"act\":%d,\"place\":%d,\"op\":%d,\"won\":%d,\"staff\":%d,\"def\":%d,\"owner\":%d,\"pay\":%d,\"merit\":%d,\"turn\":%d,\"lostships\":[%s],\"wreck\":%d,\"price\":[%d,%d]}", act, place, op, int(won), int(staff), W.at[place].def, W.at[place].owner, fee * FEE, fee, turn, lost.c_str(), p.wreck.kind, p.wreck.kind >= 0 ? salvage(p.wreck.kind) : 0, p.wreck.kind >= 0 ? giveUp(p.wreck.kind) : 0));
    if (W.end != War::Open) warClose(W, p.leg);
    warTell(p); duties(p); yard(p); keep(p);
}
static int salvage(int k) { return std::clamp(HULLS[k].price / 10, 100, 4000); }
static int giveUp(int k) { return std::clamp(HULLS[k].price * 3 / 10, 200, 12000); }

// The captain's ship is gone but one of his own is still out there: he goes on from its bridge.
bool hop(Player& p, Ship& s) {
    if (s.alive || !p.v || !p.v->battle) return false;
    for (size_t i = 0; i < p.mates.size(); i++) {
        Ship* m = p.v->w.find(p.mates[i].ship); auto it = p.own.find(p.mates[i].kind); if (!m || !m->alive || it == p.own.end()) continue;
        Voyage& v = *p.v; const int old = p.ship, was = kindOf(p.cls); p.own[was] = {p.cls, p.kit}; p.own[was].down = true;
        std::replace(v.crew.begin(), v.crew.end(), old, m->id); std::replace(v.party.begin(), v.party.end(), old, m->id); if (v.lead == old) v.lead = m->id;
        p.ship = m->id; p.cls = m->cls; p.kit = it->second.kit; m->bot = false; m->chief = -1; m->squad = -1; m->name = p.name; m->in.weaponsFree = m->in.radar = true; p.mates.erase(p.mates.begin() + i);
        for (auto& q : p.mates) if (Ship* o = v.w.find(q.ship)) o->chief = p.ship;
        p.sent.clear(); p.last.clear(); p.alias = -1; if (p.knows.insert(p.cls).second) p.c.text(designMsg[p.cls]); p.c.text(fmt("{\"t\":\"hello\",\"i\":%d}", m->alias)); yard(p); keep(p); return true;
    }
    return false;
}
// Ordinary work helps too: a finished job wears down the place of theirs that we are nearest to taking.
void warJob(Player& p, const Mission& m) {
    War& W = p.war; if (W.no < 0 || W.end != War::Open || p.duty.on) return;
    int best = -1; for (size_t i = 0; i < W.at.size(); i++) if (warCan(W, War::Job, int(i)) && (best < 0 || W.at[i].sys == m.sys || (W.at[best].sys != m.sys && W.at[i].def < W.at[best].def))) best = int(i);
    if (best >= 0) { warDone(W, War::Job, best, true); if (W.end != War::Open) warClose(W, p.leg); warTell(p); }
}

// ---------------------------------------------------------------- the battle as the captain's map shows it
std::string battleLine(const Player& p, const Voyage& v, const Ship& me) {
    if (!v.battle) return v.task ? v.task->line() : "";
    const Battle& B = *v.battle; World& W = const_cast<World&>(v.w);
    std::string b = fmt(",\"bt2\":{\"mo\":[%.3f,%.3f],\"t\":%.0f,\"ov\":%d,\"st\":%d,\"ask\":[%d,%.0f],\"Q\":[", B.morale[2], B.morale[1], B.t, B.over, int(B.staff[2]), B.ask.kind, B.ask.t), l; bool f = true;
    auto known = [&](const Ship& o) { if (o.team == 2) return true; for (auto& q : v.w.ships) if (q->team == 2 && q->alive) if (auto t = q->tracks.find(o.id); t != q->tracks.end() && t->second.level >= 2) return true; return false; };      // the fleet tells each other what it sees
    for (auto& q : B.squads) {
        V3 c; int n = 0, seen = 0; for (int id : q.ships) if (Ship* o = W.find(id); o && o->alive) { n++; if (known(*o)) c += o->pos, seen++; }
        if (!seen) continue;
        c = c * (1. / seen); const bool own = q.team == 2; b += fmt("%s[%d,%d,\"%s\",%d,%d,%.0f,%.0f,%.0f,%d,%d,%d]", f ? "" : ",", q.id, q.team, q.name.c_str(), own ? q.order : -1, own ? q.prey : -1, c.x, c.y, c.z, own ? n : seen, own ? q.was : 0, int(q.hand)); f = false;
    }
    f = true; for (auto& o : v.w.ships) if (o->alive && o->real() && (o->team == 1 || o->team == 2) && known(*o)) { l += fmt("%s[%d,%d,%.0f,%.0f,%.0f,%.2f,%d]", f ? "" : ",", o->alias, o->squad, o->pos.x, o->pos.y, o->pos.z, o->hull.left(), int(o->id == me.id ? 3 : o->id == B.flag[o->team] ? o->team + 3 : o->team)); f = false; }
    (void)p; return b + "],\"S\":[" + l + "]}";
}

// ---------------------------------------------------------------- kept
std::string warLines(const Player& p) const {
    std::string b; if (p.war.no >= 0) b += "\nwar " + warSave(p.war); b += "\nlegacy " + legacySave(p.leg); if (p.duty.act >= 0 && !fleets(p.duty.act)) b += fmt("\nduty %d %d %d", p.duty.act, p.duty.place, p.duty.op); if (p.wreck.kind >= 0) b += fmt("\nwreck %d %d %d", p.wreck.kind, p.wreck.sys, p.wreck.site); return b;
}
bool warRead(Player& q, const std::string& k, std::istringstream& is) const {
    std::string l; if (k != "war" && k != "legacy" && k != "duty" && k != "wreck") return false;
    std::getline(is, l); is.clear(); std::istringstream in(l);
    if (k == "war") { War W; if (warLoad(*galaxy, l, W)) q.war = W; }
    else if (k == "legacy") { Legacy L; if (legacyLoad(l, L)) q.leg = L; }
    else if (k == "duty") { Duty d; if (in >> d.act >> d.place >> d.op && d.act >= 0 && d.act < 6) q.duty = d; }
    else { Wreck w; if (in >> w.kind >> w.sys >> w.site && w.kind >= 0 && w.kind < KINDS) q.wreck = w; }
    return true;
}
