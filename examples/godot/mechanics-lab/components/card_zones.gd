extends RefCounted
## Draw pile, hand and discard. Unique instance IDs, no implicit card creation.
## Seeded local RNG; replay is scoped to the same Godot version and action sequence.
var _draw: Array[String] = []
var _hand: Array[String] = []
var _discard: Array[String] = []
var _rng := RandomNumberGenerator.new()
var _hand_limit: int = 5

func configure(cards: Array, seed_value: int, hand_limit: int = 5) -> bool:
	if cards.is_empty() or cards.size() > 100 or seed_value < 0 or hand_limit < 1 or hand_limit > 100:
		return false
	var seen: Dictionary = {}
	var pile: Array[String] = []
	for id in cards:
		if typeof(id) != TYPE_STRING or String(id).is_empty() or seen.has(id):
			return false
		seen[id] = true
		pile.append(id)
	_draw = pile
	_hand.clear()
	_discard.clear()
	_hand_limit = hand_limit
	_rng.seed = seed_value
	_shuffle(_draw)
	return true

func _shuffle(pile: Array[String]) -> void:
	for i in range(pile.size() - 1, 0, -1):
		var j: int = _rng.randi_range(0, i)
		var temp: String = pile[i]
		pile[i] = pile[j]
		pile[j] = temp

func draw_one() -> String:
	if _hand.size() >= _hand_limit:
		return ""
	if _draw.is_empty():
		if _discard.is_empty():
			return ""
		_draw.assign(_discard)
		_discard.clear()
		_shuffle(_draw)
	var id: String = _draw.pop_back()
	_hand.append(id)
	return id

func has_in_hand(id: String) -> bool:
	return _hand.has(id)

func discard_card(id: String) -> bool:
	if not _hand.has(id):
		return false
	_hand.erase(id)
	_discard.append(id)
	return true

func discard_hand() -> void:
	_discard.append_array(_hand)
	_hand.clear()

func snapshot() -> Dictionary:
	return {"draw": _draw.duplicate(), "hand": _hand.duplicate(), "discard": _discard.duplicate()}
