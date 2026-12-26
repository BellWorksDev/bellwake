extends Bot
## The talk box: people, choices, portraits of both sizes, hushed people. Run: python tools/g.py --headless -- test t_talk [FOLDER for pictures]

func who(k: String) -> Actor:
	for a in w.acts:
		if a.e.get("k") == "npc" and a.e.a == k: return a
	return null

func to(k: String) -> Actor:
	var a := who(k)
	pl.p = a.p + Vector2(0, 14); pl.face = Vector2.UP
	await wait(3)
	await press("a")
	return a

func out() -> void:            # reads to the end
	for i in 40:
		if not m.talk.busy: return
		await press("a"); await wait(3)

func pic(n: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: await shot(a[2] + "/" + n + ".png")

func play() -> void:
	var tk := m.talk
	var bx := tk.box
	Game.s.act = 3
	m.start_map("dev_town")
	await wait(3)
	# every string of the game fits
	var bad := 0
	var all := 0
	for f in ["talk", "scenes"]:
		for t: String in _strings(Talk.data(f)):
			bx.lay(t); all += 1
			for q in bx.g: if q.x + q.w - 1 > TalkBox.ROOM: bad += 1; break
			if bx.lines() > 3: bad += 1; print("too long: ", t)
	ok(bad == 0 and all > 500, "%d boxes fit 3 lines" % all)
	var pim: Actor = await to("pim")
	ok(tk.busy == 1 and m.hold == 1 and bx.on, "A in front of Pim opens the box, the world stands still")
	ok(bx.who.portrait == "p_pim" and bx.pr.size == Vector2(Art.S.p_pim.w, Art.S.p_pim.h), "portrait in the size of its sheet")
	ok(pim.an == "idle_d", "he turns to her")
	await wait(4)
	ok(not bx.full() and bx.n > 0, "letters come one after another")
	await press("a")
	ok(bx.full() and tk.last.size() == 1, "A shows the rest at once")
	await wait(2); await pic("say48")
	clear("Pim")
	for i in 20:
		if bx.opts.size() and bx.open_t > 2: break
		await press("a"); await wait(4)
	ok(bx.opts.size() == 2, "a choice of two")
	await press("down"); await wait(2)
	ok(bx.cur == 1, "down moves the cursor")
	await press("up"); await wait(2)
	await pic("ask")
	await press("a"); await wait(2)
	await out()
	ok(Game.flag("pim_map"), "the first answer sets its flag")
	ok(m.hold == 0 and tk.busy == 0 and not bx.on and pl.st != "swing", "afterwards the world goes on and nothing is swung")
	var k := tk.last.size()
	await to("osk"); await wait(6)
	ok(bx.who.portrait == "p_osk" and bx.pr.size == Vector2(64, 64), "portrait of 64")
	clear("Osk")
	bx.n = bx.g.size() - 1
	await wait(3); await pic("say64")
	await out()
	ok(tk.last.size() > k, "Osk said something")
	Game.put("osk_taken"); await wait(2)
	var o := who("osk")
	ok(o.spr.material == Art.grey_mat, "taken: he stands grey")
	Game.drop("osk_taken")
	Game.put("pim_moved"); await wait(2)
	ok(not pim.visible and not pim.solid and not pim.can_use(), "Pim moved away: not here, blocks nothing")
	Game.drop("pim_moved")
	Ctl.device = "pad"; bx.lay("Press {a} now{p}!")
	ok(bx.g[5].key and bx.g[5].c == "A", "hints name the button of the pad")
	Ctl.device = "key"; bx.lay("Press {a} now")
	ok(bx.g[5].c == "Z", "and the key")

func clear(who_: String) -> void:
	var bx := m.talk.box
	var sc := pl.p.round() - w.cam.floor()
	var body := Rect2(sc - Vector2(6, 22), Vector2(12, 22))
	ok(not bx.box.intersects(body) and not bx.pr.intersects(body), "%s: Nell stays in view (feet %s, box %s)" % [who_, sc, bx.box])

func _strings(v: Variant) -> Array:
	var r := []
	if v is Dictionary:
		for x in v.values(): r += _strings(x)
	elif v is Array:
		if v.size() and v[0] is String:
			if v[0] == "say" and v.size() == 4: return [v[3]]
			if v[0] == "tell": return [v[1]]
			if v[0] == "ask": r.append(v[3])
		for x in v: r += _strings(x)
	return r
