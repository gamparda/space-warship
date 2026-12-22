extends Node
## Looks roughly at each contact, middle-clicks with the cursor far away, and compares with an independent answer.  godot --path game/godot -- --pick PORT
var main: Node; var t := 0.; var n := 0; var ok := 0; var want := -1; var step := 0; var far := 0.
func press(k: int, on: bool) -> void: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = on; Input.parse_input_event(e)
func off() -> float: var g: Dictionary = main.target(); return rad_to_deg((main.st.me.rot * Vector3.RIGHT).angle_to(g.get("pos", g.get("dir", Vector3.UP))))
func _process(dt: float) -> void:
	t += dt
	if step == 0 and t > 1: main.play("127.0.0.1", "시험", true, 6, int(OS.get_cmdline_user_args()[1]), 1, "strike"); step = 1; t = 0
	if main.st.is_empty() or step == 0: return
	var L: Array = main.st.trk
	if step == 1 and t > 2 and L.size() > 3: main.act("radar"); step = 2; t = 0
	elif step == 2 and t > .6:
		var k: Dictionary = L[n % L.size()]; main.look(k.get("pos", k.dir).normalized().rotated(Vector3.UP, [.0, .14, -.3, .5][n % 4])); step = 3; t = 0
	elif step == 3 and t > .3:
		var c: Vector2 = get_viewport().get_visible_rect().size / 2; var bd := 1e9; want = -1          # on screen distance from the middle
		for k in L:
			var p: Vector3 = main.cam.position + (k.dir * 1e5 if not k.has("pos") else k.pos - main.cam.position)
			if main.cam.is_position_behind(p): continue
			var d: float = main.cam.unproject_position(p).distance_to(c); if d < bd: bd = d; want = int(k.i)
		var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_MIDDLE; e.pressed = true; e.position = Vector2(40, 500); e.global_position = e.position; get_viewport().push_input(e); step = 4; t = 0
	elif step == 4 and t > .4:
		var got := int(main.st.me.tgt); ok += int(got == want); n += 1; print("PICK want %d got %d %s" % [want, got, "ok" if got == want else "FAIL"]); step = 2; t = 0
		if n == 12:
			main.act("inertia"); step = 5; far = off()
	elif step == 5 and t > 12:
		print("PICK bow %.0f deg off, now %.1f: %s" % [far, off(), "ok" if off() < 4 else "FAIL"]); ok += int(off() < 4); press(KEY_A, true); step = 6; t = 0
	elif step == 6 and t > 2: press(KEY_A, false); step = 7; t = 0
	elif step == 7 and t > 6: var o := off(); ok += int(o > 8 and not main.st.me.gun); print("PICK hand on the helm wins: %.0f deg off, %s" % [o, "ok" if o > 8 and not main.st.me.gun else "FAIL"]); main.act("gun"); step = 8; t = 0; far = o
	elif step == 8 and t > 9: ok += int(main.st.me.gun and not main.st.me.man and main.st.me.debt < 1); print("PICK B again: %.1f deg off, gun %d man %d store %d debt %.2f hot %d dark %.1f e %.2f match %d lvl %d\nPICK DONE %d of 15" % [off(), main.st.me.gun, main.st.me.man, main.st.me.inertia, main.st.me.debt, main.st.me.hot, main.st.me.dark, main.st.me.e, main.st.me.match, main.target().get("l", -1), ok]); main.net.quit_server(); get_tree().quit(); step = 9
