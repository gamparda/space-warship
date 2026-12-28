class_name Sfx extends Node
## What the crew hears: through the hull, from the consoles, from the rooms round them; and the music. The sounds come from tools/sounds.py;
## where a file is missing a small one is made up here, so nothing ever fails for want of a sound.
const DIR := "res://sounds/"; const R := 22050
const MANY := {gun = 4, hit = 4, boom = 3, missile = 3, groan = 3, clank = 3, step = 5, crawl = 3, far = 3, ric = 3}
const LOUD := {gun = -2., hit = -1., boom = 1., spinal = 1., warp = -1., warpup = -5., charge = -5., alarm = -13., klaxon = -9., lock = -8., unlock = -8., beep = -11., click = -12., pd = -5., field = -5., down = -4., missile = -5., groan = -5., clank = -6., clamp = -4., jets = -7., air = -4., hiss = -4., step = 0., door = -5., latch = -4., ding = -7., bell = -8., flush = -4., thud = -4., crawl = -5., far = -7., ric = -9., win = -6., loss = -6.}
const PASS := {step = -1, crawl = -1, click = -1, latch = -1, ding = -1, door = -1, hiss = -1, bell = -1, flush = -1, thud = -1}          ## sounds of the rooms: they get the echo of the room
var bank := {}; var pool: Array[AudioStreamPlayer] = []; var out: Array[AudioStreamPlayer3D] = []; var made := {}; var main: Node
var space: AudioEffectReverb; var hull: AudioEffectLowPassFilter; var drive := AudioStreamPlayer.new(); var fold := AudioStreamPlayer.new(); var void_ := AudioStreamPlayer.new(); var shut := 0.; var echo := [.4, .3]
func _ready() -> void:
	buses()
	for i in 20: var p := AudioStreamPlayer.new(); p.bus = "Fx"; add_child(p); pool.append(p)
	for i in 16: var p := AudioStreamPlayer3D.new(); p.bus = "Hull"; p.attenuation_model = AudioStreamPlayer3D.ATTENUATION_DISABLED; p.attenuation_filter_cutoff_hz = 20500; p.panning_strength = .9; p.doppler_tracking = AudioStreamPlayer3D.DOPPLER_TRACKING_DISABLED; add_child(p); out.append(p)
	for k in MANY: if have(k + "1"): bank[k] = range(1, MANY[k] + 1).map(func(i): return load(DIR + k + str(i) + ".ogg"))
	for k in LOUD: if not bank.has(k) and have(k): bank[k] = load(DIR + k + ".ogg")
	_small()
	for q in [[drive, "l_drive", "Hull"], [fold, "l_warp", "Hull"], [void_, "l_void", "Hum"]]: q[0].bus = q[2]; q[0].volume_db = -80.; add_child(q[0]); q[0].stream = loop(q[1], func(t, n): return n * .4 + sin(TAU * 31 * t) * .3, .08)
static func have(k: String) -> bool: return ResourceLoader.exists(DIR + k + ".ogg")
static func bus(n: String, to: String) -> int:
	var i := AudioServer.get_bus_index(n)
	if i < 0: AudioServer.add_bus(); i = AudioServer.bus_count - 1; AudioServer.set_bus_name(i, n); AudioServer.set_bus_send(i, to)
	return i
func buses() -> void:                                 ## Room: with the echo of where one stands. Hull: what happens outside, dull from within
	for n in ["Fx", "Hum", "Music"]: bus(n, "Master")
	var r := bus("Room", "Fx"); var h := bus("Hull", "Fx")
	if AudioServer.get_bus_effect_count(r) == 0: space = AudioEffectReverb.new(); space.dry = 1.; space.wet = 0.; space.hipass = .12; space.spread = 1.; AudioServer.add_bus_effect(r, space)
	else: space = AudioServer.get_bus_effect(r, 0)
	if AudioServer.get_bus_effect_count(h) == 0: hull = AudioEffectLowPassFilter.new(); hull.cutoff_hz = 20000.; hull.resonance = .5; AudioServer.add_bus_effect(h, hull)
	else: hull = AudioServer.get_bus_effect(h, 0)
	if AudioServer.get_bus_effect_count(0) == 0: var l := AudioEffectHardLimiter.new(); l.ceiling_db = -.8; AudioServer.add_bus_effect(0, l)          # forty guns at once must not crackle

