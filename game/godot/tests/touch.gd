extends Node
## The finger screen, driven by made-up fingers.   -- --hands OUTDIR PORT --touch [height in units: 800 tablet, 420 phone]
var main: Node3D; var dir := ""; var bad := 0; var n := 0
func check(c: bool, s: String) -> void: n += 1; bad += int(not c); print("HANDS %s %s" % ["ok  " if c else "FAIL", s])
func wait(t: float) -> void: await get_tree().create_timer(t).timeout
func snap(s: String) -> void: await wait(.15); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, s])
func px(p: Vector2) -> Vector2: return p * get_window().content_scale_factor
func down(i: int, p: Vector2, v := true) -> void: var e := InputEventScreenTouch.new(); e.index = i; e.position = px(p); e.pressed = v; Input.parse_input_event(e); Input.flush_buffered_events()
func move(i: int, a: Vector2, b: Vector2) -> void: var e := InputEventScreenDrag.new(); e.index = i; e.position = px(b); e.relative = px(b - a); Input.parse_input_event(e); Input.flush_buffered_events()
func tap(p: Vector2) -> void: down(0, p); await wait(.06); down(0, p, false); await wait(.12)
func btn(id: String) -> Vector2:
	for b in main.hud.tui.B: if b.id == id: return b.p
	check(false, "button %s is there" % id); return Vector2(-99, -99)
func press(root: Node, t: String) -> void:
	for b in root.find_children("*", "Button", true, false): if b.is_visible_in_tree() and b.text == t: await tap(b.get_global_rect().get_center()); return
	check(false, "'%s' can be pressed" % t)
