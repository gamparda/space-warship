class_name Blur extends CompositorEffect
## Motion blur (shaders/motion.glsl): what moves in the picture is smeared the way it moves, as on film. Only on the computer's better picture levels.
var rd: RenderingDevice; var sh: RID; var pipe: RID; var lin: RID; var near_: RID; var was: Projection; var had := false; var size_was := Vector2i.ZERO
var shutter := .5; var zoom := 0.; var turn := 0.; var dbg := 0.; var ran := 0          # set from outside
func _init() -> void:
	effect_callback_type = EFFECT_CALLBACK_TYPE_POST_TRANSPARENT; needs_motion_vectors = true; access_resolved_color = true; access_resolved_depth = true
	RenderingServer.call_on_render_thread(_make)
func _make() -> void:
	rd = RenderingServer.get_rendering_device(); if not rd: return
	sh = rd.shader_create_from_spirv((load("res://shaders/motion.glsl") as RDShaderFile).get_spirv()); if not sh.is_valid(): return
	pipe = rd.compute_pipeline_create(sh); var s := RDSamplerState.new(); s.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR; s.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR; lin = rd.sampler_create(s); near_ = rd.sampler_create(RDSamplerState.new())
func _notification(w: int) -> void:
	if w == NOTIFICATION_PREDELETE and rd: for r in [pipe, sh, lin, near_]: if r.is_valid(): rd.free_rid(r)
func _tex(b: int, s: RID, t: RID) -> RDUniform: var u := RDUniform.new(); u.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE; u.binding = b; u.add_id(s); u.add_id(t); return u
func _img(b: int, t: RID) -> RDUniform: var u := RDUniform.new(); u.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE; u.binding = b; u.add_id(t); return u
func _render_callback(_t: int, data: RenderData) -> void:
	if not pipe.is_valid(): return
	var B: RenderSceneBuffersRD = data.get_render_scene_buffers(); var S: RenderSceneData = data.get_render_scene_data(); if B == null or S == null: return
	var size := B.get_internal_size(); if size.x < 32 or size.y < 32: return
	var vp := S.get_cam_projection() * Projection(S.get_cam_transform().affine_inverse()); var back := (was if had else vp) * vp.inverse(); was = vp; had = true
	if size != size_was: size_was = size; if B.has_texture("blur", "tile"): B.clear_context("blur")
	if not B.has_velocity_texture() if B.has_method("has_velocity_texture") else false: return
	var T := Vector2i((size.x + 15) / 16, (size.y + 15) / 16); var use := RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
	if not B.has_texture("blur", "tile"):
		B.create_texture("blur", "tile", RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT, use, RenderingDevice.TEXTURE_SAMPLES_1, T, 1, 1, true, false)
		B.create_texture("blur", "out", RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT, use, RenderingDevice.TEXTURE_SAMPLES_1, size, 1, 1, true, false)
	var tile := B.get_texture("blur", "tile"); var out := B.get_texture("blur", "out"); var color := B.get_color_layer(0); var vel := B.get_velocity_layer(0); var depth := B.get_depth_layer(0)
	if not color.is_valid() or not vel.is_valid() or not depth.is_valid(): return
	for k in 3:                                       # squares, smear, back into the picture
		var c := PackedFloat32Array(); for i in 4: c.append_array([back[i].x, back[i].y, back[i].z, back[i].w])
		var src := [color, color, out][k] as RID; var dst := [tile, out, color][k] as RID; var S2 := Vector2(size)
		c.append_array([S2.x, S2.y, shutter if k < 2 else 0., turn, zoom if k < 2 else 0., size.y * .06, float(k > 0), dbg if k == 1 else 0.]); if k == 2: _copy(out, color, size); break
		var set_ := UniformSetCacheRD.get_cache(sh, 0, [_tex(0, lin, src), _tex(1, near_, vel), _tex(2, near_, depth), _tex(3, near_, tile if k == 1 else out), _img(4, dst)])
		var by := c.to_byte_array(); var g := T if k == 0 else size; var l := rd.compute_list_begin(); rd.compute_list_bind_compute_pipeline(l, pipe); rd.compute_list_bind_uniform_set(l, set_, 0); rd.compute_list_set_push_constant(l, by, by.size()); rd.compute_list_dispatch(l, (g.x + 7) / 8, (g.y + 7) / 8, 1); rd.compute_list_end()
	ran += 1
func _copy(a: RID, b: RID, s: Vector2i) -> void: rd.texture_copy(a, b, Vector3.ZERO, Vector3.ZERO, Vector3(s.x, s.y, 1), 0, 0, 0, 0)
