extends Node
## Over to a ruin with the real server and the real keys, everything there found, and pictures of it.   SHIP_AT="925 1" … -- --ruin OUTDIR PORT
var main: Node3D; var dir := ""; var ok := true
func check(c: bool, s: String) -> void: ok = ok and c; print("RUIN %s %s" % ["ok  " if c else "FAIL", s])
func wait(t: float) -> void: await get_tree().create_timer(t).timeout
func until(f: Callable, s: float) -> bool:
	var u := Time.get_ticks_msec()
	while Time.get_ticks_msec() - u < s * 1000:
		if f.call(): return true
		await get_tree().process_frame
	return false
func tap(k: int) -> void:
	for d in [true, false]: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = d; Input.parse_input_event(e); await get_tree().process_frame
func snap(n: String) -> void: await RenderingServer.frame_post_draw; main.get_viewport().get_texture().get_image().save_jpg("%s/%s.jpg" % [dir, n], .88)
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--ruin"); dir = a[i + 1]; main.play.call_deferred("127.0.0.1", "시험", true, 0, int(a[i + 2]), 0, "spine", [0, 0, 0, 0], "new")
	check(await until(func(): return main.st.size() > 0 and main.st.get("nav", {}).has("rn"), 20.), "a ruin is in reach"); await wait(1.5); if main.hud.letter.visible: main.hud.letter.close()
	var id := int(main.st.nav.rn[0]); var n := "%d" % id; await snap(n + "_out"); await tap(KEY_H); await wait(.5); if main.ferry: await wait(1.); await snap(n + "_boat"); await tap(KEY_H)
	check(await until(func(): return main.inside.hulk.has("ruin") and main.inside.on and main.inside.visit and main.inside.visit.press >= 1., 30.), "aboard"); await wait(1.5); var I: Interior = main.inside; var V: Node = I.visit
	print("RUIN room %s, places from the room: %s" % [V.door, not V.case_]); await snap(n + "_in")
	for k in V.spots.size():
		var p: Vector3 = V.spots[k].p; var from := Vector3(p.x, 0, p.z); I.pos = from + (Vector3(0, 0, -1.1) if p.z > 2. else Vector3(.8, 0, .3)); I.yaw = atan2(-(p.z - I.pos.z), p.x - I.pos.x); I.pitch = -.35; await wait(.3); var h: Array = V.at_hand(); check(h.size() and h[0] == "loot" and h[1] == k, "%s can be reached" % Ruin.TEXT[id][k][0])
		if h.size(): V.use(h); check(await until(func(): return V.has(h[1]), 3.), "   and is found")
		await wait(1.7); await snap("%s_%d" % [n, k])
	check(V.mask == Ruin.ALL, "all five"); main.inside.leave(); check(await until(func(): return not main.inside.hulk.has("ruin"), 8.), "home again"); await wait(1.); await tap(KEY_F6); await wait(.8); check(main.hud.almanac.visible, "the log opens"); await snap(n + "_log"); await tap(KEY_F6); check(not main.hud.almanac.visible, "and shuts")
	print("RUIN DONE ", "PASSED" if ok else "FAILED"); main.net.quit_server(); get_tree().quit(0 if ok else 1)
