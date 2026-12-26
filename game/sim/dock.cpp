#include <algorithm>
#include "dock.h"
#include "world.h"

// ------------------------------------------------------------------ what is on the hull
static bool solid(const Design& D, V3 p) { int c[3]; for (int k = 0; k < 3; k++) c[k] = int(std::floor(p[k] / D.cell + D.n[k] / 2.)); return D.inside(c) && D.type[D.idx(c[0], c[1], c[2])] != Mod::Empty; }
double bowReach(const Design& D) { double x = -1e9; for (int i = 0; i < D.count(); i++) if (D.type[i] != Mod::Empty) x = std::max(x, D.pos(i).x + D.cell / 2); return x; }
// The lock is a door people walk through: in the side of the middle body, where nothing stands before it, and well away from engines, guns and nozzles
static void lockOf(const Design& D, double lo, Rig& r) {
    static const struct { const char* n; double x; } DOOR[] = {{"DAGGER", 38}, {"MAGPIE", 41}, {"LONGBOW", -200}, {"CRANE", -65}, {"HERMIT", 6}, {"VULTURE", -130}, {"OX", 108}, {"MAMMOTH", 372}, {"HERON", 4}, {"HYENA", 200}};      // where people go in, if it is not amidships: not into a pod, a wheel, a barrel or a container
    double at = .08 * (r.bow - lo), firm = 45; for (auto& q : DOOR) if (D.name == q.n) at = q.x, firm = 400;
    const double c = D.cell, len = r.bow - lo, full = std::clamp(len / 300, .4, 1.); const int X = D.n[0], Y = D.n[1], Z = D.n[2]; double best = -1e9, most = 0;
    std::vector<double> skin(X * Z, -1e9); std::vector<char> bad(X * Z), mid(X * Z);         // seen from the left: how far out, whether it is a machine, whether the middle body reaches that far without a gap
    for (int x = 0; x < X; x++) for (int z = 0; z < Z; z++) for (int y = Y - 1; y >= 0; y--) if (Mod m = D.type[D.idx(x, y, z)]; m != Mod::Empty) {
        V3 p = D.pos(D.idx(x, y, z)); skin[x * Z + z] = p.y + c / 2; most = std::max(most, p.y + c / 2);
        bad[x * Z + z] = m == Mod::Engine || m == Mod::Rcs || m == Mod::Radiator || m == Mod::Turret || m == Mod::Launcher || m == Mod::Pd || m == Mod::Spinal || m == Mod::Ring;
        bool whole = true; for (int q = Y / 2; q <= y; q++) whole &= D.type[D.idx(x, q, z)] != Mod::Empty; mid[x * Z + z] = whole; break;
    }
    std::vector<V3> hot; for (int i = 0; i < D.count(); i++) if (D.type[i] == Mod::Engine) hot.push_back(D.pos(i));
    for (double f : {full, full * .8, full * .62, full * .48}) for (int x = 0; x < X; x++) for (int z = Z / 2 - 2; z <= Z / 2 + 1; z++) {
        const double top = skin[x * Z + z], px = (x + .5 - X / 2.) * c, pz = (z + .5 - Z / 2.) * c, R = 16 * f; if (!mid[x * Z + z] || bad[x * Z + z] || top <= 0) continue;
        int flat = 0, n = 0; bool clear = true, rests = true; const int k = int(std::ceil(R / c));
        for (int i = -k; i <= k && clear; i++) for (int j = -k; j <= k; j++) { double d = std::hypot(i, j) * c; if (d > R + c * .5) continue; int a = x + i, b = z + j; double s = a < 0 || b < 0 || a >= X || b >= Z ? -1e9 : skin[a * Z + b];
            if (s > top + c * .5) { clear = false; break; } if (d > 8 * f) continue; n++; flat += s > top - 1.5 * c; if (s > -1e8 && bad[a * Z + b]) rests = false; }
        if (!clear || !rests || flat < n * .7) continue;
        double off = 1e9; for (V3 h : hot) off = std::min(off, std::hypot(h.x - px, h.z - pz));
        double v = 60 * f / full - firm * std::abs(px - at) / len - std::abs(pz) / c - 40 * std::max(0., 1 - off / (R * 2.5)) + 10. * flat / n; if (v > best) best = v, r.port = {px, top, pz}, r.wide = f;
    }
}
std::shared_ptr<const Rig> rigOf(const std::shared_ptr<const Design>& d) {
    static std::vector<std::pair<std::weak_ptr<const Design>, std::shared_ptr<const Rig>>> known;
    std::erase_if(known, [](auto& k) { return k.first.expired(); });
    for (auto& k : known) if (k.first.lock() == d) return k.second;
    const Design& D = *d; auto r = std::make_shared<Rig>(); r->big = D.cell > 40; r->bow = bowReach(D); double c = D.cell; int engines = 0;
    for (size_t k = 0; k < D.modules.size(); k++) {
        auto& m = D.modules[k];
        if (m.type == Mod::Engine) { r->noz.push_back({m.center, {1, 0, 0}, D.spec.engine_n, int(k), 1}); engines++; }
        if (m.type != Mod::Rcs) continue;
        V3 o = std::abs(m.center.y) >= std::abs(m.center.z) ? V3{0, m.center.y < 0 ? -1. : 1., 0} : V3{0, 0, m.center.z < 0 ? -1. : 1.}, p = m.center;      // the pod sits on the skin, on the side it is nearest to
        double last = 0; for (double s = 0; s < 30 * c; s += c * .5) if (solid(D, m.center + o * s)) last = s;
        p = m.center + o * (last + c * .5); V3 side = cross({1, 0, 0}, o), dir[5] = {o, side, -side, {1, 0, 0}, {-1, 0, 0}};
        for (int i = 0; i < 5; i++) {                              // a nozzle only where its gas gets away
            bool free = true; if (i) for (double s = c; s < 14 * c; s += c * .5) free &= !solid(D, p + dir[i] * s + o * (c * .1)); if (free) r->noz.push_back({p, -dir[i], D.spec.rcs_n, int(k), 0});
        }
    }
    double w = 0; for (int i = 0; i < D.count(); i++) if (D.type[i] != Mod::Empty && D.pos(i).x > r->bow - 8 * c) w = std::max(w, std::abs(D.pos(i).y)); w = std::min(w * .7, 9 * c * .5);
    for (int i = 0; i < 4; i++) r->noz.push_back({{r->bow - 6 * c, i & 1 ? w : -w, i & 2 ? w : -w}, {-1, 0, 0}, .2 * D.spec.engine_n * engines, -1, 2});
    double lo = 1e9; for (int i = 0; i < D.count(); i++) if (D.type[i] != Mod::Empty) lo = std::min(lo, D.pos(i).x);
    if (!r->big) lockOf(D, lo, *r);                                  // the 8 km ship makes fast to nothing
    if (r->port.y > 0) { double far = 0; for (int i = 0; i < D.count(); i++) if (D.type[i] != Mod::Empty) far = std::max(far, D.pos(i).y + c / 2); r->boom = std::max(0., far - r->port.y - 100); }
    double reach = 0, best = -1e9; if (r->port.y <= 0) for (int i = 0; i < D.count(); i++) if (D.type[i] != Mod::Empty) reach = std::max(reach, D.pos(i).y + c / 2);
    if (r->port.y <= 0) for (int x = 0; x < D.n[0]; x++) {         // no such place: as far out as the hull goes near the middle, on something flat
        double top = -1e9, px = (x + .5 - D.n[0] / 2.) * c; if (px < lo * .75 || px > r->bow * .75) continue;
        for (int y = D.n[1] - 1; y >= 0; y--) { int z = D.n[2] / 2, i = D.idx(x, y, z); if (D.type[i] == Mod::Empty) continue; bool plain = D.type[i] != Mod::Radiator && D.type[i] != Mod::Engine && D.type[i] != Mod::Turret; if (plain) top = D.pos(i).y + c / 2; break; }
        if (top < 0 || reach - top > 105) continue;
        double v = top - .06 * std::abs(px); if (v > best) best = v, r->port = {px, top, 0};
    }
    for (int s = 0; s < 10; s++) for (int a = 0; a < 8; a++) {      // the outline: the furthest cell each way, slice by slice
        V3 n{0, std::cos(a * M_PI / 4), std::sin(a * M_PI / 4)}, q; double f = -1e9;
        for (int i = 0; i < D.count(); i++) if (D.type[i] != Mod::Empty) { V3 p = D.pos(i); int k = int((p.x - lo) / (r->bow - lo + 1) * 10); if (k == s && dot(p, n) > f) f = dot(p, n), q = p; }
        if (f > -1e8) r->pts.push_back(q + n * (c / 2));
    }
    known.push_back({d, r}); return r;
}

