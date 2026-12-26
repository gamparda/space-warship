class_name BattleUI extends HudBase
## A battle of fleets: the strip at the top (morale, time, ships left, what the staff asks), the map of the battle (F3) with the orders for the squads, and the panel of what is broken aboard.
## Reads main.st: bt2 = {mo, t, ov, st, ask, Q, S}, me.flt, me.crw, me.lame, me.xo (docs/전역_설계.md 4 and 5). Sends sq, xo, first, door, vent.
const US := 2; const BLUE := Color(.36, .74, 1.); const FOE := Color(1., .42, .34); const GOLD := Color(1., .86, .48)
const ORDER := ["공격", "지키기", "돌아가기", "물러나기", "내 곁으로"]; const DOING := ["공격 중", "지키는 중", "돌아가는 중", "물러나는 중", "내 곁에"]; enum {ATTACK, HOLD, FLANK, BACK, CLOSE}
const ASK := {1: ["전군 물러날까요?", ["물러난다", 1], ["버틴다", 0]], 2: ["증원을 어디로 보낼까요?", ["앞줄로", 1], ["뒤에 둔다", 0]]}          # the words, and what is sent for each
const ROOM := ["배전실", "펌프실", "엔진 제어실", "탄약고", "발사관실", "축전기실", "센서실", "서버실", "포탑", "지휘실"]          # the room of each kind of fault; the last: what brings a stopped ship back
const FAULT := ["차단기 내려감", "냉각 펌프 멈춤", "엔진 제어 고장", "화재", "장전기 걸림", "축전기 방전", "센서 고장", "서버 멈춤", "포 구동 고장"]          # as in Decks
const FIRE := 3; const BLAST := 40.; const N := 15; const SUB := 4; const M_ := (N - 1) * SUB + 1; const LAME := 90.
## something that only draws; what it draws is a method of the screen
class Ink extends HudBase:
	var f: Callable
	func _init(c: Callable, m := MOUSE_FILTER_IGNORE) -> void: f = c; mouse_filter = m; font = HudBase.letters(400)
	func _draw() -> void: f.call(self)
class Sq extends RefCounted:
	var id := 0; var team := 0; var name := ""; var order := 1; var prey := -1; var goal := Vector3.ZERO; var cur := Vector3.ZERO; var left := 0; var was := 1; var hand := false; var no := 0; var tick := 0; var at := Vector2.ZERO; var face := Vector2.UP; var sig := 0; var tag: Ink; var box := Rect2(); var off := Vector2(0, 1)

var shown := false; var tick := 0; var seen: Variant = null; var fresh := false; var spent := 0; var clock := 0.          # spent: microseconds of script in the last frame, for the test
var strip := Ink.new(_strip, MOUSE_FILTER_STOP); var askb := Ink.new(_ask); var yes := Button.new(); var no := Button.new(); var hurt := Ink.new(_hurt, MOUSE_FILTER_STOP); var stop := Ink.new(_stop); var said := []; var asked := 0
var page := Ink.new(_page); var sky := Ink.new(_sky); var field := Ink.new(_field, MOUSE_FILTER_STOP); var rings := Ink.new(_rings); var tags := Control.new(); var over := Ink.new(_over); var cards := Ink.new(_cards, MOUSE_FILTER_STOP); var shut := Button.new(); var acts: Array[Button] = []; var free_ := Button.new(); var staff := Button.new(); var mate := Button.new(); var area := Rect2()

# ------------------------------------------------------------------ setting up
func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; font = letters(400); texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var th := Theme.new(); th.default_font = font; th.default_font_size = 16 if Gfx.touch else 14; var pd := Vector4(8, 6, 8, 8)
	for q in [["normal", ""], ["hover", "_hot"], ["pressed", "_on"], ["hover_pressed", "_on"], ["disabled", "_dead"]]: th.set_stylebox(q[0], "Button", UiKit.box("key" + ("" if Gfx.touch and q[0] == "hover" else q[1]), pd))
	th.set_stylebox("focus", "Button", StyleBoxEmpty.new()); th.set_color("font_color", "Button", TX); th.set_color("font_disabled_color", "Button", Color(.42, .47, .5)); theme = th
	page.visible = false; page.mouse_filter = MOUSE_FILTER_STOP; add_child(page); page.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	for c: Control in [sky, field]: c.clip_contents = true; page.add_child(c)
	tags.mouse_filter = MOUSE_FILTER_IGNORE; for c: Control in [rings, tags, over]: field.add_child(c)
	field.gui_input.connect(_touch_map); page.add_child(cards); cards.gui_input.connect(_touch_cards)
	for i in 5: var b := _button(ORDER[i], order.bind(i)); acts.append(b); page.add_child(b)
	_button("참모에게", give, free_); _button("닫기" if Gfx.touch else "닫기   F3", close, shut); for b in [free_, shut]: page.add_child(b)
	for q in [[staff, "지휘를 참모에게", func(): _say("sq staff %d" % int(staff.button_pressed))], [mate, "조종을 부함장에게", _mate]]:
		var b := _button(q[1], q[2], q[0]); b.toggle_mode = true; page.add_child(b)
		if Gfx.touch: b.text = String(q[1]).replace(" ", "\n")
		else: b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.expand_icon = false
	for c in [strip, askb, stop, hurt]: add_child(c); c.visible = false
	strip.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT: strip.accept_event(); if shown: close() else: open())
	for q in [[yes, 1], [no, 2]]: _button("", func(): if ASK.has(asked): _say("sq ans %d" % ASK[asked][q[1]][1]); quiet = asked, q[0]); askb.add_child(q[0])
	UiKit.go(yes, pd)
	for q in [["먼저 고치기", _first], ["문 닫기", _door], ["공기 빼기", _vent]]: var b := _button(q[0], q[1]); b.add_theme_font_size_override("font_size", 14 if Gfx.touch else 13); hurt.add_child(b); fixes.append(b)
	hurt.gui_input.connect(_touch_hurt)
func _button(t: String, f: Callable, b: Button = null) -> Button: b = b if b else Button.new(); b.text = t; b.focus_mode = FOCUS_NONE; b.pressed.connect(f); return b
func _say(t: String) -> void: main.net.send(t); if main.sfx: main.sfx.play("click")
func _mate() -> void:                                ## through main, which keeps its own idea of who steers
	if main.has_method("act"): main.act("xo")
	else: _say("xo %d" % int(mate.button_pressed))
func _hud() -> Control: return main.get("hud")
func _me() -> Dictionary: return main.st.get("me", {})
func bt() -> Dictionary: return main.st.get("bt2", {})

# ------------------------------------------------------------------ for the other screens
func open() -> void:
	if shown or bt().is_empty(): return
	shown = true; loose = false; aim = -1; rings_k = 0.; _lifted()
func close() -> void: if shown: shown = false; aim = -1; _lifted()
func _lifted() -> void:
	page.visible = shown; if main.sfx: main.sfx.play("click")
	var h := _hud(); if h and h.has_method("lift"): h.lift()
	move_to_front()
func input(e: InputEvent) -> bool:                   ## keys, before the ship gets them
	if not e is InputEventKey or not e.pressed or e.echo or bt().is_empty(): return false
	var k: int = e.physical_keycode
	if k == KEY_F3: close() if shown else open(); return true
	if not shown: return false
	if k == KEY_ESCAPE:
		if aim < 0: close()
		aim = -1; return true
	if k == KEY_TAB: close(); return false
	if k >= KEY_1 and k <= KEY_4: pick(k - KEY_1); return true
	return false
