extends Node
## Light through dust: the bridge with the sun in the windows, with and without, and what it costs.   -- --mist OUTDIR PORT
var main: Node3D; var dir := ""; var S := Vector3.ZERO
func wait(s: float) -> void: await get_tree().create_timer(s).timeout
func snap(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, n])
func _process(_dt: float) -> void: if S != Vector3.ZERO: main.inside.sun.look_at_from_position(S * 40., Vector3.ZERO, Vector3.UP)
func cost(v: Viewport) -> float:
	var s := 0.
	for i in 50: await get_tree().process_frame; s += RenderingServer.viewport_get_measured_render_time_gpu(v.get_viewport_rid()) / 50.
	return s
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--mist"); dir = a[i + 1]; process_priority = 500; Gfx.level = "high"; Opt.v.mist = true; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	main.play("127.0.0.1", "시험", true, 4, int(a[i + 2]), 1, "strike", []); while main.st.is_empty() or not main.ships.has(main.my_id): await wait(.1)
	await wait(2.); main.inside.toggle(); await wait(3.); var I: Interior = main.inside; I.over.visible = false; I.vp.msaa_3d = I.vp.msaa_3d; RenderingServer.viewport_set_measure_render_time(I.vp.get_viewport_rid(), true); print("MIST misty %s, halls %s, place %s, pos %s" % [Gfx.misty, I.halls, I.decks.place, I.pos])
	I.seated = false; I.seat_k = 0.
	for q in [["front", Vector3(.72, .42, .5), Vector3(4.6, 0, 0), 0., 0.], ["side", Vector3(.5, .5, -.72), Vector3(8., 0, 6.), .6, 0.]]:
		S = q[1].normalized(); I.pos = q[2]; I.yaw = q[3]; I.pitch = q[4]
		for on in [false, true]: Opt.v.mist = on; Gfx.mist(main); await wait(1.); await snap("m_%s_%d" % [q[0], int(on)]); print("MIST %s %s: %.2f ms" % [q[0], on, await cost(I.vp)])
	S = Vector3(.1, -1., .1); var keep: Dictionary = I.get("force") if I.get("force") else {}
	I.alarm = true; for q in [["alarm", Vector3(5., 0, 0), 0.], ["core", Vector3(-46., 0, 3.), 2.8]]:
		I.pos = q[1]; I.yaw = q[2]; I.decks.place = I.decks.where(I.pos); await wait(.6)
		for on in [false, true]:
			Opt.v.mist = on; Gfx.mist(main); for k in 40: I.alarm = true; for l in I.strobes: l.light_energy = 7.; await get_tree().process_frame
			await snap("m_%s_%d" % [q[0], int(on)])
	print("MIST DONE"); main.net.quit_server(); get_tree().quit()
