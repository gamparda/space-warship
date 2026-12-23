extends Node
## Where the time of a frame goes in a real battle: scripts, drawing calls, the graphics card.   -- --load PORT [inside] --touch
var main: Node3D
func wait(n: int) -> void: for i in n: await get_tree().process_frame
func gauge(name_: String, n := 150) -> void:
	await wait(10); var v := get_viewport().get_viewport_rid(); var iv: RID = main.inside.vp.get_viewport_rid(); var zv: RID = main.zoom.get_viewport_rid(); var c := 0.; var g := 0.; var s := 0.; var f := []; var last := Time.get_ticks_usec()
	for i in n:
		await get_tree().process_frame; var t := Time.get_ticks_usec(); f.append((t - last) * .001); last = t; s += Performance.get_monitor(Performance.TIME_PROCESS) * 1000.; c += RenderingServer.get_frame_setup_time_cpu()
		for q in [v, iv, zv]: c += RenderingServer.viewport_get_measured_render_time_cpu(q); g += RenderingServer.viewport_get_measured_render_time_gpu(q)
	f.sort(); print("LOAD %-14s frame %6.2f  worst %6.2f | loop %6.2f  render cpu %5.2f  gpu %5.2f | draws %5d  prims %8d  nodes %d" % [name_, f[n / 2], f[-3], s / n, c / n, g / n, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), Performance.get_monitor(Performance.OBJECT_NODE_COUNT)])
func pipes() -> Array: return [Performance.PIPELINE_COMPILATIONS_CANVAS, Performance.PIPELINE_COMPILATIONS_MESH, Performance.PIPELINE_COMPILATIONS_SURFACE, Performance.PIPELINE_COMPILATIONS_DRAW, Performance.PIPELINE_COMPILATIONS_SPECIALIZATION].map(func(q): return int(Performance.get_monitor(q)))
func hitch(sec: float) -> void:                      ## every frame that took much longer than its neighbours, and what was new in it
	var t0 := Time.get_ticks_usec(); var last := t0; var n := 0; var sum := 0.; var p := pipes(); var k: int = main.net.buf.size() if "buf" in main.net else 0
	while Time.get_ticks_usec() - t0 < sec * 1e6:
		await get_tree().process_frame; var t := Time.get_ticks_usec(); var d := (t - last) * .001; last = t; n += 1; sum += d; var q := pipes()
		if d > 7.: print("LOAD hitch at %5.2f s  %6.1f ms  ships %d  contacts %d  pipelines %s" % [(t - t0) * 1e-6, d, main.ships.size(), main.st.trk.size() if main.st.has("trk") else 0, range(5).map(func(i): return q[i] - p[i])])
		p = q
	print("LOAD mean %.2f ms of %d frames" % [sum / n, n])
func time(name_: String, c: Callable, n := 60) -> void:
	var s := 0; for i in n: await get_tree().process_frame; var t := Time.get_ticks_usec(); c.call(); s += Time.get_ticks_usec() - t
	print("LOAD   %-22s %6.3f ms a call" % [name_, s * .001 / n])
func rules() -> void:                                ## a made-up tablet: does the size of the picture settle where it keeps up?
	for q in [["weak", 40., 0.], ["strong", 7., 0.], ["slow processor", 8., 40.]]:
		Gfx.ease = 1.; Gfx.trim = 0; Gfx.slow_t = 0.; Gfx.good_t = 0.; Gfx.hold_ = 0.; var n := 0; var late := 0; var goal := 1000. / 45.
		for i in 400:
			var g: float = q[1] * (.25 + .75 * Gfx.ease * Gfx.ease) * [1., .85, .75, .75][Gfx.trim]; var ms := maxf(maxf(goal, g), q[2]); Gfx.hold_ = maxf(0, Gfx.hold_ - .5); var d := Gfx.step(ms, g, goal); late += int(i > 40 and ms > goal * 1.12)
			if d: n += 1; Gfx._change(main, d)
		print("LOAD rule %-15s ease %.2f trim %d  changes %d  late after 20 s: %d of 360" % [q[0], Gfx.ease, Gfx.trim, n, late])
	Gfx.ease = 1.; Gfx.trim = 0; Gfx.apply(main)
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); for q in [get_viewport(), main.inside.vp, main.zoom]: RenderingServer.viewport_set_measure_render_time(q.get_viewport_rid(), true)
	await wait(30); if a.has("rules"): rules(); print("LOAD DONE"); get_tree().quit(); return
	Engine.max_fps = 0; await gauge("menu"); main.play("127.0.0.1", "시험", true, 6, int(a[a.find("--load") + 1]), 1 if a.has("titan") else 0, "strike", [], ""); while main.st.is_empty(): await get_tree().process_frame
	main.net.send("radar 1"); if a.has("hitch"): await hitch(24.); print("LOAD DONE"); main.net.quit_server(); get_tree().quit(); return
	await get_tree().create_timer(9.).timeout; Engine.max_fps = 0; var H: Control = main.hud; await gauge("battle")
	if a.has("inside"): main.inside.enter(); await get_tree().create_timer(2.).timeout; Engine.max_fps = 0; await gauge("inside")
	H.visible = false; await gauge("no hud"); H.visible = true
	if H.tui: H.tui.visible = false; H.tui.set_process(false); await gauge("no touch ui"); H.tui.visible = true; H.tui.set_process(true)
	main.fx.visible = false; await gauge("no fx"); main.fx.visible = true; main.space.visible = false; await gauge("no space"); main.space.visible = true
	await time("main._process", func(): main._process(.001)); await time("hud._process", func(): H._process(.001)); await time("net.state", func(): main.net.state()); await time("net._process", func(): main.net._process(.001))
	await time("space.update", func(): main._around(.001)); await time("fx.tick", func(): main.fx.tick(.001, Vector3.ZERO, main.frame_no)); if H.tui: await time("touch._process", func(): H.tui._process(.001))
	for s in main.ships.values(): await time("ship %d cells" % s.alive.size(), func(): s.update(.001, main.st.me), 20)
	print("LOAD DONE"); main.net.quit_server(); get_tree().quit()
