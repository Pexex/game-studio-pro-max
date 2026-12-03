extends RefCounted
## Zero-based absolute day, four seasons, configurable days per season.
## Time advances only by explicit day boundaries; no real-time clock.
const SEASONS = ["spring", "summer", "autumn", "winter"]
var _day: int = 0
var _length: int

func _init(days_per_season: int = 7) -> void:
	_length = clampi(days_per_season, 1, 365)

func day() -> int:
	return _day

func season() -> String:
	return SEASONS[(_day / _length) % 4]

func day_of_season() -> int:
	return _day % _length + 1

func year() -> int:
	return _day / (_length * 4) + 1

func advance() -> bool:
	if _day >= 1000000:
		return false
	_day += 1
	return true
