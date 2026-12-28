class_name ReplayUI extends HudBase
## The screen over a replay: names over the ships, who is there, a map, the time. A computer has keys and small keys to press, a tablet big ones and fingers.
var re: Replay; var dragged := 0.; var told := 0.; var word := ""; var bar := Control.new(); var row := HBoxContainer.new(); var roll := Control.new(); var chart := Control.new(); var over := Control.new(); var big_map := false; var rolled := 0.; var show_roll := true
var B := {}; var spot: Array = []; var L_: Array = []; var fold := 0; var span := 5e4; var heart := Vector3.ZERO; var hover := -1.; var fingers := {}; var gap := 0.; var helpv := false; var marks: Array = []; var tall := 26.; var wt := 268.

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; font = letters(500); main = re.main; var g := Gfx.touch; tall = 40. if g else 26.; wt = 290. if g else 268.; show_roll = not g
	over.mouse_filter = MOUSE_FILTER_IGNORE; add_child(over); over.set_anchors_and_offsets_preset(PRESET_FULL_RECT); over.draw.connect(_over)
	for q in [[roll, _roll, _roll_in], [chart, _chart, _chart_in], [bar, _bar, _bar_in]]: add_child(q[0]); q[0].draw.connect(q[1]); q[0].gui_input.connect(q[2]); q[0].mouse_filter = MOUSE_FILTER_STOP; q[0].clip_contents = true
	bar.clip_contents = false; bar.mouse_exited.connect(func(): hover = -1.); row.add_theme_constant_override("separation", 8 if g else 5); add_child(row)
	for q in ([["back", "10초 뒤로", func(): re.seek(re.T - 10.)], ["play", "멈춤", func(): re.play(not re.on)], ["fore", "10초 앞으로", func(): re.seek(re.T + 10.)], ["slow", "느리게", func(): re.faster(-1)], ["rate", "1배속", func(): re.speed = 1.], ["fast", "빠르게", func(): re.faster(1)], null, ["m3", "자동", func(): re.set_mode(Replay.AUTO)], ["m1", "추적", func(): re.set_mode(Replay.FOLLOW)], ["m0", "자유", func(): re.set_mode(Replay.FREE)], ["m2", "전장", func(): re.set_mode(Replay.WHOLE)], null,
			["names", "이름", func(): re.names = not re.names], ["paths", "탄도", func(): re.paths = not re.paths]] + ([["list", "함선", func(): show_roll = not show_roll]] if g else [["help", "조작법", func(): helpv = not helpv]]) + [["clean", "화면만", func(): clean(true)], ["shut", "나가기", main.close_replay]]):
		if q == null: var s := Control.new(); s.custom_minimum_size.x = 10; row.add_child(s); continue
		var b := Button.new(); b.text = q[1]; b.focus_mode = FOCUS_NONE; b.add_theme_font_size_override("font_size", 15 if g else 13); UiKit.dress(b, "key", Vector4(14, 11, 14, 12) if g else Vector4(11, 6, 11, 7)); b.toggle_mode = q[0] in ["m0", "m1", "m2", "m3", "names", "paths", "list", "help"]; b.pressed.connect(q[2]); row.add_child(b); B[q[0]] = b
	B.rate.custom_minimum_size.x = 74; B.play.custom_minimum_size.x = 64; var R := re.R; var seen := {}
	for i in R.nE:                                   # what is worth a mark on the time bar
		var y := R.Ei[i * 10 + 1] & 255; var sp := R.Ei[i * 10 + 1] >> 8 & 255; var o := R.Ei[i * 10 + 2] & 0xFFFF; var t := R.Ef[i * 10]
		if y == 6: marks.append([t, 0, o])
		elif y == 1 and sp in [1, 4, 5] and R.Ei[i * 10 + 3] > 0 and t - seen.get(o, -9.) > 1.: seen[o] = t; marks.append([t, 1, o])
		elif y == 15: marks.append([t, 2, R.Ei[i * 10 + 1] >> 16 & 0xFFFF])
func say(t: String) -> void: word = t; told = 2.2
func clean(v: bool) -> void: re.clean = v; for c in [row, bar, roll, chart]: c.visible = not v; if v: say("화면을 누르면 돌아옵니다" if Gfx.touch else "H를 누르면 돌아옵니다")
func order() -> Array:                               ## ours first, those still there before the wrecks
	var L := re.now.keys().filter(func(k): return k is int and not re.now[k].sham); L.sort_custom(func(a, b): return _rank(a) < _rank(b) if _rank(a) != _rank(b) else a < b); return L
