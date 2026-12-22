class_name Hud extends HudBase
const LVL := ["", "1 탐지", "2 추적", "3 사격 해법", "4 부위 락온"]
const BTN := [["target", "표적 전환", "T"], ["threat", "위협 지정", "Q"], ["look", "표적 보기", "C"], ["radar", "레이더", "R"], ["free", "포탑 사격", "G"], ["gun", "기수 추적", "B"], ["spinal", "주포 발사", "Space"], ["aim", "함수를 시선으로", "F"], ["match", "상대속도 맞춤", "V"], ["full", "최대 추력", "X"], ["cut", "추력 끄기", "Z"], ["missile", "미사일", "M"], ["field", "왜곡장", "1"], ["inertia", "관성 저장", "2"], ["nano", "나노 재건", "3"], ["phantom", "허상 함대", "4"], ["oracle", "예측핵", "5"], ["warp", "워프", "6"], ["jam", "전파 방해", "7"], ["xo", "부함장", "P"], ["inside", "함선 안으로", "Tab"], ["torp", "어뢰 발사", "N"], ["eject", "원자로 떼어 내기", "E"]]
const TOG := ["radar", "free", "gun", "match", "field", "inertia", "nano", "oracle", "jam", "xo"]
var dock := RefitUI.new(); var fit := Label.new(); var fitb := Button.new()
var nav := NavUI.new(); var trip := Button.new(); var tripn := Button.new(); var docked := false; var big := false; var pcls := -1; var pick := [1, 0]
var side := HudSide.new(); var side_at := -1.; var menu: Control; var bar := HFlowContainer.new(); var parts := HFlowContainer.new(); var tex := TextureRect.new(); var btn := {}; var pbtn := {}; var note := ""; var sig := ""; var fps := 60.

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; font.font_names = PackedStringArray(["Malgun Gothic", "Noto Sans CJK KR", "sans-serif"])
	var th := Theme.new(); th.default_font = font; th.default_font_size = 14
	for s in [["normal", Color(.05, .085, .11, .88), LN], ["hover", Color(.08, .14, .18, .95), CY], ["pressed", Color(.09, .24, .31, .95), CY], ["hover_pressed", Color(.11, .28, .36, .95), CY], ["disabled", Color(.04, .05, .06, .7), Color(.12, .15, .17)], ["focus", Color(0, 0, 0, 0), Color(0, 0, 0, 0)]]:
		var b := StyleBoxFlat.new(); b.bg_color = s[1]; b.border_color = s[2]; b.set_border_width_all(1); b.content_margin_left = 11; b.content_margin_right = 11; b.content_margin_top = 6; b.content_margin_bottom = 6; th.set_stylebox(s[0], "Button", b)
		if s[0] in ["normal", "focus"]: th.set_stylebox(s[0], "LineEdit", b)
	th.set_color("font_color", "Button", TX); th.set_color("font_disabled_color", "Button", Color(.35, .4, .43)); theme = th
	tex.texture = main.zoom.get_texture(); tex.mouse_filter = MOUSE_FILTER_IGNORE; tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; tex.show_behind_parent = true; side.main = main; side.font = font; side.hud = self; side.show_behind_parent = true; side.mouse_filter = MOUSE_FILTER_IGNORE; add_child(side); add_child(tex); add_child(bar); add_child(parts); bar.alignment = FlowContainer.ALIGNMENT_CENTER; bar.mouse_filter = MOUSE_FILTER_IGNORE; parts.mouse_filter = MOUSE_FILTER_IGNORE
	for b in BTN: var k := Button.new(); k.text = "%s  %s" % [b[1], b[2]]; k.focus_mode = FOCUS_NONE; k.toggle_mode = b[0] in TOG; k.pressed.connect(main.act.bind(b[0])); bar.add_child(k); btn[b[0]] = k
	nav.main = main; nav.hud = self; add_child(nav); _menu(); dock.main = main; add_child(dock); dock.back.connect(func(): dock.visible = false; if not main.started: menu.visible = true; note = ""; _fit())
	dock.launch.connect(func(): dock.visible = false; if main.started: main.net.send("refit " + " ".join(dock.now().map(func(x): return str(int(x))))) else: _go.call()); berthb.text = "개조하기"; berthb.focus_mode = FOCUS_NONE; berthb.add_theme_font_size_override("font_size", 17); berthb.pressed.connect(func(): berth(false); dock.open(int(main.net.design.get("k", 0)))); add_child(berthb); berthb.visible = false; _fit(); show_game(false)
