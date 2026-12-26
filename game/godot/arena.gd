class_name Arena extends Node3D
## What a battle of a campaign is fought in. rule: 0 plain, 1 a convoy's lane, 2 inside a nebula, 3 round a besieged station, 4 beside a black hole, 5 under one's own flag. Only to look at: nothing here can be hit, and it makes way for our ship.
## setup once, then tick every frame after main._around, which sets the light this changes. All places are metres from the middle of the battlefield, in the axes of the game.
const PLAIN := 0; const LANE := 1; const NEBULA := 2; const SIEGE := 3; const HOLE := 4; const FLAG := 5
const KM := 1000.; const SECTIONS := ["dock", "workshop", "battery", "quarters"]
var rule := 0; var main: Node; var R := RandomNumberGenerator.new(); var off := Vector3.ZERO; var clock := 0.; var mats: Array[ShaderMaterial] = []; var U := 1.
var lane := Vector3.RIGHT                    ## LANE: which way it runs. Set before setup, like the next three
var site := Vector3(0, -1500, -13000)        ## SIEGE: where the station stands
var hole := Vector3(-56, -4, -27) * KM       ## HOLE: where it is; its own radius is `rh`
var rh := 2100.; var tint := Color(.25, .70, 1.)          ## tint: FLAG, our own colour
var wrecks: Array = []                       # [node, axis, speed]
static var props := {}; static var noise: Texture2D

func setup(rule_: int, seed_: int, main_: Node) -> void:
	rule = rule_; main = main_; R.seed = hash([seed_, rule_, 77]); U = main.U if main else 1.; ShipView.load_parts()
	if props.is_empty() and ResourceLoader.exists("res://models/own_base_props.glb"): var s: Node = load("res://models/own_base_props.glb").instantiate(); for m in s.find_children("*", "MeshInstance3D", true, false): props[String(m.name)] = m.mesh
	match rule:
		PLAIN: _plain()
		LANE: _lane()
		NEBULA: _nebula()
		SIEGE: _siege()
		HOLE: _hole()
		FLAG: _flag()
func tick(dt: float, off_: Vector3) -> void:         ## off_: the middle of the battlefield as seen from our ship
	off = off_; position = off; clock += dt; if main: U = main.U
	for m in mats: m.set_shader_parameter("at", off); m.set_shader_parameter("clear", 420. * U + 300.)
	for w in wrecks: w[0].rotate(w[1], w[2] * dt)
	match rule:
		NEBULA: _gas(dt)
		SIEGE: _guard(dt)
		HOLE: _pull(dt)

# ---------------------------------------------------------------- what all of them are made of
func _few(n: int) -> int: return maxi(1, n * 2 / 5) if Gfx.lean else n
func _mat(n: String, p := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/arena_%s.gdshader" % n); for k in p: m.set_shader_parameter(k, p[k])
	return m
func _still(m: GeometryInstance3D, reach := 2e5) -> GeometryInstance3D: m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.custom_aabb = AABB(-Vector3.ONE * reach, Vector3.ONE * reach * 2.); return m
func _any() -> Vector3: return Vector3(R.randfn(), R.randfn(), R.randfn()).normalized()
func _turned() -> Basis: return Basis.from_euler(Vector3(R.randf(), R.randf(), R.randf()) * TAU)
const SKIN := {hull = [Color(.62, .62, .62), .35, Vector3.ZERO], dark = [Color(.12, .125, .135), .5, Vector3.ZERO], panel = [Color(.055, .06, .085), .4, Vector3.ZERO], lamp = [Color(.4, .4, .4), 0., Vector3(2.6, 2.2, 1.7)], red = [Color(.3, .05, .05), 0., Vector3(6., .4, .2)], power = [Color(.3, .3, .3), 0., Vector3(2.4, 2.4, 2.4)]}
## Many of one thing. L: [transform, paint, Color(phase, turns, worn, wander)]. Slots other than the hull keep their own colour; `glow` takes the paint too
func _many(mesh: Mesh, L: Array, unit := 30., burnt := 0.) -> MultiMeshInstance3D:
	var q: Mesh = mesh.duplicate()
	for i in q.get_surface_count():
		var n := String(q.surface_get_material(i).resource_name) if q.surface_get_material(i) else "hull"; var s: Array = SKIN.get(n, SKIN.hull); var m := _mat("drift", {tex_a = load("res://textures/detail.png"), base = s[0], metal = s[1], glow = s[2], unit = unit, burnt = burnt if n in ["hull", "dark"] else 0.}); mats.append(m); q.surface_set_material(i, m)
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = q; mm.instance_count = L.size()
	for i in L.size(): mm.set_instance_transform(i, L[i][0]); mm.set_instance_color(i, L[i][1]); mm.set_instance_custom_data(i, L[i][2])
	var o := MultiMeshInstance3D.new(); o.multimesh = mm; add_child(_still(o)); return o
## Lamps, fires, far flashes: [where, how wide, colour with its strength, Color(phase, turns a second, lit part, kind)]
func _lamps(L: Array, into: Node3D = null) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = QuadMesh.new(); mm.instance_count = L.size()
	for i in L.size(): mm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * float(L[i][1])), L[i][0])); mm.set_instance_color(i, L[i][2]); mm.set_instance_custom_data(i, L[i][3])
	var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.material_override = _mat("light"); (into if into else self).add_child(_still(o)); return o
