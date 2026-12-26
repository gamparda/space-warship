extends Node
## Travels by itself through the real screens and keys.  godot --path game/godot -- --trip OUTDIR PORT moon|jump|dock [titan]
var main: Node; var out := ""; var port := 8200; var what := ""; var big := false; var bad := 0; var fr: Array[float] = []; var total := 0.; var seen := {}
func check(ok: bool, s: String) -> void: print("TRIP ", "ok   " if ok else "FAIL ", s); bad += 0 if ok else 1
func _ready() -> void: var a := OS.get_cmdline_user_args(); var i := a.find("--trip"); out = a[i + 1]; port = int(a[i + 2]); what = a[i + 3]; big = "titan" in a; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); main.net.note.connect(func(k, _v): seen[k] = true); main.net.ask.connect(func(_a, _b = null, _c = null): seen["asked"] = true); run.call_deferred()
func _process(dt: float) -> void:
	total += dt; fr.append(dt)
	if dt > .025: print("HITCH %.0f ms at %.2f s, mode %d, maps %s" % [dt * 1000, total, md(), main.space._maps.keys() if main.space._maps is Dictionary else ""])
	if total > (1100 if big or what == "oneside" else 700): check(false, "timeout, seen %s nav %s" % [seen.keys(), main.st.get("nav", {})]); fin()
