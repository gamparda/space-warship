extends SceneTree
## The campaign screens on their own, with made-up data and no server.   godot -s tests/war_ui_test.gd -- OUTDIR [--touch [height in units]] [page …]
class Wire:
	var said: Array = []
	func send(s: String) -> void: said.append(s)
class Boss extends Node: var net := Wire.new()
const PLACES := [[0, 0, 0, 2, 100, 0, [1, 2, 3]], [2, 0, 1, 2, 100, 2, [0, 4]], [7, 0, 5, 2, 100, 0, [0, 5, 6]], [3, 0, 2, 1, 60, 0, [0, 4, 7]], [8, 0, 3, 1, 70, 0, [1, 3, 8]], [10, 0, 4, 1, 100, 0, [2, 6, 9]], [23, 0, 2, 2, 100, 0, [2, 5]], [9, 0, 3, 1, 100, 0, [3, 9, 10]], [29, 0, 1, 1, 100, 0, [4, 11]], [24, 0, 5, 1, 90, 0, [5, 7, 11]], [27, 0, 2, 1, 100, 0, [7, 11]], [30, 0, 0, 1, 100, 0, [8, 9, 10]]]
var W: Control; var boss := Boss.new(); var dir := ""; var bad := 0; var n := 0
func check(c: bool, s: String) -> void: n += 1; bad += int(not c); print("WARUI %s %s" % ["ok  " if c else "FAIL", s])
func war(d := {}) -> Dictionary: var r := {t = "war", no = 0, side = 0, foe = 3, turn = 5, cap = 36, end = 0, prep = 3, P = PLACES.duplicate(true), O = [[0, 3, 0], [1, 4, 1], [2, 4, 0], [3, 5, 1], [4, 5, 0], [5, 3, 2], [6, 3, 2], [7, 4, 2]], J = -1, ja = [0, -1, 0], pc = [300, 600, 1000], can = 0, leg = {end = [0, 0, 0, 0, 0, 0], side = [0, 0, 0, 0, 0, 0], own = 0, debt = 0}, mode = 0, odds = PLACES.map(func(_p): return .67)}; r.merge(d, true); return r
func wait(t: float) -> void: await create_timer(t).timeout
func snap(s: String) -> void: await wait(.9); await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s.png" % [dir, s]); fits(s)
func fits(s: String) -> void:                        ## nothing off the screen, nothing on top of its neighbour, no key too small for a finger, no word cut off
	var all := Rect2(Vector2.ZERO, W.size).grow(1); var out := []; var small := []; var cut := []; var B: Array = W.find_children("*", "Button", true, false).filter(func(b): return b.is_visible_in_tree())
	for b in B:
		if not W.scroll or not W.scroll.is_ancestor_of(b): if not all.encloses(b.get_global_rect()): out.append(b.text)
		if Gfx.touch and (b.size.x < 56 or b.size.y < 56): small.append("%s %s" % [b.text, b.size])
		if b.text and b.get_minimum_size().x > b.size.x + 1: cut.append(b.text)
	for b in W.body.find_children("*", "Container", true, false):
		if not b.is_visible_in_tree() or W.scroll and W.scroll.is_ancestor_of(b): continue
		var p: Control = b.get_parent(); if p is Button and b.get_combined_minimum_size().y > b.size.y + 1: cut.append("%s: %.0f of %.0f" % [b.find_children("*", "Label", true, false).map(func(l): return l.text).slice(0, 2), b.size.y, b.get_combined_minimum_size().y])
		elif not p is Container and not all.encloses(b.get_global_rect()): out.append(b.name)
	for l in W.body.find_children("*", "Label", true, false): if l.is_visible_in_tree() and l.autowrap_mode == TextServer.AUTOWRAP_OFF and l.clip_text == false and not (W.scroll and W.scroll.is_ancestor_of(l)) and not all.encloses(l.get_global_rect()): out.append(l.text)
	check(out.is_empty() and small.is_empty() and cut.is_empty(), "%s: off the screen %s, too small %s, cut %s" % [s, out, small, cut])
func press(name_: String) -> void:
	var L: Array = W.find_children(name_, "Button", true, false).filter(func(b): return b.is_visible_in_tree()); if L.is_empty(): check(false, "there is a key " + name_); return
	L[0].pressed.emit(); await wait(.1)
