class_name DeckMap extends HudBase
## The map of the decks (M on foot) and the way to a chosen room: the first officer lets a strip of light run along the floor.
const GO := Color(.45, .85, 1.); const FILE := "user://decks.cfg"
var inside: Node; var K: Decks; var on := false; var deck := 2; var dest := ""; var been := {}; var area := Rect2(); var scale_ := 1.; var from := Vector2.ZERO; var hits: Array = []; var tabs: Array = []; var over_ := ""; var shut := Rect2()
var net := AStar3D.new(); var ids := {}; var way: Array = []; var left := 0.; var word := ""; var tick := 0.; var line := MeshInstance3D.new(); var mat := ShaderMaterial.new(); var drawn := []; var was := ""; var t := 0.; var hand := 1.
const SHADER := """shader_type spatial; render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never;
uniform vec3 tint : source_color; uniform float k = 1.0;
void fragment() { float a = fract((UV.x - TIME * 5.0) / 4.0), run = smoothstep(.35, 1.0, a) * smoothstep(1.0, .985, a), side = 1.0 - abs(UV.y * 2.0 - 1.0); ALBEDO = tint * (smoothstep(.0, .35, side) * .28 + run * smoothstep(.0, .6, side) * 1.5) * k; }"""

func setup(i: Node) -> void:
	inside = i; main = i.main; K = i.decks; font = main.hud.font; set_anchors_and_offsets_preset(PRESET_FULL_RECT); visible = false; mouse_filter = MOUSE_FILTER_STOP
	var sh := Shader.new(); sh.code = SHADER; mat.shader = sh; mat.set_shader_parameter("tint", GO); line.material_override = mat; line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; line.visible = false; i.vp.add_child(line)
	if OS.get_cmdline_user_args().is_empty() and not inside.away(): var c := ConfigFile.new(); if c.load(FILE) == OK: for s in c.get_value("decks", "been" + inside.plan, []): been[s] = true
	# every place on foot is a point, every step between two of them a line; decks lie further apart than they are, for stairs take time
	for d in 5: for c in K.sees[d]: var n := ids.size(); ids[Vector3i(c.x, c.y, d)] = n; net.add_point(n, _far(K._mid(Vector3i(c.x, c.y, d))))
	for q in ids:
		for w in [Vector2i(1, 0), Vector2i(0, 1)]: var b := Vector3i(q.x + w.x, q.y + w.y, q.z); if ids.has(b) and K.sees[q.z][Vector2i(q.x, q.y)].has(Vector2i(b.x, b.y)): net.connect_points(ids[q], ids[b])
	for k in K.towers:
		for d in 5:
			var q := Vector3i(K.towers[k].c.x, K.towers[k].c.y, d); var n := ids.size(); ids[k + str(d)] = n; net.add_point(n, _far(K.towers[k].T.origin + Vector3(0, K.D.y[d], 0)))
			if ids.has(q): net.connect_points(n, ids[q])
			if d: net.connect_points(n, ids[k + str(d - 1)])
	if K.D.bridge: return
	var hall := ids.size(); ids["hall"] = hall; net.add_point(hall, _far(Vector3(-54, 0, 6.5)))
	for c in [Vector3i(14, 5, 2), Vector3i(7, 5, 2)]: if ids.has(c): net.connect_points(hall, ids[c])
func _far(p: Vector3) -> Vector3: return Vector3(p.x, p.y * 2.4, p.z)
func title(s: String) -> String: return K.R[s].name if K.R.has(s) else "함교" if s == "bridge" else "원자로실" if s == "reactor" else K.R[s].name
func floor_of(s: String) -> int: return 2 if s in ["bridge", "reactor"] else K.R[s].deck
func shape(s: String) -> Rect2:                                         ## where a room lies: x forward, y to starboard
	if s == "bridge": return Rect2(-1, -8.5, 20, 17)
	if s == "reactor": return Rect2(-68.7, -14.6, 29.4, 29.2)
	var b: Array = K.R[s].rect; var c: float = K.D.cell; return Rect2(K.D.x0 + b[0] * c, K.D.z0 + b[1] * c, (b[2] - b[0]) * c, (b[3] - b[1]) * c).grow(-.8)

func open() -> void: on = true; visible = true; deck = K.deck; main.mouse(); main.sfx.play("click"); queue_redraw()
func close() -> void:
	if on: on = false; visible = false; main.sfx.play("click"); main.mouse()
