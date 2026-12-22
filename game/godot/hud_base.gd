class_name HudBase extends Control
## Colours and drawing helpers of the instruments.
const CY := Color(.56, .83, .91); const OR := Color(1, .6, .29); const RD := Color(1, .35, .28); const DIM := Color(.42, .55, .63); const TX := Color(.83, .89, .92); const BG := Color(.02, .032, .045, .78); const LN := Color(.18, .26, .31); const GR := Color(.5, 1, .6)
var main: Node3D; var font := SystemFont.new()
func txt(p: Vector2, t: String, c := TX, sz := 14) -> void: draw_string_outline(font, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, 4, Color(0, 0, 0, .6)); draw_string(font, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, c)
func mid(p: Vector2, t: String, c := TX, sz := 14) -> void: txt(p - Vector2(font.get_string_size(t, 0, -1, sz).x / 2, 0), t, c, sz)
func panel(r: Rect2) -> void: draw_rect(r, BG); draw_rect(r, LN, false, 1)