func down() -> float: return 0. if not strip.visible else strip.size.y + 8. + (askb.size.y + 6. if askb.visible else 0.)          ## how much of the top is taken
func busy() -> bool: return hurt.visible             ## the panel says what is broken: nobody else has to
func log_y(y: float) -> float: return hurt.position.y + hurt.size.y + 24. if hurt.visible else y
func holds(p: Vector2) -> bool: return shown or [strip, askb, hurt].any(func(c): return c.visible and c.get_global_rect().has_point(p)) or hurt.visible and fixes.any(func(b): return b.is_visible_in_tree() and b.get_global_rect().has_point(p))          ## a finger there is ours
func _clear() -> bool:
	var h := _hud(); if not h or not h.get("nav"): return true
	return h.nav.mode == "" and not h.at_yard() and (shown or not main.menu_open()) and not main.photo

func _process(dt: float) -> void:
	var t0 := Time.get_ticks_usec(); clock += dt; var on: bool = main.st.size() > 0; var B: Dictionary = bt() if on else {}; var ok := on and _clear()
	if shown and (B.is_empty() or not ok): close()
	strip.visible = B.size() > 0 and ok
	if B.size(): if not is_same(B, seen): seen = B; _take(B)
	if strip.visible: _top(B)
	else: askb.visible = false
	_wounds(ok and not shown)
	if shown: _map(dt, B)
	spent = Time.get_ticks_usec() - t0

# ------------------------------------------------------------------ the strip
var quiet := 0; var counts := [0, 0, 0]; var s_was := []
func _top(B: Dictionary) -> void:
	var h := _hud(); var W: float = h.cw if h else 520.; var cx: float = h.cx if h else size.x / 2.
	if shown: cx = size.x / 2.; W = minf(520., size.x - 560.)
	W = clampf(W, 330., 520.); strip.size = Vector2(W, 60); strip.position = Vector2(cx - W / 2, 10 if not Gfx.touch else 8)
	var now_ := [int(B.mo[0] * 100), int(B.mo[1] * 100), int(B.t), int(B.ov), counts[US], counts[1], W, shown]; if now_ != s_was: s_was = now_; strip.queue_redraw()
	var a: Array = B.get("ask", [0, 0]); var k := int(a[0]); if k == 0: quiet = 0
	askb.visible = ASK.has(k) and k != quiet; if not askb.visible: return
	var th := 72. if Gfx.touch else 46.; askb.size = Vector2(W, th); askb.position = strip.position + Vector2(0, 66)
	if k != asked: asked = k; yes.text = ASK[k][1][0]; no.text = ASK[k][2][0]
	var bw := 92. if Gfx.touch else 84.; var bh := 56. if Gfx.touch else 32.; no.size = Vector2(bw, bh); yes.size = no.size; no.position = Vector2(W - bw - 9, (th - bh) / 2); yes.position = no.position - Vector2(bw + 6, 0)
	if said != [k, int(a[1])]: said = [k, int(a[1])]; askb.queue_redraw()
func _strip(c: Ink) -> void:
	var B := bt(); if B.is_empty(): return
	var W := c.size.x; var m := W / 2.; var cw := 46.; UiKit.plate(c, Rect2(Vector2.ZERO, c.size)); var ov := int(B.ov)
	c.put(num, Vector2(m, 32), "%d:%02d" % [int(B.t) / 60, int(B.t) % 60], TX, 22, 1); c.put(font, Vector2(m, 49), {0: "전황" if Gfx.touch else "전황  F3", 1: "졌습니다", 2: "이겼습니다", 3: "끝"}[ov] if not shown else "사기", Color(CY, .85) if ov < 1 else GR if ov == 2 else OR, 12, 1)
	for i in 2:
		var us := i == 0; var k: float = clampf(B.mo[i], 0, 1); var col := (BLUE if us else FOE) if k > .3 else OR if us else FOE.lightened(.2); var x0 := 14. if us else m + cw; var x1 := m - cw if us else W - 14.; var out := x0 if us else x1; var inn := x1 if us else x0; var al := 0 if us else 2
		var w := c.put(head, Vector2(out, 25), "우리" if us else "적", col, 14, al); c.put(num, Vector2(out + (w + 7) * (1 if us else -1), 25), "%d척" % counts[US if us else 1], TX, 16, al); c.put(num, Vector2(inn, 25), "%d%%" % (k * 100), RD if k < .3 else TX, 17, 2 - al)
		var r := Rect2(x0 - 3, 32, x1 - x0 + 6, 18); UiKit.plate(c, r, "trough"); var q := r.grow(-5); var fw := q.size.x * k; var f := Rect2(q.position.x if not us else q.end.x - fw, q.position.y, fw, q.size.y)          # both run out from the middle
		c.draw_rect(f, col.darkened(.12)); c.draw_rect(Rect2(f.position, Vector2(fw, f.size.y * .4)), Color(1, 1, 1, .22))
		for j in range(1, int(q.size.x / 9.)): c.draw_rect(Rect2(q.position.x + j * 9., q.position.y, 1.5, q.size.y), Color(0, 0, 0, .45))
func _ask(c: Ink) -> void:
	if not ASK.has(asked): return
	UiKit.plate(c, Rect2(Vector2.ZERO, c.size)); var y := c.size.y / 2.; var s: float = bt().get("ask", [0, 0.])[1]; c.draw_arc(Vector2(28, y), 15, 0, TAU, 32, Color(1, 1, 1, .14), 3, true); c.draw_arc(Vector2(28, y), 15, -PI / 2, -PI / 2 + TAU * clampf(s / 20., 0, 1), 32, OR, 3, true); c.put(num, Vector2(28, y + 6), str(ceili(s)), TX, 16, 1)
	c.put(font, Vector2(52, y - 5), "참모", OR, 11); c.fit_txt(Vector2(52, y + 12), ASK[asked][0], yes.position.x - 60, TX, 15)

