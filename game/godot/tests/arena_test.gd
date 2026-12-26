extends Node
## Photographs the scenery of campaign battles and measures what it costs, without a server.
##   godot --path game/godot res://tests/arena_test.tscn -- --arena OUTDIR [0..5|base ...]     SHIP_GFX=light: as on a weak machine
var main: Node; var out := ""; var A: GDScript = load("res://arena.gd"); var ar: Node3D; var others: Array = []; var fake := 0.; var bad := 0
func _ready() -> void:
	if not load("res://main.gd").can_instantiate(): print("ARENA main.gd does not compile"); get_tree().quit(2); return
	var a := OS.get_cmdline_user_args(); var i := a.find("--arena"); out = a[i + 1]; var only := Array(a.slice(i + 2)); main = load("res://main.tscn").instantiate(); add_child(main); if not main.get_script(): print("ARENA main.gd does not compile"); get_tree().quit(2); return
	main.set_process(false); main.hud.visible = false; main.show_title(0); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0; Gfx.frozen = true
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true); main.dist = 520.
	for q in [["destroyer", Vector3(900, 120, -700)], ["patrol", Vector3(2600, 300, -1500)], ["frigate", Vector3(4300, -500, 900)], ["carrier", Vector3(9000, 900, -3000)], ["titan", Vector3(19000, -1500, 2500)]]:
		var f := "res://title_%s.json" % q[0]; if not FileAccess.file_exists(f): continue
		var v := ShipView.new(); add_child(v); v.setup(JSON.parse_string(FileAccess.get_file_as_string(f))); v.position = q[1]; v.rotation = Vector3(0, PI + q[1].x * .001, .1); others.append(v)
	await steps(30); for r in 6: if only.is_empty() or str(r) in only: await rule(r)
	if only.is_empty() or "base" in only: await base()
	print("ARENA DONE, %d wrong" % bad); get_tree().quit(1 if bad else 0)
func steps(n: int, off := Vector3.ZERO) -> void:
	for i in n:
		var dt := 1. / 60.; main._around(dt); if ar: ar.tick(dt, off)
		for v in others + [main.title[0]]: v.update(dt, {thr = .8, heat = .2, alive = 1})
		main.fx.tick(dt, Vector3.ZERO, 0.); await get_tree().process_frame
func eye(p: Vector3, d: Vector3, fov := 50.) -> void: main.cam.fov = fov; main.cam.look_at_from_position(p, p + d, Vector3.UP); main.fx.cam_pos = p
func snap(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, n])
func gpu(off := Vector3.ZERO) -> float:
	var L := []; var v := get_viewport().get_viewport_rid()
	for i in 50:
		await steps(1, off); var g := RenderingServer.viewport_get_measured_render_time_gpu(v); if i >= 10: L.append(g)
	L.sort(); return L[L.size() / 2]
func cost(n: String, off := Vector3.ZERO) -> void:          ## with and without, turn about, so that what else runs on this machine falls out
	var a := 0.; var b := 0.; var keep := ar
	for i in 3: ar = keep; ar.visible = true; a += await gpu(off); ar.visible = false; ar = null; b += await gpu(off)
	ar = keep; ar.visible = true; await steps(2, off); var t := Time.get_ticks_usec(); for i in 100: ar.tick(.0001, off)
	print("ARENA %-10s gpu %.2f ms (picture %.2f), script %.3f ms, %s %s" % [n, (a - b) / 3., a / 3., (Time.get_ticks_usec() - t) / 1e5, Gfx.level, RenderingServer.get_video_adapter_name()])
func shots(k: float) -> void:                 ## some gunfire, for the light it throws
	for q in others.slice(1, 4): main.fx.blast(q.position + Vector3(0, 60, 80), Vector3.ZERO, 130. * k, 1.6, Color(1., .6, .3), null, 9.)
	main.fx.blast(Vector3(5200, 700, -3600), Vector3.ZERO, 260. * k, 1.8, Color(.5, .75, 1.), null, 9.)
