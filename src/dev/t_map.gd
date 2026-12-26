extends Bot
## The map format: parts, tiles by name, names, conditions, signals, memory. Run: python tools/g.py --headless -- test t_map

func act(k: String) -> Actor:
	for a in w.acts:
		if a.id == "dev_map/" + k and not a.gone: return a
	return null

func press_down(a: Actor, v: bool) -> void:
	## as if weight lay on the plate: an empty one comes up again by itself unless time is left
	a.send(v)
	a.left = 9999 if v else 0

func cond() -> void:
	var s := {"act": 3, "brass": 40, "shards": 0, "clapper": 1, "given": [], "flags": {}, "tide": true}
	s.merge(Game.s)
	var sig := {"@lit": 2, "clear": 1}
	for c: Array in [["", 1], ["never", 0], ["act>=3", 1], ["act>3", 0], ["act=3 brass<50", 1], ["act<3 | brass>=40", 1], ["nosuchflag", 0], ["!nosuchflag", 1],
			["tide:high", 1], ["tide:low", 0], ["@lit", 1], ["@lit>=3", 0], ["@lit>=2 clear", 1], ["@dark", 0], ["!@dark", 1], ["feathers>=1", 0], ["feathers=0", 1]]:
		ok(Cond.ok(c[0], s, sig) == bool(c[1]), "condition '%s' is %s" % [c[0], bool(c[1])])

func play() -> void:
	m.start_map("dev_map")
	await wait(2)
	cond()
	var g := w.grid
	ok(w.map.rooms.size() == 2 and w.map.by.has("yard"), "the part's room is there")
	ok(w.map.by.yard.o.title == "Second part" and w.map.by.hall.o.title == "Test ground", "each file's options go to its own rooms")
	ok(w.map.by.yard.o.music == "none", "a part takes over what it does not say")
	ok(g.ground(8, 2) == "moor" and g.deco(8, 2) == "stones" and g.flag(8, 2, Grid.F_SOLID) and g.flag(8, 2, Grid.F_NOFOE), "tile by name")
	ok(g.ground(5, 9) == "moor" and g.deco(5, 9) != "stones", "on= takes another legend tile")
	ok(g.ground(14, 2) == "sand", "a thing with its own ground")
	ok(pl.p == Vector2(3 * 16 + 8, 2 * 16 + 13), "start")
	# names
	ok(w.place("porch") == Vector2(28 * 16 + 8, 3 * 16 + 13) and w.place_dir("porch") == "r", "a mark of the part, with its direction")
	ok(w.place("way") == Vector2(9 * 16 + 8, 9 * 16 + 13) and w.place_dir("way") == "u", "at a door: one cell before it, facing away")
	ok(w.find("arm").k == "lever" and w.find("nothing").is_empty(), "find by id")
	# clear, if=, keep=
	ok(act("crab") != null and act("prize") == null, "no chest while a foe lives")
	act("crab").gone = true
	await wait(3)
	ok(act("prize") != null, "beaten: the chest is there")
	# signals
	var ps: Array[Actor] = []
	for a in w.acts:
		if a.e.get("k", "") == "plate": ps.append(a)
	ok(ps.size() == 2 and ps[0].id == "dev_map/plate@9,4", "two plates, known by their cells")
	press_down(ps[0], true)
	await wait(2)
	ok(not act("both_gate").opened, "one plate is not enough")
	press_down(ps[1], true)
	await wait(2)
	ok(act("both_gate").opened, "both plates open it")
	press_down(ps[0], false)
	await wait(2)
	ok(not act("both_gate").opened, "and it shuts again")
	press_down(ps[0], true)
	act("arm").send(true)
	await wait(2)
	ok(act("lever_gate").opened and Game.when("hall_lever"), "a flag without @ is saved")
	act("arm").send(false)
	await wait(2)
	ok(act("lever_gate").opened and not Game.when("hall_lever"), "keep=1 stays open when the flag goes")
	act("fire").send(true)
	await wait(5)
	ok(act("note") != null, "if= brings a thing in while the signal is on")
	await wait(32)
	ok(act("note") == null and not act("fire").on, "time= turns it off, and the thing goes")
	# away and back
	ok(await goto(Vector2i(18, 6)), "to the opening")
	await walk("right", 60)
	await until(func() -> bool: return w.room.name == "yard" and w.sl == 0)
	ok(w.room.name == "yard" and act("arm") == null and act("both_gate") == null, "over the edge into the part; the first room sleeps")
	await walk("left", 60)
	await until(func() -> bool: return w.room.name == "hall" and w.sl == 0)
	ok(act("both_gate") != null and not act("both_gate").opened, "room signals are forgotten")
	ok(act("lever_gate").opened, "what was kept is still open")
	ok(act("prize") != null and act("crab") != null, "the foe is back, the chest stays")
	# a save keeps it
	Game.save()
	Game.s.mem.clear()
	ok(Game.load_slot(9) and Game.s.mem.has("dev_map/lever_gate/open"), "the save remembers it")
	m.start_map("dev_map", "way")
	await wait(2)
	ok(pl.p.distance_to(w.place("way")) < 1 and pl.face == Vector2.UP, "arriving at a door")
	ok(Game.changed.get_connections().filter(func(c: Dictionary) -> bool: return c.callable.get_method() == "_stale").size() == 1, "the old world lets go")
