class_name MissionUI extends PanelContainer
## The board of a harbour and the work we have taken on. The server makes the missions (sim/mission.cpp) and says when one is done; here they are put into words.
const NAME := ["배송", "탐사", "인양", "구조", "토벌", "방어", "현상금"]; const RANK := ["신참 함장", "정식 함장", "숙련 함장", "노련한 함장", "이름난 함장", "제독", "전설의 함장"]; const NEED := [60, 200, 450, 900, 1600, 3000]
const ART := ["cargo_parcel", "ship_survey", "ship_tug", "ship_freighter", "ship_destroyer", "ship_frigate", "ship_interceptor"]          # what stands beside each kind of work
enum {COURIER, SURVEY, SALVAGE, RESCUE, HUNT, SIEGE, BOUNTY}
## who asks, and what they say: the same ones for the same job, always
const SAYS := [
	["한서윤 의사: 약입니다. 거긴 의사가 저밖에 없었어요.", "하숙집 주인 마르타: 김치 두 상자. 샐 수도 있어요.", "오 선장: 열어 보지 마. 진짜 별거 아니야.", "이민국 우편과: 지난번 배는 안 왔습니다. 이번엔 부탁합니다.", "국립극장 소품실: 유리 샹들리에입니다. 살살 대 주세요.", "정비공 유진: 딸 생일 선물이에요. 뭔지는 비밀.", "타이탄 중공업 자재부: 나사 4만 개. 재미없는 짐이죠.", "식당 주인 레오: 간장이 떨어졌대. 비상이야."],
	["대학원생 이도현: 논문 마감이 다음 주예요.", "사진작가 노아: 지난번엔 렌즈 뚜껑을 안 열었더라고.", "천문대 야간조: 구름이 있는지만 봐 주세요. 내기했어요.", "부동산 업자 진: 거기 땅을 팔았는데, 땅이 있는지 모르겠어요.", "기상청 외계과: 예산이 없어서 직접은 못 갑니다.", "여행사 「먼 곳」: 전단지에 쓸 거예요. 예쁘게요."],
	["전 기관사 박: 내가 타던 배야. 쓸 만한 게 남았을걸.", "보험사 조사원: 처리 끝난 배입니다. 가져가세요.", "고물상 하비브: 먼저 간 놈이 반은 털었대. 서둘러.", "유족 대표: 부품은 가지세요. 저희는 끝났다는 말만 필요해요.", "타이탄 중공업 회수팀: 문이 잘 안 열릴 겁니다. 원래 그랬어요."],
	["관제사 최: 아직 버티고 있어요. 빨리요.", "상선조합: 통신이 끊겼습니다. 십 분 전까지는 살아 있었어요.", "화물선 「봄날」: 세 식구가 타고 있어요!", "선주 엘레나: 호위비 아끼다가 이렇게 됐네요."],
	["상선조합: 지난달에만 세 척 털렸습니다.", "트럭 기사 연합: 거길 돌아가면 이틀이 더 걸려.", "보험사 조사원: 저희는 이제 그 길은 안 받습니다.", "광부 노조: 한 놈도 남기지 마."],
	["정거장장: 오늘 온답니다. 포탑은 하나뿐이고요.", "보안과 야간 당직: 순찰대는 사흘 걸린대요.", "주민 대표: 애들은 대피시켰어요. 이제 배만 있으면 됩니다."],
	["전 동업자: 내 배를 몰고 다녀.", "식당 주인 레오: 외상이 8년치야.", "상선조합: 산 채로는 필요 없습니다.", "익명: 이름 듣고 웃지 마. 사람 많이 죽였어.", "빚쟁이 조합: 저희한테 빌린 돈으로 포탑을 샀더라고요."]]
static func says(m: Array) -> String:
	if LetterUI.of(m): return LetterUI.ask(m)
	if prize(m): return "늙은 도선사: 산 채로 데려오면 배는 자네가 가져. 난 그 배 종만 있으면 돼."
	var L: Array = SAYS[int(m[0])]; return L[absi(hash([int(m[0]), int(m[1]), int(m[2])])) % L.size()]
var main: Node3D; var hud: HudBase; var offers: Array = []; var jobs: Array = []; var merit := 0; var rank := 0; var body := VBoxContainer.new(); var top := Label.new(); var sub := Label.new(); var scroll := ScrollContainer.new()

