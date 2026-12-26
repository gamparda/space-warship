#pragma once
#include <memory>
#include <string>
class Voyage; struct War; struct Task { int over = 0; std::string line() const; void step(Voyage&); };
std::unique_ptr<Task> taskFor(const War&, int act, int op, Voyage&, int ship);
