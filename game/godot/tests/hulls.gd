extends Node
## The destroyer and the sniper: how they look, and whether a captain can fly them.   -- --hulls DIR PORT 2|3 [look|fight]
var main: Node3D; var dir := ""; var bad := 0
func check(ok: bool, s: String) -> void: print("HULLS ", "ok   " if ok else "FAIL ", s); bad += int(not ok)
func wait(s: float) -> void: await get_tree().create_timer(s).timeout
func key(k: int) -> void:
	for d in [true, false]: var e := InputEventKey.new(); e.keycode = k as Key; e.physical_keycode = k as Key; e.pressed = d; Input.parse_input_event(e); await get_tree().process_frame
func pic(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, n])
func until(f: Callable, s: float) -> bool:
	var t := Time.get_ticks_msec() + int(s * 1000)
	while Time.get_ticks_msec() < t:
		if f.call(): return true
		await get_tree().process_frame
	return false
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--hulls"); dir = a[i + 1]; var k := int(a[i + 3]); var n: String = "x%d_" % k; await wait(1.)
	if a.has("look"): await look(k, n); print("HULLS PASSED"); get_tree().quit(); return
	main.hud.open_page("함선"); var hb: Button = main.hud.hulls[Hud.KIND.find(k)]; hb.button_pressed = true; hb.pressed.emit(); await wait(1.6); await pic(n + "page"); check(main.title[k] != null and main.title[k].visible and main.hud.fitb.disabled, "the start screen shows it, nothing to refit")
	main.hud.menu.visible = false; main.hud.dock.open(k); await wait(.6); await pic(n + "yard"); check(main.hud.dock.cur.size() > 0 and not main.hud.dock.btn[0][0].is_visible_in_tree(), "the yard knows its numbers"); main.hud.dock.visible = false
	main.play("127.0.0.1", "시험", true, 3 if k == 2 else 1, int(a[i + 2]), k, "strike", main.hud.gear())
	check(await until(func(): return main.st.size() and main.st.trk.size() and main.ships.size(), 15.), "in battle"); if bad: get_tree().quit(1); return
	var v: ShipView = main.ships[main.my_id]; check(v.kind == k and int(main.st.me.c) == k, "flying class %d, camera at %.0f m" % [v.kind, main.dist]); await wait(1.5); await pic(n + "bridge_off")
	await key(KEY_R); await until(func(): return main.st.trk.any(func(t): return t.l >= 2), 15.); await key(KEY_T); check(await until(func(): return main.target().get("l", 0) >= 3, 45.), "an enemy in sight, %.0f km" % (main.target().get("pos", Vector3.ZERO).length() / 1000.)); if k == 2: await key(KEY_X)
	if k == 2:
		await wait(4.); var g0: float = main.st.me.g; await key(KEY_8); await wait(1.2); var g1: float = main.st.me.g; await pic(n + "dash"); check(g1 > g0 * 2., "the dash: %.1f g, then %.1f g" % [g0, g1]); check(not main.net.has("spinal") and main.hud.btn.dash.visible and main.hud.btn.spinal.visible, "its buttons")
		await until(func(): return main.target().get("l", 0) >= 2, 20.); await key(KEY_ENTER); check(await until(func(): return main.st.ms.any(func(q): return q[11] > 0), 10.), "torpedoes away"); await wait(.5); await pic(n + "torp")
	else:
		check(await until(func(): return main.st.me.gerr >= 0 and main.st.me.gerr < .0006, 60.), "the bow is on the target"); await key(KEY_ENTER); check(await until(func(): return main.st.me.spool > 0, 3.), "charging"); await wait(7.); await pic(n + "charge")
		check(await until(func(): return main.st.me.dark > 0, 15.), "fired"); await pic(n + "shot"); check(main.st.me.dark > 9., "%.0f s in the dark" % main.st.me.dark)
	await wait(1.); await key(KEY_TAB); await wait(2.); await pic(n + "inside"); check(main.inside.on, "on its bridge"); await key(KEY_TAB); await wait(1.)
	var foe := {}; for t in main.st.trk: if t.has("rot"): foe = t
	if foe.size(): var w: ShipView = main.ships.get(int(foe.i)); check(w != null and w.kind in [2, 3] and w.known.has("livery"), "the enemy flies one too, in its own colours")
	check(await until(func(): return not main.st.me.alive or main.net.masks.get(main.my_id, {}).get("ver", 0) > 0, 45.), "they hit back"); await wait(1.); await pic(n + "hurt")
	print("HULLS PASSED" if bad == 0 else "HULLS %d FAILED" % bad); get_tree().quit(bad)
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
