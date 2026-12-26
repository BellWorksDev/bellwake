extends "res://src/dev/t_road.gd"
## Portraits in the talk box, one picture per mood. Edit WHO for new ones; run like t_road, with a folder for pictures.
const WHO := ["crake", "verger_tea"]

func play() -> void:
	begin("old_road", ["road_pass"], 20)
	await wait(20)
	at(Vector2i(20, 12))
	await wait(30)
	for id: String in WHO:
		for mood: String in ["n", "happy", "sad", "angry", "shock", "shut"]:
			ok(Art.has_anim(m.talk.card(id).portrait, mood), id + " " + mood)
			m.talk.box.say("The road is quiet today.", m.talk.card(id, mood))
			await wait(90)
			await pic(id + "_" + mood)
			await press("a")
			await wait(20)
