extends Bot
## every step a scene can have that the prologue does not use, one small scene for each, on the quay of Saltry
## with a folder: pictures of tint, card, flash, hush, cam

var dir := ""

func begin(st: Array) -> void:
	Talk.data("scenes")["zz"] = {"steps": st}
	m.talk.play_scene("zz")

func pic(name: String) -> void:
	if dir: await shot("%s/%s.png" % [dir, name])

func over(most := 900) -> int:
	var t0 := m.t
	await until(func(): return not m.talk.busy, most)
	return m.t - t0

func par(k: String) -> Variant: return m.post.get_shader_parameter(k)

func play() -> void:
	var tk := m.talk
	var sg := tk.stage
	if OS.get_cmdline_user_args().size() > 2: dir = OS.get_cmdline_user_args()[2]
	m.start_map("saltry", "bell_front")
	await wait(5)
	var home := pl.p
	# cam
	var c0 := w.cam
	begin([["cam", "strand_view", 40], ["wait", 5], ["set", "zz_there"], ["wait", 20], ["cam", "nell", 30]])
	await wait(20)
	ok(w.cam != c0 and w.cam != w.look(w.place("strand_view")), "cam: under way after 20 ticks %s" % w.cam)
	await until(func(): return Game.when("zz_there"), 200)
	ok(w.cam.distance_to(w.look(w.place("strand_view"))) < 1, "cam: at the mark %s" % w.cam)
	await pic("cam")
	var k := await over()
	ok(not tk.busy and w.cam.distance_to(c0) < 1.5, "cam: back at Nell (%d) %s %s" % [k, w.cam, c0])
	# wait, shake
	begin([["shake", 3, 40], ["wait", 60]])
	await wait(5)
	ok(w.quake > 0 and w.quake_k == 3, "shake runs %d" % w.quake)
	k = await over()
	ok(k > 45 and k < 70 and w.quake == 0, "wait 60 lasts %d, shake is over" % (k + 5))
	# flash
	begin([["flash", "white"], ["wait", 40]])
	await wait(2)
	ok(sg.white > 0, "flash is on")
	await pic("flash")
	await over()
	ok(sg.white == 0, "flash is over")
	# tint
	for n: String in ["dusk", "night", "grey", "murk", "memory"]:
		begin([["tint", n, 20], ["wait", 30]])
		await over()
		ok(absf(float(par("grey")) - Stage.TINT[n][0]) < 0.01 and Color(par("tint")).is_equal_approx(Stage.TINT[n][1]), "tint %s: %s %s" % [n, par("grey"), par("tint")])
		await pic("tint_" + n)
	begin([["tint", "none", 20], ["wait", 30]])
	await over()
	ok(float(par("grey")) == 0.0 and Color(par("tint")).is_equal_approx(Color.WHITE), "tint none: as before")
	# card
	begin([["card", "The Sea Cave", "Where the clapper went"]])
	await wait(60)
	ok(sg.big != "", "card stands")
	await pic("card")
	await press("a", 2)
	k = await over()
	ok(k < 60 and sg.big == "", "card: A ends it (%d)" % k)
	# tide
	var was: bool = Game.s.tide
	begin([["tide", "low" if was else "high"], ["wait", 10]])
	await over()
	ok(bool(Game.s.tide) != was, "tide turns")
	await pic("tide")
	begin([["tide", "high" if was else "low"]])
	await over()
	# call, act, add, heal
	Talk.data("scenes")["zy"] = {"steps": [["set", "zz_called"]]}
	Game.s.hp = 3
	var act0 := int(Game.s.act)
	begin([["call", "zy"], ["act", act0 + 1], ["act", act0], ["add", "brass", 5], ["add", "zz_n", 2], ["add", "zz_n", 1], ["heal", 2], ["jingle", "j_item"], ["sfx", "water_splash"]])
	await over()
	ok(Game.when("zz_called"), "call")
	ok(int(Game.s.act) == act0 + 1, "act goes up, never back: %s" % Game.s.act)
	ok(int(Game.s.bag.get("zz_n", 0)) == 3, "add counts")
	ok(int(Game.s.hp) == 5, "heal 2: %s" % Game.s.hp)
	begin([["heal", 0]])
	await over()
	ok(int(Game.s.hp) == int(Game.s.max), "heal 0 = all")
	# show of somebody the map lacks, hush, wake, go &, hide fade, anim
	begin([["show", "vane", "pier_mid"], ["wait", 10], ["hush", "vane"], ["wait", 10], ["set", "zz_h"], ["wait", 10], ["wake", "vane"], ["wait", 10],
		["set", "zz_w"], ["wait", 10], ["anim", "vane", "cast_u"], ["wait", 20], ["set", "zz_a"], ["wait", 10], ["anim", "vane", ""], ["go", "&vane", "pier_end", "slow"],
		["set", "zz_go"], ["go", "nell", "bell_side", "fast"], ["set", "zz_n"], ["hide", "vane", "fade"], ["wait", 20], ["set", "zz_f"], ["wait", 30]])
	await until(func(): return Game.when("zz_h"))
	var v := tk.act("vane")
	ok(v != null and v.visible, "show: Vane stands there")
	if v == null: return
	ok(v.spr.material == Art.grey_mat, "hush: grey")
	await pic("hush")
	await until(func(): return Game.when("zz_w"))
	ok(v.spr.material == null, "wake: colour back")
	await until(func(): return Game.when("zz_a"))
	ok(v.an == "cast_u", "anim: %s" % v.an)
	await pic("anim")
	await until(func(): return Game.when("zz_go"))
	ok(v.p.distance_to(w.place("pier_end")) > 8, "go &vane does not wait")
	await until(func(): return Game.when("zz_f"))
	ok(v.modulate.a < 0.9 and v.modulate.a > 0.0, "hide fade: half gone %s" % v.modulate.a)
	await over()
	await wait(3)
	ok(tk.act("vane") == null, "Vane is gone after the scene")
	ok(pl.p.distance_to(w.place("bell_side")) < 1, "Nell went to the mark")
	# Start held = everything at once
	pl.p = home
	begin([["wait", 300], ["go", "nell", "bell_side"], ["cam", "strand_view", 200], ["card", "A", "B"], ["set", "zz_s"]])
	await wait(5)
	var t0 := m.t
	Ctl.scr["start"] = true
	await until(func(): return not tk.busy, 900)
	Ctl.scr["start"] = false
	ok(Game.when("zz_s") and m.t - t0 < 60, "Start held skips it: %d ticks" % (m.t - t0))
	ok(pl.p.distance_to(w.place("bell_side")) < 1 and m.hold == 0, "she is at the mark, free")
	await wait(10)
	ok(not get_tree().paused and m.hold == 0, "holding Start opened nothing")
	texts()

