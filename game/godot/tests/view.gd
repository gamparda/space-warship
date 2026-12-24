extends Node
## Places in space, photographed without a server.   --view DIR belt,ring,den,nebula,deep,earth
var main: Node3D
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--view"); var dir := a[i + 1]; main.set_process(false); main.hud.visible = false; main.hud.set_process(false); main.hud.nav.set_process(false); main.show_title(int(a[i + 3]) if a.size() > i + 3 else 0); var v: ShipView = main.title[0]; var cam: Camera3D = main.cam; var sp: Space = main.space; Space.load_all(); await get_tree().create_timer(.4).timeout
	for w in a[i + 2].split(","):
		var id := 0; var at: Array = Space.arena(); var S: Dictionary = Space.systems[0]
		match w:
			"belt": at = [3.6e11, 1.4e11, 0.]
			"ring": var b: Dictionary = S.bodies.filter(func(q): return q.name == "토성")[0]; var p: Vector3 = b.pole; var side := p.cross(Vector3.RIGHT).normalized(); var q := Net.s(side * 1.0e8 + p * 2.5e4); at = [b.p[0] + q.x, b.p[1] + q.y, b.p[2] + q.z]
			"den": var n: Dictionary = S.sites.filter(func(q): return q.name.begins_with("트로이"))[0]; at = [n.p[0] + 2e4, n.p[1], n.p[2]]
			"nebula", "crab": for q in Space.systems: if q.name == ("오리온 대성운" if w == "nebula" else "게 펄서"): id = q.id
			"close": pass
			"deep": at = [4e14, 1e14, 5e13]
		if id: at = sp._landing(id, Space.systems[id].at.normalized(), 1)
		if id: sp.paint(id); for k in 60: sp._paint(); await get_tree().process_frame
		var U: float = 15. if a.size() > i + 3 and int(a[i + 3]) else 1.
		main.set("st", {nav = {sy = id, at = at, d = "", di = -1, md = 0, mt = 0., mf = 1., gl = -1}})
		for t in 240:
			main._around(1. / 60.); v.update(1. / 60., {thr = .6, heat = .2, alive = 1}); var y := .9 + t * .002; cam.look_at_from_position(Vector3(cos(y), .28, sin(y)) * (430. if w != "close" else 150.) * U, Vector3.ZERO, Vector3.UP); await get_tree().process_frame
			if t == 238: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, w])
		print("VIEW %s fps %d" % [w, Engine.get_frames_per_second()])
	get_tree().quit()
