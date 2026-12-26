extends Node
## How a fight of many ships runs on the client: --brawl PORT BOTS SECONDS [OUTDIR]
## Without a server, always the same fight: --brawl far|same|near|arrive SHIPS SECONDS [OUTDIR] ["prof"]
##   far: hulls of every kind 5 to 60 km off, all in the picture; same: only cruisers; near: fifteen within 4 km; arrive: ten kinds not met before come at once
var main: Node; var kind := ""; var out := ""; var secs := 0.; var bots := 0
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--brawl"); bots = int(a[i + 2]); secs = float(a[i + 3]); out = a[i + 4] if a.size() > i + 4 else ""; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Gfx.frozen = not OS.has_environment("SHIP_EASE")          # frozen: the same number of points all the time, so that two runs can be compared
	if not a[i + 1].is_valid_int(): kind = a[i + 1]; make.call_deferred()
	else: main.play.call_deferred("127.0.0.1", "시험", true, bots, int(a[i + 1]), 0, "strike")
	while main.st.is_empty(): await get_tree().process_frame
	(func(): Engine.max_fps = 0).call_deferred(); var v := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(v, true)
	await get_tree().create_timer(WARM if kind else 25.).timeout; if a.has("prof"): await prof()
	if a.has("parts"): await parts()
	for w in OS.get_environment("BRAWL_OFF").split(",", false):          # without a part of it, to see what that part costs: hud, fx, main, ships, zoom
		match w:
			"hud": main.hud.process_mode = Node.PROCESS_MODE_DISABLED; main.hud.visible = false
			"fx": main.fx.visible = false
			"main": main.set_process(false)
			"ships": for x in main.ships.values(): x.visible = false
			"count":
				var K := {}
				for x in main.ships.values(): for n in x.find_children("*", "", true, false): K[n.get_class()] = K.get(n.get_class(), 0) + 1
				var T := 0; for x in main.ships.values(): for t in x.turrets + x.pds.values(): T += 1 + t.root.find_children("*", "", true, false).size()
				print("BRAWL nodes of ships ", K, ", of turrets ", T)
			"hide": for x in main.ships.values(): for t in x.turrets + x.pds.values(): t.root.visible = false
			"cut": for x in main.ships.values(): for t in x.turrets + x.pds.values(): t.root.get_parent().remove_child(t.root)
			"zoom": main.zoom.render_target_update_mode = SubViewport.UPDATE_DISABLED
	var F := []; var g := []; var c := []; var s := []; var t0 := Time.get_ticks_usec(); var last := t0; var seen := 0; var most := 0; var dr := 0; var late := 0.; var early := 0.; from = Net.now()
	while Time.get_ticks_usec() - t0 < secs * 1e6:
		await get_tree().process_frame; var u := Time.get_ticks_usec(); F.append((u - last) * .001); if come > 0. and Net.now() < come + 3.: late = maxf(late, F[-1])
		elif come == 0. and kind == "arrive": early = maxf(early, F[-1])
		last = u; g.append(RenderingServer.viewport_get_measured_render_time_gpu(v)); c.append(RenderingServer.viewport_get_measured_render_time_cpu(v) + RenderingServer.get_frame_setup_time_cpu()); s.append(Performance.get_monitor(Performance.TIME_PROCESS) * 1000.); seen = main.ships.size(); most = maxi(most, seen); dr = maxi(dr, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
		if out and kind and pics < 2 and F.size() == 40: pics = 2; get_viewport().get_texture().get_image().save_png(out + "/brawl_%s_mid.png" % kind); last = Time.get_ticks_usec()
	var sec := []; var acc := 0.; var n_ := 0
	for x in F:
		acc += x; n_ += 1
		if acc >= 1000.: sec.append("%d" % n_); acc = 0.; n_ = 0
	s.sort(); print("BRAWL script and scene in a frame: %.1f ms" % s[s.size() / 2])
	print("BRAWL frames in each second: ", " ".join(sec))
	for q in [F, g, c]: q.sort()
	var p := func(q: Array, k: float) -> float: return q[int(k * (q.size() - 1))]
	print("BRAWL %s %d bots, %d ships shown (most %d): %.0f fps middling, frame 50%% %.1f  99%% %.1f  worst %.1f ms, gpu %.1f / %.1f, cpu %.1f, draws %d, vram %d MB" % [kind, bots, seen, most, 1000. / p.call(F, .5), p.call(F, .5), p.call(F, .99), F[-1], p.call(g, .5), p.call(g, .99), p.call(c, .5), dr, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576])
	if kind == "arrive": print("BRAWL worst frame before the ten came %.1f ms, in the three seconds after %.1f ms" % [early, late])
	if out: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out + "/brawl_%s%d.png" % [kind, bots])
	get_tree().quit()

