class_name Space extends Node3D
## Everything beyond gun range: the stars of the catalogue, the Milky Way, suns, planets. Placed by true distance and size; positions are kept in 64-bit numbers and only differences are handed to the graphics card.
const LY := 9.4607e15; const DAY := 86400.
const KIND := ["암석 행성", "용암 행성", "바다 행성", "사막 행성", "얼음 행성", "두꺼운 구름 행성", "거대 가스 행성", "뜨거운 가스 행성", "얼음 거대 행성"]
const TEX := ["mercury", "venus", "earth", "moon", "mars", "jupiter", "saturn", "uranus", "neptune", "", ""]
const SHARP := {"mercury": ["day"], "venus": ["day"], "earth": ["day", "night", "clouds", "water"], "moon": ["day", "bumps"], "mars": ["day"], "jupiter": ["day"], "saturn": ["day"], "uranus": ["day"], "neptune": ["day"]}
const FILE := {"earth/day": "earth_day", "earth/night": "earth_night", "earth/clouds": "earth_clouds", "earth/water": "earth_water", "moon/bumps": "moon_normal"}
const AIR := [Color(.5, .5, .5), Color(.9, .35, .15), Color(.22, .46, 1.), Color(.85, .55, .35), Color(.45, .65, .95), Color(.95, .8, .5), Color(.85, .72, .55), Color(.8, .4, .3), Color(.4, .75, 1.)]
const TILE := {"venus": Color(.95, .82, .55), "mars": Color(.80, .52, .38), "jupiter": Color(.85, .74, .60), "saturn": Color(.9, .8, .6), "uranus": Color(.55, .82, .9), "neptune": Color(.3, .5, 1.)}
const SPINS := {"mercury": [329.5988, 6.1385108], "venus": [160.2, -1.4813688], "earth": [190.147, 360.9856235], "moon": [38.3213, 13.17635815], "mars": [176.63, 350.89198226], "jupiter": [284.95, 870.536], "saturn": [38.9, 810.7939024], "uranus": [203.81, -501.1600928], "neptune": [253.18, 536.3128492]}
static var systems: Array = []; static var ball: SphereMesh; static var star_mesh: ArrayMesh

static func load_all() -> void:
	if systems.size(): return
	for l in FileAccess.get_file_as_string("res://data/galaxy.txt").split("\n", false):
		var f := l.split("|")
		if f[0] == "S": systems.append({id = int(f[1]), name = f[2], ly = [float(f[3]), float(f[4]), float(f[5])], at = Net.g([float(f[3]), float(f[4]), float(f[5])]), danger = int(f[6]), cls = f[7], stars = [], bodies = [], sites = [], cat = 0, sky = 0, seed = 0, note = "", spin = 0., mag = 0, z = 0., jet = 0}); continue
		var s: Dictionary = systems[-1]
		match f[0]:
			"D":
				s.cat = int(f[1]); s.sky = int(f[2]); s.seed = int(f[3]); s.tint = Color(float(f[4]), float(f[5]), float(f[6])); s.size = float(f[7]); s.err = int(f[8]); s.arrive = float(f[10]); s.src = int(f[9]); s.note = f[11]; s.axis = Net.g([sin(s.seed) * .6, cos(s.seed * 1.7) * .6, 1.]).normalized()
				if s.cat == 2: var q := s.note.split("/", true, 2) as PackedStringArray; s.spin = float(q[0]); s.mag = int(q[1]); s.note = q[2]
				if s.cat == 6: var q := s.note.split("/", true, 2) as PackedStringArray; s.z = float(q[0]); s.jet = int(q[1]); s.note = q[2]
			"T": s.stars.append({stop = 14. if f[1] == "BH" else 25. if f[1] in ["PSR", "NS"] else 6., cls = f[1], mass = float(f[2]), r = float(f[3]), temp = float(f[4]), lum = float(f[5]), p = [float(f[6]), float(f[7]), float(f[8])], col = Color(float(f[9]), float(f[10]), float(f[11]))})
			"P": s.bodies.append({name = f[1], kind = int(f[2]), parent = int(f[3]), p = [float(f[4]), float(f[5]), float(f[6])], r = float(f[7]), mu = float(f[8]), temp = int(f[9]), src = int(f[10]), flag = int(f[11]), pole = Net.g([float(f[12]), float(f[13]), float(f[14])]).normalized(), rot = float(f[15]), tex = int(f[16]), ring = Vector2(float(f[17]), float(f[18])), seed = int(f[19]), stop = float(f[20]), atm = float(f[21]), a = float(f[22]), per = float(f[23]), note = f[24]})
			"N": s.sites.append({kind = int(f[1]), name = f[2], p = [float(f[3]), float(f[4]), float(f[5])], body = int(f[6])})

	for s in systems: if s.cat: for t in s.stars: for q in s.stars: if q != t and not t.cls in ["BH", "PSR", "NS"]: t.stop = minf(t.stop, maxf(1.3, .45 * gap(q.p, t.p) / t.r))      # the same rule as on the server

static func _points(v: PackedVector3Array, c: PackedColorArray, m: PackedFloat32Array) -> ArrayMesh:
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_CUSTOM0] = m
	var q := ArrayMesh.new(); q.add_surface_from_arrays(Mesh.PRIMITIVE_POINTS, a, [], {}, Mesh.ARRAY_CUSTOM_R_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); q.custom_aabb = AABB(-Vector3.ONE * 1e5, Vector3.ONE * 2e5); return q