func rule(r: int) -> void:
	ar = A.new(); add_child(ar); ar.setup(r, 5, main); var name_: String = ["plain", "lane", "nebula", "siege", "hole", "flag"][r]; var back := Vector3(-560, 150, 260); await steps(170 if r == 2 else 40)
	var S := []
	match r:
		0: S = [["wide", back, Vector3(1, -.08, -.32), Vector3.ZERO], ["wreck", ar.wrecks[0][0].position + Vector3(-520, 160, 420), Vector3(520, -160, -420), Vector3.ZERO], ["side", back, Vector3(-.3, .05, 1), Vector3.ZERO]]
		1: S = [["along", Vector3(-700, 190, 120), Vector3(1, -.10, .02), Vector3.ZERO], ["cargo", Vector3(-3400, 0, 1300), Vector3(1, -.05, -.5), Vector3.ZERO], ["beacon", Vector3(4400, 60, 1500), Vector3(1, -.18, .95), Vector3.ZERO]]
		2: S = [["wide", back, Vector3(1, -.02, -.32), Vector3.ZERO], ["other", back, Vector3(-.5, .1, 1), Vector3.ZERO], ["sun", back, main.space.sun_dir * Vector3(1, .3, 1), Vector3.ZERO]]
		3: S = [["wide", Vector3(-460, 150, 560), Vector3(.05, -.10, -1), Vector3.ZERO], ["near", Vector3(4200, 2200, -6500), Vector3(-.62, -.40, -.9), Vector3.ZERO]]
		4: S = [["wide", Vector3(560, 210, 420), ar.hole + Vector3(9000, 5000, 0), Vector3.ZERO], ["hole", Vector3(500, 100, 100), ar.hole, Vector3.ZERO], ["stream", back, Vector3(-.75, -.15, .5), Vector3.ZERO]]
		5: S = [["wide", Vector3(-460, 150, 560), Vector3(.1, -.04, -1), Vector3.ZERO], ["flag", Vector3(-500, -300, 7300), Vector3(.25, -.05, 1), Vector3.ZERO]]
	for q in S:
		eye(q[1], q[2]); if r == 3: ar.shield_hit(ar.site + Vector3(-1500, 1500, 6000))
		if r == 2 and q[0] == "wide": await steps(8); await snap(name_ + "_quiet"); shots(1.)
		await steps(12); await snap(name_ + "_" + q[0])
	eye(S[0][1], S[0][2]); await cost(name_)
	if r == 3: for k in [1, 2, 3]: eye(Vector3(4200, 2200, -500), Vector3(-.40, -.36, -1.1)); ar.damage(k); await steps(260); await snap("siege_stage%d" % k)
	if r == 3: await cost("siege lost")
	if r == 2: for i in 260: await steps(1, Vector3(-i * 20., 0, 0))          # under way, the pictures change over
	if r == 2: await snap("nebula_moved")
	ar.queue_free(); ar = null; await steps(3)
func base() -> void:
	var b: Node3D
	for v in others + [main.title[0]]: v.visible = false
	for k in 4:
		b = A.base([k, k, k, k]); add_child(b); b.rotation = Vector3(.12, .5, .1); await steps(2)
		for q in b.find_children("*", "MeshInstance3D", true, false): if q.mesh.get_faces().size() / 3 > 60000: bad += 1; print("ARENA FAIL ", q.name, " has ", q.mesh.get_faces().size() / 3)
		eye(Vector3(1900, 900, 2700), -Vector3(1900, 900, 2700)); await steps(6); await snap("base_%d" % k); eye(Vector3(2800, 1300, 3950), -Vector3(2800, 1300, 3950)); await steps(3); await snap("base_%d_5km" % k); b.queue_free(); await steps(2)
	b = A.base([3, 2, 3, 1]); add_child(b); eye(Vector3(1500, 200, 760), Vector3(-1, -.32, -.72)); await steps(6); await snap("base_dock"); eye(Vector3(-1500, 180, 420), Vector3(1, -.18, -.5)); await steps(4); await snap("base_workshop"); eye(Vector3(700, 1750, 700), Vector3(-1, -.7, -1)); await steps(4); await snap("base_battery"); b.queue_free()
	b = A.base([3, 3, 3, 3]); add_child(b); eye(Vector3(900, -900, 900), Vector3(-1, .35, -1)); await steps(4); await snap("base_quarters"); eye(Vector3(1900, 900, 2700), -Vector3(1900, 900, 2700)); ar = b; b.set_script(null); ar = null
	var p := 0.; var w := 0.
	for i in 3: b.visible = true; p += await gpu(); b.visible = false; w += await gpu()
	print("ARENA base 3333  gpu %.2f ms %s" % [(p - w) / 3., Gfx.level]); b.queue_free()
