class_name TouchUI extends HudBase
## The screen for fingers: a stick on the left, the guns under the right thumb, special gear along the bottom. Every finger is followed by itself, so one can steer, aim and shoot at once.
const NAMES := {spinal = "주포", missile = "미사일", torp = "어뢰", free = "포탑\n사격", field = "왜곡장", inertia = "관성\n저장", nano = "나노\n재건", phantom = "허상", oracle = "예측핵", warp = "워프", wing = "함재기", word = "호위", jam = "전파\n방해", dash = "돌진", radar = "레이더", gun = "기수\n추적", aim = "시선\n으로", match = "속도\n맞춤", threat = "위협\n지정", xo = "부함장", eject = "원자로\n분리", brake = "제동"}
const LIT := {warn = OR, ready = GR}
var hud: Hud; var edge := [0., 0., 0., 0.]; var K := 1.; var phone := false; var B: Array = []; var stick := Vector2.ZERO; var sR := 62.; var knob := Vector2.ZERO; var bar_ := Rect2(); var tv := Rect2(); var parts_on := false; var low := 0.
var f := {}; var pinch := 0.                          # finger -> [what it holds, where it came down, when, how far it went]
static func scale_for(w: Window) -> float:           ## one unit is about 1/160 inch, as everywhere on Android; the screen is never less than 400 units high
	var a := OS.get_cmdline_user_args(); var i := a.find("--touch"); var h := float(w.size.y)
	if not OS.has_feature("mobile"): return h / (float(a[i + 1]) if i >= 0 and a.size() > i + 1 and a[i + 1].is_valid_float() else 800.)
	return clampf(DisplayServer.screen_get_dpi() / 160., h / 900., h / 400.)

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
func active() -> bool: return main.started and not main.ferry and main.st.size() > 0 and hud.nav.mode == "" and not (main.inside.on and main.inside.map.on) and not hud.at_yard() and not hud.sheet.visible and not hud.quests.visible and not hud.sw.visible and not hud.helpp.visible and not hud.warui.shown and not hud.fleet.shown and not hud.almanac.visible

# ------------------------------------------------------------------ where everything is
func lay(s: Vector2) -> float:                       ## returns how wide the target view is
	phone = s.y < 560; K = 1. if phone else 1.25; var k := K; var saf := DisplayServer.get_display_safe_area() if OS.has_feature("mobile") else Rect2i(); var px := Vector2(get_window().size); var u := px.y / s.y
	edge = [10., 8., 10., 10.] if saf.size.x < 10 else [maxf(10, saf.position.x / u), maxf(8, saf.position.y / u), maxf(10, (px.x - saf.end.x) / u), maxf(10, (px.y - saf.end.y) / u)]
	var l: float = edge[0]; var t: float = edge[1]; var r: float = s.x - edge[2]; var b: float = s.y - edge[3]; sR = 58 * k; stick = Vector2(l + sR + 14, b - sR - 10); bar_ = Rect2(stick.x + sR + 22, b - 2 * sR - 10, 30 * k, 2 * sR)
	var R := 50. if phone else 84.; hud.sR = R; hud.sco = Vector2(l + R + 20, t + R + 20); var w := 132. if phone else 250.; tv = Rect2(r - w, t, w, w); hud.tex.position = tv.position
	var x0 := l + 2 * R + 26; var x1 := r - w - 66; hud.cw = minf(520, x1 - x0); hud.cx = clampf(s.x / 2, x0 + hud.cw / 2, x1 - hud.cw / 2)
	_buttons(s, l, t, r, b, k); return w
