#pragma once
#include <functional>
#include <memory>
#include "galaxy.h"
#include "world.h"

// One place in space with everything that is there, and the drives that take it somewhere else.
// Fights happen in `w` near its zero point; `origin` says where that is, from the main star of the system. Under cruise the zero point moves and the ships stay.
struct Dest { char kind = 0; int i = -1; bool operator==(const Dest&) const = default; };      // 'p' body, 'n' site, 't' star
struct Note { std::string k; int v = 0; int ship = -1; };                                      // for the captains; ship -1: everyone here

class Voyage {
public:
    enum Mode { Free, Charge, Cruise, JumpCharge, Jump };
    static constexpr double CHARGE = 10, JUMP_CHARGE = 20, DOCK = 1.2e5, WORK = 4e4;
    // Folding space: any distance, at a strength of 1..5. The harder the fold the shorter the way, and the more it costs when space lets go again
    struct Toll { double time, dark, heat, tear, miss, wake; };                 // s on the way, s without power, heat, share of the hull, times the usual distance off, how likely hunters feel it
    static Toll toll(double ly, int level);
    std::string fold(int ship, int level);                                      // on the way: harder only
    Voyage(const Galaxy& g, int system, V3 at, uint64_t seed);
    const StarSystem& here() const { return G.sys[sys]; }
    void step();
    // orders. The ship that gives them flies; everyone in `crew` that is still here when the drive starts goes along
    std::string cruise(int ship, bool on);                                       // empty, or why not
    std::string jump(int ship, int system, int level = 2);
    void head(Dest d);
    V3 place(Dest d) const;                                                      // where that is
    double radius(Dest d) const;
    double distance() const;                                                     // to the destination
    double altitude(int& body) const { return altitude(origin, body); }
    double altitude(V3 at, int& body) const;                                     // over the nearest body, by its size
    bool pinned() const;                                                         // somebody close has a firing solution on us
    int foes(double within = 3e5) const;
    int harbour() const;                                                         // index of a harbour in reach, or -1
    bool dock(int ship);                                                         // made good as new
    std::string work(int ship);                                                  // send the boats out to whatever is here
    std::unique_ptr<Voyage> split();                                             // the party is off: it gets a place of its own, whoever stays keeps this one
    void join(Voyage& o);                                                        // everything from another place close by
    void settle();                                                               // take up an orbit
    void arrive();                                                               // what is waiting here

    const Galaxy& G; World w; int sys; V3 origin, drift; double age = 0;
    Mode mode = Free; double t = 0, full = 1, speed = 0, trip = 0, gear = 1; int lead = -1, goal = -1; Dest dest; bool hand = false; int level = 2;
    std::vector<int> crew, party; std::vector<Note> notes;                       // crew: the captains' ships here; party: those that go along with the leader
    std::function<int(int cls, V3 pos, V3 face, int team, const std::string& name)> spawn;      // 0 cruiser 2 raider 3 lancer
    std::vector<uint8_t> done;                                                   // sites of this system that are finished with
    int job = -1, jobBy = -1; double jobT = 0;                                               // site the boats are at
    int chase = 0; bool ripple = false; double chaseT = 0;                                            // hunters on our wake
    struct Wreck { int ship, site; }; std::vector<Wreck> wrecks; int friendId = -1, fight = -1;       // fight: site whose raiders we are dealing with
    double ambushAt = -1, fate = 1; bool quiet = false;                                    // share of the trip left when the trap closes; fate: how likely surprises are; quiet: none (tests)
private:
    void centre(V3 at); void share(int n); void fly(double dt); void hazards(); void leaveCharge(const char* why); void raiders(int n, double far, V3 from); void bots(); void repairs();
    V3 heading(V3 p) const; double limit(V3 p, V3 dir) const; double clear(const Body& b) const; double left(V3 p) const; Ship* leader() { return w.find(lead); }
    std::vector<std::pair<int, double>> fleeing; double warnT = 0, tideT = 0, mendT = 0, calm = 0; bool wasFoes = false, still = false; V3 axis{0, 0, 1};
};