# ------------------------------------------------------------------ what is broken aboard
var fixes: Array[Button] = []; var sel_f := -1; var lead_f := -1; var sure_t := 0.; var rows: Array = []; var F: Array = []; var C: Array = []; var beat := 0.
func room_name(k: int) -> String: return ROOM[k] if k >= 0 and k < ROOM.size() else "통로"
func fault_name(k: int) -> String: return "탄약고 화재" if k == FIRE else FAULT[clampi(k, 0, FAULT.size() - 1)]
func _in(k: int) -> bool: return C.any(func(c): return int(c[0]) == 2 and int(c[1]) == k)
func _wounds(ok: bool) -> void:
	var m := _me() if main.st.size() else {}; var alive: bool = ok and m.size() > 0 and bool(m.get("alive", 1)); var ins: bool = main.get("inside") != null and main.inside.get("on") == true; F = m.get("flt", []) if alive else []; C = m.get("crw", []) if alive else []
	hurt.visible = F.size() > 0 and not ins; stop.visible = alive and m.get("lame", 0.) > 0.; beat -= get_process_delta_time(); var go := beat <= 0.; if go: beat = .1
	var h := _hud()
	if stop.visible: var W: float = minf(h.cw if h else 420., 430.); stop.size = Vector2(W, 92); stop.position = Vector2((h.cx if h else size.x / 2.) - W / 2, maxf(size.y * .16, 22. + down() + 66. * mini(3, m.get("dgr", []).size()))); if go: stop.queue_redraw()
	if not hurt.visible: return
	if not F.any(func(f): return int(f[0]) == sel_f): sel_f = -1; sure_t = 0.
	if lead_f >= 0 and not F.any(func(f): return int(f[0]) == lead_f): lead_f = -1
	if sel_f < 0 and not Gfx.touch: sel_f = int(F[0][0])
	var n := mini(6, F.size()); var y0 := 264.; if h: y0 = h.sco.y + h.sR + 16.
	if Gfx.touch: hurt.size = Vector2(304, 34 + ceili(n / 2.) * 60 + 6); hurt.position = Vector2(h.sco.x - h.sR - 16 if h else 14., y0 - 4)
	else: hurt.size = Vector2(316, 30 + n * 24 + 46); hurt.position = Vector2(26, y0)
	for i in 3:
		var b := fixes[i]; b.visible = sel_f >= 0
		if Gfx.touch: b.size = Vector2(116, 56); b.position = Vector2(hurt.size.x + 10, i * 60)          # beside the panel, once a room is chosen
		else: b.size = Vector2(96, 30); b.position = Vector2(10 + i * 100, hurt.size.y - 39)
	if go and sel_f >= 0:
		var f: Array = F.filter(func(q): return int(q[0]) == sel_f)[0]; sure_t = maxf(0, sure_t - .1); fixes[0].text = "먼저 고치기" if lead_f != sel_f else "먼저 가는 중"; fixes[1].text = "문 열기" if _at(f, 4) > 0 else "문 닫기"; fixes[2].disabled = sel_f != FIRE and _at(f, 3) <= 0; var sure := sure_t > 0
		fixes[2].text = "그래도 빼기" if sure else "공기 빼기"; if fixes[2].has_meta("sure") != sure: _hot(fixes[2], sure)
	if go: hurt.queue_redraw()
func _hot(b: Button, on: bool) -> void:
	if on: b.set_meta("sure", 1); UiKit.go(b, Vector4(8, 6, 8, 8))
	else: b.remove_meta("sure"); UiKit.dress(b, "key", Vector4(8, 6, 8, 8)); b.remove_theme_color_override("font_color")
static func _at(f: Array, i: int) -> float: return float(f[i]) if f.size() > i else 0.
func _first() -> void: lead_f = sel_f; _say("first %d" % sel_f)
func _door() -> void: for f in F: if int(f[0]) == sel_f: _say("door %d %d" % [sel_f, int(_at(f, 4) <= 0)])
func _vent() -> void:                                ## with men inside it takes a second press
	if _in(sel_f) and sure_t <= 0.: sure_t = 4.; beat = 0.
	else: sure_t = 0.; _say("vent %d" % sel_f)
func _touch_hurt(e: InputEvent) -> void:
	if not e is InputEventMouseButton or not e.pressed or e.button_index != MOUSE_BUTTON_LEFT: return
	hurt.accept_event(); for r in rows: if r[0].has_point(e.position): sel_f = -1 if sel_f == r[1] and Gfx.touch else r[1]; sure_t = 0.; beat = 0.; if main.sfx: main.sfx.play("click")
func _who(k: int) -> Array:                           ## who sees to it, in a word, and its colour
	for i in C.size():
		if int(C[i][1]) != k: continue
		if int(C[i][0]) == 1: return ["%d반 가는 중 %d초" % [i + 1, ceili(C[i][2])], CY]
		if int(C[i][0]) == 2: return ["%d반 수리 %d초" % [i + 1, ceili(C[i][2])], GR]
	return ["손 모자람", OR]
func _hurt(c: Ink) -> void:
	rows.clear(); if F.is_empty(): return
	var W := c.size.x; UiKit.plate(c, Rect2(Vector2.ZERO, c.size)); var warn := sure_t > 0.
	if warn: c.put(font, Vector2(14, 21), "수리반이 아직 안에 있습니다", RD.lightened(.15), 13)
	else:
		c.put(head, Vector2(14, 21), "고장 %d곳" % F.size(), TX, 13)
		for i in C.size():
			var s := int(C[i][0]); var p := Vector2(W - 20 - (C.size() - 1 - i) * 23, 16); var col: Color = [DIM, CY, GR, RD][clampi(s, 0, 3)]; c.draw_circle(p, 9, Color(0, 0, 0, .55), true, -1, true); c.draw_circle(p, 7.5, Color(col, .3), true, -1, true); c.draw_arc(p, 8.5, 0, TAU, 24, col, 1.6, true); c.put(num, p + Vector2(0, 4.5), str(i + 1), TX if s != 3 else RD.lightened(.3), 12, 1)
		if C.size(): c.put(font, Vector2(W - 34 - (C.size() - 1) * 23, 21), "수리반", Color(TX, .65), 12, 2)
	for i in mini(6, F.size()):
		var f: Array = F[i]; var k := int(f[0]); var fire := k == FIRE; var sp := clampf(_at(f, 3), 0, 1); var shut_ := _at(f, 4) > 0; var w := _who(k); var r := Rect2(8, 29 + i * 24, W - 16, 23) if not Gfx.touch else Rect2(8 + (i % 2) * 146, 30 + (i / 2) * 60, 142, 56); rows.append([r, k])
		var hot := Color(1, .30, .16) if fire else Color(1, .72, .38); c.draw_style_box(UiKit.box(("row" if Gfx.touch else "chip") + ("_on" if k == sel_f else "" if k != lead_f else "_mine" if Gfx.touch else "_hot"), Vector4.ZERO), r)
		if fire or sp > 0: c.draw_rect(r.grow(-3), Color(hot, .10 + .07 * sin(clock * 7.)))
		var note := "문 닫힘" if shut_ else "유폭 %d초" % ceili(BLAST - f[2]) if fire and f[2] < BLAST else "번짐 %d%%" % (sp * 100) if sp > 0 else ""; var nc := CY if shut_ else RD.lightened(.2) if fire else OR
		if Gfx.touch:
			_flame(c, r.position + Vector2(19, 17), hot, fire); c.fit_txt(r.position + Vector2(31, 22), fault_name(k), 71 if note else 104, TX, 14); c.fit_txt(r.position + Vector2(15, 41), w[0], 122, w[1], 12); if note: c.put(font, r.position + Vector2(r.size.x - 8, 21), note.replace("번짐 ", "").replace("유폭 ", ""), nc, 12, 2)
		else: _flame(c, r.position + Vector2(14, 12), hot, fire); c.fit_txt(r.position + Vector2(26, 16), fault_name(k), 100, TX, 13); c.put(font, r.position + Vector2(130, 16), note, nc, 12); c.put(font, r.position + Vector2(r.size.x - 8, 16), w[0], w[1], 12, 2)
		var b := Rect2(r.position.x + 6, r.end.y - 5, r.size.x - 12, 2); c.draw_rect(b, Color(0, 0, 0, .5)); c.draw_rect(Rect2(b.position, Vector2(b.size.x * clampf(1. - f[1], 0, 1), 2)), GR)          # how far it is mended; from the other end, how far it has spread
		if sp > 0: c.draw_rect(Rect2(b.end.x - b.size.x * sp, r.position.y + 3, b.size.x * sp, 2), Color(1, .3, .16))
