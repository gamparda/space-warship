class_name NavUI extends HudBase
## Travelling: the strip that says where we are and what the drive does, names in the sky, the map of the system (L) and the map of the stars (K).
const SITE := ["항구", "난파선", "구조 신호", "해적 소굴", "미확인 신호"]; const SRC := ["실제 측정값", "일부는 추정값", "가상의 행성"]; const AU := 1.496e11; const C := 2.998e8
const CAT := ["가까운 별", "블랙홀", "펄서", "성운", "성단", "은하", "퀘이사"]; const HARD := ["잔잔하게", "보통", "세게", "무리하게", "한계까지"]; const HC := [Color(.55, .75, 1), Color(.56, .83, .91), Color(.78, .62, 1), Color(1, .62, .45), Color(1, .38, .34)]
const NO := {"dead": "기동 불능", "hot": "과열. 냉각 중", "dark": "정전. 항행 장치 정지", "engine": "항행 장치 파손. 수리 필요", "there": "현재 위치", "nowhere": "60 km 안에 항구 없음", "foes": "근처에 적", "nothing": "근처에 항구나 난파선 없음", "busy": "항행이나 작업 중에는 불가", "full": "임무는 세 개까지", "gone": "마감된 임무", "berths": "접안구 만석", "docked": "출항 먼저", "loose": "정박 필요", "snared": "적 전투순양함이 공간을 붙잡고 있음"}
var hud: Control; var mode := ""; var sel := ["", -1]; var star := -1; var route: Array = []; var been := {}; var done := {}; var home := [0, 0]; var asked := {}; var help_t := 0.
var list := ItemList.new(); var find := LineEdit.new(); var go := Button.new(); var go2 := Button.new(); var swap := Button.new(); var shut := Button.new(); var quest := Button.new(); var box := VBoxContainer.new(); var side := GridContainer.new(); var area := Rect2()
var zoom := 0.; var mid_at := [0., 0., 0.]; var focus := ["t", 0]; var yaw := .6; var pit := .5; var reach := 26.; var eye := Vector3.ZERO; var hits: Array = []; var tag: Array = []; var flow := Vector3.ZERO; var was_at: Array = []; var was_md := 0; var speed_dir := Vector3.RIGHT

var cat := 0; var hard := 2; var cats := HFlowContainer.new(); var power := HBoxContainer.new(); var last := [0., 2]          # last: how far and how hard we folded
func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; font = hud.font; box.position = Vector2(24, 76); add_child(box); add_child(side)
	find.placeholder_text = "별 이름 찾기"; find.text_changed.connect(func(_t): _fill()); box.add_child(find); box.add_child(cats); cats.add_theme_constant_override("h_separation", 4); cats.add_theme_constant_override("v_separation", 4); add_child(power); power.add_theme_constant_override("separation", 4); var g1 := ButtonGroup.new(); var g2 := ButtonGroup.new()
	for i in 7: var b := Button.new(); b.text = CAT[i]; b.toggle_mode = true; b.button_group = g1; b.button_pressed = i == 0; b.focus_mode = FOCUS_NONE; b.add_theme_font_size_override("font_size", 13); UiKit.dress(b, "chip", Vector4(10, 4, 10, 5)); cats.add_child(b); b.pressed.connect(func(): kind(i))
	for i in 5: var b := Button.new(); b.text = str(i + 1); b.toggle_mode = true; b.button_group = g2; b.button_pressed = i == 1; b.focus_mode = FOCUS_NONE; b.size_flags_horizontal = SIZE_EXPAND_FILL; b.add_theme_color_override("font_color", HC[i]); b.add_theme_color_override("font_pressed_color", HC[i].lightened(.3)); power.add_child(b); b.pressed.connect(func(): hard = i + 1; main.sfx.play("click"); _side())
	list.focus_mode = FOCUS_NONE; list.add_theme_font_size_override("font_size", 16 if Gfx.touch else 14); list.add_theme_constant_override("v_separation", 14 if Gfx.touch else 4); list.size_flags_vertical = SIZE_EXPAND_FILL; box.add_child(list)
	var sb := UiKit.box("row", Vector4(10, 9, 10, 9)); for z in ["selected", "selected_focus", "hovered_selected", "hovered", "hovered_selected_focus"]: list.add_theme_stylebox_override(z, UiKit.box("chip" + ("_on" if "sel" in z else "_hot"), Vector4(12, 4, 8, 4)))
	list.add_theme_color_override("guide_color", Color(0, 0, 0, 0)); list.add_theme_color_override("font_selected_color", Color.WHITE); list.add_theme_stylebox_override("panel", sb); list.add_theme_color_override("font_color", TX); list.item_selected.connect(func(i): _pick(list.get_item_metadata(i))); list.item_activated.connect(func(i): _pick(list.get_item_metadata(i)); _go(true))
	for b in [go, go2, swap, quest, shut]: b.focus_mode = FOCUS_NONE; b.size_flags_horizontal = SIZE_EXPAND_FILL; b.clip_text = true; side.add_child(b)
	go.add_theme_font_size_override("font_size", 18); go.pressed.connect(func(): _go(true)); go2.pressed.connect(func(): _go(false)); swap.pressed.connect(func(): open("star" if mode == "sys" else "sys")); quest.text = "임무" if Gfx.touch else "임무  0"; quest.pressed.connect(func(): close(); hud.quests.open()); shut.text = "닫기" if Gfx.touch else "닫기  Esc"; shut.pressed.connect(close); _show()

func nav() -> Dictionary: return main.st.get("nav", {})
func sys() -> Dictionary: return Space.systems[int(nav().get("sy", 0))]
func typing() -> bool: return mode == "star" and find.has_focus()
func _show() -> void:
	var on := mode != ""; box.visible = on; side.visible = on; find.visible = mode == "star"; cats.visible = mode == "star"; power.visible = mode == "star"; mouse_filter = MOUSE_FILTER_STOP if on else MOUSE_FILTER_IGNORE; if hud.get_parent() is CanvasLayer: hud.get_parent().layer = 4 if main.started and main.menu_open() else 3 if on else 1          # over the bridge too
	queue_redraw()
func open(m: String) -> void:
	if nav().is_empty(): return
	mode = m; main.sfx.play("click"); swap.text = ("별 지도" if m == "sys" else "항성계 지도") + ("" if Gfx.touch else "  K" if m == "sys" else "  L")
	if m == "sys": focus = ["t", 0]; zoom = 0.; sel = [nav().d, int(nav().di)] if nav().d in ["p", "n", "t"] else ["", -1]
	else: star = route[0] if route.size() else star if star >= 0 and star != sys().id else -1; find.text = ""; kind(Space.systems[star].cat if star >= 0 else cat, true)
	opened = 0.; _show(); _fill()
var opened := 1.; var idle := 0.; const TILT := .62          # opened: the hologram unfolds; TILT: how flat we look at a system
func kind(c: int, quiet := false) -> void:           ## which sort of place the map and the list show
	cat = c; cats.get_child(c).set_pressed_no_signal(true); for i in 7: if i != c: cats.get_child(i).set_pressed_no_signal(false)
	eye = sys().at if c == 0 else Vector3.ZERO; reach = 26.
	if c: reach = 3.; for s in Space.systems: if s.cat == c: reach = maxf(reach, log(1. + sys().at.distance_to(s.at)) / log(10.) * 1.12)
	if not quiet: main.sfx.play("click"); star = -1; _fill()
func close() -> void: if mode: mode = ""; find.release_focus(); _show(); main.mouse()
func input(e: InputEvent) -> bool:                                   ## keys, before anybody else sees them
	if not e is InputEventKey or not e.pressed or e.echo or nav().is_empty(): return false
	var k: int = e.physical_keycode
	if typing() and k != KEY_ESCAPE: return true
	if main.ferry and k in [KEY_H, KEY_E, KEY_SPACE, KEY_ESCAPE]: main.ferry.done(); return true
	if mode == "" and hud.docking.input(k): return true
	if k == KEY_0 and not hud.at_yard(): close(); hud.quests.open(); return true
	if k == KEY_ESCAPE and mode: close(); return true
	if k == KEY_K: close() if mode == "star" else open("star"); return true
	if k == KEY_L: close() if mode == "sys" else open("sys"); return true
	if hud.toll.input(k): return true
	if k == KEY_J: drive(); return true
	if k == KEY_I: roam(); return true
	if k == KEY_H: work(); return true
	if k == KEY_Y and asked.size(): follow(); return true
	return false

# ------------------------------------------------------------------ orders
func follow() -> void: main.net.send("go 1"); main.say("동행", GR); asked = {}
func press() -> void: work() if said.size() and String(said[2]).begins_with("H") else drive()          # the button on the strip, for fingers
func zoom_by(k: float) -> void:                      ## two fingers on a map
	if mode == "star": reach = clampf(reach / k, 5 if cat == 0 else 1, 130 if cat == 0 else 14)
	else: zoom = clampf(zoom + log(k), -.5, 18)
