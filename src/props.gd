class_name Props
## Things standing in the world. make() turns the kind from a map file into an actor.

static func make(k: String) -> Actor:
	match k:
		"tidebell": return Bell.new()
	return null

class Bell extends Actor:
	var rung := 0
	var sw := 0
	func setup() -> void:
		solid = true
		hw = 22; bh = 12; wide = 20; tall = 40
		skin("tidebell")
	func ring() -> void:
		if sw > 0: return
		rung += 1
		sw = 80
		play("swing")
		Snd.sfx("toll_big")
		w.shake(12)
		w.toll(p - Vector2(0, 6), 120)
		w.rang.emit(self)
	func on_hit(h: Hit) -> bool:
		if h.kind == "clapper": ring()
		return h.kind == "clapper"
	func on_toll(_f: Vector2) -> void: ring()
	func tick() -> void:
		if sw > 0:
			sw -= 1
			if sw == 0: play("idle")
