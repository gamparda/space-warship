class_name SettingsUI extends PanelContainer
## Every setting on one sheet, from the start screen and from the menu of the game. Takes effect at once.
var main: Node3D; var hud: Control; var body := VBoxContainer.new(); var tabs := {}; var heads := {}; var show_: Array[Callable] = []; signal shut
func setup(m: Node3D, h: Control) -> void:
	main = m; hud = h; visible = false; add_theme_stylebox_override("panel", hud._plate()); mouse_filter = MOUSE_FILTER_STOP
	var all := VBoxContainer.new(); all.add_theme_constant_override("separation", 12); add_child(all); var top := HBoxContainer.new(); top.add_theme_constant_override("separation", 6); all.add_child(top); all.add_child(body)
	for n in ["조작", "화면", "소리"] + ([] if Gfx.touch else ["키"]):
		var b := Button.new(); b.text = n; b.toggle_mode = true; b.focus_mode = FOCUS_NONE; b.size_flags_horizontal = SIZE_EXPAND_FILL; b.add_theme_font_size_override("font_size", 17); top.add_child(b); heads[n] = b; b.pressed.connect(tab.bind(n))
		var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 9); body.add_child(v); tabs[n] = v
	var P: VBoxContainer = tabs["조작"]
	_slide(P, "시선 감도, 함선 안", "look_in", .1, 3., .05, _times); _slide(P, "시선 감도, 함선 밖", "look_out", .1, 3., .05, _times); _switch(P, "위아래 뒤집기", "invert")
	if not Gfx.touch: _switch(P, "함선 안에서 마우스 고정", "hold", func(): main.mouse(), "끄면 끌어서 시점 이동. Alt를 누르는 동안 해제"); _pick(P, "주포 발사 키", "fire", Opt.FIRE.map(func(q): return [q[0], q[1]]), func(): hud.keys())
	P = tabs["화면"]; hud._quality(P); _slide(P, "시야각, 함선 안", "fov", 55., 100., 1., func(x): return "%d°" % x)
	if not Gfx.touch:
		_slide(P, "해상도 배율", "scale", 0., 2., .25, func(x): return "자동" if x < .5 else "%d%%" % roundi(x * 100), _draw_)
		_pick(P, "안티에일리어싱", "aa", [[0, "자동"], [1, "끔"], [2, "약하게"], [3, "보통"], [4, "강하게"]], _draw_); _slide(P, "선명하게, 함선 안", "sharp", 0., 1., .05, _part, Opt.sharpen)
		_slide(P, "모션 블러", "blur", 0., 1., .05, _part, _draw_); _switch(P, "시점을 돌릴 때도 모션 블러", "blur_turn"); _switch(P, "안개와 빛줄기", "mist", func(): Gfx.apply(main), "화질이 높음일 때만 나옵니다")
		_switch(P, "전체 화면", "full", Opt.window, "F11로도 바꿉니다"); _switch(P, "수직 동기화", "vsync", Opt.window); _pick(P, "프레임 제한", "cap", [[0, "없음"], [60, "60"], [120, "120"], [144, "144"]], _draw_)
	_pick(P, "색약 보정", "sight", [[0, "끔"], [1, "적색"], [2, "녹색"], [3, "청색"]], func(): main.sight())
	_switch(P, "밝기에 눈 적응", "eye", Callable(), "밝은 별을 보면 화면이 어두워지고, 불이 꺼진 방에서는 서서히 밝아집니다")
	var sp := _box("프레임 표시"); sp.button_pressed = Gfx.show_speed; P.add_child(sp); sp.toggled.connect(func(on): Gfx.speedo(on); Gfx.apply(main))
	if not Gfx.touch: _switch(P, "비행 상세 기록", "log", func(): main.net.log_(), "배의 움직임과 자동조종의 판단을 파일로 남깁니다. 혼자 하는 게임에서만 됩니다.\n저장 폴더의 log 폴더. 최근 10개만 남습니다")
	P = tabs["소리"]; for q in [["전체", "vol"], ["효과음", "fx"], ["함선 안 소음", "hum"], ["음악", "music"]]: _slide(P, q[0], q[1], 0., 1., .05, _part, Opt.sound)
	_switch(P, "소리를 글로 표시", "captions", Callable(), "폭발음과 경보음을 화면 아래에 글로 적고, 들려온 방향을 표시합니다")
	if tabs.has("키"): _keys(tabs["키"])
	var low := HBoxContainer.new(); low.add_theme_constant_override("separation", 6); all.add_child(low)
	for q in [["처음 값으로", _reset], ["닫기", close]]: var b := Button.new(); b.text = q[0]; b.focus_mode = FOCUS_NONE; b.size_flags_horizontal = SIZE_EXPAND_FILL; low.add_child(b); b.pressed.connect(q[1])
	tab("조작")