func one(k: String) -> AudioStream: var b: Variant = bank.get(k); return b.pick_random() if b is Array else b
func play(k: String, db := 0., pitch := 1.) -> void:
	var s := one(k); if s == null: return
	if db > -24.: main.caps.heard(k)
	for p in pool: if not p.playing: p.stream = s; p.volume_db = db + LOUD.get(k, 0.); p.pitch_scale = pitch; p.bus = "Room" if PASS.has(k) else "Fx"; p.play(); return
## somewhere outside: from that side, and fainter the farther it is. size: how far off it still sounds near
func at(k: String, pos: Vector3, db := 0., pitch := 1., size := 400.) -> void:
	var s := one(k); if s == null: return
	db += LOUD.get(k, 0.) - 7. * log(1. + pos.distance_to(main.cam.position) / size); if db < -42.: return
	if db > -26.: main.caps.heard(k, (pos - main.cam.position).normalized().dot(main.cam.basis.x))
	var b := out[0]
	for p in out: if not p.playing: b = p; break
	elif p.volume_db < b.volume_db: b = p
	if b.playing and b.volume_db > db: return
	b.stream = s; b.position = pos; b.volume_db = db; b.pitch_scale = pitch; b.play()
## a player for something that stands in a room; it goes into the world of the rooms
static func box(into: Node3D, db := -60., far := 14.) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new(); p.bus = "Room"; p.volume_db = db; p.unit_size = 2.2; p.max_distance = far; p.attenuation_filter_cutoff_hz = 6000; p.attenuation_filter_db = -18.; p.panning_strength = .8; into.add_child(p); return p

## every picture: how loud the engines are, whether we listen from inside, and how big the room is
func hear(dt: float, thr: float, run: float, inside: bool, size: float, hard: float) -> void:
	var a := 1 - exp(-dt * 3.); shut = lerpf(shut, float(inside), 1 - exp(-dt * 6.)); hull.cutoff_hz = lerpf(20000., 620., pow(shut, .4))
	_go(drive, linear_to_db(maxf(.0001, thr * .30)), .72 + .4 * thr, a); _go(fold, linear_to_db(maxf(.0001, run * .5)), .8 + .35 * run, a); _go(void_, -17. if not inside else -60., 1., a)
	var w := clampf((size - 2.) / 16., 0., 1.); echo = [lerpf(.18, .92, w), lerpf(.12, .34, w) * hard]; space.room_size = lerpf(space.room_size, echo[0], a); space.wet = lerpf(space.wet, echo[1] if inside else 0., a); space.damping = lerpf(space.damping, clampf(1.3 - hard, .1, .9), a); space.predelay_msec = lerpf(8., 60., w)
func _go(p: AudioStreamPlayer, db: float, pitch: float, a: float) -> void:
	p.volume_db = lerpf(p.volume_db, maxf(db, -80.), a); p.pitch_scale = lerpf(p.pitch_scale, pitch, a)
	if p.volume_db > -55.: if not p.playing: p.play(randf() * 4.)
	elif p.playing: p.stop()

# ---------------------------------------------------------------- what is made up here
func own(k: String, sec: float, f: Callable, lp: float) -> void: if not bank.has(k): bank[k] = make(sec, f, lp)
func loop(k: String, f: Callable, lp: float) -> AudioStream:            ## whole periods in two seconds, so it never clicks
	if made.has(k): return made[k]
	if have(k): var o: AudioStreamOggVorbis = load(DIR + k + ".ogg"); o.loop = true; made[k] = o; return o
	var w := make(2., f, lp); w.loop_mode = AudioStreamWAV.LOOP_FORWARD; w.loop_begin = 400; w.loop_end = 400 + 22050; made[k] = w; return w
func make(sec: float, f: Callable, lp: float) -> AudioStreamWAV:
	var n := int(sec * R); var b := PackedByteArray(); b.resize(n * 2); var y := 0.
	for i in n: y += (float(f.call(float(i) / R, randf() * 2 - 1)) - y) * lp; b.encode_s16(i * 2, int(clampf(tanh(y * 1.3), -1, 1) * 30000 * minf(1, (n - i) / 300.)))
	var w := AudioStreamWAV.new(); w.format = AudioStreamWAV.FORMAT_16_BITS; w.mix_rate = R; w.data = b; return w
