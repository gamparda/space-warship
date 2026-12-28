class_name Crew extends Node3D
## The people aboard: small, with big heads (ship/crew.py). Everyone belongs to a room, knows the ways round its furniture and goes from one thing to do to the next;
## a few more walk the passages. When the alarm sounds they run to their posts. Only those that can be seen are moved.
const GRID := .25; const WALK := .536; const RUN := 1.89          ## how fast the feet go in the clips
## the colours of a department: overalls, trim
const DEPT := {bridge = ["24406e", "e8b04a"], engine = ["c0641e", "2b2d33"], medical = ["e6e8e4", "2f9a92"], science = ["4d3f86", "c9c4ea"], weapons = ["8c2f2a", "d8d2c0"], supply = ["b8892a", "33383f"], crew = ["3b6ea5", "ee9a3e"], galley = ["efece2", "c94f3d"]}
## who works where: department, how many
const STAFF := {bridge = ["bridge", 5], bridge_ca = ["bridge", 4], bridge_sn = ["bridge", 4], bridge_dd = ["bridge", 3], comms = ["bridge", 3], radar = ["bridge", 3], navcomp = ["bridge", 2], briefing = ["bridge", 3], captain = ["bridge", 0], ready = ["bridge", 0],
	reactor_ctl = ["engine", 3], reactor_dd = ["engine", 2], reactor_ca = ["engine", 3], reactor_sn = ["engine", 2], aux_reactor = ["engine", 2], switchgear = ["engine", 2], coolant = ["engine", 2], pumps = ["engine", 2], capacitors = ["engine", 2], warpcoil = ["engine", 2], warpfield = ["engine", 2], engine_ctl = ["engine", 3], flywheel = ["engine", 2], radiator = ["engine", 2], water = ["engine", 1], oxygen = ["engine", 1], waste = ["engine", 1], workshop = ["engine", 3], nano = ["engine", 2],
	medbay = ["medical", 3], surgery = ["medical", 2], decon = ["medical", 1], lab = ["science", 3], astronomy = ["science", 2], greenhouse = ["science", 2], dome = ["science", 2], sensors = ["science", 2], archive = ["science", 1], blackbox = ["science", 1], servers = ["science", 1],
	armory = ["weapons", 2], magazine = ["weapons", 2], missiles = ["weapons", 2], torpedoes = ["weapons", 2], turret = ["weapons", 2], lasers = ["weapons", 2], decoys = ["weapons", 2], gun_sn = ["weapons", 3], brig = ["weapons", 1], shell_lift = ["weapons", 1],
	cargo = ["supply", 3], stores = ["supply", 2], hangar = ["supply", 4], pantry = ["galley", 1], galley = ["galley", 3], laundry = ["supply", 1], suits = ["supply", 1], airlock = ["supply", 1], pods = ["supply", 1],
	mess = ["crew", 7], lounge = ["crew", 5], gym = ["crew", 4], crew1 = ["crew", 2], crew2 = ["crew", 2], officers = ["crew", 2], memorial = ["crew", 1], wc = ["crew", 0]}
const SKIN := ["f3cfb6", "e9b795", "d79c74", "b57a53", "8a5a3c", "5f3c28"]; const HAIR := ["2a1d17", "17151a", "5b3a24", "a8622c", "d8b06a", "6e6a68"]
const HELLO := ["함장님!", "안녕하십니까, 함장님!", "수고하십니다!", "이상 없습니다!", "좋은 하루입니다."]; const ALARM := ["전투 배치!", "꽉 잡으세요!", "제 자리로 갑니다!", "함장님, 조심하세요!"]
const WORDS := {mess = ["오늘 메뉴 괜찮은데요?", "한 그릇 더!", "같이 드시죠, 함장님."], galley = ["간 좀 봐 주세요.", "금방 됩니다!"], medbay = ["어디 아프세요?", "물 많이 드세요."], engine_ctl = ["엔진 상태 좋습니다."], reactor_ctl = ["노심 안정적입니다."], greenhouse = ["토마토가 익었어요."], astronomy = ["저 별 좀 보세요!"], gym = ["하나만… 더…!"], lab = ["만지시면 안 돼요!"], archive = ["쉿."]}
static var none := OS.has_environment("SHIP_NOCREW"); static var places := {}; static var scene: PackedScene; static var shader_m: ShaderMaterial; static var spot_m: ShaderMaterial; static var ready_ := 0
var K: Decks; var folk := {}; var nets := {}; var walkers: Array = []; var tick := 0.; var broken: Array = []; var alarm := false; var hush := 0.; var budget := 2; var took := {}; var last_hit := 0.; var spawn_t := 0.

class Person extends Node3D:
	var ap: AnimationPlayer; var body: Array = []; var props := {}; var home: Ways; var path: PackedVector2Array = []; var job := {}; var left := 0.; var clip := ""; var v := 0.; var yaw := 0.; var light := Vector4(0, 1, 0, .3); var light_to := light; var greeted := -99.; var bubble: Label3D; var say_t := 0.; var stuck := 0.; var rng := RandomNumberGenerator.new(); var cells: Array = []; var brace := 0.; var lit_t := 0.; var pace := 1.; var side := .5; var run := false; var out := false; var can: MeshInstance3D; var jet: GPUParticles3D; var kit: MeshInstance3D
	var gait: Gait; var glide := 0.; var from := Vector3.ZERO; var to := Vector3.ZERO; var y0 := 0.; var y1 := 0.
	func play(c: String, k := .22) -> void:
		if clip == c: return
		var o := clip; var at := ap.current_animation_position / maxf(ap.current_animation_length, .01) if ap.current_animation else 0.
		clip = c; ap.play(c, k); if k > 0. and c in ["walk", "run"]: ap.seek((at if o in ["walk", "run"] else .28) * ap.current_animation_length, false)          # the same foot goes on; from standing, one is already on its way
		if can: can.visible = c in ["press", "run", "walk", "idle"] and can.get_meta("on", false)
		_hold(c)
		if k == 0.: ap.seek(rng.randf() * ap.current_animation_length, true)
	func _hold(c: String) -> void:
		for q in props: props[q].visible = {wrench = "fix", cup = "drink", tablet = "tablet"}[q] == c
	func slide(a: Vector3, yaw_: float, secs: float) -> void: from = position; to = a; y0 = yaw; y1 = yaw_; glide = secs; set_meta("secs", secs)          ## onto a seat and off it
	func land() -> void:
		if glide > 0.: glide = 0.; position = to; yaw = y1; rotation.y = yaw
	func say(s: String) -> void:
		if bubble == null:
			bubble = Label3D.new(); bubble.font = load("res://fonts/NotoSansKR.ttf"); bubble.font_size = 44; bubble.pixel_size = .0016; bubble.outline_size = 14; bubble.outline_modulate = Color(.02, .03, .05, .85); bubble.billboard = BaseMaterial3D.BILLBOARD_ENABLED; bubble.position.y = 1.56; bubble.layers = Room.LAY; add_child(bubble)
		bubble.text = s; say_t = 2.8; bubble.visible = true

