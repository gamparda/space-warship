extends Node
## The five decks.   -- --decks OUTDIR PORT rooms|tour|speed|look [deck number or names...]
## rooms: to every room of a deck, in through its door with real keys and out again, with a photograph; tour: stairs, lifts, a crawl way, the ring round the reactor; speed: time per picture.
var main: Node3D; var dir := ""; var ok := true; var held := {}; var slow := []
const FORCE := {hot = 0, dark = 0., dgr = [], spool = 0., e = .9, heat = .3}
func check(c: bool, s: String) -> void: ok = ok and c; print("DECKS %s %s" % ["ok  " if c else "FAIL", s])
func key(k: int, down: bool) -> void:
	if held.get(k, false) == down: return
	held[k] = down; var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = down; Input.parse_input_event(e)
func tap(k: int) -> void: key(k, true); await wait(.05); key(k, false); await wait(.1)
func wait(s: float) -> void: await get_tree().create_timer(s).timeout
func snap(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, n])
func pose(p: Vector3, yaw: float, pitch := -.06) -> void: var I: Interior = main.inside; I.seated = false; I.seat_k = 0.; I.pos = p; I.yaw = yaw; I.pitch = pitch; I.vel = Vector3.ZERO
func until(f: Callable, s: float) -> bool:
	var u := Time.get_ticks_msec()
	while Time.get_ticks_msec() - u < s * 1000:
		if await f.call(): return true
		await get_tree().process_frame
	return false
func go(to: Vector3, s := 8., run := false) -> bool:                ## on foot, straight there
	var I: Interior = main.inside; var u := Time.get_ticks_msec(); key(KEY_SHIFT, run)
	while Time.get_ticks_msec() - u < s * 1000:
		var d := Vector2(to.x - I.pos.x, to.z - I.pos.z); if d.length() < .25: break
		I.yaw = lerp_angle(I.yaw, atan2(-d.y, d.x), .4); key(KEY_W, true); await get_tree().process_frame
	key(KEY_W, false); key(KEY_SHIFT, false); await wait(.12); return Vector2(to.x - I.pos.x, to.z - I.pos.z).length() < .6
func aim(d: Vector3) -> float: return atan2(-d.z, d.x)
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--decks"); dir = a[i + 1]; var what := a[i + 3]; var only: Array = Array(a.slice(i + 4)).filter(func(x): return not x.begins_with("--")); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	main.play.call_deferred("127.0.0.1", "시험", true, 0, int(a[i + 2]), int(OS.get_environment("SHIP")), "spine", [0, 0, 0, 0], "new")
	while main.st.is_empty(): await get_tree().process_frame
	await wait(1.5); if OS.get_environment("SHIP_PLAN") == "_st": main.inside.port = {hb = 0, n = "정박지"}
	var u := Time.get_ticks_msec(); main.inside.enter(); print("DECKS built in %d ms" % (Time.get_ticks_msec() - u)); main.inside.force = FORCE.duplicate(); var I: Interior = main.inside; var K: Decks = I.decks; check(await until(func(): return K.passage[2] and K.passage[2].ready_, 20.), "the passages stand"); await wait(1.); main.hud.visible = false
	await call(what, I, K, only); print("DECKS DONE ", "PASSED" if ok else "FAILED"); main.net.quit_server(); get_tree().quit(0 if ok else 1)
func rooms(I: Interior, K: Decks, only: Array) -> void:
	for r in K.D.rooms:
		var s: String = r.slug; if only.size() and not (str(r.deck) in only or s in only): continue
		if not Room.exists(s): check(false, s + " is not there"); continue
		K._deck(r.deck); if not await until(func(): return K.passage[r.deck] and K.passage[r.deck].ready_, 15.): check(false, "deck of " + s); continue
		var o: Vector3 = Decks.OUT[r.side]; var out: Vector3 = r.D - o * (1.2 if K.D.bridge else 1.95); pose(out, aim(o)); I.over.visible = false; var u := Time.get_ticks_msec(); var there: bool = await until(func(): return I.wc.way_a() > .9 if s == "wc" and I.wc else K.rooms.has(s) and K.rooms[s].open > .9, 4. if s == "wc" else .1)
		check(K.leaf.has("%d %s" % [r.deck, s]), s + " has a door in the passage")
		if s != "wc": there = await until(func(): return K.rooms.has(s) and K.rooms[s].ready_, 12.)
		var ms := Time.get_ticks_msec() - u; if not there: check(false, s + " does not load"); continue
		await wait(.35); await snap("o_" + s); var into: Vector3 = r.D + o * 1.15; var a: bool = await go(into, 5.); var b := I.room() == s; await wait(.5); await snap("i_" + s);
		if OS.has_environment("DBG"): var rr: Room = K.rooms.get(s); print("DBG ", rr.visible, " ", rr.is_visible_in_tree(), " ", rr.global_transform, " cam ", I.cam.global_position, " kids ", rr.get_child_count(), " first ", rr.get_child(0).get_aabb(), rr.get_child(0).global_position, " layers ", rr.get_child(0).layers, " mask ", I.cam.cull_mask)
		var c: bool = await go(out, 5.); var y: float = K.D.y[r.deck]; var e := I.room() == "deck" or I.room() == "bridge"
		check(a and b and c and e and absf(I.pos.y - y) < .3, "%s: read in %d ms, in %s %s, out %s %s" % [s, ms, a, b, c, I.room()])
