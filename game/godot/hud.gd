class_name Hud extends HudBase
const LVL := ["", "1 탐지", "2 추적", "3 사격 해법", "4 부위 락온"]
## id, short word, key, what it does; one line a group
const BTN := [[["target", "다음 표적", "T", "표적을 차례로 바꿉니다"], ["threat", "위협 지정", "Q", "지금 우리를 노리는 적을 표적으로 잡습니다"], ["look", "표적 보기", "C", "표적 쪽으로 시선을 돌립니다"], ["radar", "레이더", "R", "거리를 잽니다. 내 방향이 드러납니다"]],
	[["spinal", "주포", "Space", "정렬되면 쏩니다"], ["missile", "미사일", "M", "락온한 적들에게 나눠 쏩니다"], ["torp", "어뢰", "N", "느리지만 아주 강합니다"], ["free", "포탑 사격", "G", "포탑이 알아서 쏩니다"]],
	[["gun", "기수 추적", "B", "뱃머리가 표적을 따라갑니다"], ["aim", "시선으로", "F", "보는 방향으로 뱃머리를 돌립니다"], ["match", "속도 맞춤", "V", "표적과 속도를 맞춥니다"], ["full", "최대 추력", "X", ""], ["cut", "추력 끄기", "Z", ""]],
	[["field", "왜곡장", "1", "주포탄을 휘게 합니다"], ["inertia", "관성 저장", "2", "빨리 돕니다. 빚진 만큼 열이 됩니다"], ["nano", "나노 재건", "3", "부서진 곳을 다시 짓습니다"], ["phantom", "허상", "4", "적의 조준을 흐립니다"], ["oracle", "예측핵", "5", "적의 움직임을 미리 봅니다"], ["warp", "워프", "6", "표적을 보고 누르면 표적 곁으로, 아니면 보는 방향으로 갑니다"], ["jam", "전파 방해", "7", "적의 락온을 늦춥니다"]],
	[["xo", "부함장", "P", "방어와 사격을 부함장에게 맡깁니다"], ["inside", "함선 안", "Tab", "함교로 들어갑니다"], ["eject", "원자로 분리", "E", "폭주한 보조 원자로를 떼어 냅니다"]]]
const TOG := ["radar", "free", "gun", "match", "field", "inertia", "nano", "oracle", "jam", "xo"]
var dock := RefitUI.new(); var fit := Label.new(); var fitb := Button.new()
var nav := NavUI.new(); var trip := Button.new(); var tripn := Button.new(); var docked := false; var big := false; var pcls := -1; var pick := [1, 0]
var side := HudSide.new(); var side_at := -1.; var menu: Control; var bar := HFlowContainer.new(); var parts := HFlowContainer.new(); var tex := TextureRect.new(); var btn := {}; var pbtn := {}; var tui: TouchUI; var sheet := PanelContainer.new(); var helpp := PanelContainer.new(); var cx := 0.; var cw := 520.; var sco := Vector2(130, 128); var sR := 108.; var note := ""; var sig := ""; var fps := 60.

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; font = face()
	var th := Theme.new(); th.default_font = font; th.default_font_size = 14
	for s in [["normal", Color(.05, .085, .11, .88), LN], ["hover", Color(.08, .14, .18, .95), CY], ["pressed", Color(.09, .24, .31, .95), CY], ["hover_pressed", Color(.11, .28, .36, .95), CY], ["disabled", Color(.04, .05, .06, .7), Color(.12, .15, .17)], ["focus", Color(0, 0, 0, 0), Color(0, 0, 0, 0)]]:
		var b := StyleBoxFlat.new(); b.bg_color = s[1]; b.border_color = s[2]; b.set_border_width_all(1); b.content_margin_left = 11; b.content_margin_right = 11; b.content_margin_top = 6; b.content_margin_bottom = 6; th.set_stylebox(s[0], "Button", b)
		if s[0] in ["normal", "focus"]: th.set_stylebox(s[0], "LineEdit", b)
	th.set_color("font_color", "Button", TX); th.set_color("font_disabled_color", "Button", Color(.35, .4, .43)); theme = th
	tex.texture = main.zoom.get_texture(); tex.mouse_filter = MOUSE_FILTER_IGNORE; tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; tex.show_behind_parent = true; side.main = main; side.font = font; side.hud = self; side.show_behind_parent = true; side.mouse_filter = MOUSE_FILTER_IGNORE; add_child(side); add_child(tex); add_child(bar); add_child(parts); bar.alignment = FlowContainer.ALIGNMENT_CENTER; bar.mouse_filter = MOUSE_FILTER_IGNORE; parts.mouse_filter = MOUSE_FILTER_IGNORE
	bar.add_theme_constant_override("h_separation", 16); bar.add_theme_constant_override("v_separation", 6)
	for g in BTN:
		var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 3); h.mouse_filter = MOUSE_FILTER_IGNORE; bar.add_child(h)
		for b in g: var k := Slot.new(b[0], b[1], b[2], b[3], font); k.toggle_mode = b[0] in TOG; k.pressed.connect(main.act.bind(b[0])); h.add_child(k); btn[b[0]] = k
	if Gfx.touch: th.default_font_size = 16; for q in ["normal", "hover", "pressed", "hover_pressed", "disabled"]: var y: StyleBoxFlat = th.get_stylebox(q, "Button"); y.content_margin_top = 10; y.content_margin_bottom = 10; y.content_margin_left = 14; y.content_margin_right = 14
	if Gfx.touch: th.set_stylebox("hover", "Button", th.get_stylebox("normal", "Button")); th.set_stylebox("hover_pressed", "Button", th.get_stylebox("pressed", "Button"))          # a finger leaves no pointer behind
	nav.main = main; nav.hud = self; add_child(nav); _menu(); dock.main = main; add_child(dock); dock.back.connect(func(): dock.visible = false; if not main.started: menu.visible = true; note = ""; _fit())
	dock.launch.connect(func(): dock.visible = false; if main.started: main.net.send("refit " + " ".join(dock.now().map(func(x): return str(int(x))))) else: _go.call()); berthb.text = "개조하기"; berthb.focus_mode = FOCUS_NONE; berthb.add_theme_font_size_override("font_size", 17); berthb.pressed.connect(func(): berth(false); dock.open(int(main.net.design.get("k", 0)))); add_child(berthb); berthb.visible = false; _fit(); _sheet(); show_game(false)
	if Gfx.touch: var tl := CanvasLayer.new(); tl.layer = 3; main.add_child(tl); tui = TouchUI.new(); tui.main = main; tui.hud = self; tui.font = font; tl.add_child(tui)
