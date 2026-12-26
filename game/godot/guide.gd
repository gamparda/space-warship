class_name Guide extends CanvasLayer
## What to do next, for somebody who has never sat here: one card with one thing on it, and a frame round what has to be pressed.
## Nothing is counted off: the card is worked out from how matters stand, so it is right again after a detour, an ambush or a dropped job.
## Once a thing has been learnt the card shrinks to a line that names the next step.
const FILE := "user://captain.cfg"
const ALL := ["look", "job", "yard", "drill", "fight", "hurt", "war", "warmap", "fleet"]
static var forced := false                            # a test wants to see it
var main: Node3D; var hud: Hud; var on := true; var known := {}; var card := PanelContainer.new(); var head := Label.new(); var text := Label.new(); var foot := HBoxContainer.new(); var skip := Button.new(); var hide_ := Button.new(); var call_ := Button.new(); var ring := Control.new()
var id := ""; var now := {}; var at := Rect2(); var tick := 0; var yaw0 := INF; var turned := 0.; var bought := -1; var hurt_t := 0.; var chase := 0.; var kills := -1; var said := ""; var paid := 0; var fold := 0.; var asked := 0.; var rank := -1

func setup(m: Node3D, h: Hud) -> void:
	main = m; hud = h; layer = 5; if not Opt.quiet(): _load()
	elif not forced: on = false
	ring.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); ring.mouse_filter = Control.MOUSE_FILTER_IGNORE; ring.draw.connect(_ring); add_child(ring); add_child(card); card.theme = h.theme; card.visible = false; card.mouse_filter = Control.MOUSE_FILTER_STOP
	card.add_theme_stylebox_override("panel", UiKit.box("box", Vector4(20, 14, 18, 14))); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 6); v.mouse_filter = Control.MOUSE_FILTER_IGNORE; card.add_child(v)
	head.add_theme_font_override("font", HudBase.letters(700)); head.add_theme_font_size_override("font_size", 18); head.add_theme_color_override("font_color", Color(1, .84, .5)); v.add_child(head); head.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	text.add_theme_font_size_override("font_size", 15); text.add_theme_constant_override("line_spacing", 4); text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; v.add_child(text)
	foot.add_theme_constant_override("separation", 6); foot.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.add_child(foot)
	for q in [[call_, "", _call], [skip, "넘어가기", _skip], [hide_, "안내 끄기", func(): put(false)]]: q[0].text = q[1]; q[0].focus_mode = Control.FOCUS_NONE; q[0].add_theme_font_size_override("font_size", 13); q[0].pressed.connect(q[2]); foot.add_child(q[0])
	UiKit.go(call_, Vector4(14, 6, 14, 7))
func _load() -> void:
	var c := ConfigFile.new(); c.load(FILE); on = bool(c.get_value("guide", "on", true)); for k in c.get_value("guide", "known", []): known[k] = true
func _keep() -> void:
	if Opt.quiet(): return
	var c := ConfigFile.new(); c.load(FILE); c.set_value("guide", "on", on); c.set_value("guide", "known", known.keys()); c.save(FILE)
func put(v: bool) -> void:
	on = v; _keep(); main.sfx.play("click", -4); if not v: main.say("안내를 껐습니다. %s에서 다시 켭니다" % ("메뉴" if Gfx.touch else "Esc 메뉴"))
func again() -> void: known = {}; turned = 0.; yaw0 = INF; bought = -1; kills = -1; put(true)          ## from the beginning
func learn(k: String) -> void:
	if not known.has(k): known[k] = true; _keep(); main.sfx.play("lock", -8., 1.3)
func _skip() -> void: main.sfx.play("click", -6); learn(now.get("id", ""))
func _call() -> void: main.sfx.play("click"); if now.has("do"): now.do.call()

# ------------------------------------------------------------------ what stands on the card
func k(pc: String, touch: String) -> String: return touch if Gfx.touch else pc
func say(what: String, h: String, t: String, p: Variant = null, more := {}) -> Dictionary: var d := {id = what, h = h, t = t, p = p}; d.merge(more); return d
func nav() -> Dictionary: return main.st.get("nav", {})
func button(root: Node, t: String) -> Variant:       ## the first one with these words on it
	for b in root.find_children("*", "Button", true, false): if b.is_visible_in_tree() and b.text.begins_with(t) and not b.disabled: return b
	return null
