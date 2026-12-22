extends Node
## Titan against a strike group. Answers the warnings by itself and saves pictures.  godot --path game/godot -- --strike OUTDIR PORT [idle]
var main: Node; var t := 0.; var out := ""; var total := 0.; var port := 8090; var idle := false; var shot := {}; var ev := {}; var fr: Array[float] = []; var on := false; var nt := 0.; var seen := {}; var most := 0; var guns := 0
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--strike"); out = a[i + 1]; port = int(a[i + 2]); idle = a.has("idle"); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	main.net.event.connect(func(e):
		var k: String = e.y + ("4" if e.sp == 4 else "1" if e.sp == 1 and e.y == "hit" else "") + ("_me" if e.o == main.net.me and e.y in ["hit", "disabled"] else ""); ev[k] = ev.get(k, 0) + 1
		if e.y == "hit" and e.sp == 4 and e.o == main.net.me: get_tree().create_timer(.12).timeout.connect(snap.bind("s4_torphit"))
		if e.y == "boom" and e.o != main.net.me: get_tree().create_timer(.1).timeout.connect(snap.bind("s5_canister")))
func snap(n: String) -> void:
	if OS.get_cmdline_user_args().has("many"): n = "many_" + n
	if idle: n += "_idle"
	if shot.has(n): return
	shot[n] = true; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out + "/" + n + ".png"); print("SHOT ", n, " t=%.1f" % total)
func _process(dt: float) -> void:
	total += dt
	if not on and total > 1: on = true; main.play("127.0.0.1", "시험", true, 24 if OS.get_cmdline_user_args().has("many") else 4, port, 1, "strike")
	if main.st.is_empty(): return
	t += dt; nt -= dt; if t > 2: fr.append(dt)
	var m: Dictionary = main.st.me; var g: Dictionary = main.target(); var tp := 99.; var gun := 99.
	if not idle and t > 6 and t < 7 and m.thr < .5 and nt <= 0: main.act("full"); nt = .5
	if t > 1 and not m.radar and nt <= 0: main.act("radar"); nt = .5
	var nl := 0; for k in main.st.trk: nl += int(k.get("lk", 0) and k.l >= 3 and k.get("alive", 1) != 0)
	most = maxi(most, nl); var on := {}; for u in m.tur: if u[5] and u[7] >= 0: on[int(u[7])] = 1
	guns = maxi(guns, on.size()); if nl >= 12 and on.size() >= 4: snap("m1_locks")
	if OS.get_cmdline_user_args().has("many") and not idle and t > 9 and not m.free and nt <= 0: main.act("free"); nt = .5
	for d in m.dgr:
		if d.k == 2: tp = minf(tp, d.t)
		else: gun = minf(gun, d.t)
		seen[int(d.k)] = seen.get(int(d.k), 0) + 1
	if gun < 9 and gun > 7: if g.has("pos"): main.look(g.pos); snap("s1_warning")
	if gun < 3 and m.fld > .5: snap("s2_field")
	if tp < 6: snap("s3_torpedo")
	if g.get("l", 0) >= 3 and int(g.c) == 2 and g.pos.length() < 3e4: snap("s6_raider")
	if g.get("l", 0) >= 3 and int(g.c) == 3: snap("s7_lancer")
	if nt <= 0 and m.alive:
		nt = .4
		if gun < 20: main.act("threat") if int(m.tgt) != int(m.dgr[0].i) and gun < 90 else null
		elif g.is_empty() or g.get("alive", 1) == 0: main.act("target")
		if not idle:
			if not m.free: main.act("free")
			elif gun < 6.5 and not m.field and m.col <= 0: main.act("field")
			elif gun > 90 and m.field: main.act("field")
			elif tp < 15 and not m.oracle: main.act("oracle")
			elif tp < 8 and m.pcd <= 0: main.act("phantom")
			elif m.mrl <= 0 and g.get("l", 0) >= 3: main.act("missile")
	if total > 46 and not seen.has("w0") and not idle and m.e > .6 and m.dark <= 0 and not m.hot and g.has("pos") and g.pos.length() > 4e4 and nt < .3: main.look(g.pos); main.act("warp"); seen.w0 = total; seen.d0 = g.pos.length(); nt = 9.
	if seen.has("w0") and m.wt > 0 and m.wt < .9: snap("w1_charge")
	if seen.has("w0") and m.wcd > 38.6 and m.wcd < 39.6: snap("w2_arrive")
	if seen.has("w0") and m.wcd > 0 and m.wcd < 36.5 and not seen.has("w1"): seen.w1 = 1; snap("w3_beside"); print("WARP %.0f km -> %.0f km" % [seen.d0 / 1000, g.pos.length() / 1000 if g.has("pos") else -1.])
	if total > 78:
		var s := fr.duplicate(); s.sort(); var sum := 0.; for x in s: sum += x
		print("STRIKE locks %d guns on %d ships" % [most, guns]); print("STRIKE DONE fps avg %.0f slowest 1%% %.0f worst %.0f ms, alive %d kills %d heat %.2f, warnings %s events %s" % [s.size() / sum, 1. / s[int(s.size() * .99)], s[-1] * 1000, m.alive, m.kills, m.heat, seen, ev]); main.net.quit_server(); get_tree().quit()