func laid() -> void:                                 ## nothing on top of anything else, nothing off the screen, nothing too small to hit
	var T: TouchUI = main.hud.tui; var s := T.size; var near := []; var small := []
	for i in T.B.size():
		var a: Dictionary = T.B[i]; if a.r < 19: small.append(a.id)
		if not Rect2(Vector2.ZERO, s).grow(1).encloses(Rect2(a.p - Vector2(a.r, a.r), Vector2(a.r, a.r) * 2)): near.append(a.id + " off")
		if not main.inside.on and a.p.distance_to(T.stick) < a.r + T.sR: near.append(a.id + " on the stick")
		if T.bar_.grow(a.r - 1).has_point(a.p) and not main.inside.on: near.append(a.id + " on the throttle")
		for j in i: var b: Dictionary = T.B[j]; if a.p.distance_to(b.p) < a.r + b.r - 1: near.append("%s/%s" % [a.id, b.id])
	check(near.is_empty(), "%d buttons apart %s" % [T.B.size(), near]); check(small.is_empty(), "big enough for a finger %s" % [small])
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--hands"); dir = a[i + 1]; await wait(1.2); var H: Hud = main.hud; var T: TouchUI = H.tui; await snap("t0_menu"); await press(H.menu, "설정"); await wait(.4); await press(H.menu, "조작법"); await snap("t1_help"); check(H.helpp.visible, "help opens"); await tap(H.helpp.get_global_rect().get_center()); check(not H.helpp.visible, "a tap closes it")
	if OS.get_environment("HANDS") == "yard": await yard(H, int(a[i + 2])); return
	if OS.get_environment("HANDS") == "trip": await trip(H, T, int(a[i + 2])); return
	await press(H.menu, "함선"); await wait(.4); await press(H.menu, "개조"); await wait(.6); await snap("t2_dock"); check(H.dock.visible, "dock opens"); check(H.dock.col.size.y <= H.size.y, "dock fits: %d of %d" % [H.dock.col.size.y, H.size.y]); await press(H.dock, "뒤로")
	main.play("127.0.0.1", "시험", true, 6, int(a[i + 2]), 1, "strike", [], ""); while main.st.is_empty(): await get_tree().process_frame
	await wait(2.); laid(); await tap(btn("radar")); await wait(.4); check(bool(main.net.last().me.radar), "radar button"); await wait(2.5)
	# three fingers at once: steer, throttle, shoot
	down(0, T.stick); move(0, T.stick, T.stick + Vector2(T.sR, 0)); down(1, T.bar_.position + Vector2(9, 9)); await wait(.3); await tapn(2, btn("free")); await wait(.3); var m: Dictionary = main.net.last().me
	check(main.helm.x > .9 and absf(main.helm.y) < .05, "stick steers: %s" % main.helm); check(main.want > .95, "throttle up: %.2f" % main.want); check(bool(m.free), "guns free while steering"); check(bool(m.man), "the server steers by hand"); await snap("t3_fight")
	down(0, T.stick, false); down(1, Vector2.ZERO, false); await wait(.3); check(main.helm == Vector2.ZERO, "stick lets go"); check(main.want > .95, "throttle stays")
	# look, pinch
	var c := Vector2(H.cx, H.size.y * .5); var y0: float = main.yaw; down(0, c); move(0, c, c + Vector2(60, 0)); down(0, c, false); check(absf(main.yaw - y0) > .1, "drag looks around")
	var d0: float = main.dist; down(0, c - Vector2(30, 0)); down(1, c + Vector2(30, 0)); move(0, c - Vector2(30, 0), c - Vector2(60, 0)); move(1, c + Vector2(30, 0), c + Vector2(60, 0)); down(0, c, false); down(1, c, false); check(main.dist < d0 * .8, "pinch comes closer: %d to %d" % [d0, main.dist])
	# pick an enemy
	var k := -1; var at := Vector2.ZERO
	for t in main.st.trk:
		if t.get("alive", 1) == 0 or int(t.i) == int(main.net.last().me.tgt): continue
		main.look(t.get("pos", t.dir)); await wait(.2)
		for u in main.st.trk: if u.i == t.i: at = H.at(u.pos - main.cam.position if u.has("pos") else u.dir * 1e5)[0]
		k = int(t.i); break
	await tap(at); await wait(.5); check(k >= 0 and main.st.trk.any(func(t): return t.i == main.net.last().me.tgt), "tap picks a target: wanted %d, got %d" % [k, main.net.last().me.tgt]); 
	for w in 55: if not T.B.any(func(b): return b.id == "parts"): await wait(1.)
	var full := T.B.any(func(b): return b.id == "parts"); laid(); await snap("t4_target"); check(full, "parts offered at a full lock")
	for b in T.B: if b.id == "parts": await tap(b.p); await wait(.3); await snap("t5_parts"); check(H.parts.visible, "parts of the target"); var whole: Array = H.parts.get_children().filter(func(c): return c.visible and not c.disabled); await tap(whole[0].get_global_rect().get_center()); await wait(.4); check(int(main.net.last().me.part) >= 0, "a part is picked"); T.parts_on = false; break
	await tap(btn("phantom")); await wait(.4)
	# menu
	await tap(btn("menu")); await wait(.2); check(H.sheet.visible, "menu opens"); await snap("t6_menu"); await press(H.sheet, Gfx.choices()[2][1]); check(Gfx.level == Gfx.choices()[2][0], "quality changes"); await press(H.sheet, Gfx.choices()[1][1]); await press(H.sheet, "계속하기"); check(not H.sheet.visible, "and closes")
	# inside
	await tap(btn("inside")); await wait(1.2); check(main.inside.on, "goes to the bridge"); laid(); await snap("t7_bridge"); await tap(btn("seat")); check(not main.inside.seated, "stands up"); var dm: DeckMap = main.inside.map; await tap(btn("map")); await wait(.4); check(dm.on, "the deck map opens"); await snap("t7_map"); var hit_: Array = dm.hits.filter(func(h): return h[1] == "surgery"); if hit_.size(): await tap(hit_[0][0].get_center())
	await wait(.4); check(not main.inside.map.on and main.inside.map.dest == "surgery", "a tap on a room lights the way: " + main.inside.map.says()); main.inside.map.dest = ""; var p0: Vector3 = main.inside.pos; down(0, T.stick); move(0, T.stick, T.stick - Vector2(0, T.sR)); await wait(1.); down(0, T.stick, false); check(p0.distance_to(main.inside.pos) > .5, "walks %.1f m" % p0.distance_to(main.inside.pos)); y0 = main.inside.yaw; down(1, c); move(1, c, c + Vector2(80, 0)); down(1, c, false); check(absf(main.inside.yaw - y0) > .1, "looks around inside"); await tap(btn("inside")); check(not main.inside.on, "goes out")
	main.back(); check(H.sheet.visible, "back gesture opens the menu"); main.back(); check(not H.sheet.visible, "and closes it")
	print("HANDS DONE ", "PASSED %d" % n if bad == 0 else "FAILED %d of %d" % [bad, n]); main.net.quit_server(); get_tree().quit(bad)
func yard(H: Hud, port: int) -> void:                    ## a tablet has no server program: the numbers of a refit come from the server we meet on
	check(Net.alone(), "no server program here"); await press(H.menu, "함선"); await wait(.4); await press(H.menu, "개조"); await wait(.5); check(H.dock.cur.size() > 0, "the prototype needs nobody"); var g0: float = H.dock.cur.g; await press(H.dock, "돌격함"); await wait(1.); check(Net._refits.has("13010313") or Net._refits.size() > 1, "a preset arrives from the server: %s" % [Net._refits.keys()])
	await snap("y0_yard"); H.dock.choose([0, 1, 0, 1, 0, 1, 0, 1]); H.dock.choose([0, 1, 0, 1, 2, 3, 0, 2]); await wait(1.); check(H.dock.bopt[7] == 2 and H.dock.cur.g != g0 and H.dock.cur.power > 2001. and int(main.net._refits.has("01010101")) == 0, "only the newest of two quick choices is asked for"); var want: Array = H.dock.bopt.duplicate()
	var y := Net.yard; Net.yard = "127.0.0.1:9"; H.dock.choose([2, 3, 0, 1, 0, 1, 0, 1]); await wait(9.); check(H.dock.bopt == want and H.dock.sorry != "", "nobody answers: the old choice stays and it says so"); await snap("y1_nobody"); Net.yard = y
	main.play("127.0.0.1", "시험", false, 0, port, 1, "spine", want); for w in 60: if main.st.is_empty(): await wait(.1)
	check(main.st.size() > 0 and Array(main.net.design.opt).map(func(x): return int(x)) == want, "sails with the chosen ship"); print("HANDS DONE ", "PASSED %d" % n if bad == 0 else "FAILED %d of %d" % [bad, n]); get_tree().quit(bad)
