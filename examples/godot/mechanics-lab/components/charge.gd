extends RefCounted
## Press, accumulate fixed ticks, release once, or cancel without an action.

var limit: int
var elapsed: int = 0
var active: bool = false

func _init(max_ticks: int = 60) -> void:
	limit = maxi(1, max_ticks)

func begin() -> bool:
	if active:
		return false
	elapsed = 0
	active = true
	return true

func advance() -> void:
	if active:
		elapsed = mini(limit, elapsed + 1)

func ratio() -> float:
	return float(elapsed) / float(limit) if active else 0.0

func release() -> int:
	if not active:
		return -1
	var value := elapsed
	cancel()
	return value

func cancel() -> void:
	active = false
	elapsed = 0
