extends Control
## The small program people install. It asks for the list of packs, fetches those that changed, checks them and starts the game out of them.
## The list and the packs come from tools/launcher/build.py. A pack only gets its real name after its checksum was right, so a pack that is there is whole.
const DIR := "user://data"; const Up := preload("res://self_up.gd"); const AT_ONCE := 3; const QUIET := 20000
var conf: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://launcher.json"))
var title := Label.new(); var word := Label.new(); var bar := ProgressBar.new(); var go := Button.new(); var old := Button.new(); var page := false
var total := 0.; var got := 0.; var live := {}; var queue: Array = []; var failed := ""; var halt := false; var easy := false; var began := 0; var shown := 0.; var first := 0.          ## live: what has come of the packs not finished yet; shown never goes back
signal pressed(which: String)
static var stop := false; var work: Array = []                       ## packs being unzipped; they are waited for when the window is shut
func _exit_tree() -> void:
	stop = true; for th in work: th.wait_to_finish()
	work.clear()

func _ready() -> void:
	stop = false; if Up.hand_over(int(conf.get("ver", 0))): get_tree().quit(); return
	Up.clean()
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); var back := TextureRect.new(); back.texture = load("res://back.jpg"); back.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; back.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED; add_child(back); back.set_anchors_and_offsets_preset(PRESET_FULL_RECT)          # the scene behind the game's own menu
	var dark := TextureRect.new(); var g := GradientTexture2D.new(); g.gradient = Gradient.new(); g.gradient.colors = [Color(0, 0, 0, .86), Color(0, 0, 0, 0)]; g.fill_to = Vector2(.62, 0); dark.texture = g; dark.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; add_child(dark); dark.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var u := clampf(DisplayServer.window_get_size().y / 40., 15, 44); var th := Theme.new(); th.default_font = _font(500); th.default_font_size = int(u); theme = th
	var box := VBoxContainer.new(); box.add_theme_constant_override("separation", int(u * .9)); add_child(box); box.anchor_left = .066; box.anchor_right = .335; box.anchor_top = .30; box.anchor_bottom = .30; box.offset_left = 0; box.offset_right = 0
	title.text = "함선 전투"; title.add_theme_font_override("font", _font(700)); title.add_theme_font_size_override("font_size", int(u * 2.1))
	word.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; word.custom_minimum_size.y = u * 3.2; word.modulate = Color(.86, .90, .94); word.text = "업데이트 확인 중"
	bar.show_percentage = false; bar.custom_minimum_size.y = maxf(3., u * .16); bar.max_value = 1.; bar.step = .0005; bar.add_theme_stylebox_override("background", _flat(Color(1, 1, 1, .16))); bar.add_theme_stylebox_override("fill", _flat(Color(.49, .81, 1.)))
	for b in [go, old]:
		b.visible = false; b.custom_minimum_size.y = u * 2.7; b.focus_mode = Control.FOCUS_ALL; b.add_theme_font_override("font", _font(600)); var c: Color = Color(.49, .81, 1.) if b == go else Color(1, 1, 1, .12)
		for q in [["normal", 1.], ["hover", 1.12], ["pressed", .85], ["focus", 1.]]: b.add_theme_stylebox_override(q[0], _flat(Color(c.r * q[1], c.g * q[1], c.b * q[1], c.a), u * .3) if q[0] != "focus" else StyleBoxEmpty.new())
		for q in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]: b.add_theme_color_override(q, Color(.02, .06, .10) if b == go else Color(.92, .95, .98))
	go.pressed.connect(func(): pressed.emit("go")); old.pressed.connect(func(): halt = true; pressed.emit("old"))
	for c in [title, word, bar, go, old]: box.add_child(c)
	DirAccess.make_dir_recursive_absolute(DIR); _run.call_deferred()
