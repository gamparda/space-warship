extends Node
## The destroyer and the sniper: how they look, and whether a captain can fly them.   -- --hulls DIR PORT 2|3 [look|fight]
var main: Node3D; var dir := ""; var bad := 0
func check(ok: bool, s: String) -> void: print("HULLS ", "ok   " if ok else "FAIL ", s); bad += int(not ok)
func wait(s: float) -> void: await get_tree().create_timer(s).timeout
func key(k: int) -> void:
	for d in [true, false]: var e := InputEventKey.new(); e.keycode = k as Key; e.physical_keycode = k as Key; e.pressed = d; Input.parse_input_event(e); await get_tree().process_frame
func price(n: String) -> void:                      ## what a frame costs the card (SHIP_GAUGE)
	var v := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(v, true); var g := []; await wait(.3)
	for i in 60: await get_tree().process_frame; g.append(RenderingServer.viewport_get_measured_render_time_gpu(v))
	g.sort(); print("PRICE %-12s gpu %.1f ms, the worst tenth %.1f" % [n, g[30], g[54]])
func pic(n: String) -> void:
	if OS.has_environment("SHIP_GAUGE"): await price(n)
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, n])
func until(f: Callable, s: float) -> bool:
	var t := Time.get_ticks_msec() + int(s * 1000)
	while Time.get_ticks_msec() < t:
		if f.call(): return true
		await get_tree().process_frame
	return false
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--hulls"); dir = a[i + 1]; var k := int(a[i + 3]); var n: String = "x%d_" % k; await wait(1.)
	if a.has("craft"): await craft(n); print("HULLS PASSED"); get_tree().quit(); return
	if a.has("ram"): await run_down(int(a[i + 2]), n); print("HULLS PASSED" if bad == 0 else "HULLS %d FAILED" % bad); get_tree().quit(bad); return
	if a.has("look"): await look(k, n); print("HULLS PASSED"); get_tree().quit(); return
	main.hud.open_page("함선"); var hb: Button = main.hud.hulls[Hud.KIND.find(k)]; hb.button_pressed = true; hb.pressed.emit(); await wait(1.6); await pic(n + "page"); check(main.title[k] != null and main.title[k].visible and main.hud.fitb.disabled, "the start screen shows it, nothing to refit")
	main.hud.menu.visible = false; main.hud.dock.open(k); await wait(.6); await pic(n + "yard"); check(main.hud.dock.cur.size() > 0 and not main.hud.dock.btn[0][0].is_visible_in_tree(), "the yard knows its numbers"); main.hud.dock.visible = false
	main.play("127.0.0.1", "시험", true, 3 if k == 2 else 1, int(a[i + 2]), k, "strike", main.hud.gear())
	check(await until(func(): return main.st.size() and main.st.trk.size() and main.ships.size(), 15.), "in battle"); if bad: get_tree().quit(1); return
	var v: ShipView = main.ships[main.my_id]; check(v.kind == k and main.net.kind(int(main.st.me.c)) == k, "flying class %d, camera at %.0f m" % [v.kind, main.dist]); await wait(1.5); await pic(n + "bridge_off")
	await key(KEY_R); await until(func(): return main.st.trk.any(func(t): return t.l >= 2), 15.); await key(KEY_T); check(await until(func(): return main.target().get("l", 0) >= 3, 45.), "an enemy in sight, %.0f km" % (main.target().get("pos", Vector3.ZERO).length() / 1000.)); if k == 2: await key(KEY_X)
	if k == 2:
		await wait(4.); var g0: float = main.st.me.g; await key(KEY_8); await wait(1.2); var g1: float = main.st.me.g; await pic(n + "dash"); check(g1 > g0 * 2., "the dash: %.1f g, then %.1f g" % [g0, g1]); check(not main.net.has("spinal") and main.hud.btn.dash.visible and main.hud.btn.spinal.visible, "its buttons")
		await until(func(): return main.target().get("l", 0) >= 2, 20.); await key(KEY_ENTER); check(await until(func(): return main.st.ms.any(func(q): return q[11] > 0), 10.), "torpedoes away"); await wait(.5); await pic(n + "torp")
	elif k == 4: await wings(n)
	elif k > 4: await small(k, n)
	else:
		check(await until(func(): return main.st.me.gerr >= 0 and main.st.me.gerr < .0006, 60.), "the bow is on the target"); await key(KEY_ENTER); check(await until(func(): return main.st.me.spool > 0, 3.), "charging"); await wait(7.); await pic(n + "charge")
		check(await until(func(): return main.st.me.dark > 0, 15.), "fired"); await pic(n + "shot"); check(main.st.me.dark > 9., "%.0f s in the dark" % main.st.me.dark)
	await wait(1.); await key(KEY_TAB); await wait(2.); await pic(n + "inside"); check(main.inside.on, "on its bridge"); await key(KEY_TAB); await wait(1.)
	var foe := {}; for t in main.st.trk: if t.has("rot"): foe = t
	if foe.size() and k != 4: var w: ShipView = main.ships.get(int(foe.i)); check(w != null and w.kind > 1 and w.known.has("livery"), "the enemy flies one too, in its own colours")
	check(await until(func(): return not main.st.me.alive or main.net.masks.get(main.my_id, {}).get("ver", 0) > 0, 45.), "they hit back"); await wait(1.); await pic(n + "hurt")
	print("HULLS PASSED" if bad == 0 else "HULLS %d FAILED" % bad); get_tree().quit(bad)
