class_name Gfx extends RefCounted
## Picture quality. The window outside and the rooms inside are set apart: inside, the window only shows what is beyond the glass.
## Each level: [MSAA, screen-space AA, scaling mode, scale] outside, then inside.
const LEVEL := {
	high = [[Viewport.MSAA_4X, Viewport.SCREEN_SPACE_AA_SMAA, Viewport.SCALING_3D_MODE_BILINEAR, 1.5], [Viewport.MSAA_4X, Viewport.SCREEN_SPACE_AA_SMAA, Viewport.SCALING_3D_MODE_BILINEAR, 1.25]],
	normal = [[Viewport.MSAA_2X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, 1.], [Viewport.MSAA_4X, Viewport.SCREEN_SPACE_AA_SMAA, Viewport.SCALING_3D_MODE_BILINEAR, 1.]],
	fast = [[Viewport.MSAA_DISABLED, Viewport.SCREEN_SPACE_AA_DISABLED, Viewport.SCALING_3D_MODE_FSR2, .67], [Viewport.MSAA_2X, Viewport.SCREEN_SPACE_AA_SMAA, Viewport.SCALING_3D_MODE_BILINEAR, 1.]],          # FSR2 loses the glass (transparency) of the rooms
	fine = [[Viewport.MSAA_4X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, .85], [Viewport.MSAA_4X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, .75]],
	mobile = [[Viewport.MSAA_2X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, .7], [Viewport.MSAA_2X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, .6]],
	light = [[Viewport.MSAA_2X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, .6], [Viewport.MSAA_4X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, .6]],
	saver = [[Viewport.MSAA_2X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, .55], [Viewport.MSAA_2X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, .5]]}
const PC := [["high", "높음"], ["normal", "보통"], ["fast", "성능"], ["light", "가볍게"]]          # light: for graphics built into the processor (Ryzen 5500U, Vega 7)
const HAND := [["fine", "선명하게"], ["mobile", "보통"], ["light", "가볍게"], ["saver", "절전"]]          # light: made for a Galaxy Tab S9 FE
const FILE := "user://settings.cfg"
static var level := ""; static var touch := false; static var lean := false; static var ease := 1.; static var slow_t := 0.; static var good_t := 0.

static func choices() -> Array: return HAND if touch else PC
static func start() -> void:                         ## on a phone or tablet, or with --touch to try that screen on a computer
	touch = OS.has_feature("mobile") or OS.get_cmdline_user_args().has("--touch"); level = ""; ease = 1.; trim = 0; stuck = 0.; tried = 0.
	var c := ConfigFile.new()
	if OS.get_cmdline_user_args().is_empty() and c.load(FILE) == OK: level = str(c.get_value("picture", "touch" if touch else "pc", "")); show_speed = c.get_value("picture", "speed", false)
	if OS.get_environment("SHIP_GFX"): level = OS.get_environment("SHIP_GFX")
	if not choices().any(func(x): return x[0] == level): level = ("light" if modest() else "mobile") if touch else "light" if RenderingServer.get_video_adapter_type() == RenderingDevice.DEVICE_TYPE_INTEGRATED_GPU else "high"
	lean = touch or level == "light"          # a machine that has to be spared: smaller pictures, fewer sparks, as many points as it keeps up with
static func modest() -> bool:                         ## everything that is not known to be a strong graphics chip (Tab S9 FE: Mali-G68, Tab S10 FE: Xclipse 540)
	var r := RegEx.create_from_string("Immortalis|Mali-G(71[05]|72|[89]\\d)|Adreno.*\\b(7[3-9]\\d|8\\d\\d)\\b|Xclipse 9|Apple|NVIDIA|Radeon|GeForce"); return r.search(RenderingServer.get_video_adapter_name()) == null
