class_name WarUI extends Control
## The campaign on paper: whose side, the map of the places fought over, the operations, what came of a turn, the six officers and the base.
## The server keeps the rules (sim/war.cpp); here they are only shown, and used to say why something cannot be done. The words are WarText's.
const ICON := {
	k0 = "M4 21V10l8-6 8 6v11M9 21v-6h6v6M12 4V1M4 21h16",
	k1 = "M3 21h18M6 21V5h13M6 9l5-4M16 5v5M13 10h6v5h-6z",
	k2 = "M3 21V11l6 4v-4l6 4V5h5v16zM7 18h2M12 18h2",
	k3 = "M5 21V6a7 5 0 0 1 14 0v15M9 21V9a3 3 0 0 1 6 0v12M2 21h20",
	k4 = "M4 8a10 10 0 0 0 12 12zM10 14l7-7M18 3a4 4 0 0 1 3 3M8 19l-3 3h9",
	k5 = "M12 3v18M7 7h10v5H7zM3 12h18M5 12v5M19 12v5",
	a0 = "M5 3h10l4 4v14H5zM8 12h8M8 16h6M9 8h3",
	a1 = "M3 8h18v12H3zM9 8V4h6v4M3 13h18",
	a2 = "M4 4l12 12M16 4L4 16M3 18l3 3M17 18l-3 3M13 13l5 5",
	a3 = "M12 2l4 8h-8zM5 11l3 7H2zM19 11l3 7h-6zM12 13v8",
	a4 = "M5 22V3M5 4h13l-3 4 3 4H5M10 22h10",
	a5 = "M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6zM12 8v8M8 12h8",
	p1 = "M10 4a6 6 0 1 0 .1 0M15 15l6 6M10 7v6M7 10h6",
	p2 = "M3 7l9-4 9 4v10l-9 4-9-4zM3 7l9 4 9-4M12 11v10",
	p4 = "M12 5v14M5 12h14M3 3h18v18H3z",
	t_map = "M3 5l6-2 6 2 6-2v16l-6 2-6-2-6 2zM9 3v16M15 5v16", t_ops = "M6 3h12v18H6zM9 8h6M9 12h6M9 16h4", t_staff = "M12 4a4 4 0 1 0 .1 0M4 21c0-5 3-8 8-8s8 3 8 8", t_base = "M12 2v20M5 8h14v5H5zM2 13h20M4 13v6M20 13v6",
	s0 = "M12 3a9 9 0 1 0 .1 0M12 9a3 3 0 1 0 .1 0M12 3v6M4 17l6-4M20 17l-6-4",
	s1 = "M12 5a7 7 0 1 0 .1 0M12 1v7M12 16v7M1 12h7M16 12h7", s2 = "M12 4a8 8 0 1 0 .1 0M12 4v5M5 16l5-3M19 16l-5-3M12 10a2 2 0 1 0 .1 0",
	s3 = "M5 5a10 10 0 0 0 14 14zM12 12l5-5M9 19l-2 3", s4 = "M9 3h6v6h6v6h-6v6H9v-6H3V9h6z", s5 = "M14 6a4 4 0 0 1 5-4l-2 3 2 2 3-2a4 4 0 0 1-5 5L8 20a2 2 0 0 1-4-4z",
	b0 = "M3 20h18M5 20v-8M19 20v-8M5 12h14M9 12V5h6v7M12 5V2", b1 = "M14 6a4 4 0 0 1 5-4l-2 3 2 2 3-2a4 4 0 0 1-5 5L8 20a2 2 0 0 1-4-4z", b2 = "M4 20h14M6 20v-7h9v7M15 14l7-8M9 13v-3h4v3", b3 = "M3 19V7M3 15h18v4M21 15v-3a3 3 0 0 0-3-3H9v6M6 9a2 2 0 1 0 .1 0",
	flag = "M5 22V3M5 4h13l-3 4 3 4H5", skull = "M12 3a8 8 0 0 0-5 14v3h10v-3a8 8 0 0 0-5-14M9 11v1M15 11v1M10 20v-3M14 20v-3", lock = "M5 11h14v10H5zM8 11V7a4 4 0 0 1 8 0v4", yes = "M4 13l5 5L20 6"}
const KIND := [["본거지", "빼앗으면 전역이 끝난다"], ["조선소", "턴마다 함대가 더 빨리 채워진다"], ["공장", "수리비와 탄약값이 내려간다"], ["관문", "뒤쪽으로 가는 길이 열린다"], ["관측소", "적 함대가 어디 있는지 보인다"], ["정거장", "돈과 의뢰가 들어온다"]]
enum {OP, JOB, SKIRMISH, FLEET, LAST, GUARD}
const ACT := [["작전", 10, "방어 -30"], ["의뢰", 10, "방어 -10"], ["소규모 전투", 6, "방어 -20"], ["함대전", 20, "이기면 우리 땅"], ["결전", 25, "이기면 전역 승리"], ["방어 함대전", 20, "이기면 지킨다"]]
const PREP := [[1, "정찰", "적 배치가 처음부터 보인다"], [2, "보급", "탄약을 채우고 들어간다"], [4, "증원", "분대 하나가 더 온다"]]
const POWER := [{name = "지구 함대", short = "지구"}, {name = "타이탄 광업조합", short = "타이탄"}, {name = "켄타우루스 연구회", short = "켄타우루스"}, {name = "변방 연합", short = "변방"}, {name = "내 깃발", short = "우리"}]
const TINT := [Color(.36, .62, .95), Color(.93, .60, .22), Color(.66, .54, .96), Color(.88, .34, .28), Color(.50, .86, .60)]
const WAR := [["변방의 불씨", [0, 3], "땅 여덟 곳, 함대전 세 번이면 끝이 보인다"], ["끊어진 항로", [1, 3], "수송선단을 지키거나 턴다"], ["눈먼 바다", [0, 2], "성운 안이라 레이더가 거의 안 듣는다"], ["공성", [1, 0], "정거장을 에워싸거나, 안에서 버틴다"], ["사건의 지평선", [2, 1], "블랙홀이 배도 포탄도 끌어당긴다"], ["내 깃발", [4, 0], "나머지 세력을 내 편으로 끌어들인다"]]
const POST := [["조타장", "배가 더 빨리 돈다"], ["포술장", "포탑이 더 잘 맞는다"], ["기관장", "열이 천천히 오른다"], ["탐지장", "더 멀리 듣는다"], ["의무장", "다친 수리반이 빨리 돌아온다"], ["갑판장", "고장을 빨리 고친다"]]
const BASE := [["부두", "맡길 수 있는 배가 는다"], ["작업장", "수리와 개조가 싸진다"], ["포대", "기지를 노리는 적을 먼저 쏜다"], ["숙소", "다친 사람이 빨리 낫는다"]]
const SHIP := ["frigate", "armored", "sniper", "privateer", "design"]; const DEPT := ["bridge", "engine", "science", "supply", "crew"]; const DUTY := ["bridge", "weapons", "engine", "science", "medical", "supply"]
const NO := {poor = "잔액 부족", far = "길이 이어지지 않았습니다", busy = "하던 일부터 끝내야 합니다", mode = "방을 만든 사람만 고를 수 있습니다", loose = "정박하고 오세요", nowhere = "정박하고 오세요"}
const GN := Color(.56, .86, .60); const CLOTH := {bridge = ["24406e", "e8b04a"], engine = ["c0641e", "2b2d33"], medical = ["e6e8e4", "2f9a92"], science = ["4d3f86", "c9c4ea"], weapons = ["8c2f2a", "d8d2c0"], supply = ["b8892a", "33383f"], crew = ["3b6ea5", "ee9a3e"]}
const SKIN := ["f3cfb6", "e9b795", "d79c74", "b57a53", "8a5a3c"]; const HAIR := ["2a1d17", "17151a", "5b3a24", "a8622c", "d8b06a", "6e6a68"]          # as Crew has them
const EDGE := Color(1, .62, .30); const OURS := Color(.45, .86, .95); const SOFT := Color(.66, .74, .79)

var main: Node; var shown := false; var page := ""; var war := {no = -1, can = 0}; var res := {}; var staff := {}; var base := {}; var seen: Array = []; var before: Array = []
var sel := -1; var act := -1; var op := -1; var side := -1; var pick := 0; var sig := ""; var m := 1.; var phone := false; var line := ""; var line_t := -9.; var t := 0.; var ring := 0.; var wait_t := -9.
var body := Control.new(); var sky := Control.new(); var chart := Control.new(); var tabs := {}; var shut := Button.new(); var spots: Array = []; var names: Array = []; var stars: Array = []; var field := Rect2(); var per_ly := 1.; var over := -1; var scroll: ScrollContainer; var keep := {}
static var tex := {}; static var words := {}; static var faces := {}; static var asked := {}; static var glow: GradientTexture2D; static var cloud: Array = []

# ------------------------------------------------------------------ words, and what is said of the war
static func text() -> Dictionary:                    ## WarText's tables, if that file is there
	if words.is_empty(): words = {none = 1}; if ResourceLoader.exists("res://war_text.gd"): var s = load("res://war_text.gd"); if s is Script: words = s.get_script_constant_map().duplicate(); words.none = 0
	return words
static func say(table: String, i: int, key: String, other: Variant) -> Variant:
	var L: Variant = text().get(table); if L is Dictionary: L = L.get(i, L.get(str(i)))
	elif L is Array: L = L[i] if i >= 0 and i < L.size() else null
	return L.get(key, other) if L is Dictionary else other
static func power(i: int, key := "name") -> String: return "" if i < 0 else str(say("POWER", i, key, POWER[clampi(i, 0, 4)].get(key, "")))
func no() -> int: return int(war.get("no", -1))
func places() -> Array: return war.get("P", [])
func P(i: int, k: int) -> int: return int(places()[i][k])
func reach(i: int) -> bool:                          ## next to something of ours
	return places()[i][6].any(func(n): return P(int(n), 3) == 2)
func got(kinds: Array) -> int:                       ## taken so far; the server says so if it counts them
	var g: Variant = war.get("got"); if g is Array and g.size() > 1: return int(g[0 if kinds == [3] else 1])
	return places().filter(func(p): return int(p[3]) == 2 and int(p[2]) in kinds).size()
func home_open() -> bool: return bool(int(war.last)) if war.has("last") else got([3]) >= 1 and got([1, 2, 4, 5]) >= 3
static func voice(v: Variant, p: int) -> Array:      ## lines, by whoever we serve
	if v is Dictionary: v = v.get(p, v.get(str(p), v.values()[0] if v.size() else ""))
	return v if v is Array else [str(v)] if v else []
func mine() -> int: return int(war.get("side", 0))
func waiting() -> bool: return int(war.get("ja", [0, -1, 0])[2]) == 0 and int(war.get("J", -1)) >= 0          # set out, but not there yet
func ops_at(i: int) -> Array: return war.get("O", []).filter(func(o): return int(o[1]) == i and int(o[2]) == 0)
func acts(i: int) -> Array:                          ## what is worth showing for a place
	if P(i, 3) == 2: return [SKIRMISH, GUARD] if P(i, 5) else []
	return [OP, SKIRMISH, JOB, LAST if P(i, 2) == 0 else FLEET]
func why(a: int, i: int) -> String:                  ## "": it can be done
	if int(war.get("mode", 0)): return "방을 만든 사람이 고른다"
	if int(war.get("end", 0)): return "끝난 전역"
	if int(war.get("J", -1)) >= 0: return "하던 일부터 끝내야 한다"
	if a == JOB: return "항구 게시판에서 맡는다"
	if a == OP and ops_at(i).is_empty() and P(i, 3) == 1 and reach(i): return "이곳에 남은 작전이 없다"
	if war.has("may") and i < war.may.size() and int(war.may[i]) & (1 << a): return ""          # the server's own word
	if P(i, 3) == 2:
		if P(i, 5) == 0: return "노리는 적이 없다"
		if a == GUARD: return "" if P(i, 5) < 0 else "적이 닿으면 열린다"
		return "이미 적이 닿았다" if P(i, 5) < 0 else ""
	if P(i, 2) == 0 and not home_open(): return "관문 하나와 시설 셋이 먼저다"
	if P(i, 2) and not reach(i): return "우리 땅과 이어지지 않았다"
	if a == FLEET and P(i, 4) > 60: return "방어를 60까지 깎아야 한다"
	if a == LAST and P(i, 4) > 20: return "방어를 20까지 깎아야 한다"
	return ""
func big(a: int) -> bool: return a in [FLEET, LAST, GUARD]
func title(i: int) -> String:                        ## a harbour is called after its star; the Sun has several
	var s: Dictionary = Space.systems[P(i, 0)]; var k := P(i, 1); var n: String = s.sites[k].name if k >= 0 and k < s.sites.size() else s.name; return n
