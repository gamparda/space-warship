class_name RoomFire extends Node3D
## What one sees of a breakdown in a room: fire that grows, smoke under the ceiling, soot that stays; torn cables, a burst pipe, air running out. A child of the room, in its axes.
## One light at most. Everything moves in the shaders (shaders/fire_*.gdshader); here is only how strong it is.
## how each kind of fault looks (Decks.FAULT, same order): what the lamps still give, what the red ones do, cables, a pipe, arcs
const LOOK := [{white = .0, red = 1., cable = 3}, {white = .55, red = .3, pipe = 2}, {white = .5, red = .4, cable = 2, pipe = 1}, {white = 1., red = .0}, {white = .8, red = .2, cable = 1}, {white = .22, red = .7, cable = 3, arc = true}, {white = .35, red = .4, cable = 2}, {white = .12, red = .7, cable = 2, off = true}, {white = .7, red = .3, cable = 1, pipe = 1}]
const LAY := Room.LAY
static var noise: Texture2D; static var shaders := {}
var room: Room; var kind := 0; var heat := 0.; var goal := 0.; var over := false; var gone := 0.; var t := 0.; var cells: Array = []; var seat := Vector2.ZERO; var top := 3.; var light: OmniLight3D; var mats := {}; var soot: ShaderMaterial; var burnt := 0.; var sparks: Array = []; var pipes: Array = []; var next := 0.; var flash := 0.; var draught: MultiMeshInstance3D; var pull := 0.; var smoke: MeshInstance3D; var rng := RandomNumberGenerator.new(); var parts: Array = []

static func warm() -> void:                                            ## a picture of noise that has no edges, for all of them
	if noise: return
	var f := FastNoiseLite.new(); f.noise_type = FastNoiseLite.TYPE_PERLIN; f.frequency = .022; f.fractal_octaves = 4; f.fractal_gain = .52; f.seed = 7; var i := f.get_seamless_image(192, 192, false, false, .25, true); i.generate_mipmaps(); noise = ImageTexture.create_from_image(i)
static func mat(n: String) -> ShaderMaterial:
	warm(); if not shaders.has(n):
		var s: Shader = load("res://shaders/fire_%s.gdshader" % n)
		if Gfx.touch and "hint_depth" in s.code and n != "scorch": var c := s.code; s = Shader.new(); s.code = "#define FAST\n" + c          # reading the depth back costs a handheld more than the fire
		shaders[n] = s
	var m := ShaderMaterial.new(); m.shader = shaders[n]; m.set_shader_parameter("noise", noise); return m
static func box(a: Vector3, b: Vector3, m: ShaderMaterial, into: Node3D) -> MeshInstance3D:     ## smoke in a box
	var n := MeshInstance3D.new(); var q := BoxMesh.new(); q.size = b - a; var c := (a + b) * .5; n.mesh = q; n.position = c; n.material_override = m; n.layers = LAY; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.set_shader_parameter("lo", a - c); m.set_shader_parameter("hi", b - c); m.set_shader_parameter("steps", 4 if Gfx.lean else 7); m.render_priority = 4; into.add_child(n); return n

func setup(r: Room, k: int, bx: Array) -> void:
	room = r; kind = k; rng.seed = hash(r.slug) + k; top = r.A.size[4] if r.A.has("size") and r.A.size.size() > 4 else bx[4] if bx.size() > 4 else 2.7; r.add_child(self)
	_places(bx)
	if k == 3: _fire(bx)
	else: _broken(bx)
	light = OmniLight3D.new(); light.light_volumetric_fog_energy = 2.5; light.shadow_enabled = false; light.light_energy = 0.; light.visible = false; light.light_cull_mask = LAY; light.omni_attenuation = 1.1; light.omni_range = 9.; light.light_color = Color(1, .47, .15); light.position = Vector3(seat.x, 1.1, seat.y); add_child(light)
