#pragma once
#include <set>
#include <string>
#include <vector>
#include "galaxy.h"

// Work that a harbour has to offer, and how far a captain has come with it. What there is to do uses the places that exist already: other harbours, wrecks, calls for help, dens, worlds.
struct Mission {
    enum Kind { Courier, Survey, Salvage, Rescue, Hunt, Siege, Bounty, Count };
    int kind = 0, sys = 0, at = 0, pay = 0, parts = 0, fromSys = 0, fromSite = 0;      // at: site, or the body for a survey
    bool ready = false; double t = 0;                                            // ready: done, to be paid at any harbour; t: seconds over the world to be surveyed
    bool same(const Mission& o) const { return kind == o.kind && sys == o.sys && at == o.at; }
    bool clears() const { return kind == Salvage || kind == Rescue || kind == Hunt || kind == Bounty; }      // done when the place itself is finished with
};
constexpr double SURVEY = 20;                                                    // s
constexpr size_t MOST_MISSIONS = 3;
// what hangs on the board: the same for everybody who comes with the same number of finished missions
std::vector<Mission> missionBoard(const Galaxy& G, int sys, int site, int turn, const std::vector<Mission>& taken = {});
bool sound(const Galaxy& G, const Mission& m);                                   // makes sense in this galaxy (kept games)
struct Boss { int kind; const char* name; };                                      // a wanted ship: 0..10 as the client counts hulls
Boss bossOf(const Galaxy& G, int sys, int site);
int rankOf(int merit);                                                           // 0 .. 6