func _flame(c: Ink, p: Vector2, col: Color, fire: bool) -> void:
	if fire: var s := 1. + .12 * sin(clock * 11.); c.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -8 * s), p + Vector2(3, -3), p + Vector2(5.5, -4), p + Vector2(6, 2), p + Vector2(3, 6), p + Vector2(-3, 6), p + Vector2(-6, 2), p + Vector2(-4, -3)]), col); c.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -2), p + Vector2(3, 3), p + Vector2(0, 6), p + Vector2(-3, 3)]), GOLD)
	else: c.draw_colored_polygon(PackedVector2Array([p + Vector2(1.5, -7), p + Vector2(-4.5, 1), p + Vector2(-.5, 1), p + Vector2(-1.5, 7), p + Vector2(4.5, -1.5), p + Vector2(.5, -1.5)]), col)
func _stop(c: Ink) -> void:                          ## the ship lies still: how long is left, and what they try to bring back
	var s: float = _me().get("lame", 0.); var hot := .5 + .5 * sin(clock * (12. if s < 15. else 5.)); UiKit.plate(c, Rect2(Vector2.ZERO, c.size), "box", Color(1.25, .82, .78).lerp(Color(1.7, .7, .62), hot))
	var o := Vector2(52, 46); c.draw_arc(o, 33, 0, TAU, 56, Color(1, 1, 1, .13), 5, true); c.draw_arc(o, 33, -PI / 2, -PI / 2 + TAU * clampf(s / LAME, 0, 1), 56, RD.lerp(OR, clampf(s / LAME, 0, 1)), 5, true); c.put(num, o + Vector2(0, 12), str(ceili(s)), TX, 34, 1)
	c.put(head, Vector2(102, 40), "배가 멈췄습니다", Color(1, .80, .74), 21); var w := "수리반이 지휘실로 갈 틈이 없습니다"; var col := OR; var best := 0
	for i in C.size():
		var k := int(C[i][0]); if k < 1 or k > 2: continue
		var mine := 10 if int(C[i][1]) == ROOM.size() - 1 else 0; if k + mine > best: best = k + mine; w = "%d반이 %s 살리는 중   %d초" % [i + 1, _eul(room_name(int(C[i][1]))), ceili(C[i][2])] if k == 2 else "%d반이 %s 가는 중   %d초" % [i + 1, _ro(room_name(int(C[i][1]))), ceili(C[i][2])]; col = GR if k == 2 else CY
	c.fit_txt(Vector2(102, 65), w, c.size.x - 116, col, 15)
static func _tail(w: String) -> int: return (w.unicode_at(w.length() - 1) - 0xAC00) % 28          ## the closing consonant of a word decides its particle
static func _eul(w: String) -> String: return w + ("을" if _tail(w) else "를")
static func _ro(w: String) -> String: return w + ("으로" if not _tail(w) in [0, 8] else "로")

# ------------------------------------------------------------------ what the report says
var slot := {}; var goal := PackedVector3Array(); var cur := PackedVector3Array(); var way := PackedVector3Array(); var team := PackedInt32Array(); var hp := PackedFloat32Array(); var live := PackedInt32Array(); var pu := PackedFloat32Array(); var pv := PackedFloat32Array()
var sq := {}; var ours: Array[Sq] = []; var u0 := Vector3.FORWARD; var v0 := Vector3.RIGHT; var n0 := Vector3.UP; var org := Vector3.ZERO; var set_ := false; var met := false; var last_t := 0.; var span_v := Vector2(-1e4, 1e4); var both := false
func _take(B: Dictionary) -> void:
	tick += 1; if B.t < last_t or slot.size() > 160: slot.clear(); goal.clear(); cur.clear(); way.clear(); team.clear(); hp.clear(); live.clear(); pu.clear(); pv.clear(); if B.t < last_t: set_ = false; met = false; for k in sq: sq[k].tag.queue_free()
	if B.t < last_t: sq.clear(); sel = -1
	last_t = B.t; counts[1] = 0; counts[US] = 0
	for s in B.S:
		var p := Vector3(s[2], s[4], -s[3]); var i: int = slot.get(s[0], -1)          # Net.g, written out
		if i < 0: i = slot.size(); slot[s[0]] = i; goal.append(p); cur.append(p); way.append(Vector3.ZERO); team.append(0); hp.append(1.); live.append(0); pu.append(0.); pv.append(0.)
		else: way[i] = way[i] * .8 + (p - goal[i]); goal[i] = p
		var q: Sq = sq.get(int(s[1])); if q: team[i] = q.team
		hp[i] = s[5]; live[i] = tick
	var c := [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]; ours.clear()
	for a in B.Q:
		var id := int(a[0]); var q: Sq = sq.get(id); var p := Vector3(a[5], a[7], -a[6])
		if not q: q = Sq.new(); q.id = id; q.cur = p; sq[id] = q; q.tag = Ink.new(_tag.bind(q)); q.tag.visible = false; tags.add_child(q.tag); fresh = true
		q.team = int(a[1]); q.name = a[2]; q.order = int(a[3]); q.prey = int(a[4]); q.goal = p; q.left = int(a[8]); q.was = maxi(1, int(a[9])); q.hand = bool(a[10]); q.tick = tick; counts[q.team] += q.left; if q.left > 0: c[q.team] += p * q.left
		if q.team == US: q.no = ours.size() + 1; ours.append(q)
		var g := hash([q.name, q.left, q.was, q.hand, q.order, q.no, sel == id]); if g != q.sig: q.sig = g; q.tag.queue_redraw(); cards.queue_redraw()
	both = counts[1] > 0 and counts[US] > 0
	if not both and not set_ and counts[US] > 0: set_ = true; org = c[US] / counts[US]; first_ = true          # nobody seen yet: our own ships at least
	if both and not met:                            # the plane of the fight: from us to them, as upright as that allows
		set_ = true; met = true; var a: Vector3 = c[US] / counts[US]; var b: Vector3 = c[1] / counts[1]; org = (a + b) / 2.; u0 = (b - a).normalized(); if u0.length() < .5: u0 = Vector3.FORWARD
		var up := Vector3.UP if absf(u0.y) < .9 else Vector3.RIGHT; v0 = u0.cross(up).normalized(); n0 = v0.cross(u0); first_ = true
	if not set_: return
	var lo := 1e9; var hi := -1e9
	for i in goal.size():
		if live[i] != tick: continue
		var d := goal[i] - org; var v := d.dot(v0); pu[i] = d.dot(u0); pv[i] = v; if v < lo: lo = v
		if v > hi: hi = v
	var pad := maxf(3000., (hi - lo) * .22); span_v = span_v.lerp(Vector2(lo - pad, hi + pad), 1. if first_ else .05)

# ------------------------------------------------------------------ the front: between the two sides, nearer to the weaker one
var fu := PackedFloat32Array(); var push := PackedFloat32Array(); var turn := 0; var curve := PackedVector2Array(); var glow := PackedColorArray(); var net_ := PackedVector2Array(); var P2 := Transform2D(); var hue := PackedColorArray(); var hue_u := PackedColorArray(); var first_ := true; var weave := PackedInt32Array()
func _front(i: int, k: float) -> void:              ## one place along the line; one of them a frame
	var v := lerpf(span_v.x, span_v.y, float(i) / (N - 1)); var g := -1. / pow((span_v.y - span_v.x) * .16, 2.); var wa := .0; var wb := .0; var a := 0.; var b := 0.
	for j in pu.size():
		if live[j] != tick: continue
		var d := pv[j] - v; var w := (exp(d * d * g) + .002) * (.3 + hp[j])
		if team[j] == US: wa += w; a += w * pu[j]
		elif team[j] == 1: wb += w; b += w * pu[j]
	if wa <= 0. or wb <= 0.: return
	var r := wa / (wa + wb); var to := lerpf(a / wa, b / wb, clampf(.5 + (r - .5) * .7, .15, .85)); var was := fu[i]; fu[i] = lerpf(was, to, k); push[i] = lerpf(push[i], clampf((r - .5) * 3.6 + (to - was) / 500., -1, 1), k)