static func crowd(s: Dictionary) -> ArrayMesh:        ## the stars round a far place, which no catalogue knows: made up, but always the same ones. A cluster gets its own
	var R := RandomNumberGenerator.new(); R.seed = s.seed + 99; var v := PackedVector3Array(); var c := PackedColorArray(); var m := PackedFloat32Array(); var put := func(p: Vector3, mag: float, warm: float): v.append(p); m.append(mag); c.append(Color(1., .62, .36).lerp(Color(.95, .93, .9), clampf(warm * 2., 0, 1)).lerp(Color(.55, .70, 1.), clampf(warm * 2. - 1., 0, 1)))
	for i in (400 if s.cat == 5 else 3200): put.call(Vector3(R.randfn(), R.randfn(), R.randfn()) * 260., 6.5 - 8.5 * pow(R.randf(), 2.2), R.randf())
	if s.cat == 4:
		var dense: bool = s.sky == 9; var n := 14000 if dense else 420; var off_: Vector3 = Vector3(R.randfn(), R.randfn(), R.randfn()).normalized() * s.size * .35
		for i in n: var r: float = s.size * (.16 / sqrt(maxf(1e-3, pow(R.randf(), -.66) - .999)) if dense else absf(R.randfn()) * .42); var w := R.randf(); put.call(Vector3(R.randfn(), R.randfn(), R.randfn()).normalized() * minf(r, s.size * 2.5) + off_, (4.2 - 7. * pow(R.randf(), 1.9)) if dense else 5. - 7.5 * pow(R.randf(), 1.6), w * .45 if dense else (w * .5 + .5 if s.tint.b > .85 else w))
	return _points(v, c, m)

static func field() -> ArrayMesh:          ## 28,900 points; their brightness from here is worked out on the graphics card
	if star_mesh: return star_mesh
	var raw := FileAccess.get_file_as_bytes("res://data/stars.bin").to_float32_array(); var n := raw.size() / 7; var v := PackedVector3Array(); var c := PackedColorArray(); var m := PackedFloat32Array(); v.resize(n); c.resize(n); m.resize(n)
	for i in n: var k := i * 7; v[i] = Vector3(raw[k], raw[k + 2], -raw[k + 1]); m[i] = raw[k + 3]; c[i] = Color(raw[k + 4], raw[k + 5], raw[k + 6])
	star_mesh = _points(v, c, m); return star_mesh

