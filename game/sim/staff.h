#pragma once
#include "ship.h"
#include <array>

// The six who run the departments of a captain's ship, the base of one's own, and what a lost ship costs. Turns are the turns of a campaign; money is in cr and never goes below nothing.
struct Staff {
    enum { Helm, Gunnery, Engines, Sensors, Medical, Deck, Count };
    enum Did { Job, Skirmish, Op, Fleet, Last, Guard, Dids };                    // what a turn went into
    static constexpr int BEST = 5, STORIES = 2;
    struct Officer { int skill = 0, xp = 0, hurt = 0, tale = 0; bool unpaid = false; };      // skill 0: nobody yet; xp: hundredths of a job towards the next step; hurt: turns left
    std::array<Officer, Count> of{};
    bool mortal = false;                                                         // they may die (a mode of its own)
    int ease = 0, last = -1;                                                     // thirds of a turn the base has saved the wounded; the turn already counted

    static int price(int i, int rank);                                           // a captain with a name finds better people, and they ask for more
    static int starts(int rank);                                                 // the skill they come with
    static int need(int skill);                                                  // xp for the next step; 0: there is none
    static int wage(int skill);
    bool hire(int i, int rank, int& cr);
    int wages() const;                                                           // for one turn, everybody
    void learn(int did, bool won, int quarters = 0);
    struct Hit { int hurt = 0, died = 0; };                                      // bit i: officer i
    Hit hurtBy(double left, bool lost, Rng& g);                                  // left: share of the hull after the battle; lost: the ship went down
    int tick(int turn, int& cr, int quarters = 0);                               // a turn has gone by: rest and wages; what was paid. The same turn counts once
    bool ripe(int i) const;                                                      // has something to tell
    bool tell(int i);                                                            // that story is over
    int fit(int i) const { return of[i].hurt ? 0 : of[i].skill; }                // skill at work now
    double k(int i) const { return 1 + .02 * fit(i); }                           // 1 .. 1.1
    double partyBack() const { return k(Medical); }                              // how much faster a hurt repair party is back
    double repair() const { return k(Deck); }                                    // how much faster the parties work
    std::shared_ptr<const Design> aboard(const std::shared_ptr<const Design>& d) const;      // after Ups::fit: the ship with these six at work; d itself if nobody is
};
std::shared_ptr<const Design> apply(const Staff& s, const Design& d);            // always a new design
std::string staffSave(const Staff& s); bool staffLoad(const std::string& line, Staff& s);        // one line, no newline; false: s is as it was

struct Base {
    enum { Dock, Workshop, Battery, Quarters, Sections };
    enum Raid { None, Announced, Due };
    static constexpr int TOP = 3, NOTICE = 3, FIRST = 4;                         // turns between word of a raid and the raid; the first campaign (0..5) with a base
    int sys = -1;                                                                // -1: none
    std::array<int, Sections> at{};
    int work = 0, said = -1; bool guarded = false, raided = false;               // turns the workshop has had for the next relic; turn a raid was announced

    bool found(int system) { if (sys >= 0 || system < 0) return false; *this = {}; sys = system; return true; }
    static int price(int section, int step);                                     // to get to `step` 1..3; -1: no such thing
    int next(int section) const;                                                 // of the next step; -1: none
    bool raise(int section, int& cr);
    int step(int section) const { return sys < 0 ? 0 : at[section]; }
    int berths() const { return sys < 0 ? 0 : 1 + at[Dock]; }                    // 1 .. 4 ships of one's own
    double lostK() const { return 1 - .1 * step(Dock); }                         // price of a lost ship
    double upsK() const { return 1 - .05 * step(Workshop); }                     // for Ups::cost
    int mendEvery() const { int s = step(Workshop); return s ? 10 - 2 * s : 0; } // turns for one relic, 0: never
    double guardOdds() const { int s = step(Battery); return s ? .2 + .2 * s : 0; }
    bool tick(int broken);                                                       // a turn has gone by; true: one broken relic is whole again
    bool canGuard() const { return step(Battery) > 0 && !guarded; }
    bool guard(Rng& g);                                                          // fights a Guard battle without us, once in a campaign; won?
    void campaign() { guarded = raided = false; said = -1; }                     // a new one begins
    static int raidDue(int no, uint64_t seed);                                   // the turn of campaign `no` a raid comes, 0: none
    int raid(int turn, int due, bool online);                                    // ask every turn. Nothing happens to somebody who is away, nor without NOTICE turns of warning
};
std::string baseSave(const Base& b); bool baseLoad(const std::string& line, Base& b, int systems = 1 << 20);

struct Loss { int kind = 0, sys = 0, site = 0, relicsBroken = 0; };              // a ship of ours that lies somewhere: hull as the client counts them, where, relics that came back broken (only when given up)
constexpr int RELIC_MEND = 2200, SALVAGE_MOST = 4000, GIVEUP_MOST = 12000, HULLS = 30;
int salvageCost(int list, double by = 1);                                        // 10% of the list price; by: Base::lostK
int repairCost(int list, double worn, double by = 1);                         // what is lost of a ship that still floats: a quarter of her gone costs as much as fetching a wreck; hardly anybody comes home with more
constexpr double PART_MENDS = 15 / 220.;                                     // of a ship, by one spare part: Voyage::repairs
int giveUpCost(int list, double by = 1);                                         // 30%
int relicCost(int broken);
std::string lossSave(const Loss& l); bool lossLoad(const std::string& line, Loss& l, int systems = 1 << 20);
