class_name Replay extends Node3D
## A fight watched again: everything that was there, whoever saw it then. The zero point goes with whatever is looked at.
enum { FREE, FOLLOW, WHOLE, AUTO }
const SPEEDS := [.1, .25, .5, 1., 2., 4., 8.]
var main: Node3D; var R: ReelFile; var me := 0; var T := 0.; var speed := 1.; var on := true; var mode := FOLLOW; var who := 0
var fx := FX.new(); var ui: ReplayUI; var arena: Arena; var views := {}; var live := {}; var rims := {}; var now := {}          # now: ship -> what it is doing at this moment: at, vel, rot, alive …
var ver := 1; var mi := 0; var ei := 0; var last_t := 0.; var O := Vector3.ZERO; var mv := Vector3.ZERO; var frame := 0.; var clean := false; var names := true; var paths := true
var yaw := .6; var pitch := .3; var dist := 500.; var dist_ := 500.; var eye := Vector3.ZERO; var drift := Vector3.ZERO; var pace := 400.; var wide := 5e4; var mid := Vector3.ZERO; var shake := 0.
var rods := MultiMesh.new(); var wake := MeshInstance3D.new(); var wake_t := -1.; var held := {}; var feed: Array = []; var auto_t := -99.; var foe := -1; var push := Vector3.ZERO
static var fill_mat: ShaderMaterial; static var rim_mat: ShaderMaterial; static var bases := {}

func open(m: Node3D, r: ReelFile, me_: int) -> void:
	main = m; R = r; me = me_; who = me; held = {near = main.cam.near, far = main.cam.far, fov = main.cam.fov, at = main.cam.transform}
	add_child(fx); fx.U = 1.; var c := CylinderMesh.new(); c.top_radius = 1.; c.bottom_radius = 1.; c.height = 1.; c.radial_segments = 4; c.rings = 0; c.cap_top = false; c.cap_bottom = false
	rods.transform_format = MultiMesh.TRANSFORM_3D; rods.use_colors = true; rods.mesh = c; rods.instance_count = 700; rods.visible_instance_count = 0; var u := StandardMaterial3D.new(); u.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; u.vertex_color_use_as_albedo = true; u.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; u.blend_mode = BaseMaterial3D.BLEND_MODE_MIX; u.disable_fog = true; u.cull_mode = BaseMaterial3D.CULL_DISABLED
	var mm := MultiMeshInstance3D.new(); mm.multimesh = rods; mm.material_override = u; mm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mm.custom_aabb = AABB(-Vector3.ONE * 3e6, Vector3.ONE * 6e6); add_child(mm)
	wake.material_override = u; wake.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; wake.custom_aabb = mm.custom_aabb; add_child(wake)
	if not rim_mat: fill_mat = ShaderMaterial.new(); fill_mat.shader = load("res://shaders/rim_fill.gdshader"); fill_mat.render_priority = 100; rim_mat = ShaderMaterial.new(); rim_mat.shader = load("res://shaders/rim.gdshader"); rim_mat.render_priority = 101
	for q in R.H.designs: R.design_of(int(q[0]))
	if int(R.H.rule) >= 0: arena = Arena.new(); add_child(arena); arena.lane = Vector3(0, 0, -1); arena.hole = Vector3(0, 0, -.001); arena.setup(int(R.H.rule), int(R.H.sys), main)
	var L := CanvasLayer.new(); L.layer = 8; add_child(L); ui = ReplayUI.new(); ui.re = self; L.add_child(ui); follow(me); dist_ = dist * 1.8; seek(0.)
	var p: Dictionary = now.get(me, {}); if p.size(): var f: Vector3 = p.rot * Vector3.RIGHT; yaw = atan2(-f.z, f.x) + .5; pitch = -.18
func done() -> void: main.cam.near = held.near; main.cam.far = held.far; main.cam.fov = held.fov; main.cam.transform = held.at; queue_free()
func ally(k: int) -> bool: return k >= 0 and k < R.ships.size() and Reels.friend(R.ships, me, k)
func col(k: int) -> Color: return Opt.friend() if ally(k) else Opt.foe()
func title(k: int) -> String: return R.ships[k][4] if k >= 0 and k < R.ships.size() else "?"
func kind(k: int) -> int: return R.kind(k)
func radius(k: int) -> float: return float(R.design(k).radius)
func alive(k: int) -> bool: return now.has(k) and now[k].alive != 0

