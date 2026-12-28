class_name Opt extends RefCounted
## What the player may set besides the picture level (Gfx). Kept in the same file; tests neither read nor write it.
const FIRE := [["enter", "Enter", KEY_ENTER], ["back", "` (1 왼쪽)", KEY_QUOTELEFT], ["nine", "9", KEY_9], ["space", "Space", KEY_SPACE]]
const START := {look_in = 1., look_out = 1., invert = false, hold = true, fire = "enter", fov = 68., scale = 0., aa = 0, sharp = .35, blur = .5, blur_turn = false, eye = true, mist = true, keys = {}, sight = 0, captions = false, full = false, vsync = true, cap = 0, vol = 1., fx = 1., hum = 1., music = .7, log = false}
static var v := START.duplicate(); static var pic: ShaderMaterial; static var sheet: ShaderMaterial

static func friend() -> Color: return Color(.36, .78, 1.)
static func foe() -> Color: return Color(1., .36, .27)
static func quiet() -> bool: return OS.get_cmdline_user_args().size() > 0
static func start() -> void:
	v = START.duplicate(); v.sharp = 0. if Gfx.touch else START.sharp
	for n in ["Fx", "Hum", "Music"]: if AudioServer.get_bus_index(n) < 0: AudioServer.add_bus(); AudioServer.set_bus_name(AudioServer.bus_count - 1, n)
	var c := ConfigFile.new()
	if not quiet() and c.load(Gfx.FILE) == OK: for k in v: var w: Variant = c.get_value("more", k, v[k]); if typeof(w) == typeof(v[k]): v[k] = w
	if not FIRE.any(func(q): return q[0] == v.fire): v.fire = "enter"
	Keys.load_(v.keys); sound(); if not quiet() and not Gfx.touch: window()
static func put(k: String, w: Variant) -> void:
	v[k] = w; if quiet(): return
	var c := ConfigFile.new(); c.load(Gfx.FILE); c.set_value("more", k, w); c.save(Gfx.FILE)
static func fire() -> Array: return FIRE.filter(func(q): return q[0] == v.fire)[0]
static func fires(k: int) -> bool: return k == fire()[2] or k == KEY_KP_ENTER and v.fire == "enter"
static func sound() -> void:
	for q in [["Master", v.vol], ["Fx", v.fx], ["Hum", v.hum], ["Music", v.music]]: var i := AudioServer.get_bus_index(q[0]); AudioServer.set_bus_volume_db(i, linear_to_db(maxf(q[1], .0001))); AudioServer.set_bus_mute(i, q[1] < .005)
static func window() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if v.vsync else DisplayServer.VSYNC_DISABLED)
	var m := DisplayServer.window_get_mode(); var on := m in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]
	if v.full != on: DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if v.full else DisplayServer.WINDOW_MODE_MAXIMIZED)
static func aa(q: Array) -> Array:                    ## the player's own choice of smooth edges instead of the level's
	return q if v.aa == 0 else [[Viewport.MSAA_DISABLED, Viewport.SCREEN_SPACE_AA_DISABLED], [Viewport.MSAA_DISABLED, Viewport.SCREEN_SPACE_AA_SMAA], [Viewport.MSAA_4X, Viewport.SCREEN_SPACE_AA_SMAA], [Viewport.MSAA_8X, Viewport.SCREEN_SPACE_AA_SMAA]][v.aa - 1] + q.slice(2)
static func sharpen() -> ShaderMaterial:              ## for the picture of the rooms
	if not pic: pic = ShaderMaterial.new(); pic.shader = load("res://shaders/sharp.gdshader")
	pic.set_shader_parameter("amount", v.sharp); return pic
