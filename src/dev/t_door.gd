extends Bot
## doors: walk, stairs, edge, hole, shut with its talk, open= ; the right mark, the right way round. Arg: folder for pictures

func through(name: String, cell: Vector2i, key: String, to_map: String, mark: String, dir: Vector2, pic := "") -> void:
	ok(await goto(cell), name + ": way to the door")
	Ctl.scr[key] = true
	ok(await until(func(): return m.changing, 90), name + ": goes")
	Ctl.scr.erase(key)
	if pic: await wait(7); await shot(pic + "_out.png")
	ok(w.map.id != to_map, name + ": the old place is seen first")
	ok(await until(func(): return w.map.id == to_map, 60), name + ": new map")
	if pic: await wait(9); await shot(pic + "_in.png")
	ok(await until(func(): return not m.changing and pl.st == "walk", 120), name + ": she has arrived")
	ok(pl.p == w.place(mark), name + ": on the mark %s %s" % [pl.p, w.place(mark)])
	ok(pl.face == dir, name + ": looks the right way %s" % pl.face)
	ok(pl.safe == pl.p and pl.z == 0 and m.hold == 0, name + ": safe place, on the ground, nothing held")
	var at := w.map.id
	await wait(60)
	ok(w.map.id == at and not m.changing, name + ": stays there")

func play() -> void:
	fresh()
	var a := OS.get_cmdline_user_args()
	var f: String = a[2] + "/" if a.size() > 2 else ""
	m.start_map("dev_door")
	await wait(4)
	ok(pl.face == Vector2.LEFT, "start looks left")
	var hp: int = Game.s.hp
	await through("walk", Vector2i(6, 3), "up", "dev_door2", "in", Vector2.UP, f + "walk" if f else "")
	await through("walk back", Vector2i(5, 10), "down", "dev_door", "house", Vector2.DOWN)
	await through("stairs", Vector2i(10, 3), "up", "dev_door2", "steps", Vector2.UP)
	await through("stairs back", Vector2i(11, 10), "down", "dev_door", "steps", Vector2.DOWN)
	await through("edge", Vector2i(18, 5), "right", "dev_door2", "west", Vector2.RIGHT, f + "edge" if f else "")
	await through("edge back", Vector2i(1, 5), "left", "dev_door", "east", Vector2.LEFT)
	await through("hole", Vector2i(10, 8), "down", "dev_door2", "landing", Vector2.RIGHT, f + "hole" if f else "")
	ok(Game.s.hp == hp, "a drop to another place costs nothing")
	m.start_map("dev_door", "locked")
	await wait(4)
	ok(pl.face == Vector2.DOWN and pl.p == w.place("locked"), "arrives in front of the shut door")
	Ctl.scr["up"] = true
	ok(await until(func(): return m.talk.busy, 90), "pushing a shut door: its talk")
	Ctl.scr.erase("up")
	ok(not m.changing and w.map.id == "dev_door", "a shut door leads nowhere")
	for i in 20:
		if not m.talk.busy: break
		await press("a")
		await wait(10)
	ok(not m.talk.busy, "talk ends")
	pl.face = Vector2.UP
	await press("a")
	ok(await until(func(): return m.talk.busy, 30), "A at a shut door: its talk")
	for i in 20:
		if not m.talk.busy: break
		await press("a")
		await wait(10)
	Game.put("door_key")
	await wait(4)
	await through("opened", Vector2i(14, 3), "up", "dev_door2", "in", Vector2.UP)
	# pictures that other things can wear: an opening for a fall, the root gate for a gate
	m.start_map("dev_door")
	await wait(4)
	var g: Actor
	for x in w.acts:
		if x.e.get("k") == "fall" and x.e.has("look"): ok(x.sheet == "hollow_root" and x.z_index == -1, "a fall with look= has a picture on the ground")
		if x.e.get("id") == "roots": g = x
	ok(g and g.solid and g.sheet == "root_gate" and g.an == "shut", "the root gate stands shut")
	Game.put("root_key")
	await wait(12)
	ok(g.an == "opening", "it opens")
	await wait(50)
	ok(g.an == "open" and not g.solid, "and is open")
