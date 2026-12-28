#pragma once
#include <algorithm>
#include <array>
#include <deque>
#include <unordered_map>
#include "ship.h"
#include "dock.h"

constexpr double DT = 1.0 / 60;
constexpr double G0 = 9.80665;

// Everything a player may ask for. The server never trusts anything beyond this.
struct Input {
    double throttle = 0;
    V3 aim{1, 0, 0};            // desired bow direction, world
    bool hold = true;           // steer towards aim
    double up = 0, right = 0;   // hand on the helm, -1..1; takes over from every autopilot, and the ship holds where it stops
    bool manual = false;
    double roll = 0;            // about the bow, -1..1, right side down is plus
    bool tilt = false;          // the captain wants her as she lies; without it she comes level by herself
    V3 eye, head;               // how the captain looks at the ship: ahead and up. The helm turns the bow across that picture; without it, about the galactic plane
    bool brake = false;         // retro thrust until we stand still in this place; any order to the engines ends it
    bool match = false;         // autopilot: cancel velocity relative to the target (flip and burn)
    bool gun = false;           // autopilot: lay the spinal gun on the lead point of the target
    bool radar = false;
    bool weaponsFree = false;
    int target = -1;
    int part = -1;              // module index on the target
    int wing = 0;               // the craft of a carrier: 0 at home 1 attack 2 guard the ship 3 half and half
    bool field = false, inertia = false, nano = false, oracle = false, jam = false, eject = false, torpedo = false;     // the last two are one-off orders     // end-tier systems
};

double lean(const Q4& q);                           // rad to roll until she stands upright
V3 helmRate(const Input& in, V3 bow, V3 side);      // turn axis times share of the full rate, world; side: what counts as right when the bow points straight up

struct Track {                  // what one ship knows about another
    int id = -1;
    int level = 0;              // 0 none 1 bearing 2 track 3 fire solution 4 component lock
    double rangeQ = 0, sol = 0, partQ = 0, unseen = 1e9;
    V3 err, errV;               // unit noise, scaled by quality
    V3 estA;
    V3 pos, vel;                // estimates (valid from level 2)
    double look = 0; bool fake = false;          // this observer has seen through the decoy
    V3 bearing;                 // valid from level 1
    double sigma = 0;           // 1-sigma position error
};

struct Turret { int module; double az = 0, el = 0, charge = 0; bool onTarget = false, blocked = false, inArc = false; int target = -1, avoid = -1; double hold = 0, stuck = 0; };

struct HitRecord { uint64_t tick; int shooter; V3 entry, exit; std::vector<int> cells; int spinal; };   // for X-ray replay