static func _font(w: int) -> Font: var v := FontVariation.new(); v.base_font = load("res://NotoSansKR.ttf"); v.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): w}; return v
static func _flat(c: Color, r := 2.) -> StyleBoxFlat: var b := StyleBoxFlat.new(); b.bg_color = c; b.set_corner_radius_all(int(r)); return b
func ask(text: String, a: String, b := "") -> String:
	word.text = text; bar.visible = false; go.text = a; go.visible = true; old.text = b; old.visible = b != ""; print("LAUNCHER asks: ", text)
	var w: String = "go" if OS.get_environment("SHIP_YES") else await pressed; go.visible = false; old.visible = false; bar.visible = true; return w

static func okay(m) -> bool:                                          ## a list we can work with; names become file names, so nothing but plain ones
	if not (m is Dictionary and m.get("packs") is Array and m.get("shell") is String): return false
	var rx := RegEx.create_from_string("^[a-z0-9_]+-[0-9a-f]{12}\\.(pck|zip)$")
	return m.packs.size() > 0 and m.packs.all(func(p): return p is Dictionary and p.get("file") is String and rx.search(p.file) != null and p.get("sha") is String and p.get("size") is float and p.get("gz") is float)
static func have(p: Dictionary) -> bool: return FileAccess.file_exists(DIR + "/" + p.file)
static func whole(m: Dictionary) -> bool: return m.packs.all(have)
func base() -> String: return OS.get_environment("SHIP_DATA_URL") if OS.get_environment("SHIP_DATA_URL") else conf.url
func _list(patient: bool):                                             ## with a game already here nobody should wait long for a network that is not there
	for k in 2 if patient else 1:
		var h := HTTPRequest.new(); h.timeout = 12. if patient else 5.; add_child(h)
		if h.request(base() + conf.list) == OK:
			var r: Array = await h.request_completed; h.queue_free()
			if r[0] == HTTPRequest.RESULT_SUCCESS and r[1] == 200: var m = JSON.parse_string(r[3].get_string_from_utf8()); return m if okay(m) else null
		else: h.queue_free()
	return null

func free_net() -> bool:                                              ## a phone on a paid line is asked first, everything else just fetches
	if not OS.has_feature("mobile"): return true
	if not OS.has_feature("android") or not Engine.has_singleton("AndroidRuntime"): return false
	var a = Engine.get_singleton("AndroidRuntime").getActivity(); var c = a.getSystemService("connectivity") if a else null; var paid = c.isActiveNetworkMetered() if c else null; return paid is bool and not paid
func _renew(q: Dictionary, here) -> bool:                             ## the launcher itself. true: another one goes on from here
	var must: bool = here == null; if Up.tries(int(q.ver)) > 1 and not must: return false
	total = q.gz; if not have(q):
		if not free_net() and await ask("새 실행기  %s" % _mb(total), "받기", "" if must else "나중에") == "old": return false
		easy = not must
		if not await _fetch([q], 4 if must else 2):
			if not halt: Up.tried(int(q.ver))
			return false
	Up.tried(int(q.ver)); var bin: String = DIR + "/" + q.file; bar.value = 1.
	if OS.has_feature("mobile"):                                       # the system asks the player; when they agree it shuts us and puts the new one in our place
		var apk := DIR + "/update.apk"; if DirAccess.copy_absolute(bin, apk) != OK: return false
		OS.shell_open(ProjectSettings.globalize_path(apk))
		while await ask("설치 화면에서 \"업데이트\"를 눌러 주세요.", "설치 화면 열기", "" if must else "나중에") == "go": OS.shell_open(ProjectSettings.globalize_path(apk))
		return false
	word.text = "실행기 교체 중"; await get_tree().process_frame; await get_tree().process_frame
	var exe := Up.place(bin, int(q.ver)); DirAccess.remove_absolute(bin); print("LAUNCHER renews itself: ", exe); return exe != "" and Up.start(exe)

