extends Node
## The film: every shot is worked out frame by frame and saved.   godot --fixed-fps 60 ... -- --pv OUTDIR [shots...]     EVERY=n: only each n-th frame, to look at
const DT := 1. / 60.
var main: Node3D; var dir := ""; var every := 1; var fx: FX; var sp: Space; var cam: Camera3D; var seen := 0.; var ships: Array = []; var shells: Array = []; var darts: Array = []; var nav := {}; var rng := RandomNumberGenerator.new(); var foe: ShipView; var ids := 0
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--pv"); dir = a[i + 1]; var only := a.slice(i + 2); every = maxi(1, int(OS.get_environment("EVERY"))); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	if only and only[0] == "inside": await inside(only.slice(1)); return
	fx = main.fx; sp = main.space; cam = main.cam; main.set_process(false); main.hud.visible = false; main.hud.process_mode = Node.PROCESS_MODE_DISABLED; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Space.load_all()
	for n in ["earth", "saturn", "titan", "fleet", "guns", "missiles", "spinal", "death", "warp", "hole", "nebula"]:
		if only.size() and not n in only: continue
		seed(7); rng.seed = 7; await clean(); await call(n); print("PV ", n)
	print("PV DONE"); get_tree().quit()
func clean() -> void:
	for s in ships: if s != main.title[0] and s != main.title[1]: s.queue_free()
	ships.clear(); shells.clear(); darts.clear(); fx.clear_trails(); foe = null
	for q in fx.cards + fx.jets: if is_instance_valid(q[0]): q[0].queue_free()
	fx.cards.clear(); fx.jets.clear(); fx.late.clear()
	for t in main.title: if t: t.visible = false
	await get_tree().process_frame
func ship(k: int, at := Vector3.ZERO, face := Vector3.RIGHT) -> ShipView:
	var v := ShipView.new(); main.add_child(v); v.setup(JSON.parse_string(FileAccess.get_file_as_string("res://title_%s.json" % Fleet.TITLE[k]))); v.position = at; v.basis = frame(face); v.set_meta("vel", Vector3.ZERO); v.set_meta("thr", .4); ships.append(v); return v
static func frame(f: Vector3) -> Basis: f = f.normalized(); var z := f.cross(Vector3.UP).normalized(); return Basis(f, z.cross(f), z)
func size(k: int) -> void: main.set_size(k)
func find(n: String) -> int:
	for s in Space.systems: if s.name == n: return s.id
	return 0
func from(b: Dictionary, alt: float, phase: float, up: float) -> Array:
	var S := Vector3(-b.p[0], -b.p[1], -b.p[2]).normalized(); var side := S.cross(Vector3(0, 0, 1)).normalized(); var d: Vector3 = (S * cos(phase) + side * sin(phase) + Vector3(0, 0, up)).normalized() * (b.r + alt); return [b.p[0] + d.x, b.p[1] + d.y, b.p[2] + d.z]
func place(s: int, at: Array) -> void:
	nav = {sy = s, at = at, d = "", di = 0, md = 0, mt = 0., mf = 1., gl = -1, fo = 2}; main.st = {nav = nav}; sp.ahead = -1
	for i in 400:
		main._around(.1); if i > 40 and sp.loads.is_empty(): break
		await get_tree().process_frame
	for i in 40: main._around(.1); await get_tree().process_frame
## one shot: f(t) puts everything where it is t seconds in
func roll(n: String, sec: float, f: Callable, lead := 60) -> void:
	DirAccess.make_dir_recursive_absolute(dir + "/" + n); var N := int(sec * 60.)
	for i in range(-lead, N):
		var t := i * DT; seen += 1.; f.call(maxf(t, 0.)); fx.cam_pos = cam.position; main._around(DT)
		for s: ShipView in ships: s.update(DT, {thr = s.get_meta("thr"), heat = .3, alive = 0 if s.has_meta("dead") else 1}, s.position.distance_to(cam.position))
		_fly(); fx.tick(DT, Vector3.ZERO, seen); await get_tree().process_frame
		if i >= 0 and i % every == 0: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/%s/%04d.jpg" % [dir, n, i / every], .96)