const SERVER := "gampa.xyz/warship"
var berthb := Button.new(); var credit := Label.new()
func _plate() -> StyleBoxFlat: var b := StyleBoxFlat.new(); b.bg_color = Color(.02, .032, .045, .94); b.border_color = LN; b.set_border_width_all(1); b.set_content_margin_all(16); return b
const CREDITS := "별 28,901개와 항성계 876개의 위치, 밝기, 색\nHYG v4.4, David Nash (astronexus)   CC BY-SA 4.0\n거리와 이름을 정리하고 한글 이름을 붙여 고쳤습니다. 이 게임의 별 자료도 같은 조건으로 씁니다\n\n실제로 발견된 외계 행성 226개\nNASA Exoplanet Archive, Planetary Systems Composite Parameters, 2026-12-23\n측정되지 않은 값은 추정했고, 가상의 행성은 별 지도에 따로 표시했습니다\n\n태양계 천체의 2026년 12월 23일 위치\nNASA/JPL 자료\n\n행성과 은하수 그림\nSolar System Scope   CC BY 4.0   크기와 밝기를 고쳤습니다\n지구 땅과 바다: NASA Blue Marble Next Generation\n지구의 밤: NASA Black Marble 자료를 쓴 Solar System Scope 그림\n달의 높낮이: NASA SVS CGI Moon Kit (LOLA)\n\n태블릿 화면의 글꼴\nNoto Sans KR, Google   SIL OFL 1.1\n\n먼 천체 191곳: 성운·성단·은하 OpenNGC, Mattia Verga   CC BY-SA 4.0\n블랙홀 BlackCAT, Corral-Santana 외 2016     펄서 ATNF Pulsar Catalogue v2.9.0 (CSIRO), Manchester 외 2005\n퀘이사 Milliquas v8, Flesch 2023. 모르는 질량과 원반, 하늘의 모습은 계산과 상상으로 채웠습니다"
func berth(v: bool) -> void: berthb.visible = v         ## made fast at a harbour: the yard is open