func short(i: int) -> String: var n := title(i).trim_suffix(" 정박지"); return n
func odds(i: int) -> int: var o: Array = war.get("odds", []); var v: float = float(o[i]) if i >= 0 and i < o.size() else .5; return roundi(v * 100. if v <= 1. else v)
func purse() -> int:
	var h = main.get("hud") if main else null; if h and h.get("yard") and h.yard.ours(): return int(h.yard.data.cr)
	return int(staff.get("cr", -1))

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_STOP; visible = false; texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; Space.load_all(); _paint()
	for c in [sky, chart, body]: add_child(c)
	sky.mouse_filter = MOUSE_FILTER_IGNORE; sky.clip_contents = true; sky.draw.connect(_sky); chart.draw.connect(_chart); chart.gui_input.connect(_on_chart); chart.mouse_exited.connect(func(): over = -1); body.mouse_filter = MOUSE_FILTER_IGNORE
	for k in [["map", "지도"], ["ops", "작전"], ["staff", "부서장"], ["base", "기지"]]: var b := Button.new(); b.text = k[1]; b.toggle_mode = true; b.focus_mode = FOCUS_NONE; b.pressed.connect(turn.bind(k[0])); add_child(b); tabs[k[0]] = b
	shut.focus_mode = FOCUS_NONE; shut.pressed.connect(close); add_child(shut)
	if theme == null and get_parent_control() == null: theme = _theme()          # on its own, without the instruments round it
	if main and main.get("net") and main.net.has_signal("refuse"): main.net.refuse.connect(func(_o, w): if shown: note(NO.get(w, "지금은 할 수 없습니다")))
static func _theme() -> Theme:
	var th := Theme.new(); th.default_font = HudBase.letters(400); th.default_font_size = 14; for q in [["normal", ""], ["hover", "_hot"], ["pressed", "_on"], ["hover_pressed", "_on"], ["disabled", "_dead"]]: th.set_stylebox(q[0], "Button", UiKit.box("key" + q[1], Vector4(14, 7, 14, 8)))
	th.set_stylebox("focus", "Button", StyleBoxEmpty.new()); th.set_color("font_color", "Button", HudBase.TX); th.set_color("font_disabled_color", "Button", Color(.46, .51, .54)); return th
func _paint() -> void:
	if tex.size(): return
	for i in ICON: var im := Image.new(); im.load_svg_from_string('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24"><path d="%s" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>' % ICON[i], 5.); im.generate_mipmaps(); tex[i] = ImageTexture.create_from_image(im)
	glow = GradientTexture2D.new(); var g := Gradient.new(); g.set_color(0, Color.WHITE); g.set_color(1, Color(1, 1, 1, 0)); g.add_point(.35, Color(1, 1, 1, .42)); g.add_point(.7, Color(1, 1, 1, .09)); glow.gradient = g; glow.width = 128; glow.height = 128; glow.fill = GradientTexture2D.FILL_RADIAL; glow.fill_from = Vector2(.5, .5); glow.fill_to = Vector2(1., .5)
	for q in [[7, .0042, Color(.10, .26, .38, .75)], [23, .0065, Color(.34, .14, .16, .42)]]:
		var n := FastNoiseLite.new(); n.seed = q[0]; n.frequency = q[1]; n.fractal_octaves = 5; n.domain_warp_enabled = true; n.domain_warp_amplitude = 46.; var x := NoiseTexture2D.new(); x.width = 960; x.height = 540; x.noise = n; var r := Gradient.new(); r.set_color(0, Color(q[2], 0)); r.set_color(1, q[2]); r.add_point(.45, Color(q[2], 0)); r.add_point(.7, Color(q[2], q[2].a * .45)); x.color_ramp = r; cloud.append(x)

# ------------------------------------------------------------------ what comes from the server
func feed(d: Dictionary) -> void:
	match d.get("t", ""):
		"war":
			var fresh: bool = int(d.get("no", -1)) != no() or d.get("P", []).size() != places().size(); if not fresh: before = places()
			war = d; wait_t = -9.
			if fresh: before = []; seen = places().map(func(p): return float(p[4])); sel = -1; act = -1; op = -1; field = Rect2()
			if no() < 0: side = -1
			elif sel < 0: sel = _first()
			if shown and page == "side" and no() >= 0: turn("word" if text().get("none") == 0 else "map")
			elif shown and int(war.get("end", 0)) and page == "map": turn("end")
		"warres":
			res = d; ring = 0.; var i := int(d.get("place", -1)); res.was = int(before[i][4]) if i >= 0 and i < before.size() else P(i, 4) if i >= 0 and i < places().size() else 100
			if i >= 0 and i < places().size() and P(i, 4) != int(d.get("def", 0)): res.was = P(i, 4)          # the map itself comes afterwards
		"staff": staff = d
		"base": base = d
	sig = ""; chart.queue_redraw()
func _first() -> int:                                ## what needs us most: a place about to fall, else the weakest one within reach
	var b := -1; var v := 1e9
	for i in places().size(): var k: float = -50. + P(i, 5) if P(i, 3) == 2 and P(i, 5) else float(P(i, 4)) + (400. if not reach(i) else 0.) if P(i, 3) == 1 else 900.; if k < v: v = k; b = i
	return b
func open(p := "map") -> void:
	if p in ["map", "ops"] and no() < 0: p = "side"
	elif p == "map" and int(war.get("end", 0)): p = "end"
	visible = true; shown = true; if main: main.net.send("war look")
	turn(p); _lift(); move_to_front()
func close() -> void: if shown: shown = false; visible = false; _lift(); _sfx("click", -4., .8)
func turn(p: String) -> void:
	page = p; pick = 0; line = ""; sig = ""; if p == "map" and sel < 0 and places().size(): sel = _first()
	_sfx("click", -6.); for k in tabs: tabs[k].set_pressed_no_signal(k == p)
func note(s: String) -> void: line = s; line_t = now_(); queue_redraw()
func send(s: String, snd := "lock") -> void: if main: main.net.send(s); _sfx(snd, -2.); wait_t = now_()
func _sfx(k: String, db := 0., p := 1.) -> void: var s = main.get("sfx") if main else null; if s: s.play(k, db, p)
func _lift() -> void:
	if not main: return
	var h = main.get("hud"); if h and h.has_method("lift"): h.lift()
	elif main.has_method("mouse"): main.mouse()

# ------------------------------------------------------------------ keys
func _input(e: InputEvent) -> void:
	if not shown or not e is InputEventKey or not is_visible_in_tree(): return
	get_viewport().set_input_as_handled(); if e.pressed: key(e.keycode, e.echo)
func key(k: int, echo := false) -> void:
	var L := tabs.keys(); var step := Vector2i(int(k in [KEY_RIGHT, KEY_D]) - int(k in [KEY_LEFT, KEY_A]), int(k in [KEY_DOWN, KEY_S]) - int(k in [KEY_UP, KEY_W]))
	if k == KEY_F4: close(); return
	if k == KEY_ESCAPE:
		if page == "result" and int(war.get("end", 0)): turn("end")
		elif page in ["result", "word", "talk"] or page in ["ops", "staff", "base"] and no() >= 0: turn("map")
		else: close()
	elif echo and step == Vector2i.ZERO: return
	elif k == KEY_TAB and page in L and no() >= 0: turn(L[(L.find(page) + (3 if Input.is_key_pressed(KEY_SHIFT) else 1)) % 4])
	elif page == "map" and places().size():
		if step != Vector2i.ZERO: _walk(Vector2(step))
		elif k >= KEY_1 and k <= KEY_6:
			var A := acts(sel); if k - KEY_1 < A.size(): choose(A[k - KEY_1])
		elif k in [KEY_ENTER, KEY_KP_ENTER]: go()
		elif k == KEY_G: hand_over()
		elif k in [KEY_Z, KEY_X, KEY_C]: prepare([KEY_Z, KEY_X, KEY_C].find(k))
	elif page == "side":
		var S := sides(); if step.x and S.size(): side = S[clampi(S.find(side) + step.x, 0, S.size() - 1)] if side >= 0 else S[0]; sig = ""; _sfx("click", -8.)
		elif k in [KEY_ENTER, KEY_KP_ENTER]: join()
	elif page == "result" and k in [KEY_ENTER, KEY_KP_ENTER]: _after()
	elif page == "word" and k in [KEY_ENTER, KEY_KP_ENTER]: turn("map")
	elif page == "result" and wreck().size() and k in [KEY_1, KEY_2]: claim(k == KEY_1)
	elif page == "end" and k in [KEY_ENTER, KEY_KP_ENTER]: _onward()
	elif page in ["staff", "base", "ops"]:
		var n := 6 if page == "staff" else 4 if page == "base" else _ops().size(); var w := 3 if page == "staff" else 1 if page == "ops" else 4
		if step != Vector2i.ZERO and n: pick = clampi(pick + step.x + step.y * w, 0, n - 1); sig = ""; _sfx("click", -10.)
		elif k in [KEY_ENTER, KEY_KP_ENTER]: _do(pick)
func _walk(d: Vector2) -> void:                      ## to the nearest place that way
	if sel < 0 or spots.is_empty(): return
	var b := -1; var v := 1e9
	for i in spots.size(): var q: Vector2 = spots[i] - spots[sel]; var a := q.normalized().dot(d); if i != sel and a > .45 and q.length() / a / a < v: v = q.length() / a / a; b = i
	if b >= 0: point(b)
func point(i: int) -> void: sel = i; act = -1; op = -1; sig = ""; _sfx("click", -8.)
func choose(a: int, o := -1) -> void: act = a; op = o; sig = ""; _sfx("click", -8.)
func _act() -> int:                                  ## what is chosen, or the first thing that can be done
	if sel < 0: return -1
	if act in acts(sel): return act
	var L := acts(sel); L.reverse(); for a in L: if big(a) and why(a, sel) == "": return a
	L.reverse(); for a in L: if why(a, sel) == "": return a
	return -1
func _after() -> void: turn("end" if int(war.get("end", 0)) else "map" if no() >= 0 else "side")
func go() -> void:
	var a := _act() if sel >= 0 else -1; if a < 0: return
	if a == JOB:                                     # those hang on the board of a harbour
		var h = main.get("hud") if main else null; close(); if h and h.get("quests"): h.quests.open()
		return
	var w := why(a, sel); if w: note(w); _sfx("unlock", -6.); return
	var o: int = op if op >= 0 else int(ops_at(sel)[0][0]) if a == OP else -1; send("war go %d %d%s" % [a, sel, " %d" % o if a == OP else ""])
func hand_over() -> void:
	var a := _act() if sel >= 0 else -1; if a < 0 or not big(a): return
	var w := why(a, sel); if w: note(w); _sfx("unlock", -6.); return
	send("war staff %d" % sel)
func prepare(i: int) -> void:
	if int(war.get("prep", 0)) & PREP[i][0] or int(war.get("mode", 0)): return
	send("war prep %d" % PREP[i][0])
func sides() -> Array:
	var n := int(war.get("can", 0)); if n < 0 or n >= WAR.size(): return []
	var S: Variant = say("WAR", n, "sides", null); if S is Array and S.size() and S[0] is Array: S = S[0]
	if not S is Array or S.size() < 2: S = WAR[n][1]
	if n == 5: S = [4, _most(war.get("leg", {}))]
	return S
static func _most(leg: Dictionary) -> int:           ## the power we served most often
	var had := [0, 0, 0, 0]; for i in mini(5, leg.get("end", []).size()): if int(leg.end[i]): had[clampi(int(leg.side[i]), 0, 3)] += 1
	return had.find(had.max())
func join() -> void: if side >= 0 and int(war.get("mode", 0)) == 0: send("war open %d %d" % [int(war.get("can", 0)), side])
func lost_ships() -> Array: return res.get("lostships", [])
func wreck() -> Array:                               ## the ship that can be fetched or given up: which, and the price of either; empty: none
	if res.has("claimed"): return []
	if int(res.get("wreck", -1)) >= 0: return [int(res.wreck), int(res.price[0]), int(res.price[1])]
	var w: Array = base.get("wreck", []); return [int(w[0]), int(base.cost[0]), int(base.cost[1])] if w.size() and int(w[0]) >= 0 and page != "result" else []
func claim(back: bool) -> void: send("claim wreck %d" % int(back)); res.claimed = back; sig = ""
func _onward() -> void:
	if no() >= 0 and int(war.get("end", 0)) and int(war.get("can", -1)) >= 0 and int(war.can) < 6: war.no = -1; turn("side")
	else: close()
func _do(i: int) -> void:
	match page:
		"staff":
			for o in staff.get("L", []):
				if int(o[0]) != i: continue
				if int(o[1]) == 0: send("hire %d" % i)
				elif int(o[3]) > 0: send("talk %d" % i)
		"base": if int(base.get("sys", -1)) >= 0 and int(base.L[i]) < 3: send("base %d" % i)
		"ops": var o: Array = _ops()[i] if i < _ops().size() else []; if o.size() and o[2] == 0: sel = int(o[1]); act = OP; op = int(o[0]); turn("map")