# ------------------------------------------------------------------ time
func seek(t: float) -> void:                        ## to any moment: what flies is wiped, the armour is put together again
	t = clampf(t, 0., R.len); var back := t < last_t or T == 0.; T = t; wipe()
	if back:
		mi = 0; live.clear(); ver += 1
		for k in views: views[k].whole(); views[k].hot.clear()
	_armour(true); last_t = t; ei = 0; var a := 0; var b := R.nE
	while a < b:
		var m := (a + b) / 2
		if R.Ef[m * 10] <= t: a = m + 1
		else: b = m
	ei = a; feed.clear(); wake_t = -1.; auto_t = -99.; _sample()
func wipe() -> void:
	fx.clear_trails()
	for L in [fx.cards, fx.jets, fx.glows, fx.beams]: for a in L: if is_instance_valid(a[0]): a[0].queue_free()
	for l in fx.lights: if is_instance_valid(l[0]) and l[0].has_meta("own"): l[0].queue_free()
	for L in [fx.cards, fx.jets, fx.glows, fx.beams, fx.lights, fx.late, fx.bits]: L.clear()
func play(v: bool) -> void:
	if v and T >= R.len - .05: seek(0.)
	on = v
func faster(d: int) -> void: var i := SPEEDS.find(speed); speed = SPEEDS[clampi(i + d, 0, SPEEDS.size() - 1)]
func _armour(quiet := false) -> void:
	while mi < R.mt.size() and R.mt[mi] <= T:
		var k := R.mk[mi]; ver += 1
		if R.mn[mi] < 0: live[k] = {ver = ver, full = ver, live = _whole(mi), flips = []}
		elif live.has(k):
			var L: Dictionary = live[k]; var f := R.M.slice(R.mo[mi], R.mo[mi] + R.mn[mi] * 4).to_int32_array(); for i in f: L.live[i] = 1 - L.live[i]
			L.ver = ver; if quiet: L.full = ver; L.flips.clear()
			else: L.flips.append([ver, f]); if L.flips.size() > 60: L.flips.pop_front(); L.full = L.flips[0][0] - 1
		mi += 1
func _whole(j: int) -> PackedByteArray:             ## most ships come in unhurt: then nothing has to be unpacked
	var c := int(R.ships[R.mk[j]][0]); var n: int = (R.design_of(c).owner.size() + 7) / 8; var raw := R.M.slice(R.mo[j], R.mo[j] + n)
	for q in bases.get([R, c], []): if q[0] == raw: return q[1].duplicate()
	var L := R.cells(j); if not bases.has([R, c]): bases[[R, c]] = []
	bases[[R, c]].append([raw, L.duplicate()]); return L
static func forget() -> void: bases.clear()

func _sample() -> void:                             ## where everything is at T: between two pictures along a curve that fits place and speed at both ends
	now = {}; var i := R.find(T); var a := R.pic(i); var b := R.pic(mini(i + 1, R.times.size() - 1)); var h: float = maxf(b.t - a.t, .001); var u := clampf((T - a.t) / h, 0., 1.)
	var u2 := u * u; var u3 := u2 * u; var c0 := 2 * u3 - 3 * u2 + 1; var c1 := (u3 - 2 * u2 + u) * h; var c2 := 3 * u2 - 2 * u3; var c3 := (u3 - u2) * h
	for k in a.S:
		var p: Dictionary = a.S[k]; var q: Dictionary = b.S.get(k, p); var far: bool = p.p.distance_to(q.p) > 3e4 + maxf(p.v.length(), q.v.length()) * h * 2.; if far or q == p: q = p; now[k] = {at = p.p + p.v * (T - a.t if not far else 0.), vel = p.v, rot = p.q}
		else: now[k] = {at = p.p * c0 + p.v * c1 + q.p * c2 + q.v * c3, vel = p.v.lerp(q.v, u), rot = p.q.slerp(q.q, u)}
		var n: Dictionary = now[k]; for x in ["alive", "lame", "sham", "dark", "fld", "spool", "beams"]: n[x] = p[x]
		n.hull = lerpf(p.hull, q.hull, u); n.thr = lerpf(p.thr, q.thr, u); n.heat = lerpf(p.heat, q.heat, u); n.tur0 = p.tur; n.tur = q.tur if q.tur.size() == p.tur.size() else p.tur; n.k = u
	now["m"] = []; now["c"] = []
	for w in ["m", "c"]: for id in a[w]:
		var p: Array = a[w][id]; if not b[w].has(id) and u > .5 and b.t > a.t: continue
		var q: Array = b[w].get(id, p); now[w].append([id, p[0], p[2] * c0 + p[3] * c1 + q[2] * c2 + q[3] * c3 if b[w].has(id) else p[2] + p[3] * (T - a.t), p[3], p[4], p[5], p[1]])