// ------------------------------------------------------------------ where the berth is
Q4 Dock::station() { return axisAngle({1, 0, 0}, .35) * axisAngle({0, -1, 0}, .2); }         // as space.gd draws it
Q4 Dock::frame() const { return station() * axisAngle({0, 0, 1}, berth * M_PI / 2); }
V3 Dock::zero() const { return at + rot(station(), {0, 0, DECK}); }
int Dock::nearest(V3 at, V3 ship) { V3 p = unrot(station(), ship - at); return int(std::lround(std::atan2(p.y, p.x) / (M_PI / 2)) + 4) % 4; }
double Dock::gate(const Ship& s) const { return 4750 + rig->bow - s.hull.com.x; }
V3 Dock::want(const Ship& s, double off, double out) const {
    if (rig->big) return {4400 + 2500 + rig->bow - s.hull.com.x, 0, 0};
    V3 p = rig->port - s.hull.com; return V3{cx + p.x + out, -WALL + rig->boom + off + p.y, -p.z};      // the ship lies with its bow to the station: its x and y are the berth's, backwards
}
static const Q4 NOSE_IN{0, 0, 0, 1};

// ------------------------------------------------------------------ the nozzles
// Least squares with every valve between shut and open. Small nozzles are cheap, the engines cost: they come in when the small ones have not enough.
void Dock::solve(const Ship& s, V3 F, V3 T, double drive, double help, int passes, V3& f, V3& t, bool pulse) {
    const Hull& h = s.hull; const auto& N = rig->noz; size_t n = N.size(); u.resize(n, 0); owed.resize(n, 0); double inv = 1 / h.mass; V3 L; for (int k = 0; k < 3; k++) L[k] = std::max(1., std::sqrt(h.inertia.m[k][k] * inv));      // each way of turning counts as much as it takes to stop it
     double all = h.efficiency(Mod::Engine);
    struct Col { double a[6], q; }; static thread_local std::vector<Col> A; A.assign(n, {}); double r[6] = {F.x * inv, F.y * inv * light, F.z * inv * light, T.x * inv / L.x * firm, T.y * inv / L.y * firm, T.z * inv / L.z * firm};
    double ask = 0; for (double x : r) ask += x * x;
    for (size_t i = 0; i < n; i++) {
        double e = s.blackout > 0 || !s.able() ? 0 : N[i].module >= 0 ? h.mods[N[i].module].working() ? h.mods[N[i].module].eff : 0 : all; V3 f = N[i].d * (N[i].f * e * (N[i].kind ? drive : help)), t = cross(N[i].p - h.com, f);
        Col& c = A[i]; for (int k = 0; k < 3; k++) c.a[k] = f[k] * inv * (k ? light : 1), c.a[k + 3] = t[k] * inv / L[k] * firm; for (double x : c.a) c.q += x * x;
        if (e <= 0 || ask < 1e-10) u[i] = 0; for (int k = 0; k < 6; k++) r[k] -= c.a[k] * u[i];
    }
    if (ask >= 1e-10) for (int pass = 0; pass < passes; pass++) for (size_t i = 0; i < n; i++) {
        const Col& c = A[i]; if (c.q <= 0) continue; double cost = c.q * (N[i].kind && !(odd && !rig->big) ? .15 : 2e-3), g = -cost * u[i]; for (int k = 0; k < 6; k++) g += c.a[k] * r[k];
        double v = std::clamp(u[i] + g / (c.q + cost), 0., 1.), d = v - u[i]; if (d == 0) continue; u[i] = v; for (int k = 0; k < 6; k++) r[k] -= c.a[k] * d;
    }
    f = t = {};
    for (size_t i = 0; i < n; i++) {
        double x = u[i]; if (!N[i].kind && x * help < .03) {                          // a valve cannot open by a hair: less than that is given in short puffs, as often as it takes
            const double least = .03 / std::max(help, 1e-9); double& o = owed[i]; o = pulse && x > 0 ? o + x : 0; x = 0; if (o >= least) x = least, o -= least;
        }
        for (int k = 0; k < 3; k++) f[k] += A[i].a[k] / (k ? light : 1) * x * h.mass, t[k] += A[i].a[k + 3] / firm * x * h.mass * L[k];
    }
}
void Dock::measure(Ship& s) {
    if (evenOf != s.hull.version || evenAt != s.push) {                          // engines that sit off the middle turn the ship as well: they give only as much as the small ones can hold against
        evenOf = s.hull.version; evenAt = s.push; auto was = u; const double l0 = light, f0 = firm; light = 1; firm = 6; V3 f, t;
        for (int k = 0; k < 2; k++) {
            double all = 0; for (auto& z : rig->noz) if (z.kind == k + 1) all += z.f * (z.module >= 0 ? s.hull.mods[z.module].working() ? s.hull.mods[z.module].eff : 0 : s.hull.efficiency(Mod::Engine)); all *= s.push; even[k] = 1;
            if (all > 0) { u.assign(rig->noz.size(), 0); solve(s, V3{k ? -all : all, 0, 0}, {}, s.push, help, 300, f, t); even[k] = std::clamp(std::abs(f.x) / all, .1, 1.); }
        }
        u = was; light = l0; firm = f0;
    }
    if (canOf == s.hull.version || rig->big) return;
    canOf = s.hull.version; light = firm = 1; auto keep = u; const auto& N = rig->noz; double all = 0; for (auto& z : N) if (!z.kind) all += z.f; all /= s.hull.mass; V3 f, t;
    for (int i = 0; i < WAYS; i++) {
        double x = i * 2 * M_PI / WAYS; V3 d{0, std::cos(x), std::sin(x)}; can[i] = 0;
        for (double k = .4; k > .004; k *= .75) { u.assign(N.size(), 0); solve(s, d * (all * k * s.hull.mass), {}, 0, 1, 300, f, t); V3 a = f * (1 / s.hull.mass), w = s.hull.invInertia * t; if (len(a - d * dot(a, d)) < .15 * all * k && dot(a, d) > .85 * all * k && len(w) * 30 < all * k) { can[i] = all * k; break; } }
    }
    u = keep; double two = 0, one = 0; for (int i = 0; i < WAYS; i++) two = std::max(two, std::min(can[i], can[(i + WAYS / 2) % WAYS])), one = std::max(one, can[i]); odd = two < .06 * one || one <= 0;
}
void Dock::order(Ship& s, V3 F, V3 T, double drive) {
    const Hull& h = s.hull; double inv = 1 / h.mass, thr = 0, ret = 0; int e = 0; V3 f, t; solve(s, F, T, drive, help, 60, f, t, true);
    for (size_t i = 0; i < u.size(); i++) { if (rig->noz[i].kind == 1) thr += u[i], e++; if (rig->noz[i].kind == 2) ret += u[i] / 4; }
    s.throttle = e ? thr / e : 0; s.retro = ret; V3 gyro = cross(s.w, h.inertia * s.w);
    s.acc += rot(s.q, f) * inv; s.w += h.invInertia * (t - gyro) * DT;
}

