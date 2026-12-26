#include "war.h"
#include <algorithm>
#include <cerrno>
#include <cmath>
#include <cstdlib>
#include <numeric>

// What the balance hangs on; tests/test_war.cpp plays thousands of campaigns against these. More pressure alone sinks the good captain along with the bad one: the gap between them comes from the odds of one battle, over and over.
namespace tune {
constexpr int EVERY = 9, WAIT = 2;                                               // turns between two strikes; turns from the first sign to the fleet
constexpr int LATE = 18, MANY = 2;                                               // from this turn on so many at once
constexpr int CAP = 36, FALL = 3;                                                // turns until both are tired; places we may lose
constexpr int HEAD = 1, RAW = 60;                                                // of the places won in the campaign before, so many count as steps to the capital; the defence of those lost there, where they have hardly dug in
}
static const int OFF[3] = {30, 20, 10}, ROOM[2] = {60, 20};                      // what an operation, a skirmish and a job take off the defence; how low it must be for a fleet, and at the capital
static const int NEED = 3, REACH = 30, CLEAR = 3;                                // places besides a gate before the capital opens; light years from home; links from our ground to their capital
static const int SIZE[CAMPAIGNS] = {8, 12, 12, 12, 12, 14}, OURS[CAMPAIGNS] = {3, 5, 5, 5, 5, 6}, TALKS[3] = {9, 18, 27};

static Rng dice(uint64_t seed, uint64_t turn, uint64_t what) { Rng r; r.s = seed * 1000003 + turn * 7919 + what * 104729 + 29; if (!r.s) r.s = 1; for (int i = 0; i < 4; i++) r.next(); return r; }      // by the turn, not from a running state: a loaded game goes on as it would have
static size_t pick(Rng& r, size_t n) { return size_t(r.uni() * double(n)) % n; }

