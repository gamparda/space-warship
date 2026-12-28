class_name FX extends Node3D
## Flashes, tracers, sparks, debris. Everything lives in a frame that follows the player's ship.
static var glow_mat: ShaderMaterial
static var line_mat: ShaderMaterial
static var quad: QuadMesh
static var burst_mat: ShaderMaterial; static var jet_mat: ShaderMaterial; static var beam_mat: ShaderMaterial; static var cone: CylinderMesh
var cards: Array = []; var jets: Array = []; var late: Array = []                 # bursts, streams of gas, and what is still to happen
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
	var noise: Texture2D = load("res://textures/detail.png"); burst_mat = ShaderMaterial.new(); burst_mat.shader = load("res://shaders/burst.gdshader")
	jet_mat = ShaderMaterial.new(); jet_mat.shader = load("res://shaders/jet.gdshader"); jet_mat.set_shader_parameter("noise", noise); beam_mat = ShaderMaterial.new(); beam_mat.shader = load("res://shaders/beam.gdshader"); beam_mat.set_shader_parameter("noise", noise)
	cone = CylinderMesh.new(); cone.top_radius = 1.; cone.bottom_radius = .16; cone.height = 1.; cone.cap_top = false; cone.cap_bottom = false; cone.radial_segments = 20; cone.rings = 1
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

func card(kind: int, p: Vector3, v: Vector3, r0: float, r1: float, life: float, c: Color, parent: Node3D = null, front := .8) -> void:
	## a burst that grows from r0 to r1 metres. p and v in the frame of parent, or of our own ship
	if cards.size() > (36 if Gfx.lean else 110): var o: Array = cards.pop_front(); if is_instance_valid(o[0]): o[0].queue_free()
	mats(); var m := MeshInstance3D.new(); m.mesh = quad; m.material_override = burst_mat; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; (parent if parent else self).add_child(m); m.position = p; m.scale = Vector3.ONE * r0; m.extra_cull_margin = r1
	var s := randf() * 10.; m.set_instance_shader_parameter("tint", c); m.set_instance_shader_parameter("what", Vector4(kind, 0, s, front)); cards.append([m, v, life, life, r0, r1, Vector4(kind, 0, s, front), parent != null])

func jet(p: Vector3, d: Vector3, len: float, w: float, life: float, c: Color, parent: Node3D = null, v := Vector3.ZERO, ragged := .5, flow_ := 1.6) -> void:
	if jets.size() > (16 if Gfx.lean else 48): var o: Array = jets.pop_front(); if is_instance_valid(o[0]): o[0].queue_free()
	mats(); var m := MeshInstance3D.new(); m.mesh = cone; m.material_override = jet_mat; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; (parent if parent else self).add_child(m); m.transform = along(p + d.normalized() * len * .5, d, w, len)
	m.set_instance_shader_parameter("tint", c); var q := Vector4(0, randf() * 9., flow_, ragged); m.set_instance_shader_parameter("what", q); jets.append([m, v, life, life, q, parent != null, p, d, len, w])

func after(t: float, f: Callable) -> void: late.append([t, f])

var glare := 0.          ## how much light has just gone off in front of the camera
func blast(p: Vector3, v: Vector3, R: float, life: float, c: Color, parent: Node3D = null, light := 0., shell := true) -> void:
	## the whole of an explosion: glare, a cloud that thins, and the shell of light that runs ahead of it
	var at: Vector3 = parent.global_transform * p if parent and parent.is_inside_tree() else p; glare = minf(1.4, maxf(glare, R * 2.6 / maxf(R, at.distance_to(cam_pos)) * minf(1., c.a)))
	card(2, p, v, R * 2.2, R * 2.6, life * .28, Color(c.r * .6 + .4, c.g * .6 + .4, c.b * .6 + .4, 4. * c.a), parent); card(0, p, v, R * .28, R, life, Color(c.r, c.g, c.b, 1.5 * c.a), parent)
	if shell: card(1, p, v, R * .3, R * 2.3, life * .62, Color(c.r * .5 + .3, c.g * .6 + .3, c.b * .5 + .5, .8 * c.a), parent)
	if light > 0. and lights.size() < (4 if Gfx.lean else 10): var l := OmniLight3D.new(); l.omni_range = R * 4.; l.light_color = c; l.light_energy = light; (parent if parent else self).add_child(l); l.position = p; lights.append([l, light, life * .7, life * .7]); l.set_meta("own", true)