func choose(s: String) -> void:
	dest = "" if dest == s else s; tick = 0.; main.sfx.play("click"); if dest: close(); inside.say("%s까지 안내" % title(dest)) if officer() else inside.say("안내 불가: 부함장 꺼짐")
func officer() -> bool: return inside.away() or not K.faults().any(func(f): return int(f[0]) == 7) and bool(main.st.me.get("xo", 0)) and not main.st.me.dark > 0
func input(e: InputEvent) -> bool:
	if not e is InputEventKey or not e.pressed or e.echo or inside.seated: return on and e is InputEventMouse
	if e.physical_keycode == KEY_M: close() if on else open(); return true
	if not on: return false
	if e.keycode in [KEY_ESCAPE, KEY_TAB]: close(); return true
	if e.keycode >= KEY_1 and e.keycode <= KEY_5: _floor(K.top() - (e.keycode - KEY_0)); return true
	return e.physical_keycode == KEY_E
func _floor(k: int) -> void:
	if K.has_deck(k) and k != deck: deck = k; main.sfx.play("click")
func _gui_input(e: InputEvent) -> void:
	accept_event()
	if e is InputEventMouse: over_ = ""; for h in hits: if h[0].has_point(e.position): over_ = h[1]
	if not e is InputEventMouseButton or not e.pressed: return
	if e.button_index == MOUSE_BUTTON_WHEEL_UP: _floor(deck - 1); return
	if e.button_index == MOUSE_BUTTON_WHEEL_DOWN: _floor(deck + 1); return
	if e.button_index != MOUSE_BUTTON_LEFT: return
	if shut.has_point(e.position): close(); return
	for q in tabs: if q[1].has_point(e.position): _floor(q[0]); return
	if over_: choose(over_)

# ------------------------------------------------------------------ the way
func update(dt: float) -> void:
	t += dt; tick -= dt; var p: String = K.place
	if p != was:
		was = p
		if (K.R.has(p) or p in inside.halls) and not been.has(p):
			been[p] = true; if OS.get_cmdline_user_args().is_empty() and not inside.away(): var c := ConfigFile.new(); c.load(FILE); c.set_value("decks", "been" + inside.plan, been.keys()); c.save(FILE)
	if inside.seated and on: close()
	if dest and p == dest: inside.say("%s 도착" % title(dest)); dest = ""
	if dest and tick <= 0.: tick = .25; _find()
	line.visible = dest != "" and way.size() > 1 and officer() and p != "duct"; if on: queue_redraw()
func _find() -> void:
	var p: Vector3 = inside.pos; var place: String = K.place; var a := -1; var first: Array = []
	if place == "deck": a = net.get_closest_point(_far(K._mid(Vector3i(K.cell.x, K.cell.y, K.deck)))); first = [p]
	elif K.towers.has(place): a = ids[place + str(K.deck)]
	elif place == "bridge": a = ids[Vector3i(19, 5, 2)]; first = [Vector3(-1, 0, 0)]
	elif place == "reactor": a = ids["hall"]; first = [p]
	elif K.R.has(place): a = ids[Vector3i(K.R[place].c.x, K.R[place].c.y, K.R[place].deck)]; first = [K.R[place].D]
	else: return
	var goals: Array = [Vector3i(19, 5, 2)] if dest == "bridge" else [Vector3i(14, 5, 2), Vector3i(7, 5, 2)] if dest == "reactor" else [Vector3i(K.R[dest].c.x, K.R[dest].c.y, K.R[dest].deck)]; var best: PackedInt64Array; var len_ := 1e9
	for g in goals:
		var r := net.get_id_path(a, ids[g]); var l := 0.; for i in r.size() - 1: l += net.get_point_position(r[i]).distance_to(net.get_point_position(r[i + 1]))
		if r.size() and l < len_: len_ = l; best = r
	if best.is_empty(): way = []; word = ""; line.mesh = null; return
	var door: Vector3 = Vector3(-1, 0, 0) if dest == "bridge" else (Vector3(-39.3, 0, 0) if best[best.size() - 1] == ids[goals[0]] else Vector3(-68.7, 0, 0)) if dest == "reactor" else K.R[dest].D
	var P: Array = first.duplicate(); var names := {}; for k in ids: names[ids[k]] = k
	left = 0.; word = ""; var d := K.deck; var here := true; var by := ""          # by: the first stairs or lift to take, the one to speak of
	for i in best.size():
		var k = names[best[i]]
		if k is String:
			if k == "hall":
				if place != "reactor":
					if here: P.append(Vector3(-39.3 if P.size() and P[-1].x > -54. else -68.7, 0, 0))
					word = "원자로실을 지나 · "; here = false
				elif i < best.size() - 1:                                   # round the core on the gallery, then out by the right door
					var fore: bool = names[best[i + 1]].x > 10; var w0 := atan2(p.z, p.x + 54.); var w1 := 0. if fore else PI; var turn := angle_difference(w0, w1)
					if absf(turn) > 2.4 and signf(turn) != hand: turn += TAU * hand          # half way round: keep to the side once shown
					hand = signf(turn)
					var steps := maxi(1, ceili(absf(turn) / .4))
					if absf(turn) > .12 or absf(p.x + 54.) < 7.: for j in steps + 1: var w := w0 + turn * j / steps; P.append(Vector3(-54 + 8.2 * cos(w), 0, 8.2 * sin(w)))          # outside the three columns
					P.append(Vector3(-39.3 if fore else -68.7, 0, 0))
				continue
			var n := int(k.right(1)); var tower: Dictionary = K.towers[k.left(-1)]
			if here and i < best.size() - 1 and names[best[i + 1]] is String: P.append(tower.T * Vector3(0, 0, -.1) + Vector3(0, K.D.y[d], 0)); here = false
			if not here: word = ("승강기로" if tower.kind == "lift" else "계단으로") + " %d층까지 · " % (K.top() - n) if by == "" or by == tower.name else word; by = tower.name if by == "" else by if by == tower.name else "-"
		elif here: P.append(K._mid(k))
	if here: P.append(door)
	if P.size() > 2 and first.size() and (P[2] - P[1]).dot(P[1] - P[0]) < -.01: P.remove_at(1)          # do not go back to the middle of the cell first
	way = P; for i in P.size() - 1: left += P[i].distance_to(P[i + 1])
	if not here: left = len_
	_lay(P)
