extends SceneTree
## Run with --headless --path <project> --script res://tests/test_mechanics.gd.
## Explicit checks rather than assert(), so failures set a nonzero exit status.
const Health = preload("res://components/health.gd")
const Stamina = preload("res://components/stamina.gd")
const Cooldown = preload("res://components/cooldown.gd")
const Charge = preload("res://components/charge.gd")
const RoundScore = preload("res://components/round_score.gd")
const Training = preload("res://demo/training_model.gd")

var failures: int = 0
var checks: int = 0

func check(condition: bool, description: String) -> void:
	checks += 1
	if not condition:
		failures += 1
		push_error(description)

func _initialize() -> void:
	var h = Health.new(100)
	check(h.damage(30, 1) == 30 and h.hp == 70, "damage")
	check(h.damage(30, 1) == 0 and h.hp == 70, "duplicate damage")
	check(h.damage(30, 0) == 0, "out-of-order damage")
	check(h.heal(100) == 30 and h.hp == 100, "healing cap")
	check(h.damage(200, 2) == 100 and h.defeated(), "overkill clamp")
	check(h.heal(10) == 0, "no implicit resurrection")

	var s = Stamina.new(100, 20)
	check(not s.spend(25) and s.current == 20, "failed transaction")
	check(s.spend(20) and s.current == 0, "exact spend")
	check(s.recover(200) == 100 and s.current == 100, "recovery cap")
	check(not s.spend(-1) and s.current == 100, "reject negative spend")

	var cd = Cooldown.new(30)
	check(cd.commit(0), "first action")
	check(not cd.commit(29) and cd.remaining(29) == 1, "before boundary")
	check(cd.commit(30) and cd.ready_tick == 60, "exact boundary")

	var c = Charge.new(3)
	check(c.release() == -1, "release without press")
	check(c.begin() and not c.begin(), "duplicate press")
	for i in range(5):
		c.advance()
	check(c.release() == 3 and c.release() == -1, "charge clamp and single release")
	c.begin()
	c.cancel()
	check(c.release() == -1, "cancel")

	var r = RoundScore.new(3)
	check(r.record(1, 1) and not r.record(1, 1), "score dedup")
	check(r.record(5, 2) and r.points == 3, "score cap")
	check(not r.record(1, 3), "no score after finish")

	var m = Training.new()
	check(m.begin_charge(), "training begins")
	for i in range(60):
		m.advance()
	check(m.release_attack() and m.health.hp == 40 and m.stamina.current == 75, "full charge strike")
	check(not m.release_attack() and m.health.hp == 40, "no repeated release")
	check(not m.begin_charge(), "cooldown gate")
	for i in range(30):
		m.advance()
	m.begin_charge()
	m.cancel_charge()
	check(not m.release_attack() and m.stamina.current == 80, "cancel has no cost")
	# Complete all remaining targets via full charge, waiting for resources.
	for i in range(20):
		if m.score.finished():
			break
		for j in range(180):
			m.advance()
		if m.begin_charge():
			for j in range(60):
				m.advance()
			m.release_attack()
	check(m.score.finished() and m.score.points == 3, "integrated round completes")
	check(not m.begin_charge(), "finished round blocks input")
	print("Mechanics Lab: %d checks, %d failures" % [checks, failures])
	quit(0 if failures == 0 else 1)
