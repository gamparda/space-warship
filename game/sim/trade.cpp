#include "trade.h"
#include <algorithm>
#include <cmath>

static double chance(uint64_t a, uint64_t b, uint64_t c) { Rng r(a * 1000003 + b * 7919 + c * 104729 + 71); for (int i = 0; i < 4; i++) r.next(); return r.uni(); }
Price priceOf(int sys, int site, int good, double t) {
    static const double BASE[GOODS] = {12, 44, 20, 32, 26};
    double place = .78 + .44 * chance(uint64_t(sys), 501, uint64_t(good)), here = .96 + .08 * chance(uint64_t(sys), uint64_t(site), uint64_t(good) + 40), swing = 1 + .08 * std::sin(6.2831853 * (t / 5400 + chance(uint64_t(sys), 502, uint64_t(good))));
    double p = BASE[good] * place * here * swing; int sell = std::max(1, int(p * .97)); return {std::max(sell + 1, int(std::ceil(p * 1.04))), sell};
}