// ---- where it is fought ----
// The same six regions for everybody: one about home, five round it like the petals of a flower. There is no hole and no nebula within reach, so the campaigns that need one bring it along on their stage.
struct Region { std::vector<int> sys; int prev = 0; std::vector<int> next; };    // the first `prev` are shared with the campaign before; next: indices of those shared with the one after
static std::vector<Region> regions(const Galaxy& G) {
    std::vector<int> H; for (auto& s : G.sys) if (s.cat == 0 && len(s.at) <= REACH && std::any_of(s.sites.begin(), s.sites.end(), [](auto& n) { return n.kind == Site::Harbour; })) H.push_back(s.id);
    std::vector<Region> R(CAMPAIGNS); std::vector<char> used(G.sys.size());
    const double TURN = 1.69, LEAN = 1.49, ROUND = 4.92, OUT = 17.4; const V3 HOME{4, 3, 6};      // how the flower stands and where its heart is, ly: found by trying many, for ground on which all six can be laid out and none is much harder than the others
    const V3 up{std::sin(LEAN) * std::cos(ROUND), std::sin(LEAN) * std::sin(ROUND), std::cos(LEAN)}, p = norm(cross(up, {0, 0, 1})), q = cross(up, p);
    auto middle = [&](int k) { double a = TURN + (k - 1) * 6.283185307 / (CAMPAIGNS - 1); return k ? (p * std::cos(a) + q * std::sin(a)) * OUT : HOME; };
    auto near = [&](std::vector<int> L, int k) { V3 m = middle(k); std::sort(L.begin(), L.end(), [&](int a, int b) { double x = len(G.sys[a].at - m), y = len(G.sys[b].at - m); return x != y ? x < y : a < b; }); return L; };
    for (int k = 0; k < CAMPAIGNS; k++) {
        if (k) { auto& P = R[k - 1]; auto own = near({P.sys.begin() + P.prev, P.sys.end()}, k); own.resize(std::min<size_t>(own.size(), k == 1 ? 2 : 3));
            for (int s : own) { R[k].sys.push_back(s); P.next.push_back(int(std::find(P.sys.begin(), P.sys.end(), s) - P.sys.begin())); }
            R[k].prev = int(own.size()); }
        for (int s : near(H, k)) if (!used[s] && int(R[k].sys.size()) < SIZE[k]) { R[k].sys.push_back(s); used[s] = 1; }
    }
    return R;
}
using Links = std::vector<std::vector<int>>;
static std::vector<int> hops(const Links& L, std::vector<int> Q, int shut = -1) {      // links from any of Q; 99 where one cannot get without passing `shut`
    std::vector<int> d(L.size(), 99); for (int q : Q) d[q] = 0;
    for (size_t i = 0; i < Q.size(); i++) for (int a = Q[i]; int b : L[a]) if (b != shut && d[b] == 99) { d[b] = d[a] + 1; Q.push_back(b); }
    return d;
}
static Links links(const Galaxy& G, const std::vector<int>& S) {                  // the shortest net that holds all together
    int n = int(S.size()); Links L(n); if (!n) return L;
    for (;;) {
        auto d = hops(L, {0}); double best = 1e30; int x = -1, y = -1;
        for (int a = 0; a < n; a++) for (int b = 0; b < n; b++) if (d[a] < 99 && d[b] == 99 && G.ly(S[a], S[b]) < best) { best = G.ly(S[a], S[b]); x = a; y = b; }
        if (x < 0) return L;
        L[x].push_back(y); L[y].push_back(x);
    }
}
struct Lay { int a = -1, b = -1, ga = -1, gb = -1, far = 0; std::vector<char> ours; };      // capitals, gates, links between the capitals
static bool lay(const Galaxy& G, const Region& R, const Links& L, int n, int a, int b, Lay& out) {
    int N = int(R.sys.size()); std::vector<char> shared(N); for (int i = 0; i < R.prev; i++) shared[i] = 1; for (int i : R.next) shared[i] = 1;
    if (a == b || shared[a] || shared[b]) return false;                          // what two campaigns share is never a capital or a gate: it must mean the same in both
    auto A = hops(L, {a}), B = hops(L, {b}); std::vector<int> o(N); std::iota(o.begin(), o.end(), 0);
    std::sort(o.begin(), o.end(), [&](int x, int y) { double p = G.ly(R.sys[a], R.sys[x]), q = G.ly(R.sys[a], R.sys[y]); return A[x] != A[y] ? A[x] < A[y] : p != q ? p < q : x < y; });
    out = {}; out.a = a; out.b = b; out.far = A[b]; out.ours.assign(N, 0); std::vector<int> us(o.begin(), o.begin() + n); int mine = 0; for (int i : us) { out.ours[i] = 1; mine += i < R.prev; }
    if (R.prev && (mine < 1 || mine > 2)) return false;                          // so that whatever we inherit leaves enough on both sides
    for (int i = 0; i < N; i++) if ((out.ours[i] || i < R.prev) && B[i] < CLEAR) return false;
    auto front = [&](int i) { return std::any_of(L[i].begin(), L[i].end(), [&](int j) { return out.ours[j] != out.ours[i]; }); };
    if (front(a)) return false;
    for (int i = 0; i < N; i++) if (!shared[i] && i != a && i != b && front(i)) { int& g = out.ours[i] ? out.ga : out.gb; if (g < 0 || B[i] < B[g]) g = i; }
    if (out.ga < 0 || out.gb < 0) return false;
    auto W = hops(L, us, b); for (int i = 0; i < N; i++) if (i != b && W[i] == 99) return false;      // nothing may lie behind their capital, or it could never be reached
    return true;
}
static void more(const Galaxy& G, const Region& R, const Lay& y, Links& L) {      // and the next shortest ways besides, as long as they are no short cut to a capital
    int N = int(R.sys.size()); std::vector<std::pair<double, std::pair<int, int>>> D; for (int a = 0; a < N; a++) for (int b = 0; b < a; b++) if (std::find(L[a].begin(), L[a].end(), b) == L[a].end()) D.push_back({G.ly(R.sys[a], R.sys[b]), {a, b}});
    std::sort(D.begin(), D.end()); int left = N / 2;
    for (auto& [d, e] : D) { auto [a, b] = e; if (!left) break;
        if (L[a].size() >= 3 || L[b].size() >= 3 || ((a == y.a || b == y.a) && y.ours[a] != y.ours[b])) continue;
        Links T = L; T[a].push_back(b); T[b].push_back(a); auto B = hops(T, {y.b}); bool good = B[y.a] >= y.far - 1 && B[y.a] > CLEAR; for (int i = 0; i < N; i++) good &= !(y.ours[i] || i < R.prev) || B[i] >= CLEAR;
        if (good) { L = T; left--; } }
    for (auto& l : L) std::sort(l.begin(), l.end());
}
std::array<int, 2> warSides(int no, const Legacy& l) {
    static const int S[CAMPAIGNS - 1][2] = {{0, 3}, {1, 3}, {0, 2}, {1, 0}, {2, 1}};
    if (no < 0 || no >= CAMPAIGNS) return {0, 0};
    if (no < CAMPAIGNS - 1) return {S[no][0], S[no][1]};
    int best = 0, most = -1; for (int p = 0; p < POWERS; p++) { int n = 0; for (int i = 0; i < CAMPAIGNS - 1; i++) n += l.end[i] && l.side[i] == p; if (n > most) { most = n; best = p; } }
    return {POWERS, best};                                                       // our own flag, or admiral of those we served most
}
static int foeOf(int no, int side, const Legacy& l) {
    auto S = warSides(no, l); if (no < CAMPAIGNS - 1) return S[0] == side ? S[1] : S[0];
    int worst = 0, most = -99; for (int p = 0; p < POWERS; p++) if (p != side) {
        int n = 0; for (int i = 0; i < CAMPAIGNS - 1; i++) if (l.end[i]) { auto T = warSides(i, l); n += l.side[i] == p ? -1 : T[0] == p || T[1] == p; }
        if (n >= most) { most = n; worst = p; } }
    return worst;                                                                // whom we have crossed most often
}
War warOpen(const Galaxy& G, int no, int side, const Legacy& l, uint64_t seed) {
    War w; if (no < 0 || no >= CAMPAIGNS) return w;
    auto all = regions(G); const Region& R = all[no]; int N = int(R.sys.size()); if (N < SIZE[no]) return w;
    std::vector<Lay> C; Links L = links(G, R.sys); int far = 0; Lay y; for (int a = 0; a < N; a++) for (int b = 0; b < N; b++) if (lay(G, R, L, OURS[no], a, b, y)) { far = std::max(far, y.far); C.push_back(y); }
    std::erase_if(C, [&](auto& c) { return c.far < far - 1; });
    if (C.empty()) return w;
    Rng r = dice(seed, 0, uint64_t(no) + 100); y = C[pick(r, C.size())]; more(G, R, y, L); auto S = warSides(no, l);
    w.no = no; w.side = side == S[1] ? S[1] : S[0]; w.foe = foeOf(no, w.side, l); w.cap = tune::CAP; w.seed = seed; w.at.resize(N);
    static const int SHARED[3] = {War::Works, War::Plain, War::Yard}; static const std::array<int, 6> MANY[3] = {{2, 1, 1, 2, 1, 1}, {2, 2, 3, 2, 1, 2}, {2, 2, 4, 2, 1, 3}};
    std::vector<int> K(N, -1), rest; for (int i = 0; i < R.prev; i++) K[i] = SHARED[i];
    for (size_t i = 0; i < R.next.size(); i++) K[R.next[i]] = SHARED[i];
    K[y.a] = K[y.b] = War::Capital; K[y.ga] = K[y.gb] = War::Gate;
    auto many = MANY[N == 8 ? 0 : N == 12 ? 1 : 2]; for (int k : K) if (k >= 0) many[k]--;
    for (int k = 0; k < 6; k++) for (int i = 0; i < many[k]; i++) rest.push_back(k);
    const Region* P = no && l.end[no - 1] ? &all[no - 1] : nullptr;
    for (int i = 0; i < N; i++) {
        auto& p = w.at[i]; const auto& s = G.sys[R.sys[i]].sites; p.sys = R.sys[i]; p.site = int(std::find_if(s.begin(), s.end(), [](auto& n) { return n.kind == Site::Harbour; }) - s.begin()); p.next = L[i];
        if (K[i] < 0) { size_t n = pick(r, rest.size()); K[i] = rest[n]; rest.erase(rest.begin() + long(n)); }
        p.kind = K[i]; p.owner = (P && i < R.prev ? l.held[no - 1] >> P->next[i] & 1 : y.ours[i]) ? 2 : 1; p.def = p.owner == 1 ? 100 : 0;
        p.had = p.owner == 2 && !y.ours[i] && w.taken < tune::HEAD; w.taken += p.had; if ((p.home = p.owner == 1 && y.ours[i])) p.def = tune::RAW;
    }
    return w;
}

