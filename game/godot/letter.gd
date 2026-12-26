class_name LetterUI extends PanelContainer
## Five people whose jobs hang together (sim/mission.cpp: TALE). What they ask, and the letter that comes when it is done.
## who -> title, who asks, five times [what they ask, what comes back]; at the fork and after it a pair for either way
const TALE := {
	1: {name = "마르타의 김치", who = "하숙집 주인 마르타", gain = "배송 보수 +20%", L = [
		["김치 두 상자요. 막내한테 가는 거예요. 이름은 토마스고, 키가 커요.", "막내 토마스: 엄마가 보냈다고요? 선실까지 냄새가 왔어요. 잘 받았다고 전해 주세요. 돈 얘기는 빼고요."],
		["답장이 없네요. 한 상자 더 보낼게요. 이번엔 꼭 본인한테 주세요.", "항구 사무실: 그 사람 지난주에 그만뒀어요. 「봄날」 타고 갔다던데. 상자는 맡아 둘게요. 냄새나니까 빨리 찾아가라 하세요."],
		["뉴스에 「봄날」이 나왔어요. 구조 신호래요. 부탁합니다.", "「봄날」 선장: 토마스요? 두 정거장 전에 내렸습니다. 뱃삯도 안 내고. 그런데 난방은 걔가 고쳐 놨어요. 십 년 만에 따뜻합니다."],
		[["해적 배에서 기관사 노릇을 한대요. 가서 데려와 주세요. 화내지는 마시고요.", "토마스는 순순히 따라왔다. 오는 내내 엔진 소리가 이상하다고 했다. 정말로 이상했다."],
		["해적 배에 있대요. 편지만 전해 주세요. 오고 싶으면 오겠죠.", "토마스는 편지를 두 번 읽고 주머니에 넣었다. 답장은 없다고 했다. 상자는 가져갔다."]],
		[["토마스가 방에서 안 나와요. 그래도 밥은 먹어요. 이번 상자는 둘째한테 부탁해요.", "둘째 안나: 걔 왔어요? 살아서? 엄마는 왜 그런 걸 김치 상자에 적어 보내요."],
		["토마스가 왔어요. 자기 발로요. 보일러를 뜯어 놨네요. 이번 상자는 둘째한테 부탁해요.", "둘째 안나: 보일러 고치는 데 얼마나 걸린대요? 저도 갈까 봐요. 엄마한테는 말하지 마세요."]]]},
	2: {name = "별거 아닌 짐", who = "오 선장", gain = "시장에서 팔 때 값 +4%", L = [
		["열어 보지 마. 진짜 별거 아니야.", "창고지기: 또 오 선장 짐이오? 거기 두고 가시오. 난 못 봤소."],
		["이번 건 좀 꿈틀거릴 수도 있어. 정상이야.", "창고지기: 이번 건 울던데. 난 못 들었소."],
		["옛날에 몰던 배야. 금고는 놔두고 장부만 꺼내 와.", "장부에는 이름 서른 개와 항구 이름이 적혀 있다. 전부 이민국 수배 명단에 있는 이름이다. 옆에 받은 돈도 적혀 있는데, 절반은 0이다."],
		[["봤어? 그래, 사람들이야. 이제 여섯 남았어. 조용히 좀 부탁해.", "여섯 명은 짐칸에서 사흘을 지냈다. 내릴 때 바닥을 쓸고 갔다."],
		["이민국 우편과: 장부가 거기 있다고 들었습니다. 넘겨 주시면 사례하겠습니다.", "이민국 우편과: 확인했습니다. 서른 명 중 스물넷은 이미 이사했네요. 여섯 명은 저희가 알아서 하겠습니다."]],
		[["나 지금 쫓기고 있어. 그 여섯이랑 같이. 농담 아니야.", "모두 무사하다. 꿈틀거리던 짐은 고양이였다. 오 선장은 그것도 말 안 한 게 미안하다고 했다."],
		["이민국 우편과: 오 선장이 저기 숨었답니다. 확인만 부탁드립니다.", "오 선장은 없었다. 식은 커피와 고양이 밥그릇만 있었다. 며칠 뒤 상자가 하나 왔다. 비어 있었고, 뚜껑 안쪽에 「별거 아니야」라고 적혀 있었다."]]]},
	3: {name = "내가 타던 배", who = "전 기관사 박", gain = "임무로 받는 예비 부품 +50%", L = [
		["내가 타던 배야. 기관실 세 번째 사물함에 사진이 한 장 있어. 부품은 다 가져가.", "사진에는 다섯 명이 있다. 박은 셋의 이름을 말해 주고 사진을 뒤집었다."],
		["그날 우리가 지나던 데야. 아직 폭풍이 있는지 좀 봐 줘.", "폭풍은 그대로 있다. 박: 그래, 그거야. 보고서에는 맑았다고 적혀 있었지."],
		["같은 날 앞서가던 배야. 항해 기록만 뽑아 와.", "기록 마지막 줄은 회사에서 온 답신이다. 「예정대로 진행 바람. 지연 시 급여 공제.」"],
		[["신문사로 보내 줘. 이름은 다 적어도 돼. 내 것도.", "기자: 이거 진짜예요? 박 기관사님도 그때 서명하셨네요. 그대로 싣습니다."],
		["회사가 합의하재. 다섯 집이 돈을 받아. 서류 좀 갖다줘.", "회사 법무팀: 확인했습니다. 기록 원본은 저희가 보관하겠습니다. 못 본 걸로 하시죠."]],
		[["회사가 사람을 보냈어. 해적이라는데, 월급 받는 해적이야.", "기사는 4면에 실렸다. 박은 그걸 오려서 사물함에 넣었다. 문은 잠그지 않았다."],
		["사진을 다섯 장 뽑았어. 한 집씩 돌려 줘. 마지막 주소는 거기 적어 놨어.", "네 집은 말없이 받았다. 다섯 번째 주소는 박의 집이었다. 불이 켜져 있었다."]]]},
	4: {name = "논문", who = "대학원생 이도현", gain = "탐사 보수 +30%", L = [
		["논문 마감이 다음 주예요. 사진 한 장이면 돼요. 아무거나요.", "이도현: 어, 이 점 뭐예요? 렌즈에 뭐 묻었어요?"],
		["렌즈를 닦고 한 번만 더요. 다른 별로요. 같은 점이 또 있으면 저 졸업 못 해요.", "같은 자리에 같은 점이 있다. 이도현은 사흘째 답장이 없다."],
		["교수님이 파일은 안 믿으신대요. 필름으로 갖다주세요. 네, 필름이요.", "지도교수: 위성이군. 누가 띄운 건지는 목록에 없고. 학생은 잠 좀 자라고 하게."],
		[["더 가까이서 찍어 주세요. 이름 붙이게 해 준대요!", "사진에 나사 머리가 보인다. 이도현이 세어 보니 마흔여덟 개다. 논문이 아홉 쪽 늘었다."],
		["교수님 말로는 옛날 탐사선이래요. 떨어져 나온 조각이 저기 있을 거예요.", "조각에는 제조 번호가 있다. 만든 회사는 구십 년 전에 문을 닫았다."]],
		[["마지막 사진이에요. 저도 타고 싶은데 멀미가 심해요.", "논문이 통과됐다. 위성 이름은 「마감」으로 정해졌다. 심사 위원 둘이 반대했다."],
		["본체가 저 별을 돌고 있을 거예요. 안쪽이 보이게 찍어 주세요.", "안쪽 벽에 손으로 쓴 글씨가 있다. 「졸업 축하한다, 미정아」. 구십 년 전 글씨다. 이도현은 그 사진을 논문 첫 장에 넣었다."]]]},
	5: {name = "외상 장부", who = "식당 주인 레오", gain = "격침 현상금 +25%", L = [
		["외상이 8년치야. 돈이 없으면 배라도 받아 와.", "레오: 돈은 없었대? 그럴 줄 알았어. 장부에 이름이 열둘 더 있거든."],
		["두 번째 줄. 이놈은 냅킨에 사인을 했어. 여기 있잖아, 냅킨.", "레오는 냅킨을 한참 보다가 웃었다. 거기 적힌 건 자기 이름이었다."],
		["세 번째 줄은 할머니야. 돈 받으러 가는 거 아니야. 국물이 식기 전에 갖다 드려.", "할머니: 레오가 아직도 그걸 적고 있어? 그 가게 보증금은 내가 내 줬는데."],
		[["마지막 줄. 제일 큰 놈이야. 8년 전에 우리 가게에 불을 냈어.", "배는 가라앉았다. 레오는 장부 마지막 줄을 그었다. 볼펜이 안 나와서 두 번 그었다."],
		["불낸 놈한테서 편지가 왔어. 나는 못 가겠고, 가서 무슨 말 하는지 들어만 봐 줘.", "그 사람은 가스 밸브 얘기를 했다. 여덟 해 동안 매일 생각했다고 했다. 요리사였다고도 했다."]],
		[["가게 다시 연다. 간판 좀 실어다 줘.", "간판에는 「외상 사절」이라고 적혀 있다. 첫 손님은 당신이었고, 외상이었다."],
		["그놈이 주방을 보겠대. 해 보라고 했어. 냄비 좀 실어다 줘.", "레오와 그 사람은 하루에 두 마디쯤 한다. 국물은 전보다 낫다고들 한다."]]]}}
