class_name FX extends Node3D
## Flashes, tracers, sparks, debris. Everything lives in a frame that follows the player's ship.
static var glow_mat: ShaderMaterial
static var line_mat: ShaderMaterial
static var quad: QuadMesh
static var trail_mat: ShaderMaterial; static var trail_i := PackedInt32Array()
var glows: Array = []; var lights: Array = []; var bits: Array = []; var mms: Array[MultiMesh] = []; var tracers := {}; var beams: Array = []
var flow := Vector3.ZERO; var dust_m := ShaderMaterial.new(); var dust_o := Vector3.ZERO; var dust_p: Array[Vector3] = []
var cam_pos := Vector3.ZERO; var U := 1.                 # U: size of our ship relative to the cruiser
var trails := {}; var tm := ImmediateMesh.new(); var lasers: Array = []; var heads: Array = []

static func mats() -> void:
	if glow_mat: return
	glow_mat = ShaderMaterial.new(); glow_mat.shader = load("res://shaders/glow.gdshader")
	line_mat = glow_mat.duplicate(); line_mat.set_shader_parameter("line", true)
	trail_mat = ShaderMaterial.new(); trail_mat.shader = load("res://shaders/trail.gdshader"); for i in 50: trail_i.append_array([i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3])
	quad = QuadMesh.new(); quad.custom_aabb = AABB(-Vector3.ONE, Vector3.ONE * 2)

static func glow(c: Color) -> MeshInstance3D:
	mats(); var m := MeshInstance3D.new(); m.mesh = quad; m.material_override = glow_mat; m.set_instance_shader_parameter("tint", c); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return m

static func rod() -> MeshInstance3D:
	mats(); var m := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = 1; c.bottom_radius = .5; c.height = 1; c.radial_segments = 8; c.rings = 1
	m.layers = 4; m.mesh = c; m.material_override = line_mat; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return m

func _ready() -> void:
	for k in 4:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = ShipView.parts["Bit%d" % k]; mm.instance_count = 128; mm.visible_instance_count = 0
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = ShipView.mats.turret; mi.custom_aabb = AABB(-Vector3.ONE * 1e5, Vector3.ONE * 2e5); add_child(mi); mms.append(mm)
	mats(); var ti := MeshInstance3D.new(); ti.mesh = tm; ti.layers = 4; var lm := StandardMaterial3D.new(); lm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; lm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; lm.vertex_color_use_as_albedo = true; lm.cull_mode = BaseMaterial3D.CULL_DISABLED; ti.material_override = lm; ti.custom_aabb = AABB(-Vector3.ONE * 3e5, Vector3.ONE * 6e5); ti.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(ti)
	for i in 260: dust_p.append(Vector3(randf(), randf(), randf()) * 900)
	var dust := MultiMesh.new(); dust.transform_format = MultiMesh.TRANSFORM_3D; dust.mesh = BoxMesh.new(); dust.instance_count = 260; for i in 260: dust.set_instance_transform(i, Transform3D(Basis(), dust_p[i]))
	var di := MultiMeshInstance3D.new(); di.multimesh = dust; dust_m.shader = load("res://shaders/dust.gdshader")
	di.material_override = dust_m; di.custom_aabb = AABB(-Vector3.ONE * 1e4, Vector3.ONE * 2e4); di.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(di)

func flash(p: Vector3, v: Vector3, size: float, life: float, c: Color, light := 0.0, parent: Node3D = null) -> void:
	var m := glow(c); (parent if parent else self).add_child(m); m.position = p; m.scale = Vector3.ONE * size; glows.append([m, v, life, life, size, c, parent != null])
	if light > 0 and lights.size() < 10:
		var l := OmniLight3D.new(); l.omni_range = size * 5; l.light_color = c; l.light_energy = light; m.add_child(l); l.top_level = true; l.global_position = m.global_position; lights.append([l, light, life, life])