var berthb := Button.new(); var credit := Label.new()
func _plate() -> StyleBoxFlat: var b := StyleBoxFlat.new(); b.bg_color = Color(.02, .032, .045, .94); b.border_color = LN; b.set_border_width_all(1); b.set_content_margin_all(16); return b
const CREDITS := "별 28,901개와 항성계 876개의 위치, 밝기, 색\nHYG v4.4, David Nash (astronexus)   CC BY-SA 4.0\n거리와 이름을 정리하고 한글 이름을 붙여 고쳤습니다. 이 게임의 별 자료도 같은 조건으로 씁니다\n\n실제로 발견된 외계 행성 226개\nNASA Exoplanet Archive, Planetary Systems Composite Parameters, 2026-12-23\n측정되지 않은 값은 추정했고, 가상의 행성은 별 지도에 따로 표시했습니다\n\n태양계 천체의 2026년 12월 23일 위치\nNASA/JPL 자료\n\n행성과 은하수 그림\nSolar System Scope   CC BY 4.0   크기와 밝기를 고쳤습니다\n지구 땅과 바다: NASA Blue Marble Next Generation\n지구의 밤: NASA Black Marble 자료를 쓴 Solar System Scope 그림\n달의 높낮이: NASA SVS CGI Moon Kit (LOLA)"
func berth(v: bool) -> void: berthb.visible = v         ## made fast at a harbour: the yard is open

func show_game(v: bool) -> void: tex.visible = false; bar.visible = v; parts.visible = v
var ins := false
func set_inside(v: bool) -> void: ins = v; bar.visible = not v; parts.visible = false
func enter() -> void:
	menu.visible = false; note = ""; show_game(true)
	for k in ["field", "inertia", "nano", "phantom", "oracle", "warp", "jam"]: btn[k].visible = main.net.has(k)
	btn.torp.visible = main.net.has("torp") and main.net.has("spinal"); btn.missile.visible = main.net.has("mis"); big = int(main.net.design.get("k", 0)) == 1
	btn.spinal.visible = main.net.has("spinal") or main.net.has("torp"); btn.spinal.text = "어뢰 발사  Space" if main.net.has("torp") and not main.net.has("spinal") else "주포 발사  Space"; btn.eject.visible = false
	if main.net.design.get("auto", 0): btn.field.text = "왜곡장 계속 켜기  1"; btn.phantom.text = "허상 함대  4" if big else "허상  4"
func message(t: String) -> void: note = t; if not main.started: menu.visible = not dock.visible
func _fit() -> void: fit.text = RefitUI.title(dock.opt if pick[0] == 1 else dock.bopt); fit.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
var _go := Callable(); var foes: Array = []