# ------------------------------------------------------------------ building blocks
static func comma(n: float) -> String:
	var s := str(absi(int(n))); var q := ""; for i in s.length(): q += ("," if i and (s.length() - i) % 3 == 0 else "") + s[i]
	return ("-" if n < 0 else "") + q
static func now_() -> float: return Time.get_ticks_msec() * .001
func z(v: float) -> float: return v * m
func L_(s: String, sz: float, c := HudBase.TX, w := 400, wrap := false) -> Label:
	var l := Label.new(); l.text = UiKit.words(s) if wrap else s; l.add_theme_font_override("font", HudBase.letters(w)); l.add_theme_font_size_override("font_size", maxi(12 if not Gfx.touch else 14, roundi(sz * m))); l.add_theme_color_override("font_color", c); l.mouse_filter = MOUSE_FILTER_IGNORE
	if wrap: l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.size_flags_horizontal = SIZE_EXPAND_FILL
	else: l.size_flags_vertical = SIZE_SHRINK_CENTER
	return l
func B_(s: String, f: Callable, good := false, sz := 17.) -> Button:
	var b := Button.new(); b.text = s; b.focus_mode = FOCUS_NONE; b.mouse_filter = MOUSE_FILTER_PASS; b.add_theme_font_override("font", HudBase.letters(600)); b.add_theme_font_size_override("font_size", maxi(13, roundi(sz * m))); b.custom_minimum_size.y = maxf(z(46), 60. if Gfx.touch else 0.); b.pressed.connect(f); if good: UiKit.go(b)
	return b
func V_(gap := 6.) -> VBoxContainer: var v := VBoxContainer.new(); v.add_theme_constant_override("separation", int(z(gap))); v.mouse_filter = MOUSE_FILTER_IGNORE; return v
func H_(gap := 10.) -> HBoxContainer: var v := HBoxContainer.new(); v.add_theme_constant_override("separation", int(z(gap))); v.mouse_filter = MOUSE_FILTER_IGNORE; return v
func box_(n := "box", pad := 22.) -> PanelContainer: var p := PanelContainer.new(); var q := z(pad); p.add_theme_stylebox_override("panel", UiKit.box(n, Vector4(q, q * .85, q, q * .85))); p.mouse_filter = MOUSE_FILTER_IGNORE; return p
func wide(c: Control, f := 1.) -> Control: c.size_flags_horizontal = SIZE_EXPAND_FILL; c.size_flags_stretch_ratio = f; return c
func tall(c: Control) -> Control: c.size_flags_vertical = SIZE_EXPAND_FILL; return c
func gap_(h: float) -> Control: var c := Control.new(); c.custom_minimum_size = Vector2(z(h), z(h)); c.mouse_filter = MOUSE_FILTER_IGNORE; return c
func icon_(n: String, sz: float, c := HudBase.TX) -> TextureRect: var i := UiKit.picture(tex[n], Vector2(z(sz), z(sz))); i.self_modulate = c; i.size_flags_vertical = SIZE_SHRINK_CENTER; return i
func badge(n: String, sz: float, st := "", c := HudBase.TX) -> Control:          ## a sign in its socket
	var b := Control.new(); b.custom_minimum_size = Vector2(z(sz), z(sz)); b.size_flags_vertical = SIZE_SHRINK_CENTER; b.mouse_filter = MOUSE_FILTER_IGNORE; b.draw.connect(func(): var q := b.size / 2.; UiKit.node(b, q, z(sz), st); var r := z(sz) * .25; b.draw_texture_rect(tex[n], Rect2(q - Vector2(r, r), Vector2(r, r) * 2), false, c)); return b
func crest_(p: int, sz: float) -> Control: var b := Control.new(); b.custom_minimum_size = Vector2(z(sz), z(sz)); b.size_flags_vertical = SIZE_SHRINK_CENTER; b.mouse_filter = MOUSE_FILTER_IGNORE; b.draw.connect(func(): crest(b, b.size / 2., z(sz) / 2., p)); return b
func scroll_() -> ScrollContainer: var s := ScrollContainer.new(); s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; s.size_flags_vertical = SIZE_EXPAND_FILL; s.size_flags_horizontal = SIZE_EXPAND_FILL; scroll = s; return s
func press_(b: Button, st: String, on: bool) -> void:          ## a button that looks like a line of a list
	var pad := Vector4(z(14), z(6), z(12), z(6)); b.focus_mode = FOCUS_NONE; b.mouse_filter = MOUSE_FILTER_PASS; for q in ["normal", "disabled"]: b.add_theme_stylebox_override(q, UiKit.row("_on" if on else st, pad))
	for q in ["hover", "pressed", "hover_pressed"]: b.add_theme_stylebox_override(q, UiKit.row("_on" if on or q != "hover" else st if st else "_hot", pad))
func inside(b: Control, c: Control, x := 14., y := 8.) -> void: b.add_child(c); c.set_anchors_and_offsets_preset(PRESET_FULL_RECT); c.offset_left = z(x); c.offset_right = -z(x); c.offset_top = z(y); c.offset_bottom = -z(y)
## the signs of the powers, cast in metal
static func crest(on: CanvasItem, p: Vector2, r: float, k: int) -> void:
	UiKit.disc(on, p, r * .94); if k < 0: return
	var c: Color = TINT[clampi(k, 0, 4)]; var F := []; var pt := func(a: float, q: float) -> Vector2: return Vector2.from_angle(a - PI / 2) * q
	match k:
		0: F.append([[-.44, -.40], [0, -.56], [.44, -.40], [.42, .10], [0, .56], [-.42, .10]])
		1: F.append(range(32).map(func(i): return pt.call(i * TAU / 32. + .1, .56 if i % 4 < 2 else .43)))
		2: F.append(range(8).map(func(i): return pt.call(i * TAU / 8., .60 if i % 2 == 0 else .17)))
		3: F.append([[-.05, -.58], [.18, -.16], [.50, -.30], [.34, .46], [-.30, .46], [-.48, -.12], [-.20, .02]])
		_: F.append([[-.34, -.50], [.50, -.30], [-.20, -.02], [-.20, .54], [-.34, .54]])
	for f in F:
		for s in [[Vector2(0, .05), Color(0, 0, 0, .7)], [Vector2(0, -.025), c.lightened(.45)], [Vector2.ZERO, c.darkened(.08)]]: var g := PackedVector2Array(f.map(func(q): return p + ((q if q is Vector2 else Vector2(q[0], q[1])) + s[0]) * r)); on.draw_colored_polygon(g, s[1]); g.append(g[0]); on.draw_polyline(g, s[1], 1., true)
	var d := c.darkened(.72); var w := maxf(1.4, r * .07)
	match k:
		0: on.draw_arc(p + Vector2(0, -.06) * r, r * .22, 0, TAU, 28, d, w, true); on.draw_line(p + Vector2(-.22, -.06) * r, p + Vector2(.22, -.06) * r, d, w, true); on.draw_line(p + Vector2(0, -.28) * r, p + Vector2(0, .16) * r, d, w, true)
		1: on.draw_line(p + Vector2(-.20, .22) * r, p + Vector2(.14, -.16) * r, d, w * 1.5, true); on.draw_line(p + Vector2(-.02, -.26) * r, p + Vector2(.26, .0) * r, d, w * 2.2, true)
		2: on.draw_arc(p, r * .40, 0, TAU, 36, c.lightened(.25), w, true)
		3: on.draw_line(p + Vector2(-.12, .30) * r, p + Vector2(.06, -.10) * r, d, w, true); on.draw_line(p + Vector2(.10, .30) * r, p + Vector2(.22, .02) * r, d, w, true)
## what is left of a place's defences; the line where it can be taken is marked
static func ring_(on: CanvasItem, p: Vector2, r: float, k: float, was: float, mark: float, c: Color, w := 6.) -> void:
	var n := 25; on.draw_arc(p, r, 0, TAU, 64, Color(0, 0, 0, .82), w + 4., true); on.draw_arc(p, r, 0, TAU, 64, Color(.21, .24, .27), w + 1.5, true); on.draw_arc(p, r, 0, TAU, 64, Color(.045, .055, .065), w - 1., true)
	for i in n:
		var a := -PI / 2 + i * TAU / n; var b := a + TAU / n * .74; var v := (i + 1.) * 100. / n
		if v <= k + .5: on.draw_arc(p, r, a, b, 4, c, w - 2., true); on.draw_arc(p, r + w * .22, a, b, 4, c.lightened(.35), 1., true)
		elif v <= was + .5: on.draw_arc(p, r, a, b, 4, Color(1, .35, .24, .85), w - 2., true)
		elif i % 3 == 1: on.draw_arc(p, r, a, a + TAU / n * .3, 3, Color(.35, .17, .12), w - 3., true)          # a stump of what was shot away
	if mark > 0.: var u := Vector2.from_angle(-PI / 2 + mark / 100. * TAU); on.draw_line(p + u * (r - w * .9), p + u * (r + w * 1.1), Color(0, 0, 0, .8), 5., true); on.draw_line(p + u * (r - w * .8), p + u * (r + w), Color(1, .95, .8), 2.2, true)
## people and the station, photographed once from the models of the rooms and the harbour
const LIT := "shader_type spatial; render_mode unshaded; uniform vec3 suit : source_color; uniform vec3 trim : source_color; uniform vec3 skin : source_color; uniform vec3 hair : source_color; varying flat int part; void vertex() { part = int(COLOR.r * 8.0); }
void fragment() { vec3 c = part == 0 ? suit : part == 1 ? trim : part == 2 ? vec3(.045, .042, .05) : part == 3 ? skin : part == 4 ? hair : part == 5 ? vec3(.012, .008, .008) : part == 6 ? vec3(.9) : mix(skin, vec3(.80, .16, .13), .55);
	vec3 n = NORMAL, v = VIEW, l = normalize(vec3(-.55, .55, .65)); float d = clamp((dot(n, l) + .3) / 1.3, 0., 1.); float g = pow(clamp(dot(n, normalize(l + v)), 0., 1.), part == 5 ? 90. : 24.) * (part == 5 ? .9 : .10); float e = pow(1. - clamp(dot(n, v), 0., 1.), 3.) * clamp(dot(n, normalize(vec3(.9, .25, -.1))), 0., 1.);
	ALBEDO = (c * (vec3(1.22, 1.08, .92) * d * d + vec3(.16, .20, .27) * (.7 + .3 * n.y)) + g) * mix(COLOR.g, 1., .25) + vec3(.35, .68, .95) * e * .9; }"
func face_(id: String, dept: String, clip: String, sz: Vector2) -> TextureRect:
	var r := UiKit.picture(faces.get(id), sz); r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED; r.clip_contents = true
	if faces.has(id): return r
	if asked.has(id): asked[id].append(r)
	else: asked[id] = [r]; _shoot(id, dept, clip)
	return r
func _shoot(id: String, dept: String, clip: String) -> void:
	var file := "res://models/%s.glb" % ("harbour" if dept == "" else "crew"); if not ResourceLoader.exists(file): return
	var vp := SubViewport.new(); vp.size = Vector2i(900, 560) if dept == "" else Vector2i(420, 420); vp.transparent_bg = true; vp.own_world_3d = true; vp.msaa_3d = Viewport.MSAA_4X; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(vp)
	var cam := Camera3D.new(); vp.add_child(cam); var s: Node3D = (load(file) as PackedScene).instantiate(); vp.add_child(s); cam.current = true
	if dept == "":
		cam.fov = 24.; cam.near = 100.; cam.far = 90000.; cam.look_at_from_position(Vector3(15500, 6600, 19500), Vector3(0, 500, 0)); var e := WorldEnvironment.new(); var v := Environment.new(); v.background_mode = Environment.BG_COLOR; v.background_color = Color(0, 0, 0, 0); v.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; v.ambient_light_color = Color(.45, .62, .85); v.ambient_light_energy = .30; v.tonemap_mode = Environment.TONE_MAPPER_ACES; e.environment = v; vp.add_child(e)
		var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-32, -28, 0); sun.light_color = Color(1, .92, .80); sun.light_energy = 1.9; sun.shadow_enabled = true; sun.directional_shadow_max_distance = 60000.; vp.add_child(sun)
		var K := {hull = Color(.46, .49, .52), dark = Color(.12, .13, .15), panel = Color(.10, .19, .34), lamp = Color(1, .82, .5), red = Color(.9, .2, .12)}
		for q: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
			for i in q.mesh.get_surface_count(): var o := q.mesh.surface_get_material(i); var n := StandardMaterial3D.new(); q.set_surface_override_material(i, n); var c: Color = K.get(str(o.resource_name) if o else "", K.hull); n.albedo_color = c; n.roughness = .62; n.metallic = .25; if o and o.resource_name in ["lamp", "red"]: n.emission_enabled = true; n.emission = c; n.emission_energy_multiplier = 1.6
	else:
		var rng := RandomNumberGenerator.new(); rng.seed = hash(id) ; var C: Array = CLOTH[dept]; var h := "hair%d" % rng.randi_range(0, 3); var x: String = {bridge = "cap", weapons = "headset", engine = "headset"}.get(dept, ""); if x == "cap": h = "hair1"
		var mat := ShaderMaterial.new(); var sh := Shader.new(); sh.code = LIT; mat.shader = sh; for q in [["suit", C[0]], ["trim", C[1]], ["skin", SKIN[rng.randi() % 5]], ["hair", HAIR[rng.randi() % 6]]]: mat.set_shader_parameter(q[0], Color(q[1]))
		for q: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false): var n := String(q.name); q.visible = n == "crew" or n == h or n == x or n == clip; q.material_override = mat
		var ap: AnimationPlayer = s.find_children("*", "AnimationPlayer", true, false)[0]; if ap.has_animation(clip): ap.play(clip); ap.seek(ap.current_animation_length * .45, true)
		cam.fov = 21.; cam.near = .1; cam.look_at_from_position(Vector3(.85, 1.16, 2.45) if hash(id) % 2 else Vector3(-.85, 1.16, 2.45), Vector3(0, .93, 0))
		ap.speed_scale = .001
	for i in 4: await get_tree().process_frame
	await RenderingServer.frame_post_draw; var im := vp.get_texture().get_image(); vp.queue_free(); if im == null or im.is_empty(): return
	im.fix_alpha_edges(); im.generate_mipmaps(); faces[id] = ImageTexture.create_from_image(im); for r in asked.get(id, []): if is_instance_valid(r): r.texture = faces[id]
	asked.erase(id)