func last() -> String: return boss.net.said[-1] if boss.net.said.size() else ""
func _initialize() -> void: run()
func run() -> void:
	await process_frame; var a := OS.get_cmdline_user_args(); dir = a[0]; Gfx.start(); if Gfx.touch: var i := a.find("--touch"); root.content_scale_factor = root.size.y / (float(a[i + 1]) if a.size() > i + 1 and a[i + 1].is_valid_float() else 800.)
	W = load("res://war_ui.gd").new(); W.main = boss; root.add_child(boss); root.add_child(W); await process_frame; var tag := "%d%s_" % [root.size.x, "t" if Gfx.touch else ""]
	W.feed(war({no = -1, can = 0, P = [], O = []})); W.open(); await wait(.3); W.side = 0; W.sig = ""; await snap(tag + "1_side"); await press("Join"); check(last() == "war open 0 0", "a side is taken: " + last())
	W.feed(war({no = -1, can = 3, P = [], O = [], leg = {end = [1, 3, 2, 0, 0, 0], side = [0, 1, 2, 0, 0, 0], held = [5, 2, 6, 0, 0, 0], own = 0, debt = 1}})); W.key(KEY_RIGHT); W.key(KEY_RIGHT); check(W.side == W.sides()[1], "the arrows choose a side"); await snap(tag + "1_side_later")
	W.feed(war()); check(W.page == "word", "somebody speaks first"); await snap(tag + "1_word"); W.key(KEY_ENTER); check(W.page == "map", "the map follows"); check(W.sel == 1, "it opens at the place in danger"); await snap(tag + "2_map_danger")
	W.point(3); await snap(tag + "2_map_fleet"); await press("Hand"); check(last() == "war staff 3", "the staff gets it: " + last()); W.key(KEY_1); W.key(KEY_ENTER); check(last() == "war go 0 3 0", "an operation: " + last()); W.key(KEY_4); W.key(KEY_ENTER); check(last() == "war go 3 3", "a fleet battle: " + last()); W.key(KEY_C); check(last() == "war prep 4", "reinforcements: " + last())
	W.point(4); W.choose(3); var k: int = boss.net.said.size(); W.key(KEY_ENTER); check(boss.net.said.size() == k and W.line != "", "not yet, and it says why: " + W.line); await snap(tag + "2_map_no")
	W.point(11); await snap(tag + "2_map_home"); var was: int = W.sel; W.key(KEY_LEFT); check(W.sel != was, "the arrows walk the map")
	W.turn("ops"); await snap(tag + "3_ops"); await press("See"); check(W.page == "map" and W.act == 0, "an operation is found on the map")
	var q := war({turn = 6}); W.feed({t = "warres", act = 0, place = 4, won = 1, def = 40, pay = 1300, lostships = []}); q.P[4][4] = 40; W.feed(q); W.turn("result"); W.ring = 0.; await snap(tag + "4_result")
	W.feed({t = "warres", act = 3, place = 3, won = 0, def = 60, pay = 0, lostships = [2, 8], wreck = 2, price = [750, 2250], staff = 0, owner = 1}); await snap(tag + "4_result_lost"); await press("Leave"); check(last() == "claim wreck 0", "a wreck is given up: " + last())
	q.P[3][3] = 2; q.P[3][4] = 100; W.feed({t = "warres", act = 3, place = 3, won = 1, def = 100, pay = 2400, lostships = []}); W.feed(q); await snap(tag + "4_result_won"); W.key(KEY_ESCAPE); check(W.page == "map", "Esc goes back to the map")
	W.feed({t = "staff", L = [[0, 2, 0, 1, 2400, 0, 40], [1, 1, 2, 0, 2400, 0, 5], [2, 5, 0, 0, 2800, 1, 100], [3, 0, 0, 0, 2400, 0, 0], [4, 0, 0, 0, 9000, 0, 0], [5, 1, 0, 0, 2000, 0, 80]], cr = 6400}); W.turn("staff"); await snap(tag + "5_staff"); await press("Hire3"); check(last() == "hire 3", "an officer is hired"); await press("Talk0"); check(last() == "talk 0", "one is listened to")
	W.feed({t = "base", sys = 10, L = [2, 1, 0, 3], price = [5200, 3000, 1800, -1], broken = 2, cost = [0, 0, 2200], wreck = [-1, 0, 0]}); W.turn("base"); await snap(tag + "6_base"); await press("Base2"); check(last() == "base 2", "a section is built"); W.feed({t = "base", sys = -1, can = 1, L = [0, 0, 0, 0], price = [1800, 1800, 1800, 1800]}); await snap(tag + "6_base_none")
	W.feed(war({no = 5, side = 4, foe = 0, turn = 9, pact = 14, J = 3, ja = [3, -1, 0]})); W.turn("map"); await snap(tag + "2_map_going"); await press("Drop"); check(last() == "war drop", "one can turn back"); W.turn("talk"); await snap(tag + "8_talk"); await press("Pact2"); check(last() == "war pact 2 1", "a pact: " + last())
	for e in [1, 2, 3]: W.feed(war({end = e, turn = 26 + e * 3, can = 1, P = q.P})); W.turn("end"); await snap(tag + "7_end%d" % e)
	W.key(KEY_ENTER); check(W.page == "side", "and on to the next campaign"); W.key(KEY_ESCAPE); check(not W.shown and not W.visible, "Esc closes it"); print("WARUI DONE %d checks, %s" % [n, "PASSED" if bad == 0 else "%d FAILED" % bad]); quit(bad)
