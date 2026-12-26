extends Bot
## Plays one scene on a map, pressing A, and says how it ended. Args after the name: DIR (or "-": no pictures) MAP PLACE(or tile X,Y) SCENE [story flags, act=N, tide]
## A picture every 90 ticks; with fx=NAME[,LEN[,STEP]] instead one every STEP (6) ticks for LEN (120) ticks from the start of that effect.
## skip=N: from tick N on the scene is skipped.

func play() -> void:
	var a := OS.get_cmdline_user_args().slice(2)
	fresh()
	var want: PackedStringArray = []
	var cut := 99999
	for f in a.slice(4):
		if f.begins_with("act="): Game.s.act = int(f.substr(4)); Game.s.tide = Game.s.act < 7
		elif f.begins_with("fx="): want = f.substr(3).split(",")
		elif f.begins_with("skip="): cut = int(f.substr(5))
		elif f == "tide": Game.s.tide = true
		else: Game.put(f)
	m.start_map(a[1], "" if "," in a[2] else a[2])
	if "," in a[2]: pl.p = Vector2(int(a[2].get_slice(",", 0)) * 16 + 8, int(a[2].get_slice(",", 1)) * 16 + 8)
	await wait(60 if "," in a[2] else 10)          # the view slides to another room first
	pl.inv = 1 if pl.st == "walk" else 0
	pl.visible = false                             # as if she were blinking from a blow
	m.talk.play_scene(a[3])
	ok(pl.visible, "Nell is seen in the scene")
	var n := 0
	var left := 0
	var step := int(want[2]) if want.size() > 2 else 6
	while m.talk.busy and n < 9000:
		if n % 48 == 0: await press("a", 2)
		else: await wait(2)
		await wait(4)
		n += 6
		if n >= cut: m.talk.skip = true
		if want:
			if m.talk.stage.show_.last == want[0]:
				m.talk.stage.show_.last = ""
				left = int(want[1]) if want.size() > 1 else 120
			if left > 0:
				left -= 6
				if a[0] != "-" and n % step == 0: await shot("%s/%05d.png" % [a[0], n])
		elif a[0] != "-" and n % 90 == 0: await shot("%s/%05d.png" % [a[0], n])
	ok(not m.talk.busy, "%s is over after %d ticks" % [a[3], n])
	await wait(5)
	ok(m.hold == 0 and m.world.pl.st == "walk" and m.world.pl.visible, "Nell can walk again, on %s at %s (hold %d, %s, visible %s)" % [m.world.map.id, m.world.pl.p, m.hold, m.world.pl.st, m.world.pl.visible])
	var fade: Variant = m.post.get_shader_parameter("fade")          # null = never set
	ok(fade == null or float(fade) == 0.0, "the picture is not dark")
