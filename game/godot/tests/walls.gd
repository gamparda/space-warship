extends Node
## What one sees and what one walks into must be the same thing, everywhere aboard.   -- --walls OUTDIR PORT [deck numbers]
## Walks every place on foot in the mind (a grid of steps, every door open) and shoots rays along each step: through = one walks through something drawn;
## air = one is stopped by nothing to be seen; hole = one stands on nothing drawn.
const G := .2
var main: Node3D; var dir := ""; var I: Interior; var K: Decks; var T: Array = []; var H := {}; var found := {}; var trod := {}; var pts := {}; var trodden := {}
func add(n: MeshInstance3D, X: Transform3D, w: String) -> void:
	if n.mesh == null: return
	var hard := ArrayMesh.new()                                         # cloth gives way, dirt and notes lie flat
	for k in n.mesh.get_surface_count(): var m := n.mesh.surface_get_material(k); if m == null or not String(m.resource_name) in ["cloth", "mark", "note", "sign", "water"]: hard.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, n.mesh.surface_get_arrays(k))
	var t: TriangleMesh = hard.generate_triangle_mesh() if hard.get_surface_count() else null
	var b: AABB = X * n.mesh.get_aabb(); var i := T.size(); T.append([t, X.affine_inverse(), w, b, X, n.mesh.generate_triangle_mesh()])
	for x in range(floori(b.position.x / 2.), floori(b.end.x / 2.) + 1): for z in range(floori(b.position.z / 2.), floori(b.end.z / 2.) + 1): var c := Vector2i(x, z); (H.get_or_add(c, []) as Array).append(i)
func ray(a: Vector3, b: Vector3, all := false) -> Array:                              ## [where, piece, normal] of the nearest thing
	var best := []; var bd := 1e9; var done := {}; var box := AABB(a, Vector3.ZERO).expand(b).grow(.01)
	for c in [Vector2i(floori(a.x / 2.), floori(a.z / 2.)), Vector2i(floori(b.x / 2.), floori(b.z / 2.))]:
		for i in H.get(c, []):
			if done.has(i): continue
			done[i] = true; var q: Array = T[i]; if not shows(q[2], a) or not (q[3] as AABB).grow(.01).intersects(box): continue
			if (q[5] if all else q[0]) == null: continue
			var h: Dictionary = (q[5] if all else q[0]).intersect_segment(q[1] * a, q[1] * b); if h.is_empty(): continue
			var p: Vector3 = q[4] * h.position; var d := p.distance_to(a); if d < bd: bd = d; best = [p, q[2], (q[4].basis * h.normal).normalized()]
	return best
func shows(w: String, a: Vector3) -> bool:                               ## is this piece drawn at all while one stands there
	var s := w.get_slice("/", 0); if s == K.place: return true
	if s.begins_with(K.D.pre) and not K.R.has(s): return absf(K.D.y[int(s.right(1))] - a.y) < 3.2 and (K.place == "deck" or K.towers.has(K.place) or not K.R.has(K.place) or a.distance_to(K.R[K.place].D) < 3.)
	if K.R.has(s): return K.place in ["deck", "bridge", "reactor"] and K.R[s].deck == K.deck and a.distance_to(K.R[s].D) < 2.4
	if K.towers.has(s): return K.place == "deck" and Vector2(a.x - K.towers[s].T.origin.x, a.z - K.towers[s].T.origin.z).length() < 2.4
	return true
func at(p: Vector3) -> bool:                                            ## could one stand there
	I.pos = p; K.cell = K.cell_at(p); K.place = K.where(p); K._zones(p); return I.can(p)