func free_at(p: Vector2, m := .12) -> bool:                           ## floor, and nothing on it
	if not room.A.floors.any(func(f): return p.x > f[0] + m and p.x < f[1] - m and p.y > f[2] + m and p.y < f[3] - m and absf(f[4]) < .1): return false
	if room.A.get("posts", []).any(func(o): return Vector2(p.x - o[0], p.y - o[1]).length() < o[2] + m): return false
	return not room.A.blocks.any(func(b): return (b.size() < 6 or b[4] < 1.) and p.x > b[0] - m and p.x < b[1] + m and p.y > b[2] - m and p.y < b[3] + m)
func _places(bx: Array) -> void:                                      ## it burns along the furniture, not in the way from the door
	var L: Array = []
	for b in room.A.blocks:
		if b.size() >= 6 and b[4] > .5: continue
		for i in 14:
			var u := rng.randf(); var p: Vector2 = [Vector2(lerpf(b[0], b[1], u), b[2] - .2), Vector2(lerpf(b[0], b[1], u), b[3] + .2), Vector2(b[0] - .2, lerpf(b[2], b[3], u)), Vector2(b[1] + .2, lerpf(b[2], b[3], u))][i % 4]
			if free_at(p) and p.length() > 2.2 and (absf(p.x) > .9 or p.y > 4.): L.append(p)
	for i in 40: var p := Vector2(rng.randf_range(bx[0], bx[1]), rng.randf_range(bx[2], bx[3])); if L.size() < 24 and free_at(p, .3) and p.length() > 1.7: L.append(p)
	if L.is_empty(): L.append(Vector2(0, bx[3] * .6))
	var mid := clampf(bx[3] * .5, 2.2, 5.2); L.sort_custom(func(a, b): return _fit(a, mid) < _fit(b, mid)); seat = L[0]; var n := 7 if Gfx.lean else 13; var far := L.filter(func(p): return p.distance_to(seat) < 7.); far.sort_custom(func(a, b): return a.distance_to(seat) < b.distance_to(seat))
	for p in far: if cells.size() < n and not cells.any(func(c): return c.p.distance_to(p) < .62): cells.append({p = p, at = 0.})
	for i in cells.size(): cells[i].at = 0. if i == 0 else .10 + .72 * float(i) / cells.size()
func _fit(p: Vector2, mid: float) -> float: return absf(p.y - mid) + absf(absf(p.x) - 2.) * .8
func _multi(n: int, m: ShaderMaterial, mesh: Mesh) -> MultiMeshInstance3D:
	var q := MultiMesh.new(); q.transform_format = MultiMesh.TRANSFORM_3D; q.use_custom_data = true; q.mesh = mesh; q.instance_count = n; var i := MultiMeshInstance3D.new(); i.multimesh = q; i.material_override = m; i.layers = LAY; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(i); return i