func roam() -> void:                                 ## no goal: fly about by hand
	var v: Dictionary = main.net.last().get("nav", {}); if v.is_empty() or v.md in [1, 3, 4]: return
	if v.md == 2 and v.d == "-": main.net.send("cruise 0"); return
	main.net.send("roam")
func drive() -> void:
	var v: Dictionary = main.net.last().get("nav", {}); if v.is_empty(): return
	if v.md == 1 or v.md == 3 or v.md == 2: main.net.send("cruise 0"); return
	if v.md == 4: main.net.send("fold %d" % (int(v.get("fo", 2)) + 1)) if int(v.get("fo", 2)) < 5 else main.say("최대 강도"); return
	if main.hud.docking.moored() or main.hud.docking.ph() in [DockUI.SLIDE, DockUI.TOUCH, DockUI.MANUAL]: main.hud.docking.leave_for(); return
	if not bound(v):
		if route.size(): jump(route[0]); return
		open("sys"); main.say("목적지 없음"); return
	face([v.d, int(v.di)]); main.net.send("cruise 1")
func face(d: Array) -> void: var p := Space.here(sys().id, d[0], d[1]); if p.size(): var q := Space.off(p, nav().at); if q.length() > 1: main.look(q)
func jump(to: int) -> void:
	main.look(Space.systems[to].at - sys().at); main.net.send("jump %d %d" % [to, hard])
func work() -> void:
	var v: Dictionary = main.net.last().get("nav", {})
	if main.ferry: main.ferry.done(); return
	if main.inside.away(): main.say("이미 안에 있습니다. %s 복귀" % ("나가기를 누르면" if Gfx.touch else "Tab을 누르면"), Color(TX, 1)); return
	if main.hud.docking.moored(): main.board_port(); return
	if main.hud.docking.busy(): if main.hud.docking.ph() < DockUI.HELD or main.hud.docking.by_hand() or main.hud.docking.flying() or main.hud.docking.going(): main.hud.docking.skip()
	if v.has("dk"): return
	var no := why_not(nav()); if no: main.say(no, Color(1, .42, .34)); main.sfx.play("unlock"); return
	if v.hb >= 0 or v.md: main.net.send("dock"); return              # under way: she stops and goes in from here
	if v.get("hk", -1) >= 0 or v.has("rn"): main.net.send("enter"); return
	main.net.send("dock" if v.get("hr", -1) >= 0 and _wreck(nav()) < 0 else "work")
func why_not(v: Dictionary) -> String:               ## H cannot do anything now: what is in the way, and what to do about it
	var h := "정박 버튼이 나옵니다" if Gfx.touch else "H로 정박"
	if int(v.md) < 4 and v.get("hr", -1) >= 0 and v.job < 0: return ""
	match int(v.md):
		1, 3: return "출발 준비 중"
		2: return "항행 중. 정박지 300 km 안에서 %s" % h
		4: return "도약 중. 도착한 뒤 가능"
	if v.job >= 0: return "작업정이 돌아온 뒤 가능"
	if v.hb >= 0 or v.get("hk", -1) >= 0 or v.has("rn") or _wreck(v) >= 0: return ""
	var g := harbour_gap(v); return "정박지까지 %s. 300 km 안에서 %s" % [far(g), h] if g < 2e6 else ""
func harbour_gap(v: Dictionary) -> float:            ## to the nearest harbour of this system
	var b := INF; for n in Space.systems[int(v.sy)].sites: if n.kind == 0: b = minf(b, Space.gap(n.p, v.at))
	return b
func _pick(d) -> void:
	if mode == "sys": sel = d
	else: star = d
	main.sfx.play("click"); _side()
func _go(now: bool) -> void:
	if mode == "sys":
		if sel[1] < 0: return
		main.net.send("dest %s %d" % sel); face(sel); route = []
		if now: main.net.send("cruise 1"); close()
	elif star >= 0 and star != sys().id:
		route = [star]
		if now: jump(route[0]); close()
	_side()

static func ly(d: float) -> String: return "%.1f광년" % d if d < 1e3 else "%s광년" % comma(d) if d < 1e4 else "%.1f만 광년" % (d / 1e4) if d < 1e5 else "%s만 광년" % comma(d / 1e4) if d < 1e8 else "%.1f억 광년" % (d / 1e8)
static func toll(d: float, n: int) -> Dictionary:    ## what a fold takes and costs: the same sums as on the server
	var i := clampi(n, 1, 5) - 1; var k := log(1. + d) / log(10.); var m := .7 + .13 * k
	return {time = 12. + [6., 3., 1.6, .9, .5][i] * k * k, dark = minf(60., [4., 10., 17., 26., 36.][i] * m), heat = minf(1.3, [.2, .42, .6, .8, 1.][i] * m), tear = [0., 0., .008, .03, .07][i] * m, miss = [0., .3, 1.5, 6., 20.][i], wake = [0., 0., .15, .4, .75][i]}
static func hot(s: Dictionary) -> bool: return s.stars[0].cls in ["BH", "PSR", "NS"]
static func sort(t: Dictionary) -> String: return {"BH": "블랙홀", "PSR": "펄서", "NS": "중성자별"}.get(t.cls, t.cls.replace(" - ", "-") + "형 별")

