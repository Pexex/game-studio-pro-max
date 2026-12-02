extends RefCounted
## Explicit fixed roster order; caller owns initiative sorting and removal.
var _ids: Array[String] = []
var _index: int = 0
var _round: int = 0
var _serial: int = -1

func configure(ids: Array) -> bool:
	if ids.is_empty() or ids.size() > 32:
		return false
	var next: Array[String] = []
	for id in ids:
		if typeof(id) != TYPE_STRING or String(id).is_empty() or String(id).length() > 64 or next.has(id):
			return false
		next.append(id)
	_ids = next
	_index = 0
	_round = 1
	_serial += 1
	return true

func current() -> String:
	return "" if _ids.is_empty() else _ids[_index]

func round_number() -> int:
	return _round

func serial() -> int:
	return _serial

func advance(expected_serial: int) -> bool:
	if _ids.is_empty() or expected_serial != _serial:
		return false
	_index = (_index + 1) % _ids.size()
	if _index == 0:
		_round += 1
	_serial += 1
	return true
