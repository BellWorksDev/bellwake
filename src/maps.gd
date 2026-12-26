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
	var lines := FileAccess.get_file_as_string("res://data/maps/%s.txt" % id).replace("\r", "").split("\n")
	var unit := Vector2i(20, 12)
	var raw: Array = []      # [room, rows, legend]
	var i := 0
	var cur: Array = []
	while i < lines.size():
		var ln := lines[i]
		i += 1
		if ln.begins_with("@map"):
			m.o = opts(ln.substr(4))
			if m.o.has("unit"): unit = v2(m.o.unit)
		elif ln.begins_with("@room"):
			var r := Room.new()
			r.o = opts(ln.substr(5))
			r.name = r.o[""][0]
			for k: String in ["theme", "music", "weather", "dark", "title", "amb"]:
				if not r.o.has(k) and m.o.has(k): r.o[k] = m.o[k]
			var sz := v2(r.o.get("size", "1x1")) * unit
			if r.o.has("cells"): sz = v2(r.o.cells)
			r.rect = Rect2i(v2(r.o.get("at", "0,0")) * unit, sz)
			if r.o.has("off"): r.rect.position = v2(r.o.off)
			var rows: Array[String] = []
			for n in sz.y:
				rows.append(lines[i] if i < lines.size() else ""); i += 1
			cur = [r, rows, {}]
			raw.append(cur)
			m.rooms.append(r)
			m.by[r.name] = r
		elif ln.begins_with("+ "):
			var sp := ln.find(" ", 2)
			var at := v2(ln.substr(2, sp - 2))
			(cur[0] as Room).ents.append(ent(ln.substr(sp + 1), at.x + cur[0].rect.position.x, at.y + cur[0].rect.position.y))
		elif ln.length() > 2 and ln[1] == ":":
			cur[2][ln[0]] = ln.substr(2).strip_edges()
	var end := Vector2i.ZERO
	for r in m.rooms: end = end.max(r.rect.end)
	var g := Grid.new()
	g.make(end.x, end.y)
	m.grid = g
	g.wl.fill(1)
	for a: Array in raw: _fill(g, a[0], a[1], a[2])
	return m

static func _fill(g: Grid, r: Room, rows: Array[String], legend: Dictionary) -> void:
	var th: Array = TH[r.o.get("theme", "town")]
	var g0: int = Grid.GI[th[0]]
	var X := r.rect.position.x
	var Y := r.rect.position.y
	for y in r.rect.size.y:
		var row := rows[y]
		for x in r.rect.size.x:
			var c := row[x] if x < row.length() else "#"
			var i := (Y + y) * g.w + X + x
			var gk := g0
			var wk := 0
			var dk := ""
			if legend.has(c):
				var s: String = legend[c]
				for part in s.split(" & "):
					var e := ent(part, X + x, Y + y)
					if e.has("on"): c = e.on
					else: c = "."
					if e.k != "tile": r.ents.append(e)
			match c:
				".": pass
				",": gk = Grid.GI[th[1]]
				":": gk = Grid.GI[th[2]]
				";": gk = Grid.GI.sand
				"=": gk = Grid.GI.planks
				"|": gk = Grid.GI.planksv
				"c": gk = Grid.GI.cobble
				"_": gk = Grid.GI.wet
				"i": gk = Grid.GI.ice
				"n": gk = Grid.GI.snow
				"g": gk = Grid.GI.grass
				"d": gk = Grid.GI.dirt
				"F": gk = Grid.GI.field
				"W": gk = Grid.GI.field; dk = "wheat"
				"w": dk = th[5]
				"*": dk = th[6]
				"~": gk = Grid.GI.deep
				"-": gk = Grid.GI.shallow
				"t": gk = Grid.GI.wet; g.f[i] |= Grid.F_TIDE
				"f": gk = Grid.GI.deep; g.f[i] |= Grid.F_FLOAT
				"o": gk = Grid.GI.pit
				"l": gk = Grid.GI.lava
				"^", ">", "v", "<": dk = BELT[c]
				"#", " ": wk = Grid.WI[th[3]]
				"%": wk = Grid.WI[th[4]]
				_: push_warning("map %s: unknown tile '%s' at %d,%d" % [r.name, c, x, y])
			g.g[i] = gk
			g.wl[i] = wk
			g.d[i] = Grid.DI.get(dk, 0)
