extends Node
## The wash room of deck 3.   -- --wc OUTDIR PORT walk|look|speed [names...]
## walk: from the corridor to a basin, a stall and back with real keys; look: photographs; speed: time per picture there and on the bridge.
var main: Node3D; var dir := ""; var ok := true; var held := {}
const FORCE := {hot = 0, dark = 0., dgr = [], spool = 0., e = .9, heat = .3, hurt = 0.}
const VIEWS := [["pass", Vector3(-9.4, 0, 3.3), -PI / 2, -.05, {}], ["door", Vector3(-9.6, 0, 9.6), -1.15, -.05, {}], ["room", Vector3(-7.7, 0, 12.3), .22, -.12, {}], ["east", Vector3(2.4, 0, 12.3), PI - .25, -.12, {}], ["basin", Vector3(-4.9, 0, 10.75), 1.25, -.5, {}], ["mirror", Vector3(-3.0, 0, 11.2), PI / 2, -.08, {}], ["stall", Vector3(-4.9, 0, 12.35), -PI / 2, -.5, {}], ["wide", Vector3(-1.0, 0, 12.3), -.62, -.35, {open = 4}], ["store", Vector3(1.9, 0, 11.9), -1.15, -.3, {}], ["dry", Vector3(1.2, 0, 11.4), 1.45, -.15, {}], ["bench", Vector3(.6, 0, 11.7), .12, -.3, {}],
	["alarm", Vector3(-7.7, 0, 12.3), .22, -.12, {hot = 1}], ["dark", Vector3(-7.7, 0, 12.3), .22, -.12, {dark = 9.}], ["hurt", Vector3(-.6, 0, 12.1), 2.75, -.12, {hurt = .75}], ["far_door", Vector3(-9.4, 0, 9.9), -PI / 2, 0., {}], ["hatch", Vector3(-8.6, 0, 0.6), -2.15, -.05, {}]]
func check(c: bool, s: String) -> void: ok = ok and c; print("WC %s %s" % ["ok  " if c else "FAIL", s])
func key(k: int, down: bool) -> void:
	if held.get(k, false) == down: return
	held[k] = down; var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = down; Input.parse_input_event(e)
func tap(k: int) -> void: key(k, true); key(k, false); await wait(.15)
func wait(s: float) -> void: await get_tree().create_timer(s).timeout
func snap(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, n])
func pose(p: Vector3, yaw: float, pitch: float) -> void: var I: Interior = main.inside; I.seated = false; I.seat_k = 0.; I.pos = p; I.yaw = yaw; I.pitch = pitch; I.vel = Vector3.ZERO
func go(to: Vector2) -> void:                             ## on foot, straight there
	var I: Interior = main.inside; var u := Time.get_ticks_msec()
	while Time.get_ticks_msec() - u < 9000:
		var d := to - Vector2(I.pos.x, I.pos.z); if d.length() < .22: break
		I.yaw = lerp_angle(I.yaw, atan2(-d.y, d.x), .3); key(KEY_W, true); await get_tree().process_frame
	key(KEY_W, false); await wait(.25); var off := (to - Vector2(I.pos.x, I.pos.z)).length(); check(off < .5, "walks to %s (%.2f m off)" % [to, off])