func shot(p: Vector3, d: Vector3, v: Vector3, z: float) -> void:              ## a turret gun
	jet(p - d * 4. * z, d, 105. * z, 15. * z, .34 + .1 * minf(z, 4.), Color(.62, .80, 1., 5.), null, v, .35, 3.); card(2, p, v, 26. * z, 32. * z, .16, Color(.8, .88, 1., 5.)); card(0, p + d * 16. * z, v + d * 60. * z, 6. * z, 22. * z, .55, Color(1., .55, .25, .7))
	if lights.size() < (4 if Gfx.lean else 10): var l := OmniLight3D.new(); l.omni_range = 130. * z; l.light_color = Color(.72, .84, 1.); l.light_energy = 9.; add_child(l); l.position = p; lights.append([l, 9., .22, .22]); l.set_meta("own", true)

func spinal(s: ShipView, b0: float, d: Vector3, v: Vector3, z: float) -> void:              ## the gun that runs the length of the ship
	var x := s.transform; var p := x * Vector3(b0 + 3, 0, 0); var f := x.basis.x; beam(p, d, v, z); s.after = 1.
	blast(p, v, 130. * z, 1.5, Color(.55, .76, 1., 1.2), null, 26.); jet(p - f * 8. * z, f, 620. * z, 84. * z, 1.1, Color(.55, .78, 1., 6.), null, v, .45, 2.4); jet(p - f * 8. * z, f, 280. * z, 60. * z, .5, Color(.95, .97, 1., 9.), null, v, .1, 3.)
	for i in 4 if Gfx.lean else 8: var a := TAU * i / (4. if Gfx.lean else 8.) + .4; jet(p - f * 20. * z, (x.basis.y * cos(a) + x.basis.z * sin(a) - f * .35).normalized(), 170. * z, 20. * z, .9, Color(.6, .8, 1., 5.), null, v, .5, 2.)          # the brake
	sparks(s, Vector3(b0 - 3, 0, 0), Vector3.RIGHT, 160, 300 * z, 1.6, 1.4 * z, Color(.55, .78, 1), 22)

func impact(s: ShipView, a: Vector3, b: Vector3, n: Vector3, k: float, pierced: bool, through: bool, heavy: bool) -> void:
	## a shell strikes: molten metal, a mark that glows and cools; if it goes in, the hole blows out air and fire
	var came := (b - a).normalized() if a.distance_to(b) > 1. else Vector3.ZERO; var z9 := s.K if s.kind > 1 else 1.
	var out := (n + Vector3(0, a.y, a.z).normalized() * 1.2).normalized()          # square to the hull, more or less, so the mark is not drawn out
	if pierced: s.scar("burn", a, out, 21. * sqrt(k) * maxf(.6, z9 * .5 + .5) + s.C * 1.6)
	elif randf() < .45: s.scar("gouge", a, out, 15. * sqrt(k), s.basis.x)
	else: s.scar("pit", a, out, 9.5 * sqrt(k))
	s.mark(a, k * (1. if pierced else .8)); var c := Color(1., .58, .26, 1.) if not heavy else Color(1., .66, .38, 1.3)
	blast(a + n * 2. * k, n * 6. * k, 26. * k if pierced else 17. * k, .75 + .12 * k, c, s, 11. * minf(k, 3.), heavy); jet(a, n, 58. * k, 11. * k, .45 + .08 * k, Color(1., .72, .42, 3.), s, Vector3.ZERO, .8, 3.)
	sparks(s, a, n, int(60 * minf(k, 4)), 130 * k, 1.3, .62 * k, Color(1, .55, .2), 52); sparks(s, a, n, int(14 * minf(k, 3)), 22 * k, 5., .5 * k, Color(1, .42, .14), 70, true, 0., true)
	if not pierced: return
	var T := randf_range(3.5, 8.) * sqrt(k); jet(a, (n + Vector3(randf() - .5, randf() - .5, randf() - .5) * .5).normalized(), 62. * k, 10. * k, T, Color(.62, .72, .85, 1.6), s, Vector3.ZERO, .75, 1.3); jet(a, n, 28. * k, 5.5 * k, T * .7, Color(1., .42, .12, 4.), s, Vector3.ZERO, .7, 1.)
	sparks(s, a, n, 26, 34, 1.4, .5, Color(1, .42, .14), 24, false, T)
	if through: s.scar("burn", b, came, 17. * sqrt(k) + s.C * 1.4); s.mark(b, k * .7); blast(b, -n * 8. * k, 20. * k, .7, c, s, 0., false); jet(b, -n, 90. * k, 14. * k, .7, Color(1., .6, .3, 3.5), s, Vector3.ZERO, .5, 2.6); sparks(s, b, -n, 70, 120, 1.4, .7, Color(1, .5, .2), 34)