func parts_at(w: float) -> Vector2: hud.parts.size = Vector2(maxf(w, 260), 0); return Vector2(tv.position.x - 66 - hud.parts.size.x, tv.position.y) if phone else Vector2(tv.end.x - hud.parts.size.x, tv.end.y + 60)
func _add(id: String, p: Vector2, r: float, t := "", on := false, full := 1., c := Color(0, 0, 0, 0), off := false) -> void: B.append({id = id, p = p, r = r, t = t if t else NAMES.get(id, id), on = on, full = full, c = c, off = off})
func _of(id: String, p: Vector2, r: float) -> void:  ## an order of the bar: the same words, charge and warnings as there
	var s: Slot = hud.btn[id]; var w: String = NAMES[id] if s.word.is_empty() or s.full >= 1. and id != "warp" else s.word; if id == "spinal": w = s.word
	if id == "word": w = s.word.replace(" ", "\n")
	if id == "match" and main.net.has("ram"): w = "돌격"
	if id == "warp": w = "워프" if s.full >= 1. else "워프\n" + s.word if s.word.ends_with("초") else "워프"
	_add(id, p, r, w, s.button_pressed and s.toggle_mode, s.full, s.warn)
func _buttons(s: Vector2, l: float, t: float, r: float, b: float, k: float) -> void:
	B.clear(); if main.st.is_empty(): return
	var m: Dictionary = main.st.me; var in_: bool = main.inside.on; var x := tv.position.x - 34; var u := 24.; var gap := 54.
	if in_: x = r - u - 4
	_add("menu", Vector2(x, t + u), u, "메뉴"); _add("inside", Vector2(x, t + u + gap), u, "밖으로" if in_ else "함교"); if main.st.has("nav") or in_ and not main.inside.seated: _add("map", Vector2(x, t + u + gap * 2), u, "지도")
	if main.st.has("nav"): if int(main.st.nav.md) in [0, 2]: _add("roam", Vector2(x, t + u + gap * 3), u, "항행", int(main.st.nav.md) == 2)
	if not in_: _add("switch", Vector2(x, t + u + gap * (4 if main.st.has("nav") else 2)), u, "장치", false, 1., Color(OR, .9) if m.get("off", []).size() else Color(0, 0, 0, 0))
	if m.get("fuse", 0) > 0: _of("eject", Vector2(hud.cx, s.y * .46), 38 * k)
	var h: String = hud.nav.said[2] if main.st.has("nav") and hud.nav.said.size() else ""; low = b
	if hud.nav.asked.size(): _add("yes", Vector2(hud.cx + hud.cw / 2 - 36, t + 116), 30, "함께\n가기", false, 1, Color(GR, .9))
	if h and not main.st.has("bt2"): _add("nav", Vector2(hud.cx + hud.cw / 2 - 30, t + 32), 26, h.get_slice(" ", 1), false, 1, Color(CY, .9))
	if in_:
		if main.inside.seated or main.inside.near_chair(): _add("seat", Vector2(r - 40 * k, b - 40 * k), 34 * k, "일어\n서기" if main.inside.seated else "앉기")
		elif main.inside.text(): _add("seat", Vector2(r - 40 * k, b - 40 * k), 34 * k, main.inside.text().substr(2).replace(" ", "\n"))
		if main.inside.made and main.inside.decks.lifts.has(main.inside.decks.place):                   # the five buttons of the lift
			var at: int = main.inside.decks.lifts[main.inside.decks.place].goal; for i in 5: _add("lift%d" % (4 - i), Vector2(r - (40 + (i % 3) * 58) * k, b - (190 + (i / 3) * 58) * k), 25 * k, "%d층" % (i + 1), at == 4 - i)
		_of("xo", Vector2(r - 40 * k, b - 122 * k), 28 * k); return
	_of("brake", Vector2(bar_.end.x + 14 + 21 * k, bar_.position.y + 16 * k), 21 * k)
	if not hud.docking.by_hand(): for i in 2: var o: String = ["rolll", "rollr"][i]; _add(o, Vector2(bar_.end.x + 14 + (67 + 46 * i) * k, bar_.position.y + 16 * k), 21 * k, ["좌로", "우로"][i], _held(o) > 0, 1, CY)
	if hud.docking.by_hand() and hud.docking.visible:          # the nozzles under the right thumb: the stick pushes ahead and sideways, these up and down
		var q := Vector2(r - 54 * k, b - 60 * k); _add("dkup", q - Vector2(0, 100 * k), 38 * k, "위로", _held("dkup") > 0, 1, CY); _add("dkdown", q, 38 * k, "아래로", _held("dkdown") > 0, 1, CY); _add("dkstop", q - Vector2(92 * k, 50 * k), 38 * k, "멈춤", hud.docking.stop, 1, OR); return
	# guns, under the right thumb
	var c := Vector2(r - 54 * k, b - 54 * k); var big := "free"; for i in ["wing", "spinal", "torp", "missile"]: if hud.btn[i].visible: big = i; break
	_of(big, c, 42 * k); var L := ["missile", "torp", "free"].filter(func(i): return hud.btn[i].visible and i != big)
	for i in L.size(): _of(L[i], c + Vector2.from_angle(PI + (.02 + i * .74) * (1. if L.size() > 2 else 1.25)) * 90 * k, 29 * k)
	# how the ship flies and looks, above the stick
	var y := stick.y - sR - (48. if phone else 60.); var q := ["gun", "aim", "match", "radar", "threat", "xo"]; var g := 25. * (1. if phone else 1.15); for i in q.size(): _of(q[i], Vector2(l + g + 2 + (i % 3) * (g * 2 + 8), y - (1 - i / 3) * (g * 2 + 6)), g)
	# special gear
	var G := ["field", "inertia", "nano", "phantom", "oracle", "warp", "jam", "dash", "wing", "word"].filter(func(i): return hud.btn[i].visible and i != big); var x0 := bar_.end.x + 14; var x1 := c.x - 90 * k - 29 * k - 10; var e := minf(27 * k, (x1 - x0) / maxf(1, G.size()) / 2 - 3); var mx := (x0 + x1) / 2
	for i in G.size(): _of(G[i], Vector2(mx + (i - (G.size() - 1) / 2.) * (e * 2 + 6), b - e), e)
	low = b - (e * 2 + 8 if G.size() else 0.)
	if tv.size.x and main.target().size(): _add("next", Vector2(tv.end.x - 20, tv.end.y + 27), 22, "다음"); if main.target().has("mods"): _add("parts", Vector2(tv.end.x - 68, tv.end.y + 27), 22, "부위", parts_on)

