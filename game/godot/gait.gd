class_name Gait extends SkeletonModifier3D
## Feet that stand where they were put down. The clips only know a straight walk at one speed; here a foot on the floor is held to its place while the body goes on or turns,
## and when it has been left too far behind it takes a step. The head turns to whoever is near. Runs after the clip, on the pose the clip gave.
const STAND := ["idle", "look", "tablet", "drink", "press", "wave", "salute", "spray"]; const LEGS := ["L", "R"]
var who: Crew.Person; var bones: Array = []; var head := -1; var chest := -1; var rest_h := 0.; var l1 := 0.; var l2 := 0.; var on := 0.
var foot := [null, null]          # of each: at (floor, the parent's axes), yaw, down, off (how far from the clip's place), t (the step under way)
var was := Vector3.INF; var look_yaw := 0.; var look_to := 0.; var slid := [0., 0.]
func setup(p: Crew.Person, s: Skeleton3D) -> void:
	who = p; for q in LEGS: bones.append([s.find_bone("thigh." + q), s.find_bone("shin." + q), s.find_bone("foot." + q)])
	head = s.find_bone("head"); chest = s.find_bone("chest"); var B: Array = bones[0]; var a := s.get_bone_global_rest(B[0]).origin; var b := s.get_bone_global_rest(B[1]).origin; var c := s.get_bone_global_rest(B[2]).origin; l1 = a.distance_to(b); l2 = b.distance_to(c); rest_h = c.y; s.add_child(self)
func _process_modification_with_delta(dt: float) -> void:
	var s := get_skeleton(); if s == null or who == null or dt <= 0.: return
	_head(s, dt); var T := who.transform * who.global_transform.affine_inverse() * s.global_transform; var moved := who.position.distance_to(was); was = who.position
	var walks: bool = who.clip in ["walk", "run"]; var want := 1. if who.glide <= 0. and (walks or who.clip in STAND) else 0.; on = move_toward(on, want, dt * 5.)
	if moved > .4 or on <= 0.: foot = [null, null]; return
	var I := T.affine_inverse()
	for i in 2:
		var B: Array = bones[i]; var pose := s.get_bone_global_pose(B[2]); var a := T * pose.origin; var yaw := who.rotation.y; var up := pose.origin.y - rest_h
		if foot[i] == null: foot[i] = {at = a, yaw = yaw, down = up < .02, t = -1., from = a, y0 = yaw, gone = false, off = Vector3.ZERO}
		var f: Dictionary = foot[i]; var o: Dictionary = foot[1 - i] if foot[1 - i] != null else f; var far := Vector2(f.at.x - a.x, f.at.z - a.z).length(); var bent := absf(angle_difference(f.yaw, yaw)); var lift := 0.; var before: Vector3 = f.at
		if walks:                                       # the clip says when a foot is up
			var short_ := (I * Vector3(f.at.x, a.y, f.at.z)).distance_to(s.get_bone_global_pose(B[0]).origin) > (l1 + l2) * .999
			if up > .022: f.gone = false
			elif f.down and short_ and o.down: f.gone = true          # the leg is at its end and the other one stands: the heel comes off a little early
			if up < .022 and who.v > .12 and not f.gone:
				if not f.down: f.down = true; f.t = -1.
				if far > .16: f.at = f.at.lerp(a, 1. - exp(-dt * 10.))          # the way bends more than the leg can follow
			else:
				if f.down: f.off = Vector3(f.at.x - a.x, 0, f.at.z - a.z)
				f.down = false; f.off *= exp(-dt * 14.); f.at = a + f.off; f.yaw = lerp_angle(f.yaw, yaw, 1. - exp(-dt * 14.))
		else:                                           # standing: one foot at a time, and only when it must
			if f.t < 0. and (far > .075 or bent > .42 or not f.down) and (o.t < 0. or o.t > .8): f.t = 0.; f.gone = false; f.off = Vector3.ZERO; f.from = f.at; f.y0 = f.yaw
			if f.t >= 0.:
				f.t += dt / .24; var k := smoothstep(0., 1., minf(f.t, 1.)); f.at = f.from.lerp(a, k); f.yaw = lerp_angle(f.y0, yaw, k); lift = sin(PI * minf(f.t, 1.)) * minf(.045, .012 + far * .25 + bent * .03); f.down = false
				if f.t >= 1.: f.t = -1.; f.down = true
		if f.down: slid[i] = Vector2(f.at.x - before.x, f.at.z - before.z).length() / dt
		f.at.y = a.y; var to := I * Vector3(f.at.x, a.y + lift * who.scale.x, f.at.z); _leg(s, B, pose.origin.lerp(to, on), angle_difference(yaw, f.yaw) * on)
func _leg(s: Skeleton3D, B: Array, to: Vector3, turn: float) -> void:
	var A := s.get_bone_global_pose(B[0]); var M := s.get_bone_global_pose(B[1]); var F := s.get_bone_global_pose(B[2]); var d := to - A.origin; var L := clampf(d.length(), absf(l1 - l2) + .004, (l1 + l2) * .998); d = d.normalized()
	var x := (l1 * l1 - l2 * l2 + L * L) / (2. * L); var knee := M.origin - A.origin; var n := knee - d * knee.dot(d); if n.length() < .004: n = Vector3(0, 0, 1) - d * d.z
	n = n.normalized(); var m := A.origin + d * x + n * sqrt(maxf(l1 * l1 - x * x, 0.)); var e := A.origin + d * L
	A.basis = Basis(Quaternion((M.origin - A.origin).normalized(), (m - A.origin).normalized())) * A.basis; M.basis = Basis(Quaternion((F.origin - M.origin).normalized(), (e - m).normalized())) * M.basis; M.origin = m
	F.basis = Basis(Vector3.UP, turn) * F.basis; F.origin = e; s.set_bone_global_pose(B[0], A); s.set_bone_global_pose(B[1], M); s.set_bone_global_pose(B[2], F)
func _head(s: Skeleton3D, dt: float) -> void:
	look_yaw = lerpf(look_yaw, look_to, 1. - exp(-dt * 5.)); if absf(look_yaw) < .01: return
	var H := s.get_bone_global_pose(head); var C := s.get_bone_global_pose(chest); C.basis = Basis(Vector3.UP, look_yaw * .2) * C.basis; s.set_bone_global_pose(chest, C); H = s.get_bone_global_pose(head); H.basis = Basis(Vector3.UP, look_yaw * .75) * H.basis; s.set_bone_global_pose(head, H)
