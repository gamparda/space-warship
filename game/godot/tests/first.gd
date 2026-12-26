extends Node
## A captain who has never played: a new career through the real screens and keys.   -- --first OUTDIR PORT look
var main: Node3D; var dir := ""; var what := ""; var bad := 0; var total := 0.
func check(c: bool, s: String) -> void: print("FIRST %s %s" % ["ok  " if c else "FAIL", s]); bad += int(not c)
func wait(s: float) -> void: await get_tree().create_timer(s).timeout
func until(f: Callable, t: float) -> bool:
	var e := total + t; while total < e and not f.call(): await get_tree().process_frame
	return f.call()
func _process(dt: float) -> void: total += dt
func key(k: int, t := .08) -> void:
	for d in [true, false]: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = d; Input.parse_input_event(e); await wait(t)
func click(p: Vector2) -> void:
	p *= get_window().content_scale_factor
	if Gfx.touch:                                    # a finger; the engine makes a mouse of it by itself
		for d in [true, false]: var e := InputEventScreenTouch.new(); e.index = 0; e.position = p; e.pressed = d; Input.parse_input_event(e); await wait(.08)
		return
	for d in [true, false]: var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = d; e.position = p; e.global_position = p; Input.parse_input_event(e); await wait(.08)
func press(n: Node, t: String) -> bool:
	for b in n.find_children("*", "BaseButton", true, false): if b.is_visible_in_tree() and b.text.begins_with(t): await click(b.get_global_transform_with_canvas() * (b.size / 2)); return true
	check(false, "button %s is there" % t); return false
func snap(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, n])
func nav() -> Dictionary: return main.st.get("nav", {})
func fin() -> void: print("FIRST DONE %s %s, %.0f s" % [what, "PASSED" if bad == 0 else "FAILED", total]); main.net.quit_server(); get_tree().quit(bad)
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--first"); dir = a[i + 1]; what = a[i + 3] if a.size() > i + 3 else "look"; await wait(1.); main.net.unbound = false; var g: Guide = main.hud.guide; if what != "look": g.on = true; g.known = {}
	main.play("127.0.0.1", "신참", true, 0, int(a[i + 2]), 5, "none", [0, 0, 0, 0], "new" if what in ["look", "walk", "moor", "shoot", "menu"] else "on"); check(await until(func(): return main.st.size() > 0 and main.ships.has(main.my_id), 30.), "in")
	await wait(3.); await call(what); fin()
func moor() -> void:                               ## made fast at once, seen from four sides
	await key(KEY_H); await wait(1.); await key(KEY_H); check(await until(func(): return main.hud.docking.moored(), 40.), "made fast"); await wait(2.); main.hud.guide.put(false)
	for q in [[.9, .5], [2.2, .35], [-.6, .9], [1.5, 1.3]]: main.yaw = q[0]; main.pitch = q[1]; main.dist = 170.; await wait(1.8); await snap("moor_%d" % int(q[0] * 10))
func shoot() -> void:                              ## the practice target, from the first card to the last shot
	for k in ["look", "job", "yard"]: main.hud.guide.known[k] = true
	main.hud.guide.paid = 1; await follow(float(OS.get_environment("SECS")), "fight"); check(main.hud.guide.known.has("fight"), "the target is gone"); await wait(3.); await snap("shoot_end")
func menu() -> void: await key(KEY_F4); await wait(1.); await snap("war_empty"); await key(KEY_F4); await key(KEY_ESCAPE); await wait(.6); await snap("esc"); await press(main.hud.sheet, "안내 끄기"); await wait(.4); check(not main.hud.guide.on, "off"); await key(KEY_ESCAPE); await wait(.4); await press(main.hud.sheet, "처음부터"); await wait(.5); check(main.hud.guide.on and main.hud.guide.card.visible, "and from the beginning")
func paper() -> void:                              ## the campaign: a save that is allowed to choose a side (SHIP_KEY, SHIP_SAVES)
	for k in ["look", "job", "yard", "drill", "fight"]: main.hud.guide.known[k] = true
	await follow(float(OS.get_environment("SECS")), "warmap"); check(main.hud.guide.known.has("warmap"), "the first order of the war is given")
