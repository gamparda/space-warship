extends Node
## Leaving out the rooms behind shut doors must not change the picture.   -- --doors OUTDIR PORT   (compares every view with one where everything is drawn)
var main: Node3D; var dir := ""; var bad := 0
func shot(all: bool, p: Vector3, yaw: float, pitch: float) -> Image:
	var I: Interior = main.inside; I.seated = false; I.seat_k = 0.; I.pos = p; I.yaw = yaw; I.pitch = pitch; I.vel = Vector3.ZERO; I.force = {hot = 0, dark = 0., dgr = [], spool = 0., e = .9, heat = .3}; I.in_t = -1e9 if all else 9.
	for i in 40: await get_tree().process_frame
	await RenderingServer.frame_post_draw; return get_viewport().get_texture().get_image()
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--doors"); dir = a[i + 1]; main.play.call_deferred("127.0.0.1", "시험", true, 0, int(a[i + 2]), 0, "spine", [0, 0, 0, 0], "new")
	while main.st.is_empty(): await get_tree().process_frame
	await get_tree().create_timer(2.).timeout; main.inside.enter(); await get_tree().create_timer(1.).timeout; var n := 0
	for v in [["bridge_to_door", Vector3(3.2, 0, 0), PI], ["bridge_side", Vector3(2., 0, 2.2), 2.5], ["corridor_fwd_near", Vector3(-3.7, 0, 0), 0.], ["corridor_fwd_side", Vector3(-3.7, 0, .7), .35], ["corridor_fwd_far", Vector3(-12, 0, .5), 0.], ["corridor_aft_near", Vector3(-36.5, 0, 0), PI], ["corridor_aft_side", Vector3(-36.5, 0, -.7), PI + .35], ["corridor_aft_far", Vector3(-28, 0, 0), PI], ["reactor_to_door", Vector3(-42.4, 0, 0), 0.], ["reactor_side", Vector3(-42.4, 0, .8), .4]]:
		for pitch in [0., .5]:
			var x := await shot(true, v[1], v[2], pitch); var y := await shot(false, v[1], v[2], pitch); var name_ := "%s%s" % [v[0], "_up" if pitch else ""]; x.save_png("%s/%s_all.png" % [dir, name_]); y.save_png("%s/%s_cut.png" % [dir, name_]); x.resize(200, 112, Image.INTERPOLATE_BILINEAR); y.resize(200, 112, Image.INTERPOLATE_BILINEAR); var off := 0
			for q in 200 * 112: var c := x.get_pixel(q % 200, q / 200); var d := y.get_pixel(q % 200, q / 200); off += int(absf(c.r - d.r) + absf(c.g - d.g) + absf(c.b - d.b) > .18)
			var ok := off < 60; bad += int(not ok); n += 1; print("DOORS %s %s: %.2f%% different" % ["ok  " if ok else "FAIL", name_, off / 224.])
	print("DOORS DONE ", "PASSED" if bad == 0 else "FAILED %d of %d" % [bad, n]); main.net.quit_server(); get_tree().quit(bad)
