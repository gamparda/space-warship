class_name Net extends Node
## Connection to the C++ combat server. Keeps the last snapshots and hands out interpolated states.
signal report(k: int, v: int)
signal joined
signal event(e: Dictionary)
signal lost(why: String)
signal note(k: String, v: int, more: Dictionary)            # travelling
signal refuse(op: String, why: String)
signal ask(who: String, to: int)
signal logbook(m: Dictionary)
signal board(m: Dictionary)
signal jobs(m: Dictionary); signal tale(m: Dictionary)
signal market(m: Dictionary); signal shipyard(m: Dictionary)
signal peek(m: Dictionary)
signal aboard(m: Dictionary)          # over to a dead ship
signal refitted(c: int)
signal war(m: Dictionary)              # the campaign, its results, the officers, the base
signal reel(m: Dictionary); signal bits(p: PackedByteArray)      # a fight that can be watched again; a piece of it
signal almanac(m: Dictionary); signal ruin(m: Dictionary)      # what was seen on the way; the six ruins
const DELAY := .1
var ws := WebSocketPeer.new()
var design: Dictionary                     # our own ship
var designs := {}                          # class -> design
var cls := {}                              # ship id -> class
var want_cls := 0                          # 0 cruiser, 1 titan, 2 destroyer, 3 sniper, 4 carrier
var want_opt: Array = []                   # refit of the cruiser
var me := -1
var snaps: Array[Dictionary] = []
var masks := {}            # ship id -> {ver, full, live, flips}
var names := {}
var open := false
var swap := -1; var server_pid := -1; var voyage := ""; var key := ""      # voyage: "" a plain battle, "new", "on" go on where we left
var word := ""; var _url := ""; var _name := ""; var _tries := 0; var _t := 0.0; var _q: Array = []; var _on := false; var _in := false

static func g(a) -> Vector3: return Vector3(a[0], a[2], -a[1])            # simulation (Z up) -> Godot (Y up)
static func s(v: Vector3) -> Vector3: return Vector3(v.x, -v.z, v.y)
static func gq(a) -> Quaternion: return Quaternion(a[1], a[3], -a[2], a[0]).normalized()
static func now() -> float: return Time.get_ticks_usec() * 1e-6

static func address(host: String, port: int) -> String:  ## a name goes through the encrypted web port, a bare number straight to the server
	host = host.strip_edges().trim_suffix("/")
	if host.contains("://"): return host + "/ws"
	if host == "localhost" or host.get_slice(":", 0).is_valid_ip_address(): return "ws://%s/ws" % (host if host.contains(":") else "%s:%d" % [host, port])
	return "wss://%s/ws" % host

func start(host: String, captain: String, spawn_server: bool, bots := 1, port := 8080, c := 0, foe := "spine", opt := [0, 0, 0, 0], trip := "") -> void:
	voyage = trip; want_cls = c; want_opt = opt; _url = address(host, port); _name = captain; _on = true; _tries = 0
	if spawn_server:
		var root := root_dir(); var exe := server_exe()
		if FileAccess.file_exists(exe): _may_run(exe); server_pid = OS.create_process(exe, ["--root", root, "--port", str(port), "--bots", str(bots), "--foe", foe, "--solo"] + (["--saves", OS.get_environment("SHIP_SAVES")] if OS.get_environment("SHIP_SAVES") else []) + (["--fate", OS.get_environment("SHIP_FATE")] if OS.get_environment("SHIP_FATE") else []))
	_dial()

static func _may_run(exe: String) -> void:              ## some unpackers on Linux forget that this file is a program
	if OS.has_feature("windows") or not FileAccess.file_exists(exe): return
	var m := FileAccess.get_unix_permissions(exe); if not m & FileAccess.UNIX_EXECUTE_OWNER: FileAccess.set_unix_permissions(exe, m | FileAccess.UNIX_EXECUTE_OWNER)
