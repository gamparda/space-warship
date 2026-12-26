extends Node
## A battle of fleets with the real server, the real screens and the real scenery: pictures, orders by key and what a frame costs.
##   SHIP_AT="SYS SITE" SHIP_SAVES=DIR SHIP_KEY=KEY SHIP_RULE=0..5 ... -- --warplay OUTDIR PORT PLACE NAME SECONDS          (test_war_net.mjs leaves fleet.sav and fleet.txt; the file is to be called KEYc.sav)
var main: Node3D; var dir := ""; var ok := true; var name_ := ""
func check(c: bool, s: String) -> void: ok = ok and c; print("PLAY %s %s" % ["ok  " if c else "FAIL", s])
func wait(t: float) -> void: await get_tree().create_timer(t).timeout
func until(f: Callable, s: float) -> bool:
	var u := Time.get_ticks_msec()
	while Time.get_ticks_msec() - u < s * 1000:
		if f.call(): return true
		await get_tree().process_frame
	return false
func tap(k: int) -> void:
	for d in [true, false]: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = d; Input.parse_input_event(e); await get_tree().process_frame
func snap(n: String) -> void: await RenderingServer.frame_post_draw; main.get_viewport().get_texture().get_image().save_jpg("%s/%s_%s.jpg" % [dir, name_, n], .88)
func bt() -> Dictionary: return main.st.get("bt2", {})
func cost(s: float) -> void:
	var v := main.get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(v, true); var L := []; var G := []; var u := Time.get_ticks_msec(); var last := Time.get_ticks_usec()
	while Time.get_ticks_msec() - u < s * 1000: await get_tree().process_frame; var n := Time.get_ticks_usec(); L.append((n - last) / 1000.); last = n; G.append(RenderingServer.viewport_get_measured_render_time_gpu(v))
	L.sort(); G.sort(); print("PLAY cost %s: script %.1f ms, frame %.1f ms (1%% worst %.1f), gpu %.1f, ships %d, %s %s" % [name_, Performance.get_monitor(Performance.TIME_PROCESS) * 1000., L[L.size() / 2], L[int(L.size() * .99)], G[G.size() / 2], bt().get("S", []).size(), Gfx.level, RenderingServer.get_video_adapter_name()])
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--warplay"); dir = a[i + 1]; name_ = a[i + 4]; main.net.unbound = false; main.play.call_deferred("127.0.0.1", "시험", true, 0, int(a[i + 2]), 0, "spine", [0, 0, 0, 0], "on")
	check(await until(func(): return main.st.size() > 0 and main.hud.warui.war.no >= 0, 20.), "back in the campaign"); await wait(2.); if main.hud.letter.visible: main.hud.letter.close()
	if main.home_: await snap("base")
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0; await tap(KEY_F4); await wait(.8); await snap("map"); await tap(KEY_F4); check(not main.hud.warui.shown, "F4 closes it too"); main.net.send("war go 3 " + a[i + 3])
	check(await until(func(): return bt().get("Q", []).size() > 0, 30.), "the battle has begun"); await wait(4.); if main.hud.letter.visible: main.hud.letter.close()
	check(main.arena != null and main.arena.rule == int(bt().ru), "with its scenery"); await snap("start"); await tap(KEY_F3); await wait(1.2); check(main.hud.fleet.shown, "F3 shows it"); await snap("chart"); await tap(KEY_F3); await wait(float(a[i + 5]) * .5); await snap("mid"); await cost(8.); await wait(float(a[i + 5]) * .5); await snap("late")
	print("PLAY DONE ", "PASSED" if ok else "FAILED"); main.net.quit_server(); get_tree().quit(0 if ok else 1)
