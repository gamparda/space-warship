class_name Hud extends HudBase
const LVL := ["", "1 탐지", "2 추적", "3 사격 해법", "4 부위 락온"]
## id, short word, key, what it does; one line a group
const BTN := [[["target", "다음 표적", "T", ""], ["threat", "위협 지정", "F1", "나를 조준한 적을 표적으로"], ["look", "표적 보기", "C", ""], ["radar", "레이더", "R", "거리 측정 · 내 방향 노출"]],
	[["gun", "기수 추적", "B", "뱃머리를 표적에 고정"], ["aim", "시선으로", "F", "보는 쪽으로 선회"], ["match", "속도 맞춤", "V", "상대 속도 0"], ["full", "최대 추력", "X", ""], ["brake", "역추진", "Z", "뱃머리를 돌리지 않고 제동"]],
	[["xo", "부함장", "P", "방어·사격 위임"], ["inside", "함선 안", "Tab", ""], ["chase", "탄 따라가기", "U", "발사한 탄을 카메라로 추적"], ["photo", "사진 모드", "O", ""], ["eject", "원자로 분리", "Bksp", "폭주한 보조 원자로 투기"]],
	[["spinal", "주포", "Enter", "정렬되면 발사"], ["missile", "미사일", "M", "락온한 표적에 분배"], ["torp", "어뢰", "N", "느림 · 고위력"], ["free", "포탑 사격", "G", "자동 사격"]],
	[["field", "왜곡장", "1", "주포탄 굴절"], ["inertia", "관성 저장", "2", "급선회 · 부채만큼 열 발생"], ["nano", "나노 재건", "3", "손상부 복구"], ["phantom", "허상", "4", "적 조준 교란"], ["oracle", "예측핵", "5", "적 기동 예측"], ["warp", "워프", "6", "표적을 보면 그 옆으로, 아니면 보는 방향으로"], ["jam", "전파 방해", "7", "적 락온 지연"], ["dash", "돌진", "8", "6초간 추력 2.5배 · 발열"], ["wing", "함재기", "9", "공격 → 호위 → 반반 → 귀환"], ["word", "호위", "Y", "자유 교전 → 내 표적만 → 곁에"]]]
const TOG := ["radar", "free", "gun", "match", "field", "inertia", "nano", "oracle", "jam", "xo", "brake"]
var dock := RefitUI.new(); var fit := Label.new(); var fitb := Button.new()
var nav := NavUI.new(); var trip := Button.new(); var tripn := Button.new(); var docked := false; var big := false; var pcls := -1; var pick := [1, 0]
var side := HudSide.new(); var side_at := -1.; var menu: Control; var bar := VBoxContainer.new(); var parts := HFlowContainer.new(); var tex := TextureRect.new(); var btn := {}; var pbtn := {}; var tui: TouchUI; var sheet := PanelContainer.new(); var helpp := PanelContainer.new(); var cx := 0.; var cw := 520.; var sco := Vector2(144, 142); var sR := 108.; var note := ""; var sig := ""; var fps := 60.

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; font = letters(400); texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var th := Theme.new(); th.default_font = font; th.default_font_size = 14
	var pd := Vector4(14, 10, 14, 11) if Gfx.touch else Vector4(14, 7, 14, 8)
	for q in [["normal", ""], ["hover", "_hot"], ["pressed", "_on"], ["hover_pressed", "_on"], ["disabled", "_dead"]]: th.set_stylebox(q[0], "Button", UiKit.box("key" + ("" if Gfx.touch and q[0] == "hover" else q[1]), pd))          # a finger leaves no pointer behind
	th.set_stylebox("focus", "Button", StyleBoxEmpty.new()); th.set_stylebox("focus", "LineEdit", StyleBoxEmpty.new()); th.set_stylebox("normal", "LineEdit", UiKit.box("row", Vector4(16, 8, 12, 8)))
	th.set_color("font_color", "Button", TX); th.set_color("font_disabled_color", "Button", Color(.35, .4, .43)); theme = th
	tex.texture = main.zoom.get_texture(); tex.mouse_filter = MOUSE_FILTER_IGNORE; tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; tex.show_behind_parent = true; side.main = main; side.font = font; side.hud = self; side.show_behind_parent = true; side.mouse_filter = MOUSE_FILTER_IGNORE; add_child(side); add_child(tex); add_child(bar); add_child(parts); bar.alignment = BoxContainer.ALIGNMENT_END; bar.mouse_filter = MOUSE_FILTER_IGNORE; parts.mouse_filter = MOUSE_FILTER_IGNORE
	bar.add_theme_constant_override("separation", 2); var rows := []
	for i in 2: var rw := HBoxContainer.new(); rw.alignment = BoxContainer.ALIGNMENT_CENTER; rw.mouse_filter = MOUSE_FILTER_IGNORE; rw.add_theme_constant_override("separation", 26); bar.add_child(rw); rows.append(rw)
	for i in BTN.size():
		var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 0); h.mouse_filter = MOUSE_FILTER_IGNORE; rows[int(i > 2)].add_child(h); groups.append(h)
		for b in BTN[i]: var k := Slot.new(b[0], b[1], b[2], b[3], font, i < 3); k.toggle_mode = b[0] in TOG; k.pressed.connect(main.act.bind(b[0])); h.add_child(k); btn[b[0]] = k
	var tc := CanvasLayer.new(); tc.layer = 6; main.add_child.call_deferred(tc); tl_.add_theme_font_override("font", font); tl_.add_theme_font_size_override("font_size", 15); tl_.add_theme_constant_override("outline_size", 5); tl_.add_theme_color_override("font_outline_color", Color(0, 0, 0, .7)); tl_.set_anchors_and_offsets_preset(PRESET_BOTTOM_WIDE); tl_.offset_top = -70; tl_.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; tl_.visible = false; tc.add_child(tl_)
	if Gfx.touch: th.default_font_size = 16
	nav.main = main; nav.hud = self; add_child(nav); docking.main = main; docking.hud = self; docking.font = font; add_child(docking); offb.text = "출항"; offb.focus_mode = FOCUS_NONE; offb.add_theme_font_size_override("font_size", 17); offb.pressed.connect(docking.off); offb.visible = false; add_child(offb); _menu(); dock.main = main; add_child(dock); dock.back.connect(func(): dock.visible = false; if not main.started: menu.visible = true; note = ""; _fit())
	dock.launch.connect(func(): dock.visible = false; if main.started: main.net.send("refit " + (str(dock.kind) if dock.now().is_empty() and dock.kind > 0 else " ".join(dock.now().map(func(x): return str(int(x)))))) else: _go.call()); berthb.text = "개조"; berthb.focus_mode = FOCUS_NONE; berthb.add_theme_font_size_override("font_size", 17); berthb.pressed.connect(func(): if yard.ours(): yard.open() else: berth(false); dock.open(ShipView.kind_of(main.net.design))); add_child(berthb); toll.setup(main, self, _plate()); add_child(toll); letter.setup(main, self, _plate()); add_child(letter); yard.setup(main, self); add_child(yard); berthb.visible = false; questb.text = "임무"; questb.focus_mode = FOCUS_NONE; questb.add_theme_font_size_override("font_size", 17); questb.pressed.connect(quests.open); questb.visible = false; add_child(questb); hulkb.focus_mode = FOCUS_NONE; hulkb.add_theme_font_size_override("font_size", 17); hulkb.pressed.connect(func(): if berthb.visible: main.board_port() else: main.net.send("enter")); hulkb.visible = false; add_child(hulkb); quests.setup(main, self, _plate()); sw.setup(main, self, _plate()); add_child(sw); add_child(quests); _fit(); _sheet(); opts.setup(main, self); add_child(opts); keys(); show_game(false)
	fleet.main = main; add_child(fleet); warui.main = main; add_child(warui); main.net.war.connect(_war); add_child(almanac); almanac.setup(main, self); main.net.ruin.connect(func(m): Ruin.hear(main, m)); main.add_child(guide); guide.setup(main, self)
	warb.focus_mode = FOCUS_NONE; warb.visible = false; warb.add_theme_font_size_override("font_size", 17); warb.pressed.connect(warui.open); add_child(warb)
	if Gfx.touch: var tl := CanvasLayer.new(); tl.layer = 3; main.add_child(tl); tui = TouchUI.new(); tui.main = main; tui.hud = self; tui.font = font; tl.add_child(tui)
