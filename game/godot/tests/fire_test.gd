extends SceneTree
## Fire, torn cables, repair parties, a crippled ship.   godot --path godot -s tests/fire_test.gd -- OUTDIR PORT [grow|door|crew|broken|vent|lame|hand|speed ...]          env SHIP: which ship
## The faults are given here (Interior.force), so that every age and state can be seen without waiting; `hand` asks a server with SHIP_FAULT=3.
var main: Node3D; var dir := ""; var ok := true; var I: Interior; var K: Decks; const BASE := {hot = 0, dark = 0., dgr = [], spool = 0., e = .9, heat = .3}
func check(c: bool, s: String) -> void: ok = ok and c; print("FIRE %s %s" % ["ok  " if c else "FAIL", s])
func wait(s: float) -> void: await create_timer(s).timeout
func snap(n: String) -> void: await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s.png" % [dir, n])
func key(k: int, down: bool) -> void: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = down; Input.parse_input_event(e)
func tap(k: int) -> void: key(k, true); await wait(.06); key(k, false); await wait(.12)
func until(f: Callable, s: float) -> bool:
	var u := Time.get_ticks_msec()
	while Time.get_ticks_msec() - u < s * 1000:
		if f.call(): return true
		await process_frame
	return false
func aim(d: Vector3) -> float: return atan2(-d.z, d.x)
func pose(p: Vector3, yaw: float, pitch := -.06) -> void: I.seated = false; I.seat_k = 0.; I.pos = p; I.yaw = yaw; I.pitch = pitch; I.vel = Vector3.ZERO
func there(s: String, from: Vector3, to: Vector3) -> void:            ## a view in the axes of a room
	var T: Transform3D = K.R[s].T; var a := T * from; var d := T.basis * (to - from); pose(Vector3(a.x, K.D.y[K.R[s].deck], a.z), aim(d), atan2(d.y, Vector2(d.x, d.z).length()))
func open(s: String) -> void:
	var r: Dictionary = K.R[s]; K._deck(r.deck); K._new(s, r.T); await until(func(): return K.rooms.has(s) and K.rooms[s].ready_ and K.passage[r.deck] and K.passage[r.deck].ready_, 20.)
func state(flt: Array, crw: Array = [], more := {}) -> void: I.force = BASE.merged({flt = flt, crw = crw}, true).merged(more, true)
func _initialize() -> void: _run.call_deferred()
func _run() -> void:
	var a := OS.get_cmdline_user_args(); dir = a[0]; main = load("res://main.tscn").instantiate(); root.add_child(main); await process_frame; await process_frame; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	main.play("127.0.0.1", "시험", true, 0, int(a[1]), int(OS.get_environment("SHIP")), "spine", [0, 0, 0, 0], "new"); if not await until(func(): return not main.st.is_empty(), 20.): print("FIRE no server"); quit(1); return
	await wait(1.5); I = main.inside; I.enter(); K = I.decks; state([]); await until(func(): return K.passage[2] and K.passage[2].ready_, 20.); await wait(1.); main.hud.visible = false
	for w in a.slice(2) if a.size() > 2 else ["grow", "door", "crew", "broken", "vent", "lame"]: print("FIRE -- ", w); await call(w)
	print("FIRE DONE ", "PASSED" if ok else "FAILED"); main.net.quit_server(); quit(0 if ok else 1)
func grow() -> void:
	var s := K.fault_room(3); await open(s); I.over.visible = false; var b: Array = K.R[s].box
	for q in [2., 15., 38.]: K.blaze.clear(); for n in K.rooms[s].get_children(): if n is RoomFire: n.queue_free()
	for q in [2., 15., 38.]:
		there(s, Vector3(0, 1.66, .8), Vector3(0, 1.5, b[3] * .6)); state([[3, 1., q, 0., 0]]); await wait(4.); await snap("g_%d" % q)
	var f: RoomFire = K.blaze[3]; check(f.heat > .9 and f.cells.size() > 3, "it grows: %.2f, %d places" % [f.heat, f.cells.size()]); var c: Vector2 = f.seat; there(s, Vector3(c.x * .4, 1.66, maxf(.9, c.y - 2.6)), Vector3(c.x, .9, c.y)); await wait(.6); await snap("g_near"); there(s, Vector3(b[1] * .8, 1.66, b[3] * .85), Vector3(0, 1.4, 1.)); await wait(.6); await snap("g_back")
	there(s, Vector3(0, 1.66, .8), Vector3(0, 1.5, b[3] * .6)); await wait(.3); state([]); await wait(1.); await snap("g_out1"); check(f.heat > .2, "still burning after one second: %.2f" % f.heat); await wait(1.3); check(f.heat <= 0., "out after two"); await snap("g_out2"); await wait(8.); await snap("g_soot")