func run_down(port: int, n: String) -> void:          ## the ram, flown by hand, against a cruiser
	main.hud.menu.visible = false; main.play("127.0.0.1", "시험", true, 1, port, 13, "cruiser", main.hud.gear()); var hit := []
	main.net.event.connect(func(e): if e.y == "hit" and int(e.get("sp", 0)) == 5 and e.f == main.net.me: hit.append(e))
	check(await until(func(): return main.st.size() and main.st.trk.size() and main.ships.size(), 15.), "in battle"); main.net.send("radar 1"); main.net.send("free 1")
	await until(func(): return main.st.trk.any(func(t): return t.l >= 2), 20.); var big := -1; var far := 0.; var t0 := Time.get_ticks_msec(); var shot := false
	while hit.is_empty() and main.st.me.alive and Time.get_ticks_msec() - t0 < 150000:
		for t in main.st.trk: if t.l >= 2 and big < 0: big = int(t.i); main.net.send("target %d" % big); main.act("match")
		if big >= 0:
			var at: Vector3 = main.target().get("pos", Vector3.ZERO); far = at.length(); if far < 9000. and not shot: shot = true; await pic(n + "ram_in")
		await wait(.1)
	check(hit.size() > 0, "ran into it after %.0f s (last %.1f km, alive %s)" % [(Time.get_ticks_msec() - t0) / 1000., far / 1000., main.st.me.alive]); await pic(n + "ram_a"); await wait(.25); await pic(n + "ram_b"); await wait(2.); await pic(n + "ram_c")

func look(k: int, n: String) -> void:
	main.set_process(false); main.hud.visible = false; main.show_title(k); var v: ShipView = main.title[k]; var L: float = ShipView.LEN[k]; var m := []; for d in v.D.mods: m.append([1., 1])
	var s := {alive = 1, thr = 0., mods = m, tur = v.turrets.map(func(_t): return [.35, .12]), heat = .1}
	for q in [["a", Vector3(.8, .35, .8), .95, 0.], ["b", Vector3(-.8, .4, .7), .95, 1.], ["c", Vector3(.05, 1., .02), 1.1, .5], ["d", Vector3(.25, .30, .5), .42, 0.], ["e", Vector3(-.55, .25, .30), .55, .7], ["f", Vector3(.1, -.4, 1.), 1., 0.]]:
		var d: Vector3 = q[1].normalized() * L * q[2]; var at := Vector3(L * (.0 if q[2] > .6 else -.1 if q[0] == "d" else -.28), 0, 0); main.cam.look_at_from_position(at + d, at, Vector3.UP if q[0] != "c" else Vector3.FORWARD); main.fx.cam_pos = main.cam.position; s.thr = q[3]
		for i in 25: v.update(.016, s, d.length()); await get_tree().process_frame
		await pic(n + "look_" + q[0])
	v.hostile(); for i in v.alive.size(): var p := v.cell_pos(i); if v.alive[i] and p.distance_to(Vector3(L * .1, L * .04, L * .05)) < L * .07: v.alive[i] = 0; v._pierce(i); for j in v.tab.near.get(i, []): v.bytes[j % v.nz][((j / v.nz) % v.ny * v.nx + j / (v.nz * v.ny)) * 2] = 0; v.dirty[j % v.nz] = 1; v.hot[j] = 1.
	v._send(); var gone := []; for i in v.alive.size(): if v.tab.base[i] and not v.alive[i]: gone.append(i)
	v._guts(gone); var d1 := Vector3(.35, .35, .7).normalized() * L * .5; main.cam.look_at_from_position(Vector3(L * .1, 0, 0) + d1, Vector3(L * .1, 0, 0)); for i in 40: v.update(.016, s, d1.length()); await get_tree().process_frame
	await pic(n + "look_g")

func near_craft(side: int) -> Array:                 ## the one closest to the camera's ship: [place, id]
	var best := []; for g in main.st.get("cr", []): if int(g[10]) == side: var p := Net.g([g[1], g[2], g[3]]); if best.is_empty() or p.length() < best[0].length(): best = [p, int(g[0])]
	return best
