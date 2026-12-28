class_name Decks extends Node3D
## Five decks round the bridge and the reactor hall: passages, 64 rooms, two stair towers, two lifts and eight crawl ways (ship/deck_plan.py).
## Rooms are read from disk when somebody comes near their door and forgotten again later; only what can be seen through open doors is drawn.
const FWD := Vector2i(19, 5); const AFT := Vector2i(7, 5); const WASH := [Vector2i(18, 6), Vector2i(18, 7)]
const TURN := {d = 0., r = 90., u = 180., l = 270.}; const OUT := {d = Vector3(0, 0, 1), r = Vector3(1, 0, 0), u = Vector3(0, 0, -1), l = Vector3(-1, 0, 0)}
const DUCT := Transform3D(Basis.IDENTITY, Vector3(0, -80, 0)); const DUCT_L := 9.
## whose damage a room feels: kinds of parts of the ship
const HURT := {reactor = ["reactor_dd", "reactor_ca", "reactor_sn", "reactor_ctl", "aux_reactor", "switchgear", "coolant", "pumps"], capacitor = ["capacitors", "warpcoil"], engine = ["engine_ctl", "flywheel"], radiator = ["radiator"], magazine = ["magazine", "shell_lift", "armory"], sensor = ["radar", "sensors", "astronomy", "dome", "wc5"], core = ["bridge_dd", "bridge_ca", "bridge_sn", "briefing", "ready", "navcomp", "comms", "servers", "blackbox", "captain", "officers"],
	turret = ["turret"], spinal = ["gun_sn"], pd = ["lasers"], launcher = ["missiles", "torpedoes"], ring = ["warpfield"], coil = ["warpcoil"], foundry = ["nano", "workshop", "stores"], decoy = ["decoys"], bay = ["hangar"], tank = ["water", "oxygen", "waste", "greenhouse"]}
## what one hears: kind, loudness, pitch
const NOISE := {reactor_dd = ["pump", -13., .7], reactor_ca = ["pump", -11., .5], reactor_sn = ["elec", -13., .6], gun_sn = ["elec", -15., .4], comms = ["fan", -16., 1.3], servers = ["fan", -9., 1.2], navcomp = ["fan", -12., .9], radar = ["elec", -18., 1.], switchgear = ["elec", -9., 1.], capacitors = ["elec", -11., .7], warpcoil = ["elec", -8., .5], warpfield = ["elec", -7., .35], aux_reactor = ["pump", -14., .6], reactor_ctl = ["fan", -17., .8], pumps = ["pump", -5., 1.], coolant = ["fan", -12., .5], water = ["water", -14., .8], oxygen = ["water", -13., 1.3],
	greenhouse = ["water", -20., 1.6], waste = ["pump", -10., .8], laundry = ["pump", -11., 1.3], engine_ctl = ["pump", -7., .5], flywheel = ["pump", -8., 1.8], radiator = ["pump", -12., .7], nano = ["elec", -15., 1.6], workshop = ["fan", -13., 1.], decoys = ["elec", -16., .8], lasers = ["fan", -13., 1.5], galley = ["fan", -14., .8], pantry = ["fan", -9., .6], medbay = ["fan", -21., 1.], surgery = ["fan", -19., 1.2], hangar = ["fan", -13., .4], lounge = ["fan", -26., .6], shell_lift = ["pump", -9., .9], magazine = ["fan", -20., .5], missiles = ["pump", -15., .6], decon = ["fan", -14., 1.1]}
## what can break down in a room (game/sim/faults.cpp, same order): name in the plan, what happened, what it costs, what one does about it, spark or flame
const FAULT := [["breaker", "차단기 내려감", "발전량 30% 감소", "차단기 올리기"], ["pump", "냉각 펌프 멈춤", "냉각 40% 감소", "펌프 다시 돌리기"], ["engine", "엔진 제어 고장", "추력 35% 감소", "제어 회로 바꾸기"], ["fire", "화재", "방치하면 탄약 소실", "불 끄기"], ["loader", "장전기 걸림", "재장전 3배 지연", "장전기 풀기"], ["arc", "축전기 방전", "충전 40% 감소", "축전기 잇기"], ["sensor", "센서 고장", "조준·탐지 절반", "센서 다시 맞추기"], ["server", "서버 멈춤", "부함장이 꺼짐", "서버 다시 켜기"], ["gun", "포 구동 고장", "조준·충전 지연", "구동부 고치기"]]
## what the captain can order at a breakdown, by the number keys: name, words
const ORDERS := {first = "이것부터 고치기", door = "문 닫기", open = "문 열기", vent = "공기 빼기"}
const AIRLESS := 30.          ## so long nobody gets into a room whose air was let out
var fixing := -1; var fix_p := Vector3.ZERO; var fix_t := 0.; var blaze := {}; var fading: Array = []; var first := -1; var sealed_ := {}; var airless := {}; var vent_ask := -1; var vent_t := 0.; var venting := {}; var can: Node3D; var jet: GPUParticles3D; var veil: MeshInstance3D; var veil_m: ShaderMaterial; var pane := {}; var veil_k := 0.; var crackle := AudioStreamPlayer.new()
var crew: Crew; var inside: Node; var glass := Glass.new(); var D := {}; var rooms := {}; var R := {}; var floors_of: Array = []; var sees: Array = []; var passage: Array = [null, null, null, null, null]; var bins: Array = [{}, {}, {}, {}, {}]; var leaf := {}; var place := "bridge"; var cell := FWD; var deck := 2; var towers := {}; var ways := {}; var duct := {}
var lifts := {}; var zones: Array = []; var said := ""; var said_t := 0.; var black := 0.; var then: Callable; var lit := {}; var noise := AudioStreamPlayer.new(); var noise_k := ""; var loops := {}; var rush := AudioStreamPlayer.new(); var spots: Array = []; var pick_t := 0.; var steams: Array = []; var pool: Array = []; var keep := 9; var hurts := {}; var mess := {}; var since := 0.

func top() -> int: return int(D.low) + 1          ## deck number and floor number add up to this
func has_deck(k: int) -> bool: return k >= 0 and k < 5 and D.names[k] != ""
func _made(t: Dictionary) -> String: return D.stairs if t.kind == "stairs" else "lift"          ## the model a tower uses
func seen(s: String) -> bool: return rooms.has(s) and rooms[s].ready_ and rooms[s].shown
func sparks_at() -> Array:                                            ## where sparks fall when the ship is hit: bridge, reactor room, along the passages
	var L := []; for q in [[D.bridge, 2.3, 2.4, [Vector2(2.4, 1.6), Vector2(-2.2, 4.8)]], [D.reactor, 4.1, 4.1, [Vector2(3.2, 3.), Vector2(-3., 9.)]]]: for v in q[3]: L.append(R[q[0]].T * Vector3(v.x, q[1], v.y))
	for k in 5: var C: Array = D.sees[k].keys(); for i in 3 if C.size() else 0: var a: PackedStringArray = C[C.size() * (2 * i + 1) / 6].split(","); L.append(_mid(Vector3i(int(a[0]), int(a[1]), k)) + Vector3(0, 2.4, .4))
	return L
