extends Node3D
## The wash room of deck 3 and the passage that leads there from the corridor: ship/room_wc.py. Doors, stalls, taps, cisterns and the mirror work.
const BODY := 1 << 9; const CEN := Vector3(-2.4, 1.3, 12.)
var inside: Interior; var A := {}; var mats := {}; var crew_mats := {}; var P := {}; var slides: Array = []; var stalls: Array = []; var taps: Array = []; var bowls: Array = []; var body := {}; var walk_k := 0.; var step_p := 0.; var was := Vector3.ZERO; var wet := 0.; 
var mirror: MeshInstance3D; var mm := ShaderMaterial.new(); var mvp: SubViewport; var mcam := Camera3D.new(); var leak: GPUParticles3D; var rush := AudioStreamPlayer.new(); var rushing := false; var flush := AudioStreamPlayer.new(); var inner := Node3D.new()

static func over(p: Vector3) -> bool: return absf(p.y) < 3. and p.z > 2.72 and p.z < 15.2 and p.x > -10.52 and p.x < (-7.9 if p.z < 8.9 else 4.2)          ## in the passage or the wash room; the bridge and the reactor hall are that wide too
func _mat(n: String, baked: bool) -> ShaderMaterial:
	var m := Room.surface(n); m.set_shader_parameter("baked", baked); m.set_shader_parameter("tex_l", load("res://textures/interior_wc.png")); m.set_shader_parameter("scale", Interior.v3(A.scale)); var a := PackedVector4Array(); var b := PackedVector4Array(); var c := PackedVector4Array()
	for l in A.lamps.slice(0, 24): a.append(Vector4(l[0], l[1], l[2], l[6])); b.append(Vector4(l[3], l[4], l[5], 0)); c.append(Vector4(l[7], l[8], l[9], 0))
	m.set_shader_parameter("la", a); m.set_shader_parameter("lb", b); m.set_shader_parameter("ln", c); m.set_shader_parameter("lamps", a.size()); return m
func _dress(mi: MeshInstance3D, baked: bool) -> void:
	var L: Dictionary = mats if baked else crew_mats
	for i in mi.mesh.get_surface_count():
		var n := String(mi.mesh.surface_get_material(i).resource_name)
		if not L.has(n): L[n] = _mat(n, baked)
		mi.set_surface_override_material(i, L[n])
func _load(f: String, baked: bool, into: Node3D) -> Dictionary:
	var s: Node = load("res://models/%s.glb" % f).instantiate(); var out := {}
	for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false): var n := MeshInstance3D.new(); n.mesh = m.mesh; n.position = m.position; n.layers = Room.LAY; into.add_child(n); out[String(m.name)] = n; if not "Mirror" in m.name: _dress(n, baked)
	s.free(); return out

