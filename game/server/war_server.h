// The campaign of a captain, tied to the voyage and to what is kept. This is a part of struct Server: main.cpp includes it inside the class.
// Rules are in sim/war.cpp, the battle itself in sim/battle.cpp, what an operation physically is in sim/task.cpp.

using Duty = Player::Duty;
using Wreck = Player::Wreck;
static constexpr int CLAIM = 99;                                                 // as `op` of a skirmish: a ship of ours that lies out there is fetched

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
    b.seed = r.next(); b.rule = W.no; if (const char* t = getenv("SHIP_RULE")) b.rule = std::clamp(atoi(t), 0, 5); b.heavy = no >= 2 ? 1 + last : last; b.manner = {0, W.foe, W.side};
    b.line[1] = lineOf(W.foe, n, b.heavy, r); b.line[2] = lineOf(W.side, n - 1 - int(p.mates.size()), b.heavy, r); b.reserve[1] = lineOf(W.foe, late, 0, r); b.reserve[2] = lineOf(W.side, late, 0, r);
    if (W.aid > 0) for (int k : lineOf(2 + int(r.uni() * 2), 4, 0, r)) b.reserve[2].push_back(k);      // a squadron somebody lent us
    if (W.prep & 4) for (int k : lineOf(W.side, 2, 0, r)) b.reserve[2].push_back(k);
    if (act == War::Guard) b.reserve[1].clear();                                 // a raid, not their whole fleet
    b.size = double(b.line[1].size() + b.line[2].size()) / 20; return b;
}

// ---------------------------------------------------------------- what the captain is told
void warTell(Player& p) {
    if (!p.career) return;
    const War& W = p.war; std::string b = fmt("{\"t\":\"war\",\"no\":%d,\"want\":%d,\"can\":%d,\"side\":%d,\"foe\":%d,\"turn\":%d,\"cap\":%d,\"end\":%d,\"prep\":%d,\"P\":[", W.no, warRank(p), warNext(p), W.side, W.foe, W.turn, W.cap, W.end, W.prep), odds = "[", may = "[";
    for (size_t i = 0; i < W.at.size(); i++) {
        const auto& a = W.at[i]; std::string nx; for (int k : a.next) nx += (nx.empty() ? "" : ",") + std::to_string(k);
        b += fmt("%s[%d,%d,%d,%d,%d,%d,[%s]]", i ? "," : "", a.sys, a.site, a.kind, a.owner, a.def, a.owner == 2 && !warSees(W) && a.threat > 1 ? 0 : a.threat, nx.c_str());      // unscouted: only seen when they are at the door
        int m = 0; for (int k = 0; k < 6; k++) if (warCan(W, k, int(i))) m |= 1 << k;
        odds += fmt("%s%.2f", i ? "," : "", warOdds(W, int(i))); may += fmt("%s%d", i ? "," : "", m);
    }
    b += "],\"O\":["; { std::vector<int> where; for (size_t i = 0; i < W.at.size(); i++) if (warCan(W, War::Op, int(i))) where.push_back(int(i));      // each operation at a place of its own, as far as there are enough
        for (int o = 0; W.no >= 0 && o < warOps(W.no); o++) { bool done = std::find(W.ops.begin(), W.ops.end(), o) != W.ops.end(); b += fmt("%s[%d,%d,%d]", o ? "," : "", o, where.empty() ? -1 : where[size_t(o * 5 + W.no) % where.size()], done ? 1 : warOpOpen(W, o) ? 0 : 2); } }
    b += "],\"odds\":" + odds + "],\"may\":" + may + fmt("],\"J\":%d,\"ja\":[%d,%d,%d],\"mode\":%d,\"last\":%d,\"aid\":%d,\"pact\":%d,\"offer\":%d,\"sq\":%d,\"pc\":[%d,%d,%d],\"leg\":{\"end\":[", p.duty.place, p.duty.act, p.duty.op, int(p.duty.on), int(hostOf(p) != &p), int(W.no >= 0 && warThrough(W)), W.aid, pactsOf(W), int(p.leg.offer()), squadsOf(rankOf(p.merit)), prepCost(1, std::max(0, W.no)), prepCost(2, std::max(0, W.no)), prepCost(4, std::max(0, W.no)));
    for (int i = 0; i < CAMPAIGNS; i++) b += fmt("%s%d", i ? "," : "", p.leg.end[i]);
    b += "],\"side\":["; for (int i = 0; i < CAMPAIGNS; i++) b += fmt("%s%d", i ? "," : "", p.leg.side[i]);
    p.c.text(b + fmt("],\"losses\":%d,\"debt\":%d,\"own\":%d}}", p.leg.losses, p.leg.debt, int(p.leg.own)));
}
static int pactsOf(const War& W) { int b = 0; if (W.no >= 0) for (int i = 0; i < POWERS; i++) if (warMayPact(W, i)) b |= 1 << i; return b; }      // who would listen just now
static int warRank(const Player& p) {                                            // how far one has to have come for the next campaign; -1: none left
    static const int RANK[CAMPAIGNS] = {1, 1, 2, 3, 4, 4}; for (int i = 0; i < CAMPAIGNS; i++) if (p.leg.end[i] == War::Open) return RANK[i];
    return -1;
}
int warNext(const Player& p) const {                                             // the campaign that can be taken on now, or -1
    if (p.war.no >= 0 && p.war.end == War::Open) return -1;
    for (int i = 0; i < CAMPAIGNS; i++) if (p.leg.end[i] == War::Open) return rankOf(p.merit) >= warRank(p) ? i : -1;
    return -1;
}
Player* hostOf(Player& p) { if (!p.v) return &p; for (auto& q : ps) if (q->v == p.v && q->duty.on) return q.get(); return &p; }      // whose war is fought here