var groups: Array = []; var tl_ := Label.new(); var toasts := 0
func toast(t: String) -> void: toasts += 1; var n := toasts; tl_.text = t; tl_.visible = true; tl_.modulate.a = 1.; await get_tree().create_timer(4.).timeout; if n == toasts: tl_.visible = false
func untoast() -> void: toasts += 1; tl_.visible = false
const SERVER := "gampa.xyz/warship"
var hulkb := Button.new(); var offb := Button.new(); var docking := DockUI.new(); var questb := Button.new(); var quests := MissionUI.new(); var sw := SwitchUI.new(); var berthb := Button.new(); var credit := Label.new()
func _plate() -> StyleBox: return UiKit.box("panel", Vector4(40, 36, 40, 36) if not Gfx.touch else Vector4(34, 30, 34, 30))
const CREDITS := "별 28,901개와 항성계 876개의 위치, 밝기, 색\nHYG v4.4, David Nash (astronexus)   CC BY-SA 4.0\n거리와 이름을 정리하고 한글 이름을 붙여 고쳤습니다. 이 게임의 별 자료도 같은 조건으로 씁니다\n\n실제로 발견된 외계 행성 226개\nNASA Exoplanet Archive, Planetary Systems Composite Parameters, 2026-12-23\n측정되지 않은 값은 추정했고, 가상의 행성은 별 지도에 따로 표시했습니다\n\n태양계 천체의 2026년 12월 23일 위치\nNASA/JPL 자료\n\n행성과 은하수 그림\nSolar System Scope   CC BY 4.0   크기와 밝기를 고쳤습니다\n지구 땅과 바다: NASA Blue Marble Next Generation\n지구의 밤: NASA Black Marble 자료를 쓴 Solar System Scope 그림\n달의 높낮이: NASA SVS CGI Moon Kit (LOLA)\n\n태블릿 화면의 글꼴\nNoto Sans KR, Google   SIL OFL 1.1\n\n먼 천체 191곳: 성운·성단·은하 OpenNGC, Mattia Verga   CC BY-SA 4.0\n블랙홀 BlackCAT, Corral-Santana 외 2016     펄서 ATNF Pulsar Catalogue v2.9.0 (CSIRO), Manchester 외 2005\n퀘이사 Milliquas v8, Flesch 2023. 모르는 질량과 원반, 하늘의 모습은 계산과 상상으로 채웠습니다"
var almanac := AlmanacUI.new(); var warui := WarUI.new(); var fleet := BattleUI.new(); var warb := Button.new()          # the campaign (F4), the battle of fleets (F3)
var yard := YardUI.new(); var toll := TollUI.new(); var letter := LetterUI.new(); var guide := Guide.new()
func _war(m: Dictionary) -> void:                    ## what the war has to say; the end of a battle opens the map by itself
	warui.feed(m)
	if m.t == "warres": warui.open("result")
	elif m.t == "fetched": toast(("%s 회수. 수리해서 정비창에 두었습니다" if int(m.won) else "%s 회수 실패") % Fleet.NAME[int(m.k)])
	elif m.t == "told": letter.say(WarText.STAFF[int(m.i)], int(m.s) - 1)
func at_yard() -> bool: return dock.visible or yard.visible
func berth(v: bool) -> void: berthb.visible = v         ## made fast at a harbour: the yard is open

func show_game(v: bool) -> void: tex.visible = false; bar.visible = v and not Gfx.touch; parts.visible = v and not Gfx.touch
## a fast battleship adds its own way to the shell: how much, against what we aim at (World::RUSH)
func rush(t: Dictionary) -> String:
	var k: float = (yard.data.s if yard.ours() else main.net.design.get("stat", {})).get("run", 0.); if k <= 0 or not t.has("pos"): return ""
	var d: Vector3 = t.pos; var q := clampf(-d.normalized().dot(t.get("vel", Vector3.ZERO) - main.st.me.get("vel", Vector3.ZERO)) / 1500., 0., 1.) * k; return " +%d%%" % roundi(q * 100) if q >= .01 else ""
var ins := false
func set_inside(v: bool) -> void: ins = v; bar.visible = not v and not Gfx.touch; parts.visible = false
func enter() -> void:
	menu.visible = false; note = ""; show_game(true)
	for k in ["field", "inertia", "nano", "phantom", "oracle", "warp", "jam", "dash", "wing"]: btn[k].visible = main.net.has(k)
	btn.match.plain = "돌격" if main.net.has("ram") else "속도 맞춤"; btn.match.word = btn.match.plain; btn.match.tooltip_text = "%s   V\n%s" % [btn.match.plain, "표적을 들이받는다. 빗나가면 돌아서 다시" if main.net.has("ram") else "상대 속도 0"]; btn.match.queue_redraw()
	btn.torp.visible = main.net.has("torp") and main.net.has("spinal"); btn.missile.visible = main.net.has("mis"); big = int(main.net.design.get("k", 0)) == 1
	btn.spinal.visible = main.net.has("spinal") or main.net.has("torp"); btn.torp.visible = btn.torp.visible and main.net.has("spinal"); btn.eject.visible = false
	for h in groups: h.visible = h.get_children().any(func(k): return k.visible)
func message(t: String) -> void: note = t; if not main.started: menu.visible = not at_yard()
const KIND := Fleet.PICK                                 # the order of the ships on the start screen -> which hull
func kind() -> int: return KIND[pick[0]]
func gear() -> Array: return dock.opt if kind() == 0 else dock.bopt if kind() == 1 else []
func _fit() -> void: fitb.disabled = kind() > 1; fit.text = UiKit.words(Fleet.ROLE[kind()] + "\n" + Fleet.TIP[kind()]) if kind() > 1 else RefitUI.title(gear()); fit.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
var _go := Callable(); var foes: Array = []; var hulls: Array = []

func _cap(v: Control, t: String) -> void: var l := Label.new(); l.text = t; l.add_theme_font_size_override("font_size", 13); l.add_theme_color_override("font_color", DIM.lightened(.25)); v.add_child(l)
func _big(b: Button, t: String, sz := 18) -> Button: b.text = t; b.size_flags_horizontal = SIZE_EXPAND_FILL; b.add_theme_font_size_override("font_size", sz); b.add_theme_font_override("font", letters(600)); UiKit.go(b); return b
var pages := {}; var heads := {}; var page := ""; var page_t := 0.
func open_page(n: String) -> void:                   ## one thing at a time; pressing it again puts it away
	page = "" if n == page else n; page_t = 0.; help(false)
	for k in pages: pages[k].visible = k == page; heads[k].set_pressed_no_signal(k == page)
func _page(n: String, line: String) -> VBoxContainer:
	var b := Button.new(); b.text = n; b.toggle_mode = true; b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.focus_mode = FOCUS_NONE; b.add_theme_font_override("font", letters(700)); b.add_theme_font_size_override("font_size", 21 if Gfx.touch else 25); b.add_theme_color_override("font_color", Color(TX, .72)); for q in ["font_hover_color", "font_pressed_color", "font_hover_pressed_color"]: b.add_theme_color_override(q, Color(1, 1, 1) if q == "font_hover_color" else CY)
	UiKit.dress(b, "key", Vector4(22, 7, 14, 9) if Gfx.touch else Vector4(26, 9, 14, 12))
	col.add_child(b); b.pressed.connect(open_page.bind(n)); heads[n] = b; var v := VBoxContainer.new(); v.alignment = BoxContainer.ALIGNMENT_CENTER; v.add_theme_constant_override("separation", 10); v.visible = false; menu.add_child(v); pages[n] = v
	if line: var l := Label.new(); l.text = UiKit.words(line); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.add_theme_color_override("font_color", Color(TX, .6)); v.add_child(l)
	return v
