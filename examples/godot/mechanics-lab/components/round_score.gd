extends RefCounted
## Single-player round with monotonic scoring events and a fixed target.

var goal: int
var points: int = 0
var _last_event: int = -1

func _init(target_points: int = 3) -> void:
	goal = maxi(1, target_points)

func finished() -> bool:
	return points >= goal

func record(amount: int, event_id: int) -> bool:
	if finished() or amount <= 0 or event_id < 0 or event_id <= _last_event:
		return false
	_last_event = event_id
	points += mini(goal - points, amount)
	return true