func _menu() -> void:
	menu = Control.new(); menu.set_anchors_and_offsets_preset(PRESET_FULL_RECT); menu.mouse_filter = MOUSE_FILTER_IGNORE; add_child(menu); menu.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var v := VBoxContainer.new(); v.position = Vector2(90, 0); v.set_anchors_preset(PRESET_LEFT_WIDE); v.offset_left = 90; v.offset_right = 470; v.alignment = BoxContainer.ALIGNMENT_CENTER; v.add_theme_constant_override("separation", 10); menu.add_child(v)
	var t := Label.new(); t.text = "함선 전투"; t.add_theme_font_size_override("font_size", 46); v.add_child(t)
	fit.add_theme_font_size_override("font_size", 13); fit.add_theme_color_override("font_color", CY); fitb.text = "개조"; fitb.pressed.connect(func(): menu.visible = false; note = ""; dock.open(1 - pick[0]))
	var nm := LineEdit.new(); nm.text = "함장"; nm.max_length = 8; nm.placeholder_text = "함장 이름"; v.add_child(nm)
	var go := func(host: String, spawn: bool, bots: int): note = "접속 중"; main.play(host, nm.text.strip_edges() if nm.text.strip_edges() else "함장", spawn, bots, 8080, 0 if pick[0] == 1 else 1, ["strike", "strike", "strike", "spine", "spine", "titan"][pick[1]], dock.opt if pick[0] == 1 else dock.bopt)
	_choice(v, "내 함선", ["8 km 최종 함선", "300 m 순양함"], 0); v.add_child(fit); v.add_child(fitb)
	_choice(v, "상대", ["공격대 4척", "공격대 6척", "대함대 24척", "순양함 6척", "순양함 1척", "8 km 함선 1척"], 1)
	var a := Button.new(); a.text = "바로 전투"; a.add_theme_font_size_override("font_size", 20); v.add_child(a)
	var tr := func(how: String, host := "127.0.0.1", spawn := true): note = "접속 중"; main.play(host, nm.text.strip_edges() if nm.text.strip_edges() else "함장", spawn, 0, 8080, 0 if pick[0] == 1 else 1, "spine", dock.opt if pick[0] == 1 else dock.bopt, how)
	var kept: Dictionary = main.net.saved(); var th := HBoxContainer.new(); v.add_child(th); v.move_child(th, 1); trip.add_theme_font_size_override("font_size", 20); trip.size_flags_horizontal = SIZE_EXPAND_FILL; th.add_child(trip); Space.load_all()
	trip.text = "여행 이어하기" if kept.size() else "여행 시작"; trip.pressed.connect(func(): tr.call("on" if kept.size() else "new"))
	if kept.size():
		var kl := Label.new(); kl.text = "%s   %s   가 본 별 %d곳" % [Space.systems[clampi(kept.sys, 0, Space.systems.size() - 1)].name, "8 km 최종 함선" if kept.cls == 1 else "300 m 순양함", kept.been]; kl.add_theme_font_size_override("font_size", 13); kl.add_theme_color_override("font_color", CY); v.add_child(kl); v.move_child(kl, 2)
		tripn.text = "새로 시작"; th.add_child(tripn); tripn.pressed.connect(func(): if tripn.text == "새로 시작": tripn.text = "정말 처음부터?" else: tr.call("new"))
	_go = func(): go.call("127.0.0.1", true, [4, 6, 24, 6, 1, 1][pick[1]]); a.pressed.connect(func(): _go.call())
	var h := HBoxContainer.new(); v.add_child(h); var ip := LineEdit.new(); ip.text = "127.0.0.1"; var cf := ConfigFile.new(); cf.load("user://captain.cfg"); ip.text = str(cf.get_value("server", "address", "127.0.0.1")); ip.size_flags_horizontal = SIZE_EXPAND_FILL; ip.placeholder_text = "서버 주소"; h.add_child(ip); var pw := LineEdit.new(); pw.secret = true; pw.text = str(cf.get_value("server", "word", "")); pw.placeholder_text = "암호"; pw.custom_minimum_size.x = 90; h.add_child(pw)
	var far := func(): main.net.word = pw.text.strip_edges(); main.net.captain_key(); var c := ConfigFile.new(); c.load("user://captain.cfg"); c.set_value("server", "address", ip.text.strip_edges()); c.set_value("server", "word", pw.text.strip_edges()); c.save("user://captain.cfg")
	var j := Button.new(); j.text = "서버 접속"; h.add_child(j); j.pressed.connect(func(): far.call(); go.call(ip.text.strip_edges(), false, 1)); var jt := Button.new(); jt.text = "여행"; h.add_child(jt); jt.pressed.connect(func(): far.call(); tr.call("on", ip.text.strip_edges(), false))
	var cr := Button.new(); cr.text = "자료 출처"; cr.add_theme_font_size_override("font_size", 12); cr.set_anchors_preset(PRESET_BOTTOM_RIGHT); menu.add_child(cr); cr.position = Vector2(size.x - 110, size.y - 44); cr.pressed.connect(func(): credit.visible = not credit.visible; credit.reset_size(); credit.position = menu.size - credit.size - Vector2(20, 56))
	credit.text = CREDITS; credit.add_theme_font_size_override("font_size", 13); credit.add_theme_stylebox_override("normal", _plate()); credit.visible = false; menu.add_child(credit); menu.resized.connect(func(): cr.position = menu.size - Vector2(104, 44))
	var q := Label.new(); q.text = "드래그로 둘러보고 휠로 거리를 바꿉니다.\n적이 있는 쪽을 보고 휠클릭하면 표적으로 지정합니다.\n8 km 함선은 나머지도 알아서 락온해 포탑과 미사일을 나눠 쏩니다.\nR 레이더 → T 표적 → G 포탑 사격\n경고가 뜨면 Q로 위협을 바로 표적 지정\n기수는 표적을 알아서 따라갑니다. 정렬되면 Space로 주포 발사\nW A S D 직접 조타, B 다시 표적 추적\nF 보는 방향으로 자동 회전\nShift, Ctrl 스로틀 올리고 내리기   X 최대   Z 끄기\nF11 전체 화면\nM 미사일   Tab 함선 안으로 들어가기\n1~7 특수 장비 (개조에 따라 다름)   N 공성 어뢰\nE 폭주한 보조 원자로 떼어 내기   Esc 두 번 이 화면으로\n6 워프: 표적을 보고 누르면 표적 곁으로, 아니면 보는 방향으로\n여행: L 항성계 지도   K 별 지도   J 출발하고 멈추기   H 정박, 작업정"; q.add_theme_color_override("font_color", Color(.62, .72, .78)); v.add_child(q)

func _choice(v: Control, name_: String, L: Array, k: int) -> void:
	var l := Label.new(); l.text = name_; l.add_theme_color_override("font_color", Color(.62, .72, .78)); v.add_child(l); var h := HFlowContainer.new(); v.add_child(h); var g := ButtonGroup.new(); pick[k] = 0
	for i in L.size():
		var b := Button.new(); b.text = L[i]; b.toggle_mode = true; b.button_group = g; b.button_pressed = i == 0; h.add_child(b); if k == 1: foes.append(b)
		b.pressed.connect(_picked.bind(k, i))

func _picked(k: int, i: int) -> void:
	pick[k] = i
	if k == 0:
		_fit()
		var f: int = 4 if i == 1 else 0; pick[1] = f; for b in foes.size(): foes[b].set_pressed_no_signal(b == f)          # a fair opponent for this size
		_ship_view()

