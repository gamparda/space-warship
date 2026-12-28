class_name Keys extends Node
## The player's own keys. The game goes on asking for the keys it always had; here the key really pressed is given the meaning it was chosen for,
## before anybody else sees it, and wherever a key is named on the screen its new name is written.
const LIST := {
	"조종": [[KEY_W, "기수 위, 앞으로 걷기"], [KEY_S, "기수 아래, 뒤로 걷기"], [KEY_A, "왼쪽"], [KEY_D, "오른쪽"], [KEY_Q, "왼쪽으로 기울이기"], [KEY_E, "오른쪽으로 기울이기, 함선 안에서 쓰기"], [KEY_SHIFT, "추력 올리기, 달리기"], [KEY_CTRL, "추력 내리기"], [KEY_X, "최대 추력"], [KEY_Z, "역추진 제동"], [KEY_V, "속도 맞춤"], [KEY_F, "보는 쪽으로 선회"], [KEY_C, "표적 보기"], [KEY_B, "표적 추적"], [KEY_H, "정박, 건너뛰기"], [KEY_J, "출발, 정지"], [KEY_I, "자유 항행"]],
	"전투": [[KEY_T, "다음 표적"], [KEY_F1, "나를 조준한 적"], [KEY_R, "레이더"], [KEY_G, "포탑 사격"], [KEY_M, "미사일, 함선 안 지도"], [KEY_N, "어뢰"], [KEY_1, "왜곡장"], [KEY_2, "관성 저장"], [KEY_3, "나노 재건"], [KEY_4, "허상"], [KEY_5, "예측핵"], [KEY_6, "워프"], [KEY_7, "전파 방해"], [KEY_8, "돌진"], [KEY_9, "함재기"], [KEY_Y, "호위 명령, 수락"], [KEY_BACKSPACE, "보조 원자로 투기"]],
	"화면": [[KEY_TAB, "함선 안과 밖"], [KEY_L, "항성계 지도"], [KEY_K, "별 지도"], [KEY_0, "임무"], [KEY_P, "부함장"], [KEY_F2, "장치별 전원"], [KEY_F3, "전황"], [KEY_F4, "전역"], [KEY_F6, "탐사 기록"], [KEY_U, "탄 추적"], [KEY_O, "사진 모드"]]}
const FIXED := [KEY_ESCAPE, KEY_ENTER, KEY_KP_ENTER, KEY_F11, KEY_META, KEY_CAPSLOCK, KEY_NUMLOCK, KEY_PRINT, KEY_ALT]; const NONE := KEY_F24
const SAY := {KEY_SHIFT: "Shift", KEY_CTRL: "Ctrl", KEY_BACKSPACE: "Backspace", KEY_TAB: "Tab", KEY_SPACE: "Space", KEY_QUOTELEFT: "`", KEY_COMMA: "쉼표", KEY_PERIOD: "마침표", KEY_SLASH: "/", KEY_SEMICOLON: ";", KEY_APOSTROPHE: "'", KEY_BRACKETLEFT: "[", KEY_BRACKETRIGHT: "]", KEY_BACKSLASH: "\\", KEY_MINUS: "-", KEY_EQUAL: "=", KEY_UP: "↑", KEY_DOWN: "↓", KEY_LEFT: "←", KEY_RIGHT: "→", KEY_INSERT: "Insert", KEY_DELETE: "Delete", KEY_HOME: "Home", KEY_END: "End", KEY_PAGEUP: "PgUp", KEY_PAGEDOWN: "PgDn"}
static var to := {}; static var from := {}; static var rx: RegEx; static var names := {}; static var memo := {}; static var asking: Callable          # to: meaning -> key; from: key -> meaning
static func say(k: int) -> String: return SAY[k] if SAY.has(k) else "숫자판 " + OS.get_keycode_string(k).trim_prefix("Kp ") if k >= KEY_KP_MULTIPLY and k <= KEY_KP_9 else OS.get_keycode_string(k)
static func real(k: int) -> int: return to.get(k, k)
static func down(k: int) -> bool: return Input.is_physical_key_pressed(real(k))
static func mean(p: int) -> int: return from[p] if from.has(p) else NONE if to.has(p) else p
static func all() -> Array:
	var L := []; for g in LIST: for q in LIST[g]: L.append(q[0])
	return L