func home() -> void:                                                  ## one always comes in on the bridge
	if D.bridge: _new(D.bridge, R[D.bridge].T).poll(true); _deck(2)
	Room.warm()
func read(plan: String) -> void:
	D = JSON.parse_string(FileAccess.get_file_as_string("res://models/decks%s.json" % plan)); if D.bridge: place = D.bridge
	for r in D.rooms:
		r.T = Transform3D(Basis(Vector3.UP, deg_to_rad(r.yaw)), Vector3(r.at[0], D.y[r.deck], r.at[1])); r.I = r.T.affine_inverse(); r.c = Vector2i(r.cell[0], r.cell[1]); r.deck = int(r.deck); r.D = Vector3(r.door[0], D.y[r.deck], r.door[1]); R[r.slug] = r
	for k in 5:
		var s := {}; for q in D.sees[k]: var a: PackedStringArray = q.split(","); s[Vector2i(int(a[0]), int(a[1]))] = D.sees[k][q].map(func(e): return Vector2i(e[0], e[1]))
		sees.append(s)
	for q in D.tower:
		var c := Vector2i(q.cell[0], q.cell[1]); var st: bool = q.kind == "stairs"; var z: float = D.z0 + (c.y if st else c.y + 1) * D.cell; var x: float = D.x0 + (c.x + .5) * D.cell; var own: bool = q.has("at")          # own: the stairs lie straight at the passage, not in a bay of their own
		var T := Transform3D(Basis(Vector3.UP, 0. if st else PI), Vector3(x, 0, z)); if own: T = Transform3D(Basis(Vector3.UP, deg_to_rad(q.yaw)), Vector3(q.at[0], 0, q.at[1]))
		towers[q.name] = {name = q.name, kind = q.kind, T = T, I = T.affine_inverse(), c = c if own else c + Vector2i(0, -1 if st else 1), open = [0., 0., 0., 0., 0.], want = [false, false, false, false, false]}
		if not st: lifts[q.name] = {y = 0., goal = 2, at = 2, go = false, v = 0., wait = 0.}
	for q in D.crawl: ways[q[0]] = q[1]; ways[q[1]] = q[0]
func setup(i: Node) -> void:
	inside = i; keep = 4 if Gfx.lite else 6 if Gfx.lean else 10
	for p in [noise, rush]: p.bus = "Hum"; add_child(p)
	add_child(glass); glass.setup(inside)
	var L := {fan = func(q, n): return n * .5 + sin(TAU * 60 * q) * .10 + sin(TAU * 180 * q) * .04, pump = func(q, n): return (sin(TAU * 24 * q) * .5 + sin(TAU * 48 * q) * .22 + n * .3) * (.7 + .3 * sin(TAU * 6 * q)), elec = func(q, _n): return signf(sin(TAU * 100 * q)) * .10 + sin(TAU * 200 * q) * .16 + sin(TAU * 50 * q) * .2, water = func(q, n): return n * (.4 + .25 * sin(TAU * 3 * q) * sin(TAU * 5 * q))}
	for k in L: loops[k] = inside.main.sfx.loop("l_" + k, L[k], {fan = .12, pump = .15, elec = .5, water = .3}[k])
	rush.stream = inside.main.sfx.loop("l_rush", func(_q, n): return n * .5, .55); var S9: Sfx = inside.main.sfx
	S9.own("flush", 4.2, func(q, n): return (n * .9 + sin(TAU * (70 + 40 * sin(q * 9)) * q) * .12) * smoothstep(0., .12, q) * (exp(-q * .9) + .10 * smoothstep(1.2, 2., q)) * minf(1, (4.2 - q) * 2), .42); S9.own("bell", 3.4, func(q, _n): return (sin(TAU * 523 * q) * .4 + sin(TAU * 1255 * q) * .2 * exp(-q * 2) + sin(TAU * 2093 * q) * .12 * exp(-q * 4)) * exp(-q * 1.3), 1.); S9.own("thud", .3, func(q, n): return (sin(TAU * 70 * q) + n * .3) * exp(-q * 18), .3); S9.own("ding", 1.1, func(q, _n): return (sin(TAU * 880 * q) * .35 + sin(TAU * 1320 * maxf(0, q - .22)) * .3 * float(q > .22)) * exp(-q * 3.4), 1.)
	S9.own("latch", .16, func(q, n): return (sin(TAU * 900 * q) * .25 + n * .5) * exp(-q * 60) + n * .4 * exp(-absf(q - .09) * 160), .5)          # wc.gd has the same, but only the big ship has that room
	S9.own("crawl", .34, func(q, n): return (n * .5 + sin(TAU * 130 * q) * .4) * exp(-q * 13) + sin(TAU * 310 * q) * .12 * exp(-q * 22), .22)
	for k in 1 if Gfx.lite else 4: var p: ReflectionProbe = Interior.probe_at(Vector3(0, 1.4, 0), Vector3(9, 3.2, 9)); p.blend_distance = 1.5; p.visible = false; add_child(p); inside.probes.append(p); pool.append({p = p, c = Vector3i(99, 0, 0)})
	for k in 2 if Gfx.lite else 4: var s := SpotLight3D.new(); s.spot_range = 7.; s.spot_angle = 34; s.light_color = Color(1, .09, .04); s.light_energy = 0.; s.shadow_enabled = false; s.light_cull_mask = Room.LAY; add_child(s); spots.append(s)
	for k in 3: steams.append(inside._puff(Vector3(0, -200, 0), Color(.75, .78, .8, .16), 26, 1.6, Vector3(0, -1, 0), 1.6, .5, false))
	crackle.bus = "Hum"; crackle.volume_db = -60.; crackle.stream = inside.main.sfx.loop("l_fire", func(q, n): return n * .16 * (.6 + .4 * sin(TAU * 3.5 * q)) + sin(TAU * 38 * q) * .10 + n * float(fposmod(q * 23.7 + sin(q * 61.) * 1.7, 1.) < .035) * .9, .4); add_child(crackle); RoomFire.warm()
	crew = Crew.new(self); add_child(crew); _deck(2)

# ------------------------------------------------------------------ reading and forgetting
func _new(s: String, T: Transform3D) -> Room:
	if rooms.has(s): return rooms[s]
	if not Room.exists(s): return null
	var r := Room.new(); r.origin = T; add_child(r); r.begin(inside, s); r.used = since; if R.has(s): r.dw = R[s].dw
	rooms[s] = r; return r
func _deck(k: int) -> Room:
	if k < 0 or k > 4: return null
	if passage[k] == null: passage[k] = _new(D.pre + str(k), Transform3D(Basis.IDENTITY, Vector3(0, D.y[k], 0)))
	var r: Room = passage[k]; if r and r.ready_ and bins[k].is_empty(): _bin(k, r)
	return r
