class_name ShipView extends Node3D
## One ship: Blender hull with live damage, aiming turrets, plumes, and the big ship's exotic systems.
const BODY := ["Hull", "Titan", "Dagger", "Longbow", "Quiver", "Sparrow", "Mule", "Ox", "Aegis", "Heron", "Wasp", "Magpie", "Badger", "Boar", "Porcupine", "Swift", "Moth", "Rhino", "Jackal", "Greyhound", "Wolfhound", "Hermit", "Mammoth", "Crane", "Tortoise", "Mastiff", "Hyena", "Finch", "Vulture", "Cheetah"]; const LEN := [300., 8000., 182., 700., 1500., 110., 150., 280., 200., 240., 160., 130., 200., 170., 260., 90., 280., 320., 230., 310., 640., 520., 900., 700., 1100., 1680., 1500., 60., 940., 1550.]          # cruiser, the 8 km ship, destroyer, sniper, carrier, then the small ones (fleet.gd): how the mesh is called, how long it is in metres
static func kind_of(d: Dictionary) -> int: var k := int(d.get("k", 0)); return 0 if k in [2, 3] and absf(float(d.get("cell", 5.)) - 5.) < .1 else k          # an older server builds these two from the cruiser
static var parts := {}
static var tables := {}                 # shared per design: cell maps, exposed look-ups, machinery blocks
static var mats := {}
var kind := 0; var K := 1.          # which hull, and how big its fittings and explosions are next to the cruiser's
var D: Dictionary; var N: Array; var C := 5.0; var S := 1.0; var big := false; var cls := 0
var nx := 1; var ny := 1; var nz := 1
var tab: Dictionary; var alive := PackedByteArray(); var ver := -1
var mat: ShaderMaterial; var vol := ImageTexture3D.new(); var img: Array[Image] = []; var bytes: Array[PackedByteArray] = []
var hot := {}; var hot_t := 0.0; var hot_k := []; var hot_n := 0; var hot_dt := 0.; var dirty := PackedByteArray()         # texture cell -> heat (dead) or fresh growth (alive)
var turrets: Array = []; var plumes: Array = []; var puffs: Array = []; var small: Array = []; var pds := {}; var coils: Array = []
var lamp: OmniLight3D; var hull: Node3D; var skins: Array = []; var shell: MeshInstance3D; var muzzle: MeshInstance3D; var muzzle_light: OmniLight3D
var guts: Array[MultiMeshInstance3D] = []; var seen := {}; var blocks: Array[MultiMesh] = []; var mods: Array = []; var throttle := 0.0
var sound: ShaderMaterial; var known := {}               # sound: the hull material for slices without holes
const WHOLE := "res://shaders/ship_whole.gdshader"; const HURT := "res://shaders/ship_hurt.gdshader"
var marks: Array = []; var mark_t := 0.; var after := 0.; var parted := -1.; var cut: Array = []          # marks: glowing spots on the armour; after: the gun still hot; cut: the pieces of a broken ship
var pods: Array = []; var fld := 0.0; var coil := 0.0; var kick := 0.0

static func load_parts() -> void:
	if parts.size(): return
	for f in ["spine", "turret", "bits", "titan", "battery", "tiles"]:
		var s: Node = load("res://models/%s.glb" % f).instantiate()
		for m in s.find_children("*", "MeshInstance3D", true, false): parts[String(m.name).trim_suffix("_001").trim_suffix(".001")] = m.mesh
		s.free()
	for f in ResourceLoader.list_directory("res://models/lod"): parts[f.get_basename()] = load("res://models/lod/" + f)          # the same shapes with checked simpler versions; hulls in slices
	mats.turret = make_mat(9.0); mats.battery = make_mat(46.0); mats.block = make_mat(60.0)
	for k in ["plume", "holo", "warp", "coil"]: var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % k); mats[k] = m
	mats.holo_small = mats.holo.duplicate(); mats.holo_small.set_shader_parameter("pitch", 3.0)
	mats.steel = StandardMaterial3D.new(); mats.steel.albedo_color = Color(.05, .053, .057); mats.steel.metallic = .6; mats.steel.roughness = .45
	mats.hatch = StandardMaterial3D.new(); mats.hatch.albedo_color = Color(.13, .135, .14); mats.hatch.roughness = .55
	mats.lens = StandardMaterial3D.new(); mats.lens.albedo_color = Color(.02, .02, .03); mats.lens.roughness = .08; mats.lens.emission_enabled = true; mats.lens.emission = Color(.25, .05, .02)

static func make_mat(tile: float) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/ship.gdshader")
	m.set_shader_parameter("tex_a", load("res://textures/detail.png")); m.set_shader_parameter("tex_n", load("res://textures/panel.png")); m.set_shader_parameter("tile", tile)
	return m

static func holo(c: int, tint: Color) -> MeshInstance3D:      ## translucent hull: own phantoms, predicted positions
	var m := MeshInstance3D.new(); m.mesh = parts[BODY[c] + ("_far" if Gfx.lean or c > 1 else "")]; m.material_override = mats.holo if c == 1 else mats.holo_small
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.set_instance_shader_parameter("tint", tint); return m

static func v3(a) -> Vector3: return Vector3(a[0], a[1], a[2])

func cell_pos(i: int) -> Vector3:          # local, Godot axes
	return Vector3(i / (nz * ny) + .5 - nx * .5, i % nz + .5 - nz * .5, -((i / nz) % ny + .5 - ny * .5)) * C

func setup(design: Dictionary) -> void:
	load_parts(); D = design; N = D.n; nx = int(N[0]); ny = int(N[1]); nz = int(N[2]); C = D.get("cell", 5.0); S = C / 5.0; big = C > 40.; cls = 1 if big else int(D.get("k", D.get("c", 0))); kind = kind_of(D); K = [1., 9., .6, 2., 3.6, .42, .52, .8, .65, .65, .52, .46, .65, .55, .75, .36, .8, .95, .7, .85, 1.7, 1.4, 2.2, 1.8, 2.6, 3.8, 3.5, .28, 2.2, 3.4][kind]
	prepare(D); prepared(D, true)
	tab = tables[D.name]; alive = tab.base.duplicate()
	for z in nz:
		var b := PackedByteArray(); b.resize(nx * ny * 2)
		for i in nx * ny: b[i * 2] = 255
		bytes.append(b); img.append(Image.create_from_data(nx, ny, false, Image.FORMAT_RG8, b))
	for g in D.get("gone", []): for j in tab.near.get(int(g), []): bytes[j % nz][((j / nz) % ny * nx + j / (nz * ny)) * 2] = 0
	if D.has("gone"): for z in nz: img[z].set_data(nx, ny, false, Image.FORMAT_RG8, bytes[z])
	dirty.resize(nz); vol.create(Image.FORMAT_RG8, nx, ny, nz, false, img)
	mat = make_mat([26., 230., 20., 60., 96., 13., 16., 26., 20., 20., 16., 14., 20., 18., 22., 11., 24., 28., 21., 28., 52., 46., 70., 60., 84., 104., 96., 8., 62., 98.][kind]); mat.shader = load(HURT); mat.set_shader_parameter("dmg", vol); mat.set_shader_parameter("grid", Vector3(nx, ny, nz)); mat.set_shader_parameter("cell", C)
	sound = mat.duplicate(); sound.shader = load(WHOLE); hull = Node3D.new(); add_child(hull)
	var hn: String = BODY[kind] + "_%d"; var hk := 0
	while parts.has(hn % hk): var hs := MeshInstance3D.new(); hs.mesh = parts[hn % hk]; hull.add_child(hs); _skin(hs, hn % hk); hk += 1
	for k in 8 if big else 3:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = parts["Tile%d" % k] if big else parts["Guts%d" % k]
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = mats.block if big else mats.turret; add_child(mi); guts.append(mi); if Gfx.lean: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if big: _titan(); if D.get("opt", []).size() == 8: _big_kit(D.opt)
	var rad := []; var cox := []; var boosted: bool = not big and D.get("opt", []).size() == 4 and int(D.opt[2]) == 1
	for i in D.mods.size():
		var d: Dictionary = D.mods[i]; var c := Net.g(d.c)
		match d.type:
			"turret":
				if big: _battery(i, d)
				else: _turret(i, d)
			"pd": _pd(i, d)
			"magazine": if String(d.name).begins_with("TORP") and kind == 0: _pod(d, [[-31, 0, 8], [-31, 4.2, 8], [-28, 6.4, 5], [-27, 7.4, 0], [-21, 7.4, 2], [-17, 7.4, 0], [11, 7.4, 4], [12.4, 7.4, 2], [18, 7.4, 17], [19, 7., 2], [25, 5.4, 2], [29, 3., 8], [31, 0, 8]])
			"capacitor": if d.name in ["CAP_L", "CAP_R"] and kind == 0: _pod(d, [[-46, 0, 8], [-46, 5.2, 1], [-43, 7.2, 1], [-34, 7.2, 24], [-31, 7.2, 0], [-19, 7.2, 24], [-16, 7.2, 0], [-4, 7.2, 24], [-1, 7.2, 2], [11, 7.2, 24], [14, 7.2, 0], [26, 7.2, 24], [29, 7.2, 1], [38, 5.2, 5], [46, 3.4, 8], [46, 0, 8]])
			"launcher": _launcher(d)
			"radiator": if big and not c.x in rad: rad.append(c.x)
			"coil": if not c.x in cox: cox.append(c.x)
			"engine":
				if kind > 1: _nozzle(i, d)
				elif not big: _plume(i, Vector3(-141 if not boosted else -149, c.y, c.z), 6.2 if not boosted else 7.6, 15. if not boosted else 20., 8)
			"rcs":
				var p := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = .8 * S; cy.bottom_radius = 5. * S; cy.height = 1.; cy.cap_top = false; cy.cap_bottom = false; cy.radial_segments = 12
				p.mesh = cy; p.material_override = mats.plume; p.set_meta("m", i); p.set_meta("at", c); p.visible = false; p.set_instance_shader_parameter("tint", Vector3(.75, .85, 1.)); p.set_instance_shader_parameter("gain", .55); add_child(p); puffs.append(p)
		mods.append([1.0, 1])
	if big:
		_plume(-1, Vector3(-3560, 0, 0), 330., 620., 16)
		for q in [mat, sound]: q.set_shader_parameter("radx", _v4(rad)); q.set_shader_parameter("coilx", _v4(cox)); q.set_shader_parameter("ringx", -2060. if D.mods.any(func(d): return d.type == "ring") else 1e9)
		for i in cox.size():
			var m := MeshInstance3D.new(); var t := TorusMesh.new(); t.inner_radius = 800; t.outer_radius = 850; t.rings = 96; t.ring_segments = 10; m.mesh = t; m.material_override = mats.coil; m.rotation.z = PI / 2; m.position.x = cox[i]
			m.set_instance_shader_parameter("dir", 1. if i % 2 else -1.); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.visible = false; add_child(m); coils.append(m)
		shell = MeshInstance3D.new(); var sp := SphereMesh.new(); sp.radius = 1; sp.height = 2; sp.radial_segments = 96; sp.rings = 48; shell.mesh = sp; shell.material_override = mats.warp; shell.scale = Vector3(5400, 3000, 3000); shell.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; shell.visible = false; add_child(shell)
	elif D.has("opt") and cls == 0: _kit(D.opt)
	for g in D.get("gone", []): _pierce(int(g))
	_seen(); var bow: float = D.get("bow", 160.) if not big else 3500.
	lamp = OmniLight3D.new(); lamp.position = Vector3(-LEN[kind] * .5 - (300. if big else 15. * S), 0, 0); lamp.omni_range = 190 * S; lamp.light_color = Color(.5, .7, 1); lamp.light_energy = 0; add_child(lamp)
	muzzle = FX.glow(Color(.5, .75, 1, 0)); muzzle.position = Vector3(bow - 10, 0, 0); muzzle.scale = Vector3.ONE * 40 * S; add_child(muzzle)
	_fitout(); muzzle_light = OmniLight3D.new(); muzzle_light.position = Vector3(bow - 4, 0, 0); muzzle_light.omni_range = 160 * S; muzzle_light.light_color = Color(.6, .8, 1); muzzle_light.light_energy = 0; add_child(muzzle_light)

