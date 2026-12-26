class_name AlmanacUI extends Control
## The explorer's log (sim/almanac.h): eight shelves of fifteen cards. A card is a dark shape and how to come by it, until we have been there; then its name, where it was, and one thing about it.
## server -> client  {"t":"alm","L":[[entry,sys,body],...],"new":[entry,...]}      client -> server  alm
const N := 15
var main: Node3D; var hud: Control; var seen := {}; var fresh := {}; var shelf := 0; var roll := 0.; var hold := Vector2.INF; var moved := 0.; var over := -1; var out := Rect2(); var tabs: Array = []; var cards: Array = []; var grid := Rect2(); var most := 0.; var m := 1.; var wrap := {}

func setup(m_: Node3D, h: Control) -> void:
	main = m_; hud = h; visible = false; clip_contents = true; mouse_filter = MOUSE_FILTER_STOP; set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	if main.net.has_signal("almanac"): main.net.connect("almanac", take)
func take(d: Dictionary) -> void:                    ## what the server knows of us; whatever is new stays marked until the page is shut
	seen = {}; for q in d.get("L", []): if q is Array and q.size() >= 3: seen[int(q[0])] = [int(q[1]), int(q[2])]
	for e in d.get("new", []): fresh[int(e)] = true
	queue_redraw()
func count(s: int) -> int: return range(N).filter(func(i): return seen.has(s * N + i)).size()
func open() -> void:
	if fresh.size(): shelf = clampi(int(fresh.keys()[-1]) / N, 0, 7)
	visible = true; roll = 0.; over = -1; main.net.send("alm"); main.sfx.play("click"); if hud.has_method("lift"): hud.lift()
	move_to_front(); main.mouse()
func close() -> void:
	if not visible: return
	visible = false; fresh = {}; hold = Vector2.INF; if hud.has_method("lift"): hud.lift()
	main.mouse(); main.sfx.play("click", -4, .8)
func turn(i: int) -> void: shelf = posmod(i, 8); roll = 0.; over = -1; main.sfx.play("click", -6); queue_redraw()
func input(k: int) -> bool:                          ## keys, while the page is open
	if not visible: return false
	if k == KEY_ESCAPE: close()
	elif k in [KEY_UP, KEY_W, KEY_LEFT, KEY_A]: turn(shelf - 1)
	elif k in [KEY_DOWN, KEY_S, KEY_RIGHT, KEY_D, KEY_TAB]: turn(shelf + 1)
	elif k >= KEY_1 and k <= KEY_8: turn(k - KEY_1)
	return true

func _lay() -> void:                                 ## PC: shelves on the left, five cards in a row. Touch: larger, three in a row, and the page is pushed with a finger
	m = clampf(minf(size.x / 1600., size.y / 900.), .62, 1.8); if Gfx.touch: m = clampf(m * 1.2, .9, 1.8)
	var e := 24. * m; var top := 92. * m; var w := (230. if Gfx.touch else 270.) * m; var g := 12. * m; var room := size.y - top - e; tabs = []; cards = []
	var th := minf((room - 7 * g * .6) / 8., 84. * m); for i in 8: tabs.append(Rect2(e, top + i * (th + g * .6), w, th))
	grid = Rect2(e + w + e, top, size.x - w - 3 * e, room); var cols := 5; if Gfx.touch: cols = 3
	while cols > 2 and (grid.size.x - (cols - 1) * g) / cols < 190. * m: cols -= 1
	var rows := ceili(float(N) / cols); var cw := (grid.size.x - (cols - 1) * g) / cols; var ch := maxf((room - (rows - 1) * g) / rows, 232. * m)
	most = maxf(0., rows * (ch + g) - g - room); roll = clampf(roll, 0., most)
	for i in N: cards.append(Rect2(grid.position + Vector2((i % cols) * (cw + g), floorf(float(i) / cols) * (ch + g) - roll), Vector2(cw, ch)))
	out = Rect2(size.x - e - 88 * m, 20 * m, 88 * m, 40 * m)
