class_name SwitchUI extends PanelContainer
## Every part of the ship that can be switched off, in groups: sensors, engines, thrusters, guns ... The server does it (`sw`); what is off stands in `me.off`.
const ORDER := ["sensor", "engine", "rcs", "turret", "spinal", "launcher", "pd", "bay", "reactor", "capacitor", "radiator", "coil", "ring", "foundry", "decoy", "oracle", "jammer"]
const WHY := {sensor = "모두 끄면 육안 30 km", engine = "주 추진", rcs = "선회, 횡이동. 남은 것으로 자동 조종", reactor = "전력 공급", capacitor = "주포·워프 전력 저장", radiator = "냉각", pd = "미사일·어뢰 요격"}
var main: Node3D; var hud: HudBase; var body := VBoxContainer.new(); var top := Label.new(); var sub := Label.new(); var rows := {}; var chips := {}; var made := -1; var ask := {}; var seen := -1.

func setup(m: Node3D, h: HudBase, plate: StyleBox) -> void:
	main = m; hud = h; visible = false; add_theme_stylebox_override("panel", plate); mouse_filter = MOUSE_FILTER_STOP; var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 6); add_child(v)
	var hb := HBoxContainer.new(); hb.add_theme_constant_override("separation", 8); v.add_child(hb); top.text = "장치"; top.add_theme_font_override("font", HudBase.letters(700)); top.add_theme_font_size_override("font_size", 26); top.size_flags_horizontal = SIZE_EXPAND_FILL; hb.add_child(top)
	var all := _button("모두 켜기"); all.pressed.connect(func(): put(chips.keys(), true)); hb.add_child(all)
	var x := _button("닫기" if Gfx.touch else "닫기  F2"); x.pressed.connect(close); hb.add_child(x); sub.add_theme_font_size_override("font_size", 14); v.add_child(sub)
	var sc := ScrollContainer.new(); sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; sc.size_flags_vertical = SIZE_EXPAND_FILL; v.add_child(sc); body.size_flags_horizontal = SIZE_EXPAND_FILL; body.add_theme_constant_override("separation", 6); sc.add_child(body)
func open() -> void:
	if main.st.is_empty() or not main.st.me.alive: return
	visible = true; made = -1; _show(); main.sfx.play("click"); hud.lift(); main.mouse()
func close() -> void: if visible: visible = false; hud.lift(); main.mouse()
func _process(_dt: float) -> void:
	if not visible: return
	if main.st.is_empty() or not main.st.me.alive: close(); return
	var s: Vector2 = hud.size; var z := Vector2(minf(680, s.x - 32), minf(680, s.y - 40)); custom_minimum_size = z; size = z; position = (s - z) / 2; _show()

func _button(t: String) -> Button: var b := Button.new(); b.text = t; b.focus_mode = FOCUS_NONE; b.mouse_filter = MOUSE_FILTER_PASS; return b
func is_on(i: int) -> bool:                          ## as asked for, until the server has had time to answer
	if ask.has(i): if Net.now() - ask[i][1] < 1.: return ask[i][0]
	return not off().any(func(k): return int(k) == i)
func off() -> Array: return main.net.last().me.get("off", [])
func put(ids: Array, on: bool) -> void:
	if ids.is_empty(): return
	main.net.send("sw %d %s" % [int(on), " ".join(ids.map(func(i): return str(i)))]); for i in ids: ask[i] = [on, Net.now()]
	main.sfx.play("click", 0, 1.1 if on else .8); seen = -1; _show()
static func spot(c: Array, all: Array) -> String:    ## where on the ship it sits; only the words that tell it from the others
	var t := ""; var W := [["앞", "뒤"], ["왼쪽", "오른쪽"], ["위", "아래"]]
	for k in [0, 2, 1]:
		var lo := INF; var hi := -INF
		for q in all: lo = minf(lo, q[k]); hi = maxf(hi, q[k])
		if hi - lo > 1. and absf(c[k] - (lo + hi) / 2.) > (hi - lo) * .12: t += (" " if t else "") + W[k][0 if c[k] > (lo + hi) / 2. else 1]
	return t if t else "가운데"
