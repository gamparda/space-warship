extends SceneTree
## How much feet slide on the floor, with and without Gait: a square to walk with stops, turns on the spot, a seat.   godot -s tests/gait.gd -- OUTDIR
func _initialize() -> void: run()
func run() -> void:
	var dir: String = OS.get_cmdline_user_args()[0]; var R := Node3D.new(); root.add_child(R); var cam := Camera3D.new(); R.add_child(cam); cam.look_at_from_position(Vector3(3.4, 1.5, 3.6), Vector3(.6, .5, .6)); cam.fov = 42; var w := WorldEnvironment.new(); w.environment = Environment.new(); w.environment.background_mode = Environment.BG_COLOR; w.environment.background_color = Color("aeb8c2"); R.add_child(w)
	var f := MeshInstance3D.new(); var q := PlaneMesh.new(); q.size = Vector2(12, 12); f.mesh = q; var sm := ShaderMaterial.new(); var sh := Shader.new(); sh.code = "shader_type spatial; render_mode unshaded; varying vec3 w; void vertex() { w = VERTEX; } void fragment() { vec2 g = step(vec2(.94), fract(w.xz * 4.)); ALBEDO = mix(vec3(.62,.66,.70), vec3(.3,.35,.4), max(g.x, g.y)); }"; sm.shader = sh; f.material_override = sm; R.add_child(f)
	while not Crew.load_(): await process_frame
	var bad := 0; var got := {}
	for pass_ in 2:
		var C := Crew.new(null); var g := RandomNumberGenerator.new(); g.seed = 4; var p := C.make("crew", g, R); p.gait.active = pass_ == 1; for m in p.body: m.set_instance_shader_parameter("lit", Vector4(.45, .75, .85, .42))
		var sk: Skeleton3D = p.find_children("*", "Skeleton3D", true, false)[0]; var F := [sk.find_bone("foot.L"), sk.find_bone("foot.R")]; var last := [Vector3.ZERO, Vector3.ZERO]; var sum := {walk = 0., turn = 0., seat = 0.}; var n := 0; var worst := 0.; var pics: Array = []; var jump := 0.; var pw := Vector3.ZERO; var rest := sk.get_bone_global_rest(F[0]).origin.y; var here: Array = []
		sk.skeleton_updated.connect(func(): here.assign([sk.global_transform * sk.get_bone_global_pose(F[0]).origin, sk.global_transform * sk.get_bone_global_pose(F[1]).origin]))
		p.play("idle", 0.); p.path = PackedVector2Array([Vector2(1.6, 0), Vector2(1.6, 1.4), Vector2(0, 1.4), Vector2(0, 0)]); p.job = {p = Vector2.ZERO, yaw = 0., clip = "idle"}; var state := "walk"; var t := 0.
		for k in 900:
			await process_frame
			var dt := 1. / 60.; t += dt
			if state == "walk":
				if C._walk(p, dt, [], Vector3(0, 99, 0)): state = "turn"; t = 0.; p.play("idle", .3); p.ap.speed_scale = 1.
			elif state == "turn":
				p.yaw = lerp_angle(p.yaw, [1.6, 0., -2.2, 1.][mini(int(t), 3)], 1. - exp(-dt * 7.)); p.rotation.y = p.yaw
				if t > 4.: state = "seat"; t = 0.; p.job = {p = Vector2.ZERO, seat = Vector2(0, -.4), y = 0., yaw = 0., clip = "sit"}; C._arrive(p)
			elif state == "seat":
				C._walk(p, dt, [], Vector3(0, 99, 0)); if t > 1.6 and p.clip == "sit": C._rise(p)
			if here.size() == 2:
				var s := 9.; for i in 2: s = minf(s, Vector2(here[i].x - last[i].x, here[i].z - last[i].z).length())
				if k > 5 and state != "seat": sum[state] += s; worst = maxf(worst, s)          # one of the two carries the weight and should not move
				if k > 5: jump = maxf(jump, p.position.distance_to(pw))
				last = here.duplicate(); pw = p.position
			if pass_ == 1 and k % 30 == 10 and pics.size() < 24: pics.append(root.get_texture().get_image())
			if state == "seat" and t > 3.2: break
		got[pass_] = sum; print("GAIT %s: the standing foot slid %.2f m on the walk, %.2f m turning; fastest %.1f cm a frame; biggest step of the body %.1f cm" % ["with" if pass_ else "without", sum.walk, sum.turn, worst * 100., jump * 100.])
		if pass_ == 1:
			var S := Image.create(320 * 6, 320 * 4, false, Image.FORMAT_RGB8); for i in pics.size(): var im: Image = pics[i]; im = im.get_region(Rect2i(im.get_width() / 2 - im.get_height() / 2, 0, im.get_height(), im.get_height())); im.resize(320, 320); im.convert(Image.FORMAT_RGB8); S.blit_rect(im, Rect2i(0, 0, 320, 320), Vector2i(i % 6 * 320, i / 6 * 320))
			S.save_png(dir + "/gait.png")
			if jump > .06: bad += 1; print("GAIT BAD  the body jumps")
		p.queue_free(); C.free()
	for k in ["walk", "turn"]: if got[0][k] < .05 or got[1][k] > got[0][k] * .4: bad += 1; print("GAIT BAD  %s: still slides" % k)
	print("GAIT DONE %s" % ("PASSED" if bad == 0 else "FAILED")); quit(bad)