func fin() -> void: print("TRIP DONE %s %s" % [what, "PASSED" if bad == 0 else "FAILED"]); main.net.quit_server(); get_tree().quit(bad)
func snap(n: String) -> void:
	if OS.has_environment("SHIP_GAUGE"): await price(n)
	if DisplayServer.get_name() == "headless" or OS.has_environment("SHIP_NOSNAP"): return          # saving a picture costs a tenth of a second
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
func hover(p: Vector2) -> void: var e := InputEventMouseMotion.new(); p *= get_window().content_scale_factor; e.position = p; e.global_position = p; e.relative = Vector2(1, 0); Input.parse_input_event(e); await get_tree().process_frame
func click(p: Vector2) -> void:
	p *= get_window().content_scale_factor
	for d in [true, false]: var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = d; e.position = p; e.global_position = p; Input.parse_input_event(e); await get_tree().process_frame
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
	var far := OS.get_environment("SHIP_HOST"); main.net.word = OS.get_environment("SHIP_WORD"); main.play(far if far else "127.0.0.1", "시험", far == "", 0, port, 1 if big else 2 if "destroyer" in OS.get_cmdline_user_args() else 3 if "sniper" in OS.get_cmdline_user_args() else 4 if "carrier" in OS.get_cmdline_user_args() else 0, "spine", [], "on" if what in ["again", "help"] or "rich" in OS.get_cmdline_user_args() else "new"); check(await until(func(): return main.started and nav().size() > 0, 12.), "the voyage begins"); await wait(2.5)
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
		"inside": await press(KEY_TAB); await wait(1.5); await snap("bridge"); await press(KEY_L); await wait(.4); await snap("map"); check(not main.grip, "the mouse is free for the map"); await press(KEY_L); check(Input.mouse_mode == Input.MOUSE_MODE_CAPTURED, "and caught again"); main.hud.nav.route = [2]; await press(KEY_J); check(await until(func(): return md() == 4, 40.), "a jump from the bridge"); await wait(5.); await snap("tunnel"); fps("tunnel inside")
		"again":
			var v := nav(); check(int(v.sy) == 2, "still at the star where we stopped: %d" % int(v.sy))
		"ambush":
			var U: NavUI = main.hud.nav; await press(KEY_L); U._pick(find("화성")); U._go(true); check(await until(func(): return seen.has("ambush"), 140.), "stopped on the way after %.0f s" % total); await wait(1.); check(md() == 0, "out of the cruise"); main.act("xo"); await wait(5.); main.act("look"); await wait(.6); await snap("trap"); check(main.st.trk.size() > 0, "%d contacts" % main.st.trk.size()); await press(KEY_J); check(await until(func(): return md() == 2, 26.), "on the way again")
		"mate":
			check(await until(func(): return seen.has("asked"), 25.), "a comrade sets off and asks"); await wait(.3); await snap("asked"); await press(KEY_Y); check(await until(func(): return md() == 2, 20.), "we go along"); await wait(4.); await snap("together"); check(int(nav().cr) == 2, "two in the party"); check(await until(func(): return md() == 0, 80.), "there after %.0f s" % total); await wait(2.); await snap("there"); check(main.ships.size() >= 2, "%d ships in sight" % main.ships.size())
		"die":
			await trip("트로이 소행성군 소굴", 150.); main.act("free") if main.st.me.free else null; main.act("full"); check(await until(func(): return not main.st.me.alive, 80.), "lost after %.0f s" % total); await snap("lost"); await wait(6.); await press(KEY_SPACE); check(await until(func(): return main.st.me.alive and nav().hb == 0, 6.), "a new ship at the harbour"); await wait(2.); await snap("again")
		"saturn": await trip("타이탄 정박지", 170.); check(nav().hb == 2, "at the harbour of Titan"); await press(KEY_H); await until(func(): return main.hud.docking.busy(), 3.); await press(KEY_H); check(await until(func(): return seen.has("dock") or main.hud.berthb.visible, 4.), "made fast")
		"help":                      # another star, somebody calls: big ship, first officer fights
			await trip("구조 신호", 120.); check(seen.has("distress"), "they are under attack"); main.act("xo"); await wait(8.); await snap("fight"); check(main.st.trk.any(func(k): return k.has("fr")), "the escort is on our side")
			check(await until(func(): return seen.has("clear"), 130.), "decided after %.0f s: %s" % [total, seen.keys()]); await wait(.5); await snap("after")
		"hulk":                      # over to a dead ship, five finds, and home again
			var U: NavUI = main.hud.nav; await press(KEY_L); U._pick(find("버려진 순양함")); U._go(true); check(await until(func(): return nav().get("hk", -1) >= 0 and md() == 0, 170.), "beside her after %.0f s" % total); await wait(1.5); check(main.hud.hulkb.visible, main.hud.hulkb.text); await snap("beside"); await press(KEY_H)
			check(await until(func(): return main.ferry != null, 6.), "the shuttle goes over: %s" % [main.st.trk.map(func(k): return [k.i, k.l, k.has("rot"), k.has("pos"), k.get("c", -1)])]); await wait(1.8); await snap("ferry1"); await wait(3.6); await snap("ferry2"); await wait(1.8); await snap("ferry3"); check(await until(func(): return main.inside.on and main.inside.hulk.size() > 0, 9.), "aboard"); var I: Interior = main.inside; var K: Decks = I.decks; await wait(2.5); check(not I.seated and K.place == I.visit.door, "%s, %s" % [K.place, I.visit.cases.map(func(c): return c.room)]); await snap("entry"); var pa: int = nav().pa; print("FPS there")
			await wait(1.); I.yaw += PI; await wait(.6); await snap("entry2"); fr.clear()
			for k in 5:
				var c: Dictionary = I.visit.cases[k]; var r: Dictionary = K.R[c.room]; K._deck(r.deck); var o: Vector3 = Decks.OUT[r.side]; I.pos = r.D - o * 1.0; I.yaw = atan2(-o.z, o.x); I.vel = Vector3.ZERO; if k == 1: I.pos = K._mid(Vector3i(r.c.x, r.c.y, r.deck)); I.yaw = 0.; await wait(1.5); await snap("passage"); I.pos = r.D - o * 1.0; I.yaw = atan2(-o.z, o.x)
				check(await until(func(): return K.rooms.has(c.room) and K.rooms[c.room].ready_ and K.rooms[c.room].open > .9, 12.), "door of " + c.room); I.pos = r.D + o * 1.2; if not await until(func(): return c.n != null, 6.): check(false, "nothing in " + c.room); continue
				await wait(.8); await snap("room%d" % k); var q: Vector3 = c.n.global_position; var a: Vector3 = (r.D + o * 1.5 - q); a.y = 0; for d in 24: var p := q + a.normalized().rotated(Vector3.UP, (d + 1) / 2 * (1 if d % 2 else -1) * .26) * 1.25; if absf(I.ground(p) - r.D.y) < .3 and not K.stops(p, r.D.y): I.pos = p; break
				I.yaw = atan2(-(q.z - I.pos.z), q.x - I.pos.x); I.pitch = -.7; await wait(.9); check(I.text().begins_with("E "), "%s: %s" % [c.room, I.text()]); await snap("case%d" % k); await press(KEY_E); check(await until(func(): return I.visit.gone(k), 3.), "taken, %d left" % I.visit.left); await wait(.4); if k == 4: await snap("log")
				I.pitch = -.05; await wait(2.7)
			fps("inside"); check(nav().pa == pa + 5 and nav().hn == 0, "parts %d -> %d" % [pa, nav().pa]); await press(KEY_M); await wait(.4); await snap("map"); await press(KEY_M); await press(KEY_TAB); await wait(.6); check(not main.inside.on and main.inside.hulk.is_empty(), "home again"); await press(KEY_TAB); await wait(1.5); check(main.inside.on and main.inside.seated and main.inside.white > .3, "our own bridge, with light"); await snap("ours")
		"station":                   # ashore: through the lock, round the station on foot, the board, the yard, and home
			await press(KEY_H); await until(func(): return main.hud.docking.busy(), 3.); await press(KEY_H); check(await until(func(): return main.hud.hulkb.visible and main.hud.berthb.visible, 3.), main.hud.hulkb.text); await wait(.3); await snap("docked"); await press(KEY_H); check(await until(func(): return main.inside.on and main.inside.port.size() > 0, 4.), "ashore"); await wait(3.)
			var I: Interior = main.inside; var K: Decks = I.decks; check(K.place == "airlock" and I.text().begins_with("E ") and I.white > .8, "%s, %s, light %.2f" % [K.place, I.text(), I.white]); await snap("lock"); I.yaw += PI; await wait(.5); await snap("lock2"); fr.clear()
			for s in ["cargo", "hangar", "briefing", "mess", "lounge", "dome", "greenhouse", "bridge_sn", "memorial", "officers", "gym"]:
				var r: Dictionary = K.R[s]; K._deck(r.deck); var o: Vector3 = Decks.OUT[r.side]; I.pos = K._mid(Vector3i(r.c.x, r.c.y, r.deck)); I.vel = Vector3.ZERO; I.yaw = 0. if r.side in ["u", "d"] else PI / 2; I.pitch = -.03; await wait(2.5); await snap("way_" + s); I.pos = r.D - o * 1.0; I.yaw = atan2(-o.z, o.x)
				check(await until(func(): return K.rooms.has(s) and K.rooms[s].ready_ and K.rooms[s].open > .9, 12.), "door of " + s); I.pos = r.D + o * 1.6; await wait(2.2); check(K.place == s, K.called(s) + ", %d people" % (K.crew.nets[s].people.size() if K.crew.nets.has(s) else -1)); await snap("in_" + s)
				if s == "briefing": check("게시판" in I.text(), I.text()); await press(KEY_E); await wait(.6); check(main.hud.quests.visible and main.hud.quests.offers.size() > 2, "the board, from inside"); await snap("board"); await press(KEY_ESCAPE); await wait(.3); check(not main.hud.quests.visible and I.on, "still ashore")
			fps("ashore"); await press(KEY_M); await wait(.4); await snap("map"); await press(KEY_M); var r: Dictionary = K.R.hangar; K._deck(r.deck); I.pos = r.D + Decks.OUT[r.side] * 1.6; await until(func(): return K.rooms.has("hangar") and K.rooms.hangar.ready_, 9.); await wait(1.); check("정비창" in I.text(), I.text()); await press(KEY_E); await wait(.8); check(main.hud.dock.visible and not main.inside.on and main.inside.port.is_empty(), "in the yard"); await snap("yard")
		"yard":                      # a career: the dockyard, looking, buying, fitting, switching off
			var Y: YardUI = main.hud.yard; check(Y.ours(), "a career"); await press(KEY_H); await until(func(): return main.hud.docking.busy(), 3.); await press(KEY_H); check(await until(func(): return main.hud.berthb.visible, 3.), main.hud.berthb.text); await snap("docked"); await click(main.hud.berthb.get_global_rect().get_center()); await wait(.6); check(Y.visible, "open, %d cr" % Y.data.cr); await snap("open")
			var sees := func(key: String): return Y.o + Vector2(Y.node[key][0], Y.node[key][1]) * Y.k
			var show_ := func(key: String) -> void:
				if Gfx.touch: Y.pan = Vector2(1e4 if Y.node[key][0] < 800 else -1e4, 1e4 if Y.node[key][1] < 450 else -1e4); await wait(.1)
				if Gfx.touch: await click(sees.call(key))
				else: await hover(sees.call(key))
				await wait(.35)
			var pay := func(key: String) -> void:
				var c0 := int(Y.data.cr); await show_.call(key); await click(Y.but.get_center() if Gfx.touch else sees.call(key)); check(await until(func(): return int(Y.data.cr) < c0, 2.), "%s: %d -> %d cr" % [key, c0, Y.data.cr])
			var rich: bool = Y.data.cr > 100000
			var tap := func(b: Control) -> void: await click(b.get_global_rect().get_center()); await wait(.4)
			var row := func(m: String, v: Variant) -> Control: return Y.port.find_children("*", "Button", true, false).filter(func(b): return b.has_meta(m) and b.get_meta(m) == v)[0]
			if not rich:
				check(Y.kind == 5 and Y.data.cr == 300, "a patrol boat and 300 cr"); await show_.call("Ra"); check(Y.at == "Ra" and Y.peek.size() > 0, "looked at"); await snap("look"); await pay.call("Ra"); await wait(.3); await snap("bought"); await show_.call("Me"); await click(sees.call("Me")); await wait(.2); check(Y.line == YardUI.NO.far and Y.n("Me")[0] == 0, "far off: " + Y.line); await snap("far")
				await tap.call(Y.tabs[1]); await snap("shop"); check(Y.port.find_child("Buy", true, false).disabled, "we fly this one"); await tap.call(row.call("k", 6)); await snap("shop6"); check(Y.port.sel == 6 and Y.port.find_child("Buy", true, false).disabled, "too dear")
				await tap.call(Y.tabs[2]); await snap("market"); await tap.call(row.call("q", "tbuy 0")); await wait(.3); check(int(Y.port.goods.L[0][2]) > 0, "%d t of food" % Y.port.goods.L[0][2]); await snap("loaded"); await tap.call(row.call("q", "tsell 0 all")); await wait(.3); check(int(Y.port.goods.L[0][2]) == 0, "sold")
			else:
				for q in Fleet.ORDER:
					if q == Fleet.WON: continue
					if q != Y.kind: await tap.call(Y.tabs[1]); Y.port.find_children("*", "ScrollContainer", true, false)[0].ensure_control_visible(row.call("k", q)); await wait(.2); await tap.call(row.call("k", q)); await snap("shop%d" % q); await tap.call(Y.port.find_child("Buy", true, false)); check(await until(func(): return Y.kind == q, 6.), "now the %s, %d cr" % [Fleet.NAME[q], Y.data.cr]); await wait(1.); check(main.net.kind(int(main.st.me.c)) == q, "and we sit in it")
					await tap.call(Y.tabs[0]); await show_.call("Ea"); await snap("tree%d" % q)
					if q == 0:
						for key in ["Wa", "Wb", "Wc", "Da", "Db", "Ra", "Rf", "Rb", "Ga", "Gc"]: await pay.call(key); await wait(.5)
						check(Y.fitted("Wc") and Y.fitted("Db") and Y.fitted("Rb") and not Y.fitted("W"), "the big ones are fitted"); await snap("rich"); await show_.call("W"); await click(Y.but.get_center()); check(await until(func(): return Y.fitted("W"), 3.), "the old gun back"); await show_.call("Wb"); await click(Y.but.get_center()); check(await until(func(): return not Y.fitted("Wb"), 3.), "switched off"); await show_.call("Dg"); await snap("relic")
			await press(KEY_ESCAPE); await wait(.5); check(not Y.visible and not main.hud.sheet.visible, "closed"); await snap("home"); await press(KEY_0); await wait(.5); await snap("board"); await press(KEY_0); await wait(.3)
		"toll":                      # pirates across the way: they call, wait, and are paid or not (SHIP_FATE=9)
			var U: NavUI = main.hud.nav; var L: TollUI = main.hud.toll; await press(KEY_L); U._pick(find("목성")); await wait(.2); U._go(true); check(await until(func(): return L.visible, 60.), "they call after %.0f s" % total); await wait(2.); await snap("call"); check(L.sum > 0 and nav().tl[1] > 30., "%d cr, %.0f s left" % [L.sum, nav().tl[1]])
			var pays: bool = "pay" in OS.get_cmdline_user_args(); var c0 := int(main.hud.yard.data.cr); if Gfx.touch: await click((L.pay if pays else L.no).get_global_rect().get_center())
			else: await press(KEY_Y if pays else KEY_N)
			check(await until(func(): return not L.visible, 3.), "answered"); await wait(3.); await snap("after"); check(int(main.hud.yard.data.cr) == c0 - (L.sum if pays else 0), "%d -> %d cr" % [c0, main.hud.yard.data.cr])
		"tale":                      # the people with a name on the board, and their letters
			var Q: MissionUI = main.hud.quests; var B: LetterUI = main.hud.letter; await press(KEY_0); await wait(.8); var A: Array = Q.offers.filter(func(m): return LetterUI.of(m) > 0); check(A.size() == 2 and LetterUI.of(Q.offers[0]) == 1, "two of them ask, first on the board"); await snap("board")
			main.net.send("take %d %d %d 1 0" % [A[0][0], A[0][1], A[0][2]]); check(await until(func(): return Q.jobs.any(func(m): return LetterUI.of(m) == 1), 3.), "hers taken"); await wait(.4); await snap("taken")
			Q.offers.append_array([[4, 1, 0, 90, 6, 0, 0, 0, "", 1, 3, 0], [0, 1, 0, 90, 6, 0, 0, 0, "", 1, 3, 1]]); Q._fill(); await wait(.3); Q.scroll.scroll_vertical = 9999; await wait(.2); await snap("fork"); Q.close()
			for q in [[1, 0, 0], [2, 2, 0], [4, 4, 1]]: main.net.tale.emit({w = q[0], s = q[1], a = q[2]})
			await wait(.5); check(B.visible and B.L.size() == 2 and main.menu_open(), "a letter, two more waiting"); await snap("a"); await press(KEY_ENTER); await wait(.3); await snap("b"); await press(KEY_ENTER); await wait(.3); check(B.visible and B.gain.visible, "the last one says what it is good for"); await snap("c"); await press(KEY_ESCAPE); await wait(.3); check(not B.visible and not main.hud.sheet.visible, "read")
			for w in LetterUI.TALE: for c in 5: for l in ([LetterUI.TALE[w].L[c]] if LetterUI.TALE[w].L[c][0] is String else LetterUI.TALE[w].L[c]): check(l.size() == 2 and l[0].length() < 60 and l[1].length() < 120, "tale %d.%d fits: %d, %d" % [w, c, l[0].length(), l[1].length()])
		"wing":                      # a second ship of ours comes along (a save with money: rich)
			var Y: YardUI = main.hud.yard; await press(KEY_H); await until(func(): return main.hud.docking.busy(), 3.); await press(KEY_H); await until(func(): return main.hud.berthb.visible, 3.); await click(main.hud.berthb.get_global_rect().get_center()); await wait(.6); var was := int(Y.data.k); var k := 21 if was != 21 else 8
			main.net.send("hull %d" % k); await until(func(): return int(Y.data.k) == k, 4.); main.net.send("hull 5"); check(await until(func(): return int(Y.data.k) == 5, 4.), "two ships")
			await click(Y.tabs[1].get_global_rect().get_center()); await wait(.4); Y.port.sel = k; Y.port.sig = ""; await wait(.4); await snap("shop"); var b: Control = Y.port.find_child("Mate", true, false); check(b != null, "it can come along"); await click(b.get_global_rect().get_center())
			check(await until(func(): return Y.data.mate.any(func(x): return int(x) == k), 3.), "it does"); await wait(.4); await snap("called"); await press(KEY_ESCAPE); await wait(2.); check(main.st.nav.has("wg") and main.ships.has(int(main.st.nav.wg[0][0])), "and is there to be seen"); await snap("beside"); main.net.send("undock 1"); await wait(6.); await snap("out")
			await press(KEY_Y); check(await until(func(): return int(main.st.nav.get("wo", 0)) == 1, 3.) and main.hud.btn.word.word == "내 표적" and (Gfx.touch or main.hud.btn.word.is_visible_in_tree()), "Y: only what we shoot at"); await wait(1.); await press(KEY_Y); check(await until(func(): return int(main.st.nav.get("wo", 0)) == 2, 3.), "Y: stay close"); await wait(.3); await snap("word")
			main.net.send("dest p 4"); await wait(.3); main.net.send("cruise 1"); check(await until(func(): return int(main.st.nav.md) == 2, 30.), "under way"); await wait(3.); await snap("cruise"); check(main.st.trk.any(func(q): return q.i == int(main.st.nav.wg[0][0])), "with it"); main.net.send("cruise 0"); await until(func(): return int(main.st.nav.md) == 0, 5.); await wait(6.); await snap("there"); check(main.st.nav.has("wg"), "still with us")
		"trees":                     # the branches only one hull has (a save with both hulls: rich)
			var Y: YardUI = main.hud.yard; await press(KEY_H); await until(func(): return main.hud.docking.busy(), 3.); await press(KEY_H); await until(func(): return main.hud.berthb.visible, 3.); await click(main.hud.berthb.get_global_rect().get_center()); await wait(.6)
			for q in [[13, "Bb", "B"], [11, "Hd", "Hc"], [15, "Hj", "H"], [16, "Ej", "Ea"], [17, "Dj", "Da"], [18, "Gj", "Ga"], [19, "Mk", "Ma"], [20, "Ek", "Ea"], [21, "Dk", "Da"], [22, "Hk", "H"], [23, "Ep", "Ea"], [24, "Wk", "Wa"], [25, "En", "Ea"], [26, "Dn", "Da"], [27, "Hn", "H"], [29, "Wn", "Wa"]]:
				main.net.send("hull %d" % q[0]); check(await until(func(): return int(Y.data.k) == q[0] and Y.node.has(q[1]), 4.), "hull %d has %s" % [q[0], q[1]]); await wait(.8); var p: Vector2 = Y.o + Vector2(Y.node[q[1]][0], Y.node[q[1]][1]) * Y.k
				if Gfx.touch: await click(p)
				else: await hover(p)
				await wait(.5); await snap("%d" % q[0]); var L: Array = Y.node.values(); var near := 0
				for i in L.size(): for j in i: near += int(Vector2(L[i][0] - L[j][0], L[i][1] - L[j][1]).length() < 70.)
				check(near == 0, "%d nodes stand on each other" % near)
		"prize":                     # the ship no yard sells: how the yard says so, and the work that wins her
			var Q: MissionUI = main.hud.quests; await press(KEY_H); await until(func(): return main.hud.docking.busy(), 3.); await press(KEY_H); check(await until(func(): return main.hud.questb.visible, 3.), "made fast"); var Y: YardUI = main.hud.yard; Y.open(1); await wait(.6); Y.port.sel = Fleet.WON; Y.port.sig = ""; await wait(.6); await snap("shop")
			var b: Button = Y.port.find_child("Buy", true, false); check(b and b.disabled and b.text == "뺏어야 얻음", "not for sale: %s" % (b.text if b else "")); Y.close(); Q.open(); check(await until(func(): return Q.offers.any(MissionUI.prize), 3.), "somebody wants her whole"); var m: Array = Q.offers.filter(MissionUI.prize)[0]; await wait(.5); await snap("board"); check("까마귀밥" in MissionUI.what(m), MissionUI.what(m))
			main.net.send("take %d %d %d 0 1" % m.slice(0, 3)); check(await until(func(): return Q.jobs.any(MissionUI.prize), 3.), "taken"); await wait(.4); await snap("taken")
		"jobs":                      # the board, work taken, and the way to it
			var Q: MissionUI = main.hud.quests; await press(KEY_H); await until(func(): return main.hud.docking.busy(), 3.); await press(KEY_H); check(await until(func(): return main.hud.questb.visible, 3.), "made fast, a button for the board"); await snap("docked"); await press(KEY_0); await wait(.6); check(Q.visible and Q.offers.size() >= 3 and Q.jobs.is_empty(), "%d missions: %s" % [Q.offers.size(), Q.offers.map(func(m): return MissionUI.what(m))]); await snap("board")
			var near: Array = Q.offers.filter(func(m): return int(m[0]) != 5); for k in 2: main.net.send("take %d %d %d" % near[k].slice(0, 3))
			check(await until(func(): return Q.jobs.size() == 2, 3.), "two taken"); await wait(.3); await snap("taken"); var m: Array = Q.jobs[0]; Q.way(m); await wait(.8); check(not Q.visible and (main.hud.nav.route == [int(m[1])] if int(m[1]) != nav().sy else nav().di == m[2]), "the drive knows the way to " + MissionUI.what(m)); await snap("way")
			await press(KEY_L); await wait(.8); await snap("map"); await press(KEY_0); await wait(.3); check(Q.visible and main.hud.nav.mode == "", "from the map to the board"); await press(KEY_ESCAPE); await wait(.2); check(not Q.visible and not main.hud.sheet.visible, "Esc puts only the board away"); await press(KEY_TAB); await wait(2.); await press(KEY_0); await wait(.4); await snap("inside"); await press(KEY_0); check(not Q.visible, "and again")
		"berth":                     # alongside with the nozzles alone, seen from near; by hand for a while; through the lock; off again
			var D: DockUI = main.hud.docking; var ph := func(): return D.ph()
			await press(KEY_H); check(await until(func(): return D.busy(), 3.), "the pilot takes over"); await wait(1.); await snap("far"); fr.clear()
			if big:
				check(await until(func(): return D.moored(), 900.), "lies off after %.0f s" % total)
			else:
				check(await until(func(): return D.ph() == DockUI.LINE, 420.), "before the berth after %.0f s" % total); var P: Vector3 = main.space.port.basis * (Basis(Vector3.UP, int(nav().dk.b) * PI / 2) * Vector3(1, .35, .2)); main.look(-P); main.dist *= 1.2; await wait(4.); await snap("line")
				await until(func(): return D.ph() == DockUI.SLIDE, 90.); fps("coming in"); main.look(-P + main.space.port.basis.y * -.3); main.dist *= .7; await wait(6.); await snap("slide"); await until(func(): return float(nav().dk.gap) < 30., 60.); await snap("near")
				check(await until(func(): return D.ph() == DockUI.TOUCH, 60.), "touching soon"); D.hand(); check(await until(func(): return D.by_hand(), 2.), "by hand"); await wait(.5); await snap("hand"); D.hand(); check(await until(func(): return not D.by_hand(), 3.), "back to the pilot"); check(await until(func(): return D.ph() == DockUI.PULL, 80.), "caught"); await snap("pull"); check(await until(func(): return D.moored(), 30.), "made fast after %.0f s" % total)
			await wait(1.); await snap("held"); fps("alongside"); check(main.hud.berthb.visible and main.hud.offb.visible, "yard, board, station, off"); await press(KEY_H)
			if big: check(await until(func(): return main.ferry != null, 2.), "the shuttle"); await wait(1.6); await snap("ferry1"); await wait(4.); await snap("ferry2"); await wait(1.8); await snap("ferry3")
			check(await until(func(): return main.inside.on and main.inside.port.size() > 0, 9.), "ashore"); await wait(1.2); await snap("lock"); check(main.inside.decks.shut == "airlock", "the inner door waits for the air"); fps("over"); check(await until(func(): return main.inside.decks.shut == "", 5.), "and opens"); await press(KEY_TAB); await wait(.6); check(not main.inside.on and not main.inside.away(), "home")
			if not big: check(await until(func(): return main.hud.offb.visible, 2.), "still fast"); D.off(); await wait(5.); await snap("off"); check(await until(func(): return D.ph() < 0, 150.), "free after %.0f s" % total); fps("off")
		"pier":                      # made fast at once: the arm, the collar and the nozzles from near, and off again
			await press(KEY_H); await until(func(): return main.hud.docking.busy(), 3.); await press(KEY_H); check(await until(func(): return main.hud.docking.moored(), 3.), "made fast"); await wait(1.5); var B: Basis = main.space.port.basis * Basis(Vector3.UP, int(nav().dk.b) * PI / 2); await snap("a")
			var k := 0; for v: Vector3 in [Vector3(1, .5, -.6), Vector3(.5, .25, -1), Vector3(-.6, .15, -.5), Vector3(1, .1, .4)]: main.look(-(B * v)); main.dist = [900., 420., 330., 260.][k] * main.U; await wait(1.5); await snap("b%d" % k); k += 1
			fps("moored"); main.hud.docking.off(); main.look(-(B * Vector3(.6, .3, -1))); main.dist = 300 * main.U; await wait(1.); for j in 5: await wait(1.5); await snap("c%d" % j); print("GAP %.1f u %s" % [nav().dk.gap, nav().dk.u])
			fps("leaving")
		"mash":                      # H again and again: whatever comes of it, the screen has to fit the place where one is
			var fits := func(n: String) -> void:
				await wait(1.2); var out_: bool = not main.inside.on; var H: Hud = main.hud
				check(H.ins == main.inside.on and H.side.visible == (out_ and not Gfx.touch) and H.offb.visible == (out_ and H.docking.moored()) and main.inside.layer.visible == not out_, "%s: %s" % [n, "outside, with its buttons" if out_ else "in the station" if main.inside.away() else "in the ship"])
			await press(KEY_H); await until(func(): return main.hud.docking.busy(), 3.); await press(KEY_H); check(await until(func(): return main.hud.docking.moored(), 3.), "made fast"); await fits.call("H H"); await snap("moored")
			await press(KEY_H); await fits.call("H"); check(main.inside.on and main.inside.away(), "in the station"); await press(KEY_H); await fits.call("H once more"); await snap("again")
			for j in 5: await press(KEY_H)
			await fits.call("five times H"); await press(KEY_TAB); await fits.call("Tab"); await snap("home"); await press(KEY_TAB); await fits.call("Tab"); await press(KEY_H); await fits.call("H from the bridge"); await press(KEY_TAB); await fits.call("Tab"); check(not main.inside.on and main.hud.docking.moored(), "home, still made fast")
			main.hud.docking.off(); await fits.call("cast off")
		"twoless":                     # off with two thrusters switched off, the way out skipped, and alongside again by itself
			var D: DockUI = main.hud.docking; await press(KEY_H); await until(func(): return D.busy(), 3.); await press(KEY_H); check(await until(func(): return D.moored(), 3.), "made fast"); await wait(.5)
			var S: SwitchUI = main.hud.sw; var J: Array = range(main.net.design.mods.size()).filter(func(i): return main.net.design.mods[i].type == "rcs"); S.put([J[0], J[3]], false); await wait(.6); check(main.net.last().me.get("off", []).size() == 2, "two of %d thrusters off" % J.size())
			D.off(); check(await until(func(): return D.going(), 3.), "leaving"); await wait(2.); check(D.B.skip.visible, "a button to skip the way out"); await snap("leaving"); var t9 := Net.now()
			if Gfx.touch: D.skip()
			else: await press(KEY_H)
			check(await until(func(): return D.ph() < 0, 3.), "free %.1f s after the skip" % (Net.now() - t9)); await wait(1.5); await snap("free"); t9 = Net.now()
			await press(KEY_H); check(await until(func(): return D.busy(), 3.), "and in again"); await wait(12.); await snap("in"); check(await until(func(): return D.moored(), 400.), "alongside again after %.0f s with two thrusters off" % (Net.now() - t9)); await snap("fast"); t9 = Net.now()
			D.off(); await wait(.5); check(await until(func(): return D.ph() < 0, 90.), "off without skipping after %.0f s" % (Net.now() - t9))
		"oneside":                     # only the front left and the rear left thrusters, off and alongside again by itself
			var D: DockUI = main.hud.docking; await press(KEY_H); await until(func(): return D.busy(), 3.); await press(KEY_H); check(await until(func(): return D.moored(), 3.), "made fast"); await wait(.5)
			var S: SwitchUI = main.hud.sw; var mods: Array = main.net.design.mods; var J: Array = range(mods.size()).filter(func(i): return mods[i].type == "rcs" and not str(mods[i].name).ends_with("L")); S.put(J, false); await wait(.6); check(main.net.last().me.get("off", []).size() == J.size(), "only left ones on, %d off" % J.size())
			D.off(); check(await until(func(): return D.going(), 3.), "leaving, phase %d" % D.ph()); await wait(2.); await press(KEY_H); check(await until(func(): return D.ph() < 0, 3.), "free"); await wait(1.5); var t8 := Net.now()
			await press(KEY_H); check(await until(func(): return D.busy(), 3.), "and in again"); await wait(20.); await snap("a"); await wait(100.); await snap("b"); check(await until(func(): return D.moored(), 900.), "alongside after %.0f s with two thrusters on one side" % (Net.now() - t8)); await snap("fast"); t8 = Net.now()
			D.off(); check(await until(func(): return D.ph() < 0, 150.), "off again after %.0f s" % (Net.now() - t8))
		"swift":                       # from 60 km and fast: the main engine at full power, not the small nozzles
			var D: DockUI = main.hud.docking; await press(KEY_X); await until(func(): return main.st.me.vel.length() > 5000., 40.); await press(KEY_Z); await until(func(): return main.st.me.vel.length() < 2300., 40.); var top := 0.; var back := 0.; print("TRIP at %.0f m/s" % main.st.me.vel.length()); var t8 := Net.now()
			await press(KEY_H); check(await until(func(): return D.busy(), 3.), "docking begins"); var shot := false
			while Net.now() - t8 < 300. and not D.moored():
				top = maxf(top, float(main.net.last().me.get("thr", 0.))); back = maxf(back, float(main.net.last().me.get("ret", 0.)))
				if not shot and float(main.net.last().me.get("thr", 0.)) > .9: shot = true; await wait(1.); await snap("full")
				await get_tree().process_frame
			check(maxf(top, back) > .9, "main engine up to %.0f %%, forward nozzles up to %.0f %%" % [top * 100, back * 100]); check(D.moored(), "alongside after %.0f s" % (Net.now() - t8)); await snap("fast")
		"byhand":                     # the captain takes her over while far off, flies, gives her back, takes her again at the berth: every key must move her
			var D: DockUI = main.hud.docking; var J := func(k: int, d: bool) -> void:
				var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = d; Input.parse_input_event(e)
			var vel := func() -> Vector3: return main.st.me.vel
			var off := func() -> float: var x: Array = D.dk().e; return Vector3(x[0], x[1], x[2]).length()
			await press(KEY_H); check(await until(func(): return D.busy(), 3.), "docking begins"); await wait(3.); check(D.ph() == DockUI.FAR and D.B.hand.visible, "on the way, with the button for the hand"); D.B.hand.pressed.emit()
			check(await until(func(): return D.flying(), 2.), "taken over at once, %.0f m off" % off.call()); await wait(.5); await snap("fly"); var v0: Vector3 = vel.call(); J.call(KEY_SHIFT, true); await wait(3.); J.call(KEY_SHIFT, false); check((vel.call() - v0).length() > 40., "Shift drives her: %.0f m/s more" % (vel.call() - v0).length())
			var f0: Vector3 = main.st.me.rot * Vector3.RIGHT; J.call(KEY_D, true); await wait(3.); J.call(KEY_D, false); var tu := rad_to_deg(f0.angle_to(main.st.me.rot * Vector3.RIGHT)); check(tu > (.5 if big else 8.), "D turns her by %.0f degrees" % tu); await snap("flown")
			for i in 3:
				D.B.hand.pressed.emit(); check(await until(func(): return not D.flying() and D.busy(), 2.), "given back"); await wait(2.5); if i == 2: break
				D.B.hand.pressed.emit(); check(await until(func(): return D.flying() or D.by_hand(), 2.), "and taken again"); await wait(1.5)
			var most := 0.; var t9 := Net.now(); var d0: float = off.call(); var gate := 0. if big else 500.
			while Net.now() - t9 < 300. and not D.moored() and off.call() > gate: most = maxf(most, off.call()); await get_tree().process_frame
			print("TRIP      from %.0f m, at most %.0f m off, %.0f s" % [d0, most, Net.now() - t9])
			if not big:
				check(D.busy(), "before the berth"); await wait(4.); D.B.hand.pressed.emit(); check(await until(func(): return D.by_hand() or D.flying(), 2.), "taken over at the berth in phase %d" % D.ph()); J.call(KEY_Z, true); check(await until(func(): return D.by_hand(), 25.), "the small nozzles"); check(await until(func(): return Vector3(D.dk().v[0], D.dk().v[1], D.dk().v[2]).length() < .5, 40.), "Z stops her"); J.call(KEY_Z, false); await snap("manual")
				for q in [["W", KEY_W, 0], ["S", KEY_S, 0], ["A", KEY_A, 1], ["D", KEY_D, 1], ["R", KEY_R, 2], ["F", KEY_F, 2]]:
					var a: Vector3 = main.st.me.rot.inverse() * vel.call()
					if Gfx.touch and q[2] < 2: main.hud.tui._down(7, main.hud.tui.stick + main.hud.tui.sR * .95 * {"W": Vector2(0, -1), "S": Vector2(0, 1), "A": Vector2(-1, 0), "D": Vector2(1, 0)}[q[0]])
					else: J.call(q[1], true)
					await wait(1.5)
					if Gfx.touch and q[2] < 2: main.hud.tui._up(7, main.hud.tui.stick)
					J.call(q[1], false); var b: Vector3 = main.st.me.rot.inverse() * vel.call(); var c := b - a; print("TRIP      %s %s" % [q[0], c]); check(c.length() > .4, "%s pushes her: %.1f m/s" % [q[0], c.length()])
				await snap("pushed")
				for i in 3: D.B.hand.pressed.emit(); await wait(1.5)
			d0 = off.call(); most = d0; t9 = Net.now(); await wait(1.); check(not D.by_hand() and not D.flying(), "the pilot has her")
			while Net.now() - t9 < 300. and not D.moored(): most = maxf(most, off.call()); await get_tree().process_frame
			check(D.moored(), "made fast %.0f s after the last change, from %.0f m, at most %.0f m off" % [Net.now() - t9, d0, most]); check(big or most < d0 + 600., "no strange way"); await wait(1.); await snap("fast")
		"leave":                     # made fast, and simply told to go: off the berth first, then the drive
			await press(KEY_H); await until(func(): return main.hud.docking.busy(), 3.); await press(KEY_H); check(await until(func(): return main.hud.docking.moored(), 3.), "made fast"); var U: NavUI = main.hud.nav; await press(KEY_L); U._pick(["p", 3]); U._go(false); await press(KEY_J)
			check(await until(func(): return main.hud.docking.ph() == DockUI.LEAVE, 3.), "casts off by itself"); check(await until(func(): return md() == 2, 170.), "and is under way after %.0f s" % total)
		"shuttle":
			await press(KEY_H); await until(func(): return main.hud.docking.busy(), 3.); await press(KEY_H); check(await until(func(): return main.hud.docking.moored(), 3.), "lies off"); await wait(1.5); fr.clear(); await press(KEY_H); check(await until(func(): return main.ferry != null, 2.), "the shuttle")
			for j in 6: await wait(1.3); await snap("%d" % j)
			check(await until(func(): return main.inside.on and main.inside.port.size() > 0 and main.hud.visible, 9.), "ashore"); await wait(1.); await snap("lock"); fps("over")
			await wait(3.); await press(KEY_TAB); await wait(.8); check(not main.inside.on and not main.inside.away(), "home"); main.board_port(); await wait(1.); await press(KEY_H); await wait(.3); check(main.inside.on and main.ferry == null, "H skips the flight")
		"dock":
			main.look(Space.off(Space.systems[0].sites[0].p, nav().at) + Vector3(0, -2500, 0)); main.dist = 700 * main.U; await wait(1.5); await snap("harbour"); fps("harbour"); await press(KEY_H); await until(func(): return main.hud.docking.busy(), 3.); await press(KEY_H); check(await until(func(): return main.hud.berthb.visible, 3.), "made fast"); await wait(.3); main.hud.berthb.pressed.emit(); check(main.hud.dock.visible, "the yard opens"); main.hud.dock.choose([1, 1, 2, 1] if not big else [1, 2, 2, 3, 1, 3, 0, 1]); await wait(.5); await snap("yard"); main.hud.dock.launch.emit()
			check(await until(func(): return main.net.design.opt.map(func(x): return int(x)) == ([1, 1, 2, 1] if not big else [1, 2, 2, 3, 1, 3, 0, 1]), 4.), "refitted"); await wait(1.5); await snap("refitted"); check(main.ships.has(main.my_id), "our new ship is drawn")
	fin()

func price(n: String) -> void:                      ## what the drawn screens cost: the same view with and without them
	var v := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(v, true); var out := []
	for on in [true, false]:
		main.hud.visible = on; for i in 8: await get_tree().process_frame
		var g := []; var c := []
		for i in 40: await get_tree().process_frame; g.append(RenderingServer.viewport_get_measured_render_time_gpu(v)); c.append(RenderingServer.viewport_get_measured_render_time_cpu(v))
		g.sort(); c.sort(); out.append_array([g[20], c[20]])
	main.hud.visible = true; print("PRICE %-10s gpu %.2f / %.2f   draw cpu %.2f / %.2f ms (with / without)" % [n, out[0], out[2], out[1], out[3]])
