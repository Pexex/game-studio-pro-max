extends RefCounted
## Integer item-unit capacity, not slots or weight. One ordered transaction producer.
## No save/load, concurrent writers or authoritative network state.

var _capacity: int
var _items: Dictionary = {}
var _last_event: int = -1

func _init(capacity: int = 20) -> void:
	_capacity = clampi(capacity, 1, 1000000)

func capacity() -> int:
	return _capacity

func quantity(item: String) -> int:
	return int(_items.get(item, 0))

func used() -> int:
	var total: int = 0
	for count in _items.values():
		total += int(count)
	return total

func snapshot() -> Dictionary:
	return _items.duplicate()

func _valid_quantities(values: Dictionary) -> bool:
	if values.size() > 128:
		return false
	for key in values:
		if typeof(key) != TYPE_STRING or String(key).is_empty() or String(key).length() > 64:
			return false
		var amount = values[key]
		if typeof(amount) != TYPE_INT or amount <= 0 or amount > 1000000:
			return false
	return true

func transact(remove: Dictionary, add: Dictionary, event_id: int) -> bool:
	if event_id < 0 or event_id <= _last_event or (remove.is_empty() and add.is_empty()):
		return false
	if not _valid_quantities(remove) or not _valid_quantities(add):
		return false
	var next: Dictionary = _items.duplicate()
	for key in remove:
		var available: int = int(next.get(key, 0))
		var requested: int = int(remove[key])
		if available < requested:
			return false
		if available == requested:
			next.erase(key)
		else:
			next[key] = available - requested
	var total: int = 0
	for count in next.values():
		total += int(count)
	for key in add:
		var amount: int = int(add[key])
		total += amount
		if total > _capacity:
			return false
		next[key] = int(next.get(key, 0)) + amount
	_items = next
	_last_event = event_id
	return true