// ------------------------------------------------------------------ the pilot
void Dock::snap(Ship& s) {
    phase = rig->big ? Hold : Held; Q4 B = frame(); s.q = normq(B * NOSE_IN); V3 c = zero() + rot(B, want(s, 0, 0)); s.pos = c - rot(s.q, s.hull.com); s.vel = s.w = s.acc = {}; s.throttle = s.retro = 0; s.in.aim = s.lastAim = s.bow(); u.assign(rig->noz.size(), 0); t = 0;
}
void Dock::clear(Ship& s) {                                                       // outside the berth at once, where backing out would have brought us
    snap(s); V3 c = want(s, LANE, 0); c.x = gate(s); s.pos = zero() + rot(frame(), c) - rot(s.q, s.hull.com);
}
// ------------------------------------------------------------------ the way in
// How far a place is from the metal of the station, less than nothing inside it; berth axes. As make_harbour.py builds it; what turns counts as a disc, the other berths as full.
static double brick(V3 p, V3 m, V3 r) { V3 d{std::abs(p.x - m.x) - r.x, std::abs(p.y - m.y) - r.y, std::abs(p.z - m.z) - r.z}; return len(V3{std::max(d.x, 0.), std::max(d.y, 0.), std::max(d.z, 0.)}) + std::min(0., std::max({d.x, d.y, d.z})); }
static double drum(double r, double z, double R, double lo, double hi) { double a = r - R, b = std::max(lo - z, z - hi); return std::hypot(std::max(a, 0.), std::max(b, 0.)) + std::min(0., std::max(a, b)); }
double Dock::room(V3 p) const {
    const double r = std::hypot(p.x, p.y), z = p.z + DECK; double d = std::min({drum(r, z, 660, -4600, 4340), drum(r, z, 140, 4340, 5680), drum(r, z, 3480, -260, 330)});
    { const double k = std::sqrt(.5); V3 q{std::abs(p.x + p.y) * k, std::abs(p.x - p.y) * k, z + 3900}; d = std::min({d, brick(q, {1650, 0, 0}, {1250, 30, 580}), brick({q.y, q.x, q.z}, {1650, 0, 0}, {1250, 30, 580})}); }      // solar wings
    for (V3 q : {V3{-p.x, p.y, p.z}, V3{p.y, p.x, p.z}, V3{-p.y, p.x, p.z}}) d = std::min(d, brick(q, {2850, 0, 80}, {2430, 1040, 310}));
    for (int k : {-1, 1}) d = std::min(d, brick(p, {3400, k * 890., 0}, {960, 145, 170}));
    return std::min({d, brick(p, {1460, 0, 0}, {1040, 270, 120}), brick(p, {2500, 0, 0}, {135, 980, 215}), brick(p, {2340, 0, 220}, {125, 355, 170}), brick(p, {cx, -745, 0}, {20, 100, 20})});
}
// Does the ship fit there? lie: the way it lies, then the outline itself counts; without: whichever way
bool Dock::fits(V3 p, const Q4* lie, double m) const {
    return room(p) > reach + m || (lie && edge(p, *lie) >= m);
}
double Dock::edge(V3 p, Q4 lie) const { double d = 1e9; for (V3 a : rig->pts) d = std::min(d, room(p + rot(lie, a - mass))); return d; }
// Is this stretch free? lies: how the ship lies at its start, for one that begins between the arms: until there is room to turn it has to fit as it lies
bool Dock::clear(V3 c, V3 v, V3 e, V3 u, double T, const Q4* lies) const {
    V3 a = burn(e, v, u, T), j = (e * (-12 / T / T) + (v + u) * (6 / T)) * (1 / T); const int n = std::clamp(int((len(e) + len(v) * T * .3) / 150), 16, 90); const double wish = odd && !rig->big ? 70 : 12, tight = lies ? std::min(wish, edge(c, *lies) - 3) : wish;      // already closer than one likes: then no closer still
    for (int i = 1; i <= n; i++) { double t = T * i / n; V3 p = c + v * t + a * (t * t / 2) + j * (t * t * t / 6); if (fits(p, nullptr, wish + 48)) { lies = nullptr; continue; } if (!lies || !fits(p, lies, tight)) return false; }
    return true;
}
// Straight on to the collar from c: free as far as `from` lying any way, then with the bow to the hub
bool Dock::lane(V3 c, V3 to, double from, double least) const {
    V3 e = to - c; const double l = len(e); const int n = std::clamp(int(l / 60), 4, 60);
    for (int i = 0; i <= n; i++) { double x = l * i / n; if (!fits(c + e * (double(i) / n), x < from ? nullptr : &NOSE_IN, x < from ? 40 : x < 150 ? std::min(least, 10.) : 10)) return false; }
    return true;
}
// How fast one may still be x before the place, where a is what can brake; and how long it takes from there
static double pace(double x, double a, double most) { return std::min({most, std::sqrt(1.4 * a * x), x * .4}); }
static double glide(double x, double a, double most) { double t = 0; for (double h = x; h > 10; h *= .8) t += h * .2 / pace(h * .9, a, most); return t; }
static double along(V3 d, V3 a) { return 1 / std::max(1e-9, std::abs(d.x) / a.x + std::abs(d.y) / a.y + std::abs(d.z) / a.z); }
static double spin(double x, double al, double cap) { double k = .6 * al; return x < cap * cap / k ? 2 * std::sqrt(x / k) : x / cap + cap / k; }      // how long the pilot needs to turn by x and stop
// Every way is flown on paper, with what the engines can do, and the quickest that keeps clear of the metal is taken. The last stretch may come from any side at all; only if
// nothing leads there in one burn does the way go by a point beside, above or below the station. weak: how hard the ship brakes along each axis of the berth while it glides in.
void Dock::chart(V3 c, V3 v, Q4 q, V3 goal, double A, double al, V3 weak) {
    shut = false; const double B = .32 * A, cap = rig->big ? .045 : .3; const bool big = rig->big; const V3 bow = rot(q, {1, 0, 0}); auto swing = [&](V3 x, V3 y) { double l = len(x) * len(y); return l < 1e-9 ? 0 : spin(std::acos(std::min(1., std::abs(dot(x, y)) / l)), al, cap); };      // from pushing along x to pushing along y, bow or stern first
    auto lay = [](V3 a, V3 lie) { return dot(a, lie) < 0 ? -a : a; };      // which way the bow points while the ship pushes along a: the end that was nearer
    auto end = [&](V3 e, V3 v0, V3 v1, double T) { return e * (-6 / T / T) + (v0 * 2 + v1 * 4) * (1 / T); };
    auto time = [&](V3 e, V3 v0, V3 v1, V3 lie) { for (double T = 6; T < 900; T *= 1.07) { V3 a = burn(e, v0, v1, T), z = end(e, v0, v1, T); double la = len(a), lz = len(z); if (std::max(la, lz) > A * (.32 + .53 * std::clamp((T - 45) / 60, 0., 1.))) continue; if (T > 1.3 * swing(a, z) * std::min(1., 4 * std::min(la, lz) / B) + 1.4 * swing(lie, a)) return T; } return 900.; };
    auto swung = [&](V3 e, V3 v0, V3 v1, double T, V3 lie) { V3 a = lay(end(e, v0, v1, T), lay(burn(e, v0, v1, T), lie)); double l = len(a); return 1 + (l < 1e-9 ? 0 : spin(std::acos(std::clamp(-a.x / l, -1., 1.)), al, cap)); };      // after the burn the bow comes round while the ship drifts in: the burn ends that much further out
    struct Door { V3 p, v; double D, rest; }; std::vector<Door> doors; struct Way { double k; Leg a, b; int door; bool two; }; std::vector<Way> all;
    auto last = [&](const Door& d, V3 from, V3 v0, V3 lie, Leg& g) { g = {d.p, d.v, 0}; double T = time(g.p - from, v0, g.v, lie), late = swung(g.p - from, v0, g.v, T, lie); g.p = d.p - d.v * late; g.T = time(g.p - from, v0, g.v, lie); return late; };
    auto turns = [&](const Leg& g, const Door& d) { V3 e = d.p - g.p; int n = std::clamp(int(len(e) / 100), 1, 40); for (int i = 0; i <= n; i++) if (!fits(g.p + e * (double(i) / n), nullptr, 40)) return false; return true; };
    std::vector<V3> dir; dir.push_back(norm(c - goal, {1, 0, 0})); for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) if (x || y || z) dir.push_back(norm(V3{double(x), double(y), double(z)}));
    for (V3 d : dir) for (double D : big ? std::initializer_list<double>{1200, 2500, 6000, 12000} : std::initializer_list<double>{150, 300, 600, 1200, 2400}) {
        if (hurt && !big && D < 1200) continue;
        const double a = along(d, weak), V = pace(D, a, 130); Door o{goal + d * D, d * -V, D, glide(D, a, 130)}; if (lane(o.p, goal, 0)) doors.push_back(o);
    }
    for (size_t i = 0; i < doors.size(); i++) { Leg g; double late = last(doors[i], c, v, bow, g); all.push_back({g.T + late + doors[i].rest, g, {}, int(i), false}); }
    auto pick = [&] {
        std::sort(all.begin(), all.end(), [](auto& x, auto& y) { return x.k < y.k; }); way.clear();
        for (auto& w : all) { const Leg& g = w.two ? w.b : w.a; if (w.two ? clear(c, v, w.a.p - c, w.a.v, w.a.T, &q) && clear(w.a.p, w.a.v, g.p - w.a.p, g.v, g.T, nullptr) && turns(g, doors[w.door]) : clear(c, v, g.p - c, g.v, g.T, &q) && turns(g, doors[w.door])) { way.push_back(w.a); if (w.two) way.push_back(w.b); safe = doors[w.door].D; return true; } }
        return false;
    };
    if (!pick()) {
        std::vector<size_t> best; for (auto& w : all) if (best.size() < 7) best.push_back(w.door); all.clear(); const double wide = 4600 + reach * 1.2; double top = 1e18;
        // the doors first that lie furthest apart in time are of no use: the quickest few, and the same few directions straight up, down and out
        for (size_t i = 0; i < doors.size(); i++) if (doors[i].D == (big ? 2500 : 600) && (std::abs(doors[i].v.x) < 1e-6 || std::abs(doors[i].v.z) < 1e-6) && std::abs(doors[i].v.y) < 1e-6 && std::find(best.begin(), best.end(), i) == best.end()) best.push_back(i);
        for (int f = 0; f < 12; f++) for (double z : {600 + reach, -DECK, -DECK * 2 - 5200.}) for (double R : {wide, wide * 1.5}) for (double V : {120., 350.}) for (size_t i : best) {
            double x = f * M_PI / 6; V3 p{std::cos(x) * R, std::sin(x) * R, z}, u = norm(norm(p - c) + norm(doors[i].p - p)) * V; double T1 = time(p - c, v, u, bow); if (T1 >= top) continue;
            V3 lie = lay(end(p - c, v, u, T1), lay(burn(p - c, v, u, T1), bow)); Leg g; double late = last(doors[i], p, u, lie, g); g.T *= 1.3; double k = T1 + g.T + late + doors[i].rest; all.push_back({k, {p, u, T1}, g, int(i), true}); top = std::min(top, k * 1.25);
        }
        if (!pick()) {      // shut in: away from the metal first, then we see
            V3 n; const double h = 5, r0 = room(c); for (int k = 0; k < 3; k++) { V3 q = c; q[k] += h; n[k] = room(q) - r0; } n = norm(n, {0, 0, 1}); way = {{c + n * (reach + 300), {}, 0}}; way[0].T = time(way[0].p - c, v, {}, bow); safe = 0; shut = true;
        }
    }
    left = way[0].T;
}
// How far the engines open while the bow is still off by an. Pushing with it far off turns the way the ship should point as fast as the ship turns: it never got there and flew off.
// They push along the bow only; asked for the rest too, the small nozzles would push aside instead of turning the ship.
constexpr double GO = .95, ST = .8, TR = .95;      // of all the thrust there is: planned with on the way out, planned with against it, counted on when a plan is tried out
static double open(double an) { return std::clamp((.6 - an) / .35, 0., 1.); }
static double apart(V3 a, V3 b) { return std::acos(std::clamp(dot(a, b), -1., 1.)); }
// The long way in the least time: all there is one way, round, then all there is the other way. How long each lasts settles both pushes; they are worked out anew all the time from
// where she really is, so that a late turn is made up for. h.nose: where the bow should be, ahead of what is pushed now
static void both(V3 e, V3 v, V3 u, double t1, double gap, double t2, double T, V3& p, V3& q) { const V3 d = u - v; p = (e - v * T - d * (t2 / 2)) * (1 / (t1 / 2 + gap + t2 / 2)); q = (d - p) * (1 / t2); p = p * (1 / t1); }
V3 Dock::pull(Haul& h, V3 c, V3 v, V3 bow, double Af, double Ab, double al) const {
    const double T = std::max(h.T, 1.5), A1 = h.stop == 2 ? Af : Ab, sg = h.stop == 2 ? 1. : -1.; const V3 e = h.g - c; if (T < 4) { h.brk = h.down = true; const V3 a = (h.v - v) * (1 / T); const double l = len(a); h.nose = l > 2 ? a * (sg / l) : bow; return a; }      // the last seconds are for the speed
    if (T - h.turn < .6) h.brk = true;
    if (!h.brk) {
        V3 a, z; const double A0 = h.go == 2 ? Af : Ab;
        for (int k = 0; k < 3; k++) {                                                             // fallen behind: later there, never faster than what can be stopped again
            const double t1 = std::min(h.T, h.from) - h.turn; both(e, v, h.v, t1, h.turn - h.rest, h.rest, h.T, a, z); if (t1 < 1) break;
            const double more = h.rest * std::clamp(len(z) / (ST * A1) - 1, 0., .1), on = t1 * std::clamp(len(a) / A0 - 1, 0., .1); if (more + on < .01) break; h.rest += more; h.turn += more; h.from += more + on; h.T += more + on;
        }
        const double l = len(a); h.nose = l > 1e-3 ? a * ((h.go == 2 ? 1. : -1.) / l) : bow; return a;
    }
    if (!h.down) {                                                                                // round, and waiting for the moment
        const double wait = std::max(0., T - h.rest); const V3 a = burn(e - v * wait, v, h.v, std::min(T, h.rest)), m = v + h.v; h.nose = norm(a, bow) * sg; const double t = std::max(4.5, 2 * dot(e, m) / std::max(1., dot(m, m)));
const V3 one = burn(e, v, h.v, t), two = e * (-6 / t / t) + (v * 2 + h.v * 4) * (1 / t); const double most = std::max(len(one), len(two));      // the same push from now to the end: right only when she comes straight in
        const bool straight = dot(e, m) > 0 && most > .94 * ST * A1 && most < 1.04 * ST * A1; if (straight || wait <= 0) { h.down = true; if (straight) h.T = t; return pull(h, c, v, bow, Af, Ab, al); } return a * .01;
    }
    const V3 a = burn(e, v, h.v, T); const double l = len(a); h.nose = l > .03 * std::min(Af, Ab) ? a * (sg / l) : bow; return a;
}
double Dock::fit(Haul& h, V3 c, V3 v, V3 bow, double Af, double Ab, double al, double T) const {      // the least that has to be pushed, as a part of what there is, to be there in T
    const double cap = rig->big ? .045 : .3, A0 = h.go == 2 ? Af : Ab, A1 = h.stop == 2 ? Af : Ab, g0 = h.go == 2 ? 1 : -1, g1 = h.stop == 2 ? 1 : -1; const V3 e = h.g - c; double low = 1e9; V3 p, q;
    for (int i = 1; i < 14; i++) {
        const double t2 = T * i / 14; double gap = 0, first = 0, t1 = T - t2;
        for (int k = 0; k < 3 && t1 > .6; k++) { both(e, v, h.v, t1, gap, t2, t1 + gap + t2 + first, p, q); if (k == 2) break; const V3 np = norm(p) * g0; gap = spin(apart(np, norm(q) * g1), al, cap); first = spin(apart(bow, np), al, cap) * .8; t1 = T - t2 - gap - first; }
        if (t1 <= .6) continue; const double k = std::max(len(p) / (GO * A0), len(q) / (ST * A1)); if (k < low) low = k, h.from = T - first, h.turn = t2 + gap, h.rest = t2;
    }
    return low;
}
double Dock::trial(Haul h, V3 c, V3 v, V3 bow, double Af, double Ab, double al, double free, bool way) const {
    const double S = .25, cap = rig->big ? .045 : .3; double w = 0, all = 0;
    for (; h.T > 1; h.T -= S, all += S) {
        if (all > 900) return 1e9;
        const V3 a = pull(h, c, v, bow, Af, Ab, al); const double an = apart(bow, h.nose), f = h.brk && !way ? TR : 1; w = std::min({w + al * .8 * S, cap, std::sqrt(al * an), an * .8});
        if (an > 1e-4) { V3 x = cross(bow, h.nose); bow = rot(axisAngle(len(x) > 1e-9 ? x : cross(bow, std::abs(bow.z) < .9 ? V3{0, 0, 1} : V3{1, 0, 0}), std::min(an, w * S)), bow); }
        const double k = dot(bow, a), off = apart(bow, norm(a) * (k < 0 ? -1. : 1.)); v += bow * (std::clamp(k, -Ab * f, Af * f) * open(off) * S); c += v * S;
        if (len(c) < 16000 && !fits(c, nullptr, free)) return 2e9;
    }
    const double miss = len(h.g - c), fast = len(v - h.v); return miss > (way ? 2500 : 1200) || fast > (way ? 260 : 140) ? 1e9 : all + miss / 200 + fast / (.3 * std::min(Af, Ab));
}
bool Dock::mend(V3 c, V3 v, V3 bow, double Af, double Ab, double al, double free) {      // it no longer fits: the same way with new times, before everything is thrown over
    Haul h = haul; h.brk = h.down = false; for (double T = std::max(8., haul.T * .8); T < haul.T * 1.6 + 10; T *= 1.06) if (fit(h, c, v, bow, Af, Ab, al, T) <= 1) { h.T = T; if (trial(h, c, v, bow, Af, Ab, al, free) < 5e8) { haul = h; return true; } }
    return false;
}
bool Dock::plan(V3 c, V3 v, V3 bow, V3 goal, double Af, double Ab, double al) {
    double best = 1e8; const V3 out = norm(c - goal); haul.on = false; if (Af < 1 && Ab < 1) return false;
    for (double D : {6000., 9000., 14000.}) { const V3 g = goal + out * (D + reach); if (!fits(g, nullptr, 300) || len(c - goal) < (D + reach) * 1.5) continue;
        for (int go : {2, 3}) for (int stop : {2, 3}) {
            const double A0 = go == 2 ? Af : Ab, A1 = stop == 2 ? Af : Ab; if (A0 < 1 || A1 < 1) continue; Haul h; h.g = g; h.v = out * -(rig->big ? 150. : 350.); h.go = go; h.stop = stop; h.on = true; const V3 e = g - c; int tries_ = rig->big ? 18 : 8;
            for (double T = std::max(8., len(h.v - v) / std::max(A0, A1)), was = 0; T < 900 && T + D / len(h.v) < best && tries_; T *= 1.08) {
                if (fit(h, c, v, bow, Af, Ab, al, T) > 1) { was = T; continue; }
                if (was) { double lo = was, hi = T; for (int k = 0; k < 4; k++) { const double m = (lo + hi) / 2; if (fit(h, c, v, bow, Af, Ab, al, m) > 1) lo = m; else hi = m; } T = hi; fit(h, c, v, bow, Af, Ab, al, T); was = 0; }
                h.T = T; tries_--; const double t = trial(h, c, v, bow, Af, Ab, al, odd && !rig->big ? 600 : 250) + D / len(h.v); if (t < best) { best = t; haul = h; } if (t < 1e8) break;
            }
        } }
    left = best; return haul.on;
}
bool Dock::nigh(const Ship& s, double k) const {
    if (rig->big) return false;
    const Q4 B = frame(); V3 c = unrot(B, s.pos + rot(s.q, s.hull.com) - zero()), e = want(s, LANE, 0) - c; return len(e) < 1800 * k && len(s.vel) < 150 * k;
}
void Dock::take(Ship& s, bool on) {
    push = {}; stop = halting = rest = false;
    if (!on) { if (phase == Fly || phase == Hand) { if (phase == Hand && std::abs(togo.x) < 5 && std::abs(togo.z) < 5 && gap > 3) phase = Slide, t = 0, hand = false; else approach(); } return; }
    if (phase == Pull || phase == Held || phase == Hold || phase == Leave || phase == Hand || phase == Fly) return;
    hand = true; t = 0; phase = (phase >= Line && phase <= Touch) || nigh(s, 1) ? Hand : Fly;
}
void Dock::guide(Ship& s) {
    t += DT; all += DT; u.assign(rig->noz.size(), 0); const Q4 B = frame(), Bi{B.w, -B.x, -B.y, -B.z}, q = normq(Bi * s.q); V3 c = unrot(B, s.pos + rot(s.q, s.hull.com) - zero());
    Q4 e = Q4{q.w, -q.x, -q.y, -q.z} * NOSE_IN; tilt = 2 * std::atan2(std::sqrt(e.x * e.x + e.y * e.y + e.z * e.z), std::abs(e.w)) * 180 / M_PI; gap = (c + rot(q, rig->port - s.hull.com)).y + WALL - rig->boom;
    togo = unrot(q, want(s, 0, 0) - c); rate = unrot(s.q, s.vel); if (stop) s.in.brake = true, s.in.throttle = 0; if (nigh(s, 1)) phase = Hand, t = 0;
}
// With nozzles on one side only: everything but turning is done by the engines
void Dock::oddLine(const Ship& s, V3 c, V3 v, Q4 q, Q4& face, V3& a) {
    double out = 0; for (V3 p : rig->pts) out = std::max(out, p.y - rig->port.y); const double lane = std::clamp(out + 14, 20., LANE);      // no further off than what sticks out beyond the lock needs: the last bit takes long
    const V3 in = want(s, lane, 0), bow = rot(q, {1, 0, 0}); a = {}; face = NOSE_IN;
    auto point = [&](V3 n) { V3 x = cross({-1, 0, 0}, n); double sn = len(x), an = std::atan2(sn, -n.x); return an > 1e-6 && sn > 1e-9 ? normq(axisAngle(x, an) * NOSE_IN) : NOSE_IN; };      // always the same way round, so that no roll is left over
    if (leg == 0) {                                                              // before the berth: turn, push, turn back, until it lies in line
        V3 e = in + V3{3600, 0, 0} - c; const double d = std::max(len(e), 1e-6); V3 dv = e * (std::min({120., std::sqrt(d) * 1.4, d * .03}) / d) - v; const double k = len(dv), much = len(dv + v);
        if (k > std::max(4., .3 * much)) { if (!burning) still = dv.x < 0 ? 2 : 3; burning = true; } if (k < std::max(.8, .05 * much)) burning = false;
        if (burning) { if (std::abs(dv.x) > .5 * k) still = dv.x < 0 ? 2 : 3; const double end = still == 2 ? 1 : -1; V3 n = dv * (end / std::max(k, 1e-6)); face = point(n); const double g = dot(bow, dv); if (dot(bow, n) > .96) a = bow * (g * .9); }
        if (std::hypot(e.y, e.z) < 200 && std::hypot(v.y, v.z) < 6 && e.x < 900 && e.x > -2500 && std::abs(v.x) < 60 && (!burning || k < 12)) leg = 1;
        return;
    }
    // along the line of the berth, in and out: whatever pushes or brakes there is tilted a little to where the ship should be. In between the arms only when it lies in line.
    const double ly = in.y - c.y, lz = in.z + miss - c.z, wide = std::hypot(ly, lz), drift = std::hypot(v.y, v.z), far = c.x - in.x; const bool inside = far < 1250;
    if (leg == 1 && !inside && far < 1900 && far > 1500 && (wide > 70 || drift > 3.5 || tilt > 16)) leg = 2;
    const double X = in.x + (leg == 1 ? 0 : 2800), d = X - c.x, m = std::abs(d); const double vx = std::copysign(std::min({55., std::sqrt(1.6 * m) * .95, m * .4}), d); double ax = std::clamp((vx - v.x) * .5, -1.5, 1.5); const double ship = -ax;
    double ay = .0025 * ly - .09 * v.y, az = .0025 * lz - .09 * v.z; if (leg == 1 && m < 170) ay = m < 45 && v.y < -.4 ? 0 : (-.8 - v.y) * .3;
    double ty = 0, tz = 0; const double most = inside ? .1 : .25; if (std::abs(ship) > .25) ty = std::clamp(ay / ship, -most, most), tz = std::clamp(az / ship, -most, most);
    face = point(norm(V3{-1, ty, tz})); a = bow * ship;
    if (leg == 2 && m < 40) leg = 1;
    if (leg == 1 && m < 3 && std::abs(v.x) < .6) { const double off = v.y < -.3 ? c.z + v.z * (lane / -v.y) - in.z : 0; if (v.y < -.3 && std::abs(v.z) < .15 && std::abs(off) < 5) phase = Slide, t = 0; else leg = 2, miss = std::clamp(miss - off, -12., 12.); }      // that far off at the collar: next time it aims as much to the other side
}
void Dock::step(Ship& s, World& w) {
    const Hull& h = s.hull; t += DT; all += DT; bump *= .9; s.in.throttle = 0; s.in.brake = s.in.match = s.in.gun = s.in.manual = false; s.acc = {}; s.aimRate = {}; s.gunErr = -1; s.gunDir = s.bow(); s.dashT = 0; auto go = [&](int p) { phase = p; t = 0; };
    if (phase == Held) { double k = t; snap(s); t = k; gap = tilt = 0; togo = rate = {}; return; }
    const Q4 B = frame(), Bi{B.w, -B.x, -B.y, -B.z}; Q4 q = normq(Bi * s.q); V3 O = zero(), c = unrot(B, s.pos + rot(s.q, h.com) - O), v = unrot(B, s.vel), wantAt; Q4 face = NOSE_IN;
    if (len(mass - h.com) > 1 || reach == 0) { mass = h.com; reach = 0; for (V3 p : rig->pts) reach = std::max(reach, len(p - mass)); }
    // what the hull can do, with a margin for doing several things at once
    double fore = 0, aft = 0, way4[4] = {}; V3 tq, qt;
    for (size_t i = 0; i < rig->noz.size(); i++) {
        auto& N = rig->noz[i]; double f = N.f * (N.module >= 0 ? h.mods[N.module].working() ? h.mods[N.module].eff : 0 : h.efficiency(Mod::Engine)) / h.mass; if (N.kind == 1) fore += f; else if (N.kind == 2) aft += f;
        if (N.kind) continue;
        for (int k = 0; k < 4; k++) way4[k] += f * std::max(0., (k < 2 ? N.d.y : N.d.z) * (k & 1 ? -1 : 1)); V3 x = cross(N.p - h.com, N.d) * (f * h.mass); for (int k = 0; k < 3; k++) tq[k] += std::max(0., x[k]), qt[k] += std::max(0., -x[k]);
    }
    const double side = std::min(way4[0], way4[1]), up = std::min(way4[2], way4[3]); for (int k = 0; k < 3; k++) tq[k] = std::min(tq[k], qt[k]);       // the weaker way counts: some may be shot away or switched off
    double lat = std::max(.01, .5 * std::min(side, up)), al = .5 * std::min({tq.x / h.inertia.m[0][0], tq.y / h.inertia.m[1][1], tq.z / h.inertia.m[2][2]}); al = std::max(al, 1e-5);
    // where nobody fights the drive helps the small nozzles as it helps the engines: each pushes harder, where it sits and the way it points
    help = s.push <= 1.01 ? 1 : rig->big ? std::clamp(.005 / al, 1., 32.) : phase <= Line || halting ? std::clamp(.06 / al, 1., std::max(2., s.push)) : std::clamp(.022 / al, 1., 9.); lat *= help; al *= help; fore = std::max(.02, fore * .6); aft = std::max(.02, aft * .6);
    double laty = lat, latz = lat; measure(s); if (!rig->big) { laty = std::clamp(.8 * help * std::min(can[0], can[WAYS / 2]), .02, std::max(.02, lat)); latz = std::clamp(.8 * help * std::min(can[WAYS / 4], can[WAYS * 3 / 4]), .02, std::max(.02, lat)); }      // what is really there, not the sum of all
    double drive = 1; V3 vw, plain; const int phase0 = phase; const bool single = odd && !rig->big; auto ease = [](double e, double a, double most) { double m = std::min({most, std::sqrt(2 * .5 * a * std::abs(e)), std::abs(e) * .35}); return e < 0 ? -m : m; };
    auto hold = [&](V3 to, V3 most) { V3 e = to - c; vw = {ease(e.x, std::min(aft, phase == Line || phase == Back ? 16. : 8.), most.x), ease(e.y, laty, most.y), ease(e.z, latz, most.z)}; };
    V3 pr = c + rot(q, rig->port - h.com); gap = pr.y + WALL - rig->boom;                    // the lock of the ship before the collar
    V3 pv = v + rot(q, cross(s.w, rig->port - h.com)), off{pr.x - cx, 0, pr.z}; double loose = std::hypot(off.x, off.z), slip = std::hypot(pv.x, pv.z);
    V3 er; { Q4 e = Q4{q.w, -q.x, -q.y, -q.z} * NOSE_IN; if (e.w < 0) e = {-e.w, -e.x, -e.y, -e.z}; double a = 2 * std::atan2(std::sqrt(e.x * e.x + e.y * e.y + e.z * e.z), e.w); tilt = a * 180 / M_PI; }
    switch (phase) {
    case Far: case Hold: {
        double roll = 0, one = 0; if (!rig->big) for (int i = 0; i < WAYS; i++) roll = std::max(roll, std::min(can[i], can[(i + WAYS / 2) % WAYS])), one = std::max(one, can[i]);      // a side without nozzles: the ship can roll another one there
        roll = .5 * help * std::max(roll, one * .3);
        const V3 to = want(s, rig->big ? 0 : LANE, 0) + V3{!rig->big && odd ? 1800. : 0., 0, 0}, weak = !rig->big && odd ? V3{1.5, 1.5, 1.5} : V3{std::min(aft * std::min(s.push, 3.), 16.), std::max(laty, roll), std::max(latz, roll)}; wantAt = to; V3 e = to - c; const double l = len(e), ways = spin(tilt * M_PI / 180, al, rig->big ? .045 : .3) + 2;
        if (phase == Far && !fin) {
            drive = s.push; const double A = 1.15 * std::min(fore, aft) * s.push; V3 bow = rot(q, {1, 0, 0}), burnt; left -= DT;
            // from here straight in, with the small ones? The speed must be one that can be stopped, and nothing in between
            const double Af = fore / .6 * s.push * .97 * even[0], Ab = aft / .6 * s.push * .97 * even[1];
            if (single && w.tick % 20 == 0 && !haul.on && l < 16000 && len(v) < 400) {      // the way before the berth is free: there by turning and pushing
                bool open = true; const V3 halt = c + v * 6; for (int i = 0; i <= 30; i++) open &= fits(c + (halt - c) * (i / 30.), &q, std::min(100., edge(c, q) - 3)) && fits(halt + (to - halt) * (i / 30.), nullptr, 60);
                if (open) { way.clear(); go(Line); leg = 0; burning = false; oddLine(s, c, v, q, face, plain); wantAt = to; break; }
            }
            if (!haul.on && (l > 30000 || len(v) > 900)) {                                         // far out only the long haul will do: the short ways below would swing past for ever
                if (w.tick % 20 == 0) { way.clear(); if (plan(c, v, bow, to, Af, Ab, al)) again = 0; }
                if (!haul.on && len(v) > 300) {                                  // no way from here at this speed: stop first, then look again
                    if (std::abs(dot(bow, v)) > .2 * len(v)) still = dot(bow, v) > 0 ? 3 : 2; if (Af > 2 * Ab) still = 2; else if (Ab > 2 * Af) still = 3;
                    burnt = v * (-(still == 2 ? Af : Ab) / len(v)); V3 nose = norm(burnt) * (still == 2 ? 1. : -1.), x = cross(bow, nose); const double sn = len(x), an = std::atan2(sn, dot(bow, nose));
                    face = an > 1e-6 ? normq(axisAngle(sn > 1e-9 ? x : rot(q, {0, 0, 1}), an) * q) : q; vw = v + bow * (dot(bow, burnt) * open(an) / 1.5); break;
                }
            }
            if (!haul.on && way.empty() && l > 14000 && l < 30000 && again < 3 && plan(c, v, bow, to, Af, Ab, al)) {
                again = 0; { const double T = left + (rig->big ? 0 : 15); chart(c, v, q, to, A, al, weak); double all = safe / 110; for (auto& g : way) all += g.T; if (all < T) haul.on = false, again = 1; else way.clear(); }      // near by, or turning slowly, one gentle burn may be there sooner
            }
            if (haul.on) {
                const V3 g = haul.g - c; const double d = len(g);
                if (haul.T < 1 || d < 400 || (w.tick % 60 == 0 && haul.T > 6 && trial(haul, c, v, bow, Af, Ab, al, single ? 150 : 40, true) > 5e8 && !mend(c, v, bow, Af, Ab, al, single ? 150 : 40) && !plan(c, v, bow, to, Af, Ab, al))) haul.on = false, again = 0;
                else {
                    burnt = pull(haul, c, v, bow, Af, Ab, al); haul.T -= DT; const V3 nose = haul.nose, x = cross(bow, nose); const double sn = len(x), an = std::atan2(sn, dot(bow, nose)), k = dot(bow, burnt); still = haul.brk ? haul.stop : haul.go;
                    face = an > 1e-6 ? normq(axisAngle(sn > 1e-9 ? x : rot(q, {0, 0, 1}), an) * q) : q; vw = v + bow * (k * open(apart(bow, norm(burnt) * (k < 0 ? -1. : 1.))) / 1.5); break;
                }
            }
            const double LATE = std::clamp(spin(1.57, al, .3) * .8, 6., 11.);
            bool flown = false; const double here = std::min(10., edge(c, q) - 3);
            auto simple = [&] {
                if (rig->big) return l < (flown ? 24000 : 6000) && len(v) < 160 && ((flown && again > 1) || (dot(v, e) > -.1 * l * len(v) && len(v) * ways < l));
                if (l > (flown || again > 3 ? 20000 : again < 2 ? 900 : 3500) || len(v) > 220) return false;
                const double sp = len(v), a = along(v * (1 / std::max(sp, 1e-6)), weak); const V3 halt = c + v * (sp / a * .6); if (l < 900 && sp < 60 && lane(c, to, 0, here)) { safe = 0; return true; }      // already there: whatever it still runs into, a way round would not help
                if (len(to - halt) > l + 100) return false;      // where it comes to rest, braking at once
                const double turn = tilt > 8 ? std::min(l, std::max(sp, .5 * pace(l, along(e * (1 / std::max(l, 1e-6)), weak), 130)) * ways) : 0; safe = tilt > 8 ? std::max(0., l - turn) : 0;
                for (int i = 0; i <= 12; i++) if (!fits(c + (halt - c) * (i / 12.), &q, here)) return false;
                return lane(halt, to, turn, here) || (turn > 0 && lane(halt, to, 0, here));
            };
            if (!rig->big && !shut && w.tick % 6 == 0 && len(v) > 40) {          // whatever the plan says: metal within what it takes to turn and stop from here
                const double sp = len(v), off = dot(bow, v) / sp; const bool front = off > 0 ? Af < 2 * Ab : Ab > 2 * Af; const double B = .8 * (front ? Ab : Af), S = sp * spin(std::max(0., std::acos(std::clamp(front ? off : -off, -1., 1.)) - .3), al, .3) + sp * sp / (2 * B);
                for (int i = 1; i <= 12 && !shut; i++) shut = !fits(c + v * (S * i / 12 / sp), &q, 0);
            }
            if (again > 5) shut = true;                                          // one way after the other, and the ship only swings to and fro
            if (shut && len(v) > 30) {                                           // no way past the metal at this speed: all there is against it first, then look again
                if (!halt) { halt = dot(bow, v) > 0 ? 3 : 2; if (Af > 2 * Ab) halt = 2; else if (Ab > 2 * Af) halt = 3; } still = halt; burnt = v * (-(still == 2 ? Af : Ab) / len(v));
                if (w.tick % 20 == 0) {                                          // the line to where she stops runs into metal: aside, the way that takes the least
                    dodge = {}; const double sp = len(v), stop = sp * sp / (1.8 * std::max(Af, Ab)) + sp; const V3 f = v * (1 / sp), x = norm(cross(f, std::abs(f.z) < .8 ? V3{0, 0, 1} : V3{1, 0, 0})), y = cross(f, x);
                    auto clear = [&](V3 off) { for (int i = 1; i <= 24; i++) { const V3 p = c + f * (stop * i / 24) + off * std::min(1., i / 8.); if (len(p) < 9000 && !fits(p, &q, len(off) > 1 ? 60 : 0)) return false; } return true; };
                    if (sp > 450 && !clear({})) for (double d = 300; d < 6000 && len(dodge) < .5; d *= 1.5) for (int i = 0; i < 12; i++) { const V3 n = x * std::cos(i * .5236) + y * std::sin(i * .5236); if (clear(n * d)) { dodge = n; break; } }
                }
                if (len(dodge) > .5) burnt = norm(dodge - v * (.35 / len(v))) * (still == 2 ? Af : Ab); const V3 nose = burnt * ((still == 2 ? 1. : -1.) / len(burnt)), x = cross(bow, nose); const double sn = len(x), an = std::atan2(sn, dot(bow, nose));
                face = an > 1e-6 ? normq(axisAngle(sn > 1e-9 ? x : rot(q, {0, 0, 1}), an) * q) : q; vw = v + bow * (dot(bow, burnt) * open(an) / 1.5); way.clear(); left = 0; break;
            }
            halt = 0; dodge = {}; if (shut) shut = false, again = std::min(again, 1), way.clear(), flown = false;
            if (way.size() && left < 1.5) { way.erase(way.begin()); if (way.size()) left = way[0].T; else flown = true; }
            if (way.empty() || (w.tick % 20 == 0 && way.size() == 1 && l < 900 && left > 3)) { if (const double keep = safe; simple()) { way.clear(); if (rig->big) fin = true; else { go(Line); lean = 0; wantAt = to; hold(to, {130, 45, 45}); break; } } else safe = keep; }
            if (!fin) {
                if (way.size()) { burnt = burn(way[0].p - c, v, way[0].v, left); over = len(burnt) > 1.3 * A ? over + DT : 0; }
                if (way.empty() || (over > .5 && left > 4) || (w.tick % 30 == 0 && left > 6 && !clear(c, v, way[0].p - c, way[0].v, left, &q))) { int pods = 0, well = 0; for (auto& N : rig->noz) if (!N.kind) pods++, well += h.mods[N.module].working() && h.mods[N.module].eff > .5; hurt = well < pods; const double soft = std::pow(.8, std::min(again, 4)) * (hurt ? .6 : 1);      // with nozzles missing it turns less surely: more time for everything, and no braking right up to the metal
                    chart(c, v, q, to, A * soft, al * std::min(1., soft * 1.4), weak); again++; over = 0; burnt = burn(way[0].p - c, v, way[0].v, left); }
                if (left < LATE) burnt = (way[0].v - v) * (1 / std::max(left, 1.5));      // the last seconds are for the speed: chasing the place as well would swing the bow about
                double much = len(burnt), g = dot(bow, burnt) / std::max(much, 1e-9); if (std::abs(g) > .2) still = g < 0 ? 3 : 2;
                if (much > .04 * A) { V3 nose = burnt * ((still == 2 ? 1. : -1.) / much), x = cross(bow, nose); double sn = len(x), an = std::atan2(sn, dot(bow, nose)); face = an > 1e-6 ? normq(axisAngle(sn > 1e-9 ? x : rot(q, {0, 0, 1}), an) * q) : q; }
                else face = q;
                vw = v + burnt * (1 / 1.5); break;
            }
        }
        if (phase == Far && fin && l > 26000) fin = false, way.clear();
        if (phase == Far) drive = std::min(s.push, 3.);
        if (phase == Far && l > 100) vw = e * (std::min(pace(l, along(e * (1 / l), weak), 130), tilt > 8 ? l / ways : 130.) / l); else hold(to, {130, 45, 45});
        if (phase == Far && rig->big && len(e) < 40 && len(v) < 3 && tilt < 4 && len(s.w) < .01) go(Hold), say = Moored;
        if (phase == Hold) hold(to, {4, 4, 4});
    } break;
    case Line: {                                                                 // straight in, from whatever side: along the line itself, so that nothing it was checked against comes near
        drive = std::min(s.push, 3.); if (odd) { oddLine(s, c, v, q, face, plain); wantAt = want(s, LANE, 0); break; }
        const V3 to = want(s, LANE, 0); V3 e = to - c;
        // too few nozzles left for that side? roll until those that work can push that way, and back again once it lies right
        if (!fin) {
            const double el = std::hypot(e.y, e.z), drift = std::hypot(v.y, v.z); if (el < 18 && drift < 3) lean = 0, fin = true;
            else if (el > 28 || drift > 4.5) {
                V3 d = el > 60 ? V3{0, e.y, e.z} : V3{0, v.y, v.z}; auto both = [&](int j) { V3 b = unrot(NOSE_IN * axisAngle({1, 0, 0}, j * 2 * M_PI / WAYS), d); int i = int(std::lround(std::atan2(b.z, b.y) / (2 * M_PI / WAYS)) + WAYS); return std::min(can[i % WAYS], can[(i + WAYS / 2) % WAYS]); };
                int top = 0; for (int j = 1; j < WAYS; j++) if (both(j) > both(top) * 1.05) top = j;
                if (both(top) < .06 * *std::max_element(can, can + WAYS)) {       // it only pushes one way: that way first, then half a roll to brake
                    V3 g = {0, std::clamp(e.y * .1, -6., 6.) - v.y, std::clamp(e.z * .1, -6., 6.) - v.z}; auto one = [&](int j) { V3 b = unrot(NOSE_IN * axisAngle({1, 0, 0}, j * 2 * M_PI / WAYS), g); return can[int(std::lround(std::atan2(b.z, b.y) / (2 * M_PI / WAYS)) + WAYS) % WAYS]; };
                    int t1 = 0; for (int j = 1; j < WAYS; j++) if (one(j) > one(t1) * 1.05) t1 = j;
                    if (len(g) > 1.5 && one(lean) < .4 * one(t1)) lean = t1;
                } else if (both(lean) < .4 * both(top)) lean = top;
                if (both(lean) > 0) laty = latz = std::max(.02, .7 * both(lean) * help);
            }
            if (lean) face = NOSE_IN * axisAngle({1, 0, 0}, lean * 2 * M_PI / WAYS);
        }
        const double l = std::hypot(e.x, e.z), k = lean ? 1 : std::clamp((l - 15) / 80, 0., 1.); wantAt = want(s, 4 + (LANE - 4) * k, 0); e = wantAt - c; const double d = len(e), a = along(e * (1 / std::max(d, 1e-6)), {std::min(aft * drive, 16.), laty, latz});
        double most = pace(d, a, 130), askew = tilt; if (lean) { Q4 z = Q4{q.w, -q.x, -q.y, -q.z} * face; askew = 2 * std::atan2(std::sqrt(z.x * z.x + z.y * z.y + z.z * z.z), std::abs(z.w)) * 180 / M_PI; }      // rolled on purpose is not askew
        if (askew > 8 && d > safe) most = std::min(most, std::max(2., d - safe) / (spin(askew * M_PI / 180, al, .3) + 2)); else if (askew > 8 && safe > 0) most = std::min(most, 2.); vw = e * (most / std::max(d, 1e-6));
        if (loose < 6 && std::abs(v.x) < 1.5 && std::abs(v.z) < 1.5 && !lean && tilt < 3) { go(Slide); break; }      // the last of the way in is already the way across
        if (w.tick % 30 == 0 && d > 200 && (d > 24000 || !lane(c, to, 0, edge(c, q) - 3))) { phase = Far; t = 0; fin = false; way.clear(); }
    } break;
    case Slide: wantAt = want(s, 3, 0); hold(wantAt, {2, 9, 2}); if (single) { vw.y = v.y < -.75 ? -.7 : std::min(v.y, -.55); if (gap > 4 && (v.y > -.12 || (t > 3 && std::abs(off.z) > 5.5))) go(Line), leg = 2; else if (tilt < 2.5 && gap < 12) go(Touch); break; }      // nothing brings it back once it has stopped: on, slowly
        if (std::abs(c.y - wantAt.y) < 1.5 && loose < .7 && slip < .15 && tilt < .8 && std::abs(v.y) < .8) go(Touch); break;
    case Touch: wantAt = want(s, 0, 0); hold(wantAt, {.3, 1, .3}); vw.y = -.6; if (single ? loose > 6 && gap > 4 : loose > 2 || tilt > 3) go(Slide); break;
    case Leave: wantAt = want(s, LANE, 0); hold(wantAt, {.5, 9, .5}); if (gap < 8) vw.x = vw.z = 0; if (gap > 25) go(Back); break;
    case Back: wantAt = want(s, LANE, 0); wantAt.x = gate(s); hold(wantAt + V3{400, 0, 0}, {130, 9, 9}); if (c.x > wantAt.x - 30) say = Free; break;
    case Hand: wantAt = want(s, 0, 0);
        if (const double sp = len(v); stop && sp > (halting ? 4 : 8)) {          // still fast: the end that stops the ship sooner goes to the front, and its engines give all they have
            halting = true; drive = s.push; const V3 bow = rot(q, {1, 0, 0}); double best = sp / (2 * lat); V3 nose = bow;      // the small ones alone, without turning
            for (int k = 0; k < 2; k++) { V3 n = v * ((k ? 1. : -1.) / sp); double T = spin(std::acos(std::clamp(dot(bow, n), -1., 1.)), al, .3) + sp / ((k ? aft : fore) * s.push / .6) + 1; if (T < best) best = T, nose = n; }
            V3 x = cross(bow, nose); const double sn = len(x), an = std::atan2(sn, dot(bow, nose)); face = an > 1e-6 ? normq(axisAngle(sn > 1e-9 ? x : rot(q, {0, 0, 1}), an) * q) : q;
        } else { if (halting) lies = q, rest = true; halting = false; if (!stop) rest = false; if (rest) face = lies; }      // and it stays as it lies until the captain wants to go on
        break;
    default: wantAt = want(s, 0, 0);
    }
    // turn: a rate that can still be stopped, then the torque for it
    { Q4 e = Q4{q.w, -q.x, -q.y, -q.z} * face; if (e.w < 0) e = {-e.w, -e.x, -e.y, -e.z}; V3 x{e.x, e.y, e.z}; double sn = len(x), a = 2 * std::atan2(sn, e.w); er = sn > 1e-12 ? x * (a / sn) : V3{}; }
    const bool calm = t < 6 && single && (phase == Slide || phase == Touch);      // gently here: what the engines cannot turn the nozzles would, and push it off the collar
    double ea = len(er); V3 wd = ea > 1e-9 ? er * (std::min({std::sqrt(al * ea), ea * .8, rig->big ? .045 : phase == Far || halting ? .3 : calm ? .03 : .16}) / ea) : V3{}, T = h.inertia * ((wd - s.w) * (phase == Far || halting ? 3 : calm ? .35 : 1.6)) + cross(s.w, h.inertia * s.w), a;
    if (phase == Hand) {                                                         // further off the engines may push harder; stopping uses all there is
        V3 b = push; a = rot(q, V3{b.x * std::min(std::clamp(len(want(s, 0, 0) - c) / 250, 1.5, 8.), b.x > 0 ? fore : aft), b.y * lat * 2, b.z * lat * 2}); if (stop) a = v * -2.5;
    } else a = (vw - v) * (phase == Far ? 1.5 : 1.1);
    if (single && phase0 != Slide && (phase == Line || phase0 == Line)) a = plain;
    if (phase == Pull) { u.assign(rig->noz.size(), 0); s.throttle = s.retro = 0; } else { V3 f = unrot(q, a); if (!single) f.y = std::clamp(f.y, -3 * lat, 3 * lat), f.z = std::clamp(f.z, -3 * lat, 3 * lat);
        light = 1; firm = phase == Far && !fin && !single && (haul.on || halt) ? 6 : 1;                    // with the engines at full power, where the bow points comes first
        if (firm > 1) f.x /= even[f.x < 0];                                      // holding her straight takes its share of whatever is asked for: ask for that much more
        if (single && phase != Hand) {      // sideways only what can be had without turning; near the collar also a little of what cannot
            V3 g; for (int i = 0; i < WAYS; i++) { double x = i * 2 * M_PI / WAYS; V3 d{0, std::cos(x), std::sin(x)}; double p = std::min(dot(f, d), can[i] * help * .8); if (p > len(g)) g = d * p; }
            const bool close = phase == Slide || phase == Touch; if (phase == Far || phase0 == Line) g = {}; if (close && v.y > -.75 && rot(q, g).y > 0) g = {};      // never back out by itself
            f = V3{f.x, 0, 0} + g; light = 8;
        }
        order(s, f * h.mass, T, drive); }
    // ---- what touches
    V3 F, M; auto touch = [&](V3 arm, V3 f) { F += f; M += cross(arm, unrot(q, f)); };       // arm: ship axes, from the centre of mass; f: berth
    if (phase == Pull) {                                                         // the soft ring has us: it draws the ship in and straight
        V3 e = want(s, 0, 0) - c; F = (e * 1.4 - v * 2.2) * h.mass; M = h.inertia * (er * 1.4 - s.w * 2.2);
        if (t > 2 && len(e) < .04 && ea < .002 && len(v) < .02) { snap(s); say = Hard; return; }
    } else if (!rig->big && phase != Far && gap < STROKE && gap > -90 && loose < 5 + std::max(0., -gap)) {
        double hit = -pv.y; if (single && std::abs(hit) < .06) hard = false;      // lies there quietly
        if (bump < .01 && hit > .05 && !hard) { hard = hit > .9; say = hard ? Bounced : Contact; bump = std::clamp(hit, .1, 3.); if (hit > 2.5) for (int i = 0; i < int(hit); i++) w.rip(s, 150 * hit); }
        if (phase != Leave && !hard && hit < .9 && hit > -.3 && loose < (single ? 5.5 : 1.2) && slip < .3 && tilt < 2.5) { go(Pull); say = Latched; }
        else touch(rig->port - h.com, V3{0, std::max(0., (STROKE - gap) * .5 - pv.y * .5), 0} * h.mass);
        if (phase == Touch && say == Bounced) { go(Slide); tries++; }
    }
    if (gap > STROKE + .3) hard = false;
    if (!rig->big && phase != Far && phase != Pull) {                            // the walls of the berth
        static const struct { V3 m, r; } BOX[3] = {{{3400, 900, 0}, {950, 120, 165}}, {{3400, -900, 0}, {950, 120, 165}}, {{2500, 0, 0}, {130, 975, 210}}};
        for (V3 p : rig->pts) { V3 arm = p - h.com, at = c + rot(q, arm), va = v + rot(q, cross(s.w, arm));
            for (auto& b : BOX) { V3 d = at - b.m; double least = 1e9; int k = -1; for (int i = 0; i < 3; i++) { double in = b.r[i] - std::abs(d[i]); if (in < 0) { k = -1; break; } if (in < least) least = in, k = i; }
                if (k < 0) continue; V3 n; n[k] = d[k] < 0 ? -1 : 1; double vn = dot(va, n); touch(arm, n * (std::max(0., std::min(least, 4.) * 1.5 - vn * .8) * h.mass / 4)); if (vn < -.5 && bump < .05) { bump = std::min(3., -vn); say = Bounced; if (vn < -2.5) w.rip(s, 200 * -vn); } } }
    }
    s.acc += rot(B, F) * (1 / h.mass); s.w += h.invInertia * M * DT; if (phase == Leave && t < 1.2 && gap < 3) s.acc += rot(B, V3{0, .45, 0});          // the ring pushes us off
    V3 c0 = s.pos + rot(s.q, h.com); s.vel += s.acc * DT; c0 += s.vel * DT; double wl = len(s.w); if (wl > 1e-12) s.q = normq(s.q * axisAngle(s.w, wl * DT)); s.pos = c0 - rot(s.q, h.com); s.in.aim = s.lastAim = s.bow();
    togo = unrot(q, wantAt - c); if (phase == Hand || phase <= Touch) togo = unrot(q, V3{want(s, 0, 0).x - c.x, want(s, 0, 0).y - c.y, want(s, 0, 0).z - c.z}); rate = unrot(q, v);
    if (phase == Hand && !nigh(s, 1.6)) phase = Fly, t = 0;
    if (phase != Hand && phase != Fly && phase != Hold && t > (phase == Far ? 1200 : phase == Line ? odd ? 1200 : 600 : 300) || (phase == Far && fin && (stuck += DT) > 500)) say = Failed;
}