static func off(p: Array, q: Array) -> Vector3: return Vector3(p[0] - q[0], p[2] - q[2], -(p[1] - q[1]))      # p - q, 64-bit, in the axes of the game
static func gap(p: Array, q: Array) -> float: return sqrt((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2)
static func here(sys: int, kind: String, i: int) -> Array:
	var s: Dictionary = systems[sys]; var L: Array = s.bodies if kind == "p" else s.sites if kind == "n" else s.stars if kind == "t" else []
	return L[i].p if i >= 0 and i < L.size() else []

var main: Node3D; var sky: ShaderMaterial; var sm := ShaderMaterial.new(); var sys := -1; var balls: Array = []; var suns: Array = []; var o := [0., 0., 0.]; var near := -1; var sun_dir := Vector3.RIGHT; var sun_k := 1.; var sun_col := Color.WHITE; var shine := Color.BLACK; var shine_dir := Vector3.DOWN
var loads := {}; var sharp := {}; var ref_dir := Vector3.ZERO; var ref_size := -1.; var ref_sun := Vector3.ZERO; var clock := 0.; var travel := 0.

func _ready() -> void:
	load_all(); if not ball: ball = SphereMesh.new(); ball.radius = .5; ball.height = 1.; ball.radial_segments = 64; ball.rings = 32; ball.custom_aabb = AABB(-Vector3.ONE * 4e5, Vector3.ONE * 8e5)
	sky = ShaderMaterial.new(); sky.shader = load("res://shaders/sky.gdshader"); _sky("milky", load("res://textures/planets/milky_way.png"))
	var ob := deg_to_rad(23.439291111); var ecl := Basis(Vector3(1, 0, 0), Vector3(0, 0, 1), Vector3(0, -1, 0))        # game -> ecliptic: x, -z, y
	var equ := Basis(Vector3(1, 0, 0), Vector3(0, cos(ob), sin(ob)), Vector3(0, -sin(ob), cos(ob))); var gal := Basis(Vector3(-.0548755604, .4941094279, -.8676661490), Vector3(-.8734370902, -.4448296300, -.1980763734), Vector3(-.4838350155, .7469822445, .4559837762))
	galaxy = gal * equ * ecl; _sky("gal", galaxy)
	for q in [sm, cm]: q.shader = load("res://shaders/stars.gdshader"); q.render_priority = -128
	crowd_ = MeshInstance3D.new(); crowd_.material_override = cm; crowd_.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; crowd_.extra_cull_margin = 16384; crowd_.visible = false; add_child(crowd_)
	var m := MeshInstance3D.new(); m.mesh = field(); m.material_override = sm; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.extra_cull_margin = 16384; add_child(m)
	add_child(rocks); streaks = _lines(sl); motes = [_lines(dm[0]), _lines(dm[1])]; for q in dm: q.set_shader_parameter("dust", true)
	for n in ["planet", "planet_made", "star_ball", "hole", "pulsar"]: warm.append(load("res://shaders/%s.gdshader" % n)); var wm := ShaderMaterial.new(); wm.shader = warm[-1]; var wq := _node(wm); wq.scale = Vector3.ONE * 1e-6; get_tree().create_timer(2.).timeout.connect(wq.queue_free)
	line_job = WorkerThreadPool.add_task(func(): line_arr = [_spread(Space.field().surface_get_arrays(0)), _grains()])
	tm.shader = load("res://shaders/tunnel.gdshader"); tm.render_priority = -1; tun = _node(tm); tun.visible = false

var warm: Array = []                       # every kind of star and planet is made ready at the start, not on the way to one
var lows := {}                              ## the small pictures stay in memory: reading them again made every return to a system stutter
func _low(n: String) -> Texture2D:
	if not lows.has(n): lows[n] = load("res://textures/planets/low/%s.jpg" % n)
	return lows[n]
func set_system(i: int) -> void:
	if i == sys: return
	sys = i; for b in balls + suns: b.node.queue_free()
	balls.clear(); suns.clear(); sharp.clear(); loads.clear(); var s: Dictionary = systems[i]
	for t in s.stars:
		var m := ShaderMaterial.new(); var hole: bool = t.cls == "BH"; var ns: bool = t.cls in ["PSR", "NS"]; m.shader = load("res://shaders/%s.gdshader" % ("hole" if hole else "pulsar" if ns else "star_ball")); m.set_shader_parameter("inv_r", 1. / t.r); m.set_shader_parameter("tint", t.col)
		if hole or ns: m.set_shader_parameter("axis", s.axis)
		if hole: m.set_shader_parameter("milky", sky.get_shader_parameter("milky")); m.set_shader_parameter("jet", 1.6 if s.jet else 0.); m.set_shader_parameter("heat", 1. if s.cat == 6 else .3)
		if ns: m.set_shader_parameter("beams", 1. if t.cls == "PSR" else 0.); m.set_shader_parameter("wind", 1. if s.sky == 3 else 0.); if s.mag: m.set_shader_parameter("tint", Color(.95, .62, 1.))
		suns.append({d = t, mat = m, node = _node(m)})
	var far: float = smoothstep(60., 900., s.at.length()); near_k = 1. - far; crowd_.visible = far > 0.; crowd_.mesh = crowd(s) if far > 0. else null; 
	place_(i)
	for b in s.bodies:
		var m := ShaderMaterial.new(); var n: String = TEX[b.tex] if b.tex >= 0 else ""; m.shader = load("res://shaders/planet.gdshader" if n else "res://shaders/planet_made.gdshader"); m.set_shader_parameter("inv_r", 1. / b.r); var air: Color = AIR[b.kind]; var th: float = b.atm
		if n:
			m.set_shader_parameter("day", _low(FILE.get(n + "/day", n))); if n == "earth": for q in ["night", "clouds", "water"]: m.set_shader_parameter(q, _low("earth_" + q))
			air = TILE.get(n, air); th = {earth = 1., venus = 1.4, mars = .35}.get(n, 0.); m.set_shader_parameter("texels", {earth = 4096., mercury = 8192., moon = 8192., mars = 8192.}.get(n, 4096.) if n == "earth" else 1024.); m.set_shader_parameter("soft", .4 if n in ["venus", "jupiter", "saturn", "uranus", "neptune"] else .02 if n in ["moon", "mercury"] else .10); m.set_shader_parameter("bright", {moon = .85, mercury = .8, mars = .95, venus = .95, earth = 1.05}.get(n, .9)); m.set_shader_parameter("grain", .12 if n in ["moon", "mercury", "mars"] else .05)
			if n == "saturn": m.set_shader_parameter("ring_tex", load("res://textures/planets/saturn_ring.png"))
			if n in ["jupiter", "saturn", "uranus", "neptune"]: th = 1.
		else: _colours(m, b, s)
		var hgt: float = th * .006 * clampf(6.4e6 / b.r, .6, 1.6) if th > 0 else 0.; m.set_shader_parameter("air", Vector3(air.r, air.g, air.b)); m.set_shader_parameter("thick", hgt); m.set_shader_parameter("ring", b.ring / b.r); balls.append({d = b, mat = m, node = _node(m), n = n, air = air, dist = 1e30, prime = _prime(b)})
	ref_size = -1.

func _node(m: ShaderMaterial) -> MeshInstance3D: var q := MeshInstance3D.new(); q.mesh = ball; q.material_override = m; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(q); return q
func _colours(m: ShaderMaterial, b: Dictionary, s: Dictionary) -> void:
	var R := RandomNumberGenerator.new(); R.seed = b.seed + 1; var red: float = 1. if s.stars[0].temp < 3900 else 0.; var L: Array = [
		[Color(.10, .095, .09), Color(.26, .24, .22), Color(.38, .34, .30)], [Color(.03, .025, .025), Color(.10, .075, .07), Color(.17, .12, .10)], [Color(.10, .13, .055), Color(.30, .24, .13), Color(.38, .35, .30)], [Color(.30, .15, .07), Color(.55, .34, .18), Color(.66, .50, .34)],
		[Color(.42, .50, .58), Color(.70, .76, .82), Color(.55, .47, .42)], [Color(.62, .48, .26), Color(.85, .74, .50), Color(.9, .85, .7)], [Color(.42, .28, .18), Color(.75, .63, .48), Color(.86, .80, .70)], [Color(.07, .045, .06), Color(.20, .10, .09), Color(.36, .16, .09)], [Color(.12, .32, .50), Color(.22, .52, .66), Color(.55, .80, .88)]][b.kind]
	if b.name == "이오": L = [Color(.42, .30, .10), Color(.80, .68, .30), Color(.86, .82, .62)]; m.set_shader_parameter("kind", 0)
	var h := R.randf_range(-.045, .045); if b.name == "이오": h = 0.
	var sat := R.randf_range(.65, 1.25); var v := R.randf_range(.8, 1.15); if b.kind == 6 and R.randf() < .35: h += .08; sat *= .6
	if b.kind == 8 and R.randf() < .4: h += R.randf_range(-.09, .06)
	for i in 3:
		var c: Color = L[i]; c = Color.from_hsv(fposmod(c.h + h, 1.), clampf(c.s * sat, 0, 1), clampf(c.v * v, 0, 1)); if red > 0 and b.kind == 2 and i < 2: c = c.lerp(Color(.09, .05, .07), .5)          # under a red sun leaves would be dark
		m.set_shader_parameter("c%d" % i, Vector3(c.r, c.g, c.b))
	m.set_shader_parameter("kind", 0 if b.name == "이오" else b.kind); m.set_shader_parameter("seed", float(b.seed % 997) * .021 + .37); if b.ring.y > 0: var c := Color.from_hsv(R.randf_range(.05, .13), R.randf_range(.05, .4), R.randf_range(.6, .95)); m.set_shader_parameter("ring_col", Vector3(c.r, c.g, c.b))

func _prime(b: Dictionary) -> Array:       ## where longitude 0 points at the start, and how fast it turns (degrees a day)
	var ob := deg_to_rad(23.439291111); var ncp := Net.g([0, sin(ob), cos(ob)]); var q := ncp.cross(b.pole); q = Net.g([0, cos(ob), -sin(ob)]) if q.length() < 1e-4 else q.normalized(); var n: String = TEX[b.tex] if b.tex >= 0 else ""
	return [q, SPINS[n][0], SPINS[n][1]] if SPINS.has(n) else [q, float(b.seed % 360), 8640. / maxf(1., b.rot)]
static func days() -> float: var t := Time.get_unix_time_from_system(); return 9852.5 + fposmod(t, DAY) / DAY        # the positions are those of 23 December 2026; only the clock goes on
func turn(k: Dictionary) -> Basis:         ## columns: prime meridian, north, and the third axis
	var w := deg_to_rad(fposmod(k.prime[1] + k.prime[2] * days(), 360.)); var x: Vector3 = k.prime[0].rotated(k.d.pole, w); return Basis(x, k.d.pole, x.cross(k.d.pole))

# ---- the sky of a far place: painted in strips while we are on the way, a little each frame
var cm := ShaderMaterial.new(); var crowd_: MeshInstance3D; var galaxy: Basis; var near_k := 1.; var fold := 0.; var pv: SubViewport; var pr: ColorRect; var pm := ShaderMaterial.new(); var painted := -1; var shown := -1; var strip := -1; var hold: ImageTexture
const STRIPS := 48
func paint(i: int) -> void:
	if painted == i or systems[i].sky == 0: return
	if not pv:
		pv = SubViewport.new(); pv.size = Vector2i(2048, 1024) if Gfx.light() else Vector2i(4096, 2048); pv.disable_3d = true; pv.render_target_clear_mode = SubViewport.CLEAR_MODE_NEVER; pv.render_target_update_mode = SubViewport.UPDATE_DISABLED; add_child(pv)
		var clip := Control.new(); clip.clip_contents = true; pv.add_child(clip); pr = ColorRect.new(); pr.size = pv.size; pr.material = pm; clip.add_child(pr); pm.shader = load("res://shaders/place_sky.gdshader")
	painted = i; shown = -1; strip = 0; var s: Dictionary = systems[i]; pm.set_shader_parameter("kind", s.sky); pm.set_shader_parameter("seed", float(s.seed)); pm.set_shader_parameter("tint", s.tint); pm.set_shader_parameter("expo", {1: .75, 2: .34, 3: .36, 4: 1.1, 7: 1.1}.get(s.sky, 1.4)); pm.set_shader_parameter("ahead", s.at.normalized()); pm.set_shader_parameter("steps", 34 if Gfx.light() else 60); pm.set_shader_parameter("octaves", 4 if Gfx.light() else 6)
func _paint() -> void:
	if strip < 0: return
	if strip >= STRIPS + 2: strip = -1; pv.render_target_update_mode = SubViewport.UPDATE_DISABLED; if painted == sys: place_(sys)
	if strip < 0: return
	var w := float(pv.size.x) / STRIPS; var clip: Control = pr.get_parent(); clip.position = Vector2(floorf(strip % STRIPS * w), 0); clip.size = Vector2(ceilf(w) + 1, pv.size.y); pr.position = -clip.position; pv.render_target_update_mode = SubViewport.UPDATE_ONCE; strip += 1
func place_(i: int) -> void:                  ## hang the painted sky up, if it is dry
	var s: Dictionary = systems[i]; var on: bool = s.sky > 0 and painted == i and strip < 0; if s.sky > 0 and painted != i: paint(i)
	var turned: Basis = galaxy if s.cat < 5 else galaxy * Basis(Vector3(1, .3, .2).normalized(), s.seed * .1); var milk: float = 1. if s.cat < 5 else 0. if s.cat == 5 else .8; var pk: float = (.85 if s.sky in [1, 4] else 1.) if on else 0.
	var L := [sky]; for t in suns: if t.d.cls == "BH": L.append(t.mat)
	for m in L: m.set_shader_parameter("gal", turned); if on: m.set_shader_parameter("place", pv.get_texture())
	pk_want = pk; milk_want = milk; if s.cat >= 5 and shown != i: milk_ = 0.
	if on: shown = i
# ---- on the way to another star. Everything is where it would be: `cov` light years behind us, `rem` in front
var sl := ShaderMaterial.new(); var dm := [ShaderMaterial.new(), ShaderMaterial.new()]; var streaks: MeshInstance3D; var motes: Array = []; var line_job := -1; var line_arr: Array = []
var cov := 0.; var rem := 0.; var speed := 0.; var slip := Vector3.ZERO; var was_goal := -1; var guess: Array = []; var near_s := 1.; var pk_ := 0.; var pk_want := 0.; var milk_ := 1.; var milk_want := 1.
var rocks := Rocks.new(); var moved := Vector3.ZERO          # moved: metres since the last frame, for what stands close by
var cut_was := SEEN; var by: Array = []; var by_for := -1; var pass_ := {}                    # stars we come close to: [how far along, where, name]; pass_: the nearest of them now
const AU := 1.496e11; const SEEN := .061          # inside SEEN light years a star is a sun, outside a point
func _lines(m: ShaderMaterial) -> MeshInstance3D: m.shader = load("res://shaders/streaks.gdshader"); m.render_priority = -127; var q := MeshInstance3D.new(); q.material_override = m; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; q.extra_cull_margin = 16384; q.visible = false; add_child(q); return q
static func _spread(A: Array) -> Array:              ## four corners for every star, on another thread
	var V: PackedVector3Array = A[Mesh.ARRAY_VERTEX]; var C: PackedColorArray = A[Mesh.ARRAY_COLOR]; var M: PackedFloat32Array = A[Mesh.ARRAY_CUSTOM0]; var n := V.size(); var v := PackedVector3Array(); var c := PackedColorArray(); var m := PackedFloat32Array(); var t := PackedVector2Array(); var x := PackedInt32Array(); v.resize(n * 4); c.resize(n * 4); m.resize(n * 4); t.resize(n * 4); x.resize(n * 6); var K := [Vector2(0, 0), Vector2(0, 1), Vector2(1, 1), Vector2(1, 0)]; var T := [0, 1, 2, 0, 2, 3]
	for i in n:
		if Gfx.lean and M[i] > 3. and i % 2: continue          # half of the faint ones is plenty on a small screen
		for k in 4: v[i * 4 + k] = V[i]; c[i * 4 + k] = C[i]; m[i * 4 + k] = M[i]; t[i * 4 + k] = K[k]
		for k in 6: x[i * 6 + k] = i * 4 + T[k]
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_CUSTOM0] = m; a[Mesh.ARRAY_TEX_UV] = t; a[Mesh.ARRAY_INDEX] = x; return a
static func _grains() -> Array:
	var R := RandomNumberGenerator.new(); R.seed = 5; var v := PackedVector3Array(); var c := PackedColorArray(); var m := PackedFloat32Array()
	for i in 1500: v.append(Vector3(R.randf(), R.randf(), R.randf())); m.append(0.); var b := R.randf(); c.append(Color(.75, .85, 1.).lerp(Color(1., .86, .7), R.randf()) * (.25 + b * b))
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_CUSTOM0] = m; return _spread(a)
func _ready_lines() -> bool:
	if line_job < 0: return true
	if not WorkerThreadPool.is_task_completed(line_job): return false
	WorkerThreadPool.wait_for_task_completion(line_job); line_job = -1; var L := line_arr.map(func(a): var q := ArrayMesh.new(); q.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_R_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); q.custom_aabb = AABB(-Vector3.ONE * 1e5, Vector3.ONE * 2e5); return q)
	streaks.mesh = L[0]; for q in motes: q.mesh = L[1]
	line_arr = []; return true