func _wreck(k: int, p: Vector3, fresh: float, whole := false) -> void:          ## one of our hulls, broken across; the two halves have drifted apart
	var mesh: Mesh = ShipView.parts.get(ShipView.BODY[k] + "_far"); if not mesh: return
	var len: float = ShipView.LEN[k]; var o := Node3D.new(); add_child(o); o.position = p; o.basis = _turned(); wrecks.append([o, _any(), R.randf_range(.002, .012)]); var cut := R.randf_range(-.22, .22); var sd := R.randf() * 50.; var lv: Color = [Color(.30, .09, .03), Color(.08, .14, .20), Color(.22, .20, .10), Color(.10, .16, .09)][R.randi() % 4]
	for s in [1., -1.]:
		var m := MeshInstance3D.new(); m.mesh = mesh; m.material_override = _mat("wreck", {tex_a = load("res://textures/detail.png"), len = len, seed = sd, cut = cut if not whole else -s * 2., side = s, fresh = fresh, livery = Vector3(lv.r, lv.g, lv.b)}); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; o.add_child(m); if whole: break
		m.position = Vector3(s * len * R.randf_range(.03, .10), R.randf_range(-.05, .05) * len, R.randf_range(-.06, .06) * len); m.rotation = Vector3(R.randf_range(-.5, .5), R.randf_range(-.28, .28), R.randf_range(-.28, .28))
	if fresh > .3: _lamps(range(4).map(func(i): return [Vector3((cut + R.randf_range(-.12, .12)) * len, R.randf_range(-.03, .05) * len, R.randf_range(-.04, .04) * len), len * R.randf_range(.03, .09), Color(1., .42, .12, .9 * fresh), Color(R.randf(), 0, 0, 1)]), o)
	_scrap(p, len * 1.3, _few(26), len / 300., fresh)
func _scrap(p: Vector3, spread: float, n: int, k: float, burnt := 0.) -> void:
	for t in 3:
		if not props.has("scrap%d" % t): return
		_many(props["scrap%d" % t], range(maxi(1, n / 3)).map(func(_i): return [Transform3D(_turned().scaled(Vector3.ONE * k * minf(1.5, .12 * pow(R.randf(), -.6))), p + Vector3(R.randfn(), R.randfn(), R.randfn()) * spread * .6), Color.WHITE.darkened(R.randf() * .5), Color(R.randf(), R.randf_range(-.25, .25), R.randf(), 0.)]), 30., burnt)
func _far_war(n: int) -> void:               ## others are fighting too, much further out
	var C := []; for i in 3: var d := _any(); d.y *= .35; C.append(d.normalized() * R.randf_range(110., 150.) * KM)
	_lamps(range(n).map(func(i): return [C[i % 3] + _any() * R.randf_range(1., 9.) * KM, R.randf_range(250., 700.), Color(1., .75, .5, 2.6) if i % 3 else Color(.55, .75, 1., 3.), Color(R.randf() * 9., R.randf_range(.6, 1.7), 0, 2)]))
func _shell(a: float, b: float, flat := .45) -> Vector3: var d := _any(); d.y *= flat; return d.normalized() * R.randf_range(a, b) * KM

# ---------------------------------------------------------------- 0: a field that has seen battles before
func _plain() -> void:
	var K := [0, 2, 4, 20, 25, 3, 24, 22]
	for i in (4 if Gfx.lean else 8): _wreck(K[(i + R.randi() % 2) % 8], _shell(3.6 + i * 2.6, 4.6 + i * 3.4), 1. if i % 3 == 0 else R.randf() * .3)
	for i in 3: _scrap(_shell(6., 24.), 4. * KM, _few(120), 1.6, .4 * float(i == 0))
	_far_war(18)

