extends Node3D
const PART := {reactor = "반응로", capacitor = "축전기", engine = "엔진", rcs = "자세제어", tank = "추진제", radiator = "방열판", magazine = "탄약고", sensor = "센서", core = "지휘실", turret = "포탑", spinal = "주포", conduit = "배선", pd = "요격 레이저", launcher = "미사일 발사관", ring = "워프 고리", coil = "관성 코일", foundry = "나노 공장", decoy = "허상 투사기", oracle = "예측핵", jammer = "전파 방해기"}
const TECH := {field = "공간 왜곡장", inertia = "관성 저장", nano = "나노 재건", oracle = "예측 전술핵", jam = "전파 방해"}
var SUN := Vector3(-.46, .634, .613); var space := Space.new(); var fill := DirectionalLight3D.new(); var sun_e := 1.
var net := Net.new(); var sfx := Sfx.new(); var fx: FX; var hud: Hud; var inside: Interior
var cam := Camera3D.new(); var zoom_cam := Camera3D.new(); var zoom := SubViewport.new()
var ships := {}; var st := {}; var logs: Array = []
var yaw := .5; var pitch := .25; var dist := 520.; var dist_now := 900.; var shake := 0.; var want := 0.; var white := 0.; var was_lvl := 0; var was_spool := 0.; var frame_no := 0.; var started := false
var env: Environment; var sun := DirectionalLight3D.new(); var U := 1.; var my_id := -1; var ph := {}; var ghosts: Array = []; var title := [null, null, null, null]; var fades: Array = []; var tick_t := 0.; var beep_t := 0.; var rush := 0.; var helm := Vector2.ZERO; var thr_t := 0.; var thr_sent := 0.; var was_bow := 0.; var tipped := false; var was_tgt := -1; var killed := -1; var was_warp := 0.; var aimed := {}; var stars := {}

func _ready() -> void:
	if OS.get_cmdline_user_args().size(): get_window().unfocusable = true          # a test run neither takes the keyboard from a game being played nor hears its keys
	Gfx.start(); Opt.start(); Interior.globals(); ShipView.load_parts(); add_child(net); add_child(sfx); fx = FX.new(); add_child(fx)
	get_window().title = "함선 전투"; get_window().min_size = Vector2i(1100, 680); get_window().content_scale_factor = TouchUI.scale_for(get_window()) if Gfx.touch else 1.; if Gfx.touch: get_window().size_changed.connect(func(): Gfx.apply.call_deferred(self); get_window().content_scale_factor = TouchUI.scale_for(get_window())); Input.emulate_touch_from_mouse = not OS.has_feature("mobile")
	sun.look_at_from_position(SUN * 10, Vector3.ZERO); sun.light_energy = 3.4; sun.light_color = Color(1, .95, .87); sun.light_angular_distance = .3; sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sun.directional_shadow_split_1 = .08; sun.directional_shadow_split_2 = .2; sun.directional_shadow_split_3 = .45; add_child(sun)
	add_child(space); space.main = self; fill.look_at_from_position(Vector3(.62, -.52, -.59) * 10, Vector3.ZERO); fill.light_energy = .26; fill.light_color = Color(.52, .69, 1); fill.light_specular = .3; add_child(fill)
	env = Environment.new(); var sky := Sky.new(); sky.sky_material = space.sky; sky.radiance_size = Sky.RADIANCE_SIZE_256; sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL if Gfx.lean else Sky.PROCESS_MODE_QUALITY
	env.background_mode = Environment.BG_SKY; env.sky = sky; env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(.55, .68, .9); env.ambient_light_energy = .2; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = 1.15; env.glow_enabled = true; env.glow_intensity = .55; env.glow_strength = 1.; env.glow_bloom = 0.; env.glow_hdr_threshold = 1.1; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	env.ssao_enabled = not Gfx.lean; env.ssao_radius = 5.; env.ssao_intensity = 2.2; env.ssao_power = 1.4; env.adjustment_enabled = true; env.adjustment_contrast = 1.08; env.adjustment_saturation = 1.06
	var we := WorldEnvironment.new(); we.environment = env; add_child(we)
	for c in [cam, zoom_cam]: c.near = 2.; c.far = 3e5; c.fov = 50
	add_child(cam); cam.current = true; cam.cull_mask = 5          # layer 2: predictions, only on the target screen
	zoom.size = Vector2i(460, 460); zoom.msaa_3d = Viewport.MSAA_4X; zoom.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(zoom); zoom.world_3d = get_viewport().find_world_3d(); zoom.add_child(zoom_cam); zoom_cam.current = true; zoom_cam.cull_mask = 3; zoom_cam.near = 40.
	var layer := CanvasLayer.new(); add_child(layer); hud = Hud.new(); hud.main = self; layer.add_child(hud); inside = Interior.new(); inside.main = self; add_child(inside)
	Gfx.apply(self); net.joined.connect(_joined); net.event.connect(_event); net.report.connect(officer); net.note.connect(func(k, v): hud.nav.note(k, v)); net.refuse.connect(func(k, w): hud.nav.refuse(k, w)); net.ask.connect(func(n, i): hud.nav.ask(n, i)); net.logbook.connect(func(m): hud.nav.log_(m)); net.refitted.connect(_refitted)
	net.lost.connect(func(w): inside.leave(); hud.message(w))
	# title backdrop
	for c in 2: var v := ShipView.new(); add_child(v); v.setup(JSON.parse_string(FileAccess.get_file_as_string("res://title_%s.json" % ["design", "titan"][c]))); title[c] = v
	show_title(1); fx.warm()
	var a := OS.get_cmdline_user_args()
	if a.has("--bench"): var d9: Node = load("res://tests/bench.gd").new(); d9.main = self; add_child(d9)
	if a.has("--trip"): var dT: Node = load("res://tests/trip.gd").new(); dT.main = self; add_child(dT)
	if a.has("--load"): var dL: Node = load("res://tests/load.gd").new(); dL.main = self; add_child(dL)
	if a.has("--stage"): var dG: Node = load("res://tests/stage.gd").new(); dG.main = self; add_child(dG)
	if a.has("--warp"): var dW: Node = load("res://tests/warp.gd").new(); dW.main = self; add_child(dW)
	if a.has("--shots"): var dT: Node = load("res://tests/shots.gd").new(); dT.main = self; add_child(dT)
	if a.has("--stairs"): var dS: Node = load("res://tests/stairs.gd").new(); dS.main = self; add_child(dS)
	if a.has("--view"): var dV: Node = load("res://tests/view.gd").new(); dV.main = self; add_child(dV)
	if a.has("--keys"): var dK: Node = load("res://tests/keys.gd").new(); dK.main = self; add_child(dK)
	if a.has("--crisp"): var dK2: Node = load("res://tests/crisp.gd").new(); dK2.main = self; add_child(dK2)
	if a.has("--quit"): var dQ: Node = load("res://tests/quit.gd").new(); dQ.main = self; add_child(dQ)
	if a.has("--sky"): var dS: Node = load("res://tests/sky.gd").new(); dS.main = self; add_child(dS)
	if a.has("--damage"): add_child(load("res://tests/damage.gd").new())
	if a.has("--demo"): var d: Node = load("res://tests/demo.gd").new(); d.main = self; add_child(d)
	if a.has("--closeup"): add_child(load("res://tests/closeup.gd").new())
	if a.has("--titan"): var d2: Node = load("res://tests/titan.gd").new(); d2.main = self; add_child(d2)
	if a.has("--foes"): add_child(load("res://tests/foes.gd").new())
	if a.has("--strike"): var d4: Node = load("res://tests/strike.gd").new(); d4.main = self; add_child(d4)
	if a.has("--dock"): var d7: Node = load("res://tests/dock.gd").new(); d7.main = self; add_child(d7)
	if a.has("--inside"): var d8: Node = load("res://tests/inside.gd").new(); d8.main = self; add_child(d8)
	if a.has("--wc"): var dW: Node = load("res://tests/wc.gd").new(); dW.main = self; add_child(dW)
	if a.has("--decks"): var d12: Node = load("res://tests/decks.gd").new(); d12.main = self; add_child(d12)
	if a.has("--doors"): var dD: Node = load("res://tests/doors.gd").new(); dD.main = self; add_child(dD)
	if a.has("--hands"): var dH: Node = load("res://tests/touch.gd").new(); dH.main = self; add_child(dH)
	if a.has("--screens"): var dC: Node = load("res://tests/screens.gd").new(); dC.main = self; add_child(dC)
	if a.has("--refits"): add_child(load("res://tests/refits.gd").new())
	if a.has("--pick"): var d6: Node = load("res://tests/pick.gd").new(); d6.main = self; add_child(d6)
	if a.has("--hulls"): var dH: Node = load("res://tests/hulls.gd").new(); dH.main = self; add_child(dH)
	if a.has("--helm"): var d5: Node = load("res://tests/helm.gd").new(); d5.main = self; add_child(d5)
	if a.has("--aim"): var d3: Node = load("res://tests/aim.gd").new(); d3.main = self; add_child(d3)

