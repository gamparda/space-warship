#pragma once
#include <algorithm>
#include <memory>
#include <string>
#include <vector>
#include "vec.h"

// What an operation or a skirmish of a campaign physically is: something to be done at one place, that can be won and lost.
// It lives in a Voyage and is stepped after the world. Points are measured from the main star, as `Voyage::origin` is.
class Voyage; struct Ship; struct War;

struct Task {
    enum Kind { None, Escort, Raid, Scout, Run, Capture, Wounded, Mines, Skirmish, Patrol, Courier, Survey, Salvage, Rescue, Count };
    enum Twist { Plain, Dark, Rival, Lied, Twists };                             // the radar must stay off; somebody else wants the same; twice the enemies and double pay
    enum Why { Fine, Late, Dead, Sunk, Gone, Seen, Beaten, Hurt, Left };         // too late; all of us; what was to be kept is lost; what was to be caught got away; watched for too long; the rival was first; the wounded; we went away
    static constexpr double LEG = 1.5e5, WATCH = 8e4, SPOTTED = 15, GENTLE = 12, MINE = 1500, ARRIVED = 2e4;      // m of a convoy's way; how near a post must be looked at; s it may look back; g; m; m
    static constexpr int PEOPLE = 12;

    int kind = None, twist = Plain, over = 0, why = Fine;                        // over: 0 going on 1 lost 2 won
    int done = 0, need = 0;                                                      // counted in ships, places, people, mines or seconds, whatever the kind is about
    double t = 0, limit = 0;                                                     // s since it began; the end of it whatever happens
    double seen = 0, harsh = 0, radar = 0;                                       // s watched with a firing solution; over what the wounded bear; with the radar on
    int phase = 0; bool alarm = false, broken = false;                           // broken: the radar was used although it should not
    bool drag = false;                                                           // a blockade: the drive does not help the engines here
    V3 goal, from;                                                               // where to; where it began

    // Sets everything up around the party. If the job begins far from the harbour the party is close to, the place moves out there with everybody in it.
    Task(Voyage& v, int kind, int twist = Plain, uint64_t seed = 1);
    void step(Voyage& v);
    void leave(Voyage& v);                                                       // the party has gone elsewhere
    std::string line() const;                                                    // for the snapshot: ,"tsk":{"k":kind,"c":twist,"n":[done,need],"t":s left,"m":alias or -1,"p":[x,y,z] or null}, the point as the ships of this place are measured
    double left() const { return std::max(0., limit - t); }
    int pay() const;                                                             // per cent of what was agreed
    int known() const { return twist == Lied && t < 25 ? int(Plain) : twist; }   // nobody says at the start that he lies
    // flies a ship to a place, turning round half way: for whoever has no captain. most: m/s2, vmax: m/s. True when it is there
    static bool steer(Ship& s, V3 to, V3 vel, double most, double vmax);

    struct Mark { int ship = -1; double held = 0, eye = 0; bool out = false, in = false; V3 at; };       // held: s it was tracked; eye: s it has noticed us; out: finished with; in: arrived
    std::vector<Mark> marks;                                                     // the freighters, the posts, the pickets, the one to be taken, the wreck, the places to go to
    std::vector<int> foes, friends;                                              // everybody that came because of this
    std::vector<uint32_t> field;                                                 // mines still there, as missiles of the world that belong to nobody
    int rival = -1, theirs = 0; double rivalT = 0;
private:
    double strength() const;
    int send(Voyage& v, int cls, V3 at, V3 face, V3 vel, int team, const char* name, bool awake = true);
    void pack(Voyage& v, double share, V3 round, V3 vel, V3 way, double far);
    void begin(Voyage& v); void end(Voyage& v, bool won, int because); void count(Voyage& v, int n); void show(Voyage& v);
    void convoy(Voyage& v); void watchers(Voyage& v); void sweep(Voyage& v); void gather(Voyage& v); int wreck(Voyage& v, int cls, V3 at, const char* name); void race(Voyage& v); Ship* nearest(Voyage& v, V3 at) const; bool noticed(const Ship& post, const Ship& m) const; void wake(Voyage& v, Mark& k);
    Rng r; bool big = false, light = false; double threat = 1, after = 0, aside = 0; int more = 0, danger = 1, mark = -1; V3 dir, side, point; bool pointed = false;
};
std::unique_ptr<Task> taskFor(const War& war, int act, int op, Voyage& v, int ship);      // what an operation (its number in the campaign) or a skirmish (-1; 99: to fetch a ship that was lost) turns out to be
int taskOf(int campaign, int op, int* twist = nullptr);                          // the kind, from the table the texts are written to
