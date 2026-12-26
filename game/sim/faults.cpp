// What goes wrong in the rooms when the ship is hit, beside the parts that are shot away: a breaker falls out, a pump stops, a fire starts.
// The boatswain sends the repair parties by himself; the captain can say what comes first, shut doors, let the air out, or walk there and do it in a tenth of the time.
// A ship whose command deck is gone is crippled, not dead: the parties have a minute and a half to get a corner of it working again.
#include "world.h"

const char* const FAULTS[FCount] = {"breaker", "pump", "engine", "fire", "loader", "arc", "sensor", "server", "gun"};
constexpr double WORK = 60, DOUSE = 20, HAND = 7, DECK = 80;           // seconds of one party: a repair, a fire, the command deck; the captain's own
constexpr double BURN = 40, SPREAD = 25, SPRINKLER = 3, REST = 10;     // until a fire reaches the ammunition, the next room, the extinguisher in the ceiling; between two faults
constexpr double AIRLESS = 30, AIR = 5, HURT = 60, HOLD = 90, LEAVE = 15;      // a room without air, until its fire is out; a party in the sick bay; a crippled ship, and one whose crew takes to the boats
constexpr size_t MOST = 6;

double Ship::fit(int fault, double hurt) const { for (auto& f : faults) if (f.kind == fault) return hurt; return 1; }
bool Ship::holds() const { return !bot || chief >= 0 || wanted || prize || stout; }

// Where a room is, by the fault that belongs to it; FCount: the command deck.
static bool site(const Design& D, int kind, V3& at, double& r) {
    static const Mod AT[FCount + 1] = {Mod::Reactor, Mod::Radiator, Mod::Engine, Mod::Magazine, Mod::Launcher, Mod::Capacitor, Mod::Sensor, Mod::Core, Mod::Turret, Mod::Core};
    if (kind < 0 || kind > FCount) return false;
    if (kind < FCount) for (auto& q : D.rooms) if (q.fault == kind) { at = q.at; r = q.r; return true; }
    if (kind < FCount && !D.rooms.empty()) return false;
    for (auto& m : D.modules) if (m.type == AT[kind]) { at = m.center; r = D.cell * 1.6; return true; }      // no plan of the rooms in the design: they lie at the parts they serve
    return false;
}
double World::toil(const Ship& s, const Ship::Crew& c) {                         // seconds until this party is done with what it is doing
    if (c.kind == 1) return c.way;
    if (c.kind != 2) return c.hurt;
    int n = 0; for (auto& q : s.crews) n += q.kind == 2 && q.room == c.room; n = std::clamp(n, 1, 2);
    if (c.room == FCount) return (1 - s.deck) * DECK / n / s.hull.d->mend;
    for (auto& f : s.faults) if (f.kind == c.room) return f.left * (f.burn >= 0 ? DOUSE : WORK) / n / s.hull.d->mend;
    return 0;
}
static double off(V3 at, V3 a, V3 b) { V3 u = b - a; double l = dot(u, u), t = l > 0 ? std::clamp(dot(at - a, u) / l, 0., 1.) : 0; return len(at - (a + u * t)); }

static double walk(const Ship& s, int from, int to) {                            // seconds from room to room; giants have trams
    if (from == to) return 0;
    const Design& D = *s.hull.d; V3 a, b, c; double r; if (!site(D, from, a, r)) site(D, FCount, a, r); if (!site(D, to, b, r)) return 0;
    double t = 3 + len(b - a) / std::max(4., D.spec.radius / 40);
    for (int k = 0; k < FCount; k++) if (k != from && k != to && site(D, k, c, r) && off(c, a, b) < r) {
        bool shut = s.shut >> k & 1; for (auto& f : s.faults) shut |= f.kind == k && (f.burn >= 0 || f.out > 0);
        if (shut) return t * 1.6;                                                // the long way round
    }
    return t;
}