func _bin(k: int, r: Room) -> void:                                    ## which cell every piece, floor and obstacle belongs to
	var B: Dictionary = bins[k]; for c in sees[k]: B[c] = {floors = [], blocks = [], n = r.P.get("c_%d_%d" % [c.x, c.y]), doors = []}
	for kind in ["floors", "blocks"]:
		for f in r.A[kind]:
			for x in range(floori((f[0] - .4 - D.x0) / D.cell), floori((f[1] + .4 - D.x0) / D.cell) + 1): for z in range(floori((f[2] - .4 - D.z0) / D.cell), floori((f[3] + .4 - D.z0) / D.cell) + 1):
				var c := Vector2i(x, z); if not B.has(c): B[c] = {floors = [], blocks = [], n = null, doors = []}
				B[c][kind].append(f)
	for d in r.A.doors:
		var n: Node3D = r.P.get(d.piece); if n == null: continue
		var q := {n = n, home = n.position, w = d.w, slug = d.slug, c = Vector2i(d.cell[0], d.cell[1]), back = d.back, way = Basis(Vector3.UP, deg_to_rad(TURN[d.side])) * Vector3.RIGHT}; B[q.c].doors.append(q); leaf["%d %s%s" % [k, d.slug, "_b" if d.back else ""]] = q
	r.visible = true
var shut := ""          # a lock whose pressure is not right yet: its door stays closed
func _forget() -> void:
	var L: Array = rooms.values().filter(func(r): return r.ready_ and not r.shown and r.slug != D.pre + "2" and not (Gfx.lean == false and r.by_cell)); if L.size() <= keep: return
	for r in L: if R.has(r.slug) and R[r.slug].deck == deck and inside.pos.distance_to(R[r.slug].D) < 17.: r.used = since          # behind the door we stand at: not seen yet, but wanted
	L.sort_custom(func(a, b): return a.used < b.used)
	for r in L.slice(0, L.size() - keep):
		if since - r.used < 8.: break
		rooms.erase(r.slug); for k in 5: if passage[k] == r: passage[k] = null; bins[k] = {}; for q in leaf.keys(): if q.begins_with("%d " % k): leaf.erase(q)
		r.drop()

# ------------------------------------------------------------------ where somebody is
func cell_at(p: Vector3) -> Vector2i: return Vector2i(floori((p.x - D.x0) / D.cell), floori((p.z - D.z0) / D.cell))
func where(p: Vector3) -> String:
	if p.y < -40: return "duct"
	for k in towers: var t: Dictionary = towers[k]; var q: Vector3 = t.I * p; if absf(q.x) < (2.6 if t.kind == "stairs" else 1.3) and q.z > -.08 and q.z < (5.7 if t.kind == "stairs" else 2.5): return k
	var d := clampi(roundi((10. - p.y) / 5.), 0, 4)
	if d == 2 and inside.wc and inside.wc.over(p): return "wc"
	for r in D.rooms:
		if r.deck != d or r.slug == "wc": continue
		var q: Vector3 = r.I * p; var b: Array = r.box; if q.z > -.10 and q.z < b[3] + .2 and q.x > b[0] - .2 and q.x < b[1] + .2: return r.slug
	if D.bridge: return "deck"
	if absf(p.y) < 3.5 and p.x > -.9 and absf(p.z) < 9.5: return "bridge"
	if Vector2(p.x + 54., p.z).length() < 14.8 and absf(p.z) < 13.9: return "reactor"
	return "deck"
func called(s: String) -> String:
	match s:
		"bridge": return "함교"
		"reactor": return "원자로실"
		"duct": return "점검 통로"
		"deck": return D.names[deck]
	if s.begins_with("stairs"): return "계단 · %d층" % (top() - deck)
	if s.begins_with("lift"): return "승강기 · %d층" % (top() - deck)
	return "%d층 · %s" % [top() - deck, R[s].name]

# ------------------------------------------------------------------ walking: every place answers in its own axes
func _zones(p: Vector3) -> void:
	zones.clear(); var d := deck
	if place == "duct": zones.append({I = DUCT.affine_inverse(), y = DUCT.origin.y, floors = [[-.45, .45, .05, DUCT_L - .05, 0, 0]], blocks = [], room = null}); return
	var r: Room = passage[d]; if r and r.ready_ and not place.begins_with("lift"):
		var c := cell_at(p); if bins[d].has(c): zones.append({I = Transform3D(Basis.IDENTITY, Vector3(0, -D.y[d], 0)), y = D.y[d], floors = bins[d][c].floors, blocks = bins[d][c].blocks, room = null})
	for s in rooms:
		var q: Room = rooms[s]; if not q.ready_ or q.by_cell or not R.has(s): continue
		if s == place or R[s].deck == d and q.open > .7 and p.distance_to(R[s].D) < 3.: zones.append({I = R[s].I, y = D.y[R[s].deck], floors = q.A.floors + ([[-q.dw / 2 + .02, q.dw / 2 - .02, -.8, .35, 0, 0]] if q.open > .7 else []), blocks = q.A.blocks, posts = q.A.posts, room = q})
	for k in towers:
		var t: Dictionary = towers[k]; var q: Room = rooms.get(_made(t)); var o: float = t.open[d]
		if not (k == place or o > .7 and (t.T * Vector3(0, D.y[d], 0)).distance_to(p) < 3.) or q == null or not q.ready_: continue
		var y: float = 0. if t.kind == "stairs" else lifts[k].y; var F: Array = q.A.floors.filter(func(f): return f[2] > -.3); if o > .7: F.append([-.58, .58, -.8, .35, D.y[d] - y, D.y[d] - y])
		zones.append({I = Transform3D(Basis.IDENTITY, Vector3(0, -y, 0)) * t.I, y = y, floors = F, blocks = q.A.blocks, room = null})
func ground(p: Vector3, y: float) -> Array:                            ## [nearest height, highest a foot can reach]
	var best := -999.; var step := -999.
	for z in zones:
		var q: Vector3 = z.I * p
		for f in z.floors:
			if q.x < f[0] or q.x > f[1] or q.z < f[2] or q.z > f[3]: continue
			var h: float = f[4]; if f[4] != f[5]: h = lerpf(f[4], f[5], (q.x - f[0]) / (f[1] - f[0]) if f.size() < 7 else (q.z - f[2]) / (f[3] - f[2]) if f[6] == "z" else (f[3] - q.z) / (f[3] - f[2]))
			h += z.y; if absf(h - y) < absf(best - y): best = h
			if absf(h - y) <= .45: step = maxf(step, h)
	return [best, step]
func stops(p: Vector3, y: float) -> bool:
	for z in zones:
		var q: Vector3 = z.I * p; var h: float = y - z.y
		for b in z.blocks: if q.x > b[0] - .28 and q.x < b[1] + .28 and q.z > b[2] - .28 and q.z < b[3] + .28 and (b.size() < 6 or h > b[4] and h < b[5]): return true
		for o in z.get("posts", []): if Vector2(q.x - o[0], q.z - o[1]).length() < o[2] + .28: return true
		if z.room and z.room.stops(q): return true
	return crew.stops(p, inside.pos)