func _menu() -> void:
	menu = Control.new(); menu.mouse_filter = MOUSE_FILTER_IGNORE; add_child(menu); menu.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	col = VBoxContainer.new(); col.alignment = BoxContainer.ALIGNMENT_CENTER; col.add_theme_constant_override("separation", 6 if not Gfx.touch else 2); menu.add_child(col)
	var t := UiKit.picture(UiKit.pic("logo"), Vector2(0, 46 if Gfx.touch else 62)); col.add_child(t); var gp := Control.new(); gp.custom_minimum_size.y = 2 if Gfx.touch else 8; col.add_child(gp)
	var nm := LineEdit.new(); nm.text = "함장"; nm.max_length = 8; nm.placeholder_text = "이름"
	var who := func() -> String: return nm.text.strip_edges() if nm.text.strip_edges() else "함장"
	var go := func(host: String, spawn: bool, bots: int): note = "접속 중"; main.play(host, who.call(), spawn, bots, 8080, kind(), ["strike", "strike", "strike", "spine", "spine", "titan", "carrier"][pick[1]], gear())
	var tr := func(how: String, host := "127.0.0.1", spawn := true): note = "접속 중"; main.play(host, who.call(), spawn, 0, 8080, kind(), "spine", gear(), how)
	_go = func(): go.call("127.0.0.1", true, [4, 6, 24, 6, 1, 1, 4][pick[1]])
	Space.load_all(); Ruin.mark(); var cf := ConfigFile.new(); cf.load("user://captain.cfg"); var home := str(cf.get_value("server", "host", SERVER)); Net.yard = OS.get_environment("SHIP_YARD") if OS.get_environment("SHIP_YARD") else home          # everybody meets on this server
	var P := _page("여행", "항성계 876개")
	var mode := HBoxContainer.new(); mode.add_theme_constant_override("separation", 0); P.add_child(mode); var mg := ButtonGroup.new(); var ml := Label.new(); ml.add_theme_font_size_override("font_size", 13); ml.add_theme_color_override("font_color", DIM.lightened(.25)); P.add_child(ml); main.net.unbound = bool(cf.get_value("captain", "free", false)) if not OS.has_environment("SHIP_KEY") else not "career" in OS.get_cmdline_user_args(); var kl := Label.new(); kl.add_theme_font_size_override("font_size", 13); kl.add_theme_color_override("font_color", CY)
	if not Gfx.touch:                                 # a computer runs its own server; a tablet always meets the others on ours
		P.add_child(_big(trip, "", 20)); trip.pressed.connect(func(): tr.call("on" if trip.has_meta("kept") else "new")); P.add_child(kl); P.add_child(tripn); tripn.pressed.connect(func(): if tripn.text == "새로 시작": tripn.text = "정말 처음부터?" else: tr.call("new"))
	var show_ := func():
		ml.text = "모든 함선·부품 개방" if main.net.unbound else "초계정 한 척, 300 cr"; var kept: Dictionary = {} if Gfx.touch else main.net.saved(not main.net.unbound); trip.text = "이어하기" if kept.size() else "시작"; tripn.text = "새로 시작"; tripn.visible = kept.size() > 0; kl.visible = kept.size() > 0
		if kept.size(): trip.set_meta("kept", true); kl.text = "%s   %s   가 본 별 %d곳%s" % [Space.systems[clampi(kept.sys, 0, Space.systems.size() - 1)].name, Fleet.NAME[kept.cls], kept.been, "" if main.net.unbound else "   %s cr" % NavUI.comma(kept.cr)]
		else: trip.remove_meta("kept")
	for x in [["경력", false], ["자유", true]]: var b := Button.new(); b.text = x[0]; b.toggle_mode = true; b.button_group = mg; b.size_flags_horizontal = SIZE_EXPAND_FILL; b.button_pressed = x[1] == main.net.unbound; mode.add_child(b); b.pressed.connect(func(): main.net.unbound = x[1]; var c2 := ConfigFile.new(); c2.load("user://captain.cfg"); c2.set_value("captain", "free", x[1]); c2.save("user://captain.cfg"); show_.call())
	show_.call()
	var b1 := _big(Button.new(), "함께 여행"); P.add_child(b1); b1.pressed.connect(func(): tr.call("on", home, false))
	P = _page("전투", "")
	if not Gfx.touch: _choice(P, "상대", ["공격대 4척", "공격대 6척", "대함대 24척", "순양함 6척", "순양함 1척", "전함 1척", "항모와 호위함 3척"], 1); var a := _big(Button.new(), "바로 전투", 20); P.add_child(a); a.pressed.connect(func(): _go.call())
	var b2 := _big(Button.new(), "함께 전투"); P.add_child(b2); b2.pressed.connect(func(): go.call(home, false, 1))
	P = _page("함선", ""); _choice(P, "내 함선", KIND.map(func(k): return Fleet.title(k)), 0); fit.add_theme_font_size_override("font_size", 13); fit.add_theme_color_override("font_color", CY); P.add_child(fit); _big(fitb, "개조"); fitb.pressed.connect(func(): menu.visible = false; help(false); note = ""; dock.open(kind())); P.add_child(fitb)
	P = _page("다시보기", ""); _reels(P)
	P = _page("설정", ""); _cap(P, "이름"); P.add_child(nm); _quality(P); var more := _big(Button.new(), "자세한 설정", 16); more.focus_mode = FOCUS_NONE; P.add_child(more); more.pressed.connect(func(): help(false); opts.open()); var low := HBoxContainer.new(); P.add_child(low)
	for x in [["조작법", func(): help(not helpp.visible)], ["자료 출처", func(): var cv := not credit.visible; help(false); credit.visible = cv; credit.reset_size(); credit.position = ((menu.size - credit.size) / 2 if Gfx.touch else menu.size - credit.size - Vector2(24, 24)).max(Vector2.ZERO)]]: var b := Button.new(); b.text = x[0]; b.size_flags_horizontal = SIZE_EXPAND_FILL; low.add_child(b); b.pressed.connect(x[1])
	credit.text = CREDITS; credit.add_theme_font_size_override("font_size", 13); credit.add_theme_stylebox_override("normal", _plate()); credit.visible = false; menu.add_child(credit); credit.mouse_filter = MOUSE_FILTER_STOP; credit.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed: credit.visible = false)
	helpp.add_theme_stylebox_override("panel", _plate()); helpp.visible = false; add_child(helpp); var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 22); g.add_theme_constant_override("v_separation", 5); helpp.add_child(g); helpp.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed: help(false))
	for q in (HELP_T if Gfx.touch else HELP): for i in 2: var l := Label.new(); l.text = q[i]; l.mouse_filter = MOUSE_FILTER_IGNORE; l.add_theme_font_size_override("font_size", 14); l.add_theme_color_override("font_color", CY if i == 0 else TX); g.add_child(l); l.set_meta("q", q[i]); if i == 0: l.set_meta("raw", 1); l.text = Keys.every(q[i])
func _reels(P: VBoxContainer) -> ScrollContainer:    ## the fights kept on this computer
	var sc := ScrollContainer.new(); sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; sc.custom_minimum_size = Vector2(0, 330 if Gfx.touch else 470); P.add_child(sc); var v := VBoxContainer.new(); v.size_flags_horizontal = SIZE_EXPAND_FILL; v.add_theme_constant_override("separation", 6); sc.add_child(v)
	P.visibility_changed.connect(func(): if P.is_visible_in_tree(): main.reels.fill(v)); main.reels.changed.connect(func(): if P.is_visible_in_tree(): main.reels.fill(v)); return sc
var reelp := _shut(PanelContainer.new())
static func _shut(c: Control) -> Control: c.visible = false; return c          ## a panel nobody opened yet must not hold the keys back
func reels(on: bool) -> void:                        ## the same list in the middle of the game
	if on and not reelp.get_parent(): reelp.add_theme_stylebox_override("panel", _plate()); reelp.visible = false; add_child(reelp); var v := VBoxContainer.new(); reelp.add_child(v); v.custom_minimum_size.x = 560; _reels(v); var b := Button.new(); b.text = "닫기"; b.focus_mode = FOCUS_NONE; v.add_child(b); b.pressed.connect(reels.bind(false))
	reelp.visible = on; if on: sheet.visible = false; reelp.move_to_front(); reelp.reset_size(); reelp.position = ((size - reelp.size) / 2).max(Vector2.ZERO)
	lift()
var col: VBoxContainer; var qg: Array = []
const HELP := [["끌기, 휠", "시점, 거리"], ["휠클릭, T", "보는 쪽의 적 지정, 다음 표적"], ["R → T → G", "레이더, 표적, 포탑 사격"], ["F1", "나를 조준한 적 지정"], ["주포 키", "주포"], ["M, N", "미사일, 어뢰"], ["9, Y", "함재기 명령, 호위 명령"], ["0", "임무"], ["W A S D", "조타. B: 다시 표적 추적"], ["Q, E", "좌우로 기울이기. 같이 누르면 수평"], ["F, V", "보는 쪽으로 선회, 속도 맞춤"], ["Shift, Ctrl", "추력 올리기, 내리기. 0에서 Ctrl: 역추진. X: 최대"], ["Z", "역추진 제동"], ["I", "자유 항행"], ["1 ~ 8", "특수 장비"], ["F2", "장치별 전원"], ["P, Tab", "부함장, 함선 안"], ["Backspace", "보조 원자로 투기"], ["L, K", "항성계 지도, 별 지도"], ["K → 1~5단계", "도약 강도. 셀수록 빠르고 반동이 큼"], ["J, H", "J: 출발, 정지, 접기 강화. H: 정박, 작업정, 건너뛰기"], ["W S A D R F", "수동 접안: 앞뒤, 좌우, 위아래. Z 정지"], ["U, O", "탄 추적, 사진 모드"], ["F11, Esc", "전체 화면, 메뉴와 설정"], ["Space, Alt", "함선 안: 점프, 마우스 꺼내기"]]
const HELP_T := [["빈 곳 끌기", "시점"], ["두 손가락 벌리기", "거리"], ["적을 누르기", "표적으로 지정"], ["왼쪽 조종간", "조타, 걷기"], ["조종간 옆 막대", "속력"], ["제동", "역추진"], ["좌로, 우로", "배 기울이기"], ["항행", "자유 항행"], ["기수 추적", "다시 표적 추적"], ["주포", "밝아지면 발사"], ["표적 화면", "눌러서 표적 보기"], ["아래 가운데", "특수 장비"], ["장치", "장치별 전원"], ["지도", "목적지, 접기 강도"]]
func help(v: bool) -> void: helpp.visible = v; lift(); credit.visible = false; helpp.move_to_front(); helpp.reset_size(); helpp.position = ((size - helpp.size) / 2 if Gfx.touch or main.started else size - helpp.size - Vector2(24, 24)).max(Vector2.ZERO); if Gfx.touch and col: col.modulate.a = .12 if v else 1.; if page: pages[page].modulate.a = col.modulate.a
static func face() -> Font: return letters(400)
func _quality(v: Control) -> void:                   ## the same three choices on the start screen and in the menu of the game
	_cap(v, "화질"); var h := HBoxContainer.new(); v.add_child(h); var g := ButtonGroup.new()
	for c in Gfx.choices(): var b := Button.new(); b.text = c[1]; b.toggle_mode = true; b.button_group = g; b.size_flags_horizontal = SIZE_EXPAND_FILL; b.set_meta("q", c[0]); b.button_pressed = c[0] == Gfx.level; h.add_child(b); qg.append(b); b.pressed.connect(func(): Gfx.keep(c[0]); Gfx.apply(main); for x in qg: x.set_pressed_no_signal(x.get_meta("q") == c[0]))
