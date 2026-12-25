class_name RefitUI extends Control
## The dry dock: four slots, four choices each (the 8 km ship fits two per slot), the ship turning in the middle and what every choice costs.
signal launch
signal back
const SLOT := ["주무장", "방어", "기관", "전자"]
const NAME := [["중심축 주포", "어뢰", "포격", "저격 주포"], ["경량 선체", "중장갑", "요격 레이저", "소형 왜곡장"], ["표준 기관", "고출력 엔진", "대형 방열판", "보조 원자로"], ["정밀 조준기", "다중 락온", "소형 허상", "예측핵"]]
const GAIN := [["한 방. 70 km 안쪽 결투용", "대형 어뢰 4발. 45 km 안쪽", "포탑 8문 상시 사격", "초고속 한 발"],
	["가볍고 빠름", "측면 장갑 한 겹 추가", "레이저 16문, 요격 거리 13 km", "주포탄 자동 굴절"],
	["발열 적음, 고장 적음", "추력 1.4배, 회전력 1.5배", "냉각 1.8배", "전력 1.5배"],
	["회피하는 적 조준", "동시 락온 4척", "적 조준 절반", "적 기동 예측"]]
const COST := [["발사 후 정전 6초, 뱃머리 조준", "주포 없음, 무거움, 어뢰통 유폭", "주포 없음, 전력 소모 큼", "충전 5초, 정전 12초, 옆의 충전통이 약점"],
	["얇은 장갑", "무게 +32%", "포탄은 못 막음", "켜지면 내 포도 막힘"],
	["추력 보통", "발열 3배, 파손 시 진로 이탈", "피탄 면적 큼", "파손 3초 뒤 폭발 (E 투기)"],
	["락온 1척", "레이더 전력 증가", "축전기 30%, 재충전 3분", "전력 12% 상시"]]
const PRESET := [["결투함", [0, 1, 0, 3]], ["어뢰 돌격함", [1, 0, 1, 0]], ["포격함", [2, 2, 3, 1]], ["저격함", [3, 1, 3, 2]]]
const BNAME := [["중심축 주포", "포탑 갑판", "미사일 갑판", "공성 어뢰"], ["왜곡장", "중장갑", "요격 레이저 군", "나노 재건"], ["워프 고리", "관성 저장", "보조 원자로", "대형 방열판"], ["24척 락온", "허상 함대", "예측핵", "전파 방해"]]
const BGAIN := [["대형함 관통", "포탑이 8문에서 16문으로", "미사일 48발씩 960발", "4발, 폭발 반경 4 km"],
	["주포탄 굴절, 어뢰 분산", "장갑 3배, 선체 강화", "레이저 44문, 요격 거리 22 km", "자가 복구"],
	["최대 600 km 도약", "급선회", "전력 1.5배", "냉각 2배"],
	["동시 락온 24척, 2배 속도", "가짜 3척, 적 락온 해제", "적 기동·탄착 예측", "적 락온 지연, 부위 락온 차단"]]
const BCOST := [["발사 후 정전, 뱃머리 조준", "전력·탄약 소모 큼", "요격 레이저에 약함", "느림, 어뢰통 유폭"],
	["켜지면 내 포도 막힘", "최대 중량", "포탄은 못 막음", "열·재료 소모"],
	["축전기 60%, 열 30%", "부채만큼 열", "파손 시 폭발 (E 투기)", "피탄 면적 큼"],
	["레이더 전력 증가", "축전기 30%, 재충전 150초", "전력 12% 상시", "전력 10%, 내 방향 노출"]]
const BPRESET := [["원형함", []], ["함대 사냥", [1, 2, 2, 3, 1, 3, 0, 1]], ["공성함", [0, 3, 1, 3, 0, 2, 2, 3]], ["돌격함", [1, 3, 0, 1, 0, 1, 1, 3]], ["요새", [1, 2, 0, 3, 2, 3, 0, 2]]]
var kind := 0; var hrow := HBoxContainer.new(); var opts: Array = []; var bopt: Array = []; var head := Label.new(); var prow := HFlowContainer.new()
var opt: Array = [0, 0, 0, 0]; var cur := {}; var old := {}; var main: Node3D; var btn := []; var pre := []; var hint := Label.new(); var hov := []; var go := Button.new(); var col := VBoxContainer.new()

