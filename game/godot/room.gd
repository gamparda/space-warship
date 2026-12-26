class_name Room extends Node3D
## One place aboard with a mesh of its own: a room, the passages of a deck, the stair tower, a lift cabin, the crawl duct. Made by ship/room_*.py.
## It is read from disk in the background and only then built; its data are in its own axes (door at the origin, room towards +z).
const SIZE := {wood = 1.2, leather = .3, card = .6, weave = .15, carpet = .5, walltile = 1.2, floortile = 2.4, steel = .6, paint = 2.4, ceramic = .6, plastic = .3, rubber = .48, stone = .6, cloth = .12, panel = 1.2}
const LOOK := {wood = [0., 1., 1.], leather = [0., 1., .9], card = [0., 1., 1.], weave = [0., .9, 1.], carpet = [0., 1., 1.], walltile = [0., 1., .75], floortile = [0., 1., .62], steel = [1., .7, .8], paint = [0., 1., 1.], ceramic = [0., .6, 1.], plastic = [0., .8, 1.], rubber = [0., 1., 1.], stone = [0., .7, 1.], cloth = [0., 1., 1.], panel = [.0, 1., 1.], mirror = [1., .06, .10]}
const KIND := {lamp = 1, red = 2, glow = 3, water = 4, sign = 5, mark = 6, note = 6}; const LAY := 1 << 11          ## no sun reaches these
const X := Vector3.RIGHT; const Y := Vector3.UP; const Z := Vector3.BACK
## what moves by itself: pieces beginning with..., how, axis, numbers.   spin rad/s; swing degrees, seconds; slide metres to either side, seconds; rise metres, m/s, over and over
const MOVES := {
	astronomy = [["Pendulum", "swing", Z, 4., 2.], ["Tube", "swing", X, 5., 90.]], briefing = [["Holo", "spin", Y, .3]], comms = [["Reel", "spin", X, .9]], cargo = [["Crane", "slide", X, 3.5, 60.]], decoys = [["Ghost", "spin", Y, .22]],
	dome = [["Sphere", "spin", Vector3(.39, .92, 0), .04]], engine_ctl = [["Throttle", "thrust", X, 35.]], flywheel = [["Wheel", "debt", Z, 2., 38.]], lasers = [["Aim", "swing", Y, 14., 11.], ["Carriage0", "slide", X, .2, 9.], ["Carriage1", "slide", X, .2, 7.]],
	magazine = [["Lift", "hop", Y, 4., 16.]], missiles = [["Carousel", "spin", Y, .10], ["Pinion", "spin", Y, -.75]], nano = [["Arm", "slide", X, .3, 6.]], navcomp = [["Sphere", "spin", Vector3(.4, .92, 0), .12]],
	oxygen = [["Bubbles", "rise", Y, .7, .5], ["Fan", "spin", Z, 21.]], radiator = [["Wheel", "swing", X, 4., 14.], ["Pinion", "swing", X, -13.7, 14.], ["Panel", "slide", Y, .2, 14.]], sensors = [["Bar", "spin", Y, 2.5], ["Crane", "slide", Z, 1.4, 50.]],
	shell_lift = [["HoistUp", "rise", Y, 2.3, .35], ["HoistDown", "rise", Y, -2.3, .35], ["Grab", "slide", X, 2.4, 44.]], surgery = [["Arm", "swing", Y, 5., 9.]], turret = [["Turret", "swing", Y, 24., 50.], ["Pinion", "swing", Y, -316.8, 50.]],
	warpcoil = [["Bend", "spin", X, .35]], warpfield = [["Orb", "slide", Y, .03, 5.], ["RingA", "spin", Vector3(.94, .28, .2), .7], ["RingB", "spin", X, -.45], ["RingC", "spin", Z, .33]], waste = [["Ram", "press", Y, -.75, 9.]],
	water = [["Bubbles", "rise", Y, .45, .4], ["Duck", "drift", Y, .35, 21.]], workshop = [["Crane", "slide", Z, 2.5, 55.], ["Sparks", "flicker", Y, .3]], decon = [["Water", "hide", Y]], memorial = [], reactor_ca = [["RingA", "spin", Y, .55], ["RingB", "spin", Y, -.9], ["RingC", "spin", Y, 1.4]], reactor_sn = [["RingA", "spin", Y, 1.1], ["RingB", "spin", Y, -1.1]], gun_sn = [["Rammer", "slide", X, 1.1, 24.], ["Crane", "slide", X, 1.7, 60.]], reactor_dd = [["RingA", "spin", Y, .9], ["RingB", "spin", Y, -.65]], reactor_ctl = [["Shutter", "alarm", Y, -1.5]]}
