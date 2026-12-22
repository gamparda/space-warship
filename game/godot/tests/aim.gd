extends Node
## Lays the spinal gun of the 8 km ship without the inertia store and fires.  godot --path game/godot -- --aim OUTDIR PORT
var main: Node; var t := 0.; var out := ""; var step := 0; var total := 0.; var port := 8090; var hits := 0
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--aim"); out = a[i + 1]; port = int(a[i + 2])
	main.net.event.connect(func(e):
		if e.y == "spinal" and e.f == main.net.me: print("AIM fired, muzzle direction ", e.b); get_tree().create_timer(.09).timeout.connect(snap.bind("a2_fire"))
		if e.y == "hit" and e.f == main.net.me and e.sp == 1: hits += 1)
func snap(n: String) -> void:
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out + "/" + n + ".png"); print("SHOT ", n)
func go(n: int) -> void: step = n; t = 0
func _process(dt: float) -> void:
	t += dt; total += dt
	if total > 75: print("AIM FAIL timeout at step ", step); main.net.quit_server(); get_tree().quit(1); return
	if step == 0 and t > 1: main.play("127.0.0.1", "시험", true, 1, port, 1, "spine"); go(1)
	if main.st.is_empty(): return
	var m: Dictionary = main.st.me; var g: Dictionary = main.target()
	if step >= 3 and step < 5 and g.has("pos"): main.look(m.rot * Vector3.RIGHT)
	match step:
		1: if main.st.trk.size(): main.act("radar"); go(2)
		2: if t > 1: main.act("target"); go(3)
		3: if g.get("l", 0) >= 3 and m.gerr >= 0 and m.gerr < 1e-4 and m.e > .85: print("AIM ready after %.1f s, bow %.2f deg off, store %d" % [total, rad_to_deg((m.rot * Vector3.RIGHT).angle_to(g.pos)), m.inertia]); go(4)
		4: if t > .5: snap("a1_ring"); main.act("spinal"); go(5)
		5: if t > 16: print("AIM DONE hits ", hits); go(6)
		6: if t > .4: main.net.quit_server(); get_tree().quit()