static func of(m: Array) -> int: return int(m[9]) if m.size() > 9 else 0
static func leaf(w: int, s: int, a: int) -> Array: var q: Array = TALE[w].L[s]; return q[a] if q[0] is Array else q
static func ask(m: Array) -> String: var t: String = leaf(of(m), int(m[10]), int(m[11]))[0]; return t if t.begins_with("이민국") else "%s: %s" % [TALE[of(m)].who, t]
static func head(m: Array) -> String: return "%s  %d / 5%s" % [TALE[of(m)].name, int(m[10]) + 1, "   둘 중 하나만" if int(m[10]) == 3 else ""]
var main: Node3D; var hud: Hud; var from := Label.new(); var text := Label.new(); var gain := Label.new(); var ok := Button.new(); var L: Array = []
func setup(m: Node3D, h: Hud, plate: StyleBox) -> void:
	main = m; hud = h; visible = false; add_theme_stylebox_override("panel", plate); mouse_filter = MOUSE_FILTER_STOP; var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 12); add_child(v)
	from.add_theme_color_override("font_color", HudBase.OR); from.add_theme_font_override("font", HudBase.letters(600)); v.add_child(from)
	text.add_theme_font_size_override("font_size", 19); text.add_theme_constant_override("line_spacing", 7); text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; v.add_child(text)
	gain.add_theme_color_override("font_color", HudBase.GR); gain.add_theme_font_size_override("font_size", 15); v.add_child(gain)
	ok.focus_mode = FOCUS_NONE; ok.size_flags_horizontal = SIZE_SHRINK_END; ok.custom_minimum_size = Vector2(120, 40); ok.pressed.connect(close); v.add_child(ok); main.net.tale.connect(func(q): L.append([int(q.w), int(q.s), int(q.a)]); show_())
