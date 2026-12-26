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
	pl.inv = 0
	pl.lose(2)
	var a := OS.get_cmdline_user_args()
	if a.size() > 2:
		await until(func() -> bool: return (h.lost / 5) % 2 == 0)
		await shot(a[2])
	await wait(100)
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