# ------------------------------------------------------------------ hands
func _local() -> Array:
	var r: Dictionary = R[place]; return [r.I * inside.pos, r.I.basis * Vector3(cos(inside.yaw), 0, -sin(inside.yaw))]
func faults() -> Array: return inside.force.flt if inside.force.has("flt") else inside.main.st.me.get("flt", []) if not inside.main.st.is_empty() and not inside.away() else []
func fault_room(k: int) -> String: return D.fault.get(FAULT[k][0], "")
func fault_word(f: Array) -> String: return "%s %s: %s" % [inside.map.title(fault_room(int(f[0]))) if fault_room(int(f[0])) else "", FAULT[int(f[0])][1], "%d초 뒤 탄약 유폭" % maxi(0, ceili(40. - f[2])) if int(f[0]) == 3 else FAULT[int(f[0])][2]]
func _mend(dt: float) -> void:                                        ## the captain's hands: once begun it goes on as long as one stays there
	var F := faults().filter(func(f): return fault_room(int(f[0])) == place)
	if fixing >= 0:
		fix_t -= dt
		if not F.any(func(f): return int(f[0]) == fixing): fixing = -1; inside.main.sfx.play("ding", -10)
		elif inside.pos.distance_to(fix_p) > 1.4 or inside.seated: fixing = -1; inside.say("수리 중단. 다가가서 다시 E" if not Gfx.touch else "수리 중단. 다가가서 다시 누르기")
		elif fix_t <= 0.: fix_t = .2; inside.main.net.send("fix %d" % fixing)
		if fixing >= 0 and fmod(since, .9) < dt: inside.main.sfx.play("latch", -14, randf_range(.7, 1.3))
	_looks(dt); _hold(dt)
func parties() -> Array:                                              ## the repair parties: [state (0 free 1 on its way 2 at work 3 hurt), kind of fault, seconds]. A server that knows none yet: one party, at what its crew sees to first
	if inside.main.st.is_empty() or inside.away(): return []
	if inside.force.has("crw"): return inside.force.crw
	if inside.main.st.me.has("crw"): return inside.main.st.me.crw
	var F := faults(); if F.is_empty(): return [[0, -1, 0.]]
	var f: Array = F[0]; for q in F: if int(q[0]) == 3: f = q
	return [[1, int(f[0]), 6. - f[2]]] if f[2] < 6. else [[2, int(f[0]), 0.]]
func row(k: int) -> Array:
	for f in faults(): if int(f[0]) == k: return f
	return []
func lame() -> float: return float(inside.force.get("lame", inside.main.st.me.get("lame", 0.))) if inside.main.st.size() and not inside.away() else 0.          ## seconds left to a crippled ship; 0: not crippled
func sealed(s: String) -> bool:                                       ## a door kept shut: by order, or because there is no air behind it
	if airless.get(s, -1.) > since: return true
	return faults().any(func(f): return fault_room(int(f[0])) == s and (int(f[4]) == 1 if f.size() > 4 else sealed_.get(int(f[0]), false)))
func burning(s: String) -> bool: return s != "" and fault_room(3) == s and row(3).size() > 0
func _looks(dt: float) -> void:                                       ## fire, dark, torn cables in every broken room that can be seen into
	var F := {}; for f in faults(): F[int(f[0])] = f
	for k in blaze.keys():
		if not is_instance_valid(blaze[k]): blaze.erase(k)
		elif not F.has(k):
			blaze[k].over = true; fading.append(blaze[k]); blaze.erase(k); sealed_.erase(k); if k == first: first = -1
			if venting.has(k): airless[fault_room(k)] = since + AIRLESS; venting.erase(k)
	for k in F:
		var s := fault_room(k); if blaze.has(k) or not rooms.has(s) or not rooms[s].ready_ or rooms[s].A.is_empty(): continue
		var n := RoomFire.new(); n.setup(rooms[s], k, R[s].box); blaze[k] = n
	var by: Vector3 = inside.pos; var moods := {}; var hot := 0.; var out: Dictionary = {}
	for k in blaze:
		var n: RoomFire = blaze[k]; var s := fault_room(k); var before = null
		if k == 3:
			if place == "deck" and R[s].deck == deck and rooms[s].open <= 0. and by.distance_to(R[s].D) < 16.: before = R[s].I * (R[s].D - OUT[R[s].side] * .55 + Vector3(0, 1.45, 0))
			out = {s = s, n = n, f = F[k]}; if s == place: hot = n.heat
		if venting.has(k) and since - venting[k] > .3: n.leak(R[s].box)
		n.update(dt, F[k][2], F[k][1], before); moods[s] = Vector2(minf(moods.get(s, Vector2(1, 0)).x, n.white()), maxf(moods.get(s, Vector2(1, 0)).y, n.red())); if RoomFire.LOOK[k].has("off"): moods[s + " off"] = true
	for n in fading.duplicate():
		if not is_instance_valid(n): fading.erase(n); continue
		if n.gone > 110.: fading.erase(n); n.queue_free(); continue
		n.update(dt, 0., 0.); var s: String = n.room.slug; if not moods.has(s): moods[s] = Vector2(n.white(), n.red())
	for s in moods: if moods[s] is Vector2: rooms[s].mood(moods[s].x, moods[s].y * (.55 + .45 * sin(inside.t * 5.2)), 0. if moods.has(s + " off") else 1.)
	_threshold(dt, out)
	crackle.volume_db = lerpf(crackle.volume_db, linear_to_db(maxf(.001, hot * .5 + (.12 if out.size() and out.s != place and by.distance_to(R[out.s].D) < 6. else 0.))), 1 - exp(-dt * 4))
	if crackle.volume_db > -50. and not crackle.playing: crackle.play()
	elif crackle.volume_db < -55. and crackle.playing: crackle.stop()
	for s in airless.keys(): if airless[s] < since: airless.erase(s); if R[s].deck == deck and by.distance_to(R[s].D) < 8.: inside.main.sfx.play("air", -12)