# ------------------------------------------------------------------ fingers
func _gui(p: Vector2) -> bool:                       ## a real button lies there: leave it to that
	for c in [hud.berthb, hud.questb, hud.hulkb, hud.offb, hud.warb, hud.toll, hud.letter, hud.fleet.strip, hud.fleet.askb, hud.fleet.yes, hud.fleet.no, hud.fleet.hurt] + hud.docking.B.values() + hud.parts.get_children(): if c.is_visible_in_tree() and c.get_global_rect().has_point(p): return true
	return hud.guide.holds(p)
func _input(e: InputEvent) -> void:
	var go_ := active(); var take := false
	if e is InputEventScreenTouch:
		if not e.pressed:
			if f.has(e.index): take = go_; _up(e.index, e.position)
		elif not go_: f[e.index] = ["ui", e.position, Net.now(), 0., e.position]; _spread()
		elif not _gui(e.position): take = true; _down(e.index, e.position)
	elif e is InputEventScreenDrag:
		if go_ and f.has(e.index): take = true; _move(e.index, e.position, e.relative)
		elif f.has(e.index):
			f[e.index][4] = e.position; take = f.size() > 1
			if hud.nav.mode: _pinch(func(k, _p): hud.nav.zoom_by(k))
	elif e is InputEventMouse:                           # made up from the first finger
		if go_: take = not _gui(e.position)
		else: take = f.size() > 1 and e is InputEventMouseMotion
	if take: get_viewport().set_input_as_handled()
