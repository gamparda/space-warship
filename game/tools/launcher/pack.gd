extends SceneTree
## Writes the packs that build.py has worked out: a JSON file with [{out, files: [[path in the game, file], ...]}, ...].   godot --headless --script pack.gd -- PLAN.json
func _init() -> void:
	for p in JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0])):
		var k := PCKPacker.new(); var e := k.pck_start(p.out)
		for f in p.files: if e == OK: e = k.add_file("res://" + f[0], f[1])
		if e == OK: e = k.flush()
		if e != OK: print("ERROR ", p.out, " ", error_string(e)); quit(1); return
	print("PACKED"); quit()
