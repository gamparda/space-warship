class_name Flock extends Node3D
## The craft of carriers. One mesh drawn many times; how they bank and burn is worked out here from what the server tells of place, speed and nose.
const MOST := 120
var mm := MultiMesh.new(); var seen := {}          # seen: which way each one is turned

func _ready() -> void:
	mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = ShipView.parts["Kestrel"]; mm.instance_count = MOST; mm.visible_instance_count = 0
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = ShipView.make_mat(5.); mi.custom_aabb = AABB(-Vector3.ONE * 4e5, Vector3.ONE * 8e5); add_child(mi)

func update(st: Dictionary, dt: float, mp: Dictionary, frame_no: float, fx: FX) -> Array:
	## draws them, gives back what their lasers burn. mp: where the missiles are
	var L := []; var n := 0; var at := {}; var C: Array = st.get("cr", []); var mv: Vector3 = st.me.vel
	for g in C: at[int(g[0])] = Net.g([g[1], g[2], g[3]]) + (Net.g([g[4], g[5], g[6]]) - mv) * st.dt
	for g in C:
		if n >= MOST: break
		var id := int(g[0]); var p: Vector3 = at[id]; var d := Net.g([g[7], g[8], g[9]]).normalized(); if d == Vector3.ZERO: d = Vector3.RIGHT
		var up: Vector3 = st.me.rot * Vector3.UP; var q0: Quaternion = seen.get(id, [Quaternion(_turned(d, up)), 0.])[0]
		var lean := d - q0 * Vector3.RIGHT; var q := q0.slerp(Quaternion(_turned(d, (up + lean * 7.).normalized())), 1. - exp(-dt * 7.))          # leans into a turn
		seen[id] = [q, frame_no]; var B := Basis(q); mm.set_instance_transform(n, Transform3D(B, p)); n += 1
		fx.missile(1500000000 + id % 400000000, p - B.x * 8.5, d * (1. if g[11] > .25 else 0.), mv, 1 if int(g[10]) != 2 else 2, dt, frame_no, false, true)
		var to := int(g[12]); if to and (mp.has(to) or at.has(to)): L.append([p + B.x * 7., mp.get(to, at.get(to))])
	mm.visible_instance_count = n
	for id in seen.keys(): if seen[id][1] != frame_no: seen.erase(id)
	return L

static func _turned(d: Vector3, up: Vector3) -> Basis:          ## nose along x
	var s := d.cross(up); if s.length() < .02: s = d.cross(Vector3.FORWARD if absf(d.z) < .9 else Vector3.UP)
	s = s.normalized(); return Basis(d, s.cross(d), s)