func sparks(parent: Node3D, p: Vector3, n: Vector3, count: int, speed: float, life: float, size: float, c: Color, spread := 50.0, shots := true, dur := 0.0) -> void:
	var g := GPUParticles3D.new(); var m := ParticleProcessMaterial.new(); m.direction = n; m.spread = spread; m.initial_velocity_min = speed * .15; m.initial_velocity_max = speed; m.gravity = Vector3.ZERO
	m.scale_min = .3; m.scale_max = 1.; m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE; m.emission_sphere_radius = 2.
	var cu := Curve.new(); cu.add_point(Vector2(0, 1)); cu.add_point(Vector2(1, 0)); var ct := CurveTexture.new(); ct.curve = cu; m.scale_curve = ct
	var b := BoxMesh.new(); b.size = Vector3(size * .22, size * 2.2, size * .22); var bm := StandardMaterial3D.new(); bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; bm.albedo_color = Color(c.r * 6, c.g * 6, c.b * 6); b.material = bm
	m.particle_flag_align_y = true; g.process_material = m; g.draw_pass_1 = b; g.amount = count; g.lifetime = life; g.one_shot = shots; g.explosiveness = .95 if shots else 0.; g.position = p; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	g.visibility_aabb = AABB(-Vector3.ONE * speed * life, Vector3.ONE * speed * life * 2); parent.add_child(g); g.emitting = true
	var tw := g.create_tween()                 # dies with the ship it is attached to
	if not shots: tw.tween_interval(dur); tw.tween_callback(func(): g.emitting = false)
	tw.tween_interval(life + .2); tw.tween_callback(g.queue_free)

static var keep: Array = []
func warm() -> void:
	## build every kind of flash and spark once while nothing is happening, so the first hit does not stutter; the materials stay so they are not built again
	var far := Vector3(0, -2e5, 0); sparks(self, far, Vector3.UP, 4, 1, .5, .1, Color.WHITE); keep.append(get_child(-1).process_material); keep.append(get_child(-1).draw_pass_1); flash(far, Vector3.ZERO, 1, .5, Color(0, 0, 0, 0), .01); debris(far, Vector3.ZERO, .01)

func debris(p: Vector3, v: Vector3, s: float) -> void:
	if bits.size() > 420: bits.pop_front()
	bits.append({p = p, v = v, q = Quaternion(Vector3(randf() - .5, randf() - .5, randf() - .5).normalized(), randf() * 6), a = Vector3(randf() - .5, randf() - .5, randf() - .5).normalized(), w = randf_range(.2, 2.4), s = s, k = randi() % 4, t = randf_range(30, 60)})

func beam(p: Vector3, d: Vector3, v: Vector3, w := 1.) -> void:
	var m := rod(); add_child(m); beams.append([m, p, d, v, 1.5, w])

func missile(id: int, p: Vector3, plume: Vector3, mv: Vector3, side: int, dt: float, seen: float, torp := false) -> void:
	## exhaust plus a fading ion trail left in the frame the missile was launched from
	if not trails.has(id):
		var n := MeshInstance3D.new(); n.mesh = ArrayMesh.new(); n.material_override = trail_mat; n.layers = 4; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.custom_aabb = AABB(-Vector3.ONE * 3e5, Vector3.ONE * 6e5); add_child(n)
		var c := Color(.45, .75, 1.) if side == 1 else Color(1, .3, .14) if side == 2 else Color(1, .65, .35); n.set_instance_shader_parameter("tint", Vector3(c.r, c.g, c.b))
		trails[id] = {p = PackedVector3Array(), n = n, c = c, first = 0, v = PackedVector3Array(), d = PackedVector3Array(), u = PackedVector2Array(), mv = mv, torp = torp, t = 0., head = p, burn = false}
	var t: Dictionary = trails[id]; t.seen = seen; t.head = p; t.burn = plume.length() > .5; t.t -= dt
	if t.t <= 0: t.t = .06; _lay(t, p - t.n.position)

