extends SceneTree
## The pictures of the ships in the yard and on the boards, taken from the real models.   godot -s tests/portrait.gd -- OUTDIR [kinds]
func _initialize() -> void: run()
func run() -> void:
	await process_frame; var a := OS.get_cmdline_user_args(); var vp := SubViewport.new(); vp.size = Vector2i(1280, 560); vp.transparent_bg = true; vp.own_world_3d = true; vp.msaa_3d = Viewport.MSAA_8X; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; vp.use_hdr_2d = false; root.add_child(vp)
	var e := WorldEnvironment.new(); var v := Environment.new(); v.background_mode = Environment.BG_COLOR; v.background_color = Color(0, 0, 0, 0); v.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; v.ambient_light_color = Color(.55, .68, .85); v.ambient_light_energy = .32; v.tonemap_mode = Environment.TONE_MAPPER_ACES; v.tonemap_exposure = 1.15; v.ssao_enabled = true; e.environment = v; vp.add_child(e)
	var sun := DirectionalLight3D.new(); sun.light_color = Color(1, .95, .87); sun.light_energy = 2.1; sun.rotation_degrees = Vector3(-38, 52, 0); sun.shadow_enabled = true; vp.add_child(sun)
	var rim := DirectionalLight3D.new(); rim.light_color = Color(.55, .75, 1); rim.light_energy = 1.1; rim.rotation_degrees = Vector3(-15, -140, 0); vp.add_child(rim)
	var cam := Camera3D.new(); vp.add_child(cam); cam.current = true; cam.fov = 14.
	for k in Fleet.TITLE.size():
		if a.size() > 1 and not str(k) in a.slice(1): continue
		var s := ShipView.new(); vp.add_child(s); s.setup(JSON.parse_string(FileAccess.get_file_as_string("res://title_%s.json" % Fleet.TITLE[k]))); var L: float = ShipView.LEN[s.kind]; sun.directional_shadow_max_distance = L * 9.; cam.fov = 14.; cam.near = L * .5; cam.far = L * 12.
		var d := Vector3(.62, .30, .72).normalized(); cam.look_at_from_position(d * L * 5., Vector3.ZERO)
		for q in s.find_children("*", "GeometryInstance3D", true, false): var t = q.material_override if q.material_override else q.mesh.surface_get_material(0) if q is MeshInstance3D and q.mesh and q.mesh.get_surface_count() else null; if t is ShaderMaterial and "blend_add" in t.shader.code or t is BaseMaterial3D and t.blend_mode == BaseMaterial3D.BLEND_MODE_ADD: q.visible = false          # a glow leaves a black square on a picture without a background
		for i in 50: await process_frame
		var im := vp.get_texture().get_image(); var r := im.get_used_rect(); print("PORTRAIT ", k, " ", r)
		# centre it and fill the picture
		var z := minf(1240. / r.size.x, 530. / r.size.y); var o := Vector2(r.get_center()) - Vector2(640, 280); cam.fov = 14. / z
		var px := tan(deg_to_rad(7.)) * L * 5. * 2. / 560.; var m := cam.basis.x * o.x * px - cam.basis.y * o.y * px; cam.position += m
		for i in 40: await process_frame
		im = vp.get_texture().get_image(); im.resize(960, 420, Image.INTERPOLATE_LANCZOS); im.save_webp("%s/ship_%s.webp" % [a[0], Fleet.TITLE[k]], true, .92); s.free()
	quit()