func _fire(bx: Array) -> void:
	var L: Array = []; var lay := 2 if Gfx.lean else 3
	for i in cells.size(): if i % (3 if Gfx.lean else 2) == 0: for j in 3 if Gfx.lean else 4: L.append([cells[i].p, .62 + rng.randf() * .25, Color(cells[i].at + .08, .5, rng.randf(), 1.), 0.])
	var order := cells.duplicate(); order.sort_custom(func(a, b): return a.p.y > b.p.y)          # from the door the far ones come first
	for c in order:
		var big: float = lerpf(1.75, .95, c.at) * minf(1., top / 3.)
		for j in lay: L.append([c.p + Vector2(rng.randf_range(-.22, .22), rng.randf_range(-.22, .22)), big * rng.randf_range(.7, 1.12), Color(c.at + j * .05, 0., rng.randf(), rng.randf_range(.62, .85)), 0.])
	for c in cells: for j in 3 if Gfx.lean else 7: L.append([c.p + Vector2(rng.randf_range(-.3, .3), rng.randf_range(-.3, .3)), rng.randf_range(.014, .03), Color(c.at, 1., rng.randf(), 1.), 0.])
	var q := QuadMesh.new(); q.size = Vector2(1, 1); q.center_offset = Vector3(0, .5, 0); var m := mat("flame"); mats.flame = m; m.set_shader_parameter("top", top); m.render_priority = 2; var n := _multi(L.size(), m, q); n.multimesh.custom_aabb = AABB(Vector3(bx[0], 0, bx[2]), Vector3(bx[1] - bx[0], top, bx[3] - bx[2]))
	for i in L.size(): var e: Array = L[i]; n.multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * e[1]), Vector3(e[0].x, .01, e[0].y))); n.multimesh.set_instance_custom_data(i, e[2])
	if not Gfx.touch:
		var S := cells.slice(0, 4) if Gfx.lean else cells; soot = mat("scorch"); soot.render_priority = 1; var bm := BoxMesh.new(); bm.size = Vector3.ONE; var o := _multi(S.size(), soot, bm)
		for i in S.size(): var w: float = lerpf(3.2, 1.9, S[i].at); o.multimesh.set_instance_transform(i, Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(w, 2.5, w)), Vector3(S[i].p.x, 1.2, S[i].p.y))); o.multimesh.set_instance_custom_data(i, Color(S[i].at, 0, rng.randf(), 0))
	mats.smoke = mat("smoke"); smoke = box(Vector3(bx[0], .02, maxf(bx[2], .02)), Vector3(bx[1], top - .02, bx[3]), mats.smoke, self); mats.smoke.set_shader_parameter("from", Vector4(seat.x - smoke.position.x, 1. - smoke.position.y, seat.y - smoke.position.z, 0.))
func _broken(bx: Array) -> void:
	var q: Dictionary = LOOK[kind]; var I: Node = room.inside
	for i in q.get("cable", 0):                                          # torn cables hang down and spit
		var p: Vector2 = cells[i % cells.size()].p; var h := rng.randf_range(.5, 1.1); var n := MeshInstance3D.new(); I.wreck.rng.seed = rng.randi(); n.mesh = I.wreck._rope(h); n.material_override = I.pmat; n.layers = LAY; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.position = Vector3(p.x, minf(top, 3.1), p.y); n.rotation.y = rng.randf() * TAU; add_child(n)
		var s: GPUParticles3D = I._puff(Vector3.ZERO, Color(.62, .82, 1, 1) if q.has("arc") else Color(1, .74, .36, 1), 26 if Gfx.lean else 60, .85, Vector3.DOWN, 3.2, .013, true); s.reparent(self, false); s.layers = LAY; s.position = Vector3(p.x, minf(top, 3.1) - h, p.y); sparks.append(s)
	for i in q.get("pipe", 0):                                           # a pipe under the ceiling has burst: a jet aslant into the room
		var p: Vector2 = cells[(i * 2 + 1) % cells.size()].p; var v := Vector3(rng.randf_range(-.5, .5), -1, rng.randf_range(-.6, .1)); var s: GPUParticles3D = I._puff(Vector3.ZERO, Color(.80, .84, .88, .17), 24 if Gfx.lean else 48, 1.5, v, 3.4, .42, false); s.reparent(self, false); s.layers = LAY; s.position = Vector3(p.x, minf(top - .2, 2.7), p.y); s.process_material.damping_min = 1.6; s.process_material.damping_max = 2.4; pipes.append(s)
func leak(bx: Array) -> void:                                          ## air runs out: everything light goes to one place
	if draught: return
	var q := QuadMesh.new(); q.size = Vector2.ONE; var m := mat("draught"); mats.draught = m; draught = _multi(24 if Gfx.lean else 60, m, q); var hole := Vector3(seat.x, minf(top - .3, 2.4), bx[3] - .15); m.set_shader_parameter("hole", room.origin * hole); draught.multimesh.custom_aabb = AABB(Vector3(bx[0], 0, bx[2]), Vector3(bx[1] - bx[0], top, bx[3] - bx[2]))
	for i in draught.multimesh.instance_count: draught.multimesh.set_instance_transform(i, Transform3D(Basis.IDENTITY, Vector3(rng.randf_range(bx[0], bx[1]) * .8, rng.randf_range(.05, 1.6), rng.randf_range(.4, bx[3] * .8)))); draught.multimesh.set_instance_custom_data(i, Color(rng.randf(), rng.randf_range(.28, .6), float(i % 3 == 0 or i % 3 == 1), 0))
