extends "res://src/dev/t_talk.gd"
## The pack menu. Run: python tools/g.py [--headless] --size 480x320 --time 60 -- test t_pack [FOLDER for pictures]

var pk: Pack

func cell(id: String) -> bool:              # the cursor to this cell, as a player would: rows first, then along
	for y in 12:
		if pk.rows[pk.at.y].cells.any(func(c: Dictionary) -> bool: return c.id == id): break
		await press("down"); await wait(2)
	for x in 12:
		if pk.here().id == id: return true
		await press("right"); await wait(2)
	return false

func out_cobs() -> int: return m.world.find_children("*", "", true, false).filter(func(x: Node) -> bool: return x is Cob).size()

func toggle() -> void: await press("start"); await wait(10)

func play() -> void:
	pk = m.pack
	Game.s.flags.started = 1
	m.start_map("saltry"); await wait(30)
	await toggle()
	ok(pk.on and pk.visible and m.hold == 1, "Start opens it, the world stands still")
	ok(pk.rows.is_empty() or pk.rows[0].name != "Tools", "no tools, no row of tools")
	await toggle()
	var had := [Game.s.clapper, Game.s.gear]
	Game.s.clapper = 0; Game.s.gear = []
	await toggle()
	ok(pk.rows.is_empty() and pk.para.g.size() > 0, "nothing owned: no rows, but words")
	await press("a"); await press("down"); await press("left"); await wait(3)
	ok(pk.on, "an empty pack takes keys without harm")
	await pic("empty")
	await toggle()
	Game.s.clapper = had[0]; Game.s.gear = had[1]
	ok(not pk.on and not pk.visible and m.hold == 0, "Start closes it")
	var p := pl.p
	await walk("right", 10)
	ok(pl.p != p, "the world goes on")
	Game.s.items = ["cob", "moorline", "bellows"]; Game.s.item = "moorline"
	Game.s.clapper = 2; Game.s.gear = ["clapper", "tidefork", "eelskin", "songsteel", "boots", "lantern", "coat"]
	Game.s.flags.map = 1; Game.s.flags.wool = 1
	await toggle()
	ok(pk.here().id == "moorline", "begins on the tool in hand")
	ok(pk.verb() == "" and pk.rows[0].cells.size() == 3, "three tools, this one is in hand")
	await pic("tools")
	await press("right"); await wait(2)
	ok(pk.here().id == "bellows" and pk.verb() != "", "right: the next, A takes it")
	await press("right"); await wait(2)
	ok(pk.here().id == "cob", "round to the first")
	await press("a"); await wait(4)
	ok(Game.s.item == "cob" and Game.hand() == "cob" and pk.on, "A: Cob is in hand, the menu stays")
	var all: Array = []
	for r: Dictionary in pk.rows: for c: Dictionary in r.cells: all.append(c.id)
	ok("songsteel" in all and not "clapper" in all, "only the best clapper")
	for id: String in all: ok(not Pack.about({"id": id}).is_empty() and Art.width(Pack.about({"id": id}).name) < 130, "%s has a name that fits" % id)
	ok(await cell("wool"), "down to the things")
	await pic("things")
	await press("b"); await wait(10)
	ok(not pk.on and m.hold == 0, "B closes it")
	ok(out_cobs() == 0, "that B did not send Cob out")
	await press("b"); await wait(10)
	ok(out_cobs() == 1, "the next B does (so the check above can fail)")
	await press("b"); await wait(120)
	ok(out_cobs() == 0, "Cob is back")
	await lunch()
	Game.s.act = 15; await toggle()
	ok(await cell("cob") and pk.verb() == "", "Cob is away: cannot be taken")
	await pic("away")
	await press("a"); await wait(2)
	ok(Game.hand() != "cob", "still not")
	await toggle()
	Game.s.gear.append("iron_moorline"); await toggle(); await cell("moorline")
	ok(Pack.about(pk.here()).name == "Iron Moorline", "the better one stands in its place")
	await toggle()
	await press("select"); await wait(10)
	await toggle()
	ok(not (m.plan.on and pk.on), "never over the map")
	if m.plan.on: await press("select"); await wait(10)
	ok(m.hold == 0 and not pk.on, "all shut")
	for id: String in Talk.data("items"):
		pk.para.lay(Pack.about({"id": id}).get("how", "") if Pack.about({"id": id}).get("how", "") else Pack.about({"id": id}).short)
		ok(pk.para.lines() <= 3, "%s: words fit" % id)

func lunch() -> void:
	var f: Dictionary = Game.s.flags
	f.tin = 1; Game.s.max = 64; Game.s.hp = 64; Game.s.tin = []
	await toggle()
	ok(pk.rows[1].name == "Lunch" and pk.rows[1].cells.is_empty() and pk.rows[1].room == 1, "an empty tin is there, with one place")
	await press("down"); await wait(2)
	ok(pk.at.y == 2, "the cursor passes over the empty tin")
	await pic("tin_empty")
	await toggle()
	f.tin_2 = 1; f.tin_3 = 1; Game.s.tin = ["bun", "pie", "bun"]
	await toggle()
	ok(await cell("pie") and pk.verb() == "", "at full health nothing to eat for")
	await press("a"); await wait(2)
	ok(Game.s.tin.size() == 3, "A at full health eats nothing")
	await toggle()
	Game.s.hp = 10; m.hud.reset(); await toggle()
	ok(await cell("pie") and pk.verb() == "Eat", "hurt: A eats")
	await pic("tin")
	await press("a"); await wait(20)
	ok(Game.s.hp == 26 and Game.s.tin == ["bun", "bun"], "the pie is gone, four chimes")
	ok(m.hud.hp > 10 and m.hud.hp < 26, "they fill one by one")
	await pic("tin_eats")
	await wait(60)
	ok(m.hud.hp == 26, "until all are full")
	await press("a"); await wait(4)
	ok(Game.s.hp == 30 and Game.s.tin == ["bun"], "one bun of two")
	await press("a"); await wait(4)
	ok(Game.s.hp == 34 and Game.s.tin.is_empty() and pk.on and not pk.here().is_empty(), "the last one; the cursor finds a place to stand")
	ok(pk.told.get("id", "") == "bun", "the words are still about the bun")
	await pic("tin_last")
	await press("a"); await press("down"); await wait(2)
	await toggle()
	ok(m.hold == 0, "shut")
	Game.s.hp = 64