# ------------------------------------------------------------------ the frame
func _process(dt: float) -> void:
	if not shown or size.x < 10.: return
	t += dt; phone = Gfx.touch and size.y < 560.; m = clampf(minf(size.x / 1600., size.y / 900.), .74, 1.7) if not Gfx.touch else .86 if phone else clampf(size.y / 800., .9, 1.3)
	for i in seen.size(): if i < places().size(): seen[i] = move_toward(seen[i], P(i, 4), dt * 22.)
	ring = minf(1., ring + dt * .8); var s := "%s %s %d %d %d %d %d %s" % [page, size, sel, act, op, side, pick, hash([war, res, staff, base])]
	if s != sig: sig = s; _build()
	_head_place(); if line and now_() - line_t > 2.6: line = ""; queue_redraw()
	if chart.visible: chart.queue_redraw()
func top() -> float: return 64. if Gfx.touch else z(80)
func left() -> float: return (76. if phone else 92.) if Gfx.touch and no() >= 0 and page in tabs else 0.
func _head_place() -> void:
	var h := top(); shut.text = "닫기" if Gfx.touch else "닫기   Esc"; shut.add_theme_font_size_override("font_size", int(17 if Gfx.touch else z(17))); shut.reset_size(); shut.size.y = 56. if Gfx.touch else z(42); shut.size.x = maxf(shut.size.x, 84.); shut.position = Vector2(size.x - shut.size.x - (14. if Gfx.touch else z(34)), (h - shut.size.y) / 2. - 1.); var x := 0.; var n := 0
	for k in tabs:
		var b: Button = tabs[k]; b.visible = no() >= 0 and page in tabs
		if Gfx.touch:
			var q := Vector2(left() - 14., minf(92., (size.y - h - 24.) / 4. - 8.)); b.text = ""; b.size = q; b.position = Vector2(10, h + 12 + n * (q.y + 8))
			if not b.has_meta("d"): b.set_meta("d", 1); b.draw.connect(func(): var c := HudBase.TX if not b.button_pressed else OURS.lightened(.4); var f := HudBase.letters(500); var w: String = {map = "지도", ops = "작전", staff = "부서장", base = "기지"}[k]; var g := minf(30., b.size.y * .38); b.draw_texture_rect(tex["t_" + k], Rect2(b.size.x / 2 - g / 2, b.size.y * .40 - g / 2 - 2, g, g), false, c); b.draw_string(f, Vector2(b.size.x / 2 - f.get_string_size(w, 0, -1, 15).x / 2, b.size.y * .84), w, 0, -1, 15, c))
		else: b.add_theme_font_size_override("font_size", int(z(17))); b.reset_size(); b.size.y = z(42); b.position = Vector2(x, h / 2. - z(21) - 1.); x += b.size.x + z(6)
		n += 1
	if not Gfx.touch: for k in tabs: tabs[k].position.x += (size.x - x) / 2.
func _draw() -> void:
	UiKit.wall(self, Rect2(Vector2.ZERO, size), .5); var h := top(); var s := h / 80.; UiKit.at(self, Rect2(0, 0, size.x, h), "head", s, Color(.72, .74, .78)); var x := 18. if Gfx.touch else z(40); var n := no() if no() >= 0 else int(war.get("can", 0)); var c := 24. if Gfx.touch else z(27)
	var name_: String = str(say("WAR", n, "name", WAR[n][0])) if n >= 0 and n < 6 else "전역"; var sz := int(22 if Gfx.touch else z(26))
	if no() >= 0: crest(self, Vector2(x + c, h / 2. - 2), c, int(war.get("side", 0))); x += c * 2 + 12.
	draw_string(HudBase.letters(700), Vector2(x, h / 2. + sz * .34), name_, 0, -1, sz, HudBase.TX); x += HudBase.letters(700).get_string_size(name_, 0, -1, sz).x + z(16)
	if no() < 0 and n >= 0 and n < 6: draw_string(HudBase.letters(400), Vector2(x, h / 2. + sz * .34), "%d번째 전역" % (n + 1), 0, -1, int(maxf(14, z(15))), SOFT)
	var r := shut.position.x - z(24); var cr := purse(); if cr >= 0 and not phone: var f := HudBase.letters(600); var q := int(20 if Gfx.touch else z(24)); var u := comma(cr); var w := f.get_string_size(u, 0, -1, q).x; draw_string(HudBase.letters(400), Vector2(r - z(20), h / 2. + sz * .34), "cr", 0, -1, int(maxf(13, z(15))), SOFT); draw_string(f, Vector2(r - z(28) - w, h / 2. + sz * .34), u, 0, -1, q, HudBase.TX)
func _build() -> void:
	if is_instance_valid(scroll): keep[scroll.get_meta("p", "")] = scroll.scroll_vertical
	scroll = null; for c in body.get_children(): body.remove_child(c); c.queue_free()
	var a := z(24) if not Gfx.touch else 12.; body.position = Vector2(left() + a, top() + a * .8); body.size = size - body.position - Vector2(a, a * .8); sky.visible = page == "map"; chart.visible = page == "map"; queue_redraw()
	match page:
		"side": _side()
		"map": _map()
		"ops": _oplist()
		"result": _result()
		"staff": _staff()
		"base": _base()
		"end": _end()
		"word": _word()
		"talk": _talk()
	if line: _say()
	if is_instance_valid(scroll): scroll.set_meta("p", page); var s := scroll; (func(): if is_instance_valid(s): s.scroll_vertical = keep.get(page, 0)).call_deferred()
func _say() -> void: pass
func fill(c: Control) -> Control: body.add_child(c); c.set_anchors_and_offsets_preset(PRESET_FULL_RECT); return c

# ------------------------------------------------------------------ 1: whose side
func _side() -> void:
	var n := int(war.get("can", 0)); var S := sides()
	if S.is_empty():
		var e: VBoxContainer = fill(V_()); e.alignment = BoxContainer.ALIGNMENT_CENTER; var want := int(war.get("want", -1)); var h = main.get("hud") if main else null
		for q in [["아직 부르는 곳이 없다" if want > 0 else "지금 열린 전역이 없다", 24, HudBase.TX, 700]] + ([["공훈 %d부터 전쟁에 나갈 수 있다. 지금 %d." % [MissionUI.NEED[want - 1], h.quests.merit], 17, HudBase.TX, 400], ["항구 게시판의 임무를 마치면 공훈이 오른다.", 17, SOFT, 400]] if want > 0 and h else []): var l := L_(q[0], q[1], q[2], q[3]); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; e.add_child(l)
		return
	var v: VBoxContainer = fill(V_(14)); var host := int(war.get("mode", 0)) == 0; var cards := H_(20); tall(cards); v.add_child(cards)
	for i in S.size():
		var p := int(S[i]); var on := p == side; var b := Button.new(); press_(b, "", on); wide(b); tall(b); b.disabled = not host; b.pressed.connect(func(): side = p; sig = ""; _sfx("click", -6.)); cards.add_child(b)
		var h := H_(18); inside(b, h, 22, 20); if i % 2 and not phone: h.layout_direction = Control.LAYOUT_DIRECTION_RTL
		var fr := box_("box", 10); fr.custom_minimum_size.x = z(150 if phone else 236); h.add_child(fr); var col := V_(0); fr.add_child(col); var fc := face_("power%d" % p, DEPT[clampi(p, 0, 4)], ["salute", "idle", "tablet", "look", "wave"][clampi(p, 0, 4)], Vector2(0, z(120))); tall(fc); col.add_child(fc)
		if not phone: col.add_child(UiKit.picture(UiKit.pic("ship_" + SHIP[clampi(p, 0, 4)]), Vector2(0, z(92))))
		var w := V_(8); wide(w); w.layout_direction = Control.LAYOUT_DIRECTION_LTR; h.add_child(w); var hd := H_(12); w.add_child(hd); hd.add_child(crest_(p, 58)); var nm := V_(0); wide(nm); hd.add_child(nm); nm.add_child(L_(power(p), 23, HudBase.TX, 700, true)); var who := _who(p); if who: nm.add_child(L_(who, 14, TINT[clampi(p, 0, 4)].lightened(.35), 500, true))
		var line_ := "\n".join(voice(say("WAR", n, "hire", power(p, "say")), p)); w.add_child(gap_(2)); w.add_child(L_(line_ if line_ else "함께 싸울 함장을 찾고 있다.", 18, Color(.94, .92, .84), 400, true)); var sp := Control.new(); sp.mouse_filter = MOUSE_FILTER_IGNORE; tall(sp); w.add_child(sp)
		var foe: int = int(S[1 - i]) if S.size() == 2 and n < 5 else -1; if foe >= 0: var fo := H_(8); w.add_child(fo); fo.add_child(L_("맞서는 쪽", 14, SOFT)); fo.add_child(crest_(foe, 30)); fo.add_child(L_(power(foe), 15, HudBase.TX, 500))
	var low := H_(20); v.add_child(low); var r := box_("box", 20); wide(r, 1.25); low.add_child(r); var rv := V_(3); r.add_child(rv); rv.add_child(L_("이 전역의 규칙", 14, EDGE, 600)); rv.add_child(L_(" ".join(voice(say("WAR", n, "rule", WAR[n][2]), 0)), 17, HudBase.TX, 400, true))
	var k := box_("box", 20); wide(k, 1.); low.add_child(k); var kv := V_(3); k.add_child(kv); kv.add_child(L_("앞에서 물려받는 것", 14, EDGE, 600)); for s in _heir().slice(0, 2 if phone else 4): kv.add_child(L_(s[0], 16, s[1], 400, true))
	var g := V_(6); g.alignment = BoxContainer.ALIGNMENT_CENTER; low.add_child(g); var ok := B_("방장이 고르는 중" if not host else "편을 고르세요" if side < 0 else "%s 편에 선다" % power(side, "short"), join, side >= 0 and host, 19); ok.name = "Join"; ok.disabled = side < 0 or not host; ok.custom_minimum_size = Vector2(z(250), maxf(z(58), 60)); g.add_child(ok); var nt := L_("끝날 때까지 바꿀 수 없다", 14, SOFT); nt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; g.add_child(nt)
func _who(p: int) -> String: return str(say("WAR", 5, "me", {}).get("who", "")) if p == 4 else power(p, "who")
func _heir() -> Array:                               ## what the campaigns behind us left
	var g: Dictionary = war.get("leg", {}); var E: Array = g.get("end", []); var L := []; var n := (no() if no() >= 0 and int(war.get("end", 0)) else int(war.get("can", 0)) - 1)
	if int(war.get("end", 0)) == 0 and n >= 0 and n < E.size() and int(E[n]): L.append(["%s: %s" % [say("WAR", n, "name", WAR[n][0]), ["", "승리. 얻은 땅을 그대로 갖고 간다", "휴전. 갈라진 땅은 그대로다", "패배. 잃은 땅에서 시작한다"][clampi(int(E[n]), 0, 3)]], [SOFT, GN, HudBase.TX, HudBase.RD.lightened(.25)][clampi(int(E[n]), 0, 3)]])
	var H: Array = g.get("held", []); if n >= 0 and n < H.size() and int(H[n]): L.append(["우리 땅 %d곳" % int(H[n]), GN])
	if int(g.get("debt", 0)): L.append(["갚을 빚이 있다. 분대 하나를 빌렸다", EDGE])
	if int(g.get("own", 0)): L.append(["내 기지와 내 깃발", TINT[4]])
	if int(g.get("losses", 0)) >= 2: L.append(["두 번 내리 졌다. 도와주겠다는 데가 있다", EDGE])
	if L.is_empty(): L.append(["없음. 여기서 시작한다", SOFT])
	return L