const LITE := ["ship", "ship_hurt", "ship_whole", "interior", "interior_whole", "room", "room_sign", "planet", "planet_made", "hole", "burst"]
static var shaders := {}; static var lite := false
static func _lite(on: bool) -> void:                 ## the same surfaces with fewer pictures read for each point; every material follows by itself
	if on == lite and shaders.size(): return
	lite = on; if (load("res://shaders/ship.gdshader") as Shader).code.begins_with("#define LITE"): return          # the Android package holds only these, compiled beforehand
	for n in LITE:
		var s: Shader = load("res://shaders/%s.gdshader" % n)
		if not shaders.has(n): shaders[n] = [s, s.code]
		s.code = "#define LITE\n" + str(shaders[n][1]).replace('#include "', '#include "res://shaders/') if on else shaders[n][1]
static func light() -> bool: return level in ["light", "saver"]
static func zoom_mode(n: int) -> int:                ## the target picture: every second frame is enough on a tablet
	return SubViewport.UPDATE_ALWAYS if not light() else SubViewport.UPDATE_ONCE if n % 2 == 0 else SubViewport.UPDATE_DISABLED
static func mirror(n: int) -> int:                  ## the one real mirror draws the room a second time: not at all on a spared tablet (it then shows what the reflection probe knows), every second frame on other spared machines
	return SubViewport.UPDATE_DISABLED if touch and light() else SubViewport.UPDATE_ALWAYS if not lean else SubViewport.UPDATE_ONCE if n % 2 == 0 else SubViewport.UPDATE_DISABLED
static func speedo(on: bool) -> void:                 ## the numbers at the top of the screen
	show_speed = on; speed = ""; if OS.get_cmdline_user_args().size(): return
	var c := ConfigFile.new(); c.load(FILE); c.set_value("picture", "speed", on); c.save(FILE)
static func keep(l: String) -> void:
	level = l; lean = touch or l == "light"; ease = 1.; trim = 0; stuck = 0.; tried = 0.; if not OS.get_cmdline_user_args().is_empty(): return          # tests leave the player's choice alone
	var c := ConfigFile.new(); c.load(FILE); c.set_value("picture", "touch" if touch else "pc", l); c.save(FILE)

## A handheld draws as many points as it can keep up with, however many its screen has: PIXELS to begin with, then less or more (ease).
const PIXELS := {fine = 3.2e6, mobile = 1.7e6, light = 1.05e6, saver = .7e6}
static var frozen := false; static var trim := 0; static var t_ := 0.; static var n_ := 0; static var sum_ := 0.; static var gpu_ := 0.; static var hold_ := 0.; static var show_speed := false; static var speed := ""
static func size_k(v: Viewport, k: float) -> float:
	var s := Vector2(v.size) if not v is Window else Vector2((v as Window).size); return minf(k, sqrt(PIXELS.get(level, 1e9) / maxf(1., s.x * s.y))) if lean else k
static func rate() -> int:                            ## a whole part of what the screen shows in a second, so that every picture stays up equally long
	if Opt.v.cap: return Opt.v.cap
	if not lean: return 0
	var hz := DisplayServer.screen_get_refresh_rate(); hz = 60. if hz < 30. else hz; var want: float = {saver = 30., light = 45.}.get(level, 60.) if touch else 60.; var d := maxi(1, roundi(hz / want)) + (1 if touch and trim > 1 and hz / want > .7 else 0)
	return maxi(24, roundi(hz / d))
static func weak() -> bool: return RenderingServer.get_video_adapter_type() == RenderingDevice.DEVICE_TYPE_INTEGRATED_GPU
static func _put(v: Viewport, q: Array, k := 1.) -> void:
	if level == "fast" and weak() and q[2] != Viewport.SCALING_3D_MODE_FSR2: q = [Viewport.MSAA_2X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, .75]          # there the full size costs 4 ms more
	q = Opt.aa(q)
	if q[2] == Viewport.SCALING_3D_MODE_FSR2 and weak(): q = [Viewport.MSAA_2X, Viewport.SCREEN_SPACE_AA_FXAA, Viewport.SCALING_3D_MODE_BILINEAR, q[3]]          # there FSR2 alone takes 11 ms, more than it saves
	v.msaa_3d = q[0] if touch or not light() or Opt.v.aa else mini(q[0], Viewport.MSAA_2X); v.screen_space_aa = q[1]; v.scaling_3d_mode = q[2]; v.scaling_3d_scale = clampf(size_k(v, q[3]) * k, .3, 1.) if lean else q[3]
	v.anisotropic_filtering_level = Viewport.ANISOTROPY_2X if light() else Viewport.ANISOTROPY_4X if lean or weak() else Viewport.ANISOTROPY_16X          # floors and ceilings are seen at a flat angle
	if Opt.v.scale > 0. and not touch: v.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR if q[2] != Viewport.SCALING_3D_MODE_FSR2 or Opt.v.scale >= 1. else q[2]; v.scaling_3d_scale = Opt.v.scale