# ---------------------------------------------------------------- 1: the lane
func _lane() -> void:
	var y := (Vector3.UP - lane * lane.y).normalized(); var z := lane.cross(y); var B := Basis(lane, y, z); var L := []; var S := []; var n := 9
	for i in range(-n, n + 1):
		for s in [-1, 1]:
			var p: Vector3 = B * Vector3(i * 5. * KM, -350, s * 2100.); var up := y.rotated(lane, s * .18); S.append([Transform3D(Basis(lane, up, lane.cross(up)).rotated(up, R.randf() * TAU).scaled(Vector3.ONE * 2.2), p), Color(.9, .62, .22) if absi(i) % 3 else Color(.85, .85, .82), Color(0, 0, R.randf() * .5, 0)])
			var c := Color(1., .16, .08) if s < 0 else Color(.15, 1., .42); L.append([p + up * 190., 340., Color(c.r, c.g, c.b, 3.), Color(-i * .085, .42, .10, 0)]); L.append([p + up * 190., 34., Color(1, .86, .62, .8), Color(0, 0, 0, 0)]); L.append([p - up * 150., 22., Color(c.r, c.g, c.b, .9), Color(0, 0, 0, 0)])
			for k in range(1, 5): var q: Vector3 = B * Vector3((i * 5. + k) * KM, -350, s * 2100.); L.append([q, 60., Color(c.r * .8 + .2, c.g * .8 + .2, c.b * .8 + .2, 2.4), Color(-(i + k / 5.) * .085, .42, .16, 0)]); L.append([q, 26., Color(1, .9, .7, .7), Color(0, 0, 0, 0)])
	if props.has("beacon"): _many(props.beacon, S, 40.)
	_lamps(L); var P := [Color(.72, .26, .09), Color(.12, .30, .38), Color(.62, .58, .50), Color(.62, .44, .10), Color(.20, .27, .18), Color(.42, .10, .08)]; var A := []; var T := []
	for g in _few(16):                         # some still hang together in blocks, most are on their own
		var c: Vector3 = B * Vector3(R.randf_range(-34., 34.) * KM, R.randfn() * 700. - 200., R.randfn() * 2300.); var b := _turned(); var paint: Color = P[R.randi() % 6]
		for i in 9: if R.randf() < .8: A.append([Transform3D(b.scaled(Vector3.ONE * 1.5), c + b * Vector3((i % 3 - 1) * 114., (i / 3 - 1) * 40., 0) + _any() * 3.), paint if R.randf() < .6 else P[R.randi() % 6], Color(b.x.x * .5 + .5, 0, R.randf() * .8, 0)])
		for i in 7: var q := c + Vector3(R.randfn(), R.randfn() * .6, R.randfn()) * 900.; (A if i % 4 else T).append([Transform3D(_turned().scaled(Vector3.ONE * 1.5), q), P[R.randi() % 6] if i % 4 else Color(.8, .8, .76), Color(R.randf(), R.randf_range(-.12, .12), R.randf(), 30.)])
	if props.has("container"): _many(props.container, A, 26.); _many(props.tank, T, 26.)
	for i in 3: _wreck([7, 22, 6][i], B * Vector3([-11., 17., 4.][i] * KM, [-900., 1300., 1900.][i], [3600., -4200., -7800.][i]), [1., .2, .6][i])
	_far_war(8)

# ---------------------------------------------------------------- 2: blind in the gas
const PAL := [[Vector3(.030, .062, .095), Vector3(.50, .19, .13), Vector3(.13, .42, .50)], [Vector3(.055, .030, .085), Vector3(.52, .14, .30), Vector3(.20, .28, .62)], [Vector3(.028, .060, .050), Vector3(.52, .34, .12), Vector3(.10, .40, .33)]]
var pics: Array = []; var turn_ := 0; var strip := 0; var mixed := 0.; var ready_ := 0.; var painted_at := Vector3.INF; var veil: ShaderMaterial; var puff: ShaderMaterial; var pal: Array; var flares: Array = []; var sun_was := Vector3.ZERO
const STRIPS := 32
func _nebula() -> void:
	pal = PAL[R.randi() % PAL.size()]; var s := Vector2i(512, 256) if Gfx.lean else Vector2i(1024, 512); var sd := R.randf() * 40.; var st0 := _any() * 3.4; var st1 := _any() * 3.; st0.y *= .4; st1.y *= .4
	for i in 2:                               # two pictures: one is seen while the other is painted anew from where we are now
		var v := SubViewport.new(); v.size = s; v.disable_3d = true; v.use_hdr_2d = true; v.render_target_clear_mode = SubViewport.CLEAR_MODE_NEVER; v.render_target_update_mode = SubViewport.UPDATE_DISABLED; add_child(v)
		var r := ColorRect.new(); r.material = _mat("gas", {c0 = pal[0], c1 = pal[1], c2 = pal[2], seed = sd, full = Vector2(s), steps = 18 if Gfx.lean else 30, star0 = Vector4(st0.x, st0.y, st0.z, .8), star1 = Vector4(st1.x, st1.y, st1.z, .7)}); r.size = Vector2(float(s.x) / STRIPS, s.y); v.add_child(r); pics.append([v, r])
	veil = _mat("veil", {gas_a = pics[0][0].get_texture(), gas_b = pics[1][0].get_texture(), gain = 0.}); veil.render_priority = -2; var q := MeshInstance3D.new(); q.mesh = QuadMesh.new(); q.material_override = veil; add_child(_still(q, 1e6))
	if not noise: var f := FastNoiseLite.new(); f.frequency = .012; f.fractal_octaves = 5; f.fractal_gain = .5; var n := NoiseTexture2D.new(); n.width = 256; n.height = 256; n.seamless = true; n.noise = f; n.generate_mipmaps = true; noise = n
	puff = _mat("puff", {tex_a = noise, c0 = pal[0], c1 = pal[1].lerp(pal[2], .4)}); puff.render_priority = -1; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = QuadMesh.new(); mm.instance_count = 14 if Gfx.lean else 44
	for i in mm.instance_count: mm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * R.randf_range(1800., 5200.)), Vector3(R.randf(), R.randf(), R.randf()) * 30. * KM))
	var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.material_override = puff; o.top_level = true; add_child(_still(o, 1e6))