## what hands can do: pieces beginning with..., words shut, words open, how, axis, amount, stands in the way when shut
const HANDS := {
	crew2 = [["Shutter", "덮개 올리기", "덮개 내리기", "slide", Y, .8, false]], captain = [["BathDoor", "욕실 문 열기", "욕실 문 닫기", "turn", Y, 95., true]], pantry = [["Cold", "냉동고 문 열기", "냉동고 문 닫기", "slide", X, -2., true]],
	brig = [["Beams", "빛줄기 끄기", "빛줄기 켜기", "gone", Y, 1., true]], aux_reactor = [["Crank", "크랭크 돌리기", "", "pulse", Z, 1080., false], ["Knife", "스위치 넣기", "스위치 빼기", "turn", X, 75., false]], coolant = [["Dump", "방출 밸브 만지기", "", "pulse", Z, 720., false]],
	reactor_ctl = [["Scram", "비상 정지 손잡이 당겨 보기", "", "pulse", X, 70., false]], flywheel = [["Brake", "제동 레버 당기기", "", "pulse", Z, -50., false]], turret = [["HandCrank", "수동 선회 손잡이 돌리기", "", "pulse", Z, 720., false]],
	missiles = [["Crank", "크랭크 돌리기", "", "pulse", Z, 720., false]], warpcoil = [["Cover", "덮개 열기", "덮개 닫기", "turn", X, -100., false], ["Crank", "과부하 크랭크 만지기", "", "pulse", Z, 360., false]], switchgear = [["Truck", "차단기 밀어 넣기", "차단기 꺼내기", "slide", Z, 1.05, false]],
	memorial = [["Bell", "종 울리기", "", "bell", X, 16., false]], gym = [["Bag", "샌드백 치기", "", "bell", X, 22., false]], decon = [["Water", "세척 분사", "", "show", Y, 1., false]], blackbox = [["Box", "기록 장치 만지기", "", "pulse", Y, 12., false]]}
const STALL := {wc = 1.72, wc1 = 1.72, wc5 = 1.72, wc_men = 1.6, wc_women = 1.6, wc2 = -1.6}
const AJAR := {wc2 = {1: -1.15, 3: -.30}}                              ## doors modelled standing open by so much
static var tex := {}; static var body_shader: Shader; static var sign_shader: Shader; static var glass_m := {}
var inside: Node; var slug := ""; var A := {}; var P := {}; var ready_ := false; var state := 0; var mats := {}; var origin := Transform3D.IDENTITY; var slide: Node3D; var home := Vector3.ZERO; var dw := 1.; var open := 0.; var want := false; var doors_out: Array = []
var shade: MeshInstance3D; var moves: Array = []; var hands: Array = []; var stalls: Array = []; var taps: Array = []; var probe: ReflectionProbe; var seen_n := 0; var caught := false; var used := 0.; var shown := false; var t := 0.; var by_cell := false; var words := ""; var words_t := 0.; var loud := 0.; var lamps_at := Vector3.INF; var eyes: Array = []; var screens: Array = []; var mirrors: Array = []

static func light(s: String) -> String:                              ## tablets take the light map of a wide room at half its size
	var h := "res://textures/half/interior_%s.png" % s; return h if Gfx.lean and ResourceLoader.exists(h) else "res://textures/interior_%s.png" % s
static func paths(s: String) -> Array: return ["res://models/interior_%s.glb" % s, light(s)]
static func exists(s: String) -> bool: return ResourceLoader.exists(paths(s)[0]) and ResourceLoader.exists(paths(s)[1])
func begin(i: Node, s: String) -> void:                                ## start reading
	inside = i; slug = s; name = s; state = 1; visible = false; by_cell = s.begins_with("deck")
	A = Interior.anchors(s); for p in paths(s): ResourceLoader.load_threaded_request(p, "", false, ResourceLoader.CACHE_MODE_REUSE)
