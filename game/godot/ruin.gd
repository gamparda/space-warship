class_name Ruin extends Node3D
## One of the six ruins from the inside (server/ruin_server.h): one room, somebody's lamps still on, five things to look at. What was found stays found, but can be read again.
## The first, fourth and sixth have rooms of their own (ship/room_ruin_a, _d, _e.py); in the others a room like one of ours does.
const N := 5; const ALL := 31
## as in sim/almanac.cpp, same order: where it is, its name, what one sees first
const PLACE := [["리치", "폴터가이스트 관측소", "망원경이 아직 하늘을 보고 있다. 의자 하나는 창 쪽으로 돌려 놓았다."], ["느린 펄서 J0901", "일흔여섯 번째 초", "불이 76초마다 한 번 켜진다. 발전기는 꺼져 있다."], ["궁수자리 A*", "마중", "안쪽 시계는 전부 맞다. 바깥보다 41년 느리게."],
	["오메가 센타우리", "마지막 우체국", "창구에 종이 있다. 누르면 아직 울린다."], ["독거미성운", "분만실", "출생 기록이 한 권 있다. 마지막 장은 내일 날짜다."], ["J0313-1806", "먼저 온 배", "천장을 밟고 들어간다. 식탁은 머리 위에 있다."]]
const TEXT := [
	[["마지막 관측 일지", "90년째. 별 이상 없음. 내일 온다.", "의자는 창 쪽으로 돌려 놓았다."], ["황동 접안렌즈", "할머니가 갈고, 아빠가 닦고, 내가 들여다봤다.", "셋 다 같은 자리에 지문을 남겼다."], ["유리 건판", "73년째 사진. 구석에 점이 하나 있다.", "뒷면에 「먼지 아님! 닦지 말 것!」"], ["양철 과자통", "과자는 없고 편지가 서른 통 있다.", "답장은 전부 「조금만 더 기다려 볼게」로 끝난다."], ["베개 밑 사진", "망원경 앞에 세 사람이 웃고 있다.", "뒷면에 「교대는 웃으면서」."]],
	[["발전기", "연료 밸브가 잠겨 있다.", "꼬리표에 「퇴근함」이라고 적혀 있다."], ["벽시계", "초침을 떼어 서랍에 넣어 놨다.", "서랍에는 초침이 세 개 있다."], ["뜨개질거리", "목도리가 4미터다. 불이 켜질 때마다 한 코씩 떴다고 적혀 있다.", "마지막 코는 바늘에 걸려 있다."],
		["컵라면", "뚜껑에 「불 세 번」이라고 적어 놨다.", "3분 48초다. 좀 분다."], ["전구 상자", "예비 전구가 마흔 개다. 서른아홉 개는 새것이다.", "하나는 다 쓴 걸 도로 넣었다."]],
	[["현수막", "「어서 와요 정수」. 접힌 자국대로 색이 바랬다.", "테이프는 여러 번 새로 붙였다."], ["케이크 상자", "영수증이 붙어 있다. 초는 여덟 개 달라고 했다.", "옆에 마흔한 개들이 초가 한 상자 더 있다."], ["방명록", "해마다 같은 날 두 사람이 이름을 적었다.", "서른 번째부터는 한 사람이다."],
		["도착 안내판", "1편 「연착」. 나머지 칸은 비어 있다.", "예정 시각은 오늘이다."], ["외투", "옷걸이에 어린이 외투가 걸려 있다.", "소매를 두 번 내어 달았다."]],
	[["사서함 117호", "열쇠가 꽂힌 채 열려 있다. 안에는 새 열쇠가 있다.", "쪽지: 「열쇠 잃어버리지 마세요」."], ["낀 소포", "분류기가 이것 하나 때문에 멈췄다.", "취급 주의 도장이 열한 개 찍혀 있다."], ["수취인 불명", "편지가 무릎까지 쌓였다.", "맨 위 것은 받는 사람 칸에 「아무나」라고 적혀 있다."], ["창구 서랍", "우표와 잔돈이 있다. 잔돈은 1원도 틀리지 않는다.", "우표는 한 장만 비싸다. 그림이 고양이다."], ["국장의 책상", "주인 없는 편지에 답장을 쓰고 있었다. 이백 통쯤 된다.", "마지막 장: 「저도 잘 지냅니다. 비는 안 옵니다.」"]],
	[["출생 기록", "몸무게 칸에 숫자가 서른두 자리다. 단위는 킬로그램이다.", "비고란에 「건강함」이라고 적혀 있다."], ["발찌", "이름표가 한 봉지 있다.", "둘레 칸에 전부 「안 맞음」이라고 적혀 있다."], ["면회 시간표", "오전 열 시부터 오후 네 시까지. 보호자 한 명.", "그 밑에 「삼백만 년 뒤에 다시 오세요」."],
		["젖병 소독기", "안에 커피 잔이 네 개 있다.", "문에 「커피 잔 넣지 마시오」라고 붙어 있다."], ["유리창", "이마 자국이 여럿이다. 다 어른 키다.", "「닦지 마세요」라는 쪽지가 붙어 있다."]],
	[["깡통", "빈 깡통이 줄 맞춰 서 있다. 벽에는 날짜를 새겼다.", "일요일마다 복숭아였다."], ["주방 서랍", "숟가락이 천장에 쏟아져 있다. 여기서는 바닥이다.", "국자만 제자리에 걸려 있다."], ["바위 틈 가방", "갈아입을 옷과 우리 배 도면이 들어 있다.", "3번 화장실에 동그라미를 쳐 놨다."], ["항해 기록 장치", "「도착. 아무도 없음. 먼저 온 듯.」", "「커피 올려놓음. 잔은 넉넉함.」"], ["터진 사물함", "제복 치수가 우리 승무원들과 같다.", "꾸러미 받는 사람 칸에 우리 배 번호가 적혀 있다."]]]