# ------------------------------------------------------------------ whom, and from where
func follow(k: int) -> void:
	if k < 0 or k >= R.ships.size(): return
	who = k; var j := kind(k); main.set_size(j); dist = radius(k) * 3.4; mode = FOLLOW if mode != AUTO else AUTO; fx.U = main.U; ui.told = 0.
func next(d: int) -> void:
	var L := ui.order(); if L.is_empty(): return
	var i := L.find(who); for n in L.size(): i = posmod(i + d, L.size()); if alive(L[i]): break
	follow(L[i])
func set_mode(m: int) -> void:
	if m == FREE and mode != FREE: eye = O + (main.cam.position if mode != FREE else Vector3.ZERO); drift = now[who].vel if now.has(who) else Vector3.ZERO; var f: Vector3 = -main.cam.basis.z; look(f)
	if m == WHOLE and mode != WHOLE: pitch = -.95; mid = Vector3.ZERO
	mode = m; auto_t = -99.; if m == FOLLOW: follow(who)
func look(d: Vector3) -> void: d = d.normalized(); yaw = atan2(-d.z, d.x); pitch = asin(clampf(d.y, -1., 1.))
func fwd() -> Vector3: return Vector3(cos(pitch) * cos(yaw), sin(pitch), -cos(pitch) * sin(yaw))
func turn(d: Vector2) -> void: d *= .004 * Opt.v.look_out; yaw -= d.x; pitch = clampf(pitch - d.y * (-1. if Opt.v.invert else 1.), -1.5, 1.5); if mode == AUTO: mode = FOLLOW
func zoom(f: float) -> void:
	if mode == FREE: pace = clampf(pace / f, 20., 60000.); ui.say("이동 속도 %s/s" % Hud.km(pace))
	elif mode == WHOLE: wide = clampf(wide * f, .15, 6.)
	else: dist = clampf(dist * f, radius(who) * 1.25, 4e5)
func nearest(p: Vector2, r: float) -> int:          ## the ship at that place of the picture
	var best := -1; var bd := r
	for k in now: if k is int: var q := ui.where(now[k].at - O); if q.z > 0. and Vector2(q.x, q.y).distance_to(p) < bd: bd = Vector2(q.x, q.y).distance_to(p); best = k
	return best
func _director() -> void:                           ## we know what is going to happen: be there a moment before
	if T < auto_t and T > auto_t - 12. and now.has(who): return
	var best := -1; var bw := 0.
	for i in range(ei, R.nE):
		var t := R.Ef[i * 10]; if t > T + 8.: break
		var y := R.Ei[i * 10 + 1] & 255; var w: float = {6: 10., 7: 5., 21: 5., 4: 3., 23: 6., 1: 1. + minf(3., R.Ei[i * 10 + 3] * .1)}.get(y, 0.)
		if w > bw: bw = w; best = i
	auto_t = T + 6.
	if best < 0:
		var L := ui.order().filter(func(k): return alive(k)); if L.size() and not alive(who): _go(L[0], -1)
		return
	var f := R.Ei[best * 10 + 1] >> 16 & 0xFFFF; var o := R.Ei[best * 10 + 2] & 0xFFFF; auto_t = R.Ef[best * 10] + 3.5
	if R.Ei[best * 10 + 1] & 255 in [7, 1] and now.has(f): _go(f, o)
	elif now.has(o): _go(o, f)