func show_title(c: int) -> void:
	if not title[c]: var v := ShipView.new(); add_child(v); v.setup(JSON.parse_string(FileAccess.get_file_as_string("res://title_%s.json" % Net.TITLE[c]))); title[c] = v
	for i in title.size(): if title[i]: title[i].visible = i == c
	set_size(c)

func show_refit(d: Dictionary) -> void:     ## the title ship, rebuilt with the parts just chosen
	var i := ShipView.kind_of(d); if title[i]: title[i].queue_free()
	var v := ShipView.new(); add_child(v); v.setup(d); title[i] = v; show_title(i)

# ---- the camera: following a shot, looking at a kill, photographs
var title_k := 0.; var title_c := 0.; var photo := false; var chase := -1; var chase_t := 0.; var chase_at := [Vector3.ZERO, Vector3.RIGHT]; var kill := [-1, -9.]; var held := {}         # held: when each ship was last our target, for the news of a kill comes after the lock is gone
func shown() -> Dictionary:                 ## what the target view looks at: for a moment the ship we have just destroyed
	if Net.now() - kill[1] < 5.: for t in st.trk: if int(t.i) == kill[0] and t.has("rot"): return t
	return target()
func follow_shot() -> void:
	if chase >= 0: chase = -1; return
	var best := -1; for g in st.pr: if g[7] == 1 and g[8] > 0: best = int(g[0])
	if best < 0:
		for g in st.ms: if g[11] < 1: best = maxi(best, int(g[0]) + 1000000)
	if best < 0: say("따라갈 탄이 없습니다. 주포, 어뢰, 미사일을 쏜 뒤에 누르세요"); return
	chase = best; chase_t = Net.now()
func _chase(q: Vector3, v: Vector3) -> void: chase_at = [q, v.normalized() if v.length() > 1. else chase_at[1]]; chase_t = Net.now()
func set_photo(v: bool) -> void:
	photo = v; hud.visible = not v
	if v: hud.toast("사진 모드    끌기와 휠로 구도를 잡고 Enter로 저장, O로 나가기")
var pics := ""                              ## where photographs go; empty: the Pictures folder
func snap() -> void:
	hud.untoast(); await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; var d := pics if pics else OS.get_system_dir(OS.SYSTEM_DIR_PICTURES) + "/SpaceWarship"; DirAccess.make_dir_recursive_absolute(d); var p := d + "/" + Time.get_datetime_string_from_system().replace(":", "-") + ".png"; var e := get_viewport().get_texture().get_image().save_png(p); hud.toast("저장했습니다    " + p if e == OK else "저장하지 못했습니다"); sfx.play("click")

func _around(dt: float) -> void:            ## where in the universe we are, and what light falls on us there
	space.moved = (st.me.vel + hud.nav.flow) * dt if st.has("me") else Vector3.ZERO; space.rocks.U = U
	if st.has("nav"): var v: Dictionary = st.nav; space.ahead = int(v.di) if v.d == "p" else -1; space.update(dt, int(v.sy), v.at, v.mt / maxf(1, v.mf) if v.md == 4 else 0., int(v.gl) if v.md == 4 else -1, v.mt / maxf(1, v.mf) if v.md == 3 else 0., int(v.get("fo", 2)), int(v.gl) if v.md == 3 else -1)
	else: space.update(dt, 0, Space.arena())
	var neb: Color = Space.systems[space.sys].get("tint", Color.WHITE) if space.pk_ > .01 else Color.WHITE; env.ambient_light_color = Color(.55, .68, .9).lerp(neb, .7 * space.pk_); env.ambient_light_energy = .2 + .34 * space.pk_ + .16 * (1. - clampf(sun_e, 0., 1.))
	SUN = space.sun_dir; sun.look_at_from_position(SUN * 10, Vector3.ZERO, Vector3.UP if absf(SUN.y) < .95 else Vector3.RIGHT); sun_e = lerpf(sun_e, space.sun_k, 1 - exp(-dt * 3)); sun.light_energy = 3.4 * sun_e; sun.light_color = space.sun_col * Color(1, .97, .92)
	var d: Vector3 = space.shine_dir; fill.look_at_from_position(d * 10, Vector3.ZERO, Vector3.UP if absf(d.y) < .95 else Vector3.RIGHT); var c: Color = space.shine; var e := maxf(c.r, maxf(c.g, c.b)); fill.light_energy = .17 + e; fill.light_color = Color(.52, .69, 1).lerp(c / maxf(e, 1e-3), clampf(e * 6, 0, 1))

func set_size(c: int) -> void:              ## everything that depends on how big our ship is
	U = [1., 15., .62, 2.2][c]; fx.U = U; dist = 520. * U * (1.25 if c == 1 else 1.); sun.directional_shadow_max_distance = 2600 * U * Gfx.reach(); sun.shadow_bias = .05 if c != 1 else .12; sun.shadow_normal_bias = 1.5 if c != 1 else 2.5
	env.ssao_radius = [5., 60., 3.5, 11.][c]; cam.near = [2., 12., 1.5, 3.][c]

func play(host: String, who: String, spawn: bool, bots := 1, port := 8080, c := 0, foe := "spine", opt := [0, 0, 0, 0], trip := "") -> void: net.start(host, who, spawn, bots, port, c, foe, opt if c < 2 and opt.size() == (8 if c == 1 else 4) else [], trip)

