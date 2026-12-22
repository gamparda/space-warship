extends Node
## Travels by itself through the real screens and keys.  godot --path game/godot -- --trip OUTDIR PORT moon|jump|dock [titan]
var main: Node; var out := ""; var port := 8200; var what := ""; var big := false; var bad := 0; var fr: Array[float] = []; var total := 0.; var seen := {}
func check(ok: bool, s: String) -> void: print("TRIP ", "ok   " if ok else "FAIL ", s); bad += 0 if ok else 1
func _ready() -> void: var a := OS.get_cmdline_user_args(); var i := a.find("--trip"); out = a[i + 1]; port = int(a[i + 2]); what = a[i + 3]; big = "titan" in a; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); main.net.note.connect(func(k, _v): seen[k] = true); run.call_deferred()
func _process(dt: float) -> void:
	total += dt; fr.append(dt)
	if total > 170: check(false, "timeout, seen %s nav %s" % [seen.keys(), main.st.get("nav", {})]); fin()
func fin() -> void: print("TRIP DONE %s %s" % [what, "PASSED" if bad == 0 else "FAILED"]); main.net.quit_server(); get_tree().quit(bad)
func snap(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s_%s.png" % [out, what, n])
func fps(n: String) -> void:
	var s := fr.duplicate(); fr.clear(); s.sort(); var sum := 0.; for x in s: sum += x
	print("FPS %s avg %.0f, slowest 1%% %.0f, worst %.1f ms, vram %d MB" % [n, s.size() / sum, 1. / s[int(s.size() * .99)], s[-1] * 1000, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) >> 20])
func wait(t: float) -> void: await get_tree().create_timer(t).timeout
func until(f: Callable, t: float) -> bool:
	var e := total + t; while total < e and not f.call(): await get_tree().process_frame
	return f.call()
func press(k: int) -> void:
	for d in [true, false]:
		var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = d; Input.parse_input_event(e); await get_tree().process_frame
func nav() -> Dictionary: return main.st.get("nav", {})
func md() -> int: return int(nav().get("md", -1))
func find(n: String) -> Array:
	var s: Dictionary = main.hud.nav.sys()
	for k in [["p", s.bodies], ["n", s.sites]]: for i in k[1].size(): if k[1][i].name == n: return [k[0], i]
	return ["", -1]
func seen_dir(d: Array) -> float: var v := nav(); var p := Space.here(int(v.sy), d[0], d[1]); return rad_to_deg(Space.off(p, v.at).angle_to(main.st.me.rot * Vector3.RIGHT))
func trip(n: String, t: float) -> void:
	var U: NavUI = main.hud.nav; await press(KEY_L); check(U.mode == "sys", "L opens the map"); U._pick(find(n)); await wait(.3); await snap("map_" + n); fr.clear(); U._go(true); check(await until(func(): return md() == 1, 2.), "charging for " + n)
	check(await until(func(): return md() == 2, 16.), "under way"); await wait(4.); check(seen_dir(find(n)) < .5, "the bow points at %s: %.2f°" % [n, seen_dir(find(n))]); await snap("cruise_" + n); fps("cruise")
	check(await until(func(): return md() == 0, t), "arrived at %s after %.0f s" % [n, total]); await wait(1.5); await snap("there_" + n); fps("arrival")
func run() -> void:
	await wait(1.5); await snap("menu"); fps("title"); main.play("127.0.0.1", "시험", true, 0, port, 1 if big else 0, "spine", [], "new"); check(await until(func(): return main.started and nav().size() > 0, 12.), "the voyage begins"); await wait(2.5)
	check(nav().hb == 0, "at the harbour of the Earth"); main.look(Space.off(Space.systems[0].bodies[2].p, nav().at)); await wait(1.); await snap("start"); fps("start")
	match what:
		"moon": await trip("달", 80.); await press(KEY_TAB); await wait(2.); await snap("inside"); await press(KEY_TAB)
		"mars": await trip("화성", 130.)
		"jump":
			await press(KEY_K); check(main.hud.nav.mode == "star", "K opens the stars"); main.hud.nav._pick(2); await wait(.4); await snap("stars"); main.hud.nav._pick(200); await wait(.4); await snap("route"); main.hud.nav._pick(2); main.hud.nav._go(true)
			check(await until(func(): return md() == 3, 2.), "charging for the jump"); check(await until(func(): return md() == 4, 30.), "in the tunnel"); await wait(2.); fr.clear(); await wait(6.); await snap("tunnel"); fps("tunnel")
			check(await until(func(): return md() == 0 and int(nav().sy) == 2, 25.), "at Alpha Centauri"); await wait(2.); await snap("arrive"); fps("arrive"); main.look(-Space.systems[2].at); await wait(1.); await snap("home_star"); await press(KEY_L); await wait(.3); await snap("map"); await press(KEY_L); check(main.hud.nav.been.has(2), "noted in the log")
		"dock":
			main.look(Space.off(Space.systems[0].sites[0].p, nav().at) + Vector3(0, 3000, 0)); main.dist = 700 * main.U; await wait(1.5); await snap("harbour"); fps("harbour"); await press(KEY_H); check(await until(func(): return main.hud.berthb.visible, 3.), "made fast"); await wait(.3); main.hud.berthb.pressed.emit(); check(main.hud.dock.visible, "the yard opens"); main.hud.dock.choose([1, 1, 2, 1] if not big else [1, 2, 2, 3, 1, 3, 0, 1]); await wait(.5); await snap("yard"); main.hud.dock.launch.emit()
			check(await until(func(): return main.net.design.opt.map(func(x): return int(x)) == ([1, 1, 2, 1] if not big else [1, 2, 2, 3, 1, 3, 0, 1]), 4.), "refitted"); await wait(1.5); await snap("refitted"); check(main.ships.has(main.my_id), "our new ship is drawn")
	fin()
