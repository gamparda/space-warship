class_name DockUI extends HudBase
## Coming alongside: how far, how fast and how straight, what the pilot is doing, and the captain's own hand on the nozzles.
## Everything shown is what the server measured; the ship is moved there by its nozzles alone (sim/dock.cpp).
enum { FAR, LINE, SLIDE, TOUCH, PULL, HELD, LEAVE, BACK, HOLD, MANUAL, FLY }
const SAY := ["접근", "진입", "측면 접근", "접촉", "고정", "정박", "분리", "이탈", "정거장 옆 대기", "수동: 접안구 앞", "수동: 접근"]
var hud: Hud; var B := {}; var push := Vector3.ZERO; var stop := false; var sent := -1.; var hiss := 0.; var go_on := false; var was := -1
func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE
	for q in [["skip", "건너뛰기", skip], ["hand", "직접 조종", hand], ["off", "그만두기", off]]:
		var b := Button.new(); b.text = q[1]; b.focus_mode = FOCUS_NONE; b.add_theme_font_size_override("font_size", 15); b.pressed.connect(q[2]); add_child(b); b.visible = false; B[q[0]] = b
func dk() -> Dictionary: return main.st.get("nav", {}).get("dk", {})
func ph() -> int: return int(dk().get("ph", -1))
func moored() -> bool: return ph() in [HELD, HOLD]
func busy() -> bool: return ph() >= 0 and not moored()
func by_hand() -> bool: return ph() == MANUAL
func flying() -> bool: return ph() == FLY           ## the captain brings her there as in any flight
func going() -> bool: return ph() in [LEAVE, BACK]
func skip() -> void: main.net.send("undock 1" if going() else "dock 1"); main.sfx.play("click")
func hand() -> void: main.net.send("dkhand %d" % int(not bool(dk().get("hand", 0)))); main.sfx.play("click"); push = Vector3.ZERO
func off() -> void: go_on = false; main.net.send("undock"); main.sfx.play("click")
func leave_for() -> void: go_on = true; main.net.send("undock")          ## off, and then where we wanted to go

func input(k: int) -> bool:                          ## held keys are asked for every frame; here they are only kept from meaning something else
	return by_hand() and k in [KEY_W, KEY_A, KEY_S, KEY_D, KEY_R, KEY_F, KEY_Z]
func steer() -> bool:                                ## true: the keys are ours now
	if not by_hand(): return false
	var t: TouchUI = hud.tui; var K := func(k: int) -> float: return float(main.key(k))
	var p := Vector3(clampf(K.call(KEY_W) + K.call(KEY_SHIFT), 0, 1) - K.call(KEY_S) + main.pad.y, K.call(KEY_A) - K.call(KEY_D) - main.pad.x, K.call(KEY_R) - K.call(KEY_F))
	var z: bool = main.key(KEY_Z) or main.key(KEY_CTRL); if t: p.z += float(t._held("dkup")) - float(t._held("dkdown")); z = z or t._held("dkstop") > 0
	if main.inside.on and not main.inside.seated: p = Vector3.ZERO; z = false
	if p != Vector3.ZERO: stop = false
	elif z: stop = true
	if p != push or Net.now() - sent > .25: push = p; sent = Net.now(); main.net.send("dkpush %.2f %.2f %.2f %d" % [clampf(p.x, -1, 1), clampf(p.y, -1, 1), clampf(p.z, -1, 1), int(stop)])
	return true

func note(k: String, v: int) -> bool:                ## what the server says about it
	var S: Callable = main.say; var x: Sfx = main.sfx
	match k:
		"dkgo": S.call("접안구보다 큽니다. 옆에 세우고 셔틀로 건너갑니다" if v else "접안 시작", TX)
		"dkoff": S.call("걸쇠 해제. 출항", TX); x.play("clamp", -2, 1.25)
		"dktouch": x.play("clank", -3, 1.1); main.shake = maxf(main.shake, .12)
		"dklatch": S.call("접촉. 걸쇠 작동", GR); x.play("clank", -3, 1.1); x.play("groan", -10, 1.3); main.shake = maxf(main.shake, .12)
		"dkhard": x.play("clamp", 2); main.shake = maxf(main.shake, .25)
		"dkbounce": S.call("접안 속도 초과. 튕겨 나왔습니다", OR); x.play("clank", 4, .8); x.play("groan", -2); main.shake = maxf(main.shake, .9)
		"dkfail": S.call("접안 실패. 추진기 확인", RD); x.play("unlock")
		"dkfree":
			S.call("적 출현. 접안 중단" if v else "출항 완료", OR if v else TX); if go_on: hud.nav.drive.call_deferred()
			go_on = false
		_: return false
	return true

