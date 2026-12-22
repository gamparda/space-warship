extends Node
## Pictures of refitted cruisers without a server.  godot --path game/godot -- --refits OUTDIR DIR code code ...   (DIR/code.json from server --dump-refit code)
var t := 0.; var n := 0; var v: ShipView; var cam := Camera3D.new(); var out := ""; var src := ""; var L: Array = []; var st := {}
const CAMS := [[Vector3(235, 105, 215), Vector3(0, 0, 0)], [Vector3(-190, 75, 130), Vector3(-60, 0, 0)], [Vector3(330, 60, 70), Vector3(120, 0, 0)]]
func _ready() -> void: var a := OS.get_cmdline_user_args(); var i := a.find("--refits"); out = a[i + 1]; src = a[i + 2]; L = Array(a.slice(i + 3)); cam.fov = 42; cam.far = 1e5; add_child(cam)
func _process(dt: float) -> void:
	t += dt; cam.current = true; get_parent().hud.visible = false
	for x in get_parent().title: if is_instance_valid(x): x.visible = false
	if n >= L.size() * CAMS.size(): get_tree().quit(); return
	if v == null:
		var t0 := Time.get_ticks_usec(); v = ShipView.new(); add_child(v); v.setup(JSON.parse_string(FileAccess.get_file_as_string(src + "/%s.json" % L[n / CAMS.size()]))); print("BUILT %s %.0f ms" % [L[n / CAMS.size()], (Time.get_ticks_usec() - t0) * .001])
		var mods := []; for d in v.D.mods: mods.append([1., 1])
		st = {thr = .6, spool = 0., mods = mods, heat = .4, fld = 0.}; t = 0
	var z := 19. if v.big else 1.; cam.near = .5 * z; cam.look_at_from_position(CAMS[n % CAMS.size()][0] * z, CAMS[n % CAMS.size()][1] * z); v.update(dt, st)
	if t > .5: t = 0; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out + "/r_%s_%d.png" % [L[n / CAMS.size()], n % CAMS.size()]); n += 1; if n % CAMS.size() == 0: v.queue_free(); v = null