class Ways:          ## where one can walk in a room, and what there is to do
	var grid := AStarGrid2D.new(); var A := {}; var lo := Vector2.ZERO; var jobs: Array = []; var room: Array = []; var slug := ""; var node: Node3D; var T := Transform3D.IDENTITY; var people: Array = []; var extra: Array = []; var flee := 0.; var bad := false; var task := -1; var want := -1; var rng := RandomNumberGenerator.new()
	func id(p: Vector2) -> Vector2i: return Vector2i(((p - lo) / GRID).floor())
	func at(i: Vector2i) -> Vector2: return lo + (Vector2(i) + Vector2(.5, .5)) * GRID
	func ok(p: Vector2) -> bool: var i := id(p); return grid.is_in_boundsv(i) and not grid.is_point_solid(i)
	func near(p: Vector2, r := 3) -> Vector2:          ## the nearest place where one can stand
		if ok(p): return p
		var c := id(p); var best := Vector2.INF; var bd := 1e9
		for x in range(-r, r + 1): for y in range(-r, r + 1):
			var i := c + Vector2i(x, y); if grid.is_in_boundsv(i) and not grid.is_point_solid(i): var q := at(i); var d := q.distance_squared_to(p); if d < bd: bd = d; best = q
		return best
	func box(b: Array, m: float, solid: bool) -> void:
		var a := id(Vector2(b[0] - m, b[2] - m) + Vector2.ONE * GRID * .5); var c := id(Vector2(b[1] + m, b[3] + m) - Vector2.ONE * GRID * .5); grid.fill_solid_region(Rect2i(a, c - a + Vector2i.ONE).intersection(grid.region), solid)
	func setup(a: Dictionary, s: String) -> void:
		A = a; if A.lamps.size() and A.lamps[0] is Dictionary: A = A.duplicate(); A.lamps = _plain(A.lamps)
		var F: Array = A.floors.filter(func(f): return absf(f[4]) < .12 and absf(f[5]) < .12 and f[1] - f[0] > .8 and f[3] - f[2] > .3); lo = Vector2(1e9, 1e9); var hi := -lo
		for f in F: lo = lo.min(Vector2(f[0], f[2])); hi = hi.max(Vector2(f[1], f[3]))
		if F.is_empty(): return
		grid.region = Rect2i(Vector2i.ZERO, Vector2i(((hi - lo) / GRID).ceil())); grid.cell_size = Vector2(GRID, GRID); grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; grid.update(); grid.fill_solid_region(grid.region, true)
		for f in F: box(f, -.20, false)
		for b in A.blocks: if b.size() < 6 or b[4] < 1.3 and b[5] > .1: box(b, .16, true)
		for o in A.get("posts", []): box([o[0] - o[2], o[0] + o[2], o[1] - o[2], o[1] + o[2]], .14, true)
		if A.has("chair"):          # nobody stands before the captain's eyes
			var c := Vector2(A.chair[0], A.chair[2]); var d := Vector2(1, 0) if s == "bridge" else Vector2(0, 1); var e := c + d * 2.2; box([minf(c.x, e.x) - .45, maxf(c.x, e.x) + .45, minf(c.y, e.y) - .45, maxf(c.y, e.y) + .45], 0., true)
		# only what can be reached from the door
		var from := near(Vector2(0, 1.1), 8); if from == Vector2.INF: from = near((lo + hi) / 2, 30)
		if from == Vector2.INF: return
		var seen := {id(from): true}; var Q := [id(from)]
		while Q.size():
			var c: Vector2i = Q.pop_back()
			for d in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]: var e: Vector2i = c + d; if grid.is_in_boundsv(e) and not seen.has(e) and not grid.is_point_solid(e): seen[e] = true; Q.append(e)
		for x in grid.region.size.x: for y in grid.region.size.y: var i := Vector2i(x, y); if not seen.has(i): grid.set_point_solid(i)
		for i in seen: var p := at(i); if p.distance_to(Vector2(0, 0)) > 1.6: room.append(p)
		for q in A.get("screens", []):
			var n2 := Vector2(q.n[0], q.n[2]); if n2.length() < .5 or q.p[1] > 1.9: continue
			n2 = n2.normalized(); var p := near(Vector2(q.p[0], q.p[2]) + n2 * .62, 2); if p == Vector2.INF or p.distance_to(Vector2(q.p[0], q.p[2])) > 1.3 or jobs.any(func(j): return j.p.distance_to(p) < .7): continue
			jobs.append({p = p, yaw = atan2(q.p[0] - p.x, q.p[2] - p.y), clip = "press", post = true, y = 0., who = null})
		var W: Dictionary = Crew.plan().get(s, {})          # ship/crew_jobs.py read it off the model
		for q in W.get("works", []):
			var p := near(Vector2(q[0], q[1]), 1); if p != Vector2.INF and p.distance_to(Vector2(q[0], q[1])) < .3 and not jobs.any(func(j): return j.p.distance_to(p) < .8): jobs.append({p = p, yaw = deg_to_rad(q[2]), clip = "press", post = false, y = 0., who = null})
		for q in W.get("seats", []):          # x, height, z, where one looks, what one does there
			var c := Vector2(q[0], q[2]); var p := near(c, 4); if p == Vector2.INF: continue
			jobs.append({p = p, yaw = deg_to_rad(q[3]), clip = q[4], post = q[4] == "type", y = q[1] - .45, seat = c, who = null}); if q[4] == "type": jobs = jobs.filter(func(j): return j.has("seat") or j.p.distance_to(c) > .8)          # nobody stands in front of a chair
	static func _plain(L: Array) -> Array:          ## the great halls write their lamps down in another way: middle and length
		return L.map(func(q): return [q.p[0] - q.l * .35, q.p[1], q.p[2], q.p[0] + q.l * .35, q.p[1], q.p[2], .12, q.n[0], q.n[1], q.n[2]])
	func way(a: Vector2, b: Vector2) -> PackedVector2Array:
		a = near(a, 5); b = near(b, 5); if a == Vector2.INF or b == Vector2.INF: return PackedVector2Array()
		var L := grid.get_point_path(id(a), id(b)); var W := PackedVector2Array(); var k := 0
		for i in L.size(): L[i] += lo + Vector2(GRID, GRID) * .5
		while k < L.size() - 1:          # straight on as far as it goes
			var n := mini(L.size() - 1, k + 24)
			while n > k + 1 and not clear(L[k], L[n]): n -= 1
			W.append(L[n]); k = n
		return W
	func clear(a: Vector2, b: Vector2) -> bool:
		var n := ceili(a.distance_to(b) / .12); for i in range(1, n): if not ok(a.lerp(b, float(i) / n)): return false
		return true

# ------------------------------------------------------------------ making one
func _init(k: Decks) -> void: K = k
static func plan() -> Dictionary:
	if places.is_empty(): places = JSON.parse_string(FileAccess.get_file_as_string("res://models/crew_jobs.json"))
	return places
static func load_() -> bool:
	if scene: return true
	if ready_ == 0: ready_ = 1; ResourceLoader.load_threaded_request("res://models/crew.glb")
	if ResourceLoader.load_threaded_get_status("res://models/crew.glb") != ResourceLoader.THREAD_LOAD_LOADED: return false
	scene = ResourceLoader.load_threaded_get("res://models/crew.glb"); shader_m = ShaderMaterial.new(); shader_m.shader = load("res://shaders/crew.gdshader"); plan(); return true
