extends Node
## Shot at with every sensor gone: the picture has to say so, and where the shots come from.   SHIP_BLIND=1 … -- --blind OUTDIR PORT
var main: Node3D; var bad := 0
func check(c: bool, s: String) -> void: print("BLIND %s %s" % ["ok  " if c else "FAIL", s]); bad += int(not c)
func wait(s: float) -> void: await get_tree().create_timer(s).timeout
func snap(p: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(p)
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--blind"); await wait(1.)
	main.play("127.0.0.1", "시험", true, 1, int(a[i + 2]), 0, "spine"); while main.st.is_empty() or not main.ships.has(main.my_id): await wait(.1)
	await wait(3.); var see := OS.get_environment("SHIP_BLIND") == ""; check(main.blind() != see, "sensors %s" % ("work" if see else "gone")); print("BLIND contacts ", main.st.trk.size())
	if not see: check(main.st.trk.all(func(k): return k.has("pos") and k.pos.length() < 3.2e4), "only what the eye can reach is seen")
	var t0 := Net.now(); var n := 0
	while Net.now() - t0 < 150. and n < 3:
		if main.struck.size() and Net.now() - main.struck[-1][1] < .3:
			var d: Vector3 = main.struck[-1][0]; 
			for k in main.st.trk: var e: float = d.angle_to(k.pos if k.has("pos") else k.dir); check(e < .35, "points at the enemy, %.1f degrees off" % rad_to_deg(e))
			await snap("%s/blind%d.png" % [a[i + 1], n]); n += 1
			if n == 1: main.look(d); await wait(.4); await snap("%s/blind_look.png" % a[i + 1])
			if n == 2: main.look(d.cross(Vector3.UP)); await wait(.4); await snap("%s/blind_off.png" % a[i + 1])
			await wait(4.)
		await wait(.05)
	check(n > 0, "hit %d times within %.0f s" % [n, Net.now() - t0]); print("BLIND DONE ", "PASSED" if bad == 0 else "FAILED"); main.net.quit_server(); get_tree().quit()
