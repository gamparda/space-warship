extends Node
## Presses the real helm and throttle keys and checks that the ship obeys.  godot --path game/godot -- --helm OUTDIR PORT
var main: Node; var t := 0.; var total := 0.; var out := ""; var port := 8090; var step := 0; var a0 := 0.; var y0 := 0.; var bad := 0
func _ready() -> void: var a := OS.get_cmdline_user_args(); var i := a.find("--helm"); out = a[i + 1]; port = int(a[i + 2])
func press(k: int, on: bool) -> void: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = on; Input.parse_input_event(e)
func snap(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out + "/" + n + ".png")
func check(ok: bool, s: String) -> void: print("HELM ", "ok   " if ok else "FAIL ", s); bad += 0 if ok else 1
func go() -> void: step += 1; t = 0
func _process(dt: float) -> void:
	t += dt; total += dt
	if total > 60: print("HELM FAIL timeout at ", step); main.net.quit_server(); get_tree().quit(1); return
	if step == 0 and t > 1: main.play("127.0.0.1", "시험", true, 1, port, 1, "spine"); go()
	if main.st.is_empty(): return
	var m: Dictionary = main.st.me; var b: Vector3 = m.rot * Vector3.RIGHT; var h := rad_to_deg(atan2(b.z, b.x)); var p := rad_to_deg(asin(b.y))
	match step:
		1: if t > 2: main.act("inertia"); a0 = h; y0 = main.yaw; press(KEY_D, true); press(KEY_SHIFT, true); go()
		2: if t > 1: press(KEY_SHIFT, false); go()
		3: if t > 1: check(main.want > .4 and main.want < .6 and absf(m.thr - main.want) < .1, "Shift for 1 s: set %.2f, engines %.2f" % [main.want, m.thr]); snap("h1_helm"); go()
		4: if t > 1.5: var d := wrapf(h - a0, -180, 180); check(d > 8 and m.man, "D turns right: %.0f deg" % d); check(absf(rad_to_deg(wrapf(main.yaw - y0, -PI, PI)) + d) < 4, "the view follows"); press(KEY_D, false); go()
		5: if t > 9: a0 = p; y0 = h; check(not m.man, "released: helm at rest"); go()
		6: if t > 3: check(absf(wrapf(h - y0, -180, 180)) < .5, "heading holds"); press(KEY_W, true); go()
		7: if t > 3: press(KEY_W, false); check(p > a0 + 5, "W lifts the bow: %.0f deg" % (p - a0)); press(KEY_CTRL, true); go()
		8: if t > 1.6: press(KEY_CTRL, false); check(main.want == 0, "Ctrl brings it to zero"); press(KEY_X, true); go()
		9: if t > 3.5: press(KEY_X, false); check(m.thr > .9, "X full: %.2f" % m.thr); press(KEY_Z, true); go()
		10: if t > 2.5: press(KEY_Z, false); check(m.thr < .1, "Z off: %.2f" % m.thr); print("HELM DONE ", "PASSED" if bad == 0 else "FAILED"); main.net.quit_server(); get_tree().quit(); go()
