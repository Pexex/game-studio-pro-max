extends SceneTree
const Calendar = preload("res://components/farm_calendar.gd")
const Weather = preload("res://components/farm_weather.gd")
const Plot = preload("res://components/crop_plot.gd")
const Inventory = preload("res://components/inventory.gd")
const Farm = preload("res://demo/farm_model.gd")
var failures: int = 0
var checks: int = 0

func check(condition: bool, description: String) -> void:
	checks += 1
	if not condition:
		failures += 1
		push_error(description)

func _initialize() -> void:
	var c = Calendar.new(2)
	check(c.day() == 0 and c.season() == "spring" and c.day_of_season() == 1 and c.year() == 1, "initial calendar")
	check(c.advance() and c.day_of_season() == 2, "second day")
	check(c.advance() and c.season() == "summer" and c.day_of_season() == 1, "season boundary")
	for i in range(6):
		c.advance()
	check(c.year() == 2 and c.season() == "spring", "year boundary")
	var w = Weather.new()
	check(w.state(2, "spring") == "rain" and w.state(2, "winter") == "snow", "weather by season")
	check(w.state(1, "spring") == "clear" and w.state(-1, "spring") == "", "weather validation")
	var inv = Inventory.new(3)
	var p = Plot.new()
	var crop: Dictionary = {"seed": "seed", "produce": "bean", "days": 2, "yield": 2, "seasons": ["spring"]}
	check(inv.transact({}, {"seed": 1, "stone": 2}, 0), "stock")
	check(not p.plant(inv, crop, 0, "winter", 1) and inv.quantity("seed") == 1, "wrong season")
	check(p.plant(inv, crop, 0, "spring", 1) and inv.quantity("seed") == 0, "plant consumes seed")
	check(not p.plant(inv, crop, 0, "spring", 2), "occupied plot")
	check(not p.harvest(inv, 2), "immature harvest")
	check(p.water(0) and not p.water(0), "water once")
	check(p.finish_day(0, "spring", false) and p.snapshot()["growth"] == 1, "watered growth")
	check(not p.finish_day(0, "spring", true), "duplicate day")
	check(not p.finish_day(2, "spring", true), "skipped day")
	check(p.finish_day(1, "spring", false) and p.snapshot()["growth"] == 1, "dry day")
	check(p.finish_day(2, "winter", true) and p.snapshot()["growth"] == 1, "dormancy")
	check(p.finish_day(3, "spring", true) and p.mature(), "rain growth")
	check(not p.harvest(inv, 2) and p.mature() and inv.quantity("bean") == 0, "full inventory preserves crop")
	check(inv.transact({"stone": 1}, {}, 2), "free space")
	check(not p.harvest(inv, 2) and p.mature(), "stale harvest event")
	check(p.harvest(inv, 3) and not p.occupied() and inv.quantity("bean") == 2, "harvest commits")
	check(not p.harvest(inv, 4), "no double harvest")
	var farm = Farm.new()
	check(farm.inventory.quantity("bean_seed") == 4 and farm.plant(), "integrated planting")
	check(farm.water() and farm.advance_day(), "integrated day one")
	check(farm.water() and farm.advance_day(), "integrated day two")
	check(farm.advance_day() and farm.plot.mature(), "integrated rain day")
	check(farm.harvest() and farm.inventory.quantity("bean") == 2 and farm.inventory.quantity("bean_seed") == 3, "integrated harvest")
	check(farm.discard_produce() and farm.inventory.quantity("bean") == 1, "integrated discard")
	print("Farming: %d checks, %d failures" % [checks, failures])
	quit(0 if failures == 0 else 1)
