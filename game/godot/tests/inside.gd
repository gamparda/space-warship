extends Node
## Walks the ship from the command chair to the far side of the core with real key presses, and photographs every room in every state.   -- --inside OUTDIR PORT [titan|cruiser]
var main: Node3D; var dir := ""; var port := 8191; var small := false; var step := 0; var t := 0.; var ok := true; var way: Array = []; var held := {}; var ft: Array = []; var shots: Array = []; var worst := 0.; var stuck := 0.; var last := Vector3.ZERO; var said := {}; var fired := 0; var slow: Array[float] = []
func check(c: bool, s: String) -> void: ok = ok and c; print("INSIDE %s %s" % ["ok  " if c else "FAIL", s])
func key(k: int, down: bool) -> void:
	if held.get(k, false) == down: return
	held[k] = down; var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = down; Input.parse_input_event(e)
func tap(k: int) -> void: key(k, true); key(k, false)
func snap(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, n])
func go() -> void: step += 1; t = 0
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--inside"); dir = a[i + 1]; port = int(a[i + 2]); small = a.size() > i + 3 and a[i + 3] == "cruiser"; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	main.net.report.connect(func(k, _v): said[k] = said.get(k, 0) + 1); main.net.event.connect(func(e): if e.y == "fire" and int(e.f) == int(main.net.last().me.i): fired += 1)
	main.play.call_deferred("127.0.0.1", "시험", true, 1 if small else 4, port, 0 if small else 1, "spine" if small else "strike", [0, 0, 0, 0] if small else [])
func reach() -> void:                                     ## every deck must be reachable on foot, and nothing else
	var I: Interior = main.inside; var p0 := I.pos; var seen := {}; var todo: Array = [[Vector3(I.chair.x - 1.25, 0, 0)]]; todo = [Vector3(5.4, 0, 0)]; for d in I.doors: d.open = 1.
	while todo.size():
		var p: Vector3 = todo.pop_back(); var k := Vector2i(roundi(p.x / .2), roundi(p.z / .2)); if seen.has(k): continue
		seen[k] = p.y
		I.pos = p; I.decks.place = I.decks.where(p); I.decks.deck = 2; if absf(p.z) > 12. or p.x < -70.: continue
		I.decks._zones(p)
		for d in [Vector3(.2, 0, 0), Vector3(-.2, 0, 0), Vector3(0, 0, .2), Vector3(0, 0, -.2)]: if I.can(p + d): var q: Vector3 = p + d; q.y = I.ground(q); todo.append(q)
	for q in [["bridge pit", Vector2(13.9, 2.6), -1.], ["helm", Vector2(15.7, .4), -1.], ["port side", Vector2(5, 5.6), 0.], ["corridor", Vector2(-20, 0), 0.], ["catwalk far side", Vector2(-61.4, 1.6), 0.], ["behind the core", Vector2(-54, -7.6), 0.]]:
		var k := Vector2i(roundi(q[1].x / .2), roundi(q[1].y / .2)); check(seen.has(k) and absf(seen.get(k, 99) - q[2]) < .1, "on foot: %s" % q[0])
	for q in [["the core", Vector2(-54, 0)], ["outside the glass", Vector2(22, 0)], ["the plot table", Vector2(12.2, 0)], ["a console", Vector2(5, 7.8)]]: check(not seen.has(Vector2i(roundi(q[1].x / .2), roundi(q[1].y / .2))), "blocked: %s" % q[0])
	print("INSIDE      %d spots, eye on the hull at %s" % [seen.size(), I.eye_ship]); I.pos = p0
func walk_to(dt: float) -> bool:
	var I: Interior = main.inside; if way.is_empty(): key(KEY_W, false); key(KEY_SHIFT, false); return true
	var d: Vector3 = way[0] - I.pos; d.y = 0; if d.length() < .35: way.pop_front(); return false
	I.yaw = lerp_angle(I.yaw, atan2(-d.z, d.x), 1 - exp(-dt * 14)); I.pitch = lerpf(I.pitch, 0, .1); key(KEY_W, true); key(KEY_SHIFT, true); stuck = 0. if I.pos.distance_to(last) > dt * .5 else stuck + dt; last = I.pos
	if stuck > 2.: check(false, "stuck at %s on the way to %s   (W down: %s, seated: %s, way ahead free: %s, speed %.2f)" % [I.pos, way[0], Input.is_physical_key_pressed(KEY_W), I.seated, I.can(I.pos + (way[0] - I.pos).normalized() * .2), I.vel.length()]); way.clear()
	return false
