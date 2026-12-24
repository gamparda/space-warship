extends Node
## One fold after another without a server, photographed on the way.   --warp DIR name:strength,...
var main: Node3D
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--warp"); var dir := a[i + 1]; main.set_process(false); main.hud.visible = false; main.show_title(0); var v: ShipView = main.title[0]; var cam: Camera3D = main.cam; var sp: Space = main.space; var here := 0; await get_tree().create_timer(.4).timeout; Space.load_all()
	for w in a[i + 2].split(","):
		var n: String = w.get_slice(":", 0); var h := int(w.get_slice(":", 1)); var g := -1; for s in Space.systems: if s.name == n: g = s.id
		var S0: Dictionary = Space.systems[here]; var at: Array = Space.arena() if here == 0 else sp.o.duplicate(); var c: Vector3 = (Space.systems[g].at - S0.at).normalized(); var T: float = NavUI.toll(S0.at.distance_to(Space.systems[g].at), h).time; v.basis = Basis(c, Vector3.UP.cross(c).normalized().cross(c) * -1., Vector3.ZERO); var z := c.cross(Vector3.UP).normalized(); v.basis = Basis(c, z.cross(c), z)
		var F := [.03, .12, .2, .3, .4, .5, .62, .74, .84, .92, .97, .995]; var k := 0; var t := 0.; var worst := 0.; var last := Vector3.ZERO; var up := Vector3.UP
		cam.look_at_from_position(-c * 460. + up * 90., c * 400. + up * 90., up)
		while t < T + 3.:
			t += 1. / 60.; var q := Time.get_ticks_usec(); var p := t / T
			if p < 1.: sp.update(1. / 60., here, at, p, g, 0., h)
			else: sp.update(1. / 60., g, sp._landing(g, c, h).map(func(x): return x * 1.12))
			worst = maxf(worst, (Time.get_ticks_usec() - q) * .001); var s: Vector3 = sp.sun_dir; main.sun.look_at_from_position(s * 10., Vector3.ZERO, Vector3.UP if absf(s.y) < .95 else Vector3.RIGHT); main.sun.light_energy = 3.4 * sp.sun_k; main.sun.light_color = sp.sun_col; v.update(1. / 60., {thr = 1., heat = .3, alive = 1})
			cam.fov = 50. + 14. * sp.travel; await get_tree().process_frame
			var f: float = F[k] if k < F.size() else [1., 1. + 2.5 / T][k - F.size()] if k < F.size() + 2 else 9.
			if p >= f: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%d_%02d.png" % [dir, g, k]); print("WARP %s %.3f behind %.5f ahead %.5f speed %.4f pass %s" % [n, p, sp.cov, sp.rem, sp.speed, sp.pass_]); k += 1
		print("WARP %s update worst %.1f ms, stars near the way %s" % [n, worst, sp.by.map(func(b): return "%s %.1f" % [b[2], b[3]])]); here = g
	print("WARP DONE fps %d" % Engine.get_frames_per_second()); get_tree().quit()
