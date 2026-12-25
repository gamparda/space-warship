extends SceneTree
## Everybody of the crew side by side, for a picture.   godot -s tests/lineup.gd -- OUTDIR [bare]     bare: without mouth and cheeks
const NAMES := {bridge = "함교", engine = "기관", medical = "의무", science = "과학", weapons = "무장", supply = "보급", crew = "승무원", galley = "조리"}
const DOES := {bridge = "salute", engine = "fix", medical = "tablet", science = "look", weapons = "salute", supply = "idle", crew = "wave", galley = "drink"}
var C: Crew; var bare: ArrayMesh; var root3: Node3D; var cam: Camera3D
func _initialize() -> void: run()
func person(dept: String, r: int, at: Vector3, clip: String) -> Crew.Person:
	var g := RandomNumberGenerator.new(); g.seed = r; var p: Crew.Person = C.make(dept, g, root3); p.position = at; p.play(clip if p.ap.has_animation(clip) else "idle", 0.)
	for m: MeshInstance3D in p.body:
		if m.name == "crew" and "bare" in OS.get_cmdline_user_args(): m.mesh = strip(m.mesh)
		m.set_instance_shader_parameter("lit", Vector4(.45, .75, .85, .42))
	return p
func strip(M: Mesh) -> ArrayMesh:
	if bare: return bare
	bare = ArrayMesh.new(); var A := M.surface_get_arrays(0); var I: PackedInt32Array = A[Mesh.ARRAY_INDEX]; var K: PackedColorArray = A[Mesh.ARRAY_COLOR]; var V: PackedVector3Array = A[Mesh.ARRAY_VERTEX]; var N := PackedInt32Array(); var gone := [0, 0]
	for i in range(0, I.size(), 3):
		var part := int(K[I[i]].r * 8.); var mouth := part == 5 and absf(V[I[i]].x) < .05
		if part == 7 or mouth: gone[int(mouth)] += 1
		else: N.append_array([I[i], I[i + 1], I[i + 2]])
	A[Mesh.ARRAY_INDEX] = N; bare.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A, [], {}, M.surface_get_format(0) & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS); print("LINEUP without ", gone); return bare
func tag(s: String, at: Vector3, size := 64) -> void:
	var l := Label3D.new(); l.text = s; l.font = load("res://fonts/NotoSansKR.ttf"); l.font_size = size; l.pixel_size = .002; l.outline_size = 0; l.modulate = Color("2b3440"); l.position = at; l.no_depth_test = true; l.font_size = 96; l.outline_size = 6; l.outline_modulate = l.modulate; l.pixel_size = .0014; root3.add_child(l)
func shot(n: String, eye: Vector3, at: Vector3, fov: float) -> void:
	cam.look_at_from_position(eye, at); cam.fov = fov
	for k in 30: await process_frame
	var im := root.get_texture().get_image(); if n != "all": im = im.get_region(Rect2i(0, 190, 1920, 640))
	im.save_png(OS.get_cmdline_user_args()[0] + "/" + n + ".png")
func fresh() -> void:
	if root3: root3.free()
	root3 = Node3D.new(); root.add_child(root3); var f := MeshInstance3D.new(); var q := PlaneMesh.new(); q.size = Vector2(60, 60); f.mesh = q; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color("c3ccd4"); f.material_override = m; root3.add_child(f)
func run() -> void:
	await process_frame; root.msaa_3d = Viewport.MSAA_8X
	var e := WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; e.environment.background_color = Color("c3ccd4"); root.add_child(e); cam = Camera3D.new(); root.add_child(cam); cam.current = true
	RenderingServer.global_shader_parameter_add("in_white", RenderingServer.GLOBAL_VAR_TYPE_VEC4, Vector4(1, .96, .9, 1.)); RenderingServer.global_shader_parameter_add("in_red", RenderingServer.GLOBAL_VAR_TYPE_VEC4, Vector4.ZERO); RenderingServer.global_shader_parameter_add("in_glow", RenderingServer.GLOBAL_VAR_TYPE_VEC4, Vector4.ZERO)
	Crew.scene = null; while not Crew.load_(): await process_frame
	C = Crew.new(null); var D := Crew.DEPT.keys(); fresh()
	for k in 8: person(D[k], 11 + k * 7, Vector3((k - 3.5) * .82, 0, 0), "idle"); tag(NAMES[D[k]], Vector3((k - 3.5) * .82, -.13, 0))
	await shot("line", Vector3(0, .95, 9.2), Vector3(0, .5, 0), 23.)
	fresh()
	for k in 8: person(D[k], 60 + k * 5, Vector3((k - 3.5) * .95, 0, 0), DOES[D[k]]); tag(NAMES[D[k]], Vector3((k - 3.5) * .95, -.13, 0))
	await shot("does", Vector3(0, .95, 9.2), Vector3(0, .5, 0), 26.)
	fresh()
	for r in 5: for k in 8: person(D[k], 200 + r * 31 + k * 3, Vector3((k - 3.5) * .9, 0, -r * 1.05), "idle")
	await shot("all", Vector3(0, 4.6, 9.5), Vector3(0, .35, -1.6), 27.)
	print("LINEUP ok"); C.free(); quit()