static func root_dir() -> String: return OS.get_environment("SHIP_ROOT") if OS.get_environment("SHIP_ROOT") else OS.get_executable_path().get_base_dir().path_join("server") if OS.has_feature("template") else ProjectSettings.globalize_path("res://").path_join("..").simplify_path()
func log_() -> void: send("log %d" % int(Opt.v.log))    ## a detailed record of the flight, written by our own server
static func server_exe() -> String: return OS.get_environment("SHIP_SERVER") if OS.get_environment("SHIP_SERVER") else root_dir().path_join(("" if OS.has_feature("template") else "build/") + ("server.exe" if OS.has_feature("windows") else "server"))          # the DEBUG launcher picks its own build
static var _refits := {}
static func refit_design(opt: Array) -> Dictionary:      ## a refitted cruiser with its numbers, worked out by the combat server itself
	var code := "".join(opt.map(func(x): return str(int(x)))); _may_run(server_exe())
	if not _refits.has(code):
		var o := []
		if not FileAccess.file_exists(server_exe()) or OS.execute(server_exe(), ["--root", root_dir(), "--dump-refit", code], o) != 0: return {}
		var d = JSON.parse_string(o[0]); if not d is Dictionary: return {}
		_refits[code] = d
	return _refits[code]

static func alone() -> bool: return not FileAccess.file_exists(server_exe())          ## no server program here (a tablet): refits are worked out by the one we meet on
var _look: WebSocketPeer; var _look_code := ""; var _look_t := 0.; var _look_sent := false; var _look_cb: Callable; static var yard := ""
func look(opt: Array, cb: Callable) -> void:             ## asks for a refitted ship; only the newest question counts. cb gets {} if nobody answers
	_look_code = "".join(opt.map(func(x): return str(int(x)))); _look_cb = cb; _look_t = 0.; _look_sent = false; _look = WebSocketPeer.new(); _look.inbound_buffer_size = 2 << 20
	if _look.connect_to_url(address(yard, 8080)) != OK: _looked({})
func _looked(d: Dictionary) -> void:
	_look.close(); _look = null; if d.size(): _refits[_look_code] = d
	_look_cb.call(d)
func _looking(dt: float) -> void:
	_look.poll(); _look_t += dt; var st := _look.get_ready_state()
	if st == WebSocketPeer.STATE_OPEN and not _look_sent: _look_sent = true; _look.send_text("show " + _look_code)
	while _look and _look.get_available_packet_count() > 0:
		var m: Variant = JSON.parse_string(_look.get_packet().get_string_from_utf8())
		if m is Dictionary and m.get("t", "") == "design": _looked(m); return
	if st == WebSocketPeer.STATE_CLOSED or _look_t > 8.: _looked({})

static func prototype(c := 1) -> Dictionary:             ## a ship as delivered: the 8 km one with everything on board, the destroyer, the sniper
	var key_ := "proto%d" % c; _may_run(server_exe())
	if not _refits.has(key_) and alone(): _refits[key_] = JSON.parse_string(FileAccess.get_file_as_string("res://title_%s.json" % Fleet.TITLE[c]))
	if not _refits.has(key_):
		var o := []; if not FileAccess.file_exists(server_exe()) or OS.execute(server_exe(), ["--root", root_dir(), "--dump-class", str(c)], o) != 0: return {}
		var d = JSON.parse_string(o[0]); if not d is Dictionary: return {}
		_refits[key_] = d
	return _refits[key_]

func captain_key() -> String:                          ## under which our voyage is kept; made once, stays on this computer
	if key: return key
	if OS.get_environment("SHIP_KEY"): key = OS.get_environment("SHIP_KEY"); return key
	var c := ConfigFile.new(); c.load("user://captain.cfg"); key = str(c.get_value("captain", "key", ""))
	if key.length() < 16: key = Crypto.new().generate_random_bytes(12).hex_encode(); c.set_value("captain", "key", key); c.save("user://captain.cfg")
	return key
var unbound := false                              # a voyage with everything open; else a career, kept under a name of its own
func saved(career := true) -> Dictionary:                             ## the voyage we could go on with, if this computer keeps one
	var f := FileAccess.open((OS.get_environment("SHIP_SAVES") if OS.get_environment("SHIP_SAVES") else root_dir().path_join("save")).path_join(captain_key() + ("c" if career else "") + ".sav"), FileAccess.READ); if not f or f.get_line() != "space-warship 1": return {}
	var o := {}
	while not f.eof_reached(): var w := f.get_line().split(" "); if w[0] in ["at", "ship", "been", "purse"]: o[w[0]] = w
	return {sys = int(o.at[1]), cls = int(o.ship[2]) if int(o.ship[1]) == 2 else int(o.ship[1]), been = o.been.size() - 1, cr = int(o.purse[1]) if o.has("purse") else 0} if o.has("at") and o.has("ship") and o.has("been") else {}

