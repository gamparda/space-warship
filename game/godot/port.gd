class_name PortUI extends Control
## The other two pages of the dockyard: hulls for sale, and the market. All numbers are the server's.
const GOODS := ["식량", "의약품", "합금", "전자 부품", "헬륨-3"]
const ART := ["food", "meds", "alloy", "chips", "helium"]
const NO := {prize = "파는 곳이 없습니다", full = "화물칸이 꽉 찼습니다", poor = "잔액 부족", cargo = "화물이 다 안 들어갑니다", rank = "계급 부족", broken = "수리부터 해야 합니다", loose = "정박하고 오세요", nowhere = "정박하고 오세요"}
var yard: YardUI; var main: Node3D; var page := -1; var sel := 5; var goods := {}; var sig := ""; var body: Control; var list: VBoxContainer; var card: VBoxContainer; var table: VBoxContainer; var lots := 10; static var pics := {}

static func pic(k: int) -> Texture2D:
	if not pics.has(k): pics[k] = load("res://ui/yard_%s.png" % ("ca" if k == 0 else Fleet.TITLE[k]))
	return pics[k]
static func shot(k: int) -> Texture2D: return UiKit.pic("ship_" + Fleet.TITLE[k])
func setup(y: YardUI) -> void:
	yard = y; main = y.main; mouse_filter = MOUSE_FILTER_IGNORE; visible = false
	main.net.market.connect(func(d): goods = d; sig = "")
func show_(p: int) -> void:
	page = p; visible = p > 0; sig = ""; for c in get_children(): c.queue_free()
	body = null; if p == 1: sel = int(yard.data.get("k", 5)); _shop()
	elif p == 2: main.net.send("market"); _market()
func big() -> float: return clampf(size.x / 1250., .82, 1.4)
func _label(t: String, sz: float, c := HudBase.TX, w := 400) -> Label:
	var l := Label.new(); l.text = t; l.add_theme_font_override("font", HudBase.letters(w)); l.add_theme_font_size_override("font_size", int(sz * big())); l.add_theme_color_override("font_color", c); l.mouse_filter = MOUSE_FILTER_PASS; return l
func _button(t: String, sz := 15.) -> Button: var b := Button.new(); b.text = t; b.focus_mode = FOCUS_NONE; b.mouse_filter = MOUSE_FILTER_PASS; b.add_theme_font_size_override("font_size", int(sz * big())); return b
func _scroll() -> ScrollContainer: var s := ScrollContainer.new(); s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; s.size_flags_vertical = SIZE_EXPAND_FILL; return s
func _process(_dt: float) -> void:
	if not visible or body == null or yard.data.is_empty(): return
	body.position = Vector2.ZERO; body.size = size; if page == 1: (body.get_child(0) as Control).custom_minimum_size.x = 400 * big() if size.x > 1000 else size.x * .42      # opened straight on this page there is no size yet
	var s := "%d %d %s %s %s" % [page, sel, hash(yard.data), hash(goods), size]; if s == sig: return
	sig = s; if page == 1: _fill_shop()
	else: _fill_market()

# ------------------------------------------------------------------ hulls
func _with(k: int) -> bool: return yard.data.mate.any(func(x): return int(x) == k)
func _shop() -> void:
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", int(28 * big())); body = h; add_child(h); var s := _scroll(); s.custom_minimum_size.x = 400 * big() if size.x > 1000 else size.x * .42; h.add_child(s); list = VBoxContainer.new(); list.size_flags_horizontal = SIZE_EXPAND_FILL; list.add_theme_constant_override("separation", 4); s.add_child(list)
	var t := _scroll(); t.size_flags_horizontal = SIZE_EXPAND_FILL; h.add_child(t); card = VBoxContainer.new(); card.size_flags_horizontal = SIZE_EXPAND_FILL; card.add_theme_constant_override("separation", int(10 * big())); t.add_child(card)