func _fly() -> void:
	for s in shells.duplicate():
		s.p += s.v * DT; fx.shoot(s.id, s.p, s.v, s.v, s.big, s.mine, seen); s.t -= DT
		if s.t <= 0.: shells.erase(s); if s.to: hit(s.to, s.at, s.v, s.k)
	for m in darts.duplicate():
		m.t -= DT; if m.t <= 0.: darts.erase(m); if m.to: hit(m.to, m.at, m.v, 2.6); fx.secondary(m.to, m.at, .5)
		if m.t <= 0.: continue
		var goal: Vector3 = (m.to.transform * m.at) if m.to else m.end; var want: Vector3 = (goal - m.p) / maxf(m.t, .05); m.v = m.v.lerp(want, clampf(DT * (1.2 + 6. / maxf(m.t, .1)), 0., 1.)); m.p += m.v * DT; fx.missile(m.id, m.p, -m.v.normalized() * 30., Vector3.ZERO, 1, DT, seen)
func hit(e: ShipView, at: Vector3, v: Vector3, k: float) -> void:
	var d := (e.basis.inverse() * v).normalized(); fx.impact(e, at, at + d * 40., (-d + Vector3.UP * .4).normalized(), k, k > 2., false, k > 2.)
func skin(e: ShipView, u: float) -> Vector3:            ## a spot on the upper hull, u -.5 .. .5 along
	var L: float = ShipView.LEN[e.kind]; var best := Vector3(u * L, 0, 0); var y := -1e9
	for j in e.alive.size(): var c := e.cell_pos(j); if e.alive[j] and absf(c.x - u * L) < e.C * 1.5 and absf(c.z) < e.C * 2.5 and c.y > y: y = c.y; best = c + Vector3(0, e.C * .5, 0)
	return best
func aim(v: ShipView, at: Vector3) -> void:
	for t in v.turrets: var l: Vector3 = (v.transform * t.root.transform).affine_inverse() * at; t.yaw.rotation.y = atan2(-l.z, l.x); t.pitch.rotation.z = atan2(l.y, Vector2(l.x, l.z).length())
func gun(v: ShipView, m: int, to: ShipView, at: Vector3, k := 1.4) -> void:
	var r := v.fire(m); if r.is_empty(): return
	fx.shot(r[0], r[1], Vector3.ZERO, 11. if v.big else 1.); var goal: Vector3 = to.transform * at; var d: Vector3 = (goal - r[0]).normalized(); var sp_ := 5200. * (4. if v.big else 1.); ids += 1; shells.append({id = 9000 + ids, p = r[0], v = d * sp_, big = true, mine = true, t = r[0].distance_to(goal) / sp_, to = to, at = at, k = k})
func look(e: Vector3, at: Vector3, fov: float, up := Vector3.UP) -> void: cam.fov = fov; cam.look_at_from_position(e, at, up)
static func soft(x: float) -> float: x = clampf(x, 0., 1.); return x * x * (3. - 2. * x)
func flat(v: Vector3) -> Vector3: return Vector3(v.x, 0, v.z).normalized()

func earth() -> void:                      ## the hull slides by, then the world it circles
	size(0); var at := Space.arena(); await place(0, at); var E := Space.off(Space.systems[0].bodies[2].p, at).normalized(); var f := E; var r := f.cross(Vector3.UP).normalized(); var v := ship(0, Vector3.ZERO, (r + f * .35)); v.set_meta("thr", .55); var h := v.basis.x
	await roll("earth", 7., func(t: float): var k := soft(t / 7.); var a := lerpf(-.55, .28, k); var d := lerpf(170., 520., k); var e := (-f * cos(a) + h * sin(a)) * d + Vector3.UP * lerpf(18., 70., k); look(e, h * lerpf(95., 10., k) + Vector3.UP * lerpf(22., 34., k), lerpf(46., 42., k)))
func saturn() -> void:
	size(0); var b: Dictionary = {}; for q in Space.systems[0].bodies: if q.name == "토성": b = q
	var at := from(b, b.r * 2.6, .75, .42); await place(0, at); var f := Space.off(b.p, at).normalized(); var r := f.cross(Vector3.UP).normalized(); var v := ship(0, Vector3.ZERO, r); v.set_meta("thr", 1.); var w := ship(2, -r * 330. + f * 260. + Vector3.UP * 70., r); w.set_meta("thr", 1.); var x := ship(18, -r * 250. - f * 90. - Vector3.UP * 60., r); x.set_meta("thr", 1.)
	await roll("saturn", 5., func(t: float): var o := r * lerpf(-330., 330., t / 5.); v.position = o; w.position = o - r * 300. + f * 260. + Vector3.UP * 60.; x.position = o - r * 240. - f * 60. - Vector3.UP * 70.; look(-f * 900. + Vector3.UP * 60. + r * (lerpf(-40, 40, t / 5.)), r * lerpf(-60., 60., t / 5.) + Vector3.UP * 110., 44.))
