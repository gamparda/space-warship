extends Node
## Photographs places without a server and checks directions against the catalogue.  godot --path game/godot -- --sky OUTDIR [name ...]
var main: Node; var out := ""; var only: Array = []; var bad := 0
func check(ok: bool, s: String) -> void: print("SKY ", "ok   " if ok else "FAIL ", s); bad += 0 if ok else 1
func _ready() -> void: var a := OS.get_cmdline_user_args(); var i := a.find("--sky"); out = a[i + 1]; only = Array(a.slice(i + 2)); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); run.call_deferred()
func wait(n: int) -> void: for i in n: await get_tree().process_frame
func body(s: int, n: String) -> int:
	for i in Space.systems[s].bodies.size(): if Space.systems[s].bodies[i].name == n: return i
	return -1
func from(s: int, b: Dictionary, alt: float, phase := .6, up := .3) -> Array:       ## a place over the body, phase radians away from its noon
	var S := Vector3(-b.p[0], -b.p[1], -b.p[2]).normalized(); var side := S.cross(Vector3(0, 0, 1)).normalized(); var d: Vector3 = (S * cos(phase) + side * sin(phase) + Vector3(0, 0, up)).normalized() * (b.r + alt); return [b.p[0] + d.x, b.p[1] + d.y, b.p[2] + d.z]
func shoot(n: String, s: int, at: Array, dir: Vector3, fov := 50., ship := false, still := 30) -> void:
	if only.size() and not n in only: return
	var sp: Space = main.space; sp.ahead = -1
	for i in 400:
		sp.update(.1, s, at); if i > 20 and sp.loads.is_empty(): break
		await get_tree().process_frame
	main.cam.fov = fov; dir = dir.normalized(); var up := Vector3.UP if absf(dir.y) < .97 else Vector3.RIGHT; var e := -dir * 700. + up * 160. if ship else Vector3.ZERO; main.cam.look_at_from_position(e, e + dir, up); main.title[0].visible = ship
	for i in still: sp.update(.1, s, at); main.SUN = sp.sun_dir; main.sun.look_at_from_position(sp.sun_dir * 10, Vector3.ZERO, Vector3.UP if absf(sp.sun_dir.y) < .95 else Vector3.RIGHT); main.sun.light_energy = 3.4 * sp.sun_k; await get_tree().process_frame
	var v := get_viewport().get_viewport_rid(); var g := []; for i in 20: await get_tree().process_frame; g.append(RenderingServer.viewport_get_measured_render_time_gpu(v))
	g.sort(); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out + "/" + n + ".png"); print("SKY %-12s gpu %.2f ms  vram %d MB  textures %d  buffers %d" % [n, g[10], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) >> 20, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) >> 20, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) >> 20])