void World::fault(Ship& s, V3 a, V3 b, int killed, double extra) {
    if (!s.alive || !s.real() || killed <= 0) return;
    const Design& D = *s.hull.d; int best = -1; double bd = 1e18, r; V3 at;
    for (auto& c : s.crews) if (c.kind == 2 && site(D, c.room, at, r) && off(at, a, b) < r + extra) c.kind = 3, c.hurt = HURT / D.heal;
    if (s.lame > 0) s.deck = std::max(0., s.deck - .1);                           // nobody mends a deck that is being shot to pieces
    if (s.faultT > 0 || s.faults.size() >= MOST) return;
    auto look = [&](int kind, V3 p, double reach) { if (double d = off(p, a, b) / (reach + extra); s.fit(kind, 0) != 0 && d < 1 && d < bd) bd = d, best = kind; };
    for (auto& q : D.rooms) look(q.fault, q.at, q.r);
    if (D.rooms.empty()) {
        static const Mod AT[FCount] = {Mod::Reactor, Mod::Radiator, Mod::Engine, Mod::Magazine, Mod::Launcher, Mod::Capacitor, Mod::Sensor, Mod::Core, Mod::Turret};
        for (auto& m : D.modules) for (int k = 0; k < FCount; k++) if (m.type == AT[k]) look(k, m.center, D.cell * 1.6);
    }
    if (best < 0 || rng.uni() > std::min(.75, .25 + .05 * killed)) return;
    s.faults.push_back({best, 1, 0, best == FFire ? 0. : -1.}); s.faultT = REST; events.push_back({Event::Fault, tick, s.id, s.id, -1, best, {}, {}, 0});
}

bool World::door(Ship& s, int kind, bool shut) {
    V3 at; double r; if (!s.alive || kind < 0 || kind >= FCount || !site(*s.hull.d, kind, at, r)) return false;
    s.shut = uint16_t(shut ? s.shut | 1 << kind : s.shut & ~(1 << kind)); s.byHand |= uint16_t(1 << kind); return true;
}
bool World::vent(Ship& s, int kind) {
    if (!s.alive) return false;
    for (auto& f : s.faults) if (f.kind == kind && f.burn >= 0 && f.out <= 0) {
        f.out = AIRLESS; return true;                                            // the rest inside the step, so that everyone hears of it
    }
    return false;
}

// Who goes where. The deck of a crippled ship, then fires, both with two parties; then what the captain wants, then what the ship misses most.
static void boatswain(Ship& s) {
    std::vector<int> want; auto twice = [&](int k) { want.push_back(k); want.push_back(k); };
    if (s.lame > 0) twice(FCount);
    std::vector<const Ship::Broken*> fire; for (auto& f : s.faults) if (f.burn >= 0 && f.out <= 0) fire.push_back(&f);
    std::stable_sort(fire.begin(), fire.end(), [&](auto* a, auto* b) { auto key = [&](auto* f) { return (f->kind == FFire) * 2 + (f->kind == s.first); }; return key(a) > key(b); });
    for (auto* f : fire) twice(f->kind);
    static const int RANK[FCount] = {FBreaker, FEngine, FGun, FPump, FServer, FSensor, FLoader, FArc, FFire};
    std::vector<int> rest; auto add = [&](int k) { for (auto& f : s.faults) if (f.kind == k && f.burn < 0 && f.out <= 0 && std::find(rest.begin(), rest.end(), k) == rest.end()) rest.push_back(k); };
    add(s.first); for (int k : RANK) add(k);
    for (int go = 0; go < 2; go++) want.insert(want.end(), rest.begin(), rest.end());
    size_t fit = 0; for (auto& c : s.crews) fit += c.kind != 3; if (want.size() > fit) want.resize(fit);
    std::vector<uint8_t> kept(s.crews.size());
    for (int going = 2; going > 0; going--) for (size_t i = 0; i < s.crews.size(); i++) if (auto& c = s.crews[i]; c.kind == going) if (auto it = std::find(want.begin(), want.end(), c.room); it != want.end()) want.erase(it), kept[i] = 1;      // whoever is there or on the way stays with it
    for (size_t i = 0; i < s.crews.size(); i++) if (auto& c = s.crews[i]; !kept[i] && c.kind != 3) { if (c.kind == 1) c.room = c.from; c.kind = 0; }
    for (int k : want) {
        int best = -1; double bt = 1e18; for (size_t i = 0; i < s.crews.size(); i++) if (!kept[i] && s.crews[i].kind == 0) if (double t = walk(s, s.crews[i].room, k); t < bt) bt = t, best = int(i);
        if (best < 0) break;
        auto& c = s.crews[best]; c.from = c.room; c.room = k; c.way = bt; c.kind = 1; kept[best] = 1;
    }
}

