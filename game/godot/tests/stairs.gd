extends Node
## Up and down both stairs of the bridge on foot, walking and running.   -- --stairs
var main: Node3D
func _ready() -> void:
	var g := OS.get_cmdline_user_args(); main.play.call_deferred("127.0.0.1", "시험", true, 4, int(g[g.find("--stairs") + 2]), 1, "strike", [0, 0, 0, 0]); while main.st.is_empty(): await get_tree().process_frame
	var I: Interior = main.inside; var bad := 0; if not I.made: I._build()          # the walk is called before anyone has gone inside
	for z in [-6.35, 6.35, -6.0, 6.7]: for run in [false, true]: for fps in [20., 60.]:
		I.pos = Vector3(8.3, 0, z); I.vel = Vector3.ZERO; I.yaw = 0.; var seen := 0.
		for i in int(3.5 * fps): I.walk(1. / fps, Vector2(0, 1), run); if I.pos.x > 9.1 and I.pos.x < 10.7: seen = maxf(seen, absf(I.pos.y + (I.pos.x - 9.) / 1.75))
		var low := I.pos; I.yaw = PI; I.vel = Vector3.ZERO; I.pos.x = minf(I.pos.x, 11.6)
		for i in int(3.5 * fps): I.walk(1. / fps, Vector2(0, 1), run); if I.pos.x > 9.1 and I.pos.x < 10.7: seen = maxf(seen, absf(I.pos.y + (I.pos.x - 9.) / 1.75))
		var ok: bool = low.y < -.98 and low.x > 10.8 and I.pos.x < 8.9 and absf(I.pos.y) < .02 and seen < .12; bad += int(not ok); print("STAIRS %s z %.2f run %s fps %d: down to %s, back to %s, feet off the steps by at most %.2f m" % ["ok  " if ok else "FAIL", z, run, fps, low, I.pos, seen])
	print("STAIRS DONE ", "PASSED" if bad == 0 else "FAILED %d" % bad); get_tree().quit(bad)
