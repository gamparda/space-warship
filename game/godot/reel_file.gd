class_name ReelFile
## A recorded fight (server/reel.h). Numbers are read where they lie; a picture is only unpacked when it is about to be shown.
const NAMES := ["fire", "hit", "disabled", "power", "boom", "severed", "killed", "spinal", "launch", "hot", "fielddown", "phantom", "unmask", "tear", "intercept", "warp", "warpfail", "vent", "arc", "burst", "fuse", "blast", "eject", "shock", "fault", "mended", "burnt", "scramble", "craftlost", "stun", "lame", "revived", "spread", "doused", "vented"]
const SPAN := 4.                              # seconds to a drawer of shots
const STEP := 2.                              # seconds between two points of a track
var H: Dictionary; var len := 0.; var ships: Array = []; var F: PackedByteArray; var M: PackedByteArray; var times := PackedFloat32Array(); var at := PackedInt32Array()
var Sf: PackedFloat32Array; var Si: PackedInt32Array; var Ef: PackedFloat32Array; var Ei: PackedInt32Array; var nS := 0; var nE := 0; var drawer: Array[PackedInt32Array] = []
var mt := PackedFloat32Array(); var mk := PackedInt32Array(); var mn := PackedInt32Array(); var mo := PackedInt32Array()          # changes of the armour: when, whose, how many cells (-1: all of it), where they are written
var _raw := {}; var _d := {}; var _pics := {}; var track := {}; var born := {}; var gone := {}; var icons := {}

static func load_(path: String) -> ReelFile:
	var f := FileAccess.open_compressed(path, FileAccess.READ, FileAccess.COMPRESSION_ZSTD); if not f: return null
	return read(f.get_buffer(f.get_length()))
static func read(b: PackedByteArray) -> ReelFile:
	if b.size() < 16 or b.slice(0, 4).get_string_from_ascii() != "SWR1": return null
	var r := ReelFile.new(); var n := b.decode_u32(4); if n > b.size() - 8: return null
	var h: Variant = JSON.parse_string(b.slice(8, 8 + n).get_string_from_utf8()); if not h is Dictionary or h.get("size", []).size() != 6: return null
	var o := 8 + n; var part := []; for q in h.size: part.append(b.slice(o, o + int(q))); o += int(q)
	if o != b.size(): return null
	r.H = h; r.len = h.len; r.ships = h.ships; r._open(part); return r
func _open(P: Array) -> void:
	var o := 0; for q in H.designs: _raw[int(q[0])] = P[0].slice(o, o + int(q[1])); o += int(q[1])
	Sf = P[1].to_float32_array(); Si = P[1].to_int32_array(); nS = Sf.size() / 9; Ef = P[2].to_float32_array(); Ei = P[2].to_int32_array(); nE = Ef.size() / 10; M = P[3]; F = P[5]
	var If: PackedFloat32Array = P[4].to_float32_array(); var Ii: PackedInt32Array = P[4].to_int32_array(); for i in If.size() / 2: times.append(If[i * 2]); at.append(Ii[i * 2 + 1])
	for i in int(len / SPAN) + 2: drawer.append(PackedInt32Array())
	for i in nS: for j in range(int(Sf[i * 9] / SPAN), mini(int((Sf[i * 9 + 1] + 2.) / SPAN), drawer.size() - 1) + 1): drawer[j].append(i)
	o = 0
	while o + 14 <= M.size(): mt.append(M.decode_float(o)); mk.append(M.decode_u16(o + 4)); mn.append(M.decode_s32(o + 6)); mo.append(o + 14); o += 14 + M.decode_u32(o + 10)
	var last := -9.
	for i in times.size():
		if times[i] - last < STEP and i < times.size() - 1: continue
		last = times[i]; _walk(i)
func _walk(i: int) -> void:                        ## the places only, for the map
	var p := at[i]; var n := F.decode_u16(p); p += 2
	for k in n:
		var w := F.decode_u16(p); var q := Vector3(F.decode_float(p + 2), F.decode_float(p + 10), -F.decode_float(p + 6)); if not track.has(w): track[w] = PackedVector3Array(); born[w] = times[i]
		track[w].append(q); gone[w] = times[i]; if F[p + 34] & 1 == 0 and not H.has("d%d" % w): H["d%d" % w] = times[i]
		p += 42 + F[p + 40] * 4 + F[p + 41] * 6