func make(dept: String, rng: RandomNumberGenerator, into: Node3D) -> Person:
	var p := Person.new(); p.rng.seed = rng.randi(); var s: Node3D = scene.instantiate(); p.add_child(s); p.ap = s.find_children("*", "AnimationPlayer", true, false)[0]; p.ap.playback_default_blend_time = .2
	for a in p.ap.get_animation_list(): p.ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	_poses(p.ap)
	var h := "hair%d" % rng.randi_range(0, 3); var x := "cap" if dept == "bridge" and rng.randf() < .4 else "headset" if dept in ["bridge", "engine", "weapons"] and rng.randf() < .5 else ""; var c: Array = DEPT[dept]
	if x == "cap": h = "hair1" if h in ["hair0", "hair1"] else "hair3"          # a tuft or buns would come through the cap
	var L := {suit = c[0], trim = c[1], skin = SKIN[rng.randi() % SKIN.size()], hair = HAIR[rng.randi() % HAIR.size()]}; if L.skin in ["8a5a3c", "5f3c28"] and L.hair in ["d8b06a", "a8622c"]: L.hair = HAIR[0]
	for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		var n := String(m.name)
		if n in ["wrench", "cup", "tablet"]: p.props[n] = m; m.visible = false
		elif n != "crew" and n != h and n != x: m.free(); continue
		m.material_override = shader_m; m.layers = Room.LAY; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; p.body.append(m)
		for k in L: m.set_instance_shader_parameter(k, Color(L[k]))
	var g := MeshInstance3D.new(); var q := PlaneMesh.new(); q.size = Vector2(.62, .62); g.mesh = q; g.position.y = .012; g.layers = Room.LAY; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.material_override = _spot(); p.add_child(g)
	p.scale = Vector3.ONE * rng.randf_range(.94, 1.07); p.pace = rng.randf_range(1.25, 1.55); into.add_child(p); p.gait = Gait.new(); p.gait.setup(p, s.find_children("*", "Skeleton3D", true, false)[0]); return p
static func _spot() -> ShaderMaterial:                                 ## the shade under their feet
	if spot_m == null: spot_m = ShaderMaterial.new(); var s := Shader.new(); s.code = "shader_type spatial; render_mode unshaded, shadows_disabled; void fragment() { float r = length(UV - .5) * 2.; ALBEDO = vec3(0.); ALPHA = .62 * pow(clamp(1. - r, 0., 1.), 1.4); }"; spot_m.shader = s
	return spot_m

# ------------------------------------------------------------------ what they do
func begin(a: Dictionary, s: String, node: Node3D, t: Transform3D) -> void:   ## the ways round the furniture are worked out aside
	var n := Ways.new(); nets[s] = n; n.slug = s; n.node = node; n.T = t; n.A = a; n.rng.seed = hash(s + K.D.pre); n.task = WorkerThreadPool.add_task(n.setup.bind(a, s))
func settle(n: Ways) -> bool:                                          ## the people of a room, one a frame, each somewhere in the middle of something; true when all are there
	if n.task >= 0:
		if not WorkerThreadPool.is_task_completed(n.task): return false
		WorkerThreadPool.wait_for_task_completion(n.task); n.task = -1
	var w: Array = STAFF.get(n.slug, ["crew", 1])
	if n.want < 0: n.want = 0 if n.room.is_empty() else mini(ceili(w[1] * .5) if Gfx.lite else w[1], 1 + n.room.size() / 40)
	if n.people.size() >= n.want: return true
	var p := make(w[0], n.rng, n.node); p.home = n; n.people.append(p); _next(p); if p.path.size(): var q := p.path[-1]; p.position = Vector3(q.x, 0, q.y); p.path = []
	_arrive(p); p.land(); p.left *= p.rng.randf(); p.clip = ""; p.play(p.job.clip, 0.); p.yaw = p.job.yaw; p.rotation.y = p.yaw; return false
func _exit_tree() -> void: for s in nets: if nets[s].task >= 0: WorkerThreadPool.wait_for_task_completion(nets[s].task)
func _next(p: Person) -> void:
	if p.job.get("who") == p: p.job.who = null
	var n := p.home; var L: Array = n.jobs.filter(func(j): return j.who == null and (j.post or not alarm)); var here := Vector2(p.position.x, p.position.z)
	if p.job.has("seat"): _rise(p); here = p.job.p
	if L.size() and (alarm or p.rng.randf() < .72): p.job = L[p.rng.randi() % L.size()]; p.job.who = p
	else: var q: Vector2 = n.room[p.rng.randi() % n.room.size()]; p.job = {p = q, yaw = p.rng.randf() * TAU, clip = ["idle", "look", "tablet", "drink", "idle"][p.rng.randi() % 5] if not alarm else "idle", y = 0., post = false}
	if n.bad and n.people.find(p) < 2:          # something is broken: two of them see to it
		var B: Array = n.jobs.filter(func(j): return j.who == null and not j.has("seat")); if B.size(): p.job.who = null; p.job = B[p.rng.randi() % B.size()].duplicate(); p.job.clip = "fix"; p.job.who = null; p.job.post = true
	p.path = n.way(here, p.job.p); p.left = p.rng.randf_range(9., 26.); p.stuck = 0.
func _arrive(p: Person) -> void:
	p.path = []; p.v = 0.; p.ap.speed_scale = p.rng.randf_range(.9, 1.1); p.play(p.job.clip, .7 if p.job.has("seat") else .3)
	if p.job.has("seat"): p.slide(Vector3(p.job.seat.x, p.job.y, p.job.seat.y), p.job.yaw, .85)
static func _rise(p: Person) -> void:                                  ## up from a seat, before anything else
	if p.position.distance_to(Vector3(p.job.p.x, 0, p.job.p.y)) < .02: return
	p.play("idle", .6); p.ap.speed_scale = 1.; p.slide(Vector3(p.job.p.x, 0, p.job.p.y), p.yaw, .75)
func _walk(p: Person, dt: float, others: Array, me: Vector3) -> bool:  ## true at the end of the way
	if p.glide > 0.:
		p.glide -= dt; var k := 1. - maxf(p.glide, 0.) / float(p.get_meta("secs")); var e := smoothstep(0., 1., k); var down := p.to.y < p.from.y; p.position = p.from.lerp(p.to, e); p.position.y = lerpf(p.from.y, p.to.y, smoothstep(.3, 1., k) if down else smoothstep(0., .7, k)); p.yaw = lerp_angle(p.y0, p.y1, smoothstep(0., .6, k)); p.rotation.y = p.yaw; return false
	if p.path.is_empty(): return true
	var to := Vector3(p.path[0].x, p.position.y, p.path[0].y); var d := to - p.position; var l := d.length(); var run := alarm or p.run; var goal := (RUN if run else WALK) * p.pace * (.8 if run else 1.)
	if l < .06: p.path.remove_at(0); return p.path.is_empty()
	d /= l; var aside := Vector3.ZERO; var block := false
	for q in others:
		if q == p: continue
		var e: Vector3 = q.position - p.position; e.y = 0; var el := e.length(); if el < .8 and e.dot(d) > .25 * el: aside += _by(d, e, p); block = block or el < .4
	var g := me - p.position; var gy := absf(g.y); g.y = 0; if gy < 1.6 and g.length() < 1.1 and g.dot(d) > .3 * g.length(): aside += _by(d, g, p); block = block or g.length() < .5
	if aside != Vector3.ZERO:                                      # round whoever is in the way, if there is room; otherwise one waits a little
		var n := (d + aside.limit_length(1.4)).normalized(); var t := p.position + n * .3
		if p.home == null or p.home.ok(Vector2(t.x, t.z)): d = n; l = maxf(l, .1); goal *= .8
		elif block and p.stuck < 1.5: goal = 0.
	p.stuck = p.stuck + dt if goal == 0. else maxf(0., p.stuck - dt * .4); goal *= clampf(1.6 * Vector3(sin(p.yaw), 0, cos(p.yaw)).dot(d) - .1, .08, 1.)          # turns before going
	if p.path.size() == 1 and not run: goal = minf(goal, sqrt(2.4 * l) + .02)          # and slows down before standing still
	p.v = move_toward(p.v, goal, dt * (3.5 if goal > p.v else 5.)); var was := p.position; p.position += d * minf(l, p.v * dt)
	if p.home and not p.home.ok(Vector2(p.position.x, p.position.z)) and p.home.ok(Vector2(was.x, was.z)): p.position = was; p.path = p.home.way(Vector2(was.x, was.z), p.job.p); return p.path.is_empty()          # stepped aside too far: another way from here
	p.yaw = lerp_angle(p.yaw, atan2(d.x, d.z), 1 - exp(-dt * 9)); p.rotation.y = p.yaw
	p.play("idle" if p.v < .12 else "run" if run else "walk", .22 if p.v > .12 else .3); p.ap.speed_scale = 1. if p.v < .12 else p.v / (RUN if run else WALK) / p.scale.x; return false
