extends Node3D
const Sports = preload("res://demo/sports_model.gd")
var _model = Sports.new()
var _ball: MeshInstance3D
var _label: Label

func _ready() -> void:
	_box(Vector3(8.0, 0.1, 16.0), Vector3(0.0, -0.05, 0.0), Color(0.67, 0.52, 0.31))
	_box(Vector3(8.0, 1.7, 0.04), Vector3(0.0, 0.85, 0.0), Color(0.18, 0.28, 0.32, 0.55))
	for x in [-4.0, 4.0]:
		_box(Vector3(0.05, 0.02, 16.0), Vector3(x, 0.01, 0.0), Color.WHITE)
	for z in [-8.0, 8.0]:
		_box(Vector3(8.0, 0.02, 0.05), Vector3(0.0, 0.01, z), Color.WHITE)
	_ball = MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = 0.09
	sphere.height = 0.18
	_ball.mesh = sphere
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(0.95, 0.82, 0.12)
	_ball.material_override = material
	add_child(_ball)
	var camera := Camera3D.new()
	add_child(camera)
	camera.position = Vector3(11.0, 10.0, -15.0)
	camera.look_at(Vector3(0.0, 1.0, 1.0))
	camera.current = true
	var light := DirectionalLight3D.new()
	add_child(light)
	light.rotation_degrees = Vector3(-55.0, -35.0, 0.0)
	var layer := CanvasLayer.new()
	add_child(layer)
	_label = Label.new()
	layer.add_child(_label)
	_label.position = Vector2(16.0, 16.0)
	_label.add_theme_font_size_override("font_size", 18)
	_refresh()

func _box(size: Vector3, location: Vector3, color: Color) -> void:
	var instance := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	instance.mesh = mesh
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	if color.a < 1.0:
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	instance.material_override = material
	add_child(instance)
	instance.position = location

func _physics_process(delta: float) -> void:
	_model.aim(Input.get_axis("ui_left", "ui_right") * 40.0 * delta, Input.get_axis("ui_down", "ui_up") * 40.0 * delta)
	if Input.is_action_just_pressed("ui_accept"):
		_model.begin_charge()
	if _model.charge.active:
		_model.charge.advance()
	if Input.is_action_just_released("ui_accept"):
		_model.release()
	_model.advance(delta)
	_refresh()

func _unhandled_key_input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if key != null and key.pressed and not key.echo and key.keycode == KEY_R:
		_model = Sports.new()

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		_model.charge.cancel()

func _refresh() -> void:
	_ball.position = _model.ball_position()
	var outcome: String = "Ready" if _model.result.is_empty() else ("Flying" if _model.active else String(_model.result["outcome"]))
	_label.text = "SPORTS LAB | Arrow keys: aim | Hold/release Space: hit | R: reset\nAim: %.0f / %.0f deg | Charge: %.0f%% | Score: %d / 5 | Attempts: %d\n%s" % [
		_model.azimuth, _model.elevation, _model.charge.ratio() * 100.0, _model.score.points, _model.attempts, outcome]
