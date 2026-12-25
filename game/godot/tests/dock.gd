extends Node
## Uses the refit screen with real clicks, flies the result, reads an enemy's refit.  godot --path game/godot -- --dock OUTDIR PORT code
var main: Node; var t := 0.; var total := 0.; var step := 0; var out := ""; var port := 0; var want: Array = []; var bad := 0; static var again := false; static var bad0 := 0; var fired := false; var pressed := 0; var half := 0; var again_t := 0.
func _ready() -> void: var a := OS.get_cmdline_user_args(); var i := a.find("--dock"); out = a[i + 1]; port = int(a[i + 2]); for c in a[i + 3]: want.append(int(c))
func click(b: Control) -> void:
	var p := b.get_global_transform_with_canvas() * (b.size / 2)
	for d in [true, false]: var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = d; e.position = p; e.global_position = p; Input.parse_input_event(e)
func key(k: int) -> void: for d in [true, false]: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = d; Input.parse_input_event(e)
func snap(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out + "/" + n + ".png")
func check(ok: bool, s: String) -> void: print("DOCK ", "ok   " if ok else "FAIL ", s); bad += 0 if ok else 1
func go() -> void: step += 1; t = 0
func find_btn(s: String) -> Button:
	for b in main.hud.menu.find_children("*", "Button", true, false): if b.text == s: return b
	return null
func _process(dt: float) -> void:
	if again: t += dt; if t > 1.: check(main.hud.menu.visible and not main.started and main.net.server_pid < 0, "back at the start screen, server gone"); print("DOCK DONE ", "PASSED" if bad + bad0 == 0 else "FAILED"); set_process(false); get_tree().quit(bad + bad0)
	if again: return
	t += dt; total += dt; var H: Hud = main.hud
	if total > 95: print("DOCK FAIL timeout at ", step, " fired ", fired, " target ", main.target().get("pos", "none"), " lock ", main.target().get("l", 0), " heat ", main.st.me.heat, " alive ", main.st.me.alive, " band ", main.net.design.band); main.net.quit_server(); get_tree().quit(1); return
	match step:
		0:
			if t > .6 and H.page == "": click(find_btn("함선"))
			if t > 1.1 and want.size() == 4 and not H.shelf[1].button_pressed: click(H.shelf[1])
			if t > 1.6: click(find_btn("8 km 전함" if want.size() == 8 else "300 m 순양함")); go()
		1: if t > .6: check(H.fitb.visible, "ship picked, refit offered"); snap("d0_menu"); click(find_btn("개조")); go()
		2: if t > .6: check(H.dock.visible and not H.menu.visible, "dry dock opens"); go()
		3, 4, 5, 6: if t > (.7 if want.size() == 8 else .35):
			var g := step - 3
			if want.size() == 4: click(H.dock.btn[g][want[g]]); go()
			elif half == 0: click(H.dock.btn[g][want[g * 2]]); half = 1; t = 0
			else: click(H.dock.btn[g][want[g * 2 + 1]]); half = 0; go()
		7: if t > .6: check(H.dock.now() == want, "chosen %s" % [H.dock.now()]); check(H.dock.cur.size() > 0, "numbers: %s" % [H.dock.cur]); snap("d1_dock"); go()
		8: if t > .3: H.pick[1] = 4; main.hud.dock.launch.disconnect(main.hud.dock.launch.get_connections()[0].callable); H.dock.visible = false; main.play("127.0.0.1", "시험", true, 1 if want.size() == 4 else 6, port, 0 if want.size() == 4 else 1, "spine" if want.size() == 4 else "strike", H.dock.now()); go()
		9: if main.st.size() and t > 1: check(main.net.design.opt.map(func(x): return int(x)) == want, "flying the refit: %s" % main.net.design.name); key(KEY_R); go()
		10: if t > 1.5: key(KEY_T); key(KEY_G); key(KEY_X); go()
		11 when want.size() == 8: _big()
		11:
			var m: Dictionary = main.st.me; var g: Dictionary = main.target()
			if not g.has("pos") and total > again_t: again_t = total + 3.; print("DOCK no target at %.0f s, %d contacts: T again" % [t, main.st.trk.size()]); key(KEY_T)          # nothing was in sight yet, or it is gone
			if g.has("pos") and not fired: var need: float = 0. if g.pos.length() < main.net.design.band[1] * .97 or m.heat > .6 else 1.; if absf(main.want - need) > .1: main.act("full" if need > 0 else "cut")
			if not fired and not m.hot and m.heat < .7 and (m.e > .5 or want[0] in [1, 2]) and g.get("l", 0) >= 3 and g.pos.length() < main.net.design.band[1] and t > 6: fired = true; check(true, "in the best range at %.0f km" % (g.pos.length() / 1000)); snap("d2_band"); key(KEY_ENTER); key(KEY_4); key(KEY_5); pressed = 1; t = 0
			elif pressed == 1 and t > 1:
				pressed = 2; print("DOCK after the keys: ", {l = g.get("l", 0), off = g.get("pos", Vector3.ZERO).length() / 1000, spool = m.spool, dark = m.dark, oracle = m.oracle, heat = m.heat, e = m.e, hot = m.hot, alive = m.alive}); if want[0] in [0, 3]: check(m.spool > 0 or m.dark > 0 or main.gone("spinal") and main.hud.btn.spinal.word == main.gone("spinal"), "Enter charges the gun%s" % ("" if not main.gone("spinal") else ", or the button says it is gone"))
				if want[0] == 1: check(m.trl > 30, "Enter launches torpedoes: reload %.0f s" % m.trl)
				if want[3] == 2: check(m.pcd > 170, "4 raises a phantom")
				if want[3] == 3: check(bool(m.oracle) or main.gone("oracle") != "" or m.dark > 0 or m.hot, "5 starts the oracle")
			elif pressed == 2 and (g.get("l", 0) >= 4 or t > 40 or not m.alive): check(g.get("l", 0) >= (3 if want[3] == 2 else 4) or m.kills > 0, "component lock after %.0f s, alive %d, dark %.0f" % [t, m.alive, m.dark]); snap("d3_read"); go()
		12: if t > .5: key(KEY_ESCAPE); go()
		13: if t > .4: check(H.sheet.visible and main.started, "Esc: the menu"); again = true; bad0 = bad; main.quit_battle(); go()