func crew(I: Interior, K: Decks, only: Array) -> void:                 ## the people aboard: they walk, keep out of the furniture and of each other, run when the alarm sounds, and let one through
	var C: Crew = K.crew; pose(Vector3(-20, 0, 0), PI); check(await until(func(): return Crew.load_() and C.walkers.size() >= 2, 20.), "%d walk the passages" % C.walkers.size())
	var at := {}; for p in C.walkers: at[p] = p.position
	await wait(6.); var moved := 0; for p in at: if is_instance_valid(p) and p.position.distance_to(at[p]) > 1.5: moved += 1
	check(moved >= 2, "%d of them got on" % moved); var bad := 0; for p in C.walkers: for b in K.bins[K.deck].get(K.cell_at(p.position), {blocks = []}).blocks: if p.position.x > b[0] and p.position.x < b[1] and p.position.z > b[2] and p.position.z < b[3]: bad += 1
	check(bad == 0, "%d in the wall" % bad)
	if C.walkers.size(): var w = C.walkers[0]; I.pos = w.position + Vector3(2.6, 0, .9); I.yaw = aim(w.position - I.pos); I.pitch = -.2; await wait(.25); await snap("c_walk")
	for s in only if only.size() else ["bridge_ca" if I.plan == "_ca" else "medbay", "mess"]:
		if not K.R.has(s): continue
		var r: Dictionary = K.R[s]; K._deck(r.deck); await until(func(): return K.passage[r.deck] and K.passage[r.deck].ready_, 15.); var o: Vector3 = Decks.OUT[r.side]; pose(r.D + o * 1.3, aim(o)); if not await until(func(): return C.nets.has(s) and C.nets[s].want > 0 and C.nets[s].people.size() == C.nets[s].want, 15.): check(false, "nobody in " + s); continue
		var n = C.nets[s]; var seen := {}; var clash := 0; var wall := 0; var far := 0.; var was := {}
		for i in 30:
			await wait(.25)
			for p in n.people:
				seen[p.clip] = true; var q := Vector2(p.position.x, p.position.z); if p.job.has("seat") and p.path.is_empty(): continue
				if not n.ok(q): wall += 1
				if was.has(p): far += q.distance_to(was[p])
				was[p] = q; for e in n.people: if e != p and Vector2(e.position.x, e.position.z).distance_to(q) < .22: clash += 1
			if i == 16: I.force.dgr = [{k = 1}]
		check(wall == 0 and clash < 6, "%s: %d people, %d jobs, %d in the furniture, %d in each other, %.0f m walked, %s" % [s, n.people.size(), n.jobs.size(), wall, clash, far, " ".join(seen.keys())]); I.force = FORCE.duplicate()
		var from := Vector3.INF; var got := false
		for p in n.people: for y in 8: var P: Vector3 = n.T * p.position + Vector3(.2, 0, 0).rotated(Vector3.UP, y * TAU / 8); P.y = K.D.y[r.deck]; I.pos = P; if from == Vector3.INF and not K.stops(P, P.y): from = P
		if from == Vector3.INF: print("DECKS      nobody here with room beside them"); continue
		I.pos = from
		var most := 0.
		for y in 8:
			I.pos = from; I.vel = Vector3.ZERO; I.yaw = y * TAU / 8; key(KEY_W, true); await wait(.6); key(KEY_W, false); most = maxf(most, I.pos.distance_to(from)); if most > .7: got = true; break
		check(got, "one gets away from somebody in the way: %.2f m, from %s in the room" % [most, r.I * from])