func note(k: String, v: int, more := {}) -> void:                ## what the drive, the harbour and the lookouts report
	if hud.docking.note(k, v): return
	var S: Callable = main.say; var bad := Color(1, .42, .34); var good := Color(1, .68, .36); var sfx: Sfx = main.sfx; var B: Array = sys().bodies
	match k:
		"charge": S.call("항행 준비", TX); sfx.play("warpup", -4, .5)
		"jcharge": S.call("도약 준비: %s" % Space.systems[v].name, TX); sfx.play("warpup", 0, .28)
		"cruise": main.fx.clear_trails(); sfx.play("warp", 0, .8); main.white = .25; main.rush = .55; main.shake = .6; S.call("항행 시작" + (": 적 %d척 추격" % v if v else ""), bad if v else TX)
		"jump": main.fx.clear_trails(); sfx.play("warp", 4, .6); main.white = 1.; main.rush = 1.; main.shake = 1.3
		"arrive":
			sfx.play("down", 0, .8); main.white = .9; main.shake = 1.; main.fx.clear_trails()
			if route.size() and int(route[0]) == v: route.pop_front()
			gaze = v
			S.call("%s 도착" % Space.systems[v].name, GR); var q := toll(last[0], last[1]); S.call("반동: 정전 %d초, 열 +%d%%%s" % [q.dark, q.heat * 100, ", 함체 손상" if q.tear > .01 else ""], OR if last[1] < 4 else bad); if not route.size(): S.call("L: 이 항성계의 지도", TX)
		"there":
			sfx.play("lock", 0, .7); main.shake = .4; main.fx.clear_trails(); var n: String = "" if v < 0 else sys().sites[v - 1000].name if v >= 1000 and v < 2000 else sort(sys().stars[0]) if v >= 2000 else B[v].name; S.call("%s 도착" % n if n else "항행 끝", GR)
			if v >= 1000 and v < 2000 and sys().sites[v - 1000].kind == 0: S.call("H: 정박해서 고치고 채우기", TX)
			if v >= 1000 and v < 2000 and sys().sites[v - 1000].kind in [1, 4]: S.call("40 km 안으로 다가가면 난파선 안으로 들어갈 수 있습니다", TX)
		"stop": S.call("항행 정지", TX)
		"abort": S.call(["준비 취소", "준비 중단: 함선 상실", "준비 중단: 과열이나 정전"][clampi(v, 0, 2)], OR); sfx.play("down", -6)
		"fold": S.call("접기 %d단계" % v, HC[clampi(v, 1, 5) - 1]); sfx.play("warp", 2, .5 + .06 * v); main.white = .5; main.shake = .5 + .15 * v
		"ripple": S.call("적 %d척이 파문을 따라왔습니다" % v, bad); sfx.play("klaxon", 3)
		"tide": S.call("조석력 한계 초과! 이탈하세요", bad); sfx.play("klaxon", 1); main.shake = maxf(main.shake, .8)
		"hand": S.call("자유 항행   WASD 조타   J 정지", TX)
		"ambush": S.call("습격! 항로 차단", bad); sfx.play("klaxon", 3); main.shake = 1.4; main.fx.clear_trails()
		"demand": S.call("해적: 통행료 %s cr 요구" % comma(v), OR); sfx.play("alarm", 2)
		"refused": S.call("협상 결렬", bad); sfx.play("klaxon", 2)
		"bought": S.call("통행료 지불. 해적 이탈", TX); sfx.play("unlock", 0, .8)
		"meek": S.call("해적: 우편선이잖아. 보내 줘", TX); sfx.play("unlock", 0, .8)
		"prize": S.call("「%s」 항복. 항구로 끌고 갑니다" % who(v), GR); sfx.play("lock", 2, .8)
		"sunk": S.call("해적 기함이 부서졌습니다. 다음 기회에", OR)
		"yield": S.call("%s 항복" % who(v), GR); sfx.play("lock", 0, .9)
		"boss": S.call("현상범 「%s」 발견" % who(v), OR); sfx.play("klaxon", 2)
		"trap": S.call("함정! 매복한 적 출현", bad); sfx.play("klaxon", 3)
		"den": S.call("해적 소굴", bad); sfx.play("klaxon", 2)
		"distress": S.call("구조 신호: 상선 호위함 피격 중", OR); sfx.play("alarm", 2)
		"matelost": S.call("호위함 %s 격침. 정비소로 예인" % Fleet.NAME[v], bad); sfx.play("klaxon", 2)
		"lostfriend": S.call("상선 호위함 격침", bad)
		"chase": S.call("추격하던 적 %d척 도착" % v, bad); sfx.play("klaxon", 2)
		"flee": S.call("%s 도주 준비. 락온하면 지연" % who(v), OR)
		"fled": S.call("%s 도주" % who(v), OR)
		"drill": S.call("연습 표적 22 km 앞. 쏘지 않는 배입니다", GR); sfx.play("lock", 0, 1.1)
		"clear": S.call("교전 종료. 예비 부품 +%d" % v, GR); sfx.play("lock", 0, 1.2)
		"low": S.call("저고도 %s km. 상승하세요" % comma(v), OR); sfx.play("alarm", -2)
		"air": S.call("대기권 진입! 선체 가열", bad); sfx.play("klaxon", 0); main.shake = maxf(main.shake, .5)
		"crash": S.call("%s에 충돌" % B[v].name if v >= 0 and v < B.size() else "사건의 지평선 통과" if sys().stars[0].cls == "BH" else "항성에 추락", bad)
		"patched": S.call("응급 수리 끝. 남은 손상 %d%%는 예비 부품이나 항구에서" % v, OR)
		"towed": S.call("격침. 항구로 예인. 수리비 %s cr" % comma(v), bad)
		"parts": S.call("수리 중. 예비 부품 %d" % v, TX)
		"work": S.call("작업정 출발. 15초 대기", TX); sfx.play("click")
		"workoff": S.call("작업정 복귀. 작업 미완료", OR)
		"found": S.call("예비 부품 +%d" % v, GR); sfx.play("lock", 0, 1.3)
		"loot": if main.inside.hulk: main.inside.visit.took(v)
		"thrown": if main.inside.hulk: main.turn_back(); S.call("긴급 복귀", OR); main.inside.leave()
		"paid": S.call("보수 수령. 공훈 +%d" % v, GR); sfx.play("lock", 0, 1.25)
		"cash": S.call("+%s cr" % comma(v), GR)
		"relic": S.call("유물 확보: %s" % ["「마지막 못」", "「되돌이」"][clampi(v, 0, 1)], Color(1, .84, .5)); sfx.play("lock", 3, .7)
		"rank": S.call("진급: %s" % MissionUI.RANK[clampi(v, 0, 6)], Color(1, .84, .5)); sfx.play("lock", 2, .8)
		"jobdone": S.call("임무 완료: %s. 보수는 항구에서" % MissionUI.NAME[clampi(v, 0, 6)], GR); sfx.play("lock", 0, 1.2)
		"jobgone": S.call("방어 실패", bad)
		"warop": S.call("작전 시작", OR); sfx.play("klaxon", 0)
		"warskirmish": S.call("적 순찰대 접촉", bad); sfx.play("klaxon", 2)
		"warfleet", "warlast", "warguard": S.call({warfleet = "적 함대 접근", warlast = "본거지 방어선 진입", warguard = "적 함대 상륙 저지"}[k], bad); sfx.play("klaxon", 3); main.shake = .6
		"raidsoon": S.call("기지 습격 첩보. %d턴 뒤" % v, OR); sfx.play("alarm", 2)
		"raid": S.call("기지 피습. 수리비 %s cr" % comma(v) if v else "기지 피습. 부서진 것 없음", bad); sfx.play("klaxon", 2)
		"raidheld": S.call("기지 포대가 습격을 막았습니다", GR); sfx.play("lock", 0, 1.1)
		"siege": S.call("해적 접근. 총 %d차" % v, bad); sfx.play("klaxon", 2)
		"wave": S.call("해적 출현!" + (" 마지막 차례" if v == 0 else " 남은 %d차" % v), bad); sfx.play("klaxon", 3)
		"siegewon": S.call("방어 성공", GR); sfx.play("lock", 0, 1.1)
		"docked":
			var owed := int(more.get("left", 0)); var pn := int(more.get("parts", 0))
			S.call("정박. 수리·보급 완료" if not v else "정박. %s %s cr" % ["수리와 예비 부품 %d개" % pn if pn and v > pn * int(more.get("each", 0)) else "예비 부품 %d개" % pn if pn else "수리비", comma(v)], GR)
			if owed: S.call("돈이 모자라 일부만 수리. %s cr 더 필요" % comma(owed), OR)
			sfx.play("groan", -8); main.hud.berth(true)
func who(i: int) -> String: return main.net.names.get(i, "적")
func refuse(op: String, why: String) -> void:
	if op in ["buy", "fit", "idle", "hull", "mate", "mend", "tbuy", "tsell", "market"]: hud.yard.say(YardUI.NO.get(why, PortUI.NO.get(why, why))); return
	main.say("다른 함장이 항행 준비 중" if why == "busy" and op in ["cruise", "jump"] else NO.loose if why == "loose" else "정박 불가" if op == "refit" else "갈 수 없는 별" if why == "nowhere" and op == "jump" else NO.get(why, why), Color(1, .42, .34)); main.sfx.play("unlock")
func ask(n: String, to: int) -> void: asked = {n = n, to = to, t = Net.now()}; main.sfx.play("lock")
func log_(m: Dictionary) -> void:
	been.clear(); done.clear(); for x in m.been: been[int(x)] = true
	for x in m.done: done[int(x)] = true
	home = [int(m.home[0]), int(m.home[1])]; if mode: _fill()

# ------------------------------------------------------------------ numbers
static func comma(n: float) -> String:
	var s := str(absi(roundi(n))); var o := ""; for i in s.length(): o += ("," if i and (s.length() - i) % 3 == 0 else "") + s[i]
	return ("-" if n < 0 else "") + o
static func far(d: float) -> String: return "%d m" % d if d < 1e3 else "%.1f km" % (d / 1e3) if d < 1e5 else "%s km" % comma(d / 1e3) if d < 1e8 else "%s만 km" % comma(d / 1e7) if d < 1.5e10 else "%.2f AU" % (d / AU) if d < 100 * AU else "%s AU" % comma(d / AU)
static func pace(v: float) -> String: return "%s km/s" % comma(v / 1e3) if v < .1 * C else "광속의 %.1f배" % (v / C) if v < 30 * C else "광속의 %s배" % comma(v / C)
static func clock(s: float) -> String: return "%d초" % ceili(s) if s < 100 else "%d분 %d초" % [int(s) / 60, int(s) % 60]
func bound(v: Dictionary) -> bool:                   ## is there somewhere to go, and are we not there yet
	if v.d == "-": return false
	var d := [v.d, int(v.di)]; var s := sys(); return left(d) > maxf(3e4, .05 * (s.bodies[d[1]].r + s.bodies[d[1]].stop if d[0] == "p" else s.stars[d[1]].r * s.stars[d[1]].stop if d[0] == "t" else 0.))
func left(d: Array) -> float:                        ## metres until the drive lets go
	var s := sys(); var p := Space.here(s.id, d[0], d[1]); if p.is_empty(): return 0.
	var r: float = s.bodies[d[1]].r + s.bodies[d[1]].stop if d[0] == "p" else s.stars[d[1]].r * s.stars[d[1]].stop if d[0] == "t" else 1.5e4; return maxf(0, Space.gap(p, nav().at) - r)
func off(d: Array) -> float:                         ## metres to the thing itself, as the mark on it says
	var p := Space.here(sys().id, d[0], d[1]); return maxf(0, Space.gap(p, nav().at) - (sys().bodies[d[1]].r if d[0] == "p" else sys().stars[d[1]].r if d[0] == "t" else 0.)) if p.size() else 0.
func eta(d: Array) -> float:
	var s := sys(); var m := left(d); var stop: float = 3e3 if d[0] == "n" else .012 * (s.bodies[d[1]].r + s.bodies[d[1]].stop if d[0] == "p" else s.stars[d[1]].r * s.stars[d[1]].stop) + 2e3; var a: float = maxf(1e5, nav().alt); if m <= stop: return 0.
	var L := a + m; return 2.4 * log(maxf(1, m / stop)) if a / 2.2 > m / 2.4 else 2.2 * log(L * .478 / a) + 2.4 * log(maxf(1, L * .522 / stop)) + 1.      # TAU_IN, TAU_OUT in voyage.cpp
func brief(t: String) -> String: var n: String = sys().name; return t.substr(n.length() + 1) if t.begins_with(n + " ") else t       # without the name of the system
func name_of(d: Array) -> String: var s := sys(); return s.bodies[d[1]].name if d[0] == "p" else s.sites[d[1]].name if d[0] == "n" else s.name + (" " + "ABC"[d[1]] if s.stars.size() > 1 else "") if d[0] == "t" else ""

