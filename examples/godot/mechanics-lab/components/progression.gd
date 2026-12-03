extends RefCounted
## Cumulative XP, fixed thresholds, ordered successful grant IDs.
var _thresholds: Array[int] = [100, 250, 500]
var _xp: int = 0
var _last_event: int = -1

func configure(thresholds: Array) -> bool:
	if _xp != 0 or _last_event >= 0 or thresholds.size() > 100 or thresholds.is_empty():
		return false
	var next: Array[int] = []
	var previous: int = 0
	for value in thresholds:
		if typeof(value) != TYPE_INT or value <= previous or value > 1000000000:
			return false
		next.append(value)
		previous = value
	_thresholds = next
	return true

func grant(amount: int, event_id: int) -> bool:
	if amount <= 0 or amount > 1000000000 or event_id < 0 or event_id <= _last_event:
		return false
	_xp = mini(1000000000, _xp + amount)
	_last_event = event_id
	return true

func xp() -> int:
	return _xp

func level() -> int:
	var result: int = 1
	for threshold in _thresholds:
		if _xp >= threshold:
			result += 1
	return result

func next_threshold() -> int:
	for threshold in _thresholds:
		if threshold > _xp:
			return threshold
	return -1
