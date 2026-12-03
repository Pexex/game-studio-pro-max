extends Control
const Loadout = preload("res://components/loadout.gd")
const Effects = preload("res://components/status_effects.gd")
const Progression = preload("res://components/progression.gd")
var _loadout = Loadout.new()
var _effects = Effects.new()
var _progression = Progression.new()
var _tick: int = 0
var _event: int = 0
var _label: Label

func _ready() -> void:
	var column := VBoxContainer.new()
	add_child(column)
	column.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	column.offset_left = 32
	column.offset_top = 32
	var title := Label.new()
	title.text = "RPG LAB | Equipment, effects and XP"
	column.add_child(title)
	_label = Label.new()
	column.add_child(_label)
	_button(column, "Equip sword (+8 attack)", _equip)
	_button(column, "Unequip sword", _unequip)
	_button(column, "Apply buff (+5 attack, 3 turns)", _buff)
	_button(column, "Advance one turn", _advance)
	_button(column, "Gain 100 XP", _gain)
	_refresh()

func _button(parent: VBoxContainer, caption: String, action: Callable) -> void:
	var button := Button.new()
	button.text = caption
	button.pressed.connect(action)
	parent.add_child(button)

func _equip() -> void:
	_loadout.equip("weapon", {"attack": 8})
	_refresh()

func _unequip() -> void:
	_loadout.unequip("weapon")
	_refresh()

func _buff() -> void:
	_effects.apply("strength", "attack", 5, 3)
	_refresh()

func _advance() -> void:
	_tick += 1
	_effects.advance(_tick)
	_refresh()

func _gain() -> void:
	_event += 1
	_progression.grant(100, _event)
	_refresh()

func _refresh() -> void:
	_label.text = "Turn: %d | Attack: %d | Level: %d | XP: %d" % [
		_tick, maxi(0, _loadout.stat("attack") + _effects.modifier("attack")),
		_progression.level(), _progression.xp()]
