class_name Interior extends Node
## The inside of our own ship: bridge and reactor hall; the passages and rooms round them are in decks.gd. It has a world of its own, drawn over the battle with holes where the windows are,
## so what the crew sees through the glass is the real fight from the real place on the hull. Lamps, screens and the core follow the ship's state.
const ROOMS := ["bridge", "reactor"]
## which plan a kind of ship has (ship/deck_plan.py, ship/plan_ca.py, plan_dd.py, plan_sn.py, plan_cv.py). "": the big one, whose bridge and reactor hall are built here; elsewhere they are rooms like the others, in decks.gd
const PLANS := {0: "_ca", 2: "_dd", 3: "_sn", 4: "_cv", 5: "_dd", 6: "_dd", 7: "_ca", 8: "_dd", 9: "_ca", 10: "_dd", 11: "_dd", 12: "_dd", 13: "_dd", 14: "_ca", 15: "_dd", 16: "_ca", 17: "_ca", 18: "_dd", 19: "_ca", 20: "_sn", 21: "_cv", 22: "_cv", 23: "_cv", 24: "_sn", 25: "_cv", 26: "_sn", 27: "_dd", 28: "_sn", 29: "_cv"}; var plan := ""; var halls: Array = ROOMS; var core := Vector3.ZERO
const Wreck := preload("res://wreck.gd"); var wreck: Node3D; const Wc := preload("res://wc.gd"); var wc: Node3D; var decks: Decks; var hurt := 0.; var alarm := false; var pmat: ShaderMaterial; var words := ""; var words_t := 0.; var stand := EYE
const GLASS := ["bridge", "captain", "astronomy", "dome", "airlock", "wc5", "bridge_dd", "bridge_ca", "bridge_sn"]          ## from here one sees out
const EYE := 1.66; const SIT := 1.20; const FOV := 68.
static var kit := {}                                                # meshes, anchors: loaded once
var main: Node3D; var on := false; var seated := true; var pos := Vector3.ZERO; var vel := Vector3.ZERO; var yaw := 0.; var pitch := 0.; var bob := 0.; var step_d := 0.; var seat_k := 1.
var vp := SubViewport.new(); var cam := Camera3D.new(); var layer := CanvasLayer.new(); var over := Overlay.new(); var pic := TextureRect.new(); var env := Environment.new(); var sun := DirectionalLight3D.new(); var flash := OmniLight3D.new(); var core_l := OmniLight3D.new()
var A := {}; var doors: Array = []; var rings: Array = []; var mats: Array = []; var probes: Array = []; var strobes: Array = []; var steam: Array = []; var sparks: Array = []; var panels := Panels.new(); var pvp := SubViewport.new(); var holo: Node3D; var own: MeshInstance3D; var dots := MultiMesh.new(); var lines := ImmediateMesh.new(); var hum := AudioStreamPlayer.new(); var hum2 := AudioStreamPlayer.new()
var white := 1.; var red := 0.; var glow := 1.; var glitch := 0.; var jolt := 0.; var t := 0.; var tick := 0.; var was_shake := 0.; var eye_ship := Vector3.ZERO; var spin := 0.; var ring_v := .6; var floors: Array = []; var blocks: Array = []; var posts: Array = []; var chair := Vector3.ZERO; var made := false

static var known := false
static func globals() -> void:
	if known: return
	known = true
	for k in [["in_white", RenderingServer.GLOBAL_VAR_TYPE_VEC4, Vector4(1, .9, .78, 1)], ["in_red", RenderingServer.GLOBAL_VAR_TYPE_VEC4, Vector4(1, .1, .05, 0)], ["in_glow", RenderingServer.GLOBAL_VAR_TYPE_VEC4, Vector4(.3, .75, 1, 1)], ["in_core", RenderingServer.GLOBAL_VAR_TYPE_VEC4, Vector4(.35, .6, 1, 1)], ["in_glitch", RenderingServer.GLOBAL_VAR_TYPE_FLOAT, 0.], ["in_hurt", RenderingServer.GLOBAL_VAR_TYPE_FLOAT, 0.]]:
		RenderingServer.global_shader_parameter_add(k[0], k[1], k[2])

static var solid := {}                                                ## things one would walk through although one sees them, found by tests/walls.gd and turned into obstacles by ship/room_solid.py
static func anchors(r: String) -> Dictionary:
	if solid.is_empty() and not OS.has_environment("NOSOLID") and FileAccess.file_exists("res://models/solid.json"): solid = JSON.parse_string(FileAccess.get_file_as_string("res://models/solid.json"))
	var a: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://models/interior_%s.json" % r)); if a.has("blocks"): a.blocks.append_array(solid.get(r, []))
	return a
var torn := false
func _torn(on: bool) -> void:                        ## only a damaged room needs the material that can be torn open
	if on == torn: return
	torn = on; for m in mats: m.shader = load("res://shaders/interior%s.gdshader" % ("" if on else "_whole"))
static func probe_at(at: Vector3, size: Vector3) -> ReflectionProbe:
	var p := ReflectionProbe.new(); p.position = at; p.size = size; p.interior = true; p.box_projection = true; p.enable_shadows = false; p.max_distance = 60; p.ambient_mode = ReflectionProbe.AMBIENT_COLOR; p.ambient_color = Color.BLACK; p.ambient_color_energy = 0.; p.update_mode = ReflectionProbe.UPDATE_ONCE; return p
static func v3(a) -> Vector3: return Vector3(a[0], a[1], a[2])

func _ready() -> void:
	layer.layer = 2; layer.visible = false; add_child(layer)
	vp.own_world_3d = true; vp.audio_listener_enable_3d = true; vp.transparent_bg = true; vp.msaa_3d = Viewport.MSAA_4X; vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA; vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; vp.positional_shadow_atlas_size = 2048; add_child(vp)
	pic.texture = vp.get_texture(); pic.mouse_filter = Control.MOUSE_FILTER_IGNORE; pic.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); pic.material = Opt.sharpen(); layer.add_child(pic); over.inside = self; layer.add_child(over)
	for p in [hum, hum2]: add_child(p)

