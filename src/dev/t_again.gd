extends Bot
## A real second start: what t_save (word "keep") left in the slots is loaded as the game itself does it at the start.
## Run after it: python tools/g.py --headless --size 480x320 --time 30 -- test t_again

func play() -> void:
	var k := Game.newest()
	m.begin()
	ok(k >= 0 and Game.slot == k and m.world != null and not m.talk.busy, "the last saved game goes on (slot %d)" % (k + 1))
	await wait(40)
	ok(m.world.map.id == "saltry" and Game.s.hp == 9 and Game.s.items == ["cob"] and Game.s.tin.size() <= 1, "place and things are there")
	ok(m.hold == 0 and float(m.post.get_shader_parameter("fade")) == 0.0, "the picture is up, the world runs")
	ok(absf(m.world.pl.p.x - Game.s.at[0]) < 2 and absf(m.world.pl.p.y - Game.s.at[1]) < 2, "at the same spot")
	for i in Game.SLOTS:
		for e: String in ["", ".bak"]:
			if FileAccess.file_exists(Game.path(i) + e) and ".toolchain" in OS.get_user_data_dir(): DirAccess.remove_absolute(Game.path(i) + e)