func _exit_tree() -> void: if line_job >= 0: WorkerThreadPool.wait_for_task_completion(line_job)

static func half(d: float) -> float: var a := log(1. + d / .02); var b := log(1. + d / 3e-4); return a / (a + b)          ## when half the way is done: the last stretch, from far out down to the planets, takes the longest
static func along(p: float, d: float) -> Array:       ## [behind us, in front of us]: every second takes us the same factor nearer to the star
	var m := half(d); p = clampf(p, 0., 1.); if p < m: var c := d * _rise(p / m * .5, log(1. + d / .02) / log(10.)); return [c, d - c]
	var r := d * _rise((1. - p) / (1. - m) * .5, log(1. + d / 3e-4) / log(10.)); return [d - r, r]
static func _rise(x: float, k: float) -> float: return .5 * (pow(10., 2. * x * k) - 1.) / (pow(10., k) - 1.)
func _landing(i: int, dir: Vector3, lvl: int) -> Array:       ## about where the fold lets us go (the server adds some chance)
	var s: Dictionary = systems[i]; var S: Dictionary = s.stars[0]; var d := maxf(S.r * 40., AU * sqrt(S.lum) * 1.6); if s.get("arrive", 0.) > 0: d = s.arrive
	d *= 1. + .7 * [0., 0., .3, 1.5, 6., 20.][clampi(lvl, 0, 5)]; var b := Net.s(-dir); return [b.x * d, b.y * d, b.z * d]