const WARM := 9.; const HZ := 20; var from := 1e18; var come := 0.; var pics := 0
var S: Array = []; var steps: Array = []; var at := 0; var t_ := 0.; var extra: Array = []; var bytes := 0
func v3(v: Vector3, n := 2) -> String: var f := "[%%.%df,%%.%df,%%.%df]" % [n, n, n]; return f % [v.x, v.y, v.z]
func q4(q: Quaternion) -> String: return "[%.5f,%.5f,%.5f,%.5f]" % [q.w, q.x, q.y, q.z]
func text(k: int) -> String: return FileAccess.get_file_as_string("res://title_%s.json" % Fleet.TITLE[k])
func make() -> void:
	## writes down, before the clock runs, every word a server would send: twenty times a second, as text, so that reading it costs what it costs in a game
	var R := RandomNumberGenerator.new(); R.seed = 11; seed(5); var L := []; var kinds := [0]; for k in Fleet.TITLE.size(): if k: kinds.append(k)
	if kind == "arrive": kinds = kinds.slice(0, 20) + kinds.slice(20)
	for i in bots:
		var new: bool = kind == "arrive" and i >= bots - 10; var k: int = 0 if kind == "same" else kinds[20 + i - (bots - 10)] if new else kinds[1 + i % (19 if kind == "arrive" else 29)]; var near: bool = kind == "near" and i < 15; if near and k == 1: k = 0
		var d := R.randf_range(900., 4000.) if near else 5000. * pow(12., (float(i * 17 % bots) / maxf(1., bots - 1.))); if k == 1: d = maxf(d, 30000.)
		var az := R.randf_range(-.56, .56); var el := R.randf_range(-.2, .26); if near: az = -.5 + (i % 5) * .25; el = -.18 + (i / 5) * .18; d = 1500. + 160. * i
		var q := Quaternion.from_euler(Vector3(R.randf_range(-.4, .4), R.randf_range(-.4, .4), R.randf_range(-3., 3.)))
		var D: Dictionary = JSON.parse_string(text(k)); var tur := 0; for m in D.mods: tur += int(m.type == "turret")
		var N := [int(D.n[0]), int(D.n[1]), int(D.n[2])]; var cells: PackedByteArray = D.cells.to_ascii_buffer(); var skin := []          # the outermost cell above each place on the deck
		for x in N[0]: for y in range(N[1] / 3, N[1] * 2 / 3): for z in range(N[2] - 1, -1, -1): var j: int = (x * N[1] + y) * N[2] + z; if cells[j] != 97: skin.append(j); break
		S.append({id = 100 + i, k = k, c = int(D.c), D = D, p = Vector3(cos(az) * cos(el), sin(az) * cos(el), sin(el)) * d, v = Vector3(R.randf_range(-40, 40), R.randf_range(-40, 40), R.randf_range(-20, 20)) * (d / 9000.), q = q, w = R.randf_range(-.04, .04), tur = tur, new = new, skin = skin, N = N, cell = float(D.cell), ver = 1, cells = cells, thr = R.randf_range(.1, 1.), dead = 1e9, ph = R.randf() * 9.})
		if not L.has(k): L.append(k)
	for i in [3, 8, 14]: if i < S.size() and S[i].k != 1: S[i].dead = WARM + 2. + i
	var first := [text(0), "{\"t\":\"hello\",\"i\":1}"]; var D0: Dictionary = JSON.parse_string(text(0)); first.append(mask(1, D0)); var known := [0]; var mods0 := []; for m in D0.mods: mods0.append("[1.00,1]")
	var tn: int = D0.mods.filter(func(m): return m.type == "turret").size(); var own := []; for k in tn: own.append("[%d,%.3f,%.3f,1.00,1,1,0,101]" % [D0.mods.find_custom(func(m): return m.type == "turret") + k, .3 * k, .2])
	for s in S: if not s.new: join(first, s, known)
	var shells := []; var darts := []; var n := int((WARM + secs + 6.) * HZ); var ids := 1; var sent := false
	for i in n:
		var t := i / float(HZ); var M := [] if i else first; var arrived: bool = t > WARM + secs * .4
		if arrived and not sent: sent = true; for s in S: if s.new: join(M, s, known)
		var J := "{\"t\":\"s\",\"k\":%d,\"me\":{\"i\":1,\"p\":[0.00,0.00,0.00],\"v\":[0.00,0.00,0.00],\"q\":[1.0,0.0,0.0,0.0],\"w\":[0.0,0.0,0.0],\"e\":0.800,\"em\":1.000,\"thr\":0.500,\"g\":1.000,\"gm\":1.900,\"spool\":0.00,\"dark\":0.00,\"ammo\":500,\"alive\":1,\"dead\":0.0,\"kills\":0,\"brk\":0,\"ret\":0.00,\"tgt\":101,\"part\":-1,\"radar\":1,\"free\":1,\"match\":0,\"gun\":0,\"gerr\":-1.0,\"steer\":1.00,\"tur\":[" % i + ",".join(own) + "],\"c\":0,\"heat\":0.300,\"hot\":0,\"mis\":20,\"mrl\":0.0,\"que\":0,\"fld\":0.00,\"load\":0.00,\"col\":0.0,\"win\":0.00,\"debt\":0.000,\"mat\":0.000,\"grown\":0,\"eat\":-1,\"pcd\":0,\"field\":0,\"inertia\":0,\"nano\":0,\"oracle\":0,\"wt\":0.00,\"wf\":0.00,\"wcd\":0.0,\"wto\":-1,\"man\":0,\"nl\":1,\"nc\":1,\"trl\":0.0,\"trn\":0,\"fuse\":0.00,\"jam\":0,\"xo\":0,\"dt\":0.00,\"dcd\":0.0,\"flt\":[],\"dgr\":[],\"hl\":1.000,\"mods\":[" + ",".join(mods0) + "]},\"trk\":["
		var T := []; var on := S.filter(func(s): return not s.new or sent)
		for s in on:
			var p: Vector3 = s.p + s.v * t; var q: Quaternion = Quaternion(Vector3(0, 0, 1), s.w * t) * s.q; var tur := []; for k in s.tur: tur.append("[%.3f,%.3f]" % [sin(t * .3 + s.ph + k) * 1.5, .3 + .2 * sin(t * .5 + k)])
			var mods := []; if s.id < 112: for k in s.D.mods.size(): mods.append("[1.00,1]")
			T.append("{\"i\":%d,\"l\":%d,\"lk\":%d,\"b\":" % [s.id, 4 if mods.size() else 3, int(s.id < 103)] + v3(p.normalized(), 5) + ",\"p\":" + v3(p, 1) + ",\"v\":" + v3(s.v) + ",\"s\":3.0,\"sol\":0.900,\"pq\":1.00,\"q\":" + q4(q) + ",\"n\":\"%s\",\"c\":%d,\"alive\":%d,\"thr\":%.2f,\"spool\":0.00,\"heat\":0.40,\"fld\":0.00,\"win\":0.00,\"debt\":0.00,\"tur\":[" % ["BOT %d" % s.id, s.c, int(t < s.dead), s.thr] + ",".join(tur) + "]" + (",\"mods\":[" + ",".join(mods) + "]" if mods.size() else "") + "}")
			if t < s.dead and s.tur and R.randf() < 1.2 / HZ:          # it fires, and a shell is on its way
				var e: Dictionary = on[R.randi() % on.size()]; var d: Vector3 = ((e.p if e != s and e.id % 3 else Vector3(0, 0, 60)) - p); ids += 1; shells.append([ids, p, d.normalized() * 3500., t + minf(d.length() / 3500., 9.), e, R.randi() % 12 == 0])
				M.append("{\"t\":\"e\",\"y\":\"fire\",\"f\":%d,\"o\":%d,\"m\":%d,\"n\":0,\"sp\":0,\"a\":[0,0,0],\"b\":[0,0,0]}" % [s.id, e.id, s.D.mods.find_custom(func(m): return m.type == "turret")])
			if s.dead > t and s.dead <= t + 1. / HZ: M.append("{\"t\":\"e\",\"y\":\"killed\",\"f\":1,\"o\":%d,\"m\":-1,\"n\":0,\"sp\":0,\"a\":[0,0,0],\"b\":[0,0,0]}" % s.id)
			if t < s.dead and s.id % 4 == 0 and R.randf() < .5 / HZ and darts.size() < 60:
				for k in 4: ids += 1; darts.append([ids, p, Vector3(R.randf_range(-300, 300), R.randf_range(-300, 300), R.randf_range(-300, 300)) - p.normalized() * 700., t + R.randf_range(4., 9.), 2 if s.id % 8 else 0])
				var li: int = s.D.mods.find_custom(func(m): return m.type == "launcher"); if li >= 0: M.append("{\"t\":\"e\",\"y\":\"launch\",\"f\":%d,\"o\":1,\"m\":%d,\"n\":4,\"sp\":0,\"a\":[0,0,0],\"b\":[0,0,0]}" % [s.id, li])
		for h in shells:
			if t < h[3]: continue
			var e: Dictionary = h[4]; if e.skin.is_empty(): continue          # it strikes: a hole, or it glances off
			var j: int = e.skin[R.randi() % e.skin.size()]; var N: Array = e.N; var c: Vector3 = Vector3(j / (N[1] * N[2]) + .5 - N[0] * .5, (j / N[2]) % N[1] + .5 - N[1] * .5, j % N[2] + .5 - N[2] * .5) * e.cell; var gone := []
			if R.randf() < .5: for x in [-1, 0, 1]: for y in [-1, 0, 1]: for z in [-1, 0]: var u: int = j + (x * N[1] + y) * N[2] + z; if u >= 0 and u < e.cells.size() and e.cells[u] != 97 and absi(x) + absi(y) - z < 3: e.cells[u] = 97; gone.append(u)
			if gone.size(): e.ver += 1; M.append("{\"t\":\"flip\",\"i\":%d,\"ver\":%d,\"f\":[%s]}" % [e.id, e.ver, ",".join(gone)])
			M.append("{\"t\":\"e\",\"y\":\"hit\",\"f\":1,\"o\":%d,\"m\":-1,\"n\":%d,\"sp\":%d,\"a\":%s,\"b\":%s,\"d\":[0,0,1]}" % [e.id, gone.size(), int(h[5]), v3(c, 1), v3(c - Vector3(0, 0, e.cell * 1.5), 1)])
		shells = shells.filter(func(h): return h[3] > t)
		for h in darts: if t >= h[3]: M.append("{\"t\":\"e\",\"y\":\"intercept\",\"f\":1,\"o\":1,\"m\":0,\"n\":0,\"sp\":0,\"a\":%s,\"b\":%s}" % [v3(h[1], 1), v3(h[2], 1)])
		darts = darts.filter(func(h): return h[3] > t); var P := []; var Q := []
		for h in shells: h[1] += h[2] / HZ; P.append("[%d,%.0f,%.0f,%.0f,%.0f,%.0f,%.0f,0,%d]" % [h[0], h[1].x, h[1].y, h[1].z, h[2].x, h[2].y, h[2].z, int(h[5])])
		for h in darts: h[1] += h[2] / HZ; var a: Vector3 = (-h[1] * .02 - h[2] * .3).limit_length(200.) / HZ; h[2] += a; a = a.normalized(); Q.append("[%d,%.0f,%.0f,%.0f,%.0f,%.0f,%.0f,%.2f,%.2f,%.2f,%d,0]" % [h[0], h[1].x, h[1].y, h[1].z, h[2].x, h[2].y, h[2].z, a.x, a.y, a.z, h[4]])
		M.append(J + ",".join(T) + "],\"pr\":[" + ",".join(P) + "],\"ms\":[" + ",".join(Q) + "],\"cr\":[],\"la\":[],\"ph\":[]}"); steps.append([M, sent]); bytes = maxi(bytes, M[-1].length())
	print("BRAWL %d ships of %d kinds, %d steps, the longest message %d kB" % [S.size(), L.size(), n, bytes / 1024]); S.clear(); main.net.server_pid = -1; t_ = Net.now(); set_process(true); seed(3)
