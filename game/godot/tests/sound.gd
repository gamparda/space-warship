extends Node
## Is anything heard, and from the right side? godot -- --sound PORT   (runs with --audio-driver Dummy: the mixer works, nobody hears it)
var main: Node; var bad := 0; var low := {}
func check(c: bool, s: String) -> void: print("SOUND %s %s" % ["ok  " if c else "FAIL", s]); bad += int(not c)
func wait(s: float) -> void: await get_tree().create_timer(s).timeout
func peak(b: String) -> Vector2: var i := AudioServer.get_bus_index(b); return Vector2(AudioServer.get_bus_peak_volume_left_db(i, 0), AudioServer.get_bus_peak_volume_right_db(i, 0))
func most(b: String, t: float) -> Vector2:
	var m := Vector2(-200, -200); var e := Time.get_ticks_msec() + int(t * 1000)
	while Time.get_ticks_msec() < e: await get_tree().process_frame; m = m.max(peak(b))
	return m
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var S: Sfx = main.sfx; await wait(1.)
	check(Sfx.have("gun1") and S.bank.gun is Array, "the files are there"); check(main.music.on and main.music.p.playing, "music on the title page"); await wait(1.5); var q := await most("Music", 1.); check(q.x > -40., "it is heard: %.0f dB" % q.x)
	main.play("127.0.0.1", "귀", true, 2, int(a[a.find("--sound") + 1]), 0, "strike"); while main.st.is_empty() or not main.ships.has(main.my_id): await get_tree().process_frame
	await wait(1.); main.set_process(false); S.drive.volume_db = -80.; await wait(6.); var c: Transform3D = main.cam.global_transform
	for r in [["left", -1.], ["right", 1.]]:
		for p in S.out: p.stop()
		await wait(.9)          # the echo of the one before
		S.at("hit", c * Vector3(r[1] * 300., 0, -20), 0.); q = await most("Hull", .5); check((q.y - q.x) * r[1] > 3., "a hit on the %s: %.0f %.0f dB" % [r[0], q.x, q.y])
	for p in S.out: p.stop()
	S.at("far", c * Vector3(0, 0, -400)); var n := await most("Hull", .6); for p in S.out: p.stop()
	await wait(.6); S.at("far", c * Vector3(0, 0, -20000)); var f := await most("Hull", .6); check(f.x < n.x - 8., "fainter from afar: %.0f, %.0f dB" % [n.x, f.x])
	main.set_process(true); main.net.send("xo 1"); await wait(12.); print("in a fight: heat %.2f, layers %s" % [main.music.heat, main.music.vol]); q = await most("Master", 3.); check(q.x < .1 and q.x > -30., "whole mix %.1f dB" % q.x)
	main.inside.enter(); await wait(2.5); var I: Interior = main.inside; print("inside: cut at %.0f Hz, echo %.2f/%.2f, room %s" % [S.hull.cutoff_hz, S.space.room_size, S.space.wet, I.decks.place]); check(S.hull.cutoff_hz < 1500., "outside is dull from inside")
	for s in ["pumps", "servers", "switchgear", "galley"]:
		if not I.decks.R.has(s): continue
		var r: Dictionary = I.decks.R[s]; I.seated = false; I.seat_k = 0.; I.decks._deck(r.deck); I.pos = r.D - Decks.OUT[r.side] * 1.4; await wait(2.5)
		var t := "" ; for h in I.decks.hear: t += "%s %.0f dB%s  " % [h.s, h.p.volume_db, "" if h.p.playing else " (off)"]
		q = await most("Room", .5); print("at the door of %s: %s; room bus %.0f %.0f; echo %.2f" % [s, t, q.x, q.y, S.space.wet])
	q = await most("Room", .5); check(q.x > -45., "rooms are heard")
	print("SOUND DONE %s" % ("PASSED" if bad == 0 else "FAILED")); main.net.quit_server(); get_tree().quit(bad)