func door() -> void:
	var s := K.fault_room(3); await open(s); I.over.visible = false; var r: Dictionary = K.R[s]; var o: Vector3 = Decks.OUT[r.side]; state([[3, 1., 30., 0., 1]]); pose(r.D - o * 1.2, aim(o), -.05); await wait(2.); check(K.rooms[s].open < .05, "kept shut"); check(is_instance_valid(K.pane.get("n")) and K.pane.n.visible, "the window in the door"); await snap("d_shut")
	I.over.visible = true; await wait(.2); check(I.text() == "E 문 열기. 안에 불", I.text()); await snap("d_words"); state([[3, 1., 30., .6, 0]]); I.over.visible = false; await wait(4.); check(K.rooms[s].open > .9, "opens"); await snap("d_open"); var side := o.cross(Vector3.UP); pose(r.D - o * 1.0 + side * 4.5, aim(-side)); await wait(.4); await snap("d_way")
func crew() -> void:
	var s := K.fault_room(3); await open(s); I.over.visible = false; var r: Dictionary = K.R[s]; var o: Vector3 = Decks.OUT[r.side]; var side := o.cross(Vector3.UP); var C: Crew = K.crew; await until(func(): return Crew.load_(), 20.); state([[3, 1., 4., 0., 0]], [[1, 3, 8.], [0, -1, 0.]]); pose(r.D - o * 1.0 - side * 3.4, aim(side)); I.pitch = -.12
	check(await until(func(): return C.squads.size() == 2 and C.squads[0].men.any(func(p): return p.visible and p.home == null and p.position.distance_to(r.D) < 4.), 14.), "a party comes running"); await snap("c_run"); state([[3, .9, 10., 0., 0]], [[2, 3, 0.], [0, -1, 0.]])
	check(await until(func(): return C.squads[0].men.size() > 0 and C.squads[0].men.all(func(p): return p.home != null), 14.), "goes in"); await wait(.3); there(s, Vector3(0, 1.66, .7), Vector3(0, 1.2, 5.)); check(await until(func(): return C.squads[0].men.all(func(p): return p.clip == "spray"), 12.), "%s" % [C.squads[0].men.map(func(p): return p.clip)]); await wait(1.); await snap("c_work")
	var p: Crew.Person = C.squads[0].men[0]; var f: RoomFire = K.blaze[3]; check(C.squads[0].men.all(func(q): return not f.in_fire(Vector2(q.position.x, q.position.z))), "not in the fire"); var side2 := Vector3(cos(p.yaw), 0, -sin(p.yaw)); there(s, p.position + side2 * 1.5 + Vector3(0, 1.5, 0) + Vector3(sin(p.yaw), 0, cos(p.yaw)) * .3, p.position + Vector3(0, .6, 0) + Vector3(sin(p.yaw), 0, cos(p.yaw)) * .5); await wait(.4); await snap("c_near"); check(await until(func(): return C.nets[s].people.all(func(q): return q.out), 8.), "everybody else is out")
	state([[3, .5, 20., 0., 0]], [[3, 3, 20.], [0, -1, 0.]]); there(s, Vector3(0, 1.66, .7), Vector3(0, 1.2, 5.)); check(await until(func(): return C.squads[0].men[0].clip == "hurt", 12.), "one is hurt"); await wait(.5); var q: Vector3 = C.squads[0].men[0].position; var d := Vector3(sin(C.squads[0].men[0].job.yaw), 0, cos(C.squads[0].men[0].job.yaw)); there(s, q + d * 1.7 + Vector3(0, 1.4, 0) + d.cross(Vector3.UP) * .5, q + Vector3(0, .4, 0)); await wait(.4); await snap("c_hurt"); state([])
func broken() -> void:
	I.over.visible = false; var done := {}
	for k in [0, 1, 2, 4, 5, 6, 7, 8]:
		var s := K.fault_room(k); if s == "" or done.has(s): continue
		done[s] = true; await open(s); state([[k, 1., 20., 0., 0]], [[2, k, 0.]]); there(s, Vector3(0, 1.66, .8), Vector3(0, 1.45, K.R[s].box[3] * .6)); await wait(3.); if K.blaze.has(k) and K.blaze[k].sparks.size(): K.blaze[k].next = 0.; await wait(.12)
		check(K.blaze.has(k) and K.blaze[k].heat > .9, "%s: %s" % [s, Decks.FAULT[k][1]]); await snap("b_%d_%s" % [k, s]); state([]); await wait(1.2); check(K.rooms[s].power > .98, "and right again")