func join(M: Array, s: Dictionary, known: Array) -> void:
	if not known.has(s.k): known.append(s.k); M.append(text(s.k))
	M.append(mask(s.id, s.D))
func mask(id: int, D: Dictionary) -> String:
	var c: PackedByteArray = D.cells.to_ascii_buffer(); var h := PackedByteArray()
	for i in range(0, c.size(), 4):
		var v := 0; for k in 4: if i + k < c.size() and c[i + k] != 97: v |= 1 << k
		h.append(v + 48 if v < 10 else v + 87)
	return "{\"t\":\"mask\",\"i\":%d,\"c\":%d,\"ver\":1,\"b\":\"" % [id, int(D.c)] + h.get_string_from_ascii() + "\"}"
func _process(_dt: float) -> void:
	if steps.is_empty(): return
	while at < steps.size() and Net.now() - t_ >= at / float(HZ):
		for x in steps[at][0]: main.net.hear(x.to_utf8_buffer())
		if steps[at][1] and come == 0.: come = Net.now()
		at += 1
	main.net.play_events(); if main.started: main.yaw = 0.; main.pitch = .02
func prof() -> void:
	## what each part of a frame's script costs
	var time := func(n: String, f: Callable, k := 30) -> void:
		var t := Time.get_ticks_usec(); for i in k: f.call()
		print("PROF %-14s %.3f ms" % [n, (Time.get_ticks_usec() - t) * .001 / k])
	var last: PackedByteArray = steps[at - 1][0][-1].to_utf8_buffer(); time.call("parse", func(): JSON.parse_string(last.get_string_from_utf8())); time.call("state", main.net.state); var st: Dictionary = main.net.state(); var m: Dictionary = st.me
	time.call("ships", func(): for t in st.trk: if t.l >= 3 and t.has("rot") and main.ships.has(t.i): main.ships[t.i].update(.001, t, t.pos.length()))
	time.call("own ship", func(): main.ships[main.my_id].update(.001, m)); time.call("fx", func(): main.fx.tick(.0001, m.vel, main.frame_no)); time.call("main", func(): main._process(.0001)); print("PROF fx: %d cards %d jets %d lights %d late %d bits %d trails %d tracers %d children" % [main.fx.cards.size(), main.fx.jets.size(), main.fx.lights.size(), main.fx.late.size(), main.fx.bits.size(), main.fx.trails.size(), main.fx.tracers.size(), main.fx.get_child_count()])
	print("PROF nodes %d objects %d" % [Performance.get_monitor(Performance.OBJECT_NODE_COUNT), Performance.get_monitor(Performance.OBJECT_COUNT)]); await gpu()