func secondary(s: ShipView, p: Vector3, z: float, c := Color(1., .56, .22)) -> void:          ## something inside goes up
	var o := Vector3(0, p.y, p.z); o = o.normalized() if o.length() > .5 else Vector3.UP; blast(p, o * 12. * z, 150. * z, 2., Color(c.r, c.g, c.b, 1.4), s, 40.)
	for i in 3 if Gfx.lean else 6: jet(p, (o + Vector3(randf() - .5, randf() - .5, randf() - .5) * 1.9).normalized(), randf_range(120, 330) * z, randf_range(12, 34) * z, randf_range(.7, 1.6), Color(c.r, c.g, c.b, 4.), s, Vector3.ZERO, .5, 2.)
	sparks(s, p, o, 300, 260 * z, 2.4, 1.3 * z, c, 180); sparks(s, p, o, 50, 50 * z, 7., 1.1 * z, c, 180, true, 0., true)

func shock(at: Vector3, v: Vector3, R: float) -> void:              ## a siege torpedo: no air to carry a cloud, so light first and then a thinning shell
	card(2, at, v, R * 2.4, R * 3., .5, Color(1., .96, .9, 9.)); card(0, at, v, R * .12, R * .62, 2.6, Color(1., .60, .30, 2.)); card(0, at, v, R * .05, R * .30, 1.1, Color(.75, .85, 1., 3.)); card(1, at, v, R * .15, R * 1.7, 1.5, Color(.75, .85, 1., 1.5)); card(1, at, v, R * .1, R * 1.05, 2.1, Color(1., .5, .25, .8)); flash(at, v, R * .8, .7, Color(1, .8, .6, 2.), 60)

func death(s: ShipView) -> void:              ## the wreck goes on burning, comes apart, and the reactor lights it from inside
	var who: WeakRef = weakref(s); var z := s.K; var M: Array = s.D.mods.filter(func(d): return d.type in ["reactor", "engine", "magazine", "capacitor", "tank", "coil", "foundry"]); if M.is_empty(): return
	for i in 6: var d: Dictionary = M[randi() % M.size()]; var p := Net.g(d.c); after(.12 + i * .42 + randf() * .2, func(): if who.get_ref(): secondary(who.get_ref(), p, z * randf_range(.22, .5)))
	var R: Array = M.filter(func(d): return d.type == "reactor"); var q := Net.g((R if R.size() else M)[0].c)
	after(2.9, func():
		var o: ShipView = who.get_ref()
		if not o: return
		o.part(q.x); for w in 5: var r0: Dictionary = M[randi() % M.size()]; after(1. + w * randf_range(1.5, 3.), func(): if who.get_ref(): secondary(who.get_ref(), Net.g(r0.c), z * randf_range(.12, .3)))
		secondary(o, q, z * 1.5, Color(.75, .82, 1.)); card(2, q, Vector3.ZERO, 900. * z, 1100. * z, .6, Color(.9, .94, 1., 6.), o); card(1, q, Vector3.ZERO, 60. * z, 900. * z, 1.7, Color(.7, .82, 1., 1.6), o))