func _rank(k: int) -> int: return (0 if k == re.me else 1 if re.ally(k) else 3) + (0 if re.alive(k) else 10)
func where(p: Vector3) -> Vector3:                   ## x, y on the screen; z: how far in front, below 0 behind
	var c: Camera3D = main.cam; var z := -(c.basis.z.dot(p - c.position)); if z <= c.near: return Vector3(-1e5, -1e5, -1.)
	var q := c.unproject_position(p); return Vector3(q.x, q.y, z)
func closest() -> int:                               ## the ship nearest to the lens
	var best := -1; var bd := 1e30
	for k in re.now: if k is int and re.now[k].alive: var d: float = re.now[k].at.distance_to(re.O + main.cam.position); if d < bd: bd = d; best = k
	return best
static func clock(t: float) -> String: return "%d:%02d" % [int(t) / 60, int(t) % 60]

func refresh(dt: float) -> void:
	var z := size; var g := Gfx.touch; told -= dt; row.reset_size(); row.position = Vector2(maxf(8., (z.x - row.size.x) / 2.), z.y - row.size.y - (14. if g else 12.)); bar.size = Vector2(z.x - 48., 34. if g else 26.); bar.position = Vector2(24, row.position.y - bar.size.y - 4.)
	var bottom := bar.position.y - 10.; L_ = order(); var most := bottom - 20.; roll.visible = show_roll and not re.clean; roll.position = Vector2(14, 14); roll.size = Vector2(wt, minf(most if not g else most * .62, L_.size() * tall + 44.)); rolled = clampf(rolled, 0., maxf(0., L_.size() * tall + 44. - roll.size.y))
	var m := minf(z.x, bottom) * .86 if big_map else (190. if g else 250.); chart.size = Vector2(m * 1.35 if big_map else m, m); chart.position = Vector2(z.x - chart.size.x - 14., bottom - m) if not big_map else (Vector2(z.x, bottom) - chart.size) / 2.
	B.play.text = "멈춤" if re.on else "재생"; B.rate.text = "%s배속" % String.num(re.speed, 2).trim_suffix(".0"); for i in 4: B["m%d" % i].set_pressed_no_signal(re.mode == i)
	B.names.set_pressed_no_signal(re.names); B.paths.set_pressed_no_signal(re.paths); if B.has("list"): B.list.set_pressed_no_signal(show_roll)
	if B.has("help"): B.help.set_pressed_no_signal(helpv)
	var w := Vector3.ZERO; if not g: w = Vector3(float(_k(KEY_D)) - float(_k(KEY_A)), float(_k(KEY_E)) - float(_k(KEY_Q)), float(_k(KEY_W)) - float(_k(KEY_S)))
	re.push = w * (6. if _k(KEY_SHIFT) else 1.); if w != Vector3.ZERO and re.mode != Replay.FREE: re.set_mode(Replay.FREE)
	for c in [over, roll, chart, bar]: c.queue_redraw()
func _k(k: int) -> bool: return Input.is_physical_key_pressed(k)
func key(e: InputEventKey) -> bool:
	match e.physical_keycode:
		KEY_SPACE when not e.echo: re.play(not re.on)
		KEY_LEFT: re.seek(re.T - (1. if e.shift_pressed else 10.))
		KEY_RIGHT: re.seek(re.T + (1. if e.shift_pressed else 10.))
		KEY_MINUS, KEY_BRACKETLEFT, KEY_DOWN: re.faster(-1)
		KEY_EQUAL, KEY_BRACKETRIGHT, KEY_UP: re.faster(1)
		KEY_1: re.set_mode(Replay.AUTO)
		KEY_2: re.set_mode(Replay.FOLLOW)
		KEY_3: re.set_mode(Replay.FREE)
		KEY_4: re.set_mode(Replay.WHOLE)
		KEY_TAB: re.mode = Replay.FOLLOW; re.next(-1 if e.shift_pressed else 1)
		KEY_H when not e.echo: clean(not re.clean)
		KEY_M when not e.echo: big_map = not big_map
		KEY_N when not e.echo: re.names = not re.names
		KEY_B when not e.echo: re.paths = not re.paths
		KEY_F1 when not e.echo: helpv = not helpv
		KEY_F11 when not e.echo: Opt.put("full", not Opt.v.full); Opt.window()
		KEY_ESCAPE when not e.echo:
			if helpv: helpv = false
			elif re.clean: clean(false)
			elif big_map: big_map = false
			else: main.close_replay.call_deferred()
		_: return false
	return true
