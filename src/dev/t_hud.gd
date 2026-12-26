extends Bot
## Health and brass on the screen. With an argument: saves a picture there.

func play() -> void:
	m.start_map("dev_map")
	await wait(5)
	var h := m.hud
	ok(h.visible and h.hp == 16, "shows full health")
	pl.lose(3)
	ok(h.hp == 13 and h.lost > 0, "a loss shows at once and flashes")
	await wait(60)
	ok(h.lost == 0, "the flash ends")
	Game.brass(37)
	await wait(12)
	ok(h.slide == 1.0 and h.brass > 0 and h.brass < 37, "brass slides in and counts")
	ok(h.item == "", "no slot before she has an item")
	Game.gain("item", "cob")
	ok(h.item == "cob" and h.pop > 0, "the first item shows in the slot at once")
	Game.s.keys[m.world.map.id] = 2
	pl.inv = 0
	pl.lose(2)
	var a := OS.get_cmdline_user_args()
	if a.size() > 2:
		await until(func() -> bool: return (h.lost / 5) % 2 == 0)
		await shot(a[2])
	await wait(12)
	press("l")
	await wait(4)
	ok(h.item == "cob", "with one item L changes nothing")
	Game.gain("item", "lantern")
	ok(h.item == "cob", "a second item does not push out the first")
	press("l")
	await wait(6)
	ok(Game.s.item == "lantern" and h.item == "lantern", "L takes the next one")
	press("l")
	await wait(6)
	ok(h.item == "cob", "and round again")
	await wait(60)
	ok(h.brass == 37, "the count arrives")
	await wait(200)
	ok(h.slide == 0.0, "brass goes away again")
	Game.heal(4)
	ok(h.hp == 11, "healing runs up")
	await wait(30)
	ok(h.hp == 15, "and arrives")
	pl.lose(11)
	await wait(5)
	ok(h.low() and h.beat > 0, "low health beats")
	Game.s.max = 48
	Game.s.hp = 48
	h.reset()
	await wait(3)
	ok(h.hp == 48 and h.beat == 0, "two rows, calm again")