// ---------------------------------------------------------------- setting out, and what comes of it
bool warOrder(Player& p, Ship& s, const std::string& op, std::istringstream& in) {
    if (op == "hire" || op == "talk" || op == "base" || op == "claim" || op == "relic") return crewOrder(p, s, op, in);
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
        W = warOpen(*galaxy, a, b, p.leg, w_seed()); p.base.campaign(); if (W.no < 0) return no("side"); p.duty = {}; warTell(p); keep(p); return true;
    }
    if (W.no < 0 || W.end != War::Open) return no("nowar");
    if (w == "prep") {
        if (!(in >> a) || (a != 1 && a != 2 && a != 4) || (W.prep & a)) return true;
        int cost = prepCost(a, W.no); if (p.cr < cost) return no("poor");
        p.cr -= cost; W.prep |= a; yard(p); warTell(p); keep(p); return true;
    }
    if (w == "drop") { if (!p.duty.on) p.duty = {}, warTell(p), keep(p); return true; }
    if (w == "pact") { if (in >> a >> b) { if (!warPact(W, a, b != 0)) return no("later"); warTell(p); keep(p); } return true; }
    if (w == "help") { if (warHelp(W, p.leg)) warTell(p), keep(p); return true; }
    if (w == "staff") {
        if (!(in >> b) || p.duty.on) return true;
        for (a = War::Fleet; a <= War::Guard && !warCan(W, a, b); a++) {}
        if (a > War::Guard) return no("cannot");
        if (a == War::Guard && p.base.canGuard()) { settle(p, a, b, -1, p.base.guard(v.w.rng), true); return true; }      // the guns of our own base see to it, once in a campaign
        settle(p, a, b, -1, v.w.rng.uni() < warOdds(W, b), true); return true;
    }
    if (w == "go") {
        if (!(in >> a >> b)) return true;
        in >> c; if (p.duty.on) return no("busy");
        if (!warCan(W, a, b) || a == War::Job) return no("cannot");
        if (a == War::Op && !warOpOpen(W, c)) return no("cannot");
        p.duty = {a, b, c}; p.dest = Dest{'n', W.at[b].site}; if (v.sys == W.at[b].sys && v.mode == Voyage::Free) v.head(p.dest);
        warTell(p); keep(p); return true;
    }
    return true;
}
uint64_t w_seed() { return w.rng.next() >> 1; }

