extends Bot
## Opens a map in the real game and takes one picture. Args after the name: PICTURE MAP [PLACE or "-" or tile "X,Y" or "all": enters every room once] [story flags, act=N, tide ...]

func play() -> void:
	var a := OS.get_cmdline_user_args().slice(2)
	fresh()
	for f in a.slice(3):
		if f.begins_with("act="): Game.s.act = int(f.substr(4)); Game.s.tide = Game.s.act < 7
		elif f == "tide": Game.s.tide = true
		elif "=" in f: Game.s.bag[f.get_slice("=", 0)] = int(f.get_slice("=", 1))      # a counter: post=2
		else: Game.put(f)
	var at: String = "" if a.size() < 3 or a[2] in ["-", "all"] else a[2]
	m.start_map(a[1], "" if "," in at else at)
	if "," in at: pl.p = Vector2(int(at.get_slice(",", 0)) * 16 + 8, int(at.get_slice(",", 1)) * 16 + 8)
	await wait(40)
	ok(w.map.id == a[1], "map is open")
	if a.size() > 2 and a[2] == "all":
		for r in w.map.rooms:
			w.enter(r, false)
			for k in r.rect.get_area():      # she stands on a free cell well inside it, or the game goes back to the old room
				var q := Vector2(r.rect.position) * 16 + Vector2(k % r.rect.size.x * 16 + 8, k / r.rect.size.x * 16 + 12)
				if Rect2(r.px()).grow(-40).has_point(q) and not w.blocked(pl.box(q)) and w.over(q) == 0:
					pl.p = q
					break
			await wait(20)
			print("room %s: %d things" % [r.name, w.awake.get(r.name, {}).size()])
			ok(w.room == r, "room %s stays" % r.name)
		return
	await shot(a[0])
