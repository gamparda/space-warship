extends SceneTree
## The screens of a fleet battle by themselves, with a made-up fight that moves: pictures, presses, and what they cost.
##   python tools/aside.py 90 godot --audio-driver Dummy --position 6000,6000 --resolution 1600x900 --path godot -s res://tests/battle_ui_test.gd -- OUTDIR
const BUI := preload("res://battle_ui.gd")
class Line extends Node:
	var L := []; var design := {band = [4000., 16000.]}
	func send(t: String) -> void: L.append(t)
class Bar extends Control:
	var cx := 640.; var cw := 520.; var sco := Vector2(144, 142); var sR := 108.; var ghosts := []
	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color(.05, .07, .10)); draw_circle(size * Vector2(.5, .55), size.y * .16, Color(.28, .30, .33))
		for r in ghosts: draw_rect(r, Color(.5, .6, .7, .35), false, 1.)          # where the other instruments lie
class Main extends Node3D:
	var st := {}; var net := Line.new(); var sfx: Node; var hud := Bar.new(); var photo := false
	func menu_open() -> bool: return false
var main: Main; var ui: BUI; var vp: SubViewport; var out := "."; var t := 0.; var bad := 0; var next := 0.; var kind := 0; var S := []; var Q := []
func check(ok: bool, what: String) -> void: print("  %s %s" % ["ok  " if ok else "FAIL", what]); bad += int(not ok)
func _initialize() -> void: out = OS.get_cmdline_user_args()[0]; _run.call_deferred()

# ------------------------------------------------------------------ a fight: four squads of ours, four of theirs, 40 ships
const NAMES := {1: "1분대 방패", 2: "2분대 창끝", 3: "3분대 늑대", 4: "예비대", 11: "타이탄 선봉", 12: "철갑대", 13: "포격대", 14: "기함대"}
func report(dt: float) -> void:
	t += dt; next -= dt; if next > 0: return
	next = .05; S = []; Q = []; var ids := NAMES.keys(); var k := clampf(t / 60., 0, 1); var own := []
	for i in 8:
		var us := i < 4; var c := i % 4; var x := (-1. if us else 1.) * (9000. - 3500. * k + (3000. if c == 3 else 0.) - (2600. * k if us == (c == 1) and c < 3 else 0.)); var y := (c - 1.) * 9000. if c < 3 else 1500.; var z := 900. * sin(c * 2.1 + int(us)); var left := 5 - (int(t / (17. + c * 6.)) % 3 if kind < 4 else 0)
		for j in 5:
			if j >= left: continue
			var p := [x + 900. * cos(j * 1.3 + t * .05) + j * 200., y + 1100. * sin(j * 1.9 + t * .04), z + 300. * sin(j + t * .1)]; S.append([i * 10 + j, ids[i]] + p + [clampf((1. - .16 * j - k * .3) * (.3 if i in [2, 4] else 1.), .1, 1.)]); if i == 1 and j == 0: own = p
		Q.append([ids[i], 2 if us else 1, NAMES[ids[i]], [0, 2, 1, 1, 0, 0, 1, 3][i], [11, 12, -1, -1, 2, 1, -1, -1][i], x, y, z, left, 5, int(i == 1)])
	var me := {i = 10, p = own, q = [1., 0., 0., 0.], alive = 1, xo = 0, dgr = [], lame = 0., flt = [], crw = []}
	if kind in [1, 2, 3]:
		me.flt = [[3, .62, 24. + fmod(t, 9.), .45, 0], [1, .3, 31., 0., 0], [7, .85, 12., 0., 1], [2, 1., 6., .2, 0], [6, 1., 3., 0., 0], [8, .5, 9., 0., 0]].slice(0, 6 if kind > 1 else 3); me.crw = [[2, 3, 12.4], [1, 1, 7.2], [3, -1, 40.], [0, -1, 0.]]
	if kind == 3: me.lame = 63. - fmod(t, 5.); me.crw[0] = [2, 9, 18.]; me.dgr = [{}]
	main.st = {me = me, bt2 = {mo = [.72, .41], t = 754. + t, ov = 0, st = 1, ask = [1 if kind == 2 else 2 if kind == 1 else 0, 12.], Q = Q, S = S}}
