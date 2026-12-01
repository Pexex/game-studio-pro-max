extends RefCounted
## Local relationship scores and flags. No persistence or concurrent writers.
var _flags: Dictionary = {}
var _relationships: Dictionary = {}

func flag(id: String) -> bool:
	return bool(_flags.get(id, false))

func relationship(id: String) -> int:
	return int(_relationships.get(id, 0))

func apply(flags: Dictionary, changes: Dictionary) -> bool:
	for id in flags:
		if typeof(id) != TYPE_STRING or String(id).is_empty() or typeof(flags[id]) != TYPE_BOOL:
			return false
	for id in changes:
		if typeof(id) != TYPE_STRING or String(id).is_empty() or typeof(changes[id]) != TYPE_INT:
			return false
		if absi(int(changes[id])) > 100:
			return false
	for id in flags:
		_flags[id] = flags[id]
	for id in changes:
		_relationships[id] = clampi(relationship(id) + int(changes[id]), -100, 100)
	return true