func _go(k: int, f: int) -> void:
	var cut := k != who; foe = f; who = k; main.set_size(kind(k)); fx.U = main.U; dist = radius(k) * 3.; if cut: dist_ = dist * 1.35
	if now.has(f) and f != k: var d: Vector3 = now[f].at - now[k].at; look(d); yaw += .28; pitch = clampf(pitch - .12, -1.2, 1.2)
func _camera(dt: float, sim: float) -> void:
	var was := O; var c: Camera3D = main.cam; dist_ = lerpf(dist_, dist, 1. - exp(-dt * 4.))
	if mode == AUTO: _director(); yaw += dt * .025
	if mode in [FOLLOW, AUTO]:
		if now.has(who): O = now[who].at
	elif mode == FREE:
		var n := ui.closest(); if n >= 0: drift = drift.lerp(now[n].vel, 1. - exp(-dt * .8))
		var f := fwd(); var side := f.cross(Vector3.UP).normalized(); eye += drift * sim + (f * push.z + side * push.x + Vector3.UP * push.y) * pace * dt; O = eye
	else:
		var a := Vector3.ZERO; var n := 0; var far := 2e3
		for k in now: if k is int and now[k].alive: a += now[k].at; n += 1
		if n: a /= n
		for k in now: if k is int and now[k].alive: far = maxf(far, now[k].at.distance_to(a))
		if n: far = clampf(far, 2e3, 6e5); if mid == Vector3.ZERO: mid = a; dist = far * 2.3; wide = 1.
		if n: mid = mid.lerp(a, 1. - exp(-dt * 2.)); dist = far * 2.3 * wide
		O = mid
	if sim > 1e-5 and (O - was).length() / sim < 2e4: mv = (O - was) / sim
	else: _shift(was - O); mv = Vector3.ZERO
	var f := fwd(); var up := (Vector3.UP - f * f.y).normalized(); shake *= exp(-dt * 4.); var j := Vector3(randf() - .5, randf() - .5, randf() - .5) * shake * radius(who) * .03
	if mode == FREE: c.transform = Transform3D(Basis.looking_at(f, up), j)
	else: var p := -f * dist_ + up * dist_ * (.12 if mode != WHOLE else 0.); c.transform = Transform3D(Basis.looking_at(f, up), p + j)
	c.fov = 55.; c.near = clampf((dist_ if mode != FREE else 40.) * .02, .8, 200.); c.far = 4e6; fx.cam_pos = c.position
func _shift(d: Vector3) -> void:                    ## the zero point jumped: whatever hangs free in space goes with it
	for a in fx.cards: if not a[7] and is_instance_valid(a[0]): a[0].position += d
	for a in fx.jets: if not a[5]: a[6] += d
	for a in fx.glows: if not a[6] and is_instance_valid(a[0]): a[0].position += d
	for b in fx.beams: b[1] += d
	for b in fx.bits: b.p += d
	for id in fx.trails: fx.trails[id].n.position += d; fx.trails[id].head += d

# ------------------------------------------------------------------ every frame
var cost := {}; var _c0 := 0
func _cost(n: String) -> void: var t := Time.get_ticks_usec(); cost[n] = cost.get(n, 0) + t - _c0; _c0 = t          ## where the time goes, for tests/replay_test.gd
func update(dt: float) -> void:
	_c0 = Time.get_ticks_usec()
	frame += 1.; dt = minf(dt, .1); var sim := dt * speed if on else 0.
	if on: T += sim; if T >= R.len: T = R.len; on = false
	last_t = T; _armour(); _sample(); _cost("places"); _camera(dt, sim); _around(dt); _cost("sky")
	var seen := {}; var spawned := false; var c: Camera3D = main.cam
	for k in now:
		if not k is int: continue
		var s: Dictionary = now[k]; var p: Vector3 = s.at - O; var d := maxf(1., p.distance_to(c.position)); var size := radius(k) / d
		if not views.has(k):
			if size < .0022 or spawned or not live.has(k) or not ShipView.prepared(R.design(k)): continue
			spawned = true; var v := ShipView.new(); add_child(v); v.setup(R.design(k)); views[k] = v; if not ally(k): v.hostile()
		var v: ShipView = views[k]; v.visible = size > .0016; if not v.visible: continue
		seen[k] = true; v.transform = Transform3D(Basis(s.rot), p); v.set_meta("vel", s.vel)
		var was := v.ver; var died := v.sync(live[k]); if v.ver != was: _state(v)
		if died.size() and sim > 0. and sim < .5: _shatter(v, died, s.vel)
		v.update(sim, s, d); _rim(k, v, size)
	for k in views: if not seen.has(k): views[k].visible = false
	_cost("ships")
	if on: _happenings()
	_cost("events"); _flying(sim); _cost("shots"); fx.tick(sim, mv, frame); _cost("effects")
	if arena: arena.tick(dt, Net.g([R.H.mid[0] - R.H.at[0], R.H.mid[1] - R.H.at[1], R.H.mid[2] - R.H.at[2]]) - O)
	ui.refresh(dt); _cost("screen")
