extends RefCounted
## Instant crafting: all ingredients and outputs commit together.
## The caller owns recipe unlocks, station eligibility and event IDs.
const Inventory = preload("res://components/inventory.gd")

func craft(inventory: Inventory, ingredients: Dictionary, outputs: Dictionary, event_id: int) -> bool:
	if inventory == null or ingredients.is_empty() or outputs.is_empty():
		return false
	return inventory.transact(ingredients, outputs, event_id)