func poll(wait := false) -> bool:                                      ## true once it stands
	if state == 3: rush = rush or wait; step.emit(); return ready_
	if state == 2: return true
	if not wait:
		for p in paths(slug): if ResourceLoader.load_threaded_get_status(p) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: return false
	var L := paths(slug).map(func(p): return ResourceLoader.load_threaded_get(p)); state = 2
	if L[0] == null or L[1] == null: push_error("room " + slug); return true
	state = 3; rush = wait; _make(L[0], L[1]); return ready_
signal step                                                           ## one more piece may be put up
var rush := false; var since := 0
func _late() -> bool: return not rush and Time.get_ticks_usec() - since > 3000          ## enough for this frame

# ------------------------------------------------------------------ surfaces
static func _t(p: String) -> Texture2D:
	if not tex.has(p): tex[p] = ResourceLoader.load_threaded_get(asked[p]) if asked.has(p) and asked[p] == _file(p) else load(_file(p))
	return tex[p]
static func surface(n: String) -> ShaderMaterial:                      ## what a thing is made of, still without its light
	if body_shader == null: body_shader = load("res://shaders/room.gdshader"); sign_shader = load("res://shaders/room_sign.gdshader")
	var m := ShaderMaterial.new(); m.shader = sign_shader if n in ["sign", "mark", "note"] else body_shader; m.set_shader_parameter("kind", KIND.get(n, 0));
	var q: String = n if SIZE.has(n) else "steel" if n == "mirror" else "ceramic"; m.set_shader_parameter("tex_c", _t("signs" if n == "sign" else n + "s_c" if n in ["mark", "note"] else q + "_c")); m.set_shader_parameter("tex_n", _t(n + "s_n" if n in ["mark", "note"] else q + "_n")); m.set_shader_parameter("tex_big", _t("paint_c")); m.set_shader_parameter("lived", {paint = Vector2(1, 1), plastic = Vector2(.5, 0), wood = Vector2(.5, 0), steel = Vector2(.7, 1), rubber = Vector2(.9, 1), floortile = Vector2(1, 0), stone = Vector2(.5, 1), carpet = Vector2(1, 0), panel = Vector2(.8, 0), walltile = Vector2(.5, 0)}.get(n, Vector2.ZERO)); m.set_shader_parameter("size", SIZE.get(n, 1.))
	var k: Array = LOOK.get(n, [0., 0., .4]); m.set_shader_parameter("metal", k[0]); m.set_shader_parameter("bump", k[1]); m.set_shader_parameter("gloss", k[2])
	return m
func mat(n: String, light: Texture2D, near: Array) -> ShaderMaterial:
	var m := surface(n); m.set_shader_parameter("baked", true); if n == "sign" and inside.plan and (slug.ends_with(inside.plan) or slug.begins_with(inside.decks.D.pre)): m.set_shader_parameter("tex_c", _t("signs" + inside.plan))
	m.set_shader_parameter("tex_l", light); m.set_shader_parameter("scale", Interior.v3(A.scale)); m.set_shader_parameter("base", origin.origin.y)
	if A.has("tone") and A.tone.has("glow"): var c: Array = A.tone.glow; m.set_shader_parameter("tone", Vector4(c[0], c[1], c[2], .8))
	every.append([m, KIND.get(n, 0)]); _lamps(m, near); return m
var every: Array = []; var power := 1.; var red := 0.; var mood_ := Vector3(1, 1, 1)
func mood(white: float, red_: float, glow := 1.) -> void:              ## the lamps of this room alone: how much of the white ones, how much more of the red ones, the screens
	power = white; red = red_; var q := Vector3(white, 1. + red_ * 14., glow); if q.is_equal_approx(mood_): return
	mood_ = q; var s := Interior.v3(A.scale) * q
	for e in every:
		e[0].set_shader_parameter("scale", s); if e[1] == 1: e[0].set_shader_parameter("kind", 1 if white > .3 else 0)
	for n in screens: n.visible = glow > .3
