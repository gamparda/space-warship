class_name Reels extends Node
## The fights kept on this computer: fetched from the server when one is over, the last ten of them and every one with a star.
const KEEP := 10
var main: Node3D; var want := {}; var buf := PackedByteArray(); var wait_ := 0.; signal changed; signal cut_done
static func dir() -> String: return OS.get_environment("SHIP_SAVES").path_join("replay") if OS.get_environment("SHIP_SAVES") else "user://replay"
func _ready() -> void: main.net.reel.connect(_offered); main.net.bits.connect(_piece)
func _offered(m: Dictionary) -> void:
	if m.t == "reelcut": cut_done.emit(); return
	if want.is_empty(): want = {no = int(m.no), size = int(m.size), me = int(m.me)}; buf = PackedByteArray(); _next()
func _next() -> void: wait_ = 0.; main.net.send("reel %d %d" % [want.no, buf.size()])
func _process(dt: float) -> void:
	if want.is_empty(): return
	wait_ += dt; if wait_ > 6.: want = {}; cut_done.emit()                  # nobody answers any more
func _piece(p: PackedByteArray) -> void:
	if want.is_empty() or p.size() < 9 or p.decode_u32(0) != want.no or p.decode_u32(4) != buf.size(): return
	buf.append_array(p.slice(8)); if buf.size() < want.size: _next(); return
	main.net.send("reel %d %d" % [want.no, want.size]); var w := want; want = {}; var n := keep_(buf, w.me); buf = PackedByteArray(); cut_done.emit()
	if n: changed.emit(); if main.started and not main.replay: main.hud.toast("전투 저장. %s에서 다시 볼 수 있습니다" % ("메뉴" if Gfx.touch else "Esc 메뉴"))
func busy() -> bool: return want.size() > 0
func keep_(b: PackedByteArray, me: int) -> String:
	var r := ReelFile.read(b); if not r or me >= r.ships.size(): return ""
	var kills := 0; var lost := 0; var dead := false
	for i in r.nE: if r.Ei[i * 10 + 1] & 255 == 6: var o := r.Ei[i * 10 + 2] & 0xFFFF; var f := r.Ei[i * 10 + 1] >> 16 & 0xFFFF; kills += int(f == me); dead = dead or o == me; lost += int(o != me and o < r.ships.size() and friend(r.ships, me, o))
	DirAccess.make_dir_recursive_absolute(dir()); var n := Time.get_datetime_string_from_system().replace(":", "").replace("-", "").replace("T", "_"); while FileAccess.file_exists(dir().path_join(n + ".swr")): n += "a"
	var f := FileAccess.open_compressed(dir().path_join(n + ".swr"), FileAccess.WRITE, FileAccess.COMPRESSION_ZSTD); if not f: return ""
	f.store_buffer(b); f.close(); var foes := range(r.ships.size()).filter(func(k): return k != me and not friend(r.ships, me, k) and int(r.ships[k][3]) < 0).size()
	_note(n, {me = me, len = r.len, sys = int(r.H.sys), rule = int(r.H.rule), kind = r.kind(me), ships = r.ships.size(), foes = foes, kills = kills, lost = lost, dead = dead, arena = r.H.at == [0., 0., 0.], star = false, when = Time.get_datetime_string_from_system(false, true)}); prune(); return n
static func friend(S: Array, me: int, k: int) -> bool:
	if k == me: return true
	if int(S[k][3]) >= 0 and int(S[k][3]) != k: return friend(S, me, int(S[k][3])) if int(S[int(S[k][3])][3]) < 0 else false          # a phantom belongs to whoever made it
	return int(S[k][1]) == int(S[me][1]) and int(S[me][1]) != 0
func _note(n: String, m: Dictionary) -> void: var f := FileAccess.open(dir().path_join(n + ".json"), FileAccess.WRITE); if f: f.store_string(JSON.stringify(m))
func list() -> Array:                               ## the newest first
	var L := []
	if not DirAccess.dir_exists_absolute(dir()): return L
	for f in DirAccess.get_files_at(dir()):
		if f.get_extension() != "swr": continue
		var m: Variant = JSON.parse_string(FileAccess.get_file_as_string(dir().path_join(f.get_basename() + ".json"))); if m is Dictionary and m.has("me"): m.name = f.get_basename(); L.append(m)
	L.sort_custom(func(a, b): return a.name > b.name); return L
func star(m: Dictionary) -> void: m.star = not m.star; var q := m.duplicate(); q.erase("name"); _note(m.name, q)
func drop(m: Dictionary) -> void: for e in [".swr", ".json"]: DirAccess.remove_absolute(dir().path_join(m.name + e))
func prune() -> void: var L := list().filter(func(m): return not m.star); for m in L.slice(KEEP): drop(m)

# ------------------------------------------------------------------ the page they are chosen from
static func title(m: Dictionary) -> String:
	var where: String = "연습 전투" if m.arena else Space.systems[clampi(int(m.sys), 0, Space.systems.size() - 1)].name; return "%s   %s" % [where, Fleet.NAME[int(m.kind)]]
static func line(m: Dictionary) -> String:
	return "%s   %d:%02d   적 %d척   격침 %d%s" % [String(m.when).substr(5, 11).replace("-", "."), int(m.len) / 60, int(m.len) % 60, int(m.foes), int(m.kills), "   격침당함" if m.dead else ""]
func fill(v: VBoxContainer) -> void:                ## the rows, each with a star and a way to throw it out
	for c in v.get_children(): v.remove_child(c); c.queue_free()
	var L := list(); var big := Gfx.touch
	if L.is_empty(): var l := Label.new(); l.text = UiKit.words("저장된 전투가 없습니다.\n전투가 끝나면 자동으로 저장됩니다."); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.add_theme_color_override("font_color", HudBase.DIM.lightened(.25)); v.add_child(l); return
	for m in L:
		var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 5); v.add_child(h); var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.size_flags_horizontal = Control.SIZE_EXPAND_FILL; b.text = title(m) + "\n" + line(m); b.add_theme_font_size_override("font_size", 14); for q in [["normal", ""], ["hover", "_hot"], ["pressed", "_on"]]: b.add_theme_stylebox_override(q[0], UiKit.row(q[1], Vector4(16, 8, 12, 9)))
		h.add_child(b); b.pressed.connect(func(): main.open_replay(m))
		var s := Button.new(); s.text = "보관 중" if m.star else "보관"; s.toggle_mode = true; s.button_pressed = m.star; s.focus_mode = Control.FOCUS_NONE; s.custom_minimum_size.x = 74; s.add_theme_font_size_override("font_size", 13); h.add_child(s); s.pressed.connect(func(): star(m); s.text = "보관 중" if m.star else "보관")
		var x := Button.new(); x.text = "삭제"; x.focus_mode = Control.FOCUS_NONE; x.custom_minimum_size.x = 60; x.add_theme_font_size_override("font_size", 13); h.add_child(x); x.pressed.connect(func():
			if x.text == "삭제": x.text = "정말?"; return
			drop(m); fill(v))
	var l := Label.new(); l.text = "최근 %d개만 남습니다. 보관한 전투는 지워지지 않습니다" % KEEP; l.add_theme_font_size_override("font_size", 12); l.add_theme_color_override("font_color", HudBase.DIM.lightened(.25)); v.add_child(l)
