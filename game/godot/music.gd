class_name Music extends Node
## The music (tools/sounds.py): one piece in four layers that run together, so it can grow from quiet to battle without a break; another for harbours.
const L := ["m_calm", "m_theme", "m_tense", "m_battle"]
var main: Node; var p := AudioStreamPlayer.new(); var port := AudioStreamPlayer.new(); var s := AudioStreamSynchronized.new(); var vol := [0., 0., 0., 0.]; var pv := 0.; var on := false; var heat := 0.; var foes := false; var was := 0; var hush := 0.
func _ready() -> void:
	if not Sfx.have(L[0]): return
	on = true; s.stream_count = L.size()
	for i in L.size(): var o: AudioStreamOggVorbis = load(Sfx.DIR + L[i] + ".ogg"); o.loop = true; s.set_sync_stream(i, o); s.set_sync_stream_volume(i, -60.)
	var q: AudioStreamOggVorbis = load(Sfx.DIR + "m_port.ogg"); q.loop = true; port.stream = q; p.stream = s
	for a in [p, port]: a.bus = "Music"; add_child(a)
	port.volume_db = -60.
func hot(k: float) -> void: heat = minf(1., heat + k)                  ## shots, hits: every one of them drives it on
func sting(k: String) -> void: hush = 6.; main.sfx.play(k)                ## the end of a fight has its own few bars
func want() -> Array:                                                   ## calm, tune, tension, battle, harbour
	if main.replay: return [0., 0., 0., 0., 0.]
	if main.st.is_empty(): return [.8, .75, 0., 0., 0.]
	var m: Dictionary = main.st.me; if m.get("alive", 1) == 0: return [.5, 0., 0., 0., 0.]
	var d: int = int(main.hud.docking.ph()) if main.hud.docking else 0
	if main.inside.away() or d in [DockUI.HELD, DockUI.HOLD]: return [0., 0., 0., 0., .75]
	if heat > .25: return [.35, .28 if heat > .8 else 0., .7, .85 * smoothstep(.25, .6, heat), 0.]
	if foes: return [.6, 0., .6, 0., 0.]
	return [.75, .5 if fmod(Net.now(), 410.) < 102. else 0., 0., 0., 0.]
func _process(dt: float) -> void:
	if not on or Opt.v.music < .005:
		if p.playing: p.stop(); port.stop()
		return
	heat = maxf(0., heat - dt * .035); hush = maxf(0., hush - dt); foes = false
	if not main.st.is_empty(): for t in main.st.trk: if int(t.l) >= 1 and t.get("alive", 1) != 0 and not t.has("fr"): foes = true; break
	var w := want(); if hush > 0.: w = w.map(func(x): return x * .12)
	for i in 4: var up: float = .9 if w[i] > vol[i] else .35; vol[i] = move_toward(vol[i], w[i], dt * up * (.5 if i < 2 else 1.)); s.set_sync_stream_volume(i, linear_to_db(maxf(.001, vol[i])) - [9., 7., 8., 9.][i])
	pv = move_toward(pv, w[4], dt * .3); port.volume_db = linear_to_db(maxf(.001, pv)) - 7.; var any: bool = vol.max() > .002
	if any != p.playing: if any: p.play()
	elif not any: p.stop()
	if pv > .002 and not port.playing: port.play()
	elif pv <= .002 and port.playing: port.stop()