func titan() -> void:                      ## eight kilometres
	size(1); var at := Space.arena(); await place(0, at); var E := Space.off(Space.systems[0].bodies[2].p, at).normalized(); var r := E.cross(Vector3.UP).normalized(); var v := ship(1, Vector3.ZERO, (r + E * .25)); var h := v.basis.x; var side := -v.basis.z if v.basis.z.dot(E) > 0. else v.basis.z; var c := ship(0); c.basis = v.basis; cam.near = 4.; v.set_meta("thr", .7); c.set_meta("thr", 1.)
	await roll("titan", 6.5, func(t: float): var k := t / 6.5; var s := lerpf(-900., 2500., k); c.position = h * (s + lerpf(120., 1500., k * k)) + side * 900. + Vector3.UP * 720.; var e := h * (s - 420.) + side * (1050. + 2600. * soft(k * 1.05)) + Vector3.UP * (800. + 900. * soft(k)); look(e, h * lerpf(s + 900., 600., soft(k)) + Vector3.UP * lerpf(560., 100., k), 52.))
func fleet() -> void:
	size(4); var b: Dictionary = {}; for q in Space.systems[0].bodies: if q.name == "목성": b = q
	var at := from(b, b.r * 3.2, .5, .22); await place(0, at); var f := Space.off(b.p, at).normalized(); var h := (-flat(f) + flat(f).cross(Vector3.UP) * .3).normalized(); var z := h.cross(Vector3.UP).normalized(); var big := ship(1, -h * 9000. - z * 5200. + Vector3.UP * 600., h); big.set_meta("thr", .8)
	var K := [[4, -300, 260, -150], [0, 1500, 60, 40], [17, 900, -420, -130], [2, 1250, 480, 60], [8, 1050, -210, 190], [10, 1900, 230, 90], [13, 700, 820, -60], [18, 1800, -190, -70], [14, 200, -820, 150], [29, -400, -1250, -60], [20, -900, 1150, 210], [19, -1100, -420, 420], [21, -1600, 480, 520], [25, -2600, -2100, 330], [24, -2300, 2000, 60], [5, 2150, 40, 10], [26, -3300, 700, -500]]
	var L := K.map(func(q): var s := ship(q[0], h * q[1] + z * q[2] + Vector3.UP * q[3], h); s.set_meta("thr", 1.); return [s, s.position]); cam.near = 3.
	await roll("fleet", 6.5, func(t: float): var k := t / 6.5; for q in L: q[0].position = q[1] + h * lerpf(-700., 1100., k); var e := h * lerpf(2900., 2500., k) + z * lerpf(-120., -420., k) + Vector3.UP * lerpf(150., 330., soft(k)); look(e, h * 300. + z * lerpf(0., 60., k) + Vector3.UP * 90., lerpf(46., 54., k)))
func duel(k: int, e: int, gap: float) -> Array:         ## our ship and an enemy across the Earth's light
	size(k); var at := Space.arena(); await place(0, at); var E := Space.off(Space.systems[0].bodies[2].p, at).normalized(); var r := flat(E.cross(Vector3.UP)); var v := ship(k, Vector3.ZERO, r); foe = ship(e, r * gap * .75 + flat(E) * gap * .66 + Vector3.UP * gap * .02, -r + flat(E) * .5); foe.hostile(); v.set_meta("thr", .3); return [v, r, flat(E)]
func guns() -> void:                       ## the battery of the big one
	var D := await duel(1, 26, 21000.); var v: ShipView = D[0]; var r: Vector3 = D[1]; var f: Vector3 = D[2]; foe.position = r * 15000. + f * 13000. + Vector3.UP * 1500.; aim(v, foe.position); var T := v.turrets.filter(func(t): return t.root.position.y > 0.); T.sort_custom(func(a, b): return a.root.position.x < b.root.position.x); var P := range(9).map(func(i): return skin(foe, rng.randf_range(-.36, .36))); var n := [0]; var c: Vector3 = T[T.size() / 2].root.position; var o: Vector3 = v.transform * c; print("PV turrets ", T.size(), " ", T.map(func(t): return t.root.position))
	await roll("guns", 4., func(t: float):
		aim(v, foe.position)
		if t > .35 + n[0] * .21: gun(v, T[n[0] % T.size()].m, foe, P[n[0] % 9], 4.); n[0] += 1
		var k := t / 4.; var sh := maxf(0., 1. - fposmod(t - .35, .21) * 9.) * float(t > .35) * 5.; look(r * lerpf(4300., 3700., k) - f * lerpf(1900., 1500., k) + Vector3.UP * (lerpf(1150., 1300., k) + sin(t * 91.) * sh), r * lerpf(1700., 2000., k) + f * 100. + Vector3.UP * 420., 50.))