func vent() -> void:
	var s := K.fault_room(3); await open(s); I.over.visible = true; K.crew.clear.clear(); var r: Dictionary = K.R[s]; var o: Vector3 = Decks.OUT[r.side]; state([[3, 1., 30., 0., 1]]); pose(r.D - o * 1.5, aim(o), -.05); await wait(1.); var L := K.orders(); check(L.size() == 3 and L[2][0] == "vent", "%s" % [L]); await tap(KEY_3); check(K.venting.is_empty() and K.vent_ask == 3, "the first press only asks: " + I.words); await snap("v_ask")
	check(await until(func(): return K.crew.within(s) == 0, 12.), "nobody is inside"); await wait(.2); await tap(KEY_3); check(K.venting.has(3), I.words); await wait(1.4); await snap("v_out"); I.over.visible = false; there(s, Vector3(0, 1.66, .8), Vector3(0, 1.4, 6.)); await wait(.8); await snap("v_in"); pose(r.D - o * 1.5, aim(o), -.05); await wait(.3); state([]); I.over.visible = true; await wait(1.5); check(K.sealed(s) and I.text().contains("공기 채우는 중"), I.text()); await snap("v_wait"); K.airless.clear()
func lame() -> void:
	I.over.visible = true; state([], [], {lame = 71., hurt = .5}); pose(I.chair + Vector3(-1.6, 0, .5), 0.); await wait(2.6); check(I.red > 1. and I.white < .2, "only the red lamps: %.2f, %.2f" % [I.white, I.red]); await snap("l_bridge"); var r: Dictionary = K.R[K.fault_room(3)]; await open(r.slug); pose(r.D - Decks.OUT[r.side] * 1. + Decks.OUT[r.side].cross(Vector3.UP) * 5., aim(-Decks.OUT[r.side].cross(Vector3.UP))); await wait(1.5); await snap("l_way"); state([]); await wait(1.5); check(I.white > .7, "and white again")
func hand() -> void:                                                  ## the captain and the extinguisher, with a server
	I.force = BASE.duplicate(); if not await until(func(): return K.faults().size() > 0, 5.): check(false, "no fault from the server: %s" % [main.st.me.get("flt", "none at all")]); return
	var s := K.fault_room(3); await open(s); var f: Vector2 = Vector2.ZERO; there(s, Vector3(0, 1.66, 1.), Vector3(0, 1.3, 5.)); await until(func(): return K.blaze.has(3), 5.); f = K.blaze[3].seat; there(s, Vector3(f.x * .5, 1.66, maxf(.9, f.y - 2.8)), Vector3(f.x, .8, f.y)); I.over.visible = true; await wait(1.); await tap(KEY_1); check(K.first == 3 and K.orders().all(func(q): return q[0] != "first"), "this first"); await tap(KEY_E); await wait(1.6); await snap("h_work"); check(K.fixing == 3 and K.jet.emitting, "the extinguisher blows"); check(await until(func(): return K.row(3).is_empty(), 10.), "out"); await wait(2.4); await snap("h_done"); check(K.fixing < 0 and not K.jet.emitting and K.fading.size() == 1, "put away")
func speed() -> void:                                                 ## the same view with and without the fire
	var s := K.fault_room(3); await open(s); I.over.visible = false; Crew.none = true; for n in K.crew.nets.values(): for p in n.people: p.visible = false
	var rid := I.vp.get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(rid, true); var b: Array = K.R[s].box; print("FIRE %s, %s, lean %s, inside %s" % [RenderingServer.get_video_adapter_name(), Gfx.level, Gfx.lean, I.vp.size]); var V := {far = [Vector3(0, 1.66, .8), Vector3(0, 1.5, b[3] * .6)]}; state([[3, 1., 40., 0., 0]]); there(s, V.far[0], V.far[1]); await until(func(): return K.blaze.has(3), 5.); var c: Vector2 = K.blaze[3].seat; V.near = [Vector3(c.x * .5, 1.66, maxf(.9, c.y - 1.5)), Vector3(c.x, 1., c.y)]
	for v in V:
		var M := {}
		for z in 3: for w in [["none", []], ["fire", [[3, 1., 40., 0., 0]]]]:
			state(w[1], [], {hurt = .6}); there(s, V[v][0], V[v][1]); await wait(.1); if w[1].is_empty(): for n in K.fading: n.gone = 200.
			await wait(3.2); var g := 0.; var cp := 0.; var n := 0; var u := Time.get_ticks_msec()
			while Time.get_ticks_msec() - u < 1500: there(s, V[v][0], V[v][1]); await process_frame; g += RenderingServer.viewport_get_measured_render_time_gpu(rid); cp += RenderingServer.viewport_get_measured_render_time_cpu(rid); n += 1
			M[w[0]] = M.get(w[0], []) + [[g / n, cp / n, n / 1.5]]
		for w in M: print("FIRE %s %s: %s" % [v, w, M[w].map(func(q): return "GPU %.2f CPU %.2f ms, %.0f/s" % q)])