func key_(i: String) -> Variant:                     ## an order of the bar, or the round key for fingers
	if hud.tui: return finger(i)
	return hud.btn[i] if hud.btn.has(i) and hud.btn[i].is_visible_in_tree() else null
func finger(i: String) -> Variant:
	if hud.tui and hud.tui.active(): for b in hud.tui.B: if b.id == i: return Rect2(b.p - Vector2(b.r, b.r), Vector2(b.r, b.r) * 2)
	return null
func strip() -> Variant: return finger("nav") if hud.tui else Rect2(hud.cx + hud.cw / 2 - 92, 38, 84, 28)

func _look() -> Dictionary:
	if main.st.is_empty() or not main.started or not main.st.me.alive or main.photo or main.ferry or hud.letter.visible or hud.toll.visible or hud.sheet.visible or hud.helpp.visible or hud.opts.visible or hud.sw.visible or hud.almanac.visible or hud.dock.visible: return {}
	if hud.warui.shown: return _paper()
	if main.st.has("bt2"): var f := _fleet(); if f.size(): return f
	if main.inside.on and not main.inside.seated: return {}
	var m: Dictionary = main.st.me
	if hud.yard.visible: return _yard()
	if kills >= 0 and int(m.kills) > kills and not known.has("fight"): learn("fight")
	if not known.has("hurt") and m.get("flt", []).size():
		hurt_t += .1; if hurt_t > 14.: learn("hurt")
		return say("hurt", "배 안에서 고장이 났습니다", "수리반이 이미 뛰어가고 있습니다. 그대로 싸워도 됩니다. %s 직접 가서 고칠 수도 있습니다." % k("Tab을 누르면 함선 안으로 들어가", "함교 단추로 함선 안에 들어가"), key_("inside") if not hud.tui else finger("inside"))
	if hurt_t > 0. and m.get("flt", []).is_empty(): learn("hurt"); hurt_t = 0.
	if nav().is_empty() or int(nav().foe) > 0: return _fight(m)
	if nav().has("dk") and hud.docking.busy(): return _pilot()
	if not known.has("look"):
		if yaw0 == INF: yaw0 = main.yaw
		turned += absf(angle_difference(yaw0, main.yaw)); yaw0 = main.yaw; if turned > .6: learn("look")
		return say("look", "먼저 둘러보십시오", ("이 배가 우리 배입니다. 일을 받아 돈을 벌고, 배를 키워서 전쟁에 나갑니다. " if hud.yard.ours() else "") + k("마우스를 누른 채로 끌면 배 둘레를 돕니다. 휠은 멀리, 가까이입니다.", "빈 곳을 끌면 배 둘레를 돕니다. 두 손가락으로 벌리면 가까워집니다."))
	var j := _next(); if j.size(): return j
	return _job()

func _pilot() -> Dictionary:                         ## coming alongside, or off
	if hud.docking.going(): return say("job", "출항 중입니다", "정거장에서 떨어질 때까지 손댈 것이 없습니다. 바로 나가려면 %s." % k("H", "건너뛰기"), hud.docking.B.skip)
	if hud.docking.by_hand() or hud.docking.flying(): return say("job", "직접 대는 중입니다", "어려우면 자동 조종으로 돌리십시오. 배가 알아서 댑니다.", hud.docking.B.hand)
	return say("job", "정박하는 중입니다", "배가 알아서 댑니다. 기다리기 싫으면 %s." % k("H를 한 번 더 누르십시오", "건너뛰기를 누르십시오"), hud.docking.B.skip)

func _cheap() -> String:                             ## a part we can pay for, next to what is fitted
	if not hud.yard.ours(): return ""
	var best := ""; var c := 1e9
	for key in hud.yard.data.N: var q: Array = hud.yard.n(key); if q[3] > 0 and q[3] <= int(hud.yard.data.cr) and (q[4] or q[0]) and q[3] < c: c = q[3]; best = key
	return best
func _parts() -> int:
	var n := 0; for key in hud.yard.data.N: n += int(hud.yard.data.N[key][0])
	return n
