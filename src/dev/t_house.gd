extends Bot
## Osk's workshop: furniture blocks, every place can be reached, the drawer follows the story. Arg: picture

func thing(k: String, a := "") -> Actor:
	for x in w.acts:
		if not x.gone and x.e.get("k", "") == k and (a == "" or x.e.a == a): return x
	return null

func reach(k: String) -> void:
	w.pl.p = w.place("start")
	var c := Vector2i((w.place(k) / 16.0).floor())
	ok(await goto(c), "way to " + k)

func play() -> void:
	fresh()
	for f in ["started", "osk_awake", "osk_taken"]: Game.put(f)
	Game.s.act = 6
	m.start_map("saltry_workshop")
	await wait(4)
	for k in ["table", "stove", "shelf", "anvil", "barrel", "bed", "stool"]:
		var a := thing("prop", k)
		ok(a and a.solid and a.hw > 0, k + " blocks")
	for k in ["bed_side", "loft_top", "loft_foot", "shop_bell", "shop_nell"]: await reach(k)
	fresh()
	for f in ["started", "osk_taken"]: Game.put(f)
	Game.s.act = 6
	m.start_map("saltry_workshop")
	await wait(4)
	var fl := thing("prop", "flowers")
	ok(fl and not fl.solid and fl.z > 0 and fl.p.y > thing("prop", "table").p.y, "flowers stand on the table")
	var r := w.room
	var en := {"k": "drawer", "a": "drawer", "id": "tdrawer", "x": 8, "y": 2}
	w.spawn(en, r, 900)
	var d: Actor = w.awake[r.name][900]
	ok(d.solid and d.hw == 16 and d.an == "locked", "drawer locked and solid")
	d.play("opening")
	await wait(40)
	ok(d.done(), "drawer opens once")
	Game.put("tidefork_found")
	w.spawn(en, r, 901)
	ok(w.awake[r.name][901].an == "empty", "drawer empty after the story")
	w.awake[r.name][901].remove()
	pl.p = w.place("shop_nell")
	await wait(4)
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: await shot(a[2])
