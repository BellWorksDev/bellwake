extends Node
## What is saved: `s` is the running game (one of three slots), `set` the player's settings.

const VER := 1
const ITEMS := ["cob", "moorline", "bellows", "burstfish", "brinesalt", "remembrancer"]
const NEW := {"ver": VER, "act": 0, "time": 0, "hp": 16, "max": 16, "brass": 0, "shards": 0, "clapper": 1, "item": "",
	"items": [], "gear": [], "ribbons": [], "worn": [], "keeps": [], "given": [], "flags": {}, "keys": {}, "maps": {}, "bells": [], "roads": [],
	"tide": false, "map": "", "at": [0, 0], "deaths": 0, "seen": {}}
const SET0 := {"music": 0.8, "sfx": 0.9, "shake": true, "flash": true, "contrast": false, "text": 1, "easy": 1, "lcd": 0, "zoom": 0,
	"touch": 1.0, "touch_a": 0.6, "full": true, "vibrate": true, "keys": {}, "pad": {}}

signal changed                 # health, brass, item... : the HUD redraws

var s: Dictionary = NEW.duplicate(true)
var opt: Dictionary = SET0.duplicate(true)
var slot := 0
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
	for k: String in d: s[k] = d[k]
	for k: String in ["act", "time", "hp", "max", "brass", "shards", "clapper", "deaths"]: s[k] = int(s[k])
	return true

func save() -> bool: return _write(path(slot), s)

func flag(k: String) -> bool: return s.flags.has(k)
func put(k: String) -> void: s.flags[k] = 1
func item(k: String) -> bool: return k in s.items
func gear(k: String) -> bool: return k in s.gear
func worn(k: String) -> bool: return k in s.worn

func heal(n: int) -> void:
	s.hp = clampi(s.hp + n, 0, s.max)
	changed.emit()

func brass(n: int) -> void:
	s.brass = clampi(s.brass + n, 0, 9999)
	changed.emit()

func r(a: float, b: float) -> float: return rng.randf_range(a, b)
func ri(a: int, b: int) -> int: return rng.randi_range(a, b)
