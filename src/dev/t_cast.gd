extends Bot
## Puts figures side by side in the real world, one picture. Args after the name: PICTURE, then SHEET:ANIM ...
## MAP@X,Y anywhere among them: on that map, Nell on that tile, the figures below her; "-" leaves a gap (wide figures)

func play() -> void:
	var a := OS.get_cmdline_user_args()
	fresh()
	var at := "test@16,8"
	for x in a.slice(3): if "@" in x: at = x
	m.start_map(at.get_slice("@", 0))
	var c := at.get_slice("@", 1).split(",")
	pl.p = Vector2(int(c[0]) * 16 + 8, int(c[1]) * 16 + 8)
	await wait(60)
	var i := 0
	for x in a.slice(3):
		if "@" in x: continue
		if x == "-":
			i += 1
			continue
		var q := x.split(":")
		var b := Actor.new()
		w.add(b, pl.p + Vector2(i % 8 * 26 - 96, 28 + i / 8 * 34))
		b.fly = true
		ok(Art.S.has(q[0]) and Art.S[q[0]].a.has(q[1]), x)
		b.skin(q[0], q[1])
		i += 1
	await wait(20)
	await shot(a[2])