# ---- running lights, a turning aerial and the number on the side: tied to the hull, gone with it
var lights: Array = []; var aerial: Node3D; var fitout: Node3D; static var count := 0
func edge(fx_: float, d: Vector3) -> Vector3:                  ## where the hull ends that way, at this share of the length from the stern
	var x := clampi(int(fx_ * nx), 0, nx - 1); var best := Vector3.ZERO; var far := -1.
	for k in range(maxi(0, x - 1), mini(nx, x + 2)): for i in range(k * ny * nz, (k + 1) * ny * nz):
		if tab.cells[i] == 97: continue
		var p := cell_pos(i); var off := absf(p.y if absf(d.z) > .5 else p.z); var v := p.dot(d) - off * .6; if v > far: far = v; best = p
	return best + d * C * .8
func _fitout() -> void:
	fitout = Node3D.new(); add_child(fitout); count += 1
	for q in [[.46, Vector3.BACK, Color(.15, 1., .35), 0], [.46, Vector3.FORWARD, Color(1., .10, .06), 0], [.30, Vector3.UP, Color(1., 1., 1.), 1], [.30, Vector3.DOWN, Color(1., 1., 1.), 1], [.92, Vector3.UP, Color(1., .75, .45), 2], [.10, Vector3.UP, Color(1., .10, .06), 2]]:
		var g := FX.glow(Color(q[2], 0.)); g.position = edge(q[0], q[1]) + q[1] * C * .25; g.scale = Vector3.ONE * (11. * minf(S, 1.6) if not big else 150.); fitout.add_child(g); lights.append([g, q[2], q[3], g.scale.x])
	aerial = Node3D.new(); fitout.add_child(aerial); aerial.position = edge(.74, Vector3.UP); var z := (S if kind < 5 else S * .55) if not big else 9.
	for b in [[Vector3(.8, 5, .8), Vector3(0, 2.5, 0)], [Vector3(1.2, 3., 13.), Vector3(.4, 5.6, 0)], [Vector3(2.6, .5, .5), Vector3(1.6, 5.6, 0)]]: var m := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = b[0] * z; m.mesh = bm; m.position = b[1] * z; m.material_override = mats.hatch; aerial.add_child(m)
	if not big and D.has("lock"): fitout.add_child(_door(Net.g(D.lock), float(D.get("lockr", 1.))))
	if kind > 1: return
	var p := edge(.62 if not big else .74, Vector3.BACK); if big: p.y = 330.
	for q in [mat, sound]: q.set_shader_parameter("tex_mark", load("res://textures/marks/n%d.png" % (count % 12))); q.set_shader_parameter("mark", Vector3(p.x, p.y, 27. if not big else 560.))
func _door(at: Vector3, w: float) -> MeshInstance3D:            ## her own lock, where the collar of a harbour takes hold: a short trunk out of the hull, a rim, two leaves with a window
	var st := [SurfaceTool.new(), SurfaceTool.new(), SurfaceTool.new()]; for s in st: s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var lie := Basis(Vector3.RIGHT, PI / 2); var deep := C * 2.6
	var put := func(k: int, m: Mesh, b: Basis, p: Vector3): st[k].append_from(m, 0, Transform3D(b, p * Vector3(w, w, 1.)))
	put.call(0, Gantry._tube(9.4 * w, deep), lie, Vector3(0, 0, deep * .5 + .25)); put.call(1, Gantry._ring(7.4 * w, 9.6 * w), lie, Vector3(0, 0, .5)); put.call(1, Gantry._tube(7.6 * w, .5), lie, Vector3(0, 0, .2))
	for s in [-1, 1]: put.call(0, Gantry._box(5.4 * w, 9. * w, .5), Basis(), Vector3(s * 2.9, 0, 0)); put.call(2, Gantry._box(1.1 * w, 2.4 * w, .3), Basis(), Vector3(s * 1.5, 1.6, -.2))
	for k in 8: var a := k * TAU / 8 + .39; put.call(0, Gantry._box(1.6 * w, 1.6 * w, 1.), Basis(Vector3.BACK, a), Vector3(cos(a) * 9.6, sin(a) * 9.6, .5))
	var me: ArrayMesh; for s in st: me = s.commit(me)
	var glow := StandardMaterial3D.new(); glow.albedo_color = Color(.1, .1, .08); glow.emission_enabled = true; glow.emission = Color(1., .82, .5); glow.emission_energy_multiplier = 1.6
	var paint := StandardMaterial3D.new(); paint.albedo_color = Color(.33, .34, .35); paint.metallic = .4; paint.roughness = .5
	var i := MeshInstance3D.new(); i.mesh = me; i.position = at; i.set_surface_override_material(0, paint); i.set_surface_override_material(1, mats.steel); i.set_surface_override_material(2, glow); return i
const PAINT := {2: Vector3(.5, .012, .012), 3: Vector3(.10, .05, .34), 4: Vector3(.02, .22, .10), 5: Vector3(.42, .17, .01), 6: Vector3(.30, .26, .03), 7: Vector3(.22, .07, .02), 8: Vector3(.01, .17, .24), 9: Vector3(.28, .02, .14), 10: Vector3(.55, .05, .0)}
func hostile() -> void: if PAINT.has(cls): _look("livery", PAINT[cls])          ## the enemy flies all but the cruiser in its own colours
func _lamps(alive_: bool, dark: bool, away: float) -> void:
	fitout.visible = alive_ and parted < 0. and away < 60000. * S; if not fitout.visible: return
	var t := Net.now() + float(get_instance_id() % 97) * .1; aerial.rotation.y = fposmod(t * (1.3 if not big else .5), TAU)
	for l in lights:
		var k: float = 1. if l[2] == 0 else (1. if fposmod(t, 1.6) < .06 or absf(fposmod(t, 1.6) - .2) < .03 else 0.) * 2.6 if l[2] == 1 else .25 + .75 * pow(.5 + .5 * sin(t * 2.2), 4.); if dark: k *= .0 if l[2] != 1 else 1.
		l[0].set_instance_shader_parameter("tint", Color(l[1], k * 2.2)); l[0].scale = Vector3.ONE * maxf(l[3], away * .0022)

