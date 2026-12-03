extends RefCounted
## Validate a deck and assign a unique local instance ID to each copy.
## Empty result means invalid. Definitions are trusted local author data.

func build(counts: Dictionary, definitions: Dictionary, minimum: int = 4, maximum: int = 12, copy_limit: int = 4) -> Dictionary:
	if minimum < 1 or maximum < minimum or maximum > 100 or copy_limit < 1 or copy_limit > 100:
		return {}
	var total: int = 0
	for id in counts:
		if typeof(id) != TYPE_STRING or String(id).is_empty() or String(id).length() > 64 or not definitions.has(id):
			return {}
		var count = counts[id]
		if typeof(count) != TYPE_INT or count < 1 or count > copy_limit:
			return {}
		total += int(count)
		if total > maximum:
			return {}
	if total < minimum:
		return {}
	var names: Array = counts.keys()
	names.sort()
	var instances: Dictionary = {}
	var serial: int = 0
	for id in names:
		for i in range(int(counts[id])):
			serial += 1
			instances["card_%d" % serial] = id
	return instances