func _joined() -> void:
	started = true; hud.enter()
	for v in title: if is_instance_valid(v): v.queue_free()
	set_size(net.kind(net.cls.get(net.me, 0)))
	var f := Net.gq(net.last().me.q) * Vector3.RIGHT; look(f); dist_now = dist * 2.6; st = net.state()
	if st.has("nav") and st.nav.hb >= 0: look(Space.off(Space.systems[int(st.nav.sy)].sites[int(st.nav.hb)].p, st.nav.at) + Vector3(0, -2500, 0))          # the harbour, with its world behind it

func _refitted(_c: int) -> void:            ## a new ship at the berth
	st = net.state(); if ships.has(my_id): ships[my_id].queue_free(); ships.erase(my_id)
	set_size(ShipView.kind_of(net.design)); hud.enter(); hud.berth(true); say("개조를 마쳤습니다", Color(.5, 1, .6))

func look(d: Vector3) -> void: d = d.normalized(); yaw = atan2(-d.z, d.x); pitch = asin(clampf(d.y, -1, 1))
func fwd() -> Vector3: return Vector3(cos(pitch) * cos(yaw), sin(pitch), -cos(pitch) * sin(yaw))
func say(t: String, c := Color(.8, .88, .92)) -> void:
	for l in logs: if l[3] == t: l[4] += 1; l[0] = "%s  ×%d" % [t, l[4]]; l[2] = Net.now(); return
	logs.append([t, c, Net.now(), t, 1])
	if logs.size() > 9: logs.pop_front()

func _process(dt: float) -> void:
	Gfx.watch(self, dt); mouse(); frame_no += 1; shake *= exp(-dt * 3.5); white *= exp(-dt * 5); dist_now = lerpf(dist_now, dist, 1 - exp(-dt * 3))
	st = net.state() if started else {}; _around(dt)
	if st.is_empty():
		title_k = lerpf(title_k, 1. if hud.page and hud.menu.visible else 0., 1 - exp(-dt * 3.)); title_c = lerpf(title_c, 1. if hud.page == "함선" and hud.menu.visible else 0., 1 - exp(-dt * 2.)); yaw = -.95 + sin(Net.now() * .05) * .25 - .28 * title_c; var f0 := Vector3(cos(yaw), -.22, sin(yaw)); var s0 := Vector3(f0.z, 0, -f0.x).normalized() * (lerpf(110., 235., title_k) - 60. * title_c) * U * 1.25; cam.look_at_from_position(-f0 * lerpf(400., 330., title_c) * U * 1.25 + s0, s0); if hud.dock.visible: f0 = Vector3(cos(Net.now() * .22), -.3, sin(Net.now() * .22)).normalized(); cam.look_at_from_position(-f0 * 430 * (27. if U > 4 else U), Vector3(0, -22, 0) * U); for v in title: if v and v.visible: v.update(dt, {thr = .0, heat = .55, spool = 1.5, inertia = 0, debt = 0.})
		zoom.render_target_update_mode = SubViewport.UPDATE_DISABLED; return
	var m: Dictionary = st.me; var live := {}; if st.has("nav") and (st.nav.md == 2 or st.nav.md == 4): m.thr = float(st.nav.get("ge", 1.)) if st.nav.md == 2 else 1.
	if int(m.i) != my_id:
		if ships.has(my_id): var o = ships.get(int(m.i)); if o: o.queue_free()
		if ships.has(my_id): ships[int(m.i)] = ships[my_id]; ships.erase(my_id)
		my_id = int(m.i)
	_ship(m.i, Vector3.ZERO, m.rot, m, dt, live)
	for t in st.trk: if t.l >= 3 and t.has("rot"): _ship(t.i, t.pos, t.rot, t, dt, live)
	for id in ships.keys(): if not live.has(id): ships[id].queue_free(); ships.erase(id)
	if int(m.tgt) >= 0: held[int(m.tgt)] = Net.now()
	if int(m.tgt) != was_tgt:                 # the fire control moved on by itself
		if killed == was_tgt and was_tgt >= 0 and m.tgt >= 0: say("다음 표적: %s" % net.names.get(int(m.tgt), "접촉 %d" % int(m.tgt)), Color(1, .75, .4))
		was_tgt = int(m.tgt)
	for k in st.trk: if int(k.i) == was_tgt and k.get("alive", 1) == 0: killed = was_tgt
	_helm(dt, m); _retro(dt, m)
	# camera
	var f := fwd(); var up := (Vector3.UP - f * f.y).normalized(); var j := Vector3(randf() - .5, randf() - .5, randf() - .5) * shake * 9 * U
	var p := -f * dist_now + up * dist_now * .17; cam.look_at_from_position(p + j, p + j + f, up)
	if chase >= 0:
		if Net.now() - chase_t > 1.8: chase = -1; dist_now = dist * 1.6
		else: var cd: Vector3 = chase_at[1]; var cu := (Vector3.UP - cd * cd.y).normalized(); var ce: Vector3 = chase_at[0] - cd * 130. * maxf(1., U * .3) + cu * 24. * maxf(1., U * .3); cam.look_at_from_position(ce, ce + cd * 1000. - cu * 60., cu)
	fx.cam_pos = cam.position
	rush = maxf(0, rush - dt * 1.1); var wc: float = 1. - m.wt / maxf(.1, m.wf) if m.get("wt", 0) > 0 else 0.; cam.fov = 50. - 9. * wc * wc + 75. * rush * rush - 9. * space.fold * space.fold * (1. - space.travel) + 14. * space.travel
	if m.get("wt", 0) > 0 and was_warp <= 0: sfx.play("warpup", 0, 4. / maxf(1, m.wf))
	if m.get("wt", 0) > 0: shake = maxf(shake, .22 * wc)
	was_warp = m.get("wt", 0)
	if inside.on: inside.update(dt, m)
	if bool(m.get("xo", 0)) != xo and Net.now() - xo_t > .6: _xo()        # lost on the way
	# projectiles
	for g in st.pr:
		var v := Net.g([g[4], g[5], g[6]]); var rel: Vector3 = v - m.vel; var q: Vector3 = Net.g([g[1] - st.o[0], g[2] - st.o[1], g[3] - st.o[2]]) + rel * st.dt
		if chase == int(g[0]): _chase(q, rel)
		fx.shoot(int(g[0]), q, v, rel, g[8] > 0, g[7] == 1, frame_no)
	# missiles and the lasers after them
	var mp := {}
	for g in st.ms:
		var v := Net.g([g[4], g[5], g[6]]); var q: Vector3 = Net.g([g[1], g[2], g[3]]) + (v - m.vel) * st.dt; mp[int(g[0])] = q; if chase == int(g[0]) + 1000000: _chase(q, Net.g([g[7], g[8], g[9]]))
		fx.missile(int(g[0]), q, Net.g([g[7], g[8], g[9]]), m.vel, int(g[10]), dt, frame_no, g[11] > 0)
	var L := []
	for l in st.la: if mp.has(int(l[2])) and ships.has(int(l[0])): L.append([ships[int(l[0])].laser(int(l[1]), mp[int(l[2])]), mp[int(l[2])]])
	fx.set_lasers(L); tick_t -= dt
	if L.size() and tick_t <= 0: tick_t = .11; sfx.play("pd", -10, randf_range(.9, 1.15))
	_phantoms(dt); _dangers(dt, m)
	fx.tick(dt, m.vel, frame_no)
	# target view
	var tg := shown(); var see: bool = tg.has("rot"); zoom.render_target_update_mode = (Gfx.zoom_mode(Engine.get_process_frames()) if see else SubViewport.UPDATE_DISABLED) as SubViewport.UpdateMode
	if see:
		var d: Vector3 = tg.pos; var R: float = net.designs[int(tg.c)].radius; var off := minf(R * 5.77, d.length() * .9); zoom_cam.fov = rad_to_deg(2 * atan(R * .66 / off)); zoom_cam.near = off * .03; zoom_cam.far = 3e5; var e: Vector3 = d - d.normalized() * off; zoom_cam.look_at_from_position(e, d, Vector3.UP if absf(d.normalized().y) < .95 else Vector3.RIGHT)
	_ghosts(m, tg, see and tg.get("alive", 1) != 0); tg = target()
	var lvl: int = tg.get("l", 0)
	if lvl > was_lvl: sfx.play("lock", 0, .8 + lvl * .16)
	elif lvl < was_lvl: sfx.play("unlock")
	was_lvl = lvl
	if m.spool > 0 and was_spool <= 0: sfx.play("charge", -3)
	was_spool = m.spool

