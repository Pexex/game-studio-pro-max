extends RefCounted
## Single-player synchronous encounter. No interrupts, priority stack or multiplayer.
const Rules = preload("res://components/deck_rules.gd")
const Zones = preload("res://components/card_zones.gd")
const Costs = preload("res://components/card_costs.gd")
const Effects = preload("res://components/card_effects.gd")

const DEFINITIONS = {
	"strike": {"name": "Strike", "cost": 1, "effects": [{"kind": "damage_enemy", "amount": 6}]},
	"mend": {"name": "Mend", "cost": 1, "effects": [{"kind": "heal_player", "amount": 4}]},
	"heavy": {"name": "Heavy strike", "cost": 2, "effects": [{"kind": "damage_enemy", "amount": 10}]}
}
const PLAYER_MAX: int = 20
var _instances: Dictionary = {}
var _zones = Zones.new()
var _costs = Costs.new(3)
var _effects = Effects.new()
var player_hp: int = 20
var enemy_hp: int = 18
var turn: int = 0
var revision: int = 0
var _started: bool = false

func setup(counts: Dictionary, seed_value: int) -> bool:
	var instances: Dictionary = Rules.new().build(counts, DEFINITIONS)
	var zones = Zones.new()
	if instances.is_empty() or not zones.configure(instances.keys(), seed_value, 5):
		return false
	_instances = instances
	_zones = zones
	_costs = Costs.new(3)
	_effects = Effects.new()
	player_hp = PLAYER_MAX
	enemy_hp = 18
	turn = 0
	revision += 1
	_started = true
	_begin_turn()
	return true

func _begin_turn() -> void:
	_costs.begin_turn(turn)
	for i in range(3):
		_zones.draw_one()

func finished() -> bool:
	return not _started or player_hp == 0 or enemy_hp == 0

func energy() -> int:
	return _costs.remaining()

func zones() -> Dictionary:
	return _zones.snapshot()

func hand() -> Array:
	var rows: Array = []
	for id in _zones.snapshot()["hand"]:
		var card: Dictionary = DEFINITIONS[_instances[id]]
		rows.append({"id": id, "name": card["name"], "cost": card["cost"]})
	return rows

func play(id: String, expected_revision: int) -> bool:
	if finished() or expected_revision != revision or not _zones.has_in_hand(id):
		return false
	var card: Dictionary = DEFINITIONS[_instances[id]]
	var cost: int = card["cost"]
	if not _costs.can_pay(cost):
		return false
	if not _effects.enqueue_batch(card["effects"]):
		return false
	# All preconditions checked. Single synchronous owner, no callbacks between mutations.
	_costs.pay(cost)
	_zones.discard_card(id)
	var result: Dictionary = _effects.resolve(player_hp, PLAYER_MAX, enemy_hp)
	player_hp = result["player_hp"]
	enemy_hp = result["enemy_hp"]
	revision += 1
	return true

func end_turn(expected_revision: int) -> bool:
	if finished() or expected_revision != revision:
		return false
	_zones.discard_hand()
	player_hp = maxi(0, player_hp - 3)
	revision += 1
	if player_hp > 0:
		turn += 1
		_begin_turn()
	return true
