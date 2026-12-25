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
	var ap: AnimationPlayer; var body: Array = []; var props := {}; var home: Ways; var path: PackedVector2Array = []; var job := {}; var left := 0.; var clip := ""; var v := 0.; var yaw := 0.; var light := Vector4(0, 1, 0, .3); var light_to := light; var greeted := -99.; var bubble: Label3D; var say_t := 0.; var stuck := 0.; var rng := RandomNumberGenerator.new(); var cells: Array = []; var brace := 0.; var lit_t := 0.; var pace := 1.; var side := .5
	func play(c: String, k := .22) -> void:
		if clip == c: return
		clip = c; ap.play(c, k); if k == 0.: ap.seek(rng.randf() * ap.current_animation_length, true)
		for q in props: props[q].visible = {wrench = "fix", cup = "drink", tablet = "tablet"}[q] == c
	func say(s: String) -> void:
		if bubble == null:
			bubble = Label3D.new(); bubble.font = load("res://fonts/NotoSansKR.ttf"); bubble.font_size = 44; bubble.pixel_size = .0016; bubble.outline_size = 14; bubble.outline_modulate = Color(.02, .03, .05, .85); bubble.billboard = BaseMaterial3D.BILLBOARD_ENABLED; bubble.position.y = 1.56; bubble.layers = Room.LAY; add_child(bubble)
		bubble.text = s; say_t = 2.8; bubble.visible = true

class Ways:          ## where one can walk in a room, and what there is to do
	var grid := AStarGrid2D.new(); var A := {}; var lo := Vector2.ZERO; var jobs: Array = []; var room: Array = []; var slug := ""; var node: Node3D; var T := Transform3D.IDENTITY; var people: Array = []; var bad := false; var task := -1; var want := -1; var rng := RandomNumberGenerator.new()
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
	p.scale = Vector3.ONE * rng.randf_range(.94, 1.07); p.pace = rng.randf_range(1.25, 1.55); into.add_child(p); return p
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
	_arrive(p); p.left *= p.rng.randf(); p.play(p.clip, 0.); p.yaw = p.job.yaw; p.rotation.y = p.yaw; return false
func _exit_tree() -> void: for s in nets: if nets[s].task >= 0: WorkerThreadPool.wait_for_task_completion(nets[s].task)
func _next(p: Person) -> void:
	if p.job.get("who") == p: p.job.who = null
	var n := p.home; var L: Array = n.jobs.filter(func(j): return j.who == null and (j.post or not alarm)); var here := Vector2(p.position.x, p.position.z)
	if p.job.has("seat"): here = p.job.p; p.position = Vector3(here.x, 0, here.y)
	if L.size() and (alarm or p.rng.randf() < .72): p.job = L[p.rng.randi() % L.size()]; p.job.who = p
	else: var q: Vector2 = n.room[p.rng.randi() % n.room.size()]; p.job = {p = q, yaw = p.rng.randf() * TAU, clip = ["idle", "look", "tablet", "drink", "idle"][p.rng.randi() % 5] if not alarm else "idle", y = 0., post = false}
	if n.bad and n.people.find(p) < 2:          # something is broken: two of them see to it
		var B: Array = n.jobs.filter(func(j): return j.who == null and not j.has("seat")); if B.size(): p.job.who = null; p.job = B[p.rng.randi() % B.size()].duplicate(); p.job.clip = "fix"; p.job.who = null; p.job.post = true
	p.path = n.way(here, p.job.p); p.left = p.rng.randf_range(9., 26.); p.stuck = 0.
func _arrive(p: Person) -> void:
	p.path = []; p.v = 0.; p.ap.speed_scale = p.rng.randf_range(.9, 1.1); p.play(p.job.clip)
	if p.job.has("seat"): p.position = Vector3(p.job.seat.x, p.job.y, p.job.seat.y); p.rotation.y = p.job.yaw; p.yaw = p.job.yaw
func _walk(p: Person, dt: float, others: Array, me: Vector3) -> bool:  ## true at the end of the way
	if p.path.is_empty(): return true
	var to := Vector3(p.path[0].x, p.position.y, p.path[0].y); var d := to - p.position; var l := d.length(); var run := alarm; var goal := (RUN if run else WALK) * p.pace * (.8 if run else 1.)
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
	p.stuck = p.stuck + dt if goal == 0. else maxf(0., p.stuck - dt * .4); p.v = move_toward(p.v, goal, dt * 3.5); var was := p.position; p.position += d * minf(l, p.v * dt)
	if p.home and not p.home.ok(Vector2(p.position.x, p.position.z)) and p.home.ok(Vector2(was.x, was.z)): p.position = was; p.path = p.home.way(Vector2(was.x, was.z), p.job.p); return p.path.is_empty()          # stepped aside too far: another way from here
	p.yaw = lerp_angle(p.yaw, atan2(d.x, d.z), 1 - exp(-dt * 9)); p.rotation.y = p.yaw
	p.play("idle" if p.v < .12 else "run" if run else "walk"); p.ap.speed_scale = 1. if p.v < .12 else p.v / (RUN if run else WALK) / p.scale.x; return false
static func _by(d: Vector3, e: Vector3, p: Person) -> Vector3:          ## to the side where the other one is not; to the right when straight ahead
	var r := Vector3(-d.z, 0, d.x); var k := r.dot(e); return r * (-1. if k > .08 else 1.) * (1.3 - minf(e.length(), 1.))
func _live(p: Person, dt: float, others: Array, me: Vector3, on: bool) -> void:   ## me: the captain, in the same axes as the person
	if p.say_t > 0.: p.say_t -= dt; p.bubble.modulate.a = clampf(p.say_t * 2., 0, 1); p.bubble.outline_modulate.a = p.bubble.modulate.a * .85; if p.say_t <= 0.: p.bubble.visible = false
	if not on: return
	if p.brace > 0.:
		p.brace -= dt; if not p.job.has("seat"): p.play("brace", .1); return
	var g := me - p.position; g.y = 0; var near := g.length(); var seat: bool = p.job.has("seat") and p.path.is_empty()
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
		var bad: bool = broken.has(s)
		for p: Person in n.people:
			if p.ap.active != on: p.ap.active = on
			if not on: continue
			if hit: p.brace = p.rng.randf_range(.7, 1.5)
			if bad and not n.bad: p.left = 0.
			_live(p, dt, n.people, me, true); p.lit_t -= dt; if p.lit_t <= 0. and budget > 0: budget -= 1; p.lit_t = .25; _light(p, n.A.lamps, n.A.get("gain", 1.))
			_shine(p, dt)
		n.bad = bad
	_walkers(dt, I, slow, hit)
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
		var c := K.cell_at(p.position); var on: bool = p.cells[0].z == k and K.lit.has(Vector3i(c.x, c.y, k)); p.visible = on; p.ap.active = on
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
		for p: Person in n.people: var c: Vector3 = n.T * p.position; if absf(c.y - now.y) < 1. and Vector2(c.x - q.x, c.z - q.z).length() < .42 and Vector2(c.x - q.x, c.z - q.z).length() < Vector2(c.x - now.x, c.z - now.z).length(): return true
	return false