func go(s: float) -> void:
	var n := s
	while n > 0: report(1. / 60.); n -= 1. / 60.; await process_frame
func snap(n: String) -> void: main.hud.queue_redraw(); await process_frame; await RenderingServer.frame_post_draw; vp.get_texture().get_image().save_png("%s/%s.png" % [out, n]); print("PICTURE ", n)
func click(p: Vector2, b := MOUSE_BUTTON_LEFT) -> void:
	for d in [true, false]: var e := InputEventMouseButton.new(); e.button_index = b; e.pressed = d; e.position = p * vp_k; e.global_position = e.position; vp.push_input(e); await process_frame
func key(k: Key) -> void: var e := InputEventKey.new(); e.pressed = true; e.physical_keycode = k; e.keycode = k; ui.input(e)
var vp_k := 1.
func stage(px: Vector2i, touch: bool) -> void:
	if vp: vp.queue_free(); await process_frame
	Gfx.touch = touch; t = 0.; next = 0.; kind = 0; vp_k = px.y / 800. if touch else 1.; var s := Vector2(px) / vp_k; vp = SubViewport.new(); vp.size = px; vp.size_2d_override = Vector2i(s); vp.size_2d_override_stretch = true; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(vp)
	main = Main.new(); vp.add_child(main); main.add_child(main.net); var h: Bar = main.hud; h.size = s; vp.add_child(h); var w := clampf(s.x * .19, 230, 340)
	if touch: h.sco = Vector2(114, 112); h.sR = 84.; h.cx = 640.; h.cw = 520.; h.ghosts = [Rect2(20, 18, 188, 188), Rect2(s.x - 260, 8, 250, 250), Rect2(s.x - 318, 8, 48, 270), Rect2(10, 483, 180, 125), Rect2(24, 635, 145, 145), Rect2(s.x - 220, 600, 210, 190), Rect2(330, 720, 600, 70)]
	else: h.cx = s.x / 2; h.cw = minf(560, 2 * (s.x / 2 - w - 44)); h.ghosts = [Rect2(27, 25, 234, 234), Rect2(s.x - w - 26, 52, w, w + 60), Rect2(30, s.y - 200, 312, 170), Rect2(maxf(372, (s.x - 720) / 2), s.y - 140, 720, 126)]
	report(1.); ui = BUI.new(); ui.main = main; vp.add_child(ui); await go(.5)
