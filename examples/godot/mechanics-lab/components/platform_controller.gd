extends CharacterBody2D
## Illustrative 2D controller. Attach to a body with a collision shape.
const JumpWindow = preload("res://components/jump_window.gd")

@export var max_speed: float = 260.0
@export var acceleration: float = 1800.0
@export var gravity: float = 1500.0
@export var jump_speed: float = 540.0
@export var coyote_ticks: int = 6
@export var buffer_ticks: int = 6
@export var respawn_position: Vector2 = Vector2(100, 450)
@export var fall_limit: float = 720.0

var _tick: int = 0
var _jump = JumpWindow.new()
var _ignore_ground: bool = true

func _ready() -> void:
	_jump = JumpWindow.new(coyote_ticks, buffer_ticks)

func _physics_process(delta: float) -> void:
	_tick += 1
	var axis := Input.get_axis("ui_left", "ui_right")
	var grounded := is_on_floor() and not _ignore_ground
	_ignore_ground = false
	velocity.x = move_toward(velocity.x, axis * maxf(0.0, max_speed), maxf(0.0, acceleration) * delta)
	if not grounded:
		velocity.y += maxf(0.0, gravity) * delta
	if _jump.step(_tick, grounded, Input.is_action_just_pressed("ui_accept")):
		velocity.y = -maxf(0.0, jump_speed)
	move_and_slide()
	if global_position.y > fall_limit:
		global_position = respawn_position
		velocity = Vector2.ZERO
		_jump = JumpWindow.new(coyote_ticks, buffer_ticks)
		_ignore_ground = true
