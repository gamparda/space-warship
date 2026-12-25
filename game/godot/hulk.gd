class_name Hulk extends Node3D
## A dead ship from the inside: no light but the red lamps and our own torch, nobody aboard, and five things worth taking, the last of them her flight recorder.
## The server only counts them (Voyage::loot); in which rooms they lie follows from the ship's number, so everybody finds them in the same places.
const N := 5; const AIR := 900.          ## seconds of air in the suit
const DOORS := ["airlock", "pods", "torpedoes", "reactor_dd"]          ## where one comes in, the first of them this ship has
const WHAT := ["예비 부품 상자", "정밀 계기 묶음", "냉각 펌프 한 벌", "의료품 상자", "통신 장비"]
const LOG := [["마지막 항해 기록", "\"엔진 정지. 탈출정 넷 다 보냄.\"", "\"자리가 하나 모자랐다. 괜찮다. 커피는 많다.\""],
	["마지막 항해 기록", "\"셋이 붙었다. 화물선 먼저 보냄.\"", "\"걔들 접는 거 봤다. 그럼 됐지.\""],
	["마지막 항해 기록", "\"원자로 끔. 조용하다.\"", "\"십 년을 탔는데 창밖을 처음 봤다.\""],
	["마지막 항해 기록", "\"전원 이함. 고양이도.\"", "\"부품은 가져가도 됨. 3번 화장실은 쓰지 말 것.\""]]
static var got := {}          ## dead ship -> which of them are gone
var inside: Node; var K: Decks; var id := -1; var press := 0.; var door := ""; var cases: Array = []; var torch := SpotLight3D.new(); var air := AIR; var left := N; var asked := -1; var t := 0.; var log_t := 0.; var log: Array = []; var beep := 0.

func setup(i: Node) -> void:
	inside = i; K = i.decks; id = int(i.hulk.i); left = int(i.hulk.left)
	for s in DOORS: if K.R.has(s) and door == "": door = s
	var g := RandomNumberGenerator.new(); g.seed = hash([int(i.main.st.get("nav", {}).get("sy", 0)), id, 11]); var L: Array = K.D.rooms.map(func(r): return r.slug).filter(func(s): return s != door and not s.begins_with("wc") and s != K.D.bridge and not s.begins_with("bridge") and Room.exists(s)); var last: String = K.D.bridge if K.D.bridge else "blackbox"; L.erase(last)
	for k in N - 1: var s: String = L[g.randi() % L.size()]; L.erase(s); cases.append({room = s, n = null, seed = g.randi(), what = WHAT[(k + id) % WHAT.size()]})
	cases.append({room = last, n = null, seed = g.randi(), what = "항해 기록"}); log = LOG[g.randi() % LOG.size()]
	var gone: Array = got.get_or_add(id, []); for k in N: if gone.size() < N - left and not k in gone: gone.append(k)          # somebody was here before us
	torch.spot_range = 24.; torch.spot_angle = 44.; torch.spot_angle_attenuation = 2.6; torch.light_energy = 8.; torch.light_color = Color(1, .95, .86); torch.shadow_enabled = not Gfx.lite; torch.light_cull_mask = 0xFFFFF; i.vp.add_child(torch)
func gone(k: int) -> bool: return k in got[id]
func entry() -> void:                                                ## one floats over in a suit and stands behind the outer door
	var r: Dictionary = K.R[door]; K.place = door; K.deck = r.deck; K._new(door, r.T).poll(true); K._deck(r.deck); var o: Vector3 = Decks.OUT[r.side]; inside.pos = r.D + o * 1.4; inside.yaw = atan2(o.z, -o.x); inside.pitch = 0.; K.shut = door; press = 0.; inside.main.sfx.play("air", -4)
func at_hand() -> Array:
	var f := Vector3(cos(inside.yaw), 0, -sin(inside.yaw))
	for k in N:
		var c: Dictionary = cases[k]; if c.room != K.place or c.n == null or gone(k): continue
		var d: Vector3 = c.n.global_position - inside.pos; d.y = 0; if d.length() < 1.7 and (d.length() < .5 or f.dot(d.normalized()) > .35): return ["loot", k, "%s %s" % [c.what, "떼어 내기" if k == N - 1 else "챙기기"]]
	return ["home", 0, "배로 돌아가기"] if K.place == door else []