func small(I: Interior, K: Decks, _o: Array) -> void:                  ## the destroyer: from the chair down to the reactor and back, on foot
	I.over.visible = true; check(I.plan == "_dd" and I.halls.is_empty(), "its own rooms"); I.seated = true; await wait(.6); await snap("s_chair"); check(K.place == "bridge_dd" and I.sun.visible and I.holo.visible and K.sees_out(), "on the bridge, the sun and the plot with us")
	I.seat(); await wait(.5); check(not I.seated and I.near_chair(), "up from the chair"); I.yaw = PI; await wait(.3); await snap("s_up"); check(await go(Vector3(.6, 0, 1.45)) and await go(Vector3(-.4, 0, 0)) and await go(Vector3(-2.9, 0, 0)), "out of the bridge"); check(K.place == "deck", K.place); await wait(1.); check(not I.seen("bridge") and not I.sun.visible and I.get_viewport().disable_3d, "behind its door nothing is drawn")
	await snap("s_pass")
	for q in [["stairs_fwd", -1], ["stairs_aft", 1]]:
		var t: Dictionary = K.towers[q[0]]; var d0: int = 2 if q[1] < 0 else 3; var y0: float = K.D.y[d0]; var at := func(x: float, z: float) -> Vector3: return t.T * Vector3(x, 0, z)
		check(await go(Vector3(at.call(0, 0).x, y0, 0), 12., true), "to " + q[0]); await go(at.call(0, -1.2)); check(await until(func(): return t.open[d0] > .9, 12.), "its door opens"); check(await go(at.call(0, .75), 5.), "on the landing"); check(I.room() == q[0], I.room()); await wait(.4); await snap("s_" + q[0])
		if q[1] < 0: check(await go(at.call(-.85, .75)) and await go(at.call(-.85, 5.05), 6.) and await go(at.call(.85, 5.05)) and await go(at.call(.85, .75), 6.), "down")
		else: check(await go(at.call(.85, .75)) and await go(at.call(.85, 5.05), 6.) and await go(at.call(-.85, 5.05)) and await go(at.call(-.85, .75), 6.), "up")
		var d1: int = d0 - q[1]; check(absf(I.pos.y - K.D.y[d1]) < .1, "at %.2f m" % I.pos.y); check(await until(func(): return t.open[d1] > .9, 12.), "the other door opens"); await go(at.call(0, .75)); check(await go(at.call(0, -1.5)), "out again"); check(I.room() == "deck" and K.deck == d1, "%s %d" % [K.called(I.room()), K.deck]); await snap("s_deck%d" % d1)
	check(await go(Vector3(-51.6, 0, 0), 5.) and await go(Vector3(-54., 0, 0), 5.), "into the reactor room"); check(I.room() == "reactor_dd", I.room()); await wait(.4); await snap("s_core"); check(I.core_l.visible, "the core shines"); var c: Vector3 = I.core
	for w in [Vector2(-3, 3), Vector2(3, 3), Vector2(3, -3), Vector2(-3, -3)]: check(await go(c + Vector3(-w.x, -c.y, w.y), 6.), "round the core")
	check(await go(Vector3(-54., 0, 0), 6.) and await go(Vector3(-51., 0, 0)), "out"); I.map.open(); await wait(.3); await snap("s_map"); I.map.choose("galley"); await wait(.6); check(I.map.way.size() > 1 and "1층" in I.map.word, I.map.says()); I.pitch = -.5; I.yaw = 0.; await wait(.2); await snap("s_way")
	pose(I.chair + Vector3(-1.2, 0, 0), 0.); await wait(.3); check(I.near_chair() and I.seat() and I.seated, "back in the chair"); I.force.dgr = [{k = 1}]; I.main.shake = 1.5; await wait(.6); I.force = FORCE.duplicate(); I.force.dark = 1.; await wait(1.); await snap("s_dark"); I.force = FORCE.duplicate(); I.force.hurt = .9; await wait(1.5); await snap("s_hurt")
	I.leave(); check(not I.on, "left"); I.enter(); await wait(.3); check(I.on and I.seated and K.place == "bridge_dd", "and in again")
	I.leave(); main.st.me.c = 1; main.net.designs[1] = main.net.design.duplicate(); main.net.designs[1].k = 1; main.inside.enter(); check(main.inside != I and main.inside.plan == "" and main.inside.halls.size() == 2, "the titan has the big rooms"); await wait(1.); check(main.inside.on and main.inside.room() == "bridge", main.inside.room())
	main.inside.leave(); main.inside.enter(); check(main.inside.plan == "_dd", "and the destroyer its own again"); await wait(1.); check(main.inside.room() == "bridge_dd" and main.inside.sun.visible, main.inside.room())
var ft: Array = []; var last_f := 0
func _process(_d: float) -> void: var u := Time.get_ticks_usec(); ft.append((u - (last_f if last_f else u)) / 1000.); last_f = u
func along(I: Interior, K: Decks, slug: String) -> bool:               ## follows the light on the floor to a room, by the stairs where it must
	await wait(.6); ft = []; I.map.way = []
	if K.R.has(K.place) and K.place != slug: await go(K.R[K.place].D - K.OUT[K.R[K.place].side] * 1.2, 5.)
	I.map.choose(slug); var u := Time.get_ticks_msec()
	while I.map.dest == slug and Time.get_ticks_msec() - u < 80000:
		await get_tree().process_frame; var W: Array = I.map.way; if W.size() < 2 and not K.towers.has(K.place): continue
		if K.towers.has(K.place):                                      # down or up, one landing after another
			var t: Dictionary = K.towers[K.place]; var P: Array = I.map.net.get_id_path(I.map.ids[K.place + str(K.deck)], I.map.ids[Vector3i(K.R[slug].c.x, K.R[slug].c.y, K.R[slug].deck)]); var name_ = I.map.ids.find_key(P[1]) if P.size() > 1 else null
			var at := func(x: float, z: float) -> Vector3: return t.T * Vector3(x, 0, z)
			if name_ is String: var s: float = -.85 if int(name_.right(1)) > K.deck else .85; await go(at.call(s, .75)); await go(at.call(s, 5.05), 6.); await go(at.call(-s, 5.05)); await go(at.call(-s, .75), 6.); await go(at.call(0, .75))
			else: await until(func(): return t.open[K.deck] > .9, 8.); await go(at.call(0, -1.7), 5.)
			continue
		while W.size() > 2 and Vector2(W[1].x - I.pos.x, W[1].z - I.pos.z).length() < .4: W = W.slice(1)
		var q: Vector3 = W[1]; if W.size() == 2: var d: Vector3 = K.OUT[K.R[slug].side]; if I.map.word == "": q += d * 1.3; if K.R[slug].D.distance_to(I.pos) < 2.2: await until(func(): return K.rooms.has(slug) and K.rooms[slug].ready_ and K.rooms[slug].open > .9, 10.)
		if W.size() == 2 and I.map.word != "": for k in K.towers: if K.towers[k].T.origin.distance_to(Vector3(q.x, 0, q.z)) < .3: await until(func(): return K.towers[k].open[K.deck] > .9, 8.); q = K.towers[k].T * Vector3(0, 0, .75) + Vector3(0, I.pos.y, 0); break
		if OS.has_environment("DBG"): print("DBG at %.1v -> %.1v, %s, %d points, %s" % [I.pos, q, K.place, W.size(), I.map.word])
		await go(q, 4., true)
	var there: bool = K.place == slug; print("DECKS   %s: %d s on foot" % [slug, (Time.get_ticks_msec() - u) / 1000]); ft.sort(); print("DECKS   frames %d, middle %.1f ms, slowest 1%% %.1f ms, over 25 ms: %d, longest %.0f ms" % [ft.size(), ft[ft.size() / 2], ft[int(ft.size() * .99)], ft.filter(func(x): return x > 25.).size(), ft[-1]]); return there