const CALL := "수신 1건. 보낸 곳: 우리 배. \"불 켜 놨음. 천천히 와도 됨.\""          ## after the fourth

# ------------------------------------------------------------------ what the server says, and the places on the maps
static func mark() -> void:                                            ## the ruins stand on the maps under their own names
	for s in Space.systems:
		for q in PLACE:
			if s.name != q[0]: continue
			var at := -1; for k in [4, 1]: for j in s.sites.size(): if at < 0 and s.sites[j].kind == k: at = j
			if at >= 0: s.sites[at].name = q[1]; s.sites[at].ruin = PLACE.find(q)
static func site(sys: Dictionary) -> Dictionary:
	for n in sys.sites: if n.has("ruin"): return n
	return {}
static func hear(main: Node3D, m: Dictionary) -> void:
	if m.t == "alm":
		for e in m.get("new", []): main.say("탐사 기록: %s   +%d cr" % [AlmanacText.E[int(e)][0], AlmanacText.PAY[int(e)]], Color(1, .84, .5))
		return
	if m.t != "ruin": return
	var v: Node3D = main.inside.visit if main.inside.hulk.has("ruin") else null; var i := int(m.i)
	match m.k:
		"in": if not main.ferry and not main.inside.away(): _enter(main, i, int(m.m))
		"find": if v and v.has_method("found"): v.found(int(m.v), int(m.m))
		"done": main.say("%s 조사 완료.   유적 %d / 6" % [PLACE[i][1], int(m.v)], Color(1, .84, .5)); main.sfx.play("lock", 2, .8)
		"signal": await main.get_tree().create_timer(9.).timeout; main.say(CALL, Color(.56, .83, .91)); main.sfx.play("beep", -4, .7)
static func _enter(main: Node3D, i: int, mask: int) -> void:
	var n := House.new(); n.main = main; n.hulk = {ruin = i, i = -1, k = 0, left = 0, n = PLACE[i][1], mask = mask}; main.add_child(n)
	var to := func():                                                  # the lock of the place, seen from our ship; it looks our way
		var p := where(main); return [p, -p.normalized()] if p.is_finite() and p.length() > 1. else []
	main._over(n, to)