func note(k: String, w: String, p: Vector3, more := "") -> void:
	var c := "%s %s %d,%d" % [k, w, floori(p.x / 1.5), floori(p.z / 1.5)]; if not found.has(c): found[c] = [0, p, more, K.where(p)]
	found[c][0] += 1
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--walls"); dir = a[i + 1]; var only: Array = Array(a.slice(i + 3)).map(func(x): return int(x))
	main.play.call_deferred("127.0.0.1", "시험", true, 0, int(a[i + 2]), int(OS.get_environment("SHIP")), "spine", [0, 0, 0, 0], "new")
	while main.st.is_empty(): await get_tree().process_frame
	await get_tree().create_timer(1.5).timeout; if OS.get_environment("SHIP_PLAN") == "_st": main.inside.port = {hb = 0, n = "정박지"}
	main.inside.enter(); I = main.inside; K = I.decks; await get_tree().create_timer(1.).timeout; main.net.set_process(false); I.seated = false; I.seat_k = 0.; main.set_process(false); K.shut = ""; K.crew.queue_free(); var fake := Crew.new(K); K.crew = fake
	for d in 5:
		if not K.has_deck(d): continue
		K._deck(d).poll(true)
		while not K._deck(d).ready_: K.passage[d].poll(true); await get_tree().process_frame
		K._deck(d)
	for r in K.D.rooms: if r.slug != "wc" and Room.exists(r.slug) and (only.is_empty() or r.deck in only): await up(K._new(r.slug, r.T))
	for m in ["lift", "duct", K.D.stairs]: if Room.exists(m) and (m == K.D.stairs or K.lifts.size()): await up(K._new(m, Transform3D.IDENTITY))
	for d in 5: if K.passage[d]: await up(K.passage[d])
	for k in K.leaf: K._leaf(k, 1.)
	for s in K.rooms:
		var r: Room = K.rooms[s]; r.open = 1.; if r.by_cell: gather(r, r.transform, s); continue
		if K.R.has(s): r.update(.001, Vector3(0, 1.6, 1), main.st.me, 1.); if r.slide: r.slide.position = r.home + Room.X * (r.dw + .02)
		if K.R.has(s): gather(r, K.R[s].T, s)
	for k in K.towers:
		var t: Dictionary = K.towers[k]; var r: Room = K.rooms.get(K._made(t)); if r == null: continue
		for d in 5: t.open[d] = 1.; var n: Node3D = r.P.get("Slide%d" % d); if n: n.position = Vector3(1.22, K.D.y[d], -.10)
		if t.kind == "stairs": gather(r, t.T, k)
		else:
			if r.slide: r.slide.position = r.home + Room.X * 1.22
			for d in 5: gather(r, Transform3D(t.T.basis, Vector3(t.T.origin.x, K.D.y[d], t.T.origin.z)), k)
	if I.halls:
		for d in I.doors: d.open = 1.; for k in 2: d.L[k].position.z += (1. if k else -1.) * 1.6
		if I.wc:
			for w in I.wc.slides: w.open = 1.; w.n.position = w.home + (Vector3(w.w + .02, 0, 0) if w.axis == "x" else Vector3(0, 0, -w.w - .02))
			for w in I.wc.stalls: w.n.rotation.y = w.open * 1.72
			for w in I.wc.P: add(I.wc.P[w], I.wc.P[w].transform, "wc/" + w)
		for w in I.room_m: add(I.room_m[w], I.room_m[w].transform, w)
	print("WALLS %d pieces" % T.size())
	for d in 5: if K.has_deck(d) and (only.is_empty() or d in only): sweep(d)
	var L := found.keys(); L.sort_custom(func(x, y): return found[x][0] > found[y][0]); var out := []
	for k in L: var f: Array = found[k]; out.append([k.get_slice(" ", 0), k.get_slice(" ", 1), f[0], f[3], snappedf(f[1].x, .01), snappedf(f[1].y, .01), snappedf(f[1].z, .01), f[2]])
	FileAccess.open(dir + "/walls.json", FileAccess.WRITE).store_string(JSON.stringify(out)); if OS.has_environment("PHOTO"): await photos()
	FileAccess.open(dir + "/pts.json", FileAccess.WRITE).store_string(JSON.stringify(pts)); FileAccess.open(dir + "/trod.json", FileAccess.WRITE).store_string(JSON.stringify(trodden)); print("WALLS DONE %d places" % out.size()); main.net.quit_server(); get_tree().quit()
func up(r: Room) -> void:
	while r and not r.ready_: r.poll(true); await get_tree().process_frame