func fleet() -> void:                              ## a battle of fleets, PLACE in the environment
	main.net.send("war go 3 " + OS.get_environment("PLACE")); check(await until(func(): return main.st.get("bt2", {}).get("Q", []).size() > 0, 30.), "the battle has begun"); await wait(4.); if main.hud.letter.visible: main.hud.letter.close()
	for k in ["fight", "hurt"]: main.hud.guide.known[k] = true
	await follow(float(OS.get_environment("SECS")), "fleet"); check(main.hud.guide.known.has("fleet"), "an order of one's own is given")
func walk() -> void: await follow(float(OS.get_environment("SECS") if OS.has_environment("SECS") else "170"), "")
func follow(secs: float, end: String) -> void:       ## does nothing but what the card says, as somebody would who knows nothing: presses its key, or the thing with the frame round it
	var G: Guide = main.hud.guide; var last := ""; var n := 0; var end_t := total + secs; var stuck := total; var did := 0.; var gone := 0.
	while total < end_t:
		if end != "" and G.known.has(end): return
		await wait(.25); var c := G.now if G.card.visible else {}; if main.hud.letter.visible: await wait(1.); await snap("%s_letter_%d" % [what, int(total)]); await key(KEY_ENTER); continue
		if c.is_empty(): gone += .25; continue
		var s: String = "[%s] %s | %s" % [c.id, c.h, c.t if G.text.visible else "-"]
		if s != last: last = s; stuck = total; print("CARD %5.0f s  %s%s   job %d merit %d cr %s" % [total, s, "  <%s>" % c.call if c.has("call") else "", main.hud.quests.jobs.size(), main.hud.quests.merit, main.hud.yard.data.get("cr", "?")]); if c.t.split(" ")[0] != "": n += 1; await wait(.35); if n < 60: await snap("%s_%02d_%s" % [what, n, c.id])
		if total - did < 1.6: continue
		did = total
		if c.id == "look": _drag()
		elif c.has("call"): await click(G.call_.get_global_transform_with_canvas() * (G.call_.size / 2))
		elif main.want < .9 and c.h.begins_with("더 다가") or (c.h.begins_with("조준하는") and main.want < .9): await key(KEY_SHIFT, .6)
		elif c.h.begins_with("편을 고르") and main.hud.warui.side < 0: await click(Vector2(500, 260))
		elif G._rect(c.get("p")).size.x > 0: await click(G._rect(c.p).get_center()); if OS.has_environment("LOUD"): print("  pressed at ", G._rect(c.p) if c.p is Rect2 or is_instance_valid(c.p) else "gone", " over ", get_viewport().gui_get_hovered_control())
		if int(nav().get("md", 0)) > 0 or main.hud.docking.busy() or int(nav().get("foe", 0)) > 0: stuck = total
		if total - stuck > 30.: check(false, "stuck at: " + s); await snap("%s_stuck" % what); return
	print("WALK known ", G.known.keys(), " merit ", main.hud.quests.merit, " no card for %.0f s" % gone)
func _drag() -> void:
	var p := Vector2(900, 400) * get_window().content_scale_factor; var b := InputEventMouseButton.new(); b.button_index = MOUSE_BUTTON_LEFT; b.pressed = true; b.position = p; b.global_position = p; Input.parse_input_event(b)
	for q in 20: var e := InputEventMouseMotion.new(); p.x += 24; e.position = p; e.global_position = p; e.relative = Vector2(24, 0); e.button_mask = MOUSE_BUTTON_MASK_LEFT; Input.parse_input_event(e); await wait(.02)
	b = InputEventMouseButton.new(); b.button_index = MOUSE_BUTTON_LEFT; b.position = p; b.global_position = p; Input.parse_input_event(b)
func look() -> void:
	var H: Hud = main.hud; await snap("a_start"); print("nav ", JSON.stringify(nav())); print("me ", JSON.stringify(main.st.me).left(900)); print("yard ", H.yard.ours(), " ", JSON.stringify(H.yard.data).left(300))
	await key(KEY_0); await wait(.8); await snap("b_board"); print("offers ", JSON.stringify(H.quests.offers)); for m in H.quests.offers: print("  ", MissionUI.what(m), " | ", MissionUI.says(m))
	await key(KEY_0); await wait(.4); await key(KEY_L); await wait(1.); await snap("c_map"); await key(KEY_L); await key(KEY_H); await wait(2.); await snap("d_dock"); await key(KEY_H); await wait(3.); await snap("e_moored"); print("dk ", nav().get("dk")); await press(H, "정비창"); await wait(1.5); await snap("f_yard"); await key(KEY_ESCAPE); await key(KEY_F4); await wait(2.); await snap("g_war")