# ------------------------------------------------------------------ 2: the map
func _map() -> void:
	if places().is_empty(): return
	var sheet := Gfx.touch and not phone; var r := Rect2(body.position, body.size); var w := z(452) if not Gfx.touch else maxf(380., size.x * .44); var low := 306. * m if sheet else 0.; var strip := z(58) if not phone else 0.
	var f := Rect2(r.position + Vector2(0, strip + z(10) if strip else 0.), Vector2(r.size.x - (0. if sheet else w + z(18)), r.size.y - low - strip - (z(10) if strip else 0.) - (12. if sheet else 0.)))
	if strip: var s := _strip(); body.add_child(s); s.position = Vector2.ZERO; s.size = Vector2(f.size.x, strip)
	if f != field:
		field = f; _project(); for c in [sky, chart]: c.position = f.position; c.size = f.size
	sky.queue_redraw(); var p := box_("box", 20); body.add_child(p)
	if sheet: p.position = Vector2(0, r.size.y - low); p.size = Vector2(r.size.x, low); _sheet(p)
	else: p.position = Vector2(r.size.x - w, 0); p.size = Vector2(w, r.size.y); _column(p)
func _strip() -> Control:                            ## how far the war has come: turns, and what is still needed
	var p := box_("pane", 14); var h := H_(16); p.add_child(h); var tn := int(war.get("turn", 0)); var cap := maxi(1, int(war.get("cap", 36))); h.add_child(L_("턴 %d / %d" % [tn, cap], 20, HudBase.TX, 700)); var g := Control.new(); wide(g); g.mouse_filter = MOUSE_FILTER_IGNORE; h.add_child(g)
	g.draw.connect(func():
		var y := g.size.y / 2.; var q := z(9); UiKit.plate(g, Rect2(0, y - q, g.size.x, q * 2), "trough"); var x0 := 6.; var W := g.size.x - 12.
		for i in cap: var a := x0 + W * i / cap; var o := i % 6 == 5; g.draw_rect(Rect2(a + 1, y - q + 5, W / cap - 2, q * 2 - 10), (OURS.darkened(.15) if i < tn else Color(.15, .18, .20)) if not o else (EDGE.darkened(.2) if i < tn else Color(.42, .20, .13))))
	var need := [["k3", got([3]), 1], ["k2", got([1, 2, 4, 5]), 3]]; h.add_child(L_("본거지까지", 14, SOFT))
	for n in need: h.add_child(icon_(n[0], 22, HudBase.TX)); h.add_child(L_("%d / %d" % [mini(n[1], n[2]), n[2]], 17, GN if n[1] >= n[2] else HudBase.TX, 600))
	var lost := int(war.get("lost", 0)); if lost: h.add_child(L_("잃은 땅 %d / 3" % lost, 16, HudBase.RD.lightened(.25), 600))
	if int(war.get("offer", 0)) or int(war.get("pact", 0)): var b := B_("전할 말이 왔다", turn.bind("talk"), true, 15); b.name = "Talk"; b.custom_minimum_size.y = z(40) if not Gfx.touch else 56.; h.add_child(b)
	return p
func _name(v: Control, sz := 23.) -> void:           ## what the place is
	var own := P(sel, 3) == 2; var h := H_(12); v.add_child(h); var r := Control.new(); r.custom_minimum_size = Vector2(z(92), z(92)); r.mouse_filter = MOUSE_FILTER_IGNORE; h.add_child(r); var i := sel
	r.draw.connect(func():
		if i >= places().size(): return
		var c := r.size / 2.
		if own: UiKit.disc(r, c, z(42), "_on"); r.draw_texture_rect(tex["k%d" % P(i, 2)], Rect2(c - Vector2.ONE * z(20), Vector2.ONE * z(40)), false, Color.WHITE)
		else: ring_(r, c, z(39), P(i, 4), P(i, 4), 20. if P(i, 2) == 0 else 60., EDGE, z(9)); var f := HudBase.letters(700); var s := str(P(i, 4)); r.draw_string(f, c + Vector2(-f.get_string_size(s, 0, -1, int(z(25))).x / 2., z(5)), s, 0, -1, int(z(25)), HudBase.TX); var u := HudBase.letters(400); r.draw_string(u, c + Vector2(-u.get_string_size("방어", 0, -1, maxi(11, int(z(12)))).x / 2., z(20)), "방어", 0, -1, maxi(11, int(z(12))), SOFT))
	var q := V_(1); q.alignment = BoxContainer.ALIGNMENT_CENTER; wide(q); h.add_child(q); q.add_child(L_(title(sel), sz, HudBase.TX, 700, true)); var who := int(war.get("side", 0)) if own else int(war.get("foe", 3)); q.add_child(L_("%s · %s" % [_kind(P(sel, 2), 0), power(who)], 15, OURS if own else EDGE.lightened(.2), 500, true)); q.add_child(L_(_kind(P(sel, 2), 1), 14, SOFT, 400, true))
	if own and P(sel, 5): q.add_child(L_("%d턴 뒤 적이 닿는다" % P(sel, 5) if P(sel, 5) > 0 else "적이 닿았다. 지켜야 한다", 15, HudBase.RD.lightened(.25), 600, true))
static func _kind(k: int, i: int) -> String:
	var v: Variant = text().get("PLACE"); if v is Array and k < v.size(): v = v[k]; if v is Dictionary: return str(v.get(["name", "gives"][i], KIND[k][i]))
	if v is Array and i < v.size(): return str(v[i])
	return KIND[k][i]
func _line(a: int) -> String:                        ## how long, and what for
	if P(sel, 3) == 2: return "%d분 · %s" % [ACT[a][1], "이기면 공세가 멈춘다" if a == SKIRMISH else ACT[a][2]]
	return "%d분 · %s" % [ACT[a][1], ACT[a][2]]
func _opname(o: int) -> String: var L: Variant = text().get("OPS"); return str(L[no()][o].get("name", "작전 %d" % (o + 1))) if L is Array and no() < L.size() and o < L[no()].size() else "작전 %d" % (o + 1)
const SORT := {survey = "촬영", rescue = "구조", salvage = "인양", courier = "배송", hunt = "토벌", escort = "선단 호위", raid = "보급선 습격", scout = "잠입 정찰", run = "봉쇄 뚫기", capture = "나포", wounded = "부상자 이송"}
func _opword(o: int, k: String) -> String:
	var L: Variant = text().get("OPS"); var v: Variant = L[no()][o].get(k, "") if L is Array and no() < L.size() and o < L[no()].size() else ""
	return SORT.get(v, "") if k == "kind" else "\n".join(voice(v, mine()))
func _column(p: PanelContainer) -> void:             ## with a mouse: everything about the place in one column
	var v := V_(8); p.add_child(v); _name(v); var s := scroll_(); v.add_child(s); var l := V_(5); wide(l); s.add_child(l); var now := _act(); var n := 0
	for a in acts(sel):
		n += 1; var w := why(a, sel); var b := Button.new(); press_(b, "", a == now); b.custom_minimum_size.y = maxf(z(66), 60. if Gfx.touch else 0.); b.pressed.connect(choose.bind(a)); l.add_child(b); var h := H_(12); inside(b, h, 12, 5); h.add_child(badge("a%d" % a, 46, "_off" if w and a != JOB else "_on" if big(a) else "", HudBase.TX if not w or a == JOB else Color(.50, .55, .58))); var q := V_(0); q.alignment = BoxContainer.ALIGNMENT_CENTER; wide(q); h.add_child(q)
		var O := ops_at(sel); var nm: String = ACT[a][0] + (("  " + _opname(op if op >= 0 else int(O[0][0]))) if a == OP and O.size() else ""); var tl := L_(nm, 17, HudBase.TX if not w or a == JOB else SOFT, 600); tl.clip_text = true; tl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS; q.add_child(tl); q.add_child(L_(w if w else _line(a), 14, Color(.92, .66, .52) if w and a != JOB else SOFT.lightened(.15))); if not Gfx.touch: h.add_child(L_(str(n), 14, Color(.45, .52, .56)))
	if now >= 0 and big(now) or P(sel, 3) == 1: v.add_child(L_("함대전 준비", 14, EDGE, 600)); v.add_child(_preps(false))
	v.add_child(_buttons(now))
func _preps(tiles: bool) -> Control:
	var h := H_(6); var have := int(war.get("prep", 0))
	for i in 3:
		var on := bool(have & PREP[i][0]); var b := Button.new(); press_(b, "", on); wide(b); b.tooltip_text = PREP[i][2]; b.custom_minimum_size.y = maxf(z(62), 60 if Gfx.touch else 0.); b.disabled = on or int(war.get("mode", 0)) > 0; b.pressed.connect(prepare.bind(i)); h.add_child(b); var q := H_(8); inside(b, q, 10, 4); q.add_child(icon_("yes" if on else "p%d" % PREP[i][0], 24, OURS if on else HudBase.TX)); var v := V_(0); v.alignment = BoxContainer.ALIGNMENT_CENTER; wide(v); q.add_child(v); v.add_child(L_(PREP[i][1], 16, HudBase.TX, 600)); v.add_child(L_(PREP[i][2] if tiles else "마침" if on else "승산 +8%" if not war.has("pc") else "%s cr" % comma(war.pc[i]), 14, OURS if on else SOFT.lightened(.1), 400, tiles))
	return h
func _buttons(now: int) -> Control:
	var h := H_(8); var w := why(now, sel) if now >= 0 else ""; var J := int(war.get("J", -1))
	if J >= 0:
		var b := B_("%s로 가는 중" % short(J) if waiting() else "%s에서 진행 중" % short(J), close); wide(b, 1.6); b.disabled = true; h.add_child(b); if waiting(): var x := B_("그만둔다", send.bind("war drop", "unlock"), false, 16); x.name = "Drop"; wide(x); h.add_child(x)
		return h
	if now < 0 and why(JOB, sel) and P(sel, 3) == 1 and reach(sel) and act == JOB: now = JOB
	if now < 0: var b := B_("지금은 할 일이 없다", close); wide(b); b.disabled = true; h.add_child(b); return h
	if big(now): var k := B_("참모에게 맡기기  %d%%" % odds(sel), hand_over, false, 16); k.name = "Hand"; k.tooltip_text = "직접 싸우지 않고 결과만 받는다. 배를 더 잃는다"; k.disabled = w != ""; wide(k, 1.35); h.add_child(k)
	var b := B_("게시판 보기" if now == JOB else "가기", go, w == "" or now == JOB, 19); b.name = "Go"; b.disabled = w != "" and now != JOB; wide(b); h.add_child(b); return h
func _sheet(p: PanelContainer) -> void:              ## with fingers: a tray under the map, big keys side by side
	var v := V_(10); p.add_child(v); var h := H_(14); tall(h); v.add_child(h); var a_ := V_(4); a_.custom_minimum_size.x = z(330); a_.alignment = BoxContainer.ALIGNMENT_CENTER; h.add_child(a_); _name(a_, 21); var now := _act()
	for a in acts(sel):
		var w := why(a, sel); var b := Button.new(); press_(b, "", a == now); wide(b); b.pressed.connect(choose.bind(a)); h.add_child(b); var q := V_(3); q.alignment = BoxContainer.ALIGNMENT_CENTER; inside(b, q, 12, 8); var c := badge("a%d" % a, 46, "_off" if w and a != JOB else "_on" if big(a) else "", HudBase.TX if not w or a == JOB else Color(.50, .55, .58)); c.size_flags_horizontal = SIZE_SHRINK_CENTER; q.add_child(c); var O := ops_at(sel)
		for s in [[ACT[a][0] if not (a == OP and O.size()) else _opname(op if op >= 0 else int(O[0][0])), 17, HudBase.TX if not w or a == JOB else SOFT, 600], [w if w else _line(a).replace(" · ", "\n"), 14, Color(.92, .66, .52) if w else SOFT.lightened(.15), 400]]: var l := L_(s[0], s[1], s[2], s[3], true); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; q.add_child(l)
	var d := H_(14); v.add_child(d); var pr := _preps(false); wide(pr, 1.25); d.add_child(pr); var bt := _buttons(now); wide(bt); d.add_child(bt)