func design(k: int) -> Dictionary: return design_of(int(ships[k][0]))
func design_of(c: int) -> Dictionary:
	if not _d.has(c): var d: Variant = JSON.parse_string(_raw[c].get_string_from_utf8()) if _raw.has(c) else null; _d[c] = d if d is Dictionary else {}; if _d[c].size(): ShipView.prepare(_d[c])
	return _d[c]
func kind(k: int) -> int: return ShipView.kind_of(design(k))
func find(t: float) -> int: return clampi(times.bsearch(t, false) - 1, 0, maxi(0, times.size() - 1))
func pic(i: int) -> Dictionary:
	if _pics.has(i): return _pics[i]
	if _pics.size() > 40: _pics.clear()
	var p := at[i]; var n := F.decode_u16(p); var S := {}; p += 2
	for k in n:
		var nt := F[p + 40]; var nb := F[p + 41]; var fl := F[p + 34]; var tur := []; var bm := []; var q := p + 42
		for j in nt: tur.append([F.decode_s16(q) * 1e-4, F.decode_s16(q + 2) * 1e-4]); q += 4
		for j in nb: bm.append([F.decode_u16(q), F.decode_u32(q + 2)]); q += 6
		S[F.decode_u16(p)] = {p = Vector3(F.decode_float(p + 2), F.decode_float(p + 10), -F.decode_float(p + 6)), v = Vector3(F.decode_float(p + 14), F.decode_float(p + 22), -F.decode_float(p + 18)), q = Quaternion(F.decode_s16(p + 28), F.decode_s16(p + 32), -F.decode_s16(p + 30), F.decode_s16(p + 26)).normalized(),
			alive = fl & 1, lame = fl & 2, dash = fl & 4, sham = fl & 8, dark = float(fl >> 5 & 1), hull = F[p + 35] / 200., thr = F[p + 36] / 200. * (1.8 if fl & 4 else 1.), heat = F[p + 37] / 100., fld = F[p + 38] / 200., spool = F[p + 39] / 20., tur = tur, beams = bm}
		p = q
	var m := F.decode_u16(p); var c := F.decode_u16(p + 2); p += 4; var A := {}; var B := {}
	for k in m + c:
		(A if k < m else B)[F.decode_u32(p)] = [F.decode_u16(p + 4), F.decode_u16(p + 6), Vector3(F.decode_float(p + 8), F.decode_float(p + 16), -F.decode_float(p + 12)), Vector3(F.decode_float(p + 20), F.decode_float(p + 28), -F.decode_float(p + 24)), Vector3(F.decode_s8(p + 32), F.decode_s8(p + 34), -F.decode_s8(p + 33)) / 127., F[p + 35]]; p += 36
	_pics[i] = {t = times[i], S = S, m = A, c = B}; return _pics[i]
func cells(j: int) -> PackedByteArray:              ## the whole armour as written in line j
	var d := design(mk[j]); var n: int = d.owner.size(); var L := PackedByteArray(); L.resize(n); var o := mo[j]
	for i in (n + 7) / 8:
		var b := M[o + i]; if b == 0: continue
		for q in 8: if b >> q & 1 and i * 8 + q < n: L[i * 8 + q] = 1
	return L
func icon(c: int) -> ImageTexture:                  ## the ship from above, bow to the right, 64 points long
	if not icons.has(c):
		var d := design_of(c); var X := int(d.n[0]); var Y := int(d.n[1]); var Z := int(d.n[2]); var b: PackedByteArray = d.cells.to_ascii_buffer(); var im := Image.create_empty(X, Y, false, Image.FORMAT_RGBA8)
		for x in X: for y in Y:
			var o := (x * Y + y) * Z
			for z in Z: if b[o + z] != 97: im.set_pixel(x, y, Color.WHITE); break
		var r := im.get_used_rect(); im = im.get_region(r); im.resize(128, maxi(10, roundi(128. * r.size.y / r.size.x)), Image.INTERPOLATE_LANCZOS); var o2 := Image.create_empty(136, im.get_height() + 8, false, Image.FORMAT_RGBA8); o2.fill(Color(1, 1, 1, 0)); o2.blit_rect(im, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i(4, 4)); o2.generate_mipmaps(); icons[c] = ImageTexture.create_from_image(o2)
	return icons[c]
