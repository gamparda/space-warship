class_name RefitUI extends Control
## The dry dock: four slots, four choices each (the 8 km ship fits two per slot), the ship turning in the middle and what every choice costs.
signal launch
signal back
const SLOT := ["주무장", "방어", "기관", "전자"]
const NAME := [["중심축 주포", "어뢰", "포격", "저격 주포"], ["경량 선체", "중장갑", "요격 레이저", "소형 왜곡장"], ["표준 기관", "고출력 엔진", "대형 방열판", "보조 원자로"], ["정밀 조준기", "다중 락온", "소형 허상", "예측핵"]]
const GAIN := [["한 발이 강합니다. 70 km 안에서 겨루기 좋습니다", "큰 어뢰 4발. 45 km 안에서 쏘세요", "포탑 8문이 쉬지 않고 쏩니다", "아주 강하고 빠른 한 발"],
	["가볍고 빠릅니다", "옆면에 장갑판을 한 겹 더 두릅니다", "레이저 16문, 요격 거리 13 km", "주포탄이 오면 저절로 켜져 휘게 합니다"],
	["열이 적고 고장에 강합니다", "추력 1.4배, 회전력 1.5배", "열을 1.8배 빨리 식히고 더 오래 버팁니다", "전력 1.5배"],
	["적이 피해도 조준이 덜 흔들립니다", "4척을 함께 락온합니다", "가짜를 띄워 적의 조준을 절반으로 떨어뜨립니다", "적의 움직임을 미리 읽습니다"]]
const COST := [["쏘면 6초 정전, 뱃머리로 겨눠야 합니다", "주포 없음, 무거움, 어뢰통은 맞으면 터집니다", "주포 없음, 전력을 많이 먹습니다", "충전 5초, 정전 12초, 옆의 충전통이 약점"],
	["장갑이 얇습니다", "무게 32% 증가", "포탄은 막지 못합니다", "켜져 있으면 내 포도 막힙니다"],
	["평범한 추력", "열이 3배, 부서지면 진로가 틀어집니다", "넓어서 잘 맞습니다", "부서지면 3초 뒤 폭발, E로 떼어 내세요"],
	["한 척만 락온합니다", "레이더가 전력을 더 먹습니다", "축전기 30%, 다시 쓰기까지 3분", "켜면 전력 12%를 계속 씁니다"]]
const HULL := ["300 m 순양함", "8 km 최종 함선", "180 m 구축함", "700 m 저격함"]
const ABOUT := ["빠르게 파고들어 큰 어뢰 4발을 쏘고 빠져나옵니다. 돌진하면 6초 동안 추력이 2.5배가 됩니다. 장갑이 얇고, 어뢰통에 맞으면 터집니다", "배 전체가 주포 하나입니다. 300 km 밖에서도 부위를 골라 한 발로 꿰뚫습니다. 쏘고 나면 14초 동안 정전되고, 둔해서 가까이 온 적에게 약합니다"]
const PRESET := [["결투함", [0, 1, 0, 3]], ["어뢰 돌격함", [1, 0, 1, 0]], ["포격함", [2, 2, 3, 1]], ["저격함", [3, 1, 3, 2]]]
const BNAME := [["중심축 주포", "포탑 갑판", "미사일 갑판", "공성 어뢰"], ["왜곡장", "중장갑", "요격 레이저 군", "나노 재건"], ["워프 고리", "관성 저장", "보조 원자로", "대형 방열판"], ["24척 락온", "허상 함대", "예측핵", "전파 방해"]]
const BGAIN := [["큰 배도 꿰뚫는 한 발", "포탑이 8문에서 16문으로", "미사일 48발씩 960발", "4발. 터진 곳 4 km 안을 함께 칩니다"],
	["주포탄을 휘게 하고 어뢰를 흩뜨립니다", "장갑 3배, 선체도 더 튼튼합니다", "레이저 44문, 요격 거리 22 km", "부서진 곳을 스스로 다시 짓습니다"],
	["600 km까지 뛰어넘습니다", "작은 배처럼 빨리 돕니다", "전력 1.5배", "열을 2배 빨리 식힙니다"],
	["24척을 동시에, 두 배 빨리 락온합니다", "가짜 배 3척으로 락온을 끊습니다", "적의 움직임과 탄착점을 미리 봅니다", "적의 락온을 늦추고 부위 락온을 막습니다"]]
