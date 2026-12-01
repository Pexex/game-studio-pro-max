extends Control
const Inventory = preload("res://components/inventory.gd")
const Recipe = preload("res://components/recipe.gd")

var _inventory = Inventory.new(12)
var _recipe = Recipe.new()
var _event: int = 0
var _label: Label

func _ready() -> void:
	var column := VBoxContainer.new()
	add_child(column)
	column.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	column.offset_left = 32
	column.offset_top = 32
	column.offset_right = -32
	column.offset_bottom = -32
	var title := Label.new()
	title.text = "INVENTORY LAB | Gather, craft, discard"
	title.add_theme_font_size_override("font_size", 26)
	column.add_child(title)
	_label = Label.new()
	column.add_child(_label)
	_button(column, "Gather wood (+2)", _gather)
	_button(column, "Craft board (2 wood -> 1 board)", _craft)
	_button(column, "Discard board (-1)", _discard)
	_button(column, "Reset", _reset)
	_refresh("Ready")

func _button(parent: VBoxContainer, caption: String, action: Callable) -> void:
	var button := Button.new()
	button.text = caption
	button.pressed.connect(action)
	parent.add_child(button)

func _gather() -> void:
	_event += 1
	_refresh("Gathered" if _inventory.transact({}, {"wood": 2}, _event) else "Capacity exceeded")

func _craft() -> void:
	_event += 1
	_refresh("Crafted" if _recipe.craft(_inventory, {"wood": 2}, {"board": 1}, _event) else "Missing ingredients or capacity")

func _discard() -> void:
	_event += 1
	_refresh("Discarded" if _inventory.transact({"board": 1}, {}, _event) else "No board")

func _reset() -> void:
	_inventory = Inventory.new(12)
	_event = 0
	_refresh("Reset")

func _refresh(message: String) -> void:
	_label.text = "Wood: %d | Boards: %d | Units: %d / %d\n%s" % [
		_inventory.quantity("wood"), _inventory.quantity("board"), _inventory.used(), _inventory.capacity(), message]