func _small() -> void:
	own("gun", .5, func(t, n): return (sin(TAU * (34 * t + 9 * exp(-t * 26))) * exp(-t * 11) * .9 + n * exp(-t * 34) * .35), .5)
	own("hit", .9, func(t, n): return sin(TAU * (47 * t + 5 * exp(-t * 18))) * exp(-t * 6) * .8 + n * exp(-t * 13) * .6 + sin(TAU * 311 * t) * exp(-t * 9) * .07, .35)
	own("boom", 2.6, func(t, n): return sin(TAU * (27 * t + 8 * exp(-t * 7))) * exp(-t * 1.9) + n * exp(-t * 2.6) * .7, .12)
	own("spinal", 3., func(t, n): return sin(TAU * (24 * t + 22 * exp(-t * 6))) * exp(-t * 1.5) + n * exp(-t * 5) * .8 + sin(TAU * 58 * t) * exp(-t * 2) * .3, .25)
	own("charge", 3., func(t, n): return (sin(TAU * (60 * t + 55 * t * t)) * .3 + sin(TAU * (121 * t + 112 * t * t)) * .16) * t / 3. + n * t * .02, .3)
	own("lock", .13, func(t, _n): return sin(TAU * 1250 * t) * .3 * sin(PI * t / .13), 1.)
	own("unlock", .22, func(t, _n): return sin(TAU * (520 * t - 700 * t * t)) * .3 * sin(PI * t / .22), 1.)
	own("click", .05, func(t, _n): return sin(TAU * 700 * t) * .16 * exp(-t * 70), 1.)
	own("alarm", .7, func(t, _n): return signf(sin(TAU * (430 if t < .35 else 330) * t)) * .07, .6)
	own("klaxon", 1.1, func(t, _n): return (signf(sin(TAU * (210 if fmod(t, .55) < .3 else 158) * t)) * .13 + sin(TAU * 105 * t) * .2) * minf(1, (1.1 - t) * 6), .35)
	own("warpup", 4., func(t, n): return (sin(TAU * (30 * t + 9 * t * t)) * .3 + sin(TAU * (45.3 * t + 14 * t * t)) * .2 + n * .05) * minf(1, t * .5 + .1) * (.75 + .25 * sin(TAU * (2 * t + 1.1 * t * t))), .4)
	own("warp", 2.4, func(t, n): return sin(TAU * (22 * t + 26 * exp(-t * 5))) * exp(-t * 1.7) + n * exp(-t * 7) * .6 + sin(TAU * (900 * t - 620 * t * t)) * exp(-t * 6) * .12, .3)
	own("beep", .07, func(t, _n): return sin(TAU * 1640 * t) * .22 * sin(PI * t / .07), 1.)
	own("missile", .9, func(t, n): return n * exp(-t * 4.5) * minf(1, t * 30) * .5 + sin(TAU * (70 * t + 60 * t * t)) * exp(-t * 5) * .4, .22)
	own("pd", .12, func(t, n): return (signf(sin(TAU * 190 * t)) * .1 + n * .1) * exp(-t * 16), .6)
	own("field", 1.4, func(t, _n): return (sin(TAU * (48 * t + 26 * t * t)) + sin(TAU * (72.5 * t + 38 * t * t)) * .6) * .32 * sin(PI * t / 1.4), .5)
	own("down", 1.6, func(t, n): return (sin(TAU * (150 * t - 42 * t * t)) * .4 + n * .25 * exp(-t * 5)) * exp(-t * 1.6), .4)
	own("clank", 1.1, func(t, n): return (sin(TAU * 143 * t) * .5 + sin(TAU * 391 * t) * .28 + sin(TAU * 617 * t) * .14) * exp(-t * 7) + sin(TAU * (41 * t + 3 * exp(-t * 20))) * exp(-t * 5) * .7 + n * exp(-t * 40) * .5, .4)
	own("clamp", 1.3, func(t, n): var q: float = t if t < .32 else t - .32; return (sin(TAU * 88 * q) * .6 + sin(TAU * 247 * q) * .3) * exp(-q * 12) + n * exp(-q * 45) * .6 + sin(TAU * 33 * t) * exp(-t * 4) * .4, .4)
	own("jets", .4, func(t, n): return n * .5 * sin(PI * t / .4), .22)
	own("air", 3.2, func(t, n): return n * .5 * minf(1, t * 6) * exp(-t * .9) + sin(TAU * (900 - 120 * t) * t) * .015 * exp(-t), .45)
	own("groan", 1.8, func(t, n): return (sin(TAU * (38 * t + 1.6 * sin(t * 19))) + sin(TAU * (91 * t + 2.2 * sin(t * 13))) * .35 + n * .15) * .55 * exp(-t * 1.4), .25)
	own("far", .8, func(t, n): return (sin(TAU * 38 * t) + n * .6) * exp(-t * 7), .1)
	own("ric", .5, func(t, n): return sin(TAU * (1800 * t - 1400 * t * t)) * .2 * exp(-t * 9) + n * exp(-t * 60) * .4, .6)