func show_() -> void:
	if visible or L.is_empty(): return
	var q: Array = L.pop_front(); var T: Dictionary = TALE[q[0]]; from.text = "%s  %d / 5" % [T.name, q[1] + 1]; text.text = UiKit.words(leaf(q[0], q[1], q[2])[1]); var last: bool = q[1] == 4
	gain.visible = last; gain.text = "끝.  이제부터 %s" % T.gain; ok.text = "닫기" if Gfx.touch else "닫기   Enter"; visible = true; main.sfx.play("lock", -4, .8); hud.lift(); move_to_front(); main.mouse()
func say(o: Dictionary, k: int) -> void:              ## one of the six has something to tell: what they ask, and how it went
	var T: Array = o.get("tale", []); if k < 0 or k >= T.size(): return
	from.text = "%s  %s" % [o.post, o.name]; text.text = UiKit.words(str(T[k].ask) + "\n\n" + str(T[k].done)); gain.visible = false; ok.text = "닫기" if Gfx.touch else "닫기   Enter"; visible = true; main.sfx.play("lock", -4, .8); hud.lift(); move_to_front(); main.mouse()
func close() -> void:
	if not visible: return
	visible = false; hud.lift(); main.mouse(); main.sfx.play("click", -6); show_()
func input(k: int) -> bool:
	if not visible or not k in [KEY_ENTER, KEY_KP_ENTER, KEY_ESCAPE]: return false
	close(); return true
func _process(_dt: float) -> void:
	if not visible: return
	if main.st.get("nav", {}).is_empty(): L.clear(); close(); return
	text.custom_minimum_size.x = minf(520., hud.size.x - 110.); reset_size(); position = (hud.size - size) / 2.