func texts() -> void:
	## every step in the text files is one that talk.gd knows
	var re := RegEx.create_from_string("(?m)^\\t\\t\"(\\w+)\":")
	var code := FileAccess.get_file_as_string("res://src/talk.gd")
	var known := re.search_all(code.substr(code.find("func one("))).map(func(r: RegExMatch) -> String: return r.get_string(1))
	ok(known.size() > 30, "%d kinds of steps read from talk.gd" % known.size())
	var odd := {}
	for f in ["scenes", "talk", "misc", "journal", "items", "bosses"]: seek(Talk.data(f), known, odd, f)
	ok(odd.is_empty(), "every step in the texts is built: %s" % [odd])

func seek(v: Variant, known: Array, odd: Dictionary, at: String) -> void:
	if v is Dictionary:
		for k: String in v: seek(v[k], known, odd, at + "/" + k if at.count("/") < 2 else at)
	elif v is Array:
		if v.size() > 0 and v.all(func(x: Variant) -> bool: return x is Array and x.size() > 0 and x[0] is String):
			for s: Array in v:
				if not s[0] in known: odd.get_or_add(s[0], []).append(at)
				if s[0] == "ask":
					for c: Array in s[4]: seek(c[1], known, odd, at)
				if s[0] == "if":
					for k in range(2, s.size()): seek(s[k], known, odd, at)
		else:
			for x: Variant in v: seek(x, known, odd, at)
