// The jobs of a campaign, flown by simple captains in small, middling and very big ships: every one can be won and lost, ends in time, says each thing once, and comes out the same twice.
#include <algorithm>
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <future>
#include <map>
#include <mutex>
#include <thread>
#include "refit.h"
#include "voyage.h"
#include "war.h"
static int fails = 0;
#pragma GCC diagnostic ignored "-Wformat-zero-length"
#define CHECK(c, ...) do { bool ok = (c); printf("  %s %s  ", ok ? "ok  " : "FAIL", #c); printf("" __VA_ARGS__); puts(""); fails += !ok; } while (0)
static const Galaxy& G() { static Galaxy g = Galaxy::load(GALAXY); return g; }
static const char* FILES[] = {"", "titan", "destroyer", "sniper", "carrier", "patrol", "tug", "freighter", "frigate", "survey", "interceptor", "smuggler", "gunboat", "ram", "missile", "courier", "jammer", "armored", "privateer", "greyhound", "wolfhound", "hermit", "mammoth", "crane", "tortoise", "mastiff", "hyena", "dispatch", "reaver", "fast"};
static std::shared_ptr<const Design> D(int c) {
    static std::mutex m; static std::map<int, std::shared_ptr<const Design>> all; std::lock_guard l(m); auto& d = all[c];
    if (!d) d = c ? Design::load(std::string(DATA_DIR "/") + FILES[c] + ".ship") : Refit::load(DATA_DIR "/spine.ship", DATA_DIR "/cruiser.refit").make(0);
    return d;
}
static const char* NAMES[] = {"", "escort", "raid", "scout", "run", "capture", "wounded", "mines", "skirmish", "patrol", "courier", "survey", "salvage", "rescue"};
enum Style { Able, Clumsy, Idle };                                               // Clumsy: goes straight in, everything on, as fast as it can
struct Out { int over = 0, why = 0, go = 0, won = 0, lost = 0, steps = 0, done = 0, pay = 0; double t = 0, limit = 0; uint64_t hash = 0; bool alive = false, sound = true; std::string line; };