func missiles() -> void:
	var D := await duel(14, 20, 2300.); var v: ShipView = D[0]; var r: Vector3 = D[1]; var f: Vector3 = D[2]; foe.position = r * 1500. + f * 1300. + Vector3.UP * 160.; foe.basis = frame(r * .9 - f * .35); var n := [0]
	await roll("missiles", 5., func(t: float):
		while n[0] < 30 and t > .2 + n[0] * .05:
			var i: int = n[0]; ids += 1; var o := v.transform * (skin(v, lerpf(-.3, .3, float(i % 7) / 6.)) + Vector3(0, 4, (i % 3 - 1) * 9.)); var d := (Vector3.UP * 1.3 + r * rng.randf_range(-.4, .7) + f * rng.randf_range(-.5, .5)).normalized(); darts.append({id = 500 + ids, p = o, v = d * rng.randf_range(220., 340.), t = rng.randf_range(2.8, 3.5), to = foe, at = skin(foe, rng.randf_range(-.4, .4)), end = Vector3.ZERO}); fx.shot(o, d, Vector3.ZERO, .45); n[0] += 1
		var k := soft((t - .9) / 2.6); look((-r * 300. - f * 260. + Vector3.UP * 60.).lerp(foe.position - r * 520. - f * 420. + Vector3.UP * 170., k), (r * 130. + Vector3.UP * 100.).lerp(foe.position + Vector3.UP * 10., soft((t - .6) / 1.8)), 50.))
func spinal() -> void:                     ## the big gun: a breath, then light
	var D := await duel(0, 20, 5200.); var v: ShipView = D[0]; var r: Vector3 = D[1]; var f: Vector3 = D[2]; var h := (r * .62 + f * .78).normalized(); v.basis = frame(h); var z := v.basis.z; foe.position = h * 2300.; foe.basis = frame(z + h * .3); var n := [false]
	await roll("spinal", 4.2, func(t: float):
		if t > 1.6 and not n[0]: n[0] = true; fx.spinal(v, 155., h, Vector3.ZERO, 1.); var p := Vector3(20, 0, 0); hit(foe, p, h * 9000., 5.); fx.secondary(foe, p, 1.6); fx.after(.35, func(): fx.secondary(foe, Vector3(-60, 5, 0), 1.3)); fx.after(.8, func(): fx.secondary(foe, Vector3(70, 5, 0), 1.2))
		var sh := maxf(0., 1. - absf(t - 1.6) * 1.2) * float(t > 1.6) * 4.; var k := t / 4.2; look(-h * lerpf(330., 260., k) + z * lerpf(95., 60., k) + Vector3.UP * lerpf(95., 80., k) + Vector3(sin(t * 71), sin(t * 83), sin(t * 97)) * sh, h * 900. + Vector3.UP * 20., lerpf(48., 40., k)))
func death() -> void:
	size(0); var at := Space.arena(); await place(0, at); var E := Space.off(Space.systems[0].bodies[2].p, at).normalized(); var r := flat(E.cross(Vector3.UP)); var f := flat(E); foe = ship(20, Vector3.ZERO, r + f * .4); foe.hostile(); foe.set_meta("thr", .2); foe.set_meta("dead", 1); var n := [false]; var L: float = ShipView.LEN[20]
	await roll("death", 6., func(t: float):
		if not n[0]: n[0] = true; fx.death(foe); hit(foe, skin(foe, .1), Vector3.DOWN + f, 3.); hit(foe, skin(foe, -.2), Vector3.DOWN + f, 3.)
		var k := t / 6.; look(-f * L * lerpf(1.15, 1.5, k) + r * L * lerpf(-.35, .25, k) + Vector3.UP * L * lerpf(.16, .34, k), Vector3.UP * L * .03, 46.))