func _run() -> void:
	while true:
		var here = JSON.parse_string(FileAccess.get_file_as_string(DIR + "/list.json")) if FileAccess.file_exists(DIR + "/list.json") else null; if not okay(here) or here.shell != conf.shell or not whole(here): here = null
		var m = await _list(here == null)
		if m == null:
			if here: _start(here); return                              # no network: what is here still works
			await ask("서버에 연결할 수 없습니다", "다시 시도"); word.text = "확인 중"; continue
		var q := Up.offer(m, int(conf.get("ver", 0)))
		halt = false; if q and await _renew(q, here if m.shell == conf.shell else null): get_tree().quit(); return
		if halt and here and m.shell == conf.shell: _start(here); return
		if m.shell != conf.shell:
			var w := await ask("새 실행기가 필요합니다", "받으러 가기", "지금 버전으로 시작" if here else "")
			if w == "old": _start(here); return
			OS.shell_open(conf.page); if OS.get_environment("SHIP_YES"): get_tree().quit(3); return
			continue
		var need: Array = m.packs.filter(func(p): return not have(p)); total = need.reduce(func(a, p): return a + p.gz, 0.)
		if need.size():
			var room := DirAccess.open(DIR).get_space_left(); var wants: float = need.reduce(func(a, p): return a + p.size, 0.) + 3e8
			if room > 0 and room < wants: await ask("저장 공간 부족  %s 더 필요" % _mb(wants - room), "다시 확인"); continue
			if not free_net() and await ask(("게임 데이터  %s" if here == null else "업데이트  %s") % _mb(total), "받기", "그냥 시작" if here else "") == "old": _start(here); return
			easy = here != null
			if not await _fetch(need):
				if halt and here: halt = false; _start(here); return
				await ask("내려받기 실패: %s" % failed, "이어 받기"); continue
		var f := FileAccess.open(DIR + "/list.json", FileAccess.WRITE); f.store_string(JSON.stringify(m)); f.close(); _tidy(m); _start(m); return
func _mb(b: float) -> String: return "%.1f GB" % (b / 1e9) if b > 1e9 else "%d MB" % ceili(b / 1e6)
func _tidy(m: Dictionary) -> void:                                    ## packs of older versions
	var keep: Array = m.packs.map(func(p): return p.file)
	for f in DirAccess.get_files_at(DIR): if f != "list.json" and not f in keep: DirAccess.remove_absolute(DIR + "/" + f)
	for d in DirAccess.get_directories_at(DIR): if d.begins_with("server-") and not d + ".zip" in keep: _wipe(DIR + "/" + d)
static func _wipe(d: String) -> void:
	for f in DirAccess.get_files_at(d): DirAccess.remove_absolute(d + "/" + f)
	for q in DirAccess.get_directories_at(d): _wipe(d + "/" + q)
	DirAccess.remove_absolute(d)

# ------------------------------------------------------------------ fetching
var most := 4
func _fetch(need: Array, n := 4) -> bool:                                     ## easy: the player may put it off and play what is here
	most = n; halt = false; old.text = "그냥 시작"; old.visible = easy; queue = need.duplicate(); got = 0.; failed = ""; live = {}; shown = 0.; first = 0.; began = Time.get_ticks_msec(); DisplayServer.screen_set_keep_on(true); var left := [AT_ONCE]
	for p in need:
		var had := minf(_size(DIR + "/" + p.file + ".gz.part"), p.gz); if had > 0: live[p.file] = had; first += had
	for i in AT_ONCE: _line(left)
	while left[0] > 0: await get_tree().process_frame
	DisplayServer.screen_set_keep_on(false); old.visible = false; return failed == "" and not halt
func _line(left: Array) -> void:                                      ## one of several lines that take packs off the same queue
	while queue.size() and failed == "" and not halt:
		var p: Dictionary = queue.pop_front(); var good := false
		var idle := 0                                                 ## tries in a row that brought nothing
		while idle < most and not halt:
			var had := _size(DIR + "/" + p.file + ".gz.part"); good = await _one(p); if good: break
			idle = 0 if _size(DIR + "/" + p.file + ".gz.part") > had else idle + 1; await get_tree().create_timer(1. + 1.5 * idle).timeout
		live.erase(p.file); if good: got += p.gz
		else: failed = p.file
	left[0] -= 1