func _curve() -> void:                              ## in the plane: along the line, across it
	var j := 0; var step := (span_v.y - span_v.x) / (M_ - 1)
	for i in N - 1:
		var a := fu[maxi(0, i - 1)]; var b := fu[i]; var c := fu[i + 1]; var d := fu[mini(N - 1, i + 2)]; var pa := push[i]; var pb := push[i + 1]
		for s in SUB: var t := float(s) / SUB; curve[j] = Vector2(span_v.x + step * j, cubic_interpolate(b, c, a, d, t)); hue[j] = _tone(lerpf(pa, pb, t)); j += 1
	curve[j] = Vector2(span_v.y, fu[N - 1]); hue[j] = _tone(push[N - 1])
	for i in M_: var e := clampf(minf(i, M_ - 1 - i) / 10., 0, 1); hue[i].a = e; glow[i] = Color(hue[i], .2 * e); hue_u[M_ + i].a = .17 * e; hue_u[M_ * 2 + i].a = .17 * e          # it runs out at both ends
func _tone(p: float) -> Color: return Color(.93, .95, .90).lerp(Color(1, .30, .16) if p < 0 else Color(.35, .85, 1), clampf(absf(p) * 1.8 - .15, 0, 1))          ## red where we give way, blue where they do

# ------------------------------------------------------------------ the map
var yaw := 0.; var pit := .95; var k_ := .01; var eye := Vector3.ZERO; var loose := false; var T_ := Transform3D(); var R_ := Vector3.RIGHT; var U_ := Vector3.FORWARD; var Y_ := Vector3.UP; var rings_k := 0.; var rings_p := 0.; var sel := -1; var aim := -1; var held := 0; var moved := 0.; var ptr := Vector2.ZERO; var mine := Vector3.ZERO; var ships_a := 0.; var fit_k := .01
var tri := PackedVector2Array(); var tint := PackedColorArray(); var idx := PackedInt32Array()
func _layout() -> void:
	var s := size; var tch := Gfx.touch; var h := _hud(); var e: Array = h.tui.edge if h and h.get("tui") else [10., 8., 10., 10.]; var x0: float = e[0] if tch else 24.; var x1: float = s.x - (e[2] if tch else 24.)
	if tch:
		var ch := 74.; area = Rect2(x0 + 8, 84, x1 - x0 - 158, s.y - 84 - ch - 26 - e[3]); cards.position = Vector2(x0, s.y - ch - e[3]); cards.size = Vector2(x1 - x0 - 142, ch); shut.position = Vector2(x1 - 128, 10); shut.size = Vector2(128, 58)
		var bh := clampf((s.y - 84 - e[3] - 8 * 6) / 8., 40., 72.); for i in 5: acts[i].position = Vector2(x1 - 128, 80 + i * (bh + 6)); acts[i].size = Vector2(128, bh)
		free_.position = acts[4].position + Vector2(0, bh + 6); free_.size = acts[4].size; for i in 2: var b: Button = [staff, mate][i]; b.size = Vector2(128, bh); b.position = Vector2(x1 - 128, s.y - e[3] - (2 - i) * (bh + 6) + 6)
	else:
		area = Rect2(278, 88, s.x - 278 - 32, s.y - 88 - 32); cards.position = Vector2(20, 82); cards.size = Vector2(236, 4 * 74); shut.position = Vector2(s.x - 24 - 104, 22); shut.size = Vector2(104, 36); var bw := 96.; var n := 5 + int(free_.visible); var bx := area.get_center().x - n * (bw + 6) / 2.
		for i in 5: acts[i].size = Vector2(bw, 40); acts[i].position = Vector2(bx + i * (bw + 6), area.end.y - 54)
		free_.size = Vector2(bw, 40); free_.position = Vector2(bx + 5 * (bw + 6), area.end.y - 54); for i in 2: var b: Button = [staff, mate][i]; b.size = Vector2(236, 44); b.position = Vector2(20, s.y - 24 - (2 - i) * 50 + 6)
	for c: Control in [sky, field]: c.position = area.position; c.size = area.size
	over.size = area.size
var laid := []
func _map(dt: float, B: Dictionary) -> void:
	var q: Sq = sq.get(sel); if q and (q.tick != tick or q.left < 1): sel = -1; aim = -1; q = null; cards.queue_redraw()
	free_.visible = q != null and q.hand; var l := [size, free_.visible, q != null]; if l != laid: laid = l; _layout(); page.queue_redraw(); sky.queue_redraw(); cards.queue_redraw(); if not loose: first_ = true
	for i in 5: acts[i].visible = q != null or Gfx.touch; acts[i].disabled = q == null; acts[i].set_pressed_no_signal(false); var hot := aim == i or q != null and aim < 0 and q.order == i; if acts[i].has_meta("on") != hot: _mark(acts[i], hot)
	var st_ := bool(B.st); var xo := bool(_me().get("xo", 0))
	for w in [[staff, st_], [mate, xo]]: if w[0].button_pressed != w[1] or not w[0].has_meta("set"): w[0].set_pressed_no_signal(w[1]); w[0].set_meta("set", 1); if not Gfx.touch: w[0].icon = UiKit.small("sw_on" if w[1] else "sw_off", 52)
	if not set_: field.queue_redraw(); return
	if fu.is_empty(): fu.resize(N); push.resize(N); curve.resize(M_); hue.resize(M_); glow.resize(M_); hue_u.resize(M_ * 4); hue_u.fill(Color(FOE, 0)); for i in M_ * 2: hue_u[i] = Color(BLUE, 0)
	if net_.is_empty(): for i in range(-8, 9): net_.append_array([Vector2(i, -8), Vector2(i, 8), Vector2(-8, i), Vector2(8, i)])
	if weave.is_empty(): for i in M_ - 1: for w in [[0, 1], [2, 3]]: var a: int = w[0] * M_ + i; var b: int = w[1] * M_ + i; weave.append_array([a, a + 1, b, b, a + 1, b + 1])
	if both: if first_: for i in N: _front(i, 1.)
	if both: turn = (turn + 1) % N; _front(turn, .35); if turn % 3 == 0 or first_: _curve()
	# everything glides to where the last report has it
	var g := 1. - exp(-dt * 8.); var lo := Vector2(1e9, 1e9); var hi := -lo; if _me().has("p"): mine = Net.g(_me().p) if mine == Vector3.ZERO or mine.distance_to(Net.g(_me().p)) > 2e4 else mine.lerp(Net.g(_me().p), g)
	for id in sq:
		var o: Sq = sq[id]; o.cur = o.cur.lerp(o.goal, g); if o.tick != tick or o.left < 1: o.tag.visible = false; continue
		var d := o.goal - org; var p := Vector2(d.dot(v0), d.dot(u0)); lo = lo.min(p); hi = hi.max(p)
	ships_a = clampf((k_ / fit_k - 1.3) / .4, 0, 1); if ships_a > 0: for i in cur.size(): if live[i] == tick: cur[i] = cur[i].lerp(goal[i], g)
	if not loose and hi.x > -1e8:                    # until somebody turns or zooms, the whole fight stays in the picture
		var m := (lo + hi) / 2.; var z := (hi - lo).max(Vector2(8000, 8000)); var kk := minf((area.size.x - 260) / z.x, (area.size.y - (250 if Gfx.touch else 230)) / (z.y * sin(pit))); var c := org + v0 * m.x + u0 * m.y - _flat(Vector2(0, -8)) / 1.; eye = c if first_ else eye.lerp(c, g * .3); fit_k = kk; k_ = kk if first_ else lerpf(k_, kk, g * .3)
	first_ = false; _aim_eye(); _tags(); field.queue_redraw(); over.queue_redraw()
	if absf(rings_k / maxf(1e-9, k_) - 1.) > .004 or absf(rings_p - pit) > .004: rings_k = k_; rings_p = pit; rings.queue_redraw()
	rings.position = _p(mine)
