extends Node
## Music and effects. Tracks loop from audio/loops.json; jingles play over a silenced track, which then goes on.

var loops := {}
var now := ""                 # the track that should be playing
var last := []                # names of recent effects, for tests
var _m: AudioStreamPlayer
var _old: AudioStreamPlayer
var _j: AudioStreamPlayer
var _pool: Array[AudioStreamPlayer] = []
var _pi := 0
var _st := {}
var _seen := {}               # effect -> frame it last started, so ten hits at once are one sound
var _tw: Tween
var _vol := {"Music": 1.0, "Sfx": 1.0}
var _duck := 0.0              # 0 = full, 1 = the music steps back (6 dB) while somebody speaks
var _low := false
var _pl := {}                 # sound -> its Place
var _cl := {}                 # sound -> what was claimed for it since the last frame: [loudness, side, start, second]

class Place:
	## one sound that comes from somewhere: its own player and bus, so it can be softer, left or right, and stopped
	var a := AudioStreamPlayer.new()
	var pan := AudioEffectPanner.new()
	var v := 0.0                       # loudness now, 0..1
	var idle := 0                      # frames since the last claim

func _enter_tree() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	loops = JSON.parse_string(FileAccess.get_file_as_string("res://audio/loops.json"))
	for b: String in ["Music", "Sfx"]:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, b)
	_m = _mk("Music"); _old = _mk("Music"); _j = _mk("Music")
	_j.finished.connect(_jdone)
	for i in 14: _pool.append(_mk("Sfx"))

func _ready() -> void: options()

func options() -> void:       # after every change on the options screen
	volume("Music", Game.opt.music)
	volume("Sfx", Game.opt.sfx)

func place(n: String, off: Vector2, reach: float, start: bool, from := -1.0) -> void:
	## a sound with a place, claimed anew every tick by the thing that makes it. off = where it is, seen from the ear; reach = px at
	## which nothing is left of it. start = begin it now; with `from` at that second, and what still sounds of it is cut off. Of several things with the same sound the loudest is
	## heard. Without a claim (another map, a scene, the pause) it fades.
	var v := clampf(1.0 - (off.length() - 24.0) / (reach - 24.0), 0.0, 1.0)
	if v <= 0.0: return
	var c: Array = _cl.get(n, [0.0, 0.0, false, -1.0])
	if v >= c[0]: _cl[n] = [v, clampf(off.x / reach, -0.8, 0.8), start or c[2], from]
	elif start: c[2] = true

func placed(n: String) -> bool: return _pl.has(n) and _pl[n].a.playing

func second(n: String) -> float: return _pl[n].a.get_playback_position() if placed(n) else 0.0

func _place(n: String) -> Place:
	if _pl.has(n): return _pl[n]
	var q := Place.new()
	var i := AudioServer.bus_count
	AudioServer.add_bus()
	AudioServer.set_bus_name(i, "At_" + n)
	AudioServer.set_bus_send(i, "Sfx")
	AudioServer.add_bus_effect(i, q.pan)
	q.a.bus = "At_" + n
	q.a.max_polyphony = 2              # the tail of one note goes on under the next
	q.a.stream = load("res://audio/sfx/%s.wav" % n)
	add_child(q.a)
	_pl[n] = q
	return q

func _physics_process(_d: float) -> void:
	for n: String in _cl: _place(n)
	for n: String in _pl:
		var q: Place = _pl[n]
		var c: Array = _cl.get(n, [])
		if c.is_empty():
			q.idle += 1
			if q.idle > 3: q.v = move_toward(q.v, 0.0, 0.06)      # about 0.3 s
			if q.v <= 0.0 and q.a.playing: q.a.stop()
		else:
			q.idle = 0
			var fresh: bool = not q.a.playing
			q.v = c[0] if fresh else move_toward(q.v, c[0], 0.05)
			q.pan.pan = c[1] if fresh else move_toward(q.pan.pan, c[1], 0.05)
			if c[2]:
				last.append(n)
				if last.size() > 40: last.pop_front()
				q.a.volume_db = linear_to_db(maxf(q.v * q.v, 0.0001))
				if c[3] >= 0.0: q.a.stop()
				q.a.play(maxf(c[3], 0.0))
		q.a.volume_db = linear_to_db(maxf(q.v * q.v, 0.0001))
	_cl.clear()

func duck(on: bool) -> void: _low = on

func _process(d: float) -> void:
	var k := move_toward(_duck, 1.0 if _low else 0.0, d / (0.2 if _low else 0.4))
	if k == _duck: return
	_duck = k
	_bus("Music")

func _mk(bus: String) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.bus = bus
	add_child(p)
	return p

func volume(bus: String, v: float) -> void:       # v 0..1
	_vol[bus] = v
	_bus(bus)

func _bus(bus: String) -> void:
	var i := AudioServer.get_bus_index(bus)
	var v: float = _vol[bus]
	AudioServer.set_bus_volume_db(i, linear_to_db(maxf(v * v, 0.0001)) - (6.0 * _duck if bus == "Music" else 0.0))
	AudioServer.set_bus_mute(i, v <= 0.0)

func _stream(n: String) -> AudioStream:
	if not _st.has(n):
		var p := "res://audio/music/%s.ogg" % n
		if not ResourceLoader.exists(p):
			push_warning("no music " + n); return null
		var s: AudioStreamOggVorbis = load(p)
		var l: Dictionary = loops.get(n, {})
		s.loop = l.get("loop", false)
		s.loop_offset = l.get("loop_start", 0.0)
		_st[n] = s
	return _st[n]

func music(n: String, fade := 0.6) -> void:
	## "" = silence
	if n == now: return
	now = n
	if _tw: _tw.kill()
	var x := _old; _old = _m; _m = x
	_m.stop()
	_m.stream_paused = false          # a jingle may have paused this one
	_tw = create_tween().set_parallel()
	_tw.tween_property(_old, "volume_db", -60.0, maxf(fade, 0.02))
	_tw.chain().tween_callback(_old.stop)
	if n == "": return
	_m.stream = _stream(n)
	_m.volume_db = 0.0
	if _m.stream and not _j.playing: _m.play()

func jingle(n: String) -> void:
	_m.stream_paused = true; _old.stop()
	_j.stream = _stream(n)
	if _j.stream: _j.play()
	else: _jdone()

func hush() -> void:
	## cuts a jingle short; the music that comes next starts at once
	_j.stop()
	_m.stream_paused = false

func jingle_on() -> bool: return _j.playing

func _jdone() -> void:
	_m.stream_paused = false
	if now != "" and not _m.playing: _m.play()

func vary(n: String, db := 0.0) -> void:
	## for what is heard often: never twice at quite the same pitch (its own chance, so tests of the game still repeat)
	sfx(n, db, randf_range(0.95, 1.05))

func sfx(n: String, db := 0.0, pitch := 1.0) -> void:
	var fr := Engine.get_physics_frames()
	if _seen.get(n, -9) >= fr - 1: return
	_seen[n] = fr
	last.append(n)
	if last.size() > 40: last.pop_front()
	if not _st.has("/" + n):
		var p := "res://audio/sfx/%s.wav" % n
		if not ResourceLoader.exists(p):
			push_warning("no sound " + n); return
		_st["/" + n] = load(p)
	var a := _pool[_pi]
	_pi = (_pi + 1) % _pool.size()
	a.stream = _st["/" + n]
	a.volume_db = db
	a.pitch_scale = pitch
	a.play()
