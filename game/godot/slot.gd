class_name Slot extends Button
## One order on the bar: the key above, a short word below; lit while it is on, filling up while it recharges.
var cap := ""; var word := ""; var full := 1.; var warn := Color(0, 0, 0, 0); var font: Font
func _init(id := "", w := "", k := "", tip := "", f: Font = null) -> void: name = id; word = w; cap = k; tooltip_text = tip; font = f; focus_mode = FOCUS_NONE; custom_minimum_size = Vector2(66, 46)
func show_(w: String, f := 1., c := Color(0, 0, 0, 0)) -> void:
	if w != word or absf(f - full) > .004 or c != warn: word = w; full = f; warn = c; queue_redraw()
func _draw() -> void:
	var s := size
	if full < 1.: draw_rect(Rect2(1, 1, s.x - 2, (s.y - 2) * (1. - clampf(full, 0, 1))), Color(0, 0, 0, .5))
	if warn.a > 0: draw_rect(Rect2(0, 0, s.x, s.y), Color(warn, warn.a * .16)); draw_rect(Rect2(.5, .5, s.x - 1, s.y - 1), warn, false, 1.5)
	if button_pressed: draw_rect(Rect2(1, s.y - 4, s.x - 2, 3), HudBase.CY)
	var c := HudBase.CY if button_pressed else HudBase.DIM.lightened(.25); var kw := font.get_string_size(cap, 0, -1, 11).x; draw_string(font, Vector2((s.x - kw) / 2, 16), cap, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, c)
	var z := 13; while z > 9 and font.get_string_size(word, 0, -1, z).x > s.x - 6: z -= 1
	draw_string(font, Vector2((s.x - font.get_string_size(word, 0, -1, z).x) / 2, 34), word, HORIZONTAL_ALIGNMENT_LEFT, -1, z, HudBase.TX if full >= 1. else HudBase.DIM.lightened(.2))