# ------------------------------------------------------------------ building it, the first time someone goes in
var hulk := {}; var port := {}; var visit: Node3D                    # not our ship but a dead one we went over to: {i, k, left, n}, or the station where we lie: {hb, n}
func away() -> bool: return hulk.size() > 0 or port.size() > 0
func wanted() -> String: return PLANS.get(int(hulk.k), "") if hulk else "_st" if port else PLANS.get(main.net.kind(int(main.st.me.c)), "")
func _build() -> void:
	made = true; plan = wanted(); decks = Decks.new(); decks.read(plan); var holo_at: Vector3; var holo_k := 1.; if plan: halls = []
	for r in halls + (["wc"] if halls else []):                    # where one can walk
		var a := anchors(r); A[r] = a
		for f in a.floors: floors.append(f)
		for b in a.blocks: blocks.append(b)
		for p in a.posts: posts.append(p)
	if halls: chair = v3(A.bridge.chair); core = v3(A.reactor.core); holo_at = v3(A.bridge.holo) + Vector3(0, -.2, 0)
	else: var a := anchors(decks.D.bridge); var T: Transform3D = decks.R[decks.D.bridge].T; chair = T * v3(a.chair); holo_at = T * v3(a.holo); holo_k = a.holo_k; core = decks.R[decks.D.reactor].T * v3(anchors(decks.D.reactor).core)
	pos = chair; var ta := load("res://textures/detail.png"); var tn := load("res://textures/panel.png"); var sh := load("res://shaders/interior_whole.gdshader")
	var mat := func(room: String) -> ShaderMaterial:
		var m := ShaderMaterial.new(); mats.append(m); m.shader = sh; m.set_shader_parameter("tex_a", ta); m.set_shader_parameter("tex_n", tn); m.set_shader_parameter("core_room", 1. if room == "reactor" else 0.)
		if A.has(room): m.set_shader_parameter("tex_l", load(Room.light(room))); m.set_shader_parameter("scale", v3(A[room].scale)); Wreck.holes_for(m)
		else: m.set_shader_parameter("baked", false)
		return m
	for r in halls:
		var s: Node = load("res://models/interior_%s.glb" % r).instantiate(); var mi: MeshInstance3D = s.find_children("*", "MeshInstance3D", true, false)[0]; var n := MeshInstance3D.new(); n.mesh = mi.mesh; n.material_override = mat.call(r); s.free(); vp.add_child(n); room_m[r] = n
	for r in halls: var n := MeshInstance3D.new(); n.mesh = load("res://models/interior_frame_%s.res" % r); n.material_override = room_m[r].material_override; n.visible = false; vp.add_child(n); frame_m[r] = n          # tools/door_frames.gd
	var ps: Node = load("res://models/interior_parts.glb").instantiate(); var leaf: Mesh; var ring: Mesh
	for m in ps.find_children("*", "MeshInstance3D", true, false):
		if "Leaf" in String(m.name): leaf = m.mesh
		else: ring = m.mesh
	ps.free(); pmat = mat.call("parts")
	for r in halls:
		for d in A[r].doors:
			var L := []
			for k in 2: var n := MeshInstance3D.new(); n.mesh = leaf; n.material_override = pmat; n.rotation.y = PI * k; n.position = Vector3(d[0], 0, 0); vp.add_child(n); L.append(n)
			doors.append({x = d[0], open = 0., L = L, want = false})
	var dark := StandardMaterial3D.new(); dark.albedo_color = Color(.05, .055, .06); dark.roughness = .8; dark.metallic = .3
	for d in doors: for q in [[Vector3(0, 1.6, 2.5), Vector3(.1, 5.4, 2.)], [Vector3(0, 1.6, -2.5), Vector3(.1, 5.4, 2.)], [Vector3(0, 3.55, 0), Vector3(.1, 1.5, 3.2)], [Vector3(0, -.6, 0), Vector3(.1, 1., 3.2)]]: var n := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = q[1] - Vector3(0, 0, .56) * float(d == doors[0] and q[0].z != 0); n.mesh = bm; n.material_override = dark; n.position = q[0] + Vector3(d.x, 0, -.28 * signf(q[0].z) * float(d == doors[0])); vp.add_child(n)          # closes the wall round the door: space showed through the gaps beside the surround
	var cr: ShaderMaterial = pmat.duplicate(); cr.set_shader_parameter("core_room", 1.)
	for k in 3 if halls else 0: var n := MeshInstance3D.new(); n.mesh = ring; n.material_override = cr; n.scale = Vector3.ONE * [2.75, 2.2, 2.75][k]; n.position = core + Vector3(0, [-2.6, .5, 3.4][k], 0); vp.add_child(n); rings.append(n)
	# light that moves: the sun through the glass, gunfire, the core, turning red lamps
	env.background_mode = Environment.BG_CLEAR_COLOR; env.background_color = Color.BLACK; env.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED; env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED; env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = 1.25; env.glow_enabled = true; env.glow_intensity = .6; env.glow_hdr_threshold = 1.; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE; env.adjustment_enabled = true; env.adjustment_contrast = 1.06; env.adjustment_saturation = 1.08
	env.ssao_enabled = not Gfx.lean; env.ssao_radius = .6; env.ssao_intensity = 1.6; env.ssr_enabled = false          # with it the engine drops what the reflection probes know, and everything that shines goes black
	cam.environment = env; cam.near = .06; cam.far = 160.; cam.fov = FOV; vp.add_child(cam); cam.current = true
	sun.light_energy = 2.1; sun.light_color = Color(1, .95, .87); sun.shadow_enabled = true; sun.directional_shadow_max_distance = 45; sun.shadow_bias = .09; sun.shadow_normal_bias = 3.4; sun.shadow_blur = 1.6; sun.light_angular_distance = .4; vp.add_child(sun)
	if Gfx.lean: sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; sun.directional_shadow_max_distance = 30; sun.light_energy = 1.5; sun.light_specular = .35          # thin bars in full sun break up into dots otherwise
	var hs := SphereMesh.new(); hs.radius = 60.; hs.height = 120.; hs.radial_segments = 16; hs.rings = 8; haze.mesh = hs; haze.material_override = ShaderMaterial.new(); haze.material_override.shader = load("res://shaders/haze.gdshader"); dust.size = Vector3(20.4, 6., 18.2); dust.position = Vector3(8.6, 1.9, 0); var fm := FogMaterial.new(); fm.density = .0055; fm.albedo = Color(.95, .97, 1.); fm.edge_fade = .06; dust.material = fm; dust.visible = false; vp.add_child(dust); haze.visible = false; haze.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; vp.add_child(haze)
	flash.position = Vector3(23, 2.5, 0); flash.omni_range = 34; flash.omni_attenuation = .7; flash.shadow_enabled = not Gfx.lean; vp.add_child(flash)
	core_l.position = core; core_l.omni_range = 17 if halls else 8 if plan == "_dd" else 12; core_l.omni_attenuation = .8; core_l.light_specular = 1.4 if halls else .3; vp.add_child(core_l)
	for r in halls + (["wc"] if halls else []):
		for b in A[r].beacons: var s := SpotLight3D.new(); s.position = v3(b) - Vector3(0, .1, 0); s.spot_range = 13 if r in ["bridge", "reactor"] else 7; s.spot_angle = 34; s.light_color = Color(1, .09, .04); s.light_energy = 0; s.light_volumetric_fog_energy = 2.6; s.shadow_enabled = false; s.set_meta("p", b[0] * .7 + b[2]); s.set_meta("wc", r == "wc"); vp.add_child(s); strobes.append(s)
	for q in [[Vector3(9.6, 1.9, 0), Vector3(21.5, 6.2, 18.6)], [Vector3(-54, .5, 0), Vector3(28, 24, 28)], [Vector3(-2.45, 1.3, 12.), Vector3(11.4, 2.62, 5.3)], [Vector3(-9.45, 1.25, 7.85), Vector3(2.2, 2.52, 10.8)]] if halls else []:
		var p := probe_at(q[0], q[1])
		if q[0].x < -50: p.origin_offset = Vector3(7.2, 1.2, 0)
		if q[0].z > 9: p.origin_offset = Vector3(0, .2, -.7); p.cull_mask = 0xFFFFF ^ Wc.BODY
		vp.add_child(p); probes.append(p)
	# displays
	pvp.size = Vector2i(1280, 1280); pvp.disable_3d = true; pvp.render_target_update_mode = SubViewport.UPDATE_DISABLED; pvp.transparent_bg = false; add_child(pvp); panels.main = main; panels.size = Vector2(1280, 1280); pvp.add_child(panels)
	sm = ShaderMaterial.new(); sm.shader = load("res://shaders/screen.gdshader"); em = sm.duplicate(); sm.set_shader_parameter("tex", pvp.get_texture()); em.set_shader_parameter("tex", main.zoom.get_texture())
	for r in halls: for q in A[r].screens: shows.append([screen(q, vp), r])
	# the plot over the table
	holo = Node3D.new(); holo.position = holo_at; holo.scale = Vector3.ONE * holo_k; holo.rotation.z = -.16; vp.add_child(holo); own = ShipView.holo(main.net.kind(int(main.st.me.c)), Color(.25, .7, 1, .55)); own.scale = Vector3.ONE * (.62 / ShipView.LEN[main.net.kind(int(main.st.me.c))]); own.material_override = ShipView.mats.holo.duplicate(); own.material_override.set_shader_parameter("pitch", [10., 260., 6., 23., 48., 3.6, 5., 9.3, 6.6, 8., 5.3, 4.3, 6.6, 5.6, 8.6, 3., 9.3, 10.6, 7.6, 10.3, 21., 17., 30., 23., 36., 56., 50., 2.4, 31., 52.][main.net.kind(int(main.st.me.c))]); holo.add_child(own)
	var lm := StandardMaterial3D.new(); lm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; lm.vertex_color_use_as_albedo = true; lm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; lm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; lm.cull_mode = BaseMaterial3D.CULL_DISABLED
	var li := MeshInstance3D.new(); li.mesh = lines; li.material_override = lm; holo.add_child(li); var sp := SphereMesh.new(); sp.radius = 1.; sp.height = 2.; sp.radial_segments = 8; sp.rings = 4; dots.transform_format = MultiMesh.TRANSFORM_3D; dots.use_colors = true; dots.mesh = sp; dots.instance_count = 220; dots.visible_instance_count = 0; var di := MultiMeshInstance3D.new(); di.multimesh = dots; di.material_override = lm; di.custom_aabb = AABB(Vector3(-2, -2, -2), Vector3(4, 4, 4)); holo.add_child(di)
	for r in halls:
		for v in A[r].vents: steam.append(_puff(v3(v), Color(.75, .78, .8, .16), 26, 1.6, Vector3(0, -1, 0), 1.6, .5, false))
	for v in [Vector3(8, 4.4, 3), Vector3(5, 4.4, -4), Vector3(13, 4.5, -2), Vector3(-9, 2.7, .5), Vector3(-26, 2.7, -.5), Vector3(-47, 7, 5), Vector3(-58, 7, -5)] if halls else decks.sparks_at(): sparks.append(_puff(v, Color(1, .62, .25, 1), 60, .9, Vector3(0, -1, 0), 4.2, .016, true))
	wreck = Wreck.new(); vp.add_child(wreck); wreck.setup(self, pmat); if halls: wc = Wc.new(); vp.add_child(wc); wc.setup(self)
	vp.add_child(decks); decks.setup(self); map = DeckMap.new(); layer.add_child(map); map.setup(self); sun.light_cull_mask = 1; flash.light_cull_mask = 1; core_l.light_cull_mask = 1 if halls else Room.LAY
	if plan: var r: Dictionary = decks.R[decks.D.bridge]; flash.position = r.T * Vector3(0, 2.5, r.box[3] + 3.)          # outside the bow window
	if away(): visit = Hulk.new() if hulk else Harbour.new(); vp.add_child(visit); visit.setup(self)
	main.sfx.own("step", .16, func(q, n): return (sin(TAU * 92 * q) * .5 + sin(TAU * 410 * q) * .12 + n * .25) * exp(-q * 34), .3); main.sfx.own("door", .6, func(q, n): return (n * .3 * sin(PI * minf(1, q / .5)) + sin(TAU * (60 * q + 50 * q * q)) * .2 * exp(-q * 4)) + sin(TAU * 74 * q) * exp(-absf(q - .5) * 40) * .4, .2); main.sfx.own("hiss", 1.4, func(q, n): return n * .5 * sin(PI * q / 1.4), .6)
	hum.bus = "Hum"; hum2.bus = "Hum"
	hum.stream = main.sfx.loop("l_hum", func(q, n): return sin(TAU * 50 * q) * .22 + sin(TAU * 100 * q) * .08 + sin(TAU * 27 * q) * .2 + n * .06, .2); hum2.stream = main.sfx.loop("l_core", func(q, n): return (sin(TAU * 41 * q) * .4 + sin(TAU * 82 * q) * .2 + sin(TAU * 123 * q) * .13) * (.8 + .2 * sin(TAU * 3 * q)) + n * .07, .3)

