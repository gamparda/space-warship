#pragma once
#include <string>
#include <vector>
#include "vec.h"

// The places there are to go: star systems within 50 light years, their planets, and what floats about there.
// Written by tools/make_galaxy.py. Axes: ecliptic J2000. Light years between systems, metres from the main star inside one.
struct Star { std::string cls; double mass, r, temp, lum; V3 pos; };
struct Body { std::string name; int kind, parent; V3 pos; double r, mu; int temp, src, flag; V3 pole; double stop, air; };      // stop: height where the cruise drive lets go; air: top of the atmosphere, m
struct Site { enum { Harbour, Wreck, Distress, Den, Signal }; int kind; std::string name; V3 pos; int body; };
struct StarSystem { int id; std::string name; V3 at; int danger; std::vector<Star> stars; std::vector<Body> bodies; std::vector<Site> sites; };
struct Galaxy {
    std::vector<StarSystem> sys;
    static Galaxy load(const std::string& path);                                 // throws std::runtime_error
    double ly(int a, int b) const { return len(sys[a].at - sys[b].at); }
};