func _state(v: ShipView) -> void:                   ## which systems still work can be read from the armour round them
	if v.mods.size() != v.D.mods.size(): v.mods = v.D.mods.map(func(_x): return [1., 1.])
	for i in v.mods.size(): v.mods[i] = [1. if v._any(i) else 0., 1.]
func _rim(k: int, v: ShipView, size: float) -> void:
	var want := not clean and names and size > .004 and size < .6 and not (k == who and mode != FREE and mode != WHOLE)
	if want and not rims.has(k):
		var L := []; for m in [fill_mat, rim_mat]: var h := ShipView.holo(v.kind, Color.WHITE); h.material_override = m; v.add_child(h); L.append(h)
		rims[k] = L
	if rims.has(k): for h in rims[k]: h.visible = want
	if want: rims[k][1].set_instance_shader_parameter("tint", Color(col(k), .9 if alive(k) else .3))
func _around(dt: float) -> void:
	var s := Net.s(O); var A: Array = R.H.at; var sp: Space = main.space; sp.moved = mv * dt; sp.rocks.U = main.U
	sp.update(dt, int(R.H.sys), [A[0] + s.x, A[1] + s.y, A[2] + s.z] if A != [0., 0., 0.] else Space.arena()); main.light(dt)
func _shatter(v: ShipView, died: Array, vel: Vector3) -> void: var f: FX = main.fx; main.fx = fx; main._shatter(v, died, vel); main.fx = f
func _flying(sim: float) -> void:
	var c: Vector3 = main.cam.position; var n := 0; var tick := frame; var P := []
	for i in R.drawer[mini(int(T / ReelFile.SPAN), R.drawer.size() - 1)]:
		var o := i * 9; var t0 := R.Sf[o]; var t1 := R.Sf[o + 1]; if T < t0 or T > t1 + 1.6: continue
		var k := R.Si[o + 2] & 0xFFFF; var y := R.Si[o + 2] >> 16 & 255; var p0 := Vector3(R.Sf[o + 3], R.Sf[o + 5], -R.Sf[o + 4]); var v := Vector3(R.Sf[o + 6], R.Sf[o + 8], -R.Sf[o + 7]); var t := minf(T, t1); var p := p0 + v * (t - t0) - O; var rel := v - mv
		if T <= t1: fx.shoot(i, p, v, rel, y > 0, ally(k), tick)
		if clean or not paths or n >= 690: continue
		p -= mv * (T - t); var q := p - rel * (t - t0); var a := (.5 if y > 0 else .24) * (1. if T <= t1 else 1. - (T - t1) / 1.6); var near := Geometry3D.get_closest_point_to_segment(c, p, q).distance_to(c); var L := p.distance_to(q); if L < 1.: continue
		rods.set_instance_transform(n, FX.along((p + q) * .5, p - q, clampf(near * .0008, .4, 400.), L)); rods.set_instance_color(n, Color(col(k), a)); n += 1
	rods.visible_instance_count = n; var at := {}
	for g in now.m: var p: Vector3 = g[2] - O; at[g[0]] = p; if p.distance_to(c) < 2.5e5: fx.missile(int(g[0]), p, g[4], mv, 1 if ally(g[1]) else 2, sim, tick, g[5] > 0)
	for g in now.c: var p: Vector3 = g[2] - O; at[g[0]] = p; if p.distance_to(c) < 6e4: fx.missile(1500000000 + int(g[0]) % 400000000, p, g[4], mv, 1 if ally(g[1]) else 2, sim, tick, false, true)
	for k in views: if views[k].visible and now.has(k): for l in now[k].beams: if at.has(l[1]): P.append([views[k].laser(l[0], at[l[1]]), at[l[1]]])
	fx.set_lasers(P); _wake()
	for l in fx.lasers: if l.visible and not l.has_meta("dim"): l.set_meta("dim", true); l.set_instance_shader_parameter("tint", Color(1, .22, .1, 1.3))          # there are the lasers of everybody here