func _project() -> void:                             ## the places as they lie in space, from whichever side spreads them best
	var S := []; for i in places().size(): var s: Dictionary = Space.systems[P(i, 0)]; S.append(s.at)
	var pad := Vector4(z(80), z(56), z(80), z(74)); var room := Vector2(field.size.x - pad.x - pad.z, field.size.y - pad.y - pad.w); var best := -1.; var B := Basis(); var lo := Vector2.ZERO; var k := 1.
	for iy in 24:
		for ip in 5:
			var b := Basis(Vector3.RIGHT, .3 + ip * .28) * Basis(Vector3.UP, iy * PI / 12.); var a := Vector2(1e9, 1e9); var e := -a; var Q := []; for s in S: var q: Vector3 = b * s; Q.append(Vector2(q.x, -q.y)); a = a.min(Q[-1]); e = e.max(Q[-1])
			var c := minf(room.x / maxf(.1, e.x - a.x), room.y / maxf(.1, e.y - a.y)); var near := 1e9; for i in Q.size(): for j in i: near = minf(near, Q[i].distance_to(Q[j]) * c)
			var home := 0.; for i in Q.size(): if P(i, 2) == 0: home += (Q[i].x - (a.x + e.x) / 2.) * c * (-1. if P(i, 3) == 2 else 1.)
			var v := minf(near, z(118)) + .06 * home + .05 * minf(room.x, (e.x - a.x) * c); if v > best: best = v; B = b; k = c; lo = (a + e) / 2.
	per_ly = k; var mid := Vector2(pad.x, pad.y) + room / 2.; var at := func(p: Vector3) -> Vector2: var q := B * p; return (Vector2(q.x, -q.y) - lo) * k + mid
	spots = S.map(at); var gap := z(112)
	for n in 60:                                     # those that would lie on top of each other are moved apart a little
		for i in spots.size():
			for j in i: var d: Vector2 = spots[i] - spots[j]; var l := d.length(); if l < gap: var u := (d / l if l > 1. else Vector2.from_angle(i * 2.4)) * (gap - l) * .5; spots[i] += u; spots[j] -= u
			spots[i] = spots[i].clamp(Vector2(pad.x, pad.y), field.size - Vector2(pad.z, pad.w))
	stars = []
	for s in Space.systems:
		if s.cat: continue
		var q: Vector2 = at.call(s.at); if Rect2(Vector2.ZERO, field.size).has_point(q): stars.append([q, s.stars[0].col, clampf(.7 + pow(s.stars[0].lum, .16) * .7, .7, 2.4)])
	_label()
func _label() -> void:                               ## where the names go: under the place, unless something is there already
	names = []; var f := HudBase.letters(600); var sz := maxi(13, int(z(15))); var taken: Array = spots.map(func(p): return Rect2(p - Vector2.ONE * z(36), Vector2.ONE * z(72)))
	for i in spots.size():
		var w := f.get_string_size(short(i), 0, -1, sz).x; var L := [Vector2(-w / 2, z(42)), Vector2(-w / 2, -z(42) - sz * 1.3), Vector2(z(44), -sz * .6), Vector2(-z(44) - w, -sz * .6)]; var best := Rect2(); var v := 1e9
		for q in L.size():
			var r := Rect2(spots[i] + L[q], Vector2(w, sz * 1.35)); var c := q * 4.; for x in taken: c += r.intersection(x).get_area()
			if not Rect2(Vector2.ZERO, field.size).grow(-z(18)).encloses(r): c += 9000.
			for n in places()[i][6]: var d: Vector2 = spots[int(n)] - spots[i]; for s in 6: if r.has_point(spots[i] + d * (s + 1.) / 8.): c += 150.
			if c < v: v = c; best = r
		names.append(best); taken.append(best)
func _sky() -> void:
	var r := Rect2(Vector2.ZERO, sky.size); UiKit.at(sky, r.grow(-8), "panel", minf(1., m)); var q := r.grow(-z(18)); sky.draw_rect(q, Color(.010, .017, .027)); for c in cloud: sky.draw_texture_rect(c, q, false); if not c.changed.is_connected(sky.queue_redraw): c.changed.connect(sky.queue_redraw)
	var R := RandomNumberGenerator.new(); R.seed = 5 + no(); for i in 420: var p := q.position + Vector2(R.randf(), R.randf()) * q.size; sky.draw_circle(p, R.randf_range(.4, 1.1), Color(.75, .85, 1, R.randf_range(.10, .5)))
	for s in stars: if q.grow(-4).has_point(s[0]): sky.draw_texture_rect(glow, Rect2(s[0] - Vector2.ONE * s[2] * 4., Vector2.ONE * s[2] * 8.), false, Color(s[1], .30)); sky.draw_circle(s[0], s[2], Color(s[1], .75), true, -1., true)
	for i in spots.size(): var own := P(i, 3) == 2; var g := z(180); sky.draw_texture_rect(glow, Rect2(spots[i] - Vector2(g, g), Vector2(g, g) * 2.), false, Color(OURS if own else EDGE.darkened(.1), .15 if own else .13))
	for i in 4: var e := z(70); var n: Vector2 = [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)][i]; for k in 10: var a := e * k / 10.; var o := e / 10.; var c := Color(0, 0, 0, .30 * (1. - k / 10.)); sky.draw_rect(Rect2(q.position.x + a if n.x > 0 else q.end.x - a - o, q.position.y, o, q.size.y) if n.x else Rect2(q.position.x, q.position.y + a if n.y > 0 else q.end.y - a - o, q.size.x, o), c)
	for i in spots.size():
		for n in places()[i][6]:
			var j := int(n); if j < i and places()[j][6].any(func(x): return int(x) == i) or j == i: continue
			var a: Vector2 = spots[i]; var b: Vector2 = spots[j]; var u := (b - a).normalized() * z(38); a += u; b -= u; var x := P(i, 3); var y := P(j, 3)
			if x == y: UiKit.cable(sky, PackedVector2Array([a, b]), Color(OURS, .8) if x == 2 else Color(EDGE.darkened(.35), .55))
			else: var c := (a + b) / 2.; UiKit.cable(sky, PackedVector2Array([a, c]), Color(OURS, .95) if x == 2 else EDGE); UiKit.cable(sky, PackedVector2Array([c, b]), Color(OURS, .95) if y == 2 else EDGE); var h := z(9); sky.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -h - 3), c + Vector2(h + 3, 0), c + Vector2(0, h + 3), c + Vector2(-h - 3, 0)]), Color(.02, .02, .03)); sky.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -h), c + Vector2(h, 0), c + Vector2(0, h), c + Vector2(-h, 0)]), Color(1, .86, .62))
	var ly := 5. if per_ly * 5. < q.size.x * .3 else 2.; var o := Vector2(q.position.x + z(18), q.end.y - z(16)); sky.draw_line(o, o + Vector2(ly * per_ly, 0), Color(SOFT, .8), 1.6, true); for x in [0., ly * per_ly]: sky.draw_line(o + Vector2(x, -4), o + Vector2(x, 4), Color(SOFT, .8), 1.6, true)
	sky.draw_string(HudBase.letters(400), o + Vector2(ly * per_ly + 9, 5), "%d광년" % int(ly), 0, -1, maxi(12, int(z(13))), Color(SOFT, .9))
func _chart() -> void:
	var f := HudBase.letters(600); var sz := maxi(13, int(z(15))); if spots.size() != places().size() or seen.size() != spots.size(): return
	for i in spots.size():
		var p: Vector2 = spots[i]; var own := P(i, 3) == 2; var k := P(i, 2); var r := z(26 if k else 31); var near := own or reach(i); var w: int = P(i, 5) if own else 0; var c := Color.WHITE if near else Color(.62, .62, .66)
		if w: var u := .5 + .5 * sin(t * (7. if w < 2 else 4.)); chart.draw_texture_rect(glow, Rect2(p - Vector2.ONE * r * 2.6, Vector2.ONE * r * 5.2), false, Color(1, .2, .1, .30 + .40 * u))
		UiKit.disc(chart, p, r, "_on" if own else "_go" if near else "_dead", c); chart.draw_texture_rect(tex["k%d" % k], Rect2(p - Vector2.ONE * r * .55, Vector2.ONE * r * 1.1), false, Color(1, 1, 1, 1. if near else .55))
		if not own: ring_(chart, p, r + z(8), seen[i], seen[i], 20. if k == 0 else 60., EDGE if near else Color(.55, .40, .30), z(7))
		if i == sel or i == over: var g := r + z(17); var h := g * .42; var q := Color.WHITE if i == sel else Color(1, 1, 1, .45); for e in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]: chart.draw_polyline(PackedVector2Array([p + e * g - Vector2(e.x * h, 0), p + e * g, p + e * g - Vector2(0, e.y * h)]), q, 2.4, true)
		if w: _flag(p + Vector2(r * .95, -r * 1.0), str(w) if w > 0 else "!", HudBase.RD)
		if not own and near and ops_at(i).size(): var q := p + Vector2(-r * 1.05, -r * 1.05); UiKit.node(chart, q, z(26)); chart.draw_texture_rect(tex.a0, Rect2(q - Vector2.ONE * z(7), Vector2.ONE * z(14)), false, Color(1, .92, .7))
		if int(war.get("J", -1)) == i: _flag(p + Vector2(0, -r * 1.75), "진행 중", OURS.darkened(.35))
		if i < names.size(): var n: Rect2 = names[i]; var y := n.position + Vector2(0, sz); chart.draw_string_outline(f, y, short(i), 0, -1, sz, 6, Color(0, 0, 0, .85)); chart.draw_string(f, y, short(i), 0, -1, sz, HudBase.TX if near else Color(.62, .68, .72))
	if line: var w := f.get_string_size(line, 0, -1, int(z(17))).x; var b := Rect2(chart.size.x / 2 - w / 2 - 22, chart.size.y - z(78), w + 44, z(44)); UiKit.plate(chart, b); chart.draw_string(f, b.position + Vector2(22, b.size.y / 2 + z(6)), line, 0, -1, int(z(17)), HudBase.RD.lightened(.3))
func _flag(p: Vector2, s: String, c: Color) -> void:
	var f := HudBase.letters(700); var q := maxi(13, int(z(15))); var w := maxf(f.get_string_size(s, 0, -1, q).x + z(12), z(24)); var r := Rect2(p - Vector2(w / 2, z(12)), Vector2(w, z(24))); chart.draw_rect(r.grow(2.5), Color(0, 0, 0, .85)); chart.draw_rect(r, c.darkened(.15)); chart.draw_rect(Rect2(r.position, Vector2(r.size.x, 2)), c.lightened(.4)); chart.draw_string(f, Vector2(p.x - f.get_string_size(s, 0, -1, q).x / 2, p.y + q * .36), s, 0, -1, q, Color.WHITE)
func _at(p: Vector2) -> int:
	var b := -1; var v := maxf(z(44), 40.)
	for i in spots.size(): var d: float = spots[i].distance_to(p); if d < v or i < names.size() and names[i].grow(4).has_point(p) and b < 0: v = minf(d, v); b = i
	return b
func _on_chart(e: InputEvent) -> void:
	if e is InputEventMouseMotion and not Gfx.touch: over = _at(e.position); chart.mouse_default_cursor_shape = CURSOR_POINTING_HAND if over >= 0 else CURSOR_ARROW
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed: var i := _at(e.position); if i >= 0: point(i) if i != sel or not e.double_click else go()

# ------------------------------------------------------------------ somebody speaks
func _person(into: Control, p: int, lines: Array, who := "") -> VBoxContainer:
	var h := H_(24); tall(h); into.add_child(h); var fr := box_("box", 10); fr.custom_minimum_size.x = z(150 if phone else 280); h.add_child(fr); var fc := face_("power%d" % p, DEPT[clampi(p, 0, 4)], ["salute", "idle", "tablet", "look", "wave"][clampi(p, 0, 4)], Vector2(0, z(120))); fr.add_child(fc)
	var v := V_(12); wide(v); h.add_child(v); var hd := H_(12); v.add_child(hd); hd.add_child(crest_(p, 54)); var nm := V_(0); wide(nm); hd.add_child(nm); nm.add_child(L_(power(p), 22, HudBase.TX, 700, true)); nm.add_child(L_(who if who else _who(p), 15, TINT[clampi(p, 0, 4)].lightened(.35), 500, true)); for l in lines: v.add_child(L_(str(l), 21, Color(.94, .92, .84), 400, true))
	return v
func _middle(w: float, h: float) -> VBoxContainer:
	var p := box_("panel", 34); body.add_child(p); var s := Vector2(minf(body.size.x, z(w)), minf(body.size.y, z(h))); p.size = s; p.position = (body.size - s) / 2.; var v := V_(16); p.add_child(v); return v
func _word() -> void:                                ## the first words of a campaign
	var v := _middle(1040, 470); _person(v, mine(), voice(say("WAR", no(), "open", ""), mine())); var b := B_("지도를 편다", turn.bind("map"), true, 19); b.name = "Next"; v.add_child(b)
