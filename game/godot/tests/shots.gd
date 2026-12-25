extends Node
## The camera by its keys: photo mode (O, Enter, Esc), riding a shot (U), the target view staying on a kill.   -- --shots OUTDIR PORT
var main: Node3D; var dir := ""; var bad := 0; var dead := -1; var rode := 0.
func check(ok: bool, s: String) -> void: print("SHOTS ", "ok   " if ok else "FAIL ", s); bad += int(not ok)
func wait(s: float) -> void: await get_tree().create_timer(s).timeout
func key(k: int) -> void:
	for d in [true, false]: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = d; Input.parse_input_event(e)
	await wait(.15)
func pic(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, n])
func until(f: Callable, s: float) -> bool:
	var t0 := Time.get_ticks_msec()
	while not f.call():
		if Time.get_ticks_msec() - t0 > s * 1000: return false
		await get_tree().process_frame
	return true
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--shots"); dir = a[i + 1]; main.pics = dir + "/saved"; await wait(1.)
	main.net.event.connect(func(e): if e.y == "killed" and e.o != main.net.me and Net.now() - main.held.get(int(e.o), -9.) < 2.: dead = int(e.o))
	main.play("127.0.0.1", "시험", true, 1, int(a[i + 2]), 1, "spine"); check(await until(func(): return main.st.size() and main.st.trk.size(), 15.), "in battle"); await wait(1.)
	await key(KEY_U); check(main.chase < 0, "nothing to ride yet, and it says so")
	await key(KEY_O); await wait(.4); check(main.photo and not main.hud.visible, "O hides the instruments"); await pic("s0_photo")
	var n0 := DirAccess.get_files_at(main.pics).size() if DirAccess.dir_exists_absolute(main.pics) else 0; await key(KEY_ENTER); await wait(1.2); var n := DirAccess.get_files_at(main.pics).size() if DirAccess.dir_exists_absolute(main.pics) else 0; n -= n0; check(n == 1, "Enter saves a photograph: %d" % n); await pic("s1_saved")
	await key(KEY_ESCAPE); await wait(.3); check(not main.photo and main.hud.visible and not main.hud.menu.visible, "Esc only leaves photo mode")
	await key(KEY_R); await key(KEY_P)
	check(await until(func(): return main.st.ms.any(func(g): return g[11] < 1) or main.st.pr.any(func(g): return g[7] == 1 and g[8] > 0), 40.), "the officer opens fire"); await key(KEY_U); check(main.chase >= 0, "U rides a shot"); await wait(.8); await pic("s2_ride"); var t0 := Time.get_ticks_msec()
	await until(func(): return main.chase < 0, 25.); check(main.chase < 0, "the ride ends by itself after %.1f s" % ((Time.get_ticks_msec() - t0) / 1000.)); await wait(.3); await pic("s3_after")
	check(await until(func(): return dead >= 0, 55.), "our target destroyed"); await wait(.7); check(int(main.shown().get("i", -1)) == dead, "the target view stays on the wreck: %s" % [main.st.trk.filter(func(k): return int(k.i) == dead).map(func(k): return k.keys())]); await pic("s4_kill")
	print("SHOTS DONE ", "PASSED" if bad == 0 else "FAILED %d" % bad); main.net.quit_server(); get_tree().quit(bad)