func mend(I: Interior, K: Decks, _o: Array) -> void:                   ## SHIP_FAULT=3: something is broken; there and repaired by hand
	I.over.visible = true; I.leave(); main.hud.visible = true
	var got: bool = await until(func(): return K.faults().size() > 0 or not main.st.me.alive, 5.); check(got and main.st.me.alive, "something breaks: %s" % [K.faults()]); if K.faults().is_empty(): return
	await wait(.3); await snap("m_hud"); I.enter(); await wait(.3); var f: Array = K.faults()[0].duplicate(); var s: String = K.fault_room(int(f[0])); I.seat(); await wait(.4); check(I.map.dest == s, "the light leads to " + s); I.map.open(); await wait(.2); await snap("m_map"); I.map.close()
	var r: Dictionary = K.R[s]; K._deck(r.deck); K._new(s, r.T); await until(func(): return K.rooms.has(s) and K.rooms[s].ready_, 12.); pose(r.T * Vector3(0, 0, .8), aim(K.OUT[r.side])); await wait(1.); await snap("m_room"); check(I.text().contains(K.FAULT[int(f[0])][3]), I.text())
	var at := func() -> float:
		for q in K.faults(): if int(q[0]) == int(f[0]): return q[1]
		return 0.
	var a: float = at.call(); tap(KEY_E); await wait(3.); var b: float = at.call(); await snap("m_work"); check(a - b > .35 or b == 0., "three seconds of work: %.2f to %.2f" % [a, b]); check(await until(func(): return at.call() == 0., 9.), "mended"); await wait(.4); check(K.fixing < 0 and K.blaze.is_empty(), "and nothing burns or sparks any more"); await snap("m_done")
func ship(I: Interior, K: Decks, only: Array) -> void:                ## a ship of the middle sizes: from the chair on foot to its great rooms and back, following the light
	var B: String = K.D.bridge; I.over.visible = true; check(I.plan != "" and I.halls.is_empty(), "its own rooms " + I.plan); I.seated = true; await wait(.8); await snap("s_chair"); check(K.place == B and I.sun.visible and I.holo.visible and K.sees_out(), "on the bridge, the sun and the plot with us")
	I.seat(); await wait(.5); check(not I.seated and I.near_chair(), "up from the chair"); I.yaw = PI; await wait(.3); await snap("s_up"); main.st.me.xo = 1; pose(K.R[B].T * Vector3(0, 0, .9), PI)
	for s in only if only.size() else {_cv = ["galley", "hangar", "medbay"], _ca = ["galley", "missiles", "reactor_ca"], _sn = ["galley", "gun_sn", "reactor_sn"], _dd = ["galley", "reactor_dd"]}[I.plan]:
		check(await along(I, K, s), "on foot to " + s + " " + K.place); await wait(.5); await snap("s_" + s); if s == K.D.reactor: check(I.core_l.visible, "the core shines")
		var o: Vector3 = K.OUT[K.R[s].side]; check(await go(K.R[s].D - o * 1.2, 6.), "out of it"); await wait(.8); check(not I.seen("bridge") and not I.sun.visible and I.get_viewport().disable_3d, "behind its door nothing is drawn")
	I.map.open(); await wait(.3); await snap("s_map"); I.map.close(); check(await along(I, K, B), "back to the bridge"); pose(I.chair + Vector3(-1.2, 0, 0), 0.); await wait(.3); check(I.near_chair() and I.seat() and I.seated, "back in the chair")
	I.force.dark = 1.; await wait(1.); await snap("s_dark"); I.force = FORCE.duplicate(); I.force.hurt = .9; await wait(1.5); await snap("s_hurt"); I.leave(); check(not I.on, "left"); I.enter(); await wait(.3); check(I.on and I.seated and K.place == B, "and in again")