static func room(s: Vector2i) -> Vector2i:            ## the rooms are drawn at their own size and stretched once, not blown up to the whole screen first
	if not lean: return s
	if Opt.v.scale > 0. and not touch: return Vector2i(Vector2(s) * Opt.v.scale)
	var q: Array = LEVEL[level][1]; var k := clampf(minf(q[3], sqrt(PIXELS.get(level, 1e9) * 1.25 / maxf(1., float(s.x) * s.y))) * maxf(ease, .75), .3, 1.); return Vector2i(maxi(16, int(s.x * k)), maxi(16, int(s.y * k)))
static func reach() -> float: return .5 if light() else 1.          ## how far shadows are drawn
static func apply(main: Node3D) -> void:
	var q: Array = LEVEL[level]; var root: Viewport = main.get_viewport(); var in_: bool = main.inside.on
	_put(root, q[1] if in_ else q[0], ease * (.75 if in_ else 1.)); _put(main.inside.vp, q[1], ease)          # inside, the ship outside is only seen through the windows
	if lean: main.inside.vp.scaling_3d_scale = 1.; main.inside.vp.mesh_lod_threshold = 3. if light() else 1.5
	if lean: var sq := RenderingServer.SHADOW_QUALITY_SOFT_VERY_LOW if light() else RenderingServer.SHADOW_QUALITY_SOFT_LOW; RenderingServer.directional_soft_shadow_filter_set_quality(sq); RenderingServer.positional_soft_shadow_filter_set_quality(sq)
	main.zoom.msaa_3d = Viewport.MSAA_2X if lean else Viewport.MSAA_4X; _lite(light() or level == "mobile")
	main.sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if light() else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; main.sun.directional_shadow_split_1 = .22 if light() else .08; main.sun.directional_shadow_max_distance = 2600 * main.U * reach()
	if light() and in_: main.sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; main.sun.directional_shadow_max_distance = 2600 * main.U * reach() * .22          # through the windows: the deck close by
	var e: Environment = main.env; e.ssao_enabled = not lean and level != "fast"; main.inside.env.ssao_enabled = not lean
	e.glow_enabled = trim < 1; main.inside.env.glow_enabled = trim < 1; RenderingServer.directional_shadow_atlas_set_size((1024 if light() and in_ else 2048) if lean else 4096, true); root.mesh_lod_threshold = 4. if light() else 2. if lean else 1.
	Engine.max_fps = rate(); film(main); mist(main)
	if lean or show_speed: for v in [root, main.inside.vp, main.zoom]: RenderingServer.viewport_set_measure_render_time(v.get_viewport_rid(), true)
static var misty := false                             ## smoke and dust that the light shines through: only at the highest quality and only aboard. The nebula has its own haze; more of it only made the ships pale
static func mist(main: Node3D) -> void:
	misty = Opt.v.mist and level == "high" and not lean and not weak() and RenderingServer.get_current_rendering_method() == "forward_plus"
	var i: Environment = main.inside.env; if not misty: i.volumetric_fog_enabled = false
	i.volumetric_fog_length = 30.; i.volumetric_fog_detail_spread = 1.6; i.volumetric_fog_density = .007; i.volumetric_fog_albedo = Color(.95, .97, 1.); i.volumetric_fog_anisotropy = .45; i.volumetric_fog_ambient_inject = 0.; i.volumetric_fog_gi_inject = 0.; i.volumetric_fog_sky_affect = 1.
	RenderingServer.environment_set_volumetric_fog_volume_size(96, 96); RenderingServer.environment_set_volumetric_fog_filter_active(true)