# ------------------------------------------------------------------ the first officer
const XOC := Color(.62, .95, .78); const XON := ["왜곡장", "관성 저장", "나노 재건", "예측핵", "전파 방해"]
var xo := false; var xo_out := false; var xo_t := 0.                  # xo_out: what the captain chose outside; going in always hands over
func renew() -> void:                                                ## another kind of ship has another inside
	var old := inside; inside = Interior.new(); inside.main = self; add_child(inside); old.queue_free(); inside.enter()
func xo_inside(v: bool) -> void:
	if v == xo and v: say("부함장이 계속 지휘합니다", XOC); return
	xo = v or xo_out; _xo(); say("부함장이 지휘를 맡습니다" if xo else "직접 지휘로 돌아왔습니다", XOC)
func _xo() -> void: xo_t = Net.now(); net.send("xo %d" % int(xo))
func officer(k: int, v: int) -> void:
	var s := ""
	match k:
		0, 1, 2, 3, 4: s = "%s %s" % [XON[k], "켬" if v else "끔"]
		5: s = "레이더 켬"
		6: s = "포탑 사격 시작" if v else "포탑 사격 중지: 과열 직전"
		7: s = "표적 지정: %s" % net.names.get(v, "접촉 %d" % v)
		8: s = "기수를 표적으로"
		9: s = "주포탄 회피: 추력 변경"
		10: s = "허상 전개"
		11: s = "미사일 %d발 발사" % v
		12: s = "어뢰 %d발 발사" % v
		13: s = "주포탄 회피: 돌진"
	if s: say("부함장: " + s, XOC)

var pad := Vector2.ZERO                               # the stick on a touch screen
var loose := false                                    # the window lost the keyboard: the pointer stays free until the picture is clicked again
func menu_open() -> bool: return hud.sheet.visible or hud.helpp.visible or hud.opts.visible
func mouse() -> void:                                 ## the one place that decides whether the pointer is held: only while walking or sitting inside with nothing open
	var v: bool = inside.on and Opt.v.hold and not Gfx.touch and not loose and not menu_open() and not hud.dock.visible and hud.nav.mode == "" and not inside.map.on and not Input.is_physical_key_pressed(KEY_ALT)
	var w := Input.MOUSE_MODE_CAPTURED if v else Input.MOUSE_MODE_VISIBLE; if Input.mouse_mode != w: Input.mouse_mode = w
func near_dist() -> float: return 150 * U * (.35 if U > 4 else 1.)
func turn_view(d: Vector2) -> void: d *= .004 * Opt.v.look_out; yaw -= d.x; pitch = clampf(pitch - d.y * (-1. if Opt.v.invert else 1.), -1.5, 1.5)
func quit_battle() -> void: net.quit_server(); get_tree().reload_current_scene()
func key(k: int) -> bool: return not menu_open() and Input.is_physical_key_pressed(k)
var helm_t := 0.; var helm_eye := Vector3.ZERO; var helm_head := Vector3.UP
func _helm(dt: float, m: Dictionary) -> void:
	## held keys: WASD turn the ship, Shift and Ctrl move the throttle, which stays where it is left
	var h := Vector2(float(key(KEY_D)) - float(key(KEY_A)), float(key(KEY_W)) - float(key(KEY_S))) + pad if m.alive and (not inside.on or inside.seated) and not hud.nav.typing() else Vector2.ZERO
	var eye := fwd(); var head := Vector3.UP; if inside.on: eye = m.rot * Vector3.RIGHT; head = m.rot * Vector3.UP          # from the bridge: as the window shows it
	helm_t -= dt
	if h != helm or h != Vector2.ZERO and helm_t <= 0 and (eye.angle_to(helm_eye) > .01 or head.angle_to(helm_head) > .01):          # the keys turn the bow across the screen, so the ship must know how we look at it
		var first := h != helm; helm = h; helm_t = .05; helm_eye = eye; helm_head = head; var e := Net.s(eye); var u := Net.s(head)
		net.send("turn %.1f %.1f %.4f %.4f %.4f %.4f %.4f %.4f" % [clampf(h.y, -1, 1), clampf(h.x, -1, 1), e.x, e.y, e.z, u.x, u.y, u.z]); if not first: h = Vector2.ZERO
		if h != Vector2.ZERO and not tipped and net.design.get("tech", 0) and not m.inertia: tipped = true; say("이 함선은 무거워 천천히 돕니다. 2 관성 저장을 켜면 훨씬 빨라집니다")
	var b: Vector3 = m.rot * Vector3.RIGHT; var by := atan2(-b.z, b.x)
	var roam: bool = st.has("nav") and int(st.nav.md) == 2
	if roam and was_roam: look(Quaternion(was_b, b) * fwd())          # over a planet the bow follows the horizon, and the view stays as it was chosen
	if roam != was_roam: want = float(st.nav.get("ge", 1.)) if roam else 0.; thr_sent = want
	if roam and not was_roam and st.nav.d == "-": look(b); _overlook(b)
	was_roam = roam; was_b = b
	if m.get("man", 0) and not roam: yaw += wrapf(by - was_bow, -PI, PI) * minf(1, sqrt(maxf(0, 1 - b.y * b.y)) / maxf(.05, cos(pitch)))      # the view comes round with the ship, and no faster than the ship turns when the bow stands steep
	was_bow = by; thr_t -= dt
	var d := float(key(KEY_SHIFT)) - float(key(KEY_CTRL)) if not inside.on or inside.seated else 0.
	if d and m.alive:
		if m.match and thr_t <= 0 and want == thr_sent: want = m.thr
		if d < 0 and want <= 0 and not slow: slow = true; net.send("brake 1")          # already at nothing: the forward nozzles, for as long as the key is held
		want = clampf(want + d * dt * .5, 0, 1)
	if slow and d >= 0: slow = false; net.send("brake 0")
	if want != thr_sent and thr_t <= 0 and m.alive: thr_t = .1; thr_sent = want; net.send("thr %.3f" % want)