var focus: Node3D; var lit_n := 0            # the ship shown enlarged; how many showers of sparks there are now
func sparks(parent: Node3D, p: Vector3, n: Vector3, count: int, speed: float, life: float, size: float, c: Color, spread := 50.0, shots := true, dur := 0.0, drops := false) -> void:
	if parent != self and parent != focus:      # a spark a quarter of a point long is not made; the more there are, the bigger it has to be
		var px := size * 3.4 * 1240. / maxf(1., (parent.transform * p).distance_to(cam_pos)); if px < .25 + lit_n * (.05 if Gfx.lean else .02): return
	var g := GPUParticles3D.new(); var m := ParticleProcessMaterial.new(); m.direction = n; m.spread = spread; m.initial_velocity_min = speed * .15; m.initial_velocity_max = speed; m.gravity = Vector3.ZERO
	m.scale_min = .3; m.scale_max = 1.; m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE; m.emission_sphere_radius = 2.
	var cu := Curve.new(); cu.add_point(Vector2(0, 1)); cu.add_point(Vector2(1, 0)); var ct := CurveTexture.new(); ct.curve = cu; m.scale_curve = ct
	var b := BoxMesh.new(); b.size = Vector3(size * .5, size * .8, size * .5) if drops else Vector3(size * .2, size * 3.4, size * .2); var bm := StandardMaterial3D.new(); bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; bm.vertex_color_use_as_albedo = true; b.material = bm
	var gr := Gradient.new(); gr.offsets = PackedFloat32Array([0., .18, .6, 1.]); gr.colors = PackedColorArray([Color(9, 8, 7), Color(c.r * 7, c.g * 7, c.b * 7), Color(c.r * 2.4, c.g * c.g * 2.2, c.b * c.b * 1.6), Color(c.r * .2, 0, c.b * c.b * .1)]); var gt := GradientTexture1D.new(); gt.gradient = gr; gt.use_hdr = true; gt.width = 32; m.color_ramp = gt
	if Gfx.lean: count = maxi(4, count / 3)
	m.particle_flag_align_y = true; g.process_material = m; g.draw_pass_1 = b; g.amount = count; g.lifetime = life; g.one_shot = shots; g.explosiveness = .95 if shots else 0.; g.position = p; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; lit_n += 1; g.tree_exited.connect(func(): lit_n -= 1, CONNECT_ONE_SHOT)
	g.visibility_aabb = AABB(-Vector3.ONE * speed * life, Vector3.ONE * speed * life * 2); parent.add_child(g); g.emitting = true
	var tw := g.create_tween()                 # dies with the ship it is attached to
	if not shots: tw.tween_interval(dur); tw.tween_callback(func(): g.emitting = false)
	tw.tween_interval(life + .2); tw.tween_callback(g.queue_free)

static var keep: Array = []
func warm() -> void:
	## build every kind of flash and spark once while nothing is happening, so the first hit does not stutter; the materials stay so they are not built again
	var far := Vector3(0, -2e5, 0); sparks(self, far, Vector3.UP, 4, 1, .5, .1, Color.WHITE); keep.append(get_child(-1).process_material); keep.append(get_child(-1).draw_pass_1); flash(far, Vector3.ZERO, 1, .5, Color(0, 0, 0, 0), .01); jet(far, Vector3.UP, 1, 1, .5, Color(0, 0, 0, 0)); beam(far, Vector3.UP, Vector3.ZERO, .01); for q in 3: card(q, far, Vector3.ZERO, 1, 1, .5, Color(0, 0, 0, 0)); debris(far, Vector3.ZERO, .01)

func debris(p: Vector3, v: Vector3, s: float) -> void:
	if bits.size() > 420: bits.pop_front()
	bits.append({p = p, v = v, q = Quaternion(Vector3(randf() - .5, randf() - .5, randf() - .5).normalized(), randf() * 6), a = Vector3(randf() - .5, randf() - .5, randf() - .5).normalized(), w = randf_range(.2, 2.4), s = s, k = randi() % 4, t = randf_range(30, 60)})

func beam(p: Vector3, d: Vector3, v: Vector3, w := 1.) -> void:
	mats(); var m := rod(); m.material_override = beam_mat; add_child(m); m.set_instance_shader_parameter("tint", Color(.5, .76, 1., 2.4)); beams.append([m, p, d, v, 3.2, w, randf() * 9.])

