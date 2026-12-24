class_name Rocks extends Node3D
## What stands round us in space, near enough to fly past: boulders of a belt, ice of a ring, wisps of a nebula. Only to look at; nothing here can be hit.
var rm := ShaderMaterial.new(); var pm := ShaderMaterial.new(); var stones: Array = []; var wisps: MultiMeshInstance3D; var amount := 0.; var cloud := 0.; var ro := [0., 0., 0.]; var po := [0., 0., 0.]; var box := 16000.; var here := -1; var U := 1.
static var meshes: Array = []

static func rock(k: int) -> ArrayMesh:               ## a ball, dented and split
	var f := FastNoiseLite.new(); f.seed = 40 + k; f.frequency = .8; f.fractal_octaves = 4; var g := FastNoiseLite.new(); g.seed = 7 + k; g.noise_type = FastNoiseLite.TYPE_CELLULAR; g.frequency = .9; var s := SphereMesh.new(); s.radius = 1.; s.height = 2.; s.radial_segments = 20 if Gfx.lean else 40; s.rings = 10 if Gfx.lean else 20; var A := s.get_mesh_arrays(); var V: PackedVector3Array = A[Mesh.ARRAY_VERTEX]
	for i in V.size(): var p := V[i]; V[i] = p * (.86 + .42 * f.get_noise_3dv(p * 1.4) + .30 * g.get_noise_3dv(p * 1.3))
	var N := PackedVector3Array(); N.resize(V.size()); var I: PackedInt32Array = A[Mesh.ARRAY_INDEX]; var same := {}
	for i in V.size(): var q := Vector3i(V[i] * 2000.); if not same.has(q): same[q] = i
	for i in range(0, I.size(), 3): var n := (V[I[i + 2]] - V[I[i]]).cross(V[I[i + 1]] - V[I[i]]); for j in 3: N[same[Vector3i(V[I[i + j]] * 2000.)]] += n
	for i in V.size(): N[i] = N[same[Vector3i(V[i] * 2000.)]].normalized()
	A[Mesh.ARRAY_VERTEX] = V; A[Mesh.ARRAY_NORMAL] = N; A[Mesh.ARRAY_TANGENT] = null; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A); return m

func _build() -> void:
	if stones.size(): return
	if meshes.is_empty(): for k in 3: meshes.append(rock(k))
	var tex: Texture2D = load("res://textures/detail.png"); rm.shader = load("res://shaders/rock.gdshader"); rm.set_shader_parameter("tex_a", tex); var R := RandomNumberGenerator.new(); R.seed = 11
	for k in 3:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = meshes[k]; mm.instance_count = 70 if Gfx.lean else 420
		for i in mm.instance_count: var s := minf(620., 11. * pow(R.randf(), -.8)); mm.set_instance_transform(i, Transform3D(Basis.from_euler(Vector3(R.randf(), R.randf(), R.randf()) * 6.28).scaled(Vector3.ONE * s), Vector3(R.randf(), R.randf(), R.randf()) * 16000.))
		var q := MultiMeshInstance3D.new(); q.multimesh = mm; q.material_override = rm; q.custom_aabb = AABB(-Vector3.ONE * 1e5, Vector3.ONE * 2e5); q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(q); stones.append(q)
	pm.shader = load("res://shaders/puff.gdshader"); var fn := FastNoiseLite.new(); fn.frequency = .012; fn.fractal_octaves = 5; fn.fractal_gain = .48; var nt := NoiseTexture2D.new(); nt.width = 256; nt.height = 256; nt.seamless = true; nt.noise = fn; nt.generate_mipmaps = true; pm.set_shader_parameter("tex_a", nt); var qm := QuadMesh.new(); var pw := MultiMesh.new(); pw.transform_format = MultiMesh.TRANSFORM_3D; pw.mesh = qm; pw.instance_count = 14 if Gfx.lean else 46
	for i in pw.instance_count: pw.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * R.randf_range(5e3, 1.4e4)), Vector3(R.randf(), R.randf(), R.randf()) * 6e4))
	wisps = MultiMeshInstance3D.new(); wisps.multimesh = pw; wisps.material_override = pm; wisps.custom_aabb = AABB(-Vector3.ONE * 1e5, Vector3.ONE * 2e5); wisps.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(wisps)

static func around(s: Dictionary, o: Array) -> Array:       ## [how many boulders 0..1, is it ice]
	for n in s.sites: if "소행성" in n.name and Space.gap(n.p, o) < 4e7: return [1., false]
	for b in s.bodies:
		if b.ring.y <= 0.: continue
		var d: Vector3 = Space.off(o, b.p); var h: float = d.dot(b.pole); var r: float = (d - b.pole * h).length(); if r > b.ring.x * .97 and r < b.ring.y * 1.03 and absf(h) < 9e4: return [clampf(1.2 - absf(h) / 7e4, 0., 1.), true]
	if s.id == 0: var a := Vector3(o[0], o[1], o[2]).length() / 1.496e11; if a > 2.1 and a < 3.4 and absf(o[2]) / 1.496e11 < .25: return [.45, false]
	return [0., false]

func update(dt: float, sp: Space, s: Dictionary, moved: Vector3, gone: bool) -> void:
	var w: Array = [0., false] if gone else around(s, sp.o); var fog: float = sp.pk_ if s.sky in [1, 2, 3, 4, 7] and not gone else 0.
	if w[0] <= 0. and fog <= .01 and amount < .01 and cloud < .01:
		if stones.size(): for q in stones: q.visible = false
		if wisps: wisps.visible = false
		return
	_build(); if amount < .02 and w[0] > 0.: rm.set_shader_parameter("base", Vector3(.62, .66, .70) if w[1] else Vector3(.125, .115, .105)); rm.set_shader_parameter("gloss", 1. if w[1] else 0.)
	amount = move_toward(amount, w[0], dt * .5); cloud = move_toward(cloud, fog, dt * .5); for q in stones: q.visible = amount > .01
	wisps.visible = cloud > .01; var step := moved.limit_length(1500. * maxf(U, 1.) * dt)
	for j in 3: ro[j] = fposmod(ro[j] + step[j] / box, 1.); po[j] = fposmod(po[j] + step[j] / 6e4, 1.)
	rm.set_shader_parameter("off", Vector3(ro[0], ro[1], ro[2])); rm.set_shader_parameter("amount", amount); rm.set_shader_parameter("clear", 700. if U < 4. else 5600.); rm.set_shader_parameter("box", box)
	pm.set_shader_parameter("off", Vector3(po[0], po[1], po[2])); pm.set_shader_parameter("amount", cloud * .5); var c: Color = s.get("tint", Color.WHITE); pm.set_shader_parameter("tint", Vector3(c.r, c.g, c.b))