var sm: ShaderMaterial; var em: ShaderMaterial; var screen_n := 0
func screen(s: Dictionary, into: Node) -> MeshInstance3D:
	var q := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(s.w, s.h); q.mesh = qm; var n := v3(s.n); var u := v3(s.u); q.transform = Transform3D(Basis(u.cross(n).normalized(), u, n), v3(s.p)); q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; screen_n += 1
	var g := Panels.rect(s.k if s.k == "eye" or Panels.AT.has(s.k) or s.k == "banner" else "sys"); var asp: float = s.w / s.h; var e := Vector4(0, .5 - .5 / asp, 1, 1. / asp); q.material_override = em if s.k == "eye" and see else sm; q.set_instance_shader_parameter("seed", screen_n * 3.7); into.add_child(q)
	if s.k == "eye": q.set_instance_shader_parameter("region", e if see else Vector4(.5, 0, .5, 360. / 1280.)); q.set_instance_shader_parameter("px", 250.); eyes.append([q, em, sm, e])
	else: q.set_instance_shader_parameter("region", Vector4(g.position.x, g.position.y, g.size.x, g.size.y) / 1280.); q.set_instance_shader_parameter("px", g.size.y)
	return q
func unscreen(q: MeshInstance3D) -> void: eyes = eyes.filter(func(e): return e[0] != q)
func say(s: String) -> void: words = s; words_t = 2.6
func _puff(at: Vector3, c: Color, n: int, life: float, dir: Vector3, v: float, sz: float, spark: bool) -> GPUParticles3D:
	var p := GPUParticles3D.new(); p.position = at; p.amount = n; p.lifetime = life; p.emitting = false; p.local_coords = false; p.visibility_aabb = AABB(Vector3(-5, -14, -5), Vector3(10, 18, 10)); var m := ParticleProcessMaterial.new(); m.direction = dir; m.spread = 70 if spark else 22; m.initial_velocity_min = v * .3; m.initial_velocity_max = v; m.gravity = Vector3(0, -9, 0) if spark else Vector3(0, .5, 0); m.scale_min = .5; m.scale_max = 1.3; m.damping_min = 0. if spark else .8; m.damping_max = m.damping_min
	var g := Gradient.new(); g.colors = PackedColorArray([Color(c, 0 if not spark else 1.), c, Color(c, 0)]); g.offsets = PackedFloat32Array([0, .15, 1]); var gt := GradientTexture1D.new(); gt.gradient = g; m.color_ramp = gt
	if not spark: var cv := Curve.new(); cv.add_point(Vector2(0, .25)); cv.add_point(Vector2(1, 1)); var ct := CurveTexture.new(); ct.curve = cv; m.scale_curve = ct
	p.process_material = m; var q := QuadMesh.new(); q.size = Vector2(sz, sz * (5. if spark else 2.)); var s := StandardMaterial3D.new(); s.vertex_color_use_as_albedo = true; s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; s.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	if spark: p.one_shot = true; p.explosiveness = .8; p.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Y_TO_VELOCITY; s.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED; s.cull_mode = BaseMaterial3D.CULL_DISABLED; s.albedo_color = Color(5, 5, 5)
	else: var r := Gradient.new(); r.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0)]); var rt := GradientTexture2D.new(); rt.gradient = r; rt.fill = GradientTexture2D.FILL_RADIAL; rt.fill_from = Vector2(.5, .5); rt.fill_to = Vector2(.5, 0); s.albedo_texture = rt; s.proximity_fade_enabled = true; s.proximity_fade_distance = .3; q.size = Vector2(sz * 2, sz * 2)
	q.material = s; p.draw_pass_1 = q; vp.add_child(p); return p

# ------------------------------------------------------------------ going in and out
func prepare() -> void: if not made: _build(); decks._new(visit.door, decks.R[visit.door].T)          ## everything one needs at the first step, before one takes it
func toggle() -> void:
	if main.ferry: main.ferry.done(); return
	if on: leave()
	elif main.st.size() and main.st.me.alive and main.ships.has(main.my_id): enter()

func enter() -> void:
	if made and wanted() != plan: main.renew(); return          # another ship since: other rooms
	if not made: _build()
	if away(): visit.entry()
	else: decks.home()
	in_t = 0.; main.xo_inside(true); on = true; seated = not away(); seat_k = float(seated); vel = Vector3.ZERO; if seated: pos = chair
	var l: Vector3 = main.st.me.rot.inverse() * main.fwd(); yaw = atan2(-l.z, l.x) if absf(atan2(-l.z, l.x)) < 1.2 else 0.; pitch = clampf(asin(clampf(l.y, -1, 1)), -.5, .5); eye_ship = _eye_on_hull(); layer.visible = true; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; main.hud.set_inside(true); main.loose = false; main.mouse(); Gfx.apply(main); hum.play(); hum2.play(); main.sfx.play("door"); main.cam.near = .5 if main.U < 2 else 3.