func _talk() -> void:                                ## help after two defeats; in the last campaign those who may still come over
	var P_ := range(4).filter(func(i): return int(war.get("pact", 0)) >> i & 1); var row: HBoxContainer = fill(H_(18)); var at := maxi(0, [9, 18, 27].filter(func(x): return x <= int(war.get("turn", 0))).size() - 1)
	if int(war.get("offer", 0)):
		var c := box_("panel", 30); wide(c); row.add_child(c); var v := V_(14); c.add_child(v); _person(v, _friend(), ["두 번 내리 졌다고 들었다. 분대 하나를 빌려줄 수 있다. 값은 나중에 받겠다."]); var b := B_("빌린다", send.bind("war help"), true); b.name = "Help"; v.add_child(b); v.add_child(B_("괜찮다", turn.bind("map")))
	for p in P_:
		var c := box_("panel", 30); wide(c); row.add_child(c); var v := V_(12); c.add_child(v); var T: Variant = say("WAR", 5, "talk", []); var q: Variant = T[at].ask if T is Array and at < T.size() else ""; var w: Container = _person(v, p, []) if P_.size() < 2 else v
		if P_.size() > 1: var hd := H_(12); v.add_child(hd); hd.add_child(crest_(p, 54)); var nm := V_(0); wide(nm); hd.add_child(nm); nm.add_child(L_(power(p), 21, HudBase.TX, 700, true)); nm.add_child(L_(_who(p), 15, TINT[p].lightened(.35), 500, true))
		for l in voice(q, p): var x := L_(l, 19, Color(.94, .92, .84), 400, true); w.add_child(x)
		var sp := Control.new(); tall(sp); sp.mouse_filter = MOUSE_FILTER_IGNORE; v.add_child(sp); var a := B_("분대를 받는다", _pact.bind(p, 1), true); a.name = "Pact%d" % p; v.add_child(a); v.add_child(B_("공세 한 번을 막아 달라", _pact.bind(p, 0)))
	if row.get_child_count() == 0: _middle(700, 240).add_child(L_("지금은 온 말이 없다", 20, SOFT, 500, true))
func _pact(p: int, squad: int) -> void:
	var T: Variant = say("WAR", 5, "talk", []); var at := maxi(0, [9, 18, 27].filter(func(x): return x <= int(war.get("turn", 0))).size() - 1); send("war pact %d %d" % [p, squad]); turn("map"); if T is Array and at < T.size(): note("\n".join(voice(T[at].get("yes", ""), p)))
func _friend() -> int:
	for i in [3, 1, 2, 0]: if i != mine() and i != int(war.get("foe", -1)): return i
	return 0
# ------------------------------------------------------------------ 3: the operations
func _ops() -> Array:                                ## [which, where, 0 open 1 done 2 not yet]
	var L := []; var O: Array = war.get("O", []); var T: Variant = text().get("OPS"); var n: int = T[no()].size() if T is Array and no() >= 0 and no() < T.size() else 0; var had := {}
	for o in O: had[int(o[0])] = 1; L.append([int(o[0]), int(o[1]), 1 if int(o[2]) == 1 else 2 if int(o[2]) == 2 else 0 if int(o[1]) >= 0 and int(o[1]) < places().size() and P(int(o[1]), 3) == 1 and reach(int(o[1])) else 2])
	for i in n: if not had.has(i): L.append([i, -1, 2])
	var R := []; for s in [0, 2, 1]: R.append_array(L.filter(func(o): return o[2] == s))
	return R
func _oplist() -> void:
	var L := _ops(); var h: HBoxContainer = fill(H_(18)); var a := box_("panel", 30); wide(a, 1.15); h.add_child(a); var s := scroll_(); a.add_child(s); var v := V_(6); wide(v); s.add_child(v); var was := -1; pick = clampi(pick, 0, maxi(0, L.size() - 1))
	if L.is_empty(): v.add_child(L_("작전이 아직 없다", 18, SOFT))
	for i in L.size():
		var o: Array = L[i]
		if o[2] != was:
			was = o[2]; if i: v.add_child(gap_(4))
			v.add_child(L_("%s  %d" % [["지금 할 수 있다", "끝냈다", "아직 갈 수 없다"][was], L.filter(func(x): return x[2] == was).size()], 15, [EDGE, GN, SOFT][was], 600))
		var b := Button.new(); press_(b, "_mine" if o[2] == 0 else "", i == pick); b.custom_minimum_size.y = maxf(z(60), 60. if Gfx.touch else 0.); b.pressed.connect(func(): pick = i; sig = ""; _sfx("click", -8.)); v.add_child(b); var q := H_(14); inside(b, q, 16, 4); q.add_child(icon_(["a0", "yes", "lock"][o[2]], 26, [Color(1, .9, .7), GN, Color(.5, .56, .6)][o[2]])); q.add_child(wide(L_(_opname(o[0]) if o[2] != 2 else "아직 모르는 일", 18, HudBase.TX if o[2] != 2 else SOFT, 600))); q.add_child(L_(short(o[1]) if o[2] == 0 and o[1] >= 0 and o[1] < places().size() else "", 15, SOFT.lightened(.1)))
	var c := box_("box", 28); wide(c); h.add_child(c); if L.is_empty(): return
	var o: Array = L[pick]; var w := V_(10); c.add_child(w); var hd := H_(14); w.add_child(hd); hd.add_child(badge("a0", 64, ["_on", "_can", "_off"][o[2]])); var ht := V_(0); wide(ht); hd.add_child(ht); ht.add_child(L_(_opname(o[0]) if o[2] != 2 else "아직 모르는 일", 25, HudBase.TX, 700, true)); var kd := _opword(o[0], "kind") if o[2] != 2 else ""; ht.add_child(L_(("%s · " % kd if kd else "") + "10분", 15, SOFT, 400, true)); var place: int = o[1] if o[1] < places().size() and o[2] == 0 else -1
	var tx: Control = scroll_() if phone else V_(); tall(tx); w.add_child(tx); var tv: Node = tx if tx is VBoxContainer else V_(); if tv != tx: wide(tv); tx.add_child(tv)
	if o[2] < 2 and not phone: var fc := face_("power%d" % mine(), DEPT[clampi(mine(), 0, 4)], ["salute", "idle", "tablet", "look", "wave"][clampi(mine(), 0, 4)], Vector2(z(170), z(170))); var fr := box_("box", 8); fr.size_flags_horizontal = SIZE_SHRINK_BEGIN; fr.add_child(fc); tv.add_child(fr)
	tv.add_child(L_("앞의 일을 더 끝내면 말해 줄 사람이 있다." if o[2] == 2 else _opword(o[0], "done" if o[2] == 1 else "ask") if _opword(o[0], "ask") else "브리핑은 현장에서 듣는다.", 18, Color(.94, .92, .84), 400, true)); tv.add_child(gap_(8))
	if place >= 0:
		var pr := H_(12); tv.add_child(pr); pr.add_child(badge("k%d" % P(place, 2), 48)); var pv := V_(0); wide(pv); pr.add_child(pv); pv.add_child(L_(title(place), 17, HudBase.TX, 600, true)); pv.add_child(L_("%s · 성공하면 방어 -30" % _kind(P(place, 2), 0) if o[2] != 1 else _kind(P(place, 2), 0), 15, SOFT, 400, true))
	if o[2] == 0: var g := B_("지도에서 보기", _do.bind(pick), true); g.name = "See"; w.add_child(g)
	elif o[2] == 2: w.add_child(L_("작전 둘을 끝내면 다음 셋이 열린다", 16, Color(.92, .66, .52), 500, true))

# ------------------------------------------------------------------ 4: what came of it
func _result() -> void:
	var h: HBoxContainer = fill(H_(20)); var a := int(res.get("act", 0)); var won := bool(int(res.get("won", 0))); var i := int(res.get("place", -1)); var ok := i >= 0 and i < places().size(); var ours := ok and int(res.get("owner", P(i, 3))) == 2; var held := a == GUARD or a == SKIRMISH and ours
	var l := box_("panel", 34); wide(l, 1.05); h.add_child(l); var g := Control.new(); g.mouse_filter = MOUSE_FILTER_IGNORE; g.custom_minimum_size.y = z(200); l.add_child(g); var st := face_("station", "", "", Vector2.ZERO); g.add_child(st); st.set_anchors_and_offsets_preset(PRESET_FULL_RECT); st.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; st.self_modulate = Color(.62, .70, .78, .55); var rg := Control.new(); rg.mouse_filter = MOUSE_FILTER_IGNORE; g.add_child(rg); rg.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	rg.draw.connect(func():
		var c := rg.size / 2.; var r := minf(rg.size.x, rg.size.y) * .40; var e := 1. - pow(1. - ring, 3.); var def := float(res.get("def", 0)); var was := float(res.get("was", def)); var v := lerpf(was, def, e); var took := won and a in [FLEET, LAST]
		rg.draw_texture_rect(glow, Rect2(c - Vector2.ONE * r * 1.25, Vector2.ONE * r * 2.5), false, Color(0, 0, 0, .75)); var f := HudBase.letters(700)
		if took or held: UiKit.disc(rg, c, r * .82, "_on" if won else "_go"); var q := r * .42; rg.draw_texture_rect(tex["k%d" % P(i, 2)] if ok else tex.flag, Rect2(c - Vector2.ONE * q, Vector2.ONE * q * 2.), false); rg.draw_arc(c, r, -PI / 2, -PI / 2 + TAU * e, 90, OURS if won else HudBase.RD, z(6), true); return
		ring_(rg, c, r, v, was, 20. if ok and P(i, 2) == 0 else 60., EDGE, z(20)); var s := str(roundi(v)); var sz := int(r * .62); rg.draw_string(f, c + Vector2(-f.get_string_size(s, 0, -1, sz).x / 2., sz * .30), s, 0, -1, sz, HudBase.TX); var u := HudBase.letters(500); var k := "방어 %+d" % int(def - was) if def != was else "방어 그대로"; var ks := int(z(18)); rg.draw_string(u, c + Vector2(-u.get_string_size(k, 0, -1, ks).x / 2., sz * .30 + ks * 1.7), k, 0, -1, ks, EDGE if def < was else SOFT))
	(func():
		while is_instance_valid(rg) and ring < 1.: rg.queue_redraw(); await get_tree().process_frame
		if is_instance_valid(rg): rg.queue_redraw()).call()
	var c := box_("box", 28); wide(c); h.add_child(c); var v := V_(8); c.add_child(v); var head: String = ["해냈다" if won else "실패했다", "의뢰를 끝냈다" if won else "의뢰를 놓쳤다", "막아 냈다" if held and won else "이겼다" if won else "밀려났다", "빼앗았다" if won else "빼앗지 못했다", "본거지가 떨어졌다" if won else "본거지가 버텼다", "지켜 냈다" if won else "땅을 잃었다"][clampi(a, 0, 5)]
	v.add_child(L_("%s · %s" % [ACT[clampi(a, 0, 5)][0], title(i)] if ok else ACT[clampi(a, 0, 5)][0], 16, SOFT, 400, true)); v.add_child(L_(head, 34, GN if won else HudBase.RD.lightened(.25), 700, true))
	if not won and a in [FLEET, LAST]: v.add_child(L_("깎아 둔 방어는 그대로 남는다. 다시 걸 수 있다.", 16, HudBase.TX, 400, true))
	elif won and a == FLEET and ok: v.add_child(L_(_kind(P(i, 2), 1), 16, HudBase.TX, 400, true))
	var s := scroll_(); v.add_child(s); var w := V_(6); wide(w); s.add_child(w); if res.get("pay", 0): _fact(w, "보수", "+%s cr" % comma(res.pay), GN)
	if int(res.get("staff", 0)): _fact(w, "맡은 사람", "참모", HudBase.TX)
	if no() >= 0: _fact(w, "턴", "%d / %d" % [int(war.get("turn", 0)), int(war.get("cap", 36))], HudBase.TX); var th := range(places().size()).filter(func(q): return P(q, 3) == 2 and P(q, 5) != 0); if th.size(): _fact(w, "적이 노리는 곳", short(th[0]) + (", %d턴 뒤" % P(th[0], 5) if P(th[0], 5) > 0 else ". 코앞에 왔다"), HudBase.RD.lightened(.25))
	var X := lost_ships(); var K := wreck(); if X.size() or res.has("claimed"): w.add_child(gap_(2)); w.add_child(L_("잃은 배", 15, EDGE, 600))
	for x in X:
		var k := int(x); var pc := PanelContainer.new(); pc.add_theme_stylebox_override("panel", UiKit.row("", Vector4(z(16), z(6), z(16), z(6)))); pc.mouse_filter = MOUSE_FILTER_IGNORE; w.add_child(pc); var r := H_(14); pc.add_child(r); r.add_child(UiKit.picture(UiKit.pic("ship_" + Fleet.TITLE[k]), Vector2(z(120), z(52)))); r.add_child(wide(L_(Fleet.NAME[k], 18, HudBase.TX, 600))); r.add_child(L_("격침" if K.size() and K[0] == k else "예인됨. 수리 필요", 15, SOFT))
	if K.size():
		var b := H_(8); v.add_child(b); var y := B_("되찾으러 간다  %s" % comma(K[1]), claim.bind(true), true); wide(y); y.name = "Fetch"; b.add_child(y); var q := B_("포기한다  %s" % comma(K[2]), claim.bind(false)); wide(q); q.name = "Leave"; b.add_child(q); v.add_child(L_("되찾으면 수리비만 낸다. 포기하면 값이 더 들고, 유물은 망가져서 돌아온다.", 14, SOFT, 400, true))
	else:
		if res.has("claimed"): w.add_child(L_("잔해가 있는 곳을 항로에 넣었다" if res.claimed else "예인선이 껍데기를 끌고 온다", 16, HudBase.TX, 400, true))
		var b := B_("결말" if int(war.get("end", 0)) else "지도로", _after, true); b.name = "Next"; v.add_child(b)