func _mark(b: Button, on: bool) -> void:
	if on: b.set_meta("on", 1)
	else: b.remove_meta("on")
	b.add_theme_stylebox_override("normal", UiKit.box("key_on" if on else "key", Vector4(8, 6, 8, 8)))
func _aim_eye() -> void:                             ## a flat picture of a tilted plane: no perspective, so that lengths can be compared
	R_ = v0 * cos(yaw) + u0 * sin(yaw); U_ = u0 * cos(yaw) - v0 * sin(yaw); Y_ = -(U_ * sin(pit) + n0 * cos(pit)); var r := R_ * k_; var y := Y_ * k_; var c := area.size / 2.
	T_ = Transform3D(Vector3(r.x, y.x, 0), Vector3(r.y, y.y, 0), Vector3(r.z, y.z, 0), Vector3(c.x - r.dot(eye), c.y - y.dot(eye), 0)); var o := _p(org); P2 = Transform2D(_p(org + v0) - o, _p(org + u0) - o, o)
func _p(w: Vector3) -> Vector2: var q := T_ * w; return Vector2(q.x, q.y)
func _flat(d: Vector2) -> Vector3: return (R_ * d.x - U_ * (d.y / sin(pit))) / k_          ## a step on the screen as a step on the plane
func spot(p: Vector2) -> Vector3: var e := eye + n0 * (org - eye).dot(n0); return e + _flat(p - _p(e))          ## the place on the plane under the pointer
func zoom_by(f: float, p := Vector2(-1, -1)) -> void:          ## p: on the screen; two fingers or the wheel
	var q := p - area.position if p.x >= 0 else area.size / 2.; _aim_eye(); var a := spot(q); k_ = clampf(k_ * f, .0004, .25); _aim_eye(); eye += a - spot(q); loose = true
func _tags() -> void:
	var w := Vector2(142, 46) if Gfx.touch else Vector2(130, 40); var fwd := Vector2(u0.dot(R_), -u0.dot(U_) * sin(pit)); var L: Array[Sq] = []
	for id in sq:
		var o: Sq = sq[id]; if o.tick != tick or o.left < 1: continue
		o.at = _p(o.cur); L.append(o)
	for o in L:
		var y: Sq = sq.get(o.prey) if o.prey >= 0 else null; var d := (y.at - o.at) if y else fwd if (o.team == US) != (o.order == BACK) else -fwd
		if d.length_squared() > 1.: o.face = o.face.lerp(d.normalized(), .15).normalized() if o.tag.visible else d.normalized()
	settle -= 1; if settle < 1:                       # find each plate a place that covers neither a squad nor another plate
		settle = 8; var P: Array[Rect2] = []; for o in L: var m := _mass(o) * .9; P.append(Rect2(o.at - Vector2(m, m), Vector2(m, m) * 2.))
		var T: Array[Rect2] = []; for i in L.size():
			var o := L[i]; var m := _mass(o) + 9.; var best := 1e9; var was := o.off
			for q in SIDES:
				var f: Vector2 = q; if o.team != US: f.y = -f.y
				var off := Vector2(-w.x / 2. + f.x * (m + w.x / 2.), -w.y / 2. + f.y * (m + w.y / 2.)); var b := Rect2(o.at + off, w).grow(1.); var bad := .5 * float(f != was) + .1 * absf(f.x)
				for j in P.size(): if j != i and b.intersects(P[j]): bad += 3.
				for t in T: if b.intersects(t): bad += 5.
				if bad < best: best = bad; o.off = f; o.box = b; if bad < .3: break
			T.append(o.box)
	for o in L: var m := _mass(o) + 9.; o.box = Rect2(o.at + Vector2(-w.x / 2. + o.off.x * (m + w.x / 2.), -w.y / 2. + o.off.y * (m + w.y / 2.)), w); o.tag.size = w; o.tag.position = o.box.position.round(); o.tag.visible = true
const SIDES := [Vector2(0, 1), Vector2(1, 0), Vector2(-1, 0), Vector2(0, -1), Vector2(.8, 1), Vector2(-.8, 1)]; var settle := 0
func _mass(o: Sq) -> float: return (15. if Gfx.touch else 13.) + minf(13., o.left * 1.7)

# ------------------------------------------------------------------ drawing it
func _page(c: Ink) -> void:
	UiKit.wall(c, Rect2(Vector2.ZERO, c.size), .42); UiKit.plate(c, area.grow(9), "pane" if Gfx.touch else "box"); c.put(head, Vector2(28, 42), "전황", TX, 24)
	if not Gfx.touch: c.put(font, Vector2(28, 62), "끌기 돌리기   휠 확대", Color(TX, .5), 12)
static var night: GradientTexture2D
func _sky(c: Ink) -> void:
	if not night: night = GradientTexture2D.new(); var g := Gradient.new(); g.set_color(0, Color(.055, .085, .115)); g.set_color(1, Color(.012, .018, .028)); night.gradient = g; night.fill = GradientTexture2D.FILL_RADIAL; night.fill_from = Vector2(.5, .5); night.fill_to = Vector2(1.05, .5); night.width = 256; night.height = 256
	c.draw_texture_rect(night, Rect2(Vector2.ZERO, c.size), false); var r := RandomNumberGenerator.new(); r.seed = 7
	for i in 170: var a := r.randf(); c.draw_circle(Vector2(r.randf() * c.size.x, r.randf() * c.size.y), .5 + a * a * 1.1, Color(.8, .88, 1, .08 + .28 * a * a))
func _rings(c: Ink) -> void:                         ## how far it is from our own ship
	var e := sin(pit); var pts := PackedVector2Array(); pts.resize(73); var n := 0; var B: Array = main.net.design.get("band", [0, 0]) if main.net.get("design") else [0, 0]
	for d in [1, 2, 5, 10, 20, 50, 100, 200, 500]:
		var r: float = d * 1000. * k_; if r < 70. or n > 3 or r > 1500.: continue
		n += 1; for i in 73: pts[i] = Vector2(cos(i * TAU / 72), sin(i * TAU / 72) * e) * r
		c.draw_polyline(pts, Color(.72, .84, .9, .20), 1.2, true); var a := Vector2(cos(.62), -sin(.62) * e) * r; c.put(num, a + Vector2(4, 0), "%d km" % d, Color(.8, .9, .95, .62), 12)
	if B[1] > 0 and B[1] * k_ > 30.: for i in 73: pts[i] = Vector2(cos(i * TAU / 72), sin(i * TAU / 72) * e) * B[1] * k_
	if B[1] > 0 and B[1] * k_ > 30.: c.draw_polyline(pts, Color(GOLD, .30), 1.6, true)