func part_name(d: Dictionary) -> String:
	var w: PackedStringArray = d.name.split("_"); var t: String = "어뢰통" if w[0] == "TORP" else "보조 원자로" if w[0] == "AUX" else "왜곡장 고리" if w[0] == "RING" and not net.has("inertia") else "충전통" if d.name in ["CAP_L", "CAP_R"] else PART.get(d.type, d.type)
	return t + (" " + w[1] if w.size() > 1 and not (d.name in ["CAP_L", "CAP_R", "RING_A"]) else "")

func _dangers(dt: float, m: Dictionary) -> void:
	## someone is about to hurt us: klaxon, beeps that speed up, and the light of the charging gun far away
	var now_ := {}; var soon := 99.; var inflight := false
	for d in m.dgr:
		soon = minf(soon, d.t); inflight = inflight or d.k == 1
		if d.k != 0: continue
		var id := int(d.i); now_[id] = d.t
		if not aimed.has(id): sfx.play("klaxon", 1); say("%s 주포가 우리를 조준합니다" % net.names.get(id, "적"), Color(1, .42, .34))
		if not stars.has(id): var g := FX.glow(Color(.55, .75, 1, 0)); g.layers = 4; add_child(g); stars[id] = g
		var at := Net.g(d.b) * 9e4; for t in st.trk: if t.i == id and t.has("pos"): at = t.pos
		var k := clampf(1. - (d.t - 3.) / 10., .05, 1.); stars[id].position = at; stars[id].scale = Vector3.ONE * maxf(120, at.distance_to(cam.position) * (.012 + .045 * k)); stars[id].set_instance_shader_parameter("tint", Color(.55, .75, 1, (.8 + 4. * k) * randf_range(.8, 1.1)))
	for id in aimed: if not now_.has(id) and aimed[id] > 4.5 and m.alive and m.dark <= 0: say("%s 주포 조준이 풀렸습니다" % net.names.get(id, "적"), Color(.5, 1, .6))
	for id in stars.keys(): if not now_.has(id): stars[id].queue_free(); stars.erase(id)
	aimed = now_; beep_t -= dt
	if soon < 14 and beep_t <= 0 and m.alive: beep_t = clampf(soon * .09, .1, 1.); sfx.play("beep", -4, 1.35 if inflight else 1.)

func _phantoms(dt: float) -> void:
	## our own decoys, drawn as what they are; other captains see solid ships
	var on := {}
	for p in st.ph:
		var i := int(p.i); on[i] = true
		if not ph.has(i): var h := ShipView.holo(net.kind(int(st.me.c)), Color(.3, .65, 1, .9)); add_child(h); ph[i] = h
		var at := Net.g(p.p); ph[i].transform = Transform3D(Basis(Net.gq(p.q)), ph[i].position.lerp(at, 1 - exp(-dt * 12)) if ph[i].position != Vector3.ZERO else at)
	for i in ph.keys(): if not on.has(i): ph[i].queue_free(); ph.erase(i)
	for f in fades.duplicate():
		f[1] -= dt
		if f[1] <= 0: f[0].queue_free(); fades.erase(f)
		else: f[0].position += (f[2] - st.me.vel) * dt; f[0].set_instance_shader_parameter("tint", Color(1, .5, .3, f[1] * 1.6))

func _ghosts(m: Dictionary, tg: Dictionary, see: bool) -> void:
	## the predictive core shows where the target will be 1, 2 and 3 seconds from now
	var F: Array = m.get("fut", []); var on := see and F.size() >= 3
	if on and (ghosts.is_empty() or ghosts[0].get_meta("c") != int(tg.c)):
		for g in ghosts: g.queue_free()
		ghosts.clear(); for k in 3: var g := ShipView.holo(net.kind(int(tg.c)), Color(.25, 1, .75, .55 - .14 * k)); g.layers = 2; g.set_meta("c", int(tg.c)); add_child(g); ghosts.append(g)
	for k in ghosts.size():
		ghosts[k].visible = on
		if on: var T := k + 1.; ghosts[k].transform = Transform3D(Basis(Net.gq(F[k][1])), Net.g(F[k][0]) - (tg.vel - m.vel) * T)

func target() -> Dictionary:
	if st.is_empty(): return {}
	for t in st.trk: if t.i == st.me.tgt: return t
	return {}

func _ship(id: int, p: Vector3, r: Quaternion, s: Dictionary, dt: float, live: Dictionary) -> void:
	id = int(id); live[id] = true
	if not ships.has(id):
		if id != int(st.me.i) and (spawned == frame_no or not ShipView.prepared(net.designs[net.cls[id]])): return                # one new ship a frame, and only when its tables are there
		spawned = frame_no; var t0 := Time.get_ticks_usec(); var n := ShipView.new(); add_child(n); n.setup(net.designs[net.cls[id]]); ships[id] = n; if id != int(st.me.i) and not s.has("fr"): n.hostile()
		if OS.get_cmdline_user_args().size(): print("SPAWN class %d %.0f ms" % [net.cls[id], (Time.get_ticks_usec() - t0) * .001])
	var v: ShipView = ships[id]; v.transform = Transform3D(Basis(r), p); v.set_meta("vel", s.vel)
	if net.masks.has(id): _shatter(v, v.sync(net.masks[id]), s.vel)
	v.update(dt, s, (p - cam.position).length() * cam.fov / 50. if id != int(st.me.i) and id != int(st.me.tgt) else 0.)

func _shatter(v: ShipView, died: Array, vel: Vector3) -> void:
	if died.is_empty(): return
	var c := Vector3.ZERO
	for i in died: c += v.cell_pos(i)
	c /= died.size(); var big := died.size() > 60; var step := maxi(1, died.size() / 110)
	for k in range(0, died.size(), step):
		var q := v.cell_pos(died[k]); var out := (q - c).normalized() + Vector3(0, q.y, q.z).normalized() * .8 + Vector3(randf() - .5, randf() - .5, randf() - .5)
		for n in 3 if died.size() < 12 else 1: fx.debris(v.transform * (q + Vector3(randf() - .5, randf() - .5, randf() - .5) * .6 * v.C), vel + v.transform.basis * (out * randf_range(3, 34 if big else 20) * (4. if v.big else 1.)), randf_range(.35, 1.25) * (11. if v.big else v.K))