func _sheet() -> void:                               ## the menu while the game goes on
	sheet.add_theme_stylebox_override("panel", _plate()); sheet.visible = false; add_child(sheet); var v := VBoxContainer.new(); v.custom_minimum_size.x = 300; v.add_theme_constant_override("separation", 8); sheet.add_child(v)
	var a := _big(Button.new(), "계속하기"); a.focus_mode = FOCUS_NONE; v.add_child(a); a.pressed.connect(func(): pause(false)); if Gfx.touch: _quality(v)
	for x in [["장치" + ("" if Gfx.touch else "   F2"), func(): pause(false); sw.open()], ["전투 다시보기", func(): reels(true)], ["탐사 기록" + ("" if Gfx.touch else "   F6"), func(): pause(false); almanac.open()], ["설정", func(): opts.open()], ["조작법", func(): pause(false); help(true)]]: var b := Button.new(); b.text = x[0]; b.focus_mode = FOCUS_NONE; v.add_child(b); b.pressed.connect(x[1])
	var gr := HBoxContainer.new(); gr.add_theme_constant_override("separation", 8); v.add_child(gr); for q in [guideb, guide0]: q.focus_mode = FOCUS_NONE; q.size_flags_horizontal = SIZE_EXPAND_FILL; gr.add_child(q)
	guide0.text = "처음부터 안내"; guide0.pressed.connect(func(): pause(false); guide.again()); guideb.pressed.connect(func(): var o := not guide.on; pause(false); guide.put(o)); sheet.visibility_changed.connect(func(): guideb.text = "안내 끄기" if guide.on else "안내 켜기")
	for x in [["메인 메뉴로", func(): main.quit_battle()], ["게임 종료", func(): get_tree().quit()]]: if x[0] != "게임 종료" or not Gfx.touch: v.add_child(_sure(x[0], x[1]))
var opts := SettingsUI.new(); var sure: Array[Button] = []; var guideb := Button.new(); var guide0 := Button.new()
func _sure(t: String, f: Callable) -> Button:        ## leaving takes two presses on the button itself, never a key
	var b := Button.new(); b.text = t; b.focus_mode = FOCUS_NONE; b.set_meta("t", t); sure.append(b); b.pressed.connect(func():
		if b.text != t: f.call(); return
		_unsure(); b.text = "한 번 더 누르면 나갑니다"; b.add_theme_color_override("font_color", OR))
	return b
func _unsure() -> void: for b in sure: b.text = b.get_meta("t"); b.add_theme_color_override("font_color", TX)
func relabel() -> void:                              ## the player has other keys now
	for l in helpp.find_children("*", "Label", true, false): if l.has_meta("raw") and l.get_meta("q", "") != "주포 키": l.text = Keys.every(l.get_meta("q", ""))
	keys()
func keys() -> void:                                 ## the key of the main gun is the player's choice
	var k: String = Opt.fire()[1]; var b: Slot = btn.spinal; b.cap = k.left(5) if k.length() < 6 else k.left(1); b.tooltip_text = "주포   %s\n정렬되면 발사" % k; b.queue_redraw()
	for l in helpp.find_children("*", "Label", true, false): if l.get_meta("q", "") == "주포 키": l.text = k
func lift() -> void:                                 ## menus lie over the rooms too
	if get_parent() is CanvasLayer: get_parent().layer = 4 if main.started and main.menu_open() else 3 if nav.mode else 1
	main.mouse()
func esc() -> bool:                                  ## one step back; true if there was something to close
	if letter.visible: letter.close()
	elif warui.shown: warui.close()
	elif almanac.visible: almanac.close()
	elif reelp.visible: reels(false)
	elif fleet.shown: fleet.close()
	elif quests.visible: quests.close()
	elif sw.visible: sw.close()
	elif yard.visible: yard.close()
	elif opts.visible: opts.close()
	elif helpp.visible: help(false)
	elif credit.visible: credit.visible = false
	elif sheet.visible: pause(false)
	elif not main.started and page and menu.visible: open_page(page)
	else: return false
	return true
func pause(v: bool) -> void:
	sheet.visible = v; helpp.visible = false; opts.visible = false; _unsure(); lift()
	sheet.move_to_front(); sheet.reset_size(); sheet.position = (size - sheet.size) / 2

func _choice(v: Control, name_: String, L: Array, k: int) -> void:
	var l := Label.new(); l.text = name_; l.add_theme_color_override("font_color", Color(.62, .72, .78)); v.add_child(l); var h := HFlowContainer.new(); v.add_child(h); var g := ButtonGroup.new(); pick[k] = 0
	for i in L.size():
		var b := Button.new(); b.text = L[i]; b.toggle_mode = true; b.button_group = g; b.button_pressed = i == 0; h.add_child(b); (foes if k == 1 else hulls).append(b)
		b.pressed.connect(_picked.bind(k, i))
	if k == 0:                                         # too many for one screen: a shelf at a time
		var tabs := HBoxContainer.new(); var tg := ButtonGroup.new(); v.add_child(tabs); v.move_child(tabs, h.get_index()); l.visible = false
		for q in Fleet.GROUP.size(): var t := Button.new(); t.text = Fleet.GROUP[q][0]; t.toggle_mode = true; t.button_group = tg; t.size_flags_horizontal = SIZE_EXPAND_FILL; tabs.add_child(t); shelf.append(t); t.pressed.connect(_shelf.bind(q))
		_shelf_of(kind())
var shelf: Array[Button] = []
func _shelf(q: int) -> void:
	for i in hulls.size(): hulls[i].visible = KIND[i] in Fleet.GROUP[q][1]
	for i in shelf.size(): shelf[i].set_pressed_no_signal(i == q)
func _shelf_of(k: int) -> void: for q in Fleet.GROUP.size(): if k in Fleet.GROUP[q][1]: _shelf(q)

func _place_menu(s: Vector2) -> void:
	var m: Array = tui.edge if tui else [0., 0., 0., 0.]; var h: float = s.y - m[1] - m[3]; var x: float = m[0] + (30. if tui else 84.); var w1 := 190. if tui else 250.; col.position = Vector2(x, m[1]); col.size = Vector2(w1, h)
	page_t = minf(1., page_t + get_process_delta_time() * 5.); var e := 1. - pow(1. - page_t, 3.); if page: var v: VBoxContainer = pages[page]; var w := minf(420., s.x - x - w1 - (120. if not tui else 100.)); v.position = Vector2(x + w1 + (84 if not tui else 66) - 26. * (1. - e), m[1]); v.size = Vector2(w, h); if not helpp.visible: v.modulate.a = e
func _picked(k: int, i: int) -> void:
	pick[k] = i
	if k == 0:
		_shelf_of(kind()); _fit()
		var f: int = 0 if i == 0 else 4; pick[1] = f; for b in foes.size(): foes[b].set_pressed_no_signal(b == f)          # a fair opponent for this size
		_ship_view()

func choose_hull(k: int) -> void:                    ## the yard picked another ship: the start screen follows
	var i := KIND.find(k); if i == pick[0]: return
	pick[0] = i; for b in hulls.size(): hulls[b].set_pressed_no_signal(b == i)
	_shelf_of(k); _fit()

func _ship_view() -> void:
	var k := kind(); if k > 1 or k == 1 and dock.bopt.is_empty() and main.title[1].D.get("opt", []).is_empty(): main.show_title(k); return
	var d := Net.refit_design(gear()) if gear().size() else Net.prototype()
	if d.size(): main.show_refit(d); return
	main.show_title(k)
	if Net.alone(): main.net.look(gear(), func(m): if m.size() and kind() == k and not main.started: main.show_refit(m))