func _threshold(dt: float, o: Dictionary) -> void:                    ## the door of a burning room from outside: its window glows; when it stands open smoke comes out along the ceiling of the passage
	var s: String = o.get("s", ""); var cold := ""; for q in airless: cold = q
	for q in [s, cold]:
		if q == "" or not leaf.has("%d %s" % [R[q].deck, q]) or pane.get("q") == q and is_instance_valid(pane.get("n")): continue
		if is_instance_valid(pane.get("n")): pane.n.queue_free()
		var l: Dictionary = leaf["%d %s" % [R[q].deck, q]]; var b: AABB = l.n.mesh.get_aabb(); var d: Vector3 = -OUT[R[q].side]; var n := MeshInstance3D.new(); var m := QuadMesh.new(); m.size = Vector2(.30, .44); n.mesh = m; n.material_override = RoomFire.mat("door"); n.layers = Room.LAY; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.basis = Basis.looking_at(-d); n.position = b.get_center() * Vector3(1, 0, 1) + Vector3(0, D.y[R[q].deck] + 1.42 - l.home.y, 0) + d * (absf(b.size.dot(d)) * .5 + .012); l.n.add_child(n); pane = {n = n, q = q}; break
	if is_instance_valid(pane.get("n")): pane.n.material_override.set_shader_parameter("heat", o.n.heat if o.size() and o.s == pane.q else 0.); pane.n.material_override.set_shader_parameter("cold", 1. if airless.has(pane.q) else 0.); pane.n.visible = o.size() > 0 and o.s == pane.q or airless.has(pane.q)
	# smoke in the passage
	var want := 0.; if o.size() and R[s].deck == deck: want = o.n.heat * maxf(rooms[s].open, clampf(float(o.f[3]) if o.f.size() > 3 else 0., 0, 1) * (.35 if sealed(s) else .7))
	veil_k = move_toward(veil_k, want, dt * (.5 if want > veil_k else .12)); if veil_k <= .01 or (s == "" and veil == null):
		if veil: veil.visible = false
		return
	if veil == null: veil_m = RoomFire.mat("smoke"); veil = RoomFire.box(Vector3(-7, .02, -7), Vector3(7, 2.66, 7), veil_m, self); veil_m.set_shader_parameter("low", .35)
	if s: var at: Vector3 = R[s].D - OUT[R[s].side] * .9; veil.position = at + Vector3(0, 1.34, 0); veil_m.set_shader_parameter("from", Vector4(0, .9, 0, 3.6)); veil.set_meta("k", R[s].deck)
	veil.visible = veil.get_meta("k", deck) == deck and place != s; veil_m.set_shader_parameter("thick", 1.5 * veil_k); veil_m.set_shader_parameter("glow", .10 * veil_k * rooms[s].open if s and rooms.has(s) else 0.)
func _hold(dt: float) -> void:                                        ## the extinguisher in the captain's own hands
	var on := fixing == 3
	if can == null:
		if not on or not Crew.load_(): return
		can = Node3D.new(); inside.cam.add_child(can); var n := MeshInstance3D.new(); n.mesh = Crew.bottle(); n.material_override = Crew.shader_m; n.layers = Room.LAY; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.scale = Vector3.ONE * 1.35; n.rotation = Vector3(.12, PI + .28, .10); can.add_child(n); n.set_instance_shader_parameter("suit", Color("b3160f")); n.set_instance_shader_parameter("trim", Color("d9d4c4")); can.set_meta("n", n)
		jet = inside._puff(Vector3.ZERO, Color(.93, .95, .97, .30), 34 if Gfx.lean else 80, .85, Vector3(-.12, .02, -1), 7.5, .30, false); jet.reparent(can, false); jet.layers = Room.LAY; jet.position = Vector3(-.10, .16, -.42); jet.process_material.spread = 6.; jet.process_material.initial_velocity_min = 5.; jet.process_material.damping_min = 3.; jet.process_material.damping_max = 5.; can.position = Vector3(.34, -.95, -.55)
	can.position = can.position.lerp(Vector3(.30, -.40, -.62) if on else Vector3(.34, -1.05, -.55), 1 - exp(-dt * 9)); can.visible = can.position.y > -1.; var go := on and can.position.y < -.35 and can.position.y > -.5; if jet.emitting != go: jet.emitting = go; if go: inside.main.sfx.play("hiss", -8, 1.3)
	if go: can.position += Vector3(sin(since * 43.), sin(since * 57.), 0) * .0016; if fmod(since, 1.1) < dt: inside.main.sfx.play("hiss", -10, 1.25)
	if can.visible: can.get_meta("n").set_instance_shader_parameter("lit", Vector4(.10, .24, .06, .10) * (rooms[place].power if rooms.has(place) else 1.))

# ------------------------------------------------------------------ orders at a breakdown: this first, the door, the air
func trouble() -> int:                                                ## the fault one stands at: in its room, or before its door
	if inside.away() or black > 0.: return -1
	for f in faults(): var s := fault_room(int(f[0])); if s != "" and (s == place or place == "deck" and R[s].deck == deck and inside.pos.distance_to(R[s].D) < 2.4): return int(f[0])
	return -1
func orders() -> Array:                                               ## [[name, words], ...], in the order of the keys 1, 2, 3
	var k := trouble(); if k < 0 or inside.seated: return []
	var s := fault_room(k); var L := []; if first != k: L.append(["first", ORDERS.first])
	if k == 3 and not venting.has(k): L.append(["open", ORDERS.open] if sealed(s) else ["door", ORDERS.door]); if place != s: L.append(["vent", "한 번 더 눌러 공기 빼기" if vent_ask == k and vent_t > since else ORDERS.vent])
	return L
func order(i: int) -> bool:
	var L := orders(); var k := trouble(); if i < 0 or i >= L.size(): return false
	var s := fault_room(k); var net: Node = inside.main.net
	match L[i][0]:
		"first": first = k; net.send("first %d" % k); inside.say("%s부터 고칩니다" % R[s].name); inside.main.sfx.play("beep", -10)
		"door", "open": var shut_: bool = L[i][0] == "door"; sealed_[k] = shut_; net.send("door %d %d" % [k, int(shut_)]); inside.say("문을 닫았습니다. 불이 번지지 않습니다" if shut_ else "문을 엽니다. 연기 조심"); inside.main.sfx.play("latch", -7, .8)
		"vent":
			var in_: int = crew.within(s)
			if vent_ask != k or vent_t < since: vent_ask = k; vent_t = since + 12.; crew.clear[s] = since + 14.; inside.main.sfx.play("klaxon", -12); inside.say("안에 %d명. 대피시키는 중" % in_ if in_ else "안에 아무도 없음. 한 번 더 누르면 공기를 뺍니다")
			elif in_: vent_t = since + 12.; crew.clear[s] = since + 14.; inside.say("아직 안에 %d명 있습니다" % in_)
			elif rooms.has(s) and rooms[s].open > .05: inside.say("문이 닫혀야 합니다. 물러서세요"); vent_t = since + 12.
			else: vent_ask = -1; venting[k] = since; sealed_[k] = true; crew.clear[s] = since + 40.; net.send("vent %d" % k); inside.main.sfx.play("air", -3, .8); inside.say("공기를 뺍니다. 30초 동안 들어갈 수 없습니다")
	return true