func _down(i: int, p: Vector2) -> void:
	var what := "look"; var m: Dictionary = main.net.last().me
	if not m.alive:
		f[i] = ["none", p, Net.now(), 0., p]
		if m.dead > 5: main.act("target")
		return
	var best := 1e9
	for b in B: var d: float = p.distance_to(b.p) - b.r; if d < 7 and d < best: best = d; what = b.id
	if what == "look":
		if p.distance_to(stick) < sR * 1.35: what = "stick"; _stick(p)
		elif bar_.grow(12).has_point(p) and not (main.inside.on and not main.inside.seated): what = "thr"; _thr(p)
		elif not main.inside.on and tv.has_point(p): what = "tv"; main.act("look")
	else: _press.call_deferred(what)
	f[i] = [what, p, Net.now(), 0., p]; _spread()
func _move(i: int, p: Vector2, rel: Vector2) -> void:
	var q: Array = f[i]; q[3] += rel.length(); q[4] = p
	match q[0]:
		"stick": _stick(p)
		"thr": _thr(p)
		"look":
			if _held("look") > 1: _pinch(func(k, _p): main.dist = clampf(main.dist / k, main.near_dist(), 4000 * main.U)); return
			if main.inside.on: main.inside.turn(rel * 2.)
			else: main.turn_view(rel * 1.4)
func _up(i: int, p: Vector2) -> void:
	var q: Array = f[i]; f.erase(i); pinch = 0.
	if q[0] == "stick": knob = Vector2.ZERO; main.pad = Vector2.ZERO
	elif q[0] == "look" and q[3] < 14 and Net.now() - q[2] < .35 and not main.inside.on: _tap(p)
func release() -> void: f.clear(); knob = Vector2.ZERO; main.pad = Vector2.ZERO
func _held(w: String) -> int: return f.values().filter(func(q): return q[0] == w).size()
func _pinch(c: Callable) -> void:
	var L := f.values().filter(func(q): return q[0] in ["look", "ui"]); if L.size() < 2: return
	var d: float = L[0][4].distance_to(L[1][4]); if pinch > 1 and d > 1: c.call(d / pinch, (L[0][4] + L[1][4]) / 2)
	pinch = d
func _spread() -> void: pinch = 0.; _pinch(func(_k, _p): pass)
func _stick(p: Vector2) -> void:
	knob = ((p - stick) / sR).limit_length(1); var v := knob.length(); var o := knob.normalized() * maxf(0, (v - .14) / .86); main.pad = Vector2(snappedf(o.x, .1), snappedf(-o.y, .1))
func _thr(p: Vector2) -> void: main.want = snappedf(clampf((bar_.end.y - 8 - p.y) / (bar_.size.y - 16), 0, 1), .01)
func _tap(p: Vector2) -> void:                       ## the contact under the finger becomes the target
	var best := -1; var bd := 58.
	for t in main.st.trk:
		if t.get("alive", 1) == 0 or t.has("fr"): continue
		var q := hud.at(t.pos - main.cam.position if t.has("pos") else t.dir * 1e5); if q[1] and q[0].distance_to(p) < bd: bd = q[0].distance_to(p); best = int(t.i)
	if best >= 0: main.net.send("target %d" % best); main.sfx.play("click")
func _press(id: String) -> void:
	if OS.has_feature("mobile"): Input.vibrate_handheld(12)
	match id:
		"menu": release(); hud.pause(true)
		"photo", "chase", "dkup", "dkdown", "dkstop", "rolll", "rollr": pass
		"map": release(); (main.inside.map.open() if main.inside.on and not main.inside.seated else hud.nav.open("sys"))
		"nav": hud.nav.press()
		"roam": hud.nav.roam()
		"switch": release(); hud.sw.open()
		"yes": hud.nav.follow()
		"seat": main.inside.seat()
		"lift0", "lift1", "lift2", "lift3", "lift4": main.inside.decks.ride(int(id.substr(4)))
		"next": main.act("target")
		"parts": parts_on = not parts_on
		_: main.act(id)
		
