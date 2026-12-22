// Travel: the catalogue is sound, the drive never hits or misses, traps close, and the trips take as long as planned.
#include <chrono>
#include <cstdio>
#include <future>
#include <map>
#include "refit.h"
#include "voyage.h"
static int fails = 0;
#pragma GCC diagnostic ignored "-Wformat-zero-length"
#define CHECK(c, ...) do { bool ok = (c); printf("  %s %s  ", ok ? "ok  " : "FAIL", #c); printf("" __VA_ARGS__); puts(""); fails += !ok; } while (0)
static const Galaxy& G() { static Galaxy g = Galaxy::load(GALAXY); return g; }
static std::shared_ptr<const Design> D(int c) { static auto t = Design::load(DATA_DIR "/titan.ship"), r = Design::load(DATA_DIR "/raider.ship"), l = Design::load(DATA_DIR "/lancer.ship"), s = Refit::load(DATA_DIR "/spine.ship", DATA_DIR "/cruiser.refit").make(0); return c == 1 ? t : c == 2 ? r : c == 3 ? l : s; }
struct Trip { std::unique_ptr<Voyage> v; int me; };
static Trip at(int sys, V3 p, int cls = 0, int seed = 1, bool quiet = true) {
    Trip t; t.v = std::make_unique<Voyage>(G(), sys, p, seed); Voyage& v = *t.v; v.quiet = quiet; t.me = v.w.spawn("me", D(cls), {}, {1, 0, 0}); v.w.find(t.me)->team = 2; v.w.find(t.me)->cls = cls; v.crew = {t.me};
    v.spawn = [&v](int c, V3 p, V3 f, int team, const std::string& n) { int id = v.w.spawn(n, D(c), p, f, true); Ship* s = v.w.find(id); s->cls = c; s->team = team; s->in.weaponsFree = s->in.radar = true; return id; }; return t;
}
static int body(int sys, const std::string& n) { auto& B = G().sys[sys].bodies; for (size_t i = 0; i < B.size(); i++) if (B[i].name == n) return int(i); return -1; }
static bool said(Voyage& v, const std::string& k) { for (auto& n : v.notes) if (n.k == k) return true; return false; }
// flies there and returns the seconds under way, or a negative number for what went wrong
static double go(Voyage& v, int me, Dest d, double most = 400) {
    v.head(d); v.notes.clear(); if (auto e = v.cruise(me, true); !e.empty()) { printf("(refused: %s) ", e.c_str()); return -1; }
    double T = 0; const auto& S = v.here(); V3 was = v.origin;
    for (; T < most; T += DT) {
        v.step();
        if (v.mode == Voyage::Cruise) for (auto& b : S.bodies) {                // the whole step, not only its end
            V3 s = v.origin - was, a = was - b.pos; double u = std::clamp(-dot(a, s) / std::max(1., dot(s, s)), 0., 1.); if (len(a + s * u) < b.r + b.stop * .25) { printf("(too close to %s: %.0f km) ", b.name.c_str(), (len(a + s * u) - b.r) / 1000); return -2; } }
        was = v.origin; if (said(v, "there")) break; if (v.mode == Voyage::Free) return -3;
    }
    if (T >= most) { printf("(left %.3g m, speed %.3g) ", v.distance(), v.speed); return -4; }
    double D = len(v.place(d) - v.origin), R = v.radius(d); if (std::abs(D - R) > (d.kind == 'n' ? 1.7e4 : .03 * R + 4e3)) { printf("(ended %.3g m from the centre, wanted %.3g) ", D, R); return -5; }
    return T;
}