func tour(I: Interior, K: Decks, _o: Array) -> void:
	I.over.visible = true
	pose(Vector3(3.2, 0, 0), PI); check(await go(Vector3(-4.5, 0, 0)), "bridge door"); check(I.room() == "deck" and not I.room_m.reactor.visible, "in the passage"); await wait(.9); check(not I.room_m.bridge.visible, "the bridge is not drawn behind its door")
	for q in [-12., -20., -30., -37.]: check(await go(Vector3(q, 0, 0), 9., true), "main way to %.0f" % q)
	check(await go(Vector3(-46.2, 0, 0), 9.), "into the reactor hall"); check(I.room() == "reactor", "reactor hall"); await wait(1.2)
	for k in range(1, 12): var a := k * PI / 12; var rr := 8.25 if absf(fposmod(a, PI) - deg_to_rad(40)) < .35 else 7.4; check(await go(Vector3(-54 + rr * cos(a), 0, rr * sin(a)), 6.), "round the core %d" % k)
	check(await go(Vector3(-61.8, 0, 0), 5.) and await go(Vector3(-73, 0, 0), 9.), "out by the aft door"); check(I.room() == "deck", "aft passage"); await snap("t_aft")
	# stairs all the way down and up again
	var t: Dictionary = K.towers.stairs_fwd; var at := func(x: float, z: float) -> Vector3: return t.T * Vector3(x, 0, z)
	pose(at.call(0, -1.9), aim(t.T.basis.z)); check(await until(func(): return t.open[2] > .9 or not await go(at.call(0, -1.2), .3), 12.), "stairs door"); await until(func(): return t.open[2] > .9, 10.); check(await go(at.call(0, .75), 5.), "on the landing"); check(I.room() == "stairs_fwd", "in the tower"); await wait(.6); await snap("t_stairs")
	for d in 2: await go(at.call(-.85, .75)); check(await go(at.call(-.85, 5.05), 6.), "down a flight"); check(await go(at.call(.85, 5.05)) and await go(at.call(.85, .75), 6.), "down another"); check(absf(I.pos.y + 5. * (d + 1)) < .1, "at %.2f m" % I.pos.y)
	check(await until(func(): return t.open[4] > .9, 12.), "lowest door opens"); await go(at.call(0, .75)); check(await go(at.call(0, -1.6)), "out on the lowest deck"); check(I.room() == "deck" and K.deck == 4, "%s" % I.room()); await snap("t_low")
	# a lift up to the top
	var l: Dictionary = K.towers.lift_aft; var al := func(z: float) -> Vector3: return l.T * Vector3(0, K.D.y[4], z)
	pose(al.call(-1.4), aim(l.T.basis.z)); check(await until(func(): return l.open[4] > .9, 25.), "the lift comes when wanted"); check(await go(al.call(1.4)), "in the lift"); check(I.room() == "lift_aft", I.room()); await wait(.5); I.yaw = aim(-l.T.basis.z); await wait(.2); await snap("t_lift"); await tap(KEY_5); check(await until(func(): return not K.lifts.lift_aft.go and K.lifts.lift_aft.at == 0, 25.), "rides to the fifth"); check(absf(I.pos.y - 10.) < .05, "at %.2f m" % I.pos.y); check(await until(func(): return l.open[0] > .9, 15.), "opens there"); check(await go(l.T * Vector3(0, 10, -1.6)) and K.deck == 0, "out on the top deck"); await snap("t_top")
	# a crawl way
	for w in [["stores", "switchgear"], ["radar", "mess"]]:
		if not (Room.exists(w[0]) and Room.exists(w[1])): print("DECKS  -   crawl way %s not there yet" % w[0]); continue
		K._new(w[0], K.R[w[0]].T).poll(true); K._emerge(w[0]); await wait(.8); I.yaw += PI; await wait(.3); check(I.text().contains("점검구"), "at the grille: " + I.text()); await tap(KEY_E); check(await until(func(): return I.room() == "duct", 5.), "in the duct"); await wait(.6); await snap("t_duct"); check(await go(Vector3(0, 0, 8.6), 9.), "crawls through"); await tap(KEY_E); check(await until(func(): return I.room() == w[1], 9.), "comes out in %s: %s" % [w[1], I.room()]); await wait(.8); await snap("t_out_" + w[1])
	print("DECKS rooms in memory: ", K.rooms.keys())
func speed(I: Interior, K: Decks, only: Array) -> void:
	var L := [["bridge", Vector3(3.2, 0, 0), 0.], ["main way", Vector3(-4, 0, 0), PI], ["crossing", Vector3(-20, 0, 0), PI / 2]]; for s in only: if K.R.has(s): var r: Dictionary = K.R[s]; L.append([s, r.T * Vector3(0, 0, 1.2), aim(r.T.basis.z)])
	for v in L:
		if K.R.has(v[0]): K._new(v[0], K.R[v[0]].T).poll(true)
		pose(v[1], v[2]); await wait(1.2); RenderingServer.viewport_set_measure_render_time(I.vp.get_viewport_rid(), true); var u := Time.get_ticks_usec(); var n := 0; var g := 0.; var c := 0.; var w := 0; var last := u
		while Time.get_ticks_usec() - u < 3000000: pose(v[1], v[2]); await get_tree().process_frame; n += 1; g += RenderingServer.viewport_get_measured_render_time_gpu(I.vp.get_viewport_rid()); c += RenderingServer.viewport_get_measured_render_time_cpu(I.vp.get_viewport_rid()); var q := Time.get_ticks_usec(); w = maxi(w, q - last); last = q
		print("DECKS %-12s %.0f pictures/s, GPU %.2f ms, CPU %.2f ms, worst %.0f ms, %d draws, %dk triangles" % [v[0], n / 3., g / n, c / n, w / 1000., RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000])
	for s in only:                                                      # from the middle of the room, all round: how much is drawn
		if not K.R.has(s): continue
		var b: AABB; var tot := 0; for c in K.rooms[s].get_children(): if c is MeshInstance3D and c.mesh: var a: AABB = c.mesh.get_aabb(); a.position += c.position; b = a if b.size == Vector3.ZERO else b.merge(a)
		var mid: Vector3 = K.R[s].T * Vector3(b.get_center().x, 0, b.get_center().z); for k in 6: pose(mid, k * PI / 3); await wait(.25); tot += RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 6000
		print("DECKS %-12s all round: %dk triangles" % [s, tot])
	var U: Array = []; var D: Array = ["res://textures"]; var sum := 0          # which pictures are in memory, the largest first
	while D.size() and OS.has_environment("DBG"):
		var at: String = D.pop_back(); for q in DirAccess.get_directories_at(at): D.append(at + "/" + q)
		for f in DirAccess.get_files_at(at):
			var q := at + "/" + f.trim_suffix(".import"); if not f.ends_with(".import") or not ResourceLoader.has_cached(q): continue
			var tx = load(q); if tx is Texture2D: var b: int = Image.create_empty(16, 16, true, tx.get_image().get_format() if not tx.get_image().is_compressed() else Image.FORMAT_L8).get_data().size() * tx.get_width() * tx.get_height() / 256; U.append([b, q, tx.get_size(), tx.get_image().get_format()]); sum += b
	U.sort_custom(func(a, b): return a[0] > b[0]); if U.size(): print("DBG pictures from files %d MB" % (sum >> 20)); for u in U.slice(0, 34): print("DBG %4d MB %s %s format %d" % [u[0] >> 20, u[1].trim_prefix("res://textures/"), u[2], u[3]])
	print("DECKS graphics memory %d MB (pictures %d, meshes %d), size %s" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) >> 20, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) >> 20, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) >> 20, get_window().size])

