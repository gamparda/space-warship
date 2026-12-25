extends Node
## One look down the corridor in every picture level: how sharp it is and what it costs.   -- --crisp OUTDIR PORT
var main: Node3D; var dir := ""
func wait(s: float) -> void: await get_tree().create_timer(s).timeout
func look(n: String) -> void:
	await wait(1.2); var vp: SubViewport = main.inside.vp; RenderingServer.viewport_set_measure_render_time(vp.get_viewport_rid(), true); var rt := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(rt, true); var r := 0.; await wait(.3); var g := 0.; for i in 60: await get_tree().process_frame; g += RenderingServer.viewport_get_measured_render_time_gpu(vp.get_viewport_rid()); r += RenderingServer.viewport_get_measured_render_time_gpu(rt)
	await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); im.save_png("%s/%s.png" % [dir, n]); print("CRISP %s: rooms %.2f ms, screen %.2f ms on the graphics chip, drawn at %s x %.2f" % [n, g / 60., r / 60., vp.size, vp.scaling_3d_scale])
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--crisp"); dir = a[i + 1]; await wait(1.); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	main.play("127.0.0.1", "시험", true, 1, int(a[i + 2]), 1, "none", [0, 0, 0, 0, 0, 0, 0, 0], "new"); while main.st.is_empty() or not main.ships.has(main.my_id): await wait(.1)
	await wait(3.); main.inside.enter(); await wait(2.); var I: Interior = main.inside; I.seated = false; I.seat_k = 0.; I.pos = Vector3(-4, 0, 0); I.yaw = PI; I.pitch = 0.; await wait(5.)
	Gfx.lean = false; Gfx.level = "fast"; Gfx.apply(main); Opt.v.sharp = 0.; Opt.sharpen(); I.vp.scaling_3d_scale = .75; I.vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA; I.vp.anisotropic_filtering_level = Viewport.ANISOTROPY_4X; await look("old_fast")
	Opt.v.sharp = .35; Opt.sharpen()
	for l in ["fast", "normal", "high"]: Gfx.level = l; Gfx.apply(main); await look("new_" + l)
	Gfx.level = "light"; Gfx.lean = true; Gfx.apply(main); await look("light_sharp"); Opt.v.sharp = 0.; Opt.sharpen(); await look("light_plain"); Opt.v.sharp = .35; Opt.sharpen(); await look("light_sharp2")
	print("CRISP DONE"); main.net.quit_server(); get_tree().quit()