func _passing(i: int, j: int) -> void:
	by_for = i * 100000 + j; by = []; var a: Vector3 = systems[i].at; var d: Vector3 = systems[j].at - a; var L := d.length(); d /= L
	for k in systems.size():
		if k == i or k == j: continue
		var q: Vector3 = systems[k].at - a; var s := q.dot(d); if s < .2 or s > L - .2: continue
		var miss := (q - d * s).length(); if miss < 4.: by.append([s, systems[k].at, systems[k].name, miss, systems[k].stars[0].col])
	by.sort_custom(func(x, y): return x[3] < y[3]); by = by.slice(0, 24)

func _sky(n: String, v: Variant) -> void:            ## any write, even of the same value, makes the engine build all the light of the sky anew: 27 ms of 45 on a small graphics chip
	if sky.get_shader_parameter(n) != v: sky.set_shader_parameter(n, v)
func update(dt: float, system: int, at: Array, jump := 0., goal := -1, gather := 0., level := 2, bound := -1) -> void:
	## `at`: our ship, metres from the main star; jump 0..1: on the way to `goal`; gather 0..1: the fold towards `bound` is being made
	var from: Dictionary = systems[system]; var here_: Vector3 = from.at; clock += dt; var dir := course; var v0 := cov; pass_ = {}
	if goal >= 0:
		var to: Vector3 = systems[goal].at - from.at; var L: float = to.length(); dir = to / L; var q := along(jump, L); if by_for != system * 100000 + goal: _passing(system, goal)
		if was_goal != goal: v0 = q[0]
		cov = q[0]; rem = q[1]; speed = lerpf(speed, maxf(0., cov - v0) / maxf(dt, 1e-3), 1 - exp(-dt * 12)); here_ = from.at + dir * cov; var late: bool = jump >= half(L); set_system(goal if late else system); var ds := Net.s(dir); var m: float = -rem * LY if late else cov * LY
		var base: Array = _landing(goal, dir, level) if late else at; o = [base[0] + ds.x * m, base[1] + ds.y * m, base[2] + ds.z * m]; if late: guess = o
	else:
		set_system(system)
		if was_goal == system and guess.size(): slip = off(guess, at)
		speed = 0.; guess = []; slip *= exp(-dt * 1.7); var sp := Net.s(slip); o = [at[0] + sp.x, at[1] + sp.y, at[2] + sp.z] if slip.length() > 1. else at; cov = 0.; rem = 0.
	was_goal = goal; var s: Dictionary = systems[sys]; var own_ := cov if sys == system else rem; var rel: Vector3 = dir * cov if sys == system else -dir * rem
	_paint(); if goal >= 0 and jump > .03: paint(goal)
	travel = lerpf(travel, 1. if goal >= 0 else 0., 1 - exp(-dt * 2.5)); near_s = lerpf(near_s, near_k, 1 - exp(-dt * 2.)); sm.set_shader_parameter("at_ly", here_); sm.set_shader_parameter("gain", (1. + .6 * travel) * near_s); cm.set_shader_parameter("at_ly", rel); cm.set_shader_parameter("gain", 1. - near_s)
	pk_ = lerpf(pk_, pk_want if goal < 0 or sys == goal else 0., 1 - exp(-dt * 1.3)); milk_ = lerpf(milk_, milk_want, 1 - exp(-dt * 1.3))
	if absf(pk_ - pk_want) < .004 and (goal < 0 or sys == goal): pk_ = pk_want
	if absf(milk_ - milk_want) < .004: milk_ = milk_want
	_sky("place_k", snappedf(pk_, .005)); _sky("milk", snappedf(milk_, .005))
	for m in suns.filter(func(t): return t.d.cls == "BH").map(func(t): return t.mat): m.set_shader_parameter("place_k", pk_); m.set_shader_parameter("milk", milk_)
	var want := 1. if goal >= 0 else pow(clampf(gather, 0., 1.), .6) * .9; fold = lerpf(fold, want, 1 - exp(-dt * (4. if want > fold else 1.9))); if fold < .002: fold = 0.
	tun.visible = fold > .004; if goal >= 0: bound = goal
	if bound >= 0: course = (systems[bound].at - from.at).normalized(); hard = level
	if tun.visible: rings += dt * (.25 * fold + travel * (2.2 + 1.2 * hard)); tm.set_shader_parameter("k", travel); tm.set_shader_parameter("fold", fold); tm.set_shader_parameter("flow", rings); tm.set_shader_parameter("level", lerpf(float(tm.get_shader_parameter("level")) if tm.get_shader_parameter("level") else float(hard), float(hard), 1 - exp(-dt * 3))); tm.set_shader_parameter("clock", clock); tm.set_shader_parameter("axis", course)
	var pull := fold * (.72 + .045 * hard) * (1. - .55 * travel)
	for m in [sm, cm, sl] + dm: m.set_shader_parameter("axis", course); m.set_shader_parameter("pull", pull)
	var cut_ := 4e-4 if goal >= 0 else SEEN; if cut_ != cut_was: cut_was = cut_; for m in [sm, cm, sl]: m.set_shader_parameter("cut", cut_)
	_stream(dt, here_, dir)
	var gone := own_ > SEEN; var best := 1e30; near = -1; var L := []
	for t in suns:
		t.dir = off(t.d.p, o); t.dist = gap(t.d.p, o); t.node.visible = not gone; t.mat.set_shader_parameter("at", t.dir / t.d.r); t.flux = t.d.lum / (t.dist / 1.496e11) ** 2; t.mat.set_shader_parameter("power", clampf(pow(t.flux, .17) * 1.1, .3, 3.)); t.mat.set_shader_parameter("clock", clock * (.02 if t.d.stop < 10. else 1.)); if t.d.cls == "PSR": t.mat.set_shader_parameter("turn", fposmod(clock / maxf(s.spin, .5), 1.) * TAU)
		L.append([t.dist, t.mat])
	suns.sort_custom(func(a, b): return a.flux > b.flux); var m0: Dictionary = suns[0]; sun_dir = m0.dir.normalized(); sun_col = Color.WHITE.lerp(m0.d.col, .55); var lm := clampf(pow(m0.flux, .16), .42, 1.7); sun_k = lm * clampf(pow(m0.flux * 40., .25), .28, 1.) if own_ > 0. else lm
	if gone: sun_k = .12; if pass_.size(): sun_dir = pass_.dir; sun_col = Color.WHITE.lerp(pass_.col, .5); sun_k = .12 + 1.1 * pass_.k
	for i in balls.size():
		var k: Dictionary = balls[i]; var b: Dictionary = k.d; var c := off(b.p, o); var d := c.length(); k.dist = d; k.dir = c; var seen: bool = not gone and (b.parent < 0 or d < b.a * 400. or b.r / d > 2e-4); k.node.visible = seen
		if (d - b.r) / b.r < best: best = (d - b.r) / b.r; near = i
		if not seen: continue
		k.mat.set_shader_parameter("at", c / b.r); var big: bool = b.r / d > .0008
		if big or not k.has("lit"): _light(k, s); k.lit = true
		if big: k.mat.set_shader_parameter("spin", turn(k).inverse())
		L.append([d, k.mat])
	L.sort_custom(func(a, b): return a[0] > b[0]); for i in L.size(): L[i][1].render_priority = clampi(-127 + i, -127, -1)
	rocks.update(dt, self, s, moved, gone); _dark(); _maps(); _reflect(dt); _harbour(dt, s, gone)

