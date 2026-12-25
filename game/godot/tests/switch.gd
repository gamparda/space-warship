extends Node
## Parts off and on again by the window for it.   -- --switch OUTDIR PORT [--touch 800]
var main: Node3D; var bad := 0
func check(c: bool, s: String) -> void: print("SWITCH %s %s" % ["ok  " if c else "FAIL", s]); bad += int(not c)
func wait(s: float) -> void: await get_tree().create_timer(s).timeout
func snap(p: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out + "/sw_%s.png" % p)
func key(k: int) -> void:
	for d in [true, false]: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = d; Input.parse_input_event(e); await get_tree().process_frame
func click(b: Control) -> void:
	main.hud.sw.body.get_parent().ensure_control_visible(b); await get_tree().process_frame; await get_tree().process_frame
	var p := get_viewport().get_screen_transform() * b.get_global_transform_with_canvas() * (b.size / 2)
	for d in [true, false]: var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.position = p; e.global_position = p; e.pressed = d; Input.parse_input_event(e); await get_tree().process_frame
var out := ""
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--switch"); out = a[i + 1]; await wait(1.); var ship: int = int(OS.get_environment("SHIP"))
	main.play("127.0.0.1", "시험", true, 1, int(a[i + 2]), ship, "spine", main.hud.gear()); while main.st.is_empty() or not main.ships.has(main.my_id): await wait(.1)
	await wait(3.); var S: SwitchUI = main.hud.sw; var D: Array = main.net.design.mods; var of := func(t: String) -> Array: return range(D.size()).filter(func(k): return D[k].type == t)
	if Gfx.touch: await snap("hud"); main.hud.tui._press("switch") if main.hud.tui.has_method("_press") else S.open()
	else: await key(KEY_F2)
	await wait(.4); check(S.visible and main.menu_open(), "the window opens"); check(S.rows.size() > 5 and S.chips.size() > 10, "%d groups, %d parts" % [S.rows.size(), S.chips.size()]); await snap("open")
	for t in ["sensor", "rcs", "engine", "reactor", "turret"]:
		if not S.rows.has(t): continue
		var ids: Array = of.call(t); await click(S.rows[t][2]); await wait(1.3); var m: Dictionary = main.net.last().me
		check(ids.all(func(k): return m.off.has(float(k)) and not int(m.mods[k][1])), "%s: all %d off" % [t, ids.size()])
		if t == "sensor": check(main.blind() and main.eyes_off(), "nobody looks")
		if t == "rcs": await snap("off")
		if t != "sensor": await click(S.rows[t][2]); await wait(1.3); m = main.net.last().me; check(ids.all(func(k): return not m.get("off", []).has(float(k))), "%s: on again" % t)
	var r: Array = of.call("rcs"); await click(S.chips[r[0]]); await wait(.6); check(main.net.last().me.off.has(float(r[0])) and not main.net.last().me.off.has(float(r[1])), "one thruster alone")
	if Gfx.touch: S.close()
	else: await key(KEY_ESCAPE)
	await wait(.6); check(not S.visible and not main.menu_open(), "closed again"); await snap("play")
	S.open(); await wait(.3); S.put(S.chips.keys(), true); await wait(1.3); check(main.net.last().me.get("off", []).is_empty(), "all on"); S.close()
	print("SWITCH DONE ", "PASSED" if bad == 0 else "FAILED"); main.net.quit_server(); get_tree().quit()
