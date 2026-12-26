extends Node
## Input: keyboard, pad, touch and test scripts all end up as ten GBA-like buttons, read once per game tick by poll().

const ACTS := ["up", "down", "left", "right", "a", "b", "r", "l", "start", "select"]
const KEYS0 := {"up": [KEY_UP, KEY_W], "down": [KEY_DOWN, KEY_S], "left": [KEY_LEFT, KEY_A], "right": [KEY_RIGHT, KEY_D],
	"a": [KEY_Z, KEY_J], "b": [KEY_X, KEY_K], "r": [KEY_C, KEY_L, KEY_SHIFT], "l": [KEY_Q, KEY_I],
	"start": [KEY_ENTER, KEY_ESCAPE], "select": [KEY_M, KEY_TAB]}
const PAD0 := {"up": [JOY_BUTTON_DPAD_UP], "down": [JOY_BUTTON_DPAD_DOWN], "left": [JOY_BUTTON_DPAD_LEFT], "right": [JOY_BUTTON_DPAD_RIGHT],
	"a": [JOY_BUTTON_A], "b": [JOY_BUTTON_B, JOY_BUTTON_X], "r": [JOY_BUTTON_RIGHT_SHOULDER, JOY_BUTTON_Y], "l": [JOY_BUTTON_LEFT_SHOULDER],
	"start": [JOY_BUTTON_START], "select": [JOY_BUTTON_BACK]}
const DEAD := 0.45

signal device_changed(d: String)
signal raw_key(code: int)          # for the remapping screen
signal raw_pad(button: int)

var keys := {}
var pad := {}
var device := "key"                # key, pad, touch
var held := {}
var just := {}
var gone := {}                     # released this tick
var time := {}                     # ticks held
var touch := {}                    # set by the touch controls
var script_on := false             # tests drive the game through `scr`
var scr := {}
var _down := {}                    # action -> {source: true}
var _latch := {}
var _axis := Vector2.ZERO

func _enter_tree() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	reset_binds()
	for a: String in ACTS:
		held[a] = false; just[a] = false; gone[a] = false; time[a] = 0; _down[a] = {}

func reset_binds() -> void:
	keys = KEYS0.duplicate(true)
	pad = PAD0.duplicate(true)

func _dev(d: String) -> void:
	if d != device:
		device = d
		device_changed.emit(d)

func _press(a: String, src: Variant, on: bool) -> void:
	if on: _down[a][src] = true; _latch[a] = true
	else: _down[a].erase(src)

func _input(e: InputEvent) -> void:
	if e is InputEventKey and not e.echo:
		var k: int = e.physical_keycode if e.physical_keycode else e.keycode
		if e.pressed: _dev("key"); raw_key.emit(k)
		for a: String in ACTS:
			if k in keys[a]: _press(a, k, e.pressed)
	elif e is InputEventJoypadButton:
		if e.pressed: _dev("pad"); raw_pad.emit(e.button_index)
		for a: String in ACTS:
			if e.button_index in pad[a]: _press(a, -1 - e.button_index, e.pressed)
	elif e is InputEventJoypadMotion and e.axis <= JOY_AXIS_LEFT_Y:
		if e.axis == JOY_AXIS_LEFT_X: _axis.x = e.axis_value
		else: _axis.y = e.axis_value
		var v := Vector2.ZERO
		if _axis.length() > DEAD:
			_dev("pad")
			v = Vector2.from_angle(snappedf(_axis.angle(), PI / 4)).round()
		_press("left", "ax", v.x < 0); _press("right", "ax", v.x > 0)
		_press("up", "ax", v.y < 0); _press("down", "ax", v.y > 0)
	elif e is InputEventScreenTouch and e.pressed: _dev("touch")

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_WM_WINDOW_FOCUS_OUT: release_all()
	elif what == NOTIFICATION_WM_GO_BACK_REQUEST: _latch["start"] = true

func release_all() -> void:
	for a: String in ACTS:
		if _down.has(a): _down[a].clear()
	touch.clear(); _latch.clear(); _axis = Vector2.ZERO

func poll() -> void:
	for a: String in ACTS:
		var on: bool = scr.get(a, false) if script_on else (not _down[a].is_empty() or _latch.has(a) or touch.get(a, false))
		just[a] = on and not held[a]
		gone[a] = held[a] and not on
		time[a] = time[a] + 1 if on else 0
		held[a] = on
	_latch.clear()

func eat(a: String) -> void: just[a] = false      # nobody else may react to this press

func dir() -> Vector2:
	return Vector2(int(held.right) - int(held.left), int(held.down) - int(held.up))

func rep(a: String) -> bool:
	## a press, then repeats while held: for menus
	return just[a] or (time[a] > 22 and time[a] % 6 == 0)