func face(yaw: float) -> void: main.inside.yaw = yaw; main.inside.pitch = -.3; await wait(.1)
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--wc"); dir = a[i + 1]; var what := a[i + 3]; var only: Array = Array(a.slice(i + 4)).filter(func(x): return not x.begins_with("--")); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	main.play.call_deferred("127.0.0.1", "시험", true, 0, int(a[i + 2]), 1, "spine", [0, 0, 0, 0], "new")
	while main.st.is_empty(): await get_tree().process_frame
	await wait(2.); main.inside.enter(); main.inside.force = FORCE.duplicate(); await wait(1.2); var I: Interior = main.inside; var w: Node3D = I.wc
	if what == "walk":
		pose(Vector3(-6., 0, 0), PI, 0.); await go(Vector2(-9.44, .4)); await go(Vector2(-9.44, 3.4)); check(w.inner.visible, "the side door opened"); await go(Vector2(-9.4, 7.)); await wait(.6); check(I.decks.lit.is_empty(), "the passages are not drawn from here"); await go(Vector2(-9.2, 12.)); await go(Vector2(-7.4, 12.)); check(I.room() == "wc", "inside")
		await go(Vector2(-4.47, 10.35)); await face(PI / 2); check(w.text() == "E 물 틀기", "at a basin: %s" % w.text()); await tap(KEY_E); await wait(.6); check(w.taps[1].k > .9 and w.rush.playing, "water runs"); await snap("w_tap"); await tap(KEY_E); await wait(.5); check(w.taps[1].k < .1, "and stops")
		await tap(KEY_E); await go(Vector2(-3.6, 12.1)); await wait(1.4); check(w.taps[1].k < .1, "stops by itself when nobody is there")
		await face(-PI / 2); check(w.text() == "E 문 열기", "at a stall: %s" % w.text()); var z0 := I.pos.z; key(KEY_W, true); await wait(1.); key(KEY_W, false); check(I.pos.z < 12.95, "a shut door stops (%.2f)" % I.pos.z); I.pos.z = z0; await tap(KEY_E); await wait(.9); await go(Vector2(-3.6, 13.5)); await face(-PI / 2); check(w.text() == "E 물 내리기", "at the toilet: %s" % w.text()); await tap(KEY_E); check(w.flush.playing, "it flushes"); await snap("w_flush")
		await face(PI / 2); check(w.text() == "E 문 닫기", "can shut the door: %s" % w.text()); await tap(KEY_E); await wait(.9); check(not I.can(Vector3(-3.6, 0, 13.0)), "shut in"); await snap("w_shut"); await tap(KEY_E); await wait(.9); await go(Vector2(-3.6, 12.2))
		await go(Vector2(-2.3, 12.)); await face(-PI / 2); check(w.text() == "E 노크하기", "one is taken: %s" % w.text()); await tap(KEY_E); await wait(1.2); check(I.words_t > 0, "somebody answers"); await snap("w_knock")
		await go(Vector2(-.0, 12.3)); await go(Vector2(-7.4, 12.)); await go(Vector2(-9.2, 12.)); await go(Vector2(-9.44, 3.4)); await go(Vector2(-9.44, .3)); await wait(1.2); check(not w.inner.visible, "nothing of it is drawn from the corridor"); await go(Vector2(-6., 0.)); check(I.room() == "deck", "back")
	elif what == "look":
		I.over.visible = false; main.hud.visible = false
		for v in VIEWS:
			if only.size() and not v[0] in only: continue
			I.force = FORCE.merged(v[4], true); for k in 5: w.stalls[k].want = k == 1 or k == v[4].get("open", -1)
			pose(v[1], v[2], v[3]); w.wet = 0. if v[0] != "hurt" else .9
			if v[0] == "basin": w.taps[1].t = 9.
			for k in 45 if v[4].is_empty() or v[4].has("open") else 160: pose(v[1], v[2], v[3]); await get_tree().process_frame
			await snap(v[0])
	else:
		for v in [["bridge", Vector3(3.2, 0, 0), 0.], ["corridor", Vector3(-12, 0, 0), 0.], ["passage", Vector3(-9.4, 0, 3.3), -PI / 2], ["wash room", Vector3(-7.7, 0, 12.3), .22], ["at the mirror", Vector3(-3.0, 0, 11.0), PI / 2]]:
			pose(v[1], v[2], -.1); await wait(1.5); RenderingServer.viewport_set_measure_render_time(I.vp.get_viewport_rid(), true); if w.mvp: RenderingServer.viewport_set_measure_render_time(w.mvp.get_viewport_rid(), true)
			var u := Time.get_ticks_usec(); var n := 0; var g := 0.; var g2 := 0.
			while Time.get_ticks_usec() - u < 5000000: pose(v[1], v[2], -.1); await get_tree().process_frame; n += 1; g += RenderingServer.viewport_get_measured_render_time_gpu(I.vp.get_viewport_rid()); if w.mvp: g2 += RenderingServer.viewport_get_measured_render_time_gpu(w.mvp.get_viewport_rid())
			print("WC %-14s %.0f pictures/s, room %.2f ms, mirror %.2f ms, %d draws, %dk triangles" % [v[0], n / 5., g / n, g2 / n, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000])
	print("WC DONE ", "PASSED" if ok else "FAILED"); main.net.quit_server(); get_tree().quit(0 if ok else 1)