static func film(main: Node3D) -> void:               ## motion blur: only where there is time to spare, and only for the picture outside
	var on: bool = Opt.v.blur > .01 and not lean and not weak() and RenderingServer.get_current_rendering_method() == "forward_plus" and not main.inside.on
	if on and not main.blur: main.blur = Blur.new(); var c := Compositor.new(); c.compositor_effects = [main.blur]; main.film_ = c
	main.cam.compositor = main.film_ if on else null; if main.blur: main.blur.enabled = on
static func watch(main: Node3D, dt: float) -> void:  ## twice a second: are the pictures late, and is it the drawing that is late?
	if frozen: return          # tests compare pictures
	if not lean and not show_speed: return
	t_ += dt; n_ += 1; sum_ += dt; hold_ = maxf(0, hold_ - dt)
	for v in [main.get_viewport(), main.inside.vp, main.zoom]: if v is Window or v.render_target_update_mode != SubViewport.UPDATE_DISABLED: gpu_ += RenderingServer.viewport_get_measured_render_time_gpu(v.get_viewport_rid())
	if t_ < .5: return
	var ms := sum_ / n_ * 1000.; var g := gpu_ / n_; var goal := 1000. / maxf(1., Engine.max_fps if Engine.max_fps else 60); t_ = 0; n_ = 0; sum_ = 0; gpu_ = 0
	if show_speed:
		var r := main.inside.vp if main.inside.on else main.get_viewport() as Viewport; var s := Vector2((r as Window).size if r is Window else r.size) * r.scaling_3d_scale
		if main.inside.on: s = Vector2(main.inside.vp.size) * main.inside.vp.scaling_3d_scale
		speed = "%d fps%s   그림 %.1f ms   계산 %.1f ms   %d×%d   %s%s   %s" % [roundi(1000. / ms), " (목표 %d)" % Engine.max_fps if Engine.max_fps else "", g, Performance.get_monitor(Performance.TIME_PROCESS) * 1000., s.x, s.y, choices().filter(func(x): return x[0] == level)[0][1], "" if trim == 0 else " -%d" % trim, RenderingServer.get_video_adapter_name()]
	if not lean or Opt.v.scale > 0. and not touch: return
	if OS.get_cmdline_user_args().has("--fixed") or level == "fine": return
	if futile(ms): apply(main)
	last_ms = ms; var d := step(ms, g, goal); if d != 0: _change(main, d)
static var last_ms := 0.; static var tried := 0.; static var stuck := 0.          # how slow it was before the picture was made smaller; for how long that is known not to help
static func futile(ms: float) -> bool:                ## fewer points and still as slow: something else holds it up, so give the points back
	stuck = maxf(0., stuck - .5)
	if tried <= 0. or hold_ > 0.: return false
	var was := tried; tried = 0.; if ms < was * .94: return false
	ease = minf(1.3, ease / .86); stuck = 40. if touch else 6.; return true          # a battle grows heavier by itself: on a computer, soon try again
static func step(ms: float, g: float, goal: float) -> int:          ## -1: fewer points, 1: more, 0: as it is
	if ms > goal * 1.12 and (g <= 0. or g > ms * .55): slow_t += .5; good_t = 0.          # a slow processor is not helped by fewer points
	elif ms < goal * 1.05: slow_t = 0.; good_t = good_t + .5 if g < goal * .55 else 0.
	else: slow_t = 0.
	if slow_t >= 1. and hold_ <= 0.: return -1
	return 1 if good_t >= 12. and hold_ <= 0. and (trim > 0 or ease < 1.3) else 0
static func _change(main: Node3D, d: int) -> void:
	slow_t = 0.; good_t = 0.; hold_ = 1.5 if d < 0 else 6.
	if d < 0:
		if ease > .76 and stuck <= 0.: ease *= .86; tried = maxf(.1, last_ms)
		elif trim < 2: trim += 1
		elif ease > (.66 if touch else .5) and stuck <= 0.: ease *= .86; tried = maxf(.1, last_ms)
		else: return
	elif trim > 0: trim -= 1
	else: ease = minf(1.3, ease * 1.08)
	apply(main)
