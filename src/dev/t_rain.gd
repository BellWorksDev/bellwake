extends "res://src/dev/t_road.gd"
## Rain (rain="COND" on a map or room): on and off with the story, at once on arriving, slowly when it changes under her.
## Run: python tools/g.py [--headless] --size 480x320 --time 90 -- test t_rain [FOLDER for pictures]

func play() -> void:
	await fresh()
	begin("dev_lamp", [], 3)
	await wait(5)
	ok(w.rain.k == 0.0 and not w.rain.on, "dry in the yard, which has no rain=")
	w.enter(w.map.rooms[2], false)
	at(Vector2i(10, 19))
	await wait(3)
	ok(w.rain.k == 1.0, "full rain at once in a place she comes to")
	await wait(30)
	await pic("rain_dev")
	await wait(9)
	await pic("rain_dev2")
	Game.s.act = 5
	w.stale = true
	await wait(20)
	ok(not w.rain.on and w.rain.k > 0.5 and w.rain.k < 1.0, "it stops slowly: %.2f" % w.rain.k)
	await wait(130)
	ok(w.rain.k == 0.0 and not w.rain.visible, "and is over")
	Game.s.act = 4
	w.stale = true
	await wait(60)
	await pic("rain_begins")
	ok(w.rain.on and w.rain.k > 0.2, "it begins again")
	ok(Snd.placed("rain") and AudioServer.get_bus_index("At_rain") > 0, "and is heard")
	# spread over the whole picture, no two at the same place
	var got := {}
	var quarter := [0, 0, 0, 0]
	w.rain.k = 1.0
	w.rain.drops(func(q: Vector2, _a: int, i: int) -> void:
		got[q] = i
		var r := q - w.cam.floor()
		if Rect2(Vector2.ZERO, w.vs).has_point(r): quarter[int(r.x > w.vs.x / 2) + 2 * int(r.y > w.vs.y / 2)] += 1)
	ok(got.size() > w.rain.count() * 0.95 and quarter.min() > w.rain.count() * 0.06, "%d places, by quarters %s" % [got.size(), quarter])
	# what it costs
	var us := Time.get_ticks_usec()
	for i in 100: w.rain.drops(func(_q: Vector2, _a: int, _i: int) -> void: pass)
	print("drops: %.2f ms a round" % ((Time.get_ticks_usec() - us) / 100000.0))
	# the Old Road at act 14, as the story wants it: only for the picture, the map says it itself once world has written it in
	begin("old_road", ["road_pass"], 14)
	await wait(5)
	w.map.o.rain = "act>=14 act<15"
	w.room.o.rain = w.map.o.rain
	w.mood(true)
	at(Vector2i(25, 19))
	await wait(30)
	await pic("rain_road")
	at(Vector2i(22, 8))
	await wait(30)
	await pic("rain_north")