func _lay(t: Dictionary, q: Vector3) -> void:
	## one more point: a new piece of ribbon at the end, and the oldest one goes
	var m: int = t.p.size()
	if m: var a: Vector3 = t.p[m - 1]; var d := (q - a).normalized(); var k: float = t.first + m - 1; t.v.append_array(PackedVector3Array([a, a, q, q])); t.d.append_array(PackedVector3Array([d, d, d, d])); t.u.append_array(PackedVector2Array([Vector2(-1, k), Vector2(1, k), Vector2(1, k + 1), Vector2(-1, k + 1)]))
	t.p.append(q); if m + 1 > 46: _drop(t, 1)
	_ribbon(t)

func _drop(t: Dictionary, n: int) -> void: t.p = t.p.slice(n); t.v = t.v.slice(n * 4); t.d = t.d.slice(n * 4); t.u = t.u.slice(n * 4); t.first += n
func _ribbon(t: Dictionary) -> void:
	var me: ArrayMesh = t.n.mesh; me.clear_surfaces(); if t.p.size() < 2: return
	var A := []; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX] = t.v; A[Mesh.ARRAY_NORMAL] = t.d; A[Mesh.ARRAY_TEX_UV] = t.u; A[Mesh.ARRAY_INDEX] = trail_i.slice(0, (t.p.size() - 1) * 6); me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A)

func clear_trails() -> void:
	for id in trails: trails[id].n.queue_free()
	trails.clear()

func _draw_trails(dt: float, mv: Vector3, seen: float) -> void:
	tm.clear_surfaces(); var n := 0; var any := false
	for id in trails.keys():
		var t: Dictionary = trails[id]; var live: bool = t.seen == seen
		if not live:
			if t.p.size() > 2: _drop(t, 2); _ribbon(t)
			else: t.n.queue_free(); trails.erase(id); continue
		t.n.position += (t.mv - mv) * dt; var c: Color = t.c; var fat := 2.6 if t.torp else 1.; var m: int = t.p.size(); var N := m + int(live)
		t.n.set_instance_shader_parameter("span", Vector3(t.first, N, fat))
		if not live: continue
		if m:                                                                        # from the last point to the missile itself
			if not any: any = true; tm.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
			var a: Vector3 = t.p[m - 1] + t.n.position; var b: Vector3 = t.head; var k0 := float(m - 1) / N; var k1 := float(m) / N; var s := (b - a).cross(a - cam_pos).normalized(); var w0 := maxf(1.2, a.distance_to(cam_pos) * .0009) * fat; var w1 := maxf(1.2, b.distance_to(cam_pos) * .0009) * fat
			var c0 := c * (k0 * k0 * 1.6); var c1 := c * (k1 * k1 * 1.6); var A := a - s * w0; var B := a + s * w0; var C := b + s * w1; var E := b - s * w1
			for v in [[A, c0], [B, c0], [C, c1], [A, c0], [C, c1], [E, c1]]: tm.surface_set_color(v[1]); tm.surface_add_vertex(v[0])
		if n >= heads.size(): var g := glow(Color.WHITE); g.layers = 4; add_child(g); heads.append(g)
		var g: MeshInstance3D = heads[n]; n += 1; g.visible = true; g.position = t.head; g.scale = Vector3.ONE * maxf(22, t.head.distance_to(cam_pos) * .013) * (1.9 if t.torp else 1.); g.set_instance_shader_parameter("tint", Color(c.r, c.g, c.b, 5. if t.burn else 1.2))
	if any: tm.surface_end()
	for i in range(n, heads.size()): heads[i].visible = false

func set_lasers(L: Array) -> void:
	while lasers.size() < L.size(): var r := rod(); r.set_instance_shader_parameter("tint", Color(1, .22, .1, 5)); add_child(r); lasers.append(r)
	for i in lasers.size():
		lasers[i].visible = i < L.size()
		if i < L.size(): var a: Vector3 = L[i][0]; var b: Vector3 = L[i][1]; var w := maxf(.5, a.distance_to(cam_pos) * .0006); lasers[i].transform = along((a + b) * .5, b - a, w, a.distance_to(b))