static func where(main: Node3D) -> Vector3:                            ## from our ship to the ruin of this system
	var v: Dictionary = main.st.get("nav", {}); if v.is_empty(): return Vector3.INF
	var n := site(Space.systems[int(v.sy)]); return Space.off(n.p, v.at) if n.size() else Vector3.INF

# ------------------------------------------------------------------ inside
var inside: Node; var K: Decks; var id := 0; var mask := 0; var door := ""; var spots: Array = []; var press := 0.; var asked := -1; var t := 0.; var log_t := 0.; var log: Array = ["", "", ""]; var torch := SpotLight3D.new(); var case_ := true
func setup(i: Node) -> void:
	inside = i; K = i.decks; id = int(i.hulk.ruin); mask = int(i.hulk.mask); door = K.D.bridge
	torch.spot_range = 20.; torch.spot_angle = 46.; torch.spot_angle_attenuation = 2.6; torch.light_energy = 2.2; torch.light_color = Color(1, .95, .86); torch.shadow_enabled = false; torch.light_cull_mask = 0xFFFFF; i.vp.add_child(torch)
func has(k: int) -> bool: return mask >> k & 1 == 1
func entry() -> void:
	var r: Dictionary = K.R[door]; K.place = door; K.deck = 2; K._new(door, r.T).poll(true); inside.pos = Vector3(0, 0, 1.2); inside.yaw = -PI / 2; inside.pitch = 0.; K.shut = door; press = 0.; inside.main.sfx.play("air", -4); _put()
	show_([PLACE[id][1], PLACE[id][2], ""])
func show_(L: Array) -> void: log = L; log_t = 9.
func near() -> String: return ""                                       ## one room: no strip of light on the floor
func took(_v: int) -> void: pass
func at_hand() -> Array:
	var f := Vector3(cos(inside.yaw), 0, -sin(inside.yaw)); var best := -1; var bd := 1.9
	for k in spots.size():
		var d: Vector3 = spots[k].p - inside.pos; d.y = 0; var l := d.length(); if l < bd and (l < .5 or f.dot(d / l) > .45): bd = l; best = k
	if best >= 0: return ["loot", best, "%s 다시 보기" % TEXT[id][best][0] if has(best) else "살펴보기"]
	return ["home", 0, "배로 돌아가기"] if inside.pos.z < 1.6 else []
func use(h: Array) -> void:
	if h[0] == "home": inside.leave()
	elif has(h[1]): show_(TEXT[id][h[1]]); inside.main.sfx.play("click", -8)
	elif asked < 0: asked = h[1]; inside.main.net.send("find %d" % asked); inside.main.sfx.play("latch", -6, .9); get_tree().create_timer(2.).timeout.connect(func(): asked = -1)
func found(k: int, m: int) -> void: mask = m; asked = -1; show_(TEXT[id][k]); inside.main.sfx.play("lock", -5, 1.2)
func words() -> Array:
	var n := 0; for k in N: n += int(has(k))
	return [PLACE[id][1], "기압을 맞추는 중   %d / 101 kPa" % int(press * 101.) if press < 1. else "살펴본 것 %d / %d" % [n, N], ""]
static func _point(q) -> Vector3:                                      ## a spot as the room's facts give it: [x, y, z], [name, [x, y, z]] or {p = [x, y, z]}
	if q is Dictionary: for k in ["p", "at", "pos"]: if q.has(k): return _point(q[k])
	if q is Array and q.size() >= 3 and (q[0] is float or q[0] is int): return Vector3(q[0], q[1], q[2])
	if q is Array: for e in q: if e is Array or e is Dictionary: return _point(e)
	return Vector3.INF
