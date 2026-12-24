class_name Glass extends SubViewport
## Real mirrors for every room but the wash room of deck 3, which has its own: the one nearest to the walker shows a second picture of the room, all others only what the room's reflection probe knows.
const LAY := 1 << 10                                                    ## the glass must not be in its own picture
var inside: Node; var cam := Camera3D.new(); var now: Dictionary = {}

func setup(i: Node) -> void:
	inside = i; world_3d = i.vp.find_world_3d(); use_hdr_2d = true; msaa_3d = Viewport.MSAA_DISABLED if Gfx.lean else Viewport.MSAA_4X; render_target_update_mode = SubViewport.UPDATE_DISABLED; size = Vector2i(512, 512); add_child(cam); cam.current = true; cam.cull_mask = 0xFFFFF ^ LAY
	var e: Environment = i.env.duplicate(); e.ssr_enabled = false; e.ssao_enabled = false; e.glow_enabled = false; e.adjustment_enabled = false; e.background_mode = Environment.BG_COLOR; e.background_color = Color.BLACK; e.tonemap_mode = Environment.TONE_MAPPER_LINEAR; e.tonemap_exposure = 1.; cam.environment = e

static func find(room: Room) -> Array:                                  ## the upright mirrors of a room, those of one wall together: {n, r: to the right, d: how far along n, at: [from, to, low, high], mesh}
	var by := {}
	for c in room.get_children():
		if not c is MeshInstance3D: continue
		for s in c.mesh.get_surface_count():
			var mt: Material = c.mesh.surface_get_material(s); if mt == null or String(mt.resource_name) != "mirror": continue
			var a: Array = c.mesh.surface_get_arrays(s); var V: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var I: PackedInt32Array = a[Mesh.ARRAY_INDEX]
			for k in range(0, I.size(), 3):
				if a[Mesh.ARRAY_COLOR] != null and a[Mesh.ARRAY_COLOR][I[k]].g < .4: continue          # dark window glass only glints
				var p: Array = [0, 1, 2].map(func(j): return room.origin * (c.position + V[I[k + j]])); var n: Vector3 = room.origin.basis * a[Mesh.ARRAY_NORMAL][I[k]]; var area: float = (p[1] - p[0]).cross(p[2] - p[0]).length() / 2.
				if area < .004: continue
				n = n.normalized(); if absf(n.y) > .02: continue
				var key := "%d %d %d" % [roundi(n.x * 40), roundi(n.z * 40), roundi(n.dot(p[0]) * 100)]
				if not by.has(key): by[key] = {n = n, d = n.dot(p[0]), P = [], area = 0.}
				by[key].P.append_array(p); by[key].area += area
	var L: Array = []
	for k in by:
		var q: Dictionary = by[k]; if q.area < .12: continue
		q.r = Vector3.UP.cross(q.n); var b := [1e9, -1e9, 1e9, -1e9]
		for p in q.P: var x: float = p.dot(q.r); b = [minf(b[0], x), maxf(b[1], x), minf(b[2], p.y), maxf(b[3], p.y)]
		if b[1] - b[0] < .16 or b[3] - b[2] < .16 or q.area < .6 * (b[1] - b[0]) * (b[3] - b[2]): continue                 # faces of round things
		q.at = b; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for p in q.P: st.set_normal(q.n); st.set_uv(Vector2((p.dot(q.r) - b[0]) / (b[1] - b[0]), (p.y - b[2]) / (b[3] - b[2]))); st.add_vertex(room.origin.affine_inverse() * (p + q.n * .002))
		var m := MeshInstance3D.new(); m.mesh = st.commit(); m.layers = LAY; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.visible = false; room.add_child(m); q.mesh = m; q.erase("P"); L.append(q)
	return L

func update(room: Room) -> void:
	var best := {}; var far := 1e9; var eye: Vector3 = inside.cam.position
	if room and not (Gfx.touch and Gfx.light()):
		for q in room.mirrors:
			var d: float = eye.dot(q.n) - q.d; if d < .05 or d > 14.: continue
			var x := clampf(eye.dot(q.r), q.at[0], q.at[1]); var y := clampf(eye.y, q.at[2], q.at[3]); var seen := false
			for u in [q.at[0], (q.at[0] + q.at[1]) / 2, q.at[1], x]: for v in [q.at[2], y, q.at[3]]: seen = seen or inside.cam.is_position_in_frustum(q.n * q.d + q.r * u + Vector3.UP * v)
			var l: float = Vector3(eye.dot(q.r) - x, eye.y - y, d).length(); if (seen or l < .7) and l < far: far = l; best = q
	if now.size() and now != best and is_instance_valid(now.mesh): now.mesh.visible = false
	now = best; render_target_update_mode = Gfx.mirror(Engine.get_process_frames()) if best.size() else SubViewport.UPDATE_DISABLED
	if best.is_empty(): return
	var M: Array = best.at; var dd: float = eye.dot(best.n) - best.d; var w: float = M[1] - M[0]; var h: float = M[3] - M[2]; var px := clampf(inside.vp.size.y / maxf(.6, dd) * (.4 if Gfx.lean else .75), 160., 1400.)
	px = minf(px, minf(3072. / w, 1536. / h)); var s := Vector2i(maxi(64, int(px * w / 64) * 64), maxi(64, int(px * h / 64) * 64)); if (size - s).length() > 200 or size.x * s.y > 2 * s.x * size.y or s.x * size.y > 2 * size.x * s.y: size = s
	if best.mesh.material_override == null:
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/mirror.gdshader"); m.set_shader_parameter("at", Vector4(M[0], M[1], M[2], M[3])); m.set_shader_parameter("by_uv", true); m.set_shader_parameter("dust", load("res://textures/detail.png")); m.set_shader_parameter("seen", get_texture()); m.set_shader_parameter("live", true); best.mesh.material_override = m
	best.mesh.visible = true; cam.keep_aspect = Camera3D.KEEP_HEIGHT; cam.transform = Transform3D(Basis(-best.r, Vector3.UP, -best.n), eye - best.n * 2. * dd)
	cam.set_frustum(h, Vector2(-((M[0] + M[1]) / 2 - eye.dot(best.r)), (M[2] + M[3]) / 2 - eye.y), maxf(.05, dd + .012), dd + 26.)
