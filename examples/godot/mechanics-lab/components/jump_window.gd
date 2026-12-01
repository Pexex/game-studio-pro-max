extends RefCounted
## Caller supplies one observation per monotonically increasing physics tick.
## Windows are inclusive; a successful jump consumes ground eligibility and buffered input.

var coyote_ticks: int
var buffer_ticks: int
var _last_ground: int = -1
var _last_press: int = -1
var _last_tick: int = -1

func _init(coyote: int = 6, buffer: int = 6) -> void:
	coyote_ticks = maxi(0, coyote)
	buffer_ticks = maxi(0, buffer)

func step(tick: int, grounded: bool, pressed: bool) -> bool:
	if tick < 0 or tick <= _last_tick:
		return false
	_last_tick = tick
	if grounded:
		_last_ground = tick
	if pressed:
		_last_press = tick
	if _last_press >= 0 and tick - _last_press > buffer_ticks:
		_last_press = -1
	if _last_ground >= 0 and tick - _last_ground > coyote_ticks:
		_last_ground = -1
	if _last_ground >= 0 and _last_press >= 0:
		_last_ground = -1
		_last_press = -1
		return true
	return false