struct Ship {
    int id; std::string name; bool bot = false, truce = false, wanted = false, prize = false; int chief = -1, word = 0; bool led = false, dummy = false; double juryT = 0; bool lastFollow = false;      // truce: holds its fire and only waits; wanted: neither runs nor gives up
    Hull hull;
    V3 pos, vel, w; Q4 q;       // pos = grid centre; w in body axes
    V3 acc;                     // last tick, world
    V3 lastAim{1, 0, 0}, aimRate; double gunErr = -1; V3 gunDir{1, 0, 0};   // bow tracking; gunErr rad left after the muzzle field has bent the shot, -1 = no solution; gunDir = where the spinal shot goes
    Input in;
    double throttle = 0, energy = 0, retro = 0;      // retro: how hard the forward nozzles burn, 0..1
    double push = 1;                                  // the drive helps the engines where nobody is fighting; 1 in battle
    std::shared_ptr<Dock> dk;                         // coming alongside a harbour, or made fast to it (dock.cpp)
    double steer() const { return spec().steer * (spinalReq ? 1.5 : 1); }   // deg; once charging the field reaches further, so a crossing target is not lost
    double spool = 0, blackout = 0, ionT = 0; int stuns = 0; bool spinalReq = false;
    int ammo = 0;
    std::vector<Turret> turrets;
    std::unordered_map<int, Track> tracks;
    std::vector<HitRecord> hits;
    std::vector<int> locks; double lockT = 0;         // what the fire control holds, the designated target first, then the nearest
    bool locked(int i) const { return std::find(locks.begin(), locks.end(), i) != locks.end(); }
    int channels() const { return std::max(1, int(std::lround(spec().locks * hull.efficiency(Mod::Sensor)))); }
    bool busy = false;                                // the cruise drive has everything: no guns, no field
    bool alive = true; double deadFor = 0;
    int kills = 0, parts = 2;                         // spare parts, for repairs between the stars
    double botT = 0; V3 botJink; int botPhase = 0, botShot = -1; double botCd = 0, tReload = 0;
    int cls = 0, team = 0, alias = 0;
    int squad = -1, sOrder = 1, sPrey = -1; V3 sAt;    // in a fleet battle (battle.cpp): its squad, the squad's order, whom to shoot at, its place
    // heat
    double heat = 0; bool hot = false; double tearT = 0;
    // missiles and point defence
    int missiles = 0, queued = 0, tube = 0; double mReload = 0, mRipple = 0;
    std::vector<std::pair<int, uint32_t>> beams;     // module, missile id: lasers burning this tick
    // distortion field: bends incoming slugs, but nothing heavy gets out except through a window
    double alert = 99;           // seconds until the next heavy shot lands, for a field that raises itself
    double field = 0, load = 0, collapse = 0, windowT = 0, window = 0;
    // short jump: the ring charges, then the ship is somewhere else
    double warpT = 0, warpCd = 0, warpFull = 1; int warpTo = -1; V3 warpDir;
    // inertia store: turn like a cruiser now, pay the debt later
    double debt = 0;
    double ramT = 0; int rams = 0;                    // seconds until the prow can strike again; how often it has
    double dashT = 0, dashCd = 0;                     // the drives far beyond their rating: seconds left, seconds until the next one
    double puffT = 0, puffCd = 0, purgeT = 0, purgeCd = 0, backCd = 0; V3 puffV; bool flakHold = false;      // things bought at a dockyard: running, and seconds until the next time
    // what a broken part does next
    double fuse = 0, ventT = 0; int fuseM = -1, ventM = -1;
    // nano foundry
    double matter = 1, growT = 0; int grown = 0, eating = -1, helped = -1;
    // phantom fleet
    int phantomOf = -1; double phantomCd = 0, ttl = 0, ttl0 = 75; bool phantomReq = false; V3 drift;
    // first officer (officer.cpp)
    enum XO { XField, XInertia, XNano, XOracle, XJam, XRadar, XGuns, XTarget, XHelm, XThrottle, XPhantom, XMissile, XTorp, XDash, XWing, XCount };
    bool xo = false, xoHurt = false; int xoMine = 0, xoPick = -1; double xoThr = -1, xoCalm = 99;      // xoMine: switches it turned on; xoThr: ordered throttle, kept during a dodge
    std::array<double, XCount> xoHand{}, xoWait{}; std::vector<std::pair<int, int>> xoSay;            // when the captain last did it by hand; reports to the captain
    // faults in the rooms (faults.cpp)
    struct Broken { int kind; double left, age, burn = -1, out = 0; }; std::vector<Broken> faults;      // burn: seconds its room has been on fire, -1 not; out: seconds the room is still without air
    double faultT = 0, fixT = 0; int fix = -1;      // fix, fixT: what the captain is working on with their own hands
    double fit(int fault, double hurt) const;         // hurt while that fault lasts, otherwise 1
    // hard to kill (faults.cpp): without its command deck a ship is crippled, and dead when nothing of it comes back in time
    double lame = 0, deck = 0; int by = -1; bool stout = false;                                        // lame: seconds left; deck: how far the repair is, 0..1; by: who did it; stout: holds out like the captains' ships
    struct Crew { int kind = 0, room = -1; double way = 0, hurt = 0; int from = -1; };                 // a repair party: 0 free 1 on its way 2 at work 3 hurt; rooms go by their fault, FCount is the command deck
    std::vector<Crew> crews; int first = -1; std::vector<uint8_t> doused; uint16_t shut = 0, byHand = 0;      // first: the fault the captain wants seen to first; doused: extinguishers spent; doors shut, and those the captain has seen to himself
    bool able() const { return alive && lame <= 0; }
    bool holds() const; bool doomed() const { return alive && lame > 0 && !holds(); }                  // holds: 90 s and may come back; doomed: its crew is leaving, no need to shoot any more
    // the craft of a carrier (craft.cpp)
    int ready = 0, bay = 0, sent = 0; std::vector<double> rearm; double launchT = 0, buildT = 0;       // ready: armed and on board; rearm: seconds each of the others still needs
    const Spec& spec() const { return hull.d->spec; }
    double h() const { return heat / spec().heat_j; }
    bool draw(double watts);                          // take power for one tick; half of it ends up as heat
    bool real() const { return phantomOf < 0; }
    bool big() const { return hull.d->cell > 40; }
    Ship(int i, std::string n, std::shared_ptr<const Design> d);
    double energyMax() const;
    double thrustMax() const;
    double power() const;                             // what the reactors give now, W
    int torpedoes() const;                            // canisters left
    V3 bow() const { return rot(q, {1, 0, 0}); }
};

