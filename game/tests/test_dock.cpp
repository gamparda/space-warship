// Coming alongside with nothing but the nozzles that are on the hull: every ship, damaged ships, too fast, and off again.
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <chrono>
#include "voyage.h"
static int bad = 0; static void check(bool ok, const char* what) { printf("DOCK %s %s\n", ok ? "ok  " : "FAIL", what); bad += !ok; }
// test_dock round N SEED SHIP: from anywhere, lying any way; nobody may come through the station
static int round_(int n, int seed, const char* ship) {
    auto d = Design::load(std::string(DATA_DIR) + "/" + ship + ".ship"); auto rig = rigOf(d); Rng g; g.s += seed * 7919ull; double outT = 0; int out = 0; double slow = 0, sum = 0, most = 0, part[10] = {}; int lost = 0, through = 0; auto u = [&] { return g.uni() * 2 - 1; };
    for (int a = 0; a < n; a++) {
        World w(a); int id = w.spawn("a", d, {0, 0, 0}, norm(V3{u(), u(), u() * .5})); Ship& s = *w.find(id); auto k = std::make_shared<Dock>(); k->rig = rig; k->site = 0; k->at = norm(V3{u(), u(), u()}) * (1.2e4 + 9e3 * (1 + u())); k->berth = Dock::nearest(k->at, {}); k->cx = std::max(3400., 2850 + rig->bow - rig->port.x); s.dk = k; s.push = std::max(1., 300 * s.hull.mass / s.thrustMax()); s.vel = V3{u(), u(), u()} * (getenv("V") ? atof(getenv("V")) : 60);
        if (const char* o = getenv("OFF")) { std::vector<int> pods; for (size_t m = 0; m < d->modules.size(); m++) if (d->modules[m].type == Mod::Rcs) pods.push_back(int(m)); if (!a) printf("%s: %zu pods\n", ship, pods.size()); for (int q = atoi(o); q-- && pods.size();) { int z = int(g.uni() * pods.size()) % int(pods.size()); s.hull.mods[pods[z]].off = true; pods.erase(pods.begin() + z); } DamageResult r; s.hull.refresh(r); }
        if (const char* o = getenv("ONLY")) { DamageResult r; int on = 0; for (size_t m = 0; m < d->modules.size(); m++) if (d->modules[m].type == Mod::Rcs) { V3 q = d->modules[m].center; bool left = std::abs(q.y) >= std::abs(q.z) && q.y > 0, right = std::abs(q.y) >= std::abs(q.z) && q.y < 0, top = std::abs(q.z) > std::abs(q.y) && q.z > 0, low = std::abs(q.z) > std::abs(q.y) && q.z < 0; bool keep = strchr(o, left ? 'L' : right ? 'R' : top ? 'U' : low ? 'D' : '-'); s.hull.mods[m].off = !keep; on += keep; } s.hull.refresh(r); if (!a) { double z = -1e9; for (V3 p : rig->pts) z = std::max(z, p.y - rig->port.y); printf("%s: %d pods left on, ROUND hull %.0f m beyond the lock\n", ship, on, z); } }      // ONLY=L: the pods of one side alone
        auto hv = s.hull.version; V3 at0 = k->at; int i = 0; bool cut = false; for (; i < 60 * 1500 && k->phase != Dock::Held && k->phase != Dock::Hold && k->say != Dock::Failed; i++) { if (getenv("OD") && a == atoi(getenv("OD")) && i % (getenv("OE") ? atoi(getenv("OE")) : 300) == 0 && (getenv("OF") || k->phase != Dock::Far)) { if (getenv("OF")) printf("haul %d way %zu ", k->haul.on, k->way.size()); V3 e = unrot(k->frame(), k->zero() + rot(k->frame(), k->want(s, Dock::LANE, 0)) - s.pos - rot(s.q, s.hull.com)), u = unrot(k->frame(), s.vel); printf("%4.0f ph %d leg %d burn %d e %.1f %.1f %.1f v %.2f %.2f %.2f tilt %.1f w %.3f thr %.2f ret %.2f\n", i * DT, k->phase, k->leg, k->burning, e.x, e.y, e.z, u.x, u.y, u.z, k->tilt, len(s.w), s.throttle, s.retro); } part[k->phase] += DT; auto t0 = std::chrono::steady_clock::now(); w.step(); slow = std::max(slow, std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count()); if (s.hull.version != hv) { hv = s.hull.version; if (getenv("EACH")) printf("  hull %d at %.0f s ph %d left %.4f engines %.2f v %.1f loose %.1f %.1f %.1f\n", a, i * DT, k->phase, s.hull.left(), s.hull.efficiency(Mod::Engine), len(s.vel), k->togo.x, k->togo.y, k->togo.z); } if (k->say != Dock::Failed) k->say = 0; if (getenv("DK") && a == atoi(getenv("DK")) && i % (getenv("DKS") ? atoi(getenv("DKS")) : 600) == 0) { V3 c = unrot(k->frame(), s.pos - k->zero()); printf("t %3.0f ph %d at %6.0f %6.0f %6.0f leg %6.0f %6.0f %6.0f n %d still %d v %.2f tilt %.2f gap %.1f togo %.2f %.2f %.2f w %.4f\n", i * DT, k->phase, c.x, c.y, c.z + Dock::DECK, k->way.size() ? k->way[0].p.x : 0, k->way.size() ? k->way[0].p.y : 0, k->way.size() ? k->way[0].p.z : 0, int(k->way.size()), k->still, len(s.vel), k->tilt, k->gap, k->togo.x, k->togo.y, k->togo.z, len(s.w)); } if (k->phase == Dock::Far) { V3 c = unrot(k->frame(), s.pos - k->zero()); double r = std::hypot(c.x, c.y), z = c.z + Dock::DECK; if (i % 6 == 0 && k->gap > 25 && k->phase != Dock::Held) for (V3 p : rig->pts) { V3 x = unrot(k->frame(), s.pos + rot(s.q, p) - k->zero()); if (k->room(x) < 0) { if (!cut) printf("   cut %d at %.0f s ph %d: %.0f %.0f %.0f by %.0f gap %.0f lean %d v %.0f\n", a, i * DT, k->phase, x.x, x.y, x.z, k->room(x), k->gap, k->lean, len(s.vel)); cut = true; } } } }
        bool ok = k->phase == Dock::Held || k->phase == Dock::Hold; if (!ok || cut) printf("   %s %d: %s%s phase %d after %.0f s, from %.0f %.0f %.0f, togo %.0f %.0f %.0f v %.2f tilt %.1f w %.5f still %d round %d thr %.2f can y %.3f %.3f z %.3f %.3f lean %d\n", ship, a, ok ? "" : "LOST ", cut ? "THROUGH" : "", k->phase, i * DT, at0.x, at0.y, at0.z, k->togo.x, k->togo.y, k->togo.z, len(s.vel), k->tilt, len(s.w), k->still, int(k->fin), s.throttle, k->can[0], k->can[8], k->can[4], k->can[12], k->lean);
        lost += !ok; through += cut; sum += i * DT; if (k->phase == Dock::Held) { k->phase = Dock::Leave; k->t = 0; int j = 0; for (; j < 60 * 400 && k->say != Dock::Free; j++) { w.step(); if (getenv("DKO") && a == atoi(getenv("DKO")) && j % 600 == 0) printf("out %d ph %d gap %.1f togo %.1f %.1f %.1f v %.2f tilt %.2f w %.4f can y %.3f %.3f z %.3f %.3f\n", j / 60, k->phase, k->gap, k->togo.x, k->togo.y, k->togo.z, len(s.vel), k->tilt, len(s.w), k->can[0], k->can[8], k->can[4], k->can[12]); if (k->say != Dock::Free) k->say = 0; } if (k->say != Dock::Free) printf("   %s %d: STAYED\n", ship, a); out += k->say == Dock::Free; outT += j * DT; }
        most = std::max(most, i * DT); if (getenv("EACH")) printf("  %d: %.0f\n", a, i * DT);
    }
    printf("ROUND %s: %d of %d alongside, %d through the station, %.0f s on average, %.0f s at most; far %.0f line %.0f slide %.0f touch %.0f pull %.0f; slowest step %.1f ms; off again %d, %.0f s\n", ship, n - lost, n, through, sum / n, most, part[0] / n, part[1] / n, part[2] / n, part[3] / n, part[4] / n, slow, out, outT / std::max(1, n - lost)); return lost + through;
}
// test_dock long SHIP KM SPEED: called from far off, already moving some way; TR: the way of one
static int long_(const char* ship, double km, double speed) {
    auto d = Design::load(std::string(DATA_DIR) + "/" + ship + ".ship"); auto rig = rigOf(d); int lost = 0, through = 0; double sum = 0, most = 0, mainT = 0, retroT = 0; const int n = 12;
    for (int a = 0; a < n; a++) {
        Rng g; g.s += a * 977ull; auto u = [&] { return g.uni() * 2 - 1; }; World w(a); int id = w.spawn("a", d, {0, 0, 0}, norm(V3{u(), u(), u() * .5})); Ship& s = *w.find(id); auto k = std::make_shared<Dock>(); k->rig = rig; k->site = 0; k->at = norm(V3{u(), u(), u() * .5}) * (km * 1000); k->berth = Dock::nearest(k->at, {}); k->cx = std::max(3400., 2850 + rig->bow - rig->port.x); s.dk = k; s.push = std::max(1., 300 * s.hull.mass / s.thrustMax()); s.vel = norm(V3{u(), u(), u()}) * speed;
        if (!a) { double f = 0, b = 0; for (auto& N : rig->noz) (N.kind == 1 ? f : b) += N.kind ? N.f : 0; printf("%s: main %.1f, forward nozzles %.1f m/s2, drive x%.1f\n", ship, f / s.hull.mass, b / s.hull.mass, s.push); }
        int i = 0; double top = 0, near_ = 1e9; for (; i < 60 * 1500 && k->phase != Dock::Held && k->phase != Dock::Hold; i++) { w.step(); top = std::max(top, len(s.vel)); if (k->phase == Dock::Far) near_ = std::min(near_, k->room(unrot(k->frame(), s.pos + rot(s.q, s.hull.com) - k->zero()))); mainT += s.throttle * DT; retroT += s.retro * DT; k->say = 0;
            if (getenv("TR") && a == atoi(getenv("TR")) && i % (getenv("OE") ? atoi(getenv("OE")) : 300) == 0) printf("%4.0f ph %d again %d legs %zu left %4.0f to %.1f km v %.0f main %.2f retro %.2f bow to it %.2f\n", i * DT, k->phase, k->again, k->way.size(), k->left, len(k->at - s.pos) / 1e3, len(s.vel), s.throttle, s.retro, dot(s.bow(), norm(k->at - s.pos))); }
        bool ok = k->phase == Dock::Held || k->phase == Dock::Hold; lost += !ok; through += near_ < 0; sum += i * DT; most = std::max(most, i * DT); if (getenv("EACH")) printf("  %d: %.0f s, top speed %.0f, nearest the metal %.0f m\n", a, i * DT, top, near_);
    }
    printf("LONG %s %.0f km %.0f m/s: %d of %d, %d through the station, %.0f s on average, %.0f s at most; main engine %.0f s, forward nozzles %.0f s\n", ship, km, speed, n - lost, n, through, sum / n, most, mainT / n, retroT / n); return lost + through;
}
// test_dock home SHIP: from where the game puts a captain, turned a little differently each time; TR: the way of the first one
static int home_(const char* ship, int n) {
    static const Galaxy G = Galaxy::load(GALAXY); auto d = Design::load(std::string(DATA_DIR) + "/" + ship + ".ship"); double most = 0, sum = 0; int lost = 0;
    for (int a = 0; a < n; a++) {
        const Site& H = G.sys[0].sites[0]; Rng g; g.s += a * 977ull; double x = a * .8; V3 at = H.pos + V3{std::cos(x), std::sin(x), .2 * std::sin(3 * x)} * (a ? 1.2e4 + 1e4 * g.uni() : 1.8e4);
        if (!a) at = H.pos + norm(H.pos) * 1.8e4;
        Voyage v(G, 0, at, a + 1); v.quiet = true; V3 f = cross(norm(H.pos - v.origin), {0, 0, 1}); int id = v.w.spawn("a", d, {}, norm(f, {1, 0, 0})); v.crew = {id}; Ship& s = *v.w.find(id); s.team = 2; for (int i = 0; i < 90; i++) v.step(); v.berth(id, false); auto k = s.dk; int i = 0, was = 0;
        for (; i < 60 * 900 && !v.moored(id) && s.dk; i++) { v.step(); if (k->again != was || i % (getenv("OE") ? atoi(getenv("OE")) : 300) == 0) { if (getenv("TR") && a == atoi(getenv("TR"))) { Q4 B = k->frame(); V3 c = unrot(B, s.pos + rot(s.q, s.hull.com) - k->zero()), u = unrot(B, s.vel), w = unrot(B, rot(s.q, {1, 0, 0})); Dock::Leg L = k->way.size() ? k->way[0] : Dock::Leg{}; printf("%5.1f ph %d again %d legs %zu left %4.1f fin %d c %.0f %.0f %.0f v %.0f %.0f %.0f bow %.2f %.2f %.2f to %.0f %.0f %.0f at %.0f %.0f %.0f lean %d\n", i * DT, k->phase, k->again, k->way.size(), k->left, k->fin, c.x, c.y, c.z, u.x, u.y, u.z, w.x, w.y, w.z, L.p.x, L.p.y, L.p.z, L.v.x, L.v.y, L.v.z, k->lean); } was = k->again; } }
        sum += i * DT; most = std::max(most, i * DT); lost += !v.moored(id); if (getenv("EACH")) printf("  %d: %.0f\n", a, i * DT);
    }
    printf("HOME %s: %d of %d, %.0f s on average, %.0f s at most\n", ship, n - lost, n, sum / n, most); return lost;
}
// test_dock toggle N SEED SHIP: by hand and back again a few times on the way, the hand doing something or nothing; how much longer it takes, how far it strays
static int toggle_(int n, int seed, const char* ship) {
    auto d = Design::load(std::string(DATA_DIR) + "/" + ship + ".ship"); auto rig = rigOf(d); Rng g; g.s += seed * 7919ull; auto u = [&] { return g.uni() * 2 - 1; }; int lost = 0, odd = 0, hits = 0; double sum = 0, most = 0;
    for (int a = 0; a < n; a++) {
        World w(a); int id = w.spawn("a", d, {}, norm(V3{u(), u(), u() * .5})); Ship& s = *w.find(id); auto k = std::make_shared<Dock>(); k->rig = rig; k->site = 0; k->at = norm(V3{u(), u(), u()}) * (1.2e4 + 9e3 * (1 + u())); k->berth = Dock::nearest(k->at, {}); k->cx = std::max(3400., 2850 + rig->bow - rig->port.x); s.dk = k; s.push = std::max(1., 300 * s.hull.mass / s.thrustMax());
        double when = 5 + 95 * g.uni(); int left = 1 + int(g.uni() * 5), i = 0; double back = 0, v0 = 0, r0 = 0, stray = 0; bool mine = false, cut = false; int ph0 = 0;
        for (; i < 60 * 900 && k->phase != Dock::Held && k->phase != Dock::Hold && k->say != Dock::Failed; i++) {
            if (left && i * DT > when) { mine = !mine; k->take(s, mine); when = i * DT + .5 + (mine ? 4 : 2) * g.uni(); if (mine && g.uni() < .5) k->push = {u(), u(), u()}, s.in.throttle = .4 * g.uni(); if (!mine) { left--; back = i * DT; r0 = len(k->togo); v0 = len(s.vel); stray = 0; ph0 = k->phase; } }
            w.step(); if (!mine && i % 6 == 0 && k->gap > 25 && k->phase != Dock::Held) for (V3 p : rig->pts) { V3 x = unrot(k->frame(), s.pos + rot(s.q, p) - k->zero()); if (k->room(x) < 0) { if (!cut && getenv("CUT")) printf("  cut %d at %.0f s ph %d: %.0f %.0f %.0f gap %.0f back %.0f\n", a, i * DT, k->phase, x.x, x.y, x.z, k->gap, back); cut = true; } } if (back > 0 && !mine) stray = std::max(stray, len(k->togo) - r0);
        }
        bool ok = k->phase == Dock::Held || k->phase == Dock::Hold; double took = i * DT - back; lost += !ok; hits += cut; sum += took; most = std::max(most, took); bool far = stray > 1500 && r0 < 4000 || took > 200; odd += far;
        if (!ok || far) printf("   %s %d: %s given back at %.0f s, %.0f m off at %.0f m/s in phase %d, then %.0f s, strayed %.0f m\n", ship, a, ok ? "" : "LOST", back, r0, v0, ph0, took, stray);
    }
    printf("TOGGLE %s: %d of %d alongside, %d on a strange way, %d through metal, %.0f s on average after the last change, %.0f s at most\n", ship, n - lost, n, odd, hits, sum / n, most); return lost;
}
int main(int argc, char** argv) {
    const bool halt = argc > 1 && !strcmp(argv[1], "halt");      // only the last part
    if (argc > 4 && !strcmp(argv[1], "toggle")) return toggle_(atoi(argv[2]), atoi(argv[3]), argv[4]);
    if (argc > 4 && !strcmp(argv[1], "long")) return long_(argv[2], atof(argv[3]), atof(argv[4]));
    if (argc > 3 && !strcmp(argv[1], "home")) return home_(argv[2], atoi(argv[3]));
    if (argc > 4 && !strcmp(argv[1], "round")) return round_(atoi(argv[2]), atoi(argv[3]), argv[4]);
    static const char* P[] = {"far", "line", "slide", "touch", "pull", "held", "leave", "back", "hold", "hand"}; bool loud = argc > 1; char b[300];
    if (!halt) for (const char* n : {"spine", "destroyer", "sniper", "carrier", "titan", "patrol", "tug", "freighter", "frigate", "survey", "interceptor", "smuggler", "gunboat", "ram", "missile", "courier", "jammer", "armored", "privateer", "greyhound", "wolfhound", "hermit", "mammoth", "crane", "tortoise", "mastiff", "hyena", "dispatch", "reaver", "fast"}) {
        if (const char* o = getenv("ONLY"); o && strcmp(o, n)) continue; auto d = Design::load(std::string(DATA_DIR) + "/" + n + ".ship"); auto rig = rigOf(d); int k0 = 0; for (auto& z : rig->noz) k0 += !z.kind; printf("== %s: %d small nozzles, lock at %.0f %.0f %.0f, bow %.0f\n", n, k0, rig->port.x, rig->port.y, rig->port.z, rig->bow);
        for (int hurt = 0; hurt < 2; hurt++) {
            World w(7); int id = w.spawn(n, d, {0, 0, 0}, {.3, 1, 0}); Ship& s = *w.find(id); auto k = std::make_shared<Dock>(); k->rig = rig; k->site = 0; V3 far = norm(V3{-.7, .5, -.2}) * 2.2e4; k->at = far; k->berth = Dock::nearest(far, {}); k->cx = std::max(3400., 2850 + rig->bow - rig->port.x); s.dk = k; s.push = 5; s.vel = {30, -20, 10};
            if (hurt) { DamageResult r; for (size_t m = 0; m < d->modules.size(); m++) if (d->modules[m].type == Mod::Rcs) { for (int c : d->modules[m].cells) s.hull.damageCell(c, 1e12, r); break; } s.hull.refresh(r); }
            int was = -1, done = -1; double fastest = 0, jolt = 0; V3 v0; bool still = true;
            for (int i = 0; i < 60 * 900; i++) {
                v0 = s.vel; auto mid = [&] { return s.pos + rot(s.q, s.hull.com); }; V3 p0 = mid(), c0 = s.hull.com; w.step(); p0 = p0 + rot(s.q, s.hull.com - c0); fastest = std::max(fastest, len(s.vel)); if (k->phase > 0 && k->phase < 5) jolt = std::max(jolt, len(s.vel - v0) / DT);
                still &= len(mid() - p0 - s.vel * DT) < .3 || k->phase == Dock::Held;                          // nothing carries the ship but its own speed
                if (k->phase != was) { if (loud || !hurt) printf("   %6.1f s  %-5s  v %.2f  off %.1f %.1f %.1f  tilt %.2f gap %.2f\n", i * DT, P[k->phase], len(s.vel), k->togo.x, k->togo.y, k->togo.z, k->tilt, k->gap); was = k->phase; }
                if (loud && i % 600 == 0) printf("      t %.0f %s v %.1f togo %.0f %.0f %.0f rate %.1f %.1f %.1f thr %.2f ret %.2f w %.4f\n", i * DT, P[k->phase], len(s.vel), k->togo.x, k->togo.y, k->togo.z, k->rate.x, k->rate.y, k->rate.z, s.throttle, s.retro, len(s.w));
                if (k->say == Dock::Failed) break; if (k->say) k->say = 0;
                if (k->phase == Dock::Held || k->phase == Dock::Hold) { done = i; break; }
            }
            snprintf(b, 300, "%s%s made fast after %.0f s, %d tries, at most %.0f m/s, %.2f m/s2 near the station", n, hurt ? " with a pod shot away" : "", done * DT, k->tries, fastest, jolt); check(done > 0 && still, b);
            if (done > 0 && !rig->big && !hurt) {
                k->phase = Dock::Leave; k->t = 0; int i = 0; for (; i < 60 * 300 && k->say != Dock::Free; i++) { w.step(); if (k->say != Dock::Free) k->say = 0; } snprintf(b, 300, "%s off again after %.0f s", n, i * DT); check(k->say == Dock::Free, b);
                k->snap(s); k->phase = Dock::Hand; k->t = 0; V3 q = rot(k->frame(), {0, 6, 0}); s.pos += q; s.vel = rot(k->frame(), {0, -4, 0}); bool hit = false; double left = s.hull.left(), back = -9; for (i = 0; i < 60 * 6; i++) { w.step(); hit |= k->say == Dock::Bounced; back = std::max(back, dot(s.vel, rot(k->frame(), {0, 1, 0}))); k->say = 0; }
                snprintf(b, 300, "%s at 4 m/s: thrown back at %.2f m/s, hull %.4f -> %.4f", n, back, left, s.hull.left()); check(hit && k->phase == Dock::Hand && back > 0 && s.hull.left() < left, b);
            }
        }
    }
    puts("== the captain's own hand");
    if (!halt) for (const char* n : {"spine", "destroyer", "sniper", "carrier", "titan", "patrol", "tug", "freighter", "frigate", "survey", "interceptor", "smuggler", "gunboat", "ram", "missile", "courier", "jammer", "armored", "privateer", "greyhound", "wolfhound", "hermit", "mammoth", "crane", "tortoise", "mastiff", "hyena", "dispatch", "reaver", "fast"}) for (int at : {2, 30, 45}) {
        auto d = Design::load(std::string(DATA_DIR) + "/" + n + ".ship"); World w(3); int id = w.spawn(n, d, {}, {.3, 1, 0}); Ship& s = *w.find(id); auto k = std::make_shared<Dock>(); k->rig = rigOf(d); k->site = 0; k->at = norm(V3{-.7, .5, -.2}) * 1.8e4; k->berth = Dock::nearest(k->at, {}); k->cx = std::max(3400., 2850 + k->rig->bow - k->rig->port.x); s.dk = k; s.push = std::max(1., 300 * s.hull.mass / s.thrustMax());
        for (int i = 0; i < 60 * at; i++) w.step(); k->take(s, true); int p0 = k->phase; V3 v0 = s.vel; const double far0 = len(k->togo);
        s.in.throttle = 1; k->push = {1, 0, 0}; for (int i = 0; i < 60 * 3; i++) w.step(); double gained = len(s.vel - v0);
        snprintf(b, 300, "%s taken over after %d s, %.0f m off: %s, three seconds of thrust change the speed by %.1f m/s", n, at, far0, p0 == Dock::Fly ? "flies" : "small nozzles", gained); check((p0 == Dock::Fly || p0 == Dock::Hand) && gained > 2, b);
        k->take(s, false); int i = 0; for (; i < 60 * 600 && k->phase != Dock::Held && k->phase != Dock::Hold && k->say != Dock::Failed; i++) w.step(); snprintf(b, 300, "%s given back: made fast after %.0f s", n, i * DT); check(k->phase == Dock::Held || k->phase == Dock::Hold, b);
    }
    puts("== taken over, and stopped at once: from any speed the pilot was at"); int all = 0;
    for (const char* n : {"patrol", "destroyer", "spine", "freighter", "mammoth", "tug", "survey", "carrier"}) {
        double worst = 0, fast = 0, creep = 0; int tried = 0, hits = 0, whenW = 0; auto d = Design::load(std::string(DATA_DIR) + "/" + n + ".ship"); auto rig = rigOf(d);
        for (int side = 0; side < 4; side++) for (int at = 4; at < 60; at += 4) {
            World w(3); int id = w.spawn(n, d, {}, {.3, 1, 0}); Ship& s = *w.find(id); auto k = std::make_shared<Dock>(); k->rig = rig; k->site = 0; k->at = norm(V3{side & 1 ? -.7 : .7, side & 2 ? .5 : -.6, -.2}) * 1.8e4; k->berth = Dock::nearest(k->at, {}); k->cx = std::max(3400., 2850 + k->rig->bow - k->rig->port.x); s.dk = k; s.push = std::max(1., 300 * s.hull.mass / s.thrustMax());
            for (int i = 0; i < 60 * at; i++) w.step(); if (k->phase == Dock::Held) break; k->take(s, true); if (k->phase != Dock::Hand) continue; tried++; double v0 = len(s.vel); k->stop = s.in.brake = true; s.in.throttle = 0; k->say = 0; bool hit = false; int i = 0; for (; i < 60 * 60 && len(s.vel) > .12; i++) { w.step(); hit |= k->say == Dock::Bounced; } hits += hit; if (i * DT > worst) worst = i * DT, fast = v0, whenW = at; for (int j = 0; j < 300; j++) w.step(); creep = std::max(creep, len(s.vel));
        }
        snprintf(b, 300, "%s: %d times, at worst %.0f s from %.0f m/s (after %d s), %d hit the station, then %.2f m/s", n, tried, worst, fast, whenW, hits, creep); check(!tried || (worst < (rig->bow > 500 ? 60 : 30) && hits <= 3 && creep < 1.5), b); all += hits;
    }
    snprintf(b, 300, "%d of about 150 did not have the room any more", all); check(all <= 7, b);
    printf(bad ? "DOCK FAILED %d\n" : "DOCK PASSED\n", bad); return bad;
}
