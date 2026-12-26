extends Bot
## Portraits in the real talk box, one picture each. Args after the name: DIR, then WHO:MOOD ... (window run, no --headless)

func play() -> void:
	var a := OS.get_cmdline_user_args().slice(2)
	fresh()
	m.start_map("dev_town")
	await wait(5)
	for x in a.slice(1):
		var c := m.talk.card(x.get_slice(":", 0), x.get_slice(":", 1))
		m.talk.box.say("The bell is quiet today. Can you hear the water under the pier?", c)
		await wait(4)
		m.talk.box.n = m.talk.box.g.size()
		await wait(3)
		ok(m.talk.box.who.has("portrait"), x + ": " + str(m.talk.box.who))
		await shot("%s/%s.png" % [a[0], x.replace(":", "_")])
	m.talk.box.close()