# ------------------------------------------------------------------ drawing
func _process(_dt: float) -> void:
	visible = active() and main.net.last().size() > 0
	if visible:
		if f.size() or Engine.get_process_frames() % 3 == 0: queue_redraw()          # nothing here follows a moving thing; under a finger it answers at once
	elif main.pad != Vector2.ZERO: release()
func _draw() -> void:
	if main.st.is_empty(): return
	var m: Dictionary = main.st.me; if not m.alive: return
	if Gfx.show_speed and Gfx.speed: mid(Vector2(size.x / 2, size.y - 5), Gfx.speed, GR, 12)
	for b in B: _button(b)
	draw_circle(stick, sR, Color(BG, .55), true, -1, true); var bz := sR * 2. * 256. / 236.; draw_texture_rect(UiKit.pic("bezel"), Rect2(stick - Vector2(bz, bz) / 2., Vector2(bz, bz)), false); for a in 4: var d := Vector2.from_angle(a * PI / 2); draw_line(stick + d * (sR - 11), stick + d * (sR - 5), DIM, 2, true)
	var kp := stick + knob * sR * .72; UiKit.disc(self, kp, sR * .40, "" if knob == Vector2.ZERO else "_on")
	if main.inside.on and not main.inside.seated: mid(stick - Vector2(0, sR + 8), "걷기", DIM.lightened(.3), 12); return
	var r := bar_; draw_style_box(_round(Color(BG, .6), LN.lightened(.15), r.size.x / 2), r); var hgt := (r.size.y - 16) * float(main.want); var top := r.end.y - 8 - hgt; if hgt > 2: draw_style_box(_round(Color(GR, .28), Color(0, 0, 0, 0), minf(hgt / 2, r.size.x / 2 - 4)), Rect2(r.position.x + 4, top, r.size.x - 8, hgt))
	draw_line(Vector2(r.position.x + 3, top), Vector2(r.end.x - 3, top), GR, 3, true); mid(Vector2(r.get_center().x, r.position.y - 6), "%d%%" % (main.want * 100), GR if main.want > 0 else DIM.lightened(.2), 12)
	if main.inside.on: return
	_status(m)
func _round(c: Color, l: Color, r: float) -> StyleBoxFlat: var s := StyleBoxFlat.new(); s.bg_color = c; s.border_color = l; s.set_border_width_all(1 if l.a > 0 else 0); s.set_corner_radius_all(int(r)); s.anti_aliasing = true; return s
func _button(b: Dictionary) -> void:
	var held := f.values().any(func(q): return q[0] == b.id); var p: Vector2 = b.p; var r: float = b.r; var c: Color = b.c
	UiKit.disc(self, p, r + 2., "_go" if c.a > .6 and c.r > .6 else "_on" if b.on or held else "_dead" if b.full < 1. else "", Color(1, 1, 1, .94)); if c.a > 0: draw_circle(p, r * .8, Color(c, c.a * .2), true, -1, true)
	if b.full < 1.: draw_arc(p, r - 3, -PI / 2, -PI / 2 + TAU * clampf(b.full, 0, 1), 48, Color(CY, .8), 2.5, true)
	var L := String(b.t).replace("\n", " ").replace("시선 으로", "시선으로").replace("일어 서기", "일어서기").strip_edges(); var tc := TX if b.full >= 1. or b.on else TX.darkened(.25); var ic: Color = Color.WHITE if b.c.a > .6 and b.c.r > .6 else Color(b.c, 1.) if b.c.a > 0 else CY if b.on else tc; Glyph.draw(self, b.id, p - Vector2(0, r * .17), r * .42, ic, 1.6 if r < 30 else 2.)
	var z := 13 if r > 36 else 11 if r > 27 else 10; while z > 8 and font.get_string_size(L, 0, -1, z).x > r * 1.62: z -= 1
	draw_string(font, p + Vector2(-font.get_string_size(L, 0, -1, z).x / 2, r * .62), L, HORIZONTAL_ALIGNMENT_LEFT, -1, z, Color(tc, .85))
