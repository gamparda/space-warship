class_name HudSide extends HudBase
## The state of our own ship: a hologram of it with the damage in its place, and the few numbers that always matter. Redrawn only when a new report comes in.
var hud: Control; var want := 0.; var sil := TextureRect.new(); var sm := ShaderMaterial.new(); var seen := -99; var job := -1; var out := []; var made := -9.; var of: Node = null; var top := 0.
func _ready() -> void:
	sm.shader = load("res://shaders/sil.gdshader"); sil.material = sm; sil.mouse_filter = MOUSE_FILTER_IGNORE; sil.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; sil.texture_filter = TEXTURE_FILTER_LINEAR; sil.show_behind_parent = true; add_child(sil)
static func project(alive: PackedByteArray, base: PackedByteArray, X: int, Y: int, Z: int) -> Image:
	var b := PackedByteArray(); b.resize(X * Z * 2)
	for x in X: for z in Z:
		var n := 0; var a := 0; var i := x * Y * Z + z
		for y in Y: n += base[i]; a += base[i] & alive[i]; i += Z
		var o := ((Z - 1 - z) * X + x) * 2; b[o] = mini(255, int(255. * sqrt(float(n) / Y) * 1.15)); b[o + 1] = 255 - 255 * a / n if n else 0
	return Image.create_from_data(X, Z, false, Image.FORMAT_RG8, b)
func _process(_dt: float) -> void:
	if job >= 0:
		if WorkerThreadPool.is_task_completed(job): WorkerThreadPool.wait_for_task_completion(job); job = -1; sil.texture = ImageTexture.create_from_image(out[0]); sm.set_shader_parameter("px", Vector2(out[0].get_size()))
		return
	var v: ShipView = main.ships.get(main.my_id); if not v or not is_visible_in_tree(): return
	if v == of and v.ver == seen or Net.now() - made < .7 and v == of: return
	of = v; seen = v.ver; made = Net.now(); var al := v.alive.duplicate(); var ba: PackedByteArray = v.tab.base; var n := [v.nx, v.ny, v.nz]; job = WorkerThreadPool.add_task(func(): out = [project(al, ba, n[0], n[1], n[2])])
func _exit_tree() -> void: if job >= 0: WorkerThreadPool.wait_for_task_completion(job)
func _draw() -> void: if main and main.st.size(): status(main.st.me, main.target())

func turret_state(m: Dictionary, t: Dictionary, u: Array) -> Array:       ## [in one word, colour, how far loaded]
	var x: Array = m.mods[u[0]]
	if x[0] <= 0: return ["파괴", RD, 0.]
	if not x[1]: return ["꺼짐", DIM, 0.] if m.get("off", []).has(float(u[0])) else ["정전", RD, 0.]
	if m.hot: return ["과열", RD, 0.]
	if m.dark > 0 or m.spool > 0: return ["차단", DIM, 0.]
	if u[3] < 1: return ["장전", CY, u[3]]
	if u[7] == m.tgt and t.has("pos") and t.pos.length() > main.net.design.get("reach", 1e9): return ["멂", OR, 1.]
	if u[7] < 0: return ["대기", Color(TX, .45), 1.]
	if not u[4] or u[6]: return ["사각", OR, 1.]
	return ["조준", CY, 1.] if u[5] else ["선회", TX, 1.]