func _skin(m: MeshInstance3D, piece := "") -> Dictionary:
	## a piece of hull: drawn with the cheaper material until something near it breaks. piece: name of the mesh, if it can be split finer
	var b := m.mesh.get_aabb(); var lo := _cell(b.position) - Vector3i.ONE * 3; var hi := _cell(b.end) + Vector3i.ONE * 3          # the ragged edge of a hole reaches almost three cells
	var s := {m = m, lo = lo, hi = hi, ok = true, sub = [], piece = piece}; m.material_override = sound; skins.append(s); return s

func _cell(p: Vector3) -> Vector3i: return Vector3i(floori(p.x / C + nx * .5), floori(p.y / C + nz * .5), floori(p.z / C + ny * .5))          # Godot axes, z not flipped

func _pierce(i: int) -> void:
	## cell i broke or grew back: the hull pieces within reach of its ragged edge now need the material that cuts holes
	var p := _cell(cell_pos(i)); var lo := p; var hi := p
	for j in tab.near.get(i, []): var q := _cell(cell_pos(j)); lo = lo.min(q); hi = hi.max(q)          # the skin that goes with it
	for s in skins.duplicate(): if s.ok and lo.x <= s.hi.x and hi.x >= s.lo.x and lo.y <= s.hi.y and hi.y >= s.lo.y and lo.z <= s.hi.z and hi.z >= s.lo.z: _tear(s, lo, hi)

func _tear(s: Dictionary, lo: Vector3i, hi: Vector3i) -> void:
	s.ok = false
	if s.piece == "" or not parts.has(s.piece + "s0"): s.m.material_override = mat; return
	s.m.visible = false
	for k in 8:
		if not parts.has(s.piece + "s%d" % k): continue
		var m := MeshInstance3D.new(); m.mesh = parts[s.piece + "s%d" % k]; hull.add_child(m); s.sub.append(m); var q := _skin(m)
		for x in known: m.set_instance_shader_parameter(x, known[x])
		if lo.x <= q.hi.x and hi.x >= q.lo.x and lo.y <= q.hi.y and hi.y >= q.lo.y and lo.z <= q.hi.z and hi.z >= q.lo.z: _tear(q, lo, hi)

func _mended() -> void:
	for s in skins.duplicate():
		s.ok = true; s.m.visible = true; s.m.material_override = sound
		for m in s.sub: m.queue_free(); skins = skins.filter(func(q): return q.m != m)
		s.sub = []

func _look(k: String, v) -> void:                               # tell the hull and its fittings, only when it changed
	if known.get(k) == v: return
	known[k] = v; for s in skins: s.m.set_instance_shader_parameter(k, v)

func _v4(a: Array) -> Vector4:
	var v := Vector4(1e9, 1e9, 1e9, 1e9)
	for i in mini(4, a.size()): v[i] = a[i]
	return v

static var jobs := {}
static func prepare(d: Dictionary) -> void:       ## the look-ups of a class take a while: made on another thread as soon as the class is known
	if tables.has(d.name) or jobs.has(d.name): return
	var out := []; jobs[d.name] = [WorkerThreadPool.add_task(func(): out.append(_tables(d))), out]
static func prepared(d: Dictionary, now := false) -> bool:
	if not jobs.has(d.name): return tables.has(d.name)
	var j: Array = jobs[d.name]; if not now and not WorkerThreadPool.is_task_completed(j[0]): return false
	WorkerThreadPool.wait_for_task_completion(j[0]); tables[d.name] = j[1][0]; jobs.erase(d.name); return true
static func _tables(d: Dictionary) -> Dictionary:
	## the hull skin overhangs the cells a little: every empty cell follows its closest solid one
	var X := int(d.n[0]); var Y := int(d.n[1]); var Z := int(d.n[2]); var n := X * Y * Z; var cells: PackedByteArray = d.cells.to_ascii_buffer()
	var base := PackedByteArray(); base.resize(n); var own := PackedInt32Array(); own.resize(n); own.fill(-1); var q := PackedInt32Array()
	for i in n: if cells[i] != 97: own[i] = i; q.append(i); base[i] = 1
	for g in d.get("gone", []): var i := int(g); if own[i] < 0: own[i] = i; q.append(i)          # taken off in the yard: the skin over it goes too
	var h := 0; var YZ := Y * Z
	while h < q.size():
		var i := q[h]; h += 1; var o := own[i]; var z := i % Z; var y := (i / Z) % Y; var x := i / YZ
		if x > 0 and own[i - YZ] < 0: own[i - YZ] = o; q.append(i - YZ)
		if x < X - 1 and own[i + YZ] < 0: own[i + YZ] = o; q.append(i + YZ)
		if y > 0 and own[i - Z] < 0: own[i - Z] = o; q.append(i - Z)
		if y < Y - 1 and own[i + Z] < 0: own[i + Z] = o; q.append(i + Z)
		if z > 0 and own[i - 1] < 0: own[i - 1] = o; q.append(i - 1)
		if z < Z - 1 and own[i + 1] < 0: own[i + 1] = o; q.append(i + 1)
	for g in d.get("gone", []):                                    # and the ragged skin round it
		for a in [-1, 0, 1]: for b in [-1, 0, 1]: for c in [-1, 0, 1]:
			var j: int = int(g) + a * YZ + b * Z + c; if j >= 0 and j < n and cells[j] == 97: own[j] = int(g)
	var f := {}
	for i in n:
		if own[i] < 0: continue
		if not f.has(own[i]): f[own[i]] = PackedInt32Array()
		f[own[i]].append(i)
	var m := {}
	for i in n: var o := int(d.owner[i]); if o >= 0: if not m.has(o): m[o] = PackedInt32Array()
	for i in n: var o := int(d.owner[i]); if o >= 0: m[o].append(i)
	return {cells = cells, base = base, own = own, near = f, mods = m}

const SL := 10
func _titan() -> void:
	## 2733 blocks of superstructure, each tied to the cell it stands on
	if not tab.has("blocks"):
		var a := FileAccess.get_file_as_bytes("res://models/titan_tiles.bin").to_float32_array(); var buf := []; var at := {}
		for k in 8 * SL: buf.append(PackedFloat32Array())
		for r in a.size() / 13:
			var o := r * 13; var k := int(a[o]) + 8 * clampi(int(a[o + 10] / 802. + SL * .5), 0, SL - 1); var y := Vector3(a[o + 4], a[o + 5], a[o + 6]).normalized(); var p := Vector3(a[o + 10], a[o + 11], a[o + 12]) - y * 25
			var x := clampi(int(p.x / C + nx * .5), 0, nx - 1); var yy := clampi(int(-p.z / C + ny * .5), 0, ny - 1); var z := clampi(int(p.y / C + nz * .5), 0, nz - 1); var c: int = tab.own[(x * ny + yy) * nz + z]
			if not at.has(c): at[c] = []
			at[c].append([k, buf[k].size() / 12])
			for i in 3: buf[k].append_array([a[o + 1 + i], a[o + 4 + i], a[o + 7 + i], a[o + 10 + i]])
		tab.blocks = buf; tab.block_at = at
	for k in 8 * SL:                                             # by kind and by slice of the ship, so the unseen ones are skipped
		var mm := MultiMesh.new(); blocks.append(mm); if tab.blocks[k].is_empty(): continue
		mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = parts["Tile%d" % (k % 8)]; mm.instance_count = tab.blocks[k].size() / 12; mm.buffer = tab.blocks[k]
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = mats.block; add_child(mi)
	for g in D.get("gone", []): for b in tab.block_at.get(int(g), []): _block(b, false)

func _plume(i: int, at: Vector3, r0: float, r1: float, rings: int) -> void:
	var p := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = r0; cy.bottom_radius = r1; cy.height = 1.; cy.cap_top = false; cy.cap_bottom = false; cy.radial_segments = 32; cy.rings = rings
	p.mesh = cy; p.material_override = mats.plume; p.set_meta("m", i); p.set_meta("at", at); add_child(p); plumes.append(p)

const JETS := {"ENG_L": [-91.5, 9.4, 14., .8], "ENG_R": [-91.5, 9.4, 14., .8], "ENG_U": [-81.5, 3.2, 5., .35], "ENG_D": [-81.5, 3.2, 5., .35], "ENG_M": [-349., 25., 44., 2.2], "ENG_A": [-315., 8.6, 14., .9], "ENG_B": [-315., 8.6, 14., .9], "ENG_C": [-315., 8.6, 14., .9], "ENG_D3": [-315., 8.6, 14., .9],
	"ENG_LU": [-704., 29., 48., 2.6], "ENG_LM": [-704., 33., 54., 2.9], "ENG_LD": [-704., 29., 48., 2.6], "ENG_RU": [-704., 29., 48., 2.6], "ENG_RM": [-704., 33., 54., 2.9], "ENG_RD": [-704., 29., 48., 2.6]}
