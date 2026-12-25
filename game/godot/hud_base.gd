class_name HudBase extends Control
## Colours and drawing helpers of the instruments.
const CY := Color(.56, .83, .91); const OR := Color(1, .6, .29); const RD := Color(1, .35, .28); const DIM := Color(.42, .55, .63); const TX := Color(.90, .94, .96); const BG := Color(.012, .02, .03, .55); const LN := Color(.30, .42, .50, .55); const GR := Color(.5, 1, .6)
## The same sentence for someone without a keyboard.
const HAND := [["E로 떼어 내세요", "원자로 분리를 누르세요"], ["E로 떼어 내기", "원자로 분리를 누르세요"], ["2번으로 끄세요", "관성 저장을 끄세요"], ["2 관성 저장", "관성 저장"], ["3 나노 재건", "나노 재건"], ["4 허상", "허상"], ["1 왜곡장", "왜곡장"], ["5 예측핵", "예측핵"], ["7 전파", "전파"], ["X 최대 추력", "최대 추력"], ["Q로 지정", "위협을 지정"], ["Q 지정", "위협 지정"], ["M 요격은", "요격은"], ["T로 표적을", "적을 눌러 표적으로"], ["레이더(R)", "레이더"], ["표적(T)", "표적"], ["L: 이 항성계의 지도", "지도에서 목적지 선택"], ["H: ", ""], ["WASD 조타   J 정지", "왼쪽 조종간: 조타"], [" (E 투기)", ""], [" · Tab 직접 수리", ""], ["L 항성계 지도   K 별 지도", "지도에서 목적지 선택"], ["Y 함께 가기", "함께 가기"], ["아무 조작 키나 누르면", "화면을 누르면"], ["아무 키나 눌러", "화면을 눌러"], [": P로 맡기기", ""], ["휠 확대", "두 손가락 확대"]]
static func tt(s: String) -> String:
	if Gfx.touch: for h in HAND: if h[0] in s: s = s.replace(h[0], h[1])
	return s
static var type_ := {}
static func letters(w: int) -> Font:                 ## Noto Sans, light to heavy; the same on every device
	if type_.has(w): return type_[w]
	var f: Font
	if ResourceLoader.exists("res://fonts/NotoSansKR.ttf"): var v := FontVariation.new(); v.base_font = load("res://fonts/NotoSansKR.ttf"); v.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): w}; v.spacing_top = -1; v.spacing_bottom = -1; f = v
	else: var y := SystemFont.new(); y.font_names = PackedStringArray(["Malgun Gothic", "Noto Sans CJK KR", "sans-serif"]); y.font_weight = w; f = y
	type_[w] = f; return f
static func digits() -> Font:                        ## for numbers: narrow and even, where the system has such a face
	if type_.has("n"): return type_.n
	var y := SystemFont.new(); y.font_names = PackedStringArray(["Bahnschrift", "DIN Alternate", "Roboto Condensed"]); y.font_stretch = 87; y.font_weight = 500; y.allow_system_fallback = true; var f: Font = y
	if not (OS.has_feature("windows") or OS.has_feature("macos")): f = letters(500)          # Linux would offer any face it has
	else: y.fallbacks = [letters(500)]
	type_.n = f; return f
var main: Node3D; var font: Font; var head: Font = letters(700); var num: Font = digits()
func put(f: Font, p: Vector2, t: String, c := TX, sz := 14, al := 0) -> float:          ## al 0: from p on, 1: centred, 2: up to p; tells the width
	t = tt(t); var w := f.get_string_size(t, 0, -1, sz).x; p.x -= w * al * .5; draw_string_outline(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, 4, Color(0, 0, 0, .55 * c.a)); draw_string(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, c); return w
func gauge(p: Vector2, w: float, k: float, c: Color, h := 2.) -> void: draw_rect(Rect2(p, Vector2(w, h)), Color(1, 1, 1, .13)); draw_rect(Rect2(p, Vector2(w * clampf(k, 0, 1), h)), c)
func txt(p: Vector2, t: String, c := TX, sz := 14) -> void: t = tt(t); draw_string_outline(font, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, 4, Color(0, 0, 0, .6)); draw_string(font, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, c)
func mid(p: Vector2, t: String, c := TX, sz := 14) -> void: t = tt(t); txt(p - Vector2(font.get_string_size(t, 0, -1, sz).x / 2, 0), t, c, sz)
func fit_txt(p: Vector2, t: String, w: float, c := TX, sz := 14) -> void:          ## smaller, down to 10, rather than over the edge
	t = tt(t); while sz > 10 and font.get_string_size(t, 0, -1, sz).x > w: sz -= 1
	draw_string_outline(font, p, t, HORIZONTAL_ALIGNMENT_LEFT, w, sz, 4, Color(0, 0, 0, .6)); draw_string(font, p, t, HORIZONTAL_ALIGNMENT_LEFT, w, sz, c)
static var soft: StyleBoxFlat
func panel(r: Rect2) -> void:
	if not soft: soft = StyleBoxFlat.new(); soft.bg_color = Color(.012, .02, .03, .62); soft.set_corner_radius_all(4)
	draw_style_box(soft, r)
static var dusk: GradientTexture2D
func shade(r: Rect2, dir := Vector2.DOWN, a := 1.) -> void:          ## darker towards one side, so that words can be read without a box
	if not dusk: dusk = GradientTexture2D.new(); var g := Gradient.new(); g.set_color(0, Color(.005, .01, .016, 0)); g.set_color(1, Color(.005, .01, .016, .8)); g.add_point(.5, Color(.005, .01, .016, .30)); dusk.gradient = g; dusk.width = 8; dusk.height = 128; dusk.fill_to = Vector2(0, 1)
	var c := r.get_center(); var w := absf(dir.y) > .5; draw_set_transform(c, 0. if dir == Vector2.DOWN else PI if dir == Vector2.UP else -PI / 2 if dir == Vector2.RIGHT else PI / 2); var z := r.size if w else Vector2(r.size.y, r.size.x); draw_texture_rect(dusk, Rect2(-z / 2, z), false, Color(1, 1, 1, a)); draw_set_transform(Vector2.ZERO)
