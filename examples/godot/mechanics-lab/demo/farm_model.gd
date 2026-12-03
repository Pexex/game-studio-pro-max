extends RefCounted
const Calendar = preload("res://components/farm_calendar.gd")
const Weather = preload("res://components/farm_weather.gd")
const Plot = preload("res://components/crop_plot.gd")
const Inventory = preload("res://components/inventory.gd")
const CROP = {"seed": "bean_seed", "produce": "bean", "days": 3, "yield": 2, "seasons": ["spring", "summer"]}
var calendar = Calendar.new(7)
var weather = Weather.new()
var plot = Plot.new()
var inventory = Inventory.new(8)
var _event: int = 0

func _init() -> void:
	inventory.transact({}, {"bean_seed": 4}, _event)

func plant() -> bool:
	_event += 1
	return plot.plant(inventory, CROP, calendar.day(), calendar.season(), _event)

func water() -> bool:
	return plot.water(calendar.day())

func harvest() -> bool:
	_event += 1
	return plot.harvest(inventory, _event)

func advance_day() -> bool:
	if calendar.day() >= 1000000:
		return false
	if plot.occupied() and not plot.finish_day(calendar.day(), calendar.season(), weather.state(calendar.day(), calendar.season()) == "rain"):
		return false
	return calendar.advance()

func discard_produce() -> bool:
	_event += 1
	return inventory.transact({"bean": 1}, {}, _event)