func hand(e: InputEvent) -> void:                    ## one finger turns the view, two change the distance; in the free view they also go along
	if e is InputEventScreenTouch:
		if e.pressed: fingers[e.index] = e.position; dragged = 0. if fingers.size() == 1 else 99.
		else:
			fingers.erase(e.index)
			if fingers.is_empty() and dragged < 14.:
				if re.clean: clean(false)
				else: var k := re.nearest(e.position, 60.); if k >= 0: re.follow(k); re.mode = Replay.FOLLOW
		gap = 0.
	elif e is InputEventScreenDrag and fingers.has(e.index):
		fingers[e.index] = e.position; dragged += e.relative.length()
		if fingers.size() == 1: re.turn(e.relative)
		elif fingers.size() == 2:
			var P: Array = fingers.values(); var d: float = P[0].distance_to(P[1])
			if gap > 0.:
				if re.mode == Replay.FREE: var f := re.fwd(); re.eye += (f * (d - gap) - f.cross(Vector3.UP).normalized() * e.relative.x * .5 + Vector3.UP * e.relative.y * .5) * re.pace * .02
				else: re.zoom(gap / maxf(d, 1.))
			gap = d

# ------------------------------------------------------------------ over the ships
func _flag(c: CanvasItem, p: Vector2, k: int, w: float, a: float, turn := 0.) -> void:
	var t := re.R.icon(int(re.R.ships[k][0])); var z := Vector2(w, w * t.get_height() / t.get_width()); var col := re.col(k); if not re.alive(k): col = col.darkened(.55)
	c.draw_set_transform(p, turn); c.draw_texture_rect(t, Rect2(-z / 2. + Vector2(1, 1), z), false, Color(0, 0, 0, a * .7)); c.draw_texture_rect(t, Rect2(-z / 2., z), false, Color(col, a)); c.draw_set_transform(Vector2.ZERO)
func _say(c: CanvasItem, f: Font, p: Vector2, t: String, col: Color, sz: int, al := 0) -> float:
	var w := f.get_string_size(t, 0, -1, sz).x; p.x -= w * al * .5; c.draw_string_outline(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, 4, Color(0, 0, 0, .65 * col.a)); c.draw_string(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, col); return w
