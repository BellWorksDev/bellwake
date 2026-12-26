extends Bot
## The engine: walking, walls, corners, the clapper, the Toll, falling, rooms, tide. Args after the name: a folder for pictures.

func play() -> void:
	var a := OS.get_cmdline_user_args()
	var dir := a[2] if a.size() > 2 else ""
	fresh()
	m.start_map("test")
	var p0 := pl.p
	await walk("right", 30)
	ok(absf(pl.p.x - p0.x - 42) < 2 and pl.p.y == p0.y, "walks right 42 px, got %s" % (pl.p - p0))
	ok(pl.an == "idle_r", "faces right: " + pl.an)
	ok(await goto(Vector2i(13, 3)), "finds the way to 13,3")
	await walk("up", 90)
	ok(w.grid.wall(int(pl.p.x / 16), int((pl.p.y - 7.5) / 16)) and not w.blocked(pl.box()), "a wall stops her at %s" % pl.p)
	ok(pl.an == "push_u" or pl.an == "idle_u", "pushes: " + pl.an)
	var bell: Props.Bell = w.acts.filter(func(x: Actor) -> bool: return x is Props.Bell)[0]
	ok(await goto(Vector2i(19, 8)), "finds the way to the bell")
	await walk("right", 40)
	ok(pl.p.x < bell.p.x - bell.hw and bell.rung == 0, "the bell is solid, she stands at %s" % pl.p)
	Snd.last.clear()
	Ctl.scr.a = true
	await wait(5)
	if dir: await shot(dir + "/swing.png")
	Ctl.scr.a = false
	await wait(18)
	ok(bell.rung == 1 and "toll_big" in Snd.last, "the clapper rings the bell: %s" % [Snd.last])
	if dir: await shot(dir + "/bell.png")
	await wait(100)
	ok(await goto(Vector2i(18, 8)), "steps back")
	Ctl.scr.a = true
	await wait(70)
	if dir: await shot(dir + "/charge.png")
	Ctl.scr.a = false
	await wait(8)
	ok(pl.st == "ring" and pl.an.begins_with("ring"), "she holds the ring pose: %s %s" % [pl.st, pl.an])
	await wait(25)
	ok(bell.rung == 2, "a Toll rings it from afar (%d)" % bell.rung)
	await wait(100)
	var x0 := pl.p.x
	await press("left", 2)
	Ctl.scr.left = true
	await press("r", 1)
	await wait(6)
	ok(pl.z == 0 and pl.st == "hop", "the dash stays on the ground, z %.1f" % pl.z)
	Ctl.scr.left = false
	await wait(20)
	ok(x0 - pl.p.x > 32 and x0 - pl.p.x < 42, "and carries her %.1f px" % (x0 - pl.p.x))
	ok(await goto(Vector2i(24, 12)), "goes to the pond")
	var hp: int = Game.s.hp
	await walk("down", 40)
	ok(pl.st == "sink" or Game.s.hp < hp, "deep water swallows her: %s" % pl.st)
	await wait(60)
	ok(pl.st == "walk" and Game.s.hp == hp - 2 and w.over(pl.p) == 0, "and she is back on land, health %d" % Game.s.hp)
	ok(await goto(Vector2i(38, 8)), "goes to the right edge")
	Ctl.scr.right = true
	ok(await until(func() -> bool: return w.room.name == "b", 200), "walks into room b")
	if dir:
		await wait(14)
		await shot(dir + "/slide.png")
	Ctl.scr.right = false
	await until(func() -> bool: return w.sl == 0)
	await wait(2)
	ok(w.bounds.has_point(pl.p) and not w.awake.has("a"), "room a is asleep, she is at %s" % pl.p)
	if dir: await shot(dir + "/roomb.png")
	for z: Array in [[1920, 1080, 320, 180], [2400, 1080, 400, 180], [1280, 800, 256, 160], [960, 540, 320, 180], [800, 1280, 267, 427]]:
		var f := Main.fit_view(Vector2i(z[0], z[1]))
		ok(f[1] == Vector2i(z[2], z[3]), "view for %dx%d is %s" % [z[0], z[1], f[1]])
