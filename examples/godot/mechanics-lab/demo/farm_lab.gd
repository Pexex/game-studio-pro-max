extends Control
const Farm = preload("res://demo/farm_model.gd")
var _farm = Farm.new()
var _label: Label

func _ready() -> void:
	var column := VBoxContainer.new()
	add_child(column)
	column.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	column.offset_left = 32
	column.offset_top = 32
	column.offset_right = -32
	var title := Label.new()
	title.text = "FARM LAB | Plant, water, grow, harvest"
	title.add_theme_font_size_override("font_size", 24)
	column.add_child(title)
	_label = Label.new()
	column.add_child(_label)
	_button(column, "Plant bean seed", _plant)
	_button(column, "Water plot", _water)
	_button(column, "End day", _advance)
	_button(column, "Harvest beans", _harvest)
	_button(column, "Discard one bean", _discard)
	_button(column, "Restart farm", _reset)
	_refresh("Ready")

func _button(parent: VBoxContainer, caption: String, action: Callable) -> void:
	var button := Button.new()
	button.text = caption
	button.pressed.connect(action)
	parent.add_child(button)

func _plant() -> void:
	_refresh("Planted" if _farm.plant() else "Cannot plant")

func _water() -> void:
	_refresh("Watered" if _farm.water() else "Cannot water")

func _advance() -> void:
	_refresh("Next day" if _farm.advance_day() else "Cannot advance")

func _harvest() -> void:
	_refresh("Harvested" if _farm.harvest() else "Not mature or inventory full")

func _discard() -> void:
	_refresh("Discarded" if _farm.discard_produce() else "No beans")

func _reset() -> void:
	_farm = Farm.new()
	_refresh("Restarted")

func _refresh(message: String) -> void:
	var p: Dictionary = _farm.plot.snapshot()
	_label.text = "Year %d | %s %d | Weather: %s\nPlot: %s | Growth: %d / 3 | Watered: %s\nSeeds: %d | Beans: %d | Inventory: %d / %d\n%s" % [
		_farm.calendar.year(), _farm.calendar.season(), _farm.calendar.day_of_season(),
		_farm.weather.state(_farm.calendar.day(), _farm.calendar.season()),
		"mature" if p["mature"] else ("planted" if _farm.plot.occupied() else "empty"),
		p["growth"], str(p["watered"]), _farm.inventory.quantity("bean_seed"),
		_farm.inventory.quantity("bean"), _farm.inventory.used(), _farm.inventory.capacity(), message]