const JETS2 := {5: {"ENG_L": [-48., 5.2, 8., .5], "ENG_R": [-48., 5.2, 8., .5], "ENG_M": [-54., 3.1, 5., .3]}, 6: {"": [-70., 7.9, 12., .7]}, 7: {"ENG_L": [-162., 12.5, 19., 1.1], "ENG_R": [-162., 12.5, 19., 1.1], "": [-152., 5., 8., .5]}, 8: {"": [-95., 6.6, 10., .7]}, 9: {"": [-124., 9.2, 14., .9]}, 10: {"": [-76.5, 5.2, 8., 1.]},
	11: {"ENG_R": [-60., 5.8, 9., .6], "": [-57., 3.5, 6., .4]}, 12: {"ENG_L": [-101., 7.6, 12., .8], "ENG_R": [-101., 7.6, 12., .8], "": [-95., 3.7, 6., .5]}, 13: {"": [-79., 7.4, 12., 1.1]}, 14: {"ENG_L": [-138., 10., 15., .9], "ENG_R": [-138., 10., 15., .9], "": [-128., 4.2, 7., .5]},
	15: {"": [-39., 2., 5., .35]}, 16: {"": [-125., 6.5, 10., .7]}, 17: {"": [-158., 8.5, 13., .9]}, 18: {"ENG_M": [-116., 9.7, 15., .9], "": [-101., 5.3, 8., .5]},
	19: {"": [-153., 7.4, 12., .8]}, 20: {"ENG_L": [-306., 14.5, 24., 1.5], "ENG_R": [-306., 14.5, 24., 1.5], "": [-288., 12., 20., 1.3]}, 21: {"ENG_U": [-238., 8.4, 14., 1.], "ENG_D": [-238., 8.4, 14., 1.], "": [-254., 18.5, 30., 1.7]}, 22: {"": [-440., 26., 42., 2.6]}, 23: {"ENG_M": [-326., 16.8, 28., 1.6], "": [-312., 6.8, 12., .9]}, 24: {"": [-496., 33., 54., 3.2]}, 25: {"ENG_L": [-842., 43., 70., 4.], "ENG_R": [-842., 43., 70., 4.], "": [-804., 28., 46., 3.]}, 26: {"ENG_M": [-706., 48., 78., 4.2], "ENG_L": [-672., 31., 52., 3.], "ENG_U": [-662., 21., 36., 2.2], "ENG_D": [-676., 28., 46., 2.8]}, 27: {"": [-30.3, 2.3, 3.8, .3]}, 28: {"ENG_M": [-451., 29.5, 48., 2.9], "ENG_D": [-426., 14., 23., 1.5], "": [-437., 24.6, 40., 2.4]}, 29: {"ENG_M": [-674., 33., 54., 3.1], "": [-749., 39., 65., 3.6]}}          # by hull; "": all others
func _nozzle(i: int, d: Dictionary) -> void:                   ## where the bell of this engine ends, how wide it is, how wide and long its flame
	var j: Array = JETS2[kind].get(String(d.name), JETS2[kind].get("", [])) if kind > 4 else JETS[String(d.name) + ("3" if kind == 3 and d.name == "ENG_D" else "")]; var c := Net.g(d.c); _plume(i, Vector3(j[0], c.y, c.z), j[1], j[2], 8); plumes[-1].set_meta("len", j[3])

func _root(d: Dictionary, lift: float) -> Node3D:
	var n := Net.g(d.n); var side := Net.g(v3(d.n).cross(Vector3(1, 0, 0)).normalized()); var r := Node3D.new(); r.transform = Transform3D(Basis(n.cross(-side), n, -side).orthonormalized(), Net.g(d.c) + n * lift); add_child(r); return r

func _gun(i: int, d: Dictionary, lift: float, py: Vector3, set_: Array, m: ShaderMaterial) -> Dictionary:
	var root := _root(d, lift); var yaw := Node3D.new(); root.add_child(yaw); var pitch := Node3D.new(); pitch.position = py; yaw.add_child(pitch)
	var t := {m = i, root = root, yaw = yaw, pitch = pitch, guns = [], rec = [0.0, 0.0], next = 0, meshes = [], dead = false}
	for x in set_:
		var mi := MeshInstance3D.new(); mi.mesh = parts[x[0]]; mi.material_override = m; mi.position.z = x[2]; [root, yaw, pitch][x[1]].add_child(mi); t.meshes.append(mi)
		if x[1] == 2: t.guns.append(mi)
	return t

func _turret(i: int, d: Dictionary) -> void:
	var k: float = [1., 1., .55, 1.45, 3., .55, .55, .68, .72, .55, .55, .5, .8, .6, .7, .3, .7, .95, .7, .75, 1.6, 1.2, 1.5, 1.2, 2., 2.4, 2.2, .24, 1.6, 2.2][kind]; var t := _gun(i, d, 1.15 * k if kind == 0 else 0., Vector3(1, 2.9, 0), [["Base", 0, 0.], ["House", 1, 0.], ["Gun", 2, -2.85], ["Gun", 2, 2.85]], mats.turret); t.yaw.position.y = 2.2; t.root.basis = t.root.basis.scaled_local(Vector3.ONE * k); turrets.append(t)

func _battery(i: int, d: Dictionary) -> void:
	turrets.append(_gun(i, d, 0., Vector3(0, D.pivot, 0), [["BBase", 0, 0.], ["BHouse", 1, 0.], ["BGun", 2, 0.]], mats.battery))

func _pd(i: int, d: Dictionary) -> void:
	if big:
		var t := _gun(i, d, 0., Vector3(1, 2.9, 0), [["Base", 0, 0.], ["House", 1, 0.], ["Gun", 2, -2.85], ["Gun", 2, 2.85]], mats.turret); t.yaw.position.y = 2.2; t.tip = 27.; pds[i] = t
		for m in t.meshes: m.visibility_range_end = 7000.
	else:
		var root := _root(d, 2.2 if kind == 0 else .4); root.basis = root.basis.scaled_local(Vector3.ONE * [1., 1., .6, 1.7, 2.8, .45, .55, .8, .7, .55, .5, .5, .7, .6, .75, .32, .75, .95, .7, .8, 1.6, 1.3, 2., 1.4, 2.2, 3.2, 3., .26, 1.9, 2.9][kind]); var yaw := Node3D.new(); root.add_child(yaw); var pitch := Node3D.new(); pitch.position.y = 1.7; yaw.add_child(pitch); var b := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = 1.5; c.bottom_radius = 2.; c.height = 1.8; b.mesh = c; b.material_override = mats.steel; root.add_child(b)
		var s := MeshInstance3D.new(); var sp := SphereMesh.new(); sp.radius = 1.4; sp.height = 2.8; s.mesh = sp; s.material_override = mats.hatch; pitch.add_child(s); var l := MeshInstance3D.new(); var lc := CylinderMesh.new(); lc.top_radius = .7; lc.bottom_radius = .8; lc.height = 1.2; l.mesh = lc; l.material_override = mats.lens; l.rotation.z = -PI / 2; l.position.x = 1.3; pitch.add_child(l)
		pds[i] = {m = i, root = root, yaw = yaw, pitch = pitch, meshes = [], dead = false, tip = 2.}

func _pod(d: Dictionary, prof: Array) -> void:
	## torpedo canister or capacitor drum: a turned body on two saddles, damaged cell by cell like the hull. prof: x, radius, paint from there on
	if absf(d.c[1]) < 20: return
	var key := "pod" + String(d.name); if tab.has(key): _fitting(tab[key]); return
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var c := Net.g(d.c); var rnd := fposmod(c.y * .013 + c.z * .029, 1.)
	for i in prof.size() - 1:
		var a: Array = prof[i]; var b: Array = prof[i + 1]; var t := Vector2(b[0] - a[0], b[1] - a[1]).normalized(); if t == Vector2.ZERO: continue
		for k in 28:
			var u := k * TAU / 28; var w := (k + 1) * TAU / 28; var V := []
			for q in [[a, u], [b, u], [b, w], [a, u], [b, w], [a, w]]: V.append([Vector3(q[0][0], q[0][1] * cos(q[1]), q[0][1] * sin(q[1])) + c, Vector3(-t.y, t.x * cos(q[1]), t.x * sin(q[1]))])
			for q in V: st.set_color(Color(1, 0, fposmod(rnd + i * .37, 1.), (a[2] + .5) / 32.)); st.set_normal(q[1]); st.add_vertex(q[0])
	var into := Vector3(0, -c.y, -c.z).normalized(); var side := into.cross(Vector3.RIGHT)
	for x in [-.55, .45]:
		var o := c + Vector3(x * absf(prof[-1][0]), 0, 0) + into * 7.; var B := Basis(Vector3(2.2, 0, 0), into * 6., side * 3.4)
		for f in [[1, 2, 0], [2, 0, 1], [0, 1, 2]]:
			for sg in [-1., 1.]:
				var n: Vector3 = B[f[0]] * sg; var p: Vector3 = B[f[1]] * sg; var r: Vector3 = B[f[2]]
				for q in [[-1, -1], [1, 1], [1, -1], [-1, -1], [-1, 1], [1, 1]]: st.set_color(Color(.8, 0, rnd, 5.5 / 32.)); st.set_normal(n.normalized()); st.add_vertex(o + n + p * q[0] + r * q[1])
	tab[key] = st.commit(); _fitting(tab[key])

