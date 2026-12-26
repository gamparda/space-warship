#include <map>
// The 8 km ship: heat, missiles, point defence, and the five end-tier systems.
#include <chrono>
#include <cstdio>
#include "world.h"
static int fails = 0;
#define CHECK(c, ...) do { bool ok = (c); printf("  %s %s", ok ? "ok  " : "FAIL", #c); printf("  " __VA_ARGS__); puts(""); fails += !ok; } while (0)
static auto T() { static auto d = Design::load(DATA_DIR "/titan.ship"); return d; }
static auto C() { static auto d = Design::load(DATA_DIR "/spine.ship"); return d; }
static void run(World& w, double s) { for (int i = 0; i < s * 60; i++) w.step(); }
static double flip(bool store, double& debt, int& torn, double maxDebt = 9) {
    World w; Ship& s = *w.find(w.spawn("t", T(), {}, {1, 0, 0})); s.in.aim = {-1, .001, 0}; s.in.inertia = store; double t = 0; torn = 0; (void)maxDebt;
    while (t < 900 && !(dot(s.bow(), norm(s.in.aim)) > .9998 && len(s.w) < 2e-3)) { w.step(); t += DT; for (auto& e : w.events) torn += e.type == Event::Tear; }
    debt = s.debt; return t;
}
int main() {
    puts("[hull]"); {
        Hull h(T()); World w; Ship& s = *w.find(w.spawn("t", T(), {}, {1, 0, 0}));
        CHECK(h.mass > 1e11, "%.2e t, com %.0f %.0f %.0f", h.mass / 1000, h.com.x, h.com.y, h.com.z);
        CHECK(std::abs(h.com.y) < 60 && std::abs(h.com.z) < 60 && s.turrets.size() == 16);
        double g = s.thrustMax() / h.mass / G0; CHECK(g > .1 && g < 5, "%.2f g", g);
    }
    puts("[inertia store]"); {
        double d0, d1; int n0, n1; double a = flip(false, d0, n0), b = flip(true, d1, n1);
        CHECK(a > 90, "180 deg on thrusters alone: %.0f s", a);
        CHECK(b < 30 && b < a / 4, "with the store: %.0f s, debt %.2f", b, d1);
        CHECK(d1 > .2 && d1 < 1, "one flip stays below the tearing limit"); CHECK(n1 == 0);
        World w; Ship& s = *w.find(w.spawn("t", T(), {}, {1, 0, 0})); s.in.inertia = true; int torn = 0; double top = 0;
        for (int i = 0; i < 60 * 90; i++) { s.in.aim = (i / 1200) % 2 ? V3{1, 0, 0} : V3{-1, .001, 0}; w.step(); top = std::max(top, s.debt); for (auto& e : w.events) torn += e.type == Event::Tear; }
        CHECK(top > .95, "spinning on and on: debt %.2f, %d tears", top, torn);
        s.in.inertia = false; s.in.hold = false; double before = s.debt; run(w, 30); CHECK(s.debt < before - .2, "debt drains %.2f -> %.2f, heat %.2f", before, s.debt, s.h());
    }
    puts("[spinal gun without the inertia store]"); {
        struct Case { int big; double deg, v, limit; }; double pi = 3.14159265358979;
        for (Case c : {Case{1, 3, 0, 1}, Case{1, 3, 300, 1}, Case{1, 10, 300, 45}, Case{0, 1, 300, 4}, Case{0, 10, 300, 12}}) {
            World w(4); double r = c.deg * pi / 180, D = 6e4; int a = w.spawn("a", c.big ? T() : C(), {}, {1, 0, 0}), b = w.spawn("b", C(), {D * std::cos(r), D * std::sin(r) - c.v * 25, 0}, {0, 1, 0}); w.find(b)->vel = {0, c.v, 0};
            Ship& s = *w.find(a); s.in.radar = s.in.hold = true; s.in.target = b; s.in.aim = {1, 0, 0}; run(w, 25); s.in.gun = true;
            double t = 0; while (t < 100 && !(s.gunErr >= 0 && s.gunErr < 1e-4)) { w.step(); t += DT; }
            double off = std::acos(std::clamp(dot(s.bow(), norm(w.find(b)->pos)), -1., 1.)) * 180 / pi; int hit = 0; w.fireSpinal(a); for (int i = 0; i < 60 * 20; i++) { w.step(); for (auto& e : w.events) hit += e.type == Event::Hit && e.spinal == 1; }
            CHECK(t < c.limit && hit, "%s, %.0f deg off, target %.0f m/s: ready in %.1f s with the bow still %.1f deg off, hits %d", c.big ? "titan" : "cruiser", c.deg, c.v, t, off, hit);
        }
        World w; Ship& s = *w.find(w.spawn("t", T(), {}, {1, 0, 0})); s.in.aim = {-1, .001, 0}; double t = 0; while (t < 400 && dot(s.bow(), norm(s.in.aim)) < .999) { w.step(); t += DT; } CHECK(t > 90, "and it is still a heavy ship: half turn in %.0f s", t);
    }
    puts("[strike group]"); {
        auto R = Design::load("game/data/destroyer.ship"), L = Design::load("game/data/sniper.ship");
        // what the sniper does to a captain who waits, raises the field in time, or throws phantoms; own guns firing all the while
        for (int how = 0; how < 4; how++) {
            int shots = 0, hits = 0, aborted = 0; double warn = 0; bool was = false;
            for (int seed = 1; seed <= 3; seed++) {
                World w(seed); int a = w.spawn("t", T(), {}, {1, 0, 0}); Ship& s = *w.find(a); int b = w.spawn("l", L, {2e4, 9.5e4, 0}, {0, -1, 0}, true), c = w.spawn("c", C(), {-3e4, 4e4, 0}, {0, 1, 0});
                s.in.radar = true; s.in.target = c; s.in.weaponsFree = how == 3 || how == 1; w.find(b)->team = w.find(c)->team = 1; bool ab = false; (void)c;
                for (int i = 0; i < 60 * 80; i++) {
                    auto dg = w.dangers(s); double t = 99; bool charge = false; for (auto& d : dg) if (d.kind < 2) { t = std::min(t, d.t); charge |= d.kind == 0; }
                    if (charge) { warn = std::max(warn, t); } if (was && !charge && t > 90) ab = true; was = charge;
                    if (how == 1) s.in.field = t < 6.5;
                    if (how == 2 && t < 8 && s.phantomCd <= 0) w.firePhantoms(a);
                    w.step(); for (auto& e : w.events) { shots += e.type == Event::SpinalFire; hits += e.type == Event::Hit && e.to == a && e.spinal == 1; }
                }
                aborted += ab;
            }
            if (how == 0) CHECK(shots >= 3 && hits * 3 >= shots * 2 && warn > 11, "waiting: %d of %d heavy shots land, warned %.1f s ahead", hits, shots, warn);
            if (how == 1) CHECK(shots >= 3 && hits == 0, "field up in time, guns firing: %d of %d land", hits, shots);
            if (how == 2) CHECK(aborted == 3 && hits == 0, "phantoms: %d of 3 charges aborted, %d hits", aborted, hits);
        }
        {                                                                        // the battery must not open a hole for a heavy shot, and stopping one must not shut the ship down
            int hit = 0, n = 0, hot = 0, fired = 0; World w(3); int a = w.spawn("t", T(), {}, {1, 0, 0}), c = w.spawn("c", C(), {1e4, 5e4, 1e4}, {0, 1, 0}); Ship& s = *w.find(a); s.in.radar = s.in.weaponsFree = s.in.field = true; s.in.target = c; run(w, 25);
            for (int k = 0; k < 24; k++) {
                w.find(c)->hull = Hull(C()); w.find(c)->alive = true; s.heat = 0; s.hot = false; s.energy = s.energyMax(); for (int i = 0; i < 60 * (4 + k % 4) + k * 13; i++) { s.collapse = 0; s.heat = 0; w.step(); fired += s.window > 0; }
                if (s.field < .85) continue;
                w.slugs.push_back(Slug{90000u + k, 777, s.pos + V3{0, -9e4, 0}, s.vel + V3{0, 30000, 0}, 45000, 0, 1}); n++; for (int i = 0; i < 60 * 4; i++) { w.step(); hot += s.hot; for (auto& e : w.events) hit += e.type == Event::Hit && e.to == a && e.spinal == 1; }
            }
            CHECK(n > 15 && hit == 0 && fired > 0, "%d heavy shots against the field with the battery firing: %d get through", n, hit); CHECK(hot == 0, "stopping one does not overheat the ship");
        }
        {                                                                        // destroyers must keep coming back, also against a ship under way
            World w(6); int a = w.spawn("t", T(), {}, {1, 0, 0}); Ship& s = *w.find(a); s.in.radar = true; s.in.throttle = 1; int id[3], n[3] = {}; double far = 0; V3 P[3] = {{5e4, 1e4, 0}, {-5e4, -2e4, 5e3}, {1e4, -5e4, -1e4}};
            for (int i = 0; i < 3; i++) { id[i] = w.spawn("r", R, P[i], norm(-P[i]), true); w.find(id[i])->team = 1; }
            for (int k = 0; k < 60 * 360 && s.alive; k++) { w.step(); for (auto& e : w.events) for (int i = 0; i < 3; i++) n[i] += e.type == Event::Launch && e.spinal == 4 && e.from == id[i]; if (k % 60 == 0) for (int i : id) far = std::max(far, len(w.find(i)->pos - s.pos)); }
            CHECK(std::min({n[0], n[1], n[2]}) >= 8 && far < 1.5e5, "running at full thrust, not shooting back (%.0f m/s): the destroyers launch %d, %d, %d torpedoes and stay within %.0f km", len(s.vel), n[0], n[1], n[2], far / 1e3);
        }
        int cut[2] = {}, land[2] = {};
        for (int seer = 0; seer < 2; seer++) for (int seed = 1; seed <= 3; seed++) {
            World w(seed); int a = w.spawn("t", T(), {}, {1, 0, 0}), b = w.spawn("r", R, {2e3, 4.5e4, 3e3}, {0, -1, 0}, true); Ship& s = *w.find(a); s.in.field = !seer; (void)b;
            for (int i = 0; i < 60 * 75; i++) { bool near = false; for (auto& d : w.dangers(s)) near |= d.kind == 2; s.in.oracle = seer && near; w.step(); for (auto& e : w.events) { cut[seer] += e.type == Event::Intercept && e.spinal == 4; land[seer] += e.type == Event::Hit && e.to == a && e.spinal == 4; } }
        }
        CHECK(land[0] >= 6, "torpedoes ignore the field: %d land, %d shot down", land[0], cut[0]); CHECK(land[1] < land[0] && cut[1] > cut[0], "with the predictive core: %d land, %d shot down", land[1], cut[1]);
        { Hull h(R); size_t k = 0; while (h.d->modules[k].name != "TORP_A") k++; V3 p = h.d->modules[k].center; auto r = h.penetrate(p + V3{0, p.y > 0 ? 200. : -200., 0}, p, 1600); bool up = false; for (int m : r.detonated) up |= m == int(k); CHECK(up, "a gun hit sets off a torpedo canister, %zu cells gone", r.killed.size() + r.severed.size()); }
        { World w; int a = w.spawn("t", T(), {}, {1, 0, 0}), b = w.spawn("l", L, {0, 9e4, 0}, {0, -1, 0}); Ship& l = *w.find(b); l.in.target = a; run(w, 4); DamageResult r; for (size_t m = 0; m < l.hull.mods.size(); m++) if (auto& q = l.hull.d->modules[m].name; q > "CAP_2" && q < "CAP_7") for (int i : l.hull.d->modules[m].cells) l.hull.damageCell(i, 1e9, r); l.hull.refresh(r); w.step(); w.fireSpinal(b); double E = 0; for (int i = 0; i < 60 * 11; i++) { w.step(); for (auto& g : w.slugs) if (g.spinal == 1) E = g.energy; } CHECK(E > 0 && E < 26000, "with two drums of six left the sniper shoots at %.0f of 45000", E); }
    }
    puts("[hand on the helm]"); {
        for (int big = 0; big < 2; big++) {
            World w; Ship& s = *w.find(w.spawn("t", big ? T() : C(), {}, {1, 0, 0})); double k = 57.29578; s.in.inertia = big; s.in.manual = true; s.in.right = 1; run(w, 4); V3 b = s.bow(); double yaw = std::atan2(b.y, b.x) * k; CHECK(yaw < -3 && std::abs(b.z) < .02, "%s: D turns to starboard, %.0f deg in 4 s", big ? "titan with the store" : "cruiser", yaw);
            s.in.right = 0; run(w, 10); V3 stop = s.bow(); double back = std::atan2(stop.y, stop.x) * k; run(w, 20); CHECK(len(s.w) < 1e-3 && !s.in.manual && std::acos(std::min(1., dot(stop, s.bow()))) * k < .2 && back < yaw, "let go: it stops at %.0f deg and stays there", back);
            s.in.manual = true; s.in.up = 1; run(w, 4); CHECK(s.bow().z > stop.z + .05, "W lifts the bow"); s.in.up = 0; run(w, 12);
        }
        World w; Ship& s = *w.find(w.spawn("t", T(), {}, {1, 0, 0})); s.in.manual = true; s.in.right = 1; run(w, 20); double yaw = std::acos(std::min(1., s.bow().x)) * 57.3; CHECK(yaw > 3 && yaw < 40, "without the store the big ship answers slowly: %.0f deg in 20 s", yaw);
    }
    puts("[the helm follows the view]"); {
        struct Look { const char* n; V3 eye, head, bow; double up, right; V3 to; };
        for (Look l : {Look{"behind, D", {1, 0, 0}, {0, 0, 1}, {1, 0, 0}, 0, 1, {0, -1, 0}}, Look{"behind, W", {1, 0, 0}, {0, 0, 1}, {1, 0, 0}, 1, 0, {0, 0, 1}}, Look{"from ahead, D", {-1, 0, 0}, {0, 0, 1}, {1, 0, 0}, 0, 1, {0, 1, 0}},
                       Look{"from above, D", {0, 0, -1}, {1, 0, 0}, {1, 0, 0}, 0, 1, {0, -1, 0}}, Look{"from above, S", {0, 0, -1}, {1, 0, 0}, {0, 1, 0}, -1, 0, {-1, 0, 0}}, Look{"from the side, W", {0, 1, 0}, {0, 0, 1}, {1, 0, 0}, 1, 0, {0, 0, 1}},
                       Look{"bow straight up, D", norm({1, 0, 1}), {0, 0, 1}, {0, 0, 1}, 0, 1, {0, -1, 0}}, Look{"at the sky, W", norm({.3, 0, 1}), {0, 0, 1}, norm({1, .05, 0}), 1, 0, {0, 0, 1}}, Look{"at the sky, D", norm({.3, 0, 1}), {0, 0, 1}, {1, 0, 0}, 0, 1, {0, -1, 0}}, Look{"from the side, D", {0, 1, 0}, {0, 0, 1}, {1, 0, 0}, 0, 1, {0, -1, 0}}}) {
            World w; Ship& s = *w.find(w.spawn("t", C(), {}, l.bow)); V3 b0 = s.bow(); s.in.manual = true; s.in.up = l.up; s.in.right = l.right; s.in.eye = l.eye; s.in.head = l.head; run(w, 4); V3 m = s.bow() - b0;
            CHECK(len(m) > .03 && dot(norm(m), l.to) > .97, "%s: the bow goes that way (%.2f of the way it went)", l.n, dot(norm(m), l.to));
        }
        for (int big = 0; big < 2; big++) for (double roll : {.4, .9, 2.}) for (int up = 0; up < 2; up++) {      // a rolled ship answers just as straight
            World w; Ship& s = *w.find(w.spawn("t", big ? T() : C(), {}, {1, 0, 0})); s.q = normq(axisAngle({1, 0, 0}, roll) * s.q); V3 b0 = s.bow(); s.in.manual = true; s.in.up = up; s.in.right = !up; s.in.eye = norm({.3, 0, 1}); s.in.head = {0, 0, 1};
            run(w, big ? 12 : 5); V3 m = s.bow() - b0, to = up ? V3{0, 0, 1} : V3{0, -1, 0}; CHECK(len(m) > .01 && dot(norm(m), to) > .97, "class %d rolled %.1f, %s: straight to %.2f", big, roll, up ? "W" : "D", dot(norm(m), to));
        }
        for (int k = 0; k < 3; k++) { World w; Ship& s = *w.find(w.spawn("t", T(), {}, {1, 0, 0})); s.in.inertia = true; double top = 0; int torn = 0;
            for (int i = 0; i < 60 * 60; i++) { int n = i / 90; s.in.manual = true; s.in.right = k == 0 ? 1 : n % 2 ? 1 : -1; s.in.up = k == 2 ? n / 2 % 2 ? 1 : -1 : 0; w.step(); top = std::max(top, s.debt); for (auto& e : w.events) torn += e.type == Event::Tear; }
            s.in.up = s.in.right = 0; run(w, 60); CHECK((k ? top > 1 && torn : top < 1 && !torn) && s.alive && len(s.w) < 3e-3, "a restless helm for a minute, way %d: debt may go past the limit and the hull pays, %.0f%%, %d tears, comes to rest %.4f", k, top * 100, torn, len(s.w)); }
    }
    puts("[the bow follows the target]"); {
        for (int hold : {2, 6, 30}) {                                            // same for a heavy hand on the helm
            World w(4); Ship& s = *w.find(w.spawn("t", T(), {}, {1, 0, 0})); s.in.inertia = true; double top = 0; int torn = 0; auto go = [&](double t) { for (int i = 0; i < t * 60; i++) { w.step(); top = std::max(top, s.debt); for (auto& e : w.events) torn += e.type == Event::Tear; } };
            for (int k = 0; k < 3; k++) { s.in.manual = true; s.in.right = k % 2 ? -1 : 1; go(hold); s.in.right = 0; go(4); }
            go(15); CHECK(top < 1 && torn == 0 && len(s.w) < 2e-3, "helm held %d s three times with the store on: debt peaks at %.0f%%, %d tears, rate left %.4f", hold, top * 100, torn, len(s.w));
        }
        {                                                                        // a captain who keeps switching targets with the store on must not tear the ship apart
            World w(4); int a = w.spawn("t", T(), {}, {1, 0, 0}), b = w.spawn("e", C(), {0, 6e4, 0}, {1, 0, 0}), c = w.spawn("f", C(), {0, -6e4, 0}, {1, 0, 0}); Ship& s = *w.find(a); s.in.radar = s.in.inertia = true; run(w, 2); s.in.gun = true; double top = 0; int torn = 0;
            for (int i = 0; i < 60 * 80; i++) { if (i % 1200 == 0) s.in.target = i / 1200 % 2 ? c : b; w.step(); top = std::max(top, s.debt); for (auto& e : w.events) torn += e.type == Event::Tear; }
            CHECK(top < 1 && torn == 0, "switching targets for 80 s with the store on: debt peaks at %.0f%%, %d tears", top * 100, torn);
        }
        for (int radar = 0; radar < 2; radar++) {
            World w(3); int a = w.spawn("t", T(), {}, {1, 0, 0}), b = w.spawn("e", C(), {0, 6e4, 5e3}, {1, 0, 0}); Ship& s = *w.find(a); Ship& o = *w.find(b); o.in.radar = true; o.vel = {300, 0, 0}; s.in.radar = radar; s.in.inertia = true; run(w, 1); s.in.target = b; s.in.gun = true; run(w, 14);
            double worst = 0; int lv = s.tracks[b].level; for (int i = 0; i < 60 * 12; i++) { w.step(); worst = std::max(worst, std::acos(std::min(1., dot(s.bow(), norm(o.pos - s.pos)))) * 57.3); }
            CHECK(worst < 5, "radar %s, lock %d -> %d: bow stays within %.1f deg", radar ? "on" : "off", lv, s.tracks[b].level, worst);
            s.in.gun = false; s.in.manual = true; s.in.right = 1; run(w, 3); s.in.right = 0; run(w, 8); V3 h = s.bow(); run(w, 10); CHECK(std::acos(std::min(1., dot(h, s.bow()))) * 57.3 < .3, "after the helm it holds");
        }
    }
    puts("[engines and the short jump]"); {
        { World w; Ship& s = *w.find(w.spawn("t", T(), {}, {1, 0, 0})); s.in.throttle = 1; run(w, 60); double v = len(s.vel); CHECK(v > 1000 && v < 1500 && !s.hot, "one minute of full thrust: %.0f m/s, heat %.2f", v, s.h());
          DamageResult r; for (auto& m : s.hull.d->modules) if (m.type == Mod::Engine) { for (int i : m.cells) s.hull.damageCell(i, 1e9, r); break; } s.hull.refresh(r); run(w, 30); CHECK(std::acos(std::min(1., s.bow().x)) * 57.3 < 2, "with one engine gone it still flies straight, %.2f deg", std::acos(std::min(1., s.bow().x)) * 57.3); }
        { World w(2); int a = w.spawn("t", T(), {}, {1, 0, 0}), b = w.spawn("r", C(), {1e5, 4e5, 2e4}, {0, 1, 0}), m = w.spawn("m", C(), {-4e4, 0, 0}, {1, 0, 0}); Ship& s = *w.find(a); Ship& o = *w.find(b); o.vel = {0, 1310, 0}; s.in.radar = true; s.in.target = b; run(w, 8);
          Ship& h = *w.find(m); h.in.radar = true; h.in.target = a; run(w, 25); int lk = h.tracks[a].level; w.fireMissiles(m); run(w, 3); double d0 = len(o.pos - s.pos), e0 = s.energy, t = 0; bool go = w.startWarp(a, o.pos - s.pos); while (s.warpT > 0 && t < 20) { w.step(); t += DT; }
          double d1 = len(o.pos - s.pos), dv = len(o.vel - s.vel); int chasing = 0; for (auto& q : w.missiles) chasing += q.target == a; run(w, .1);
          CHECK(go && t > 4 && d0 > 3e5 && d1 < 2.5e4 && d1 > 1.5e4 && dv < 60, "jump after a runaway: %.0f km -> %.0f km after %.1f s, closing speed left %.0f m/s", d0 / 1e3, d1 / 1e3, t, dv);
          CHECK(s.energy < e0 * .5 && s.h() > .25 && s.warpCd > 30 && lk >= 3 && h.tracks[a].level < 3 && chasing == 0, "costs energy and heat, shakes off locks (%d -> %d) and missiles", lk, h.tracks[a].level); CHECK(!w.startWarp(a, {1, 0, 0}), "no second jump at once"); }
        { World w; int a = w.spawn("t", T(), {}, {1, 0, 0}); Ship& s = *w.find(a); s.vel = {0, 300, 0}; w.startWarp(a, {0, 0, 1}); run(w, 6); CHECK(std::abs(s.pos.z - 1.5e5) < 10 && std::abs(s.vel.y - 300) < 1, "free jump: %.0f km, speed kept", s.pos.z / 1e3);
          Ship& u = *w.find(w.spawn("u", T(), {0, 5e4, 0}, {1, 0, 0})); w.startWarp(u.id, {0, 1, 0}); run(w, 1); DamageResult r; for (auto& m : u.hull.d->modules) if (m.type == Mod::Ring) for (int i : m.cells) u.hull.damageCell(i, 1e9, r); u.hull.refresh(r); run(w, 6); CHECK(u.pos.y < 6e4, "no ring, no jump"); }
    }
    puts("[blackout keeps the heading]"); {
        for (int big = 0; big < 2; big++) {
            World w(4); int a = w.spawn("a", big ? T() : C(), {}, {1, 0, 0}), b = w.spawn("b", C(), {6e4, 0, 0}, {0, 1, 0}); Ship& s = *w.find(a); s.in.radar = s.in.gun = true; s.in.inertia = big; s.in.target = b; s.in.aim = norm(V3{.5, -.8, 0});
            double t = 0; while (t < 150 && !(s.gunErr >= 0 && s.gunErr < 5e-4 && t > 30)) { w.step(); t += DT; }
            w.fireSpinal(a); while (s.blackout <= 0) w.step();
            V3 bow = s.bow(); double dark = 0, after = 0; for (int i = 0; i < 60 * 32; i++) { w.step(); double e = std::acos(std::clamp(dot(bow, s.bow()), -1., 1.)) * 57.3; (s.blackout > 0 ? dark : after) = std::max(s.blackout > 0 ? dark : after, e); }
            CHECK(dark < .1 && after < 1.5, "%s after the spinal shot: bow drifts %.2f deg dark, %.2f deg while the lock returns", big ? "titan" : "cruiser", dark, after);
        }
        World w; Ship& s = *w.find(w.spawn("t", T(), {}, {1, 0, 0})); s.in.inertia = true; s.in.aim = {-1, .001, 0}; run(w, 6); double fast = len(s.w) * 57.3; s.blackout = 10; run(w, 4); CHECK(fast > 10 && len(s.w) * 57.3 < 3, "power lost mid-turn: %.1f -> %.1f deg/s, debt %.2f", fast, len(s.w) * 57.3, s.debt);
        double e = 9, t = 0; while (t < 400 && !((e = std::acos(std::clamp(dot(s.bow(), norm(s.in.aim)), -1., 1.))) < .02 && len(s.w) < 2e-3)) { w.step(); t += DT; } CHECK(e < .02, "and still arrives, %.0f s later", t);
    }
    puts("[heat]"); {
        World w; Ship& s = *w.find(w.spawn("t", T(), {}, {1, 0, 0})); s.in.throttle = 1; run(w, 120); double steady = s.h();
        CHECK(steady > .1 && steady < .8, "full thrust alone settles at %.2f", steady);
        s.heat = 1.1 * s.spec().heat_j; bool hot = false; for (int i = 0; i < 60; i++) { w.step(); for (auto& e : w.events) hot |= e.type == Event::Overheat; }
        CHECK(hot && s.hot, "overheats"); s.in.field = s.in.oracle = true; run(w, 1); CHECK(s.field == 0 && !s.in.oracle, "systems trip");
        double t = 0; while (s.hot && t < 200) { w.step(); t += DT; } CHECK(t > 5 && t < 60, "recovers after %.0f s", t);
        World v; Ship& r = *v.find(v.spawn("t", T(), {}, {1, 0, 0})); DamageResult q; for (auto& m : T()->modules) if (m.type == Mod::Radiator) for (int c : m.cells) r.hull.damageCell(c, 1e9, q); r.hull.refresh(q);
        r.heat = 1.1 * r.spec().heat_j; r.hot = true; run(v, t); CHECK(r.hot, "without radiators still at %.2f", r.h());
    }
    {   // everything at once must not be sustainable
        World w; Ship& s = *w.find(w.spawn("t", T(), {}, {1, 0, 0})); s.in.throttle = 1; s.in.radar = s.in.field = s.in.oracle = true; double top = 0, t = 0; while (t < 240 && !s.hot) { s.in.oracle = true; w.step(); t += DT; top = std::max(top, s.h()); }
        CHECK(top > .5, "engines, radar, field and oracle together: heat reaches %.2f (%s after %.0f s)", top, s.hot ? "tripped" : "holding", t);
    }
    puts("[missiles and point defence]"); {
        auto salvo = [&](bool pd, std::shared_ptr<const Design> from, std::shared_ptr<const Design> to, int& shot, int& hits, int& cut) {
            World w(9); int a = w.spawn("a", from, {}, {1, 0, 0}), b = w.spawn("b", to, {5e4, 3000, 0}, {0, 1, 0}); Ship& s = *w.find(a); Ship& o = *w.find(b); s.in.radar = true; s.in.target = b;
            if (!pd) { DamageResult r; for (auto& m : to->modules) if (m.type == Mod::Pd) for (int c : m.cells) o.hull.damageCell(c, 1e9, r); o.hull.refresh(r); }
            run(w, 20); w.fireMissiles(a); shot = hits = cut = 0; for (int i = 0; i < 60 * 40; i++) { w.step(); for (auto& e : w.events) { shot += e.type == Event::Launch; hits += e.type == Event::Hit && e.spinal == 2; cut += e.type == Event::Intercept; } }
            return !o.alive;
        };
        int n, h, c; salvo(false, C(), C(), n, h, c); CHECK(n == 6 && h >= 4 && c == 0, "cruiser salvo, no defence: %d fired, %d hit", n, h);
        salvo(true, C(), C(), n, h, c); CHECK(c >= 2, "against point defence: %d fired, %d cut down, %d hit", n, c, h);
        salvo(true, C(), T(), n, h, c); CHECK(c == n, "against the titan: %d of %d cut down", c, n);
        bool dead = salvo(true, T(), C(), n, h, c); CHECK(n == 48 && h > 5, "titan salvo saturates a cruiser: %d fired, %d cut, %d hit, dead %d", n, c, h, dead);
    }
    puts("[distortion field]"); {
        auto rain = [&](bool on, double energy, int count, int& down, double& load) {
            World w(5); int a = w.spawn("t", T(), {}, {0, 1, 0}); Ship& s = *w.find(a); s.in.field = on; run(w, 5); down = 0; load = 0;
            for (int i = 0; i < count; i++) { V3 at{-6e4, (w.rng.uni() - .5) * 3000, (w.rng.uni() - .5) * 700}; w.slugs.push_back({uint32_t(9000 + i), 99, at, {1e4, 0, 0}, energy, 0, 0}); for (int k = 0; k < 12; k++) { w.step(); load = std::max(load, s.load); for (auto& e : w.events) down += e.type == Event::FieldDown; } }
            int n = 0; for (int k = 0; k < 600; k++) { w.step(); load = std::max(load, s.load); for (auto& e : w.events) down += e.type == Event::FieldDown; } n = int(s.hits.size()); return n; };
        int d; double l; int open = rain(false, 120, 60, d, l), shut = rain(true, 120, 60, d, l);
        CHECK(open > 40 && shut < open / 10, "60 slugs: %d land with the field down, %d with it up (load %.2f)", open, shut, l);
        rain(true, 1600, 60, d, l); CHECK(d >= 1, "heavy fire overloads it: %d collapse", d);
        World w(6); int a = w.spawn("t", T(), {}, {0, 1, 0}), b = w.spawn("c", C(), {5e4, 0, 0}, {0, 1, 0}); Ship& s = *w.find(a); s.in.radar = s.in.field = s.in.weaponsFree = true; s.in.target = b; int fired = 0, closed = 0; double dead = 0;
        for (int i = 0; i < 60 * 60; i++) { w.step(); for (auto& e : w.events) { if (e.type == Event::Lame || e.type == Event::Killed) dead = i * DT; if (e.type == Event::Fire && e.from == a) { fired++; closed += s.field > .05 && s.window <= 0; } } }
        CHECK(fired >= 4 && closed == 0 && dead > 0, "batteries fire only through windows: %d shots, target crippled at %.0f s", fired, dead);
    }
    puts("[nano rebuild]"); {
        World w(3); Ship& s = *w.find(w.spawn("t", T(), {}, {1, 0, 0})); auto live = [&] { int n = 0; for (int i = 0; i < T()->count(); i++) n += s.hull.alive(i); return n; };
        int full = live(); s.hull.penetrate({1500, -3000, 60}, {1500, 3000, 60}, 40000); int hurt = live(); s.matter = .5;
        run(w, 20); CHECK(live() == hurt, "no growth unless ordered"); s.in.nano = true; double t = 0; while (live() < full && t < 200) { w.step(); t += DT; }
        CHECK(hurt < full - 10 && live() == full, "%d cells lost, regrown in %.0f s, matter left %.2f, heat %.2f", full - hurt, t, s.matter, s.h());
        s.hull.penetrate({1500, -3000, 60}, {1500, 3000, 60}, 40000); s.matter = 0; hurt = live(); run(w, 20); CHECK(live() == hurt, "nothing to build with");
        Ship& o = *w.find(w.spawn("c", C(), {9000, 0, 0}, {1, 0, 0})); o.alive = false; run(w, 20); CHECK(live() > hurt, "eats a wreck and goes on: +%d", live() - hurt);
    }
    puts("[power trunks]"); {
        auto cut = [&](Hull& h, std::initializer_list<std::pair<int, int>> L) { DamageResult r; for (auto [y, z] : L) for (int x = 40; x <= 41; x++) h.damageCell(h.d->idx(x, y, z), 1e9, r); h.refresh(r); int n = 0; for (size_t k = 0; k < h.mods.size(); k++) n += T()->modules[k].type == Mod::Turret && h.mods[k].powered; return n; };
        Hull a(T()); int one = cut(a, {{12, 12}}), three = cut(a, {{12, 16}, {16, 12}}); CHECK(one == 16 && three == 16, "one trunk cut: %d batteries lit, three cut: %d", one, three);
        World w(4); Ship& s = *w.find(w.spawn("t", T(), {}, {1, 0, 0})); DamageResult r; for (int x = 40; x <= 41; x++) for (int y = 0; y < 29; y++) for (int z = 0; z < 29; z++) if (T()->type[T()->idx(x, y, z)] == Mod::Conduit) s.hull.damageCell(T()->idx(x, y, z), 1e9, r);
        s.hull.refresh(r); double dark = s.hull.efficiency(Mod::Turret); s.in.nano = true; double t = 0; while (s.hull.efficiency(Mod::Turret) < .99 && t < 60) { w.step(); t += DT; }
        CHECK(dark < .1 && t < 60, "all trunks cut: dark, foundry relights the bow in %.0f s", t);
    }
    puts("[a big ship is hurt too]"); {
        for (int big = 0; big < 2; big++) { double left[2]; for (int k = 0; k < 2; k++) { World w(5); Ship& s = *w.find(w.spawn("s", big ? T() : C(), {}, {1, 0, 0})); for (int i = 0; i < 60 * 30; i++) { s.debt = k ? 3 : 1.05; w.step(); } left[k] = s.hull.left(); }
            CHECK(left[0] < .995 && left[0] > .9 && left[1] < left[0] - .03 && left[1] < .95, "%s, 30 s past the inertia limit: %.1f%% of the hull left just over it, %.1f%% at three times it", big ? "titan" : "cruiser", left[0] * 100, left[1] * 100); }
        Hull h(T()); int n = 0; for (int i = 0; i < 40; i++) n += int(h.penetrate({-3000. + i * 150, -3000, 40. * (i % 5)}, {-3000. + i * 150, 3000, 40. * (i % 5)}, 120).killed.size());
        CHECK(n >= 15 && h.left() > .97, "40 light shells break %d cells of its plate, %.1f%% left", n, h.left() * 100);
    }
    puts("[destroyer and sniper]"); {
        auto R = Design::load("game/data/destroyer.ship"), L = Design::load("game/data/sniper.ship");
        { World w; Ship& s = *w.find(w.spawn("d", R, {}, {1, 0, 0})); s.in.throttle = 1; run(w, 6); double a0 = len(s.acc), v0 = len(s.vel); CHECK(a0 > 10 * G0 && w.dash(s), "it pulls %.1f g and dashes", a0 / G0); CHECK(!w.dash(s), "not twice"); s.in.throttle = 0; run(w, 3); double a1 = len(s.acc); run(w, 5);
          CHECK(a1 > 2.2 * a0 && len(s.vel) - v0 > 1500 && s.throttle < .05 && s.dashT <= 0 && s.h() < 1, "the dash: %.0f g for %.0f m/s more, then the ordered throttle again, heat %.0f%%", a1 / G0, len(s.vel) - v0, s.h() * 100); run(w, 34); CHECK(w.dash(s), "ready again"); }
        { World w; Ship& c = *w.find(w.spawn("c", C(), {}, {1, 0, 0})); CHECK(!w.dash(c), "a cruiser cannot"); }
        int hit = 0, dead = 0, worst = 0; double dark = 0, power = 0;
        for (int sd = 1; sd <= 5; sd++) {
            World w(sd); int a = w.spawn("s", L, {}, {1, 0, 0}), b = w.spawn("c", C(), {2e5, 0, 0}, {.3, 1, 0}); Ship &s = *w.find(a), &o = *w.find(b); s.in.radar = o.in.radar = true; s.in.target = b; s.in.gun = true; o.in.target = a; run(w, 45);
            if (sd == 1) CHECK(s.tracks[b].level == 4 && o.tracks[a].level < 4, "at 200 km the telescope picks out single parts (level %d), a cruiser does not (%d)", s.tracks[b].level, o.tracks[a].level);
            for (size_t m = 0; m < o.hull.mods.size(); m++) if (o.hull.d->modules[m].type == Mod::Reactor) s.in.part = int(m);
            w.fireSpinal(a); for (int i = 0; i < 60 * 18; i++) { w.step(); dark = std::max(dark, s.blackout); for (auto& e : w.events) hit += e.type == Event::Hit && e.to == b && e.spinal == 1; }
            int n = 0; for (auto& m : o.hull.mods) n += m.eff <= 0; dead += n; worst = std::max(worst, n); power += o.hull.efficiency(Mod::Reactor) / 5;
        }
        CHECK(hit >= 4 && power < .9 && dark > 20, "five shots from 200 km at a cruiser's reactor: %d hit, %.0f%% of its power left on average, %d parts lost (%d at worst), then %.0f s in the dark", hit, power * 100, dead, worst, dark);
    }
    puts("[many locks at once]"); {
        auto R = Design::load("game/data/destroyer.ship"), L = Design::load("game/data/sniper.ship"); int most = 0, guns = 0, kills = 0, fired = 0; bool alive = true; std::vector<int> hit;
        World w(1); int a = w.spawn("t", T(), {}, {1, 0, 0}); Ship& s = *w.find(a); s.in.radar = s.in.weaponsFree = true; s.faultT = 1e9;          // broken rooms have their own test
        for (int i = 0; i < 24; i++) { double an = i * 2.4 + 1; V3 p = V3{std::cos(an), std::sin(an), .25 * (i % 5 - 2)} * (i % 8 == 3 ? 1e5 : 5.5e4); w.find(w.spawn("e", i % 8 == 3 ? L : R, p, norm(-p), true))->team = 1; }
        for (int k = 0; k < 60 * 70; k++) {
            w.step(); int n = 0; for (int i : s.locks) n += s.tracks[i].level >= 3; most = std::max(most, n); std::vector<int> t; for (auto& u : s.turrets) if (u.onTarget && std::find(t.begin(), t.end(), u.target) == t.end()) t.push_back(u.target); guns = std::max(guns, int(t.size()));
            for (auto& e : w.events) if (e.type == Event::Fire && e.from == a) { fired++; if (std::find(hit.begin(), hit.end(), e.to) == hit.end()) hit.push_back(e.to); }
        }
        alive = s.alive; kills = s.kills; CHECK(alive && most >= 16 && guns >= 4 && hit.size() >= 6 && fired > 24, "24 ships, no orders: %d firing solutions, battery on %d ships at once, %zu shot at, %d rounds, %d kills", most, guns, hit.size(), fired, kills);
        World v(2); int c = v.spawn("t", T(), {}, {1, 0, 0}); Ship& q = *v.find(c); q.in.radar = true; std::vector<int> e; for (int i = 0; i < 5; i++) e.push_back(v.spawn("e", C(), {4e4, (i - 2) * 1.2e4, 0}, {-1, 0, 0}));
        run(v, 2); q.in.target = e[0]; run(v, 16); v.fireMissiles(c); run(v, 4); std::map<int, int> n; for (auto& m : v.missiles) n[m.target]++; CHECK(n.size() == 5 && n[e[0]] >= 20, "one salvo goes to %zu ships, %d of it to the designated one", n.size(), n[e[0]]);
        DamageResult r; int before = q.channels(); for (auto& m : q.hull.d->modules) if (m.type == Mod::Sensor) { for (int i : m.cells) q.hull.damageCell(i, 1e9, r); break; } q.hull.refresh(r); run(v, 1); CHECK(q.channels() < before, "a lost sensor costs channels: %d -> %d", before, q.channels());
        v.find(e[0])->alive = false; run(v, 3); CHECK(q.in.target >= 0 && q.in.target != e[0], "after a kill the next one is designated");
    }
    puts("[phantom fleet]"); {
        {                                                                        // enemy captains must fall for them, also when they are close
            auto R = Design::load("game/data/destroyer.ship"), L = Design::load("game/data/sniper.ship"); double real = 0, any = 0;
            for (int sd = 1; sd <= 16; sd++) {
                World w(sd); int a = w.spawn("t", T(), {}, {1, 0, 0}); Ship& s = *w.find(a); s.in.radar = true; std::vector<int> id;
                for (int i = 0; i < 4; i++) { V3 p = V3{std::cos(i * 2.4 + sd), std::sin(i * 2.4 + sd), .1 * i} * (i == 1 ? 1e5 : 5e4); id.push_back(w.spawn("e", i == 1 ? L : R, p, norm(-p), true)); w.find(id[i])->team = 1; }
                run(w, 20 + 2 * (sd % 6)); w.firePhantoms(a);
                for (int k = 0; k < 60 * 45 && s.alive; k++) { w.step(); if (k % 30 == 0) for (int i : id) if (Ship* o = w.find(i); o->alive && o->in.target >= 0) { any++; real += o->in.target == a; } }
            }
            CHECK(real / any < .5, "in the 45 s after the flash enemy captains aim at the real ship %.0f%% of the time", 100 * real / any);
        }
        World w(8); int a = w.spawn("t", T(), {}, {0, 1, 0}), b = w.spawn("c", C(), {9e4, 0, 0}, {-1, 0, 0}); Ship& o = *w.find(b); o.in.radar = true; o.in.target = a; run(w, 25);
        CHECK(o.tracks[a].level >= 3); int al = w.find(a)->alias; w.firePhantoms(a); run(w, 1); CHECK(w.ships.size() == 5 && o.in.target == -1, "lock broken, four contacts"); (void)al;
        run(w, 14); int n = 0; for (auto& [k, t] : o.tracks) n += t.level >= 2; CHECK(n == 4, "%d tracks", n); std::vector<int> ids; for (auto& s : w.ships) ids.push_back(s->alias); std::sort(ids.begin(), ids.end()); CHECK(std::unique(ids.begin(), ids.end()) == ids.end(), "unique names");
        int ph = -1; for (auto& s : w.ships) if (!s->real()) ph = s->id;
        w.slugs.push_back({7777, b, w.find(ph)->pos + V3{5000, 0, 0}, {-1e4, 0, 0}, 1600, 0, 3}); run(w, .4); CHECK(w.find(ph)->hits.empty(), "shots pass through");
        o.in.target = ph; bool un = false; for (int i = 0; i < 3000 && !un; i++) { w.step(); for (auto& e : w.events) un |= e.type == Event::Unmask && e.to == ph; } CHECK(un, "a steady lock unmasks it"); run(w, 60); CHECK(w.ships.size() == 2, "they fade");
    }
    puts("[predictive core]"); {
        World w(2); int a = w.spawn("t", T(), {}, {0, 1, 0}), b = w.spawn("c", C(), {5e4, 0, 0}, {0, 1, 0}); Ship& s = *w.find(a); Ship& o = *w.find(b); o.in.throttle = 1; o.in.aim = {0, 0, 1}; s.in.oracle = s.in.radar = true; run(w, 3);
        V3 p; Q4 q; w.predict(o, 3, p, q); run(w, 3); CHECK(len(p - o.pos) < 60, "3 s ahead: off by %.0f m", len(p - o.pos));
        w.slugs.push_back({555, 99, {-4e4, 700, 100}, {1e4, 0, 0}, 120, 0, 0}); w.step(); auto t = w.threats(s); CHECK(t.size() == 1, "incoming slug seen %.1f s early", t.empty() ? 0. : t[0].t);
        run(w, 6); CHECK(s.hits.size() == 1 && len(s.hits[0].entry - t[0].at) < 120, "lands %.0f m from the mark", s.hits.empty() ? -1 : len(s.hits[0].entry - t[0].at));
    }
    puts("[fleet fight]"); {
        uint64_t h[2]; for (int k = 0; k < 2; k++) {
            World w(11); w.spawn("t", T(), {}, {1, 0, 0}, true); for (int i = 0; i < 4; i++) w.find(w.spawn("c" + std::to_string(i), C(), {6e4, (i - 1.5) * 9000, i * 2000.}, {-1, 0, 0}, true))->team = 1;
            double worst = 0, sum = 0; int n = 60 * 60; for (int i = 0; i < n; i++) { auto a = std::chrono::steady_clock::now(); w.step(); double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - a).count(); worst = std::max(worst, ms); sum += ms; }
            h[k] = w.hash(); int left = 0; for (auto& s : w.ships) left += s->alive && s->team == 1; if (!k) { CHECK(sum / n < 6, "avg %.2f ms, worst %.1f ms per tick; %d cruisers left, titan heat %.2f, hits taken %zu", sum / n, worst, left, w.ships[0]->h(), w.ships[0]->hits.size()); } }
        CHECK(h[0] == h[1], "deterministic");
        World w(12); w.spawn("a", T(), {}, {1, 0, 0}, true); w.spawn("b", T(), {7e4, 9000, 0}, {-1, 0, 0}, true); int i = 0, tears = 0, downs = 0; auto up = [&](int k) { for (auto& s : w.ships) if (s->id == k) return s->alive; return false; };
        for (; i < 60 * 180 && up(1) && up(2); i++) { w.step(); for (auto& e : w.events) { tears += e.type == Event::Tear; downs += e.type == Event::FieldDown; } }
        printf("  titan duel: %s at %.0f s, field collapses %d, tears %d\n", up(1) && up(2) ? "undecided" : "kill", i * DT, downs, tears);
    }
    printf("\n%s (%d failed)\n", fails ? "FAILED" : "ALL PASSED", fails); return fails != 0;
}
