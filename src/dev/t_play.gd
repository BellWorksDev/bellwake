extends Bot
## Plays one scene on a map, pressing A, and says how it ended. Args after the name: DIR (or "-": no pictures) MAP PLACE SCENE [story flags, act=N, tide]
## A picture every 90 ticks.

func play() -> void:
	var a := OS.get_cmdline_user_args().slice(2)
	fresh()
	for f in a.slice(4):
		if f.begins_with("act="): Game.s.act = int(f.substr(4))
		elif f == "tide": Game.s.tide = true
		else: Game.put(f)
	m.start_map(a[1], a[2])
	await wait(10)
	m.talk.play_scene(a[3])
	var n := 0
	while m.talk.busy and n < 9000:
		if n % 48 == 0: await press("a", 2)
		else: await wait(2)
		await wait(4)
		n += 6
		if a[0] != "-" and n % 90 == 0: await shot("%s/%05d.png" % [a[0], n])
	ok(not m.talk.busy, "%s is over after %d ticks" % [a[3], n])
	await wait(5)
	ok(m.hold == 0 and m.world.pl.st == "walk" and m.world.pl.visible, "Nell can walk again, on %s at %s" % [m.world.map.id, m.world.pl.p])
	ok(float(m.post.get_shader_parameter("fade")) == 0.0, "the picture is not dark")