var berths: Array = []; var gap_: Array = []; var arms := {}; var skins := {}          # berths: [which, how far along the arm, made fast]; gap_: our berth and how near we are
var port: Node3D; var ring: Node3D; var blink: ShaderMaterial; var own := Vector3.ZERO
func _harbour(dt: float, s: Dictionary, gone: bool) -> void:    ## the one station that can be near
	var best := {}; var bd := 2.6e5
	if not gone: for n in s.sites: if n.kind == 0: var d := gap(n.p, o); if d < bd: bd = d; best = n
	if best.is_empty(): if port: port.visible = false
	if best.is_empty(): return
	if not port:
		port = load("res://models/harbour.glb").instantiate(); add_child(port); var M := {}
		for q in [["hull", Color(.44, .45, .47), .6, .5, .30, Color.BLACK], ["dark", Color(.15, .16, .175), .7, .5, .06, Color.BLACK], ["panel", Color(.09, .05, .05), .35, .3, 0., Color.BLACK], ["lamp", Color(.5, .45, .4), .5, 0., 0., Color(3.2, 2.5, 1.6)], ["red", Color(.3, .05, .05), .5, 0., 0., Color(9., .5, .3)]]:
			var m := ShaderMaterial.new(); m.shader = load("res://shaders/station.gdshader"); m.set_shader_parameter("base", q[1]); m.set_shader_parameter("rough", q[2]); m.set_shader_parameter("metal", q[3]); m.set_shader_parameter("windows", q[4]); m.set_shader_parameter("glow", Vector3(q[5].r, q[5].g, q[5].b)); m.set_shader_parameter("cells", 1. if q[0] == "panel" else 0.); M[q[0]] = m
		blink = M.red
		for c in port.find_children("*", "MeshInstance3D", true, false):
			if String(c.name).begins_with("ring"): ring = c
			for i in c.mesh.get_surface_count(): c.set_surface_override_material(i, M.get(c.mesh.surface_get_material(i).resource_name, M.hull))
		skins = M
		for b in 4: var y := Gantry.new(); port.add_child(y); y.bay(b, M)
	port.visible = true; port.position = off(best.p, o) - own; port.basis = Basis(Vector3(1, 0, 0), .35) * Basis(Vector3(0, 0, 1), .2)
	for q in berths:
		var b := int(q[0]); if not arms.has(b): var a := Gantry.new(); port.add_child(a); a.setup(b, skins); arms[b] = a
		arms[b].held = bool(q[2]); arms[b].update(dt, float(q[1]), float(gap_[1]) if gap_ and gap_[0] == b else 0. if q[2] else -1., float(q[3]) if q.size() > 3 else 1., float(q[4]) if q.size() > 4 else 0.)
	if ring: ring.basis = Basis(Vector3.UP, clock * .05)
	var on := pow(maxf(0, sin(clock * 2.6)), 12.) * 14.; blink.set_shader_parameter("glow", Vector3(on, on * .06, on * .03))

