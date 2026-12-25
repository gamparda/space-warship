class_name Harbour extends Node3D
## Ashore: the inside of the station where our ship is made fast (ship/plan_st.py). People live here, missions are given out here and ships are rebuilt here.
const DOOR := "airlock"; const DO := {briefing = "임무 게시판", hangar = "정비창", workshop = "정비창", airlock = "배로 돌아가기"}
const TALK := {mess = ["어서 오세요, 오늘은 카레입니다.", "얼굴 보니 또 밤새 몰았네."], lounge = ["건배!", "그 얘기 들었어? 거기 또 털렸대."], briefing = ["급한 거 하나 들어왔는데요.", "저 말고 게시판 보세요."], hangar = ["또 긁어 왔어요?", "이건 용접이 아니라 기도예요."], cargo = ["발 조심!"], bridge_sn = ["3번 비었어요. 빨리 대세요.", "관제실. 잡담은 짧게."], medbay = ["어디 아프세요?"]}
var inside: Node; var K: Decks; var hb := -1; var away_t := 0.; var door := DOOR; var press := 0.          # press: how far the air in the lock is, 0..1
func setup(i: Node) -> void: inside = i; K = i.decks; hb = int(i.port.hb)
func entry() -> void:
	var r: Dictionary = K.R[DOOR]; K.place = DOOR; K.deck = r.deck; K._new(DOOR, r.T).poll(true); K._deck(r.deck); var o: Vector3 = Decks.OUT[r.side]; inside.pos = r.D + o * 3.2; inside.yaw = atan2(o.z, -o.x); inside.pitch = 0.; K.shut = DOOR; press = 0.; inside.main.sfx.play("air", -4)
func at_hand() -> Array: return ["ashore", 0, DO[K.place]] if DO.has(K.place) else []          # asked last, after the things in the room itself
func use(_h: Array) -> void:
	match K.place:
		"briefing": inside.main.hud.quests.open()
		"airlock": inside.leave()
		_:
			var m: Node3D = inside.main; inside.leave()
			if m.hud.yard.ours(): m.hud.yard.open()
			else: m.hud.berth(false); m.hud.dock.open(ShipView.kind_of(m.net.design))
func words() -> Array:
	if press < 1.: return [str(inside.port.n), "기압을 맞추는 중   %d / 101 kPa" % int(press * 101.), ""]
	return [str(inside.port.n), "임무 게시소 2층   수리 부두 1층   식당과 전망대 2층", ""]
func update(dt: float) -> void:                                       ## the station does not hold on to anybody whose ship is gone
	if press < 1.: press = Harbour.air(press, dt, K, inside.main.sfx)
	var v: Dictionary = inside.main.st.get("nav", {}); away_t = away_t + dt if v.get("hb", -1) != hb or v.get("md", 0) != 0 else 0.
	if away_t > 1.: inside.main.say("배가 떠나 복귀했습니다"); inside.leave()
static func air(p: float, dt: float, K: Decks, x: Sfx) -> float:          ## three seconds; then the inner door may open
	p = minf(1., p + dt / 3.2); if p >= 1.: K.shut = ""; x.play("latch", -4)
	return p
func _down() -> Vector3:                                               ## towards the world below
	var v: Dictionary = inside.main.st.nav; var S: Dictionary = Space.systems[int(v.sy)]; var b := int(S.sites[hb].body); if b < 0 or b >= S.bodies.size(): return Vector3.FORWARD
	return (Space.off(S.bodies[b].p, v.at) - Space.off(S.sites[hb].p, v.at)).normalized()
func turn() -> Basis: return Basis(Quaternion(Vector3(0, .5, .87).normalized(), _down()))          ## the station stands so that the world below fills the glass of the lookout
func eye() -> Vector3:                                                ## at the tip of the station that hangs over the world, clear of its arms
	var v: Dictionary = inside.main.st.nav; return Space.off(Space.systems[int(v.sy)].sites[hb].p, v.at) + _down() * 5200.
