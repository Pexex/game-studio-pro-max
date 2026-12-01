extends RefCounted
## Integer ticks from one monotonic, caller-owned simulation clock.

var duration: int
var ready_tick: int = 0

func _init(duration_ticks: int = 30) -> void:
	duration = maxi(1, duration_ticks)

func ready(now: int) -> bool:
	return now >= ready_tick

func remaining(now: int) -> int:
	return maxi(0, ready_tick - now)

func commit(now: int) -> bool:
	if now < 0 or not ready(now):
		return false
	ready_tick = now + duration
	return true
