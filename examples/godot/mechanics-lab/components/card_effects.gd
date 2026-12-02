extends RefCounted
## Bounded FIFO queue for two declarative effects. No executable card scripts.
## Effects resolve in order, stop on enemy defeat and clear the queue.
var _queue: Array[Dictionary] = []

func enqueue_batch(effects: Array) -> bool:
	if effects.is_empty() or effects.size() + _queue.size() > 32:
		return false
	var pending: Array[Dictionary] = []
	for effect in effects:
		if typeof(effect) != TYPE_DICTIONARY:
			return false
		var kind = effect.get("kind")
		var amount = effect.get("amount")
		if typeof(kind) != TYPE_STRING or not (kind in ["damage_enemy", "heal_player"]):
			return false
		if typeof(amount) != TYPE_INT or amount < 1 or amount > 1000:
			return false
		pending.append({"kind": kind, "amount": amount})
	_queue.append_array(pending)
	return true

func pending_count() -> int:
	return _queue.size()

func resolve(player_hp: int, player_max: int, enemy_hp: int) -> Dictionary:
	if player_max < 1 or player_max > 1000000 or player_hp < 1 or player_hp > player_max or enemy_hp < 1 or enemy_hp > 1000000:
		return {}
	var applied: int = 0
	for effect in _queue:
		if effect["kind"] == "damage_enemy":
			enemy_hp = maxi(0, enemy_hp - int(effect["amount"]))
		else:
			player_hp = mini(player_max, player_hp + int(effect["amount"]))
		applied += 1
		if enemy_hp == 0:
			break
	var skipped: int = _queue.size() - applied
	_queue.clear()
	return {"player_hp": player_hp, "enemy_hp": enemy_hp, "applied": applied, "skipped": skipped}
