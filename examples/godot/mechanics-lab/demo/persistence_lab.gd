extends Control
const Model = preload("res://demo/persistence_model.gd")
var _model = Model.new()
var _label: Label

func _ready() -> void:
	var column := VBoxContainer.new()
	add_child(column)
	column.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	column.offset_left = 32
	column.offset_top = 32
	column.offset_right = -32
	var title := Label.new()
	title.text = "PERSISTENCE LAB | Local narrative checkpoint"
	title.add_theme_font_size_override("font_size", 24)
	column.add_child(title)
	_label = Label.new()
	column.add_child(_label)
	_button(column, "Visit neighbor", _visit)
	_button(column, "Save checkpoint", _save)
	_button(column, "Reset memory (keep save)", _reset)
	_button(column, "Load checkpoint", _load)
	_refresh("No file written until Save is pressed.")

func _button(parent: VBoxContainer, caption: String, action: Callable) -> void:
	var button := Button.new()
	button.text = caption
	button.pressed.connect(action)
	parent.add_child(button)

func _visit() -> void:
	_refresh("Visited" if _model.visit() else "Quest already completed")

func _save() -> void:
	_refresh("Save: " + _model.save())

func _load() -> void:
	var result: Dictionary = _model.load_saved()
	var message: String = "Load: " + result["status"]
	if result["status"] == "ok":
		message += " | Source: %s | Schema: %d -> %d" % [result["source"], result["original_version"], result["version"]]
	_refresh(message)

func _reset() -> void:
	_model.reset_memory()
	_refresh("Memory reset; checkpoint unchanged")

func _refresh(message: String) -> void:
	var data: Dictionary = _model.snapshot()
	_label.text = "Chapter: %s | Quest: %d / 3\nPromised: %s | Relationship: %d | Tokens: %d\n%s" % [
		data["chapter_id"], data["visits"], str(data["promised"]), data["relationship"], _model.inventory.quantity("token"), message]