static func title(o: Array) -> String:                     ## what the other captain can read at a component lock
	if o.is_empty(): return "원형함"
	var p := PackedStringArray(); for i in o.size(): p.append(BNAME[i / 2][int(o[i])] if o.size() == 8 else NAME[i][int(o[i])])
	return " · ".join(p)

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; load_choice()
	col.add_theme_constant_override("separation", 6); add_child(col); head.add_theme_font_size_override("font_size", 28 if wide() else 20); head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; head.size_flags_horizontal = SIZE_EXPAND_FILL
	if Gfx.touch and not wide(): col.add_theme_constant_override("separation", 3)
	hrow.custom_minimum_size.x = 398 if wide() else 410; col.add_child(hrow)
	for d in [-1, 1]:                                          # the ship was picked on the page before: here only the next one and the one before it
		var b := Button.new(); b.text = "이전" if d < 0 else "다음"; hrow.add_child(b); b.pressed.connect(func(): var k: int = Hud.KIND[posmod(Hud.KIND.find(kind) + d, Hud.KIND.size())]; open(k); if not main.started: main.hud.choose_hull(k))
		if d < 0: hrow.add_child(head)
	prow.custom_minimum_size.x = 398 if wide() else 410; col.add_child(prow)
	for g in 4:
		var l := Label.new(); l.text = SLOT[g]; l.add_theme_font_size_override("font_size", 17 if wide() else 13); l.add_theme_color_override("font_color", Hud.CY); col.add_child(l); var gr := GridContainer.new(); gr.columns = 2 if wide() else 4; gr.add_theme_constant_override("h_separation", 6); gr.add_theme_constant_override("v_separation", 6); col.add_child(gr); opts.append_array([l, gr]); btn.append([])
		for k in 4:
			var b := Button.new(); b.text = NAME[g][k]; b.toggle_mode = true; b.custom_minimum_size = Vector2(196, 36) if wide() else Vector2(98, 38); b.add_theme_font_size_override("font_size", (16 if Gfx.touch else 14) if wide() else 12); gr.add_child(b); btn[g].append(b)
			b.pressed.connect(_click.bind(g, k)); b.mouse_entered.connect(func(): hov = [g, k]); b.mouse_exited.connect(func(): hov = [])
	var r := HBoxContainer.new(); col.add_child(r); go.text = "출격"; go.add_theme_font_size_override("font_size", 20); go.size_flags_horizontal = SIZE_EXPAND_FILL; r.add_child(go); go.pressed.connect(func(): launch.emit())
	var bk := Button.new(); bk.text = "뒤로"; r.add_child(bk); bk.pressed.connect(func(): back.emit()); visible = false

func wide() -> bool: return not Gfx.touch or get_viewport_rect().size.y > 620          # a phone lying on its side is not high enough for two columns
func now() -> Array: return bopt if kind == 1 else opt if kind == 0 else []
func open(k := 0) -> void:
	kind = k; visible = true; go.text = "이대로 개조" if main.started else "출격"; if main.started: var o: Array = main.net.design.get("opt", []); if k == 1 and ShipView.kind_of(main.net.design) == 1: bopt = o.map(func(x): return int(x))
	if main.started and k == 0 and main.net.design.get("opt", []).size() == 4: opt = main.net.design.opt.map(func(x): return int(x))
	cur = {}; old = {}; head.text = Fleet.NAME[kind]
	for v in opts + [prow]: v.visible = k < 2
	for c in prow.get_children(): c.free()
	pre.clear(); var pl := Label.new(); pl.text = "추천"; pl.add_theme_color_override("font_color", Hud.DIM.lightened(.3)); prow.add_child(pl)
	for p in (BPRESET if kind == 1 else PRESET): var b := Button.new(); b.text = p[0]; b.toggle_mode = true; b.pressed.connect(func(): choose(p[1].duplicate())); prow.add_child(b); pre.append(b)
	for g in 4: for i in 4: btn[g][i].text = (BNAME if kind == 1 else NAME)[g][i]
	if k > 1: _escort(); return
	choose(now())