func _event(e: Dictionary) -> void:
	if st.is_empty(): return
	var mine: bool = e.o == net.me; var from_me: bool = e.f == net.me; var who: String = "아군" if mine else net.names.get(e.o, "표적"); var bad := Color(1, .42, .34); var good := Color(1, .68, .36); var c := bad if mine else good
	var v: ShipView = ships.get(e.o); var mod := ""
	if e.m >= 0: var d: Dictionary = net.design_of(e.f if e.y in ["fire", "launch", "intercept"] else e.o).mods[e.m]; mod = part_name(d)
	match e.y:
		"fire":
			var s: ShipView = ships.get(e.f)
			if s:
				var r := s.fire(e.m)
				var z := 11. if s.big else [1., 1., .6, 1.5][s.kind] as float
				if r.size(): fx.shot(r[0], r[1], s.get_meta("vel"), z)
				if from_me: inside.muzzle = minf(6, inside.muzzle + 2.5); sfx.play("gun", -5 if not s.big else 0, randf_range(.92, 1.08) * (.55 if s.big else 1.)); shake += .05
		"launch":
			var s: ShipView = ships.get(e.f)
			if s: var d: Dictionary = s.D.mods[e.m]; var n := Net.g(d.n); fx.flash(s.transform * (Net.g(d.c) + n * s.C), s.get_meta("vel"), 30. * (5. if s.big else 1.), .35, Color(1, .8, .55, 4), 4)
			if from_me: sfx.play("missile", -9, randf_range(.8, 1.2))
			elif tick_t <= 0: sfx.play("alarm", -4); tick_t = 1.
		"intercept":
			var at: Vector3 = Net.g([e.a[0] - st.o[0], e.a[1] - st.o[1], e.a[2] - st.o[2]]); fx.blast(at, Net.g(e.b) * .2 + st.me.vel * .8, 80, .9, Color(1, .68, .38, 1.5), null, 0., false)
			if e.sp == 4: fx.blast(at, st.me.vel, 420, 1.6, Color(1, .6, .3, 1.5), null, 14); if from_me: say("어뢰 요격", good)
			if from_me: sfx.play("hit", -16, 1.7)
		"shock":                                              # a siege torpedo takes the whole neighbourhood with it
			var at: Vector3 = Net.g([e.a[0] - st.o[0], e.a[1] - st.o[1], e.a[2] - st.o[2]]); fx.shock(at, st.me.vel, e.n)
			sfx.play("boom", 2 - at.length() / 2e4); shake = minf(1.2, shake + .5 * exp(-at.length() / 2e4)); if from_me: say("공성 어뢰 폭발", good)
		"hot":
			say("%s 과열: 무기와 특수 장비가 꺼집니다" % who, c); if mine: sfx.play("alarm", 2)
		"fielddown":
			say("%s 왜곡장 붕괴" % who, c); if v: v.fld = 0; var fz := 1. if v.big else .1; fx.card(1, v.position, v.get_meta("vel"), 4200 * fz, 11000 * fz, 1.1, Color(.5, .5, 1, 1.6)); fx.flash(v.position, v.get_meta("vel"), 9000 * fz, .7, Color(.5, .5, 1, 1.4))
			if mine: sfx.play("down", 2); shake = 1.
		"tear":
			say("%s 선체가 찢어집니다" % who, c); if mine: sfx.play("groan", 2); shake = minf(1.2, shake + .6)
		"warp":
			if from_me:
				fx.clear_trails(); white = .95; rush = 1.; shake = 1.5; sfx.play("warp", 3); say("워프 완료: 표적 곁에 도착, 속도를 맞췄습니다" if e.n else "워프 완료: %d km 이동" % (Net.g(e.a).distance_to(Net.g(e.b)) / 1000), good)
				for r in [[5200., .8, Color(.55, .6, 1, 3)], [2400., .5, Color(.9, .95, 1, 4)]]: fx.flash(Vector3.ZERO, st.me.vel, r[0], r[1], r[2])
			else:
				for q in [e.a, e.b]: fx.flash(Net.g([q[0] - st.o[0], q[1] - st.o[1], q[2] - st.o[2]]), st.me.vel, 9000, 1.2, Color(.55, .6, 1, 4))
				say("%s 워프" % net.names.get(e.f, "미상 적"), bad); sfx.play("alarm")
		"warpfail": say("워프 중단: 고리 손상, 과열 또는 정전", bad); sfx.play("down")
		"withdraw": say("%s 전장 이탈, 증원이 옵니다" % who, good)
		"phantom":
			if from_me: say("허상 함대 전개: 추적하던 적의 락온이 풀렸습니다" if e.n > 1 else "허상 전개: 적의 사격 해법이 절반으로 떨어졌습니다", good); sfx.play("field", 0, .7); white = .1
			elif e.n == 1: say("적이 허상을 띄웠습니다. 조준이 흐려져 다시 잡는 중입니다", bad); sfx.play("unlock", 0, .8)
			else: say("같은 함선이 여럿으로 보입니다. 락온을 다시 잡으세요", bad); sfx.play("unlock", 2, .7)
		"unmask":
			say("허상 확인: 가짜 표적을 지웠습니다", good); var g: ShipView = ships.get(int(e.n))
			if g: var h := ShipView.holo(g.kind, Color(1, .5, .3, 1)); add_child(h); h.transform = g.transform; fades.append([h, 1.2, g.get_meta("vel")])
		"spinal":
			var s: ShipView = ships.get(e.f)
			if s: var z := 13. if s.big else 5. if s.cls == 3 else 1.; var b0: float = 3700. if s.big else 354. if s.kind == 3 else 155.; fx.spinal(s, b0, Net.g(e.b), s.get_meta("vel"), z)
			if from_me: say("주포 발사", good); sfx.play("spinal", 2); shake = 1.; white = .14
			else: say("%s 주포 발사" % net.names.get(e.f, "적"), bad); sfx.play("alarm")
		"hit":
			if v:
				var a := Net.g(e.a); var b := Net.g(e.b); var n := (a - b).normalized() if a.distance_to(b) > .1 else a.normalized(); var k: float = [1., 3.2, 1.5, 5., 9.][int(e.sp)] * (4. if e.sp == 1 and (net.is_big(net.cls.get(e.f, 0)) or net.cls.get(e.f, 0) == 3) else 1.); if v.big: v.kick = minf(1, v.kick + .12)
				fx.impact(v, a, b, n, k, e.n > 0, a.distance_to(b) > 12, e.sp in [1, 3, 4])
			if mine: sfx.play("hit", 0 if e.sp == 0 else 5, randf_range(.85, 1.1)); shake = minf(1.2, shake + (1.1 if e.sp in [1, 4] else .22))
			if mine or from_me: say("%s: %s" % [("어뢰 피격" if e.sp == 4 else "주포 피격" if e.sp == 1 else "피격") if mine else who + " 명중", "%d칸 파괴" % e.n if e.n > 0 else "장갑이 막음"], c)
		"boom":
			if v: var p := Net.g(v.D.mods[e.m].c); fx.secondary(v, p, v.K)
			say("%s %s 유폭" % [who, part_name(net.design_of(e.o).mods[e.m])], c); sfx.play("boom", 4 if mine else -8)
			if mine: shake = 1.6
		"disabled":
			say("%s %s 파괴" % [who, mod], c)
			if v and not v.big and v.D.mods[e.m].type == "radiator": var p := Net.g(v.D.mods[e.m].c); fx.sparks(v, p, p.normalized(), 220, 70, 2.6, 1.5, Color(1, .22, .05), 120)          # glowing shards
		"power": say("%s %s 전력 끊김" % [who, mod], c)
		"vent": say("%s 엔진 파열: 불길이 옆으로 뿜어 진로가 틀어집니다" % who, c); if v: var vp := Net.g(v.D.mods[e.m].c); var vo := Vector3(0, vp.y, vp.z).normalized(); fx.sparks(v, vp, vo, 260, 260, 1.2, 1.6, Color(.6, .75, 1), 22, false, 3.); fx.jet(vp, vo, 230. * v.K, 30. * v.K, 3.2, Color(.5, .7, 1., 5.), v, Vector3.ZERO, .5, 2.4)
		"arc", "burst":
			say("%s %s" % [who, "충전통이 방전했습니다: 정전" if e.y == "arc" else "충전하던 주포가 안에서 터졌습니다"], c); if mine: sfx.play("down", 2); shake = 1.3
			if v: var p := Net.g(v.D.mods[e.m].c); fx.secondary(v, p, .8, Color(.5, .72, 1))
		"fault": if mine: say("%s   Tab으로 들어가 직접 고치거나, 승무원이 고칠 때까지 1분" % Decks.FAULT[e.n][1], bad); sfx.play("klaxon" if e.n == 3 else "down", -4)
		"mended": if mine: say("%s: 고쳤습니다" % Decks.FAULT[e.n][1], good); sfx.play("lock", -8)
		"burnt": if mine: say("불이 탄약에 옮겨붙었습니다: 탄약 15% 손실", bad); sfx.play("boom", -2)
		"fuse": say("보조 원자로 폭주! E로 떼어 내세요" if mine else "%s 보조 원자로 폭주" % who, c); if mine: sfx.play("klaxon", 3)
		"eject": say("%s 보조 원자로를 떼어 냈습니다" % who, good if mine else c); if v: var p := Net.g(v.D.mods[e.m].c); fx.sparks(v, p, Vector3.UP, 120, 90, 1.2, 1., Color(1, .7, .35), 40); if mine: sfx.play("groan")
		"blast":
			say("%s 보조 원자로 폭발" % who, c); sfx.play("boom", 5 if mine else -6); if mine: shake = 1.6
			if v: var p := Net.g(v.D.mods[e.m].c); fx.secondary(v, p, 1.5, Color(1, .62, .32))
		"severed": say("%s 함체 %d칸 분리" % [who, e.n], c)
		"killed":
			say("지휘실 상실" if mine else "%s 격침" % who, c)
			if v: fx.death(v)
			if Net.now() - held.get(int(e.o), -9.) < 2.: kill = [int(e.o), Net.now()]
			if mine: sfx.play("boom", 3)