func show_game(v: bool) -> void: tex.visible = false; bar.visible = v and not Gfx.touch; parts.visible = v and not Gfx.touch
var ins := false
func set_inside(v: bool) -> void: ins = v; bar.visible = not v and not Gfx.touch; parts.visible = false
func enter() -> void:
	menu.visible = false; note = ""; show_game(true)
	for k in ["field", "inertia", "nano", "phantom", "oracle", "warp", "jam"]: btn[k].visible = main.net.has(k)
	btn.torp.visible = main.net.has("torp") and main.net.has("spinal"); btn.missile.visible = main.net.has("mis"); big = int(main.net.design.get("k", 0)) == 1
	btn.spinal.visible = main.net.has("spinal") or main.net.has("torp"); btn.torp.visible = btn.torp.visible and main.net.has("spinal"); btn.eject.visible = false
	for h in bar.get_children(): h.visible = h.get_children().any(func(k): return k.visible)
func message(t: String) -> void: note = t; if not main.started: menu.visible = not dock.visible
func _fit() -> void: fit.text = RefitUI.title(dock.opt if pick[0] == 1 else dock.bopt); fit.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
var _go := Callable(); var foes: Array = []

func _cap(v: Control, t: String) -> void: var l := Label.new(); l.text = t; l.add_theme_font_size_override("font_size", 13); l.add_theme_color_override("font_color", DIM.lightened(.25)); v.add_child(l)
func _big(b: Button, t: String, sz := 18) -> Button: b.text = t; b.size_flags_horizontal = SIZE_EXPAND_FILL; b.add_theme_font_size_override("font_size", sz); var y: StyleBoxFlat = theme.get_stylebox("pressed", "Button").duplicate(); y.border_color = Color(CY, .55); b.add_theme_stylebox_override("normal", y); return b
func _menu() -> void:
	menu = Control.new(); menu.mouse_filter = MOUSE_FILTER_IGNORE; add_child(menu); menu.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var v := VBoxContainer.new(); v.alignment = BoxContainer.ALIGNMENT_CENTER; v.add_theme_constant_override("separation", 8); menu.add_child(v); var v2 := v; col = v
	if Gfx.touch: v2 = VBoxContainer.new(); v2.alignment = BoxContainer.ALIGNMENT_CENTER; v2.add_theme_constant_override("separation", 6); menu.add_child(v2); col2 = v2
	var t := Label.new(); t.text = "함선 전투"; t.add_theme_font_size_override("font_size", 34 if Gfx.touch else 44); v.add_child(t)
	var nm := LineEdit.new(); nm.text = "함장"; nm.max_length = 8; nm.placeholder_text = "함장 이름"
	var who := func() -> String: return nm.text.strip_edges() if nm.text.strip_edges() else "함장"
	var go := func(host: String, spawn: bool, bots: int): note = "접속 중"; main.play(host, who.call(), spawn, bots, 8080, 0 if pick[0] == 1 else 1, ["strike", "strike", "strike", "spine", "spine", "titan"][pick[1]], dock.opt if pick[0] == 1 else dock.bopt)
	var tr := func(how: String, host := "127.0.0.1", spawn := true): note = "접속 중"; main.play(host, who.call(), spawn, 0, 8080, 0 if pick[0] == 1 else 1, "spine", dock.opt if pick[0] == 1 else dock.bopt, how)
	_go = func(): go.call("127.0.0.1", true, [4, 6, 24, 6, 1, 1][pick[1]])
	Space.load_all(); var kept: Dictionary = {} if Gfx.touch else main.net.saved()
	if not Gfx.touch:                                 # a computer runs its own server; a tablet always meets the others on ours
		_cap(v, "혼자 여행"); var th := HBoxContainer.new(); v.add_child(th); th.add_child(_big(trip, "여행 이어하기" if kept.size() else "여행 시작", 20)); trip.pressed.connect(func(): tr.call("on" if kept.size() else "new"))
		if kept.size():
			var kl := Label.new(); kl.text = "%s   %s   가 본 별 %d곳" % [Space.systems[clampi(kept.sys, 0, Space.systems.size() - 1)].name, "8 km 최종 함선" if kept.cls == 1 else "300 m 순양함", kept.been]; kl.add_theme_font_size_override("font_size", 13); kl.add_theme_color_override("font_color", CY); v.add_child(kl)
			tripn.text = "새로 시작"; th.add_child(tripn); tripn.pressed.connect(func(): if tripn.text == "새로 시작": tripn.text = "정말 처음부터?" else: tr.call("new"))
	_cap(v, "멀티플레이"); var h: BoxContainer = VBoxContainer.new() if Gfx.touch else HBoxContainer.new(); v.add_child(h); var cf := ConfigFile.new(); cf.load("user://captain.cfg"); var home := str(cf.get_value("server", "host", SERVER)); Net.yard = OS.get_environment("SHIP_YARD") if OS.get_environment("SHIP_YARD") else home          # everybody meets on this server
	for x in [["함께 여행", func(): tr.call("on", home, false)], ["함께 전투", func(): go.call(home, false, 1)]]: var b := _big(Button.new(), x[0]); h.add_child(b); b.pressed.connect(x[1])
	_cap(v if Gfx.touch else v2, "함장 이름"); (v if Gfx.touch else v2).add_child(nm)
	_choice(v2, "내 함선", ["8 km 최종 함선", "300 m 순양함"], 0); fit.add_theme_font_size_override("font_size", 13); fit.add_theme_color_override("font_color", CY); v2.add_child(fit); fitb.text = "개조"; fitb.pressed.connect(func(): menu.visible = false; help(false); note = ""; dock.open(1 - pick[0])); v2.add_child(fitb)
	if not Gfx.touch: _choice(v, "혼자 전투", ["공격대 4척", "공격대 6척", "대함대 24척", "순양함 6척", "순양함 1척", "8 km 함선 1척"], 1); var a := _big(Button.new(), "바로 전투"); v.add_child(a); a.pressed.connect(func(): _go.call())
	_quality(v2); var low := HBoxContainer.new(); v2.add_child(low)
	for x in [["조작법", func(): help(not helpp.visible)], ["자료 출처", func(): var cv := not credit.visible; help(false); credit.visible = cv; credit.reset_size(); credit.position = ((menu.size - credit.size) / 2 if Gfx.touch else menu.size - credit.size - Vector2(24, 24)).max(Vector2.ZERO)]]: var b := Button.new(); b.text = x[0]; b.size_flags_horizontal = SIZE_EXPAND_FILL; low.add_child(b); b.pressed.connect(x[1])
	credit.text = CREDITS; credit.add_theme_font_size_override("font_size", 13); credit.add_theme_stylebox_override("normal", _plate()); credit.visible = false; menu.add_child(credit); credit.mouse_filter = MOUSE_FILTER_STOP; credit.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed: credit.visible = false)
	helpp.add_theme_stylebox_override("panel", _plate()); helpp.visible = false; add_child(helpp); var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 22); g.add_theme_constant_override("v_separation", 5); helpp.add_child(g); helpp.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed: help(false))
	for q in (HELP_T if Gfx.touch else HELP): for i in 2: var l := Label.new(); l.text = q[i]; l.mouse_filter = MOUSE_FILTER_IGNORE; l.add_theme_font_size_override("font_size", 14); l.add_theme_color_override("font_color", CY if i == 0 else TX); g.add_child(l)
