class_name HudBase extends Control
## Colours and drawing helpers of the instruments.
const CY := Color(.56, .83, .91); const OR := Color(1, .6, .29); const RD := Color(1, .35, .28); const DIM := Color(.42, .55, .63); const TX := Color(.83, .89, .92); const BG := Color(.02, .032, .045, .78); const LN := Color(.18, .26, .31); const GR := Color(.5, 1, .6)
## The same sentence for someone without a keyboard.
const HAND := [["E로 떼어 내세요", "원자로 분리를 누르세요"], ["E로 떼어 내기", "원자로 분리를 누르세요"], ["2번으로 끄세요", "관성 저장을 끄세요"], ["2 관성 저장", "관성 저장"], ["3 나노 재건", "나노 재건"], ["4 허상", "허상"], ["1 왜곡장", "왜곡장"], ["5 예측핵", "예측핵"], ["7 전파", "전파"], ["X 최대 추력", "최대 추력"], ["Q로 지정", "위협을 지정"], ["Q 지정", "위협 지정"], ["M 요격은", "요격은"], ["T로 표적을", "적을 눌러 표적으로"], ["레이더(R)", "레이더"], ["표적(T)", "표적"], ["L: 이 항성계의 지도", "지도를 눌러 갈 곳을 고르세요"], ["H: ", ""], ["W A S D로 방향을 바꾸고 J로 멈춥니다", "왼쪽 조종간으로 방향을 바꿉니다"], ["L 항성계 지도   K 별 지도", "지도를 눌러 갈 곳을 고르세요"], ["Y 함께 가기", "함께 가기"], ["아무 조작 키나 누르면", "화면을 누르면"], ["아무 키나 눌러", "화면을 눌러"], [": P로 맡기기", ""], ["휠 확대", "두 손가락 확대"]]
static func tt(s: String) -> String:
	if Gfx.touch: for h in HAND: if h[0] in s: s = s.replace(h[0], h[1])
	return s
var main: Node3D; var font := SystemFont.new()
func txt(p: Vector2, t: String, c := TX, sz := 14) -> void: t = tt(t); draw_string_outline(font, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, 4, Color(0, 0, 0, .6)); draw_string(font, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, c)
func mid(p: Vector2, t: String, c := TX, sz := 14) -> void: t = tt(t); txt(p - Vector2(font.get_string_size(t, 0, -1, sz).x / 2, 0), t, c, sz)
func fit_txt(p: Vector2, t: String, w: float, c := TX, sz := 14) -> void:          ## smaller, down to 10, rather than over the edge
	t = tt(t); while sz > 10 and font.get_string_size(t, 0, -1, sz).x > w: sz -= 1
	draw_string_outline(font, p, t, HORIZONTAL_ALIGNMENT_LEFT, w, sz, 4, Color(0, 0, 0, .6)); draw_string(font, p, t, HORIZONTAL_ALIGNMENT_LEFT, w, sz, c)
func panel(r: Rect2) -> void: draw_rect(r, BG); draw_rect(r, LN, false, 1)