func _yard() -> Dictionary:
	if known.has("yard"): return say("yard", "부품을 달았습니다", "", hud.yard.out, {call = "정비창 닫기", do = func(): hud.yard.close()}) if bought >= 0 and _parts() > bought else {}
	if bought < 0: bought = _parts()
	elif _parts() > bought: learn("yard"); return {}
	if hud.yard.tab: return say("yard", "정비창", "부품은 업그레이드 화면에서 답니다.", hud.yard.tabs[0])
	var c := _cheap(); if c == "": return say("yard", "지금은 살 것이 없습니다", "돈을 더 벌어서 다시 오십시오. 부품은 배에 붙은 칸부터 바깥으로 이어서 답니다.", hud.yard.out, {go = true})
	if hud.yard.at == "" or not hud.yard.node.has(hud.yard.at): return say("yard", "부품을 하나 달아 보십시오", "선이 이어진 칸만 살 수 있습니다. 지금 살 수 있는 칸 하나를 표시했습니다. %s 무엇이 달라지는지 아래에 나옵니다." % k("마우스를 올리면", "누르면"), _node(c))
	return say("yard", "부품을 하나 달아 보십시오", "아래 숫자가 이 부품을 달았을 때의 변화입니다. 마음에 들면 구입을 누르십시오.", hud.yard.but if hud.yard.but.size.x > 0 else _node(c))
func _node(c: String) -> Rect2: var y := hud.yard; var p: Vector2 = y.o + Vector2(y.node[c][0], y.node[c][1]) * y.k; var r: float = YardUI.Z * .5 * y.k; return Rect2(p - Vector2(r, r), Vector2(r, r) * 2)

func _next() -> Dictionary:                          ## what is new since the last job: the yard, practice, the war
	var N := nav(); var tied: bool = hud.docking.moored(); var free: bool = int(N.md) == 0; var Q := hud.quests; if not free or Q.visible or hud.nav.mode: return {}
	if not known.has("job") or not hud.yard.ours(): if not known.has("job"): return {}
	if not known.has("yard") and _cheap() and N.hb >= 0:
		if tied: return say("yard", "번 돈으로 배를 고치십시오", "%s cr이 있습니다. 정비창에서 부품을 달면 배가 바로 세집니다." % NavUI.comma(hud.yard.data.cr), hud.berthb)
	if not known.has("drill") and N.hb >= 0:
		if tied: return say("drill", "쏘는 법을 익혀 두십시오", "해적은 곧 만납니다. 출항해서 연습 표적을 쏴 보십시오. 맞받아 쏘지 않습니다.", hud.offb)
		return say("drill", "쏘는 법을 익혀 두십시오", "연습 표적을 부르면 22 km 앞에 배가 한 척 섭니다. 맞받아 쏘지 않습니다.", call_, {call = "표적 부르기", do = func(): main.net.send("drill"); learn("drill")})
	if hud.yard.ours() and not known.has("war"):
		var W := hud.warui
		if int(W.war.get("no", -1)) >= 0: learn("war")
		elif int(W.war.get("can", -1)) >= 0 and hud.docking.moored(): return say("war", "첫 전역이 열렸습니다", "용병으로 전쟁에 들어갑니다. 편을 고르고, 적의 땅을 하나씩 빼앗습니다. %s" % k("F4를 누르십시오.", "전역 단추를 누르십시오."), hud.warb, {call = "전역 열기", do = func(): W.open()})
	return {}

static func best(L: Array, here: int) -> int:        ## the easiest thing on the board: near, and nobody shoots
	var b := -1; var v := 1e9
	for i in L.size():
		var m: Array = L[i]; var s: float = [0., 3., 30., 60., 80., 90., 100.][int(m[0])] + (0. if int(m[1]) == here else 10. + Space.systems[int(m[1])].at.distance_to(Space.systems[here].at))
		if s < v: v = s; b = i
	return b
func _row(m: Array, t: String) -> Variant:           ## the key beside this job on the board
	for r in hud.quests.body.get_children(): if r is PanelContainer: for l in r.find_children("*", "Label", true, false): if l.text == UiKit.words(MissionUI.what(m)): return button(r, t)
	return null