const BCOST := [["쏘면 정전, 뱃머리로 겨눠야 합니다", "전력과 탄약을 많이 씁니다", "요격 레이저에 막힙니다", "느려서 요격당하고, 어뢰통은 터집니다"],
	["켜지면 내 포도 막힙니다", "가장 무겁습니다", "포탄은 막지 못합니다", "열과 재료를 씁니다"],
	["축전기 60%, 열 30%", "빚진 만큼 열이 됩니다", "부서지면 폭발, E로 떼어 내세요", "넓어서 잘 맞습니다"],
	["레이더가 전력을 먹습니다", "축전기 30%, 다시 쓰기까지 2분 반", "전력 12%를 계속 씁니다", "전력 10%, 내 방향이 모두에게 드러납니다"]]
const BPRESET := [["원형함", []], ["함대 사냥", [1, 2, 2, 3, 1, 3, 0, 1]], ["공성함", [0, 3, 1, 3, 0, 2, 2, 3]], ["돌격함", [1, 3, 0, 1, 0, 1, 1, 3]], ["요새", [1, 2, 0, 3, 2, 3, 0, 2]]]
var kind := 0; var hrow := HFlowContainer.new(); var opts: Array = []; var bopt: Array = []; var head := Label.new(); var prow := HFlowContainer.new()
var opt: Array = [0, 0, 0, 0]; var cur := {}; var old := {}; var main: Node3D; var btn := []; var pre := []; var hint := Label.new(); var hov := []; var go := Button.new(); var col := VBoxContainer.new()

static func title(o: Array) -> String:                     ## what the other captain can read at a component lock
	if o.is_empty(): return "원형함: 모든 장비를 갖춘 시제함"
	var p := PackedStringArray(); for i in o.size(): p.append(BNAME[i / 2][int(o[i])] if o.size() == 8 else NAME[i][int(o[i])])
	return " · ".join(p)

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; load_choice()
	col.add_theme_constant_override("separation", 6); add_child(col); head.add_theme_font_size_override("font_size", 30); col.add_child(head)
	if Gfx.touch and not wide(): head.visible = false; col.add_theme_constant_override("separation", 3)
	hrow.custom_minimum_size.x = 398 if wide() else 476; col.add_child(hrow)
	for k in Hud.KIND: var b := Button.new(); b.text = HULL[k] if wide() else HULL[k].get_slice(" ", 2 if k == 1 else 1) if k != 1 else "8 km"; b.toggle_mode = true; b.set_meta("k", k); hrow.add_child(b); b.pressed.connect(func(): open(k); if not main.started: main.hud.choose_hull(k))
	prow.custom_minimum_size.x = 398 if wide() else 476; col.add_child(prow)
	for g in 4:
		var l := Label.new(); l.text = SLOT[g]; l.add_theme_font_size_override("font_size", 17 if wide() else 13); l.add_theme_color_override("font_color", Hud.CY); col.add_child(l); var gr := GridContainer.new(); gr.columns = 2 if wide() else 4; gr.add_theme_constant_override("h_separation", 6); gr.add_theme_constant_override("v_separation", 6); col.add_child(gr); opts.append_array([l, gr]); btn.append([])
		for k in 4:
			var b := Button.new(); b.text = NAME[g][k]; b.toggle_mode = true; b.custom_minimum_size = Vector2(196, 36) if wide() else Vector2(115, 38); b.add_theme_font_size_override("font_size", (16 if Gfx.touch else 14) if wide() else 13); gr.add_child(b); btn[g].append(b)
			b.pressed.connect(_click.bind(g, k)); b.mouse_entered.connect(func(): hov = [g, k]); b.mouse_exited.connect(func(): hov = [])
	var r := HBoxContainer.new(); col.add_child(r); go.text = "출격"; go.add_theme_font_size_override("font_size", 20); go.size_flags_horizontal = SIZE_EXPAND_FILL; r.add_child(go); go.pressed.connect(func(): launch.emit())
	var bk := Button.new(); bk.text = "뒤로"; r.add_child(bk); bk.pressed.connect(func(): back.emit()); visible = false

