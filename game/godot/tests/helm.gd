extends Node
## Presses the real helm and throttle keys and checks that the ship obeys.  godot --path game/godot -- --helm OUTDIR PORT [N: only how the keys follow the view, three ways from the Nth]
var main: Node; var t := 0.; var total := 0.; var out := ""; var port := 8090; var step := 0; var a0 := 0.; var y0 := 0.; var bad := 0; var from := -1
func _ready() -> void: var a := OS.get_cmdline_user_args(); var i := a.find("--helm"); out = a[i + 1]; port = int(a[i + 2]); from = int(a[i + 3]) if a.size() > i + 3 else -1
func press(k: int, on: bool) -> void: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = on; Input.parse_input_event(e)
func snap(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out + "/" + n + ".png")
func check(ok: bool, s: String) -> void: print("HELM ", "ok   " if ok else "FAIL ", s); bad += 0 if ok else 1
func views() -> void:                                 ## whatever way we look, a key moves the bow that way across the screen
	var wait := func(s: float) -> void: await get_tree().create_timer(s).timeout
	var all := [["sky", 0., 1.25, KEY_D, 1, 0], ["sky", 0., 1.25, KEY_A, -1, 0], ["sky", 0., 1.25, KEY_W, 0, 1], ["ahead", PI, -.1, KEY_D, 1, 0], ["below", 0., -1.2, KEY_D, 1, 0], ["side", PI / 2, 0., KEY_W, 0, 1], ["steep", 0., 0., KEY_D, 1, 0], ["steepsky", 0., 1.1, KEY_A, -1, 0]]
	for v in all.slice(from, from + 3):
		if main.st.me.inertia: main.act("inertia")
		var level := Vector3(1, 2.6 if "steep" in v[0] else 0., 0).normalized(); var s := Net.s(level); main.net.send("aim %.4f %.4f %.4f" % [s.x, s.y, s.z])
		var was := Vector3.ZERO; var calm := 0
		for i in 90:                                      # there, and really at rest
			await wait.call(.5); var n: Vector3 = main.st.me.rot * Vector3.RIGHT; calm = calm + 1 if n.angle_to(level) < .03 and n.angle_to(was) < .0004 else 0; was = n
			if calm > 2: break
		if calm < 3: print("HELM note never quite at rest")
		var b0: Vector3 = main.st.me.rot * Vector3.RIGHT; main.yaw = atan2(-b0.z, b0.x) + v[1]; main.pitch = v[2]; await wait.call(.2)
		var B: Basis = main.cam.global_basis; var f0: Vector3 = main.fwd(); press(v[3], true)
		await wait.call(5.)
		var b1: Vector3 = main.st.me.rot * Vector3.RIGHT; var f1: Vector3 = main.fwd(); await snap("v_%s_%s" % [v[0], OS.get_keycode_string(v[3])]); press(v[3], false)
		var d := Vector2((b1 - b0).dot(B.x), (b1 - b0).dot(B.y)); var to := Vector2(v[4], v[5]); var turned := rad_to_deg(b0.angle_to(b1))
		check(turned > 1.5 and d.normalized().dot(to) > .85, "%s, %s: the bow went %.2f, %.2f across the screen, %.0f deg" % [v[0], OS.get_keycode_string(v[3]), d.normalized().x, d.normalized().y, turned]); check(rad_to_deg(f0.angle_to(f1)) < turned * 1.25 + 2, "the view swings no faster: %.0f deg" % rad_to_deg(f0.angle_to(f1)))
		await wait.call(1.5)
	print("HELM DONE ", "PASSED" if bad == 0 else "FAILED"); main.net.quit_server(); get_tree().quit()
func go() -> void: step += 1; t = 0
func _process(dt: float) -> void:
	t += dt; total += dt
	if total > 170: print("HELM FAIL timeout at ", step); main.net.quit_server(); get_tree().quit(1); return
	if step == 0 and t > 1: main.play("127.0.0.1", "시험", true, 1 if from < 0 else 0, port, 1 if from < 0 else 0, "spine"); go(); if from >= 0: step = 20
	if main.st.is_empty(): return
	var m: Dictionary = main.st.me; var b: Vector3 = m.rot * Vector3.RIGHT; var h := rad_to_deg(atan2(b.z, b.x)); var p := rad_to_deg(asin(b.y))
	match step:
		20: if t > 2: step = 21; views()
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