# ------------------------------------------------------------------ every frame
var gaze := -1                                       # just arrived there: turn the eyes to what we came for
func _process(dt: float) -> void:
	var v := nav(); visible = v.size() > 0 and not hud.at_yard(); if not visible: return
	if gaze >= 0 and v.md != 4 and int(v.sy) == gaze: var g: Dictionary = sys(); main.look(g.at if g.cat in [3, 4, 5] else Space.off(g.stars[0].p, v.at)); gaze = -1
	if mode: _place(); opened = minf(1., opened + dt * 2.2); if mode == "star" and Net.now() - idle > 6. and star < 0: yaw += dt * .025
	if v.z != zone: zone = v.z; if v.md == 0 and v.hb >= 0 and mode == "": main.look(Space.off(sys().sites[int(v.hb)].p, v.at) + Vector3(0, -2500, 0))          # moved to a harbour
	if asked.size() and Net.now() - asked.t > (10. if asked.to < 0 else 20.): asked = {}
	# motes race past while the drive runs
	var want := Vector3.ZERO
	if v.md == 2: want = main.st.me.rot * Vector3.RIGHT * lerpf(1500., 26000., clampf(log(maxf(1, v.sp / 1e6)) / 14., 0, 1)) * main.U
	elif v.md == 4: last = [sys().at.distance_to(Space.systems[int(v.gl)].at), int(v.get("fo", 2))]; main.shake = maxf(main.shake, .02 + .035 * last[1]); want = main.st.me.rot * Vector3.RIGHT * 30000. * main.U
	flow = flow.lerp(want, 1 - exp(-dt * 2.)); main.fx.flow = flow
	if v.md == 2: main.shake = maxf(main.shake, .02)
	if v.md == 1 or v.md == 3: main.shake = maxf(main.shake, .10 * v.mt / maxf(1, v.mf))
	queue_redraw()

func _draw() -> void:
	var v := nav(); if v.is_empty(): return
	if mode == "": _marks(v); _passing(v); _strip(v)
	else: draw_rect(Rect2(Vector2.ZERO, size), Color(.004, .010, .016, .90 * minf(1., opened * 3.))); _grid(); _map_sys(v) if mode == "sys" else _map_star(v)
	if mode: shade(Rect2(0, 0, X0 + PW + 50, size.y), Vector2.LEFT, 1.); shade(Rect2(0, 0, X0 + PW + 50, size.y), Vector2.LEFT, .7); for z in 2: shade(Rect2(size.x - PW - X0 - 50, size.y * .55, PW + X0 + 50, size.y * .45), Vector2.RIGHT, 1.)
	if mode: put(head, Vector2(X0, 40), headed[0], TX, 26); fit_txt(Vector2(X0, 62), headed[1], size.x - 2 * X0, DIM.lightened(.3), 13)

func _passing(v: Dictionary) -> void:                ## the name of the star that goes by
	var p: Dictionary = main.space.pass_; if int(v.md) != 4 or p.is_empty() or p.k < .12: return
	var q: Array = hud.at(p.dir * 1e5); if not q[1]: return
	var a := clampf((p.k - .12) * 5., 0, 1); var o: Vector2 = q[0]; draw_polyline(PackedVector2Array([o + Vector2(12, -12), o + Vector2(34, -34), o + Vector2(60, -34)]), Color(TX, .6 * a), 1.2, true); put(head, o + Vector2(66, -34), p.name, Color(TX, a), 16); put(font, o + Vector2(66, -18), ly(p.ly) + " 근접 통과", Color(CY, .9 * a), 12)
func _grid() -> void:                                ## light from below, and the frame of the hologram
	shade(Rect2(0, size.y * .45, size.x, size.y * .55), Vector2.DOWN, .5); var c := _mid(); var e := _ease(); draw_set_transform(c, 0., Vector2(1, .5)); for i in 3: draw_arc(Vector2.ZERO, minf(size.x, size.y) * (.62 + i * .035) * e, Net.now() * .03 * (i - 1) + i, Net.now() * .03 * (i - 1) + i + PI * (1.5 - i * .3), 96, Color(CY, .10 + .05 * i), 1.5, true)
	draw_set_transform(Vector2.ZERO)
func _ease() -> float: return 1. - pow(1. - clampf(opened, 0, 1), 3.) * .35
func _mid() -> Vector2: return Vector2((X0 + PW + X1) / 2., size.y * .5 + 14) if size.y >= 560 else area.get_center()
static var glowt: GradientTexture2D
func glow_(p: Vector2, r: float, c: Color) -> void:
	if not glowt: glowt = GradientTexture2D.new(); var g := Gradient.new(); g.set_color(0, Color.WHITE); g.set_color(1, Color(1, 1, 1, 0)); g.add_point(.18, Color(1, 1, 1, .42)); g.add_point(.45, Color(1, 1, 1, .10)); glowt.gradient = g; glowt.width = 64; glowt.height = 64; glowt.fill = GradientTexture2D.FILL_RADIAL; glowt.fill_from = Vector2(.5, .5); glowt.fill_to = Vector2(1., .5)
	draw_texture_rect(glowt, Rect2(p - Vector2(r, r), Vector2(r, r) * 2), false, c)

func _strip(v: Dictionary) -> void:
	var w: float = hud.cw; var o := Vector2(hud.cx - w / 2, 10); var s := sys(); var r := Rect2(o, Vector2(w, 60)); if not main.inside.on: shade(Rect2(0, 0, size.x, 92), Vector2.UP, .9 if r.size.x > 0 else 0.)
	var B: Array = s.bodies; var a := ""; var b := ""; var bar := -1.; var col := CY; var hint := ""
	var d := [v.d, int(v.di)]; var near: String = brief(B[int(v.b)].name) if v.b >= 0 else ""; var alt: float = v.alt
	match int(v.md):
		0:
			var at := ""; if v.hb >= 0: at = brief(s.sites[int(v.hb)].name)
			if main.st.has("bt2"): return          # the strip of the battle stands here
			a = "%s   %s" % [s.name, at if at else "%s 상공 %s" % [near, far(alt)] if v.b >= 0 and alt < B[int(v.b)].r * 60 else "%s까지 %s" % [near, far(alt)] if near else "%s까지 %s" % [sort(s.stars[0]), far(Space.gap(s.stars[0].p, v.at) - s.stars[0].r)]]
			if v.job >= 0: b = "작업정 %d초" % ceili(15 - v.jt); bar = v.jt / 15.
			elif hud.quests.running() >= 0: b = "촬영 %d초" % ceili(20 - hud.quests.running()); bar = hud.quests.running() / 20.
			elif bound(v): b = "목적지 %s   %s   약 %s" % [brief(name_of(d)), far(off(d)), clock(eta(d) + 10)]; hint = "J 출발"
			elif route.size(): b = "다음 목적지 %s   %s" % [Space.systems[route[0]].name, ly(s.at.distance_to(Space.systems[route[0]].at))]; hint = "J 접기"
			else: b = "I 자유 항행   L 항성계 지도   K 별 지도" if not Gfx.touch else "지도에서 목적지 선택"
			if v.has("dk"): hint = "" if main.inside.away() else "H 안으로" if hud.docking.moored() else "H 건너뛰기" if hud.docking.ph() < DockUI.HELD or hud.docking.by_hand() or hud.docking.flying() or hud.docking.going() else ""
			elif v.hb >= 0 and v.foe == 0: hint = "H 정박"
			elif v.foe == 0 and v.has("rn"): hint = "H 안으로"
			elif v.foe == 0 and v.job < 0 and _wreck(v) >= 0: hint = "H 안으로" if v.get("hk", -1) >= 0 else "H 작업정"
			elif v.foe == 0 and v.job < 0 and v.get("hr", -1) >= 0: hint = "H 정박"
		1: a = "항행 준비" + (": %s" % brief(name_of(d)) if v.d != "-" else ""); b = "적 조준 중: 준비 2배" if v.pin else "선회 중" if v.mt >= v.mf - .02 else "%d초" % ceili(v.mf - v.mt); bar = v.mt / v.mf; col = OR if v.pin else CY; hint = "J 취소"
		2: a = "항행   " + pace(v.sp); b = "%s까지 %s   %s" % [brief(name_of(d)), far(off(d)), clock(eta(d))] if v.d != "-" else "자유 항행   %s까지 %s" % [near if near else sort(s.stars[0]), far(alt)]; hint = "J 멈춤" if Gfx.touch or v.get("hr", -1) < 0 or v.foe else "H 정박   J 멈춤"
		3: a = "도약 준비: %s" % Space.systems[int(v.gl)].name; b = "적 조준 중: 준비 2배" if v.pin else "선회 중" if v.mt >= v.mf - .02 else "%d초   %s   %d단계" % [ceili(v.mf - v.mt), ly(s.at.distance_to(Space.systems[int(v.gl)].at)), int(v.get("fo", 2))]; bar = v.mt / v.mf; col = OR if v.pin else CY; hint = "J 취소"
		4: var g: Dictionary = Space.systems[int(v.gl)]; var fo := int(v.get("fo", 2)); a = "도약 중   %d단계 %s" % [fo, HARD[fo - 1]]; b = "%s까지 %s   %s" % [g.name, ly(Space.along(v.mt / v.mf, s.at.distance_to(g.at))[1]), clock(v.mf - v.mt)]; col = HC[fo - 1]; hint = "J 더 세게" if fo < 5 else ""; bar = v.mt / v.mf
	said = [a, b, hint, "%s 함장이 출발합니다.  Y 함께 가기" % asked.n if asked.size() else ""]; if main.inside.on: return
	var tw := w - 28 - (66. if hint and Gfx.touch else 0.); put(head, o + Vector2(14, 24), a, TX, 16); fit_txt(o + Vector2(14, 47), b, tw - (0. if Gfx.touch or not hint else 90.), col, 14); if Gfx.touch: hint = ""
	var pt := "예비 부품 %d" % v.pa; if not Gfx.touch: txt(o + Vector2(w - 14 - font.get_string_size(pt, 0, -1, 13).x, 22), pt, DIM.lightened(.3), 13)
	if hint: var hw := font.get_string_size(hint, 0, -1, 14).x; draw_style_box(chip(), Rect2(o + Vector2(w - 30 - hw, 31), Vector2(hw + 18, 22))); txt(o + Vector2(w - 21 - hw, 47), hint, CY, 14)
	if bar >= 0: gauge(o + Vector2(14, 58), w - 28, bar, col, 2.)
	if v.has("wg") and not hud.docking.moored(): _mate(v, o + Vector2(w / 2, 84 if not asked.size() else 112))
	if asked.size(): mid(o + Vector2(w / 2, 84), "%s 함장이 %s 출발합니다.  Y 함께 가기" % [asked.n, "%s(으)로" % Space.systems[asked.to].name if asked.to >= 0 else "곧"], GR, 16)
	if v.b >= 0 and v.md < 2 and alt < B[int(v.b)].stop * .6: mid(Vector2(hud.cx, size.y * .3), "고도 %s   상승하세요" % far(alt), RD if alt < B[int(v.b)].stop * .3 else OR, 20)

