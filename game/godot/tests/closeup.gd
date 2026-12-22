extends Node
## The 8 km ship without a server: guns, holes, nano regrowth.  godot --path game/godot -- --closeup OUTDIR X
var m: Node; var v: ShipView; var out := ""; var t := 0.; var step := 0; var k := {}; var ver := 1; var dead: Array = []; var st := {}; var fn := 0
func _ready() -> void:
	m = get_parent(); m.set_process(false); m.hud.visible = false; m.show_title(1); v = m.title[1]; var a := OS.get_cmdline_user_args(); out = a[a.find("--closeup") + 1]; v.set_meta("vel", Vector3.ZERO)
	k = {ver = 1, full = 1, live = v.alive.duplicate(), flips = []}; v.sync(k); var mods := []; var tur := []
	for d in v.D.mods: mods.append([1., 1]); if d.type == "turret": tur.append([.6, .35])
	st = {thr = 0., spool = 0., mods = mods, tur = tur, heat = .4, debt = 0., fld = 0., inertia = 0}
func flip(L: Array) -> void:
	for i in L: k.live[i] = 1 - k.live[i]
	ver += 1; k.ver = ver; k.flips.append([ver, PackedInt32Array(L)]); m._shatter(v, v.sync(k), Vector3.ZERO)
func hole(p: Vector3, r: float) -> void:
	var L := []; for i in v.alive.size(): if k.live[i] and v.cell_pos(i).distance_to(p) < r: L.append(i)
	dead.append_array(L); flip(L); m.fx.flash(p, Vector3.ZERO, 900, .5, Color(1, .7, .4, 5), 12, v)
func cam(p: Vector3, l: Vector3) -> void: m.cam.look_at_from_position(p, l); m.fx.cam_pos = p
func snap(n: String) -> void: get_viewport().get_texture().get_image().save_png(out + "/tc_" + n + ".png"); print("SHOT ", n)
func at(type: String, n: int) -> Array:
	for i in v.D.mods.size(): var d: Dictionary = v.D.mods[i]; if d.type == type: n -= 1; if n < 0: return [Net.g(d.c), Net.g(d.n)]
	return []
func see(a: Array, r: float) -> void: cam(a[0] + a[1] * r * .55 + Vector3(-.55, 0, 0) * r + a[1].cross(Vector3.RIGHT) * r * .5, a[0])
func _process(dt: float) -> void:
	t += dt; fn += 1; v.update(dt, st); m.fx.tick(dt, Vector3.ZERO, fn)
	if t < .7: return
	match step:
		0: see(at("turret", 0), 620)
		1: snap("a_battery"); see(at("turret", 6), 620)
		2: snap("b_flank"); see(at("launcher", 0), 420)
		3: snap("c_launcher"); see(at("pd", 4), 130)
		4: snap("d_pd"); cam(Vector3(5200, 900, 2600), Vector3(2600, 0, 0)); st.spool = .5
		5: snap("e_bow"); st.spool = 0.; hole(Vector3(1300, 330, 330), 330); hole(Vector3(2300, 300, 200), 210); hole(Vector3(400, 200, 560), 200); cam(Vector3(2700, 1300, 1900), Vector3(1350, 150, 250))
		6: snap("f_holes"); dead.sort_custom(func(a, b): return v.cell_pos(a).distance_to(Vector3(1300, 0, 0)) < v.cell_pos(b).distance_to(Vector3(1300, 0, 0)))
		7: flip(dead.slice(0, dead.size() / 3))
		8: flip(dead.slice(dead.size() / 3, dead.size() * 3 / 5))
		9: snap("g_nano"); st.heat = 1.; cam(Vector3(300, 900, 2300), Vector3(-900, 0, 0))
		10: snap("h_heat"); get_tree().quit()
	t = .35 if step in [7, 8] else 0.; step += 1