func look(I: Interior, K: Decks, only: Array) -> void:           ## views given as x,y,z,yaw,pitch
	I.over.visible = false
	for k in only.size(): var v: PackedStringArray = only[k].split(","); var p := Vector3(float(v[0]), float(v[1]), float(v[2])); K._deck(clampi(roundi((10. - p.y) / 5.), 0, 4)); pose(p, float(v[3]), float(v[4])); await wait(2.5); pose(p, float(v[3]), float(v[4])); await wait(.3); await snap("v%d" % k)

func holes(I: Interior, K: Decks, only: Array) -> void:          ## the space outside painted pink: from no place on foot may it be seen.   holes [decks and rooms; "way" for the passages alone]
	I.over.visible = false; main.hud.visible = false; I.env.background_mode = Environment.BG_COLOR; I.env.background_color = Color(1, 0, 1); I.env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; I.env.glow_enabled = false; get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	var total := 0; var spots := 0
	for d in 5:
		var P: Array = []
		if only.is_empty() or str(d) in only:
			if Room.exists("deck%d" % d): for c in K.sees[d]: P.append(["way%d_%d_%d" % [d, c.x, c.y], Vector3(K.D.x0 + (c.x + .5) * K.D.cell, K.D.y[d], K.D.z0 + (c.y + .5) * K.D.cell), ""])
		if not "way" in only:
			for r in K.D.rooms:
				if r.deck != d or r.slug == "wc" or not Room.exists(r.slug) or only.size() and not (str(d) in only or r.slug in only): continue
				K._new(r.slug, r.T).poll(true); var F: Array = K.rooms[r.slug].A.floors; P.append([r.slug + "_door", r.T * Vector3(0, 0, .7), r.slug])
				for f in F: if f[1] - f[0] > 1.4 and f[3] - f[2] > 1.4: for u in [.25, .75]: for v in [.25, .75]: P.append(["%s_%d%d" % [r.slug, u * 100, v * 100], r.T * Vector3(lerpf(f[0], f[1], u), f[4], lerpf(f[2], f[3], v)), r.slug])
		if P.is_empty(): continue
		K._deck(d); await until(func(): return K.passage[d] and K.passage[d].ready_, 15.)
		for q in P:
			if q[2] != "": K._new(q[2], K.R[q[2]].T).poll(true)
			pose(q[1], 0.); I.pos = q[1]; for z in 3: await get_tree().process_frame
			if q[2] != "" and (K.stops(q[1], q[1].y) or I.room() != q[2]): continue
			spots += 1; var worst := 0; var pic: Image = null; var how := ""
			for pt in [0., .75, -.6]: for k in 6:
				pose(q[1], k * PI / 3, pt); I.env.background_mode = Environment.BG_COLOR; await get_tree().process_frame; await get_tree().process_frame; await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); im.resize(320, 180, Image.INTERPOLATE_NEAREST); im.convert(Image.FORMAT_RGB8); var b := im.get_data(); var n := 0
				for z in range(0, b.size(), 3): if b[z] > 200 and b[z + 1] < 60 and b[z + 2] > 200: n += 1
				if n > worst: worst = n; how = "yaw %.2f pitch %.2f" % [k * PI / 3, pt]; pic = get_viewport().get_texture().get_image()
			if worst > 500: total += 1          # below that it is hairlines between panels, black in the game
			if worst > 2: print("DECKS hole %s at %s, %s: %d points" % [q[0], q[1], how, worst]); pic.save_png("%s/hole_%s.png" % [dir, q[0]])
	check(total == 0, "%d of %d spots see the outside" % [total, spots])

func pics(I: Interior, K: Decks, only: Array) -> void:          ## two photographs of every room named: from the door, and back from the far end
	I.over.visible = false; main.hud.visible = false
	for r in K.D.rooms:
		var s: String = r.slug; if s == "wc" or not Room.exists(s) or only.size() and not (str(r.deck) in only or s in only): continue
		K._deck(r.deck); await until(func(): return K.passage[r.deck] == null or K.passage[r.deck].ready_, 15.); K._new(s, r.T).poll(true); var A: Dictionary = K.rooms[s].A; var c := Vector3.ZERO; var far := 0.
		for f in A.floors: for u in [.12, .5, .88]: for v in [.12, .5, .88]:
			var p: Vector3 = r.T * Vector3(lerpf(f[0], f[1], u), f[4], lerpf(f[2], f[3], v)); var q: Vector3 = r.I * p; var e := Vector2(q.x, q.z - 1.).length() + absf(q.x) * .3
			if e > far: pose(p, 0.); I.pos = p; K.place = s; K._zones(p); if not K.stops(p, p.y): far = e; c = p
		for k in 2: var p: Vector3 = r.T * Vector3(0, 0, .9) if k == 0 else c; var to: Vector3 = (c if k == 0 else r.T * Vector3(0, 0, 1.)) - p; pose(p, aim(to), -.06); I.pos = p; K.place = s; await wait(1.1); pose(p, aim(to), -.06); await wait(.15); await snap("p_%s_%d" % [s, k])
		for q in K.rooms[s].mirrors.slice(0, 1):
			var m: Vector3 = q.n * q.d + q.r * (q.at[0] + q.at[1]) / 2; var p: Vector3 = m + q.n * .8 + q.r * .2; p.y = K.D.y[r.deck]; pose(p, aim(-q.n - q.r * .2)); I.pos = p; K.place = s; await wait(1.1); pose(p, aim(-q.n - q.r * .2)); await wait(.15); await snap("m_" + s); print("DECKS mirrors of %s: %d, first %s, at %s facing %s" % [s, K.rooms[s].mirrors.size(), q.at, m, q.n])
		print("DECKS picture ", s)