func _wake() -> void:                               ## the ways of the missiles over the last seconds; as they are seen from the place the camera goes with
	if clean or not paths: wake.visible = false; wake_t = -1.; return
	wake.visible = true; var i := R.find(T); if wake_t == R.times[i]: wake.position = -(O - wake.get_meta("o")) + mv * (T - wake.get_meta("t")); return
	wake_t = R.times[i]; var V := PackedVector3Array(); var C := PackedColorArray(); var was := {}; var j := i; while j > 0 and R.times[j] > T - 9.: j -= 1
	for n in range(j, i + 1, 2 if i - j > 24 else 1):
		var a := R.pic(n); var here := {}
		for id in a.m: var g: Array = a.m[id]; var p: Vector3 = g[2] - O + mv * (T - a.t); here[id] = p; if was.has(id): V.append(was[id]); V.append(p); var c := Color(col(g[0]), .42 * clampf(1. - (T - a.t) / 9., 0., 1.)); C.append(c); C.append(c)
		was = here
	var m := ArrayMesh.new(); if V.size(): var A := []; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX] = V; A[Mesh.ARRAY_COLOR] = C; m.add_surface_from_arrays(Mesh.PRIMITIVE_LINES, A)
	wake.mesh = m; wake.position = Vector3.ZERO; wake.set_meta("o", O); wake.set_meta("t", T)

# ------------------------------------------------------------------ what happens
func _happenings() -> void:
	while ei < R.nE and R.Ef[ei * 10] <= T: _event(ei); ei += 1
	while feed.size() and T - feed[0].t > 9.: feed.pop_front()
func hear(k: String, at: Vector3, db := 0., pitch := 1.) -> void:
	var d := at.distance_to(main.cam.position) / maxf(300., radius(who) * 3.); db -= 8.6 * log(1. + d * .5); if db > -34. and speed <= 4.: main.sfx.play(k, db, pitch * (clampf(speed, .5, 1.) if speed < 1. else 1.))