func _dial() -> void:
	ws = WebSocketPeer.new(); ws.inbound_buffer_size = 8 << 20; ws.max_queued_packets = 4096; ws.connect_to_url(_url)

func send(m: String) -> void:
	if open: ws.send_text(m)

func _process(dt: float) -> void:
	if _look: _looking(dt)
	if not _on: return
	ws.poll()
	match ws.get_ready_state():
		WebSocketPeer.STATE_OPEN:
			if not open: open = true; for x in (["pass " + word] if word and not server_pid > 0 else []) + ["delta"] + (["key " + captain_key() + ("" if unbound else "c"), "voyage " + voyage] + ([] if unbound else ["yard 1"]) if voyage else []) + ["class %d" % want_cls] + (["refit " + " ".join(want_opt.map(func(x): return str(int(x))))] if want_opt.size() in [4, 8] else []) + ["join " + _name]: ws.send_text(x)
			while ws.get_available_packet_count() > 0:
				var p := ws.get_packet()
				if ws.was_string_packet(): hear(p)
				else: bits.emit(p)
		WebSocketPeer.STATE_CLOSED:
			if open: open = false; _on = false; lost.emit("서버 연결 끊김"); return
			_t += dt
			if _t > .4:
				_t = 0; _tries += 1
				if _tries > 12: _on = false; lost.emit("서버 접속 실패")
				else: _dial()
	play_events()

func play_events() -> void:
	var T := now() - DELAY
	while _q.size() and _q[0].at <= T: event.emit(_q.pop_front())

func hear(p: PackedByteArray) -> void: _take(JSON.parse_string(p.get_string_from_utf8()))          ## one message of the server

func _take(m) -> void:
	if not m is Dictionary: return
	m.at = now()
	match m.t:
		"s":
			var o: Array = m.me.p
			for t in m.trk:
				if t.has("p"): t.rel = g([t.p[0] - o[0], t.p[1] - o[1], t.p[2] - o[2]])
				if t.has("n"): names[int(t.i)] = t.n
				t.i = int(t.i); t.l = int(t.l)
			m.me.tgt = int(m.me.tgt); var mi := int(m.me.i)
			if swap >= 0 and int(m.me.c) == swap: design = designs[swap]; cls[mi] = swap; want_cls = kind(swap); snaps.clear(); snaps.append(m); refitted.emit(swap); swap = -1; return          # from here on it is the other ship
			cls[mi] = int(m.me.c)
			if mi != me and masks.has(me): masks[mi] = masks[me]; masks.erase(me)          # phantoms shuffled the numbers
			me = mi
			for t in m.trk: if t.has("c"): cls[t.i] = int(t.c)
			if snaps.size() and m.has("nav") and snaps[-1].has("nav") and m.nav.sy != snaps[-1].nav.sy: snaps.clear()      # another star
			if snaps.size() and g(m.me.p).distance_to(g(snaps[-1].me.p)) > 3e4: snaps.clear()          # we jumped: nothing to blend with
			snaps.append(m)
			if snaps.size() > 12: snaps.pop_front()
			if not _in: _in = true; joined.emit()
		"mask":
			var h: PackedByteArray = m.b.to_ascii_buffer(); var L := PackedByteArray(); L.resize(h.size() * 4); cls[int(m.i)] = int(m.c)
			for c in h.size():
				var v := h[c]
				if v == 48: continue
				v = v - 48 if v < 58 else v - 87; var o := c * 4; L[o] = v & 1; L[o + 1] = v >> 1 & 1; L[o + 2] = v >> 2 & 1; L[o + 3] = v >> 3
			L.resize(designs[int(m.c)].owner.size()); masks[int(m.i)] = {ver = int(m.ver), full = int(m.ver), live = L, flips = []}
		"flip":
			var k: Dictionary = masks.get(int(m.i), {})
			if k.is_empty(): return
			var f := PackedInt32Array(m.f)
			for i in f: k.live[i] = 1 - k.live[i]
			k.ver = int(m.ver); k.flips.append([k.ver, f])
			if k.flips.size() > 200: k.flips.pop_front(); k.full = k.flips[0][0] - 1
		"design":
			designs[int(m.c)] = m; ShipView.prepare(m)
			if design.is_empty(): design = m                    # the first one is always our own
		"hello": me = int(m.i); if Opt.v.log or OS.get_environment("SHIP_LOG") == "1": send("log 1")
		"n": note.emit(m.k, int(m.v), m)
		"no":
			if m.w == "pass": open = false; _on = false; ws.close(); lost.emit("서버 암호 불일치")
			else: refuse.emit(m.k, m.w)
		"ask": ask.emit(m.n, int(m.i))
		"log": logbook.emit(m)
		"board": board.emit(m)
		"jobs": jobs.emit(m)
		"tale": tale.emit(m)
		"market": market.emit(m)
		"yard": shipyard.emit(m)
		"peek": peek.emit(m)
		"aboard": aboard.emit(m)
		"refit": swap = int(m.c)
		"war", "warres", "staff", "base", "told", "fetched": war.emit(m)
		"reel", "reelcut": reel.emit(m)
		"alm": almanac.emit(m); ruin.emit(m)
		"ruin": ruin.emit(m)
		"xo": report.emit(int(m.k), int(m.v))
		"e": m.f = int(m.f); m.o = int(m.o); m.m = int(m.m); _q.append(m)

