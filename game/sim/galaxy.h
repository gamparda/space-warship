#pragma once
#include <string>
#include <vector>
#include "vec.h"

// The places there are to go: star systems within 50 light years, their planets, what floats about there, and the far places: black holes, pulsars, nebulae, galaxies, quasars.
// Written by tools/make_galaxy.py and tools/make_deep.py. Axes: ecliptic J2000. Light years between systems, metres from the main star inside one.
struct Star { std::string cls; double mass, r, temp, lum; V3 pos; double stop = 6; bool dense() const { return cls == "BH" || cls == "PSR" || cls == "NS"; } };      // stop: how near the drive goes, in radii
struct Body { std::string name; int kind, parent; V3 pos; double r, mu; int temp, src, flag; V3 pole; double stop, air; };      // stop: height where the cruise drive lets go; air: top of the atmosphere, m
struct Site { enum { Harbour, Wreck, Distress, Den, Signal }; int kind; std::string name; V3 pos; int body; };
struct StarSystem { int id; std::string name; V3 at; int danger; std::vector<Star> stars; std::vector<Body> bodies; std::vector<Site> sites;
    int cat = 0, seed = 0; double arrive = 0, edge = 3e13; V3 axis{0, 0, 1}; };                                                       // cat 0: an ordinary star; arrive: how far out a fold ends; edge: where the system stops; axis: of the disc or the beams
struct Galaxy {
    std::vector<StarSystem> sys;
    static Galaxy load(const std::string& path);                                 // throws std::runtime_error
    double ly(int a, int b) const { return len(sys[a].at - sys[b].at); }
};
