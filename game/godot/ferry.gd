class_name Ferry extends Node3D
## The shuttle: off from our own lock, and over to where we are let in. The rooms there are fetched meanwhile, so that nothing stutters at the door. H goes on at once.
const OUT_T := 3.4; const IN_T := 5.2
var main: Node3D; var goal: Callable; var then: Callable; var t := -.12; var craft := MeshInstance3D.new(); var cam_at := Transform3D.IDENTITY; var burn := 0.
func setup(m: Node3D, to: Callable, after: Callable) -> void:          ## to: [place, outward] of the far lock, seen from our ship
	main = m; goal = to; then = after; craft.mesh = ShipView.parts["Kestrel"]; craft.material_override = ShipView.make_mat(5.); add_child(craft); main.sfx.play("clamp", -4, 1.3); main.sfx.play("latch", -4)
	var l := CanvasLayer.new(); var w := Label.new(); w.text = "눌러서 건너뛰기" if Gfx.touch else "H 건너뛰기"; w.add_theme_font_override("font", main.hud.font); w.add_theme_font_size_override("font_size", 16); w.modulate.a = .7; w.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, 28); w.grow_horizontal = Control.GROW_DIRECTION_BEGIN; l.add_child(w); add_child(l)
func done() -> void: if then.is_valid(): var f := then; then = Callable(); f.call()
static func _sight(n: Vector3) -> Basis: return Flock._turned(n, Vector3.UP if absf(n.y) < .9 else Vector3.RIGHT)
func update(dt: float) -> void:
	t += minf(dt, .05); var m: Dictionary = main.st.me; var g: Array = goal.call(); if g.is_empty() or t >= OUT_T + IN_T: done(); return
	var K: Decks = main.inside.decks; if K: for r in K.rooms.values(): if r.state in [1, 3]: r.poll(); if r.state != 1: break
	var lock: Vector3 = Net.g(main.net.design.get("lock", [0, 20, 0])); var out: Vector3 = m.rot * Vector3(0, 0, -1); var p: Vector3; var d: Vector3; var s := maxf(0., t)
	if s < OUT_T:                                      # a push away from the hull, then the engine
		var from: Vector3 = m.rot * lock; p = from + out * (11. + 3. * s + 9. * maxf(0, s - 1.) ** 2.); d = out; burn = clampf(s - 1., 0, 1); var side: Vector3 = m.rot * Vector3.RIGHT; var up: Vector3 = m.rot * Vector3.UP
		var eye: Vector3 = from + out * (34. + 6. * s) + side * 40. + up * 15.; cam_at = Transform3D(Basis.looking_at((p - eye).normalized(), up), eye)
	else:                                              # and gently up to the other lock
		var k := (s - OUT_T) / IN_T; var n: Vector3 = g[1]; var left := 260. * (1. - k) ** 2.2; p = g[0] + n * (13. + left); d = -n; burn = 0.; var B := _sight(-n); var eye: Vector3 = p + n * 44. + B.y * 13. + B.z * 16.
		cam_at = Transform3D(Basis.looking_at((p - n * 60. - eye).normalized(), B.y), eye)
		if k > .55 and fmod(s, .5) < dt: main.fx.jet(p - n * 7., -n, 14., 2., .3, Color(.75, .85, 1., .7)); main.sfx.play("jets", -14.)
	craft.transform = Transform3D(_sight(d), p); if s < OUT_T: main.fx.missile(1999999999, p - craft.transform.basis.x * 8.5, d * burn, m.vel, 1, dt, main.frame_no, false, true)