func _job() -> Dictionary:
	var N := nav(); var Q := hud.quests; var U := hud.nav; var tied: bool = hud.docking.moored(); var here := int(N.sy); var md := int(N.md)
	if hud.yard.ours() and paid == 0 and Q.merit > 0: paid = 1; learn("job")
	if md == 4: return say("job", "도약 중입니다", "도착까지 손댈 것이 없습니다.")
	if md in [1, 3]: return say("job", "출발 준비 중입니다", "배가 뱃머리를 돌리고 나면 저절로 떠납니다.")
	if md == 2: return say("job", "항행 중입니다", "도착하면 배가 알아서 섭니다. 그동안 %s 배 안을 걸어 다녀도 됩니다." % k("Tab으로", "함교 단추로"), null) if N.d != "-" else say("job", "자유 항행 중입니다", k("J를 누르면 멈춥니다. 갈 곳은 L 지도에서 고릅니다.", "항행 단추로 멈춥니다. 갈 곳은 지도에서 고릅니다."), strip())
	var W := hud.warui; var J := int(W.war.get("J", -1))
	if J >= 0 and W.waiting() and J < W.places().size():          # on the way to a fight of the campaign
		var P: Array = W.places()[J]; if int(P[0]) == here and int(N.hb) == int(P[1]): return say("job", "%s 도착" % W.short(J), "정박을 풀고 잠시 기다리십시오. 곧 시작합니다." if tied else "잠시 기다리십시오. 곧 시작합니다.", hud.offb if tied else null)
		return _way(int(P[0]), ["n", int(P[1])], "전역: %s" % W.title(J))
	var R := Q.jobs.filter(func(m): return int(m[5]) == 1); var O := Q.jobs.filter(func(m): return int(m[5]) == 0)
	if R.size() and N.hb >= 0 and not tied: return say("job", "일을 마쳤습니다. 정박하십시오", "정박하면 보수가 들어옵니다. %s" % k("H를 누르십시오.", "정박을 누르십시오."), strip(), {call = "정박", do = func(): U.press()})
	if Q.visible:
		if Q.jobs.is_empty():
			if N.hb < 0: return say("job", "게시판은 항구에 있습니다", "가까운 정박지로 가야 새 일을 맡을 수 있습니다.")
			var b := best(Q.offers, here); return say("job", "일을 하나 맡으십시오", "처음에는 배송이나 촬영이 좋습니다. 싸울 일이 없습니다. 표시한 일의 맡기를 누르십시오." if b >= 0 else "게시판을 불러오는 중입니다.", _row(Q.offers[b], "맡기") if b >= 0 else null)
		var m: Array = (R + O)[0]; return say("job", "가는 길을 정하십시오", "맡은 임무 옆의 가는 길을 누르면 목적지가 잡힙니다.", _row(m, "가는 길"))
	if R.size() or O.size():
		var m: Array = R[0] if R.size() else O[0]
		for q in O: if int(q[1]) == here and not R.size(): m = q; break
		if not R.size():
			var s: Dictionary = Space.systems[int(m[1])]; var there: bool = int(m[1]) == here
			if there and int(m[0]) == MissionUI.COURIER and N.hb == int(m[2]): return say("job", "다 왔습니다. 정박하십시오", "%s 정박하면 짐을 내리고 보수를 받습니다." % k("H를 누르십시오.", "정박을 누르십시오."), strip(), {call = "정박", do = func(): U.press()})
			if there and int(m[0]) == MissionUI.SURVEY and m[6] > 0: return say("job", "촬영 중입니다", "20초 동안 이 궤도에 그대로 있으면 됩니다.")
			if there and int(m[0]) == MissionUI.SALVAGE and hud.nav.said.size() and String(hud.nav.said[2]).begins_with("H"): return say("job", "난파선에 다 왔습니다", "%s 건너가서 상자를 뒤지면 됩니다." % k("H를 누르면", "안으로를 누르면"), strip(), {call = "건너가기", do = func(): U.press()})
			if int(m[0]) == MissionUI.SIEGE: return say("job", "정거장을 지키십시오", "곧 적이 몰려옵니다. 자리를 뜨면 실패합니다.")
			return _way(int(m[1]), ["p" if int(m[0]) == MissionUI.SURVEY else "n", int(m[2])], MissionUI.what(m), m)
		var S: Array = Space.systems[here].sites; var h := S.find_custom(func(n): return n.kind == 0); return _way(here if h >= 0 else int(U.home[0]), ["n", h if h >= 0 else int(U.home[1])], "보수 받으러 항구로", m)
	var more := ""; if hud.yard.ours() and int(W.war.get("no", -1)) < 0 and int(W.war.get("can", -1)) < 0 and int(W.war.get("want", -1)) > 0: more = " 공훈 %d이면 전쟁에 나갈 수 있습니다. 지금 %d입니다." % [MissionUI.NEED[int(W.war.want) - 1], Q.merit]
	if int(W.war.get("no", -1)) >= 0 and int(W.war.get("end", 0)) == 0: return say("job", "전역이 기다립니다", k("F4로 전황 지도를 펴고 다음에 칠 곳을 고르십시오.", "전황 지도를 펴고 다음에 칠 곳을 고르십시오."), hud.warb if tied else null, {call = "전황 지도", do = func(): W.open()})
	if N.hb >= 0: return say("job", "일을 하나 맡으십시오", "%s 항구 사람들이 붙여 둔 일감이 있습니다.%s" % [k("0을 누르십시오.", "임무 게시판을 여십시오."), more], hud.questb if tied else null, {call = "게시판 열기", do = func(): hud.quests.open()})
	var S: Array = Space.systems[here].sites; var h := S.find_custom(func(n): return n.kind == 0); return _way(here if h >= 0 else int(U.home[0]), ["n", h if h >= 0 else int(U.home[1])], "가까운 항구로 가십시오")