int main() {
    setvbuf(stdout, nullptr, _IONBF, 0); puts("catalogue"); const Galaxy& g = G(); int planets = 0, found = 0, bad = 0, homes = 0;
    for (auto& s : g.sys) { bad += s.stars.empty() || s.bodies.empty() || s.danger < 1 || s.danger > 5; for (auto& b : s.bodies) { planets++; found += b.src < 2; bad += !(b.r > 0 && b.mu > 0 && b.stop > 0 && finite(b.pos) && std::abs(len(b.pole) - 1) < 1e-3 && b.kind >= 0 && b.kind < 9 && b.parent < int(&b - &s.bodies[0])); for (auto& t : s.stars) bad += len(t.pos - b.pos) < t.r + b.r; }
        for (auto& n : s.sites) { homes += n.kind == Site::Harbour; bad += n.body >= int(s.bodies.size()); if (n.body >= 0) for (auto& b : s.bodies) bad += len(n.pos - b.pos) < b.r + b.air + 1e5; } }
    CHECK(bad == 0, "%d wrong", bad); CHECK(g.sys.size() > 800 && found - int(g.sys[0].bodies.size()) == 226, "%zu systems, %d bodies, %d found", g.sys.size(), planets, found); CHECK(homes > 300, "%d harbours", homes);
    { std::vector<int> hop(g.sys.size(), -1), q{0}; hop[0] = 0; for (size_t k = 0; k < q.size(); k++) for (size_t j = 0; j < g.sys.size(); j++) if (hop[j] < 0 && g.ly(q[k], int(j)) <= Voyage::JUMP_LY) hop[j] = hop[q[k]] + 1, q.push_back(int(j)); CHECK(q.size() > .97 * g.sys.size(), "%zu reached", q.size()); }

    puts("trips from Earth"); int E = body(0, "지구"); V3 home = g.sys[0].sites[0].pos + V3{2e4, 0, 0};
    std::map<std::string, std::array<double, 2>> plan{{"달", {25, 60}}, {"화성", {60, 120}}, {"목성", {60, 125}}, {"토성", {60, 125}}, {"해왕성", {60, 140}}, {"수성", {60, 125}}, {"포보스", {60, 130}}};
    { std::vector<std::pair<std::string, std::future<double>>> f; for (auto& [n, r] : plan) f.push_back({n, std::async(std::launch::async, [n = n, home] { Trip t = at(0, home, n == "토성"); return go(*t.v, t.me, {'p', body(0, n)}); })}); for (auto& [n, q] : f) { double T = q.get(); auto r = plan[n]; CHECK(T >= r[0] && T <= r[1], "%s %.0f s", n.c_str(), T); } }
    { Trip t = at(0, home); double a = go(*t.v, t.me, {'p', body(0, "달")}), b = go(*t.v, t.me, {'p', E}), c = go(*t.v, t.me, {'n', 0}), d = go(*t.v, t.me, {'n', 1}); CHECK(a > 0 && b > 0 && c > 0 && d > 0, "there %.0f, back %.0f, harbour %.0f, Mars harbour %.0f", a, b, c, d); CHECK(t.v->harbour() == 1); }

    puts("a hundred trips all over the place");
    { std::vector<std::future<int>> f; for (int k = 0; k < 8; k++) f.push_back(std::async(std::launch::async, [k] { int bad = 0; Rng r; r.s ^= 77777ull * (k + 1);
          for (int i = 0; i < 13; i++) { int s = int(r.uni() * G().sys.size()); auto& S = G().sys[s]; int a = int(r.uni() * S.bodies.size()), b = int(r.uni() * S.bodies.size()); if (a == b && S.bodies.size() > 1) b = (a + 1) % S.bodies.size(); if (a == b) continue; auto& A = S.bodies[a]; Dest d = r.uni() < .3 && !S.sites.empty() ? Dest{'n', int(r.uni() * S.sites.size())} : r.uni() < .1 ? Dest{'t', 0} : Dest{'p', b};
              V3 p = A.pos + norm(r.gauss3()) * (A.r + A.stop * 1.1); Trip t = at(s, p, 0, i + 1); if (d.kind == 'n') t.v->spawn = nullptr; if (t.v->head(d), t.v->distance() < 1e6) continue; double T = go(*t.v, t.me, d, 250); if (T < 0) { printf("  %s: %s -> %c%d %.0f\n", S.name.c_str(), A.name.c_str(), d.kind, d.i, T); bad++; } } return bad; })); int bad = 0; for (auto& q : f) bad += q.get(); CHECK(bad == 0, "%d went wrong", bad); }

    puts("by hand"); { Trip t = at(0, home); Voyage& v = *t.v; auto& B = g.sys[0].bodies[E]; Ship* s = v.w.find(t.me); s->q = {}; v.cruise(t.me, true); for (int i = 0; i < 700; i++) v.step(); CHECK(v.mode == Voyage::Cruise);
        double low = 1e18; for (int i = 0; i < 60 * 300 && v.mode == Voyage::Cruise; i++) { V3 to = norm(B.pos - v.origin), b = v.w.find(t.me)->bow(), r = norm(cross(b, {0, 0, 1})); s->in.manual = true; s->in.up = std::clamp(8 * (to.z - b.z), -1., 1.); s->in.right = std::clamp(8 * dot(to, r), -1., 1.); v.step(); low = std::min(low, len(B.pos - v.origin) - B.r); }
        CHECK(v.mode == Voyage::Free && low > B.stop * .9, "steered straight at Earth: let go at %.0f km", low / 1000); }

    puts("orbit and height"); { Trip t = at(0, g.sys[0].bodies[E].pos + V3{0, 8.37e6, 0}); Voyage& v = *t.v; int b; double a0 = v.altitude(b); V3 p0 = v.origin; for (int i = 0; i < 60 * 120; i++) v.step(); double a1 = v.altitude(b); CHECK(b == E && std::abs(a1 - a0) < 100 && len(v.origin - p0) > 5e5, "%.1f -> %.1f km, %.0f km along", a0 / 1000, a1 / 1000, len(v.origin - p0) / 1000);
        CHECK(len(v.w.find(t.me)->pos) < 5, "drifted %.2f m", len(v.w.find(t.me)->pos)); }
    { Trip t = at(0, g.sys[0].bodies[E].pos + V3{0, 6.371e6 + 9e4, 0}); Voyage& v = *t.v; Ship* s = v.w.find(t.me); double h0 = s->h(); for (int i = 0; i < 60 * 8; i++) v.step(); CHECK(said(v, "air") && s->h() > h0 + .1, "in the air: heat %.2f", s->h()); }
    { Trip t = at(0, g.sys[0].bodies[E].pos + V3{0, 6.371e6 + 9e5, 0}); Voyage& v = *t.v; Ship* s = v.w.find(t.me); v.w.order(*s, true); for (int i = 0; i < 60 * 60; i++) v.step(); CHECK(said(v, "low") && dot(s->bow(), {0, 1, 0}) > .7 && s->pos.y > 1000, "the first officer pulls up: %.0f m", s->pos.y); }
    { Trip t = at(0, g.sys[0].bodies[E].pos + V3{0, 6.371e6 + 3e2, 0}); Voyage& v = *t.v; Ship* s = v.w.find(t.me); s->vel = {0, -500, 0}; for (int i = 0; i < 120; i++) v.step(); CHECK(!s->alive && said(v, "crash")); }

    puts("traps, chases and the way out");
    { int hit = 0, n = 48; std::vector<std::future<int>> f; for (int k = 0; k < 8; k++) f.push_back(std::async(std::launch::async, [k, home] { int h = 0; for (int i = 0; i < 6; i++) { Trip t = at(0, home, 0, 1000 + k * 100 + i, false); Voyage& v = *t.v; v.head({'p', body(0, "토성")}); v.cruise(t.me, true); for (int j = 0; j < 60 * 130 && !said(v, "there") && !said(v, "ambush"); j++) v.step(); h += said(v, "ambush") && v.foes() > 0; } return h; })); for (auto& q : f) hit += q.get(); CHECK(hit > n * .1 && hit < n * .45, "%d of %d trips", hit, n); }
    { Trip t = at(0, home, 0, 5); Voyage& v = *t.v; v.head({'p', body(0, "달")}); int id = v.spawn(0, {4e4, 0, 0}, {-1, 0, 0}, 1, "e"); Ship* s = v.w.find(t.me); double T = 0; for (; T < 40 && !v.pinned(); T += DT) v.w.step(), v.lead = t.me; CHECK(v.pinned(), "locked after %.0f s", T); v.w.find(id)->in.weaponsFree = false;
        v.w.find(id)->hull.d; v.cruise(t.me, true); double C = 0; bool guns = false; s->in.weaponsFree = s->in.radar = true; for (; C < 60 && v.mode == Voyage::Charge; C += DT) { v.step(); for (auto& e : v.w.events) guns |= e.type == Event::Fire && e.from == t.me; } CHECK(C > 14 && C < 26, "charged in %.0f s with a lock on us", C); CHECK(!guns, "no guns while charging"); }
    { Trip t = at(0, home, 0, 9); Voyage& v = *t.v; int id = v.spawn(2, {9e4, 0, 0}, {1, 0, 0}, 1, "e"); Ship* s = v.w.find(id); for (int k = 0; k < 600 && s->alive && s->hull.efficiency(Mod::Engine) > .4; k++) v.w.rip(*s, 300); CHECK(s->alive); if (s->alive) { for (int i = 0; i < 60 * 40 && v.w.find(id); i++) v.step(); CHECK(said(v, "flee") && said(v, "fled") && !v.w.find(id)); } }

    puts("another star"); { Trip t = at(0, home); Voyage& v = *t.v; int A = -1, far = -1; for (auto& s : g.sys) { if (s.name == "센타우루스자리 알파") A = s.id; if (s.name == "베가") far = s.id; } CHECK(v.jump(t.me, far) == "far"); CHECK(v.jump(t.me, A).empty()); double T = 0; for (; T < 120 && !said(v, "arrive"); T += DT) v.step(); int b; CHECK(v.sys == A && T > 35 && T < 75, "%.0f s", T); CHECK(v.altitude(b) > 1e8); CHECK(v.w.find(t.me)->blackout > 0); for (int i = 0; i < 600; i++) v.step(); double q = go(v, t.me, {'p', 0}); CHECK(q > 0, "first planet in %.0f s", q); }
    { int bad = 0; for (auto& s : g.sys) { Voyage v(g, s.id ? 0 : 1, {1e11, 0, 0}, 3); int id = v.w.spawn("m", D(2), {}, {1, 0, 0}); v.crew = {id}; v.lead = id; v.mode = Voyage::Jump; v.goal = s.id; v.t = 99; v.full = 1; v.step(); int b; bad += v.sys != s.id || !finite(v.origin) || v.altitude(b) < 0; } CHECK(bad == 0, "arrival in all %zu systems, %d bad", g.sys.size(), bad); }

    puts("places"); { Trip t = at(0, home, 0, 3); Voyage& v = *t.v; int w = -1; for (size_t i = 0; i < g.sys[0].sites.size(); i++) if (g.sys[0].sites[i].kind == Site::Wreck) w = int(i); double T = go(v, t.me, {'n', w}); CHECK(T > 0 && v.wrecks.size() == 1, "%.0f s", T); if (v.foes()) puts("  (it was a trap)"); else { int p = v.w.find(t.me)->parts; auto e = v.work(t.me); for (int i = 0; i < 60 * 18; i++) v.step(); CHECK(e.empty() && v.w.find(t.me)->parts > p && v.done[w], "%s parts %d -> %d", e.c_str(), p, v.w.find(t.me)->parts); } }
    { Trip t = at(0, home, 0, 3); Voyage& v = *t.v; Ship* s = v.w.find(t.me); for (int k = 0; k < 6; k++) v.w.rip(*s, 300); int dead = 0; auto cnt = [&] { int n = 0; for (size_t i = 0; i < s->hull.hp.size(); i++) n += s->hull.d->type[i] != Mod::Empty && s->hull.hp[i] <= 0; return n; }; dead = cnt(); for (int i = 0; i < 60 * 60; i++) v.step(); int mid = cnt(); CHECK(mid < dead, "damage control: %d -> %d cells missing", dead, mid); CHECK(v.dock(t.me) && cnt() == 0, "docked: as new"); }
    { Trip t = at(0, home), u = at(0, home + V3{0, 5e4, 0}); u.v->w.ids = t.v->w.ids; Voyage& v = *t.v; int b = v.w.spawn("b", D(0), {0, 9e3, 0}, {1, 0, 0}); v.crew.push_back(b); v.head({'p', body(0, "달")}); v.cruise(t.me, true); while (v.mode == Voyage::Charge) v.step(); auto n = v.split(); CHECK(n->mode == Voyage::Cruise && n->w.find(t.me) && !v.w.find(t.me) && v.w.find(b) && v.mode == Voyage::Free && v.crew.size() == 1, "one goes, one stays");
        v.w.find(b)->busy = false; n->mode = Voyage::Free; n->origin = v.origin + V3{0, 6e4, 0}; n->settle(); v.join(*n); CHECK(v.crew.size() == 2 && std::abs(len(v.w.find(t.me)->pos - V3{0, 6e4, 0}) - 0) < 3e3, "and meet again"); }
    { Trip t = at(0, home, 1, 3); auto a = std::chrono::steady_clock::now(); t.v->spawn(2, {5e4, 0, 0}, {1, 0, 0}, 1, "e"); for (int i = 0; i < 600; i++) t.v->step(); double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - a).count() / 600; CHECK(ms < 4, "%.3f ms a step", ms); }
    printf(fails ? "%d FAILED\n" : "all passed\n", fails); return fails != 0;
}
