#pragma once
#include <array>
#include <set>
#include <string>
#include <vector>
#include "galaxy.h"

// Work that a harbour has to offer, and how far a captain has come with it. What there is to do uses the places that exist already: other harbours, wrecks, calls for help, dens, worlds.
struct Mission {
    enum Kind { Courier, Survey, Salvage, Rescue, Hunt, Siege, Bounty, Count };
    int kind = 0, sys = 0, at = 0, pay = 0, parts = 0, fromSys = 0, fromSite = 0;      // at: site, or the body for a survey
    bool ready = false; double t = 0;                                            // ready: done, to be paid at any harbour; t: seconds over the world to be surveyed
    int who = 0, step = 0, alt = 0;                                              // a job of somebody with a name (tales below), and which of the two ways it is
    bool same(const Mission& o) const { return kind == o.kind && sys == o.sys && at == o.at && who == o.who && alt == o.alt; }
    bool clears() const { return kind == Salvage || kind == Rescue || kind == Hunt || kind == Bounty; }      // done when the place itself is finished with
};
constexpr double SURVEY = 20;                                                    // s
constexpr size_t MOST_MISSIONS = 3;
// what hangs on the board: the same for everybody who comes with the same number of finished missions
std::vector<Mission> missionBoard(const Galaxy& G, int sys, int site, int turn, const std::vector<Mission>& taken = {});
// Five people whose jobs hang together: each a tale of five, the next one only after the last is paid. The fourth can be done in two ways, and one shuts the other.
constexpr int TALES = 5, CHAPTERS = 5, FORK = 3;
struct Tale { std::array<int, TALES + 1> at{}, way{}; bool told(int who) const { return at[who] >= CHAPTERS; } };      // chapters behind us, the way taken at the fork; [0] unused
std::vector<Mission> taleBoard(const Galaxy& G, int sys, int site, const Tale& tale, int rank, const std::vector<Mission>& taken = {});
bool sound(const Galaxy& G, const Mission& m);                                   // makes sense in this galaxy (kept games)
struct Boss { int kind; const char* name; };                                      // a wanted ship: 0..10 as the client counts hulls
Boss bossOf(const Galaxy& G, int sys, int site);
inline Boss prizeShip() { return {28, "까마귀밥"}; }                                // the one no yard sells
bool prizeJob(const Galaxy& G, int sys, int site, int turn, Mission& m);         // where she is now; a bounty with nobody's name on it and alt 1
int rankOf(int merit);                                                           // 0 .. 6
