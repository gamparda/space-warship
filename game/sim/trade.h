#pragma once
#include "galaxy.h"

// What harbours buy and sell. Prices belong to the place and swing slowly; nothing has to be kept.
constexpr int GOODS = 5;                                                         // food, medicine, alloy, electronics, helium-3
struct Price { int buy, sell; };                                                 // cr for a ton: what we pay, what we get
Price priceOf(int sys, int site, int good, double t);                            // t: s
