class_name TollUI extends PanelContainer
## Pirates across our way: what they want, and how long they will wait for an answer.
const SAYS := ["여기 우리 구역이야. 내고 가.", "좋은 배네. 그대로 타고 가고 싶지?", "길게 말 안 해. 돈 놓고 가.", "우리도 기름값은 벌어야지.", "총 쏘기 귀찮은데. 그냥 내.", "너 말고도 오늘 셋이 냈어."]
var main: Node3D; var hud: Hud; var said := Label.new(); var who := Label.new(); var pay := Button.new(); var no := Button.new(); var left := ProgressBar.new(); var sum := 0; var line := ""
func setup(m: Node3D, h: Hud, plate: StyleBox) -> void:
	main = m; hud = h; visible = false; add_theme_stylebox_override("panel", plate); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 8); add_child(v)
	who.add_theme_color_override("font_color", HudBase.OR); who.add_theme_font_override("font", HudBase.letters(600)); v.add_child(who); said.add_theme_font_size_override("font_size", 20); v.add_child(said)
	left.show_percentage = false; left.custom_minimum_size = Vector2(272 if Gfx.touch else 340, 18); left.max_value = 45.; var a := StyleBoxFlat.new(); a.bg_color = HudBase.OR; a.set_expand_margin_all(-6); left.add_theme_stylebox_override("fill", a); left.add_theme_stylebox_override("background", UiKit.box("trough", Vector4.ZERO)); v.add_child(left)
	var r := HBoxContainer.new(); r.add_theme_constant_override("separation", 8); v.add_child(r); for q in [[pay, 1], [no, 0]]: q[0].focus_mode = FOCUS_NONE; q[0].size_flags_horizontal = SIZE_EXPAND_FILL; q[0].add_theme_font_size_override("font_size", 17); q[0].custom_minimum_size.y = 42; q[0].pressed.connect(answer.bind(q[1])); r.add_child(q[0])
func answer(v: int) -> void: main.net.send("answer %d" % v); main.sfx.play("click")
func input(k: int) -> bool:
	if not visible or not k in [KEY_Y, KEY_N]: return false
	answer(int(k == KEY_Y)); return true
func _process(_dt: float) -> void:
	var v: Dictionary = main.st.get("nav", {}) if main.st.size() else {}; var on: bool = v.has("tl") and main.st.me.alive and not hud.sheet.visible and not main.photo
	if on and not visible: line = SAYS[randi() % SAYS.size()]; sum = 0
	visible = on; if not on: return
	left.value = float(v.tl[1])
	if sum != int(v.tl[0]):
		sum = int(v.tl[0]); var foe := ""; for t in main.st.trk: if t.has("n") and not t.has("fr"): foe = t.n; break
		if foe == "": for t in main.st.trk: if main.net.names.has(t.i) and not t.has("fr"): foe = main.net.names[t.i]; break
		who.text = foe if foe else "해적"; said.text = "「%s」" % line; pay.text = "%s cr 내기%s" % [NavUI.comma(sum), "" if Gfx.touch else "   Y"]; no.text = "거절" + ("" if Gfx.touch else "   N")
		var cr := int(hud.yard.data.cr) if hud.yard.ours() else sum; if cr < sum: pay.text = ("가진 돈과 예비 부품 다 주기" if cr > 0 else "예비 부품 다 주기") + ("" if Gfx.touch else "   Y")
	reset_size(); position = Vector2((maxf(hud.cx, hud.tui.gap(size.x)) if hud.tui else hud.size.x / 2.) - size.x / 2., hud.size.y * (.16 if hud.size.y > 560 else .2))