func shoot(id: int, p: Vector3, v: Vector3, rel: Vector3, big: bool, mine: bool, seen: float) -> void:
	if not tracers.has(id): var m := rod(); add_child(m); tracers[id] = [m, 0.]
	var t: Array = tracers[id]; t[1] = seen; var far := p.distance_to(cam_pos); var w := maxf(1.3 if big else .55, far * (.0011 if big else .0007)); var L := maxf(120, far * .02) * (2. if big else 1.)
	t[0].transform = along(p - rel.normalized() * L * .5, rel, w, L)
	t[0].set_instance_shader_parameter("tint", Color(.7, .85, 1, 7) if big else Color(1, .72, .4, 4) if mine else Color(1, .28, .16, 4))

static func along(p: Vector3, d: Vector3, w: float, L: float) -> Transform3D:
	var y := d.normalized(); var x := y.cross(Vector3.UP if absf(y.y) < .9 else Vector3.RIGHT).normalized(); return Transform3D(Basis(x * w, y * L, x.cross(y) * w), p)

func tick(dt: float, mv: Vector3, seen: float) -> void:
	for a in glows.duplicate():
		a[2] -= dt
		if a[2] <= 0 or not is_instance_valid(a[0]):
			glows.erase(a)
			if is_instance_valid(a[0]): a[0].queue_free()
			continue
		if not a[6]: a[0].position += (a[1] - mv) * dt
		var k: float = a[2] / a[3]; var c: Color = a[5]; c.a *= k * k; a[0].scale = Vector3.ONE * a[4] * (1.35 - .35 * k); a[0].set_instance_shader_parameter("tint", c)
	for l in lights.duplicate():
		l[2] -= dt
		if l[2] <= 0 or not is_instance_valid(l[0]): lights.erase(l); continue
		l[0].light_energy = l[1] * pow(l[2] / l[3], 2)
	var n := [0, 0, 0, 0]
	for i in range(bits.size() - 1, -1, -1):
		var b: Dictionary = bits[i]; b.t -= dt; b.p += (b.v - mv) * dt
		if b.t < 0 or b.p.length_squared() > 1e11: bits.remove_at(i); continue
		if n[b.k] >= 128: continue
		b.q = Quaternion(b.a, b.w * dt) * b.q; mms[b.k].set_instance_transform(n[b.k], Transform3D(Basis(b.q).scaled(Vector3.ONE * b.s * minf(1, b.t * .3)), b.p)); n[b.k] += 1
	for k in 4: mms[k].visible_instance_count = n[k]
	for b in beams.duplicate():
		b[4] -= dt; b[1] += (b[3] - mv) * dt
		if b[4] <= 0: b[0].queue_free(); beams.erase(b); continue
		var k: float = b[4] / 1.5; b[0].transform = along(b[1] + b[2] * 1.5e4, b[2], (1. + 5. * (1 - k)) * b[5], 3e4); b[0].set_instance_shader_parameter("tint", Color(.55, .78, 1, 5. * k * k * k))
	for id in tracers.keys(): if tracers[id][1] != seen: tracers[id][0].queue_free(); tracers.erase(id)
	_draw_trails(dt, mv, seen)
	# passing motes: the only thing that shows speed in empty space
	mv += flow; var sp := mv.length(); var dir := mv.normalized() if sp > 1 else Vector3.FORWARD; var st := along(Vector3.ZERO, dir, .09 * U, clampf(sp * .035, .1, 26. + flow.length() / U * .012) * U).basis; var f := mv.limit_length(700 * U) * dt / U
	dust_o += f; dust_o = Vector3(fposmod(dust_o.x, 900), fposmod(dust_o.y, 900), fposmod(dust_o.z, 900))
	dust_m.set_shader_parameter("off", dust_o); dust_m.set_shader_parameter("eye", cam_pos); dust_m.set_shader_parameter("unit", U); dust_m.set_shader_parameter("streak", st)