func _mate(v: Dictionary, p: Vector2) -> void:              ## the ship that goes along: what is left of it, and how far off it is
	for w in v.wg:
		var hp: float = w[1]; var t := "호위 %s  %d%%" % [Fleet.NAME[main.net.kind(main.net.cls.get(int(w[0]), 0))], ceili(hp * 100)]
		for k in main.st.trk: if k.i == int(w[0]) and k.has("pos"): t += "  %s" % Hud.km(k.pos.length()) if v.md == 0 else ""
		mid(p, t, GR if hp > .7 else OR if hp > .4 else RD, 14); p.y += 20
static func chip() -> StyleBox: return UiKit.box("chip_on", Vector4(10, 3, 10, 3))
func _wreck(v: Dictionary) -> int:
	var N: Array = sys().sites
	for i in N.size(): if N[i].kind in [1, 4] and not done.has(int(v.sy) * 100 + i) and Space.gap(N[i].p, v.at) < 4e4: return i
	return -1

func _marks(v: Dictionary) -> void:                  ## names of what can be seen or flown to
	if v.md == 4: return
	var c: Camera3D = main.cam; var s := sys(); var L := []; var d := [v.d, int(v.di)]; var fight: bool = v.foe > 0; var used: Array[Rect2] = [Rect2(hud.cx - hud.cw / 2, 0, hud.cw, 74)]
	for i in s.stars.size(): L.append([2., "t", i, s.stars[i].p, s.stars[i].r])
	for i in s.bodies.size(): var b: Dictionary = s.bodies[i]; var g := Space.gap(b.p, v.at); if b.parent < 0 or g < b.a * 6 or g < b.r * 200: L.append([1. if b.parent < 0 else 1.5, "p", i, b.p, b.r])
	for i in s.sites.size(): L.append([.5, "n", i, s.sites[i].p, 0.])
	for q in L: if q[1] == d[0] and q[2] == d[1]: q[0] = 0.
	L.sort_custom(func(a, b): return a[0] < b[0])
	for q in L:
		var sel_: bool = q[0] == 0.; if fight and not sel_: continue
		var o := Space.off(q[3], v.at); var g := o.length(); var p3 := c.position + o.normalized() * 1e5 if g > 2e5 else o; var p := c.unproject_position(p3); var back := c.is_position_behind(p3); var in_ := not back and Rect2(Vector2(20, 20), size - Vector2(40, 40)).has_point(p); var col := GR if sel_ else CY if q[1] == "n" else TX
		if not in_:
			if sel_ and v.md < 3: var l: Vector3 = c.basis.inverse() * o; var a := Vector2(l.x, -l.y).normalized(); var e := size / 2 + a * minf(size.x, size.y) * .40; var n := a.orthogonal() * 7; draw_colored_polygon(PackedVector2Array([e + a * 13, e - a * 5 + n, e - a * 5 - n]), GR); txt(e + Vector2(16, 5), "%s %s" % [name_of(d), far(g)], GR)
			continue
		var rad: float = clampf(asin(clampf(q[4] / g, 0, 1)) / deg_to_rad(c.fov) * size.y, 0, 9999) if q[4] > 0 else 0.
		if rad > size.y * .3: continue
		if v.b >= 0 and not (q[1] == "p" and q[2] == int(v.b)):                     # behind the world next to us
			var P: Dictionary = s.bodies[int(v.b)]; var bo := Space.off(P.p, v.at); var al := bo.dot(o / g); if al > 0 and al < g and (bo - o / g * al).length() < P.r: continue
		var fin: bool = q[1] == "n" and done.has(int(v.sy) * 100 + int(q[2])); if fin: col = DIM
		var want_: bool = hud.quests.wanted(int(v.sy), q[1], int(q[2])); if want_ and not sel_: col = Color(1, .84, .5)
		var nm := brief(name_of([q[1], q[2]])); var lab := "%s%s  %s" % ["임무  " if want_ else "", nm, far(maxf(0, g - q[4]))]; var at := p + Vector2(minf(rad, 160) * .71 + 14, -minf(rad, 160) * .71 - 6); var box_ := Rect2(at - Vector2(2, 14), Vector2(font.get_string_size(lab, 0, -1, 13).x + 4, 18)); var hit := used.any(func(x): return x.intersects(box_)); if hit and not sel_: continue
		used.append(box_)
		if q[1] == "n": draw_polyline(PackedVector2Array([p + Vector2(0, -7), p + Vector2(7, 0), p + Vector2(0, 7), p + Vector2(-7, 0), p + Vector2(0, -7)]), col, 1.5, true)
		elif rad < 7: draw_arc(p, 9, 0, TAU, 24, Color(col, .6), 1.2, true)
		if sel_: brackets_(p, maxf(16, minf(rad, 200) + 8), GR)
		txt(at, lab, Color(col, .9), 13)
	if not bound(v) and route.size() and v.md != 2: var o: Vector3 = (Space.systems[route[0]].at - s.at).normalized() * 1e5; if not c.is_position_behind(c.position + o): var p := c.unproject_position(c.position + o); draw_arc(p, 13, 0, TAU, 28, GR, 1.4, true); txt(p + Vector2(18, 5), "%s  %s" % [Space.systems[route[0]].name, ly(s.at.distance_to(Space.systems[route[0]].at))], GR, 13)
	if v.md == 2: var f: Vector3 = c.position + (main.st.me.rot * Vector3.RIGHT) * 1e5; if not c.is_position_behind(f): draw_arc(c.unproject_position(f), 5, 0, TAU, 16, TX, 1.4, true)
func brackets_(p: Vector2, r: float, c: Color) -> void: for a in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]: draw_line(p + a * r, p + a * Vector2(r, r * .6), c, 1.5, true); draw_line(p + a * r, p + a * Vector2(r * .6, r), c, 1.5, true)

# ------------------------------------------------------------------ the maps
func _place() -> void:
	var e: Array = hud.tui.edge if hud.tui else [24., 0., 24., 24.]; PW = clampf(size.x * .27, 220, 300) if hud.tui else 300.; X0 = maxf(e[0], 16 if hud.tui else 24); X1 = size.x - maxf(e[2], 16 if hud.tui else 24) - PW
	side.columns = 2 if size.y < 560 else 1; go.add_theme_font_size_override("font_size", 18 if size.y >= 560 else 15); for b in [go2, swap, quest, shut]: if size.y < 560: b.add_theme_font_size_override("font_size", 13)
	box.position = Vector2(X0, 76); box.size = Vector2(PW, size.y - 76 - e[3]); side.size = Vector2(PW, 0); side.position = Vector2(X1, size.y - e[3] - side.get_combined_minimum_size().y); for b in cats.get_children() + power.get_children(): b.add_theme_font_size_override("font_size", 12 if size.y < 560 else 13); power.size = Vector2(PW, 0); power.position = Vector2(X1, side.position.y - 8 - power.get_combined_minimum_size().y)
	area = Rect2(X0 + PW + 16, 76, X1 - X0 - PW - 32, size.y - 76 - e[3]) if size.y < 560 else Rect2(0, 0, size.x, size.y)
