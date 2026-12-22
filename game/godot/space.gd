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
		if f[0] == "S": systems.append({id = int(f[1]), name = f[2], ly = [float(f[3]), float(f[4]), float(f[5])], at = Net.g([float(f[3]), float(f[4]), float(f[5])]), danger = int(f[6]), cls = f[7], stars = [], bodies = [], sites = []}); continue
		var s: Dictionary = systems[-1]
		match f[0]:
			"T": s.stars.append({cls = f[1], mass = float(f[2]), r = float(f[3]), temp = float(f[4]), lum = float(f[5]), p = [float(f[6]), float(f[7]), float(f[8])], col = Color(float(f[9]), float(f[10]), float(f[11]))})
			"P": s.bodies.append({name = f[1], kind = int(f[2]), parent = int(f[3]), p = [float(f[4]), float(f[5]), float(f[6])], r = float(f[7]), mu = float(f[8]), temp = int(f[9]), src = int(f[10]), flag = int(f[11]), pole = Net.g([float(f[12]), float(f[13]), float(f[14])]).normalized(), rot = float(f[15]), tex = int(f[16]), ring = Vector2(float(f[17]), float(f[18])), seed = int(f[19]), stop = float(f[20]), atm = float(f[21]), a = float(f[22]), per = float(f[23]), note = f[24]})
			"N": s.sites.append({kind = int(f[1]), name = f[2], p = [float(f[3]), float(f[4]), float(f[5])], body = int(f[6])})

static func field() -> ArrayMesh:          ## 28,900 points; their brightness from here is worked out on the graphics card
	if star_mesh: return star_mesh
	var raw := FileAccess.get_file_as_bytes("res://data/stars.bin").to_float32_array(); var n := raw.size() / 7; var v := PackedVector3Array(); var c := PackedColorArray(); var m := PackedFloat32Array(); v.resize(n); c.resize(n); m.resize(n)
	for i in n: var k := i * 7; v[i] = Vector3(raw[k], raw[k + 2], -raw[k + 1]); m[i] = raw[k + 3]; c[i] = Color(raw[k + 4], raw[k + 5], raw[k + 6])
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_CUSTOM0] = m
	star_mesh = ArrayMesh.new(); star_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_POINTS, a, [], {}, Mesh.ARRAY_CUSTOM_R_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); star_mesh.custom_aabb = AABB(-Vector3.ONE * 1e5, Vector3.ONE * 2e5); return star_mesh

