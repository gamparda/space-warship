#pragma once
#include <cstring>
// What is kept of a fight so that it can be watched again: the truth about every ship, whoever saw it. One Reel for each place where shots fall.
// It is handed out only when the fight is over, and only to those who took part. The client keeps it; the server forgets it.
// Little endian. "SWR1", length of the head, the head (JSON), then the sections as long as the head says.
struct Reel {
    static constexpr double EVERY = .2, QUIET = 8, LONG = 1800, TAIL = 5;         // seconds between two pictures; without a shot until it is over; the longest one
    static constexpr size_t FULL = 60u << 20;
    struct Who { int id = -1, cls = 0, team = 0, of = -1; std::string name; bool bot = true; uint32_t ver = 0, wver = 0; bool wfirst = true; double worn = 0; std::vector<uint8_t> cells; };
    struct Shot { double t; V3 p, v, last; int owner, kind; uint64_t seen; };
    std::vector<Who> who; std::map<int, int> now; std::map<uint32_t, Shot> air;      // now: ship -> its line in `who`
    std::string shots, events, masks, frames, index, where; std::vector<int> used; std::map<int, int> last;      // last: ship -> the line it had, also when it is gone
    uint64_t t0 = 0; double t = 0, lastShot = 0, next = 0; int hits = 0, dead = 0, nFrames = 0, no = 0, sys = 0, rule = -1; V3 off, at, mid, base; bool over = false, full = false;

