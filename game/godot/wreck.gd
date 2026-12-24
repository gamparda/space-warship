extends Node3D
## What battle damage does to the rooms: plates and beams down, cables hanging, fires, smoke, sparks, and holes torn through to space.
## Everything has its own threshold of damage and always happens in the same place, so a ship that is mended comes back piece by piece.
const HOLES := [[Vector3(8.4, 4.8, 3.6), 1.3, .42], [Vector3(3.2, 4.9, -4.6), 1.5, .66], [Vector3(3.4, 3.95, 8.6), 1., .56], [Vector3(6.6, 3.95, -8.6), 1.1, .78], [Vector3(14.2, 4.6, -2.4), 1.5, .88],
	[Vector3(-47., 6.4, 10.6), 2.2, .52], [Vector3(-60., 7.4, -10.8), 2.7, .75]]
const FIRES := [[Vector3(2.2, 0, 7.2), .5], [Vector3(8.3, 0, -6.2), .62], [Vector3(12.2, -1, 6.6), .74], [Vector3(-46.6, 0, 6.6), .6], [Vector3(-59.5, 0, -6.6), .82]]
var inside: Node; var bits: Array = []; var ropes: Array = []; var fires: Array = []; var arc := OmniLight3D.new(); var next := 1.; var arc_k := 0.; var rng := RandomNumberGenerator.new()

static func holes_for(m: ShaderMaterial) -> void:
	var c := PackedVector4Array(); var th := PackedFloat32Array()
	for h in HOLES: c.append(Vector4(h[0].x, h[0].y, h[0].z, h[1])); th.append(h[2])
	m.set_shader_parameter("hole", c); m.set_shader_parameter("hole_at", th); m.set_shader_parameter("holed", true)

func setup(i: Node, mat: ShaderMaterial) -> void:
	inside = i; rng.seed = 7; add_child(arc); arc.omni_range = 7.; arc.light_color = Color(.7, .85, 1); arc.light_energy = 0.; arc.shadow_enabled = false; if i.plan: return          # these places are in the big ship; the passages have their own (decks.gd)
	for h in HOLES:                                                # what was wall now lies under the hole
		if h[0].x < -40: continue
		var hall: bool = h[0].x < -2
		for k in 5 if Gfx.lite else 9:
			var s: float = rng.randf_range(.18, .62) * (.7 if hall else 1.); var p := Vector3(h[0].x + rng.randf_range(-1, 1) * h[1] * 1.3, 0, h[0].z + rng.randf_range(-1, 1) * h[1] * 1.3)
			if hall: p.z = (1 if k % 2 else -1) * rng.randf_range(.75, 1.4)
			else: p.z = clampf(p.z, -7.3, 7.3)
			if p.x > 8.8: p.x = maxf(p.x, 9.6); p.y = -1.
			_bit(_plate(s, s * rng.randf_range(.5, 1.3)), p + Vector3(0, .05 + s * .10, 0), Vector3(rng.randf_range(-.22, .22), rng.randf() * TAU, rng.randf_range(-.22, .22)), h[2] + rng.randf_range(.0, .14), mat)
	for b in [[Vector3(2.9, 2.25, -5.7), Vector3(.12, .5, .92), 5.4, .6], [Vector3(11.4, 1.5, 5.9), Vector3(-.2, -.35, -.98), 5.2, .5], [Vector3(7.4, 4.1, 4.7), Vector3(.1, 1.2, .34), 4.2, .4]]:
		var bm := BoxMesh.new(); bm.size = Vector3(b[2], .16, .2); _bit(_box(bm.size, 5), b[0], b[1], b[3], mat)
	var tops := [Vector3(2.4, 4.8, 2.8), Vector3(4.6, 4.8, -2.7), Vector3(7.6, 4.75, 2.6), Vector3(9.4, 4.75, 4.6), Vector3(3.8, 4.85, -5.6), Vector3(12.4, 4.7, 3.2), Vector3(13.6, 4.7, -3.4), Vector3(15.8, 3.65, 2.), Vector3(-45.6, 11.8, 4.2), Vector3(-51., 11.8, 8.)]
	for k in tops.size():
		for q in 1 if Gfx.lite else 2:
			var p: Vector3 = tops[k] + Vector3(rng.randf_range(-.3, .3), 0, rng.randf_range(-.3, .3)); var l := (rng.randf_range(.45, .95) if p.x < -2 and p.x > -40 else rng.randf_range(1.1, 2.3) if p.x > -40 else rng.randf_range(4., 8.))
			var n := _bit(_rope(l), p, Vector3(0, rng.randf() * TAU, 0), .22 + .6 * fposmod(k * .37 + q * .19, 1.), mat); ropes.append([n, rng.randf() * TAU, l])
	for f in FIRES: var q := fire(f[0], self); fires.append([q[0], q[1], q[2], f[1], f[0]])

func fire(at: Vector3, into: Node3D) -> Array:                       ## flames, smoke, light
	var fl: GPUParticles3D = inside._puff(at + Vector3(0, .12, 0), Color(1, .36, .05, .34) if Gfx.touch else Color(1, .36, .07, .20), 18 if Gfx.lite else 40, .95, Vector3.UP, 1.9, .26, false); var sm: GPUParticles3D = inside._puff(at + Vector3(0, .9, 0), Color(.05, .045, .04, .22), 10 if Gfx.lite else 22, 4.2, Vector3.UP, .95, 1.5, false)
	var d: StandardMaterial3D = fl.draw_pass_1.material; d.blend_mode = BaseMaterial3D.BLEND_MODE_MIX if Gfx.touch else BaseMaterial3D.BLEND_MODE_ADD;          # added up, a tablet's smaller colour range turns fire green
	d.albedo_color = Color(1, 1, 1, 1) if Gfx.touch else Color(1.9, 1.9, 1.9, 1)
	var l := OmniLight3D.new(); l.position = at + Vector3(0, .8, 0); l.omni_range = 6.; l.light_color = Color(1, .5, .16); l.light_energy = 0.; l.shadow_enabled = false; into.add_child(l); if into != self: fl.reparent(into, false); sm.reparent(into, false)
	return [fl, sm, l]

