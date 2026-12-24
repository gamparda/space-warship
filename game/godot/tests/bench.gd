extends Node
## The same still scenes every time: speed per part and pictures to compare.  godot --path game/godot -- --bench OUTDIR [probe]
var main: Node; var out := ""; var probe := false; var only := ""; var more: Array = []; var c := []; var t := []
const SHIPS := [[Vector3(5200, 900, -2600), 1], [Vector3(1500, 300, -1900), 0], [Vector3(3900, -500, 2500), 0], [Vector3(16000, 2000, -9000), 0], [Vector3(24000, 900, 5000), 0], [Vector3(60000, 4000, 20000), 1], [Vector3(-20000, 3000, 30000), 0]]
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); out = a[a.find("--bench") + 1]; probe = a.has("probe"); Engine.time_scale = 0; (func(): Engine.max_fps = 0).call_deferred(); seed(7); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); if a.has("only"): only = a[a.find("only") + 1]
	run.call_deferred()
func wait(n: int) -> void: for i in n: await get_tree().process_frame
func gauge(n := 90) -> Dictionary:
	var v := get_viewport().get_viewport_rid(); var g := []; var s := 0.; await wait(12); var t0 := Time.get_ticks_usec()
	for i in n: await get_tree().process_frame; g.append(RenderingServer.viewport_get_measured_render_time_gpu(v)); s += RenderingServer.viewport_get_measured_render_time_cpu(v) + RenderingServer.get_frame_setup_time_cpu()
	g.sort(); return {gpu = g[n / 2], cpu = s / n, ms = (Time.get_ticks_usec() - t0) * .001 / n, draws = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), tris = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), objs = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME), vram = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) >> 20}
func show_(n: String) -> void:
	if only and n != only: return
	var r := await gauge(); print("BENCH %-12s gpu %6.2f ms  cpu %5.2f  frame %6.2f  draws %5d  objs %5d  tris %8d  vram %d" % [n, r.gpu, r.cpu, r.ms, r.draws, r.objs, r.tris, r.vram])
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out + "/" + n + ".png")
	if main.zoom.render_target_update_mode == SubViewport.UPDATE_ALWAYS: main.zoom.get_texture().get_image().save_png(out + "/" + n + "_zoom.png")
	if OS.get_cmdline_user_args().has("sizes"):          # is it the number of points or the shapes?
		var keep := get_viewport().scaling_3d_scale
		for sh in [true, false]:
			main.sun.shadow_enabled = sh
			for k in [.3, .45, .6, .8, 1.]: get_viewport().scaling_3d_scale = k; var q := await gauge(60); print("   size %.2f  shadow %d  gpu %6.2f" % [k, int(sh), q.gpu])
		get_viewport().scaling_3d_scale = keep; main.sun.shadow_enabled = true
	if not probe: return
	var base: float = r.gpu; var env: Environment = main.env; var vp := get_viewport()
	for k in [["sky", func(on): env.background_mode = Environment.BG_SKY if on else Environment.BG_COLOR], ["sunshadow", func(on): main.sun.shadow_enabled = on], ["ssao", func(on): env.ssao_enabled = on], ["glow", func(on): env.glow_enabled = on], ["msaa", func(on): vp.msaa_3d = Viewport.MSAA_2X if on else Viewport.MSAA_DISABLED], ["fxaa", func(on): vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if on else Viewport.SCREEN_SPACE_AA_DISABLED],
			["guts", func(on): for s in ships(): for g in s.guts: g.visible = on], ["hullpre", func(on): vp.use_occlusion_culling = false], ["hulls", func(on): for s in main.find_children("*", "ShipView", true, false): if s.hull: s.hull.visible = on], ["blocks", func(on): for s in main.find_children("*", "MultiMeshInstance3D", true, false): s.visible = on], ["ships", func(on): for s in ships(): s.visible = on]]:
		k[1].call(false); var q := await gauge(40); k[1].call(true); print("   without %-10s gpu %6.2f  (costs %5.2f)  draws %d tris %d" % [k[0], q.gpu, base - q.gpu, q.draws, q.tris])