// A corner of the command deck again, and a way from it to the largest piece of the ship: what hangs on neither drifts off.
static bool raise(Ship& s, DamageResult& r) {
    Hull& h = s.hull; const Design& D = *h.d; const int n = D.count(); std::vector<int> piece(n, -1), st; int big = -1, most = 0, id = 0;
    auto next = [&](int i, auto f) { int c[3]; D.coords(i, c); for (int k = 0; k < 3; k++) for (int q : {-1, 1}) { int e[3] = {c[0], c[1], c[2]}; e[k] += q; if (D.inside(e)) f(D.idx(e[0], e[1], e[2])); } };
    for (int i = 0; i < n; i++) if (h.alive(i) && piece[i] < 0) {
        int m = 0; piece[i] = id; st.push_back(i);
        while (!st.empty()) { int j = st.back(); st.pop_back(); m++; next(j, [&](int k) { if (h.alive(k) && piece[k] < 0) piece[k] = id, st.push_back(k); }); }
        if (m > most) most = m, big = id;
        id++;
    }
    if (big < 0) return false;
    std::vector<int> from(n, -2), q; int hit = -1; for (int i = 0; i < n; i++) if (piece[i] == big) from[i] = -1, q.push_back(i);
    auto deck = [&](int i) { return D.owner[i] >= 0 && D.modules[D.owner[i]].type == Mod::Core; };
    for (size_t k = 0; k < q.size() && hit < 0; k++) { if (deck(q[k])) hit = q[k]; else next(q[k], [&](int j) { if (from[j] == -2 && D.type[j] != Mod::Empty) from[j] = q[k], q.push_back(j); }); }
    if (hit < 0) return false;
    auto up = [&](int i) { if (!h.alive(i)) h.hp[i] = float(h.full(i) * .3); };
    for (int i = hit; i >= 0; i = from[i]) up(i);
    const auto& M = D.modules[D.owner[hit]].cells; size_t need = size_t(std::ceil(M.size() * .45)); std::vector<int> on{hit}; std::vector<uint8_t> seen(n); seen[hit] = 1;
    for (size_t k = 0; k < on.size() && on.size() < need; k++) next(on[k], [&](int j) { if (!seen[j] && D.owner[j] == D.owner[hit] && on.size() < need) seen[j] = 1, on.push_back(j); });
    for (int i : on) up(i);
    h.refresh(r); return h.efficiency(Mod::Core) > 0;
}

void World::cripple(Ship& s, int from) {
    s.lame = s.holds() ? HOLD : LEAVE; s.deck = 0; s.by = from; s.spinalReq = false; s.spool = 0; s.queued = 0; s.dashT = 0; s.locks.clear();
    for (auto& [k, t] : s.tracks) t.sol = t.partQ = 0, t.rangeQ = std::min(t.rangeQ, .3);
    if (s.xo && s.xoThr >= 0) s.in.throttle = s.xoThr, s.xoThr = -1;
    events.push_back({Event::Lame, tick, from, s.id, -1, int(s.lame), {}, {}, 0});
}

