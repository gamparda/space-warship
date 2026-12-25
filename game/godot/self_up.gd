extends RefCounted
## The launcher replaces itself: the new program takes the place of the old one, or, where that folder is not ours to write in, lies in the player's own folder and is handed the start.
## The launcher carries a copy of this file. The game uses it only under a launcher from before 2026-12-26, which cannot do this yet.
const DIR := "user://data"; const HOME := "user://launcher"
static func _json(f: String) -> Dictionary: var j = JSON.parse_string(FileAccess.get_file_as_string(f)) if FileAccess.file_exists(f) else null; return j if j is Dictionary else {}
static func _note(f: String, d: Dictionary) -> void:
	var a := FileAccess.open(f, FileAccess.WRITE)
	if a: a.store_string(JSON.stringify(d)); a.close()
static func file() -> String: return HOME + ("/SpaceWarship.exe" if OS.has_feature("windows") else "/SpaceWarship.x86_64")
static func at_home() -> bool: return OS.get_executable_path().get_base_dir().simplify_path() == ProjectSettings.globalize_path(HOME).simplify_path()
static func offer(m: Dictionary, ver: int) -> Dictionary:             ## a newer launcher named in the list, or nothing
	var q = m.get("launcher"); if not q is Dictionary: return {}
	var rx := RegEx.create_from_string("^self-[0-9a-f]{12}\\.bin$")
	return q if q.get("ver") is float and int(q.ver) > ver and q.get("file") is String and rx.search(q.file) != null and q.get("sha") is String and q.get("size") is float and q.get("gz") is float else {}
static func tries(ver: int) -> int: var t := _json("user://launcher_try.json"); return int(t.get("n", 0)) if int(t.get("ver", 0)) == ver else 0
static func tried(ver: int) -> void: _note("user://launcher_try.json", {ver = ver, n = tries(ver) + 1})
static func _swap(from: String, to: String) -> bool:                  ## a running program cannot be written over, but it can be given another name
	if DirAccess.copy_absolute(from, to + ".new") != OK or FileAccess.get_sha256(to + ".new") != FileAccess.get_sha256(from): DirAccess.remove_absolute(to + ".new"); return false
	if not OS.has_feature("windows"): FileAccess.set_unix_permissions(to + ".new", 0x1ED)
	if FileAccess.file_exists(to + ".old"): DirAccess.remove_absolute(to + ".old")
	if FileAccess.file_exists(to) and DirAccess.rename_absolute(to, to + ".old") != OK: DirAccess.remove_absolute(to + ".new"); return false
	if DirAccess.rename_absolute(to + ".new", to) == OK: return true
	DirAccess.rename_absolute(to + ".old", to); return false
static func place(bin: String, ver: int, only_here := false) -> String:          ## the program to start from now on; empty: it did not work
	if not OS.has_feature("template"): return ""                       # never the editor's own program
	var me := OS.get_executable_path()
	if _swap(bin, me):
		if at_home(): _note(HOME + "/info.json", {ver = ver, n = 0})
		return me
	if only_here: return ""
	DirAccess.make_dir_recursive_absolute(HOME); if not _swap(bin, file()): return ""
	_note(HOME + "/info.json", {ver = ver, n = 0}); return ProjectSettings.globalize_path(file())
static func hand_over(ver: int) -> bool:                              ## true: the newer one in the player's folder has been started. One that never came up three times is left alone
	if not OS.has_feature("template") or OS.has_feature("mobile"): return false
	var i := _json(HOME + "/info.json")
	if at_home(): i.n = 0; i.ver = ver; _note(HOME + "/info.json", i); return false
	if int(i.get("ver", 0)) <= ver or int(i.get("n", 0)) > 2 or not FileAccess.file_exists(file()): return false
	i.n = int(i.get("n", 0)) + 1; _note(HOME + "/info.json", i); return start(ProjectSettings.globalize_path(file()))
static func start(exe: String) -> bool:
	var a := OS.get_cmdline_args(); if OS.get_cmdline_user_args().size(): a.append("--"); a.append_array(OS.get_cmdline_user_args())
	return OS.create_process(exe, a) > 0
static func clean() -> void:                                          ## what the last change left behind
	if not OS.has_feature("template") or OS.has_feature("mobile"): return
	for f in [OS.get_executable_path() + ".old", OS.get_executable_path() + ".new"]: if FileAccess.file_exists(f): DirAccess.remove_absolute(f)

static func from_game(main: Node) -> void:                            ## an old launcher started us: fetch the new one quietly while the game runs, it is there at the next start
	if not OS.has_feature("template") or OS.has_feature("mobile") or OS.get_cmdline_user_args().size() or not FileAccess.file_exists("res://launcher.json"): return
	var conf := _json("res://launcher.json"); var q := offer(_json(DIR + "/list.json"), 0); if conf.has("ver") or q.is_empty() or tries(int(q.ver)) > 2: return
	var L = load("res://launcher.gd"); if L == null: return
	L.stop = false                                                     # it was set when the launcher's window made way for the game, and would end the unpacking at once
	var part: String = DIR + "/" + q.file + ".gz.part"; var url: String = OS.get_environment("SHIP_DATA_URL") if OS.get_environment("SHIP_DATA_URL") else conf.url
	var h := HTTPRequest.new(); h.download_file = part; h.use_threads = true; main.add_child(h); if h.request(url + q.file + ".gz") != OK: h.queue_free(); return
	var r: Array = await h.request_completed; h.queue_free(); if r[0] != HTTPRequest.RESULT_SUCCESS or r[1] != 200: DirAccess.remove_absolute(part); return
	tried(int(q.ver)); var th := Thread.new(); var bin: String = DIR + "/" + q.file
	th.start(func() -> bool: return L.unpack(part, bin, q.sha, int(q.size)) and place(bin, int(q.ver), true) != "")
	while th.is_alive(): await main.get_tree().process_frame
	print("LAUNCHER replaced: ", th.wait_to_finish()); DirAccess.remove_absolute(bin)
