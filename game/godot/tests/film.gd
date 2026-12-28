extends Node
## Motion blur and the eye: a ship flying past, the same with the camera turning, a warp; what it costs.   godot -- --film OUTDIR
var main: Node; var dir := ""; var v: ShipView; var turn := 0.; var go := 0.; var x := 0.; var yaw := 0.
func wait(n: int) -> void: for i in n: await get_tree().process_frame
func snap(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, n])
func gauge() -> float:
	var g := []; for i in 60: await get_tree().process_frame; g.append(RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()))
	g.sort(); return g[30]
func _process(_dt: float) -> void:
	if not v: return
	x += go; yaw += turn; if x > 260.: x = -260.
	v.position = Vector3(x, -20, -420); main.cam.transform = Transform3D(Basis(Vector3.UP, yaw), Vector3.ZERO); main.cam.fov = 50.
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); dir = a[a.find("--film") + 1]; await wait(20); main.set_process(false); main.hud.visible = false; for t in main.title: if t: t.visible = false
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 60; RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	v = ShipView.new(); main.add_child(v); v.setup(JSON.parse_string(FileAccess.get_file_as_string("res://title_frigate.json"))); await wait(30); var B: Blur = main.blur; print("FILM blur there: ", B != null)
	if B == null: get_tree().quit(1); return
	B.shutter = .5; go = 9.; await wait(20); while absf(x) > 20.: await wait(1)
	await snap("pass"); B.dbg = 1.; await wait(2); await snap("speed"); B.dbg = 0.
	go = 0.; x = 0.; turn = .012; yaw = -.15; await wait(12); await snap("turn"); B.turn = 1.; await wait(4); await snap("turn_on"); B.turn = 0.; turn = 0.; yaw = 0.; await wait(3); await snap("still")
	B.zoom = .16; await wait(3); await snap("warp"); B.zoom = 0.; go = 9.
	Engine.max_fps = 0; await wait(30); var on := await gauge(); main.cam.compositor = null; await wait(30); var off := await gauge(); print("FILM gpu %.2f ms with, %.2f without; ran %d times" % [on, off, B.ran]); get_tree().quit()