func act(a: String) -> void:
	if st.is_empty(): return
	var m: Dictionary = net.last().me; sfx.play("click")
	if not m.alive:
		if m.dead > 5: net.send("respawn"); want = 0; thr_sent = 0
		return
	match a:
		"target":
			var L := []
			for t in net.last().trk: if t.get("alive", 1) != 0 and not t.has("fr"): L.append(t.i)
			L.sort()
			if L.is_empty(): say("탐지된 표적이 없습니다")
			else: net.send("target %d" % L[(L.find(m.tgt) + 1) % L.size()])
		"look":
			var t := target()
			if t.is_empty() and st.trk.size(): t = st.trk[0]
			if t.size(): look(t.get("pos", t.dir))
		"threat":
			var w := {}
			for d in m.get("dgr", []): if int(d.i) >= 0 and (w.is_empty() or d.t < w.t): w = d
			if w.is_empty(): say("지금 우리를 노리는 위협이 없습니다")
			else: net.send("target %d" % int(w.i)); look(Net.g(w.b))
		"inside": inside.toggle()
		"photo": set_photo(not photo)
		"chase": follow_shot()
		"xo": xo = not xo; xo_out = xo; _xo(); say("부함장이 지휘를 맡습니다. 주포와 워프는 함장님이 직접 쓰세요" if xo else "부함장 대기: 모두 직접 조작합니다", XOC)
		"radar": net.send("radar %d" % (0 if m.radar else 1)); say("레이더 끔: 수동 탐지" if m.radar else "레이더 켬: 내 방향이 노출됩니다")
		"aim": var d := Net.s(fwd()); net.send("aim %.6f %.6f %.6f" % [d.x, d.y, d.z])
		"match", "free", "gun": net.send("%s %d" % [a, 0 if m[a] else 1])
		"spinal":
			if net.has("torp") and not net.has("spinal"): act("torp"); return
			if not net.has("spinal"): say("이 배에는 주포가 없습니다"); return
			if m.hot: say("과열 상태입니다. 식을 때까지 기다리세요", Color(1, .42, .34))
			elif m.dark > 0: say("정전 중", Color(1, .42, .34))
			elif m.e < .2: say("축전기 충전 부족", Color(1, .42, .34))
			else: net.send("spinal")
		"torp":
			if not net.has("torp"): return
			var t := target(); var far: bool = t.has("pos") and t.pos.length() > net.design.band[1]
			if m.trn <= 0: say("어뢰통이 모두 부서졌습니다", Color(1, .42, .34))
			elif t.is_empty() or t.l < 2: say("어뢰는 2단계 추적부터 쏠 수 있습니다")
			elif m.hot: say("과열 상태입니다. 식을 때까지 기다리세요", Color(1, .42, .34))
			elif m.trl > 0: say("어뢰 재장전 %d초" % ceili(m.trl))
			else: net.send("torp"); say("어뢰 %d발 발사%s" % [m.trn, ": 멀어서 요격당하기 쉽습니다" if far else ""], Color(1, .68, .36))
		"eject": if m.get("fuse", 0) > 0: net.send("eject")
		"dash":
			if not net.has("dash"): return
			if m.hot or m.dark > 0: say("과열이나 정전 중에는 돌진할 수 없습니다", Color(1, .42, .34))
			elif m.get("dt", 0) > 0: say("이미 돌진 중입니다")
			elif m.get("dcd", 0) > 0: say("돌진 준비까지 %d초" % ceili(m.dcd))
			else: net.send("dash"); sfx.play("warpup", 0, 1.6); shake = 1.; rush = .45; say("돌진: 6초 동안 추력 2.5배", Color(1, .68, .36))
		"missile":
			var t := target()
			if m.mis <= 0: say("미사일이 없습니다")
			elif (t.is_empty() or t.l < 2) and not st.trk.any(func(k): return k.get("lk", 0) and k.l >= 2): say("미사일은 2단계 추적부터 쏠 수 있습니다. 레이더(R)와 표적(T)을 확인하세요")
			elif m.mrl > 0: say("미사일 재장전 %d초" % ceili(m.mrl))
			else: net.send("missile")
		"field", "inertia", "nano", "oracle", "jam":
			if not net.has(a): return
			if a == "field" and m.col > 0: say("왜곡장 재가동까지 %d초" % ceili(m.col)); return
			net.send("%s %d" % [a, 0 if m[a] else 1]); say("왜곡장 자동" if m[a] else "왜곡장 계속 켜기: 내 포도 막힙니다") if a == "field" and net.design.get("auto", 0) else say("%s %s" % [TECH[a], "끔" if m[a] else "켬"]); if a == "field" and not m[a]: sfx.play("field")
		"phantom":
			if not net.has("phantom"): return
			if m.pcd > 0: say("허상 준비까지 %d초" % m.pcd)
			else:
				var up := 0.; for i in m.mods.size(): if net.design.mods[i].type == "decoy": up += m.mods[i][0] * m.mods[i][1]
				if up <= 0: say("허상 투사기가 부서졌습니다" + (". 3 나노 재건으로 고치세요" if net.has("nano") else ""), Color(1, .42, .34))
				elif m.hot or m.dark > 0: say("과열이나 정전 중에는 허상을 켤 수 없습니다", Color(1, .42, .34))
				elif m.e < .3: say("허상에는 축전기 30%가 필요합니다", Color(1, .42, .34))
				else: net.send("phantom")
		"warp":
			if not net.design.get("warp", 0): return
			var rng: float = m.mods.size(); var ring := 0.; var rn := 0.
			for i in int(rng): if net.design.mods[i].type == "ring": rn += 1; ring += m.mods[i][0] * m.mods[i][1]
			if m.wt > 0: say("워프 충전 중입니다")
			elif m.wcd > 0: say("워프 재충전 %d초" % ceili(m.wcd))
			elif m.hot or m.dark > 0 or m.spool > 0: say("과열, 정전, 주포 충전 중에는 워프할 수 없습니다", Color(1, .42, .34))
			elif ring < .4 * rn: say("워프 고리가 손상됐습니다", Color(1, .42, .34))
			elif m.e < .6: say("워프에는 축전기 60%가 필요합니다", Color(1, .42, .34))
			else: var d := Net.s(fwd()); net.send("warp %.6f %.6f %.6f" % [d.x, d.y, d.z])
		"up", "down": want = clampf(snappedf(want + (.1 if a == "up" else -.1), .1), 0, 1); _thr()
		"full": want = 1.; _thr()
		"cut": want = 0.; _thr()
		"brake":
			var b_: bool = not m.get("brk", 0); want = 0.; if b_ and not (st.has("nav") and int(st.nav.md) == 2): _thr()
			thr_sent = 0.; net.send("brake %d" % int(b_))

