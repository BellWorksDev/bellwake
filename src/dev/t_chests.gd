extends Bot
## Every chest of the maps named: she stands on the cell below it, walks up to it and opens it with A.
## Run: python tools/g.py --headless --time 280 -- test t_chests [MAP ...]      (no map: all of data/maps without dev_ and test maps)

func read() -> bool:
	await wait(10)
	for i in 80:
		if not m.talk.busy: return true
		await press("a")
		await wait(12)
	return false

func play() -> void:
	m.speed = 4
	var ids := Array(OS.get_cmdline_user_args().slice(2))
	if ids.is_empty():
		for f in DirAccess.get_files_at("res://data/maps"):
			var id := f.get_basename()
			if f.ends_with(".txt") and not id.begins_with("dev_") and not id in ["test", "pairs", "themes"]: ids.append(id)
	for id: String in ids:
		fresh()
		m.start_map(id)
		await wait(2)
		var all := []
		for r in w.map.rooms:
			for en in r.ents:
				if en.k == "chest": all.append([r.name, en])
		print("     %s: %d rooms, %d chests" % [id, w.map.rooms.size(), all.size()])
		for q in all: await one(id, q[0], q[1])

func one(id: String, room: String, en: Dictionary) -> void:
	var name := "%s %s %d,%d" % [id, en.get("id", "?"), en.x, en.y]
	fresh()
	var c: String = en.get("if", "")
	if c.begins_with("act>="):
		Game.s.act = int(c.substr(5))
		Game.s.tide = false
	elif c not in ["", "clear"]: Game.put(c)
	m.start_map(id, "", Vector2(en.x * 16 + 8, en.y * 16 + 28), Vector2.UP)
	pl.inv = 100000
	await wait(4)
	if c == "clear":
		for a in w.acts:
			if a.team == 2: a.remove()
		await wait(10)
	ok(await read() and w.room.name == room, "%s: she is in its room '%s'" % [name, room])
	var ch: Actor = null
	for a in w.acts:
		if a.e.get("k") == "chest" and a.e.x == en.x and a.e.y == en.y and not a.gone: ch = a
	if not ch: return ok(false, name + ": not there")
	pl.p = Vector2(en.x * 16 + 8, en.y * 16 + 28)
	var wall := w.acts.any(func(a: Actor) -> bool: return a.e.get("k") == "hollow" and a.e.x == en.x and a.e.y == en.y + 1)
	ok(wall or pl.free_at(pl.p), name + ": room to stand below it")      # behind a hollow wall: t_hollow opens that
	await walk("up", 20)
	await press("a")
	await wait(20)
	ok(ch.an == "open" and pl.p.y > ch.p.y, "%s: opens (%s)" % [name, ch.an])
	ok(await read() and not m.changing and Game.s.deaths == 0, name + ": what is in it is given")