const FIRST := ["배선", "추진제", "방열판", "탄약고", "미사일", "주포", "축전기", "엔진", "반응로", "지휘실", "센서"]
func status(m: Dictionary, t: Dictionary) -> void:
	var D: Array = main.net.design.mods; var N: Array = main.net.design.n; var W := 312.; var H := clampf(W * float(N[2]) / float(N[0]), 64., 130.); var o := Vector2(30, size.y - 104 - H); top = o.y; sil.position = o; sil.size = Vector2(W, H); shade(Rect2(0, o.y - 30, size.x, size.y - o.y + 30), Vector2.DOWN, .8)
	sm.set_shader_parameter("heat", m.heat); sm.set_shader_parameter("field", m.get("fld", 0.)); sm.set_shader_parameter("alive", 1. if m.alive and m.dark <= 0 else 0.)
	var C: float = main.net.design.get("cell", 5.); var at := func(i: int) -> Vector2: var c := Net.g(D[i].c); return o + Vector2((c.x / (float(N[0]) * C) + .5) * W, (.5 - c.y / (float(N[2]) * C)) * H)
	var tot := 0.; for i in D.size(): tot += m.mods[i][0]
	tot = minf(tot / D.size(), m.get("hl", 1.)); var bad := {}; var away: Array = m.get("off", []); var shut := 0
	for i in D.size():
		if away.has(float(i)): shut += 1; if m.mods[i][0] > 0: continue
		if D[i].type in ["turret", "pd", "coil", "decoy", "rcs"] or m.mods[i][0] > 0 and m.mods[i][1]: continue
		var p: Vector2 = at.call(i); draw_colored_polygon(PackedVector2Array([p + Vector2(0, -4.5), p + Vector2(4.5, 0), p + Vector2(0, 4.5), p + Vector2(-4.5, 0)]), RD if m.mods[i][0] <= 0 else OR); var n: String = main.part_name(D[i]).get_slice(" ", 0) + (" 파괴" if m.mods[i][0] <= 0 else " 정전"); bad[n] = bad.get(n, 0) + 1
	for u in m.tur: var q := turret_state(m, t, u); var p: Vector2 = at.call(int(u[0])); draw_circle(p, 4.6, Color(0, 0, 0, .55), true, -1, true); draw_arc(p, 4.6, -PI / 2, -PI / 2 + TAU * (q[2] if q[2] > 0 else 1.), 20, q[1], 1.7, true); if q[0] == "조준": draw_circle(p, 1.9, q[1], true, -1, true)
	var k := 0
	var ks: Array = bad.keys(); ks.sort_custom(func(a, b): return FIRST.find(a.get_slice(" ", 0)) > FIRST.find(b.get_slice(" ", 0)))          # what matters most stands lowest, where the eye is
	if shut: put(font, Vector2(o.x + W, o.y - 8), "꺼 둔 장치 %d   F2" % shut, OR, 12, 2)
	if ks.size() > 5: put(font, Vector2(o.x, o.y - 8 - 5 * 17), "그 밖에 %d가지" % (ks.size() - 5), Color(TX, .5), 12)
	for n in ks: if k < 5: put(font, Vector2(o.x, o.y - 8 - k * 17), n + (" ×%d" % bad[n] if bad[n] > 1 else ""), RD if "파괴" in n else OR, 12); k += 1
	# hull, heat, charge: a number and a hairline
	var y := size.y - 66.; var L := [["함체", tot, RD if tot < .4 else OR if tot < .7 else TX], ["열", m.heat, RD if m.heat > .8 else OR if m.heat > .5 else TX], ["전력", m.e, RD if m.dark > 0 else CY]]
	for i in 3: var p := Vector2(o.x + i * 74, y); put(font, p - Vector2(0, 20), L[i][0], Color(TX, .5), 11); var w := put(num, p, "%d" % roundi(L[i][1] * 100), L[i][2], 22); put(num, p + Vector2(w + 2, 0), "%", Color(TX, .45), 12); UiKit.gauge(self, Rect2(p + Vector2(-2, 6), Vector2(68, 16)), L[i][1], L[i][2])
	var nv: Dictionary = main.st.get("nav", {}); var ms: float = nv.sp if nv.get("md", 0) == 2 else m.vel.length(); var fast := ["%d" % ms, "m/s"] if ms < 1e4 else ["%.1f" % (ms / 1e3) if ms < 1e5 else "%d" % (ms / 1e3), "km/s"] if ms < 1e7 else ["%.2f" % (ms / 2.998e8), "광속"]
	var p2 := Vector2(o.x + W, y); var sp := put(num, p2, fast[0], TX, 30, 2); put(font, p2 - Vector2(sp + 6, 0), fast[1], Color(TX, .45), 11, 2)
	# throttle: where it is, and where we want it
	var ty := size.y - 36.; UiKit.gauge(self, Rect2(o.x - 2, ty - 4, W + 4, 16), m.thr, TX); if not m.match: var tx: float = o.x + 3 + (W - 6) * main.want; draw_colored_polygon(PackedVector2Array([Vector2(tx, ty + 9), Vector2(tx - 5, ty + 16), Vector2(tx + 5, ty + 16)]), CY)
	put(font, Vector2(o.x, ty + 30), "역추진   %.1f g" % m.g if m.get("ret", 0.) > .05 else "제동" if m.get("brk", 0) else "속력 조절 %d%%" % (m.thr * 100) if nv.get("md", 0) == 2 else "추력 %d%%   %.1f g" % [m.thr * 100, m.g], Color(TX, .6), 11); var tail := "격침 %d" % m.kills if m.kills else ""
	if m.get("nc", 1) > 1: 
		var ready := 0
		for q in main.st.trk: ready += int(q.get("lk", 0) and q.l >= 3 and q.get("alive", 1) != 0)
		if ready: tail += "   동시 락온 %d/%d" % [ready, m.nc]
	put(font, Vector2(o.x + W, ty + 30), tail, Color(TX, .6), 11, 2)