var col: VBoxContainer; var col2: VBoxContainer; var qg: Array = []
const HELP := [["끌기, 휠", "둘러보기, 거리 바꾸기"], ["휠클릭, T", "보는 쪽의 적을 표적으로, 다음 표적"], ["R → T → G", "레이더, 표적, 포탑 사격"], ["Q", "우리를 노리는 적을 바로 표적으로"], ["Space", "주포. 뱃머리가 표적에 맞으면 쏘세요"], ["M, N", "미사일, 어뢰"], ["W A S D", "직접 조타. B를 누르면 다시 표적을 따라갑니다"], ["F, V", "보는 방향으로 회전, 표적과 속도 맞춤"], ["Shift, Ctrl", "추력 올리기, 내리기. X 최대, Z 끄기"], ["1 ~ 7", "특수 장비. 6 워프는 보는 방향이나 표적 곁으로"], ["P, Tab", "부함장에게 맡기기, 함선 안으로"], ["E", "폭주한 보조 원자로 떼어 내기"], ["L, K", "항성계 지도, 별 지도"], ["K → 1~5단계", "공간 접기. 세게 접을수록 빠르지만 정전, 열, 손상이 커집니다"], ["J, H", "출발, 멈춤, 더 세게 접기. 정박과 작업정"], ["F11, Esc", "전체 화면, 메뉴"]]
const HELP_T := [["빈 곳 끌기", "둘러보기"], ["두 손가락 벌리기", "거리 바꾸기"], ["적을 누르기", "표적으로 지정"], ["왼쪽 조종간", "배 돌리기, 함선 안에서는 걷기"], ["조종간 옆 막대", "추력"], ["기수 추적", "뱃머리가 다시 표적을 따라갑니다"], ["주포", "정렬되면 밝아집니다. 그때 누르세요"], ["표적 화면", "누르면 표적 쪽을 봅니다"], ["아래 가운데", "특수 장비"], ["지도", "갈 곳 고르기. 별 지도에서는 공간을 접는 강도도 고릅니다"]]
func help(v: bool) -> void: helpp.visible = v; credit.visible = false; helpp.move_to_front(); helpp.reset_size(); helpp.position = ((size - helpp.size) / 2 if Gfx.touch or main.started else size - helpp.size - Vector2(24, 24)).max(Vector2.ZERO); if Gfx.touch and col: col.modulate.a = .12 if v else 1.; col2.modulate.a = col.modulate.a
static func face() -> Font:                          ## a tablet may lack our letters, so it brings its own
	if Gfx.touch and ResourceLoader.exists("res://fonts/NotoSansKR.ttf"): var v := FontVariation.new(); v.base_font = load("res://fonts/NotoSansKR.ttf"); v.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 400}; v.spacing_top = -1; v.spacing_bottom = -1; return v
	var f := SystemFont.new(); f.font_names = PackedStringArray(["Malgun Gothic", "Noto Sans CJK KR", "sans-serif"]); return f