func _put() -> void:
	var r: Room = K.rooms[door]; var L: Array = []; var S = r.A.get("spots", []); if S is Dictionary: S = S.values()
	for q in S: var p := _point(q); if p.is_finite() and L.size() < N: L.append(p)
	case_ = L.size() < N
	if case_:                                                          # a room that names none: spread over its floor, along the furniture, always the same
		L = []; var W := Crew.Ways.new(); W.setup(r.A, door); var g := RandomNumberGenerator.new(); g.seed = 40 + id
		for k in N:
			var best := Vector2(0, 2); var bs := -1e9
			for p: Vector2 in W.room:
				if p.y < 2.2: continue
				var s := g.randf(); var free := 0; for d in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]: free += int(W.ok(p + d * Crew.GRID * 2.))
				s += 2. if free == 3 else -2. if free < 2 else 0.; for o in L: s -= 6. * maxf(0., 1. - Vector2(o.x, o.z).distance_to(p) / 2.6)
				if s > bs: bs = s; best = p
			L.append(Vector3(best.x, 0, best.y))
	for k in N:
		var n := Node3D.new(); n.position = L[k]; r.add_child(n)
		if case_: var c: Node3D = load("res://models/salvage_%s.glb" % ("log" if k == N - 1 else "case")).instantiate(); n.add_child(c); c.rotation.y = k * 1.3; for m in c.find_children("*", "MeshInstance3D", true, false): m.layers = Room.LAY | 1
		var l := OmniLight3D.new(); l.position = Vector3(0, .62 if case_ else .3, .1); l.omni_range = 1.8; l.light_color = Color(1, .72, .36); l.light_cull_mask = 0xFFFFF; l.shadow_enabled = false; n.add_child(l); spots.append({p = r.origin * L[k], l = l})
func update(dt: float) -> void:
	if press < 1.: press = Harbour.air(press, dt, K, inside.main.sfx); K.shut = door          # there is nothing behind the outer door but the boat
	t += dt; log_t -= dt; torch.transform = inside.cam.transform.translated_local(Vector3(.16, -.12, 0)); torch.rotation.z = 0.
	for k in spots.size(): spots[k].l.light_energy = 0. if has(k) else .25 + .75 * smoothstep(.2, 1., sin(t * 2.2 + k * 1.3))

# ------------------------------------------------------------------ a deck plan of one room, and an inside that has nothing else
class Plan extends Decks:
	func read(_p: String) -> void:
		var id: int = inside.hulk.ruin; var s := "ruin_" + "abcdfe"[id]; if not Room.exists(s) or not FileAccess.file_exists("res://models/interior_%s.json" % s): s = ["astronomy", "switchgear", "lounge", "archive", "medbay", "mess"][id]
		var b := Rect2(-1, 0, 2, 2); for f in Interior.anchors(s).floors: b = b.merge(Rect2(f[0], maxf(0., f[2]), f[1] - f[0], f[3] - maxf(0., f[2])))
		var c := 6.; var o := -60.; D = {pre = "ruinpassage", stairs = "", low = 0, bridge = s, reactor = s, cell = c, x0 = o, z0 = o, high = 5., names = ["", "", Ruin.PLACE[id][1], "", ""], y = [10., 5., 0., -5., -10.], fault = {}, rooms = [], tower = [], crawl = [], sees = [{}, {}, {}, {}, {}]}
		var r := {slug = s, deck = 2, yaw = 0, at = [0., 0.], door = [0., 0.], cell = [10, 10], side = "d", dw = 1., name = Ruin.PLACE[id][1], rect = [(b.position.x - o) / c, (b.position.y - o) / c, (b.end.x - o) / c, (b.end.y - o) / c], box = [b.position.x, b.end.x, -.2, b.end.y], T = Transform3D.IDENTITY, I = Transform3D.IDENTITY, c = Vector2i(10, 10), D = Vector3.ZERO}
		D.rooms.append(r); R[s] = r; place = s; for k in 5: sees.append({})
	func called(_s: String) -> String: return Ruin.PLACE[int(inside.hulk.ruin)][1]
	func sparks_at() -> Array: return [Vector3(0, 2.6, 2.), Vector3(1, 2.6, 3.), Vector3(-1, 2.6, 4.)]