// where the danger is `level`, off a harbour
static int place(int level) { for (auto& s : G().sys) if (s.danger == level && s.id > 0 && !s.cat) for (auto& n : s.sites) if (n.kind == Site::Harbour) return s.id; return 0; }
static std::unique_ptr<Voyage> open(int cls, int level, uint64_t seed) {
    int sys = place(level), hb = 0; auto& S = G().sys[sys]; while (S.sites[hb].kind != Site::Harbour) hb++;
    auto up = std::make_unique<Voyage>(G(), sys, S.sites[hb].pos + V3{2e4, 0, 0}, seed); Voyage* v = up.get(); v->fate = 0;
    v->spawn = [v](int c, V3 p, V3 f, int team, const std::string& n) { int id = v->w.spawn(n, D(c), p, f, true); Ship* s = v->w.find(id); s->cls = c; s->team = team; return id; };
    int me = v->w.spawn("me", D(cls), {}, {1, 0, 0}); v->w.find(me)->team = 2; v->w.find(me)->cls = cls; v->crew = {me}; v->lead = me; return up;
}
static void pilot(Voyage& v, Task& T, Ship& s, Style how, bool armed) {
    if (how == Idle || !s.alive) return;
#pragma GCC diagnostic ignored "-Wmisleading-indentation"
    const V3 goal = T.goal - v.origin; auto fight = [&] { s.bot = true; }; auto still = [&] { s.bot = false; s.in.weaponsFree = false; };
    const bool rush = how == Clumsy; double gee = rush ? 1e9 : 200;
    switch (T.kind) {
    case Task::Escort: {
        V3 c, u; int n = 0; for (auto& k : T.marks) if (Ship* o = v.w.find(k.ship); o && !k.out && !k.in) c += o->pos, u += o->vel, n++; if (!n) return; c = c * (1. / n); u = u * (1. / n);
        if (rush) { still(); Task::steer(s, goal, {}, gee, 1e5); return; }
        if (armed && v.foes(1.6e5) && len(s.pos - c) < 9e4) fight(); else still(), s.in.radar = true, Task::steer(s, c + norm(s.pos - c, {0, 0, 1}) * (4000 + s.spec().radius * 1.5), u, gee, 3000); break; }
    case Task::Scout: case Task::Run: {
        if (rush || T.alarm) s.in.radar = true;
        if (T.kind == Task::Run) {
            still(); V3 way = norm(goal - s.pos), at = goal; if (!rush && !T.alarm) {      // through the widest gap ahead, drifting where they could see a flame
                V3 across = norm(cross(way, {0, 0, 1})); std::vector<std::pair<double, V3>> L; for (auto& k : T.marks) if (Ship* o = v.w.find(k.ship); o && dot(o->pos - s.pos, way) > -1e4) L.push_back({dot(o->pos - goal, across), o->pos});
                double near = 1e18; for (auto& [x, p] : L) near = std::min(near, len(p - s.pos));
                if (L.size() > 1) { std::sort(L.begin(), L.end(), [](auto& a, auto& b) { return a.first < b.first; }); double best = -1; V3 gap; for (size_t i = 0; i + 1 < L.size(); i++) { double g = len(L[i + 1].second - L[i].second) - .2 * std::abs(dot((L[i].second + L[i + 1].second) * .5 - s.pos, across)); if (g > best) best = g, gap = (L[i].second + L[i + 1].second) * .5; } at = gap + way * 3e4; }
                if (near < 1.9e5) { double c = dot(s.vel, norm(at - s.pos)); if (c > 700) { s.in.throttle = 0; return; } }
                Task::steer(s, at, L.size() > 1 ? way * 1200 : V3{}, gee, 2500); return;
            }
            Task::steer(s, goal, {}, gee, 1e5); return;
        }
        if (T.alarm && armed) { fight(); return; }
        Ship* to = nullptr; for (auto& k : T.marks) if (Ship* o = v.w.find(k.ship); o && o->alive && !k.out && (!to || len(o->pos - s.pos) < len(to->pos - s.pos))) to = o; still(); if (!to) return;
        s.in.target = to->id; double far = len(to->pos - s.pos); if (rush) { s.in.radar = true; Task::steer(s, to->pos + norm(s.pos - to->pos) * 1e4, {}, gee, 1e5); return; }
        double near = 1e18; for (auto& k : T.marks) if (Ship* o = v.w.find(k.ship); o && o->alive) near = std::min(near, len(o->pos - s.pos));
        V3 at = to->pos + norm(s.pos - to->pos) * (6.5e4 + s.spec().radius); const bool hush = far < 1.9e5 || near < 1.8e5; if (hush) Task::steer(s, at, {}, 36, 2500); else Task::steer(s, at, {}, gee, 6000);
        if (s.in.throttle > 0 && hush) s.in.throttle = std::min(s.in.throttle, .14); break; }
    case Task::Courier: { still(); if (!T.phase) { V3 o = T.marks[0].at - v.origin; Task::steer(s, o + norm(s.pos - o) * (3000 + s.spec().radius), {}, gee, 1e5); if (rush) s.in.throttle = 0; } else { s.in.radar = s.in.weaponsFree = armed; Task::steer(s, goal, {}, gee, 1e5); } break; }
    case Task::Survey: case Task::Salvage: case Task::Rescue: {
        if (!rush && armed && v.foes(2.5e5)) { fight(); return; }
        still(); s.in.radar = T.kind == Task::Survey; V3 at; double d = 1e18; for (auto& k : T.marks) if (!k.out && len(k.at - v.origin - s.pos) < d) d = len(k.at - v.origin - s.pos), at = k.at - v.origin;
        if (d < 1e17) Task::steer(s, at + norm(s.pos - at) * ((rush ? 3e4 : 2500) + s.spec().radius), {}, gee, 1e5); break; }
    case Task::Wounded: { still(); if (!T.phase) { V3 o = T.marks[0].at - v.origin; Task::steer(s, o + norm(s.pos - o) * (3000 + s.spec().radius), {}, gee, 1e5); } else Task::steer(s, goal, {}, rush ? 1e9 : T.twist == Task::Lied ? 75 : 105, 1e5); break; }
    case Task::Mines: {
        s.bot = false; s.in.weaponsFree = !rush; if (rush) { Task::steer(s, goal, {}, gee, 3000); return; } V3 way = norm(goal - (T.from - v.origin)); const Missile* m = nullptr; double d = 1e18;      // straight through, bending a little towards what is next, and round again for what is left
        for (auto& q : v.w.missiles) if (q.target < 0 && std::find(T.field.begin(), T.field.end(), q.id) != T.field.end()) { double x = len(q.pos - s.pos) - 1.5 * dot(q.pos - s.pos, norm(s.vel, way)); if (x < d) d = x, m = &q; }
        if (m) { V3 rel = m->pos - s.pos, on = norm(rel), off = norm(on * dot(rel, s.bow()) - rel, norm(cross(on, {0, 0, 1}))); Task::steer(s, m->pos + off * (3000 + s.spec().radius), on * (s.big() ? 200 : 350), 100, 900); } break; }
    case Task::Patrol: if (rush) { still(); Task::steer(s, goal + V3{3e5, 0, 0}, {}, gee, 1e5); } else if (v.foes(2e5) && len(s.pos - goal) < 1e5) fight(); else still(), s.in.radar = true, Task::steer(s, goal, {}, gee, 2000); break;
    default: if (rush) { still(); s.in.throttle = 0; return; } fight();
    }
}
static Out play(int kind, int cls, int level, int twist, Style how, uint64_t seed) {
    auto up = open(cls, level, seed); static const bool talk = getenv("TASK_TALK"); Voyage& v = *up; int me = v.crew[0]; Out o; v.task = std::make_unique<Task>(v, kind, twist, seed); Task& T = *v.task; o.limit = T.limit; bool armed = cls != 7 && cls != 27 && cls != 15 && cls != 9;
    for (int i = 0; i < 60 * 1000 && !T.over; i++) {
        if (Ship* s = v.w.find(me)) pilot(v, T, *s, how, armed);
        v.step(); for (auto& n : v.notes) o.go += n.k == "taskgo", o.won += n.k == "taskwon", o.lost += n.k == "tasklost", o.steps += n.k == "taskstep"; v.notes.clear();
        if (talk && i % 600 == 0) if (Ship* s = v.w.find(me)) { double near = 1e18; for (int f : T.foes) if (Ship* o = v.w.find(f); o && o->alive) near = std::min(near, len(o->pos - s->pos)); printf("%4.0f done %d phase %d seen %.1f harsh %.1f v %.0f thr %.2f nearest %.0f km goal %.0f km hull %.2f alarm %d foes %d\n", T.t, T.done, T.phase, T.seen, T.harsh, len(s->vel), s->throttle, near / 1e3, len(T.goal - v.origin - s->pos) / 1e3, s->hull.left(), T.alarm, v.foes()); }
        if (i % 600 == 0) { std::string l = T.line(); o.sound &= l.rfind(",\"tsk\":{", 0) == 0 && l.back() == '}' && l.size() < 200; if (i == 600) o.line = l; if (Ship* s = v.w.find(me)) o.sound &= finite(s->pos) && finite(s->vel); }
    }
    o.over = T.over; o.why = T.why; o.t = T.t; o.done = T.done; o.pay = T.pay(); o.hash = v.w.hash(); Ship* s = v.w.find(me); o.alive = s && s->alive;
    for (int i = 0; i < 60 * 30 && getenv("TASK_LONG") == nullptr && i < 60 * 3; i++) { v.step(); for (auto& n : v.notes) o.won += n.k == "taskwon", o.lost += n.k == "tasklost"; v.notes.clear(); }      // said once and then never again
    return o;
}

