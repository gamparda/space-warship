#pragma once
#include <memory>
#include <vector>
#include "ship.h"
struct Ship;

// Coming alongside a harbour. Nothing here moves the ship by itself: the pilot asks for a force and a torque, `Nozzle`s
// that exist on the hull are opened as far as that needs, and what they give together moves and turns the ship. What the
// collar and the walls of the berth do to it are forces as well.
struct Nozzle { V3 p, d; double f; int module, kind; };        // where the gas leaves, which way it pushes the ship, N; kind 0 small ones round the hull, 1 main engine, 2 forward nozzle
struct Rig {                                                    // what docking needs to know about a design
    std::vector<Nozzle> noz; V3 port; double wide = 1, boom = 0; std::vector<V3> pts;      // port: middle of the ship's own lock, on its left side (+y); wide: how large it is, 1: the collar of a cruiser; boom: how much further the collar has to come out, for what stands far off the hull; pts: how far the hull reaches
    double bow = 0; bool big = false;                           // big: too long for a berth, lies off and sends the shuttle
};
std::shared_ptr<const Rig> rigOf(const std::shared_ptr<const Design>& d);
double bowReach(const Design& d);

struct Dock {
    struct Leg { V3 p, v; double T; }; std::vector<Leg> way;      // the way in as it was worked out: where, how fast there, how long it takes; left: of the first one
    void chart(V3 c, V3 v, Q4 q, V3 goal, double A, double al, V3 weak); static V3 burn(V3 e, V3 v, V3 u, double T) { return e * (6 / T / T) - (v * 4 + u * 2) * (1 / T); }
    double room(V3 p) const; double edge(V3 p, Q4 lie) const; bool fits(V3 p, const Q4* lie, double m) const; bool clear(V3 c, V3 v, V3 e, V3 u, double T, const Q4* lies) const; bool lane(V3 c, V3 to, double from, double least = 10) const;
    // the long way there, flown to a time. g, v: the place in the open where it ends, and how fast there; T: how long still; go, stop: which end pushes first and last, 2 the main engine, 3 the forward nozzles; brk: the second half; nose: where the bow should be
    struct Haul { V3 g, v, nose{1, 0, 0}; double T = 0, from = 0, turn = 0, rest = 0; int go = 2, stop = 2; bool on = false, brk = false, down = false; } haul;      // from, turn, rest: how much is left when the engines start, when they stop for turning round, when they start against it
    V3 pull(Haul& h, V3 c, V3 v, V3 bow, double Af, double Ab, double al) const; double fit(Haul& h, V3 c, V3 v, V3 bow, double Af, double Ab, double al, double T) const; double trial(Haul h, V3 c, V3 v, V3 bow, double Af, double Ab, double al, double free, bool way = false) const; V3 dodge; bool mend(V3 c, V3 v, V3 bow, double Af, double Ab, double al, double free); bool plan(V3 c, V3 v, V3 bow, V3 goal, double Af, double Ab, double al);
    // odd: what is left of the small nozzles pushes to one side only. Then they only turn the ship, and the engines move it: tilted a little while it brakes, it goes sideways as well.
    bool odd = false, burning = false; double miss = 0; int leg = 0; double light = 1, firm = 1; void oddLine(const Ship& s, V3 c, V3 v, Q4 q, Q4& face, V3& a);      // leg: 0 gathers before the berth, 1 in, 2 out again for another try; light: how much a sideways push that comes with a turn is minded
    int halt = 0; bool shut = false, hurt = false; double reach = 0, safe = 0; V3 mass;    // how far the ship reaches from its centre of mass; safe: before the collar, until where the bow has to be round
    enum Phase { Far, Line, Slide, Touch, Pull, Held, Leave, Back, Hold, Hand, Fly };       // Hand: the captain on the small nozzles before the berth; Fly: the captain flies the ship as ever, on the way there
    enum Say { Nothing, Contact, Latched, Hard, Free, Bounced, Failed, Moored };      // for the captain
    static constexpr double DECK = 3250, WALL = 640, LANE = 100, STROKE = 1.2;  // station: height of the berths, the collar's face, how far off the ship slides along it, travel of the soft ring
    int phase = Far, site = -1, berth = 0, say = Nothing; double t = 0, all = 0, cx = 3650; int tries = 0, still = 2, again = 0; bool fin = false; double left = 0, over = 0, stuck = 0; bool hand = false, hard = false;
    V3 at; std::shared_ptr<const Rig> rig;                      // at: middle of the station in the ship's world
    std::vector<double> u, owed; V3 push;                             // how far every nozzle is open; push: the captain's hand, ship axes -1..1
    bool stop = false, halting = false, rest = false; Q4 lies; V3 togo, rate; double help = 1, tilt = 0, gap = 0, bump = 0;      // stop: the hand asks to stand still; togo, rate: ship axes, for the screen
    static Q4 station(); Q4 frame() const; V3 zero() const;     // the berth: x out along its arms, z up
    V3 want(const Ship& s, double off, double out) const;       // where the centre of mass has to be, in the berth
    double gate(const Ship& s) const;
    void step(Ship& s, struct World& w); void snap(Ship& s); void clear(Ship& s);    // snap: made fast at once
    static constexpr int WAYS = 16; double can[WAYS] = {}; uint32_t canOf = ~0u, evenOf = ~0u; double even[2] = {1, 1}, evenAt = -1; int lean = 0;      // how hard the small nozzles that still work push to each side without turning the ship, m/s2; lean: how far it rolls for that, in the same steps
    void approach() { phase = Far; t = 0; fin = hand = false; way.clear(); haul.on = burning = false; leg = 0; miss = 0; again = lean = 0; stuck = over = left = 0; }      // from here, by itself
    void guide(Ship& s); bool nigh(const Ship& s, double k) const; void take(Ship& s, bool on);      // Fly: only measured; nigh: slow enough and close enough for the small nozzles; take: the captain takes over, wherever that is, or gives back
    void measure(Ship& s);
    void solve(const Ship& s, V3 F, V3 T, double drive, double help, int passes, V3& f, V3& t, bool pulse = false);
    void order(Ship& s, V3 F, V3 T, double drive);              // opens the nozzles and moves the ship by what they give
    static int nearest(V3 at, V3 ship);
};