static func load_(d: Dictionary) -> void:
	to = {}; for k in d: if int(k) in all() and int(d[k]) not in FIXED and int(k) != int(d[k]): to[int(k)] = int(d[k])
	_done()
## gives `key` to what `k` stands for; who had it before gets the old one. Returns "" or why not
static func give(k: int, key: int) -> String:
	if key in FIXED: return "%s는 바꿀 수 없습니다" % say(key)
	if key == Opt.fire()[2]: return "%s는 주포 발사 키입니다" % say(key)
	var old := real(k); if old == key: return ""
	for q in all(): if q != k and real(q) == key: _bind(q, old)
	_bind(k, key); _done(); return ""
static func _bind(k: int, key: int) -> void:
	if k == key: to.erase(k)
	else: to[k] = key
static func _done() -> void:
	from = {}; for k in to: from[to[k]] = k
	memo = {}; names = {}; rx = null; if to.is_empty(): return
	for k in to: names[say(k)] = say(to[k])
	var L := names.keys(); L.sort_custom(func(a, b): return a.length() > b.length())
	rx = RegEx.create_from_string("(?<=^|   |  |· |→ |, |\\n|\\()(%s)(?=$|\\s|:|,|\\)|를|을|로|은|는|·)" % "|".join(L))
static func keep() -> void: Opt.put("keys", to.duplicate())
static func t(s: String) -> String:                   ## a sentence of the screen with the keys as they are now
	if rx == null or s == "": return s
	if memo.has(s): return memo[s]
	var o := ""; var at := 0; for m in rx.search_all(s): o += s.substr(at, m.get_start() - at) + "\u2060" + names[m.get_string()]; at = m.get_end()          # the mark that has no width keeps a word from being exchanged twice
	o += s.substr(at); if to.keys().any(func(k): return k in [KEY_W, KEY_A, KEY_S, KEY_D]) and "WASD" in o: o = o.replace("WASD", " ".join([KEY_W, KEY_A, KEY_S, KEY_D].map(func(k): return "\u2060" + say(real(k)))))
	if memo.size() > 4000: memo = {}
	memo[s] = o; return o
static func one(s: String) -> String: return names.get(s, s)          ## the name of one key by itself
static func every(s: String) -> String:                 ## every word of it is a key
	if to.is_empty(): return s
	return " ".join(Array(s.split(" ")).map(func(w: String): return names.get(w.trim_suffix(","), w.trim_suffix(",")) + ("," if w.ends_with(",") else "")))

var main: Node; var seen: Array = []; var seen_t := 0.
func _ready() -> void: get_window().window_input.connect(_pass); process_priority = 100
func _pass(e: InputEvent) -> void:
	if not e is InputEventKey or e.has_meta("k"): return
	if asking.is_valid():
		if e.pressed and not e.echo: var f := asking; asking = Callable(); f.call(e.physical_keycode if e.physical_keycode else e.keycode)
		_as(e, NONE); return
	if to.is_empty() or _writing(): return
	var p: int = e.physical_keycode if e.physical_keycode else e.keycode; var m := mean(p); if m != p: _as(e, m)
func _writing() -> bool: var f := get_viewport().gui_get_focus_owner(); return f is LineEdit or f is TextEdit
static func _as(e: InputEventKey, k: int) -> void: e.keycode = k as Key; e.physical_keycode = k as Key; e.key_label = k as Key; e.unicode = 0; e.set_meta("k", 1)
func _process(dt: float) -> void:                      ## buttons and labels that name a key
	if to.is_empty() and seen.is_empty(): return
	seen_t -= dt; if seen_t <= 0.: seen_t = .7; seen = main.find_children("*", "Button", true, false) + main.find_children("*", "Label", true, false)
	for n in seen:
		if not is_instance_valid(n) or n.has_meta("raw"): continue
		if n is Slot: var c: String = n.get_meta("cap0", ""); if n.cap != n.get_meta("cap1", ""): c = n.cap; n.set_meta("cap0", c)
		if n is Slot: var w := one(n.get_meta("cap0", "")); n.set_meta("cap1", w); if n.cap != w: n.cap = w; n.queue_redraw()
		if n is Slot or n.text == "": continue
		if n.text != n.get_meta("kt1", ""): n.set_meta("kt0", n.text)
		var s := t(n.get_meta("kt0", "")); n.set_meta("kt1", s); if n.text != s: n.text = s
	if to.is_empty(): seen = []