func wide() -> bool: return not Gfx.touch or get_viewport_rect().size.y > 620          # a phone lying on its side is not high enough for two columns
func now() -> Array: return bopt if kind == 1 else opt if kind == 0 else []
func open(k := 0) -> void:
	kind = k; visible = true; go.text = "이대로 개조" if main.started else "출격"; if main.started: var o: Array = main.net.design.get("opt", []); if k == 1 and ShipView.kind_of(main.net.design) == 1: bopt = o.map(func(x): return int(x))
	if main.started and k == 0 and main.net.design.get("opt", []).size() == 4: opt = main.net.design.opt.map(func(x): return int(x))
	cur = {}; old = {}; head.text = ["순양함 개조", "8 km 최종 함선 개조", "구축함", "저격함"][kind]; for b in hrow.get_children(): b.set_pressed_no_signal(b.get_meta("k") == k)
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
	if d.is_empty(): sorry = "서버에 닿지 못해 이 조합을 계산하지 못했습니다" if Net.alone() else "전투 서버를 찾지 못해 개조할 수 없습니다"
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
	if visible: col.reset_size(); col.position = Vector2(48 if wide() else 26, maxf(4, (size.y - col.size.y) / 2)); queue_redraw()

func warnings() -> Array:
	var w := []
	if sorry: w.append(sorry)
	if cur.is_empty(): return w
	if cur.need > cur.power + .05: w.append("포탑을 모두 쉬지 않고 충전하려면 전력이 %.1f %s 모자랍니다. 그만큼 천천히 쏩니다" % [(cur.need - cur.power) / (1000. if kind == 1 else 1.), "TW" if kind == 1 else "GW"])
	if cur.heat > cur.cool: w.append("최대 추력으로 계속 쏘면 과열됩니다. 가끔 추력을 줄이세요")
	if kind == 1:
		if bopt.size() and not 3 in [int(bopt[2]), int(bopt[3])] and not 1 in [int(bopt[2]), int(bopt[3])]: w.append("나노 재건도 중장갑도 없어 한번 다치면 오래 버티지 못합니다")
		return w
	if kind > 1: return w
	if int(opt[0]) == 1 and int(opt[1]) == 1: w.append("무거운 조합입니다. 45 km까지 다가가는 데 오래 걸립니다")
	return w