# refit parts: drawn where their cells are, with the hull's own damage shader, so they break like the hull
static func _p(x: float, y: float, z: float) -> Vector3: return Vector3(x + .5 - 30, z + .5 - 14.5, -(y + .5 - 14.5)) * 5.          # cell coordinates -> metres, Godot axes

func _fitting(me: Mesh) -> void: var m := MeshInstance3D.new(); m.mesh = me; add_child(m); pods.append(m); _skin(m)

func _face(st: SurfaceTool, V: Array, n: Vector3, id: int, wear: float, rnd: float) -> void:
	st.set_color(Color(.85, wear, rnd, (id + .5) / 32.)); var flip: bool = (V[1] - V[0]).cross(V[2] - V[0]).dot(n) > 0
	for k in range(1, V.size() - 1): for j in ([0, k + 1, k] if flip else [0, k, k + 1]): st.set_normal(n); st.add_vertex(V[j])

func _slab(st: SurfaceTool, o: Vector3, B: Basis, id: int, inset := .8, side := 1) -> void:
	## a block with half extents B.x, B.y, B.z whose +B.y face is bevelled
	var u := B.x; var v := B.z; var h := B.y; var i := u.normalized() * inset; var j := v.normalized() * inset; var hh := h.normalized() * inset; var rnd := fposmod(o.x * .137 + o.y * .071 + o.z * .031, 1.)
	var lo := [o - u - v - h, o + u - v - h, o + u + v - h, o - u + v - h]; var mi := [o - u - v + h - hh, o + u - v + h - hh, o + u + v + h - hh, o - u + v + h - hh]; var hi := [o - u + i - v + j + h, o + u - i - v + j + h, o + u - i + v - j + h, o - u + i + v - j + h]
	_face(st, hi, h.normalized(), id, .2, rnd); _face(st, lo, -h.normalized(), side, 0, rnd); var N := [-v, u, v, -u]
	for k in 4: var l := (k + 1) % 4; var n: Vector3 = N[k].normalized(); _face(st, [lo[k], lo[l], mi[l], mi[k]], n, side, .1, rnd); _face(st, [mi[k], mi[l], hi[l], hi[k]], (n + h.normalized()).normalized(), id, 1., rnd)

func _turn(st: SurfaceTool, at: Vector3, axis: Vector3, prof: Array, seg := 24) -> void:
	## a turned body. prof: distance along the axis, radius, paint from there on
	var ax := axis.normalized(); var a1 := (Vector3.UP if absf(ax.y) < .9 else Vector3.RIGHT).cross(ax).normalized(); var a2 := ax.cross(a1); var rnd := fposmod(at.x * .011 + at.y * .023, 1.)
	for i in prof.size() - 1:
		var a: Array = prof[i]; var b: Array = prof[i + 1]; var t := Vector2(b[0] - a[0], b[1] - a[1]).normalized(); if t == Vector2.ZERO: continue
		for k in seg:
			var r0 := a1.rotated(ax, k * TAU / seg); var r1 := a1.rotated(ax, (k + 1) * TAU / seg); var V := [at + ax * a[0] + r0 * a[1], at + ax * b[0] + r0 * b[1], at + ax * b[0] + r1 * b[1], at + ax * a[0] + r1 * a[1]]; var m := (r0 + r1).normalized(); var n := m * t.x - ax * t.y
			if a[1] < .01: V = [V[0], V[1], V[2]]
			_face(st, V, n, a[2], .3 if absf(t.x) < .3 else .05, fposmod(rnd + i * .37, 1.))

func _kit(o: Array) -> void:
	if tab.has("kit"): _fitting(tab.kit); _kit_field(); return
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var X := Vector3.RIGHT
	if int(o[0]) in [1, 2]: _turn(st, _p(56, 14, 14), X, [[-6, 11.5, 0], [8, 11.5, 2], [10, 10.6, 0], [17, 6., 1], [18.5, 0, 1]], 8)            # no gun: the bow is plated over
	if int(o[0]) == 2:
		for s in [-1., 1.]: var n := Vector3(0, 0, s); for x in [-9., 9.]: _slab(st, _p(27, 14, 14) + n * 17.5 + X * x, Basis(X * 2.6, n * 6.5, Vector3.UP * 11.), 2, 2.)          # cheeks of the extra turrets
	if int(o[1]) == 1:
		for u in [Vector3.UP, Vector3.DOWN, Vector3.FORWARD, Vector3.BACK]:
			var w := X.cross(u)
			for sg in [-1., 1.]:
				for q in [[20, 23, 0], [24, 27, 2], [28, 32, 0], [41, 44, 0], [45, 48, 2]]: _slab(st, _p((q[0] + q[1]) * .5, 14, 14) + u * 20.6 + w * sg * 14.4, Basis(X * ((q[1] - q[0] + 1) * 2.5 - .5), u * 2.6, w * 7.), q[2], 1.3)
	if int(o[1]) == 3:
		var c := _p(19, 14, 14)
		for u in [Vector3.UP, Vector3.DOWN, Vector3.FORWARD, Vector3.BACK]:
			var w := X.cross(u); _slab(st, c + u * 25, Basis(X * 2.6, u * 2.2, w * 20.), 1, .7)
			for k in 7: _slab(st, c + u * 25.4 + w * (k - 3) * 5.6, Basis(X * 3.3, u * 2.7, w * 1.2), 6, .4, 6)
			_slab(st, c + (u + w) * 23.2, Basis(X * 3., (u + w).normalized() * 3., (w - u).normalized() * 5.), 2, .8)
		_slab(st, c + Vector3.DOWN * 16., Basis(X * 1.6, Vector3.DOWN * 8., Vector3.BACK * 2.4), 1)
	if int(o[2]) == 1:
		for d in D.mods: if d.type == "engine": var c := Net.g(d.c); _turn(st, Vector3(-150, c.y, c.z), X, [[0, 6.6, 8], [0, 9.4, 5], [1.5, 9.6, 22], [6, 9.9, 5], [7.5, 9.9, 22], [13, 9.2, 5], [14.5, 9.2, 22], [21, 8., 2], [23, 8., 1], [27, 6.4, 1]], 20)
	if int(o[2]) == 2:
		for y in [-1., 1.]: for z in [-1., 1.]:
			var u := Vector3(0, y, z).normalized(); var w := X.cross(u)
			for k in 12: for c in 8: var pid: int = 14 + (k * 5 + c * 3 + int(y + z)) % 7 % 2; _slab(st, _p(14, 14, 14) + u * (71.2 + k * 1.65) + X * (c - 3.5) * 4.1, Basis(X * 1.85, w * .9, u * .68), pid, .15, pid)
			for e in [-1., 1.]: _slab(st, _p(14, 14, 14) + u * 80. + X * e * 17., Basis(X * .9, w * 1.6, u * 11.), 1, .3)
			_slab(st, _p(14, 14, 14) + u * 91.5, Basis(X * 18, u * .9, w * 1.6), 2, .3)
	if int(o[2]) == 3:
		var c := _p(18.5, 14, 17); _turn(st, c, X, [[-6.5, 0, 6], [-6.5, 4.5, 5], [-4.6, 7.6, 1], [-1.6, 7.6, 10], [-1.0, 7.3, 10], [1.0, 7.3, 1], [1.6, 7.6, 1], [4.6, 7.6, 5], [6.5, 4.5, 6], [6.5, 0, 6]], 20)
		for x in [-3.2, 3.2]: _slab(st, c + X * x + Vector3.DOWN * 5., Basis(X * 1., Vector3.UP * 5., Vector3.BACK * 8.2), 2)
	for sg in [-1., 1.]:                                    # electronics sit on both sides of the tank bay
		var u := Vector3(0, sg, 0); var c := _p(33.5, 14, 14) + u * 20.
		match int(o[3]):
			1:
				_turn(st, c, u, [[-4, 4., 1], [1, 3., 6], [3, 1.4, 6], [4.5, 1.4, 27], [5.2, 7.4, 6], [5.8, 7.4, 1], [4.9, 1.2, 9], [8.5, .5, 9], [8.6, 0, 9]], 20)
				for k in [-1., 1.]: _slab(st, c + Vector3.BACK * k * 6. + u * -1., Basis(X * 4., u * 2., Vector3.BACK * 1.4), 0)
			2: _turn(st, _p(33, 14, 14) + u * 20., u, [[-4, 3.6, 1], [.5, 3.6, 2], [1.5, 3.1, 12], [6., 2.2, 16], [6.6, 2.2, 1], [8.4, 0, 1]], 6)
			3: if sg > 0: _turn(st, c, u, [[-4, 5.4, 1], [0, 5.4, 10], [.5, 5.4, 6], [1.2, 5., 12], [3.4, 4.2, 12], [5., 2.6, 12], [5.8, 0, 12]], 24)
	st.index(); var me := st.commit()
	if me and me.get_surface_count(): tab.kit = me; _fitting(me)
	_kit_field()