static func _by(d: Vector3, e: Vector3, p: Person) -> Vector3:          ## to the side where the other one is not; to the right when straight ahead
	var r := Vector3(-d.z, 0, d.x); var k := r.dot(e); return r * (-1. if k > .08 else 1.) * (1.3 - minf(e.length(), 1.))
func _live(p: Person, dt: float, others: Array, me: Vector3, on: bool) -> void:   ## me: the captain, in the same axes as the person
	if p.say_t > 0.: p.say_t -= dt; p.bubble.modulate.a = clampf(p.say_t * 2., 0, 1); p.bubble.outline_modulate.a = p.bubble.modulate.a * .85; if p.say_t <= 0.: p.bubble.visible = false
	if not on: return
	if p.brace > 0.:
		p.brace -= dt; if not p.job.has("seat"): p.play("brace", .1); return
	var g := me - p.position; var gy := absf(g.y); g.y = 0; var near := g.length(); var side_ := angle_difference(p.yaw, atan2(g.x, g.z)); p.gait.look_to = clampf(side_, -1.1, 1.1) if near < 2.8 and near > .3 and gy < 1.4 and absf(side_) < 1.75 and p.clip in ["idle", "look", "walk", "sit", "wave", "salute", "drink"] else 0.; var seat: bool = p.job.has("seat") and p.path.is_empty()
	if near < 1.9 and K.since - p.greeted > 45. and hush <= 0. and p.home and absf(me.y - p.position.y) < 1.2:
		p.greeted = K.since; hush = 3.5; var W: Array = ALARM if alarm else (Harbour.TALK if K.inside.port else WORDS).get(p.home.slug, HELLO) if p.rng.randf() < .5 else HELLO; p.say(W[p.rng.randi() % W.size()])
		if not alarm and not seat: p.path = []; p.job = {p = Vector2(p.position.x, p.position.z), yaw = atan2(g.x, g.z), clip = "salute" if p.rng.randf() < .6 else "wave", y = 0., post = false} if p.job.get("who") != p else _free(p, g); p.left = 2.6; p.play(p.job.clip); p.ap.speed_scale = 1.
	if _walk(p, dt, others, me):
		if p.clip != p.job.clip: _arrive(p)
		if not seat: p.yaw = lerp_angle(p.yaw, p.job.yaw, 1 - exp(-dt * 7)); p.rotation.y = p.yaw
		p.left -= dt; if p.left <= 0. or alarm and not p.job.post and p.home.jobs.any(func(j): return j.post and j.who == null): _next(p)
func _free(p: Person, g: Vector3) -> Dictionary: p.job.who = null; return {p = Vector2(p.position.x, p.position.z), yaw = atan2(g.x, g.z), clip = "salute", y = 0., post = false}

# ------------------------------------------------------------------ light: what the lamps near by give at the height of the chest
func _light(p: Person, L: Array, k: float) -> void:
	var c := p.position + Vector3(0, .8, 0); var s := Vector3.ZERO; var a := 0.
	for l in L:
		var A0 := Vector3(l[0], l[1], l[2]); var B0 := Vector3(l[3], l[4], l[5]); var m := (A0 + B0) * .5 - c; if m.length_squared() > 60.: continue
		var q := Geometry3D.get_closest_point_to_segment(c, A0, B0) - c; var r2 := q.length_squared(); var e := A0.distance_to(B0); var u := q.lerp(m, .5).normalized(); var w: float = e * l[6] / (r2 + e * sqrt(r2) * .5 + .02) * clampf(-Vector3(l[7], l[8], l[9]).dot(u) * 1.2 + .05, 0., 1.); s += u * w; a += w
	s = p.get_parent().global_basis * s; p.light_to = Vector4(s.x, s.y, s.z, 0) * 1.15 * k; p.light_to.w = (.05 + a * .42) * k

# ------------------------------------------------------------------ every frame
func update(dt: float) -> void:
	if none or K.inside.hulk or not load_(): return
	var I: Interior = K.inside; hush -= dt; tick -= dt; var slow := tick <= 0.; if slow: tick = .2
	if slow: broken = K.faults().map(func(f): return K.fault_room(int(f[0])))
	budget = 2; alarm = I.alarm; var hit := I.jolt > last_hit + .25; last_hit = I.jolt
	for s in K.rooms:
		var r: Room = K.rooms[s]; if not r.ready_ or r.by_cell or not K.R.has(s) or r.A.is_empty(): continue
		if not nets.has(s) or nets[s].node != r:
			if not r.shown: continue
			if nets.has(s) and nets[s].task >= 0: WorkerThreadPool.wait_for_task_completion(nets[s].task)
			begin(r.A, s, r, r.origin)
	for s in nets.keys():
		if is_instance_valid(nets[s].node): continue
		if nets[s].task >= 0: WorkerThreadPool.wait_for_task_completion(nets[s].task)
		nets.erase(s)
	if I.halls: _hall("bridge", I)
	for s in nets: if not settle(nets[s]): break
	for s in nets:
		var n: Ways = nets[s]; var on: bool = n.node.is_visible_in_tree() and (not n.node is Room or n.node.shown); var me: Vector3 = n.T.affine_inverse() * I.pos; if I.seated: me.y += 50.
		var bad: bool = broken.has(s); n.flee = move_toward(n.flee, 0., dt); if K.burning(s): n.flee = 4.
		if clear.get(s, -1.) > K.since: n.flee = maxf(n.flee, 1.)
		for p: Person in n.people:
			if p.ap.active != on: p.ap.active = on
			p.gait.active = on and p.position.distance_to(me) < (5. if Gfx.lite else 12.)
			if not on: continue
			if hit: p.brace = p.rng.randf_range(.7, 1.5)
			if n.flee > 0.: _flee(p, dt, n, me)
			elif p.out: p.out = false; p.visible = true; p.run = false; p.position = Vector3(0, 0, .7); _next(p)
			else:
				if bad and not n.bad: p.left = 0.
				_live(p, dt, n.people + n.extra, me, true)
			if p.out: continue
			p.lit_t -= dt; if p.lit_t <= 0. and budget > 0: budget -= 1; p.lit_t = .25; _light(p, n.A.lamps, n.A.get("gain", 1.) * _lamps_of(n))
			_shine(p, dt)
		n.bad = bad
	_squads(dt, I, slow, hit); _walkers(dt, I, slow, hit)
