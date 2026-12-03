extends Control
const Model = preload("res://demo/strategy_model.gd")
var _model = Model.new()
var _column: VBoxContainer
var _message: String = "Choose a destination or click the opponent."

func _ready() -> void:
	_column = VBoxContainer.new()
	add_child(_column)
	_column.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_column.offset_left = 24
	_column.offset_top = 24
	_column.offset_right = -24
	_refresh()

func _refresh() -> void:
	for child in _column.get_children():
		_column.remove_child(child)
		child.queue_free()
	var label := Label.new()
	label.text = "STRATEGY LAB | Round %d | %s turn | AP %d / 4\nBlue HP %d | Red HP %d | %s" % [
		_model.turns.round_number(), _model.turns.current(), _model.budget.remaining(),
		_model.hp["blue"], _model.hp["red"], _message]
	_column.add_child(label)
	var cells := GridContainer.new()
	cells.columns = Model.SIZE.x
	_column.add_child(cells)
	for y in range(Model.SIZE.y):
		for x in range(Model.SIZE.x):
			var cell := Vector2i(x, y)
			var button := Button.new()
			button.custom_minimum_size = Vector2(64, 48)
			if cell == _model.positions[_model.turns.current()]:
				button.text = _model.turns.current().capitalize()
				button.disabled = true
			elif cell == _model.positions[_model.opponent()]:
				button.text = _model.opponent().capitalize()
				button.disabled = not _model.can_attack()
			elif not _model.grid.open(cell):
				button.text = "Wall"
				button.disabled = true
			else:
				var route: Array[Vector2i] = _model.route_to(cell)
				var cost: int = route.size() - 1
				button.text = str(cost) if cost > 0 and cost <= _model.budget.remaining() else "-"
				button.disabled = cost <= 0 or cost > _model.budget.remaining()
			button.disabled = button.disabled or _model.finished()
			button.pressed.connect(_choose.bind(cell, _model.revision))
			cells.add_child(button)
	var end := Button.new()
	end.text = "End turn"
	end.disabled = _model.finished()
	end.pressed.connect(_end.bind(_model.revision))
	_column.add_child(end)
	var reset := Button.new()
	reset.text = "Restart"
	reset.pressed.connect(_reset)
	_column.add_child(reset)

func _choose(cell: Vector2i, revision: int) -> void:
	var ok: bool = _model.attack(revision) if cell == _model.positions[_model.opponent()] else _model.move_to(cell, revision)
	_message = "Action accepted" if ok else "Action rejected"
	if _model.finished():
		_message = "%s wins" % _model.turns.current()
	_refresh()

func _end(revision: int) -> void:
	_message = "Next turn" if _model.end_turn(revision) else "Turn rejected"
	_refresh()

func _reset() -> void:
	_model = Model.new()
	_message = "Restarted"
	_refresh()