func gather(r: Room, X: Transform3D, s: String) -> void:
	for k in r.P: if (r.P[k].visible or r.by_cell) and not r.moves.any(func(m): return m[0] == r.P[k]) and not "Stall" in k: add(r.P[k], X * r.P[k].transform, s + "/" + k)
func sweep(d: int) -> void:
	var y: float = K.D.y[d]; K.deck = d; I.pos.y = y; var seen := {}; var todo := []; var u := Time.get_ticks_msec()
	for r in K.D.rooms: if r.deck == d: var o: Vector3 = Decks.OUT[r.side]; todo.append(r.D - o * .8); todo.append(r.D + o * 1.15)
	var q := []; for p in todo:
		var c := Vector2i(roundi(p.x / G), roundi(p.z / G)); var ok := false
		for e in [Vector2i.ZERO, Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]: if at(Vector3((c.x + e.x) * G, y, (c.y + e.y) * G)): seen[c + e] = y; q.append(c + e); ok = true; break
		if not ok: note("shutout", K.where(p), p)
	var n := 0
	while n < q.size():
		var c: Vector2i = q[n]; n += 1; var h: float = seen[c]; var p := Vector3(c.x * G, h, c.y * G)
		K.place = K.where(p); trodden[K.place] = trodden.get(K.place, 0) + 1
		if [Vector3.ZERO, Vector3(.07, 0, .03), Vector3(-.05, 0, .06), Vector3(.02, 0, -.08), Vector3(-.09, 0, -.03)].all(func(o): return ray(p + o + Vector3(0, .35, 0), p + o - Vector3(0, .3, 0)).is_empty()): note("hole", K.where(p), p)
		for e in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var c2: Vector2i = c + e; var w := Vector3(e.x, 0, e.y); var p2 := p + w * G; I.pos = p
			var mid := p + w * G * .5; var free := at_from(p, mid); var y2 := I.pos.y; if free: free = at_from(Vector3(mid.x, y2, mid.z), p2); y2 = I.pos.y
			if free:
				p2.y = y2
				if absf(y2 - y) < 3.2 and not seen.has(c2): seen[c2] = y2; q.append(c2)
				for z in [.35, .55, 1., 1.5]:
					if z < .5 and (K.towers.has(K.place) or absf(y2 - h) > .02): continue
					var r := ray(p + Vector3(0, z, 0), p2 + Vector3(0, z, 0)); if r.is_empty(): r = ray(p2 + Vector3(0, z, 0), p + Vector3(0, z, 0))
					if r.size() and absf(r[2].y) < .6: note("through", r[1], r[0], "h%.1f" % z); dot(r, h)
			else:
				var any := false
				for z in [.08, .3, .6, .9, 1.3, 1.7]:
					for s in [0., .5, -.5]: if ray(p + Vector3(0, z, 0), p + Vector3(0, z, 0) + w.rotated(Vector3.UP, s) * .8).size(): any = true; break
					if any: break
				if not any:                                                 # a table top, a rail, a sofa: look closely before calling it nothing
					for z in range(1, 20):
						for s in [0., .3, -.3, .7, -.7, 1.05, -1.05]: if ray(p + Vector3(0, z * .1 - .03, 0), p + Vector3(0, z * .1 - .03, 0) + w.rotated(Vector3.UP, s) * .75, true).size(): any = true; break
						if any: break
				if not any and ray(p2 + Vector3(0, .35, 0), p2 - Vector3(0, .3, 0), true).is_empty(): any = true          # an edge one would fall from
				if not any: note("air", K.where(p), p, "%d,%d" % [e.x, e.y])
	trod[d] = seen
	print("WALLS deck %d: %d steps, %d ms" % [d, n, Time.get_ticks_msec() - u])
func dot(r: Array, h: float) -> void:
	var s: String = r[1].get_slice("/", 0); var q: Vector3 = K.R[s].I * r[0] if K.R.has(s) else r[0]; var b: float = K.D.y[K.R[s].deck] if K.R.has(s) else 0.
	if K.R.has(s) or s in ["wc", "bridge", "reactor"]: (pts.get_or_add(r[1], []) as Array).append([snappedf(q.x, .001), snappedf(q.z, .001), snappedf(h - b, .01), snappedf(q.y - h + b, .01)])
