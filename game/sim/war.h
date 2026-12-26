#pragma once
#include <array>
#include <cstdint>
#include <string>
#include <vector>
#include "galaxy.h"

// A campaign: a dozen harbours, half of them somebody else's, and one turn for each thing we do. Ground changes hands by fleet battles only; everything else opens them or makes them easier.
// Rules alone: no world, no ship. The same seed and the same deeds give the same war, saved in between or not.
constexpr int CAMPAIGNS = 6, POWERS = 4;                                         // Earth, Titan, Centaurus, Fringe (0..3); 4: a power of one's own
constexpr int OPS[CAMPAIGNS][3] = {{3, 3, 2}, {3, 3, 2}, {3, 3, 2}, {3, 3, 2}, {3, 3, 2}, {4, 3, 3}};      // operations, each done once, in three groups that open one after the other
constexpr int warOps(int no) { return no < 0 || no >= CAMPAIGNS ? 0 : OPS[no][0] + OPS[no][1] + OPS[no][2]; }
struct War {
    enum Kind { Capital, Yard, Works, Gate, Watch, Plain };
    enum Act { Op, Job, Skirmish, Fleet, Last, Guard };                          // Guard: a fleet battle for one of ours
    enum End { Open, Won, Truce, Lost };
    struct Place { int sys = 0, site = 0, kind = Plain, owner = 1; int def = 0; int threat = 0; std::vector<int> next; bool had = false, fell = false, home = false; };   // owner 2 ours, 1 theirs; def 0..100, of theirs; threat: turns until they strike, 0 none, -1 they are here; next: neighbours, indices; had: theirs by right, and we have taken it once, now or in the campaign before; fell: they took it from us; home: ours by right, but lost in the campaign before: to win it back opens nothing
    int no = -1, side = 0, foe = 0, turn = 0, cap = 36, end = Open, taken = 0, lost = 0; uint64_t seed = 0;      // side, foe: powers; taken: places won from them, those of the campaign before among them; lost: places of ours they hold
    std::vector<Place> at; std::vector<int> ops;                                 // ops: which operations of this campaign are done
    int prep = 0;                                                                // bits: 1 scouted 2 supplied 4 reinforced, for the next fleet battle
    int aid = 0, calm = 0, pacts = 0, spoke = 0;                                 // aid: borrowed squadrons, one comes to each of the next fleet battles; calm: strikes that will not come; pacts: bits, powers won over; spoke: the turn of the last pact
};
struct Legacy { std::array<int, CAMPAIGNS> end{}, side{}, held{}; int losses = 0, debt = 0; bool own = false;     // what the campaigns behind us left; held: bits, by the order of War::at; losses: in a row
    bool offer() const { return losses >= 2; } };                                // an ally would lend a squadron: it asks, and nothing comes unless we say yes

std::array<int, 2> warSides(int no, const Legacy&);                              // the two powers one may fight for in this campaign
War  warOpen(const Galaxy&, int no, int side, const Legacy&, uint64_t seed);     // side: a power out of warSides, anything else means the first; no stays -1 if there is no such campaign
bool warCan(const War&, int act, int place);                                     // may this be tried there now? An operation: is there any at all (which one: warOpOpen)
bool warOpOpen(const War&, int op);                                              // not done, and two of the group before are; what is open stays open
void warDone(War&, int act, int place, bool won, int op = -1);                   // one turn: what we did, then what they do; nothing happens if it was not allowed. op -1: the first that is open
double warOdds(const War&, int place);                                           // for the staff alone: .5 .. .75 by `prep`; 0 where there is no fleet battle to be had
bool warThrough(const War&);                                                     // the way to their capital is open
bool warSees(const War&);                                                        // we know where they are going to strike: scouted, or a watch post of ours
bool warAhead(const War&);                                                       // we hold more ground than they: whose truce it is
bool warMayPact(const War&, int power);                                          // campaign 5, at three set turns: may this one be won over now?
bool warPact(War&, int power, bool squadron);                                    // it is: sends us a squadron, or keeps them from one strike. Takes no turn
bool warHelp(War&, Legacy&);                                                     // yes to the offer: a squadron, and a debt
void warClose(const War&, Legacy&);
std::string warSave(const War&); bool warLoad(const Galaxy&, const std::string&, War&);      // one line, no newline; a bad line changes nothing
std::string legacySave(const Legacy&); bool legacyLoad(const std::string&, Legacy&);
