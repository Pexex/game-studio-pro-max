extends SceneTree
const Jump = preload("res://components/jump_window.gd")
const Inventory = preload("res://components/inventory.gd")
const Recipe = preload("res://components/recipe.gd")

var failures: int = 0
var checks: int = 0

func check(condition: bool, description: String) -> void:
	checks += 1
	if not condition:
		failures += 1
		push_error(description)

func _initialize() -> void:
	var jump = Jump.new(2, 2)
	check(not jump.step(0, true, false), "grounded without input")
	check(jump.step(2, false, true), "coyote inclusive boundary")
	check(not jump.step(3, false, true), "no second airborne jump")
	check(jump.step(4, true, false), "buffered input on landing")
	check(not jump.step(4, true, true), "duplicate tick rejected")
	jump = Jump.new(2, 2)
	jump.step(0, true, false)
	check(not jump.step(3, false, true), "expired coyote window")
	check(not jump.step(6, true, false), "expired input buffer")
	jump = Jump.new(0, 0)
	check(jump.step(0, true, true), "zero windows allow same-tick jump")
	check(not jump.step(1, false, true), "zero coyote")
	check(not jump.step(2, true, false), "zero buffer")

	var inv = Inventory.new(5)
	var recipe = Recipe.new()
	check(inv.transact({}, {"wood": 5}, 1) and inv.used() == 5, "exact capacity")
	check(not inv.transact({}, {"wood": 1}, 2) and inv.quantity("wood") == 5, "overflow atomic")
	check(not inv.transact({"stone": 1}, {"board": 1}, 2) and inv.used() == 5, "missing ingredient atomic")
	check(recipe.craft(inv, {"wood": 2}, {"board": 1}, 2), "craft into full inventory after consuming")
	check(inv.quantity("wood") == 3 and inv.quantity("board") == 1 and inv.used() == 4, "craft conservation")
	check(not recipe.craft(inv, {"wood": 2}, {"board": 1}, 2), "duplicate transaction")
	check(not inv.transact({}, {"wood": 0}, 3), "zero quantity")
	check(not inv.transact({}, {"wood": -1}, 3), "negative quantity")
	check(not inv.transact({}, {"wood": 1.5}, 3), "fractional quantity")
	check(not inv.transact({}, {"": 1}, 3), "empty item ID")
	check(not recipe.craft(inv, {"wood": 1}, {"board": 4}, 3) and inv.quantity("wood") == 3, "output overflow rolls back inputs")
	var copy: Dictionary = inv.snapshot()
	copy["wood"] = 999
	check(inv.quantity("wood") == 3, "snapshot isolated")
	check(not recipe.craft(inv, {}, {"board": 1}, 3), "empty ingredient recipe rejected")
	check(inv.transact({"board": 1}, {}, 3) and inv.quantity("board") == 0, "remove last item")
	check(not inv.snapshot().has("board"), "empty item removed")
	print("Platformer & Inventory: %d checks, %d failures" % [checks, failures])
	quit(0 if failures == 0 else 1)