func _lamps_of(n: Ways) -> float: return (n.node as Room).power if n.node is Room else 1.
func _shine(p: Person, dt: float) -> void:
	if p.light.is_equal_approx(p.light_to): return
	p.light = p.light.lerp(p.light_to, 1 - exp(-dt * 6)) if p.light.w != .3 else p.light_to; for m in p.body: m.set_instance_shader_parameter("lit", p.light)
func _hall(s: String, I: Interior) -> void:                            ## the great bridge of the 8 km ship is no room of the plan, but it has people too
	if nets.has(s) or not I.room_m.has(s): return
	begin(Interior.anchors(s), s, I.room_m[s], Transform3D.IDENTITY)

# ------------------------------------------------------------------ in the passages
func _walkers(dt: float, I: Interior, slow: bool, hit: bool) -> void:
	var k := K.deck; var r: Room = K.passage[k] if K.has_deck(k) else null; if r == null or not r.ready_ or K.bins[k].is_empty(): return
	var B: Dictionary = K.bins[k]; spawn_t -= dt
	for p: Person in walkers.duplicate():
		var c := K.cell_at(p.position); var on: bool = p.cells[0].z == k and K.lit.has(Vector3i(c.x, c.y, k)); p.visible = on; p.ap.active = on; p.gait.active = on and p.position.distance_to(I.pos) < (6. if Gfx.lite else 16.)
		if p.cells[0].z != k or p.position.distance_to(I.pos) > 46.: walkers.erase(p); p.queue_free(); continue
		if hit: p.brace = .9
		if p.brace > 0.: p.brace -= dt; p.play("brace", .1); continue
		if p.say_t > 0.: _live(p, dt, [], Vector3(0, 99, 0), false)
		if on and p.position.distance_to(I.pos) < 1.9 and K.since - p.greeted > 45. and hush <= 0. and not I.seated: p.greeted = K.since; hush = 3.5; var W: Array = ALARM if alarm else HELLO; p.say(W[p.rng.randi() % W.size()])
		if _walk(p, dt, walkers, I.pos): _onward(p, B, k)
		p.lit_t -= dt; if on and p.lit_t <= 0. and budget > 0: budget -= 1; p.lit_t = .25; _light(p, r._near(p.position - Vector3(0, K.D.y[k], 0), 8, 9.).map(func(l): return [l[0], l[1] + K.D.y[k], l[2], l[3], l[4] + K.D.y[k], l[5], l[6], l[7], l[8], l[9]]), r.A.get("gain", 1.))
		_shine(p, dt)
	if spawn_t > 0. or walkers.size() >= (2 if Gfx.lite else 8 if I.port else 5): return
	spawn_t = .7; var L: Array = B.keys().filter(func(c): return B[c].n != null and not K.lit.has(Vector3i(c.x, c.y, k)) and K._mid(Vector3i(c.x, c.y, k)).distance_to(I.pos) < 34. and _ways(B, k, c).size()); if L.is_empty(): return
	var g := RandomNumberGenerator.new(); g.randomize(); var c: Vector2i = L[g.randi() % L.size()]; var p := make(DEPT.keys()[g.randi() % DEPT.size()], g, self); p.cells = [Vector3i(c.x, c.y, k)]; p.position = K._mid(p.cells[0]); p.side = g.randf_range(.32, .55); p.home = null; walkers.append(p); p.visible = false; _onward(p, B, k)
func _ways(B: Dictionary, k: int, c: Vector2i) -> Array:               ## the passages next to this one that lead on
	var L := []
	for d in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
		var e: Vector2i = c + d; if not B.has(e) or B[e].n == null: continue
		var q := (K._mid(Vector3i(c.x, c.y, k)) + K._mid(Vector3i(e.x, e.y, k))) * .5; if (B[c].floors + B[e].floors).any(func(f): return q.x > f[0] - .02 and q.x < f[1] + .02 and q.z > f[2] - .02 and q.z < f[3] + .02) and not (B[c].blocks + B[e].blocks).any(func(b): return q.x > b[0] - .3 and q.x < b[1] + .3 and q.z > b[2] - .3 and q.z < b[3] + .3): L.append(e)
	return L
func _onward(p: Person, B: Dictionary, k: int) -> void:
	var c := Vector2i(p.cells[-1].x, p.cells[-1].y); var was := Vector2i(p.cells[-2].x, p.cells[-2].y) if p.cells.size() > 1 else Vector2i(-9, -9); var L := _ways(B, k, c); var F: Array = L.filter(func(e): return e != was); if F.size(): L = F
	if L.is_empty(): return
	var e: Vector2i = L[p.rng.randi() % L.size()]; p.cells.append(Vector3i(e.x, e.y, k)); if p.cells.size() > 3: p.cells.pop_front()
	var q := K._mid(Vector3i(e.x, e.y, k)); var w := Vector2(e - c); var right := Vector2(-w.y, w.x) * p.side; p.path = PackedVector2Array([Vector2(q.x, q.z) + right])          # everybody keeps to the right
func stops(q: Vector3, now: Vector3) -> bool:                          ## nobody walks through anybody, but one always gets away
	for s in nets:
		var n: Ways = nets[s]; if not is_instance_valid(n.node): continue
		if s != K.place and not (n.node is Room and n.node.open > .7): continue
		if K.blaze.has(3) and n.node == K.blaze[3].room:          # nor into a fire
			var f: Vector3 = n.T.affine_inverse() * q; var g: Vector3 = n.T.affine_inverse() * now; if K.blaze[3].in_fire(Vector2(f.x, f.z)) and not K.blaze[3].in_fire(Vector2(g.x, g.z)): return true
		for p: Person in n.people + n.extra: var c: Vector3 = n.T * p.position; if not p.out and absf(c.y - now.y) < 1. and Vector2(c.x - q.x, c.z - q.z).length() < .42 and Vector2(c.x - q.x, c.z - q.z).length() < Vector2(c.x - now.x, c.z - now.z).length(): return true
	return false

# ------------------------------------------------------------------ repair parties (Decks.parties): they run to where something is broken, in sight all the way, and work there
const HANDS := ["불이야! 물러서세요!", "소화기 이쪽!", "거의 다 잡았습니다!", "함장님, 연기 조심하세요!"]; const TOOLS := ["금방 고칩니다!", "렌치 좀!", "거의 됐습니다.", "여긴 맡겨 주세요."]; const SORE := ["괜찮습니다… 조금만요.", "팔을 데였어요.", "의무실 가면 돼요."]
var squads: Array = []; var clear := {}; static var can_mesh: ArrayMesh; static var kit_mesh: ArrayMesh
static func _solid(st: SurfaceTool, m: Mesh, t: Transform3D, part: int) -> void:     ## one piece in the colours of the crew's surface
	var a: Array = m.surface_get_arrays(0); var V: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var N: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	for i in a[Mesh.ARRAY_INDEX]: st.set_color(Color((part + .5) / 8., .9, 0)); st.set_normal((t.basis * N[i]).normalized()); st.add_vertex(t * V[i])
