extends Bot
## Opens a map in the real game and takes one picture. Args after the name: PICTURE MAP [PLACE or "-"] [story flags, act=N, tide ...]

func play() -> void:
	var a := OS.get_cmdline_user_args().slice(2)
	fresh()
	for f in a.slice(3):
		if f.begins_with("act="): Game.s.act = int(f.substr(4))
		elif f == "tide": Game.s.tide = true
		else: Game.put(f)
	m.start_map(a[1], "" if a.size() < 3 or a[2] == "-" else a[2])
	await wait(40)
	ok(w.map.id == a[1], "map is open")
	await shot(a[0])
