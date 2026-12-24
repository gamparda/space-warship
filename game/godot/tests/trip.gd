extends Node
## Travels by itself through the real screens and keys.  godot --path game/godot -- --trip OUTDIR PORT moon|jump|dock [titan]
var main: Node; var out := ""; var port := 8200; var what := ""; var big := false; var bad := 0; var fr: Array[float] = []; var total := 0.; var seen := {}
func check(ok: bool, s: String) -> void: print("TRIP ", "ok   " if ok else "FAIL ", s); bad += 0 if ok else 1
func _ready() -> void: var a := OS.get_cmdline_user_args(); var i := a.find("--trip"); out = a[i + 1]; port = int(a[i + 2]); what = a[i + 3]; big = "titan" in a; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); main.net.note.connect(func(k, _v): seen[k] = true); main.net.ask.connect(func(_a, _b = null, _c = null): seen["asked"] = true); run.call_deferred()
func _process(dt: float) -> void:
	total += dt; fr.append(dt)
	if dt > .025: print("HITCH %.0f ms at %.2f s, mode %d, maps %s" % [dt * 1000, total, md(), main.space._maps.keys() if main.space._maps is Dictionary else ""])
	if total > 260: check(false, "timeout, seen %s nav %s" % [seen.keys(), main.st.get("nav", {})]); fin()
func fin() -> void: print("TRIP DONE %s %s" % [what, "PASSED" if bad == 0 else "FAILED"]); main.net.quit_server(); get_tree().quit(bad)
func snap(n: String) -> void:
	if DisplayServer.get_name() == "headless": return
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s_%s.png" % [out, what, n])
func fps(n: String) -> void:
	var s := fr.duplicate(); fr.clear(); s.sort(); var sum := 0.; for x in s: sum += x
	print("FPS %s avg %.0f, slowest 1%% %.0f, worst %.1f ms, vram %d MB" % [n, s.size() / sum, 1. / s[int(s.size() * .99)], s[-1] * 1000, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) >> 20])
func wait(t: float) -> void: await get_tree().create_timer(t).timeout
func until(f: Callable, t: float) -> bool:
	var e := total + t; while total < e and not f.call(): await get_tree().process_frame
	return f.call()
func press(k: int) -> void:
	for d in [true, false]:
		var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = d; Input.parse_input_event(e); await get_tree().process_frame
func nav() -> Dictionary: return main.st.get("nav", {})
func md() -> int: return int(nav().get("md", -1))
func find(n: String) -> Array:
	var s: Dictionary = main.hud.nav.sys()
	for k in [["p", s.bodies], ["n", s.sites]]: for i in k[1].size(): if k[1][i].name == n: return [k[0], i]
	return ["", -1]
func seen_dir(d: Array) -> float: var v := nav(); var p := Space.here(int(v.sy), d[0], d[1]); return rad_to_deg(Space.off(p, v.at).angle_to(main.st.me.rot * Vector3.RIGHT))
func trip(n: String, t: float) -> void:
	var U: NavUI = main.hud.nav; await press(KEY_L); check(U.mode == "sys", "L opens the map"); U._pick(find(n)); await wait(.3); await snap("map_" + n); fr.clear(); U._go(true); check(await until(func(): return md() == 1, 2.), "charging for " + n)
	check(await until(func(): return md() == 2, 16.), "under way"); await wait(4.); await until(func(): return seen_dir(find(n)) < .5, 40.); check(seen_dir(find(n)) < .5, "the bow points at %s: %.2f°" % [n, seen_dir(find(n))]); await snap("cruise_" + n); fps("cruise")
	check(await until(func(): return md() == 0, t), "arrived at %s after %.0f s" % [n, total]); await wait(1.5); await snap("there_" + n); fps("arrival")