func _make(D: Array) -> void:
	for c in body.get_children(): c.queue_free()
	rows = {}; chips = {}; var by := {}
	for i in D.size(): if D[i].type in ORDER: by.get_or_add(D[i].type, []).append(i)
	for t in ORDER:
		if not by.has(t): continue
		var ids: Array = by[t]; var pc := PanelContainer.new(); var y := StyleBoxFlat.new(); y.bg_color = Color(1, 1, 1, .045); y.set_corner_radius_all(4); y.set_content_margin_all(10); pc.add_theme_stylebox_override("panel", y); pc.mouse_filter = MOUSE_FILTER_PASS; body.add_child(pc)
		var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 4); pc.add_child(v); var h := HBoxContainer.new(); v.add_child(h); var l := Label.new(); l.text = main.PART[t]; l.add_theme_font_override("font", HudBase.letters(600)); l.add_theme_font_size_override("font_size", 17); h.add_child(l)
		var n := Label.new(); n.add_theme_font_size_override("font_size", 14); n.size_flags_horizontal = SIZE_EXPAND_FILL; h.add_child(n); var b := _button("끄기"); b.custom_minimum_size.x = 92; h.add_child(b); rows[t] = [ids, n, b]
		b.pressed.connect(func(): put(ids, not ids.any(is_on)))
		if WHY.has(t): var w := Label.new(); w.text = WHY[t]; w.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; w.add_theme_font_size_override("font_size", 13); w.add_theme_color_override("font_color", HudBase.DIM.lightened(.35)); v.add_child(w)
		var f := HFlowContainer.new(); f.add_theme_constant_override("h_separation", 6); f.add_theme_constant_override("v_separation", 6); f.mouse_filter = MOUSE_FILTER_PASS; v.add_child(f); f.visible = ids.size() > 1; var used := {}; var at: Array = ids.map(func(i): return D[i].c)
		for i in ids:
			var nm: String = spot(D[i].c, at)
			used[nm] = used.get(nm, 0) + 1; var q := _button(nm if used[nm] == 1 else "%s %d" % [nm, used[nm]]); q.add_theme_font_size_override("font_size", 15 if Gfx.touch else 14); if Gfx.touch: q.custom_minimum_size.y = 40
			q.pressed.connect(func(): put([i], not is_on(i))); f.add_child(q); chips[i] = q
func _show() -> void:
	var D: Array = main.net.design.get("mods", []); var c: int = main.net.design.get("c", 0) * 1000 + D.size()
	if c != made: made = c; seen = -1; _make(D)
	if main.net.last().at == seen: return
	seen = main.net.last().at; var m: Dictionary = main.net.last().me; var gone := 0; var GR := HudBase.GR; var DM := HudBase.DIM.lightened(.3)
	for i in chips:
		var b: Button = chips[i]; var on := is_on(i); var dead: bool = m.mods[i][0] <= 0; var dark: bool = on and not dead and not m.mods[i][1] and not ask.has(i); b.disabled = dead; gone += int(not on)
		for k in ["font_color", "font_hover_color", "font_pressed_color"]: b.add_theme_color_override(k, HudBase.OR if dark else GR if on else DM)
		b.add_theme_color_override("font_disabled_color", Color(HudBase.RD, .7)); b.tooltip_text = "파괴됨" if dead else "전원 끊김" if dark else "켜짐" if on else "꺼짐"
		b.modulate.a = 1. if on or dead else .62
	for t in rows:
		var ids: Array = rows[t][0]; var ok := ids.filter(func(i): return m.mods[i][0] > 0); var on := ok.filter(is_on).size(); var n: Label = rows[t][1]; var broken := ids.size() - ok.size()
		n.text = "   %d / %d 켜짐%s" % [on, ids.size(), "   %d 파괴" % broken if broken else ""]; n.add_theme_color_override("font_color", GR if on == ids.size() else HudBase.OR if on else HudBase.RD); rows[t][2].text = "모두 끄기" if ids.any(is_on) and ids.size() > 1 else "끄기" if ids.any(is_on) else "켜기" if ids.size() == 1 else "모두 켜기"
	sub.text = "꺼진 장치 %d" % gone if gone else ""; sub.add_theme_color_override("font_color", HudBase.OR if gone else HudBase.CY)