func at_from(a: Vector3, b: Vector3) -> bool:                          ## one step, as the walker takes it; leaves I.pos there
	I.pos = a; K.place = K.where(a); K._zones(a); if not I.can(Vector3(b.x, a.y, b.z)): return false
	var g := I.ground(Vector3(b.x, a.y, b.z)); I.pos = Vector3(b.x, g, b.z); return true
func photos() -> void:                                                  ## one stands near every odd place and looks at it; the same room is looked at once in all ships
	var kinds := OS.get_environment("PHOTO").split(","); var had := {}; main.hud.visible = false; I.over.visible = false; var list := []; var least := int(OS.get_environment("LEAST")) if OS.has_environment("LEAST") else 1
	var sum := {}
	for k in found:
		var f: Array = found[k]; var kind: String = k.get_slice(" ", 0); if not kind in kinds: continue
		var where: String = f[3]; var q: Vector3 = (K.R[where].I * f[1]) if K.R.has(where) else f[1]; var c := "%s %s %s %d %d" % [kind, k.get_slice(" ", 1), where, roundi(q.x / 2.5), roundi(q.z / 2.5)]
		if not sum.has(c) or f[0] > sum[c][1][0]: sum[c] = [(sum[c][0] if sum.has(c) else 0), f, q, kind, k.get_slice(" ", 1)]
		sum[c][0] += f[0]
	var n := 0; var me: Dictionary = main.st.me; main.net.set_process(false)          # the server has long given us up
	for c in sum:
		if sum[c][0] < least: continue
		var f: Array = sum[c][1]; var h: Vector3 = f[1]; h.y += .9 if sum[c][3] == "air" else 0.; var best := Vector3.INF; var bs := -1e9; var d := clampi(roundi((10. - f[1].y + .5) / 5.), 0, 4)
		if sum[c][3] == "air": var e: PackedStringArray = f[2].split(","); h += Vector3(int(e[0]), 0, int(e[1])) * .45
		for a in range(-14, 15): for b in range(-14, 15):
			var g := Vector2i(roundi(h.x / G) + a, roundi(h.z / G) + b); for t in trod: if trod[t].has(g):
				var p := Vector3(g.x * G, trod[t][g], g.y * G); if absf(p.y - f[1].y) > 2.: continue
				var l := Vector2(p.x - h.x, p.z - h.z).length(); if l < .9 or l > 2.7 or K.where(p) != f[3]: continue
				I.pos = p; K.place = f[3]; K.deck = d; var eye := p + Vector3(0, 1.6, 0); var see := ray(eye, h + (eye - h).normalized() * .06); var v := -absf(l - 1.9) - (4. if see.size() else 0.); if v > bs: bs = v; best = p
		if best == Vector3.INF: continue
		I.pos = best; I.vel = Vector3.ZERO; var g2 := h - best - Vector3(0, 1.6, 0); I.yaw = atan2(-g2.z, g2.x); I.pitch = atan2(g2.y, Vector2(g2.x, g2.z).length()); I.force = {hot = 0, dark = 0., dgr = [], spool = 0., e = .9, heat = .3}
		for i in 14: I.update(.06, me); await get_tree().process_frame
		await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); im.resize(640, 360); var m := I.cam.unproject_position(h) / Vector2(I.vp.size) * Vector2(640, 360)
		for z in range(-9, 10): for w in [Vector2(z, 0), Vector2(0, z)]: var x := Vector2i(m + w); if absi(z) > 3 and x.x >= 0 and x.x < 640 and x.y >= 0 and x.y < 360: im.set_pixelv(x, Color(1, 0, 1))
		im.save_jpg("%s/%s_%s_%03d_%d.jpg" % [dir, sum[c][3], f[3], n, sum[c][0]]); print("PHOTO %03d %s %s n%d local %s world %s h %s" % [n, sum[c][3], sum[c][4], sum[c][0], sum[c][2].snappedf(.01), h.snappedf(.01), f[2]]); n += 1