func at_hand() -> Array:
	if black > 0 or then.is_valid(): return []
	for f in faults(): if fault_room(int(f[0])) == place: return ["fix", int(f[0]), FAULT[int(f[0])][3] + (" %d%%" % ((1. - f[1]) * 100) if fixing == int(f[0]) else "")]
	if inside.hulk: var d: Array = inside.visit.at_hand(); if d.size(): return d
	for s in airless: if place == "deck" and R[s].deck == deck and inside.pos.distance_to(R[s].D) < 2.: return ["wait", 0, "%s: 공기 채우는 중 %d초" % [R[s].name, ceili(airless[s] - since)]]
	if place == "deck" and trouble() == 3 and sealed(fault_room(3)) and not venting.has(3): return ["unseal", 3, "문 열기. 안에 불"]
	if place == "duct": var k: float = inside.pos.z; return ["leave", 0, "기어 나가기"] if k < .9 or k > DUCT_L - .9 else []
	if lifts.has(place): return [] if lifts[place].go else ["lift", 0, "한 층 위로   1~5 층 고르기" if not Gfx.touch else "한 층 위로"]
	if not rooms.has(place) or place == "wc" or not rooms[place].ready_ or not R.has(place): return []
	var r: Room = rooms[place]; var l := _local(); var h: Array = r.A.get("hatch", []) if ways.has(place) else []
	if h.size() and Room.exists("duct"): var d: Vector3 = Vector3(h[0], 0, h[2]) - l[0]; d.y = 0; if d.length() < 1.3 and l[1].dot(d.normalized()) > .5: return ["crawl", 0, "점검구로 들어가기: " + R[ways[place]].name]
	h = r.at_hand(l[0], l[1]); return inside.visit.at_hand() if h.is_empty() and inside.port else h
func use() -> bool:
	var h := at_hand(); if h.is_empty(): return false
	match h[0]:
		"loot", "home", "ashore": inside.visit.use(h)
		"wait": inside.main.sfx.play("latch", -14, .6)
		"unseal": order(orders().find_custom(func(q): return q[0] == "open"))
		"fix": fixing = h[1]; fix_p = inside.pos; fix_t = 0.; inside.say(FAULT[fixing][3] + ": 자리를 지키세요")
		"lift": ride(4 if lifts[place].at == 0 else lifts[place].at - 1)
		"crawl": var from := place; _through(func(): duct = {from = from, to = ways[from]}; _new("duct", DUCT); inside.pos = DUCT.origin + Vector3(0, 0, .6); inside.yaw = -PI / 2; inside.pitch = 0.)
		"leave": var s: String = duct.from if inside.pos.z < DUCT_L / 2 else duct.to; _new(s, R[s].T); _through(func(): _emerge(s))
		_: rooms[place].use(h)
	return true
func _emerge(s: String) -> void:
	var r: Room = rooms[s]; r.poll(true); var h: Array = r.A.get("hatch", [0, .5, 1.5, 0, 0, 1]); var n := Vector3(h[3], 0, h[4 + 1]).normalized(); var p := Vector3(h[0], 0, h[2]) + n * .75; deck = R[s].deck; place = s
	inside.pos = R[s].T * p; var g: Vector3 = R[s].T.basis * n; inside.yaw = atan2(-g.z, g.x); inside.vel = Vector3.ZERO
func _through(f: Callable) -> void: then = f; inside.main.sfx.play("latch", -8, .7)
func ride(to: int) -> void:
	if not lifts.has(place): return
	var l: Dictionary = lifts[place]; if l.go or to == l.at or to < 0 or to > 4: return
	if inside.white < .05: inside.say("정전. 승강기 정지"); return
	l.goal = to; l.go = true; l.v = 0.; _deck(to); inside.main.sfx.play("latch", -12, 1.3)

# ------------------------------------------------------------------ every frame
func hurt_at(m: Dictionary, all: float) -> float:                       ## how badly this very place is damaged
	if faults().any(func(f): return fault_room(int(f[0])) == place): all = maxf(all, .62 if not burning(place) else .30 + .3 * (blaze[3].heat if blaze.has(3) else 0.)); return all
	if inside.away() or inside.force.has("hurt") or place in ["bridge", "deck", "wc", "duct"] or not R.has(place): return all
	var tot := 0.; var n := 0
	for k in HURT: if place in HURT[k]: for i in m.mods.size(): if inside.main.net.design.mods[i].type == k: tot += m.mods[i][0]; n += 1
	return clampf(maxf(all * .6, (1. - tot / n) * 1.1), 0, 1) if n else all * .8
func update(dt: float, m: Dictionary) -> void:
	since += dt; _mend(dt); said_t -= dt; var p: Vector3 = inside.pos; var was := place; place = where(p); if place != "duct" and not (lifts.has(place) and lifts[place].go): deck = clampi(roundi((10. - p.y) / 5.), 0, 4)
	if was != place or said == "": var n := called(place); if n != said: said = n; said_t = 3.2
	cell = cell_at(p); if sees[deck].has(cell): pass
	else:                                                               # a doorway beyond the last cell: the nearest one
		var best := 1e9; var c0 := cell
		for c: Vector2i in sees[deck]: var q := Vector2(p.x - D.x0 - (c.x + .5) * D.cell, p.z - D.z0 - (c.y + .5) * D.cell).length(); if q < best: best = q; c0 = c
		cell = c0
	if then.is_valid():
		black = move_toward(black, 1., dt * 4.); if black >= 1.: then.call(); then = Callable(); place = where(inside.pos)
	else: black = move_toward(black, 0., dt * 3.)
	# what will be wanted soon
	var seated: bool = inside.seated; _deck(deck); for k in towers: var t: Dictionary = towers[k]; if t.T.origin.distance_to(Vector3(p.x, 0, p.z)) < 17.: _new(_made(t), Transform3D.IDENTITY)
	if place.begins_with("stairs"): _deck(deck - 1 if fposmod(p.y, 5.) < 2.6 and p.y > D.y[deck] + .2 else deck + 1 if p.y < D.y[deck] - .2 else deck)
	pick_t -= dt; var near := false
	if pick_t <= 0.:
		pick_t = .25; near = true
		for r in D.rooms: if r.deck == deck and r.slug != "wc" and not rooms.has(r.slug) and Room.exists(r.slug) and p.distance_to(r.D) < 15.: _new(r.slug, r.T); break
		_forget()
	for r in rooms.values(): if r.state in [1, 3]: r.poll(); if r.state != 1: break          # one a frame, so that it does not stutter
	# doors; in a narrow passage they do not open to everybody who walks by
	var near_ := 1.3 if D.bridge else 1.75
	for s in rooms:
		var r: Room = rooms[s]; if r.by_cell or not R.has(s) or not r.ready_: continue
		var w: bool = R[s].deck == deck and p.distance_to(R[s].D) < near_ and not seated and place != "duct" and s != shut and (not sealed(s) or place == s or p.distance_to(R[s].D) < .75) or R[s].deck == deck and crew.at_door(s); if w != r.want: r.want = w; bang("door", R[s].D + Vector3(0, 1.2, 0), -5. if w else -9., 1.25 if r.dw < 1.2 else 1.)
		r.open = move_toward(r.open, float(w), dt * 2.4); _leaf("%d %s" % [R[s].deck, s], r.open)
	for k in towers:
		var t: Dictionary = towers[k]; var q: Room = rooms.get(_made(t))
		for d in 5:
			var w: bool = d == deck and q != null and q.ready_ and passage[d] != null and passage[d].ready_ and p.distance_to(t.T * Vector3(0, D.y[d], 0)) < near_ and not seated
			if t.kind == "lift" and w:
				var l: Dictionary = lifts[k]
				if l.go: w = false
				elif l.at != d:
					w = false; if inside.white > .05 and t.open[l.at] <= 0.: l.goal = d; l.go = true; l.v = 0.; inside.say("승강기 호출")
			if t.kind == "lift" and p.y == lifts[k].y and place == k and not lifts[k].go: w = passage[d] != null and passage[d].ready_
			if w != t.want[d]: t.want[d] = w; bang("door", towers[k].T.origin + Vector3(0, D.y[d] + 1.2, 0), -5. if w else -9., 1.15)
			if t.open[d] > 0. or w: t.open[d] = move_toward(t.open[d], float(w), dt * 2.4); _leaf("%d %s" % [d, k], t.open[d])
		if t.kind == "lift": _lift(k, dt)
	if inside.wc: _leaf("2 wc", inside.wc.way_a()); _leaf("2 wc_b", inside.wc.way_b())
	_see(p); _zones(p); _tend(dt, p, m, near); var gr: Room = rooms.get(place); glass.update(gr if gr and gr.ready_ else null); crew.update(dt)
