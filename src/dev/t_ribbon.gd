extends "res://src/dev/t_pack.gd"
## Ribbons: the page for them in the pack, tying on and off, what they do, and that a saved game keeps them.
## Run: python tools/g.py [--headless] --size 480x320 --time 60 -- test t_ribbon [FOLDER for pictures]. It writes the third slot of the test folder.

func ready_after() -> int:
	## ticks with A held until the Toll rings when A is let go
	await until(func() -> bool: return pl.st == "walk" and pl.cool == 0)
	await wait(20)
	Ctl.scr.a = true
	await until(func() -> bool: return pl.st == "charge", 120)
	var k := 0
	while pl.st == "charge" and pl.sn < pl.full() and k < 90: k += 1; await wait(1)
	Ctl.scr.a = false
	await wait(2)
	ok(pl.st == "ring", "let go then, the Toll rings (%s)" % pl.st)
	return k

func early(k: int) -> bool:
	## the same, but let go after k ticks: does it ring?
	await until(func() -> bool: return pl.st == "walk" and pl.cool == 0)
	await wait(20)
	Ctl.scr.a = true
	await until(func() -> bool: return pl.st == "charge", 120)
	await wait(k)
	Ctl.scr.a = false
	await wait(2)
	return pl.st == "ring"

func finds() -> void: await toggle(); await press("r"); await wait(3)

func play() -> void:
	if not ".toolchain" in OS.get_user_data_dir(): ok(false, "not in the test folder: nothing is touched"); return
	fresh()
	pk = m.pack
	Game.s.flags.started = 1
	m.start_map("test"); await wait(30)
	await finds()
	ok(pk.pages == ["pack", "save"], "without a ribbon there is no page for them")
	await toggle()
	var slow := await ready_after()
	ok(not await early(24), "without the ribbon 24 ticks are too few")
	Game.s.ribbons = ["heron", "magpie", "moss"]
	ok(not await early(24), "a ribbon in the pack does nothing")
	await finds()
	ok(pk.pages[pk.page] == "finds" and pk.rows.size() == 1 and pk.here().id == "heron", "R turns to the finds")
	ok(pk.verb() == "Tie on", "it can be tied on")
	await pic("finds")
	await press("a"); await wait(3)
	ok(Game.s.worn == ["heron"] and pk.verb() == "Take off", "A ties it on")
	await press("right"); await wait(3); await press("a"); await wait(3)
	ok(Game.s.worn == ["heron", "magpie"], "and a second")
	await press("right"); await wait(3)
	ok(pk.verb() == "", "not a third")
	await press("a"); await wait(3)
	ok(Game.s.worn == ["heron", "magpie"], "A does nothing then")
	await pic("full")
	await press("left"); await wait(3); await press("a"); await wait(3)
	ok(Game.s.worn == ["heron"] and pk.verb() == "Tie on", "A takes it off again")
	await press("r"); await wait(3)
	ok(pk.pages[pk.page] == "save" and pk.rows.size() == 4, "R again: the save page")
	await toggle()
	ok(not pk.on and m.hold == 0, "closed")
	var quick := await ready_after()
	ok(absi(quick * 2 - slow) <= 2, "Heron: the Toll is ready twice as soon (%d, before %d)" % [quick, slow])
	ok(await early(24), "24 ticks are enough now")
	ok(Game.save_in(2), "saved")
	Game.fresh(2)
	ok(Game.s.worn.is_empty() and Game.s.ribbons.is_empty(), "a new game has none")
	ok(Game.load_slot(2), "loaded")
	ok(Game.s.worn == ["heron"] and Game.s.ribbons == ["heron", "magpie", "moss"], "the saved game keeps them, and what is worn")
	m.start_map("test"); await wait(30)
	ok(await early(24), "and it still works")
	# Moss
	await until(func() -> bool: return pl.st == "walk" and pl.cool == 0)
	Game.s.max = 16; Game.s.hp = 5
	await wait(400)
	ok(Game.s.hp == 5, "without Moss she does not heal")
	Game.tie("moss")
	ok(Game.s.worn == ["heron", "moss"], "Moss tied on beside Heron")
	await wait(pl.MOSS_T - 10)
	ok(Game.s.hp == 5, "Moss: nothing yet")
	await wait(20)
	ok(Game.s.hp == 6, "a quarter of a chime after standing still for three seconds")
	await wait(pl.MOSS_T * 2)
	ok(Game.s.hp == 8, "and so on (%d)" % Game.s.hp)
	for i in 6:
		await walk("left" if i % 2 else "right", 6)
		await wait(pl.MOSS_T / 2)
	ok(Game.s.hp == 8, "whoever moves in between does not heal (%d)" % Game.s.hp)
	Game.s.hp = 15
	await wait(pl.MOSS_T * 3)
	ok(Game.s.hp == 16, "never more than all chimes (%d)" % Game.s.hp)
	Game.s.hp = 8
	await toggle(); await wait(pl.MOSS_T + 30)
	ok(Game.s.hp == 8, "not while the pack is open")
	await toggle()
	Game.tie("moss")
	await wait(pl.MOSS_T + 30)
	ok(Game.s.hp == 8, "taken off: no more healing")
	# Magpie
	Game.s.hp = 16; Game.s.brass = 0
	var at := pl.p + Vector2(0, 48)
	var o := Foes.Drop.give(w, "gold", at)
	await wait(60)                          # it has bounced and lies still
	at = o.p
	await wait(140)
	ok(not o.gone and o.p == at and Game.s.brass == 0, "without Magpie a coin stays where it fell (gone %s, moved %s, brass %d)" % [o.gone, o.p - at, Game.s.brass])
	Game.tie("heron"); Game.tie("magpie")
	ok(Game.s.worn == ["magpie"], "Magpie tied on")
	await wait(90)
	ok(not is_instance_valid(o) or o.gone, "Magpie: it flies to her")
	ok(Game.s.brass == 25, "a quarter more: 20 are 25 (%d)" % Game.s.brass)
	for i in 8: Foes.Drop.give(w, "brass", pl.p + Vector2(0, 40))
	await wait(150)
	ok(Game.s.brass == 35, "8 single ones are 10 (%d)" % (Game.s.brass - 25))
	o = Foes.Drop.give(w, "brass", pl.p + Vector2(0, 110))
	await wait(120)
	ok(is_instance_valid(o) and not o.gone, "one far away stays there")
	Game.tie("magpie")
	Foes.Drop.give(w, "gold", pl.p)
	await wait(60)
	ok(Game.s.brass == 55, "taken off: 20 are 20 again (%d)" % (Game.s.brass - 35))
	for e: String in ["", ".bak", ".new"]:
		if FileAccess.file_exists(Game.path(2) + e): DirAccess.remove_absolute(Game.path(2) + e)
