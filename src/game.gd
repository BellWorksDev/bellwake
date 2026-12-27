extends Node
## What is saved: `s` is the running game (one of three slots), `set` the player's settings.

const VER := 1
const SLOTS := 3
const RIBBONS := 2                 # so many can be worn at once
const ITEMS := ["cob", "moorline", "bellows", "burstfish", "brinesalt", "remembrancer"]
const NEW := {"ver": VER, "act": 0, "time": 0, "hp": 16, "max": 16, "brass": 0, "shards": 0, "clapper": 1, "item": "",
	"items": [], "gear": [], "ribbons": [], "worn": [], "keeps": [], "given": [], "flags": {}, "bag": {}, "tin": [], "heard": {}, "mem": {}, "keys": {}, "maps": {}, "bells": [], "roads": [],
	"tide": true, "map": "", "place": "", "at": [0, 0], "face": [0, 1], "when": 0, "deaths": 0, "seen": {}}
const SET0 := {"music": 0.8, "sfx": 0.9, "shake": true, "flash": true, "contrast": false, "text": 1, "easy": 1, "lcd": 0, "zoom": 0,
	"touch": 1.0, "touch_a": 0.6, "full": true, "vibrate": true, "keys": {}, "pad": {}}

signal changed                 # health, brass, item... : the HUD redraws

var s: Dictionary = NEW.duplicate(true)
var opt: Dictionary = SET0.duplicate(true)
var slot := 0
var den := ""                 # the map she is in: small keys, great key, plan and needle count only there
var rng := RandomNumberGenerator.new()      # all gameplay chance goes through this, so tests repeat

func _enter_tree() -> void:
	rng.seed = 7
	var d: Variant = _read("user://settings.json")
	if d is Dictionary:
		for k: String in d:
			if SET0.has(k): opt[k] = d[k]

func _read(p: String) -> Variant:
	return JSON.parse_string(FileAccess.get_file_as_string(p)) if FileAccess.file_exists(p) else null

func _write(p: String, d: Dictionary) -> bool:
	## write beside, then swap: a crash or a dead battery can't ruin a save
	var f := FileAccess.open(p + ".new", FileAccess.WRITE)
	if f == null: return false
	f.store_string(JSON.stringify(d))
	f.close()
	if _read(p) is Dictionary: DirAccess.copy_absolute(p, p + ".bak")   # never let a broken file replace the good copy
	return DirAccess.rename_absolute(p + ".new", p) == OK

func save_opt() -> void: _write("user://settings.json", opt)

func path(n: int) -> String: return "user://save%d.json" % n

func peek(n: int) -> Dictionary:
	for p: String in [path(n), path(n) + ".bak"]:
		var d: Variant = _read(p)
		if d is Dictionary and d.has("ver"): return d
	return {}

func fresh(n := 0) -> void:
	s = NEW.duplicate(true)
	slot = n

func load_slot(n: int) -> bool:
	var d := peek(n)
	if d.is_empty(): return false
	fresh(n)
	for k: String in d: s[k] = whole(d[k])
	if s.act < 7: s.tide = true                           # nobody has turned the sea before that
	return true

func whole(v: Variant) -> Variant:
	## JSON makes every number a float; here everything saved is a whole number, a word, a list or a table
	if v is float and v == floorf(v): return int(v)
	if v is Array: return v.map(whole)
	if v is Dictionary:
		for k: Variant in v: v[k] = whole(v[k])
	return v

func save() -> bool:
	s.when = int(Time.get_unix_time_from_system())
	return _write(path(slot), s)

func save_in(n: int) -> bool:
	## the game goes on in this slot; if it can't be written she stays with the old one
	var was := slot
	slot = n
	if save(): return true
	slot = was
	return false

func newest() -> int:
	## the slot played last, -1 = none
	var best := -1
	var t := -1
	for n in SLOTS:
		var d := peek(n)
		if d.is_empty() or str(d.get("map", "")) == "": continue
		if int(d.get("when", 0)) > t:
			t = int(d.get("when", 0))
			best = n
	return best

