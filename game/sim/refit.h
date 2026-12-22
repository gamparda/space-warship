#pragma once
#include <array>
#include "ship.h"

// Builds a ship from a base design and one choice in each of the four slots.
struct Refit {
    std::string base, common, option[4][4];
    static constexpr int COUNT = 256;
    static int code(const std::array<int, 4>& o) { return o[0] | o[1] << 2 | o[2] << 4 | o[3] << 6; }
    static std::array<int, 4> choices(int code) { return {code & 3, code >> 2 & 3, code >> 4 & 3, code >> 6 & 3}; }
    static Refit load(const std::string& shipPath, const std::string& refitPath);   // throws std::runtime_error
    std::shared_ptr<const Design> make(int code) const;
};

// The 8 km ship: four slots, two of four choices in each. The base design has everything; choices that were not made are taken out.
struct BigRefit {
    using Opt = std::array<int, 8>;                                                // slot k holds o[2k] < o[2k+1]
    struct Rule { bool chosen; std::vector<std::array<int, 2>> of; std::string lines; };
    std::string base; std::vector<Rule> rules;
    static constexpr int COUNT = 1296;
    static int code(const Opt& o);                                                 // -1 if it is not two different choices per slot
    static Opt choices(int code);
    static BigRefit load(const std::string& shipPath, const std::string& refitPath);
    std::shared_ptr<const Design> make(int code) const;
};
