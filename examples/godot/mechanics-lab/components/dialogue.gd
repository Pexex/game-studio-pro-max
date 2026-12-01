extends RefCounted
## Trusted author data, validated before use. Choices are addressed by ID, not visible index.
const Story = preload("res://components/story_state.gd")
var _nodes: Dictionary = {}
var _current: String = ""
var _story: Story

func configure(nodes: Dictionary, start: String, story: Story) -> bool:
	if story == null or not nodes.has(start) or start.is_empty() or nodes.size() > 500:
		return false
	for id in nodes:
		if typeof(id) != TYPE_STRING or String(id).is_empty() or typeof(nodes[id]) != TYPE_DICTIONARY:
			return false
		var node: Dictionary = nodes[id]
		if typeof(node.get("text")) != TYPE_STRING or typeof(node.get("choices")) != TYPE_ARRAY:
			return false
		var seen: Dictionary = {}
		for entry in node["choices"]:
			if typeof(entry) != TYPE_DICTIONARY:
				return false
			var choice: Dictionary = entry
			for key in ["id", "text", "next"]:
				if typeof(choice.get(key)) != TYPE_STRING:
					return false
			if choice["id"].is_empty() or seen.has(choice["id"]) or not nodes.has(choice["next"]):
				return false
			seen[choice["id"]] = true
			for key in ["requires", "flags", "relationships"]:
				if typeof(choice.get(key, {})) != TYPE_DICTIONARY:
					return false
			for key in ["requires", "flags"]:
				for flag_id in choice.get(key, {}):
					if typeof(flag_id) != TYPE_STRING or String(flag_id).is_empty() or typeof(choice[key][flag_id]) != TYPE_BOOL:
						return false
			for person in choice.get("relationships", {}):
				var value = choice["relationships"][person]
				if typeof(person) != TYPE_STRING or String(person).is_empty() or typeof(value) != TYPE_INT or value < -100 or value > 100:
					return false
	_nodes = nodes.duplicate(true)
	_current = start
	_story = story
	return true

func current_id() -> String:
	return _current

func text() -> String:
	return String(_nodes.get(_current, {}).get("text", ""))

func choices() -> Array:
	var available: Array = []
	if _story == null:
		return available
	for choice in _nodes[_current]["choices"]:
		var allowed: bool = true
		for id in choice.get("requires", {}):
			if _story.flag(id) != choice["requires"][id]:
				allowed = false
		if allowed:
			available.append({"id": choice["id"], "text": choice["text"]})
	return available

func choose(expected_node: String, choice_id: String) -> bool:
	if _story == null or expected_node != _current:
		return false
	for visible in choices():
		if visible["id"] != choice_id:
			continue
		for choice in _nodes[_current]["choices"]:
			if choice["id"] == choice_id:
				if not _story.apply(choice.get("flags", {}), choice.get("relationships", {})):
					return false
				_current = choice["next"]
				return true
	return false
