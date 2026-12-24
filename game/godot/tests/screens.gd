extends Node
## Photographs of every screen of the computer version.   -- --screens OUTDIR PORT
var main: Node3D; var dir := ""
func wait(t: float) -> void: await get_tree().create_timer(t).timeout
func snap(s: String) -> void: await wait(.2); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, s])
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := a.find("--screens"); dir = a[i + 1]; await wait(1.2); var H: Hud = main.hud; await snap("p0_menu"); H.open_page("여행"); await wait(.4); await snap("p0a"); H.open_page("전투"); await wait(.4); await snap("p0b"); H.open_page("함선"); await wait(1.); await snap("p0c"); H.open_page("설정"); await wait(.4); await snap("p0d"); H.help(true); await snap("p1_help"); H.help(false); H.menu.visible = false; H.dock.open(1); await wait(.4); await snap("p2_dock"); H.dock.visible = false
	main.play("127.0.0.1", "시험", true, 6, int(a[i + 2]), 1, "strike", [], ""); while main.st.is_empty(): await get_tree().process_frame
	await wait(3.); main.act("radar"); await wait(1.5); await snap("p3_none"); main.act("target"); main.act("free"); main.act("full"); await wait(.3); main.act("look"); await wait(9.); await snap("p4_fight"); H.pause(true); await snap("p5_menu"); H.pause(false); var over := []
	for p in [Rect2(30, H.size.y - 234, 312, 220), Rect2(H.tex.position - Vector2(0, 30), H.tex.size + Vector2(0, 80))]: if p.intersects(H.bar.get_global_rect()): over.append(p)
	print("SCREENS %s bar over other panels %s" % ["ok  " if over.is_empty() else "FAIL", over]); await wait(8.); await snap("p6_later"); print("SCREENS DONE ", "PASSED" if over.is_empty() else "FAILED"); main.net.quit_server(); get_tree().quit()