func clock(ticks: int) -> String:
	## time played, as hours and minutes
	var mn := mini(ticks / 3600, 99 * 60 + 59)
	return "%d:%02d" % [mn / 60, mn % 60]

func flag(k: String) -> bool: return s.flags.has(k)
func put(k: String) -> void:
	if s.flags.has(k): return
	s.flags[k] = 1
	changed.emit()
func drop(k: String) -> void:
	if s.flags.erase(k): changed.emit()
func when(c: String, sig := {}) -> bool: return Cond.ok(c, s, sig)
func item(k: String) -> bool: return k in s.items and not away(k)
func away(k: String) -> bool: return k == "cob" and s.act >= 15 and not flag("cob_back")      # Vane has him
func hand(step := 0) -> String:
	## the item on B: the chosen one, or the next she can use while that one is away ("" = none). step = 1: the one after it
	var l: Array = s.items
	var i := l.find(s.item)
	if i < 0: return ""
	var can: Array = (l.slice(i) + l.slice(0, i)).filter(func(k: String) -> bool: return not away(k))
	return can[step % can.size()] if can else ""
func gear(k: String) -> bool: return k in s.gear
func worn(k: String) -> bool: return k in s.worn
func tie(k: String) -> bool:
	## a ribbon on or off again; true = it is on now
	if worn(k): s.worn.erase(k)
	elif k in s.ribbons and s.worn.size() < RIBBONS: s.worn.append(k)
	changed.emit()
	return worn(k)

func heal(n: int) -> void:
	s.hp = clampi(s.hp + n, 0, s.max)
	changed.emit()

func tin_places() -> int: return ["tin", "tin_2", "tin_3"].filter(func(k: String) -> bool: return flag(k)).size()      # the lunch tin and its two trays: things
func tin_room() -> bool: return s.tin.size() < tin_places()

func eat(id: String) -> bool:
	## something out of the tin. False if there is none, or no need
	if not id in s.tin or s.hp >= s.max: return false
	s.tin.erase(id)
	heal(Shop.HEAL.get(id, 4))
	return true

func brass(n: int) -> void:
	s.brass = clampi(s.brass + n, 0, 9999)
	changed.emit()

func found(n: int) -> void:
	## brass that lay about: with the Magpie ribbon every fourth one counts twice
	if worn("magpie"):
		var q: int = int(s.get("odd", 0)) + n
		s.odd = q % 4
		n += q / 4
	brass(n)

func gain(kind: String, id: String, k := 1) -> bool:
	## the one way to get anything. False if she has it already. Things and shards are flags (`map`, `shard_pim`), four shards make a chime.
	## `key` (a small key) and `here` (great key, plan, needle) belong to the place she is in (`den`)
	match kind:
		"brass": brass(k); return true
		"shard":
			if flag("shard_" + id): return false
			s.flags["shard_" + id] = 1
			s.shards += 1
			if s.shards % 4 == 0: chime()
		"thing":
			if flag(id): return false
			s.flags[id] = 1
		"key": s.keys[den] = keys() + 1
		"here":
			if here(id): return false
			if not s.maps.has(den): s.maps[den] = {}
			s.maps[den][id] = 1
		"item", "gear", "ribbon", "keep":
			var l: Array = s[Cond.LISTS[kind]]
			if id in l: return false
			l.append(id)
			if kind == "item" and s.item == "": s.item = id
			if id == "songsteel": s.clapper = maxi(s.clapper, 2)
			if id == "tongue": s.clapper = 3
		_:
			push_error("gain: no kind '%s'" % kind)
			return false
	changed.emit()
	return true

func keys() -> int: return int(s.keys.get(den, 0))
func here(id: String) -> bool: return s.maps.get(den, {}).has(id)

func use_key() -> bool:
	## a small key of this place breaks off in a lock
	if keys() < 1: return false
	s.keys[den] = keys() - 1
	changed.emit()
	return true

func chime() -> void:
	## one chime more (4 points), and all of them full again
	s.max = mini(s.max + 4, 64)
	s.hp = s.max

func r(a: float, b: float) -> float: return rng.randf_range(a, b)
func ri(a: int, b: int) -> int: return rng.randi_range(a, b)