func _kit_field() -> void:
	if D.has.field: shell = MeshInstance3D.new(); var sp := SphereMesh.new(); sp.radius = 1; sp.height = 2; sp.radial_segments = 64; sp.rings = 32; shell.mesh = sp; shell.material_override = mats.warp; shell.scale = Vector3(230, 130, 130); shell.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; shell.visible = false; add_child(shell)

static func _pb(x: float, y: float, z: float) -> Vector3: return Vector3(x + .5 - 51, z + .5 - 14.5, -(y + .5 - 14.5)) * 80.          # the same for the 8 km ship

func _big_kit(o: Array) -> void:
	if tab.has("kit"): _fitting(tab.kit); return
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var X := Vector3.RIGHT; var has := func(g: int, k: int) -> bool: return int(o[g * 2]) == k or int(o[g * 2 + 1]) == k
	for b in D.get("bare", []):                                   # a turret ring with a blanking plate on it
		var c := Net.g(b[0]); var u := Net.g(b[1]); var w := X.cross(u).normalized(); _turn(st, c, u, [[-30, 118, 19], [14, 118, 18], [22, 108, 2], [24, 96, 19], [30, 88, 18], [34, 0, 18]], 28)
		for k in [-1., 1.]: _slab(st, c + u * 36 + w * k * 40, Basis(X * 62, u * 7., w * 8.), 20, 3., 20)
	if not has.call(0, 0): _turn(st, Vector3(3380, 0, 0), X, [[0, 250, 19], [500, 235, 18], [620, 205, 2], [660, 190, 19], [740, 120, 18], [770, 0, 18]], 12)
	if has.call(0, 3):
		for d in D.mods:
			if not String(d.name).begins_with("TORP"): continue
			var c := Net.g(d.c); var into := Vector3(0, 0, -signf(c.z)); var up := X.cross(into)
			_turn(st, c, X, [[-560, 0, 8], [-560, 52, 8], [-520, 74, 5], [-470, 88, 18], [-300, 88, 2], [-270, 88, 18], [60, 88, 19], [90, 88, 18], [330, 88, 2], [390, 84, 2], [470, 60, 18], [540, 24, 8], [560, 0, 8]], 28)
			for x in [-430., -60., 300.]: _turn(st, c + X * x, X, [[-16, 88, 19], [-16, 97, 19], [16, 97, 19], [16, 88, 19]], 28); _slab(st, c + X * x + into * 120., Basis(X * 22, into * 70., up * 34.), 19, 4., 19)
	if has.call(1, 1):                                            # jacket round the reactors, plate by plate
		for u in [Vector3.UP, Vector3.DOWN, Vector3.FORWARD, Vector3.BACK]:
			var w := X.cross(u)
			for i in 4: for k in 4: _slab(st, _pb(28 + i * 2.75, 14, 14) + u * 575 + w * (k - 1.5) * 262, Basis(X * 104, u * 34, w * 124), 2 if (i + k) % 4 == 0 else 18, 14., 19)
	if has.call(2, 2):
		var c := _pb(19.5, 14, 26); _turn(st, c, X, [[-190, 0, 19], [-190, 70, 19], [-150, 128, 18], [-62, 128, 24], [-48, 122, 24], [48, 122, 18], [62, 128, 2], [90, 128, 18], [150, 128, 19], [190, 70, 19], [190, 0, 19]], 32)
		for x in [-105., 105.]: _slab(st, c + X * x + Vector3.DOWN * 110., Basis(X * 22, Vector3.UP * 90., Vector3.BACK * 120.), 2, 6., 19)
	if has.call(2, 3):
		var xs := {}
		for d in D.mods: if d.type == "radiator" and not String(d.name).begins_with("RAD_3"): xs[d.c[0]] = 1
		for x in xs: for k in 48:
			var a := (k + .5) * TAU / 48; if absf(wrapf(a + PI / 4, 0, PI / 2) - PI / 4) < .26: continue
			var u := Vector3(0, cos(a), sin(a)); var w := X.cross(u)
			for r in 4: _slab(st, Vector3(x, 0, 0) + u * (800. + r * 76.), Basis(X * 34, w * (46. + r * 4.), u * 34.), 14 if (k * 5 + r * 3) % 7 % 2 else 15, 5., 14)
			_slab(st, Vector3(x, 0, 0) + u * 1074., Basis(X * 40, u * 9, w * 66.), 2, 3., 19)
	if has.call(3, 3):
		for s in [-1., 1.]:
			var u := Vector3(0, 0, s); var c := _pb(88.5, 14, 17) + u * 600.; _slab(st, c - u * 70, Basis(X * 150, u * 40, Vector3.UP * 100), 18, 10., 19); _turn(st, c - u * 40, u, [[0, 92, 19], [30, 92, 21], [40, 100, 2], [52, 100, 21], [60, 82, 4], [92, 66, 4], [116, 36, 4], [126, 0, 4]], 32)
			for q in [[-120., 60.], [120., 60.], [-120., -60.], [120., -60.]]: _turn(st, c + X * q[0] + Vector3.UP * q[1] - u * 40, u, [[0, 16, 19], [30, 12, 21], [190, 5, 21], [230, 0, 11]], 10)
	st.index(); var me := st.commit()
	if me and me.get_surface_count(): tab.kit = me; _fitting(me)

func _launcher(d: Dictionary) -> void:
	var root := _root(d, 0. if big else C * .5 + .3); if kind > 1: root.scale = Vector3.ONE * (.45 if kind == 5 else .8)
	var lk := "launcher%d" % int(big); if mats.has(lk): var q := MeshInstance3D.new(); q.mesh = mats[lk]; q.set_surface_override_material(0, mats.steel); q.set_surface_override_material(1, mats.hatch); root.add_child(q); return
	var w := 190. if big else 13.; var nn := 6 if big else 3; var st := SurfaceTool.new(); var a := BoxMesh.new(); var th := .5 if big else .11; a.size = Vector3(w, w * th, w * .7); st.append_from(a, 0, Transform3D(Basis(), Vector3(0, w * (.085 - th * .5), 0)))
	var m := st.commit(); st = SurfaceTool.new(); var b := BoxMesh.new(); b.size = Vector3(w / nn * .78, w * .02, w * .7 / 4 * .78)
	for i in nn: for j in 4: st.append_from(b, 0, Transform3D(Basis(), Vector3((i + .5) * w / nn - w * .5, w * .09, (j - 1.5) * w * .7 / 4)))
	st.commit(m); mats[lk] = m; var mi := MeshInstance3D.new(); mi.mesh = m; mi.set_surface_override_material(0, mats.steel); mi.set_surface_override_material(1, mats.hatch); root.add_child(mi)

# ------------------------------------------------------------------ damage
func sync(k: Dictionary) -> Array:
	## k = {ver, live, flips}: brings this view up to date; returns the cells that just died
	if k.ver == ver or (k.live.size() and k.live.size() != alive.size()): return []      # the second: cells of the hull we have just changed to
	var ch := PackedInt32Array(); var first := ver < 0
	if first or k.full > ver:
		var L: PackedByteArray = k.live
		if L != alive: for i in L.size(): if L[i] != alive[i]: ch.append(i)
	else: for f in k.flips: if f[0] > ver: ch.append_array(f[1])
	ver = k.ver; var died := []; var healed := 0; var heal := []; var on := {}
	for i in ch: on[i] = true
	for i in on:
		var a: int = k.live[i]
		if a == alive[i]: continue
		alive[i] = a
		if a: healed += 1; heal.append(i); _pierce(i)
		else: died.append(i); _pierce(i)
		for j in tab.near.get(i, []):
			var z: int = j % nz; var o: int = ((j / nz) % ny * nx + j / (nz * ny)) * 2; bytes[z][o] = 255 if a else 0; dirty[z] = 1
			if first: continue
			hot[j] = 1.0; bytes[z][o + 1] = 255
		if big and tab.block_at.has(i): for b in tab.block_at[i]: _block(b, a == 1)
	if healed > 1500 and died.is_empty(): hot.clear(); hot_k = []; dirty.fill(1); for b in bytes: for i in range(1, b.size(), 2): b[i] = 0          # respawned
	if healed > 1500 and died.is_empty() and not tab.base.is_empty() and alive == tab.base: _mended()
	if died.size() or healed: _send(); _guts(died + heal); _seen()
	return [] if first else died

func _block(b: Array, up: bool) -> void:
	var s: PackedFloat32Array = tab.blocks[b[0]]; var o: int = b[1] * 12
	blocks[b[0]].set_instance_transform(b[1], Transform3D(Basis(Vector3(s[o], s[o + 4], s[o + 8]), Vector3(s[o + 1], s[o + 5], s[o + 9]), Vector3(s[o + 2], s[o + 6], s[o + 10])) if up else Basis.from_scale(Vector3.ONE * .001), Vector3(s[o + 3], s[o + 7], s[o + 11])))

