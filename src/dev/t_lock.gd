extends "res://src/dev/t_ring.gd"
## Rootbell's locks and keys on the real map: small keys for the two small locks, the great key for the root door, the chests they lie in,
## the count in the corner, saving, and another place's keys.
## Run: python tools/g.py [--headless] --size 480x320 --time 200 -- test t_lock [FOLDER for pictures, only in a window]

func by(id: String) -> Actor: return thing("id", id)

func pic(n: String) -> void:
	## safe from foes means blinking: not in a picture
	pl.inv = 0
	await wait(2)
	await super(n)
	pl.inv = 1 << 30

func hush() -> void:
	## read whatever is said to its end
	for i in 60:
		if not m.talk.busy: break
		await press("a")
		await wait(8)
	await wait(10)

func below(r: String, x: int, y: int) -> void:
	## under the middle of a two cells wide thing at x,y, face up
	await at(r, x, y)
	pl.p.x += 8
	pl.face = Vector2.UP
	await wait(2)

func through(l: Actor) -> bool:
	## walk up through it; true when she has come out behind it
	var y := l.p.y
	await press("up", 60)
	await wait(50)
	return pl.p.y < y - 16

func chest(r: String, id: String, x: int, y: int) -> void:
	await at(r, x, y + 1)
	pl.face = Vector2.UP
	await wait(2)
	await press("a")
	await wait(40)
	ok(m.talk.busy and pl.visible, "she is seen while she holds up what was in %s" % id)
	await pic("got_" + id)
	await hush()
	var c := by(id)
	ok(c != null and c.opened and c.an == "open", "%s is open" % id)

func again() -> void:
	## save, forget everything, load, come back
	ok(Game.save(), "saved")
	Game.fresh(9)
	ok(Game.load_slot(9), "loaded")
	m.start_map("rootbell")
	await wait(10)
	pl.inv = 1 << 30

func play() -> void:
	await begin()
	ok(Game.den == "rootbell" and Game.keys() == 0, "no keys at first")
	await below("hall", 29, 2)
	var l := by("line_lock")
	ok(l is Props.Lock and l.solid and l.an == "lock", "the small lock is shut")
	if not l: return
	ok(not await through(l) and l.solid, "no key: it stays shut, she stays below")
	await below("hall", 29, 2)
	await press("a")
	await wait(20)
	ok(m.talk.busy, "and the button says what is missing")
	await pic("locked")
	await hush()
	await chest("twist", "key_a", 3, 9)
	ok(Game.keys() == 1, "one key, %d" % Game.keys())
	await chest("fern", "key_b", 8, 2)
	ok(Game.keys() == 2, "two keys, %d" % Game.keys())
	Game.den = "elsewhere"
	ok(Game.keys() == 0 and not Game.use_key(), "they count for nothing in another place")
	Game.den = "rootbell"
	await below("hall", 9, 2)
	var b := by("boss_lock")
	ok(b is Props.Lock and b.solid and b.an == "boss", "the great lock is shut")
	ok(not await through(b) and Game.keys() == 2, "small keys do not open it and are not lost")
	await pic("boss_shut")
	await below("hall", 29, 2)
	l = by("line_lock")
	await press("up", 40)
	ok(Game.keys() == 1, "leaning against the small lock spends one key, %d left" % Game.keys())
	await pic("turning")
	await wait(40)
	ok(l.opened and not l.solid and l.an == "way", "and it opens")
	await pic("small_open")
	ok(await through(l), "she walks through")
	await again()
	ok(Game.keys() == 1, "after loading: one key left, %d" % Game.keys())
	await below("hall", 29, 2)
	l = by("line_lock")
	ok(l.opened and not l.solid and l.an == "way", "after loading: the lock is still open")
	await at("twist", 3, 10)
	ok(by("key_a").opened, "after loading: the key's chest is empty")
	await below("great", 9, 2)
	l = by("great_lock")
	ok(l is Props.Lock and l.solid, "the second small lock is shut")
	await press("a")
	await wait(50)
	ok(l.opened and Game.keys() == 0, "the use button opens it with the other key")
	await below("great", 9, 10)
	await press("a")
	await wait(40)
	await pic("got_great")
	await hush()
	ok(Game.here("bosskey") and by("great_chest").opened, "the great key")
	Game.den = "elsewhere"
	ok(not Game.here("bosskey"), "it counts only here")
	Game.den = "rootbell"
	await again()
	ok(Game.here("bosskey"), "after loading: she still has it")
	await below("hall", 9, 2)
	b = by("boss_lock")
	await press("up", 40)
	await pic("boss_turning")
	await wait(40)
	ok(b.opened and b.an == "bossway" and Game.here("bosskey"), "the root door opens and she keeps the key")
	await pic("boss_open")
	ok(await through(b), "she walks through")
	await below("hall", 9, 2)
	ok(by("boss_lock").opened, "come back: still open")