func trip(H: Hud, T: TouchUI, port: int) -> void:     ## a voyage by touch: map, choose, leave, stop, dock
	main.play("127.0.0.1", "시험", true, 0, port, 1, "spine", [], "new"); while main.st.is_empty(): await get_tree().process_frame
	await wait(2.); laid(); await snap("v0_start"); await tap(btn("nav")); await wait(1.); check(H.berthb.visible, "docks from the strip"); await snap("v1_dock"); await tap(H.berthb.get_global_rect().get_center()); await wait(.6); check(H.dock.visible, "yard opens"); await snap("v2_yard"); await press(H.dock, "뒤로")
	await tap(btn("map")); await wait(.4); check(H.nav.mode == "sys", "map opens"); var z0: float = H.nav.zoom; var c: Vector2 = H.nav.area.get_center(); down(0, c - Vector2(20, 0)); down(1, c + Vector2(20, 0)); move(1, c + Vector2(20, 0), c + Vector2(90, 0)); down(0, c, false); down(1, c, false); check(H.nav.zoom > z0 + .5, "pinch zooms the map"); H.nav.zoom = z0; H.nav.mid_at = [0., 0., 0.]
	var L: ItemList = H.nav.list; for k in L.item_count: if L.get_item_text(k).strip_edges() == "달": L.ensure_current_is_visible(); await tap(L.get_global_rect().position + L.get_item_rect(k).get_center() - Vector2(0, L.get_v_scroll_bar().value))
	check(H.nav.sel[0] == "p", "the Moon is chosen: %s" % [H.nav.sel]); await snap("v3_map"); await press(H.nav, "별 지도"); await wait(.3); await snap("v4_stars")
	await press(H.nav, "블랙홀"); await wait(.3); check(H.nav.cat == 1 and L.item_count == 44, "black holes listed: %d" % L.item_count); await tap(L.get_global_rect().position + L.get_item_rect(1).get_center()); check(H.nav.star >= 0, "a black hole is chosen"); await press(H.nav, "4"); check(H.nav.hard == 4, "fold strength"); await wait(.3); await snap("v4b_holes"); check(H.nav._low() > 150., "room for what it says: %.0f" % H.nav._low()); await press(H.nav, "항성계 지도"); H.nav.sel = ["p", H.nav.sel[1]]; for k in Space.systems[0].bodies.size(): if Space.systems[0].bodies[k].name == "달": H.nav._pick(["p", k])
	await press(H.nav, "출발"); await wait(3.); check(int(main.net.last().nav.md) == 1, "the drive charges"); await snap("v5_charge"); for w in 40: if int(main.net.last().nav.md) != 2: await wait(1.)
	await wait(2.); check(int(main.net.last().nav.md) == 2, "under way"); laid(); await snap("v6_cruise"); await tap(btn("nav")); await wait(1.); check(int(main.net.last().nav.md) == 0, "stops from the strip")
	await wait(1.); H.nav.open("star"); H.nav.kind(4); await wait(.2); for q in Space.systems: if q.name == "히아데스성단": H.nav._pick(q.id)
	await press(H.nav, "3"); await press(H.nav, "공간 접기 시작"); await wait(1.5); check(int(main.net.last().nav.md) == 3, "space is gathered"); await snap("v7_gather"); for w in 40: if int(main.net.last().nav.md) != 4: await wait(.5)
	await wait(1.5); await tap(btn("nav")); await wait(.7); check(int(main.net.last().nav.fo) == 4, "folded harder from the strip"); laid(); await snap("v8_fold"); for w in 60: if int(main.net.last().nav.md) == 4: await wait(.5)
	await wait(2.); check(int(main.net.last().nav.sy) > 0, "arrived at %s" % Space.systems[int(main.net.last().nav.sy)].name); laid(); await snap("v9_there")
	print("HANDS DONE ", "PASSED %d" % n if bad == 0 else "FAILED %d of %d" % [bad, n]); main.net.quit_server(); get_tree().quit(bad)
func tapn(i: int, p: Vector2) -> void: down(i, p); await wait(.06); down(i, p, false)