var scars: Array = []; static var ink := {}
static func _ink(k: String) -> Array:
	if not ink.has(k): var f := "res://textures/decals/" + k; ink[k] = [load(f + ".png"), load(f + "_n.png")] if ResourceLoader.exists(f + ".png") else []
	return ink[k]
func scar(kind_: String, p: Vector3, n: Vector3, w: float, along := Vector3.ZERO) -> void:          ## what stays when the glow is gone: a pit, soot round a hole, a groove. Until the yard has been at her
	var t := _ink(kind_ + str(randi() % 4)); if t.is_empty() or n.length() < .1: return
	if scars.size() >= (8 if Gfx.lite else 14 if Gfx.lean else 48): var o: Decal = scars.pop_front(); o.queue_free()
	var d := Decal.new(); n = n.normalized(); var x := along - n * along.dot(n); if x.length() < .05: x = n.cross(Vector3(.31, .8, .52)).rotated(n, randf() * TAU)
	x = x.normalized(); d.transform = Transform3D(Basis(x, n, x.cross(n)), p); d.size = Vector3(w, maxf(C * 2.6, w * .5), w); d.texture_albedo = t[0]; d.texture_normal = t[1]; d.albedo_mix = .94; d.normal_fade = .25; d.upper_fade = .35; d.lower_fade = .35
	d.distance_fade_enabled = true; d.distance_fade_begin = w * 260.; d.distance_fade_length = w * 80.; d.cull_mask = 1; add_child(d); scars.append(d)
func near_hull(p: Vector3) -> Vector3:          ## the cell of the hull nearest to a point outside, on its side towards it
	var best := Vector3.ZERO; var d := 1e18; for i in alive.size(): if alive[i]: var q := cell_pos(i); var e := q.distance_squared_to(p); if e < d: d = e; best = q
	return best + (p - best).normalized() * C * .6
func sound_() -> bool: return alive == tab.base          ## nothing broken
func scrub() -> void: for d in scars: d.queue_free(); scars = []
func mark(p: Vector3, k: float) -> void:           ## where a shell struck: hot at first, a scar afterwards
	var r := clampf(5.5 * k, 4., 13. * S); for q in marks: if q[0].distance_to(p) < r * .5: q[1] = 1.; q[2] = minf(q[2] * 1.12, 16. * S); return
	if marks.size() >= (3 if Gfx.lite else 6): marks.pop_front()
	marks.append([p, 1., r])

func _marks(dt: float) -> void:
	if marks.is_empty() or (mark_t > 9. and not marks.any(func(q): return q[1] > .99)): return
	mark_t = 0. if marks.any(func(q): return q[1] > .99) else mark_t + dt; var h := PackedVector4Array(); var w := PackedFloat32Array()
	for q in marks: q[1] *= exp(-dt / 2.6); h.append(Vector4(q[0].x, q[0].y, q[0].z, q[1])); w.append(q[2])
	h.resize(6); w.resize(6); for i in range(marks.size(), 6): w[i] = 1.
	for m in [mat, sound]: m.set_shader_parameter("hits", h); m.set_shader_parameter("hitr", w); m.set_shader_parameter("hitn", marks.size())

func part(x: float) -> void:                       ## the back is broken: the pieces drift away from each other
	if parted >= 0.: return
	parted = 0.; var L := nx * C; var e := [-1e9, clampf(x, -L * .25, L * .2), clampf(x, -L * .25, L * .2) + L * randf_range(.2, .3), 1e9]
	for i in [1, 2]: for a in 3: marks.append([Vector3(e[i], 0, 0) + Vector3(0, cos(a * 2.1 + i), sin(a * 2.1 + i)) * 14. * S * (2.5 if big else 1.), 1.8, 22. * S])
	marks = marks.slice(-6); for i in 3: var lo: float = maxf(e[i], -L * .5); var hi: float = minf(e[i + 1], L * .5); cut.append([e[i], e[i + 1], Vector3((lo + hi) * .5, 0, 0), Vector3([-.05, 0., .06][i] * L, randf_range(-.02, .02) * L, randf_range(-.02, .02) * L), Vector3(randf() - .5, randf() - .5, randf() - .5).normalized() * randf_range(.10, .28)])

func _apart(dt: float) -> void:
	if parted < 0.: return
	parted += dt; var k := 1. - exp(-parted / 11.); var G := []
	_look("wreck", clampf(parted * .2, 0., .55)); for c in cut: var B := Basis(c[4].normalized(), c[4].length() * k * 2.2); G.append(Transform3D(B, c[2] + c[3] * k * 3. - B * c[2]))
	for m in skins.map(func(s): return s.m) + turrets.map(func(t): return t.root) + pds.values().map(func(t): return t.root):
		if not m.has_meta("at0"): m.set_meta("at0", m.transform); m.set_meta("mid", (m.transform * m.mesh.get_aabb().get_center()).x if m is MeshInstance3D and m.mesh else m.position.x)
		for i in 3: if m.get_meta("mid") >= cut[i][0] and m.get_meta("mid") < cut[i][1]: m.transform = G[i] * m.get_meta("at0")

func whole() -> void:                              ## a new ship under the same number
	if parted >= 0.: for m in skins.map(func(s): return s.m) + turrets.map(func(t): return t.root) + pds.values().map(func(t): return t.root): if m.has_meta("at0"): m.transform = m.get_meta("at0")
	if parted >= 0.: _look("wreck", 0.)
	scrub(); parted = -1.; cut = []; marks = []; for m in [mat, sound]: m.set_shader_parameter("hitn", 0)

func _send() -> void:
	for z in nz: if dirty[z]: img[z].set_data(nx, ny, false, Image.FORMAT_RG8, bytes[z]); dirty[z] = 0
	vol.update(img)

func _guts(ch: Array) -> void:
	## show machinery behind every hole; only cells next to a change can appear or vanish
	var cells: PackedByteArray = tab.cells; var O := [1, -1, nz, -nz, nz * ny, -nz * ny]; var todo := {}
	for i in ch: todo[i] = true; for o in O: if i + o >= 0 and i + o < alive.size(): todo[i + o] = true
	for j in todo:
		seen.erase(j)
		if not alive[j] or (not big and cells[j] in [105, 106, 110, 103]): continue        # tanks, radiators, turrets and engines have their own shapes
		for o in O:
			var i: int = j + o
			if i >= 0 and i < alive.size() and cells[i] != 97 and not alive[i]: seen[j] = o; break
	var at := []; for k in guts.size(): at.append([])
	for j in seen: at[j % guts.size()].append(j)
	for k in guts.size():
		var mm := guts[k].multimesh; mm.instance_count = at[k].size()
		for i in at[k].size():
			var j: int = at[k][i]; var p := cell_pos(j); var h := hash(j)
			if big:
				var u := (cell_pos(j + seen[j]) - p).normalized(); if absf(u.x) + absf(u.y) + absf(u.z) > 1.5: u = Vector3.UP
				var x := Vector3.RIGHT if absf(u.x) < .5 else Vector3.UP; x = x.rotated(u, h % 4 * PI / 2); mm.set_instance_transform(i, Transform3D(Basis(x, u, x.cross(u)).scaled(Vector3.ONE * .78), p + u * 8)); continue
			var r := Vector2(p.y, p.z); r = r.limit_length(maxf(0, r.length() - 1.6 * S)); mm.set_instance_transform(i, Transform3D(Basis(Vector3.RIGHT, h % 4 * PI / 2).scaled(Vector3.ONE * .93 * S), Vector3(p.x, r.x, r.y)))

func _small(u: String) -> void:                      ## the small nozzles as they are open just now, each where it sits, blowing the other way
	if small.is_empty():
		for z in D.get("noz", []):
			if int(z[6]): continue
			var p := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = .6 * S; cy.bottom_radius = 3.6 * S; cy.height = 1.; cy.cap_top = false; cy.cap_bottom = false; cy.radial_segments = 12; p.mesh = cy; p.material_override = mats.plume; p.visible = false
			p.set_instance_shader_parameter("tint", Vector3(.75, .85, 1.)); p.set_instance_shader_parameter("gain", 1.5); p.set_meta("p", Net.g([z[0], z[1], z[2]])); p.set_meta("d", Net.g([z[3], z[4], z[5]])); p.set_meta("i", D.noz.find(z)); add_child(p); small.append(p)
	for p in small:
		var i: int = p.get_meta("i"); var k := (u.unicode_at(i) - 48) / 40. if i < u.length() else 0.; p.visible = k > .02; if not p.visible: continue
		var F: Vector3 = p.get_meta("d"); var x := F.cross(Vector3.UP if absf(F.y) < .9 else Vector3.RIGHT).normalized(); var L := S * (15. + 30. * k) * randf_range(.85, 1.1); p.transform = Transform3D(Basis(x, F, x.cross(F)) * Basis.from_scale(Vector3(1, L, 1)), p.get_meta("p") - F * L * .5); p.set_instance_shader_parameter("power", .35 + .65 * k)