func _fill_shop() -> void:
	for c in list.get_children() + card.get_children(): c.queue_free()
	var H: Array = yard.data.H; var here := int(yard.data.k); var rank: int = main.hud.quests.rank; var cr := int(yard.data.cr)
	for k in Fleet.ORDER:
		var e: Array = H[k]; var b := Button.new(); b.focus_mode = FOCUS_NONE; b.mouse_filter = MOUSE_FILTER_PASS; b.toggle_mode = true; b.set_pressed_no_signal(k == sel); b.custom_minimum_size.y = clampf((size.y - 44.) / 11., 42. * big(), 62. * big()); b.set_meta("k", k); for q in [["normal", "_mine" if k == here else ""], ["hover", "_mine" if k == here else "_hot"], ["pressed", "_on"], ["hover_pressed", "_on"]]: b.add_theme_stylebox_override(q[0], UiKit.row(q[1], Vector4(18, 4, 14, 4)))
		list.add_child(b); b.pressed.connect(func(): sel = k; sig = ""; main.sfx.play("click", -8))
		var r := HBoxContainer.new(); r.mouse_filter = MOUSE_FILTER_IGNORE; r.set_anchors_and_offsets_preset(PRESET_FULL_RECT); r.offset_left = 18; r.offset_right = -16; r.add_theme_constant_override("separation", 12); b.add_child(r)
		r.add_child(UiKit.picture(shot(k), Vector2(104, 44) * big()))
		var n := _label(Fleet.NAME[k], 16, HudBase.TX, 600); n.size_flags_horizontal = SIZE_EXPAND_FILL; n.mouse_filter = MOUSE_FILTER_IGNORE; r.add_child(n)
		var ok: bool = rank >= int(e[2]) and cr >= int(e[1]); var p := _label("타는 중" if k == here else "파손" if e[5] else "호위 중" if _with(k) else "보유" if e[3] else "비매품" if k == Fleet.WON else NavUI.comma(e[1]), 15, HudBase.OR if k == here else HudBase.RD.lightened(.15) if e[5] else HudBase.GR if _with(k) else HudBase.TX if e[3] else YardUI.GN if ok and k != Fleet.WON else HudBase.DIM.lightened(.2), 500); p.mouse_filter = MOUSE_FILTER_IGNORE; r.add_child(p)
	var e: Array = H[sel]; var s: Dictionary = e[4]; var o: Dictionary = yard.data.s
	var bay := PanelContainer.new(); bay.add_theme_stylebox_override("panel", UiKit.box("box", Vector4(24, 20, 24, 20))); bay.mouse_filter = MOUSE_FILTER_PASS; card.add_child(bay); bay.add_child(UiKit.picture(shot(sel), Vector2(0, clampf(size.y * .42, 110., 420.))))
	var top := HBoxContainer.new(); top.add_theme_constant_override("separation", 14); card.add_child(top); top.add_child(_label(Fleet.NAME[sel], 28, HudBase.TX, 700)); var by := _label("%s · %s" % [Fleet.YARD[sel], Fleet.size(sel)], 15, HudBase.DIM.lightened(.2)); by.size_flags_horizontal = SIZE_EXPAND_FILL; by.size_flags_vertical = SIZE_SHRINK_END; top.add_child(by)
	var poor := int(e[1]) - cr; var b := _button("타는 중" if sel == here else "갈아타기" if e[3] else "뺏어야 얻음" if sel == Fleet.WON else "%s부터" % MissionUI.RANK[int(e[2])] if rank < int(e[2]) else "%s cr 부족" % NavUI.comma(poor) if poor > 0 else "구입   %s" % NavUI.comma(e[1]), 17); b.name = "Buy"; b.disabled = sel == here or e[5] > 0 or not e[3] and (sel == Fleet.WON or rank < int(e[2]) or poor > 0); b.custom_minimum_size = Vector2(190, 44) * big(); b.pressed.connect(func(): main.net.send("hull %d" % sel); main.sfx.play("lock", 0, .8)); var act := top
	if size.x <= 1000: act = HBoxContainer.new(); act.add_theme_constant_override("separation", 10); card.add_child(act)      # a phone: the buttons on a line of their own
	act.add_child(b)
	if not b.disabled: UiKit.go(b)
	if e[3] and sel != here:                                 # one we own can come along, flown by its first officer
		var ours := _with(sel); var m := _button("수리   %s" % NavUI.comma(e[5]) if e[5] else "호위 해제" if ours else "호위로 동행", 17); m.name = "Mate"; m.custom_minimum_size = Vector2(170, 44) * big(); m.disabled = e[5] > cr; act.add_child(m); act.move_child(m, b.get_index())
		m.pressed.connect(func(): main.net.send("mend %d" % sel if e[5] else "mate %d%s" % [sel, " 0" if ours else ""]); main.sfx.play("lock", 0, .8))
		if e[5]: UiKit.go(m)
		card.add_child(_label("격침당해 예인됨. 수리해야 다시 쓸 수 있습니다" if e[5] else "부함장이 몰고 따라옵니다. 항행과 도약도 함께. 수입의 20%는 그쪽 몫" + (". 두 척까지" if int(yard.data.get("wings", 1)) > 1 else ""), 14, HudBase.RD.lightened(.15) if e[5] else HudBase.GR if ours else HudBase.DIM.lightened(.3)))
	card.add_child(_label(Fleet.ROLE[sel], 16, HudBase.CY, 500)); var tip := _label(UiKit.words(Fleet.TIP[sel]), 15, HudBase.DIM.lightened(.4)); tip.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; card.add_child(tip)
	var g := GridContainer.new(); g.columns = 5 if size.x > 1000 else 3; g.add_theme_constant_override("h_separation", int(34 * big())); g.add_theme_constant_override("v_separation", int(8 * big())); var tray := PanelContainer.new(); tray.add_theme_stylebox_override("panel", UiKit.box("box", Vector4(26, 20, 26, 20))); tray.mouse_filter = MOUSE_FILTER_PASS; card.add_child(tray); tray.add_child(g)
	for q in [["가속", "g", "%.1f g", 1], ["선회 90°", "turn", "%.0f초", -1], ["무게", "mass", "%s t", 0], ["포탑", "tur", "%d문", 1], ["레이저", "pd", "%d문", 1], ["미사일", "mis", "%d발", 1], ["락온", "locks", "%d척", 1], ["화물", "hold", "%d t", 1], ["탐지", "hear", "%.1f배", 1], ["인양 수입", "sal", "%.1f배", 1], ["탐사 수입", "sur", "%.1f배", 1], ["접기 반동", "fold", "%.1f배", -1]]:
		var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 0); v.mouse_filter = MOUSE_FILTER_PASS; g.add_child(v); v.add_child(_label(q[0], 13, HudBase.DIM.lightened(.15))); var d: float = (float(s[q[1]]) - float(o[q[1]])) * q[3]; var z: String = q[2] % (NavUI.comma(float(s.mass) * 1000.) if q[1] == "mass" else s[q[1]]); v.add_child(_label(z, 18, HudBase.TX if sel == here or q[3] == 0 or z == q[2] % o[q[1]] else YardUI.GN if d > 0 else HudBase.RD.lightened(.15), 500))