func _ship_view() -> void:
	if pick[0] == 0 and dock.bopt.is_empty() and main.title[1].D.get("opt", []).is_empty(): main.show_title(1); return
	var d := Net.refit_design(dock.opt) if pick[0] == 1 else Net.refit_design(dock.bopt) if dock.bopt.size() else Net.prototype()
	if d.is_empty(): main.show_title(1 - pick[0])
	else: main.show_refit(d)

func _process(dt: float) -> void:
	fps = lerpf(fps, 1. / maxf(dt, .0001), .05); queue_redraw(); var s := size; var w := minf(s.x * .32, 460)
	tex.position = Vector2(s.x - w - 14, 44); tex.size = Vector2(w, w); bar.size = Vector2(s.x - 700, 0); bar.position = Vector2(350, s.y - bar.get_combined_minimum_size().y - 12); parts.position = Vector2(s.x - w - 14, w + 126); parts.size = Vector2(w, 0)
	berthb.position = Vector2(s.x / 2 - 60 - berthb.size.x / 2, 84); if berthb.visible and (main.st.is_empty() or main.st.get("nav", {}).get("hb", -1) < 0 or main.st.nav.md != 0 or ins or nav.mode != ""): berthb.visible = false
	side.visible = main.st.size() > 0 and not ins and not dock.visible and nav.mode == ""; bar.visible = side.visible; side.size = s
	if main.st.is_empty(): return
	if main.net.last().at != side_at or absf(main.want - side.want) > .001: side_at = main.net.last().at; side.want = main.want; side.queue_redraw()
	var m: Dictionary = main.net.last().me; var t: Dictionary = main.target(); tex.visible = t.has("rot") and not ins; if int(w) != main.zoom.size.x and w > 64: main.zoom.size = Vector2i(int(w), int(w))
	for k in TOG: btn[k].set_pressed_no_signal(bool(m.get(k, 0)))
	btn.torp.modulate = OR if m.trl <= 0 and m.trn > 0 and t.get("l", 0) >= 2 else Color.WHITE
	btn.spinal.modulate = OR if (m.trl <= 0 and m.trn > 0 and t.get("l", 0) >= 2 if main.net.has("torp") and not main.net.has("spinal") else m.e > .8 and m.dark <= 0) else Color.WHITE
	btn.eject.visible = m.get("fuse", 0) > 0; btn.eject.modulate = Color(1, .4, .3)
	var pulse := Color(1, .45, .35).lerp(Color.WHITE, .5 + .5 * sin(Net.now() * 9)); var gun_ := false; var torp_ := false
	for d in m.get("dgr", []): gun_ = gun_ or d.k < 2; torp_ = torp_ or d.k == 2
	btn.threat.modulate = pulse if gun_ or torp_ else Color.WHITE; btn.field.modulate = pulse if gun_ and not m.field and m.col <= 0 else Color.WHITE
	btn.phantom.modulate = pulse if (gun_ or torp_) and m.pcd <= 0 else Color.WHITE; btn.oracle.modulate = pulse if torp_ and not m.oracle else Color.WHITE
	var aim_t: bool = t.has("pos") and t.pos.normalized().dot(main.fwd()) > .985          # same cone as the server
	btn.warp.text = "워프 %d초  6" % ceili(m.wcd) if m.get("wcd", 0) > 0 else "워프: %s 곁으로  6" % t.get("n", "표적") if aim_t else "워프: 시선 방향 %d km  6" % (main.net.design.get("warp", 0) / 4000.)
	btn.warp.modulate = Color(.65, .75, 1) if m.get("wcd", 0) <= 0 and m.e >= .6 else Color(1, 1, 1, .55)
	parts.visible = t.has("mods") and not ins
	if parts.visible:
		if pcls != int(t.c):
			pcls = int(t.c); for i in pbtn: pbtn[i].queue_free()
			pbtn.clear(); var TD: Array = main.net.designs[pcls].mods
			for i in TD.size():
				var d: Dictionary = TD[i]
				if not d.type in (["reactor", "engine", "magazine", "sensor", "core", "ring", "foundry", "oracle", "jammer"] if main.net.is_big(pcls) else ["reactor", "capacitor", "engine", "magazine", "sensor", "core", "turret", "launcher"]): continue
				var b := Button.new(); b.text = main.part_name(d); b.focus_mode = FOCUS_NONE; b.toggle_mode = true; b.add_theme_font_size_override("font_size", 12); parts.add_child(b); pbtn[i] = b
				b.pressed.connect(func(): main.net.send("part %d" % (-1 if int(main.net.last().me.part) == i else i)))
		for i in pbtn: pbtn[i].disabled = t.mods[i][0] <= 0; pbtn[i].set_pressed_no_signal(int(m.part) == i)

