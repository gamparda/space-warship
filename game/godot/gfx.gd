class_name Gfx extends RefCounted
## Picture quality. The window outside and the rooms inside are set apart: inside, the window only shows what is beyond the glass.
## Each level: [MSAA, screen-space AA, scaling mode, scale] outside, then inside.
const LEVEL := {
	high = [[Viewport.MSAA_4X, Viewport.SCREEN_SPACE_AA_SMAA, Viewport.SCALING_3D_MODE_BILINEAR, 1.5], [Viewport.MSAA_4X, Viewport.SCREEN_SPACE_AA_SMAA, Viewport.SCALING_3D_MODE_BILINEAR, 1.]],
	normal = [[Viewport.MSAA_2X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, 1.], [Viewport.MSAA_4X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, 1.]],
	fast = [[Viewport.MSAA_DISABLED, Viewport.SCREEN_SPACE_AA_DISABLED, Viewport.SCALING_3D_MODE_FSR2, .67], [Viewport.MSAA_2X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, .75]],          # FSR2 loses the glass (transparency) of the rooms
	fine = [[Viewport.MSAA_4X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, .85], [Viewport.MSAA_4X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, .75]],
	mobile = [[Viewport.MSAA_2X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, .7], [Viewport.MSAA_2X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, .6]],
	light = [[Viewport.MSAA_2X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, .6], [Viewport.MSAA_2X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, .5]],
	saver = [[Viewport.MSAA_2X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, .55], [Viewport.MSAA_2X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, .5]]}
const PC := [["high", "높음"], ["normal", "보통"], ["fast", "성능"]]
const HAND := [["fine", "선명하게"], ["mobile", "보통"], ["light", "가볍게"], ["saver", "절전"]]          # light: made for a Galaxy Tab S9 FE
const FILE := "user://settings.cfg"
static var level := ""; static var touch := false; static var ease := 1.; static var slow_t := 0.; static var good_t := 0.

static func choices() -> Array: return HAND if touch else PC
static func start() -> void:                         ## on a phone or tablet, or with --touch to try that screen on a computer
	touch = OS.has_feature("mobile") or OS.get_cmdline_user_args().has("--touch"); level = ""; ease = 1.
	var c := ConfigFile.new()
	if OS.get_cmdline_user_args().is_empty() and c.load(FILE) == OK: level = str(c.get_value("picture", "touch" if touch else "pc", ""))
	if OS.get_environment("SHIP_GFX"): level = OS.get_environment("SHIP_GFX")
	if not choices().any(func(x): return x[0] == level): level = ("light" if modest() else "mobile") if touch else "high"
static func modest() -> bool:                         ## graphics chips of the middle class and below (Tab S9 FE: Mali-G68)
	var r := RegEx.create_from_string("Mali-(G[1-6]\\d|T)|Adreno.*\\b[1-6]\\d\\d\\b|PowerVR|Xclipse 5[0-3]"); return r.search(RenderingServer.get_video_adapter_name()) != null
const LITE := ["ship", "ship_hurt", "ship_whole", "interior", "planet", "planet_made"]
static var shaders := {}; static var lite := false
static func _lite(on: bool) -> void:                 ## the same surfaces with fewer pictures read for each point; every material follows by itself
	if on == lite and shaders.size(): return
	lite = on
	for n in LITE:
		var s: Shader = load("res://shaders/%s.gdshader" % n)
		if not shaders.has(n): shaders[n] = [s, s.code]
		s.code = "#define LITE\n" + str(shaders[n][1]).replace('#include "', '#include "res://shaders/') if on else shaders[n][1]
static func light() -> bool: return level in ["light", "saver"]
static func zoom_mode(n: int) -> int:                ## the target picture: every second frame is enough on a tablet
	return SubViewport.UPDATE_ALWAYS if not light() else SubViewport.UPDATE_ONCE if n % 2 == 0 else SubViewport.UPDATE_DISABLED
static func keep(l: String) -> void:
	level = l; ease = 1.; if not OS.get_cmdline_user_args().is_empty(): return          # tests leave the player's choice alone
	var c := ConfigFile.new(); c.load(FILE); c.set_value("picture", "touch" if touch else "pc", l); c.save(FILE)

static func _put(v: Viewport, q: Array, k := 1.) -> void:
	v.msaa_3d = q[0]; v.screen_space_aa = q[1]; v.scaling_3d_mode = q[2]; v.scaling_3d_scale = maxf(.4, q[3] * k)
static func apply(main: Node3D) -> void:
	var q: Array = LEVEL[level]; var root: Viewport = main.get_viewport(); var in_: bool = main.inside.on
	_put(root, q[1] if in_ else q[0], ease); _put(main.inside.vp, q[1], ease); main.zoom.msaa_3d = Viewport.MSAA_2X if touch else Viewport.MSAA_4X; _lite(light() or level == "mobile")
	main.sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if light() else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; main.sun.directional_shadow_split_1 = .22 if light() else .08
	var e: Environment = main.env; if not touch: e.ssao_enabled = level != "fast"
	RenderingServer.directional_shadow_atlas_set_size(2048 if touch else 4096, true); root.mesh_lod_threshold = 4. if light() else 2. if touch else 1.
	Engine.max_fps = {saver = 30, light = 45}.get(level, 60) if touch else 0
static func watch(main: Node3D, dt: float) -> void:  ## a handheld gets warm and slows down: draw fewer pixels before the picture stutters
	if not touch or OS.get_cmdline_user_args().has("--fixed"): return
	var goal := 1. / (32. if light() else 50.) / 1.25; slow_t = slow_t + dt if dt > goal * 1.25 else maxf(0, slow_t - dt); good_t = good_t + dt if dt < goal * .92 or dt < 1.06 / Engine.max_fps else maxf(0, good_t - dt * 4)
	if slow_t > 2. and ease > .65: ease -= .1; slow_t = 0; good_t = 0; apply(main)
	elif good_t > 25. and ease < 1.: ease = minf(1, ease + .05); good_t = 0; apply(main)
