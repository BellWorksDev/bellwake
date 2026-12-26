class_name Maps
## Reads data/maps/*.txt: ASCII rooms plus a legend. One parser for the game, the tests and the tools.

class Room:
	var name := ""
	var rect := Rect2i()       # in cells
	var o := {}                # options: title, theme, music, weather, dark...
	var ents: Array[Dictionary] = []
	func px() -> Rect2: return Rect2(rect.position * 16, rect.size * 16)

class Map:
	var id := ""
	var o := {}
	var rooms: Array[Room] = []
	var by := {}
	var grid: Grid
	func room_at(p: Vector2) -> Room:
		var c := Vector2i((p / 16.0).floor())
		for r in rooms:
			if r.rect.has_point(c): return r
		return null

# theme: g0 g1 path wall0 wall1 tall flower
const TH := {
	"town": ["grass", "forest", "dirt", "cliff", "trees", "tall", "stones"],
	"wood": ["forest", "grass", "dirt", "cliff", "trees", "tallf", "mush"],
	"gloom": ["forest", "grass", "dirt", "cliff", "gloom", "tallf", "mushb"],
	"moor": ["moor", "grass", "dirt", "moorc", "trees", "tallm", "stones"],
	"marsh": ["marsh", "grass", "dirt", "cliff", "gloom", "tallr", "lily"],
	"ash": ["ash", "dirt", "cobble", "ashc", "gloom", "tallm", "bones"],
	"snow": ["snow", "ice", "dirt", "snowc", "snowt", "talls", "stones"],
	"coast": ["sand", "grass", "dirt", "seac", "trees", "tall", "shell"],
	"heights": ["moor", "ash", "cobble", "moorc", "gloom", "tallm", "bones"],
	"d1": ["d1a", "d1b", "dirt", "d1", "trees", "tallf", "mush"],
	"d2": ["d2a", "d2b", "planks", "d2", "d2", "tall", "stones"],
	"d3": ["d3a", "d3b", "wet", "d3", "d3", "tallr", "puddle"],
	"d4": ["d4a", "d4b", "ash", "d4", "d4", "tallm", "bones"],
	"d5": ["d5a", "d5b", "snow", "d5", "d5", "talls", "star"],
	"d6": ["d6a", "d6b", "cobble", "d6", "d6", "tall", "star"],
	"vigil": ["v1a", "v1b", "cobble", "v1", "v1", "tall", "star"],
	"cave": ["cavea", "dirt", "sand", "cave", "cave", "tall", "stones"],
	"house": ["housea", "houseb", "planks", "house", "house", "tall", "stones"],
	"hull": ["hulla", "planks", "wet", "hull", "hull", "tallr", "shell"],
}
const BELT := {"^": "beltu", ">": "beltr", "v": "beltd", "<": "beltl"}

const FLAGS := {"tide": Grid.F_TIDE, "float": Grid.F_FLOAT, "nofoe": Grid.F_NOFOE, "solid": Grid.F_SOLID}

static func opts(s: String) -> Dictionary:
	## `word word key=val key="long val"` -> {"": [words], key: val}
	var out := {"": []}
	var i := 0
	while i < s.length():
		if s[i] == " " or s[i] == "\t": i += 1; continue
		var j := i
		var q := false
		var tok := ""
		while j < s.length() and (q or s[j] != " "):
			if s[j] == "\"": q = not q
			else: tok += s[j]
			j += 1
		var e := tok.find("=")
		if e > 0 and s[i] != "\"": out[tok.substr(0, e)] = tok.substr(e + 1)
		else: out[""].append(tok)
		i = j
	return out

static func ent(s: String, x: int, y: int) -> Dictionary:
	var o := opts(s)
	var ws: Array = o[""]
	o.erase("")
	o.k = ws[0]
	o.a = ws[1] if ws.size() > 1 else ""
	o.x = x; o.y = y
	return o

static func v2(s: String) -> Vector2i:
	var p := s.replace("x", ",").split(",")
	return Vector2i(int(p[0]), int(p[1]))