func _bit(m: Mesh, p: Vector3, r: Vector3, th: float, mat: Material) -> MeshInstance3D:
	var n := MeshInstance3D.new(); n.mesh = m; n.material_override = mat; n.position = p; n.rotation = r; n.visible = false; add_child(n); bits.append([n, th]); return n

func _paint(st: SurfaceTool, id: int) -> void: st.set_color(Color(.2, .6, rng.randf(), (id + .5) / 32.))
func _face(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	st.set_normal((c - a).cross(b - a).normalized())
	for v in [a, b, c, a, c, d]: st.add_vertex(v)
func _box(s: Vector3, id: int) -> Mesh:                              ## an I beam, broken off at both ends
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); _paint(st, id); var h := s * .5
	for q in [[Vector3(0, h.y, 0), Vector3(h.x, .018, h.z)], [Vector3(0, -h.y, 0), Vector3(h.x * .94, .018, h.z)], [Vector3.ZERO, Vector3(h.x * .97, h.y, .016)]]:
		var o: Vector3 = q[0]; var e: Vector3 = q[1]
		for ax in 3: for sg in [-1., 1.]:
			var n := Vector3.ZERO; n[ax] = sg; var u := Vector3.ZERO; u[(ax + 1) % 3] = 1; var v := n.cross(u); var c := o + n * e; var U := u * e; var V := v * e; _face(st, c - U - V, c - U + V, c + U + V, c + U - V)
	return st.commit()
func _plate(w: float, d: float) -> Mesh:                             ## a torn, buckled piece of panel
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); _paint(st, rng.randi() % 2); var g := []; var bend := rng.randf_range(.1, .45)
	for x in 5: for z in 5: var e := 1. if x in [0, 4] or z in [0, 4] else 0.; g.append(Vector3((x / 4. - .5) * w + e * rng.randf_range(-.09, .09) * w, (absf(x / 4. - .5) ** 2) * bend * w * 2. + e * rng.randf_range(-.03, .05) * w, (z / 4. - .5) * d + e * rng.randf_range(-.09, .09) * d))
	for x in 4: for z in 4: _face(st, g[x * 5 + z], g[x * 5 + z + 1], g[x * 5 + z + 6], g[x * 5 + z + 5])
	return st.commit()
func _rope(l: float) -> Mesh:                                        ## a cable torn loose, hanging from its upper end
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); _paint(st, 17); var N := 9; var r := rng.randf_range(.012, .026); var sway := rng.randf_range(.05, .22) * minf(l, 2.); var ph := rng.randf() * TAU; var P := []
	for i in N + 1: var f := i / float(N); P.append(Vector3(sin(f * 3.4 + ph) * sway * f, -l * f, cos(f * 2.6 + ph) * sway * f))
	for i in N: for k in 5: var a := k * TAU / 5; var b := (k + 1) * TAU / 5; var A := Vector3(cos(a), 0, sin(a)) * r; var B := Vector3(cos(b), 0, sin(b)) * r; _face(st, P[i] + A, P[i] + B, P[i + 1] + B, P[i + 1] + A)
	return st.commit()

func update(dt: float, h: float, t: float, jolt: float, pos: Vector3, power: bool) -> void:
	for b in bits: b[0].visible = h > b[1] and absf(b[0].position.x - pos.x) < 34
	for r in ropes: if r[0].visible: var w := (.035 + jolt * .16) / maxf(1., r[2] * .5); r[0].rotation.x = sin(t * 2.6 / sqrt(r[2]) + r[1]) * w; r[0].rotation.z = cos(t * 2.1 / sqrt(r[2]) + r[1] * 1.7) * w
	for f in fires:
		var on: bool = h > f[3] and absf(f[4].x - pos.x) < 24; if f[0].emitting != on: f[0].emitting = on; f[1].emitting = on
		f[2].light_energy = lerpf(f[2].light_energy, (1.5 + .5 * sin(t * 13 + f[4].x) + .4 * sin(t * 29.7 + f[4].z)) if on else 0., 1 - exp(-dt * 12)); f[2].visible = f[2].light_energy > .02
	arc_k *= exp(-dt * 11); arc.light_energy = arc_k * (3.5 if sin(t * 90) > -.3 else .6); arc.visible = arc_k > .02
	next -= dt
	if h > .12 and next <= 0. and power:                              # torn wiring keeps shorting, the more of it the more often
		next = randf_range(.5, 2.2) / (.25 + h * 1.4); var L: Array = inside.sparks.filter(func(s): return absf(s.position.x - pos.x) < 16)
		if L.size(): var s: GPUParticles3D = L[randi() % L.size()]; s.restart(); arc.position = s.position - Vector3(0, .3, 0); arc_k = 1.; inside.main.sfx.play("hiss" if randf() < .12 else "step", -16 if randf() < .5 else -20)
		if h > .45 and randf() < .10: inside.main.sfx.play("groan", -12, randf_range(.6, .9))