func _gui_input(ev: InputEvent) -> void:
	if ev is InputEventMouseMotion:
		if hold.is_finite(): moved += ev.relative.length(); if grid.has_point(hold): roll = clampf(roll - ev.relative.y, 0., most)
		queue_redraw()
	elif ev is InputEventMouseButton:
		if ev.button_index == MOUSE_BUTTON_WHEEL_DOWN or ev.button_index == MOUSE_BUTTON_WHEEL_UP:
			if ev.pressed: roll = clampf(roll + (70. if ev.button_index == MOUSE_BUTTON_WHEEL_DOWN else -70.) * m, 0., most); queue_redraw()
		elif ev.button_index == MOUSE_BUTTON_LEFT:
			if ev.pressed: hold = ev.position; moved = 0.; return
			var was := hold; hold = Vector2.INF; if moved > 12. or not was.is_finite(): return
			if out.has_point(ev.position): close(); return
			for i in tabs.size(): if tabs[i].has_point(ev.position): turn(i); return
	accept_event()
func _process(_dt: float) -> void: if visible: queue_redraw()

func T(p: Vector2, t: String, c: Color, sz: int, w := 400, al := 0) -> float:
	var f := HudBase.letters(w); var l := f.get_string_size(t, 0, -1, sz).x; draw_string(f, p - Vector2(l * al * .5, 0), t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, c); return l
func _fit(p: Vector2, t: String, c: Color, sz: int, w: int, wide: float) -> void:          ## smaller rather than over the edge
	var f := HudBase.letters(w); while sz > 9 and f.get_string_size(t, 0, -1, sz).x > wide: sz -= 1
	draw_string(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, wide, sz, c)
func _para(p: Vector2, t: String, c: Color, sz: int, wide: float, lines := 3) -> void:
	if not wrap.has(t): wrap[t] = UiKit.words(t)
	draw_multiline_string(HudBase.letters(400), p, wrap[t], HORIZONTAL_ALIGNMENT_LEFT, wide, sz, lines, c)
func _draw() -> void:
	if size.x < 50. or size.y < 50.: return
	_lay(); UiKit.wall(self, Rect2(Vector2.ZERO, size), .5); var DM := HudBase.DIM.lightened(.2); var TX := HudBase.TX
	for i in N: if cards[i].end.y > grid.position.y - 4 and cards[i].position.y < size.y: _card(shelf * N + i, cards[i])
	if roll > 0: UiKit.wall(self, Rect2(0, 0, size.x, grid.position.y - 6 * m), .5)
	for i in 8:
		var r: Rect2 = tabs[i]; var n := count(i); var on := i == shelf; UiKit.at(self, r, "key_on" if on else "key", m); var y := r.get_center().y
		_fit(Vector2(r.position.x + 16 * m, y + 2 * m), AlmanacText.SHELF[i], Color.WHITE if on else TX, int(17 * m), 600, r.size.x - 86 * m)
		T(Vector2(r.end.x - 16 * m, y + 2 * m), "%d / %d" % [n, N], HudBase.GR if n == N else DM, int(14 * m), 500, 2)
		var bar := Rect2(r.position.x + 16 * m, y + 10 * m, r.size.x - 32 * m, maxf(3., 4 * m)); draw_rect(bar, Color(0, 0, 0, .55)); draw_rect(Rect2(bar.position, Vector2(bar.size.x * n / float(N), bar.size.y)), HudBase.GR if n == N else HudBase.OR)
		for e in fresh: if int(e) / N == i: draw_circle(Vector2(r.end.x - 9 * m, r.position.y + 10 * m), 4 * m, HudBase.OR); break
	UiKit.at(self, Rect2(0, 0, size.x, 80 * m), "head", m, Color(.72, .74, .78)); var e0 := 40. * m
	var a := T(Vector2(e0, 50 * m), "탐사 기록", TX, int(26 * m), 700); a += T(Vector2(e0 + a + 16 * m, 50 * m), "%d / %d" % [seen.size(), AlmanacText.E.size()], DM, int(17 * m), 500) + 16 * m
	var full := count(shelf) == N; var q := "%s을 다 채우면  %s" if not full else "%s 완료  %s"; if not full and not _tail(AlmanacText.SHELF[shelf]): q = "%s를 다 채우면  %s"
	T(Vector2(out.position.x - 24 * m, 50 * m), q % [AlmanacText.SHELF[shelf], AlmanacText.PRIZE[shelf]], HudBase.GR if full else DM, int(15 * m), 500, 2)
	UiKit.at(self, out, "key", m); T(out.get_center() + Vector2(0, 6 * m), "닫기", TX, int(17 * m), 500, 1)
	if most > 1.: var h := grid.size.y; var k := h / (h + most); draw_rect(Rect2(size.x - 9 * m, grid.position.y + (h - h * k) * roll / most, 4 * m, h * k), Color(HudBase.CY, .4))