class House extends Interior:
	func wanted() -> String: return "ruin"
	func seen(w: String) -> bool: return w == "bridge" and decks.seen(decks.D.bridge)
	func _plot(_m: Dictionary) -> void: pass
	func _over_there() -> void: var p := Ruin.where(main); if p.is_finite(): main.cam.position += p
	func _unseen(dt: float) -> void:
		in_t += dt; sun.visible = seen("bridge"); core_l.visible = false; var r: Room = decks.rooms.get(decks.D.bridge); var blind: bool = r != null and r.ready_ and r.A.get("windows", []).is_empty() and r.A.get("glass", []).is_empty(); main.get_viewport().disable_3d = blind
		env.background_mode = Environment.BG_COLOR if blind else Environment.BG_CLEAR_COLOR
	func _build() -> void:
		made = true; plan = "ruin"; halls = []; force = {dark = .85 if int(hulk.ruin) in [1, 2, 4] else 0., hurt = 0., e = .4}; chair = Vector3(4, 0, 0); core = Vector3(0, -200, 0); decks = Ruin.Plan.new(); decks.inside = self; decks.read(plan); pos = Vector3(0, 0, 1.2)
		pmat = ShaderMaterial.new(); pmat.shader = load("res://shaders/interior_whole.gdshader"); pmat.set_shader_parameter("tex_a", load("res://textures/detail.png")); pmat.set_shader_parameter("tex_n", load("res://textures/panel.png")); pmat.set_shader_parameter("core_room", 0.); pmat.set_shader_parameter("baked", false); mats.append(pmat)
		env.background_mode = Environment.BG_CLEAR_COLOR; env.background_color = Color.BLACK; env.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED; env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED; env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = 1.25; env.glow_enabled = true; env.glow_intensity = .6; env.glow_hdr_threshold = 1.; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE; env.adjustment_enabled = true; env.adjustment_contrast = 1.06; env.ssao_enabled = not Gfx.lean; env.ssao_radius = .6; env.ssao_intensity = 1.6
		cam.environment = env; cam.near = .06; cam.far = 160.; cam.fov = FOV; vp.add_child(cam); cam.current = true
		sun.light_energy = 1.5; sun.light_color = Color(1, .95, .87); sun.shadow_enabled = true; sun.directional_shadow_max_distance = 30; sun.shadow_bias = .09; sun.shadow_normal_bias = 3.4; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; sun.light_cull_mask = 1; vp.add_child(sun); flash.light_cull_mask = 1; flash.position = Vector3(0, 2.5, -200); vp.add_child(flash); core_l.position = core; vp.add_child(core_l)
		pvp.size = Vector2i(1280, 1280); pvp.disable_3d = true; pvp.render_target_update_mode = SubViewport.UPDATE_DISABLED; pvp.transparent_bg = false; add_child(pvp); panels.main = main; panels.size = Vector2(1280, 1280); pvp.add_child(panels)
		sm = ShaderMaterial.new(); sm.shader = load("res://shaders/screen.gdshader"); em = sm.duplicate(); sm.set_shader_parameter("tex", pvp.get_texture()); em.set_shader_parameter("tex", main.zoom.get_texture())
		for v in decks.sparks_at(): sparks.append(_puff(v, Color(1, .62, .25, 1), 60, .9, Vector3(0, -1, 0), 4.2, .016, true))
		wreck = Wreck.new(); vp.add_child(wreck); wreck.setup(self, pmat); vp.add_child(decks); decks.setup(self); map = DeckMap.new(); layer.add_child(map); map.setup(self); visit = Ruin.new(); vp.add_child(visit); visit.setup(self)
		var mk: Callable = main.sfx.make; main.sfx.own("step", .16, func(q, n): return (sin(TAU * 92 * q) * .5 + sin(TAU * 410 * q) * .12 + n * .25) * exp(-q * 34), .3); main.sfx.own("door", .6, func(q, n): return n * .3 * sin(PI * minf(1, q / .5)) + sin(TAU * 74 * q) * exp(-absf(q - .5) * 40) * .4, .2); main.sfx.own("hiss", 1.4, func(q, n): return n * .5 * sin(PI * q / 1.4), .6)
		hum.bus = "Hum"; hum2.bus = "Hum"; hum.stream = main.sfx.loop("l_void", func(q, n): return sin(TAU * 50 * q) * .12 + n * .05, .2); hum2.stream = main.sfx.loop("l_fan", func(q, n): return sin(TAU * 41 * q) * .2 + n * .05, .3)
