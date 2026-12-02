extends RefCounted
## Analytic first contact for a rectangular training court.
## Launch from negative Z toward positive Z; net plane at Z=0.
const Flight = preload("res://components/ballistics_3d.gd")
var _flight = Flight.new()

func evaluate(origin: Vector3, launch: Vector3, half_width: float = 4.0, half_length: float = 8.0, net_height: float = 1.7, gravity: float = 9.81) -> Dictionary:
	if not is_finite(half_width) or not is_finite(half_length) or not is_finite(net_height):
		return {}
	if half_width <= 0.0 or half_width > 100.0 or half_length <= 0.0 or half_length > 100.0 or net_height <= 0.0 or net_height > 10.0:
		return {}
	if origin.z >= 0.0 or origin.z < -half_length or absf(origin.x) > half_width or launch.z <= 0.0:
		return {}
	var landing_time: float = _flight.flight_time(origin, launch, gravity)
	if landing_time <= 0.0:
		return {}
	var landing: Vector3 = _flight.position_at(origin, launch, landing_time, gravity)
	landing.y = 0.0
	var crossing_time: float = -origin.z / launch.z
	var result: Dictionary = {"outcome": "short", "time": landing_time, "point": landing, "net_clearance": null}
	if crossing_time >= landing_time:
		return result
	var crossing: Vector3 = _flight.position_at(origin, launch, crossing_time, gravity)
	result["net_clearance"] = crossing.y - net_height
	if absf(crossing.x) > half_width:
		result["outcome"] = "outside_net"
		return result
	if crossing.y <= net_height:
		result["outcome"] = "net"
		result["time"] = crossing_time
		result["point"] = crossing
		return result
	result["outcome"] = "in" if absf(landing.x) <= half_width and landing.z <= half_length else "out"
	return result