func _over() -> void:
	var z := size; var g := Gfx.touch
	if told > 0. and word: _say(over, letters(600), Vector2(z.x / 2, z.y * .2), word, Color(TX, minf(1., told)), 18 if g else 16, 1)
	if re.clean: return
	if re.names:
		var Q := []
		for k in re.now: if k is int: var q := where(re.now[k].at - re.O); if q.z > 0. and Rect2(Vector2(-40, -40), z + Vector2(80, 80)).has_point(Vector2(q.x, q.y)): Q.append([k, q])
		Q.sort_custom(func(a, b): return a[1].z < b[1].z); var used: Array[Rect2] = []
		for q in Q:
			var k: int = q[0]; var s: Dictionary = re.now[k]; var p := Vector2(q[1].x, q[1].y); var c: Camera3D = main.cam; var r: float = re.radius(k) / q[1].z / tan(deg_to_rad(c.fov) * .5) * z.y * .5; var live := re.alive(k); var col := re.col(k)
			if r < 13.: var n := where(s.at - re.O + s.rot * Vector3.RIGHT * re.radius(k)); _flag(over, p, k, 30. if not g else 38., 1. if live else .45, (Vector2(n.x, n.y) - p).angle() if n.z > 0. and Vector2(n.x, n.y).distance_to(p) > .2 else 0.)
			if k == re.who and re.mode in [Replay.FOLLOW, Replay.AUTO]: continue          # that one is named at the top
			var up := clampf(r * .75, 15., z.y * .4) + 13.; var sz := 14 if g else 12; var t: String = re.title(k) if not s.sham else "허상"; var w := maxf(64., font.get_string_size(t, 0, -1, sz).x); var box := Rect2(p - Vector2(w / 2 + 4, up + sz + 13), Vector2(w + 8, sz + 14)); if not live and r < 13.: continue
			if used.any(func(u): return u.intersects(box)): continue
			used.append(box); var y := box.position.y + sz; _say(over, font, Vector2(p.x, y), t, Color(col.lightened(.35), 1. if live else .5), sz, 1); if not live: _say(over, font, Vector2(p.x, y + 13), "격침", Color(DIM, .8), 11, 1); continue
			var b := Rect2(p.x - 32, y + 5, 64, 4); over.draw_rect(b.grow(1), Color(0, 0, 0, .7)); over.draw_rect(Rect2(b.position, Vector2(64 * clampf(s.hull, 0, 1), 4)), col if s.hull > .35 else OR)
			if used.size() < 9: _say(over, num, Vector2(p.x, y + 21), Hud.km(s.at.distance_to(re.O + c.position)), Color(TX, .6), 11, 1)
	if re.mode in [Replay.FOLLOW, Replay.AUTO] and re.now.has(re.who):
		var k := re.who; var s: Dictionary = re.now[k]; var p := Vector2(z.x / 2, 34); over.draw_rect(Rect2(p.x - 170, 10, 340, 58), Color(0, 0, 0, .38)); _say(over, letters(700), p, re.title(k), re.col(k).lightened(.35), 18, 1)
		over.draw_rect(Rect2(p.x - 130, 43, 260, 5), Color(1, 1, 1, .16)); over.draw_rect(Rect2(p.x - 130, 43, 260 * clampf(s.hull, 0, 1), 5), re.col(k) if s.hull > .35 else OR)
		_say(over, num, Vector2(p.x, 63), "%s   선체 %d%%   %s/s   열 %d%%" % [Fleet.NAME[re.kind(k)], roundi(s.hull * 100), Hud.km(s.vel.length()), roundi(s.heat * 100)] if s.alive else "%s   격침" % Fleet.NAME[re.kind(k)], Color(TX, .85), 13, 1)
	var y := 26.                                      # who did what to whom, at the right
	for q in re.feed:
		var a := clampf(9. - (re.T - q.t), 0., 1.); var x := z.x - 20.; if q.o >= 0: x -= _say(over, font, Vector2(x, y), re.title(q.o), Color(re.col(q.o).lightened(.3), a), 14, 2) + 10.
		x -= _say(over, font, Vector2(x, y), q.w, Color(OR if q.w == "격침" else TX, a), 13, 2) + 10.; if q.f < 0xFFFF and q.f != q.o: _say(over, font, Vector2(x, y), re.title(q.f), Color(re.col(q.f).lightened(.3), a), 14, 2)
		y += 21.
	if helpv:
		var H := [["Space", "멈춤, 재생"], ["← →", "10초. Shift를 누르면 1초"], ["↑ ↓", "빠르게, 느리게"], ["1  2  3  4", "자동, 추적, 자유, 전장"], ["Tab", "다음 함선"], ["함선 클릭", "그 함선을 따라가기"], ["끌기, 휠", "시점, 거리. 자유 시점에서는 휠이 속도"], ["W A S D Q E", "자유 시점으로 날기. Shift: 6배"], ["M", "지도 크게"], ["N, B", "이름, 탄도"], ["H", "표시 모두 숨기기"], ["Esc", "나가기"]]
		var r := Rect2(z / 2 - Vector2(230, H.size() * 12 + 20), Vector2(460, H.size() * 24 + 34)); UiKit.plate(over, r, "pane"); for i in H.size(): _say(over, font, r.position + Vector2(26, 34 + i * 24), H[i][0], CY, 14); _say(over, font, r.position + Vector2(160, 34 + i * 24), H[i][1], TX, 14)

# ------------------------------------------------------------------ who is there
func _roll() -> void:
	var w := roll.size.x; UiKit.plate(roll, Rect2(Vector2.ZERO, roll.size), "pane", Color(1, 1, 1, .92)); var a := L_.filter(func(k): return re.ally(k) and re.alive(k)).size(); var b := L_.filter(func(k): return not re.ally(k) and re.alive(k)).size()
	for i in L_.size():
		var y := 36. + i * tall - rolled; if y < 26. or y > roll.size.y - 8.: continue
		var k: int = L_[i]; var s: Dictionary = re.now[k]; var c := re.col(k); var live := re.alive(k); if k == re.who: roll.draw_rect(Rect2(6, y, w - 12, tall - 1), Color(1, 1, 1, .12))
		_flag(roll, Vector2(26, y + tall / 2), k, 26., 1. if live else .5); var t := re.title(k); var f := font; var sz := 15 if Gfx.touch else 13; while f.get_string_size(t, 0, -1, sz).x > w - 108. and t.length() > 3: t = t.left(-2) + "…" if t.ends_with("…") else t.left(-1) + "…"
		_say(roll, f, Vector2(46, y + tall / 2 + 5), t, Color(TX if k != re.me else Color.WHITE, 1. if live else .4), sz)
		if live: roll.draw_rect(Rect2(w - 56, y + tall / 2 - 2, 44, 4), Color(1, 1, 1, .14)); roll.draw_rect(Rect2(w - 56, y + tall / 2 - 2, 44 * clampf(s.hull, 0, 1), 4), c if s.hull > .35 else OR)
		else: _say(roll, f, Vector2(w - 12, y + tall / 2 + 4), "격침", DIM, 12, 2)
	roll.draw_rect(Rect2(5, 5, w - 10, 27), Color(.03, .05, .065, 1.)); _say(roll, letters(600), Vector2(16, 24), "아군 %d" % a, Opt.friend().lightened(.2), 14); _say(roll, letters(600), Vector2(w - 16, 24), "적 %d" % b, Opt.foe().lightened(.2), 14, 2)