static func km(d: float) -> String: return "%.1f km" % (d / 1000) if d >= 1e4 else "%d m" % d
func at(d: Vector3) -> Array:
	var c: Camera3D = main.cam; var p := c.position + d
	if absf(c.basis.z.dot(d)) < 1e-3 * d.length() or d == Vector3.ZERO: return [Vector2(-1e4, -1e4), false]          # level with the lens
	return [c.unproject_position(p), not c.is_position_behind(p)]
func brackets(p: Vector2, r: float, c: Color) -> void:
	for a in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]: draw_line(p + a * r, p + a * Vector2(r, r * .45), c, 1.5, true); draw_line(p + a * r, p + a * Vector2(r * .45, r), c, 1.5, true)

func _draw() -> void:
	if note: mid(Vector2(size.x / 2, size.y * .2), note, OR, 22)
	var st: Dictionary = main.st
	if st.is_empty():
		if menu.visible: draw_rect(Rect2(60, size.y / 2 - 430, 490, 860), Color(.01, .016, .024, .72))
		return
	if main.white > .01: draw_rect(Rect2(Vector2.ZERO, size), Color(.85, .93, 1, main.white))
	var m: Dictionary = st.me; var t: Dictionary = main.target(); var s := size; var w := tex.size.x; var c := s / 2
	var b := at(m.rot * Vector3.RIGHT * 1e5)
	if b[1]: for a in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]: draw_line(b[0] + a * 5, b[0] + a * 15, TX, 1.5, true)
	if b[1] and m.get("man", 0): draw_arc(b[0], 22, 0, TAU, 32, Color(TX, .5), 1.2, true); if main.helm != Vector2.ZERO: var hd := Vector2(main.helm.x, -main.helm.y).normalized(); draw_line(b[0] + hd * 24, b[0] + hd * 40, GR, 3, true)
	if b[1] and m.gun and not m.match and not m.get("man", 0) and m.gerr < 0 and t.get("alive", 0): mid(b[0] + Vector2(0, 34), "표적 추적", TX, 12)
	if b[1] and m.gun and not m.get("man", 0) and m.inertia and m.debt >= .7: mid(b[0] + Vector2(0, 52), "관성 부채 때문에 천천히 도는 중", OR, 12)
	if b[1] and m.get("man", 0): mid(b[0] + Vector2(0, 58), "직접 조타", TX, 12)
	if b[1] and m.gun and m.get("steer", 0) > 0 and main.net.has("spinal"):            # the muzzle field reaches anything inside this ring
		var ring := PackedVector2Array(); var se := deg_to_rad(m.steer); var seen := true
		for i in 65: var e := at(m.rot * Vector3(cos(se), sin(se) * cos(i * TAU / 64), sin(se) * sin(i * TAU / 64)) * 1e5); ring.append(e[0]); seen = seen and e[1]
		if seen: draw_polyline(ring, Color(GR if m.gerr >= 0 and m.gerr < 1e-4 else OR, .55), 1.5, true)
	var over := ahead(); var crowd: bool = st.trk.size() > 8
	for k in st.trk:
		var has: bool = k.has("pos"); var q := at(k.pos - main.cam.position if has else k.dir * 1e5); var sel: bool = k.i == m.tgt; var dead: bool = k.get("alive", 1) == 0; var col := DIM if dead else GR if k.has("fr") else OR if sel else CY; var p: Vector2 = q[0]
		if not q[1] or p.x < 30 or p.y < 30 or p.x > s.x - 30 or p.y > s.y - 30 or (p.x > s.x - w - 130 and p.y < w + 110):
			var l: Vector3 = main.cam.basis.inverse() * (k.pos if has else k.dir); var a := Vector2(l.x, -l.y).normalized(); p = c + a * minf(s.x, s.y) * .36; var n := a.orthogonal() * 7
			draw_colored_polygon(PackedVector2Array([p + a * 13, p - a * 5 + n, p - a * 5 - n]), col); if not crowd or sel or over == k.i or (has and k.pos.length() < 3.5e4): txt(p + Vector2(16, 5), km(k.pos.length()) if has else "방향만", col)
			if over == k.i: draw_arc(p, 24, 0, TAU, 32, Color(TX, .8), 1.5, true)
			continue
		if over == k.i and not sel: draw_arc(p, 30, 0, TAU, 40, Color(TX, .8), 1.5, true)
		if k.l == 1: draw_arc(p, 21, 0, TAU, 32, col, 1.3, true); txt(p + Vector2(28, 5), "미상 신호", col); continue
		if k.get("lk", 0) and k.l >= 3 and not sel and not dead: draw_polyline(PackedVector2Array([p + Vector2(0, -11), p + Vector2(11, 0), p + Vector2(0, 11), p + Vector2(-11, 0), p + Vector2(0, -11)]), GR, 1.4, true)      # held by the fire control
		brackets(p, 16, col); var D: float = k.pos.length(); var cl: float = -(k.vel - m.vel).dot(k.pos / D)
		if sel and k.l < 4: draw_arc(p, 20 + 70 * (1 - k.sol), 0, TAU, 48, Color(col, .7), 1.2, true)
		if crowd and not sel and over != k.i: if not dead: txt(p + Vector2(22, 5), km(D), Color(col, .75), 12); continue
		if crowd and not sel and over != k.i: continue
		if sel and not dead: _band(p, D, cl)
		txt(p + Vector2(25, -4), ("잔해 " if dead else "") + String(k.get("n", "접촉 %d" % k.i)), col); txt(p + Vector2(25, 13), "%s   %s %d m/s" % [km(D), "접근" if cl >= 0 else "이탈", absf(cl)], col, 13)
	if t.has("vel"):
		var rv: Vector3 = m.vel - t.vel
		if rv.length() > 5: var q := at(rv.normalized() * 1e5); if q[1]: draw_arc(q[0], 7, 0, TAU, 20, GR, 1.4, true); draw_line(q[0] - Vector2(15, 0), q[0] - Vector2(7, 0), GR, 1.4); draw_line(q[0] + Vector2(7, 0), q[0] + Vector2(15, 0), GR, 1.4)
	if m.has("lead") and t.has("pos") and main.net.has("spinal"):
		var q := at(Net.g(m.lead) * 1e5); var ok: bool = m.gerr >= 0 and m.gerr * t.pos.length() < 20; var col := GR if ok else OR
		if q[1]: draw_arc(q[0], 10, 0, TAU, 24, col, 1.5, true); draw_circle(q[0], 2.5, col); var gl := ("주포 정렬됨" if m.get("tof", 0) < 6 else "정렬됨, 도달 %d초" % m.tof) if ok else "주포 오차 %.2f°" % (m.gerr * 57.3); txt(q[0] - Vector2(28 + font.get_string_size(gl, 0, -1, 13).x, -5), gl, col, 13)
	if m.has("fut") and t.has("pos"):                       # predicted path
		var last: Vector2 = at(t.pos - main.cam.position)[0]; var ok: bool = at(t.pos - main.cam.position)[1]
		for i in m.fut.size(): var q := at(Net.g(m.fut[i][0]) - main.cam.position); if q[1] and ok: draw_line(last, q[0], Color(GR, .55), 1.2, true); draw_circle(q[0], 2.6, GR); last = q[0]
	if m.has("inc"):                                          # impact points on our own hull, seconds ahead
		var n := 0
		for i in m.inc:
			var q := at(m.rot * Net.g([i[0], i[1], i[2]]) - main.cam.position); if not q[1] or n > 30: continue
			n += 1; var k: float = clampf(1 - i[3] / 8., .15, 1); var col := Color(RD, .35 + .65 * k); draw_arc(q[0], 6 + 22 * (1 - k), 0, TAU, 28, col, 1.5, true); draw_line(q[0] - Vector2(4, 0), q[0] + Vector2(4, 0), col, 1.5); draw_line(q[0] - Vector2(0, 4), q[0] + Vector2(0, 4), col, 1.5)
			if n < 9: txt(q[0] + Vector2(12, -8), "%.1f초" % i[3], col, 12)
	if ins or nav.mode != "" or dock.visible: return                                            # inside, only what is projected on the glass
	# target view
	var idle: bool = st.has("nav") and st.trk.is_empty(); var zp := tex.position; if idle: _own(st, m); return
	panel(Rect2(zp - Vector2(0, 30), Vector2(w, 30))); txt(zp + Vector2(12, -10), String(t.get("n", "접촉 %d" % t.i)) if t.size() else "표적 확대", TX if t.size() else DIM)
	if t.size(): var l := "락온 " + String(LVL[t.l]); txt(zp + Vector2(w - 12 - font.get_string_size(l, 0, -1, 14).x, -10), l, OR if t.l >= 3 else CY)
	if not tex.visible: draw_rect(Rect2(zp, tex.size), Color(.01, .016, .022, .72)); mid(zp + tex.size / 2, "T로 표적을 지정하세요" if t.is_empty() else "방향만 확인됨. 레이더(R)로 거리를 재세요" if t.l == 1 else "영상 확보 중", DIM)
	draw_rect(Rect2(zp, tex.size), LN, false, 1); panel(Rect2(zp + Vector2(0, w), Vector2(w, 50)))
	if t.get("l", 0) >= 4 and int(main.net.design_of(int(t.i)).get("k", 2)) < 2: draw_rect(Rect2(zp + Vector2(0, w - 24), Vector2(w, 24)), Color(.01, .016, .022, .7)); txt(zp + Vector2(12, w - 7), RefitUI.title(main.net.design_of(int(t.i)).opt), CY, 13 if main.net.design_of(int(t.i)).opt.size() < 8 else 10)          # a component lock reads the refit
	if t.has("pos"): txt(zp + Vector2(12, w + 20), "거리 %s   위치 오차 %d m%s" % [km(t.pos.length()), t.s, "   함포 사거리 밖" if t.pos.length() > main.net.design.get("reach", 1e9) else ""]); txt(zp + Vector2(12, w + 40), "사격 해법 %d%%   부위 락온 %d%%" % [t.sol * 100, t.pq * 100], DIM.lightened(.3))
	else: txt(zp + Vector2(12, w + 20), "거리 미상" if t.size() else "표적 없음", DIM)
	_own(st, m)

