extends Control
const Battle = preload("res://demo/card_battle.gd")
var _battle = Battle.new()
var _column: VBoxContainer

func _ready() -> void:
	_column = VBoxContainer.new()
	add_child(_column)
	_column.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_column.offset_left = 32
	_column.offset_top = 32
	_reset()

func _reset() -> void:
	_battle.setup({"strike": 3, "mend": 3, "heavy": 2}, 42)
	_refresh()

func _button(caption: String, action: Callable, disabled: bool = false) -> void:
	var button := Button.new()
	button.text = caption
	button.disabled = disabled
	button.pressed.connect(action)
	_column.add_child(button)

func _refresh() -> void:
	for child in _column.get_children():
		_column.remove_child(child)
		child.queue_free()
	var title := Label.new()
	title.text = "CARD LAB | Turn %d | Energy %d" % [_battle.turn + 1, _battle.energy()]
	_column.add_child(title)
	var status := Label.new()
	var zones: Dictionary = _battle.zones()
	status.text = "HP %d / 20 | Enemy %d / 18 | Draw %d | Discard %d" % [
		_battle.player_hp, _battle.enemy_hp, zones["draw"].size(), zones["discard"].size()]
	_column.add_child(status)
	if _battle.finished():
		var result := Label.new()
		result.text = "Victory" if _battle.enemy_hp == 0 else "Defeat"
		_column.add_child(result)
	else:
		for card in _battle.hand():
			_button("%s | Cost %d" % [card["name"], card["cost"]], _play.bind(card["id"], _battle.revision), card["cost"] > _battle.energy())
		_button("End turn", _end.bind(_battle.revision))
	_button("Restart (same seed)", _reset)

func _play(id: String, expected_revision: int) -> void:
	if _battle.play(id, expected_revision):
		_refresh()

func _end(expected_revision: int) -> void:
	if _battle.end_turn(expected_revision):
		_refresh()