func use(h: Array) -> void:
	if h[0] == "home": inside.leave()
	elif asked < 0: asked = h[1]; inside.main.net.send("loot"); inside.main.sfx.play("latch", -4, .8); get_tree().create_timer(3.).timeout.connect(func(): asked = -1)
func took(v: int) -> void:                                            ## the server says so; v are left
	left = v; var k := asked; asked = -1
	if k < 0: for q in N: if not gone(q): k = q; break          # a comrade found it
	if k < 0: return
	got[id].append(k); if cases[k].n: cases[k].n.queue_free(); cases[k].n = null
	inside.say(cases[k].what + ": 예비 부품 +1" + ("" if v else "   수색 완료. 공훈 +10")); inside.main.sfx.play("lock", -2, 1.2); if k == N - 1: log_t = 14.
	if inside.map.dest == cases[k].room: inside.map.dest = ""; if near(): inside.map.dest = near()
func near() -> String:                                                ## the next signal, by floors first
	var best := ""; var bd := 1e9
	for k in N: if not gone(k): var r: Dictionary = K.R[cases[k].room]; var d: float = r.D.distance_to(inside.pos) + 30. * absf(r.deck - K.deck); if d < bd: bd = d; best = cases[k].room
	return best
func words() -> Array:
	if press < 1.: return [str(inside.hulk.n), "공기를 빼는 중   %d / 0 kPa" % int((1. - press) * 101.), ""]
	var s := near(); var a := "산소 %d:%02d" % [int(air) / 60, int(air) % 60]
	return [str(inside.hulk.n) + "   " + a, ("신호 %d개   가장 가까운 곳: %s" % [left, K.called(s)]) if s else "남은 것 없음", ""]

func _put(c: Dictionary, k: int) -> void:                              ## on the floor beside the furniture, where one can reach it
	var r: Room = K.rooms[c.room]; var W := Crew.Ways.new(); W.setup(r.A, c.room); var g := RandomNumberGenerator.new(); g.seed = c.seed; var best := Vector2(0, 2.); var bs := -1e9; var yaw := 0.
	for p: Vector2 in W.room:
		var s := g.randf() * 1.6 + minf(p.length(), 7.) * .22; var wall := Vector2.ZERO; var free := 0
		for d in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
			if W.ok(p + d * Crew.GRID * 2.): free += 1
			else: wall += d
		if free == 3: s += 2.5
		elif free < 2: s -= 3.
		if s > bs: bs = s; best = p; yaw = atan2(wall.x, wall.y) if wall != Vector2.ZERO else g.randf() * TAU
	var n: Node3D = load("res://models/salvage_%s.glb" % ("log" if k == N - 1 else "case")).instantiate(); for m in n.find_children("*", "MeshInstance3D", true, false): m.layers = Room.LAY | 1; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	r.add_child(n); n.position = Vector3(best.x, 0, best.y); n.rotation.y = yaw + g.randf_range(-.25, .25); c.n = n
	var l := OmniLight3D.new(); l.position = Vector3(.2, .62, .1); l.omni_range = 2.6; l.light_color = Color(1, .4, .15) if k == N - 1 else Color(.3, .85, 1); l.light_cull_mask = 0xFFFFF; n.add_child(l); c.l = l
func update(dt: float) -> void:
	if press < 1.: press = Harbour.air(press, dt, K, inside.main.sfx)
	t += dt; air -= dt; log_t -= dt; beep -= dt; torch.transform = inside.cam.transform.translated_local(Vector3(.16, -.12, 0)); torch.rotation.z = 0.
	if air <= 0.: inside.main.say("산소 소진. 복귀", Color(1, .68, .36)); inside.leave(); return
	if air < 60. and beep <= 0.: beep = 6.; inside.main.sfx.play("alarm", -8, 1.3)
	for k in N:
		var c: Dictionary = cases[k]; if c.n != null and not is_instance_valid(c.n): c.n = null          # the room was forgotten
		if c.n == null and not gone(k) and K.rooms.has(c.room) and K.rooms[c.room].ready_ and K.rooms[c.room].shown: _put(c, k)
		if c.n: c.l.light_energy = 1.1 * smoothstep(.55, 1., sin(t * 3. + k)) + .05
