extends Bot
## getting things: every kind, held up over her head; giving a keepsake back; the clapper scene of the Sea Cave

var dir := ""

func scene(st: Array) -> void:
	Talk.data("scenes")["zz"] = {"steps": st}
	m.talk.play_scene("zz")

func through(pic := "") -> void:
	## read on with A until the scene is over
	if pic and dir:
		await wait(80)
		await shot("%s/%s.png" % [dir, pic])
	while m.talk.busy: await press("a", 2); await wait(2)

func play() -> void:
	if OS.get_cmdline_user_args().size() > 2: dir = OS.get_cmdline_user_args()[2]
	Game.s.gear.clear()
	m.start_map("test")
	await wait(5)
	await press("a", 2)
	ok(not m.talk.busy, "free to move")
	ok(pl.st != "swing" and pl.st != "charge", "no clapper, no swing: %s busy %s" % [pl.st, m.talk.busy])
	m.start_map("sea_cave", "clapper_spot")
	await wait(5)
	await through()
	Game.s.gear.clear()
	m.talk.play_scene("cave_clapper")
	var seen := false
	while m.talk.busy:
		if m.talk.stage.held and not seen:
			seen = true
			ok(pl.an == "up", "she holds it up: %s" % pl.an)
			await wait(60)
			if dir: await shot(dir + "/clapper.png")
		await press("a", 2); await wait(2)
	ok(seen and Game.gear("clapper") and Game.flag("met_cob"), "clapper got in the scene")
	ok(m.talk.stage.held == null, "nothing in her hand afterwards")
	await wait(5)
	await press("a", 2)
	ok(pl.st == "swing", "now A swings: %s" % pl.st)
	await wait(60)
	var b := int(Game.s.brass)
	scene([["give", "brass", 40]])
	await through()
	ok(int(Game.s.brass) == b + 40, "brass")
	for k in 4:
		Game.s.hp = 3
		scene([["give", "shard", "t%d" % k]])
		await through("shard" if k == 1 else ("chime" if k == 3 else ""))
		if k < 3: ok(int(Game.s.shards) == k + 1 and int(Game.s.max) == 16 and int(Game.s.hp) == 3, "shard %d" % (k + 1))
	ok(int(Game.s.max) == 20 and int(Game.s.hp) == 20, "four shards: a chime more, all full")
	scene([["give", "shard", "t0"]])
	await through()
	ok(int(Game.s.shards) == 4, "the same shard never counts twice")
	scene([["give", "thing", "map"], ["give", "ribbon", "wren"], ["give", "item", "cob"], ["give", "keep", "shoe"]])
	await through("map")
	ok(Game.when("map ribbon:wren item:cob keep:shoe !given:shoe"), "thing, ribbon, item, keepsake")
	ok(Game.s.item == "cob", "the first item is in her hand")
	scene([["return", "shoe"]])
	await wait(30)
	ok(m.talk.stage.held != null, "keepsake is shown")
	if dir: await shot(dir + "/back.png")
	await through()
	ok(Game.when("given:shoe given=1") and m.talk.stage.held == null, "given back")
	# skipped: she still has it
	scene([["wait", 200], ["give", "gear", "songsteel"], ["give", "shard", "t9"]])
	m.talk.skip = true
	await through()
	ok(Game.gear("songsteel") and int(Game.s.clapper) == 2 and Game.flag("shard_t9"), "skipping loses nothing")
	# every id the texts give has a text of its own
	var it: Dictionary = Talk.data("items")
	for l: Array in [["thing", ["wool", "down", "map", "key_galeworks", "ismere_log"]], ["gear", ["clapper", "tidefork"]], ["keep", ["shoe"]]]:
		for id: String in l[1]: ok(it.has(id) and it[id].get("get", "") != "", "text and picture: %s %s" % [id, Stage.icon(l[0], id)])