// ---- how it goes ----
static bool touches(const War& w, int place, int owner) { return std::any_of(w.at[place].next.begin(), w.at[place].next.end(), [&](int j) { return w.at[j].owner == owner; }); }
bool warThrough(const War& w) { int gates = 0, rest = 0; for (auto& p : w.at) if (p.had) (p.kind == War::Gate ? gates : rest)++; return gates >= 1 && rest >= NEED; }      // once open it stays open, whatever they take back
bool warSees(const War& w) { return w.prep & 1 || std::any_of(w.at.begin(), w.at.end(), [](auto& p) { return p.kind == War::Watch && p.owner == 2; }); }
bool warAhead(const War& w) { int n = 0; for (auto& p : w.at) n += p.owner == 2 ? 1 : -1; return n > 0; }
bool warOpOpen(const War& w, int op) {
    if (op < 0 || op >= warOps(w.no)) return false;
    auto done = [&](int o) { return std::find(w.ops.begin(), w.ops.end(), o) != w.ops.end(); }; if (done(op)) return false;
    for (int g = 0, from = 0; g < 3 && op >= from + OPS[w.no][g]; from += OPS[w.no][g++]) { int n = 0; for (int o = from; o < from + OPS[w.no][g]; o++) n += done(o); if (n < 2) return false; }
    return true;
}
static int firstOp(const War& w) { for (int o = 0; o < warOps(w.no); o++) if (warOpOpen(w, o)) return o; return -1; }
bool warCan(const War& w, int act, int place) {
    if (w.no < 0 || w.end != War::Open || place < 0 || place >= int(w.at.size()) || act < War::Op || act > War::Guard) return false;
    const auto& p = w.at[place];
    if (p.owner == 2) return p.threat < 0 ? act == War::Guard : p.threat > 0 && act == War::Skirmish;
    bool capital = p.kind == War::Capital; if (capital ? !warThrough(w) : !touches(w, place, 2)) return false;
    if (act == War::Fleet || act == War::Last) return capital == (act == War::Last) && p.def <= ROOM[capital];
    return p.def > 0 && act != War::Guard && (act != War::Op || firstOp(w) >= 0);
}
double warOdds(const War& w, int place) {
    if (!warCan(w, War::Fleet, place) && !warCan(w, War::Last, place) && !warCan(w, War::Guard, place)) return 0;
    static const double O[4] = {.5, .58, .66, .75}; int b = w.prep | (w.aid > 0 ? 4 : 0); return O[(b & 1) + (b >> 1 & 1) + (b >> 2 & 1)];
}
static void fall(War& w, War::Place& p) { p.owner = 1; p.def = 100; p.threat = 0; p.fell = true; w.lost++; if (w.lost >= tune::FALL || p.kind == War::Capital) w.end = War::Lost; }
static void strike(War& w, Rng& r) {
    std::vector<int> C; for (int pass = 0; pass < 2 && C.empty(); pass++) for (int i = 0; i < int(w.at.size()); i++) { auto& p = w.at[i];      // our capital only when nothing else is in their way
        if (p.owner == 2 && !p.threat && (p.kind == War::Capital) == (pass == 1) && touches(w, i, 1)) C.insert(C.end(), p.kind == War::Yard || p.kind == War::Works || p.kind == War::Gate ? 3 : 1, i); }
    if (!C.empty()) w.at[C[pick(r, C.size())]].threat = tune::WAIT;
}
void warDone(War& w, int act, int place, bool won, int op) {
    if (!warCan(w, act, place)) return;
    if (act == War::Op) { if (op == -1) op = firstOp(w); if (!warOpOpen(w, op)) return; if (won) w.ops.push_back(op); }
    auto& p = w.at[place]; bool fleet = act == War::Fleet || act == War::Last || act == War::Guard;
    if (p.owner == 2) { if (won) p.threat = 0; else if (act == War::Guard) fall(w, p); }
    else if (fleet) { if (won) { p.owner = 2; p.def = 0; if (p.fell) w.lost--; else if (!p.home && !p.had) { w.taken++; p.had = true; } p.fell = false; if (act == War::Last) w.end = War::Won; } }      // a battle lost leaves the defence as it is: what was worn down stays so
    else if (won) p.def = std::max(0, p.def - OFF[act == War::Op ? 0 : act == War::Skirmish ? 1 : 2]);
    if (fleet) { w.prep = 0; if (w.aid) w.aid--; }
    w.turn++;
    // what they do
    Rng r = dice(w.seed, uint64_t(w.turn), 7);
    for (auto& q : w.at) if (w.end == War::Open && q.threat < 0) { if (r.uni() < .5) q.threat = 0; else fall(w, q); }      // they were here and we were elsewhere: the staff did what it could
    if (w.end != War::Open) return;
    for (auto& q : w.at) if (q.threat > 0 && !--q.threat) q.threat = -1;
    if (w.turn >= w.cap) { w.end = War::Truce; return; }
    if (w.turn % tune::EVERY == 0) for (int n = w.turn >= tune::LATE ? tune::MANY : 1; n > 0; n--) { if (w.calm) w.calm--; else strike(w, r); }
}
bool warMayPact(const War& w, int power) { return w.no == CAMPAIGNS - 1 && w.end == War::Open && power >= 0 && power < POWERS && power != w.side && power != w.foe && !(w.pacts >> power & 1) && w.spoke != w.turn && std::find(TALKS, TALKS + 3, w.turn) != TALKS + 3; }
bool warPact(War& w, int power, bool squadron) { if (!warMayPact(w, power)) return false; w.pacts |= 1 << power; w.spoke = w.turn; (squadron ? w.aid : w.calm)++; return true; }
bool warHelp(War& w, Legacy& l) { if (w.no < 0 || w.end != War::Open || !l.offer()) return false; w.aid++; l.debt++; l.losses = 0; return true; }
void warClose(const War& w, Legacy& l) {
    if (w.no < 0 || w.no >= CAMPAIGNS || w.end == War::Open) return;
    int held = 0; for (size_t i = 0; i < w.at.size(); i++) if (w.at[i].owner == 2 || w.end == War::Won) held |= 1 << i;      // with their capital gone they give up the rest
    l.end[w.no] = w.end; l.side[w.no] = w.side; l.held[w.no] = held; l.losses = w.end == War::Lost ? std::min(l.losses + 1, CAMPAIGNS) : 0; l.own |= w.side == POWERS;
}