var PW := 300.; var X0 := 24.; var X1 := 0.
func _fill() -> void:
	list.clear(); _place()
	if mode == "sys":
		var s := sys(); var add := func(t: String, m: Array, c := TX): var w: bool = hud.quests.wanted(s.id, m[0], m[1]); var i := list.add_item(t + ("   임무" if w else "")); list.set_item_metadata(i, m); list.set_item_custom_fg_color(i, Color(1, .84, .5) if w else c); if m == sel: list.select(i)
		for i in s.stars.size(): add.call("%s   %s" % [name_of(["t", i]), sort(s.stars[i])], ["t", i], Color(1, .9, .7))
		var sites_of := func(b: int): for i in s.sites.size(): if s.sites[i].body == b: var fin: bool = done.has(s.id * 100 + i); add.call("      ◇ %s%s" % [brief(s.sites[i].name), "   끝냄" if fin else ""], ["n", i], DIM if fin else CY)
		sites_of.call(-1)
		for i in s.bodies.size():
			if s.bodies[i].parent >= 0: continue
			add.call("   " + brief(s.bodies[i].name), ["p", i]); sites_of.call(i); for j in s.bodies.size(): if s.bodies[j].parent == i: add.call("         " + brief(s.bodies[j].name), ["p", j], TX.darkened(.18)); sites_of.call(j)
	elif mode == "star":
		var S := Space.systems; var me: Vector3 = sys().at; var L := []; var q := find.text.strip_edges().to_lower()
		for s in S: if s.id != sys().id: var d: float = me.distance_to(s.at); if (q in s.name.to_lower()) if q else s.cat == cat: L.append([d, s])
		L.sort_custom(func(a, b): return a[0] < b[0])
		for e in L.slice(0, 80): var i := list.add_item("%s   %s%s" % [e[1].name, ly(e[0]), "   ✓" if been.has(e[1].id) else ""]); list.set_item_metadata(i, e[1].id); list.set_item_custom_fg_color(i, TX if e[1].cat == 0 else e[1].tint.lerp(TX, .45)); if e[1].id == star: list.select(i)
	_side()
func _side() -> void:
	if mode == "": return
	if mode == "sys": go.text = "출발"; go2.text = "목적지 지정" if Gfx.touch else "목적지만"; go.disabled = sel[1] < 0 or nav().md in [3, 4]; go2.disabled = sel[1] < 0; go2.visible = true
	elif mode == "star": var ok: bool = star >= 0 and star != sys().id; go.text = "도약"; go2.text = "목적지 지정" if Gfx.touch else "목적지만"; go.disabled = not ok or nav().md in [3, 4]; go2.disabled = not ok; for i in 5: power.get_child(i).set_pressed_no_signal(i == hard - 1)
	list.deselect_all()
	for i in list.item_count: if list.get_item_metadata(i) == (sel if mode == "sys" else star): list.select(i)
	queue_redraw()
var said: Array = []; var zone := -1.

func _head(t: String, sub: String) -> void: headed = [t, sub]
var headed := ["", ""]
func _low() -> float: return (power.position.y - 22 if mode == "star" else side.position.y) - 14 - 76          ## height of the text on the right
func _call(L: Array, at: Vector2, r: float) -> void:         ## what is known, next to the thing itself, held by a line
	var w := 268.; var h := 0.; var top := size.y - 120.; var H := []
	for l in L:
		var hh := font.get_multiline_string_size(l[0], HORIZONTAL_ALIGNMENT_LEFT, w, l[2]).y + 6; if h + hh > top - 110: break
		h += hh; H.append(hh)
	var right := at.x + r + 60 + w < size.x - 20 and not (at.x + r + 60 + w > X1 - 10 and at.y + h * .5 > power.position.y - 40); var o := Vector2(at.x + r + 56 if right else at.x - r - 56 - w, clampf(at.y - 70, 90, maxf(90., size.y - h - 40))); if not right: o.x = maxf(o.x, X0 + PW + 24)
	var e := clampf(opened * 1.6 - .5, 0, 1); var ex := o.x - 14 if right else o.x + w + 14; panel(Rect2(o - Vector2(14, 8), Vector2(w + 28, h + 14))); panel(Rect2(o - Vector2(14, 8), Vector2(w + 28, h + 14))); var s := 1. if right else -1.; draw_polyline(PackedVector2Array([at + Vector2(s * (r + 9), 0), Vector2(ex - s * 14, o.y + 12), Vector2(ex, o.y + 12)]), Color(CY, .75 * e), 1.3, true); draw_line(Vector2(ex, o.y - 8), Vector2(ex, o.y + h + 6), Color(CY, .75 * e), 1.6)
	var y := 0.
	for i in H.size(): draw_multiline_string(head if i == 0 else font, o + Vector2(0, y + L[i][2]), L[i][0], HORIZONTAL_ALIGNMENT_LEFT, w, L[i][2], -1, Color(L[i][1], e)); y += H[i]
func _info(L: Array, at := Vector2.INF, r := 0.) -> void:                        ## lines on the right: [text, colour, size]
	if size.y >= 560 and at != Vector2.INF: _call(L, at, r); return
	var o := Vector2(X1, 76); var h := _low(); panel(Rect2(o, Vector2(PW, h + 4))); var y := 28.
	for l in L:
		if y > h - 8: break
		var hh := font.get_multiline_string_size(l[0], HORIZONTAL_ALIGNMENT_LEFT, PW - 28, l[2]).y
		if y + hh - l[2] > h - 6: break
		draw_multiline_string(font, o + Vector2(14, y), l[0], HORIZONTAL_ALIGNMENT_LEFT, PW - 28, l[2], -1, l[1]); y += hh + 5

func _map_sys(v: Dictionary) -> void:
	var s := sys(); _head(s.name, "휠 확대   끌기 이동   누르면 고르기   두 번 누르면 그 둘레로"); hits.clear(); tag.clear(); var spot_ := Vector2.INF; var sr := 0.; var c := _mid(); var most := _most()
	var f := Space.here(s.id, focus[0], focus[1]); var k := minf(area.size.x, area.size.y) * .46 / most * exp(zoom) * _ease(); var sq := func(p: Array) -> Vector2: return c + Vector2(p[0] - f[0] + mid_at[0], -(p[1] - f[1] + mid_at[1]) * TILT) * k
	var L := []; draw_set_transform(Vector2.ZERO)
	for i in s.stars.size(): var p: Vector2 = sq.call(s.stars[i].p); L.append([p, ["t", i], maxf(5, s.stars[i].r * k), s.stars[i].col, 0])
	for i in s.bodies.size():
		var b: Dictionary = s.bodies[i]; var P: Array = [0., 0., 0.] if b.parent < 0 else s.bodies[b.parent].p; var ctr: Vector2 = sq.call(P); var p: Vector2 = sq.call(b.p); var ra := ((p - ctr) / Vector2(1, TILT)).length()
		if b.parent >= 0 and ra < 12: continue
		if ra < 6000: _ring(ctr, ra, Color(CY, .20 if b.parent < 0 else .12), ((p - ctr) / Vector2(1, TILT)).angle())
		L.append([p, ["p", i], maxf([2., 3., 3., 3., 2.5, 3., 5., 5., 4.][b.kind] if b.parent < 0 else 2., b.r * k), Space.TILE.get(Space.TEX[b.tex] if b.tex >= 0 else "", Space.AIR[b.kind]), 1 if b.parent < 0 else 2])
	for i in s.sites.size(): L.append([sq.call(s.sites[i].p), ["n", i], 5., DIM if done.has(s.id * 100 + i) else CY, 3])
	for q in L:
		if not area.grow(-6).has_point(q[0]): continue
		hits.append([q[0], q[1], maxf(12, q[2])]); var is_: bool = q[1] == sel; var p: Vector2 = q[0]
		if q[4] == 3: draw_polyline(PackedVector2Array([p + Vector2(0, -5), p + Vector2(5, 0), p + Vector2(0, 5), p + Vector2(-5, 0), p + Vector2(0, -5)]), q[3], 1.4, true)
		else: glow_(p, minf(q[2], 400) * (6. if q[4] == 0 else 3.), Color(q[3], .8 if q[4] == 0 else .45)); draw_circle(p, minf(q[2], 3000), q[3], true, -1, true)
		if is_: brackets_(p, q[2] + 7, CY); spot_ = p; sr = q[2]
		var t := brief(name_of(q[1])); var r := Rect2(p + Vector2(q[2] + 5, -9), Vector2(font.get_string_size(t, 0, -1, 13).x, 17)); if not is_ and tag.any(func(x): return x.intersects(r)): continue
		tag.append(r); txt(r.position + Vector2(0, 14), t, Color.WHITE if is_ else CY if q[4] == 3 else TX, 13)
	var me: Vector2 = sq.call(v.at); if area.has_point(me): draw_colored_polygon(PackedVector2Array([me + Vector2(0, -8), me + Vector2(6, 6), me + Vector2(-6, 6)]), OR); txt(me + Vector2(-14, 21), "우리", OR, 13)
	var sc := 160. / k; var sx := X0 + PW + 30.; txt(Vector2(sx, size.y - 40), far(sc), DIM.lightened(.3), 12); draw_line(Vector2(sx, size.y - 30), Vector2(sx + 160, size.y - 30), DIM, 1.5)
	var I := []
	if sel[1] < 0: I = [[s.name, TX, 20], ["태양에서 %s" % ly(s.at.length()) if s.id else "태양계", DIM.lightened(.3), 14], [MissionUI.risk(main, s.danger), MissionUI.risk_colour(main, s.danger, DIM.lightened(.3)), 14], ["행성 %d개   위성 %d개   들를 곳 %d군데" % [s.bodies.filter(func(b): return b.parent < 0).size(), s.bodies.filter(func(b): return b.parent >= 0).size(), s.sites.size()], TX, 14]] + _place_text(s)
	else: I = _about(s, sel); I.insert(2, ["거리 %s\n가는 데 약 %s" % [far(left(sel)), clock(eta(sel) + 10)], GR, 14])
	_info(I, spot_, sr)