void warStep(Player& p) {                                                        // every step
    Duty& d = p.duty; if (d.act < 0 || !p.v) return;
    Voyage& v = *p.v; Ship* s = v.w.find(p.ship); if (!s) return;
    const bool claim = d.op == CLAIM && p.wreck.kind >= 0;
    if (!claim && (p.war.no < 0 || p.war.end != War::Open || d.place < 0 || d.place >= int(p.war.at.size()))) { d = {}; return; }
    const Dest at{'n', claim ? p.wreck.site : p.war.at[d.place].site}; const int sys = claim ? p.wreck.sys : p.war.at[d.place].sys;
    if (!d.on) {
        bool there = v.mode == Voyage::Free && v.sys == sys && v.harbour() == at.i && s->alive && !s->dk && !v.battle && !v.task && !v.foes();
        d.wait = there ? d.wait + DT : 0; if (d.wait < 6) return;                // a moment to look about
        d.on = true; start(p, *s); warTell(p); return;
    }
    if (static const char* t = getenv("SHIP_SINK"); t && s->alive && v.battle && v.battle->t > atoi(t)) { s->lame = 0; s->hull.hp.assign(s->hull.hp.size(), 0); DamageResult r; s->hull.refresh(r); v.w.kill(*s, -1); }      // for tests
    if (static const bool t = getenv("SHIP_WIN") != nullptr; t && (v.battle || v.task)) { v.battle.reset(); v.task.reset(); settle(p, d.act, d.place, d.op, true, false); return; }
    if (v.battle && v.battle->over) { bool won = v.battle->over == 2; v.battle.reset(); settle(p, d.act, d.place, d.op, won, false); }
    else if (v.task && v.task->over) { bool won = v.task->over == 2; v.task.reset(); settle(p, d.act, d.place, d.op, won, false); }
    else if (!v.battle && !v.task) d.on = false, d.wait = 0;                     // came back from a kept game: it begins again
}
void start(Player& p, Ship& s) {
    Voyage& v = *p.v; const Duty& d = p.duty; for (auto& q : ps) if (q->v == &v) q->c.text(fmt("{\"t\":\"n\",\"k\":\"war%s\",\"v\":%d}", actName(d.act), d.op));
    if (fleets(d.act)) {
        v.battle = std::make_unique<Battle>();
        // our line comes in round our ship, the enemy 180 km further on; neither the line nor the reserve behind it may turn up inside the harbour
        double ahead = 3e3; if (int h = v.harbour(); h >= 0) { double hx = galaxy->sys[v.sys].sites[h].pos.x - v.origin.x - s.pos.x; for (double x : {3e3, 1.2e4, -8e3, 2.1e4, -1.7e4}) if (std::abs(hx - x) > 7e3 && std::abs(hx - x + 2e4) > 7e3) { ahead = x; break; } }
        v.battle->open(v.w, planFor(p, d.act, d.place), s.pos + V3{9e4 + ahead, 0, 0}, v.spawn);
    } else v.task = taskFor(p.war, d.act, d.op, v, p.ship);
}
// He leaves before it is decided: his side goes on alone, as well as it stands
void sunk(Player& p) {
    const Duty d = p.duty; Voyage& v = *p.v; double odds = .35; if (v.battle) odds = std::clamp(.5 + (v.battle->morale[2] - v.battle->morale[1]) * .8, .05, .95); else if (d.op == CLAIM) odds = 0;
    settle(p, d.act, d.place, d.op, v.w.rng.uni() < odds, false);
}
// One turn of the war is over: the ground, the pay, the ships that did not come back.
void settle(Player& p, int act, int place, int op, bool won, bool staff) {
    if (op == CLAIM) { fetched(p, won); return; }
    War& W = p.war; const int turn = W.turn, no = W.no; std::string lost; Voyage& v = *p.v; Ship* s = v.w.find(p.ship);
    if (staff && !won) for (auto& [k, o] : p.own) if (k != kindOf(p.cls) && p.with(k) && !o.down && v.w.rng.uni() < .5) { o.down = true; lost += fmt("%s%d", lost.empty() ? "" : ",", k); }
    if (!staff && s && !s->alive) { int k = kindOf(p.cls); if (k != 5) lost += fmt("%s%d", lost.empty() ? "" : ",", k); lose(p, k, won, W.at[place].sys, W.at[place].site); }
    dropMates(p); std::erase_if(p.mates, [&](auto& m) { auto it = p.own.find(m.kind); return it == p.own.end() || it->second.down; });
    warDone(W, act, place, won, op); W.prep = 0; p.staff.learn(act == War::Op ? Staff::Op : act == War::Skirmish ? Staff::Skirmish : act == War::Fleet ? Staff::Fleet : act == War::Last ? Staff::Last : Staff::Guard, won, p.base.step(Base::Quarters)); if (!staff && s) p.staff.hurtBy(s->alive ? s->hull.left() : 0, !s->alive, v.w.rng); passed(p); int fee = won ? feeOf(act, no) : feeOf(act, no) / 5; if (staff) fee /= 2;
    int was = rankOf(p.merit); p.merit += fee; earn(p, fee * FEE); if (rankOf(p.merit) > was) p.c.text(fmt("{\"t\":\"n\",\"k\":\"rank\",\"v\":%d}", rankOf(p.merit)));
    for (auto& q : ps) if (q.get() != &p && q->v == p.v && q->career && !staff) { int most = 0; for (int i = 0; i < CAMPAIGNS; i++) if (q->leg.end[i] != War::Open || q->war.no == i) most = i; int f = std::min(fee, feeOf(act, most)); q->merit += f; earn(*q, f * FEE); duties(*q); }      // friends are paid by how far they have come themselves
    if (Ship* m = v.w.find(p.ship); m && m->alive) callMates(p);
    p.duty = {}; p.c.text(fmt("{\"t\":\"warres\",\"act\":%d,\"place\":%d,\"op\":%d,\"won\":%d,\"staff\":%d,\"def\":%d,\"owner\":%d,\"pay\":%d,\"merit\":%d,\"turn\":%d,\"lostships\":[%s],\"wreck\":%d,\"price\":[%d,%d]}", act, place, op, int(won), int(staff), W.at[place].def, W.at[place].owner, fee * FEE, fee, turn, lost.c_str(), p.wreck.kind, p.wreck.kind >= 0 ? salvageCost(HULLS[p.wreck.kind].price, p.base.lostK()) : 0, p.wreck.kind >= 0 ? giveUpCost(HULLS[p.wreck.kind].price, p.base.lostK()) : 0));
    if (W.end != War::Open) warClose(W, p.leg);
    warTell(p); duties(p); yard(p); keep(p);
}
// The ship we flew went down. Won: she is picked up after the battle and waits for repairs. Lost: she lies out there, and we go home in the boat every captain has.
void lose(Player& p, int k, bool won, int sys, int site) {
    if (k == 5) return;                                                          // the patrol boat is replaced for nothing
    p.own[k] = {p.cls, p.kit}; p.own[k].down = true;
    if (!won) { if (p.wreck.kind >= 0) giveUp(p); p.wreck = {k, sys, site}; }      // only one can lie out there: the older one is given up
    p.cls = ofKind(5); if (!p.own.count(5)) p.own[5] = {p.cls, tree(p.cls).fresh()};
    p.kit = p.own[5].kit; p.own[5].down = false; std::erase_if(p.mates, [](auto& m) { return m.kind == 5; });
    if (Ship* s = p.v->w.find(p.ship)) { auto n = std::make_unique<Ship>(s->id, s->name, yours(p, p.cls)); n->pos = s->pos; n->team = 2; n->cls = p.cls; n->alias = s->alias; n->kills = s->kills; n->parts = s->parts; n->alive = false; n->deadFor = s->deadFor; n->hull.version = s->hull.version + 1; p.v->w.release(p.ship); p.v->w.adopt(std::move(n)); p.last.clear(); p.sent.clear(); if (p.knows.insert(p.cls).second) p.c.text(designMsg[p.cls]); p.c.text(fmt("{\"t\":\"refit\",\"c\":%d}", p.cls)); }
}
void giveUp(Player& p) {                                                         // written off: the yard builds her anew from what is left, the relics come back broken
    const int k = p.wreck.kind; auto it = p.own.find(k); p.wreck = {}; if (it == p.own.end()) return;
    p.cr -= std::min(p.cr, giveUpCost(HULLS[k].price, p.base.lostK())); it->second.down = false; auto& u = tree(it->second.cls);
    for (size_t i = 0; i < u.nodes.size(); i++) if (u.nodes[i].relic && it->second.kit.lv[i]) it->second.kit.off[i] = 2;
}
void fetched(Player& p, bool won) {                                              // we went back for her
    p.duty = {}; const int k = p.wreck.kind; if (won && p.own.count(k)) { p.cr -= std::min(p.cr, salvageCost(HULLS[k].price, p.base.lostK())); p.own[k].down = false; p.wreck = {}; }
    p.c.text(fmt("{\"t\":\"fetched\",\"k\":%d,\"won\":%d}", k, int(won))); warTell(p); crewTell(p); yard(p); keep(p);
}
int broken(const Player& p) const { int n = 0; for (uint8_t o : p.kit.off) n += o > 1; for (auto& [k, o] : p.own) if (k != kindOf(p.cls)) for (uint8_t x : o.kit.off) n += x > 1; return n; }
void mendOne(Player& p) { for (auto& o : p.kit.off) if (o > 1) { o = 0; return; } for (auto& [k, q] : p.own) for (auto& o : q.kit.off) if (o > 1) { o = 0; return; } }
void passed(Player& p) {                                                         // a turn has gone by at home as well
    p.staff.tick(p.war.turn, p.cr, p.base.step(Base::Quarters)); if (p.base.sys >= 0 && p.base.tick(broken(p))) mendOne(p);
    if (int r = p.base.raid(p.war.turn, Base::raidDue(p.war.no, p.war.seed), true); r == Base::Announced) p.c.text(fmt("{\"t\":\"n\",\"k\":\"raidsoon\",\"v\":%d}", Base::NOTICE));
    else if (r == Base::Due) {                                                   // the battery fights it off, or there is something to mend; nothing that was built is ever lost
        if (w.rng.uni() < p.base.guardOdds()) p.c.text("{\"t\":\"n\",\"k\":\"raidheld\",\"v\":0}");
        else { int all = 0; for (int s : p.base.at) all += s; int bill = std::min(p.cr / 2, 300 * all); p.cr -= bill; p.c.text(fmt("{\"t\":\"n\",\"k\":\"raid\",\"v\":%d}", bill)); }
    }
    crewTell(p);
}