static func _size(f: String) -> int:
	var a := FileAccess.open(f, FileAccess.READ) if FileAccess.file_exists(f) else null; return a.get_length() if a else 0
func _one(p: Dictionary) -> bool:                                     ## one try; what came stays in the .part file and the next try asks for the rest
	var part: String = DIR + "/" + p.file + ".gz.part"; if _size(part) > p.gz: DirAccess.remove_absolute(part)
	if _size(part) < p.gz: await _bring(base() + p.file + ".gz", part, int(p.gz), p.file); live[p.file] = _size(part)          # it still counts while it is being unpacked
	if _size(part) != int(p.gz): return false
	var th := Thread.new(); work.append(th); th.start(unpack.bind(part, DIR + "/" + p.file, p.sha, int(p.size)))
	while th.is_alive(): await get_tree().process_frame
	work.erase(th); return th.wait_to_finish()
func _bring(url: String, part: String, size: int, key: String) -> void:          ## HTTPRequest throws away what it has when a line breaks, so this is done by hand
	var rx := RegEx.create_from_string("^(https?)://([^/:]+)(?::(\\d+))?(/.*)$"); var c: HTTPClient; var at := Time.get_ticks_msec(); var quiet := func() -> bool: return stop or halt or Time.get_ticks_msec() - at > QUIET
	for hop in 5:                                                      # a release hands on to the place where the file really lies
		var u := rx.search(url); if u == null: return
		var tls := u.get_string(1) == "https"; c = HTTPClient.new(); c.read_chunk_size = 1 << 20; if c.connect_to_host(u.get_string(2), int(u.get_string(3)) if u.get_string(3) else -1, TLSOptions.client() if tls else null) != OK: return
		at = Time.get_ticks_msec()
		while c.get_status() in [HTTPClient.STATUS_RESOLVING, HTTPClient.STATUS_CONNECTING]:
			c.poll(); await get_tree().process_frame; if quiet.call(): return
		if c.get_status() != HTTPClient.STATUS_CONNECTED: return
		var had := _size(part); if c.request(HTTPClient.METHOD_GET, u.get_string(4), PackedStringArray(["User-Agent: SpaceWarship", "Accept: */*"] + (["Range: bytes=%d-" % had] if had else []))) != OK: return
		while c.get_status() == HTTPClient.STATUS_REQUESTING:
			c.poll(); await get_tree().process_frame; if quiet.call(): return
		if not c.has_response(): return
		var code := c.get_response_code()
		if code in [301, 302, 303, 307, 308]:
			var to := ""; var h := c.get_response_headers_as_dictionary(); for k in h: if k.to_lower() == "location": to = h[k]
			if to == "" or tls and not to.begins_with("https://"): return
			url = to; continue
		if code == 416: DirAccess.remove_absolute(part); return
		if code != 200 and code != 206: return
		if code == 200: had = 0
		var f := FileAccess.open(part, FileAccess.READ_WRITE if had else FileAccess.WRITE); if f == null: return
		f.seek(had); live[key] = had; at = Time.get_ticks_msec()
		while c.get_status() == HTTPClient.STATUS_BODY and had <= size and not halt:
			var t := Time.get_ticks_usec(); var some := false
			while Time.get_ticks_usec() - t < 5000 and c.get_status() == HTTPClient.STATUS_BODY:
				c.poll(); var b := c.read_response_body_chunk(); if b.is_empty(): break
				f.store_buffer(b); had += b.size(); some = true; if f.get_error() != OK: f.close(); return
			if some: at = Time.get_ticks_msec(); live[key] = had
			elif quiet.call(): break
			await get_tree().process_frame
		f.close(); c.close(); return
