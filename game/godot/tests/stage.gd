extends Node
## Every effect on a ship at rest, photographed.   --stage DIR [cruiser|titan] [names...]
var main: Node3D
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--stage"); var dir := a[i + 1]; var big := a[i + 2] == "titan"; var only := a.slice(i + 3); main.set_process(false); main.hud.visible = false; main.show_title(1 if big else 0); var v: ShipView = main.title[1 if big else 0]; var fx: FX = main.fx; v.set_meta("vel", Vector3.ZERO); var z := 9. if big else 1.; var bow: float = 3700. if big else 155.
	var cam: Camera3D = main.cam; var U: float = main.U; main.space.update(.1, 0, Space.arena()); main._around(.5); v.update(.016, {thr = 0., heat = .3, alive = 1}); await get_tree().create_timer(.7).timeout
	var side := func(n: Vector3, at: Vector3, d: float): cam.fov = 50; cam.look_at_from_position(at + n.normalized() * d, at, Vector3.UP); fx.cam_pos = cam.position
	var tops: Array = v.turrets.map(func(t): return t.m); var hit := Vector3(18, 27, 6) * (12. if big else 1.); var best := -1e9; for j in v.alive.size(): var cp := v.cell_pos(j); if v.alive[j] and v.tab.cells[j] != 97 and absf(cp.x - (300. if big else 55.)) < v.C and cp.y > best and absf(cp.z) < v.C * 1.1: best = cp.y; hit = cp + Vector3(0, v.C * .5, 0)
	var S := {
		shot = [Vector3(.5, .45, 1), Vector3(20, 0, 0) * U, 330 * U, func(): for k in tops.slice(0, 4): var r := v.fire(k); fx.shot(r[0], r[1], Vector3.ZERO, 11. if big else 1.), [.03, .12, .3]],
		spinal = [Vector3(.55, .3, 1), Vector3(bow * .9, 0, 0), 560 * z * (.6 if big else 1.), func(): fx.spinal(v, bow, Vector3.RIGHT, Vector3.ZERO, 13. if big else 1.), [.04, .2, .6, 1.4]],
		armour = [Vector3(.4, .7, .8), hit, 130 * z, func(): fx.impact(v, hit, hit * .4, Vector3(.1, 1, .2).normalized(), 1.5 * (3. if big else 1.), false, false, false), [.05, .3, 1.2, 4.]],
		hole = [Vector3(.4, .6, .8), hit, 190 * z, func(): fx.impact(v, hit, hit * -1., Vector3(.1, 1, .2).normalized(), 3. * (3. if big else 1.), true, true, true), [.05, .3, 1., 3.]],
		boom = [Vector3(.3, .3, 1), Vector3.ZERO, 620 * z, func(): fx.secondary(v, Vector3(-20, 8, 0) * z, z), [.05, .3, .8, 1.6]],
		shock = [Vector3(.3, .3, 1), Vector3.ZERO, 2600 * z, func(): fx.shock(Vector3(300, 700, -300) * z, Vector3.ZERO, 1200. * z), [.06, .35, .9, 1.8]],
		death = [Vector3(.35, .35, 1), Vector3.ZERO, 620 * z * (1.6 if big else 1.), func(): fx.death(v), [.6, 1.7, 3., 3.5, 6., 12.]]}
	for n in S:
		if only.size() and not n in only: continue
		var s: Array = S[n]; side.call(s[0], s[1], s[2]); await get_tree().process_frame; s[3].call(); var t := 0.; var k := 0
		while k < s[4].size():
			await get_tree().process_frame; var dt := 1. / 60.; t += dt; fx.tick(dt, Vector3.ZERO, 0.); v.update(dt, {thr = 0., heat = .3, alive = 0 if n == "death" else 1})
			if t >= s[4][k]: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s_%s%d.png" % [dir, "t" if big else "c", n, k]); k += 1
		for q in fx.cards + fx.jets: if is_instance_valid(q[0]): q[0].queue_free()
		fx.cards.clear(); fx.jets.clear()
	print("STAGE DONE"); get_tree().quit()
