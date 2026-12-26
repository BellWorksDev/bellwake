extends Bot
## Sounds and music: steps by ground, bump, swim, volumes, ducking, a place's track, jingles, going to another place.

func heard(k: String) -> int: return Snd.last.count(k)
func db(b: String) -> float: return AudioServer.get_bus_volume_db(AudioServer.get_bus_index(b))

func play() -> void:
	m.speed = 4                     # steps are 13 ticks apart, so the rule "once in two frames" does not swallow any
	fresh()
	m.start_map("dev_map")
	pl.inv = 100000                 # a brinelurk there beats her during the long waits, and a defeat stops the music and blocks go()
	await wait(3)
	pl.p = Vector2(3 * 16 + 8, 6 * 16 + 12)
	var g := w.grid
	for q in [["grass", "step_grass"], ["snow", "step_snow"], ["sand", "step_sand"], ["cobble", "step_stone"], ["housea", "step_boards"], ["dirt", "step_soft"],
			["shallow", "step_wade"], ["d3a", "step_stone"], ["v1a", "step_stone"], ["cavea", "step_stone"], ["ice", "step_stone"]]:
		for x in range(1, 18): for y in range(5, 8): g.set_ground(x, y, q[0])
		pl.p = Vector2(3 * 16 + 8, 6 * 16 + 12)
		await wait(2)
		Snd.last.clear()
		await walk("right", 81)
		var c := heard(q[1])
		var others := Snd.last.filter(func(z: String) -> bool: return z.begins_with("step") and z != q[1]).size()
		ok(c in [5, 6, 7] and others == 0, "%s: %d times %s in 81 ticks, %d others" % [q[0], c, q[1], others])
	# standing is silent, a wall bumps once
	Snd.last.clear()
	await wait(40)
	ok(Snd.last.is_empty(), "standing is silent")
	pl.p = Vector2(1 * 16 + 8, 6 * 16 + 12)
	await walk("left", 90)
	ok(heard("bump") == 1, "one bump while pushing a wall: %d" % heard("bump"))
	ok(w.step_sound(pl.p) == "step_stone", "ground under her")
	m.speed = 1
	# volumes
	Snd.volume("Music", 1.0)
	ok(absf(db("Music")) < 0.1, "full volume is 0 dB: %.2f" % db("Music"))
	Snd.duck(true)
	await get_tree().create_timer(0.35).timeout
	ok(absf(db("Music") + 6.0) < 0.1, "under speech -6 dB: %.2f" % db("Music"))
	Snd.volume("Music", 0.5)
	ok(absf(db("Music") + 18.04) < 0.1, "half volume while ducked: %.2f" % db("Music"))
	Snd.duck(false)
	await get_tree().create_timer(0.6).timeout
	ok(absf(db("Music") + 12.04) < 0.1, "back after speech: %.2f" % db("Music"))
	Game.opt.music = 0.0
	Snd.options()
	ok(AudioServer.is_bus_mute(AudioServer.get_bus_index("Music")), "music off is mute")
	Game.opt.music = 0.8
	Snd.options()
	# a place's track
	ok(Snd.now == "", "dev_map asks for silence")
	w.room.o.erase("music")          # rooms take it over from the map while reading
	w.map.o.music = "saltry"
	w.song()
	ok(Snd.now == "saltry" and Snd._m.playing and Snd._m.stream.loop, "the map's track plays and loops: %s %s" % [Snd._m.playing, Snd._m.stream.loop])
	var a := Snd._m
	w.song()
	ok(Snd._m == a and a.playing, "the same track goes on")
	w.room.o.music = "cave"
	w.song()
	ok(Snd.now == "cave", "a room's own track wins")
	Snd.jingle("j_item")
	var at := Snd._m.get_playback_position()
	ok(Snd.jingle_on() and Snd._m.stream_paused, "the jingle silences the track")
	w.tune = "chase"
	w.song()
	ok(not Snd._m.playing and Snd.jingle_on(), "a new track waits for the jingle")
	var good := await until(func() -> bool: return not Snd.jingle_on(), 900)
	await wait(3)
	ok(good and Snd._m.playing and not Snd._m.stream_paused and Snd.now == "chase", "then it plays")
	w.tune = ""
	w.song()
	ok(Snd.now == "cave" and Snd._m.playing and not Snd._m.stream_paused, "back to the place's track, not paused (%.1f)" % at)
	Snd.jingle("j_secret")
	await until(func() -> bool: return not Snd.jingle_on(), 900)
	await wait(3)
	ok(Snd._m.playing and not Snd._m.stream_paused and Snd.now == "cave", "a track goes on after a jingle")
	# to another place, through black
	ok(not m.changing and not m.defeat.on and Game.s.deaths == 0, "nobody beat her here (deaths %d, hearts %d, changing %s, defeat %s)" % [Game.s.deaths, Game.s.hp, m.changing, m.defeat.on])
	var t0 := m.t
	m.go("test")
	var most := [0.0]
	await until(func() -> bool:
		most[0] = maxf(most[0], m.post.get_shader_parameter("fade"))
		return not m.changing, 200)
	ok(most[0] >= 0.99, "black in the middle: %.2f" % most[0])
	ok(w.map.id == "test" and m.hold == 0 and m.post.get_shader_parameter("fade") < 0.01, "arrived after %d ticks" % (m.t - t0))
	var p0 := pl.p
	await walk("right", 20)
	ok(pl.p != p0, "and she walks there")
