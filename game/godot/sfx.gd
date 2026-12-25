class_name Sfx extends Node
## Small synthesised sounds: what the crew would hear through the hull.
var bank := {}; var pool: Array[AudioStreamPlayer] = []
const R := 22050
func _ready() -> void:
	for i in 14: var p := AudioStreamPlayer.new(); p.bus = "Fx"; add_child(p); pool.append(p)
	bank.gun = make(.5, func(t, n): return (sin(TAU * (34 * t + 9 * exp(-t * 26))) * exp(-t * 11) * .9 + n * exp(-t * 34) * .35), .5)
	bank.hit = make(.9, func(t, n): return sin(TAU * (47 * t + 5 * exp(-t * 18))) * exp(-t * 6) * .8 + n * exp(-t * 13) * .6 + sin(TAU * 311 * t) * exp(-t * 9) * .07, .35)
	bank.boom = make(2.6, func(t, n): return sin(TAU * (27 * t + 8 * exp(-t * 7))) * exp(-t * 1.9) + n * exp(-t * 2.6) * .7, .12)
	bank.spinal = make(3., func(t, n): return sin(TAU * (24 * t + 22 * exp(-t * 6))) * exp(-t * 1.5) + n * exp(-t * 5) * .8 + sin(TAU * 58 * t) * exp(-t * 2) * .3, .25)
	bank.charge = make(3., func(t, n): return (sin(TAU * (60 * t + 55 * t * t)) * .3 + sin(TAU * (121 * t + 112 * t * t)) * .16) * t / 3. + n * t * .02, .3)
	bank.lock = make(.13, func(t, _n): return sin(TAU * 1250 * t) * .3 * sin(PI * t / .13), 1.)
	bank.unlock = make(.22, func(t, _n): return sin(TAU * (520 * t - 700 * t * t)) * .3 * sin(PI * t / .22), 1.)
	bank.click = make(.05, func(t, _n): return sin(TAU * 700 * t) * .16 * exp(-t * 70), 1.)
	bank.alarm = make(.7, func(t, _n): return signf(sin(TAU * (430 if t < .35 else 330) * t)) * .07, .6)
	bank.klaxon = make(1.1, func(t, _n): return (signf(sin(TAU * (210 if fmod(t, .55) < .3 else 158) * t)) * .13 + sin(TAU * 105 * t) * .2) * minf(1, (1.1 - t) * 6), .35)
	bank.warpup = make(4., func(t, n): return (sin(TAU * (30 * t + 9 * t * t)) * .3 + sin(TAU * (45.3 * t + 14 * t * t)) * .2 + n * .05) * minf(1, t * .5 + .1) * (.75 + .25 * sin(TAU * (2 * t + 1.1 * t * t))), .4)
	bank.warp = make(2.4, func(t, n): return sin(TAU * (22 * t + 26 * exp(-t * 5))) * exp(-t * 1.7) + n * exp(-t * 7) * .6 + sin(TAU * (900 * t - 620 * t * t)) * exp(-t * 6) * .12, .3)
	bank.beep = make(.07, func(t, _n): return sin(TAU * 1640 * t) * .22 * sin(PI * t / .07), 1.)
	bank.missile = make(.9, func(t, n): return n * exp(-t * 4.5) * minf(1, t * 30) * .5 + sin(TAU * (70 * t + 60 * t * t)) * exp(-t * 5) * .4, .22)
	bank.pd = make(.12, func(t, n): return (signf(sin(TAU * 190 * t)) * .1 + n * .1) * exp(-t * 16), .6)
	bank.field = make(1.4, func(t, _n): return (sin(TAU * (48 * t + 26 * t * t)) + sin(TAU * (72.5 * t + 38 * t * t)) * .6) * .32 * sin(PI * t / 1.4), .5)
	bank.down = make(1.6, func(t, n): return (sin(TAU * (150 * t - 42 * t * t)) * .4 + n * .25 * exp(-t * 5)) * exp(-t * 1.6), .4)
	bank.clank = make(1.1, func(t, n): return (sin(TAU * 143 * t) * .5 + sin(TAU * 391 * t) * .28 + sin(TAU * 617 * t) * .14) * exp(-t * 7) + sin(TAU * (41 * t + 3 * exp(-t * 20))) * exp(-t * 5) * .7 + n * exp(-t * 40) * .5, .4)
	bank.clamp = make(1.3, func(t, n): var q: float = t if t < .32 else t - .32; return (sin(TAU * 88 * q) * .6 + sin(TAU * 247 * q) * .3) * exp(-q * 12) + n * exp(-q * 45) * .6 + sin(TAU * 33 * t) * exp(-t * 4) * .4, .4)
	bank.jets = make(.4, func(t, n): return n * .5 * sin(PI * t / .4), .22)
	bank.air = make(3.2, func(t, n): return n * .5 * minf(1, t * 6) * exp(-t * .9) + sin(TAU * (900 - 120 * t) * t) * .015 * exp(-t), .45)
	bank.groan = make(1.8, func(t, n): return (sin(TAU * (38 * t + 1.6 * sin(t * 19))) + sin(TAU * (91 * t + 2.2 * sin(t * 13))) * .35 + n * .15) * .55 * exp(-t * 1.4), .25)
func make(sec: float, f: Callable, lp: float) -> AudioStreamWAV:
	var n := int(sec * R); var b := PackedByteArray(); b.resize(n * 2); var y := 0.
	for i in n: y += (float(f.call(float(i) / R, randf() * 2 - 1)) - y) * lp; b.encode_s16(i * 2, int(clampf(tanh(y * 1.3), -1, 1) * 30000 * minf(1, (n - i) / 300.)))
	var w := AudioStreamWAV.new(); w.format = AudioStreamWAV.FORMAT_16_BITS; w.mix_rate = R; w.data = b; return w
func play(k: String, db := 0., pitch := 1.) -> void:
	for p in pool: if not p.playing: p.stream = bank[k]; p.volume_db = db; p.pitch_scale = pitch; p.play(); return