static func _tail(t: String) -> bool: var u := t.unicode_at(t.length() - 1); return u >= 0xAC00 and u <= 0xD7A3 and (u - 0xAC00) % 28 > 0          ## ends in a consonant
func _card(e: int, r: Rect2) -> void:
	var on := seen.has(e); var E: Array = AlmanacText.E[e]; var p := 16. * m; var c := Color(E[4]); var w := r.size.x - 2 * p; var z := clampf(r.size.y * .17, 22 * m, 46 * m); var y := r.position.y + p + z * 1.05
	UiKit.at(self, r, "pane", m, Color.WHITE if on else Color(.62, .65, .7)); if fresh.has(e): draw_rect(r.grow(-3 * m), Color(HudBase.OR, .75), false, 2. * m)
	_pic(E[3], Vector2(r.position.x + p + z * 1.1, y), z, c if on else Color(.15, .185, .215), on); T(Vector2(r.end.x - p, r.position.y + p + 12 * m), "+%d" % AlmanacText.PAY[e] if not on else "", HudBase.DIM.lightened(.1), int(13 * m), 500, 2)
	y += z * 1.05 + 26 * m; var x := r.position.x + p
	if not on: _fit(Vector2(x, y), "미확인", HudBase.DIM, int(17 * m), 600, w); _para(Vector2(x, y + 24 * m), E[1], HudBase.DIM.lightened(.25), int(14 * m), w); return
	_fit(Vector2(x, y), E[0], HudBase.TX, int(18 * m), 700, w); _fit(Vector2(x, y + 19 * m), AlmanacText.place(seen[e][0], seen[e][1]), HudBase.CY, int(13 * m), 500, w); _para(Vector2(x, y + 42 * m), E[2], HudBase.TX.darkened(.12), int(14 * m), w, 4)

# ------------------------------------------------------------------ the pictures: circles and lines only. on false: the same shape in one dark colour
func _ball(p: Vector2, r: float, c: Color, on: bool, light := Vector2(-.6, -.6)) -> void:          ## lit from one side
	if not on: draw_circle(p, r, c, true, -1., true); return
	draw_circle(p, r, c.darkened(.62), true, -1., true); for i in 7: var k := i / 7.; draw_circle(p + light * r * .5 * k, r * (1. - .5 * k * light.length()) * (1. - .28 * k), Color(c.lightened(.3 * k), .24), true, -1., true)
func _glow(p: Vector2, r: float, c: Color, on: bool) -> void:
	if on: for i in 5: draw_circle(p, r * (1.12 + i * .16), Color(c, .10), true, -1., true)
	draw_circle(p, r, c, true, -1., true); if on: draw_circle(p, r * .72, Color(c.lightened(.55), .7), true, -1., true)
func _oval(p: Vector2, a: float, b: float, tilt: float, c: Color, w: float, from := 0., to := TAU) -> void:
	var P := PackedVector2Array(); for i in 41: var t := lerpf(from, to, i / 40.); P.append(p + Vector2(cos(t) * a, sin(t) * b).rotated(tilt))
	draw_polyline(P, c, w, true)
func _dots(p: Vector2, r: float, n: int, s: int, pow_: float, c: Color, z: float) -> void:          ## always the same ones
	var g := RandomNumberGenerator.new(); g.seed = s; for i in n: draw_circle(p + Vector2.from_angle(g.randf() * TAU) * r * pow(g.randf(), pow_), z * g.randf_range(.5, 1.3), Color(c, g.randf_range(.5, 1.) * c.a), true, -1., true)