var slow := false; var was_roam := false; var was_b := Vector3.RIGHT; var retro_t := 0.
func _retro(dt: float, m: Dictionary) -> void:       ## the forward nozzles: four short flames beside the bow
	var r: float = m.get("ret", 0.); if st.has("nav") and int(st.nav.md) == 2 and m.get("brk", 0): r = 1.
	retro_t -= dt; if r < .05 or retro_t > 0 or inside.on or not ships.has(my_id): return
	retro_t = .07; var v: Node3D = ships[my_id]; var x: float = 3300. if v.big else [128., 0., 66., 236.][v.kind]; var w: float = 11. * U if v.big else [17., 0., 8., 52.][v.kind]
	for a in 4: var q := Vector3(0, cos(a * PI / 2 + PI / 4), sin(a * PI / 2 + PI / 4)); fx.jet(Vector3(x, 0, 0) + q * w, Vector3(1, 0, 0) + q * .35, (60. + 60. * r) * U, 9. * U, .16, Color(.55, .78, 1., .9 * r), v)

func _overlook(b: Vector3) -> void:                   ## off round a planet: look ahead, but with the planet in the picture
	var v: Dictionary = st.nav; if int(v.b) < 0: return
	var B: Dictionary = Space.systems[int(v.sy)].bodies[int(v.b)]; if v.alt > B.r * 6.: return
	var d := Space.off(B.p, v.at).normalized(); var side := d - b * d.dot(b); if side.length() < .1: return
	var edge := acos(clampf(d.dot(b), -1, 1)) - asin(clampf(B.r / (B.r + maxf(0., v.alt)), 0, 1)); var a := clampf(edge - .16, .15, .95); look(b * cos(a) + side.normalized() * sin(a))

func _thr() -> void: thr_sent = want; net.send("thr %.3f" % want)

const KEYS := {KEY_T: "target", KEY_C: "look", KEY_Q: "threat", KEY_R: "radar", KEY_F: "aim", KEY_V: "match", KEY_G: "free", KEY_B: "gun", KEY_X: "full", KEY_Z: "brake", KEY_M: "missile", KEY_1: "field", KEY_2: "inertia", KEY_3: "nano", KEY_4: "phantom", KEY_5: "oracle", KEY_6: "warp", KEY_7: "jam", KEY_8: "dash", KEY_N: "torp", KEY_E: "eject", KEY_P: "xo", KEY_O: "photo", KEY_U: "chase"}
var spawned := -1.
func _unhandled_input(e: InputEvent) -> void:
	if started and menu_open() and e is InputEventKey:          # a menu is open: Esc goes one step back, nothing else reaches the ship
		if e.pressed and not e.echo and e.keycode == KEY_ESCAPE: hud.esc()
		get_viewport().set_input_as_handled(); return
	if not started and e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_ESCAPE and hud.esc(): return
	if loose and inside.on and e is InputEventMouseButton and e.pressed: loose = false; mouse(); get_viewport().set_input_as_handled(); return
	if hud.nav.input(e): get_viewport().set_input_as_handled(); return
	if inside.input(e): get_viewport().set_input_as_handled(); return
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_TAB and started: inside.toggle(); return
	if e is InputEventKey and e.pressed and started:
		if photo and not e.echo and e.keycode in [KEY_ESCAPE, KEY_O]: set_photo(false); return
		if photo and not e.echo and e.keycode in [KEY_ENTER, KEY_KP_ENTER]: snap(); return
		if e.keycode == KEY_ESCAPE and not e.echo: hud.pause(true); return
		if e.keycode == KEY_F11 and not e.echo: Opt.put("full", not Opt.v.full); Opt.window()
		var k: String = KEYS.get(e.physical_keycode, "")
		if Opt.fires(e.physical_keycode): k = "spinal"
		elif e.physical_keycode == KEY_SPACE and not e.echo and not inside.on and not told: told = true; say("주포는 %s 키입니다. Esc 메뉴의 설정에서 바꿀 수 있습니다" % Opt.fire()[1])
		if k in ["spinal", "torp", "missile"] and inside.on and not inside.seated: return          # on foot nobody fires by mistake
		if k and not e.echo: act(k)
	elif e is InputEventMouseMotion and e.button_mask & (MOUSE_BUTTON_MASK_LEFT | MOUSE_BUTTON_MASK_RIGHT): turn_view(e.relative)
	elif e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_MIDDLE and st.size():
			var id := hud.ahead()
			if id >= 0: net.send("target %d" % id); sfx.play("click")
			else: say("보고 있는 쪽에 탐지된 적이 없습니다")
		elif e.button_index == MOUSE_BUTTON_WHEEL_UP: dist = maxf(near_dist(), dist * .88)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN: dist = minf(4000 * U, dist * 1.13)

var told := false
func back() -> void:                                 ## the back gesture of a phone: out of whatever is open
	if hud.opts.visible: hud.opts.close()
	elif hud.helpp.visible: hud.help(false)
	elif hud.credit.visible: hud.credit.visible = false
	elif hud.dock.visible: hud.dock.back.emit()
	elif hud.nav.mode: hud.nav.close()
	elif inside.on: inside.leave()
	elif started: hud.pause(not hud.sheet.visible)
	else: get_tree().quit()
func _exit_tree() -> void:                           ## the packaged Windows engine crashes while tidying up after itself; everything is saved by now, so just stop
	if OS.has_feature("template") and OS.has_feature("windows"): net.quit_server(); OS.kill(OS.get_process_id())
func _notification(w: int) -> void:
	if w == NOTIFICATION_WM_GO_BACK_REQUEST: back()
	elif w == NOTIFICATION_WM_WINDOW_FOCUS_OUT: if inside and inside.on and not Opt.quiet(): loose = true
	elif w == NOTIFICATION_WM_CLOSE_REQUEST or w == NOTIFICATION_PREDELETE: if is_instance_valid(net): net.quit_server()