func flare(p: Vector3, wide: float, c: Color, life := .5) -> void: flares.append([p - off, wide, c, life, life])          ## a light in the gas that the effects do not know of; p as seen from our ship
func _paint() -> void:
	var here := -off / (10. * KM); var sun: Vector3 = main.space.sun_dir if main else Vector3.RIGHT
	if strip == 0:
		if ready_ > 0. and mixed != float(turn_ ^ 1): return          # still going over to the last one
		if painted_at.distance_to(-off) < 700. and sun.dot(sun_was) > .99: return
		painted_at = -off; sun_was = sun; pics[turn_][1].material.set_shader_parameter("at", here); pics[turn_][1].material.set_shader_parameter("sun", sun)
	for k in (1 if ready_ > 0. else 1): var v: SubViewport = pics[turn_][0]; pics[turn_][1].position.x = strip * float(v.size.x) / STRIPS; v.render_target_update_mode = SubViewport.UPDATE_ONCE; strip += 1
	if strip >= STRIPS: strip = 0; if ready_ <= 0.: mixed = turn_; ready_ = .001
	if strip == 0: turn_ ^= 1
func _gas(dt: float) -> void:
	_paint(); if ready_ > 0.: ready_ = minf(1., ready_ + dt * .7)
	if ready_ > 0. and strip == 0: mixed = move_toward(mixed, float(turn_ ^ 1), dt * .4)
	for f in flares: f[3] -= dt
	flares = flares.filter(func(f): return f[3] > 0.); var L: Array = flares.map(func(f): return [f[2].a * f[3] / f[4] * f[1], f[0] + off, f[1], f[2], f[3] / f[4]])
	if main and main.fx:
		for a in main.fx.cards: if a[6].x != 1. and is_instance_valid(a[0]) and a[0].is_inside_tree(): var c: Color = a[0].get_instance_shader_parameter("tint"); L.append([minf(c.a, 3.) * a[2] / a[3] * a[5], a[0].global_position, a[5] * .8 + 60., c, a[2] / a[3]])
		for a in main.fx.glows: if a[4] > 14. and is_instance_valid(a[0]) and a[0].is_inside_tree(): L.append([a[2] / a[3] * a[4], a[0].global_position, a[4] * .8 + 40., a[5], a[2] / a[3]])
	L.sort_custom(func(a, b): return a[0] > b[0]); var F := PackedVector4Array(); var C := PackedVector3Array(); var n := mini(L.size(), 4 if Gfx.lean else 8)
	for i in 8:
		if i < n: var q: Array = L[i]; F.append(Vector4(q[1].x, q[1].y, q[1].z, q[2])); C.append(Vector3(q[3].r, q[3].g, q[3].b) * minf(q[3].a, 3.) * q[4] * .8)
		else: F.append(Vector4.ZERO); C.append(Vector3.ZERO)
	var eye: float = main.cam.position.length() if main else 0.
	for m in [veil, puff]: m.set_shader_parameter("fl", F); m.set_shader_parameter("fc", C); m.set_shader_parameter("fn", n); m.set_shader_parameter("gain", ready_)
	veil.set_shader_parameter("mixed", mixed); veil.set_shader_parameter("near_", eye + 900. + 300. * U); veil.set_shader_parameter("clearing", 1. - ready_ * .86); veil.set_shader_parameter("reach", 9500. / maxf(ready_, .02))
	puff.set_shader_parameter("off", Vector3(fposmod(off.x, 3e4), fposmod(off.y, 3e4), fposmod(off.z, 3e4))); puff.set_shader_parameter("clear", 700. + 500. * U)
	if main: var k := ready_; var a: Vector3 = pal[1].lerp(pal[2], .55); main.sun.light_energy *= 1. - .55 * k; main.sun.light_color = main.sun.light_color.lerp(Color(1., .80, .66), .6 * k); main.env.ambient_light_color = main.env.ambient_light_color.lerp(Color(a.x, a.y, a.z) * 1.6, k); main.env.ambient_light_energy = lerpf(main.env.ambient_light_energy, .62, k)

