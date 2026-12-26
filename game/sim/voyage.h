#pragma once
#include <functional>
#include <map>
#include <memory>
#include <set>
#include "galaxy.h"
#include "world.h"
#include "battle.h"
#include "task.h"

// One place in space with everything that is there, and the drives that take it somewhere else.
// Fights happen in `w` near its zero point; `origin` says where that is, from the main star of the system. Under cruise the zero point moves and the ships stay.
struct Dest { char kind = 0; int i = -1; bool operator==(const Dest&) const = default; };      // 'p' body, 'n' site, 't' star
struct Note { std::string k; int v = 0; int ship = -1; };                                      // for the captains; ship -1: everyone here

class Voyage {
public:
    enum Mode { Free, Charge, Cruise, JumpCharge, Jump };
    static constexpr double CHARGE = 10, JUMP_CHARGE = 20, DOCK = 1.2e5, CALL = 6e4, REACH = 3e5, WORK = 4e4;
    // Folding space: any distance, at a strength of 1..5. The harder the fold the shorter the way, and the more it costs when space lets go again
    struct Toll { double time, dark, heat, tear, miss, wake; };                 // s on the way, s without power, heat, share of the hull, times the usual distance off, how likely hunters feel it
    static Toll toll(double ly, int level);
    std::string fold(int ship, int level);                                      // on the way: harder only
    Voyage(const Galaxy& g, int system, V3 at, uint64_t seed);
    const StarSystem& here() const { return G.sys[sys]; }
    void step();
    // orders. The ship that gives them flies; everyone in `crew` that is still here when the drive starts goes along
    std::vector<int> fleet() const;                                            // the captains' ships and those that go along with them
    void along(int ship);                                                       // this one is of the party, with its escort
    int call(const Ship& s) const { int h = harbour(); return h < 0 || (!s.dk && len(here().sites[h].pos - origin - s.pos) > CALL) ? -1 : h; }      // the harbour that answers this ship
    bool whole() const;                                                         // nobody stays behind
    std::string cruise(int ship, bool on);                                       // empty, or why not
    std::string jump(int ship, int system, int level = 2);
    void head(Dest d);
    V3 place(Dest d) const;                                                      // where that is
    double radius(Dest d) const;
    double distance() const;                                                     // to the destination
    double altitude(int& body) const { return altitude(origin, body); }
    double altitude(V3 at, int& body) const;                                     // over the nearest body, by its size
    bool pinned() const;                                                         // somebody close has a firing solution on us
    int foes(double within = 3e5) const; bool snared(const Ship& s) const;      // snared: an enemy that keeps space from folding is near
    int reach(const Ship& s) const { if (s.dk) return s.dk->site; if (mode == Jump) return -1; int h = -1; double b = REACH; const auto& N = here().sites; for (size_t i = 0; i < N.size(); i++) if (double l = len(N[i].pos - origin - s.pos); N[i].kind == Site::Harbour && l < b) b = l, h = int(i); return h; }      // the harbour the pilot would bring her to from here
    int harbour() const;                                                         // index of a harbour in reach, or -1
    bool dock(int ship, double paid = 1, int stock = 3);                                                         // made good as new
    std::string berth(int ship, bool now);                                       // the pilot brings the ship alongside, or at once; empty, or why not
    void unberth(int ship, bool now = false); bool moored(int ship) const;                         // off again; made fast to the harbour, or lying off it
    void piers();
    // Dead ships that can be entered: the wrecks of this place and whatever was shot down here. FINDS things lie in each; the last one is the log of her captain
    static constexpr int FINDS = 5;
    int hulk(int ship) const;                                                    // the nearest one in reach, or -1
    int finds(int hulk) const { auto it = taken.find(hulk); return it == taken.end() ? FINDS : FINDS - it->second; }
    bool within(int ship, int hulk) const;                                       // may this captain be over there just now
    int loot(int ship, int hulk);                                                // one thing found: how many are left, or -1
    std::map<int, int> taken; std::map<int, double> lootT;
    std::string work(int ship);                                                  // send the boats out to whatever is here
    std::unique_ptr<Voyage> split();                                             // the party is off: it gets a place of its own, whoever stays keeps this one
    void join(Voyage& o);                                                        // everything from another place close by
    void settle();                                                               // take up an orbit
    std::string drill(int ship);                                                 // a target to learn on: it neither moves nor shoots, and nobody pays for it
    void siege(int n);                                                           // the harbour we lie at is attacked, wave after wave
    int rank = 6;                                                             // of the captain who leads: the worst pirates do not bother with a beginner
    // Pirates that would rather be paid: `demand` is what they ask of us (0: nobody here has money, they shoot at once)
    static constexpr double PARLEY = 45;
    int demand = 0, asked = 0; double talkT = 0;                                 // asked: what they want now, 0 = no talks; talkT: seconds left to answer
    void answer(bool pay);                                                       // the money itself is the caller's business
    double passT = 0;                                                            // pirates that have looked at a ship with nothing on it: s until they leave
    bool prize = false;                                                          // and it is the one that somebody wants whole
    std::unique_ptr<Battle> battle; std::unique_ptr<Task> task; friend struct Task;      // a fleet battle, or an operation, that is going on here
    int bounty = -1;                                                             // site where somebody's wanted ship is
    int waves = 0, besieged = 0; double siegeT = 0;                              // waves still to come; 0 no siege, 1 under way, 2 beaten off, 3 given up
    void arrive();                                                               // what is waiting here

    const Galaxy& G; World w; int sys; V3 origin, drift; double age = 0;
    Mode mode = Free; double t = 0, full = 1, speed = 0, trip = 0, gear = 1; int lead = -1, goal = -1; Dest dest; bool hand = false; int level = 2;
    std::vector<int> crew, party; std::vector<Note> notes;                       // crew: the captains' ships here; party: those that go along with the leader
    std::function<int(int cls, V3 pos, V3 face, int team, const std::string& name)> spawn;      // what hull, as the client counts them: 0 cruiser 2 destroyer 3 sniper 4 carrier 5..10 the small ones
    std::vector<uint8_t> done;                                                   // sites of this system that are finished with
    int job = -1, jobBy = -1; double jobT = 0;                                               // site the boats are at
    int chase = 0; bool ripple = false; double chaseT = 0;                                            // hunters on our wake
    struct Wreck { int ship, site; }; std::vector<Wreck> wrecks; int friendId = -1, fight = -1;       // fight: site whose raiders we are dealing with
    double ambushAt = -1, fate = 1; bool quiet = false;                                    // share of the trip left when the trap closes; fate: how likely surprises are; quiet: none (tests)
private:
    void letPass();                                           // they have seen enough
    void talk(); std::vector<std::pair<int, double>> given;                       // ships that have struck their colours, and how long ago
    void centre(V3 at); void share(int n); void fly(double dt); void hazards(); void leaveCharge(const char* why); void raiders(int n, double far, V3 from); void bots(); void prizes(); void beset(); void repairs();
    V3 heading(V3 p) const; double limit(V3 p, V3 dir) const; double clear(const Body& b) const; double left(V3 p) const; Ship* leader() { return w.find(lead); }
    std::vector<std::pair<int, double>> fleeing; double warnT = 0, tideT = 0, mendT = 0, calm = 0; bool wasFoes = false, still = false; std::set<int> patched; void shabby(int id); V3 axis{0, 0, 1};
};
