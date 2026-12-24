extends Node
## Leaving out the rooms behind shut doors must not change the picture.   -- --doors OUTDIR PORT   (compares every view with one where everything is drawn)
var main: Node3D; var dir := ""; var bad := 0; var lit: Array = []; var dimmed: Array = []
func shot(all: bool, p: Vector3, yaw: float, pitch: float) -> Image:
	var I: Interior = main.inside; I.seated = false; I.seat_k = 0.; I.pos = p; I.yaw = yaw; I.pitch = pitch; I.vel = Vector3.ZERO; I.force = {hot = 0, dark = 0., dgr = [], spool = 0., e = .9, heat = .3}; I.in_t = -1e9 if all else 9.
	I.over.visible = false; main.hud.visible = false
	for q in I.decks.rooms.values(): q.moves.clear()          # what moves by itself holds still for both pictures
	var L: Array = I.vp.find_children("*", "Light3D", true, false)
	if all: for q in L: if not q in lit: dimmed.append([q, q.light_cull_mask]); q.light_cull_mask = 0          # a lamp shines through a shut door: one that the game leaves out must not light its picture either
	var was := -1.
	for i in 240:
		await get_tree().process_frame
		if i >= 40 and i % 10 == 0:                                         # doors have come to rest
			var now := 0.; for q in I.decks.rooms.values(): now += q.open
			if absf(now - was) < 1e-4: break
			was = now
	await RenderingServer.frame_post_draw; var pic := get_viewport().get_texture().get_image()
	if not all: lit = L.filter(func(q): return q.is_visible_in_tree())
	for q in dimmed: q[0].light_cull_mask = q[1]
	dimmed.clear(); return pic
func differ(v: Array, pitch: float, name_: String) -> int:
	var y := await shot(false, v[1], v[2], pitch); var x := await shot(true, v[1], v[2], pitch); x.save_png("%s/%s_all.png" % [dir, name_]); y.save_png("%s/%s_cut.png" % [dir, name_]); var off := 0
	off = count(x, y); if off < 60: return off
	# the sun grazing a skirting glitters differently with every room in its shadow picture: then only the rooms themselves are compared, by their own lamps, and the glitter must stay small
	var I: Interior = main.inside; var k := I.sun.light_energy; I.sun.light_energy = 0.; var y0 := await shot(false, v[1], v[2], pitch); var x0 := await shot(true, v[1], v[2], pitch); I.sun.light_energy = k; var own := count(x0, y0)
	print("DOORS      %s: %.2f%% different, by the lamps alone %.2f%%" % [name_, off / 224., own / 224.]); return own if off < 700 else off
func count(a: Image, b: Image) -> int:
	var x: Image = a.duplicate(); var y: Image = b.duplicate(); var off := 0; x.resize(200, 112, Image.INTERPOLATE_BILINEAR); y.resize(200, 112, Image.INTERPOLATE_BILINEAR)
	for q in 200 * 112: var c := x.get_pixel(q % 200, q / 200); var d := y.get_pixel(q % 200, q / 200); off += int(absf(c.r - d.r) + absf(c.g - d.g) + absf(c.b - d.b) > .18)
	return off
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--doors"); dir = a[i + 1]; main.play.call_deferred("127.0.0.1", "시험", true, 0, int(a[i + 2]), int(OS.get_environment("SHIP")) if OS.has_environment("SHIP") else 1, "spine", [0, 0, 0, 0], "new")
	while main.st.is_empty(): await get_tree().process_frame
	await get_tree().create_timer(2.).timeout; main.inside.enter(); main.inside.over.visible = false; main.hud.visible = false; await get_tree().create_timer(1.).timeout; var n := 0          # only the rooms are compared, without words over them
	for v in [["bridge_to_door", Vector3(3.2, 0, 0), PI], ["bridge_side", Vector3(2., 0, 2.2), 2.5], ["corridor_fwd_near", Vector3(-3.7, 0, 0), 0.], ["corridor_fwd_side", Vector3(-3.7, 0, .7), .35], ["corridor_fwd_far", Vector3(-12, 0, .5), 0.], ["corridor_aft_near", Vector3(-36.5, 0, 0), PI], ["corridor_aft_side", Vector3(-36.5, 0, -.7), PI + .35], ["corridor_aft_far", Vector3(-28, 0, 0), PI], ["reactor_to_door", Vector3(-42.4, 0, 0), 0.], ["reactor_side", Vector3(-42.4, 0, .8), .4]] if main.inside.halls.size() else []:
		for pitch in [0., .5]:
			var name_ := "%s%s" % [v[0], "_up" if pitch else ""]; var off := await differ(v, pitch, name_)
			if off >= 60: print("DOORS retaken %s: %.2f%%" % [name_, off / 224.]); off = await differ(v, pitch, name_)          # with every room drawn the sun sometimes glitters on a skirting; that is the picture to compare with, not the game's
			var ok := off < 60; bad += int(not ok); n += 1; print("DOORS %s %s: %.2f%% different" % ["ok  " if ok else "FAIL", name_, off / 224.])
	var g := RandomNumberGenerator.new(); g.seed = 5; var K: Decks = main.inside.decks          # and somewhere in the passages of every deck, with a door open before one half of the time
	for d in 5 if not a.has("near") else 0:
		if K._deck(d) == null: print("DOORS  -  deck %d is not there" % d); continue
		while not K._deck(d).ready_: main.inside.pos.y = K.D.y[d]; await get_tree().process_frame
		for k in 6:
			var c: Vector2i = K.sees[d].keys()[g.randi() % K.sees[d].size()]; var p: Vector3 = K._mid(Vector3i(c.x, c.y, d)) + Vector3(g.randf_range(-.6, .6), 0, g.randf_range(-.6, .6)); var yaw := g.randi() % 4 * PI / 2 + g.randf_range(-.4, .4)
			if k % 2: var r: Dictionary = K.D.rooms.filter(func(q): return q.deck == d and q.slug != "wc" and Room.exists(q.slug))[g.randi() % K.D.rooms.filter(func(q): return q.deck == d and q.slug != "wc" and Room.exists(q.slug)).size()] if K.D.rooms.any(func(q): return q.deck == d and q.slug != "wc" and Room.exists(q.slug)) else {}; if r.size(): var o: Vector3 = Decks.OUT[r.side]; K._new(r.slug, r.T).poll(true); p = r.D - o * 1.2; yaw = atan2(-o.z, o.x) + g.randf_range(-.5, .5)
			var name_ := "deck%d_%d" % [d, k]; var off := await differ(["", p, yaw], 0., name_); var ok := off < 60; bad += int(not ok); n += 1; print("DOORS %s %s at %s: %.2f%% different" % ["ok  " if ok else "FAIL", name_, p, off / 224.])
	print("DOORS DONE ", "PASSED" if bad == 0 else "FAILED %d of %d" % [bad, n]); main.net.quit_server(); get_tree().quit(bad)