struct Slug { uint32_t id; int owner; V3 pos, vel; double energy, age = 0; int spinal = 0; bool bent = false; double push = 0; int skip = -1; };   // skip: the ship it already went through; spinal: 0 light 1 spinal 2 missile 3 heavy 4 torpedo 5 a ship that rammed
struct Missile { uint32_t id; int owner, target; V3 pos, vel, acc, off; double hp = 60, age = 0, dv = 8000, dmg = 500; int burners = 0; double weave = 0; bool torp = false, lost = false, bent = false, sham = false, cold = false; };      // sham: a false torpedo; cold: engine off, hard to see
struct Craft {                  // one of them outside
    enum State { Launch, Fly, Home };
    uint32_t id = 0; int owner = -1, state = Launch, slot = 0; V3 at, pos, vel, acc, dir, off; double hp = 1, fuel = 0, age = 0, weave = 0, away = 0, gun = 0, home = 0; int missiles = 2, shells = 60; uint32_t shot = 0;      // at: its bay; shot: what its laser burns this tick
};
struct Threat { V3 at; double t; int kind; };
struct Danger { int kind, from; double t; V3 dir; int part = -1, count = 1; };     // kind 0 spinal gun charging at us, 1 its slug on the way, 2 torpedoes, 3 a ram on its way into us

struct Event {
    enum Type { Fire, Hit, Disabled, PowerLost, Detonation, Severed, Killed, SpinalFire, Launch, Overheat, FieldDown, Phantom, Unmask, Tear, Intercept, Warp, WarpFail, Vent, Arc, Burst, Fuse, Blast, Eject, Shock, Fault, Mended, Burnt, Scramble, CraftLost, Stun, Lame, Revived, Spread, Doused, Vented } type;
    uint64_t tick; int from, to; int module = -1; int count = 0; V3 a, b; int spinal = 0; V3 dir;          // dir: a hit, where it came from as the ship lies
};

