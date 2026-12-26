extends Bot
## Opens a map in the real game and takes one picture. Args after the name: PICTURE MAP [PLACE or "-" or tile "X,Y" or "all": enters every room once] [story flags, act=N, tide ...] [talk=NAME: walks up to NAME, talks to the end, one picture per box]

func play() -> void:
	var a := OS.get_cmdline_user_args().slice(2)
	fresh()
	var with := ""
	var put: Array[String] = []
	var grey := false
	for f in a.slice(3):
		if f.begins_with("act="): Game.s.act = int(f.substr(4)); Game.s.tide = Game.s.act < 7
		elif f == "tide": Game.s.tide = true
		elif f.begins_with("talk="): with = f.substr(5)
		elif f.begins_with("brass=") or f.begins_with("hp="): Game.s[f.get_slice("=", 0)] = int(f.get_slice("=", 1))
		elif f == "grey": grey = true      # the place is grey, whatever its map says
		elif f.begins_with("put="): put.append(f.substr(4))      # put=X,Y:SHEET:ANIM:DX,DY[:colour] tries a prop that no map has yet; "colour" keeps its colours in a grey place
		elif "=" in f: Game.s.bag[f.get_slice("=", 0)] = int(f.get_slice("=", 1))      # a counter: post=2
		elif ":" in f: Game.s[Cond.LISTS[f.get_slice(":", 0)]].append(f.get_slice(":", 1))      # given:boat, item:NAME
		else: Game.put(f)
	var at: String = "" if a.size() < 3 or a[2] in ["-", "all"] else a[2]
	m.start_map(a[1], "" if "," in at else at)
	if "," in at: pl.p = Vector2(int(at.get_slice(",", 0)) * 16 + 8, int(at.get_slice(",", 1)) * 16 + 8)
	await wait(4)
	for i in put.size():
		var t := put[i].split(":")
		var c := t[0].split(",")
		w.spawn({k = "prop", a = t[1], anim = t[2], off = t[3], x = int(c[0]), y = int(c[1]), colour = "1" if t.size() > 4 else "0"}, w.room, 9000 + i)
	if grey:
		w.greyed = true
		Main.me.post.set_shader_parameter("place", 1.0)
	await wait(65)
	ok(w.map.id == a[1], "map is open")
	if a.size() > 2 and a[2] == "all":
		for r in w.map.rooms:
			w.enter(r, false)
			for k in r.rect.get_area():      # she stands on a free cell well inside it, or the game goes back to the old room
				var q := Vector2(r.rect.position) * 16 + Vector2(k % r.rect.size.x * 16 + 8, k / r.rect.size.x * 16 + 12)
				if Rect2(r.px()).grow(-40).has_point(q) and not w.blocked(pl.box(q)) and w.over(q) == 0:
					pl.p = q
					break
			await wait(20)
			print("room %s: %d things" % [r.name, w.awake.get(r.name, {}).size()])
			ok(w.room == r, "room %s stays" % r.name)
		return
	await shot(a[0])
	var i := 0
	for k in with.split(",", false):      # talk=NAME,NAME: the same one again
		await meet(k, a[0].trim_suffix(".png") + ("" if i == 0 else "_again"))
		i += 1

func meet(k: String, pic: String) -> void:
	var who: Actor = null
	for x in w.acts:
		if x.e.get("k") in ["npc", "sign"] and x.e.a == k: who = x
	ok(who != null, k + " is there")
	if who == null: return
	print("  %s: visible %s, drawn at %s, z %d, colour %s, anim %s, %s" % [k, who.is_visible_in_tree(), who.global_position, who.z_index, who.modulate, who.get("anim"), who.e])
	var c := Vector2i((who.p / 16).floor())
	var there := false
	var doors := []                                                  # she would walk out through one
	for en in w.room.ents: if en.k == "door": doors.append(Vector2i(en.x, en.y))
	for d: Vector2i in [Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP]:
		if c + d in doors or not await goto(c + d, 600): continue
		there = true
		pl.face = Vector2(-d)
		break
	ok(there, "a free cell beside %s can be reached" % k)
	await wait(3)
	print("  she stands at %s, %s at %s" % [pl.p / 16, k, who.p / 16])
	await wait(20)
	await shot(pic + "_by.png")
	await press("a")
	for i in 40:
		if not m.talk.busy: break
		await wait(50)
		if m.talk.last.size() > 0: print("  ", m.talk.last[-1])
		await shot("%s_%d.png" % [pic, i])
		await press("a")
		await wait(3)
	ok(m.talk.last.size() > 0 and not m.talk.busy, "%s talks, and it ends" % k)
	print("  now brass %d, health %d of %d, at %s" % [Game.s.brass, Game.s.hp, Game.s.max, pl.p / 16])