func setup(i: Interior) -> void:
	inside = i; A = i.A.wc; P = _load("interior_wc", true, self)
	for s in A.slides: slides.append({n = P[s.piece], axis = s.axis, c = s.c, t = s.t, w = s.w, open = 0., want = false, home = P[s.piece].position})
	for k in A.stalls.size(): var s: Array = A.stalls[k]; stalls.append({n = P["Stall%d" % k], x0 = s[0], x1 = s[1], z = s[2], busy = s[3] > 0, open = 1. if k == 1 else 0., want = k == 1, x = s[4], fill = 1.})
	# the mirror: the same room once more from the other side of the glass
	mirror = P.Mirror; mm.shader = load("res://shaders/mirror.gdshader"); var M: Array = A.mirror; mm.set_shader_parameter("at", Vector4(M[0], M[1], M[2], M[3])); mm.set_shader_parameter("dust", load("res://textures/detail.png")); mirror.material_override = mm
	mirror.layers = 1 << 10          # the glass must not be in its own picture
	mvp = SubViewport.new(); mvp.world_3d = i.vp.find_world_3d(); mvp.use_hdr_2d = true; mvp.msaa_3d = Viewport.MSAA_DISABLED if Gfx.lean else Viewport.MSAA_4X; mvp.render_target_update_mode = SubViewport.UPDATE_DISABLED; mvp.size = Vector2i(1024, 173); add_child(mvp); mvp.add_child(mcam); mcam.current = true; mcam.keep_aspect = Camera3D.KEEP_HEIGHT; mcam.cull_mask = 0xFFFFF ^ (1 << 10)
	var e: Environment = i.env.duplicate(); e.ssr_enabled = false; e.ssao_enabled = false; e.glow_enabled = false; e.adjustment_enabled = false; e.tonemap_mode = Environment.TONE_MAPPER_LINEAR; e.tonemap_exposure = 1.; mcam.environment = e; mm.set_shader_parameter("seen", mvp.get_texture()); mm.set_shader_parameter("live", true); i.cam.cull_mask = 0xFFFFF ^ BODY
	body.root = Node3D.new(); add_child(body.root); body.merge(_load("interior_crew", false, body.root)); for q in body: if body[q] is MeshInstance3D: body[q].layers = BODY; body[q].set_meta("home", body[q].position)
	# water
	var fm := ShaderMaterial.new(); fm.shader = load("res://shaders/flow.gdshader"); fm.set_shader_parameter("tex", load("res://textures/detail.png"))
	for q in A.tub:
		var h: float = q[3] - q[1]; var c := CylinderMesh.new(); c.top_radius = .0062; c.bottom_radius = .0040; c.height = h; c.radial_segments = 14; c.rings = 24; var n := MeshInstance3D.new(); n.mesh = c; n.material_override = fm.duplicate(); n.position = Vector3(q[0], q[1] + h / 2, q[4]); n.visible = false; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(n)
		var sp: GPUParticles3D = i._puff(Vector3(q[0], q[1] + .012, q[4]), Color(.8, .9, 1, .35), 26, .22, Vector3.UP, .55, .0028, true); sp.one_shot = false; sp.explosiveness = 0.; taps.append({n = n, sp = sp, k = 0., t = 0., x = q[0]})
	leak = i._puff(Vector3(-3.4, 2.44, 9.62), Color(.75, .85, .95, .5), 160 if not Gfx.lite else 60, .75, Vector3(.15, -.25, 1), 3.4, .006, true); leak.one_shot = false; leak.explosiveness = 0.
	rush.stream = i.main.sfx.loop("l_rush", func(_q, n): return n * .5, .55); i.main.sfx.own("flush", 4.2, func(q, n): return (n * .9 + sin(TAU * (70 + 40 * sin(q * 9)) * q) * .12) * smoothstep(0., .12, q) * (exp(-q * .9) + .10 * smoothstep(1.2, 2., q)) * minf(1, (4.2 - q) * 2), .42); flush.stream = i.main.sfx.bank.flush; for p in [rush, flush]: p.bus = "Hum" if p == rush else "Fx"; add_child(p)
	i.main.sfx.own("knock", .42, func(q, n): var a := fmod(q, .16); return (sin(TAU * 190 * a) * .8 + n * .2) * exp(-a * 46), .4); i.main.sfx.own("latch", .16, func(q, n): return (sin(TAU * 900 * q) * .25 + n * .5) * exp(-q * 60) + n * .4 * exp(-absf(q - .09) * 160), .5)
	for n in get_children(): if n is Node3D: n.reparent(inner)          # from the passage only the outer leaf is seen
	add_child(inner)
	# no sun gets in here
	for n in find_children("*", "GeometryInstance3D", true, false): n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for q in A.screens: i.screen(q, inner)

func _way(n: String) -> float:
	for s in slides: if s.n == P.get(n): return s.open
	return 0.
func way_a() -> float: return _way("SlideA")
func way_b() -> float: return _way("SlideC")
# ------------------------------------------------------------------ walking and hands
func blocks(p: Vector3) -> bool:
	for s in slides: if s.open < .75 and (absf(p.z - s.t) < .30 and absf(p.x - s.c) < 1.2 if s.axis == "x" else absf(p.x - s.t) < .30 and absf(p.z - s.c) < 1.2): return true
	for s in stalls: if s.open < .6 and absf(p.z - s.z) < .30 and p.x > s.x0 - .1 and p.x < s.x1 + .1: return true
	return false
func at_hand() -> Array:                                              ## what E would do here: [kind, which, words]
	if not over(inside.pos): return []
	var p := inside.pos; var f := Vector3(cos(inside.yaw), 0, -sin(inside.yaw))
	for k in stalls.size():
		var s: Dictionary = stalls[k]; var c := Vector3((s.x0 + s.x1) / 2, 0, s.z); var d := c - p; d.y = 0
		if p.z > s.z + .2 and p.x > s.x0 - .4 and (p.x < s.x1 + .4 or k == 4 and p.x < .85) and f.z > .25: return ["flush", k, "물 내리기"]
		if d.length() < 1.15 and f.dot(d.normalized()) > .55: return ["busy", k, "노크하기"] if s.busy else ["stall", k, "문 닫기" if s.want else "문 열기"]
	if p.z < 10.75:
		for k in taps.size(): if absf(p.x - taps[k].x) < .55 and f.z < -.4: return ["tap", k, "물 잠그기" if taps[k].t > 0 else "물 틀기"]
	return []
func use() -> bool:
	var h := at_hand(); if h.is_empty(): return false
	var sfx: Node = inside.main.sfx
	match h[0]:
		"tap": taps[h[1]].t = 0. if taps[h[1]].t > 0 else 12.; sfx.play("latch", -16, 1.4)
		"stall": stalls[h[1]].want = not stalls[h[1]].want; sfx.play("latch", -10)
		"busy": sfx.play("knock", -8); get_tree().create_timer(.9).timeout.connect(func(): inside.say("안에서: 사람 있어요!"))
		"flush": if stalls[h[1]].fill >= 1.: stalls[h[1]].fill = 0.; flush.volume_db = -9; flush.pitch_scale = randf_range(.94, 1.05) * (.8 if h[1] == 2 else 1.); flush.play()
	return true
