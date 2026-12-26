#include "task.h"
#include "voyage.h"
void Task::step(Voyage& v) { if (!v.foes()) over = 2; }
std::string Task::line() const { return ""; }
std::unique_ptr<Task> taskFor(const War&, int, int, Voyage& v, int) { v.siege(1); return std::make_unique<Task>(); }