// ---- kept ----
static bool numbers(const std::string& s, const std::string& head, std::vector<long long>& out) {      // the head, then whole numbers between single blanks, nothing else
    if (s.size() > 4000 || s.compare(0, head.size(), head)) return false;
    const char *c = s.c_str() + head.size(), *e = s.c_str() + s.size();
    while (c < e) { if (*c++ != ' ' || (*c != '-' && (*c < '0' || *c > '9'))) return false; char* t; errno = 0; long long v = std::strtoll(c, &t, 10); if (errno || t == c) return false; out.push_back(v); c = t; }
    return true;
}
std::string warSave(const War& w) {
    std::string s = "W1"; auto put = [&](long long v) { s += ' ' + std::to_string(v); };
    for (int v : {w.no, w.side, w.foe, w.turn, w.cap, w.end, w.taken, w.lost, w.prep, w.aid, w.calm, w.pacts, w.spoke}) put(v);
    put((long long)w.seed); put((long long)w.ops.size()); for (int o : w.ops) put(o);
    put((long long)w.at.size()); for (auto& p : w.at) { for (int v : {p.sys, p.site, p.kind, p.owner, p.def, p.threat, int(p.had), int(p.fell), int(p.home), int(p.next.size())}) put(v); for (int j : p.next) put(j); }
    return s;
}
bool warLoad(const Galaxy& G, const std::string& s, War& out) {
    std::vector<long long> V; if (!numbers(s, "W1", V)) return false;
    size_t i = 0; bool ok = true; auto get = [&](long long lo, long long hi) { if (i >= V.size() || V[i] < lo || V[i] > hi) { ok = false; return int(lo); } return int(V[i++]); };
    War w; w.no = get(-1, CAMPAIGNS - 1); w.side = get(0, POWERS); w.foe = get(0, POWERS - 1); w.turn = get(0, 99); w.cap = get(1, 99); w.end = get(War::Open, War::Lost); w.taken = get(0, 16); w.lost = get(0, 16); w.prep = get(0, 7); w.aid = get(0, 9); w.calm = get(0, 9); w.pacts = get(0, 15); w.spoke = get(0, 99);
    if (!ok || i >= V.size()) return false;
    w.seed = uint64_t(V[i++]); for (int n = get(0, warOps(w.no)); ok && n > 0; n--) { int o = get(0, std::max(0, warOps(w.no) - 1)); if (std::find(w.ops.begin(), w.ops.end(), o) != w.ops.end()) return false; w.ops.push_back(o); }
    int n = get(0, 16), capitals = 0, had = 0, fell = 0; if (!ok) return false;
    w.at.resize(size_t(n));
    for (auto& p : w.at) {
        p.sys = get(0, (long long)G.sys.size() - 1); if (!ok) return false;
        p.site = get(0, (long long)G.sys[p.sys].sites.size() - 1); p.kind = get(0, War::Plain); p.owner = get(1, 2); p.def = get(0, 100); p.threat = get(-1, 9); p.had = get(0, 1); p.fell = get(0, 1); p.home = get(0, 1);
        for (int m = get(0, n - 1); ok && m > 0; m--) p.next.push_back(get(0, n - 1));
        if (!ok || G.sys[p.sys].sites[p.site].kind != Site::Harbour || (p.owner == 1 && p.threat) || (p.owner == 2 && p.fell) || (p.had && p.home)) return false;
        capitals += p.kind == War::Capital; had += p.had; fell += p.fell; }
    if (i != V.size()) return false;
    if (w.no < 0) { if (n) return false; out = w; return true; }
    if (n < 2 || capitals != 2 || had != w.taken || fell != w.lost || w.side == w.foe || (w.end == War::Open && (w.turn >= w.cap || w.lost >= tune::FALL))) return false;
    Links L; for (int a = 0; a < n; a++) {
        auto& N = w.at[a].next; for (int b : N) { auto& t = w.at[b].next; if (b == a || std::count(N.begin(), N.end(), b) != 1 || std::find(t.begin(), t.end(), a) == t.end()) return false; }
        for (int b = 0; b < a; b++) if (w.at[a].sys == w.at[b].sys && w.at[a].site == w.at[b].site) return false;
        L.push_back(N); }
    auto d = hops(L, {0}); if (std::find(d.begin(), d.end(), 99) != d.end()) return false;
    out = w; return true;
}
std::string legacySave(const Legacy& l) { std::string s = "L1"; for (auto* a : {&l.end, &l.side, &l.held}) for (int v : *a) s += ' ' + std::to_string(v); return s + ' ' + std::to_string(l.losses) + ' ' + std::to_string(l.debt) + ' ' + std::to_string(int(l.own)); }
bool legacyLoad(const std::string& s, Legacy& out) {
    std::vector<long long> V; if (!numbers(s, "L1", V) || V.size() != CAMPAIGNS * 3 + 3) return false;
    static const int MOST[6] = {War::Lost, POWERS, 0xffff, CAMPAIGNS, 99, 1}; for (size_t i = 0; i < V.size(); i++) if (V[i] < 0 || V[i] > MOST[i < CAMPAIGNS * 3 ? i / CAMPAIGNS : i - CAMPAIGNS * 3 + 3]) return false;
    Legacy l; for (int i = 0; i < CAMPAIGNS; i++) { l.end[i] = int(V[i]); l.side[i] = int(V[i + CAMPAIGNS]); l.held[i] = int(V[i + 2 * CAMPAIGNS]); }
    l.losses = int(V[CAMPAIGNS * 3]); l.debt = std::min(int(V[CAMPAIGNS * 3 + 1]), 99); l.own = V[CAMPAIGNS * 3 + 2]; out = l; return true;
}
