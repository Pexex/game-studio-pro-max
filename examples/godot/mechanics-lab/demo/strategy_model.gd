extends RefCounted
const Grid = preload("res://components/tactical_grid.gd")
const Sight = preload("res://components/grid_visibility.gd")
const Turns = preload("res://components/turn_cycle.gd")
const Budget = preload("res://components/card_costs.gd")
const SIZE = Vector2i(8, 6)
var grid = Grid.new()
var sight = Sight.new()
var turns = Turns.new()
var budget = Budget.new(4)
var positions: Dictionary = {"blue": Vector2i(1, 2), "red": Vector2i(6, 2)}
var hp: Dictionary = {"blue": 3, "red": 3}
var revision: int = 0

func _init() -> void:
	grid.configure(SIZE, [Vector2i(3, 1), Vector2i(3, 2), Vector2i(3, 3)])
	turns.configure(["blue", "red"])
	budget.begin_turn(turns.serial())

func opponent() -> String:
	return "red" if turns.current() == "blue" else "blue"

func finished() -> bool:
	return hp["blue"] == 0 or hp["red"] == 0

func route_to(cell: Vector2i) -> Array[Vector2i]:
	return grid.path(positions[turns.current()], cell, [positions[opponent()]])

func move_to(cell: Vector2i, expected_revision: int) -> bool:
	if finished() or expected_revision != revision:
		return false
	var route: Array[Vector2i] = route_to(cell)
	var cost: int = route.size() - 1
	if cost <= 0 or not budget.pay(cost):
		return false
	positions[turns.current()] = cell
	revision += 1
	return true

func can_attack() -> bool:
	var a: Vector2i = positions[turns.current()]
	var b: Vector2i = positions[opponent()]
	var distance: int = absi(a.x - b.x) + absi(a.y - b.y)
	return not finished() and distance <= 3 and sight.visible(grid, a, b) and budget.can_pay(2)

func attack(expected_revision: int) -> bool:
	if expected_revision != revision or not can_attack():
		return false
	budget.pay(2)
	hp[opponent()] -= 1
	revision += 1
	return true

func end_turn(expected_revision: int) -> bool:
	if finished() or expected_revision != revision or not turns.advance(turns.serial()):
		return false
	budget.begin_turn(turns.serial())
	revision += 1
	return true