func _own(st: Dictionary, m: Dictionary) -> void:
	var s := size; scope(st, m); dangers(st, m)
	var y := 274.
	for l in main.logs: var age: float = Net.now() - l[2]; if age < 9: txt(Vector2(18, y), l[0], Color(l[1], minf(1, 9 - age))); y += 20
	var big := ""; var bc := RD
	if m.alive and m.get("fuse", 0) > 0: big = "보조 원자로 폭발 %.1f초 전: E로 떼어 내세요" % m.fuse
	elif not m.alive: big = "함선 상실. 아무 조작 키나 누르면 %s" % ("마지막 항구에서 다시 시작합니다" if st.has("nav") else "다시 출격합니다") if m.dead > 5 else "함선 상실"
	elif m.get("wt", 0) > 0: big = "워프 충전 %.1f   %s" % [m.wt, "→ %s 곁" % main.net.names.get(int(m.wto), "표적") if m.wto >= 0 else "→ 시선 방향"]; bc = Color(.65, .72, 1)
	elif m.hot: big = "과열 %d%%: 무기 정지" % (m.heat * 100)
	elif m.debt > .85: big = "관성 부채 %d%%: 회전을 멈추고 2번으로 끄세요" % (m.debt * 100)
	elif m.spool > 0: big = "주포 충전 %.1f" % m.spool; bc = Color(.6, .82, 1)
	elif m.dark > 0: big = "정전 %.1f" % m.dark
	if big: mid(Vector2(s.x / 2 - 60, maxf(s.y * .2, 66. + (66. if st.has("nav") else 0.) + 66 * mini(3, m.dgr.size()))), big, bc, 24)