func _lamps(m: ShaderMaterial, L: Array) -> void:
	var a := PackedVector4Array(); var b := PackedVector4Array(); var c := PackedVector4Array(); var B := origin.basis
	for l in L: var p := origin * Vector3(l[0], l[1], l[2]); var q := origin * Vector3(l[3], l[4], l[5]); var n := B * Vector3(l[7], l[8], l[9]); a.append(Vector4(p.x, p.y, p.z, l[6])); b.append(Vector4(q.x, q.y, q.z, 0)); c.append(Vector4(n.x, n.y, n.z, 0))
	m.set_shader_parameter("la", a); m.set_shader_parameter("lb", b); m.set_shader_parameter("ln", c); m.set_shader_parameter("lamps", a.size())
func _near(p: Vector3, n: int, far := 1e9) -> Array:                   ## the lamps nearest to a point of the room
	var L: Array = A.lamps.map(func(l): return [Geometry3D.get_closest_point_to_segment(p, Vector3(l[0], l[1], l[2]), Vector3(l[3], l[4], l[5])).distance_to(p), l]); if far < 1e8: L = L.filter(func(q): return q[0] < far)
	L.sort_custom(func(a, b): return a[0] < b[0]); return L.slice(0, n).map(func(q): return q[1])
static func glass(tint: Color, rough := .04) -> StandardMaterial3D:
	if not glass_m.has(tint): var g := StandardMaterial3D.new(); g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; g.albedo_color = tint; g.roughness = rough; g.metallic_specular = .6; g.cull_mode = BaseMaterial3D.CULL_DISABLED; glass_m[tint] = g
	return glass_m[tint]