func _escort() -> void:                                         ## nothing to choose on these two: only what they can do
	sorry = ""; wish = []; var d := Net.prototype(kind); if d.is_empty(): return
	cur = d.stat; if not main.started: main.show_refit(d)
var last_in := [1, 1, 1, 1]                                     # which of the two in a slot was fitted last
func _click(g: int, k: int) -> void:
	var o := now().duplicate()
	if kind != 1: o[g] = k; choose(o); return
	if o.is_empty(): o = [1, 2, 2, 3, 1, 3, 0, 1]                 # leaving the prototype: start from a sound ship, with this choice in it
	var at := g * 2; if int(o[at]) == k or int(o[at + 1]) == k: last_in[g] = k; choose(o); return          # pressed again: this is the one to keep
	var newer: int = last_in[g]; var keep := newer if newer in [int(o[at]), int(o[at + 1])] else int(o[at]); o[at] = mini(keep, k); o[at + 1] = maxi(keep, k); last_in[g] = k; choose(o)
func load_choice() -> void:
	if OS.get_cmdline_user_args().size(): return          # tests neither read nor change the captain's choice
	var c := ConfigFile.new(); if c.load("user://refit.cfg") != OK: return
	var o = c.get_value("cruiser", "opt", opt)
	if o is Array and o.size() == 4 and o.all(func(x): return x is int and x >= 0 and x < 4): opt = o
	o = c.get_value("titan", "opt", [])
	if o is Array and o.size() == 8 and o.all(func(x): return x is int and x >= 0 and x < 4) and range(4).all(func(g): return o[g * 2] < o[g * 2 + 1]): bopt = o

func choose(o: Array) -> void:
	_mark(o); var d := Net.refit_design(o) if o.size() else Net.prototype(); wish = o
	if d.is_empty() and Net.alone():
		var was := now(); var k0 := kind; _wear(o)
		main.net.look(o, func(m: Dictionary) -> void:
			if wish != o or kind != k0: return
			if m.is_empty(): _wear(was)
			_take(o, m))
		return
	_take(o, d)
func _wear(o: Array) -> void:
	if kind == 1: bopt = o
	else: opt = o
func _take(o: Array, d: Dictionary) -> void:
	if d.is_empty(): sorry = "서버 응답 없음. 계산 불가" if Net.alone() else "서버 없음. 개조 불가"
	else:
		sorry = ""
		if cur.size(): old = cur
		cur = d.stat; _wear(o)
		if not main.started: main.show_refit(d)
		if OS.get_cmdline_user_args().is_empty(): var c := ConfigFile.new(); c.set_value("cruiser", "opt", opt); c.set_value("titan", "opt", bopt); c.save("user://refit.cfg")
	_mark(now())
var wish: Array = []; var sorry := ""
func _mark(q: Array) -> void:                            ## the buttons follow the finger at once, the numbers come when they are worked out
	for g in 4: for k in 4: btn[g][k].set_pressed_no_signal(q.is_empty() or (int(q[g * 2]) == k or int(q[g * 2 + 1]) == k) if kind == 1 else int(q[g]) == k)
	for i in pre.size(): pre[i].set_pressed_no_signal((BPRESET if kind == 1 else PRESET)[i][1] == q)

func _process(_dt: float) -> void:
	if visible: col.reset_size(); col.position = Vector2(58 if wide() else 40, maxf(4, (size.y - col.size.y) / 2)); queue_redraw()