// ---------------------------------------------------------------- the six officers, the base, a lost ship
void crewTell(Player& p) {
    if (!p.career) return;
    std::string b = fmt("{\"t\":\"staff\",\"cr\":%d,\"wage\":%d,\"L\":[", p.cr, p.staff.wages());
    for (int i = 0; i < Staff::Count; i++) { auto& o = p.staff.of[i]; b += fmt("%s[%d,%d,%d,%d,%d,%d,%d]", i ? "," : "", i, o.skill, o.hurt, int(p.staff.ripe(i)), Staff::price(i, rankOf(p.merit)), o.tale, Staff::need(o.skill) ? o.xp * 100 / Staff::need(o.skill) : 100); }
    p.c.text(b + "]}"); b = fmt("{\"t\":\"base\",\"sys\":%d,\"can\":%d,\"L\":[", p.base.sys, int(mayBase(p)));
    for (int i = 0; i < Base::Sections; i++) b += fmt("%s%d", i ? "," : "", p.base.at[i]);
    b += "],\"price\":["; for (int i = 0; i < Base::Sections; i++) b += fmt("%s%d", i ? "," : "", p.base.next(i));
    p.c.text(b + fmt("],\"broken\":%d,\"wreck\":[%d,%d,%d],\"cost\":[%d,%d,%d]}", broken(p), p.wreck.kind, p.wreck.sys, p.wreck.site, p.wreck.kind >= 0 ? salvageCost(HULLS[p.wreck.kind].price, p.base.lostK()) : 0, p.wreck.kind >= 0 ? giveUpCost(HULLS[p.wreck.kind].price, p.base.lostK()) : 0, relicCost(1)));
}
bool mayBase(const Player& p) const { int n = 0; for (int e : p.leg.end) n += e != War::Open; return p.base.sys < 0 && n >= 3; }
bool crewOrder(Player& p, Ship& s, const std::string& op, std::istringstream& in) {
    if (!p.career) return true;
    Voyage& v = *p.v; int i = -1, on = 0; auto no = [&](const char* w) { p.c.text(std::string("{\"t\":\"no\",\"k\":\"") + op + "\",\"w\":\"" + w + "\"}"); return true; }; auto fine = [&] { crewTell(p); yard(p); keep(p); return true; };
    if (op == "claim") {                                                         // claim wreck 0|1
        std::string w; if (!(in >> w >> on) || p.wreck.kind < 0) return true;
        if (!on) { if (p.duty.op == CLAIM) p.duty = {}; giveUp(p); warTell(p); return fine(); }
        if (p.duty.on) return no("busy");
        p.duty = {War::Skirmish, -1, CLAIM}; p.dest = Dest{'n', p.wreck.site}; if (v.sys == p.wreck.sys && v.mode == Voyage::Free) v.head(p.dest); warTell(p); return fine();
    }
    if (op == "talk") { if (in >> i && i >= 0 && i < Staff::Count && p.staff.tell(i)) { p.c.text(fmt("{\"t\":\"told\",\"i\":%d,\"s\":%d}", i, p.staff.of[i].tale)); return fine(); } return true; }
    if (v.harbour() < 0 || v.foes()) return no("nowhere");
    if (op == "hire") {
        if (!(in >> i) || i < 0 || i >= Staff::Count || p.staff.of[i].skill) return true;
        if (!p.staff.hire(i, rankOf(p.merit), p.cr)) return no("poor");
        if (v.moored(p.ship)) s.hull.d = yours(p, p.cls);
        return fine();
    }
    if (op == "relic") { if (!broken(p)) return true; if (p.cr < relicCost(1)) return no("poor"); p.cr -= relicCost(1); mendOne(p); return fine(); }
    if (!(in >> i)) return true;
    if (p.base.sys < 0) { if (!mayBase(p)) return no("later"); p.base.found(v.sys); return fine(); }      // where we lie when the word is given
    if (i < 0 || i >= Base::Sections || p.base.next(i) < 0) return true;
    if (p.cr < p.base.next(i)) return no("poor");
    p.base.raise(i, p.cr); return fine();
}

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
    V3 mid = v.origin + (B.rule() == 3 ? B.station : B.centre); b.insert(b.find("\"Q\""), fmt("\"ru\":%d,\"c\":[%.0f,%.0f,%.0f],", B.rule(), mid.x, mid.y, mid.z));      // what it is fought in, and where that is in the system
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
    std::string b; if (p.war.no >= 0) b += "\nwar " + warSave(p.war); b += "\nlegacy " + legacySave(p.leg); if (p.duty.act >= 0 && !fleets(p.duty.act)) b += fmt("\nduty %d %d %d", p.duty.act, p.duty.place, p.duty.op); if (p.wreck.kind >= 0) b += fmt("\nwreck %d %d %d", p.wreck.kind, p.wreck.sys, p.wreck.site);
    b += "\nstaff " + staffSave(p.staff); if (p.base.sys >= 0) b += "\nbase " + baseSave(p.base);
    auto bad = [&](int k, int c, const Ups::Kit& t) { for (size_t i = 0; i < t.off.size(); i++) if (t.off[i] > 1) b += fmt("\nbroke %d ", k) + tree(c).nodes[i].key; };
    bad(kindOf(p.cls), p.cls, p.kit); for (auto& [k, o] : p.own) if (k != kindOf(p.cls)) bad(k, o.cls, o.kit);
    return b;
}
bool warRead(Player& q, const std::string& k, std::istringstream& is) const {
    std::string l; if (k != "war" && k != "legacy" && k != "duty" && k != "wreck" && k != "staff" && k != "base" && k != "broke") return false;
    std::getline(is, l); is.clear(); while (!l.empty() && l[0] == ' ') l.erase(0, 1);
    std::istringstream in(l);
    if (k == "war") { War W; if (warLoad(*galaxy, l, W)) q.war = W; }
    else if (k == "legacy") { Legacy L; if (legacyLoad(l, L)) q.leg = L; }
    else if (k == "staff") staffLoad(l, q.staff); else if (k == "base") baseLoad(l, q.base, int(galaxy->sys.size())); else if (k == "broke") q.name += l + " ";      // put right when the kits are known
    else if (k == "duty") { Duty d; if (in >> d.act >> d.place >> d.op && d.act >= 0 && d.act < 6) q.duty = d; }
    else { Wreck w; if (in >> w.kind >> w.sys >> w.site && w.kind >= 0 && w.kind < KINDS) q.wreck = w; }
    return true;
}