# ------------------------------------------------------------------ every frame
var far_ := false; var det: Array[Node] = []; var owed := 0.
func _far(on: bool) -> void:                 ## so far off that a turret is less than a point on the screen: everything small leaves the tree, for the engine moves every part of every ship in every frame, seen or not
	if on == far_: return
	far_ = on
	if on:
		for t in turrets + pds.values(): det.append(t.root)
		det.append_array(guts); det.append_array(puffs); det.append_array(small); det.append(fitout); det = det.filter(func(n): return is_instance_valid(n) and n.get_parent() == self)
		for n in det: remove_child(n)
	else:
		for n in det: if is_instance_valid(n) and not n.is_queued_for_deletion(): add_child(n)
		det.clear()
func _notification(w: int) -> void:
	if w == NOTIFICATION_PREDELETE: for n in det: if is_instance_valid(n): n.free()
func update(dt: float, st: Dictionary, away := 0.) -> void:
	## away: distance to the camera, if known
	throttle = st.get("thr", 0.0); var firing := st.get("spool", 0.0) as float; var full: float = D.get("spool", 3.0); var ch := 0. if firing <= 0 or not D.get("has", {}).get("spinal", 1) else clampf(1. - firing / full, 0, 1) + .1
	_lamps(st.get("alive", 1) != 0, st.get("dark", 0.) > 0., away); after = maxf(0., after - dt * .45); ch = maxf(ch, after * after * 1.3); _marks(dt); _apart(dt); if parted >= 0. and st.get("alive", 0): whole()
	if st.has("mods"): mods = st.mods
	for x in [["drive", .012 + throttle if st.get("alive", 1) else -.001], ["heat", st.get("heat", 0.0)], ["charge", ch]]:
		_look(x[0], x[1])
	var total := 0.0
	for p in plumes:
		var i: int = p.get_meta("m"); var on := throttle
		if i < 0:
			var e := 0.; for k in mods.size(): if D.mods[k].type == "engine": e += mods[k][0] * mods[k][1] * .25
			on *= e
		elif mods[i][0] <= 0 or not mods[i][1] or not _any(i): on = 0
		p.visible = on > .01; total += on
		if p.visible:
			var L := (50. + 190. * on) * (28. if big else float(p.get_meta("len", 1.))); var a: Vector3 = p.get_meta("at")
			p.transform = Transform3D(Basis(Vector3(0, 1, 0), Vector3(L, 0, 0), Vector3(0, 0, -1)), a - Vector3(L * .5, 0, 0)); p.set_instance_shader_parameter("power", .35 + on)
	lamp.light_energy = total * (20. if big else 5.)
	muzzle.set_instance_shader_parameter("tint", Color(.5, .75, 1, ch * 3. * (.7 + randf() * .5))); muzzle.visible = ch > 0
	muzzle_light.light_energy = ch * 18.; muzzle_light.visible = ch > 0
	if st.has("u"): _small(st.u)
	elif small.size(): for p in small: p.visible = false
	if st.has("u"): for p in puffs: p.visible = false
	elif st.has("alpha"):
		var al: Vector3 = st.alpha
		for p in puffs:
			var c: Vector3 = p.get_meta("at"); var F := al.cross(c); F.x = 0; var s := clampf(al.length() / (.0002 if big else .0035), 0, 1)
			p.visible = s > .06 and F.length() > 1e-6 and mods[p.get_meta("m")][0] > 0
			if p.visible: F = F.normalized(); var L := 26. * S * s * randf_range(.8, 1.1); p.transform = Transform3D(Basis(F.cross(Vector3.RIGHT), F, Vector3.RIGHT) * Basis.from_scale(Vector3(1, L, 1)), c - F * (L * .5 + 3 * S)); p.set_instance_shader_parameter("power", s * .8)
	_far(away > (17000. if far_ else 19000.) * S * get_window().size.y / 1080.)
	if st.has("tur") and not far_:
		for i in turrets.size():
			var t: Dictionary = turrets[i]; var u: Array = st.tur[i]; var o := 1 if st.has("ammo") else 0; var az: float = u[o]; var el: float = u[o + 1]
			if st.has("tur0") and st.tur0.size() == st.tur.size(): az = lerp_angle(st.tur0[i][o], az, st.get("k", 1.0)); el = lerpf(st.tur0[i][o + 1], el, st.get("k", 1.0))
			_state(t)
			if not t.dead: t.yaw.rotation.y = az; t.pitch.rotation.z = el
			else: t.pitch.rotation.z = move_toward(t.pitch.rotation.z, -.07, dt * .1)
			for k in t.guns.size(): t.rec[k] = move_toward(t.rec[k], 0, dt * 1.1 * (4. if big else 1.)); t.guns[k].position.x = -t.rec[k]
	if not far_: for i in pds: _state(pds[i])
	if big:
		var debt: float = st.get("debt", 0.0); var wc: float = 1. - st.wt / maxf(.1, st.wf) if st.get("wt", 0.0) > 0 else 0.; var w: float = maxf(st.get("fld", 0.0) * (.3 if st.get("win", 0.0) > 0 else 1.), wc * wc * 1.5); fld = lerpf(fld, w, 1 - exp(-dt * 6)); kick = maxf(0, kick - dt * 1.4)
		coil = lerpf(coil, (1. if st.get("inertia", 0) and st.get("alpha", Vector3.ZERO).length() > 2e-4 else 0.) + minf(1., debt * 1.2) + wc * 1.4, 1 - exp(-dt * 3))
		shell.visible = fld > .01; shell.scale = Vector3(5400, 3000, 3000) * (1. - .22 * wc); shell.set_instance_shader_parameter("power", fld); shell.set_instance_shader_parameter("load", clampf(maxf(st.get("load", 0.0) * .8, kick), 0, 1))
		_look("field", fld); _look("coil", coil)
		for m in coils: m.visible = coil > .02; m.set_instance_shader_parameter("power", coil); m.set_instance_shader_parameter("debt", debt)
	elif shell:
		fld = lerpf(fld, st.get("fld", 0.0), 1 - exp(-dt * 6)); kick = maxf(0, kick - dt * 1.4); shell.visible = fld > .01; shell.set_instance_shader_parameter("power", fld); shell.set_instance_shader_parameter("load", clampf(maxf(st.get("load", 0.0) * .8, kick), 0, 1))
	if hot.size():                                             # wounds cool down: every point gets its turn a few times a second, spread over the frames
		hot_t += dt; var T := .2 if big else .12
		if hot_k.is_empty() and hot_t > T: hot_dt = hot_t; hot_t = 0; hot_k = hot.keys(); hot_n = 0
		if hot_k.size():
			var end := mini(hot_k.size(), hot_n + maxi(60, int(hot_k.size() * dt / T * 1.3))); var da := exp(-hot_dt / 3.); var dd := exp(-hot_dt / 9.); var YZ := nz * ny
			while hot_n < end:
				var j: int = hot_k[hot_n]; hot_n += 1; if not hot.has(j): continue
				var h: float = hot[j] * (da if alive[tab.own[j]] else dd); var z := j % nz; bytes[z][((j / nz) % ny * nx + j / YZ) * 2 + 1] = int(h * 255) if h >= .03 else 0; dirty[z] = 1
				if h < .03: hot.erase(j)
				else: hot[j] = h
			if hot_n >= hot_k.size(): hot_k = []; _send()

func _state(t: Dictionary) -> void:
	var dead: bool = mods[t.m][0] <= 0
	if dead == t.dead: return
	t.dead = dead
	for m in t.meshes: m.set_instance_shader_parameter("wreck", 1.0 if dead else 0.0)

func _seen() -> void:
	for t in turrets: t.root.visible = _any(t.m)
	for i in pds: pds[i].root.visible = _any(i)

func _any(m: int) -> bool:
	for i in tab.mods.get(m, []): if alive[i]: return true
	return false

func fire(module: int) -> Array:
	## recoil; returns muzzle position and direction in the parent frame
	for t in turrets:
		if t.m != module: continue
		var k: int = t.next; t.next = (k + 1) % t.guns.size(); t.rec[k] = 9. if big else 1.5
		var x: Transform3D = transform * t.root.transform * t.yaw.transform * t.pitch.transform
		return [x * Vector3(190. if big else 27., 0, t.guns[k].position.z), x.basis.x.normalized()]
	return []

func laser(module: int, at: Vector3) -> Vector3:
	## turns a point-defence mount towards a missile; returns the lens position
	var t: Dictionary = pds.get(module, {})
	if t.is_empty(): return position
	var l: Vector3 = (transform * t.root.transform).affine_inverse() * at; t.yaw.rotation.y = atan2(-l.z, l.x); t.pitch.rotation.z = atan2(l.y, Vector2(l.x, l.z).length())
	return transform * t.root.transform * t.yaw.transform * t.pitch.transform * Vector3(t.tip, 0, 0)