static func off(p: Array, q: Array) -> Vector3: return Vector3(p[0] - q[0], p[2] - q[2], -(p[1] - q[1]))      # p - q, 64-bit, in the axes of the game
static func gap(p: Array, q: Array) -> float: return sqrt((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2)
static func here(sys: int, kind: String, i: int) -> Array:
	var s: Dictionary = systems[sys]; var L: Array = s.bodies if kind == "p" else s.sites if kind == "n" else s.stars if kind == "t" else []
	return L[i].p if i >= 0 and i < L.size() else []

var main: Node3D; var sky: ShaderMaterial; var sm := ShaderMaterial.new(); var sys := -1; var balls: Array = []; var suns: Array = []; var o := [0., 0., 0.]; var near := -1; var sun_dir := Vector3.RIGHT; var sun_k := 1.; var sun_col := Color.WHITE; var shine := Color.BLACK; var shine_dir := Vector3.DOWN
var loads := {}; var sharp := {}; var ref_dir := Vector3.ZERO; var ref_size := -1.; var ref_sun := Vector3.ZERO; var clock := 0.; var travel := 0.

func _ready() -> void:
	load_all(); if not ball: ball = SphereMesh.new(); ball.radius = .5; ball.height = 1.; ball.radial_segments = 64; ball.rings = 32; ball.custom_aabb = AABB(-Vector3.ONE * 4e5, Vector3.ONE * 8e5)
	sky = ShaderMaterial.new(); sky.shader = load("res://shaders/sky.gdshader"); sky.set_shader_parameter("milky", load("res://textures/planets/milky_way.png"))
	var ob := deg_to_rad(23.439291111); var ecl := Basis(Vector3(1, 0, 0), Vector3(0, 0, 1), Vector3(0, -1, 0))        # game -> ecliptic: x, -z, y
	var equ := Basis(Vector3(1, 0, 0), Vector3(0, cos(ob), sin(ob)), Vector3(0, -sin(ob), cos(ob))); var gal := Basis(Vector3(-.0548755604, .4941094279, -.8676661490), Vector3(-.8734370902, -.4448296300, -.1980763734), Vector3(-.4838350155, .7469822445, .4559837762))
	sky.set_shader_parameter("gal", gal * equ * ecl); sm.shader = load("res://shaders/stars.gdshader"); sm.render_priority = -128
	var m := MeshInstance3D.new(); m.mesh = field(); m.material_override = sm; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.extra_cull_margin = 16384; add_child(m)
	tm.shader = load("res://shaders/tunnel.gdshader"); tm.render_priority = -1; tun = _node(tm); tun.visible = false

func _low(n: String) -> Texture2D: return load("res://textures/planets/low/%s.jpg" % n)
func set_system(i: int) -> void:
	if i == sys: return
	sys = i; for b in balls + suns: b.node.queue_free()
	balls.clear(); suns.clear(); sharp.clear(); loads.clear(); var s: Dictionary = systems[i]
	for t in s.stars: var m := ShaderMaterial.new(); m.shader = load("res://shaders/star_ball.gdshader"); m.set_shader_parameter("inv_r", 1. / t.r); m.set_shader_parameter("tint", t.col); suns.append({d = t, mat = m, node = _node(m)})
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

func update(dt: float, system: int, at: Array, jump := 0., goal := -1) -> void:
	## `at`: our ship, metres from the main star; jump 0..1: on the way to `goal`
	set_system(system); o = at; clock += dt; var s: Dictionary = systems[system]; var here_: Vector3 = s.at
	if goal >= 0: here_ = here_.lerp(systems[goal].at, jump)
	travel = lerpf(travel, 1. if goal >= 0 else 0., 1 - exp(-dt * 2.5)); sm.set_shader_parameter("at_ly", here_); sm.set_shader_parameter("gain", 1. + .6 * travel)
	tun.visible = travel > .01; if tun.visible: tm.set_shader_parameter("k", travel * (1. - smoothstep(.93, 1., jump) if goal >= 0 else 1.)); tm.set_shader_parameter("clock", clock)
	if goal >= 0: tm.set_shader_parameter("axis", (systems[goal].at - s.at).normalized())
	var gone := goal >= 0 and jump > .02; var best := 1e30; near = -1; var L := []
	for t in suns: t.dir = off(t.d.p, o); t.dist = gap(t.d.p, o); t.node.visible = not gone; t.mat.set_shader_parameter("at", t.dir / t.d.r); t.flux = t.d.lum / (t.dist / 1.496e11) ** 2; t.mat.set_shader_parameter("power", clampf(pow(t.flux, .22), .12, 3.)); t.mat.set_shader_parameter("clock", clock * .02); L.append([t.dist, t.mat])
	suns.sort_custom(func(a, b): return a.flux > b.flux); var m0: Dictionary = suns[0]; sun_dir = m0.dir.normalized(); sun_col = Color.WHITE.lerp(m0.d.col, .55); var lm := clampf(pow(m0.flux, .16), .42, 1.7); sun_k = lm; if gone: sun_k = .12
	for i in balls.size():
		var k: Dictionary = balls[i]; var b: Dictionary = k.d; var c := off(b.p, o); var d := c.length(); k.dist = d; k.dir = c; var seen: bool = not gone and (b.parent < 0 or d < b.a * 400. or b.r / d > 2e-4); k.node.visible = seen
		if (d - b.r) / b.r < best: best = (d - b.r) / b.r; near = i
		if not seen: continue
		k.mat.set_shader_parameter("at", c / b.r); var big: bool = b.r / d > .0008
		if big or not k.has("lit"): _light(k, s); k.lit = true
		if big: k.mat.set_shader_parameter("spin", turn(k).inverse())
		L.append([d, k.mat])
	L.sort_custom(func(a, b): return a[0] > b[0]); for i in L.size(): L[i][1].render_priority = clampi(-127 + i, -127, -1)
	_dark(); _maps(); _reflect(dt); _harbour(dt, s, gone)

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
	port.visible = true; port.position = off(best.p, o) - own; port.basis = Basis(Vector3(1, 0, 0), .35) * Basis(Vector3(0, 0, 1), .2)
	if ring: ring.basis = Basis(Vector3.UP, clock * .05)
	var on := pow(maxf(0, sin(clock * 2.6)), 12.) * 14.; blink.set_shader_parameter("glow", Vector3(on, on * .06, on * .03))

func _light(k: Dictionary, s: Dictionary) -> void:
	var L := suns.map(func(t): var v := off(t.d.p, k.d.p); return [t.d.lum / maxf(1e-9, (v.length() / 1.496e11) ** 2), v.normalized(), t.d.col]); L.sort_custom(func(a, b): return a[0] > b[0])
	for i in mini(2, L.size()): var e := clampf(pow(L[i][0], .16), .42, 1.7) * (1. if i == 0 else pow(clampf(L[i][0] / L[0][0], 0, 1), .5)) * 1.25; var c: Color = Color.WHITE.lerp(L[i][2], .55); k.mat.set_shader_parameter(["sun", "sun2"][i], L[i][1]); k.mat.set_shader_parameter(["light", "light2"][i], Vector3(c.r, c.g, c.b) * e)

func _dark() -> void:                      ## in the shadow of a planet, and the light it throws back
	shine = Color.BLACK; shine_dir = Vector3.DOWN
	if near < 0: return
	var k: Dictionary = balls[near]; var b: Dictionary = k.d; var c: Vector3 = k.dir; var d: float = k.dist; var along := c.dot(sun_dir)
	if along > 0: var miss: float = (c - sun_dir * along).length() / b.r; sun_k *= lerpf(.10, 1., smoothstep(.985, 1.02, miss))
	var size := clampf(b.r / d, 0, 1); shine_dir = c / d; var phase := .5 - .5 * (c / d).dot(sun_dir) if false else .5 + .5 * (-(c / d)).dot(sun_dir); var col: Color = k.air if b.atm > .5 or k.n in ["jupiter", "saturn"] else Color(.6, .55, .5); shine = Color(col.r, col.g, col.b) * (size * size * phase * phase * 2.2)

func _reflect(dt: float) -> void:          ## what mirrors on our hull; only redrawn when it has changed enough to be seen
	if near < 0: return
	var k: Dictionary = balls[near]; var size: float = asin(clampf(k.d.r / k.dist, 0, 1)); if size < .02: size = 0.
	var dir: Vector3 = k.dir.normalized(); if absf(size - ref_size) < .05 and (size <= 0. or dir.angle_to(ref_dir) < .05) and sun_dir.angle_to(ref_sun) < .03: return
	ref_t -= dt; if ref_t > 0 and ref_size >= 0: return
	ref_t = .25; ref_size = size; ref_dir = dir; ref_sun = sun_dir; var a: Color = k.air; sky.set_shader_parameter("planet", dir); sky.set_shader_parameter("size", size); sky.set_shader_parameter("sun", sun_dir); sky.set_shader_parameter("tint", Vector3(.10, .10, .10) + Vector3(a.r, a.g, a.b) * .35); sky.set_shader_parameter("sun_tint", Vector3(sun_col.r, sun_col.g, sun_col.b))
var ref_t := 0.; var tun: MeshInstance3D; var tm := ShaderMaterial.new()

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

static func arena() -> Array:              ## where the plain battle is fought: half way round the Earth, on the bright side
	load_all(); var E: Dictionary = systems[0].bodies[2]; var s := Vector3(-E.p[0], -E.p[1], -E.p[2]).normalized(); var side := s.cross(Vector3(0, 0, 1)).normalized(); var d: Vector3 = (s * .34 + side * .78 + Vector3(0, 0, .52)).normalized() * E.r * 2.45
	return [E.p[0] + d.x, E.p[1] + d.y, E.p[2] + d.z]