func which(I: Interior, K: Decks, only: Array) -> void:         ## what is it that is drawn at this point of the picture?   which x,y,z,yaw,pitch px py
	I.over.visible = false; var v: PackedStringArray = only[0].split(","); var p := Vector3(float(v[0]), float(v[1]), float(v[2])); K._deck(clampi(roundi((10. - p.y) / 5.), 0, 4)); var at := Vector2i(int(only[1]), int(only[2])); pose(p, float(v[3]), float(v[4])); await wait(2.5)
	var see := func() -> Color: pose(p, float(v[3]), float(v[4])); await get_tree().process_frame; await RenderingServer.frame_post_draw; return get_viewport().get_texture().get_image().get_pixelv(at)
	var c0: Color = await see.call(); print("DECKS there: ", c0)
	for n: GeometryInstance3D in I.vp.find_children("*", "GeometryInstance3D", true, false):
		if not n.is_visible_in_tree(): continue
		var l := n.layers; n.layers = 0; var c: Color = await see.call(); n.layers = l
		if absf(c.r - c0.r) + absf(c.g - c0.g) + absf(c.b - c0.b) > .1: print("DECKS drawn by ", n.get_path(), " ", n.global_position, " under it ", c)
func guide(I: Interior, K: Decks, only: Array) -> void:          ## the map, and following the strip of light to rooms on foot
	var M: DeckMap = I.map; await wait(1.); check(not M.on, "the map is shut"); pose(Vector3(-4, 0, 0), PI); await wait(.5)
	var e := InputEventKey.new(); e.keycode = KEY_M; e.physical_keycode = KEY_M; e.pressed = true; Input.parse_input_event(e); await wait(.4); check(M.on, "M opens it"); await snap("map2"); M.deck = 1; await wait(.2); await snap("map1")
	for h in M.hits: if h[1] == "mess": M.over_ = "mess"; M.choose("mess"); break
	await wait(.6); check(not M.on and M.dest == "mess" and M.way.size() > 2, "mess chosen: " + M.says()); pose(Vector3(-4, 0, 0), PI); I.over.visible = true; await wait(.8); await snap("guide0"); M.open(); await wait(.3); await snap("map_way"); M.close()
	for s in K.R: M.dest = s; M._find(); if M.way.size() < 2 or M.left <= 0.: check(false, "no way to " + s)
	if only.has("floors"):          # to another deck: stairs first, and once up there on to the door
		for q in [["mess", 1], ["armory", 2], ["hangar", -1]]:
			if not K.R.has(q[0]): continue
			var d: int = K.R[q[0]].deck; var up := Vector3i(K.towers.stairs_fwd.c.x, K.towers.stairs_fwd.c.y, d); var m: Vector3 = K._mid(up); pose(Vector3(m.x, K.D.y[d], m.z), 0.); await wait(2.5); M.dest = q[0]; M._find()
			check(K.deck == d and (M.word == "" or q[1] < 0) and (M.word != "" or M.way[M.way.size() - 1].distance_to(K.R[q[0]].D) < .1), "on deck %d the light ends at the door of %s: %s" % [5 - d, q[0], M.says()])
			var other := "bridge" if d != 2 else "mess"; M.dest = other; M._find(); check(M.word.contains("%d층까지" % (5 - M.floor_of(other))), "and leads off it again: " + M.says())
		M.dest = ""; return
	for s in only if only.size() else ["armory", "memorial", "comms"]:
		if K.R[s].deck != 2: continue
		pose(Vector3(-37 if K.R[s].D.x < -60 else -4, 0, 0), PI); await wait(1.); M.dest = s; var ok := true; var n := 0
		while ok and M.dest == s and n < 60:                     # like a walker: always on to the next corner that the light shows just now
			n += 1; M._find(); var L: Array = M.way; if L.size() < 2: ok = false; break
			while L.size() > 2 and Vector2(L[1].x - I.pos.x, L[1].z - I.pos.z).length() < .4: L = L.slice(1)
			var a: Vector3 = L[1]; if Vector2(a.x - I.pos.x, a.z - I.pos.z).length() < .4: a = L[2] if L.size() > 2 else K.R[s].D + Decks.OUT[K.R[s].side] * 1.2
			if L.size() == 2 and K.place == "deck" and absf(a.y - I.pos.y) < 1. and a.distance_to(K.R[s].D) < .1: a = K.R[s].D + Decks.OUT[K.R[s].side] * 1.2          # through the door
			elif L.size() == 2 and K.place == "reactor": a += (a - L[0]).normalized() * 1.6
			elif L.size() == 2 and K.place == "deck": a += (a - L[0]).normalized() * 3.
			if OS.has_environment("DBG"): print("DBG %s at %s to %s of %d, %s" % [K.place, I.pos, a, L.size(), M.says()])
			ok = await go(Vector3(a.x, I.pos.y, a.z), 9.); await wait(.05)
		await wait(.4); check(ok and I.room() == s and M.dest == "", "the light leads to %s (%s, %s)" % [s, I.room(), I.pos])

