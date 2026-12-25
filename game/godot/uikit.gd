class_name UiKit
## The painted parts the screens are made of (ship/ui_kit.py): frames, keys, trays, sockets and round keys, and the pictures of ships and cargo (tests/portrait.gd).
## name: how much of each side is a corner that is never pulled, across and down; how far the picture reaches over the edge; laid again and again instead of pulled
const CUT := {panel = [120, 120, 8, 1], box = [50, 50, 6, 1], pane = [36, 36, 4, 1], key = [19, 14, 4, 0], chip = [15, 11, 3, 0], row = [18, 18, 4, 0], trough = [10, 9, 2, 0], head = [60, 40, 0, 1]}
static var pics := {}; static var boxes := {}

static func words(t: String) -> String:               ## lines may end only between words: Hangul would otherwise be broken after any syllable
	var r := ""
	for i in t.length(): r += t[i]; if i + 1 < t.length() and t.unicode_at(i) > 0x20 and t.unicode_at(i + 1) >= 0xAC00 and t.unicode_at(i + 1) <= 0xD7A3 or i + 1 < t.length() and t.unicode_at(i) >= 0xAC00 and t.unicode_at(i) <= 0xD7A3 and t.unicode_at(i + 1) > 0x20: r += char(0x2060)
	return r
static func pic(n: String) -> Texture2D:             ## half the size it has in the file, so that it is sharp on a large screen
	if not pics.has(n):
		var t: Texture2D = load("res://ui/skin/%s.%s" % [n, "webp" if n.begins_with("ship_") else "png"])
		if not n.begins_with("ship_") and not n.begins_with("cargo_"):
			var im := t.get_image(); if im.is_compressed(): im.decompress()
			if not n in ["panel", "box", "pane", "head", "wall"]: im.generate_mipmaps()          # what is laid again and again would show its joints
			var u := ImageTexture.create_from_image(im); u.set_size_override(t.get_size() / 2); t = u
		pics[n] = t
	return pics[n]
static func small(n: String, w: int) -> Texture2D:                        ## for the places that take an icon as big as it is
	var id := n + str(w)
	if not pics.has(id): var im: Image = load("res://ui/skin/%s.png" % n).get_image(); var h := w * im.get_height() / im.get_width(); im.resize(w * 2, h * 2, Image.INTERPOLATE_LANCZOS); var u := ImageTexture.create_from_image(im); u.set_size_override(Vector2i(w, h)); pics[id] = u
	return pics[id]
static func box(n: String, pad := Vector4(13, 7, 13, 8), tint := Color.WHITE) -> StyleBoxTexture:       ## pad: room for what stands in it: left, top, right, bottom
	var id := [n, pad, tint]
	if not boxes.has(id):
		var c: Array = CUT[n.get_slice("_", 0)]; var b := StyleBoxTexture.new(); b.texture = pic(n); b.texture_margin_left = c[0]; b.texture_margin_right = c[0]; b.texture_margin_top = c[1]; b.texture_margin_bottom = c[1]; b.set_expand_margin_all(c[2]); b.modulate_color = tint
		if c[3]: b.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT; b.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT
		b.content_margin_left = pad.x; b.content_margin_top = pad.y; b.content_margin_right = pad.z; b.content_margin_bottom = pad.w; boxes[id] = b
	return boxes[id]
static func dress(b: Control, kind := "key", pad := Vector4(13, 7, 13, 8)) -> void:          ## a button in another make than the usual
	for q in [["normal", ""], ["hover", "_hot"], ["pressed", "_on"], ["hover_pressed", "_on"], ["disabled", "_dead"]]: b.add_theme_stylebox_override(q[0], box(kind + (q[1] if not (Gfx.touch and q[0] == "hover") else ""), pad))
static func go(b: Control, pad := Vector4(16, 8, 16, 9)) -> void:       ## the one that matters on this page
	b.add_theme_stylebox_override("normal", box("key_go", pad)); b.add_theme_stylebox_override("hover", box("key_go", pad, Color(1.2, 1.2, 1.2))); b.add_theme_stylebox_override("pressed", box("key_go", pad, Color(.8, .8, .8))); b.add_theme_color_override("font_color", Color.WHITE)
static func row(state := "", pad := Vector4(18, 10, 14, 10)) -> StyleBoxTexture: return box("row" + state, pad)
static func disc(on: CanvasItem, p: Vector2, r: float, state := "", tint := Color.WHITE) -> void: var s := r * 2. * 96. / 90.; on.draw_texture_rect(pic("disc" + state), Rect2(p - Vector2(s, s) / 2., Vector2(s, s)), false, tint)
static func node(on: CanvasItem, p: Vector2, z: float, state := "") -> void: var s := z * 60. / 56.; on.draw_texture_rect(pic("node" + state), Rect2(p - Vector2(s, s) / 2., Vector2(s, s)), false)
static func plate(on: CanvasItem, r: Rect2, n := "pane", tint := Color.WHITE) -> void: on.draw_style_box(box(n, Vector4.ZERO, tint), r)
static func wall(on: CanvasItem, r: Rect2, dark := .5) -> void: on.draw_texture_rect(pic("wall"), r, true, Color(dark, dark, dark))
static func at(on: CanvasItem, r: Rect2, n: String, m := 1., tint := Color.WHITE) -> void:      ## the same, but its frame m times as heavy
	on.draw_set_transform(r.position, 0, Vector2(m, m)); on.draw_style_box(box(n, Vector4.ZERO, tint), Rect2(Vector2.ZERO, r.size / m)); on.draw_set_transform(Vector2.ZERO)
static func picture(t: Texture2D, z: Vector2) -> TextureRect:
	var i := TextureRect.new(); i.texture = t; i.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; i.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; i.custom_minimum_size = z; i.mouse_filter = Control.MOUSE_FILTER_IGNORE; i.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; return i
static func gauge(on: CanvasItem, r: Rect2, k: float, c: Color) -> void:         ## a lit bar behind glass
	plate(on, r, "trough"); var q := r.grow_individual(-5, -5, -5, -5); on.draw_rect(Rect2(q.position, Vector2(q.size.x * clampf(k, 0, 1), q.size.y)), c.darkened(.15)); on.draw_rect(Rect2(q.position, Vector2(q.size.x * clampf(k, 0, 1), q.size.y * .4)), Color(1, 1, 1, .22))
	for i in range(1, int(q.size.x / 9.)): on.draw_rect(Rect2(q.position.x + i * 9., q.position.y, 1.5, q.size.y), Color(0, 0, 0, .45))
static func cable(on: CanvasItem, P: PackedVector2Array, lit: Color) -> void:    ## a line in its duct
	on.draw_polyline(P, Color(0, 0, 0, .75), 9., true); on.draw_polyline(P, Color(.23, .26, .29), 6.5, true); on.draw_polyline(P, Color(.05, .06, .07), 3.8, true); if lit.a > 0: on.draw_polyline(P, Color(lit, lit.a * .25), 6., true); on.draw_polyline(P, lit, 2., true)