func has2(g: int, k: int) -> bool: return want[g * 2] == k or want[g * 2 + 1] == k
func _big() -> void:                                       ## the 8 km ship against a strike group: every fitted system answers its key
	var m: Dictionary = main.st.me; var g: Dictionary = main.target()
	if pressed == 0 and g.get("l", 0) >= 3 and t > 6:
		pressed = 1; t = 0; snap("d2_band"); for k in [KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_7, KEY_N, KEY_M]: key(k)
		if has2(0, 0): key(KEY_ENTER)
	elif pressed == 1 and t > 1.2:
		pressed = 2; check(bool(m.field) == has2(1, 0), "1 field: %d" % m.field); check(bool(m.inertia) == has2(2, 1), "2 inertia: %d" % m.inertia); check(bool(m.nano) == has2(1, 3), "3 nano: %d" % m.nano); check((m.pcd > 0) == has2(3, 1), "4 phantoms: %d" % m.pcd); check(bool(m.oracle) == has2(3, 2), "5 oracle: %d" % m.oracle); check(bool(m.jam) == has2(3, 3), "7 jammer: %d" % m.jam)
		check((m.trl > 0) == has2(0, 3), "N torpedoes: %.0f" % m.trl); check((m.mrl > 0) == has2(0, 2), "M missiles: %.0f" % m.mrl); check((m.spool > 0 or m.dark > 0) == has2(0, 0), "Enter spinal gun: %.1f" % m.spool); check(m.tur.size() == (16 if has2(0, 1) else 8), "%d turrets" % m.tur.size()); check(int(m.nc) == (24 if has2(3, 0) else 8), "%d channels" % m.nc)
	elif pressed == 2 and t > 14: check(m.alive == 1, "still flying, %d kills" % m.kills); snap("d3_read"); go()