func _band(p: Vector2, D: float, cl: float) -> void:
	## is the target where the main weapon works best, and if not, when will it be
	var B: Array = main.net.design.get("band", [0, 0]); if B[1] <= 0: return
	if D >= B[0] and D <= B[1]: draw_arc(p, 25, 0, TAU, 40, Color(GR, .9), 2, true); txt(p + Vector2(25, 30), "알맞은 거리", GR, 13); return
	var left: float = D - B[1] if D > B[1] else B[0] - D; var v := cl if D > B[1] else -cl
	txt(p + Vector2(25, 30), "알맞은 거리까지 %s" % (km(left) + ("   %d초" % ceili(left / v) if v > 20 and left / v < 600 else "   멀어지는 중" if v < -20 else "")), OR, 13)

func dangers(st: Dictionary, m: Dictionary) -> void:
	## what is about to hit us, how long is left, and what can be done about it
	var tech := big; var cx := size.x / 2 - 60; var y := 34. + (66. if st.has("nav") else 0.); var L: Array = m.dgr.duplicate(); L.sort_custom(func(a, b): return a.t < b.t)
	for g in st.ms:
		if int(g[10]) != 2 or g[11] < 1: continue
		var q := at(Net.g([g[1], g[2], g[3]]) - main.cam.position); if not q[1] or not Rect2(Vector2.ZERO, size).grow(40).has_point(q[0]): continue
		draw_colored_polygon(PackedVector2Array([q[0] + Vector2(0, -7), q[0] + Vector2(6, 0), q[0] + Vector2(0, 7), q[0] + Vector2(-6, 0)]), Color(RD, .9)); txt(q[0] + Vector2(11, 5), "어뢰 " + km(Net.g([g[1], g[2], g[3]]).length()), RD, 12)
	for d in L.slice(0, 3):
		var who: String = main.net.names.get(int(d.i), "미상 적"); var head := "%s 주포 충전" % who if d.k == 0 else "주포탄 접근" if d.k == 1 else "어뢰 %d발 접근" % d.n; var tip := ""
		if d.k == 0 and d.m >= 0: head += "   목표: " + main.part_name(main.net.design.mods[int(d.m)])
		if d.k < 2:
			if not tech or not main.net.has("field"): tip = "왜곡장이 저절로 켜집니다. X 최대 추력으로 함께 비키세요" if main.net.has("field") and m.col <= 0 else "4 허상으로 조준을 흐리고 X 최대 추력으로 비키세요" if main.net.has("phantom") and m.pcd <= 0 else "X 최대 추력으로 비키거나, Q로 지정해 먼저 쏘세요"
			elif m.fld > .85: tip = "왜곡장 준비됨: 한 발을 막고 무너집니다"
			elif m.field: tip = "왜곡장 올리는 중 %d%%" % (m.fld * 100)
			elif m.col > 0: tip = "왜곡장 재가동 %d초   4 허상 함대로 조준을 끊으세요" % ceili(m.col)
			elif d.t < 6.5: tip = "지금 1 왜곡장!"
			else: tip = "Q 지정 후 먼저 쏘기   4 허상으로 조준 끊기   1 왜곡장으로 막기"
		else: tip = "   ".join((["5 예측핵으로 요격 거리 늘리기"] if main.net.has("oracle") else []) + (["4 허상으로 유인"] if main.net.has("phantom") else []) + (["7 전파 방해로 눈 가리기"] if main.net.has("jam") else []) + (["왜곡장이 저절로 흩뜨립니다"] if main.net.has("field") else [])) if tech and (main.net.has("oracle") or main.net.has("phantom") or main.net.has("jam") or main.net.has("field")) else "M 요격은 자동입니다. 어뢰 반대쪽으로 X 최대 추력"
		var hot := .75 + .25 * sin(Net.now() * (16 if d.t < 4 else 7)); var r := Rect2(cx - 250, y, 500, 58); draw_rect(r, Color(.13, .02, .02, .82)); draw_rect(r, Color(RD, hot), false, 1.5)
		txt(r.position + Vector2(14, 23), head, Color(1, .72, .66), 16); var tt := "%.1f초" % d.t; txt(r.position + Vector2(486 - font.get_string_size(tt, 0, -1, 20).x, 25), tt, Color(1, hot, hot * .9), 20)
		txt(r.position + Vector2(14, 44), tip, TX, 13); draw_rect(Rect2(r.position + Vector2(0, 54), Vector2(500 * clampf(d.t / 14., 0, 1), 4)), Color(RD, .9)); y += 66
		var dir := Net.g(d.b); var q := at(dir * 1e5); var p: Vector2 = q[0]
		if not q[1] or not Rect2(Vector2(40, 40), size - Vector2(80, 80)).has_point(p):
			var l: Vector3 = main.cam.basis.inverse() * dir; var a := Vector2(l.x, -l.y).normalized(); p = size / 2 + a * minf(size.x, size.y) * .3; var n := a.orthogonal() * 13; draw_colored_polygon(PackedVector2Array([p + a * 24, p - a * 6 + n, p - a * 6 - n]), Color(RD, hot))
		elif d.k == 0: draw_arc(p, 26 + 3 * d.t, 0, TAU, 40, Color(RD, hot), 2, true)