func _quality(v: Control) -> void:                   ## the same three choices on the start screen and in the menu of the game
	_cap(v, "화질"); var h := HBoxContainer.new(); v.add_child(h); var g := ButtonGroup.new()
	for c in Gfx.choices(): var b := Button.new(); b.text = c[1]; b.toggle_mode = true; b.button_group = g; b.size_flags_horizontal = SIZE_EXPAND_FILL; b.set_meta("q", c[0]); b.button_pressed = c[0] == Gfx.level; h.add_child(b); qg.append(b); b.pressed.connect(func(): Gfx.keep(c[0]); Gfx.apply(main); for x in qg: x.set_pressed_no_signal(x.get_meta("q") == c[0]))
func _sheet() -> void:                               ## the menu while the game goes on
	sheet.add_theme_stylebox_override("panel", _plate()); sheet.visible = false; add_child(sheet); var v := VBoxContainer.new(); v.custom_minimum_size.x = 300; v.add_theme_constant_override("separation", 8); sheet.add_child(v)
	var a := _big(Button.new(), "계속하기"); v.add_child(a); a.pressed.connect(func(): pause(false)); _quality(v)
	if Gfx.touch: var sp := CheckButton.new(); sp.text = "속도 표시"; sp.button_pressed = Gfx.show_speed; v.add_child(sp); sp.toggled.connect(Gfx.speedo)
	for x in [["조작법", func(): pause(false); help(true)], ["출격 준비 화면으로" if Gfx.touch else "출격 준비 화면으로   Esc", func(): main.quit_battle()]]: var b := Button.new(); b.text = x[0]; v.add_child(b); b.pressed.connect(x[1])
func pause(v: bool) -> void:
	sheet.visible = v; helpp.visible = false; if main.inside.on: main.grab(not v)
	if get_parent() is CanvasLayer and nav.mode == "": get_parent().layer = 4 if v else 1
	sheet.move_to_front(); sheet.reset_size(); sheet.position = (size - sheet.size) / 2

func _choice(v: Control, name_: String, L: Array, k: int) -> void:
	var l := Label.new(); l.text = name_; l.add_theme_color_override("font_color", Color(.62, .72, .78)); v.add_child(l); var h := HFlowContainer.new(); v.add_child(h); var g := ButtonGroup.new(); pick[k] = 0
	for i in L.size():
		var b := Button.new(); b.text = L[i]; b.toggle_mode = true; b.button_group = g; b.button_pressed = i == 0; h.add_child(b); if k == 1: foes.append(b)
		b.pressed.connect(_picked.bind(k, i))

func _place_menu(s: Vector2) -> void:
	if not col2: col.position = Vector2(84, 0); col.size = Vector2(maxf(380, col.get_combined_minimum_size().x), s.y); return
	var m := tui.edge; var h: float = s.y - m[1] - m[3]; var w1 := minf(330, s.x * .32); col.position = Vector2(m[0] + 28, m[1]); col.size = Vector2(w1, h); var w2 := minf(420, s.x * .42); col2.position = Vector2(s.x - m[2] - w2 - 28, m[1]); col2.size = Vector2(w2, h)
func _picked(k: int, i: int) -> void:
	pick[k] = i
	if k == 0:
		_fit()
		var f: int = 4 if i == 1 else 0; pick[1] = f; for b in foes.size(): foes[b].set_pressed_no_signal(b == f)          # a fair opponent for this size
		_ship_view()