func warnings() -> Array:
	var w := []
	if sorry: w.append(sorry)
	if cur.is_empty(): return w
	if cur.need > cur.power + .05: w.append("전력 %.1f %s 부족. 포탑 연사 저하" % [(cur.need - cur.power) / (1000. if kind == 1 else 1.), "TW" if kind == 1 else "GW"])
	if cur.heat > cur.cool: w.append("최대 추력 사격 시 과열")
	if kind == 1:
		if bopt.size() and not 3 in [int(bopt[2]), int(bopt[3])] and not 1 in [int(bopt[2]), int(bopt[3])]: w.append("방어·복구 수단 없음")
		return w
	if kind > 1: return w
	if int(opt[0]) == 1 and int(opt[1]) == 1: w.append("무거움. 45 km 접근이 느림")
	return w

func _draw() -> void:
	var H: Hud = main.hud; var s := size; var lh := minf(s.y - 8., col.size.y + 76.); UiKit.plate(self, Rect2(col.position.x - 36, (s.y - lh) / 2., col.size.x + 72, lh), "panel")
	if cur.is_empty():
		if sorry: _para(H, Vector2(s.x - 400, base() + 20), sorry, Hud.OR, 372.)
		return
	var slim := s.x - col.position.x - col.size.x < 450.          # a phone: the numbers get what the list leaves, with short bars and nothing that could be read elsewhere
	var w := 372. if not slim else s.x - col.position.x - col.size.x - 80.; var o := Vector2(s.x - w - 28 if not slim else s.x - w - 20, base() if not slim else 26.); var bx0 := 96. if not slim else 74.; var bl := 170. if not slim else maxf(30., w - bx0 - 84.); UiKit.plate(self, Rect2(o - Vector2(20, 18), Vector2(w + 40, 336 if not slim else 206)), "box")
	var bars := [["가속", "g", 4., "%.2f g"], ["회전", "turn", 0., "90° %d초"], ["전력", "pw", 2.6, ""], ["냉각", "ht", 3.2, ""], ["포탑 화력", "guns", 3200., "초당 %d"]] if kind == 1 else [["가속", "g", 16., "%.1f g"], ["회전", "turn", 0., "90° %d초"], ["전력", "pw", 4., ""], ["냉각", "ht", 3.2, ""], ["포탑 화력", "guns", 260., "초당 %d"]] if kind > 1 else [["가속", "g", 3., "%.2f g"], ["회전", "turn", 0., "90° %d초"], ["전력", "pw", 1.2, ""], ["냉각", "ht", 2.6, ""], ["포탑 화력", "guns", 260., "초당 %d"]]; var y := 34.
	for b in bars:
		var v := []
		for q in [cur, old]: v.append(0. if q.is_empty() else q.power / q.need if b[1] == "pw" else q.cool / q.heat if b[1] == "ht" else q[b[1]])
		var f := func(x: float) -> float: return clampf(((200. - x) / 110. if kind == 1 else (50. - x) / 28.) if b[1] == "turn" else x / b[2], 0, 1)
		var a: float = f.call(v[0]); var z: float = f.call(v[1]); var low: bool = b[1] in ["pw", "ht"] and v[0] < 1.; var c := Hud.OR if low else Hud.CY
		H_txt(H, o + Vector2(14, y), b[0], Hud.DIM.lightened(.3)); var at := o + Vector2(bx0, y - 11); UiKit.plate(self, Rect2(at - Vector2(5, 5), Vector2(bl + 10, 21)), "trough")
		if old.size(): draw_rect(Rect2(at, Vector2(bl * z, 11)), Color(1, 1, 1, .16))
		draw_rect(Rect2(at + Vector2(0, 2), Vector2(bl * a, 7)), c)
		if old.size() and absf(a - z) > .01: draw_rect(Rect2(at + Vector2(bl * minf(a, z), 2), Vector2(bl * absf(a - z), 7)), Hud.GR if a > z else Hud.RD)
		if b[1] in ["pw", "ht"]: draw_line(at + Vector2(bl / b[2], -2), at + Vector2(bl / b[2], 13), Color(1, 1, 1, .5), 1)          # enough for everything at once
		H_txt(H, o + Vector2(bx0 + bl + 10, y), "%d%%" % (v[0] * 100) if b[3] == "" else b[3] % v[0], c if low else Hud.TX); y += 34
	if slim:
		y = _para(H, o + Vector2(-8, 214), Fleet.ROLE[kind], Hud.TX, w + 16) + 6
		if warnings(): _para(H, o + Vector2(-8, y), warnings()[0], Hud.OR, w + 16)
		return
	if kind == 1:
		var a0: Array = ["주포 한 발 %d" % cur.main] if bopt.is_empty() else (["주포"] if int(bopt[0]) == 0 else []) + (["공성 어뢰 4발"] if int(bopt[1]) == 3 else []); H_txt(H, o + Vector2(14, y + 4), "포탑 %d문   미사일 %d   레이저 %d문" % [cur.tur, cur.mis, cur.pd], Hud.TX); H_txt(H, o + Vector2(14, y + 28), "동시 락온 %d척   %s" % [cur.locks, "   ".join(a0)], Hud.TX); H_txt(H, o + Vector2(14, y + 52), "무게   %.2f억 t" % (cur.mass / 1e5) + "      흐린 막대: 변경 전", Hud.TX, 13)
	elif kind > 1: H_txt(H, o + Vector2(14, y + 4), Fleet.ROLE[kind], Hud.TX); H_txt(H, o + Vector2(14, y + 28), "무게   %d,000 t" % cur.mass, Hud.TX); H_txt(H, o + Vector2(14, y + 52), "포탑 %d문   레이저 %d문   화물 %d t" % [cur.tur, cur.pd, cur.get("hold", 10)], Hud.TX)
	else: H_txt(H, o + Vector2(14, y + 4), "주무장   " + (["한 발 %d", "4발, 발당 %d", "", "한 발 %d"][int(opt[0])] % (cur.main / (4. if int(opt[0]) == 1 else 1.)) if int(opt[0]) != 2 else "포탑 8문"), Hud.TX); H_txt(H, o + Vector2(14, y + 28), "무게   %d,000 t" % cur.mass, Hud.TX); H_txt(H, o + Vector2(14, y + 52), "흐린 막대: 변경 전", Hud.DIM, 12)
	y = 340
	if kind > 1: y = _para(H, o + Vector2(0, y), Fleet.TIP[kind], Hud.TX, w) + 6
	for t in warnings(): y = _para(H, o + Vector2(0, y), t, Hud.OR, w) + 6
	# what the pointed-at choice (or each fitted one) means
	var L := [hov] if hov.size() and kind < 2 else [] if kind > 0 else [[0, int(opt[0])], [1, int(opt[1])], [2, int(opt[2])], [3, int(opt[3])]]; if L.is_empty(): return
	var bw := minf(330., (s.x - 900.) / maxf(1, minf(2, L.size()))); if bw < 200: return
	var bx := 490. + (s.x - 900. - bw * minf(2, L.size())) * .5; var by := s.y - (76. if L.size() == 1 else 152.) - 18.
	for i in L.size():
		var g: int = L[i][0]; var k: int = L[i][1]; var p := Vector2(bx + (i % 2) * bw, by + (i / 2) * 76.); UiKit.plate(self, Rect2(p - Vector2(4, 3), Vector2(bw - 1, 76)), "pane")
		H_txt(H, p + Vector2(10, 20), (BNAME if kind == 1 else NAME)[g][k], Hud.TX, 14); H_txt(H, p + Vector2(10, 40), "+ " + (BGAIN if kind == 1 else GAIN)[g][k], Hud.GR, 12); H_txt(H, p + Vector2(10, 59), "− " + (BCOST if kind == 1 else COST)[g][k], Hud.OR, 12)

func H_txt(H: Hud, p: Vector2, t: String, c: Color, sz := 14) -> void: draw_string_outline(H.font, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, 4, Color(0, 0, 0, .6)); draw_string(H.font, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, c)
func base() -> float: return size.y * .5 - 230 if size.y > 560 else 6.
func _para(H: Hud, p: Vector2, t_: String, c: Color, w: float) -> float:
	var t := UiKit.words(t_)
	draw_multiline_string(H.font, p, t, HORIZONTAL_ALIGNMENT_LEFT, w, 13, -1, c); return p.y - base() + H.font.get_multiline_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, w, 13).y
