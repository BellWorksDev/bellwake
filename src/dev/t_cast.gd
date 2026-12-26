extends Bot
## Puts figures side by side in the real world, one picture. Args after the name: PICTURE, then SHEET:ANIM ...

func play() -> void:
	var a := OS.get_cmdline_user_args()
	fresh()
	m.start_map("test")
	await goto(Vector2i(16, 8))
	var i := 0
	for x in a.slice(3):
		var q := x.split(":")
		var b := Actor.new()
		w.add(b, pl.p + Vector2(i % 8 * 26 - 96, 28 + i / 8 * 34))
		b.fly = true
		ok(Art.S.has(q[0]) and Art.S[q[0]].a.has(q[1]), x)
		b.skin(q[0], q[1])
		i += 1
	await wait(20)
	await shot(a[2])