func _ship_view() -> void:
	if pick[0] == 0 and dock.bopt.is_empty() and main.title[1].D.get("opt", []).is_empty(): main.show_title(1); return
	var d := Net.refit_design(dock.opt) if pick[0] == 1 else Net.refit_design(dock.bopt) if dock.bopt.size() else Net.prototype()
	if d.size(): main.show_refit(d); return
	main.show_title(1 - pick[0])
	if Net.alone(): var p: int = pick[0]; main.net.look(dock.opt if p == 1 else dock.bopt, func(m): if m.size() and pick[0] == p and not main.started: main.show_refit(m))

func _process(dt: float) -> void:
	fps = lerpf(fps, 1. / maxf(dt, .0001), .05); queue_redraw(); var s := size; var w := minf(s.x * .26, 400)
	if col and menu.visible: _place_menu(s)
	if tui: w = tui.lay(s)
	else: tex.position = Vector2(s.x - w - 14, 44); cx = s.x / 2; cw = minf(520, 2 * (s.x / 2 - w - 34))
	tex.size = Vector2(w, w); var bw := s.x - (700 if s.x > 1500 else 364); bar.size = Vector2(bw, 0); bar.position = Vector2(350, s.y - bar.get_combined_minimum_size().y - 12); parts.size = Vector2(w, 0); parts.position = Vector2(s.x - w - 14, w + 106)
	if tui: parts.position = tui.parts_at(w)
	berthb.position = Vector2(cx - berthb.size.x / 2, 84); if berthb.visible and (main.st.is_empty() or main.st.get("nav", {}).get("hb", -1) < 0 or main.st.nav.md != 0 or ins or nav.mode != ""): berthb.visible = false
	side.visible = main.st.size() > 0 and not ins and not dock.visible and nav.mode == "" and not Gfx.touch; bar.visible = side.visible; side.size = s
	if main.st.is_empty(): return
	if main.net.last().at != side_at or absf(main.want - side.want) > .001: side_at = main.net.last().at; side.want = main.want; side.queue_redraw()
	var m: Dictionary = main.net.last().me; var t: Dictionary = main.target(); tex.visible = t.has("rot") and not ins; var zw := int(w * minf(1.3 if Gfx.light() else 2., get_window().content_scale_factor)); if zw != main.zoom.size.x and w > 64: main.zoom.size = Vector2i(zw, zw)
	for k in TOG: btn[k].set_pressed_no_signal(bool(m.get(k, 0)))
	var none := Color(0, 0, 0, 0); var ready := Color(OR, .95); var pulse := Color(RD, .45 + .55 * absf(sin(Net.now() * 4.5))); var gun_ := false; var torp_ := false
	for d in m.get("dgr", []): gun_ = gun_ or d.k < 2; torp_ = torp_ or d.k == 2
	var D: Dictionary = main.net.design; var only: bool = main.net.has("torp") and not main.net.has("spinal"); var tw: float = 1. - m.trl / maxf(1, D.get("trm", 35.)); var tok: bool = m.trl <= 0 and m.trn > 0 and t.get("l", 0) >= 2; var aligned: bool = m.gerr >= 0 and t.has("pos") and m.gerr * t.pos.length() < 20
	btn.eject.visible = m.get("fuse", 0) > 0; btn.eject.show_("원자로 분리", 1, pulse)
	btn.torp.show_("어뢰" if m.trl <= 0 else "%d초" % ceili(m.trl), tw, ready if tok else none)
	if only: btn.spinal.show_("어뢰" if m.trl <= 0 else "%d초" % ceili(m.trl), tw, ready if tok else none)
	else: btn.spinal.show_("충전 중" if m.spool > 0 else "정전" if m.dark > 0 else "주포", minf(1, m.e / .8) if m.dark <= 0 else 0., Color(GR, .95) if aligned and m.e > .5 and m.dark <= 0 else none)
	btn.missile.show_("%d초" % ceili(m.mrl) if m.mrl > 0 else "미사일" if m.mis > 0 else "없음", 1. if m.mrl <= 0 and m.mis > 0 else .35)
	btn.threat.show_("위협 지정", 1, pulse if gun_ or torp_ else none); btn.field.show_("%d초" % ceili(m.col) if m.col > 0 else "왜곡장", 1. if m.col <= 0 else .3, pulse if gun_ and not m.field and m.col <= 0 else none)
	btn.phantom.show_("%d초" % ceili(m.pcd) if m.pcd > 0 else "허상", 1. - m.pcd / maxf(1, D.get("pcm", 180.)), pulse if (gun_ or torp_) and m.pcd <= 0 else none); btn.oracle.show_("예측핵", 1, pulse if torp_ and not m.oracle else none)
	var aim_t: bool = t.has("pos") and t.pos.normalized().dot(main.fwd()) > .985          # same cone as the server
	btn.warp.show_("%d초" % ceili(m.wcd) if m.get("wcd", 0) > 0 else "표적 워프" if aim_t else "워프 %dkm" % (D.get("warp", 0) / 4000.), .3 if m.get("wcd", 0) > 0 else minf(1, m.e / .6), Color(.6, .72, 1, .9) if m.get("wt", 0) > 0 else none)
	parts.visible = t.has("mods") and not ins and nav.mode == "" and not dock.visible and (not tui or tui.parts_on)
	if parts.visible:
		if pcls != int(t.c):
			pcls = int(t.c); for i in pbtn: pbtn[i].queue_free()
			pbtn.clear(); var TD: Array = main.net.designs[pcls].mods
			for i in TD.size():
				var d: Dictionary = TD[i]
				if not d.type in (["reactor", "engine", "magazine", "sensor", "core", "ring", "foundry", "oracle", "jammer"] if main.net.is_big(pcls) else ["reactor", "capacitor", "engine", "magazine", "sensor", "core", "turret", "launcher"]): continue
				var b := Button.new(); b.text = main.part_name(d); b.focus_mode = FOCUS_NONE; b.toggle_mode = true; b.add_theme_font_size_override("font_size", 14 if Gfx.touch else 12); parts.add_child(b); pbtn[i] = b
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
	if note: mid(Vector2(size.x / 2, 40 if Gfx.touch else size.y * .2), note, OR, 22)
	var st: Dictionary = main.st
	if st.is_empty():
		if menu.visible: for c in [col, col2]: if c: draw_rect(Rect2(c.position.x - 24, 0, c.size.x + 48, size.y), Color(.01, .016, .024, .74))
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
		if tui and not sel: txt(p + Vector2(22, 5), "%s%s  %s" % ["잔해 " if dead else "", k.get("n", "접촉 %d" % k.i), km(D)], Color(col, .85), 12); continue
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
	if tui: tui.target_view(t, m); _own(st, m); return
	panel(Rect2(zp - Vector2(0, 30), Vector2(w, 30))); fit_txt(zp + Vector2(12, -10), String(t.get("n", "접촉 %d" % t.i)) if t.size() else "표적 없음", w - 130 if t.size() else w, TX if t.size() else DIM)
	if t.is_empty(): txt(zp + Vector2(w - 12 - font.get_string_size("휠클릭이나 T로 지정", 0, -1, 13).x, -10), "휠클릭이나 T로 지정", CY, 13); _own(st, m); return
	var l := String(LVL[t.l]); txt(zp + Vector2(w - 12 - font.get_string_size(l, 0, -1, 14).x, -10), l, OR if t.l >= 3 else CY)
	if not tex.visible: draw_rect(Rect2(zp, tex.size), Color(.01, .016, .022, .72)); mid(zp + tex.size / 2, "방향만 확인됨. 레이더(R)로 거리를 재세요" if t.l == 1 else "영상 확보 중", DIM)
	draw_rect(Rect2(zp, tex.size), LN, false, 1); panel(Rect2(zp + Vector2(0, w), Vector2(w, 50)))
	if t.get("l", 0) >= 4 and int(main.net.design_of(int(t.i)).get("k", 2)) < 2: draw_rect(Rect2(zp + Vector2(0, w - 24), Vector2(w, 24)), Color(.01, .016, .022, .7)); fit_txt(zp + Vector2(12, w - 7), RefitUI.title(main.net.design_of(int(t.i)).opt), w - 20, CY, 13)          # a component lock reads the refit
	if t.has("pos"): fit_txt(zp + Vector2(12, w + 20), "거리 %s   오차 %d m%s" % [km(t.pos.length()), t.s, "   함포 사거리 밖" if t.pos.length() > main.net.design.get("reach", 1e9) else ""], w - 20); txt(zp + Vector2(12, w + 40), "사격 해법 %d%%   부위 락온 %d%%" % [t.sol * 100, t.pq * 100], DIM.lightened(.3))
	else: txt(zp + Vector2(12, w + 20), "거리 미상", DIM)
	_own(st, m)

