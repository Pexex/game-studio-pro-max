extends RefCounted
## Single integer resource pool; refill once per increasing turn.
var _capacity: int
var _remaining: int = 0
var _turn: int = -1

func _init(capacity: int = 3) -> void:
	_capacity = clampi(capacity, 0, 1000)

func begin_turn(turn: int) -> bool:
	if turn < 0 or turn <= _turn:
		return false
	_turn = turn
	_remaining = _capacity
	return true

func remaining() -> int:
	return _remaining

func can_pay(cost: int) -> bool:
	return _turn >= 0 and cost >= 0 and cost <= _remaining

func pay(cost: int) -> bool:
	if not can_pay(cost):
		return false
	_remaining -= cost
	return true