func stands() -> bool: return not over and heat > .12
func in_fire(p: Vector2, m := .42) -> bool:                           ## nobody walks into it
	return kind == 3 and cells.any(func(c): return heat > c.at + .16 and c.p.distance_to(p) < m)

## age: seconds since it broke out; left: of the work, 1 to 0; outside: the captain stands before the shut door, at this place (in the axes of the room); null otherwise
func update(dt: float, age: float, left: float, outside = null) -> void:
	t += dt; var on: bool = room.shown; visible = on or outside != null
	if kind == 3:
		goal = 0. if over else clampf(.30 + age / 34., 0, 1) * (.30 + .70 * clampf(left * 1.15, 0, 1)); heat = move_toward(heat, goal, dt * (.5 if over else .35)) if t > .1 else goal; burnt = maxf(burnt, heat)
		var fl := .82 + .10 * sin(t * 11.3) + .09 * sin(t * 23.7 + 1.) + .07 * sin(t * 41.); var haze := clampf(maxf(heat, burnt * (1. - gone * .10)), 0, 1)          # the smoke stays longer than the fire
		mats.flame.set_shader_parameter("heat", heat); mats.smoke.set_shader_parameter("low", lerpf(top + .2, maxf(1.72, top * .52), smoothstep(0, 1, haze))); mats.smoke.set_shader_parameter("thick", 1.05 * haze); mats.smoke.set_shader_parameter("glow", .30 * heat * fl); smoke.visible = haze > .02
		if soot: soot.set_shader_parameter("burnt", burnt); soot.set_shader_parameter("heat", heat); soot.set_shader_parameter("left", clampf(1. - (gone - 60.) / 40., 0, 1))
		light.visible = heat > .02
		if outside == null: light.position = Vector3(seat.x + sin(t * 7.) * .05, 1.15 + .06 * sin(t * 17.), seat.y); light.light_energy = 3.4 * heat * fl; light.omni_range = 6. + 5. * heat
		else: light.position = outside; light.light_energy = .55 * heat * fl; light.omni_range = 2.6
	else:
		heat = move_toward(heat, 0. if over else 1., dt * 1.5); next -= dt; flash *= exp(-dt * 11.)
		if next <= 0. and heat > .5 and on and sparks.size():
			next = rng.randf_range(.35, 2.1) * (.55 if LOOK[kind].has("arc") else 1.); var s: GPUParticles3D = sparks[rng.randi() % sparks.size()]; s.restart(); flash = 1.; light.position = s.position + Vector3(0, -.1, 0); if room.inside.decks.place == room.slug: room.inside.main.sfx.play("latch", -13, rng.randf_range(1.6, 2.6))
		light.light_color = Color(.6, .8, 1) if LOOK[kind].has("arc") else Color(1, .78, .5); light.omni_range = 7.; light.light_energy = flash * (2.6 if sin(t * 90.) > -.3 else .8); light.visible = flash > .03
		for p in pipes: var w := heat > .5 and on; if p.emitting != w: p.emitting = w
	if draught: pull = move_toward(pull, 0. if over else 1., dt * 2.); mats.draught.set_shader_parameter("pull", pull); draught.visible = pull > 0.
	if over: gone += dt
func white() -> float: var w: float = LOOK[kind].white; return lerpf(1., w, heat) if kind != 3 else 1. - .35 * heat          ## what the lamps of the room still give
func red() -> float: return LOOK[kind].red * heat if kind != 3 else .55 * heat