var catch_n := 999; var caught := 0.                                 # how bright the lamps were when the reflections were taken; 0: not taken yet
func _catch(dark: bool, fl: float, cv: float) -> void:                ## what shines shows the rooms: caught once, with every room drawn and the lamps burning; after that only as bright as the lamps are
	catch_n += 1
	if caught == 0. and in_t > .3 and not dark and white > .3 and catch_n > 80: catch_n = 0; caught = white; for p in probes: if p.is_visible_in_tree(): p.position.y += .002
	for p in probes: p.intensity = clampf((white * fl if absf(p.position.x + 54.) > 1. or p.position.z != 0 else cv * .6 + white * .4) / maxf(caught, .3) + .02, .02, 1.3)
func leave() -> void:
	if not on: return
	map.close(); main.xo_inside(false); on = false; layer.visible = false; vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; pvp.render_target_update_mode = SubViewport.UPDATE_DISABLED; main.hud.set_inside(false); main.mouse(); Gfx.apply(main); hum.stop(); hum2.stop(); main.get_viewport().disable_3d = false; main.cam.near = [2., 12., 1.5, 3., 4., 1.2, 1.4, 1.9, 1.6, 1.7, 1.4, 1.3, 1.6, 1.4, 1.7, 1.1, 1.9, 2., 1.6, 2., 2.8, 2.6, 3.4, 3., 3.6, 4.6, 4.4, 1., 3.4, 4.4][main.net.kind(int(main.st.me.c))]; main.sfx.play("door", -4, 1.2)
	if away(): main.net.send("exit"); main.ashore.call_deferred(self)

func _over_there() -> void:                                          ## through the holes and windows of a dead ship one sees what is round her, not round us
	if port: main.cam.position += visit.eye(); return
	if hulk: for k in main.st.trk: if k.i == int(hulk.i) and k.has("pos"): main.cam.position += k.pos; return
func _eye_on_hull() -> Vector3:                                       ## a spot on the upper hull with the forward deck in view
	var v: ShipView = main.ships[main.my_id]; var tops := {}; var hw := maxf(60. if v.big else 6., v.C * .6)
	for i in v.tab.base.size():
		if v.tab.base[i] > 0: var c := v.cell_pos(i); if absf(c.z) < hw: tops[roundi(c.x / v.C)] = maxf(tops.get(roundi(c.x / v.C), -1e9), c.y)
	var x := roundi([25., 2600., -8., 112., 380., 8., 30., 84., 10., 60., 10., 10., 30., 10., 60., 20., 60., 40., 20., 60., -34., -34., -250., -28., -30., -20., -200., 13., -90., -230.][v.kind] / v.C); var bow: int = tops.keys().max(); var L := []; for k in range(x, bow + 1): if tops.has(k): L.append(tops[k])
	L.sort(); var deck: float = L[L.size() / 2]                         # the usual height of the deck ahead; stand behind it, clear of towers
	if v.big: deck = maxf(tops.get(x, deck), tops.get(x + 1, deck))        # right behind the second battery, looking up at it
	else:
		while x < bow and tops.get(x, 1e9) > deck: x += 1
	return Vector3(x * v.C, deck + v.C * .5 + [3.5, -24., 2.5, 18., 22., 1.6, 2.2, 3.5, 2.6, 2.4, 1.8, 2., 2.6, 2.2, 2.8, 1.3, 3., 3.8, 2.6, 3., 7., 6., 9., 7., 11., 16., 14., 1.1, 9., 14.][v.kind], 0)

func input(e: InputEvent) -> bool:                                    ## true: handled here
	if not on: return false
	if map.input(e): return true
	if map.on: return false
	if e is InputEventMouseMotion:
		if main.grip or e.button_mask & (MOUSE_BUTTON_MASK_LEFT | MOUSE_BUTTON_MASK_RIGHT): turn(e.relative)
		return true
	if e is InputEventMouseButton: return e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]
	if e is InputEventKey and e.pressed and not e.echo:
		if e.physical_keycode == KEY_SPACE:
			if not seated and hop == 0. and decks.place != "duct" and main.st.me.alive: hop_v = 2.7; hop = .001
			return true
		if decks.lifts.has(decks.place) and e.keycode >= KEY_1 and e.keycode <= KEY_5: decks.ride(5 - (e.keycode - KEY_0)); return true
		if not seated and e.physical_keycode >= KEY_1 and e.physical_keycode <= KEY_3 and decks.orders().size(): decks.order(e.physical_keycode - KEY_1); return true          # what one can order at a breakdown
		if e.physical_keycode == KEY_E and not main.st.me.get("fuse", 0) > 0:
			if seat(): return true
	return false

var hop := 0.; var hop_v := 0.                                       # a jump: how high the feet are, how fast
func turn(d: Vector2) -> void: d *= .0024 * Opt.v.look_in; yaw = wrapf(yaw - d.x, -PI, PI); pitch = clampf(pitch - d.y * (-1. if Opt.v.invert else 1.), -1.45, 1.45)
func seat() -> bool:                                                  ## up from the chair, or back into it
	if seated:
		seated = false; pos = chair + Vector3(-1.25, 0, 0)
		if map.dest == "" and decks.faults().size(): map.choose(decks.fault_room(int(decks.faults()[0][0])))          # up, and off to what is broken
		return true
	if near_chair(): seated = true; vel = Vector3.ZERO; return true
	return made and (wc and wc.use() or decks.use())
func text() -> String:
	if not made or seated: return ""
	var h: Array = wc.at_hand() if wc else []; if h.is_empty(): h = decks.at_hand()
	return "" if h.is_empty() else "E " + h[2]
func near_chair() -> bool: return not away() and absf(pos.y) < 2. and (plan != "" or pos.z < 2.6) and Vector2(pos.x - chair.x, pos.z - chair.z).length() < 1.9
func room() -> String: return decks.place if made else "bridge"
func seen(w: String) -> bool: return room_m[w].visible if halls else decks.seen(decks.D[w])          ## "bridge" or "reactor": drawn just now

# ------------------------------------------------------------------ walking
func ground(p: Vector3) -> float:                                     ## height of the deck there, or -99: the highest one a foot can reach, for the stairs lie over the lower deck
	var best := -99.; var step := -99.
	for f in floors if absf(pos.y) < 3.5 else []:
		if p.x < f[0] or p.x > f[1] or p.z < f[2] or p.z > f[3]: continue
		var h: float = lerpf(f[4], f[5], (p.x - f[0]) / (f[1] - f[0])); if absf(h - pos.y) < absf(best - pos.y): best = h
		if absf(h - pos.y) <= .45: step = maxf(step, h)
	var c := Vector2(p.x + 54., p.z).length(); if halls and c > 5.95 and c < 8.65: best = 0.; step = maxf(step, 0.)
	if step > -90. and absf(step - pos.y) > .5: step = -99.
	var q := decks.ground(p, pos.y); if absf(q[0] - pos.y) < absf(best - pos.y): best = q[0]
	step = maxf(step, q[1]); return step if step > -900. and absf(step - pos.y) < .5 else best
func can(p: Vector3) -> bool:
	if absf(ground(p) - pos.y) > .45: return false
	for k in 8: var q := p + Vector3(cos(k * PI / 4), 0, sin(k * PI / 4)) * .22; if absf(ground(q) - pos.y) > 3.: return false
	if decks.stops(p, pos.y): return false
	if absf(pos.y) > 3.5: return true
	for b in blocks: if p.x > b[0] - .28 and p.x < b[1] + .28 and p.z > b[2] - .28 and p.z < b[3] + .28 and pos.y > (-.5 if b[0] < 8.7 else -9.): return false
	for o in posts: if Vector2(p.x - o[0], p.z - o[1]).length() < o[2] + .28: return false
	for d in doors: if d.open < .8 and absf(p.x - d.x) < .35 and absf(p.z) < 2.4: return false
	if wc and wc.blocks(p): return false
	return true