static func _tube(r0: float, r1: float, h: float) -> CylinderMesh: var c := CylinderMesh.new(); c.top_radius = r1; c.bottom_radius = r0; c.height = h; c.radial_segments = 16; c.rings = 1; return c
static func bottle() -> ArrayMesh:                                     ## a fire extinguisher, its horn to +z
	if can_mesh: return can_mesh
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var I := Basis.IDENTITY; var s := SphereMesh.new(); s.radius = .052; s.height = .104; s.radial_segments = 16; s.rings = 8
	_solid(st, _tube(.052, .052, .23), Transform3D(I, Vector3(0, .115, 0)), 0); _solid(st, s, Transform3D(I, Vector3(0, .23, 0)), 0); _solid(st, _tube(.0535, .0535, .05), Transform3D(I, Vector3(0, .13, 0)), 1); _solid(st, _tube(.054, .05, .012), Transform3D(I, Vector3(0, .004, 0)), 2)
	_solid(st, _tube(.018, .015, .05), Transform3D(I, Vector3(0, .295, 0)), 2); var b := BoxMesh.new(); b.size = Vector3(.018, .010, .09); _solid(st, b, Transform3D(Basis(Vector3.RIGHT, .18), Vector3(0, .33, -.02)), 2); _solid(st, b, Transform3D(Basis(Vector3.RIGHT, -.12), Vector3(0, .312, -.02)), 2)
	var P := [Vector3(0, .30, .015), Vector3(.03, .315, .05), Vector3(.045, .30, .09), Vector3(.035, .275, .13), Vector3(.015, .262, .17)]
	for i in 4: var d: Vector3 = P[i + 1] - P[i]; _solid(st, _tube(.009, .009, d.length() * 1.15), Transform3D(Basis(Quaternion(Vector3.UP, d.normalized())), (P[i] + P[i + 1]) * .5), 2)
	_solid(st, _tube(.010, .030, .10), Transform3D(Basis(Vector3.RIGHT, PI / 2 + .08), Vector3(.012, .256, .215)), 2); can_mesh = st.commit(); return can_mesh
static func toolbox() -> ArrayMesh:
	if kit_mesh: return kit_mesh
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var b := BoxMesh.new(); b.size = Vector3(.30, .12, .15); _solid(st, b, Transform3D(Basis.IDENTITY, Vector3(0, .07, 0)), 0); b.size = Vector3(.305, .02, .155); _solid(st, b, Transform3D(Basis.IDENTITY, Vector3(0, .135, 0)), 2)
	b.size = Vector3(.30, .10, .012); _solid(st, b, Transform3D(Basis(Vector3.RIGHT, -.5), Vector3(0, .185, -.10)), 0); b.size = Vector3(.018, .05, .018); for x in [-.07, .07]: _solid(st, b, Transform3D(Basis.IDENTITY, Vector3(x, .165, .02)), 1)
	b.size = Vector3(.16, .016, .018); _solid(st, b, Transform3D(Basis.IDENTITY, Vector3(0, .19, .02)), 1); for x in [-.08, .08]: b.size = Vector3(.03, .035, .012); _solid(st, b, Transform3D(Basis.IDENTITY, Vector3(x, .115, .08)), 6)
	kit_mesh = st.commit(); return kit_mesh
static func _poses(ap: AnimationPlayer) -> void:                       ## two more poses made from those of the file: on the floor with a hurt arm, and leaning into the hose
	var L := ap.get_animation_library(ap.get_animation_library_list()[0]); if L.has_animation("hurt"): return
	var h: Animation = L.get_animation("sit").duplicate(true); var s: Animation = L.get_animation("press").duplicate(true)
	for t in h.get_track_count():
		var b := String(h.track_get_path(t).get_concatenated_subnames()); if h.track_get_type(t) == Animation.TYPE_POSITION_3D: _still(h, t, Vector3(0, .135, 0)); continue
		match b:
			"thigh.L": _still(h, t, Quaternion(Vector3.RIGHT, deg_to_rad(82.)) * Quaternion(Vector3.UP, .22) * Quaternion(Vector3.RIGHT, 0.)); h.track_set_key_value(0, 0, h.track_get_key_value(0, 0))
			"thigh.R": _still(h, t, Quaternion(Vector3.RIGHT, deg_to_rad(118.)))
			"shin.L": _still(h, t, Quaternion(Vector3.RIGHT, .08))
			"shin.R": _still(h, t, Quaternion(Vector3.RIGHT, 1.15))
			"foot.L", "foot.R": _still(h, t, Quaternion(Vector3.RIGHT, -.95))
			"hips": _still(h, t, Quaternion(Vector3.RIGHT, -.22))
			"head": for k in h.track_get_key_count(t): h.track_set_key_value(t, k, Quaternion(Vector3.RIGHT, .30 + .05 * sin(TAU * h.track_get_key_time(t, k) / h.length)) * Quaternion(Vector3.UP, .18 * sin(TAU * h.track_get_key_time(t, k) / h.length)))
	L.add_animation("hurt", h)
	for t in s.get_track_count():
		var b := String(s.track_get_path(t).get_concatenated_subnames()); if s.track_get_type(t) != Animation.TYPE_ROTATION_3D: continue
		if b == "chest": for k in s.track_get_key_count(t): s.track_set_key_value(t, k, Quaternion(Vector3.UP, .20 * sin(TAU * s.track_get_key_time(t, k) / s.length)) * Quaternion(Vector3.RIGHT, .10))
		elif b.begins_with("arm") or b.begins_with("fore") or b.begins_with("hand"): _still(s, t, s.track_get_key_value(t, 0))
	L.add_animation("spray", s)
static func _still(a: Animation, t: int, v) -> void: for k in a.track_get_key_count(t): a.track_set_key_value(t, k, v)
func within(s: String) -> int:                                         ## how many are in a room
	if not nets.has(s): return 0
	var n: Ways = nets[s]; return n.people.filter(func(p): return not p.out).size() + n.extra.filter(func(p): return p.position.z > .2).size()
func at_door(s: String) -> bool:                                       ## somebody of ours goes through just now
	var D: Vector3 = K.R[s].D
	for q in squads: for p in q.men: if p.is_inside_tree() and p.run and (p.global_position if p.home == null else p.home.T * p.position).distance_to(D) < 1.25: return true
	return nets.has(s) and nets[s].flee > 0. and nets[s].people.any(func(p): return not p.out and p.position.z < 1.5)
func _flee(p: Person, dt: float, n: Ways, me: Vector3) -> void:        ## out of a room that burns
	if p.out: return
	if K.blaze.has(3) and n.node == K.blaze[3].room and K.blaze[3].heat > .45 and not n.node.shown: _gone(p); return
	if not p.run:
		p.run = true; if p.job.get("who") == p: p.job.who = null
		var here := Vector2(p.position.x, p.position.z); if p.job.has("seat"): here = p.job.p; _rise(p)
		p.job = {p = Vector2(0, .4), yaw = PI, clip = "run", y = 0., post = true}; p.path = n.way(here, Vector2(0, 1.0)); p.path.append(Vector2(0, .3)); p.stuck = 0.; if p.rng.randf() < .5: p.say(["불이야!", "다들 나가요!", "이쪽으로!"][p.rng.randi() % 3])
	if p.say_t > 0.: _live(p, dt, [], me, false)
	if p.position.z < .45 or _walk(p, dt, n.people, me) or p.stuck > 3.: _gone(p)
static func _gone(p: Person) -> void: p.out = true; p.visible = false; p.path = []; p.run = false

func _post() -> String:
	for s in ["workshop", "stores", "engine_ctl", K.D.reactor]: if K.R.has(s) and s != K.fault_room(3): return s
	return ""
