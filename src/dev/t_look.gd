extends Bot
## Opens a map in the real game and takes one picture. Args after the name: PICTURE MAP [PLACE or "-" or tile "X,Y"] [story flags, act=N, tide ...]

func play() -> void:
	var a := OS.get_cmdline_user_args().slice(2)
	fresh()
	for f in a.slice(3):
		if f.begins_with("act="): Game.s.act = int(f.substr(4)); Game.s.tide = Game.s.act < 7
		elif f == "tide": Game.s.tide = true
		else: Game.put(f)
	var at: String = "" if a.size() < 3 or a[2] == "-" else a[2]
	m.start_map(a[1], "" if "," in at else at)
	if "," in at: pl.p = Vector2(int(at.get_slice(",", 0)) * 16 + 8, int(at.get_slice(",", 1)) * 16 + 8)
	await wait(40)
	ok(w.map.id == a[1], "map is open")
	await shot(a[0])
