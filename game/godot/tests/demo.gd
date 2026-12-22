extends Node
## Plays one fight by itself and saves pictures.  godot --path game/godot -- --demo OUTDIR PORT
var main: Node; var t := 0.; var out := ""; var step := 0; var fr: Array[float] = []; var fired := false; var shot := {}; var hits := 0; var port := 8080; var total := 0.
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--demo"); out = a[i + 1]; port = int(a[i + 2]); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	main.net.event.connect(func(e): 
		if e.y == "hit": hits += 1
		if e.y == "spinal" and e.f == main.net.me: get_tree().create_timer(.07).timeout.connect(snap.bind("4_fire")))
func snap(n: String) -> void:
	if shot.has(n): return
	shot[n] = true; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out + "/" + n + ".png"); print("SHOT ", n, " t=%.1f" % t)
func stats(n: String) -> void:
	if fr.is_empty(): return
	var s := fr.duplicate(); s.sort(); var sum := 0.; for x in s: sum += x
	print("FPS %s avg %.0f, slowest 1%% %.0f, worst %.1f ms, tris %d, draws %d" % [n, s.size() / sum, 1. / s[int(s.size() * .99)], s[-1] * 1000, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)]); fr.clear()
func _process(dt: float) -> void:
	t += dt
	if t > 1: fr.append(dt)
	if step == 0 and t > 3: snap("0_title"); stats("title"); main.play("127.0.0.1", "시험", true, 1, port, 0, "spine"); step = 1; t = 0
	if not main.started: if t > 12: print("DEMO FAIL no connection"); get_tree().quit(1); return
	total += dt
	if total > 80: print("DEMO FAIL timeout at step ", step); main.net.quit_server(); get_tree().quit(1); return
	if main.st.is_empty(): return
	var m: Dictionary = main.st.me; var g: Dictionary = main.target()
	match step:
		1: if main.st.trk.size(): main.act("radar"); main.act("target"); step = 2; t = 0
		2: if t > 2: main.dist = 230; main.yaw += .9; main.pitch = -.35; main.dist_now = 230; fr.clear(); step = 3; t = 0
		3: if t > 1.5: main.act("free"); snap("1_close"); step = 4; t = 0
		4: if t > 8: snap("2_guns"); stats("close"); main.dist = 520; main.act("look"); main.act("free"); step = 5; t = 0
		5:
			if g.has("mods") and m.gerr >= 0 and m.gerr < 3e-4 and m.e > .85: main.act("spinal"); step = 6; t = 0
			elif t > 30: print("DEMO no spinal solution"); step = 6; t = 0
		6: if t > 2.6: snap("3_charge"); step = 7; t = 0
		7:
			if m.dark > 0 and t > .1: main.act("free"); step = 8; t = 0
			elif t > 3: print("DEMO no shot"); step = 8; t = 0
		8: if t > 9: snap("5_target"); for i in 5: main.act("up"); step = 9; t = 0
		9: if t > 6: main.look(Vector3(m.rot * Vector3(.8, -.2, .55))); snap("6_thrust"); step = 10; t = 0
		10: if t > 1.5: main.dist = 330; snap("7_side"); step = 11; t = 0
		11: if t > 8: main.pitch = .3; snap("8_battle"); stats("battle"); step = 12; t = 0
		12: if t > 1: snap("9_damage"); print("DEMO DONE hits %d, own cells lost %d" % [hits, main.ships[main.net.me].D.cells.to_ascii_buffer().size() - main.ships[main.net.me].D.cells.count("a") - main.ships[main.net.me].alive.count(1)]); step = 13; t = 0
		13: if t > 1: main.net.quit_server(); get_tree().quit()