static func load_map(id: String) -> Map:
	Grid.setup()
	var m := Map.new()
	m.id = id
	var raw: Array = []      # [room, rows, legend]
	_read(id, m, raw, true)
	var end := Vector2i.ZERO
	for r in m.rooms: end = end.max(r.rect.end)
	var g := Grid.new()
	g.make(end.x, end.y)
	m.grid = g
	g.wl.fill(1)
	for a: Array in raw: _fill(g, a[0], a[1], a[2])
	return m

static func _read(id: String, m: Map, raw: Array, top: bool) -> void:
	## one file; `@part NAME` lines pull in others, whose @map options go only to their own rooms
	var p := "res://data/maps/%s.txt" % id
	if not FileAccess.file_exists(p):
		push_error("no map file " + p)
		return
	var lines := FileAccess.get_file_as_string(p).replace("\r", "").split("\n")
	var o := {"": []}
	var unit := Vector2i(20, 12)
	var i := 0
	var cur: Array = []
	while i < lines.size():
		var ln := lines[i]
		i += 1
		if ln.begins_with("@map"):
			o = opts(ln.substr(4))
			if top: m.o = o
			if o.has("unit"): unit = v2(o.unit)
			elif not top and m.o.has("unit"): unit = v2(m.o.unit)
		elif ln.begins_with("@part"):
			_read(ln.substr(5).strip_edges(), m, raw, false)
		elif ln.begins_with("@room"):
			var r := Room.new()
			r.o = opts(ln.substr(5))
			r.name = r.o[""][0]
			for k: String in ["theme", "music", "weather", "dark", "title", "amb", "grey", "rain"]:
				if not r.o.has(k):
					if o.has(k): r.o[k] = o[k]
					elif not top and m.o.has(k): r.o[k] = m.o[k]
			var sz := v2(r.o.get("size", "1x1")) * unit
			if r.o.has("cells"): sz = v2(r.o.cells)
			r.rect = Rect2i(v2(r.o.get("at", "0,0")) * unit, sz)
			if r.o.has("off"): r.rect.position = v2(r.o.off)
			var rows: Array[String] = []
			for n in sz.y:
				rows.append(lines[i] if i < lines.size() else ""); i += 1
			cur = [r, rows, {}]
			raw.append(cur)
			if m.by.has(r.name): push_error("map %s: two rooms named %s" % [m.id, r.name])
			m.rooms.append(r)
			m.by[r.name] = r
		elif ln.begins_with("+ "):
			var sp := ln.find(" ", 2)
			var at := v2(ln.substr(2, sp - 2))
			(cur[0] as Room).ents.append(ent(ln.substr(sp + 1), at.x + cur[0].rect.position.x, at.y + cur[0].rect.position.y))
		elif ln.length() > 2 and ln[1] == ":":
			var es: Array[Dictionary] = []
			for part in ln.substr(2).strip_edges().split(" & "): es.append(ent(part, 0, 0))
			cur[2][ln[0]] = es