func _make_man(q: Dictionary, i: int) -> Person:
	var g := RandomNumberGenerator.new(); g.seed = hash(q.no * 10 + i) + 5; var p := make("engine", g, self); p.visible = false; p.home = null; p.set_meta("i", i); p.pace = 1.45 + .08 * i
	for m in p.body: m.set_instance_shader_parameter("suit", Color("d9a514")); m.set_instance_shader_parameter("trim", Color("c8d0d4"))          # yellow coats: one tells them from the others at once
	var sk: Skeleton3D = p.find_children("*", "Skeleton3D", true, false)[0]
	var put := func(m: Mesh, c: String, into: Node3D) -> MeshInstance3D: var n := MeshInstance3D.new(); n.mesh = m; n.material_override = shader_m; n.layers = Room.LAY; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.set_instance_shader_parameter("suit", Color(c)); n.set_instance_shader_parameter("trim", Color("d9d4c4")); n.visible = false; into.add_child(n); p.body.append(n); return n
	var b := BoneAttachment3D.new(); b.bone_name = "chest"; sk.add_child(b); p.can = put.call(bottle(), "b3160f", b); p.can.position = Vector3(-.02, -.22, .20); p.kit = put.call(toolbox(), "2c5f9e", p); p.kit.position = Vector3(.42, 0, .12); p.kit.rotation.y = .5
	p.jet = K.inside._puff(Vector3.ZERO, Color(.92, .94, .96, .26), 18 if Gfx.lean else 40, .75, Vector3(0, .02, 1), 4.6, .24, false); p.jet.reparent(p, false); p.jet.layers = Room.LAY; p.jet.position = Vector3(0, .66, .52); p.jet.process_material.spread = 8.; p.jet.process_material.initial_velocity_min = 3.4; p.jet.process_material.damping_min = 2.; p.jet.process_material.damping_max = 3.
	return p
func _squads(dt: float, I: Interior, slow: bool, hit: bool) -> void:
	if slow:
		var L := K.parties(); while squads.size() > L.size(): var q: Dictionary = squads.pop_back(); for p in q.men: _part(p); p.queue_free()
		while squads.size() < L.size(): squads.append({no = squads.size(), state = -1, slug = "", men = [], since = 0., told = 0.})
		for i in L.size():
			var q: Dictionary = squads[i]; var st := int(L[i][0]); var s: String = K.fault_room(int(L[i][1])) if L[i][1] >= 0 and L[i][1] < Decks.FAULT.size() else ""
			if st == 0 or s == "": s = _post()
			if st == 3:
				if q.state != 3: q.since = K.since; q.where = s if L[i][1] >= 0 else q.slug
				s = "medbay" if K.R.has("medbay") and K.since - q.since > 12. and not _watched(q.where) else q.where
			q.secs = float(L[i][2]); if st != q.state or s != q.slug: q.state = st; q.slug = s; q.kind = int(L[i][1]); for p in q.men: p.set_meta("set", false)
	for q in squads:
		var near: bool = q.slug != "" and K.R.has(q.slug) and (K.R[q.slug].deck == K.deck or q.slug == K.place); var n: Ways = nets.get(q.slug); var ok: bool = n != null and is_instance_valid(n.node) and n.task < 0 and n.room.size() > 0
		if q.men.is_empty() and near: q.men.append(_make_man(q, 0))
		elif near and q.men.size() < (1 if Gfx.lite else 2): q.men.append(_make_man(q, q.men.size()))
		for p: Person in q.men:
			if p.home != null and not is_instance_valid(p.home.node): continue
			_man(p, q, n if ok else null, near, dt, I, hit)
func _watched(s: String) -> bool: return s == K.place or K.rooms.has(s) and K.rooms[s].ready_ and K.rooms[s].shown
func _part(p: Person) -> void:                                         ## out of the room's list and into the passages
	if p.home: p.home.extra.erase(p)
	p.home = null; if p.get_parent() != self: p.reparent(self)
	p.job = {}
func _enter(p: Person, n: Ways, at: Vector2) -> void:
	p.glide = 0.; _part(p); p.home = n; n.extra.append(p); p.reparent(n.node, false); p.position = Vector3(at.x, 0, at.y); p.path = []
func _task(p: Person, q: Dictionary, n: Ways) -> Dictionary:           ## where one of a party stands, and what he does there
	var i: int = p.get_meta("i") + q.no * 2; var fire: RoomFire = K.blaze.get(3) if q.kind == 3 and K.blaze.has(3) else null
	if q.state == 3:                                                     # by the wall
		var W := n.room.filter(func(c): return [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN].any(func(d): return not n.ok(c + d * GRID)) and (fire == null or not fire.in_fire(c, 1.6))); if W.is_empty(): W = n.room
		W.sort_custom(func(a, b): return absf(a.length() - 2.4) < absf(b.length() - 2.4)); var c: Vector2 = W[mini(i * 4, W.size() - 1)]; var d := Vector2.ZERO; for e in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]: if not n.ok(c + e * GRID): d -= e
		if d == Vector2.ZERO: d = Vector2(0, -1)
		return {p = c, yaw = atan2(d.x, d.y), clip = "hurt" if p.get_meta("i") == 0 else "look", y = 0., post = true}
	if q.state == 0: var c: Vector2 = n.room[(i * 37 + 11) % n.room.size()]; return {p = c, yaw = p.rng.randf() * TAU, clip = ["tablet", "idle", "look", "drink"][i % 4], y = 0., post = true}
	if fire:
		var L: Array = n.room.filter(func(c): return not fire.in_fire(c, 1.0) and not fire.cells.any(func(e): return e.p.distance_to(c) < 1.25)); if L.is_empty(): L = n.room
		var aim_: Vector2 = fire.cells[mini(i, fire.cells.size() - 1)].p; var taken := n.extra.filter(func(e): return e != p and e.job.has("p")).map(func(e): return e.job.p); L = L.filter(func(c): return not taken.any(func(e): return e.distance_to(c) < .9))
		var best: Vector2 = n.room[0]; var bd := 1e9; for c in L: var d: float = absf(c.distance_to(aim_) - 1.9) + c.y * .12; if d < bd: bd = d; best = c
		return {p = best, yaw = atan2(aim_.x - best.x, aim_.y - best.y), clip = "spray", y = 0., post = true}
	var J: Array = n.jobs.filter(func(j): return not j.has("seat") and j.who == null); if J.size(): var j: Dictionary = J[i % J.size()]; return {p = j.p, yaw = j.yaw, clip = "fix", y = 0., post = true}
	var c: Vector2 = n.room[(i * 29 + 7) % n.room.size()]; return {p = c, yaw = 0., clip = "fix", y = 0., post = true}