func _fact(v: Control, a: String, b: String, c: Color) -> void: var h := H_(12); v.add_child(h); h.add_child(wide(L_(a, 17, SOFT))); h.add_child(L_(b, 19, c, 600))

# ------------------------------------------------------------------ 5: the officers
func _staff() -> void:
	var L: Array = staff.get("L", []); var g := GridContainer.new(); g.columns = 3 if not phone else 2; g.mouse_filter = MOUSE_FILTER_PASS; for q in ["h_separation", "v_separation"]: g.add_theme_constant_override(q, int(z(14)))
	if phone: var s := scroll_(); fill(s); s.add_child(wide(g))
	else: fill(g)
	for i in 6:
		var o: Array = []; for q in L: if int(q[0]) == i: o = q
		var sk := int(o[1]) if o.size() > 1 else 0; var hurt := int(o[2]) if o.size() > 2 else 0; var tale := int(o[3]) if o.size() > 3 else 0; var fee := int(o[4]) if o.size() > 4 else int(staff.cost[i]) if staff.has("cost") else 0; var b := Button.new(); press_(b, "_mine" if sk else "", i == pick and not Gfx.touch); wide(b); tall(b); b.custom_minimum_size.y = z(236) if phone else 0.; b.pressed.connect(func(): pick = i; sig = ""); g.add_child(b); var h := H_(16); inside(b, h, 20, 16)
		var fr := box_("box", 8); fr.custom_minimum_size.x = z(170 if not phone else 120); h.add_child(fr); var fc := face_("officer%d" % i, DUTY[i], ["idle", "look", "idle", "tablet", "idle", "wave"][i], Vector2(0, z(120))); fr.add_child(fc); if sk == 0: fc.self_modulate = Color(.42, .48, .54)
		var v := V_(4); wide(v); h.add_child(v); var hd := H_(8); v.add_child(hd); hd.add_child(icon_("s%d" % i, 22, EDGE if sk else SOFT)); hd.add_child(L_(str(say("STAFF", i, "post", POST[i][0])), 15, EDGE.lightened(.15) if sk else SOFT, 600)); v.add_child(L_(str(say("STAFF", i, "name", POST[i][0])), 21, HudBase.TX, 700, true))
		if sk:
			var d := H_(4); v.add_child(d)
			for q in 5: d.add_child(_lamp(q < sk, 20))
			d.add_child(gap_(2)); d.add_child(L_("솜씨 %d%s" % [sk, "  %d%%" % int(o[6]) if o.size() > 6 and sk < 5 else ""], 14, SOFT))
		var key_ := "hurt" if sk and hurt else "hello" if sk else "line"; var J := voice(say("STAFF", i, key_, ""), 0); var tx := str(J[int(war.get("turn", 0)) % J.size()]) if J.size() else ""; v.add_child(L_(POST[i][1], 14, SOFT.lightened(.1), 400, true)); var q := L_(tx, 15, Color(.94, .92, .84), 400, true); tall(q); q.clip_text = true; q.text_overrun_behavior = TextServer.OVERRUN_TRIM_WORD_ELLIPSIS; q.max_lines_visible = 4; v.add_child(q)
		if sk and hurt: v.add_child(L_("다쳤다. %d턴 쉰다" % hurt, 15, HudBase.RD.lightened(.28), 600))
		if sk == 0: var c := fee; var poor := c > 0 and purse() >= 0 and purse() < c; var n := B_("%s cr 부족" % comma(c - purse()) if poor else "데려오기" + ("  %s" % comma(c) if c else ""), func(): send("hire %d" % i), not poor, 16); n.name = "Hire%d" % i; n.disabled = poor; v.add_child(n)
		elif tale > 0: var n := B_("할 말이 있다", func(): send("talk %d" % i), true, 16); n.name = "Talk%d" % i; v.add_child(n)
func _lamp(on: bool, w := 26.) -> Control: var c := Control.new(); c.custom_minimum_size = Vector2(z(w), z(10)); c.size_flags_vertical = SIZE_SHRINK_CENTER; c.mouse_filter = MOUSE_FILTER_IGNORE; c.draw.connect(func(): var r := Rect2(Vector2.ZERO, c.size); c.draw_rect(r, Color(0, 0, 0, .85)); c.draw_rect(r.grow(-2), EDGE if on else Color(.17, .20, .23)); if on: c.draw_rect(Rect2(2, 2, r.size.x - 4, 1.5), Color(1, .9, .7))); return c

# ------------------------------------------------------------------ 6: the base
func _base() -> void:
	var at := int(base.get("sys", -1)); var L: Array = base.get("L", [0, 0, 0, 0]); var v: VBoxContainer = fill(V_(14)); var up := box_("panel", 26); tall(up); up.size_flags_stretch_ratio = .8; v.add_child(up); var h := H_(24); up.add_child(h); var st := face_("station", "", "", Vector2(z(300), z(110 if phone else 170))); st.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; wide(st, 1.1); h.add_child(st); if at < 0: st.self_modulate = Color(.35, .42, .50)
	var q := V_(6); wide(q); q.alignment = BoxContainer.ALIGNMENT_CENTER; h.add_child(q); q.add_child(L_("%s 기지" % Space.systems[at].name if at >= 0 else "아직 기지가 없다", 28, HudBase.TX, 700, true)); q.add_child(L_("함대를 채우고 고치는 곳이다. 자리를 비워도 아무 일 없다." if at >= 0 else "비어 있는 정거장이 하나 있다. 지금 배를 댄 곳이면 어디든 된다." if int(base.get("can", 0)) else "전역 셋을 끝내면 정거장 하나를 넘겨받는다.", 17, SOFT.lightened(.1), 400, true))
	if at >= 0:
		var n := 0; for x in L: n += int(x)
		q.add_child(L_("지은 단계  %d / 12" % n, 17, EDGE.lightened(.15), 600))
	elif int(base.get("can", 0)): var f := B_("지금 있는 항구에 세운다", send.bind("base 0"), true); f.name = "Found"; q.add_child(f)
	var bk := int(base.get("broken", 0)); if bk: var f := B_("망가진 유물 %d개, 하나 고치기  %s" % [bk, comma(base.cost[2])], send.bind("relic"), false, 16); f.name = "Relic"; q.add_child(f)
	var g := H_(14)
	if phone: var s := scroll_(); v.add_child(s); s.add_child(wide(g))
	else: tall(g); v.add_child(g)
	for i in 4:
		var lv := int(L[i]) if i < L.size() else 0; var b := Button.new(); press_(b, "_mine" if lv else "", i == pick and not Gfx.touch); wide(b); tall(b); b.custom_minimum_size.y = z(270) if phone else 0.; b.pressed.connect(func(): pick = i; sig = ""); g.add_child(b); var w := V_(7); inside(b, w, 20, 16); var hd := H_(12); w.add_child(hd); hd.add_child(badge("b%d" % i, 58, "_on" if lv == 3 else "" if lv else "_off")); var ht := V_(4); wide(ht); hd.add_child(ht); ht.add_child(L_(str(say("BASE", i, "name", BASE[i][0])), 21, HudBase.TX, 700)); var d := H_(4); ht.add_child(d); for x in 3: d.add_child(_lamp(x < lv))
		var gv: Variant = say("BASE", i, "gives", BASE[i][1])
		if gv is Array:
			for x in gv.size(): w.add_child(L_("%d단계  %s" % [x + 1, gv[x]], 15, HudBase.TX if x < lv else Color(.94, .92, .84) if x == lv else Color(.50, .57, .61), 500 if x == lv else 400, true))
		else: w.add_child(L_(str(gv), 16, HudBase.TX, 400, true))
		var sp := Control.new(); sp.mouse_filter = MOUSE_FILTER_IGNORE; tall(sp); w.add_child(sp); var c: Variant = base.get("price"); var cost := int(c[i]) if c is Array and i < c.size() else 0; var poor := cost > 0 and purse() >= 0 and purse() < cost
		var bt := B_("기지를 얻은 뒤" if at < 0 else "다 지었다" if lv >= 3 else "%s cr 부족" % comma(cost - purse()) if poor else "%d단계 짓기" % (lv + 1) + ("  %s" % comma(cost) if cost else ""), func(): send("base %d" % i), at >= 0 and lv < 3 and not poor, 16); bt.name = "Base%d" % i; bt.disabled = at < 0 or lv >= 3 or poor; w.add_child(bt)

# ------------------------------------------------------------------ 7: how it ended
func _end() -> void:
	var e := clampi(int(war.get("end", 0)), 0, 3); var n := clampi(no(), 0, 5); var h: HBoxContainer = fill(H_(20)); var l := box_("panel", 40); wide(l, 1.3); h.add_child(l); var v := V_(12); v.alignment = BoxContainer.ALIGNMENT_CENTER; l.add_child(v); var me := int(war.get("side", 0)); var foe := int(war.get("foe", 3))
	var cr := H_(26); cr.alignment = BoxContainer.ALIGNMENT_CENTER; v.add_child(cr); var a := crest_(me, 132 if not phone else 74); var b := crest_(foe, 132 if not phone else 74); if e == 3: a.modulate = Color(.42, .42, .46)
	elif e == 1: b.modulate = Color(.42, .42, .46)
	cr.add_child(a); cr.add_child(icon_("a2" if e != 2 else "a5", 44, SOFT)); cr.add_child(b); var hd := L_(["전역 진행 중", "승리", "휴전", "패배"][e], 52 if not phone else 32, [HudBase.TX, GN, Color(.95, .88, .70), HudBase.RD.lightened(.25)][e], 700); hd.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(hd)
	var own := places().filter(func(p): return int(p[3]) == 2).size(); var sub := L_("%d턴 · 우리 땅 %d곳 · 적의 땅 %d곳" % [int(war.get("turn", 0)), own, places().size() - own], 16, SOFT); sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(sub)
	var tx := "\n".join(voice(say("WAR", n, ["open", "won", "truce", "lost"][e], ["", "적의 본거지가 떨어졌다. 남은 배들은 밤사이에 떠났다.", "서른여섯 턴이 지났다. 양쪽 다 줄을 긋고 물러섰다.", "우리 땅 셋이 넘어갔다. 돌아갈 자리가 남지 않았다."][e]), me)); var wh := _who(me); if wh and not phone: var wl := L_(wh, 15, TINT[clampi(me, 0, 4)].lightened(.35), 600); wl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(wl)
	var tl := L_(tx, 18, Color(.94, .92, .84), 400, true); tl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(tl)
	var c := box_("box", 28); wide(c); h.add_child(c); var w := V_(8); c.add_child(w); w.add_child(L_("다음으로 가져가는 것", 16, EDGE, 600)); var s := scroll_(); w.add_child(s); var r := V_(6); wide(r); s.add_child(r)
	for i in places().size():
		if P(i, 3) != 2: continue
		var x := H_(12); r.add_child(x); x.add_child(badge("k%d" % P(i, 2), 40, "_can" if P(i, 2) in [0, 1, 2] else "")); var y := V_(0); wide(y); x.add_child(y); y.add_child(L_(title(i), 16, HudBase.TX, 600, true)); y.add_child(L_(_kind(P(i, 2), 1) if P(i, 2) else "여기서 다시 시작한다", 14, SOFT, 400, true))
	if int(war.get("leg", {}).get("debt", 0)): r.add_child(L_("빚: 빌린 분대의 값을 다음 전역에서 갚는다", 16, EDGE, 500, true))
	w.add_child(L_("배, 돈, 유물, 부서장은 그대로다", 15, SOFT.lightened(.1), 400, true)); var more := int(war.get("can", -1)) >= 0 and int(war.get("can", -1)) < 6; var go_ := B_("다음 전역으로" if more else "닫기", _onward, true, 19); go_.name = "Onward"; w.add_child(go_)