func ahead() -> int:
	## the living contact nearest to where the view points, wherever the cursor is; -1 if none is even roughly that way
	var best := -1; var bd := deg_to_rad(45); var f: Vector3 = -main.cam.basis.z
	for k in main.st.trk:
		if k.get("alive", 1) == 0 or k.has("fr"): continue
		var d: float = f.angle_to(k.pos - main.cam.position if k.has("pos") else k.dir); if d < bd: bd = d; best = int(k.i)
	return best

func scope(st: Dictionary, m: Dictionary) -> void:
	var o := Vector2(130, 128); var R := 108.; draw_circle(o, R + 9, BG); var r := func(d): return R * minf(1, log(1 + d / 1000) / log(301.))
	for d in [10, 50, 300]: draw_arc(o, r.call(d * 1000), 0, TAU, 64, LN, 1, true); txt(o + Vector2(3, 13 - r.call(d * 1000)), str(d), DIM, 11)
	var B: Array = main.net.design.get("band", [0, 0])
	if B[1] > 0: var r0: float = r.call(B[0]); var r1: float = r.call(B[1]); draw_arc(o, (r0 + r1) / 2, 0, TAU, 72, Color(GR, .10), r1 - r0); draw_arc(o, r1, 0, TAU, 72, Color(GR, .75), 1.5, true); if r0 > 4: draw_arc(o, r0, 0, TAU, 48, Color(GR, .6), 1.2, true)
	if m.radar and m.dark <= 0: var a := fposmod(Net.now() * 1.1, TAU); for i in 14: draw_line(o, o + Vector2.from_angle(a - i * .025) * R, Color(.3, .62, .72, .4 * (1 - i / 14.)), 1.5, true)
	var cy := cos(main.yaw); var sy := sin(main.yaw); var to := func(d: Vector3): var v := Net.s(d); return Vector2(v.x * sy - v.y * cy, -(v.x * cy + v.y * sy))
	draw_line(o, o + to.call(m.rot * Vector3.RIGHT) * 22, TX, 2, true)
	for t in st.trk:
		var c := GR if t.has("fr") else OR if t.i == m.tgt else CY
		if not t.has("pos"): var q: Vector2 = to.call(t.dir).normalized(); draw_dashed_line(o + q * 24, o + q * R, c, 1.3, 5)
		else: var l: float = t.pos.length(); var k: float = r.call(l) / l; var q: Vector2 = o + to.call(t.pos) * k; var h := Vector2(0, -t.pos.y * k); draw_line(q, q + h, Color(c, .6), 1); draw_rect(Rect2(q + h - Vector2(3, 3), Vector2(6, 6)), c)