# ------------------------------------------------------------------ goods
func _market() -> void:
	var s := _scroll(); body = s; add_child(s); table = VBoxContainer.new(); table.size_flags_horizontal = SIZE_EXPAND_FILL; table.add_theme_constant_override("separation", int(8 * big())); s.add_child(table)
func _fill_market() -> void:
	for c in table.get_children(): c.queue_free()
	if goods.is_empty(): return
	var have := 0; for l in goods.L: have += int(l[2])
	var cap := int(goods.cap); var hb: int = main.st.get("nav", {}).get("hb", -1); var top := HBoxContainer.new(); table.add_child(top); var a := _label("%s 시세" % main.hud.nav.sys().sites[hb].name if hb >= 0 else "시세", 20, HudBase.TX, 700); a.size_flags_horizontal = SIZE_EXPAND_FILL; top.add_child(a); top.add_child(_label("화물칸  %d / %d t" % [have, cap], 17, HudBase.OR if have >= cap else HudBase.CY, 600))
	for g in GOODS.size():
		var l: Array = goods.L[g].map(func(x): return int(x)); var pc := PanelContainer.new(); pc.add_theme_stylebox_override("panel", UiKit.row("_mine" if l[2] else "", Vector4(20, 7, 16, 7) * big())); pc.mouse_filter = MOUSE_FILTER_PASS; table.add_child(pc)
		var r := HBoxContainer.new(); r.add_theme_constant_override("separation", int((18 if size.x > 1000 else 6) * big())); pc.add_child(r); r.add_child(UiKit.picture(UiKit.pic("cargo_" + ART[g]), Vector2(100, 66) * (big() if size.x > 1000 else .8))); var n := VBoxContainer.new(); n.size_flags_horizontal = SIZE_EXPAND_FILL; n.size_flags_vertical = SIZE_SHRINK_CENTER; n.add_theme_constant_override("separation", 0); r.add_child(n); n.add_child(_label(GOODS[g], 18, HudBase.TX, 600))
		n.add_child(_label("%s에서 %d" % [Space.systems[l[4]].name, l[5]] if l[4] >= 0 else "다른 곳 시세 모름", 13, YardUI.GN if l[4] >= 0 and l[5] > l[0] else HudBase.DIM.lightened(.25)))
		for q in ([["살 때", str(l[0]), HudBase.TX], ["팔 때", str(l[1]), HudBase.TX if not l[2] else YardUI.GN if l[1] * l[2] > l[3] else HudBase.RD.lightened(.15)], ["보유", "%d t" % l[2], HudBase.TX if l[2] else HudBase.DIM], ["산 값", "%.0f" % (float(l[3]) / l[2]) if l[2] else "-", HudBase.DIM.lightened(.3)]]).slice(0, 4 if size.x > 1000 else 3):
			var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 0); v.custom_minimum_size.x = 62 * big() if size.x > 1000 else 50.; v.size_flags_vertical = SIZE_SHRINK_CENTER; r.add_child(v); v.add_child(_label(q[0], 13, HudBase.DIM.lightened(.15))); v.add_child(_label(q[1], 18, q[2], 500))
		for q in [["10 t 사기", "tbuy", 10], ["가득 사기", "tbuy", 9999], ["10 t 팔기", "tsell", 10], ["모두 팔기", "tsell", 9999]]:
			var b := _button(q[0]); b.set_meta("q", "%s %d" % [q[1], g] + (" all" if q[2] > 10 else "")); b.size_flags_vertical = SIZE_SHRINK_CENTER; b.disabled = (l[2] == 0) if q[1] == "tsell" else have >= cap or int(goods.cr) < l[0]; b.pressed.connect(func(): main.net.send("%s %d %d" % [q[1], g, q[2]]); main.sfx.play("click", 0, 1.1)); r.add_child(b)
	var w := _label("시세는 매일 변동. 배를 잃으면 화물도 상실", 13, HudBase.DIM.lightened(.25)); table.add_child(w)
