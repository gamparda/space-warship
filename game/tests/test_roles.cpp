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
    {   // a dock that flies: the same broken friend, near it and out of its reach
        int left[3]; for (int k = 0; k < 3; k++) {
            World w(4); int f = w.spawn("f", L("destroyer"), {}, {1, 0, 0}), h = w.spawn("h", L("hermit"), {k == 1 ? 6e4 : 6e3, 0, 0}, {0, 1, 0}); w.find(f)->team = 2; w.find(h)->team = k == 2 ? 1 : 2; w.find(h)->in.weaponsFree = w.find(f)->in.weaponsFree = false; for (int i = 0; i < 40; i++) w.rip(*w.find(f), 300);
            auto gone = [&] { Ship& s = *w.find(f); int n = 0; for (size_t i = 0; i < s.hull.hp.size(); i++) n += s.hull.d->type[i] != Mod::Empty && s.hull.hp[i] <= 0; return n; }; int was = gone(); for (int i = 0; i < 60 * 60; i++) w.step(); left[k] = was - gone(); if (!k) CHECK(was > 20, "%d cells gone", was);
        }
        CHECK(left[0] > 20 && left[1] <= 0 && left[2] <= 0, "in a minute the repair ship puts back %d of a friend, %d from too far off, %d of an enemy", left[0], left[1], left[2]);
    }
    {   // a mortar is made for walls
        World w(3); int a = w.spawn("a", L("tortoise"), {}, {1, 0, 0}), b = w.spawn("b", L("mammoth"), {5e4, 0, 0}, {-1, 0, 0}), c = w.spawn("c", L("frigate"), {5e4, 9e3, 0}, {-1, 0, 0}), d = w.spawn("d", L("sniper"), {-5e4, 0, 0}, {1, 0, 0});
        CHECK(w.mortar(a, *w.find(b)) > 2 && w.mortar(a, *w.find(c)) < 1 && w.mortar(d, *w.find(b)) == 1, "a freighter gets %.1f times its shot, a frigate %.1f, a sniper's shot stays %.1f", w.mortar(a, *w.find(b)), w.mortar(a, *w.find(c)), w.mortar(d, *w.find(b)));
    }
    {   // near the flagship friends shoot faster
        int n[3]; for (int k = 0; k < 3; k++) { World w(5); int g = w.spawn("g", L("gunboat"), {}, {1, 0, 0}), f = w.spawn("f", L("mastiff"), {k == 1 ? -6e4 : -8e3, 0, 0}, {1, 0, 0}), t = w.spawn("t", L("mammoth"), {2e4, 0, 0}, {0, 1, 0}); w.find(g)->team = 2; w.find(f)->team = k == 2 ? 3 : 2; w.find(t)->team = 1; w.find(f)->in.weaponsFree = w.find(t)->in.weaponsFree = false; w.find(g)->in.weaponsFree = w.find(g)->in.radar = true; w.find(g)->in.target = t; n[k] = 0;
            for (int i = 0; i < 60 * 60; i++) { w.find(g)->in.target = t; w.step(); for (auto& e : w.events) n[k] += e.type == Event::Fire && e.from == g; } }
        CHECK(n[0] > n[1] * 1.08 && n[2] <= n[1] * 1.03 && n[1] > 20, "a gunboat fires %d times a minute beside its flagship, %d too far off, %d beside somebody else's", n[0], n[1], n[2]);
    }
    {   // the patchwork ship comes back to life piece by piece
        int back[2], lost[2]; for (int k = 0; k < 2; k++) { World w(6); int h = w.spawn("h", L(k ? "wolfhound" : "hyena"), {}, {1, 0, 0}); Ship& s = *w.find(h); auto dead = [&] { int n = 0; for (size_t m = 0; m < s.hull.mods.size(); m++) n += !s.hull.mods[m].working(); return n; }; DamageResult r; for (size_t m = 0; m < s.hull.d->modules.size(); m++) if (Mod t = s.hull.d->modules[m].type; t == Mod::Turret || t == Mod::Pd || t == Mod::Sensor) for (int c : s.hull.d->modules[m].cells) s.hull.damageCell(c, 1e12, r); s.hull.refresh(r); lost[k] = dead(); for (int i = 0; i < 60 * 60; i++) w.step(); back[k] = lost[k] - dead(); CHECK(s.alive, "alive"); }
        CHECK(back[0] >= 5 && back[1] <= 0, "of %d broken systems %d work again after a minute; on a battlecruiser %d of %d", lost[0], back[0], back[1], lost[1]);
    }
    {   // each has a node nobody else has
        Ups U = Ups::load(dir + "/common.ups"); struct { const char *hull, *key; } Q[] = {{"privateer", "Gj"}, {"jammer", "Ej"}, {"armored", "Dj"}, {"courier", "Hj"}, {"greyhound", "Mk"}, {"wolfhound", "Ek"}, {"hermit", "Dk"}, {"mammoth", "Hk"}, {"crane", "Ep"}, {"tortoise", "Wk"}, {"mastiff", "En"}, {"hyena", "Dn"}, {"dispatch", "Hn"}, {"reaver", "Er"}, {"fast", "Wn"}};
        for (auto& q : Q) { int n = 0; for (auto h : {"privateer", "jammer", "armored", "courier", "gunboat", "missile", "patrol", "survey", "greyhound", "wolfhound", "hermit", "mammoth", "tug", "freighter", "crane", "tortoise", "mastiff", "hyena", "dispatch", "reaver", "fast"}) n += U.suits(*L(h), U.find(q.key)); CHECK(n == 1 && U.suits(*L(q.hull), U.find(q.key)), "%s: %s", q.hull, q.key); }
        CHECK(L("courier")->spec.fold_k < .5 * L("survey")->spec.fold_k, "the courier folds softer than the survey ship"); CHECK(L("courier")->spec.post > 1, "and is paid more for the mail");
    }
    printf(bad ? "%d FAILED\n" : "PASSED\n", bad); return bad != 0;
}
