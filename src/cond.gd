class_name Cond
## Story conditions: "act>=5 !met_nell | item:bellows". One reader for maps and talk (docs/WORLD.md "Conditions").
## `st` is the running game (Game.s), `sig` what holds only in the room she is in: "@name" -> senders active, "clear" -> foes beaten.
## Knows no autoload, so tools started with -s can use it too. In the game: Game.when(cond, sig).

const LISTS := {"item": "items", "gear": "gear", "ribbon": "ribbons", "keep": "keeps", "given": "given"}
const NUMS := ["act", "brass", "shards", "clapper"]
const OPS := [">=", "<=", ">", "<", "="]

static func ok(c: String, st: Dictionary, sig := {}) -> bool:
	if c.strip_edges() == "": return true
	for group in c.split("|"):
		var all := true
		for t in group.split(" ", false):
			if not term(t, st, sig):
				all = false
				break
		if all: return true
	return false

static func term(t: String, st: Dictionary, sig := {}) -> bool:
	if t.begins_with("!"): return not term(t.substr(1), st, sig)
	if t == "never": return false
	for op: String in OPS:
		var i := t.find(op)
		if i > 0:
			var a := num(t.substr(0, i), st, sig)
			var b := int(t.substr(i + op.length()))
			match op:
				">=": return a >= b
				"<=": return a <= b
				">": return a > b
				"<": return a < b
			return a == b
	if t == "clear" or t.begins_with("@"): return int(sig.get(t, 0)) > 0
	var j := t.find(":")
	if j > 0:
		var kind := t.substr(0, j)
		var id := t.substr(j + 1)
		if kind == "tide": return bool(st.tide) == (id == "high")
		if LISTS.has(kind): return id in st[LISTS[kind]]
		push_error("condition: unknown term '%s'" % t)
		return false
	return st.flags.has(t)

static func num(k: String, st: Dictionary, sig := {}) -> int:
	if k.begins_with("@"): return int(sig.get(k, 0))
	if k == "given": return st.given.size()
	return int(st[k]) if k in NUMS else int(st.bag.get(k, 0))
