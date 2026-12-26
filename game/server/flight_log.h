#pragma once
// A detailed record of the flight, for finding out afterwards why a ship did what it did. Only when the captain asks for it (settings), only on their own computer.
// One line each: "s" the ship several times a second, "c" what the captain ordered, "n" what the place reported, "p" the docking pilot took another step.
struct FlightLog {
    static constexpr size_t FULL = 60u << 20, KEEP = 10;                         // one file; how many of them stay
    std::ofstream f; std::string dir; size_t big = 0; double t = 0, next = 0; std::map<int, std::string> was;
    bool on() const { return f.is_open(); }
    void start(const std::string& d) {
        if (on()) return;
        namespace fs = std::filesystem; std::error_code e; dir = d; fs::create_directories(dir, e); std::vector<fs::path> L;
        for (auto& q : fs::directory_iterator(dir, e)) { auto n = q.path().filename().string(); if (n.rfind("flight_", 0) == 0 && q.path().extension() == ".log") L.push_back(q.path()); }
        std::sort(L.begin(), L.end()); for (size_t i = 0; i + KEEP <= L.size(); i++) fs::remove(L[i], e);      // our own old ones only; the names sort by time
        std::time_t now = std::time(nullptr); char b[64]; std::strftime(b, sizeof b, "flight_%Y%m%d_%H%M%S.log", std::localtime(&now)); f.open(dir + "/" + b, std::ios::app); big = 0; was.clear(); next = 0;
        line("# built " __DATE__ " " __TIME__ "; m, m/s, g; at: from the nearest harbour; q: w x y z");
    }
    void stop() { if (on()) { line("# end"); f.close(); } }
    void line(const std::string& s) { if (!on()) return; f << s << '\n'; big += s.size() + 1; f.flush(); if (big > FULL) { std::string d = dir; f.close(); start(d); } }
    void order(int ship, const std::string& op, const std::string& all) {        // never the word that opens a door, nor names
        static const std::set<std::string> NO = {"pass", "key", "join", "career", "voyage", "turn", "aim", "look", "eye", "ping", "log"}; if (on() && !NO.count(op)) line(head('c', ship) + " " + all.substr(0, 160));
    }
    std::string head(char k, int ship) const { char b[48]; snprintf(b, sizeof b, "%c t=%.2f id=%d", k, t, ship); return b; }
    static std::string v3(V3 p, int d = 1) { char b[120]; snprintf(b, sizeof b, "%.*f,%.*f,%.*f", d, p.x, d, p.y, d, p.z); return b; }
    template <class... A> static std::string f_(const char* m, A... a) { char b[400]; snprintf(b, sizeof b, m, a...); return b; }
    void ship(const Voyage& v, const Ship& s, const Dest& dest, bool now) {
        if (!on()) return;
        const Dock* d = s.dk.get(); static const char* WAY[] = {"free", "charge", "cruise", "jumpcharge", "jump"}; static const char* PH[] = {"far", "line", "slide", "touch", "pull", "held", "leave", "back", "hold", "hand", "fly"};
        std::string key = f_("%s phase=%s way=%d haul=%d%d again=%d tries=%d hand=%d hard=%d", WAY[v.mode], d ? PH[d->phase] : "-", d ? int(!d->way.empty()) : 0, d ? int(d->haul.on) : 0, d ? int(d->haul.brk) : 0, d ? d->again : 0, d ? d->tries : 0, d ? int(d->hand) : 0, d ? int(d->hard) : 0);
        bool step = was[s.id] != key; was[s.id] = key; if (step) line(head('p', s.id) + " " + key); if (!step && !now) return;
        int close = -1; double b = 1e300; auto& P = v.here().sites; for (size_t i = 0; i < P.size(); i++) if (double l = len(P[i].pos - v.origin - s.pos); l < b) b = l, close = int(i);
        std::string j = head('s', s.id) + " mode=" + WAY[v.mode] + f_(" sys=%d site=%d dist=%.0f hb=%d dest=%c%d", v.sys, close, close < 0 ? -1. : b, v.call(s), dest.kind ? dest.kind : '-', dest.i);
        if (close >= 0) j += " at=" + v3(s.pos + v.origin - P[close].pos);
        j += " pos=" + v3(s.pos) + " vel=" + v3(s.vel, 2) + f_(" v=%.1f q=%.4f,%.4f,%.4f,%.4f w=", len(s.vel), s.q.w, s.q.x, s.q.y, s.q.z) + v3(s.w, 4) + f_(" thr=%.2f retro=%.2f g=%.2f heat=%.3g", s.throttle, s.retro, len(s.acc) / G0, s.heat);
        j += f_(" in=thr%.2f,brake%d,manual%d,up%.2f,right%.2f,roll%.2f,tilt%d,tgt%d foes=%d", s.in.throttle, int(s.in.brake), int(s.in.manual), s.in.up, s.in.right, s.in.roll, int(s.in.tilt), s.in.target, v.foes());
        if (d) j += f_(" dock=%s,t%.1f,all%.1f,again%d,tries%d,still%d,left%.1f,over%.1f,stuck%.1f,odd%d,leg%d,miss%.1f,lean%d,help%.2f,berth%d haul=%d,go%d,stop%d,brk%d way=%d togo=", PH[d->phase], d->t, d->all, d->again, d->tries, d->still, d->left, d->over, d->stuck, int(d->odd), d->leg, d->miss, d->lean, d->help, d->berth, int(d->haul.on), d->haul.go, d->haul.stop, int(d->haul.brk), int(!d->way.empty())) + v3(d->togo) + " rate=" + v3(d->rate, 2) + f_(" tilt=%.3f", d->tilt);
        std::string off; for (size_t i = 0; i < s.hull.mods.size(); i++) if (!s.hull.mods[i].working() || s.hull.mods[i].off) off += (off.empty() ? "" : ",") + s.hull.d->modules[i].name + (s.hull.mods[i].off ? "" : "!");      // !: broken, not switched off
        line(j + " off=" + (off.empty() ? "-" : off));
    }
};