func setup(m: Node3D, h: HudBase, plate: StyleBox) -> void:
	main = m; hud = h; visible = false; add_theme_stylebox_override("panel", plate); mouse_filter = MOUSE_FILTER_STOP; var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 6); add_child(v)
	var hb := HBoxContainer.new(); v.add_child(hb); top.text = "임무"; top.add_theme_font_override("font", HudBase.letters(700)); top.add_theme_font_size_override("font_size", 26); top.size_flags_horizontal = SIZE_EXPAND_FILL; hb.add_child(top)
	var x := _button("닫기" if Gfx.touch else "닫기  0"); x.pressed.connect(close); hb.add_child(x); sub.add_theme_color_override("font_color", HudBase.CY); sub.add_theme_font_size_override("font_size", 14); v.add_child(sub)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; scroll.size_flags_vertical = SIZE_EXPAND_FILL; v.add_child(scroll); body.size_flags_horizontal = SIZE_EXPAND_FILL; body.add_theme_constant_override("separation", 6); scroll.add_child(body)
	main.net.board.connect(func(b): offers = b.L; _fill()); main.net.jobs.connect(func(b): jobs = b.L; merit = int(b.merit); rank = int(b.rank); _fill())
func open() -> void:
	if main.st.get("nav", {}).is_empty(): return
	main.net.send("board"); visible = true; main.sfx.play("click"); _fill(); _place(); hud.lift(); main.mouse()
func close() -> void: if visible: visible = false; hud.lift(); main.mouse()
func _place() -> void:
	var s: Vector2 = hud.size; var z := Vector2(minf(620, s.x - 32), minf(660, s.y - 40)); custom_minimum_size = z; size = z; position = (s - z) / 2
func _process(_dt: float) -> void:
	if visible: _place(); if main.st.get("nav", {}).is_empty(): close()

func _button(t: String) -> Button: var b := Button.new(); b.text = t; b.focus_mode = FOCUS_NONE; return b
func _label(t: String, sz: int, c: Color, bold := false) -> Label:
	var l := Label.new(); l.text = UiKit.words(t); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.size_flags_horizontal = SIZE_EXPAND_FILL; l.add_theme_font_size_override("font_size", sz); l.add_theme_color_override("font_color", c); l.mouse_filter = MOUSE_FILTER_PASS
	if bold: l.add_theme_font_override("font", HudBase.letters(600))
	return l
static func prize(m: Array) -> bool: return m.size() > 11 and int(m[9]) == 0 and int(m[11]) == 1      ## a ship somebody wants whole
static func place(m: Array) -> String: var s: Dictionary = Space.systems[int(m[1])]; var n: String = s.bodies[int(m[2])].name if int(m[0]) == SURVEY else s.sites[int(m[2])].name; return n if n.begins_with(s.name) or int(m[1]) == 0 else s.name + " " + n
static func what(m: Array) -> String:                ## one line: what is asked
	var p := place(m)
	match int(m[0]):
		COURIER: return "%s까지 배송" % p
		SURVEY: return "%s 촬영" % p
		SALVAGE: return "%s 수색" % p
		RESCUE: return "%s 응답" % p
		HUNT: return "%s 토벌" % p
		BOUNTY: return ("나포 「%s」 · %s" if prize(m) else "현상수배 「%s」 · %s") % [m[8], p]
	return "%s 방어" % p
static func how(m: Array) -> String:
	match int(m[0]):
		COURIER: return "그 항구에 정박"
		SURVEY: return "가까운 궤도에서 20초"
		SALVAGE: return "40 km 안에서 난파선으로 건너가 부품 찾기"
		RESCUE, HUNT: return "적 전멸"
		BOUNTY: return "%s. 부수지 말고 항복을 받을 것. 정전탄, 엔진 파괴, 도주 차단이 잘 듣는다" % Fleet.NAME[int(m[7])] if prize(m) else "%s · 부하들과 같이 다님" % Fleet.NAME[int(m[7])]
	return "맡으면 바로 습격. 자리를 뜨면 실패"
func wanted(sy: int, k: String, i: int) -> bool: return jobs.any(func(m): return int(m[1]) == sy and int(m[2]) == i and not int(m[5]) and (k == "p") == (int(m[0]) == SURVEY) and k != "t")
func running() -> float:                             ## how long we have been looking at a world, s; -1: not at all
	for m in jobs: if int(m[0]) == SURVEY and m[6] > 0 and not int(m[5]): return m[6]
	return -1.

func _fill() -> void:
	if not visible: return
	for c in body.get_children(): c.queue_free()
	var next := " · 다음 계급까지 %d" % (NEED[rank] - merit) if rank < NEED.size() else ""; sub.text = "%s   공훈 %d%s%s" % [RANK[clampi(rank, 0, 6)], merit, next, "   잔액 %s cr" % NavUI.comma(hud.yard.data.cr) if hud.yard.ours() else ""]
	body.add_child(_label("맡은 임무  %d / 3" % jobs.size(), 15, HudBase.TX, true)); for m in jobs: _row(m, true)
	if jobs.is_empty(): body.add_child(_label("없음", 14, HudBase.DIM.lightened(.25)))
	var gap := Control.new(); gap.custom_minimum_size.y = 8; body.add_child(gap); var hb: int = main.st.get("nav", {}).get("hb", -1); body.add_child(_label("게시판" + ("  " + String(main.hud.nav.sys().sites[hb].name) if hb >= 0 else ""), 15, HudBase.TX, true))
	if hb < 0: body.add_child(_label("새 임무는 항구에서", 14, HudBase.DIM.lightened(.25)))
	else: for m in offers: _row(m, false)