    template <class T> static void put(std::string& s, T v) { char b[sizeof(T)]; memcpy(b, &v, sizeof v); s.append(b, sizeof v); }
    static void f3(std::string& s, V3 v) { put(s, float(v.x)); put(s, float(v.y)); put(s, float(v.z)); }
    static int16_t s16(double v) { return int16_t(std::clamp(v, -32767., 32767.)); }
    static uint8_t u8(double v) { return uint8_t(std::clamp(v, 0., 255.)); }
    int line(int id) const { auto i = now.find(id); return i == now.end() ? 0xFFFF : i->second; }
    int enter(const Ship& s) {
        if (who.size() >= 2000) return -1;
        Who w; w.id = s.id; w.cls = s.cls; w.team = s.team; w.name = s.name; w.bot = s.bot; w.of = s.phantomOf; int k = int(who.size());
        w.cells.resize(s.hull.hp.size()); for (size_t i = 0; i < w.cells.size(); i++) w.cells[i] = s.hull.alive(int(i));
        w.ver = s.hull.version; put(masks, float(t)); put(masks, uint16_t(k)); put(masks, int32_t(-1)); put(masks, uint32_t((w.cells.size() + 7) / 8));      // -1: all of it, one bit for a cell
        for (size_t i = 0; i < w.cells.size(); i += 8) { uint8_t b = 0; for (size_t j = i; j < i + 8 && j < w.cells.size(); j++) b |= w.cells[j] << (j - i); put(masks, b); }
        if (std::find(used.begin(), used.end(), s.cls) == used.end()) used.push_back(s.cls);
        who.push_back(std::move(w)); now[s.id] = k; last[s.id] = k; return k;
    }
    void close(uint32_t id, const Shot& g, double end) { if (end <= g.t) end = g.t + .02; (void)id; put(shots, float(g.t)); put(shots, float(end)); put(shots, uint16_t(g.owner)); put(shots, uint8_t(g.kind)); put(shots, uint8_t(0)); f3(shots, g.p); f3(shots, g.v); }      // 36 bytes
    // the fight that has gone on for one step; off: how far the zero point of the place has moved since it began
    void step(World& w, V3 moved) {
        if (over || full) { if (full) for (auto& e : w.events) if (e.type == Event::Fire || e.type == Event::Hit || e.type == Event::SpinalFire) lastShot = double(w.tick - t0) * DT; t = double(w.tick - t0) * DT; return; }
        off = moved; t = double(w.tick - t0) * DT;
        for (auto& e : w.events) {
            switch (e.type) { case Event::Unmask: case Event::Phantom: case Event::Overheat: case Event::Fault: case Event::Mended: case Event::Burnt: case Event::Spread: case Event::Doused: case Event::Vented: case Event::WarpFail: continue; default: break; }
            if (e.type == Event::Fire || e.type == Event::Hit || e.type == Event::SpinalFire || e.type == Event::Launch || e.type == Event::Killed) lastShot = t;
            if (e.type == Event::Hit) hits++;
            if (e.type == Event::Killed) dead++;
            const bool world = e.type == Event::Intercept || e.type == Event::CraftLost || e.type == Event::Shock || e.type == Event::Warp || (e.type == Event::Launch && e.module < 0);
            put(events, float(t)); put(events, uint8_t(e.type)); put(events, uint8_t(e.spinal)); put(events, uint16_t(line(e.from))); put(events, uint16_t(line(e.to))); put(events, int16_t(e.module)); put(events, int32_t(e.count));
            f3(events, world ? e.a + off : e.a); f3(events, e.type == Event::Warp ? e.b + off : e.b);      // 40 bytes
        }
        if (w.tick % 2 == 0) {
            for (auto& g : w.slugs) {
                V3 p = g.pos + off; auto i = air.find(g.id);
                if (i != air.end()) { auto& a = i->second; a.last = p; a.seen = w.tick; if (len(a.p + a.v * (t - a.t) - p) < 40) continue; close(g.id, a, t); air.erase(i); }      // a field bent it
                else if (g.age > .1 && t > .2) continue;                          // it was on its way before we looked
                air[g.id] = {t, p, g.vel, p, line(g.owner), g.spinal, w.tick};
            }
            for (auto i = air.begin(); i != air.end();) if (i->second.seen != w.tick) close(i->first, i->second, t), i = air.erase(i); else ++i;
        }
        if (t >= next) { next = t + (w.ships.size() > 14 ? EVERY * 2 : EVERY); picture(w); }
        if (frames.size() + shots.size() + events.size() + masks.size() > FULL || t > LONG) full = true;
    }
    void picture(World& w) {
        for (auto& s : w.ships) if (s->real() || s->alive) { int k = line(s->id); if (k == 0xFFFF) enter(*s); else if (who[k].cls != s->cls || who[k].cells.size() != s->hull.hp.size() || (s->alive && s->deadFor == 0 && gone.count(k))) gone.erase(k), enter(*s); else if (!s->alive) gone.insert(k); }      // under the same number comes a new ship
        put(index, float(t)); put(index, uint32_t(frames.size())); nFrames++;
        size_t at_ = frames.size(); put(frames, uint16_t(0)); int n = 0;
        for (auto& s : w.ships) {
            int k = line(s->id); if (k == 0xFFFF) continue;
            Who& q = who[k]; n++; flips(k, *s); if (q.wfirst || (q.wver != s->hull.version && (nFrames + k) % 5 == 0)) q.worn = s->hull.worn(), q.wver = s->hull.version, q.wfirst = false;
            put(frames, uint16_t(k)); f3(frames, s->pos + off); f3(frames, s->vel); for (double c : {s->q.w, s->q.x, s->q.y, s->q.z}) put(frames, s16(c * 32767));
            put(frames, uint8_t(int(s->alive) | int(s->lame > 0) << 1 | int(s->dashT > 0) << 2 | int(!s->real()) << 3 | int(s->spool > 0) << 4 | int(s->blackout > 0) << 5));
            put(frames, u8((1 - q.worn) * 200)); put(frames, u8(s->throttle * 200)); put(frames, u8(s->h() * 100)); put(frames, u8(s->field * 200)); put(frames, u8(s->spool * 20));
            put(frames, uint8_t(std::min<size_t>(s->turrets.size(), 255))); put(frames, uint8_t(std::min<size_t>(s->beams.size(), 255)));                 // 2 + 24 + 8 + 8 = 42 bytes
            for (size_t i = 0; i < s->turrets.size() && i < 255; i++) put(frames, s16(std::remainder(s->turrets[i].az, 6.283185307) * 10000)), put(frames, s16(s->turrets[i].el * 10000));
            for (size_t i = 0; i < s->beams.size() && i < 255; i++) put(frames, uint16_t(s->beams[i].first)), put(frames, uint32_t(s->beams[i].second));
        }
        uint16_t c = uint16_t(n); memcpy(&frames[at_], &c, 2);
        size_t m = std::min<size_t>(w.missiles.size(), 1500), k = std::min<size_t>(w.crafts.size(), 600); put(frames, uint16_t(m)); put(frames, uint16_t(k));
        for (size_t i = 0; i < m; i++) { auto& g = w.missiles[i]; flying(g.id, line(g.owner), line(g.target), g.pos, g.vel, len(g.acc) > 1 ? norm(g.acc) : V3{}, g.torp); }
        for (size_t i = 0; i < k; i++) { auto& g = w.crafts[i]; flying(g.id, line(g.owner), 0xFFFF, g.pos, g.vel, g.dir, len(g.acc) > 100); }
    }
    void flying(uint32_t id, int own, int to, V3 p, V3 v, V3 d, bool k) { put(frames, id); put(frames, uint16_t(own)); put(frames, uint16_t(to)); f3(frames, p + off); f3(frames, v); for (double c : {d.x, d.y, d.z}) put(frames, int8_t(c * 127)); put(frames, uint8_t(k)); }      // 36 bytes
    void flips(int k, const Ship& s) {
        Who& q = who[k]; if (q.ver == s.hull.version || q.cells.size() != s.hull.hp.size()) return;
        q.ver = s.hull.version; std::string b; int n = 0;
        for (size_t i = 0; i < q.cells.size(); i++) if (uint8_t a = s.hull.alive(int(i)); a != q.cells[i]) q.cells[i] = a, n++, put(b, uint32_t(i));
        if (n) put(masks, float(t)), put(masks, uint16_t(k)), put(masks, int32_t(n)), put(masks, uint32_t(n * 4)), masks += b;
    }
    std::set<int> gone;
    bool worth() const { return hits > 0 && (dead > 0 || hits >= 6 || lastShot > 5); }
    std::shared_ptr<const std::string> finish(const std::vector<std::string>& designs) {
        over = true; for (auto& [id, g] : air) close(id, g, t);
        air.clear(); double end = std::min(t, lastShot + TAIL); char b[400]; std::string d, h, D;
        for (int c : used) { snprintf(b, sizeof b, "%s[%d,%zu]", d.empty() ? "" : ",", c, designs[c].size()); d += b; D += designs[c]; }
        for (auto& w : who) { snprintf(b, sizeof b, "%s[%d,%d,%d,%d,", h.empty() ? "" : ",", w.cls, w.team, int(w.bot), w.of < 0 ? -1 : last.count(w.of) ? last[w.of] : -1); h += b; h += "\"" + w.name + "\"]"; }
        snprintf(b, sizeof b, "{\"v\":1,\"len\":%.2f,\"cut\":%d,\"sys\":%d,\"rule\":%d,\"at\":[%.0f,%.0f,%.0f],\"mid\":[%.0f,%.0f,%.0f],\"size\":[%zu,%zu,%zu,%zu,%zu,%zu],", end, int(full), sys, rule, at.x, at.y, at.z, mid.x, mid.y, mid.z, D.size(), shots.size(), events.size(), masks.size(), index.size(), frames.size());
        std::string j = b; j += "\"where\":\"" + where + "\",\"designs\":[" + d + "],\"ships\":[" + h + "]}"; auto o = std::make_shared<std::string>("SWR1"); put(*o, uint32_t(j.size())); *o += j; *o += D; *o += shots; *o += events; *o += masks; *o += index; *o += frames; return o;
    }
};
