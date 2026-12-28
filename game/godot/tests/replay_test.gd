extends Node
## A kept fight played back through the real screen, no server.   -- [--touch] --replay FILE OUTDIR ME
var main: Node3D; var dir := ""; var bad := 0
func check(c: bool, s: String) -> void: print("REPLAY %s %s" % ["ok  " if c else "FAIL", s]); bad += int(not c)
func wait(s: float) -> void: await get_tree().create_timer(s).timeout
func snap(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, n])
func key(k: int) -> void:
	for d in [true, false]: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = d; Input.parse_input_event(e); await wait(.05)
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--replay"); dir = a[i + 2]; await wait(1.)
	if a[i + 1] == "live": await live(int(a[i + 3])); return
	var b := FileAccess.get_file_as_bytes(a[i + 1]); var n: String = main.reels.keep_(b, int(a[i + 3])); check(n != "", "kept as %s" % n); var L: Array = main.reels.list(); check(L.size() == 1, "one in the list")
	main.hud.open_page("다시보기"); await wait(.8); await snap("list"); var t0 := Time.get_ticks_msec(); main.open_replay(L[0]); print("open %d ms" % (Time.get_ticks_msec() - t0)); var r: Replay = main.replay; check(r != null, "open"); await wait(3.); await snap("start"); check(r.views.size() > 0, "%d ships drawn" % r.views.size())
	var K: Array = r.ui.marks.filter(func(m): return m[1] == 0); var at: float = K[0][0] if K.size() else r.R.len * .5; r.seek(at - 1.5); await wait(2.4); await snap("kill")
	r.set_mode(Replay.WHOLE); await wait(2.); await snap("whole"); r.set_mode(Replay.AUTO); r.seek(maxf(0., at - 6.)); await wait(5.); await snap("auto"); r.set_mode(Replay.FREE); r.push = Vector3(0, 0, 1); await wait(1.); await snap("free")
	await key(KEY_M); r.set_mode(Replay.FOLLOW); await wait(.8); await snap("map"); await key(KEY_M); await key(KEY_H); await wait(.5); await snap("clean"); await key(KEY_H); r.play(false); var T0 := r.T; await wait(.6); check(r.T == T0, "stands still"); await key(KEY_LEFT); await wait(.2); check(absf(r.T - maxf(0., T0 - 10.)) < .1, "10 s back")
	r.play(true); r.speed = 8.; var f0 := Engine.get_frames_drawn(); t0 = Time.get_ticks_msec(); await wait(3.); print("fps at 8x %.0f" % ((Engine.get_frames_drawn() - f0) * 1000. / (Time.get_ticks_msec() - t0))); r.speed = 1.
	r.speed = 1.; r.play(true)                           # where the time of a picture goes, in the thickest of the fight
	var most := 0; var mt := 0.; for q in r.R.times.size(): var n9 := r.R.pic(q); if n9.m.size() + n9.S.size() > most: most = n9.m.size() + n9.S.size(); mt = n9.t
	r.seek(mt); r.set_mode(Replay.WHOLE); await wait(1.); r.cost = {}; f0 = Engine.get_frames_drawn(); t0 = Time.get_ticks_msec(); await wait(3.); var fr := maxi(1, Engine.get_frames_drawn() - f0)
	print("thickest: %d ships, %d missiles, %d paths, %.0f fps; ms a picture: %s" % [r.now.size() - 2, r.now.m.size(), r.rods.visible_instance_count, fr * 1000. / (Time.get_ticks_msec() - t0), ", ".join(r.cost.keys().map(func(k): return "%s %.2f" % [k, r.cost[k] / 1000. / fr]))]); await snap("thick")
	# the armour after a jump there and back is the same as after playing on
	r.play(false); r.seek(r.R.len * .8); var A := {}
	for k in r.live: A[k] = r.live[k].live.duplicate()
	r.seek(0.); r.seek(r.R.len * .8); check(A.keys().all(func(k): return r.live[k].live == A[k]), "armour the same after a jump back"); await wait(.5)
	await key(KEY_ESCAPE); await wait(.5); check(main.replay == null and main.hud.visible, "closed"); await snap("closed"); print("REPLAY DONE %s" % ("PASSED" if bad == 0 else "FAILED")); get_tree().quit(bad)
func live(port: int) -> void:                        ## a fight of our own, watched in the middle of the game and once more after it was broken off
	main.play("127.0.0.1", "함장", true, 4, port, 0, "strike"); while main.st.is_empty(): await get_tree().process_frame
	await wait(1.); main.net.send("xo 1"); await wait(28.); main.net.send("reel cut"); for q in 60: if main.reels.list().is_empty(): await wait(.1)
	var L: Array = main.reels.list(); check(L.size() == 1, "kept without asking"); if L.is_empty(): get_tree().quit(1); return
	await key(KEY_ESCAPE); await wait(.4); check(main.hud.sheet.visible, "Esc still opens the menu"); await snap("live_menu"); main.hud.reels(true); await wait(.4); await snap("live_list"); check(main.menu_open(), "the list is a menu"); main.open_replay(L[0]); await wait(2.); await snap("live_play"); check(main.replay == null or not main.hud.visible, "plays over the game")
	main.close_replay(); await wait(.5); check(main.hud.visible and main.ships.values().all(func(n): return n.visible), "back in the game"); await snap("live_back"); await wait(12.); main.net.send("reel cut"); await wait(2.); print("kept now: %d" % main.reels.list().size()); print("REPLAY DONE %s" % ("PASSED" if bad == 0 else "FAILED")); main.net.quit_server(); get_tree().quit(bad)