## What a ship can take on: the last danger at which it wins more pirate fights than it loses, flown by the first officer without upgrades (30 hulls, 40 fights each). Who waits there does not depend on the ship.
const FIT := [3, 5, 4, 3, 5, 2, 2, 1, 2, 0, 1, 1, 4, 1, 4, 0, 5, 3, 3, 3, 3, 1, 3, 0, 3, 5, 3, 0, 3, 4]
static func over(main: Node, danger: int) -> int:
	var k: int = main.net.kind(main.net.cls.get(main.net.me, 0)); return danger - (FIT[k] if k >= 0 and k < FIT.size() else 5)
static func risk(main: Node, danger: int) -> String:
	var o := over(main, danger); return "위험도 %d / 5%s" % [danger, "" if o <= 0 else "   이 배로 싸우기에는 버겁다" if o == 1 else "   이 배로는 싸움을 피해야 한다"]
static func risk_colour(main: Node, danger: int, calm: Color) -> Color:
	var o := over(main, danger); return calm if o <= 0 else HudBase.OR if o == 1 else HudBase.RD
func _row(m: Array, mine: bool) -> void:
	var done := mine and int(m[5]) == 1; var pc := PanelContainer.new(); pc.add_theme_stylebox_override("panel", UiKit.row("_mine" if done else "_on" if mine else "")); pc.mouse_filter = MOUSE_FILTER_PASS; body.add_child(pc)
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 10); pc.add_child(h); if main.hud.size.x > 760: h.add_child(UiKit.picture(UiKit.pic("ship_reaver" if prize(m) else ART[int(m[0])]), Vector2(104, 62)))
	var v := VBoxContainer.new(); v.size_flags_horizontal = SIZE_EXPAND_FILL; v.add_theme_constant_override("separation", 1); h.add_child(v); var s: Dictionary = Space.systems[int(m[1])]; var d: float = main.hud.nav.sys().at.distance_to(s.at)
	if LetterUI.of(m): v.add_child(_label(LetterUI.head(m), 13, HudBase.OR, true))
	v.add_child(_label(what(m), 16, HudBase.TX, true)); v.add_child(_label("완료. 아무 항구에서나 보수 수령" if done else says(m), 13, HudBase.GR if done else HudBase.DIM.lightened(.35))); if not done: v.add_child(_label(how(m), 13, HudBase.TX))
	v.add_child(_label("%s%s   공훈 %d   예비 부품 %d" % ["%s cr   " % NavUI.comma(m[3] * 14) if hud.yard.ours() else "", "이 항성계" if d < .001 else "%s, %s" % [s.name, NavUI.ly(d)], m[3], m[4]], 13, HudBase.CY)); v.add_child(_label(risk(main, s.danger), 13, risk_colour(main, s.danger, HudBase.DIM.lightened(.35)))); var id := "%d %d %d" % [m[0], m[1], m[2]]; if LetterUI.of(m) or prize(m): id += " %d %d" % [m[9], m[11]]
	if mine:
		if int(m[0]) != SIEGE or done: var g := _button("가는 길"); g.pressed.connect(func(): way(m)); h.add_child(g)
		if not done: var q := _button("포기"); q.pressed.connect(func(): main.net.send("drop " + id); main.sfx.play("click")); h.add_child(q)
	else: var t := _button("맡기"); t.disabled = jobs.size() >= 3; t.pressed.connect(func(): main.net.send("take " + id); main.sfx.play("lock", -6)); h.add_child(t)
	for b in h.get_children(): if b is Button: b.size_flags_vertical = SIZE_SHRINK_CENTER; b.mouse_filter = MOUSE_FILTER_PASS
func way(m: Array) -> void:                          ## where to go for it: set as the goal of the drive
	var nav: NavUI = main.hud.nav; var sy := int(m[1]); var d := ["p" if int(m[0]) == SURVEY else "n", int(m[2])]; var press := "항행을 누르면" if Gfx.touch else "J를 누르면"
	if int(m[5]):                                    # to be paid: a harbour here, else the last one
		var N: Array = nav.sys().sites; var i := N.find_custom(func(n): return n.kind == 0); sy = nav.sys().id if i >= 0 else nav.home[0]; d = ["n", i if i >= 0 else nav.home[1]]
	if sy == nav.sys().id: main.net.send("dest %s %d" % d); nav.route = []; nav.face(d); main.say("목적지 %s · %s 출발" % [nav.name_of(d), press], HudBase.CY)
	else: main.net.send("dest -"); nav.route = [sy]; main.say("목적지 %s · %s 도약" % [Space.systems[sy].name, press], HudBase.CY)
	close()