func _process(dt: float) -> void:
	fps = lerpf(fps, 1. / maxf(dt, .0001), .05); queue_redraw(); var s := size; var w := minf(s.x * .26, 400)
	if ins != main.inside.on: set_inside(main.inside.on)          # never believe to be inside when one is not
	if col and menu.visible: _place_menu(s); if main.st.is_empty(): queue_redraw()
	if tui: w = tui.lay(s)
	else: w = clampf(s.x * .19, 230, 340); tex.position = Vector2(s.x - w - 26, 52); cx = s.x / 2; cw = minf(560, 2 * (s.x / 2 - w - 44))
	tex.size = Vector2(w, w); var bw := bar.get_combined_minimum_size(); bar.size = bw; bar.position = Vector2(maxf(372, (s.x - bw.x) / 2), s.y - bw.y - 14); parts.size = Vector2(w, 0); parts.position = Vector2(s.x - w - 26, w + 112)
	if tui: parts.position = tui.parts_at(w)
	var N: Dictionary = {} if main.st.is_empty() else main.st.get("nav", {}); var free: bool = N.size() > 0 and int(N.md) == 0 and not ins and nav.mode == "" and not quests.visible and not at_yard() and not main.ferry; var tied: bool = free and docking.moored()
	berthb.visible = tied; questb.visible = tied; warb.visible = tied and yard.ours() and (int(warui.war.no) >= 0 or int(warui.war.get("can", -1)) >= 0); warb.text = "전역" + ("" if Gfx.touch else "   F4"); offb.visible = tied; hulkb.visible = tied or free and (N.get("hk", -1) >= 0 or N.has("rn")) and N.hb < 0
	berthb.text = "정비창" if yard.ours() else "개조"; hulkb.text = ("정거장 안으로" if tied else "%s 안으로" % Ruin.PLACE[int(N.rn[0])][1] if N.has("rn") else "난파선 안으로" if N.get("hn", 0) else "난파선 안으로 (비었음)") + ("" if Gfx.touch else "   H")
	var row: Array = [berthb, questb, warb, hulkb, offb].filter(func(q): return q.visible); var rx := 8. * (row.size() - 1); for q in row: q.reset_size(); rx += q.size.x
	rx = cx - rx / 2; for q in row: q.position = Vector2(rx, 84); rx += q.size.x + 8
	side.visible = main.st.size() > 0 and not ins and not at_yard() and nav.mode == "" and not Gfx.touch; bar.visible = side.visible; side.size = s
	if main.st.is_empty(): return
	if main.net.last().at != side_at or absf(main.want - side.want) > .001: side_at = main.net.last().at; side.want = main.want; side.queue_redraw()
	var m: Dictionary = main.net.last().me; _mood(dt, m); var t: Dictionary = main.target(); tex.visible = (main.shown().has("rot") or main.dock_eye()) and not ins; var zw := int(w * minf(1.3 if Gfx.light() else 2., get_window().content_scale_factor)); if zw != main.zoom.size.x and w > 64: main.zoom.size = Vector2i(zw, zw)
	for k in TOG: btn[k].set_pressed_no_signal(bool(m.get(k, 0)))
	var none := Color(0, 0, 0, 0); var ready := Color(OR, .95); var pulse := Color(RD, .45 + .55 * absf(sin(Net.now() * 4.5))); var gun_ := false; btn.chase.set_pressed_no_signal(false); var torp_ := false
	for d in m.get("dgr", []): gun_ = gun_ or d.k < 2; torp_ = torp_ or d.k == 2
	var D: Dictionary = main.net.design; var only: bool = main.net.has("torp") and not main.net.has("spinal"); var tw: float = 1. - m.trl / maxf(1, D.get("trm", 35.)); var tok: bool = m.trl <= 0 and m.trn > 0 and t.get("l", 0) >= 2; var aligned: bool = m.gerr >= 0 and t.has("pos") and m.gerr * t.pos.length() < 20
	var out := {}; var led: bool = main.st.get("nav", {}).has("wg")
	if led != btn.word.visible: btn.word.visible = led; var line: Control = btn.word.get_parent(); line.visible = line.get_children().any(func(k): return k.visible)
	if led: btn.word.show_(["자유 교전", "내 표적", "곁에"][int(main.st.nav.get("wo", 0))], 1., none)
	btn.eject.visible = m.get("fuse", 0) > 0; btn.eject.show_("원자로 분리", 1, pulse)
	btn.torp.show_("어뢰" if m.trl <= 0 else "%d초" % ceili(m.trl), tw, ready if tok else none, str(int(m.trn)))
	if only: btn.spinal.show_("어뢰" if m.trl <= 0 else "%d초" % ceili(m.trl), tw, ready if tok else none)
	elif m.dark <= 0 and main.gone("spinal"): btn.spinal.show_(main.gone("spinal"), 0., none)
	else: btn.spinal.show_("충전 중" if m.spool > 0 else "정전" if m.dark > 0 else "주포" + rush(t), minf(1, m.e / .8) if m.dark <= 0 else 0., Color(CY, .95) if aligned and m.e > .5 and m.dark <= 0 else none)
	btn.missile.show_("%d초" % ceili(m.mrl) if m.mrl > 0 else "미사일" if m.mis > 0 else "없음", 1. if m.mrl <= 0 and m.mis > 0 else .35, none, str(int(m.mis))); btn.free.show_("포탑 사격", 1., none, str(int(m.ammo)))
	if m.dark <= 0:
		for q in [["missile", "launcher"], ["free", "turret"], ["oracle", "oracle"], ["phantom", "decoy"]]: if btn[q[0]].visible and main.gone(q[1]): out[q[0]] = main.gone(q[1])
	btn.threat.show_("위협 지정", 1, pulse if gun_ or torp_ else none); btn.field.show_("%d초" % ceili(m.col) if m.col > 0 else "부하 %d%%" % (m.load * 100) if m.fld > .05 and m.get("load", 0) > .02 else "왜곡장", .3 if m.col > 0 else maxf(.02, 1. - m.get("load", 0)) if m.fld > .05 and m.get("load", 0) > .02 else 1., pulse if gun_ and not m.field and m.col <= 0 else none)
	btn.phantom.show_("%d초" % ceili(m.pcd) if m.pcd > 0 else "허상", 1. - m.pcd / maxf(1, D.get("pcm", 180.)), pulse if (gun_ or torp_) and m.pcd <= 0 else none); btn.inertia.show_("부채 %d%%" % (m.debt * 100) if m.debt > .02 else "관성 저장", maxf(.02, 1. - m.debt) if m.debt > .02 else 1., pulse if m.debt > .85 else none); btn.nano.show_("나노 재건", 1., none, "%d%%" % (m.mat * 100) if m.has("mat") and big else ""); btn.oracle.show_("예측핵", 1, pulse if torp_ and not m.oracle else none)
	if btn.wing.visible: btn.wing.show_(["함재기", "공격", "호위", "공격·호위"][int(m.get("wing", 0))], (m.get("rdy", 0) + m.get("out", 0)) / maxf(1., float(D.has.wing)), pulse if torp_ and int(m.get("wing", 0)) < 2 else ready if m.get("out", 0) > 0 else none, "%d" % (int(m.get("rdy", 0)) + int(m.get("out", 0))))
	var aim_t: bool = t.has("pos") and t.pos.normalized().dot(main.fwd()) > .985          # same cone as the server
	btn.dash.show_("돌진 중" if m.get("dt", 0) > 0 else "%d초" % ceili(m.dcd) if m.get("dcd", 0) > 0 else "돌진", 1. - m.get("dcd", 0.) / 40., ready if m.get("dt", 0) > 0 else pulse if gun_ and m.get("dcd", 1) <= 0 else none)
	for q in out: btn[q].show_(out[q], 0., none)          # nothing of it left: said on the button itself
	btn.warp.show_("%d초" % ceili(m.wcd) if m.get("wcd", 0) > 0 else "표적 워프" if aim_t else "워프 %dkm" % (D.get("warp", 0) / 4000.), .3 if m.get("wcd", 0) > 0 else minf(1, m.e / .6), Color(.6, .72, 1, .9) if m.get("wt", 0) > 0 else none)
	parts.visible = t.has("mods") and not ins and nav.mode == "" and not at_yard() and (not tui or tui.parts_on)
	if parts.visible:
		if pcls != int(t.c):
			pcls = int(t.c); for i in pbtn: pbtn[i].queue_free()
			pbtn.clear(); var TD: Array = main.net.designs[pcls].mods
			for i in TD.size():
				var d: Dictionary = TD[i]
				if not d.type in (["reactor", "engine", "magazine", "sensor", "core", "ring", "foundry", "oracle", "jammer"] if main.net.is_big(pcls) else ["reactor", "capacitor", "engine", "magazine", "sensor", "core", "turret", "launcher"]): continue
				var b := Button.new(); b.text = main.part_name(d); b.focus_mode = FOCUS_NONE; b.toggle_mode = true; b.add_theme_font_size_override("font_size", 14 if Gfx.touch else 12); UiKit.dress(b, "chip", Vector4(12, 9, 12, 10) if Gfx.touch else Vector4(10, 4, 10, 5)); parts.add_child(b); pbtn[i] = b
				b.pressed.connect(func(): main.net.send("part %d" % (-1 if int(main.net.last().me.part) == i else i)))
		for i in pbtn: pbtn[i].disabled = t.mods[i][0] <= 0; pbtn[i].set_pressed_no_signal(int(m.part) == i)

static func km(d: float) -> String: return "%.1f km" % (d / 1000) if d >= 1e4 else "%d m" % d
func at(d: Vector3) -> Array:
	var c: Camera3D = main.cam; var p := c.position + d
	if absf(c.basis.z.dot(d)) < 1e-3 * d.length() or d == Vector3.ZERO: return [Vector2(-1e4, -1e4), false]          # level with the lens
	return [c.unproject_position(p), not c.is_position_behind(p)]
static var marks_ := {}
static func _mark(k: String, L: Array) -> ImageTexture:          ## a sign that stands on every ship, painted once: lines drawn afresh forty times a frame cost more than the ships do
	if not marks_.has(k):
		var im := Image.create_empty(64, 64, false, Image.FORMAT_RGBA8)
		for y in 64:
			for x in 64:
				var q := Vector2(x + .5, y + .5) / 2. - Vector2(16, 16); var d := 9.
				for l in L: d = minf(d, q.distance_to(Geometry2D.get_closest_point_to_segment(q, l[0], l[1])))
				im.set_pixel(x, y, Color(1, 1, 1, clampf((.8 - d) * 1.6 + .5, 0, 1)))
		marks_[k] = ImageTexture.create_from_image(im)
	return marks_[k]
func brackets(p: Vector2, r: float, c: Color) -> void:
	if r == 13.:
		var L := []
		if not marks_.has("box"): for a in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]: L.append([a * Vector2(13, 6.5), a * 13]); L.append([a * 13, a * Vector2(6.5, 13)])
		draw_texture_rect(_mark("box", L), Rect2(p - Vector2(16, 16), Vector2(32, 32)), false, c); return
	for a in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]: draw_polyline(PackedVector2Array([p + a * Vector2(r, r * .5), p + a * r, p + a * Vector2(r * .5, r)]), c, 1.6, true)