func text() -> String: var h := at_hand(); return "" if h.is_empty() else "E " + h[2]

# ------------------------------------------------------------------ every frame
func near() -> bool: return over(inside.pos) or way_a() > 0. or way_b() > 0.
func update(dt: float, hurt: float, _t: float) -> void:
	var p := inside.pos
	for s in slides:
		var d := Vector2(p.x - s.c, p.z - (s.t - .4)) if s.axis == "x" else Vector2(p.x - s.t, p.z - s.c); var want: bool = d.length() < 1.55 and absf(p.y) < 2. and not inside.seated
		if want != s.want: s.want = want; inside.main.sfx.play("door", -9 if want else -13, 1.25)
		s.open = move_toward(s.open, 1. if want else 0., dt * 2.4); var o: float = smoothstep(0, 1, s.open) * (s.w + .02); s.n.position = s.home + (Vector3(-o if s.c < -9.4 and s.axis == "x" and false else o, 0, 0) if s.axis == "x" else Vector3(0, 0, -o))
	var here := near(); if not here: rushing = false; rush.stop(); leak.emitting = false; if mvp: mvp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	if not here: was = p; return
	for s in stalls: s.open = move_toward(s.open, 1. if s.want else 0., dt * 1.7); s.n.rotation.y = smoothstep(0, 1, s.open) * 1.72; s.fill = minf(1., s.fill + dt / 5.)
	var loud := 0.
	for q in taps:
		if q.t > 0: q.t -= dt; if absf(p.x - q.x) > 1.6 or p.z > 11.6: q.t = minf(q.t, .6)          # it notices when nobody stands there
		q.k = move_toward(q.k, 1. if q.t > 0 and inside.white > .05 else 0., dt * 5.); q.n.visible = q.k > 0; if q.k > 0: q.n.material_override.set_shader_parameter("open", q.k); loud = maxf(loud, q.k / (1. + p.distance_to(q.n.position)))
		if q.sp.emitting != (q.k > .6): q.sp.emitting = q.k > .6
	var burst := smoothstep(.34, .40, hurt); if leak.emitting != (burst > .5): leak.emitting = burst > .5
	wet = move_toward(wet, burst * (.55 + .45 * hurt), dt * .07); loud = maxf(loud, burst * 1.4 / (1. + p.distance_to(leak.position)))
	for q in ["floortile", "rubber"]: if mats.has(q): mats[q].set_shader_parameter("wet", wet)
	if loud > .02: rush.volume_db = -14 + linear_to_db(loud)
	if (loud > .02) != rushing:
		rushing = loud > .02
		if rushing: rush.play()
		else: rush.stop()
	if mvp: _mirror(dt, p)
	was = p
func _mirror(dt: float, p: Vector3) -> void:
	var M: Array = A.mirror; var eye := inside.cam.position; var d: float = eye.z - M[4]; var fwd := -inside.cam.basis.z; var on := eye.x > -8.3 and eye.x < 3.3 and d > .05 and (fwd.z < .62 or d < 1.)
	mm.set_shader_parameter("live", not (Gfx.touch and Gfx.light())); mvp.render_target_update_mode = Gfx.mirror(Engine.get_process_frames()) if on else SubViewport.UPDATE_DISABLED; if not on or Gfx.touch and Gfx.light(): return
	var w: float = M[1] - M[0]; var h: float = M[3] - M[2]; var px := clampf(inside.vp.size.y / maxf(.6, d) * (.4 if Gfx.lean else .75), 200., 1400.); var s := Vector2i(int(minf(px * w, 3072.) / 64) * 64, 0); s.y = int(s.x * h / w); if (mvp.size - s).length() > 200: mvp.size = s
	mcam.transform = Transform3D(Basis(Vector3(-1, 0, 0), Vector3.UP, Vector3(0, 0, -1)), Vector3(eye.x, eye.y, M[4] - d)); mcam.set_frustum(h, Vector2(-((M[0] + M[1]) / 2 - eye.x), (M[2] + M[3]) / 2 - eye.y), maxf(.05, d), d + 14.)
	# whoever walks here
	var v := (p - was) / maxf(dt, 1e-3); v.y = 0; var sp := minf(v.length(), 5.); walk_k = lerpf(walk_k, clampf(sp / 2.3, 0, 1.4), 1 - exp(-dt * 9)); step_p += sp * dt * (3.6 if sp < 3 else 2.7); var a := sin(step_p) * .46 * walk_k; var f := Vector3(cos(inside.yaw), 0, -sin(inside.yaw)); var back := 1. if v.dot(f) >= -.1 else -1.
	body.root.position = p - f * .10 + Vector3(0, absf(cos(step_p)) * .025 * walk_k, 0); body.root.rotation.y = inside.yaw
	for q in ["LegL", "LegR", "ArmL", "ArmR"]: body[q].rotation.z = a * back * (1. if q in ["LegL", "ArmR"] else -1.) * (1. if "Leg" in q else .7)
	body.Torso.rotation = Vector3(0, a * .10, -.03 * walk_k)