func _make(scene: PackedScene, light: Texture2D) -> void:
	since = Time.get_ticks_usec(); transform = origin; var s: Node3D = scene.instantiate(); s.visible = false; add_child(s); if not rush: await step; since = Time.get_ticks_usec()          # reading it in may have taken this frame's share
	var all: Array = A.lamps.slice(0, 24) if A.lamps.size() <= 24 else _near(Vector3(0, 1.6, 2), 24); var clear: Array = A.get("glass", []).filter(func(q): return q is String); var tw := 12 if Gfx.lite else 16
	for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		if _late(): await step; since = Time.get_ticks_usec()
		var n := MeshInstance3D.new(); n.mesh = m.mesh; n.position = m.position; n.layers = LAY | int(slug.begins_with("bridge_")); n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if slug.begins_with("bridge_") else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var k := String(m.name).replace("_001", ""); add_child(n); P[k] = n; var L := mats; var lamps := all
		if by_cell: L = {}; lamps = _near(n.position + Vector3(0, 1.4, 0), tw, 9.); n.visible = false          # each stretch of passage knows its own lamps
		elif k.begins_with("Tile"):                                    # a wide room is cut into tiles: each asks only the lamps whose light can reach it, the shader leaves out the others anyway
			L = {}; var b := n.mesh.get_aabb(); b.position += n.position; lamps = A.lamps.map(func(l): var c := Vector3(l[0] + l[3], l[1] + l[4], l[2] + l[5]) * .5; return [c.distance_to(c.clamp(b.position, b.end)), l]).filter(func(q): return q[0] < 7.75); lamps.sort_custom(func(a, c): return a[0] < c[0]); lamps = lamps.slice(0, 24).map(func(q): return q[1])
		for i in n.mesh.get_surface_count():
			var q := String(n.mesh.surface_get_material(i).resource_name); var x: Material
			if q == "void":
				x = _void(true)
			elif k in clear: x = glass(Color(.30, .52, .58, .34) if k == "Water" else Color(.75, .9, .95, .10))
			else: if not L.has(q): L[q] = mat(q, light, lamps)
			if x == null: x = L[q]
			n.set_surface_override_material(i, x)
	remove_child(s); s.free()
	if by_cell:                                                        # a screen in the passages hangs on its own stretch, and is hidden with it
		for q in A.screens:
			var at := v3_(q.p); var best: MeshInstance3D = null
			for k in P: if k.begins_with("c_") and (best == null or P[k].position.distance_squared_to(at) < best.position.distance_squared_to(at)): best = P[k]
			if best: var n: MeshInstance3D = inside.screen(q, best); n.position -= best.position; n.layers = LAY; screens.append(n)
		_done(); return
	if _late(): await step; since = Time.get_ticks_usec()
	if A.has("step"):                                                   # a round platform, as strips to stand on
		var o: Array = A.step
		for i in 12: var z0: float = -o[2] + o[2] * i / 6.; var zz: float = maxf(absf(z0), absf(z0 + o[2] / 6.)); var w := sqrt(maxf(0., o[2] * o[2] - zz * zz)); if w > .1: A.floors.append([o[0] - w, o[0] + w, o[1] + z0, o[1] + z0 + o[2] / 6., o[3], o[3]])
	var pane: Array = A.get("glass", []).filter(func(q): return q is Array)
	if pane.size():
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for q in pane: var v := Vector3(q[0][0], q[0][1], q[0][2]); var c := Vector3(q[2][0], q[2][1], q[2][2]); var b := Vector3(q[1][0], q[1][1], q[1][2]); var e := Vector3(q[3][0], q[3][1], q[3][2]); st.set_normal((b - v).cross(e - v).normalized()); for k in [v, b, c, v, c, e]: st.add_vertex(k)
		var g := MeshInstance3D.new(); g.mesh = st.commit(); g.material_override = glass(Color(.55, .75, .85, .12)); g.layers = LAY; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(g)
	for q in ["Slide", "SlideA", "Door", "SlideDoor"]: if P.has(q): slide = P[q]; home = slide.position; break
	for q in MOVES.get(slug, []): for k in P: if k.begins_with(q[0]): moves.append([P[k], q[1], q[2].normalized(), q[3] if q.size() > 3 else 0., q[4] if q.size() > 4 else 1., P[k].transform, moves.size() * 1.7]); if q[1] == "hide": P[k].visible = false
	for q in HANDS.get(slug, []):
		for k in P: if k.begins_with(q[0]): var b: AABB = P[k].mesh.get_aabb(); b.position += P[k].position; hands.append({n = P[k], q = q, k = 0., want = false, home = P[k].transform, box = b, c = b.get_center(), v = 0., was = 0.})
	for k in A.get("stalls", []).size():
		var a = A.stalls[k]; var d := {}; if a is Dictionary: d = {n = P.get(a.piece), x0 = a.hinge[0], x1 = a.hinge[0] + a.w, z = a.hinge[1], busy = a.shut, x = a.hinge[0] + a.w / 2}
		else: d = {n = P.get("Stall%d" % k), x0 = a[0], x1 = a[1], z = a[2], busy = a[3] > 0, x = a[4]}
		d.k = 1. if not d.busy and k % 3 == 1 else 0.; d.want = d.k > 0; d.fill = 1.; d.bent = AJAR.get(slug, {}).get(k, 0.); d.has = d.n != null; stalls.append(d)
	var hi := 0.; var b0 := AABB()
	for n in get_children(): if n is MeshInstance3D: var b: AABB = n.mesh.get_aabb(); b.position += n.position; b0 = b if b0.size == Vector3.ZERO else b0.merge(b)
	hi = b0.size.y; for q in A.screens: _screen(q)
	mirrors = Glass.find(self); if slug.begins_with("bridge_"): _shade()
	if hi < 14.:                                                        # what shines shows the room
		probe = Interior.probe_at(b0.get_center(), b0.size + Vector3(.1, .1, .1)); probe.origin_offset = Vector3(0, clampf(1.6 - b0.get_center().y, -b0.size.y * .4, b0.size.y * .4), 0); add_child(probe); inside.probes.append(probe)
	if A.has("tub"): _taps()
	for q in A.get("mist", []): var p: GPUParticles3D = inside._puff(Vector3((q[0] + q[1]) / 2, q[2] + .2, (q[4] + q[5]) / 2), Color(.8, .85, .9, .035), 40, 7., Y, .12, 1.4, false); p.reparent(self, false); p.process_material.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; p.process_material.emission_box_extents = Vector3((q[1] - q[0]) / 2, .2, (q[5] - q[4]) / 2); p.emitting = true
	_done()
