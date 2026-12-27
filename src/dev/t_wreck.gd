extends Bot
## The wreck of the Ismere: in from the Strand, all rooms at both leans, out again. Rooms are 20x12 cells.
## Run: python tools/g.py [--headless] --size 480x320 --time 90 -- test t_wreck [FOLDER for pictures]
## The door on the Strand is still a // line in the map, so the way in is called here the way that door would.

const PASSAGE := Vector2i(20, 12)
const STEERING := Vector2i(20, 0)
const CHART := Vector2i(40, 0)
const GALLEY := Vector2i(40, 12)

func pic(n: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: await shot(a[2] + "/" + n + ".png")

func calm() -> void:
	## taps through whatever is being said and waits for the room to stop sliding
	for i in 300:
		if not m.talk.busy and pl.st != "hold" and w.sl == 0 and not m.changing: return
		if m.talk.busy: await press("a", 2)
		await wait(10)

func to(c: Vector2i, what: String) -> bool:
	var r := false
	for i in 6:
		await calm()
		r = await goto(c, 700)
		if r: break
	ok(r, what)
	if not r: print("  stands at ", pl.p / 16.0, " state ", pl.st, " hp ", Game.s.hp, " way ", way(c).size(), " open ", open(c), " room ", w.room.name)
	await calm()
	return r

func play() -> void:
	fresh()
	Game.s.act = 7
	Game.s.tide = false
	m.start_map("strand", "wreck")
	await wait(20)
	ok(w.map.id == "strand", "on the beach before the wreck")
	await pic("beach")
	m.go("wreck", "out", "hole", Vector2.UP)
	await until(func() -> bool: return not m.changing, 300)
	await wait(10)
	ok(w.map.id == "wreck", "in the wreck")
	await calm()
	await pic("gangway")
	ok(await goto(PASSAGE + Vector2i(18, 5)) == false, "the ship not leaning: water before the east door")
	await to(PASSAGE + Vector2i(9, 4), "into the passage")
	await pic("passage")
	await to(STEERING + Vector2i(9, 4), "into the steering room")
	await turn("up")
	ok(Game.flag("hull_lean"), "the wheel turns the lean over")
	await pic("steering")
	await to(PASSAGE + Vector2i(9, 4), "back into the passage")      # a room's water turns when she comes in: one room at a time
	await to(PASSAGE + Vector2i(18, 5), "leaning: over to the east door")
	await pic("passage_lean")
	await to(GALLEY + Vector2i(1, 5), "through the east door")
	await to(GALLEY + Vector2i(7, 7), "into the galley")
	ok(way(GALLEY + Vector2i(16, 6)).is_empty(), "leaning: water before the key")
	await turn("down")
	ok(Game.flag("hull_hatch"), "the lever in the galley opens the gate")
	await pic("galley")
	await to(CHART + Vector2i(9, 9), "north into the chart room")
	await to(CHART + Vector2i(9, 4), "through the gate")
	await pic("chart")
	await to(STEERING + Vector2i(9, 4), "west to the steering room")
	await turn("up")
	ok(not Game.flag("hull_lean"), "the wheel turns it back")
	await to(CHART + Vector2i(9, 9), "into the chart room and through the gate")
	await to(GALLEY + Vector2i(9, 1), "south to the galley")
	await to(GALLEY + Vector2i(16, 6), "round through the chart room to the key")
	await turn("up")
	ok(Game.s.keys.get("wreck", 0) == 1, "the key")
	print("  keys: ", Game.s.keys)
	await to(PASSAGE + Vector2i(9, 4), "back to the passage")
	await to(Vector2i(9, 21), "back to the gangway")
	Ctl.scr.down = true
	await until(func() -> bool: return m.changing, 200)
	Ctl.scr.down = false
	await until(func() -> bool: return not m.changing, 300)
	await wait(20)
	ok(w.map.id == "strand", "out again on the beach")
	ok(pl.st == "walk" and open(Vector2i(56, 27)), "she stands on firm ground (deep water lies south of the strip)")
	await pic("out")
	for y in range(24, 30):
		var s := ""
		for x in range(44, 72): s += "." if open(Vector2i(x, y)) else "#"
		print("  row ", y, " from 44: ", s)
	await to(Vector2i(54, 27), "she can walk on along the hull")

func turn(d: String) -> void:
	## turn to it, use it, tap through what is said
	await calm()
	await walk(d, 3)
	await press("a", 2)
	await wait(20)
	await calm()
