extends RefCounted
## Integer HP. Strictly increasing accepted event IDs within one target lifetime.

var capacity: int
var hp: int
var _last_event: int = -1

func _init(max_hp: int = 100) -> void:
	capacity = maxi(1, max_hp)
	hp = capacity

func defeated() -> bool:
	return hp == 0

func damage(amount: int, event_id: int) -> int:
	if amount <= 0 or event_id < 0 or event_id <= _last_event or defeated():
		return 0
	_last_event = event_id
	var applied := mini(hp, amount)
	hp -= applied
	return applied

func heal(amount: int) -> int:
	if amount <= 0 or defeated():
		return 0
	var applied := mini(capacity - hp, amount)
	hp += applied
	return applied
