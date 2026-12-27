extends "res://src/dev/t_talk.gd"
## Saving, loading, a new game from the pack. Run: python tools/g.py [--headless] --size 480x320 --time 60 -- test t_save [FOLDER for pictures]
## It clears the three slots of the test folder (tools/g.py keeps the tests away from real saves). With the word "keep" the last game
## stays there, so a normal start afterwards must go on with it.

func wipe() -> void:
	for i in Game.SLOTS:
		for e: String in ["", ".bak", ".new"]:
			if FileAccess.file_exists(Game.path(i) + e): DirAccess.remove_absolute(Game.path(i) + e)

func to_page() -> void:
	await press("start"); await wait(10)
	await press("r"); await wait(3)

func tap(l: Array) -> void:
	for a: String in l: await press(a); await wait(4)

func play() -> void:
	if not "appdata" in OS.get_user_data_dir().replace(".toolchain/appdata", "appdata").to_lower() or not ".toolchain" in OS.get_user_data_dir():
		ok(false, "not in the test folder: nothing is touched"); return
	wipe()
	var pk := m.pack
	Game.fresh(0)
	ok(Game.newest() == -1, "no saved game")
	Game.s.flags.started = 1
	Game.s.items = ["cob"]; Game.s.item = "cob"; Game.s.gear.append("clapper")
	Game.s.brass = 41; Game.s.hp = 9; Game.s.max = 20; Game.s.bag.wool = 2; Game.s.tin = ["bun"]; Game.s.mem["x/y"] = 3
	Game.s.time = 3600 * 83
	m.start_map("saltry"); await wait(30)
	var came := m.world.came
	var t0: int = Game.s.time
	ok(t0 > 3600 * 83, "time played is counted")
	await to_page()
	ok(pk.on and pk.PAGES[pk.page] == "save" and pk.rows.size() == 4 and pk.at.y == 0, "R turns to the save page: three slots and a new game")
	ok(pk.verb() == "Save", "an empty slot: save")
	await pic("save_empty")
	await tap(["a"])
	ok(Game.newest() == 0 and Game.peek(0).brass == 41 and pk.mine(0), "saved in the first slot")
	await pic("saved")
	await tap(["down", "a"])
	ok(Game.slot == 1 and not Game.peek(1).is_empty(), "and in the second; the game goes on there")
	Game.s.brass = 5
	await tap(["up", "a"])
	ok(pk.ask.get("what", "") == "slot", "a full slot asks what to do")
	await pic("ask")
	await tap(["a"])
	ok(pk.ask.get("what", "") == "over", "writing over another game asks again")
	await tap(["a"])
	ok(pk.ask.is_empty() and Game.peek(0).brass == 41, "No is where the cursor begins: nothing written")
	await tap(["a", "b"])
	ok(pk.on and pk.ask.is_empty(), "B leaves the question, not the pack")
	Game.s.time = 0; Game.s.mem.clear(); Game.s.tin = []
	await tap(["a", "right", "a"])
	ok(pk.ask.get("what", "") == "load", "loading asks too")
	await tap(["right", "a"])
	ok(await until(func() -> bool: return not pk.on and not m.changing and Game.s.brass == 41), "loaded")
	await wait(40)
	ok(m.hold == 0 and Game.slot == 0, "the world runs, slot 1 is in use (hold %d)" % m.hold)
	ok(m.world.map.id == "saltry" and m.world.pl.p.distance_to(came) < 2.0, "same place, same spot")
	ok(Game.s.hp == 9 and Game.s.max == 20 and Game.s.items == ["cob"] and Game.s.tin == ["bun"] and Game.s.time >= t0, "same things, chimes and time")
	ok(Game.s.mem["x/y"] is int and Game.s.bag.wool is int and Game.s.mem["x/y"] == 3, "whole numbers stay whole")
	await to_page()
	await tap(["up", "a", "right", "a"])
	ok(await until(func() -> bool: return not pk.on and not m.changing and Game.s.brass == 0), "a new game begins")
	ok(Game.slot == 2 and m.world.map.id == "saltry_workshop" and Game.peek(0).brass == 41, "in the empty slot; the saved ones are still there")
	ok(m.talk.busy, "with the story")
	if not "keep" in OS.get_cmdline_user_args(): wipe()