func gpu() -> void:
	var v := get_viewport().get_viewport_rid(); var V: Array = main.ships.values(); steps.clear(); main.set_process(false)
	var look := func(n: String) -> void:
		for i in 6: await get_tree().process_frame
		var g := []; var c := []; for i in 40: await get_tree().process_frame; g.append(RenderingServer.viewport_get_measured_render_time_gpu(v)); c.append(RenderingServer.viewport_get_measured_render_time_cpu(v) + RenderingServer.get_frame_setup_time_cpu())
		g.sort(); c.sort(); print("PROF without %-12s gpu %.2f cpu %.2f draws %d tris %d" % [n, g[20], c[20], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	await look.call("nothing"); main.zoom.render_target_update_mode = SubViewport.UPDATE_DISABLED; await look.call("zoom"); main.hud.visible = false; await look.call("+hud"); main.fx.visible = false; await look.call("+fx"); main.sun.shadow_enabled = false; await look.call("+shadow")
	for s in V: for t in s.turrets + s.pds.values(): t.root.visible = false
	await look.call("+turrets"); for s in V: if s.fitout: s.fitout.visible = false
	await look.call("+fitout"); for s in V: s.lamp.visible = false; s.muzzle_light.visible = false
	await look.call("+lamps"); for s in V: for g in s.guts: g.visible = false
	await look.call("+guts"); for s in V: for p in s.plumes + s.puffs: p.visible = false
	await look.call("+plumes"); for s in V: s.hull.visible = false
	await look.call("+hulls"); for s in V: s.visible = false
	await look.call("+ships"); get_tree().quit()

func parts() -> void:
	## the frame while the fight goes on, with one thing after another taken out (and left out)
	var look := func(n: String) -> void:
		for i in 5: await get_tree().process_frame
		var L := []; var u := Time.get_ticks_usec(); var t0 := u
		while u - t0 < 1.3e6: await get_tree().process_frame; var w := Time.get_ticks_usec(); L.append((w - u) * .001); u = w
		L.sort(); print("PARTS %-12s %.1f ms" % [n, L[L.size() / 2]])
	var V: Array = main.ships.values(); var drop := func(L: Array) -> void: for n in L: if is_instance_valid(n) and n.get_parent(): n.get_parent().remove_child(n)
	await look.call("all"); main.hud.visible = false; await look.call("hud hidden"); main.hud.process_mode = Node.PROCESS_MODE_DISABLED; await look.call("hud asleep")
	for s in V: drop.call(s.turrets.map(func(t): return t.root) + s.pds.values().map(func(t): return t.root))
	await look.call("turrets"); for s in V: drop.call(s.guts)
	await look.call("guts"); for s in V: drop.call(s.find_children("*", "GPUParticles3D", true, false))
	await look.call("particles"); for s in V: drop.call([s.fitout])
	await look.call("fitout"); for s in V: drop.call(s.plumes + s.puffs + s.small)
	await look.call("plumes"); for s in V: drop.call([s.lamp, s.muzzle, s.muzzle_light])
	await look.call("lights"); main.fx.visible = false; await look.call("fx hidden"); for s in V: drop.call([s.hull])
	var N := {hull = V.reduce(func(q, s): return q + s.hull.get_child_count(), 0), pods = 0, blocks = 0, other = 0}; for s in V: for n in s.get_children(): N["pods" if n in s.pods else "blocks" if n is MultiMeshInstance3D else "other"] += 1 + n.find_children("*", "", true, false).size()
	await look.call("hulls"); print("PARTS left ", N); for s in V: drop.call(s.pods)
	await look.call("pods"); for s in V: drop.call(s.get_children())
	await look.call("rest of ships"); steps.clear(); await look.call("no news"); main.set_process(false); await look.call("main"); get_tree().quit()