func run() -> void:
	if what == "tour":                       # every system once, drawn
		main.set_process(false); main.hud.visible = false; for x in main.title: if is_instance_valid(x): x.visible = false
		var dull := 0; var worst := 0.; var sum := 0.; var n := Space.systems.size()
		for i in n:
			var q: Dictionary = Space.systems[i]; var c: Dictionary = q.bodies[i % q.bodies.size()] if q.bodies.size() else q.stars[0]; var t0 := Time.get_ticks_usec(); var sd: Vector3 = Space.off(q.stars[0].p, c.p).normalized() if c != q.stars[0] else Vector3.RIGHT; var sv: Vector3 = Net.s(sd.rotated(Vector3.UP, .8)); var here := [c.p[0] + sv.x * c.r * 3.2, c.p[1] + sv.y * c.r * 3.2, c.p[2] + sv.z * c.r * 3.2]; main.cam.position = Vector3.ZERO; main.cam.look_at(Space.off(c.p, here).normalized(), Vector3.UP); main.space.update(.016, i, here); var u := (Time.get_ticks_usec() - t0) / 1000.; sum += u; if i: worst = maxf(worst, u)
			await RenderingServer.frame_post_draw; if i % 73 == 5: await snap("%d" % i)
			var im := get_viewport().get_texture().get_image(); im.resize(32, 18, Image.INTERPOLATE_BILINEAR); var lum := 0.; for k in 64: lum += im.get_pixel(12 + k % 8, 5 + k / 8).get_luminance() / 64.
			if lum < .02: dull += 1; print("DARK %d %s %s kind %s %.3f" % [i, q.name, c.get("name", ""), c.get("kind", "star"), lum])
		print("TRIP ok   %d systems drawn, %.2f ms each, worst %.1f ms, %d dark" % [n, sum / n, worst, dull]); fin(); return
	await wait(.6); await snap("menu"); fps("title")
	if what == "multi":                      # the button itself, on the real server
		for b in main.hud.menu.find_children("*", "Button", true, false): if b.text == "함께 여행": b.pressed.emit()
		check(await until(func(): return main.started and nav().size() > 0, 15.), "in the shared world: %s" % main.net._url); await wait(3.); await snap("in"); check(main.net.server_pid < 0, "no server of our own"); check(main.net.snaps.size() > 5, "snapshots flow"); fin(); return
	if what == "dock":
		for b in main.hud.menu.find_children("*", "Button", true, false): if b.text == "자료 출처": b.pressed.emit()
		await wait(.3); await snap("credits")
	var far := OS.get_environment("SHIP_HOST"); main.net.word = OS.get_environment("SHIP_WORD"); main.play(far if far else "127.0.0.1", "시험", far == "", 0, port, 1 if big else 0, "spine", [], "on" if what in ["again", "help"] else "new"); check(await until(func(): return main.started and nav().size() > 0, 12.), "the voyage begins"); await wait(2.5)
	if not what in ["again", "help"]: check(nav().hb == 0, "at the harbour of the Earth")
	await snap("start"); fps("start")
	match what:
		"fly":                                   # the plain engines, the brake, and round the planet by hand
			var H = main.hud; var at := func(d: float) -> Array: return [{"pos": Vector3(d, 0, 0)}, {"pos": Vector3(9e6, 0, 0)}]
			check(H.span_to == 1e7 and H.span > 9e6, "nobody near: the radar shows 10,000 km"); check(H.span_for(at.call(6e4), 1e7) == 3e5 and H.span_for(at.call(3.2e5), 3e5) == 3e5 and H.span_for(at.call(3.2e5), 1e7) == 1e6 and H.span_for(at.call(2e6), 1e7) == 3e6 and H.span_for([{"pos": Vector3(1e4, 0, 0), "fr": 1}], 3e5) == 1e7, "a foe draws it closer, a friend does not")
			await press(KEY_X); check(await until(func(): return main.st.me.vel.length() > 1500., 12.), "X: 1.5 km/s in %.1f s" % total); await snap("fast"); check(await until(func(): return main.st.me.vel.length() > 9000., 40.) and main.st.me.g > 27., "still %.1f g at %.1f km/s" % [main.st.me.g, main.st.me.vel.length() / 1e3]); await snap("faster"); await press(KEY_Z); await wait(.5); check(main.st.me.get("ret", 0) > .5 and main.st.me.thr < .9, "Z burns the forward nozzles"); await snap("brake")
			check(await until(func(): return main.st.me.vel.length() < 1., 60.), "stopped"); await wait(.3); check(not main.st.me.brk, "the brake lets go by itself")
			await press(KEY_I); check(await until(func(): return md() == 2, 8.), "I: free flight"); var a0: Array = nav().at; var p: Array = Space.systems[0].bodies[int(nav().b)].p; var u0 := Space.off(p, a0).normalized(); await wait(6.); await snap("round1"); await wait(6.); await snap("round2"); fps("round")
			var u1 := Space.off(p, nav().at).normalized(); check(u0.angle_to(u1) > .3 and md() == 2, "round the planet by %.0f degrees" % rad_to_deg(u0.angle_to(u1))); check(absf((main.st.me.rot * Vector3.RIGHT).dot(u1)) < .15, "level with the horizon"); var s0: float = nav().sp
			var hold := func(k: int, s: float) -> void:
				for d in [true, false]:
					var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = d; Input.parse_input_event(e)
					if d: await wait(s)
			await hold.call(KEY_CTRL, .5); await wait(2.); check(nav().sp < s0 * .7 and nav().sp > s0 * .1 and md() == 2, "Ctrl slows it: %.0f of %.0f km/s" % [nav().sp / 1e3, s0 / 1e3]); await snap("slow")
			await hold.call(KEY_D, 1.5); await wait(1.); check(md() == 2, "the helm turns it"); await snap("turned"); await press(KEY_Z); check(await until(func(): return md() == 0, 10.), "Z stops it in space")
		"moon": await trip("달", 80.); await press(KEY_TAB); await wait(2.); await snap("inside"); await press(KEY_TAB)
		"mars": await trip("화성", 130.)
		"jump":
			await press(KEY_K); check(main.hud.nav.mode == "star", "K opens the stars"); main.hud.nav._pick(2); await wait(.4); await snap("stars"); main.hud.nav._pick(200); await wait(.4); await snap("route"); check(not main.hud.nav.go.disabled, "any star can be reached in one fold"); main.hud.nav._pick(2); main.hud.nav._go(true)
			check(await until(func(): return md() == 3, 2.), "charging for the jump"); check(await until(func(): return md() == 4, 30.), "in the tunnel"); await wait(2.); fr.clear(); await wait(6.); await snap("tunnel"); fps("tunnel")
			check(await until(func(): return md() == 0 and int(nav().sy) == 2, 25.), "at Alpha Centauri"); await wait(2.); await snap("arrive"); fps("arrive"); main.look(-Space.systems[2].at); await wait(1.); await snap("home_star"); await press(KEY_L); await wait(.3); await snap("map"); await press(KEY_L); check(main.hud.nav.been.has(2), "noted in the log")
		"far":                       # FAR=name:strength,… : from one far place to the next
			var U: NavUI = main.hud.nav
			for w in OS.get_environment("FAR").split(","):
				var n: String = w.get_slice(":", 0); var h := int(w.get_slice(":", 1)); var id := -1; for s in Space.systems: if s.name == n: id = s.id
				check(id >= 0, "%s is on the map" % n); var d: float = U.sys().at.distance_to(Space.systems[id].at); await press(KEY_K); U.kind(Space.systems[id].cat); U._pick(id); U.hard = h; U._side(); await wait(.4); await snap("map_%d" % id); var q := NavUI.toll(d, h); check(U.list.item_count > 3, "%d places listed" % U.list.item_count); U._go(true)
				check(await until(func(): return md() == 3, 3.), "gathering space for %s" % n); await wait(5.5); await snap("gather_%d" % id); check(await until(func(): return md() == 4, 30.), "folded"); var t0 := total; check(absf(float(nav().mf) - q.time) < .5, "takes %.1f s, as the map said: %.1f" % [nav().mf, q.time]); await wait(3.); await snap("fold_%d" % id); fr.clear()
				if h < 5 and OS.get_environment("HARDER"): await press(KEY_J); await wait(.6); check(int(nav().fo) == h + 1, "folded harder: %d" % int(nav().fo)); h += 1; q = NavUI.toll(d, h)
				await until(func(): return md() == 0, q.time + 10.); fps("fold"); check(md() == 0 and int(nav().sy) == id, "at %s after %.0f s" % [n, total - t0]); await wait(.7); check(absf(float(main.st.me.dark) - (q.dark - .7)) < 3., "dark for %.0f s, foretold %.0f" % [main.st.me.dark, q.dark]); await wait(2.); await snap("at_%d" % id); fps("there"); check(Space.systems[id].sky == 0 or main.space.shown == id, "its sky is up"); await press(KEY_L); await wait(.3); await snap("sys_%d" % id); await press(KEY_L); main.dist = 900. * main.U; await wait(.6); await snap("wide_%d" % id)
				check(await until(func(): return main.st.me.dark <= 0 and main.st.me.heat < .5, 90.), "ready again"); check(main.st.me.alive, "still alive")
		"wreck":
			await trip("버려진 순양함", 150.); await press(KEY_R); await wait(6.); main.act("target"); await snap("wreck"); var pa: float = nav().pa; await press(KEY_H); check(await until(func(): return seen.has("work"), 3.), "the boats are out"); await wait(4.); await snap("working"); check(await until(func(): return seen.has("found"), 20.), "found parts"); await wait(.5); check(nav().pa > pa, "%d spare parts" % nav().pa)
		"den":
			await trip("트로이 소행성군 소굴", 150.); check(seen.has("den"), "raiders at home"); main.act("xo"); fr.clear(); await wait(9.); main.act("look"); await wait(.6); await snap("fight"); fps("fight"); check(main.st.trk.size() > 0, "%d contacts" % main.st.trk.size()); await press(KEY_J); await wait(.5); check(main.hud.nav.mode == "sys", "no destination: the map opens"); main.hud.nav._pick(["p", 0]); main.hud.nav._go(true); check(await until(func(): return md() == 1, 2.), "charging under fire"); await wait(2.); await snap("flee"); check(await until(func(): return md() == 2, 26.), "away")
		"inside": await press(KEY_TAB); await wait(1.5); await snap("bridge"); await press(KEY_L); await wait(.4); await snap("map"); check(Input.mouse_mode == Input.MOUSE_MODE_VISIBLE, "the mouse is free for the map"); await press(KEY_L); check(Input.mouse_mode == Input.MOUSE_MODE_CAPTURED, "and caught again"); main.hud.nav.route = [2]; await press(KEY_J); check(await until(func(): return md() == 4, 40.), "a jump from the bridge"); await wait(5.); await snap("tunnel"); fps("tunnel inside")
		"again":
			var v := nav(); check(int(v.sy) == 2, "still at the star where we stopped: %d" % int(v.sy))
		"ambush":
			var U: NavUI = main.hud.nav; await press(KEY_L); U._pick(find("화성")); U._go(true); check(await until(func(): return seen.has("ambush"), 140.), "stopped on the way after %.0f s" % total); await wait(1.); check(md() == 0, "out of the cruise"); main.act("xo"); await wait(5.); main.act("look"); await wait(.6); await snap("trap"); check(main.st.trk.size() > 0, "%d contacts" % main.st.trk.size()); await press(KEY_J); check(await until(func(): return md() == 2, 26.), "on the way again")
		"mate":
			check(await until(func(): return seen.has("asked"), 25.), "a comrade sets off and asks"); await wait(.3); await snap("asked"); await press(KEY_Y); check(await until(func(): return md() == 2, 20.), "we go along"); await wait(4.); await snap("together"); check(int(nav().cr) == 2, "two in the party"); check(await until(func(): return md() == 0, 80.), "there after %.0f s" % total); await wait(2.); await snap("there"); check(main.ships.size() >= 2, "%d ships in sight" % main.ships.size())
		"die":
			await trip("트로이 소행성군 소굴", 150.); main.act("free") if main.st.me.free else null; main.act("full"); check(await until(func(): return not main.st.me.alive, 80.), "lost after %.0f s" % total); await snap("lost"); await wait(6.); await press(KEY_SPACE); check(await until(func(): return main.st.me.alive and nav().hb == 0, 6.), "a new ship at the harbour"); await wait(2.); await snap("again")
		"saturn": await trip("타이탄 정박지", 170.); check(nav().hb == 2, "at the harbour of Titan"); await press(KEY_H); check(await until(func(): return seen.has("dock") or main.hud.berthb.visible, 4.), "made fast")
		"help":                      # another star, somebody calls: big ship, first officer fights
			await trip("구조 신호", 120.); check(seen.has("distress"), "they are under attack"); main.act("xo"); await wait(8.); await snap("fight"); check(main.st.trk.any(func(k): return k.has("fr")), "the escort is on our side")
			check(await until(func(): return seen.has("clear"), 130.), "decided after %.0f s: %s" % [total, seen.keys()]); await wait(.5); await snap("after")
		"dock":
			main.look(Space.off(Space.systems[0].sites[0].p, nav().at) + Vector3(0, -2500, 0)); main.dist = 700 * main.U; await wait(1.5); await snap("harbour"); fps("harbour"); await press(KEY_H); check(await until(func(): return main.hud.berthb.visible, 3.), "made fast"); await wait(.3); main.hud.berthb.pressed.emit(); check(main.hud.dock.visible, "the yard opens"); main.hud.dock.choose([1, 1, 2, 1] if not big else [1, 2, 2, 3, 1, 3, 0, 1]); await wait(.5); await snap("yard"); main.hud.dock.launch.emit()
			check(await until(func(): return main.net.design.opt.map(func(x): return int(x)) == ([1, 1, 2, 1] if not big else [1, 2, 2, 3, 1, 3, 0, 1]), 4.), "refitted"); await wait(1.5); await snap("refitted"); check(main.ships.has(main.my_id), "our new ship is drawn")
	fin()
