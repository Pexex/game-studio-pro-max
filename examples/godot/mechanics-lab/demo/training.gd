extends Control

const Training = preload("res://demo/training_model.gd")
var model = Training.new()
var status_label: Label
var health_bar: ProgressBar
var stamina_bar: ProgressBar
var charge_bar: ProgressBar
var score_label: Label
var cooldown_label: Label

func _ready() -> void:
	var margin := MarginContainer.new()
	add_child(margin)
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 40)
	var column := VBoxContainer.new()
	margin.add_child(column)
	column.add_theme_constant_override("separation", 16)
	var heading := Label.new()
	heading.text = "MECHANICS LAB   /   Charged strike"
	heading.add_theme_font_size_override("font_size", 30)
	column.add_child(heading)
	var instructions := Label.new()
	instructions.text = "Hold SPACE, release to strike. R resets the round; ESC cancels the charge."
	instructions.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	column.add_child(instructions)
	score_label = Label.new()
	column.add_child(score_label)
	health_bar = _add_bar(column, "Target HP")
	stamina_bar = _add_bar(column, "Stamina")
	charge_bar = _add_bar(column, "Attack charge")
	cooldown_label = Label.new()
	column.add_child(cooldown_label)
	status_label = Label.new()
	status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	column.add_child(status_label)
	_refresh()

func _add_bar(parent: VBoxContainer, caption: String) -> ProgressBar:
	var label := Label.new()
	label.text = caption
	parent.add_child(label)
	var bar := ProgressBar.new()
	bar.max_value = 100.0
	bar.custom_minimum_size.y = 28.0
	bar.show_percentage = false
	parent.add_child(bar)
	return bar

func _physics_process(_delta: float) -> void:
	model.advance()
	_refresh()

func _refresh() -> void:
	health_bar.value = model.health.hp
	stamina_bar.value = model.stamina.current
	charge_bar.value = model.charge.ratio() * 100.0
	score_label.text = "Targets defeated: %d / %d" % [model.score.points, model.score.goal]
	cooldown_label.text = "Cooldown remaining: %d ticks" % model.cooldown.remaining(model.tick)
	status_label.text = model.message

func _unhandled_key_input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if key == null or key.is_echo():
		return
	if key.keycode == KEY_SPACE:
		if key.pressed:
			model.begin_charge()
		else:
			model.release_attack()
	elif key.pressed and key.keycode == KEY_R:
		model = Training.new()
	elif key.pressed and key.keycode == KEY_ESCAPE:
		model.cancel_charge()
	else:
		return
	get_viewport().set_input_as_handled()
	_refresh()

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and model != null:
		model.cancel_charge()