func _process(_dt: float) -> void:
	var d := dk() if main.started and main.st.size() else {}; var p := int(d.get("ph", -1)); var u := loud(d)
	if u > .02 and Net.now() > hiss: hiss = Net.now() + .28; main.sfx.play("jets", linear_to_db(clampf(u, .03, 1.)) - 9., randf_range(.92, 1.08))
	visible = p >= 0 and p != HELD and p != HOLD and not main.inside.on and hud.nav.mode == "" and not hud.quests.visible and not hud.sw.visible and not hud.at_yard() and not main.ferry
	if p != was:
		if p in [MANUAL, FLY]: main.want = 0.; main.thr_sent = 0.; main.slow = false          # whoever takes the ship over finds the engines at rest
		if p == MANUAL: main.say("접안구 앞   " + ("막대: 앞뒤·좌우   오른쪽 단추: 위아래·멈춤" if Gfx.touch else "W S 앞뒤   A D 좌우   R F 위아래   Z 멈춤"), CY)
		if p == FLY: main.say("수동 전환. 접안구 앞에서 속도를 줄이면 미세 조종", CY)
		was = p
	if not visible: return
	var in_ := p < HELD or p in [MANUAL, FLY]; B.skip.visible = in_ or going(); B.hand.visible = (in_ and p != PULL or p == BACK) and (not d.big or p in [FAR, FLY]); B.hand.text = "자동 조종" if d.hand else "직접 조종"; B.off.visible = in_ and p != PULL
	var r := area(); var x := r.position.x + 12.; for k in ["skip", "hand", "off"]: if B[k].visible: B[k].reset_size(); B[k].position = Vector2(x, r.end.y + 2); x += B[k].size.x + 6
	queue_redraw()
static func loud(d: Dictionary) -> float:            ## how much gas streams out, 0..1
	var s: String = d.get("u", ""); var n := 0; for i in s.length(): n += s.unicode_at(i) - 48
	return clampf(n / 240., 0, 1)
func area() -> Rect2: var w := minf(hud.cw, 520.); return Rect2(hud.cx - w / 2, 84, w, 96)
func _draw() -> void:
	var d := dk(); if d.is_empty(): return
	var r := area(); var p := int(d.ph); var e: Array = d.e; var v: Array = d.v; var o := r.position; panel(r.grow_individual(0, 0, 0, 42 if B.skip.visible else 0)); var close: bool = p in [SLIDE, TOUCH, PULL] or p == MANUAL and absf(e[0]) < 60. and absf(e[2]) < 60.
	put(head, o + Vector2(14, 22), SAY[p], CY, 15); put(font, Vector2(r.end.x - 14, o.y + 22), "%d초" % int(d.t), DIM, 13, 2)
	var far := Vector3(e[0], e[1], e[2]).length(); var fast := Vector3(v[0], v[1], v[2]).length(); var slide := Vector2(e[0], e[2]).length(); var W := r.size.x / 4
	var C := [["남은 거리", NavUI.far(maxf(0, d.gap)) if close and d.gap >= 100 else "%.1f m" % maxf(0, d.gap) if close else NavUI.far(far), TX], ["다가가는 속도" if close else "속도", "%.2f m/s" % v[1] if close else "%.1f m/s" % fast, (GR if v[1] < .9 else RD if d.gap < 12. else OR) if close else TX],
		["어긋남", "%.1f m" % slide if slide < 100 else NavUI.far(slide), GR if slide < 1.2 else OR], ["기울기", "%.1f°" % d.tilt, GR if d.tilt < 2.5 else OR]]
	for i in 4: put(font, o + Vector2(14 + W * i, 44), C[i][0], DIM.lightened(.2), 12); put(num, o + Vector2(14 + W * i, 67), C[i][1], C[i][2], 20)
	var L := []; for q in [[e[0], "앞으로", "뒤로"], [e[1], "왼쪽으로", "오른쪽으로"], [e[2], "위로", "아래로"]]: if absf(q[0]) >= .05: L.append("%s %s" % [q[1] if q[0] > 0 else q[2], "%.1f m" % absf(q[0]) if absf(q[0]) < 100 else NavUI.far(absf(q[0]))])
	fit_txt(o + Vector2(14, 87), "   ".join(L) if L.size() else "정렬", r.size.x - 28, TX, 13)
	if main.dock_eye(): _eye(d)
func _eye(d: Dictionary) -> void:                    ## over the picture of the camera beside our lock: the middle of the lock, and where it will go
	var t := Rect2(hud.tex.position, hud.tex.size); var c := t.get_center(); var g := Color(CY, .8); draw_rect(t, Color(CY, .25), false, 1.)
	for a in 4: var u := Vector2.from_angle(a * PI / 2); draw_line(c + u * 9, c + u * 26, g, 1.5)
	draw_arc(c, 9, 0, TAU, 32, g, 1.2, true); put(font, t.position + Vector2(10, 20), "접안구 카메라", TX, 13); put(num, Vector2(t.end.x - 10, t.position.y + 20), "%.1f m" % maxf(0, d.gap), TX, 15, 2)
