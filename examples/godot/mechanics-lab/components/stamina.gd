extends RefCounted
## Resource transactions. Caller owns recovery timing; no automatic updates.

var capacity: int
var current: int

func _init(maximum: int = 100, initial: int = 100) -> void:
	capacity = maxi(1, maximum)
	current = clampi(initial, 0, capacity)

func can_spend(amount: int) -> bool:
	return amount > 0 and amount <= current

func spend(amount: int) -> bool:
	if not can_spend(amount):
		return false
	current -= amount
	return true

func recover(amount: int) -> int:
	if amount <= 0:
		return 0
	var applied := mini(capacity - current, amount)
	current += applied
	return applied
