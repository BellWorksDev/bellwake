extends "res://src/dev/t_talk.gd"
## Dorrit's shop. Run: python tools/g.py [--headless] --size 480x320 --time 60 -- test t_shop [FOLDER for pictures]

var sh: Shop
var bx: TalkBox

func list() -> void:             # reads on until the list has the keys
	for i in 60:
		if sh.on: break
		await press("a"); await wait(3)
	await wait(10)

func row(id: String) -> void:
	for i in 12:
		if sh.goods[sh.cur].id == id: return
		await press("down"); await wait(2)

func words(s: String) -> bool: return m.talk.last.any(func(t: String) -> bool: return s in t)

func enter() -> void:
	m.start_map("saltry_shop")
	await wait(20)
	sh = m.talk.shop; bx = m.talk.box
	pl.p = Vector2(6 * 16 + 8, 6 * 16 + 14); pl.face = Vector2.UP      # in front of the counter
	await wait(3); await press("a")
	await list()

func play() -> void:
	var sd: Dictionary = Talk.data("shops")
	for id: String in sd:
		ok(not Talk.data("talk").get(sd[id].owner, {}).is_empty(), "shop %s has an owner" % id)
		for g: Dictionary in sd[id].goods:
			ok(not Shop.item(g).is_empty() and Art.width(Shop.item(g).name) <= 80, "%s has a name that fits" % g.id)
	Game.s.flags.started = 1
	Game.s.act = 8; Game.s.brass = 100; Game.s.hp = 5
	await enter()
	ok(sh.on and sh.visible and sh.goods.size() == 5, "after her words the list is open: four goods and Leave")
	ok(Snd.now == "shop" and m.hud.ask, "tune and brass")
	await wait(20); await pic("list")
	await row("bun"); await press("a"); await wait(30)
	ok(bx.opts.size() == 2 and int(Game.s.brass) == 100, "she asks before she sells")
	await pic("ask")
	await press("b"); await wait(12)
	ok(sh.on and int(Game.s.brass) == 100, "B: nothing bought, the list again")
	await press("a"); await wait(40); await press("a"); await wait(4)
	ok(int(Game.s.brass) == 94 and int(Game.s.hp) == 9, "a bun for 6 fills a chime")
	await list()
	await row("magpie"); await press("a"); await wait(40); await press("a"); await wait(30)
	ok("magpie" in Game.s.ribbons and int(Game.s.brass) == 14 and not sh.visible, "the ribbon for 80, she holds it up")
	await pic("got")
	await list()
	ok(Shop.sold(sh.goods[sh.cur]) and sh.goods[sh.cur].id == "magpie", "marked as sold")
	await pic("sold")
	await press("a"); await wait(12)
	ok(sh.on and int(Game.s.brass) == 14, "not sold twice")
	await row("dorrit_list"); await press("a"); await wait(20)
	ok(not sh.on and int(Game.s.brass) == 14 and not Game.flag("dorrit_list"), "too dear: she says so")
	await pic("poor")
	await list()
	Game.s.hp = Game.s.max
	await row("pie"); Game.s.brass = 50; await press("a"); await wait(20)
	ok(int(Game.s.brass) == 50, "no pie for whoever is full")
	await list()
	await press("b"); await wait(6)
	await out()
	ok(not sh.visible and not bx.on and m.hold == 0 and not m.hud.ask and Snd.now == "saltry", "B leaves, the world goes on")
	Game.s.act = 1
	await enter()
	ok(sh.goods.size() == 4, "no list for sale before act 8")
	await row(""); await press("a"); await wait(6); await out()
	ok(m.hold == 0, "Leave leaves")
	Game.put("tin"); Game.put("tin_2"); Game.s.brass = 100; Game.s.hp = Game.s.max
	await enter()
	await row("bun"); await press("a"); await wait(40)
	ok(bx.opts == ["In the tin", "Not now"], "full, but there is room in the tin")
	await press("a"); await wait(4)
	ok(Game.s.tin == ["bun"] and int(Game.s.brass) == 94, "the bun is in the tin")
	await list()
	Game.s.hp = 3
	await row("pie"); await press("a"); await wait(40)
	ok(bx.opts.size() == 3, "hungry: eat it, keep it or leave it")
	await pic("tin")
	await press("down"); await wait(4); await press("a"); await wait(4)
	ok(Game.s.tin == ["bun", "pie"] and int(Game.s.hp) == 3, "the pie is kept")
	await list(); await press("a"); await wait(40)
	ok(bx.opts == ["Buy it", "Not now"], "the tin is full: eaten here")
	await press("b"); await wait(12); await press("b"); await wait(6); await out()
	ok(Game.eat("pie") and int(Game.s.hp) == mini(19, Game.s.max) and Game.s.tin == ["bun"], "the pie out of the tin")
	Game.s.hp = Game.s.max
	ok(not Game.eat("bun") and Game.s.tin.size() == 1, "nothing eaten when full")
	for k: String in ["osk_taken", "osk_awake", "cave_done", "clapper_lost", "bell_hung"]: Game.put(k)
	Game.s.act = 20; Game.s.brass = 100
	await enter()
	ok(sh.on and sh.goods.size() >= 4, "after the ending the shop opens too")
	await pic("act20")
	await press("b"); await wait(6); await out()
	Game.s.act = 1
	m.talk.steps([["shop", "dorrit", 0.5]])
	await wait(14)
	ok(sh.price(sh.goods[0]) == 3 and sh.price(sh.goods[1]) == 8, "half price, rounded up")
	await press("b"); await wait(6)
	print("a missing shop, one error is right:")
	m.talk.steps([["shop", "nobody"]])
	await wait(4)
	ok(m.hold == 0, "a missing shop does nothing")
