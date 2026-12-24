class_name Slot extends Button
## One order on the bar: a sign, a ring that fills while it recharges, its key and a short word. Bright only when it is on or when it matters.
var cap := ""; var word := ""; var full := 1.; var warn := Color(0, 0, 0, 0); var font: Font; var num: Font; var tally := ""; var small := false; var over := false; var plain := ""
func _init(id := "", w := "", k := "", tip := "", f: Font = null, s := false) -> void:
	name = id; word = w; plain = w; cap = k; tooltip_text = "%s   %s%s" % [w, k, "\n" + tip if tip else ""]; font = f; num = HudBase.digits(); small = s; flat = true; focus_mode = FOCUS_NONE; custom_minimum_size = Vector2(44, 44) if s else Vector2(58, 72)
	for q in ["normal", "hover", "pressed", "hover_pressed", "disabled", "focus"]: add_theme_stylebox_override(q, StyleBoxEmpty.new())
	mouse_entered.connect(func(): over = true; queue_redraw()); mouse_exited.connect(func(): over = false; queue_redraw())
func show_(w: String, f := 1., c := Color(0, 0, 0, 0), n := "") -> void:
	if w != word or absf(f - full) > .004 or c != warn or n != tally: word = w; full = f; warn = c; tally = n; queue_redraw()
func _draw() -> void:
	var r := 16. if small else 23.; var p := Vector2(size.x / 2, r + 3); var on := button_pressed and toggle_mode; var ok := full >= 1.
	var c := warn if warn.a > 0 else HudBase.CY if on else HudBase.TX if ok else HudBase.TX.darkened(.45); draw_circle(p, r, Color(.01, .02, .03, .42), true, -1, true)
	if on: draw_circle(p, r, Color(HudBase.CY, .20), true, -1, true)
	if warn.a > 0: draw_circle(p, r, Color(warn, warn.a * .22), true, -1, true)
	if over: draw_circle(p, r, Color(1, 1, 1, .09), true, -1, true)
	draw_arc(p, r - .5, 0, TAU, 48, Color(c, .85 if on or warn.a > 0 else .16), 1.6 if on or warn.a > 0 else 1., true)
	if not ok: draw_arc(p, r - .5, -PI / 2, -PI / 2 + TAU * clampf(full, 0, 1), 48, Color(HudBase.CY, .85), 2., true)
	Glyph.draw(self, name, p, r * .52, Color(c, 1. if c.a > .6 else .6 + .4 * c.a), 1.5 if small else 1.8)
	if tally: var tw := num.get_string_size(tally, 0, -1, 12).x; draw_string_outline(num, p + Vector2(r * .62, -r * .55), tally, 0, -1, 12, 4, Color(0, 0, 0, .8)); draw_string(num, p + Vector2(r * .62, -r * .55), tally, 0, -1, 12, HudBase.TX); if tw < 0: pass
	if small: if over: var z := num.get_string_size(cap, 0, -1, 11).x; draw_string(num, Vector2(p.x - z / 2, size.y - 1), cap, 0, -1, 11, HudBase.TX)
	if small: return
	var t := word; var k := font.get_string_size(t, 0, -1, 11).x; draw_string_outline(font, Vector2(p.x - k / 2, 2 * r + 19), t, 0, -1, 11, 4, Color(0, 0, 0, .6)); draw_string(font, Vector2(p.x - k / 2, 2 * r + 19), t, 0, -1, 11, Color(c, .95 if c != HudBase.TX else .72))
	var kw := num.get_string_size(cap, 0, -1, 11).x; draw_string(num, Vector2(p.x - kw / 2, 2 * r + 32), cap, 0, -1, 11, Color(HudBase.TX, .38))
