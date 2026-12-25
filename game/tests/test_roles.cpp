// What only one hull can do (fleet3): the privateer's charged shells, the jamming ship's cover, the armoured cruiser's outer box, the courier's soft fold.   test_roles DATADIR
#include "../sim/world.h"
#include "../sim/ups.h"
#include <cstdio>
#include <cmath>
#include <string>
static int bad = 0;
#define CHECK(c, ...) do { printf("%s  ", (c) ? "ok  " : "FAIL"); printf(__VA_ARGS__); puts(""); if (!(c)) bad++; } while (0)
int main(int c, char** v) {
    std::string dir = c > 1 ? v[1] : "data"; auto L = [&](const char* n) { return Design::load(dir + "/" + n + ".ship"); };
    {   // charged shells: dark for a while, not again at once, and never by anybody else's shells
        for (const char* n : {"privateer", "gunboat"}) {
            int stuns = 0; double dark = 0, gap = 1e9, last = -1e9; for (int i = 0; i < 8; i++) {
                World w(20 + i); int a = w.spawn("a", L(n), {-6e3, 0, 0}, {1, 0, 0}, true), b = w.spawn("b", L("freighter"), {6e3, 0, 1e3}, {0, 1, 0}); w.find(a)->team = 1; w.find(b)->team = 2; last = -1e9; w.find(b)->in.weaponsFree = false;
                for (int k = 0; k < 60 * 60 && w.find(b)->alive; k++) { w.step(); for (auto& e : w.events) if (e.type == Event::Stun) { stuns++; gap = std::min(gap, k / 60. - last); last = k / 60.; } w.events.clear(); dark += w.find(b)->blackout > 0 ? 1 / 60. : 0; }
            }
            if (std::string(n) == "privateer") { CHECK(stuns >= 8 && dark > 30, "privateer: dark %d times in 8 fights, %.0f s", stuns, dark); CHECK(gap > 13.9, "at the soonest %.0f s after the last", gap); } else CHECK(!stuns, "a gunboat never does it");
        }
    }
    {   // cover: the same ship, the same distance, with the jamming ship beside it, or far off, or silent
        double sol[4]; for (int k = 0; k < 4; k++) {
            World w(5); int e = w.spawn("e", L("gunboat"), {}, {1, 0, 0}), f = w.spawn("f", L("frigate"), {4e4, 0, 0}, {0, 1, 0}), j = k ? w.spawn("j", L("jammer"), {4e4, k == 2 ? 9e4 : 5e3, 0}, {0, 1, 0}) : -1;
            for (int q : {f, j}) if (q >= 0) w.find(q)->team = 2, w.find(q)->in.weaponsFree = false; Ship& s = *w.find(e); s.team = 1; s.in.weaponsFree = false; s.in.target = f; s.in.radar = true; double m = 0; if (j >= 0) w.find(j)->in.jam = k != 3;
            for (int i = 0; i < 60 * 25; i++) { w.step(); if (j >= 0 && k != 3) w.find(j)->in.jam = true; m = s.tracks[f].sigma; } sol[k] = m;
        }
        CHECK(sol[1] > 3 * sol[0], "error on a friend: %.0f m bare, %.0f m under cover", sol[0], sol[1]); CHECK(sol[2] < 1.5 * sol[0] && sol[3] < 1.5 * sol[0], "none from too far off (%.0f) or switched off (%.0f)", sol[2], sol[3]);
    }
    {   // the outer box
        auto D = L("armored"); CHECK(D->spec.spaced == .5, "missiles at %.0f%%", 100 * D->spec.spaced); double left[2]; for (int k = 0; k < 2; k++) {
            auto d = std::make_shared<Design>(*D); if (k) d->spec.spaced = 1; left[k] = 0; for (int i = 0; i < 6; i++) { World w(9 + i); int a = w.spawn("a", L("missile"), {-3e4, 0, 0}, {1, 0, 0}, true), b = w.spawn("b", d, {3e4, 0, 0}, {0, 1, 0}); w.find(a)->team = 1; w.find(b)->team = 2; w.find(b)->in.weaponsFree = false; for (auto& m : w.find(b)->hull.mods) (void)m;
                for (int q = 0; q < 60 * 80; q++) w.step(); int n = 0, l = 0; Ship& s = *w.find(b); for (int q = 0; q < d->count(); q++) if (d->type[q] != Mod::Empty) n++, l += s.hull.alive(q); left[k] += double(l) / n / 6; }
        }
        CHECK(1 - left[0] < .75 * (1 - left[1]), "cells lost to a missile ship: %.1f%%, without the box %.1f%%", 100 * (1 - left[0]), 100 * (1 - left[1]));
    }
    {   // each has a node nobody else has
        Ups U = Ups::load(dir + "/common.ups"); struct { const char *hull, *key; } Q[] = {{"privateer", "Gj"}, {"jammer", "Ej"}, {"armored", "Dj"}, {"courier", "Hj"}};
        for (auto& q : Q) { int n = 0; for (auto h : {"privateer", "jammer", "armored", "courier", "gunboat", "missile", "patrol", "survey"}) n += U.suits(*L(h), U.find(q.key)); CHECK(n == 1 && U.suits(*L(q.hull), U.find(q.key)), "%s: %s", q.hull, q.key); }
        CHECK(L("courier")->spec.fold_k < .5 * L("survey")->spec.fold_k, "the courier folds softer than the survey ship"); CHECK(L("courier")->spec.post > 1, "and is paid more for the mail");
    }
    printf(bad ? "%d FAILED\n" : "PASSED\n", bad); return bad != 0;
}