# ---------------------------------------------------------------- 3: the station under siege
var station: Node3D; var ring_: Node3D; var smats := {}; var hurt := 0.; var hurt_to := 0.; var stage := 0; var pylons: Array = []; var beams: Array = []; var shield: ShaderMaterial; var bubble: MeshInstance3D; var up := 1.; var fires: Array = []; var hits := [Vector4(0, 1, 0, 9), Vector4(0, 1, 0, 9), Vector4(0, 1, 0, 9), Vector4(0, 1, 0, 9)]; var look_at_ := Vector3.INF
static func skins(age := 0., unit := 1.) -> Dictionary:          ## the materials of a station, one for each slot of its model
	var M := {}
	for q in [["hull", Color(.44, .45, .47), .6, .5, .30, Color.BLACK], ["dark", Color(.15, .16, .175), .7, .5, .06, Color.BLACK], ["panel", Color(.09, .05, .05), .35, .3, 0., Color.BLACK], ["lamp", Color(.5, .45, .4), .5, 0., 0., Color(3.2, 2.5, 1.6)], ["red", Color(.3, .05, .05), .5, 0., 0., Color(9., .5, .3)], ["power", Color(.2, .3, .35), .4, 0., 0., Color(.5, 2.2, 3.6)]]:
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/arena_station.gdshader"); m.set_shader_parameter("base", q[1]); m.set_shader_parameter("rough", q[2]); m.set_shader_parameter("metal", q[3]); m.set_shader_parameter("windows", q[4]); m.set_shader_parameter("glow", Vector3(q[5].r, q[5].g, q[5].b)); m.set_shader_parameter("cells", 1. if q[0] == "panel" else 0.); m.set_shader_parameter("age", age); m.set_shader_parameter("unit", unit); M[q[0]] = m
	return M
static func dress(n: Node, M: Dictionary) -> void:
	for c in n.find_children("*", "MeshInstance3D", true, false): for i in c.mesh.get_surface_count(): c.set_surface_override_material(i, M.get(String(c.mesh.surface_get_material(i).resource_name), M.hull))
func _siege() -> void:
	station = load("res://models/harbour.glb").instantiate(); add_child(station); station.position = site; station.basis = Basis(Vector3(0, 0, 1), .10) * Basis(Vector3(1, 0, 0), .06); smats = skins(); dress(station, smats); ring_ = station.find_child("ring*", true, false)
	shield = _mat("shield"); bubble = MeshInstance3D.new(); var s := SphereMesh.new(); s.radial_segments = 64; s.rings = 32; s.radius = 1.; s.height = 2.; bubble.mesh = s; bubble.material_override = shield; add_child(bubble); bubble.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; bubble.position = site; bubble.scale = Vector3(6500, 7300, 6500)
	var L := []; var pm := skins(0., .5)
	for i in 6:
		var a := i * TAU / 6 + .3; var p := site + Vector3(cos(a) * 6900., (1700. if i % 2 else -1900.), sin(a) * 6900.); var o := MeshInstance3D.new(); o.mesh = props.get("pylon"); o.position = p; add_child(o); var d := (site + Vector3(0, p.y - site.y, 0) * .4 - p).normalized(); o.basis = Basis(Quaternion(Vector3.UP, d)).scaled(Vector3.ONE * 1.6)
		if o.mesh: for k in o.mesh.get_surface_count(): o.set_surface_override_material(k, pm.get(String(o.mesh.surface_get_material(k).resource_name), pm.hull))
		var glow := _lamps([[p + d * 820., 520., Color(.3, .7, 1., 1.5), Color(i * .17, .5, .3, 0)], [p + d * 820., 260., Color(.4, .8, 1., 1.), Color(0, 0, 0, 0)], [p - d * 700., 60., Color(1., .1, .05, 1.6), Color(i * .3, .7, .1, 0)]]); pylons.append([o, true, glow, 1.])
	for i in (3 if Gfx.lean else 6):          # searchlights: on the arms of the berths and on the drums
		var h := Node3D.new(); add_child(h); var a := i * TAU / 6 + .55; h.position = site + Vector3(cos(a) * (3900. if i % 2 else 1100.), 3500. if i % 2 else -2300., sin(a) * (3900. if i % 2 else 1100.)); var b := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = 1.; c.bottom_radius = .05; c.height = 1.; c.radial_segments = 40; c.rings = 1; c.cap_top = false; c.cap_bottom = false; b.mesh = c; b.material_override = _mat("beam"); b.scale = Vector3(820, 21000, 820); b.rotation.x = PI / 2; b.position.z = 10500.; b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; h.add_child(b)          # looks along +z
		var hd := MeshInstance3D.new(); hd.mesh = props.get("searchlight"); hd.scale = Vector3.ONE * 2.4; hd.rotation.x = PI / 2; h.add_child(hd); if hd.mesh: for k in hd.mesh.get_surface_count(): hd.set_surface_override_material(k, pm.get(String(hd.mesh.surface_get_material(k).resource_name), pm.hull))
		_lamps([[Vector3(0, 0, 90), 190., Color(.85, .93, 1., 2.6), Color(0, 0, 0, 0)]], h); var l: SpotLight3D = null
		if not Gfx.lean and i < 3: l = SpotLight3D.new(); l.spot_range = 24000.; l.spot_angle = 4.4; l.light_energy = 26.; l.spot_attenuation = .35; l.light_color = Color(.85, .93, 1.); l.rotation.y = PI; h.add_child(l)
		beams.append([h, b, l, R.randf() * 9., 1.])
	for i in 3:                                # what burns at each stage
		var F := []; for k in 9: var a := R.randf() * TAU; var y: float = [-3200., -500., 900., 2600., 3300.][R.randi() % 5]; var r := R.randf_range(480., 640.) if k % 3 else R.randf_range(2300., 3300.); F.append([site + Vector3(cos(a) * r, y if k % 3 else 0., sin(a) * r), R.randf_range(110., 380.), Color(1., .42, .12, 1.3), Color(R.randf(), 0, 0, 1)])
		var f := _lamps(F); f.visible = false; var n := get_child_count(); _scrap(site + _shell(2., 4.), 2600., _few(110), 2.6, .7); var g := [f]; for c in range(n, get_child_count()): get_child(c).visible = false; g.append(get_child(c))
		fires.append(g)
	for i in 3: _wreck([25, 4, 20][i], site + _shell(9., 15.), 1.)
	_far_war(8)