func _light(k: Dictionary, s: Dictionary) -> void:
	var L := suns.map(func(t): var v := off(t.d.p, k.d.p); return [t.d.lum / maxf(1e-9, (v.length() / 1.496e11) ** 2), v.normalized(), t.d.col]); L.sort_custom(func(a, b): return a[0] > b[0])
	for i in mini(2, L.size()): var e := clampf(pow(L[i][0], .16), .42, 1.7) * (1. if i == 0 else pow(clampf(L[i][0] / L[0][0], 0, 1), .5)) * 1.25; var c: Color = Color.WHITE.lerp(L[i][2], .55); k.mat.set_shader_parameter(["sun", "sun2"][i], L[i][1]); k.mat.set_shader_parameter(["light", "light2"][i], Vector3(c.r, c.g, c.b) * e)

func _dark() -> void:                      ## in the shadow of a planet, and the light it throws back
	shine = Color.BLACK; shine_dir = Vector3.DOWN
	var s: Dictionary = systems[sys]; if s.cat in [3, 4] and shown == sys: shine = s.tint * .62; shine_dir = s.at.normalized()
	if near < 0: return
	var k: Dictionary = balls[near]; var b: Dictionary = k.d; if s.cat in [3, 4] and b.r / k.dist < .2: return
	var c: Vector3 = k.dir; var d: float = k.dist; var along := c.dot(sun_dir)
	if along > 0: var miss: float = (c - sun_dir * along).length() / b.r; sun_k *= lerpf(.10, 1., smoothstep(.985, 1.02, miss))
	var size := clampf(b.r / d, 0, 1); shine_dir = c / d; var phase := .5 - .5 * (c / d).dot(sun_dir) if false else .5 + .5 * (-(c / d)).dot(sun_dir); var col: Color = k.air if b.atm > .5 or k.n in ["jupiter", "saturn"] else Color(.6, .55, .5); shine = Color(col.r, col.g, col.b) * (size * size * phase * phase * 2.2)