func walk(dt: float, w: Vector2, run: bool) -> void:
	var f := Vector3(cos(yaw), 0, -sin(yaw)); var r := Vector3(sin(yaw), 0, cos(yaw)); var goal := (f * w.y + r * w.x).limit_length(1) * (4.6 if run else 2.3); vel = vel.lerp(goal, 1 - exp(-dt * 11)); var d := vel * dt; var n := maxi(1, ceili(d.length() / .08)); var p0 := pos
	for i in n:
		var s := d / n
		if can(pos + s): pos += s
		elif can(pos + Vector3(s.x, 0, 0)): pos.x += s.x
		elif can(pos + Vector3(0, 0, s.z)): pos.z += s.z
		else: break
		pos.y = lerpf(pos.y, ground(pos), .5) if absf(ground(pos) - pos.y) > .002 else ground(pos)
	var m := Vector2(pos.x - p0.x, pos.z - p0.z).length(); step_d += m; bob = lerpf(bob, minf(1, m / maxf(dt, 1e-4) / 2.3), 1 - exp(-dt * 8))
	if step_d > (1.05 if run else .78): step_d = 0; main.sfx.play("step", -13, randf_range(.85, 1.15))

# ------------------------------------------------------------------ every frame while inside; sets the outside camera too
var force := {}                                                       # tests put the ship in a state it would take minutes to reach
func update(dt: float, m: Dictionary) -> void:
	if hulk: m = m.merged({dark = 1., hurt = .74, hot = 0, dgr = [], spool = 0., e = 0., heat = 0., fuse = 0}, true)
	if force.size(): m = m.merged(force, true)
	t += dt; var s := Gfx.room(Vector2i(main.get_window().size)); if vp.size != s: vp.size = s
	if port: m = m.merged({dark = 0., hurt = 0., hot = 0, dgr = [], spool = 0., e = 1., heat = .1, fuse = 0}, true)
	if not m.alive and away(): leave(); return
	if not m.alive and seated == false: seated = true; pos = chair
	if hop > 0.:
		hop_v -= 9.8 * dt; hop += hop_v * dt; if hop <= 0. or seated: hop = 0.; hop_v = 0.; main.sfx.play("step", -8, .8)
	if seated: seat_k = minf(1, seat_k + dt * 3); pos = pos.lerp(chair, 1 - exp(-dt * 7)); bob = 0
	else: seat_k = maxf(0, seat_k - dt * 3); walk(dt, Vector2(float(main.key(KEY_D)) - float(main.key(KEY_A)), float(main.key(KEY_W)) - float(main.key(KEY_S))) + main.pad, main.key(KEY_SHIFT) or main.pad.length() > .95)
	for d in doors:
		var want_: bool = absf(pos.x - d.x) < 2.6 and absf(pos.z) < 2.6 and absf(pos.y) < 2. and not seated and decks.passage[2] != null and decks.passage[2].ready_; if want_ != d.want: d.want = want_; main.sfx.play("door", -6 if want_ else -10)
		d.open = move_toward(d.open, 1. if want_ else 0., dt * 2.6); var e := smoothstep(0, 1, d.open) * 1.12; d.L[0].position.z = -e; d.L[1].position.z = e
	# what the ship feels, the crew feels
	if main.shake > was_shake + .04: _hit(main.shake - was_shake)
	was_shake = main.shake; jolt *= exp(-dt * 2.2); var sh: float = main.shake * .035 + jolt * .02 + (.004 if m.spool > 0 else 0.) + (.0035 + .006 * creak if lame > 0. else 0.)
	var j := Vector3(sin(t * 61) + sin(t * 97), sin(t * 73) + sin(t * 113), sin(t * 67) + sin(t * 89)) * sh * .5; var ph := step_d / .78 * PI; stand = lerpf(stand, .52 if decks.place == "duct" else EYE, 1 - exp(-dt * 9)); var up := Vector3(0, lerpf(stand, SIT, smoothstep(0, 1, seat_k)) + absf(sin(ph)) * .028 * bob - .014 * bob + hop, 0); cam.fov = Opt.v.fov
	cam.position = pos + up + j; cam.basis = Basis(Vector3.UP, yaw - PI / 2) * Basis(Vector3.RIGHT, pitch + j.y * .5) * Basis(Vector3.BACK, j.x * .35)
	var R: Basis = visit.turn() if port and visit else Basis(m.rot); main.cam.transform = Transform3D(R * cam.basis, R * (eye_ship + (cam.position - Vector3(chair.x - 4., 0, chair.z) * float(plan != "") if (pos.x > -3 and absf(pos.y) < 3 if halls else decks.place == decks.D.bridge) else Vector3(0, up.y, 0)))); _over_there(); main.cam.fov = Opt.v.fov; main.look(R * -cam.basis.z); main.fx.cam_pos = main.cam.position
	var now_: bool = main.target().has("rot")                            # nothing to show on the camera screens: the plot instead
	if now_ != see:
		see = now_
		for q in eyes: q[0].material_override = q[1] if see else q[2]; q[0].set_instance_shader_parameter("region", q[3] if see else Vector4(.5, 0, .5, 360. / 1280.))
	if away(): visit.update(dt); if not on: return
	decks.update(dt, m); map.update(dt); var hk := decks.hurt_at(m, broken(m)); hurt = lerpf(hurt, hk, 1 - exp(-dt * 1.6)) if in_t > .5 else hk; RenderingServer.global_shader_parameter_set("in_hurt", hurt); _torn(hurt > .02); wreck.update(dt, hurt, t, jolt, pos, m.dark <= 0 and m.alive); if wc: wc.update(dt, hurt, t)
	words_t -= dt
	_unseen(dt); _lamps(dt, m); _plot(m); tick -= dt; pvp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	if tick <= 0: tick = .1; panels.queue_redraw(); pvp.render_target_update_mode = SubViewport.UPDATE_ONCE
	over.queue_redraw()

var map: DeckMap; var shows: Array = []; var room_m := {}; var frame_m := {}; var in_t := 0.
func _unseen(dt: float) -> void:
	## behind a shut door nothing is drawn: not the rooms on the other side, and from the core not even the space outside
	if plan: _unseen_small(dt); return
	in_t += dt; var all := in_t < .5 or catch_n < 70; var P := decks.place; var L := decks.lit; var fwd: bool = L.has(Vector3i(19, 5, 2)); var mid_: bool = L.has(Vector3i(14, 5, 2)); var aft: bool = L.has(Vector3i(7, 5, 2))          # the reflections are caught just after going in
	var br: bool = P == "bridge" or doors[0].open > 0. and fwd; sun.visible = br; flash.visible = br; core_l.visible = P == "reactor" or doors[1].open > 0. and mid_ or doors.size() > 2 and doors[2].open > 0. and aft          # these lamps know no walls but those that are drawn
	room_m.bridge.visible = all or br; room_m.reactor.visible = all or P == "reactor" or doors[1].open > 0. and mid_ or doors.size() > 2 and doors[2].open > 0. and aft
	frame_m.bridge.visible = not room_m.bridge.visible and fwd; frame_m.reactor.visible = not room_m.reactor.visible and (mid_ or aft)          # the surround of a door is part of the room behind it, but seen from the passage
	wc.inner.visible = all or P == "wc" or wc.way_a() > 0. and L.has(Vector3i(18, 5, 2)) or wc.way_b() > 0. and L.has(Vector3i(17, 7, 2)); wc.visible = wc.inner.visible; wreck.visible = room_m.bridge.visible or room_m.reactor.visible
	for s in shows: s[0].visible = room_m[s[1]].visible
	main.get_viewport().disable_3d = not room_m.bridge.visible and not decks.sees_out() and hurt < .5
	var bg := Environment.BG_COLOR if main.get_viewport().disable_3d else Environment.BG_CLEAR_COLOR; if env.background_mode != bg: env.background_mode = bg          # with nothing outside in view, a joint between two panels is black

func _unseen_small(dt: float) -> void:                              ## where bridge and reactor are rooms like the others
	in_t += dt; var br := seen("bridge"); sun.visible = br; flash.visible = br; core_l.visible = seen("reactor")
	main.get_viewport().disable_3d = not decks.sees_out() and hurt < .5
	var bg := Environment.BG_COLOR if main.get_viewport().disable_3d else Environment.BG_CLEAR_COLOR; if env.background_mode != bg: env.background_mode = bg