func _way(sy: int, d: Array, h: String, m: Array = []) -> Dictionary:          ## a place to go to: first as the goal, then off
	var N := nav(); var U := hud.nav; var here := int(N.sy); var set_: bool = (N.d == d[0] and int(N.di) == int(d[1]) and here == sy) if sy == here else U.route.size() > 0 and int(U.route[0]) == sy
	if set_: return say("job", h, "목적지가 잡혔습니다. %s" % (k("J를 누르면 출항해서 그곳까지 갑니다.", "출발을 누르면 그곳까지 갑니다.") if sy == here else k("J를 누르면 다른 별까지 접어서 갑니다.", "접기를 누르면 다른 별까지 갑니다.")), strip() if hud.tui else null, {call = "출발", do = func(): U.drive()})
	return say("job", h, "아직 목적지가 없습니다. 아래 단추를 누르면 잡아 드립니다.", null, {call = "가는 길 잡기", do = func():
		if m.size(): hud.quests.way(m); return
		if sy == here: main.net.send("dest %s %d" % d); U.route = []; U.face(d)
		else: main.net.send("dest -"); U.route = [sy]})

func _fight(m: Dictionary) -> Dictionary:
	if known.has("fight"): return {}
	if kills < 0: kills = int(m.kills)          # the first one shot down ends the lesson
	var t: Dictionary = main.target(); var far: float = t.pos.length() if t.has("pos") else 0.
	if not m.get("radar", 0) and main.st.trk.all(func(q): return int(q.l) < 2): return say("fight", "레이더를 켜십시오", "켜야 적까지의 거리가 나옵니다. 대신 적도 이쪽 방향을 압니다. %s" % k("R을 누르십시오.", "레이더를 누르십시오."), key_("radar"))
	if t.is_empty() or int(m.get("tgt", -1)) < 0: return say("fight", "쏠 배를 고르십시오", k("T를 누르거나, 적이 있는 쪽을 보고 휠을 클릭하십시오.", "화면의 적을 누르십시오."), key_("target") if not hud.tui else null, {call = "가까운 적", do = func(): main.act("target")} if hud.tui else {})
	if int(t.get("l", 0)) < 3: return say("fight", "조준하는 중입니다", "뱃머리는 저절로 적을 따라갑니다. 오른쪽 위에 「사격 해법」이 뜰 때까지 다가가십시오. 속력은 %s." % k("Shift로 올리고 Ctrl로 내립니다", "조종간 옆 막대로 바꿉니다"), key_("gun"))
	if not m.get("free", 0) and hud.btn.free.visible: return say("fight", "포탑을 쏘십시오", "%s 포탑이 알아서 계속 쏩니다." % k("G를 한 번 누르면", "포탑 사격을 한 번 누르면"), key_("free"))
	if hud.btn.missile.visible and m.mis > 0 and m.mrl <= 0 and far > 0 and far < 6e4 and not main.st.get("ms", []).any(func(q): return q.size() > 10 and int(q[10]) == 1): return say("fight", "미사일도 쏘십시오", "조준한 배로 날아갑니다. %s" % k("M을 누르십시오.", "미사일을 누르십시오."), key_("missile"))
	var off: float = t.pos.dot(t.vel - m.vel) / maxf(1., far) if t.has("vel") else 0.; chase = chase + .1 if far > 3e4 and off > -30. and main.want > .8 else maxf(0., chase - .2)
	if chase > 6. or (far > 3e4 and chase > 2.): return say("fight", "적이 더 빠릅니다", "쫓지 않아도 됩니다. 이쪽으로 돌아서면 그때 쏘십시오. 싸우기 싫으면 %s 떠나십시오." % k("J로", "출발로"), strip() if hud.tui else null)
	if far > 1.5e4: return say("fight", "더 다가가십시오", "가까울수록 잘 맞습니다. %s" % k("Shift로 속력을 올리십시오.", "막대를 올리십시오."))
	return say("fight", "계속 쏘십시오", "적이 멈추거나 부서지면 끝입니다. 너무 빨리 스쳐 지나가면 %s 속도를 줄이십시오." % k("Z로", "제동으로"), key_("brake"))