func warp() -> void:                       ## the fold, and out of it in front of a black hole
	size(0); var g := find("궁수자리 A*"); var at := Space.arena(); await place(0, at); var c: Vector3 = Space.systems[g].at.normalized(); var v := ship(0, Vector3.ZERO, c); v.basis = frame(c); v.set_meta("thr", 1.); var u := v.basis.y; var z := v.basis.z
	await roll("warp", 6., func(t: float):
		if t < 1.8: nav.md = 3; nav.gl = g; nav.mf = 1.8; nav.mt = t
		else: nav.md = 4; nav.gl = g; nav.mf = 4.4; nav.mt = t - 1.8
		nav.fo = 3; var k := soft(t / 6.); look(-c * lerpf(420., 620., k) + u * lerpf(60., 110., k) + z * lerpf(190., 0., k), c * 400. + u * 60., 50. + 16. * sp.travel, u))
func hole() -> void:
	size(0); var g := find("궁수자리 A*"); var S: Dictionary = Space.systems[g].stars[0]; var d: Vector3 = Vector3(.95, .1, .16).normalized() * S.r * 19.; var at := [S.p[0] + d.x, S.p[1] + d.y, S.p[2] + d.z]; await place(g, at); var f := Space.off(S.p, at).normalized(); var r := f.cross(Vector3.UP).normalized(); var v := ship(0, Vector3.ZERO, r * .75 + f); v.set_meta("thr", .7); var h := v.basis.x
	await roll("hole", 7., func(t: float): var k := t / 7.; v.position = h * lerpf(-60., 130., k); look(-f * lerpf(820., 1000., k) + r * lerpf(-120., 60., k) + Vector3.UP * 150., Vector3.UP * 185. + r * lerpf(40., 70., k) + f * 100., 48.))
func nebula() -> void:
	size(0); var g := find("오리온 대성운"); var c: Vector3 = Space.systems[g].at.normalized(); await place(g, sp._landing(g, c, 2)); var r := c.cross(Vector3.UP).normalized(); var v := ship(3, Vector3.ZERO, c + r * .8); v.set_meta("thr", .8); var h := v.basis.x
	await roll("nebula", 4.5, func(t: float): var k := t / 4.5; v.position = h * lerpf(-80., 120., k); look(-c * 760. + r * lerpf(120., -60., k) + Vector3.UP * lerpf(120., 60., k), Vector3.UP * 60., 46.))

## rooms: a slow walk with the eye, from a place to another, looking from a point to another   ROOM:NAME:12 numbers:seconds
func inside(L: Array) -> void:
	Crew.none = OS.has_environment("EMPTY"); var port := 47440 + int(OS.get_environment("N")); main.play.call_deferred("127.0.0.1", "시험", true, 0, port, int(OS.get_environment("SHIP")), "spine", [0, 0, 0, 0], "new")
	while main.st.is_empty(): await get_tree().process_frame
	for i in 90: await get_tree().process_frame
	main.inside.enter(); var I: Interior = main.inside; var K: Decks = I.decks; I.force = {hot = 0, dark = 0., dgr = [], spool = 0., e = .9, heat = .3}; I.over.visible = false; main.hud.visible = false
	for q: String in L:
		var s := q.get_slice(":", 0); var n := q.get_slice(":", 1); var f := q.get_slice(":", 2).split_floats(","); var sec := float(q.get_slice(":", 3)); var T := Transform3D(); if K.R.has(s): var r: Dictionary = K.R[s]; K._deck(r.deck); K._new(s, r.T).poll(true); T = r.T
		var V := [Vector3(f[0], f[1], f[2]), Vector3(f[3], f[4], f[5]), Vector3(f[6], f[7], f[8]), Vector3(f[9], f[10], f[11])].map(func(x): return T * x); DirAccess.make_dir_recursive_absolute(dir + "/" + n); var N := int(sec * 60.)
		for i in range(-100, N):
			var k := clampf(float(i) / N, 0., 1.); var e: Vector3 = V[0].lerp(V[1], k); var d: Vector3 = V[2].lerp(V[3], soft(k)) - e; I.seated = false; I.seat_k = 0.; I.vel = Vector3.ZERO; I.pos = e - Vector3(0, I.EYE, 0); I.yaw = atan2(-d.z, d.x); I.pitch = atan2(d.y, Vector2(d.x, d.z).length()); if T != Transform3D(): K.place = s
			await get_tree().process_frame; main.hud.visible = false; I.over.visible = false
			if i >= 0 and i % every == 0: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/%s/%04d.jpg" % [dir, n, i / every], .96)
		print("PV ", n)
	print("PV DONE"); main.net.quit_server(); get_tree().quit()