func _run() -> void:
	for z in [[Vector2i(1920, 1080), false, "1080"], [Vector2i(1280, 720), false, "720"], [Vector2i(2304, 1440), true, "touch"]]:
		print(z[2]); await stage(z[0], z[1]); await snap(z[2] + "_calm"); kind = 1; await go(.5)
		if z[1]: await click(ui.hurt.position + ui.rows[0][0].get_center())
		await go(.3); await snap(z[2] + "_hurt"); main.net.L.clear(); await click(ui.fixes[0].global_position + ui.fixes[0].size / 2); await click(ui.fixes[1].global_position + ui.fixes[1].size / 2); await click(ui.fixes[2].global_position + ui.fixes[2].size / 2)
		check(main.net.L == ["first 3", "door 3 1"], "first, door; the air waits for a second press: %s" % [main.net.L]); await go(.2); await snap(z[2] + "_vent"); await click(ui.fixes[2].global_position + ui.fixes[2].size / 2); check(main.net.L[-1] == "vent 3", "vent"); await click(ui.yes.global_position + ui.yes.size / 2); check(main.net.L[-1] == "sq ans 1", "an answer to the staff"); await go(.1); check(not ui.askb.visible, "the question is gone")
		kind = 3; await go(.4); await snap(z[2] + "_lame"); kind = 2; await go(.3); await snap(z[2] + "_ask"); kind = 0; await click(ui.strip.position + ui.strip.size / 2); check(ui.shown, "a press on the strip opens the map"); t = 20.; await go(2.); await snap(z[2] + "_map")
		main.net.L.clear(); key(KEY_1); await go(.2); check(ui.sel == 1, "key 1"); await click(ui.acts[0].position + ui.acts[0].size / 2); check(ui.aim == 0, "waits for a target"); await go(.2); var m := InputEventMouseMotion.new(); m.position = (ui.area.get_center() + Vector2(60, -40)) * vp_k; vp.push_input(m); await go(.2); await snap(z[2] + "_aim"); await click(ui.area.position + (ui.sq[12] as BUI.Sq).box.get_center()); check(main.net.L == ["sq 0 1 12"], "attack: %s" % [main.net.L])
		await click(ui.acts[1].position + ui.acts[1].size / 2); var spot: Vector2 = ui.area.position + ui.area.size * Vector2(.5, .62); await click(spot); check(main.net.L[-1].begins_with("sq 1 1 -1 "), "hold there: " + main.net.L[-1])
		if main.net.L[-1].split(" ").size() > 6: var a: PackedStringArray = main.net.L[-1].split(" "); var back: Vector2 = ui._p(Net.g([float(a[4]), float(a[5]), float(a[6])])) + ui.area.position; check(back.distance_to(spot) < 6., "and it is where the pointer was (%.1f px)" % back.distance_to(spot))
		key(KEY_2); await go(.2); await click(ui.acts[3].position + ui.acts[3].size / 2); check(main.net.L[-1] == "sq 3 2", "back"); await click(ui.free_.position + ui.free_.size / 2); check(main.net.L[-1] == "sq free 2", "given back to the staff"); await click(ui.staff.position + ui.staff.size / 2); check(main.net.L[-1] == "sq staff 0", "the staff off"); await click(ui.mate.position + ui.mate.size / 2); check(main.net.L[-1] == "xo 1", "the mate on")
		for b in ui.acts + [ui.free_, ui.staff, ui.mate, ui.shut, ui.yes, ui.no] + ui.fixes: if z[1] and minf(b.size.x, b.size.y) < 56.: check(false, "too small for a finger: %s %s" % [b.text, b.size])
		var L0 := []; for i in 300: report(1. / 60.); await process_frame; L0.append(ui.spent)
		L0.sort(); print("COST %s whole map, %d ships: middle %.2f ms, 95%% %.2f" % [z[2], S.size(), L0[150] * .001, L0[285] * .001])
		ui.zoom_by(2.6, ui.area.get_center() + Vector2(-60, 60)); ui.yaw = .5; ui.pit = .7; kind = 4; await go(1.); await snap(z[2] + "_near")
		# what it costs: all 40 ships drawn, a report 20 times a second
		var L := []; for i in 300: report(1. / 60.); await process_frame; L.append(ui.spent)
		var P: Dictionary = ui.get("prof") if ui.get("prof") else {}; if P: print(P)
		L.sort(); print("COST %s map near, %d ships: middle %.2f ms, 95%% %.2f, worst %.2f" % [z[2], S.size(), L[150] * .001, L[285] * .001, L[-1] * .001]); key(KEY_ESCAPE); check(not ui.shown, "Esc closes"); kind = 2; L = []; for i in 200: report(1. / 60.); await process_frame; L.append(ui.spent)
		L.sort(); print("COST %s in flight, strip and damage: middle %.2f ms, 95%% %.2f" % [z[2], L[100] * .001, L[190] * .001])
	print("BATTLE UI %s" % ("ALL RIGHT" if bad == 0 else "%d BAD" % bad)); quit(bad)
