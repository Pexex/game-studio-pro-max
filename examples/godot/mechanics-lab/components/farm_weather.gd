extends RefCounted
## Deterministic illustrative weather schedule, not a climate simulation.
## Rain waters crops; snow does not. No random state or external data.

func state(day: int, season: String) -> String:
	if day < 0 or not season in ["spring", "summer", "autumn", "winter"]:
		return ""
	if season == "winter":
		return "snow" if day % 3 == 2 else "clear"
	return "rain" if day % 3 == 2 else "clear"