func damage(n: int) -> void:                 ## 0 sound, 1 hit, 2 failing, 3 lost
	stage = clampi(n, 0, 3); hurt_to = [0., .42, .72, 1.][stage]; for i in 3: for q in fires[i]: q.visible = i < stage
	for i in 6: pylon(i, i >= stage * 2)
func pylon(i: int, on: bool) -> void: pylons[i][1] = on
func shield_hit(p: Vector3) -> void:         ## p as seen from our ship
	var o := 0; for i in 4: if hits[i].w > hits[o].w: o = i
	var d := (p - off - site).normalized(); hits[o] = Vector4(d.x, d.y, d.z, 0.)
func _guard(dt: float) -> void:
	hurt = move_toward(hurt, hurt_to, dt * .25); for k in smats: smats[k].set_shader_parameter("hurt", hurt)
	if ring_: ring_.rotate_object_local(Vector3.UP, dt * .05 * (1. - hurt))
	if stage == 3: station.rotate(Vector3(.6, .2, .77).normalized(), dt * .004)
	var on := 0.
	for q in pylons: q[3] = move_toward(q[3], 1. if q[1] else 0., dt * .8); on += q[3]; q[2].visible = q[3] > .01; q[2].material_override.set_shader_parameter("gain", q[3])
	up = lerpf(up, on / 6. if on > 1.5 else 0., 1 - exp(-dt * 1.5)); for i in 4: hits[i].w = minf(9., hits[i].w + dt)
	bubble.visible = up > .01; shield.set_shader_parameter("power", up * (.8 + .2 * sin(clock * 1.7)) if on > 5.5 else up * (.55 + .45 * float(fposmod(clock * 3.1 + sin(clock * 9.), 1.) > .25))); shield.set_shader_parameter("hit", PackedVector4Array(hits))
	for i in beams.size():                     # they sweep the field, or keep to what they were told to look at
		var b: Array = beams[i]; b[4] = move_toward(b[4], 1. if i < beams.size() * (1. - stage / 3.) else 0., dt); var t: float = clock * .11 + b[3]; var o: Vector3 = b[0].position; var g := Vector3(sin(t * 1.3 + i) * 9000., sin(t * .9 + i * 2.) * 3200., cos(t) * 7000.); if look_at_ != Vector3.INF and i < 2: g = look_at_ - off
		var w := Basis.looking_at((o - g).normalized(), Vector3.UP); b[0].basis = Basis(b[0].basis.get_rotation_quaternion().slerp(w.get_rotation_quaternion(), 1 - exp(-dt * .9))); b[0].visible = b[4] > .01; b[1].set_instance_shader_parameter("power", b[4] * .34); if b[2]: b[2].light_energy = 26. * b[4]