func _spiral(p: Vector2, r: float, c: Color, tilt: float) -> void:
	for arm in 2:
		var P := PackedVector2Array(); for i in 36: var t := i / 35.; P.append(p + (Vector2.from_angle(arm * PI + t * 5.) * r * (.12 + .88 * t) * Vector2(1., .55)).rotated(tilt))
		draw_polyline(P, Color(c, c.a * .35), r * .2, true); draw_polyline(P, c, r * .07, true)
	draw_circle(p, r * .2, c.lightened(.3) if c.get_luminance() > .2 else c, true, -1., true)
func _hole(p: Vector2, r: float, c: Color, on: bool) -> void:
	_oval(p, r * 1.15, r * .3, -.25, c, r * .16, PI, TAU); draw_arc(p, r * .6, 0, TAU, 48, c, r * .12, true); draw_circle(p, r * .5, Color(.004, .005, .008) if on else c, true, -1., true); _oval(p, r * 1.15, r * .3, -.25, c.lightened(.25) if on else c, r * .16, 0., PI)
func _pic(n: String, p: Vector2, r: float, c: Color, on: bool) -> void:
	var w := maxf(1.5, r * .06); var soft := Color(c, c.a * (.35 if on else 1.))
	match n:
		"star": _glow(p, r * .62, c, on)
		"giant": _glow(p, r * .88, c, on)
		"dwarf": _glow(p, r * .26, c, on)
		"flare": _glow(p, r * .55, c, on); for i in 3: _oval(p + Vector2.from_angle(-1.2 + i * .55) * r * .58, r * .24, r * .12, -1.2 + i * .55, c, w)
		"two": _glow(p + Vector2(-r * .4, r * .12), r * .46, c, on); _glow(p + Vector2(r * .62, -r * .3), r * .2, c.lightened(.3) if on else c, on)
		"three": _glow(p + Vector2(-r * .45, r * .2), r * .36, c, on); _glow(p + Vector2(r * .15, r * .1), r * .24, c, on); _glow(p + Vector2(r * .8, -r * .5), r * .15, c, on)
		"magnet":
			for i in [1, -1]: for k in 3: _oval(p + Vector2(i * r * (.3 + k * .16), 0), r * (.3 + k * .16), r * (.28 + k * .2), 0., soft, w)
			_glow(p, r * .22, c, on)
		"pulsar":
			for i: int in [1, -1]: var d := Vector2.from_angle(-.95) * float(i); var s := d.orthogonal(); draw_colored_polygon(PackedVector2Array([p + d * r * .15, p + d * r * 1.05 + s * r * .2, p + d * r * 1.05 - s * r * .2]), soft)
			_glow(p, r * .22, c, on)
		"world": _ball(p, r * .78, c, on)
		"small": _ball(p, r * .4, c, on)
		"moon": _ball(p, r * .55, c, on); if on: for q in [[-.2, -.15, .12], [.12, .1, .09], [-.05, .3, .07]]: draw_circle(p + Vector2(q[0], q[1]) * r, q[2] * r, Color(0, 0, 0, .16), true, -1., true)
		"half": _ball(p, r * .74, c, on, Vector2(-1.1, 0)); _glow(p + Vector2(-r * 1.15, 0), r * .12, Color(1, .8, .5) if on else c, on)
		"suns": _glow(p + Vector2(-r * .75, -r * .55), r * .22, Color(1, .85, .6) if on else c, on); _glow(p + Vector2(-r * .2, -r * .78), r * .13, Color(1, .6, .4) if on else c, on); _ball(p + Vector2(r * .25, r * .2), r * .6, c, on)
		"gas", "moons", "low":
			_ball(p, r * .84, c, on); if on and n != "low": for i in 5: var y := (-.56 + i * .28) * r; var x := sqrt(maxf(0., .66 * r * r - y * y)); draw_line(p + Vector2(-x, y), p + Vector2(x, y), Color(c.darkened(.4) if i % 2 else c.lightened(.35), .3), r * .1)
			if n == "moons": for q in [[1.02, -.4, .1], [1.1, .1, .07], [.92, .55, .12]]: _ball(p + Vector2(q[0], q[1]) * r, q[2] * r, Color(.8, .78, .74) if on else c, on)
			if n == "low": draw_arc(p, r * .95, -2.6, -.6, 24, soft, w, true); draw_circle(p + Vector2.from_angle(-1.2) * r * .95, r * .08, Color.WHITE if on else c, true, -1., true)
		"ring": _oval(p, r * 1.15, r * .32, -.3, c.darkened(.2) if on else c, r * .13, PI, TAU); _ball(p, r * .6, c, on); _oval(p, r * 1.15, r * .32, -.3, c.lightened(.2) if on else c, r * .13, 0., PI)
		"hole": _hole(p, r * .95, c, on)
		"holes": _hole(p + Vector2(-r * .35, 0), r * .6, c, on); _glow(p + Vector2(r * .75, -r * .35), r * .28, Color(1, .8, .55) if on else c, on)
		"jet":
			for i: int in [1, -1]: var d := Vector2.from_angle(-1.1) * float(i); var s := d.orthogonal(); draw_colored_polygon(PackedVector2Array([p + s * r * .03, p + d * r * 1.05 + s * r * .1, p + d * r * 1.05 - s * r * .1, p - s * r * .03]), soft)
			_oval(p, r * .7, r * .22, .45, c, r * .14); _glow(p, r * .2, c, on)
		"cross": for q in [[0, -.62], [0, .62], [-.62, 0], [.62, 0]]: _glow(p + Vector2(q[0], q[1]) * r, r * .16, c, on)
		"cloud":
			for q in [[-.45, .1, .42], [.1, -.25, .5], [.5, .15, .36], [0, .3, .4], [-.2, -.35, .3]]: for k in (3 if on else 1): draw_circle(p + Vector2(q[0], q[1]) * r, q[2] * r * (1. - k * .22), Color(c.lightened(k * .12), .24) if on else c, true, -1., true)
			if on: _dots(p, r * .85, 14, 5, .5, Color.WHITE, r * .025)
		"shell":
			for k in (4 if on else 1): _oval(p, r * (.82 - k * .06), r * (.68 - k * .06), .4, Color(c, .75 - k * .17) if on else c, r * .1)
			_glow(p, r * .07, Color.WHITE if on else c, on)
		"stars": _dots(p, r * .95, 26, 11, .6, c, r * .055)
		"globe": _dots(p, r * .95, 150, 3, 1.5, c, r * .035); if on: _glow(p, r * .14, Color(c, .5), on)
		"spiral": _spiral(p, r * 1.05, c, -.35)
		"spirals": _spiral(p + Vector2(-r * .35, r * .15), r * .65, c, .5); _spiral(p + Vector2(r * .5, -r * .3), r * .5, c, -.9)
		"disc": _oval(p, r * .9, r * .16, -.5, c, r * .2); _dots(p, r * .4, 16, 9, .7, c, r * .05); if on: draw_line(p - Vector2.from_angle(1.07) * r * .75, p + Vector2.from_angle(1.07) * r * .75, Color(1, .35, .3, .4), r * .14, true)
		"fold": for i in 5: _oval(p + Vector2((i - 2) * r * .3, 0), r * (.1 + absf(i - 2) * .09), r * (.28 + absf(i - 2) * .26), 0., c, w)
		"port": draw_arc(p, r * .72, 0, TAU, 48, c, r * .11, true); draw_circle(p, r * .2, c, true, -1., true); for i in 6: draw_line(p + Vector2.from_angle(i * TAU / 6) * r * .2, p + Vector2.from_angle(i * TAU / 6) * r * .72, c, w, true)
		"wave":
			var P := PackedVector2Array(); for i in 61: var t := i / 30. - 1.; P.append(p + Vector2(t * r, -sin(t * 22.) * r * .75 * exp(-t * t * 9.)))
			draw_polyline(P, c, w * 1.2, true)
		"far": _glow(p + Vector2(-r * .75, r * .1), r * .1, c, on); for i in 3: draw_arc(p + Vector2(-r * .75, r * .1), r * (.5 + i * .5), -.75, .55, 24, Color(c, c.a * (.7 - i * .15 if on else 1.)), w, true)
		_: _ball(p, r * .7, c, on)