var from := Vector2.ZERO
func _roll_in(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]: rolled += tall * 2. * (1. if e.button_index == MOUSE_BUTTON_WHEEL_DOWN else -1.)
	elif e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT: rolled -= e.relative.y
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed: from = e.position
		elif from.distance_to(e.position) < 8.: var i := int((e.position.y - 36. + rolled) / tall); if e.position.y > 34. and i >= 0 and i < L_.size(): re.follow(L_[i]); re.mode = Replay.FOLLOW

# ------------------------------------------------------------------ the map, from above
func _chart() -> void:
	var z := chart.size; if z.x < 60.: return
	UiKit.plate(chart, Rect2(Vector2.ZERO, z), "pane", Color(1, 1, 1, .92)); var K := re.now.keys().filter(func(k): return k is int and re.now[k].alive); if K.is_empty(): return
	var lo := Vector2(1e30, 1e30); var hi := -lo; for k in K: var p: Vector3 = re.now[k].at; lo = lo.min(Vector2(p.x, p.z)); hi = hi.max(Vector2(p.x, p.z))
	var c := (lo + hi) / 2; var s := maxf(maxf((hi.x - lo.x) / z.x, (hi.y - lo.y) / z.y) * 1.3, 40.); if span == 5e4 or absf(log(span / s)) > 1.5: span = s; heart = Vector3(c.x, 0, c.y)
	span = lerpf(span, s, .06); heart = heart.lerp(Vector3(c.x, 0, c.y), .12); var to := func(p: Vector3) -> Vector2: return z / 2 + Vector2(p.x - heart.x, p.z - heart.z) / span
	var by: float = [1e3, 2e3, 5e3, 1e4, 2e4, 5e4, 1e5, 2e5, 5e5, 1e6].filter(func(x): return x / span > 36.).reduce(func(a, x): return minf(a, x), 1e9); var in_ := Rect2(Vector2(7, 7), z - Vector2(14, 14))
	for i in range(-12, 13): for q in [[(heart.x - fposmod(heart.x, by) + i * by - heart.x) / span + z.x / 2, 0], [(i * by - fposmod(heart.z, by)) / span + z.y / 2, 1]]:
		if q[1] == 0 and q[0] > 8 and q[0] < z.x - 8: chart.draw_line(Vector2(q[0], 8), Vector2(q[0], z.y - 8), Color(1, 1, 1, .06))
		elif q[1] == 1 and q[0] > 8 and q[0] < z.y - 8: chart.draw_line(Vector2(8, q[0]), Vector2(z.x - 8, q[0]), Color(1, 1, 1, .06))
	for k in re.now:
		if not k is int or not re.R.track.has(k) or re.now[k].sham: continue
		var W: PackedVector3Array = re.R.track[k]; var n := mini(W.size(), int((re.T - re.R.born[k]) / ReelFile.STEP) + 1); var P := PackedVector2Array(); for i in range(maxi(0, n - (90 if big_map else 24)), n): P.append(to.call(W[i]))
		P.append(to.call(re.now[k].at)); P = _inside(P, in_); if P.size() > 1: chart.draw_polyline(P, Color(re.col(k), .38 if re.alive(k) else .16), 1.2, true)
	if re.paths: for g in re.now.m: var p: Vector2 = to.call(g[2]); if in_.has_point(p): chart.draw_circle(p, 1.4, Color(re.col(g[1]), .8))
	for k in re.now:
		if not k is int or re.now[k].sham: continue
		var p: Vector2 = to.call(re.now[k].at); if not in_.has_point(p): continue
		var f: Vector3 = re.now[k].rot * Vector3.RIGHT; if k == re.who: chart.draw_arc(p, 12, 0, TAU, 24, Color(1, 1, 1, .8), 1.2, true)
		if re.alive(k): _flag(chart, p, k, 24. if big_map else 17., 1., Vector2(f.x, f.z).angle())
		else: for d in [Vector2(3, 3), Vector2(3, -3)]: chart.draw_line(p - d, p + d, Color(re.col(k), .6), 1.4, true)
		if big_map and re.alive(k) and K.size() < 40: _say(chart, font, p + Vector2(0, 22), re.title(k), Color(re.col(k).lightened(.3), .85), 11, 1)
	var e: Vector2 = to.call(re.O + main.cam.position); var d := re.fwd(); var h := Vector2(d.x, d.z).normalized(); if in_.has_point(e): chart.draw_colored_polygon(PackedVector2Array([e + h * 9, e + h.orthogonal() * 5 - h * 4, e - h.orthogonal() * 5 - h * 4]), Color(1, 1, 1, .75))
	_say(chart, num, Vector2(14, z.y - 14), "한 칸 %s" % Hud.km(by), Color(TX, .55), 11); _say(chart, font, Vector2(z.x - 14, 22), ("작게" if big_map else "크게") + ("" if Gfx.touch else "  M"), Color(CY, .9), 12, 2)