func broken(m: Dictionary) -> float:                                  ## 0 whole .. 1 a wreck
	if m.has("hurt"): return m.hurt
	var tot := 0.; for x in m.mods: tot += x[0]
	return clampf((1. - minf(tot / maxf(1, m.mods.size()), m.get("hl", 1.))) * 1.25, 0, 1)
func _hit(k: float) -> void:
	jolt = minf(1.6, jolt + k); glitch = minf(1, glitch + k * .8)
	if k < .15: return
	var L := sparks.duplicate(); L.sort_custom(func(a, b): return a.position.distance_to(pos) < b.position.distance_to(pos)); for i in 1 if k < .7 else 3: L[i].restart()
	if k > .7: main.sfx.play("groan", -4, randf_range(.8, 1.2)); if steam.is_empty(): return
	if k > .7: var v: GPUParticles3D = steam[randi() % steam.size()]; v.emitting = true; main.sfx.play("hiss", -9); get_tree().create_timer(4.).timeout.connect(func(): v.emitting = false)

var lame := 0.; var creak := 0.; var creak_t := 0.                     # the ship lies crippled: seconds left, how hard the hull works just now
func _crippled(dt: float) -> void:
	var was := lame; lame = decks.lame(); creak *= exp(-dt * .9); if lame <= 0.: creak_t = .4; return
	if was <= 0.: main.sfx.play("down", -2, .55); jolt = maxf(jolt, .9)
	creak_t -= dt; if creak_t <= 0.: creak_t = randf_range(3.2, 6.5); creak = 1.; main.sfx.play("groan", -3, randf_range(.42, .62)); if randf() < .4: main.sfx.play("clank", -15, .5)
func _lamps(dt: float, m: Dictionary) -> void:
	_crippled(dt); var dark: bool = m.dark > 0 or not m.alive; alarm = lame > 0. or m.hot or m.get("dgr", []).any(func(d): return d.k < 2) or m.get("fuse", 0) > 0 or hurt > .5; var heat: float = m.heat; glitch *= exp(-dt * 1.8)
	var charge: float = clampf(1. - m.spool / maxf(.1, main.net.design.get("spool", 3.)), 0, 1) if m.spool > 0 else 0.
	var w := 0. if dark else (.42 if alarm else 1.) * (1. - .75 * charge) * (.72 + .28 * smoothstep(.0, .25, m.e)); if lame > 0.: w = minf(w, .07 + .05 * float(sin(t * 31.) + sin(t * 47.3) > 1.5))          # only the red lamps are left
	white = lerpf(white, w, 1 - exp(-dt * (22. if dark else 3.)))
	red = lerpf(red, 1.25 if lame > 0. and m.alive else 1.1 if dark and m.alive else .34 if alarm else .035, 1 - exp(-dt * 4)); glow = lerpf(glow, .10 if dark else 1., 1 - exp(-dt * (14. if dark else 2.5)))
	var fl := 1. - clampf(jolt, 0, 1) * (.55 if sin(t * 47) + sin(t * 71.3) > .4 else 0.); var pulse := .72 + .42 * sin(t * 2.6) if lame > 0. else .7 + .5 * sin(t * 5.2) if alarm and not dark else 1.
	RenderingServer.global_shader_parameter_set("in_white", Vector4(1, .90 - .06 * heat, .77 - .16 * heat, white * fl * 3.6)); RenderingServer.global_shader_parameter_set("in_red", Vector4(1, .10, .045, red * pulse * 2.2)); RenderingServer.global_shader_parameter_set("in_glow", Vector4(.30, .74, 1, glow)); RenderingServer.global_shader_parameter_set("in_glitch", glitch if not dark else maxf(glitch, .35))
	var out := 0.; var net: Net = main.net; var n := 0.                          # the core burns as bright as the reactors that are left
	for i in m.mods.size(): if net.design.mods[i].type == "reactor": n += 1; out += m.mods[i][0]
	out = (out / maxf(1, n)) if m.alive and hulk.is_empty() else .04; var cc := Color(.34, .62, 1).lerp(Color(1, .42, .14), smoothstep(.45, 1., heat)); var cv := out * (1. - .6 * float(dark)) * (.92 + .08 * sin(t * 9) + .25 * charge); RenderingServer.global_shader_parameter_set("in_core", Vector4(cc.r, cc.g, cc.b, cv)); core_l.light_color = cc; core_l.light_energy = (2.2 if halls else .7) * cv; core_l.visible = seen("reactor"); _catch(dark, fl, cv)
	ring_v = lerpf(ring_v, .25 + 1.5 * out * (1.2 - m.e) + 5. * charge, 1 - exp(-dt)); spin += dt * ring_v * out
	for k in rings.size(): var q: float = [1., -1.4, .8][k]; rings[k].basis = (Basis(Vector3.UP, spin * q) * Basis(Vector3.RIGHT, .16 + .1 * sin(spin * .7 + k)) * Basis(Vector3.UP, -spin * q * 2.2)).scaled(Vector3.ONE * [2.75, 2.2, 2.75][k])
	for s in strobes: s.visible = (alarm or dark) and m.alive and absf(s.position.x - pos.x) < 26 and s.get_meta("wc") == (decks.place == "wc"); if s.visible: var a: float = t * 4.4 + s.get_meta("p"); s.light_energy = 7. if alarm else 2.; s.basis = Basis.looking_at(Vector3(cos(a), -.62, sin(a)))
	haze.visible = Gfx.misty and halls.size() > 0 and decks.place == "bridge"; haze.position = cam.position; dust.visible = haze.visible
	if Gfx.misty: var win := haze.visible; env.volumetric_fog_enabled = win or halls.size() > 0 and decks.place == "reactor" or decks.blaze.has(3); env.volumetric_fog_density = 0. if win else .007; sun.light_volumetric_fog_energy = 1.1 if win else 0.; core_l.light_volumetric_fog_energy = 3.; flash.light_volumetric_fog_energy = .6          # the sun comes in only where there is glass
	var steamy: bool = m.hot
	if steamy != hot_was:
		for v in steam: v.emitting = steamy
		if steamy: main.sfx.play("hiss", -5)
	hot_was = steamy; var S: Vector3 = (visit.turn() if port and visit else Basis(m.rot)).inverse() * main.SUN; sun.look_at_from_position(S * 40, Vector3.ZERO, Vector3.UP if absf(S.normalized().y) < .98 else Vector3.RIGHT)
	flash.light_color = Color(.75, .85, 1); flash.light_energy = (main.white * 14. + muzzle) * float(seen("bridge")); muzzle *= exp(-dt * 14); flash.visible = flash.light_energy > .02
	hum.volume_db = -60. if dark else -17. + 5. * charge; hum.pitch_scale = 1. + .25 * charge; hum2.volume_db = lerpf(-9., -26., clampf((Vector2(pos.x + 54., pos.z).length() + absf(pos.y) * 2. - 8.) / 45., 0, 1)) + linear_to_db(maxf(.02, out)); hum2.pitch_scale = clampf(.7 + ring_v * .25, .5, 2.)
var haze := MeshInstance3D.new(); var dust := FogVolume.new(); var eyes: Array = []; var see := true; var hot_was := false; var muzzle := 0.