int main(int argc, char** argv) {
    setvbuf(stdout, nullptr, _IONBF, 0); const int only = argc > 1 ? atoi(argv[1]) : 0, N = argc > 2 ? atoi(argv[2]) : 6; 
    for (int c : {0, 1, 5, 7, 27, 2, 3, 8, 11, 12, 18, 17, 20, 22, 10}) D(c);
    if (argc > 4) { Out o = play(only, atoi(argv[3]), atoi(argv[4]), argc > 5 ? atoi(argv[5]) : 0, Able, N); printf("over %d why %d t %.0f\n", o.over, o.why, o.t); return 0; }      // one of them, told as it goes
    struct Job { int kind, cls, level, twist; Style how; std::vector<std::future<Out>> f; }; std::vector<Job> jobs;
    auto add = [&](int k, int c, int l, int t, Style s, int n) { if (!only || only == k) jobs.push_back({k, c, l, t, s, {}}), jobs.back().f.resize(n); };
    for (int k = 1; k < Task::Count; k++) {
        for (int c : {5, 0, 1}) add(k, c, c == 1 ? 3 : 2, 0, Able, N);
        add(k, 0, 5, 0, Able, N); if (k == 1 || k == 3 || k == 4 || k == 6 || k >= Task::Courier) add(k, 7, 2, 0, Able, N), add(k, 27, 2, 0, Able, N);
        add(k, 0, 2, 0, Clumsy, 3); add(k, 0, 2, 0, Idle, 2); for (int t = 1; t < 4; t++) add(k, 0, 2, t, Able, 4);
    }
    std::vector<std::pair<size_t, int>> todo; for (size_t j = 0; j < jobs.size(); j++) for (size_t i = 0; i < jobs[j].f.size(); i++) todo.push_back({j, int(i)});
    std::vector<std::vector<Out>> res(jobs.size()); for (size_t j = 0; j < jobs.size(); j++) res[j].resize(jobs[j].f.size());
    std::atomic<size_t> next = 0; std::vector<std::thread> th; for (unsigned k = 0; k < std::max(2u, std::thread::hardware_concurrency()); k++) th.emplace_back([&] { for (size_t i; (i = next++) < todo.size();) { auto [j, n] = todo[i]; auto& q = jobs[j]; res[j][n] = play(q.kind, q.cls, q.level, q.twist, q.how, 100 + n * 7); } }); for (auto& t : th) t.join();
    static const char* STYLE[] = {"able", "clumsy", "idle"}; static const char* TW[] = {"", "dark", "rival", "lied"}; bool ended = true, once = true, sound = true, intime = true; std::map<int, int> won, lost; std::map<int, std::vector<double>> times; std::map<std::pair<int, int>, int> by;
    for (size_t j = 0; j < jobs.size(); j++) {
        auto& q = jobs[j]; int w = 0; std::vector<double> T; std::string why; for (auto& o : res[j]) {
            w += o.over == 2; T.push_back(o.t); why += " " + (o.over == 2 ? std::string("W") + std::to_string(o.pay) : "L" + std::to_string(o.why) + "/" + std::to_string(o.done)) + "@" + std::to_string(int(o.t));
            ended &= o.over != 0; intime &= o.t <= o.limit + 1; once &= o.go == 1 && o.won + o.lost == 1 && (o.over == 2) == (o.won == 1); sound &= o.sound; (o.over == 2 ? won : lost)[q.kind]++; if (q.how == Able && !q.twist) times[q.kind].push_back(o.t);
        }
        if (q.how == Able && !q.twist) by[{q.kind, q.cls}] += w;
        std::sort(T.begin(), T.end()); printf("%-9s %-7s D%d %-6s %-5s won %d of %zu, median %3.0f s |%s\n", NAMES[q.kind], q.cls ? FILES[q.cls] : "cruiser", q.level, STYLE[q.how], TW[q.twist], w, T.size(), T[T.size() / 2], why.c_str());
    }
    CHECK(ended, "none hangs"); CHECK(intime, "none beyond its limit"); CHECK(once, "each says once that it begins and how it ends"); CHECK(sound);
    for (auto& [k, T] : times) { std::sort(T.begin(), T.end()); double m = T[T.size() / 2]; CHECK(won[k] > 0 && lost[k] > 0, "%s: %d won, %d lost", NAMES[k], won[k], lost[k]); CHECK(m > (k == Task::Skirmish ? 100 : 150) && m <= 720, "%s: half are over in %.0f s", NAMES[k], m); }
    for (auto& [k, n] : by) CHECK(n > 0, "%s in a %s: %d", NAMES[k.first], k.second ? FILES[k.second] : "cruiser", n);
    for (int k = 1; k < Task::Count; k++) if (!only || only == k) { auto a = std::async(std::launch::async, play, k, 0, 2, k % 4, Able, 5), b = std::async(std::launch::async, play, k, 0, 2, k % 4, Able, 5); Out x = a.get(), y = b.get(); CHECK(x.hash == y.hash && x.t == y.t && x.over == y.over, "%s: the same twice %s", NAMES[k], x.line.c_str()); }
    if (FILE* f = fopen(TEXTS, "rb")) {                                          // the texts tell of the same jobs
        std::string s; char b[4096]; for (size_t n; (n = fread(b, 1, sizeof b, f)) > 0;) s.append(b, n); fclose(f); size_t at = s.find("const OPS"); int bad = 0, n = 0;
        for (int c = 0; c < CAMPAIGNS && at != std::string::npos; c++) { at = s.find("\n\t[ ", at + 1); for (int i = 0; i < warOps(c); i++, n++) { at = s.find("kind = \"", at); if (at == std::string::npos) break; at += 8; std::string k = s.substr(at, s.find('"', at) - at); if (k == "hunt") k = "skirmish"; if (k != NAMES[taskOf(c, i)]) bad++, printf("  campaign %d, %d: %s in the texts\n", c, i, k.c_str()); } }
        CHECK(n == 50 && !bad, "%d operations", n);
    } else CHECK(false, "no texts");
    puts(fails ? "FAILED" : "ALL PASSED"); return fails;
}
