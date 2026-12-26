#pragma once
#include <memory>
#include <string>
#include <vector>
#include "vec.h"

enum class Mod : uint8_t { Empty, Hull, Armor, Conduit, Reactor, Capacitor, Engine, Rcs, Tank, Radiator, Magazine, Sensor, Core, Turret, Spinal, Pd, Launcher, Ring, Coil, Foundry, Decoy, Oracle, Jammer, Bay, Count };
struct ModInfo { const char* name; double tonnes; double hp; bool conducts; bool needsPower; };
const ModInfo& info(Mod m);

// Numbers that differ from ship to ship. `param <name> <value>` in a design file overrides the cruiser defaults.
struct Spec {
    double reactor_w = 5e9, cap_j = 6e10, engine_n = 9e8, rcs_n = 1.6e7, radar_w = 5e8;
    double tur_j = 5e9, tur_w = 1e9, slug_v = 1e4, slug_kg = 50, slug_dmg = 120, slug_kind = 0, slew = 10, el_min = -4, el_max = 50, pivot = 6, muzzle = 25, ammo = 400;
    double spin_v = 2e4, spin_kg = 2000, spin_dmg = 1500, spin_spool = 3, spin_dark = 6, bow = 160, steer = 1.5;     // steer: degrees the muzzle field can bend the spinal shot off the axis
    double radius = 260, tip = 150, mass_k = 1, hp_k = 1, sig = 1;
    double heat_j = 1.2e11, rad_w = 5e9, eng_heat = 2.5e9;
    double m_salvo = 6, m_ammo = 36, m_reload = 14, m_dmg = 500;
    double pd_range = 10000, pd_dps = 60, pd_w = 5e7;
    double field_r = 0, field_auto = 0;     // field_auto: goes up by itself when a heavy shot is seconds away
    double phantom_n = 3, phantom_t = 75, phantom_cd = 100, phantom_keep = 0;     // keep: share of the solution the enemy still has; 0 = the lock is lost
    double aux_w = 0, plate = 0, vent = 0, best_lo = 0, best_hi = 0;     // second reactor (module AUX); armour thickness that weighs as much as a plain cell, 0 = thickness weighs nothing; engines burst sideways; best range of the main weapon
    double gimbal = 0;                // 1: the nozzles swing so that uneven thrust pushes through the centre of mass
    double jerk = .25;                // how badly a burn of the target spoils the solution, per g and second
    double locks = 1;                 // ships the fire control can hold a solution on at once
    double warp = 0;                  // longest jump, m
    double torp_r = 0;                // blast radius of a torpedo against everything near the target
    double field_heat = .25;          // share of the heat capacity one bent heavy shot costs
    double nano_k = 1;                // how fast the foundries rebuild
    double lock_k = 1;                // how fast a firing solution settles
    double field_torp = 0, field_w = .35;      // chance that a torpedo or missile entering the field loses its way; share of the power the field takes
    double jam_r = 0;                 // reach of the jammer
    double dash = 0, dash_t = 6, dash_cd = 40;     // the drives at `dash` times their thrust for a few seconds, then a rest
    double scope = 1.2e5;             // how far off single parts of a target can be told apart
    double role = 0, torp_dmg = 0, torp_hp = 4500, torp_reload = 45, over = 1;          // captain: 0 brawler 1 torpedo raider 2 lancer 3 carrier
    double craft = 0, craft_t = 30, craft_dmg = 380, bay_y = 0, bay_z = 0;                     // how many craft a carrier has, seconds to arm one again, what one of their missiles does
    // bought at a dockyard (ups.h); 0 or 1: the ship does not have it
    double radar_k = 1, tough = 1, tank_k = 1, retro_k = 1, drift = 1, pd_torp = 1;     // reach of the sensors; strength of all cells, of the tanks; brakes; turning with the engines off; lasers against torpedoes
    double dark_guns = 0, flak = 0, slope = 0, share = 0, ghost_hot = 0;                 // turrets that go on in a blackout; turrets shoot at missiles; light shots glance off below this cosine; further locks as quick as the first; phantoms as warm as the ship
    double pierce = 0, turnback = 0, torp_cold = 0, torp_decoy = 0, aux_throw = 0;       // the main shot goes on through; the field sends it back; torpedoes coast unseen; each brings a false one; the runaway reactor flies at the target
    double salvage = 1, hold = 10, survey = 1, fold_k = 1, threat = 1;                    // what boats bring from a wreck; t of cargo; pay for a survey; how hard space lets go after a fold; how strong pirates think we are
    double puff = 0, purge = 0, tail = 0;                                                // a jump aside before a heavy shot; heat let out at once; the exhaust burns what comes from behind
    double ram = 0, prow = 3000, swerve = 0, sneak = 1;                                               // damage done by running into somebody at 1 km/s; what the bow takes itself; m/s2 its side nozzles give on the way in; how likely pirates notice us between places
    double ion = 0, spaced = 1, veil = 0, post = 1;                                       // J a turret hit takes out of the capacitor; share of a missile that gets through the outer box; how far its jammer covers friends; pay for the mail
    double slip = 1, snare = 0, mend = 0, bulk = 1;                                        // time the drive needs to charge; how far round it nobody folds space; how far its foundries reach to friends; what a harbour pays for a whole load
    double shade = 1, siege = 1, lead = 0, wing = 1, jury = 0, meek = 0, dread = 0, runup = 0;                             // how much of the pull of a dense star gets past its parasol; main gun against big hulls; how far off friends shoot faster; ships that go along; what comes back of a system by itself; pirates let it pass; and give up sooner to it; how much harder the main gun hits when it comes on fast
    double power() const { return reactor_w + aux_w; }
    double* get(const std::string& k);
};