func _leaf(k: String, o: float) -> void:
	if not leaf.has(k): return
	var q: Dictionary = leaf[k]; q.n.position = q.home + q.way * smoothstep(0, 1, o) * (q.w + .02)
func _lift(k: String, dt: float) -> void:
	var l: Dictionary = lifts[k]; if not l.go: return
	var t: Dictionary = towers[k]; if t.open[l.at] > 0. or (place == k and (passage[l.goal] == null or not passage[l.goal].ready_)): return
	var y1: float = D.y[l.goal]; var left: float = y1 - l.y; l.v = move_toward(l.v, minf(3.2, sqrt(2. * 1.6 * absf(left)) + .05), dt * 1.8); var s := signf(left) * minf(absf(left), l.v * dt); l.y += s
	if place == k: inside.pos.y = l.y; inside.jolt = maxf(inside.jolt, .05 * l.v / 3.2)
	if absf(y1 - l.y) < .002: l.y = y1; l.at = l.goal; l.go = false; if place == k: inside.pos.y = y1; deck = l.at; inside.main.sfx.play("ding", -12)
func sees_out() -> bool: return Interior.GLASS.any(func(s): return s == place or rooms.has(s) and rooms[s].ready_ and rooms[s].shown)
func door_cells() -> Array:                                            ## from which places the passages can be seen just now: [deck, cell]
	match place:
		"deck": return [[deck, cell]]
		"duct": return []
		"bridge": return [[2, FWD]] if inside.doors[0].open > 0 else []
		"reactor": return ([[2, Vector2i(14, 5)]] if inside.doors[1].open > 0 else []) + ([[2, AFT]] if inside.doors.size() > 2 and inside.doors[2].open > 0 else [])
		"wc": return ([[2, Vector2i(18, 5)]] if inside.wc.way_a() > 0 else []) + ([[2, Vector2i(17, 7)]] if inside.wc.way_b() > 0 else [])
	if towers.has(place):
		var t: Dictionary = towers[place]; var L := []; for d in 5: if t.open[d] > 0.: L.append([d, t.c])
		return L
	return [[R[place].deck, R[place].c]] if rooms.has(place) and rooms[place].open > 0 else []
func _see(p: Vector3) -> void:
	var all: bool = inside.in_t < -1.          # tests: everything, to compare with
	lit.clear(); for q in door_cells(): for c in sees[q[0]].get(q[1], []): lit[Vector3i(c.x, c.y, q[0])] = true
	for k in 5:
		if passage[k] == null or not passage[k].ready_: continue
		var B: Dictionary = bins[k]
		for c in B:
			var v := lit.has(Vector3i(c.x, c.y, k)) or all and k == deck; if B[c].n: B[c].n.visible = v
			for d in B[c].doors: d.n.visible = v or (d.slug == place or towers.has(place) and d.slug == place) and k == deck
	for s in rooms:
		var r: Room = rooms[s]; if not r.ready_: continue
		if r.by_cell: r.shown = lit.keys().any(func(q): return D.pre + str(q.z) == s)
		elif R.has(s): r.shown = s == place or r.open > 0 and lit.has(Vector3i(R[s].c.x, R[s].c.y, R[s].deck))
		else: r.shown = s == "duct" and place == "duct"
		r.visible = r.shown or r.by_cell or all and R.has(s) and R[s].deck == deck
		if r.shown: r.used = since
	for k in towers:                                                   # one tower and one cabin for both shafts: whichever is in sight
		var t: Dictionary = towers[k]; var s := _made(t); var r: Room = rooms.get(s); if r == null or not r.ready_: continue
		var v: bool = k == place; for d in 5: v = v or t.open[d] > 0. and lit.has(Vector3i(t.c.x, t.c.y, d))
		if not v or r.shown and place != k: continue
		r.shown = true; r.visible = true; r.used = since; var T: Transform3D = t.T; if s == "lift": T.origin.y = lifts[k].y
		if not r.transform.is_equal_approx(T): r.origin = T; r.transform = T; for n in r.mats: r._lamps(r.mats[n], r._near(r.origin.affine_inverse() * p, 24)); r.lamps_at = r.origin.affine_inverse() * p; r.mats[n].set_shader_parameter("base", T.origin.y)
		if s == "lift": r.open = t.open[lifts[k].at] if not lifts[k].go else maxf(0., t.open[lifts[k].at])
		else:
			for d in 5: var n: Node3D = r.P.get("Slide%d" % d); if n: n.position = Vector3(smoothstep(0, 1, t.open[d]) * 1.22, D.y[d], -.10)
func _tend(dt: float, p: Vector3, m: Dictionary, near: bool) -> void:
	var loud := 0.
	for r in rooms.values(): if r.ready_ and r.shown and not r.by_cell: r.update(dt, r.origin.affine_inverse() * p, m, clampf(inside.white * 1.3, 0, 1)); loud = maxf(loud, r.loud if r.slug == place else r.loud * .3)
	if loud > .02:
		rush.volume_db = -14 + linear_to_db(loud); if not rush.playing: rush.play()
	elif rush.playing: rush.stop()
	var k: String = NOISE[place][0] if NOISE.has(place) else "elec" if lifts.has(place) and lifts[place].go else ""; var v: float = (NOISE[place][1] if NOISE.has(place) else -14.) + linear_to_db(clampf(inside.white, .001, 1.)); if k != noise_k: noise_k = k; if k: noise.stream = loops[k]; noise.play(); noise.volume_db = -50.
	noise.pitch_scale = NOISE[place][2] if NOISE.has(place) else .8 if k else 1.; noise.volume_db = lerpf(noise.volume_db, v if k else -60., 1 - exp(-dt * 3)); if noise.playing and noise.volume_db < -55 and not k: noise.stop()
	_next(p, dt)
	if near: _pools(p)
	var turning: bool = (inside.alarm or inside.white < .05 or rooms.has(place) and rooms[place].power < .3) and m.alive; for s in spots: s.visible = turning and s.position.y > -100; if s.visible: var a: float = inside.t * 4.4 + s.position.x; s.light_energy = 7. if inside.alarm else 2.; s.basis = Basis.looking_at(Vector3(cos(a), -.62, sin(a)))
	_wreck(p, inside.hurt)