static func _times(x: float) -> String: return "%.2f배" % x
static func _part(x: float) -> String: return "끔" if x < .005 else "%d%%" % roundi(x * 100)
func _draw_() -> void: Gfx.apply(main)
func tab(n: String) -> void:
	for k in tabs: tabs[k].visible = k == n; heads[k].set_pressed_no_signal(k == n)
	fit()
func fit() -> void:
	custom_minimum_size.x = minf(520., hud.size.x - 40.); reset_size(); position = ((hud.size - size) / 2).max(Vector2.ZERO)
func _process(_dt: float) -> void: if visible and absf(size.y - get_combined_minimum_size().y) > 1.: fit()          # wrapped lines know their height only once they are laid out
func open() -> void:
	for f in show_: f.call()
	visible = true; move_to_front(); fit(); hud.lift()
func close() -> void:
	for k in Opt.v: Opt.put(k, Opt.v[k])                       # the wheel moves a slider without a drag
	Keys.asking = Callable(); for f in keyb: f.call()
	visible = false; hud.lift(); shut.emit()
func _row(P: Control, t: String) -> HBoxContainer:
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 12); P.add_child(h); var l := Label.new(); l.text = t; l.custom_minimum_size.x = 170; l.add_theme_color_override("font_color", HudBase.TX); h.add_child(l); return h
func _slide(P: Control, t: String, k: String, a: float, b: float, by: float, say: Callable, then := Callable()) -> void:
	var h := _row(P, t); var s := HSlider.new(); s.min_value = a; s.max_value = b; s.step = by; s.focus_mode = FOCUS_NONE; s.size_flags_horizontal = SIZE_EXPAND_FILL; s.size_flags_vertical = SIZE_SHRINK_CENTER; s.custom_minimum_size.y = 34 if Gfx.touch else 22; h.add_child(s); var n := Label.new(); n.custom_minimum_size.x = 84; n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; n.add_theme_color_override("font_color", HudBase.CY); h.add_child(n)
	s.add_theme_stylebox_override("slider", UiKit.box("trough", Vector4(0, 8, 0, 8))); for q in ["grabber", "grabber_highlight", "grabber_disabled"]: s.add_theme_icon_override(q, UiKit.small("knob", 30 if Gfx.touch else 24))
	var on := StyleBoxFlat.new(); on.bg_color = Color(HudBase.CY, .75); on.content_margin_top = 2; on.content_margin_bottom = 2; on.expand_margin_left = -5; s.add_theme_stylebox_override("grabber_area", on); s.add_theme_stylebox_override("grabber_area_highlight", on)
	var see := func(): s.set_value_no_signal(Opt.v[k]); n.text = say.call(float(Opt.v[k]))
	s.set_meta("k", k); show_.append(see); see.call(); s.value_changed.connect(func(x): Opt.v[k] = x if k != "scale" or x >= .5 else 0.; n.text = say.call(x); if then.is_valid(): then.call()); s.drag_ended.connect(func(_c): Opt.put(k, Opt.v[k]))
func _box(t: String) -> CheckButton:
	var c := CheckButton.new(); c.text = t; c.focus_mode = FOCUS_NONE; for q in [["checked", "sw_on"], ["unchecked", "sw_off"]]: c.add_theme_icon_override(q[0], UiKit.small(q[1], 62 if Gfx.touch else 52))
	for q in ["normal", "hover", "pressed", "hover_pressed"]: c.add_theme_stylebox_override(q, StyleBoxEmpty.new())
	return c