func _draw() -> void:
	if Gfx.show_speed and Gfx.speed and not Gfx.touch and not ins: mid(Vector2(size.x / 2, size.y - 5), Gfx.speed, GR, 12)
	if note: mid(Vector2(size.x / 2, 40 if Gfx.touch else size.y * .2), note, OR, 22)
	var st: Dictionary = main.st
	if st.is_empty():
		if not menu.visible: return
		shade(Rect2(0, 0, size.x * (.66 if page else .42), size.y), Vector2.LEFT, 1.)
		if page: shade(Rect2(0, 0, size.x * .5, size.y), Vector2.LEFT, .8 * page_t)
		for v: VBoxContainer in [col] + ([pages[page]] if page else []): var h := v.get_combined_minimum_size().y; var g := 38. if not Gfx.touch else 30.; UiKit.plate(self, Rect2(v.position.x - g, v.position.y + (v.size.y - h) / 2. - g, v.size.x + g * 2., h + g * 2.), "panel" if h + g * 2. > 236. else "box", Color(1, 1, 1, 1. if v == col else page_t))
		return
	if main.white > .01: draw_rect(Rect2(Vector2.ZERO, size), Color(.85, .93, 1, main.white))
	var m: Dictionary = st.me; var t: Dictionary = main.target(); var s := size; var w := tex.size.x; var c := s / 2
	var b := at(m.rot * Vector3.RIGHT * 1e5)
	if b[1]: _aim(b[0], m, t)
	if b[1] and m.get("man", 0): if main.helm != Vector2.ZERO: var hd := Vector2(main.helm.x, -main.helm.y).normalized(); draw_line(b[0] + hd * 24, b[0] + hd * 40, GR, 3, true)
	if b[1] and m.gun and not m.match and not m.get("man", 0) and m.gerr < 0 and t.get("alive", 0): mid(b[0] + Vector2(0, 34), "표적 추적", TX, 12)
	if b[1] and m.gun and not m.get("man", 0) and m.inertia and m.debt >= .7: mid(b[0] + Vector2(0, 52), "관성 부채로 선회 저하", OR, 12)
	if b[1] and m.get("man", 0): mid(b[0] + Vector2(0, 58), "직접 조타", TX, 12)
	if b[1] and m.gun and m.get("steer", 0) > 0 and main.net.has("spinal"):            # the muzzle field reaches anything inside this ring
		var ring := PackedVector2Array(); var se := deg_to_rad(m.steer); var seen := true
		for i in 65: var e := at(m.rot * Vector3(cos(se), sin(se) * cos(i * TAU / 64), sin(se) * sin(i * TAU / 64)) * 1e5); ring.append(e[0]); seen = seen and e[1]
		if seen: draw_polyline(ring, Color(CY if m.gerr >= 0 and m.gerr < 1e-4 else TX, .28), 1.2, true)
	var over := ahead(); var crowd: bool = st.trk.size() > 8
	var used: Array = []
	for k in st.trk:
		var has: bool = k.has("pos"); var q := at(k.pos - main.cam.position if has else k.dir * 1e5); var sel: bool = k.i == m.tgt; var dead: bool = k.get("alive", 1) == 0; var col := DIM if dead else GR if k.has("fr") else OR if sel else CY; var p: Vector2 = q[0]
		if not q[1] or p.x < 30 or p.y < 30 or p.x > s.x - 30 or p.y > s.y - 30 or (p.x > s.x - w - 130 and p.y < w + 110):
			var l: Vector3 = main.cam.basis.inverse() * (k.pos if has else k.dir); var a := Vector2(l.x, -l.y).normalized(); p = c + a * minf(s.x, s.y) * .36; var ty := p.y
			while used.any(func(o): return absf(o.x - p.x) < 90. and absf(o.y - ty) < 17.) and ty < s.y: ty += 6.
			used.append(Vector2(p.x, ty)); p.y = ty; var n := a.orthogonal() * 7
			draw_colored_polygon(PackedVector2Array([p + a * 13, p - a * 5 + n, p - a * 5 - n]), col); if not crowd or sel or over == k.i or (has and k.pos.length() < 3.5e4): txt(p + Vector2(16, 5), km(k.pos.length()) if has else "방향만", col)
			if over == k.i: draw_arc(p, 24, 0, TAU, 32, Color(TX, .8), 1.5, true)
			continue
		if over == k.i and not sel: draw_arc(p, 30, 0, TAU, 40, Color(TX, .8), 1.5, true)
		if k.l == 1: draw_arc(p, 21, 0, TAU, 32, col, 1.3, true); txt(p + Vector2(28, 5), "미상 신호", col); continue
		if k.get("lk", 0) and k.l >= 3 and not sel and not dead: draw_texture_rect(_mark("held", [[Vector2(0, -11), Vector2(11, 0)], [Vector2(11, 0), Vector2(0, 11)], [Vector2(0, 11), Vector2(-11, 0)], [Vector2(-11, 0), Vector2(0, -11)]]), Rect2(p - Vector2(16, 16), Vector2(32, 32)), false, GR)      # held by the fire control
		if not sel or dead: brackets(p, 13, Color(col, .8))
		var D: float = k.pos.length(); var cl: float = -(k.vel - m.vel).dot(k.pos / D)
		if sel and not dead: _lock(p, k, col)
		if crowd and not sel and over != k.i: if not dead: txt(p + Vector2(22, 5), km(D), Color(col, .75), 12); continue
		if crowd and not sel and over != k.i: continue
		if sel and not dead: _band(p, D, cl)
		if tui and not sel: txt(p + Vector2(22, 5), "%s%s  %s" % ["잔해 " if dead else "", k.get("n", "접촉 %d" % k.i), km(D)], Color(col, .85), 12); continue
		txt(p + Vector2(25, -4), ("잔해 " if dead else "") + String(k.get("n", "접촉 %d" % k.i)), col); txt(p + Vector2(25, 13), "%s   %s %d m/s" % [km(D), "접근" if cl >= 0 else "이탈", absf(cl)], col, 13)
	if t.has("vel"):
		var rv: Vector3 = m.vel - t.vel
		if rv.length() > 5: var q := at(rv.normalized() * 1e5); if q[1]: draw_arc(q[0], 7, 0, TAU, 20, GR, 1.4, true); draw_line(q[0] - Vector2(15, 0), q[0] - Vector2(7, 0), GR, 1.4); draw_line(q[0] + Vector2(7, 0), q[0] + Vector2(15, 0), GR, 1.4)
	if m.has("lead") and t.has("pos") and main.net.has("spinal"):
		var q := at(Net.g(m.lead) * 1e5); var ok: bool = m.gerr >= 0 and m.gerr * t.pos.length() < 20; var col := CY if ok else OR
		if q[1]: if b[1] and b[0].distance_to(q[0]) > 14: draw_line(b[0], q[0], Color(col, .35), 1., true)
		if q[1]: draw_arc(q[0], 10, 0, TAU, 24, col, 1.5, true); draw_circle(q[0], 2.5, col); var gl := ("주포 정렬됨" if m.get("tof", 0) < 6 else "정렬됨, 도달 %d초" % m.tof) if ok else "주포 오차 %.2f°" % (m.gerr * 57.3); put(font, b[0] + Vector2(0, -58) if b[1] else q[0] - Vector2(0, 20), gl, col, 12, 1)
	if m.has("fut") and t.has("pos"):                       # predicted path
		var last: Vector2 = at(t.pos - main.cam.position)[0]; var ok: bool = at(t.pos - main.cam.position)[1]
		for i in m.fut.size(): var q := at(Net.g(m.fut[i][0]) - main.cam.position); if q[1] and ok: draw_line(last, q[0], Color(GR, .55), 1.2, true); draw_circle(q[0], 2.6, GR); last = q[0]
	if m.has("inc"):                                          # impact points on our own hull, seconds ahead
		var n := 0
		for i in m.inc:
			var q := at(m.rot * Net.g([i[0], i[1], i[2]]) - main.cam.position); if not q[1] or n > 30: continue
			n += 1; var k: float = clampf(1 - i[3] / 8., .15, 1); var col := Color(RD, .35 + .65 * k); draw_arc(q[0], 6 + 22 * (1 - k), 0, TAU, 28, col, 1.5, true); draw_line(q[0] - Vector2(4, 0), q[0] + Vector2(4, 0), col, 1.5); draw_line(q[0] - Vector2(0, 4), q[0] + Vector2(0, 4), col, 1.5)
			if n < 9: txt(q[0] + Vector2(12, -8), "%.1f초" % i[3], col, 12)
	if ins or nav.mode != "" or at_yard(): return                                            # inside, only what is projected on the glass
	# target view
	if not (st.has("nav") and st.trk.is_empty()):
		if tui: tui.target_view(t, m)
		else: _target(main.shown(), t)
	_own(st, m)

var hit := 0.; var dark_t := 9.; var was_dark := false; var lock_l := 0; var lock_t := 9.
func _mood(dt: float, m: Dictionary) -> void:        ## the instruments feel what the ship feels: they jump when it is hit, die with the power and start again
	var off: bool = m.dark > 0 or not m.alive; if off != was_dark: was_dark = off; dark_t = 0.
	dark_t += dt; lock_t += dt; hit = maxf(hit * exp(-dt * 6.), clampf(main.shake - .25, 0, 1)); var k := 1.
	if off: k = .62 if dark_t > .5 else [1., .15, .8, .1, .5, .2, .62][mini(6, int(dark_t * 14))]
	elif dark_t < .8: k = [.1, .6, .2, .9, .4, .8, 1., .7, 1.][mini(8, int(dark_t * 11))]
	if nav.mode: k = 1.; hit = 0.          # a map is read in peace
	modulate.a = k * (1. - .35 * hit * randf()); position = Vector2(randf() - .5, randf() - .5) * hit * 9.
