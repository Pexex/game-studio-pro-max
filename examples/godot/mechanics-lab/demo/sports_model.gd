extends RefCounted
const Flight = preload("res://components/ballistics_3d.gd")
const Court = preload("res://components/court_impact.gd")
const Charge = preload("res://components/charge.gd")
const Score = preload("res://components/round_score.gd")
const ORIGIN = Vector3(0.0, 2.0, -5.0)
var flight = Flight.new()
var court = Court.new()
var charge = Charge.new(60)
var score = Score.new(5)
var azimuth: float = 0.0
var elevation: float = 15.0
var launch: Vector3 = Vector3.ZERO
var result: Dictionary = {}
var active: bool = false
var elapsed: float = 0.0
var attempts: int = 0

func aim(horizontal: float, vertical: float) -> void:
	if active or score.finished():
		return
	azimuth = clampf(azimuth + horizontal, -40.0, 40.0)
	elevation = clampf(elevation + vertical, -15.0, 60.0)

func begin_charge() -> bool:
	return not active and not score.finished() and charge.begin()

func release() -> bool:
	if active or score.finished():
		return false
	var ticks: int = charge.release()
	if ticks < 0:
		return false
	var speed: float = lerpf(6.0, 20.0, float(ticks) / float(charge.limit))
	launch = flight.velocity(speed, elevation, azimuth)
	result = court.evaluate(ORIGIN, launch)
	if result.is_empty():
		return false
	elapsed = 0.0
	active = true
	attempts += 1
	return true

func advance(delta: float) -> void:
	if not active or not is_finite(delta) or delta <= 0.0:
		return
	elapsed = minf(elapsed + delta, float(result["time"]))
	if elapsed >= float(result["time"]):
		active = false
		if result["outcome"] == "in":
			score.record(1, attempts)

func ball_position() -> Vector3:
	if result.is_empty():
		return ORIGIN
	if not active:
		return result["point"]
	return flight.position_at(ORIGIN, launch, elapsed)