func missile(id: int, p: Vector3, plume: Vector3, mv: Vector3, side: int, dt: float, seen: float, torp := false, craft := false) -> void:
	## exhaust plus a fading ion trail left in the frame the missile was launched from
	if not trails.has(id):
		var n := MeshInstance3D.new(); n.mesh = ArrayMesh.new(); n.material_override = trail_mat; n.layers = 4; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.custom_aabb = AABB(-Vector3.ONE * 3e5, Vector3.ONE * 6e5); add_child(n)
		var c := Color(.45, .75, 1.) if side == 1 else Color(1, .3, .14) if side == 2 else Color(1, .65, .35); n.set_instance_shader_parameter("tint", Vector3(c.r, c.g, c.b))
		trails[id] = {p = PackedVector3Array(), n = n, c = c, first = 0, v = PackedVector3Array(), d = PackedVector3Array(), u = PackedVector2Array(), mv = mv, fat = 2.6 if torp else .32 if craft else 1., small = craft, t = 0., head = p, burn = false}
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
		t.n.position += (t.mv - mv) * dt; var c: Color = t.c; var fat: float = t.fat; var thin := maxf(fat, .8); var m: int = t.p.size(); var N := m + int(live)
		t.n.set_instance_shader_parameter("span", Vector3(t.first, N, fat))
		if not live: continue
		if m:                                                                        # from the last point to the missile itself
			if not any: any = true; tm.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
			var a: Vector3 = t.p[m - 1] + t.n.position; var b: Vector3 = t.head; var k0 := float(m - 1) / N; var k1 := float(m) / N; var s := (b - a).cross(a - cam_pos).normalized(); var w0 := maxf(1.2 * fat, a.distance_to(cam_pos) * .0009 * thin); var w1 := maxf(1.2 * fat, b.distance_to(cam_pos) * .0009 * thin)
			var c0 := c * (k0 * k0 * 1.6); var c1 := c * (k1 * k1 * 1.6); var A := a - s * w0; var B := a + s * w0; var C := b + s * w1; var E := b - s * w1
			for v in [[A, c0], [B, c0], [C, c1], [A, c0], [C, c1], [E, c1]]: tm.surface_set_color(v[1]); tm.surface_add_vertex(v[0])
		if n >= heads.size(): var g := glow(Color.WHITE); g.layers = 4; add_child(g); heads.append(g)
		var g: MeshInstance3D = heads[n]; n += 1; g.visible = true; g.position = t.head; g.scale = Vector3.ONE * (maxf(5.5, t.head.distance_to(cam_pos) * .010) if t.small else maxf(22, t.head.distance_to(cam_pos) * .013) * maxf(1., fat * .73)); g.set_instance_shader_parameter("tint", Color(c.r, c.g, c.b, 5. if t.burn else 1.2))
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
	for a in late.duplicate(): a[0] -= dt; if a[0] <= 0.: late.erase(a); a[1].call()
	for a in cards.duplicate():
		a[2] -= dt; if a[2] <= 0. or not is_instance_valid(a[0]): cards.erase(a); if is_instance_valid(a[0]): a[0].queue_free()
		if not cards.has(a): continue
		a[0].position += (a[1] - (Vector3.ZERO if a[7] else mv)) * dt; var t: float = 1. - a[2] / a[3]; a[0].scale = Vector3.ONE * lerpf(a[4], a[5], 1. - pow(1. - t, 2.4) if a[6].x < 1.5 else t); a[6].y = t; a[0].set_instance_shader_parameter("what", a[6])
	for a in jets.duplicate():
		a[2] -= dt; if a[2] <= 0. or not is_instance_valid(a[0]): jets.erase(a); if is_instance_valid(a[0]): a[0].queue_free(); continue
		if not jets.has(a): continue
		if not a[5]: a[6] += (a[1] - mv) * dt
		var t: float = 1. - a[2] / a[3]; var L: float = a[8] * (.35 + .65 * (1. - pow(1. - minf(1., t * 4.), 3.))); a[0].transform = along(a[6] + a[7].normalized() * L * .5, a[7], a[9] * (.8 + .5 * t), L); a[4].x = t; a[0].set_instance_shader_parameter("what", a[4])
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
		if l[2] <= 0 or not is_instance_valid(l[0]): lights.erase(l); if is_instance_valid(l[0]) and l[0].has_meta("own"): l[0].queue_free()
		if not lights.has(l): continue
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
		var k: float = 1. - b[4] / 3.2; var bw: float = (3.5 + 13. * sqrt(k)) * b[5]; b[0].transform = along(b[1] + b[2] * 1.5e4, b[2], bw, 3e4); b[0].set_instance_shader_parameter("what", Vector4(k, b[6], 3e4 / bw, 0))
	for id in tracers.keys(): if tracers[id][1] != seen: tracers[id][0].queue_free(); tracers.erase(id)
	_draw_trails(dt, mv, seen)
	# passing motes: the only thing that shows speed in empty space
	mv += flow; var sp := mv.length(); var dir := mv.normalized() if sp > 1 else Vector3.FORWARD; var st := along(Vector3.ZERO, dir, .09 * U, clampf(sp * .035, .1, 26. + flow.length() / U * .012) * U).basis; var f := mv.limit_length(700 * U) * dt / U
	dust_o += f; dust_o = Vector3(fposmod(dust_o.x, 900), fposmod(dust_o.y, 900), fposmod(dust_o.z, 900))
	dust_m.set_shader_parameter("off", dust_o); dust_m.set_shader_parameter("eye", cam_pos); dust_m.set_shader_parameter("unit", U); dust_m.set_shader_parameter("streak", st)
