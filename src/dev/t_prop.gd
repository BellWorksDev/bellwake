extends Bot
## Pictures moved by off= and drawn overhead by high=1. Run: python tools/g.py --headless -- test t_prop [PICTURE]

func act(k: String) -> Actor:
	for a in w.acts:
		if a.id == "dev_town/" + k and not a.gone: return a
	return null

func play() -> void:
	m.start_map("dev_town")
	await wait(2)
	var s := act("shut")
	var h: Actor
	for a in w.acts:
		if a.sheet == "h_salt1": h = a
	ok(s.position + s.spr.position == h.position + Vector2(-19, -15), "shutters sit 19 left and 15 up from the house's feet")
	ok(s.position.y > h.position.y and s.position.y < h.position.y + 2, "and are drawn just after the house")
	var o := act("poster")
	ok(o.position + o.spr.position == Vector2(5 * 16 + 8 - 2, 5 * 16 + 13 - 4), "a sign takes off= too")
	ok(act("low").z_index == 0 and act("high").z_index > pl.arm.z_index and act("high").z_index < w.fx.z_index, "bunting overhead is above figures, below effects")
	ok(not act("high").solid, "and blocks nothing")
	pl.p = Vector2(12 * 16 + 8, 5 * 16 + 13)
	await wait(2)
	var a := OS.get_cmdline_user_args()
	if a.size() > 2: await shot(a[2])
