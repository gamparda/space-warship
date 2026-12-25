#pragma once
#include "ship.h"

// What a dockyard sells for one kind of ship: a net of nodes, each bought next to one that is already ours (data/*.ups).
struct Ups {
    struct Node { std::string key; int slot = -1, pick = -1; bool root = false, relic = false; std::string needs; std::vector<int> price; struct Set { std::string what; char op; double by; }; std::vector<Set> sets; int levels() const { return root || relic ? 1 : int(price.size()); } };
    std::vector<Node> nodes; std::vector<std::pair<int, int>> links;
    struct Kit { std::vector<int> lv; std::vector<uint8_t> off; };                 // levels bought; nodes the captain has switched off
    static Ups load(const std::string& path);                                      // throws std::runtime_error
    int find(const std::string& key) const;                                        // -1: no such node
    Kit fresh() const;                                                             // only what every ship comes with
    bool beside(const Kit& k, int i) const;                                          // next to something we have
    bool suits(const Design& d, int i) const;                                      // has this hull the thing the node is about?
    int cost(const Kit& k, int i, double by = 1) const;                                           // of the next level; -1: not to be had for money
    bool opens(const Kit& k, int slot, int pick) const;                            // may this choice of the refit be fitted?
    bool idle(int i) const { return nodes[i].slot < 0 && !nodes[i].root && nodes[i].levels() == 1; }      // can be switched off
    std::shared_ptr<const Design> fit(const std::shared_ptr<const Design>& d, const Kit& k) const;
};