func eyes(I: Interior, K: Decks, only: Array) -> void:          ## from places inside a room, in its own measure:   eyes ROOM (its own views) or ROOM:x,y,z,X,Y,Z (from, to) ...
	I.over.visible = false; main.hud.visible = false
	for q: String in only:
		var s := q.get_slice(":", 0); var r: Dictionary = K.R[s]; K._deck(r.deck); K._new(s, r.T).poll(true); await until(func(): return K.passage[r.deck] == null or K.passage[r.deck].ready_, 15.); var L: Array = []; var n := 0
		if ":" in q:
			var f := q.get_slice(":", 1).split_floats(","); L = [[[f[0], f[1], f[2]], [f[3], f[4], f[5]]]]; n = 90 + only.find(q)
		else: L = K.rooms[s].A.views
		for v in L:
			var a: Vector3 = r.T * Vector3(v[0][0], v[0][1], v[0][2]); var d: Vector3 = r.T.basis * (Vector3(v[1][0], v[1][1], v[1][2]) - Vector3(v[0][0], v[0][1], v[0][2])); var foot := a - Vector3(0, I.EYE if "EYE" in I else 1.66, 0)
			for z in 2: pose(foot, aim(d), atan2(d.y, Vector2(d.x, d.z).length())); I.pos = foot; K.place = s; await wait(1. if z == 0 else .15)
			await snap("e_%s_%d" % [s, n]); n += 1
		print("DECKS eyes ", s)

func flick(I: Interior, K: Decks, only: Array) -> void:          ## two surfaces in one place: drawn twice with the near plane moved by a hair, only what fights for the same depth changes, and changes back in the third picture; what moves by itself does not.   flick [decks, rooms, "way"]
	I.over.visible = false; main.hud.visible = false; Crew.none = true; var bad := 0; var seen_ := 0; var P: Array = []; await wait(1.5)
	for d in 5:
		if (only.is_empty() or str(d) in only or "way" in only) and K.has_deck(d): for c in K.sees[d]: P.append(["way%d_%d_%d" % [d, c.x, c.y], Vector3(K.D.x0 + (c.x + .5) * K.D.cell, K.D.y[d], K.D.z0 + (c.y + .5) * K.D.cell), "", d])
		if not "way" in only:
			for r in K.D.rooms:
				if r.deck != d or r.slug == "wc" or not Room.exists(r.slug) or only.size() and not (str(d) in only or r.slug in only): continue
				var A := Interior.anchors(r.slug); P.append([r.slug + "_door", r.T * Vector3(0, 0, .8), r.slug, d]); var F: Array = A.floors.filter(func(f): return f[1] - f[0] > 1.4 and f[3] - f[2] > 1.4)
				for f in F: for u in [.15, .85]: for v in [.3, .88]: P.append(["%s_%d%d" % [r.slug, u * 100, v * 100], r.T * Vector3(lerpf(f[0], f[1], u), f[4], lerpf(f[2], f[3], v)), r.slug, d])
	for q in P:
		K._deck(q[3]); if not K.passage[q[3]] or not K.passage[q[3]].ready_: await until(func(): return K.passage[q[3]] and K.passage[q[3]].ready_, 15.)
		if q[2] != "": K._new(q[2], K.R[q[2]].T).poll(true)
		pose(q[1], 0.); I.pos = q[1]; for z in 3: await get_tree().process_frame
		if q[2] != "" and (K.stops(q[1], q[1].y) or I.room() != q[2]): continue
		if q[2] == "" and K.stops(q[1], q[1].y): continue
		Gfx.frozen = true; await wait(.7); pose(q[1], .2, -.55); I.pos = q[1]; seen_ += 1; Engine.time_scale = 0.; for z in 4: await get_tree().process_frame
		var near0 := I.cam.near; var worst := 0; var how := ""; var pic: Image
		for pt in [-.55, -.05, .5]: for k in 6:
			var im: Array = []; pose(q[1], k * PI / 3 + .2, pt); await get_tree().process_frame
			for z in 3: I.cam.near = near0 * (1.013 if z == 1 else 1.); pose(q[1], k * PI / 3 + .2, pt); await get_tree().process_frame; await RenderingServer.frame_post_draw; var g := I.vp.get_texture().get_image(); g.convert(Image.FORMAT_RGB8); im.append(g)
			var m: Dictionary = im[0].compute_image_metrics(im[1], false); if m.max < 28: continue
			var a: PackedByteArray = im[0].get_data(); var b: PackedByteArray = im[1].get_data(); var c: PackedByteArray = im[2].get_data(); var w: int = im[0].get_width(); var n := 0; var lo := Vector2i(9999, 9999); var hi := Vector2i.ZERO
			for z in range(1, a.size(), 3): if absi(a[z] - b[z]) > 24 and absi(a[z] - c[z]) < 9 and absi(b[z] - c[z]) > 24: n += 1; var x := (z / 3) % w; var y := (z / 3) / w; lo = Vector2i(mini(lo.x, x), mini(lo.y, y)); hi = Vector2i(maxi(hi.x, x), maxi(hi.y, y))
			if n > worst: worst = n; how = "yaw %.2f pitch %.2f, from %s to %s" % [k * PI / 3 + .2, pt, lo, hi]; pic = im[0]; for x in range(lo.x, hi.x + 1): for y in [lo.y, hi.y]: pic.set_pixel(x, y, Color.RED)
		I.cam.near = near0; Engine.time_scale = 1.
		if worst > 25: bad += 1; print("DECKS flick %s at %.2v, %s: %d points" % [q[0], q[1], how, worst]); pic.save_png("%s/flick_%s.png" % [dir, q[0]])
	check(bad == 0, "%d of %d places have something that flickers" % [bad, seen_])