func _done() -> void: state = 2; ready_ = true
static func warm() -> void:                                            ## the surfaces, read in the background: otherwise the first room that has wood in it waits for the wood
	for q in SIZE: for e in ["_c", "_n"]: if not tex.has(q + e) and not asked.has(q + e): var h := _file(q + e); if ResourceLoader.exists(h): asked[q + e] = h; ResourceLoader.load_threaded_request(h)
static var asked := {}
static func _file(p: String) -> String: var h := "res://textures/room/half/%s.png" % p; return h if Gfx.lean and ResourceLoader.exists(h) else "res://textures/room/%s.png" % p
func _shade() -> void:                                                  ## an outer wall round the windows, only for shadows: the panels lie so close to what is behind them that the sun would creep in and draw bright lines along the joints
	var W: Array = A.get("glass", []).filter(func(q): return q is Array and q.size() == 4); if W.is_empty(): return
	var mid := v3_(A.chair); mid.y = 0; var Q: Array = W.map(func(q): return q.map(v3_)); var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var top := 3.4
	var put := func(a: Vector3, b: Vector3, y0: float, y1: float) -> void:          # one stretch of wall, pushed outwards
		if a.distance_to(b) < .02 or y1 - y0 < .02: return
		var n := Vector3(b.z - a.z, 0, a.x - b.x).normalized() * .12; if n.dot((a + b) * .5 - mid) < 0: n = -n
		var P := [Vector3(a.x, y0, a.z) + n, Vector3(b.x, y0, b.z) + n, Vector3(b.x, y1, b.z) + n, Vector3(a.x, y1, a.z) + n]; for k in [0, 1, 2, 0, 2, 3]: st.add_vertex(P[k])
	for k in Q.size():
		var q: Array = Q[k]; var e: Vector3 = ((q[1] - q[0]) * Vector3(1, 0, 1)).normalized() * .3; var lo: float = minf(q[0].y, q[2].y); var hi: float = maxf(q[0].y, q[2].y)
		put.call(q[0] - e, q[1] + e, -.2, lo - .06); put.call(q[0] - e, q[1] + e, hi + .06, top)
		for j in Q.size(): if j != k and q[1].distance_to(Q[j][0]) < 2.6 and not Q.any(func(z): return z != q and z != Q[j] and ((z[0] + z[1]) * .5).distance_to((q[1] + Q[j][0]) * .5) < q[1].distance_to(Q[j][0]) * .5): put.call(q[1], Q[j][0], -.2, top)
		for z in [0, 1]:                                                     # the last window on either side: blind wall from there on
			if not Q.any(func(o): return o != q and o[1 - z].distance_to(q[z]) < 2.6): put.call(q[z], q[z] + e / .3 * (4. if z else -4.), -.2, top)
	var o := MeshInstance3D.new(); o.mesh = st.commit(); o.material_override = _void(); o.layers = LAY | 1; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; add_child(o); shade = o
static func v3_(a) -> Vector3: return Vector3(a[0], a[1], a[2])
static func _void(room := false) -> Material:                          ## what lies behind the joints of the panels. room: from behind it gives way to a painted wall that shares its place
	var k := "void1" if room else "void"
	if not glass_m.has(k):
		if room: var s := ShaderMaterial.new(); s.shader = load("res://shaders/void.gdshader"); glass_m[k] = s
		else: var m := StandardMaterial3D.new(); m.albedo_color = Color.BLACK; m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.cull_mode = BaseMaterial3D.CULL_DISABLED; glass_m[k] = m
	return glass_m[k]
func _screen(q: Dictionary) -> void: var n: MeshInstance3D = inside.screen(q, self); n.layers = LAY; screens.append(n)
func _taps() -> void:
	var fm := ShaderMaterial.new(); fm.shader = load("res://shaders/flow.gdshader"); fm.set_shader_parameter("tex", load("res://textures/detail.png"))
	for q in A.tub:
		var h: float = q[3] - q[1]; var c := CylinderMesh.new(); c.top_radius = .0062; c.bottom_radius = .0040; c.height = h; c.radial_segments = 14; c.rings = 24; var n := MeshInstance3D.new(); n.mesh = c; n.material_override = fm.duplicate(); n.position = Vector3(q[0], q[1] + h / 2, q[4]); n.visible = false; n.layers = LAY; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(n); taps.append({n = n, k = 0., t = 0., p = Vector3(q[0], 0, q[4])})