func _ring(c: Vector2, r: float, col: Color, a := 0.) -> void:          ## an orbit, brighter where the planet has just been
	draw_set_transform(c, 0., Vector2(1, TILT)); draw_arc(Vector2.ZERO, r, 0, TAU, clampi(int(r * .6), 48, 360), col, 1, true)
	for i in 5: draw_arc(Vector2.ZERO, r, a, a + .9 - i * .16, clampi(int(r * .12), 12, 90), Color(CY, .10), 1.6, true)
	draw_set_transform(Vector2.ZERO)
func _about(s: Dictionary, d: Array) -> Array:
	if d[0] == "t" and s.stars[d[1]].stop > 10.:
		var t: Dictionary = s.stars[d[1]]; var L := [[name_of(d), TX, 20], [sort(t), DIM.lightened(.3), 14]]; var ms: String = "%.1f" % t.mass if t.mass < 1e4 else "%s만" % comma(t.mass / 1e4) if t.mass < 1e8 else "%.1f억" % (t.mass / 1e8)
		L.append(["질량 태양의 %s배\n%s %s" % [ms, "사건의 지평선 지름" if t.cls == "BH" else "지름", far(t.r * 2)], TX, 14]); if s.spin and t == s.stars[0]: L.append(["자전 주기 %s" % ("%.4f초" % s.spin if s.spin < .1 else "%.2f초" % s.spin), TX, 14])
		L.append(["조석 한계: 반지름의 %d배" % int(t.stop * .6), OR, 13]); return L
	if d[0] == "t": var t: Dictionary = s.stars[d[1]]; return [[name_of(d), TX, 20], ["%s형 별" % t.cls, DIM.lightened(.3), 14], ["질량 태양의 %.2f배\n크기 태양의 %.2f배\n표면 온도 %s K\n밝기 태양의 %s배" % [t.mass, t.r / 6.957e8, comma(t.temp), "%.4f" % t.lum if t.lum < .1 else "%.2f" % t.lum], TX, 14]]
	if d[0] == "n": var n: Dictionary = s.sites[d[1]]; var fin: bool = done.has(s.id * 100 + int(d[1])); return [[n.name, TX, 20], [SITE[n.kind], CY, 14], ["끝낸 곳" if fin else ["수리, 보급, 정비창, 임무", "예비 부품. 매복 가능", "상선 피격 중", "해적 주둔", "정체 불명. 대체로 함정"][n.kind], TX, 14]]
	var b: Dictionary = s.bodies[d[1]]; var L := [[b.name, TX, 20], [("%s의 위성   " % s.bodies[b.parent].name if b.parent >= 0 else "") + Space.KIND[b.kind], DIM.lightened(.3), 14], [SRC[b.src] + ("\n존재 논란 있음" if b.flag else ""), [GR, CY, OR][b.src], 13]]
	L.append(["지름 %s km (지구의 %.2f배)\n표면 온도 %d ℃\n하루 %s\n공전 %s\n궤도 반지름 %s" % [comma(b.r * 2 / 1e3), b.r / 6.371e6, b.temp - 273, _span(b.rot * 3600), _span(b.per), far(b.a)], TX, 14]); if b.note: L.append([b.note, DIM.lightened(.4), 13])
	return L
static func _place_text(s: Dictionary) -> Array:      ## what is known about a far place
	if s.cat == 0: return []
	var L := [[["", "블랙홀", "펄서", "성운", "성단", "은하", "퀘이사"][s.cat] + ("   지름 %s" % ly(s.size * 2) if s.size > 0 else ""), CY, 14]]
	if s.cat == 2: L.append([("마그네타" if s.mag else "회전하는 중성자별") + "\n자전 주기 %s%s" % ["%.4f초" % s.spin if s.spin < .1 else "%.2f초" % s.spin, "  (화면에서는 0.5초)" if s.spin < .5 else ""], TX, 13])
	if s.cat == 6: L.append(["적색편이 %.3f%s" % [s.z, "   제트 있음" if s.jet else ""], TX, 13])
	if s.note.strip_edges(): L.append([s.note.strip_edges(), DIM.lightened(.4), 13])
	L.append([["측정된 값", "대략의 값", "일부는 가정한 값"][s.src] + ("   거리 오차 약 %d%%" % s.err if s.err else ""), [GR, CY, OR][s.src], 13]); return L
static func _span(s: float) -> String: s = absf(s); return "%.1f시간" % (s / 3600) if s < 172800 else "%.1f일" % (s / 86400) if s < 4e7 else "%.1f년" % (s / 3.156e7) if s < 3e10 else "%s년" % comma(s / 3.156e7)