func _reflect(dt: float) -> void:          ## what mirrors on our hull; only redrawn when it has changed enough to be seen
	if near < 0:
		if ref_size != 0. or sun_dir.angle_to(ref_sun) > .06: ref_size = 0.; ref_sun = sun_dir; _sky("size", 0.); _sky("sun", sun_dir); _sky("sun_tint", Vector3(sun_col.r, sun_col.g, sun_col.b))
		return
	var k: Dictionary = balls[near]; var size: float = asin(clampf(k.d.r / k.dist, 0, 1)); if size < .02: size = 0.
	var dir: Vector3 = k.dir.normalized(); if absf(size - ref_size) < .05 and (size <= 0. or dir.angle_to(ref_dir) < .05) and sun_dir.angle_to(ref_sun) < .03: return
	ref_t -= dt; if ref_t > 0 and ref_size >= 0: return
	ref_t = .25; ref_size = size; ref_dir = dir; ref_sun = sun_dir; var a: Color = k.air; _sky("planet", dir); _sky("size", size); _sky("sun", sun_dir); _sky("tint", Vector3(.10, .10, .10) + Vector3(a.r, a.g, a.b) * .35); _sky("sun_tint", Vector3(sun_col.r, sun_col.g, sun_col.b))
var course := Vector3.RIGHT; var hard := 2; var rings := 0.; var ref_t := 0.; var tun: MeshInstance3D; var tm := ShaderMaterial.new()

var ahead := -1                            # where we are bound: its maps are fetched on the way
func _maps() -> void:                      ## sharp maps only for the world next to us or the one we are flying to, read on another thread
	for i in balls.size():
		var k: Dictionary = balls[i]; if not k.n: continue
		var want: bool = k.dist < k.d.r * 60. or i == ahead or (k.n == "moon" and k.dist < 6e8); var L: Array = SHARP[k.n].duplicate(); if k.n == "earth" and k.dist < k.d.r * 6.: L.append_array(["west", "east"])
		if want:
			for q in L:
				var id: String = k.n + "/" + q; if sharp.has(id): continue
				var path := "res://textures/planets/%s.jpg" % {"west": "earth_day_0", "east": "earth_day_1"}.get(q, FILE.get(id, k.n))
				if not loads.has(id): loads[id] = path; ResourceLoader.load_threaded_request(path)
				elif loads.size() and ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_LOADED:
					var t: Texture2D = ResourceLoader.load_threaded_get(path); sharp[id] = t; loads.erase(id); k.mat.set_shader_parameter(q, t); if q == "day": k.mat.set_shader_parameter("texels", float(t.get_width()))
					if q == "bumps": k.mat.set_shader_parameter("bump", 1.)
					return                                                          # one a frame
			if k.n == "earth" and sharp.has("earth/west") and sharp.has("earth/east"): k.fine = move_toward(k.get("fine", 0.), 1., .02); k.mat.set_shader_parameter("fine", k.fine)
		elif k.dist > k.d.r * 90. and i != ahead:
			for q in SHARP[k.n] + (["west", "east"] if k.n == "earth" else []):
				if not sharp.has(k.n + "/" + q): continue
				sharp.erase(k.n + "/" + q); k.mat.set_shader_parameter(q, _low(FILE.get(k.n + "/" + q, k.n)) if q in ["day", "night", "clouds", "water"] else null)
				if q == "day": k.mat.set_shader_parameter("texels", 1024.)
				if q == "bumps": k.mat.set_shader_parameter("bump", 0.)
				if q == "west": k.fine = 0.; k.mat.set_shader_parameter("fine", 0.)

func _stream(dt: float, here_: Vector3, dir: Vector3) -> void:       ## the stars as lines, the grains between them, and the star we are passing
	var on := travel > .02 and speed > 0. and _ready_lines(); streaks.visible = on and near_s > .02; for q in motes: q.visible = on
	if not on: return
	var back := dir * speed * .075; sl.set_shader_parameter("at_ly", here_); sl.set_shader_parameter("back", back); sl.set_shader_parameter("gain", travel * near_s)
	var k := log(maxf(speed, 1e-9) * 1.1) / log(3.); var n0 := floori(k); var tn: Color = Color(.62, .78, 1.).lerp(Color(.8, .55, 1.), clampf((hard - 2) / 2., 0, 1)).lerp(Color(1., .42, .42), clampf(hard - 4., 0, 1))
	for i in 2:
		var n := n0 if posmod(n0, 2) == i else n0 + 1; var box := pow(3., n); var q := dm[i] as ShaderMaterial; q.set_shader_parameter("box", box); q.set_shader_parameter("shift", Vector3(fposmod(dir.x * cov / box, 1.), fposmod(dir.y * cov / box, 1.), fposmod(dir.z * cov / box, 1.))); q.set_shader_parameter("back", back); q.set_shader_parameter("tint", Vector3(tn.r, tn.g, tn.b)); q.set_shader_parameter("gain", travel * (1. - absf(k - n)) * 1.7)
	var bk := 0.
	for b in by:
		if absf(cov - b[0]) > 12.: continue
		var d: Vector3 = b[1] - here_; var l := d.length(); var w := 1. / (1. + l * l / 1.2); if w > bk: bk = w; pass_ = {dir = d / l, k = w, name = b[2], ly = l, col = b[4], ahead = cov < b[0]}

static func arena() -> Array:              ## where the plain battle is fought: half way round the Earth, on the bright side
	load_all(); var E: Dictionary = systems[0].bodies[2]; var s := Vector3(-E.p[0], -E.p[1], -E.p[2]).normalized(); var side := s.cross(Vector3(0, 0, 1)).normalized(); var d: Vector3 = (s * .34 + side * .78 + Vector3(0, 0, .52)).normalized() * E.r * 2.45
	return [E.p[0] + d.x, E.p[1] + d.y, E.p[2] + d.z]