func seek(p: Vector3) -> void: look_at_ = p           ## two of the searchlights follow this place, as seen from our ship; Vector3.INF: none

# ---------------------------------------------------------------- 4: beside the hole
var hm: ShaderMaterial; var tm: ShaderMaterial; var sm: ShaderMaterial; var axis := Vector3.UP; var hot := DirectionalLight3D.new()
func _hole() -> void:
	var d := hole.length(); var e := hole / d; var side := e.cross(Vector3.UP).normalized(); axis = side.cross(e).normalized().rotated(e, .24).rotated(side, .12)          # the disc is seen from a little above, tilted
	hm = ShaderMaterial.new(); hm.shader = load("res://shaders/hole.gdshader"); hm.render_priority = -3; hm.set_shader_parameter("inv_r", 1. / rh); hm.set_shader_parameter("axis", axis); hm.set_shader_parameter("heat", .55); hm.set_shader_parameter("tint", Vector3(1., .68, .36)); hm.set_shader_parameter("power", 1.); hm.set_shader_parameter("jet", 0.); var q := MeshInstance3D.new(); q.mesh = Space.ball; q.material_override = hm; add_child(_still(q, 4e5))
	var ex := axis.cross(Vector3(0, 0, 1)).normalized(); var ez := ex.cross(axis); tm = _mat("tide", {tex_a = load("res://textures/detail.png"), ex = ex, ey = axis, ez = ez, r0 = 100. * KM, r1 = rh * 11.5, wind = 2.6, arms = 3.}); mats.append(tm)
	if Rocks.meshes.is_empty(): for k in 3: Rocks.meshes.append(Rocks.rock(k))
	var M: Array = Rocks.meshes.duplicate(); for k in 3: if props.has("scrap%d" % k): M.append(props["scrap%d" % k])
	for k in M.size():
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = M[k]; mm.instance_count = _few(420 if k < 3 else 130); var z := 1. if k < 3 else .022
		for i in mm.instance_count: mm.set_instance_transform(i, Transform3D(_turned().scaled(Vector3.ONE * z * minf(900., 34. * pow(R.randf(), -.75))), Vector3.ZERO)); var n := clampf((roundf(R.randf() * 3.) + .5 + R.randfn() * .16) / 3., 0., 1.); mm.set_instance_custom_data(i, Color(R.randf(), fposmod(n, 1.), .5 + R.randfn() * .28, R.randf()))
		var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.material_override = tm; add_child(_still(o, 4e5))
	sm = _mat("stream", {tex_a = load("res://textures/detail.png"), axis = axis, gain = .5}); var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var N := 90
	for arm in 3:
		for lay in 3:                          # each arm: one ribbon lying flat, two standing in it at a slant
			var o0 := st.get_meta("n", 0) as int; var lean_: float = [0., .7, -.7][lay]
			for i in N + 1:
				var t := float(i) / N; var r := 100. * KM * pow(rh * 10.5 / (100. * KM), t); var a := arm * TAU / 3. + 2.6 * log(100. * KM / r) + .10 * sin(t * 9. + arm + lay); var er := ex * cos(a) + ez * sin(a); var w: Vector3 = (er * cos(lean_) + axis * sin(lean_)) * r * [.13, .055, .055][lay]
				for s in [-1., 1.]: st.set_uv(Vector2(t, s * .5 + .5)); st.set_color(Color((arm * 3 + lay) / 9., 0, 0)); st.set_normal((axis * cos(lean_) - er * sin(lean_))); st.add_vertex(er * r + w * s)
			for i in N: var j := o0 + i * 2; for v in [j, j + 1, j + 2, j + 1, j + 3, j + 2]: st.add_index(v)
			st.set_meta("n", o0 + (N + 1) * 2)
	var g := MeshInstance3D.new(); g.mesh = st.commit(); g.material_override = sm; g.position = hole; add_child(_still(g, 4e5)); hot.shadow_enabled = false; hot.light_color = Color(1., .62, .34); hot.light_energy = 1.1; hot.light_specular = .8; add_child(hot)
	for i in 2: _wreck([20, 0][i], _shell(7., 14.), .2)
func _pull(_dt: float) -> void:
	var h := off + hole; hm.set_shader_parameter("at", h / rh); hm.set_shader_parameter("clock", clock * .5); for m in [tm, sm]: m.set_shader_parameter("hole", h)
	if main: for k in ["milky", "place", "gal", "milk", "place_k"]: hm.set_shader_parameter(k, main.space.sky.get_shader_parameter(k))
	hot.look_at_from_position(Vector3.ZERO, -h, Vector3.UP if absf(h.normalized().y) < .95 else Vector3.RIGHT); hot.position = Vector3.ZERO
	if main: main.sun.light_energy *= .7; main.fill.light_energy *= .5