func _paper() -> Dictionary:                         ## the campaign on paper
	var W := hud.warui; if known.has("warmap"): return {}
	if W.page == "side":
		if W.sides().is_empty(): return {}
		return say("warmap", "편을 고르십시오", "이 전역이 끝날 때까지 그 편에서 싸웁니다. 사람을 보고 골라도 됩니다. 다음 전역에서는 바꿀 수 있습니다.", null if W.side < 0 else W.body.find_child("Join", true, false))
	if W.page == "word": return say("warmap", "지도를 펴십시오", "다음에 칠 곳은 지도에서 고릅니다.", W.body.find_child("Next", true, false))
	if W.page != "map": return {}
	if int(W.war.get("J", -1)) >= 0: learn("warmap"); return {}
	return say("warmap", "적의 땅을 빼앗는 싸움입니다", "파란 곳이 우리 땅, 주황 곳이 적 땅입니다. 작전과 소규모 전투로 방어를 깎고, 60 아래로 내려가면 함대전으로 빼앗습니다. %s 할 일을 고르고 가기를 누르십시오. 처음에는 소규모 전투가 짧습니다." % k("오른쪽에서", "아래에서"), W.body.find_child("Go", true, false))
func _prey() -> Variant:                              ## the nearest squad of the enemy on the map of the battle
	for q in hud.fleet.sq.values(): if q.team == 1 and q.left > 0 and q.tag and q.tag.is_visible_in_tree(): return q.tag
	return null
func _fleet() -> Dictionary:
	if known.has("fleet"): return {}
	var B := hud.fleet; if B.bt().get("sq", null) == null and B.ours.is_empty() and B.shown: return {}
	if B.ours.any(func(o): return o.hand): learn("fleet"); return {}
	if not B.shown: return say("fleet", "우리 편이 같이 싸웁니다", "명령은 참모가 내리고 있으니 배만 몰아도 됩니다. 직접 명령하려면 %s 전황판을 펴십시오." % k("F3으로", "위쪽 띠를 눌러"), B.strip if B.strip.visible else null)
	if B.sel < 0: return say("fleet", "분대를 하나 고르십시오", "파란 말이 우리, 빨간 말이 적입니다. 고르지 않은 분대는 참모가 계속 맡습니다.", Rect2(B.cards.global_position + B._card(0).position, B._card(0).size) if B.ours.size() else null)
	if B.aim >= 0: return say("fleet", "어디로 보낼지 누르십시오", "공격과 돌아가기는 적 분대를, 지키기는 빈 자리를 누릅니다.", _prey())
	return say("fleet", "명령을 고르십시오", "공격은 곧장, 돌아가기는 옆으로 돌아서 칩니다. 정면을 붙잡아 두고 다른 분대가 옆을 치는 편이 잘 먹힙니다.", B.acts[0])