void World::tend(Ship& s) {
    s.faultT = std::max(0., s.faultT - DT); s.fixT = std::max(0., s.fixT - DT);
    if (!s.alive) { s.faults.clear(); return; }
    if (s.lame > 0 && !s.truce) {                                                // one that has struck its colours is left to mend in peace
        s.lame -= DT; if (s.lame <= 0) { kill(s, s.by, true); return; }
    }
    if (s.doomed()) return;                                                      // the crew is in the boats
    s.doused.resize(FCount);
    for (auto& f : s.faults) if (f.kind == FFire && f.age <= 0 && f.burn < 0) f.burn = 0;
    if (s.faults.empty() && s.lame <= 0) { for (auto& c : s.crews) if (c.kind == 1 || c.kind == 2) c.kind = 0; }
    else if (tick % 15 == 0) boatswain(s);
    int at[FCount + 1] = {};
    for (auto& c : s.crews) {
        if (c.kind == 3 && (c.hurt -= DT) <= 0) c.kind = 0, c.hurt = 0;
        if (c.kind == 1 && (c.way -= DT) <= 0) c.kind = 2, c.way = 0;
        if (c.kind == 2 && c.room >= 0) at[c.room]++;
    }
    if (s.lame > 0 && (s.deck += std::min(2, at[FCount]) * DT * s.hull.d->mend / DECK) >= 1) {
        DamageResult r; s.deck = .5;
        if (raise(s, r)) {
            s.lame = s.deck = 0; if (!r.severed.empty()) events.push_back({Event::Severed, tick, s.id, s.id, -1, int(r.severed.size()), {}, {}, 0});
            events.push_back({Event::Revived, tick, s.id, s.id, -1, 0, {}, {}, 0}); broken(s, r.disabled, s.id);
        }
    }
    if (s.faults.empty()) return;
    int lit = -1;
    for (auto& f : s.faults) {
        const uint16_t bit = uint16_t(1 << f.kind); f.age += DT; bool gone = false;
        if (f.out > 0) {
            if (f.out >= AIRLESS) { for (auto& c : s.crews) if (c.kind == 2 && c.room == f.kind) c.kind = 3, c.hurt = HURT / s.hull.d->heal; events.push_back({Event::Vented, tick, s.id, s.id, -1, f.kind, {}, {}, 0}); }
            f.out -= DT; if (f.burn >= 0 && f.out <= AIRLESS - AIR) f.burn = -1, f.left = 1, s.shut &= ~bit, s.byHand &= ~bit;
            gone = f.out <= 0 && f.kind == FFire && f.burn < 0;
        } else {
            f.left -= std::min(2, at[f.kind]) * DT * s.hull.d->mend / (f.burn >= 0 ? DOUSE : WORK); if (s.fixT > 0 && s.fix == f.kind) f.left -= DT / HAND;
        }
        if (f.burn >= 0) {
            if (f.burn > SPREAD - 5 && !(s.byHand & bit)) for (auto& c : s.crews) if ((c.kind == 1 || c.kind == 2) && c.room == f.kind) s.shut |= bit;      // not out in time: whoever goes there shuts the door behind him
            double was = f.burn; f.burn += DT; s.heat += .003 * s.spec().heat_j * DT; bool rain = !s.doused[f.kind] && f.burn > SPRINKLER;
            if (rain) s.doused[f.kind] = 1, events.push_back({Event::Doused, tick, s.id, s.id, -1, f.kind, {}, {}, 0});
            if (rain || f.left <= 0) { f.burn = -1; s.shut &= ~bit, s.byHand &= ~bit; gone = f.kind == FFire; f.left = 1; }      // the fire is out; what it did to the room is still to be mended
            else if (f.kind == FFire && f.burn > BURN) {
                f.left = 0; s.shut &= ~bit, s.byHand &= ~bit; s.ammo = int(s.ammo * .85); s.missiles = int(s.missiles * .85); s.heat += .08 * s.spec().heat_j; events.push_back({Event::Burnt, tick, s.id, s.id, -1, f.kind, {}, {}, 0}); f.kind = -1;
            } else if (f.out <= 0 && !(s.shut & bit) && int(f.burn / SPREAD) > int(was / SPREAD)) lit = f.kind;
        }
        if (f.kind >= 0 && (gone || f.left <= 0)) { f.left = 0; events.push_back({Event::Mended, tick, s.id, s.id, -1, f.kind, {}, {}, 0}); }
    }
    std::erase_if(s.faults, [](auto& f) { return f.left <= 0; });
    if (lit < 0) return;
    V3 a, b; double r, bd = 1e18; int to = -1; site(*s.hull.d, lit, a, r);
    for (int k = 0; k < FCount; k++) if (k != lit && !(s.shut >> k & 1) && site(*s.hull.d, k, b, r) && len(b - a) < bd) {
        const Ship::Broken* q = nullptr; for (auto& f : s.faults) if (f.kind == k) q = &f;
        if (q ? q->burn >= 0 || q->out > 0 : s.faults.size() >= MOST) continue;
        bd = len(b - a); to = k;
    }
    if (to < 0) return;
    Ship::Broken* q = nullptr; for (auto& f : s.faults) if (f.kind == to) q = &f;
    if (!q) s.faults.push_back({to, 1, 0}), q = &s.faults.back();
    q->burn = 0; q->left = 1; events.push_back({Event::Spread, tick, s.id, s.id, lit, to, {}, {}, 0});
}
