extends RefCounted
## One effect per ID; reapplication replaces modifier and refreshes duration.
## Caller supplies a monotonic integer tick. Expiry is exclusive.
var _effects: Dictionary = {}
var _tick: int = 0

func advance(now: int) -> bool:
	if now < _tick or now > 1000000000:
		return false
	_tick = now
	for id in _effects.keys():
		if int(_effects[id]["expires"]) <= now:
			_effects.erase(id)
	return true

func apply(id: String, stat: String, amount: int, duration: int) -> bool:
	if id.is_empty() or id.length() > 64 or not stat in ["attack", "defense", "speed"]:
		return false
	if amount < -1000 or amount > 1000 or duration < 1 or duration > 1000000:
		return false
	if not _effects.has(id) and _effects.size() >= 128:
		return false
	_effects[id] = {"stat": stat, "amount": amount, "expires": _tick + duration}
	return true

func remove(id: String) -> bool:
	return _effects.erase(id)

func modifier(stat: String) -> int:
	var total: int = 0
	for effect in _effects.values():
		if effect["stat"] == stat:
			total += int(effect["amount"])
	return total