func _field(c: Ink) -> void:
	var t0 := Time.get_ticks_usec(); if not both: c.put(font, Vector2(c.size.x / 2., 40), "적을 찾는 중", Color(TX, .7), 16, 1)
	if not set_: return
	_grid(c); if both and hue_u.size(): _line(c)
	for o: Sq in sq.values(): if o.tick == tick and o.left > 0: _goes(c, o)
	if ships_a > 0: _ships(c)
	for o: Sq in sq.values(): if o.tick == tick and o.left > 0: _piece(c, o)
	spent += Time.get_ticks_usec() - t0
func _grid(c: Ink) -> void:                          ## lines on the plane, so that one sees how it lies
	var st := 5000.; while st * k_ < 60.: st *= 2.
	if net_.is_empty(): return                     # the first picture comes before the first size
	var d := eye - org; c.draw_multiline(P2 * Transform2D(Vector2(st, 0), Vector2(0, st), Vector2(snappedf(d.dot(v0), st), snappedf(d.dot(u0), st))) * net_, Color(.5, .68, .8, .075), 1.)
func _line(c: Ink) -> void:
	var L := P2 * curve; var deep := P2.basis_xform(Vector2(0, 14000.)); var all := Transform2D(0, -deep) * L; all.append_array(L); all.append_array(L); all.append_array(Transform2D(0, deep) * L)
	RenderingServer.canvas_item_add_triangle_array(c.get_canvas_item(), weave, all, hue_u)
	c.draw_polyline_colors(L, glow, 16., true); c.draw_polyline_colors(L, hue, 4., true); var n := deep.normalized() * 12.; tri.clear(); tint.clear(); idx.clear()
	for i in range(4, M_ - 4, 6): var s := (L[i + 1] - L[i - 1]).normalized() * 6.; var h := hue[i]; idx.append_array([tri.size(), tri.size() + 1, tri.size() + 2]); tri.append(L[i] - s); tri.append(L[i] + s); tri.append(L[i] + n); tint.append(h); tint.append(h); tint.append(h)
	RenderingServer.canvas_item_add_triangle_array(c.get_canvas_item(), idx, tri, tint)
func _ships(c: Ink) -> void:
	var P := T_ * cur; tri.clear(); tint.clear(); idx.clear(); var z := clampf(5. + k_ * 160., 7., 13.); var own: int = slot.get(_me().get("i", -1), -1)
	for i in P.size():
		if live[i] != tick or i == own: continue
		var q := P[i]; var p := Vector2(q.x, q.y); var w := T_.basis * way[i]; var d := Vector2(w.x, w.y).normalized() * z; if d == Vector2.ZERO: d = Vector2(0, -z)
		var s := Vector2(-d.y, d.x) * .55; var col := (BLUE if team[i] == US else FOE).darkened(.45 * (1. - hp[i])); col.a = ships_a; var b := Color(col.darkened(.35), ships_a); var n := tri.size()
		tri.append(p + d); tri.append(p - d * .7 + s); tri.append(p - d * .35); tri.append(p - d * .7 - s); tint.append(col.lightened(.35)); tint.append(col); tint.append(b); tint.append(b); idx.append(n); idx.append(n + 1); idx.append(n + 2); idx.append(n); idx.append(n + 2); idx.append(n + 3)
	if idx.size(): RenderingServer.canvas_item_add_triangle_array(c.get_canvas_item(), idx, tri, tint)
func _goes(c: Ink, o: Sq) -> void:                   ## where a squad is going: straight at them, or round the side
	var y: Sq = sq.get(o.prey) if o.prey >= 0 else null; if not y or y.tick != tick or not o.order in [ATTACK, FLANK]: return
	var d := y.at - o.at; var l := d.length(); if l < 70.: return
	d /= l; var s := Vector2(-d.y, d.x); var a := o.at + d * (_mass(o) + 4.); var b := y.at - d * (_mass(y) + 12.); var col := Color(BLUE if o.team == US else FOE, .50 if o.team == US else .34); if o.id == sel: col = Color(GOLD, .75)
	if o.order == ATTACK: c.draw_colored_polygon(PackedVector2Array([a + s * 2., b - d * 15. + s * 5., b - d * 15. + s * 12., b, b - d * 15. - s * 12., b - d * 15. - s * 5., a - s * 2.]), col); return
	var m := (a + b) / 2. + s * l * .42 * (1. if (o.at.x < y.at.x) == (d.y < 0) else -1.); var e := (b - m).normalized(); var n := Vector2(-e.y, e.x); var Lp := PackedVector2Array(); for i in 11: var t := i / 10.; Lp.append(a.lerp(m, t).lerp(m.lerp(b - e * 12., t), t))
	c.draw_polyline(Lp, col, 7., true); c.draw_colored_polygon(PackedVector2Array([b, b - e * 16. + n * 12., b - e * 16. - n * 12.]), col)
func _piece(c: Ink, o: Sq) -> void:                  ## a squad: an arrow when it goes, a block when it stands; bigger with more ships
	var r := _mass(o); var p := o.at; var f := o.face * r; var s := Vector2(-f.y, f.x); var col := (BLUE if o.team == US else FOE).darkened(.35 * (1. - float(o.left) / o.was)); var P: PackedVector2Array
	if o.order == HOLD or o.order == CLOSE: P = PackedVector2Array([p + f * .55 - s * .95, p + f * .95, p + f * .55 + s * .95, p - f * .55 + s * .95, p - f * .55 - s * .95])
	else: P = PackedVector2Array([p + f * 1.15, p + s * .95 + f * .05, p + s * .45 + f * .05, p + s * .45 - f * .8, p - s * .45 - f * .8, p - s * .45 + f * .05, p - s * .95 + f * .05])
	var T := PackedColorArray(); for q in P: T.append(col.lightened(.30) if q.y < p.y - 2. else col.darkened(.42))
	if o.id == sel: c.draw_arc(p, r * 1.55, 0, TAU, 40, GOLD, 2.4, true)
	elif aim in [ATTACK, FLANK] and o.team != US: c.draw_arc(p, r * (1.5 + .12 * sin(clock * 6.)), 0, TAU, 40, FOE.lightened(.25), 2.4, true)
	var R := P.duplicate(); R.append(P[0]); c.draw_polyline(R, Color(0, 0, 0, .8), 6., true); c.draw_polygon(P, T); c.draw_polyline(R, col.lightened(.45), 1.5, true)
	if o.no: c.put(num, p + Vector2(0, 6) - f * .06, str(o.no), Color.WHITE, 17, 1)
func _over(c: Ink) -> void:
	var p := _p(mine); var w: Vector3 = _me().rot * Vector3.RIGHT if _me().get("rot") is Quaternion else (Net.gq(_me().q) * Vector3.RIGHT if _me().has("q") else u0); var d := Vector2(w.dot(R_), w.dot(Y_)); d = d.normalized() * 13. if d.length() > .05 else Vector2(0, -13); var s := Vector2(-d.y, d.x) * .62; var L := PackedVector2Array([p + d * 1.15, p - d * .8 + s, p - d * .35, p - d * .8 - s, p + d * 1.15])
	c.draw_circle(p, 19, Color(GOLD, .16 + .06 * sin(clock * 4.)), true, -1, true); c.draw_arc(p, 19, 0, TAU, 40, GOLD, 2., true); c.draw_polyline(L, Color(0, 0, 0, .85), 5., true); c.draw_colored_polygon(L.slice(0, 4), Color.WHITE); c.put(head, p + Vector2(24, -12), "내 배", GOLD, 14)
	if aim < 0: return
	var t: String = "어느 분대를 칠까요?" if aim == ATTACK else "어느 분대를 돌아서 칠까요?" if aim == FLANK else "어디를 지킬까요?"; var z := c.head.get_string_size(t, 0, -1, 17).x; var r := Rect2(c.size.x / 2 - z / 2 - 22, c.size.y - (52 if Gfx.touch else 112), z + 44, 40); UiKit.plate(c, r, "key_go"); c.put(head, r.position + Vector2(r.size.x / 2, 26), t, Color.WHITE, 17, 1); var q: Sq = sq.get(sel); if not q or Gfx.touch or ptr == Vector2.ZERO: return
	c.draw_dashed_line(q.at, ptr, Color(GOLD, .8), 2., 8., true, true); if aim == HOLD: c.draw_arc(ptr, 13, 0, TAU, 28, GOLD, 2., true)