func shoot(n: String, side: int, far: float, back := Vector3(-.8, .35, .55)) -> void:          ## a picture from beside one of the craft, the ship's own camera held still
	var c := near_craft(side); if c.is_empty(): print("HULLS no craft for ", n); return
	var k: Camera3D = Camera3D.new(); k.far = main.cam.far; k.near = 1.; k.fov = 50; k.environment = main.cam.environment; k.attributes = main.cam.attributes; main.add_child(k); main.hud.visible = false
	for i in 12:
		var id: int = c[1]; for g in main.st.cr: if int(g[0]) == id: var B := Basis(main.flock.seen[id][0]) if main.flock.seen.has(id) else Basis(); var p: Vector3 = Net.g([g[1], g[2], g[3]]) + (Net.g([g[4], g[5], g[6]]) - main.st.me.vel) * main.st.dt; k.look_at_from_position(p + B * back.normalized() * far, p, B.y); k.current = true
		await get_tree().process_frame
	await pic(n); main.cam.current = true; k.queue_free(); main.hud.visible = true
func wings(n: String) -> void:
	check(main.net.has("wing") and main.hud.btn.wing.visible and not main.net.has("spinal") and not main.hud.btn.spinal.visible, "craft instead of a great gun"); await key(KEY_9); check(await until(func(): return main.st.cr.size() >= 3, 10.), "launching")
	await wait(1.2); await shoot(n + "launch", 1, 60.); main.dist = 1900.; await wait(3.); await pic(n + "swarm"); check(await until(func(): return main.st.me.out >= 20, 25.), "%d outside, %d ready" % [main.st.me.out, main.st.me.rdy]); check(main.flock.mm.visible_instance_count >= 20, "%d drawn" % main.flock.mm.visible_instance_count)
	check(await until(func(): return main.st.cr.any(func(g): return int(g[10]) == 1 and int(g[12]) > 0) or main.st.ms.size() > 0, 90.), "they attack"); await wait(1.); await shoot(n + "attack", 1, 45.); await pic(n + "attack_hud"); var fps := Engine.get_frames_per_second(); print("HULLS fps ", fps)
	await key(KEY_9); check(await until(func(): return int(main.st.me.wing) == 2, 3.), "now they guard"); await wait(12.); await shoot(n + "guard", 1, 80., Vector3(-1, .3, .2)); await key(KEY_9); await key(KEY_9); check(await until(func(): return int(main.st.me.wing) == 0, 3.), "called home")
	check(await until(func(): return main.st.me.out <= 6, 80.), "%d still out" % main.st.me.out); await shoot(n + "home", 1, 90., Vector3(-1, .25, .1))
func craft(n: String) -> void:                       ## one of the craft by itself, in the light
	main.set_process(false); main.hud.visible = false; for t in main.title: if t: t.visible = false
	var st := {me = {vel = Vector3.ZERO, rot = Basis()}, dt = 0., cr = [[5, 0., 0., 0., 0., 0., 0., 1., 0., 0., 1, 1., 0], [6, -30., 6., 22., 0., 0., 0., 1., 0., 0., 1, 1., 0], [7, -34., -5., -20., 0., 0., 0., 1., 0., 0., 2, .0, 0]]}
	for q in [["a", Vector3(12, 7, 14)], ["b", Vector3(-22, 6, 13)], ["c", Vector3(1, 24, 1)], ["d", Vector3(60, 30, 120)]]:
		main.cam.near = .5; main.cam.look_at_from_position(q[1], Vector3.ZERO); main.fx.cam_pos = q[1]
		for i in 20: main.flock.update(st, .016, {}, float(i), main.fx); main.fx._draw_trails(.016, Vector3.ZERO, float(i)); await get_tree().process_frame
		await pic(n + "craft_" + q[0])
func small(k: int, n: String) -> void:                       ## the six little ones: every weapon they have goes off
	if main.net.has("mis"): await until(func(): return main.target().get("l", 0) >= 3, 30.); await key(KEY_M); check(await until(func(): return main.st.ms.size() > 0, 12.), "missiles away"); await wait(.6); await pic(n + "mis")
	if main.net.has("spinal"): check(await until(func(): return main.st.me.gerr >= 0 and main.st.me.gerr < .001, 60.), "the bow is on the target"); check(k != 29 or await until(func(): return "+" in main.hud.btn.spinal.word, 20.), "gun button: " + main.hud.btn.spinal.word); await key(KEY_ENTER); check(await until(func(): return main.st.me.dark > 0, 12.), "the gun has fired"); await pic(n + "shot")
	if main.net.has("dash"): await until(func(): return main.st.me.dark <= 0, 9.); await key(KEY_8); await wait(1.2); check(main.st.me.g > 25., "the dash: %.0f g" % main.st.me.g); await pic(n + "dash")
	await key(KEY_G); await wait(8.); await pic(n + "fight"); check(main.st.me.alive == 1 or main.st.me.alive == true, "still there")