## what one hears from the rooms round about: the three nearest that hum, each from its own door
var hear: Array = []; var bangs: Array = []; var hear_t := 0.
func _next(p: Vector3, dt: float) -> void:
	if hear.is_empty(): for k in 3: hear.append({p = Sfx.box(self), s = ""})
	hear_t -= dt
	if hear_t <= 0.:
		hear_t = .4; var L := []
		for s in NOISE: if s != place and R.has(s) and R[s].deck == deck and p.distance_to(R[s].D) < 13.: L.append([p.distance_to(R[s].D), s])
		L.sort(); var want := L.slice(0, 3).map(func(q): return q[1])
		for h in hear: if h.s and not want.has(h.s) and h.p.volume_db < -50.: h.s = ""; h.p.stop()
		for s in want: if not hear.any(func(h): return h.s == s): for h in hear: if h.s == "": h.s = s; h.p.stream = loops[NOISE[s][0]]; h.p.pitch_scale = NOISE[s][2]; h.p.position = R[s].D + Vector3(0, 1.4, 0) + OUT[R[s].side] * .8; h.p.volume_db = -50.; h.p.play(randf() * 3.); break
	for h in hear: if h.s: var on_: bool = h.s != place and R[h.s].deck == deck and p.distance_to(R[h.s].D) < 14.; var wide: float = (tw(h.s) if on_ else 0.); h.p.volume_db = lerpf(h.p.volume_db, NOISE[h.s][1] + 13. - 9. * (1. - wide) + linear_to_db(clampf(inside.white, .001, 1.)) if on_ else -60., 1 - exp(-dt * 5))
func tw(s: String) -> float: return clampf(rooms[s].open, 0., 1.) if rooms.has(s) and rooms[s].ready_ else 0.          ## how far its door stands open
## one short sound from a place in the rooms
func bang(k: String, at_: Vector3, db := 0., pitch := 1.) -> void:
	var s: AudioStream = inside.main.sfx.one(k); if s == null: return
	if bangs.is_empty(): for q in 5: bangs.append(Sfx.box(self, 0., 40.))
	for b in bangs: if not b.playing: b.stream = s; b.position = at_; b.volume_db = db + Sfx.LOUD.get(k, 0.) + 5.; b.pitch_scale = pitch; b.play(); return
func _pools(p: Vector3) -> void:                                       ## a few lights, mirrors and leaks that go where they are needed
	var L := []; var S := []
	if passage[deck] and passage[deck].ready_: for b in passage[deck].A.beacons: if lit.has(Vector3i(cell_at(Interior.v3(b)).x, cell_at(Interior.v3(b)).y, deck)): L.append(Vector3(b[0], b[1] + D.y[deck], b[2]))
	if rooms.has(place) and rooms[place].ready_ and R.has(place):
		for b in rooms[place].A.beacons: L.append(R[place].T * Interior.v3(b))
		for q in rooms[place].A.vents: S.append(R[place].T * Interior.v3(q))
	elif passage[deck] and passage[deck].ready_: S = passage[deck].A.vents.map(func(q): return Vector3(q[0], q[1] + D.y[deck], q[2]))
	var by := func(a, b): return a.distance_squared_to(p) < b.distance_squared_to(p)
	L.sort_custom(by); S.sort_custom(by)
	for i in spots.size(): spots[i].position = L[i] - Vector3(0, .1, 0) if i < L.size() else Vector3(0, -200, 0)
	for i in steams.size(): steams[i].position = S[i] if i < S.size() and S[i].distance_to(p) < 14 else Vector3(0, -200, 0); var h: bool = (inside.hot_was or inside.hurt > .45 + i * .15) and steams[i].position.y > -100; if steams[i].emitting != h: steams[i].emitting = h
	# mirrors of the passages: at the nearest cells in sight
	if inside.white < .3 or place in ["bridge", "reactor"] and lit.is_empty(): return
	var C := lit.keys(); C.sort_custom(func(a, b): return _mid(a).distance_squared_to(p) < _mid(b).distance_squared_to(p)); C = C.slice(0, pool.size())
	for c in C:
		if pool.any(func(q): return q.c == c): continue
		for q in pool: if not q.c in C: q.c = c; q.p.visible = true; q.p.position = _mid(c) + Vector3(0, 1.4, 0); q.p.update_mode = ReflectionProbe.UPDATE_ONCE; break
		break
func _mid(c: Vector3i) -> Vector3: return Vector3(D.x0 + (c.x + .5) * D.cell, D.y[c.z], D.z0 + (c.y + .5) * D.cell)

# ------------------------------------------------------------------ damage in the passages: always the same in the same place, more with every hit
func _wreck(p: Vector3, h: float) -> void:
	for c in mess.keys(): if not lit.has(c) or h < .08: mess[c].queue_free(); mess.erase(c)
	if h < .1: return
	for c in lit:
		if mess.has(c) or _mid(c).distance_to(p) > 26.: continue
		var n := Node3D.new(); n.position = _mid(c); add_child(n); mess[c] = n; var g := RandomNumberGenerator.new(); g.seed = hash(c); var W: Node = inside.wreck
		for i in 3 if Gfx.lite else 6:
			var th := g.randf_range(.12, 1.05); var rope := g.randf() < .55; var q := MeshInstance3D.new(); var at := Vector3(g.randf_range(-.95, .95), 0, g.randf_range(-.95, .95)); W.rng.seed = g.randi(); q.mesh = W._rope(g.randf_range(.35, .9)) if rope else W._plate(g.randf_range(.18, .5), g.randf_range(.18, .5)); q.material_override = inside.pmat; q.layers = Room.LAY; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			q.position = at + Vector3(0, 2.72 if rope else .06, 0); q.rotation = Vector3(0 if rope else g.randf_range(-.2, .2), g.randf() * TAU, 0 if rope else g.randf_range(-.2, .2)); q.set_meta("th", th); n.add_child(q)
		if g.randf() < .16: var f: Array = W.fire(Vector3(g.randf_range(-.8, .8), 0, g.randf_range(-.8, .8)), n); n.set_meta("fire", f); n.set_meta("th", g.randf_range(.5, .95))
	for c in mess:
		var n: Node3D = mess[c]; for q in n.get_children(): if q.has_meta("th"): q.visible = h > q.get_meta("th")
		if n.has_meta("fire"):
			var f: Array = n.get_meta("fire"); var on: bool = h > n.get_meta("th"); if f[0].emitting != on: f[0].emitting = on; f[1].emitting = on
			f[2].light_energy = (1.5 + .5 * sin(inside.t * 13 + n.position.x) + .4 * sin(inside.t * 29.7)) if on else 0.; f[2].visible = on
