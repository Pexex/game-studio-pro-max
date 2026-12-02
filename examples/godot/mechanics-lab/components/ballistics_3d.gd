extends RefCounted
## Analytic point-mass flight in SI units, +Y up. No drag, spin or radius.
func velocity(speed: float, elevation_deg: float, azimuth_deg: float) -> Vector3:
	if not is_finite(speed) or not is_finite(elevation_deg) or not is_finite(azimuth_deg):
		return Vector3.ZERO
	if speed < 0.01 or speed > 200.0 or absf(elevation_deg) > 89.0 or absf(azimuth_deg) > 180.0:
		return Vector3.ZERO
	var elevation: float = deg_to_rad(elevation_deg)
	var azimuth: float = deg_to_rad(azimuth_deg)
	var horizontal: float = speed * cos(elevation)
	return Vector3(horizontal * sin(azimuth), speed * sin(elevation), horizontal * cos(azimuth))

func valid(origin: Vector3, launch: Vector3, gravity: float) -> bool:
	return origin.is_finite() and launch.is_finite() and origin.y > 0.0 and origin.y <= 100.0 and absf(origin.x) <= 10000.0 and absf(origin.z) <= 10000.0 and launch.length() >= 0.00999 and launch.length() <= 200.001 and is_finite(gravity) and gravity >= 0.1 and gravity <= 30.0

func flight_time(origin: Vector3, launch: Vector3, gravity: float = 9.81) -> float:
	if not valid(origin, launch, gravity):
		return -1.0
	var impact: float = sqrt(launch.y * launch.y + 2.0 * gravity * origin.y)
	if launch.y < 0.0:
		return 2.0 * origin.y / (impact - launch.y)
	return (launch.y + impact) / gravity

func position_at(origin: Vector3, launch: Vector3, seconds: float, gravity: float = 9.81) -> Vector3:
	return origin + launch * seconds + Vector3.DOWN * (0.5 * gravity * seconds * seconds)

func impact_velocity(launch: Vector3, seconds: float, gravity: float = 9.81) -> Vector3:
	return launch + Vector3.DOWN * gravity * seconds

func rebound_velocity(impact: Vector3, restitution: float) -> Vector3:
	if not impact.is_finite() or not is_finite(restitution) or impact.y >= 0.0 or restitution < 0.0 or restitution > 1.0:
		return Vector3.ZERO
	return Vector3(impact.x, -impact.y * restitution, impact.z)
