extends Node
## Leaves the game at several points; the exit code tells whether it went well.   --quit menu|battle|voyage|sky|paint
var main: Node3D
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var w := a[a.find("--quit") + 1]; var port := int(a[a.find("--quit") + 2]); await get_tree().create_timer(1.).timeout
	if w != "menu":
		main.play("127.0.0.1", "시험", true, 0, port, 0, "spine", [], "new" if w != "battle" else ""); while main.st.is_empty(): await get_tree().process_frame
		await get_tree().create_timer(3.).timeout
		if w == "map": main.hud.nav.open("star"); await get_tree().create_timer(1.).timeout
	print("QUIT ", w); main.net.quit_server(); get_tree().quit()