func _inside(P: PackedVector2Array, r: Rect2) -> PackedVector2Array:      ## the last stretch that lies on the map
	var o := PackedVector2Array()
	for i in range(P.size() - 1, -1, -1):
		if not r.has_point(P[i]): break
		o.append(P[i])
	return o
func _chart_in(e: InputEvent) -> void:
	if not (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT): return
	var z := chart.size; if e.position.y < 34. and e.position.x > z.x - 70.: big_map = not big_map; return
	var best := -1; var bd := 26.
	for k in re.now: if k is int: var p: Vector3 = re.now[k].at; var d: float = (z / 2 + Vector2(p.x - heart.x, p.z - heart.z) / span).distance_to(e.position); if d < bd: bd = d; best = k
	if best >= 0: re.follow(best); re.mode = Replay.FOLLOW

# ------------------------------------------------------------------ the time
func _x(t: float) -> float: return 54. + (bar.size.x - 108.) * t / maxf(re.R.len, .1)
func _bar() -> void:
	var y := bar.size.y / 2; _say(bar, num, Vector2(44, y + 5), clock(re.T), TX, 15, 2); _say(bar, num, Vector2(bar.size.x - 44, y + 5), clock(re.R.len), Color(TX, .6), 15)
	bar.draw_rect(Rect2(_x(0) - 1, y - 3, _x(re.R.len) - _x(0) + 2, 6), Color(0, 0, 0, .6)); bar.draw_rect(Rect2(_x(0), y - 2, _x(re.R.len) - _x(0), 4), Color(1, 1, 1, .2)); bar.draw_rect(Rect2(_x(0), y - 2, _x(re.T) - _x(0), 4), Color(CY, .9))
	for m in marks:
		var x := _x(m[0]); var c := re.col(m[2])
		if m[1] == 0: bar.draw_rect(Rect2(x - 1.5, y - 10, 3, 20), Color(0, 0, 0, .7)); bar.draw_rect(Rect2(x - 1, y - 9, 2, 18), c); bar.draw_circle(Vector2(x, y - 10), 3.2, c)
		elif m[1] == 1: bar.draw_rect(Rect2(x - .75, y - 6, 1.5, 5), Color(c, .8))
		else: bar.draw_arc(Vector2(x, y + 7), 2.6, 0, TAU, 10, Color(.7, .65, 1), 1.3, true)
	bar.draw_circle(Vector2(_x(re.T), y), 7. if not Gfx.touch else 11., Color.WHITE)
	if hover >= 0.: var L := marks.filter(func(m): return m[1] == 0 and absf(_x(m[0]) - _x(hover)) < 6.); _say(bar, font, Vector2(_x(hover), -8), clock(hover) + ("   %s 격침" % re.title(L[0][2]) if L.size() else ""), TX, 13, 1)
func _bar_in(e: InputEvent) -> void:
	if not e is InputEventMouse: return
	hover = clampf((e.position.x - 54.) / (bar.size.x - 108.), 0., 1.) * re.R.len
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed or e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT: re.seek(hover)