static func radec(ra: float, de: float) -> Vector3: var r := deg_to_rad(ra); var d := deg_to_rad(de); var ob := deg_to_rad(23.439291111); var x := cos(d) * cos(r); var y := cos(d) * sin(r); var z := sin(d); return Net.g([x, y * cos(ob) + z * sin(ob), -y * sin(ob) + z * cos(ob)])
func toward(at: Array, b: Dictionary) -> Vector3: return Space.off(b.p, at).normalized()
func run() -> void:
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true); main.set_process(false); main.hud.visible = false; main.fx.visible = false; main.title[1].visible = false; main.title[0].visible = false; await wait(3)
	print("SKY start textures ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) >> 20, "  window ", get_viewport().size); var sol: Array = Space.systems[0].bodies; var E: Dictionary = sol[body(0, "지구")]; var here: Array = E.p
	# directions: catalogue against published places in the sky
	for q in [["시리우스", 101.287, -16.716, -1.44], ["베텔게우스", 88.793, 7.407, .45], ["리겔", 78.634, -8.202, .18], ["두베", 165.932, 61.751, 1.81], ["알카이드", 206.885, 49.313, 1.85], ["북극성", 37.955, 89.264, 1.97], ["베가", 279.235, 38.784, .03], ["카노푸스", 95.988, -52.696, -.62]]:
		var d := radec(q[1], q[2]); var m: ArrayMesh = Space.field(); var A := m.surface_get_arrays(0); var best := 9.; var mag := 0.
		for i in A[0].size():
			var v: Vector3 = A[0][i]; var a := v.angle_to(d); if a < best and v.length() > .01 and A[Mesh.ARRAY_CUSTOM0][i] + 5 * log(v.length() / 32.6156) / log(10.) < 3.: best = a; mag = A[Mesh.ARRAY_CUSTOM0][i] + 5 * log(v.length() / 32.6156) / log(10.)
		check(rad_to_deg(best) < .1 and absf(mag - q[3]) < .5, "%s %.3f° off, magnitude %.2f" % [q[0], rad_to_deg(best), mag])
	check(rad_to_deg(toward(here, {p = [0., 0., 0.]}).angle_to(radec(270.6, -23.434))) < .3, "the Sun stands in Sagittarius on 23 December")
	await shoot("arena", 0, Space.arena(), -main.cam.basis.z if false else Net.g([-.9, -.35, -.22]), 50, true)
	await shoot("orion", 0, from(0, E, 3e7), radec(84, 0), 40); await shoot("dipper", 0, from(0, E, 3e7), radec(185, 55), 45); await shoot("lmc", 0, from(0, E, 3e7), radec(80.9, -69.76), 60); await shoot("milky2", 0, from(0, sol[body(0, "해왕성")], 3e8), radec(266.4, -29), 90); await shoot("milky", 0, from(0, E, 3e7), radec(266.4, -29), 90)
	for q in [["earth_9000", 9.25e6, .7], ["earth_2000", 2e6, .5], ["earth_1000", 1e6, .5], ["earth_night", 6e6, 2.5]]: var p := from(0, E, q[1], q[2]); var d := toward(p, E); await shoot(q[0], 0, p, d if q[0] != "earth_1000" else (d + d.cross(Vector3.UP).normalized() * .9).normalized(), 50, q[0] == "earth_2000")
	for q in [["moon", "달", 6e5, .9], ["mars", "화성", 3e6, .8], ["mercury", "수성", 3e6, .7], ["venus", "금성", 1.2e7, .9], ["jupiter", "목성", 1e8, .6], ["saturn", "토성", 1.9e8, .8], ["uranus", "천왕성", 4e7, .7], ["neptune", "해왕성", 4e7, .7], ["io", "이오", 3e6, .7], ["europa", "유로파", 3e6, .7], ["titan_moon", "타이탄", 4e6, .8]]: var b: Dictionary = sol[body(0, q[1])]; var p := from(0, b, q[2], q[3]); await shoot(q[0], 0, p, toward(p, b))
	var sm: Array = from(0, E, 3e7); await shoot("sun", 0, sm, toward(sm, {p = [0., 0., 0.]}), 50); await shoot("sun_near", 0, [6.96e9, 0., 0.], Vector3(-1, 0, 0), 50)
	var seen := {}; var no := 0
	for s in Space.systems.slice(1):              # one of every kind that nature did not photograph
		for b in s.bodies:
			if b.r > 1.5e6 and not seen.has(b.kind) and (b.kind != 6 or b.ring.y > 0): seen[b.kind] = true; var p := from(s.id, b, b.r * (3. if b.ring.y > 0 else 1.2), .8); await shoot("kind_%d" % b.kind, s.id, p, toward(p, b))
	var near: Dictionary = {}
	for b in Space.systems[1].bodies: if b.kind == 2: near = b
	if near.size(): var p := from(1, near, near.r * .33, .7); await shoot("made_low", 1, p, (toward(p, near) + Vector3(.5, 0, .3)).normalized())
	await shoot("alpha_cen", 2, from(2, Space.systems[2].bodies[2], 4e7), -Space.systems[2].at.normalized(), 40)
	print("SKY DONE ", "PASSED" if bad == 0 else "FAILED"); get_tree().quit(bad)
