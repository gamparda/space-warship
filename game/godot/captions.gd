class_name Captions extends Control
## What one would hear, in words, with the side it comes from. For playing without sound.
const SAY := {gun = "포탑 발사", far = "먼 곳의 포성", hit = "선체 피격", ric = "포탄이 튕겨 나감", boom = "폭발", spinal = "주포 발사", charge = "주포 충전", alarm = "경보음", klaxon = "비상벨", warpup = "워프 엔진 가속", warp = "워프", missile = "미사일 발사", pd = "요격 레이저", field = "왜곡장 울림", down = "전원 꺼지는 소리", groan = "선체 삐걱거림", clank = "쇠 부딪히는 소리", clamp = "걸쇠 잠기는 소리", air = "공기 새는 소리", door = "문 여닫는 소리", hiss = "증기 새는 소리", bell = "종소리", knock = "문 두드리는 소리", lock = "조준 고정음", unlock = "조준 풀림", beep = "접근 경보"}
const LOUD := ["alarm", "klaxon", "boom", "spinal", "beep"]
var main: Node; var L: Array = []; var font := HudBase.letters(500)
func _ready() -> void: set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE
func heard(k: String, side := 0.) -> void:            ## side: -1 left, 1 right, 0 no particular one
	if not Opt.v.captions or not SAY.has(k): return
	for q in L: if q.k == k and absf(q.side - side) < .8: q.t = 2.2; q.n += 1; queue_redraw(); return
	L.append({k = k, side = side, t = 2.2, n = 1}); if L.size() > 4: L.pop_front()
	queue_redraw()
func _process(dt: float) -> void:
	if L.is_empty(): return
	for q in L: q.t -= dt
	L = L.filter(func(q): return q.t > 0.); queue_redraw()
func _draw() -> void:
	var y := size.y * (.70 if not Gfx.touch else .62); var z := 17
	for i in range(L.size() - 1, -1, -1):
		var q: Dictionary = L[i]; var s := "[%s%s%s]" % ["◀ " if q.side < -.3 else "", SAY[q.k], " ▶" if q.side > .3 else ""]; var w := font.get_string_size(s, 0, -1, z).x; var a := clampf(q.t * 2., 0., 1.)
		draw_rect(Rect2(size.x / 2 - w / 2 - 10, y - 19, w + 20, 27), Color(0, 0, 0, .62 * a)); draw_string(font, Vector2(size.x / 2 - w / 2, y), s, 0, -1, z, Color(Color(1, .8, .45) if q.k in LOUD else Color(.95, .97, .98), a)); y -= 30.
