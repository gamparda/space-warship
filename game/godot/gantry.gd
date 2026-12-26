class_name Gantry extends Node3D
## What reaches out to a ship from the arm of a berth: a saddle that runs along the arm, a boom, the collar and its soft ring. A child of the harbour; lengths in metres.
const DECK := 3250.; const WALL := 640.; const STROKE := 1.2
var car := Node3D.new(); var neck := Node3D.new(); var soft := Node3D.new(); var at := -1.; var ext := 0.; var wide := 1.; var boom := 0.; var reach := Node3D.new(); var lamp: ShaderMaterial; var held := false          # neck: what comes near the ship, as large as her door
func _part(m: Mesh, mat: Material, p: Vector3, into: Node3D, lie := true) -> void:
	var i := MeshInstance3D.new(); i.mesh = m; i.material_override = mat; i.position = p; i.rotation.x = PI / 2 if lie else 0.; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF          # thin and round: its own shadow only broke into saw teeth on it
	into.add_child(i)
static func _box(x: float, y: float, z: float) -> BoxMesh: var b := BoxMesh.new(); b.size = Vector3(x, y, z); return b
static func _tube(r: float, h: float, n := 40) -> CylinderMesh: var c := CylinderMesh.new(); c.top_radius = r; c.bottom_radius = r; c.height = h; c.radial_segments = n; c.rings = 1; return c
static func _ring(r1: float, r2: float) -> TorusMesh: var t := TorusMesh.new(); t.inner_radius = r1; t.outer_radius = r2; t.rings = 48; t.ring_segments = 10; return t
func setup(b: int, M: Dictionary) -> void:           ## the arm lies at z = +900 here, the ship between it and the middle
	rotation.y = b * PI / 2; add_child(car); lamp = M.lamp.duplicate()
	_part(_box(150, 260, 26), M.hull, Vector3(0, 0, 808), car, false); _part(_box(96, 170, 40), M.dark, Vector3(0, 0, 780), car, false)
	for s in [-1, 1]: _part(_box(170, 26, 60), M.dark, Vector3(0, s * 142, 822), car, false); _part(_box(4, 4, 90), M.dark, Vector3(s * 17, 0, 718), car, false); _part(_box(3, 3, 60), M.hull, Vector3(0, s * 16, 712), car, false); _part(_box(5, 5, 4), M.red, Vector3(s * 60, 100, 793), car, false)
	_part(_tube(14, 60), M.hull, Vector3(0, 0, 735), car); _part(_tube(10.5, 62), M.hull, Vector3(0, 0, 676), neck)
	for k in 5: _part(_ring(10., 11.8), M.dark, Vector3(0, 0, 700. - k * 11.), neck)
	_part(_tube(13, 8), M.dark, Vector3(0, 0, WALL + 5.2), neck); _part(_ring(9.6, 12.6), M.hull, Vector3(0, 0, WALL + 1.6), neck)
	for k in 8: var a := k * TAU / 8; _part(_box(2.2, 2.2, 1.), lamp, Vector3(cos(a) * 14.6, sin(a) * 14.6, WALL + 3.), neck, false)
	car.add_child(reach); _part(_tube(10.5, 1.), M.hull, Vector3.ZERO, reach); car.add_child(neck); neck.add_child(soft); _part(_ring(7.6, 9.), M.dark, Vector3.ZERO, soft); _part(_tube(7.4, .6), M.dark, Vector3(0, 0, 2.), soft); for s in [Vector2(1, 0), Vector2(0, 1)]: _part(_box(9. * s.x + .5, 9. * s.y + .5, .3), lamp, Vector3(0, 0, 1.6), soft, false)          # the cross one steers for
	for k in 6: var a := k * TAU / 6; _part(_tube(.45, 3., 10), M.hull, Vector3(cos(a) * 8.4, sin(a) * 8.4, 1.6), soft)
func bay(b: int, M: Dictionary) -> void:             ## where shuttles are let in: a frame round a lit recess in the foot of the berth, facing outward (+x), its collar in the middle
	rotation.y = b * PI / 2; var o := Node3D.new(); add_child(o); o.position = Vector3(2631, DECK, 0); o.rotation.y = PI / 2          # from here +z is outward
	for s in [-1, 1]:
		_part(_box(64, 6, 10), M.hull, Vector3(0, s * 21, 3), o, false); _part(_box(6, 48, 10), M.hull, Vector3(s * 32, 0, 3), o, false); _part(_box(52, 1.2, .6), M.lamp, Vector3(0, s * 17.2, 1.2), o, false); _part(_box(1.4, 1.4, 1.4), M.red, Vector3(s * 32, 24.6, 7), o, false)
		_part(_box(3, 34, 5), M.dark, Vector3(s * 20, 0, 1.5), o, false); _part(_box(12, 1.6, 4), M.dark, Vector3(s * 12, s * 9, 1.5), o, false)
	_part(_box(58, 36, 1), M.dark, Vector3(0, 0, .2), o, false); _part(_tube(4.6, 6), M.hull, Vector3(0, 0, 3), o); _part(_ring(3., 4.4), M.dark, Vector3(0, 0, 6.2), o); _part(_tube(2.6, .4), M.lamp, Vector3(0, 0, 5.9), o)
func update(dt: float, cx: float, gap: float, w := 1., b := 0.) -> void:          ## gap: from our ship's lock to the face, or -1 where nobody measures it; w: how large the lock is; b: how much further out it has to reach
	wide = w if at < 0. else move_toward(wide, w, dt * .5); neck.scale = Vector3(wide, wide, 1.); boom = b if at < 0. else move_toward(boom, b, dt * 30.); neck.position.z = -boom; reach.visible = boom > 1.; reach.scale = Vector3(wide, wide, maxf(boom, 1.)); reach.position.z = 706. - boom * .5
	at = cx if at < 0. else move_toward(at, cx, dt * 160.); car.position = Vector3(at, DECK, 0)
	ext = lerpf(ext, STROKE if gap < 0. else clampf(gap, 0., STROKE), 1. - exp(-dt * 12.)); soft.position.z = WALL - ext
	var g := 1. if held else .35 + .65 * float(fposmod(Net.now(), 1.) < .5); lamp.set_shader_parameter("glow", Vector3(.6, 3.2, 1.1) * g if held else Vector3(3.2, 2.3, 1.) * g)