func _aim(p: Vector2, m: Dictionary, t: Dictionary) -> void:       ## round the bow: the charge on the left, the heat on the right, the gun closing in
	var ready: bool = m.gerr >= 0 and t.has("pos") and m.gerr * t.pos.length() < 20 and main.net.has("spinal"); var c := CY if ready else TX; for a in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]: draw_line(p + a * 5, p + a * 13, c, 1.5, true)
	if ins or nav.mode != "": return
	var R := 46.; draw_arc(p, R, PI * .72, PI * 1.28, 28, Color(1, 1, 1, .14), 2.5, true); draw_arc(p, R, PI * .72, PI * (.72 + .56 * clampf(m.e, 0.01, 1)), 28, RD if m.dark > 0 else Color(CY, .85), 2.5, true); draw_arc(p, R, -PI * .28, PI * .28, 28, Color(1, 1, 1, .14), 2.5, true)
	if m.heat > .01: draw_arc(p, R, PI * .28, PI * (.28 - .56 * clampf(m.heat, 0, 1)), 28, RD if m.heat > .8 else OR if m.heat > .5 else Color(TX, .6), 2.5, true)
	if m.spool > 0: var k: float = clampf(m.spool / maxf(.1, main.net.design.get("spool", 3.)), 0, 1); draw_arc(p, R + 6 + 60. * k, 0, TAU, 64, Color(CY, .9 - .5 * k), 2., true)
	elif ready and m.e > .5 and m.dark <= 0 and not m.hot: for i in 4: var a := PI / 4 + i * PI / 2; draw_arc(p, R - 8, a - .22, a + .22, 10, Color(CY, .7 + .3 * sin(Net.now() * 6.)), 3., true)
func _lock(p: Vector2, k: Dictionary, col: Color) -> void:         ## the corners close in as the solution gets better, and snap when a step is won
	if int(k.l) != lock_l: if int(k.l) > lock_l: lock_t = 0.
	lock_l = int(k.l); var r := 17. + 34. * (1. - clampf(k.sol, 0, 1)); var fl := clampf(1. - lock_t * 2.5, 0, 1); brackets(p, r + 10. * fl, col.lerp(Color.WHITE, fl)); if k.sol < 1.: draw_arc(p, r + 9, -PI / 2, -PI / 2 + TAU * k.sol, 48, Color(col, .5), 1.2, true)
	for i in 4: draw_rect(Rect2(p + Vector2(-13 + i * 7, r + 7), Vector2(5, 2.5)), col if i < k.l else Color(1, 1, 1, .22))
func _target(t: Dictionary, now_: Dictionary) -> void:
	var zp := tex.position; var w := tex.size.x; if not main.st.has("nav"): shade(Rect2(0, 0, size.x, 70), Vector2.UP, .7)
	if t.is_empty(): put(font, Vector2(zp.x + w, 34), "눈에 보이는 적 없음    " + ("센서 꺼짐" if main.eyes_off() else "센서 전부 상실") if main.blind() and not main.st.trk.any(func(k): return k.get("alive", 1) and not k.has("fr")) else "표적 없음    휠클릭이나 T로 지정", OR if main.blind() else Color(TX, .6), 13, 2); return
	var dead: bool = t.get("alive", 1) == 0; put(head, zp + Vector2(0, -12), ("격침   " if dead else "") + String(t.get("n", "접촉 %d" % t.i)), RD if dead else TX, 17); var l := String(LVL[t.l]).substr(2); if not dead: put(font, zp + Vector2(w, -12), l, OR if t.l >= 3 else CY, 12, 2); for i in 4: draw_rect(Rect2(zp + Vector2(w - 40 + i * 11, -7), Vector2(8, 2.5)), (OR if t.l >= 3 else CY) if i < t.l else Color(1, 1, 1, .2))
	if not tex.visible: draw_rect(Rect2(zp, tex.size), Color(.01, .016, .022, .5)); mid(zp + tex.size / 2, "방향만 확인. 레이더(R) 필요" if t.l == 1 else "영상 확보 중", Color(TX, .6), 13)
	for a in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]: var q: Vector2 = zp + a * w; var e: Vector2 = Vector2.ONE - a * 2; draw_polyline(PackedVector2Array([q + Vector2(e.x * 16, 0), q, q + Vector2(0, e.y * 16)]), Color(TX, .75), 1.5, true)
	if dead or t.is_empty() or now_.get("i", -1) != t.i: return
	if t.get("l", 0) >= 4 and int(main.net.design_of(int(t.i)).get("k", 2)) < 2: fit_txt(zp + Vector2(8, w - 9), RefitUI.title(main.net.design_of(int(t.i)).opt), w - 16, CY, 12)          # a component lock reads the refit
	var y := zp.y + w
	if not t.has("pos"): put(font, Vector2(zp.x, y + 26), "거리 미상", Color(TX, .5), 14); return
	var far: bool = t.pos.length() > main.net.design.get("reach", 1e9); var ds := km(t.pos.length()); var dw := put(num, Vector2(zp.x, y + 30), ds.get_slice(" ", 0), OR if far else TX, 28); put(font, Vector2(zp.x + dw + 5, y + 30), ds.get_slice(" ", 1) + ("   함포 사거리 밖" if far else ""), Color(OR if far else TX, .7), 12)
	put(font, Vector2(zp.x + w, y + 20), "해법 %d%%" % (t.sol * 100), Color(TX, .7), 12, 2); if t.pq > 0: put(font, Vector2(zp.x + w, y + 36), "부위 %d%%" % (t.pq * 100), Color(TX, .7), 12, 2)
	gauge(Vector2(zp.x, y + 44), w, t.sol, OR if t.l >= 3 else CY)

func _own(st: Dictionary, m: Dictionary) -> void:
	var s := size; scope(st, m); dangers(st, m); blows()
	if tui: tui.logs()
	else:
		var y := 282.; var L: Array = main.logs.slice(-7)
		for l in L:
			var age: float = Net.now() - l[2]; if age > 8: continue
			var e := 1. - pow(1. - clampf(age * 5., 0, 1), 3.); draw_rect(Rect2(26, y - 12, 2, 15), Color(l[1], minf(1, 8 - age))); txt(Vector2(36 - 18 * (1. - e), y), l[0], Color(Color(l[1]).lerp(TX, .35), minf(1, 8 - age) * e * (.95 if age < 3 else .7)), 13); y += 20
	var big := ""; var bc := RD
	if m.alive and m.get("fuse", 0) > 0: big = "보조 원자로 폭발 %.1f초: Backspace로 떼어 내세요" % m.fuse
	elif not m.alive: big = "함선 상실. 아무 조작 키나 누르면 %s" % ("마지막 항구에서 재시작" if st.has("nav") else "재출격") if m.dead > 5 else "함선 상실"
	elif m.get("wt", 0) > 0: big = "워프 충전 %.1f   %s" % [m.wt, "→ %s 곁" % main.net.names.get(int(m.wto), "표적") if m.wto >= 0 else "→ 시선 방향"]; bc = Color(.65, .72, 1)
	elif m.hot: big = "과열 %d%%: 무기 정지" % (m.heat * 100)
	elif m.debt > .85: big = "관성 부채 %d%%: 2번으로 끄세요" % (m.debt * 100)
	elif m.spool > 0: big = "주포 충전 %.1f" % m.spool; bc = Color(.6, .82, 1)
	elif m.dark > 0: big = "정전 %.1f" % m.dark
	var F: Array = m.get("flt", []); var fy := maxf(s.y * .2, 66. + (66. if st.has("nav") else 0.) + 66 * mini(3, m.dgr.size())) + (26 if big else 0)
	for f in F if m.alive else []: put(font, Vector2(cx, fy), "%s: %s" % [Decks.FAULT[int(f[0])][1], "%d초 뒤 탄약 유폭" % maxi(0, ceili(40. - f[2])) if int(f[0]) == 3 else Decks.FAULT[int(f[0])][2]], Color(1, .45, .3) if int(f[0]) == 3 else Color(1, .72, .38), 14, 1); fy += 19
	if main.blind(): put(font, Vector2(cx, fy), ("센서 꺼짐" if main.eyes_off() else "센서 상실") + ": 육안 30 km", Color(1, .45, .3), 14, 1); fy += 19
	if big: put(head, Vector2(cx, maxf(s.y * .2, 66. + (66. if st.has("nav") else 0.) + 66 * mini(3, m.dgr.size()))), big, bc, 18 if Gfx.touch and s.y < 560 else 25, 1)

func _band(p: Vector2, D: float, cl: float) -> void:
	## is the target where the main weapon works best, and if not, when will it be
	var B: Array = main.net.design.get("band", [0, 0]); if B[1] <= 0: return
	if D >= B[0] and D <= B[1]: draw_arc(p, 25, 0, TAU, 40, Color(CY, .5), 1.5, true); txt(p + Vector2(25, 30), "알맞은 거리", CY, 12); return
	var left: float = D - B[1] if D > B[1] else B[0] - D; var v := cl if D > B[1] else -cl
	txt(p + Vector2(25, 30), "알맞은 거리까지 %s" % (km(left) + ("   %d초" % ceili(left / v) if v > 20 and left / v < 600 else "   멀어지는 중" if v < -20 else "")), OR, 13)

