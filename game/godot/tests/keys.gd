extends Node
## Esc, Tab, Space, the pointer and the settings with real key presses, inside and outside.   -- --keys OUTDIR PORT
var main: Node3D; var dir := ""; var bad := 0
func check(c: bool, s: String) -> void: print("KEYS %s %s" % ["ok  " if c else "FAIL", s]); bad += int(not c)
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
	var a := OS.get_cmdline_user_args(); var i := a.find("--keys"); dir = a[i + 1]; await wait(1.); var H: Hud = main.hud
	H.open_page("설정"); await wait(.5); await snap("k0_start"); await press(H.menu, "자세한 설정"); check(H.opts.visible, "all settings from the start screen"); await wait(.2); check(H.opts.size.y < 400, "the sheet is only as tall as what is on it: %d" % H.opts.size.y); await snap("k1_start_opts"); await key(KEY_ESCAPE); check(not H.opts.visible and H.page == "설정", "Esc puts them away")
	main.play("127.0.0.1", "시험", true, 1, int(a[i + 2]), 1, "none", [0, 0, 0, 0, 0, 0, 0, 0], "new"); while main.st.is_empty() or not main.ships.has(main.my_id): await wait(.1)
	await wait(4.)
	while H.letter.visible: H.letter.close(); await wait(.3)          # the welcome comes first
	# 1: Esc twice
	await key(KEY_ESCAPE); check(H.sheet.visible, "outside: Esc opens the menu"); await snap("k2_menu"); await key(KEY_ESCAPE); check(not H.sheet.visible and main.started, "Esc again only closes it")
	for n in 6: await key(KEY_ESCAPE)
	check(main.started and not H.sheet.visible, "six quick Esc: still in the game")
	# 6: Space
	await key(KEY_SPACE); await wait(.5); check(main.st.me.spool <= 0 and main.st.me.dark <= 0, "outside: Space does not fire")
	# 7: menu open, then Tab
	await key(KEY_ESCAPE); await key(KEY_TAB); check(not main.inside.on and H.sheet.visible and not held(), "menu open: Tab does nothing, pointer free"); await press(H.sheet, "계속하기"); check(not H.sheet.visible, "the button closes the menu")
	await key(KEY_TAB); await wait(2.); check(main.inside.on and held(), "Tab goes inside, the pointer turns the head")
	# 2: Esc and settings inside
	await key(KEY_ESCAPE); check(main.inside.on and H.sheet.visible and not held(), "inside: Esc opens the menu, stays inside, pointer free"); await snap("k3_inside_menu")
	await press(H.sheet, "설정"); check(H.opts.visible and not held(), "settings inside"); await snap("k4_controls")
	var y0: float = main.inside.yaw; var s := bar("look_in"); await click(s.get_global_transform_with_canvas() * Vector2(s.size.x * .95, s.size.y / 2)); check(Opt.v.look_in > 2.5, "sensitivity set to %.2f with the mouse" % Opt.v.look_in); check(main.inside.yaw == y0, "the head stays still meanwhile")
	await press(H.opts, "화면"); await wait(.2); await snap("k5_picture"); await press(H.opts, "소리"); await snap("k6_sound"); await press(H.opts, "조작")
	await press(H.opts, "Space"); check(Opt.v.fire == "space" and H.btn.spinal.cap == "Space", "gun key: Space for those who want it"); await press(H.opts, "처음 값으로"); check(Opt.v.fire == "enter" and Opt.v.look_in == 1., "back to the first values")
	await key(KEY_ESCAPE); check(H.sheet.visible and not H.opts.visible, "Esc: back to the menu"); await key(KEY_ESCAPE); check(not H.sheet.visible and held(), "Esc: back to walking")
	# sensitivity really counts
	y0 = main.inside.yaw; await move(Vector2(50, 0)); var d1: float = absf(main.inside.yaw - y0); Opt.v.look_in = 2.; y0 = main.inside.yaw; await move(Vector2(50, 0)); check(absf(absf(main.inside.yaw - y0) / d1 - 2.) < .02, "twice the sensitivity turns twice as far"); Opt.v.look_in = 1.
	var p0: float = main.inside.pitch; Opt.v.invert = true; await move(Vector2(0, 40)); check(main.inside.pitch > p0, "turned upside down"); Opt.v.invert = false
	# 5: to the task bar
	await hold(KEY_ALT, true); check(not held(), "Alt held: pointer free"); y0 = main.inside.yaw; await move(Vector2(80, 0)); check(main.inside.yaw == y0, "and the view does not follow it"); await hold(KEY_ALT, false); check(held(), "Alt let go: held again")
	main.loose = true; await wait(.1); check(not held(), "another window in front: pointer free"); await snap("k7_loose"); await click(Vector2(400, 300)); check(held(), "a click on the picture takes it back")
	Opt.v.hold = false; await wait(.1); y0 = main.inside.yaw; await move(Vector2(60, 0)); var still: bool = main.inside.yaw == y0; await move(Vector2(60, 0), MOUSE_BUTTON_MASK_LEFT); check(not held() and still and main.inside.yaw != y0, "not held at all: dragging looks round"); Opt.v.hold = true; await wait(.1)
	# 6: Space on foot
	await key(KEY_E); await wait(.6); check(not main.inside.seated, "standing"); var top := 0.; await hold(KEY_SPACE, true); hold(KEY_SPACE, false)
	for n in 50: top = maxf(top, main.inside.hop); await get_tree().process_frame
	await wait(.7); check(top > .15 and main.inside.hop == 0., "Space jumps %.2f m and lands" % top); check(main.st.me.spool <= 0, "and does not fire"); await key(KEY_ENTER); await wait(.4); check(main.st.me.spool <= 0, "nor does the gun key on foot")
	# the maps still take the pointer
	await key(KEY_M); check(main.inside.map.on and not held(), "map of the decks: pointer free"); await key(KEY_ESCAPE); check(not main.inside.map.on and held() and not H.sheet.visible, "Esc closes only the map"); await key(KEY_L); check(not held() and H.nav.mode == "sys", "map of the system"); await key(KEY_ESCAPE); check(held(), "and back")
	await press_help(H); await key(KEY_TAB); await wait(.5); check(not main.inside.on and not held(), "Tab goes out, pointer free")
	await key(KEY_ENTER); var fired := false
	for n in 60: fired = fired or main.st.me.spool > 0 or main.st.me.dark > 0; await wait(.05)
	check(fired, "outside Enter charges the main gun")
	# 1: leaving takes two presses on the button
	await key(KEY_ESCAPE); await press(H.sheet, "메인 메뉴로"); check(main.started, "one press only asks"); await snap("k8_sure"); print("KEYS DONE ", "PASSED" if bad == 0 else "FAILED"); main.net.quit_server(); get_tree().quit(bad)
func press_help(H: Hud) -> void: await key(KEY_ESCAPE); await press(H.sheet, "조작법"); check(H.helpp.visible and not held(), "help inside"); await snap("k9_help"); await key(KEY_ESCAPE); check(not H.helpp.visible and held(), "Esc closes the help")