func design_of(id: int) -> Dictionary: return designs.get(cls.get(id, -1), design)
func kind(c: int) -> int: return ShipView.kind_of(designs.get(c, {}))          ## which hull: 0 cruiser, 1 the 8 km ship, 2 destroyer, 3 sniper, 4 carrier
func is_big(c: int) -> bool: return int(designs.get(c, {}).get("k", 0)) == 1
func has(what: String) -> bool: return bool(design.get("has", {}).get(what, 0))
func last() -> Dictionary: return snaps[-1] if snaps.size() else {}

func state() -> Dictionary:
	## own ship plus everything else relative to it, 100 ms in the past
	if snaps.is_empty(): return {}
	if snaps.size() == 1: snaps.append(snaps[0])
	var T := now() - DELAY; var i := snaps.size() - 2
	while i > 0 and snaps[i].at > T: i -= 1
	var a := snaps[i]; var b := snaps[i + 1]
	var k := clampf((T - a.at) / maxf(.001, b.at - a.at), 0, 1.5); var q := minf(k, 1)
	var m: Dictionary = b.me.duplicate(); m.rot = gq(a.me.q).slerp(gq(b.me.q), q); m.vel = g(a.me.v).lerp(g(b.me.v), k)
	m.dgr = b.me.get("dgr", []); m.wb = g(a.me.w).lerp(g(b.me.w), q); m.alpha = (g(b.me.w) - g(a.me.w)) / .05
	var tr := []
	for t in b.trk:
		var u: Dictionary = t.duplicate(); u.dir = g(t.b)
		if t.has("rel"): u.pos = t.rel; u.vel = g(t.v)
		if t.has("q"): u.rot = gq(t.q)
		for o in a.trk:
			if o.i != t.i: continue
			u.dir = g(o.b).lerp(u.dir, q).normalized()
			if t.has("rel") and o.has("rel") and o.rel.distance_to(t.rel) < 3e4: u.pos = o.rel.lerp(t.rel, k)
			if t.has("q") and o.has("q"): u.rot = gq(o.q).slerp(u.rot, q)
			if t.has("tur") and o.has("tur"): u.tur0 = o.tur
		tr.append(u)
	m.tur0 = a.me.tur; m.k = q; var R := {me = m, trk = tr, pr = b.pr, ms = b.ms, cr = b.get("cr", []), la = b.la, ph = b.ph, o = b.me.p, dt = T - b.at}
	for w in ["bt2", "tsk"]: if b.has(w): R[w] = b[w]
	if b.has("nav"):                          # where we are in the system, 64-bit
		var v: Dictionary = b.nav.duplicate(); var u: Dictionary = a.get("nav", b.nav); if u.z != v.z or u.sy != v.sy: u = v
		var f: float = k if u.sy == v.sy else 1.; var pa: Array = a.me.p if u == a.get("nav") else b.me.p; v.at = range(3).map(func(j): return lerpf(u.o[j] + pa[j], v.o[j] + b.me.p[j], f))
		v.mt = lerpf(u.mt, v.mt, f) if u.md == v.md else v.mt; R.nav = v
	return R

func quit_server() -> void:
	if open and voyage: ws.send_text("save"); for i in 12: ws.poll(); OS.delay_msec(8)
	if server_pid > 0: OS.kill(server_pid); server_pid = -1