func _own(st: Dictionary, m: Dictionary) -> void:
	var s := size; scope(st, m); dangers(st, m)
	var y := 274.
	if tui: tui.logs(); y = 1e4
	for l in main.logs: var age: float = Net.now() - l[2]; if age < 9: txt(Vector2(18, y), l[0], Color(l[1], minf(1, 9 - age))); y += 20
	var big := ""; var bc := RD
	if m.alive and m.get("fuse", 0) > 0: big = "보조 원자로 폭발 %.1f초 전: E로 떼어 내세요" % m.fuse
	elif not m.alive: big = "함선 상실. 아무 조작 키나 누르면 %s" % ("마지막 항구에서 다시 시작합니다" if st.has("nav") else "다시 출격합니다") if m.dead > 5 else "함선 상실"
	elif m.get("wt", 0) > 0: big = "워프 충전 %.1f   %s" % [m.wt, "→ %s 곁" % main.net.names.get(int(m.wto), "표적") if m.wto >= 0 else "→ 시선 방향"]; bc = Color(.65, .72, 1)
	elif m.hot: big = "과열 %d%%: 무기 정지" % (m.heat * 100)
	elif m.debt > .85: big = "관성 부채 %d%%: 회전을 멈추고 2번으로 끄세요" % (m.debt * 100)
	elif m.spool > 0: big = "주포 충전 %.1f" % m.spool; bc = Color(.6, .82, 1)
	elif m.dark > 0: big = "정전 %.1f" % m.dark
	if big: mid(Vector2(cx, maxf(s.y * .2, 66. + (66. if st.has("nav") else 0.) + 66 * mini(3, m.dgr.size()))), big, bc, 18 if Gfx.touch and s.y < 560 else 24)