func _map_star(_v: Dictionary) -> void:
	var S := Space.systems; var cur := sys(); var deep := cat > 0; _head("별 지도", "끌기 돌리기   휠 확대   누르면 고르기" + ("   고리 한 칸 = 거리 10배" if deep else "")); hits.clear(); tag.clear(); var spot_ := Vector2.INF; var c := _mid(); var B := Basis(Vector3.RIGHT, pit) * Basis(Vector3.UP, yaw); var k := minf(area.size.x, area.size.y) * .5 / reach * _ease()
	var pr := func(p: Vector3) -> Vector3: var q: Vector3 = B * (p - eye); var z := 1. / (1. - q.z / (reach * 5.)) if q.z < reach * 4 else 5.; return Vector3(c.x + q.x * k * z, c.y - q.y * k * z, z)
	var spot := func(s: Dictionary) -> Vector3: var w: Vector3 = s.at - cur.at; var l := w.length(); return s.at if not deep else w * (log(1. + l) / log(10.) / maxf(l, 1e-6))
	var me: Vector3 = pr.call(spot.call(cur)); var L := []
	if deep:                                         # every ring ten times as far as the one before
		for i in range(1, 11):
			var pts := PackedVector2Array(); for a in 73: var q: Vector3 = pr.call(Vector3(cos(a * TAU / 72), 0, sin(a * TAU / 72)) * i); pts.append(Vector2(clampf(q.x, area.position.x, area.end.x), clampf(q.y, area.position.y, area.end.y)))
			if i < reach * 1.5: draw_polyline(pts, Color(LN, .75), 1, true)
			var at: Vector3 = pr.call(Vector3(cos(-yaw + .9), 0, sin(-yaw + .9)) * i); var tx := ly(pow(10., i)).replace(".0", ""); if i < reach * 1.2 and (i > 1 or reach < 6) and area.grow(-40).has_point(Vector2(at.x, at.y)): txt(Vector2(at.x + 4, at.y - 4), tx, DIM.lightened(.12), 11)
	for s in S:
		if (s.cat == 0) == deep and s.id != star and s.id != cur.id: continue
		var q: Vector3 = pr.call(spot.call(s)); if q.z <= 0 or not area.grow(-6).has_point(Vector2(q.x, q.y)): continue
		L.append([q.z, s, Vector2(q.x, q.y), cur.at.distance_to(s.at)])
	if not deep:                                     # the plane we stand on: rings every ten light years, and how far above or below it a star is
		for i in [5., 10., 20., 40.]:
			if i > reach * 1.3: continue
			var pts := PackedVector2Array(); for a in 73: var q: Vector3 = pr.call(cur.at + Vector3(cos(a * TAU / 72), 0, sin(a * TAU / 72)) * i); pts.append(Vector2(q.x, q.y))
			draw_polyline(pts, Color(CY, .16), 1, true); var at: Vector3 = pr.call(cur.at + Vector3(cos(-yaw + .9), 0, sin(-yaw + .9)) * i); txt(Vector2(at.x + 4, at.y - 3), "%d광년" % i, Color(CY, .45), 10)
		for q in L: if q[3] < 16.: var f: Vector3 = pr.call(Vector3(q[1].at.x, cur.at.y, q[1].at.z)); draw_line(q[2], Vector2(f.x, f.y), Color(CY, .20 * (1. - q[3] / 18.)), 1., true); draw_circle(Vector2(f.x, f.y), 1.5, Color(CY, .3))
	L.sort_custom(func(a, b): return a[0] < b[0])
	var goal: int = star if star >= 0 and star != cur.id else int(route[0]) if route.size() else -1
	if goal >= 0: var b: Vector3 = pr.call(spot.call(S[goal])); var u := Vector2(b.x - me.x, b.y - me.y); for i in 30: var t := fposmod(i / 30. + Net.now() * .02 * hard, 1.); var w: float = 3. + 6. * (1. - absf(2. * t - 1.)); var n := u.normalized().orthogonal() * w; draw_line(Vector2(me.x, me.y) + u * t - n, Vector2(me.x, me.y) + u * t + n, Color(HC[hard - 1], .75), 1.2, true)          # the pleats on the way
	for q in L:
		var s: Dictionary = q[1]; var own: bool = s.cat == cat or s.id == star; var r := clampf((2.2 + pow(s.stars[0].lum, .16) * 1.6) * q[0], 1.4, 9.) if s.cat == 0 else 4.5 * clampf(q[0], .7, 1.6); var a := (clampf(1.1 - q[3] / 60., .4, 1.) if s.cat == 0 else 1.) if own else .22; var col: Color = s.stars[0].col if s.cat == 0 else s.tint
		if own: glow_(q[2], r * (4.5 if s.cat == 0 else 5.5), Color(col, a * .55))
		_sign(q[2], r, s.cat, Color(col, a)); if own: hits.append([q[2], s.id, maxf(10, r + 4)])
		if been.has(s.id): draw_arc(q[2], r + 3.5, 0, TAU, 20, Color(CY, .7), 1.1, true)
	for q in [2, 1, 0]:
		for e in L:
			var s: Dictionary = e[1]; var rank := 2 if s.id in [star, cur.id, goal] else 1 if s.cat == cat and (deep or e[3] < 10.) else 0; if rank != q or s.id == star and size.y >= 560 or (rank == 0 and (deep or reach > 14 and s.stars[0].lum < .3 or tag.size() > 60)): continue
			var wd := font.get_string_size(s.name, 0, -1, 12 if rank < 2 else 14).x; var r := Rect2(e[2] + (Vector2(16, -9) if rank == 2 and s.id != cur.id else Vector2(9, -9)), Vector2(wd, 16)); if s.id == goal and e[2].x < me.x and e[2].x - wd - 20 > area.position.x: r.position.x = e[2].x - wd - 20
			if rank < 2 and (not area.encloses(r) or tag.any(func(x): return x.intersects(r))): continue
			tag.append(r); txt(r.position + Vector2(0, 13), s.name, OR if s.id == cur.id else Color.WHITE if s.id == star else TX if rank else Color(DIM, .9), 12 if rank < 2 else 14)
	if star >= 0: for e in L: if e[1].id == star: brackets_(e[2], 13, CY); spot_ = e[2]
	var all := S.filter(func(s): return s.cat == cat); txt(Vector2(X0 + PW + 30, size.y - 30) if size.y >= 560 else area.position + Vector2(14, area.size.y - 14), "%s %d곳 중 가 본 곳 %d곳" % [CAT[cat], all.size(), all.filter(func(s): return been.has(s.id)).size()], DIM.lightened(.3), 12)
	txt(Vector2(X1, power.position.y - 8), "접는 강도: %d단계 %s" % [hard, HARD[hard - 1]], HC[hard - 1], 14)
	if star < 0: _info([["지금 위치: " + cur.name, TX, 20], ["셀수록 빠르고 반동이 큼. 3단계부터 함체 손상, 추격", TX, 14]]); return
	var t: Dictionary = S[star]; var P: Array = t.bodies.filter(func(b): return b.parent < 0); var d: float = cur.at.distance_to(t.at); var I := [[t.name, TX, 20]]
	if star != cur.id:
		var q := toll(d, hard); I.append(["%s   약 %s" % [ly(d), clock(q.time + 12)], GR, 15]); I.append(["반동  정전 %d초   열 +%d%%%s%s%s" % [q.dark, q.heat * 100, "\n함체 손상 %.0f%%" % maxf(1, q.tear * 100) if q.tear > 0 else "", "\n추격 확률 %d%%" % (q.wake * 100) if q.wake > 0 else "", "\n도착 오차 최대 %s배" % ("%.1f" % (1 + q.miss) if q.miss < 2 else str(int(1 + q.miss))) if hard > 1 else ""], HC[hard - 1], 13])
	else: I.append(["현재 위치", GR, 14])
	I.append([MissionUI.risk(main, t.danger), MissionUI.risk_colour(main, t.danger, DIM.lightened(.3)), 13]); I.append(["%s%s%s" % [sort(t.stars[0]), " 외 %d개" % (t.stars.size() - 1) if t.stars.size() > 1 else "", "   가 봄" if been.has(star) else ""], DIM.lightened(.3), 13]); I.append_array(_place_text(t))
	if P.size(): I.append(["행성 %d개" % P.size(), CY, 15])
	for b in P: I.append(["%s\n%s   %.2f배   %s%s" % [b.name.trim_prefix(t.name + " "), Space.KIND[b.kind], b.r / 6.371e6, ["측정", "추정", "가상"][b.src], ", 논란 중" if b.flag else ""], TX if b.src < 2 else DIM.lightened(.25), 13])
	_info(I, spot_, 14.)
func _sign(p: Vector2, r: float, c: int, col: Color) -> void:          ## a small sign for each sort of place
	match c:
		1: draw_circle(p, r, Color(0, 0, 0, col.a), true, -1, true); draw_arc(p, r, 0, TAU, 24, col, 1.6, true); draw_line(p - Vector2(r * 1.9, -r * .5), p + Vector2(r * 1.9, -r * .5), col, 1.3, true)
		2: draw_circle(p, r * .55, col, true, -1, true); draw_line(p - Vector2(r, -r) * 1.5, p + Vector2(r, -r) * 1.5, Color(col, col.a * .8), 1.4, true)
		3: for i in 4: draw_circle(p + Vector2.from_angle(i * 1.7) * r * .55, r * .85, Color(col, col.a * .38), true, -1, true)
		4: for i in 7: draw_circle(p + Vector2.from_angle(i * 2.4) * r * .16 * i, r * .24, col, true, -1, true)
		5: draw_arc(p, r * 1.2, .3, 2.6, 14, col, 1.6, true); draw_arc(p, r * 1.2, .3 + PI, 2.6 + PI, 14, col, 1.6, true); draw_circle(p, r * .45, col, true, -1, true)
		6: draw_line(p - Vector2(0, r * 2), p + Vector2(0, r * 2), Color(.6, .75, 1, col.a), 1.4, true); draw_circle(p, r * .7, col, true, -1, true); draw_arc(p, r * 1.15, 0, TAU, 20, Color(col, col.a * .6), 1, true)
		_: draw_circle(p, r, col, true, -1, true)

func _gui_input(e: InputEvent) -> void:
	if mode == "": return
	accept_event()
	if e is InputEventMouseMotion and e.button_mask & (MOUSE_BUTTON_MASK_LEFT | MOUSE_BUTTON_MASK_RIGHT):
		idle = Net.now()
		if mode == "star": yaw += e.relative.x * .006; pit = clampf(pit + e.relative.y * .006, -1.5, 1.5)
		else: var k := _scale(); mid_at[0] += e.relative.x / k; mid_at[1] -= e.relative.y / k / TILT
	elif e is InputEventMouseButton and e.pressed:
		if e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			var up: bool = e.button_index == MOUSE_BUTTON_WHEEL_UP
			if mode == "star": reach = clampf(reach * (.88 if up else 1.13), 5 if cat == 0 else 1, 130 if cat == 0 else 14)
			else: var k := _scale(); var z := zoom; zoom = clampf(zoom + (.3 if up else -.3), -.5, 18); var q: Vector2 = (e.position - _mid()) / k / Vector2(1, TILT); var f: float = 1. - exp(z - zoom); mid_at[0] -= q.x * f; mid_at[1] += q.y * f
		elif e.button_index == MOUSE_BUTTON_LEFT:
			find.release_focus(); var best := []; var bd := 1e9
			for h in hits: var d: float = h[0].distance_to(e.position); if d < h[2] + 6 and d < bd: bd = d; best = h
			if best.size():
				_pick(best[1])
				if e.double_click:
					if mode == "star": eye = Space.systems[star].at if cat == 0 else eye
					else: focus = sel.duplicate(); mid_at = [0., 0., 0.]; zoom = clampf(zoom + 1.5, 0, 18)
func _scale() -> float:
	return minf(area.size.x, area.size.y) * .46 / _most() * exp(zoom)
func _most() -> float:                               ## how much of the system the map has to show
	var most := 1e9 if sys().bodies.size() else 0.; for b in sys().bodies: most = maxf(most, Space.gap(b.p, [0., 0., 0.]))
	if sys().bodies.is_empty(): for b in sys().sites + sys().stars: most = maxf(most, Space.gap(b.p, [0., 0., 0.])); most = maxf(most, minf(Space.gap(nav().at, [0., 0., 0.]), 1e14)); most = maxf(most, sys().stars[0].r * 20)
	return most
