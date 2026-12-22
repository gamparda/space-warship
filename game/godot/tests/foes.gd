extends Node
## Close look at the strike group ships.  godot --path game/godot -- --foes OUTDIR DIR_WITH_raider.json_lancer.json
var t := 0.; var n := 0; var v: ShipView; var cam := Camera3D.new(); var out := ""; var src := ""; var st := {}
const CAMS := [[2, Vector3(250, 95, 210), Vector3(5, 0, 0)], [2, Vector3(140, 40, 95), Vector3(35, 5, 25)], [3, Vector3(290, 110, 190), Vector3(20, 0, 0)], [3, Vector3(170, 95, 80), Vector3(60, 10, 0)]]
func _ready() -> void: var a := OS.get_cmdline_user_args(); var i := a.find("--foes"); out = a[i + 1]; src = a[i + 2]; cam.fov = 40; cam.far = 1e5; add_child(cam)
func _process(dt: float) -> void:
	t += dt; cam.current = true; get_parent().hud.visible = false
	for x in get_parent().title: if is_instance_valid(x): x.visible = false
	if v == null and n < CAMS.size():
		v = ShipView.new(); add_child(v); v.setup(JSON.parse_string(FileAccess.get_file_as_string(src + "/c%d.json" % CAMS[n][0]))); var mods := []; for d in v.D.mods: mods.append([1., 1])
		st = {thr = .6, spool = .5 if n == 3 else 0., mods = mods, heat = .3}; t = 0; cam.look_at_from_position(CAMS[n][1], CAMS[n][2])
	if v: v.update(dt, st)
	if t > .8 and v: await RenderingServer.frame_post_draw; if v: get_viewport().get_texture().get_image().save_png(out + "/f%d.png" % n); v.queue_free(); v = null; n += 1
	if n >= CAMS.size(): get_tree().quit()
