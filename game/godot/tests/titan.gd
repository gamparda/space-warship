extends Node
## Flies the 8 km ship against cruisers by itself, uses every system, saves pictures.  godot --path game/godot -- --titan OUTDIR PORT
var main: Node; var t := 0.; var out := ""; var step := 0; var fr: Array[float] = []; var shot := {}; var ev := {}; var port := 8090; var total := 0.; var peak := 0.; var pre := ""
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--titan"); out = a[i + 1]; port = int(a[i + 2]); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	main.net.event.connect(func(e):
		ev[e.y] = ev.get(e.y, 0) + 1
		if e.y == "fire" and e.f == main.net.me and ev.fire == 3: get_tree().create_timer(.06).timeout.connect(snap.bind("t4_battery"))
		if e.y == "spinal" and e.f == main.net.me: get_tree().create_timer(.09).timeout.connect(snap.bind("t9_spinal")))
func snap(n: String) -> void:
	if shot.has(n): return
	shot[n] = true; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out + "/" + pre + n + ".png"); print("SHOT ", n, " t=%.1f" % total)
func stats(n: String) -> void:
	if fr.is_empty(): return
	var s := fr.duplicate(); s.sort(); var sum := 0.; for x in s: sum += x
	print("FPS %s avg %.0f, slowest 1%% %.0f, worst %.1f ms, tris %d, draws %d" % [n, s.size() / sum, 1. / s[int(s.size() * .99)], s[-1] * 1000, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)]); fr.clear()
func go(n: int) -> void: step = n; t = 0
func _process(dt: float) -> void:
	t += dt; total += dt
	if t > .5: fr.append(dt)
	if total > 105: print("TITAN FAIL timeout at step ", step); main.net.quit_server(); get_tree().quit(1); return
	if step == 0 and t > 2: snap("t0_title"); stats("title"); var duel := OS.get_cmdline_user_args().has("duel"); pre = "u" if duel else ""; main.play("127.0.0.1", "시험", true, 1 if duel else 5, port, 1, "titan" if duel else "spine"); go(1)
	if main.st.is_empty(): return
	var m: Dictionary = main.st.me; var g: Dictionary = main.target(); peak = maxf(peak, m.heat)
	match step:
		1: if main.st.trk.size(): main.act("radar"); main.act("oracle"); go(2)
		2: if t > 5: main.act("target"); main.act("look"); main.act("full"); go(3)
		3: if t > 1.5: main.yaw += 2.2; main.pitch = -.3; snap("t1_flight"); stats("flight"); go(4)
		4:
			if t > .5 and g.get("l", 0) >= 3 and m.mrl <= 0: main.act("missile"); main.act("free"); go(5)
			elif t > 18: print("TITAN no lock"); go(5)
		5: if t > 2.5: snap("t2_missiles"); main.act("field"); go(6)
		6: if t > 3.5: main.yaw -= .8; snap("t3_field"); stats("field"); main.act("look"); go(7)
		7: if t > 6: snap("t5_battle"); stats("battle"); main.act("phantom"); go(8)
		8: if t > 9: main.dist = 26000; go(9)
		9: if t > 3: snap("t6_phantoms"); stats("phantoms"); main.dist = 9000; main.act("inertia"); main.look(Vector3(m.rot * Vector3(-.6, .2, .7))); main.act("aim"); go(10)
		10: if t > 4: main.pitch = .35; snap("t7_inertia"); stats("inertia"); go(11)
		11: if t > 6: main.act("inertia"); main.act("nano"); main.act("target"); go(12)
		12: if t > 7: snap("t8_nano"); main.act("free"); main.act("spinal"); go(13)
		13: if t > 6: snap("t9_charge"); go(14)
		14: if t > 5: snap("t10_after"); stats("late"); print("TITAN DONE events ", ev, " peak heat %.2f" % peak); go(15)
		15: if t > .6: main.net.quit_server(); get_tree().quit()