struct ModuleDef {
    Mod type; std::string name;
    V3 center;              // local, metres from grid centre
    V3 normal{0, 0, 1};     // turret mount direction
    std::vector<int> cells;
    bool mounted = false;   // centre given by the model, not by the cells
};

// Faults in the rooms (faults.cpp): lost breaker, coolant pump, engine controls, fire at the ammunition, jammed loader, arcing capacitor, sensors, computers, gun drive.
enum Fault { FBreaker, FPump, FEngine, FFire, FLoader, FArc, FSensor, FServer, FGun, FCount };
extern const char* const FAULTS[FCount];
struct RoomSite { int fault; std::string room; V3 at; double r; };     // `room <fault> <name> <x> <y> <z> <reach>`, written by ship/pack_decks.py

struct Design {
    std::string name;
    Spec spec;
    double cell = 5, mend = 1, heal = 1;      // how fast the repair parties work, and are back on their feet: the officers' doing
    int n[3] = {0, 0, 0};
    std::vector<Mod> type;
    std::vector<int16_t> owner;     // module index or -1
    std::vector<float> armour;      // cost to enter the cell, damage units
    std::vector<ModuleDef> modules;
    std::vector<RoomSite> rooms;    // empty: the rooms lie at the parts they serve
    int count() const { return n[0] * n[1] * n[2]; }
    int idx(int x, int y, int z) const { return (x * n[1] + y) * n[2] + z; }
    void coords(int i, int c[3]) const { c[2] = i % n[2]; i /= n[2]; c[1] = i % n[1]; c[0] = i / n[1]; }
    V3 pos(int i) const {
        int c[3]; coords(i, c);
        return {(c[0] + .5 - n[0] / 2.) * cell, (c[1] + .5 - n[1] / 2.) * cell, (c[2] + .5 - n[2] / 2.) * cell};
    }
    bool inside(const int c[3]) const { for (int k = 0; k < 3; k++) if (c[k] < 0 || c[k] >= n[k]) return false; return true; }
    static std::shared_ptr<const Design> parse(const std::string& text);   // throws std::runtime_error
    static std::shared_ptr<const Design> load(const std::string& path);
    void wire();                    // lays the shortest conduits through the hull to modules cut off from the reactors
    void prune();                   // removes cells that hang in space, and modules that lost every cell
};

struct ModuleState { int alive = 0; double eff = 1; bool powered = true, off = false;       // off: switched off by the captain; then it is never `powered`
    bool working() const { return eff > 0 && powered; } };

struct DamageResult {
    std::vector<int> killed;            // destroyed directly
    std::vector<int> severed;           // cut loose from the core
    std::vector<int> detonated;         // magazine module indices
    std::vector<int> lostPower, disabled;
    V3 entry, exit;
    bool hit = false, coreLost = false;
};

// Damageable hull: cells, power network, mass properties.
struct Hull {
    std::shared_ptr<const Design> d;
    std::vector<float> hp;
    std::vector<ModuleState> mods;
    double mass = 0; V3 com; M3 inertia, invInertia;
    uint32_t version = 0;
    bool coreAlive = true;

    explicit Hull(std::shared_ptr<const Design> design);
    bool alive(int i) const { return hp[i] > 0; }
    // Walk a segment (local grid-centred coordinates) and spend `energy` on what it meets.
    double full(int i) const { return info(d->type[i]).hp * d->spec.hp_k * d->spec.tough * (d->type[i] == Mod::Tank ? d->spec.tank_k : 1); }
    bool trace(V3 a, V3 b, V3& at) const;                    // first live cell on a segment
    DamageResult penetrate(V3 a, V3 b, double energy);
    bool blocked(V3 from, V3 dir, int ignoreModule) const;   // own hull in the line of fire?
    double worn() const;                 // 0 as new .. 1: every cell counts for what it has lost
    double left() const;                 // share of the whole hull that is still there
    mutable double leftN = 1; mutable long long leftV = -1;
    double efficiency(Mod t) const;                          // 0..1 over all modules of a type
    void damageCell(int i, double dmg, DamageResult& r);
    bool canSwitch(int m) const { Mod t = d->modules[m].type; return t != Mod::Core && t != Mod::Conduit && t != Mod::Tank && t != Mod::Magazine; }
    double switchedOn(Mod t) const { int n = 0, on = 0; for (size_t k = 0; k < mods.size(); k++) if (d->modules[k].type == t) n++, on += !mods[k].off; return n ? double(on) / n : 0; }
    double cellMass(int i) const;
    void refresh(DamageResult& r);                           // severing, power, mass after damage
};