class World {
public:
    explicit World(uint64_t seed = 1) { rng.s ^= seed * 0x9E3779B97F4A7C15ull; if (!rng.s) rng.s = 1; }
    int spawn(const std::string& name, std::shared_ptr<const Design> d, V3 pos, V3 facing, bool bot = false);
    void remove(int id);
    Ship* find(int id);
    void respawn(Ship& s, V3 pos, V3 facing);
    void fireSpinal(int id);
    void fireMissiles(int id);
    void firePhantoms(int id);
    void fireTorpedoes(int id);
    bool dash(Ship&);
    bool startWarp(int id, V3 dir);                                   // along dir, or next to the target if dir points at it
    std::vector<Danger> dangers(const Ship& s) const;                 // what the captain has seconds to answer
    void predict(const Ship& o, double T, V3& p, Q4& q) const;        // where the oracle thinks a ship will be
    std::vector<Threat> threats(const Ship& s) const;                 // incoming fire that will connect, local coordinates
    void order(Ship&, bool on);                                       // the first officer takes over, or hands back
    void touch(Ship&, int what);                                      // Ship::XO: the captain's own hand on it
    void step();
    std::unique_ptr<Ship> release(int id);                             // a ship leaves for another place ...
    Ship* adopt(std::unique_ptr<Ship> s);                              // ... and arrives there, knowing nobody
    int prey(const Ship&) const; static constexpr double RUSH = 1500; double mortar(int owner, const Ship& s); void jury(Ship&); void follow(Ship&); void leash(Ship&);                     // a ship that goes along with `chief`: whom it fights, and how it keeps its place when there is nobody
    bool mend(Ship&, int cells, double heal);                          // damage control: false when there is nothing left to do
    bool patch(Ship&, int cells, double heal);                         // the same without spare parts: what still stands up to PATCH, and only so much of what is gone that she can fly home
    static constexpr double PATCH = .6, LIMP = .35;
    void shear(Ship&, double share); void gash(Ship&, double over); void rip(Ship&, double dmg);                                       // the hull itself gives way somewhere
    void fault(Ship&, V3 a, V3 b, int killed, double extra = 0); void tend(Ship&);     // rooms along the way of a shot
    void crash(Ship&);
    int flying(const Ship&) const; void recall(Ship&); Ship* quarry(Ship&);
    void kill(Ship& s, int from, bool now = false);                    // checks whether the command deck is gone; now: no hope, whatever is left
    void cripple(Ship&, int from); bool door(Ship&, int kind, bool shut); bool vent(Ship&, int kind); static double toil(const Ship&, const Ship::Crew&);      // orders for a room; false: no such room, or no fire in it
    int* ids = &nextId;                                                // several places share one count, so that a number always means the same ship
    bool lead(const Ship& s, const Track& t, V3 aimOffset, double muzzle, V3 from, V3& dir, double& tof) const;
    uint64_t hash() const;

    std::vector<std::unique_ptr<Ship>> ships;
    std::vector<Slug> slugs;
    std::vector<Missile> missiles;
    std::vector<Craft> crafts;
    std::vector<Event> events;      // produced by the last step()
    uint64_t tick = 0; static inline uint64_t places = 0; const uint64_t serial = ++places;      // serial: tells one place from another, also after it is gone
    Rng rng;
    double fog = 1; struct Pull { V3 at; double mu = 0; } pull;        // a nebula: share of the reach the sensors keep; a mass that pulls at ships and slugs
    V3 fall(V3 p) const { V3 d = pull.at - p; double r = std::max(len(d), 1.), k = std::max(r, 2.5e4); return d * (pull.mu / (r * k * k)); }
private:
    int marked(const Ship&) const; void keep(Ship&); void drill(Ship&, const Track&);      // ships in a squad
    void officer(Ship&); void think(Ship&); void raid(Ship&, const Track&); void snipe(Ship&, const Track&); void herd(Ship&, const Track&); void charge(Ship&, const Track&); V3 collision(const Ship&, const Track&, V3* push = nullptr) const; void ramming(const std::vector<std::pair<V3, Q4>>& before); void launchCraft(Ship&); void moveCraft(); void sense(Ship&); void fly(Ship&); void gunnery(Ship&);
    void systems(Ship&); void defend(Ship&); void grow(Ship&); void spawnPhantoms(); void moveMissiles(); void assign(Ship&); void jump(Ship&); void shock(const Missile&, V3 at, int direct); void bend(Slug&);
    void moveSlugs(const std::vector<std::pair<V3, Q4>>& before);
    // What a weapon built to break an 8 km ship (param over) leaves behind in a small one: it goes in one side and out of the other.
    double bite(int from, const Ship& to, double e) { Ship* o = find(from); return o && !to.big() ? e * o->spec().over : e; }
    void applyDamage(Ship& s, DamageResult& r, const Slug& g);
    void broken(Ship& s, const std::vector<int>& mods, int from); void blast(Ship& s, V3 at, double r, double dmg, int from);
    int nextId = 1; uint32_t nextSlug = 1;
};