func gap(w: float) -> float: return B.filter(func(b): return b.id in ["match", "xo"]).map(func(b): return b.p.x + b.r + 8. + w / 2.).reduce(func(x, y): return maxf(x, y), 0.)          ## the middle of something so wide that keeps clear of the round keys on the left
func _status(m: Dictionary) -> void:                 ## heat, charge and hull in one line over the gear
	var tot := 0.; for x in m.mods: tot += x[0]
	tot = minf(tot / maxf(1, m.mods.size()), m.get("hl", 1.)); var x0 := bar_.end.x + 14; var x1: float = stick.x + size.x - edge[2] - stick.x - (54 + 90 + 29) * K - 10; x0 += 56. * K if x1 - x0 < 560. else 0.; var w := minf(x1 - x0, 460); var o := Vector2((x0 + x1 - w) / 2, low - 22); var q := (w - 20) / 3
	var L := [["열", m.heat, RD if m.heat > .8 else OR if m.heat > .55 else Color(.8, .72, .6)], ["전력", m.e, RD if m.dark > 0 else Color(.4, .66, 1)], ["함체", tot, GR if tot > .6 else OR if tot > .3 else RD]]
	if m.debt > .05: L[0] = ["관성", m.debt, RD if m.debt > .7 else Color(.5, .75, 1)] if m.debt > m.heat else L[0]
	UiKit.plate(self, Rect2(o - Vector2(18, 38), Vector2(w + 16, 66)))
	for i in 3: var p := o + Vector2(i * (q + 10), 0); txt(p, L[i][0], DIM.lightened(.35), 11); var v := "%d%%" % (L[i][1] * 100); txt(p + Vector2(q - font.get_string_size(v, 0, -1, 11).x, 0), v, TX, 11); UiKit.gauge(self, Rect2(p + Vector2(-2, 4), Vector2(q + 4, 16)), L[i][1], L[i][2])
	mid(o + Vector2(w / 2, -16), "%d m/s     미사일 %d     탄약 %d     격침 %d" % [m.vel.length(), m.mis, m.ammo, m.kills], TX.darkened(.1), 12)

# ------------------------------------------------------------------ drawn by the other screen, placed here
func target_view(t: Dictionary, _m: Dictionary) -> void:
	var h: Hud = hud; if t.is_empty(): return
	if not h.tex.visible: h.draw_rect(tv, Color(.01, .016, .022, .6)); h.mid(tv.get_center(), "방향만 확인됨" if t.l == 1 else "영상 확보 중", DIM.lightened(.2), 12)
	h.draw_rect(tv, LN.lightened(.1), false, 1); h.draw_rect(Rect2(tv.position, Vector2(tv.size.x, 20)), Color(BG, .7)); h.fit_txt(tv.position + Vector2(6, 15), String(t.get("n", "접촉 %d" % t.i)), tv.size.x - 12, TX, 13)
	var l := String(Hud.LVL[t.l]); h.draw_rect(Rect2(tv.position + Vector2(0, tv.size.y - 20), Vector2(tv.size.x, 20)), Color(BG, .7)); h.fit_txt(tv.position + Vector2(6, tv.size.y - 6), l + ("   %d%%" % (t.sol * 100) if t.has("sol") else ""), tv.size.x - 12, OR if t.l >= 3 else CY, 12)
	if t.has("pos"): h.fit_txt(Vector2(tv.position.x, tv.end.y + 31), Hud.km(t.pos.length()), tv.size.x - (92 if t.has("mods") else 46), TX if t.pos.length() < main.net.design.get("reach", 1e9) else OR, 13)
func logs() -> void:
	var L: Array = main.logs; var n := 0; for i in L.size(): var l: Array = L[L.size() - 1 - i]; var age: float = Net.now() - l[2]; if age < 6 and n < (3 if phone else 5): hud.mid(Vector2(hud.cx, low - 60 - n * 18), l[0], Color(l[1], minf(1, 6 - age)), 13); n += 1
