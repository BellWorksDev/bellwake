extends Bot
## a new game and the scene runner: the prologue read through, which leads to `start` in the workshop; then both again, skipped
## with a folder: a picture every 90 ticks

func read(id: String, most: int) -> int:
	## presses A until the map is `id` and nothing runs any more; gives the ticks it took
	var n := 0
	var dir: String = OS.get_cmdline_user_args()[2] if OS.get_cmdline_user_args().size() > 2 else ""
	while n < most and (m.talk.busy or m.world.map.id != id or not Game.when("started")):
		if n % 48 == 0: await press("a", 2)
		else: await wait(2)
		await wait(6)
		n += 8
		if dir and n % 88 == 0: await shot("%s/%04d.png" % [dir, n])
	return n

func play() -> void:
	var tk := m.talk
	m.new_game()      # what a normal start does
	ok(float(m.post.get_shader_parameter("fade")) == 1.0, "a new game begins black")
	await wait(3)
	ok(tk.busy > 0 and tk.scene, "prologue runs")
	var n := await read("saltry_workshop", 14000)
	ok(not tk.busy and m.world.map.id == "saltry_workshop", "prologue and start end in the workshop (%d ticks)" % n)
	ok(Game.when("started"), "flag 'started' is set")
	after()
	var there := m.world.pl.p
	ok(there.distance_to(m.world.place("start")) < 40 or there.distance_to(m.world.place("shop_nell")) < 40, "Nell stands by the counter: %s" % there)
	await wait(30)
	ok(not tk.busy, "start does not come again")
	Game.s.flags.erase("started")
	Game.s.mem.clear()
	tk.play_scene("prologue")
	await wait(3)
	tk.skip = true
	await until(func(): return not tk.busy or m.world.map.id == "saltry_workshop", 600)
	await wait(2)
	tk.skip = true
	await until(func(): return not tk.busy, 600)
	ok(Game.when("started"), "skipped: the flag is set all the same")
	after()
	ok(m.world.pl.p.distance_to(there) < 1, "skipped: she stands at the same place %s" % m.world.pl.p)

func after() -> void:
	ok(m.hold == 0 and m.world.pl.st == "walk" and m.world.pl.visible, "Nell can walk again")
	ok(float(m.post.get_shader_parameter("fade")) == 0.0, "the picture is not dark")