func _plot(m: Dictionary) -> void:                                    ## the tactical plot: the ship's own axes, distance squeezed so 5 km and 200 km both fit
	holo.visible = glow > .3 and seen("bridge"); if not holo.visible: return
	var I := Basis(m.rot).inverse(); var sq := func(p: Vector3) -> Vector3: var q := I * p; return q.normalized() * minf(1.22, log(1 + q.length() / 4000.) / log(1 + 2e5 / 4000.) * 1.2)
	var fl := .8 + .2 * sin(t * 31); own.set_instance_shader_parameter("tint", Color(.25, .7, 1, .5 * fl)); lines.clear_surfaces(); lines.surface_begin(Mesh.PRIMITIVE_LINES); var c := Color(.3, 1., 1.4, .8 * fl)
	for d in [1e4, 5e4, 2e5]:
		var r: float = log(1 + d / 4000.) / log(1 + 2e5 / 4000.) * 1.2
		for i in 72: for e in 2: var a := (i + e) * TAU / 72; lines.surface_set_color(c); lines.surface_add_vertex(Vector3(cos(a), 0, sin(a)) * r)
	for i in 12: var a := i * TAU / 12; for r in [1.12, 1.2]: lines.surface_set_color(c); lines.surface_add_vertex(Vector3(cos(a), 0, sin(a)) * r)
	var n := 0; var put := func(p: Vector3, z: float, col: Color, k: int) -> void: dots.set_instance_transform(k, Transform3D(Basis.from_scale(Vector3.ONE * z), p)); dots.set_instance_color(k, col)
	for k in main.st.trk:
		var col := Color(.4, .5, .55) if k.get("alive", 1) == 0 else Color(.35, 1, .55) if k.has("fr") else Color(1, .62, .2) if k.i == m.tgt else Color(1, .22, .14)
		if not k.has("pos"): var q: Vector3 = I * k.dir; lines.surface_set_color(Color(col, 0)); lines.surface_add_vertex(q * .25); lines.surface_set_color(Color(col, .5)); lines.surface_add_vertex(q * 1.2); continue
		var p: Vector3 = sq.call(k.pos); if n < 60: put.call(p, .022 if k.i != m.tgt else .034, col * 1.6, n); n += 1
		for e in [p, Vector3(p.x, 0, p.z)]: lines.surface_set_color(Color(col, .6)); lines.surface_add_vertex(e)
		if k.has("vel"): var v: Vector3 = I * (k.vel - m.vel); lines.surface_set_color(col); lines.surface_add_vertex(p); lines.surface_set_color(Color(col, 0)); lines.surface_add_vertex(p + v.normalized() * .16)
		if k.i == m.tgt: for i in 24: for e in 2: var a := (i + e) * TAU / 24; lines.surface_set_color(col); lines.surface_add_vertex(p + Vector3(cos(a), 0, sin(a)) * (.07 + .012 * sin(t * 6)))
	for g in main.st.ms: if n < 218: put.call(sq.call(Net.g([g[1], g[2], g[3]])), .008, Color(1, .8, .4) if g[11] > 0 else Color(.5, .9, 1), n); n += 1
	lines.surface_end(); dots.visible_instance_count = n

## What the displays show. One picture, cut up between them.
class Panels extends Control:
	var main: Node3D
	const W := 640.; const H := 360.
	const AT := {sys = [0, 0], tac = [1, 0], log = [0, 1], wpn = [1, 1], pwr = [0, 2], eye = [1, 2]}
	const CY := Color(.45, .82, .95); const OR := Color(1, .6, .26); const RD := Color(1, .32, .24); const DM := Color(.22, .42, .52); const GR := Color(.45, 1, .62)
	var hist: Array = []
	static func rect(k: String) -> Rect2: return Rect2(0, 1080, 1280, 200 * 1280. / 1280.) if k == "banner" else Rect2(AT[k][0] * W, AT[k][1] * H, W, H)
	func tx(p: Vector2, s: String, c := CY, z := 24) -> void: draw_string(main.hud.font, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, z, c)
	func head(o: Vector2, s: String) -> void: draw_rect(Rect2(o + Vector2(14, 14), Vector2(W - 28, 40)), Color(.05, .16, .21)); tx(o + Vector2(26, 43), s, CY, 25); draw_rect(Rect2(o + Vector2(8, 8), Vector2(W - 16, H - 16)), DM, false, 2)
	func bar(p: Vector2, s: String, k: float, c: Color, v: String) -> void: tx(p, s, CY, 23); draw_rect(Rect2(p + Vector2(120, -17), Vector2(350, 18)), Color(.05, .11, .14)); draw_rect(Rect2(p + Vector2(120, -17), Vector2(350 * clampf(k, 0, 1), 18)), c); tx(p + Vector2(484, 0), v, c, 23)
	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color(.008, .02, .028)); if main == null or main.st.is_empty(): return
		var m: Dictionary = main.st.me; var net: Net = main.net; var o := Vector2.ZERO; var hull := 0.; var sens := 0.; var sn := 0.; var eng := 0.; var en := 0.
		for i in m.mods.size():
			hull += m.mods[i][0]
			if net.design.mods[i].type == "sensor": sn += 1; sens += m.mods[i][0] * m.mods[i][1]
			if net.design.mods[i].type == "engine": en += 1; eng += m.mods[i][0] * m.mods[i][1]
		hull /= maxf(1, m.mods.size()); head(o, "함선 상태")
		var L := [["열", m.heat, RD if m.heat > .8 else OR], ["축전기", m.e, RD if m.e < .2 else CY], ["추력", m.thr, CY], ["센서", sens / maxf(1, sn), CY], ["엔진", eng / maxf(1, en), GR], ["부품", hull, GR]]
		for i in L.size(): bar(o + Vector2(28, 96 + i * 44), L[i][0], L[i][1], L[i][2], "%d%%" % (L[i][1] * 100))
		o = Vector2(W, 0); head(o, "주변 상황"); var c := o + Vector2(W * .5, 205); draw_circle(c, 142, Color(.012, .05, .06))
		for r in [48, 95, 142]: draw_arc(c, r, 0, TAU, 60, DM, 2, true)
		draw_line(c - Vector2(142, 0), c + Vector2(142, 0), DM, 1); draw_line(c - Vector2(0, 142), c + Vector2(0, 142), DM, 1); var I := Basis(m.rot).inverse(); draw_colored_polygon(PackedVector2Array([c + Vector2(0, -13), c + Vector2(7, 9), c + Vector2(-7, 9)]), CY); var near := 0
		for k in main.st.trk:
			var d: Vector3 = I * (k.pos if k.has("pos") else k.dir * 3e5); var r := minf(1, log(1 + d.length() / 4000.) / log(1 + main.hud.span / 4000.)) * 142; var q := c + Vector2(d.z, -d.x).normalized() * r; var col := DM if k.get("alive", 1) == 0 else Color(.4, .95, .55) if k.has("fr") else OR if k.i == m.tgt else RD
			if k.get("alive", 1) and not k.has("fr"): near += 1
			if k.has("pos"): draw_rect(Rect2(q - Vector2(5, 5), Vector2(10, 10)), col)
			else: draw_line(c, q, Color(col, .5), 2)
		if m.radar and m.dark <= 0: draw_line(c, c + Vector2.from_angle(Net.now() * 1.1) * 142, GR, 2)
		tx(o + Vector2(26, 90), "접촉 %d" % near, CY, 23); tx(o + Vector2(26, 336), "%d m/s" % m.vel.length(), CY, 23); tx(o + Vector2(W - 140, 336), "미사일 %d" % main.st.ms.size(), OR if main.st.ms.size() else DM, 23)
		o = Vector2(0, H); head(o, "교전 기록"); var n: int = main.logs.size()
		for i in mini(n, 8): var l: Array = main.logs[n - 1 - i]; tx(o + Vector2(26, 92 + i * 34), String(l[0]).left(30), Color(l[1], 1. - i * .09), 23)
		o = Vector2(W, H); head(o, "무장"); var tur: Array = m.tur; var up := 0
		for i in tur.size():
			var q := o + Vector2(28 + (i % 8) * 74, 76 + (i / 8) * 62); var ok: bool = m.mods[tur[i][0]][0] > 0; up += int(ok); draw_rect(Rect2(q, Vector2(64, 50)), Color(.05, .16, .21) if ok else Color(.2, .04, .03)); draw_rect(Rect2(q, Vector2(64, 50)), CY if ok else RD, false, 2); tx(q + Vector2(22 if i < 9 else 15, 33), str(i + 1), CY if ok else RD, 23)
		tx(o + Vector2(28, 236), "탄약 %d" % m.ammo, CY, 25); tx(o + Vector2(330, 236), "미사일 %d" % m.mis, CY, 25); tx(o + Vector2(28, 280), "동시 락온 %d척" % main.st.trk.filter(func(k): return k.get("lk", 0) and k.l >= 3).size(), CY, 25); tx(o + Vector2(330, 280), "격침 %d" % m.kills, OR, 25)
		if net.has("spinal"): bar(o + Vector2(28, 326), "주포", 1. - m.spool / maxf(.1, net.design.get("spool", 3.)) if m.spool > 0 else m.e, OR if m.spool > 0 else CY, "충전 중" if m.spool > 0 else "준비" if m.e > .2 and m.dark <= 0 else "대기")
		elif net.has("torp"): bar(o + Vector2(28, 326), "어뢰", 1. - m.trl / maxf(1, net.design.get("trm", 35.)), OR, "준비" if m.trl <= 0 else "%d초" % ceili(m.trl))
		hist.append([m.heat, m.e]); if hist.size() > 116: hist.pop_front()
		o = Vector2(0, H * 2); head(o, "반응로"); for y in 5: draw_line(o + Vector2(28, 80 + y * 48), o + Vector2(608, 80 + y * 48), Color(DM, .5), 1)
		for k in 2:
			var P := PackedVector2Array(); for i in hist.size(): P.append(o + Vector2(28 + i * 5, 272 - 192 * clampf(hist[i][k], 0, 1)))
			if P.size() > 1: draw_polyline(P, [OR, CY][k], 3, true)
		tx(o + Vector2(28, 322), "열 %d%%" % (m.heat * 100), OR, 27); tx(o + Vector2(230, 322), "축전기 %d%%" % (m.e * 100), CY, 27); if m.dark > 0: tx(o + Vector2(440, 322), "정전 %.1f" % m.dark, RD, 27)
		var al := "과열  장비 정지" if m.hot else "피조준 경보" if m.get("dgr", []).any(func(d): return d.k < 2) else "어뢰 접근" if m.get("dgr", []).size() else "교전 중" if near else "이상 없음"; var ac := RD if m.hot or m.get("dgr", []).size() else OR if near else GR; draw_rect(Rect2(8, 1088, 1264, 184), Color(ac, .13)); draw_rect(Rect2(8, 1088, 1264, 184), ac, false, 4); var w: float = main.hud.font.get_string_size(al, 0, -1, 96).x; tx(Vector2(640 - w / 2, 1214), al, ac, 96)