# ---------------------------------------------------------------- 5: our own flag
var cloth: Array = []; var lamps_: Array = []; var buoys: MultiMeshInstance3D; var home: Node3D
func _flag() -> void:
	var S := []; var pm := PlaneMesh.new(); pm.orientation = PlaneMesh.FACE_Z; pm.size = Vector2(146, 156); pm.subdivide_width = 22; pm.subdivide_depth = 1; pm.center_offset = Vector3(75, 0, 0); var m := _mat("banner"); cloth.append(m); var L := []
	for i in 18:                               # two arcs, open towards both sides, and a gate in the middle of each
		var s := 1. if i < 9 else -1.; var k := i % 9 - 4; var a := k * .23; var p := Vector3(sin(a) * 15., (absf(k) * .5 - .9) + (.9 if k % 2 else 0.), s * (cos(a) * 15. - 5.5)) * KM; var z := 5.2 if k == 0 else 3.6; var yaw := (0. if s > 0 else PI) + a * s * .8 + (PI if k < 0 else 0.); var b := Basis(Vector3.UP, yaw).scaled(Vector3.ONE * z)
		S.append([Transform3D(b, p), Color(.8, .8, .78), Color(0, 0, .1, 0)]); var c := MeshInstance3D.new(); c.mesh = pm; c.material_override = m; c.transform = Transform3D(b, p + Vector3.UP * 10. * z); c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(c)
		L.append([p + Vector3.UP * 116. * z, 210., Color(1, 1, 1, 2.2), Color(absf(k) * .11, .5, .14, 0)]); L.append([p + Vector3.UP * 116. * z, 60., Color(1, 1, 1, .9), Color(0, 0, 0, 0)]); L.append([p - Vector3.UP * 122. * z, 46., Color(1, 1, 1, .7), Color(0, 0, 0, 0)])
	for s in [-1., 1.]: for i in range(-40, 41): var a := i * .023; L.append([Vector3(sin(a) * 15., (absf(i) * .05 - .9), s * (cos(a) * 15. - 5.5)) * KM, 46., Color(1, 1, 1, 2.), Color(absf(i) * .022, .5, .24, 0)])          # a string of small lamps from buoy to buoy
	if props.has("buoy"): buoys = _many(props.buoy, S, 40.)
	lamps_ = [_lamps(L)]; colour(tint); _far_war(6); _wreck(20, _shell(11., 17.), .2)
func colour(c: Color) -> void:               ## our own colour, wherever it shows
	tint = c; var v := Vector3(c.r, c.g, c.b); v = v * v; for m in cloth: m.set_shader_parameter("tint", v)
	for l in lamps_: for i in l.multimesh.instance_count: var a: float = l.multimesh.get_instance_color(i).a; var w := c.lerp(Color.WHITE, .12); l.multimesh.set_instance_color(i, Color(w.r, w.g, w.b, a))
	if buoys: for i in buoys.multimesh.mesh.get_surface_count(): var m: ShaderMaterial = buoys.multimesh.mesh.surface_get_material(i); if m.get_meta("own", m.get_shader_parameter("glow") == SKIN.power[2]): m.set_meta("own", true); m.set_shader_parameter("glow", v * 3.6)

# ---------------------------------------------------------------- the base
## The player's base, for any scene: steps [dock, workshop, battery, quarters], each 0 (a ruin) to 3. About 3 km long; call `rise` to change it, and turn node.get_node("quarters") slowly about y if it is lived in.
static func base(steps: Array) -> Node3D: var n := Node3D.new(); n.name = "own_base"; rise(n, steps); return n
static func rise(n: Node3D, steps: Array) -> void:
	for c in n.get_children(): n.remove_child(c); c.queue_free()
	var sum := 0; for s in steps: sum += int(s)
	for k in 5:
		var core := k == 4; var s := sum / 4 if core else clampi(int(steps[k]), 0, 3); var g: Node3D = load("res://models/own_base_%s.glb" % ("core" if core else "%s_%d" % [SECTIONS[k], s])).instantiate(); g.name = "core" if core else SECTIONS[k]; var M := skins([.95, .42, .12, 0.][s], .55); dress(g, M); n.add_child(g); if s == 0: M.lamp.set_shader_parameter("glow", Vector3(.25, .16, .08)); M.power.set_shader_parameter("glow", Vector3.ZERO)
		for c in g.find_children("*", "MeshInstance3D", true, false): var far: bool = String(c.name).ends_with("_far"); c.visibility_range_begin = 9000. if far else 0.; c.visibility_range_end = 0. if far else 9000.; c.visibility_range_begin_margin = 0.; c.visibility_range_end_margin = 0.