static func unpack(part: String, to: String, sha: String, size: int) -> bool:          ## unzips into a second file, checks it, and only then gives it its name
	var a := FileAccess.open(part, FileAccess.READ); var b := FileAccess.open(to + ".new", FileAccess.WRITE); if a == null or b == null: return false
	var z := StreamPeerGZIP.new(); z.start_decompression(false, 1 << 20); var c := HashingContext.new(); c.start(HashingContext.HASH_SHA256); var n := 0; var good := true
	while good and a.get_position() < a.get_length():
		if stop: good = false; break
		var d := a.get_buffer(1 << 18); var at := 0
		while at < d.size():
			var r: Array = z.put_partial_data(d.slice(at)); if r[0] != OK: good = false; break
			at += r[1]; var k := z.get_available_bytes()
			if k == 0 and r[1] == 0: good = false; break
			if k: var g: Array = z.get_data(k); b.store_buffer(g[1]); c.update(g[1]); n += k
			if n > size: good = false; break
	if stop: a.close(); b.close(); return false                         # the window was shut: what came is still good
	a.close(); good = good and b.get_error() == OK; b.close(); DirAccess.remove_absolute(part); good = good and n == size and c.finish().hex_encode() == sha
	if good: good = DirAccess.rename_absolute(to + ".new", to) == OK
	else: DirAccess.remove_absolute(to + ".new")
	return good
func _process(_dt: float) -> void:
	if live.is_empty(): return
	var n := got; for q in live.values(): n += q
	shown = maxf(shown, n); bar.value = shown / maxf(total, 1.); var s := (Time.get_ticks_msec() - began) / 1000.
	word.text = "압축 해제" if shown >= total else "%s / %s" % [_mb(shown), _mb(total)] + ("   약 %d분 남음" % ceili((total - shown) / maxf((shown - first) / s, 1.) / 60.) if s > 4. else "")

# ------------------------------------------------------------------ starting
func _start(m: Dictionary) -> void:
	word.text = "시작"; bar.value = 1.; await get_tree().process_frame; await get_tree().process_frame
	for p in m.packs:
		var f: String = DIR + "/" + p.file
		if p.file.ends_with(".zip"): _server(f)
		elif not ProjectSettings.load_resource_pack(f): DirAccess.remove_absolute(f); await ask("데이터 손상. 다시 받아야 합니다", "받기"); get_tree().reload_current_scene(); return
	print("LAUNCHER starts ", m.get("name", "")); get_tree().change_scene_to_file("res://main.tscn")
func _server(f: String) -> void:                                      ## the combat server is a program of its own and has to lie on the disk
	var d := f.trim_suffix(".zip"); var z := ZIPReader.new(); if z.open(f) != OK: return
	for n in z.get_files():
		if n.ends_with("/") or n.contains("..") or n.begins_with("/") or n.contains(":"): continue
		var to := d + "/" + n; var b := z.read_file(n); if FileAccess.file_exists(to) and FileAccess.get_file_as_bytes(to) == b: continue
		DirAccess.make_dir_recursive_absolute(to.get_base_dir()); var o := FileAccess.open(to, FileAccess.WRITE); if o: o.store_buffer(b); o.close()
	z.close(); var exe := d + ("/server.exe" if OS.has_feature("windows") else "/server"); if not OS.has_feature("windows"): FileAccess.set_unix_permissions(exe, 0x1ED)
	var mine := "user://save"; var before := OS.get_executable_path().get_base_dir() + "/server/save"          # the log of the journey lies outside the packs, or an update would take it away
	if not DirAccess.dir_exists_absolute(mine):
		DirAccess.make_dir_recursive_absolute(mine)
		for n in (DirAccess.get_files_at(before) if DirAccess.dir_exists_absolute(before) else PackedStringArray()): DirAccess.copy_absolute(before + "/" + n, mine + "/" + n)
	if not OS.get_environment("SHIP_SAVES"): OS.set_environment("SHIP_SAVES", ProjectSettings.globalize_path(mine))
	OS.set_environment("SHIP_ROOT", ProjectSettings.globalize_path(d)); OS.set_environment("SHIP_SERVER", ProjectSettings.globalize_path(exe))
