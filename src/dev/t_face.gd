extends Bot
## Portraits in the real talk box, one picture each. Args after the name: DIR, then WHO:MOOD ... (window run, no --headless); WHO:MOOD:t = while talking, two pictures

func play() -> void:
	var a := OS.get_cmdline_user_args().slice(2)
	fresh()
	m.start_map("dev_town")
	await wait(5)
	for x in a.slice(1):
		var id := x.get_slice(":", 0)
		var mood := x.get_slice(":", 1)
		# a face nobody speaks with yet is shown all the same
		var c: Dictionary = m.talk.card(id, mood) if m.talk.data("talk").has(id) else {"name": id.capitalize(), "portrait": "p_" + id, "voice": "", "mood": mood, "hushed": false, "at": null}
		ok(Art.has_anim(c.portrait, mood), "%s has mood %s" % [id, mood])
		m.talk.box.say("The bell is quiet today. Can you hear the water under the pier?", c)
		if x.ends_with(":t"):
			for k in 2:
				await wait(9)
				await shot("%s/%s%d.png" % [a[0], x.replace(":", "_"), k])
			continue
		await wait(4)
		m.talk.box.n = m.talk.box.g.size()
		await wait(3)
		ok(m.talk.box.who.has("portrait"), x + ": " + str(m.talk.box.who))
		await shot("%s/%s.png" % [a[0], x.replace(":", "_")])
	m.talk.box.close()