# ------------------------------------------------------------------ hands: [kind, which, words]
func at_hand(p: Vector3, f: Vector3) -> Array:
	for k in stalls.size():
		var s: Dictionary = stalls[k]; var c := Vector3((s.x0 + s.x1) / 2, 0, s.z); var d := c - p; d.y = 0
		if slug != "laundry" and p.z > s.z + .2 and p.z < s.z + 1.9 and p.x > s.x0 - .4 and p.x < s.x1 + .4 and f.z > .25: return ["flush", k, "물 내리기"]
		if s.has and d.length() < 1.15 and f.dot(d.normalized()) > .55: return ["busy", k, "노크하기"] if s.busy else ["stall", k, "문 닫기" if s.want else "문 열기"]
	for k in taps.size(): var d: Vector3 = taps[k].p - p; d.y = 0; if d.length() < 1. and f.dot(d.normalized()) > .5: return ["tap", k, "물 잠그기" if taps[k].t > 0 else "물 틀기"]
	var best := -1; var bd := 1.45
	for k in hands.size():
		var h: Dictionary = hands[k]; var b: AABB = h.box; var q := Vector3(clampf(p.x, b.position.x, b.end.x), 0, clampf(p.z, b.position.z, b.end.z)); var d := q - p; d.y = 0; var l := d.length(); if l < bd and (l < .3 or f.dot(d / l) > .6): best = k; bd = l
	if best >= 0: var w: String = hands[best].q[2 if hands[best].want else 1]; if w: return ["hand", best, w]
	return []
func use(h: Array) -> void:
	var sfx: Node = inside.main.sfx
	match h[0]:
		"tap": taps[h[1]].t = 0. if taps[h[1]].t > 0 else 12.; sfx.play("latch", -16, 1.4)
		"stall": stalls[h[1]].want = not stalls[h[1]].want; sfx.play("latch", -10)
		"busy": sfx.play("knock", -8); get_tree().create_timer(.9).timeout.connect(func(): inside.say(["안에서: 사람 있어요!", "안에서: 잠시만요.", "안에서: 아직이에요."][randi() % 3]))
		"flush": if stalls[h[1]].fill >= 1.: stalls[h[1]].fill = 0.; sfx.play("flush", -9, randf_range(.9, 1.06))
		"hand":
			var q: Dictionary = hands[h[1]]
			match q.q[3]:
				"bell": q.v = deg_to_rad(q.q[5]) * 5.; sfx.play("bell" if slug == "memorial" else "thud", -8)
				"pulse", "show": q.want = true; q.was = t; sfx.play("latch" if q.q[3] == "pulse" else "hiss", -10, .7)
				_: q.want = not q.want; sfx.play("latch", -9, .8)
func stops(p: Vector3) -> bool:                                        ## a shut stall or gate
	for s in stalls: if s.has and s.k < .6 and absf(p.z - s.z) < .30 and p.x > s.x0 - .1 and p.x < s.x1 + .1: return true
	for h in hands: if h.q[6] and h.k < .6 and p.x > h.box.position.x - .25 and p.x < h.box.end.x + .25 and p.z > h.box.position.z - .25 and p.z < h.box.end.z + .25: return true
	return false

