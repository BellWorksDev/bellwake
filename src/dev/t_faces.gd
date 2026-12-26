extends "res://src/dev/t_road.gd"
## Portraits in the talk box, one picture per mood. Edit WHO for new ones; run like t_road, with a folder for pictures.
const WHO := ["wick", "pernel"]

func play() -> void:
	begin("old_road", ["road_pass"], 20)
	await wait(20)
	at(Vector2i(20, 12))
	await wait(30)
	for id: String in WHO:
		for mood: String in ["n", "happy", "sad", "angry", "shock", "shut"]:
			var c: Dictionary = m.talk.card(id, mood) if m.talk.data("talk").has(id) else {"name": id, "portrait": "p_" + id, "voice": "", "mood": mood, "hushed": false, "at": null}
			ok(Art.has_anim(c.portrait, mood), id + " " + mood)      # a face nobody speaks with yet is shown all the same
			m.talk.box.say("The road is quiet today.", c)
			await wait(90)
			await pic(id + "_" + mood)
			await press("a")
			await wait(20)
