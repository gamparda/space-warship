extends Node
## How a fight of many ships runs on the client: --brawl PORT BOTS SECONDS [OUTDIR]
var main: Node
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--brawl"); var bots := int(a[i + 2]); var secs := float(a[i + 3]); var out: String = a[i + 4] if a.size() > i + 4 else ""
	main.play.call_deferred("127.0.0.1", "시험", true, bots, int(a[i + 1]), 0, "strike"); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	while main.st.is_empty(): await get_tree().process_frame
	(func(): Engine.max_fps = 0).call_deferred(); var v := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(v, true)
	await get_tree().create_timer(12.).timeout; var F := []; var g := []; var c := []; var t0 := Time.get_ticks_usec(); var last := t0; var seen := 0; var most := 0; var dr := 0
	while Time.get_ticks_usec() - t0 < secs * 1e6:
		await get_tree().process_frame; var u := Time.get_ticks_usec(); F.append((u - last) * .001); last = u; g.append(RenderingServer.viewport_get_measured_render_time_gpu(v)); c.append(RenderingServer.viewport_get_measured_render_time_cpu(v) + RenderingServer.get_frame_setup_time_cpu()); most = maxi(most, main.ships.size()); seen = main.ships.size(); dr = maxi(dr, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	for q in [F, g, c]: q.sort()
	var p := func(q: Array, k: float) -> float: return q[int(k * (q.size() - 1))]
	print("BRAWL %d bots, %d ships shown (most %d): %.0f fps middling, frame 50%% %.1f  99%% %.1f  worst %.1f ms, gpu %.1f / %.1f, cpu %.1f, draws %d, vram %d MB" % [bots, seen, most, 1000. / p.call(F, .5), p.call(F, .5), p.call(F, .99), F[-1], p.call(g, .5), p.call(g, .99), p.call(c, .5), dr, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576])
	if out: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out + "/brawl%d.png" % bots)
	get_tree().quit()