func pose(p: Vector3, yaw: float, pitch: float) -> void: var I: Interior = main.inside; I.seated = false; I.seat_k = 0.; I.pos = p; I.yaw = yaw; I.pitch = pitch; I.vel = Vector3.ZERO
func _process(dt: float) -> void:
	t += dt; if main.st.is_empty(): return
	var I: Interior = main.inside; if I.on and t > .4 and step > 1: ft.append(dt); worst = maxf(worst, dt)
	match step:
		0: if t > 7: var u := Time.get_ticks_msec(); tap(KEY_TAB); Input.flush_buffered_events(); check(I.on, "Tab goes in (%d ms)" % (Time.get_ticks_msec() - u)); check(not main.hud.bar.visible, "buttons give way"); go()
		1: if t > 1.6: check(int(main.net.last().me.xo) == 1 and bool(main.net.last().me.radar) and bool(main.net.last().me.free), "the first officer has the ship: radar and guns on"); snap("i0_chair"); go()
		2:
			if t > .3 and t < .6: key(KEY_D, true)
			elif t > .9: check(main.helm.x > .5, "seated: D steers the ship"); key(KEY_D, false); tap(KEY_E); go()
		3: if t > .5: check(not I.seated, "E stands up"); reach(); key(KEY_D, true); go()
		4: if t > .3: check(main.helm == Vector2.ZERO, "standing: the ship is not steered"); key(KEY_D, false); way = [Vector3(1.6, 0, 1.2), Vector3(.6, 0, 0), Vector3(-6, 0, 0), Vector3(-20, 0, 0), Vector3(-37, 0, 0), Vector3(-42, 0, 0), Vector3(-46.2, 0, .6), Vector3(-46.2, 0, 2.6), Vector3(-47.75, 0, 5.2), Vector3(-49.4, 0, 6.7), Vector3(-54, 0, 7.8), Vector3(-60, 0, 5), Vector3(-61.8, 0, 1.9)]; go()
		5:
			if int(t) > int(t - dt) and int(t) % 5 == 0: print("INSIDE      at %s, %s, going to %s" % [I.pos, I.room(), way[0] if way.size() else "-"])
			if walk_to(dt): check(I.pos.distance_to(Vector3(-61.8, 0, 1.9)) < .6, "walked to the far side of the core in %.0f s" % t); go(); shots = _list()
		6:
			if shots.is_empty(): go(); return
			var s: Array = shots[0]
			if t < .05 or s.size() < 6: s.append(0); I.force = s[4]; pose(s[1], s[2], s[3]); return
			if s[0] == "i8_hit" and t > .9 and s.size() < 8: main.shake = 1.4; s.append(0); s.append(0); s.append(0)
			I.pic.visible = s[0] != "i13_outside"
			if t > .3: slow.append(dt)
			if t > 1.05: slow.sort(); print("INSIDE      %s: %.1f ms a frame" % [s[0], slow[slow.size() / 2] * 1000]); slow = []; var here: String = "bridge" if s[1].x > -.9 else "deck" if s[1].x > -39.2 else "reactor"; check(I.room() == here and (not I.decks.lit.is_empty() if here == "deck" else I.room_m[here].visible), "%s: stands in the %s and sees it" % [s[0], here]); snap(s[0]); shots.pop_front(); t = 0
		7: if t > .5: I.force = {}; pose(I.chair + Vector3(-1.3, 0, 0), 0, 0); tap(KEY_E); go()
		8: if t > .5: check(I.seated, "E sits down again"); tap(KEY_ESCAPE); go()
		9:
			if t > .8:
				check(not I.on and main.hud.bar.visible and not get_viewport().disable_3d and Input.mouse_mode == Input.MOUSE_MODE_VISIBLE, "Esc goes out, not to the menu"); ft.sort(); var s := 0.; for f in ft: s += f
				print("INSIDE      %.0f fps mean, %.0f fps in the slowest 1%%, worst frame %.0f ms" % [ft.size() / s, 1. / ft[int(ft.size() * .99)], worst * 1000]); check(ft.size() / s > 60, "fluent"); print("INSIDE      reports: ", said); check(said.size() >= 3 and fired > 0, "it fought by itself: %d shots of ours seen" % fired); check(int(main.net.last().me.xo) == 0, "outside again: the captain has the ship"); print("INSIDE DONE ", "PASSED" if ok else "FAILED"); main.net.quit_server(); get_tree().quit()
func _list() -> Array:
	var calm := {hot = 0, dark = 0., dgr = [], spool = 0., e = .9, heat = .3, hurt = 0.}; var dark := calm.merged({dark = 4., e = .02}, true); var hot := calm.merged({hot = 1, heat = .97}, true)
	if OS.get_cmdline_user_args().has("wreck"):                # only what damage looks like
		var L := []
		for h in [0., .3, .6, 1.]: for q in [["bridge", Vector3(1.4, 0, -1.8), .12, .06], ["back", Vector3(12.6, -1, 3.), 2.75, .16], ["corridor", Vector3(-4, 0, 0), PI, .05], ["core", Vector3(-46.2, 0, .9), PI - .6, .22]]: L.append(["w_%s_%d" % [q[0], h * 100], q[1], q[2], q[3], calm.merged({hurt = h}, true)])
		return L
	return [["i1_stand", Vector3(1.6, 0, -1.6), .13, -.10, calm], ["i2_pit", Vector3(10.4, -1, 3.4), -.35, .06, calm], ["i3_back", Vector3(14.2, -1, 2.9), 2.86, .12, calm], ["i4_corridor", Vector3(-4, 0, 0), PI, .0, calm], ["i5_gallery", Vector3(-17, 0, .8), 1.9, .0, calm], ["i6_core", Vector3(-46.2, 0, .9), PI - .03, .08, calm], ["i7_corehot", Vector3(-52, 0, 7.6), 2.0, -.25, hot], ["i8_hit", Vector3(2.2, 0, 3.4), -.35, -.02, calm.merged({dgr = [{k = 0, i = -1, t = 5., b = [1, 0, 0]}]}, true)], ["i9_dark", Vector3(1.6, 0, -1.6), .13, -.10, dark], ["i10_darkcore", Vector3(-46.2, 0, .9), PI - .03, .08, dark], ["i11_desk", Vector3(4.6, 0, 5.7), -1.45, -.35, calm], ["i13_outside", Vector3(12, 0, 0), .0, -.12, calm], ["i12_down", Vector3(-46.9, 0, -1.0), 2.75, -.75, calm]]
