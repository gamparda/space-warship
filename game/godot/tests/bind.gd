extends Node
## Other keys for the same orders, the names on the screen, captions, colours.   -- --bind OUTDIR PORT
var main: Node3D; var dir := ""; var bad := 0
func check(c: bool, s: String) -> void: print("BIND %s %s" % ["ok  " if c else "FAIL", s]); bad += int(not c)
func wait(s: float) -> void: await get_tree().create_timer(s).timeout
func hold(k: int, down: bool) -> void: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = down; Input.parse_input_event(e); await wait(.12)
func key(k: int) -> void: await hold(k, true); await hold(k, false)
func move(d: Vector2, mask := 0) -> void: var e := InputEventMouseMotion.new(); e.relative = d; e.position = Vector2(300, 300); e.global_position = e.position; e.button_mask = mask; Input.parse_input_event(e); await wait(.1)
func click(p: Vector2) -> void:
	for d in [true, false]: var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = d; e.position = p; e.global_position = p; Input.parse_input_event(e); await wait(.08)
func press(n: Node, t: String) -> void:
	for b in n.find_children("*", "BaseButton", true, false): if b.is_visible_in_tree() and b.text == t: await click(b.get_global_transform_with_canvas() * (b.size / 2)); return
	check(false, "button %s is there" % t)
func snap(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, n])
func held() -> bool: return main.grip
func bar(k: String) -> HSlider:
	for s in main.hud.opts.find_children("*", "HSlider", true, false): if s.get_meta("k") == k: return s
	return null
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--bind"); dir = a[i + 1]; await wait(1.); var H: Hud = main.hud
	main.play("127.0.0.1", "시험", true, 1, int(a[i + 2]), 0, "none", [0, 0, 0, 0], "new"); while main.st.is_empty() or not main.ships.has(main.my_id): await wait(.1)
	await wait(3.); while H.letter.visible: H.letter.close(); await wait(.3)
	check(Keys.t("H 정박   L 항성계 지도") == "H 정박   L 항성계 지도", "untouched to begin with")
	H.opts.open(); H.opts.tab("키"); await wait(.4); await snap("b_keys"); var B := {}; for b in H.opts.find_children("*", "Button", true, false): if b.has_meta("key"): B[b.get_meta("key")] = b
	B[KEY_K].pressed.emit(); await wait(.1); check(B[KEY_K].text == "키를 누르세요", "it asks"); await key(KEY_COMMA); check(Keys.real(KEY_K) == KEY_COMMA and B[KEY_K].text == "쉼표", "star map on the comma: %s" % B[KEY_K].text)
	B[KEY_L].pressed.emit(); await key(KEY_R); check(Keys.real(KEY_L) == KEY_R and Keys.real(KEY_R) == KEY_L, "system map takes R, the radar gets L")
	B[KEY_W].pressed.emit(); await key(KEY_UP); B[KEY_T].pressed.emit(); await key(KEY_ENTER); check(Keys.real(KEY_T) == KEY_T, "Enter stays the gun: " + H.opts.tip_.text); B[KEY_T].pressed.emit(); await key(KEY_ESCAPE); check(Keys.real(KEY_T) == KEY_T and H.opts.visible, "Esc only cancels"); await snap("b_changed"); await key(KEY_ESCAPE); check(not H.opts.visible, "and then closes")
	check(Keys.t(Keys.t("I 자유 항행   L 항성계 지도   K 별 지도")).replace("\u2060", "") == "I 자유 항행   R 항성계 지도   쉼표 별 지도", Keys.t("I 자유 항행   L 항성계 지도   K 별 지도")); await wait(.5); await snap("b_names")
	await key(KEY_K); check(H.nav.mode == "", "K does nothing now"); await key(KEY_COMMA); check(H.nav.mode == "star", "the comma opens the star map: " + H.nav.mode); await wait(.3); await snap("b_map"); await key(KEY_COMMA)
	var r := bool(main.st.me.radar); await key(KEY_L); await wait(.5); check(bool(main.st.me.radar) != r, "L is the radar"); await hold(KEY_UP, true); check(main.key(KEY_W) and not main.key(KEY_S), "steering with the arrow"); await hold(KEY_UP, false); await hold(KEY_W, true); check(not main.key(KEY_W), "W itself is free"); await hold(KEY_W, false)
	H.help(true); H.relabel(); await wait(.3); await snap("b_help"); H.help(false); Opt.v.captions = true; main.sfx.play("klaxon"); main.sfx.at("boom", main.cam.position - main.cam.basis.x * 300.); await wait(.15); check(main.caps.L.size() == 2 and main.caps.L[1].side < -.8, "two captions, one from the left"); await snap("b_captions")
	for k in 3: Opt.v.sight = k + 1; main.sight(); await wait(.15); await snap("b_sight%d" % (k + 1))
	Opt.v.sight = 0; main.sight(); H.opts.open(); H.opts._reset(); check(Keys.to.is_empty() and Keys.t("L 지도") == "L 지도", "back to the beginning"); await wait(1.); await snap("b_reset")
	print("BIND DONE %s" % ("PASSED" if bad == 0 else "FAILED")); main.net.quit_server(); get_tree().quit(bad)