# ------------------------------------------------------------------ on the screen
func _process(dt: float) -> void:
	if not main or not hud: return
	if not main.started or main.st.is_empty(): card.visible = false; ring.visible = false; return
	if hud.quests.rank != rank: rank = hud.quests.rank; if hud.yard.ours(): main.net.send("war look")          # another rank may open a campaign
	tick += 1; if tick % 6 == 1 or now.is_empty(): now = _look() if on else {}
	var brief: bool = now.size() > 0 and known.has(now.id) and not (now.id == "job" and hud.quests.visible)
	card.visible = now.size() > 0 and (not brief or now.has("call")); ring.visible = card.visible; if not card.visible: return          # what one knows already is worth a card only for its button
	var s := hud.size; var wide := minf(330., s.x * .36) if not Gfx.touch else minf(340., s.x * .42)
	if now.h + now.t != said: said = now.h + now.t; if fold <= 0. or not brief: main.sfx.play("click", -14., 1.5); fold = 1.
	head.text = UiKit.words(now.h); text.text = UiKit.words(now.t); text.visible = not brief; head.add_theme_font_size_override("font_size", 15 if brief else 18); call_.visible = now.has("call"); call_.text = now.get("call", ""); skip.visible = not brief; hide_.visible = not brief; foot.visible = call_.visible or not brief
	for l in [head, text]: l.custom_minimum_size.x = wide - 38.
	card.reset_size(); card.position = _spot(s, card.size); at = _rect(now.get("p")); if at.size.x > 0 and at.grow(8).intersects(Rect2(card.position, card.size)) and at != call_.get_global_rect(): card.position = _beside(s, card.size)
	if brief: at = Rect2()
	ring.queue_redraw()
func _rect(p: Variant) -> Rect2:
	if typeof(p) == TYPE_OBJECT and not is_instance_valid(p): return Rect2()          # a list was written anew
	if p is Rect2: return p
	if p is Control and is_instance_valid(p) and p.is_visible_in_tree(): return p.get_global_rect()
	return Rect2()
func _spot(s: Vector2, z: Vector2) -> Vector2:       ## a corner where nothing else stands
	var e: Array = hud.tui.edge if hud.tui else [24., 24., 24., 24.]
	if hud.warui.shown and hud.warui.page == "side": return Vector2(s.x / 2 - z.x - 40., s.y * .42)          # the free part of the left half
	if hud.warui.shown and hud.warui.page == "map": return Vector2(s.x - z.x - e[2] - 40., s.y * .55) if not Gfx.touch else Vector2(e[0] + 120., 124.)          # under the orders, not on the stars
	if hud.warui.shown: return Vector2(e[0] + 24., s.y - z.y - e[3] - 40.)
	if hud.fleet.shown: return Vector2(s.x - z.x - e[2] - 20., s.y - z.y - e[3] - 24.) if not Gfx.touch else Vector2(e[0] + 24., s.y - z.y - e[3] - 116.)
	if hud.yard.visible: return Vector2(s.x - z.x - e[2] - 24., s.y - z.y - e[3] - 60.)
	if hud.nav.mode: return Vector2(s.x / 2 - z.x / 2, s.y - z.y - e[3])
	if hud.quests.visible: return Vector2(s.x - z.x - e[2], s.y - z.y - e[3])
	if hud.tui:                                       # between the radar and the keys on the left; the middle belongs to the reports
		var top := s.y; for b in hud.tui.B: if b.p.x < 330. and b.p.y > s.y * .4: top = minf(top, b.p.y - b.r)
		if top - z.y - 14. > s.y * .29 and top < s.y: return Vector2(e[0] + 8., top - z.y - 14.)
	if hud.tui: return Vector2(clampf(hud.cx - z.x / 2, hud.tui.bar_.end.x + 60., s.x), hud.tui.low - z.y - 58.)          # over the line with heat and charge
	return Vector2(s.x - z.x - e[2], s.y - z.y - e[3])
func _beside(s: Vector2, z: Vector2) -> Vector2:     ## not over the very thing one is to press
	for p in [Vector2(24, s.y - z.y - 24), Vector2(s.x - z.x - 24, s.y - z.y - 24), Vector2(s.x - z.x - 24, 90), Vector2(24, 90)]: if not at.grow(8).intersects(Rect2(p, z)): return p
	return card.position
func _ring() -> void:
	if at.size.x <= 0: return
	var u := .5 + .5 * sin(Net.now() * 4.); var r := at.grow(5. + 4. * u); var c := Color(1, .80, .36, .95 - .35 * u); var a := minf(16., minf(r.size.x, r.size.y) * .35)
	for q in [[r.position, 1, 1], [Vector2(r.end.x, r.position.y), -1, 1], [r.end, -1, -1], [Vector2(r.position.x, r.end.y), 1, -1]]: ring.draw_polyline(PackedVector2Array([q[0] + Vector2(a * q[1], 0), q[0], q[0] + Vector2(0, a * q[2])]), c, 3., true)
	ring.draw_rect(at.grow(3), Color(1, .80, .36, .10 + .08 * u))
func holds(p: Vector2) -> bool: return card.visible and card.get_global_rect().has_point(p)          ## a finger there is not for the ship