func _lay(P: Array) -> void:
	if P == drawn: return
	drawn = P.duplicate(); line.mesh = null; if P.size() < 2: return
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); var at := 0.; var tot := 0.; for i in P.size() - 1: tot += P[i].distance_to(P[i + 1])
	at = -tot          # measured from the goal, so that the light runs on evenly while one walks
	for i in P.size() - 1:
		var a: Vector3 = P[i]; var b: Vector3 = P[i + 1]; var l := a.distance_to(b); if l < .02: continue
		var f := (b - a) / l; var n := f.cross(Vector3.UP).normalized() * .11; var up := Vector3(0, .035, 0)
		for q in [[a - n, at, 0.], [b - n, at + l, 0.], [b + n, at + l, 1.], [a - n, at, 0.], [b + n, at + l, 1.], [a + n, at, 1.]]: s.set_uv(Vector2(q[1], q[2])); s.add_vertex(q[0] + up)
		at += l
	line.mesh = s.commit()
func says() -> String: return "" if dest == "" else "안내 중단: 부함장 꺼짐" % title(dest) if not officer() else "%s · %s%d m" % [title(dest), word, roundi(left)]

# ------------------------------------------------------------------ the picture
func _at(x: float, z: float) -> Vector2: return from + Vector2(x, z) * scale_
func _draw() -> void:
	if not on: return
	var big := 1.25 if Gfx.touch else 1.; UiKit.wall(self, Rect2(Vector2.ZERO, size), .5); UiKit.plate(self, Rect2(size.x * .04 - 30, 106, size.x * .92 + 60, size.y - 106 - 14), "panel"); hits.clear(); tabs.clear()
	var b := shape("bridge") if inside.halls else shape(K.D.bridge); for r in K.D.rooms: if r.deck == deck or not inside.halls: b = b.merge(shape(r.slug))
	area = Rect2(size.x * .04, 140, size.x * .92, size.y - 140 - 86); var whole := Rect2(-122, -36, 146, 72).merge(b) if inside.halls else b.grow(4); scale_ = minf(area.size.x / whole.size.x, area.size.y / whole.size.y); from = area.get_center() - whole.get_center() * scale_
	put(head, Vector2(area.position.x, 48), "층 지도", TX, 24); put(font, Vector2(area.position.x + 104, 47), "가 본 곳 %d / %d" % [been.size(), K.D.rooms.size() + inside.halls.size()], DIM.lightened(.2), 14)
	var x := area.position.x
	for i in [4, 3, 2, 1, 0].filter(K.has_deck):
		var s: String = K.D.names[i]; var w := font.get_string_size(s, 0, -1, 15).x + 24; var r := Rect2(x, 66, w, 32 if not Gfx.touch else 38); tabs.append([i, r]); x += w + 8
		UiKit.plate(self, r, "key_on" if i == deck else "key")
		put(font, r.position + Vector2(12, r.size.y / 2 + 5), s, TX if i == deck else DIM.lightened(.25), 15)
		if i == K.deck: draw_circle(r.position + Vector2(w - 6, 6), 3, Color.WHITE)
	shut = Rect2(area.end.x - 92, 28, 92, 36); UiKit.plate(self, shut, "key"); put(font, shut.position + Vector2(46, 23), "닫기" if Gfx.touch else "닫기  M", TX, 15, 1)
	var c := scale_ * 1.5
	for q in K.sees[deck]:
		var m: Vector3 = K._mid(Vector3i(q.x, q.y, deck)); var p := _at(m.x, m.z)
		for w in [Vector2i(1, 0), Vector2i(0, 1)]:
			if K.sees[deck][q].has(q + w): var n: Vector3 = K._mid(Vector3i(q.x + w.x, q.y + w.y, deck)); draw_line(p, _at(n.x, n.z), Color(.20, .27, .33), c * 2.)
		draw_rect(Rect2(p - Vector2(c, c), Vector2(c, c) * 2), Color(.20, .27, .33))
	var L: Array = K.D.rooms.filter(func(r): return r.deck == deck).map(func(r): return r.slug); if deck == 2: L += inside.halls
	for s in L:
		var r := shape(s); var q := Rect2(_at(r.position.x, r.position.y), r.size * scale_).grow(-1.5); var known: bool = been.has(s); var aim_: bool = s == dest; hits.append([q, s])
		var bad: bool = K.faults().any(func(f): return K.fault_room(int(f[0])) == s); if bad: draw_rect(q, Color(1, .25, .15, .30 + .22 * sin(t * 6)))
		draw_rect(q, Color(GO, .28) if aim_ else Color(.30, .40, .47, .42) if known else Color(.30, .40, .47, .12)); draw_rect(q, GO if aim_ or s == over_ else Color(.5, .62, .7, .75 if known else .32), false, 2. if aim_ or s == over_ else 1.)
		var n := tt(title(s)); var z := int(14 * big); while z > 12 and font.get_string_size(n, 0, -1, z).x > q.size.x - 6: z -= 1
		put(font, q.get_center() + Vector2(0, z * .36), n, TX if known or aim_ or s == over_ else DIM.lightened(.18), z, 1)
		var D: Vector3 = K.R[s].D if K.R.has(s) else Vector3(-1, 0, 0); if K.R.has(s): draw_circle(_at(D.x, D.z), 2.5, Color(.75, .85, .9, .8))
	for k in K.towers:
		var o: Vector3 = K.towers[k].T * Vector3(0, 0, 2.6 if K.towers[k].kind == "stairs" else 1.2); var p := _at(o.x, o.z); draw_rect(Rect2(p - Vector2(20, 11) * big, Vector2(40, 22) * big), Color(.10, .24, .19, .95)); put(font, p + Vector2(0, 4), "승강기" if K.towers[k].kind == "lift" else "계단", Color(.55, .95, .72), int(11 * big), 1)
	if dest and way.size() > 1 and deck == K.deck and officer():
		var W := PackedVector2Array(); for p in way: W.append(_at(p.x, p.z))
		draw_polyline(W, GO, 3., true)
	if deck == K.deck and K.place != "duct":
		var p := _at(inside.pos.x, inside.pos.z); var f := Vector2(cos(inside.yaw), -sin(inside.yaw)); var n := f.orthogonal(); draw_circle(p, 13 + sin(t * 4) * 2, Color(1, 1, 1, .16)); draw_colored_polygon(PackedVector2Array([p + f * 12, p - f * 7 + n * 7, p - f * 3, p - f * 7 - n * 7]), Color.WHITE)
	put(font, Vector2(size.x / 2, size.y - 40), says() if dest else "방을 누르면 길 안내" if Gfx.touch else "방 클릭: 길 안내    1~%d: 층" % K.D.names.filter(func(q): return q != "").size(), GO if dest else DIM.lightened(.35), 15, 1)
	put(font, Vector2(_at(whole.end.x, 0).x, _at(0, whole.position.y + 6).y), "뱃머리 →", DIM, 12, 2)