func _draw() -> void:
	var H: Hud = main.hud; var s := size; draw_rect(Rect2(col.position.x - 20, 0, col.size.x + 40, s.y), Color(.01, .016, .024, .78))
	if cur.is_empty():
		if sorry: _para(H, Vector2(s.x - 400, base() + 20), sorry, Hud.OR, 372.)
		return
	var o := Vector2(s.x - 400, base()); var w := 372.; draw_rect(Rect2(o, Vector2(w, 300)), Hud.BG); draw_rect(Rect2(o, Vector2(w, 300)), Hud.LN, false, 1)
	var bars := [["가속", "g", 4., "%.2f g"], ["회전", "turn", 0., "90° %d초"], ["전력", "pw", 2.6, ""], ["식히는 힘", "ht", 3.2, ""], ["포탑 화력", "guns", 3200., "초당 %d"]] if kind == 1 else [["가속", "g", 16., "%.1f g"], ["회전", "turn", 0., "90° %d초"], ["전력", "pw", 4., ""], ["식히는 힘", "ht", 3.2, ""], ["포탑 화력", "guns", 260., "초당 %d"]] if kind > 1 else [["가속", "g", 3., "%.2f g"], ["회전", "turn", 0., "90° %d초"], ["전력", "pw", 1.2, ""], ["식히는 힘", "ht", 2.6, ""], ["포탑 화력", "guns", 260., "초당 %d"]]; var y := 34.
	for b in bars:
		var v := []
		for q in [cur, old]: v.append(0. if q.is_empty() else q.power / q.need if b[1] == "pw" else q.cool / q.heat if b[1] == "ht" else q[b[1]])
		var f := func(x: float) -> float: return clampf(((200. - x) / 110. if kind == 1 else (50. - x) / 28.) if b[1] == "turn" else x / b[2], 0, 1)
		var a: float = f.call(v[0]); var z: float = f.call(v[1]); var low: bool = b[1] in ["pw", "ht"] and v[0] < 1.; var c := Hud.OR if low else Hud.CY
		H_txt(H, o + Vector2(14, y), b[0], Hud.DIM.lightened(.3)); var at := o + Vector2(96, y - 11); draw_rect(Rect2(at, Vector2(170, 11)), Color(.09, .13, .16))
		if old.size(): draw_rect(Rect2(at, Vector2(170 * z, 11)), Color(1, 1, 1, .16))
		draw_rect(Rect2(at + Vector2(0, 2), Vector2(170 * a, 7)), c)
		if old.size() and absf(a - z) > .01: draw_rect(Rect2(at + Vector2(170 * minf(a, z), 2), Vector2(170 * absf(a - z), 7)), Hud.GR if a > z else Hud.RD)
		if b[1] in ["pw", "ht"]: draw_line(at + Vector2(170 / b[2], -2), at + Vector2(170 / b[2], 13), Color(1, 1, 1, .5), 1)          # enough for everything at once
		H_txt(H, o + Vector2(276, y), "%d%%" % (v[0] * 100) if b[3] == "" else b[3] % v[0], c if low else Hud.TX); y += 34
	if kind == 1:
		var a0: Array = ["주포 한 발 %d" % cur.main] if bopt.is_empty() else (["주포"] if int(bopt[0]) == 0 else []) + (["공성 어뢰 4발"] if int(bopt[1]) == 3 else []); H_txt(H, o + Vector2(14, y + 4), "포탑 %d문   미사일 %d   레이저 %d문" % [cur.tur, cur.mis, cur.pd], Hud.TX); H_txt(H, o + Vector2(14, y + 28), "동시 락온 %d척   %s" % [cur.locks, "   ".join(a0)], Hud.TX); H_txt(H, o + Vector2(14, y + 52), "무게   %.2f억 t" % (cur.mass / 1e5) + "      흐린 막대는 바꾸기 전 값", Hud.TX, 13)
	elif kind > 1: H_txt(H, o + Vector2(14, y + 4), "주무장   " + ("어뢰 4발, 발당 %d" % (cur.main / 4.) if kind == 2 else "주포 한 발 %d" % cur.main), Hud.TX); H_txt(H, o + Vector2(14, y + 28), "무게   %d,000 t" % cur.mass, Hud.TX); H_txt(H, o + Vector2(14, y + 52), "포탑 %d문   레이저 %d문" % [cur.tur, cur.pd], Hud.TX)
	else: H_txt(H, o + Vector2(14, y + 4), "주무장   " + (["한 발 %d", "4발, 발당 %d", "", "한 발 %d"][int(opt[0])] % (cur.main / (4. if int(opt[0]) == 1 else 1.)) if int(opt[0]) != 2 else "포탑 8문"), Hud.TX); H_txt(H, o + Vector2(14, y + 28), "무게   %d,000 t" % cur.mass, Hud.TX); H_txt(H, o + Vector2(14, y + 52), "흐린 막대는 바꾸기 전 값입니다", Hud.DIM, 12)
	y = 322
	if kind > 1: y = _para(H, o + Vector2(0, y), ABOUT[kind - 2], Hud.TX, w) + 6
	for t in warnings(): y = _para(H, o + Vector2(0, y), t, Hud.OR, w) + 6
	# what the pointed-at choice (or each fitted one) means
	var L := [hov] if hov.size() and kind < 2 else [] if kind > 0 else [[0, int(opt[0])], [1, int(opt[1])], [2, int(opt[2])], [3, int(opt[3])]]; if L.is_empty(): return
	var bw := minf(330., (s.x - 900.) / maxf(1, minf(2, L.size()))); if bw < 200: return
	var bx := 490. + (s.x - 900. - bw * minf(2, L.size())) * .5; var by := s.y - (76. if L.size() == 1 else 152.) - 18.
	for i in L.size():
		var g: int = L[i][0]; var k: int = L[i][1]; var p := Vector2(bx + (i % 2) * bw, by + (i / 2) * 76.); draw_rect(Rect2(p, Vector2(bw - 6, 70)), Hud.BG); draw_rect(Rect2(p, Vector2(bw - 6, 70)), Hud.LN, false, 1)
		H_txt(H, p + Vector2(10, 20), (BNAME if kind == 1 else NAME)[g][k], Hud.TX, 14); H_txt(H, p + Vector2(10, 40), "+ " + (BGAIN if kind == 1 else GAIN)[g][k], Hud.GR, 12); H_txt(H, p + Vector2(10, 59), "− " + (BCOST if kind == 1 else COST)[g][k], Hud.OR, 12)

func H_txt(H: Hud, p: Vector2, t: String, c: Color, sz := 14) -> void: draw_string_outline(H.font, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, 4, Color(0, 0, 0, .6)); draw_string(H.font, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, c)
func base() -> float: return size.y * .5 - 230 if size.y > 560 else 6.
func _para(H: Hud, p: Vector2, t: String, c: Color, w: float) -> float:
	draw_multiline_string(H.font, p, t, HORIZONTAL_ALIGNMENT_LEFT, w, 13, -1, c); return p.y - base() + H.font.get_multiline_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, w, 13).y