## The few words that float in front of the eye: warnings and which key does what.
class Overlay extends Control:
	var inside: Node
	func _ready() -> void: set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE
	func mid(y: float, s: String, c: Color, z := 15) -> void: s = HudBase.tt(s); var f: Font = inside.main.hud.font; var p := Vector2((size.x - f.get_string_size(s, 0, -1, z).x) / 2, y); draw_string_outline(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, z, 5, Color(0, 0, 0, .65)); draw_string(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, z, c)
	func _draw() -> void:
		if not inside.on or inside.main.st.is_empty(): return
		var m: Dictionary = inside.main.st.me; draw_circle(size / 2, 2, Color(.85, .93, .97, .5)); var y := size.y * .16
		var said: Array = inside.visit.words() + [""] if inside.away() else inside.main.hud.nav.said if inside.main.st.has("nav") else []; if said.size(): mid(30, said[0], Color(.83, .89, .92), 16); mid(52, said[1] + ("      " + said[2] if said[2] and not Gfx.touch else ""), Color(.56, .83, .91), 14); if said[3]: mid(76, said[3], Color(.5, 1, .6), 15)
		if not m.alive: mid(y, "지휘실 상실", Color(1, .4, .3), 26); mid(y + 30, "아무 키나 눌러 다시 출격" if m.dead > 5 else "", Color(.8, .88, .92)); return
		if inside.map.dest and not inside.seated: mid(104, inside.map.says(), Color(.45, .85, 1.), 16)
		if inside.hulk and inside.visit.log_t > 0: var q: float = clampf(inside.visit.log_t, 0, 1); for i in 3: mid(size.y * .36 + i * 30, inside.visit.log[i], Color(1, .8, .55, q) if i == 0 else Color(.95, .95, .92, q), 17 if i == 0 else 21)
		if inside.lame > 0.: mid(y, "전투 불능. %d초 안에 하나라도 되살려야 합니다" % ceili(inside.lame), Color(1, .38, .28), 22); y += 32
		if m.dark > 0: mid(y, "정전 %.1f초" % m.dark, Color(1, .42, .32), 22); y += 30
		if m.hot: mid(y, "과열: 무기·특수 장비 정지", Color(1, .6, .29), 18); y += 26
		var soon := 99.; for d in m.get("dgr", []): soon = minf(soon, d.t)
		if soon < 90: mid(y, "피격까지 %.1f초" % soon, Color(1, .35, .28), 20); y += 28
		if m.get("fuse", 0) > 0: mid(y, "보조 원자로 폭주: E로 떼어 내기", Color(1, .35, .28), 20); y += 28
		for f in inside.decks.faults(): mid(y, inside.decks.fault_word(f), Color(1, .45, .3) if int(f[0]) == 3 else Color(1, .72, .38), 16); y += 24
		if inside.decks.fixing >= 0:
			for f in inside.decks.faults(): if int(f[0]) == inside.decks.fixing: var q := Rect2(size.x / 2 - 130, size.y * .57, 260, 6); draw_rect(q.grow(2), Color(0, 0, 0, .55)); draw_rect(Rect2(q.position, Vector2(q.size.x * (1. - f[1]), 6)), Color(.5, 1, .7)); mid(q.position.y - 10, Decks.FAULT[inside.decks.fixing][3], Color(.86, .97, .9), 17)
		var L: Array = inside.main.logs; var n := 0
		for i in L.size(): var l: Array = L[L.size() - 1 - i]; var age: float = Net.now() - l[2]; if age < 4 and n < 3: mid(size.y * .80 - n * 22, l[0], Color(l[1], clampf(4 - age, 0, 1))); n += 1
		if inside.words_t > 0: mid(size.y * .62, inside.words, Color(.9, .92, .86, clampf(inside.words_t, 0, 1)), 18)
		if inside.decks.black > 0: draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, inside.decks.black))
		if inside.decks.said_t > 0 and not inside.seated: mid(size.y * .70, inside.decks.said, Color(.93, .95, .96, clampf(inside.decks.said_t, 0, 1) * clampf((3.2 - inside.decks.said_t) * 3., 0, 1)), 22)
		mid(size.y - 48, "부함장 멈춤: 서버실 복구 필요" if inside.decks.faults().any(func(f): return int(f[0]) == 7) else "부함장 지휘 중" if m.get("xo", 0) else "부함장 대기: P로 맡기기", Color(.62, .95, .78, .8) if m.get("xo", 0) else Color(1, .68, .36, .9), 14)
		if Gfx.touch: return
		if not inside.main.grip and not inside.map.on and Opt.v.hold and inside.main.loose: mid(size.y * .5, "클릭해서 계속", Color(.93, .95, .96, .9), 20)
		if Gfx.speed and Gfx.show_speed: mid(20, Gfx.speed, Color(.5, 1, .6), 12)
		var L2: Array = inside.decks.orders()
		if L2.size():
			var o := ""; for i in L2.size(): o += ("     " if i else "") + "%d %s" % [i + 1, L2[i][1]]
			mid(size.y - 72, o, Color(1, .80, .52, .95), 16)
		var s: String = (inside.text() + "   M 지도   Tab 돌아가기" if inside.text() else "WASD 걷기   Shift 달리기   M 지도   Tab 우리 함선으로") if inside.away() else "WASD 조타   Shift/Ctrl 추력   E 일어서기   Tab 밖으로   Esc 메뉴" if inside.seated else "E 지휘석에 앉기   Tab 밖으로" if inside.near_chair() else inside.text() + "   Tab 밖으로" if inside.text() else "WASD 걷기   Shift 달리기   Space 점프   M 지도   Tab 밖으로   Esc 메뉴"; mid(size.y - 24, s, Color(.72, .82, .88, .75), 14)