func _tag(c: Ink, o: Sq) -> void:
	var us := o.team == US; var r := Rect2(Vector2.ZERO, c.size); c.draw_style_box(UiKit.box("chip_on" if o.id == sel else "chip", Vector4.ZERO, Color.WHITE if o.id == sel else Color(.62, .80, 1.) if us else Color(1.15, .62, .56)), r); var col := BLUE if us else FOE; var hx := 20. if o.hand else 0.; if o.hand: _hand(c, Vector2(r.size.x - 16, 14), 7., GOLD)
	c.put(num, Vector2(r.size.x - 10 - hx, 19), "%d/%d" % [o.left, o.was] if o.team == US else str(o.left), TX, 14, 2); c.fit_txt(Vector2(10, 18), o.name, r.size.x - 56 - hx, col.lightened(.55), 14); _pips(c, Rect2(10, r.size.y - 16, r.size.x - 20, 7), o, col)
func _pips(c: Ink, r: Rect2, o: Sq, col: Color) -> void:          ## one piece for every ship it came with
	var n := mini(o.was, 12); var w := r.size.x / n; var k := roundi(float(o.left) / o.was * n); for i in n: c.draw_rect(Rect2(r.position.x + i * w, r.position.y, w - 2.5, r.size.y), col if i < k else Color(0, 0, 0, .5))
func _hand(c: Ink, p: Vector2, r: float, col: Color) -> void:     ## commanded by hand
	for q in [[-.52, -.55], [-.17, -.92], [.18, -.88], [.52, -.58]]: c.draw_line(p + Vector2(q[0], .15) * r, p + Vector2(q[0], q[1]) * r, col, r * .27, true)
	c.draw_colored_polygon(PackedVector2Array([p + Vector2(-.66, -.05) * r, p + Vector2(.66, -.05) * r, p + Vector2(.6, .6) * r, p + Vector2(.25, 1.) * r, p + Vector2(-.3, 1.) * r, p + Vector2(-.66, .5) * r]), col); c.draw_line(p + Vector2(-.55, .55) * r, p + Vector2(-1.02, .0) * r, col, r * .28, true)

# ------------------------------------------------------------------ the squads one commands, and what they are told
func _card(i: int) -> Rect2: var n := maxi(4, ours.size()); return Rect2(i * cards.size.x / n + 3, 2, cards.size.x / n - 6, cards.size.y - 4) if Gfx.touch else Rect2(0, i * 74, cards.size.x, 68)
func _cards(c: Ink) -> void:
	for i in ours.size():
		if i > 3 and not Gfx.touch: break
		var o := ours[i]; var r := _card(i); var on := o.id == sel; c.draw_style_box(UiKit.box("row" + ("_on" if on else "_mine" if o.hand else ""), Vector4.ZERO), r); var a := r.position; var dead := o.left < 1; var hx := 24. if o.hand else 0.; c.put(num, a + Vector2(22, 31), str(i + 1), GOLD if on else Color(TX, .75), 24, 1)
		c.fit_txt(a + Vector2(42, 25), o.name, r.size.x - 100 - hx, TX if not dead else DIM, 16); c.put(num, a + Vector2(r.size.x - 12 - hx, 25), "%d/%d" % [o.left, o.was], TX if o.left * 2 > o.was else OR, 16, 2); if o.hand: _hand(c, a + Vector2(r.size.x - 19, 20), 8., GOLD)
		c.put(font, a + Vector2(42, 44), "전멸" if dead else DOING[clampi(o.order, 0, 4)], RD if dead else Color(TX, .7), 13); _pips(c, Rect2(a + Vector2(42, r.size.y - 16), Vector2(r.size.x - 56, 6)), o, BLUE)
func _touch_cards(e: InputEvent) -> void:
	if not e is InputEventMouseButton or not e.pressed or e.button_index != MOUSE_BUTTON_LEFT: return
	cards.accept_event(); for i in ours.size(): if _card(i).has_point(e.position): pick(i)
func pick(i: int) -> void:
	if i < 0 or i >= ours.size() or ours[i].left < 1: return
	_choose(ours[i].id)
func _choose(id: int) -> void:
	aim = -1; sel = -1 if sel == id else id; cards.queue_redraw(); for o in ours: o.tag.queue_redraw()
	if main.sfx: main.sfx.play("click")
func order(i: int) -> void:
	if not sq.has(sel): return
	if i in [BACK, CLOSE]: aim = -1; _say("sq %d %d" % [i, sel]); return
	aim = -1 if aim == i else i; ptr = Vector2.ZERO; if main.sfx: main.sfx.play("click")
func give() -> void: aim = -1; _say("sq free %d" % sel)
func _tell(what: int, prey: int, p := Vector3.ZERO) -> void: var s := Net.s(p); aim = -1; _say("sq %d %d %d" % [what, sel, prey] + (" %.0f %.0f %.0f" % [s.x, s.y, s.z] if what == HOLD else ""))
func _under(p: Vector2) -> Sq:                       ## the squad there: its plate first, then the nearest piece
	var best: Sq = null; var bd := 46. if Gfx.touch else 32.
	for o: Sq in sq.values(): if o.tick == tick and o.left > 0 and o.box.has_point(p): return o
	for o: Sq in sq.values(): if o.tick == tick and o.left > 0 and o.at.distance_to(p) < bd: bd = o.at.distance_to(p); best = o
	return best
func _touch_map(e: InputEvent) -> void:
	field.accept_event()
	if e is InputEventMouseMotion:
		ptr = e.position; if not held: return
		moved += e.relative.length(); if moved < (14. if Gfx.touch else 6.): return
		loose = true; if held == MOUSE_BUTTON_MIDDLE: eye -= _flat(e.relative)
		else: yaw = wrapf(yaw - e.relative.x * .006, -PI, PI); pit = clampf(pit + e.relative.y * .005, .35, 1.5)
	elif e is InputEventMouseButton:
		if e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]: zoom_by(1. if not e.pressed else 1.15 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1. / 1.15, e.position + area.position)
		elif e.pressed: held = e.button_index; moved = 0.
		elif held:
			var b := held; held = 0; if moved < (14. if Gfx.touch else 6.) and b != MOUSE_BUTTON_MIDDLE: _press(e.position, b == MOUSE_BUTTON_RIGHT)
func _press(p: Vector2, right: bool) -> void:
	var o := _under(p)
	if right:                                        # the other button: at them, or there
		if aim >= 0: aim = -1
		elif sel >= 0 and o and o.team != US: _tell(ATTACK, o.id)
		elif sel >= 0 and not o: _tell(HOLD, -1, spot(p))
	elif aim == HOLD: _tell(HOLD, -1, spot(p))
	elif aim >= 0 and o and o.team != US: _tell(aim, o.id)
	elif o and o.team == US: _choose(o.id)