static func look_up(c: String, th: Array, legend: Dictionary, deep := 0) -> Array:
	## what a character stands for: [ground, wall, deco, flags]
	if legend.has(c) and deep < 4:
		var under := "."
		for e: Dictionary in legend[c]:
			if e.has("on"): under = e.on
		var v := look_up(under, th, legend, deep + 1) if under != c else [Grid.GI[th[0]], 0, 0, 0]
		for e: Dictionary in legend[c]:
			if e.k != "tile": continue
			if e.has("g"): v[0] = _named(Grid.GI, e.g)
			if e.has("w"): v[1] = _named(Grid.WI, e.w)
			if e.has("d"): v[2] = _named(Grid.DI, e.d)
			for f: String in (e.f.split(",") if e.has("f") else []): v[3] |= int(FLAGS.get(f, 0))
		return v
	var gk := ""
	var wk := ""
	var dk := ""
	var fl := 0
	match c:
		".": pass
		",": gk = th[1]
		":": gk = th[2]
		";": gk = "sand"
		"=": gk = "planks"
		"|": gk = "planksv"
		"c": gk = "cobble"
		"_": gk = "wet"
		"i": gk = "ice"
		"n": gk = "snow"
		"g": gk = "grass"
		"d": gk = "dirt"
		"F": gk = "field"
		"W": gk = "field"; dk = "wheat"
		"w": dk = th[5]
		"*": dk = th[6]
		"~": gk = "deep"
		"-": gk = "shallow"
		"t": gk = "wet"; fl = Grid.F_TIDE
		"f": gk = "deep"; fl = Grid.F_FLOAT
		"o": gk = "pit"
		"l": gk = "lava"
		"^", ">", "v", "<": dk = BELT[c]
		"#", " ": wk = th[3]
		"%": wk = th[4]
		_: push_warning("unknown tile '%s'" % c)
	return [Grid.GI[gk if gk else th[0]], Grid.WI[wk] if wk else 0, Grid.DI.get(dk, 0), fl]

static func _named(t: Dictionary, k: String) -> int:
	if k == "" or k == "none": return 0
	if not t.has(k): push_error("no tile named '%s'" % k)
	return int(t.get(k, 0))

static func _fill(g: Grid, r: Room, rows: Array[String], legend: Dictionary) -> void:
	var th: Array = TH[r.o.get("theme", "town")]
	var known := {}          # character -> tile, worked out once per room
	var X := r.rect.position.x
	var Y := r.rect.position.y
	for y in r.rect.size.y:
		var row := rows[y]
		for x in r.rect.size.x:
			var c := row[x] if x < row.length() else "#"
			var i := (Y + y) * g.w + X + x
			if not known.has(c): known[c] = look_up(c, th, legend)
			var v: Array = known[c]
			g.g[i] = v[0]
			g.wl[i] = v[1]
			g.d[i] = v[2]
			g.f[i] |= v[3]
			for e: Dictionary in legend.get(c, []):
				if e.k == "tile": continue
				var n := e.duplicate()
				n.x = X + x; n.y = Y + y
				r.ents.append(n)

# --- the kinds of things (data/kinds.json). No autoload here: tools use this too

static var K := {}
static var BOX := {}                    # prop sheet -> [half width, depth]
static var T := {}                   # talk.json

static func kind(k: String) -> Dictionary:
	if K.is_empty():
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/kinds.json"))
		K = d.kinds
		BOX = d.boxes
	return K.get(k, {})

static func box(e: Dictionary) -> Array:
	## [half width, depth] of what blocks the way at the feet of an entity; [] = nothing
	var d := kind(e.k)
	if e.has("solid"):
		var v := v2(e.solid + "x")
		return [v.x / 2, v.y] if v.x > 0 else []
	return d.get("solid", BOX.get(e.a, []) if e.k == "prop" else [])

static func point(k: String) -> bool: return kind(k).has("point")      # only a place, nothing stands there

static func look(e: Dictionary, sheets: Dictionary) -> Array:
	## [sheet, animation] for an entity; ["", ""] = nothing to see
	var d := kind(e.k)
	var sh: String = d.get("sheet", "")
	var an: String = e.get("anim", d.get("anim", ""))
	if sh == "@arg": sh = e.a
	elif sh == "@talk": sh = _talk().get(e.a, {}).get("sheet", "")
	if e.has("big"): sh = "bigchest"
	if e.has("look"):
		var l: PackedStringArray = e.look.split(":")
		sh = "" if l[0] == "none" else l[0]
		an = l[1] if l.size() > 1 else ""
	if sh == "" or not sheets.has(sh): return ["", ""]
	var all: Dictionary = sheets[sh].a
	if not all.has(an): an = "idle" if all.has("idle") else all.keys()[0]
	return [sh, an]

static func _talk() -> Dictionary:
	if T.is_empty(): T = JSON.parse_string(FileAccess.get_file_as_string("res://data/text/talk.json"))
	return T
