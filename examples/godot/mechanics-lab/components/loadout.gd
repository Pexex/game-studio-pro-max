extends RefCounted
## Fixed slots, additive integer modifiers. No inventory ownership or item transfer.
var _slots: Dictionary = {"weapon": {}, "armor": {}, "accessory": {}}
var _base: Dictionary = {"attack": 10, "defense": 5, "speed": 10}

func equip(slot: String, modifiers: Dictionary) -> bool:
	if not _slots.has(slot):
		return false
	for key in modifiers:
		if not _base.has(key) or typeof(modifiers[key]) != TYPE_INT:
			return false
		if modifiers[key] < -1000 or modifiers[key] > 1000:
			return false
	_slots[slot] = modifiers.duplicate()
	return true

func unequip(slot: String) -> bool:
	return equip(slot, {})

func stat(id: String) -> int:
	if not _base.has(id):
		return 0
	var value: int = _base[id]
	for mods in _slots.values():
		value += int(mods.get(id, 0))
	return maxi(0, value)
