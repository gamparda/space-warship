#pragma once
#include <array>
#include <map>
#include <set>
#include <string>
#include <vector>
#include "galaxy.h"

// The explorer's log: 120 things to have seen, on 8 shelves of 15. What counts as seen is a table (almanac.cpp); the words are in godot/almanac_text.gd, in the same order.
// Over the wire:  server -> client  {"t":"alm","L":[[entry,sys,body],...],"new":[entry,...]}     client -> server  alm        body -1: a star or the place itself
constexpr int ALM_ENTRIES = 120, ALM_GROUPS = 8, ALM_SHELF = 15;
constexpr double ALM_LOOK = 15, ALM_STAY = 8;                                    // s in a close orbit; s in a place that is seen from anywhere in it

// Where a ship is, as far as the log cares. `body` and `star` are the ones it is close to (the height the drive leaves us at, and some more), or -1
struct Gaze {
    int sys = 0, body = -1, star = -1, harbour = -1, signal = -1;                // harbour: made fast to; signal: a strange signal within reach of the boats
    double alt = 1e30, starAlt = 1e30;                                           // m over the ground of `body`, m from the middle of `star`
    double tBody = 0, tStar = 0, tSys = 0;                                       // s there
    double out = 0;                                                              // m from the main star
};
Gaze gazeAt(const Galaxy& G, int sys, V3 at);                                    // at: from the main star of the system
// Keeps the time for one ship. Call it now and then with what has passed since; under way (cruise, jump, dead) with free = false
struct Watch { Gaze last; Gaze step(const Galaxy& G, int sys, V3 at, double dt, bool free, int harbour = -1); };

struct Almanac {
    struct Seen { int sys = -1, body = -1; };                                    // sys -1: not yet
    std::array<Seen, ALM_ENTRIES> at{};
    std::set<int> systems, harbours, signals;                                    // been to; sites are system * 100 + site
    double fold = 0; int hard = 0;                                               // the farthest fold, light years, and the hardest one
    bool has(int e) const { return at[e].sys >= 0; }
    int count() const { int n = 0; for (auto& a : at) n += a.sys >= 0; return n; }
    bool full(int group) const { for (int i = 0; i < ALM_SHELF; i++) if (!has(group * ALM_SHELF + i)) return false; return true; }
    std::string save() const;                                                    // one line, no spaces
    bool load(const Galaxy& G, const std::string& line);                         // false: not one of ours, and the log is empty. What makes no sense in this galaxy is left out
    std::string json(const std::vector<int>& fresh = {}) const;
};
// Puts down whatever this look fills and says how many that were; `fresh` gets their numbers
int almanacSee(const Galaxy& G, Almanac& a, const Gaze& g, std::vector<int>* fresh = nullptr);
int almanacFold(const Galaxy& G, Almanac& a, int from, int to, int level, std::vector<int>* fresh = nullptr);      // after a jump
bool almanacFits(const Galaxy& G, int entry, const Gaze& g);                     // would this look fill it (for what is a matter of place; deeds that count things: false)
int almanacPay(int entry);                                                       // credits
struct ShelfPrize { int cr; const char* relic; };                                // relic: a node of data/*.ups that is not for sale, or null
ShelfPrize almanacPrize(int group);                                              // when the whole shelf is full
struct AlmanacGain { int cr = 0; std::vector<const char*> relics; std::vector<int> shelves; };
AlmanacGain almanacGain(const Almanac& a, const std::vector<int>& fresh);        // what the new ones bring, with any shelf that they completed

// Places one can go aboard, far out. `site` is the thing in galaxy.txt that they are: a wreck or a strange signal of that system
struct Ruin { int id; const char *system, *name, *line; };
constexpr int RUINS = 6;
const Ruin& ruin(int i);
int ruinSystem(const Galaxy& G, int i);                                          // -1: not in this galaxy
int ruinSite(const Galaxy& G, int i);
