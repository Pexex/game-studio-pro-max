extends RefCounted
## Single plot, one ordered day producer and shared inventory event producer.
## Crops pause out of season; no withering, regrowth or fertilizer.
const Inventory = preload("res://components/inventory.gd")
const SEASONS = ["spring", "summer", "autumn", "winter"]
var _crop: Dictionary = {}
var _growth: int = 0
var _watered: bool = false
var _next_day: int = -1

func occupied() -> bool:
	return not _crop.is_empty()

func mature() -> bool:
	return occupied() and _growth >= int(_crop["days"])

func snapshot() -> Dictionary:
	return {"crop": _crop.duplicate(true), "growth": _growth, "watered": _watered, "next_day": _next_day, "mature": mature()}

func plant(inventory: Inventory, definition: Dictionary, day: int, season: String, event_id: int) -> bool:
	if occupied() or inventory == null or day < 0 or day > 1000000:
		return false
	for key in ["seed", "produce"]:
		if typeof(definition.get(key)) != TYPE_STRING or String(definition[key]).is_empty() or String(definition[key]).length() > 64:
			return false
	for key in ["days", "yield"]:
		if typeof(definition.get(key)) != TYPE_INT or definition[key] < 1 or definition[key] > 1000:
			return false
	if typeof(definition.get("seasons")) != TYPE_ARRAY or definition["seasons"].is_empty():
		return false
	for allowed in definition["seasons"]:
		if not allowed in SEASONS:
			return false
	if not season in definition["seasons"]:
		return false
	if not inventory.transact({definition["seed"]: 1}, {}, event_id):
		return false
	_crop = definition.duplicate(true)
	_growth = 0
	_watered = false
	_next_day = day
	return true

func water(day: int) -> bool:
	if not occupied() or mature() or day != _next_day or _watered:
		return false
	_watered = true
	return true

func finish_day(day: int, season: String, rain: bool) -> bool:
	if not occupied() or day != _next_day or day > 1000000 or not season in SEASONS:
		return false
	if not mature() and season in _crop["seasons"] and (_watered or rain):
		_growth += 1
	_watered = false
	_next_day += 1
	return true

func harvest(inventory: Inventory, event_id: int) -> bool:
	if inventory == null or not mature():
		return false
	if not inventory.transact({}, {_crop["produce"]: _crop["yield"]}, event_id):
		return false
	_crop.clear()
	_growth = 0
	_watered = false
	_next_day = -1
	return true