# ------------------------------------------------------------------ while it is in sight
func update(dt: float, p: Vector3, m: Dictionary, power: float) -> void:   ## p: the walker in the room's own axes
	t += dt * (.02 + .98 * power); loud = 0.
	if probe and shown and not caught and power > .5 and inside.white > .3:          # a reflection taken while the room was hidden is black: taken again once it has stood in the light for a moment
		seen_n += 1; if seen_n > 12: caught = true; probe.position.y += .002
	for q in moves:
		var n: Node3D = q[0]; var h: Transform3D = q[5]; var a: float = q[3]; var s: float = q[4]
		match q[1]:
			"spin": n.basis = Basis(q[2], wrapf(t * a, 0, TAU)) * h.basis
			"debt": q[6] += dt * power * (a + s * clampf(m.get("debt", 0.), 0, 1.4)); n.basis = Basis(q[2], wrapf(q[6], 0, TAU)) * h.basis
			"swing": n.basis = Basis(q[2], deg_to_rad(a) * sin(t * TAU / s)) * h.basis
			"slide": n.position = h.origin + q[2] * a * sin(t * TAU / s)
			"rise": n.position = h.origin + q[2] * signf(a) * fmod(t * s, absf(a))
			"hop": n.position = h.origin + q[2] * a * smoothstep(.2, .5, 1. - absf(fmod(t / s, 1.) * 2. - 1.))
			"press": n.position = h.origin + q[2] * a * smoothstep(.1, .55, 1. - absf(fmod(t / s, 1.) * 2. - 1.))
			"thrust": n.basis = Basis(q[2], deg_to_rad(-a) * clampf(inside.main.thr if "thr" in inside.main else m.get("thr", 0.), 0, 1)) * h.basis
			"drift": n.position = h.origin + Vector3(sin(t * TAU / s) * a, .012 * sin(t * 2.1), cos(t * TAU / s * .7) * a); n.rotation.y = t * .1
			"flicker": n.visible = power > .3 and fmod(t, 7.) < 2.6 and sin(t * 61.) + sin(t * 37.) > a
			"alarm": q[6] = move_toward(q[6] if q[6] <= 1. else 0., 1. if inside.alarm else 0., dt * .5); n.position = h.origin + q[2] * a * q[6]
	for h in hands:
		var q: Array = h.q
		match q[3]:
			"slide": h.k = move_toward(h.k, float(h.want), dt * 1.3); h.n.position = h.home.origin + q[4] * q[5] * smoothstep(0, 1, h.k)
			"turn": h.k = move_toward(h.k, float(h.want), dt * 1.5); h.n.basis = Basis(q[4], deg_to_rad(q[5]) * smoothstep(0, 1, h.k)) * h.home.basis
			"gone": h.k = float(h.want); h.n.visible = not h.want and power > .1
			"pulse":
				h.k = clampf((t - h.was) / 1.6, 0, 1) if h.want else 0.; if h.k >= 1.: h.want = false
				h.n.basis = Basis(q[4], deg_to_rad(q[5]) * (smoothstep(0, 1, h.k) if absf(q[5]) >= 360. else sin(h.k * PI))) * h.home.basis
			"show":
				if t - h.was > 5.: h.want = false
				h.n.visible = h.want; if h.want: loud = .5
			"bell": h.v += (-h.k * 30. - h.v * 1.1) * dt; h.k += h.v * dt; h.n.basis = Basis(q[4], h.k) * h.home.basis
	for s in stalls: s.k = move_toward(s.k, float(s.want), dt * 1.7); s.fill = minf(1., s.fill + dt / 5.); if s.has: s.n.rotation.y = smoothstep(0, 1, s.k) * STALL.get(slug, 1.6) - s.bent
	for q in taps:
		if q.t > 0: q.t -= dt; if q.p.distance_to(Vector3(p.x, 0, p.z)) > 1.7: q.t = minf(q.t, .6)
		q.k = move_toward(q.k, 1. if q.t > 0 and power > .05 else 0., dt * 5.); q.n.visible = q.k > 0; if q.k > 0: q.n.material_override.set_shader_parameter("open", q.k); loud = maxf(loud, q.k / (1. + p.distance_to(q.n.position)))
	if A.lamps.size() > 24 and p.distance_to(lamps_at) > 1.5: lamps_at = p; var L := _near(p, 24); for k in mats: _lamps(mats[k], L)          # a long room: the lamps that are near
	if slide: slide.position = home + X * smoothstep(0, 1, open) * (dw + .02)
func drop() -> void:                                                   ## out of memory again
	if probe: inside.probes.erase(probe)
	for s in screens: inside.unscreen(s)
	queue_free()