func _man(p: Person, q: Dictionary, n: Ways, near: bool, dt: float, I: Interior, hit: bool) -> void:
	p.run = q.state in [1, 2] and p.path.size() > 0 or p.home == null
	var fire: bool = q.kind == 3 and q.state in [1, 2]; p.can.set_meta("on", fire); p.can.visible = fire; p.kit.visible = p.clip == "fix"
	if p.say_t > 0.: _live(p, dt, [], Vector3(0, 99, 0), false)
	if p.home:                                                           # in a room
		var h := p.home; var on: bool = h.node.shown if h.node is Room else h.node.visible; p.visible = true; p.ap.active = on
		if h.slug != q.slug or clear.get(h.slug, -1.) > K.since:           # and wanted elsewhere
			if not on or not K.has_deck(K.R[h.slug].deck): _part(p); p.visible = false; p.set_meta("set", false); return
			if not p.get_meta("leave", false): p.set_meta("leave", true); p.set_meta("set", false); p.job = {p = Vector2(0, .4), yaw = PI, clip = "run", y = 0., post = true}; p.path = h.way(Vector2(p.position.x, p.position.z), Vector2(0, 1.0)); p.path.append(Vector2(0, .1)); p.stuck = 0.
			p.run = true; p.jet.emitting = false
			if p.position.z < .3 or _walk(p, dt, [], h.T.affine_inverse() * I.pos) or p.stuck > 3.: var w: Vector3 = h.T * Vector3(0, 0, -.3); p.set_meta("leave", false); _part(p); p.position = w; p.cells = [Vector3i(K.R[h.slug].c.x, K.R[h.slug].c.y, K.R[h.slug].deck)]; p.path = []; p.visible = K.passage[K.deck] != null
			_dress(p, dt, h); return
		p.set_meta("leave", false)
		if not p.get_meta("set", false): p.set_meta("set", true); p.job = _task(p, q, h); p.path = h.way(Vector2(p.position.x, p.position.z), p.job.p); p.stuck = 0.; p.left = p.rng.randf_range(4., 9.); p.run = true
		if on:
			var me: Vector3 = h.T.affine_inverse() * I.pos; if hit and p.job.clip != "hurt": p.brace = p.rng.randf_range(.5, 1.)
			if p.brace > 0.: p.brace -= dt; p.play("brace", .1)
			elif _walk(p, dt, h.people + h.extra, me):
				if p.clip != p.job.clip: p.play(p.job.clip); p.ap.speed_scale = 1.; p.position.y = 0.
				p.yaw = lerp_angle(p.yaw, p.job.yaw, 1 - exp(-dt * 7)); p.rotation.y = p.yaw; p.left -= dt
				if p.left <= 0.: p.left = p.rng.randf_range(7., 14.); if hush <= 0. and me.distance_to(p.position) < 5. and q.state > 0: hush = 3.; var W: Array = SORE if p.clip == "hurt" else HANDS if fire else TOOLS; if q.state != 3 or p.clip == "hurt": p.say(W[p.rng.randi() % W.size()])
			_dress(p, dt, h)
		var jet: bool = on and p.clip == "spray"; if p.jet.emitting != jet: p.jet.emitting = jet; if jet and h.slug == K.place: I.main.sfx.play("hiss", -14, 1.4)
		return
	p.jet.emitting = false; if q.slug == "" or not K.R.has(q.slug): p.visible = false; return
	var r: Dictionary = K.R[q.slug]
	if not p.visible or p.cells.is_empty() or p.cells[0].z != K.deck:      # nowhere in sight: along the passage if one would see it, else there at once
		p.visible = false
		if near and n and q.state != 1 and (K.place != "deck" or q.state == 0):
			_enter(p, n, Vector2(0, 1.2)); p.job = _task(p, q, n); p.position = Vector3(p.job.p.x, 0, p.job.p.y); p.set_meta("set", true); p.play(p.job.clip, 0.); p.yaw = p.job.yaw; p.rotation.y = p.yaw
			return
		if r.deck == K.deck and q.state in [1, 2] and K.place != "duct": _set_out(p, r)
		return
	# on the way along the passage
	if hit: p.brace = .6
	if p.brace > 0.: p.brace -= dt; p.play("brace", .1); return
	p.run = true; p.ap.active = true; var c := K.cell_at(p.position); var B: Dictionary = K.bins[K.deck]
	if p.path.is_empty(): _lead(p, r, B)
	if _walk(p, dt, walkers, I.pos): p.path = []
	if p.position.distance_to(r.D) < 1.5 and K.rooms.has(q.slug) and (K.rooms[q.slug].open > .55 or not K.rooms[q.slug].ready_):
		if n: _enter(p, n, Vector2(p.get_meta("i") * .3 - .15, .35)); p.set_meta("set", false)
		elif p.position.distance_to(r.D) < .8: p.visible = false; p.cells = []
		return
	var pass_: Room = K.passage[K.deck]; p.lit_t -= dt; if p.lit_t <= 0. and budget > 0 and pass_ and pass_.ready_: budget -= 1; p.lit_t = .25; _light(p, pass_._near(p.position - Vector3(0, K.D.y[K.deck], 0), 8, 9.).map(func(l): return [l[0], l[1] + K.D.y[K.deck], l[2], l[3], l[4] + K.D.y[K.deck], l[5], l[6], l[7], l[8], l[9]]), pass_.A.get("gain", 1.))
	_shine(p, dt); if not K.lit.has(Vector3i(c.x, c.y, K.deck)) and p.position.distance_to(I.pos) > 46.: p.visible = false
func _dress(p: Person, dt: float, n: Ways) -> void:
	p.lit_t -= dt; if p.lit_t <= 0. and budget > 0: budget -= 1; p.lit_t = .25; _light(p, n.A.lamps, n.A.get("gain", 1.) * _lamps_of(n))
	_shine(p, dt)
func _tree(r: Dictionary) -> Dictionary:                                ## from every place of the passages the next step to a door
	var B: Dictionary = K.bins[r.deck]; var came := {r.c: r.c}; var Q := [r.c]
	while Q.size(): var c: Vector2i = Q.pop_front(); for e in _ways(B, r.deck, c): if not came.has(e): came[e] = c; Q.append(e)
	return came
var trees := {}
func _next_cell(r: Dictionary, c: Vector2i) -> Vector2i:
	if not trees.has(r.slug): trees[r.slug] = _tree(r)
	return trees[r.slug].get(c, r.c)
func _set_out(p: Person, r: Dictionary) -> void:                       ## he comes round the next corner
	if K.passage[K.deck] == null or not K.passage[K.deck].ready_ or K.bins[K.deck].is_empty(): return
	_next_cell(r, r.c); var best := Vector2i(-99, 0); var bd := 1e9
	for c in trees[r.slug]:
		if c == r.c or K.bins[K.deck][c].n == null: continue
		var d: float = absf(K._mid(Vector3i(c.x, c.y, K.deck)).distance_to(r.D) - 13.) + (30. if K.lit.has(Vector3i(c.x, c.y, K.deck)) else 0.); if d < bd: bd = d; best = c
	if best.x == -99: return
	p.cells = [Vector3i(best.x, best.y, K.deck)]; p.position = K._mid(p.cells[0]) + Vector3(.35 - .7 * p.get_meta("i"), 0, .3 * p.get_meta("i")); p.path = []; p.visible = true; p.stuck = 0.; p.brace = 0.
func _lead(p: Person, r: Dictionary, _B: Dictionary) -> void:
	var c := K.cell_at(p.position); if not trees.has(r.slug): _next_cell(r, c)
	if not trees[r.slug].has(c): c = Vector2i(p.cells[-1].x, p.cells[-1].y)
	if c == r.c: p.path = PackedVector2Array([Vector2(r.D.x, r.D.z)]); return
	var e := _next_cell(r, c); var q := K._mid(Vector3i(e.x, e.y, K.deck)); var w := Vector2(e - c); p.cells = [Vector3i(e.x, e.y, K.deck)]; p.path = PackedVector2Array([Vector2(q.x, q.z) + Vector2(-w.y, w.x) * (.18 + .3 * p.get_meta("i"))])
