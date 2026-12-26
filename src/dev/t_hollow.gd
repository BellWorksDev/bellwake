extends Bot
## Hollow walls: closed like the wall beside them, a knock at a Toll, only the big third blow opens them, and they stay open.
## Run: python tools/g.py [--headless] --time 60 -- test t_hollow [FOLDER for pictures]

const PLACES := [["sea_cave", "mouth"], ["sea_cave", "walls"], ["sea_cave", "deep"], ["bellfield", ""], ["saltry_road", ""]]      # map, room ("": the only one)

func pic(n: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: await shot(a[2] + "/" + n + ".png")

func wall() -> Actor:
	for a in w.acts:
		if a.e.get("k") == "hollow" and not a.gone and a.room == w.room: return a
	return null

func shut(c: Vector2i) -> bool: return w.blocked(Rect2(c * 16 + Vector2i(3, 6), Vector2(10, 7)), pl)

func play() -> void:
	for q: Array in PLACES:
		var c := Vector2i.ZERO
		var n: String = q[0]
		if q[1]: n += "_" + q[1]
		await fresh()
		m.start_map(q[0])
		await wait(5)
		if m.talk.busy: await until(func() -> bool: return not m.talk.busy, 5)
		var r: Maps.Room = null
		for x: Maps.Room in w.map.rooms:
			for en in x.ents:
				if en.k == "hollow" and (q[1] == "" or x.name == q[1]): r = x; c = Vector2i(en.x, en.y)
		ok(r != null, n + ": the room is found")
		pl.p = Vector2(c * 16) + Vector2(8, 28)
		pl.face = Vector2.UP
		w.enter(r, false)
		await wait(20)
		var h := wall()
		ok(h != null and shut(c), n + ": shut like a wall")
		pl.p += Vector2(20, 14)                  # aside, so that the cracks are seen
		await wait(2)
		await pic(n + "_shut")
		pl.p -= Vector2(20, 14)
		await wait(2)
		if h == null: continue
		w.toll(pl.p, 76.0)
		await wait(2)
		ok(not h.gone and shut(c), n + ": a Toll does not open it")
		await pic(n + "_toll")
		await wait(70)
		await press("a")
		await wait(40)
		ok(not h.gone and shut(c), n + ": one blow does not open it")
		for i in 3:
			await press("a")
			await wait(10)
		await pic(n + "_break")
		await wait(70)
		ok(not is_instance_valid(h) or h.gone, n + ": the third blow opens it")
		ok(not shut(c), n + ": the way is free")
		await pic(n + "_open")
		m.start_map(q[0])
		await wait(5)
		pl.p = Vector2(c * 16) + Vector2(8, 28)
		for x: Maps.Room in w.map.rooms:
			if x.name == r.name: w.enter(x, false)
		await wait(10)
		ok(wall() == null and not shut(c), n + ": still open after coming back")
