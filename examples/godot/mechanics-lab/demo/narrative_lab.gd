extends Control
const Story = preload("res://components/story_state.gd")
const Dialogue = preload("res://components/dialogue.gd")
const Example = preload("res://demo/story_example.gd")
var _story = Story.new()
var _dialogue = Dialogue.new()
var _column: VBoxContainer

func _ready() -> void:
	_column = VBoxContainer.new()
	add_child(_column)
	_column.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_column.offset_left = 32
	_column.offset_top = 32
	_column.offset_right = -32
	_column.offset_bottom = -32
	_reset()

func _reset() -> void:
	_story = Story.new()
	if _dialogue.configure(Example.new().nodes(), "arrival", _story):
		_refresh()

func _refresh() -> void:
	for child in _column.get_children():
		_column.remove_child(child)
		child.queue_free()
	var label := Label.new()
	label.text = _dialogue.text()
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_column.add_child(label)
	var score := Label.new()
	score.text = "Relationship: %d" % _story.relationship("neighbor")
	_column.add_child(score)
	for choice in _dialogue.choices():
		var button := Button.new()
		button.text = choice["text"]
		button.pressed.connect(_select.bind(_dialogue.current_id(), choice["id"]))
		_column.add_child(button)
	var reset := Button.new()
	reset.text = "Restart story"
	reset.pressed.connect(_reset)
	_column.add_child(reset)

func _select(node: String, choice: String) -> void:
	if _dialogue.choose(node, choice):
		_refresh()