func _event(i: int) -> void:
	var o := i * 10; var y: String = ReelFile.NAMES[R.Ei[o + 1] & 255]; var sp := R.Ei[o + 1] >> 8 & 255; var f := R.Ei[o + 1] >> 16 & 0xFFFF; var t := R.Ei[o + 2] & 0xFFFF; var m := R.Ei[o + 2] >> 16; var n := R.Ei[o + 3]
	var a := Vector3(R.Ef[o + 4], R.Ef[o + 6], -R.Ef[o + 5]); var b := Vector3(R.Ef[o + 7], R.Ef[o + 9], -R.Ef[o + 8]); var vf: ShipView = views.get(f); var v: ShipView = views.get(t); if vf and not vf.visible: vf = null
	if v and not v.visible: v = null
	match y:
		"fire" when vf: var r := vf.fire(m); if r.size(): fx.shot(r[0], r[1], vf.get_meta("vel"), 11. if vf.big else vf.K); hear("gun", r[0], -5, randf_range(.92, 1.08) * (.55 if vf.big else 1.))
		"launch" when vf and m >= 0: var d: Dictionary = vf.D.mods[m]; var q := Net.g(d.n); fx.flash(vf.transform * (Net.g(d.c) + q * vf.C), vf.get_meta("vel"), 30. * (5. if vf.big else 1.), .35, Color(1, .8, .55, 4), 4); hear("missile", vf.position, -9, randf_range(.8, 1.2))
		"spinal" when vf: fx.spinal(vf, 3700. if vf.big else 354. if vf.kind == 3 else 82. if vf.kind == 10 else 155., b, vf.get_meta("vel"), 13. if vf.big else 5. if vf.cls == 3 else 1.); hear("spinal", vf.position, 2); if f == who: shake = 1.
		"intercept": fx.blast(a - O, mv, 420. if sp == 4 else 80., .9, Color(1, .68, .38, 1.5), null, 0., sp == 4)
		"craftlost": fx.blast(a - O, mv, 120., 1.1, Color(1, .62, .32, 1.8), null, 6.)
		"shock": fx.shock(a - O, mv, n); hear("boom", a - O, 4)
		"fielddown" when v: v.fld = 0.; var z := 1. if v.big else .1; fx.card(1, v.position, v.get_meta("vel"), 4200 * z, 11000 * z, 1.1, Color(.5, .5, 1, 1.6)); fx.flash(v.position, v.get_meta("vel"), 9000 * z, .7, Color(.5, .5, 1, 1.4))
		"warp": for q in [a, b]: fx.flash(q - O, mv, 9000, 1.2, Color(.55, .6, 1, 4))
		"hit" when v: var q := (a - b).normalized() if a.distance_to(b) > .1 else a.normalized(); fx.impact(v, a, b, q, [1., 3.2, 1.5, 5., 9., 7.][clampi(sp, 0, 5)] * (4. if sp == 1 and vf and (vf.big or vf.cls == 3) else 1.), n > 0, a.distance_to(b) > 12., sp in [1, 3, 4, 5]); hear("hit", v.position, 0 if sp == 0 else 5, randf_range(.85, 1.1)); if t == who: shake = minf(1.2, shake + (.8 if sp in [1, 4, 5] else .12))
		"boom" when v: fx.secondary(v, Net.g(v.D.mods[m].c), v.K); hear("boom", v.position, 2)
		"blast" when v: fx.secondary(v, Net.g(v.D.mods[m].c), 1.5); hear("boom", v.position, 4)
		"arc", "burst": if v: fx.secondary(v, Net.g(v.D.mods[m].c), .8, Color(.5, .72, 1))
		"vent" when v and m >= 0: var q := Net.g(v.D.mods[m].c); var w := Vector3(0, q.y, q.z).normalized(); fx.jet(q, w, 230. * v.K, 30. * v.K, 3.2, Color(.5, .7, 1., 5.), v, Vector3.ZERO, .5, 2.4)
		"disabled" when v and not v.big and v.D.mods[m].type == "radiator": var q := Net.g(v.D.mods[m].c); fx.sparks(v, q, q.normalized(), 220, 70, 2.6, 1.5, Color(1, .22, .05), 120)
		"killed": if v: fx.death(v); hear("boom", v.position, 5)
	if y == "killed": feed.append({t = T, f = f, o = t, w = "격침"})
	elif y == "hit" and sp in [1, 4, 5] and n > 0: feed.append({t = T, f = f, o = t, w = ["", "주포 명중", "", "", "어뢰 명중", "충돌"][sp]})
	elif y == "lame": feed.append({t = T, f = f, o = t, w = "지휘실 파괴"})
	elif y == "warp": feed.append({t = T, f = f, o = -1, w = "워프"})
	if feed.size() > 7: feed.pop_front()

# ------------------------------------------------------------------ keys and pointer; what the buttons do is in replay_ui.gd
func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed: if ui.key(e): get_viewport().set_input_as_handled()
	elif Gfx.touch: ui.hand(e)
	elif e is InputEventMouseMotion and e.button_mask & (MOUSE_BUTTON_MASK_LEFT | MOUSE_BUTTON_MASK_RIGHT): turn(e.relative); ui.dragged += e.relative.length()
	elif e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP and e.pressed: zoom(.86)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN and e.pressed: zoom(1.16)
		elif e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed: ui.dragged = 0.
			elif ui.dragged < 5.: var k := nearest(e.position, 34.); if k >= 0: follow(k); mode = FOLLOW