func _switch(P: Control, t: String, k: String, then := Callable(), tip := "") -> void:
	var c := _box(t); c.tooltip_text = tip; P.add_child(c); c.set_meta("k", k); show_.append(func(): c.set_pressed_no_signal(Opt.v[k])); c.set_pressed_no_signal(Opt.v[k])
	c.toggled.connect(func(on): Opt.put(k, on); if then.is_valid(): then.call())
	if tip: var l := Label.new(); l.text = UiKit.words(tip); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.add_theme_font_size_override("font_size", 12); l.add_theme_color_override("font_color", HudBase.DIM.lightened(.25)); P.add_child(l)
func _pick(P: Control, t: String, k: String, L: Array, then := Callable()) -> void:
	var h := _row(P, t); var B: Array = []; var see := func(): for q in B: q[0].set_pressed_no_signal(q[1] == Opt.v[k])
	for q in L: var b := Button.new(); b.text = q[1]; b.toggle_mode = true; b.focus_mode = FOCUS_NONE; b.size_flags_horizontal = SIZE_EXPAND_FILL; b.add_theme_font_size_override("font_size", 13); h.add_child(b); B.append([b, q[0]]); b.pressed.connect(func(): Opt.put(k, q[0]); see.call(); if then.is_valid(): then.call())
	show_.append(see); see.call()
func _reset() -> void:
	for k in Opt.START: Opt.put(k, Opt.START[k])
	if Gfx.touch: Opt.put("sharp", 0.)
	Keys.load_({}); main.sight(); for f in keyb: f.call()
	Opt.sound(); Opt.sharpen(); Gfx.apply(main); hud.keys(); main.mouse()
	if not Opt.quiet() and not Gfx.touch: Opt.window()
	for f in show_: f.call()

var keyb: Array[Callable] = []; var tip_ := Label.new()
func _keys(P: VBoxContainer) -> void:                    ## one row for every order: press the button, then the key it shall have
	tip_.text = "버튼을 누른 다음 쓸 키를 누르세요. Esc는 취소입니다"; tip_.add_theme_font_size_override("font_size", 13); tip_.add_theme_color_override("font_color", HudBase.DIM.lightened(.3)); P.add_child(tip_)
	var sc := ScrollContainer.new(); sc.custom_minimum_size.y = 380; sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; P.add_child(sc); var v := VBoxContainer.new(); v.size_flags_horizontal = SIZE_EXPAND_FILL; v.add_theme_constant_override("separation", 4); sc.add_child(v)
	for g in Keys.LIST:
		var c := Label.new(); c.text = g; c.add_theme_color_override("font_color", HudBase.CY); v.add_child(c)
		for q in Keys.LIST[g]:
			var h := HBoxContainer.new(); v.add_child(h); var l := Label.new(); l.text = q[1]; l.size_flags_horizontal = SIZE_EXPAND_FILL; l.set_meta("raw", 1); h.add_child(l)
			var b := Button.new(); b.focus_mode = FOCUS_NONE; b.custom_minimum_size.x = 130; b.add_theme_font_size_override("font_size", 14); b.set_meta("raw", 1); b.set_meta("key", q[0]); h.add_child(b)
			var see := func(): b.text = Keys.say(Keys.real(q[0])); b.modulate = Color(1, .85, .55) if Keys.to.has(q[0]) else Color.WHITE
			keyb.append(see); see.call(); b.pressed.connect(_ask.bind(q[0], b))
func _ask(k: int, b: Button) -> void:
	for f in keyb: f.call()
	b.text = "키를 누르세요"; Keys.asking = func(p: int):
		var no := "" if p == KEY_ESCAPE else Keys.give(k, p); tip_.text = no if no else "버튼을 누른 다음 쓸 키를 누르세요. Esc는 취소입니다"; if no == "": Keys.keep()
		for f in keyb: f.call()
		hud.relabel()
