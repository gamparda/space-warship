#pragma once
#include <functional>
#include "world.h"

// A fleet battle on top of a World: squads, their orders, a staff for each side, morale, reserves and the end. Team 2 is ours, 1 theirs.
struct Squad {
    enum Order { Attack, Hold, Flank, Back, Close };                    // go for `prey`, keep `at`, round the side of `prey`, fall back, gather round the captain
    int id, team; std::string name; std::vector<int> ships; int order = Hold, prey = -1; V3 at; bool hand = false; double calm = 0; int was = 0;   // hand: the captain gave the order, the staff leaves it alone; was: ships it came with; calm: seconds before the staff thinks about it again
    int role = 0, side = 1, mark = -1; bool broke = false, reserve = false, convoy = false;      // role: 0 line 1 fast 2 far; side: which way round it goes; mark: the ship they all shoot at
    V3 mid; double force = 0, full = 0, beat = 0, rest = 0;                                 // where it is, what is left of its weight, what it came with; beat: when its turn comes to go in; rest: s of falling back in spite of an order
};
struct Battle {
    struct Plan { int rule = 0; double size = 1; int heavy = 0; uint64_t seed = 1; std::array<std::vector<int>, 3> line, reserve; std::array<int, 3> manner{}; int ward = 2; };   // hulls as the client counts them (0..29), per team; manner: power 0..3 whose habits the staff has; ward: who brings the convoy or holds the station
    std::vector<Squad> squads; std::array<double, 3> morale{0, 1, 1}; std::array<int, 3> flag{-1, -1, -1}; std::array<bool, 3> staff{true, true, true};
    double t = 0; int over = 0;                                         // over: the team that has won; 3 nobody
    struct Ask { int kind = 0; double t = 0; }; Ask ask;                // 1 withdraw everybody? 2 where do the reserves go? the captain answers, or the safe thing happens
    using Spawn = std::function<int(int cls, V3 pos, V3 face, int team, const std::string&)>;
    void open(World&, const Plan&, V3 centre, const Spawn& spawn);
    void step(World&);                                                  // after World::step
    void order(int squad, int what, int prey, V3 at); void release(int squad); void answer(int);      // answer: 1 yes / behind the squad in trouble, 0 no, 2 the reserves go round the side
    int rule() const { return plan.rule; }
    static void muster(Plan&);                                          // fills `line` and `reserve` from `size` (1: 20 ships a side) and `heavy` (big hulls a side)
    double odds(int team) const;                                        // the staff's guess, 0..1
    static double weight(const Ship&);
    V3 centre, station; int rout = 0; double routT = 0, siegeT = 0; std::array<double, 3> total{}, lost{}, come{}; std::array<int, 3> safe{};      // rout: the side that is leaving; safe: freighters that got through
private:
    struct One { int id, team, squad; double w; bool out = false; };
    Plan plan; Spawn spawn; Rng rng; std::vector<One> all; std::array<bool, 3> called{}; std::array<int, 3> where{}; double refused = 0;
    void bring(World&, int team, const std::vector<int>& hulls, bool reserve); void look(World&); void mood(World&); void command(int team, bool captain); void steer(World&); Squad* get(int id);
    void leave(int team);
};
