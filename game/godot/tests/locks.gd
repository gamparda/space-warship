extends SceneTree
## Every ship at the collar of a harbour, seen from ahead and from above.   godot -s tests/locks.gd -- OUTDIR [kinds]
func _initialize() -> void: run()
func run() -> void:
	await process_frame; var a := OS.get_cmdline_user_args(); var vp := SubViewport.new(); vp.size = Vector2i(900, 560); vp.own_world_3d = true; vp.msaa_3d = Viewport.MSAA_4X; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(vp)
	var e := WorldEnvironment.new(); var v := Environment.new(); v.background_mode = Environment.BG_COLOR; v.background_color = Color(.03, .04, .06); v.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; v.ambient_light_color = Color(.55, .68, .85); v.ambient_light_energy = .7; v.tonemap_mode = Environment.TONE_MAPPER_ACES; v.tonemap_exposure = 1.3; e.environment = v; vp.add_child(e)
	var sun := DirectionalLight3D.new(); sun.light_energy = 2.; sun.rotation_degrees = Vector3(-42, 30, 0); sun.shadow_enabled = true; sun.directional_shadow_max_distance = 3000.; vp.add_child(sun)
	var cam := Camera3D.new(); vp.add_child(cam); cam.current = true; cam.fov = 40.; var M := {}
	for q in [["hull", Color(.44, .45, .47)], ["dark", Color(.15, .16, .175)], ["red", Color(.6, .1, .05)]]: var m := StandardMaterial3D.new(); m.albedo_color = q[1]; m.metallic = .4; m.roughness = .5; M[q[0]] = m
	var lm := ShaderMaterial.new(); lm.shader = Shader.new(); lm.shader.code = "shader_type spatial; uniform vec3 glow; void fragment() { ALBEDO = vec3(.3); EMISSION = glow; }"; M.lamp = lm
	for k in Fleet.TITLE.size():
		if k == 1 or a.size() > 1 and not str(k) in a.slice(1): continue
		var D: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://title_%s.json" % Fleet.TITLE[k])); var s := ShipView.new(); vp.add_child(s); s.setup(D); var L: float = ShipView.LEN[s.kind]; var at := Net.g(D.lock); var w: float = D.lockr
		var y := Gantry.new(); vp.add_child(y); y.setup(0, M); y.held = true; y.rotation.y = PI; y.update(9., 0., 0., w, D.boom); y.position = at - y.basis * Vector3(0, Gantry.DECK, Gantry.WALL - D.boom)
		cam.near = 1.; cam.far = 9000.; var im := Image.create(1800, 560, false, Image.FORMAT_RGBA8)
		for j in 2:
			var d: Vector3 = [Vector3(.8, .55, -.55), Vector3(.0, 1., -.12)][j].normalized(); var r: float = [clampf(L * .75, 90., 420.), L * 1.25][j]; cam.look_at_from_position(at + d * r, at + [Vector3.ZERO, Vector3(-at.x, 0, -at.z * .5)][j], Vector3.UP if j == 0 else Vector3.FORWARD)
			for i in 14: await process_frame
			var g := vp.get_texture().get_image(); g.convert(Image.FORMAT_RGBA8); im.blit_rect(g, Rect2i(0, 0, 900, 560), Vector2i(900 * j, 0))
		im.save_jpg("%s/lock_%02d_%s.jpg" % [a[0], k, Fleet.TITLE[k]], .85); print("LOCK ", k, " ", Fleet.TITLE[k]); s.free(); y.free()
	quit()
