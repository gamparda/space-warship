extends Node
## Close-ups of damage without a server.  godot --path game/godot -- --damage OUTDIR
var m: Node; var v: ShipView; var n := 0; var out := ""; var alive: PackedByteArray; var t := 0.; var st: Dictionary; var ver := 1
func _ready() -> void:
	m = get_parent(); m.set_process(false); m.hud.visible = false; m.show_title(0); v = m.title[0]; var a := OS.get_cmdline_user_args(); out = a[a.find("--damage") + 1]; alive = v.alive.duplicate(); v.sync(state()); v.set_meta("vel", Vector3.ZERO)
	var mods := []; var tur := []
	for i in v.D.mods.size(): mods.append([1., 1]); if v.D.mods[i].type == "turret": tur.append([.5, .3])
	st = {thr = 0., spool = 0., mods = mods, tur = tur}
func state() -> Dictionary: return {ver = ver, full = ver, live = alive, flips = []}
func hole(p: Vector3, r: float) -> void:
	for i in alive.size(): if alive[i] and v.cell_pos(i).distance_to(p) < r: alive[i] = 0
	ver += 1; m._shatter(v, v.sync(state()), Vector3.ZERO); m.fx.flash(p, Vector3.ZERO, 60, .4, Color(1, .7, .4, 5), 12, v); m.fx.sparks(v, p, p.normalized(), 26, 34, 1.4, .55, Color(1, .42, .14), 24, false, 6)
func cam(p: Vector3, l: Vector3) -> void: m.cam.look_at_from_position(p, l); m.fx.cam_pos = p
func snap(k: String) -> void: get_viewport().get_texture().get_image().save_png(out + "/dmg_" + k + ".png"); print("SHOT ", k)
func _process(dt: float) -> void:
	t += dt; n += 1; v.update(dt, st); m.fx.tick(dt, Vector3(0, 0, 0), n)
	if n == 1: cam(Vector3(118, 62, 60), Vector3(66, 4, 6))
	if n == 10: snap("a_clean"); hole(Vector3(62, 18, 16), 9); hole(Vector3(85, 5, 24), 6); hole(Vector3(35, -12, 14), 7); t = 0; n = 11
	if n > 11 and n < 10000 and t > .5: snap("b_fresh"); n = 10000
	if n > 10000 and n < 20000 and t > 5: snap("c_cooled"); st.thr = 1.; for i in 1: st.mods[_id("TUR_FU")] = [0., 1]; hole(Vector3(-32, 12, -10), 13); cam(Vector3(-255, 70, 120), Vector3(-60, 0, 0)); n = 20000; t = 0
	if n > 20000 and n < 30000 and t > .9: snap("d_stern"); cam(Vector3(95, 48, 26), Vector3(72, 26, 0)); n = 30000; t = 0
	if n > 30000 and n < 40000 and t > 1.5:
		snap("e_turret"); seed(3)
		for q in 9: var x := -40. + q * 14.; var a := Vector3(x, 60., -20. + q * 7.); var b := v.near_hull(a); m.fx.impact(v, b, b, Vector3.UP, [1., 1.5, 3.2][q % 3], q % 4 == 0, false, false)
		cam(Vector3(60, 95, 60), Vector3(20, 15, 0)); n = 40000; t = 0
	if n > 40000 and t > 11.: snap("f_scars"); print("scars ", v.scars.size()); get_tree().quit()
func _id(k: String) -> int:
	for i in v.D.mods.size(): if v.D.mods[i].name == k: return i
	return -1