func _band(p: Vector2, D: float, cl: float) -> void:
	## is the target where the main weapon works best, and if not, when will it be
	var B: Array = main.net.design.get("band", [0, 0]); if B[1] <= 0: return
	if D >= B[0] and D <= B[1]: draw_arc(p, 25, 0, TAU, 40, Color(GR, .9), 2, true); txt(p + Vector2(25, 30), "알맞은 거리", GR, 13); return
	var left: float = D - B[1] if D > B[1] else B[0] - D; var v := cl if D > B[1] else -cl
	txt(p + Vector2(25, 30), "알맞은 거리까지 %s" % (km(left) + ("   %d초" % ceili(left / v) if v > 20 and left / v < 600 else "   멀어지는 중" if v < -20 else "")), OR, 13)

func dangers(st: Dictionary, m: Dictionary) -> void:
	## what is about to hit us, how long is left, and what can be done about it
	var tech := big; var y := 26. + (66. if st.has("nav") else 0.); var L: Array = m.dgr.duplicate(); L.sort_custom(func(a, b): return a.t < b.t)
	for g in st.ms:
		if int(g[10]) != 2 or g[11] < 1: continue
		var q := at(Net.g([g[1], g[2], g[3]]) - main.cam.position); if not q[1] or not Rect2(Vector2.ZERO, size).grow(40).has_point(q[0]): continue
		draw_colored_polygon(PackedVector2Array([q[0] + Vector2(0, -7), q[0] + Vector2(6, 0), q[0] + Vector2(0, 7), q[0] + Vector2(-6, 0)]), Color(RD, .9)); txt(q[0] + Vector2(11, 5), "어뢰 " + km(Net.g([g[1], g[2], g[3]]).length()), RD, 12)
	for d in L.slice(0, 2 if tui else 3):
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
		var hot := .75 + .25 * sin(Net.now() * (16 if d.t < 4 else 7)); var r := Rect2(cx - cw / 2, y, cw, 58); draw_rect(r, Color(.13, .02, .02, .82)); draw_rect(r, Color(RD, hot), false, 1.5)
		fit_txt(r.position + Vector2(14, 23), head, cw - 90, Color(1, .72, .66), 16); var tt := "%.1f초" % d.t; txt(r.position + Vector2(cw - 14 - font.get_string_size(tt, 0, -1, 20).x, 25), tt, Color(1, hot, hot * .9), 20)
		fit_txt(r.position + Vector2(14, 44), tip, cw - 24, TX, 13); draw_rect(Rect2(r.position + Vector2(0, 54), Vector2(cw * clampf(d.t / 14., 0, 1), 4)), Color(RD, .9)); y += 66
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
	var o := sco; var R := sR; draw_circle(o, R + 9, BG); var r := func(d): return R * minf(1, log(1 + d / 1000) / log(301.))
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