func blows() -> void:
	## where the shots that hit us came from: an arc near the middle of the picture, or a ring on the spot itself, and a line on the radar picture
	for q in main.struck:
		var age: float = Net.now() - q[1]; if age > 6.: continue
		var c := Color(RD, (1. - age / 6.) * (.6 + .4 * q[2])); var p := at(q[0] * 1e5); var m_: float = minf(size.x, size.y)
		if p[1] and Rect2(Vector2(60, 60), size - Vector2(120, 120)).has_point(p[0]): draw_arc(p[0], 20 + 10 * exp(-age * 5.), 0, TAU, 40, c, 2.5, true); mid(p[0] + Vector2(0, 42), "발사 거리", c, 12)
		else:
			var l: Vector3 = main.cam.basis.inverse() * q[0]; var a := Vector2(l.x, -l.y).angle(); var o := size / 2; var r := m_ * .27; draw_arc(o, r, a - .16, a + .16, 24, c, 5., true)
			var u := Vector2.from_angle(a); var n := u.orthogonal() * 8; draw_colored_polygon(PackedVector2Array([o + u * (r + 20), o + u * (r + 7) + n, o + u * (r + 7) - n]), c)
		var g: Vector2 = plan(q[0]); if g.length() > .05: draw_line(sco + g.normalized() * 14, sco + g.normalized() * sR, c, 2.5, true)
func plan(d: Vector3) -> Vector2: var v := Net.s(d); var cy := cos(main.yaw); var sy := sin(main.yaw); return Vector2(v.x * sy - v.y * cy, -(v.x * cy + v.y * sy))          ## seen from above, the view upwards
func dangers(st: Dictionary, m: Dictionary) -> void:
	## what is about to hit us, how long is left, and what can be done about it
	for g in st.get("cr", []):                                # craft: hostile ones always, our own once they are too far to see
		var r_ := Net.g([g[1], g[2], g[3]]); var foe_: bool = int(g[10]) == 2; if not foe_ and r_.distance_to(main.cam.position) < 4000.: continue
		var q := at(r_ - main.cam.position); if not q[1] or not Rect2(Vector2.ZERO, size).has_point(q[0]): continue
		var p_: Vector2 = q[0]; draw_polyline(PackedVector2Array([p_ + Vector2(-5, 4), p_ + Vector2(0, -5), p_ + Vector2(5, 4)]), Color(RD, .9) if foe_ else Color(CY, .55), 1.5, true)
	var tech := big; var y := 26. + (66. if st.has("nav") else 0.); var L: Array = m.dgr.duplicate(); L.sort_custom(func(a, b): return a.t < b.t)
	for g in st.ms:
		if int(g[10]) != 2 or g[11] < 1: continue
		var q := at(Net.g([g[1], g[2], g[3]]) - main.cam.position); if not q[1] or not Rect2(Vector2.ZERO, size).grow(40).has_point(q[0]): continue
		draw_colored_polygon(PackedVector2Array([q[0] + Vector2(0, -7), q[0] + Vector2(6, 0), q[0] + Vector2(0, 7), q[0] + Vector2(-6, 0)]), Color(RD, .9)); txt(q[0] + Vector2(11, 5), "어뢰 " + km(Net.g([g[1], g[2], g[3]]).length()), RD, 12)
	for d in L.slice(0, 2 if tui else 3):
		var who: String = main.net.names.get(int(d.i), "미상 적"); var head_ := "%s 주포 충전" % who if d.k == 0 else "주포탄 접근" if d.k == 1 else "%s 돌격" % who if d.k == 3 else "어뢰 %d발 접근" % d.n; var tip := ""
		if d.k == 0 and d.m >= 0: head_ += "   목표: " + main.part_name(main.net.design.mods[int(d.m)])
		if d.k < 2:
			if not tech or not main.net.has("field"): tip = "왜곡장 자동. X 최대 추력으로 회피" if main.net.has("field") and m.col <= 0 else "4 허상, X 최대 추력으로 회피" if main.net.has("phantom") and m.pcd <= 0 else "X 최대 추력으로 회피, 또는 F1로 지정해 선제 사격"
			elif m.fld > .85: tip = "왜곡장 준비. 한 발 방어"
			elif m.field: tip = "왜곡장 올리는 중 %d%%" % (m.fld * 100)
			elif m.col > 0: tip = "왜곡장 재가동 %d초   4 허상" % ceili(m.col)
			elif d.t < 6.5: tip = "지금 1 왜곡장!"
			else: tip = "F1 지정 후 사격   4 허상   1 왜곡장"
		elif d.k == 3: tip = "들이받으려 한다. X 최대 추력으로 옆으로 비켜라"
		else: tip = "   ".join((["5 예측핵: 요격 거리 증가"] if main.net.has("oracle") else []) + (["4 허상: 유인"] if main.net.has("phantom") else []) + (["7 전파 방해"] if main.net.has("jam") else []) + (["왜곡장 자동 방어"] if main.net.has("field") else [])) if tech and (main.net.has("oracle") or main.net.has("phantom") or main.net.has("jam") or main.net.has("field")) else "M 요격은 자동. 어뢰 반대쪽으로 X 최대 추력"
		var hot := .75 + .25 * sin(Net.now() * (16 if d.t < 4 else 7)); var r := Rect2(cx - cw / 2, y, cw, 58); var hc := RD if d.t < 8 else OR; shade(Rect2(r.position - Vector2(30, 6), r.size + Vector2(60, 12)), Vector2.UP, .9); Glyph.draw(self, "threat", r.position + Vector2(20, 26), 15 + 2 * hot, Color(hc, hot), 2.)
		fit_txt(r.position + Vector2(48, 24), head_, cw - 130, Color(1, .84, .80), 16); var sec := put(num, r.position + Vector2(cw - 22, 34), "%.1f" % d.t, Color(hc, .6 + .4 * hot), 32, 2); put(font, r.position + Vector2(cw - 18, 34), "초", Color(hc, .8), 12); if sec < 0: pass
		fit_txt(r.position + Vector2(48, 44), tip, cw - 150, Color(TX, .8), 13); draw_rect(Rect2(r.position + Vector2(0, 55), Vector2(cw, 2)), Color(1, 1, 1, .12)); var lw: float = cw * clampf(d.t / 14., 0, 1); draw_rect(Rect2(r.position + Vector2((cw - lw) / 2, 55), Vector2(lw, 2)), hc); y += 66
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

var span := 1e7; var span_to := 1e7                   ## how far the radar picture reaches: close in a fight, all of it when nobody is near
static func span_for(trk: Array, now: float) -> float:
	var near := INF
	for t in trk: if t.has("pos") and t.get("alive", 1) and not t.has("fr"): near = minf(near, t.pos.length())
	for s in [3e5, 1e6, 3e6]: if near < s * (1.2 if now <= s else .95): return s
	return 1e7
func scope(st: Dictionary, m: Dictionary) -> void:
	span_to = span_for(st.trk, span_to); span = exp(lerpf(log(span), log(span_to), 1. - exp(-get_process_delta_time() * 5.)))
	var o := sco; var R := sR; draw_circle(o, R + 9, Color(.006, .014, .02, .62), true, -1, true); var bz := (R + 7.) * 2. * 256. / 225.; draw_texture_rect(UiKit.pic("bezel"), Rect2(o - Vector2(bz, bz) / 2., Vector2(bz, bz)), false); var r := func(d): return R * minf(1, log(1 + d / 1000) / log(1 + span / 1000))
	draw_arc(o, R, 0, TAU, 64, Color(TX, .38), 1, true)
	for d in {3e5: [10, 50, 300], 1e6: [10, 100, 1000], 3e6: [30, 300, 3000], 1e7: [100, 1000, 10000]}[span_to]:
		var q: float = r.call(d * 1000.); if d * 1000. < span_to: draw_arc(o, q, 0, TAU, 64, Color(TX, .14), 1, true)
		put(num, o + Vector2(3, 13 - q), str(d) if d < 1000 else "%d,000" % (d / 1000), Color(TX, .4), 11)
	var B: Array = main.net.design.get("band", [0, 0])
	if B[1] > 0: var r0: float = r.call(B[0]); var r1: float = r.call(B[1]); draw_arc(o, (r0 + r1) / 2, 0, TAU, 72, Color(CY, .07), r1 - r0); draw_arc(o, r1, 0, TAU, 72, Color(CY, .4), 1.2, true)
	if main.blind(): mid(o + Vector2(0, R * .55), "육안", OR, 13); draw_arc(o, r.call(3e4), 0, TAU, 64, Color(OR, .6), 1.5, true)
	elif m.radar and m.dark <= 0: var a := fposmod(Net.now() * 1.1, TAU); for i in 14: draw_line(o, o + Vector2.from_angle(a - i * .025) * R, Color(.3, .62, .72, .4 * (1 - i / 14.)), 1.5, true)
	var cy := cos(main.yaw); var sy := sin(main.yaw); var to := func(d: Vector3): var v := Net.s(d); return Vector2(v.x * sy - v.y * cy, -(v.x * cy + v.y * sy))
	var bw: Vector2 = to.call(m.rot * Vector3.RIGHT).normalized(); draw_colored_polygon(PackedVector2Array([o + bw * 11, o - bw * 6 + bw.orthogonal() * 5, o - bw * 3, o - bw * 6 - bw.orthogonal() * 5]), TX)
	for t in st.trk:
		var c := GR if t.has("fr") else OR if t.i == m.tgt else CY
		if not t.has("pos"): var q: Vector2 = to.call(t.dir).normalized(); draw_dashed_line(o + q * 24, o + q * R, c, 1.3, 5)
		else: var l: float = t.pos.length(); var k: float = r.call(l) / l; var q: Vector2 = o + to.call(t.pos) * k; var h := Vector2(0, -t.pos.y * k); draw_line(q, q + h, Color(c, .6), 1); draw_circle(q + h, 4. if t.i == m.tgt else 3., c if t.get("alive", 1) else Color(DIM, .6), true, -1, true)
