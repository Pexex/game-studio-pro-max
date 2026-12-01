extends SceneTree
const Loadout = preload("res://components/loadout.gd")
const Effects = preload("res://components/status_effects.gd")
const Progression = preload("res://components/progression.gd")
var failures: int = 0
var checks: int = 0

func check(condition: bool, description: String) -> void:
	checks += 1
	if not condition:
		failures += 1
		push_error(description)

func _initialize() -> void:
	var l = Loadout.new()
	check(l.stat("attack") == 10, "base")
	check(l.equip("weapon", {"attack": 8}) and l.stat("attack") == 18, "equip")
	check(l.equip("weapon", {"attack": 3}) and l.stat("attack") == 13, "replace")
	check(not l.equip("weapon", {"unknown": 2}) and l.stat("attack") == 13, "invalid atomic")
	check(l.equip("armor", {"attack": -50}) and l.stat("attack") == 0, "clamp")
	check(l.unequip("armor") and l.stat("attack") == 13, "unequip")
	check(not l.equip("missing", {}), "invalid slot")
	var e = Effects.new()
	check(e.apply("buff", "attack", 5, 3), "apply")
	check(e.advance(2) and e.modifier("attack") == 5, "before expiry")
	check(e.apply("buff", "attack", 7, 3) and e.modifier("attack") == 7, "refresh replaces")
	check(e.apply("curse", "attack", -2, 1) and e.modifier("attack") == 5, "distinct IDs add")
	check(e.advance(3) and e.modifier("attack") == 7, "curse expires")
	check(not e.advance(2), "reject backwards clock")
	check(e.advance(5) and e.modifier("attack") == 0, "exact expiry")
	check(not e.apply("bad", "attack", 1, 0), "invalid duration")
	check(e.apply("buff", "attack", 5, 3) and e.remove("buff") and e.modifier("attack") == 0, "dispel")
	var p = Progression.new()
	check(not p.configure([100, 100]), "reject duplicate thresholds")
	check(p.configure([100, 250, 500]), "configure")
	check(p.level() == 1 and p.next_threshold() == 100, "initial")
	check(p.grant(100, 1) and p.level() == 2, "exact threshold")
	check(not p.grant(100, 1) and p.xp() == 100, "duplicate grant")
	check(p.grant(400, 2) and p.level() == 4 and p.next_threshold() == -1, "multiple unlocks")
	check(not p.configure([1]), "no reconfiguration after grant")
	check(not p.grant(-1, 3), "negative grant")
	print("RPG: %d checks, %d failures" % [checks, failures])
	quit(0 if failures == 0 else 1)