func ships() -> Array: return main.get_children().filter(func(x): return x is ShipView and (x == main.title[main.get_meta("c", 1)] or x in more))
func view(yaw: float, pitch: float, d: float, at := Vector3.ZERO, fov := 50.) -> void:
	var f := Vector3(cos(pitch) * cos(yaw), sin(pitch), -cos(pitch) * sin(yaw)); main.cam.fov = fov; main.cam.look_at_from_position(at - f * d + Vector3.UP * d * .17, at + f * d); main.fx.cam_pos = main.cam.position; main.fx.tick(0., Vector3(120, 0, 0), 0.)
func pick(k: int) -> void: main.set_meta("c", k); main.show_title(k)
func run() -> void:
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true); main.set_process(false); main.hud.visible = false; main.zoom.render_target_update_mode = SubViewport.UPDATE_DISABLED; seed(7)
	for v in main.title: if v: v.update(0., {thr = .8, heat = .55, spool = 0., inertia = 0, debt = 0., alpha = Vector3.ZERO})
	await wait(5)
	pick(0); view(.5, -.2, 520); await show_("cruiser")
	pick(1); view(.5, -.2, 520 * 15 * 1.25); await show_("titan")
	view(2.4, -.15, 2600, Vector3(1200, 500, 600)); await show_("titan_near")
	view(1.2, .1, 700, Vector3(-900, 700, 0)); await show_("titan_close")
	# hurt: a third of the cells near the bow and side gone
	var T: ShipView = main.title[1]; var live := T.alive.duplicate(); for i in live.size(): if live[i] and T.cell_pos(i).distance_to(Vector3(1500, 500, 500)) < 420: live[i] = 0
	T.sync({ver = 1, full = 1, live = live, flips = []}); T.hot.clear(); view(2.4, -.15, 2600, Vector3(1200, 500, 600)); await show_("titan_hurt")
	for s in SHIPS: var v := ShipView.new(); main.add_child(v); v.setup(JSON.parse_string(FileAccess.get_file_as_string("res://title_%s.json" % ["design", "titan"][s[1]]))); v.position = s[0]; v.rotation = Vector3(.2, s[0].x * .01, .1); v.update(0., {thr = 1., heat = .5, spool = 0., alpha = Vector3.ZERO}); more.append(v)
	for k in 60: main.fx.shoot(k, Vector3(300 + k * 70, sin(k * 3.) * 500, cos(k * 5.) * 900), Vector3.ZERO, Vector3(900, 0, 50. * sin(k)), k % 4 == 0, k % 2 == 0, 0.)
	for k in 300: main.fx.debris(Vector3(500 + randf() * 3000, randf() * 1500 - 700, randf() * 3000 - 1500), Vector3.ZERO, 8.)
	for k in 24: main.fx.missile(k, Vector3(2000 + k * 60, 400, -900 + k * 90), Vector3.RIGHT * 40, Vector3.ZERO, 1 + k % 2, 0., 0.); for j in 40: main.fx._lay(main.fx.trails[k], Vector3(2000 + k * 60 - (40 - j) * 45, 400 + sin(j * .3) * 40, -900 + k * 90))
	view(.35, -.12, 520 * 15 * 1.25); await show_("fleet")
	var z: Vector3 = SHIPS[3][0]; main.zoom_cam.fov = 13; main.zoom_cam.look_at_from_position(z - z.normalized() * 1000, z); main.zoom.render_target_update_mode = SubViewport.UPDATE_ALWAYS; await show_("fleet_zoom")
	main.zoom.render_target_update_mode = SubViewport.UPDATE_DISABLED
	var a := Time.get_ticks_usec(); for i in 200: main.fx.tick(0., Vector3(120, 0, 0), 0.)
	var b := Time.get_ticks_usec(); for i in 200: for v in more: v.update(.01, {thr = 1., heat = .5, spool = 0., alpha = Vector3(.001, 0, 0)})
	var d := Time.get_ticks_usec(); print("SCRIPT fx.tick %.3f ms   8 ships update %.3f ms" % [(b - a) * .001 / 200, (d - b) * .001 / 200])
	for s in more: s.queue_free()
	more.clear(); pick(1); var wd: Vector3 = main.space.shine_dir; view(atan2(-wd.z, wd.x), asin(wd.y), 9000); await show_("world")          # the planet fills the picture behind the ship
	main.fx.visible = false; view(.6, .3, 100, Vector3(0, 90000, 0)); await show_("sky_only")
	print("BENCH DONE"); get_tree().quit()
